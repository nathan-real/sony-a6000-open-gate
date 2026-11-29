"""Essai B : 24p (mode 0x19) avec fenetre capteur 1996x1324 et sortie 3:2. Adresses FIXES, RAM seulement. VISEE SEULEMENT (pas de film).
Principe : tout est ecrit en mode PHOTO (tables de 0x19 inertes), l'utilisateur passe en video, regarde, revient en PHOTO, puis restauration.
Sans --accord : affiche le plan. Reel : patch_b.py IP --accord "ECRIRE B" """
import sys,re,time,struct,datetime,os; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p, patch_c as q
from fw import b as officiel
from build_b import blk as BLOC, DS, NS, NH
from b_dfe12 import L as DFE12
P=lambda v:v+0x40000000
DEP=332-3*DS//2                     # depart de fenetre (lignes capteur) : meme centre que l original
ZV=0x43fb8500; RV=ZV+0x490; QV=RV+0x28
LIG=bytearray(officiel(0x43bb91fc,0x28)); struct.pack_into('<H',LIG,0xe,NS); struct.pack_into('<H',LIG,0x14,NS)
BL2=bytearray(officiel(0x43bb91cc,8)); struct.pack_into('<H',BL2,4,1193+DS)
ZONE=bytes(BLOC)+bytes(LIG)+bytes(BL2); assert len(ZONE)==0x4c0
L32=lambda v:struct.pack('<I',v)
LIT=0x436ccd8c; LITN=(ZV-(0x436ccd4c+2+4))&0xffffffff
def hw(v,new):
    'demi-mot contenant l octet v : (adresse, ancien, neuf)'
    a=v&~1; o=officiel(a,2); n=bytearray(o); n[v-a]=new; return (P(a),o,bytes(n))
# ordre d ecriture ; restauration en ordre inverse (la zone est remise a zero en dernier)
ETAPES=[(f'DFE reg {reg:#x}',P(ad),L32(o),L32(n)) for ad,o,n,reg in DFE12]+[('DFE objet',P(0x43fe9344),officiel(0x43fe9344,8),L32(RV)+L32(QV)),
        ('DFE octet',)+hw(0x436d0245,0x1c),
        ('fenetre 11',)+hw(0x43fe9bbf,DEP&255),('fenetre 12',)+hw(0x43fe9bd3,DEP>>8),('fenetre 13',)+hw(0x43fe9be7,NS&255),('fenetre 14',)+hw(0x43fe9bfb,NS>>8),
        ('Camcore',P(0x43e7fe74),L32(1124),L32(NH)),
        ('geometrie',P(LIT),officiel(LIT,4),L32(LITN)),
        ('aspect A1',0x8354ab0a,bytes([0x21,0x29]),bytes([0x1b,0x29]))]
if DS!=200: ETAPES=[e for e in ETAPES if e[0]!='aspect A1']      # B-mini : sortie 16:9 d origine
ETAPES=[e for e in ETAPES if e[2]!=e[3]]
GARDES=(150,180)
CPTS=[('expo',0x83f3e3d0,4),('CamOutV',0x83e9d760,8)]   # 0x43f3e3d4 : passages de l exposition ; 0x43e9d768 : trame sortie (evenement CamOutV)
def ecr(pa,v):
    n=len(v); assert n in(2,4,8,16) and pa%n==0 or n==8 and pa%4==0
    if n==8: return ecr(pa,v[:4])+'; '+ecr(pa+4,v[4:])
    return f"echo -ne '{p.octal(v)}' | dd of={p.MEM} bs={n} seek={pa//n} count=1 2>/dev/null"
MAXL=700          # longueur maximale d une ligne envoyee : le shell de l appareil semble couper vers 1024
CMDS=[ecr(e[1],e[2]) for e in reversed(ETAPES)]
FONCS=[]
for c in CMDS:
    if FONCS and len(FONCS[-1])+len(c)<MAXL-60: FONCS[-1]+='; '+c
    else: FONCS.append(c)
