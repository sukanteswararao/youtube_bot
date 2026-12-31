import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import direction
from voice_mix import VoiceMix, shorter


class Production(unittest.TestCase):
    def test_preference(self):
        self.assertFalse(shorter(5, 4.7))
        self.assertFalse(shorter(5, 2))
        self.assertTrue(shorter(5, 4))

    def test_compare_support_once(self):
        rows = [{"line": ["home", s]} for s in "nnnff"]
        mix = VoiceMix(rows)
        with patch.object(mix, "take", side_effect=[range(120000),range(120000),range(96000),range(95000)]) as take:
            for role in "nff":
                mix.choose(role, "టెస్ట్")
            self.assertEqual(mix.cast, {"n":"elevenlabs", "f":"sarvam"})
            self.assertEqual(take.call_count, 4)

    def test_fallback(self):
        mix=VoiceMix([])
        with patch.object(mix, "take", side_effect=[None, range(64000)]):
            self.assertEqual(len(mix.choose("n","టెస్ట్")), 64000)
            self.assertEqual(mix.cast["n"], "sarvam")

    def test_directions(self):
        with TemporaryDirectory() as d, patch.object(direction,"FILE",Path(d)/"tags.txt"):
            self.assertEqual(direction.style_for("ఊరు"), [])
            direction.FILE.write_text("[*]\nవెన్నెల, mist # test\n[ఊరు]\nపూలరేకులు", encoding="utf8")
            self.assertEqual(direction.style_for("ఊరు"), ["moon","mist","petals"])
            self.assertEqual(direction.style_for("ఇల్లు"), ["moon","mist"])
            self.assertNotIn("పూలరేకులు",direction.art_notes())

    def test_rendering_words_stay_out_of_story_prompt(self):
        with TemporaryDirectory() as d, patch.object(direction, "FILE", Path(d)/"tags.txt"):
            direction.FILE.write_text("[*]\ntextures, roughness map, normal map, ambient occlusion, key light, subsurface scattering, emission and bloom, planar reflection, volumetric light, depth of field, filmic tone mapping\n[పల్లె]\nవెన్నెల", encoding="utf8")
            self.assertEqual(direction.style_for("ఊరు"), ["texture","roughness","normal","ao","key","scatter","bloom","reflect","shafts","dof","filmic"])
            self.assertEqual(direction.style_for("పల్లె")[-1], "moon")
            self.assertEqual(direction.art_notes(), "")
