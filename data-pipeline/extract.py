import json,math,collections
import os,sys
OE=os.environ.get('OE_DIR','/tmp/osm/oe').rstrip('/')+'/';lon0,lat0=139.6965,35.6685
CX,CY,H=650.0,2600.0,500.0
def P(lon,lat):return ((lon-lon0)*111320*math.cos(math.radians(lat0)),(lat-lat0)*110946)
def G(x,y):return (round(x-CX,1),round(CY-y,1))   # game frame: X east, Z south
inbox=lambda x,y,m=0:abs(x-CX)<=H+m and abs(y-CY)<=H+m
g=json.load(open(OE+'web/data/shinjuku/game.json'))
# ---------- roads ----------
DEFL={'trunk':3,'primary':2,'secondary':2,'tertiary':1,'unclassified':1,'residential':1,'living_street':1}
roads=[]
for r in g['paths']['road']:
  c=r['c']
  if c=='motorway':continue
  pts=[(r['p'][i]/10,r['p'][i+1]/10) for i in range(0,len(r['p']),3)]
  if not any(inbox(x,y,40) for x,y in pts):continue
  roads.append({'c':c,'o':1 if r.get('o') else 0,'nl':r.get('nl'),'v':r.get('v',9),'pts':pts,'bridge':'tb' in r})
# ---------- split into graph edges ----------
key=lambda p:(round(p[0]*10),round(p[1]*10))
cnt=collections.Counter()
for r in roads:
  ks=[key(p) for p in r['pts']]
  for i,k in enumerate(ks):cnt[k]+= 2 if i in(0,len(ks)-1) else 1
edges=[]
for r in roads:
  cur=[r['pts'][0]]
  for i in range(1,len(r['pts'])):
    cur.append(r['pts'][i])
    if cnt[key(r['pts'][i])]>=2 or i==len(r['pts'])-1:
      if len(cur)>=2:edges.append({**{k:v for k,v in r.items() if k!='pts'},'pts':cur})
      cur=[r['pts'][i]]
print('edges',len(edges))
# ---------- names ----------
named=[]
d=json.load(open(OE+'cities/shinjuku/kabukicho_osm.json'))
for w in d['ways']:
  t=w.get('tags',{})
  if t.get('highway') in('trunk','primary','secondary','tertiary','unclassified','residential','living_street','pedestrian','service','primary_link','secondary_link') and 'name' in t and ';' not in t['name']:
    named.append((t['name'],t.get('name:en'),[P(*ll) for ll in w['ll']]))
mi=json.load(open(os.environ.get('MICHI_DIR','/tmp/osm/michi').rstrip('/')+'/public/data/modern/shinjuku-osm.geojson'))
EN={'甲州街道':'Koshu-kaido','新宿通り':'Shinjuku-dori','靖国通り':'Yasukuni-dori','明治通り':'Meiji-dori','青梅街道':'Ome-kaido','小滝橋通り':'Otakibashi-dori','花道通り':'Hanamichi-dori','区役所通り':'Kuyakusho-dori','新宿区役所通り':'Kuyakusho-dori','職安通り':'Shokuan-dori','御苑大通り':'Gyoen-odori','仲通り':'Naka-dori','花園通り':'Hanazono-dori','末広通り':'Suehiro-dori','セントラルロード':'Central Road','歌舞伎町一番街通り':'Kabukicho Ichibangai','歌舞伎町 さくら通り':'Sakura-dori','歌舞伎町さくら通り':'Sakura-dori','新宿中央通り':'Shinjuku Chuo-dori','西武新宿駅前通り':'Seibu-Shinjuku Ekimae-dori','思い出横丁':'Omoide Yokocho','新宿停車場前線':'Shinjuku Station Front','武蔵野通り':'Musashino-dori','新宿武蔵野通り':'Musashino-dori','歌舞伎町東通り':'Kabukicho Higashi-dori','旧青梅街道':'Kyu-Ome-kaido'}
for f in mi['features']:
  if f['geometry']['type']=='LineString' and f['properties'].get('name'):
    named.append((f['properties']['name'],None,[P(*ll) for ll in f['geometry']['coordinates']]))
