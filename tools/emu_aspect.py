"""Emule le vrai choix d'aspect (0x4354aafe..0x4354ab9e) : stock, puis avec 0x4354ab0a: 21 -> 1b."""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def go(patch,asp):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x20000)
    if patch: assert u.mem_read(0x4354ab0a,1)==b'\x21'; u.mem_write(0x4354ab0a,b'\x1b')
    u.reg_write(UC_ARM_REG_SP,0x10010000); u.reg_write(UC_ARM_REG_R4,0x10001000); u.mem_write(0x100011b4,struct.pack('<I',asp))
    u.emu_start(0x4354aafe|1,0x4354ab9e,count=200)
    return struct.unpack('<I',u.mem_read(0x10010068,4))[0], struct.unpack('<HH',u.mem_read(0x100100b8,4))
for p in (0,1): print('patch' if p else 'stock',{a:go(p,a) for a in range(6)})
