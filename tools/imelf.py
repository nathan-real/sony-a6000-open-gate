import sys
from capstone import *; from elftools.elf.elffile import ELFFile
P='firmware/fw321/firmware.tar_unpacked/0700_part_image/dev/nflasha15_unpacked_unpacked/bin/im.elf'
d=open(P,'rb').read(); e=ELFFile(open(P,'rb'))
segs=[(s['p_vaddr'],s['p_offset'],s['p_filesz']) for s in e.iter_segments() if s['p_type']=='PT_LOAD']
def off(a):
    for v,o,n in segs:
        if v<=a<v+n: return o+a-v
import struct
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB); md.skipdata=True
def show(a,n):
    o=off(a)
    for i in md.disasm(d[o:o+n],a):
        x=''
        if '[pc' in i.op_str and i.mnemonic.startswith('ldr') and '#' in i.op_str:
            t=((i.address+4)&~3)+int(i.op_str.split('#')[1].rstrip(']'),16); v=struct.unpack_from('<I',d,off(t))[0]; s=off(v)
            x=f'; ={v:#x}'+(' "'+d[s:s+40].split(b"\0")[0].decode('latin1')+'"' if s and 32<=d[s]<127 else '')
        print(f'{i.address:06x} {i.mnemonic} {i.op_str} {x}')
print([(hex(a),hex(b),hex(c)) for a,b,c in segs])
for q in sys.argv[1:]:
    a,n=q.split(':'); print('==',a); show(int(a,16),int(n,0))
