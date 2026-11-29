"""Construit (PC) les donnees de l'essai B : mode 0x19, fenetre 1996x1324. N'ecrit RIEN sur l'appareil. Sortie : docs/essaiB/*.txt (pas de firmware Sony)."""
import sys,struct; sys.path.insert(0,'tools')
from fw import *
import os,math
from gen95b4 import gen
DS=int(os.environ.get('B_DS','200'))          # lignes ajoutees : 200 = essai complet, 8 = B-mini
assert DS%8==0 and 0<=DS<=200
V=0x43bb8854; NS,NH,NN=1140+DS,1124+DS,1168+DS; M4=NH//4; ASP=1.5 if DS==200 else 16/9
BL={'1a':V,'01':0x43bb83c4,'12':0x43bb8ce4,'03':0x43bb7184,'0a':0x43bb7614,'0f':0x43bb7aa4}
f=lambda o:{k:u16(v+o) for k,v in BL.items()}; S,H,N,M,m,D2=f(0xa),f(0x12),f(2),f(0xd6),f(0x22),f(0x1f4)
new={}; flou=[]
for o in range(0,0x490,2):
    x=f(o); v=x['1a']
    if len(set(x.values()))==1: continue
    for X,nx in ((S,NS),(H,NH),(N,NN)):
        d={x[k]-X[k] for k in BL}
        if len(d)==1: new[o]=nx+d.pop(); break
    else:
        d={x[k]-M[k] for k in BL}
        if len(d)==1: new[o]=M4+d.pop()
        elif o==0x2d6: new[o]=196608//(NS-1)
        elif o in (0x254,0x258): new[o]=NS//4
        elif o==0x1f0: new[o]=NS//2-1
        elif o==0x1e8: new[o]=NS//2+19
        elif o in (0x3a8,0x3b0,0x3b8,0x42a): new[o]=8+NH-1
        elif o==0x310: new[o]=NS+4
        elif o==0x46e: new[o]=NH
        elif x['01']!=x['12'] or len({x[k] for k in ('01','12','03')})>1: flou.append((o,x))
for o in (0xd6,0xde,0x46a): new[o]=M4
# valeurs du generateur Sony (verif_gen.py, NOTES par. 31), couverture 3:2
V264=int(12.447099825740603*16777216*2/math.sqrt((NS*ASP*2/3)**2+2000**2)); new[0x264],new[0x266]=V264&0xffff,V264>>16; new[0x26c]=int(4096*1996/NH/ASP); g95=gen(NS,2000); new[0x2d6],new[0x2d4]=g95[0],g95[1]
blk=bytearray(b(V,0x490))
for o,v in new.items(): struct.pack_into('<H',blk,o,v)
ch={o:(u16(V+o),v) for o,v in new.items() if u16(V+o)!=v}
if __name__=='__main__':
    print(len(ch),'champs changes ; inexpliques/laisses a la valeur video :',[(hex(o),x['1a']) for o,x in flou])
    open('docs/essaiB/champs_geometrie.txt','w').write('\n'.join(f'+{o:03x} {a} -> {c}' for o,(a,c) in sorted(ch.items())))
