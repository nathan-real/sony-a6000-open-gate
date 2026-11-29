"""Applique TOUTES les etapes de l essai B a l image officielle et verifie par emulation les choix faits par le code Sony."""
import sys,struct; sys.path.insert(0,'tools')
import patch_b as k
from fw import *; from check_b import mk,call,sel
def pose(u,fin=True):
    for e in k.ETAPES: u.mem_write(e[1]-0x40000000,e[3])
    u.mem_write(k.ZV,k.ZONE)
def test(m):
    u=mk(); pose(u); return u
u0=mk(); u1=mk(); pose(u1)
ch=[hex(m) for m in range(0x60) if sel(u0,m)!=sel(u1,m)]; print('geometrie : modes changes',ch,'| bloc 0x19 =',hex(sel(u1,0x19)))
oi={}
for m in range(1,0x46):
    i=u32(0x43bc5ad8+(m-1)*4)
    if not 0x15<=i<=0x21: continue
    a,c=call(mk(),0x436d0234,i),call(u1,0x436d0234,i)
    ra=struct.unpack('<2I',b(a+8,8)) if B<=a<B+len(D) else None; rc=struct.unpack('<2I',u1.mem_read(c+8,8)) if B<=c<B+len(D) else None
    if (a,ra)!=(c,rc): oi[hex(m)]=(hex(a),hex(c),[hex(x) for x in rc])
print('DFE : modes changes',oi)
r=u1.mem_read(k.RV,0x28); q=u1.mem_read(k.QV,8); print('ligne DFE B',struct.unpack('<8H',r[:16]),struct.unpack('<4H',q))
from emu_dist import run
print('sequence fenetre : ',[u1.mem_read(a-0x40000000,2).hex() for _,a,_,_ in k.ETAPES[2:6]])
print('aspect-rect',run(1996,k.NH,1996,k.NH,1920,1080,3,3,1,2 if k.DS==200 else 1,(3,2) if k.DS==200 else (16,9))[0][:4])
