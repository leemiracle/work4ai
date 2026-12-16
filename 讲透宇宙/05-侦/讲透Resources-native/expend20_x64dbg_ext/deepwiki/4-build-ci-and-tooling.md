<!-- source: DeepWiki mcp.deepwiki.com · repo expend20/x64dbg_ext · page 4 Build, CI and Tooling · fetched 2026-11-16 -->

# Build, CI and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Cargo.toml](Cargo.toml)

</details>



This page provides a high-level overview of the build system, dependency configuration, continuous integration (CI) pipeline, and code style tooling for `x64dbg_ext`. The project relies on standard Rust tooling, native bindings via `bindgen`, and GitHub Actions to automate compilation, packaging, and release workflows.

For detailed technical breakdowns, refer to the child pages:
- [Dependencies and Cargo Configuration](#4.1)
- [GitHub Actions Release Pipeline](#4.2)
- [Code Style and Repository Hygiene](#4.3)

---

## 4.1 Dependencies and Cargo Configuration

The plugin is compiled as a dynamic library (`dylib`) so it can be loaded directly by x64dbg as a plugin binary (`.dp64`) [Cargo.toml:6-7](). Native bindings to the x64dbg SDK are achieved using `x64dbg_sdk_sys`, which is pulled directly from a Git repository [Cargo.toml:9-11](). Additionally, the project integrates `iced-x86` for instruction decoding [Cargo.toml:12](), `unicorn-engine` for CPU emulation [Cargo.toml:13](), and `lazy_static` for global state management [Cargo.toml:14]().

```mermaid
graph TD
    sub "Cargo.toml Dependency Management"
    A["Cargo.toml"] --> B["x64dbg_sdk_sys"]
    A --> C["iced-x86"]
    A --> D["unicorn-engine"]
    A --> E["lazy_static"]
    B --> F["Native x64dbg SDK Bindgen"]
    C --> G["Instruction Disassembly"]
    D --> H["CPU Emulation"]
```
*Sources: [Cargo.toml:1-14]()*

For deep-dive information on crate types, native build chains involving CMake/cc, and dependency pinning, see [Dependencies and Cargo Configuration](#4.1).

---

## 4.2 GitHub Actions Release Pipeline

Continuous integration is handled via GitHub Actions on a `windows-2019` runner environment [.github/workflows/build.yml:1-13](). The pipeline installs a beta Rust toolchain [.github/workflows/build.yml:20-24](), configures the `LIBCLANG_PATH` environment variable for `bindgen` [.github/workflows/build.yml:30](), and executes a release build [.github/workflows/build.yml:31](). Built artifacts are renamed and staged into the expected x64dbg plugin directory layout (`bin/x64/plugins/ext.dp64`) before being zipped and published as a GitHub release [.github/workflows/build.yml:32-55]().

```mermaid
graph TD
    sub "GitHub Actions Workflow"
    J1["windows-2019 Job"] --> T1["Install Beta Rust Toolchain"]
    T1 --> C1["Set LIBCLANG_PATH"]
    C1 --> B1["cargo build --release"]
    B1 --> S1["Stage to bin/x64/plugins/ext.dp64"]
    S1 --> Z1["Compress to zip"]
    Z1 --> R1["action-gh-release"]
```
*Sources: [.github/workflows/build.yml:1-55]()*

For further details regarding caching strategies (`rustcache`), manual environment variables, and artifact publication steps, see [GitHub Actions Release Pipeline](#4.2).

---

## 4.3 Code Style and Repository Hygiene

To maintain a consistent codebase, the project follows strict formatting constraints defined via `rustfmt.toml` (such as a maximum line width of 80 characters). Repository hygiene is maintained by ignoring local build artifacts via `.gitignore` (excluding the `target/` directory) and preserving documentation assets like screenshots under `pngs/`.

For instructions on running `cargo fmt` and maintaining repository cleanliness, see [Code Style and Repository Hygiene](#4.3).

---

