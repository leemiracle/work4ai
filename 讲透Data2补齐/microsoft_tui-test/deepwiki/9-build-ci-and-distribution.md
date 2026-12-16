<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 9 Build, CI and Distribution · fetched 2026-11-22 -->

# Build, CI and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/scripts/package-lock.json](.github/scripts/package-lock.json)
- [.github/scripts/package.json](.github/scripts/package.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page provides an overview of the build architecture, continuous integration (CI) workflows, and multi-registry release pipeline for `tui-test`. The project uses a Cargo workspace comprising multiple core and interface crates [Cargo.toml:1-12](), with automated validation and distribution handled via GitHub Actions.

## 9.1. Release Pipeline

The release pipeline coordinates cross-compilation and packaging across multiple operating systems and architectures. It handles version verification, native binary compilation using tools like `cargo-zigbuild`, Python wheel building via `cibuildwheel`, and publishing packages to registries such as npm, PyPI, crates.io, Go modules, and Homebrew taps.

For details, see [Release Pipeline](#9.1).

Sources: [Cargo.toml:1-12]()

## 9.2. Continuous Integration

The continuous integration suite validates every change across the codebase. It enforces code formatting, linter rules via `cargo clippy`, binding header checks (`bindgen --check`), native header compilation, and comprehensive test matrices across Rust, Go, Python, Node, and the web trace viewer.

For details, see [Continuous Integration](#9.2).

Sources: [Cargo.toml:1-12]()

## 9.3. Repository Assets and Project Docs

The repository includes static media assets, documentation sets under `references/`, installation scripts, Homebrew formulas, and project governance files (such as licensing and support policies) that support user onboarding and maintenance.

For details, see [Repository Assets and Project Docs](#9.3).

Sources: [Cargo.toml:1-12]()

---

### Workspace and Build Architecture

**Cargo Workspace and Build Pipeline Mapping**
```mermaid
graph TD
    subgraph "Cargo Workspace [Cargo.toml]"
        A["crates/tui-test"]
        B["crates/tui-test-cli"]
        C["crates/tui-test-ffi"]
        D["tools/bindgen"]
    end

    subgraph "Configuration [.cargo/config.toml]"
        E[".cargo/config.toml"] --> F["Target-specific flags"]
        E --> G["CXXFLAGS simdutf remapping"]
    end

    A --> B
    A --> C
    C --> D
    F --> B
    G --> A
```
Sources: [Cargo.toml:1-12](), [.cargo/config.toml:1-18]()

**CI and Distribution Artifact Mapping**
```mermaid
graph LR
    subgraph "Workspace Crates"
        H["crates/tui-test-cli"] --> I["CLI Binaries"]
        J["crates/tui-test-ffi"] --> K["FFI Headers"]
    end

    subgraph "Distribution Channels"
        I --> L["npm packages"]
        I --> M["PyPI wheels"]
        I --> N["crates.io"]
        I --> O["Homebrew / Go"]
    end
```
Sources: [Cargo.toml:1-12]()

---

