"""Recherche systematique des valeurs video liees a H=1124 S=1140 N=1168 (et leurs decalages) : donnees puis code. PC seulement."""
import sys,struct,collections; sys.path.insert(0,'tools')
from fw import *; import build_b as bb, dfe_regs as dr
EXC=[(v,v+0x490) for v in bb.BL.values()]+[(0x43bb7f34,0x43bb83c4)]
fam={}
for nom,base,rg in (('H',1124,(-2,-1,0,1,7,8)),('S',1140,(-1,0,1,2,3,4,6,7,9,15)),('N',1168,(-1,0,1,2,3,5,7))):
    for d in rg: fam.setdefault(base+d,[]).append(f'{nom}{d:+d}')
known=set()
for a,(o,ad,v) in dr.pos.items(): known.add(int(ad,16)&~3)
hits=[]
for lo,hi in ((0x43b7f000,0x43d20000),(0x43fc0000,0x44026d00)):
    for a in range(lo,hi,2):
        if any(x<=a<y for x,y in EXC): continue
        v=u16(a)
        if v in fam: hits.append((a,v))
print('touches u16',len(hits))
# enleve les suites croissantes (tables triees) et les chaines
def suite(a):
    w=[u16(a+2*k) for k in range(-4,5)]; d=[w[i+1]-w[i] for i in range(8)]
    return all(0<=x<=3 for x in d)
def texte(a):
    s=b(a-4,10); return all(32<=c<127 for c in s)
H=[(a,v) for a,v in hits if not suite(a) and not texte(a)]
print('restantes',len(H))
cl=collections.defaultdict(list)
for a,v in H: cl[a>>8].append((a,v))
for k in sorted(cl):
    L=cl[k]; print(hex(k<<8),len(L),[(hex(a),v,fam[v][0],'connu' if (a&~3) in known else '') for a,v in L[:6]])
