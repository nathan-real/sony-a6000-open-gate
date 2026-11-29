import sys,threading,socket,re,time,glob,struct; sys.path.insert(0,'tools'); import patch_combo as k; p,q=k.p,k.q
p.Session.pause=0.02; p.GARDES=(1.5,2.0); NL=chr(13)+chr(10); BK=open(sorted(glob.glob('dumps/setting/*-Backup.bin'))[-1],'rb').read()
from fw import b
assert k.A_16==b(0x4354ab00,16) and k.A_PA==0x8354ab0a
def hd(x): return ''.join(f'{i:08x}: '+' '.join(f'{v:02x}' for v in x[i:i+16])+f' s {sum(x[i:i+16]):x}'+NL for i in range(0,len(x),16))
class Cam:
    def __init__(s,**o):
        s.o=o; s.c=bytearray(16); s.c[2]=o.get('voisin',7); s.c[3]=o.get('init',0); s.a=bytearray(o.get('amem',k.A_16)); s.w=[]; s.srv=socket.socket(); s.srv.bind(('127.0.0.1',0)); s.srv.listen(2); s.port=s.srv.getsockname()[1]; s.ng=0; threading.Thread(target=s.run,daemon=True).start()
    def oct(s,c): return bytes(int(x,8) for x in re.findall('['+chr(92)*2+']0([0-9]{3})',c))
    def wr(s,c,who):
        pa=int(re.search('seek=([0-9]+)',c)[1])*2; v=s.oct(c)[-2:]; s.w.append((who,hex(pa),v.hex())); isa=pa==k.A_PA; n=sum(x[0]=='cmd' and x[1]==hex(pa) for x in s.w)
        if s.o.get('c2_ignore') and not isa and who=='cmd': return
        if s.o.get('a1_faux') and isa and who=='cmd' and n==1: s.a[10:12]=bytes([0xee,0x29]); return
        if s.o.get('rest_echoue') and who=='cmd' and ((isa and v==k.A_O and n>1) or (not isa and v[1]==0)): return
        (s.a if isa else s.c)[(10 if isa else 2):(12 if isa else 4)]=v
    def ex(s,c):
        if c.startswith('('):
            s.ng+=1; d=float(re.search('sleep ([0-9.]+)',c)[1]); parts=[x for x in re.findall("echo -ne '[^']*' [|] dd of=[^ ]+ bs=2 seek=[0-9]+",c)]
            def feu():
                for x in parts: s.wr(x,'garde')
            threading.Timer(d,feu).start(); return f'GARDE={100+s.ng}'+NL
        if c.startswith('cat /proc/'): return c.split('/')[2]+' (sh) '+('Z' if s.o.get('garde_morte') else 'S')+' 1'+NL
        if 'Backup.bin' in c: return hd(BK)
        if 'of=/dev/mem' in c: s.wr(c,'cmd'); return ''
        if c.startswith('echo -ne'): return hd(s.oct(c))
        if 'if=/dev/mem' in c:
            a=int(re.search('skip=([0-9]+)',c)[1])*16; z=bytearray(16); force=s.c[3]==3; asp=s.a[10]==0x1b
            if a==k.C['code']: return hd(q.officiel(a-0x40000000,16))
            if a==k.C['ligne']: return hd(bytes(s.c))
            if a==k.A_L: return hd(bytes(s.a))
            if a==q.ETAT['ptr']: struct.pack_into('<I',z,0,0x43e9baec)
            elif a==q.ETAT['mode']: struct.pack_into('<I',z,0,s.o.get('mode0',0x1a) if not force or s.o.get('sans_effet') else 3)
            elif a==q.ETAT['format']: struct.pack_into('<I',z,0,s.o.get('fmt',2))
            elif a==q.ETAT['aspect']:
                struct.pack_into('<I',z,4,0); s.ne=getattr(s,'ne',0)+1; sq=s.o.get('rec',[2]); struct.pack_into('<I',z,8,sq[min(s.ne-1,len(sq)-1)])
            elif a==p.RECT[0]: struct.pack_into('<4H',z,0,800 if force else 1124,0,0 if asp or not force else 62,1728 if force else 1996)
            elif a==p.RECT[1]: struct.pack_into('<2H',z,8,1727 if force else 1996,800 if force and asp else (675 if force else 1122))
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
                if s.o.get('coupe') and len([x for x in s.w if x[0]=='cmd'])>=s.o['coupe']: c.close(); return
                c.sendall((l+NL+f'__DEB{m[1]}__'+NL+r+f'__FIN{m[1]}__'+NL+'# ').encode())
CAS=[('normal',{},'TERMINE'),('mode photo',{'mode0':1},'Abandon'),('24p',{'fmt':3},'Abandon'),('forcage deja actif',{'init':3},'Abandon'),('A1 deja patche',{'amem':k.A_N16},'Abandon'),('garde morte',{'garde_morte':1},'Abandon'),
 ('C2 ignore',{'c2_ignore':1},'Abandon'),('mode 0x03 non pris',{'sans_effet':1},'Abandon'),('A1 mal ecrit',{'a1_faux':1},'Abandon'),('restauration echoue',{'rest_echoue':1},'Danger'),('coupure apres C2',{'coupe':1},'Danger'),('coupure apres A1',{'coupe':2},'Danger')]
bad=0
for nom,o,att in CAS:
    cam=Cam(**o); J=[]; z0=(bytes(cam.c),bytes(cam.a))
    try: r=k.essai('127.0.0.1',cam.port,duree=10,log=J.append,attente=lambda d:None)
    except (p.Abandon,p.Danger) as e: r=type(e).__name__+' : '+str(e)
    time.sleep(2.4); cmdw=[x for x in cam.w if x[0]=='cmd']; ok=r.startswith(att) and (bytes(cam.c),bytes(cam.a))==z0
    if nom in('mode photo','24p','forcage deja actif','A1 deja patche','garde morte'): ok=ok and not cmdw
    if nom=='mode 0x03 non pris': ok=ok and not any(x[1]==hex(k.A_PA) and x[2]=='1b29' for x in cmdw)
    if nom=='normal': [print('      ',x) for x in J]
    bad+=not ok; print('OK   ' if ok else 'ECHEC',f'{nom:22s}',r[:100])

FILM=[('film normal',{'rec':[2,2,1,1,1,2,2]},'TERMINE : C2 + A1 appliques, film detecte'),('film jamais lance',{'rec':[2]},'TERMINE : C2 + A1 appliques, restaures'),('filme encore a la fin',{'rec':[2,2]+[1]*12+[2]},'TERMINE : C2 + A1 appliques, film detecte'),('filme sans fin',{'rec':[2,2]+[1]},'TERMINE : C2 + A1 appliques, film detecte'),('etat illisible',{'rec':[7]},'Abandon'),('coupure en filmant',{'coupe':2,'rec':[2]},'Danger')]
for nom,o,att in FILM:
    cam=Cam(**o); J=[]; z0=(bytes(cam.c),bytes(cam.a))
    try: r=k.essai('127.0.0.1',cam.port,duree=45,log=J.append,attente=lambda d:None,film=True)
    except (p.Abandon,p.Danger) as e: r=type(e).__name__+' : '+str(e)
    ok=r.startswith(att); time.sleep(0.3); av=any('filme encore' in x for x in J)
    if nom!='coupure en filmant': ok=ok and (bytes(cam.c),bytes(cam.a))==z0
    if nom=='filme sans fin': ok=ok and av
    bad+=not ok; print('OK   ' if ok else 'ECHEC',f'{nom:22s}',r[:90],'| avert' if av else '')
print('ECHECS :',bad)
