<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · extra page Video, Sound, and Input Devices · fetched 2026-11-16 -->

# Video, Sound, and Input Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [crates/lib/frontend/marty_egui/src/menu/machine.rs](crates/lib/frontend/marty_egui/src/menu/machine.rs)
- [crates/lib/frontend/marty_egui/src/menu/media.rs](crates/lib/frontend/marty_egui/src/menu/media.rs)
- [crates/lib/frontend/marty_egui/src/menu/mod.rs](crates/lib/frontend/marty_egui/src/menu/mod.rs)
- [crates/lib/frontend/marty_egui/src/menu/show.rs](crates/lib/frontend/marty_egui/src/menu/show.rs)
- [crates/marty_common/src/types/ui.rs](crates/marty_common/src/types/ui.rs)
- [crates/marty_core/src/device_types/disk.rs](crates/marty_core/src/device_types/disk.rs)
- [crates/marty_core/src/devices/ata/ata_device.rs](crates/marty_core/src/devices/ata/ata_device.rs)
- [crates/marty_core/src/devices/ata/ata_identification.rs](crates/marty_core/src/devices/ata/ata_identification.rs)
- [crates/marty_core/src/devices/hdc/jr_ide.rs](crates/marty_core/src/devices/hdc/jr_ide.rs)
- [crates/marty_core/src/devices/hdc/xebec.rs](crates/marty_core/src/devices/hdc/xebec.rs)
- [crates/marty_core/src/devices/hdc/xtide.rs](crates/marty_core/src/devices/hdc/xtide.rs)
- [doc/img/8088mph_gallery_01.png](doc/img/8088mph_gallery_01.png)
- [doc/img/area5150_gallery_01.png](doc/img/area5150_gallery_01.png)
- [doc/img/martypc_debugger_01.png](doc/img/martypc_debugger_01.png)
- [doc/img/martypc_logo.png](doc/img/martypc_logo.png)
- [doc/img/martypc_multimon_01.png](doc/img/martypc_multimon_01.png)
- [doc/img/martypc_shader_01.png](doc/img/martypc_shader_01.png)
- [doc/img/windowed_shaders_01.png](doc/img/windowed_shaders_01.png)

</details>



## Purpose and Scope

This page documents the emulation of video cards, sound devices, and input devices in MartyPC's `marty_core` crate. It covers the design decisions, architecture, and notable implementation details of each device category.

This page focuses on the **core emulation** side of these devices — how they are modeled at the hardware level, how they register I/O ports or MMIO ranges, and how they generate output. For the **frontend side** — how video frames are displayed, how audio is mixed and played, and how host keyboard and mouse events are translated into emulated input — see page [4.4](). For the device emulation architecture that applies to all devices generally, see page [3.3]().

---

## Video Devices

MartyPC emulates six distinct video adapter types, all located under `crates/marty_core/src/devices/`. Each adapter registers its own set of I/O ports and MMIO regions via the `IoDevice` and `MemoryMappedDevice` traits. The Motorola MC6845 CRTC, shared between CGA, MDA, and Hercules, is likely a separate module used by those adapters.

### Video Device Summary

| Device | Struct (approx.) | Clocking Model | VRAM | CRTC |
|--------|-----------------|----------------|------|------|
| CGA | `CGACard` | Cycle **or** Character (dynamic) | Internal | MC6845 |
| MDA | `MDACard` | Character | Internal | MC6845 |
| Hercules | `MDACard` (subtype) | Character | Internal | MC6845 |
| EGA | `EGACard` | Character | Internal (4 planes) | Custom LSI |
| VGA | `VGACard` | Character (28 MHz) | Internal | Custom LSI |
| TGA | `TGACard` | Character | **System RAM** | Internal |

**Device hierarchy diagram:**

```mermaid
graph TD
    subgraph "crates/marty_core/src/devices/"
        CGA["cga/ - CGACard"]
        MDA["mda/ - MDACard"]
        EGA["ega/ - EGACard"]
        VGA["vga/ - VGACard"]
        TGA["tga/ - TGACard"]
        MC6845["mc6845/ - Mc6845"]
    end

    CGA -->|"uses"| MC6845
    MDA -->|"uses"| MC6845
    MDA -->|"subtype: Hercules"| HERC["Hercules mode"]
    VGA -->|"based on"| EGA
    TGA -->|"PCjr subtype"| PCJrTGA["PCjr TGA variant"]
```

