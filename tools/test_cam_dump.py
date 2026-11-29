import sys,threading,socket,re,hashlib,os; sys.path.insert(0,'tools'); import cam_ro
blob=os.urandom(300000)+b'\r\n\n\r\xff\xff\r\r\n'+bytes(range(256))*4
srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(1)
tty=lambda b: b.replace(b'\n',b'\r\n').replace(b'\xff',b'\xff\xff')
def fake():
    c,_=srv.accept(); c.sendall(b'\xff\xfb\x01# '); buf=b''
    while d:=c.recv(999):
        buf+=d
        while b'\n' in buf:
            l,buf=buf.split(b'\n',1); n=re.search(rb'DE..B(\d)',l)[1]
            body=blob if b'; cat' in l else hashlib.md5(blob).hexdigest().encode()+b'  f\n'
            c.sendall(l+b'\r\n'+tty(b'__DEB'+n+b'__\n'+body+b'__FIN'+n+b'__\n# '))
threading.Thread(target=fake,daemon=True).start()
raw=cam_ro.dump('127.0.0.1','/setting/x.bin',port=srv.getsockname()[1]); k,data=cam_ro.decode(raw,len(blob)); print(k,data==blob)
for p in ('/etc/x','/setting/../dev/nflasha','/setting/a;rm b'):
    try: cam_ro.dump('127.0.0.1',p,port=1); print('PAS REFUSE',p)
    except AssertionError: print('refuse',p)
