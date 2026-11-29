"""Lectures de 16 octets (adresses FIXES, lecture seule) pour un etat : cam_state.py IP photo|video|film [--b1]"""
import sys,datetime,pathlib,struct; sys.path.insert(0,'tools')
from cam_mem4 import cmd
from cam_hd import parse
A={'mode demande':0x83eea2e0,'ptr structure':0x83e99210,'ptr +0xb1':0x83e99230,'mode en cours':0x83e9bb30,'aspect':0x83e9bb10,'format':0x83e9bcc0}
B1=0x83e9d330
h,e=sys.argv[1:3]; assert e in ('photo','video','film'); out=[]; V={}
def rd(n,a):
    assert a%16==0 and 0x83541000<=a<0x84026da0
    t=cmd(h,f'dd if=/dev/mem bs=16 skip={a//16} count=1 2>/dev/null | chroot /android /system/bin/hd /proc/self/fd/0')
    g=parse(t)
    if len(g)!=16: raise SystemExit('ARRET lecture incomplete '+repr(t))
    l=f"{n:14s} {a:08x}: {g.hex(' ')}  u32={[hex(x) for x in struct.unpack('<4I',g)]}"; print(l,flush=True); out.append(l); return g
try:
    for n,a in A.items(): V[n]=rd(n,a)
    u=lambda n,i: struct.unpack_from('<I',V[n],i)[0]
    ps,pb=u('ptr structure',0),u('ptr +0xb1',4)
    valid=ps==0x43e9baec; r=f"pointeur structure {ps:#x} {'OK' if valid else 'A CHANGE : valeurs a ignorer'} | ctx[0xb] {pb:#x}"
    if valid: r+=f"\nmode demande {u('mode demande',4):#x} | mode en cours {u('mode en cours',0):#x} | aspect {u('aspect',4)} | format {u('format',0)}"
    print(r); out.append(r)
    if '--b1' in sys.argv:
        if pb==0x43e9d288 and valid: g=rd('octet b1',B1); r=f"b1 = {g[9]:#x}"
        else: r='b1 NON LU : pointeur different'
        print(r); out.append(r)
finally:
    p=pathlib.Path('dumps')/f'{datetime.datetime.now():%Y%m%d-%H%M%S}-etat-{e}.txt'; p.write_text('\n'.join(out),encoding='utf8'); print('->',p)
