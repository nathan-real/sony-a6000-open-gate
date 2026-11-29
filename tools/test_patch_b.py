import sys,threading,socket,re,time,glob,struct; sys.path.insert(0,'tools'); import patch_b as k; p,q=k.p,k.q
from fw import b
p.Session.pause=0.02; NL=chr(13)+chr(10); BK=open(sorted(glob.glob('dumps/setting/*-Backup.bin'))[-1],'rb').read()
def hd(x): return ''.join(f'{i:08x}: '+' '.join(f'{v:02x}' for v in x[i:i+16])+f' s {sum(x[i:i+16]):x}'+NL for i in range(0,len(x),16))
class Cam:
    def __init__(s,**o):
        s.o=o; s.m={}; s.w=[]; s.n=0; s.ng=0; s.polls=0; s.t0=0
        s.base={a:bytes(b(a-0x40000000,16)) for a in range(0x83541000,0x83541010,16)}
        s.srv=socket.socket(); s.srv.bind(('127.0.0.1',0)); s.srv.listen(2); s.port=s.srv.getsockname()[1]; threading.Thread(target=s.run,daemon=True).start()
    def octs(s,c): return bytes(int(x,8) for x in re.findall('['+chr(92)*2+']0([0-9]{3})',c))
    def get(s,a,n):
        if a==0x83fb8500 and False: pass
        v=bytearray(16)
        for i in range(n):
            x=a+i
            if x in s.m: r=s.m[x]
            elif 0x83e9bb00<=x<0x83e9bd00 or 0x83e99210<=x<0x83e99220 or 0x83fa7d50<=x<0x83fa7d60 or 0x83f41c40<=x<0x83f41c50 or 0x83f7bce0<=x<0x83f7bcf0 or 0x83f7bed0<=x<0x83f7bee0: r=0
            elif k.P(k.ZV)<=x<k.P(k.ZV)+0x4c0: r=0
            elif 0x83e7fe74<=x<0x83e7fe78: r=struct.pack('<I',1124)[x-0x83e7fe74]
            else: r=b(x-0x40000000,1)[0]
            yield r
    def rd(s,a,n): return bytes(s.get(a,n))
    def mode(s):
        s.polls+=1; ph=s.o.get('script'); 
        armed=s.m.get(0x836ccd8c,2)!=2
        if s.o.get('jamais_video') : return 1
        if armed: s.armed=True; s.na=getattr(s,'na',0)+1
        if getattr(s,'armed',False):
            # video apres 3 consultations une fois armee, retour photo apres 8 (sauf reste_video)
            if s.na<=2 and armed: return 1
            if s.o.get('reste_video'): return 0x19
            if s.na>=4+s.o.get('retour',3) or not armed: return 1
            return 0x19
        return s.o.get('mode0',1)
    def wr(s,c,who):
        g=re.search(r'bs=([0-9]+) seek=([0-9]+)',c); n,sk=int(g[1]),int(g[2]); v=s.octs(c)[-n:]; a=n*sk
        s.w.append((who,hex(a),v.hex())); f=s.o.get('faute')
        if f and who=='cmd' and a==f[0] and sum(x[1]==hex(a) for x in s.w if x[0]=='cmd')==1: v=f[1]
        if s.o.get('zone_fausse') and who=='cmd' and a==k.P(k.ZV)+32 : v=bytes(16)
        if s.o.get('rest_echoue') and who=='cmd' and getattr(s,'armed',False) and a==0x836d0244 and v==[e for e in k.ETAPES if e[0]=='DFE octet'][0][2]: return
        for i,x in enumerate(v): s.m[a+i]=x
    def ex(s,c):
        assert len(c)<900,'ligne trop longue'
        if c.startswith('type r0'): return hd(b'ok')
        z=re.match(r'r([0-9]+)[(][)] [{] (.*); [}]$',c)
        if z: s.f=getattr(s,'f',{}); s.f[z[1]]=z[2]; return ''
        if c.startswith('('):
            s.ng+=1; d=float(re.search('sleep ([0-9.]+)',c)[1]); txt='; '.join(s.f[x] for x in re.findall('r([0-9]+)(?=[;)])',c)); parts=re.findall("echo -ne '[^']*' [|] dd of=[^ ]+ bs=[0-9]+ seek=[0-9]+",txt)
            assert len(parts)>=len(k.ETAPES); s.parts=parts
            def feu():
                for x in parts: s.wr(x,'garde')
            threading.Timer(s.o.get('gt',9),feu).start(); return f'GARDE={100+s.ng}'+NL
        if c.startswith('cat /proc/'): return c.split('/')[2]+' (sh) '+('Z' if s.o.get('garde_morte') else 'S')+' 1'+NL
        if c=='true': return ''
        if 'Backup.bin' in c: return hd(BK)
        if 'of=/dev/mem' in c:
            for x in re.findall("echo -ne '[^']*' [|] dd of=[^ ]+ bs=[0-9]+ seek=[0-9]+",c): s.wr(x,'cmd')
            return ''
        if c.startswith('echo -ne'): return hd(s.octs(c))
        if 'if=/dev/mem' in c:
            g=re.search('skip=([0-9]+) count=([0-9]+)',c); a,n=int(g[1])*16,int(g[2])*16
            if a==0x83e99210: return hd(struct.pack('<I',0x43e9baec)+bytes(12))
            if a==q.ETAT['mode']: return hd(struct.pack('<I',s.mode())+bytes(12))
            if a==q.ETAT['aspect']: return hd(struct.pack('<4I',0,s.o.get('asp',2),0,0))
            if a in (k.CPTS[0][1],k.CPTS[1][1]):
                s.sc=getattr(s,'sc',0)+1; arm=getattr(s,'armed',False) and s.o.get('fige'); seul=s.o.get('camout_mort') and a==k.CPTS[1][1] and getattr(s,'armed',False); val=0 if (arm or seul or s.o.get('mort')) else s.sc*28
                return hd(struct.pack('<4I',0,val,val,val))
            if a==0x83fa7d50: return hd(bytes([s.o.get('f13',0)])+bytes(15))
            return hd(s.rd(a,n))
        raise SystemExit('commande '+c)
    def run(s):
        c,_=s.srv.accept(); c.sendall(b'# '); buf=b''
        while d:=c.recv(99999):
            buf+=d
            while bytes([10]) in buf:
                l,buf=buf.split(bytes([10]),1); l=l.decode()
                if l.strip()=='exit': c.close(); return
                m=re.match("echo __DE''B([0-9]+)__; (.*?);? echo __FI''N[0-9]+__$",l); r=s.ex(m[2]); cw=len([x for x in s.w if x[0]=='cmd'])
                if s.o.get('coupe') and cw>=s.o['coupe']: c.close(); return
                c.sendall((l+NL+f'__DEB{m[1]}__'+NL+r+f'__FIN{m[1]}__'+NL+'# ').encode())
