"""Verifie dans un vrai sh (PC) que les fonctions + gardes restaurent les octets dans un fichier qui remplace /dev/mem."""
import sys,os,subprocess,struct,tempfile,shutil; sys.path.insert(0,'tools')
import patch_b as k
d=tempfile.mkdtemp(); f=os.path.join(d,'mem').replace(os.sep,'/')
BASE=0x83540000; SZ=0xb00000
img=bytearray(SZ)
for e in k.ETAPES: img[e[1]-BASE:e[1]-BASE+len(e[3])]=e[3]      # etat "patche"
open(f,'wb').write(img)
def sub(c):
    # meme commande, mais sur le fichier, decalage ramene a BASE
    import re
    def r(m):
        bs,sk=int(m[1]),int(m[2]); return f'of={f} bs={bs} seek={sk-BASE//bs} count=1 conv=notrunc'
    return re.sub(r'of=/dev/mem bs=([0-9]+) seek=([0-9]+) count=1',r,c)
lignes=[sub(x) for x in k.DEFS]+[k.garde(1).replace('echo GARDE=$!','echo GARDE=$!; wait')]
sc=os.path.join(d,'s.sh'); open(sc,'w',newline=chr(10)).write(chr(10).join(lignes)+chr(10))
r=subprocess.run([shutil.which('bash'),sc],capture_output=True,text=True,timeout=40)
g=open(f,'rb').read(); ok=all(g[e[1]-BASE:e[1]-BASE+len(e[2])]==e[2] for e in k.ETAPES)
print('B_DS',k.DS,'sortie',r.stdout.strip(),r.stderr.strip()[:200],'| restauration par la garde :',ok,'| taille fichier inchangee :',len(g)==SZ,'| octets hors cibles inchanges :',sum(g)==sum(sum(e[2]) for e in k.ETAPES))
shutil.rmtree(d)
