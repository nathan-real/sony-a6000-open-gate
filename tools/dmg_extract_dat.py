"""Extrait FirmwareData_*.dat d'un DMG UDIF (PC uniquement, aucune action appareil)."""
import sys, struct, plistlib, zlib, bz2, hashlib
src, dst, want = sys.argv[1:4]
d = open(src,'rb').read()
k = d[-512:]; assert k[:4]==b'koly'
dfo, = struct.unpack('>Q', k[24:32]); xo, xl = struct.unpack('>QQ', k[216:232])
img = bytearray()
pl = plistlib.loads(d[xo:xo+xl])
for b in pl['resource-fork']['blkx']:
    m = b['Data']; first, = struct.unpack('>Q', m[8:16]); doff,=struct.unpack('>Q',m[24:32]); n, = struct.unpack('>I', m[200:204])
    for i in range(n):
        t,_,so,sc,co,cl = struct.unpack('>IIQQQQ', m[204+40*i:244+40*i])
        if t in (0xffffffff,0x7ffffffe): continue
        c = d[dfo+doff+co:dfo+doff+co+cl]
        if t==0x80000005: o=zlib.decompress(c)
        elif t==0x80000006: o=bz2.decompress(c)
        elif t==1: o=c
        elif t in (0,2): o=bytes(sc*512)
        else: raise SystemExit('type %x'%t)
        a=(first+so)*512
        if len(img)<a+sc*512: img.extend(bytes(a+sc*512-len(img)))
        img[a:a+len(o)]=o
print('image', len(img))
# localise l'entree catalogue HFS+ du fichier et lit ses extents (8 max)
name='FirmwareData_ILCE6000V321.dat'.encode('utf-16-be')
vh=img.find(b'H+\x00\x04'); 
while vh>=0 and (vh%512): vh=img.find(b'H+\x00\x04',vh+1)
base=vh-1024; bs,=struct.unpack('>I',img[vh+40:vh+44]); print('HFS+',hex(base),'bs',bs)
p=-1
while (p:=img.find(name,p+1))>=0:
    r=p+len(name); t,=struct.unpack('>h',img[r:r+2])
    print('cat',hex(p),t)
    if t!=2: continue
    f=r+88; size,_,tot=struct.unpack('>QII',img[f:f+16])
    ext=[struct.unpack('>II',img[f+16+8*i:f+24+8*i]) for i in range(8)]
    print(size,ext)
    o=b''.join(img[base+s*bs:base+(s+c)*bs] for s,c in ext if c)[:size]
    h=hashlib.sha256(o).hexdigest(); print(len(o),h)
    if h==want: open(dst,'wb').write(o); print('OK'); sys.exit(0)
sys.exit('echec')
