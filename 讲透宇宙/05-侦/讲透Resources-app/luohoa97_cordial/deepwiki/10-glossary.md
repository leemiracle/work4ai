<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/cordial-linker-sys/src/lib.rs](crates/cordial-linker-sys/src/lib.rs)
- [crates/cordial-plugins/Cargo.toml](crates/cordial-plugins/Cargo.toml)
- [crates/cordial-plugins/src/capability.rs](crates/cordial-plugins/src/capability.rs)
- [crates/cordial-plugins/src/enablement.rs](crates/cordial-plugins/src/enablement.rs)
- [crates/cordial-plugins/src/host.rs](crates/cordial-plugins/src/host.rs)
- [crates/cordial-plugins/src/lib.rs](crates/cordial-plugins/src/lib.rs)
- [crates/cordial-plugins/src/manifest.rs](crates/cordial-plugins/src/manifest.rs)
- [crates/cordial-plugins/src/plugin_data.rs](crates/cordial-plugins/src/plugin_data.rs)
- [crates/cordial-plugins/src/preferences.rs](crates/cordial-plugins/src/preferences.rs)
- [crates/cordial-plugins/src/protocol.rs](crates/cordial-plugins/src/protocol.rs)
- [crates/cordial-plugins/src/sandbox.rs](crates/cordial-plugins/src/sandbox.rs)
- [crates/cordial-plugins/src/settings.rs](crates/cordial-plugins/src/settings.rs)
- [crates/cordial-runtime/src/android/editor_font.rs](crates/cordial-runtime/src/android/editor_font.rs)
- [crates/cordial-runtime/src/android/input.rs](crates/cordial-runtime/src/android/input.rs)
- [crates/cordial-runtime/src/android/wayland.rs](crates/cordial-runtime/src/android/wayland.rs)
- [crates/cordial-runtime/src/android/window.rs](crates/cordial-runtime/src/android/window.rs)
- [crates/cordial-runtime/src/bin/load.rs](crates/cordial-runtime/src/bin/load.rs)
- [crates/cordial-runtime/src/devctl.rs](crates/cordial-runtime/src/devctl.rs)
- [crates/cordial-runtime/src/plugin_host.rs](crates/cordial-runtime/src/plugin_host.rs)
- [crates/cordial-shell/src/host_window.rs](crates/cordial-shell/src/host_window.rs)
- [crates/cordial-shell/src/launch.rs](crates/cordial-shell/src/launch.rs)
- [crates/cordial-shell/src/lib.rs](crates/cordial-shell/src/lib.rs)
- [crates/cordial-shell/src/main.rs](crates/cordial-shell/src/main.rs)
- [crates/cordial-shell/src/settings.rs](crates/cordial-shell/src/settings.rs)
- [crates/cordial-shell/src/shell_config.rs](crates/cordial-shell/src/shell_config.rs)
- [crates/cordial-shell/src/window.rs](crates/cordial-shell/src/window.rs)
- [docs/NEXT.md](docs/NEXT.md)
- [docs/adr/ADR-018-plugin-sub-sandboxing.md](docs/adr/ADR-018-plugin-sub-sandboxing.md)
- [docs/install.md](docs/install.md)
- [native/android_classes.cpp](native/android_classes.cpp)
- [native/game_activity.cpp](native/game_activity.cpp)
- [native/init_params.cpp](native/init_params.cpp)
- [plugins/README.md](plugins/README.md)

</details>



## Purpose and Scope
This page provides precise technical definitions for Cordial-specific terms, architecture jargon, and system concepts. Each entry includes implementation details, data flow mechanics, and exact code pointers across the codebase.

---

## 1. Runtime, Linker & Core Architecture

### Bionic Linker
* **Definition**: A ported version of the Android Open Source Project (AOSP) bionic dynamic linker, retargeted to host Linux via `mcpelauncher-linker` and wrapped in `native/shim.cpp` [crates/cordial-linker-sys/src/lib.rs:1-7](). It `mmaps` and relocates Roblox’s unmodified `libroblox.so` binary rather than relying on the host glibc linker [README.md:88-90]().
* **Implementation & Data Flow**: 
  1. `cordial-load` or `cordial-run` calls `cordial_linker_init()` [crates/cordial-linker-sys/src/lib.rs:135-137]().
  2. Libraries (`libc.so`, `libandroid.so`, `libEGL.so`) are registered as virtual libraries with `cordial_linker_register` [crates/cordial-linker-sys/src/lib.rs:139-144]().
  3. ELF relocations are resolved at load time using `RTLD_NOW` [crates/cordial-linker-sys/src/lib.rs:74-75](). Unresolved imports fall back to host glibc or explicit stubs.