Sources: [README.md:71-78](), [CHANGELOG.md:229-231]()

---

### CGA (Color Graphics Adapter)

The CGA is the most complex video device in MartyPC due to its precision requirements for running demanding PC demos like *8088MPH* and *Area 5150*.

**Key design feature — dynamic clocking:** The CGA implementation switches between two rendering modes at runtime:
- **Cycle-accurate mode**: Used when the program is manipulating CRTC registers mid-frame or performing tricks that require per-cycle precision.
- **Character-clock mode**: Used when the display is stable. Rendering entire characters in one step is significantly faster.

This mode-switching is described as "dynamic clocking" and was introduced in v0.1.2.

**MC6845 CRTC emulation:** The full register set of the Motorola MC6845 is emulated, including:
- Horizontal/vertical totals and sync positions
- Cursor position and blink
- Line compare (last-line flag)
- Vertical total adjust

**Composite output:** CGA composite simulation uses Andrew Jenner's (reenigne's) color multiplexer algorithm — the same algorithm used by DOSBox and 86Box. The output includes a configurable composite phase, contrast, and CGA hardware revision type. The conversion was accelerated in v0.1.2 using the `glam` vector library (approximately 3× speedup) and SIMD-aligned 32-bit writes.

**Snow emulation:** Preliminary CGA snow emulation (the pixel noise caused by conflicting CPU and CGA VRAM accesses) was added, though it is noted as not yet 100% accurate.

**Display field model:** Rather than rendering only the visible area, the CGA models the *entire* display field including overscan, hblank, and vblank periods. This is necessary for demos that use raster timing tricks.

Sources: [README.md:72-73](), [CHANGELOG.md:541-558](), [CHANGELOG.md:497-512]()

---

### MDA (Monochrome Display Adapter) and Hercules

The MDA uses the MC6845 CRTC and produces a monochrome display. Notable implementation details:

- **9th column rendering**: The MDA uses a 9-dot character clock. For characters in the box-drawing range (0xC0–0xDF), the 9th column is copied from the 8th column; otherwise, the 9th column is blank. This requires writing pixels in increments of 9, making SIMD-width-aligned writes impossible, which contributes to MDA being slower to emulate than EGA.
- **Underline attribute**: Supported as per hardware behavior.
- **Hercules subtype**: The `MDACard` struct optionally emulates a Hercules Graphics Adapter — a popular MDA-compatible card that added a 720×348 monochrome graphics mode.
- **Parallel port**: The MDA card includes a parallel port (LPT) framework; it is detected by software but not fully functional.

Sources: [README.md:74-76](), [CHANGELOG.md:434-441](), [CHANGELOG.md:229-231]()

---

### EGA (Enhanced Graphics Adapter)

The EGA emulation is structured to replicate the logical functions of each of the five LSI chips found on the original IBM EGA board. This is a character-clocked implementation.

**LSI chip model:**

```mermaid
graph LR
    CPU["CPU / BUS"]
    CPU -->|"I/O writes"| SEQ["Sequencer\n(seq regs)"]
    CPU -->|"I/O writes"| GC["Graphics Controller\n(gc regs)"]
    CPU -->|"I/O writes"| ATC["Attribute Controller\n(atc regs)"]
    CPU -->|"I/O writes"| CRTC["CRTC\n(crtc regs)"]
    CPU -->|"I/O writes"| MISC["Misc Output\n(misc regs)"]
    SEQ -->|"plane enables"| PLANES["4-Plane VRAM\n(vram[4])"]
    GC -->|"read/write mode, rotate, ALU"| PLANES
    PLANES -->|"pixel data"| ATC
    ATC -->|"palette lookup, pel pan"| RENDER["Render Output"]
    CRTC -->|"hblank, vblank, line compare"| RENDER
```

**Notable features:**
- Per-scanline **pel panning** via the attribute controller's pel panning register — used for smooth horizontal scrolling effects
- **Line compare register**: Allows a split-screen display (used in game status bars, e.g., Catacomb 3D)
- **Redefinable character fonts** (software fonts): Supports custom font data in the EGA's character generator RAM
- **CGA compatibility mode**: The EGA can be configured to behave like a CGA for software that probes for CGA
- **EGA dipswitch**: The EGA board has a DIP switch that determines which monitor is attached; this is configurable in MartyPC machine configuration files
- **vsync interrupts**: Supported

