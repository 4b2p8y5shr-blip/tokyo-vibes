import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
d=json.load(open('shinjuku.json'));fig,ax=plt.subplots(figsize=(14,14))
for b in d['far']:
  p=b['p'];ax.add_patch(Polygon(list(zip(p[0::2],p[1::2])),fc='#ccc',ec='none'))
for pk in d['parks']:
  p=pk['p'];ax.add_patch(Polygon(list(zip(p[0::2],p[1::2])),fc='#bfe3b0',ec='none'))
for b in d['bld']:
  p=b['p'];ax.add_patch(Polygon(list(zip(p[0::2],p[1::2])),fc=plt.cm.viridis(min(1,b['h']/120)),ec='k',lw=.2))
for r in d['rail']:
  p=r['p'];ax.plot(p[0::2],p[1::2],color='#a33' if r['t']=='rail' else '#e9a',lw=.6)
C={'trunk':'#e55','primary':'#f90','secondary':'#fc3','tertiary':'#ffa','unclassified':'#fff','residential':'#fff','living_street':'#dfd'}
for r in d['roads']:
  p=r['p'];ax.plot(p[0::2],p[1::2],color='#555',lw=r['w']*.55+.6,solid_capstyle='round');ax.plot(p[0::2],p[1::2],color=C[r['c']],lw=r['w']*.55,solid_capstyle='round')
for r in d['peds']:ax.plot(r[0::2],r[1::2],color='#9cf',lw=2)
done=set()
for r in d['roads']:
  if r['en'] and r['en'] not in done and len(r['p'])>=4:
    done.add(r['en']);p=r['p'];m=len(p)//4*2;ax.text(p[m],p[m+1],r['en'],fontsize=7,color='b')
for k,v in d['labels'].items():ax.text(v['x'],v['z'],v['en'],fontsize=8,color='r',weight='bold')
for t in d['trees']:ax.plot(t[0],t[1],'g.',ms=2)
ax.set_xlim(-560,560);ax.set_ylim(560,-560);ax.set_aspect('equal');ax.plot([-500,500,500,-500,-500],[-500,-500,500,500,-500],'r--',lw=1)
plt.savefig('preview.png',dpi=90,bbox_inches='tight')
