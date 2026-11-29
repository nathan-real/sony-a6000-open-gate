import sys,threading,socket,re,time,glob; sys.path.insert(0,'tools'); import patch_a1 as p
p.Session.pause=0.05; p.GARDES=(1.0,1.5); p.socket.create_connection.__doc__
BK=open(sorted(glob.glob('dumps/setting/*-Backup.bin'))[-1],'rb').read()
def hd(b): return ''.join(f'{i:08x}: '+' '.join(f'{x:02x}' for x in b[i:i+16])+f' s {sum(b[i:i+16]):x}\r\n' for i in range(0,len(b),16))
class Cam:
    def __init__(s,**k):
        s.k=k; s.mem=bytearray(k.get('mem',p.ORIG16)); s.writes=[]; s.srv=socket.socket(); s.srv.bind(('127.0.0.1',0)); s.srv.listen(2); s.port=s.srv.getsockname()[1]; s.ng=0
        threading.Thread(target=s.run,daemon=True).start()
    def w(s,b,who):
        s.writes.append((who,b.hex())); n=sum(x[0]=='cmd' for x in s.writes)
        if s.k.get('ecriture_ignoree'): return
        if s.k.get('ecriture_fausse') and n==1 and who=='cmd': s.mem[10:12]=b'\xee\x29'; return
        if s.k.get('rest_echoue') and who=='cmd' and n>1: return
        s.mem[10:12]=b
    def oct(s,c): return bytes(int(x,8) for x in re.findall('['+chr(92)*2+']0([0-9]{3})',c))
    def ex(s,c):
        if c.startswith('('):
            s.ng+=1; d=float(re.search(r'sleep ([\d.]+)',c)[1]); b=s.oct(c)
            if not s.k.get('garde_morte'): threading.Timer(d,lambda: s.w(b,'garde')).start()
            return '' if s.k.get('garde_absente') else f'GARDE={100+s.ng}\r\n'
        if c.startswith('cat /proc/'):
            pid=c.split('/')[2]; return '' if s.k.get('garde_disparue') else pid+' (sh) '+('Z' if s.k.get('garde_morte') else 'S')+' 1 1 1'+chr(13)+chr(10)
        if 'Backup.bin' in c:
            b=bytearray(BK)
            if s.k.get('bk_corrompu'): b[5000]^=1
            if s.k.get('bk_un'):
                from pmca.backup import BackupFile; import io
                f=io.BytesIO(bytes(b)); B=BackupFile(f); B.setProperty(0x510023,b'\x01'); B.updateChecksum(); b=f.getvalue()
            return hd(bytes(b))
        if 'of=/dev/mem' in c: s.w(s.oct(c),'cmd'); return ''
        if c.startswith('echo -ne'): return hd(b'-ne x' if s.k.get('echo_casse') else s.oct(c))
        if 'if=/dev/mem' in c and 'skip='+str(p.LIGNE//16)+' ' not in c:
            if s.k.get('rect_vide'): return ''
            if s.k.get('rect_troue') and s.writes: return '00000010: 00 00'+chr(13)+chr(10)
            b=bytearray(16); import struct
            pt=bytes(s.mem[10:12])==p.NEUF
            if 'skip='+str(p.RECT[0]//16)+' ' in c: struct.pack_into('<4H',b,0,1124,155 if pt else 0,0,1996)
            else: struct.pack_into('<2H',b,8,1686 if pt else 1996,1124 if pt else 1122)
            return hd(bytes(b))
        if 'if=/dev/mem' in c:
            s.nr=getattr(s,'nr',0)+1
            if s.k.get('change_avant') and s.nr==2: s.mem[0]^=1
            if s.k.get('lecture_vide_apres') and s.writes: return ''
            return hd(bytes(s.mem))
        raise SystemExit('commande inattendue '+c)
    def run(s):
        c,_=s.srv.accept(); c.sendall(b'# '); buf=b''; n=0
        while d:=c.recv(9999):
            buf+=d
            while b'\n' in buf:
                l,buf=buf.split(b'\n',1); l=l.decode(); n+=1
                if l.strip()=='exit': c.close(); return
                m=re.match(r"echo __DE''B(\d+)__; (.*?);? echo __FI''N\d+__$",l); 
                if s.k.get('coupe_avant')==n: c.close(); return
                r=s.ex(m[2])
                if s.k.get('coupe_apres_ecriture') and s.writes: c.close(); return
                c.sendall((l+f'\r\n__DEB{m[1]}__\r\n{r}__FIN{m[1]}__\r\n# ').encode())
CAS=[('normal',{},'REUSSI',1),('rectangle illisible',{'rect_vide':1},'REUSSI',1),('rectangle abime apres ecriture',{'rect_troue':1},'REUSSI',1),('octet inattendu',{'mem':b'\0'*16},'Abandon',0),('deja patche',{'mem':p.NEUF16},'Abandon',0),('reglage = 1',{'bk_un':1},'Abandon',0),('reglages corrompus',{'bk_corrompu':1},'Abandon',0),
 ('echo different',{'echo_casse':1},'Abandon',0),('garde non lancee',{'garde_absente':1},'Abandon',0),('garde morte',{'garde_morte':1},'Abandon',0),('garde disparue',{'garde_disparue':1},'Abandon',0),('change avant ecriture',{'change_avant':1},'Abandon',0),
 ('reseau coupe au debut',{'coupe_avant':2},'Abandon',0),('reseau coupe avant ecriture',{'coupe_avant':10},'Abandon',0),('reseau coupe APRES ecriture',{'coupe_apres_ecriture':1},'Danger',1),
 ('ecriture ignoree',{'ecriture_ignoree':1},'Abandon',1),('ecriture fausse',{'ecriture_fausse':1},'Abandon',1),('restauration echoue (garde prend le relais)',{'rest_echoue':1},'Danger',1),('relecture vide apres ecriture',{'lecture_vide_apres':1},'Danger',1)]
bad=0
for nom,k,att,ecr in CAS:
    cam=Cam(**k); L=[]
    try: r=p.essai('127.0.0.1',cam.port,duree=0,log=L.append,attente=lambda d:None)
    except (p.Abandon,p.Danger) as e: r=type(e).__name__+' : '+str(e)[:70]
    aw=sum(w[0]=='cmd' and w[1]==p.NEUF.hex() for w in cam.writes)
    time.sleep(1.8); fin=bytes(cam.mem)
    attendu=cam.k.get('mem',p.ORIG16)
    ok=r.startswith(att) and aw==ecr and (fin==attendu or nom in('garde disparue',{'garde_disparue':1},'Abandon',0),('change avant ecriture',))and (ecr or not [w for w in cam.writes if w[0]=='cmd'])
    if nom in('octet inattendu','deja patche'): ok=ok and not cam.writes
    if nom=='normal': [print('       ',x) for x in L if 'rectangle' in x]
    bad+=not ok; print(('OK   ' if ok else 'ECHEC'),f'{nom:44s}',r[:95],'| memoire finale',('origine' if fin==p.ORIG16 else fin[10:12].hex()))
print('ECHECS :',bad)