DEFS=[f'r{i}() {{ {c}; }}' for i,c in enumerate(FONCS)]
def garde(s): return f"(trap '' HUP; sleep {s}; {'; '.join(f'r{i}' for i in range(len(FONCS)))}) </dev/null >/dev/null 2>&1 & echo GARDE=$!"
def lire(S,pa,n):
    'n octets a pa, via lignes de 16 octets ; None si illisible'
    a=pa&~15; e=(pa+n+15)&~15; assert 0x83541000<=a and e<=0x84026da0 and e-a<=0x4d0
    try: g=p.hexa(S.cmd(f'dd if={p.MEM} bs=16 skip={a//16} count={(e-a)//16} 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0',t=25))
    except ValueError: return None
    return g[pa-a:pa-a+n] if len(g)==e-a else None
def ecrire_zone(S,d):
    for i in range(0,len(d),16): S.cmd(ecr(P(ZV)+i,d[i:i+16]))
    return lire(S,P(ZV),len(d))==d
def vie(S,attente,n=4,pas=1.0):
    "True si TOUS les compteurs avancent entre chaque lecture, False sinon, None si illisible"
    v={c[0]:[] for c in CPTS}
    for i in range(n):
        for nom,a,o in CPTS:
            x=lire(S,a,16)
            if x is None: return None
            v[nom].append(struct.unpack_from('<I',x,o)[0])
        if i<n-1: attente(pas)
    return all(0<((b-a)&0xffffffff)<400 for w in v.values() for a,b in zip(w,w[1:]))
def essai(host,port=23,log=print,attente=time.sleep,att_video=45,vue=15,att_photo=40):
    S=p.Session(host,port); ecrit=False; zone=False
    cmd0=S.cmd
    def cmd(c,t=15):
        assert len(c)<MAXL, f'ligne trop longue ({len(c)})'
        return cmd0(c,t)
    S.cmd=cmd
    def rendre():
        'relit chaque element ; vrai si tout est d origine'
        for n in range(3):
            for e in reversed(ETAPES): S.cmd(ecr(e[1],e[2]))
            bad=[e[0] for e in ETAPES if lire(S,e[1],len(e[2]))!=e[2]]
            log(f'restauration {n+1} : '+('tout d origine' if not bad else 'NON CONFORME '+', '.join(bad)))
            if not bad: return True
        return False
    def echec(m):
        if not rendre(): raise p.Danger('restauration non confirmee ; '+m)
        if zone: S.cmd('true'); ecrire_zone(S,bytes(len(ZONE)))
        raise p.Abandon(m+' ; etat d origine confirme')
    def attendre(voulu,limite):
        t=0; m=None
        while t<limite:
            m=q.mode(S)
            if m==voulu: return True
            attente(2); t+=2
        return False
    try:
        for e in ETAPES:
            if lire(S,e[1],len(e[2]))!=e[2]: raise p.Abandon(f'{e[0]} : octets differents de l origine')
        if lire(S,P(ZV),len(ZONE))!=bytes(len(ZONE)): raise p.Abandon('zone RAM non nulle')
        x=q.rd16(S,q.ETAT['aspect']); av=None if x is None else struct.unpack_from('<I',x,4)[0]; m=q.mode(S)
        log(f'avant : mode {m if m is None else hex(m)} aspect {av}')
        if m!=1 or av!=2: raise p.Abandon('il faut le mode PHOTO, rapport 3:2 (mode 0x01, aspect 2)')
        fl=q.rd16(S,0x83fa7d50)
        if fl is None or fl[0]!=0: raise p.Abandon('canal 0x13 actif')
        v=vie(S,attente); log(f'image vivante avant : {v}')
        if v is not True: raise p.Abandon('temoin d image inutilisable (statistiques figees ou illisibles) : rien ecrit')
        r=p.lire_reglage(S); log(f'0x510023 = {r.hex()}')
        if r==bytes([1]): raise p.Abandon('0x510023 vaut 1')
        for v in (ZONE[:16],ETAPES[0][3][:4],ETAPES[1][3]):
            if p.hexa(S.cmd(p.C_enc(v)))!=v: raise p.Abandon('encodage non conforme')
        for d in DEFS: S.cmd(d)
        if p.hexa(S.cmd("type " + " ".join(f"r{i}" for i in range(len(FONCS))) + " >/dev/null && echo -n ok | chroot /android /system/bin/hd /proc/self/fd/0"))!=b'ok': raise p.Abandon('fonctions de garde non definies')
        pids=[]
        for s in GARDES:
            k=re.search('GARDE=([0-9]+)',S.cmd(garde(s)))
            if not k: raise p.Abandon('garde non lancee')
            pids.append(k[1])
        for z in pids:
            if not p.vivante(S.cmd(p.C_vie(z)),z): raise p.Abandon(f'garde {z} morte')
        log(f'gardes {pids} actives ({GARDES} s)')
        ecrit=True; zone=True
        if not ecrire_zone(S,ZONE): echec('zone mal ecrite')
        log('zone ecrite et relue')
        for e in ETAPES:
            if lire(S,e[1],len(e[2]))!=e[2]: echec(f'{e[0]} a change juste avant l ecriture')
            S.cmd(ecr(e[1],e[3])); g=lire(S,e[1],len(e[3]))
            if g!=e[3]: echec(f'{e[0]} mal ecrit')
        if q.mode(S)!=1: echec('le mode a change pendant l ecriture')
        log('TOUT EST EN PLACE, mode PHOTO : PASSE EN VIDEO 24p MAINTENANT, SANS FILMER')
        if not attendre(0x19,att_video): echec('mode 0x19 non vu')
        attente(2); v=vie(S,attente); log(f'image vivante en video : {v}')
        if v is not True:
            log('IMAGE FIGEE ou temoin illisible : restauration immediate'); ok=False
            if not rendre(): raise p.Danger('restauration non confirmee apres image figee')
            raise p.Danger('IMAGE FIGEE en video ; octets restaures et relus, mais le circuit peut rester bloque : retire la batterie (voyant d acces eteint), sans passer par l interrupteur')
        rc=p.lire_rect(S); f=q.rd16(S,0x83fa7d50); l=q.rd16(S,0x83f41c40)
        log(f'mode 0x19 vu ; rectangle {rc} ; drapeau 0x13 = {f[0] if f else "?"} ; mode IDT +0x74 = {struct.unpack_from("<I",l,8)[0] if l else "?"}')
        log(f'REGARDE L ECRAN {vue} s'); attente(vue)
        log('REVIENS EN PHOTO MAINTENANT'); ok=attendre(1,att_photo)
        if not ok: log('ATTENTION : mode photo non vu, restauration quand meme')
        if not rendre(): raise p.Danger('restauration non confirmee')
        if ok and not ecrire_zone(S,bytes(len(ZONE))): log('zone non remise a zero (sans effet, disparait a l extinction)')
        elif ok: zone=False; log('zone remise a zero')
        return 'TERMINE : B applique en visee, restaure et relu'+(f' (+{DS} lignes)' if DS!=200 else '')+('' if ok else ' (mode photo non vu avant restauration)')
    except (ConnectionError,OSError,IndexError,ValueError) as e:
        if ecrit: raise p.Danger(f'connexion ou lecture perdue APRES ecriture ({e!r}) : gardes a {GARDES[0]} s')
        raise p.Abandon(f'connexion ou lecture perdue avant ecriture ({e!r}) : rien ecrit')
    finally: S.close()
