# Page: Overview

# Overview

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
- [src/main.rs](src/main.rs)

</details>



This page provides a high-level introduction to RustPython, a Python-3 interpreter written entirely in Rust. It explains the project's goals, architecture, and key components, serving as an entry point to understand the system.

## What is RustPython?

RustPython is an implementation of Python 3 written in Rust. Unlike CPython bindings (such as PyO3), RustPython implements the entire Python language from scratch in pure Rust, providing a self-contained interpreter that can run as a standalone binary, be embedded in Rust applications, or compile to WebAssembly. The project currently targets compatibility with CPython >= 3.14.0 [README.md:5-6]().

**Entry Points and Core Flow**

```mermaid
graph TB
    CLI["src/main.rs<br/>InterpreterBuilder"]
    Embedding["examples/hello_embed.rs<br/>InterpreterBuilder"]
    WASM["crates/wasm/src/lib.rs<br/>wasm-bindgen"]
    
    CLI --> VM["crates/vm/src/vm.rs<br/>VirtualMachine"]
    Embedding --> VM
    WASM --> VM
    
    VM --> Compiler["crates/compiler/<br/>rustpython-compiler"]
    VM --> Builtins["crates/vm/src/builtins/<br/>Built-in Types"]
    VM --> Stdlib["crates/stdlib/<br/>rustpython-stdlib"]
    
    Source["Python Source"] --> Parser["ruff_python_parser<br/>External Crate"]
    Parser --> AST["ruff_python_ast"]
    AST --> Compiler
    Compiler --> Bytecode["CodeObject"]
    Bytecode --> VM
```

Sources:
- [Cargo.toml:2-5]()
- [src/main.rs:1-11]()
- [README.md:3-6]()

## Goals and Features

RustPython aims to provide a full Python 3 environment implemented entirely in Rust, leveraging Rust's memory safety guarantees. It supports a wide range of features through Cargo feature flags, allowing users to customize the build for specific environments like embedded systems or WebAssembly.

**Key Features and Configuration**

| Feature | Default | Purpose |
|---------|---------|---------|
| `stdlib` | Yes | Includes standard library (Rust + Python modules) [Cargo.toml:19]() |
| `threading` | Yes | Thread support with GIL implementation [Cargo.toml:23]() |
| `stdio` | Yes | Standard I/O operations [Cargo.toml:18]() |
| `importlib` | Yes | Python import system [Cargo.toml:16]() |
| `ssl-rustls-aws-lc`| Yes | Default SSL/TLS support via rustls and AWS-LC [Cargo.toml:27]() |
| `jit` | No | Experimental JIT compilation via Cranelift [Cargo.toml:22]() |
| `freeze-stdlib` | No | Embed Python stdlib in binary for standalone distribution [Cargo.toml:21]() |
| `sqlite` | No | SQLite database support via `libsqlite3-sys` [Cargo.toml:24]() |
| `ssl-openssl` | No | SSL/TLS support via OpenSSL [Cargo.toml:29]() |
| `host_env` | Yes | Access to host environment variables and files [Cargo.toml:15]() |

Sources:
- [Cargo.toml:12-31]()
- [README.md:103-109]()

## Architecture Overview

RustPython follows a modular architecture inspired by CPython's design while leveraging Rust's memory safety guarantees and performance.

```mermaid
graph TD
    User([User]) --> CLI["src/main.rs<br/>rustpython::run"]
    CLI --> Interpreter["rustpython_vm::Interpreter"]
    
    subgraph "Core Systems (crates/vm)"
        Interpreter --> VM["VirtualMachine"]
        VM --> Frame["InterpreterFrame"]
        Frame --> PyObject["PyObject"]
        VM --> Import["Import System"]
        VM --> Exceptions["Exception Handling"]
    end
    
    subgraph "Compilation Pipeline (crates/compiler)"
        Source["Source Code"] --> Parser["ruff_python_parser"]
        Parser --> AST["ruff_python_ast"]
        AST --> SymTable["SymbolTable"]
        SymTable --> Compiler["rustpython_compiler"]
        Compiler --> Bytecode["CodeObject"]
        Bytecode --> VM
    end
    
    subgraph "Standard Library (crates/stdlib)"
        VM --> Stdlib["rustpython_stdlib"]
        Stdlib --> OSModule["_os, _posix, _nt"]
        Stdlib --> IOModule["_io, _socket"]
        Stdlib --> SSLModule["_ssl"]
    end
```

Sources:
- [Cargo.toml:37-41]()
- [src/main.rs:3-10]()
- [crates/vm/Cargo.toml:12-30]()

## Core Components

### Virtual Machine

The Virtual Machine is the heart of RustPython, responsible for executing Python bytecode through a stack-based frame system. It is implemented in the `rustpython-vm` crate [Cargo.toml:41]().

The execution loop processes instructions defined in `rustpython-compiler-core`. The VM handles object lifecycle, scope management (globals/locals), and the global interpreter lock (GIL) when the `threading` feature is enabled [Cargo.toml:23]().

Sources:
- [crates/vm/Cargo.toml:1-10]()
- [Cargo.toml:171]()

### Compilation Pipeline

RustPython uses a sophisticated pipeline to transform Python source code into executable bytecode. It integrates the `ruff_python_parser` for high-performance parsing [Cargo.toml:180]().

1.  **Parsing**: Source code is converted into an Abstract Syntax Tree (AST) using `ruff_python_ast` [Cargo.toml:181]().
2.  **Symbol Analysis**: The `rustpython-compiler` performs scope analysis and builds symbol tables.
3.  **Code Generation**: The `rustpython-codegen` crate emits `CodeObject` structures containing bytecode instructions [Cargo.toml:164]().
4.  **Serialization**: Bytecode can be serialized/deserialized using the `marshal` format, implemented in `rustpython-compiler` [Cargo.toml:163]().

Sources:
- [Cargo.toml:162-164]()
- [Cargo.toml:180-183]()

### Standard Library

RustPython's standard library is split between Rust implementations for performance-critical or system-dependent modules and pure Python modules.

*   **Rust Implementation**: Found in `crates/stdlib`, these modules provide the underlying implementation for `os`, `io`, `ssl`, `hashlib`, etc [crates/stdlib/Cargo.toml:1-3]().
*   **Python Implementation**: Pure Python modules are located in the `Lib/` directory and can be "frozen" into the binary using the `freeze-stdlib` feature [Cargo.toml:21]().

Sources:
- [crates/stdlib/Cargo.toml:13-27]()
- [Cargo.toml:19]()

## Project Organization

The repository is a Cargo workspace containing modular crates that separate concerns [Cargo.toml:144-149]().

| Crate | Location | Purpose |
|-------|----------|---------|
| `rustpython` | Root | Main CLI binary [src/main.rs:3-10]() |
| `rustpython-vm` | `crates/vm` | Core virtual machine and object system [Cargo.toml:171]() |
| `rustpython-compiler` | `crates/compiler` | Python to bytecode compiler [Cargo.toml:163]() |
| `rustpython-stdlib` | `crates/stdlib` | Standard library modules in Rust [Cargo.toml:173]() |
| `rustpython-common` | `crates/common` | Shared utilities and data structures [Cargo.toml:165]() |
| `rustpython-derive` | `crates/derive` | Procedural macros for VM and object system [Cargo.toml:167]() |
| `rustpython-jit` | `crates/jit` | Optional Cranelift-based JIT compiler [Cargo.toml:169]() |
| `rustpython-capi` | `crates/capi` | C-API compatibility layer [Cargo.toml:161]() |

Sources:
- [Cargo.toml:144-177]()

## Usage and Deployment

RustPython supports multiple execution environments:

*   **CLI**: A standard command-line interface with REPL support via `rustyline` [Cargo.toml:58]().
*   **Embedding**: Use `InterpreterBuilder` to integrate Python scripting into Rust applications [src/main.rs:1-10]().
*   **WebAssembly**: Targeted via `wasm32-wasip1` for server-side WASM or `wasm32-unknown-unknown` for browsers [README.md:110-123]().
*   **JIT**: An experimental JIT compiler can be enabled via the `jit` feature to compile hot Python functions into native code [README.md:145-160]().

Sources:
- [README.md:18-55]()
- [README.md:172-177]()
- [.github/workflows/release.yml:87-104]()

---

# Page: Getting Started

# Getting Started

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
- [src/main.rs](src/main.rs)

</details>



This page provides a practical introduction to using RustPython in various modes: as a command-line interpreter, embedded in Rust applications, or as a REPL. It covers the basic entry points, configuration options, and quick-start examples for each usage pattern.

For detailed information about building from source and feature flags, see [Building and Installation](#2.1). For comprehensive CLI documentation, see [Running Python Code](#2.2). For advanced embedding patterns, see [Embedding RustPython](#2.3). For REPL internals, see [REPL and Interactive Mode](#2.4).

---

## RustPython Entry Points

RustPython can be used in three primary ways, all of which flow through the core `VirtualMachine`:

Title: RustPython Entry Points and Execution Flow
```mermaid
graph TB
    subgraph "Usage_Modes"
        CLI["CLI_Binary<br/>rustpython"]
        Embed["Embedded_API<br/>InterpreterBuilder"]
        Examples["Example_Projects<br/>barebone, frozen_stdlib"]
    end
    
    subgraph "Core_APIs"
        Run["rustpython::run()<br/>src/lib.rs:86"]
        IBuilder["InterpreterBuilder<br/>crates/vm/src/lib.rs"]
        Interp["Interpreter::run<br/>src/lib.rs:128"]
    end
    
    subgraph "Execution_Modes"
        Script["RunMode::Script<br/>Execute file"]
        Command["RunMode::Command<br/>-c string"]
        Module["RunMode::Module<br/>-m module"]
        Repl["RunMode::Repl<br/>Interactive"]
    end
    
    subgraph "Virtual_Machine"
        VM["VirtualMachine<br/>crates/vm/src/vm.rs"]
        Scope["Scope<br/>globals + locals"]
        Builtins["Built-in Types & Functions"]
    end
    
    CLI --> Run
    Embed --> IBuilder
    Examples --> Run
    
    Run --> IBuilder
    IBuilder --> Interp
    Interp --> VM
    
    Run --> Script
    Run --> Command
    Run --> Module
    Run --> Repl
    
    Script --> VM
    Command --> VM
    Module --> VM
    Repl --> VM
    
    VM --> Scope
    VM --> Builtins
```

**Sources:** [src/main.rs:1-10](), [src/lib.rs:86-132](), [src/settings.rs:7-13](), [crates/vm/Cargo.toml:1-10]()

---

## CLI Usage

The `rustpython` binary accepts Python code through multiple execution modes defined in the `RunMode` enum:

| Mode | Flag | Description | Example |
|------|------|-------------|---------|
| Script | `<file>` | Execute Python script file | `rustpython script.py` |
| Command | `-c <cmd>` | Execute Python string | `rustpython -c "print(42)"` |
| Module | `-m <mod>` | Run module as script | `rustpython -m http.server` |
| REPL | (none) | Interactive prompt | `rustpython` |

### Command-Line Flow

Title: CLI Argument Parsing to Execution
```mermaid
graph LR
    subgraph "Argument_Parsing"
        Args["CLI_Arguments"]
        Parse["parse_opts()<br/>src/settings.rs:69"]
        Settings["Settings<br/>+ RunMode"]
    end
    
    subgraph "Interpreter_Setup"
        Builder["InterpreterBuilder::new()<br/>src/main.rs:4"]
        StdLib["init_stdlib()<br/>src/main.rs:7"]
        Config["builder.settings(settings)<br/>src/lib.rs:118"]
    end
    
    subgraph "Execution"
        RunRP["run_rustpython()<br/>src/lib.rs:172"]
        RunFile["run_file()<br/>src/lib.rs:168"]
        Execute["VM_Execution"]
    end
    
    Args --> Parse
    Parse --> Settings
    Settings --> Builder
    Builder --> StdLib
    StdLib --> Config
    Config --> RunRP
    RunRP --> RunFile
    RunFile --> Execute
```

**Sources:** [src/settings.rs:69](), [src/lib.rs:118-132](), [src/lib.rs:168-175](), [src/main.rs:3-10]()

### Basic CLI Examples

```bash
# Execute a script file
rustpython hello.py

# Execute inline command
rustpython -c "print('Hello from RustPython')"

# Run module as script
rustpython -m venv myenv

# Interactive REPL
rustpython

# Install pip (requires ssl feature)
rustpython --install-pip
```

**Sources:** [README.md:43-93](), [src/lib.rs:153-165]()

---

## Embedding RustPython

The `InterpreterBuilder` API provides a builder pattern for embedding RustPython in Rust applications. This is the recommended way to initialize the VM with custom configurations.

Title: Embedding via InterpreterBuilder
```mermaid
graph TB
    subgraph "Configuration_Builder"
        New["InterpreterBuilder::new()"]
        SetSettings["settings(Settings)"]
        InitStd["init_stdlib()"]
        NativeModule["add_native_module()"]
    end
    
    subgraph "Interpreter_Creation"
        Build["interpreter()"]
        Interp["Interpreter"]
        Enter["enter(|vm| ...)"]
    end
    
    subgraph "Execution_Context"
        VM["VirtualMachine"]
        RunString["run_string()"]
        RunCode["run_code_obj()"]
    end
    
    New --> SetSettings
    New --> InitStd
    New --> NativeModule
    SetSettings --> Build
    InitStd --> Build
    NativeModule --> Build
    
    Build --> Interp
    Interp --> Enter
    Enter --> VM
    VM --> RunString
    VM --> RunCode
```

**Sources:** [src/lib.rs:1-40](), [src/interpreter.rs:1-30]()

### Minimal Embedding Example

This example demonstrates a standard entry point for a custom binary using `rustpython` as a library:

```rust
// From src/lib.rs documentation example
use rustpython::{InterpreterBuilder, InterpreterBuilderExt};
use rustpython_vm::{pymodule, py_freeze};

fn main() -> std::process::ExitCode {
    let builder = InterpreterBuilder::new()
        .init_stdlib()
        .add_frozen_modules(py_freeze!(source = "def foo(): pass", module_name = "other_thing"));

    rustpython::run(builder)
}
```

**Sources:** [src/lib.rs:9-22]()

### Example Projects
The repository includes specific examples for embedders:
- `example_projects/barebone`: A minimal VM setup.
- `example_projects/frozen_stdlib`: Demonstrates bundling the standard library into the binary.

**Sources:** [.github/workflows/ci.yaml:155-159]()

---

## Configuration and Settings

### Settings Structure

The `Settings` struct controls VM behavior and can be configured via `parse_opts` which handles both CLI flags and environment variables.

| Setting | CLI Flag | Purpose |
|---------|----------|---------|
| `optimize` | `-O` | Optimization level |
| `verbose` | `-v` | Verbose output |
| `quiet` | `-q` | Quiet mode (no version header) |
| `safe_path` | `-P` | Don't prepend potentially unsafe paths to `sys.path` |
| `install_pip` | `--install-pip` | Trigger pip installation |

**Sources:** [src/settings.rs:36-70](), [src/lib.rs:97-103]()

---

## REPL Interactive Mode

The REPL is activated when no script is provided. It uses `rustyline` for input handling on non-WASM platforms.

Title: REPL Interaction Loop
```mermaid
graph TB
    subgraph "REPL_Loop"
        Prompt["Display Prompt"]
        Read["run_shell()<br/>src/shell.rs:70"]
        Exec["shell_exec()<br/>src/shell.rs:22"]
    end
    
    subgraph "VM_Integration"
        Compile["vm.compile()<br/>Mode::Single"]
        Execute["vm.run_code_obj()"]
    end
    
    Prompt --> Read
    Read --> Exec
    Exec --> Compile
    Compile --> Execute
    Execute --> Prompt
```

**Sources:** [src/shell.rs:22-70](), [Cargo.toml:57-59]()

### REPL Features
- **Interactive Shell**: Triggered by `rustpython::run_shell`.
- **Pip Integration**: Can be triggered from the CLI via `install_pip` logic.
- **SSL Support**: Required for downloading `get-pip.py`.

**Sources:** [src/lib.rs:70](), [src/lib.rs:134-165]()

---

## Next Steps

- **Building from Source**: See [Building and Installation](#2.1) for compilation instructions, feature flags (like `jit`, `ssl`, `threading`), and platform-specific requirements.
- **CLI Reference**: See [Running Python Code](#2.2) for complete command-line documentation and environment variable handling.
- **Advanced Embedding**: See [Embedding RustPython](#2.3) for using `InterpreterConfig`, custom native modules, and the C-API.
- **REPL Internals**: See [REPL and Interactive Mode](#2.4) for details on `src/shell.rs` and the interactive session management.

---

# Page: Building and Installation

# Building and Installation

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
- [crates/derive-impl/Cargo.toml](crates/derive-impl/Cargo.toml)
- [crates/derive-impl/src/compile_bytecode.rs](crates/derive-impl/src/compile_bytecode.rs)
- [crates/derive-impl/src/error.rs](crates/derive-impl/src/error.rs)
- [crates/derive-impl/src/lib.rs](crates/derive-impl/src/lib.rs)
- [crates/derive-impl/src/pypayload.rs](crates/derive-impl/src/pypayload.rs)
- [crates/host_env/Cargo.toml](crates/host_env/Cargo.toml)
- [crates/host_env/src/fcntl.rs](crates/host_env/src/fcntl.rs)
- [crates/host_env/src/lib.rs](crates/host_env/src/lib.rs)
- [crates/host_env/src/msvcrt.rs](crates/host_env/src/msvcrt.rs)
- [crates/host_env/src/nt.rs](crates/host_env/src/nt.rs)
- [crates/host_env/src/os.rs](crates/host_env/src/os.rs)
- [crates/host_env/src/posix.rs](crates/host_env/src/posix.rs)
- [crates/host_env/src/signal.rs](crates/host_env/src/signal.rs)
- [crates/host_env/src/time.rs](crates/host_env/src/time.rs)
- [crates/host_env/src/winapi.rs](crates/host_env/src/winapi.rs)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This document provides comprehensive instructions for building RustPython from source and installing it on various platforms. It covers system prerequisites, build configuration via feature flags, platform-specific dependencies, and special build targets including WASI and JIT compilation.

---

## Prerequisites and System Requirements

### Required Software

RustPython requires the following base dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Rust | Latest stable (≥1.95.0) | Compiler and build system |
| CPython | ≥3.14.0 | Running Python test scripts and bootstrapping |
| Git | Any recent version | Source code management |

**Checking your Rust version:**
```bash
rustc --version
```

**Updating Rust:**
```bash
rustup update stable
```

**Installing Rust** (if not present):
Visit [https://rustup.rs/](https://rustup.rs/) and follow installation instructions for your platform.

Sources: [README.md:22-26](), [Cargo.toml:156]()

### Platform-Specific Dependencies

#### macOS

Required for `libffi-sys` compilation and SSL support:

```bash
brew install autoconf automake libtool openssl@3
```

For building with JIT support, clang is also required (typically pre-installed with Xcode Command Line Tools).

Sources: [.github/workflows/ci.yaml:113-115](), [.github/workflows/release.yml:63-69]()

#### Windows

Windows builds require additional setup for native dependencies:

1. **Enable symlinks** (required for the `Lib/` directory structure):
```bash
git config core.symlinks true
```

2. **OpenSSL Configuration**:
The CI environment expects OpenSSL to be located in specific directories. For manual builds, you can use the `ssl-openssl-vendor` feature to compile it automatically.

Sources: [README.md:34-37](), [.github/workflows/ci.yaml:29-30]()

#### Linux

Most Linux distributions include the necessary build tools. For cross-compilation targets, additional toolchains are required:

```bash
# For 32-bit x86 builds:
sudo apt-get install gcc-multilib musl-tools

# For ARM64 builds:
sudo apt install gcc-aarch64-linux-gnu
```

Sources: [.github/workflows/ci.yaml:183-200]()

---

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Acquisition"
        GitClone["git clone<br/>RustPython/RustPython"]
    end
    
    subgraph "Workspace Structure"
        RootCargo["Cargo.toml<br/>Workspace Root"]
        MainBin["src/main.rs<br/>rustpython binary"]
        VMCrate["crates/vm<br/>rustpython-vm"]
        CompilerCrate["crates/compiler<br/>rustpython-compiler"]
        StdlibCrate["crates/stdlib<br/>rustpython-stdlib"]
        PylibCrate["crates/pylib<br/>rustpython-pylib"]
    end
    
    subgraph "Build Configuration"
        FeatureFlags["Feature Flags<br/>Cargo.toml:12-31"]
        BuildDeps["Build Dependencies<br/>winresource"]
    end
    
    subgraph "Build Execution"
        CargoCheck["cargo check"]
        CargoBuild["cargo build<br/>--release"]
        CargoInstall["cargo install"]
    end
    
    subgraph "Output Artifacts"
        Binary["target/release/<br/>rustpython"]
        WASIBinary["target/wasm32-wasip1/<br/>release/rustpython.wasm"]
    end
    
    GitClone --> RootCargo
    RootCargo --> MainBin
    RootCargo --> VMCrate
    RootCargo --> CompilerCrate
    RootCargo --> StdlibCrate
    RootCargo --> PylibCrate
    
    FeatureFlags --> CargoBuild
    BuildDeps --> CargoBuild
    
    MainBin --> CargoBuild
    VMCrate --> CargoBuild
    CompilerCrate --> CargoBuild
    StdlibCrate --> CargoBuild
    PylibCrate --> CargoBuild
    
    CargoCheck -.validation.-> CargoBuild
    CargoBuild --> Binary
    CargoBuild --> WASIBinary
    CargoInstall --> Binary
```

**Diagram: RustPython Build System Flow**

Sources: [Cargo.toml:144-150](), [.github/workflows/ci.yaml:1-40]()

---

## Building from Source

### Basic Build

1. **Clone the repository:**
```bash
git clone https://github.com/RustPython/RustPython
cd RustPython
```

2. **Build in release mode:**
```bash
cargo build --release
```

The compiled binary will be located at `target/release/rustpython` (or `rustpython.exe` on Windows).

3. **Run the binary:**
```bash
./target/release/rustpython
```

**Note:** Release mode (`--release`) is recommended to prevent stack overflow on Windows and for optimal performance.

Sources: [README.md:28-55]()

### Quick Test Build

For development and testing without full optimization:

```bash
cargo run demo_closures.py
```

This runs in debug mode, though dependencies are still optimized via `[profile.dev.package."*"]` setting `opt-level = 3` in [Cargo.toml:89-90]().

---

## Feature Flag Configuration

RustPython uses Cargo features to manage modular functionality.

### Default Features

The following features are enabled by default in [Cargo.toml:14]():

| Feature | Purpose |
|---------|---------|
| `threading` | Multi-threading support |
| `stdlib` | Standard library modules |
| `stdio` | Standard input/output |
| `importlib` | Import system |
| `ssl-rustls-aws-lc` | HTTPS support via rustls and aws-lc |
| `host_env` | Host OS API abstractions |

### Build Command Feature Matrix

```mermaid
graph LR
    subgraph "Core Components"
        NoDefault["--no-default-features"]
        Threading["--features threading"]
        Stdlib["--features stdlib"]
        HostEnv["--features host_env"]
    end
    
    subgraph "SSL Providers"
        SSLAwsLC["--features ssl-rustls-aws-lc"]
        SSLOpenSSL["--features ssl-openssl"]
        SSLVendor["--features ssl-openssl-vendor"]
    end
    
    subgraph "Advanced Features"
        JIT["--features jit"]
        FreezeStdlib["--features freeze-stdlib"]
        SQLite["--features sqlite"]
        CAPI["--features capi"]
    end
    
    NoDefault -.alternative.-> Stdlib
    Stdlib --> HostEnv
    
    SSLAwsLC -.default.-> SSLOpenSSL
    SSLOpenSSL -.requires build tools.-> SSLVendor
    
    Threading -.optional.-> JIT
    Stdlib -.required by.-> FreezeStdlib
```

**Diagram: Feature Flag Dependencies**

Sources: [Cargo.toml:12-31]()

### SSL Provider Selection

RustPython supports multiple SSL configurations:

1. **ssl-rustls-aws-lc** (default): Modern pure-Rust-based implementation.
2. **ssl-openssl**: Uses system OpenSSL.
3. **ssl-openssl-vendor**: Compiles OpenSSL from source (requires C compiler, perl, and make).

Sources: [README.md:103-108](), [Cargo.toml:25-30]()

### Common Feature Combinations

**Minimal build** (no standard library):
```bash
cargo build --release --no-default-features
```

**Full-featured build** (including JIT and SQLite):
```bash
cargo build --release --features threading,jit,sqlite
```

**CI build configuration** ([.github/workflows/ci.yaml:22]()):
```bash
cargo build --no-default-features --features stdlib,importlib,stdio,encodings,sqlite,ssl-rustls-aws-lc,host_env
```

---

## Installation Methods

### Method 1: Install from GitHub

```bash
cargo install --git https://github.com/RustPython/RustPython rustpython
```

### Method 2: pip Support

After installing RustPython with SSL support, you can install pip:

```bash
rustpython --install-pip
```

Sources: [README.md:92]()

---

## WebAssembly (WASI) Build

### Building for WASI

1. **Add the WASI target:**
```bash
rustup target add wasm32-wasip1
```

2. **Build with frozen stdlib:**
```bash
cargo build --target wasm32-wasip1 --no-default-features --features freeze-stdlib,stdlib --release
```

The `freeze-stdlib` feature embeds the standard library into the binary ([Cargo.toml:21]()).

Sources: [README.md:112-118](), [.github/workflows/release.yml:103]()

---

## JIT Compiler Build

RustPython includes an experimental JIT compiler using Cranelift.

### Prerequisites

Additional system dependencies:
- autoconf, automake, libtool, clang

### Building with JIT

```bash
cargo build --release --features jit
```

The `jit` feature enables `rustpython-vm/jit` which links to the `rustpython-jit` crate.

Sources: [README.md:145-155](), [Cargo.toml:22]()

---

## Build Profiles and Optimization

RustPython defines specific optimization profiles in [Cargo.toml:89-119]():

| Profile | Link-Time Optimization | Opt Level |
|---------|------------------------|-----------|
| `dev` | None | 0 (deps: 3) |
| `test` | None | 3 |
| `release` | Thin | 3 |
| `bench` | Thin | 3 |

To maximize optimization for specific crates like `rustpython-doc`, `codegen-units` is set to 1.

Sources: [Cargo.toml:100-119]()

---

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `RUSTPYTHONPATH` | Search path for Python modules (Set to `Lib` on Windows). |
| `CARGO_ARGS` | Used in CI to define standard feature sets. |

Sources: [README.md:57-58](), [.github/workflows/ci.yaml:22]()

---

# Page: Running Python Code

# Running Python Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.dict/cpython.txt](.cspell.dict/cpython.txt)
- [.cspell.dict/python-more.txt](.cspell.dict/python-more.txt)
- [.cspell.dict/rust-more.txt](.cspell.dict/rust-more.txt)
- [.cspell.json](.cspell.json)
- [Lib/test/_test_embed_structseq.py](Lib/test/_test_embed_structseq.py)
- [Lib/test/test_cmd_line.py](Lib/test/test_cmd_line.py)
- [Lib/test/test_cmd_line_script.py](Lib/test/test_cmd_line_script.py)
- [Lib/test/test_embed.py](Lib/test/test_embed.py)
- [Lib/test/test_gc.py](Lib/test/test_gc.py)
- [Lib/test/test_import/data/circular_imports/subpkg2/__init__.py](Lib/test/test_import/data/circular_imports/subpkg2/__init__.py)
- [Lib/test/test_import/data/package/submodule.py](Lib/test/test_import/data/package/submodule.py)
- [Lib/test/test_import/data/package2/submodule2.py](Lib/test/test_import/data/package2/submodule2.py)
- [Lib/test/test_import/data/unwritable/x.py](Lib/test/test_import/data/unwritable/x.py)
- [Lib/test/test_script_helper.py](Lib/test/test_script_helper.py)
- [Lib/test/test_sys.py](Lib/test/test_sys.py)
- [Lib/test/test_ucn.py](Lib/test/test_ucn.py)
- [crates/host_env/src/socket.rs](crates/host_env/src/socket.rs)
- [crates/stdlib/src/faulthandler.rs](crates/stdlib/src/faulthandler.rs)
- [crates/stdlib/src/lib.rs](crates/stdlib/src/lib.rs)
- [crates/stdlib/src/openssl.rs](crates/stdlib/src/openssl.rs)
- [crates/stdlib/src/openssl/cert.rs](crates/stdlib/src/openssl/cert.rs)
- [crates/stdlib/src/ssl.rs](crates/stdlib/src/ssl.rs)
- [crates/stdlib/src/ssl/cert.rs](crates/stdlib/src/ssl/cert.rs)
- [crates/stdlib/src/ssl/compat.rs](crates/stdlib/src/ssl/compat.rs)
- [crates/stdlib/src/ssl/error.rs](crates/stdlib/src/ssl/error.rs)
- [crates/stdlib/src/tkinter.rs](crates/stdlib/src/tkinter.rs)
- [crates/vm/build.rs](crates/vm/build.rs)
- [crates/vm/src/builtins/function/jit.rs](crates/vm/src/builtins/function/jit.rs)
- [crates/vm/src/import.rs](crates/vm/src/import.rs)
- [crates/vm/src/stdlib/sys.rs](crates/vm/src/stdlib/sys.rs)
- [crates/vm/src/version.rs](crates/vm/src/version.rs)
- [crates/vm/src/vm/setting.rs](crates/vm/src/vm/setting.rs)
- [extra_tests/snippets/stdlib_ssl_short_recv.py](extra_tests/snippets/stdlib_ssl_short_recv.py)
- [extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py](extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py)
- [src/interpreter.rs](src/interpreter.rs)
- [src/lib.rs](src/lib.rs)
- [src/settings.rs](src/settings.rs)

</details>



This page documents how to execute Python code using the RustPython command-line interface. It covers the CLI arguments, environment variables, and various execution modes (script, module, command, REPL).

## Overview

The RustPython binary provides a CLI interface compatible with CPython's command-line conventions. The execution flow starts at the `run()` function, parses command-line arguments and environment variables into a `Settings` structure, configures the virtual machine, and then dispatches to one of several execution modes based on the arguments provided.

Sources: [src/lib.rs:1-43](), [src/lib.rs:86-132]()

## Entry Point and Execution Flow

The following diagram shows the high-level execution flow from program start to Python code execution, highlighting key functions and data structures.

```mermaid
graph TD
    main["main()<br/>src/main.rs"] --> run["run(builder)<br/>src/lib.rs:86"]
    run --> parse_opts["parse_opts()<br/>src/settings.rs:208"]
    parse_opts --> settings["(Settings, RunMode)"]
    settings --> builder["InterpreterBuilder::settings(settings)<br/>src/lib.rs:118"]
    builder --> interp["builder.interpreter()<br/>src/lib.rs:120"]
    interp --> run_rustpython["run_rustpython(vm, run_mode)<br/>src/lib.rs:184"]
    run_rustpython --> setup_main["setup_main_module(vm)<br/>src/lib.rs:135"]
    setup_main --> dispatch{"RunMode?"}
    dispatch -->|"Script"| run_file["run_file(vm, scope, path)<br/>src/lib.rs:168"]
    dispatch -->|"Command"| run_string["vm.run_string(scope, cmd, '&lt;stdin&gt;')<br/>src/lib.rs:232"]
    dispatch -->|"Module"| run_module["vm.run_module(module)<br/>src/lib.rs:237"]
    dispatch -->|"Repl"| run_shell["run_shell(vm, scope)<br/>src/lib.rs:248"]
    dispatch -->|"InstallPip"| install_pip["install_pip(mode, scope, vm)<br/>src/lib.rs:153"]
```

Sources: [src/lib.rs:86-132](), [src/lib.rs:184-260](), [src/settings.rs:208-334]()

The `run()` function in [src/lib.rs:86-132]() orchestrates the entire execution process:

1.  Parses command-line arguments and environment variables via `parse_opts()` [src/lib.rs:97]().
2.  Configures the `InterpreterBuilder` with the parsed `Settings` [src/lib.rs:118]().
3.  Creates the `Interpreter` instance [src/lib.rs:120]().
4.  Enters the VM context and executes `run_rustpython()` with the specified `RunMode` [src/lib.rs:121-129]().

## Execution Modes

RustPython supports five distinct execution modes, represented by the `RunMode` enum in [src/settings.rs:7-13]().

### RunMode Mapping

| Mode | Command Example | Implementation Function |
| :--- | :--- | :--- |
| `Script(String)` | `rustpython script.py` | `run_file` [src/lib.rs:168]() |
| `Command(String)` | `rustpython -c "print(1)"` | `vm.run_string` [src/lib.rs:232]() |
| `Module(String)` | `rustpython -m json.tool` | `vm.run_module` [src/lib.rs:237]() |
| `InstallPip(Mode)` | `rustpython --install-pip` | `install_pip` [src/lib.rs:153]() |
| `Repl` | `rustpython` | `run_shell` [src/lib.rs:248]() |

Sources: [src/settings.rs:7-13](), [src/lib.rs:231-255]()

### Script Mode (`run_file`)
Executes a Python script. If the path is a directory containing a `__main__.py`, it is treated as a package [src/lib.rs:169-176](). It also handles adding the script's parent directory to `sys.path` unless `safe_path` is enabled [src/lib.rs:179-185]().

### Install Pip Mode
A RustPython-specific extension that automates pip installation [src/lib.rs:153-165](). It supports two modes:
-   **Ensurepip**: Uses the built-in `ensurepip` module [src/lib.rs:162]().
-   **GetPip**: Downloads `get-pip.py` from PyPA and executes it [src/lib.rs:163](). Note: requires the `ssl` feature [src/lib.rs:154-159]().

## Command-Line Arguments

The parsing logic is implemented in `parse_args()` using the `lexopt` crate [src/settings.rs:111-193]().

| Argument | Effect | Code Reference |
| :--- | :--- | :--- |
| `-b` | Issue warnings about bytes/str conversion | [src/settings.rs:121]() |
| `-B` | Don't write `.pyc` files on import | [src/settings.rs:122]() |
| `-c cmd` | Program passed in as string | [src/settings.rs:123]() |
| `-E` | Ignore `PYTHON*` environment variables | [src/settings.rs:128]() |
| `-i` | Inspect interactively after running script | [src/settings.rs:130]() |
| `-I` | Isolate Python from user's environment | [src/settings.rs:131]() |
| `-m mod` | Run library module as a script | [src/settings.rs:132]() |
| `-O` | Remove assert and `__debug__` statements | [src/settings.rs:137]() |
| `-P` | Don't prepend unsafe path to `sys.path` | [src/settings.rs:138]() |
| `-S` | Don't imply `import site` on initialization | [src/settings.rs:141]() |
| `-v` | Verbose (trace import statements) | [src/settings.rs:144]() |
| `-X opt` | Set implementation-specific option | [src/settings.rs:148]() |

Sources: [src/settings.rs:62-109](), [src/settings.rs:119-152]()

## Environment Variables

The `parse_opts()` function merges command-line arguments with environment variables [src/settings.rs:208-334](). If `-E` or `-I` is specified, environment variables are ignored [src/settings.rs:213]().

### Key Variables

-   `RUSTPYTHONPATH` / `PYTHONPATH`: Augmented search paths for modules [src/settings.rs:220-221]().
-   `PYTHONOPTIMIZE`: Sets optimization level [src/settings.rs:234]().
-   `PYTHONVERBOSE`: Sets verbosity level [src/settings.rs:235]().
-   `PYTHONSAFEPATH`: If set, enables `safe_path` (similar to `-P`) [src/settings.rs:244]().
-   `PYTHONINTMAXSTRDIGITS`: Limits integer-to-string conversion length [src/settings.rs:249-259]().
-   `PYTHONHASHSEED`: Controls hash randomization [src/settings.rs:308-323]().

Sources: [src/settings.rs:217-323]()

## Settings and VM Configuration

The `Settings` struct in `rustpython_vm` holds the runtime configuration. The CLI uses an intermediate `CliArgs` struct to collect raw inputs [src/settings.rs:37-60]().

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Input Space"
        CLI["Command Line Arguments"]
        ENV["Environment Variables"]
    end

    subgraph "Internal Processing"
        CliArgs["CliArgs (src/settings.rs:37)"]
        ParseOpts["parse_opts (src/settings.rs:208)"]
        RunMode["RunMode (src/settings.rs:7)"]
    end

    subgraph "VM Entity Space"
        Settings["Settings (crates/vm/src/vm/setting.rs)"]
        VM["VirtualMachine (crates/vm/src/vm/mod.rs)"]
    end

    CLI --> CliArgs
    ENV --> CliArgs
    CliArgs --> ParseOpts
    ParseOpts --> Settings
    ParseOpts --> RunMode
    Settings --> VM
```

Sources: [src/settings.rs:37-60](), [src/settings.rs:208-334](), [src/lib.rs:118-120]()

### `sys.argv` Handling
`sys.argv` is populated during `run_rustpython`. The first element (`argv[0]`) is determined by the `RunMode`:
-   **Script**: The script path [src/lib.rs:168]().
-   **Command**: `"-c"` [src/settings.rs:125]().
-   **Module**: The module name [src/lib.rs:237]().
-   **REPL**: An empty string [src/lib.rs:247]().

Sources: [src/settings.rs:125](), [src/lib.rs:168-255]()

## Sandbox Mode and File I/O

When the `host_env` feature is disabled, RustPython operates in a "sandbox" mode.
-   **File Reading**: In sandbox mode, the binary reads the file content using `std::fs::read_to_string` and passes the string to the VM [src/lib.rs:193-196]().
-   **Standard I/O**: A lightweight `SandboxStdio` class is used for `sys.stdin`, `sys.stdout`, and `sys.stderr`, which interacts directly with Rust's `std::io` without requiring full filesystem access [crates/vm/src/stdlib/sys.rs:95-212]().

Sources: [src/lib.rs:187-198](), [crates/vm/src/stdlib/sys.rs:95-212]()

---

# Page: Embedding RustPython

# Embedding RustPython

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/host_env/src/socket.rs](crates/host_env/src/socket.rs)
- [crates/stdlib/src/faulthandler.rs](crates/stdlib/src/faulthandler.rs)
- [crates/stdlib/src/lib.rs](crates/stdlib/src/lib.rs)
- [crates/stdlib/src/openssl.rs](crates/stdlib/src/openssl.rs)
- [crates/stdlib/src/openssl/cert.rs](crates/stdlib/src/openssl/cert.rs)
- [crates/stdlib/src/ssl.rs](crates/stdlib/src/ssl.rs)
- [crates/stdlib/src/ssl/cert.rs](crates/stdlib/src/ssl/cert.rs)
- [crates/stdlib/src/ssl/compat.rs](crates/stdlib/src/ssl/compat.rs)
- [crates/stdlib/src/ssl/error.rs](crates/stdlib/src/ssl/error.rs)
- [crates/stdlib/src/tkinter.rs](crates/stdlib/src/tkinter.rs)
- [crates/vm/src/builtins/function/jit.rs](crates/vm/src/builtins/function/jit.rs)
- [examples/freeze/main.rs](examples/freeze/main.rs)
- [examples/hello_embed.rs](examples/hello_embed.rs)
- [examples/mini_repl.rs](examples/mini_repl.rs)
- [extra_tests/snippets/stdlib_ssl_short_recv.py](extra_tests/snippets/stdlib_ssl_short_recv.py)
- [extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py](extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py)
- [src/interpreter.rs](src/interpreter.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This document explains how to embed RustPython as a library within Rust applications. Embedding allows you to execute Python code, expose Rust functions to Python, and integrate Python scripting capabilities into your Rust programs. 

This page covers the core embedding API, including the `InterpreterConfig` API via `InterpreterBuilder`, scope management, code compilation and execution, and bidirectional Rust-Python integration. For information about running RustPython as a standalone CLI binary, see [Running Python Code](2.2). For WebAssembly-specific embedding patterns, see [Browser Integration](8.2).

## Overview of Embedding Architecture

RustPython's embedding API is designed around the `Interpreter` type, which manages the lifecycle of a Python virtual machine instance. The modern pattern for creating an interpreter involves the `InterpreterBuilder` and the `InterpreterBuilderExt` trait for standard library initialization.

Title: Embedding Flow and Entity Mapping
```mermaid
graph TB
    RustApp["Rust Application"]
    IBuilder["InterpreterBuilder"]
    IBuilderExt["InterpreterBuilderExt"]
    Interpreter["Interpreter"]
    VirtualMachine["VirtualMachine"]
    Scope["Scope"]
    CodeObject["PyRef&lt;PyCode&gt;"]
    
    RustApp -->|"InterpreterBuilder::new()"| IBuilder
    IBuilder -->|"init_stdlib() (via IBuilderExt)"| IBuilder
    IBuilder -->|"interpreter()"| Interpreter
    Interpreter -->|"enter(closure)"| VirtualMachine
    VirtualMachine -->|"new_scope_with_builtins()"| Scope
    VirtualMachine -->|"compile(source)"| CodeObject
    VirtualMachine -->|"run_code_obj(code, scope)"| Result
    
    Scope -->|"globals.set_item()"| RustFunctions["Rust Functions/Values"]
    
    subgraph "Execution Context"
        VirtualMachine
        Scope
        CodeObject
    end
```

**Sources:** [src/main.rs:1-10](), [src/lib.rs:8-22](), [examples/mini_repl.rs:32-40]()

## Interpreter Configuration and Initialization

RustPython uses a builder pattern to configure the VM before it is instantiated.

### InterpreterBuilder and Extensions

The `InterpreterBuilder` allows setting up native modules, frozen modules, and VM settings. The `InterpreterBuilderExt` trait (defined in `src/interpreter.rs`) provides a high-level method to initialize the standard library.

| Component | File | Purpose |
|-----------|------|---------|
| `InterpreterBuilder` | [src/lib.rs:68-68]() | Core builder for the Python interpreter. |
| `InterpreterBuilderExt` | [src/interpreter.rs:4-10]() | Extension trait adding `init_stdlib()` functionality. |
| `init_stdlib` | [src/interpreter.rs:12-29]() | Initialized native stdlib modules and handles frozen vs dynamic loading. |

**Sources:** [src/lib.rs:67-68](), [src/interpreter.rs:1-29]()

### Standard Library Loading Modes

The `init_stdlib` function handles different loading strategies based on feature flags:

1.  **Native Modules**: Always adds native Rust implementations of stdlib modules using `rustpython_stdlib::stdlib_module_defs` [src/interpreter.rs:15-16]().
2.  **Frozen Stdlib**: If the `freeze-stdlib` feature is enabled, it adds bytecode from `rustpython_pylib::FROZEN_STDLIB` and sets the `stdlib_dir` accordingly [src/interpreter.rs:21-25]().
3.  **Dynamic Stdlib**: Otherwise, it sets up search paths to load `.py` files from the filesystem at runtime [src/interpreter.rs:26-26](), [src/interpreter.rs:56-71]().

**Sources:** [src/interpreter.rs:12-29](), [src/interpreter.rs:46-71]()

## Basic Embedding Pattern

The standard way to embed RustPython is to use the builder, initialize the interpreter, and enter the VM context.

### Recommended Initialization

```rust
use rustpython::{InterpreterBuilder, InterpreterBuilderExt};

fn main() -> std::process::ExitCode {
    // 1. Create and configure builder
    let builder = InterpreterBuilder::new()
        .init_stdlib(); // Requires "stdlib" feature
        
    // 2. Instantiate interpreter and run code
    rustpython::run(builder) 
}
```

The `rustpython::run` function [src/lib.rs:86-132]() handles the boilerplate of parsing CLI options (if any) and entering the VM. For deeper control, one can call `builder.interpreter()` [src/lib.rs:120-120]() to get an `Interpreter` instance directly.

**Sources:** [src/main.rs:1-10](), [src/lib.rs:8-22](), [src/lib.rs:86-132]()

## Executing Python Code

Python code execution follows a compilation-then-execution model. The VM provides methods for both compile-time and runtime code compilation.

### Runtime Compilation and Execution

Title: Runtime Execution Logic
```mermaid
graph TD
    Source["Python Source String"]
    Compile["vm.compile(source, mode, filename)"]
    SyntaxError["vm.new_syntax_error(err, source)"]
    CodeObj["PyRef&lt;PyCode&gt;"]
    RunCode["vm.run_code_obj(code_obj, scope)"]
    Result["PyObjectRef"]
    Exception["Handle Exception"]
    
    Source --> Compile
    Compile -->|"Ok"| CodeObj
    Compile -->|"Err"| SyntaxError
    CodeObj --> RunCode
    RunCode -->|"Ok"| Result
    RunCode -->|"Err"| Exception
```

**Sources:** [examples/mini_repl.rs:67-70]()

### Compile-Time Optimization with `py_compile!()`

For static Python code, the `py_compile!()` macro compiles Python source to bytecode at Rust compile time, eliminating runtime parsing overhead. This is frequently used for embedding small helper scripts or frozen modules.

| Variant | Syntax | Use Case |
|---------|--------|----------|
| Inline source | `py_compile!(source = "...")` | Small snippets like `get-pip` downloader [src/lib.rs:135-142](). |
| File source | `py_compile!(file = "...")` | External Python files [examples/freeze/main.rs:11-11](). |

**Sources:** [src/lib.rs:135-142](), [examples/mini_repl.rs:14-24](), [examples/freeze/main.rs:11-11]()

## Rust-Python Integration

RustPython enables bidirectional integration: exposing Rust functions to Python and extracting Python values to Rust.

### Adding Native Modules

You can add custom Rust modules to the interpreter during the building phase using `add_native_module`:

```rust
let my_mod_def = my_mod::module_def(&builder.ctx);
let builder = builder.add_native_module(my_mod_def);
```

**Sources:** [src/lib.rs:14-17]()

### Exposing Rust Functions to Scopes

Rust functions can be wrapped as Python callables and inserted into the Python namespace manually:

1.  Define a Rust function.
2.  Wrap it with `vm.new_function(name, function)`.
3.  Add to scope globals with `scope.globals.set_item(name, value, vm)`.

**Sources:** [examples/mini_repl.rs:42-45]()

## Scope Management

Scopes manage the namespace in which Python code executes.

| Field | Type | Purpose |
|-------|------|---------|
| `globals` | `PyDictRef` | Global namespace dictionary [examples/mini_repl.rs:44-45](). |
| `locals` | Reference | Local namespace, usually identical to globals in embedded scripts. |

Scopes can be reused across multiple code executions to persist state, such as variables defined in one `vm.run_code_obj` call being available in the next [examples/mini_repl.rs:59-81]().

**Sources:** [examples/mini_repl.rs:40-45](), [examples/mini_repl.rs:59-81]()

## Exception Handling

Python exceptions are represented as `PyResult<T>`, which is `Result<T, PyBaseExceptionRef>`.

### Formatting and Printing
The `vm.print_exception(exc)` method formats and prints Python tracebacks to stderr [examples/mini_repl.rs:79-79]().

### SSL/Standard Library Exceptions
The standard library (specifically the `ssl` module) defines specialized exception types like `PySSLError` and `PySSLCertVerificationError` [crates/stdlib/src/ssl/error.rs:35-101](). These are often used when embedding network-aware Python scripts.

**Sources:** [examples/mini_repl.rs:78-80](), [crates/stdlib/src/ssl/error.rs:35-101]()

## Embedding Examples

### Minimal REPL Example
A simple REPL can be implemented by looping over `stdin`, calling `vm.compile` with `Mode::Single`, and running the resulting code object in a persistent scope [examples/mini_repl.rs:59-81]().

### Frozen Module Example
The `freeze` example shows how to use `py_compile!(file = "...")` to bundle a `.py` file into the Rust binary and execute it without needing the source file at runtime [examples/freeze/main.rs:1-20]().

**Sources:** [examples/mini_repl.rs:1-86](), [examples/freeze/main.rs:1-20]()

---

# Page: REPL and Interactive Mode

# REPL and Interactive Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.dict/cpython.txt](.cspell.dict/cpython.txt)
- [.cspell.dict/python-more.txt](.cspell.dict/python-more.txt)
- [.cspell.dict/rust-more.txt](.cspell.dict/rust-more.txt)
- [.cspell.json](.cspell.json)
- [Lib/test/test_sys.py](Lib/test/test_sys.py)
- [crates/vm/build.rs](crates/vm/build.rs)
- [crates/vm/src/import.rs](crates/vm/src/import.rs)
- [crates/vm/src/stdlib/sys.rs](crates/vm/src/stdlib/sys.rs)
- [crates/vm/src/version.rs](crates/vm/src/version.rs)
- [crates/vm/src/vm/setting.rs](crates/vm/src/vm/setting.rs)
- [src/settings.rs](src/settings.rs)
- [src/shell.rs](src/shell.rs)

</details>



## Purpose and Scope

This page documents RustPython's Read-Eval-Print Loop (REPL) implementation, which provides an interactive Python shell for executing Python code line-by-line. The REPL allows users to enter Python statements interactively, see their results immediately, and maintain session state across multiple inputs.

For information about running Python scripts non-interactively, see [Running Python Code](#2.2). For embedding RustPython programmatically, see [Embedding RustPython](#2.3).

## Overview

The REPL implementation is located primarily in [src/shell.rs]() and provides:

- Interactive line-by-line Python execution in `Single` compilation mode [src/shell.rs:35-35]().
- Multi-line statement and block continuation logic [src/shell.rs:131-132]().
- Command history with persistent storage [src/shell.rs:114-125]().
- Customizable prompts via `sys.ps1` and `sys.ps2` [src/shell.rs:135-147]().
- Intelligent error handling for incomplete input [src/shell.rs:48-105]().
- Integration with the readline library for line editing [src/shell.rs:11-11]().

## REPL Entry Point

The REPL is invoked through the `run_shell` function, which creates an interactive session with a given VM and execution scope.

Title: REPL Entry and VM Interaction
```mermaid
graph TB
    CLI["CLI main()<br/>src/main.rs"]
    RunShell["run_shell()<br/>src/shell.rs:109"]
    VM["VirtualMachine<br/>rustpython_vm::vm::VirtualMachine"]
    Scope["Scope<br/>rustpython_vm::scope::Scope"]
    
    CLI -->|"invokes with VM and Scope"| RunShell
    VM -.->|"used by"| RunShell
    Scope -.->|"execution context"| RunShell
    
    RunShell -->|"returns"| PyResult["PyResult<()>"]
```

**Sources:** [src/shell.rs:109-240]()

## Core Architecture

The REPL consists of several key components that work together to provide the interactive Python experience.

Title: REPL Component Interaction
```mermaid
graph TB
    subgraph "REPL Core Components"
        RunShell["run_shell()<br/>src/shell.rs:109"]
        ShellExec["shell_exec()<br/>src/shell.rs:22"]
        Readline["Readline<br/>rustpython_vm::readline::Readline"]
        ShellHelper["ShellHelper<br/>src/shell/helper.rs"]
    end
    
    subgraph "State Management"
        FullInput["full_input: String<br/>Accumulated input buffer"]
        ContinuingBlock["continuing_block: bool<br/>Awaiting block completion"]
        ContinuingLine["continuing_line: bool<br/>Awaiting line completion"]
    end
    
    subgraph "External Systems"
        HistoryFile["repl_history.txt<br/>Persistent command history"]
        SysModule["sys.ps1 / sys.ps2<br/>crates/vm/src/stdlib/sys.rs"]
        Compiler["VM Compiler<br/>rustpython_compiler::compiler::Mode::Single"]
    end
    
    RunShell -->|"reads lines with"| Readline
    Readline -->|"uses"| ShellHelper
    RunShell -->|"calls"| ShellExec
    ShellExec -->|"compiles via"| Compiler
    RunShell -->|"maintains"| FullInput
    RunShell -->|"tracks"| ContinuingBlock
    RunShell -->|"tracks"| ContinuingLine
    RunShell -->|"loads/saves"| HistoryFile
    RunShell -->|"reads"| SysModule
```

**Sources:** [src/shell.rs:1-240](), [crates/vm/src/stdlib/sys.rs:140-143]()

## REPL Loop Flow

The main REPL loop continuously reads input, evaluates it, and prints results or errors.

Title: Main REPL Loop Flow
```mermaid
flowchart TD
    Start["Start run_shell()"]
    LoadHistory["Load history from<br/>repl_history.txt"]
    GetPrompt["Determine prompt<br/>(ps1 or ps2)"]
    ReadLine["readline(prompt)"]
    
    CheckResult{"ReadlineResult<br/>type?"}
    
    Line["ReadlineResult::Line"]
    Interrupt["ReadlineResult::Interrupt"]
    Eof["ReadlineResult::Eof"]
    OsError["ReadlineResult::OsError"]
    Other["ReadlineResult::Other/Io"]
    
    Accumulate["Accumulate into full_input<br/>full_input.push_str(&line)"]
    ShellExec["Call shell_exec()"]
    
    ExecResult{"ShellExecResult?"}
    Ok["Ok: Clear if not continuing"]
    ContinueLine["ContinueLine: Set continuing_line"]
    ContinueBlock["ContinueBlock: Set continuing_block"]
    PyErr["PyErr: Print exception, clear"]
    
    PrintException["vm.print_exception()"]
    CheckSystemExit{"SystemExit<br/>exception?"}
    
    SaveHistory["Save history and exit"]
    Loop["Continue loop"]
    
    Start --> LoadHistory
    LoadHistory --> GetPrompt
    GetPrompt --> ReadLine
    ReadLine --> CheckResult
    
    CheckResult -->|"Line"| Line
    CheckResult -->|"Interrupt"| Interrupt
    CheckResult -->|"Eof"| Eof
    CheckResult -->|"OsError"| OsError
    CheckResult -->|"Other"| Other
    
    Line --> Accumulate
    Accumulate --> ShellExec
    ShellExec --> ExecResult
    
    ExecResult -->|"Ok"| Ok
    ExecResult -->|"ContinueLine"| ContinueLine
    ExecResult -->|"ContinueBlock"| ContinueBlock
    ExecResult -->|"PyErr"| PyErr
    
    Ok --> GetPrompt
    ContinueLine --> GetPrompt
    ContinueBlock --> GetPrompt
    
    PyErr --> PrintException
    PrintException --> CheckSystemExit
    CheckSystemExit -->|"Yes"| SaveHistory
    CheckSystemExit -->|"No"| GetPrompt
    
    Interrupt -->|"Clear state, raise<br/>KeyboardInterrupt"| PrintException
    Eof --> SaveHistory
    OsError --> SaveHistory
    Other --> SaveHistory
```

**Sources:** [src/shell.rs:109-240]()

## Shell Execution Logic

The `shell_exec` function is the heart of the REPL, determining whether to execute code, continue reading input, or report an error.

Title: Shell Execution Logic and Error Analysis
```mermaid
graph TB
    ShellExec["shell_exec()<br/>src/shell.rs:22"]
    
    Normalize["Normalize line endings<br/>(Windows: CRLF → LF)"]
    Compile["vm.compile(source,<br/>Mode::Single,<br/>'&lt;stdin&gt;')"]
    
    CompileResult{"Compile<br/>Result?"}
    
    Success["Ok(code)"]
    CheckExec{"empty_line_given ||<br/>!continuing_block?"}
    Execute["vm.run_code_obj(code, scope)"]
    ReturnOk["ShellExecResult::Ok"]
    
    EofError["ParseErrorType::Lexical<br/>(LexicalErrorType::Eof)"]
    FStringError["FStringError::Unterminated<br/>TripleQuotedString"]
    UnclosedString["UnclosedStringError<br/>(check for triple quotes)"]
    
    OtherError["Other parse/compile error"]
    CheckBadError{"bad_error<br/>logic"}
    
    ContinueLine["ShellExecResult::<br/>ContinueLine"]
    ContinueBlock["ShellExecResult::<br/>ContinueBlock"]
    PyErr["ShellExecResult::<br/>PyErr(syntax_error)"]
    
    ShellExec --> Normalize
    Normalize --> Compile
    Compile --> CompileResult
    
    CompileResult -->|"Ok"| Success
    CompileResult -->|"Err: Eof"| EofError
    CompileResult -->|"Err: FString"| FStringError
    CompileResult -->|"Err: UnclosedString"| UnclosedString
    CompileResult -->|"Err: Other"| OtherError
    
    Success --> CheckExec
    CheckExec -->|"Yes: Execute"| Execute
    CheckExec -->|"No: Just Ok"| ReturnOk
    Execute -->|"Ok"| ReturnOk
    Execute -->|"Err"| PyErr
    
    EofError --> ContinueLine
    FStringError --> ContinueLine
    UnclosedString -->|"If triple-quoted"| ContinueLine
    
    OtherError --> CheckBadError
    CheckBadError -->|"empty_line ||<br/>bad_error"| PyErr
    CheckBadError -->|"!empty_line &&<br/>!bad_error"| ContinueBlock
```

**Sources:** [src/shell.rs:22-106]()

## Multi-Line Input State Machine

The REPL maintains two continuation states to handle multi-line input correctly.

| State Variable | Purpose | When Set | Effect |
|---------------|---------|----------|--------|
| `continuing_line` | Awaiting completion of a syntactically incomplete statement (e.g., unclosed parenthesis) | When compile error is EOF, unterminated string, or unclosed triple-quoted string [src/shell.rs:48-76](). | Use `ps2` prompt, keep accumulating input [src/shell.rs:135-147](). |
| `continuing_block` | Awaiting completion of a code block (e.g., function definition) | When compile error suggests indented block expected and not on empty line [src/shell.rs:102-103](). | Use `ps2` prompt, require empty line to execute [src/shell.rs:175-179](). |

Title: REPL Continuation State Machine
```mermaid
stateDiagram-v2
    [*] --> Normal: Start
    
    Normal --> ContinuingLine: EOF/Unterminated<br/>string error
    Normal --> ContinuingBlock: Indentation error<br/>on non-empty line
    Normal --> Normal: Successful execution
    Normal --> Normal: Syntax error on empty line
    
    ContinuingLine --> Normal: Complete statement<br/>compiles successfully
    ContinuingLine --> ContinuingLine: Still incomplete
    
    ContinuingBlock --> Normal: Empty line given +<br/>successful compile
    ContinuingBlock --> ContinuingBlock: Non-empty line
    ContinuingBlock --> Normal: Bad error<br/>(unrecoverable)
    
    Normal --> [*]: EOF/Interrupt
    ContinuingLine --> [*]: EOF/Interrupt
    ContinuingBlock --> [*]: EOF/Interrupt
```

**Sources:** [src/shell.rs:131-132](), [src/shell.rs:15-20](), [src/shell.rs:166-199]()

## Return Value Types

The `shell_exec` function returns a `ShellExecResult` enum that drives the REPL's state transitions.

Title: ShellExecResult Definition
```mermaid
graph LR
    ShellExecResult["enum ShellExecResult<br/>src/shell.rs:15"]
    
    Ok["Ok<br/>Code executed successfully"]
    PyErr["PyErr(PyBaseExceptionRef)<br/>Python exception occurred"]
    ContinueBlock["ContinueBlock<br/>Need more input for block"]
    ContinueLine["ContinueLine<br/>Need more input for statement"]
    
    ShellExecResult --> Ok
    ShellExecResult --> PyErr
    ShellExecResult --> ContinueBlock
    ShellExecResult --> ContinueLine
```

**Variant Behaviors:**

- **`Ok`**: Successfully compiled and executed. If `continuing_block` is true and an empty line was given, clear state and input buffer [src/shell.rs:175-179]().
- **`PyErr`**: A Python exception occurred. Print the exception, clear all continuation state, and reset the input buffer [src/shell.rs:234-235]().
- **`ContinueLine`**: The statement is incomplete (unclosed parenthesis, string, etc.). Set `continuing_line = true` and keep the input buffer [src/shell.rs:188-189]().
- **`ContinueBlock`**: A code block needs more lines (function, class, loop, etc.). Set `continuing_block = true` and keep the input buffer [src/shell.rs:191-192]().

**Sources:** [src/shell.rs:15-20](), [src/shell.rs:166-199]()

## Command History Management

The REPL persists command history across sessions using a text file.

Title: History Management and Persistence
```mermaid
graph TB
    ConfigDir["dirs::config_dir()"]
    HistoryPath["repl_history.txt path"]
    Default["Fallback: .repl_history.txt"]
    
    LoadHistory["repl.load_history()<br/>src/shell.rs:123"]
    AddEntry["repl.add_history_entry()<br/>src/shell.rs:155"]
    SaveHistory["repl.save_history()<br/>src/shell.rs:231"]
    
    ConfigDir -->|"Some(path)"| HistoryPath
    ConfigDir -->|"None"| Default
    
    HistoryPath -->|"$CONFIG_DIR/<br/>rustpython/<br/>repl_history.txt"| LoadHistory
    Default -->|"./.repl_history.txt"| LoadHistory
    
    LoadHistory -.->|"On startup"| Readline["Readline instance"]
    AddEntry -.->|"After each line"| Readline
    SaveHistory -.->|"On exit or<br/>SystemExit"| HistoryPath
```

**History File Location:**
- **Unix/Linux:** `~/.config/rustpython/repl_history.txt` [src/shell.rs:114-119]()
- **Fallback:** `.repl_history.txt` in current directory [src/shell.rs:120-120]()

**Sources:** [src/shell.rs:114-125](), [src/shell.rs:155](), [src/shell.rs:231](), [src/shell.rs:237]()

## Prompt Customization

The REPL supports Python's standard prompt customization through the `sys` module.

Title: Prompt Selection Logic
```mermaid
graph LR
    SysModule["sys module<br/>crates/vm/src/stdlib/sys.rs"]
    Ps1["sys.ps1<br/>Primary prompt"]
    Ps2["sys.ps2<br/>Secondary prompt"]
    
    GetAttr["vm.sys_module<br/>.get_attr(prompt_name)<br/>src/shell.rs:142"]
    StrConvert[".str(vm)"]
    
    Default["Empty string '' on error"]
    Display["Display to user"]
    
    SysModule --> Ps1
    SysModule --> Ps2
    
    Ps1 -->|"if !continuing"| GetAttr
    Ps2 -->|"if continuing"| GetAttr
    
    GetAttr --> StrConvert
    StrConvert -->|"Ok"| Display
    StrConvert -->|"Err"| Default
    Default --> Display
```

**Prompt Selection Logic:**
```rust
// Prompt selection logic in src/shell.rs
let prompt_name = if continuing_block || continuing_line { "ps2" } else { "ps1" };
```

**Sources:** [src/shell.rs:135-147]()

## Error Classification

The REPL uses sophisticated error analysis to distinguish between incomplete input and genuine syntax errors.

Title: Error Analysis and Classification
```mermaid
graph TB
    CompileError["CompileError from<br/>vm.compile()"]
    
    EofError["ParseErrorType::Lexical<br/>(LexicalErrorType::Eof)"]
    FStringUnterminated["FStringError::<br/>UnterminatedTripleQuotedString"]
    UnclosedString["UnclosedStringError"]
    IndentationError["IndentationError"]
    OtherError["OtherError message"]
    
    CheckTripleQuote{"Check if unclosed<br/>string is triple-quoted<br/>src/shell.rs:68"}
    
    ContinueLine["→ ContinueLine<br/>(recoverable)"]
    ContinueBlock["→ ContinueBlock<br/>(recoverable)"]
    PyErr["→ PyErr<br/>(unrecoverable)"]
    
    CompileError --> EofError
    CompileError --> FStringUnterminated
    CompileError --> UnclosedString
    CompileError --> IndentationError
    CompileError --> OtherError
    
    EofError --> ContinueLine
    FStringUnterminated --> ContinueLine
    UnclosedString --> CheckTripleQuote
    
    CheckTripleQuote -->|"Yes, triple-quoted"| ContinueLine
    CheckTripleQuote -->|"No"| PyErr
    
    IndentationError -->|"continuing_block"| ContinueBlock
    IndentationError -->|"!continuing_block"| PyErr
    
    OtherError -->|"'Expected an indented block'"| ContinueBlock
    OtherError -->|"Other message"| PyErr
```

**Bad Error Logic** ([src/shell.rs:83-96]()):

An error is considered "bad" (unrecoverable) if:
- It's an `IndentationError` and we're already in `continuing_block` mode [src/shell.rs:86-88]().
- It's any error other than "Expected an indented block" message [src/shell.rs:89-91]().

If `empty_line_given || bad_error`, the error is reported immediately as a `PyErr`. Otherwise, we enter `ContinueBlock` mode [src/shell.rs:98-103]().

**Sources:** [src/shell.rs:48-105]()

## Readline Integration

The REPL uses the `rustpython_vm::readline::Readline` interface for line input and editing capabilities.

Title: Readline Interface and Result Handling
```mermaid
graph TB
    Readline["Readline struct<br/>rustpython_vm::readline::Readline"]
    Helper["ShellHelper<br/>src/shell/helper.rs"]
    
    New["Readline::new(helper)<br/>src/shell.rs:110"]
    ReadlineMethod["readline(prompt)<br/>src/shell.rs:150"]
    
    Results["ReadlineResult enum"]
    Line["Line(String)"]
    Interrupt["Interrupt"]
    Eof["Eof"]
    OsError["OsError(i32)"]
    Other["Other(Error)"]
    
    Readline --> New
    New -->|"creates with"| Helper
    Readline --> ReadlineMethod
    ReadlineMethod --> Results
    
    Results --> Line
    Results --> Interrupt
    Results --> Eof
    Results --> OsError
    Results --> Other
```

**ReadlineResult Handling:**

| Result | Interpretation | REPL Action |
|--------|---------------|-------------|
| `Line(String)` | User entered a line | Accumulate into buffer, call `shell_exec` [src/shell.rs:151-172]() |
| `Interrupt` | Ctrl+C pressed | Raise `KeyboardInterrupt`, clear state [src/shell.rs:201-211]() |
| `Eof` | Ctrl+D pressed or end of input | Exit REPL cleanly [src/shell.rs:212-214]() |
| `OsError(num)` | OS-level error | Print error message, exit REPL [src/shell.rs:215-218]() |

**Sources:** [src/shell.rs:110](), [src/shell.rs:150-227]()

## Compilation Mode

The REPL uses Python's `Single` compilation mode, which differs from `Exec` mode used for scripts.

```rust
// Compilation call in src/shell.rs:35
vm.compile(source, compiler::Mode::Single, "<stdin>".to_owned())
```

**Mode::Single Behavior:**
- Compiles a single interactive statement.
- Automatically prints the result of expression statements (unlike `Exec` mode).
- Suitable for line-by-line evaluation.
- Returns immediately after the statement completes.

**Sources:** [src/shell.rs:35-35]()

## Session State and Scope

The REPL maintains execution state through a `Scope` object passed to `run_shell`.

Title: REPL Scope and Namespace Management
```mermaid
graph TB
    Scope["Scope<br/>rustpython_vm::scope::Scope"]
    Globals["scope.globals<br/>Global namespace"]
    
    ShellExec["shell_exec()"]
    RunCodeObj["vm.run_code_obj(code, scope)<br/>src/shell.rs:39"]
    
    Helper["ShellHelper::new(vm, scope.globals)"]
    
    Scope --> Globals
    
    Scope -.->|"cloned for each<br/>execution"| ShellExec
    ShellExec --> RunCodeObj
    
    Globals -.->|"shared with"| Helper
```

**Scope Properties:**
- **Persistent:** The same scope is used across all REPL statements, allowing variables to persist [src/shell.rs:169-169]().
- **Shared Globals:** The helper has access to globals for completion/introspection [src/shell.rs:110-110]().

**Sources:** [src/shell.rs:109](), [src/shell.rs:110](), [src/shell.rs:169]()

## Exception Handling

The REPL handles Python exceptions providing user-friendly interactive error display.

Title: REPL Exception Handling Flow
```mermaid
graph TB
    ShellExecErr["ShellExecResult::PyErr"]
    SystemExitCheck{"exc.fast_isinstance<br/>(SystemExit)"}
    
    SaveAndExit["repl.save_history()<br/>return Err(exc)"]
    PrintException["vm.print_exception(exc)<br/>src/shell.rs:234"]
    ClearState["Clear continuing state<br/>Clear full_input"]
    Continue["Continue REPL loop"]
    
    ShellExecErr --> SystemExitCheck
    SystemExitCheck -->|"Yes"| SaveAndExit
    SystemExitCheck -->|"No"| PrintException
    PrintException --> ClearState
    ClearState --> Continue
```

**Exception Types:**
- **SystemExit:** Exits the REPL and propagates the exception [src/shell.rs:229-231]().
- **KeyboardInterrupt:** Clears current input, continues REPL [src/shell.rs:205-211]().
- **Other exceptions:** Prints traceback via `vm.print_exception`, clears state, continues REPL [src/shell.rs:234-235]().

**Sources:** [src/shell.rs:195-235]()

---

# Page: Core Virtual Machine

# Core Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Lib/test/test_context.py](Lib/test/test_context.py)
- [Lib/test/test_os.py](Lib/test/test_os.py)
- [Lib/test/test_posix.py](Lib/test/test_posix.py)
- [crates/codegen/Cargo.toml](crates/codegen/Cargo.toml)
- [crates/codegen/src/lib.rs](crates/codegen/src/lib.rs)
- [crates/stdlib/src/contextvars.rs](crates/stdlib/src/contextvars.rs)
- [crates/stdlib/src/multiprocessing.rs](crates/stdlib/src/multiprocessing.rs)
- [crates/stdlib/src/socket.rs](crates/stdlib/src/socket.rs)
- [crates/vm/src/builtins/descriptor.rs](crates/vm/src/builtins/descriptor.rs)
- [crates/vm/src/builtins/function.rs](crates/vm/src/builtins/function.rs)
- [crates/vm/src/builtins/object.rs](crates/vm/src/builtins/object.rs)
- [crates/vm/src/builtins/type.rs](crates/vm/src/builtins/type.rs)
- [crates/vm/src/class.rs](crates/vm/src/class.rs)
- [crates/vm/src/gc_state.rs](crates/vm/src/gc_state.rs)
- [crates/vm/src/intern.rs](crates/vm/src/intern.rs)
- [crates/vm/src/object/core.rs](crates/vm/src/object/core.rs)
- [crates/vm/src/object/traverse_object.rs](crates/vm/src/object/traverse_object.rs)
- [crates/vm/src/signal.rs](crates/vm/src/signal.rs)
- [crates/vm/src/stdlib/nt.rs](crates/vm/src/stdlib/nt.rs)
- [crates/vm/src/stdlib/os.rs](crates/vm/src/stdlib/os.rs)
- [crates/vm/src/stdlib/posix.rs](crates/vm/src/stdlib/posix.rs)
- [crates/vm/src/stdlib/time.rs](crates/vm/src/stdlib/time.rs)
- [crates/vm/src/types/slot.rs](crates/vm/src/types/slot.rs)
- [crates/vm/src/types/slot_defs.rs](crates/vm/src/types/slot_defs.rs)
- [crates/vm/src/vm/interpreter.rs](crates/vm/src/vm/interpreter.rs)
- [crates/vm/src/vm/mod.rs](crates/vm/src/vm/mod.rs)
- [crates/vm/src/vm/thread.rs](crates/vm/src/vm/thread.rs)

</details>



The Core Virtual Machine (VM) is the central execution engine of RustPython. It is responsible for executing Python bytecode, managing execution frames, handling exceptions, and coordinating the runtime environment.

For details on the execution loop and internal structures, see [VM Architecture and Execution](#3.1).

## Architecture Overview

The VM is centered around the `VirtualMachine` struct, which maintains the state of the interpreter and coordinates all runtime operations.

```mermaid
classDiagram
    class VirtualMachine {
        +builtins: PyRef<PyModule>
        +sys_module: PyRef<PyModule>
        +ctx: PyRc<Context>
        +frames: RefCell<Vec<FramePtr>>
        +datastack: UnsafeCell<DataStack>
        +exceptions: RefCell<ExceptionStack>
        +import_func: PyObjectRef
        +state: PyRc<PyGlobalState>
        +recursion_limit: Cell<usize>
    }

    class PyGlobalState {
        +settings: Settings
        +module_inits: StdlibMap
        +frozen: HashMap<str, FrozenModule>
        +hash_secret: HashSecret
        +codec_registry: CodecsRegistry
    }

    class Context {
        +types: TypeZoo
        +exceptions: ExceptionZoo
        +new_int(i): PyIntRef
        +new_str(s): PyStrRef
    }

    class Frame {
        +code: PyRef<PyCode>
        +localsplus: LocalsPlus
        +globals: PyDictRef
        +builtins: PyDictRef
        +lasti: AtomicCell<u32>
    }

    VirtualMachine *-- Context : "ctx"
    VirtualMachine *-- PyGlobalState : "state"
    VirtualMachine o-- Frame : "frames stack"
```
Sources: [crates/vm/src/vm/mod.rs:69-104](), [crates/vm/src/frame.rs:97-119]()

The `VirtualMachine` manages several key subsystems:
1.  **Context (`ctx`)**: A thread-safe container for built-in types and the object "genesis" state [crates/vm/src/vm/mod.rs:72]().
2.  **Frame Stack**: A `RefCell` containing `FramePtr` objects that track the current execution depth [crates/vm/src/vm/mod.rs:73]().
3.  **Data Stack**: A specialized `DataStack` for bump-allocating frame-local data to improve performance [crates/vm/src/vm/mod.rs:76]().
4.  **Global State**: Shared state across multiple VM instances (if applicable), including settings and the codec registry [crates/vm/src/vm/mod.rs:88]().

## Subsystem Overviews

### VM Architecture and Execution
The VM utilizes a stack-based bytecode interpreter. Execution occurs within a `Frame`, which holds the bytecode (`PyCode`), local variables, and the evaluation stack. RustPython uses a "LocalsPlus" model where local variables, cell variables, and the value stack are stored in a contiguous memory block for efficiency.

For details, see [VM Architecture and Execution](#3.1).

### Configuration and Settings
The VM's behavior is highly configurable via the `Settings` and `PyConfig` structs. These control aspects like optimization levels, import paths (`sys.path`), and whether to use a frozen standard library.

For details, see [Configuration and Settings](#3.2).

### Exception Handling
RustPython implements a full Python exception hierarchy. The VM manages an `ExceptionStack` to handle `try-except` blocks and `ExceptionGroup` propagation. Tracebacks are generated dynamically as exceptions unwind the frame stack.

For details, see [Exception Handling](#3.3).

### Scope and Symbol Tables
Before execution, the compiler performs scope analysis to determine variable lifetimes (local, global, or closure-bound). The VM uses this information to manage `Scope` objects and `SymbolTable` resolutions during runtime.

For details, see [Scope and Symbol Tables](#3.4).

## Initialization and Lifecycle

The VM lifecycle is managed through the `Interpreter` and `InterpreterBuilder` structs.

```mermaid
sequenceDiagram
    participant App as Application
    participant Builder as InterpreterBuilder
    participant VM as VirtualMachine
    
    App->>Builder: new()
    Builder->>Builder: set_settings(Settings)
    Builder->>VM: init()
    Note over VM: setup_builtins()
    Note over VM: setup_sys()
    VM->>VM: initialize_importlib()
    App->>VM: run_code_obj(code, scope)
```
Sources: [crates/vm/src/vm/interpreter.rs:57-110](), [crates/vm/src/vm/mod.rs:89-104]()

## Core Components Table

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `VirtualMachine` | Central coordinator of the runtime | [crates/vm/src/vm/mod.rs:69]() |
| `Context` | Holds references to all built-in types (int, str, etc.) | [crates/vm/src/vm/context.rs:1]() |
| `Frame` | Represents a single Python execution context | [crates/vm/src/frame.rs:97]() |
| `PyType` | Implementation of the Python `type` object and MRO | [crates/vm/src/builtins/type.rs:46]() |
| `PyFunction` | Represents a Python function with globals and closures | [crates/vm/src/builtins/function.rs:66]() |

## Performance Mechanisms

- **Type Caching**: The VM employs a `TYPE_CACHE` (MRO cache) to speed up attribute lookups using version tags [crates/vm/src/builtins/type.rs:168-173]().
- **Trashcan**: To prevent stack overflows during deallocation of deeply nested structures, a "trashcan" mechanism defers recursive drops [crates/vm/src/object/core.rs:88-154]().
- **Stop-The-World (STW)**: For thread-safety during sensitive operations (like `fork()`), the VM can pause all running threads [crates/vm/src/vm/mod.rs:142-174]().

Sources: [crates/vm/src/builtins/type.rs:55-62](), [crates/vm/src/object/core.rs:158-180]()

---

# Page: VM Architecture and Execution

# VM Architecture and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_context.py](Lib/test/test_context.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_os.py](Lib/test/test_os.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [Lib/test/test_posix.py](Lib/test/test_posix.py)
- [crates/codegen/Cargo.toml](crates/codegen/Cargo.toml)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/lib.rs](crates/codegen/src/lib.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/contextvars.rs](crates/stdlib/src/contextvars.rs)
- [crates/stdlib/src/locale.rs](crates/stdlib/src/locale.rs)
- [crates/stdlib/src/mmap.rs](crates/stdlib/src/mmap.rs)
- [crates/stdlib/src/multiprocessing.rs](crates/stdlib/src/multiprocessing.rs)
- [crates/stdlib/src/overlapped.rs](crates/stdlib/src/overlapped.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/stdlib/src/socket.rs](crates/stdlib/src/socket.rs)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/exception_group.rs](crates/vm/src/exception_group.rs)
- [crates/vm/src/exceptions.rs](crates/vm/src/exceptions.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)
- [crates/vm/src/intern.rs](crates/vm/src/intern.rs)
- [crates/vm/src/signal.rs](crates/vm/src/signal.rs)
- [crates/vm/src/stdlib/_ctypes/base.rs](crates/vm/src/stdlib/_ctypes/base.rs)
- [crates/vm/src/stdlib/_ctypes/function.rs](crates/vm/src/stdlib/_ctypes/function.rs)
- [crates/vm/src/stdlib/_ctypes/pointer.rs](crates/vm/src/stdlib/_ctypes/pointer.rs)
- [crates/vm/src/stdlib/_ctypes/simple.rs](crates/vm/src/stdlib/_ctypes/simple.rs)
- [crates/vm/src/stdlib/_io.rs](crates/vm/src/stdlib/_io.rs)
- [crates/vm/src/stdlib/_signal.rs](crates/vm/src/stdlib/_signal.rs)
- [crates/vm/src/stdlib/_thread.rs](crates/vm/src/stdlib/_thread.rs)
- [crates/vm/src/stdlib/_winapi.rs](crates/vm/src/stdlib/_winapi.rs)
- [crates/vm/src/stdlib/nt.rs](crates/vm/src/stdlib/nt.rs)
- [crates/vm/src/stdlib/os.rs](crates/vm/src/stdlib/os.rs)
- [crates/vm/src/stdlib/posix.rs](crates/vm/src/stdlib/posix.rs)
- [crates/vm/src/stdlib/time.rs](crates/vm/src/stdlib/time.rs)
- [crates/vm/src/vm/interpreter.rs](crates/vm/src/vm/interpreter.rs)
- [crates/vm/src/vm/mod.rs](crates/vm/src/vm/mod.rs)
- [crates/vm/src/vm/thread.rs](crates/vm/src/vm/thread.rs)
- [extra_tests/snippets/stdlib_threading.py](extra_tests/snippets/stdlib_threading.py)

</details>



This document describes the core architecture of RustPython's virtual machine and its bytecode execution model. It covers the `VirtualMachine` structure, the bytecode interpreter loop, frame-based execution, and code object management.

## Overview

The RustPython VM is a stack-based bytecode interpreter written in Rust. At its core is the `VirtualMachine` struct, which coordinates runtime operations including bytecode execution, exception handling, and object system management. The VM utilizes an `InterpreterFrame` model where each execution context manages its own instruction pointer, local variables (via `LocalsPlus`), and value stack.

Sources: [crates/vm/src/vm/mod.rs:69-104](), [crates/vm/src/frame.rs:71-156]()

## VirtualMachine Structure

The `VirtualMachine` is the central runtime coordinator. It maintains the global state of the interpreter, including built-in modules, the thread-local frame stack, and synchronization mechanisms for multi-threading.

```mermaid
graph TB
    subgraph "VirtualMachine (crates/vm/src/vm/mod.rs)"
        Context["Context (ctx)<br/>Built-in types & interned strings"]
        Builtins["builtins module<br/>Global functions"]
        SysModule["sys_module<br/>Runtime configuration"]
        Frames["frames: RefCell&lt;Vec&lt;FramePtr&gt;&gt;<br/>Thread call stack"]
        DataStack["datastack: DataStack<br/>Bump-allocator for frames"]
        State["state: PyRc&lt;PyGlobalState&gt;<br/>Shared thread state"]
    end
    
    subgraph "Execution Flow"
        InterpreterLoop["Interpreter Loop<br/>(execute_frame)"]
        STW["Stop-The-World<br/>(StopTheWorldState)"]
        Signals["Signal Handling<br/>(signal_rx)"]
    end
    
    VirtualMachine --> InterpreterLoop
    VirtualMachine --> STW
    VirtualMachine --> Signals
```

### Key Components
*   **Context (`ctx`)**: Holds references to built-in types and interned strings to avoid redundant allocations. [crates/vm/src/vm/mod.rs:72]()
*   **Frame Stack (`frames`)**: A stack of `FramePtr` objects representing the current execution depth. [crates/vm/src/vm/mod.rs:73]()
*   **DataStack**: A thread-local bump-allocator used for fast allocation of `LocalsPlus` arrays for non-generator frames. [crates/vm/src/vm/mod.rs:76]()
*   **Stop-The-World (STW)**: A mechanism used to synchronize threads, primarily for fork safety on Unix systems. [crates/vm/src/vm/mod.rs:142-174]()

Sources: [crates/vm/src/vm/mod.rs:69-174](), [crates/vm/src/frame.rs:176-192]()

## Frame Execution and LocalsPlus

RustPython uses an optimized storage system for local variables and the evaluation stack called `LocalsPlus`.

### LocalsPlus Memory Layout
`LocalsPlus` unifies storage for fast locals, cell variables, and the operand stack into a single contiguous block of memory.

| Offset | Content | Type |
| :--- | :--- | :--- |
| `0..nlocals` | Fast Locals | `Option<PyObjectRef>` |
| `nlocals..nlocals+ncells` | Cell Variables | `Option<PyObjectRef>` |
| `ncells..nlocals+ncells+nfrees` | Free Variables | `Option<PyObjectRef>` |
| `nlocalsplus..capacity` | Evaluation Stack | `Option<PyStackRef>` |

Sources: [crates/vm/src/frame.rs:123-140]()

### Execution Context (InterpreterFrame)
The `InterpreterFrame` (often referred to via `FrameRef`) manages the execution of a `CodeObject`.

```mermaid
graph TD
    subgraph "InterpreterFrame (crates/vm/src/builtins/frame.rs)"
        Code["code: PyRef&lt;PyCode&gt;<br/>Bytecode & Constants"]
        Lasti["lasti: PyAtomic&lt;u32&gt;<br/>Instruction Pointer"]
        LocalsPlus["localsplus: LocalsPlus<br/>Unified Stack & Locals"]
        Owner["owner: FrameOwner<br/>Thread/Generator/Object"]
    end

    subgraph "LocalsPlus Allocation"
        Heap["Heap (Box&lt;[usize]&gt;)<br/>Used by Generators"]
        DataStackAlloc["DataStack<br/>Fast Thread-Local Allocation"]
    end

    LocalsPlus --> Heap
    LocalsPlus --> DataStackAlloc
```

**Frame Ownership**:
*   **Thread**: Frame is executing on a standard thread stack.
*   **Generator**: Frame is owned by a generator/coroutine and may be suspended/resumed.
*   **FrameObject**: Frame is detached and held by a Python-level traceback or frame object.

Sources: [crates/vm/src/frame.rs:73-83](), [crates/vm/src/frame.rs:133-148]()

## Bytecode Interpreter Loop

The core execution logic resides in the interpreter loop, which dispatches `Instruction` variants.

1.  **Fetch**: Retrieve the `Instruction` at the current `lasti` (Instruction Pointer). [crates/vm/src/frame.rs:24-38]()
2.  **Decode**: Handle `ExtendedArg` if the opcode argument exceeds 8 bits. [crates/compiler-core/src/bytecode/oparg.rs:107-127]()
3.  **Execute**: Dispatch to the Rust implementation of the opcode.
4.  **Unwind**: If an exception or return occurs, handle stack unwinding via `UnwindReason`. [crates/vm/src/frame.rs:61-69]()

### Instruction Structure
Bytecode is composed of `CodeUnit`s, where each unit contains an `Opcode` and an `OpArgByte`. Arguments can be extended to 32 bits using `Instruction::ExtendedArg`.

Sources: [crates/compiler-core/src/bytecode/instruction.rs:91-96](), [crates/compiler-core/src/bytecode/oparg.rs:57-87]()

## Code Objects and Metadata

A `PyCode` object (CodeObject) contains the immutable bytecode and metadata generated by the compiler.

| Field | Description |
| :--- | :--- |
| `co_code` | The raw sequence of instructions. |
| `co_consts` | Pool of constants (ints, strings, nested code objects). |
| `co_varnames` | Names of local variables. |
| `co_exceptiontable` | Varint-encoded table for zero-cost exception handling. |
| `co_linetable` | Mapping of instruction offsets to source line numbers. |

Sources: [crates/codegen/src/ir.rs:164-178](), [crates/compiler-core/src/bytecode.rs:42-54]()

### Exception Table
RustPython implements "zero-cost" exception handling. Instead of pushing/popping blocks at runtime, the VM consults an encoded `ExceptionTable` when an exception is raised to find the appropriate handler for the current instruction offset.

Sources: [crates/compiler-core/src/bytecode.rs:88-111]()

## Threading and Synchronization

### Stop-The-World (STW)
For operations requiring global consistency (like `os.fork()`), RustPython implements a Stop-The-World mechanism.
*   **Requested Flag**: An atomic bit checked in the interpreter loop.
*   **Thread Countdown**: Tracks threads that have parked in a `SUSPENDED` state.
*   **Notify Condition Variable**: Used by worker threads to signal the requester when they have stopped.

Sources: [crates/vm/src/vm/mod.rs:142-174]()

### Signal Handling
Signals are handled asynchronously. The VM receives signals via `signal_rx` and flags the interpreter loop to execute the registered Python signal handlers at the next safe point (usually the next instruction boundary).

Sources: [crates/vm/src/vm/mod.rs:85-86](), [crates/vm/src/signal.rs]()

## Compilation Pipeline Integration

The VM bridges with the `rustpython-codegen` crate to transform AST into executable `CodeObject`s.

```mermaid
graph LR
    AST["ruff_python_ast"]
    SymTable["SymbolTable Analysis<br/>(crates/codegen/src/symboltable.rs)"]
    Compiler["Compiler State<br/>(crates/codegen/src/compile.rs)"]
    Bytecode["CodeObject<br/>(crates/compiler-core/src/bytecode.rs)"]

    AST --> SymTable
    SymTable --> Compiler
    Compiler --> Bytecode
```

*   **SymbolTable**: Pre-scans the AST to identify globals, nonlocals, and cell variables (for closures). [crates/codegen/src/symboltable.rs:1-20]()
*   **Compiler**: Traverses the AST and emits `Instruction` variants into `InstructionSequence` blocks. [crates/codegen/src/compile.rs:154-175]()

Sources: [crates/codegen/src/compile.rs:154-175](), [crates/codegen/src/symboltable.rs:1-20]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.dict/cpython.txt](.cspell.dict/cpython.txt)
- [.cspell.dict/python-more.txt](.cspell.dict/python-more.txt)
- [.cspell.dict/rust-more.txt](.cspell.dict/rust-more.txt)
- [.cspell.json](.cspell.json)
- [Lib/test/test_sys.py](Lib/test/test_sys.py)
- [crates/host_env/src/socket.rs](crates/host_env/src/socket.rs)
- [crates/stdlib/src/faulthandler.rs](crates/stdlib/src/faulthandler.rs)
- [crates/stdlib/src/lib.rs](crates/stdlib/src/lib.rs)
- [crates/stdlib/src/openssl.rs](crates/stdlib/src/openssl.rs)
- [crates/stdlib/src/openssl/cert.rs](crates/stdlib/src/openssl/cert.rs)
- [crates/stdlib/src/ssl.rs](crates/stdlib/src/ssl.rs)
- [crates/stdlib/src/ssl/cert.rs](crates/stdlib/src/ssl/cert.rs)
- [crates/stdlib/src/ssl/compat.rs](crates/stdlib/src/ssl/compat.rs)
- [crates/stdlib/src/ssl/error.rs](crates/stdlib/src/ssl/error.rs)
- [crates/stdlib/src/tkinter.rs](crates/stdlib/src/tkinter.rs)
- [crates/vm/build.rs](crates/vm/build.rs)
- [crates/vm/src/builtins/function/jit.rs](crates/vm/src/builtins/function/jit.rs)
- [crates/vm/src/import.rs](crates/vm/src/import.rs)
- [crates/vm/src/stdlib/sys.rs](crates/vm/src/stdlib/sys.rs)
- [crates/vm/src/version.rs](crates/vm/src/version.rs)
- [crates/vm/src/vm/setting.rs](crates/vm/src/vm/setting.rs)
- [extra_tests/snippets/stdlib_ssl_short_recv.py](extra_tests/snippets/stdlib_ssl_short_recv.py)
- [extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py](extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py)
- [src/interpreter.rs](src/interpreter.rs)
- [src/lib.rs](src/lib.rs)
- [src/settings.rs](src/settings.rs)

</details>



RustPython's virtual machine is configured through a combination of command-line arguments, environment variables, and the `Settings` structure. This page documents the implementation of the configuration system, from parsing to VM initialization and the population of the `sys` module.

## Purpose and Scope

The configuration system serves as the bridge between the host environment and the Python runtime. It manages:
1. **Command-line Interface**: Parsing standard Python flags using `lexopt` [src/settings.rs:113-118]().
2. **Environment Variables**: Handling `PYTHON*` variables with proper precedence [src/settings.rs:208-334]().
3. **VM Initialization**: Consolidating these inputs into a `Settings` struct used by the `VirtualMachine` [crates/vm/src/vm/setting.rs]().
4. **Metadata and Versioning**: Providing build-time information like the target triple and version strings [crates/vm/src/version.rs]().

## Configuration Architecture

The following diagram maps the flow from natural language command-line concepts to the specific code entities that handle them.

### Data Flow from CLI to VM
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI_ARGS["Command Line Arguments"]
        ENV_VARS["Environment Variables"]
    end

    subgraph "Code Entity Space: src/settings.rs"
        PARSE_ARGS["parse_args()"]
        CLI_ARGS_STRUCT["CliArgs struct"]
        PARSE_OPTS["parse_opts()"]
        RUN_MODE["RunMode enum"]
    end

    subgraph "Code Entity Space: crates/vm"
        VM_SETTINGS["Settings struct"]
        INTERP_BUILDER["InterpreterBuilder"]
        VM_STATE["VirtualMachine.state"]
    end

    CLI_ARGS --> PARSE_ARGS
    PARSE_ARGS --> CLI_ARGS_STRUCT
    CLI_ARGS_STRUCT --> PARSE_OPTS
    ENV_VARS --> PARSE_OPTS
    
    PARSE_OPTS --> VM_SETTINGS
    PARSE_OPTS --> RUN_MODE
    
    VM_SETTINGS --> INTERP_BUILDER
    INTERP_BUILDER --> VM_STATE
```
**Sources:** [src/settings.rs:7-13](), [src/settings.rs:37-60](), [src/settings.rs:111-118](), [src/lib.rs:86-132]()

## Command-Line Argument Parsing

The parser in `src/settings.rs` implements a significant subset of the CPython 3.12+ CLI interface. It uses the `lexopt` crate for robust argument handling.

### Key Parsing Logic
- **Short/Long Flags**: Standard flags like `-O` (optimize), `-v` (verbose), and `-B` (dont_write_bytecode) are mapped to the `CliArgs` struct [src/settings.rs:121-148]().
- **Run Modes**: The parser identifies how the code should be executed via the `RunMode` enum [src/settings.rs:7-13]().

| RunMode Variant | Trigger | Description |
|:---|:---|:---|
| `Command(String)` | `-c` | Executes the provided string [src/settings.rs:123-126](). |
| `Module(String)` | `-m` | Runs a module as `__main__` [src/settings.rs:132-136](). |
| `Script(String)` | Positional | Runs a `.py` file [src/settings.rs:180-188](). |
| `InstallPip` | `--install-pip` | Bootstraps `pip` via `ensurepip` or `get-pip.py` [src/settings.rs:164-179](). |
| `Repl` | Default | Starts the interactive shell [src/settings.rs:192](). |

**Sources:** [src/settings.rs:7-34](), [src/settings.rs:111-193]()

## Environment Variables and Settings Precedence

When `-E` (ignore environment) or `-I` (isolate) is not present, RustPython reads `PYTHON*` variables. The `parse_opts` function handles the merging of CLI and environment data [src/settings.rs:208-210]().

### Precedence Rules
1. **Isolation**: If `isolate` or `ignore_environment` is set, environment variables are skipped entirely [src/settings.rs:217-226]().
2. **Numeric Accumulation**: For flags like `-v` or `-O`, the result is the maximum of the CLI count and the environment variable value [src/settings.rs:234-236]().
3. **Path Merging**: `PYTHONPATH` and `RUSTPYTHONPATH` are split by the OS-specific separator and prepended to the search paths [src/settings.rs:337-361]().

**Sources:** [src/settings.rs:212-247](), [src/settings.rs:337-361]()

## Paths and Import Machinery Bootstrap

The VM requires specific paths to locate the standard library and third-party modules. This is managed through `PyConfig` and `Paths` structures within the VM state.

### Standard Library Resolution
RustPython supports several modes for finding the standard library:
1. **Frozen**: If the `freeze-stdlib` feature is enabled, the library is bundled into the binary and `stdlib_dir` is set to a virtual path [src/interpreter.rs:21-25](), [src/interpreter.rs:46-52]().
2. **Dynamic**: The VM searches for `Lib/` relative to the executable or uses `BUILDTIME_RUSTPYTHONPATH` [src/interpreter.rs:55-71]().
3. **WASI**: Uses `PWD` environment variable to set the current directory for relative path resolution [src/lib.rs:89-95]().

### sys.path Initialization
The `sys.path` list is populated during VM bootstrap:
1. `sys.path[0]` is set based on the `RunMode` (e.g., the directory of the script) [src/lib.rs:178-185]().
2. Paths from `Settings.path_list` (from CLI/Env) are added.
3. Standard library paths are appended [src/interpreter.rs:67-71]().

**Sources:** [src/interpreter.rs:12-29](), [src/interpreter.rs:46-87](), [src/lib.rs:168-185]()

## The sys Module and Version Metadata

The `sys` module provides Python-level access to the VM's configuration and build metadata. It is implemented in `crates/vm/src/stdlib/sys.rs`.

### Metadata Constants
The VM embeds several build-time strings:
- `sys.version`: Includes the RustPython version and the Rust compiler version [crates/vm/src/stdlib/sys.rs:230]().
- `sys._multiarch`: Derived from the `RUSTPYTHON_TARGET_TRIPLE` [crates/vm/src/stdlib/sys.rs:61-67]().
- `sys.platform`: Set based on the target OS (e.g., `linux`, `win32`, `darwin`, `wasi`) [crates/vm/src/stdlib/sys.rs:231]().

### Stdio Configuration
RustPython provides a `SandboxStdio` implementation for environments without a full host filesystem (e.g., certain WASM configurations), allowing `sys.stdout` and `sys.stderr` to map directly to Rust's `std::io` [crates/vm/src/stdlib/sys.rs:91-102]().

```mermaid
graph LR
    subgraph "sys Module Implementation"
        SYS_MOD["crates/vm/src/stdlib/sys.rs"]
        SYS_ATTRS["#[pyattr] constants"]
        SYS_FUNCS["#[pyfunction] helpers"]
    end

    subgraph "Version Info"
        V_RS["crates/vm/src/version.rs"]
        HEX_VER["hexversion"]
        VER_INFO["version_info"]
    end

    SYS_MOD --> SYS_ATTRS
    SYS_MOD --> SYS_FUNCS
    V_RS --> HEX_VER
    V_RS --> VER_INFO
    
    SYS_ATTRS --> |provides| PLAT["sys.platform"]
    SYS_ATTRS --> |provides| ARCH["sys._multiarch"]
    VER_INFO --> |populates| SYS_ATTRS
```
**Sources:** [crates/vm/src/stdlib/sys.rs:34-232](), [crates/vm/src/version.rs]()

## Implementation of PyConfig

The `PyConfig` equivalent in RustPython is the `Settings` struct located in the `rustpython-vm` crate.

### Key Fields in Settings
| Field | Source | Role |
|:---|:---|:---|
| `bytes_warning` | `-b` / `-bb` | Controls conversion warnings between `str` and `bytes` [src/settings.rs:214](). |
| `optimize` | `-O` / `-OO` | Controls bytecode generation (e.g., stripping asserts) [src/settings.rs:234](). |
| `hash_seed` | `PYTHONHASHSEED` | Sets the seed for SipHash to ensure reproducible dict ordering [src/settings.rs:308-323](). |
| `int_max_str_digits` | `PYTHONINTMAXSTRDIGITS` | Limits integer string conversion to prevent DoS [src/settings.rs:249-259](). |
| `buffered_stdio` | `-u` | Disables buffering on stdout/stderr [src/settings.rs:247](). |

**Sources:** [src/settings.rs:212-325](), [crates/vm/src/vm/setting.rs]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Lib/codeop.py](Lib/codeop.py)
- [Lib/opcode.py](Lib/opcode.py)
- [Lib/test/exception_hierarchy.txt](Lib/test/exception_hierarchy.txt)
- [Lib/test/test_asyncgen.py](Lib/test/test_asyncgen.py)
- [Lib/test/test_baseexception.py](Lib/test/test_baseexception.py)
- [Lib/test/test_codeop.py](Lib/test/test_codeop.py)
- [Lib/test/test_coroutines.py](Lib/test/test_coroutines.py)
- [Lib/test/test_exceptions.py](Lib/test/test_exceptions.py)
- [Lib/test/test_generator_stop.py](Lib/test/test_generator_stop.py)
- [Lib/test/test_inspect/test_inspect.py](Lib/test/test_inspect/test_inspect.py)
- [Lib/test/test_module/__init__.py](Lib/test/test_module/__init__.py)
- [Lib/test/test_module/final_a.py](Lib/test/test_module/final_a.py)
- [Lib/test/test_module/final_b.py](Lib/test/test_module/final_b.py)
- [Lib/test/test_opcodes.py](Lib/test/test_opcodes.py)
- [Lib/test/test_py_compile.py](Lib/test/test_py_compile.py)
- [Lib/test/test_raise.py](Lib/test/test_raise.py)
- [Lib/test/test_strtod.py](Lib/test/test_strtod.py)
- [Lib/test/test_unittest/test_async_case.py](Lib/test/test_unittest/test_async_case.py)
- [Lib/test/test_yield_from.py](Lib/test/test_yield_from.py)
- [crates/stdlib/src/locale.rs](crates/stdlib/src/locale.rs)
- [crates/stdlib/src/mmap.rs](crates/stdlib/src/mmap.rs)
- [crates/stdlib/src/overlapped.rs](crates/stdlib/src/overlapped.rs)
- [crates/vm/src/builtins/asyncgenerator.rs](crates/vm/src/builtins/asyncgenerator.rs)
- [crates/vm/src/builtins/coroutine.rs](crates/vm/src/builtins/coroutine.rs)
- [crates/vm/src/builtins/generator.rs](crates/vm/src/builtins/generator.rs)
- [crates/vm/src/builtins/traceback.rs](crates/vm/src/builtins/traceback.rs)
- [crates/vm/src/coroutine.rs](crates/vm/src/coroutine.rs)
- [crates/vm/src/exception_group.rs](crates/vm/src/exception_group.rs)
- [crates/vm/src/exceptions.rs](crates/vm/src/exceptions.rs)
- [crates/vm/src/stdlib/_ctypes/base.rs](crates/vm/src/stdlib/_ctypes/base.rs)
- [crates/vm/src/stdlib/_ctypes/function.rs](crates/vm/src/stdlib/_ctypes/function.rs)
- [crates/vm/src/stdlib/_ctypes/pointer.rs](crates/vm/src/stdlib/_ctypes/pointer.rs)
- [crates/vm/src/stdlib/_ctypes/simple.rs](crates/vm/src/stdlib/_ctypes/simple.rs)
- [crates/vm/src/stdlib/_io.rs](crates/vm/src/stdlib/_io.rs)
- [crates/vm/src/stdlib/_signal.rs](crates/vm/src/stdlib/_signal.rs)
- [crates/vm/src/stdlib/_thread.rs](crates/vm/src/stdlib/_thread.rs)
- [crates/vm/src/stdlib/_winapi.rs](crates/vm/src/stdlib/_winapi.rs)
- [extra_tests/snippets/stdlib_threading.py](extra_tests/snippets/stdlib_threading.py)
- [scripts/compare_bytecode.py](scripts/compare_bytecode.py)
- [scripts/dis_dump.py](scripts/dis_dump.py)

</details>



## Purpose and Scope

This document describes RustPython's exception handling system, which implements Python's exception model including raising, catching, and propagating exceptions. It details the implementation of the exception hierarchy, the structure of exception objects, and the mechanics of error propagation within the Virtual Machine.

Key components discussed include:
- **`exceptions.rs`**: Core implementation of exception types and printing logic.
- **`exception_group.rs`**: Implementation of `ExceptionGroup` and `BaseExceptionGroup`.
- **`traceback.rs`**: Logic for capturing and formatting the execution stack.

---

## Exception Type Hierarchy

RustPython implements Python's complete exception hierarchy. In the Rust implementation, these are managed via the `Context` and `VirtualMachine` structures.

```mermaid
graph TD
    BaseException["PyBaseException"]
    
    BaseException --> SystemExit["SystemExit"]
    BaseException --> KeyboardInterrupt["KeyboardInterrupt"]
    BaseException --> GeneratorExit["GeneratorExit"]
    BaseException --> Exception["Exception"]
    BaseException --> BaseExceptionGroup["BaseExceptionGroup"]
    
    Exception --> StopIteration["StopIteration"]
    Exception --> ArithmeticError["ArithmeticError"]
    Exception --> ImportError["ImportError"]
    Exception --> LookupError["LookupError"]
    Exception --> OSError["OSError"]
    Exception --> SyntaxError["SyntaxError"]
    Exception --> TypeError["TypeError"]
    Exception --> ValueError["ValueError"]
    Exception --> ExceptionGroup["ExceptionGroup"]
    
    ArithmeticError --> ZeroDivisionError["ZeroDivisionError"]
    ArithmeticError --> OverflowError["OverflowError"]
    
    LookupError --> KeyError["KeyError"]
    LookupError --> IndexError["IndexError"]
    
    SyntaxError --> IndentationError["IndentationError"]
    IndentationError --> TabError["TabError"]

    subgraph Code_Entities [Crate Entities]
        PyBaseException["crates/vm/src/exceptions.rs: PyBaseException"]
        ExceptionGroup_rs["crates/vm/src/exception_group.rs: exception_group"]
    end
```
**Sources:** [crates/vm/src/exceptions.rs:42-47](), [crates/vm/src/exceptions.rs:149-151](), [Lib/test/test_exceptions.py:48-146]()

---

## Exception Object Structure

Exception objects in RustPython are represented by the `PyBaseException` struct. This struct holds the state necessary for Python's complex error reporting requirements, including chaining and tracebacks.

### Core Exception Fields

| Field | Type | Python Attribute | Description |
|-------|------|------------------|-------------|
| `args` | `PyRwLock<PyTupleRef>` | `args` | Arguments passed to the constructor. |
| `traceback` | `PyRwLock<Option<PyTracebackRef>>` | `__traceback__` | Linked list of stack frames. |
| `cause` | `PyRwLock<Option<PyBaseExceptionRef>>` | `__cause__` | Explicit cause from `raise ... from`. |
| `context` | `PyRwLock<Option<PyBaseExceptionRef>>` | `__context__` | Implicit context from nested exceptions. |
| `suppress_context` | `AtomicCell<bool>` | `__suppress_context__` | Whether to hide context in output. |

**Sources:** [crates/vm/src/exceptions.rs:26-33](), [crates/vm/src/exceptions.rs:137-142]()

---

## Exception Raising and Chaining

When an exception is raised, the VM handles the association of context and causes. RustPython's `VirtualMachine` provides methods to print and manage these chains recursively.

### Chaining Logic
RustPython follows the CPython logic for recursive exception printing. If an exception has a `__cause__`, it is prioritized over `__context__` unless `__suppress_context__` is set.

```mermaid
graph TD
    WriteExc["VirtualMachine::write_exception"]
    WriteRec["VirtualMachine::write_exception_recursive"]
    CheckCause{"Has __cause__?"}
    CheckContext{"Has __context__?"}
    PrintInner["VirtualMachine::write_exception_inner"]

    WriteExc --> WriteRec
    WriteRec --> CheckCause
    CheckCause -- Yes --> WriteRec
    CheckCause -- No --> CheckContext
    CheckContext -- Yes --> WriteRec
    CheckContext -- No --> PrintInner
    PrintInner --> Traceback["write_traceback_entry"]

    subgraph Code_Functions [VM Methods]
        WriteExc_fn["crates/vm/src/exceptions.rs: write_exception"]
        WriteRec_fn["crates/vm/src/exceptions.rs: write_exception_recursive"]
        PrintInner_fn["crates/vm/src/exceptions.rs: write_exception_inner"]
    end
```
**Sources:** [crates/vm/src/exceptions.rs:78-85](), [crates/vm/src/exceptions.rs:87-128]()

---

## Traceback Generation

Tracebacks are represented by the `PyTraceback` type. They are generated during the unwinding of the VM stack.

### Traceback Attributes
Tracebacks capture the state of the VM at the time of the exception:
- **`tb_frame`**: The `PyFrame` object where the error occurred.
- **`tb_lineno`**: Calculated from the frame's instruction pointer and the code object's line number table.
- **`tb_next`**: A reference to the next (outer) traceback entry.

**Sources:** [crates/vm/src/exceptions.rs:137-142](), [Lib/test/test_raise.py:220-240]()

---

## ExceptionGroup Implementation

`ExceptionGroup` (and `BaseExceptionGroup`) allows the VM to propagate multiple exceptions simultaneously. This is critical for asynchronous tasks and concurrent execution.

### Structure and Splitting
An `ExceptionGroup` contains a `message` and a `tuple` of `exceptions`. The implementation in `exception_group.rs` provides the logic for the `split()` and `subgroup()` methods used at the Python level.

| Functionality | Implementation Detail |
|---------------|-----------------------|
| **Nesting** | Groups can contain other groups, forming a tree. |
| **Validation** | `ExceptionGroup` validates that it does not contain system-exiting exceptions like `KeyboardInterrupt` unless it is a `BaseExceptionGroup`. |
| **Recursive Printing** | The VM flattens the group structure for human-readable output. |

**Sources:** [crates/vm/src/exception_group.rs:24-24](), [Lib/test/test_exception_group.py:138-201]()

---

## Specialized Error Handling

### Syntax Errors
`SyntaxError` handling in RustPython includes detailed source location tracking. The `write_syntaxerror` function in `exceptions.rs` handles the formatting of the source line and the "caret" (`^`) pointing to the error offset.

**Sources:** [crates/vm/src/exceptions.rs:176-192]()

### System Integration (I/O and OS Errors)
For `OSError`, RustPython maps Rust's `std::io::Error` to Python exception types. This includes handling `EINTR` (Interrupted system call) via the `trap_eintr` mechanism in the `_io` module, which allows the VM to check for signals and retry the operation.

**Sources:** [crates/vm/src/stdlib/_io.rs:167-183](), [crates/vm/src/stdlib/_winapi.rs:104-105]()

### Suggestions
RustPython implements "Did you mean?" suggestions for certain exceptions (like `NameError` or `AttributeError`) using the `offer_suggestions` utility.

**Sources:** [crates/vm/src/exceptions.rs:165-168]()

---

# Page: Scope and Symbol Tables

# Scope and Symbol Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_eof.py](Lib/test/test_eof.py)
- [Lib/test/test_generators.py](Lib/test/test_generators.py)
- [Lib/test/test_genericclass.py](Lib/test/test_genericclass.py)
- [Lib/test/test_genexps.py](Lib/test/test_genexps.py)
- [Lib/test/test_global.py](Lib/test/test_global.py)
- [Lib/test/test_grammar.py](Lib/test/test_grammar.py)
- [Lib/test/test_metaclass.py](Lib/test/test_metaclass.py)
- [Lib/test/test_named_expressions.py](Lib/test/test_named_expressions.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [Lib/test/test_positional_only_arg.py](Lib/test/test_positional_only_arg.py)
- [Lib/test/test_subclassinit.py](Lib/test/test_subclassinit.py)
- [Lib/test/test_syntax.py](Lib/test/test_syntax.py)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/common/src/cformat.rs](crates/common/src/cformat.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/compiler/src/lib.rs](crates/compiler/src/lib.rs)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)
- [crates/vm/src/vm/vm_new.rs](crates/vm/src/vm/vm_new.rs)

</details>



## Purpose and Scope

This document covers two related but distinct concepts in RustPython's implementation:

1. **Execution Scopes** (runtime): The namespace dictionaries (`globals` and `locals`) and the `LocalsPlus` structure used during code execution to store and retrieve variable values.
2. **Symbol Tables** (compile-time): The compiler's analysis of variable usage patterns to determine which scope category each name belongs to (local, global, cell, free).

For information about the compilation pipeline that produces bytecode, see [Code Generation and Bytecode](#6.2). For details on the VM's execution model, see [VM Architecture and Execution](#3.1).

---

## Overview: Two Phases of Name Management

RustPython handles variable names in two distinct phases:

### Compile-Time: Symbol Table Construction

The compiler analyzes the Abstract Syntax Tree (AST) to categorize every variable reference into a `SymbolTable`.

```mermaid
graph LR
    AST["ast::ModModule<br/>(from ruff_python_parser)"] --> STBuilder["SymbolTableBuilder<br/>crates/codegen/src/symboltable.rs"]
    STBuilder --> Analysis["Symbol Analysis<br/>- Local (ASSIGNED)<br/>- Global (GlobalExplicit/Implicit)<br/>- Cell (CO_FAST_CELL)<br/>- Free (CO_FAST_FREE)"]
    Analysis --> CodeGen["Compiler::compile<br/>crates/codegen/src/compile.rs"]
    CodeGen --> CodeObject["CodeObject<br/>varnames, cellvars,<br/>freevars, names"]
```

Sources: [crates/codegen/src/symboltable.rs:118-125](), [crates/codegen/src/compile.rs:154-156]()

### Run-Time: Scope Execution

The VM uses the compiled symbol information to manage namespaces during execution using `Frame` and `LocalsPlus`.

```mermaid
graph TB
    CodeObject["CodeObject<br/>with symbol metadata"] --> VM["VirtualMachine"]
    VM --> Frame["Frame<br/>crates/vm/src/frame.rs"]
    Frame --> LP["LocalsPlus<br/>fastlocals + stack"]
    Frame --> Scope["Scope<br/>crates/vm/src/scope.rs"]
    Scope --> Globals["globals: PyDictRef"]
    Scope --> Locals["locals: Option<PyDictRef>"]
    
    Frame --> Lookup["Name Resolution<br/>Instruction::LoadFast<br/>Instruction::LoadGlobal<br/>Instruction::LoadDeref"]
```

Sources: [crates/vm/src/frame.rs:133-140](), [crates/vm/src/frame.rs:33-33]()

---

## The Scope Structure (Runtime)

The `Scope` structure represents execution namespaces at runtime. It is defined in `crates/vm/src/scope.rs` and contains the dictionaries where variables are stored during execution.

### Key Components

| Field | Type | Purpose |
|-------|------|---------|
| `globals` | `PyDictRef` | The global namespace dictionary. |
| `locals` | `Option<PyDictRef>` | Local namespace (used in modules, classes, or `exec`). |
| `parent` | `Option<Scope>` | Reference to the enclosing scope (for closures). |

Sources: [crates/vm/src/frame.rs:33-33]()

### Scope Usage Patterns

RustPython manages scopes differently depending on the execution context:

- **Module Execution**: `globals` and `locals` typically point to the same `PyDict` (the module's `__dict__`).
- **Function Execution**: `globals` is the module's dictionary, while local variables are stored in the `LocalsPlus` "fast locals" array.
- **Class Definition**: A new `PyDict` is created for `locals` to collect class attributes.

Sources: [crates/vm/src/frame.rs:142-148](), [crates/codegen/src/symboltable.rs:143-153]()

---

## Symbol Table Analysis (Compile-Time)

The `SymbolTable` is built by `SymbolTableBuilder` before bytecode generation. It scans the AST to determine the scope of every name.

### Symbol Table Construction Flow

```mermaid
graph TB
    Parse["ruff_python_ast"] --> STBuilder["SymbolTableBuilder"]
    
    STBuilder --> ScanPhase["scan_statements / scan_expression<br/>- Track SymbolFlags<br/>- ASSIGNED, REFERENCED, GLOBAL"]
    
    ScanPhase --> AnalysisPhase["analyze_block<br/>- Resolve Unknown scopes<br/>- Propagate Free/Cell vars<br/>- PEP 649 Annotations"]
    
    AnalysisPhase --> SymbolTable["SymbolTable struct<br/>Per-scope metadata"]
    
    SymbolTable --> CodeGen["Compiler<br/>Emits Instruction::LoadFast vs LoadGlobal"]
```

Sources: [crates/codegen/src/symboltable.rs:118-134](), [crates/codegen/src/symboltable.rs:188-205]()

### Symbol Categories

The `SymbolScope` enum categorizes names:

| Category | Description | Storage |
|----------|-------------|---------|
| `Local` | Local to the current function. | `varnames` / Fast locals. |
| `GlobalExplicit` | Declared via `global` keyword. | `names` / Globals dict. |
| `GlobalImplicit` | Referenced but not defined locally. | `names` / Globals dict. |
| `Cell` | Local var used by a nested function. | `cellvars` / `PyCell`. |
| `Free` | Var from an enclosing function scope. | `freevars` / `PyCell`. |

Sources: [crates/codegen/src/symboltable.rs:178-185](), [crates/codegen/src/ir.rs:164-178]()

---

## Closure and Cell Handling

When a function references a variable from an enclosing scope, it is treated as a **closure**.

### Cell Variables vs Free Variables

- **Cell Variables**: Variables in the *outer* function that are "captured". They are marked with `SymbolFlags::CELL`.
- **Free Variables**: Variables in the *inner* function that "capture" a name from the outside.

### Implementation: `PyCell`

At runtime, these variables are wrapped in a `PyCell` object. This allows multiple function frames to share a reference to the same memory location, even after the outer function has returned.

```mermaid
graph TD
    subgraph "Outer Frame"
        OF_LP["LocalsPlus"] --> Cell["PyCell Object"]
    end
    subgraph "Inner Frame"
        IF_LP["LocalsPlus"] --> Cell
    end
    Cell --> Value["PyObjectRef"]
```

Sources: [crates/vm/src/frame.rs:16-16](), [crates/codegen/src/symboltable.rs:51-52]()

---

## LocalsPlus: The Fast Locals Array

In RustPython, function-level variables do not use a dictionary by default. Instead, they use `LocalsPlus`, which provides a unified, contiguous memory layout for:
1. **Fast Locals**: Function arguments and local variables.
2. **Cell Variables**: Variables captured by closures.
3. **Free Variables**: Variables captured from outer scopes.
4. **Evaluation Stack**: The VM's working stack for instructions.

### Memory Layout

```mermaid
graph LR
    LP["LocalsPlus Data"] --> FL["Fast Locals<br/>[0..nlocals]"]
    FL --> CV["Cell Vars<br/>[nlocals..nlocals+ncells]"]
    CV --> FV["Free Vars<br/>[... +nfrees]"]
    FV --> Stack["Evaluation Stack<br/>[nlocalsplus..capacity]"]
```

Sources: [crates/vm/src/frame.rs:123-140](), [crates/vm/src/frame.rs:162-174]()

---

## Name Resolution Bytecode

The compiler uses the `SymbolTable` to emit specific instructions for name access:

| Instruction | Context |
|-------------|---------|
| `LoadFast` | Access a `Local` variable in a function. |
| `LoadGlobal` | Access a `Global` variable (module or builtins). |
| `LoadDeref` | Access a `Cell` or `Free` variable (closures). |
| `LoadName` | Used in modules/classes where the scope is dynamic. |

Sources: [crates/compiler-core/src/bytecode/instruction.rs:91-107](), [crates/codegen/src/compile.rs:148-152]()

---

## Advanced Scoping Features

### PEP 649: Deferred Annotations
RustPython implements PEP 649, where annotations are compiled into a separate `__annotate__` function. This requires a specialized `Annotation` scope in the `SymbolTable` to resolve names as if they were in the parent scope.
Sources: [crates/codegen/src/symboltable.rs:151-153](), [crates/codegen/src/symboltable.rs:71-78]()

### PEP 709: Inlined Comprehensions
For performance, some comprehensions are inlined directly into the parent scope rather than creating a new implicit function. The `SymbolTable` tracks this via `comp_inlined`.
Sources: [crates/codegen/src/symboltable.rs:66-68]()

### Type Parameter Scopes (PEP 695)
Python 3.12+ type parameters (e.g., `def func[T](...)`) introduce a new scope level. RustPython handles this via `CompilerScope::TypeParams`.
Sources: [crates/codegen/src/symboltable.rs:150-150](), [crates/codegen/src/symboltable.rs:86-89]()

---

## Implementation Details: `ConstantPool` and `CodeUnit`

During compilation, the `CodeUnitMetadata` tracks the indices of names and constants:

- `names`: Global names, attribute names, and keyword names.
- `varnames`: Local variable names.
- `cellvars` / `freevars`: Names involved in closures.

These are eventually serialized into the `CodeObject`.

Sources: [crates/codegen/src/ir.rs:164-178](), [crates/codegen/src/ir.rs:64-66]()

---

# Page: Object System

# Object System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/vm/src/builtins/descriptor.rs](crates/vm/src/builtins/descriptor.rs)
- [crates/vm/src/builtins/function.rs](crates/vm/src/builtins/function.rs)
- [crates/vm/src/builtins/object.rs](crates/vm/src/builtins/object.rs)
- [crates/vm/src/builtins/type.rs](crates/vm/src/builtins/type.rs)
- [crates/vm/src/class.rs](crates/vm/src/class.rs)
- [crates/vm/src/gc_state.rs](crates/vm/src/gc_state.rs)
- [crates/vm/src/object/core.rs](crates/vm/src/object/core.rs)
- [crates/vm/src/object/traverse_object.rs](crates/vm/src/object/traverse_object.rs)
- [crates/vm/src/types/slot.rs](crates/vm/src/types/slot.rs)
- [crates/vm/src/types/slot_defs.rs](crates/vm/src/types/slot_defs.rs)

</details>



This page documents RustPython's implementation of Python's object model. The object system is the fundamental architecture that enables Python's dynamic typing, inheritance, and rich set of operators. This page explains how Python objects are represented in Rust, how the type system works, and how Python's various protocols (like numeric operations, sequences, and mappings) are implemented.

For information about specific built-in types, see their respective pages: [Numeric Types](#4.2), [Container Types](#4.3), and [String and Bytes Types](#4.4). For details on the underlying mechanics, see [Type System and Protocols](#4.1).

## Core Object Structure

At the heart of RustPython's implementation is the object system, which maps Python's dynamic object model to Rust's statically typed system. Every Python object is essentially a heap-allocated `PyObject` containing a type reference, optional extension data (like a dictionary), and a type-specific payload.

### Code Entity Space: Object Representation
The following diagram bridges the high-level Python concept of an "object" to the specific Rust structs and traits used in the `rustpython-vm` crate.

```mermaid
classDiagram
    class PyObject {
        <<struct>>
        +vtable: &'static PyObjVTable
        +typ: PyAtomicRef~PyType~
        +ext: Option~Box~PyObjExt~~
    }
    
    class PyObjVTable {
        <<struct>>
        +typeid: TypeId
        +dealloc: unsafe fn(*mut PyObject)
        +trace: Option~fn~
        +clear: Option~fn~
    }

    class PyPayload {
        <<trait>>
        +class(ctx: &Context) PyType
    }

    class PyInner_T_ {
        <<struct>>
        +ref_count: RefCount
        +vtable: &'static PyObjVTable
        +typ: PyAtomicRef~PyType~
        +payload: T
    }

    PyObject *-- PyObjVTable : uses for dispatch
    PyInner_T_ --|> PyObject : layout compatible
    PyInner_T_ ..> PyPayload : T implements
```

Sources: [crates/vm/src/object/core.rs:48-80](), [crates/vm/src/object/traverse_object.rs:14-47](), [crates/vm/src/builtins/object.rs:24-29]()

### Type System and MRO
The `PyType` struct represents Python classes. It stores the Method Resolution Order (MRO), base classes, and a collection of "slots" (function pointers) that define how the type behaves for various operations.

```mermaid
flowchart LR
    subgraph "Type Lookup"
        PyType["PyType Struct"] --> MRO["mro: PyRwLock<Vec<PyTypeRef>>"]
        PyType --> Slots["slots: PyTypeSlots"]
        PyType --> Attributes["attributes: PyRwLock<PyAttributes>"]
    end

    subgraph "Optimization"
        PyType --> Version["tp_version_tag: AtomicU32"]
        Version -.-> MCACHE["TYPE_CACHE (Global)"]
    end
```

RustPython implements a global method cache (`TYPE_CACHE`) to accelerate attribute lookups. It uses a lock-free SeqLock pattern keyed by the type's `tp_version_tag` and the interned attribute name.

Sources: [crates/vm/src/builtins/type.rs:45-56](), [crates/vm/src/builtins/type.rs:64-91](), [crates/vm/src/builtins/type.rs:181-184]()

## Memory Management and GC

RustPython uses a hybrid approach to memory management, combining reference counting with a generational garbage collector to handle circular references.

### Reference Counting and Trashcan
Every `PyObject` tracks its own reference count. To prevent stack overflows during the deallocation of deeply nested structures (like a very long list), RustPython implements a "trashcan" mechanism (`Py_TRASHCAN`) that defers nested deallocations once a depth limit is reached.

Sources: [crates/vm/src/object/core.rs:88-154](), [crates/vm/src/object/core.rs:158-167]()

### Generational Garbage Collection
The `GcState` manages three generations of objects. Objects are tracked via an intrusive doubly-linked list (`GcLink`).

- **Generation 0**: Young objects, collected most frequently.
- **Generation 1 & 2**: Older objects; survivors of collections are promoted to higher generations.
- **Permanent Generation**: Reserved for "frozen" objects that are never collected.

Sources: [crates/vm/src/gc_state.rs:139-162](), [crates/vm/src/gc_state.rs:180-200]()

## Object Protocols

Python's rich behavior is implemented via "slots" in the `PyTypeSlots` structure. These slots map to Rust traits that define how objects interact with various operators and built-in functions.

| Protocol | Rust Slot Structure | Purpose |
| :--- | :--- | :--- |
| **Number** | `PyNumberSlots` | Arithmetic (`+`, `-`), bitwise ops, and conversions. |
| **Sequence** | `PySequenceSlots` | Indexing, slicing, and length for ordered collections. |
| **Mapping** | `PyMappingSlots` | Key-based lookup and length for dictionaries. |
| **Buffer** | `as_buffer` | Raw memory access (used by `bytes`, `memoryview`). |

For details on how these are used, see [Type System and Protocols](#4.1).

Sources: [crates/vm/src/types/slot.rs:126-191](), [crates/vm/src/types/slot_defs.rs:71-168]()

## Core Data Types Overview

The object system provides the foundation for all Python types. Below is a high-level summary of the core types, which are explored in detail in their respective child pages.

### Numeric Types
Includes `int`, `float`, and `complex`. Integers use the `malachite-bigint` crate for arbitrary precision, while floats use standard IEEE 754 `f64`.
For details, see [Numeric Types](#4.2).

### Container Types
Includes `list`, `tuple`, `dict`, and `set`. These types implement the Sequence and Mapping protocols and are optimized for common Python usage patterns.
For details, see [Container Types](#4.3).

### String and Bytes Types
Includes `str` (Unicode), `bytes`, and `bytearray`. String handling uses `ICU4X` for Unicode-compliant operations and the buffer protocol for efficient byte access.
For details, see [String and Bytes Types](#4.4).

## Attribute and Method Dispatch

Attribute access (`obj.attr`) and method calls are resolved through the type's `getattro` and `setattro` slots.

```mermaid
flowchart TD
    A["getattr(obj, 'name')"] --> B{"Is 'name' in MRO?"}
    B -- "Yes (Data Descriptor)" --> C["Call __get__"]
    B -- "No / Not Data Descriptor" --> D{"Is 'name' in obj.__dict__?"}
    D -- "Yes" --> E["Return from dict"]
    D -- "No" --> F{"Is 'name' in MRO?"}
    F -- "Yes (Non-Data Descriptor)" --> G["Call __get__"]
    F -- "Yes (Regular Value)" --> H["Return value"]
    F -- "No" --> I["Raise AttributeError"]
```

RustPython uses `PyMethodDescriptor` and `PyMemberDef` to represent C-style methods and members attached to built-in types.

Sources: [crates/vm/src/builtins/descriptor.rs:34-42](), [crates/vm/src/builtins/descriptor.rs:193-199](), [crates/vm/src/builtins/object.rs:127-159]()

---

# Page: Type System and Protocols

# Type System and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_py_abc.py](Lib/_py_abc.py)
- [Lib/abc.py](Lib/abc.py)
- [Lib/test/support/testcase.py](Lib/test/support/testcase.py)
- [Lib/test/test_abc.py](Lib/test/test_abc.py)
- [Lib/test/test_decorators.py](Lib/test/test_decorators.py)
- [Lib/test/test_descr.py](Lib/test/test_descr.py)
- [Lib/test/test_dynamicclassattribute.py](Lib/test/test_dynamicclassattribute.py)
- [Lib/test/test_exception_group.py](Lib/test/test_exception_group.py)
- [Lib/test/test_genericalias.py](Lib/test/test_genericalias.py)
- [Lib/test/test_str.py](Lib/test/test_str.py)
- [Lib/test/test_super.py](Lib/test/test_super.py)
- [Lib/test/test_type_aliases.py](Lib/test/test_type_aliases.py)
- [Lib/test/test_type_annotations.py](Lib/test/test_type_annotations.py)
- [Lib/test/test_type_params.py](Lib/test/test_type_params.py)
- [Lib/test/test_typing.py](Lib/test/test_typing.py)
- [Lib/test/typinganndata/_typed_dict_helper.py](Lib/test/typinganndata/_typed_dict_helper.py)
- [Lib/test/typinganndata/ann_module695.py](Lib/test/typinganndata/ann_module695.py)
- [Lib/test/typinganndata/fwdref_module.py](Lib/test/typinganndata/fwdref_module.py)
- [Lib/test/typinganndata/partialexecution/__init__.py](Lib/test/typinganndata/partialexecution/__init__.py)
- [Lib/test/typinganndata/partialexecution/a.py](Lib/test/typinganndata/partialexecution/a.py)
- [Lib/test/typinganndata/partialexecution/b.py](Lib/test/typinganndata/partialexecution/b.py)
- [Lib/typing.py](Lib/typing.py)
- [crates/common/src/format.rs](crates/common/src/format.rs)
- [crates/derive-impl/src/from_args.rs](crates/derive-impl/src/from_args.rs)
- [crates/derive-impl/src/pyclass.rs](crates/derive-impl/src/pyclass.rs)
- [crates/derive-impl/src/pymodule.rs](crates/derive-impl/src/pymodule.rs)
- [crates/derive-impl/src/pytraverse.rs](crates/derive-impl/src/pytraverse.rs)
- [crates/derive-impl/src/util.rs](crates/derive-impl/src/util.rs)
- [crates/stdlib/src/_asyncio.rs](crates/stdlib/src/_asyncio.rs)
- [crates/vm/src/anystr.rs](crates/vm/src/anystr.rs)
- [crates/vm/src/builtins/builtin_func.rs](crates/vm/src/builtins/builtin_func.rs)
- [crates/vm/src/builtins/classmethod.rs](crates/vm/src/builtins/classmethod.rs)
- [crates/vm/src/builtins/descriptor.rs](crates/vm/src/builtins/descriptor.rs)
- [crates/vm/src/builtins/function.rs](crates/vm/src/builtins/function.rs)
- [crates/vm/src/builtins/genericalias.rs](crates/vm/src/builtins/genericalias.rs)
- [crates/vm/src/builtins/interpolation.rs](crates/vm/src/builtins/interpolation.rs)
- [crates/vm/src/builtins/mod.rs](crates/vm/src/builtins/mod.rs)
- [crates/vm/src/builtins/object.rs](crates/vm/src/builtins/object.rs)
- [crates/vm/src/builtins/property.rs](crates/vm/src/builtins/property.rs)
- [crates/vm/src/builtins/staticmethod.rs](crates/vm/src/builtins/staticmethod.rs)
- [crates/vm/src/builtins/str.rs](crates/vm/src/builtins/str.rs)
- [crates/vm/src/builtins/template.rs](crates/vm/src/builtins/template.rs)
- [crates/vm/src/builtins/type.rs](crates/vm/src/builtins/type.rs)
- [crates/vm/src/builtins/union.rs](crates/vm/src/builtins/union.rs)
- [crates/vm/src/bytes_inner.rs](crates/vm/src/bytes_inner.rs)
- [crates/vm/src/cformat.rs](crates/vm/src/cformat.rs)
- [crates/vm/src/class.rs](crates/vm/src/class.rs)
- [crates/vm/src/codecs.rs](crates/vm/src/codecs.rs)
- [crates/vm/src/format.rs](crates/vm/src/format.rs)
- [crates/vm/src/gc_state.rs](crates/vm/src/gc_state.rs)
- [crates/vm/src/object/core.rs](crates/vm/src/object/core.rs)
- [crates/vm/src/object/traverse_object.rs](crates/vm/src/object/traverse_object.rs)
- [crates/vm/src/protocol/object.rs](crates/vm/src/protocol/object.rs)
- [crates/vm/src/stdlib/_abc.rs](crates/vm/src/stdlib/_abc.rs)
- [crates/vm/src/stdlib/_types.rs](crates/vm/src/stdlib/_types.rs)
- [crates/vm/src/stdlib/mod.rs](crates/vm/src/stdlib/mod.rs)
- [crates/vm/src/stdlib/typevar.rs](crates/vm/src/stdlib/typevar.rs)
- [crates/vm/src/stdlib/winsound.rs](crates/vm/src/stdlib/winsound.rs)
- [crates/vm/src/types/slot.rs](crates/vm/src/types/slot.rs)
- [crates/vm/src/types/slot_defs.rs](crates/vm/src/types/slot_defs.rs)
- [crates/vm/src/types/zoo.rs](crates/vm/src/types/zoo.rs)
- [crates/vm/src/utils.rs](crates/vm/src/utils.rs)
- [crates/vm/src/warn.rs](crates/vm/src/warn.rs)
- [extra_tests/snippets/builtin_str.py](extra_tests/snippets/builtin_str.py)
- [extra_tests/snippets/builtin_str_encode.py](extra_tests/snippets/builtin_str_encode.py)
- [extra_tests/snippets/stdlib_abc.py](extra_tests/snippets/stdlib_abc.py)

</details>



This page explains the implementation of Python's type system, metaclasses, descriptors, and special method protocols in RustPython. It covers the internal representation of types (`PyType`), the method resolution order (MRO), caching mechanisms, and the derive macros that bridge Rust and Python.

## Core Type System Architecture

In RustPython, every Python object has a reference to a `PyType`. Types themselves are objects, and their behavior is defined by `PyTypeSlots`.

### PyType and PyTypeSlots

The `PyType` struct represents a Python class. It manages inheritance, attributes, and the "slots" that provide fast access to special methods (like `__add__` or `__call__`).

```mermaid
classDiagram
    class PyType {
        +Option~PyTypeRef~ base
        +PyRwLock~Vec~PyTypeRef~~ bases
        +PyRwLock~Vec~PyTypeRef~~ mro
        +PyTypeSlots slots
        +AtomicU32 tp_version_tag
        +Option~Pin~Box~HeapTypeExt~~ heaptype_ext
    }
    class PyTypeSlots {
        +str name
        +PyNumberSlots as_number
        +PySequenceSlots as_sequence
        +PyMappingSlots as_mapping
        +AtomicCell~Option~HashFunc~~ hash
        +AtomicCell~Option~GenericMethod~~ call
        +PyTypeFlags flags
    }
    PyType *-- PyTypeSlots
```

- **MRO (Method Resolution Order):** Calculated using the C3 linearization algorithm and stored in the `mro` field. [crates/vm/src/builtins/type.rs:49-49]()
- **Type Version Tag:** An atomic counter used for invalidating the global method cache. [crates/vm/src/builtins/type.rs:55-56]()
- **Slots:** Statically or dynamically populated function pointers that bypass dictionary lookups for performance. [crates/vm/src/types/slot.rs:126-191]()

Sources: [crates/vm/src/builtins/type.rs:45-56](), [crates/vm/src/types/slot.rs:126-191]()

## Method Cache (MCACHE)

RustPython implements a global, direct-mapped method cache to accelerate attribute lookups. It uses a lock-free `SeqLock` pattern to ensure high performance in multi-threaded environments.

```mermaid
sequenceDiagram
    participant VM as VirtualMachine
    participant Cache as TYPE_CACHE
    participant Type as PyType
    
    VM->>Cache: type_cache_hash(version, name)
    Cache-->>VM: Get TypeCacheEntry
    VM->>Cache: begin_read()
    Note over VM, Cache: Validate version and name pointer
    alt Cache Hit
        Cache-->>VM: Return borrowed PyObject pointer
    else Cache Miss
        VM->>Type: find_name_in_mro(name)
        Type-->>VM: Result
        VM->>Cache: begin_write()
        VM->>Cache: Update entry with version, name, value
        VM->>Cache: end_write()
    end
```

The cache is keyed by the XOR of the type's `tp_version_tag` and the pointer to the interned attribute name. [crates/vm/src/builtins/type.rs:181-185]()

Sources: [crates/vm/src/builtins/type.rs:64-91](), [crates/vm/src/builtins/type.rs:181-185]()

## Descriptors and Metaclasses

The descriptor protocol (`__get__`, `__set__`, `__delete__`) is the building block for properties, methods, and class methods.

### Descriptor Protocol Implementation
- **GetDescriptor:** Implemented by types that define `__get__`. [crates/vm/src/builtins/descriptor.rs:1-20]()
- **MemberDescriptor:** Used for attributes stored at fixed offsets in the object's memory layout (defined via `__slots__`). [crates/vm/src/builtins/descriptor.rs:242-255]()

### Metaclasses
Metaclasses are types whose instances are themselves types. In RustPython, `type` is its own metaclass. The `ABCMeta` (Abstract Base Classes) implementation in `Lib/abc.py` provides structural subtyping and virtual subclassing via `register()`. [Lib/abc.py:1-25]()

Sources: [crates/vm/src/builtins/descriptor.rs:242-255](), [Lib/abc.py:1-25]()

## Special Types: GenericAlias and UnionType

To support PEP 585 (Generic Aliases) and PEP 604 (Union Types), RustPython implements these as core types.

| Type | Purpose | Implementation |
| :--- | :--- | :--- |
| `GenericAlias` | Represents subscripted generics like `list[int]` | [crates/vm/src/builtins/genericalias.rs:1-20]() |
| `UnionType` | Represents `int | str` syntax | [crates/vm/src/builtins/union.rs:1-15]() |

Sources: [crates/vm/src/builtins/genericalias.rs:1-20](), [crates/vm/src/builtins/union.rs:1-15]()

## Derive Macros: Bridging Rust and Python

RustPython uses heavy procedural macros (`#[pyclass]`, `#[pymethod]`) to generate the glue code between Rust structs and Python objects.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Def["Define a Python Class in Rust"]
        Meth["Add a Python Method"]
    end

    subgraph "Code Entity Space (rustpython-derive)"
        ClassMacro["#[pyclass] macro"]
        MethodMacro["#[pymethod] macro"]
        ImplPyClass["impl_pyclass_impl()"]
        MethodNursery["MethodNursery"]
    end

    Def --> ClassMacro
    Meth --> MethodMacro
    ClassMacro --> ImplPyClass
    MethodMacro --> MethodNursery
    ImplPyClass --> |"Generates"| StaticType["impl StaticType for T"]
    ImplPyClass --> |"Generates"| Extension["__extend_py_class()"]
```

- **`#[pyclass]`:** Generates the `StaticType` trait implementation and `PyTypeSlots`. [crates/derive-impl/src/pyclass.rs:103-104]()
- **`#[pymethod]`:** Collects methods into a `MethodNursery` and generates `PyMethodDef` structures. [crates/derive-impl/src/pyclass.rs:171-171]()

Sources: [crates/derive-impl/src/pyclass.rs:103-171](), [crates/vm/src/class.rs:1-20]()

## Memory Management and GC

RustPython uses a combination of reference counting and a cyclic Garbage Collector (GC).

- **`PyObjectRef`:** A single-pointer width reference-counted pointer. It uses a custom vtable to avoid the overhead of standard Rust trait objects. [crates/vm/src/object/core.rs:48-80]()
- **GC Tracking:** Objects that can participate in cycles (like `list`, `dict`, `type`) are tracked by the GC. The `Traverse` trait allows the GC to visit all reachable objects. [crates/vm/src/object/core.rs:174-178]()
- **Trashcan Mechanism:** Prevents stack overflows during the deallocation of deeply nested structures by deferring deallocations once a depth limit is reached. [crates/vm/src/object/core.rs:88-154]()

Sources: [crates/vm/src/object/core.rs:48-154](), [crates/vm/src/gc_state.rs:1-30]()

## Protocols and Special Methods

Special method protocols are mapped to "slots" in the `PyTypeSlots` struct for efficiency.

| Protocol | Slot | Python Method |
| :--- | :--- | :--- |
| Number | `as_number` | `__add__`, `__sub__`, etc. |
| Sequence | `as_sequence` | `__getitem__`, `__len__` |
| Mapping | `as_mapping` | `__getitem__`, `__setitem__` |
| Callable | `call` | `__call__` |
| Iterator | `iter`, `iternext` | `__iter__`, `__next__` |

Sources: [crates/vm/src/types/slot.rs:138-161](), [crates/vm/src/protocol/object.rs:1-26]()

---

# Page: Numeric Types

# Numeric Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/statistics.py](Lib/statistics.py)
- [Lib/test/support/numbers.py](Lib/test/support/numbers.py)
- [Lib/test/test_ast/test_ast.py](Lib/test/test_ast/test_ast.py)
- [Lib/test/test_complex.py](Lib/test/test_complex.py)
- [Lib/test/test_decimal.py](Lib/test/test_decimal.py)
- [Lib/test/test_float.py](Lib/test/test_float.py)
- [Lib/test/test_int.py](Lib/test/test_int.py)
- [Lib/test/test_long.py](Lib/test/test_long.py)
- [Lib/test/test_range.py](Lib/test/test_range.py)
- [Lib/test/test_richcmp.py](Lib/test/test_richcmp.py)
- [Lib/test/test_statistics.py](Lib/test/test_statistics.py)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/float_ops.rs](crates/common/src/float_ops.rs)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/lock.rs](crates/common/src/lock.rs)
- [crates/common/src/lock/thread_mutex.rs](crates/common/src/lock/thread_mutex.rs)
- [crates/common/src/refcount.rs](crates/common/src/refcount.rs)
- [crates/common/src/static_cell.rs](crates/common/src/static_cell.rs)
- [crates/common/src/str.rs](crates/common/src/str.rs)
- [crates/compiler-core/src/frozen.rs](crates/compiler-core/src/frozen.rs)
- [crates/literal/src/complex.rs](crates/literal/src/complex.rs)
- [crates/literal/src/escape.rs](crates/literal/src/escape.rs)
- [crates/literal/src/lib.rs](crates/literal/src/lib.rs)
- [crates/sre_engine/src/lib.rs](crates/sre_engine/src/lib.rs)
- [crates/vm/src/builtins/complex.rs](crates/vm/src/builtins/complex.rs)
- [crates/vm/src/builtins/dict.rs](crates/vm/src/builtins/dict.rs)
- [crates/vm/src/builtins/float.rs](crates/vm/src/builtins/float.rs)
- [crates/vm/src/builtins/int.rs](crates/vm/src/builtins/int.rs)
- [crates/vm/src/builtins/list.rs](crates/vm/src/builtins/list.rs)
- [crates/vm/src/builtins/range.rs](crates/vm/src/builtins/range.rs)
- [crates/vm/src/builtins/tuple.rs](crates/vm/src/builtins/tuple.rs)
- [crates/vm/src/dict_inner.rs](crates/vm/src/dict_inner.rs)
- [crates/vm/src/stdlib/_ast.rs](crates/vm/src/stdlib/_ast.rs)
- [crates/vm/src/stdlib/_ast/expression.rs](crates/vm/src/stdlib/_ast/expression.rs)
- [crates/vm/src/stdlib/_ast/other.rs](crates/vm/src/stdlib/_ast/other.rs)
- [crates/vm/src/stdlib/_ast/parameter.rs](crates/vm/src/stdlib/_ast/parameter.rs)
- [crates/vm/src/stdlib/_ast/pattern.rs](crates/vm/src/stdlib/_ast/pattern.rs)
- [extra_tests/snippets/builtin_complex.py](extra_tests/snippets/builtin_complex.py)
- [extra_tests/snippets/builtin_divmod.py](extra_tests/snippets/builtin_divmod.py)
- [extra_tests/snippets/builtin_exit.py](extra_tests/snippets/builtin_exit.py)
- [extra_tests/snippets/builtin_float.py](extra_tests/snippets/builtin_float.py)
- [extra_tests/snippets/builtin_hash.py](extra_tests/snippets/builtin_hash.py)
- [extra_tests/snippets/builtin_int.py](extra_tests/snippets/builtin_int.py)
- [extra_tests/snippets/builtin_none.py](extra_tests/snippets/builtin_none.py)
- [extra_tests/snippets/builtin_pow.py](extra_tests/snippets/builtin_pow.py)
- [extra_tests/snippets/builtin_property.py](extra_tests/snippets/builtin_property.py)
- [extra_tests/snippets/builtin_round.py](extra_tests/snippets/builtin_round.py)
- [extra_tests/snippets/builtin_set.py](extra_tests/snippets/builtin_set.py)
- [extra_tests/snippets/builtin_str_subclass.py](extra_tests/snippets/builtin_str_subclass.py)

</details>



## Purpose and Scope

This page documents the implementation of Python's core numeric types in RustPython: `int`, `float`, `complex`, and `bool`. It covers their internal representation using Rust primitives and external crates like `malachite-bigint`, arithmetic operations, conversions between types, special values, and formatting behavior.

## Type Hierarchy and Architecture

RustPython implements numeric types as specialized payloads within the `PyObject` system. The `int` type uses arbitrary-precision arithmetic, while `float` and `complex` leverage standard IEEE 754 floating-point behavior.

```mermaid
graph TD
    subgraph "Code Entity Space"
        PyObject["PyObject (crates/vm/src/object.rs)"]
        PyInt["PyInt (crates/vm/src/builtins/int.rs)"]
        PyFloat["PyFloat (crates/vm/src/builtins/float.rs)"]
        PyComplex["PyComplex (crates/vm/src/builtins/complex.rs)"]
        PyBool["PyBool (crates/vm/src/builtins/int.rs)"]
        Malachite["malachite_bigint::BigInt"]
    end

    subgraph "Natural Language Space"
        IntType["Integer Type"]
        FloatType["Float Type"]
        ComplexType["Complex Type"]
        BigIntImpl["Arbitrary Precision"]
    end

    PyObject --> PyInt
    PyObject --> PyFloat
    PyObject --> PyComplex
    PyInt --> PyBool
    PyInt --> Malachite

    IntType --> PyInt
    FloatType --> PyFloat
    ComplexType --> PyComplex
    BigIntImpl --> Malachite
```

**Sources:** [crates/vm/src/builtins/int.rs:30-34](), [crates/vm/src/builtins/float.rs:25-29](), [crates/vm/src/builtins/complex.rs:1-50]()

## Integer Type (`int`)

RustPython's `int` type provides arbitrary-precision integer arithmetic via the `malachite-bigint` crate [crates/vm/src/builtins/int.rs:26-34]().

### Internal Representation and Memory Management

Integers are stored in the `PyInt` struct which wraps a `malachite_bigint::BigInt` [crates/vm/src/builtins/int.rs:32-34](). To optimize performance, RustPython utilizes a thread-local freelist for `PyInt` objects to reduce allocation overhead [crates/vm/src/builtins/int.rs:54-60]().

| Feature | Implementation | Source |
|-----------|--------|-------------|
| **Core Storage** | `malachite_bigint::BigInt` | [crates/vm/src/builtins/int.rs:33]() |
| **Freelist** | `INT_FREELIST` (Max 100) | [crates/vm/src/builtins/int.rs:55-59]() |
| **Small Int Cache** | Handled via `vm.ctx.new_int` | [crates/vm/src/builtins/int.rs:68]() |

### Integer Operations

Arithmetic operations are implemented through the `PyNumberMethods` protocol [crates/vm/src/builtins/int.rs:19]().

*   **Division**: True division (`/`) always returns a float and handles overflow if the result is too large [crates/vm/src/builtins/int.rs:231-245]().
*   **Power**: Uses `Pow::pow` for positive exponents. If the exponent is negative, it coerces operands to floats and performs floating-point exponentiation [crates/vm/src/builtins/int.rs:141-146]().
*   **Bitwise Shifts**: Left and right shifts check for negative counts and handle large shift values that might overflow a `usize` [crates/vm/src/builtins/int.rs:188-229]().

**Sources:** [crates/vm/src/builtins/int.rs:141-245](), [Lib/test/test_long.py:85-112]()

## Float Type (`float`)

The `float` type implements IEEE 754 double-precision (64-bit) floating-point numbers using Rust's `f64` primitive [crates/vm/src/builtins/float.rs:27-29]().

### IEEE 754 Special Values

RustPython handles standard IEEE 754 special values during construction and arithmetic:

```mermaid
graph LR
    StringInput["String Input"] --> FloatParser["float_from_string"]
    FloatParser --> Inf["inf / infinity"]
    FloatParser --> NaN["nan"]
    FloatParser --> SignedZero["-0.0 / 0.0"]

    subgraph "Operations (crates/common/src/float_ops.rs)"
        DivZero["ZeroDivisionError"]
        Overflow["OverflowError"]
    end

    Inf --> Operations
    NaN --> Operations
```

**Sources:** [crates/vm/src/builtins/float.rs:208-220](), [crates/vm/src/builtins/float.rs:122-155](), [crates/common/src/float_ops.rs:1-50]()

### Float Conversions

Floats can be constructed from strings, integers, or objects implementing `__float__` [crates/vm/src/builtins/float.rs:193-205](). When converting very large integers to floats, RustPython uses `bigint_to_finite_float` which may raise `OverflowError` if the magnitude is too great [crates/vm/src/builtins/int.rs:11-13]().

**Sources:** [crates/vm/src/builtins/float.rs:175-206](), [crates/vm/src/builtins/int.rs:231-245]()

## Complex Type (`complex`)

The `complex` type represents complex numbers using two `f64` values for the real and imaginary components [crates/vm/src/builtins/complex.rs]().

### Arithmetic and Recovery

Complex division in RustPython implements recovery of infinities to match CPython's behavior when the denominator is finite but the numerator contains infinities [Lib/test/test_complex.py:135-150]().

| Operation | Behavior | Source |
|-----------|----------|--------|
| `abs(z)` | Returns `f64` magnitude | [Lib/test/test_complex.py:78-85]() |
| `z.conjugate()` | Flips sign of `imag` | [Lib/test/test_complex.py:191-210]() |
| `z ** y` | Uses complex logarithms | [crates/vm/src/builtins/float.rs:161-164]() |

**Sources:** [Lib/test/test_complex.py:1-200](), [crates/vm/src/builtins/float.rs:157-173]()

## Boolean Type (`bool`)

The `bool` type is a specialized subclass of `int`. It is implemented such that `True` and `False` behave as integers `1` and `0` in arithmetic contexts but have distinct string representations [crates/vm/src/builtins/int.rs:30-100]().

## Type Conversion and Coercion

RustPython follows standard Python numeric coercion rules. In mixed arithmetic (e.g., `int + float`), the narrower type is promoted.

```mermaid
graph TD
    subgraph "Coercion Logic"
        TryOpFloat["to_op_float (float.rs:99)"]
        TryBigIntToF64["try_bigint_to_f64"]
    end

    ObjectA["Object A"] --> TryOpFloat
    ObjectB["Object B"] --> TryOpFloat

    TryOpFloat --> Result["Option<f64>"]
    Result --> Arithmetic["Standard f64 Ops"]
```

**Sources:** [crates/vm/src/builtins/float.rs:99-108](), [crates/vm/src/builtins/int.rs:142-145]()

## Formatting and Special Values

Formatting is handled through the `Representable` and `FormatSpec` logic. Integers support base-specific formatting (hex, oct, bin), while floats support precision and scientific notation [crates/vm/src/builtins/int.rs:8-13](), [crates/vm/src/builtins/float.rs:9-15]().

### Numeric Formatting Table

| Type | Presentation | Source |
|------|--------------|--------|
| `int` | `d`, `x`, `o`, `b` | [crates/vm/src/builtins/int.rs:9]() |
| `float` | `f`, `e`, `g`, `%` | [crates/vm/src/builtins/float.rs:9]() |
| `complex` | `(real+imagj)` | [Lib/test/test_complex.py:528-589]() |

**Sources:** [crates/vm/src/builtins/int.rs:1-40](), [crates/vm/src/builtins/float.rs:1-50](), [Lib/test/test_float.py:677-700]()

---

# Page: Container Types

# Container Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_pyio.py](Lib/_pyio.py)
- [Lib/collections/__init__.py](Lib/collections/__init__.py)
- [Lib/collections/_defaultdict.py](Lib/collections/_defaultdict.py)
- [Lib/io.py](Lib/io.py)
- [Lib/selectors.py](Lib/selectors.py)
- [Lib/test/list_tests.py](Lib/test/list_tests.py)
- [Lib/test/mapping_tests.py](Lib/test/mapping_tests.py)
- [Lib/test/seq_tests.py](Lib/test/seq_tests.py)
- [Lib/test/test_array.py](Lib/test/test_array.py)
- [Lib/test/test_bufio.py](Lib/test/test_bufio.py)
- [Lib/test/test_collections.py](Lib/test/test_collections.py)
- [Lib/test/test_defaultdict.py](Lib/test/test_defaultdict.py)
- [Lib/test/test_deque.py](Lib/test/test_deque.py)
- [Lib/test/test_dict.py](Lib/test/test_dict.py)
- [Lib/test/test_dictcomps.py](Lib/test/test_dictcomps.py)
- [Lib/test/test_enumerate.py](Lib/test/test_enumerate.py)
- [Lib/test/test_faulthandler.py](Lib/test/test_faulthandler.py)
- [Lib/test/test_io.py](Lib/test/test_io.py)
- [Lib/test/test_ioctl.py](Lib/test/test_ioctl.py)
- [Lib/test/test_isinstance.py](Lib/test/test_isinstance.py)
- [Lib/test/test_iter.py](Lib/test/test_iter.py)
- [Lib/test/test_iterlen.py](Lib/test/test_iterlen.py)
- [Lib/test/test_list.py](Lib/test/test_list.py)
- [Lib/test/test_listcomps.py](Lib/test/test_listcomps.py)
- [Lib/test/test_ordered_dict.py](Lib/test/test_ordered_dict.py)
- [Lib/test/test_selectors.py](Lib/test/test_selectors.py)
- [Lib/test/test_set.py](Lib/test/test_set.py)
- [Lib/test/test_setcomps.py](Lib/test/test_setcomps.py)
- [Lib/test/test_tuple.py](Lib/test/test_tuple.py)
- [Lib/test/test_userdict.py](Lib/test/test_userdict.py)
- [Lib/test/test_userlist.py](Lib/test/test_userlist.py)
- [Lib/test/test_xml_dom_minicompat.py](Lib/test/test_xml_dom_minicompat.py)
- [crates/stdlib/src/array.rs](crates/stdlib/src/array.rs)
- [crates/vm/src/builtins/bytearray.rs](crates/vm/src/builtins/bytearray.rs)
- [crates/vm/src/builtins/bytes.rs](crates/vm/src/builtins/bytes.rs)
- [crates/vm/src/builtins/complex.rs](crates/vm/src/builtins/complex.rs)
- [crates/vm/src/builtins/dict.rs](crates/vm/src/builtins/dict.rs)
- [crates/vm/src/builtins/float.rs](crates/vm/src/builtins/float.rs)
- [crates/vm/src/builtins/int.rs](crates/vm/src/builtins/int.rs)
- [crates/vm/src/builtins/list.rs](crates/vm/src/builtins/list.rs)
- [crates/vm/src/builtins/mappingproxy.rs](crates/vm/src/builtins/mappingproxy.rs)
- [crates/vm/src/builtins/memory.rs](crates/vm/src/builtins/memory.rs)
- [crates/vm/src/builtins/range.rs](crates/vm/src/builtins/range.rs)
- [crates/vm/src/builtins/set.rs](crates/vm/src/builtins/set.rs)
- [crates/vm/src/builtins/tuple.rs](crates/vm/src/builtins/tuple.rs)
- [crates/vm/src/dict_inner.rs](crates/vm/src/dict_inner.rs)
- [crates/vm/src/stdlib/_collections.rs](crates/vm/src/stdlib/_collections.rs)
- [extra_tests/snippets/builtin_pow.py](extra_tests/snippets/builtin_pow.py)

</details>



This document covers the implementation of Python's built-in container types in RustPython: `dict`, `list`, `tuple`, `set`, `frozenset`, `deque`, and `array`. Container types store collections of Python objects and provide access through indexing, iteration, or key-based lookup.

String types (`str`, `bytes`, `bytearray`) are documented in page 4.4.

## Container Type Overview

Container types in RustPython are organized by their protocol support. All containers implement `PyPayload` and are managed through `PyRef<T>`.

**Container Type Classification and Code Entities**

```mermaid
graph TD
    PyObject["PyPayload<br/>vm/src/object/payload.rs"] --> Sequence["Sequence Protocol"]
    PyObject --> Mapping["Mapping Protocol"] 
    PyObject --> Set["Set Protocol"]
    
    Sequence --> PyList["PyList<br/>vm/src/builtins/list.rs"]
    Sequence --> PyTuple["PyTuple<br/>vm/src/builtins/tuple.rs"]
    Sequence --> PyArray["PyArray<br/>crates/stdlib/src/array.rs"]
    Sequence --> PyDeque["PyDeque<br/>vm/src/stdlib/_collections.rs"]
    
    Mapping --> PyDict["PyDict<br/>vm/src/builtins/dict.rs"]
    
    Set --> PySet["PySet<br/>vm/src/builtins/set.rs"]
    Set --> PyFrozenSet["PyFrozenSet<br/>vm/src/builtins/set.rs"]
    
    PyList -.implements.-> AsSequence["AsSequence trait"]
    PyTuple -.implements.-> AsSequence
    PyDict -.implements.-> AsMapping["AsMapping trait"]
```

Sources:
- [crates/vm/src/builtins/dict.rs:38-42]()
- [crates/vm/src/builtins/list.rs:25-29]()
- [crates/vm/src/builtins/tuple.rs:24-27]()
- [crates/vm/src/builtins/set.rs:35-39]()
- [crates/vm/src/builtins/set.rs:77-81]()
- [crates/vm/src/stdlib/_collections.rs:30-36]()
- [crates/stdlib/src/array.rs:77-80]()

## Shared Traits and Protocols

Container types implement Rust traits to provide Python protocol support. The primary traits are `AsSequence`, `AsMapping`, and iterator traits.

**Protocol Implementation Map**

```mermaid
graph LR
    PyList["PyList"] -.-> AsSequence["AsSequence<br/>vm/src/protocol/mod.rs"]
    PyTuple["PyTuple"] -.-> AsSequence
    
    PyDict["PyDict"] -.-> AsMapping["AsMapping<br/>vm/src/protocol/mod.rs"]
    
    AsSequence --> sq_length["sq_length()"]
    AsSequence --> sq_concat["sq_concat()"]
    AsSequence --> sq_repeat["sq_repeat()"]
    AsSequence --> sq_item["sq_item()"]
    AsSequence --> sq_contains["sq_contains()"]
    
    AsMapping --> mp_length["mp_length()"]
    AsMapping --> mp_subscript["mp_subscript()"]
    AsMapping --> mp_ass_subscript["mp_ass_subscript()"]
    
    IterNext["IterNext trait<br/>vm/src/types.rs"] <-.- PyListIterator["PyListIterator"]
    IterNext <-.- PyDictKeyIterator["PyDictKeyIterator"]
    IterNext <-.- PySetIterator["PySetIterator"]
```

Sources:
- [crates/vm/src/builtins/list.rs:100-111]()
- [crates/vm/src/builtins/dict.rs:424-442]()
- [crates/vm/src/builtins/tuple.rs:179-224]()
- [crates/vm/src/protocol/mod.rs:22-25]()
- [crates/vm/src/types.rs:25-27]()

## Dictionaries

`PyDict` implements Python's dictionary type using the `dict_inner::Dict` hash table. The implementation uses separate arrays for indices and entries to optimize memory layout.

**PyDict Structure and Storage**

```mermaid
classDiagram
    class PyDict {
        -entries: DictContentType
        +new_ref(Context) PyRef
        +merge_object(other, vm) PyResult
        +keys_vec() Vec~PyObjectRef~
        +values_vec() Vec~PyObjectRef~
        +items_vec() Vec~(PyObjectRef, PyObjectRef)~
    }
    
    class DictContentType {
        <<type alias>>
        dict_inner::Dict
    }

    class dict_inner_Dict {
        -indices: PyRwLock~DictIndices~
        -entries: PyRwLock~Vec~Entry~~
        +insert(vm, key, value)
        +delete(vm, key)
        +get(vm, key)
    }
    
    class PyDictKeys {
        -dict: PyDictRef
        +__iter__()
        +__len__()
    }
    
    class PyDictValues {
        -dict: PyDictRef
        +__iter__()
        +__len__()
    }
    
    class PyDictItems {
        -dict: PyDictRef
        +__iter__()
        +__len__()
    }
    
    PyDict --> DictContentType
    DictContentType -.is.-> dict_inner_Dict
    PyDictKeys --> PyDict
    PyDictValues --> PyDict
    PyDictItems --> PyDict
```

### Dictionary Implementation Details

| Method | Implementation | File Location |
|--------|----------------|---------------|
| `__getitem__` | `mp_subscript` calls `inner_getitem_opt` | [crates/vm/src/builtins/dict.rs:424-442]() |
| `__setitem__` | `mp_ass_subscript` calls `inner_setitem` | [crates/vm/src/builtins/dict.rs:424-442]() |
| `update` | `merge_object` handles dicts and iterables | [crates/vm/src/builtins/dict.rs:147-188]() |
| `keys` | Returns `PyDictKeys` view | [crates/vm/src/builtins/dict.rs:730-749]() |
| `values` | Returns `PyDictValues` view | [crates/vm/src/builtins/dict.rs:730-749]() |
| `items` | Returns `PyDictItems` view | [crates/vm/src/builtins/dict.rs:730-749]() |

Dictionary views (`PyDictKeys`, `PyDictValues`, `PyDictItems`) maintain a reference to the original dictionary through `PyDictRef`. They detect dictionary modifications during iteration via version checking in `dict_inner::Dict` via `has_changed_size` checks [crates/vm/src/builtins/dict.rs:196-198]().

Sources:
- [crates/vm/src/builtins/dict.rs:38-42]()
- [crates/vm/src/builtins/dict.rs:130-144]()
- [crates/vm/src/builtins/dict.rs:147-188]()
- [crates/vm/src/builtins/dict.rs:424-442]()
- [crates/vm/src/builtins/dict.rs:730-749]()

## Lists

`PyList` implements mutable sequences using `PyRwLock<Vec<PyObjectRef>>`. The lock provides thread-safe read/write access to the underlying `Vec`.

**PyList Structure and Access Patterns**

```mermaid
classDiagram
    class PyList {
        -elements: PyRwLock~Vec~PyObjectRef~~
        +new_ref(elements, vm)
        +borrow_vec() PyMappedRwLockReadGuard
        +borrow_vec_mut() PyMappedRwLockWriteGuard
    }
    
    class PyListIterator {
        -internal: PyMutex~PositionIterInternal~PyListRef~~
        +next(vm) PyResult~PyIterReturn~
    }
    
    class PyListReverseIterator {
        -internal: PyMutex~PositionIterInternal~PyListRef~~
        +next(vm) PyResult~PyIterReturn~
    }
    
    PyList --> PyRwLock~Vec~PyObjectRef~~
    PyListIterator --> PyList
    PyListReverseIterator --> PyList
```

### List Method Implementation

| Method | Function | Implementation Details |
|--------|----------|------------------------|
| `append` | `list_append()` | Pushes to `Vec` via `borrow_vec_mut()` |
| `extend` | `list_extend()` | Iterates and pushes each element |
| `insert` | `list_insert()` | Uses `Vec::insert()` with bounds checking |
| `pop` | `list_pop()` | `Vec::pop()` or `Vec::remove()` for index |
| `sort` | `list_sort()` | Uses `sort_by()` with comparison function |

Lists implement the `AsSequence` trait at [crates/vm/src/builtins/list.rs:100-111]() providing sequence protocol methods like `sq_concat()`, `sq_repeat()`, and `sq_item()`.

Sources:
- [crates/vm/src/builtins/list.rs:25-29]()
- [crates/vm/src/builtins/list.rs:100-111]()
- [crates/vm/src/builtins/list.rs:516-563]()

## Tuples

`PyTuple` implements immutable sequences using `Box<[PyObjectRef]>`. No synchronization is needed since tuples cannot be modified after creation.

**PyTuple Structure and Optimizations**

```mermaid
classDiagram
    class PyTuple {
        -elements: Box~[PyObjectRef]~
        +new_ref(elements, Context) PyRef
        +as_slice() &[PyObjectRef]
        +fast_getitem(idx) Option~PyObjectRef~
    }
    
    class PyTupleIterator {
        -internal: PyMutex~PositionIterInternal~PyTupleRef~~
        +__next__(vm) PyIterReturn
    }
    
    class Context {
        +empty_tuple PyTupleRef
    }
    
    PyTuple --> Box~[PyObjectRef]~
    PyTupleIterator --> PyTuple
    Context -.singleton.-> PyTuple
```

### Tuple Optimizations

1. **Empty Tuple Singleton**: `PyTuple::new_ref()` returns `ctx.empty_tuple` when creating an empty tuple, avoiding allocations. Implemented at [crates/vm/src/builtins/tuple.rs:107-110]().
2. **Fast Indexing**: `fast_getitem()` provides bounds-checked access without additional allocations at [crates/vm/src/builtins/tuple.rs:177-196]().
3. **Hash Caching**: Tuple hashes are computed and can be cached since tuples are immutable.

Tuples implement `AsSequence` trait [crates/vm/src/builtins/tuple.rs:179-224]() but with immutable methods only (no assignment operations).

Sources:
- [crates/vm/src/builtins/tuple.rs:24-27]()
- [crates/vm/src/builtins/tuple.rs:107-110]()
- [crates/vm/src/builtins/tuple.rs:177-196]()
- [crates/vm/src/builtins/tuple.rs:412-449]()

## Sets and Frozensets

`PySet` and `PyFrozenSet` implement unordered collections of unique hashable objects. Both use `PySetInner` which wraps `dict_inner::Dict<()>` (a dictionary with unit values).

**Set Implementation and Shared Storage**

```mermaid
classDiagram
    class PySet {
        -inner: PySetInner
        +add(item, vm) PyResult
        +remove(item, vm) PyResult
    }
    
    class PyFrozenSet {
        -inner: PySetInner
        -hash: PyAtomic~PyHash~
        +__hash__(vm) PyHash
    }
    
    class PySetInner {
        -content: SetContentType
        +contains(key, vm) bool
    }
    
    class SetContentType {
        <<type alias>>
        dict_inner::Dict~()~
    }
    
    PySet --> PySetInner
    PyFrozenSet --> PySetInner
    PySetInner --> SetContentType
```

### Set Operations Implementation

| Operation | Method | Implementation |
|-----------|--------|----------------|
| Add element | `add()` | Inserts into `dict_inner::Dict` with unit value |
| Remove element | `remove()` | Deletes from dict, raises KeyError if missing |
| Discard | `discard()` | Deletes from dict, ignores if missing |

`PyFrozenSet` includes a `hash` field (`PyAtomic<PyHash>`) that caches the computed hash value. The hash is computed by combining element hashes [crates/vm/src/builtins/set.rs:169-320]().

Sources:
- [crates/vm/src/builtins/set.rs:35-39]()
- [crates/vm/src/builtins/set.rs:77-81]()
- [crates/vm/src/builtins/set.rs:169-320]()

## Deques

`PyDeque` implements double-ended queues in the `collections` module using `PyRwLock<VecDeque<PyObjectRef>>`.

**PyDeque Structure and Bounded Deques**

```mermaid
classDiagram
    class PyDeque {
        -deque: PyRwLock~VecDeque~PyObjectRef~~
        -maxlen: Option~usize~
        -state: AtomicCell~usize~
        +append(obj, vm)
        +pop(vm) PyResult
    }
    
    class PyDequeIterator {
        -state: usize
        -internal: PyMutex~PositionIterInternal~PyDequeRef~~
    }
    
    PyDeque --> VecDeque~PyObjectRef~
    PyDequeIterator --> PyDeque
```

The `state` field is an `AtomicCell<usize>` that increments on modifications, allowing iterators to detect concurrent modifications [crates/vm/src/stdlib/_collections.rs:215-316]().

Sources:
- [crates/vm/src/stdlib/_collections.rs:30-36]()
- [crates/vm/src/stdlib/_collections.rs:215-316]()

## Arrays

`PyArray` implements homogeneous arrays in the `array` module. Elements are stored as native types in `ArrayContentType`.

**PyArray Type Codes and Storage**

```mermaid
classDiagram
    class PyArray {
        -data: PyRwLock~ArrayContentType~
        -exports: AtomicUsize
        +typecode() char
        +itemsize() usize
    }
    
    class ArrayContentType {
        <<enum>>
        SignedInt1(Vec~i8~)
        UnsignedInt1(Vec~u8~)
        SignedInt2(Vec~i16~)
        ...
        Float8(Vec~f64~)
    }
    
    PyArray --> ArrayContentType
```

### Array Type Codes

| Type Code | Rust Type | Itemsize |
|-----------|-----------|----------|
| `'b'` | `i8` | 1 |
| `'B'` | `u8` | 1 |
| `'h'` | `i16` | 2 |
| `'i'` | `i32` | 4 |
| `'f'` | `f32` | 4 |
| `'d'` | `f64` | 8 |

The `exports` field tracks the number of active buffer exports. When non-zero, the array cannot be resized [crates/stdlib/src/array.rs:77-80]().

Sources:
- [crates/stdlib/src/array.rs:77-80]()
- [crates/stdlib/src/array.rs:83-266]()

## Memory Views and Buffer Protocol

`PyMemoryView` provides zero-copy access to objects implementing the buffer protocol.

**MemoryView and Buffer Protocol**

```mermaid
classDiagram
    class PyMemoryView {
        -buffer: ManuallyDrop~PyBuffer~
        -released: AtomicCell~bool~
        +release(vm) PyResult
    }
    
    class PyBuffer {
        -obj: PyObjectRef
        -desc: BufferDescriptor
        +get_bytes(vm) &[u8]
    }
    
    PyMemoryView --> PyBuffer
```

Sources:
- [crates/vm/src/builtins/memory.rs:40-59]()
- [crates/vm/src/builtins/memory.rs:194-225]()

## Container Iterators

Each container type provides one or more iterator types implementing `IterNext`.

**Container Iterator Types**

| Container | Iterator Type(s) | File Location |
|-----------|------------------|---------------|
| `PyList` | `PyListIterator` | [crates/vm/src/builtins/list.rs:516-563]() |
| `PyTuple` | `PyTupleIterator` | [crates/vm/src/builtins/tuple.rs:412-449]() |
| `PyDict` | `PyDictKeyIterator` | [crates/vm/src/builtins/dict.rs:730-966]() |
| `PySet` | `PySetIterator` | [crates/vm/src/builtins/set.rs:762-822]() |

Sources:
- [crates/vm/src/builtins/list.rs:516-563]()
- [crates/vm/src/builtins/tuple.rs:412-449]()
- [crates/vm/src/builtins/dict.rs:730-966]()
- [crates/vm/src/builtins/set.rs:762-822]()

## Memory Management and Thread Safety

Container types use synchronization primitives based on mutability.

| Container | Storage Type | Synchronization |
|-----------|-------------|-----------------|
| `PyList` | `PyRwLock<Vec<PyObjectRef>>` | Read-write lock |
| `PyTuple` | `Box<[PyObjectRef]>` | None |
| `PyDict` | `DictContentType` | Internal RwLocks |
| `PyDeque` | `PyRwLock<VecDeque<PyObjectRef>>` | Read-write lock |
| `PyArray` | `PyRwLock<ArrayContentType>` | Read-write lock |

Sources:
- [crates/vm/src/builtins/list.rs:25-29]()
- [crates/vm/src/builtins/tuple.rs:24-27]()
- [crates/vm/src/builtins/dict.rs:38-42]()
- [crates/vm/src/stdlib/_collections.rs:30-36]()
- [crates/stdlib/src/array.rs:77-80]()

---

# Page: String and Bytes Types

# String and Bytes Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_pycodecs.py](Lib/_pycodecs.py)
- [Lib/codecs.py](Lib/codecs.py)
- [Lib/encodings/__init__.py](Lib/encodings/__init__.py)
- [Lib/encodings/_win_cp_codecs.py](Lib/encodings/_win_cp_codecs.py)
- [Lib/encodings/aliases.py](Lib/encodings/aliases.py)
- [Lib/encodings/idna.py](Lib/encodings/idna.py)
- [Lib/encodings/palmos.py](Lib/encodings/palmos.py)
- [Lib/encodings/punycode.py](Lib/encodings/punycode.py)
- [Lib/encodings/undefined.py](Lib/encodings/undefined.py)
- [Lib/encodings/utf_16.py](Lib/encodings/utf_16.py)
- [Lib/encodings/utf_32.py](Lib/encodings/utf_32.py)
- [Lib/encodings/uu_codec.py](Lib/encodings/uu_codec.py)
- [Lib/test/string_tests.py](Lib/test/string_tests.py)
- [Lib/test/test_bigmem.py](Lib/test/test_bigmem.py)
- [Lib/test/test_bytes.py](Lib/test/test_bytes.py)
- [Lib/test/test_codeccallbacks.py](Lib/test/test_codeccallbacks.py)
- [Lib/test/test_codecs.py](Lib/test/test_codecs.py)
- [Lib/test/test_str.py](Lib/test/test_str.py)
- [Lib/test/test_unicode_file.py](Lib/test/test_unicode_file.py)
- [Lib/test/test_unicode_file_functions.py](Lib/test/test_unicode_file_functions.py)
- [Lib/test/test_unicode_identifiers.py](Lib/test/test_unicode_identifiers.py)
- [Lib/test/test_unicodedata.py](Lib/test/test_unicodedata.py)
- [Lib/test/test_userstring.py](Lib/test/test_userstring.py)
- [crates/common/src/format.rs](crates/common/src/format.rs)
- [crates/derive-impl/src/from_args.rs](crates/derive-impl/src/from_args.rs)
- [crates/derive-impl/src/pyclass.rs](crates/derive-impl/src/pyclass.rs)
- [crates/derive-impl/src/pymodule.rs](crates/derive-impl/src/pymodule.rs)
- [crates/derive-impl/src/pytraverse.rs](crates/derive-impl/src/pytraverse.rs)
- [crates/derive-impl/src/util.rs](crates/derive-impl/src/util.rs)
- [crates/stdlib/src/_asyncio.rs](crates/stdlib/src/_asyncio.rs)
- [crates/vm/src/anystr.rs](crates/vm/src/anystr.rs)
- [crates/vm/src/builtins/builtin_func.rs](crates/vm/src/builtins/builtin_func.rs)
- [crates/vm/src/builtins/interpolation.rs](crates/vm/src/builtins/interpolation.rs)
- [crates/vm/src/builtins/str.rs](crates/vm/src/builtins/str.rs)
- [crates/vm/src/builtins/template.rs](crates/vm/src/builtins/template.rs)
- [crates/vm/src/bytes_inner.rs](crates/vm/src/bytes_inner.rs)
- [crates/vm/src/cformat.rs](crates/vm/src/cformat.rs)
- [crates/vm/src/format.rs](crates/vm/src/format.rs)
- [crates/vm/src/protocol/object.rs](crates/vm/src/protocol/object.rs)
- [crates/vm/src/utils.rs](crates/vm/src/utils.rs)
- [crates/vm/src/warn.rs](crates/vm/src/warn.rs)
- [extra_tests/snippets/builtin_str.py](extra_tests/snippets/builtin_str.py)
- [extra_tests/snippets/builtin_str_encode.py](extra_tests/snippets/builtin_str_encode.py)

</details>



This document covers RustPython's implementation of string and bytes types: `str` (Unicode strings), `bytes` (immutable byte sequences), and `bytearray` (mutable byte sequences). These fundamental types handle text and binary data throughout the Python runtime, leveraging Rust's safety and performance characteristics.

## Overview

RustPython implements three core types for handling textual and binary data:

| Type | Mutability | Content | Primary Use Case |
|------|-----------|---------|------------------|
| `str` | Immutable | Unicode text (WTF-8 internally) | Text processing, identifiers, user strings |
| `bytes` | Immutable | Raw byte sequences (0-255) | Binary data, network protocols, file I/O |
| `bytearray` | Mutable | Raw byte sequences (0-255) | In-place binary data manipulation |

A significant implementation detail in RustPython is the use of **WTF-8** (Wobbly Transformation Format - 8-bit) for internal string storage. This allows the VM to handle potentially ill-formed UTF-16 sequences (surrogates) that can occur in Python strings while remaining compatible with Rust's UTF-8 requirements.

Sources: [crates/vm/src/builtins/str.rs:82-86](), [crates/vm/src/builtins/str.rs:137-142](), [Lib/test/string_tests.py:18-30]()

## Type Hierarchy and Data Flow

The following diagram bridges the high-level Python types to their internal Rust representations and the data flow between them.

```mermaid
graph TB
    subgraph "Python Object Space"
        PStr["str"]
        PBytes["bytes"]
        PByteArray["bytearray"]
    end

    subgraph "Rust Entity Space"
        PyStr["PyStr (struct)<br/>crates/vm/src/builtins/str.rs"]
        PyBytes["PyBytes (struct)<br/>crates/vm/src/builtins/bytes.rs"]
        PyByteArray["PyByteArray (struct)<br/>crates/vm/src/builtins/bytearray.rs"]
        StrData["StrData (enum)<br/>crates/vm/src/common/str.rs"]
    end

    PStr --- PyStr
    PBytes --- PyBytes
    PByteArray --- PyByteArray

    PyStr -->|"data field"| StrData
    StrData -->|"variants"| V1["Ascii(Box&lt;AsciiStr&gt;)"]
    StrData -->|"variants"| V2["Utf8(Box&lt;str&gt;)"]
    StrData -->|"variants"| V3["Wtf8(Box&lt;Wtf8&gt;)"]

    PyStr -->|"encode()"| PyBytes
    PyBytes -->|"decode()"| PyStr
    PyBytes -->|"copy"| PyByteArray
```

Sources: [crates/vm/src/builtins/str.rs:82-86](), [crates/vm/src/builtins/str.rs:211-218](), [crates/vm/src/builtins/str.rs:13-20]()

## Internal Representation and Unicode Handling

### The PyStr Type
`PyStr` is the backing implementation for Python's `str`. It utilizes `StrData` to optimize storage based on the string's content.

- **Optimization**: RustPython uses an internal `StrData` enum that can represent strings as pure ASCII, standard UTF-8, or WTF-8 for strings containing surrogates.
- **Hashing**: Hash values are computed lazily and cached in a `PyAtomic<hash::PyHash>` field to ensure thread-safe access without recomputation. [crates/vm/src/builtins/str.rs:83-86]()
- **Unicode Properties**: RustPython integrates with **ICU4X** (via `icu_properties` and `icu_casemap`) to implement Python's Unicode specifications for case folding, normalization, and character classification (e.g., `islower`, `isnumeric`). [crates/vm/src/builtins/str.rs:51-57]()

### ICU4X Integration
Character classification methods like `isalnum`, `isalpha`, and `isnumeric` delegate to ICU property providers.

```mermaid
graph LR
    subgraph "Python Call"
        Method["'あ'.isnumeric()"]
    end

    subgraph "VM Logic"
        Impl["builtins/str.rs"]
        ICU["icu_properties::props"]
    end

    Method --> Impl
    Impl -->|"Lookup Property"| ICU
    ICU -->|"Return"| Result["True"]
```

Sources: [crates/vm/src/builtins/str.rs:51-57](), [extra_tests/snippets/builtin_str.py:69-78](), [Lib/test/test_unicodedata.py:103-116]()

## Construction and Conversions

### String Construction
The `PyStr` type provides various `From` implementations to convert Rust types into Python strings.

| Source Type | Target | Logic |
|-------------|--------|-------|
| `String` | `PyStr` | Consumes Rust String, wraps in `StrData::Utf8` |
| `&str` | `PyStr` | Clones data into new `StrData` |
| `Wtf8Buf` | `PyStr` | Used for strings with potential surrogates |
| `char` | `PyStr` | Single character optimization |

Sources: [crates/vm/src/builtins/str.rs:175-197](), [crates/vm/src/builtins/str.rs:226-238]()

### Bytes and Bytearray
`PyBytes` and `PyByteArray` handle binary data. They are compatible with the **Buffer Protocol**, allowing other objects to access their memory directly.

```python
# Construction examples from tests
b = bytes(range(256))  # From iterable
ba = bytearray(b"abc") # From bytes
```

Sources: [Lib/test/test_bytes.py:84-91](), [Lib/test/test_bytes.py:152-157]()

## String Formatting

RustPython supports three formatting subsystems:

1.  **C-style (`%`)**: Implemented in `crates/vm/src/cformat.rs`. It parses format strings into `CFormatString` and applies them to objects. [crates/vm/src/builtins/str.rs:15]()
2.  **`.format()` / F-Strings**: Uses the `FormatSpec` and `FormatString` logic in `crates/common/src/format.rs`. This handles alignment, sign, grouping (commas/underscores), and precision. [crates/common/src/format.rs:220-230]()
3.  **Template Strings**: Implemented in `crates/vm/src/builtins/template.rs`.

### Formatting Mini-Language Implementation
The `FormatSpec` struct in `crates/common/src/format.rs` defines the parsed state of a format specification (e.g., `{:>10.2f}`).

| Field | Type | Description |
|-------|------|-------------|
| `fill` | `Option<CodePoint>` | Character used for padding |
| `align` | `FormatAlign` | Left, Right, Center, or AfterSign |
| `sign` | `FormatSign` | Plus, Minus, or Space |
| `precision` | `Option<usize>` | Floating point or string truncation precision |

Sources: [crates/common/src/format.rs:220-235](), [crates/common/src/format.rs:78-83]()

## Key Functions and Methods

### `str` Methods
- **`join`**: Concatenates an iterable of strings using the current string as a separator.
- **`split` / `rsplit`**: Breaks strings into lists based on a delimiter.
- **`encode`**: Converts `PyStr` to `PyBytes` using a codec.

### `bytes` Methods
- **`decode`**: Converts `PyBytes` to `PyStr`.
- **`hex`**: Returns a string of hexadecimal numbers.
- **`fromhex`**: Class method to create bytes from a hex string.

Sources: [crates/vm/src/builtins/str.rs:22-33](), [Lib/test/test_bytes.py:442-450](), [extra_tests/snippets/builtin_str.py:100-103]()

## Buffer Protocol and Memory Views

The buffer protocol allows types like `bytes` and `bytearray` to expose their raw memory to other components (like `socket` or `struct` modules) without copying.

```mermaid
graph TB
    subgraph "Buffer Provider"
        Bytes["PyBytes"]
        BArray["PyByteArray"]
    end

    subgraph "Buffer Consumer"
        MView["PyMemoryView"]
        Socket["_socket.send()"]
    end

    Bytes -->|"get_buffer"| MView
    BArray -->|"get_buffer"| MView
    MView -->|"raw access"| Socket
```

Sources: [crates/vm/src/protocol/object.rs:34-43](), [Lib/test/test_bytes.py:152-165]()

## Testing and Compliance

RustPython validates its string and bytes implementations against the CPython test suite:
- `Lib/test/test_str.py`: Comprehensive Unicode tests.
- `Lib/test/test_bytes.py`: Tests for `bytes` and `bytearray` behaviors, including edge cases for mutating iterables during construction.
- `Lib/test/test_unicodedata.py`: Validates that `unicodedata` matches expected Unicode database checksums.

Sources: [Lib/test/test_str.py:1-20](), [Lib/test/test_bytes.py:128-144](), [Lib/test/test_unicodedata.py:33-40]()

---

# Page: Standard Library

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

# Page: OS and I/O Modules

# OS and I/O Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Lib/signal.py](Lib/signal.py)
- [Lib/socket.py](Lib/socket.py)
- [Lib/socketserver.py](Lib/socketserver.py)
- [Lib/test/_test_eintr.py](Lib/test/_test_eintr.py)
- [Lib/test/_test_multiprocessing.py](Lib/test/_test_multiprocessing.py)
- [Lib/test/signalinterproctester.py](Lib/test/signalinterproctester.py)
- [Lib/test/test_context.py](Lib/test/test_context.py)
- [Lib/test/test_exception_hierarchy.py](Lib/test/test_exception_hierarchy.py)
- [Lib/test/test_file_eintr.py](Lib/test/test_file_eintr.py)
- [Lib/test/test_importlib/resources/test_resource.py](Lib/test/test_importlib/resources/test_resource.py)
- [Lib/test/test_multiprocessing_fork/test_processes.py](Lib/test/test_multiprocessing_fork/test_processes.py)
- [Lib/test/test_multiprocessing_fork/test_threads.py](Lib/test/test_multiprocessing_fork/test_threads.py)
- [Lib/test/test_multiprocessing_forkserver/test_processes.py](Lib/test/test_multiprocessing_forkserver/test_processes.py)
- [Lib/test/test_multiprocessing_forkserver/test_threads.py](Lib/test/test_multiprocessing_forkserver/test_threads.py)
- [Lib/test/test_multiprocessing_spawn/test_processes.py](Lib/test/test_multiprocessing_spawn/test_processes.py)
- [Lib/test/test_multiprocessing_spawn/test_threads.py](Lib/test/test_multiprocessing_spawn/test_threads.py)
- [Lib/test/test_os.py](Lib/test/test_os.py)
- [Lib/test/test_posix.py](Lib/test/test_posix.py)
- [Lib/test/test_signal.py](Lib/test/test_signal.py)
- [Lib/test/test_socket.py](Lib/test/test_socket.py)
- [Lib/test/test_socketserver.py](Lib/test/test_socketserver.py)
- [Lib/test/test_ssl.py](Lib/test/test_ssl.py)
- [crates/codegen/Cargo.toml](crates/codegen/Cargo.toml)
- [crates/codegen/src/lib.rs](crates/codegen/src/lib.rs)
- [crates/host_env/src/socket.rs](crates/host_env/src/socket.rs)
- [crates/stdlib/src/contextvars.rs](crates/stdlib/src/contextvars.rs)
- [crates/stdlib/src/faulthandler.rs](crates/stdlib/src/faulthandler.rs)
- [crates/stdlib/src/lib.rs](crates/stdlib/src/lib.rs)
- [crates/stdlib/src/locale.rs](crates/stdlib/src/locale.rs)
- [crates/stdlib/src/mmap.rs](crates/stdlib/src/mmap.rs)
- [crates/stdlib/src/multiprocessing.rs](crates/stdlib/src/multiprocessing.rs)
- [crates/stdlib/src/openssl.rs](crates/stdlib/src/openssl.rs)
- [crates/stdlib/src/openssl/cert.rs](crates/stdlib/src/openssl/cert.rs)
- [crates/stdlib/src/overlapped.rs](crates/stdlib/src/overlapped.rs)
- [crates/stdlib/src/socket.rs](crates/stdlib/src/socket.rs)
- [crates/stdlib/src/ssl.rs](crates/stdlib/src/ssl.rs)
- [crates/stdlib/src/ssl/cert.rs](crates/stdlib/src/ssl/cert.rs)
- [crates/stdlib/src/ssl/compat.rs](crates/stdlib/src/ssl/compat.rs)
- [crates/stdlib/src/ssl/error.rs](crates/stdlib/src/ssl/error.rs)
- [crates/stdlib/src/tkinter.rs](crates/stdlib/src/tkinter.rs)
- [crates/vm/src/builtins/function/jit.rs](crates/vm/src/builtins/function/jit.rs)
- [crates/vm/src/exception_group.rs](crates/vm/src/exception_group.rs)
- [crates/vm/src/exceptions.rs](crates/vm/src/exceptions.rs)
- [crates/vm/src/intern.rs](crates/vm/src/intern.rs)
- [crates/vm/src/signal.rs](crates/vm/src/signal.rs)
- [crates/vm/src/stdlib/_ctypes/base.rs](crates/vm/src/stdlib/_ctypes/base.rs)
- [crates/vm/src/stdlib/_ctypes/function.rs](crates/vm/src/stdlib/_ctypes/function.rs)
- [crates/vm/src/stdlib/_ctypes/pointer.rs](crates/vm/src/stdlib/_ctypes/pointer.rs)
- [crates/vm/src/stdlib/_ctypes/simple.rs](crates/vm/src/stdlib/_ctypes/simple.rs)
- [crates/vm/src/stdlib/_io.rs](crates/vm/src/stdlib/_io.rs)
- [crates/vm/src/stdlib/_signal.rs](crates/vm/src/stdlib/_signal.rs)
- [crates/vm/src/stdlib/_thread.rs](crates/vm/src/stdlib/_thread.rs)
- [crates/vm/src/stdlib/_winapi.rs](crates/vm/src/stdlib/_winapi.rs)
- [crates/vm/src/stdlib/nt.rs](crates/vm/src/stdlib/nt.rs)
- [crates/vm/src/stdlib/os.rs](crates/vm/src/stdlib/os.rs)
- [crates/vm/src/stdlib/posix.rs](crates/vm/src/stdlib/posix.rs)
- [crates/vm/src/stdlib/time.rs](crates/vm/src/stdlib/time.rs)
- [crates/vm/src/vm/interpreter.rs](crates/vm/src/vm/interpreter.rs)
- [crates/vm/src/vm/mod.rs](crates/vm/src/vm/mod.rs)
- [crates/vm/src/vm/thread.rs](crates/vm/src/vm/thread.rs)
- [extra_tests/snippets/stdlib_ssl_short_recv.py](extra_tests/snippets/stdlib_ssl_short_recv.py)
- [extra_tests/snippets/stdlib_threading.py](extra_tests/snippets/stdlib_threading.py)
- [extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py](extra_tests/snippets/stdlib_urllib_https_misaligned_recv.py)
- [src/interpreter.rs](src/interpreter.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page documents the implementation of operating system interfaces and input/output functionality in RustPython. It covers the `os`, `posix`, `nt`, `io`, `socket`, `ssl`, `subprocess`, `mmap`, and `signal` modules, explaining how RustPython bridges Python's standard library with the underlying host system.

## Architecture and POSIX Compliance

RustPython achieves POSIX compliance and cross-platform support by abstracting system calls through the `rustpython-host-env` crate and specialized stdlib modules. The implementation handles differences between Unix-like systems (via `posix.rs`) and Windows (via `nt.rs`).

### System Interface Layer

```mermaid
flowchart TD
    subgraph "Python Space"
        PY_OS["os module"]
        PY_IO["io module"]
        PY_SOCK["socket module"]
    end

    subgraph "RustPython VM (Implementation)"
        RS_OS["crates/vm/src/stdlib/os.rs"]
        RS_POSIX["crates/vm/src/stdlib/posix.rs"]
        RS_NT["crates/vm/src/stdlib/nt.rs"]
        RS_IO["crates/vm/src/stdlib/_io.rs"]
        RS_SOCK["crates/stdlib/src/socket.rs"]
    end

    subgraph "Host Abstraction"
        HOST_ENV["rustpython-host-env"]
        LIBC["libc (Unix)"]
        WINAPI["Win32 API (Windows)"]
    end

    PY_OS --> RS_OS
    RS_OS --> RS_POSIX
    RS_OS --> RS_NT
    RS_POSIX --> HOST_ENV
    RS_NT --> HOST_ENV
    HOST_ENV --> LIBC
    HOST_ENV --> WINAPI
    PY_IO --> RS_IO
    PY_SOCK --> RS_SOCK
```

Sources:
- [crates/vm/src/stdlib/os.rs:156-176]()
- [crates/vm/src/stdlib/posix.rs:7-17]()
- [crates/vm/src/stdlib/nt.rs:6-17]()
- [crates/stdlib/src/socket.rs:8-32]()

## OS and Platform Modules

The `os` module in RustPython is a wrapper around the `posix` or `nt` modules, depending on the host operating system [crates/vm/src/stdlib/os.rs:156-176]().

### Path Abstractions
RustPython uses `OsPath` and `OsPathOrFd` to handle the complexity of Python paths, which can be strings, bytes, or file descriptors [crates/vm/src/stdlib/os.rs:161-176](). The `PathConverter` handles the translation between Python objects and Rust's `std::path::PathBuf`.

### Fork Safety and Stop-The-World
For multi-threaded environments, RustPython implements a **Stop-The-World (STW)** mechanism to ensure safety during `os.fork()`. Before a fork occurs, the requesting thread stops all other Python threads to prevent them from holding internal locks during the cloning of the process address space [crates/vm/src/vm/mod.rs:139-174]().

| Component | Entity in Code | Role |
| :--- | :--- | :--- |
| STW State | `StopTheWorldState` | Manages synchronization flags and thread countdown [crates/vm/src/vm/mod.rs:142-174]() |
| Request Flag | `requested: AtomicBool` | Checked in the bytecode loop to pause execution [crates/vm/src/vm/mod.rs:144-144]() |
| Thread Count | `thread_countdown: AtomicI64` | Tracks threads that have successfully parked [crates/vm/src/vm/mod.rs:153-153]() |

Sources:
- [crates/vm/src/vm/mod.rs:139-174]()
- [crates/vm/src/stdlib/os.rs:161-176]()

## Socket and Network I/O

The `socket` module provides access to the BSD socket interface. It supports various address families including `AF_INET`, `AF_INET6`, and platform-specific families like `AF_UNIX` or `AF_CAN` (Linux) [crates/stdlib/src/socket.rs:87-111]().

### Socket Implementation
The core `PySocket` struct wraps a `socket2::Socket` and manages non-blocking I/O states and timeouts [crates/stdlib/src/socket.rs:42-55]().

```mermaid
sequenceDiagram
    participant PY as Python Code
    participant RS as crates/stdlib/src/socket.rs
    participant HOST as Host OS (socket2)

    PY->>RS: socket.socket(AF_INET, SOCK_STREAM)
    RS->>HOST: socket() syscall
    HOST-->>RS: File Descriptor / Handle
    RS-->>PY: PySocket Object

    PY->>RS: sock.send(data)
    RS->>RS: sock_wait(SockWaitKind::Write)
    RS->>HOST: send() syscall
    HOST-->>RS: Bytes sent
    RS-->>PY: count
```

Sources:
- [crates/stdlib/src/socket.rs:8-32]()
- [crates/stdlib/src/socket.rs:87-111]()
- [crates/stdlib/src/socket.rs:42-55]()

## SSL Backends: rustls vs OpenSSL

RustPython supports two SSL backends, selectable via Cargo features: `ssl-rustls` (pure Rust) and `ssl-openssl` (native bindings).

### rustls Backend
The `rustls` implementation provides a memory-safe TLS stack without C dependencies. It maps Python's `SSLContext` and `SSLSocket` to `rustls::ServerConfig`/`ClientConfig` and `rustls::Connection` [crates/stdlib/src/ssl.rs:3-12]().

- **Certificate Verification**: Uses `rustls-platform-verifier` for native root stores [crates/stdlib/src/ssl.rs:10-10]().
- **Compatibility**: Implements an OpenSSL-like API shim in `compat.rs` to satisfy Python's expectations [crates/stdlib/src/ssl.rs:22-23]().

### OpenSSL Backend
The `openssl` backend uses `openssl-sys` to bind to system libraries. This is required for legacy protocol support (e.g., SSLv3) or specific cryptographic engines not supported by rustls [crates/stdlib/src/openssl.rs:88-95]().

Sources:
- [crates/stdlib/src/ssl.rs:3-12]()
- [crates/stdlib/src/ssl.rs:97-101]()
- [crates/stdlib/src/openssl.rs:49-55]()
- [crates/stdlib/src/openssl.rs:88-95]()

## Signals and Interrupts

Signal handling is integrated into the VM's execution loop. When a signal is received by the host process, RustPython captures it and schedules the execution of the corresponding Python signal handler [crates/vm/src/vm/mod.rs:85-86]().

- **Signal Registry**: `signal_handlers` stores `PyObjectRef` callbacks for each signal number [crates/vm/src/vm/mod.rs:85-85]().
- **Execution**: The VM checks `signal_rx` during the instruction loop. If a signal is pending, it executes the registered Python function [crates/vm/src/vm/mod.rs:86-86]().

Sources:
- [crates/vm/src/vm/mod.rs:85-86]()
- [crates/vm/src/signal.rs]()

## Memory-Mapped Files (mmap)

The `mmap` module allows memory-mapping files into the process address space.
- **Implementation**: Uses the `memmap2` crate for cross-platform mapping.
- **Buffer Protocol**: `PyMmap` implements the Python buffer protocol, allowing it to be used where `bytes` or `bytearray` are expected [crates/stdlib/src/mmap.rs]().

Sources:
- [crates/stdlib/src/mmap.rs]()

## Subprocess and I/O Streams

The `subprocess` module leverages the OS-level primitives for process creation (`fork`/`exec` on POSIX, `CreateProcess` on Windows).

### I/O Redirection
RustPython handles pipe creation and file descriptor redirection. The `io` module provides the underlying `FileIO`, `BufferedReader`, and `TextIOWrapper` classes used to wrap these pipes for Python-level access [crates/vm/src/stdlib/_io.rs]().

Sources:
- [crates/vm/src/stdlib/_io.rs]()
- [crates/vm/src/stdlib/os.rs:182-192]()

---

# Page: Collections and Iterators

# Collections and Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/collections/__init__.py](Lib/collections/__init__.py)
- [Lib/collections/_defaultdict.py](Lib/collections/_defaultdict.py)
- [Lib/selectors.py](Lib/selectors.py)
- [Lib/test/list_tests.py](Lib/test/list_tests.py)
- [Lib/test/mapping_tests.py](Lib/test/mapping_tests.py)
- [Lib/test/seq_tests.py](Lib/test/seq_tests.py)
- [Lib/test/test_collections.py](Lib/test/test_collections.py)
- [Lib/test/test_defaultdict.py](Lib/test/test_defaultdict.py)
- [Lib/test/test_deque.py](Lib/test/test_deque.py)
- [Lib/test/test_dict.py](Lib/test/test_dict.py)
- [Lib/test/test_dictcomps.py](Lib/test/test_dictcomps.py)
- [Lib/test/test_enumerate.py](Lib/test/test_enumerate.py)
- [Lib/test/test_faulthandler.py](Lib/test/test_faulthandler.py)
- [Lib/test/test_ioctl.py](Lib/test/test_ioctl.py)
- [Lib/test/test_isinstance.py](Lib/test/test_isinstance.py)
- [Lib/test/test_iter.py](Lib/test/test_iter.py)
- [Lib/test/test_iterlen.py](Lib/test/test_iterlen.py)
- [Lib/test/test_itertools.py](Lib/test/test_itertools.py)
- [Lib/test/test_list.py](Lib/test/test_list.py)
- [Lib/test/test_listcomps.py](Lib/test/test_listcomps.py)
- [Lib/test/test_ordered_dict.py](Lib/test/test_ordered_dict.py)
- [Lib/test/test_selectors.py](Lib/test/test_selectors.py)
- [Lib/test/test_set.py](Lib/test/test_set.py)
- [Lib/test/test_setcomps.py](Lib/test/test_setcomps.py)
- [Lib/test/test_tuple.py](Lib/test/test_tuple.py)
- [Lib/test/test_userdict.py](Lib/test/test_userdict.py)
- [Lib/test/test_userlist.py](Lib/test/test_userlist.py)
- [Lib/test/test_xml_dom_minicompat.py](Lib/test/test_xml_dom_minicompat.py)
- [crates/vm/src/stdlib/_collections.rs](crates/vm/src/stdlib/_collections.rs)
- [extra_tests/snippets/builtin_list.py](extra_tests/snippets/builtin_list.py)
- [extra_tests/snippets/stdlib_io_bytesio.py](extra_tests/snippets/stdlib_io_bytesio.py)
- [extra_tests/snippets/stdlib_itertools.py](extra_tests/snippets/stdlib_itertools.py)
- [extra_tests/snippets/stdlib_os.py](extra_tests/snippets/stdlib_os.py)
- [extra_tests/snippets/stdlib_sys.py](extra_tests/snippets/stdlib_sys.py)

</details>



This page documents how RustPython implements Python's collection types and iterator-related functionality. It covers the implementation of the `collections` module (specifically `deque`), the iterator protocol, the `itertools` module, and the `selectors` module. For information about the core container types (lists, tuples, dictionaries, sets), see [Container Types (4.3)](/4.3).

## Overview

Collections and iterators form a core part of Python's functionality, allowing for efficient storage, retrieval, and traversal of data. RustPython implements these features by mapping Python's semantics to Rust's type system and memory model.

### Data Flow and Architecture

The following diagram maps high-level Python concepts to their specific implementations within the RustPython codebase.

**Natural Language to Code Entity Map**

```mermaid
graph TD
    subgraph "Python Language Space"
        P_Deque["collections.deque"]
        P_Iter["Iterator Protocol"]
        P_Itertools["itertools module"]
        P_Selectors["selectors module"]
    end
    
    subgraph "RustPython Code Entity Space"
        C_PyDeque["PyDeque struct"]
        C_IterNext["IterNext trait"]
        C_Itertools["PyItertools... structs"]
        C_Selectors["_selectors.rs"]
    end
    
    P_Deque -- "Implemented by" --> C_PyDeque
    P_Iter -- "Defined by" --> C_IterNext
    P_Itertools -- "Collection of" --> C_Itertools
    P_Selectors -- "Wrapped in" --> C_Selectors
    
    style C_PyDeque stroke-dasharray: 5 5
    style C_IterNext stroke-dasharray: 5 5
```

Sources:
- [crates/vm/src/stdlib/_collections.rs:29-36]()
- [crates/vm/src/stdlib/itertools.rs:34-40]()
- [Lib/selectors.py:1-10]()

## Collections Module Implementation

The `collections` module provides specialized container datatypes. While many are implemented in pure Python (like `OrderedDict` and `defaultdict`), the performance-critical `deque` is implemented in Rust.

### Deque

The `collections.deque` type is implemented as a double-ended queue using Rust's `VecDeque`. It supports thread-safe operations and optional maximum lengths.

**Deque Structure and Iteration**

```mermaid
classDiagram
    class PyDeque {
        +deque: PyRwLock~VecDeque~PyObjectRef~~
        +maxlen: Option~usize~
        +state: AtomicCell~usize~
        +append(obj, vm)
        +appendleft(obj, vm)
        +pop(vm)
        +popleft(vm)
        +rotate(n, vm)
    }
    
    class PyDequeIterator {
        +deque: PyRef~PyDeque~
        +state: usize
        +internal: PyMutex~PositionIterInternal~
        +__next__(vm)
    }
    
    PyDeque "1" --> "*" PyDequeIterator : creates
```

- **Thread Safety**: The underlying `VecDeque` is wrapped in a `PyRwLock` to allow concurrent access within the VM [crates/vm/src/stdlib/_collections.rs:30]().
- **Mutation Detection**: A `state` field (an `AtomicCell<usize>`) is incremented on every mutation. Iterators store this state and raise a `RuntimeError` if the deque is modified during iteration [crates/vm/src/stdlib/_collections.rs:32]().
- **Maximum Length**: If `maxlen` is set, `append` operations automatically call `popleft` (or vice versa) to maintain the limit [crates/vm/src/stdlib/_collections.rs:70-87]().

Sources:
- [crates/vm/src/stdlib/_collections.rs:29-36]()
- [crates/vm/src/stdlib/_collections.rs:70-87]()
- [crates/vm/src/stdlib/_collections.rs:584-661]()
- [Lib/test/test_deque.py:51-73]()

## Iterator Protocol Implementation

RustPython implements the Python iterator protocol (`__iter__` and `__next__`) using Rust traits.

- **`IterNext` Trait**: Defines the `next` method which returns a `PyResult<PyIterReturn>`. `PyIterReturn` is an enum that can be `Return(obj)` or `StopIteration` [crates/vm/src/stdlib/_collections.rs:645-661]().
- **Idempotency**: The VM ensures that `iter(iterator)` returns the iterator itself, satisfying Python's requirement [Lib/test/test_iter.py:156-161]().

### List and Tuple Iterators
Lists and tuples use specialized iterator objects. For example, `PyListIterator` tracks the current index and the original list reference. If the list is resized during iteration, the iterator remains safe but may skip or repeat elements as per CPython behavior [Lib/test/test_list.py:146-157]().

Sources:
- [Lib/test/test_iter.py:31-43]()
- [Lib/test/test_list.py:146-157]()
- [crates/vm/src/stdlib/_collections.rs:645-661]()

## Itertools Module

The `itertools` module contains functions that create iterators for efficient looping. In RustPython, these are implemented as Rust structs that wrap source iterators.

| Class | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `PyItertoolsChain` | Combines multiple iterables | Maintains an "active" iterator and a queue of "source" iterables [itertools.rs:34](). |
| `PyItertoolsCycle` | Repeats an iterable indefinitely | Saves elements in a internal `Vec` during the first pass [itertools.rs:307](). |
| `PyItertoolsGroupBy` | Groups adjacent items by key | Uses a shared `GroupByState` between the main iterator and sub-iterators [itertools.rs:665](). |
| `PyItertoolsIslice` | Slices an iterator | Skips `start` elements and stops at `stop` without consuming the whole source [itertools.rs:857](). |

**itertools.chain Implementation Logic**

```mermaid
graph TD
    A["PyItertoolsChain::next()"] --> B{"Active Iterator?"}
    B -- "Yes" --> C["Call next() on active"]
    C -- "StopIteration" --> D["Clear active"]
    C -- "Value" --> E["Return Value"]
    D --> F{"More sources?"}
    B -- "No" --> F
    F -- "Yes" --> G["Get next source, make active"]
    G --> A
    F -- "No" --> H["Return StopIteration"]
```

Sources:
- [crates/vm/src/stdlib/itertools.rs:34-40]()
- [crates/vm/src/stdlib/itertools.rs:307-310]()
- [crates/vm/src/stdlib/itertools.rs:665-690]()
- [crates/vm/src/stdlib/itertools.rs:857-864]()

## Selectors and IO Multiplexing

The `selectors` module (based on the `select` module) provides high-level I/O multiplexing.

- **`BaseSelector`**: An abstract base class defined in Python [Lib/selectors.py:1-10]().
- **Implementation**: RustPython maps this to platform-specific syscalls. On POSIX, it uses `select.poll` or `select.select`.
- **`SelectorKey`**: A `namedtuple` used to associate a file object with its events and data [Lib/selectors.py:1-10]().

Sources:
- [Lib/selectors.py:1-10]()
- [Lib/test/test_selectors.py:1-15]()

## Comprehensions

Comprehensions (list, set, dict) are transformed by the compiler into specialized iterator loops.

1. **List Comprehensions**: The compiler generates a new scope (function-like) where a list is created, elements are appended in a loop, and the list is returned [Lib/test/test_listcomps.py:1-10]().
2. **Generator Expressions**: Similar to comprehensions but return a `generator` object that yields values lazily [Lib/test/test_iter.py:178-181]().

Sources:
- [Lib/test/test_listcomps.py:1-10]()
- [Lib/test/test_iter.py:178-181]()
- [Lib/test/test_dictcomps.py:1-5]()

---

# Page: Math and Numeric Modules

# Math and Numeric Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/statistics.py](Lib/statistics.py)
- [Lib/test/mathdata/cmath_testcases.txt](Lib/test/mathdata/cmath_testcases.txt)
- [Lib/test/mathdata/ieee754.txt](Lib/test/mathdata/ieee754.txt)
- [Lib/test/mathdata/math_testcases.txt](Lib/test/mathdata/math_testcases.txt)
- [Lib/test/support/numbers.py](Lib/test/support/numbers.py)
- [Lib/test/test_class.py](Lib/test/test_class.py)
- [Lib/test/test_cmath.py](Lib/test/test_cmath.py)
- [Lib/test/test_complex.py](Lib/test/test_complex.py)
- [Lib/test/test_decimal.py](Lib/test/test_decimal.py)
- [Lib/test/test_float.py](Lib/test/test_float.py)
- [Lib/test/test_hash.py](Lib/test/test_hash.py)
- [Lib/test/test_import/__init__.py](Lib/test/test_import/__init__.py)
- [Lib/test/test_math.py](Lib/test/test_math.py)
- [Lib/test/test_memoryview.py](Lib/test/test_memoryview.py)
- [Lib/test/test_pep646_syntax.py](Lib/test/test_pep646_syntax.py)
- [Lib/test/test_pkg.py](Lib/test/test_pkg.py)
- [Lib/test/test_range.py](Lib/test/test_range.py)
- [Lib/test/test_richcmp.py](Lib/test/test_richcmp.py)
- [Lib/test/test_sort.py](Lib/test/test_sort.py)
- [Lib/test/test_statistics.py](Lib/test/test_statistics.py)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/float_ops.rs](crates/common/src/float_ops.rs)
- [crates/common/src/lib.rs](crates/common/src/lib.rs)
- [crates/common/src/lock.rs](crates/common/src/lock.rs)
- [crates/common/src/lock/cell_lock.rs](crates/common/src/lock/cell_lock.rs)
- [crates/common/src/lock/thread_mutex.rs](crates/common/src/lock/thread_mutex.rs)
- [crates/common/src/refcount.rs](crates/common/src/refcount.rs)
- [crates/common/src/static_cell.rs](crates/common/src/static_cell.rs)
- [crates/common/src/str.rs](crates/common/src/str.rs)
- [crates/stdlib/build.rs](crates/stdlib/build.rs)
- [crates/stdlib/src/bisect.rs](crates/stdlib/src/bisect.rs)
- [crates/stdlib/src/cmath.rs](crates/stdlib/src/cmath.rs)
- [crates/stdlib/src/math.rs](crates/stdlib/src/math.rs)
- [crates/stdlib/src/statistics.rs](crates/stdlib/src/statistics.rs)
- [crates/vm/src/function/number.rs](crates/vm/src/function/number.rs)
- [crates/vm/src/function/protocol.rs](crates/vm/src/function/protocol.rs)
- [extra_tests/snippets/builtin_divmod.py](extra_tests/snippets/builtin_divmod.py)
- [extra_tests/snippets/builtin_round.py](extra_tests/snippets/builtin_round.py)

</details>



This page documents the implementation of Python's mathematical and statistical modules in RustPython: `math`, `cmath`, `statistics`, `decimal`, `fractions`, and `random`. It covers mathematical functions, constants, numeric operations, high-precision algorithms, and how IEEE 754 floating-point operations are handled.

## Module Overview

RustPython provides several modules for mathematical and statistical computations, balancing performance in Rust with portability in Python:

| Module | Purpose | Implementation | Key Files |
|--------|---------|----------------|-----------|
| `math` | Real-valued mathematical functions | Rust-implemented | [crates/stdlib/src/math.rs]() |
| `cmath` | Complex-valued mathematical functions | Rust-implemented | [crates/stdlib/src/cmath.rs]() |
| `statistics` | Statistical functions and algorithms | Pure Python + Rust helpers | [Lib/statistics.py](), [crates/stdlib/src/statistics.rs]() |
| `random` | Pseudo-random number generation | Pure Python + Rust `_random` | [Lib/random.py]() |
| `decimal` | Fixed and floating point arithmetic | Pure Python | [Lib/test/test_decimal.py]() |
| `fractions` | Rational number arithmetic | Pure Python | [Lib/test/test_math.py]() |

### Module Architecture

```mermaid
graph TB
    subgraph "Python Space"
        UserCode["User Python Code"]
        StatsMod["statistics.py"]
        RandomMod["random.py"]
    end
    
    subgraph "Rust Entity Space (stdlib crate)"
        MathMod["math.rs (PyModule)"]
        CMathMod["cmath.rs (PyModule)"]
        StatsHelper["statistics.rs (_statistics)"]
        RandomHelper["_random implementation"]
    end
    
    subgraph "Core Numeric Space"
        NumericTypes["Numeric Types: PyInt, PyFloat, PyComplex"]
        Malachite["malachite-bigint (Arbitrary Precision)"]
        RustStd["Rust std::f64"]
        Puruspe["puruspe crate (Special Functions)"]
    end
    
    UserCode --> MathMod
    UserCode --> CMathMod
    UserCode --> StatsMod
    UserCode --> RandomMod
    
    MathMod --> NumericTypes
    MathMod --> RustStd
    MathMod --> Puruspe
    
    StatsMod --> StatsHelper
    StatsMod --> MathMod
    
    NumericTypes --> Malachite
```

Sources: [crates/stdlib/src/math.rs:1-10](), [crates/stdlib/src/cmath.rs:1-10](), [Lib/statistics.py:25-30]()

## Math Module Implementation

The `math` module is implemented in Rust to provide high-performance access to the underlying hardware's floating-point unit and specialized algorithms.

### Constant Definitions
The module exports standard mathematical constants directly from Rust's `f64` constants.

| Python Constant | Rust Source | Line Reference |
|-----------------|-------------|----------------|
| `pi` | `std::f64::consts::PI` | [crates/stdlib/src/math.rs:19]() |
| `e` | `std::f64::consts::E` | [crates/stdlib/src/math.rs:19]() |
| `tau` | `std::f64::consts::TAU` | [crates/stdlib/src/math.rs:19]() |
| `inf` | `f64::INFINITY` | [crates/stdlib/src/math.rs:21]() |
| `nan` | `f64::NAN` | [crates/stdlib/src/math.rs:23]() |

### Core Function Logic
Most real-valued functions follow a standard pattern: convert Python objects to `f64`, perform the operation, and check for domain or range errors.

```rust
// Example: sqrt implementation in crates/stdlib/src/math.rs
#[pyfunction]
fn sqrt(value: ArgIntoFloat, vm: &VirtualMachine) -> PyResult<f64> {
    let value = *value;
    if value.is_nan() { return Ok(value); }
    if value.is_sign_negative() {
        if value.is_zero() { return Ok(-0.0f64); }
        return Err(vm.new_value_error("math domain error".to_owned()));
    }
    Ok(value.sqrt())
}
```
Sources: [crates/stdlib/src/math.rs:214-227](), [crates/stdlib/src/math.rs:34-43]()

## Complex Math (cmath)

The `cmath` module provides counterparts to `math` functions for complex numbers. It handles the branch cuts and Riemann surface transitions required for complex logarithms, square roots, and trigonometric functions.

### Data Flow for Complex Operations

```mermaid
sequenceDiagram
    participant P as Python Caller
    participant C as cmath.rs (Rust)
    participant V as VirtualMachine
    participant T as PyComplex (Object System)

    P->>C: cmath.sqrt(1 + 2j)
    C->>V: extract PyComplexRef
    V->>T: get real() and imag() as f64
    T-->>C: (1.0, 2.0)
    C->>C: Apply complex square root algorithm
    C->>V: new_pyobj(PyComplex)
    V-->>P: Result complex object
```

Sources: [crates/stdlib/src/cmath.rs:1-50](), [Lib/test/test_cmath.py:53-62]()

## Statistics Module

The `statistics` module is primarily a pure Python implementation (`Lib/statistics.py`) that leverages the Rust `math` module for precision and a specialized `_statistics` Rust helper for performance-critical distributions.

### Implementation of Distributions
The inverse cumulative distribution function for normal distributions is offloaded to Rust for precision.

```python
# Lib/statistics.py usage of Rust helper
try:
    from _statistics import _normal_dist_inv_cdf
except ImportError:
    # fallback or internal error
    pass
```

Sources: [Lib/test/test_statistics.py:189-206](), [crates/stdlib/src/statistics.rs:1-10]()

## Precision and Arbitrary Precision Integers

RustPython uses the `malachite-bigint` crate (or similar arbitrary-precision backends) to implement Python `int`. This allows mathematical functions like `factorial` and `gcd` to operate on numbers of any size.

### Factorial Implementation
The `factorial` function in Rust iterates with `BigInt` to prevent overflow.

```rust
// crates/stdlib/src/math.rs
#[pyfunction]
fn factorial(x: PyIntRef, vm: &VirtualMachine) -> PyResult<BigInt> {
    let value = x.as_bigint();
    // ... validation ...
    let mut product = BigInt::from(2u8);
    // ... iterative multiplication ...
    Ok(product)
}
```

Sources: [crates/stdlib/src/math.rs:550-575](), [Lib/test/test_math.py:96-105]()

## IEEE 754 and Float Comparison

RustPython adheres to IEEE 754 standards for floating-point operations. This is critical for functions like `isclose`, `fsum`, and `remainder`.

### Accuracy in Summation
The `fsum` function implements accurate floating-point summation to avoid loss of precision in large iterables.

| Function | Logic Source | Accuracy Requirement |
|----------|--------------|----------------------|
| `fsum` | Kahan Summation | Avoid precision loss | [crates/stdlib/src/math.rs:624]() |
| `hypot` | Borges 2019 | Prevent premature overflow | [crates/stdlib/src/math.rs:302]() |
| `isclose` | PEP 485 | Relative/Absolute tolerance | [crates/stdlib/src/math.rs:580]() |

Sources: [crates/stdlib/src/math.rs:624-721](), [Lib/test/test_float.py:16-18]()

## Random Module

The `random` module combines a Python frontend with a Rust-implemented Mersenne Twister (or similar) backend.

1.  **Python Layer**: Implements distributions (Gaussian, Exponential, Gamma) in `Lib/random.py`.
2.  **Rust Layer**: Implements the raw bitstream generation in `_random`.

Sources: [Lib/test/test_import/__init__.py:17](), [Lib/test/test_math.py:13]()

## Testing Infrastructure

Numerical correctness is verified using CPython's test suite and specialized math data files.

-   **Test Files**: `Lib/test/test_math.py`, `test_cmath.py`, `test_float.py`, `test_decimal.py`.
-   **Data Files**: `Lib/test/mathdata/math_testcases.txt` and `cmath_testcases.txt` provide high-precision reference values for verification.
-   **Comparison Logic**: Tests use `assertAlmostEqual` and ULP (Units in the Last Place) checks to account for platform-specific floating-point variations.

Sources: [Lib/test/test_math.py:30-38](), [Lib/test/test_math.py:175-186](), [Lib/test/test_cmath.py:69-78]()

---

# Page: Other Core Modules

# Other Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_compat_pickle.py](Lib/_compat_pickle.py)
- [Lib/_threading_local.py](Lib/_threading_local.py)
- [Lib/bz2.py](Lib/bz2.py)
- [Lib/compression/__init__.py](Lib/compression/__init__.py)
- [Lib/compression/_common/__init__.py](Lib/compression/_common/__init__.py)
- [Lib/compression/_common/_streams.py](Lib/compression/_common/_streams.py)
- [Lib/compression/bz2.py](Lib/compression/bz2.py)
- [Lib/compression/gzip.py](Lib/compression/gzip.py)
- [Lib/compression/lzma.py](Lib/compression/lzma.py)
- [Lib/compression/zlib.py](Lib/compression/zlib.py)
- [Lib/compression/zstd/__init__.py](Lib/compression/zstd/__init__.py)
- [Lib/compression/zstd/_zstdfile.py](Lib/compression/zstd/_zstdfile.py)
- [Lib/contextvars.py](Lib/contextvars.py)
- [Lib/gzip.py](Lib/gzip.py)
- [Lib/hashlib.py](Lib/hashlib.py)
- [Lib/hmac.py](Lib/hmac.py)
- [Lib/json/__init__.py](Lib/json/__init__.py)
- [Lib/json/encoder.py](Lib/json/encoder.py)
- [Lib/json/tool.py](Lib/json/tool.py)
- [Lib/lzma.py](Lib/lzma.py)
- [Lib/mailbox.py](Lib/mailbox.py)
- [Lib/pickle.py](Lib/pickle.py)
- [Lib/pickletools.py](Lib/pickletools.py)
- [Lib/sqlite3/__init__.py](Lib/sqlite3/__init__.py)
- [Lib/sqlite3/__main__.py](Lib/sqlite3/__main__.py)
- [Lib/sqlite3/dbapi2.py](Lib/sqlite3/dbapi2.py)
- [Lib/sqlite3/dump.py](Lib/sqlite3/dump.py)
- [Lib/struct.py](Lib/struct.py)
- [Lib/test/lock_tests.py](Lib/test/lock_tests.py)
- [Lib/test/picklecommon.py](Lib/test/picklecommon.py)
- [Lib/test/pickletester.py](Lib/test/pickletester.py)
- [Lib/test/re_tests.py](Lib/test/re_tests.py)
- [Lib/test/support/rustpython.py](Lib/test/support/rustpython.py)
- [Lib/test/test___all__.py](Lib/test/test___all__.py)
- [Lib/test/test_android.py](Lib/test/test_android.py)
- [Lib/test/test_bz2.py](Lib/test/test_bz2.py)
- [Lib/test/test_gzip.py](Lib/test/test_gzip.py)
- [Lib/test/test_hashlib.py](Lib/test/test_hashlib.py)
- [Lib/test/test_hmac.py](Lib/test/test_hmac.py)
- [Lib/test/test_importlib/test_locks.py](Lib/test/test_importlib/test_locks.py)
- [Lib/test/test_json/__init__.py](Lib/test/test_json/__init__.py)
- [Lib/test/test_json/test_decode.py](Lib/test/test_json/test_decode.py)
- [Lib/test/test_json/test_default.py](Lib/test/test_json/test_default.py)
- [Lib/test/test_json/test_fail.py](Lib/test/test_json/test_fail.py)
- [Lib/test/test_json/test_recursion.py](Lib/test/test_json/test_recursion.py)
- [Lib/test/test_json/test_scanstring.py](Lib/test/test_json/test_scanstring.py)
- [Lib/test/test_json/test_speedups.py](Lib/test/test_json/test_speedups.py)
- [Lib/test/test_json/test_tool.py](Lib/test/test_json/test_tool.py)
- [Lib/test/test_json/test_unicode.py](Lib/test/test_json/test_unicode.py)
- [Lib/test/test_keywordonlyarg.py](Lib/test/test_keywordonlyarg.py)
- [Lib/test/test_lzma.py](Lib/test/test_lzma.py)
- [Lib/test/test_mailbox.py](Lib/test/test_mailbox.py)
- [Lib/test/test_memoryio.py](Lib/test/test_memoryio.py)
- [Lib/test/test_pickle.py](Lib/test/test_pickle.py)
- [Lib/test/test_picklebuffer.py](Lib/test/test_picklebuffer.py)
- [Lib/test/test_pickletools.py](Lib/test/test_pickletools.py)
- [Lib/test/test_re.py](Lib/test/test_re.py)
- [Lib/test/test_sqlite3/__init__.py](Lib/test/test_sqlite3/__init__.py)
- [Lib/test/test_sqlite3/test_backup.py](Lib/test/test_sqlite3/test_backup.py)
- [Lib/test/test_sqlite3/test_cli.py](Lib/test/test_sqlite3/test_cli.py)
- [Lib/test/test_sqlite3/test_dbapi.py](Lib/test/test_sqlite3/test_dbapi.py)
- [Lib/test/test_sqlite3/test_dump.py](Lib/test/test_sqlite3/test_dump.py)
- [Lib/test/test_sqlite3/test_factory.py](Lib/test/test_sqlite3/test_factory.py)
- [Lib/test/test_sqlite3/test_hooks.py](Lib/test/test_sqlite3/test_hooks.py)
- [Lib/test/test_sqlite3/test_transactions.py](Lib/test/test_sqlite3/test_transactions.py)
- [Lib/test/test_struct.py](Lib/test/test_struct.py)
- [Lib/test/test_thread.py](Lib/test/test_thread.py)
- [Lib/test/test_threadedtempfile.py](Lib/test/test_threadedtempfile.py)
- [Lib/test/test_threading.py](Lib/test/test_threading.py)
- [Lib/test/test_threading_local.py](Lib/test/test_threading_local.py)
- [Lib/test/test_zlib.py](Lib/test/test_zlib.py)
- [Lib/threading.py](Lib/threading.py)
- [crates/sre_engine/.gitignore](crates/sre_engine/.gitignore)
- [crates/sre_engine/Cargo.toml](crates/sre_engine/Cargo.toml)
- [crates/sre_engine/LICENSE](crates/sre_engine/LICENSE)
- [crates/sre_engine/generate_tests.py](crates/sre_engine/generate_tests.py)
- [crates/sre_engine/src/engine.rs](crates/sre_engine/src/engine.rs)
- [crates/sre_engine/src/string.rs](crates/sre_engine/src/string.rs)
- [crates/sre_engine/tests/tests.rs](crates/sre_engine/tests/tests.rs)
- [crates/stdlib/src/_sqlite3.rs](crates/stdlib/src/_sqlite3.rs)
- [crates/stdlib/src/compression.rs](crates/stdlib/src/compression.rs)
- [crates/stdlib/src/hashlib.rs](crates/stdlib/src/hashlib.rs)
- [crates/stdlib/src/json.rs](crates/stdlib/src/json.rs)
- [crates/stdlib/src/lzma.rs](crates/stdlib/src/lzma.rs)
- [extra_tests/snippets/stdlib_io.py](extra_tests/snippets/stdlib_io.py)
- [extra_tests/snippets/stdlib_re.py](extra_tests/snippets/stdlib_re.py)
- [extra_tests/snippets/stdlib_sqlite.py](extra_tests/snippets/stdlib_sqlite.py)

</details>



This document covers essential standard library modules that provide fundamental Python functionality but don't fit into the OS/I/O, collections/iterators, or math/numeric categories. These modules include binary data handling (`struct`, `array`), data serialization (`json`, `pickle`), database access (`sqlite3`), regular expressions (`re`), and concurrency primitives (`threading`, `asyncio`).

## Module Overview and Integration

The following diagram shows how these core modules integrate with the VM and interact with Python code:

```mermaid
graph TB
    subgraph "Python User Code"
        Regex["Regular Expressions<br/>re.search/match"]
        Serialization["Serialization<br/>json.dumps/pickle.load"]
        Concurrency["Concurrency<br/>threading/asyncio"]
        BinaryData["Binary Data<br/>struct.pack/array"]
        DBAccess["Database<br/>sqlite3.connect"]
    end
    
    subgraph "VM Core - vm/src/"
        VirtualMachine["VirtualMachine<br/>vm.rs"]
        Builtins["builtins/<br/>Built-in Types"]
        SRE_Engine["sre_engine crate<br/>Regex engine"]
    end
    
    subgraph "Standard Library Rust - crates/stdlib/src/"
        StructModule["struct.rs<br/>Binary pack/unpack"]
        ArrayModule["array.rs<br/>Typed arrays"]
        JsonModule["json.rs<br/>Fast JSON parser"]
        SqliteModule["_sqlite3.rs<br/>SQLite bindings"]
        HashlibModule["hashlib.rs<br/>Hash functions"]
    end
    
    subgraph "Python Standard Library - Lib/"
        RePy["re.py<br/>Regex API"]
        PicklePy["pickle.py<br/>Serialization"]
        ThreadingPy["threading.py<br/>Thread management"]
        AsyncioPy["asyncio/<br/>Event loop"]
    end
    
    Regex --> RePy
    RePy --> SRE_Engine
    Serialization --> JsonModule
    Serialization --> PicklePy
    Concurrency --> ThreadingPy
    Concurrency --> AsyncioPy
    BinaryData --> StructModule
    BinaryData --> ArrayModule
    DBAccess --> SqliteModule
    
    JsonModule --> VirtualMachine
    SqliteModule --> VirtualMachine
    StructModule --> VirtualMachine
    HashlibModule --> VirtualMachine
```

Sources: [crates/stdlib/src/_sqlite3.rs:13-79](), [Lib/re.py:1-20](), [Lib/pickle.py:38-47](), [Lib/threading.py:1-30](), [crates/stdlib/src/json.rs:1-50]()

## struct Module: Binary Data Packing

The `struct` module provides functions to pack and unpack binary data according to format strings. RustPython implements this module in Rust for performance and direct memory manipulation.

### Format String Processing

```mermaid
graph LR
    subgraph "Format String Parsing"
        FormatStr["Format String<br/>'&lt;HIf'"]
        Parser["Format Parser"]
        Codes["Format Codes<br/>b,B,h,H,i,I,l,L,q,Q,f,d"]
        ByteOrder["Byte Order<br/>@,=,&lt;,&gt;,!"]
    end
    
    subgraph "Operations"
        Pack["struct.pack()<br/>Python → bytes"]
        Unpack["struct.unpack()<br/>bytes → Python"]
        CalcSize["struct.calcsize()<br/>Size calculation"]
    end
    
    FormatStr --> Parser
    Parser --> Codes
    Parser --> ByteOrder
    
    Pack --> Parser
    Unpack --> Parser
    CalcSize --> Parser
```

Sources: [Lib/test/test_struct.py:19-30](), [Lib/test/test_struct.py:41-65]()

### Struct API Functions

The `struct` module handles various integer sizes, byte orders, and data types. It is tested extensively for transitiveness (packing then unpacking returns the original value).

| Function | Purpose |
|:---|:---|
| `pack(fmt, v1, v2, ...)` | Return a bytes object containing values packed according to `fmt`. |
| `unpack(fmt, buffer)` | Unpack from `buffer` according to `fmt`. Returns a tuple. |
| `calcsize(fmt)` | Return the size of the struct corresponding to `fmt`. |
| `iter_unpack(fmt, buffer)` | Return an iterator yielding tuples for repeated matches of `fmt`. |

Sources: [Lib/test/test_struct.py:41-89](), [Lib/test/test_struct.py:150-176]()

## re Module: Regular Expressions

RustPython uses a dedicated crate, `sre_engine`, to implement the regular expression engine, providing compatibility with Python's `re` module behavior (SRE).

### Regex Execution Flow

```mermaid
graph TD
    subgraph "Python Level"
        Compile["re.compile(pattern)"]
        Match["Pattern.match(string)"]
    end
    
    subgraph "SRE Engine - crates/sre_engine/src/"
        Engine["engine.rs<br/>Instruction interpreter"]
        StringTrait["string.rs<br/>Abstraction over<br/>str and bytes"]
    end
    
    Compile --> Match
    Match --> Engine
    Engine --> StringTrait
    StringTrait --> Result["MatchObject"]
```

Sources: [extra_tests/snippets/stdlib_re.py:1-47](), [crates/sre_engine/src/engine.rs:1-100](), [crates/sre_engine/src/string.rs:1-50]()

### Match Object Protocols
The `re.Match` object provides several methods for extracting match data:
- `group(n)`: Returns the string matched by group `n`.
- `groups()`: Returns a tuple of all captured groups.
- `groupdict()`: Returns a dictionary of named groups.
- `span(n)`: Returns the `(start, end)` indices of group `n`.

Sources: [extra_tests/snippets/stdlib_re.py:45-64](), [Lib/test/test_re.py:87-97]()

## Serialization: JSON and Pickle

RustPython provides two primary serialization mechanisms: `json` (implemented in Rust for speed) and `pickle` (implemented in Python with support for arbitrary objects).

### JSON Implementation
The `json` module is optimized using Rust-side parsing and serialization logic. It handles standard Python types: `dict`, `list`, `str`, `int`, `float`, `bool`, and `None`.

```mermaid
graph LR
    subgraph "JSON Rust Implementation"
        Encoder["Encoder<br/>json.rs"]
        Decoder["Decoder<br/>json.rs"]
    end
    
    PyObj["Python Object"] -- dumps --> Encoder -- "JSON String" --> Output
    Input -- loads --> Decoder -- "Python Object" --> PyObj
```

Sources: [crates/stdlib/src/json.rs:1-100]()

### Pickle Protocol
The `pickle` module (Lib/pickle.py) implements a stack-based machine for serializing Python objects. It supports multiple protocols (0 through 5).

| Opcode | Name | Description |
|:---|:---|:---|
| `MARK` | `(` | Push a markobject on the stack. |
| `STOP` | `.` | Stop the unpickling process. |
| `BININT` | `J` | Push a four-byte signed int. |
| `BINUNICODE` | `X` | Push a counted UTF-8 string. |
| `EMPTY_LIST` | `]` | Push an empty list. |

Sources: [Lib/pickle.py:104-144](), [Lib/test/test_pickletools.py:114-124]()

## Database: sqlite3

The `sqlite3` module provides a DB-API 2.0 compliant interface to SQLite databases. It is implemented in `crates/stdlib/src/_sqlite3.rs` using `libsqlite3-sys`.

### SQLite Architecture

```mermaid
graph TB
    subgraph "Python Interface"
        Connection["sqlite3.Connection"]
        Cursor["sqlite3.Cursor"]
    end
    
    subgraph "Rust Wrapper - _sqlite3.rs"
        PyConn["PyConnection<br/>Safe handle to sqlite3*"]
        PyCursor["PyCursor<br/>Safe handle to sqlite3_stmt*"]
    end
    
    subgraph "C Library"
        LibSqlite["libsqlite3.so/dll"]
    end
    
    Connection --> PyConn
    Cursor --> PyCursor
    PyConn --> LibSqlite
    PyCursor --> LibSqlite
```

Sources: [crates/stdlib/src/_sqlite3.rs:13-45](), [Lib/test/test_sqlite3/test_dbapi.py:46-90]()

### Key SQLite Constants and Error Handling
The module defines standard DB-API exceptions like `OperationalError`, `IntegrityError`, and `ProgrammingError`, all inheriting from `sqlite3.Error`.

Sources: [crates/stdlib/src/_sqlite3.rs:113-130](), [Lib/test/test_sqlite3/test_dbapi.py:61-90]()

## Concurrency: threading and asyncio

RustPython supports multi-threading through the `threading` module, which maps Python threads to native Rust threads (when the `threading` feature is enabled).

### Threading Implementation
The `threading.Thread` class manages the lifecycle of a thread. The actual execution happens in `_thread.start_new_thread`, which spawns a native thread and initializes a new VM frame.

```mermaid
graph LR
    subgraph "Python Thread"
        ThreadObj["threading.Thread"]
        Run["Thread.run()"]
    end
    
    subgraph "VM Runtime"
        Spawn["_thread.start_new_thread"]
        Frame["New InterpreterFrame"]
    end
    
    ThreadObj -- start() --> Spawn
    Spawn -- native spawn --> Frame
    Frame --> Run
```

Sources: [Lib/threading.py:1-50](), [Lib/test/test_threading.py:78-110]()

### Synchronization Primitives
The following primitives are implemented to ensure thread safety:
- `Lock`: A non-recursive mutex.
- `RLock`: A recursive mutex.
- `Condition`: A condition variable associated with a lock.
- `Semaphore`: A counter-based synchronization primitive.

Sources: [Lib/test/test_threading.py:177-204](), [Lib/test/test_threading.py:220-240]()

## Cryptography: hashlib

The `hashlib` module provides a common interface to many different secure hash and message digest algorithms.

### Supported Algorithms
RustPython implements several hashes natively in Rust or via the `_hashlib` extension:
- `md5`, `sha1`, `sha224`, `sha256`, `sha384`, `sha512`
- `blake2b`, `blake2s`
- `sha3_224`, `sha3_256`, `sha3_384`, `sha3_512`

Sources: [Lib/test/test_hashlib.py:98-104](), [crates/stdlib/src/hashlib.rs:1-50]()

### Hash Object Interface
All hash objects share a consistent API:
- `update(data)`: Update the hash object with the bytes-like object.
- `digest()`: Return the digest of the data passed to `update()` so far.
- `hexdigest()`: Like `digest()` but returns a string of double length, containing only hexadecimal digits.

Sources: [Lib/test/test_hashlib.py:203-220]()

## Compression: zlib and gzip

The `zlib` and `gzip` modules provide interfaces to the zlib compression library.

### Compression Operations
- `zlib.compress(data, level)`: Compress data using the DEFLATE algorithm.
- `zlib.decompress(data, wbits, bufsize)`: Decompress data.
- `zlib.crc32(data)`: Calculate a CRC32 checksum.
- `zlib.adler32(data)`: Calculate an Adler-32 checksum.

Sources: [Lib/test/test_zlib.py:77-120](), [Lib/test/test_gzip.py:60-78]()

### GzipFile Class
The `gzip.GzipFile` class simulates most of the methods of a file object, but reads and writes transparently compressed/decompressed data.

Sources: [Lib/test/test_gzip.py:60-96](), [Lib/gzip.py:1-50]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)

</details>



The Compilation Pipeline in RustPython transforms Python source code into executable bytecode. This process involves lexical analysis, parsing into an Abstract Syntax Tree (AST), symbol table construction for scope analysis, and final code generation.

For details on the execution of the resulting bytecode, see [Core Virtual Machine](#3).

## Overview

RustPython's compilation pipeline is modeled after CPython 3.11+, utilizing a stack-based bytecode architecture. The pipeline is primarily orchestrated within the `rustpython-compiler` and `rustpython-codegen` crates.

```mermaid
graph TD
    subgraph "Frontend (ruff_python_parser)"
        Source["Python Source"] -->|"Tokenization"| Tokens["Token Stream"]
        Tokens -->|"Parsing"| AST["AST (ruff_python_ast)"]
    end

    subgraph "Middle-end (rustpython-codegen)"
        AST -->|"Symbol Analysis"| SymTable["SymbolTable"]
        AST -->|"Bytecode Emission"| IR["Instruction Sequence (IR)"]
        SymTable --> IR
    end

    subgraph "Backend"
        IR -->|"Assembly"| Bytecode["CodeObject"]
        Bytecode -->|"Optional"| JIT["Cranelift JIT"]
    end
```

Sources: [crates/codegen/src/compile.rs:1-35](), [crates/codegen/src/symboltable.rs:1-19]()

## Pipeline Stages

### 1. Parser and AST
The pipeline begins by converting source text into a structured representation. RustPython integrates `ruff_python_parser` to generate an AST defined in `ruff_python_ast`. This stage handles syntax validation and structural representation of the code.

For details, see [Parser and AST](#6.1).

### 2. Symbol Table Construction
Before bytecode generation, the compiler performs a pre-scan of the AST to build a `SymbolTable` [crates/codegen/src/symboltable.rs:22-90](). This determines the scope of every name (e.g., `Local`, `GlobalExplicit`, `Free`, or `Cell`) [crates/codegen/src/symboltable.rs:178-185](). This analysis is essential for emitting the correct variable access instructions, such as `LOAD_FAST` versus `LOAD_DEREF`.

Sources: [crates/codegen/src/symboltable.rs:1-140]()

### 3. Code Generation and Bytecode
The `Compiler` struct [crates/codegen/src/compile.rs:154-175]() traverses the AST and emits `Instruction` variants [crates/compiler-core/src/bytecode/instruction.rs:91-96](). The output is a `CodeObject`, which bundles the instruction stream with metadata like constants, variable names, and exception tables [crates/compiler-core/src/bytecode.rs:42-54]().

For details, see [Code Generation and Bytecode](#6.2).

### 4. JIT Compilation (Optional)
For hot code paths, RustPython includes an optional JIT compiler backend using Cranelift. It translates Python bytecode into machine code at runtime to improve performance for compute-intensive tasks.

For details, see [JIT Compilation](#6.3).

## Data Flow and Entity Mapping

The following diagram maps the logical stages of compilation to the specific Rust structures and files that implement them.

```mermaid
graph LR
    subgraph "Data Entities"
        ASTNode["ast::ModModule"]
        ST["SymbolTable"]
        CI["ir::CodeInfo"]
        CO["CodeObject"]
    end

    subgraph "Logic Entities"
        Scanner["SymbolTable::scan_program"]
        Comp["compile::Compiler"]
        Asm["ir::InstructionSequence"]
    end

    ASTNode --> Scanner
    Scanner --> ST
    ST --> Comp
    ASTNode --> Comp
    Comp --> CI
    CI --> Asm
    Asm --> CO
```

Sources: [crates/codegen/src/compile.rs:154-175](), [crates/codegen/src/symboltable.rs:118-125](), [crates/codegen/src/ir.rs:163-178]()

## Compilation Modes

The pipeline behavior changes based on the `Mode` provided to the compiler [crates/compiler-core/src/lib.rs:27-35]():

| Mode | Target | Characteristics |
| :--- | :--- | :--- |
| `Exec` | Modules / Scripts | Compiles a sequence of statements. |
| `Eval` | `eval()` calls | Compiles a single expression; returns its value. |
| `Single` | REPL / Interactive | Wraps expression statements in `PRINT_EXPR` logic [crates/codegen/src/compile.rs:165-167](). |

Sources: [crates/codegen/src/compile.rs:165-167](), [crates/compiler-core/src/lib.rs:27-35]()

## Internal Representation (IR)

During code generation, RustPython uses an intermediate `InstructionSequence` [crates/codegen/src/ir.rs:220-230]() which allows for label-based jumps before they are resolved into absolute offsets in the final `CodeObject`. This IR also facilitates optimizations like constant folding and dead code elimination [crates/codegen/src/compile.rs:168-171]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `ConstantPool` | Manages unique constants (integers, strings, etc.) | [crates/codegen/src/ir.rs:64-142]() |
| `FBlockInfo` | Tracks control flow blocks (loops, try-finally) for unwinding | [crates/codegen/src/compile.rs:133-142]() |
| `ExceptionTable` | Encodes zero-cost exception handling ranges | [crates/compiler-core/src/bytecode.rs:72-84]() |

Sources: [crates/codegen/src/compile.rs:133-142](), [crates/codegen/src/ir.rs:64-142](), [crates/compiler-core/src/bytecode.rs:72-84]()

---

# Page: Parser and AST

# Parser and AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_ast_unparse.py](Lib/_ast_unparse.py)
- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/ast.py](Lib/ast.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_ast/__init__.py](Lib/test/test_ast/__init__.py)
- [Lib/test/test_ast/snippets.py](Lib/test/test_ast/snippets.py)
- [Lib/test/test_ast/test_ast.py](Lib/test/test_ast/test_ast.py)
- [Lib/test/test_ast/utils.py](Lib/test/test_ast/utils.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_format.py](Lib/test/test_format.py)
- [Lib/test/test_int.py](Lib/test/test_int.py)
- [Lib/test/test_long.py](Lib/test/test_long.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [Lib/test/test_type_comments.py](Lib/test/test_type_comments.py)
- [Lib/test/test_types.py](Lib/test/test_types.py)
- [Lib/types.py](Lib/types.py)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)
- [crates/vm/src/stdlib/_ast.rs](crates/vm/src/stdlib/_ast.rs)
- [crates/vm/src/stdlib/_ast/expression.rs](crates/vm/src/stdlib/_ast/expression.rs)
- [crates/vm/src/stdlib/_ast/other.rs](crates/vm/src/stdlib/_ast/other.rs)
- [crates/vm/src/stdlib/_ast/parameter.rs](crates/vm/src/stdlib/_ast/parameter.rs)
- [crates/vm/src/stdlib/_ast/pattern.rs](crates/vm/src/stdlib/_ast/pattern.rs)

</details>



## Purpose and Scope

This document explains how RustPython parses Python source code and generates Abstract Syntax Trees (AST). RustPython integrates the `ruff_python_parser` crate, a high-performance Python parser written in Rust. This page covers:

- Integration with the Ruff parser library and AST nodes.
- The parsing pipeline from source code to AST.
- Representation of Python constructs in the AST.
- The `_ast` module implementation for Python-level AST access.

For information about what happens after AST generation, see [Code Generation and Bytecode (6.2)](). For details on symbol table construction that analyzes the AST, see [Scope and Symbol Tables (3.4)]().

## Parser Integration

### Ruff Parser and AST Nodes

RustPython utilizes the `ruff_python_parser` and `ruff_python_ast` crates to handle the initial stages of compilation. The AST nodes are imported into the compiler and VM crates as `ast`.

| Code Entity | Purpose | File Reference |
| :--- | :--- | :--- |
| `ast::Expr` | Enum representing all Python expression types | [crates/codegen/src/compile.rs:50-50]() |
| `ast::Stmt` | Enum representing all Python statement types | [crates/codegen/src/compile.rs:108-108]() |
| `ast::Mod` | Top-level module/script container | [crates/codegen/src/symboltable.rs:118-125]() |
| `ruff_python_ast` | External crate providing the AST definitions | [crates/codegen/src/compile.rs:25-25]() |

**Sources:** [crates/codegen/src/compile.rs:25-25](), [crates/codegen/src/compile.rs:50-50](), [crates/codegen/src/compile.rs:108-108](), [crates/codegen/src/symboltable.rs:118-125]()

### Parsing Pipeline

The transformation from source to AST follows a structured pipeline. The VM provides entry points to trigger this process, often resulting in a `CodeObject` after passing through the compiler.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        Source["Python Source String"]
        Mode["Execution Mode (exec, eval, single)"]
    end

    subgraph "Code Entity Space (ruff_python_parser)"
        Lexer["Lexer (Tokenization)"]
        Parser["Parser (Grammar Rules)"]
        ASTNodes["AST Nodes (ruff_python_ast)"]
    end

    subgraph "RustPython Compilation Entry"
        Compile["compile.rs: Compiler::compile"]
        SymTable["symboltable.rs: SymbolTable::scan_program"]
    end

    Source --> Lexer
    Mode --> Parser
    Lexer --> Parser
    Parser --> ASTNodes
    ASTNodes --> SymTable
    SymTable --> Compile
```

**Sources:** [crates/codegen/src/compile.rs:1-35](), [crates/codegen/src/symboltable.rs:118-134]()

## AST Node Structure

### Module and Statement Nodes

The AST is organized hierarchically. At the top level, `ast::Mod` defines the context (Module, Expression, or Interactive).

- **Module (`ModModule`)**: Contains a body of statements `Vec<ast::Stmt>`. [crates/codegen/src/symboltable.rs:118-125]()
- **Expression (`ModExpression`)**: Contains a single `ast::Expr`. [crates/codegen/src/symboltable.rs:127-134]()

Statements (`ast::Stmt`) represent the structural components of the code, such as:
- `FunctionDef`: Defines a function with arguments and a body. [crates/codegen/src/symboltable.rs:146-146]()
- `ClassDef`: Defines a class. [crates/codegen/src/symboltable.rs:145-145]()
- `If`, `For`, `While`: Control flow structures. [crates/codegen/src/compile.rs:87-89]()

**Sources:** [crates/codegen/src/symboltable.rs:118-134](), [crates/codegen/src/symboltable.rs:143-153](), [crates/codegen/src/compile.rs:85-100]()

### Expression Nodes

Expressions (`ast::Expr`) are nodes that evaluate to a value. The compiler uses extension traits like `ExprExt` to perform static analysis on these nodes, such as checking for constants.

| Method | Description |
| :--- | :--- |
| `is_constant()` | Checks if the expression is a literal (Number, String, Boolean, None, etc.) |
| `is_constant_slice()` | Determines if a slice's lower, upper, and step components are all constants |
| `should_use_slice_optimization()` | Checks if the slice can be optimized via specialized opcodes |

**Sources:** [crates/codegen/src/compile.rs:39-81]()

## The _ast Module

RustPython implements the `_ast` built-in module, which exposes the AST structure to Python code. This allows Python programs to inspect and manipulate their own structure (e.g., via the `ast` standard library module).

### Implementation Details

The `_ast` module is implemented in `crates/vm/src/stdlib/_ast.rs` and its submodules. It maps Rust-side `ruff_python_ast` nodes to Python objects.

| Submodule | Responsibility |
| :--- | :--- |
| `expression.rs` | Maps expression nodes like `BinOp`, `Call`, and `Attribute`. |
| `pattern.rs` | Handles Python 3.10+ match patterns. |
| `parameter.rs` | Maps function parameters and arguments. |
| `other.rs` | Handles miscellaneous nodes like `alias`, `withitem`, and `excepthandler`. |

**Sources:** [crates/vm/src/stdlib/_ast.rs](), [crates/vm/src/stdlib/_ast/expression.rs](), [crates/vm/src/stdlib/_ast/pattern.rs](), [crates/vm/src/stdlib/_ast/other.rs](), [crates/vm/src/stdlib/_ast/parameter.rs]()

## AST Analysis and Preprocessing

Before bytecode generation, the AST undergoes several analysis passes:

1.  **Symbol Table Generation**: The `SymbolTableBuilder` scans the AST to identify variable scopes (Local, Global, Cell, Free). [crates/codegen/src/symboltable.rs:118-125]()
2.  **Constant Folding**: The compiler identifies constant expressions to optimize them into single `LOAD_CONST` operations. [crates/codegen/src/compile.rs:51-61]()
3.  **Future Statement Handling**: The compiler checks for `from __future__ import ...` at the start of the module to adjust parser/compiler behavior (e.g., `annotations`). [crates/codegen/src/compile.rs:160-161]()

```mermaid
graph LR
    subgraph "AST Analysis Flow"
        RawAST["ast::Mod"]
        SymTable["SymbolTable Construction"]
        Preprocess["AST Preprocessing"]
        Bytecode["Bytecode Generation"]
    end

    RawAST --> SymTable
    SymTable --> Preprocess
    Preprocess --> Bytecode

    subgraph "Key Logic"
        ScanProg["symboltable.rs: scan_program"]
        ConstFold["compile.rs: is_constant"]
        FutureStmts["compile.rs: DoneWithFuture"]
    end

    SymTable -.-> ScanProg
    Preprocess -.-> ConstFold
    Preprocess -.-> FutureStmts
```

**Sources:** [crates/codegen/src/symboltable.rs:118-125](), [crates/codegen/src/compile.rs:51-61](), [crates/codegen/src/compile.rs:178-182]()

## Position Information

Every AST node carries location information using the `Ranged` trait from `ruff_text_size`. This is preserved throughout the pipeline to generate line tables in the `CodeObject`.

- **`TextRange`**: Represents the start and end offsets in the source text. [crates/codegen/src/compile.rs:26-26]()
- **`SourceLocation`**: Mapping of offsets to line and column numbers. [crates/codegen/src/compile.rs:28-28]()
- **`lineno_override`**: Used during codegen to handle synthetic instructions or specific line number mappings. [crates/codegen/src/ir.rs:30-34]()

**Sources:** [crates/codegen/src/compile.rs:26-28](), [crates/codegen/src/ir.rs:21-34]()

---

# Page: Code Generation and Bytecode

# Code Generation and Bytecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/codeop.py](Lib/codeop.py)
- [Lib/opcode.py](Lib/opcode.py)
- [Lib/test/exception_hierarchy.txt](Lib/test/exception_hierarchy.txt)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_baseexception.py](Lib/test/test_baseexception.py)
- [Lib/test/test_codeop.py](Lib/test/test_codeop.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_module/__init__.py](Lib/test/test_module/__init__.py)
- [Lib/test/test_module/final_a.py](Lib/test/test_module/final_a.py)
- [Lib/test/test_module/final_b.py](Lib/test/test_module/final_b.py)
- [Lib/test/test_opcodes.py](Lib/test/test_opcodes.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)

</details>



This document explains how RustPython's compiler transforms Abstract Syntax Tree (AST) nodes into bytecode instructions. It covers symbol table construction, bytecode generation, optimization, and the bytecode format. This phase sits between the parser/AST generation phase (covered in page 6.1) and the Virtual Machine execution phase (covered in page 3.1).

## Overview

The code generation phase transforms Python AST into executable bytecode through three main steps:

1.  **Symbol Table Construction**: Analyze variable scopes and determine how names are resolved.
2.  **Bytecode Generation**: Recursively traverse the AST and emit bytecode instructions.
3.  **Code Object Creation**: Package bytecode with metadata into `CodeObject` structures.

Title: Code Generation Pipeline
```mermaid
flowchart TD
    AST["ruff_python_ast::Mod"] --> ST_Scan["SymbolTable::scan_program()"]
    ST_Scan --> SymTable["SymbolTable"]
    AST --> Compiler["Compiler::compile_program()"]
    SymTable --> Compiler
    Compiler --> IR["ir::CodeInfo"]
    IR --> CodeObject["CodeObject"]
    CodeObject --> VM["VirtualMachine::run_code_obj()"]
    
    subgraph "Symbol Analysis"
        ST_Scan
        SymTable
    end
    
    subgraph "Code Generation"
        Compiler
        IR
    end
    
    subgraph "Execution"
        VM
    end
```
Sources: [crates/codegen/src/compile.rs:1-30](), [crates/codegen/src/symboltable.rs:118-125](), [crates/codegen/src/ir.rs:163-178]()

## Symbol Table Construction

Before bytecode generation, RustPython constructs a symbol table to track variable scopes and determine name resolution strategies. The `SymbolTableBuilder` performs a single-pass traversal of the AST to collect this information.

Title: Symbol Table Building Process
```mermaid
flowchart TD
    AST["AST (ruff_python_ast::Mod)"] --> Builder["SymbolTableBuilder::new()"]
    Builder --> Scan["scan_statements()"]
    Scan --> EnterScope["enter_scope()"]
    EnterScope --> RecordSymbol["record_symbol()"]
    RecordSymbol --> AnalyzeScope["analyze_symbol_scope()"]
    AnalyzeScope --> ExitScope["exit_scope()"]
    ExitScope --> RootTable["SymbolTable (root)"]
    RootTable --> SubTables["sub_tables: Vec<SymbolTable>"]
```
The symbol table tracks:
*   **Local variables**: Stored in fast locals array.
*   **Global variables**: Accessed through module globals dictionary.
*   **Free variables**: Variables from enclosing scopes.
*   **Cell variables**: Local variables referenced by nested functions.
*   **Nonlocal/Global declarations**: Variables explicitly marked as `nonlocal` or `global`.

Sources: [crates/codegen/src/symboltable.rs:22-90](), [crates/codegen/src/symboltable.rs:187-205]()

### Symbol Scopes

Each symbol is assigned a `SymbolScope` that determines how it is accessed:

| Scope Type | Description | Storage |
| :--- | :--- | :--- |
| `Local` | Local variable in function | Fast locals array (`LOAD_FAST/STORE_FAST`) |
| `GlobalExplicit` | Variable declared global | Module globals dict (`LOAD_GLOBAL/STORE_GLOBAL`) |
| `GlobalImplicit` | Undeclared name at module level | Module globals or builtins (`LOAD_GLOBAL`) |
| `Free` | Variable from enclosing scope | Closure cell (`LOAD_DEREF`) |
| `Cell` | Local variable referenced by nested function | Closure cell (`LOAD_DEREF/STORE_DEREF`) |
| `Unknown` | Unresolved name | Name lookup at runtime |

Sources: [crates/codegen/src/symboltable.rs:178-185](), [crates/codegen/src/compile.rs:537-617]()

## Bytecode Generation

The `Compiler` struct manages the bytecode generation process, maintaining a stack of `ir::CodeInfo` objects for nested code structures.

Title: Compiler Architecture
```mermaid
classDiagram
    class Compiler {
        +code_stack: Vec~ir::CodeInfo~
        +symbol_table_stack: Vec~SymbolTable~
        +interactive: bool
        +opts: CompileOpts
        +compile_program(body)
        +compile_statement(stmt)
        +compile_expression(expr)
    }

    class CodeInfo {
        +metadata: CodeUnitMetadata
        +blocks: Vec~Block~
        +constants: ConstantPool
        +current_block: BlockIdx
        +emit(instruction, location)
    }

    class Block {
        +instructions: Vec~CodeUnit~
    }

    class CodeUnitMetadata {
        +name: String
        +argcount: u32
        +consts: ConstantPool
        +varnames: IndexSet~String~
    }

    Compiler "1" *-- "many" CodeInfo: code_stack
    CodeInfo "1" *-- "many" Block: blocks
    CodeInfo "1" *-- "1" CodeUnitMetadata: metadata
```
Sources: [crates/codegen/src/compile.rs:154-175](), [crates/codegen/src/ir.rs:224-255](), [crates/codegen/src/ir.rs:164-178]()

## Bytecode Instruction Set

RustPython uses a custom bytecode instruction set defined in `Instruction` and `Opcode` enums. Instructions are packaged into `CodeUnit` structures.

### Instruction Format (OpArg)
RustPython implements 32-bit arguments via `EXTENDED_ARG`.
*   `OpArgByte`: A single 8-bit argument component [crates/compiler-core/src/bytecode/oparg.rs:13-14]().
*   `OpArg`: A full 32-bit argument [crates/compiler-core/src/bytecode/oparg.rs:57-58]().
*   `OpArgState`: Tracks `EXTENDED_ARG` prefix state during decoding [crates/compiler-core/src/bytecode/oparg.rs:103-104]().

### Core Opcodes
The system defines opcodes such as `LoadFast`, `StoreGlobal`, and `BinaryOp` [crates/compiler-core/src/bytecode/instruction.rs:7-35](). Adaptive opcodes (like CPython 3.11+) are supported for specialization, though the JIT consumes de-specialized base opcodes [crates/jit/src/instructions.rs:212-215]().

Sources: [crates/compiler-core/src/bytecode/instruction.rs:20-35](), [crates/compiler-core/src/bytecode/oparg.rs:57-87]()

## Exception Handling (Zero-Cost)

RustPython uses a "zero-cost" exception handling table, similar to CPython 3.11+. Instead of pushing handler blocks at runtime, the VM looks up offsets in an `ExceptionTable`.

*   `ExceptionTableEntry`: Maps a range of instruction offsets to a handler `target` [crates/compiler-core/src/bytecode.rs:43-54]().
*   `encode_exception_table`: Serializes entries using a varint encoding [crates/compiler-core/src/bytecode.rs:72-84]().
*   `find_exception_handler`: Binary searches the table at runtime [crates/compiler-core/src/bytecode.rs:88-111]().

Sources: [crates/compiler-core/src/bytecode.rs:43-111]()

## CodeObject and Serialization

The `CodeObject` is the final product of the compilation pipeline.

### Metadata and Layout
| Field | Type | Description |
| :--- | :--- | :--- |
| `instructions` | `CodeUnits` | The stream of `CodeUnit` (Opcode + Arg) [crates/compiler-core/src/bytecode.rs:25]() |
| `constants` | `Box<[ConstantData]>` | Literal values and nested `CodeObject`s [crates/codegen/src/ir.rs:64-66]() |
| `varnames` | `IndexSet<String>` | Names of local variables [crates/codegen/src/ir.rs:169]() |
| `linetable` | `Box<[u8]>` | Compressed mapping of bytecode to source lines [crates/compiler-core/src/bytecode.rs:215]() |

### Marshal Serialization
The `marshal` module provides serialization for `CodeObject`s to support `.pyc` files and frozen modules. It handles recursive serialization of `ConstantData`, including integers, strings, and nested code objects.

Sources: [crates/compiler-core/src/bytecode.rs:104-135](), [crates/codegen/src/ir.rs:164-178]()

## Tooling: opcode_metadata

RustPython includes a specialized tooling system for opcode management:
*   `define_opcodes!`: A macro that generates the `Opcode` enum, numeric conversions, and metadata like `stack_effect` [crates/compiler-core/src/bytecode/instruction.rs:7-19]().
*   `opcode_metadata`: Logic to determine properties like `is_jump`, `has_const`, and `is_terminator` [crates/compiler-core/src/bytecode/instruction.rs:135-190]().

Sources: [crates/compiler-core/src/bytecode/instruction.rs:7-210]()

## JIT Compilation Integration

The optional JIT (using Cranelift) consumes the generated bytecode. It translates `CodeObject` instructions into Cranelift IR.

*   `FunctionCompiler::compile`: Iterates through `CodeUnits`, de-specializing them before translation [crates/jit/src/instructions.rs:207-215]().
*   `instruction_target`: Calculates jump targets for JIT blocks [crates/jit/src/instructions.rs:183-205]().

Sources: [crates/jit/src/instructions.rs:183-215]()

---

# Page: JIT Compilation

# JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/jit/Cargo.toml](crates/jit/Cargo.toml)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)
- [extra_tests/snippets/syntax_forbidden_name.py](extra_tests/snippets/syntax_forbidden_name.py)

</details>



## Purpose and Scope

This document describes RustPython's optional Just-In-Time (JIT) compilation system, which dynamically compiles frequently-executed Python bytecode to native machine code for improved performance. The JIT compiler is implemented as an optional feature using the **Cranelift** code generator.

For information about the compilation of Python source to bytecode, see [Code Generation and Bytecode](6.2). For general VM execution architecture, see [VM Architecture and Execution](3.1).

## Overview

The JIT compiler in RustPython is designed to optimize hot code paths by compiling Python bytecode to native machine code at runtime. This is an optional feature that must be explicitly enabled at build time through the `jit` feature flag. The implementation leverages Cranelift, a fast and modular code generator, as the backend for native code generation.

**Key Characteristics:**
- **Optional Compilation**: Enabled via the `jit` feature flag [crates/jit/Cargo.toml:1-10]().
- **Cranelift Backend**: Uses Cranelift for machine code generation [crates/jit/Cargo.toml:20-22]().
- **Hot Path Optimization**: Targets performance-critical code segments.
- **Instruction Translation**: Converts de-specialized bytecode into native instructions [crates/jit/src/instructions.rs:207-214]().

Sources: [crates/jit/Cargo.toml:1-23](), [crates/jit/src/instructions.rs:207-214]()

## Architecture and Data Flow

The JIT compiler operates as an auxiliary component to the main VM interpreter loop. It translates `CodeObject` instructions into Cranelift Intermediate Representation (IR) before emitting executable machine code.

### JIT Translation Flow

```mermaid
graph TD
    subgraph "Python VM"
        CO["CodeObject<br/>crates/compiler-core/src/bytecode.rs"]
        CU["CodeUnits<br/>crates/compiler-core/src/bytecode.rs"]
    end

    subgraph "rustpython-jit"
        FC["FunctionCompiler::compile<br/>crates/jit/src/instructions.rs"]
        JV["JitValue<br/>crates/jit/src/instructions.rs"]
        Trans["Instruction Translation Loop"]
    end

    subgraph "Cranelift Backend"
        FB["FunctionBuilder<br/>cranelift-frontend"]
        CIR["Cranelift IR"]
        Native["Native Machine Code"]
    end

    CO -->|contains| CU
    CU -->|input to| FC
    FC --> Trans
    Trans -->|uses| JV
    Trans -->|calls| FB
    FB --> CIR
    CIR --> Native
```

**Diagram: JIT Translation Flow** - Illustrates the path from Python bytecode to native machine code via the `FunctionCompiler`.

Sources: [crates/jit/src/instructions.rs:68-74](), [crates/jit/src/instructions.rs:207-215](), [crates/compiler-core/src/bytecode.rs:22-33]()

## Implementation Details

The core of the JIT implementation resides in the `rustpython-jit` crate. It defines how Python types and instructions map to native operations.

### Key Structures and Types

- **`FunctionCompiler`**: The primary engine for translating a `CodeObject` into native code. It manages the `FunctionBuilder`, a value stack, and variable mappings [crates/jit/src/instructions.rs:68-74]().
- **`JitValue`**: An enum representing Python values within the JIT context, supporting `Int`, `Float`, `Bool`, `None`, `Null`, and `Tuple` [crates/jit/src/instructions.rs:26-34]().
- **`Local`**: Maps Python variables to Cranelift `Variable` instances with specific `JitType` [crates/jit/src/instructions.rs:20-23]().

### Instruction Translation

The JIT must consume a stable instruction stream. It utilizes `bytecode::CodeUnits` derived from the `CodeObject` [crates/jit/src/instructions.rs:210-214]().

**Key Translation Logic:**
- **Stack Management**: The JIT maintains a virtual stack (`Vec<JitValue>`) to mirror the VM's data stack during translation [crates/jit/src/instructions.rs:70]().
- **Variable Storage**: `store_variable` maps Python local variables (via `oparg::VarNum`) to native registers or stack slots [crates/jit/src/instructions.rs:111-127]().
- **Control Flow**: Python jump instructions (e.g., `JumpForward`, `JumpBackward`) are converted into Cranelift `Block` jumps [crates/jit/src/instructions.rs:183-205]().

Sources: [crates/jit/src/instructions.rs:20-74](), [crates/jit/src/instructions.rs:111-127](), [crates/jit/src/instructions.rs:183-215]()

## Feature Configuration

The JIT compiler is controlled through Cargo feature flags and requires specific dependencies.

### Dependencies and Features

The `rustpython-jit` crate depends on several Cranelift components to perform its work:
- `cranelift`: Core IR and compilation [crates/jit/Cargo.toml:20]().
- `cranelift-jit`: JIT-specific runtime support [crates/jit/Cargo.toml:21]().
- `cranelift-module`: For managing functions and global symbols [crates/jit/Cargo.toml:22]().
- `libffi`: For calling back into VM functions or external C code [crates/jit/Cargo.toml:18]().

### Building with JIT

To enable the JIT, the `jit` feature must be passed during the build:
```bash
cargo build --features jit
```

Sources: [crates/jit/Cargo.toml:13-23]()

## Performance Characteristics

The JIT is designed for "hot" code path optimization. It offers high-performance execution for supported instructions but falls back to the interpreter for complex Python semantics.

### Supported Operations
The JIT currently supports a subset of Python operations:
- Basic arithmetic (Int/Float) [crates/jit/src/instructions.rs:37-43]().
- Boolean logic and comparisons [crates/jit/src/instructions.rs:129-147]().
- Local variable access [crates/jit/src/instructions.rs:111-127]().
- Simple control flow (Jumps) [crates/jit/src/instructions.rs:183-205]().

### Execution Model

```mermaid
graph LR
    subgraph "Interpreter Mode"
        Loop["Interpreter Loop<br/>crates/vm/src/frame.rs"]
    end

    subgraph "JIT Mode"
        NativeExec["Native Code Execution"]
    end

    subgraph "Logic"
        Hot["Is Hot Path?"]
        Compiled["Is Compiled?"]
    end

    Loop --> Hot
    Hot -->|Yes| Compiled
    Compiled -->|Yes| NativeExec
    Compiled -->|No| Loop
    Hot -->|No| Loop
```

**Diagram: Interpreter vs JIT Execution** - High-level logic for switching between interpreted bytecode and JIT-compiled native code.

Sources: [crates/vm/src/frame.rs:133-140](), [crates/jit/src/instructions.rs:207-215]()

## Integration with VM

The JIT-compiled code interacts with the VM's `LocalsPlus` and `Frame` structures.
- **`LocalsPlus`**: Stores local variables and the evaluation stack. The JIT must synchronize its internal state with this structure [crates/vm/src/frame.rs:133-140]().
- **De-specialization**: The JIT consumes de-specialized opcodes to ensure stability across execution runs [crates/jit/src/instructions.rs:212-214]().

Sources: [crates/vm/src/frame.rs:133-140](), [crates/jit/src/instructions.rs:212-214]()

---

# Page: Project Organization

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

# Page: Workspace and Crate Structure

# Workspace and Crate Structure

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
- [crates/capi/Cargo.toml](crates/capi/Cargo.toml)
- [crates/capi/src/bytesobject.rs](crates/capi/src/bytesobject.rs)
- [crates/capi/src/ceval.rs](crates/capi/src/ceval.rs)
- [crates/capi/src/complexobject.rs](crates/capi/src/complexobject.rs)
- [crates/capi/src/lib.rs](crates/capi/src/lib.rs)
- [crates/capi/src/longobject.rs](crates/capi/src/longobject.rs)
- [crates/capi/src/methodobject.rs](crates/capi/src/methodobject.rs)
- [crates/capi/src/object.rs](crates/capi/src/object.rs)
- [crates/capi/src/pycapsule.rs](crates/capi/src/pycapsule.rs)
- [crates/capi/src/pyerrors.rs](crates/capi/src/pyerrors.rs)
- [crates/capi/src/pylifecycle.rs](crates/capi/src/pylifecycle.rs)
- [crates/capi/src/pystate.rs](crates/capi/src/pystate.rs)
- [crates/capi/src/setobject.rs](crates/capi/src/setobject.rs)
- [crates/capi/src/traceback.rs](crates/capi/src/traceback.rs)
- [crates/capi/src/unicodeobject.rs](crates/capi/src/unicodeobject.rs)
- [crates/capi/src/util.rs](crates/capi/src/util.rs)
- [crates/derive-impl/Cargo.toml](crates/derive-impl/Cargo.toml)
- [crates/derive-impl/src/compile_bytecode.rs](crates/derive-impl/src/compile_bytecode.rs)
- [crates/derive-impl/src/error.rs](crates/derive-impl/src/error.rs)
- [crates/derive-impl/src/lib.rs](crates/derive-impl/src/lib.rs)
- [crates/derive-impl/src/pypayload.rs](crates/derive-impl/src/pypayload.rs)
- [crates/host_env/Cargo.toml](crates/host_env/Cargo.toml)
- [crates/host_env/src/fcntl.rs](crates/host_env/src/fcntl.rs)
- [crates/host_env/src/lib.rs](crates/host_env/src/lib.rs)
- [crates/host_env/src/msvcrt.rs](crates/host_env/src/msvcrt.rs)
- [crates/host_env/src/nt.rs](crates/host_env/src/nt.rs)
- [crates/host_env/src/os.rs](crates/host_env/src/os.rs)
- [crates/host_env/src/posix.rs](crates/host_env/src/posix.rs)
- [crates/host_env/src/signal.rs](crates/host_env/src/signal.rs)
- [crates/host_env/src/time.rs](crates/host_env/src/time.rs)
- [crates/host_env/src/winapi.rs](crates/host_env/src/winapi.rs)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [crates/vm/src/builtins/capsule.rs](crates/vm/src/builtins/capsule.rs)
- [crates/vm/src/function/method.rs](crates/vm/src/function/method.rs)
- [crates/vm/src/vm/context.rs](crates/vm/src/vm/context.rs)

</details>



## Purpose and Scope

This document describes the organization of the RustPython codebase as a Cargo workspace, the individual crates that comprise the project, their purposes, and how they depend on each other. RustPython is designed as a modular system where the virtual machine, compiler, and standard library are decoupled into distinct crates to support embedding and various deployment targets (CLI, WASM, JIT).

## Workspace Organization

RustPython is organized as a Cargo workspace consisting of a main binary crate at the repository root and multiple library crates under the `crates/` directory. The workspace configuration and shared dependencies are managed in the root manifest.

### Workspace Structure

```mermaid
graph TB
    subgraph "Repository Root"
        Root["Cargo.toml<br/>(Workspace Root)"]
        MainBin["src/main.rs<br/>(rustpython binary)"]
    end
    
    subgraph "crates/ Directory"
        VM["vm/<br/>rustpython-vm"]
        Compiler["compiler/<br/>rustpython-compiler"]
        CompilerCore["compiler-core/<br/>rustpython-compiler-core"]
        Codegen["codegen/<br/>rustpython-codegen"]
        Common["common/<br/>rustpython-common"]
        Derive["derive/<br/>rustpython-derive"]
        DeriveImpl["derive-impl/<br/>rustpython-derive-impl"]
        JIT["jit/<br/>rustpython-jit"]
        Literal["literal/<br/>rustpython-literal"]
        Stdlib["stdlib/<br/>rustpython-stdlib"]
        Pylib["pylib/<br/>rustpython-pylib"]
        SreEngine["sre_engine/<br/>rustpython-sre_engine"]
        WTF8["wtf8/<br/>rustpython-wtf8"]
        Doc["doc/<br/>rustpython-doc"]
        CAPI["capi/<br/>rustpython-capi"]
        HostEnv["host_env/<br/>rustpython-host_env"]
    end
    
    Root --> MainBin
    Root --> VM
    Root --> Compiler
    Root --> CompilerCore
    Root --> Codegen
    Root --> Common
    Root --> Derive
    Root --> DeriveImpl
    Root --> JIT
    Root --> Literal
    Root --> Stdlib
    Root --> Pylib
    Root --> SreEngine
    Root --> WTF8
    Root --> Doc
    Root --> CAPI
    Root --> HostEnv
```

**Sources:** [Cargo.toml:144-151]()

### Workspace Metadata

The workspace defines shared metadata for all member crates to ensure version consistency across the project.

| Property | Value |
|----------|-------|
| Version | 0.5.0 |
| Edition | 2024 |
| Rust Version | 1.95.0 |
| Repository | https://github.com/RustPython/RustPython |
| License | MIT |

**Sources:** [Cargo.toml:152-158]()

## Core Crates

### rustpython (Main Binary)

The main entry point for the RustPython interpreter, located at the repository root. This crate provides the CLI interface, REPL integration via `rustyline`, and orchestrates the initialization of the VM and standard library.

**Binary Target:** `rustpython` defined in [Cargo.toml:74-77]()

**Key Dependencies:**
- `rustpython-vm`: The core execution engine [Cargo.toml:41]().
- `rustpython-compiler`: The high-level compilation interface [Cargo.toml:38]().
- `rustpython-stdlib`: Rust-implemented standard library modules [Cargo.toml:40]().
- `rustpython-pylib`: Python-implemented standard library modules [Cargo.toml:39]().

**Sources:** [Cargo.toml:36-42]()

### rustpython-vm

The core virtual machine crate. It contains the bytecode interpreter loop, the Python object model (`PyObject`), and the `Context` which holds global singletons like `None`, `True`, and `False`.

**Location:** `crates/vm/`

**Key Responsibilities:**
- **Object System**: Implementation of `PyObjectRef` and `PyPayload` [crates/vm/src/vm/context.rs:26-26]().
- **Global Context**: The `Context` struct manages the `TypeZoo` (built-in types) and `ExceptionZoo` [crates/vm/src/vm/context.rs:37-64]().
- **Bytecode Execution**: Interprets `Instruction` and `Opcode` types [crates/vm/src/vm/context.rs:17-17]().

**Sources:** [crates/vm/Cargo.toml:2-3](), [crates/vm/src/vm/context.rs:37-64]()

### rustpython-compiler & rustpython-codegen

These crates handle the transformation of Python source code into executable bytecode.

- **rustpython-compiler**: Provides the high-level API to compile strings or ASTs into `CodeObject`s [Cargo.toml:163]().
- **rustpython-codegen**: Implements the actual emission of bytecode instructions from the AST [Cargo.toml:164]().
- **rustpython-compiler-core**: Defines the fundamental bytecode format used by both the compiler and the VM [Cargo.toml:162]().

**Sources:** [Cargo.toml:162-164]()

## Standard Library and Environment

### rustpython-stdlib

Contains Rust implementations of performance-critical or platform-dependent Python modules.

**Features and Backends:**
- **SSL**: Supports multiple backends including `ssl-rustls` (via `rustls`) and `ssl-openssl` [crates/stdlib/Cargo.toml:21-23]().
- **Database**: Optional `sqlite` support via `libsqlite3-sys` [crates/stdlib/Cargo.toml:18-18]().
- **GUI**: `tkinter` support via `tcl-sys` and `tk-sys` [crates/stdlib/Cargo.toml:24-24]().

**Sources:** [crates/stdlib/Cargo.toml:13-27]()

### rustpython-host_env

A specialized crate providing an abstraction layer for host environment interactions, such as filesystem access and signal handling, allowing the VM to be sandboxed or ported to restricted environments like WASM.

**Modules:**
- `os`, `posix`, `nt`: OS-specific abstractions [crates/host_env/src/lib.rs]().
- `signal`: Signal handling [crates/host_env/src/signal.rs]().

**Sources:** [Cargo.toml:166](), [crates/host_env/Cargo.toml:1-5]()

### rustpython-capi

Implements a C-compatible API for RustPython, allowing it to be used as a drop-in replacement for CPython in some contexts or to support C extensions.

**Key Functions:**
- `init_main_interpreter`: Initializes the global interpreter state [crates/capi/src/lib.rs:43-49]().
- `get_main_interpreter`: Retrieves the active `Interpreter` [crates/capi/src/lib.rs:35-39]().

**Sources:** [crates/capi/src/lib.rs:1-50]()

## Crate Dependency Graph

The following diagram associates the functional components with their specific crate identifiers in the codebase.

```mermaid
graph TD
    subgraph "Execution Layer"
        CLI["rustpython binary<br/>(src/main.rs)"]
        VM_CRATE["rustpython-vm<br/>(crates/vm)"]
        CAPI_CRATE["rustpython-capi<br/>(crates/capi)"]
    end

    subgraph "Compilation Pipeline"
        COMP_CRATE["rustpython-compiler<br/>(crates/compiler)"]
        CODEGEN_CRATE["rustpython-codegen<br/>(crates/codegen)"]
        CORE_CRATE["rustpython-compiler-core<br/>(crates/compiler-core)"]
    end

    subgraph "Library & Logic"
        STDLIB_CRATE["rustpython-stdlib<br/>(crates/stdlib)"]
        COMMON_CRATE["rustpython-common<br/>(crates/common)"]
        DERIVE_CRATE["rustpython-derive<br/>(crates/derive)"]
    end

    CLI --> VM_CRATE
    CLI --> COMP_CRATE
    CLI --> STDLIB_CRATE
    
    CAPI_CRATE --> VM_CRATE
    
    VM_CRATE --> COMP_CRATE
    VM_CRATE --> CODEGEN_CRATE
    VM_CRATE --> DERIVE_CRATE
    VM_CRATE --> COMMON_CRATE
    
    COMP_CRATE --> CODEGEN_CRATE
    CODEGEN_CRATE --> CORE_CRATE
    
    STDLIB_CRATE --> VM_CRATE
    STDLIB_CRATE --> COMMON_CRATE
```

**Sources:** [Cargo.toml:37-41](), [crates/vm/Cargo.toml:32-37](), [crates/stdlib/Cargo.toml:31-34]()

## External Dependencies

RustPython leverages specialized external crates for core functionality, most notably from the Ruff project for parsing.

| Dependency | Package Name | Usage |
|------------|--------------|-------|
| **Parser** | `ruff_python_parser` | Tokenizing and parsing Python source [Cargo.toml:180](). |
| **AST** | `ruff_python_ast` | Abstract Syntax Tree definitions [Cargo.toml:181](). |
| **BigInt** | `malachite-bigint` | Implementation of Python's arbitrary-precision `int` [crates/vm/Cargo.toml:59](). |
| **JIT** | `cranelift` | Backend for the experimental JIT compiler [README.md:145-148](). |

**Sources:** [Cargo.toml:180-183](), [crates/vm/Cargo.toml:59-62]()

## Build Profiles and Optimization

RustPython uses specific Cargo profiles to balance build speed and execution performance.

- **Development (`dev`)**: Optimizes all dependencies (including `rustpython-vm` and `rustpython-common`) at `opt-level = 3` even in debug mode to ensure the interpreter is usable during development [Cargo.toml:89-90]().
- **Release (`release`)**: Uses Thin LTO (`lto = "thin"`) for a balance between binary size and performance [Cargo.toml:117-118]().
- **Documentation**: `rustpython-doc` and `rustpython-common` are limited to `codegen-units = 1` in release mode to maximize optimization for these frequently used components [Cargo.toml:100-108]().

**Sources:** [Cargo.toml:89-118]()

---

# Page: Feature Flags and Configuration

# Feature Flags and Configuration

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
- [crates/jit/Cargo.toml](crates/jit/Cargo.toml)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [extra_tests/snippets/syntax_forbidden_name.py](extra_tests/snippets/syntax_forbidden_name.py)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

This document explains RustPython's feature flag system and build configuration options. Feature flags allow selective compilation of components, enabling users to optimize binary size, compilation time, and runtime capabilities based on their specific needs. For information about the overall workspace structure and crate organization, see [7.1 Workspace and Crate Structure]().

## Default Feature Set

RustPython's default configuration provides a functional Python interpreter with commonly-needed capabilities enabled:

| Feature | Purpose | Enabled by Default |
|---------|---------|-------------------|
| `threading` | Multi-threading support | ✓ |
| `stdlib` | Standard library modules | ✓ |
| `stdio` | Standard input/output | ✓ |
| `importlib` | Python import system | ✓ |
| `ssl-rustls-aws-lc` | SSL/TLS with Rustls and AWS-LC | ✓ |
| `host_env` | Access to host environment (FS, env vars) | ✓ |

The default feature set is defined at [Cargo.toml:14]() as:
```toml
default = ["threading", "stdlib", "stdio", "importlib", "ssl-rustls-aws-lc", "host_env"]
```

**Sources:** [Cargo.toml:14-14]()

## Feature Flag Architecture

```mermaid
graph TB
    subgraph "Top-Level Features (rustpython)"
        default["default"]
        stdlib["stdlib"]
        threading["threading"]
        jit["jit"]
        ssl["ssl"]
        freeze["freeze-stdlib"]
        host_env["host_env"]
    end
    
    subgraph "VM Features (rustpython-vm)"
        vm_importlib["importlib"]
        vm_encodings["encodings"]
        vm_stdio["stdio"]
        vm_threading["threading"]
        vm_jit["jit"]
        vm_freeze["freeze-stdlib"]
        vm_gc["gc (always on for bin)"]
    end
    
    subgraph "Stdlib Features (rustpython-stdlib)"
        stdlib_threading["threading"]
        stdlib_sqlite["sqlite"]
        stdlib_ssl_rustls["ssl-rustls"]
        stdlib_ssl_openssl["ssl-openssl"]
    end
    
    default --> threading
    default --> stdlib
    default --> host_env
    
    stdlib --> encodings["encodings"]
    stdlib --> stdlib_crate["rustpython-stdlib crate"]
    stdlib --> pylib_crate["rustpython-pylib crate"]
    
    encodings --> vm_encodings
    vm_encodings --> vm_importlib
    
    threading --> vm_threading
    threading --> stdlib_threading
    
    jit --> vm_jit
    
    freeze --> stdlib
    freeze --> vm_freeze
    
    ssl --> host_env
    ssl_rustls_aws["ssl-rustls-aws-lc"] --> ssl
```

**Sources:** [Cargo.toml:12-31](), [crates/vm/Cargo.toml:12-30](), [crates/stdlib/Cargo.toml:13-27]()

## Core Feature Flags

### Standard Library and Environment

#### `stdlib`
Enables the Rust-implemented standard library modules and pure Python library code.
- **Components:** `rustpython-stdlib`, `rustpython-pylib`, and `encodings`.
- **Configuration:** [Cargo.toml:19]()

#### `host_env`
Enables the Virtual Machine to interact with the host environment. This is critical for filesystem access and environment variable resolution.
- **Configuration:** [Cargo.toml:15]()
- **Implementation:** Maps to `rustpython-vm/host_env` and `rustpython-stdlib/host_env`.

#### `importlib`, `encodings`, `stdio`
These flags control core VM subsystems. `encodings` depends on `importlib` [crates/vm/Cargo.toml:17](). `stdio` enables standard I/O streams [crates/vm/Cargo.toml:15]().

**Sources:** [Cargo.toml:15-19](), [crates/vm/Cargo.toml:14-17]()

### Performance and Runtime Features

#### `jit`
Enables the experimental Just-In-Time compiler using Cranelift.
- **Configuration:** [Cargo.toml:22]()
- **Implementation:** Calls `rustpython-vm/jit`, which depends on the `rustpython-jit` crate [crates/vm/Cargo.toml:21]().
- **Usage:** Users can trigger compilation via `__jit__()` on Python functions [README.md:161-170]().

#### `threading`
Enables multi-threading support across the VM and standard library.
- **Configuration:** [Cargo.toml:23]()
- **Implementation:** Bridges `rustpython-vm/threading` and `rustpython-stdlib/threading`.

#### `gc`
Enables the Garbage Collector. In the main `rustpython` binary, this is enabled by default through the dependency on `rustpython-vm` [Cargo.toml:41]().

**Sources:** [Cargo.toml:21-23](), [crates/vm/Cargo.toml:21-23]()

#### `freeze-stdlib`
Embeds the standard library into the binary.
- **Configuration:** [Cargo.toml:21]()
- **Usage:** Essential for WASI deployments to create a standalone `.wasm` file [README.md:140-143]().

## SSL Backend Configuration

RustPython provides multiple SSL providers. The default for the binary is `ssl-rustls-aws-lc`, which uses `rustls` with the `aws-lc-rs` crypto backend.

| Feature | Description |
|---------|-------------|
| `ssl-rustls` | Provider-agnostic rustls support. |
| `ssl-rustls-aws-lc` | Rustls using AWS-LC (Default). |
| `ssl-openssl` | Uses system OpenSSL. |
| `ssl-openssl-vendor` | Compiles and links a vendored OpenSSL. |

**Implementation Detail:** `ssl-rustls-aws-lc` enables `rustls/aws_lc_rs` [Cargo.toml:27](). On Windows, `ssl-openssl-vendor` is often preferred to avoid external library path issues [README.md:103-108]().

**Sources:** [Cargo.toml:25-30](), [crates/stdlib/Cargo.toml:21-23]()

## Build Profiles and Optimization

RustPython uses aggressive optimization levels even for some development scenarios to ensure the interpreter remains usable.

```mermaid
graph LR
    subgraph "Profile Optimization"
        dev["profile.dev"]
        release["profile.release"]
        bench["profile.bench"]
    end
    
    subgraph "Settings"
        lto_thin["lto = 'thin'"]
        opt_3["opt-level = 3"]
        units_1["codegen-units = 1"]
    end
    
    dev -- "package '*'" --> opt_3
    release --> lto_thin
    bench --> lto_thin
    bench --> opt_3
    bench --> units_1
```

**Specialized Release Settings:**
Certain crates are configured with `codegen-units = 1` in release mode to maximize optimization:
- `rustpython-doc` [Cargo.toml:100-101]()
- `rustpython-common` [Cargo.toml:106-107]()
- `rustpython-literal` [Cargo.toml:103-104]()

**Sources:** [Cargo.toml:89-119]()

## Compile-time vs Runtime Configuration

While feature flags handle compile-time inclusion of code, the `rustpython` binary and embedded users configure the VM at runtime using `Settings` and `InterpreterBuilder`.

### Code to Configuration Mapping

```mermaid
graph TD
    CLI["CLI Arguments (lexopt)"] --> Settings["rustpython_vm::Settings"]
    Env["Env Vars (RUSTPYTHONPATH)"] --> Settings
    
    subgraph "Interpreter Initialization"
        Builder["InterpreterBuilder"]
        VM["VirtualMachine"]
    end
    
    Settings --> Builder
    Builder --> VM
    
    subgraph "Feature Gates in main.rs"
        StdlibGate["#if cfg(feature = 'stdlib')"]
    end
    
    StdlibGate --> Builder
```

**Implementation Details:**
- **Entry Point:** `src/main.rs` uses `InterpreterBuilder` to initialize the runtime [src/main.rs:4-9]().
- **Feature Check:** The binary specifically checks for the `stdlib` feature to call `.init_stdlib()` [src/main.rs:5-8]().
- **Argument Parsing:** Uses `lexopt` for CLI handling [Cargo.toml:46]().

**Sources:** [src/main.rs:1-10](), [Cargo.toml:41-46]()

## Platform and Target Specifics

### WebAssembly (WASI)
The CI/CD pipeline builds for `wasm32-wasip1` using specific flags to ensure a portable binary:
```bash
cargo build --target wasm32-wasip1 --no-default-features --features freeze-stdlib,stdlib --release
```
**Sources:** [README.md:117-118](), [.github/workflows/release.yml:103]()

### CI Configuration
The `ci.yaml` workflow defines the standard testing environment:
- **Default Features:** `stdlib,importlib,stdio,encodings,sqlite,ssl-rustls-aws-lc,host_env` [ .github/workflows/ci.yaml:22]().
- **Sandbox Mode:** A specialized check ensures compilation works without `host_env` for restricted environments [ .github/workflows/ci.yaml:126-130]().

**Sources:** [.github/workflows/ci.yaml:22-23](), [.github/workflows/ci.yaml:126-130]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Lib/tarfile.py](Lib/tarfile.py)
- [Lib/test/support/__init__.py](Lib/test/support/__init__.py)
- [Lib/test/support/import_helper.py](Lib/test/support/import_helper.py)
- [Lib/test/support/os_helper.py](Lib/test/support/os_helper.py)
- [Lib/test/support/script_helper.py](Lib/test/support/script_helper.py)
- [Lib/test/support/socket_helper.py](Lib/test/support/socket_helper.py)
- [Lib/test/support/threading_helper.py](Lib/test/support/threading_helper.py)
- [Lib/test/support/warnings_helper.py](Lib/test/support/warnings_helper.py)
- [Lib/test/test_bool.py](Lib/test/test_bool.py)
- [Lib/test/test_compare.py](Lib/test/test_compare.py)
- [Lib/test/test_property.py](Lib/test/test_property.py)
- [Lib/test/test_support.py](Lib/test/test_support.py)
- [Lib/test/test_tarfile.py](Lib/test/test_tarfile.py)
- [benches/execution.rs](benches/execution.rs)
- [benches/microbenchmarks.rs](benches/microbenchmarks.rs)
- [examples/parse_folder.rs](examples/parse_folder.rs)
- [extra_tests/custom_text_test_runner.py](extra_tests/custom_text_test_runner.py)
- [extra_tests/jsontests.py](extra_tests/jsontests.py)
- [extra_tests/snippets/builtin_all.py](extra_tests/snippets/builtin_all.py)
- [extra_tests/snippets/builtin_any.py](extra_tests/snippets/builtin_any.py)
- [extra_tests/snippets/builtin_str_unicode.py](extra_tests/snippets/builtin_str_unicode.py)
- [extra_tests/snippets/stdlib_array.py](extra_tests/snippets/stdlib_array.py)
- [extra_tests/snippets/stdlib_string.py](extra_tests/snippets/stdlib_string.py)
- [extra_tests/snippets/syntax_class.py](extra_tests/snippets/syntax_class.py)
- [extra_tests/snippets/syntax_comprehension.py](extra_tests/snippets/syntax_comprehension.py)
- [extra_tests/snippets/syntax_fstring.py](extra_tests/snippets/syntax_fstring.py)
- [extra_tests/snippets/syntax_generator.py](extra_tests/snippets/syntax_generator.py)

</details>



RustPython employs a multi-layered testing strategy to ensure the correctness of the virtual machine, the compiler, and standard library compatibility. This infrastructure spans from low-level Rust unit tests to the execution of the full CPython regression suite.

## Testing Architecture Overview

The testing environment is divided into four primary tiers, each targeting a different level of the stack.

| Layer | Component | Purpose | Location |
|:---|:---|:---|:---|
| **Rust Tier** | Rust Unit/Integration Tests | Verifies internal VM logic, parser correctness, and bytecode generation. | `rustpython-vm/`, `rustpython-compiler/` |
| **Snippet Tier** | Python Snippets (`extra_tests/`) | Targeted tests for specific Python features or bug regressions using `pytest`. | `extra_tests/snippets/` |
| **Compatibility Tier** | CPython Test Suite (`Lib/test/`) | Measures parity with the reference implementation using CPython's own tests. | `Lib/test/` |
| **Safety Tier** | Miri | Detects undefined behavior and memory safety violations in unsafe Rust blocks. | CI Workflows |

```mermaid
graph TD
    subgraph "Testing Layers"
        A["Rust Tests (cargo test)"] --> B["rustpython-vm"]
        A --> C["rustpython-compiler"]
        D["Python Snippets (pytest)"] --> E["extra_tests/snippets/*.py"]
        F["CPython Test Suite"] --> G["Lib/test/test_*.py"]
        H["Memory Safety"] --> I["Miri Interpreter"]
    end

    subgraph "Execution Flow"
        E --> J["RustPython CLI"]
        G --> J
        J --> K["Bytecode Interpreter"]
        K --> L["Result Validation"]
    end
```
Sources: [.github/workflows/ci.yaml:1-20](), [README.md:186-204]()

## CPython Test Suite (Lib/test/)

RustPython includes a significant portion of the CPython 3.12+ test suite. These tests are the primary metric for "how much" of Python is correctly implemented.

### The `test.support` Framework
The infrastructure relies on `Lib/test/support/__init__.py` to provide utilities for skipping tests based on platform, resource availability, or implementation details.

*   **Feature Detection**: Functions like `requires_working_socket` [Lib/test/support/__init__.py:42](), `requires_gzip` [Lib/test/support/__init__.py:37](), and `requires_zlib` [Lib/test/support/__init__.py:39]() allow the suite to adapt to the feature flags enabled during the RustPython build.
*   **Platform Abstractions**: `os_helper.py` [Lib/test/support/os_helper.py:1-10]() and `import_helper.py` [Lib/test/support/import_helper.py:1-10]() provide wrappers to handle differences between Unix, Windows, and WASI.
*   **Implementation Detail Checks**: `check_impl_detail` [Lib/test/support/__init__.py:50]() is used to skip tests that rely on CPython-specific behavior (like reference counting details) that might differ in RustPython.

### Test Execution Flow
When running `cargo run -- -m test`, the following process occurs:

1.  **Bootstrap**: The VM initializes and imports the `test` package.
2.  **Discovery**: `unittest` or the `regrtest` runner searches `Lib/test/` for `test_*.py` files.
3.  **Isolation**: Utilities like `CleanImport` [Lib/test/support/import_helper.py:188-202]() and `temp_dir` [Lib/test/support/os_helper.py:1-10]() ensure that tests do not pollute the global state.

```mermaid
sequenceDiagram
    participant CLI as RustPython CLI
    participant VM as VirtualMachine
    participant T as test.regrtest
    participant S as test.support

    CLI->>VM: Run "-m test"
    VM->>T: Execute runner
    T->>S: check_impl_detail("RustPython")
    S-->>T: True
    T->>VM: Load test_builtin.py
    VM->>T: Return TestResults
```
Sources: [Lib/test/support/__init__.py:1-74](), [Lib/test/test_support.py:54-82]()

## Python Snippet Tests (extra_tests/)

Snippet tests are used for rapid development and regression testing of specific issues. They are executed using `pytest` against the RustPython binary.

*   **Location**: Found in `extra_tests/snippets/`.
*   **Organization**: Categorized by feature, e.g., `stdlib_array.py` [extra_tests/snippets/stdlib_array.py:1-10]() or `syntax_fstring.py`.
*   **Test Runner**: A custom runner in `extra_tests/custom_text_test_runner.py` helps bridge the gap between Python's `unittest` and the Rust binary output.

### Example: Testing the `array` module
Snippet tests often perform direct assertions on built-in types to ensure the Rust implementation of the type behaves as expected.
[extra_tests/snippets/stdlib_array.py:6-18]()
```python
a1 = array("b", [0, 1, 2, 3])
assert a1.tobytes() == b"\x00\x01\x02\x03"
a1.reverse()
assert a1 == array("B", [3, 2, 1, 0])
```
Sources: [extra_tests/snippets/stdlib_array.py:1-146](), [extra_tests/custom_text_test_runner.py:1-20]()

## Performance Benchmarking

RustPython uses `criterion` for Rust-level microbenchmarks and `pystone` for Python-level execution benchmarks.

### Microbenchmarks
The `benches/microbenchmarks.rs` file compares RustPython performance against CPython for specific Python operations.
*   **Skipping Heavy Tests**: Some benchmarks like `call_kwargs.py` are skipped due to high memory pressure in the absence of a full GC [benches/microbenchmarks.rs:21-30]().
*   **Comparison Logic**: The `bench_cpython_code` [benches/microbenchmarks.rs:39-94]() and `bench_rustpython_code` [benches/microbenchmarks.rs:110-169]() functions execute the same snippet in both interpreters to generate comparison data.

### Execution Benchmarks
The `benches/execution.rs` file benchmarks higher-level tasks:
*   **Parsing**: `benchmark_file_parsing` [benches/execution.rs:50-69]() measures the speed of `ruff_python_parser` vs CPython's parser.
*   **PyStone**: The classic `pystone` benchmark is used to track overall VM performance over time [benches/execution.rs:71-85]().

Sources: [benches/microbenchmarks.rs:1-178](), [benches/execution.rs:1-125]()

## Memory Safety and Miri

To maintain Rust's safety guarantees, RustPython uses Miri in its CI pipeline.
*   **Purpose**: Miri executes the Rust code on a virtual machine that tracks every byte of memory, detecting use-after-free, uninitialized memory reads, and data races in `unsafe` blocks.
*   **Scope**: Primarily targets `rustpython-common` and core VM data structures where `unsafe` is used for performance optimizations (e.g., in the object system or bytecode interpreter).

Sources: [.github/workflows/ci.yaml:1-20]()

## Continuous Integration Workflows

The testing infrastructure is orchestrated via GitHub Actions.

1.  **rust_tests**: Runs `cargo test` on Linux, macOS, and Windows to verify the Rust crates [7.3]().
2.  **snippets_cpython**: Executes the Python snippets and a subset of the CPython test suite [7.3]().
3.  **wasm-wasi**: Validates the build for WebAssembly targets, ensuring that the specialized WASM-specific code paths function correctly [7.3]().
4.  **cron-ci**: A weekly job that generates a "What's Left" report, calculating the percentage of the standard library that passes tests [7.3]().

Sources: [.github/workflows/ci.yaml:114-443](), [.github/workflows/cron-ci.yaml:1-155]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/investigate-test-failure.md](.claude/commands/investigate-test-failure.md)
- [.claude/commands/upgrade-pylib-next.md](.claude/commands/upgrade-pylib-next.md)
- [.claude/commands/upgrade-pylib.md](.claude/commands/upgrade-pylib.md)
- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/cron-ci.yaml](.github/workflows/cron-ci.yaml)
- [.github/workflows/lib-deps-check.yaml](.github/workflows/lib-deps-check.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/update-caches.yml](.github/workflows/update-caches.yml)
- [.github/workflows/update-doc-db.yml](.github/workflows/update-doc-db.yml)
- [.github/workflows/update-libs-status.yaml](.github/workflows/update-libs-status.yaml)
- [.github/workflows/upgrade-pylib.lock.yml](.github/workflows/upgrade-pylib.lock.yml)
- [.github/workflows/upgrade-pylib.md](.github/workflows/upgrade-pylib.md)
- [.python-version](.python-version)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Lib/test/test_xpickle.py](Lib/test/test_xpickle.py)
- [Lib/test/xpickle_worker.py](Lib/test/xpickle_worker.py)
- [README.md](README.md)
- [benches/execution.rs](benches/execution.rs)
- [benches/microbenchmarks.rs](benches/microbenchmarks.rs)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [examples/parse_folder.rs](examples/parse_folder.rs)
- [scripts/update_lib/__main__.py](scripts/update_lib/__main__.py)
- [scripts/update_lib/cmd_auto_mark.py](scripts/update_lib/cmd_auto_mark.py)
- [scripts/update_lib/cmd_copy_lib.py](scripts/update_lib/cmd_copy_lib.py)
- [scripts/update_lib/cmd_deps.py](scripts/update_lib/cmd_deps.py)
- [scripts/update_lib/cmd_migrate.py](scripts/update_lib/cmd_migrate.py)
- [scripts/update_lib/cmd_patches.py](scripts/update_lib/cmd_patches.py)
- [scripts/update_lib/cmd_quick.py](scripts/update_lib/cmd_quick.py)
- [scripts/update_lib/cmd_todo.py](scripts/update_lib/cmd_todo.py)
- [scripts/update_lib/deps.py](scripts/update_lib/deps.py)
- [scripts/update_lib/file_utils.py](scripts/update_lib/file_utils.py)
- [scripts/update_lib/patch_spec.py](scripts/update_lib/patch_spec.py)
- [scripts/update_lib/tests/test_auto_mark.py](scripts/update_lib/tests/test_auto_mark.py)
- [scripts/update_lib/tests/test_copy_lib.py](scripts/update_lib/tests/test_copy_lib.py)
- [scripts/update_lib/tests/test_deps.py](scripts/update_lib/tests/test_deps.py)
- [scripts/update_lib/tests/test_migrate.py](scripts/update_lib/tests/test_migrate.py)
- [scripts/update_lib/tests/test_patch_spec.py](scripts/update_lib/tests/test_patch_spec.py)
- [scripts/update_lib/tests/test_path.py](scripts/update_lib/tests/test_path.py)
- [scripts/update_lib/tests/test_quick.py](scripts/update_lib/tests/test_quick.py)

</details>



This document describes RustPython's continuous integration, continuous deployment, and release automation infrastructure. It covers GitHub Actions workflows, quality assurance jobs, automated testing pipelines, and the multi-platform release process.

For information about the testing infrastructure and test organization, see [Testing Infrastructure](#7.3). For details on feature flags and build configuration, see [Feature Flags and Configuration](#7.2).

## Overview of CI/CD Infrastructure

RustPython uses GitHub Actions for all CI/CD automation. The infrastructure consists of several core workflow files that handle different aspects of quality assurance and deployment:

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `ci.yaml` | Push/PR/Merge | Core CI checks on every change |
| `cron-ci.yaml` | Weekly schedule | Long-running quality metrics (Coverage, Benchmarks) |
| `release.yml` | Weekly schedule / Manual | Multi-platform binary and WASM releases |
| `update-doc-db.yml` | Manual | Updates the internal documentation database |
| `lib-deps-check.yaml`| PR on `Lib/` | Checks for CPython library dependency changes |

The CI system targets CPython version 3.14.0 compatibility and tests across macOS, Linux, and Windows platforms.

**Sources:** [.github/workflows/ci.yaml:1-454](), [.github/workflows/cron-ci.yaml:1-210](), [.github/workflows/release.yml:1-210](), [README.md:5-6]()

## Main CI Pipeline

### Workflow Triggers and Concurrency Control

```mermaid
graph TD
    subgraph "Trigger Events"
        Push["Push to main/release"]
        PR["Pull Request"]
        MergeGroup["Merge Group"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Concurrency Control"
        ConcurrencyCheck["Check workflow-ref-event"]
        CancelInProgress["Cancel duplicate workflows"]
    end
    
    subgraph "Change Detection"
        DetermineChanges["determine_changes job"]
        CheckRust["Check crates/**, src/**, Cargo.toml"]
    end
    
    subgraph "Execution Logic"
        CheckLabel["Check for skip:ci label"]
        SkipJobs["Skip all jobs"]
        RunJobs["Execute CI jobs"]
    end
    
    Push --> ConcurrencyCheck
    PR --> ConcurrencyCheck
    MergeGroup --> ConcurrencyCheck
    Manual --> ConcurrencyCheck
    
    ConcurrencyCheck --> CancelInProgress
    CancelInProgress --> DetermineChanges
    DetermineChanges --> CheckRust
    CheckRust --> CheckLabel
    
    CheckLabel -->|"has skip:ci"| SkipJobs
    CheckLabel -->|"no label"| RunJobs
```

**Sources:** [.github/workflows/ci.yaml:1-19](), [.github/workflows/ci.yaml:40-78](), [.github/workflows/ci.yaml:80-81]()

The CI workflow implements aggressive concurrency control to prevent resource waste. Jobs are grouped by workflow name, Git ref, and event type, with `cancel-in-progress: true` terminating duplicate runs. The `determine_changes` job outputs a `rust_code` flag by comparing the current `HEAD` against the merge base to skip expensive compilation if only documentation or non-code files changed.

### Environment Configuration

The CI pipeline defines shared environment variables for consistent builds:

```yaml
CARGO_ARGS: --no-default-features --features stdlib,importlib,stdio,encodings,sqlite,ssl-rustls-aws-lc,host_env
CARGO_ARGS_NO_SSL: --no-default-features --features stdlib,importlib,stdio,encodings,sqlite,host_env
WORKSPACE_EXCLUDES: --exclude rustpython_wasm --exclude rustpython-compiler-source --exclude rustpython-venvlauncher
```

**Sources:** [.github/workflows/ci.yaml:21-38]()

## Core CI Jobs

### Job Architecture

```mermaid
graph TB
    subgraph "Parallel CI Jobs"
        RustTests["rust_tests<br/>matrix: [macos, ubuntu, windows]"]
        CargoCheck["cargo_check<br/>matrix: [android, i686, musl, wasi, freebsd, ios]"]
        Lint["lint<br/>Code quality checks"]
        Wasm["wasm<br/>Browser tests"]
    end
    
    subgraph "Shared Setup"
        Checkout["actions/checkout@v6"]
        RustToolchain["dtolnay/rust-toolchain@stable"]
    end
    
    Checkout --> RustTests
    Checkout --> CargoCheck
    Checkout --> Lint
    Checkout --> Wasm
    
    RustToolchain --> RustTests
    RustToolchain --> CargoCheck
```

**Sources:** [.github/workflows/ci.yaml:79-454]()

### rust_tests Job

The `rust_tests` job is the primary validation suite. It performs:

1. **Rust Workspace Tests**: Runs `cargo test --workspace` excluding the C-API crate and specific WASM/deprecated crates.
2. **C-API Tests**: Executes `cargo test` within `crates/capi`.
3. **Sandbox Mode Check**: Verifies compilation without `host_env` (sandbox mode) on Linux.
4. **Smoke Tests**: Runs `sandbox_smoke.py` and `stdlib_re.py` using the newly built debug binary.
5. **SSL Backend Verification**: Tests compilation with `ssl-openssl` and `ssl-openssl-vendor` features.
6. **Example Projects**: Validates that the `barebone` and `frozen_stdlib` example projects in `example_projects/` build and run correctly.

**Sources:** [.github/workflows/ci.yaml:79-166]()

### cargo_check (Exotic Targets)

This job ensures that RustPython remains compilable for a wide variety of targets without necessarily running the full test suite on them. Matrix targets include:
- `aarch64-linux-android`
- `i686-unknown-linux-gnu` / `i686-unknown-linux-musl`
- `wasm32-wasip2`
- `x86_64-unknown-freebsd`
- `aarch64-apple-ios`

**Sources:** [.github/workflows/ci.yaml:167-228]()

## Periodic Quality Assurance

### codecov Job

The `codecov` job in `cron-ci.yaml` collects coverage data using `cargo-llvm-cov`. It aggregates data from three distinct execution paths:

1. **Rust Tests**: Standard workspace tests.
2. **Python Snippets**: Integration tests located in `extra_tests/snippets/`, run via a wrapper script `scripts/cargo-llvm-cov.py`.
3. **Python Test Suite**: The full CPython test suite run via `cargo llvm-cov run -- -m test`.

**Sources:** [.github/workflows/cron-ci.yaml:23-62]()

### Performance Benchmarking

RustPython tracks performance regressions using the `benchmark` job. It utilizes `cargo-criterion` to run two benchmark suites defined in `Cargo.toml`:
- `execution`: High-level Python execution benchmarks.
- `microbenchmarks`: Low-level VM operation benchmarks.

Results are post-processed to remove redundant CPython comparison data and uploaded to the project website.

**Sources:** [Cargo.toml:66-73](), [.github/workflows/cron-ci.yaml:164-210]()

## Release Process

### Release Automation

The `release.yml` workflow automates the generation of binaries for major platforms every Monday or on manual trigger.

```mermaid
graph TD
    subgraph "Binary Build Matrix"
        Linux["Linux x86_64"]
        MacOS["macOS aarch64"]
        Windows["Windows x86_64"]
        WasmWasi["WASM WASIp1"]
    end
    
    subgraph "Artifact Collection"
        LibZip["Create rustpython-lib.zip"]
        BinRename["Rename Binaries"]
    end
    
    subgraph "Deployment"
        GHRelease["gh release create"]
        DemoDeploy["Deploy WASM Demo to GitHub Pages"]
    end
    
    Linux --> BinRename
    MacOS --> BinRename
    Windows --> BinRename
    WasmWasi --> BinRename
    
    BinRename --> GHRelease
    LibZip --> GHRelease
    WasmWasi --> DemoDeploy
```

**Sources:** [.github/workflows/release.yml:21-205]()

### WAPM Distribution

For WebAssembly, RustPython is distributed via WAPM (WebAssembly Package Manager). The release build for WASI uses the `freeze-stdlib` feature to bundle the Python standard library directly into the `.wasm` binary, allowing it to run in isolated environments without external library paths.

**Sources:** [README.md:110-144](), [.github/workflows/release.yml:87-113]()

## Documentation Database (update-doc-db)

RustPython includes a system to provide CPython-compatible docstrings for built-in functions and modules without manual maintenance.

```mermaid
graph LR
    Trigger["Manual Trigger<br/>(Target Version)"]
    GenScript["crates/doc/generate.py"]
    JSON["doc-db.json"]
    PHF["phf_map! macro"]
    IncFile["crates/doc/src/data.inc.rs"]
    
    Trigger --> GenScript
    GenScript --> JSON
    JSON --> PHF
    PHF --> IncFile
```

**Sources:** [.github/workflows/update-doc-db.yml:1-126]()

The `update-doc-db.yml` workflow:
1. Sets up a specific CPython version.
2. Runs `crates/doc/generate.py` to extract docstrings.
3. Merges results into a `PHF` (Perfect Hash Function) map.
4. Generates `crates/doc/src/data.inc.rs` which is compiled into the `rustpython-doc` crate.

**Sources:** [.github/workflows/update-doc-db.yml:78-99]()

---

# Page: Documentation Generation System

# Documentation Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.dict/cpython.txt](.cspell.dict/cpython.txt)
- [.cspell.dict/python-more.txt](.cspell.dict/python-more.txt)
- [.cspell.dict/rust-more.txt](.cspell.dict/rust-more.txt)
- [.cspell.json](.cspell.json)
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
- [Lib/test/test_sys.py](Lib/test/test_sys.py)
- [README.md](README.md)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [crates/vm/build.rs](crates/vm/build.rs)
- [crates/vm/src/import.rs](crates/vm/src/import.rs)
- [crates/vm/src/stdlib/sys.rs](crates/vm/src/stdlib/sys.rs)
- [crates/vm/src/version.rs](crates/vm/src/version.rs)
- [crates/vm/src/vm/setting.rs](crates/vm/src/vm/setting.rs)
- [src/settings.rs](src/settings.rs)

</details>



## Purpose and Scope

The `rustpython-doc` crate extracts docstrings from CPython's built-in modules and C extension types, then embeds them at compile-time into RustPython's binary. This enables RustPython to provide accurate `__doc__` attributes and `help()` function output that matches CPython's behavior, without requiring manual maintenance of documentation strings for hundreds of built-in types and functions.

For information about other project infrastructure, see [Workspace and Crate Structure](7.1), [CI/CD and Release Process](7.4), and [Testing Infrastructure](7.3).

## System Architecture

The documentation generation system consists of three main stages: extraction from CPython, transformation into Rust code, and runtime access within RustPython.

Title: Documentation System Flow
```mermaid
graph TB
    subgraph "Source: CPython Installation"
        CPython["CPython 3.14.x<br/>C Extension Modules"]
        Builtins["Built-in Types<br/>(int, str, dict, etc.)"]
    end
    
    subgraph "Extraction Stage"
        GenScript["generate.py<br/>pydoc introspection"]
        JSON["platform-specific JSON<br/>linux.json / windows.json / darwin.json"]
    end
    
    subgraph "Transformation Stage"
        Workflow["update-doc-db.yml<br/>GitHub Action"]
        Merge["jq merge & format"]
        IncFile["data.inc.rs<br/>phf::phf_map!"]
    end
    
    subgraph "Runtime Stage"
        DocCrate["rustpython-doc crate<br/>static DB: phf::Map"]
        VM["RustPython VM<br/>__doc__ attributes"]
    end
    
    CPython --> GenScript
    Builtins --> GenScript
    GenScript --> JSON
    JSON --> Workflow
    Workflow --> Merge
    Merge --> IncFile
    IncFile --> DocCrate
    DocCrate --> VM
```

**Sources:** [crates/doc/generate.py:1-215](), [.github/workflows/update-doc-db.yml:1-96](), [crates/doc/src/lib.rs:1-13]()

## Documentation Extraction Process

The `generate.py` script interrogates a CPython installation to extract all available docstrings from built-in modules and types.

Title: generate.py Extraction Logic
```mermaid
graph TB
    subgraph "Module Discovery"
        StdLib["sys.stdlib_module_names"]
        Filter["Filter C Extensions<br/>is_c_extension()"]
        Ignore["IGNORED_MODULES<br/>(this, antigravity)"]
    end
    
    subgraph "Docstring Extraction"
        Traverse["traverse()<br/>recursive walk"]
        PyDoc["pydoc._getowndoc()"]
        Inspect["inspect module<br/>(isclass, isbuiltin, etc.)"]
    end
    
    subgraph "Output Generation"
        DocEntry["DocEntry<br/>(parts, raw_doc)"]
        CleanDoc["inspect.cleandoc()<br/>UNICODE_ESCAPE regex"]
        JSONOutput["platform.json<br/>key: doc mapping"]
    end
    
    StdLib --> Filter
    Filter --> Ignore
    Ignore --> Traverse
    
    Traverse --> Inspect
    Inspect --> PyDoc
    PyDoc --> DocEntry
    
    DocEntry --> CleanDoc
    CleanDoc --> JSONOutput
```

**Sources:** [crates/doc/generate.py:96-122](), [crates/doc/generate.py:125-170](), [crates/doc/generate.py:172-201]()

### Module Filtering

The script targets only C extension modules using multiple detection strategies:

| Detection Method | Implementation | File Reference |
|-----------------|----------------|----------------|
| Extension Loader | `isinstance(loader, ExtensionFileLoader)` | [crates/doc/generate.py:67-69]() |
| Source Inspection | `inspect.getsource()` raises exception | [crates/doc/generate.py:71-74]() |
| File Extension | Module file has `EXTENSION_SUFFIXES` | [crates/doc/generate.py:76-82]() |

Certain problematic modules are excluded via the `IGNORED_MODULES` set: `{"this", "antigravity"}` [crates/doc/generate.py:24]().

### Traversal Algorithm

The `traverse()` function recursively walks module hierarchies:

1. **Module Entry**: Each module becomes a top-level key (e.g., `"_asyncio"`)
2. **Class Discovery**: Uses `inspect.getmembers()` to find classes within modules
3. **Method Extraction**: Recursively extracts methods and properties from classes
4. **Ownership Filtering**: Only processes objects that belong to the current module via `is_child_of()` check

The function distinguishes between different object types using predicates from the `inspect` module: `ismodule`, `isclass`, `isbuiltin`, `isfunction`, `ismethod`, `ismethoddescriptor` [crates/doc/generate.py:131-166]().

**Sources:** [crates/doc/generate.py:125-170](), [crates/doc/generate.py:85-94]()

### Special Type Handling

Built-in iterator types that don't appear in standard modules are manually added:

```python
builtin_types = [
    type(None),
    type(bytearray().__iter__()),
    type(bytes().__iter__()),
    type(dict().__iter__()),
    type(dict().items()),
    # ... more iterator types
]
```

These types are extracted separately because they are not directly accessible through module introspection [crates/doc/generate.py:180-200]().

**Sources:** [crates/doc/generate.py:172-201]()

## Build-Time Embedding

The extracted documentation is transformed into a compile-time embedded Rust data structure using the `phf` (perfect hash function) crate.

Title: Data Transformation Pipeline
```mermaid
graph LR
    subgraph "Multi-Platform JSON"
        Linux["linux.json"]
        Windows["windows.json"]
        MacOS["darwin.json"]
    end
    
    subgraph "Merge Process"
        JQ["jq -s add<br/>--sort-keys"]
        Merged["merged.json"]
    end
    
    subgraph "Format for phf"
        Transform["jq to_entries<br/>key => value pairs"]
        RawEntries["raw_entries.txt"]
    end
    
    subgraph "Rust Source Generation"
        Template["phf::phf_map! {{<br/>...entries...<br/>}}"]
        DataInc["data.inc.rs"]
    end
    
    Linux --> JQ
    Windows --> JQ
    MacOS --> JQ
    JQ --> Merged
    Merged --> Transform
    Transform --> RawEntries
    RawEntries --> Template
    Template --> DataInc
```

**Sources:** [.github/workflows/update-doc-db.yml:67-87]()

### PHF Map Generation

The GitHub workflow transforms JSON into a Rust source file containing a `phf::Map`:

1. **Merge**: Combines JSON files from all three platforms using `jq -s "add" --sort-keys`
2. **Transform**: Converts to entry format: `"key" => "value",`
3. **Template**: Wraps entries in `phf::phf_map!` macro
4. **Header**: Adds generation metadata and spell-checker directive

The resulting file structure:

```rust
// data.inc.rs
pub static DB: phf::Map<&'static str, &'static str> = phf::phf_map! {
    "_abc" => "Module contains faster C implementation of abc.ABCMeta",
    "_abc._abc_init" => "Internal ABC helper for class set-up...",
    // ... thousands more entries
};
```

**Sources:** [crates/doc/src/data.inc.rs:1-7](), [.github/workflows/update-doc-db.yml:75-87]()

### Library Interface

The `rustpython-doc` crate provides a minimal interface:

| Symbol | Type | Purpose |
|--------|------|---------|
| `DB` | `phf::Map<&'static str, &'static str>` | Static documentation database |

The map is included via `include!("./data.inc.rs")` and exposed as a public static [crates/doc/src/lib.rs:1]().

**Sources:** [crates/doc/src/lib.rs:1-13](), [crates/doc/Cargo.toml:1-18]()

## CI/CD Automation

The documentation database is updated through a manual GitHub Actions workflow `update-doc-db.yml`.

Title: update-doc-db Workflow
```mermaid
graph TB
    subgraph "Workflow Trigger"
        Manual["workflow_dispatch<br/>Input: python-version"]
    end
    
    subgraph "Generate Job (Matrix)"
        Ubuntu["ubuntu-latest<br/>actions/setup-python"]
        Windows["windows-latest<br/>actions/setup-python"]
        MacOS["macos-latest<br/>actions/setup-python"]
        
        UbuntuGen["python generate.py<br/>→ linux.json"]
        WindowsGen["python generate.py<br/>→ win32.json"]
        MacOSGen["python generate.py<br/>→ darwin.json"]
        
        Ubuntu --> UbuntuGen
        Windows --> WindowsGen
        MacOS --> MacOSGen
    end
    
    subgraph "Merge Job"
        Download["actions/download-artifact<br/>merge-multiple: true"]
        JQMerge["jq merge & format"]
        Upload["actions/upload-artifact<br/>data.inc.rs"]
    end
    
    Manual --> Ubuntu
    Manual --> Windows
    Manual --> MacOS
    
    UbuntuGen --> Download
    WindowsGen --> Download
    MacOSGen --> Download
    
    Download --> JQMerge
    JQMerge --> Upload
```

**Sources:** [.github/workflows/update-doc-db.yml:19-96]()

### Workflow Configuration

The workflow supports manual execution with configurable Python version:

- **Trigger**: `workflow_dispatch` with `python-version` input (current default: `"v3.14.3"`) [.github/workflows/upgrade-pylib.lock.yml:47]()
- **Matrix Strategy**: Runs on `ubuntu-latest`, `windows-latest`, `macos-latest` [.github/workflows/update-doc-db.yml:25]()
- **Sparse Checkout**: Only checks out `crates/rustpython-doc` for efficiency [.github/workflows/update-doc-db.yml:32-35]()
- **Artifact Names**: `doc-db-{version}-{os}` pattern [.github/workflows/update-doc-db.yml:47]()

Each platform job executes `python ./generate.py` in the `crates/rustpython-doc` working directory, producing platform-specific JSON files [.github/workflows/update-doc-db.yml:45]().

### Merge Process

The merge job consolidates platform-specific artifacts:

1. **Download**: Retrieves all `doc-db-**` artifacts [.github/workflows/update-doc-db.yml:58-61]()
2. **Combine**: Uses `jq -s "add" --sort-keys` to merge JSON objects [.github/workflows/update-doc-db.yml:70]()
3. **Transform**: Applies `jq` pipeline to format for `phf` macro [.github/workflows/update-doc-db.yml:75-80]()
4. **Template**: Generates complete `data.inc.rs` with header comments [.github/workflows/update-doc-db.yml:82-87]()
5. **Upload**: Publishes final artifact for manual integration [.github/workflows/update-doc-db.yml:92-96]()

**Sources:** [.github/workflows/update-doc-db.yml:50-96]()

## Runtime Access

RustPython accesses the documentation database through the `rustpython-doc` crate dependency.

Title: Runtime Doc Lookup
```mermaid
graph TB
    subgraph "VM Integration"
        VMCrate["rustpython-vm"]
        DocDep["dependency: rustpython-doc"]
    end
    
    subgraph "Access Pattern"
        Lookup["rustpython_doc::DB.get(key)"]
        Key["Fully qualified name<br/>e.g. 'dict.items'"]
        Value["Option<&'static str><br/>docstring or None"]
    end
    
    subgraph "Usage Points"
        DocAttr["__doc__ attribute access"]
        HelpFunc["help() function"]
        Introspect["inspect module"]
    end
    
    VMCrate --> DocDep
    DocDep --> Lookup
    Key --> Lookup
    Lookup --> Value
    
    Value --> DocAttr
    Value --> HelpFunc
    Value --> Introspect
```

**Sources:** [crates/doc/src/lib.rs:1-13]()

### Lookup Mechanism

The `phf::Map` provides O(1) lookup with zero runtime overhead:

- **Key Format**: Fully qualified names using dot notation (e.g., `"_asyncio.Future.add_done_callback"`)
- **Return Type**: `Option<&'static str>` - returns `Some(doc)` if found, `None` otherwise [crates/doc/src/lib.rs:8-11]()
- **Memory**: All strings are embedded in the binary's `.rodata` section via `static DB` [crates/doc/src/data.inc.rs:5]()
- **Performance**: Perfect hash function ensures constant-time lookup

**Sources:** [crates/doc/src/data.inc.rs:5-7](), [crates/doc/src/lib.rs:1-13]()

## Licensing Considerations

The documentation content is extracted from CPython and therefore falls under the Python Software Foundation License Version 2. The `rustpython-doc` crate includes a separate `LICENSE` file (distinct from RustPython's MIT license) to properly attribute this content.

The license file includes:
- Full text of PSF License Version 2 [crates/doc/LICENSE:1-278]()
- Historical Python license information
- Zero-Clause BSD license for code examples in documentation

**Sources:** [crates/doc/LICENSE:1-278]()

## Configuration and Dependencies

### Crate Configuration

The `Cargo.toml` specifies minimal dependencies and special build configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `dependencies.phf` | workspace dependency | Perfect hash function for static map |
| `[lib] doctest` | `false` | Prevents crashes during doc testing |
| `codegen-units` | `1` | Release profile optimization for size |

**Sources:** [crates/doc/Cargo.toml:1-18](), [Cargo.toml:100-102]()

### Python Version Targeting

The system targets Python 3.14.x as specified in current project metadata and workflow configurations. This version determines which documentation is extracted and must match the Python version RustPython aims to implement [README.md:5](), [.github/workflows/upgrade-pylib.lock.yml:47]().

**Sources:** [README.md:5](), [.github/workflows/upgrade-pylib.lock.yml:47]()

---

# Page: WebAssembly Support

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile.bin](Dockerfile.bin)
- [Dockerfile.wasm](Dockerfile.wasm)
- [Lib/_dummy_os.py](Lib/_dummy_os.py)
- [wasm/.gitignore](wasm/.gitignore)
- [wasm/.prettierrc](wasm/.prettierrc)
- [wasm/README.md](wasm/README.md)
- [wasm/demo/package-lock.json](wasm/demo/package-lock.json)
- [wasm/demo/package.json](wasm/demo/package.json)
- [wasm/demo/snippets/fibonacci.py](wasm/demo/snippets/fibonacci.py)
- [wasm/demo/snippets/import_pypi.py](wasm/demo/snippets/import_pypi.py)
- [wasm/demo/snippets/mandelbrot.py](wasm/demo/snippets/mandelbrot.py)
- [wasm/demo/src/index.ejs](wasm/demo/src/index.ejs)
- [wasm/demo/src/style.css](wasm/demo/src/style.css)
- [wasm/demo/webpack.config.js](wasm/demo/webpack.config.js)
- [wasm/example/index.html](wasm/example/index.html)
- [wasm/notebook/package.json](wasm/notebook/package.json)
- [wasm/notebook/snippets/python-js-css/main.txt](wasm/notebook/snippets/python-js-css/main.txt)
- [wasm/notebook/snippets/python-js.txt](wasm/notebook/snippets/python-js.txt)
- [wasm/notebook/snippets/python-markdown-math.txt](wasm/notebook/snippets/python-markdown-math.txt)
- [wasm/notebook/src/editor.js](wasm/notebook/src/editor.js)
- [wasm/notebook/src/index.ejs](wasm/notebook/src/index.ejs)
- [wasm/notebook/src/index.js](wasm/notebook/src/index.js)
- [wasm/notebook/src/process.js](wasm/notebook/src/process.js)
- [wasm/notebook/src/style.css](wasm/notebook/src/style.css)
- [wasm/notebook/src/tools.js](wasm/notebook/src/tools.js)
- [wasm/notebook/webpack.config.js](wasm/notebook/webpack.config.js)

</details>



## Purpose and Scope

This document covers RustPython's WebAssembly compilation capabilities, including building for WASI runtimes and browser environments, deployment strategies, and the JavaScript interoperability layer. RustPython is designed to be highly portable, allowing the same Python code to run in standard CLI environments and within modern WebAssembly runtimes.

RustPython supports two distinct WebAssembly deployment models:
- **WASI target** (`wasm32-wasip1`): Standalone modules that run in WASI-compliant runtimes (like Wasmer or Wasmtime) for server-side or CLI usage.
- **Browser target**: JavaScript-integrated modules compiled with `wasm-pack` for in-browser Python execution.

For details on WASI deployment, see [WASI Deployment](#8.1). For details on browser integration, see [Browser Integration](#8.2).

## WebAssembly Architecture

RustPython's WebAssembly support bridges the gap between the Rust-implemented VM and the WebAssembly execution environment.

```mermaid
graph TB
    subgraph "RustPython Codebase"
        VM["rustpython-vm"]
        WasmCrate["crates/wasm/"]
        Stdlib["rustpython-stdlib"]
    end
    
    subgraph "WASI Environment"
        WASITarget["wasm32-wasip1"]
        WasiRuntime["WASI Runtime<br/>(Wasmer/Wasmtime)"]
        FrozenLib["Frozen Stdlib<br/>(freeze-stdlib)"]
    end
    
    subgraph "Browser Environment"
        WasmPack["wasm-pack"]
        JSAPI["JavaScript API<br/>(wasm-bindgen)"]
        BrowserDemos["Web Applications<br/>(demo/notebook)"]
    end
    
    VM --> WASITarget
    VM --> WasmPack
    WasmCrate --> WasmPack
    Stdlib --> FrozenLib
    
    WASITarget --> WasiRuntime
    FrozenLib --> WasiRuntime
    
    WasmPack --> JSAPI
    JSAPI --> BrowserDemos
```

**Sources:** [wasm/demo/package.json:1-40](), [wasm/notebook/webpack.config.js:1-73](), [Dockerfile.wasm:1-33]()

## WASI Deployment (wasm32-wasip1)

The `wasm32-wasip1` target produces a standalone WebAssembly module that conforms to the WebAssembly System Interface (WASI) specification. This target is suitable for server-side execution and CLI tools.

A key feature for WASI deployment is the `freeze-stdlib` flag. Because WASI environments may have restricted filesystem access, this feature bundles the Python standard library directly into the WASM binary.

For more details, see [WASI Deployment](#8.1).

**Sources:** [Dockerfile.wasm:14-14](), [wasm/demo/webpack.config.js:65-71]()

## Browser Integration

RustPython provides a rich integration for web browsers using `wasm-pack` and `wasm-bindgen`. This allows for bidirectional communication where JavaScript can call Python functions and vice-versa.

### Demo Applications
The project maintains two primary browser-based demonstrations:
1.  **Standard Demo**: A REPL-like interface for executing Python snippets [wasm/demo/src/index.ejs:1-85]().
2.  **Notebook**: A cell-based interactive environment supporting Python, Markdown, and Math (via KaTeX) [wasm/notebook/src/index.js:1-230]().

### Interoperability
Interoperability is handled via a dedicated WASM crate that exposes the VM to JavaScript. In the notebook environment, specific helper functions like `injectPython` and `handlePyError` are used to manage state and error reporting between the two languages [wasm/notebook/src/index.js:178-188]().

For more details, see [Browser Integration](#8.2).

**Sources:** [wasm/notebook/src/index.js:36-46](), [wasm/notebook/src/process.js:28-41](), [wasm/demo/webpack.config.js:1-73]()

## Build and Tooling

The build pipeline for WebAssembly involves several layers of tooling:
- **Rust Toolchain**: Compiles the core VM to `wasm32`.
- **wasm-pack**: Generates the JavaScript glue code and TypeScript definitions [Dockerfile.wasm:9-10]().
- **Webpack**: Bundles the generated WASM and JS with frontend assets like CodeMirror (for editing) and Xterm.js (for terminal emulation) [wasm/demo/package.json:14-23]().

### Webpack Configuration Example
The demo applications use `WasmPackPlugin` to automate the compilation of the Rust crates during the frontend build process.

```javascript
// wasm/demo/webpack.config.js:65-71
if (!env.noWasmPack) {
    config.plugins.push(
        new WasmPackPlugin({
            crateDirectory: path.join(__dirname, '../../crates/wasm'),
        }),
    );
}
```

**Sources:** [wasm/demo/webpack.config.js:65-71](), [wasm/demo/package.json:1-23](), [wasm/notebook/src/index.js:1-15]()

## Testing Infrastructure

RustPython ensures WebAssembly stability through automated CI jobs. These jobs run:
1.  **Browser Tests**: Automated UI tests using `geckodriver` and Firefox to verify the `wasm-pack` builds [wasm/demo/package.json:28-28]().
2.  **WASI Tests**: Running the Python suite within runtimes like `Wasmer`.

**Sources:** [wasm/demo/package.json:28-28](), [Dockerfile.wasm:25-25]()

---

# Page: WASI Deployment

# WASI Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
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
- [Dockerfile.bin](Dockerfile.bin)
- [Dockerfile.wasm](Dockerfile.wasm)
- [Lib/_dummy_os.py](Lib/_dummy_os.py)
- [README.md](README.md)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [wasm/.gitignore](wasm/.gitignore)
- [wasm/.prettierrc](wasm/.prettierrc)
- [wasm/README.md](wasm/README.md)
- [wasm/demo/package-lock.json](wasm/demo/package-lock.json)
- [wasm/demo/package.json](wasm/demo/package.json)
- [wasm/demo/snippets/fibonacci.py](wasm/demo/snippets/fibonacci.py)
- [wasm/demo/snippets/import_pypi.py](wasm/demo/snippets/import_pypi.py)
- [wasm/demo/snippets/mandelbrot.py](wasm/demo/snippets/mandelbrot.py)
- [wasm/demo/src/index.ejs](wasm/demo/src/index.ejs)
- [wasm/demo/src/style.css](wasm/demo/src/style.css)
- [wasm/demo/webpack.config.js](wasm/demo/webpack.config.js)
- [wasm/example/index.html](wasm/example/index.html)

</details>



## Purpose and Scope

This document describes how RustPython is compiled to WebAssembly System Interface (WASI) targets and deployed as standalone WebAssembly modules. WASI deployment enables RustPython to run in WASI-compliant runtimes like Wasmer and Wasmtime, suitable for server-side execution, CLI tools, and sandboxed environments.

For information about running RustPython in web browsers with JavaScript integration, see [Browser Integration](8.2).

---

## WASI Target Overview

RustPython supports compilation to the `wasm32-wasip1` target (formerly `wasm32-wasi`), producing self-contained WebAssembly modules that conform to the WASI specification. Unlike browser-targeted WebAssembly, WASI modules have access to system-level APIs like filesystem operations, environment variables, and standard I/O streams through a standardized interface.

### WASI Compilation and Execution Flow

```mermaid
graph TB
    subgraph "Build Phase"
        Source["RustPython Source Code<br/>(crates/vm, crates/stdlib)"]
        Cargo["cargo build<br/>--target wasm32-wasip1"]
        Features["Feature Flags<br/>freeze-stdlib<br/>stdlib"]
        WasmModule["rustpython.wasm<br/>Standalone WASI Module"]
    end
    
    subgraph "Runtime Phase"
        Wasmer["Wasmer Runtime<br/>wasmer run"]
        Wasmtime["Wasmtime Runtime<br/>wasmtime run"]
        Module["Loaded WASI Module"]
        WASI["WASI Interface<br/>Filesystem, stdio, env"]
        Host["Host System"]
    end
    
    subgraph "Distribution"
        WAPM["WAPM Registry<br/>wapm.io"]
        Install["wapm install rustpython"]
        RunWAPM["wapm run rustpython"]
    end
    
    Source --> Cargo
    Features --> Cargo
    Cargo --> WasmModule
    
    WasmModule --> Wasmer
    WasmModule --> Wasmtime
    WasmModule --> WAPM
    
    Wasmer --> Module
    Wasmtime --> Module
    
    Module --> WASI
    WASI --> Host
    
    WAPM --> Install
    Install --> RunWAPM
    RunWAPM --> Module
```

**Sources:** [README.md:110-144](), [.github/workflows/release.yml:87-113](), [Cargo.toml:12-31]()

---

## Build Configuration

### Target and Feature Flags

The WASI build requires specific Rust target configuration and feature flags. The `wasm32-wasip1` target is the primary WASI target supported by RustPython.

| Feature Flag | Purpose | Requirement |
|--------------|---------|-------------|
| `freeze-stdlib` | Embeds Python standard library into WASM binary | Recommended for standalone modules [Cargo.toml:21]() |
| `stdlib` | Enables Rust-implemented standard library modules | Required for core functionality [Cargo.toml:19]() |
| `importlib` | Enables the import machinery | Required [Cargo.toml:16]() |
| `encodings` | Enables Python encodings | Required [Cargo.toml:17]() |
| `--no-default-features` | Disables default features incompatible with WASI | Required for minimal WASI footprint |

**Sources:** [Cargo.toml:12-31](), [README.md:117-118](), [.github/workflows/ci.yaml:22-23]()

### Build Commands

The standard WASI build command produces a self-contained `.wasm` file.

```bash
cargo build --target wasm32-wasip1 \
  --no-default-features \
  --features freeze-stdlib,stdlib \
  --release
```

**Sources:** [README.md:117-118](), [README.md:140-142]()

#### Prerequisites

Before building, ensure the WASI target is installed:

```bash
rustup target add wasm32-wasip1
```

**Sources:** [README.md:143-143](), [.github/workflows/release.yml:100-100]()

---

## Runtime Execution

### Wasmer Runtime

Wasmer is a leading WebAssembly runtime that supports WASI. RustPython WASI modules can be executed using Wasmer with filesystem access.

```mermaid
graph TB
    subgraph "Wasmer Execution"
        WasmerCmd["wasmer run<br/>--dir 'pwd'"]
        WasmFile["rustpython.wasm"]
        PythonScript["Python Script Path"]
        
        Runtime["Wasmer Runtime"]
        Interpreter["rustpython-vm<br/>Running in WASI"]
        FS["Host Filesystem<br/>Mounted via --dir"]
        
        WasmerCmd --> Runtime
        WasmFile --> Runtime
        PythonScript --> Runtime
        
        Runtime --> Interpreter
        Runtime --> FS
        
        Interpreter -->|"Read/Write"| FS
    end
```

**Sources:** [README.md:120-124](), [.github/workflows/ci.yaml:133-138]()

#### Wasmer Execution Example

Run a Python snippet:
```bash
wasmer run --dir `pwd` -- target/wasm32-wasip1/release/rustpython.wasm `pwd`/extra_tests/snippets/stdlib_random.py
```

The `--dir` flag grants the WASI module permission to access the specified directory on the host filesystem.

**Sources:** [README.md:123-124]()

### Wasmtime Runtime

Wasmtime is another WASI-compliant runtime developed by the Bytecode Alliance. RustPython WASI modules are compatible with Wasmtime.

**Sources:** [README.md:112-113]()

---

## WAPM Distribution

### WebAssembly Package Manager

WAPM (WebAssembly Package Manager) is a package registry for WebAssembly modules. RustPython is published to WAPM for easy installation.

```bash
$ wapm install rustpython
$ wapm run rustpython
>>>>> 2+2
4
```

**Sources:** [README.md:126-133]()

---

## Frozen Standard Library

### freeze-stdlib Feature

The `freeze-stdlib` feature flag is critical for WASI deployment. When enabled, it embeds the entire Python standard library (from the `Lib/` directory) directly into the WebAssembly binary at compile time.

| Configuration | Stdlib Location | Binary Size | Deployment Complexity |
|---------------|----------------|-------------|----------------------|
| Without `freeze-stdlib` | External filesystem required | Smaller | High (requires Lib/ directory) |
| With `freeze-stdlib` | Embedded in .wasm | Larger | Low (single file) |

**Benefits:**
- **Single-file deployment**: No need to distribute the `Lib/` directory separately.
- **Simplified distribution**: Easier to package and distribute via WAPM or as a standalone binary.
- **Predictable behavior**: Standard library is always available regardless of host filesystem configuration.

**Sources:** [Cargo.toml:21-21](), [README.md:140-143](), [crates/vm/Cargo.toml:20-20]()

---

## CI/CD Integration

### Release Automation

The release workflow builds WASI binaries for distribution on a weekly schedule or via manual trigger.

```mermaid
graph TB
    subgraph "Release Workflow: build-wasm Job"
        Schedule["Weekly Schedule<br/>(Mon 9 AM UTC)"]
        BuildWasm["cargo build --target wasm32-wasip1<br/>--features freeze-stdlib,stdlib"]
        Rename["Rename to<br/>rustpython-release-wasm32-wasip1.wasm"]
        Upload["Upload Artifact<br/>actions/upload-artifact@v7"]
        Release["Create GitHub Release<br/>gh release create"]
    end
    
    Schedule --> BuildWasm
    BuildWasm --> Rename
    Rename --> Upload
    Upload --> Release
```

**Sources:** [.github/workflows/release.yml:5-6](), [.github/workflows/release.yml:87-113](), [.github/workflows/release.yml:189-196]()

#### Build Environment in CI

The `build-wasm` job in the release workflow:
1. Checks out the source code.
2. Installs the `stable` Rust toolchain with the `wasm32-wasip1` target.
3. Builds the release binary using `freeze-stdlib` to ensure a portable WASM module.
4. Uploads the resulting `.wasm` file as a build artifact.

**Sources:** [.github/workflows/release.yml:94-113]()

### Continuous Integration Testing

The CI pipeline includes a check for compilation without `host_env`, which is essential for sandboxed WASI environments.

```bash
cargo check -p rustpython-vm --no-default-features --features compiler
cargo check -p rustpython-stdlib --no-default-features --features compiler
cargo build --no-default-features --features stdlib,importlib,stdio,encodings,freeze-stdlib
```

**Sources:** [.github/workflows/ci.yaml:126-131]()

---

## Troubleshooting

### Common Build Issues

**Missing Target:**
If the build fails with an error about the standard library not being found for the target, ensure the target is added:
`rustup target add wasm32-wasip1`

**Standard Library Missing at Runtime:**
If the interpreter starts but cannot find modules like `os` or `sys`, ensure the `freeze-stdlib` feature was enabled during compilation. If not using `freeze-stdlib`, the `RUSTPYTHONPATH` environment variable must be set to point to the `Lib/` directory.

**Sources:** [README.md:140-143](), [README.md:57-59]()

---

# Page: Browser Integration

# Browser Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile.bin](Dockerfile.bin)
- [Dockerfile.wasm](Dockerfile.wasm)
- [Lib/_dummy_os.py](Lib/_dummy_os.py)
- [Lib/_dummy_thread.py](Lib/_dummy_thread.py)
- [Lib/functools.py](Lib/functools.py)
- [Lib/reprlib.py](Lib/reprlib.py)
- [Lib/test/test_reprlib.py](Lib/test/test_reprlib.py)
- [extra_tests/requirements.txt](extra_tests/requirements.txt)
- [extra_tests/test_snippets.py](extra_tests/test_snippets.py)
- [wasm/.gitignore](wasm/.gitignore)
- [wasm/.prettierrc](wasm/.prettierrc)
- [wasm/README.md](wasm/README.md)
- [wasm/demo/package-lock.json](wasm/demo/package-lock.json)
- [wasm/demo/package.json](wasm/demo/package.json)
- [wasm/demo/snippets/fibonacci.py](wasm/demo/snippets/fibonacci.py)
- [wasm/demo/snippets/import_pypi.py](wasm/demo/snippets/import_pypi.py)
- [wasm/demo/snippets/mandelbrot.py](wasm/demo/snippets/mandelbrot.py)
- [wasm/demo/src/index.ejs](wasm/demo/src/index.ejs)
- [wasm/demo/src/index.js](wasm/demo/src/index.js)
- [wasm/demo/src/style.css](wasm/demo/src/style.css)
- [wasm/demo/webpack.config.js](wasm/demo/webpack.config.js)
- [wasm/example/index.html](wasm/example/index.html)
- [wasm/notebook/package.json](wasm/notebook/package.json)
- [wasm/notebook/snippets/python-js-css/main.txt](wasm/notebook/snippets/python-js-css/main.txt)
- [wasm/notebook/snippets/python-js.txt](wasm/notebook/snippets/python-js.txt)
- [wasm/notebook/snippets/python-markdown-math.txt](wasm/notebook/snippets/python-markdown-math.txt)
- [wasm/notebook/src/editor.js](wasm/notebook/src/editor.js)
- [wasm/notebook/src/index.ejs](wasm/notebook/src/index.ejs)
- [wasm/notebook/src/index.js](wasm/notebook/src/index.js)
- [wasm/notebook/src/process.js](wasm/notebook/src/process.js)
- [wasm/notebook/src/style.css](wasm/notebook/src/style.css)
- [wasm/notebook/src/tools.js](wasm/notebook/src/tools.js)
- [wasm/notebook/webpack.config.js](wasm/notebook/webpack.config.js)
- [wasm/tests/.gitignore](wasm/tests/.gitignore)
- [wasm/tests/conftest.py](wasm/tests/conftest.py)
- [wasm/tests/requirements.txt](wasm/tests/requirements.txt)
- [wasm/tests/test_demo.py](wasm/tests/test_demo.py)
- [wasm/tests/test_exec_mode.py](wasm/tests/test_exec_mode.py)
- [wasm/tests/test_inject_module.py](wasm/tests/test_inject_module.py)

</details>



This page documents how RustPython is compiled to WebAssembly for use in web browsers, including the JavaScript API, demo applications, and bidirectional communication via `wasm-bindgen`. This integration allows Python code to run natively in the browser while interacting with JavaScript objects and DOM APIs.

Sources: [wasm/demo/package.json:4-4](), [wasm/demo/src/index.js:15-21]()

## Build System

### wasm-pack Build Process

The browser build uses `wasm-pack` to compile the Rust source into a WebAssembly module and generate the necessary JavaScript glue code. The build process is integrated into the frontend toolchain using the `@wasm-tool/wasm-pack-plugin` for Webpack.

```mermaid
graph TB
    subgraph "Build Input"
        RustSource["Rust Source Code<br/>crates/wasm/src/"]
        WasmCrate["wasm crate<br/>crates/wasm/Cargo.toml"]
    end
    
    subgraph "wasm-pack Build"
        WasmPack["wasm-pack build"]
        Compile["cargo build<br/>--target wasm32-unknown-unknown"]
        BindGen["wasm-bindgen<br/>JS Bindings Generation"]
    end
    
    subgraph "Frontend Pipeline"
        Webpack["Webpack Bundle<br/>wasm/demo/webpack.config.js"]
        JSIndex["Entry Point<br/>wasm/demo/src/index.js"]
        Styles["CSS/Assets<br/>wasm/demo/src/style.css"]
    end
    
    subgraph "Output Artifacts"
        WASMModule["rustpython_wasm_bg.wasm"]
        JSGlue["rustpython_wasm.js"]
        DistBundle["Distribution Bundle<br/>wasm/demo/dist/"]
    end
    
    RustSource --> WasmPack
    WasmCrate --> WasmPack
    
    WasmPack --> Compile
    Compile --> BindGen
    BindGen --> WASMModule
    BindGen --> JSGlue
    
    JSGlue --> Webpack
    JSIndex --> Webpack
    Styles --> Webpack
    
    Webpack --> DistBundle
```

**Build Configuration**

The build is orchestrated by Webpack, which handles both the Rust compilation (via the plugin) and the frontend asset bundling.

| Component | Location | Purpose |
|-----------|----------|---------|
| Webpack Config | `wasm/demo/webpack.config.js` | Orchestrates the build and aliases the `rustpython` package. |
| Wasm Pack Plugin | `wasm/demo/webpack.config.js:67-70` | Triggers the Rust build for the `crates/wasm` crate. |
| Package Manifest | `wasm/demo/package.json` | Defines build scripts (`dev`, `build`, `dist`). |
| WASM API | `crates/wasm/src/` | Contains the `wasm-bindgen` exports for JS. |

Sources: [wasm/demo/webpack.config.js:65-71](), [wasm/demo/package.json:24-29]()

## JavaScript API

### Bidirectional Communication

RustPython facilitates bidirectional communication between Python and JavaScript. JavaScript functions can be passed into the Python environment, and Python values can be returned to JavaScript.

```mermaid
graph LR
    subgraph "JavaScript Environment"
        JSVars["js_vars Object"]
        JSFunc["JS Functions"]
        JSPromise["Promises/Async"]
    end
    
    subgraph "RustPython VM"
        PyExec["pyExec / pyEval"]
        PyScope["Python Globals"]
        BrowserMod["browser Module"]
    end
    
    JSVars -- "Passed via options.vars" --> PyScope
    JSFunc -- "Callable from Python" --> PyScope
    PyExec -- "Returns Serialized JSON" --> JSVars
    BrowserMod -- "Accesses Browser APIs" --> JSVars
```

**Type Marshaling Rules**

Values passed between JS and Python are generally serialized to ensure compatibility, though the underlying `wasm-bindgen` handles the low-level memory mapping.

- **JavaScript to Python**: Values provided in the `vars` object of `pyExec` or `pyEval` become available in Python as `js_vars`. Functions passed this way receive positional arguments as arguments and keyword arguments as the `this` context.
- **Python to JavaScript**: Objects returned from Python must be serializable (e.g., via `json.dumps` logic internally) to be consumed by JavaScript.

Sources: [wasm/demo/src/index.ejs:34-67](), [wasm/notebook/src/index.js:178-182]()

### Core API Functions

The JavaScript API exported by the `rustpython` WASM module includes several key execution functions:

| Function | Purpose |
|----------|---------|
| `pyExec(code, options)` | Executes Python code. Supports `stdout` redirection (string selector or callback) and variable injection via `options.vars`. |
| `pyEval(code, options)` | Evaluates a Python expression and returns the result. |
| `pyExecSingle(code, options)` | Executes a single Python statement, often used for REPL-style interaction. |
| `vmStore.init(id)` | Initializes a persistent VM instance (used in the terminal and notebook demos). |

Sources: [wasm/demo/src/index.js:63-73](), [wasm/demo/src/index.js:160-162](), [wasm/demo/src/index.ejs:34-43]()

## Demo Applications

### Standard Demo (`wasm/demo/`)

The standard demo provides a split-screen interface with a code editor (CodeMirror), a standard output console, and an interactive Xterm.js terminal.

- **Editor Integration**: Uses CodeMirror with Python language support.
- **Terminal**: Implements a REPL using `xterm` and `xterm-readline`. It manages a persistent VM via `rp.vmStore.init('term_vm')`.
- **Stdout Redirection**: Python `print()` calls are captured and routed to either the console textarea or the terminal display.

**Implementation Details:**
- **Entry Point**: `wasm/demo/src/index.js`
- **Terminal Setup**: [wasm/demo/src/index.js:103-110]()
- **Persistent VM**: [wasm/demo/src/index.js:160-162]()

Sources: [wasm/demo/src/index.js:38-51](), [wasm/demo/package.json:7-12]()

### Notebook Demo (`wasm/notebook/`)

The notebook demo (inspired by Iodide) allows for multi-language "cells" (Python, JS, Markdown, CSS) within a single document.

- **Multi-Buffer System**: Manages different buffers for different languages.
- **Cell Execution**: 
    - **Python**: Executed via a dedicated `notebook_vm`.
    - **Markdown/Math**: Rendered into the DOM using `renderMarkdown` and `renderMath`.
    - **CSS**: Dynamically injected into the document `<head>`.
- **Bidirectional Helpers**: Exposes `injectPython` to the window, allowing JS to push data into the Python scope.

**Implementation Details:**
- **VM Initialization**: [wasm/notebook/src/index.js:175-175]()
- **Scope Injection**: [wasm/notebook/src/index.js:178-182]()
- **Output Handling**: [wasm/notebook/src/index.js:189-193]()

Sources: [wasm/notebook/src/index.js:85-120](), [wasm/notebook/src/index.js:148-170]()

## Browser-Specific Modules

RustPython includes a built-in `browser` module (implemented in the WASM crate) to provide Pythonic access to Web APIs.

| Python Function | Browser API |
|-----------------|-------------|
| `browser.alert(msg)` | `window.alert()` |
| `browser.confirm(msg)` | `window.confirm()` |
| `browser.prompt(msg)` | `window.prompt()` |
| `browser.fetch(url)` | `window.fetch()` |
| `browser.request_animation_frame(cb)` | `window.requestAnimationFrame()` |

Sources: [wasm/demo/src/index.ejs:70-74](), [wasm/demo/snippets/mandelbrot.py:39-53]()

## Integration and Testing

The integration is verified through a suite of Python tests that run against the compiled WASM module using Selenium.

- **Test Suite**: Located in `wasm/tests/`.
- **Dependencies**: Requires `pytest` and `selenium`.
- **CI Workflow**: The build and test process is automated. The `test` script in `wasm/demo/package.json` triggers a production build followed by the `pytest` suite.

Sources: [wasm/demo/package.json:28-28](), [wasm/tests/test_demo.py:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cspell.dict/cpython.txt](.cspell.dict/cpython.txt)
- [.cspell.dict/python-more.txt](.cspell.dict/python-more.txt)
- [.cspell.dict/rust-more.txt](.cspell.dict/rust-more.txt)
- [.cspell.json](.cspell.json)
- [.github/aw/actions-lock.json](.github/aw/actions-lock.json)
- [.github/dependabot.yml](.github/dependabot.yml)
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
- [Lib/_opcode_metadata.py](Lib/_opcode_metadata.py)
- [Lib/test/test__opcode.py](Lib/test/test__opcode.py)
- [Lib/test/test_compile.py](Lib/test/test_compile.py)
- [Lib/test/test_context.py](Lib/test/test_context.py)
- [Lib/test/test_dis.py](Lib/test/test_dis.py)
- [Lib/test/test_os.py](Lib/test/test_os.py)
- [Lib/test/test_peepholer.py](Lib/test/test_peepholer.py)
- [Lib/test/test_posix.py](Lib/test/test_posix.py)
- [Lib/test/test_sys.py](Lib/test/test_sys.py)
- [README.md](README.md)
- [crates/codegen/Cargo.toml](crates/codegen/Cargo.toml)
- [crates/codegen/src/compile.rs](crates/codegen/src/compile.rs)
- [crates/codegen/src/ir.rs](crates/codegen/src/ir.rs)
- [crates/codegen/src/lib.rs](crates/codegen/src/lib.rs)
- [crates/codegen/src/symboltable.rs](crates/codegen/src/symboltable.rs)
- [crates/compiler-core/src/bytecode.rs](crates/compiler-core/src/bytecode.rs)
- [crates/compiler-core/src/bytecode/instruction.rs](crates/compiler-core/src/bytecode/instruction.rs)
- [crates/compiler-core/src/bytecode/oparg.rs](crates/compiler-core/src/bytecode/oparg.rs)
- [crates/compiler-core/src/marshal.rs](crates/compiler-core/src/marshal.rs)
- [crates/derive-impl/Cargo.toml](crates/derive-impl/Cargo.toml)
- [crates/derive-impl/src/compile_bytecode.rs](crates/derive-impl/src/compile_bytecode.rs)
- [crates/derive-impl/src/error.rs](crates/derive-impl/src/error.rs)
- [crates/derive-impl/src/lib.rs](crates/derive-impl/src/lib.rs)
- [crates/derive-impl/src/pypayload.rs](crates/derive-impl/src/pypayload.rs)
- [crates/host_env/Cargo.toml](crates/host_env/Cargo.toml)
- [crates/host_env/src/fcntl.rs](crates/host_env/src/fcntl.rs)
- [crates/host_env/src/lib.rs](crates/host_env/src/lib.rs)
- [crates/host_env/src/msvcrt.rs](crates/host_env/src/msvcrt.rs)
- [crates/host_env/src/nt.rs](crates/host_env/src/nt.rs)
- [crates/host_env/src/os.rs](crates/host_env/src/os.rs)
- [crates/host_env/src/posix.rs](crates/host_env/src/posix.rs)
- [crates/host_env/src/signal.rs](crates/host_env/src/signal.rs)
- [crates/host_env/src/time.rs](crates/host_env/src/time.rs)
- [crates/host_env/src/winapi.rs](crates/host_env/src/winapi.rs)
- [crates/jit/Cargo.toml](crates/jit/Cargo.toml)
- [crates/jit/src/instructions.rs](crates/jit/src/instructions.rs)
- [crates/jit/tests/common.rs](crates/jit/tests/common.rs)
- [crates/stdlib/Cargo.toml](crates/stdlib/Cargo.toml)
- [crates/stdlib/src/_opcode.rs](crates/stdlib/src/_opcode.rs)
- [crates/stdlib/src/contextvars.rs](crates/stdlib/src/contextvars.rs)
- [crates/stdlib/src/multiprocessing.rs](crates/stdlib/src/multiprocessing.rs)
- [crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap](crates/stdlib/src/snapshots/rustpython_stdlib___opcode__tests__nested_double_async_with.snap)
- [crates/stdlib/src/socket.rs](crates/stdlib/src/socket.rs)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [crates/vm/build.rs](crates/vm/build.rs)
- [crates/vm/src/builtins/code.rs](crates/vm/src/builtins/code.rs)
- [crates/vm/src/builtins/descriptor.rs](crates/vm/src/builtins/descriptor.rs)
- [crates/vm/src/builtins/function.rs](crates/vm/src/builtins/function.rs)
- [crates/vm/src/builtins/object.rs](crates/vm/src/builtins/object.rs)
- [crates/vm/src/builtins/type.rs](crates/vm/src/builtins/type.rs)
- [crates/vm/src/class.rs](crates/vm/src/class.rs)
- [crates/vm/src/frame.rs](crates/vm/src/frame.rs)
- [crates/vm/src/gc_state.rs](crates/vm/src/gc_state.rs)
- [crates/vm/src/import.rs](crates/vm/src/import.rs)
- [crates/vm/src/intern.rs](crates/vm/src/intern.rs)
- [crates/vm/src/object/core.rs](crates/vm/src/object/core.rs)
- [crates/vm/src/object/traverse_object.rs](crates/vm/src/object/traverse_object.rs)
- [crates/vm/src/signal.rs](crates/vm/src/signal.rs)
- [crates/vm/src/stdlib/nt.rs](crates/vm/src/stdlib/nt.rs)
- [crates/vm/src/stdlib/os.rs](crates/vm/src/stdlib/os.rs)
- [crates/vm/src/stdlib/posix.rs](crates/vm/src/stdlib/posix.rs)
- [crates/vm/src/stdlib/sys.rs](crates/vm/src/stdlib/sys.rs)
- [crates/vm/src/stdlib/time.rs](crates/vm/src/stdlib/time.rs)
- [crates/vm/src/types/slot.rs](crates/vm/src/types/slot.rs)
- [crates/vm/src/types/slot_defs.rs](crates/vm/src/types/slot_defs.rs)
- [crates/vm/src/version.rs](crates/vm/src/version.rs)
- [crates/vm/src/vm/interpreter.rs](crates/vm/src/vm/interpreter.rs)
- [crates/vm/src/vm/mod.rs](crates/vm/src/vm/mod.rs)
- [crates/vm/src/vm/setting.rs](crates/vm/src/vm/setting.rs)
- [crates/vm/src/vm/thread.rs](crates/vm/src/vm/thread.rs)
- [extra_tests/snippets/syntax_forbidden_name.py](extra_tests/snippets/syntax_forbidden_name.py)
- [src/settings.rs](src/settings.rs)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the RustPython project. It is intended to help onboarding engineers navigate the interaction between Python's high-level semantics and the underlying Rust implementation.

## Core VM Concepts

### VirtualMachine (VM)
The central orchestrator of the Python runtime. It manages the global state, including the object system, active frames, and the shared `Context`.
*   **Implementation**: `VirtualMachine` struct in [crates/vm/src/vm/mod.rs:136-150]().
*   **Role**: Handles exception propagation, signal processing, and provides access to built-in types.

### Context
A shared, immutable (after initialization) set of core Python objects and types that are used across the VM.
*   **Implementation**: `Context` struct in [crates/vm/src/vm/mod.rs:50-60]().
*   **Role**: Holds references to common constants like `None`, `True`, `False`, and all built-in types (e.g., `int`, `str`, `type`).

### Frame
Represents an execution context for a Python code object. It contains the local variables, evaluation stack, and instruction pointer.
*   **Implementation**: `Frame` struct in [crates/vm/src/builtins/frame.rs:100-115]() (represented as `FrameRef` in most VM logic [crates/vm/src/frame.rs:56-56]()).
*   **Role**: Executes bytecode via the main interpreter loop.

### LocalsPlus
A memory-optimized structure that combines Python local variables and the evaluation stack into a single contiguous allocation.
*   **Implementation**: `LocalsPlus` in [crates/vm/src/frame.rs:133-140]().
*   **Data Layout**: Slots `[0..nlocalsplus)` are for variables, and `[nlocalsplus..)` serve as the evaluation stack [crates/vm/src/frame.rs:123-132]().

### DataStack
A thread-local memory region used to allocate `LocalsPlus` storage for standard function calls to avoid heap allocations.
*   **Implementation**: `vm.datastack_push` and `vm.datastack_pop` in [crates/vm/src/frame.rs:181-192]().

### Stop-The-World (STW)
A mechanism to pause all executing Python threads to perform global operations, such as certain Garbage Collection phases or signal handling.
*   **Implementation**: Found in the threading model logic [crates/vm/src/vm/thread.rs:10-25]().

---

## Compiler and Bytecode

### CodeObject
The result of compiling Python source code. It contains the executable bytecode instructions, constants, and variable names.
*   **Implementation**: `PyCode` in [crates/vm/src/builtins/code.rs:20-40]() and the serializable `CodeObject` in [crates/compiler-core/src/bytecode.rs:50-70]().

### Instruction & Opcode
An `Instruction` consists of an `Opcode` and an optional `OpArg`.
*   **Implementation**: `Instruction` in [crates/compiler-core/src/bytecode/instruction.rs:89-96]().
*   **Opcodes**: Defined via the `define_opcodes!` macro [crates/compiler-core/src/bytecode/instruction.rs:7-19]().

### SymbolTable
A structure generated during the compilation pass that maps names to their scopes (Local, Global, Cell, or Free).
*   **Implementation**: `SymbolTable` in [crates/codegen/src/symboltable.rs:50-65]().
*   **Usage**: Used by the `Compiler` to decide which opcodes to emit (e.g., `LOAD_FAST` vs `LOAD_DEREF`) [crates/codegen/src/compile.rs:154-160]().

### FBlock (Frame Block)
A structure used during compilation to track control flow blocks that require cleanup, such as `try-finally` or `with` statements.
*   **Implementation**: `FBlockInfo` and `FBlockType` in [crates/codegen/src/compile.rs:86-142]().

---

## Object System

### PyObject & PyRef
`PyObject` is the base header for all Python objects. `PyRef<T>` is a reference-counted pointer to a specific payload type `T`.
*   **Implementation**: [crates/vm/src/object/core.rs:100-120]().

### PyPayload
A trait implemented by Rust structs that can act as the data for a Python object (e.g., `PyInt`, `PyStr`).
*   **Implementation**: [crates/vm/src/object/core.rs:50-60]().

### Slots
Function pointers in the `PyType` that implement standard Python protocols (e.g., `tp_new`, `tp_call`, `tp_getattro`).
*   **Implementation**: `PyTypeSlots` in [crates/vm/src/types/slot.rs:10-30]().

---

## Tooling and Features

### Freeze-Stdlib
A feature that bundles the Python standard library (`Lib/`) into the Rust binary as serialized bytecode.
*   **Configuration**: `freeze-stdlib` flag in [Cargo.toml:21-21]().
*   **Usage**: Essential for WASI deployments where a file system might not be available [README.md:117-117]().

### JIT (Just-In-Time)
An experimental compiler that translates Python bytecode into native machine code using Cranelift.
*   **Configuration**: `jit` feature flag in [Cargo.toml:22-22]().
*   **Implementation**: `crates/jit/src/instructions.rs` [crates/jit/src/instructions.rs:1-20]().

---

## System Mapping Diagrams

### Execution Flow: Source to Machine
This diagram maps the natural language concept of "running code" to the specific code entities involved in the pipeline.

Title: Execution Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Source["Python Script (.py)"]
        Exec["Execution"]
    end

    subgraph "Code Entity Space"
        Parser["ruff_python_parser"]
        AST["ruff_python_ast"]
        Compiler["rustpython_codegen::compile::Compiler"]
        BC["CodeObject (Bytecode)"]
        VM["rustpython_vm::VirtualMachine"]
        Frame["rustpython_vm::frame::Frame"]
    end

    Source --> Parser
    Parser --> AST
    AST --> Compiler
    Compiler --> BC
    BC --> VM
    VM --> Frame
    Frame --> Exec
```
**Sources**: [crates/codegen/src/compile.rs:154-175](), [crates/vm/src/vm/mod.rs:136-150](), [README.md:41-55]().

### Object Model: Python vs Rust Representation
This diagram bridges how Python objects are perceived by a user versus how they are structured in the Rust source.

Title: Object System Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        PyObj["Python Object (e.g. 42)"]
        PyType["Python Type (e.g. 'int')"]
    end

    subgraph "Code Entity Space"
        CoreObj["rustpython_vm::PyObject"]
        Payload["rustpython_vm::builtins::PyInt"]
        TypeObj["rustpython_vm::builtins::PyType"]
        Slots["rustpython_vm::types::slot::PyTypeSlots"]
    end

    PyObj -- "is represented by" --> CoreObj
    CoreObj -- "contains data" --> Payload
    PyType -- "is defined by" --> TypeObj
    TypeObj -- "implements behavior via" --> Slots
```
**Sources**: [crates/vm/src/object/core.rs:100-120](), [crates/vm/src/types/slot.rs:10-30](), [crates/vm/src/builtins/type.rs:20-40]().

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **MRO** | Method Resolution Order | The order in which classes are searched for a method [crates/vm/src/builtins/type.rs:150-160](). |
| **AST** | Abstract Syntax Tree | The intermediate representation of Python code [crates/codegen/src/compile.rs:25-27](). |
| **STW** | Stop The World | Multi-threading synchronization [crates/vm/src/vm/thread.rs:15-20](). |
| **IR** | Intermediate Representation | Internal bytecode/control flow graph format [crates/codegen/src/ir.rs:1-10](). |
| **CAPI** | C-API | Compatibility layer for CPython C extensions [Cargo.toml:13-13](). |

**Sources**: [Cargo.toml:1-150](), [crates/codegen/src/compile.rs:1-100](), [crates/vm/src/frame.rs:1-150](), [README.md:1-150]().