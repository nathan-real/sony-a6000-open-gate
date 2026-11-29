"""C2 + A1 : visee VIDEO 30p en mode 0x03 (octet de forcage Sony) ET aspect de sortie 3:2. Adresses FIXES, RAM seulement.
Sans --accord : affiche les commandes. Reel : patch_combo.py IP --accord "ECRIRE COMBO" [--duree 30]"""
import sys,re,time,struct,datetime,os; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p, patch_c as q
C=q.VAR['C2']; HW=C['octet']&~1; OFF=C['octet']-C['ligne']; HO=HW-C['ligne']
A_PA,A_L=0x8354ab0a,0x8354ab00; A_16=bytes.fromhex('b431052b04d8dfe803f021291b303942'); A_O,A_N=bytes([0x21,0x29]),bytes([0x1b,0x29]); A_N16=A_16[:10]+A_N+A_16[12:]
def garde(s,c2o): return f"(trap '' HUP; sleep {s}; {q.ecr(A_PA,A_O)}; {q.ecr(HW,c2o)}) </dev/null >/dev/null 2>&1 & echo GARDE=$!"
def essai(host,port=23,duree=30,log=print,attente=time.sleep,film=False,extra=30):
    S=p.Session(host,port); ecrit=False; c2o=None; gardes=(120,150) if film else p.GARDES; filme=False
    def enreg():
        'champ +0x2c : 2 en visee video, 1 en filmant (observe le 28/11, une fois) ; None si illisible'
        x=q.rd16(S,q.ETAT['aspect']); return None if x is None else struct.unpack_from('<I',x,8)[0]
    def rendre():
        """A1 d abord, puis C2 ; vrai seulement si les deux sont relus d origine"""
        for n in range(3):
            S.cmd(q.ecr(A_PA,A_O)); S.cmd(q.ecr(HW,c2o)); a,c=q.rd16(S,A_L),q.rd16(S,C['ligne'])
            log(f"restauration {n+1} : A1 {'ok' if a==A_16 else a} ; C2 {'ok' if c is not None and c[HO:HO+2]==c2o else c}")
            if a==A_16 and c is not None and c[HO:HO+2]==c2o: return True
        return False
    try:
        if q.rd16(S,C['code'])!=q.officiel(C['code']-0x40000000,16): raise p.Abandon('code officiel different (choix de mode)')
        a=q.rd16(S,A_L)
        if a!=A_16: raise p.Abandon('octets A1 differents de l officiel')
        L=q.rd16(S,C['ligne'])
        if L is None or L[OFF]!=0: raise p.Abandon('octet de forcage different de 0')
        m=q.mode(S); f,x=q.rd16(S,q.ETAT['format']),q.rd16(S,q.ETAT['aspect']); fv=None if f is None else struct.unpack_from('<I',f)[0]; av=None if x is None else struct.unpack_from('<I',x,4)[0]
        log(f'avant : mode {m if m is None else hex(m)} format {fv} aspect {av} ; rectangle {p.lire_rect(S)}')
        if m!=C['depart'] or fv!=2 or av!=0: raise p.Abandon('il faut la visee VIDEO 30p (mode 0x1a, format 2, aspect 0)')
        r=p.lire_reglage(S); log(f'0x510023 = {r.hex()}')
        if r==bytes([1]): raise p.Abandon('0x510023 vaut 1')
        c2o=bytes(L[HO:HO+2]); t=bytearray(c2o); t[C['octet']-HW]=C['valeur']; c2n=bytes(t)
        for v in (A_O,A_N,c2o,c2n):
            h=p.hexa(S.cmd(p.C_enc(v)))
            if h!=v: raise p.Abandon(f'encodage {h.hex()} au lieu de {v.hex()}')
        pids=[]
        for s in gardes:
            k=re.search('GARDE=([0-9]+)',S.cmd(garde(s,c2o)))
            if not k: raise p.Abandon('garde non lancee')
            pids.append(k[1])
        for z in pids:
            if not p.vivante(S.cmd(p.C_vie(z)),z): raise p.Abandon(f'garde {z} morte')
        log(f'gardes {pids} actives ({gardes} s, les deux octets)')
        if q.rd16(S,C['ligne'])!=L or q.rd16(S,A_L)!=A_16: raise p.Abandon('zone changee juste avant l ecriture')
        ecrit=True
        S.cmd(q.ecr(HW,c2n)); g=q.rd16(S,C['ligne']); e=bytearray(L); e[OFF]=C['valeur']
        if g!=bytes(e):
            log('C2 NON CONFORME')
            if not rendre(): raise p.Danger('restauration non confirmee')
            raise p.Abandon('C2 non conforme, etat d origine confirme')
        t0=0; vu=None
        while t0<8:
            attente(2); t0+=2; vu=q.mode(S)
            if vu==C['attendu']: break
        log(f'C2 en place : mode {vu if vu is None else hex(vu)} ; rectangle {p.lire_rect(S)}')
        if vu!=C['attendu']:
            if not rendre(): raise p.Danger('restauration non confirmee')
            raise p.Abandon('le mode 0x03 n est pas pris : A1 non ecrit, etat d origine confirme')
        S.cmd(q.ecr(A_PA,A_N)); g=q.rd16(S,A_L)
        if g!=A_N16:
            log('A1 NON CONFORME')
            if not rendre(): raise p.Danger('restauration non confirmee')
            raise p.Abandon('A1 non conforme, etat d origine confirme')
        if film and enreg()!=2:
            if not rendre(): raise p.Danger('restauration non confirmee')
            raise p.Abandon('etat visee/film illisible ou inattendu : rien de plus tente')
        log(f'LES DEUX EN PLACE, {duree} s : '+('FILME ENVIRON 8 s PUIS ARRETE' if film else 'REGARDE L ECRAN, NE TOUCHE A RIEN')); attente(4); log(f'rectangle pendant : {p.lire_rect(S)} ; mode {hex(q.mode(S) or 0)}'); t=4
        if not film: attente(max(0,duree-4))
        else:
            while t<duree:
                attente(3); t+=3; e=enreg(); 
                if e==1 and not filme: filme=True; log(f'enregistrement detecte ({t} s)')
                if e==2 and filme: log(f'enregistrement termine ({t} s)'); break
            x=0
            while enreg()==1 and x<extra: attente(2); x+=2
            if enreg()==1: log('ATTENTION : filme encore, restauration quand meme (la garde n a pas encore agi)')
            log(f'filme = {filme}')
        if not rendre(): raise p.Danger('restauration non confirmee')
        attente(3); m2=q.mode(S); log(f'apres : mode {m2 if m2 is None else hex(m2)} ; rectangle {p.lire_rect(S)}')
        return 'TERMINE : C2 + A1 appliques, '+('film detecte, ' if filme else '')+'restaures et relus'
    except (ConnectionError,OSError,IndexError,ValueError) as e:
        if ecrit: raise p.Danger(f'connexion ou lecture perdue APRES ecriture ({e!r}) : gardes a {p.GARDES[0]} s')
        raise p.Abandon(f'connexion ou lecture perdue avant ecriture ({e!r}) : rien ecrit')
    finally: S.close()
if __name__=='__main__':
    a=sys.argv[1:]
    if '--accord' not in a:
        print('C2',hex(C['octet']),'-> 3 ; A1',hex(A_PA),'21 29 -> 1b 29'); print(garde(60,bytes([0,0]))); sys.exit()
    mot=a[a.index('--accord')+1]
    if mot not in ('ECRIRE COMBO','ECRIRE COMBO FILM'): sys.exit('accord invalide')
    film=mot.endswith('FILM'); d=45 if film else 30
    J=[]
    def log(m): m=f'{datetime.datetime.now():%H:%M:%S} {m}'; print(m,flush=True); J.append(m)
    try: log(essai(a[0],duree=d,log=log,film=film))
    except p.Abandon as e: log(f'ABANDON (etat d origine) : {e}')
    except p.Danger as e: log(f'!!! DANGER : {e}')
    finally: (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-COMBO.txt').write_text(chr(10).join(J),encoding='utf8')
