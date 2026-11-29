import sys; sys.path.insert(0,'tools')
from fw import *
for s in sys.argv[1:]:
    a,n=s.split(':'); print('=====',a); dis(int(a,16),int(n))
