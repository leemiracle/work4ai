<!-- source: DeepWiki mcp.deepwiki.com · repo contentauth/c2pa-rs · page 4 C FFI Interface · fetched 2026-11-28 -->

# C FFI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/library-release.yml](.github/workflows/library-release.yml)
- [.github/workflows/tier-2.yml](.github/workflows/tier-2.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Makefile](Makefile)
- [c2pa_c_ffi/CHANGELOG.md](c2pa_c_ffi/CHANGELOG.md)
- [c2pa_c_ffi/Cargo.toml](c2pa_c_ffi/Cargo.toml)
- [c2pa_c_ffi/Makefile](c2pa_c_ffi/Makefile)
- [c2pa_c_ffi/src/c_api.rs](c2pa_c_ffi/src/c_api.rs)
- [c2pa_c_ffi/src/cimpl/utils.rs](c2pa_c_ffi/src/cimpl/utils.rs)
- [c2pa_c_ffi/src/json_api.rs](c2pa_c_ffi/src/json_api.rs)
- [c2pa_c_ffi/src/lib.rs](c2pa_c_ffi/src/lib.rs)
- [c2pa_c_ffi/src/maybe_send_sync.rs](c2pa_c_ffi/src/maybe_send_sync.rs)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/Cargo.toml](cli/Cargo.toml)
- [macros/CHANGELOG.md](macros/CHANGELOG.md)
- [make_release.ps1](make_release.ps1)
- [sdk/tests/test_reader.rs](sdk/tests/test_reader.rs)

</details>



## Purpose and Scope

The C FFI (Foreign Function Interface) provides C-compatible bindings to the c2pa Rust SDK, enabling integration with C, C++, Objective-C, Swift, and other languages that can interoperate with C ABIs. This interface exposes core SDK functionality including manifest creation, validation, signing, and reading through a safe, cross-platform API.

