"""Repetition a blanc A1 : AUCUNE ecriture memoire."""
import sys,re,time,datetime,pathlib; sys.path.insert(0,'tools'); import patch_a1 as p
L=[]
def log(m): print(m,flush=True); L.append(m)
h=sys.argv[1]
try:
    S=p.Session(h); g=p.lire(S); log(f"RAM {g.hex(' ')} -> {'CONFORME' if g==p.ORIG16 else 'DIFFERENT'}")
    if g!=p.ORIG16: raise SystemExit
    log(f'0x510023 = {p.lire_reglage(S).hex()}')
    for x in (p.ORIG,p.NEUF):
        r=S.cmd(p.C_enc(x)); log(f'encodage {x.hex()} -> {p.hexa(r).hex()} {"OK" if p.hexa(r)==x else "DIFFERENT : "+repr(r)}')
    r=S.cmd("(trap '' HUP; sleep 25) </dev/null >/dev/null 2>&1 & echo GARDE=$!"); m=re.search(r'GARDE=(\d+)',r); log('fausse garde : '+(m[1] if m else 'NON LANCEE '+repr(r)))
    if not m: raise SystemExit
    t0=time.time(); log('vivante avant coupure : '+str('VIVANT' in S.cmd(p.C_vie(m[1])))); S.close(); time.sleep(4)
    S=p.Session(h); log(f"apres deconnexion ({time.time()-t0:.0f} s) : {'VIVANTE' if 'VIVANT' in S.cmd(p.C_vie(m[1])) else 'MORTE'}")
    time.sleep(max(0,28-(time.time()-t0))); log(f"apres la fin prevue ({time.time()-t0:.0f} s) : {'encore vivante (anormal)' if 'VIVANT' in S.cmd(p.C_vie(m[1])) else 'terminee (normal)'}")
    g=p.lire(S); log(f"RAM {g.hex(' ')} -> {'CONFORME' if g==p.ORIG16 else 'DIFFERENT'}"); S.close()
except (p.Abandon,ConnectionError,OSError) as e: log('ARRET : '+repr(e))
finally: (pathlib.Path('dumps')/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-repetition-A1.txt').write_text('\n'.join(L),encoding='utf8')
