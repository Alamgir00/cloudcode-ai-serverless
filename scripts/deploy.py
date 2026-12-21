import sys,os,json,zipfile,ast,base64,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import config,boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
import urllib.request
region = os.getenv('AWS_REGION', 'us-west-2')
profile = os.getenv('AWS_PROFILE') or None

def required(name):
    value = os.getenv(name)
    if not value:
        raise SystemExit(f'Missing required configuration: {name}')
    return value

session = boto3.Session(profile_name=profile, region_name=region)
fn = required('LAMBDA_FUNCTION_NAME')
api = required('API_GATEWAY_ID')
bucket = required('S3_BUCKET')
stage = required('API_GATEWAY_STAGE')
expected_account = required('AWS_ACCOUNT_ID')
l=session.client('lambda'); s=session.client('s3'); g=session.client('apigatewayv2')
actual_account = session.client('sts').get_caller_identity()['Account']
if actual_account != expected_account:
    raise SystemExit('Deployment cancelled: wrong AWS account')
c=l.get_function_configuration(FunctionName=fn); s.head_bucket(Bucket=bucket); endpoint=g.get_api(ApiId=api)['ApiEndpoint']
assert c['State']=='Active' and c['LastUpdateStatus']=='Successful'
assert any(r['RouteKey']=='POST /code-generation' and r['AuthorizationType']=='AWS_IAM' for r in g.get_routes(ApiId=api)['Items'])
assert os.getenv('GEMINI_API_KEY'),'Missing Gemini key'
if input('Deploy to existing AWS Lambda and make two billable test requests? Type DEPLOY: ')!='DEPLOY': sys.exit('Cancelled')
Path('.cloudcode').mkdir(exist_ok=True); os.chmod('.cloudcode',0o700)
files=['config.py','lambda_function.py','providers/__init__.py']
with zipfile.ZipFile('.cloudcode/app.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(f)
variables=c.get('Environment',{}).get('Variables',{}); variables.update(LLM_PROVIDER='gemini',GEMINI_API_KEY=os.environ['GEMINI_API_KEY'],GEMINI_MODEL=os.getenv('GEMINI_MODEL','gemini-3.1-flash-lite'),S3_BUCKET=bucket,LLM_FALLBACK_ENABLED='false')
if os.getenv('OPENAI_API_KEY') and input('Enable external OpenAI fallback (may incur charges)? Type FALLBACK: ')=='FALLBACK': variables.update(OPENAI_API_KEY=os.environ['OPENAI_API_KEY'],OPENAI_MODEL=os.getenv('OPENAI_MODEL','gpt-4o-mini'),LLM_FALLBACK_ENABLED='true',LLM_FALLBACK_PROVIDER='openai')
l.update_function_configuration(FunctionName=fn,Environment={'Variables':variables},RevisionId=c['RevisionId']); l.get_waiter('function_updated_v2').wait(FunctionName=fn)
l.update_function_code(FunctionName=fn,ZipFile=Path('.cloudcode/app.zip').read_bytes()); l.get_waiter('function_updated_v2').wait(FunctionName=fn)
assert l.get_function_configuration(FunctionName=fn)['CodeSha256']==base64.b64encode(hashlib.sha256(Path('.cloudcode/app.zip').read_bytes()).digest()).decode()
payload=json.dumps({'key':'python','message':'Implement binary search as a Python function'}).encode()
def verify(out):
    assert out['statusCode']==200,out
    body=json.loads(out['body']); assert body['s3_bucket']==bucket
    key=body['s3_key']; assert key.startswith('code-output/')
    obj=s.get_object(Bucket=bucket,Key=key); code=obj['Body'].read().decode(); ast.parse(code); assert obj['ServerSideEncryption']=='AES256'; print('Verified',body['provider'],key)
    return body
r=l.invoke(FunctionName=fn,Payload=json.dumps({'body':payload.decode()}).encode()); assert not r.get('FunctionError'); first=verify(json.load(r['Payload']))
url=endpoint+'/'+stage+'/code-generation'; req=AWSRequest(method='POST',url=url,data=payload,headers={'Content-Type':'application/json'}); SigV4Auth(session.get_credentials().get_frozen_credentials(),'execute-api',region).add_auth(req)
with urllib.request.urlopen(urllib.request.Request(url,payload,dict(req.headers),method='POST'),timeout=40) as res: second=verify({'statusCode':res.status,'body':res.read().decode()})
Path('.cloudcode/results.json').write_text(json.dumps([first,second],indent=2)); print(f'Both live tests passed; inspect CloudWatch with aws logs tail /aws/lambda/{fn} --since 10m')
