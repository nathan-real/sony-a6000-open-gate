# Safety

Tested on **one** a6000 (ILCE-6000, firmware 3.21, Japanese region, NTSC). Addresses are only valid for that exact firmware file.

## Rules used during the project
1. Never flash, never write NAND/MTD/MMC, never remount system partitions read-write, no boot changes, no `insmod`.
2. RAM writes only, at fixed addresses, after checking the original bytes; re-read after writing and after restoring.
3. No broad `/dev/mem` scans. Avoid device register areas (`0xF0020000` and above was never read).
4. Back up settings first. Do not write `/sys/power/state`. Property `0x510023` of `Backup.bin` was checked before every write (must not be 1:
   static analysis says 1 selects a "warm" shutdown that writes a RAM image to flash).
5. Two background guards restore original bytes after a delay, in case Wi-Fi is lost.
6. Human agreement before **each** command list. An agreement never carries over to the next test.

## If the live view freezes or a restore is not confirmed
Wait for the card access lamp to go out, then **pull the battery directly**, without using the power switch: a normal shutdown may save settings
from RAM you no longer trust. Keep it out for 30 seconds. In both freezes the camera came back normally and the settings file still had a valid
checksum. That is two cases on one camera, **not** a guarantee. In the first freeze the switch was used before the battery was pulled.

## Known hazards
- `tools/patch_b.py` with `B_DS=8` or `B_DS=200` **froze the camera**. The public copy refuses them unless an environment variable is set.
- Not every hardware block that writes memory was identified. Memory corruption outside a buffer was not ruled out.
- `tools/patch_combo.py` (C2 + A1) detects recording with a field that is **wrong** (`+0x2c`); its guards may restore while you are still filming.
- Do not follow flashing instructions from other projects for this work.
