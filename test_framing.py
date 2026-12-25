import unittest
try:
    import numpy as np
    import framing as f
except ImportError:
    f = None


@unittest.skipUnless(f, 'Install requirements-deep.txt')
class FramingTests(unittest.TestCase):
    def test_fast_caption(self):
        budget = f.reading_budget('Catch my wave !!',8,30000/1001)
        self.assertTrue(budget['short'])
        self.assertEqual(budget['target_frames'],30)
        self.assertAlmostEqual(budget['cps'],48.70,places=1)

    def test_floor_and_punctuation(self):
        self.assertFalse(f.reading_budget('Go!',15,30)['short'])
        self.assertTrue(f.reading_budget('Go!',14,30)['short'])
        self.assertEqual(f.reading_budget('one   two',25,25)['words'],2)
        self.assertTrue(f.reading_budget('abcdefghijklmnop',30,30)['short'])
        with self.assertRaises(ValueError):
            f.reading_budget(' ',8,30)

    def test_unknown_caption(self):
        clips=[(10,18,'V2',None,None,None,True)]
        lines=f.caption_checks(clips,[dict(frames=[10],text='CAPTION F10 | UNKNOWN')],30)
        self.assertIn('CHECK',lines[0])

    def test_transcript_only_within_title(self):
        clips=[(10,18,'V2',None,None,None,True)]
        response=dict(frames=[9],text='CAPTION F10 | Example\nCAPTION F12 | Ignore')
        self.assertNotIn('Example',f.caption_checks(clips,[response],30)[0])
        response['frames']=[11]
        line=f.caption_checks(clips,[response],30)[0]
        self.assertIn('Example',line)
        self.assertNotIn('Ignore',line)

    def test_steady_pan_or_cut(self):
        steps=np.zeros((100,2))
        self.assertIsNone(f.excursion(steps,30))
        steps[10,0]=1
        steps[36,0]=-1
        self.assertIsNone(f.excursion(steps,30))
        self.assertIsNone(f.excursion(np.full((100,2),.05),30))

    def test_returning_camera(self):
        steps=np.zeros((95,2))
        steps[13:28,0]=.06
        steps[50:64,0]=-.06
        score,left,peak,right=f.excursion(steps,30)
        self.assertGreater(score,.4)
        self.assertTrue(left<peak<right)

    def test_no_motion_across_cut(self):
        frames=np.zeros((100,80,64,3),np.uint8)
        frames[50:]=200
        self.assertEqual(f.drift_windows(frames,[0,50,100],30),{})
