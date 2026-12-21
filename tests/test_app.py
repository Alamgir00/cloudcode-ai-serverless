import unittest,json,os
from unittest.mock import patch
from providers import run,ProviderError
from lambda_function import lambda_handler
class Tests(unittest.TestCase):
    @patch.dict(os.environ,{'LLM_PROVIDER':'gemini','LLM_FALLBACK_ENABLED':'true','LLM_FALLBACK_PROVIDER':'openai'})
    @patch('providers.generate')
    def test_fallback(self,m):
        m.side_effect=[ProviderError('429',True),('print(1)','gpt')]; self.assertTrue(run('test')['fallback_used'])
    @patch.dict(os.environ,{'LLM_PROVIDER':'gemini','LLM_FALLBACK_ENABLED':'true'})
    @patch('providers.generate')
    def test_auth(self,m):
        m.side_effect=ProviderError('401'); self.assertRaises(ProviderError,run,'test'); self.assertEqual(m.call_count,1)
    def test_invalid(self): self.assertEqual(lambda_handler({'body':'{}'},None)['statusCode'],400)
    @patch.dict(os.environ,{'S3_BUCKET':'test'})
    @patch('lambda_function.boto3.client')
    @patch('lambda_function.run')
    def test_success(self,r,s):
        r.return_value={'code':'print(1)','provider':'gemini','model':'test','fallback_used':False}; out=lambda_handler({'body':json.dumps({'key':'python','message':'test'})},None); self.assertEqual(out['statusCode'],200); s.return_value.put_object.assert_called_once()
    @patch('providers.generate')
    def test_deadline(self,m): self.assertRaises(ProviderError,run,'test',0); m.assert_not_called()
