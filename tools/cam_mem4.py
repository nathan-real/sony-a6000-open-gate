"""4 lectures ciblees (accord OWNER). Adresses FIXES, 16 octets chacune, lecture seule. Arret a la 1re difference."""
import sys,socket,time,re,datetime,pathlib; sys.path.insert(0,'tools')
from fw import b
from cam_hd import parse
A=[0x83541000,0x8354ab00,0x8380ec90]
def cmd(host,c,port=23,t=20):
    s=socket.create_connection((host,port),timeout=15); s.settimeout(1); time.sleep(1)
    try: s.recv(65536)
    except socket.timeout: pass
    s.sendall(f"echo __DE''B__; {c}; echo __FI''N__\n".encode()); r=b''; end=time.time()+t
    while time.time()<end and b'__FIN__' not in r:
        try: d=s.recv(65536)
        except socket.timeout: continue
        if not d: break
        r+=d
    s.sendall(b'exit'+bytes([10])); time.sleep(0.2); s.close()
    if b'__FIN__' not in r: raise SystemExit(f'PAS DE FIN : {r!r}')
    return r.split(b'__DEB__',1)[1].split(b'__FIN__')[0].decode('latin1').replace('\r','')
if __name__=='__main__':
    h=sys.argv[1]; log=[]
    t=cmd(h,'cat /proc/cmdline'); log.append(t); print('cmdline',len(t),'caracteres')
    for a in A:
        assert a%16==0 and 0x83541000<=a<0x84026da0
        t=cmd(h,f'dd if=/dev/mem bs=16 skip={a//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0'); log.append(hex(a)+t)
        got=parse(t); exp=b(a-0x40000000,16); print(hex(a),got.hex(' '),'| attendu',exp.hex(' '),'|','IDENTIQUE' if got==exp else 'DIFFERENT')
        if got!=exp: print('ARRET. sortie brute :',repr(t)); break
    p=pathlib.Path('dumps')/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-mem4.txt'; p.write_text('\n'.join(log),encoding='utf8'); print('->',p)
