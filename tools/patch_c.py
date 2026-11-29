"""Essais C : octets de forcage prevus par Sony (donnees). Adresses FIXES.
C1 : 0x83e95985 = 1 -> visee PHOTO en mode 0x03 au lieu de 0x01.  C2 : 0x83e95a03 = 3 -> mode 0x03 partout (non autorise pour l instant).
Sans --accord : affiche les commandes. Reel : patch_c.py IP --accord "ECRIRE C1" [--duree 30]"""
import sys,re,time,struct,datetime,os; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p
from fw import b as officiel
VAR={'C1':dict(octet=0x83e95985,valeur=1,ligne=0x83e95980,code=0x8380de80,depart=0x01,attendu=0x03),
     'C2':dict(octet=0x83e95a03,valeur=3,ligne=0x83e95a00,code=0x837937c0,depart=0x1a,attendu=0x03,format=2)}
ETAT={'ptr':0x83e99210,'mode':0x83e9bb30,'format':0x83e9bcc0,'aspect':0x83e9bb10}
def rd16(S,a):
    assert a%16==0 and 0x83541000<=a<0x84026da0
    try: g=p.hexa(S.cmd(f'dd if={p.MEM} bs=16 skip={a//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0'))
    except ValueError: return None
    return g if len(g)==16 else None
def mode(S):
    a,c=rd16(S,ETAT['ptr']),rd16(S,ETAT['mode'])
    if a is None or c is None or struct.unpack_from('<I',a)[0]!=0x43e9baec: return None
    return struct.unpack_from('<I',c)[0]
def ecr(pa,v): return f"echo -ne '{p.octal(v)}' | dd of={p.MEM} bs=2 seek={pa//2} count=1 2>/dev/null"
def garde(s,pa,v): return f"(trap '' HUP; sleep {s}; {ecr(pa,v)}) </dev/null >/dev/null 2>&1 & echo GARDE=$!"
def essai(nom,host,port=23,duree=30,log=print,attente=time.sleep):
    v=VAR[nom]; off=v['octet']-v['ligne']; hw=v['octet']&~1; hoff=hw-v['ligne']; pos=v['octet']-hw
    S=p.Session(host,port); ecrit=False; orig=None
    def rendre():
        for n in range(3):
            S.cmd(ecr(hw,orig)); g2=rd16(S,v['ligne']); log(f'restauration {n+1} : {g2.hex(" ") if g2 else None}')
            if g2 is not None and g2[hoff:hoff+2]==orig: return True
        return False
    try:
        if rd16(S,v['code'])!=officiel(v['code']-0x40000000,16): raise p.Abandon('code officiel different autour du choix de mode')
        L=rd16(S,v['ligne']); log('avant  : '+(L.hex(' ') if L else 'ILLISIBLE'))
        if L is None or L[off]!=0: raise p.Abandon('octet de forcage different de 0')
        m=mode(S); log(f'mode en cours : {m if m is None else hex(m)} ; rectangle : {p.lire_rect(S)}')
        if m is None or (v['depart'] is not None and m!=v['depart']): raise p.Abandon(f'mode de depart inattendu (attendu {hex(v["depart"])}, visee photo)')
        if 'format' in v:
            f,a=rd16(S,ETAT['format']),rd16(S,ETAT['aspect']); fv=None if f is None else struct.unpack_from('<I',f)[0]; av=None if a is None else struct.unpack_from('<I',a,4)[0]; log(f'format {fv} aspect {av}')
            if fv!=v['format'] or av!=0: raise p.Abandon('il faut la visee VIDEO 30p (format 2, aspect 0)')
        r=p.lire_reglage(S); log(f'0x510023 = {r.hex()}')
        if r==bytes([1]): raise p.Abandon('0x510023 vaut 1')
        orig=bytes(L[hoff:hoff+2]); neuf=bytearray(orig); neuf[pos]=v['valeur']; neuf=bytes(neuf); log(f'demi-mot {hw:#x} : {orig.hex()} -> {neuf.hex()}')
        for x in (orig,neuf):
            h=p.hexa(S.cmd(p.C_enc(x)))
            if h!=x: raise p.Abandon(f'encodage {h.hex()} au lieu de {x.hex()}')
        pids=[]
        for s in p.GARDES:
            k=re.search('GARDE=([0-9]+)',S.cmd(garde(s,hw,orig)))
            if not k: raise p.Abandon('garde non lancee')
            pids.append(k[1])
        for q in pids:
            if not p.vivante(S.cmd(p.C_vie(q)),q): raise p.Abandon(f'garde {q} morte')
        log(f'gardes {pids} actives ({p.GARDES} s)')
        L2=rd16(S,v['ligne'])
        if L2!=L: raise p.Abandon('zone changee juste avant l ecriture')
        ecrit=True; S.cmd(ecr(hw,neuf)); g=rd16(S,v['ligne']); log('apres  : '+(g.hex(' ') if g else 'ILLISIBLE'))
        exp=bytearray(L); exp[off]=v['valeur']
        if g!=bytes(exp):
            log('RELECTURE NON CONFORME -> restauration')
            if not rendre(): raise p.Danger('restauration non confirmee')
            raise p.Abandon('ecriture non conforme, etat d origine confirme')
        log(f'EN PLACE, observation {duree} s : REGARDE L ECRAN (ne touche pas au declencheur)'); t=0; vu=None
        while t<min(12,duree):
            attente(2); t+=2; vu=mode(S)
            if vu==v['attendu']: break
        log(f'mode pendant : {vu if vu is None else hex(vu)} ; rectangle : {p.lire_rect(S)}'); attente(max(0,duree-t))
        if not rendre(): raise p.Danger('restauration non confirmee')
        attente(3); m2=mode(S); log(f'mode apres : {m2 if m2 is None else hex(m2)} ; rectangle : {p.lire_rect(S)}')
        return f'TERMINE : mode pendant = {vu if vu is None else hex(vu)} (attendu {hex(v["attendu"])}), octet restaure et relu'
    except (ConnectionError,OSError,IndexError,ValueError) as e:
        if ecrit: raise p.Danger(f'connexion ou lecture perdue APRES ecriture ({e!r}) : garde a {p.GARDES[0]} s')
        raise p.Abandon(f'connexion ou lecture perdue avant ecriture ({e!r}) : rien ecrit')
    finally: S.close()
if __name__=='__main__':
    a=sys.argv[1:]
    if '--accord' not in a:
        for n in VAR: print(n,hex(VAR[n]['octet']),'->',VAR[n]['valeur'],'|',ecr(VAR[n]['octet']&~1,bytes([0,VAR[n]['valeur']])),'(voisin = valeur lue)')
        sys.exit()
    mot=a[a.index('--accord')+1]
    if mot not in ('ECRIRE C1','ECRIRE C2'): sys.exit('accord invalide')
    nom=mot.split()[1]
    d=int(a[a.index('--duree')+1]) if '--duree' in a else 30
    if not 5<=d<=40: sys.exit('duree 5 a 40')
    J=[]
    def log(m): m=f'{datetime.datetime.now():%H:%M:%S} {m}'; print(m,flush=True); J.append(m)
    try: log(essai(nom,a[0],duree=d,log=log))
    except p.Abandon as e: log(f'ABANDON (etat d origine) : {e}')
    except p.Danger as e: log(f'!!! DANGER : {e}')
    finally: (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-{nom}.txt').write_text(chr(10).join(J),encoding='utf8')
