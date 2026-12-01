import os,json,urllib.request,urllib.error
D=[(1,1),(-1,1),(1,-1),(-1,-1)]
XY=[]
for r in range(8):
 for f in ([0,2,4,6] if r%2==0 else [1,3,5,7]):XY.append((f,r))
NM=['abcdefgh'[x]+str(y+1) for y in range(8) for x in range(8)]
def parse(p):
 a=p.split();b=[0]*64
 for i,c in enumerate(a[0]):
  x,y=XY[i];b[y*8+x]={'b':1,'B':2,'w':-1,'W':-2}.get(c,0)
 return b,(1 if a[1]=='b' else -1),int(a[2])
def pm(s):
 return tuple((ord(s[i])-97)+(int(s[i+1])-1)*8 for i in range(0,len(s),2))
def ms(m):return ''.join(NM[i] for i in m)
def gen(b,s):
 caps=[]
 def jmp(x,y,p,path):
  found=0;ds=D if abs(p)==2 else [(1,s),(-1,s)]
  for dx,dy in ds:
   mx,my,lx,ly=x+dx,y+dy,x+2*dx,y+2*dy
   if 0<=lx<8 and 0<=ly<8 and b[my*8+mx]*s<0 and b[ly*8+lx]==0:
    found=1;mid=my*8+mx;cap=b[mid];b[mid]=0;b[y*8+x]=0;b[ly*8+lx]=p
    if abs(p)==1 and ly==(7 if s>0 else 0):caps.append(path+(ly*8+lx,))
    else:jmp(lx,ly,p,path+(ly*8+lx,))
    b[mid]=cap;b[y*8+x]=p;b[ly*8+lx]=0
  if not found and len(path)>1:caps.append(path)
 for i,p in enumerate(b):
  if p*s>0:jmp(i%8,i//8,p,(i,))
 if caps:return caps
 out=[]
 for i,p in enumerate(b):
  if p*s>0:
   x,y=i%8,i//8;ds=D if abs(p)==2 else [(1,s),(-1,s)]
   for dx,dy in ds:
    nx,ny=x+dx,y+dy
    if 0<=nx<8 and 0<=ny<8 and b[ny*8+nx]==0:out.append((i,ny*8+nx))
 return out
def iscap(m):return abs(m[1]%8-m[0]%8)==2
def app(b,m):
 nb=b[:];p=nb[m[0]];nb[m[0]]=0
 for a,c in zip(m,m[1:]):
  if abs(c%8-a%8)==2:nb[(a+c)//2]=0
 if abs(p)==1 and (m[-1]//8==(7 if p>0 else 0)):p*=2
 nb[m[-1]]=p;return nb
def ev(b,s):
 sc=0;n=0
 for i,p in enumerate(b):
  if p:
   n+=1;x,y=i%8,i//8;sg=1 if p>0 else -1
   if abs(p)==1:
    adv=y if p>0 else 7-y
    v=100+adv*6+(4 if 2<=x<=5 and 2<=y<=5 else 0)+(3 if adv==0 else 0)
   else:v=185+(min(x,7-x)+min(y,7-y))*3
   sc+=sg*v
 sc+=sc*(24-n)//10
 return sc*s
class Stop(Exception):pass
TT={};nodes=0;budget=30000
def order(b,mv,ttm):
 def k(m):
  v=0
  if m==ttm:v+=100000
  if iscap(m):v+=1000*len(m)
  if abs(b[m[0]])==1 and m[-1]//8 in(0,7):v+=50
  return -v
 return sorted(mv,key=k)
def srch(b,s,nc,d,al,be,ply):
 global nodes
 nodes+=1
 if nodes>budget:raise Stop()
 if nc>=40:return 0
 mv=gen(b,s)
 if not mv:return -100000+ply
 cap=iscap(mv[0])
 if d<=0 and not cap:return ev(b,s)
 key=(tuple(b),s);ttm=None;al0=al
 e=TT.get(key)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1:al=max(al,e[1])
  else:be=min(be,e[1])
  if al>=be:return e[1]
  ttm=e[3]
 best=-10**9;bm=mv[0]
 for m in order(b,mv,ttm):
  v=-srch(app(b,m),-s,0 if cap else nc+1,d-1,-be,-al,ply+1)
  if v>best:best,bm=v,m
  if v>al:al=v
  if al>=be:break
 fl=0 if al0<best<be else (1 if best>=be else 2)
 TT[key]=(d,best,fl,bm)
 return best
def choose(pos,legal):
 global nodes,budget
 b,s,nc=parse(pos)
 mv=[pm(x) for x in legal] if legal else gen(b,s)
 if not mv:return legal[0] if legal else ''
 if len(mv)==1:return ms(mv[0])
 n=sum(1 for p in b if p)
 budget=45000 if n<=10 else 16000
 if len(TT)>200000:TT.clear()
 best=mv[0]
 cap=iscap(mv[0]);nodes=0
 try:
  for d in range(3,40):
   bs=-10**9;bm=mv[0];al=-10**9
   for m in order(b,mv,best):
    v=-srch(app(b,m),-s,0 if cap else nc+1,d-1,-10**9,-al,1)
    if v>bs:bs,bm=v,m
    if v>al:al=v
   best=bm
 except Stop:pass
 r=ms(best)
 return r if (not legal or r in legal) else legal[0]
def post(base,path,obj):
 q=urllib.request.Request(base+path,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(q,timeout=8) as r:return json.loads(r.read().decode())
def main():
 base=os.environ.get('MAKEFUN_ENV_URL','http://store:8080')
 a=post(base,'/game',{})
 while a.get('status')!='done':
  if a.get('status')=='your_move':
   legal=a.get('legal_moves') or []
   mv=choose(a['position'],legal)
   try:a=post(base,'/move',{'game':a['game'],'move':mv})
   except Exception:
    ok=0
    for m in legal:
     if m==mv:continue
     try:a=post(base,'/move',{'game':a['game'],'move':m});ok=1;break
     except Exception:pass
    if not ok:return
  else:a=post(base,'/game',{})
if __name__=='__main__':main()
