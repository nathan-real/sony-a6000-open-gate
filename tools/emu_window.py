"""Emule (Unicorn, PC) le chargeur de registres 0x436d6570 et la copie Camcore 0x43ad97e0 du vrai av-cam 3.21."""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def mk():
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); base=B&~0xfff
    u.mem_map(base,0x2000000); u.mem_write(B,D)
    u.mem_map(0x10000000,0x100000); u.reg_write(UC_ARM_REG_SP,0x10080000); return u
def call(u,f,*a,stk=()):
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),a): u.reg_write(r,v)
    sp=0x10080000; u.reg_write(UC_ARM_REG_SP,sp)
    for i,v in enumerate(stk): u.mem_write(sp+4*i,struct.pack('<I',v))
    u.reg_write(UC_ARM_REG_LR,0x10090001); u.emu_start(f|1,0x10090000,count=200000)
sh={0x11:0x4401c75e,0x12:0x4401c7fe,0x13:0x4401c716,0x14:0x4401c82a}
def win(u,idx):
    call(u,0x436d6570,0x10001000,idx); g=lambda a:u.mem_read(sh[a],1)[0]
    return g(0x11)|g(0x12)<<8, g(0x13)|g(0x14)<<8
u=mk(); print('avant, modes idx 0(photo) 8(0f) 11(0x19):',[win(u,i) for i in (0,8,11)])
for a,v in ((0x43fe9bb4,0x20),(0x43fe9bc8,0),(0x43fe9bdc,0x3c),(0x43fe9bf0,5)): u.mem_write(a+11,bytes([v]))
print('apres patch matrice mode 0x19 seul      :',[win(u,i) for i in (0,8,10,11)])
# copie camcore : out, fila72, 36B, modeid..., verifie +0x3c -> +0x4c
src=0x43bc16dc+72*11
call(u,0x43ad97e0,0x10002000,src,0x43bc1d58+36*11,0x10003000,stk=(0x10003000,0x19,0))
print('camcore out+0x4c (hauteur) =',struct.unpack('<I',u.mem_read(0x1000204c,4))[0],' +0x2c (largeur)=',struct.unpack('<I',u.mem_read(0x1000202c,4))[0])
