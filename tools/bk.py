import sys,glob,io,types; sys.path.insert(0,'refs/Sony-PMCA-RE')
from pmca.backup import BackupFile
p=sorted(glob.glob('dumps/setting/*-Backup.bin'))[-1]
b=BackupFile(io.BytesIO(open(p,'rb').read()))   # leve une exception si la somme de controle est fausse
print('somme de controle OK ; revision',b.revision,'region',b.getRegion(),'proprietes',b.header.numProperties,'version',b.header.version.rstrip(b'\0')[:20])
for k in (0x510023,0x940004):
    try:
        q=b.getProperty(k); print(hex(k),'attr',hex(q.attr),'valeur',q.data.hex(),'defaut',q.resetData.hex() if q.resetData else q.resetData)
    except Exception as e: print(hex(k),'ERREUR',repr(e))