* **Sources**: `crates/cordial-linker-sys/src/lib.rs:1-149`, `README.md:86-100`

### libjnivm
* **Definition**: An in-process Java Native Interface (JNI) virtual machine implementation (`jnivm`) integrated into `native/android_classes.cpp` and `native/init_params.cpp` that emulates Android's ART (Android Runtime) environment for Roblox [native/android_classes.cpp:1-13]().
* **Implementation & Data Flow**: 
  - Exposes Java class mirrors (e.g., `DeviceStaticParams`, `NativeGLJavaInterface`, `NativeUserJavaInterface`) so that Roblox's native code can query platform configurations, device identifiers, and lifecycle callbacks [native/android_classes.cpp:1-13]().
  - Converts C++ objects to JNI `jobject` references via helper templates (`cordial::to_jni`) while maintaining reference tracking in local frames [native/init_params.cpp:53-73]().
* **Sources**: `native/android_classes.cpp:1-34`, `native/init_params.cpp:1-78`

### Dynarmic
* **Definition**: An ARM64-to-x86_64 user-space instruction translator used to run Roblox's Meta Quest (ARM64) APK build on x86-64 Linux host systems, or for guest architecture translation [crates/cordial-runtime/src/bin/load.rs:101-107]().
* **Implementation & Data Flow**:
  - Configured through linker hooks (`cordial_linker_set_guest_machine`) [crates/cordial-linker-sys/src/lib.rs:52-54]() to translate guest ELF code caches, handle exclusive monitors (`CORDIAL_GUEST_MONITOR`), and route guest-to-host system calls via `guest_libc`/`guest_sys`/`guest_jni` bridges [crates/cordial-runtime/src/bin/load.rs:101-125]().
* **Sources**: `crates/cordial-linker-sys/src/lib.rs:52-60`, `crates/cordial-runtime/src/bin/load.rs:101-125`

### Stub Symbol
* **Definition**: A placeholder function in the symbol resolution table (`cordial-runtime/src/symtab.rs`) that explicitly fails or aborts when an unimplemented Android API or framework call is invoked by `libroblox.so` [README.md:89-92]().
* **Implementation & Data Flow**: Unlike faking success (which conceals missing behavior and leads to obscure downstream crashes), stub symbols abort or log diagnostic traces (controlled by `CORDIAL_STUB_ABORT=1` and `CORDIAL_STUB_QUIET=1`) to surface API implementation gaps immediately [crates/cordial-runtime/src/bin/load.rs:112-113]().
* **Sources**: `README.md:88-95`, `crates/cordial-runtime/src/bin/load.rs:112-113`

### Idle Spin
* **Definition**: A condition where a thread (frequently the AGDK event loop or Vulkan swapchain acquisition thread) polls millions of times without progress, usually caused by compositor synchronization stalls or unreleased Wayland explicit sync points [docs/NEXT.md:66-70]().
* **Sources**: `docs/NEXT.md:25-70`

---

## 2. Component Mapping Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Linker["Bionic Linker"]
        NL_JNI["JNI Virtual Machine"]
        NL_Loader["Loader Binary"]
        NL_Window["Host Window"]
    end

    subgraph "CodeEntitySpace"
        CE_Linker["cordial_linker_sys::Library"]:::code
        CE_JNI["jnivm::ENV / android_classes.cpp"]:::code
        CE_Loader["cordial_load (load.rs)"]:::code
        CE_Window["cordial_shell::HostWindow"]:::code
    end

    NL_Linker --> CE_Linker
    NL_JNI --> CE_JNI
    NL_Loader --> CE_Loader
    NL_Window --> CE_Window

    classDef code font-family:monospace,background:#f4f4f4;
