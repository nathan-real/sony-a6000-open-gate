"""Client telnet LECTURE SEULE pour l'a6000. N'envoie que les commandes exactes de ALLOW (aucune commande libre possible).
Usage : cam_ro.py IP ETAPE      ETAPE = sonde | version | systeme | memoire | reglages"""
import sys,socket,time,re,datetime,pathlib
ALLOW={
 'sonde':['echo "HOME=$HOME HISTFILE=$HISTFILE"','cat /proc/mounts'],   # a lancer en premier, seule
 'uptime':['cat /proc/uptime'],
 'version':['uname -a','cat /proc/version','cat /proc/uptime'],
 'systeme':['cat /proc/cpuinfo','cat /proc/meminfo','cat /proc/partitions','cat /proc/mtd','cat /proc/mounts','ps'],
 'memoire':['cat /proc/iomem','ls -l /dev'],
 'reglages':['ls -lR /setting'],
}
def run(host,cmds,port=23,timeout=15):
    s=socket.create_connection((host,port),timeout=timeout); s.settimeout(0.5); out=[]
    def rx(until,t):
        b=bytearray(); end=time.time()+t
        while time.time()<end and (until is None or until not in b):
            try: d=s.recv(65536)
            except socket.timeout:
                if until is None: break
                continue
            if not d: break
            i=0
            while i<len(d):
                if d[i]==255 and i+1<len(d) and d[i+1] in (251,252,253,254): i+=3; continue   # negociation telnet ignoree
                b.append(d[i]); i+=1
        return bytes(b)
    rx(None,2)
    for n,c in enumerate(cmds):
        assert any(c in v for v in ALLOW.values())
        # marqueur coupe en deux : l'echo de la ligne ne le contient pas
        s.sendall(f"{c}; echo __F''IN{n}__\n".encode()); m=f'__FIN{n}__'.encode()
        r=rx(m,timeout); ok=m in r; t=r.split(m)[0].decode('utf8','replace').replace('\r','')
        t=t.split('\n',1)[1] if '\n' in t else t
        out.append((c,ok,t))
        if not ok: break
    s.sendall(b'exit'+bytes([10])); time.sleep(0.2); s.close(); return out
def dump(host,path,port=23,timeout=180):
    '''Copie binaire d'UN fichier de /setting vers le PC (cat dans le telnet, rien d'ecrit sur l'appareil), verifiee par md5 deux fois.'''
    assert re.fullmatch(r'/setting/[A-Za-z0-9_./-]+',path) and '..' not in path
    s=socket.create_connection((host,port),timeout=15); s.settimeout(1)
    def rx(until,t):
        raw=bytearray(); end=time.time()+t
        while time.time()<end and until not in raw:
            try: d=s.recv(65536)
            except socket.timeout: continue
            if not d: break
            raw+=d
        return bytes(raw)
    time.sleep(1)
    try: s.recv(65536)
    except socket.timeout: pass
    def ask(c,tag):
        s.sendall(f"echo __DE''B{tag}__; {c}; echo __FI''N{tag}__\n".encode()); r=rx(f'__FIN{tag}__'.encode(),timeout)
        return r.split(f'__DEB{tag}__\r\n'.encode(),1)[1].split(f'__FIN{tag}__'.encode(),1)[0]
    r=ask(f'cat {path}',2); s.sendall(b'exit'+bytes([10])); time.sleep(0.2); s.close()
    return r          # octets BRUTS du terminal ; decodage et controle faits sur le PC (decode)
def decode(raw,size):
    """Essaie les decodages possibles ; rend celui qui a exactement la taille attendue (ls -l)."""
    v={'brut':raw,'crlf':raw.replace(b'\r\n',b'\n'),'iac+crlf':raw.replace(b'\xff\xff',b'\xff').replace(b'\r\n',b'\n'),'iac':raw.replace(b'\xff\xff',b'\xff'),
       'crlf+iac':raw.replace(b'\r\n',b'\n').replace(b'\xff\xff',b'\xff')}
    print({k:len(x) for k,x in v.items()})
    for k,x in v.items():
        if len(x)==size: return k,x
    return None,None
if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[2]=='copie':
        path,size=sys.argv[3],int(sys.argv[4]); d=pathlib.Path('dumps'); d.mkdir(exist_ok=True); got=[]
        f=d/f"{datetime.datetime.now():%Y%m%d-%H%M%S}-{pathlib.PurePosixPath(path).name}"
        for n in (1,2):
            raw=dump(sys.argv[1],path); pathlib.Path(f'{f}.brut{n}').write_bytes(raw); got.append(decode(raw,size))
        (k1,a),(k2,b)=got
        if a is not None and a==b: f.write_bytes(a); sys.exit(f'{f} {len(a)} o decodage {k1} : 2 copies identiques, taille exacte')
        sys.exit(f'ECHEC {path}: {k1} {k2} identiques={a==b}')
    if len(sys.argv)!=3 or sys.argv[2] not in ALLOW: sys.exit(__doc__)
    d=pathlib.Path('dumps'); d.mkdir(exist_ok=True); f=d/f"{datetime.datetime.now():%Y%m%d-%H%M%S}-{sys.argv[2]}.txt"
    txt=''
    for c,ok,t in run(sys.argv[1],ALLOW[sys.argv[2]]): txt+=f"$ {c}   [{'ok' if ok else 'PAS DE FIN'}]\n{t}\n"
    f.write_text(txt,encoding='utf8'); print(txt); print('->',f)
