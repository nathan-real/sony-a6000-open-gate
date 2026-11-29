import sys; sys.path.insert(0,'tools')
from fw import *; import build_b as bb
from check_b import mk,call,LIT,nv,sel
f,S,H,m,D2,M=bb.f,bb.S,bb.H,bb.m,bb.D2,bb.M
print('marge f22',m,'f1f4',D2)
for o,g in ((0x3a8,lambda k:m[k]+H[k]-1),(0x3b0,lambda k:m[k]+H[k]-1),(0x3b8,lambda k:m[k]+H[k]-1),(0x42a,lambda k:m[k]+H[k]-1),(0x1f0,lambda k:S[k]//(1+D2[k])-1),(0x1e8,lambda k:S[k]//(1+D2[k])+19),(0x46e,lambda k:H[k]),(0x310,lambda k:S[k]+(4 if k=='1a' else 2))):
    print(hex(o),'faux pour',[(k,f(o)[k],g(k)) for k in bb.BL if f(o)[k]!=g(k)] or 'aucun')
ok=[];u0,u1=mk(),mk(); u1.mem_write(LIT,struct.pack('<I',nv))
dif=[]
for q in range(0x60):
    try: a,c=sel(u0,q),sel(u1,q)
    except Exception as e: print('mode',hex(q),'exc'); continue
    if a!=c: dif.append(hex(q))
print('modes touches par le litteral (0..0x5f) :',dif)
# matrice : index->modes ? lecteurs du bloc video
print('pointeurs directs vers le bloc video',[hex(B+i) for i in range(0,len(D)-4,4) if struct.unpack_from('<I',D,i)[0]==bb.V])
from pcx import X
print('refs PC vers bloc video',[hex(v) for v in X.get(bb.V,[])])
gap=(0x43faf290,0x43fb8ee0)
P=[(B+i,struct.unpack_from('<I',D,i)[0]) for i in range(0,len(D)-4,4)]
print('pointeurs dans le trou',[(hex(a),hex(v)) for a,v in P if gap[0]<=v<gap[1]][:60:6],'| refs PC dans le trou',len([k for k in X if gap[0]<=k<gap[1]]),[hex(k) for k in sorted(X) if gap[0]<=k<gap[1]][:10])
