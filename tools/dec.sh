#!/bin/bash
# dec.sh ADDR... : decompile (Ghidra headless, PC)
cd "$(dirname "$0")/.."; W=$(cygpath -d "$PWD"); mkdir -p tools/dec; U=$(cygpath -u "$W")
MSYS_NO_PATHCONV=1 "$U/tools/ghidra/ghidra_12.2_PUBLIC/support/analyzeHeadless.bat" "$W\tools\gproj" p -process av-cam.bin -noanalysis -scriptPath "$W\tools\gscripts" -postScript Dec.java "$W\tools\dec" "$@" > tools/dec/log.txt 2>&1; grep -E "DONE|ERROR|Exception" tools/dec/log.txt
