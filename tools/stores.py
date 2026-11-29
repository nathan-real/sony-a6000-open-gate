"""Fonctions contenant des acces (str/strh/strb | ldr) a tous les offsets donnes : stores.py W|R off1 off2 ..."""
import sys; sys.path.insert(0,'tools')
from fw import *; from fstart import fstart
mode=sys.argv[1]; offs=[int(x,16) for x in sys.argv[2:]]
import collections
hit=collections.defaultdict(lambda: collections.defaultdict(list))
n=0x43c20000-B; H=struct.unpack(f'<{n//2+1}H',D[:(n//2+1)*2])
ST=(0xf8c0,0xf8a0,0xf880) if mode=='W' else (0xf8d0,0xf8b0,0xf890)
for k in range(n//2):
    h=H[k]
    if h&0xfff0 in ST:
        o=H[k+1]&0xfff
        if o in offs:
            a=B+2*k; hit[fstart(a,0x3000)][o].append(a)
for f,d in hit.items():
    if f and len(d)>=min(len(offs),len(set(offs))): print(hex(f),{hex(o):[hex(x) for x in v][:3] for o,v in d.items()})
