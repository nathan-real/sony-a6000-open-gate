import sys,threading,socket,re,time,glob,struct,io; sys.path.insert(0,'tools'); import patch_a2 as q; p=q.p
from fw import b
assert p.ORIG16==b(0x43fea080,16); print('16 octets attendus = fichier officiel')
p.Session.pause=0.02; p.GARDES=(2.0,2.5)
BK=open(sorted(glob.glob('dumps/setting/*-Backup.bin'))[-1],'rb').read(); NL=chr(13)+chr(10)
def hd(x): return ''.join(f'{i:08x}: '+' '.join(f'{v:02x}' for v in x[i:i+16])+f' s {sum(x[i:i+16]):x}'+NL for i in range(0,len(x),16))
class Cam:
    def __init__(s,**k):
        s.k=k; s.mem=bytearray(k.get('mem',p.ORIG16)); s.w=[]; s.m=k.get('depart',1); s.n=0; s.srv=socket.socket(); s.srv.bind(('127.0.0.1',0)); s.srv.listen(2); s.port=s.srv.getsockname()[1]; s.ng=0
        s.tb=None; threading.Thread(target=s.run,daemon=True).start()
    def wr(s,v,who):
        s.w.append((who,bytes(v))); 
        if s.k.get('ignore'): return
        if s.k.get('rest_echoue') and who=='cmd' and len([x for x in s.w if x[0]=='cmd'])>1: return
        s.mem[8:10]=v
    def oct(s,c): return bytes(int(x,8) for x in re.findall('['+chr(92)*2+']0([0-9]{3})',c))
    def ex(s,c):
        if c.startswith('('):
            s.ng+=1; d=float(re.search('sleep ([0-9.]+)',c)[1]); v=s.oct(c); threading.Timer(d,lambda: s.wr(v,'garde')).start(); return f'GARDE={100+s.ng}'+NL
        if c.startswith('cat /proc/'): return c.split('/')[2]+' (sh) '+('Z' if s.k.get('garde_morte') else 'S')+' 1 1'+NL
        if 'Backup.bin' in c: return hd(BK)
        if 'of=/dev/mem' in c:
            s.wr(s.oct(c),'cmd'); return ''
        if c.startswith('echo -ne'): return hd(s.oct(c)[:1] if s.k.get('nul_perdu') else s.oct(c))
        if 'if=/dev/mem' in c:
            a=int(re.search('skip=([0-9]+)',c)[1])*16; z=bytearray(16)
            if a==p.LIGNE: return hd(bytes(s.mem))
            if a==q.ETAT['ptr']: struct.pack_into('<I',z,0,0x43e9baec if not s.k.get('ptr') else 5)
            elif a==q.ETAT['mode']:
                if [x for x in s.w if x[0]=='cmd']:
                    s.n+=1; seq=s.k.get('seq',[1,0x1a,0x1a,1]); s.m=seq[min(s.n-1,len(seq)-1)]
                struct.pack_into('<I',z,0,s.m)
            elif a in (x[0] for x in q.CAM6.values()):
                for nom,(ad,o,att) in q.CAM6.items():
                    if ad==a: struct.pack_into('<I',z,o,att if not (s.k.get('cam') and nom=='hauteur') else 570)
            elif a in p.RECT:
                if a==p.RECT[0]: struct.pack_into('<4H',z,0,800,0,0,1728)
                else: struct.pack_into('<2H',z,8,1727,675)
            else: raise SystemExit('adresse inattendue '+hex(a))
            return hd(bytes(z))
        raise SystemExit('commande inattendue '+c)
    def run(s):
        c,_=s.srv.accept(); c.sendall(b'# '); buf=b''
        while d:=c.recv(9999):
            buf+=d
            while bytes([10]) in buf:
                l,buf=buf.split(bytes([10]),1); l=l.decode()
                if l.strip()=='exit': c.close(); return
                m=re.match("echo __DE''B([0-9]+)__; (.*?);? echo __FI''N[0-9]+__$",l); r=s.ex(m[2])
                if s.k.get('coupe') and s.w: c.close(); return
                c.sendall((l+NL+f'__DEB{m[1]}__'+NL+r+f'__FIN{m[1]}__'+NL+'# ').encode())
CAS=[('normal',{},'TERMINE : retour photo vu',1,True),('octets inattendus',{'mem':bytes(16)},'Abandon',0,None),('deja en video',{'depart':0x1a},'Abandon',0,True),('mode photo inattendu 3',{'depart':3},'Abandon',0,True),
 ('pointeur change',{'ptr':1},'Abandon',0,True),('Camcore different',{'cam':1},'Abandon',0,True),('octet nul perdu par echo',{'nul_perdu':1},'Abandon',0,True),('garde morte',{'garde_morte':1},'Abandon',0,True),
 ('jamais en video',{'seq':[1]},'TERMINE : video jamais vue',1,True),('reste en video',{'seq':[0x1a]},'TERMINE : toujours en video',1,True),('ecriture ignoree',{'ignore':1},'Abandon',1,True),
 ('restauration echoue',{'rest_echoue':1},'Danger',1,True),('reseau coupe apres ecriture',{'coupe':1},'Danger',1,True)]
bad=0
for nom,k,att,ne,fin_ok in CAS:
    cam=Cam(**k); L=[]
    try: r=q.essai('127.0.0.1',cam.port,log=L.append,attente=lambda d:None,t_video=30,t_total=45)
    except (p.Abandon,p.Danger) as e: r=type(e).__name__+' : '+str(e)
    time.sleep(2.9); n=sum(x==('cmd',p.NEUF) for x in cam.w); ok=r.startswith(att) and n==ne and (fin_ok is None or bytes(cam.mem)==p.ORIG16)
    if nom=='normal': [print('      ',x) for x in L]
    bad+=not ok; print('OK   ' if ok else 'ECHEC',f'{nom:28s}',r[:95])
print('ECHECS :',bad)