For information about using the Rust SDK directly, see [Core SDK](#2). For command-line usage, see [Command Line Tool](#3). For detailed API function reference, see [API Reference](#4.1).

**Sources:** [c2pa_c_ffi/Cargo.toml:1-52](), [c2pa_c_ffi/src/lib.rs:1-35]()

---

## Architecture Overview

### Component Layering

```mermaid
graph TB
    subgraph "C/C++ Application Layer"
        CApp["C/C++ Application"]
    end
    
    subgraph "C FFI Interface (c2pa-c-ffi)"
        CApi["c_api.rs<br/>C Function Exports"]
        JsonApi["json_api.rs<br/>File-based JSON API"]
        Stream["C2paStream<br/>I/O Abstraction"]
        Registry["PointerRegistry<br/>Memory Tracking"]
        SignerInfo["SignerInfo<br/>Signer Config"]
    end
    
    subgraph "Rust SDK Core"
        Builder["Builder"]
        Reader["Reader"]
        Context["Context"]
        Settings["Settings"]
    end
    
    CApp -->|"c2pa_builder_new()"| CApi
    CApp -->|"c2pa_sign_file()"| JsonApi
    CApi -->|"Box::into_raw()"| Registry
    CApi --> Stream
    CApi --> SignerInfo
    CApi --> Builder
    CApi --> Reader
    CApi --> Context
    CApi --> Settings
    JsonApi --> Builder
    JsonApi --> Reader
```

**Description:** The C FFI sits between C/C++ applications and the Rust SDK core. The `c_api.rs` module exports C-compatible functions that wrap Rust types using raw pointers. The `PointerRegistry` tracks all allocated pointers to prevent memory leaks. `C2paStream` provides platform-agnostic I/O. The `json_api.rs` module offers simplified file-based operations for common use cases.

**Sources:** [c2pa_c_ffi/src/c_api.rs:1-50](), [c2pa_c_ffi/src/lib.rs:13-35](), [c2pa_c_ffi/src/json_api.rs:1-50]()

---

### Type Mapping: Rust to C

```mermaid
graph LR
    subgraph "Rust Types"
        RBuilder["Builder"]
        RReader["Reader"]
        RContext["Arc<Context>"]
        RSettings["Settings"]
    end
    
    subgraph "C Opaque Types"
        CBuilder["C2paBuilder*"]
        CReader["C2paReader*"]
        CContext["C2paContext*"]
        CSettings["C2paSettings*"]
    end
    
    subgraph "Conversion Layer"
        BoxIntoRaw["Box::into_raw()"]
        ArcIntoRaw["Arc::into_raw()"]
        Registry["PointerRegistry<br/>track_box()<br/>track_arc()"]
    end
    
    RBuilder -->|"box_tracked!()"| BoxIntoRaw
    RReader -->|"box_tracked!()"| BoxIntoRaw
    RContext -->|"track_arc()"| ArcIntoRaw
    RSettings -->|"box_tracked!()"| BoxIntoRaw
    
    BoxIntoRaw --> Registry
    ArcIntoRaw --> Registry
    
    Registry --> CBuilder
    Registry --> CReader
    Registry --> CContext
    Registry --> CSettings
```

**Description:** Rust types are converted to C-compatible opaque pointers using `Box::into_raw()` for owned types and `Arc::into_raw()` for shared types. The `PointerRegistry` tracks each pointer with its type ID and cleanup function. The `box_tracked!()` and `track_arc()` macros combine allocation and registration in one step. C code sees these as opaque `struct` pointers defined in `c2pa.h`.

**Sources:** [c2pa_c_ffi/src/c_api.rs:70-95](), [c2pa_c_ffi/src/cimpl/utils.rs:176-240]()

---

## Memory Management System

### PointerRegistry Architecture

The `PointerRegistry` implements automatic memory leak detection and type-safe pointer management:

```mermaid
graph TB
    subgraph "Allocation Flow"
        Alloc["box_tracked!(value)"]
        Track["PointerRegistry::track()"]
        Store["HashMap<usize, TypeId, CleanupFn>"]
        Return["Return *mut T to C"]
        
        Alloc --> Track
        Track --> Store
        Track --> Return
    end
    
    subgraph "Validation Flow"
        Deref["deref_or_return!(ptr)"]
        Validate["PointerRegistry::validate()"]
        TypeCheck["TypeId == expected?"]
        
        Deref --> Validate
        Validate --> TypeCheck
        TypeCheck -->|"Yes"| Safe["Safe to use"]
        TypeCheck -->|"No"| Error["CimplError::wrong_pointer_type"]
    end
    
    subgraph "Cleanup Flow"
        Free["cimpl_free(ptr)"]
        Remove["HashMap::remove(ptr)"]
        Cleanup["cleanup()"]
        Drop["Box::from_raw() or Arc::from_raw()"]
        
        Free --> Remove
        Remove --> Cleanup
        Cleanup --> Drop
    end
    
    subgraph "Leak Detection"
        Shutdown["Program Exit"]
        DropRegistry["PointerRegistry::drop()"]
        CheckLeaks["HashMap.is_empty()?"]
        WarnLeaks["⚠️  WARNING: N pointers not freed"]
        
        Shutdown --> DropRegistry
        DropRegistry --> CheckLeaks
        CheckLeaks -->|"No"| WarnLeaks
    end
```

**Description:** When Rust allocates a pointer via `box_tracked!()`, it registers the pointer address, type ID, and a cleanup closure in a global `HashMap`. Before dereferencing, macros like `deref_or_return!()` call `validate()` to ensure the pointer exists and has the correct type. When `cimpl_free()` is called, the registry removes the entry and runs the cleanup function to call `Box::from_raw()` or `Arc::from_raw()`. At program shutdown, the registry's `Drop` implementation warns about any remaining pointers, indicating memory leaks in C code.

**Sources:** [c2pa_c_ffi/src/cimpl/utils.rs:29-175](), [c2pa_c_ffi/src/cimpl/utils.rs:176-249]()

---

### Tracking Function Reference

| Function | Purpose | Cleanup Method | Use Case |
|----------|---------|----------------|----------|
| `track_box<T>()` | Track `Box<T>` pointer | `Box::from_raw()` | Single-ownership types (Builder, Reader) |
| `track_arc<T>()` | Track `Arc<T>` pointer | `Arc::from_raw()` | Shared-ownership types (Context) |
| `track_arc_mutex<T>()` | Track `Arc<Mutex<T>>` | `Arc::from_raw()` | Thread-safe mutable shared state |

**Sources:** [c2pa_c_ffi/src/cimpl/utils.rs:176-240]()

---

### Untracking Pattern

For functions that consume ownership (move pointer back from C to Rust):

```mermaid
sequenceDiagram
    participant C as C Code
    participant FFI as FFI Function
    participant Registry as PointerRegistry
    participant Rust as Rust SDK
    
    C->>FFI: c2pa_context_builder_build(builder)
    FFI->>Registry: untrack(builder_ptr, TypeId)
    Registry-->>FFI: Ok(())
    FFI->>Rust: Box::from_raw(builder_ptr)
    Rust->>Rust: builder.build()
    Rust-->>FFI: Arc<Context>
    FFI->>Registry: track_arc(context_ptr)
    FFI-->>C: C2paContext*
```

**Description:** When an FFI function takes ownership of a tracked pointer (e.g., `c2pa_context_builder_build` consumes the builder), it must call `untrack()` before `Box::from_raw()`. This prevents the registry from holding a stale entry that would cause a double-free if `cimpl_free()` were called on the consumed pointer. The pattern is: validate → untrack → take ownership → track new pointer (if any).

**Sources:** [c2pa_c_ffi/src/cimpl/utils.rs:79-115](), [c2pa_c_ffi/src/c_api.rs:430-465]()

---

## Platform Build Configuration

### Supported Target Platforms

```mermaid
graph TB
    subgraph "Desktop Platforms"
        MacUniversal["universal-apple-darwin<br/>Universal Binary"]
        MacARM["aarch64-apple-darwin<br/>Apple Silicon"]
        MacX86["x86_64-apple-darwin<br/>Intel Mac"]
        WinX86["x86_64-pc-windows-msvc<br/>Windows x64"]
        WinARM["aarch64-pc-windows-msvc<br/>Windows ARM64"]
        LinuxX86["x86_64-unknown-linux-gnu<br/>Linux x64"]
        LinuxARM["aarch64-unknown-linux-gnu<br/>Linux ARM64"]
    end
    
    subgraph "Mobile Platforms - iOS"
        IOSDevice["aarch64-apple-ios<br/>iPhone/iPad"]
        IOSSimX86["x86_64-apple-ios<br/>Simulator (Intel)"]
        IOSSimARM["aarch64-apple-ios-sim<br/>Simulator (Apple Silicon)"]
    end
    
    subgraph "Mobile Platforms - Android"
        AndroidARM64["aarch64-linux-android<br/>64-bit devices"]
        AndroidARMv7["armv7-linux-androideabi<br/>32-bit devices"]
        AndroidX86["i686-linux-android<br/>32-bit emulators"]
        AndroidX86_64["x86_64-linux-android<br/>64-bit emulators"]
    end
    
    subgraph "Web Platform"
        WASM["wasm32-unknown-emscripten<br/>Side Module (.wasm + .a)"]
    end
    
    subgraph "Build Tools"
        Cargo["cargo build"]
        Cross["cross (Android)"]
        Xcode["Xcode SDK (iOS)"]
        Emscripten["emcc (WASM)"]
    end
    
    MacUniversal --> Cargo
    MacARM --> Cargo
    MacX86 --> Cargo
    WinX86 --> Cargo
    WinARM --> Cargo
    LinuxX86 --> Cargo
    LinuxARM --> Cargo
    
    IOSDevice --> Xcode
    IOSSimX86 --> Xcode
    IOSSimARM --> Xcode
    
    AndroidARM64 --> Cross
    AndroidARMv7 --> Cross
    AndroidX86 --> Cross
    AndroidX86_64 --> Cross
    
    WASM --> Emscripten
```

**Description:** The C FFI supports 15+ platform targets across desktop, mobile, and web. Desktop targets use standard `cargo build`. Android targets require the `cross` tool which runs compilation inside Docker containers with the Android NDK. iOS targets use the Xcode SDK via `SDKROOT` environment variable. Emscripten targets compile to WebAssembly using `emcc` with threading support (`-pthread -sUSE_PTHREADS=1 -sSIDE_MODULE=1`).

**Sources:** [c2pa_c_ffi/Makefile:1-254](), [.github/workflows/library-release.yml:1-168]()

---

### Build Artifact Structure

Each platform build produces a zip file with the following structure:

| Path | Contents | Platforms |
|------|----------|-----------|
| `include/c2pa.h` | C header file with function declarations | All |
| `lib/libc2pa_c.so` | Shared library | Linux |
| `lib/libc2pa_c.dylib` | Dynamic library | macOS |
| `lib/c2pa_c.dll` | Dynamic library | Windows |
| `lib/libc2pa_c.a` | Static library | iOS, Android, WASM |
| `lib/c2pa_c.wasm` | WebAssembly side module | Emscripten only |

**Sources:** [c2pa_c_ffi/Makefile:33-68](), [.github/workflows/library-release.yml:113-165]()

---

### Platform-Specific Build Flags

```mermaid
graph LR
    subgraph "Android"
        AndroidFlags["RUSTFLAGS<br/>-C link-arg=-Wl,-z,max-page-size=16384"]
        AndroidReason["16KB page size alignment<br/>requirement"]
        AndroidFlags --> AndroidReason
    end
    
    subgraph "Emscripten"
        WasmFlags["RUSTFLAGS<br/>-C target-feature=+atomics,+bulk-memory<br/>-C link-arg=-pthread<br/>-C link-arg=-sUSE_PTHREADS=1<br/>-C link-arg=-sSIDE_MODULE=1"]
        WasmReason["Enable threading<br/>Side module for dynamic loading"]
        WasmFlags --> WasmReason
    end
    
    subgraph "iOS"
        IOSFlags["IPHONEOS_DEPLOYMENT_TARGET=15.0<br/>SDKROOT=xcrun -sdk iphoneos"]
        IOSReason["Minimum iOS version<br/>SDK path"]
        IOSFlags --> IOSReason
    end
    
    subgraph "macOS"
        MacFlags["install_name_tool -id @rpath/libc2pa_c.dylib"]
        MacReason["Set runtime search path<br/>for dynamic linking"]
        MacFlags --> MacReason
    end
```

**Description:** Android builds require 16KB page alignment for modern Android versions. Emscripten builds enable atomics and bulk-memory WebAssembly features plus pthread support to create thread-safe side modules. iOS builds specify minimum deployment target and SDK path via environment variables. macOS builds use `install_name_tool` to set the `@rpath` ID for proper dynamic library loading.

**Sources:** [c2pa_c_ffi/Makefile:21-31](), [.github/workflows/tier-2.yml:104-108](), [c2pa_c_ffi/Makefile:98-161]()

---

## C API Patterns

### Context and Settings Flow

```mermaid
sequenceDiagram
    participant App as C Application
    participant API as C API
    participant Settings as C2paSettings
    participant Builder as C2paContextBuilder
    participant Context as C2paContext
    
    App->>API: c2pa_settings_new()
    API-->>App: C2paSettings*
    
    App->>API: c2pa_settings_set_value(settings, "verify.verify_after_sign", "true")
    API->>Settings: settings.set_value(path, value)
    
    App->>API: c2pa_context_builder_new()
    API-->>App: C2paContextBuilder*
    
    App->>API: c2pa_context_builder_set_settings(builder, settings)
    API->>Builder: builder.set_settings(settings)
    
    App->>API: c2pa_context_builder_build(builder)
    API->>Builder: untrack(builder_ptr)
    API->>Builder: Box::from_raw(builder)
    API->>Context: builder.build() → Arc<Context>
    API->>Context: track_arc(context_ptr)
    API-->>App: C2paContext*
    
    Note over App,Context: Context is immutable and shareable<br/>Can be used by multiple Builder/Reader instances
```

**Description:** The pattern starts by creating mutable `C2paSettings` and `C2paContextBuilder` objects. Settings are configured via `c2pa_settings_set_value()` using dot-notation paths (e.g., `"verify.verify_after_sign"`). The builder is configured with settings, then `c2pa_context_builder_build()` consumes the builder (untracking it) and produces an immutable, shareable `Arc<Context>`. This context can then be passed to `c2pa_reader_from_context()` or `c2pa_builder_from_context()` to create configured instances.

**Sources:** [c2pa_c_ffi/src/c_api.rs:296-463](), [sdk/tests/test_reader.rs:110-148]()

---

### Stream-Based I/O

The `C2paStream` trait abstracts platform-specific I/O:

```mermaid
graph TB
    subgraph "C Application"
        CStream["Custom stream<br/>(file, memory, network)"]
        ReadCallback["read_callback(context, buffer, size)"]
        WriteCallback["write_callback(context, buffer, size)"]
        SeekCallback["seek_callback(context, offset, whence)"]
    end
    
    subgraph "C FFI Layer"
        StreamStruct["C2paStream {<br/>  context: *const (),<br/>  read: ReadCallback,<br/>  write: WriteCallback,<br/>  seek: SeekCallback<br/>}"]
    end
    
    subgraph "Rust Traits"
        ReadImpl["impl Read for C2paStream"]
        WriteImpl["impl Write for C2paStream"]
        SeekImpl["impl Seek for C2paStream"]
    end
    
    CStream --> ReadCallback
    CStream --> WriteCallback
    CStream --> SeekCallback
    ReadCallback --> StreamStruct
    WriteCallback --> StreamStruct
    SeekCallback --> StreamStruct
    StreamStruct --> ReadImpl
    StreamStruct --> WriteImpl
    StreamStruct --> SeekImpl
    
    ReadImpl -->|"used by"| ReaderAPI["Reader::from_stream()"]
    WriteImpl -->|"used by"| BuilderAPI["Builder::sign()"]
    SeekImpl -->|"used by"| Both["Both Reader and Builder"]
```

**Description:** C applications provide callback functions for read/write/seek operations along with a context pointer (e.g., `FILE*` or custom struct). The `C2paStream` struct wraps these callbacks and implements Rust's `Read`, `Write`, and `Seek` traits. This allows the Rust SDK to work with any I/O source the C application provides, whether files, memory buffers, network streams, or custom implementations.

**Sources:** [c2pa_c_ffi/src/c2pa_stream.rs:1-100]() (file not shown but referenced), [c2pa_c_ffi/src/c_api.rs:207-218]()

---

### Callback-Based Signing

```mermaid
sequenceDiagram
    participant App as C Application
    participant API as C FFI
    participant Signer as CallbackSigner
    participant SDK as C2PA SDK
    
    App->>API: c2pa_signer_create(callback, context, alg, certs, time_authority_url)
    API->>Signer: CallbackSigner::new(callback, alg, certs)
    API-->>App: C2paSigner*
    
    App->>API: c2pa_builder_new()
    API-->>App: C2paBuilder*
    
    App->>API: c2pa_builder_sign(builder, signer, format, source, dest)
    API->>SDK: builder.sign(signer, format, source, dest)
    SDK->>Signer: signer.sign(data)
    Signer->>App: callback(context, data, len, signed_bytes, signed_len)
    App-->>Signer: isize (signed_len or -1)
    Signer-->>SDK: Result<Vec<u8>>
    SDK-->>API: Result<Vec<u8>> (manifest_data)
    API-->>App: c_uchar* (manifest bytes)
```

**Description:** The application provides a `SignerCallback` function that implements the actual signing operation (e.g., using a hardware token or key management service). When `c2pa_builder_sign()` is called, the SDK invokes this callback with the data to be signed. The callback writes the signature to a pre-allocated buffer and returns the signature length, or -1 on error. This pattern allows C applications to control the signing process while the SDK handles manifest generation and embedding.

**Sources:** [c2pa_c_ffi/src/c_api.rs:203-218](), [c2pa_c_ffi/src/c_api.rs:900-1050]() (approximate location)

---

### Error Handling Pattern

All C API functions follow a consistent error handling pattern:

| Return Type | Success Value | Error Value | Error Retrieval |
|-------------|---------------|-------------|-----------------|
| `*mut T` | Non-NULL pointer | `NULL` | `c2pa_error()` |
| `c_int` | `0` | `-1` | `c2pa_error()` |
| `*mut c_char` | Non-NULL string | `NULL` or empty string | `c2pa_error()` |

**Example Flow:**
1. C calls `c2pa_builder_new()`
2. If allocation fails, returns `NULL`
3. C calls `c2pa_error()` to get error message
4. C calls `c2pa_release_string()` to free error message

**Sources:** [c2pa_c_ffi/src/c_api.rs:235-271](), [c2pa_c_ffi/src/error.rs:1-100]() (file not fully shown)

---

## Feature Flags and Conditional Compilation

The C FFI supports multiple feature configurations:

```mermaid
graph TB
    subgraph "Crypto Backends"
        OpenSSL["openssl<br/>(default)"]
        RustCrypto["rust_native_crypto"]
    end
    
    subgraph "Network Features"
        HTTP["http<br/>(reqwest blocking + async)"]
        NoHTTP["No HTTP<br/>(for WASM -Z build-std)"]
    end
    
    subgraph "I/O Features"
        FileIO["file_io<br/>(std::fs operations)"]
        StreamOnly["Stream-only<br/>(C2paStream)"]
    end
    
    subgraph "Optional Features"
        Thumbnails["add_thumbnails<br/>(image processing)"]
        PDF["pdf<br/>(PDF support)"]
    end
    
    subgraph "Platform-Specific"
        Desktop["Desktop Build<br/>openssl + http + file_io + thumbnails"]
        WASM["WASM Build<br/>rust_native_crypto (no http, no thumbnails)"]
    end
    
    OpenSSL --> Desktop
    HTTP --> Desktop
    FileIO --> Desktop
    Thumbnails --> Desktop
    
    RustCrypto --> WASM
    StreamOnly --> WASM
```

**Description:** The default feature set includes OpenSSL for cryptography, HTTP support via `reqwest`, file I/O, and thumbnail generation. For WASM builds (especially with `-Z build-std=panic_abort`), HTTP and thumbnails are disabled because `wasm-bindgen-futures` conflicts with `panic_abort`. The `rust_native_crypto` feature uses pure-Rust cryptography instead of OpenSSL, useful for platforms where OpenSSL is unavailable or undesirable.

**Sources:** [c2pa_c_ffi/Cargo.toml:20-28](), [c2pa_c_ffi/Makefile:20-21]()

---

## Build Automation

### Release Workflow

```mermaid
graph TB
    subgraph "Trigger"
        Tag["Git Tag: c2pa-v*"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Build Matrix (15 targets)"
        Desktop["Desktop<br/>Mac/Win/Linux"]
        Mobile["Mobile<br/>iOS/Android"]
        Web["Web<br/>Emscripten"]
    end
    
    subgraph "Build Process"
        Checkout["Checkout code"]
        Toolchain["Install Rust toolchain"]
        Cache["Cache dependencies"]
        Make["make release TARGET=..."]
        Zip["Create zip:<br/>c2pa-vX.Y.Z-PLATFORM.zip"]
    end
    
    subgraph "Artifacts"
        Upload["Upload to workflow artifacts"]
        Release["Create GitHub Release"]
        Attach["Attach all zips"]
    end
    
    Tag --> Desktop
    Tag --> Mobile
    Tag --> Web
    Manual --> Desktop
    Manual --> Mobile
    Manual --> Web
    
    Desktop --> Checkout
    Mobile --> Checkout
    Web --> Checkout
    
    Checkout --> Toolchain
    Toolchain --> Cache
    Cache --> Make
    Make --> Zip
    Zip --> Upload
    Upload --> Release
    Release --> Attach
```

**Description:** When a tag matching `c2pa-v*` is pushed, GitHub Actions triggers 15 parallel build jobs (one per platform). Each job installs the appropriate toolchain, caches dependencies, runs `make release` with the target platform, and creates a versioned zip file. All artifacts are uploaded to the workflow, then a release job collects them and creates a GitHub release with all platform binaries attached.

**Sources:** [.github/workflows/library-release.yml:1-168](), [.github/workflows/tier-2.yml:1-109]()

---

### Platform-Specific Build Steps

**macOS Universal Binary:**
```
1. Build aarch64-apple-darwin (Apple Silicon)
2. Build x86_64-apple-darwin (Intel)
3. Use lipo to create universal binary
4. Run install_name_tool to set @rpath
5. Generate debug symbols with dsymutil
6. Strip binary
7. Zip: include/ lib/ libc2pa_c.dylib.dSYM.zip
```

**Windows (MSVC):**
```
1. Detect Visual Studio installation via vswhere.exe
2. Run vcvars64.bat to set up MSVC environment
3. Add cl.exe and clang to PATH
4. Build with target aarch64-pc-windows-msvc or x86_64-pc-windows-msvc
5. Zip: include/ lib/ (c2pa_c.dll + c2pa_c.lib)
```

**Android (cross):**
```
1. Install cross tool (Docker-based cross-compilation)
2. Set RUSTFLAGS with 16KB page alignment
3. Use separate target directory to avoid glibc conflicts
4. cross build --target=<android-target>
5. Zip: include/ lib/ (libc2pa_c.so)
```

**iOS:**
```
1. Set SDKROOT via xcrun -sdk iphoneos|iphonesimulator
2. Set IPHONEOS_DEPLOYMENT_TARGET=15.0
3. cargo build --target=<ios-target>
4. Zip: include/ lib/ (libc2pa_c.a static library)
```

**Emscripten:**
```
1. Install Emscripten SDK (emsdk)
2. Activate latest emsdk version
3. Install Rust nightly + rust-src component
4. Set RUSTFLAGS with threading and side-module flags
5. cargo +nightly build -Z build-std=std,panic_unwind
6. Zip: include/ lib/ (libc2pa_c.a + c2pa_c.wasm)
```

**Sources:** [c2pa_c_ffi/Makefile:98-230](), [make_release.ps1:1-125](), [.github/workflows/library-release.yml:65-108]()

---

