<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 7 Project Organization · fetched 2026-11-17 -->

# Project Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/cron-ci.yaml](.github/workflows/cron-ci.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-caches.yml](.github/workflows/update-caches.yml)
- [.github/workflows/update-doc-db.yml](.github/workflows/update-doc-db.yml)
- [.github/workflows/update-libs-status.yaml](.github/workflows/update-libs-status.yaml)
- [.github/workflows/upgrade-pylib.lock.yml](.github/workflows/upgrade-pylib.lock.yml)
- [.github/workflows/upgrade-pylib.md](.github/workflows/upgrade-pylib.md)
- [.python-version](.python-version)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This document provides an overview of the RustPython repository structure, build system, and development infrastructure. It explains how the codebase is organized into Cargo workspace crates, how features are configured, and how the project's testing and release infrastructure operates.

## Cargo Workspace Structure

RustPython is organized as a Cargo workspace defined in the root [Cargo.toml:144-149](). The workspace uses resolver version 2 and contains the main binary crate plus multiple library crates in the `crates/` directory. All workspace members share common metadata defined in [Cargo.toml:152-158]() including version (0.5.0), Rust edition (2024), and minimum Rust version (1.95.0).

**Workspace Dependency Graph**

```mermaid
graph TB
    rustpython["rustpython<br/>(main binary)"]
    
    rustpython --> vm["rustpython-vm<br/>(crates/vm)"]
    rustpython --> compiler["rustpython-compiler<br/>(crates/compiler)"]
    rustpython --> stdlib["rustpython-stdlib<br/>(crates/stdlib)"]
    rustpython --> pylib["rustpython-pylib<br/>(crates/pylib)"]
    
    vm --> common["rustpython-common<br/>(crates/common)"]
    vm --> derive["rustpython-derive<br/>(crates/derive)"]
    vm --> codegen["rustpython-codegen<br/>(crates/codegen)"]
    vm --> doc["rustpython-doc<br/>(crates/doc)"]
    
    compiler --> common
    compiler --> compiler_core["rustpython-compiler-core<br/>(crates/compiler-core)"]
    compiler --> ruff_parser["ruff_python_parser<br/>(external)"]
    
    stdlib --> vm
    
    vm -.optional.-> jit["rustpython-jit<br/>(crates/jit)"]
    
    common --> literal["rustpython-literal<br/>(crates/literal)"]
    common --> wtf8["rustpython-wtf8<br/>(crates/wtf8)"]
    
    derive --> derive_impl["rustpython-derive-impl<br/>(crates/derive-impl)"]
```

Sources: [Cargo.toml:144-149](), [Cargo.toml:152-158](), [Cargo.toml:161-176]()

### Core Crates

| Crate | Path | Description |
|-------|------|-------------|
| `rustpython` | `.` | Main binary executable, CLI entry point [Cargo.toml:74-76]() |
| `rustpython-vm` | `crates/vm` | Virtual machine core, bytecode interpreter, object system |
| `rustpython-compiler` | `crates/compiler` | Compiles Python AST to bytecode |
| `rustpython-compiler-core` | `crates/compiler-core` | Bytecode format and instruction definitions |
| `rustpython-stdlib` | `crates/stdlib` | Standard library modules implemented in Rust |
| `rustpython-pylib` | `crates/pylib` | Pure Python standard library from CPython |

Sources: [Cargo.toml:161-173](), [Cargo.toml:147-149]()

### Support Crates

| Crate | Path | Description |
|-------|------|-------------|
| `rustpython-common` | `crates/common` | Shared utilities (locks, hashing, static cells) |
| `rustpython-derive` | `crates/derive` | Procedural macros for Python object implementation |
| `rustpython-derive-impl` | `crates/derive-impl` | Implementation details for derive macros |
| `rustpython-codegen` | `crates/codegen` | Code generation utilities |
| `rustpython-literal` | `crates/literal` | Python literal parsing |
| `rustpython-wtf8` | `crates/wtf8` | WTF-8 encoding support |
| `rustpython-sre_engine` | `crates/sre_engine` | Regular expression engine |
| `rustpython-doc` | `crates/doc` | CPython documentation database |

Sources: [Cargo.toml:164-176]()

### External Dependencies

RustPython uses the `ruff_python_parser` from the Ruff project for parsing Python source code. This is configured in [Cargo.toml:180-183]() and pinned to Ruff version 0.15.8. Additional external dependencies are declared in [Cargo.toml:192-225]() and include:

- Core utilities: `ahash`, `itertools`, `indexmap`, `parking_lot`
- Numeric libraries: `malachite-bigint`, `num-complex`, `num-traits`
- Platform support: `libc`, `socket2`, `windows-sys`
- Cryptography: SSL/TLS support via `rustls` or `openssl` [Cargo.toml:25-30]()

Sources: [Cargo.toml:180-183](), [Cargo.toml:192-225]()

## Directory Structure

**Repository Layout**

