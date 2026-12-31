import base64
import os
import unittest
from unittest.mock import patch, Mock

from voice_providers import synthesize, SAMPLE


@patch.dict(os.environ, {"ELEVEN_API_KEY": "one", "SARVAM_API_KEY": "two"}, clear=True)
class Voices(unittest.TestCase):
    @patch("voice_providers.requests.post")
    def test_telugu_requests(self, post):
        data = b"ID3" + bytes(3000)
        post.return_value = Mock(status_code=200, content=data)
        post.return_value.json.return_value = {"audios":[base64.b64encode(data).decode()]}
        for name, lang, key in (("sarvam", "te-IN", "two"), ("elevenlabs", "te", "one")):
            for speaker in "fmn":
                self.assertEqual(synthesize(name, speaker, SAMPLE), data)
                args = post.call_args.kwargs
                self.assertEqual(args["json"]["language_code"], lang)
                self.assertEqual(args["json"]["text"], SAMPLE)
                self.assertIn(key, args["headers"].values())
                self.assertFalse(args["allow_redirects"])

    @patch("voice_providers.requests.post")
    def test_bad_response(self, post):
        post.return_value = Mock(status_code=403, text="private")
        with self.assertRaisesRegex(RuntimeError, "^sarvam HTTP 403$"):
            synthesize("sarvam", "n", SAMPLE)
        post.return_value = Mock(status_code=200, content=b"not audio" * 400)
        with self.assertRaises(ValueError):
            synthesize("elevenlabs", "n", SAMPLE)

    @patch.dict(os.environ, {}, clear=True)
    @patch("voice_providers.requests.post")
    def test_missing_keys(self, post):
        for engine in ("sarvam", "elevenlabs"):
            with self.assertRaises(ValueError):
                synthesize(engine, "n", SAMPLE)
        post.assert_not_called()
