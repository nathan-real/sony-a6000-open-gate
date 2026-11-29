# Guide for coding agents

## Hard rules
- **Do not run any `tools/cam_*.py` or `tools/patch_*.py` against a camera unless the human explicitly agrees to that exact command list.**
  `patch_*.py` without `--accord` only print a plan. Everything else in `tools/` is offline.
- Never flash, never write flash/NAND/settings. RAM only. Read SAFETY.md first.
- Do not commit Sony firmware, decompiled code (`tools/dec/`), memory or settings dumps, or private data.
- `B_DS=8` and `B_DS=200` froze the test camera. Do not propose running them again without a **new, established** cause.

## Conventions
- Firmware 3.21 `av-cam.bin`: virtual base `0x43541000`; **physical = virtual + 0x40000000** (confirmed on the camera). Notes use virtual addresses unless they start with `0x8`.
- `tools/fw.py` loads the file and checks its SHA-256: `b(addr,n)`, `u16`, `u32` read **virtual** addresses.
- Words used in the notes: VERIFIE = checked by code/emulation/reading; HYPOTHESE / INTERPRETATION = not proven. Keep them separate.
- The French notes are chronological. **Later sections correct earlier ones** (for example 27 corrects 26, 31 corrects 30, 35 corrects 30, 37 corrects 36). When in doubt trust the later one.

## Map
| Topic | Files |
|---|---|
| Firmware access, disassembly, xrefs | `fw.py` `xt.py` `d.py` `pcx.py` `bl.py` `imm.py` `fstart.py` `dec.sh` |
| Crop / aspect logic (A1) | `emu_dist.py` `emu_aspect.py` `patch_a1.py` |
| Sony override bytes (C1, C2), combo | `patch_c.py` `patch_combo.py` |
| Sensor window (regs 0x11-0x14) | `emu_window.py` `dump_modes.py` |
| Geometry block and Sony's generator | `geo_fit.py` `build_b.py` `verif_gen.py` `gen95b4.py` |
| DFE registers that follow line count | `dfe_regs.py` `derive.py` `b_dfe12.py` `dfe_own.py` |
| Systematic search for height-related values | `scan_nsh.py` |
| DMA sizes, buffers | `dmmcfg.py` `emu_det.py` `dmm.py` |
| Full B plan, emulation, fake camera tests | `patch_b.py` `emu_tout.py` `test_patch_b.py` `test_gardes_shell.py` |
| Read-only camera probes | `cam_*.py` `rec_watch.py` |

Scripts use French names and messages. Run them from the repository root.

## Method lessons (each one cost a failed test or a correction)
1. A value computed by the camera's software is not proof of what the sensor delivers: the software reported the right size while the image was frozen.
2. Searching for exact constants misses derived ones (1170 = N + 2 was missed). Compare **all** per-mode data across modes instead.
3. A fake camera only models what you thought of: it did not model the shell's line length limit (a 1750 character line timed out; 913 had worked).
   `test_gardes_shell.py` then ran the guards in a real shell.
4. A size check that logs an error may still continue: read the code after the message.
5. Test in stages (B-zero, then B-mini): they separate "redirection works" from "geometry works".
6. Re-read your own open-points list before every device test (an unchecked PFR item was skipped once).
