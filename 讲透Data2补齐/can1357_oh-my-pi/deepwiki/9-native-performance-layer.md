<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 9 Native Performance Layer · fetched 2026-11-22 -->

# Native Performance Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/actions/bazel-cache/action.yml](.github/actions/bazel-cache/action.yml)
- [.github/actions/bun-install/action.yml](.github/actions/bun-install/action.yml)
- [.github/actions/native-artifacts/action.yml](.github/actions/native-artifacts/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [BUILD.bazel](BUILD.bazel)
- [MODULE.bazel](MODULE.bazel)
- [bazel/platforms/BUILD.bazel](bazel/platforms/BUILD.bazel)
- [bazel/toolchains/BUILD.bazel](bazel/toolchains/BUILD.bazel)
- [bazel/toolchains/msvc/NOTES.md](bazel/toolchains/msvc/NOTES.md)
- [bazel/toolchains/msvc/cc.bzl](bazel/toolchains/msvc/cc.bzl)
- [bazel/toolchains/msvc/sysroot.bzl](bazel/toolchains/msvc/sysroot.bzl)
- [docs/natives-addon-loader-runtime.md](docs/natives-addon-loader-runtime.md)
- [docs/natives-architecture.md](docs/natives-architecture.md)
- [docs/natives-binding-contract.md](docs/natives-binding-contract.md)
- [docs/natives-build-release-debugging.md](docs/natives-build-release-debugging.md)
- [docs/natives-media-system-utils.md](docs/natives-media-system-utils.md)
- [docs/natives-rust-task-cancellation.md](docs/natives-rust-task-cancellation.md)
- [docs/natives-shell-pty-process.md](docs/natives-shell-pty-process.md)
- [docs/porting-to-natives.md](docs/porting-to-natives.md)
- [packages/agent/CHANGELOG.md](packages/agent/CHANGELOG.md)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/catalog/CHANGELOG.md](packages/catalog/CHANGELOG.md)
- [packages/catalog/scripts/generate-models.ts](packages/catalog/scripts/generate-models.ts)
- [packages/catalog/scripts/generated-policies.ts](packages/catalog/scripts/generated-policies.ts)
- [packages/catalog/src/compat/axes.ts](packages/catalog/src/compat/axes.ts)
- [packages/catalog/src/compat/resolve.ts](packages/catalog/src/compat/resolve.ts)
- [packages/catalog/src/compat/rules.json](packages/catalog/src/compat/rules.json)
- [packages/catalog/src/compat/rules/classes/anthropic.kdl](packages/catalog/src/compat/rules/classes/anthropic.kdl)
- [packages/catalog/src/compat/rules/classes/openai.kdl](packages/catalog/src/compat/rules/classes/openai.kdl)
- [packages/catalog/src/compat/rules/runtime/behavior.kdl](packages/catalog/src/compat/rules/runtime/behavior.kdl)
- [packages/catalog/src/models.json](packages/catalog/src/models.json)
- [packages/catalog/src/provider-models/cache-provider-id.ts](packages/catalog/src/provider-models/cache-provider-id.ts)
- [packages/catalog/src/provider-models/openai-compat.ts](packages/catalog/src/provider-models/openai-compat.ts)
- [packages/catalog/src/types.ts](packages/catalog/src/types.ts)
- [packages/catalog/test/generated-policies.test.ts](packages/catalog/test/generated-policies.test.ts)
- [packages/catalog/test/litellm-provider.test.ts](packages/catalog/test/litellm-provider.test.ts)
- [packages/catalog/test/provider-cache-id.test.ts](packages/catalog/test/provider-cache-id.test.ts)
- [packages/coding-agent/CHANGELOG.md](packages/coding-agent/CHANGELOG.md)
- [packages/natives/CHANGELOG.md](packages/natives/CHANGELOG.md)
- [packages/natives/native/index.d.ts](packages/natives/native/index.d.ts)
- [packages/natives/native/index.js](packages/natives/native/index.js)
- [packages/tui/CHANGELOG.md](packages/tui/CHANGELOG.md)
- [packages/tui/src/tui.ts](packages/tui/src/tui.ts)
- [packages/tui/test/overlay-scroll.test.ts](packages/tui/test/overlay-scroll.test.ts)
- [scripts/ci-test-ts.ts](scripts/ci-test-ts.ts)

</details>



The Native Performance Layer delivers high-performance system-level capabilities implemented in Rust and exposed to the TypeScript runtime through N-API bindings within the `pi-natives` package and related crates [crates/pi-natives/src/lib.rs:1-7](). This layer addresses demanding operations such as shell command execution, advanced text processing, AST-aware code manipulation, version control integration, and desktop automation that would be inefficient or impractical in pure JavaScript.

