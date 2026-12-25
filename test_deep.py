import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import deep_review as d
    import numpy as np
except ImportError:
    d = None


@unittest.skipUnless(d, 'Install requirements-deep.txt for Deep tests')
class DeepTests(unittest.TestCase):
    def test_boundaries(self):
        ids = d.choose(500,[0,45,126,127,500],96)
        self.assertEqual(len(set(ids)),96)
        self.assertTrue({44,45,125,126,127,499}.issubset(ids))
        self.assertEqual(len(d.choose(500,list(range(501)),96)),96)

    def test_mirror(self):
        a=np.random.default_rng(5).integers(0,255,(20,10,10,3),dtype=np.uint8)
        self.assertEqual(d.mirror_run(np.concatenate([a,a[:,:,::-1]]),20,20),20)
        self.assertEqual(d.mirror_run(np.concatenate([a,a]),20,20),0)

    def test_snapshot_mismatch(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'a.json'
            path.write_text(json.dumps(dict(fps=24,start=0,end=10,clips=[])))
            with self.assertRaises(d.ReviewError):
                d.timeline(path,10,25)

    def test_scene_without_snapshot(self):
        a=np.zeros((25,8,8,3),dtype=np.uint8)
        a[10:]=155
        self.assertEqual(d.structure(a,24,[])[0],[0,10,25])

    def test_audio_grid(self):
        x=np.zeros(16000*8,dtype=np.float32)
        x[::8000]=.9
        m=d.measure(x,24,[12,24,36])
        self.assertAlmostEqual(m['bpm_estimate'],120,delta=1)
        self.assertEqual(m['cuts_within_80ms'],3)
        self.assertIsNone(d.measure(x*0,24,[12])['bpm_estimate'])

    def test_close_flags_merge(self):
        self.assertEqual(d.windows([(32,98,'short'),(33,97,'hold')],[],250,24),[32])

    def test_style_and_context(self):
        for style in d.STYLES:
            prompt=d.context(style,24,[0,1],[],[(0,4,'V1',1,0,4,False)],{'audio':'no audio'},True)
            self.assertIn(style,prompt)
            self.assertIn('V1 F0-3',prompt)
            self.assertIn('SECOND PASS',prompt)
