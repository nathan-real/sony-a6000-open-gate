import sys; sys.path.insert(0,'tools')
from fw import *
from capstone import *
# pointeur par mode : emule le selecteur 0x436cccd4
from unicorn import *; from unicorn.arm_const import *
def sel(m):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x10000)
    u.mem_write(0x10000000,struct.pack('<I',m)); u.reg_write(UC_ARM_REG_R0,0x10000000); u.reg_write(UC_ARM_REG_LR,0x10008001); u.reg_write(UC_ARM_REG_SP,0x10004000)
    u.emu_start(0x436cccd5,0x10008000,count=100); return u.reg_read(UC_ARM_REG_R0)
T={m:sel(m) for m in (0x0b,0x2f,1,5,0x10,7,0x12,3,0xa,0xf,0x18,0x1a,0x19)}
for m,p in T.items(): print(hex(m),hex(p))
vals=sorted(set(T.values())); print([hex(v) for v in vals])
L=0x490
cols=[T[0x0b],T[0x1a],T[1],T[3],T[0xf]]
print('off   photo vid  lv570 lv800  0f')
for o in range(0,L,2):
    v=[u16(c+o) for c in cols]
    if len(set(v))>1: print(f'{o:03x} '+' '.join(f'{x:6d}' for x in v))
# appelants directs bl
import re
def bls(t):
    r=[]
    for i in range(0,len(D)-4,2):
        h1,h2=struct.unpack_from('<HH',D,i)
        if h1>>11==0x1e and h2&0xd000==0xd000:
            s=(h1>>10)&1; j1=(h2>>13)&1; j2=(h2>>11)&1
            off=(s<<24)|((1^j1^s)<<23)|((1^j2^s)<<22)|((h1&0x3ff)<<12)|((h2&0x7ff)<<1)
            if s: off-=1<<25
            if B+i+4+off==t: r.append(hex(B+i))
    return r
print('appelants selecteur',bls(0x436cccd4)); print('ref ratio',bls(0x43ad9644),bls(0x43ad908e),'GetModeInfo direct',bls(0x436d96b8))
