# champs du bloc perturbes -> octets de la sortie de la conversion
import sys,struct; sys.path.insert(0,'tools')
import build_b as bb; from emu_b import conv
a=conv(bb.blk)
for o in (0x264,0x26c,0x2d4,0x42e,0x472,0x476,0x102):
    x=bytearray(bb.blk); struct.pack_into('<H',x,o,struct.unpack_from('<H',x,o)[0]^0x10); c=conv(x); print(hex(o),[hex(i) for i in range(len(a)) if a[i]!=c[i]][:8])
