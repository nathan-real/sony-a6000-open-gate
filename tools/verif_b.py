import sys; sys.path.insert(0,'tools')
from fw import *; import build_b as bb, collections
from check_b import mk,call
print('=== 1. pointeurs vers la zone 43fb8500+490')
lo,hi=0x43fb8500,0x43fb8990
for i in range(0,len(D)-4,4):
    v=struct.unpack_from('<I',D,i)[0]
    if lo<=v<hi: print(hex(B+i),'->',hex(v),'voisins',[hex(x) for x in struct.unpack_from('<4I',D,max(0,i-8))])
print('taille fichier',hex(B+len(D)),'contexte 43fb8ee0',b(0x43fb8ee0,32).hex())
z=[a for a in range(0x43fa0000,0x43fc0000,16) if any(b(a,16))]; print('donnees non nulles entre 43fa0000 et 43fb8500 :',len([a for a in z if a<0x43fb8500]),[hex(a) for a in z if a<0x43fb8500][-3:])
print('=== 2. DFE : modes qui partagent la ligne')
P=collections.defaultdict(list)
for m in range(0,0x40):
    try:
        i=call(mk(),0x4381b3d4,m); o=call(mk(),0x436d0234,i)
        if B<=o<B+len(D): P[(i,o,u32(o+8))].append(hex(m))
    except Exception as e: pass
for k,v in P.items():
    if k[1]==0x43fe938c or k[2]==0x43bb91fc: print('index',k[0],'objet',hex(k[1]),'+8',hex(k[2]),'modes',v)
print('pointeurs vers 43bb91fc :',[hex(B+i) for i in range(0,len(D)-4,4) if struct.unpack_from('<I',D,i)[0]==0x43bb91fc])
print('objet 43fe938c',[hex(x) for x in struct.unpack('<4I',b(0x43fe938c,16))])
print('=== 3. regles : verification sur les 6 modes, par champ change')
S,H,N,M,m=bb.S,bb.H,bb.N,bb.M,bb.m; R={0x310:lambda k:S[k]+4,0x3b8:lambda k:8+H[k]-1,0x42a:lambda k:8+H[k]-1,0x46e:lambda k:H[k],0x3a8:lambda k:8+H[k]-1,0x3b0:lambda k:8+H[k]-1,0x2d6:lambda k:196608//(S[k]-1),0x254:lambda k:S[k]//4,0x258:lambda k:S[k]//4,0x1f0:lambda k:S[k]//2-1,0x1e8:lambda k:S[k]//2+19,0xd6:lambda k:H[k]//4}
for o,g in sorted(R.items()): print(hex(o),'faux pour',[(k,bb.f(o)[k],g(k)) for k in bb.BL if bb.f(o)[k]!=g(k)] or 'aucun')
