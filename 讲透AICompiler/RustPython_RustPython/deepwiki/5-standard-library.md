<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 5 Standard Library · fetched 2026-11-17 -->

# Standard Library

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
- [crates/host_env/src/socket.rs](crates/host_env/src/socket.rs)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/stdlib/src/faulthandler.rs](crates/stdlib/src/faulthandler.rs)
- [crates/stdlib/src/lib.rs](crates/stdlib/src/lib.rs)
- [crates/stdlib/src/openssl.rs](crates/stdlib/src/openssl.rs)
- [crates/stdlib/src/openssl/cert.rs](crates/stdlib/src/openssl/cert.rs)
- [crates/stdlib/src/ssl.rs](crates/stdlib/src/ssl.rs)
- [crates/stdlib/src/ssl/cert.rs](crates/stdlib/src/ssl/cert.rs)
- [crates/stdlib/src/ssl/compat.rs](crates/stdlib/src/ssl/compat.rs)
- [crates/stdlib/src/ssl/error.rs](crates/stdlib/src/ssl/error.rs)
- [crates/stdlib/src/tkinter.rs](crates/stdlib/src/tkinter.rs)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [crates/vm/src/builtins/function/jit.rs](crates/vm/src/builtins/function/jit.rs)
- [extra_tests/snippets/stdlib_ssl_short_recv.py](extra_tests/snippets/stdlib_ssl_short_recv.py)
- [extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py](extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py)
- [src/interpreter.rs](src/interpreter.rs)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope

This document describes RustPython's standard library implementation, which provides Python's extensive set of built-in modules through a hybrid architecture combining Rust-implemented core modules and pure Python code from CPython. The standard library bridges the virtual machine's runtime capabilities with high-level Python functionality.