The native layer consists of core Rust crates including `pi-natives`, along with specialized crates for shell management (`pi-shell`), editing (`pi-edit`), version control (`pi-vcs`), AST tooling (`pi-ast`), filesystem walking (`pi-walker`), environment isolation (`pi-iso`), audio handling (`pi-voice`), shell builtins (`pi-builtins`), prediction utilities (`pi-predict`), virtual filesystem abstraction (`pi-vfs`), and the vendored `brush-core` shell engine implementation [crates/pi-natives/src/lib.rs:25-83](). Together, these crates underpin Oh My Pi’s native tooling stack, enabling performant and reliable core operations.

This page presents a high-level overview of the Native Performance Layer architecture, its integration with TypeScript via N-API, and how the various crates fit together. For in-depth technical details of each subsystem, linked child pages provide comprehensive coverage.

---

## Child Pages

- [Shell Execution](#9.1) — Explores the `pi-shell` crate and the integration with the vendored `brush-core` shell engine, covering shell builtin implementations, command execution pipelines, PTY and process management, and the shell minimizer subsystem [crates/pi-natives/src/lib.rs:67-74]().  
- [Text Processing](#9.2) — Documents native utilities for text processing including `grep`, `glob`, `fd`, diff generation, syntax highlighting, and other core text functions implemented primarily in `pi-natives` [crates/pi-natives/src/lib.rs:34-45]().  
- [AST Tools](#9.3) — Details structural code search and editing leveraging `ast-grep-core`, Tree-sitter parsing, and the `pi-edit` crate grammars for language-aware AST tooling [crates/pi-natives/src/lib.rs:27]().  
- [VCS, OS and Platform Bindings](#9.4) — Covers version control bindings for Git and Jujutsu repositories, native OAuth callback servers, file locks, desktop automation/accessibility APIs, process listing, clipboard, and Windows/macOS platform-specific support [crates/pi-natives/src/lib.rs:30-64]().

---

## Architecture Overview

The Native Performance Layer builds on a set of Rust crates compiled into native shared libraries (`.node` addons) and loaded dynamically by the TypeScript runtime using a custom loader in `packages/natives/native/loader-state.js` [packages/natives/native/loader-state.js:1-20](). This loader manages platform detection, candidate resolution, Windows staging, and validation of binary version stamps to ensure ABI compatibility with the JavaScript package [packages/natives/native/loader-state.js:11-155]().

The runtime interface between TypeScript and Rust is implemented using N-API through the `napi_derive` crate macros inside `crates/pi-natives/src/lib.rs` [crates/pi-natives/src/lib.rs:93-94](). This binding layer exports Rust classes and functions to JavaScript, covering core abstractions like shell sessions, text differencing, desktop automation, version control repo bindings, and audio capture/playback [packages/natives/native/index.js:25-50](), [crates/pi-natives/src/lib.rs:1-83]().

### Diagram: High-Level Component Map: Natural Language Concepts to Code Entities

```mermaid
graph TB
    subgraph TS["TypeScript Layer (packages/natives)"]
        TS_API["TSAPI(native/index.js)"]
        TS_LOADER["TSLoader(native/loader-state.js)"]
    end

    subgraph NAPI["N-API Binding Layer (crates/pi-natives)"]
        NAPI_INIT["NapiInit(src/lib.rs)"]
    end

    subgraph RustCrates["Core Rust Crates (crates/)"]
        CRATE_PI_NATIVES["PiNatives(pi-natives)"]
        CRATE_PI_SHELL["PiShell(pi-shell)"]
        CRATE_PI_EDIT["PiEdit(pi-edit)"]
        CRATE_PI_VCS["PiVcs(pi-vcs)"]
        CRATE_PI_AST["PiAst(pi-ast)"]
        CRATE_PI_WALKER["PiWalker(pi-walker)"]
        CRATE_PI_ISO["PiIso(pi-iso)"]
        CRATE_PI_VOICE["PiVoice(pi-voice)"]
        CRATE_PI_BUILTINS["PiBuiltins(pi-builtins)"]
        CRATE_BRUSH_CORE["BrushCore(brush-core)"]
    end

    TS_API -->|"N-API Bindings"| NAPI_INIT
    TS_LOADER -->|"Load Native Addon"| TS_API
    NAPI_INIT --> CRATE_PI_NATIVES
    NAPI_INIT --> CRATE_PI_SHELL
    NAPI_INIT --> CRATE_PI_EDIT
    NAPI_INIT --> CRATE_PI_VCS
    NAPI_INIT --> CRATE_PI_AST
    NAPI_INIT --> CRATE_PI_WALKER
    NAPI_INIT --> CRATE_PI_ISO
    NAPI_INIT --> CRATE_PI_VOICE
    NAPI_INIT --> CRATE_PI_BUILTINS
    NAPI_INIT --> CRATE_BRUSH_CORE
```
Sources: [crates/pi-natives/src/lib.rs:1-83](), [packages/natives/native/index.js:25-50](), [packages/natives/native/loader-state.js:1-20]()

---

## Native Module Loading and Version Validation

The entrypoint `packages/natives/native/index.js` invokes `loadNative()` from `loader-state.js` which resolves the appropriate prebuilt `.node` binary for the platform, handles any staging needed on Windows, and loads the native addon dynamically [packages/natives/native/index.js:1-23](), [packages/natives/native/loader-state.js:11-155]().

To guard against ABI mismatches from stale builds, native binding versions are validated at runtime using a binary version stamp embedded in the addon and verified by validation routines [packages/natives/native/index.js:16-23](). On mismatch, a clear error message directs the user to reinstall the package.

### Diagram: Native Loading Flow and Exposed Entities

```mermaid
graph TD
    Start["ImportPiNatives"] --> LoadNative["loadNative(loader-state.js)"]
    LoadNative --> ResolveCandidates["resolveLoaderCandidates()"]
    ResolveCandidates --> LoadAddon["dlopen(.node)"]
    LoadAddon --> VerifySentinel["validateLoadedBindings()"]
    VerifySentinel -- mismatch --> Error["ThrowStaleAddonError"]
    VerifySentinel -- match --> ExportAPI["ExportNativeBindings(index.js)"]

    subgraph ExposedAPIs["Exposed Native APIs"]
        Shell["ClassShell(crates/pi-natives/src/shell.rs)"]
        Process["ClassProcess(crates/pi-natives/src/pty.rs)"]
        Grep["FunctionGrep(crates/pi-natives/src/grep.rs)"]
        DesktopSession["ClassDesktopSession(crates/pi-natives/src/desktop/)"]
        AudioIO["ClassesAudioCapture(crates/pi-natives/src/audio.rs)"]
    end

    ExportAPI --> Shell
    ExportAPI --> Process
    ExportAPI --> Grep
    ExportAPI --> DesktopSession
    ExportAPI --> AudioIO
```
Sources: [packages/natives/native/index.js:1-50](), [crates/pi-natives/src/lib.rs:25-83]()

---

## Subsystem Overviews

### Shell Execution

The shell subsystem is built around the vendored `brush-core` shell engine integrated within the `pi-shell` crate, which provides persistent shell sessions, builtin command implementations, process execution, PTY management, and streaming command output [crates/pi-natives/src/lib.rs:67-74](), [Cargo.toml:36-53](). This native layer supports performant shell execution capabilities required by the agent and interactive tools while minimizing overhead.

For details, see [Shell Execution](#9.1).

Sources: [crates/pi-natives/src/lib.rs:67-74](), [Cargo.toml:36-53]()

---

### Text Processing

The `pi-natives` crate implements a broad suite of text processing utilities essential for searching, diffing, and rendering code and text. This includes native Rust implementations for `grep` regex search, glob and file discovery (`fd`), diff streaming via `DiffStream`, ANSI-aware visible width calculations, syntax highlighting with `HighlightStream`, and document conversions [crates/pi-natives/src/lib.rs:34-45](), [packages/natives/package.json:1-40](). These enable fast file scanning and agent UI text rendering at native speeds.

For details, see [Text Processing](#9.2).

Sources: [crates/pi-natives/src/lib.rs:34-45](), [packages/natives/package.json:1-40]()

---

### AST Tools

For language-aware code analysis and editing, `pi-ast` and `pi-edit` crates integrate Tree-sitter and ast-grep-core parsing and matching. These provide robust AST grammars, structural pattern matching, and fine-grained code manipulation useful for tasks such as refactoring, code structural search, and patch generation [crates/pi-natives/src/lib.rs:27](), [Cargo.toml:6-18](). This makes complex code understanding and automation feasible within the native performance layer.

For details, see [AST Tools](#9.3).

Sources: [crates/pi-natives/src/lib.rs:25-30](), [Cargo.toml:6-18]()

---

### VCS, OS and Platform Bindings

The platform bindings subsystem includes `pi-vcs`, which offers rich Git and Jujutsu repository bindings for repository read/write, patch application, and workspace management [crates/pi-natives/src/lib.rs:62-64](), alongside native OAuth callback servers, file locking mechanisms via `FileLock`, desktop automation and accessibility snapshots exposed by `MacInput` [crates/pi-natives/src/desktop/macos/input.rs:36-52](), process listing utilities (`ps`), clipboard access, and platform-specific support [crates/pi-natives/src/lib.rs:30-56](), [packages/natives/package.json:80-100]().

For details, see [VCS, OS and Platform Bindings](#9.4).

Sources: [crates/pi-natives/src/lib.rs:30-65](), [crates/pi-natives/src/desktop/macos/input.rs:36-52](), [packages/natives/package.json:80-100]()

---

# Summary

The Native Performance Layer composes a collection of focused, high-performance Rust crates that are dynamically loaded into the TypeScript runtime via N-API, offering fast and reliable core operations to Oh My Pi [crates/pi-natives/src/lib.rs:1-7](). By separating intense computation and platform-dependent code into native modules, the system achieves efficient execution for shell commands, text processing, AST tooling, version control operations, and platform integration while maintaining a clean interface to higher-level TypeScript components [packages/natives/native/index.js:1-50]().

Sources: [crates/pi-natives/src/lib.rs:1-83](), [packages/natives/native/index.js:1-50]()

---