```
RustPython/
├── Cargo.toml              # Workspace root configuration
├── Cargo.lock              # Dependency lock file
├── src/                    # Main binary (rustpython CLI)
│   └── main.rs             # Entry point [Cargo.toml:76]
├── crates/                 # Workspace member crates
│   ├── vm/                 # Virtual machine implementation
│   ├── compiler/           # Bytecode compiler
│   ├── stdlib/             # Rust-implemented stdlib modules
│   ├── pylib/              # Pure Python stdlib modules
│   ├── common/             # Shared utilities
│   ├── derive/             # Procedural macros
│   ├── jit/                # JIT compiler (optional)
│   └── doc/                # Documentation database
├── Lib/                    # CPython standard library (Python) [README.md:133]
├── extra_tests/            # Additional test snippets [README.md:123]
├── examples/               # Embedding examples [README.md:176]
├── wasm/                   # WebAssembly demos
│   ├── demo/               # Browser REPL demo [README.md:20]
│   └── notebook/           # Python notebook demo
├── .github/
│   └── workflows/          # CI/CD pipelines [.github/workflows/ci.yaml]
└── scripts/                # Build and utility scripts
```

Sources: [Cargo.toml:144-149](), [README.md:1-200]()

## Feature Flags and Configuration

Feature flags control which components are compiled into the final binary. The default configuration is defined in [Cargo.toml:14]() as:

```toml
default = ["threading", "stdlib", "stdio", "importlib", "ssl-rustls-aws-lc", "host_env"]
```

**Available Feature Flags**

| Feature | Type | Description |
|---------|------|-------------|
| `threading` | Runtime | Enables `threading` module and thread support [Cargo.toml:23]() |
| `stdlib` | Library | Includes Rust and Python standard library modules [Cargo.toml:19]() |
| `importlib` | Runtime | Enables Python import system [Cargo.toml:16]() |
| `encodings` | Library | Includes text encoding/decoding support [Cargo.toml:17]() |
| `stdio` | Runtime | Enables stdin/stdout/stderr I/O [Cargo.toml:18]() |
| `freeze-stdlib` | Build | Embeds Python stdlib files into binary at compile time [Cargo.toml:21]() |
| `jit` | Optimization | Enables Cranelift-based JIT compiler [Cargo.toml:22]() |
| `sqlite` | Library | Enables `sqlite3` module [Cargo.toml:24]() |
| `ssl-rustls-aws-lc` | Library | SSL/TLS support using rustls with AWS-LC provider [Cargo.toml:27]() |
| `ssl-openssl` | Library | SSL/TLS support using OpenSSL [Cargo.toml:29]() |
| `host_env` | Environment | Access to host environment variables and filesystem [Cargo.toml:15]() |

For details, see [Feature Flags and Configuration](#7.2).

Sources: [Cargo.toml:12-31]()

## Platform Support

RustPython supports multiple platforms through conditional compilation. The CI workflow [.github/workflows/ci.yaml:79-166]() tests primary platforms, while target-specific checks are performed for:

| Platform | Target | CI Status |
|----------|--------|-----------|
| Linux | `x86_64-unknown-linux-gnu` | Tested [.github/workflows/ci.yaml:88]() |
| macOS | `macos-latest` | Tested [.github/workflows/ci.yaml:88]() |
| Windows | `windows-2025` | Tested [.github/workflows/ci.yaml:88]() |
| Android | `aarch64-linux-android` | Checked [.github/workflows/ci.yaml:181]() |
| WASI | `wasm32-wasip2` | Checked [.github/workflows/ci.yaml:192]() |
| FreeBSD | `x86_64-unknown-freebsd` | Checked [.github/workflows/ci.yaml:195]() |

Sources: [.github/workflows/ci.yaml:79-203]()

## Development Infrastructure

RustPython's development infrastructure includes CI/CD pipelines, automated regression testing, and maintenance agents.

### CI/CD and Testing
The project uses GitHub Actions for continuous integration, including:
- **Rust Tests**: Running workspace-wide tests [.github/workflows/ci.yaml:117]().
- **Regression Data**: Collecting CPython test results to track compatibility [.github/workflows/cron-ci.yaml:63-100]().
- **Code Coverage**: Using `cargo-llvm-cov` to collect coverage from Rust and Python tests [.github/workflows/cron-ci.yaml:23-61]().

For details, see [Testing Infrastructure](#7.3) and [CI/CD and Release Process](#7.4).

### Maintenance Automation
- **Documentation**: The `rustpython-doc` crate extracts CPython docs via `generate.py` and embeds them into `data.inc.rs` [.github/workflows/update-doc-db.yml:44-99]().
- **Library Sync**: An automated agent picks out-of-sync Python libraries from CPython and upgrades them [.github/workflows/upgrade-pylib.md:61-135]().

For details, see [Documentation Generation System](#7.5).

Sources: [.github/workflows/ci.yaml:79-117](), [.github/workflows/cron-ci.yaml:23-100](), [.github/workflows/update-doc-db.yml:44-99](), [.github/workflows/upgrade-pylib.md:61-135]()

## Conclusion

RustPython's organization reflects its modular architecture, separating the VM core, compiler, and standard library into distinct crates. The build system is highly configurable via feature flags, supporting diverse environments from standard desktops to WebAssembly and embedded systems.

For more detailed information, see the following child pages:
- [Workspace and Crate Structure](#7.1)
- [Feature Flags and Configuration](#7.2)
- [Testing Infrastructure](#7.3)
- [CI/CD and Release Process](#7.4)
- [Documentation Generation System](#7.5)

---

