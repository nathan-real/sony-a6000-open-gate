"""Sauvegarde LECTURE SEULE de fichiers de /setting (liste fixe) en hexadecimal par telnet. Usage : cam_hd.py IP NOM|tous"""
import sys,re,time,socket,datetime,pathlib,hashlib
FILES={'Backup.bin':852647,'Backup.bak':852647,'init_bk.bak':1346048,'DmmConfig.bin':94916,'kemco.txt':2516,'ulogio.bin':3236,'updater/dat4':2}
def parse(t):
    out=bytearray()
    for l in t.splitlines():
        m=re.match(r'^([0-9a-f]{8}): ((?:[0-9a-f]{2} ?){1,16})',l)
        if not m: continue
        x=bytes.fromhex(m[2][:48]); 
        if int(m[1],16)!=len(out): raise ValueError(f'trou a {m[1]} (attendu {len(out):08x})')
        out+=x
    return bytes(out)
def read(host,name,port=23,timeout=300):
    assert name in FILES
    s=socket.create_connection((host,port),timeout=15); s.settimeout(1); time.sleep(1)
    try: s.recv(65536)
    except socket.timeout: pass
    c=f'chroot /android /system/bin/hd /proc/self/fd/0 < /setting/{name}'
    s.sendall(f"echo __DE''B__; {c}; echo __FI''N__\n".encode())
    r=bytearray(); end=time.time()+timeout
    while time.time()<end and b'__FIN__' not in r[-65536*2:]:
        try: d=s.recv(65536)
        except socket.timeout: continue
        if not d: break
        r+=d
    s.sendall(b'exit'+bytes([10])); time.sleep(0.2); s.close(); return bytes(r)
def save(host,name,port=23):
    d=pathlib.Path('dumps')/'setting'; d.mkdir(parents=True,exist_ok=True); st=f'{datetime.datetime.now():%Y%m%d-%H%M%S}'; base=name.replace('/','_'); res=[]
    for n in (1,2):
        r=read(host,name,port); (d/f'{st}-{base}.hd{n}.txt').write_bytes(r)
        if b'__FIN__' not in r: return f'{name}: ECHEC lecture {n} incomplete ({len(r)} o)'
        t=r.split(b'__DEB__',1)[1].split(b'__FIN__')[0].decode('latin1').replace('\r','')
        try: res.append(parse(t))
        except ValueError as e: return f'{name}: ECHEC decodage {e}'
    ok=len(res[0])==FILES[name] and res[0]==res[1]
    if ok: (d/f'{st}-{base}').write_bytes(res[0])
    return f"{name}: {'OK' if ok else 'ECHEC'} {len(res[0])}/{FILES[name]} o, identiques={res[0]==res[1]}, sha256 {hashlib.sha256(res[0]).hexdigest()[:16]}"
if __name__=='__main__':
    if len(sys.argv)!=3 or (sys.argv[2] not in FILES and sys.argv[2]!='tous'): sys.exit(__doc__)
    for n in (FILES if sys.argv[2]=='tous' else [sys.argv[2]]):
        m=save(sys.argv[1],n); print(m,flush=True)
        if 'OK' not in m: sys.exit(1)
