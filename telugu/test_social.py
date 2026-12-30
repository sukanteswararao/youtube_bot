import os
import tempfile
import unittest
from unittest.mock import patch, Mock
from pathlib import Path

import bot
from media import timeline
from stories import metadata, pilot
from social import Reels, themes, INSTAGRAM


class Distribution(unittest.TestCase):
    def test_no_numbering(self):
        s=pilot()
        for index in range(6):
            info=metadata(s,index)
            self.assertNotIn('భాగం',info['title']+info['description'])
            rows=timeline(s,index)['rows']
            self.assertTrue(rows[-1]['outro'])
            self.assertEqual(rows[-1]['caps'][0]['text'],'')
            self.assertIn('కామెంట్',rows[-1]['line'][-1])
            self.assertNotIn('రేపు',rows[-1]['line'][-1])
            self.assertIn('సబ్‌స్క్రైబ్',rows[-1]['line'][-1])
            self.assertIn('ఫాలో',rows[-1]['line'][-1])
            self.assertEqual('భాగం' in rows[-1]['line'][-1],index<5)

    def test_topic_privacy(self):
        self.assertEqual(themes(['రైతు కథ చెప్పండి','farmer','family','post raw text now']),['వ్యవసాయం','కుటుంబ బంధాలు'])

    @patch.dict(os.environ,IG_USER_ID='12',IG_ACCESS_TOKEN='test')
    @patch('social.request')
    def test_wrong_user(self, request):
        request.return_value={'id':'12','username':'wrong'}
        with self.assertRaises(RuntimeError):
            Reels()

    @patch.dict(os.environ,IG_USER_ID='12',IG_ACCESS_TOKEN='test')
    @patch('social.request')
    def test_reel(self, request):
        request.side_effect=[{'id':'12','username':INSTAGRAM},{'id':'15'},
                             {'success':True},{'status_code':'FINISHED'},{'id':'19'}]
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'test.mp4'
            path.write_bytes(b'media')
            r=Reels()
            handle=r.prepare(path,metadata(pilot(),0))
            self.assertEqual(r.publish(handle),'19')
        self.assertEqual(request.call_args_list[2].kwargs['headers']['file_size'],'5')
        self.assertEqual(request.call_args.kwargs['data']['creation_id'],'15')

    def test_partial_publish_cannot_duplicate(self):
        state=bot.initial()
        state['current']=pilot()
        client=Mock()
        client.prepare.return_value='12'
        client.publish.side_effect=TimeoutError
        with patch('bot.Reels',return_value=client),patch('bot.youtube'),patch('bot.render'), \
             patch('bot.checkpoint'),patch('bot.special_source',return_value=None), \
             patch('bot.upload',return_value='confirmed') as upload:
            with self.assertRaises(TimeoutError):
                bot.publish(state,'2026-12-29')
            self.assertEqual(state['pending']['youtube'],'confirmed')
            self.assertEqual(state['index'],0)
            with self.assertRaises(RuntimeError):
                bot.publish(state,'2026-12-30')
            self.assertEqual(upload.call_count,1)