if __name__=='__main__':
    a=sys.argv[1:]
    if '--accord' not in a:
        print('zone',hex(P(ZV)),len(ZONE),'octets'); [print(f'{e[0]:11s} {e[1]:#x} {e[2].hex()} -> {e[3].hex()}') for e in ETAPES]; print('longueur garde',len(garde(150)),'; definitions',[len(d) for d in DEFS]); sys.exit()
    mot=a[a.index('--accord')+1]
    if mot!={200:'ECRIRE B',8:'ECRIRE B MINI',0:'ECRIRE B ZERO'}.get(DS): sys.exit('accord invalide pour B_DS=%d'%DS)
    if DS!=0 and os.environ.get('I_ACCEPT_THIS_FREEZES_THE_CAMERA')!='yes':
        sys.exit('REFUSED: B_DS=8 and B_DS=200 FROZE the test camera (see FINDINGS.md). Set I_ACCEPT_THIS_FREEZES_THE_CAMERA=yes only if you accept that.')
    J=[]
    def log(m): m=f'{datetime.datetime.now():%H:%M:%S} {m}'; print(m,flush=True); J.append(m)
    try: log(essai(a[0],log=log))
    except p.Abandon as e: log(f'ABANDON (etat d origine) : {e}')
    except p.Danger as e: log(f'!!! DANGER : {e}')
    finally: (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-B.txt').write_text(chr(10).join(J),encoding='utf8')
