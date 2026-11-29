import sys; sys.path.insert(0,'tools')
from emu_b import conv; import build_b as bb
import struct
a=conv(bb.blk)
# correspondance champ source -> sortie par perturbation, pour la zone 0x240-0x2f0
for o in list(range(0x258,0x270,2))+list(range(0x2c8,0x2dc,2)):
    x=bytearray(bb.blk); struct.pack_into('<H',x,o,struct.unpack_from('<H',x,o)[0]^0x1); c=conv(x)
    print(hex(o),'->',[hex(i) for i in range(len(a)) if a[i]!=c[i]],end=' ; ')
print()
