import json, os, time, urllib.request, urllib.error
class ProviderError(Exception):
    def __init__(self, message, retryable=False):
        super().__init__(message); self.retryable=retryable

def generate(name, prompt, timeout):
    models={'gemini':'gemini-3.1-flash-lite','openai':'gpt-4o-mini','bedrock':'us.anthropic.claude-haiku-4-5-20251001-v1:0'}
    if name not in models: raise ProviderError('Unsupported provider')
    model=os.getenv(name.upper()+'_MODEL',models[name])
    try:
        if name=='bedrock':
            import boto3
            from botocore.config import Config
            r=boto3.client('bedrock-runtime',config=Config(connect_timeout=min(2,timeout),read_timeout=timeout,retries={'total_max_attempts':1})).converse(modelId=model,messages=[{'role':'user','content':[{'text':prompt}]}],inferenceConfig={'maxTokens':1024})
            if r.get('stopReason')!='end_turn': raise ProviderError('Incomplete output')
            code=''.join(b.get('text','') for b in r['output']['message']['content'])
        else:
            key=os.getenv(name.upper()+'_API_KEY')
            if not key: raise ProviderError('Missing provider credential')
            if name=='gemini':
                url=f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'; headers={'x-goog-api-key':key}; payload={'contents':[{'parts':[{'text':prompt}]}],'generationConfig':{'maxOutputTokens':1024}}
            else:
                url='https://api.openai.com/v1/chat/completions'; headers={'Authorization':'Bearer '+key}; payload={'model':model,'messages':[{'role':'user','content':prompt}],'max_completion_tokens':1024}
            req=urllib.request.Request(url,json.dumps(payload).encode(),{**headers,'Content-Type':'application/json'})
            with urllib.request.urlopen(req,timeout=timeout) as response: r=json.load(response)
            if name=='gemini':
                c=r['candidates'][0]
                if c.get('finishReason')!='STOP': raise ProviderError('Incomplete output')
                code=''.join(p.get('text','') for p in c['content']['parts'] if not p.get('thought'))
            else:
                c=r['choices'][0]
                if c.get('finish_reason')!='stop': raise ProviderError('Incomplete output')
                code=c['message']['content']
        code=code.strip()
        if code.startswith('```'): code=code.split('\n',1)[-1].rsplit('```',1)[0].strip()
        if not code: raise ProviderError('Empty output')
        return code,model
    except ProviderError: raise
    except urllib.error.HTTPError as e: raise ProviderError(f'HTTP {e.code}',e.code in (429,500,502,503,504)) from None
    except (urllib.error.URLError,TimeoutError): raise ProviderError('Network failure',True) from None
    except Exception as e:
        code=getattr(e,'response',{}).get('Error',{}).get('Code','')
        raise ProviderError('Provider failure',code in ('ThrottlingException','ServiceUnavailableException','ModelTimeoutException')) from None

def run(prompt,budget=22):
    start=time.monotonic(); deadline=start+budget
    names=[os.getenv('LLM_PROVIDER','gemini')]
    secondary=os.getenv('LLM_FALLBACK_PROVIDER','openai')
    if os.getenv('LLM_FALLBACK_ENABLED','false').lower()=='true' and secondary!=names[0]: names.append(secondary)
    for i,name in enumerate(names):
        remaining=deadline-time.monotonic()
        if remaining<=0: raise ProviderError('Deadline exceeded')
        try:
            code,model=generate(name,prompt,min(10 if len(names)>1 else 18,remaining))
            if time.monotonic()>deadline: raise ProviderError('Deadline exceeded')
            return dict(code=code,model=model,provider=name,fallback_used=bool(i),inference_latency_seconds=round(time.monotonic()-start,2))
        except ProviderError as e:
            if not e.retryable or i==len(names)-1: raise
