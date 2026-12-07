import os,json,time,urllib.request
U=os.environ["MAKEFUN_ENV_URL"].rstrip("/")
SQ=[(f,r) for r in range(8) for f in range(8) if (f+r)%2==0]
IX={s:i for i,s in enumerate(SQ)}
ST=[];JP=[]
for f,r in SQ:
 st=[];jp=[]
 for df,dr in [(1,1),(-1,1),(1,-1),(-1,-1)]:
  a=IX.get((f+df,r+dr),-1);st.append(a)
  jp.append((a,IX.get((f+2*df,r+2*dr),-1)))
 ST.append(st);JP.append(jp)
VAL=[]
for f,r in SQ:VAL.append((100+r*4+(3-abs(3.5-f))*2,100+(7-r)*4+(3-abs(3.5-f))*2))
def post(p,d):
 q=urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={"Content-Type":"application/json"})
 return json.load(urllib.request.urlopen(q,timeout=30))
def gen(b,side):
 caps=[];steps=[]
 dirs=(0,1) if side=="b" else (2,3)
 for i,p in enumerate(b):
  if p=="." or p.lower()!=side:continue
  ds=(0,1,2,3) if p.isupper() else dirs
  for d in ds:
   a=ST[i][d]
   if a>=0 and b[a]==".":steps.append(((i,a),b[:i]+"."+b[i+1:a]+(side.upper() if p==side and SQ[a][1]==(7 if side=="b" else 0) else p)+b[a+1:] if a>i else b[:a]+(side.upper() if p==side and SQ[a][1]==(7 if side=="b" else 0) else p)+b[a+1:i]+"."+b[i+1:]))
  def jump(bd,pos,path):
   found=False
   for d in ds:
    mi,li=JP[pos][d]
    if mi>=0 and li>=0:
     q=bd[mi]
     if q!="." and q.lower()!=side and bd[li]==".":
      found=True;nb=list(bd);nb[pos]=".";nb[mi]="."
      if p==side and SQ[li][1]==(7 if side=="b" else 0):
       nb[li]=side.upper();caps.append((tuple(path+[li]),"".join(nb)))
      else:
       nb[li]=p;jump("".join(nb),li,path+[li])
   if not found and len(path)>1:caps.append((tuple(path),bd))
  jump(b,i,[i])
 return (caps,True) if caps else (steps,False)
def ev(b,side):
 s=0
 for i,p in enumerate(b):
  if p==".":continue
  v=300 if p.isupper() else VAL[i][0 if p=="b" else 1]
  s+=v if p.lower()==side else -v
 return s
def search(b,side,turn,depth,alpha,beta,dead):
 if time.time()>dead:raise TimeoutError
 ms,cap=gen(b,turn)
 if not ms:return (-99999 if turn==side else 99999),None
 if depth<=0 and (not cap or depth<=-6):return ev(b,side),None
 nxt="w" if turn=="b" else "b";best=None
 if turn==side:
  val=-10**9
  for path,nb in ms:
   v,_=search(nb,side,nxt,depth-1,alpha,beta,dead)
   if v>val:val,best=v,path
   if val>alpha:alpha=val
   if alpha>=beta:break
  return val,best
 val=10**9
 for path,nb in ms:
  v,_=search(nb,side,nxt,depth-1,alpha,beta,dead)
  if v<val:val,best=v,path
  if val<beta:beta=val
  if alpha>=beta:break
 return val,best
def name(path):return "".join(chr(97+SQ[i][0])+str(SQ[i][1]+1) for i in path)
while True:
 g=post("/game",{})
 if g.get("status")=="done":break
 while g.get("status")=="your_move":
  pos=g["position"].split();board,side=pos[0],pos[1]
  legal=g.get("legal_moves") or []
  if len(legal)<=1:mv=legal[0] if legal else None
  else:
   dead=time.time()+0.4;best=None
   try:
    for d in range(2,16):
     _,path=search(board,side,side,d,-10**9,10**9,dead)
     if path:best=path
     if time.time()>dead-0.03:break
   except TimeoutError:pass
   mv=name(best) if best else legal[0]
   if mv not in legal:mv=legal[0]
  g=post("/move",{"game":g["game"],"move":mv})
