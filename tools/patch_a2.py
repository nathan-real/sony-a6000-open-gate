"""Essai A2 : en video 30p, le mode 0x1a utilise les donnees du mode 0x03 (liste 0x43fea070, 1 octet). Adresses FIXES.
Sans --accord : affiche les commandes. Reel : patch_a2.py IP --accord "ECRIRE A2"
Deroulement : appareil en PHOTO -> ecriture -> OWNER passe en VIDEO 30p -> mesure -> OWNER repasse en PHOTO -> restauration."""
import sys,re,time,struct,datetime; sys.path.insert(0,__import__('os').path.dirname(__file__))
import patch_a1 as p
p.PA=0x83fea088; p.LIGNE=0x83fea080
p.ORIG16=bytes.fromhex('07000000120000000300000' + '00a000000'); p.ORIG,p.NEUF=bytes([3,0]),bytes([0x1a,0])
p.NEUF16=p.ORIG16[:8]+p.NEUF+p.ORIG16[10:]
p.C_rd=f'dd if={p.MEM} bs=16 skip={p.LIGNE//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0'
p.GARDES=(150,180)
ETAT={'ptr':0x83e99210,'mode':0x83e9bb30,'format':0x83e9bcc0}
CAM6={'id':(0x83e7fc30,4,3),'largeur':(0x83e7fc60,0,2000),'hauteur':(0x83e7fc80,0,800)}   # donnees Camcore index 6, calculees au demarrage
def ligne(S,a):
    assert a%16==0 and 0x83541000<=a<0x84026da0
    try: g=p.hexa(S.cmd(f'dd if={p.MEM} bs=16 skip={a//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0'))
    except ValueError: return None
    return g if len(g)==16 else None
def mode(S):
    a,b=ligne(S,ETAT['ptr']),ligne(S,ETAT['mode'])
    if a is None or b is None or struct.unpack_from('<I',a)[0]!=0x43e9baec: return None
    return struct.unpack_from('<I',b)[0]
def essai(host,port=23,log=print,attente=time.sleep,pas=3,t_video=45,t_total=75):
    S=p.Session(host,port); ecrit=False
    try:
        g=p.lire(S); log('avant  : '+g.hex(' '))
        if g!=p.ORIG16: raise p.Abandon('octets en RAM differents de l officiel')
        m=mode(S); log(f'mode en cours : {m if m is None else hex(m)}')
        if m!=0x01: raise p.Abandon('l appareil doit etre en visee PHOTO (mode 0x01)')
        for n,(a,o,att) in CAM6.items():
            l=ligne(S,a); v=None if l is None else struct.unpack_from('<I',l,o)[0]; log(f'Camcore[6] {n} = {v}')
            if v!=att: raise p.Abandon(f'Camcore[6] {n} : {v} au lieu de {att}')
        v=p.lire_reglage(S); log(f'0x510023 = {v.hex()}')
        if v==bytes([1]): raise p.Abandon('0x510023 vaut 1')
        for x in (p.ORIG,p.NEUF):
            h=p.hexa(S.cmd(p.C_enc(x)))
            if h!=x: raise p.Abandon(f'encodage {h.hex()} au lieu de {x.hex()}')
        pids=[]
        for s in p.GARDES:
            k=re.search(r'GARDE=(\d+)',S.cmd(p.C_garde(s)))
            if not k: raise p.Abandon('garde non lancee')
            pids.append(k[1])
        for q in pids:
            if not p.vivante(S.cmd(p.C_vie(q)),q): raise p.Abandon(f'garde {q} morte')
        log(f'gardes {pids} actives ({p.GARDES} s)')
        if p.lire(S)!=p.ORIG16 or mode(S)!=0x01: raise p.Abandon('etat change juste avant l ecriture')
        ecrit=True; S.cmd(p.C_wr(p.NEUF)); g=p.lire(S); log('apres  : '+g.hex(' '))
        if g!=p.NEUF16:
            log('RELECTURE NON CONFORME -> restauration')
            if not p.restaurer(S,log): raise p.Danger('restauration non confirmee')
            raise p.Abandon('ecriture non conforme, etat d origine confirme')
        log('PATCH EN PLACE : PASSE EN VIDEO 30p MAINTENANT'); t=0; vu=False; issue='video jamais vue'
        while t<t_total:
            attente(pas); t+=pas; m=mode(S)
            if m==0x1a and not vu: vu=True; attente(2); log(f'VIDEO vue ({t} s), rectangle : {p.lire_rect(S)} ; mode {hex(m)}. REPASSE EN PHOTO')
            elif vu and m==0x01: issue='retour photo vu'; break
            elif not vu and t>=t_video: break
        if vu and issue!='retour photo vu': issue='toujours en video'
        if issue!='retour photo vu': log(f'ATTENTION : {issue}, mode {m if m is None else hex(m)} ; restauration quand meme (l image video peut etre incoherente jusqu au retour en photo)')
        if not p.restaurer(S,log): raise p.Danger('restauration non confirmee')
        log(f'mode apres restauration : {mode(S)}')
        return f'TERMINE : {issue}, video {"vue" if vu else "NON vue"}, octet restaure et relu'
    except (ConnectionError,OSError,IndexError,ValueError) as e:
        if ecrit: raise p.Danger(f'connexion ou lecture perdue APRES ecriture ({e!r}) : repasser en PHOTO ; garde a {p.GARDES[0]} s ; au moindre doute retirer la batterie')
        raise p.Abandon(f'connexion ou lecture perdue avant ecriture ({e!r}) : rien ecrit')
    finally: S.close()
if __name__=='__main__':
    a=sys.argv[1:]
    if '--accord' not in a:
        print('Adresse',hex(p.PA),p.ORIG.hex(),'->',p.NEUF.hex())
        for n,c in (('lire',p.C_rd),('garde',p.C_garde(p.GARDES[0])),('ECRIRE',p.C_wr(p.NEUF)),('RESTAURER',p.C_wr(p.ORIG))): print(f'[{n}]  {c}')
        sys.exit()
    if a[a.index('--accord')+1]!='ECRIRE A2': sys.exit('accord invalide')
    L=[]
    def log(m): m=f'{datetime.datetime.now():%H:%M:%S} {m}'; print(m,flush=True); L.append(m)
    try: log(essai(a[0],log=log))
    except p.Abandon as e: log(f'ABANDON (etat d origine) : {e}')
    except p.Danger as e: log(f'!!! DANGER : {e}')
    finally: (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-A2.txt').write_text(chr(10).join(L),encoding='utf8')
