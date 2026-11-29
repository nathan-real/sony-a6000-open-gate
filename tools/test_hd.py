# verifie le decodage d'une sortie hexadecimale facon toolbox hd (adresse: octets  ASCII), sur PC
import re,os
def parse(t):
    out=bytearray()
    for l in t.splitlines():
        m=re.match(r'^([0-9a-f]{8}): ((?:[0-9a-f]{2} ){1,16})',l)
        if m:
            assert int(m[1],16)==len(out),'trou'; out+=bytes.fromhex(m[2])
    return bytes(out)
b=os.urandom(5003); t='\n'.join(f'{i:08x}: '+' '.join(f'{x:02x}' for x in b[i:i+16])+' '+'   '*(16-len(b[i:i+16]))+'....' for i in range(0,len(b),16))
assert parse(t)==b; print('OK')
