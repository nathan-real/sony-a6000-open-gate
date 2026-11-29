import sys,glob,io; sys.path.insert(0,'refs/Sony-PMCA-RE')
from pmca.backup import BackupFile
F=sorted(glob.glob('dumps/setting/*-Backup.bin')); a,b=[BackupFile(io.BytesIO(open(f,'rb').read())) for f in (F[0],F[-1])]
print(F[0],'->',F[-1],'(sommes de controle valides toutes les deux)')
for x in (a,b): print(' region',x.getRegion(),'proprietes',x.header.numProperties,'0x510023',x.getProperty(0x510023).data.hex())
A,B=dict(a.listProperties()),dict(b.listProperties()); print('cles identiques',A.keys()==B.keys())
d=[k for k in A if k in B and A[k].data!=B[k].data]; print(len(d),'reglages differents sur',len(A))
import collections
print('par sous-systeme',collections.Counter(hex(k>>16) for k in d).most_common(20))
for k in d[:70]: print(f'{k:#010x} {len(A[k].data):4d} o  {A[k].data[:16].hex()} -> {B[k].data[:16].hex()}')
E=[k for k in A if k in B and A[k].attr!=B[k].attr]; print('attributs differents',len(E))
