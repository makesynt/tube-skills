import os,sys,glob,threading,time,base64,re
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
class Files(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
 def do_POST(self):
  assert re.fullmatch(r'/[0-9]{4}.jpg',self.path)
  raw=self.rfile.read(int(self.headers['Content-Length']))
  assert raw[:2]==b'\xff\xd8'
  dest=out/self.path[1:]
  dest.write_bytes(raw)
  self.send_response(200);self.end_headers()
out=Path(os.getenv('OUT','draft'));out.mkdir(exist_ok=True)
s=ThreadingHTTPServer(('127.0.0.1',0),Files)
threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 cached=glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-1248/*/chrome-headless-shell'))
 ex=os.environ.get('BIN') or next(iter(cached),None)
 br=p.chromium.launch(executable_path=ex,headless=True,args=['--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface','--enable-gpu','--ignore-gpu-blocklist','--disable-gpu-watchdog','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding'])
 pg=br.new_page(viewport={'width':960,'height':540})
 pg.on('console',lambda m:print(m.type,m.text[:3000],flush=True) if m.type!='warning' else None)
 pg.on('pageerror',lambda e:print('ERROR',e,flush=True))
 pg.goto(f'http://127.0.0.1:{s.server_port}/index.html?w={os.getenv("W","992")}&ss={os.getenv("SS","1.2")}&samples={os.getenv("S","1")}')
 pg.wait_for_function('window.snap!==undefined',timeout=30000)
 start=time.time();count=0
 for v in sys.argv[1:]:
  arg=list(map(int,v.split(':')))
  for i in (range(*arg) if len(arg)>1 else arg):
   if (out/f'{i:04}.jpg').exists() and os.getenv("KEEP"):continue
   result=pg.evaluate('i=>window.snap(i)',i)
   count+=1
   if count<5 or count%16==0:print(i,result,round(time.time()-start,1),flush=True)
 print('done',count,round(time.time()-start,1))
 br.close()
s.shutdown()
