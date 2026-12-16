<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · page 5 Development and Tooling · fetched 2026-11-16 -->

# Development and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.github/workflows/windows7.yml](.github/workflows/windows7.yml)
- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/Cargo.toml](crates/binaries/martypc_eframe/Cargo.toml)

</details>



This page covers the developer-facing infrastructure for working on MartyPC: the VS Code task and launch configuration files, GitHub Actions CI workflows, Cargo build profiles, feature flags, the WebAssembly deployment workflow, and the `condense.py` test post-processing script.

For information on building MartyPC as a user, see page [2](#2) (Getting Started) and [2.1](#2.1) (Building MartyPC). For documentation on what the CPU validator and test infrastructure actually does, see [3.1.3](#3.1.3).

---

## VS Code Tasks

The file [.vscode/tasks.json:1-284]() defines the full set of build tasks available under **Terminal → Run Task** in VS Code. All tasks use either the `cargo` task type or the `shell` task type and belong to the `build` group.

### Build Task Reference

| Label | Type | Target | Notes |
|---|---|---|---|
| `rust: cargo build` | cargo | debug, default features | Basic development build |
| `rust: cargo build release` | cargo | `--release`, default features | Standard release build |
| `rust: cargo build release with EGA` | cargo | `-r --features ega` | Release with EGA video card |
| `rust: cargo build with validator` | cargo | `--features cpu_validator,arduino_validator` | Debug build with hardware validator |
| `rust: cargo build release with validator` | cargo | `-r --features cpu_validator,arduino_validator` | Release with hardware validator |
| `rust: cargo build wasm32` | cargo | `--target wasm32-unknown-unknown` | WASM debug build |
| `rust: cargo build release wasm32` | cargo | `--release --target wasm32-unknown-unknown` | WASM release build |
| `rust: wasm-pack martypc player release wasm32` | shell | `wasm-pack build --release --target web` | Packages WASM via wasm-pack |
| `rust: build and install martypc player release wasm32` | shell | depends on wasm-pack + install tasks | Full build-and-deploy chain |
| `rust: install martypc wasm player web files` | shell | copies `/web/*` to `MARTYPC_WEB_DIR` | Deploys HTML/JS shims |
| `runCondenseScript` | shell | `python tests/tools/condense.py tests/v1` | Post-processes CPU test output |

Sources: [.vscode/tasks.json:1-284]()

---

### Task Dependency Graph

**Title: VS Code WASM Build Task Dependencies**

```mermaid
graph TD
    A["rust: build and install martypc player release wasm32"]
    B["rust: wasm-pack martypc player release wasm32"]
    C["rust: install martypc wasm player web files"]
    D["wasm-pack build --release --target web\n(cwd: frontends/martypc_pixels_wasm32)"]
    E["xcopy/cp pkg/* to MARTYPC_WEB_DIR"]
    F["xcopy/cp web/* to MARTYPC_WEB_DIR"]

    A --> B
    A --> C
    B --> D
    C --> B
    C --> F
    D --> E
```

Sources: [.vscode/tasks.json:93-204]()

---

## VS Code Launch Configurations

[.vscode/launch.json:1-512]() defines all debugger launch configurations for the `CodeLLDB` extension. Each configuration invokes `cargo build` with a specific set of feature flags, then launches the resulting binary with a specified working directory and environment variables.

### Launch Configuration Reference

| Name | Build Mode | Key Features | Config File Arg | RUST_LOG Level |
|---|---|---|---|---|
| `Release executable 'martypc'` | release | `devtools` | *(none)* | `marty_core::cpu_808x=trace` |
| `Release executable 'martypc', EGA` | release | `devtools,ega` | `martypc_ega.toml` | `wgpu_core=error` |
| `Debug executable 'martypc', EGA` | debug | `devtools,ega` | `martypc_ega.toml` | `wgpu_core=error` |
| `Release executable 'martypc', GLaBIOS` | release | `devtools` | `martypc_glabios.toml` | `devices::dma=trace` |
| `Debug executable 'martypc'` | debug | `devtools` | *(none)* | `marty_core=debug` |
| `Debug executable 'martypc', run specified program` | debug | *(none)* | `marty_runprog.toml` | `marty_core=debug` |
| `Debug executable 'martypc' with validator on` | debug | `cpu_validator arduino_validator` | *(none)* | `martypc=trace` |
| `Debug executable 'martypc' with validator on, run specified program` | debug | `cpu_validator arduino_validator` | `marty_runprog.toml` | `marty_core=debug` |
| `Release executable 'martypc', generate tests` | release | `cpu_validator arduino_validator` | `martypc_gentests.toml` | `marty_core=trace` |
| `Debug executable 'martypc', generate tests` | debug | `cpu_validator arduino_validator` | `martypc_gentests.toml` | `marty_core=trace` |
| `Debug executable 'martypc', validate JSON tests` | debug | `cpu_validator arduino_validator` | `martypc_runtests.toml` | `marty_core=trace` |
| `Release executable 'martypc', validate JSON tests` | release | `cpu_validator arduino_validator` | `martypc_runtests.toml` | `marty_core=trace` |
| `Release executable 'martypc', quick-run JSON tests` | release | `cpu_validator arduino_validator` | `martypc_runtests.toml` | `marty_core=warn` |
| `Release executable 'martypc', process JSON tests` | release | `cpu_validator arduino_validator` | `martypc_processtests.toml` | `marty_core=trace` |
| `Debug executable 'martypc' in fuzzer mode` | debug | `cpu_validator arduino_validator` | `marty_fuzzer.toml` | `marty_core=debug` |
| `Release executable 'martypc' release candidate` | release | *(none)* | *(none)* | `naga=error,wgpu_core=error` |
| `Debug unit tests in executable 'martypc'` | test | *(none)* | *(none)* | *(none)* |

All configurations set `RUST_BACKTRACE=1` and `RUST_LOG_STYLE=always`. The `cwd` is `${workspaceFolder}` except for the two "release candidate" configurations, which use `${workspaceFolder}/releases/0_1_4/`.

Sources: [.vscode/launch.json:1-512]()

---

### Launch Configuration Groups by Purpose

**Title: Launch Configuration Groupings by Purpose**

```mermaid
graph LR
    subgraph "Normal Execution"
        L1["Release 'martypc'\n(devtools)"]
        L2["Release 'martypc', EGA\n(devtools,ega)"]
        L3["Debug 'martypc'\n(devtools)"]
        L4["Debug 'martypc', EGA\n(devtools,ega)"]
        L5["Release 'martypc', GLaBIOS\n(devtools)"]
        L6["Debug 'martypc', run program"]
    end

    subgraph "CPU Validation"
        V1["Debug + validator\n(cpu_validator arduino_validator)"]
        V2["Debug + validator,\nrun program"]
        V3["Debug, fuzzer mode\n(marty_fuzzer.toml)"]
    end

    subgraph "Test Generation and Execution"
        T1["Release, generate tests\n(martypc_gentests.toml)"]
        T2["Debug, generate tests\n(martypc_gentests.toml)"]
        T3["Debug, validate JSON tests\n(martypc_runtests.toml)"]
        T4["Release, validate JSON tests\n(martypc_runtests.toml)"]
        T5["Release, quick-run JSON tests\n(martypc_runtests.toml)"]
        T6["Release, process JSON tests\n(martypc_processtests.toml)"]
    end

    subgraph "Unit Tests"
        U1["Debug unit tests\n(cargo test)"]
    end
```

Sources: [.vscode/launch.json:1-512]()

---

## Cargo Build Profiles

[Cargo.toml:176-188]() defines three relevant build profiles:

| Profile | `opt-level` | `lto` | `strip` | Notes |
|---|---|---|---|---|
| `dev` (dependencies only) | `3` | — | — | Speeds up debug builds by optimizing third-party crates |
| `release` | `3` | false | false | Standard release |
| `release-lto` | `3` | `true` | `true` | Used by all CI workflows; produces smallest, fastest binary |

The `release-lto` profile is invoked in CI as `cargo build --profile release-lto`.

Sources: [Cargo.toml:176-188]()

---

## Feature Flags

Feature flags for the primary `martypc_eframe` binary are declared in [crates/binaries/martypc_eframe/Cargo.toml:111-150](). They control optional hardware emulation, rendering backends, audio, input, and development tooling.

### Feature Flag Reference

| Flag | Default | Enables |
|---|---|---|
| `all_video_cards` | yes | `ega`, `vga` |
| `ega` | via `all_video_cards` | EGA video card emulation across `marty_core`, `marty_frontend_common`, `marty_videocard_renderer` |
| `vga` | via `all_video_cards` | VGA video card emulation (same crates) |
| `sound` | yes | `rodio` audio output, `marty_core/sound` |
| `opl` | yes | OPL2/OPL3 synthesis via `marty_core/opl` |
| `use_wgpu` | yes | wgpu rendering backend through `eframe`, `display_manager_eframe`, `marty_frontend_common`, `marty_display_common` |
| `use_glow` | no | OpenGL (glow) rendering backend |
| `use_winit` | yes | Raw winit input via `egui-winit` |
| `use_gilrs` | yes | Gamepad support via `gilrs` and `marty_frontend_common/use_gilrs` |
| `gilrs_default` | yes | Enables `gilrs/default` backend (Linux evdev, etc.) |
| `use_serialport` | yes | Serial port support for the validator and serial mouse |
| `devtools` | no | Internal debugging UI panels via `marty_egui/devtools` |
| `arduino_validator` | no | Arduino8088 hardware validator client via `marty_core/arduino_validator` |
| `cpu_validator` | no | CPU validation infrastructure via `marty_core/cpu_validator` |
| `win7` | no | Windows 7 compatibility — uses `gilrs/xinput` instead of the default backend |
| `devmode` | no | Enables `marty_core/cpu_trace_comments`; may be unstable |
| `markdown` | no | Markdown rendering in UI via `egui_commonmark` |
| `shader_ui` | no | Scaler/shader parameter UI via `marty_egui/scaler_ui` |
| `wasm_glow` | no | Preset for WASM with glow backend: `all_video_cards,sound,use_glow,use_gilrs` |
| `wasm_wgpu` | no | Preset for WASM with wgpu backend: `all_video_cards,sound,use_wgpu,use_gilrs` |

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

### Feature Flag Dependency Map

**Title: martypc_eframe Feature Flag Propagation**

```mermaid
graph TD
    ALL["all_video_cards"] --> EGA["ega"]
    ALL --> VGA["vga"]

    EGA --> CORE_EGA["marty_core/ega"]
    EGA --> FE_EGA["marty_frontend_common/ega"]
    EGA --> VR_EGA["marty_videocard_renderer/ega"]

    VGA --> CORE_VGA["marty_core/vga"]
    VGA --> FE_VGA["marty_frontend_common/vga"]
    VGA --> VR_VGA["marty_videocard_renderer/vga"]

    SOUND["sound"] --> RODIO["dep:rodio"]
    SOUND --> CORE_SOUND["marty_core/sound"]

    USE_WGPU["use_wgpu"] --> EFRAME_WGPU["eframe/wgpu"]
    USE_WGPU --> FE_WGPU["marty_frontend_common/use_wgpu"]
    USE_WGPU --> DC_WGPU["marty_display_common/use_wgpu"]
    USE_WGPU --> DM_WGPU["display_manager_eframe/use_wgpu"]

    USE_GILRS["use_gilrs"] --> GILRS_DEP["dep:gilrs"]
    USE_GILRS --> FE_GILRS["marty_frontend_common/use_gilrs"]

    DEVTOOLS["devtools"] --> EGUI_DEV["marty_egui/devtools"]

    CPU_VAL["cpu_validator"] --> CORE_VAL["marty_core/cpu_validator"]
    ARD_VAL["arduino_validator"] --> CORE_ARD["marty_core/arduino_validator"]

    WIN7["win7"] --> GILRS_XINPUT["gilrs/xinput"]
```

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

## GitHub Actions CI Workflows

Four workflow files automate building and artifact upload on every push to `main` (excluding `*.md` changes) and on pull requests.

### Workflow Summary

| File | Trigger | Runner | Toolchain | Build Command | Artifact Name |
|---|---|---|---|---|---|
| `windows.yml` | push/PR | `windows-2022` | nightly (MSYS2 MINGW64) | `cargo build --profile release-lto` | `martypc-windows-gha` |
| `windows7.yml` | push/PR | `windows-2022` | nightly 1.85.0 (MSVC) | `cargo build --profile release-lto --no-default-features --features win7,...` | `martypc-windows7-gha` |
| `linux.yml` | push/PR | `ubuntu-22.04` | nightly | `cargo build --profile release-lto` | `martypc-linux-gha` |
| `macos.yml` | push/PR | `macos-14` (ARM), `macos-13` (x86) | nightly | `cargo build --profile release-lto` | `martypc-<job>-gha<run>` |

### Platform-Specific Details

**Windows (MSYS2)** — [.github/workflows/windows.yml:1-66]()  
Uses `msys2/setup-msys2@v2` with `MINGW64`. Sets `RUSTFLAGS: -C target-feature=+crt-static` for a statically-linked binary. Rust nightly installed via `rustup-init.sh` targeting `x86_64-pc-windows-gnu`.

**Windows 7** — [.github/workflows/windows7.yml:1-60]()  
Uses the MSVC toolchain via `ilammy/msvc-dev-cmd@v1`. Downloads Rust 1.85.0 nightly as an MSI from a third-party mirror. Feature set omits `all_video_cards` and `devtools`; explicitly enables `win7` to use `gilrs/xinput` for Windows 7 controller compatibility. Also sets `RUSTFLAGS: -C target-feature=+crt-static`.

**Linux** — [.github/workflows/linux.yml:1-76]()  
Installs system dependencies via `apt`: `pkg-config libasound2-dev libudev-dev libc-dev libx11-dev libclang-dev`. Uses a `actions/cache@v4` step to cache `~/.cargo/registry`, `~/.cargo/git`, and `target/`. Packages the `install/` directory as a `.tar` to preserve file permissions.

**macOS** — [.github/workflows/macos.yml:1-96]()  
Two jobs: `macos-14` (ARM, `aarch64-apple-darwin`) and `macos-13` (x86, `x86_64-apple-darwin`). The x86 job explicitly passes `--features use_winit,use_wgpu,sound,opl` to override the default feature set. Both package output as `.tar` for the same permissions reason as Linux.

Sources: [.github/workflows/windows.yml:1-66](), [.github/workflows/windows7.yml:1-60](), [.github/workflows/linux.yml:1-76](), [.github/workflows/macos.yml:1-96]()

---

### CI Workflow Pipeline

**Title: GitHub Actions CI Build and Artifact Pipeline**

```mermaid
flowchart TD
    PUSH["push to main\nor pull_request"]

    PUSH --> WF_WIN["windows.yml\n(windows-2022, MSYS2 MINGW64)"]
    PUSH --> WF_WIN7["windows7.yml\n(windows-2022, MSVC)"]
    PUSH --> WF_LIN["linux.yml\n(ubuntu-22.04)"]
    PUSH --> WF_MAC_ARM["macos.yml\n(macos-14, ARM)"]
    PUSH --> WF_MAC_X86["macos.yml\n(macos-13, x86)"]

    WF_WIN --> BUILD_WIN["cargo build --profile release-lto\n(RUSTFLAGS: +crt-static)"]
    WF_WIN7 --> BUILD_WIN7["cargo build --profile release-lto\n--no-default-features\n--features win7,use_winit,use_wgpu,...\n(RUSTFLAGS: +crt-static)"]
    WF_LIN --> APT["apt install\npkg-config libasound2-dev\nlibudev-dev libx11-dev libclang-dev"]
    APT --> BUILD_LIN["cargo build --profile release-lto"]
    WF_MAC_ARM --> BUILD_MAC_ARM["cargo +nightly build --profile release-lto"]
    WF_MAC_X86 --> BUILD_MAC_X86["cargo +nightly build --profile release-lto\n--features use_winit,use_wgpu,sound,opl"]

    BUILD_WIN --> ART_WIN["artifact: martypc-windows-gha\n(zip)"]
    BUILD_WIN7 --> ART_WIN7["artifact: martypc-windows7-gha\n(zip)"]
    BUILD_LIN --> ART_LIN["artifact: martypc-linux-gha\n(martypc.tar)"]
    BUILD_MAC_ARM --> ART_MAC_ARM["artifact: martypc-macos-arm-gha<run>\n(martypc.tar)"]
    BUILD_MAC_X86 --> ART_MAC_X86["artifact: martypc-macos-x86-gha<run>\n(martypc.tar)"]
```

Sources: [.github/workflows/windows.yml:1-66](), [.github/workflows/windows7.yml:1-60](), [.github/workflows/linux.yml:1-76](), [.github/workflows/macos.yml:1-96]()

---

## WebAssembly Deployment Workflow

The WASM target is built with `wasm-pack` rather than directly with `cargo`. The VS Code task `rust: wasm-pack martypc player release wasm32` [.vscode/tasks.json:94-110]() runs:

```
wasm-pack build --release --target web
```

from the directory `frontends/martypc_pixels_wasm32`. This produces a `pkg/` directory containing the compiled `.wasm` file and JavaScript bindings.

The follow-up task `rust: install martypc wasm player web files` [.vscode/tasks.json:167-204]() copies the static HTML/JS shim files from `frontends/martypc_pixels_wasm32/web/` to the deployment directory specified by the `MARTYPC_WEB_DIR` environment variable. On Windows this uses `xcopy /E /Y`; on Linux/macOS it uses `cp -R`.

The `.gitignore` excludes the generated `wasm/` output directory at `frontends/martypc_web_player_wgpu/wasm/` [.gitignore:32]() and the built web binaries at `frontends/martypc_web_player_wgpu/web/bin` [.gitignore:105](), keeping generated WASM artifacts out of version control.

Sources: [.vscode/tasks.json:94-204](), [.gitignore:32-105]()

---

## Test Post-Processing: `condense.py`

The task `runCondenseScript` [.vscode/tasks.json:279-283]() invokes:

```
python ${workspaceFolder}/tests/tools/condense.py ${workspaceFolder}/tests/v1
```

This script is located at `tests/tools/condense.py`. Its purpose is to post-process CPU test output (located under `tests/v1/`) after a test generation or validation run. The script path is whitelisted in `.gitignore` [.gitignore:37]() with `!/tests/tools` to keep the tools directory present even though most test output files are excluded.

Several launch configurations reference a commented-out `"postDebugTask": "runCondenseScript"` [.vscode/launch.json:321](), indicating the script was intended to run automatically after test generation sessions.

For details on what these tests contain and how they are generated, see [3.1.3](#3.1.3) (CPU Validation and Fuzzing).

Sources: [.vscode/tasks.json:279-283](), [.gitignore:24-37](), [.vscode/launch.json:319-322]()

---

## `.gitignore` Conventions

The `.gitignore` [.gitignore:1-117]() excludes several categories relevant to development:

| Category | Patterns | Purpose |
|---|---|---|
| Build output | `/target` | Cargo build artifacts |
| VS Code state | `/.vscode/settings.json` | Per-user workspace settings; `.vscode/` dir itself is tracked |
| JetBrains state | `/.idea/shelf/`, `/.idea/workspace.xml` | Per-user IDE state |
| Config files | `marty*.toml`, `*.cfg` | User-local config variants (e.g. `martypc_ega.toml`, `martypc_gentests.toml`) |
| Test output | `/tests/v*` | Generated test vectors |
| Log/trace files | `*.log`, `*.pcm`, `*.crt` | Runtime output |
| WASM output | `frontends/martypc_web_player_wgpu/wasm/` | Generated wasm-pack output |
| ROM/media files | `/install/media/roms/*`, `/install/media/floppies/*` | Proprietary or large binary assets |
| Dev machine configs | `acid88.toml`, `s100.toml` | Incomplete machine definitions |

The `install/` directory is selectively included: most ROM and media files are excluded, but the default `martypc.toml`, bundled GLaBIOS ROMs, the BOCHS VGA BIOS, and a default VHD are explicitly allowed through negation rules.

Sources: [.gitignore:1-117]()