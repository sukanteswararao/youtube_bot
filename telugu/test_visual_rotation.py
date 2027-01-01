"""Exercise selection, rendering and publication state without external calls."""
import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, Mock, patch

import bot
import direction
import media
import stories


class Rotation(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / 'visual_keywords.txt'
        self.long = 'చెరువు కట్ట కాపాడిన పాతకాలపు రైతు'
        path.write_text(f'[*]\nslow push\n[{self.long}]\nwide, mist\n'
                        f'[{self.long}] # duplicate\n[ignore]\n[దీపం]\nmoonlight', encoding='utf8')
        self.enterContext(patch.object(direction, 'FILE', path))
        self.state = bot.initial()
        self.state.update(current=stories.pilot(), index=2, last_day='2026-12-31',
                          receipts=[dict(key='serial:0:0', day='2026-12-29'),
                                    dict(key='serial:0:1', day='2026-12-31')])
        self.movie = dict(kind='special', title='రైతు తెలివి', visual_title=self.long,
                          parts=self.state['current']['parts'][:1])

    def test_ordinary_count_and_exhaustion(self):
        self.assertEqual(direction.story_titles(), [self.long, 'దీపం'])
        receipts = self.state['receipts']
        receipts[1]['extra'] = True
        self.assertIsNone(stories.next_visual_title(self.state))
        receipts[1]['extra'] = False
        receipts.append(dict(key='filler:first', visual_title=self.long))
        receipts.extend([dict(key='custom:first:0', extra=True), dict(key='serial:0:2')])
        self.assertIsNone(stories.next_visual_title(self.state))
        receipts.append(dict(key='serial:0:3'))
        self.assertEqual(stories.next_visual_title(self.state), 'దీపం')
        receipts.insert(0, dict(key='filler:other', visual_title='దీపం'))
        self.assertIsNone(stories.next_visual_title(self.state))

    def test_original_title_guides_script_and_camera(self):
        provider = MagicMock()
        data = dict(title=self.movie['title'], parts=self.movie['parts'])
        modules = {'google': provider, 'google.genai': provider.genai}
        with patch.dict(sys.modules, modules), patch.dict(os.environ, GEMINI_API_KEY='test'), \
             patch('stories.generate_story_json',return_value=Mock(text=json.dumps(data))) as request, \
             patch('stories.generated',side_effect=stories.validate):
            result = stories.standalone(self.state, '2027-01-02', self.long)
        self.assertIn(self.long, request.call_args.args[1])
        self.assertIn(self.long, stories.metadata(result, 0)['description'])
        scene = media.timeline(result, 0)
        self.assertEqual(scene['style'], ['push', 'wide', 'mist'])
        self.assertEqual(scene['title'], self.movie['title'])

    def test_failed_render_reuses_saved_script_and_resumes_episode(self):
        with patch.dict(os.environ, POST_TARGETS='youtube'), patch('bot.youtube'), \
             patch('bot.special_source',return_value=None), patch('bot.checkpoint'), \
             patch('bot.render',side_effect=[ValueError('render'), 'ready', 'next']) as render, \
             patch('bot.upload',return_value='confirmed') as send, \
             patch('bot.standalone',return_value=self.movie) as generate, \
             patch('random.choice',return_value=self.long):
            with self.assertRaisesRegex(ValueError,'render'):
                bot.publish(self.state,'2027-01-02',regular_slot=True)
            self.assertEqual(len(self.state['receipts']), 2)
            send.assert_not_called()
            bot.publish(self.state,'2027-01-04',regular_slot=True)
            bot.publish(self.state,'2027-01-04',regular_slot=True)
            self.assertEqual(self.state['index'],2)
            self.assertEqual(self.state['receipts'][-1]['visual_title'],self.long)
            self.assertEqual(send.call_count,1)
            bot.publish(self.state,'2027-01-06',regular_slot=True)
            self.assertEqual(render.call_args.args[1],2)
            self.assertEqual(self.state['index'],3)
            generate.assert_called_once()

    def test_immediate_submission_has_priority(self):
        with patch.dict(os.environ, POST_TARGETS='youtube'), patch('bot.youtube'), \
             patch('bot.special_source',return_value=('a'*64,'new')), patch('bot.checkpoint'), \
             patch('bot.special_story',return_value=self.movie), patch('bot.render'), \
             patch('bot.upload',return_value='confirmed'), patch('bot.standalone') as generate:
            bot.publish(self.state,'2027-01-01',special_only=True)
            generate.assert_not_called()
            self.assertTrue(self.state['receipts'][-1]['extra'])
            self.assertEqual(self.state['index'],2)
