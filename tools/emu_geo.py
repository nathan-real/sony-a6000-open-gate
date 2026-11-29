"""Emule 0x43aced1a (table de geometrie -> config materielle CAMCORE) par mode et affiche l'image PFR et la zone utile YC."""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def conv(tp):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000)
    u.reg_write(UC_ARM_REG_C1_C0_2,u.reg_read(UC_ARM_REG_C1_C0_2)|(0xf<<20)); u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    u.reg_write(UC_ARM_REG_SP,0x10080000); u.reg_write(UC_ARM_REG_R0,tp); u.reg_write(UC_ARM_REG_R1,0x10001000); u.reg_write(UC_ARM_REG_LR,0x10090001)
    u.emu_start(0x43aced1b,0x10090000,count=2000000)
    return u.mem_read(0x10001000,0x600)
if __name__=='__main__':
    for n,tp in (('video',0x43bb8854),('0x03',0x43bb7184),('0x01',0x43bb83c4),('photo',0x43bb7f34)):
        c=conv(tp); g=lambda o,k: struct.unpack_from(f'<{k}I',c,o)
        print(n,'+4b4',g(0x4b4,10),'+504',g(0x504,2),'+50c',g(0x50c,2),'+514',g(0x514,4))
        print('   tailles:',[(hex(o),g(o,2)) for o in range(0,0x5f0,4) if g(o,2) in ((1996,1124),(2000,1140),(2000,800),(2008,804),(504,281),(499,281),(432,200),(431,200))][:40])
