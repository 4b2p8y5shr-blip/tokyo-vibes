#!/usr/bin/env python3
"""Test de fumée Playwright : sert build/debug/, lance la partie, exécute des étapes, capture des écrans,
et échoue s'il y a des erreurs JS (pageerror).
Prérequis : pip install playwright pillow && playwright install chromium ; puis tools/make_debug_build.py
Usage :
  python3 tools/smoke_test.py                       # charge, joue 8 s, capture 'start'
  python3 tools/smoke_test.py steps.json            # étapes [["nom","code js",attente_ms],...] ; nom commençant par _ = pas de capture
Options env : CHROME=/chemin/chrome (sinon Chromium de Playwright), SWIFTSHADER=1 (rendu logiciel sans GPU)"""
import asyncio,json,os,sys,threading,functools,http.server,socketserver
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));WEB=os.path.join(ROOT,'build','debug');OUT=os.path.join(ROOT,'build','shots')
def serve():
  class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
  h=functools.partial(Q,directory=WEB)
  httpd=socketserver.TCPServer(('127.0.0.1',0),h);threading.Thread(target=httpd.serve_forever,daemon=True).start();return httpd.server_address[1]
async def main():
  from playwright.async_api import async_playwright
  steps=json.load(open(sys.argv[1])) if len(sys.argv)>1 else [["_wait","1",8000],["start","1",500]]
  os.makedirs(OUT,exist_ok=True);port=serve()
  args=['--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']
  if os.environ.get('SWIFTSHADER'):args+=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
  async with async_playwright() as p:
    kw={'args':args};
    if os.environ.get('CHROME'):kw['executable_path']=os.environ['CHROME']
    b=await p.chromium.launch(**kw);pg=await b.new_page(viewport={'width':1280,'height':720});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(f'http://127.0.0.1:{port}/index.html')
    await pg.wait_for_function("!document.getElementById('play').disabled",timeout=240000)
    await pg.keyboard.press('Enter');await pg.wait_for_timeout(1500)
    for n,js,w in steps:
      r=await pg.evaluate(js)
      if r not in (None,1,True):print(n,'=>',r)
      await pg.wait_for_timeout(w)
      if not n.startswith('_'):await pg.screenshot(path=os.path.join(OUT,n+'.png'));print('capture',os.path.join(OUT,n+'.png'))
    await b.close()
  if errs:print('ERREURS JS :',*errs[:10],sep='\n  ');sys.exit(1)
  print('OK, aucune erreur JS')
asyncio.run(main())
