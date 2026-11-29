"""Emule sur le bloc B : conversion Sony 0x43aced1a, calcul du rectangle 0x437d1e6c en aspect 16:9 et 3:2, controle de coherence."""
import sys; sys.path.insert(0,'tools')
from fw import *; import build_b as bb
from unicorn import *; from unicorn.arm_const import *
def conv(blk):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000)
    u.reg_write(UC_ARM_REG_C1_C0_2,u.reg_read(UC_ARM_REG_C1_C0_2)|(0xf<<20)); u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    u.mem_write(0x10050000,bytes(blk)); u.reg_write(UC_ARM_REG_SP,0x10080000); u.reg_write(UC_ARM_REG_R0,0x10050000); u.reg_write(UC_ARM_REG_R1,0x10001000); u.reg_write(UC_ARM_REG_LR,0x10090001)
    u.emu_start(0x43aced1b,0x10090000,count=2000000); return u.mem_read(0x10001000,0x590)
a,c=conv(b(bb.V,0x490)),conv(bb.blk); g=lambda x,o,k=10: struct.unpack_from(f'<{k}I',x,o)
for nom,o in (('source flux (+3dc)',0x3dc),('sortie flux (+4dc)',0x4dc),('mini (+4b4)',0x4b4)): print(f'{nom:20s}',g(a,o),'->',g(c,o))
print('flux final +504',g(a,0x504,2),'->',g(c,0x504,2),'| PFR/mini +50c',g(a,0x50c,2),'->',g(c,0x50c,2))
from emu_dist import run
for o,r,n in ((1,(16,9),'16:9'),(2,(3,2),'3:2')): print('rectangle B',n,run(1996,1324,1996,1324,1920,1080,3,3,1,o,r)[0][:4])
