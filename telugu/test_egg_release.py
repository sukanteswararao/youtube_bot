from unittest import TestCase
from unittest.mock import patch, MagicMock
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import egg_publish as egg

class EggRelease(TestCase):
    def test_shots(self):
        rows=egg.episode()['rows']
        self.assertEqual(len(rows),9)
        self.assertEqual(sum(len(x['caps']) for x in rows),19)
        self.assertIn('#TeluguFacts',egg.INFO['description'])

    def test_closed_window(self):
        with patch.object(egg,'require_main'),patch.object(egg,'now',return_value=egg.DUE+timedelta(days=1)):
            with self.assertRaises(RuntimeError):
                egg.schedule()

    def test_one_release(self):
        with TemporaryDirectory() as folder, patch.object(egg,'require_main'), patch.object(egg,'now',return_value=egg.DUE), patch.object(egg,'Reels') as mock, patch.object(egg,'save') as save,patch.object(egg,'RECEIPT',Path(folder)/'state.json'):
            egg.RECEIPT.write_text(json.dumps(dict(phase='scheduled',youtube='example',container='123')))
            mock.return_value.api.return_value={'status_code':'FINISHED'}
            mock.return_value.publish.return_value='456'
            save.side_effect=lambda state:egg.RECEIPT.write_text(json.dumps(state))
            egg.release()
            with self.assertRaises(RuntimeError):
                egg.release()
            mock.return_value.publish.assert_called_once_with('123')

    def test_not_a_publication_context(self):
        with patch.dict(egg.os.environ,{'GITHUB_ACTIONS':'false'}):
            with self.assertRaises(RuntimeError):
                egg.require_main()

