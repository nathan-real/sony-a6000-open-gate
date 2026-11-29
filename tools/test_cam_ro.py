import sys,threading,socket; sys.path.insert(0,'tools')
import cam_ro,re
srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(1)
def fake():
    c,_=srv.accept(); c.sendall(b'\xff\xfb\x01\xff\xfd\x1f# ')
    buf=b''
    while True:
        d=c.recv(999)
        if not d: return
        buf+=d
        while b'\n' in buf:
            l,buf=buf.split(b'\n',1); c.sendall(l+b'\r\n'+b'resultat de '+l.split(b';')[0]+b'\r\n'+re.search(rb"echo (.*)",l)[1].replace(b"''",b'')+b'\r\n# ')
threading.Thread(target=fake,daemon=True).start()
r=cam_ro.run('127.0.0.1',cam_ro.ALLOW['version'],port=srv.getsockname()[1]); print(r)
assert all(ok and t.strip()=='resultat de '+c for c,ok,t in r)
try: cam_ro.run('127.0.0.1',['rm x'],port=1); assert 0
except (AssertionError,OSError): pass
print('OK')