Sources: [README.md:76-77](), [CHANGELOG.md:419-430](), [CHANGELOG.md:354-355]()

---

### VGA (Video Graphics Array)

VGA emulation is based on the EGA implementation with appropriate additions. The VGA operates at up to 28 MHz character clock, making it computationally expensive at character-clock accuracy.

**Supported modes:**
- **Mode 13h**: Standard 320×200 256-color packed-pixel mode
- **Mode X / Mode Y**: Unchained 256-color modes using VGA's four-plane organization. Wolfenstein 3D's "Mode Y" (320×200 unchained) is explicitly confirmed working.

**VGA-specific changes from EGA:**
- DAC palette (256 entries of 18-bit RGB color, 6 bits per component)
- Attribute controller changes (256-color mode)
- VGA cursor disable bit behavior (a bug in the Ferraro VGA reference had the bit backwards; this was corrected in v0.4.1)

**Debug support:** The Video Card debugger window shows VGA register state and the current 256-color palette in realtime.

Sources: [README.md:77](), [CHANGELOG.md:43-48](), [CHANGELOG.md:19]()

---

### TGA (Tandy/PCjr Graphics Adapter)

The TGA is the video adapter for the IBM PCjr and Tandy 1000. It differs architecturally from all other adapters in one critical way: **it has no dedicated VRAM**. Instead, it maps video data directly from system RAM.

**MMIO passthrough:** New core functionality was added to allow MMIO reads and writes to propagate back to system RAM. The TGA implements `MemoryMappedDevice` and, when a video memory region is accessed, reads from or writes to a `cpumem` slice passed in by the bus.

**Supported modes:**

| Mode | Resolution | Colors | Notes |
|------|-----------|--------|-------|
| Text (8×8) | 40×25 or 80×25 | 16 | Standard |
| Text (8×9) | 80×25 tall | 16 | Tandy BIOS default |
| 2bpp graphics | 320×200 | 4 | Standard CGA-like |
| Hi-res 2bpp | 640×200 | 4 | ColorPaint app support |
| Low-res | 160×200 | 16 | |

**PCjr variant:** PCjr graphics are implemented as a subtype of the TGA adapter, with PCjr-specific palette and mode behavior.

**256k aperture support:** The TGA supports 256k apertures as required by the Tandy 1000HX.

Sources: [README.md:73](), [CHANGELOG.md:161-165](), [CHANGELOG.md:306-312]()

---

## Sound Devices

All sound devices in `marty_core` generate audio data that is consumed by the frontend's sound interface. The core side produces samples or control signals; the frontend side (see page [4.4]()) handles mixing and playback via `rodio`.

Sound support is a compile-time feature flag. The `opl` feature flag controls whether OPL2 (Adlib) support is compiled in (see page [2.1]() for build flags).

**Sound device overview:**

```mermaid
graph TD
    subgraph "marty_core devices"
        PIT["PIT (8253)\ncrates/.../devices/pit/"]
        ADLIB["Adlib Card\ncrates/.../devices/adlib/"]
        SN["SN76489\ncrates/.../devices/sn76489/"]
        DSS["Disney Sound Source\ncrates/.../devices/dss/"]
        OPL3["opl3-rs crate\n(nuked-opl3 bindings)"]
    end
    subgraph "frontend (marty_frontend_common)"
        SI["SoundInterface"]
        SS["SoundSource"]
        ALC["AudioLatencyController"]
    end
    PIT -->|"channel 2 square wave"| SS
    ADLIB -->|"uses"| OPL3
    OPL3 -->|"OPL2 samples"| SS
    SN -->|"PSG samples"| SS
    DSS -->|"parallel DAC bytes"| SS
    SS --> SI
    SI --> ALC
```

Sources: [README.md:79-84](), [CHANGELOG.md:62-76]()

---

### PC Speaker

The PC Speaker is not an independent device. It is driven by **channel 2 of the 8253 PIT** (Programmable Interval Timer). The PIT generates a square wave whose frequency is set by the CPU writing a divisor to the PIT's channel 2 registers.

Some software (notably the demo *8088MPH*) uses rapid writes to the PIT speaker control bit in conjunction with PIT timing to produce PWM audio — pulse-width modulation that approximates digitized sound. The PIT's high-accuracy emulation (including counter write latency simulation added in v0.2.0) is critical to this working correctly.

