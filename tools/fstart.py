import sys; sys.path.insert(0,'tools')
from fw import *
def fstart(a,maxb=0x6000):
    a&=~1
    for x in range(a,a-maxb,-2):
        h=u16(x)
        if (h&0xff00)==0xb500 or (h==0xe92d and u16(x+2)&0x4000): return x
if __name__=='__main__':
    for s in sys.argv[1:]: print(s,hex(fstart(int(s,16)) or 0))
