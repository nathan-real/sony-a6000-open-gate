#!/bin/bash
# vraies commandes A1 dans bash, sur un fichier (adresse reduite) ; la garde doit survivre a la fin du shell parent
cd "$(dirname "$0")/.."; T=$(mktemp -d); W=$(cygpath -m "$PWD")
echo "import sys; sys.path.insert(0,sys.argv[1]+'/tools'); import patch_a1 as p; p.MEM=sys.argv[2]; p.PA=0x1ab0a
print(p.C_wr(p.NEUF)); print(p.C_garde(3)); print(p.C_wr(p.ORIG))" > $T/gen.py
mapfile -t L < <(MSYS_NO_PATHCONV=1 .venv/Scripts/python "$(cygpath -w $T/gen.py)" "$W" "$T/mem" | tr -d '\r')
N() { echo "${1//count=1/count=1 conv=notrunc}"; }   # fichier ordinaire : notrunc requis
head -c 200000 /dev/urandom > $T/mem; printf '\x21\x29' | dd of=$T/mem bs=2 seek=54661 count=1 conv=notrunc 2>/dev/null; cp $T/mem $T/ref
v() { dd if=$T/mem bs=1 skip=109322 count=2 2>/dev/null | od -An -tx1; }
echo "avant  $(v)"; bash -c "$(N "${L[1]}")"; bash -c "$(N "${L[0]}")"; echo "ecrit  $(v)  octets differents: $(cmp -l $T/mem $T/ref | wc -l)"
sleep 5; echo "garde  $(v)"; cmp $T/mem $T/ref && echo "GARDE OK, fichier identique a l origine"
bash -c "$(N "${L[0]}")"; bash -c "$(N "${L[2]}")"; cmp $T/mem $T/ref && echo "RESTAURER OK"
rm -rf "$T"