The PIT is located at `crates/marty_core/src/devices/pit/`.

Sources: [README.md:80](), [CHANGELOG.md:503-505]()

---

### Adlib Music Card (OPL2)

The Adlib Music Card is MartyPC's first third-party device emulation — OPL2 synthesis is provided by the [nuked-opl3](https://github.com/nukeykt/Nuked-OPL3) library via Rust bindings in the [`opl3-rs`](https://github.com/dbalsom/opl3-rs) crate.

**Architecture:**
- The Adlib card registers I/O ports (typically `0x388`/`0x389`)
- Writes to these ports are forwarded to the `opl3-rs` interface
- The `opl3-rs` crate generates PCM audio samples at the configured sample rate
- Samples are delivered to the frontend's `SoundInterface`

**Performance note:** OPL2 emulation via nuked-opl3 is CPU-intensive. Fast host hardware is recommended.

The `opl` feature flag must be enabled at compile time to include this device (see page [2.1]()).

Sources: [README.md:81](), [CHANGELOG.md:63-67]()

---

### SN76489 (Programmable Sound Generator)

The SN76489 is the 3-voice sound chip found in the IBM PCjr and the Tandy 1000 line. It produces three square-wave tone channels and one noise channel.

**Integration:**
- Machines that include a PCjr or Tandy 1000 configuration **automatically** include the SN76489 — no explicit overlay is required.
- The SN76489 registers I/O port `0xC0` (PCjr) or `0xC0` (Tandy variant).

**Debug support:** A dedicated SN76489 debug window provides per-channel UV meters and oscilloscope views of waveform output — one of the more visually detailed debugger panels.

Sources: [README.md:82](), [CHANGELOG.md:68-71](), [CHANGELOG.md:131]()

---

### Disney Sound Source

The Disney Sound Source is a simple parallel-port DAC with a 16-sample FIFO buffer and a volume knob. It supports a limited but functional set of games (Disney titles, Wolfenstein 3D, Prince of Persia).

**Implementation:**
- Requires a parallel port adapter to be present in the machine configuration
- Monitors writes to the LPT data port
- The 16-sample FIFO is drained by the PIT; audio playback is synchronized with the PIT timer
- Samples are delivered to the frontend's `SoundSource`

Sources: [README.md:83](), [CHANGELOG.md:72-76]()

---

## Input Devices

Input devices in MartyPC occupy two layers: the hardware emulation layer in `marty_core` (this section) and the host event translation layer in the frontend (page [4.4]()).

**Input device chain overview:**

```mermaid
graph LR
    HOST["Host OS events\n(winit / egui)"]
    KBD_FE["Frontend keyboard handler\n(marty_frontend_common)"]
    MOUSE_FE["Frontend MouseState\n(marty_frontend_common)"]
    JOY_FE["GamepadInterface\n(marty_frontend_common)"]

    HOST --> KBD_FE
    HOST --> MOUSE_FE
    HOST --> JOY_FE

    KBD_FE -->|"scancodes"| PPI["PPI (8255)\ncrates/.../devices/ppi/"]
    PPI -->|"shift register"| KBD_CORE["Keyboard shift register\n(ModelF / Tandy / PCjr)"]
    MOUSE_FE -->|"delta x/y, buttons\nor light pen coords"| UART["8250 UART\ncrates/.../devices/serial/"]
    JOY_FE -->|"axis / button state"| GPORT["Game Port\ncrates/.../devices/game_port/"]
```

Sources: [README.md:99-103](), [CHANGELOG.md:443-450]()

---

### Keyboard

MartyPC performs **low-level emulation of a physical keyboard**, rather than directly forwarding OS key events.

**Keyboard types emulated:**

| Machine | Keyboard Type |
|---------|--------------|
| IBM PC/XT | Model F (83-key) |
| Tandy 1000 | Tandy keyboard |
| IBM PCjr | PCjr keyboard (NMI-based) |

**Hardware path:**
1. The frontend translates host key events into scan codes using configurable **layout translation files** (defined per key, supporting full macro sequences)
2. Scan codes are fed into the **8255 PPI** keyboard shift register emulation
3. The PPI serializes these to the CPU via IRQ 1

