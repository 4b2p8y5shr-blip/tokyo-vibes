#!/usr/bin/env python3
"""Vérifie que game/ marchera une fois publié sur GitHub Pages, avant de pousser.
Ce que GitHub Pages change par rapport au serveur local :
  - le jeu est servi dans un sous-dossier (https://<compte>.github.io/<dépôt>/), pas à la racine ;
  - les noms de fichiers sont sensibles à la casse (Linux), contrairement à Windows ;
  - seuls les fichiers suivis par git sont publiés (.gitignore : game/splats/*.splat est exclu) ;
  - GitHub refuse les fichiers de plus de 100 Mo.
Le script sert game/ sous /tokyo-vibes/ avec ces règles, joue ~12 s dans Chromium (Playwright) et échoue s'il voit
une erreur JS, une requête locale en échec ou un fichier trop gros.
Prérequis : pip install playwright && playwright install chromium
Usage : python3 tools/check_pages.py   (SWIFTSHADER=1 sans GPU, CHROME=/chemin/chrome pour un autre navigateur)"""
import asyncio, fnmatch, functools, http.server, os, socketserver, sys, threading, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
GAME = os.path.join(ROOT, 'game')
PREFIX = '/tokyo-vibes/'
EXCLUDED = ['splats/*.splat']          # doit suivre .gitignore (chemins relatifs à game/)
MAX_FILE = 100 * 1024 * 1024


def published(rel):
    rel = rel.replace('\\', '/')
    return not any(fnmatch.fnmatch(rel, pat) for pat in EXCLUDED)


def exact_case(rel):
    """Vrai si chaque segment du chemin existe avec exactement cette casse (comme sur le serveur Linux de Pages)."""
    cur = GAME
    for seg in [s for s in rel.split('/') if s]:
        try:
            if seg not in os.listdir(cur):
                return False
        except (NotADirectoryError, FileNotFoundError):
            return False
        cur = os.path.join(cur, seg)
    return True


class PagesHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_head(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if not path.startswith(PREFIX):
            self.send_error(404, 'hors du site'); return None
        rel = path[len(PREFIX):] or 'index.html'
        if rel.endswith('/'):
            rel += 'index.html'
        if not exact_case(rel):
            self.send_error(404, 'casse différente ou fichier absent'); return None
        if not published(rel):
            self.send_error(404, 'exclu par .gitignore'); return None
        self.path = '/' + rel
        return super().send_head()


def serve():
    h = functools.partial(PagesHandler, directory=GAME)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd.server_address[1]


def static_checks():
    files, total, big = 0, 0, []
    for d, _, fs in os.walk(GAME):
        for f in fs:
            p = os.path.join(d, f); rel = os.path.relpath(p, GAME).replace('\\', '/')
            if not published(rel):
                continue
            s = os.path.getsize(p); files += 1; total += s
            if s > MAX_FILE:
                big.append((rel, s))
    print(f'fichiers publiés : {files}, {total / 1048576:.1f} Mo')
    for rel, s in big:
        print(f'  TROP GROS pour GitHub (> 100 Mo) : {rel} ({s / 1048576:.0f} Mo)')
    return not big


async def play(port):
    from playwright.async_api import async_playwright
    args = ['--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required']
    if os.environ.get('SWIFTSHADER'):
        args += ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
    errs, failed, local = [], [], set()
    async with async_playwright() as p:
        kw = {'args': args}
        if os.environ.get('CHROME'):
            kw['executable_path'] = os.environ['CHROME']
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        base = f'http://127.0.0.1:{port}{PREFIX}'
        pg.on('pageerror', lambda e: errs.append(str(e)))

        def on_resp(r):
            if r.url.startswith(base):
                local.add(r.url[len(base):].split('?')[0])
                if r.status >= 400:
                    failed.append(f'{r.status} {r.url[len(base):]}')
        pg.on('response', on_resp)
        pg.on('requestfailed', lambda r: failed.append(f'échec {r.url}'))
        await pg.goto(base)
        await pg.wait_for_function("!document.getElementById('play').disabled", timeout=240000)
        await pg.keyboard.press('Enter')
        await pg.keyboard.down('KeyW'); await pg.wait_for_timeout(6000); await pg.keyboard.up('KeyW')
        await pg.wait_for_timeout(6000)
        out = os.path.join(ROOT, 'build', 'shots'); os.makedirs(out, exist_ok=True)
        await pg.screenshot(path=os.path.join(out, 'pages.png'))
        await b.close()
    print(f'requêtes vers le site : {len(local)} fichiers distincts ; capture build/shots/pages.png')
    for f in failed:
        print('  REQUÊTE EN ÉCHEC :', f)
    for e in errs[:10]:
        print('  ERREUR JS :', e)
    return not errs and not failed


def main():
    ok = static_checks()
    ok = asyncio.run(play(serve())) and ok
    print('OK : prêt pour GitHub Pages' if ok else 'ÉCHEC : corriger avant de publier')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
