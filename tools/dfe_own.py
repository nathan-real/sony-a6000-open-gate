import sys,struct,collections; sys.path.insert(0,'tools')
from fw import *
import dfe_regs as dr
# toutes les tables d objets DFE : pointeurs vers 43bb9000-43bc2000 dans 43fe9000-43fea000
P=sorted((u32(a),a) for a in range(0x43fe9000,0x43feb000,4) if 0x43bb9000<=u32(a)<0x43bc2000)
starts=sorted(set(v for v,_ in P))
own={k:t for k,t in dr.tab.items()}
def owner(x):
    s=[v for v in starts if v<=x]
    return (s[-1],[hex(a) for v,a in P if v==s[-1]]) if s else None
objs={t:k for k,t in own.items()}
def who(ptra):
    # objet contenant ce pointeur
    c=[t for t in own.values() if t<=ptra<t+0x6c]; return [k for k,t in own.items() if t in c]
for x in (0x43bbabba,0x43bbbd8c,0x43bbbdb4,0x43bbbe26,0x43bbbe3e,0x43bbce5c,0x43bbce74,0x43bc027c,0x43bc02ee,0x43bc0306):
    st,ad=owner(x); print(hex(x),u16(x),'liste',hex(st),'+%#x'%(x-st),'pointeurs',ad,'modes',[who(int(a,16)) for a in ad], 'mot',hex(u32((x&~3))),'reg',hex(u32((x&~3)-4)))
print('--- liste 43bba7e4 (video +5c)'); 
for j in range(0,40): print(hex(0x43bba7e4+8*j),hex(u32(0x43bba7e4+8*j)),hex(u32(0x43bba7e8+8*j)),end=' ; ' if j%3<2 else '\n')
print('\nobjet video 43fe97a8 et voisin',[hex(u32(a)) for a in range(0x43fe97a8,0x43fe9814,4)])
