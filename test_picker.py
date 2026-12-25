import unittest
from unittest.mock import patch

from vision import Gateway, VISION_MODELS, visible_models, ReviewError


class Picker(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(id=model, available=True, execution_status='ready',
                          owned_by='freellmapi') for model in VISION_MODELS]
        self.client = Gateway('http://localhost:31415/v1','example-key')

    def test_order_and_deduplication(self):
        rows = self.rows[::-1] + self.rows
        self.assertEqual(visible_models(rows),list(VISION_MODELS))
        self.assertEqual(len(VISION_MODELS),5)

    def test_unavailable_or_incompatible(self):
        for change in (dict(available=False),dict(execution_status='exhausted'),
                       dict(execution_status='needsKey'),dict(supports_vision=False),
                       dict(input_modalities=['text']),dict(owned_by='other'),
                       dict(unavailable_reason='disabled'),dict(vision=0)):
            self.assertEqual(visible_models([dict(self.rows[0],**change)]),[])

    def test_unknown_and_routers(self):
        for model in ['auto','fusion','gemini-test','gemini-3.5-flash-tts','other:gemini-3.5-flash']:
            self.assertEqual(visible_models([dict(id=model,available=True,supports_vision=True)]),[])
        self.assertEqual(visible_models([None,{},dict(id=VISION_MODELS[0])]),[])

    def test_connected_provider(self):
        with patch.object(self.client,'_call',side_effect=[
                ({'data':self.rows},None),
                ({'providers':[dict(platform='google',keys=1,status='healthy')]},None)]) as calls:
            self.assertEqual(self.client.models(),list(VISION_MODELS))
            self.assertEqual(calls.call_count,2)
            self.assertIn('execution_status=ready',calls.call_args_list[0].args[0])

    def test_no_google(self):
        for status in ['invalid','rate_limited']:
            with patch.object(self.client,'_call',side_effect=[
                    ({'data':self.rows},None),
                    ({'providers':[dict(platform='google',keys=1,status=status)]},None)]):
                self.assertEqual(self.client.models(),[])

    def test_partial(self):
        self.assertEqual(visible_models(self.rows[2:4]),list(VISION_MODELS[2:4]))
        self.assertEqual(visible_models([dict(self.rows[1],id='google:'+VISION_MODELS[1])]),[VISION_MODELS[1]])

    def test_reject_unreadable(self):
        with patch.object(self.client,'_call',return_value=({},None)):
            with self.assertRaises(ReviewError):
                self.client.models()
