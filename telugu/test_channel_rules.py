import unittest
import channel_rules as rules
import stories
import media

class ChannelRules(unittest.TestCase):
    def test_prompts(self):
        self.assertIn(rules.DIRECTOR,stories.DIRECTING_RULES)
        self.assertEqual(len(rules.COMMANDS),11)
        self.assertIn('21. ',rules.RULEBOOK)
        self.assertIn('తెలుగు',rules.DIRECTOR)

    def test_caption_integrity(self):
        line="ఈ గుడ్డు నీళ్లలో ఎందుకు మునిగిపోయింది?"
        caps=media.captions(line)
        self.assertGreaterEqual(len(caps),2)
        self.assertEqual(' '.join(c['text'] for c in caps),line)
        self.assertEqual(caps[-1]['end'],1)
        self.assertEqual(rules.hook(line)['score_out_of_five'],5)
        row=dict(line=['lab','n','face','calm',line],caps=caps)
        rules.check_scene({'rows':[row]})
        row['caps'][0]['text']='వేరే పదం'
        with self.assertRaises(ValueError):
            rules.check_scene({'rows':[row]})

    def test_bad_speech(self):
        for line in ['today egg','నేడు 7 గుడ్లు','గుడ్డు ౨']:
            with self.assertRaises(ValueError):
                rules.check_scene({'rows':[dict(line=['lab','n','face','calm',line],caps=rules.groups(line))]})

    def test_metadata(self):
        src={'title':'గుడ్డు ఎలా తేలింది?', 'description':'ఒక చిన్న ప్రయోగం\n#TeluguStories'}
        result=rules.review_metadata(src,True)
        self.assertIn('#TeluguFacts',result['description'])
        self.assertIn('#Shorts',result['description'])
        self.assertNotIn('#TeluguFacts',src['description'])

    def test_legacy_schedule(self):
        for i in range(6):
            ep=media.timeline(stories.pilot(),i)
            self.assertTrue(ep['rows'][-1]['outro'])
            self.assertEqual(ep['rows'][-1]['caps'][0]['text'],'')

    def test_remaining_pilot_lines(self):
        for i in range(2,6):
            rows=media.timeline(stories.pilot(),i)['rows']
            for row in rows[:-1]:
                self.assertIn(len(row['line'][-1].split()),range(5,9))
