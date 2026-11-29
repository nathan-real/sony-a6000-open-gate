"""Les 12 ecritures DFE a ajouter a l essai B : adresses, anciens et nouveaux mots (verifies contre le firmware)."""
import sys,struct; sys.path.insert(0,'tools')
from fw import *
import dfe_regs as dr
from build_b import DS
N0,N1=1168,1168+DS
L=[]
for a,(o,ad,v) in sorted(dr.pos.items(),key=lambda t:t[1][1]):
    w=list(struct.unpack('<2H',struct.pack('<I',v))); n=list(w); ch=False
    for i in (0,1):
        if 1166<=w[i]<=1176 and (w[i]-N0) in (-1,2,7): n[i]=w[i]+N1-N0; ch=True
    if ch: L.append((int(ad,16),v,n[0]|n[1]<<16,a))
assert len(L) in (0,12) and all(u32(x[0])==x[1] for x in L)
if __name__=='__main__':
    for ad,old,new,reg in L: print(hex(ad+0x40000000),f'reg {reg:#x}',f'{old:#010x} -> {new:#010x}')