**PCjr keyboard:** The PCjr uses a different mechanism — pressing a key generates an **NMI** rather than a maskable interrupt. The PCjr keyboard scancode serializer is emulated in the PPI device.

**Typematic behavior:** Configurable typematic rate and delay are supported.

**International layouts:** Layout translation files use W3C key code names (e.g., `KeyA`, `ShiftLeft`), making them portable across operating systems. Initial files include US, UK, and Italian layouts.

Sources: [README.md:100](), [CHANGELOG.md:443-450](), [CHANGELOG.md:361-364]()

---

### Serial Mouse

The Microsoft serial mouse is emulated via the **8250 UART** device. The UART at `crates/marty_core/src/devices/serial/` generates serial mouse protocol bytes in response to mouse movement and button events.

**Configuration:** The serial mouse can be attached to any configured COM port.

**Light pen mode:** The `MouseCaptureMode` enum ([crates/marty_common/src/types/ui.rs:34-37]()) provides a `LightPen` variant. When the frontend is in light pen mode, mouse position coordinates are interpreted as light pen position rather than serial mouse deltas, and forwarded to the CGA or PCjr video device. The user can toggle this mode in the Input/Output menu.

```
MouseCaptureMode::Mouse    // default - drives 8250 UART serial mouse
MouseCaptureMode::LightPen // drives CGA/PCjr light pen register
```

**UART accuracy:** Substantial work on UART accuracy went into v0.2.2, which fixed PCjr boot errors and resolved issues with serial diagnostics.

Sources: [README.md:101](), [crates/marty_common/src/types/ui.rs:34-47](), [CHANGELOG.md:224-225]()

---

### Joystick / Game Port

The IBM Game Port adapter emulates two analog joysticks with two buttons each.

**How analog joystick emulation works:**

The real IBM Game Port works by charging capacitors and measuring the time until a threshold is reached. Each axis produces a timer count value. MartyPC emulates this by:
1. Mapping joystick axis values to equivalent timer counts
2. Responding to I/O port `0x201` reads with the appropriate timer and button state bits

**Input sources:**
- **Keyboard-based joystick**: Configurable keys (`joystick_keys` in the main config) control the axes and buttons. A hotkey (`JoyToggle`, default `Ctrl-F9`) enables/disables this.
- **Physical gamepad** (via `gilrs`): The frontend's `GamepadInterface` (page [4.4]()) maps physical controller axes and buttons to joystick state, which is then fed to the game port device.

**Auto-configuration:** PCjr and Tandy 1000 machines automatically include a game port. Other machines can add one via the `game_port` overlay.

Sources: [README.md:101-102](), [CHANGELOG.md:207-213]()

---

### Light Pen

A light pen is emulated for the **CGA card** and the **IBM PCjr**.

The CGA MC6845 CRTC contains a light pen latch register. When the emulated light pen fires, the current CRTC horizontal and vertical position is latched into the light pen registers, which the CPU can then read.

In MartyPC, the host mouse cursor position — when `MouseCaptureMode::LightPen` is active — is converted to a screen coordinate, which is used to compute the corresponding CRTC position and trigger the latch.

Sources: [README.md:103](), [crates/marty_common/src/types/ui.rs:34-47]()

---

## Device Registration Summary

All video, sound, and input devices register their I/O ports through the `IoDevice` trait's `port_list()` method (see page [3.3]()). The table below lists the primary I/O ranges used.

| Device | Primary I/O Range | IRQ | Notes |
|--------|------------------|-----|-------|
| CGA | `0x3D0`–`0x3DF` | — | MMIO: `0xB8000` |
| MDA | `0x3B0`–`0x3BF` | — | MMIO: `0xB0000` |
| EGA | `0x3C0`–`0x3CF`, `0x3D0`–`0x3DF` | 2 | MMIO: `0xA0000` |
| VGA | `0x3C0`–`0x3DF` | 2 | MMIO: `0xA0000` |
| TGA | various | — | Uses system RAM |
| Adlib | `0x388`–`0x389` | — | |
| SN76489 | `0xC0` | — | PCjr/Tandy |
| Disney Sound Source | LPT data port | — | Parallel port required |
| Game Port | `0x201` | — | |
| Serial (UART) | `0x3F8`–`0x3FF` (COM1) | 4 | Configurable |

Sources: [README.md:55-103](), [CHANGELOG.md:41-76]()

---

