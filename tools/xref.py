import sys; sys.path.insert(0,'tools')
from fw import *
def find32(v):
    p=struct.pack('<I',v); i=-1; r=[]
    while (i:=D.find(p,i+1))>=0: r.append(hex(i+B))
    return r
for n,v in (('ombre 11',0x4401c75e),('ombre 11-2',0x4401c75c),('ombre 12',0x4401c7fe),('ombre 13',0x4401c716),('ombre 14',0x4401c82a),('camcore in',0x43bc16dc),('camcore out',0x43e7f9dc),('matrice',0x43fe9b74),('CS out',0x43e7f870)):
    print(n,find32(v))
for nm,v in (('1124',1124),('1140',1140)):
    r=[]
    for i in range(0,len(D)-4,4):
        if struct.unpack_from('<I',D,i)[0]==v: r.append(hex(i+B))
    print('u32',nm,len(r),r[:60])
r=[hex(i+B) for i in range(0,len(D)-4,2) if struct.unpack_from('<HH',D,i) in ((1996,1124),(1920,1124))]
print('paires u16 (1996|1920,1124)',r)
print('GOT ? entries',find32(0x43bc16dc))
