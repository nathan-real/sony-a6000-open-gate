import hashlib, struct, pathlib
P=pathlib.Path(__file__).resolve().parent.parent/'firmware/fw321/firmware.tar_unpacked/0700_part_image/dev/nflasha3_unpacked_unpacked/av-cam.bin'
D=P.read_bytes()
assert hashlib.sha256(D).hexdigest()=='b60c845ccb90c0ff86b7f62f1f3f2ecda714aa20c37805959ebee2b429e56bb9'
B=0x43541000
def b(a,n): return D[a-B:a-B+n]
def u16(a): return struct.unpack('<H',b(a,2))[0]
def u32(a): return struct.unpack('<I',b(a,4))[0]
def dis(a,n=60):
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
    for i in list(Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(b(a,n*4),a))[:n]: print(f'{i.address:08x} {i.bytes.hex():8s} {i.mnemonic} {i.op_str}')