NZ=len(k.ZONE)//16; E=k.ETAPES
CAS=[('normal',{},'TERMINE'),('photo 16:9',{'asp':0},'Abandon'),('en video',{'mode0':0x19},'Abandon'),('canal 0x13 actif',{'f13':1},'Abandon'),('garde morte',{'garde_morte':1},'Abandon'),
 ('zone mal ecrite',{'zone_fausse':1},'Abandon'),('fenetre fausse',{'faute':(([e for e in E if e[0]=='fenetre 13'] or [e for e in E if e[0]=='DFE octet'])[0][1],bytes([0xee,0xee]))},'Abandon'),('geometrie fausse',{'faute':([e for e in E if e[0]=='geometrie'][0][1],bytes([1,2,3,4]))},'Abandon'),
 ('jamais video',{'jamais_video':1},'Abandon'),('reste en video',{'reste_video':1},'TERMINE'),('restauration echoue',{'rest_echoue':1},'Danger'),('image figee en video',{'fige':1},'Danger : IMAGE FIGEE'),('temoin mort avant',{'mort':1},'Abandon'),('CamOutV seul fige',{'camout_mort':1},'Danger : IMAGE FIGEE'),('coupure dans la zone',{'coupe':20},'Danger'),('coupure dans les etapes',{'coupe':NZ+5},'Danger'),('coupure apres A1',{'coupe':NZ+len(E)},'Danger')]
bad=0; k.GARDES=(150,180)
for nom,o,att in CAS:
    o.setdefault('gt',1.5); cam=Cam(**o); J=[]
    try: r=k.essai('127.0.0.1',cam.port,log=J.append,attente=lambda d:None,att_video=6,vue=1,att_photo=12)
    except (p.Abandon,p.Danger) as e: r=type(e).__name__+' : '+str(e)
    time.sleep(1.9)
    org=all(cam.rd(e[1],len(e[2]))==e[2] for e in E)
    cmdw=[x for x in cam.w if x[0]=='cmd']; ok=r.startswith(att) and org
    if nom in('photo 16:9','en video','canal 0x13 actif','garde morte','temoin mort avant'): ok=ok and not cmdw
    if nom in('normal','zone mal ecrite','fenetre fausse','geometrie fausse','jamais video'): ok=ok and cam.rd(k.P(k.ZV),len(k.ZONE))==bytes(len(k.ZONE))
    if nom=='normal': [print('      ',x[:140]) for x in J]
    bad+=not ok; print('OK   ' if ok else 'ECHEC',f'{nom:26s}',r[:100],'| origine' if org else '| PAS D ORIGINE')
print('ECHECS :',bad)
