"""Emule 0x437d1e6c (calcul du rectangle video, av-cam 3.21) : entree capteur -> rectangle envoye au redimensionneur."""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
def mk():
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D); u.mem_map(0x10000000,0x200000)
    # VFP
    u.reg_write(UC_ARM_REG_C1_C0_2,u.reg_read(UC_ARM_REG_C1_C0_2)|(0xf<<20)); u.reg_write(UC_ARM_REG_FPEXC,0x40000000); return u
miss=[]
def run(sw,sh,rw,rh,ow,oh,hn,vn,nat,out,ratio,h2=None,frame=(0,0,0,0),verbose=False):
    u=mk(); P1,P2,P3,P4=0x10001000,0x10002000,0x10003000,0x10004000
    w=[nat,1,1,hn,vn,rw,rh,ow,oh,0,*frame,0,sw,sh]
    u.mem_write(P1,struct.pack('<17I',*w))
    u.mem_write(P2+0x24,struct.pack('<I',out)); u.mem_write(P2+0x74,struct.pack('<HH',*ratio))
    u.mem_write(P2+0x64,struct.pack('<I',0x1000))
    u.mem_write(P2+0x78,struct.pack('<I',0x1000)); u.mem_write(P2+0x18,struct.pack('<I',0))
    u.mem_write(P2+0x12,struct.pack('<HH',1,1))
    for a,v in ((0x43e97888,0x100),(0x43e9788a,0x100),(0x43e97890,0xffff),(0x43e97892,0xffff),(0x43e978b4,0x1000)): u.mem_write(a,struct.pack('<H',v))
    u.mem_write(P2+0x43,b'')
    u.reg_write(UC_ARM_REG_SP,0x10100000); u.mem_write(0x10100000,struct.pack('<I',0))
    for r,v in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3),(P1,P2,P3,P4)): u.reg_write(r,v)
    u.reg_write(UC_ARM_REG_LR,0x101f0001)
    try: u.emu_start(0x437d1e6c|1,0x101f0000,count=5_000_000)
    except UcError as e: return f'ERR {e} pc={u.reg_read(UC_ARM_REG_PC):#x} lr={u.reg_read(UC_ARM_REG_LR):#x}'
    return struct.unpack('<8H',u.mem_read(P3,16)), 'fin' if u.reg_read(UC_ARM_REG_PC)==0x101f0000 else hex(u.reg_read(UC_ARM_REG_PC))
if __name__=='__main__':
    A={'16:9':1,'4:3':0,'3:2':2}; R={'16:9':(16,9),'4:3':(4,3),'3:2':(3,2)}
    print('sortie = x, y, largeur, hauteur (pixels) du rectangle source, puis fractions /4096')
    for (sw,sh,hn,vn,lab) in ((1996,1124,3,3,'video stock'),(1996,1324,3,3,'fenetre 3:2'),(2000,800,3,5,'mode 0x03'),(2000,570,3,7,'mode 0x01')):
        for nat in ('16:9','3:2'):
            for o in ('16:9','3:2'):
                print(f'{lab:12s} natif {nat:5s} sortie {o:5s}',run(sw,sh,sw,sh,1920,1080,hn,vn,A[nat],A[o],R[o]))
