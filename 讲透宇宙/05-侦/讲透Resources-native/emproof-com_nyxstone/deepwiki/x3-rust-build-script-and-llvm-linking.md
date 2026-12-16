<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · extra page Rust Build Script and LLVM Linking · fetched 2026-11-16 -->

# Rust Build Script and LLVM Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [bindings/rust/.gitignore](bindings/rust/.gitignore)
- [bindings/rust/build.rs](bindings/rust/build.rs)
- [bindings/rust/rustfmt.toml](bindings/rust/rustfmt.toml)

</details>



## Purpose and Scope

This section details the operation of the Rust package build script located at `bindings/rust/build.rs`. The build script is responsible for discovering LLVM installations on the host system, managing static and dynamic linking flags for LLVM libraries, handling environment variables like `NYXSTONE_LLVM_PREFIX` [bindings/rust/build.rs:7]() and `NYXSTONE_LINK_FFI` [bindings/rust/build.rs:8](), and compiling the vendored C++ core sources (`nyxstone/src/`) alongside the FFI shim (`src/nyxstone_ffi.cpp`) using `cxx_build` [bindings/rust/build.rs:19-23,96-108]().

Sources: [bindings/rust/build.rs:1-114]()

---

## LLVM Discovery and Version Validation

The build script initiates by declaring tracked environment variables using `cargo:rerun-if-env-changed` and checking whether it is executing inside a `DOCS.rs` documentation builder context [bindings/rust/build.rs:25-34](). If `DOCS_RS` is present, the script returns early without linking LLVM or compiling C++ components [bindings/rust/build.rs:32-34]().

LLVM discovery is handled by `search_llvm_config()` [bindings/rust/build.rs:119-156](). This function inspects the `NYXSTONE_LLVM_PREFIX` environment variable to locate a custom LLVM installation directory, falling back to scanning the system `$PATH` [bindings/rust/build.rs:120-130](). It searches for valid binary names, queries their major version via `get_major_version()` [bindings/rust/build.rs:158-165](), and enforces that the detected LLVM major version falls inclusively between `15` and `20` [bindings/rust/build.rs:130-145]().

```mermaid
graph TD
    A["main"] --> B["search_llvm_config"]
    B --> C["env::var(ENV_LLVM_PREFIX)"]
    C -->|Prefix Set| D["PathBuf::join(bin)"]
    C -->|Not Set| E["Scan PATH"]
    D --> F["get_major_version"]
    E --> F
    F --> G["Check Version range 15..=20"]
    G -->|Valid| H["Return llvm_config Path"]
    G -->|Invalid/Missing| I["Panic with Error Message"]

    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Figure 1: LLVM discovery flow mapping environment variables to `search_llvm_config` and version verification.*

Sources: [bindings/rust/build.rs:25-34,119-156]()

---

## Linking Configuration and System Dependencies

Once `llvm-config` is located, the build script queries LLVM's library directory and export parameters [bindings/rust/build.rs:50-56](). It configures Cargo search paths and link libraries using utility functions derived from the `llvm-sys` crate [bindings/rust/build.rs:60-69]().

```mermaid
graph TD
    A["search_llvm_config"] --> B["llvm_config(--libdir)"]
    B --> C["cargo:rustc-link-search=native"]
    A --> D["get_link_libraries"]
    D --> E["cargo:rustc-link-lib"]
    A --> F["get_system_libraries"]
    F --> G["cargo:rustc-link-lib=dylib"]
    H["env::var(ENV_FORCE_FFI_LINKING)"] -->|Present| I["cargo:rustc-link-lib=dylib=ffi"]

    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Figure 2: Linking configuration data flow within `main` utilizing `llvm-config` outputs.*

The script determines whether the target is using MSVC and if an LLVM debug configuration is active, appending `msvcrtd` when necessary [bindings/rust/build.rs:79-81](). Additionally, if `NYXSTONE_LINK_FFI` is specified in the environment, it explicitly instructs Cargo to link against the foreign function interface library (`ffi`) [bindings/rust/build.rs:86-88]().

Sources: [bindings/rust/build.rs:50-89]()

---

## C++ Source Compilation and `cxx_build` Integration

The final stage of the build script compiles the core C++ engine, FFI bridge, and vendored wrapper files using the `cxx` build infrastructure [bindings/rust/build.rs:96-108](). 

The build script compiles the following source files (`sources`):
* `nyxstone/src/nyxstone.cpp` [bindings/rust/build.rs:20]()
* `nyxstone/src/ELFStreamerWrapper.cpp` [bindings/rust/build.rs:21]()
* `src/nyxstone_ffi.cpp` [bindings/rust/build.rs:22]()

It configures include directories pointing to `nyxstone/include`, `nyxstone/vendor`, and LLVM's include path retrieved via `llvm-config` [bindings/rust/build.rs:97-100](). GCC-specific warning suppressions (`-Wno-maybe-uninitialized`) are applied to filter out false positives inside LLVM headers and generated bridge code [bindings/rust/build.rs:102-106](). Finally, all components are compiled into a single static library named `nyxstone_wrap` [bindings/rust/build.rs:108](), and rerun triggers are registered for all listed header and source dependencies [bindings/rust/build.rs:110-113]().

Sources: [bindings/rust/build.rs:11-23,92-114]()

---

