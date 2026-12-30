import unittest
from copy import deepcopy
from unittest.mock import patch, Mock
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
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

    def test_six_parts_with_independent_shorts_on_gap_days(self):
        filler=dict(kind='special',title=self.story['title'],parts=self.story['parts'][:1])
        with patch('bot.standalone',return_value=filler):
            for i in range(11):
                day=f'2026-12-{i+1:02d}'
                bot.publish(self.state,day)
                bot.publish(self.state,day)
                self.assertEqual(self.upload.call_count,i+1)
                self.assertEqual(self.render.call_args.args[1],i//2 if i%2==0 else 0)
        self.assertEqual(len(self.state['filler_titles']),5)
        self.assertEqual([r['key'] for r in self.state['receipts'] if r['key'].startswith('serial:')],
                         [f'serial:0:{i}' for i in range(6)])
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


class ReceiptRecovery(unittest.TestCase):
    def test_checkpoint_unchanged_is_not_a_failed_commit(self):
        with TemporaryDirectory() as temp:
            path=Path(temp)/'telugu_state.json'
            with patch.object(bot,'STATE',path), patch.object(bot,'ROOT',path.parent), \
                 patch('bot.subprocess.run',side_effect=[Mock(),subprocess.CompletedProcess([],0)]) as run:
                bot.checkpoint(bot.initial())
                self.assertEqual(run.call_count,2)
                self.assertTrue(path.exists())

    def test_recover_public_receipt_without_duplicate(self):
        story=stories.pilot()
        state=bot.initial()
        day='2026-12-30'
        title=stories.metadata(story,1)['title']
        state.update(current=story,index=1,last_day='2026-12-29',pending=dict(day=day,part=2,
            title=title,container=None,youtube='abcdefghijk',instagram=None,targets=['youtube'],key='serial:0:1',special=None))
        service=Mock()
        service.channels.return_value.list.return_value.execute.return_value={'items':[{'id':'channel'}]}
        item={'snippet':{'channelId':'channel','title':title,'publishedAt':'2026-12-30T07:46:45Z'},
              'status':{'privacyStatus':'public'}}
        service.videos.return_value.list.return_value.execute.return_value={'items':[item]}
        with patch('bot.youtube',return_value=service), patch('bot.checkpoint'), patch('bot.upload') as upload:
            item['status']['privacyStatus']='private'
            with self.assertRaises(RuntimeError):
                bot.publish(state,day)
            self.assertIsNotNone(state['pending'])
            item['status']['privacyStatus']='public'
            bot.publish(state,day)
            self.assertEqual(state['index'],2)
            self.assertEqual(state['last_day'],day)
            self.assertEqual(state['last_video'],'abcdefghijk')
            self.assertIsNone(state['pending'])
            upload.assert_not_called()
