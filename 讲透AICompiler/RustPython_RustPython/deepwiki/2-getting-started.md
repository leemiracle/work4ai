<!-- source: DeepWiki mcp.deepwiki.com · repo RustPython/RustPython · page 2 Getting Started · fetched 2026-11-17 -->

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

