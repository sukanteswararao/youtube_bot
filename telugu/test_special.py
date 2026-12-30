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

    def test_title_theme_brief(self):
        self.assertIsNone(stories.parse_submission('Title: The lost well\nTheme: A village finds water.')['parts'])
        for count in (6,7,8,20):
            self.assertEqual(stories.parse_submission(f'Title: A well\nTheme: A village\nParts: {count}')['parts'],count)
        self.assertEqual(stories.parse_submission('Title: A well\nTheme: A farmer\nhelps a village.\nParts: 3'),
                         dict(title='A well', theme='A farmer helps a village.', parts=3))
        self.assertIsNone(stories.parse_submission('A complete story written in prose.'))
        for brief in ('Title: Alone', 'Theme: Alone', 'Title: A\nTheme: B\nParts: 21', 'Title: A\nTitle: B\nTheme: C'):
            with self.subTest(brief=brief), self.assertRaises(ValueError):
                stories.parse_submission(brief)

    def test_cta_handles_twenty_parts_and_final_episode(self):
        from media import closing
        for index in range(20):
            words=closing(index,20)
            self.assertIn('కామెంట్',words)
            self.assertIn('సబ్‌స్క్రైబ్',words)
            self.assertEqual('భాగం' in words,index<19)

    def test_local_render_refuses_to_create_media(self):
        with patch.dict(os.environ,GITHUB_ACTIONS='false'), patch.object(sys,'argv',['bot.py','--render']), patch('bot.render') as render:
            with self.assertRaisesRegex(RuntimeError,'Cloud-only'):
                bot.main()
            render.assert_not_called()

    def test_second_custom_submission_pauses_and_resumes_first(self):
        (self.inbox/'001.txt').write_text('First story.',encoding='utf8')
        pilot=stories.pilot()
        story=dict(kind='special_serial',title=pilot['title'],parts=pilot['parts'][:2])
        one=dict(kind='special',title=pilot['title'],parts=pilot['parts'][:1])
        state=bot.initial()
        with patch.object(stories,'HERE',self.root), patch.dict(os.environ,POST_TARGETS='youtube',SPECIAL_STORY=''), \
             patch('bot.special_story',side_effect=[story,one]),patch('bot.youtube'),patch('bot.render'), \
             patch('bot.checkpoint'),patch('bot.upload',side_effect=['video1','video2','video3']) as upload:
            bot.publish(state,'2026-12-30',special_only=True)
            first=state['custom_current']['key']
            (self.inbox/'002.txt').write_text('Second story.',encoding='utf8')
            bot.publish(state,'2026-12-30',special_only=True)
            self.assertEqual(state['custom_current']['key'],first)
            self.assertEqual(state['custom_current']['index'],1)
            bot.publish(state,'2026-12-30',special_only=True)
            self.assertEqual(upload.call_count,2)
            bot.publish(state,'2026-12-31')
            self.assertIsNone(state['custom_current'])
            self.assertEqual(upload.call_count,3)

    def test_custom_serial_is_frozen_and_advances_once_per_day(self):
        (self.inbox / '001.txt').write_text('Title: A school\nTheme: Mystery\nParts: 3', encoding='utf8')
        pilot = stories.pilot()
        special = stories.validate(dict(kind='special_serial', title=pilot['title'], parts=pilot['parts'][:3]))
        state = bot.initial()
        with patch.object(stories, 'HERE', self.root), patch.dict(os.environ, POST_TARGETS='youtube', SPECIAL_STORY=''), \
             patch('bot.special_story', return_value=special) as generate, patch('bot.youtube'), patch('bot.render') as render, \
             patch('bot.checkpoint'), patch('bot.upload', side_effect=['video1','video2','video3']) as upload:
            bot.publish(state, '2026-12-29', special_only=True)
            key=state['custom_current']['key']
            self.assertEqual(state['custom_current']['index'], 1)
            self.assertNotIn(key, state.get('specials', []))
            bot.publish(state, '2026-12-29')
            self.assertEqual(upload.call_count, 1)
            bot.publish(state, '2026-12-30')
            self.assertEqual(state['custom_current']['index'], 2)
            bot.publish(state, '2026-12-31')
            self.assertIsNone(state['custom_current'])
            self.assertEqual(state['specials'], [key])
            self.assertEqual(state['index'], 0)
            self.assertEqual([call.args[1] for call in render.call_args_list], [0, 1, 2])
            self.assertEqual([r['key'] for r in state['receipts']], [f'custom:{key}:{i}' for i in range(3)])
            bot.publish(state, '2027-01-01', special_only=True)
            self.assertEqual(upload.call_count, 3)
            generate.assert_called_once()

    def test_new_brief_extra_does_not_erase_existing_serial(self):
        (self.inbox / '001.txt').write_text('Title: A well\nTheme: Water\nParts: 2', encoding='utf8')
        (self.root / 'promos.json').write_bytes((stories.HERE / 'promos.json').read_bytes())
        state=bot.initial()
        pilot=stories.pilot()
        special=dict(kind='special_serial',title=pilot['title'],parts=pilot['parts'][:2])
        state.update(current=pilot, index=1, last_day='2026-12-30')
        with patch.object(stories, 'HERE', self.root), patch.dict(os.environ, POST_TARGETS='youtube', SPECIAL_STORY=''), \
             patch('bot.special_story',return_value=special) as generate, patch('bot.youtube'), patch('bot.render') as render, \
             patch('bot.checkpoint'), patch('bot.upload', return_value='video2') as upload:
            bot.publish(state, '2026-12-30', special_only=True)
            self.assertEqual(upload.call_count,1)
            self.assertEqual(state['index'],1)
            self.assertEqual(state['custom_current']['index'],1)
            bot.publish(state, '2026-12-30', special_only=True)
            self.assertEqual(upload.call_count,1)
            bot.publish(state, '2026-12-30')
            self.assertEqual(upload.call_count,1)
            generate.assert_called_once()
            bot.publish(state, '2026-12-31')
            self.assertEqual(state['index'],1)
            self.assertIsNone(state['custom_current'])
            bot.publish(state, '2027-01-01')
            self.assertEqual(state['index'],2)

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
        with patch.dict(os.environ,GITHUB_ACTIONS='true'), patch.object(sys, 'argv', ['bot.py', '--render-example', 'village_farmer']), \
             patch('bot.render') as render, patch('bot.read_state') as state, patch('bot.publish') as publish:
            bot.main()
            render.assert_called_once_with(story, 0)
            state.assert_not_called()
            publish.assert_not_called()

    def test_title_theme_example_is_generation_and_preview_only(self):
        pilot=stories.pilot()
        generated=stories.validate(dict(kind='special_serial',title=pilot['title'],parts=pilot['parts'][:3]))
        with patch.dict(os.environ,GITHUB_ACTIONS='true'), patch.object(sys,'argv',['bot.py','--render-example','title_theme']), patch('bot.ROOT',self.root), \
             patch('bot.special_story',return_value=generated) as generate, patch('bot.render') as render, \
             patch('bot.read_state') as read, patch('bot.publish') as publish:
            bot.main()
            self.assertEqual(stories.parse_submission(generate.call_args.args[0])['parts'],3)
            self.assertEqual(json.loads((self.root/'telugu_output'/'generated-story.json').read_text(encoding='utf8')),generated)
            render.assert_called_once_with(generated,0)
            read.assert_not_called()
            publish.assert_not_called()


    def test_factual_fallback_uses_verified_source_and_native_telugu(self):
        first=stories.safe_fact_card({'sources':[],'filler_titles':[]})
        self.assertEqual(first['kind'],'factual')
        self.assertIn(first['source'],stories.metadata(first,0)['description'])
        self.assertTrue(all(5<=len(row[4].split())<=8 for row in first['parts'][0]['lines']))
        self.assertTrue(all(row[1]=='n' for row in first['parts'][0]['lines']))
        second=stories.safe_fact_card({'sources':[first['source']],'filler_titles':[]})
        self.assertNotEqual(first['source'],second['source'])
        self.assertFalse(stories.trusted_source('https://example.com/unknown'))

    def test_new_scripts_require_native_spoken_words_and_short_clauses(self):
        with self.assertRaises(ValueError):
            stories.check_text('అంకె ౨',32)
        with self.assertRaises(ValueError):
            stories.check_text('Telugu కథ',32)
        first=stories.safe_fact_card({'sources':[]})
        first['parts'][0]['lines'][0][-1]='చిన్న మాట.'
        with self.assertRaises(ValueError):
            stories.generated(first)
        self.assertGreaterEqual(len(set(stories.DAILY_ROTATION)),15)


if __name__ == '__main__':
    unittest.main()
