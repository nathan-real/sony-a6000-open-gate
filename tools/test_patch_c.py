import sys,threading,socket,re,time,glob,struct; sys.path.insert(0,'tools'); import patch_c as q; p=q.p
p.Session.pause=0.02; p.GARDES=(1.5,2.0); NL=chr(13)+chr(10)
BK=open(sorted(glob.glob('dumps/setting/*-Backup.bin'))[-1],'rb').read()
def hd(x): return ''.join(f'{i:08x}: '+' '.join(f'{v:02x}' for v in x[i:i+16])+f' s {sum(x[i:i+16]):x}'+NL for i in range(0,len(x),16))
class Cam:
    def __init__(s,nom,**k):
        s.k=k; s.v=q.VAR[nom]; s.z=bytearray(16); s.z[4:6]=bytes([7,k.get('init',0)]) if nom=='C1' else s.z[4:6]
        if nom=='C2': s.z[2:4]=bytes([7,k.get('init',0)])
        s.o=s.v['octet']-s.v['ligne']; s.w=[]; s.srv=socket.socket(); s.srv.bind(('127.0.0.1',0)); s.srv.listen(2); s.port=s.srv.getsockname()[1]; s.ng=0; threading.Thread(target=s.run,daemon=True).start()
    def oct(s,c): return bytes(int(x,8) for x in re.findall('['+chr(92)*2+']0([0-9]{3})',c))
    def wr(s,v,who):
        s.w.append((who,v)); n=sum(x[0]=='cmd' for x in s.w); h=(s.v['octet']&~1)-s.v['ligne']
        if s.k.get('ignore'): return
        if s.k.get('rest_echoue') and who=='cmd' and n>1: return
        if s.k.get('voisin_abime') and who=='cmd' and n==1: v=bytes([9,v[1]])
        s.z[h:h+2]=v
    def ex(s,c):
        if c.startswith('('):
            s.ng+=1; d=float(re.search('sleep ([0-9.]+)',c)[1]); v=s.oct(c); threading.Timer(d,lambda: s.wr(v,'garde')).start(); return f'GARDE={100+s.ng}'+NL
        if c.startswith('cat /proc/'): return c.split('/')[2]+' (sh) '+('Z' if s.k.get('garde_morte') else 'S')+' 1'+NL
        if 'Backup.bin' in c: return hd(BK)
        if 'of=/dev/mem' in c: s.wr(s.oct(c),'cmd'); return ''
        if c.startswith('echo -ne'): return hd(s.oct(c))
        if 'if=/dev/mem' in c:
            a=int(re.search('skip=([0-9]+)',c)[1])*16; z=bytearray(16)
            if a==s.v['code']: x=q.officiel(a-0x40000000,16); return hd(bytes(16) if s.k.get('code') else x)
            if a==s.v['ligne']: return hd(bytes(s.z))
            if a==q.ETAT['ptr']: struct.pack_into('<I',z,0,0x43e9baec)
            elif a==q.ETAT['mode']: struct.pack_into('<I',z,0,s.k.get('mode0',0x1a if s.v is q.VAR['C2'] else 1) if s.z[s.o]==0 else (s.v['depart'] if s.k.get('sans_effet') else 3))
            elif a==q.ETAT['format']: struct.pack_into('<I',z,0,s.k.get('fmt',2))
            elif a==q.ETAT['aspect']: struct.pack_into('<I',z,4,s.k.get('asp',0))
            elif a==p.RECT[0]: struct.pack_into('<4H',z,0,800 if s.z[s.o] else 570,0,0,1728)
            elif a==p.RECT[1]: struct.pack_into('<2H',z,8,1727 if s.z[s.o] else 1723,800 if s.z[s.o] else 570)
            else: raise SystemExit('adresse '+hex(a))
            return hd(bytes(z))
        raise SystemExit('commande '+c)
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
CAS=[('C1','normal',{},'TERMINE : mode pendant = 0x3',1),('C1','sans effet',{'sans_effet':1},'TERMINE : mode pendant = 0x1',1),('C1','octet deja a 1',{'init':1},'Abandon',0),('C1','code different',{'code':1},'Abandon',0),('C1','en video (0x1a)',{'mode0':0x1a},'Abandon',0),
 ('C1','garde morte',{'garde_morte':1},'Abandon',0),('C1','ecriture ignoree',{'ignore':1},'Abandon',1),('C1','voisin abime',{'voisin_abime':1},'Abandon',1),('C1','restauration echoue',{'rest_echoue':1},'Danger',1),('C1','reseau coupe apres',{'coupe':1},'Danger',1),('C2','normal',{},'TERMINE : mode pendant = 0x3',1),('C2','24p (format 3)',{'fmt':3,'mode0':0x1a},'Abandon',0),('C2','aspect 2',{'asp':2},'Abandon',0),('C2','en photo',{'mode0':1},'Abandon',0),('C2','sans effet',{'sans_effet':1},'TERMINE : mode pendant = 0x1a',1),('C2','ecriture ignoree',{'ignore':1},'Abandon',1),('C2','restauration echoue',{'rest_echoue':1},'Danger',1),('C2','reseau coupe apres',{'coupe':1},'Danger',1)]
bad=0
for var,nom,k,att,ne in CAS:
    cam=Cam(var,**k); J=[]; z0=bytes(cam.z)
    try: r=q.essai(var,'127.0.0.1',cam.port,duree=12,log=J.append,attente=lambda d:None)
    except (p.Abandon,p.Danger) as e: r=type(e).__name__+' : '+str(e)
    time.sleep(2.3); n=len([x for x in cam.w if x[0]=='cmd' and x[1][1]!=0]) if not k.get('ignore') else 1
    ok=r.startswith(att) and n==ne and bytes(cam.z)==z0 and (nom!='voisin abime' or cam.w[1][1]==bytes([7,0]))
    if nom in ('normal',) and var=='C1': [print('      ',x) for x in J]
    bad+=not ok; print('OK   ' if ok else 'ECHEC',var,f'{nom:22s}',r[:90],'| zone finale',bytes(cam.z).hex()[:16])
print('ECHECS :',bad)
