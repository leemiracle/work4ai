<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 11 Software Catalog & Toolchain · fetched 2026-11-16 -->

# Software Catalog & Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native-sidecar/tests/builtin_conformance.rs](crates/native-sidecar/tests/builtin_conformance.rs)
- [packages/build-tools/bridge-src/builtins/builtin-modules.ts](packages/build-tools/bridge-src/builtins/builtin-modules.ts)
- [packages/build-tools/bridge-src/builtins/events.ts](packages/build-tools/bridge-src/builtins/events.ts)
- [packages/build-tools/bridge-src/builtins/fetch.ts](packages/build-tools/bridge-src/builtins/fetch.ts)
- [packages/build-tools/bridge-src/builtins/process.ts](packages/build-tools/bridge-src/builtins/process.ts)
- [packages/build-tools/bridge-src/builtins/whatwg-url.ts](packages/build-tools/bridge-src/builtins/whatwg-url.ts)
- [packages/build-tools/bridge-src/polyfills/abort.ts](packages/build-tools/bridge-src/polyfills/abort.ts)
- [packages/build-tools/bridge-src/polyfills/blob-file.ts](packages/build-tools/bridge-src/polyfills/blob-file.ts)
- [packages/build-tools/bridge-src/polyfills/dom-events.ts](packages/build-tools/bridge-src/polyfills/dom-events.ts)
- [packages/build-tools/bridge-src/polyfills/text-encoding.ts](packages/build-tools/bridge-src/polyfills/text-encoding.ts)
- [packages/build-tools/bridge-src/polyfills/whatwg-url.ts](packages/build-tools/bridge-src/polyfills/whatwg-url.ts)
- [software/coreutils/package.json](software/coreutils/package.json)
- [software/curl/native/c/overlay/lib/curl_setup.h](software/curl/native/c/overlay/lib/curl_setup.h)
- [software/curl/native/c/overlay/lib/vtls/vtls.c](software/curl/native/c/overlay/lib/vtls/vtls.c)
- [software/diffutils/package.json](software/diffutils/package.json)
- [software/findutils/package.json](software/findutils/package.json)
- [software/gawk/package.json](software/gawk/package.json)
- [software/git/agentos-package.json](software/git/agentos-package.json)
- [software/grep/package.json](software/grep/package.json)
- [software/gzip/package.json](software/gzip/package.json)
- [software/sed/package.json](software/sed/package.json)
- [software/tar/package.json](software/tar/package.json)
- [software/wget/native/c/overlay/src/wasi_ssl.c](software/wget/native/c/overlay/src/wasi_ssl.c)
- [toolchain/c/Makefile](toolchain/c/Makefile)
- [toolchain/c/scripts/build-curl-upstream.sh](toolchain/c/scripts/build-curl-upstream.sh)
- [toolchain/c/scripts/build-wget-upstream.sh](toolchain/c/scripts/build-wget-upstream.sh)

</details>



The `software/` directory and the associated `toolchain/` infrastructure provide the execution environment for AgentOS. This system manages the lifecycle of **Software Packages**—portable units containing WASM binaries, configuration, and adapters—and the specialized toolchain required to compile POSIX-compatible C and Rust code into WebAssembly (WASI).

## Software Packages

Software in AgentOS is organized into discrete packages located in the `software/` directory. Each package is defined by an `agentos-package.json` manifest, which specifies the binaries, versioning, and environment configuration for that package.

### Package Anatomy
A standard package (e.g., `software/git`) contains:
*   **`agentos-package.json`**: Metadata including name, version, and binary mappings [software/git/agentos-package.json:1-10]().
*   **`bin/`**: The compiled WASM binaries (e.g., `git.wasm`).
*   **`dist/package/`**: The staged distribution ready for deployment.

### Toolchain CLI (`agentos-toolchain`)
The `agentos-toolchain` CLI manages the development lifecycle of these packages:
1.  **Stage**: Prepares the build environment.
2.  **Build**: Compiles source code to WASM.
3.  **Pack**: Bundles the package into an `.aospkg` format.
4.  **Publish**: Uploads the package to the AgentOS registry.

