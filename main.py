import os,json,urllib.request
U=os.environ['MAKEFUN_ENV_URL'];F='abcdefgh';X=[i%4*2+(i//4&1) for i in range(32)];Y=[i//4 for i in range(32)]
I={(x,y):4*y+(x-(y&1))//2 for y in range(8) for x in range(8) if (x+y)%2==0};D=((1,1),(-1,1),(1,-1),(-1,-1));A=[]
for i in range(32):A.append([(I.get((X[i]+dx,Y[i]+dy)),I.get((X[i]+2*dx,Y[i]+2*dy))) for dx,dy in D])
T={};N=0;LIMIT=20000
class Stop(Exception):pass
def req(p,d):
 r=urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={'content-type':'application/json'});return json.load(urllib.request.urlopen(r))
def sq(i):return F[X[i]]+str(Y[i]+1)
def path(s):return [I[(F.index(s[i]),int(s[i+1])-1)] for i in range(0,len(s),2)]
def crown(z,i):return z.upper() if z.islower() and Y[i]==(7 if z=='b' else 0) else z
def capture(p):return len(p)>1 and abs(X[p[1]]-X[p[0]])==2
def apply(b,p):
 b=list(b);z=b[p[0]];b[p[0]]='.'
 for a,c in zip(p,p[1:]):
  if abs(X[c]-X[a])==2:b[I[((X[a]+X[c])//2,(Y[a]+Y[c])//2)]]='.'
 b[p[-1]]=crown(z,p[-1]);return ''.join(b)
def jumps(b,i):
 z=b[i];k=z.isupper();q=z.lower()=='w';out=[]
 def go(b,a,c,seen):
  ok=0
  for j,(m,e) in enumerate(A[a]):
   if not k and D[j][1]!=(-1 if q else 1):continue
   if m is not None and e is not None and b[m]!='.' and b[m].lower()!=z.lower() and b[e]=='.' and m not in seen:
    ok=1;nb=list(b);nb[a]=nb[m]='.';nb[e]=crown(z,e)
    if not k and Y[e]==(0 if q else 7):out.append((c+[e],''.join(nb)))
    else:go(''.join(nb),e,c+[e],seen|{m})
  if not ok and len(c)>1:out.append((c,b))
 go(b,i,[i],set());return out
def rank(m):
 p,b=m;return(-capture(p),-len(p),-b[p[-1]].isupper(),-abs(X[p[-1]]-3.5),sq(p[-1]),tuple(p))
def moves(b,q):
 j=[];s=[];who='w' if q else 'b'
 for i,z in enumerate(b):
  if z=='.' or z.lower()!=who:continue
  j+=jumps(b,i)
  if j:continue
  for k,(e,_) in enumerate(A[i]):
   if z.isupper() or D[k][1]==(-1 if q else 1):
    if e is not None and b[e]=='.':s.append(([i,e],apply(b,[i,e])))
 return sorted(j or s,key=rank)
def ev(b,q):
 v=nb=nw=0
 for i,z in enumerate(b):
  if z=='.':continue
  black=z.lower()=='b';king=z.isupper();n=150 if king else 100
  if not king:n+=5*(Y[i] if black else 7-Y[i])
  n+=8*(3-abs(3.5-X[i]));n+=5 if X[i] in (0,7) else 0
  v+=n if black else -n
  if z.lower()=='b':nb+=1
  else:nw+=1
 d=nb-nw;v+=d*abs(d)*3
 return v if not q else -v
def neg(b,q,d,a=-99999,z=99999):
 global N
 if N>=LIMIT:raise Stop
 N+=1;k=(b,q,d);aa=a;t=T.get(k)
 if t:
  v,f=t
  if not f:return v
  if f==1:a=max(a,v)
  else:z=min(z,v)
  if a>=z:return v
 ms=moves(b,q)
 if not ms:return -30000
 if d<=0:
  if not capture(ms[0][0]):return ev(b,q)
  best=-99999
  for p,n in ms:
   v=-neg(n,1-q,0,-z,-a);best=max(best,v);a=max(a,v)
   if a>=z:break
  T[k]=(best,1 if best>=z else 2 if best<=aa else 0);return best
 best=-99999
 for p,n in ms:
  v=-neg(n,1-q,d-1,-z,-a)
  if v>best:best=v
  if v>a:a=v
  if a>=z:break
 T[k]=(best,1 if best>=z else 2 if best<=aa else 0);return best
def root(b,q,depth,order):
 a=-99999;best=None;bv=-99999
 for s,p,n in order:
  v=-neg(n,1-q,depth-1,-99999,-a)
  if v>bv:bv=v;best=s
  a=max(a,v)
 return best,bv
def choose(g):
 global T,N
 b=g['position'].split()[0];q=g['position'].split()[1]=='w';lm=g['legal_moves']
 if len(lm)==1:return lm[0]
 z=[]
 for s in lm:
  p=path(s);z.append((s,p,apply(b,p)))
 z.sort(key=lambda x:rank((x[1],x[2])))
 best=z[0][0];T={};N=0
 for d in range(1,10):
  order=sorted(z,key=lambda x:(x[0]!=best,rank((x[1],x[2]))))
  try:
   bm,_=root(b,q,d,order);best=bm
  except Stop:break
 return best
while 1:
 g=req('/game',{})
 if g['status']=='done':break
 while g['status']=='your_move':g=req('/move',{'game':g['game'],'move':choose(g)})
