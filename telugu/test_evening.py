"""Check the IST upload window without network calls or real uploads."""
from datetime import datetime as Clock
import os
import sys
import unittest
from unittest.mock import patch

import bot


class EveningScheduleTest(unittest.TestCase):
    def check_slot(self, day, hour, minute, extra=False):
        now = Clock(2027, 1, day, hour, minute, tzinfo=bot.IST)
        argv = ['bot.py', '--publish'] + (['--special-only'] if extra else [])
        with patch.dict(os.environ, GITHUB_ACTIONS='true', GITHUB_REF='refs/heads/main'), \
             patch.object(sys, 'argv', argv), patch.object(bot, 'datetime', wraps=Clock) as clock, \
             patch.object(bot, 'read_state', return_value={}), patch.object(bot, 'publish') as send:
            clock.now.return_value = now
            bot.main()
            return send.call_args_list

    def test_evening_start_and_gap(self):
        self.assertFalse(self.check_slot(2, 6, 30))
        self.assertFalse(self.check_slot(2, 18, 29))
        self.assertTrue(self.check_slot(2, 18, 30))
        self.assertTrue(self.check_slot(2, 19, 10))
        self.assertFalse(self.check_slot(3, 18, 30))
        self.assertTrue(self.check_slot(4, 18, 30))

    def test_custom_story_can_run_on_gap_morning(self):
        calls = self.check_slot(1, 7, 15, extra=True)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].kwargs, dict(special_only=True, regular_slot=False))
