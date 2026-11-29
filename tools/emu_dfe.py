import sys,struct; sys.path.insert(0,'tools')
from fw import *; from check_b import mk,call
CAND=0x1c
def obj(tb=None,ptr=None):
    u=mk()
    if tb is not None: u.mem_write(0x436d0245,bytes([tb]))
    out={}
    for m in range(1,0x46):
        i=u32(0x43bc5ad8+(m-1)*4)
        try: out[m]=call(u,0x436d0234,i)
        except Exception as e: out[m]=repr(e)
    return out
a,c=obj(),obj(CAND)
print('octet',b(0x436d0245,1).hex(),'->',f'{CAND:02x}','modes dont l objet change :',{hex(m):(hex(a[m]),hex(c[m])) for m in a if a[m]!=c[m]})
def tab(fn,idx):
    u=mk(); r=call(u,fn,idx); return r
for fn in (0x436d3fdc,0x436d0594,0x436d04b4):
    print(hex(fn),{hex(i):hex(tab(fn,i)) for i in (0x15,0x17,0x18,0x19,0x1c,0x1d,0x1e)})
r={i:tab(0x436d3fdc,i) for i in (0x15,0x17,0x18,0x19,0x1e)}
W={i:[u32(r[i]+4*k) for k in range(0,0x60//4)] for i in r}
for k in range(0x60//4): print(f'+{4*k:02x}',{hex(i):hex(W[i][k]) for i in r})
def regs(p):
    L=[]
    for k in range(400):
        if not (B<=p+8*k<B+len(D)): return L
        ad,v=u32(p+8*k),u32(p+8*k+4)
        if ad==0: break
        L.append((ad,v))
    return L
H={1124,1140,1168,1123,1139,570,574,800,804,806,0x474}
for o in range(0,0x60,4):
    for i in (0x15,0x18,0x1e):
        p=u32(r[i]+o)
        if B<=p<B+len(D):
            L=regs(p); L=[x for x in L if x[0]>>24 in (0xfc,0xf3,0xf0)]
            hit=[(hex(x),hex(v)) for x,v in L if (v&0xffff) in H or (v>>16) in H]
            if L: print('+%02x'%o,'index',hex(i),hex(p),'registres',len(L),'valeurs liees a une hauteur',hit)
