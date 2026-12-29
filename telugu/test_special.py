import os
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import bot
import stories


class CustomStories(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.inbox = self.root / 'custom_stories'
        self.inbox.mkdir()

    def test_queue_content_deduplication(self):
        (self.inbox / '001.txt').write_text('A story about a clever girl.', encoding='utf8')
        (self.inbox / '002.txt').write_text(' A story  about a clever girl.\n', encoding='utf8')
        (self.inbox / '003.txt').write_text('Another story.', encoding='utf8')
        with patch.object(stories, 'HERE', self.root), patch.dict(os.environ, SPECIAL_STORY=''):
            first = stories.special_source({})
            second = stories.special_source({'specials': [first[0]]})
            self.assertEqual(second[1], 'Another story.')
            self.assertIsNone(stories.special_source({'specials': [first[0], second[0]]}))

    def test_skip_blank_and_reject_oversize(self):
        (self.inbox / '001.txt').write_text('  \n', encoding='utf8')
        with patch.object(stories, 'HERE', self.root), patch.dict(os.environ, SPECIAL_STORY=''):
            self.assertIsNone(stories.special_source({}))
            (self.inbox / '002.txt').write_text('x'*12001, encoding='utf8')
            with self.assertRaises(ValueError):
                stories.special_source({})

    def test_custom_does_not_advance_serial_and_is_not_reposted(self):
        (self.inbox / '001.txt').write_text('A story.', encoding='utf8')
        pilot = stories.pilot()
        special = dict(kind='special', title=pilot['title'], parts=pilot['parts'][:1])
        state = bot.initial()
        with patch.object(stories, 'HERE', self.root), patch.dict(os.environ, POST_TARGETS='youtube', SPECIAL_STORY=''), \
             patch('bot.special_story', return_value=special), patch('bot.youtube'), patch('bot.render'), \
             patch('bot.checkpoint'), patch('bot.upload', return_value='confirmed') as upload:
            bot.publish(state, '2026-12-29', special_only=True)
            self.assertEqual(state['index'], 0)
            self.assertEqual(len(state['specials']), 1)
            self.assertEqual(state['receipts'][0]['youtube'], 'confirmed')
            bot.publish(state, '2026-12-30', special_only=True)
            self.assertEqual(upload.call_count, 1)

    def test_import_external_receipt_without_upload(self):
        state = bot.initial()
        title = stories.metadata(stories.pilot(), 0)['title']
        service = Mock()
        service.channels.return_value.list.return_value.execute.return_value = {'items': [{'id':'channel'}]}
        item = {'snippet': {'channelId':'channel','title':title,'publishedAt':'2026-12-29T13:30:00Z'},
                'status': {'privacyStatus':'public'}}
        service.videos.return_value.list.return_value.execute.return_value = {'items':[item]}
        with patch('bot.youtube', return_value=service), patch('bot.checkpoint'), patch('bot.upload') as upload:
            bot.record_external(state, 'abcdefghijk')
            bot.record_external(state, 'abcdefghijk')
            self.assertEqual(state['index'], 1)
            self.assertEqual(state['last_day'], '2026-12-29')
            upload.assert_not_called()

    def test_metadata_has_real_newlines_and_relevant_tags(self):
        info = stories.metadata(stories.pilot(), 0)
        self.assertIn('\n\n', info['description'])
        self.assertIn('#TeluguStories', info['description'])
        self.assertIn('#Shorts', info['description'])

    def test_farmer_example_is_valid_and_preview_only(self):
        story = stories.validate(json.loads((stories.HERE/'examples'/'village_farmer.json').read_text(encoding='utf8')))
        self.assertEqual(story['kind'], 'special')
        self.assertIn('farmgreen', [r[0] for r in story['parts'][0]['lines']])
        with patch.object(sys, 'argv', ['bot.py', '--render-example', 'village_farmer']), \
             patch('bot.render') as render, patch('bot.read_state') as state, patch('bot.publish') as publish:
            bot.main()
            render.assert_called_once_with(story, 0)
            state.assert_not_called()
            publish.assert_not_called()


if __name__ == '__main__':
    unittest.main()
