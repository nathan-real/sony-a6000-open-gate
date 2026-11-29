"""Essai A1 : aspect 16:9 -> 3:2 en RAM, adresse et valeurs FIXES. Par defaut : n'affiche que les commandes (aucune connexion).
Ecriture reelle : patch_a1.py IP --accord "ECRIRE A1" [--duree 30]"""
import sys,re,time,socket,io,datetime,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'refs/Sony-PMCA-RE')]
PA=0x8354ab0a; LIGNE=0x8354ab00
ORIG16=bytes.fromhex('b431052b04d8dfe803f021291b303942')   # 16 octets officiels 3.21 a LIGNE
ORIG,NEUF=b'\x21\x29',b'\x1b\x29'                          # demi-mot : seul le 1er octet change
NEUF16=ORIG16[:10]+NEUF+ORIG16[12:]
MEM='/dev/mem'; GARDES=(60,90)
class Abandon(Exception): pass
class Danger(Exception): pass
octal=lambda v: ''.join(f'\\0{x:03o}' for x in v)
C_enc=lambda v: f"echo -ne '{octal(v)}' | chroot /android /system/bin/hd /proc/self/fd/0"
C_wr=lambda v: f"echo -ne '{octal(v)}' | dd of={MEM} bs=2 seek={PA//2} count=1 2>/dev/null"
C_rd=f'dd if={MEM} bs=16 skip={LIGNE//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0'
C_garde=lambda s: f"(trap '' HUP; sleep {s}; {C_wr(ORIG)}) </dev/null >/dev/null 2>&1 & echo GARDE=$!"
C_vie=lambda pid: f'cat /proc/{pid}/stat'
def vivante(t,pid):
    'Vrai seulement si le processus existe et n est pas termine (Z = zombie, X = mort)'
    m=re.search('^'+pid+' [(][^)]*[)] ([A-Za-z])',t.strip()); return bool(m) and m[1] not in 'ZXx'
C_bk='chroot /android /system/bin/hd /proc/self/fd/0 < /setting/Backup.bin'
class Session:
    def __init__(s,host,port=23):
        s.s=socket.create_connection((host,port),timeout=10); s.s.settimeout(0.5); s.n=0; time.sleep(s.pause)
        try: s.s.recv(65536)
        except socket.timeout: pass
    pause=1
    def close(s):
        'ferme le shell distant (exit) pour ne pas laisser de processus derriere nous'
        try: s.s.sendall(b'exit'+bytes([10])); time.sleep(0.2)
        except OSError: pass
        s.s.close()
    def cmd(s,c,t=15):
        s.n+=1; m=f'{s.n}'; sep='' if c.endswith('&') else ';'
        s.s.sendall(f"echo __DE''B{m}__; {c}{sep} echo __FI''N{m}__\n".encode()); r=bytearray(); end=time.time()+t; fin=f'__FIN{m}__'.encode()
        while fin not in r[-200000:]:
            if time.time()>end: raise ConnectionError('delai depasse')
            try: d=s.s.recv(65536)
            except socket.timeout: continue
            if not d: raise ConnectionError('connexion coupee')
            r+=d
        b=bytes(r).split(f'__DEB{m}__'.encode(),1)[1].split(fin)[0]
        return b.decode('latin1').replace('\r','')
def hexa(t):
    from cam_hd import parse
    return parse(t)
def lire(S):
    try: g=hexa(S.cmd(C_rd))
    except ValueError: g=b''
    return g
RECT=(0x83f7bed0,0x83f7bce0)   # copies du rectangle calcule par 0x4354a678 (lecture seule)
def lire_rect(S):
    'taille du flux, puis x, y, largeur, hauteur du rectangle que la camera vient de calculer'
    import struct; g=[]
    for a in RECT:
        assert a%16==0 and 0x83541000<=a<0x84026da0
        t=S.cmd(f'dd if={MEM} bs=16 skip={a//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0')
        try: g.append(hexa(t))
        except ValueError: return None      # ne doit jamais empecher la restauration
    if len(g[0])!=16 or len(g[1])!=16: return None
    h19c,x,y,w19a=struct.unpack_from('<4H',g[0],0); w,h=struct.unpack_from('<2H',g[1],8)
    return dict(flux=(w19a,h19c),x=x,y=y,l=w,h=h)
