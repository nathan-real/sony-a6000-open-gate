# Findings

Firmware 3.21, `av-cam.bin`. Virtual addresses. Labels: **[measured]** on the camera, **[emulated]** Sony code run on PC, **[read]** from code, **[guess]** not proven.

## 1. What works: C2 + A1 (30p, mode 0x1a)
- **A1**: the `tbb` byte at `0x4354ab0a`, `0x21` to `0x1b`, makes a 16:9 output use the 3:2 crop branch. **[measured]** 1996x1122 became 1686x1124 (x = 155), as emulated.
- **C2**: byte `0x43e95a03` = 3 forces sensor mode 0x03 (Sony's own override, checked at `0x437937c2`). **[measured]** 1727x675 crop.
- Together: 1727x**800** crop, 3:2. **[measured]** computed crop; the owner saw more scene above and below; one clip was recorded (1920x1080, 29.97p, about 48 Mb/s), squeezed, desqueeze to 1620x1080.
- The predicted field-of-view gain (about 18 %) and the sharpness were **not measured**.
- Related: byte `0x43e95985` = 1 switches photo live view from mode 0x01 to 0x03 (C1). Changing only the mode list byte `0x43fea088` gave a violet band and overexposure (A2): some parameters are keyed by mode number.

## 2. Why 24p "B" looked possible
Stock video reads a window of 1140 lines (start 332, vertical binning by 3). Mode 0x19 (24p) has 1625 lines per frame, so 1340 lines fit. Window registers `0x011-0x014`
come from a byte matrix (entries for mode 0x19 at `0x43fe9bbf`, `0x43fe9bd3`, `0x43fe9be7`, `0x43fe9bfb`): start 332 -> 32, lines 1140 -> 1340. **[emulated]** only mode 0x19 changes.
Output at 3:2 would then be 1986x1324. No Sony mode uses such a window.

## 3. What has to change together (as far as found)
Let H = used height (1124), S = lines read (1140), N = lines incl. margins (1168). B-full used H 1324, S 1340, N 1368; B-mini 1132, 1148, 1176.

| Item | Where | Note |
|---|---|---|
| Sensor window | 4 bytes above | start, line count |
| Camcore height | runtime copy `0x43e7fe74` | H |
| Geometry block (0x490 bytes) | pointer literal `0x436ccd8c` -> new block in RAM | 112 u16 fields; a Sony generator (`0x43542cf0`, `0x436c95b4`) reproduces three non-trivial fields exactly on 6 of 6 stock blocks **[emulated]** |
| DFE parameter row | `0x43bb91fc` (shared by modes 5,7,0x10,0x18,0x19,0x1a) | 1140 twice; second block `0x43bb91cc` holds 1193 = 1140 + 53 **[guess]** that it follows S |
| DFE row selection | byte `0x436d0245`, table `0x43bc5ad8` | index 24 is used by modes 7 and 0x19 only, so it can be redirected alone **[emulated]** |
| DFE register lists | 12 halfwords, shared lists | N-1, N+2, N+7 (exact over 3 to 6 modes) |

## 4. Memory safety notes
- IDT/VATR size checks log an error and then **continue**. They protect nothing.
- VATR DMA length is fixed (at most 2688 bytes), equal to its buffer. The detection image stays within its 192512-byte buffer (177600 in emulation for 1324 lines); the limit was **[measured]**.
- The 27 direct calls to the PBL DMA function were listed. Hardware programmed any other way was **not** covered.

## 5. What happened
- **B-full, 04:02:** live view froze on entering video and stayed frozen in photo mode after original bytes were re-read. Recovered after power off and battery removal. The 12 DFE values were missing from that run.
- **B-zero, 11:48:** same redirections, original values: normal image, everything restored. It shows the redirections did no harm, **not** that the hardware read them.
- **B-mini, 12:04:** 12 DFE values included, +8 lines: live view froze. The owner pulled the battery. No usable liveness data was captured.
- After each freeze: camera normal, `Backup.bin` checksum valid, no visible corruption (a few properties differ; their meaning is unknown).

So a height change of only 8 lines is enough to freeze, while the redirections alone are not. A large buffer overflow is therefore unlikely.

## 6. Open hypotheses (none proven)
1. The list in section 3 is still incomplete (for example runtime-computed values, or SAD tables at `0x43bd4ae0` whose role is unknown).
2. The sensor or DFE rejects a window Sony never uses.
3. The CPU reads a stale cached copy of some redirected data.
4. The DFE value 1193 -> 1393 (or 1201) is wrong.

Ideas not tried: logging which hardware event stops first, comparing register writes at mode entry between stock and modified data in an emulator, finding a way to observe the DFE.

## 7. Mistakes made, kept on purpose
- Field `+0x2c` was taken for a recording flag. It is not.
- Claimed the DFE register lists held no height: the search used only a few exact values.
- Claimed IDT checks were protective: they only log.
- Extrapolated field 0x26c as 3473; the generator gives 4116 for a 3:2 window.
- Skipped the PFR read that the notes listed before the first B run.
- The first B tool printed "finished" while the image was frozen: it had no liveness check.
- Two liveness counters (`0x43f3e3d4`, `0x43e9d768`) were validated only on a healthy camera; their behaviour during a freeze is unknown.
