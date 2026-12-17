#!/usr/bin/env python3
"""Vérifie la syntaxe du module JS embarqué dans game/index.html (node --check).
Usage : python3 tools/check_syntax.py [chemin/index.html]"""
import re,subprocess,sys,tempfile,os
p=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),'..','game','index.html')
s=open(p,encoding='utf-8').read()
m=re.search(r'<script type="module">(.*?)</script>',s,re.S)
if not m: sys.exit('module <script type="module"> introuvable')
f=tempfile.NamedTemporaryFile('w',suffix='.mjs',delete=False,encoding='utf-8');f.write(m.group(1));f.close()
r=subprocess.run(['node','--check',f.name],capture_output=True,text=True);os.unlink(f.name)
print(r.stderr[:2000] or 'syntax ok');sys.exit(1 if r.returncode else 0)
