import sys,math,struct; sys.path.insert(0,'tools')
from fw import *; import build_b as bb
from unicorn import *; from unicorn.arm_const import *
K1=12.447099825740603*16777216.0*2
g=lambda v,o:u32(v+o)
# 0x264 = floor(K1/sqrt(V'^2+W'^2)) ; W'=2*[0x268] ; V' = S*k
print('--- 0x264 (u32) et 0x26c : k = rapport d image * 2/3')
for k,v in bb.BL.items():
    Wp=2*g(v,0x268); S=bb.S[k]; H=bb.H[k]; W=bb.f(0x10)[k]; f31=Wp/bb.f(8)[k]
    for nom,asp in (('3:2',1.5),('16:9',16/9)):
        kk=asp*2/3; p=int(K1/math.sqrt((S*kk)**2+Wp**2)); q=int(4096*(W/H)*(1/asp)*f31)
        print(k,nom,'264:',g(v,0x264),p,'OK' if abs(g(v,0x264)-p)<=2 else '', '| 26c:',g(v,0x26c),q,'OK' if abs(g(v,0x26c)-q)<=1 else '')
print('B : 3:2 ->',int(K1/math.sqrt(1340**2+2000**2)),int(4096*1996/1324*2/3),' | si 16:9 ->',int(K1/math.sqrt((1340*32/27)**2+2000**2)),int(4096*1996/1324*9/16))
# 0x436c95b4
def gen(V,Hh,flags=(0,2,0x32)):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000)
    sp=0x10080000; u.mem_write(sp,struct.pack('<5I',flags[2],0x10001000,0x10001010,0x10001020,0x10001030))
    u.reg_write(UC_ARM_REG_C1_C0_2,u.reg_read(UC_ARM_REG_C1_C0_2)|(0xf<<20)); u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    for r,x in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),(V,Hh,flags[0],flags[1])): u.reg_write(r,x)
    u.reg_write(UC_ARM_REG_SP,sp); u.reg_write(UC_ARM_REG_LR,0x10090001)
    try: u.emu_start(0x436c95b5,0x10090000,count=2000000)
    except UcError as e: return str(e),hex(u.reg_read(UC_ARM_REG_PC))
    return [struct.unpack('<I',u.mem_read(0x10001000+16*i,4))[0] for i in range(4)]
print('--- 0x436c95b4(S, largeur2d6) -> 4c,50,48,44 ; attendu  2d6, 2d4, 2d2, 0x17')
for k,v in bb.BL.items():
    w=u32(v+0x104+0x16c+4*0x13); print(k,gen(w>>16,w&0xffff),'attendu',[u16(v+0x2d6),u16(v+0x2d4),u16(v+0x2d2),u32(v+0x104+0x16c+4*0x17)])
print('B',gen(1340,2000))
