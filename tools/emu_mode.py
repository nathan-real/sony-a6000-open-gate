"""Emule la fin du selecteur (0x4380ec96..0x4380eca0) : mode ecrit, d'origine puis avec 1a->03."""
import sys; sys.path.insert(0,'tools')
from fw import *
from unicorn import *; from unicorn.arm_const import *
for p in (0,1):
    u=Uc(UC_ARCH_ARM,UC_MODE_THUMB); u.mem_map(B&~0xfff,0x2000000); u.mem_write(B,D)
    if p: assert u.mem_read(0x4380ec96,2)==b'\x1a\x20'; u.mem_write(0x4380ec96,b'\x03')
    u.emu_start(0x4380ec96|1,0x4380eca2,count=20); print('patch' if p else 'stock','mode =',hex(struct.unpack('<I',u.mem_read(0x43eea2e4,4))[0]))
