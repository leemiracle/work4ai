<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.github/workflows/windows7.yml](.github/workflows/windows7.yml)
- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/Cargo.toml](crates/binaries/martypc_eframe/Cargo.toml)
- [install/martypc.toml](install/martypc.toml)

</details>



This page is a practical guide to building MartyPC from source and running it for the first time. It covers toolchain prerequisites, platform-specific build commands, a full Cargo feature flag reference, the expected install directory layout, and a minimal working configuration.

For detailed per-platform build steps, CI workflow analysis, and the `release-lto` profile, see [Building MartyPC](#2.1).  
For a complete key-by-key reference of `martypc.toml`, see [Main Configuration Reference](#2.2).  
For machine configuration TOML files and the overlay system, see [Machine Configuration Files](#2.3).

---

## Prerequisites

| Requirement | Details |
|---|---|
| Rust toolchain | Nightly channel. Workspace `rust-version` is `1.76`; `martypc_eframe` requires `1.81`. |
| Cargo | Included with Rust via `rustup` |
| Git | To clone the repository |

Install nightly Rust via `rustup`:

```bash
rustup toolchain install nightly
rustup default nightly
```

### Linux System Dependencies

The following system packages are required on Debian/Ubuntu-based distributions before building:

| Package | Purpose |
|---|---|
| `pkg-config` | Build system metadata |
| `libasound2-dev` | ALSA audio backend |
| `libudev-dev` | Device enumeration |
| `libc-dev` | C runtime |
| `libx11-dev` | X11 windowing |
| `libclang-dev` | `bindgen` (used by `serialport`) |

```bash
sudo apt install pkg-config libasound2-dev libudev-dev libc-dev libx11-dev libclang-dev
```

Sources: [.github/workflows/linux.yml:33-41]()

### Windows Dependencies

**Windows (MSYS2/MinGW64):** Install the MINGW64 toolchain via `msys2`. Builds must statically link the CRT:

```bash
RUSTFLAGS="-C target-feature=+crt-static" cargo build --profile release-lto
```

**Windows 7 (MSVC):** Requires the MSVC Developer Tools (`ilammy/msvc-dev-cmd`). Static CRT linking is also required.

Sources: [.github/workflows/windows.yml:29-53](), [.github/workflows/windows7.yml:27-49]()

---

## Project Structure and Default Build Target

The workspace root is `Cargo.toml`. The default build target is `crates/binaries/martypc_eframe`, which produces the `martypc` binary.

**Workspace → Binary relationship:**

```mermaid
flowchart LR
    WS["Cargo.toml (workspace)\ndefault-members: martypc_eframe"]
    EF["martypc_eframe\n(crates/binaries/martypc_eframe)"]
    BIN["martypc\n(binary)"]
    CORE["marty_core\n(crates/marty_core)"]
    FEC["marty_frontend_common\n(crates/lib/frontend/marty_frontend_common)"]
    EGUI["marty_egui\n(crates/lib/frontend/marty_egui)"]
    DMGR["display_manager_wgpu\n(crates/lib/frontend/display_manager_wgpu)"]

    WS --> EF
    EF --> BIN
    EF --> CORE
    EF --> FEC
    EF --> EGUI
    EF --> DMGR
```

Sources: [Cargo.toml:1-23](), [crates/binaries/martypc_eframe/Cargo.toml:1-17]()

---

## Build Commands

### Build Profiles

Two primary profiles are defined in the root `Cargo.toml`:

| Profile | Command | Description |
|---|---|---|
| `dev` | `cargo build` | Fast compile; dependencies still compiled at `opt-level = 3` |
| `release` | `cargo build --release` | Full optimization, no LTO |
| `release-lto` | `cargo build --profile release-lto` | Release + LTO + strip; used for distribution |

The `release-lto` profile is defined at [Cargo.toml:179-183]():

```toml
[profile.release-lto]
inherits = "release"
lto = true
strip = true
opt-level = 3
```

> **Note:** Even in `dev` builds, all dependency packages compile at `opt-level = 3` ([Cargo.toml:185-187]()), which keeps emulation performance acceptable during development.

### Platform Build Commands

| Platform | Build Command |
|---|---|
| Linux | `cargo build --profile release-lto` |
| Windows (MSYS2) | `RUSTFLAGS="-C target-feature=+crt-static" cargo build --profile release-lto` |
| Windows 7 (MSVC) | see below |
| macOS (ARM) | `cargo +nightly build --profile release-lto` |
| macOS (x86) | `cargo +nightly build --profile release-lto --features use_winit,use_wgpu,sound,opl` |

**Windows 7 (MSVC) — explicit feature set, no default features:**

```bash
cargo build --profile release-lto --no-default-features \
  --features win7,use_winit,use_wgpu,sound,opl,use_gilrs,use_serialport
```

The Windows 7 build replaces `gilrs_default` (which uses DirectInput/XInput auto-detect) with `win7` (which forces `gilrs/xinput`).

Sources: [.github/workflows/linux.yml:53-54](), [.github/workflows/windows.yml:49-53](), [.github/workflows/windows7.yml:45-49](), [.github/workflows/macos.yml:33-34](), [.github/workflows/macos.yml:73-74]()

---

## Feature Flag Reference

Feature flags are declared in `crates/binaries/martypc_eframe/Cargo.toml`.

**Default feature composition:**

```mermaid
flowchart TD
    DEF["default"]
    AVC["all_video_cards"]
    EGA["ega"]
    VGA["vga"]
    SND["sound (dep: rodio)"]
    OPL["opl"]
    WGPU["use_wgpu (dep: wgpu, eframe/wgpu)"]
    GLOW["use_glow (dep: glow, eframe/glow)"]
    WINIT["use_winit (dep: egui-winit)"]
    GILRS["use_gilrs (dep: gilrs)"]
    GILRS_DEF["gilrs_default"]
    WIN7["win7 (gilrs/xinput)"]
    SERIAL["use_serialport"]

    DEF --> AVC
    DEF --> WINIT
    DEF --> WGPU
    DEF --> GILRS
    DEF --> GILRS_DEF
    DEF --> SND
    DEF --> OPL
    DEF --> SERIAL

    AVC --> EGA
    AVC --> VGA

    WGPU -. "mutually exclusive" .- GLOW
    GILRS_DEF -. "replaced by" .- WIN7
```

**Full feature table:**

| Feature | In Default | Description |
|---|---|---|
| `all_video_cards` | ✓ | Alias enabling both `ega` and `vga` |
| `ega` | ✓ (via `all_video_cards`) | EGA card in `marty_core`, `marty_frontend_common`, `marty_videocard_renderer` |
| `vga` | ✓ (via `all_video_cards`) | VGA card in `marty_core`, `marty_frontend_common`, `marty_videocard_renderer` |
| `sound` | ✓ | Audio output via `rodio`; enables `marty_core/sound` |
| `opl` | ✓ | OPL2/OPL3 emulation; enables `marty_core/opl` |
| `use_wgpu` | ✓ | wgpu rendering backend; enables scaler UI |
| `use_glow` | — | OpenGL/glow rendering backend (alternative to `use_wgpu`) |
| `use_winit` | ✓ | winit window creation (disabled for WASM builds) |
| `use_gilrs` | ✓ | Gamepad input via `gilrs` |
| `gilrs_default` | ✓ | gilrs default platform backends |
| `use_serialport` | ✓ | Host-to-guest serial port bridge |
| `win7` | — | Windows 7 compatibility; forces `gilrs/xinput` |
| `devtools` | — | Internal development UI; not supported for end users |
| `arduino_validator` | — | Arduino8088 hardware CPU validator |
| `cpu_validator` | — | CPU validation framework |
| `markdown` | — | Markdown rendering in disk image browser via `egui_commonmark` |
| `devmode` | — | CPU trace comments; may be unstable |
| `wasm_glow` | — | WebAssembly target using glow backend |
| `wasm_wgpu` | — | WebAssembly target using wgpu backend |

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

## Install Directory Layout

MartyPC uses a portable directory layout. The binary is run from the `install/` directory in the repository. All paths in `martypc.toml` are relative to `basedir`, which defaults to `"."` (the current working directory).

**Directory layout as defined by the `paths` entries in `martypc.toml`:**

```mermaid
flowchart TD
    BD["basedir (.)"]
    CFG["configs/"]
    MEDIA["media/"]
    MOUNT["mount/"]
    OUT["output/"]

    BD --> CFG
    BD --> MEDIA
    BD --> MOUNT
    BD --> OUT

    CFG --> MCH["machines/\n(resource: machine)"]
    CFG --> KBD["keyboard_layouts/\n(resource: keyboard_layout)"]
    CFG --> RD["rom_definitions/\n(resource: romdef)"]

    MEDIA --> ROM["roms/\n(resource: rom)"]
    MEDIA --> HDD["hdds/\n(resource: hdd)"]
    MEDIA --> FLP["floppies/\n(resource: floppy)"]
    MEDIA --> CART["cartridges/\n(resource: cartridge)"]
    MEDIA --> CASS["cassettes/\n(resource: cassette)"]

    MOUNT --> AFLD["floppy/\n(resource: autofloppy)"]

    OUT --> DUMP["dumps/\n(resource: dump)"]
    OUT --> TRC["traces/\n(resource: trace)"]
    OUT --> SS["screenshots/\n(resource: screenshot)"]
```

The resource strings (`machine`, `rom`, `hdd`, etc.) are the keys used internally by `ResourceManager` to locate files. Paths marked `create = true` in the config are created automatically on first run if they do not exist.

Sources: [install/martypc.toml:185-198]()

### ROM Files

ROM files are excluded from version control (see [.gitignore:42-54]()). The following files are included in the repository and are sufficient to boot:

| File | Location | Notes |
|---|---|---|
| GLaBIOS ROM | `install/media/roms/GLaBIOS/` | Open-source IBM PC BIOS replacement |
| `BOCHS-VGABIOS.bin` | `install/media/roms/VGA/` | VGA BIOS for VGA card emulation |
| `ide_xtl.bin` | `install/media/roms/XUB/` | XTIDE ROM for the `ibm5160_xtide` configuration |
| `default_xtide.vhd` | `install/media/hdds/` | Pre-formatted DOS 3.30 VHD (32MB) |

To use proprietary IBM ROMs, place them in `install/media/roms/` in the appropriate subdirectory. ROM definition files in `install/configs/rom_definitions/` specify how ROM files are matched and loaded.

---

## Minimal Working Configuration

`martypc.toml` must be present in the working directory. A default configuration is provided at `install/martypc.toml`.

The three most important settings to verify before first launch:

```toml
[machine]
# Select the machine to emulate. Must match a name in configs/machines/*.toml
config_name = "ibm5160_xtide"

[emulator]
# All other paths are relative to this directory
basedir = "."

[[emulator.media.vhd]]
drive = 0
filename = "default_xtide.vhd"
```

Available built-in `config_name` values (from `install/martypc.toml`):

| `config_name` | Description |
|---|---|
| `ibm5160_xtide` | IBM PC XT with XTIDE hard disk controller (recommended default) |
| `ibm5160` | IBM PC XT, no hard disk |
| `ibm5160_hdd` | IBM PC XT with original Xebec HDC (requires Xebec ROM) |
| `ibm5150_16k` | IBM PC 5150 with 16K motherboard |
| `ibm5150_256k` | IBM PC 5150 with 256K motherboard |
| `ibm_pcjr` | IBM PCjr |
| `tandy1000` | Tandy 1000 |
| `generic_xt` | Generic XT-compatible |

Sources: [install/martypc.toml:16-38]()

For the full set of configuration keys, see [Main Configuration Reference](#2.2). For how `config_name` resolves to a machine definition TOML file, see [Machine Configuration Files](#2.3).

---

## Running the Emulator

After building, copy the `martypc` binary into the `install/` directory alongside `martypc.toml`, then run from that directory:

```bash
cd install
./martypc
```

The binary searches for `martypc.toml` in the current working directory. To specify a different configuration file:

```bash
./martypc --configfile /path/to/my_config.toml
```

On first run with `auto_poweron = true` and `cpu_autostart = true` (the defaults in `martypc.toml`), the emulated machine powers on immediately and begins executing the BIOS. The emulator window opens with the GUI menu bar visible. Press `Ctrl+F10` to capture mouse input for the emulated machine.

**Default hotkeys** (configurable under `[emulator.input].hotkeys` in `martypc.toml`):

| Key | Action |
|---|---|
| `Ctrl+F10` | Capture/release mouse |
| `Ctrl+F11` | Ctrl+Alt+Del (soft reset) |
| `Ctrl+F12` | Hard reboot |
| `Ctrl+F5` | Save screenshot |
| `Ctrl+F1` | Toggle GUI visibility |
| `Ctrl+Enter` | Toggle fullscreen |

Sources: [install/martypc.toml:563-574](), [install/martypc.toml:207-213]()

---

