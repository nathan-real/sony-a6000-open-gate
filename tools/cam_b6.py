"""Lectures de preparation de l'essai B. LECTURE SEULE, adresses FIXES. Usage : cam_b6.py IP complet|court
complet : 17 lignes de 16 o (donnees a modifier, comparees au firmware) + zone RAM candidate 1216 o ; court : drapeau canal 0x13 + zone RAM."""
import sys,os,struct,datetime; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p
from patch_c import rd16
from fw import b
FLAG=0x83fa7d40
ORIG=[0x836ccd80,0x836d0240,0x83bb91c0,0x83bb91f0,0x83bb9200,0x83bb9210,0x83bb9220,0x83fe9330,0x83fe9340,0x83fe9380,0x83fe9390,0x83fe9bb0,0x83fe9bd0,0x83fe9be0,0x83fe9bf0]
VIF=[0x83e7fe70,0x83f61750]                       # donnees vivantes : pas de comparaison au fichier
ZONE,ZN=0x83fb8500,76                             # 1216 o, zeros attendus
def zone(S):
    assert ZONE%16==0 and ZN<=80
    try: g=p.hexa(S.cmd(f'dd if={p.MEM} bs=16 skip={ZONE//16} count={ZN} 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0',t=25))
    except ValueError: return None
    return g if len(g)==16*ZN else None
def lire(host,quoi,port=23,log=print):
    S=p.Session(host,port); out={}
    try:
        out['flag']=rd16(S,FLAG)
        log(f'drapeaux 43fa7d40 {out["flag"].hex(" ") if out["flag"] else "ECHEC"} | canal 0x13 (7d50) = {"?" if not out["flag"] else rd_flag(S)}')
        z=zone(S); out['zone']=z; log('zone : '+('ECHEC' if z is None else 'tout a zero' if not any(z) else f'{sum(1 for x in z if x)} octets non nuls, premier a +{next(i for i,x in enumerate(z) if x):#x}'))
        if quoi=='complet':
            for a in ORIG:
                g=rd16(S,a); out[a]=g; log(f'{a:#x} '+('ECHEC' if g is None else ('IDENTIQUE' if g==b(a-0x40000000,16) else 'DIFFERENT '+g.hex(' '))))
            for a in VIF:
                g=rd16(S,a); out[a]=g; log(f'{a:#x} (vivant) '+(g.hex(' ') if g else 'ECHEC'))
    finally: S.close()
    return out
def rd_flag(S):
    g=rd16(S,0x83fa7d50); return g[0] if g else '?'
if __name__=='__main__':
    h,q=sys.argv[1:3]
    if q not in('complet','court'): sys.exit('complet ou court')
    J=[]
    def log(m): m=f'{datetime.datetime.now():%H:%M:%S} {m}'; print(m,flush=True); J.append(m)
    try: lire(h,q,log=log)
    finally: (p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-b6-{q}.txt').write_text(chr(10).join(J),encoding='utf8')
