import sys,struct; sys.path.insert(0,'tools')
from fw import *; import build_b as bb
f,S,H,N,m=bb.f,bb.S,bb.H,bb.N,bb.m
for o in (0x06,0x154,0x1a4,0x1ac,0x1b4,0x1bc,0x1cc): print(hex(o),'= N-S ?',all(f(o)[k]==N[k]-S[k] for k in bb.BL),'| B',bb.NN-bb.NS)
print('0x0e = N-S+marge ?',all(f(0xe)[k]==N[k]-S[k]+m[k] for k in bb.BL),'| 0x102',f(0x102))
for nom,o in (('42e',0x42e),('472',0x472),('476',0x476)): print(nom,{k:hex(v) for k,v in f(o).items()})
W=lambda o:{k:u32(v+o) for k,v in bb.BL.items()}
for o in (0x260,0x264,0x268,0x26c,0x2d0,0x2d4): print(hex(o),'u16',f(o),'u16+2',f(o+2))
print('S',S,'H',H,'N',N); 
# largeurs : champs u16 de type largeur
for o in (0x0,0x8,0x10,0x18): print(hex(o),f(o))
import itertools
# essai d'ajustements a 2 facteurs : champ ~ C*S**a * W**b
Wd=f(0x10)
for o in (0x264,0x26c,0x2d4):
    v=f(o); print(hex(o),'v*S',{k:v[k]*S[k] for k in v},'v*(S-1)',{k:v[k]*(S[k]-1) for k in v},'v/S',{k:round(v[k]/S[k],4) for k in v})
# DFE +0xc : 1193 = ligne + 53 ?
R={'03':(0x43bb91a4,0x43bb9234),'1a':(0x43bb91fc,0x43bb91cc),'12':(0x43bb923c,0x43bb9174)}
for k,(r,q) in R.items(): print('DFE',k,'H',u16(r+0xe),'second bloc',u16(q+4),'ecart',u16(q+4)-u16(r+0xe))
print([hex(x) for x in struct.unpack('<8H',b(0x43bb91cc,16))],[struct.unpack('<8H',b(a,16)) for a in (0x43bb9234,0x43bb9174,0x43bb92dc)])
for o in (0x43fe935c,0x43fe93ac,0x43fe937c): print(hex(o),'H de la ligne +8 :',u16(u32(o+8)+0xe),'+0xc',hex(u32(o+0xc)),struct.unpack('<4H',b(u32(o+0xc),8)))
