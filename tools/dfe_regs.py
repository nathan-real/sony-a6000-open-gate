import sys,struct,collections; sys.path.insert(0,'tools')
from fw import *; from check_b import mk,call
IDX={'1a':0x18,'03':0x1e,'01':0x15,'12':0x1b,'0a':0x1a,'0f':0x1c,'0b':0x16,'2f':0x1d}
HT={'1a':1140,'03':806,'01':574,'12':574,'0a':236,'0f':708}
tab={k:call(mk(),0x436d3fdc,i) for k,i in IDX.items()}
def regs(p):
    L={}
    for j in range(600):
        ad,v=u32(p+8*j),u32(p+8*j+4)
        if ad==0 or not 0xf0000000<=ad: break
        L[ad]=v
    return L
alls={k:{} for k in tab}
for k,t in tab.items():
    for o in range(0,0x60,4):
        p=u32(t+o)
        if B<=p<B+len(D):
            for a,v in regs(p).items(): alls[k][a]=v
print({k:len(v) for k,v in alls.items()})
com=set.intersection(*[set(alls[k]) for k in HT])
print('registres communs',len(com)); n=0
for a in sorted(set().union(*[alls[k] for k in HT])):
    x={k:alls[k].get(a) for k in HT}
    val=[x[k] for k in HT if x[k] is not None]
    if len(val)>=3 and len(set(val))>1:
        for sh,name in ((0,'bas'),(16,'haut')):
            f={k:(x[k]>>sh)&0xffff for k in HT if x[k] is not None}
            if len(set(f.values()))>1:
                d={f[k]-HT[k] for k in f}; r={round(f[k]/HT[k],3) for k in f}
                if len(d)<=2 or len(r)==1: print(hex(a),name,f,'ecarts',d,'ratios',r); n+=1
print('correles',n)
print('=== regle par rapport a N')
N={'1a':1168,'03':834,'01':602,'12':590,'0a':264,'0f':756}
# position de chaque registre dans les listes du mode video
t=tab['1a']; pos={}
for o in range(0,0x60,4):
    p=u32(t+o)
    if B<=p<B+len(D):
        for j in range(600):
            ad,v=u32(p+8*j),u32(p+8*j+4)
            if ad==0 or ad<0xf0000000: break
            pos[ad]=(hex(o),hex(p+8*j+4),v)
tot=0
for a in sorted(set().union(*[alls[k] for k in N])):
    for sh,name in ((0,'bas'),(16,'haut')):
        f={k:(alls[k][a]>>sh)&0xffff for k in N if a in alls[k]}
        if len(f)>=2 and len({f[k]-N[k] for k in f})==1 and len(set(f.values()))>1:
            tot+=1; print(hex(a),name,'= N%+d'%(f[next(iter(f))]-N[next(iter(f))]),'modes',list(f),'| video :',pos.get(a),'| B :',1368+f[next(iter(f))]-N[next(iter(f))])
print('total',tot)
# registres video contenant une valeur 1100..1250 (non expliquee par la regle)
print('=== registres video avec une moitie dans 1100..1200 :')
for a,v in sorted(alls['1a'].items()):
    for sh in (0,16):
        x=(v>>sh)&0xffff
        if 1100<=x<=1200: print(hex(a),hex(v),x,'x-N',x-1168,pos[a])
