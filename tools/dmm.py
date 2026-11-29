"""dmm.ko (3.21) : type d'unite -> extents -> tailles. Lecture seule de ConfigData."""
import struct,pathlib,collections
K=pathlib.Path('firmware/fw321/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked_unpacked/kmod/dmm.ko').read_bytes()
o,e=0xff0c,0xff0c+63976
u=lambda a:struct.unpack_from('<I',K,a)[0]
def units():
    p=0x1e0fc; U={}
    while p<e and u(p+4)==0:
        x=[];q=p+8
        while u(q)!=0xffffffff and len(x)<16: x.append(u(q)); q+=4
        U[u(p)]=x; p=q+4
    return U
def exts():
    """extents: enregistrements 20 o {f0,f4,id,size,attr}, jusqu'au 1er enregistrement d'unites"""
    E=collections.defaultdict(set); 
    for a in range(o,0x1e0fc-20,4):
        f0,f4,i,s,at=struct.unpack_from('<5I',K,a)
        if at==0x10f or at in (0x100,0x10e,0x101,0x103,0x107,0x10d):
            if i<0x400 and 0<s<=0x8000000 and s%0x40==0: E[i].add(s)
    return E
if __name__=='__main__':
    U,E=units(),exts(); print(len(U),'unites',len(E),'extents')
    print('attributs vus:',collections.Counter(struct.unpack_from('<5I',K,a)[4] for a in range(0x109e8,0x109e8+20*40,20)))
    import sys
    for t in [int(x,0) for x in sys.argv[1:]]:
        print(hex(t),[ (hex(x),sorted(E.get(x,[]))) for x in U.get(t,['absent'])] if t in U else 'absent')
