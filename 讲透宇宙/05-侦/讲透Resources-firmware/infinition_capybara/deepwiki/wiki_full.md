# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [index.html](index.html)
- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)
- [src/main.rs](src/main.rs)

</details>



Capybara is a bare-metal ARMv7-M emulator written entirely in Rust, designed to execute original factory firmware images for the Tamagotchi Paradise running on the Sonix SNC73410 microcontroller [README.md:24-27](). Rather than acting as a high-level game reimplementation, Capybara implements an ARMv7-M CPU core, memory bus routing, and undocumented peripheral models from direct hardware measurements [README.md:24-27](). It hosts the real firmware execution environment inside a cross-platform desktop shell driven by `egui` and `eframe` [src/main.rs:31-81]().

### High-Level Architecture

The system centers around the `Machine` struct [src/emulator/mod.rs:49-101](), which encapsulates the CPU state, memory map, peripherals, and debugging facilities. The GUI application (`TamagotchiApp`) interacts with `Machine` by stepping the emulation loop per frame, feeding input events, and rendering the emulated display buffer (`DisplayController`) [src/emulator/mod.rs:17-20]().

Title: Capybara High-Level Architecture
```mermaid
graph TD
    subcode["Code Entity Space"]
        App["TamagotchiApp (src/app.rs)"] --> Mach["Machine (src/emulator/mod.rs)"]
        Mach --> Cpu["Cpu (src/emulator/cpu/mod.rs)"]
        Mach --> Bus["MemoryBus (src/emulator/mmu/mod.rs)"]
        Mach --> Periph["Peripherals (src/emulator/peripherals/mod.rs)"]
        Bus --> Pram["Pram"]
        Bus --> Sram["InternalSram"]
        Bus --> Flash["SpiFlash"]
    end
```
Sources: [README.md:24-27](), [src/emulator/mod.rs:49-101](), [src/main.rs:31-81]()

---

## 1.1. Getting Started & Build Configuration

Building Capybara requires a standard Rust toolchain and cargo profile configurations. The build setup handles desktop window icons via `winresource`, conditional compilation flags, and native graphics backend selections (such as forcing Vulkan on Windows to ensure pixel-level transparency support in game mode) [src/main.rs:53-74](). Execution relies on providing a valid 16 MB SPI flash dump from a physical console, which Capybara decrypts automatically using a derived device key [README.md:41-47]().

