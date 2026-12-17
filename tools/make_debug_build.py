#!/usr/bin/env python3
"""Construit build/debug/ : copie de game/ + crochets de test.
  - window.__camOv=[px,py,pz, lx,ly,lz, fov]  force la camÃƒÂ©ra (null pour rendre la main)
  - window.__noRender=true                     saute le rendu (simulation plus rapide en headless)
  - window.__dbg                               accÃƒÂ¨s aux objets internes du jeu (getters)
  --local-three : remplace le CDN jsDelivr par /node_modules/three (faire `npm i three@0.160.0` dans build/debug/)
Usage : python3 tools/make_debug_build.py [--local-three]"""
import os,re,shutil,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
SRC=os.path.join(ROOT,'game');DST=os.path.join(ROOT,'build','debug')
if os.path.exists(DST):
  for n in os.listdir(DST):
    if n!='node_modules':
      q=os.path.join(DST,n);shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
os.makedirs(DST,exist_ok=True)
for n in os.listdir(SRC):
  a=os.path.join(SRC,n);b=os.path.join(DST,n)
  shutil.copytree(a,b) if os.path.isdir(a) else shutil.copy(a,b)
p=os.path.join(DST,'index.html');s=open(p,encoding='utf-8').read()
if '--local-three' in sys.argv:
  s=s.replace('https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js','/node_modules/three/build/three.module.js').replace('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/','/node_modules/three/examples/jsm/')
A=" sky.position.copy(camera.position);RLF.tick();composer.render();\n"
assert s.count(A)==1,'ancre de rendu introuvable : mettre ÃƒÂ  jour make_debug_build.py'
s=s.replace(A," if(window.__camOv){const c=window.__camOv;camera.position.set(c[0],c[1],c[2]);camera.lookAt(c[3],c[4],c[5]);if(c[6]){camera.fov=c[6];camera.updateProjectionMatrix()}updVis(clock.elapsedTime)}\n sky.position.copy(camera.position);RLF.tick();if(!window.__noRender)composer.render();\n",1)
NAMES="S Pl hero cars traffic peds shops RNET SJ BLD START WANT PCARS COPS spawnPolice wantedAdd GFX applyGfx cheatPlaces cheatTeleport action openBigMap openCheat SHK railB SUBWAY ARM WPN ach ACHS gifts PARK WILD TC POLICE renderer scene PLT KBT SPL STR GLB KB lamps vend bEdges roadGap nearRoad KBN GLV TYPES makeCar placeCar PAL GY GYST GYB SLST CONS HALO GATES NTRAF aframes props BST BPL TANKS SUBE SUBST L2ST SCR TERR SFC HFC FAC STA staLocal VIAB HELI heliTop TTOWER KTW KBTS solids solidsNear inSolid free aoP sunL composer GYST GYT GYR CHK trees CULL camera MAPV MB KING boardCar nearestCar RFD RAILS groundY RLF LVL LAY XW SWO PEDE INTS edgeAt CRW PDENS PHOT crowdTick alleys outB swPt swLim pedEdgeRandom paintCity mapBg MBX0 MBZ0 MSCL MBG MX0 MX1 MZ0 MZ1 buildPOI SHOPEMO PARKPOLY carLens pedRedL pedBlueL lampBulb lampPool lampPole lampObjs SH PH CS csZones initAudio AC master WET RFX gradeP smaaP fxaaP UMB PDEN".split()
dbg='window.__dbg={'+','.join(f'get {n}(){{return {n}}}' for n in NAMES)+'};'
assert s.count('\nloop();')==1,'ancre loop() introuvable'
s=s.replace('\nloop();','\n'+dbg+'\nloop();',1)
open(p,'w',encoding='utf-8').write(s);print('debug build ->',DST)

