import os, json, secrets, socket, subprocess, time, urllib.request as u, pathlib, re, statistics, sys
from contextlib import contextmanager
os.chdir(pathlib.Path(__file__).parent)
key=secrets.token_hex(24)
client=u.build_opener(u.ProxyHandler({}))
@contextmanager
def engine():
    global url
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    with open(os.devnull,'w') as log:
        p=subprocess.Popen(['runtime/llama-server.exe','-m','model.gguf','--host','127.0.0.1','--port',str(port),'--api-key',key,'-c','2048','-t','4','-np','1','--no-ui'],stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(150):
                if p.poll()!=None: raise RuntimeError('Model server failed to start')
                try:
                    with client.open(u.Request(url+'/v1/models',headers={'Authorization':'Bearer '+key}),timeout=1):break
                except OSError as e:
                    if _==40: print(e)
                    time.sleep(.1)
            else: raise TimeoutError()
            yield
        finally:
            if p.poll()==None:p.terminate()
            p.wait()
def reply(q,history=(),lang='English'):
    prompt='You are Saarthi, a friendly companion for older adults. Reply in '+lang+' in one or two short, clear sentences. Never pretend to act, call, or set reminders. Avoid medical or financial advice. Say when unsure.'
    body=dict(messages=[dict(role='system',content=prompt),*history,dict(role='user',content=q)],stream=True,max_tokens=88,temperature=.22,repeat_penalty=1.12,cache_prompt=True)
    req=u.Request(url+'/v1/chat/completions',json.dumps(body).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+key})
    with client.open(req,timeout=40) as f:
        for line in f:
            if line.startswith(b'data: ') and b'[DONE]' not in line:
                delta=json.loads(line[6:])['choices'][0]['delta']
                if delta.get('content'): yield delta['content']
if __name__=='__main__':
    t=time.perf_counter
    start=t()
    with engine():
        print('load',round(t()-start,3))
        for q in ['Suggest a simple activity for a rainy day.','Give me a short riddle.','Tell me something about sparrows.']:
            start=t()
            it=reply(q)
            a=next(it)
            first=t()-start
            a+=''.join(it)
            print(round(first,3),round(t()-start,3),a.encode('ascii','replace'))