For details, see [Getting Started & Build Configuration](#1.1).

Sources: [README.md:41-47](), [src/main.rs:31-81]()

---

## 1.2. Application Entry & Startup Flow

The application bootstrap sequence originates in `src/main.rs`, configuring native window viewports, icon data, and backend graphics options before transferring control to `TamagotchiApp` [src/main.rs:24-81](). Startup logic handles asset loading, tray icon integration, update checks, and initial state restoration [src/main.rs:3-14]().

For details, see [Application Entry & Startup Flow](#1.2).

Sources: [src/main.rs:3-81]()

---

# Page: Getting Started & Build Configuration

# Getting Started & Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/capybara.png](.github/capybara.png)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [assets/capybara.ico](assets/capybara.ico)
- [assets/capybara.png](assets/capybara.png)
- [assets/icone.png](assets/icone.png)
- [build.rs](build.rs)
- [index.html](index.html)

</details>



## Purpose & Scope

This page details the build configuration, dependency structure, packaging specifications, and environment initialization requirements for **Capybara**. It covers how the project is configured via `Cargo.toml` [Cargo.toml:1-81](), the build script logic in `build.rs` [build.rs:1-11](), firmware dump ingestion, key resolution workflows, and cross-platform packaging assets.

---

## 1. Firmware Dump & Storage Requirements

Capybara requires a raw 16 MB flash memory dump extracted directly from a physical Sonix SNC73410 console (Tamagotchi Paradise). The emulator does not ship with any game or firmware data [README.md:41-43]().

### Data Flow & Key Resolution Architecture

When a 16 MB encrypted firmware dump is loaded, Capybara resolves its AES decryption key by searching for a valid ARMv7-M vector table (a stack pointer in RAM followed by valid handler addresses) across candidate 32-bit device values [README.md:44-59](). Once resolved, the key is stored locally beside the dump or in designated configuration paths [README.md:60-63]().

```mermaid
graph TD
    User["User Input"] -->|Supplies 16MB Dump| Loader["FirmwareLoader"]
    Loader -->|Search 32-bit Device Value| BruteForce["AES-128-CBC Decryption Loop"]
    BruteForce -->|Vector Table Validation| VectorCheck{"Valid Stack & Handlers?"}
    VectorCheck -- Yes --> KeyFound["Device Key Resolved"]
    VectorCheck -- No --> BruteForce
    KeyFound -->|Save Key| Disk["cle-device.txt / Local Storage"]
    Disk --> Boot["Console Boot Sequence"]

    subCode["Code Entities"]
    Loader -.->|Informs| ReadME["README.md:41-65"]
    Disk -.->|Excludes via| GitIgnore[".gitignore:3-7"]
```
*Diagram 1: Firmware ingestion and key resolution data flow.*

**Sources:**
- `README.md:41-65`
- `.gitignore:3-7`

---

## 2. Cargo Build Configuration & Optimization Profiles

To maintain high execution speeds for the ARMv7-M interpretation loop, the release profile [Cargo.toml:57-60]() is heavily optimized for performance and code merging.

### Release Profile Settings

The emulator spends its execution time within core instruction decoding and memory bus functions. Cargo is configured to fuse modules using Link-Time Optimization (LTO) and a single codegen unit:

*   `lto = "fat"`: Performs aggressive cross-module optimization.
*   `codegen-units = 1`: Forces the compiler to process the entire crate as a single codegen unit, maximizing inline opportunities for instruction dispatch loops.
*   `panic = "abort"`: Eliminates stack unwinding overhead on panic.

```toml
[profile.release]
lto = "fat"
codegen-units = 1
panic = "abort"
```
*(Source: [Cargo.toml:57-60]())*

**Sources:**
- `Cargo.toml:57-60`

---

## 3. Build Script & Platform-Specific Packaging (`build.rs`)

Platform-specific resources are handled during compilation via `build.rs` [build.rs:1-11](). On Windows targets, `winresource` is invoked to embed the application icon into the executable PE header.

```mermaid
graph TD
    CargoBuild["cargo build"] --> BuildRs["build.rs"]
    BuildRs --> CheckOS{"cfg(windows)"}
    CheckOS -- Yes --> WinRes["winresource::WindowsResource"]
    WinRes --> Icon["assets/capybara.ico"]
    Icon --> PE["Embedded PE Resource"]
    CheckOS -- No --> Skip["Standard Build"]

    subCode["Code Entities"]
    BuildRs -.->|Compiles| TargetBuild["Cargo.toml:47-49"]
    Icon -.->|Sourced from| IconFile["assets/capybara.ico:1-21"]
```
*Diagram 2: Windows resource compilation pipeline.*

**Sources:**
- `build.rs:1-11`
- `Cargo.toml:47-49`
- `assets/capybara.ico:1-21`

---

## 4. Dependencies & Feature Flags

Capybara integrates UI rendering, audio synthesis, and system tray management via carefully selected crates and features in `Cargo.toml` [Cargo.toml:13-45]().

### Core Dependency Stack

*   **GUI & Rendering (`eframe`, `egui`)**: Uses the `wgpu` backend rather than `glow` to ensure proper hardware-accelerated alpha-blending and window-shaping transparency on Windows (Direct3D composition) alongside `wayland` and `x11` feature flags for Linux [Cargo.toml:10-19]().
*   **Audio (`rodio`)**: Handles buzzer and sound channel synthesis [Cargo.toml:21]() (see Section 5.4).
*   **System Integration (`tray-icon`, `directories`, `rfd`)**: Powers system tray integration, cross-platform path resolution, and native file dialogs [Cargo.toml:26-39]().
*   **Network (`ureq`)**: Minimal blocking HTTP client utilized for manual update checking [Cargo.toml:43-45]().

```mermaid
graph TD
    MainApp["capybara (main.rs)"] --> Eframe["eframe / egui (wgpu backend)"]
    MainApp --> Audio["rodio (AudioEngine)"]
    MainApp --> Tray["tray-icon"]
    MainApp --> Ureq["ureq (Update Checker)"]

    subCode["Code Entities"]
    Eframe -.->|Configured in| CargoDeps["Cargo.toml:13-19"]
    Audio -.->|Configured in| CargoAudio["Cargo.toml:21"]
    Ureq -.->|Configured in| CargoUreq["Cargo.toml:43-45"]
```
*Diagram 3: Core dependency mapping.*

**Sources:**
- `Cargo.toml:13-45`

---

## 5. Desktop Packaging & Debian Metadata

Capybara supports Debian package generation via `cargo-deb` [Cargo.toml:65-81](). The package metadata specifies dependencies, system paths, and asset installations.

### Debian Asset Mapping

The package configuration bundles the compiled binary, desktop entry file, icons, and documentation into standard FHS directories:

| Source Path | Destination Path | Permissions |
| :--- | :--- | :--- |
| `target/release/capybara` | `usr/bin/` | `755` |
| `assets/capybara.desktop` | `usr/share/applications/` | `644` |
| `assets/icone.png` | `usr/share/icons/hicolor/256x256/apps/capybara.png` | `644` |
| `README.md` | `usr/share/doc/capybara/README.md` | `644` |

*(Source: [Cargo.toml:76-81]())*

**Sources:**
- `Cargo.toml:65-81`

---

# Page: Application Entry & Startup Flow

# Application Entry & Startup Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/demarrage.rs](src/demarrage.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)
- [src/maj.rs](src/maj.rs)
- [src/touches.rs](src/touches.rs)
- [src/tray.rs](src/tray.rs)
- [src/ui/cpu_panel.rs](src/ui/cpu_panel.rs)
- [src/ui/disasm_panel.rs](src/ui/disasm_panel.rs)
- [src/ui/memory_panel.rs](src/ui/memory_panel.rs)
- [src/ui/mod.rs](src/ui/mod.rs)
- [src/ui/touches_panel.rs](src/ui/touches_panel.rs)

</details>



## Purpose and Scope
This document details the application entry point, initialization sequence, window setup, system tray integration, autostart configuration, and on-demand update checking for the Capybara emulator. It covers the bootstrapping code in `src/main.rs`, structural library exports in `lib.rs`, cross-platform session autostart routines in `demarrage.rs`, the system tray event handler in `tray.rs`, and the threaded update verifier in `maj.rs`.

Sources: `[src/main.rs:1-82]`, `[src/lib.rs:1-13]`, `[src/demarrage.rs:1-167]`, `[src/tray.rs:1-85]`, `[src/maj.rs:1-157]()`

---

## 1. Application Entry Point & Native Viewport Initialization (`src/main.rs`)

The application entry point is defined in `src/main.rs`. It sets the Windows subsystem attribute to suppress the console window in release builds `[src/main.rs:1-1]`, declares all root modules `[src/main.rs:3-14]`, embeds the window and taskbar icon directly into the binary `[src/main.rs:19-29]`, and configures the native graphical viewport via `eframe` `[src/main.rs:31-81]`.

### Window Configuration & Transparency
The `main` function initializes an `egui::ViewportBuilder` with specific default constraints:
* **Initial & Minimum Size:** Inner dimensions are set to `[560.0, 600.0]` with a minimum floor of `[300.0, 380.0]` `[src/main.rs:32-34]`.
* **Transparency & Decorations:** Transparency is requested at creation time (`with_transparent(true)`) alongside disabled decorations (`with_decorations(false)`) `[src/main.rs:35-44]`. This configuration allows the game shell rendering mode to display without an opaque window background under supported window compositors.

### Windows Vulkan Backend Probe
On Windows targets, standard DX12 swapchains on ordinary windows often restrict pixel composition modes to fully opaque, causing transparent viewports to render inside an unwanted black bounding box. To bypass this, `src/main.rs` probes for Vulkan adapter availability and forces `wgpu` to use the `VULKAN` backend if present `[src/main.rs:53-74]`:

```rust
#[cfg(target_os = "windows")]
{
    use eframe::wgpu;
    let sonde = wgpu::Instance::new(wgpu::InstanceDescriptor {
        backends: wgpu::Backends::VULKAN,
        ..Default::default()
    });
    if !sonde.enumerate_adapters(wgpu::Backends::VULKAN).is_empty() {
        native_options.wgpu_options.supported_backends = wgpu::Backends::VULKAN;
    }
}
```

Finally, `eframe::run_native` is invoked with a closure that instantiates the main application state machine, `TamagotchiApp` `[src/main.rs:76-80]`.

```mermaid
graph TD
    A["main()"] --> B["ViewportBuilder::default()"]
    B --> C["icone() -> Option<egui::IconData>"]
    C --> D{"target_os == windows?"}
    D -- Yes --> E["Probe Vulkan Adapters"]
    E --> F["Set wgpu_options to VULKAN"]
    D -- No --> G["Default native_options"]
    F --> H["eframe::run_native"]
    G --> H
    H --> I["TamagotchiApp::new(cc)"]

    subtitles["Startup Initialization Flow"]
```
Sources: `[src/main.rs:1-81]()`

---

## 2. Library Module Organization (`src/lib.rs`)

The library root `src/lib.rs` publicly exposes the internal subsystem modules used by both the standalone binary (`src/main.rs`) and integration test harnesses `[src/lib.rs:1-12]`:

| Module | Purpose & Associated File |
| :--- | :--- |
| `app` | Main application state machine (`TamagotchiApp`) |
| `audio` | Audio synthesis and buzzer emulation (`src/audio.rs`) |
| `demarrage` | Session autostart configuration (`src/demarrage.rs`) |
| `emulator` | ARMv7-M CPU, MMU, memory bus, and peripherals |
| `gui` | Graphical widgets and layout components |
| `hw_bridge` | Hardware bridge and serial links (`src/hw_bridge.rs`) |
| `i18n` | Localization dictionaries (English / French) (`src/i18n.rs`) |
| `maj` | On-demand version checking (`src/maj.rs`) |
| `touches` | Keyboard binding map and mouse mapping (`src/touches.rs`) |
| `tray` | System tray icon and notification menu (`src/tray.rs`) |
| `ui` | Debug inspection panels (CPU, disasm, memory, console) (`src/ui/mod.rs`) |
| `web` | Local HTTP server for state sharing (`src/web.rs`) |

Sources: `[src/lib.rs:1-12]()`

---

## 3. Cross-Platform Autostart Configuration (`src/demarrage.rs`)

The `demarrage` module handles persistent automatic launch of Capybara upon user session login across different operating systems without requiring external crate dependencies `[src/demarrage.rs:1-11]`.

### Platform-Specific Implementations
* **Windows (`src/demarrage.rs:20-60`):** Interacts with the Windows Registry under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` using the system utility `reg.exe` with execution flags (`SANS_FENETRE = 0x0800_0000`) to prevent console flash windows `[src/demarrage.rs:27-36]`.
* **macOS (`src/demarrage.rs:62-107`):** Generates and manages a `com.infinition.capybara.plist` XML launch agent file inside `~/Library/LaunchAgents/` with `<key>RunAtLoad</key><true/>` `[src/demarrage.rs:67-106]`.
* **Linux / Unix (`src/demarrage.rs:109-146`):** Follows the XDG Desktop Entry specification by writing a `capybara.desktop` configuration file into `$XDG_CONFIG_HOME/autostart/` or `~/.config/autostart/` `[src/demarrage.rs:115-120]`.

Sources: `[src/demarrage.rs:1-166]()`

---

## 4. System Tray Integration (`src/tray.rs`)

The `tray` module initializes a system notification area icon and a context menu containing options to show, minimize, or quit the application `[src/tray.rs:1-85]`.

### Event Loop and Thread Synchronization
Because window visibility toggling requires explicit thread waking (especially when the window is hidden and desktop compositors suspend redraws), `Tray::new` registers a menu event handler that stores an atomic action identifier (`AtomicU8`) and triggers an explicit egui repaint request `[src/tray.rs:39-62]`:

```rust
MenuEvent::set_event_handler(Some(move |evenement: MenuEvent| {
    let valeur = if evenement.id == afficher_id {
        1
    } else if evenement.id == reduire_id {
        2
    } else if evenement.id == quitter_id {
        3
    } else {
        0
    };
    if valeur != 0 {
        action_evenement.store(valeur, Ordering::Release);
        contexte.request_repaint();
    }
}));
```

The consumer queries pending actions via `Tray::action`, which swaps the atomic value and maps it to the `ActionTray` enum (`Afficher`, `Reduire`, `Quitter`) `[src/tray.rs:77-84]`.

Sources: `[src/tray.rs:1-85]()`

---

## 5. On-Demand Update Checking (`src/maj.rs`)

Capybara does not execute automatic network requests on startup; version verification is strictly on-demand, initiated by user interaction `[src/maj.rs:1-7]`.

### Threaded Query Architecture
When verification is requested via `Maj::verifier`, the system spawns a dedicated background thread to prevent slow or blocked network connections from freezing the graphical interface `[src/maj.rs:8-11, 64-81]`:

```mermaid
graph TD
    A["Maj::verifier()"] --> B{"State == EnCours?"}
    B -- Yes --> C["Return Early"]
    B -- No --> D["Set State = EtatMaj::EnCours"]
    D --> E["std::thread::spawn"]
    E --> F["interroger() via ureq"]
    F --> G["GET https://api.github.com/.../releases/latest"]
    G --> H{"Response OK?"}
    H -- Yes --> I["Parse JSON tag_name"]
    H -- No --> J["EtatMaj::Echec"]
    I --> K["plus_recente(marque, version_installee)"]
    K -- True --> L["EtatMaj::Disponible"]
    K -- False --> M["EtatMaj::AJour"]
    L --> N["Update Shared Mutex Arc<Mutex<EtatMaj>>"]
    M --> N
    J --> N

    subtitles["Update Verification Background Flow"]
```

### Version Parsing (`numeros`)
Version strings prefixed with `v` or `V` (e.g., `v1.5.0`) and pre-release identifiers separated by hyphens or plus signs are parsed into a three-element integer array `[u32; 3]` via `numeros()` for strict semantic comparisons `[src/maj.rs:120-136]`.

Sources: `[src/maj.rs:1-157]()`

---

# Page: Emulation Core

# Emulation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)

</details>



The Emulation Core is the heart of the `capybara` emulator, responsible for executing the Tamagotchi Paradise firmware on a simulated Sonix SNC73410 microcontroller [src/emulator/mod.rs:1-12](). It integrates the ARMv7-M CPU, the system memory bus, mapped peripherals, and the machine runtime loop that orchestrates frames, breakpoints, and state snapshots. 

As a parent page, this section provides a high-level architectural overview. For deep technical details, refer to the individual child pages linked below.

---

## 2.1 Machine Runtime Loop

The machine runtime loop drives execution frame-by-frame, managing instruction budgets (`instructions_per_frame`), breakpoints, and console debugging intercepts [src/emulator/mod.rs:49-61](). It also tracks diagnostic states such as serial link rejections (`TraceRefus`) and audio voice tables across different hardware editions [src/emulator/mod.rs:35-101]().

For details, see [Machine Runtime Loop](#2.1).

```mermaid
graph TD
    A["Machine Loop Entry"] --> B["Machine::new() [src/emulator/mod.rs:110-142]"]
    B --> C["Cpu::reset() [src/emulator/cpu.rs]"]
    C --> D["run_frame / step execution"]
    D --> E{StopReason / Breakpoint}
    E -->|Hit| F["Halted / StopState"]
    E -->|Continue| D

    sub: Machine Structure
    classDef default stroke:#000,fill:#fff;
    class Machine,Cpu,MemoryBus,Peripherals default;
```
*Sources: [src/emulator/mod.rs:49-142]()*

---

## 2.2 CPU Core

The CPU core provides a cycle-accurate or step-accurate emulation of the ARM Cortex-M3 architecture. It manages core registers, execution modes, the instruction decode pipeline for Thumb-16 and Thumb-32 instruction sets, and exception processing via the Nested Vectored Interrupt Controller (NVIC).

For details, see [CPU Core](#2.2).

```mermaid
graph LR
    CPU["Cpu [src/emulator/cpu.rs]"] --> REGS["Registers [src/emulator/cpu/registers.rs]"]
    CPU --> NVIC["Nvic [src/emulator/cpu/nvic.rs]"]
    CPU --> DEC["Disassembler / Decoders [src/emulator/cpu/decoder.rs]"]
    
    sub: CPU Code Mapping
    classDef default stroke:#000,fill:#fff;
    class CPU,REGS,NVIC,DEC default;
```
*Sources: [src/emulator/mod.rs:13](), [src/emulator/etat.rs:28-29]*

---

## 2.3 Memory Map & MMU

The memory management unit and bus router (`MemoryBus`) coordinate memory accesses across internal SRAM, PRAM, boot ROM, SPI flash, and memory-mapped registers (MMIO). It supports XIP (Execute-in-Place) windows, bit-banding regions, and dirty-page tracking for incremental state saving.

For details, see [Memory Map & MMU](#2.3).

```mermaid
graph TD
    BUS["MemoryBus [src/emulator/mmu/bus.rs]"] --> PRAM["Pram [src/emulator/mmu/pram.rs]"]
    BUS --> SRAM["InternalSram [src/emulator/mmu/sram.rs]"]
    BUS --> FLASH["SpiFlash [src/emulator/mmu/flash.rs]"]
    BUS --> MMIO["MmioTrace / Peripherals"]

    sub: MMU Entities
    classDef default stroke:#000,fill:#fff;
    class BUS,PRAM,SRAM,FLASH,MMIO default;
```
*Sources: [src/emulator/mod.rs:16](), [src/emulator/etat.rs:24-27]*

---

## 2.4 Firmware Loading & Decryption

The firmware loader handles unpacking, device key resolution, and AES decryption of encrypted firmware images for the Sonix SNC73410. It parses load tables, sets up boot information blocks, and configures the initial XIP layout in SPI flash.

For details, see [Firmware Loading & Decryption](#2.4).

```mermaid
graph TD
    LOADER["FirmwareLoader [src/emulator/loader.rs]"] --> AES["aes::decrypt [src/emulator/aes.rs]"]
    LOADER --> BUS_SETUP["MemoryBus Initialization"]
    LOADER --> REPORT["LoadReport & LoadedRegion"]

    sub: Loader Code Mapping
    classDef default stroke:#000,fill:#fff;
    class LOADER,AES,BUS_SETUP,REPORT default;
```
*Sources: [src/emulator/mod.rs:1,5,15]*

---

# Page: Machine Runtime Loop

# Machine Runtime Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/edition.rs](src/emulator/edition.rs)
- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)

</details>



## Purpose and Scope

This page documents the `Machine` runtime loop, which serves as the top-level orchestration structure for the Capybara ARMv7-M emulator [src/emulator/mod.rs:49-101](). It covers the primary execution driver (`Machine`), instruction stepping and frame execution budgets, breakpoint handling, console logging intercepts, deep sleep/halt management, edition-specific resource handling (`Edition`), and dynamic audio voice address tracking.

Sources: [src/emulator/mod.rs:49-101]()

---

## The `Machine` Struct and Central State

The core execution environment is encapsulated within the `Machine` struct [src/emulator/mod.rs:49-101](). It unifies the Cortex-M3 CPU core (`Cpu`), the system memory bus (`MemoryBus`), and all mapped hardware peripherals (`Peripherals`).

```mermaid
graph TD
    subgraph "Machine Struct"
        A["Cpu"] --> B["Registers & Nvic"]
        C["MemoryBus"] --> D["Pram, Sram, Flash"]
        E["Peripherals"] --> F["Display, Uart, Timers"]
        G["RuntimeConfig"] --> H["breakpoints, instructions_per_frame"]
        I["DebugHooks"] --> J["console, trace_refus, voix"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: `Machine` data composition mapping core execution components.*

Sources: [src/emulator/mod.rs:49-101]()

### Key Fields of `Machine`
- `cpu`: The Cortex-M3 processor model responsible for executing instructions and handling exceptions [src/emulator/mod.rs:50]().
- `bus`: The system memory router managing PRAM, SRAM, SPI Flash, and memory-mapped IO (MMIO) [src/emulator/mod.rs:51]().
- `periph`: The collection of simulated peripherals including the display controller, GPIO, and timers [src/emulator/mod.rs:52]().
- `breakpoints`: A set of instruction addresses (`HashSet<u32>`) that halt execution when reached [src/emulator/mod.rs:53]().
- `console`: An intercepted string buffer capturing firmware debug messages without routing through full UART emulation [src/emulator/mod.rs:58-61]().
- `voix`: A vector of dynamically discovered memory addresses pointing to audio voice tables, varying by hardware edition [src/emulator/mod.rs:92-100]().

Sources: [src/emulator/mod.rs:49-101]()

---

## Execution Control: `run_frame` and Stepping

The emulator advances time in discrete frames, governed by a fixed instruction budget per frame (`instructions_per_frame`, defaulting to `20,000`) [src/emulator/mod.rs:125](). Each frame runs a loop that steps the CPU forward until either the instruction budget is exhausted, a breakpoint is hit, or the execution is halted [src/emulator/mod.rs:27-32]().

```mermaid
graph TD
    Start["Machine::run_frame"] --> CheckRunning{"is_running?"}
    CheckRunning -- No --> Return["Exit Frame"]
    CheckRunning -- Yes --> StepLoop["Cpu::step"]
    StepLoop --> CheckBP{"Breakpoint Hit?"}
    CheckBP -- Yes --> Halt["Set StopReason::Breakpoint"]
    CheckBP -- No --> CheckBudget{"Budget Exhausted?"}
    CheckBudget -- No --> StepLoop
    CheckBudget -- Yes --> Return

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution flow during a single emulator frame step.*

Sources: [src/emulator/mod.rs:49-125]()

---

## Breakpoints and Console Intercepts

### Breakpoints
The `Machine` evaluates active instruction addresses against `breakpoints: HashSet<u32>` prior to executing each instruction [src/emulator/mod.rs:53](). When an address match occurs, execution ceases and populates `last_stop` with `StopReason::Breakpoint(u32)` [src/emulator/mod.rs:28, 66]().

### Console Intercepts
To capture diagnostic output without full serial port simulation overhead, the runtime intercepts the firmware's `printf`-style formatting loop [src/emulator/mod.rs:56-61](). Specifically, instruction `0x00001070` invokes output routines where character parameters passed in register `r0` are appended directly to the `console` string buffer [src/emulator/mod.rs:57-61]().

Additionally, `trace_refus` records register context, return addresses (`retours`), and the execution path (`chemin`) when the Tamagotchi console rejects network or serial packets [src/emulator/mod.rs:34-47, 70]().

Sources: [src/emulator/mod.rs:25-70]()

---

## Deep Sleep and State Management

When the guest firmware enters low-power modes (PMU deep sleep), execution halts (`is_halted`) until an interrupt wakes the core via the Nested Vectored Interrupt Controller (NVIC) [src/emulator/etat.rs:30](). 

State persistence and rollback are managed via incremental snapshots (`Instantane`) [src/emulator/etat.rs:19-41]() and the rolling history buffer (`Historique`) [src/emulator/etat.rs:148-155](). Flash modifications are tracked page-by-page (`PAGE_FLASH = 0x1000`) to avoid copying the entire 16 MB flash ROM on every instant state save [src/emulator/etat.rs:16-53]().

Sources: [src/emulator/etat.rs:1-155]()

---

## Editions and Resource Mapping

The Tamagotchi Paradise codebase supports five distinct device editions sharing the same SNC73410 SoC and decryption keys [src/emulator/edition.rs:1-6]():

```mermaid
graph TD
    FirmwareDump["Firmware File Path"] --> EditionCheck["Edition::depuis_le_nom"]
    EditionCheck --> E1["Edition::Earth"]
    EditionCheck --> E2["Edition::Water"]
    EditionCheck --> E3["Edition::Sky"]
    EditionCheck --> E4["Edition::Land"]
    EditionCheck --> E5["Edition::JadeForest"]
    EditionCheck --> E6["Edition::Inconnue"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Edition detection flow from file paths to `Edition` variants.*

The `Edition` enum defines the skin and resource set utilized by the UI shell [src/emulator/edition.rs:13-23](). Because editions share base firmware images, asset offsets and biometric tables are resolved dynamically using `Edition::depuis_le_nom` [src/emulator/edition.rs:30-48]().

Sources: [src/emulator/edition.rs:1-60]()

---

## Audio Voice Tracking

Voice tracking relies on identifying dynamic memory addresses (`voix`) rather than hardcoded offsets, which vary across editions (e.g., `0x1801C820` on the Water edition, offset further on Jade Forest) [src/emulator/mod.rs:90-100](). Storing exact target addresses in the `voix` vector prevents missed lookups and ensures correct synthesis tracking for each edition [src/emulator/mod.rs:98-100]().

Sources: [src/emulator/mod.rs:90-100]()

---

# Page: CPU Core

# CPU Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/horloge_probe.rs](examples/horloge_probe.rs)
- [src/emulator/cpu/mod.rs](src/emulator/cpu/mod.rs)
- [src/emulator/cpu/registers.rs](src/emulator/cpu/registers.rs)

</details>



## Purpose and Scope

The `Cpu` module implements the ARMv7-M (Cortex-M3) execution environment for the Capybara emulator, targeting the Sonix SNC73410 firmware. It manages core registers, execution modes, cycle tracking, and the main step pipeline that fetches and dispatches instructions. It coordinates closely with the Nested Vectored Interrupt Controller (`Nvic`) and the memory bus (`MemoryBus`) to execute firmware code, handle exceptions, and pace peripheral updates.

For detailed instruction decoding tables and helpers, see [Thumb-16 and Thumb-32 Decoders](#2.2.1). For interrupt handling, SysTick, and exception stacking, see [Interrupts & Exceptions (NVIC)](#2.2.2).

Sources: `[src/emulator/cpu/mod.rs:1-30]`, `[src/emulator/cpu/registers.rs:1-47]()`

---

## CPU Step Pipeline & Execution Flow

The core execution loop is driven by `Cpu::step`, which executes a single instruction or handles pending exception entry/return boundaries [src/emulator/cpu/mod.rs:64-178](). 

```mermaid
graph TD
    subgraph "Execution Pipeline"
        A["Cpu::step"] --> B{"Is Halted or PC Invalid?"}
        B -->|Yes| C["Return StepResult::Halt"]
        B -->|No| D{"Pending Exception & Thread Mode?"}
        D -->|Yes| E["enter_exception()"]
        D -->|No| F["MemoryBus::fetch_pair()"]
        F --> G{"Instruction Length Check"}
        G -->|Thumb-32| H["Thumb32::execute()"]
        G -->|Thumb-16| I["Thumb16::execute()"]
        H --> J["Update Cycles & Peripherals"]
        I --> J
    end
```

The step sequence proceeds through several distinct phases:
1. **State & Exception Checks**: Verifies if the core is halted, inspects special link register return values (`0xFFFF_FFF0+`), and services pending high-priority interrupts or SysTick exceptions when running in `Mode::Thread` [src/emulator/cpu/mod.rs:74-103]().
2. **Instruction Fetch**: Retrieves instructions from memory via `MemoryBus::fetch_pair` (optimized for PRAM and XIP windows) with a fallback to `read_u16` [src/emulator/cpu/mod.rs:106-124]().
3. **IT Block Evaluation**: If executing inside an If-Then block (`itstate`), the condition flags are evaluated against the current APSR state, advancing the IT mask [src/emulator/cpu/mod.rs:135-146]().
4. **Instruction Dispatch**: Dispatches to either `Thumb16::execute` or `Thumb32::execute` [src/emulator/cpu/mod.rs:148-152]().
5. **Cycle Accounting & Peripherals**: Accumulates executed cycles (`cycles_en_attente`) and periodically triggers peripheral updates once `GRAIN_PERIPHERIQUES` thresholds are reached [src/emulator/cpu/mod.rs:154-171]().

Sources: `[src/emulator/cpu/mod.rs:64-178]()`

---

## Registers and Execution Modes

Processor state is encapsulated in the `Registers` struct [src/emulator/cpu/registers.rs:13-28](). It provides accessor and mutator methods for general-purpose registers, stack pointers, and status flags [src/emulator/cpu/registers.rs:50-149]().

```mermaid
graph TD
    subgraph "Register File Entity"
        R["Registers"] --> R0["r[0..12] General Purpose"]
        R --> MSP["msp Main Stack Pointer"]
        R --> PSP["psp Process Stack Pointer"]
        R --> LR["lr Link / EXC_RETURN"]
        R --> PC["pc Program Counter"]
        R --> XPSR["xpsr Status & APSR Flags"]
        R --> CTRL["control & itstate Execution State"]
    end
```

Key features of the register model include:
- **Dual Stack Pointers**: Maintains separate `msp` (Main Stack Pointer) and `psp` (Process Stack Pointer), selected dynamically based on execution mode and control register bits (`control & 0x02`) [src/emulator/cpu/registers.rs:50-68]().
- **Execution Modes**: Supports `Mode::Thread` and `Mode::Handler` (entered upon exception processing) [src/emulator/cpu/registers.rs:2-5]().
- **PSR Flags**: Encodes Negative (`N`), Zero (`Z`), Carry (`C`), and Overflow (`V`) condition flags within `xpsr` [src/emulator/cpu/registers.rs:96-148]().
- **IT State**: Tracks conditional execution state via `itstate`, where bits `[7:4]` hold the current condition and bits `[3:0]` hold the block mask [src/emulator/cpu/registers.rs:25-26]().

Sources: `[src/emulator/cpu/registers.rs:1-149]()`

---

## Sub-Components and Child Pages

- **Thumb-16 and Thumb-32 Decoders (Section 2.2.1)**: Instruction dispatch tables, arithmetic helpers, bitfield operations, IT block advancement, and the built-in disassembler. For details, see [Thumb-16 and Thumb-32 Decoders](#2.2.1).
- **Interrupts & Exceptions (NVIC) (Section 2.2.2)**: NVIC priority resolution, SysTick timer integration, hardware exception stacking, `EXC_RETURN` handling, and `ITSTATE` preservation. For details, see [Interrupts & Exceptions (NVIC)](#2.2.2).

Sources: `[src/emulator/cpu/mod.rs:1-12]()`

---

# Page: Thumb-16 and Thumb-32 Decoders

# Thumb-16 and Thumb-32 Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mix_probe.rs](examples/mix_probe.rs)
- [src/emulator/cpu/disasm.rs](src/emulator/cpu/disasm.rs)
- [src/emulator/cpu/thumb16.rs](src/emulator/cpu/thumb16.rs)
- [src/emulator/cpu/thumb32.rs](src/emulator/cpu/thumb32.rs)
- [src/emulator/loader.rs](src/emulator/loader.rs)

</details>



This page details the instruction decoding and execution infrastructure for Thumb-16 and Thumb-32 instruction sets within Capybara's ARMv7-M (Cortex-M3) CPU core. It covers the high-performance dispatch tables, arithmetic helpers, IT block state tracking, bitfield operations, and the built-in disassembler.

---

## 1. Instruction Dispatch Architecture

The execution pipeline routes incoming instructions through two primary decoder structs: `Thumb16` and `Thumb32`. Instruction fetching starts by reading a 16-bit halfword via the memory bus. Based on the opcode bit patterns, the engine determines whether the instruction is a standard 16-bit instruction or the prefix of a 32-bit Thumb-2 instruction.

The `Thumb16::execute` function inspects the upper nibble (`w >> 12`) to form an efficient jump table for 16-bit instructions [src/emulator/cpu/thumb16.rs:30-140](). Similarly, `Thumb32::execute` inspects the upper byte of the first halfword (`w1 >> 8`) to dispatch 32-bit instructions such as long data transfers, multiple accesses, and data processing extensions [src/emulator/cpu/thumb32.rs:24-29]().

```mermaid
graph TD
    Fetch["BusReadU16"] --> CheckWidth{"Is32Bit?"}
    CheckWidth -- "No (Thumb-16)" --> T16["Thumb16::execute"]
    CheckWidth -- "Yes (Thumb-32)" --> T32["Thumb32::execute"]
    
    T16 --> T16Nibble["InspectUpperNibble w >> 12"]
    T16Nibble --> T16Decoders["exec_decalage / exec_alu / exec_ldr_str_imm"]
    
    T32 --> T32Byte["InspectUpperByte w1 >> 8"]
    T32Byte --> T32Decoders["exec_transfert / exec_acces_multiple / exec_donnees"]

    style Fetch fill:none,stroke:#000,stroke-width:1px
    style T16 fill:none,stroke:#000,stroke-width:1px
    style T32 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Instruction dispatch flow mapping architectural routing to code entities.*

Sources: `src/emulator/cpu/thumb16.rs:17-140` [src/emulator/cpu/thumb16.rs:17-140](), `src/emulator/cpu/thumb32.rs:10-30` [src/emulator/cpu/thumb32.rs:10-30]()

---

## 2. Arithmetic Helpers and Flag Calculations

Arithmetic operations update the ARM architectural flags stored in `Registers` (Negative, Zero, Carry, Overflow). Operations like additions, subtractions, and comparisons delegate to helper functions that calculate the exact carry and overflow bits required by the ARMv7-M specification.

For example, `add_with_carry` computes the sum alongside carry-out and overflow conditions, ensuring correct arithmetic status updates across shifts and immediate offsets [src/emulator/cpu/thumb32.rs:1-155](). Shift operations within `Thumb16::exec_decalage` handle `LSL`, `LSR`, `ASR`, and `ROR`, capturing the last shifted-out bit into the Carry flag (`regs.set_flag_c`) [src/emulator/cpu/thumb16.rs:143-172]().

Sources: `src/emulator/cpu/thumb16.rs:143-172` [src/emulator/cpu/thumb16.rs:143-172](), `src/emulator/cpu/thumb32.rs:1-155` [src/emulator/cpu/thumb32.rs:1-155]()

---

## 3. If-Then (IT) Block Handling

The ARMv7-M architecture supports conditional execution of up to four consecutive instructions via IT blocks. Capybara tracks this state using the `regs.itstate` bitfield [src/emulator/cpu/thumb16.rs:91-99]().

When an `IT` instruction (`0xBF00` mask prefix) is encountered in `Thumb16::execute`, the mask and condition fields are written directly to `regs.itstate` [src/emulator/cpu/thumb16.rs:91-99](). During instruction step execution, conditional evaluation checks whether the current instruction should execute or be skipped based on the active IT state.

Sources: `src/emulator/cpu/thumb16.rs:90-105` [src/emulator/cpu/thumb16.rs:90-105]()

---

## 4. Bitfield Operations and Data Processing

Data processing instructions span both 16-bit and 32-bit decoders. Thumb-32 introduces advanced bitfield manipulation, bit-band aliases, 16-bit immediate loads (`MOVW`/`MOVT`), and saturated arithmetic.

```mermaid
graph TD
    Subsystem["DataProcessingOps"] --> MovtMovw["MOVW / MOVT (src/emulator/cpu/thumb32.rs)"]
    Subsystem --> AddSubW["ADDW / SUBW 12-bit Immediates (src/emulator/cpu/thumb32.rs)"]
    Subsystem --> Multiply["Short & Long Multiplies (src/emulator/cpu/thumb32.rs)"]
    Subsystem --> Shifts["Register Shifts & Bitfields (src/emulator/cpu/thumb16.rs)"]

    style Subsystem fill:none,stroke:#000,stroke-width:1px
    style MovtMovw fill:none,stroke:#000,stroke-width:1px
    style AddSubW fill:none,stroke:#000,stroke-width:1px
    style Multiply fill:none,stroke:#000,stroke-width:1px
    style Shifts fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data processing operation routing inside Capybara's CPU core.*

`MOVW` and `MOVT` parse 16-bit immediates divided across two halfwords (`w1` and `w2`), updating either the lower or upper half of the destination register `rd` [src/emulator/cpu/thumb32.rs:95-112](). Immediate `ADDW` and `SUBW` instructions support 12-bit offsets, including PC-relative `ADR` pseudo-instructions when `rn == 0xF` [src/emulator/cpu/thumb32.rs:126-142]().

Sources: `src/emulator/cpu/thumb16.rs:143-172` [src/emulator/cpu/thumb16.rs:143-172](), `src/emulator/cpu/thumb32.rs:95-155` [src/emulator/cpu/thumb32.rs:95-155]()

---

## 5. Disassembler Implementation

The debugging and inspection views rely on the `Disassembler` structure defined in `src/emulator/cpu/disasm.rs` [src/emulator/cpu/disasm.rs:10-54](). It converts raw halfword slices into structured `DisassembledInst` objects containing addresses, raw bytes, mnemonics, operands, and width flags [src/emulator/cpu/disasm.rs:1-8]().

The top-level `Disassembler::disassemble` function inspects the first halfword to distinguish between 16-bit and 32-bit formats, dispatching to `disasm_thumb16` or `disasm_thumb32` accordingly [src/emulator/cpu/disasm.rs:13-54](). Common instructions such as `PUSH`, `POP`, `LDR`, conditional branches, and unconditioned jumps are formatted into human-readable assembly strings for the inspection UI.

Sources: `src/emulator/cpu/disasm.rs:1-187` [src/emulator/cpu/disasm.rs:1-187]()

---

# Page: Interrupts & Exceptions (NVIC)

# Interrupts & Exceptions (NVIC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clock_probe.rs](examples/clock_probe.rs)
- [examples/horloge_probe.rs](examples/horloge_probe.rs)
- [examples/irq_probe.rs](examples/irq_probe.rs)
- [src/emulator/cpu/mod.rs](src/emulator/cpu/mod.rs)
- [src/emulator/cpu/nvic.rs](src/emulator/cpu/nvic.rs)
- [src/emulator/peripherals/snsys.rs](src/emulator/peripherals/snsys.rs)

</details>



This page details the implementation of the ARMv7-M Nested Vectored Interrupt Controller (NVIC), SysTick timer, exception stacking, return behavior (`EXC_RETURN`), and IT block state preservation within the Capybara emulator.

---

## 1. NVIC Architecture & Register Model

The Nested Vectored Interrupt Controller is modeled by the `Nvic` struct defined in `[src/emulator/cpu/nvic.rs:1-23]()`. It manages external interrupt enable and pending states through bit-array registers, the Vector Table Offset Register (`vtor`), and the SysTick countdown timer.

To avoid performance degradation from checking pending bits before every instruction, `Nvic` utilizes an `en_attente` optimization flag [src/emulator/cpu/nvic.rs:15-23](). When no interrupts or system ticks are pending, the CPU bypasses pending queue scans entirely.

### Core Register Mapping

`Nvic` exposes memory-mapped register access via `read_reg` and `write_reg` [src/emulator/cpu/nvic.rs:43-86]():
- **ISER / ICER (`0xE000_E100`..`0xE000_E19C`)**: Interrupt Set-Enable and Clear-Enable arrays (`iser: [u32; 8]`) [src/emulator/cpu/nvic.rs:3-4]().
- **ISPR / ICPR (`0xE000_E200`..`0xE000_E29C`)**: Interrupt Set-Pending and Clear-Pending arrays (`ispr: [u32; 8]`, `icpr: [u32; 8]`) [src/emulator/cpu/nvic.rs:5-6]().
- **VTOR (`0xE000_ED08`)**: Vector Table Offset Register (`vtor`), dictating the base address of the vector table [src/emulator/cpu/nvic.rs:10]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        N["Nvic struct\n[src/emulator/cpu/nvic.rs:1-23]()"]
        CPU["Cpu struct\n[src/emulator/cpu/mod.rs:16-30]()"]
        Step["Cpu::step\n[src/emulator/cpu/mod.rs:64-103]()"]
        Req["Nvic::request_irq\n[src/emulator/cpu/nvic.rs:113-120]()"]
        Get["Nvic::get_highest_pending_irq\n[src/emulator/cpu/nvic.rs:122-131]()"]
    end

    subnl["Natural Language Space"]
        Triggers["External Hardware Peripherals / DMA"] -->|Calls| Req
        Req -->|Sets en_attente = true| N
        CPU -->|Checks en_attente in Thread mode| Step
        Step -->|Finds highest priority via| Get
    end

    Req --- N
    Get --- N
    Step --- CPU
```
*Figure 1: Natural Language to Code Entity mapping for NVIC interrupt request and polling flows.*

Sources: `[src/emulator/cpu/nvic.rs:1-140]()`, `[src/emulator/cpu/mod.rs:16-103]()`

---

## 2. SysTick Timer Integration

SysTick is system exception number 15, bypassing the external `ISER` enable blocks [src/emulator/cpu/nvic.rs:11-14, 88-89](). It is controlled entirely by `SYST_CSR`, `SYST_RVR`, and `SYST_CVR` [src/emulator/cpu/nvic.rs:7-9]().

### Ticking Logic

The method `Nvic::tick_systick` advances the current value register (`syst_cvr`) by the elapsed CPU cycle count [src/emulator/cpu/nvic.rs:91-111]():
- If `syst_cvr` drops to zero or below, it reloads from `syst_rvr` and sets the `COUNTFLAG` bit (`1 << 16`) in `syst_csr` [src/emulator/cpu/nvic.rs:97-99]().
- If `TICKINT` (`1 << 1`]`) is enabled, `systick_pending` and `en_attente` are set to `true`, signaling the CPU pipeline [src/emulator/cpu/nvic.rs:100-105]().

Sources: `[src/emulator/cpu/nvic.rs:7-14](), [src/emulator/cpu/nvic.rs:91-111]()`

---

## 3. Exception Lifecycle, Stacking, and Preemption

Exceptions are polled within `Cpu::step` prior to executing the next instruction [src/emulator/cpu/mod.rs:64-103](). 

### Dispatch Conditions

To prevent unbounded stack growth without a fully prioritized nesting scheduler, exception entry is restricted [src/emulator/cpu/mod.rs:87-90]():
1. `self.nvic.en_attente` must be asserted [src/emulator/cpu/mod.rs:90]().
2. The CPU must be operating in `Mode::Thread` [src/emulator/cpu/mod.rs:90]().
3. `primask` must be `0` (interrupts globally enabled) [src/emulator/cpu/mod.rs:90]().

If these conditions hold, the core checks SysTick first (`self.nvic.systick_pending`), followed by external interrupts via `get_highest_pending_irq()` [src/emulator/cpu/mod.rs:91-99]().

```mermaid
graph TD
    Start["Cpu::step"] --> CheckHalt["Is Halted?"]
    CheckHalt -->|No| CheckReturn["Is PC >= 0xFFFF_FFF0?"]
    CheckReturn -->|Yes| ExecReturn["exception_return()"]
    CheckReturn -->|No| CheckPending["nvic.en_attente && Mode::Thread && primask == 0"]
    CheckPending -->|Yes| CheckSysTick["systick_pending?"]
    CheckSysTick -->|Yes| EnterSysTick["enter_exception(SYSTICK)"]
    CheckSysTick -->|No| CheckIRQ["get_highest_pending_irq()"]
    CheckIRQ -->|Some(irq)| EnterIRQ["enter_exception(irq + 16)"]
    CheckPending -->|No| FetchInst["Fetch and Execute Instruction"]
    CheckIRQ -->|None| ClearAttente["nvic.en_attente = false"]
    ClearAttente --> FetchInst
```
*Figure 2: Exception evaluation and dispatch pipeline inside `Cpu::step`.*

Sources: `[src/emulator/cpu/mod.rs:64-103](), [src/emulator/cpu/nvic.rs:122-131]()`

---

## 4. Exception Return and `EXC_RETURN` Handling

When an exception handler finishes, the program counter (`pc`) is loaded with an `EXC_RETURN` magic value in the range `0xFFFF_FFF0` to `0xFFFF_FFFF`.

### Return Execution

In `Cpu::step`, if `pc >= 0xFFFF_FFF0` while the CPU is in `Mode::Handler`, `exception_return` is invoked rather than fetching a standard instruction [src/emulator/cpu/mod.rs:74-81]():
- The processor restores registers and stack pointers (`MSP`/`PSP`) from the stacking frame.
- Processor mode transitions back from `Mode::Handler` to `Mode::Thread`.

Sources: `[src/emulator/cpu/mod.rs:74-81]()`

---

## 5. IT Block State (`ITSTATE`) Preservation

ARMv7-M supports IT (If-Then) blocks for conditional execution of up to four consecutive Thumb instructions.

### State Advancement

The 8-bit `itstate` register tracks the active condition mask and execution status (`self.regs.itstate`) [src/emulator/cpu/mod.rs:135-146]():
- Before executing an instruction, if `(self.regs.itstate & 0x0F) != 0`, the current condition is evaluated via `Thumb16::eval_condition` [src/emulator/cpu/mod.rs:138-140]().
- `self.advance_itstate()` updates the state bits prior to instruction execution [src/emulator/cpu/mod.rs:141]().
- If the condition evaluates to false (`!taken`), the instruction is skipped, consuming 1 cycle [src/emulator/cpu/mod.rs:142-145]().

Sources: `[src/emulator/cpu/mod.rs:135-146]()`

---

# Page: Memory Map & MMU

# Memory Map & MMU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/aes.rs](src/emulator/aes.rs)
- [src/emulator/mmu/mod.rs](src/emulator/mmu/mod.rs)
- [src/emulator/mmu/pram.rs](src/emulator/mmu/pram.rs)
- [src/emulator/mmu/rom.rs](src/emulator/mmu/rom.rs)
- [src/emulator/mmu/sram.rs](src/emulator/mmu/sram.rs)

</details>



## Purpose & Scope
This page documents the memory map, address routing, and Memory Management Unit (MMU) / bus structures for the Sonix SNC73410 microcontroller emulation within Capybara. It covers how different memory regions (PRAM, SRAM, ROM, Mailbox, and external Flash XIP windows) are mapped, how Cortex-M bit-banding is supported, and how unmodelled MMIO accesses are tracked for reverse-engineering purposes. 

As a parent page, it provides a high-level architectural view. For deep technical details regarding the external SPI flash emulation, see [SPI Flash Model](#2.3.1).

Sources: `src/emulator/mmu/mod.rs:1-173`

---

## Memory Bus Routing & Address Map
The SNC73410 address space is partitioned into several distinct segments corresponding to internal code RAM, boot ROM, instruction cache windows, AHB SRAM, shared mailbox memory, and external SPI flash storage. The `map` module defines these regions and their boundaries according to the SNC73410 datasheet [src/emulator/mmu/mod.rs:16-35]().

```mermaid
graph TD
    subcode ["Code & ROM Space"]
        PRAM["PRAM_BASE (0x00000000)"]
        ROM["ROM_BASE (0x08000000)"]
        ICACHE["ICACHE_BASE (0x10000000)"]
    end
    subcode2 ["Internal & Shared SRAM"]
        SRAM["SRAM_BASE (0x18000000)"]
        MAILBOX["MAILBOX_BASE (0x20000000)"]
    end
    subcode3 ["External Flash"]
        FLASH["FLASH_BASE (0x60000000)"]
    end

    PRAM --> BusRouting["MemoryBus Routing"]
    ROM --> BusRouting
    ICACHE --> BusRouting
    SRAM --> BusRouting
    MAILBOX --> BusRouting
    FLASH --> BusRouting

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: High-level memory bus routing across code, SRAM, and external flash regions.*

Sources: `src/emulator/mmu/mod.rs:16-35`

---

## Core Memory Regions (PRAM, SRAM, ROM, Mailbox)
The system relies on several concrete memory backing structures:
- **Program RAM (PRAM)**: Mapped at `0x00000000` with a size of 64 KB (`Pram` struct). The bootrom copies decrypted user code here, making it the primary location for the firmware vector table [src/emulator/mmu/pram.rs:1-11]().
- **Internal SRAM & Mailbox**: 128 KB of AHB SRAM (`SRAM_BASE`) and 4 KB of shared Mailbox RAM (`MAILBOX_BASE`) managed via `InternalSram` [src/emulator/mmu/sram.rs:1-18]().
- **Boot ROM**: 64 KB ROM (`BootRom`) initialized with default Cortex-M reset vectors and entry point handlers [src/emulator/mmu/rom.rs:1-39]().

```mermaid
graph LR
    PramStruct["Pram (src/emulator/mmu/pram.rs)"] --> PRAM_RAM["64KB PRAM @ 0x00000000"]
    SramStruct["InternalSram (src/emulator/mmu/sram.rs)"] --> SRAM_AHB["128KB SRAM @ 0x18000000"]
    SramStruct --> MAILBOX["4KB Mailbox @ 0x20000000"]
    RomStruct["BootRom (src/emulator/mmu/rom.rs)"] --> ROM_BOOT["64KB ROM @ 0x08000000"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Mapping core data structures to their respective memory boundaries.*

Sources: `src/emulator/mmu/pram.rs:1-11`, `src/emulator/mmu/rom.rs:1-39`, `src/emulator/mmu/sram.rs:1-18`

---

## XIP Window & Flash Integration
The instruction cache window (`ICACHE_BASE`) maps a 1 MB execution-in-place window pointing into the external SPI NOR flash. The underlying SPI flash controller and 16 MB flash emulation maintain dirty page tracking, flash mapping, and dump handling.

For details, see [SPI Flash Model](#2.3.1).

Sources: `src/emulator/mmu/mod.rs:23-25`

---

## Cortex-M Bit-Banding
Capybara implements Cortex-M bit-band aliasing for SRAM and peripheral regions. Bit-banding allows individual bits within a byte to be read or written via specific 32-bit alias words without performing read-modify-write operations [src/emulator/mmu/mod.rs:39-48]().

The `bitband_target` function translates alias addresses back to the target byte address and bit index:
```rust
pub fn bitband_target(addr: u32) -> Option<(u32, u32)> { ... }
```
[src/emulator/mmu/mod.rs:52-62]()

Sources: `src/emulator/mmu/mod.rs:39-62`

---

## MMIO Tracing & Unmodelled Accesses
To assist with reverse-engineering firmware behavior, Capybara records memory-mapped I/O accesses through `MmioStat` and `MmioTrace`. This tracks reads, writes, first program counter (`first_pc`), unknown peripheral touches, and forced override values (`forcees`) for unmodelled registers [src/emulator/mmu/mod.rs:148-173]().

```mermaid
graph TD
    CpuAccess["CPU Read/Write"] --> MmioCheck{"Is MMIO?"}
    MmioCheck -->|Yes| TraceStruct["MmioTrace (src/emulator/mmu/mod.rs)"]
    TraceStruct --> RecordStat["Update MmioStat (reads, writes, first_pc)"]
    MmioCheck -->|No| DirectMemory["Direct Bus Access"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: MMIO interception and tracing flow for unmodelled peripheral identification.*

Sources: `src/emulator/mmu/mod.rs:148-173`

---

# Page: SPI Flash Model

# SPI Flash Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/partie_probe.rs](examples/partie_probe.rs)
- [examples/temps_probe.rs](examples/temps_probe.rs)
- [src/emulator/mmu/flash.rs](src/emulator/mmu/flash.rs)
- [src/hw_bridge/flash_map.rs](src/hw_bridge/flash_map.rs)
- [src/hw_bridge/mod.rs](src/hw_bridge/mod.rs)
- [src/hw_bridge/uart_terminal.rs](src/hw_bridge/uart_terminal.rs)

</details>



The SPI Flash Model provides a 16 MB (128 Mbit) non-volatile memory emulation layer for the Sonix SNC73410 microcontroller powering Tamagotchi Paradise devices. It handles memory-mapped reads and writes, dirty page tracking for high-performance snapshotting, section inspection (`flash_map`), and reference-state restoration.

Sources: `src/emulator/mmu/flash.rs:1-102`[], `src/hw_bridge/flash_map.rs:1-156`[]

---

## 1. Flash Layout and Section Mapping (`FlashInspector`)

The 16 MB SPI flash storage is partitioned into well-defined operational regions ranging from boot descriptors and encrypted payload vectors to large asset containers and user save spaces. The `FlashInspector` struct (`[src/hw_bridge/flash_map.rs:16-25]()`) inspects raw binary dumps to identify these segments, parse headers, and detect device editions.

### Flash Memory Segments

| Section Name | Start Offset | End Offset | Size (Bytes) | Description / Role |
| :--- | :--- | :--- | :--- | :--- |
| **Firmware Header** | `0x000000` | `0x000FFF` | `0x1000` (4 KB) | Sonix SNC73410 boot descriptor & entry vectors [src/hw_bridge/flash_map.rs:36-43]() |
| **Encrypted PRAM** | `0x001000` | `0x010FFF` | `0x10000` (64 KB) | Protected RAM firmware payload (AES encrypted) [src/hw_bridge/flash_map.rs:44-51]() |
| **XIP Firmware** | `0x011000` | `0x10FFFF` | `0xFF000` (1020 KB) | ARM Cortex-M3 game code mapped at `0x60011000` [src/hw_bridge/flash_map.rs:52-59]() |
| **DPD Firmware** | `0x110000` | `0x110FFF` | `0x1000` (4 KB) | Deep Power Down low-power wake routines [src/hw_bridge/flash_map.rs:60-67]() |
| **ARC2 Assets** | `0x111000` | `0x8286C3` | `0x7176C4` (~7.1 MB) | ARC2 asset container: sprites, sounds, island maps [src/hw_bridge/flash_map.rs:68-75]() |
| **User Save Data** | `0xD49000` | `0xFFFFFF` | `0x2B7000` (~2.7 MB) | Paradise pet state & diary memory [src/hw_bridge/flash_map.rs:76-83]() |

The `FlashInspector::inspect_file` function (`[src/hw_bridge/flash_map.rs:98-155]`) scans the binary file, verifies the `SONIXDEV` magic header (`[src/hw_bridge/flash_map.rs:108]()`), evaluates checksum CRCs or filename patterns to auto-detect device editions (Jade Forest, Water, Earth, Land, Sky) (`[src/hw_bridge/flash_map.rs:118-131]()`), and parses the ARC2 container metadata at offset `0x111000` (`[src/hw_bridge/flash_map.rs:134-143]()`).

```mermaid
graph TD
    RawFile["Raw Binary File Path"] -->|inspect_file| Inspector[FlashInspector]
    Inspector --> CheckHeader["Verify 'SONIXDEV' Magic Header"]
    CheckHeader --> DetectEdition["Evaluate CRC / Filename for Edition"]
    Inspector --> ScanSections["Map 6 Standard Flash Sections"]
    ScanSections --> InspectARC2["Parse ARC2 Header at 0x111000"]
    
    subclass CodeSpace
        Inspector
        FlashInspector
        inspect_file
    end
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `FlashInspector` file processing.*

Sources: `src/hw_bridge/flash_map.rs:1-156`[]

---

## 2. The `SpiFlash` Core Model

The runtime state of the SPI flash is encapsulated by the `SpiFlash` struct (`[src/emulator/mmu/flash.rs:1-16]()`). It maintains the primary data buffer (`data`), a baseline reference image (`reference`), a collection of modified 4 KB sectors (`pages_salies`), and a revision counter (`revision`).

```rust
pub struct SpiFlash {
    pub data: Vec<u8>,
    pub size: usize,
    pub reference: Vec<u8>,
    pub pages_salies: std::collections::BTreeSet<usize>,
    pub revision: u64,
}
```

### Core Memory Operations

*   **Initialization**: `SpiFlash::new(size)` allocates a `Vec<u8>` initialized to `0xFF` of the specified size (defaulting to 16 MB) (`[src/emulator/mmu/flash.rs:25-33]()`).
*   **Binary Loading**: `load_binary(offset, bytes)` copies firmware binaries into the flash array at the designated offset boundaries (`[src/emulator/mmu/flash.rs:35-41]()`).
*   **Aligned Reads**: `read_u8`, `read_u16`, and `read_u32` provide safe data extraction from arbitrary offsets, returning `0xFF` for out-of-bound reads (`[src/emulator/mmu/flash.rs:43-63]()`).

Sources: `src/emulator/mmu/flash.rs:1-64`[]

---

## 3. Dirty Page Tracking and Revisions

To optimize performance during execution and state snapshots, `SpiFlash` tracks modifications at a 4 KB page granularity rather than diffing or serializing the entire 16 MB block.

When a byte write occurs via `write_u8(offset, val)` (`[src/emulator/mmu/flash.rs:65-75]()`):
1. The model checks if the target byte differs from the current value (`[src/emulator/mmu/flash.rs:67]()`). If changed, the `revision` counter is wrapped-incremented (`[src/emulator/mmu/flash.rs:68]()`).
2. The data byte is updated (`[src/emulator/mmu/flash.rs:70]()`).
3. The affected 4 KB page index (`offset / PAGE_FLASH`) is inserted into the `pages_salies` `BTreeSet` (`[src/emulator/mmu/flash.rs:73]()`).

```mermaid
sequenceDiagram
    participant CPU as "ARMv7-M CPU / Bus"
    participant Flash as "SpiFlash"
    participant Pages as "pages_salies (BTreeSet)"

    CPU->>Flash: write_u8(offset, val)
    Flash->>Flash: Check if data[offset] != val
    alt Value Changed
        Flash->>Flash: revision = revision.wrapping_add(1)
        Flash->>Flash: data[offset] = val
        Flash->>Pages: insert(offset / 0x1000)
    end
```
*Fixture 2: Write interception and dirty page tracking data flow.*

Sources: `src/emulator/mmu/flash.rs:65-75`[]

---

## 4. Reference State and Snapshot Interoperability

To support save states (`Instantane`) and quick recovery points without heavy memory duplication, `SpiFlash` utilizes a reference baseline pattern.

*   **`figer_reference()`**: Clones the active `data` buffer into `reference` and clears all entries in `pages_salies` (`[src/emulator/mmu/flash.rs:96-100]()`).
*   **`revenir_a_la_reference()`**: Restores the flash memory to its initial boot/reference state by iterating exclusively over the tracked `pages_salies` set and copying back the original bytes from `reference` (`[src/emulator/mmu/flash.rs:81-94]()`). This avoids touching unmodified regions (such as 7+ MB of ARC2 assets), ensuring lightning-fast rollbacks.

Sources: `src/emulator/mmu/flash.rs:81-100`[]

---

# Page: Firmware Loading & Decryption

# Firmware Loading & Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/boot_probe.rs](examples/boot_probe.rs)
- [examples/cle_probe.rs](examples/cle_probe.rs)
- [examples/mix_probe.rs](examples/mix_probe.rs)
- [examples/verite_probe.rs](examples/verite_probe.rs)
- [src/emulator/aes.rs](src/emulator/aes.rs)
- [src/emulator/cpu/thumb16.rs](src/emulator/cpu/thumb16.rs)
- [src/emulator/cpu/thumb32.rs](src/emulator/cpu/thumb32.rs)
- [src/emulator/loader.rs](src/emulator/loader.rs)
- [src/emulator/mmu/pram.rs](src/emulator/mmu/pram.rs)
- [src/emulator/sonix.rs](src/emulator/sonix.rs)

</details>



This page details the firmware loading pipeline, Sonix load table parsing, device key resolution, AES-128/256 decryption, boot information block initialization, and eXecute-In-Place (XIP) setup for the Capybara emulator.

---

## 1. Firmware Loader Architecture & Image Classification

The `FirmwareLoader` struct coordinates reading flash dumps from disk, inspecting their headers to determine image type, parsing Sonix load tables, decrypting encrypted regions, and populating memory components (`MemoryBus`, `Pram`, `Flash`).

When `FirmwareLoader::load_flash_dump` is invoked, it reads the raw binary and checks for Sonix-specific magic headers using `SonixImage::is_sonix()` [src/emulator/loader.rs:54-72](). If the image is a raw binary without a load table, it falls back to `load_raw()` to inspect the Cortex-M vector table [src/emulator/loader.rs:118-146]().

```mermaid
graph TD
    A["Disk Flash Dump"] --> B["FirmwareLoader::load_flash_dump"]
    B --> C{"SonixImage::is_sonix"}
    C -- "Yes" --> D["SonixImage::load"]
    C -- "No" --> E["FirmwareLoader::load_raw"]
    D --> F["Decrypt Regions via AES"]
    F --> G["Load User Code into Pram"]
    G --> H["Install Boot Info Block"]
    E --> I["Load Raw Binary into Pram"]

    sub:Sources["Sources: src/emulator/loader.rs:54-146"]
```
*Sources: [src/emulator/loader.rs:54-146]()*

---

## 2. Sonix Load Tables & Cipher Modes

Sonix SNC73xx flash dumps incorporate one or more metadata structures known as "load tables" located at fixed strides (`0x200` bytes). The `LoadTable` parser extracts the magic string, version, configuration flags, and region boundaries [src/emulator/sonix.rs:48-110]().

Recognized magic byte sequences include `SNC7320`, `SN323200`, `SNUR00`, `SN98300`, `SONIXDEV`, and `SNCSPINF` [src/emulator/sonix.rs:17-19](). 

### Version Checking and Cipher Modes
- Versions prior to `VERSION_V3` (`0x5a5a0033`) utilize Output Feedback mode (`CipherMode::Ofb`) [src/emulator/sonix.rs:20-28]().
- Version V3 and later utilize Cipher Block Chaining mode (`CipherMode::Cbc`) [src/emulator/sonix.rs:20-28]().
- If the `ENCRYPTER_PENDING` (`0x5f5f4e45` / `"EN__"`) marker is present at offset `0x80`, the image is treated as already decrypted [src/emulator/sonix.rs:22-84]().

```mermaid
graph TD
    T["LoadTable::parse"] --> M["Check MAGICS"]
    M --> V["Read version at base + 0x1F8"]
    V --> C{"version < VERSION_V3"}
    C -- "Yes" --> OFB["CipherMode::Ofb"]
    C -- "No" --> CBC["CipherMode::Cbc"]
    V3["Version >= V3"] --> SRAM["Extract sram_code & dpd_code Regions"]

    sub:Sources["Sources: src/emulator/sonix.rs:48-110"]
```
*Sources: [src/emulator/sonix.rs:48-110]()*

---

## 3. Device Key Resolution & AES Decryption

Encrypted flash dumps require a 32-bit `deviceKey` (derived from hardware fuses `SN_SYS0->FEUSE2/3` on the physical chip) to correctly decrypt the boot regions. 

### Initialization Vector (IV) Derivation
The initialization vector for block decryption is derived in `LoadTable::derive_iv()` by reversing the AES key bytes from the load table, extracting the upper blocks, XORing with big-endian device key bytes, and encrypting the resulting block via ECB-mode AES [src/emulator/sonix.rs:121-135]().

### AES Block Decryption Pipeline
The `Aes` struct implements standalone AES-128 and AES-256 in ECB mode with key expansion and round key generation, handling both `CipherMode::Cbc` and `CipherMode::Ofb` transforms [src/emulator/aes.rs:62-182](), [src/emulator/sonix.rs:137-187]().

```mermaid
graph TD
    K["device_key & aes_key"] --> IV["LoadTable::derive_iv"]
    IV --> AES["Aes::new"]
    AES --> MODE{"CipherMode"}
    MODE -- "Cbc" --> CBC_DEC["Decrypt Blocks in 0x1000 Slices (CBC)"]
    MODE -- "Ofb" --> OFB_DEC["Generate Stream & XOR (OFB)"]
    CBC_DEC --> CLR["Plaintext Flash Image"]
    OFB_DEC --> CLR

    sub:Sources["Sources: src/emulator/sonix.rs:121-187, src/emulator/aes.rs:62-182"]
```
*Sources: [src/emulator/sonix.rs:121-187](), [src/emulator/aes.rs:62-182]()*

---

## 4. PRAM Loading, Boot Info Block & XIP Setup

Once regions are decrypted in the flash buffer, the firmware loader copies the primary `user_code` region into Program RAM (`Pram`), which is mapped at address `0x00000000` [src/emulator/loader.rs:101-108](), [src/emulator/mmu/pram.rs:1-10]().

### Boot Info Block (`BOOT_INFO_BLOCK`)
Because the hardware bootrom is not fully emulated, Capybara plants a simulated boot info block at `0x20000000` inside SRAM mailbox memory. Pointers at offsets `0xF60` and `0x818` are populated so that the firmware can query boot parameters and XIP base addresses upon startup [src/emulator/loader.rs:169-193]().

### XIP Window Configuration
The eXecute-In-Place (XIP) base address is calculated using `xip_region_base()`, which inspects `sram_code` and `user_code` boundaries [src/emulator/loader.rs:183-189]() to align the cached (`0x10000000`) and uncached (`0x60000000`) memory windows [src/emulator/sonix.rs:11-14]().

```mermaid
graph TD
    LR["LoadReport Setup"] --> CP["Copy decrypted user_code to Pram"]
    CP --> BIB["install_boot_info at 0x20000000"]
    BIB --> XIP["xip_region_base calculation"]
    XIP --> SPC["Extract entry_sp & entry_pc from Pram vectors"]
    SPC --> BT["Mark LoadReport bootable = true"]

    sub:Sources["Sources: src/emulator/loader.rs:101-193"]
```
*Sources: [src/emulator/loader.rs:101-193]()*

---

# Page: Peripherals

# Peripherals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/peripherals/crc.rs](src/emulator/peripherals/crc.rs)
- [src/emulator/peripherals/mod.rs](src/emulator/peripherals/mod.rs)

</details>



This page provides an overview of the emulated Sonix SNC73410 hardware peripherals and their dispatch from the memory-mapped I/O (MMIO) bus. The `Peripherals` structure aggregates all peripheral controllers, handling register-level reads and writes invoked by the CPU core and memory bus.

As a parent page, this section outlines the major peripheral subsystems and their integration. For deep technical details, register maps, and edge-case behaviors, refer to the child pages linked below.

## Overview and MMIO Dispatch

The SNC73410 SoC integrates a variety of hardware blocks mapped into the memory address space. The central aggregation point is the `Peripherals` struct defined in `src/emulator/peripherals/mod.rs`, which holds instances of all emulated controllers ranging from timers and GPIO ports to custom accelerators like the checksum unit and flash controller.

```mermaid
title "MMIO Bus Dispatch to Peripherals"
graph TD
    CPU["CPUCore"] -->|"MemoryAccess"| Bus["MemoryBus"]
    Bus -->|"MMIO Address Match"| Periph["Peripherals"]
    Periph --> Sys["SysRegisters"]
    Periph --> Uart["UartController"]
    Periph --> Display["DisplayController"]
    Periph --> Crc["ChecksumUnit"]
    Periph --> Flash["FlashController"]

    style CPU fill:#fff,stroke:#333,stroke-width:2px
    style Bus fill:#fff,stroke:#333,stroke-width:2px
    style Periph fill:#fff,stroke:#333,stroke-width:2px
    style Sys fill:#fff,stroke:#333,stroke-width:2px
    style Uart fill:#fff,stroke:#333,stroke-width:2px
    style Display fill:#fff,stroke:#333,stroke-width:2px
    style Crc fill:#fff,stroke:#333,stroke-width:2px
    style Flash fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/emulator/peripherals/mod.rs:39-65]()

---

## Peripheral Subsystems

```mermaid
title "Peripheral Container Structure"
classDiagram
    class Peripherals {
        +SysRegisters sys
        +FuseRegisters fuses
        +SnSysRegisters snsys
        +DisplayController display
        +GpioController gpio
        +UartController uart
        +Timers timers
        +XipController xip
        +SarAdc[2] adc
        +FlashController flashctl
        +ChecksumUnit crc
        +AdcPile adc_pile
        +TicSysteme tic
        +DmaController dma
        +GpioPort port0
        +GpioPort port1
        +GpioPort port2
        +SpiController spi0
        +PmuController pmu
        +UsbController usb
    }
```

Sources: [src/emulator/peripherals/mod.rs:39-65]()

### 3.1 UART & Serial Link
The UART subsystem manages serial communications, baud rate timing, and data buffering through `UartController`. It supports communication with the host environment and diagnostic replay tooling. 

For details, see [UART & Serial Link](#3.1).

Sources: [src/emulator/peripherals/mod.rs:35]()

### 3.2 Flash Controller, DMA and Checksum
This subsystem coordinates flash memory access, direct memory access (`DmaController`) transfers, and hardware-accelerated checksum validation (`ChecksumUnit`). The checksum unit implements custom CRC logic (such as CRC-16/ARC reflected polynomials) required to validate firmware state and save slots.

For details, see [Flash Controller, DMA and Checksum](#3.2).

Sources: [src/emulator/peripherals/crc.rs:27-38](), [src/emulator/peripherals/mod.rs:4-9]()

### 3.3 GPIO, Display and Timing
Handles General-Purpose I/O ports (`GpioController`, `GpioPort`), button pin mappings, the LCD display controller (`DisplayController`), system timers (`Timers`, `TicSysteme`), and timekeeping registers (`SnSysRegisters`).

For details, see [GPIO, Display and Timing](#3.3).

Sources: [src/emulator/peripherals/mod.rs:3]()

### 3.4 Power, ADC, SPI, USB and Fuses
Manages power management unit states (`PmuController`), Successive Approximation Register analog-to-digital converters (`SarAdc`, `AdcPile`), SPI master interfaces (`SpiController`), USB connectivity (`UsbController`), hardware fuses (`FuseRegisters`), and eXecute-In-Place (`XipController`) configurations.

For details, see [Power, ADC, SPI, USB and Fuses](#3.4).

Sources: [src/emulator/peripherals/mod.rs:5-18]()

---

# Page: UART & Serial Link

# UART & Serial Link

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rejeu_liaison.rs](examples/rejeu_liaison.rs)
- [examples/uart_probe.rs](examples/uart_probe.rs)
- [src/emulator/peripherals/uart.rs](src/emulator/peripherals/uart.rs)
- [src/hw_bridge/flash_map.rs](src/hw_bridge/flash_map.rs)
- [src/hw_bridge/mod.rs](src/hw_bridge/mod.rs)
- [src/hw_bridge/uart_terminal.rs](src/hw_bridge/uart_terminal.rs)
- [src/ui/console_panel.rs](src/ui/console_panel.rs)

</details>



This page documents the implementation of the UART1 serial link emulation subsystem for the Sonix SNC73410 target in Capybara. It details the memory-mapped register interface, dual-FIFO buffering models, baud rate generation, telemetry and rejection diagnostics, the host-side `UartBridge` communication layer, and the reverse-engineering replay tooling used to isolate firmware packet rejections.

---

## 1. UartController Architecture & Register Bank

The emulated hardware controller resides at base address `0x4000B000` and implements a standard 16550-like UART register set adapted for Sonix peripherals. The state is encapsulated in the `UartController` struct, which maintains divisor latches, interrupt enable registers, control words, and hardware FIFOs [src/emulator/peripherals/uart.rs:13-53]().

The controller supports register address decoding via `UartController::handles()`, mapping offsets such as `0x00`, `0x04`, `0x08`, `0x0C`, `0x14`, `0x1C`, `0x20`, `0x28`, `0x30`, and `0x34` [src/emulator/peripherals/uart.rs:92-98](). Depending on the Divisor Latch Access Bit (`DLAB`) set in the Line Control Register (`lcr` at offset `0x0C`), offsets `0x00` and `0x04` multiplex between data/interrupt registers and the baud rate divisor latches (`dll` and `dlm`) [src/emulator/peripherals/uart.rs:140-168]().

```mermaid
graph TD
    subgraph "MMIO Bus Dispatch"
        A["Bus Write/Read Request"] --> B["UartController::handles"]
        B -->|Offset Match| C{"DLAB Bit Set?"}
    end

    subgraph "Register Bank Mapping"
        C -->|Yes (DLAB = 1)| D["dll (0x00) & dlm (0x04)"]
        C -->|No (DLAB = 0)| E["rx_fifo / tx_fifo (0x00)"]
        E --> F["ier (0x04)"]
        F --> G["iir (0x08)"]
        G --> H["lcr (0x0C)"]
        H --> I["lsr (0x14)"]
        I --> J["ctrl (0x30) & hden (0x34)"]
    end

    Sources: src/emulator/peripherals/uart.rs:92-168
```

Sources: `src/emulator/peripherals/uart.rs:13-53`, `src/emulator/peripherals/uart.rs:92-168`

---

## 2. FIFOs, Baud Pacing & Line State Management

Data transmission and reception rely on bounded hardware queues of depth `UART_FIFO_DEPTH` (16 bytes) [src/emulator/peripherals/uart.rs:4](). The controller distinguishes between physical queues (`tx_fifo`, `rx_fifo`) and transit lines (`tx_out`, `rx_in`) [src/emulator/peripherals/uart.rs:8-10]().

The Line Status Register (`lsr`) is computed dynamically on read to reflect real-time buffer availability and transmitter states [src/emulator/peripherals/uart.rs:100-136](). A critical edge case handled by `UartController::lsr()` concerns transmitter shutdowns: if the control register (`ctrl`) disables the transmitter, the emulation forces `tx_empty` status to prevent firmware deadlocks when exiting deep sleep or toggling interface states [src/emulator/peripherals/uart.rs:104-113]().

```mermaid
graph TD
    subgraph "Data Flow & Pacing"
        H["Host / UartBridge"] -->|rx_in queue| I["UartController::inject_rx_bytes"]
        I -->|Clock / Baud Pacing| J["rx_fifo"]
        J -->|Firmware Read (0x00)| K["ARM Cortex-M3 Core"]
        
        K -->|Firmware Write (0x00)| L["tx_fifo"]
        L -->|Drain / Line Serialization| M["tx_out"]
        M --> N["Host Terminal / Capture"]
    end

    Sources: src/emulator/peripherals/uart.rs:8-10, src/emulator/peripherals/uart.rs:100-136
```

Sources: `src/emulator/peripherals/uart.rs:8-10`, `src/emulator/peripherals/uart.rs:100-136`

---

## 3. Rejection Diagnostics & Context Preservation

To debug firmware communication errors (such as file transfer checksum failures or protocol desynchronizations), `UartController` implements runtime diagnostic counters and flags:
* `tx_perdus`: Tracks bytes dropped due to firmware writing while the transmit queue is full or unmonitored [src/emulator/peripherals/uart.rs:37-41]().
* `rx_jetes`: Measures bytes discarded during receive queue resets [src/emulator/peripherals/uart.rs:46-50]().
* `refus_emis`: Latched immediately when the console logs a rejection string (`NAK` or `CAN`), permitting the emulation core to freeze context before thousands of instructions pass [src/emulator/peripherals/uart.rs:42-46]().
* `diagnostic_actif`: Enables hot-path tracing only when the UI console tab is visible, minimizing performance overhead [src/emulator/peripherals/uart.rs:31-35]().

Sources: `src/emulator/peripherals/uart.rs:31-53`

---

## 4. Host UartBridge & Terminal Interface

The host integration layer bridges the emulated UART1 to physical serial ports or in-memory streams using `UartHostBridge` [src/hw_bridge/uart_terminal.rs:83-123](). 

On Windows platforms, `ouvrir_port()` intercepts the native serial handle via `AsRawHandle` and invokes Win32 `SetupComm` to expand input and output queues to `64 KB` [src/hw_bridge/uart_terminal.rs:42-73](). This prevents multi-kilobyte transfer bursts (such as 4112-byte firmware packets) from overflowing standard 4096-byte OS buffers.

```mermaid
graph TD
    subgraph "Host Integration"
        A["ConsolePanel::render"] --> B["UartHostBridge"]
        B -->|OS Serial API / Win32 SetupComm| C["Physical COM Port"]
        C -->|Background Reader Thread| D["recus (Arc<Mutex<VecDeque<u8>>>)"]
        D --> E["UartController::rx_in"]
        
        F["UartController::tx_out"] --> G["a_envoyer (Arc<Mutex<VecDeque<u8>>>)"]
        G -->|Background Writer Thread| C
    end

    Sources: src/hw_bridge/uart_terminal.rs:42-123, src/ui/console_panel.rs:10-60
```

Sources: `src/hw_bridge/uart_terminal.rs:42-123`, `src/ui/console_panel.rs:10-60`

---

## 5. Replay Tooling & Reverse-Engineering Probes

Because live debugging of hardware synchronization issues alters timing windows, Capybara provides dedicated probe scripts in `examples/`:
* `examples/uart_probe.rs`: Forces firmware scene transitions by writing directly to transition registers (`0x18001BF6`) and monitors MMIO touch counts across peripheral pages [examples/uart_probe.rs:1-115]().
* `examples/rejeu_liaison.rs`: Replays captured byte streams (`echange.recu`) against an instant snapshot (`.tamastate`), stepping the machine until a packet rejection (`NAK`/`CAN`) occurs, at which point it dumps register state, stack frames, and call return addresses [examples/rejeu_liaison.rs:1-195]().

Sources: `examples/uart_probe.rs:1-146`, `examples/rejeu_liaison.rs:1-196`

---

# Page: Flash Controller, DMA and Checksum

# Flash Controller, DMA and Checksum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dis_probe.rs](examples/dis_probe.rs)
- [src/emulator/peripherals/crc.rs](src/emulator/peripherals/crc.rs)
- [src/emulator/peripherals/display.rs](src/emulator/peripherals/display.rs)
- [src/emulator/peripherals/dma.rs](src/emulator/peripherals/dma.rs)
- [src/emulator/peripherals/flashctl.rs](src/emulator/peripherals/flashctl.rs)
- [src/emulator/peripherals/fuses.rs](src/emulator/peripherals/fuses.rs)
- [src/emulator/peripherals/gpio_port.rs](src/emulator/peripherals/gpio_port.rs)
- [src/emulator/peripherals/mod.rs](src/emulator/peripherals/mod.rs)

</details>



## Purpose and Scope
This page details the implementation of three tightly coupled high-speed peripherals on the Sonix SNC73410 SoC within the Capybara emulator: the external SPI Flash Controller (`FlashController`), the Direct Memory Access controller (`DmaController`), and the hardware checksum accelerator (`ChecksumUnit`). These components handle bulk data transfers, firmware code access through XIP/Flash operations, and memory integrity validation (such as save slot verification).

Sources: `[src/emulator/peripherals/mod.rs:40-55]()`, `[src/emulator/peripherals/flashctl.rs:1-3]()`, `[src/emulator/peripherals/dma.rs:1-3]()`, `[src/emulator/peripherals/crc.rs:1-3]()`

---

## 1. SPI Flash Controller (`FlashController`)

The external SPI NOR flash controller is mapped at base address `0x40022000` [src/emulator/peripherals/flashctl.rs:1](). It manages chip-level command execution, JEDEC identification polling, configuration register updates (such as Quad Enable flags), and direct memory-to-flash or flash-to-memory block transfers.

### Implementation Structure
The `FlashController` struct maintains register state, DMA configurations, and transfer logs:

```rust
pub struct FlashController {
    pub ctrl: u32,
    pub command: u32,
    pub index: u32,
    pub reponse: u32,
    pub registre: u32,
    pub valeur_a_ecrire: u32,
    pub dma_mem_addr: u32,
    pub dma_len: u32,
    pub dma_flash_addr: u32,
    pub dma_ctrl: u32,
    pub last_transfer: Option<(u32, u32, u32)>,
    pub transferts: Vec<(u32, u32, u32, bool)>,
}
```
Sources: `[src/emulator/peripherals/flashctl.rs:40-66]()`

### Key Registers and Control Flags
- `CTRL` (`0x000`): General controller status and control.
- `COMMAND` (`0x004`): Issues commands such as `CMD_ECRIRE_REGISTRE` (`1 << 11`) or JEDEC ID reads (`1 << 15`).
- `DATA` (`0x14`): Chip configuration register (initialized to `REGISTRE_AU_REPOS = 0x40` for Quad Enable).
- `ID_JEDEC` (`0x018`): Returns chip identification (default `MX25L12835F_REMS = 0x0000_C217`, indicating Manufacturer `0xC2` for Macronix).
- DMA Registers (`0x100` to `0x10C`): `DMA_MEM`, `DMA_LEN`, `DMA_CTRL`, and `DMA_FLASH` govern block transfers between flash space and SRAM. `DMA_VERS_MEMOIRE` (`0x2`) sets the direction (flash-to-memory vs memory-to-flash).

```mermaid
graph TD
    Peripherals["Peripherals struct"] --> FlashCtrl["FlashController (src/emulator/peripherals/flashctl.rs)"]
    FlashCtrl --> Regs["Registers: ctrl, command, index, registre"]
    FlashCtrl --> Ident["JEDEC ID: reponse (MX25L12835F_REMS)"]
    FlashCtrl --> Dma["DMA Config: dma_mem_addr, dma_len, dma_flash_addr, dma_ctrl"]
    FlashCtrl --> Log["Transfer Logs: transferts Vec"]
```
Sources: `[src/emulator/peripherals/mod.rs:50]`, `[src/emulator/peripherals/flashctl.rs:40-104]()`

Sources: `[src/emulator/peripherals/flashctl.rs:40-153]()`

---

## 2. Direct Memory Access Controller (`DmaController`)

The DMA controller is mapped at base address `0x4000F000` and provides two independent transfer channels located at offsets `0x100` and `0x120` [src/emulator/peripherals/dma.rs:1](). It offloads bulk memory copies—such as pushing a `128x128` RGB565 display buffer to the LCD data register (`PANNEAU_DONNEES = 0x4000_E01C`) [src/emulator/peripherals/display.rs:12]().

### Implementation Structure
```rust
pub struct DmaController {
    pub canaux: [Canal; NB_CANAUX],
    pub status: u32,
    pub commande: u32,
    pub irq_a_lever: bool,
}

pub struct Canal {
    pub ctrl: u32,
    pub config: u32,
    pub source: u32,
    pub destination: u32,
    pub reserve: u32,
    pub compte: u32,
}
```
Sources: `[src/emulator/peripherals/dma.rs:20-40]()`

### Channel Operation & Transfer Flow
When the firmware programs a channel and sets `DEPART` (`0x1`) in `CTRL`, `DmaController::write_reg` returns a `Transfert` descriptor [src/emulator/peripherals/dma.rs:62,143-171](). The memory bus executes the copy operation. Upon completion, channel status flags are set and `IRQ` (`58`) is triggered [src/emulator/peripherals/dma.rs:75-87]() to notify the core via interrupt handling.

```mermaid
graph TD
    SubSys["Peripherals"] --> Dma["DmaController (src/emulator/peripherals/dma.rs)"]
    Dma --> Ch0["Canal 0 (0x100)"]
    Dma --> Ch1["Canal 1 (0x120)"]
    Ch0 --> Struct["Canal Struct: ctrl, config, source, destination, compte"]
    Dma --> Trans["Transfert Struct (canal, source, destination, unites)"]
    Trans --> Irq["IRQ 58 Notification"]
```
Sources: `[src/emulator/peripherals/mod.rs:55]`, `[src/emulator/peripherals/dma.rs:20-87]()`

Sources: `[src/emulator/peripherals/dma.rs:1-182]()`

---

## 3. Hardware Checksum Accelerator (`ChecksumUnit`)

The hardware CRC accelerator is mapped at base address `0x40038000` [src/emulator/peripherals/crc.rs:1](). Despite overlapping with UART0 layout in standard datasheets, the SNC73410 firmware utilizes this block to compute fast checksums over save slots and firmware memory blocks [src/emulator/peripherals/crc.rs:1-25]().

### Implementation Structure
```rust
pub struct ChecksumUnit {
    pub ctrl: u32,
    pub source: u32,
    pub length: u32,
    pub config: u32,
    pub polynome: u32,
    pub resultat: u32,
    pub mode_a: u32,
    pub mode_b: u32,
    pub calculs: u64,
}

pub struct Calcul {
    pub source: u32,
    pub length: u32,
    pub polynome: u16,
}
```
Sources: `[src/emulator/peripherals/crc.rs:27-37, 70-75]()`

### Algorithm Details
The unit supports configurable polynomials, defaulting to `POLY_ARC_REFLECHI` (`0xA001`), which corresponds to the reflected form of CRC-16/ARC (`0x8005`) [src/emulator/peripherals/crc.rs:18,51](). Writing to `CTRL` with `CTRL_START` (`0x10`) triggers a `Calcul` request processed by the memory bus [src/emulator/peripherals/crc.rs:103-113]().

```rust
pub fn crc16(octets: impl Iterator<Item = u8>, polynome: u16) -> u16 {
    let mut crc: u16 = 0;
    for b in octets {
        crc ^= b as u16;
        for _ in 0..8 {
            crc = if crc & 1 != 0 { (crc >> 1) ^ polynome } else { crc >> 1 };
        }
    }
    crc
}
```
Sources: `[src/emulator/peripherals/crc.rs:120-129]()`

Sources: `[src/emulator/peripherals/crc.rs:1-131]()`

---

## 4. Bus Coordination of Block Transfers

Because peripheral controllers do not directly manipulate system SRAM or flash memory, block transfers and checksum computations are mediated by the memory bus layer upon receiving peripheral register write triggers.

```mermaid
sequenceDiagram
    participant CPU as Cortex-M3 Core
    participant Bus as MemoryBus
    participant DMA as DmaController
    participant CRC as ChecksumUnit
    participant Flash as FlashController

    CPU->>DMA: Write DMA_CTRL (Set DEPART bit)
    DMA-->>Bus: Return Some(Transfert)
    Bus->>Bus: Perform block copy (SRAM <-> Flash/Display)
    Bus->>CPU: Trigger IRQ 58 (DMA finish)

    CPU->>CRC: Write CONFIG & CTRL_START
    CRC-->>Bus: Return Some(Calcul)
    Bus->>Bus: Read memory range & compute crc16()
    Bus->>CRC: Store result in RESULT register
```
Sources: `[src/emulator/peripherals/flashctl.rs:134-160]`, `[src/emulator/peripherals/dma.rs:143-180]`, `[src/emulator/peripherals/crc.rs:94-117]()`

---

# Page: GPIO, Display and Timing

# GPIO, Display and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clock_probe.rs](examples/clock_probe.rs)
- [examples/ecran_probe.rs](examples/ecran_probe.rs)
- [examples/race_probe.rs](examples/race_probe.rs)
- [examples/spin_probe.rs](examples/spin_probe.rs)
- [src/emulator/cpu/nvic.rs](src/emulator/cpu/nvic.rs)
- [src/emulator/peripherals/adc_pile.rs](src/emulator/peripherals/adc_pile.rs)
- [src/emulator/peripherals/display.rs](src/emulator/peripherals/display.rs)
- [src/emulator/peripherals/dma.rs](src/emulator/peripherals/dma.rs)
- [src/emulator/peripherals/fuses.rs](src/emulator/peripherals/fuses.rs)
- [src/emulator/peripherals/gpio.rs](src/emulator/peripherals/gpio.rs)
- [src/emulator/peripherals/snsys.rs](src/emulator/peripherals/snsys.rs)
- [src/emulator/peripherals/sys.rs](src/emulator/peripherals/sys.rs)
- [src/emulator/peripherals/tic.rs](src/emulator/peripherals/tic.rs)
- [src/emulator/peripherals/timers.rs](src/emulator/peripherals/timers.rs)

</details>



## Purpose and Scope

This section covers the hardware emulation of General-Purpose I/O (GPIO) ports, button pin mappings, the display controller pipeline, VRAM rendering, and the timing subsystem including `SnSysRegisters` seconds tracking, PLL registers, the `TicSysteme` periodic interrupt utility, and hardware timers. These peripherals interface the ARMv7-M core with external user inputs, graphical presentation, and system-level timekeeping required by the Tamagotchi Paradise firmware running on the Sonix SNC73410 SoC.

---

## GPIO Ports and Button Pin Mapping

The GPIO subsystem manages digital pin states, user buttons (A, B, C), and the rotary wheel/dial input. It is implemented in `src/emulator/peripherals/gpio.rs` through the `GpioController` struct.

`GpioController` models active-low, pull-up input pins where unpressed buttons read as high (`1`) and pressed buttons pull the corresponding bit low (`0`) `[src/emulator/peripherals/gpio.rs:1-20]()`. 

```rust
pub struct GpioController {
    pub pin_data: u32,
    pub btn_a: bool,
    pub btn_b: bool,
    pub btn_c: bool,
    pub dial_counter: i32,
}
```

When the firmware reads from offset `0x00` (pin data register), `read_reg` evaluates `btn_a`, `btn_b`, and `btn_c`, clearing bits `0`, `1`, and `2` respectively if pressed `[src/emulator/peripherals/gpio.rs:23-37]()`. Offset `0x04` exposes the `dial_counter` used for tracking the rotary wheel input `[src/emulator/peripherals/gpio.rs:38-38]()`. Button state modifications are driven by host interactions using `set_button_a`, `set_button_b`, and `set_button_c` `[src/emulator/peripherals/gpio.rs:49-59]`, while `step_dial` updates the rotary wheel accumulator `[src/emulator/peripherals/gpio.rs:61-63]()`.

```mermaid
graph TD
    User["User Interface Input"] -->|set_button_a| GpioCtrl[GpioController]
    User -->|set_button_b| GpioCtrl
    User -->|set_button_c| GpioCtrl
    User -->|step_dial| GpioCtrl
    GpioCtrl -->|read_reg offset 0x00| Bus[MemoryBus]
    Bus -->|Active-low bitmask| CPU[Cortex-M3 Core]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: GPIO Input and Button Mapping Data Flow*

Sources: `src/emulator/peripherals/gpio.rs:1-64`

---

## Display Controller and VRAM Pipeline

The display controller manages graphical frame delivery and pixel buffers for the 128x128 LCD screen. It is implemented in `src/emulator/peripherals/display.rs` via the `DisplayController` struct `[src/emulator/peripherals/display.rs:14-26]()`.

```rust
pub struct DisplayController {
    pub ctrl: u32,
    pub fb_base_addr: u32,
    pub width: usize,
    pub height: usize,
    pub vram: Vec<u16>, // 128x128 RGB565 buffer
    pub is_enabled: bool,
    pub dirty: bool,
    pub trames: u64,
}
```

The panel data register destination is fixed at `PANNEAU_DONNEES` (`0x4000_E01C`), which acts as the target address for bulk trame transfers initiated by the DMA controller (`DmaController`) `[src/emulator/peripherals/display.rs:6-12]`, `[src/emulator/peripherals/dma.rs:1-13]()`. 

During emulation, `DisplayController::recevoir_trame` receives complete RGB565 pixel frames pushed by DMA transfers, copying them directly into `vram` and incrementing the `trames` frame counter `[src/emulator/peripherals/display.rs:82-93]()`. The UI layer extracts an RGBA buffer using `get_rgba_buffer` for rendering via `egui` `[src/emulator/peripherals/display.rs:110-119]()`. Diagnostic tools such as `examples/ecran_probe.rs` intercept execution at PRAM addresses to dump VRAM buffers into PPM image files for debugging display initialization `[examples/ecran_probe.rs:1-136]()`.

```mermaid
graph TD
    Firmware["Firmware PRAM Code"] -->|Programs DMA channel| DmaCtrl[DmaController]
    DmaCtrl -->|Transfers RGB565 pixels| PanelData[PANNEAU_DONNEES 0x4000E01C]
    PanelData -->|recevoir_trame| DispCtrl[DisplayController]
    DispCtrl -->|vram buffer| EguiUI["egui UI Layer / ecran_probe.rs"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Display Controller VRAM Pipeline and DMA Integration*

Sources: `src/emulator/peripherals/display.rs:1-120`, `src/emulator/peripherals/dma.rs:1-13`, `examples/ecran_probe.rs:1-136`

---

## Timing Subsystem: `SnSysRegisters`, PLL and Seconds Counter

System timekeeping, PLL lock sequences, and real-time clock counters are managed by `SnSysRegisters` located in the `SN_SYS0` memory zone (`0x45000000`) `[src/emulator/peripherals/snsys.rs:10-36]()`.

```rust
pub struct SnSysRegisters {
    regs: BTreeMap<u32, u32>,
    pll_locked: bool,
    pub secondes: u32,
    reste: u64,
    pub reveil_demande: bool,
}
```

The core frequency is anchored at `CYCLES_PAR_SECONDE` (96 MHz), driven by the firmware programming its SysTick timer to 95,999 cycles per millisecond `[src/emulator/peripherals/snsys.rs:3-8]()`. The free-running seconds counter is hosted at offset `COMPTEUR_SECONDES` (`0x304`), which is polled by the firmware's date subsystem (`ldr r0, [0x45000304]`) `[src/emulator/peripherals/snsys.rs:17-41]()`. 

When `SnSysRegisters::tick` accumulates CPU cycles exceeding `CYCLES_PAR_SECONDE`, `secondes` increments by one `[src/emulator/peripherals/snsys.rs:102-108]()`. It also checks the hardware alarm comparator (`ALARME` at `0x230`), triggering `declencher_reveil` when the elapsed time crosses the scheduled wakeup deadline `[src/emulator/peripherals/snsys.rs:81-119]()`.

Sources: `src/emulator/peripherals/snsys.rs:1-160`

---

## Periodic Tick and General Timers (`TicSysteme`)

To facilitate reverse engineering and testing without fully emulating complex unmapped peripherals, Capybara includes an auxiliary periodic tick generator defined in `src/emulator/peripherals/tic.rs` `[src/emulator/peripherals/tic.rs:1-43]()`.

```rust
pub struct TicSysteme {
    pub irq: u32,
    pub periode: u64,
    cycles: u64,
}
```

`TicSysteme` remains dormant unless enabled via the `SONIX_TIC` environment variable (formatted as `irq:periode_en_cycles`) `[src/emulator/peripherals/tic.rs:4-10]()`. During each execution step, `TicSysteme::tick` accumulates core cycles and fires a specified interrupt (`irq`) into the NVIC once `periode` elapses `[src/emulator/peripherals/tic.rs:30-42]()`. This mechanism validates interrupt-driven clock routines and sleep-mode recovery paths.

Sources: `src/emulator/peripherals/tic.rs:1-43`

---

# Page: Power, ADC, SPI, USB and Fuses

# Power, ADC, SPI, USB and Fuses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dump_firmware.rs](examples/dump_firmware.rs)
- [examples/veille_probe.rs](examples/veille_probe.rs)
- [src/emulator/peripherals/adc.rs](src/emulator/peripherals/adc.rs)
- [src/emulator/peripherals/pmu.rs](src/emulator/peripherals/pmu.rs)
- [src/emulator/peripherals/spi.rs](src/emulator/peripherals/spi.rs)
- [src/emulator/peripherals/usb.rs](src/emulator/peripherals/usb.rs)
- [src/emulator/peripherals/xip.rs](src/emulator/peripherals/xip.rs)

</details>



## Purpose and Scope
This wiki page details the emulation of core system power management, analog-to-digital conversion, synchronous serial communication, USB connectivity, and XIP (eXecute-In-Place) memory remapping peripherals within the Sonix SNC73410 SoC architecture. These hardware components handle low-power sleep states, battery voltage monitoring, display/flash communication, host software synchronization, and firmware cache window control.

---

## Power Management Unit (PMU)

The Power Management Unit controls SoC sleep states, deep power-down modes, wakeup interrupt routing, and pin state retention across power transitions. 

The core state is managed by `PmuController`, which tracks control configurations, status registers, wakeup source masks, and I/O latch masks across ports `P0`, `P1`, and `P2` [src/emulator/peripherals/pmu.rs:10-20]().

### PMU Registers and State
The PMU handles MMIO requests within its mapped window, exposing registers for control (`CTRL`), status (`STATUS`), wakeup enabling (`WAKEUP_EN`), and pin latches [src/emulator/peripherals/pmu.rs:1-89]().

- `PMU_CTRL` (`0x00`): Manages sleep modes. Writing non-zero values to the lower bits activates deep sleep or deep power-down states [src/emulator/peripherals/pmu.rs:59-65]().
- `PMU_STATUS` (`0x04`): Exposes wakeup flags such as RTC alarms (`FLAG_RTC`), wake pins (`FLAG_WAKEUP_PIN`), and general wakeup interrupts (`FLAG_WAKEUP_INT`) [src/emulator/peripherals/pmu.rs:37-40](). Writing `1` to bits clears the corresponding flags [src/emulator/peripherals/pmu.rs:66-69]().
- `PMU_WAKEUP_EN` (`0x08`): Configures active wakeup sources (defaulting to RTC and pin inputs active) [src/emulator/peripherals/pmu.rs:27]().
- `PMU_IO_LATCH_P0/P1/P2` (`0x0C`, `0x10`, `0x14`): Manages input/output retention masks for ports 0, 1, and 2 during sleep [src/emulator/peripherals/pmu.rs:7-9]().

Wakeup triggers update the status flags and clear the `deep_sleep_active` boolean via `declencher_reveil_broche()` and `declencher_reveil_rtc()` [src/emulator/peripherals/pmu.rs:78-89](). These routines are validated by auxiliary simulation harnesses such as `veille_probe.rs` [examples/veille_probe.rs:78-89]().

Sources: `src/emulator/peripherals/pmu.rs`, `examples/veille_probe.rs`

---

## SAR ADC Battery Pile

The Successive Approximation Register Analog-to-Digital Converter (SAR ADC) provides voltage measurement capabilities, predominantly utilized by firmware to monitor battery levels. Two instances reside on the bus at base addresses `0x4000A000` and `0x4000B000` [src/emulator/peripherals/adc.rs:1-45]().

### SAR ADC Implementation
Because no physical analog hardware is attached during emulation, conversions complete instantaneously. Setting the channel register immediately sets the completion flag [src/emulator/peripherals/adc.rs:14-16]().

- `SarAdc` struct state:
  - `channel`: Active conversion channel selected by firmware [src/emulator/peripherals/adc.rs:19]().
  - `converted`: Boolean flag indicating whether conversion results are ready [src/emulator/peripherals/adc.rs:21]().
  - `valeur`: Result value returned in low bits of the status register [src/emulator/peripherals/adc.rs:28](). Initialized to `PILE_PLEINE` (`0x0C00`) or overridden via the `SONIX_ADC` environment variable [src/emulator/peripherals/adc.rs:32-43]().

Firmware polls the ADC status using a pattern that writes the channel and checks bit 6 (`STATUS_DONE`) of the status register at offset `0x14` [src/emulator/peripherals/adc.rs:3-15]() [src/emulator/peripherals/adc.rs:48-50]().

Sources: `src/emulator/peripherals/adc.rs`

---

## SPI Master Controller

The SPI0 master controller (`SN_SPI_Type` at `0x4000E000`) manages synchronous serial communication, serving as the primary transport for display frame updates and external peripheral interactions [src/emulator/peripherals/spi.rs:1-12]().

### SPI Registers and FIFOs
The `SpiController` maintains separate transmit and receive queues alongside clock dividers and status masks [src/emulator/peripherals/spi.rs:13-24]().

- `CTRL` (`0x00`): Configuration for SPI enable, master mode, clock polarity (`CPOL`), phase (`CPHA`), and data frame width (8/16-bit) [src/emulator/peripherals/spi.rs:6-6]() [src/emulator/peripherals/spi.rs:70]().
- `CLKDIV` (`0x04`): Baud rate clock frequency divider [src/emulator/peripherals/spi.rs:7]() [src/emulator/peripherals/spi.rs:71]().
- `STAT` (`0x08`): Read-only status flags including `TXEMPTY` (bit 0), `TXFULL` (bit 1), `RXEMPTY` (bit 2), `RXFULL` (bit 3), and `BUSY` (bit 4) [src/emulator/peripherals/spi.rs:8]() [src/emulator/peripherals/spi.rs:51-56]().
- `DATA` (`0x1C`): FIFO data register. Writes append to `tx_fifo` (capped at 1034 entries) and increment `total_octets_emis`, while reads pop from `rx_fifo` [src/emulator/peripherals/spi.rs:11-12]() [src/emulator/peripherals/spi.rs:60-63]() [src/emulator/peripherals/spi.rs:76-83]().

Sources: `src/emulator/peripherals/spi.rs`

---

## USB Controller

The official Sonix USB controller (`0x40007000`) provides integrated USB CDC/HID emulation to facilitate direct communication with third-party transfer and diagnostic utilities [src/emulator/peripherals/usb.rs:1-7]().

### USB Architecture and Endpoints
The `UsbController` struct implements serialisation and persistent state management for control and data endpoints [src/emulator/peripherals/usb.rs:17-33]().

```rust
pub struct UsbController {
    pub ctrl: u32,
    pub int_en: u32,
    pub int_stat: u32,
    pub dev_addr: u32,
    pub ep0_csr: u32,
    pub ep0_count: u32,
    pub ep1_csr: u32,
    pub ep1_count: u32,
    pub ep0_rx: VecDeque<u8>,
    pub ep0_tx: VecDeque<u8>,
    pub ep1_rx: VecDeque<u8>,
    pub ep1_tx: VecDeque<u8>,
    pub est_connecte: bool,
}
```

- Control and Status Registers:
  - `USB_CTRL` (`0x00`): Device validation and connection signal [src/emulator/peripherals/usb.rs:9]() [src/emulator/peripherals/usb.rs:87-90]().
  - `USB_INT_EN` (`0x04`) & `USB_INT_STAT` (`0x08`): Interrupt masks and status flags (bus reset, resume, endpoint transactions) [src/emulator/peripherals/usb.rs:10-11]() [src/emulator/peripherals/usb.rs:91-92]().
  - `USB_DEV_ADDR` (`0x0C`): Assigned USB device address (7-bit mask) [src/emulator/peripherals/usb.rs:12]() [src/emulator/peripherals/usb.rs:93]().
  - `EP0_CSR` / `EP0_COUNT` (`0x10`, `0x14`): Control endpoint 0 management [src/emulator/peripherals/usb.rs:13-14]() [src/emulator/peripherals/usb.rs:94]() [src/emulator/peripherals/usb.rs:70]().
  - `EP1_CSR` / `EP1_COUNT` (`0x20`, `0x24`): Data/CDC endpoint 1 management [src/emulator/peripherals/usb.rs:15-16]() [src/emulator/peripherals/usb.rs:95]() [src/emulator/peripherals/usb.rs:72]().
  - `EP0_FIFO` (`0x30`) & `EP1_FIFO` (`0x34`): Direct FIFO data portals for packet streaming [src/emulator/peripherals/usb.rs:73-80]() [src/emulator/peripherals/usb.rs:96-106]().

External host software injects packets via `injecter_paquet_externe()` (which sets the EP1 RX interrupt flag), and firmware output packets are drained via `extraire_paquets_emis()` [src/emulator/peripherals/usb.rs:111-122]().

Sources: `src/emulator/peripherals/usb.rs`

---

## XIP Control Registers and Flash Mapping

The eXecute-In-Place (XIP) cache window controller resides at base address `0x4002F000` [src/emulator/peripherals/xip.rs:1-7]().

### XipController Implementation
The 1 MB memory window located at `0x10000000` is dynamically relocatable rather than pinned to the beginning of the flash memory space [src/emulator/peripherals/xip.rs:3-7](). Firmware writes a base offset derived from its boot-info block into `BASE` (`0x04`) and enables the window by writing to `CTRL` (`0x00`) [src/emulator/peripherals/xip.rs:6-7]() [src/emulator/peripherals/xip.rs:45-50]().

- Struct Fields:
  - `ctrl`: Control register (`0x00`) [src/emulator/peripherals/xip.rs:10]()
  - `base`: Flash base address mapped to the start of the cache window within the `0x60000000` space [src/emulator/peripherals/xip.rs:11-12]()
- Helper Methods:
  - `flash_offset(&self, window_offset: u32) -> usize`: Computes the absolute physical flash offset corresponding to an address inside the cached window [src/emulator/peripherals/xip.rs:28-31]().
  - `is_enabled(&self) -> bool`: Verifies whether XIP translation is active [src/emulator/peripherals/xip.rs:33-35]().

Sources: `src/emulator/peripherals/xip.rs`

---

## Architecture to Code Entity Mapping

The following diagram bridges system-level hardware categories to their respective Rust implementations within the codebase.

```mermaid
graph TD
    sub5["Hardware / Subsystem"] -->|Implemented By| struct5[Code Entity]
    sub1["PMU Deep Sleep & Wakeup"] -->|Mapped To| PmuController["src/emulator/peripherals/pmu.rs:PmuController"]
    sub2["SAR ADC Battery Pile"] -->|Mapped To| SarAdc["src/emulator/peripherals/adc.rs:SarAdc"]
    sub3["SPI Master Controller"] -->|Mapped To| SpiController["src/emulator/peripherals/spi.rs:SpiController"]
    sub4["USB Controller CDC/HID"] -->|Mapped To| UsbController["src/emulator/peripherals/usb.rs:UsbController"]
    sub5["XIP Cache Window"] -->|Mapped To| XipController["src/emulator/peripherals/xip.rs:XipController"]
```
Sources: `src/emulator/peripherals/pmu.rs`, `src/emulator/peripherals/adc.rs`, `src/emulator/peripherals/spi.rs`, `src/emulator/peripherals/usb.rs`, `src/emulator/peripherals/xip.rs`

---

## Peripheral Register Access Data Flow

The data flow for MMIO read and write interactions passing through the peripheral controllers is illustrated below.

```mermaid
graph TD
    Bus["MachineBus"] -->|MMIO Offset Match| Dispatcher["Peripheral Matcher"]
    Dispatcher -->|"0x40000000 range"| PMU["PmuController::read_reg / write_reg"]
    Dispatcher -->|"0x4000A000 range"| ADC["SarAdc::read_reg / write_reg"]
    Dispatcher -->|"0x4000E000 range"| SPI["SpiController::read_reg / write_reg"]
    Dispatcher -->|"0x40007000 range"| USB["UsbController::read_reg / write_reg"]
    Dispatcher -->|"0x4002F000 range"| XIP["XipController::flash_offset"]
    
    PMU -->|State Update| DeepSleep["deep_sleep_active / Wake Flags"]
    ADC -->|Instant Conversion| ConvDone["SAR Done & Battery Value"]
    SPI -->|FIFO Queue Push/Pop| SpiFifo["tx_fifo / rx_fifo"]
    USB -->|CDC Packet Drain| UsbFifo["ep1_rx / ep1_tx"]
    XIP -->|Address Translation| FlashMap["Physical Flash Offset"]
```
Sources: `src/emulator/peripherals/pmu.rs`, `src/emulator/peripherals/adc.rs`, `src/emulator/peripherals/spi.rs`, `src/emulator/peripherals/usb.rs`, `src/emulator/peripherals/xip.rs`

---

# Page: State, Saves and Snapshots

# State, Saves and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)
- [src/emulator/sauvegarde.rs](src/emulator/sauvegarde.rs)

</details>



## Purpose and Scope

This section covers the persistence layers of the Capybara emulator, separating debug-oriented execution state capture from user-facing persistent save slots. Debug snapshots and the history ring buffer allow developers to capture and rollback machine state during debugging. Conversely, game saves (`Sauvegarde`) persist virtual flash modifications and hardware real-time clock state to disk, allowing Tamagotchi sessions to survive across application restarts.

---

## 4.1 Snapshots & History (Instantane / Historique)

Snapshots (`Instantane`) provide a point-in-time capture of the `Machine` runtime, including CPU registers (`Registers`), NVIC state, internal SRAM (`sram`), peripheral memory (`pram`), and modified flash pages (`pages_flash`) [src/emulator/etat.rs:19-41]. To avoid serializing the entire 16 MB flash ROM on every state capture, snapshots only record pages tracked by the dirty page mechanism [src/emulator/etat.rs:3-8].

The `Historique` structure maintains a ring buffer of automatic snapshots taken at configurable instruction intervals (`ecart`) [src/emulator/etat.rs:144-167]. This serves as a rollback buffer to inspect errors or unexpected execution paths retroactively.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Machine[("Machine")] -->|instantane()| Instantane["Instantane (src/emulator/etat.rs:19)"]
    Instantane --> CpuRegs["Registers (src/emulator/etat.rs:28)"]
    Instantane --> Nvic["Nvic (src/emulator/etat.rs:29)"]
    Instantane --> PramSram["pram & sram (src/emulator/etat.rs:24-25)"]
    Instantane --> FlashPages["pages_flash BTreeMap (src/emulator/etat.rs:27)"]
    Historique["Historique (src/emulator/etat.rs:144)"] -->|deque| Instantane
    Machine -->|restaurer()| Instantane
    
    subnl["Natural Language Space"]
    MachineText["Active Emulator Instance"] -.-> Machine
    SnapshotText["Execution State Snapshot"] -.-> Instantane
    RollbackText["Automatic Rollback Ring Buffer"] -.-> Historique
```
Sources: `src/emulator/etat.rs:19-41`, `src/emulator/etat.rs:144-167`, `src/emulator/etat.rs:43-124`

For details, see [Snapshots & History (Instantane / Historique)](#4.1).

---

## 4.2 Save Slots & Recovery Points

Persistent saves (`Sauvegarde`) mimic physical hardware persistence by storing modified flash sectors (`pages` in a `BTreeMap`) along with system time synchronization data (`compteur`, `alarme`, and `registres_systeme`) [src/emulator/sauvegarde.rs:40-55]. These files use the `.tamasave` extension and are indexed by firmware image fingerprints [src/emulator/sauvegarde.rs:16-32].

The `Machine` struct monitors write activity via `sauvegarde_a_ecrire()`, triggering disk serialization when flash pages change without requiring full ROM inspection [src/emulator/mod.rs:147-149]. Upon reloading a save slot via `ouvrir_sauvegarde()`, the emulator applies the saved flash pages and fast-forwards the hardware seconds counter (`snsys`) to account for elapsed real-world time [src/emulator/mod.rs:156-169], [src/emulator/sauvegarde.rs:136-151].

```mermaid
graph TD
    subcode["Code Entity Space"]
    Machine[("Machine (src/emulator/mod.rs:49)")] -->|sauvegarde_a_ecrire()| DirtyCheck["Flash Revision Check (src/emulator/mod.rs:147)"]
    DirtyCheck -->|ouvrir_sauvegarde()| SauvegardeReader["Sauvegarde::lire() (src/emulator/sauvegarde.rs:114)"]
    SauvegardeReader -->|appliquer()| FlashInject["Flash Pages & SysRegisters (src/emulator/sauvegarde.rs:121)"]
    FlashInject --> TimeSync["remettre_l_horloge() (src/emulator/sauvegarde.rs:136)"]

    subnl["Natural Language Space"]
    ActiveMachine["Runtime Emulator"] -.-> Machine
    SaveFile["Disk Save Slot (.tamasave)"] -.-> SauvegardeReader
    TimeRecovery["RTC Real-Time Compensation"] -.-> TimeSync
```
Sources: `src/emulator/mod.rs:147-177`, `src/emulator/sauvegarde.rs:40-55`, `src/emulator/sauvegarde.rs:114-151`

For details, see [Save Slots & Recovery Points](#4.2).

---

# Page: Snapshots & History (Instantane / Historique)

# Snapshots & History (Instantane / Historique)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/inspect_snapshots.rs](examples/inspect_snapshots.rs)
- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)

</details>



The persistence and time-travel subsystem of `capybara` manages instant state capture (`Instantane`) and a rollback ring buffer (`Historique`) [src/emulator/etat.rs:1-8](). Because emulating an ARMv7-M device running a full firmware image involves handling large blocks of memory (such as 16 MB of SPI flash), snapshots employ an incremental encoding strategy that avoids duplicating unchanged flash blocks.

Sources: `src/emulator/etat.rs:1-8`

## Incremental Snapshot Encoding (`Instantane`)

The `Instantane` struct represents a complete freeze of the emulator state at a specific point in execution [src/emulator/etat.rs:19-41](). Instead of cloning the entire 16 MB SPI flash ROM on every snapshot, `capybara` tracks modified memory blocks using page granularity.

A flash page is defined as `PAGE_FLASH` (4096 bytes / `0x1000`) [src/emulator/etat.rs:16-17](). When the firmware writes to flash, the underlying flash driver marks those pages as dirty (`pages_salies`) [src/emulator/etat.rs:46-47](). 

When `Machine::instantane()` is invoked, it constructs an `Instantane` containing:
- Execution cycle count (`cycles`) [src/emulator/etat.rs:23]().
- Complete PRAM and SRAM memory contents (`pram`, `sram`) [src/emulator/etat.rs:24-25]().
- A sparse `BTreeMap<usize, Vec<u8>>` (`pages_flash`) mapping dirty page indices to their contents [src/emulator/etat.rs:26-27]().
- CPU registers (`regs`) and NVIC state (`nvic`) [src/emulator/etat.rs:28-29]().
- Peripheral states (`periph`) and console buffer (`console`) [src/emulator/etat.rs:31-32]().
- Firmware path identification (`firmware`) [src/emulator/etat.rs:34-41]().

Title: "Snapshot Capture Data Flow"
```mermaid
graph TD
  subgraph CodeEntitySpace["Code Entity Space"]
    Machine["Machine"]
    Instantane["Instantane"]
    SpiFlash["SpiFlash"]
    PramSram["pram / sram"]
    CpuRegs["cpu.regs / nvic"]
  end

  Machine -->|"calls instantane()"| Instantane
  SpiFlash -->|"collects pages_salies"| Instantane
  PramSram -->|"clones data"| Instantane
  CpuRegs -->|"clones state"| Instantane
```
*Figure 1: Data flow mapping for `Machine::instantane()` capturing sparse flash and core runtime states.*

Sources: `src/emulator/etat.rs:16-67`, `src/emulator/mod.rs:49-101`

## Flash Page Tracking & Restoration

Restoring an instant state via `Machine::restaurer()` reverses the capture process while correctly maintaining state consistency across dynamic flash writes [src/emulator/etat.rs:69-124]().

When `Machine::restaurer()` runs:
1. Audio voice tracking pointers (`self.voix`) are cleared because SRAM addresses have changed [src/emulator/etat.rs:75-77]().
2. The union of currently soiled pages and snapshot pages is computed [src/emulator/etat.rs:83-90]().
3. For each page in the union, data is restored from the snapshot's `pages_flash` map if present; otherwise, it falls back to the reference flash image (`self.bus.flash.reference`) [src/emulator/etat.rs:97-107](). This prevents post-snapshot saves from leaking past a rollback.
4. PRAM, SRAM, CPU registers, NVIC, cycle count, peripherals, and console output are overwritten from the `Instantane` payload [src/emulator/etat.rs:112-120]().
5. The display controller is marked dirty (`self.periph.display.dirty = true`) to force a full frame redraw [src/emulator/etat.rs:121-123]().

Title: "Snapshot Restoration Pipeline"
```mermaid
graph TD
  subgraph CodeEntitySpace["Code Entity Space"]
    Restaurer["Machine::restaurer()"]
    InstantaneInput["Instantane"]
    FlashData["bus.flash.data"]
    FlashRef["bus.flash.reference"]
    Display["periph.display"]
  end

  Restaurer -->|"reads pages_flash"| InstantaneInput
  InstantaneInput -->|"present in map"| FlashData
  InstantaneInput -->|"absent in map"| FlashRef
  Restaurer -->|"sets dirty = true"| Display
```
*Figure 2: Restoration data flow in `Machine::restaurer()` managing dirty flash page reconciliation and display invalidation.*

Sources: `src/emulator/etat.rs:69-124`

## Rollback Ring Buffer (`Historique`)

To assist with debugging firmware lockups and freezes, `capybara` implements a rollback ring buffer (`Historique`) [src/emulator/etat.rs:144-168](). 

The `Historique` struct manages a `VecDeque<Instantane>` constrained by a maximum `profondeur` (depth, default 12) [src/emulator/etat.rs:149-161](). It captures periodic snapshots based on an execution step `ecart` (gap, default 50,000,000 cycles, representing roughly two seconds of emulation time) [src/emulator/etat.rs:152-165](). 

This ring buffer acts as a safety net, allowing users to step backward in execution history without manual save slot management.

Sources: `src/emulator/etat.rs:144-171`

## Serialization & File Persistence

Instantanes are serialized to disk using `serde` in a JSON text format (`.tamastate` files) via `Instantane::ecrire()` and `Instantane::lire()` [src/emulator/etat.rs:20-21, 126-142](). Although verbose for binary byte arrays, JSON provides readability and zero external binary format dependencies. Each snapshot file weighs approximately 1 MB, which is lightweight for debugging and analysis tooling (such as `examples/inspect_snapshots.rs`) [src/emulator/etat.rs:129-131, examples/inspect_snapshots.rs:1-46]().

Sources: `src/emulator/etat.rs:20-41, 126-142`, `examples/inspect_snapshots.rs:1-46`

---

# Page: Save Slots & Recovery Points

# Save Slots & Recovery Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/screenshots/recovery-points.png](assets/screenshots/recovery-points.png)
- [src/emulator/reprises.rs](src/emulator/reprises.rs)
- [src/emulator/sauvegarde.rs](src/emulator/sauvegarde.rs)
- [src/web.rs](src/web.rs)

</details>



This page documents the persistence and history mechanisms in Capybara, specifically focusing on console save slots (`.tamasave`) handled by `src/emulator/sauvegarde.rs` and the time-indexed recovery points journal (`.tamastate`) handled by `src/emulator/reprises.rs`. These systems maintain game progression, save state disk storage, real-time clock synchronization during offline periods, and automated throttling of background writes.

Sources: `src/emulator/sauvegarde.rs:1-17`, `src/emulator/reprises.rs:1-15` [src/emulator/sauvegarde.rs:1-17](), [src/emulator/reprises.rs:1-15]()

---

## 1. Persistent Save Slots (`.tamasave`)

Unlike raw emulator snapshots (which capture the entire Cortex-M core, RAM, and peripheral state for debugging), a persistent save (`Sauvegarde`) isolates only the persistent flash memory regions modified by the game firmware, alongside the hardware real-time clock (`SnSysRegisters`) [src/emulator/sauvegarde.rs:1-8](). This mirrors a physical Tamagotchi device where removing the batteries preserves NVRAM/flash state and RTC registers.

### File Format & Constants
Save files utilize the `.tamasave` extension [src/emulator/sauvegarde.rs:29]() and are segregated by ROM/firmware dump fingerprints since different device editions feature unique layouts and flash mappings [src/emulator/sauvegarde.rs:13-16](). 

- `MAGIE`: The byte sequence `b"TAMASAVE"` used to validate file headers [src/emulator/sauvegarde.rs:24-25]().
- `VERSION`: Set to `3` [src/emulator/sauvegarde.rs:26-27]().
- `EMPLACEMENT_PAR_DEFAUT`: Default slot identifier `"partie"` [src/emulator/sauvegarde.rs:30-31]().

### The `Sauvegarde` Structure
The `Sauvegarde` struct encapsulates serialized flash pages, wall-clock metadata, and power-domain registers [src/emulator/sauvegarde.rs:40-55]():

```rust
pub struct Sauvegarde {
    pub pages: BTreeMap<usize, Vec<u8>>,
    pub horodatage: u64,
    pub compteur: u32,
    pub alarme: u32,
    pub statut_alarme: u32,
    pub registres_systeme: Vec<(u32, u32)>,
}
```

- `pages`: A sparse collection of modified flash 4KB pages mapped by page index [src/emulator/sauvegarde.rs:9-11,42]().
- `horodatage`: Unix timestamp (seconds since 1970) captured at write time [src/emulator/sauvegarde.rs:43-44]().
- `compteur`: Console seconds counter from the `SN_SYS0` hardware block (`0x45000304`) [src/emulator/sauvegarde.rs:37,45-46]().
- `alarme` & `statut_alarme`: Alarm comparator (`0x45000230`) and status register (`0x45000234`) ensuring wake-up scheduling functions correctly upon reload [src/emulator/sauvegarde.rs:47-50]().
- `registres_systeme`: Persistent power/system register pairs (`SnSysRegisters`) retained across deep sleep [src/emulator/sauvegarde.rs:51-54]().

### Capture and Application Flow
When capturing state via `Sauvegarde::depuis(machine: &Machine)`, Capybara iterates over dirty flash pages (`machine.bus.flash.pages_salies`) and serializes active `SN_SYS` registers [src/emulator/sauvegarde.rs:67-106](). If the alarm was uncommitted during closure, it forces an immediate wake-up trigger so re-opening the application restores the Tamagotchi's active state rather than prompting a factory reset [src/emulator/sauvegarde.rs:79-88]().

Applying a save (`Sauvegarde::appliquer(&mut machine)`) copies the stored flash pages back into `machine.bus.flash.data`, flags them as dirty (`pages_salies`), and advances the internal RTC counter by the elapsed real-world time (`maintenant() - self.horodatage`) [src/emulator/sauvegarde.rs:114-151]().

Sources: `src/emulator/sauvegarde.rs:24-151` [src/emulator/sauvegarde.rs:24-151]()

---

## 2. Recovery Points Journal (`.tamastate`)

While save slots preserve explicit user progress, the recovery journal (`Journal`) acts as an automated rollback buffer for the player [src/emulator/reprises.rs:1-15](). It captures point-in-time snapshots (`Instantane`) to disk every minute, then prunes them over time [src/emulator/reprises.rs:5-7]().

### The `Journal` and `PointDeReprise`
The journal structure tracks an optional disk directory, a vector of indexed recovery points (`PointDeReprise`), and throttle timers [src/emulator/reprises.rs:77-84]():

```rust
pub struct PointDeReprise {
    pub quand: DateTime<Local>,
    pub cycles: u64,
    pub fichier: String,
}

pub struct Journal {
    dossier: Option<PathBuf>,
    points: Vec<PointDeReprise>,
    derniere_prise: Option<std::time::Instant>,
}
```

### Throttling and Pruning Cadence
- **Cadence**: `CADENCE` is set to 60 seconds (`std::time::Duration::from_secs(60)`) [src/emulator/reprises.rs:86-87]().
- **Max Age**: Points older than `age_maximal()` (12 hours) are purged [src/emulator/reprises.rs:90-92]().
- **Pruning Strategy (`pas_minimal`)**: Granular retention declines as snapshots age to conserve disk space [src/emulator/reprises.rs:98-106]():
  - Age $< 15$ minutes: Retain every point (minimum 55-second spacing) [src/emulator/reprises.rs:99-100]().
  - $15$ minutes $\le$ Age $< 1$ hour: Retain points spaced by 5 minutes [src/emulator/reprises.rs:101-102]().
  - Age $\ge 1$ hour: Retain points spaced by 30 minutes [src/emulator/reprises.rs:103-105]().

The journal scans and validates index files on startup via `Journal::ouvrir()`, discarding entries whose underlying `.tamastate` files were deleted externally [src/emulator/reprises.rs:119-135](). Throttled background collection occurs inside `Journal::suivre(machine)` which is invoked on every frame loop iteration [src/emulator/reprises.rs:157-181]().

Sources: `src/emulator/reprises.rs:1-181` [src/emulator/reprises.rs:1-181]()

---

## 3. Architecture & Data Flow

### Save Encoding and Clock Synchronization Architecture
The following diagram illustrates how the persistence layer interfaces with the emulator's `Machine`, extracting dirty flash sectors and syncing real-time clock registers.

```mermaid
graph TD
    subgraph "Code Entity Space"
        M["Machine"] --> B["FlashBus (pages_salies)"]
        M --> P["SnSysPeripherals (snsys)"]
        B --> S["Sauvegarde::depuis(&Machine)"]
        P --> S
        S --> F["Disk Storage (.tamasave)"]
        F --> A["Sauvegarde::appliquer(&mut Machine)"]
        A --> FB["Machine.bus.flash"]
        A --> RT["remettre_l_horloge()"]
    end

    subgraph "Natural Language Space"
        D["Active Tamagotchi RAM/Flash"] --> E["Dirty Page Collection"]
        E --> K["Persistent Save File"]
        K --> L["RTC Time Delta Calculation"]
    end

    style M fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `src/emulator/sauvegarde.rs:67-151` [src/emulator/sauvegarde.rs:67-151]()

### Recovery Journal Lifecycle & Pruning
The recovery journal manages automated background snapshots through time-based interval checking and tiered pruning.

```mermaid
graph TD
    subgraph "Code Entity Space"
        EM["Machine Runtime Loop"] --> J["Journal::suivre(&Machine)"]
        J --> CH["Check CADENCE (60s)"]
        CH -->|Elapsed| INST["Machine::instantane()"]
        INST --> DISK["Write .tamastate file"]
        DISK --> PRUNE["Journal::elaguer()"]
        PRUNE --> MIN["pas_minimal(age)"]
        MIN --> IDX["Update index.json"]
    end

    subgraph "Natural Language Space"
        T["Frame Tick"] --> T1["Throttle Filter"]
        T1 --> T2["Snapshot Serialization"]
        T2 --> T3["Tiered Age Pruning"]
    end

    style EM fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style MIN fill:none,stroke:#000,stroke-width:2px
```
Sources: `src/emulator/reprises.rs:86-181` [src/emulator/reprises.rs:86-181]()

---

## Summary of Key Functions and Structs

| Symbol Name | File Path | Role |
| :--- | :--- | :--- |
| `Sauvegarde` | `src/emulator/sauvegarde.rs` [src/emulator/sauvegarde.rs:40-55]() | Main struct holding sparse flash pages, timestamps, and power registers. |
| `Sauvegarde::depuis` | `src/emulator/sauvegarde.rs` [src/emulator/sauvegarde.rs:67-106]() | Collects dirty flash pages and prepares RTC alarm state from a running `Machine`. |
| `Sauvegarde::appliquer` | `src/emulator/sauvegarde.rs` [src/emulator/sauvegarde.rs:114-125]() | Restores flash pages to machine memory and invokes clock recalculation. |
| `Journal` | `src/emulator/reprises.rs` [src/emulator/reprises.rs:78-84]() | Manages disk-backed recovery journals and snapshot rotation. |
| `Journal::suivre` | `src/emulator/reprises.rs` [src/emulator/reprises.rs:157-181]() | Throttles and captures automated periodic recovery points during execution. |
| `pas_minimal` | `src/emulator/reprises.rs` [src/emulator/reprises.rs:98-106]() | Determines retention spacing rules based on recovery point age. |

Sources: `src/emulator/sauvegarde.rs:40-125`, `src/emulator/reprises.rs:78-181` [src/emulator/sauvegarde.rs:40-125](), [src/emulator/reprises.rs:78-181]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.rs](src/app.rs)

</details>



The User Interface module provides the graphical front-end for the Capybara emulator, built using `egui` and `eframe` [src/app.rs:1-2]. It acts as the interactive wrapper around the core emulation `Machine` [src/app.rs:9], rendering the virtual device shell, handling user inputs, presenting real-time debugging and inspection tools, and managing configuration states, skins, and internationalization. 

For details on each sub-system, refer to the child pages:
- [TamagotchiApp State Machine](#5.1)
- [Device Shell Rendering & Appearance](#5.2)
- [Debug & Inspection Panels](#5.3)
- [Audio, Localization and Web Bridge](#5.4)

---

## 5.1 TamagotchiApp State Machine

The top-level application state is governed by `TamagotchiApp` [src/app.rs:181], which coordinates between three primary execution modes (`Mode::Accueil`, `Mode::Jeu`, and `Mode::Inspection`) [src/app.rs:158-166] and a set of sidebar tabs (`Onglet`) [src/app.rs:134-150]. The state machine handles the core update loop, dynamic viewport clipping when tearing away the virtual console into a borderless window, emulation time-budgeting, and input arbitration between host keyboard/mouse events and emulated hardware button pins.

For deep technical details on modes, tabs, update loops, emulation budgeting, and input arbitration, see [TamagotchiApp State Machine](#5.1).

```mermaid
graph TD
    A["TamagotchiApp"] --> B["Mode::Accueil"]
    A --> C["Mode::Jeu"]
    A --> D["Mode::Inspection"]
    D --> E["Onglet::Console"]
    D --> F["Onglet::Uart"]
    D --> G["Onglet::Sauvegardes"]
    D --> H["Onglet::Inspection"]
    D --> I["Onglet::Personnalisation"]
    D --> J["Onglet::Aide"]

    subgraph "Code Entities"
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
    end
```
*Figure 1: UI State Machine mapping application modes and inspection tabs.*

Sources: `src/app.rs:134-187`

---

## 5.2 Device Shell Rendering & Appearance

The visual representation of the Sonix hardware consists of the `LcdPanel` render pipeline, alongside realistic shell skins (`Habillage`) encompassing the egg contour, protective cap, navigation wheel, and physical buttons [src/app.rs:146]. The rendering engine handles texture composition, alpha masking, zoom, rotation, and custom image framing parameters (`Cadrage`) [src/app.rs:47-57] to allow users to fully customize the virtual device's appearance.

For details on the LCD render pipeline, contour composition, and skinning masks, see [Device Shell Rendering & Appearance](#5.2).

```mermaid
graph LR
    M["Machine"] --> LP["LcdPanel"]
    LP --> FB["FrameBuffer"]
    SK["Habillage"] --> RC["SkinComposite"]
    FB --> RC
    RC --> UI["egui::CentralPanel"]

    subgraph "Code Entities"
    M
    LP
    FB
    SK
    RC
    UI
    end
```
*Figure 2: Rendering pipeline and frame composition flow.*

Sources: `src/app.rs:13-146`

---

## 5.3 Debug & Inspection Panels

When operating in `Mode::Inspection` [src/app.rs:165], the user interface exposes a suite of hardware diagnostic tools. These include the `CpuPanel` for core registers, `DisasmPanel` for Thumb-16/32 disassembly, `MemoryPanel` for hex inspection [src/app.rs:13], console diagnostics, UART streaming logs, keybinding configuration panels, and embedded help documentation [src/app.rs:134-150]. These panels are isolated within dedicated tabs to avoid rendering overhead during standard gameplay.

For information on CPU state inspection, disassembly views, memory hex editing, and console/UART tracing, see [Debug & Inspection Panels](#5.3).

Sources: `src/app.rs:13-150`

---

## 5.4 Audio, Localization and Web Bridge

The user interface integrates peripheral support services outside the core rendering loop. The `AudioEngine` handles buzzer sound synthesis [src/app.rs:8], while the internationalization layer (`I18n`) manages English and French dictionaries [src/app.rs:12]. Additionally, a lightweight local HTTP server mirrors screen state for web clients, complementing system tray integration and background update checks.

For details on buzzer synthesis, i18n dictionaries, local HTTP server sharing, and system tray integration, see [Audio, Localization and Web Bridge](#5.4).

Sources: `src/app.rs:8-12`

---

# Page: TamagotchiApp State Machine

# TamagotchiApp State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.rs](src/app.rs)

</details>



## Purpose and Scope

This page documents the main application state machine implemented in `TamagotchiApp` (`src/app.rs`). It covers the lifecycle states (`Mode`), side-panel tabs (`Onglet`), the main frame update loop, emulation time-budgeting and frame pacing, keyboard/mouse input arbitration mapped to hardware buttons, and window clipping/viewport configurations for borderless shell rendering.

Sources: `[src/app.rs:1-187]()`

---

## 1. Application Modes and Panel Tabs

The GUI state machine revolves around two primary enumerations defined in `src/app.rs`: `Mode` (governing the overall window presentation and whether the emulation runs inside a full inspection workspace or a streamlined device shell) and `Onglet` (governing the active tab within the inspection panel).

### Modes (`Mode`)

- `Mode::Accueil`: The initial launch screen where users can select firmware dumps, choose save slots, or initiate a new game session.
- `Mode::Jeu`: The borderless, minimal device shell mode. The window frame is hidden or stripped, displaying only the emulated console shell which can be dragged freely across the desktop. Heavy inspection panels are omitted to maximize performance.
- `Mode::Inspection`: The complete workspace view containing debugging tools, CPU registers, memory hex views, disassembly panels, and diagnostic logs.

### Tabs (`Onglet`)

When in `Mode::Inspection`, the side panel hosts several functional tabs represented by the `Onglet` enum:

- `Onglet::Console`: Firmware console output, speed controls, and execution diagnostics.
- `Onglet::Uart`: Serial link connection, capture management, and UART console interaction.
- `Onglet::Sauvegardes`: Recovery points and save slot management.
- `Onglet::Inspection`: Low-level CPU registers, memory inspection, and disassembly views. Rendering these items is deferred to this tab to avoid wasting CPU cycles during active gameplay.
- `Onglet::Personnalisation`: Device shell skinning and background image framing configurations.
- `Onglet::Aide`: User manual and project links.

```mermaid
graph TD
    sub:AppStates["Application State Machine"]
    Accueil["Mode::Accueil\n[src/app.rs:159-166]()"]
    Jeu["Mode::Jeu\n[src/app.rs:159-166]()"]
    Inspection["Mode::Inspection\n[src/app.rs:159-166]()"]
    
    Accueil -->|"Start/Load Dump"| Jeu
    Jeu -->|"Open Inspector"| Inspection
    Inspection -->|"Return to Game"| Jeu
    Inspection -->|"Quit to Menu"| Accueil
    Jeu -->|"Quit to Menu"| Accueil
```

Sources: `[src/app.rs:134-166]()`

---

## 2. Update Loop & Emulation Budgeting

The core update routine runs inside the `eframe::App::update` implementation for `TamagotchiApp`. It synchronizes real-world wall-clock time with the ARMv7-M core clock via a budgeting mechanism.

1. **Delta Time Measurement**: The loop measures the elapsed time (`dt`) since the last frame using egui's context frame time.
2. **Emulation Step Budget**: Based on the target CPU frequency (configured around the SNC73410 clock specs) and the elapsed `dt`, the update loop calculates how many instruction cycles or steps the `Machine` must execute (`[src/emulator.rs]()`).
3. **Pacing and Throttling**: To prevent runaway loops when vsync is disabled or when running faster than real-time, cycles are budgeted per frame. If emulation runs ahead, execution yields or waits for the next frame boundary.
4. **Audio Synchronization**: The emulation cycle counts drive audio buffer generation in `AudioEngine` (`[src/audio.rs]()`), ensuring buzzer tones match hardware tick rates.

Sources: `[src/app.rs:1-187](), [src/emulator.rs]()`

---

## 3. Input Arbitration

User inputs from keyboard events and mouse interactions are intercepted by the GUI layer and arbitrated into hardware state changes before being forwarded to the emulated machine's GPIO pins, button matrix, or encoder wheel (`[src/emulator.rs]()`).

- **Keybindings**: Specific keyboard keys (mapped via `egui::Key`) correspond to physical Tamagotchi buttons (Left, Middle, Right) and the physical scroll wheel (`Molette`).
- **Input Filtering**: When text input fields (such as save slot naming or custom image search boxes) are focused, gameplay keybindings are suppressed to prevent accidental hardware triggers while typing.
- **Mouse Wheel / Gestures**: Scroll actions over the device shell translate directly to encoder wheel pulses consumed by the SNC73410 GPIO/interrupt subsystems.

```mermaid
graph TD
    InputSource["egui Input Events\n[src/app.rs:1-187]()"]
    TextFocus{"Text Input Focused?"}
    Arbitrate["Input Arbitration Logic\n[src/app.rs:1-187]()"]
    MapButtons["Map Keys to Buttons/Wheel\n[src/emulator.rs]()"]
    Dispatch["Update Machine GPIO/Buttons\n[src/emulator.rs]()"]
    
    InputSource --> TextFocus
    TextFocus -->|"Yes"| Ignore["Suppress Gameplay Inputs"]
    TextFocus -->|"No"| Arbitrate
    Arbitrate --> MapButtons
    MapButtons --> Dispatch
```

Sources: `[src/app.rs:1-187](), [src/emulator.rs]()`

---

## 4. Window Clipping and Shell Rendering Integration

The presentation of the device varies significantly between `Mode::Jeu` and `Mode::Inspection`:

- **Viewport Management**: When transitioning between modes, `TamagotchiApp` updates the eframe viewport properties (`mode_applique`). In `Mode::Jeu`, window decorations (title bar, borders) are removed to give a floating widget appearance.
- **LcdPanel Rendering**: The LCD frame buffer is rendered via `LcdPanel` (`[src/ui/lcd.rs]()`), which handles texture uploads, scaling, aspect ratio maintenance, and post-processing filters (such as grid lines or shell masks).
- **Clipping Regions**: egui clipping rects ensure that panel-heavy inspections do not bleed into the LCD rendering pipeline, and vice versa, maintaining high frame rates.

Sources: `[src/app.rs:1-187](), [src/ui/lcd.rs]()`

---

# Page: Device Shell Rendering & Appearance

# Device Shell Rendering & Appearance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/screenshots/appearance-controls.png](assets/screenshots/appearance-controls.png)
- [assets/screenshots/appearance-paper.png](assets/screenshots/appearance-paper.png)
- [assets/screenshots/mask-example.png](assets/screenshots/mask-example.png)
- [src/gui/fond.rs](src/gui/fond.rs)
- [src/gui/mod.rs](src/gui/mod.rs)
- [src/ui/lcd_panel.rs](src/ui/lcd_panel.rs)

</details>



This page covers the device shell rendering pipeline and appearance customization system in `capybara`. It details how the egui-based interface simulates the physical Tamagotchi Paradise console (including the egg-shaped contour, scroll wheel, antenna, and tactile buttons) and how the `Habillage` skinning engine manages custom paper slips, cut-out masks, and layered image composition.

---

## 1. LcdPanel Render Pipeline & Input Mapping

The `LcdPanel` struct serves as the primary UI component responsible for drawing the device shell, managing touch/click states, polling button pins, and rendering the emulated LCD screen. 

Input handling distinguishes between brief clicks and sustained holds, which are critical for firmware features like menu navigation. This is modeled via `EtatBouton` and actual pin states via `Enfonces` [src/ui/lcd_panel.rs:14-30]():

```rust
pub struct LcdPanel;

#[derive(Default, Clone, Copy)]
pub struct EtatBouton {
    pub maintenu: bool,
    pub clique: bool,
}

#[derive(Debug, Clone, Copy, Default)]
pub struct Enfonces {
    pub a: bool,
    pub b: bool,
    pub c: bool,
    pub molette: bool,
}
```

The output of the panel's frame evaluation is encapsulated in `Commandes`, which tracks button states, wheel rotation delta (`molette_tournee`), the calculated shell `contour`, and the antenna/wheel housing rectangle (`antenne`) [src/ui/lcd_panel.rs:33-46]().

Sources: `src/ui/lcd_panel.rs:1-60`

---

## 2. Shell Geometry: Egg Contour, Cap, Wheel, and Buttons

To faithfully reproduce the Tamagotchi Paradise shell (modeled after the Tamagotchi Pix), the renderer generates a convex-segmented outline representing the narrower top and wider base of the device egg shape [src/ui/lcd_panel.rs:62-79]():

```rust
fn contour_oeuf(centre: Pos2, largeur: f32, hauteur: f32, cotes: usize) -> Vec<Pos2> {
    (0..cotes)
        .map(|i| {
            let t = i as f32 / cotes as f32 * std::f32::consts::TAU;
            let resserrement = 1.0 - 0.16 * t.cos();
            pos2(
                centre.x + largeur * 0.5 * t.sin() * resserrement,
                centre.y - hauteur * 0.5 * t.cos(),
            )
        })
        .collect()
}
```

Because egui requires convex polygons for filled shapes, complex shell contours with concave inward curves (such as the indented flanks and pointed base beneath the screen) are decomposed into overlapping convex polygons via `silhouette_fenetre` [src/ui/lcd_panel.rs:92-147](). The layout breaks the console down into:
* **`corps`**: The main body polygon [src/ui/lcd_panel.rs:99-108]().
* **`crete`**: The top ridge tabs matching the cracked-shell motif [src/ui/lcd_panel.rs:115-127]().
* **`joues`**: The side cheeks protruding at mid-height [src/ui/lcd_panel.rs:130-139]().
* **`pointe`**: The lower point underneath the display [src/ui/lcd_panel.rs:142]().

Clipping and polygon intersection are handled using the Sutherland-Hodgman algorithm implemented in `rogner_sur` [src/ui/lcd_panel.rs:178-184]().

Sources: `src/ui/lcd_panel.rs:62-184`

```mermaid
graph TD
    A["LcdPanel UI Frame"] --> B["contour_oeuf"]
    A --> C["silhouette_fenetre"]
    C --> D["corps Polygon"]
    C --> E["crete Triangles"]
    C --> F["joues Cheeks"]
    C --> G["pointe Base"]
    C --> H["rogner_sur Sutherland-Hodgman"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `src/ui/lcd_panel.rs:6-184`

---

## 3. Habillage Skinning, Masks, and Image Composition

The skinning system (`Habillage`) allows users to customize the appearance of the device shell by inserting background paper slips under the transparent window, applying cut-out masks, and configuring borders, titles, and button colors [src/gui/fond.rs:1-18]().

### Configuration via `Habillage` and `Cadrage`

Each shell configuration defines scaling, offsets, and rotations through the `Cadrage` struct [src/gui/fond.rs:22-36]():

```rust
#[derive(Clone, Copy, serde::Serialize, serde::Deserialize)]
pub struct Cadrage {
    #[serde(default = "un")]
    pub zoom: f32,
    #[serde(default)]
    pub dx: f32,
    #[serde(default)]
    pub dy: f32,
    #[serde(default)]
    pub rotation: f32,
}
```

The master `Habillage` structure aggregates these framing properties alongside file paths for paper slips, masks, cap textures, and styling parameters [src/gui/fond.rs:51-180]():

```rust
#[derive(Clone, serde::Serialize, serde::Deserialize)]
pub struct Habillage {
    #[serde(default)]
    pub fichier: String,
    #[serde(default)]
    pub papier: Cadrage,
    #[serde(default)]
    pub masque: String,
    #[serde(default)]
    pub masque_cadrage: Cadrage,
    #[serde(default)]
    pub coque_fichier: String,
    #[serde(default)]
    pub coque_cadrage: Cadrage,
    // ... additional styling, title, and geometry settings
}
```

### Texture Composition and `Habits`

Rendered textures (paper and masks baked together) are passed to the panel via the `Habits` struct [src/ui/lcd_panel.rs:153-166]():

```rust
pub struct Habits<'a> {
    pub reglages: &'a crate::gui::fond::Habillage,
    pub coque: Option<&'a TextureHandle>,
    pub papier: Option<&'a TextureHandle>,
    pub chapeau: Option<&'a TextureHandle>,
    pub masque_impose: bool,
}
```

Masks function as black-and-white images where dark regions define visible paper areas, allowing arbitrary window silhouettes beyond the default device geometry [src/gui/fond.rs:9-15]().

Sources: `src/gui/fond.rs:1-180`, `src/ui/lcd_panel.rs:150-166`

```mermaid
graph TD
    A["Habillage Config"] --> B["Cadrage Zoom/Offset/Rotation"]
    A --> C["Paper & Mask Files"]
    C --> D["Habits Texture Composition"]
    D --> E["LcdPanel Render Loop"]
    E --> F["Textured Shell Display"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `src/gui/fond.rs:22-180`, `src/ui/lcd_panel.rs:150-166`

---

# Page: Debug & Inspection Panels

# Debug & Inspection Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/screenshots/console.png](assets/screenshots/console.png)
- [src/lib.rs](src/lib.rs)
- [src/maj.rs](src/maj.rs)
- [src/touches.rs](src/touches.rs)
- [src/tray.rs](src/tray.rs)
- [src/ui/aide.rs](src/ui/aide.rs)
- [src/ui/cpu_panel.rs](src/ui/cpu_panel.rs)
- [src/ui/disasm_panel.rs](src/ui/disasm_panel.rs)
- [src/ui/memory_panel.rs](src/ui/memory_panel.rs)
- [src/ui/mod.rs](src/ui/mod.rs)
- [src/ui/touches_panel.rs](src/ui/touches_panel.rs)

</details>



This leaf page documents the debugging, inspection, and configuration panels implemented in the `capybara` emulator interface (`src/ui/`). These panels allow developers and users to inspect CPU registers, step through ARM Cortex-M3 Thumb instructions, view memory hex dumps, configure custom keybindings, and read the built-in bilingual manual.

---

## 1. CPU & Execution State Panel (`CpuPanel`)

The CPU inspection panel (`src/ui/cpu_panel.rs`) provides a live view of the ARM Cortex-M3 processor state (`Registers`) embedded within the Sonix SNC73410 hardware context [src/ui/cpu_panel.rs:3-9](). 

### Implementation Details
`CpuPanel::render` accepts a reference to `Registers`, the current cycle count (`u64`), and a boolean execution flag [src/ui/cpu_panel.rs:9](). It renders:
* **Execution Status**: Highlights whether the emulation loop is running at 48 MHz or paused/at a breakpoint using colored labels (`Color32::GREEN` vs `Color32::YELLOW`) [src/ui/cpu_panel.rs:12-22]().
* **Register Grid**: Displays general-purpose registers `R0` through `R12`, stack pointers (`MSP`, `PSP`), Link Register (`LR`), and Program Counter (`PC`) formatted in hexadecimal [src/ui/cpu_panel.rs:27-51](). The `PC` register is highlighted in gold to draw immediate visual focus [src/ui/cpu_panel.rs:49]().
* **Condition Flags & Control Registers**: Renders the APSR condition flags (`N`, `Z`, `C`, `V`), the `PRIMASK` interrupt mask status, and the current execution mode (`regs.mode`) [src/ui/cpu_panel.rs:56-64]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["TamagotchiApp"] -->|calls| B["CpuPanel::render"]
        B -->|reads| C["Registers"]
        B -->|reads| D["cycles: u64"]
        C -->|displays| E["r[0..12]"]
        C -->|displays| F["msp & psp"]
        C -->|displays| G["lr & pc"]
        C -->|displays| H["flag_n / z / c / v"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/ui/cpu_panel.rs:1-71`*

---

## 2. Disassembly & Stepping Panel (`DisasmPanel`)

The disassembly panel (`src/ui/disasm_panel.rs`) gives deep insight into instruction execution, allowing step-by-step tracing and manual PC manipulation [src/ui/disasm_panel.rs:6-107]().

### Core Features & Controls
* **Execution Flow Control**: Provides buttons for toggling run/paused states, stepping into the next instruction (`F10`), and issuing a hard CPU reset [src/ui/disasm_panel.rs:20-36]().
* **Preset & Custom Address Jumps**: Quick-jump buttons allow instant navigation to architectural regions such as `PC` (`current_pc`), XIP window (`0x60011000`), Flash (`0x10011000`), DPD (`0x18110000`), and BootROM (`0x08000040`) [src/ui/disasm_panel.rs:40-58]().
* **Manual Address Override**: A text input field lets users inspect arbitrary memory addresses and instantly set the CPU `PC` register via `on_set_pc` [src/ui/disasm_panel.rs:60-71]().
* **Instruction Stream Rendering**: Within a vertical `ScrollArea`, instructions (`DisassembledInst`) are rendered with their address, raw opcode bytes, mnemonics, and operands [src/ui/disasm_panel.rs:75-106](). The instruction matching the current `current_pc` is highlighted with a distinct background color and an arrow indicator (`►`) [src/ui/disasm_panel.rs:77-92]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        I["DisasmPanel::render"] -->|reads| J["DisassembledInst"]
        I -->|triggers| K["on_step_into"]
        I -->|triggers| L["on_reset"]
        I -->|triggers| M["on_set_pc"]
        J -->|compares| N["current_pc"]
    end
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/ui/disasm_panel.rs:1-108`*

---

## 3. Memory Hex Viewer (`MemoryPanel`)

The memory inspection panel (`src/ui/memory_panel.rs`) provides a hexadecimal and ASCII hex-dump representation of any accessible region in the system address space [src/ui/memory_panel.rs:7-66]().

### Implementation Details
* **Address Space Navigation**: Preset buttons configure the base viewing address (`base_address`) to major memory map segments: XIP (`0x60000000`), Flash (`0x10000000`), SRAM (`0x20000000`), BootROM (`0x08000000`), and SYS0 (`0x45000000`) [src/ui/memory_panel.rs:18-35]().
* **Byte Read Routing**: For each 16-byte row, bytes are fetched directly from the memory bus via `bus.read_u8(addr + col, periph, nvic)`, correctly invoking MMIO handlers, wait states, and peripheral side effects [src/ui/memory_panel.rs:40-45]().
* **Formatting**: Renders memory rows containing the base address in yellow, raw hex values in light gray, and printable ASCII equivalents (substituting non-printable bytes with `.`) in light blue [src/ui/memory_panel.rs:47-62]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        O["MemoryPanel::render"] -->|queries| P["MemoryBus::read_u8"]
        P -->|reads from| Q["Peripherals"]
        P -->|reads from| R["Nvic"]
        O -->|renders| S["ScrollArea"]
    end
    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/ui/memory_panel.rs:1-66`*

---

## 4. Console & UART Panels (`ConsolePanel`)

The console and UART panel (`src/ui/console_panel.rs`) captures and displays serial output streams generated by the emulated firmware. It interfaces directly with the `UartController` FIFOs and host redirect bridges, allowing developers to inspect low-level boot diagnostics, error logs, and protocol handshakes without relying on external terminal emulators.

*Sources: `src/ui/console_panel.rs:1-10`*

---

## 5. Keybinding & Input Configuration Panel (`touches_panel.rs`)

The keybinding manager (`src/ui/touches_panel.rs`) allows users to customize keyboard controls and mouse-to-screen button mappings. It maps user inputs to abstract hardware commands (`Commande`) [src/ui/touches_panel.rs:11-21]().

### Keybinding Architecture
* **Multiple Keys per Command**: Each `Commande` (e.g., `BoutonA`, `BoutonB`, `BoutonC`, `Molette`, `TournerDroite`, `TournerGauche`) can be bound to multiple physical keys (`Touches`) [src/touches.rs:16-70]().
* **Conflict Resolution**: When adding a new key binding via interactive capture (`*capture`), the key is automatically scrubbed from all other commands to prevent overlapping triggers [src/touches.rs:128-134]().
* **Mouse Interactivity**: Users can configure primary, secondary, and middle mouse clicks on the LCD screen to automatically depress virtual hardware buttons (`Bouton::A`, `Bouton::B`, `Bouton::C`, `Bouton::Molette`) [src/ui/touches_panel.rs:85-123]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        T["dessiner"] -->|mutates| U["Touches"]
        T -->|mutates| V["Souris"]
        U -->|contains| W["Commande"]
        W -->|maps to keys| X["Key"]
        V -->|maps to button| Y["Bouton"]
    end
    style T fill:none,stroke:#000,stroke-width:2px
    style U fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/ui/touches_panel.rs:15-126`, `src/touches.rs:15-190`*

---

## 6. Help & Documentation Page (`aide.rs`)

The help interface (`src/ui/aide.rs`) embeds a comprehensive bilingual user manual directly into the binary (`SECTIONS`), ensuring documentation stays synchronized with the codebase without external file dependencies [src/ui/aide.rs:1-41]().

### Covered Topics
1. **Firmware Dumps**: Instructions on legal acquisition of console memory dumps (`.bin`), automated AES key recovery via brute-force vector search, and data folder organization [src/ui/aide.rs:19-20]().
2. **Games and Save Slots**: Explains save slot organization per console edition, new game initialization, and state persistence [src/ui/aide.rs:25-26]().
3. **Recovery Points**: Details minute-by-minute system snapshots (`.tamastate`), rewinding capabilities, and state export/import [src/ui/aide.rs:31-32]().
4. **Gameplay & Window Clipping**: Documents default keyboard mappings (`A`, `B`, `C`, Dial), inactivity sleep modes, and graphical workarounds like window clipping (`Decouper la fenetre a la forme de la coque`) for rendering transparency issues [src/ui/aide.rs:37-38]().

*Sources: `src/ui/aide.rs:1-42`*

---

# Page: Audio, Localization and Web Bridge

# Audio, Localization and Web Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/drapeau_son_probe.rs](examples/drapeau_son_probe.rs)
- [examples/melodie_probe.rs](examples/melodie_probe.rs)
- [examples/table_voix_probe.rs](examples/table_voix_probe.rs)
- [i18n/en.json](i18n/en.json)
- [i18n/fr.json](i18n/fr.json)
- [src/audio.rs](src/audio.rs)
- [src/emulator/reprises.rs](src/emulator/reprises.rs)
- [src/gui/shell.rs](src/gui/shell.rs)
- [src/i18n.rs](src/i18n.rs)
- [src/web.rs](src/web.rs)

</details>



## Purpose and Scope
This page documents the auxiliary subsystem components of the `capybara` emulator: the `AudioEngine` buzzer frequency and note synthesis layer, the runtime localization framework (`i18n`) with French/English JSON dictionaries, the embedded local HTTP server web bridge (`src/web.rs`) for remote screen sharing and control, and system integration touchpoints such as time-based recovery logs (`src/emulator/reprises.rs`).

Sources: `src/audio.rs:1-36`, `src/i18n.rs:1-33`, `src/web.rs:1-40`, `src/emulator/reprises.rs:1-15`

---

## 1. Audio Engine & Buzzer Synthesis

The audio subsystem translates emulated firmware buzzer activity into real-time audio streams using the `rodio` crate [src/audio.rs:3-36](). Because the target hardware (Sonix SNC73410) drives a simple square-wave buzzer via active firmware voices, the emulator bypasses full peripheral component modeling and synthesizes raw square waves directly from voice registers or note schedules.

### Key Structures and Methods
* `AudioEngine`: Manages the audio output stream (`OutputStream`), handle (`OutputStreamHandle`), and active sound buffer sink (`Sink`), alongside volume, mute flags, pitch multiplier (`hauteur`), and phase continuity tracking (`phase`) [src/audio.rs:16-36]().
* `AudioEngine::new()`: Initializes default audio hardware output, recovering gracefully into a silent dummy configuration if no audio device is found [src/audio.rs:39-58]().
* `AudioEngine::buzzer_notes()`: Takes a slice of note tuples `(frequency, duration_cycles)` alongside a real-time span, calculating buffer chunks and applying a tempo correction multiplier to prevent stream starvation or buffer underflow [src/audio.rs:76-144]().
* `AudioEngine::buzzer()`: Dynamically aggregates active firmware voice channels into a continuous square wave stream sampled at `44,100 Hz` (`TAUX`) [src/audio.rs:61-61](), [src/audio.rs:153-179](). Phase preservation (`self.phase`) prevents audible clicks between frame boundaries.

```mermaid
graph TD
    subgraph "Natural Space: Audio Pipeline"
      FirmwareVoices["Firmware Voice Registers"] --> AudioEngineBuzzer["AudioEngine::buzzer()"]
      NoteSchedule["Note Sequences"] --> AudioEngineNotes["AudioEngine::buzzer_notes()"]
    end
    subgraph "Code Entity Space: src/audio.rs"
      AudioEngineBuzzer --> PhaseTracking["self.phase (f32)"]
      AudioEngineNotes --> BufferGen["SamplesBuffer::new()"]
      PhaseTracking --> RodioSink["rodio::Sink"]
      BufferGen --> RodioSink
      RodioSink --> OutputStreamHandle["OutputStreamHandle"]
    end
    
    classDef default stroke:#333,fill:#fff;
```
Sources: `src/audio.rs:16-179`, `examples/melodie_probe.rs:1-144`

---

## 2. Localization & Dictionaries (i18n)

The localization engine supplies runtime string translation for the graphical user interface, supporting French (`fr`) and English (`en`) via embedded JSON dictionaries [src/i18n.rs:29-56]().

### Localization Architecture
* `Language`: Enum defining available localizations (`Language::Fr`, `Language::En`) with associated ISO codes and display names [src/i18n.rs:6-27]().
* `I18n`: Central state manager holding the active language selection and deserialized `HashMap` dictionaries for both languages [src/i18n.rs:29-33]().
* `I18n::new()`: Loads dictionary contents at compile-time via `include_str!()` from `i18n/fr.json` and `i18n/en.json` [src/i18n.rs:42-56]().
* `I18n::t()`: Looks up a translation key, falling back to English or returning the raw key if missing [src/i18n.rs:75-91]().
* `I18n::t_args()`: Performs template interpolation, replacing placeholders (e.g., `{name}`) with dynamic runtime arguments [src/i18n.rs:93-100]().

```mermaid
graph TD
    subgraph "Natural Space: Translation Lookup"
      UserQuery["Translation Request t('dialog_feed_success')"] --> I18nStruct["I18n::t()"]
    end
    subgraph "Code Entity Space: src/i18n.rs & JSON"
      I18nStruct --> CheckLang["match self.current_lang"]
      CheckLang -->|Fr| FrDict["fr_dict HashMap"]
      CheckLang -->|En| EnDict["en_dict HashMap"]
      FrDict --> IncludeFr["include_str!('../i18n/fr.json')"]
      EnDict --> IncludeEn["include_str!('../i18n/en.json')"]
    end

    classDef default stroke:#333,fill:#fff;
```
Sources: `src/i18n.rs:1-117`, `i18n/fr.json:1-96`, `i18n/en.json:1-96`

---

## 3. Web Bridge & Local HTTP Server

`src/web.rs` implements a lightweight, zero-dependency TCP HTTP server that exposes the emulator's state over the local loopback interface (`127.0.0.1`) [src/web.rs:1-7](). This allows users to inspect the LCD screen and dispatch button commands directly from any modern web browser without compiling additional heavy GUI assets.

### Shared State and Command Dispatches
* `Partage`: Shared thread-safe structure containing the current RGB565 screen buffer (`ecran`), screen dimensions, diagnostics, frame counters, shell palette colors (`corps`, `calotte`, `ombre`, etc.), and a queue of pending commands (`commandes`) [src/web.rs:78-102]().
* `Commande`: Enum capturing actions received from the web interface, such as `Presser(u32)`, `Tenir(u32, bool)`, `Tourner(i32)`, `Vitesse(u64)`, `Charger(String)`, and state persistence requests (`SauverEtat`, `ChargerEtat`) [src/web.rs:15-39]().
* `decoder()`: Handles custom percent-encoding of URI parameters (such as Windows file paths containing backslashes and spaces) [src/web.rs:43-75]().
* `PAGE`: A self-contained single-file HTML/CSS/JS client layout embedded as a static string constant, rendering the Tamagotchi shell shell and interactive canvas via pixelated blitting [src/web.rs:104-130]().

Sources: `src/web.rs:1-130`

---

## 4. Tray, Updates and Recovery Journal Integration

System auxiliary features complement the core emulation loop by managing background operations, persistent state recovery, and historical rollback points.

### Recovery Points (`reprises.rs`)
While instant snapshots (`etat.rs`) provide short-term debugging buffers, the recovery journal (`Journal`) maintains time-stamped checkpoints (`PointDeReprise`) written to disk alongside user saves [src/emulator/reprises.rs:1-15]().
* `PointDeReprise`: Records local timestamp (`DateTime<Local>`), CPU cycle count, and the backing `.tamastate` filename [src/emulator/reprises.rs:24-32](). Pruning algorithms discard high-frequency history over time while retaining granularity for recent minutes, hourly intervals, and half-hour markers.
* `Journal::suivre()`: Evaluates the emulation cadence (default one-minute interval) to automatically dump incremental machine states during active runs [src/emulator/reprises.rs:157-181]().

Sources: `src/emulator/reprises.rs:1-192`

---

# Page: Testing, Probes and CI

# Testing, Probes and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/emulator_tests.rs](tests/emulator_tests.rs)

</details>



This page provides an overview of the verification harnesses, reverse-engineering probes, and release automation used in `capybara`. The verification ecosystem ensures correctness of the ARMv7-M CPU core, memory bus routing, peripheral emulation, and GUI rendering before building desktop or web targets.

For deep technical details, refer to the respective child pages:
- [Test Suites](#6.1) — Covers unit tests in `tests/emulator_tests.rs` [tests/emulator_tests.rs:1-185]() and simulation tests.
- [Reverse-Engineering Probes (examples/)](#6.2) — Covers the catalogue of over 50 probe binaries used for hardware reverse engineering.
- [Build, Packaging and Release](#6.3) — Covers `build.rs`, resource embedding, GitHub Actions workflows, and packaging.

---

## Architecture Overview: Verification & Release Pipeline

The following diagram bridges the natural language concepts of testing, probing, and release packaging to the actual code entities and files that implement them in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["CPU Unit Tests"]
        B["Hardware Probes"]
        C["Release Automation"]
    end

    subgraph "Code Entity Space"
        D["tests/emulator_tests.rs"] -->|"Thumb16::execute & Thumb32::execute"| E[Registers & Nvic]
        F["examples/"] -->|"Sonix SNC73410 Analysis"| G[Peripherals & MemoryBus]
        H["build.rs"] -->|"Winresource & Icons"| I[GitHub Actions Workflows]
    end

    A ==> D
    B ==> F
    C ==> H

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px,color:#000000;
```
*Diagram 1: Mapping verification concepts to code modules.*

Sources: `tests/emulator_tests.rs:1-185`

---

## 6.1. Test Suites

The test suite validates individual instruction decoders, bus behavior, and simulation loops without requiring external proprietary firmware ROM dumps (which are omitted from version control) [tests/emulator_tests.rs:9-28](). When firmware dumps are absent, tests relying on `REAL_DUMP` remain neutral or exercise stubbed routines [tests/emulator_tests.rs:9-17]().

Unit tests thoroughly cover:
- Thumb-16 and Thumb-32 instructions (`test_thumb16_mov_and_add`, `test_thumb32_movw_movt`) [tests/emulator_tests.rs:31-65]().
- Memory store/load alignments and word sizing (`str_word_immediate_ecrit_32_bits_pas_un_octet`) [tests/emulator_tests.rs:68-85]().
- Bitfield operations, conditional branching (`cbz_et_cbnz_visent_la_bonne_adresse`), and table-indexed branching (`tbb_et_tbh_branchent_via_la_table`) [tests/emulator_tests.rs:88-169]().

For detailed test coverage, helper functions, and simulation assertions, see [Test Suites](#6.1).

Sources: `tests/emulator_tests.rs:1-185`

---

## 6.2. Reverse-Engineering Probes (`examples/`)

To reverse-engineer the Sonix SNC73410 microcontroller and Tamagotchi Paradise firmware behavior, `capybara` includes a directory of over 50 probe binaries [examples/](). These standalone utilities target specific hardware subsystems, allowing developers to isolate and analyze:
- Clock synchronization, scene graphs, and audio sound generation.
- UART telemetry streaming, replay tools, and performance benchmarking.
- Memory mapping anomalies and XIP flash decryption keys.

For a full catalogue of probe utilities and how they interact with the emulator runtime, see [Reverse-Engineering Probes (examples/)](#6.2).

Sources: `tests/emulator_tests.rs:9-17`

---

## 6.3. Build, Packaging and Release

The build and release pipeline automates compilation, asset embedding, and multi-platform packaging. Build scripts handle pre-flight checks, dependency resolution, and resource compilation (such as Windows icon embedding via `winresource`). GitHub Actions workflows orchestrate continuous integration testing across targets and build release artifacts.

```mermaid
graph TD
    subgraph "Pipeline Stages"
        J["Cargo Build"] --> K["build.rs Script"]
        K --> L["Resource Embedding"]
        L --> M["GitHub Actions CI"]
        M --> N["Debian & Binary Artifacts"]
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px,color:#000000;
```
*Diagram 2: Build and release pipeline components.*

For configuration flags, environment variables (`SONIX_DEVICE_KEY`, `SONIX_DUMPS`), and release script details, see [Build, Packaging and Release](#6.3).

Sources: `tests/emulator_tests.rs:9-18`

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/widgets.rs](src/gui/widgets.rs)
- [tests/emulator_tests.rs](tests/emulator_tests.rs)
- [tests/simulation_tests.rs](tests/simulation_tests.rs)

</details>



The test suite framework in Capybara verifies correctness across three main tiers: CPU instruction and bus unit tests (`tests/emulator_tests.rs`), simulation integration tests (`tests/simulation_tests.rs`), and GUI inspection modals (`src/gui/widgets.rs`).

---

## 1. Emulator Unit Coverage (`tests/emulator_tests.rs`)

The `emulator_tests.rs` integration test suite validates the low-level ARMv7-M / Cortex-M3 components, including register manipulation, Thumb-16/32 instruction decoding, ALU flag updates, memory bus read/write granularity, and NVIC dispatch behaviors [tests/emulator_tests.rs:1-185]().

### Key Test Scenarios

- **Machine Initialization:** `machine_sans_firmware_ne_tourne_pas` instantiates `Machine::new()` and asserts that an uninitialized machine is not running, has no loaded PRAM, and contains no report status [tests/emulator_tests.rs:19-28]().
- **Thumb-16 Execution:** `test_thumb16_mov_and_add` executes `MOVS` and `ADDS` instructions via `Thumb16::execute`, validating correct register state modifications and zero/negative flag updates [tests/emulator_tests.rs:30-52]().
- **Thumb-32 Execution:** `test_thumb32_movw_movt` verifies 32-bit register loading operations through `Thumb32::execute` [tests/emulator_tests.rs:54-65]().
- **Memory Granularity:** `str_word_immediate_ecrit_32_bits_pas_un_octet` ensures 32-bit word store operations (`STR`) write a full 4-byte word instead of truncating to an octet [tests/emulator_tests.rs:67-85]().
- **ALU and Bitfield Operations:** `orr_immediat_32_bits_positionne_le_bit_demande`, `mov_immediat_32_bits_rn_zero_ne_lit_pas_pc`, `cbz_et_cbnz_visent_la_bonne_adresse`, `tbb_et_tbh_branchent_via_la_table`, and `alu_32_bits_forme_registre_additionne_et_soustrait` test complex bitwise manipulations, conditional branch offsets, table branch instructions (`TBB`/`TBH`), and register-form ALUs [tests/emulator_tests.rs:87-185]().
- **Optional Local Dumps:** Constants `REAL_DUMP` and `REAL_DUMP_WATER` allow developers to optionally test against real firmware dumps when present on the local host [tests/emulator_tests.rs:9-17]().

```mermaid
graph TD
  subcode ["Code Entity Space"]
    Machine["Machine::new() tests/emulator_tests.rs"] --> BusCheck["bus.pram.loaded tests/emulator_tests.rs"]
    Thumb16["Thumb16::execute() tests/emulator_tests.rs"] --> Regs16["Registers state tests/emulator_tests.rs"]
    Thumb32["Thumb32::execute() tests/emulator_tests.rs"] --> Regs32["Registers state tests/emulator_tests.rs"]
  end
  subnatural ["Natural Language Space"]
    NL1["Machine Initial State Without Firmware"] --> Machine
    NL2["Thumb-16 Execution (MOV/ADD/CBZ)"] --> Thumb16
    NL3["Thumb-32 Execution (MOVW/MOVT/ORR)"] --> Thumb32
  end
```
Sources: [tests/emulator_tests.rs:1-185]()

---

## 2. Simulation and Integration Tests (`tests/simulation_tests.rs`)

The `simulation_tests.rs` module validates high-level cross-subsystem behaviors, connecting flash inspection layouts, host-to-device UART bridging, and internationalization strings [tests/simulation_tests.rs:1-52]().

### Test Implementations

- **Flash Inspector Layout:** `test_flash_inspector_layout` initializes `FlashInspector::new()` and asserts the presence of 6 firmware sections, the correct offset for partition sections, and the expected magic header string `"SONIXDEV"` [tests/simulation_tests.rs:7-15]().
- **UART Host Bridge Synchronization:** `test_uart_host_bridge_sync` sets up a `UartBridge` and `UartController`, verifying bi-directional byte transmission (host-to-device FIFO population and device-to-host read queues) [tests/simulation_tests.rs:17-38]().
- **Multilingual Support:** `test_i18n_multilingual` checks dictionary key resolutions and parameterized template interpolations (`t_args`) across English and French locales [tests/simulation_tests.rs:40-52]().

```mermaid
graph TD
  subcode2 ["Code Entity Space"]
    FI["FlashInspector::new() tests/simulation_tests.rs"] --> Sec["sections.len() tests/simulation_tests.rs"]
    UB["UartBridge::sync() tests/simulation_tests.rs"] --> UART["UartController tests/simulation_tests.rs"]
    I18N["I18n::t_args() tests/simulation_tests.rs"] --> Lang["Language::En tests/simulation_tests.rs"]
  end
  subnatural2 ["Natural Language Space"]
    NLS1["Flash Layout Validation"] --> FI
    NLS2["UART Host-to-Device Sync"] --> UB
    NLS3["Multi-language Translation & Args"] --> I18N
  end
```
Sources: [tests/simulation_tests.rs:1-52]()

---

## 3. GUI Widget and Modal Tests (`src/gui/widgets.rs`)

User interface inspection components are handled via `GuiWidgets` and the `ActiveModal` enum, rendering diagnostic modals like the Flash Inspector [src/gui/widgets.rs:1-98]().

### Modal Rendering Architecture

- **`ActiveModal` Enum:** Tracks whether modals such as `ActiveModal::FlashInspector` or `ActiveModal::None` are active [src/gui/widgets.rs:13-17]().
- **`GuiWidgets::render_flash_inspector_modal`:** Inspects active modal states, builds an `egui::Window`, displays detected firmware editions, flash sizes, ARC2 container stats, and enumerates partition memory layout ranges inside a scroll area [src/gui/widgets.rs:19-98]().

Sources: [src/gui/widgets.rs:1-98]()

---

# Page: Reverse-Engineering Probes (examples/)

# Reverse-Engineering Probes (examples/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nojekyll](.nojekyll)
- [examples/alloc_probe.rs](examples/alloc_probe.rs)
- [examples/boot_probe.rs](examples/boot_probe.rs)
- [examples/etat_probe.rs](examples/etat_probe.rs)
- [examples/mmio_releve_probe.rs](examples/mmio_releve_probe.rs)
- [examples/scene_forcee_probe.rs](examples/scene_forcee_probe.rs)
- [examples/scene_probe.rs](examples/scene_probe.rs)
- [examples/tas_probe.rs](examples/tas_probe.rs)
- [examples/vitesse_probe.rs](examples/vitesse_probe.rs)
- [examples/watch_probe.rs](examples/watch_probe.rs)
- [mesurer.ps1](mesurer.ps1)
- [src/emulator/scenes.rs](src/emulator/scenes.rs)

</details>



The `examples/` directory of the codebase contains a comprehensive catalogue of over 50 specialized reverse-engineering probe binaries. These tools inspect, measure, trace, and force execution states of the bare-metal ARMv7-M firmware running on the Sonix SNC73410 emulator. Because firmware binaries are encrypted and undocumented, these probes bridge the gap between black-box code behavior and concrete structural models in Rust.

---

## Catalogue of Probe Types & Architecture

The probes are built on top of the core `Machine` runtime (`capybara::emulator::Machine`) and interact with the CPU, MMU, memory bus, and emulated peripherals. They are categorized by their primary analysis targets:

```
+---------------------------------------------------------------------------------+
|                       Reverse-Engineering Probes (examples/)                    |
+---------------------------------+-----------------------------------------------+
                                  |
    +-----------------------------+-----------------------------+
    |                             |                             |
    v                             v                             v
+-----------------------+   +---------------------+   +-----------------------+
| Execution & Tracing   |   | Scene & State Probes|   | Performance & Metrics |
| - boot_probe.rs       |   | - scene_probe.rs    |   | - vitesse_probe.rs    |
| - watch_probe.rs      |   | - scene_forcee_probe|   | - mesurer.ps1         |
+-----------------------+   +---------------------+   +-----------------------+
    |                             |                             |
    v                             v                             v
+-----------------------+   +---------------------+   +-----------------------+
| Memory & Heap Probes  |   | MMIO & Peripherals  |   | Scripting & Automation|
| - tas_probe.rs        |   | - mmio_releve_probe |   | - Replay Harnesses    |
| - alloc_probe.rs      |   | - etat_probe.rs     |   | - Environment Config  |
+-----------------------+   +---------------------+   +-----------------------+
```

Sources: `examples/boot_probe.rs:1-166`, `examples/watch_probe.rs:1-159`, `examples/scene_probe.rs:1-173`, `examples/etat_probe.rs:1-160`, `examples/alloc_probe.rs:1-139`, `examples/tas_probe.rs:1-122`, `examples/mmio_releve_probe.rs:1-170`, `examples/scene_forcee_probe.rs:1-171`, `examples/vitesse_probe.rs:1-89`, `mesurer.ps1:1-34`

---

## Key Probe Binaries & Implementation Details

### 1. Execution, Startup & Tracing Probes
* **`boot_probe.rs`**: Executes raw firmware binaries to analyze boot behavior, identify target peripheral expectations, log accesses to unmodeled registers via `MMIO_PAGE`, and capture console prints from circular buffers `[examples/boot_probe.rs:1-166]()`.
* **`watch_probe.rs`**: An observation probe that runs execution up to the $N$-th visit of an address or the $N$-th modification of an SRAM memory word (`WATCH_MEM`), logging registers, stack traces, and variable changes (`[examples/watch_probe.rs:1-159]()`). It supports conditional triggers (`WATCH_COND`) and input replay (`ENTREES`).

```mermaid
graph TD
    A[Start watch_probe.rs] --> B[Machine::new & Load Firmware]
    B --> C{Instantane / ETAT?}
    C -->|Yes| D[m.restaurer state]
    C -->|No| E[m.remplacer_la_pile]
    D --> F[Run Emulation Loop]
    E --> F
    F --> G{Match PC or WATCH_MEM?}
    G -->|Condition Met| H[Log Registers & SRAM Pointers]
    G -->|No Match| F
```
Sources: `examples/watch_probe.rs:1-159`, `examples/boot_probe.rs:1-166`

### 2. Scene and State Analysis Probes
* **`scene_probe.rs`**: Restores snapshots (`.tamastate`), replays console-timed input events (`ENTREES`), and extracts internal game states such as the current scene ID (`jeu::SCENE`), inactivity timers, and RTC calendars (`[examples/scene_probe.rs:1-173]()`).
* **`scene_forcee_probe.rs`**: Forces the state machine into specific scenes by manipulating state transition registers (`0x18001BF4`, `0x18001BFA`), measuring resource wake-ups, new memory pages accessed, and instruction distribution (`[examples/scene_forcee_probe.rs:1-171]()`).
* **`etat_probe.rs`**: Loads snapshots to quickly debug crashes or freezes reported by players without rerunning full setup sequences (`[examples/etat_probe.rs:1-159]()`).

```mermaid
graph TD
    I[etat_probe.rs / scene_probe.rs] --> J[Instantane::lire]
    J --> K[Machine::restaurer]
    K --> L[Replay Button Inputs via ENTREES]
    L --> M[Step Emulation & Track PC Histograms]
    M --> N[Export PPM Screenshot / Console Log]
```
Sources: `examples/scene_probe.rs:1-173`, `examples/scene_forcee_probe.rs:1-171`, `examples/etat_probe.rs:1-160`

### 3. Memory & Heap Analysis Probes
* **`alloc_probe.rs`**: Hooks into the firmware allocator (`0x10016358`) and deallocator (`0x100162F0`) to count allocations per caller and size, identifying memory leaks that exhaust the 32 KB heap (`[examples/alloc_probe.rs:1-138]()`).
* **`tas_probe.rs`**: Parses the firmware heap descriptor chain (`0x18005D2C`), walking allocated blocks to calculate free holes, maximum contiguous free space, and fragment sizes (`[examples/tas_probe.rs:1-121]()`).

```sources
Sources: `examples/alloc_probe.rs:1-139`, `examples/tas_probe.rs:1-122`
```

### 4. MMIO & Peripherals Probes
* **`mmio_releve_probe.rs`**: Compares hardware register access profiles between two executions. It normalizes access frequencies per second into magnitude bins (units, tens, hundreds, thousands) to highlight differences using standard diff tools (`[examples/mmio_releve_probe.rs:1-170]()`).
* **`src/emulator/scenes.rs`**: Implements `TableScenes::reperer` which scans flash binaries for `PSID_` strings to construct dynamic scene tables independently of hardcoded firmware revisions (`[src/emulator/scenes.rs:1-133]()`).

```mermaid
graph LR
    P[Flash Binary Data] --> Q[Scan for PSID_ Strings]
    Q --> R[Extract 32-bit Pointers]
    R --> S[Determine Dominant Step / Descriptor Size]
    S --> T[TableScenes Struct populated]
```
Sources: `examples/mmio_releve_probe.rs:1-170`, `src/emulator/scenes.rs:1-134`

### 5. Performance & Benchmarking Probes
* **`vitesse_probe.rs`**: Measures console seconds elapsed per real-world second across `step()`, `run_frame()`, and MMIO tracing modes to evaluate emulation speed relative to the 96 MHz hardware target (`[examples/vitesse_probe.rs:1-88]()`).
* **`mesurer.ps1`**: PowerShell automation script that runs `vitesse_probe.exe` multiple times under high process priority and fixed CPU affinity (`ProcessorAffinity = 16`) to record peak stable emulation speeds (`[mesurer.ps1:1-34]`).

Sources: `examples/vitesse_probe.rs:1-89`, `mesurer.ps1:1-34`

---

## Environment Variables & Execution Parameters

Probes accept uniform environment variables configured via shell scripts or Cargo invocations:

| Environment Variable | Target Probe(s) | Description |
|----------------------|-----------------|-------------|
| `SONIX_DEVICE_KEY`   | All probes      | 32-bit hex decryption key for firmware images (`[mesurer.ps1:5]()`). |
| `ETAT`               | `watch_probe`, `boot_probe`, `scene_probe` | Path to `.tamastate` snapshot for restoring runtime state (`[examples/watch_probe.rs:37]()`). |
| `ENTREES`            | State/Scene probes | Replays button inputs formatted as `time:pin:duration` (`[examples/scene_probe.rs:124]()`). |
| `MMIO_FORCE`         | `watch_probe`, `boot_probe`, `mmio_releve_probe` | Forces MMIO read values as `addr:val,addr:val` (`[examples/watch_probe.rs:56]()`). |
| `PILE_USEE`          | `watch_probe`, `boot_probe` | Skips low-stack patching if present (`[examples/watch_probe.rs:32]()`). |

Sources: `examples/watch_probe.rs:18-86`, `examples/boot_probe.rs:26-74`, `examples/scene_probe.rs:124-143`, `mesurer.ps1:5-7`

---

# Page: Build, Packaging and Release

# Build, Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/capybara.png](.github/capybara.png)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/capybara.desktop](assets/capybara.desktop)
- [assets/capybara.ico](assets/capybara.ico)
- [assets/capybara.png](assets/capybara.png)
- [assets/icone.png](assets/icone.png)
- [build.rs](build.rs)
- [index.html](index.html)

</details>



## Purpose and Scope
This page documents the compilation setup, build scripts, resource embedding, multi-platform release pipelines, CI/CD verification workflows, and web assets for the Capybara emulator. It outlines how source code translates into distributable binaries across Windows, Linux, and macOS.

---

## 1. Build Scripts and Resource Embedding (`build.rs`)

Capybara uses a standard Cargo build script (`build.rs`) to configure platform-specific resource compilation, specifically targeting Windows executable icon embedding [build.rs:1-11]().

The build script instructs Cargo to monitor the Windows icon asset for modifications using the rerun instruction [build.rs:2](). When compiling on Windows (`#[cfg(windows)]`), it invokes the `winresource` crate to compile `assets/capybara.ico` into a Win32 resource block that gets linked directly into the resulting binary [build.rs:3-10]().

```mermaid
title "Build Script Resource Pipeline"
graph TD
  A["cargo build"] --> B["build.rs"]
  B --> C{"cfg(windows)"}
  C -->|True| D["winresource::WindowsResource"]
  D --> E["assets/capybara.ico"]
  E --> F["Win32 Resource Link"]
  C -->|False| G["Standard Compilation"]
  
  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [build.rs:1-11]()*

---

## 2. GitHub Actions Release Automation (`release.yml`)

The release pipeline [.github/workflows/release.yml:1-216]() is triggered automatically upon pushing a Git tag matching the `v*` pattern [.github/workflows/release.yml:5-8](). The workflow is structured into distinct jobs to guarantee security, cross-platform compilation, and artifact assembly.

### 2.1 The Verifier Guardrail Job
Before any compilation occurs, the `verifier` job runs on `ubuntu-latest` to ensure that no sensitive data, raw firmware dumps, encryption keys, or local save states are accidentally tracked by Git and published in a release [.github/workflows/release.yml:14-27](). It scans for forbidden extensions (`.bin`, `.tamastate`, `.tamasave`) or key files (`cle-device.txt`) [,.github/workflows/release.yml:20-27]().

### 2.2 The Build Matrix
The `construire` (build) job runs across three distinct matrix targets:
- `windows-latest` targeting `x86_64-pc-windows-msvc` [.github/workflows/release.yml:35-37]()
- `ubuntu-22.04` targeting `x86_64-unknown-linux-gnu` [.github/workflows/release.yml:38-40]()
- `macos-14` targeting `aarch64-apple-darwin` (Apple Silicon) [.github/workflows/release.yml:45-47]()

On Linux runners, required system dependencies for audio, windowing, and GUI rendering (`libasound2-dev`, `libgtk-3-dev`, `libxkbcommon-dev`, etc.) are installed via `apt-get` before invoking `cargo build --release --locked` [.github/workflows/release.yml:62-73]().

```mermaid
title "GitHub Actions CI/CD Pipeline Flow"
graph TD
  A["git push tag v*"] --> B["verifier Job"]
  B --> C{"Check Forbidden Files"}
  C -->|Found| D["Abort Release"]
  C -->|Clean| E["construire Job Matrix"]
  
  E --> F["windows-latest"]
  E --> G["ubuntu-22.04"]
  E --> H["macos-14"]
  
  F --> I["Windows ZIP Package"]
  G --> J["Debian .deb & AppImage"]
  H --> K["macOS .app Bundle ZIP"]
  
  I --> L["publier Job"]
  J --> L
  K --> L

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
  style I fill:none,stroke:#000,stroke-width:1px
  style J fill:none,stroke:#000,stroke-width:1px
  style K fill:none,stroke:#000,stroke-width:1px
  style L fill:none,stroke:#000,stroke-width:1px
```
*Sources: [.github/workflows/release.yml:1-172]()*

---

## 3. Multi-Platform Packaging Strategies

Each platform packaging step formats the compiled binaries into user-ready archives:

- **Windows Package**: Bundles `capybara.exe`, `assets/capybara.ico`, `README.md`, `LICENSE`, and `index.html` into a `.zip` archive via `7z` [.github/workflows/release.yml:75-84]().
- **Debian & AppImage (Linux)**: 
  - Generates a `.deb` package using `cargo-deb`, which reads packaging metadata straight from `Cargo.toml` [.github/workflows/release.yml:91-95]().
  - Constructs an `AppDir` hierarchy manually containing `capybara`, `assets/capybara.desktop` [assets/capybara.desktop:1-8](), and `assets/icone.png`, packaged via `appimagetool` [.github/workflows/release.yml:96-113]().
- **macOS Bundle**: Constructs a standard `Capybara.app` application bundle containing `Contents/MacOS/capybara`, `Contents/Resources/capybara.png`, and a generated `Contents/Info.plist` defining bundle identifiers, execution types, and minimum OS requirements [,.github/workflows/release.yml:115-140](). The bundle is archived using `ditto` to preserve resource forks and permissions [.github/workflows/release.yml:145-146]().

*Sources: [.github/workflows/release.yml:75-146](), [assets/capybara.desktop:1-8]()*

---

## 4. Web Presentation & Landing Page (`index.html`)

The repository root includes a static landing page (`index.html`) deployed to GitHub Pages (`https://infinition.github.io/capybara/`) [README.md:9](), [index.html:1-12](). 

The file implements a strict Content Security Policy (CSP), dark theme styling (`--ground`, `--surface`, `--cyan`, `--orange`), responsive CSS grids, and an interactive structural representation of the emulated Tamagotchi device shell (including the LCD screen container `#lcd`, bezel gradients, and physical buttons) [index.html:1-110]().

*Sources: [README.md:1-10](), [index.html:1-110]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rejeu_liaison.rs](examples/rejeu_liaison.rs)
- [src/app.rs](src/app.rs)
- [src/emulator/mmu/mod.rs](src/emulator/mmu/mod.rs)
- [src/emulator/peripherals/uart.rs](src/emulator/peripherals/uart.rs)
- [src/emulator/sauvegarde.rs](src/emulator/sauvegarde.rs)
- [src/gui/fond.rs](src/gui/fond.rs)
- [src/ui/console_panel.rs](src/ui/console_panel.rs)
- [src/ui/lcd_panel.rs](src/ui/lcd_panel.rs)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for the domain-specific French nomenclature and low-level hardware jargon used throughout the Capybara codebase. Because the project models a Japanese Tamagotchi Paradise firmware running on a Sonix SNC73410 microcontroller, the developers chose natural French terminology for user-facing structures, UI panels, persistence layers, and debugging concepts, while retaining precise technical terminology for ARMv7-M core mechanics and SoC peripherals. Each entry includes direct code pointers, architectural context, and behavioral explanations.

Sources: [`src/app.rs:1-150`](), [`src/emulator/mmu/mod.rs:1-146`](), [`src/emulator/sauvegarde.rs:1-55`]()

---

## 1. UI, Appearance, and State Concepts (French Nomenclature)

### Habillage
* **Definition**: Represents the physical skinning layer of the virtual console shell (`src/gui/fond.rs`). Bandai provides printed paper inserts for physical Tamagotchi Pix and Paradise devices; Capybara emulates this via custom wallpaper images, cutting masks, shell colors, and window framing [src/gui/fond.rs:1-19]().
* **Implementation**: Managed by the `Habillage` struct, which stores cropping/zoom parameters (`Cadrage`), file paths for custom papers, masks, shell backgrounds, and bezel styling [src/gui/fond.rs:23-180]().
* **Code Pointer**: [`src/gui/fond.rs:50-180]()

Sources: [`src/gui/fond.rs:1-180]()

### Coque
* **Definition**: The physical shell or body of the Tamagotchi device. 
* **Implementation**: Rendered geometrically using egg-shaped contour algorithms (`contour_oeuf`) that emulate the narrow top and wide base of the Paradise/Pix housing, coupled with window cutting silhouettes [src/ui/lcd_panel.rs:62-147]().
* **Code Pointer**: [`src/ui/lcd_panel.rs:62-147]()

Sources: [`src/ui/lcd_panel.rs:62-147]()

### Molette
* **Definition**: The touch scroll wheel located on the right side of the device housing.
* **Implementation**: Tracked via `Commandes` and `Enfonces` structures in the LCD panel, translating mouse drag deltas or scroll wheel events into hardware input rotation ticks (`molette_tournee`) [src/ui/lcd_panel.rs:24-58]().
* **Code Pointer**: [`src/ui/lcd_panel.rs:24-58]()

Sources: [`src/ui/lcd_panel.rs:24-58]()

### Onglet
* **Definition**: A sidebar tab in the inspection interface (`src/app.rs`).
* **Implementation**: Defined as the `Onglet` enum, separating functional areas into `Console`, `Uart`, `Sauvegardes`, `Inspection`, `Personnalisation`, and `Aide` [src/app.rs:134-150]().
* **Code Pointer**: [`src/app.rs:134-150]()

Sources: [`src/app.rs:134-150]()

### Partie & Sauvegarde
* **Definition**: 
  * `Partie`: A logical save slot on disk representing a distinct game session.
  * `Sauvegarde`: Persistent save state representing the guest flash memory pages written by the game (e.g., character age, stats, inventory) along with RTC clock state and system registers (`SN_SYS0`), ensuring that a stored Tamagotchi ages correctly even when the emulator is closed [src/emulator/sauvegarde.rs:1-55]().
* **Implementation**: Managed via the `Sauvegarde` struct, serializing dirty flash pages (`pages_salies`) into `.tamasave` files [src/emulator/sauvegarde.rs:40-106]().
* **Code Pointer**: [`src/emulator/sauvegarde.rs:1-55]()

Sources: [`src/emulator/sauvegarde.rs:1-55]()

### Instantané & Historique
* **Definition**: 
  * `Instantané`: A complete machine snapshot (`Instantane`) capturing the entire CPU core state, registers, memory busses, and peripheral states for debugging and rollback.
  * `Historique`: A rollback ring buffer maintaining recent snapshots for instant time-travel debugging.
* **Code Pointer**: [`src/emulator/etat.rs:1-50`]() (implied by module structure)

Sources: [`src/emulator/sauvegarde.rs:1-7`](), [`src/emulator/etat.rs:1-50`]()

### Reprises
* **Definition**: Recovery points or journals used during data transfer and session restoration.
* **Code Pointer**: [`src/app.rs:134-150]()

Sources: [`src/app.rs:134-150]()

### Édition
* **Definition**: The specific firmware variant/edition loaded into the emulator (different firmware editions have distinct asset layouts and flash memory mappings).
* **Code Pointer**: [`src/emulator/sauvegarde.rs:13-16`]()

Sources: [`src/emulator/sauvegarde.rs:13-16`]()

---

## Conceptual Mapping Diagram (Natural Language to Code Entities)

```mermaid
graph TD
    A["Habillage (UI Skin)"] --> B["struct Habillage src/gui/fond.rs"]
    C["Coque (Device Shell)"] --> D["fn contour_oeuf src/ui/lcd_panel.rs"]
    E["Molette (Scroll Wheel)"] --> F["struct Commandes src/ui/lcd_panel.rs"]
    G["Onglet (Sidebar Tab)"] --> H["enum Onglet src/app.rs"]
    I["Sauvegarde (Persistent Save)"] --> J["struct Sauvegarde src/emulator/sauvegarde.rs"]
    K["Instantané (Full Snapshot)"] --> L["struct Instantane src/emulator/etat.rs"]

    subgraph "Natural Language Space"
        A
        C
        E
        G
        I
        K
    end

    subgraph "Code Entity Space"
        B
        D
        F
        H
        J
        L
    end
```
*Sources: [`src/app.rs:134-150](), [`src/gui/fond.rs:50-180](), [`src/ui/lcd_panel.rs:24-79](), [`src/emulator/sauvegarde.rs:40-55]()*

---

## 2. Emulation & Hardware Jargon

### Refus
* **Definition**: UART transmission rejection diagnostics. When external transfer tools or host scripts send data that the firmware rejects (resulting in NAK or CAN responses), the `UartController` sets `refus_emis` so the emulation core can snapshot the CPU registers and call stack right at the rejection site [src/emulator/peripherals/uart.rs:42-46]().
* **Code Pointer**: [`src/emulator/peripherals/uart.rs:42-46]()

Sources: [`src/emulator/peripherals/uart.rs:42-46]()

### PRAM
* **Definition**: Program RAM (`0x0000_0000` to `0x0000_FFFF`), a 64 KB internal RAM region where the boot ROM copies and decrypts user firmware code upon startup [src/emulator/mmu/mod.rs:17-19]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:17-19]()

Sources: [`src/emulator/mmu/mod.rs:17-19]()

### XIP
* **Definition**: eXecute-In-Place (`0x1000_0000` to `0x100F_FFFF`), an instruction cache window mapping external SPI flash memory so the CPU can execute code directly from flash without prior copying [src/emulator/mmu/mod.rs:23-25]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:23-25]()

Sources: [`src/emulator/mmu/mod.rs:23-25]()

### DLAB
* **Definition**: Divisor Latch Access Bit (bit 7 of the UART `LCR` register). When set, read/write accesses to offset `0x00` and `0x04` access the baud rate divisor latches (`DLL` and `DLM`) instead of the RX/TX FIFO and Interrupt Enable Register (`IER`) [src/emulator/peripherals/uart.rs:141-157]() [src/emulator/peripherals/uart.rs:172-189]().
* **Code Pointer**: [`src/emulator/peripherals/uart.rs:141-189]()

Sources: [`src/emulator/peripherals/uart.rs:141-189]()

### bit-band
* **Definition**: Cortex-M memory-mapped bit-banding feature. Maps individual bits in SRAM (`0x2000_0000`) or peripheral (`0x4000_0000`) memory to 32-bit words in alias regions (`0x2200_0000` and `0x4200_0000`), allowing atomic single-bit read/modify-free access [src/emulator/mmu/mod.rs:39-62]().
* **Implementation**: Handled by `bitband_target` in the MMU module [src/emulator/mmu/mod.rs:52-62]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:39-62]()

Sources: [`src/emulator/mmu/mod.rs:39-62]()

### TE
* **Definition**: Tearing Effect synchronization signal generated by the display controller to synchronize frame buffer updates with LCD panel refresh cycles.
* **Code Pointer**: [`src/emulator/mmu/mod.rs:1-146]() (peripheral routing context)

Sources: [`src/emulator/mmu/mod.rs:1-146]()

### PMU
* **Definition**: Power Management Unit (`0x4000_1000`), responsible for deep sleep modes, power gating, and wakeup triggers [src/emulator/mmu/mod.rs:67]() [src/emulator/mmu/mod.rs:117]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:67]()

Sources: [`src/emulator/mmu/mod.rs:67]()

### snsys
* **Definition**: System control zone (`0x4500_0000`), housing system registers, the core seconds counter, alarm configurations, and hardware fuses (`FEUSE`) [src/emulator/mmu/mod.rs:111]() [src/emulator/sauvegarde.rs:40-55]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:111]()

Sources: [`src/emulator/mmu/mod.rs:111](), [`src/emulator/sauvegarde.rs:40-55]()

---

## Hardware Jargon & Peripheral Mapping Diagram

```mermaid
graph TD
    A["PRAM (Program RAM)"] --> B["0x0000_0000 src/emulator/mmu/mod.rs"]
    C["XIP (Flash Cache)"] --> D["0x1000_0000 src/emulator/mmu/mod.rs"]
    E["bit-band (Alias Map)"] --> F["0x2200_0000 / 0x4200_0000 src/emulator/mmu/mod.rs"]
    G["PMU (Power Unit)"] --> H["0x4000_1000 src/emulator/mmu/mod.rs"]
    I["UART Controller"] --> J["0x4000_A000 / DLAB src/emulator/peripherals/uart.rs"]
    K["snsys (System / RTC)"] --> L["0x4500_0000 src/emulator/mmu/mod.rs"]

    subgraph "Hardware / Protocol Jargon"
        A
        C
        E
        G
        I
        K
    end

    subgraph "Code Entity Space"
        B
        D
        F
        H
        J
        L
    end
```
*Sources: [`src/emulator/mmu/mod.rs:17-112](), [`src/emulator/peripherals/uart.rs:13-189]()*