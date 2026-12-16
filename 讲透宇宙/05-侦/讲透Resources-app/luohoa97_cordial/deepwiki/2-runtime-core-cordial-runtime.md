<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 2 Runtime Core (cordial-runtime) · fetched 2026-11-16 -->

# Runtime Core (cordial-runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cordial-linker-sys/src/lib.rs](crates/cordial-linker-sys/src/lib.rs)
- [crates/cordial-runtime/Cargo.toml](crates/cordial-runtime/Cargo.toml)
- [crates/cordial-runtime/src/android/capture.rs](crates/cordial-runtime/src/android/capture.rs)
- [crates/cordial-runtime/src/bin/load.rs](crates/cordial-runtime/src/bin/load.rs)
- [crates/cordial-runtime/src/client_settings.rs](crates/cordial-runtime/src/client_settings.rs)
- [crates/cordial-runtime/src/lib.rs](crates/cordial-runtime/src/lib.rs)
- [crates/cordial-shell/Cargo.toml](crates/cordial-shell/Cargo.toml)
- [crates/cordial-shell/examples/frame_scope_probe.rs](crates/cordial-shell/examples/frame_scope_probe.rs)
- [native/android_classes.cpp](native/android_classes.cpp)
- [native/game_activity.cpp](native/game_activity.cpp)
- [native/init_params.cpp](native/init_params.cpp)

</details>



The `cordial-runtime` crate and its associated native modules form the core execution environment for hosting Roblox's official Android build (`libroblox.so`) natively on Linux [crates/cordial-runtime/src/lib.rs:1-10](). This layer handles loading the 116 MB ELF binary through a vendored AOSP bionic linker [crates/cordial-linker-sys/src/lib.rs:1-7](), instantiating a JNI virtual machine via `libjnivm` [native/android_classes.cpp:1-13](), and emulating required Android NDK and framework surfaces [native/game_activity.cpp:1-18]().

### Diagram: Runtime Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "Host Binaries & Loaders"
        CL[cordial-load] -->|boots| LR[cordial-runtime]
        LR -->|invokes FFI| LS[cordial-linker-sys]
    end

    subgraph "Linker and Bionic Core"
        LS -->|wraps| SH[native/shim.cpp]
        SH -->|loads| SO[libroblox.so]
    end

    subgraph "Emulation & Framework"
        LR -->|integrates| JV[libjnivm]
        JV -->|mirrors classes| AC[native/android_classes.cpp]
        JV -->|drives init| IP[native/init_params.cpp]
        JV -->|drives AGDK| GA[native/game_activity.cpp]
    end

    subgraph "Guest Translation (Optional)"
        LR -->|VR feature| CG[cordial-guest / dynarmic]
    end
```
Sources: `crates/cordial-runtime/src/bin/load.rs:1-20()`, `crates/cordial-linker-sys/src/lib.rs:1-25()`, `native/init_params.cpp:1-15()`, `native/game_activity.cpp:1-18()`

---

## 2.1 Loader and Bionic Linker

The bootstrap path begins with the `cordial-load` binary (`src/bin/load.rs`), which validates environment options, parses configuration, and initiates the dynamic loading process [crates/cordial-runtime/src/bin/load.rs:1-50](). Symbol resolution relies on `cordial-linker-sys`, an FFI wrapper communicating directly with the AOSP bionic linker through `native/shim.cpp` [crates/cordial-linker-sys/src/lib.rs:1-15](). 

Rather than relying on host system libraries, the bionic linker resolves dependencies (`libc.so`, `libandroid.so`, `libEGL.so`, etc.) against virtual symbol tables registered at runtime [crates/cordial-linker-sys/src/lib.rs:139-144](). This subsystem manages TLS layouts, ELF relocations, and execution of static constructors within `libroblox.so`.

For details, see [Loader and Bionic Linker](#2.1).

Sources: `crates/cordial-runtime/src/bin/load.rs:1-50()`, `crates/cordial-linker-sys/src/lib.rs:1-144()`

---

## 2.2 JNI VM and Android Framework Emulation

Roblox's native engine expects a fully functional Java environment to query platform properties, manage activity lifecycles, and handle user inputs [native/android_classes.cpp:1-12](). Cordial embeds `libjnivm` to fulfill these requests by registering Java class mirrors and native method bindings [native/android_classes.cpp:1-15]().

Key components include `DeviceStaticParams`, `NativeGLJavaInterface`, `ClassLoader`, and `GameActivity` state management [native/init_params.cpp:1-25](), [native/game_activity.cpp:98-154](). These classes intercept JNI calls from `libroblox.so`, feeding mock or host-derived parameters to satisfy engine startup requirements.

For details, see [JNI VM and Android Framework Emulation](#2.2).

Sources: `native/init_params.cpp:1-25()`, `native/android_classes.cpp:1-15()`, `native/game_activity.cpp:98-154()`

---

## 2.3 Android NDK Compatibility Layer

To bridge platform-specific APIs invoked by `libroblox.so`, `cordial-runtime` provides implementations of core Android NDK surfaces [crates/cordial-runtime/Cargo.toml:37-104](). This includes event loop processing via `ALooper` and `epoll`, asset loading extracted directly from the APK container (`zip`), and display configuration tracking [native/game_activity.cpp:128-150]().

Additionally, memory allocation is optimized via `mimalloc` integration, satisfying engine expectations for custom allocators (`[DFLog::Mimalloc] Mimalloc integration detected`) [crates/cordial-runtime/Cargo.toml:96-103]().

For details, see [Android NDK Compatibility Layer](#2.3).

Sources: `crates/cordial-runtime/Cargo.toml:37-104()`, `native/game_activity.cpp:128-150()`

---

## 2.4 Guest Architecture Translation (ARM64 / VR)

When targeting ARM64-only builds (such as the Meta Quest VR build) on x86-64 hosts, standard execution is impossible without instruction translation [crates/cordial-runtime/Cargo.toml:22-36](). The `vr` feature gates the inclusion of `cordial-guest`, which leverages the `dynarmic` JIT compiler to run guest ARM64 binaries [crates/cordial-runtime/src/lib.rs:47-69]().

This sub-system provides specialized bridges (`guest_libc`, `guest_sys`, `guest_jni`, `guest_vk`, `guest_xr`) to translate guest system calls and graphics API requests into host-compatible actions [crates/cordial-runtime/src/lib.rs:52-68]().

For details, see [Guest Architecture Translation (ARM64 / VR)](#2.4).

Sources: `crates/cordial-runtime/src/lib.rs:47-69()`, `crates/cordial-runtime/Cargo.toml:22-36()`

### Diagram: Runtime Initialization and Execution Flow

```mermaid
sequenceDiagram
    participant CL as cordial-load
    participant LS as cordial-linker-sys
    participant B as Bionic Linker
    participant JV as libjnivm
    participant E as libroblox.so

    CL->>LS: cordial_linker_init()
    LS->>B: Initialize solist & libdl
    CL->>LS: Register virtual libraries (libc, libandroid)
    CL->>LS: cordial_linker_load_library("libroblox.so")
    B->>E: Map ELF segments & resolve relocations
    CL->>JV: Initialize JavaVM & Register Class Mirrors
    CL->>E: JNI_OnLoad() / initializeNativeCode()
    E->>JV: Query DeviceStaticParams & AssetManager
    JV-->>E: Return emulated Android context
    E->>E: Run game loop / rendering
```
Sources: `crates/cordial-linker-sys/src/lib.rs:135-144()`, `native/game_activity.cpp:1-15()`

---

