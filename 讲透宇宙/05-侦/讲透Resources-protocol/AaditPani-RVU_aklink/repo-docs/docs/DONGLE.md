# 2.4 GHz dongle: reverse-engineering log

Every public AK820 Pro tool supports only the USB cable. This file records what is
**observed**, **inferred** and **unknown** about the dongle (`0c45:fdfd`).

## Observed (this machine, 2026-10-22, dongle bcdDevice 0x0138, full-speed)

| If | Usage page | Reports | Role |
|---|---|---|---|
| 0 | 0x01/0x06 | in 8, out 1 | boot keyboard (6KRO) + 1 vendor byte |
| 1 | 0x01/0x02 | in 5 | mouse (+ AC Pan) |
| 2 | 0x0C/0x01 + more | ids 1,2,3,5,6 | consumer, system control, **NKRO bitmap (id 3, 120 keys)**, vendor 0xFFFF (id 5, 3 bytes), **Windows Dial** (id 6, the knob) |
| 3 | **0xFF60**/0x61 | in 32, out 32 | vendor (same page/usage as QMK/VIA raw HID) |
| 4 | **0xFF59**/0x61 | in 64, out 64 | vendor |

The wired board instead exposes 0xFF13 (64-byte feature reports), 0xFF68 (4 KiB screen data)
and, depending on firmware, 0xFF67. None of those exist on the dongle, so wired tools cannot
work over it unchanged.

- USB autosuspend is already off (`power/control=on`), so autosuspend is **not** the cause of the dropout.
- The dongle's HID instances are 0x43–0x47, while the mouse plugged in earlier is at 0x20–0x24.
  The counter is shared by all HID devices, but ~30 instances in between fits about six
  replugs of this five-interface dongle this boot.

### Probe results (read-only GETs only, 2026-10-22)

- **0xFF60 speaks the AA frame format.** Every request is answered within ~12 ms by an echo:
  same bytes 0–2 (`AA cmd len`), last-packet flag (byte 6) cleared, payload all zero, and
  **byte 31 = sum(bytes 0..30) & 0xFF** (e.g. `aa 10 18 … d2`, `aa 13 10 … cd`, `aa 11 18 … d3`).
  The wired protocol has no such checksum.
- Adding that checksum to requests changes timing (the ack arrives with the *next* request) but
  the reply payload is still empty for GET_DEVICE_INFO (0x10), GET_GAME_MODE (0x11) and
  GET_LED_EFFECT (0x13). So the dongle acks the frame but does not relay it to the keyboard, or
  relays it but the answer arrives in some other form.
- **0xFF59** answered an `AA 10` frame with `0f 01 01 11 00…`: a different, dongle-local format.
  No further writes have been sent to 0xFF59; it may be the firmware-update channel.

## Inferred

- The AJAZZ online driver sends `AA`-framed output reports sized by the descriptor's
  `reportCount`, **defaulting to 32**, and its collection filter includes **0xFF60**.
  0xFF60 with 32-byte reports is therefore the most likely command channel.
  `aklink status` tests this with **read-only** `GET_DEVICE_INFO` (`AA 10 …`) and switches on
  control only if the board replies `55 10 …`.
- 0xFF59 (64 bytes) may carry dongle-local commands (pairing, firmware update; compare
  `2.4G_upgrade.exe` in the vendor bundle).

## The dropout: how to find the root cause

Run the recorder (Health page → Start, or `aklink diag`). When typing dies, click **Input is dead**
and press keys:

- **Lamps IF0/IF2 flash** → reports reach Linux, so the fault is host-side (for example a stuck
  modifier or a report-mode switch to NKRO). That is fixable in software, with no replug.
- **Lamps dark, but IF3/IF4 show traffic** → the radio link is up but the dongle stopped
  forwarding key reports. The vendor traffic around the mark is the clue.
- **Everything dark** → the dongle firmware has wedged. A USB reset (`aklink heal`) is the cure;
  auto-heal covers the resume case.

## Next RE steps (REA)

1. Pull the AJAZZ online driver bundle and run REA's JavaScript analysis on it:
   `rea analyze-javascript-application <bundle dir> --json`. Look for `0xfdfd`/`65021`,
   `0xff60`/`65376`, `0xff59`/`65369`, and any dongle-specific command paths
   (pairing, "receiver", "2.4G").
2. Statically analyse `DeviceDriver.exe` and `2.4G_upgrade.exe` with REA + Ghidra for the
   dongle's PID table and the 0xFF59 command set.
3. Confirm each command on hardware with read-only GETs first; add writes one at a time.
