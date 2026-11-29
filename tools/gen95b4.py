"""Emule 0x436c95b4 (generateur Sony) : (S, largeur) -> [2d6, 2d4, 2d2, mot 0x17]"""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def gen(V,Hh,flags=(0,2,0x32)):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000)
    sp=0x10080000; u.mem_write(sp,struct.pack('<5I',flags[2],0x10001000,0x10001010,0x10001020,0x10001030))
    u.reg_write(UC_ARM_REG_C1_C0_2,u.reg_read(UC_ARM_REG_C1_C0_2)|(0xf<<20)); u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for r,x in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),(V,Hh,flags[0],flags[1])): u.reg_write(r,x)
    u.reg_write(UC_ARM_REG_SP,sp); u.reg_write(UC_ARM_REG_LR,0x10090001); u.emu_start(0x436c95b5,0x10090000,count=2000000)
    return [struct.unpack('<I',u.mem_read(0x10001000+16*i,4))[0] for i in range(4)]
