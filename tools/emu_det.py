"""Emule les deux variantes du calcul de l'image de detection IDT (0x43a33ab4 bornee, 0x43a33600) pour 1124 et 1324 lignes."""
import sys,itertools; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def run(fn,w,h,ar,m6c,m60,mac,lim,m6d=0):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x100000); u.mem_map(0xf3020000,0x20000)
    u.reg_write(UC_ARM_REG_C1_C0_2,u.reg_read(UC_ARM_REG_C1_C0_2)|(0xf<<20)); u.reg_write(UC_ARM_REG_FPEXC,0x40000000)
    P=0x10001000; O=0x10002000; R=0x10003000
    for o,v in ((0x64,w),(0x66,h)): u.mem_write(P+o,struct.pack('<H',v))
    for o,v in ((0x42,ar),(0x60,m60),(0xac,mac),(0x6c,m6c),(0x6d,m6d)): u.mem_write(P+o,bytes([v]))
    u.mem_write(0x43f61170,struct.pack('<I',lim))
    u.reg_write(UC_ARM_REG_SP,0x10080000); u.reg_write(UC_ARM_REG_LR,0x10090001)
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2),(P,O,R)): u.reg_write(r,v)
    try: u.emu_start(fn|1,0x10090000,count=3000000)
    except UcError as e: return ('err',str(e),hex(u.reg_read(UC_ARM_REG_PC)))
    if u.reg_read(UC_ARM_REG_PC)!=0x10090000: return ('timeout',)
    return struct.unpack('<2H',u.mem_read(O,4))
if __name__=='__main__':
    for fn in (0x43a33ab4,0x43a33600):
        mx={1124:0,1324:0}; ex=[]; tr=0
        for ar,m6c,m60,mac,m6d in itertools.product((0,1,2),(0,1),(0,1),(0,1),(0,1)):
            r={h:run(fn,1996,h,ar,m6c,m60,mac,0x7fffffff,m6d) for h in (1124,1324)}
            for h,x in r.items():
                if len(x)==2: mx[h]=max(mx[h],x[0]*x[1]*2)
                else: ex.append((ar,m6c,m60,mac,m6d,h,x))
            if (m60,mac,m6d)==(0,0,0): print(hex(fn),'aspect',ar,'6c',m6c,r,{h:x[0]*x[1]*2 for h,x in r.items() if len(x)==2})
        print(hex(fn),'MAX octets',mx,'anomalies',len(ex),ex[:3])
    for lim in (153600,120000,60000): print('limite',lim,[ (h,run(0x43a33ab4,1996,h,0,0,0,0,lim)) for h in (1124,1324)])
