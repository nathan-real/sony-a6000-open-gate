"""Cherche, dans les registres DFE, les demi-mots et mots de 32 bits affines en S, N ou H sur les modes 1a,03,01,12,0a (0f a part : autre largeur)."""
import sys; sys.path.insert(0,'tools')
from fw import *
import dfe_regs as dr
from fractions import Fraction as F
N=dict(dr.HT); N={'1a':1168,'03':834,'01':602,'12':590,'0a':264}; S={'1a':1140,'03':804,'01':574,'12':574,'0a':236}; H={'1a':1124,'03':800,'01':570,'12':570,'0a':232}
A={k:dr.alls[k] for k in N}
def affine(f,X):
    # f = a*X+b exact avec a rationnel simple
    ks=list(f)
    x0,x1=X[ks[0]],X[ks[1]]
    for i in range(len(ks)):
        for j in range(i):
            if X[ks[i]]!=X[ks[j]]:
                a=F(f[ks[i]]-f[ks[j]],X[ks[i]]-X[ks[j]]); b0=f[ks[i]]-a*X[ks[i]]
                if a!=0 and a.denominator<=32 and abs(a)<=64 and all(f[k]==a*X[k]+b0 for k in ks): return a,b0
                return None
conn={a for _,_,_,a in __import__('b_dfe12').L}
out=0
regs=sorted(set().union(*[set(A[k]) for k in A]))
for a in regs:
    for sh,mask,nom in ((0,0xffff,'bas'),(16,0xffff,'haut'),(0,0xffffffff,'mot')):
        f={k:(A[k][a]>>sh)&mask for k in A if a in A[k]}
        if '1a' not in f or len(f)<4 or len(set(f.values()))<3: continue
        for nx,X in (('N',N),('S',S),('H',H)):
            r=affine(f,X)
            if r: print(hex(a),nom,f,f'= {r[0]}*{nx}+({r[1]})','(deja pris)' if a in conn else 'NOUVEAU'); out+=1; break
print('affines trouves',out)
print('=== registres differents entre video et autres, non affines, presents dans 4+ modes')
for a in regs:
    f={k:A[k][a] for k in A if a in A[k]}
    if '1a' in f and len(f)>=4 and len(set(f.values()))>=3 and a not in conn: print(hex(a),{k:hex(v) for k,v in f.items()})