def segd(px,py,ax,ay,bx,by):
  dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
  t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L));qx,qy=ax+t*dx,ay+t*dy;return math.hypot(px-qx,py-qy),(dx,dy)
def samples(pts,step=4):
  out=[]
  for i in range(len(pts)-1):
    (ax,ay),(bx,by)=pts[i],pts[i+1];n=max(1,int(math.hypot(bx-ax,by-ay)/step))
    for k in range(n):out.append((ax+(bx-ax)*(k+.5)/n,ay+(by-ay)*(k+.5)/n,bx-ax,by-ay))
  return out
for e in edges:
  S=samples(e['pts']);best=None
  for nm,en,pl in named:
    ok=0
    for (px,py,dx,dy) in S:
      bd=1e9;bdir=None
      for i in range(len(pl)-1):
        dd,dr=segd(px,py,*pl[i],*pl[i+1])
        if dd<bd:bd,bdir=dd,dr
      if bd<9:
        L1=math.hypot(dx,dy)*math.hypot(*bdir)
        if L1>0 and abs(dx*bdir[0]+dy*bdir[1])/L1>.9:ok+=1
    sc=ok/len(S)
    if sc>.6 and (best is None or sc>best[0]):best=(sc,nm,en)
  if best:e['n']=best[1];e['en']=EN.get(best[1]) or best[2]
# propagate along continuous same-class roads
def ends(e):return key(e['pts'][0]),key(e['pts'][-1])
at=collections.defaultdict(list)
for i,e in enumerate(edges):
  a,b=ends(e);at[a].append(i);at[b].append(i)
def dirAt(e,k):
  p=e['pts']
  if key(p[0])==k:a,b=p[0],p[1]
  else:a,b=p[-1],p[-2]
  L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1;return ((b[0]-a[0])/L,(b[1]-a[1])/L)
RANK={'trunk':5,'primary':4,'secondary':3,'tertiary':2}
for it in range(40):
  ch=0
  for i,e in enumerate(edges):
    if e.get('n') or RANK.get(e['c'],0)<2:continue
    for k in ends(e):
      d1=dirAt(e,k)
      for j in at[k]:
        o=edges[j]
        if j==i or not o.get('n') or RANK.get(o['c'],0)<2:continue
        d2=dirAt(o,k)
        if d1[0]*d2[0]+d1[1]*d2[1]<-.93:e['n']=o['n'];e['en']=o.get('en');ch+=1;break
      if e.get('n'):break
  if not ch:break
nn=collections.Counter(e.get('n') for e in edges);print(nn.most_common(30))
# ---------- export roads ----------
W={'trunk':3.3,'primary':3.2,'secondary':3.1,'tertiary':3.0,'unclassified':2.6,'residential':2.5,'living_street':2.4}
out_roads=[]
for e in edges:
  lanes=e['nl'] or DEFL[e['c']]
  w=lanes*W[e['c']]+(.6 if e['o'] else 0) if e['o'] else lanes*2*W[e['c']]
  if e['c'] in('unclassified','residential','living_street') and not e['o']:w=min(w,5.6)
  if e['c'] in('unclassified','residential','living_street') and e['o']:w=min(w,4.2)
  pts=[c for p in e['pts'] for c in G(*p)]
  out_roads.append({'c':e['c'],'o':e['o'],'l':lanes,'w':round(w,1),'v':e['v'],'n':e.get('n',''),'en':e.get('en') or '','b':1 if e['bridge'] else 0,'p':pts})
# ---------- pedestrian streets ----------
peds=[]
for r in g['paths']['foot']:
  if r['c'] not in('pedestrian','living_street'):continue
  pts=[(r['p'][i]/10,r['p'][i+1]/10) for i in range(0,len(r['p']),3)]
  if any(inbox(x,y,10) for x,y in pts):peds.append([c for p in pts for c in G(*p)])
# ---------- buildings ----------
b=json.load(open(OE+'web/data/shinjuku/buildings.json'))
bf=b['fields']
def dp(pts,eps):
  if len(pts)<4:return pts
  a,bq=pts[0],pts[-1];md,mi2=0,0
  for i in range(1,len(pts)-1):
    dd,_=segd(pts[i][0],pts[i][1],a[0],a[1],bq[0],bq[1])
    if dd>md:md,mi2=dd,i
  if md<eps:return [a,bq]
  return dp(pts[:mi2+1],eps)[:-1]+dp(pts[mi2:],eps)
