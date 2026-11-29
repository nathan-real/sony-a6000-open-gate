"""5 lectures ciblees (accord OWNER 2026-11-29) : 16 octets chacune, lecture seule, adresses FIXES, une seule passe."""
import sys,os,struct,datetime; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p
from patch_c import rd16
A=(0x83f41c40,0x83f41be0,0x83f41b20,0x83f61170,0x83f923b0)
def lire(host,port=23,log=print):
    S=p.Session(host,port); R={}
    try:
        for a in A:
            g=rd16(S,a); R[a]=g; log(f'{a:#x} '+(g.hex(' ') if g else 'ECHEC'))
            if g is None: break
    finally: S.close()
    return R
if __name__=='__main__':
    R=lire(sys.argv[1])
    (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-b5.txt').write_text(chr(10).join(f'{a:#x} '+(g.hex(' ') if g else 'ECHEC') for a,g in R.items()),encoding='utf8')
    u32=lambda a:struct.unpack_from('<I',R[a&~15],a&15)[0]; u16=lambda a:struct.unpack_from('<H',R[a&~15],a&15)[0]
    if len(R)==5 and all(R.values()):
        print('mode IDT +0x74 =',u32(0x83f41c48),'| dims +0x16/+0x18 =',u16(0x83f41bea),u16(0x83f41bec),'| limite',u32(0x83f41b2c),u32(0x83f61170),'| variante (+4)',R[0x83f923b0][4])
