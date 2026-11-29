"""Validation LECTURE SEULE des deux temoins de vie (compteurs) : 4 lectures de 2 x 16 o. Aucune ecriture."""
import sys,os,time,struct,datetime; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p
from patch_c import rd16
C=[('expo',0x83f3e3d0,4),('CamOutV',0x83e9d760,8)]
if __name__=='__main__':
    nom=sys.argv[2]; S=p.Session(sys.argv[1]); v={c[0]:[] for c in C}
    try:
        for i in range(4):
            for n,a,o in C:
                x=rd16(S,a); v[n].append(struct.unpack_from('<I',x,o)[0])
            time.sleep(1)
    finally: S.close()
    for n,w in v.items(): print(nom,n,w,'ecarts',[b-a for a,b in zip(w,w[1:])])
