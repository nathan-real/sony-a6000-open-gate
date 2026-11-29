import sys; sys.path.insert(0,'tools')
from fw import *
modes=[u32(0x43fea070+4*i) for i in range(13)]
print('modes',[hex(m) for m in modes])
print('--- camcore 72B (u16 x36), colonnes=modes')
rows=[[u16(0x43bc16dc+72*i+2*j) for j in range(36)] for i in range(13)]
print('  off '+' '.join(f'{m:5x}' for m in modes))
for j in range(36): 
    v=[rows[i][j] for i in range(13)]
    if any(v): print(f'+0x{2*j:02x} '+' '.join(f'{x:5d}' for x in v))
print('--- A / B')
for i,m in enumerate(modes): print(hex(m),struct.unpack('<III',b(0x43bc1ae8+12*i,12)),struct.unpack('<III',b(0x43bc1b84+12*i,12)))
print('--- matrice 59x20 (adresse: valeurs), * = differe entre modes')
for k in range(59):
    r=b(0x43fe9b74+20*k,20); p,=struct.unpack('<I',r[:4]); ad=u16(p-2); vals=r[4:17]
    if len(set(vals))>1: print(f'{ad:03x} '+' '.join(f'{x:5x}' for x in vals))
for name,a,sz in (('24B',0x43bc1c20,24),('36B',0x43bc1d58,36),('28B',0x43bc20dc,28)):
    print('---',name)
    for j in range(0,sz,2):
        v=[u16(a+sz*i+j) for i in range(13)]
        if any(v): print(f'+0x{j:02x} '+' '.join(f'{x:5d}' for x in v))
print('--- sites G113')
for a in (0x4361255C,0x43a7bfba,0x43612364): print(hex(a),b(a,4).hex())
print('cave nulle', not any(b(0x43fb8480,0x200)))
