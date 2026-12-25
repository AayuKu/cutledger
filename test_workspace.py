import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from workspace import execute, recent, ReviewError


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.video = self.root/'test clip.mp4'
        self.video.touch()

    def test_detect_only(self):
        with patch('workspace.capture', new=AsyncMock(return_value={'name':'First'})) as capture:
            self.assertEqual(execute({'action':'detect'},self.root),{'active':'First'})
            self.assertTrue(capture.await_args.kwargs['detect'])
        self.assertFalse(list(self.root.glob('*.json')))

    def test_refresh_and_reopen(self):
        with patch('workspace.capture',new=AsyncMock(side_effect=[
                {'name':'A'}, {'title':'B'}, {'title':'C'}])):
            execute({'action':'detect'},self.root)
            a = execute({'action':'timeline'},self.root)
            b = execute({'action':'timeline'},self.root)
        self.assertNotEqual(a['url'], b['url'])
        self.assertEqual([x['title'] for x in recent(self.root)],['C','B'])
        self.assertEqual(len(list(self.root.glob('*.json'))),2)
        self.assertEqual(len(list(self.root.glob('*.html'))),2)

    def test_unavailable(self):
        with patch('workspace.capture',new=AsyncMock(side_effect=RuntimeError('private'))):
            with self.assertRaisesRegex(ReviewError,'Open a timeline'):
                execute({'action':'timeline'},self.root)
        self.assertEqual(recent(self.root),[])

    def test_scan(self):
        with patch('workspace.scan',return_value=[(1,'Freeze',2)]):
            r=execute({'action':'scan','video':str(self.video)},self.root)
        self.assertEqual(r['video'],self.video.resolve().as_uri())
        self.assertIn('Freeze',next(self.root.glob('*.html')).read_text('utf8'))
        self.assertNotIn(str(self.video),json.dumps(r['history']))
        (self.root/'bad.meta').write_text('invalid')
        self.assertEqual(len(recent(self.root)),1)

    def test_gateway(self):
        with patch('workspace.Gateway') as gateway, patch('workspace.review',return_value={'batches':[]}):
            gateway.return_value.models.return_value=['gemini-test']
            opts=dict(gateway='http://127.0.0.1:31415/v1',key='private-test-key')
            self.assertEqual(execute(dict(opts,action='models'),self.root)['models'],['gemini-test'])
            r=execute(dict(opts,action='ai',amount='9',video=str(self.video),model='gemini-test'),self.root)
            self.assertEqual(r['history'][0]['kind'],'ai')
            for f in self.root.iterdir():
                self.assertNotIn(b'private-test-key',f.read_bytes())