def lire_reglage(S):
    from pmca.backup import BackupFile
    d=hexa(S.cmd(C_bk,t=120))
    try: return BackupFile(io.BytesIO(d)).getProperty(0x510023).data      # exception si somme de controle fausse
    except Exception as e: raise Abandon(f'Backup.bin illisible : {e!r}')
def restaurer(S,log):
    for n in range(3):
        S.cmd(C_wr(ORIG)); g=lire(S); log(f'restauration {n+1} : {g.hex(" ")}')
        if g==ORIG16: return True
    return False
def essai(host,port=23,duree=30,log=print,attente=time.sleep):
    S=Session(host,port); ecrit=False
    try:
        g=lire(S); log('avant  : '+g.hex(' ')); log(f'rectangle avant   : {lire_rect(S)}')
        if g!=ORIG16: raise Abandon('octets en RAM differents de l officiel')
        v=lire_reglage(S); log(f'0x510023 = {v.hex()}')
        if v==b'\x01': raise Abandon('0x510023 vaut 1')
        for x in (ORIG,NEUF):
            h=hexa(S.cmd(C_enc(x)))
            if h!=x: raise Abandon(f'le shell n encode pas les octets comme prevu : {h.hex()} au lieu de {x.hex()}')
        pids=[]
        for s in GARDES:
            m=re.search(r'GARDE=(\d+)',S.cmd(C_garde(s)))
            if not m: raise Abandon('garde non lancee')
            pids.append(m[1])
        for p in pids:
            if not vivante(S.cmd(C_vie(p)),p): raise Abandon(f'garde {p} morte')
        log(f'gardes {pids} actives ({GARDES} s)')
        g=lire(S)
        if g!=ORIG16: raise Abandon('octets changes juste avant l ecriture')
        ecrit=True; S.cmd(C_wr(NEUF)); g=lire(S); log('apres  : '+g.hex(' '))
        if g!=NEUF16: log('RELECTURE NON CONFORME -> restauration')
        else:
            log(f'PATCH EN PLACE, observation {duree} s'); attente(duree/2)
            log(f'rectangle pendant : {lire_rect(S)}'); attente(duree/2)
        ok=restaurer(S,log)
        if ok: attente(2); log(f'rectangle apres   : {lire_rect(S)}')
        if not ok: raise Danger('restauration non confirmee')
        if g!=NEUF16: raise Abandon('ecriture non conforme, etat d origine confirme')
        return 'REUSSI : patch applique, observe, restaure, relu'
    except (ConnectionError,OSError,IndexError,ValueError) as e:
        if ecrit: raise Danger(f'connexion ou lecture perdue APRES ecriture ({e!r}) : la garde doit restaurer dans {GARDES[0]} s ; au moindre doute retirer la batterie')
        raise Abandon(f'connexion ou lecture perdue avant ecriture ({e!r}) : rien ecrit')
    finally: S.close()
if __name__=='__main__':
    a=sys.argv[1:]
    if '--accord' not in a:
        print('--- COMMANDES (aucune connexion) ---'); print('Adresse',hex(PA),'demi-mot',ORIG.hex(),'->',NEUF.hex())
        for n,c in (('lire',C_rd),('lire reglage',C_bk),('verif encodage',C_enc(NEUF)),('garde 60 s',C_garde(60)),('garde vivante',C_vie('PID')),('ECRIRE',C_wr(NEUF)),('RESTAURER',C_wr(ORIG))): print(f'[{n}]\n  {c}')
        sys.exit()
    if a[a.index('--accord')+1]!='ECRIRE A1': sys.exit('accord invalide')
    d=int(a[a.index('--duree')+1]) if '--duree' in a else 30
    if not 5<=d<=40: sys.exit('duree 5 a 40 s')
    L=[]
    def log(m): print(m,flush=True); L.append(m)
    try: log(essai(a[0],duree=d,log=log))
    except Abandon as e: log(f'ABANDON (etat d origine) : {e}')
    except Danger as e: log(f'!!! DANGER : {e}')
    finally: (ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-A1.txt').write_text('\n'.join(L),encoding='utf8')
