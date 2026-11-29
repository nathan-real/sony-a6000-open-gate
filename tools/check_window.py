import sys; sys.path.insert(0,'tools')
from fw import *
modes=[u32(0x43fea070+4*i) for i in range(13)]
mat={}
for k in range(59):
    r=b(0x43fe9b74+20*k,20); p,=struct.unpack('<I',r[:4]); mat.setdefault(u16(p-2),(k,p,r[4:17]))
bn={0:1,2:3,5:5,6:7,7:17}
for i,m in enumerate(modes):
    g=lambda a: mat[a][2][i]
    start=g(0x11)|g(0x12)<<8; size=g(0x13)|g(0x14)<<8
    row=[u16(0x43bc16dc+72*i+o) for o in (0x38,0x3c,0x40)]
    f=bn[(g(0)>>4)&7]
    print(f'{m:#04x} reg0={g(0):02x} reg1={g(1):02x} div={f:2d} start={start:5d} size={size:5d} | marge+haut+marge={row}={sum(row)} {"== size" if size==sum(row) else ""} x div={sum(row)*f}  centre={start+size*f/2 if size else "-"}')
for a in (0,1,2,0x11,0x12,0x13,0x14): print(hex(a),'ligne',mat[a][0],'VA',hex(0x43fe9b74+20*mat[a][0]+4),'ombre',hex(mat[a][1]))
