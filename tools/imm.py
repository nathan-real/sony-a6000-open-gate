"""Litteraux: cherche les cmp/mov immediats (Thumb2 + movw + ldr=) d'une valeur, avec la fonction englobante. imm.py VAL [lo-hi]"""
import sys; sys.path.insert(0,'tools')
from fw import *; from fstart import fstart
n=0x43c20000-B; H=struct.unpack(f'<{n//2+1}H',D[:(n//2+1)*2])
def t2imm(i,imm3,imm8):
    v=(i<<11)|(imm3<<8)|imm8; top=v>>8
    if top==0: return imm8
    if top==1: return imm8|imm8<<16
    if top==2: return imm8<<8|imm8<<24
    if top==3: return imm8*0x01010101
    r=v>>7; x=0x80|(v&0x7f); return ((x>>r)|(x<<(32-r)))&0xffffffff
def scan(vals):
    r=[]
    for k in range(n//2):
        h,g=H[k],H[k+1]; v=None; kind=None
        if h&0xfbf0==0xf240 and not g&0x8000: v=((h&0xf)<<12)|((h>>10&1)<<11)|((g>>12&7)<<8)|(g&0xff); kind='movw'
        elif h&0xfa00==0xf000 and not g&0x8000:
            v=t2imm(h>>10&1,g>>12&7,g&0xff); op=(h>>5)&0xf; kind={2:'mov/orr',13:'cmp/sub',8:'add'}.get(op,f'op{op}')
        if v in vals: r.append((v,kind,B+2*k))
    return r
if __name__=='__main__':
    vals={int(x,0) for x in sys.argv[1].split(',')}; lo,hi=(0,1<<32)
    if len(sys.argv)>2: lo,hi=[int(x,16) for x in sys.argv[2].split('-')]
    for v,k,a in scan(vals):
        if lo<=a<hi: print(v,k,hex(a),'fn',hex(fstart(a) or 0))