For information about the virtual machine core, see [Core Virtual Machine](#3). For details about built-in types like `dict`, `list`, and `str`, see [Object System](#4).

## Hybrid Architecture

RustPython's standard library employs a two-tier approach to balance performance with CPython compatibility:

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["Python Application Code"]
    end
    
    subgraph "Standard Library Layer"
        RustStdlib["rustpython-stdlib<br/>Rust Implementations<br/>crates/stdlib/"]
        PyLib["rustpython-pylib<br/>Pure Python Lib/<br/>crates/pylib/"]
    end
    
    subgraph "Core Modules in Rust"
        OS["os/posix/nt<br/>stdlib/src/os.rs"]
        IO["io<br/>stdlib/src/io.rs"]
        Math["math<br/>stdlib/src/math.rs"]
        Collections["collections<br/>stdlib/src/collections.rs"]
        Itertools["itertools<br/>stdlib/src/itertools.rs"]
        Re["re<br/>stdlib/src/re.rs"]
        SSL["ssl<br/>stdlib/src/ssl.rs"]
    end
    
    subgraph "Pure Python Modules"
        CPythonLib["CPython Lib/<br/>asyncio, email, urllib, etc."]
        FrozenLib["Optional: Frozen at<br/>Compile Time"]
    end
    
    subgraph "VM Integration"
        VM["VirtualMachine<br/>vm/src/vm.rs"]
        ModuleSystem["Module Import System<br/>vm/src/import.rs"]
    end
    
    UserCode --> RustStdlib
    UserCode --> PyLib
    
    RustStdlib --> OS
    RustStdlib --> IO
    RustStdlib --> Math
    RustStdlib --> Collections
    RustStdlib --> Itertools
    RustStdlib --> Re
    RustStdlib --> SSL
    
    PyLib --> CPythonLib
    PyLib -.optional.-> FrozenLib
    
    OS --> VM
    IO --> VM
    Math --> VM
    CPythonLib --> ModuleSystem
    ModuleSystem --> VM
```

**Sources:** [Cargo.toml:13-31](), [crates/stdlib/Cargo.toml:1-10]()

| Category | Implementation | Location | Purpose |
|----------|---------------|----------|---------|
| **Core Rust Modules** | Rust | `crates/stdlib/src/` | Performance, FFI, and system-level operations. |
| **Pure Python Modules** | Python | `Lib/` | High-level functionality and cross-platform protocol logic. |

## Feature Flags

The standard library is modularized through Cargo feature flags, allowing embedders to customize the binary size and capability set.

```mermaid
graph LR
    subgraph "Feature Configuration"
        Default["default"]
        Stdlib["stdlib"]
        Threading["threading"]
        SSL["ssl-rustls-aws-lc"]
        Freeze["freeze-stdlib"]
    end

    subgraph "Crate Selection"
        RStdlib["rustpython-stdlib"]
        RPylib["rustpython-pylib"]
        RSre["rustpython-sre_engine"]
    end

    Default --> Stdlib
    Default --> Threading
    Default --> SSL
    
    Stdlib --> RStdlib
    Stdlib --> RPylib
    
    RStdlib --> RSre
    Freeze --> RPylib
```

**Sources:** [Cargo.toml:12-32](), [crates/stdlib/Cargo.toml:13-27]()

### Core Feature Configuration

| Feature | Description | Dependencies |
|---------|-------------|--------------|
| `stdlib` | Main standard library toggle. | `rustpython-stdlib`, `rustpython-pylib` |
| `threading` | Enables multi-threading support. | `rustpython-vm/threading` |
| `ssl-rustls-aws-lc` | Default SSL provider using Rustls and AWS-LC. | `rustls`, `aws-lc-rs` |
| `ssl-openssl` | Alternative SSL provider using OpenSSL. | `openssl`, `openssl-sys` |
| `sqlite` | SQLite database module. | `libsqlite3-sys` |
| `freeze-stdlib` | Embeds Python `Lib/` as bytecode in the binary. | `rustpython-pylib/freeze-stdlib` |

## Core Rust Modules

RustPython implements performance-critical and system-level modules in Rust. Detailed documentation for these is split into child pages.

### OS and I/O Modules
The `os` module provides platform-specific interfaces, with `posix` for Unix-like systems and `nt` for Windows. It handles file descriptors, process management, and signals.
For details, see [OS and I/O Modules](#5.1).

**Sources:** [crates/stdlib/src/lib.rs:1-50](), [crates/host_env/src/socket.rs:1-20]()

### Collections and Iterators
High-performance data structures like `deque` and `OrderedDict` are implemented in Rust to match CPython's efficiency. The `itertools` module provides optimized iterator protocols.
For details, see [Collections and Iterators](#5.2).

**Sources:** [crates/stdlib/Cargo.toml:45-46](), [crates/vm/Cargo.toml:55-80]()

### Math and Numeric Modules
RustPython utilizes high-precision Rust crates like `malachite-bigint` for integers and `num-complex` for complex numbers. The `math` module wraps these for Python use.
For details, see [Math and Numeric Modules](#5.3).

**Sources:** [crates/stdlib/Cargo.toml:48-50](), [crates/vm/Cargo.toml:59-62]()

### Other Core Modules
This category includes `re` (using the `sre_engine` crate), `hashlib` (using Rust crypto crates), `json`, and `struct`.
For details, see [Other Core Modules](#5.4).

**Sources:** [crates/stdlib/Cargo.toml:67-77](), [crates/vm/Cargo.toml:44-44]()

## SSL/TLS Support

RustPython supports multiple SSL backends. By default, it uses a pure-Rust stack based on `rustls` to ensure cross-platform portability without external C dependencies.

```mermaid
graph TB
    subgraph "Python API"
        PySSL["_ssl module<br/>crates/stdlib/src/ssl.rs"]
    end

    subgraph "Rustls Backend"
        RLS["rustls-provider<br/>crates/stdlib/src/ssl/"]
        Compat["compat.rs<br/>OpenSSL-like abstraction"]
        Cert["cert.rs<br/>X.509 parsing"]
    end

    subgraph "OpenSSL Backend"
        OSSL["openssl-sys<br/>crates/stdlib/src/openssl.rs"]
    end

    PySSL --> RLS
    PySSL --> OSSL
    RLS --> Compat
    RLS --> Cert
```

**Sources:** [crates/stdlib/src/ssl.rs:1-100](), [crates/stdlib/src/ssl/compat.rs:1-50](), [crates/stdlib/Cargo.toml:110-128]()

## Standard Library Distribution

The library can be distributed in two ways:
1. **External `Lib/`**: The interpreter looks for Python files in the filesystem path specified by `RUSTPYTHONPATH`.
2. **Frozen**: The `freeze-stdlib` feature uses the `rustpython-pylib` crate to compile the Python standard library into bytecode and embed it directly into the `rustpython` binary.

**Sources:** [README.md:135-144](), [Cargo.toml:21-21]()

## Related Child Pages
- [OS and I/O Modules](#5.1)
- [Collections and Iterators](#5.2)
- [Math and Numeric Modules](#5.3)
- [Other Core Modules](#5.4)

---

