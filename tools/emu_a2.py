"""A2 par la liste : emule la vraie recherche 0x43ad9438, le chargeur de registres 0x436d6570 et le selecteur de geometrie, stock puis list[6]: 03->1a."""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def mk(patch):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000)
    if patch: assert u.mem_read(0x43fea088,1)==b'\x03'; u.mem_write(0x43fea088,b'\x1a')
    return u
def call(u,f,*a):
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),a): u.reg_write(r,v)
    u.reg_write(UC_ARM_REG_SP,0x10080000); u.reg_write(UC_ARM_REG_LR,0x10090001); u.emu_start(f|1,0x10090000,count=300000); return u.reg_read(UC_ARM_REG_R0)
sh={0:0x4401c6ae,1:0x4401ca2e,0x15:None,0x11:0x4401c75e,0x13:0x4401c716}
for patch in (0,1):
    u=mk(patch); R={}
    for m in (0x01,0x03,0x05,0x10,0x18,0x1a,0x19,0x0b,0x2f):
        i=call(u,0x43ad9438,0,m,0x43fea070,13)
        if i==0xff: R[hex(m)]='absent'; continue
        call(u,0x436d6570,0x10001000,i); reg0=u.mem_read(0x4401c6ae,1)[0]
        cam=u32(0x43fea070+4*i) if True else 0   # identifiant Camcore[0] fige au demarrage = liste d origine
        u.mem_write(0x10000000,struct.pack('<I',cam)); geo=call(u,0x436cccd4,0x10000000)
        R[hex(m)]=(i,f'reg0={reg0:02x}',f'geo={geo:08x}',(u16(geo+0x10),u16(geo+0x12)))
    print('PATCH' if patch else 'STOCK'); [print('  ',k,v) for k,v in R.items()]
