"""Validation LECTURE SEULE du temoin de vie : 4 lectures de 64 o a 0x83f3e3a0, espacees d environ 1 s. Aucune ecriture."""
import sys,os,time,datetime; sys.path.insert(0,os.path.dirname(__file__))
import patch_a1 as p
STAT,N=0x83f3e3a0,64
def lire4(S):
    g=[]
    for i in range(4):
        t=S.cmd(f'dd if={p.MEM} bs=16 skip={STAT//16} count={N//16} 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0')
        g.append(p.hexa(t)); time.sleep(1)
    return g
if __name__=='__main__':
    nom=sys.argv[2]; S=p.Session(sys.argv[1])
    try: g=lire4(S)
    finally: S.close()
    for x in g: print(x.hex(' '))
    d=[i for i in range(N) if len({x[i] for x in g})>1]
    print(nom,': octets qui changent',len(d),'sur',N,[hex(i) for i in d][:20])
    open(p.ROOT/'dumps'/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-vie-{nom}.txt','w').write(chr(10).join(x.hex() for x in g))
