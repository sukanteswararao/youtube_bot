import unittest
from copy import deepcopy
from unittest.mock import patch
import bot
import media
import stories


class Serial(unittest.TestCase):
    def setUp(self):
        self.story = stories.pilot()
        self.state = bot.initial()
        for name in ('youtube','upload','checkpoint','render','Reels','audience','special_source'):
            mock=patch.object(bot,name)
            setattr(self,name,mock.start())
            self.addCleanup(mock.stop)
        self.upload.return_value='id'
        self.Reels.return_value.prepare.return_value='100'
        self.Reels.return_value.publish.return_value='200'
        self.audience.return_value=[]
        self.special_source.return_value=None

    def test_pilot(self):
        self.assertEqual(6,len(stories.validate(self.story)['parts']))
        for i in range(6):
            ep=media.timeline(self.story,i)
            self.assertNotRegex(str(stories.metadata(self.story,i)['title']),r'[a-zA-Z]')
            self.assertLessEqual(len(stories.metadata(self.story,i)['title']),100)
            for row in ep['rows']:
                self.assertEqual(row['caps'][-1]['end'],1)
                text=' '.join(cap['text'] for cap in row['caps']).replace('\n',' ')
                self.assertEqual(text,'' if row.get('outro') else row['line'][-1])

    def test_abort_english(self):
        self.story['parts'][2]['lines'][0][-1]+=' hello'
        with self.assertRaises(ValueError):
            stories.validate(self.story)

    def test_bad_part(self):
        self.story['parts'].pop()
        with self.assertRaises(ValueError):
            stories.validate(self.story)

    def test_six_days(self):
        for i in range(6):
            day=f'2026-12-{i+1:02d}'
            bot.publish(self.state,day)
            bot.publish(self.state,day)
            self.assertEqual(self.upload.call_count,i+1)
            self.assertEqual(self.render.call_args.args[1],i)
        self.assertIsNone(self.state['current'])
        self.assertEqual(stories.next_kind(self.state),'rama')
        self.assertEqual(self.state['titles'],[self.story['title']])

    def test_save_before_upload(self):
        self.checkpoint.side_effect=[None,RuntimeError('failed push')]
        with self.assertRaises(RuntimeError):
            bot.publish(self.state,'2026-12-01')
        self.upload.assert_not_called()

    def test_missed_receipt(self):
        saved=[]
        self.checkpoint.side_effect=lambda s:saved.append(deepcopy(s))
        self.upload.side_effect=TimeoutError
        with self.assertRaises(TimeoutError):
            bot.publish(self.state,'2026-12-01')
        with self.assertRaises(RuntimeError):
            bot.publish(saved[-1],'2026-12-02')
        self.assertEqual(self.upload.call_count,1)
        self.assertEqual(saved[-1]['index'],0)

    def test_render_failure(self):
        self.render.side_effect=ValueError('silent')
        with self.assertRaises(ValueError):
            bot.publish(self.state,'2026-12-01')
        self.upload.assert_not_called()
        self.assertIsNone(self.state['pending'])
        self.assertEqual(self.state['index'],0)

    def test_no_reused_source(self):
        self.state['series']=3
        self.assertEqual(stories.next_kind(self.state),'real')
        self.state['sources']=[f[1] for f in stories.FACTS]
        self.assertEqual(stories.next_kind(self.state),'village')

    def test_only_known_sources(self):
        self.story.update(kind='real',source='unsupported')
        with self.assertRaises(ValueError):
            stories.validate(self.story)

    def test_mp4(self):
        probe={'streams':[dict(codec_type='audio',codec_name='aac',duration=8),
                          dict(codec_type='video',codec_name='h264',width=1080,height=1920,duration=8)]}
        media.verify(probe,8*media.FPS)
        with self.assertRaises(ValueError):
            media.verify(probe,7*media.FPS)

    def test_both_documentaries(self):
        self.state['series']=3
        for fact in stories.FACTS:
            s=stories.create(self.state)
            self.assertEqual(s['source'],fact[1])
            self.assertIn(fact[1],stories.metadata(s,0)['description'])
            self.state['sources'].append(s['source'])

    def test_epic_and_song_rotation(self):
        for i,kind in [(1,'rama'),(4,'bharata'),(5,'song'),(8,'village')]:
            self.state['series']=i
            self.assertEqual(kind,stories.next_kind(self.state))
