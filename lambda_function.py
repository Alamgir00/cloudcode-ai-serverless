import config
import base64,json,os,uuid,logging,ast
from datetime import datetime,timezone
import boto3
from botocore.config import Config
from providers import run,ProviderError
log=logging.getLogger(__name__); log.setLevel(logging.INFO)
EXT=dict(python='py',javascript='js',typescript='ts',java='java',go='go',bash='sh',shell='sh',powershell='ps1',terraform='tf',yaml='yaml',json='json',sql='sql',html='html',css='css',dockerfile='Dockerfile',rust='rs',c='c',cpp='cpp')
def response(status,body): return {'statusCode':status,'headers':{'Content-Type':'application/json'},'body':json.dumps(body)}
def lambda_handler(event,context):
    rid=getattr(context,'aws_request_id',uuid.uuid4().hex)
    try:
        raw=event['body']; raw=base64.b64decode(raw,validate=True).decode() if event.get('isBase64Encoded') else raw
        req=json.loads(raw); message=req['message']; lang=req['key'].strip().lower()
        if not isinstance(message,str) or not 0<len(message.strip())<=4000 or lang not in EXT: raise ValueError()
    except (ValueError,TypeError,KeyError,AttributeError): return response(400,{'message':'Invalid request','request_id':rid})
    try:
        bucket=os.environ['S3_BUCKET']; budget=min(22,context.get_remaining_time_in_millis()/1000-5) if context and hasattr(context,'get_remaining_time_in_millis') else 22
        result=run(f'Write {lang} code for: {message}. Return only code, no markdown.',budget)
        code=result.pop('code')
        if lang=='python': ast.parse(code)
        key=f"code-output/{datetime.now(timezone.utc):%Y/%m/%d/%H%M%S}-{uuid.uuid4().hex}.{EXT[lang]}"
        boto3.client('s3',config=Config(connect_timeout=2,read_timeout=3,retries={'total_max_attempts':1})).put_object(Bucket=bucket,Key=key,Body=code.encode(),ServerSideEncryption='AES256',ContentType='text/plain',Metadata={'provider':result['provider'],'request-id':rid})
        log.info('request=%s provider=%s stored=true',rid,result['provider'])
        return response(200,dict(result,status='success',request_id=rid,s3_bucket=bucket,s3_key=key,s3_uri=f's3://{bucket}/{key}'))
    except (ProviderError,SyntaxError): return response(502,{'message':'Generation failed','request_id':rid})
    except Exception as e:
        log.error('request=%s error_type=%s',rid,type(e).__name__); return response(500,{'message':'Internal error','request_id':rid})
