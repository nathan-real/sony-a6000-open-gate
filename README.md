# Sony a6000 "open gate" research (RAM only, firmware 3.21)

Can a Sony a6000 (ILCE-6000) record **3:2, full sensor height** video? This repository documents an attempt to find out
**without flashing anything**: every change lived in RAM and was lost on power-off.

> **Status: partial success, main goal not reached.**
> A 3:2 clip was recorded, but it is softer than normal video. The sharper approach **froze the camera's live view, twice**.

| Attempt | What | Result on the one test camera |
|---|---|---|
| **C2 + A1** | Force Sony's own sensor mode 0x03 (1728x800 stream) and output aspect 3:2, 30p | **Worked.** 3:2 clip recorded (270/270 frames, decodes cleanly), horizontally squeezed, must be desqueezed. Only 800 lines, so softer than stock |
| **B (full)** | New 1996x1324 sensor window in 24p | **Failed.** Live view froze |
| **B-zero** | Same redirections as B, original values | Normal image |
| **B-mini** | B with +8 lines only | **Failed.** Live view froze |

The cause of the freezes is **not proven**. If you find it, please open an issue.

## Read this before touching a camera
Read [SAFETY.md](SAFETY.md). One camera, one lens, one firmware were tested. Software here writes to live RAM through `/dev/mem`.
It can freeze a camera, and nobody can promise it cannot do worse (a camera may save settings to flash when it shuts down).
**No warranty. Do not use it on a camera you cannot afford to lose.**

## Where to start
| You are | Read |
|---|---|
| A person | [FINDINGS.md](FINDINGS.md), then [SAFETY.md](SAFETY.md) |
| A coding agent | [AGENTS.md](AGENTS.md) first, then FINDINGS.md |
| Looking for raw detail (French) | [docs/fr/NOTES-phase1.md](docs/fr/NOTES-phase1.md) (sections 1-41), [docs/fr/JOURNAL.md](docs/fr/JOURNAL.md) (dated log of every test) |

## What is not here, on purpose
No Sony firmware, no decompiled Sony code, no memory or settings dumps. You need your own copy of firmware 3.21 to run the tools
(`av-cam.bin`, SHA-256 checked in `tools/fw.py`). `OWNER` is the camera's owner and tester; `CAMERA_IP` stands for a private address.

## Running the PC tools
Python 3 with `capstone` and `unicorn`. Unpack your own firmware with [fwtool.py](https://github.com/ma1co/fwtool.py) to the path in `tools/fw.py`.
Analysis and emulation scripts touch no camera. Several test scripts (`test_patch_*.py`) also need your own `Backup.bin` copy in `dumps/setting/`,
which is not provided. `dec.sh` needs Ghidra. Nothing here has been tried on another machine.

## Credits
Built on work by others: [Sony-PMCA-RE](https://github.com/ma1co/Sony-PMCA-RE), [OpenMemories-Tweak](https://github.com/ma1co/OpenMemories-Tweak) and
[fwtool.py](https://github.com/ma1co/fwtool.py) (ma1co), [a6000-fw-decomp](https://github.com/nicolvus/a6000-fw-decomp) (nicolvus),
[sony-a6000-firmware-research](https://github.com/CliffVale/sony-a6000-firmware-research) (CliffVale),
[bionz-x-research](https://github.com/ivica00/bionz-x-research) (ivica00), [sony-a6700-open-gate](https://github.com/Mehanna98/sony-a6700-open-gate) (Mehanna98).
Analysis and tools were written with an AI coding assistant (Claude Code), on instructions and camera tests by the owner; the mistakes it made are listed in FINDINGS.md.
Not affiliated with Sony.

## License
[MIT](LICENSE) for the scripts and texts of this repository. It grants no rights on Sony's firmware or on the projects credited above, which keep their own licenses.

## Résumé en français
Essai de vidéo 3:2 plein capteur sur Sony a6000, uniquement en RAM. **C2 + A1 marche** (clip 3:2 filmé, mais plus doux : 800 lignes).
**L'essai B (plus net) a figé la visée deux fois**, même avec 8 lignes de plus ; cause non prouvée. Détails : FINDINGS.md (anglais), `docs/fr/` (français).