For details on package structure and CLI usage, see **[Software Packages (@agentos-software/*)](#11.1)**.

---

## WASM & C Toolchain

AgentOS uses a custom toolchain to enable complex POSIX software (like `curl`, `sqlite3`, and `git`) to run within the WASI environment. This involves a patched `wasi-libc` and a specialized build pipeline.

### The C Build Pipeline
The `toolchain/c/Makefile` orchestrates the compilation of C programs. It downloads the `wasi-sdk` [toolchain/c/Makefile:123-140](), applies patches to `wasi-libc` to support missing syscalls (like `pipe`, `dup`, and `signal`), and compiles packages using `clang` targeted at `wasm32-wasip1` [toolchain/c/Makefile:64]().

### Supported Software
The toolchain currently builds a wide array of standard utilities:
*   **Networking**: `curl`, `wget`, `ssh` [toolchain/c/Makefile:72-73]().
*   **Data**: `sqlite3` [toolchain/c/Makefile:72]().
*   **Utilities**: `grep`, `zip`, `unzip`, `tree` [toolchain/c/Makefile:72-73]().

### Rust Build-std
For Rust-based packages, the toolchain utilizes the `wasm32-wasip1` target and `build-std` to ensure that the resulting WASM binaries are optimized for the AgentOS runtime.

For details on the C toolchain, patched libc, and build targets, see **[WASM & C Toolchain](#11.2)**.

---

## System Integration: Natural Language to Code Entity Space

The following diagrams illustrate how high-level software concepts map to specific entities in the AgentOS codebase.

### Software Execution Mapping
This diagram shows how a user's intent to run a command (Natural Language Space) translates into the loading and execution of specific WASM entities (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run git status'"]
        PkgConcept["'The Git Package'"]
    end

    subgraph "Code Entity Space"
        Manifest["agentos-package.json"]
        WasmBin["bin/git.wasm"]
        Sidecar["agent-os-sidecar"]
        VMSession["CreateVmRequest"]
    end

    UserIntent -->|Triggers| Sidecar
    PkgConcept -->|Defined by| Manifest
    Manifest -->|Points to| WasmBin
    Sidecar -->|Loads via| VMSession
    VMSession -->|Executes| WasmBin
```
**Sources:** [crates/native-sidecar/tests/builtin_conformance.rs:171-182](), [software/git/agentos-package.json:1-10]()

### Toolchain Component Mapping
This diagram maps the conceptual "Build Process" to the specific scripts and Makefiles that perform the work.

```mermaid
graph LR
    subgraph "Natural Language Space"
        BuildCmd["'Compile C to WASM'"]
        PatchSys["'Patch the OS Library'"]
    end

    subgraph "Code Entity Space"
        Makefile["toolchain/c/Makefile"]
        WasiSDK["vendor/wasi-sdk"]
        PatchedLibc["sysroot/lib/wasm32-wasi/libc.a"]
        BuildCurl["toolchain/c/scripts/build-curl-upstream.sh"]
    end

    BuildCmd --> Makefile
    Makefile --> WasiSDK
    PatchSys --> Makefile
    Makefile --> PatchedLibc
    Makefile --> BuildCurl
```
**Sources:** [toolchain/c/Makefile:56-61](), [toolchain/c/Makefile:123-140](), [toolchain/c/scripts/build-curl-upstream.sh:1-5]()

---

## Software Registry Summary

| Category | Key Packages | Code Location |
| :--- | :--- | :--- |
| **Core Utils** | `coreutils`, `findutils`, `grep`, `sed` | `software/coreutils/`, `software/grep/` |
| **Networking** | `curl`, `wget`, `git` | `software/curl/`, `software/git/` |
| **Database** | `sqlite3` | `software/sqlite3/` (via toolchain/c) |
| **Compression** | `zip`, `gzip`, `tar` | `software/zip/`, `software/tar/` |

**Sources:** [toolchain/c/Makefile:72-73](), [software/coreutils/package.json:1-5](), [software/git/agentos-package.json:1-5]()

---

