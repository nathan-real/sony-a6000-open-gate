"""Acces aux octets +0xb0..+0xb7 de la structure 0x43e95950 (dont le forcage 0x43e95a03 = +0xb3) apres chargement via GOT 0x6588."""
import sys; sys.path.insert(0,'tools')
from fw import *; from fstart import fstart; from capstone import *
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB); md.skipdata=True
n=0x43c20000-B; out=set()
for off in range(0,n-1024,2):
    h=struct.unpack_from('<H',D,off)[0]; a=B+off; t=None
    if h>>11==9: t=((a+4)&~3)+(h&0xff)*4
    elif h==0xf8df: t=((a+4)&~3)+(struct.unpack_from('<H',D,off+2)[0]&0xfff)
    if t is not None and t-B+4<len(D) and struct.unpack_from('<I',D,t-B)[0]==0x6588:
        for i in md.disasm(D[off:off+400],a):
            if any(f', #0x{k:x}]' in i.op_str for k in range(0xb0,0xb8)) and 'sp' not in i.op_str: out.add((hex(i.address),i.mnemonic,i.op_str,hex(fstart(i.address) or 0)))
for x in sorted(out): print(x)
