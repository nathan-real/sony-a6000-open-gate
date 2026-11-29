import sys,threading,socket,re,time,struct; sys.path.insert(0,'tools'); import rec_watch as r; r.p.Session.pause=0.02; NL=chr(13)+chr(10)
def hd(x): return ''.join(f'{i:08x}: '+' '.join(f'{v:02x}' for v in x[i:i+16])+f' s {sum(x[i:i+16]):x}'+NL for i in range(0,len(x),16))
srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(1); n=[0]
def ex(c):
    if 'diskstats' in c:
        n[0]+=1; w=1000+(12000*max(0,n[0]-3) if n[0]<7 else 36000+1000); return f'  250  10 mmca10 5 0 40 10 20 0 {w} 5 0 5 15'+NL+'  250  11 mmca10p1 1 0 1 1 1 0 1 1 0 1 1'+NL
    if 'if=/dev/mem' in c:
        a=int(re.search('skip=([0-9]+)',c)[1])*16; z=bytearray(16); struct.pack_into('<I',z,0,(7<<15)|5) if a==0x83e9bd50 else struct.pack_into('<I',z,8,2); return hd(bytes(z))
    raise SystemExit(c)
def f():
    c,_=srv.accept(); c.sendall(b'# '); buf=b''
    while d:=c.recv(9999):
        buf+=d
        while bytes([10]) in buf:
            l,buf=buf.split(bytes([10]),1); l=l.decode()
            if l.strip()=='exit': c.close(); return
            m=re.match("echo __DE''B([0-9]+)__; (.*?);? echo __FI''N[0-9]+__$",l); c.sendall((l+NL+f'__DEB{m[1]}__'+NL+ex(m[2])+f'__FIN{m[1]}__'+NL+'# ').encode())
threading.Thread(target=f,daemon=True).start(); T=[0]
R=r.suivre('127.0.0.1',srv.getsockname()[1],duree=20,log=print,attente=lambda d:T.__setitem__(0,T[0]+d),maintenant=lambda:T[0])
assert all(x[1]==7 for x in R) and any((x[3] or 0)>0 for x in R) and R[0][3] is None; print('OK',len(R),'tours')
