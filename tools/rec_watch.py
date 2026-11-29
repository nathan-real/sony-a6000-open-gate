"""Etalonnage LECTURE SEULE d'un indicateur d'enregistrement : aucune ecriture. rec_watch.py IP [--duree 45]
A chaque tour (environ 2,5 s) : 1 ligne memoire 0x83e9bd50 (etat de sequence), 1 ligne 0x83e9bb10, et /proc/diskstats."""
import sys,time,struct,re,datetime,os,pathlib; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p
from patch_c import rd16
def disque(S):
    t=S.cmd('cat /proc/diskstats'); m=re.search(r'mmca10 +([0-9 ]+)',t)
    if not m: return None
    f=[int(x) for x in m[1].split()]
    return f[6] if len(f)>=8 else None          # secteurs ecrits (champ 7 apres le nom)
def suivre(host,port=23,duree=45,pas=2.5,log=print,attente=time.sleep,maintenant=time.time):
    S=p.Session(host,port); t0=maintenant(); R=[]; prec=None
    try:
        while maintenant()-t0<duree:
            e,x,d=rd16(S,0x83e9bd50),rd16(S,0x83e9bb10),disque(S); t=maintenant()-t0
            w=struct.unpack('<4I',e) if e else None; seq=None if w is None else (w[0]&0xfffff)>>15
            ecrits=None if d is None or prec is None else d-prec; prec=d
            log(f't={t:5.1f}s seq={seq} etat=' + (' '.join(f'{v:08x}' for v in w) if w else '-') + f' +0x2c={struct.unpack_from("<I",x,8)[0] if x else None} secteurs_ecrits={ecrits}')
            R.append((t,seq,w,ecrits)); attente(pas)
    finally: S.close()
    return R
if __name__=='__main__':
    a=sys.argv; d=int(a[a.index('--duree')+1]) if '--duree' in a else 45
    if not 10<=d<=60: sys.exit('duree 10 a 60')
    J=[]
    def log(m): m=f'{datetime.datetime.now():%H:%M:%S} {m}'; print(m,flush=True); J.append(m)
    try: suivre(a[1],duree=d,log=log)
    finally: (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-rec-watch.txt').write_text(chr(10).join(J),encoding='utf8')
