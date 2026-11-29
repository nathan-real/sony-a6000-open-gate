"""Desassemblage avec resolution des chaines/adresses PC-relatives : xt.py ADDR:OCTETS ..."""
import sys; sys.path.insert(0,'tools')
from fw import *
from capstone import *
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB); md.skipdata=True
def s(a):
    if not (B<=a<B+len(D)): return hex(a)
    x=D[a-B:a-B+90].split(b'\0')[0]
    return hex(a)+(' "'+x.decode()+'"' if len(x)>4 and all(32<=c<127 or c in(9,10) for c in x) else '')
def run(a,n):
    lit={}
    for i in md.disasm(b(a,n),a):
        n_=''
        if i.mnemonic.startswith('ldr') and '[pc' in i.op_str:
            r=i.op_str.split(',')[0]; off=int(i.op_str.split('#')[1].rstrip(']'),16) if '#' in i.op_str else 0
            try: v=u32(((i.address+4)&~3)+off); lit[r]=v; n_='='+hex(v)
            except Exception: pass
        elif i.mnemonic=='add' and i.op_str.endswith(', pc'):
            r=i.op_str.split(',')[0]
            if r in lit: n_=s((lit[r]+i.address+4)&0xffffffff)
        print(f'{i.address:08x} {i.mnemonic} {i.op_str}'+('   ; '+n_ if n_ else ''))
for q in sys.argv[1:]:
    a,n=q.split(':'); print('=====',q); run(int(a,16),int(n,0))