```
*Sources:* `crates/cordial-linker-sys/src/lib.rs:77-113`, `native/android_classes.cpp:1-20`, `crates/cordial-runtime/src/bin/load.rs:1-20`, `crates/cordial-shell/src/host_window.rs:1-15`

---

## 3. Android Framework & Startup Mechanics

### AGDK (Android Game Development Kit) & GameActivity
* **Definition**: The native Android libraries (`libgameactivity.so`) and event loops used by Roblox to handle lifecycle management, window creation, and touch/motion inputs without heavy Java UI wrappers [native/game_activity.cpp:1-15]().
* **Implementation & Data Flow**: Cordial provides shim implementations for `initializeNativeCode` and input queue processing, feeding ANativeWindow buffers directly to host Vulkan surfaces [native/game_activity.cpp:1-50]().
* **Sources**: `native/game_activity.cpp:1-50`, `crates/cordial-runtime/src/bin/load.rs:81-86`

### FastFlags
* **Definition**: Roblox's dynamic feature flag system (`flags.json`), controlling client-side configuration, experimental rendering paths, and engine behaviors [crates/cordial-runtime/src/flags.rs]().
* **Implementation & Data Flow**: Flags are pre-cached, imported from tools like Bloxstrap, Fishstrap, or Sober, and injected into the engine runtime during bootstrap initialization [README.md:115-116]().
* **Sources**: `crates/cordial-runtime/src/bin/load.rs:37-38`, `README.md:112-118`

### First / Second Regime
* **Definition**: The two distinct startup execution paths taken by the Roblox engine depending on the presence of a valid local flag cache (`flag_cache.dat`) [docs/NEXT.md:25-48]().
* **Implementation & Data Flow**:
  - **First Regime (Cache Miss)**: The engine answers bootstrap calls with `onFlagsFailed`, waits in state 11, fetches flags from the CDN (`getFlags: flag cache miss`), and runs `startLuaApp_` [docs/NEXT.md:32-37](). This regime is susceptible to startup freezes if render steps overlap incorrectly [docs/NEXT.md:66-83]().
  - **Second Regime (Cache Hit)**: The engine answers with `onFlagsLoaded` immediately, skips CDN flag fetches, initializes Lua apps at `onStart` (state 7), and ignores delayed post hooks [docs/NEXT.md:37-41]().
* **Sources**: `docs/NEXT.md:25-48`

### Post Gate
* **Definition**: The synchronization barrier and delay mechanism (controlled by `CORDIAL_POST_GATE`, `CORDIAL_LATE_POST_MS`, and `CORDIAL_POST_ASYNC`) that determines exactly when Cordial notifies the engine that startup parameters and surface handles are fully posted [docs/NEXT.md:55-85]().
* **Implementation & Data Flow**: Improper timing on the post thread can stall the GTK/Wayland main loop or trap the Vulkan render thread inside `vkAcquireNextImageKHR` [docs/NEXT.md:55-65]().
* **Sources**: `docs/NEXT.md:25-90`, `crates/cordial-runtime/src/bin/load.rs:112-120`

---

## 4. Startup Regime and Post Gate Flow

```mermaid
graph TD
    Start[Launch Cordial] --> CheckCache{flag_cache.dat present?}
    
    CheckCache -- "No (First Regime)" --> Miss[Engine logs: getFlags flag cache miss]
    Miss --> State11[Engine stays in State 11]
    State11 --> PostGate[Post Gate / CORDIAL_LATE_POST_MS]
    PostGate --> RenderInit[First Render Step: Bind Workspace]
    RenderInit --> FreezeCheck{Landed in freeze window?}
    FreezeCheck -- Yes --> ClassicFreeze[Classic Startup Freeze #92]
    FreezeCheck -- No --> Healthy[Healthy Startup]

    CheckCache -- "Yes (Second Regime)" --> Hit[Engine logs: onFlagsLoaded]
    Hit --> State7[Engine starts Lua App at State 7]
    State7 --> IgnorePost[Post call ignored / second regime]
    IgnorePost --> Healthy

    classDef default font-family:sans-serif;
```
*Sources:* `docs/NEXT.md:25-95`, `crates/cordial-runtime/src/bin/load.rs:1-125`

---

## 5. Graphics, Windowing & Host Integration

### Subsurface & HostWindow
* **Definition**: The architectural pattern where GTK4/libadwaita owns the primary host window (`HostWindow`), while the Roblox engine renders into a Wayland `wl_subsurface` (`wayland.rs`) positioned precisely over the window's content area [crates/cordial-runtime/src/android/wayland.rs:52-65](), [crates/cordial-shell/src/host_window.rs:1-15]().
* **Implementation & Data Flow**: 
  - `HostWindow` manages window decorations, header bars, and app IDs (`APP_ID = "Cordial"`) [crates/cordial-shell/src/host_window.rs:26-34]().
  - The Wayland backend utilizes `wl_subsurface.set_desync` and position latching to ensure engine frames synchronize correctly with GTK repaints [crates/cordial-runtime/src/android/wayland.rs:73-82]().
* **Sources**: `crates/cordial-runtime/src/android/wayland.rs:52-115`, `crates/cordial-shell/src/host_window.rs:1-75`

### WSI (Window System Integration)
* **Definition**: The Vulkan/EGL interposition layer that translates Android surface creation requests into Wayland (`wl_surface`/`wl_egl_window`) or X11 window surfaces [README.md:88-100]().
* **Implementation & Data Flow**: Interposes `vkGetInstanceProcAddr` and manages swapchain presentation modes, device gating, and ETC2 texture emulation [README.md:100-105]().
* **Sources**: `README.md:85-110`, `crates/cordial-runtime/src/android/window.rs:1-20`

### Devctl
* **Definition**: Cordial's internal automation and control socket (`CORDIAL_DEV_CONTROL`), enabling external test harnesses and agent scripts to inspect, drive, and automate running Roblox instances [crates/cordial-runtime/src/bin/load.rs:74-79]().
* **Sources**: `crates/cordial-runtime/src/bin/load.rs:74-79`, `crates/cordial-runtime/src/devctl.rs`

### Gamescope & PartyDeck
* **Definition**: Specialized host windowing environments and micro-compositors used to isolate or nest game output, manage multi-instance routing, or support specialized display setups [README.md:70-76](), [crates/cordial-shell/src/window.rs:1-40]().
* **Sources**: `README.md:70-78`, `crates/cordial-shell/src/window.rs:1-45`

---

## 6. Shell, Sessions & Build Management

### Store, Latest & CORDIAL_APK
* **Definition**: The content-hashed local build repository (`~/.local/share/cordial/store/`) that manages downloaded Roblox APK versions [README.md:112-118]().
* **Implementation & Data Flow**: 
  - `Latest` resolves the most recent cached or fetched build version [README.md:112-118]().
  - `CORDIAL_APK` overrides the build store path directly via environment configuration.
* **Sources**: `README.md:112-118`, `crates/cordial-shell/src/install.rs`

### Split APK
* **Definition**: APK bundles distributed in multiple architecture- or density-specific segments (e.g., base APK + split config APKs) that Cordial unpacks, verifies, and merges during build acquisition [README.md:112-118]().
* **Sources**: `README.md:112-118`, `crates/cordial-shell/src/install.rs`

### Sober Import
* **Definition**: A compatibility feature allowing Cordial to import an existing official Roblox APK installation from the rival [Sober](https://sober.vinegarhq.org/) runtime directory rather than re-downloading from APKPure [README.md:113-118]().
* **Sources**: `README.md:113-118`, `crates/cordial-shell/src/install.rs`

### PendingJoin, Instance & SessionDir
* **Definition**: Core tracking structures for managing game launch orchestration [crates/cordial-shell/src/window.rs:40-55]().
* **Implementation & Data Flow**:
  - `PendingJoin`: Encapsulates deep-link URLs (`roblox://` or `roblox-player://`) clicked in browsers, carrying ticket metadata to active game instances [crates/cordial-runtime/src/bin/load.rs:88-93](), [crates/cordial-shell/src/window.rs:51-52]().
  - `Instance`: Represents a running client process bound to an isolated profile.
  - `SessionDir`: The per-instance storage directory locked under [ADR-012] to prevent concurrent writes to user data [crates/cordial-runtime/src/bin/load.rs:69-74]().
* **Sources**: `crates/cordial-runtime/src/bin/load.rs:69-93`, `crates/cordial-shell/src/window.rs:40-60`

### Census, Doctor & Mode::VpnRequired
* **Definition**: Diagnostic routines and state evaluators within the shell and updater modules [crates/cordial-shell/src/updater.rs]().
* **Implementation & Data Flow**: 
  - **Census**: Inventories installed profiles, plugins, and build versions.
  - **Doctor (`--doctor`)**: Probes Vulkan capabilities, VR runtimes, and X11 server notices [README.md:150-155]().
  - `Mode::VpnRequired`: Network state flag enforcing connectivity constraints or proxy tunnels.
* **Sources**: `crates/cordial-shell/src/updater.rs`, `README.md:150-155`

---

## 7. Plugins, Security & Architecture Decision Records

### Capability Broker & Bwrap (Bubblewrap)
* **Definition**: The security sandbox architecture governing Deno/TypeScript plugins [README.md:115-120]().
* **Implementation & Data Flow**:
  - **Bwrap (`bwrap`)**: Executes plugins inside unprivileged bubblewrap sub-sandboxes to isolate filesystem and network access [README.md:115-120]().
  - **Capability Broker**: Manages the user consent UI, permission manifests, grants, and denials for capabilities such as `assets.override` and `presence.set` [crates/cordial-shell/src/settings.rs:34-123]().
* **Sources**: `crates/cordial-shell/src/settings.rs:34-123`, `README.md:115-122`

### ADR (Architecture Decision Record)
* **Definition**: Formal documentation documents stored in `docs/adr/` that record significant architectural, design, and policy decisions made throughout Cordial's development (e.g., [ADR-002] core/shell handoff, [ADR-011] Wayland integration, [ADR-036] unsafe boundaries) [README.md:95-100](), [crates/cordial-shell/src/host_window.rs:4-15]().
* **Sources**: `README.md:95-100`, `crates/cordial-shell/src/host_shell.rs:1-15`, `docs/adr/`