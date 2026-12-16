<div align="center">

# AK·LINK

### Open, offline control suite for the AJAZZ AK820 Pro on Linux

**Lighting · Per-key RGB · TFT screen · Profiles · 2.4 GHz dropout healing**

[![Platform](https://img.shields.io/badge/platform-Linux-00d4ff?style=flat-square&logo=linux&logoColor=white)](#install)
[![Python](https://img.shields.io/badge/python-3.11%2B-00d4ff?style=flat-square&logo=python&logoColor=white)](#install)
[![Network](https://img.shields.io/badge/network-none-00ff88?style=flat-square)](#privacy-by-construction)
[![Telemetry](https://img.shields.io/badge/telemetry-zero-00ff88?style=flat-square)](#privacy-by-construction)
[![License](https://img.shields.io/badge/license-MIT-8ed8ff?style=flat-square)](LICENSE)

<img src="docs/screenshots/lighting.png" alt="AK·LINK lighting page: a live, glowing render of the AK820 Pro above preset cards and the effect gallery" width="100%">

</div>

---

The AK820 Pro is a great keyboard with Windows-only, closed vendor software. **AK·LINK** replaces it on
Linux with something you can read end to end: about 2k lines of plain Python and JavaScript, no
binaries, no network, no root.

It also tackles the 2.4 GHz problem many owners hit on Linux: **after a while the keyboard still
shows as connected, but nothing types until you replug the dongle.**

## Features

<table>
<tr>
<td width="50%" valign="top">

### Live keyboard preview
A rendered AK820 Pro shows every one of the 20 firmware effects in real time, with underglow and
shine-through legends. Reactive effects respond as you type. Nothing reaches the keyboard until
you press **Transmit**.

### Curated presets
Arc Reactor, Synthwave, Matrix, Ember, Aurora, Sonar, Stealth. One click to preview, one to send.

### Per-key painting
Click or drag across the board to paint keys. Templates for WASD, coding, Vim, gradients and
spectrum rows.

</td>
<td width="50%" valign="top">

### TFT screen
Upload images and animated GIFs (up to 140 frames) to the 128×128 display, with a pixel-exact
preview. One-click clock sync.

### Profiles
Saved as plain, human-readable JSON in `~/.config/aklink/profiles/`.

### Dropout healing
- **Reconnect Dongle:** a software replug (USB reset) you can click with the mouse
- **Auto-heal** after the PC wakes from sleep, via a small user service
- **Dropout recorder:** captures exactly what the dongle does when input dies (timing only, never keystrokes)

</td>
</tr>
</table>

<div align="center">
<img src="docs/screenshots/perkey.png" alt="Per-key painting with templates" width="49%">
<img src="docs/screenshots/health.png" alt="Health page with dongle reconnect, auto-heal and dropout recorder" width="49%">
</div>

## Privacy by construction

These are enforced in code, not just promised:

| | How |
|---|---|
| **No network** | The UI's Content-Security-Policy is `connect-src 'none'`, and the window refuses any navigation outside its own folder. Fonts are bundled. |
| **No server, no ports** | A native GTK/WebKit window talks to Python over an in-process message channel. Nothing listens on a socket. |
| **No telemetry** | No accounts, analytics, update pings or crash uploads. |
| **No root** | One udev rule grants *your login seat* access to the keyboard's own device nodes. That's the only privileged step. |
| **Not a keylogger** | The dropout recorder stores *when* a report arrived and its length. The contents of keyboard reports are never stored. |
| **Auditable** | Every byte sent to the keyboard is built in [`aklink/protocol.py`](aklink/protocol.py). |

<div align="center"><img src="docs/screenshots/privacy.png" alt="Privacy page" width="80%"></div>

## Install

Needs Python 3.11+, PyGObject with WebKitGTK 4.1, and Pillow (Debian 13 ships all three).

```sh
sudo apt install gir1.2-webkit2-4.1 python3-gi python3-pil   # if missing
git clone https://github.com/AaditPani-RVU/aklink && cd aklink
./install.sh            # asks for sudo once, for the udev rule
aklink                  # or launch "AK·LINK" from your app menu
```

`./install.sh --uninstall` removes everything it added.

## Command line

```sh
aklink status                               # link, interfaces, permissions
aklink effect breath -c 00d4ff -s 2         # built-in effect
aklink keys --all 0a1420 w=ff2244 a=ff2244 s=ff2244 d=ff2244
aklink screen ~/Pictures/loop.gif           # upload to the TFT
aklink time                                 # sync the screen clock
aklink heal                                 # software-replug the 2.4 GHz dongle
aklink diag                                 # record dongle traffic; Enter marks a failure
```

## Connection support

| Feature | USB-C cable | 2.4 GHz dongle | Bluetooth |
|---|:---:|:---:|:---:|
| Lighting, per-key, screen, clock | ✅ | 🔬 in progress | — |
| Reconnect, auto-heal, recorder | — | ✅ | — |

Lighting is stored on the keyboard, so settings made over the cable **persist when you switch back
to 2.4 GHz**.

Native control over the dongle (`0c45:fdfd`) is being reverse-engineered. Neither AJAZZ's own
web driver nor any public project supports it. Findings so far, including the dongle's checksummed
`AA` frame channel on usage page `0xFF60`, are in [docs/DONGLE.md](docs/DONGLE.md).

## How it works

```
GTK window (WebKit, CSP-locked) ──postMessage──► Service ──► device backends ──► /dev/hidraw*
          ▲                                           │       ├ Legacy: wired 0xFF13 feature reports
          └────────────── evaluate_javascript ────────┘       └ Framed: AA/55 output reports (probe-gated)
                                                      heal.py ──USBDEVFS_RESET──► dongle
                                                      diag.py ──passive hidraw reads──► ~/.local/state/aklink
```

The framed backend is only enabled after the keyboard answers a **read-only** `GET_DEVICE_INFO`, so
an unknown device is never sent a write.

## Development

```sh
python3 -m unittest discover -s tests       # packet builders, descriptor parser, layout
AKLINK_DEV=1 ./bin/aklink                   # enables the WebKit inspector
```

## Credits

- [hcristosm/ak820-linux](https://github.com/hcristosm/ak820-linux) (MIT): wired protocol, recovered from the vendor driver and verified on hardware
- [wsclx/ak820pro-modder](https://github.com/wsclx/ak820pro-modder) (MIT): online-driver frame protocol
- [fpb/ajazz-ak820-pro](https://github.com/fpb/ajazz-ak820-pro): board hardware documentation
- [REA](https://github.com/morluto/rea): reverse-engineering toolkit used for the dongle work
- Rajdhani and Share Tech Mono fonts (SIL OFL 1.1, licence texts in `aklink/ui/fonts/`)

Unofficial project. Not affiliated with or endorsed by AJAZZ.

## License

[MIT](LICENSE) © Aadit Pani
