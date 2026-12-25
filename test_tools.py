import unittest
from pathlib import Path
from capture import normalize
from render_check import detect, report
from desktop import standalone


class Tools(unittest.TestCase):
    def test_text_plus_vs_missing_source(self):
        title = dict(name='Text+', start=0, end=10, file_exists=False,
                     file_path=None, media_pool_item_id=None, media_status=None)
        items = [title, dict(title, file_path='missing.mov'),
                 dict(title, media_pool_item_id='123'), dict(title, media_status='Offline')]
        data = dict(name='test', start_frame=0, end_frame=10,
                    start_timecode='00:00:00:00', tracks={
                        'video': {'tracks': [{'track_index': 1, 'items': items}]}})
        result = normalize(data, 24, {})
        self.assertEqual([c['state'] for c in result['clips']],
                         ['generated', 'missing', 'missing', 'missing'])

    def test_privacy(self):
        item = dict(name='C:/private/name.mov', start=100, end=110,
                    file_path='C:/private/name.mov', file_exists=False)
        data = dict(name='test', start_frame=100, end_frame=110,
                    start_timecode='01:00:00:00', tracks={
                       'video': {'tracks': [{'track_index': 1, 'items': [item]}]}})
        result = normalize(data, 24, {'3.0': {'name': 'note'}})
        self.assertNotIn('private', str(result))
        self.assertEqual(result['clips'][0]['state'], 'missing')
        self.assertEqual(result['markers'][0]['offset'], 3)

    def test_no_audio(self):
        self.assertEqual(detect([], 10, False), [(0, 'No audio stream', 10)])

    def test_stream_end(self):
        log = ['[Parsed_freezedetect_1] lavfi.freezedetect.freeze_start: 2.3',
               '[Parsed_silencedetect_0] silence_start: 3',
               '[Parsed_silencedetect_0] silence_end: 4 | silence_duration: 1',
               '[Parsed_blackdetect_0] black_start:0 black_end:1']
        self.assertEqual(detect(log, 5, True), [(0, 'Near black', 1),
                         (2.3, 'Freeze', 5), (3, 'Silence', 4)])

    def test_escape(self):
        self.assertNotIn('<bad>', report(Path('<bad>.mov'), []))
        self.assertNotIn('</script><bad>', standalone({'title': '</script><bad>'}))


if __name__ == '__main__':
    unittest.main()