def area(pts):
  return .5*sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
bl=[];far=[]
for s in b['s']:
  row=b['b'][s[0]];ring=s[4];pts=[(ring[i]/10,ring[i+1]/10) for i in range(0,len(ring),2)]
  cx=sum(p[0] for p in pts)/len(pts);cy=sum(p[1] for p in pts)/len(pts)
  top=s[3]/10;mn=s[2]/10
  if top<2.5:continue
  if inbox(cx,cy,-2):
    sp=dp(pts+[pts[0]],.25)[:-1]
    if len(sp)<3:continue
    A=area(sp)
    if abs(A)<6:continue
    if A<0:sp=sp[::-1]
    bl.append({'h':round(top,1),'m':round(mn,1),'n':row[0],'k':row[1],'wc':row[7],'rc':row[8],'p':[c for p in sp for c in G(*p)]})
  elif top>40 and math.hypot(cx-CX,cy-CY)<2300 and mn<1:
    sp=dp(pts+[pts[0]],1.5)[:-1]
    if len(sp)<3:continue
    A=area(sp)
    if A<0:sp=sp[::-1]
    far.append({'h':round(top,1),'p':[round(c) for p in sp for c in G(*p)]})
print('buildings',len(bl),'far',len(far))
# ---------- rail ----------
rail=[]
for w in d['ways']:
  t=w.get('tags',{})
  if t.get('railway') in('rail','platform') and t.get('layer','0') in('0','1') and t.get('tunnel')!='yes':
    rail.append({'t':t['railway'],'p':[c for ll in w['ll'] for c in G(*P(*ll))]})
print('rail',len(rail))
# ---------- parks, trees ----------
pl=json.load(open(OE+'web/data/shinjuku/places.json'))
parks=[]
for p in pl['places']:
  for poly in p['polygons']:
    ring=poly[0];pts=[(ring[i]/10,ring[i+1]/10) for i in range(0,len(ring),2)]
    if any(inbox(x,y,0) for x,y in pts):parks.append({'n':p['name'],'p':[c for q in dp(pts,1) for c in G(*q)]})
T=pl['trees'];trees=[]
for i in range(0,len(T),4):
  x,y=T[i]/10,T[i+1]/10
  if inbox(x,y,-1):trees.append([*G(x,y),T[i+3]])
print('parks',len(parks),'trees',len(trees))
# ---------- named places ----------
LBL={'east':('新宿駅 東口','Shinjuku Station East Exit',402,2620),'alta':('新宿アルタ','Studio Alta',434,2688),'kabukicho':('歌舞伎町','Kabukicho',408,2866),'ichibangai':('歌舞伎町一番街','Kabukicho Ichibangai',405,2796),
 'goldengai':('ゴールデン街','Golden Gai',733,2829),'nichome':('新宿二丁目','Shinjuku 2-chome',1059,2441),'isetan':('伊勢丹','Isetan',756,2592),'toho':('新宿東宝ビル','Toho Building (Godzilla)',499,2979),
 'kbtower':('東急歌舞伎町タワー','Tokyu Kabukicho Tower',375,3038),'sanchome':('新宿三丁目駅','Shinjuku-sanchome Sta.',905,2441),'gyoen':('新宿御苑','Shinjuku Gyoen',1000,2150),'omoide':('思い出横丁','Omoide Yokocho',290,2700)}
labels={k:{'ja':v[0],'en':v[1],'x':G(v[2],v[3])[0],'z':G(v[2],v[3])[1]} for k,v in LBL.items()}
out={'src':'© OpenStreetMap contributors (ODbL) · Overture Maps (ODbL) · MLIT Project PLATEAU (CC BY 4.0) — via open-earth-3d','half':H,'roads':out_roads,'peds':peds,'bld':bl,'far':far,'rail':rail,'parks':parks,'trees':trees,'labels':labels}
s=json.dumps(out,ensure_ascii=False,separators=(',',':'))
open(sys.argv[1] if len(sys.argv)>1 else 'shinjuku.json','w').write(s);print('bytes',len(s))
