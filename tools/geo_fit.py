"""Trouve la regle de chaque champ (u16) du bloc de geometrie en fonction de S = hauteur+marges, sur les 6 modes lus hors photo ; calcule le bloc 1324."""
import sys; sys.path.insert(0,'tools')
from fw import *
BL={'1a':0x43bb8854,'01':0x43bb83c4,'12':0x43bb8ce4,'03':0x43bb7184,'0a':0x43bb7614,'0f':0x43bb7aa4}
S={k:u16(v+0xa) for k,v in BL.items()}; H={k:u16(v+0x12) for k,v in BL.items()}; N={k:u16(v+2) for k,v in BL.items()}
print('S',S,'H',H,'N',N)
NS,NH,NN=1340,1324,1368
res={}; inc=[]
for o in range(0,0x490,2):
    f={k:u16(v+o) for k,v in BL.items()}; v=f['1a']
    cand=[]
    if len(set(f.values()))==1: cand=[('const',v)]
    else:
        for nom,X,nx in (('S',S,NS),('H',H,NH),('N',N,NN)):
            d={f[k]-X[k] for k in BL}
            if len(d)==1: cand.append((f'{nom}{d.pop():+d}',v-X['1a']+nx)); break
        if not cand:
            # relations entieres f = floor/round/ceil(X*p/q)+c  pour quelques p/q
            for nom,X,nx in (('S',S,NS),('H',H,NH)):
                for q in (2,4,8,16):
                    for rn,fn in (('floor',lambda a:a//q),('ceil',lambda a:-(-a//q)),('round',lambda a:(a+q//2)//q)):
                        d={f[k]-fn(X[k]) for k in BL}
                        if len(d)==1: cand.append((f'{rn}({nom}/{q}){d.pop():+d}',v-fn(X['1a'])+fn(nx))); break
                    if cand: break
                if cand: break
    if cand: res[o]=(v,)+cand[0]
    else:
        # depend de la largeur seulement ? (memes valeurs entre 01,03,12 = meme largeur, hauteurs differentes)
        if f['01']==f['03']==f['12']: res[o]=(v,'largeur (01=03=12)',v)
        else: inc.append((o,f))
ch={o:x for o,x in res.items() if x[0]!=x[2]}
print(len(res),'champs expliques,',len(ch),'changent,',len(inc),'inexpliques')
for o,x in ch.items(): print(f'+{o:03x} {x[0]:6d} -> {x[2]:6d}  {x[1]}')
print('--- inexpliques'); 
for o,f in inc: print(f'+{o:03x}',f)
