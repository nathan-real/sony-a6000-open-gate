import sys; sys.path.insert(0,'tools')
from fw import *; import build_b as bb
from unicorn import *; from unicorn.arm_const import *
def mk(): 
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000); return u
def call(u,f,*a):
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),a): u.reg_write(r,v)
    u.reg_write(UC_ARM_REG_SP,0x10080000); u.reg_write(UC_ARM_REG_LR,0x10090001); u.emu_start(f|1,0x10090000,count=100000); return u.reg_read(UC_ARM_REG_R0)
CAVE=0x43fb8500
print('zone libre candidate',hex(CAVE),'zeros dans le fichier :',not any(b(CAVE,0x4c0)),'| ligne physique',hex(CAVE+0x40000000))
# litteral du mode 0x19 dans le selecteur de geometrie
LIT=0x436ccd8c; nv=(CAVE-(0x436ccd4c+2+4))&0xffffffff
def sel(u,m): u.mem_write(0x10000000,struct.pack('<I',m)); return call(u,0x436cccd4,0x10000000)
u=mk(); st={m:sel(u,m) for m in (1,3,5,7,0xa,0xb,0xf,0x10,0x12,0x18,0x19,0x1a,0x2f)}
u=mk(); u.mem_write(LIT,struct.pack('<I',nv)); pa={m:sel(u,m) for m in st}
print('litteral',hex(LIT),hex(u32(LIT)),'->',hex(nv),'| modes changes :',{hex(m):(hex(st[m]),hex(pa[m])) for m in st if st[m]!=pa[m]})
# DFE : table mode->index, pointeur de l index 24 (0x19)
i=call(mk(),0x4381b3d4,0x19); o=call(mk(),0x436d0234,i); print('DFE 0x19 : index',i,'objet',hex(o),'pointeur +8',hex(u32(o+8)),'adresse du pointeur',hex(o+8))
row=b(0x43bb91fc,0x28); n=bytearray(row); struct.pack_into('<H',n,0xe,1340); struct.pack_into('<H',n,0x14,1340); print('ligne DFE',row.hex(),'->',bytes(n).hex())
# matrice : octets index 11
for reg,a,new in ((0x11,0x43fe9bb4,0x20),(0x12,0x43fe9bc8,0),(0x13,0x43fe9bdc,0x3c),(0x14,0x43fe9bf0,5)): print(f'matrice reg {reg:#x} octet {a+11:#x} : {b(a+11,1).hex()} -> {new:02x}')
print('Camcore[11] hauteur @',hex(0x43e7f9dc+1100+0x4c),'| LC[11] @',hex(0x43f616cc+12*11))
