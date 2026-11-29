import sys,pickle,os,collections; sys.path.insert(0,'tools')
from fw import *
C='tools/.bl.pkl'
if os.path.exists(C): X=pickle.load(open(C,'rb'))
else:
    X=collections.defaultdict(list); n=min(len(D)-4,0x43c20000-B)
    H=struct.unpack(f'<{n//2+1}H',D[:(n//2+1)*2])
    for k in range(n//2):
        h1,h2=H[k],H[k+1]
        if h1>>11==0x1e and (h2&0xd000) in (0xd000,0x9000,0xc000):
            s=(h1>>10)&1; j1=(h2>>13)&1; j2=(h2>>11)&1
            off=(s<<24)|((1^j1^s)<<23)|((1^j2^s)<<22)|((h1&0x3ff)<<12)|((h2&0x7ff)<<1)
            if s: off-=1<<25
            X[B+2*k+4+off].append(B+2*k)
    X=dict(X); pickle.dump(X,open(C,'wb'))
if __name__=='__main__':
    from fstart import fstart
    for s in sys.argv[1:]:
        for a in X.get(int(s,16),[]): print(s,'<-',hex(a),'dans',hex(fstart(a) or 0))
