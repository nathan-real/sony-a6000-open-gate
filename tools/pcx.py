"""Index des references PC-relatives Thumb2 (ldr rX,[pc,#i] ... add rX,pc) et GOT-relatives simples."""
import sys,pickle,os,collections; sys.path.insert(0,'tools')
from fw import *
C='tools/.pcx.pkl'
if os.path.exists(C): X=pickle.load(open(C,'rb'))
else:
    X=collections.defaultdict(list); lit={}
    END=len(D)-4; i=0
    for i in range(0,END,2):
        h=struct.unpack_from('<H',D,i)[0]; a=B+i
        if h>>11==9:
            t=((a+4)&~3)+(h&0xff)*4
            if t-B+4<=len(D): lit[(h>>8)&7]=(a,u32(t))
        elif h==0xf8df:
            w=struct.unpack_from('<H',D,i+2)[0]; t=((a+4)&~3)+(w&0xfff)
            if t-B+4<=len(D): lit[w>>12]=(a,u32(t))
        elif h&0xff78==0x4478:
            r=(h&7)|((h>>4)&8)
            if r in lit and a-lit[r][0]<120: X[(lit[r][1]+a+4)&0xffffffff].append(a)
    X=dict(X); pickle.dump(X,open(C,'wb'))
if __name__=='__main__':
    for s in sys.argv[1:]:
        lo,_,hi=s.partition('-'); lo=int(lo,16); hi=int(hi,16) if hi else lo
        for k in sorted(k for k in X if lo<=k<=hi): print(hex(k),[hex(v) for v in X[k]])
