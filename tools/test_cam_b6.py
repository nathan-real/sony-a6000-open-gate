import sys,threading,socket,re; sys.path.insert(0,'tools'); import cam_b6 as r; from fw import b; r.p.Session.pause=0.02; NL=chr(13)+chr(10)
def hd(x): return ''.join(f'{i:08x}: '+' '.join(f'{v:02x}' for v in x[i:i+16])+f' s {sum(x[i:i+16]):x}'+NL for i in range(0,len(x),16))
srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(1); seen=[]
def ex(c):
    seen.append(c)
    m=re.match(r'dd if=/dev/mem bs=16 skip=([0-9]+) count=([0-9]+) 2>/dev/null [|] chroot /android /system/bin/hd /proc/self/fd/0',c)
    assert m,c
    a,n=int(m[1])*16,int(m[2])
    if a==r.ZONE: return hd(bytes(16*n))
    return hd(b(a-0x40000000,16*n) if a not in (r.FLAG,0x83fa7d50) else bytes(16))
def f():
    while True:
        c,_=srv.accept(); c.sendall(b'# '); buf=b''
        while d:=c.recv(9999):
            buf+=d; stop=False
            while bytes([10]) in buf:
                l,buf=buf.split(bytes([10]),1); l=l.decode()
                if l.strip()=='exit': c.close(); stop=True; break
                m=re.match("echo __DE''B([0-9]+)__; (.*?);? echo __FI''N[0-9]+__$",l); c.sendall((l+NL+f'__DEB{m[1]}__'+NL+ex(m[2])+f'__FIN{m[1]}__'+NL+'# ').encode())
            if stop: break
threading.Thread(target=f,daemon=True).start(); P=srv.getsockname()[1]
L=[]; o=r.lire('127.0.0.1','complet',port=P,log=L.append); print(chr(10).join(L)); assert sum('IDENTIQUE' in x for x in L)==len(r.ORIG) and o['zone']==bytes(1216)
n=len(seen); L=[]; r.lire('127.0.0.1','court',port=P,log=L.append); assert len(seen)-n==3
assert all('of=' not in c and 'echo' not in c for c in seen); print('OK',n,'commandes en complet, 3 en court, aucune ecriture')
