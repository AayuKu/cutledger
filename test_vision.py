import base64
import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from vision import Gateway, ReviewError, ReportWriter, review, save_report


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, data, status=200):
        self.send_response(status)
        self.send_header('X-Routed-Via',self.server.route)
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        if self.headers.get('Authorization') != 'Bearer example-key':
            return self.send({'message':'secret response'},401)
        self.send({'data':[{'id':'auto'},{'id':'no','supports_vision':False},
                           {'id':'gemini-3.1-flash-lite','available':True}]})

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.sent.append(data)
        text = 'Red' if len(self.server.sent)==1 else '<script>alert(1)</script> example-key'
        self.send({'choices':[{'message':{'content':text}}],'usage':{'total_tokens':12}})


class VisionTest(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(('127.0.0.1',0), Handler)
        self.server.route = 'google/gemini-test'
        self.server.sent = []
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f'http://127.0.0.1:{self.server.server_port}/v1'
        self.client = Gateway(self.base,'example-key')

    def test_catalog(self):
        self.assertEqual(self.client.models(),['gemini-3.1-flash-lite'])

    def test_checkpoint(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'check.html'
            write=ReportWriter(path)
            write(dict(batches=[],incomplete='waiting'))
            self.assertIn('waiting',path.read_text(encoding='utf-8'))
            write(dict(batches=[]))
            self.assertNotIn('waiting',path.read_text(encoding='utf-8'))
            path.write_text('external',encoding='utf-8')
            with self.assertRaises(ReviewError):
                write(dict(batches=[]))

    def test_auth_error(self):
        with self.assertRaises(ReviewError) as caught:
            Gateway(self.base,'bad-key').models()
        self.assertIn('401',str(caught.exception))
        self.assertNotIn('secret',str(caught.exception))
        self.assertNotIn('bad-key',str(caught.exception))

    def test_url(self):
        for url in ['http://example.org/v1','https://name:key@example.org/v1',
                    'https://example.org/v1?key=test','file:///v1']:
            with self.assertRaises(ReviewError):
                Gateway(url,'test')

    @patch('vision.run',return_value=b'test')
    @patch('vision.samples',return_value=[(b'jpeg',[1,2,3])])
    def test_wrong_route_stops_before_video(self,*args):
        self.server.route='other/model'
        with self.assertRaises(ReviewError):
            review(self.client,'gemini-test',Path('private.mp4'),9)
        self.assertEqual(len(self.server.sent),1)

    @patch('vision.run',return_value=b'test')
    @patch('vision.samples',return_value=[(b'a',[1,2]),(b'b',[3,4])])
    def test_partial_report(self,*args):
        def progress(message):
            if message.startswith('Reviewing sheet 2'):
                raise ReviewError('Stopped')
        result = review(self.client,'gemini-test',Path('video.mp4'),9,progress)
        self.assertEqual(result['incomplete'],'Stopped')
        self.assertEqual(len(result['batches']),1)
        self.assertEqual(len(self.server.sent),2)

    @patch('vision.run',return_value=b'test')
    @patch('vision.samples',return_value=[(b'jpeg',[1,2,3])])
    def test_report(self,*args):
        result=review(self.client,'gemini-test',Path('private.mp4'),9)
        sent=self.server.sent[1]
        self.assertEqual(sent['model'],'google:gemini-test')
        self.assertNotIn('private.mp4',json.dumps(sent))
        uri=sent['messages'][0]['content'][1]['image_url']['url']
        self.assertEqual(base64.b64decode(uri.split(',')[1]),b'jpeg')
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'result.html'
            save_report(path,result)
            page=path.read_text(encoding='utf-8')
            self.assertNotIn('<script>',page)
            self.assertNotIn('example-key',page)
            self.assertIn('tokens reported: 12',page)
            with self.assertRaises(FileExistsError):
                save_report(path,result)
