"""Decode DmmConfig.bin (copie locale) : unite -> extents -> enregistrements bruts."""
import struct,sys,pathlib,collections
x=pathlib.Path('dumps/setting/20261128-232510-DmmConfig.bin').read_bytes(); W=struct.unpack(f'<{len(x)//4}I',x[:len(x)//4*4])
def unit(t):
    for i in range(len(W)-3):
        if W[i]==t and W[i+1]==0:
            j=i+2; L=[]
            while W[j]!=0xffffffff and len(L)<40: L.append(W[j]); j+=1
            if L and all(v<0x400 for v in L): return L
# enregistrements d'extents : 20 o {f0,f4,id,size,attr}
def ext(e): return sorted({(W[i-2],W[i-1],W[i+1],W[i+2]) for i in range(2,len(W)-3) if W[i]==e and W[i+2] in (0x10f,0x100,0x10e,0x101,0x103,0x107,0x10d) and 0<W[i+1]<0x10000000 and W[i+1]%0x40==0})
if __name__=='__main__':
    for t in [int(a,0) for a in sys.argv[1:]]:
        L=unit(t); print(hex(t),'extents',None if L is None else [hex(v) for v in L])
        for e in (L or [])[:6]: print('    ',hex(e),[(hex(a),hex(b),s,hex(at)) for a,b,s,at in ext(e)][:5])
