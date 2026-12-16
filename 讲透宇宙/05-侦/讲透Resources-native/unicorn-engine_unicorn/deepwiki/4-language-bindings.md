<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 4 Language Bindings · fetched 2026-11-16 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Cargo.toml](Cargo.toml)
- [bindings/Makefile](bindings/Makefile)
- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj](bindings/dotnet/UnicornEngine/UnicornEngine.fsproj)
- [bindings/dotnet/UnicornSamples/UnicornSamples.csproj](bindings/dotnet/UnicornSamples/UnicornSamples.csproj)
- [bindings/go/Makefile](bindings/go/Makefile)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/haskell/README.TXT](bindings/haskell/README.TXT)
- [bindings/haskell/Setup.hs](bindings/haskell/Setup.hs)
- [bindings/haskell/samples/SampleArm.hs](bindings/haskell/samples/SampleArm.hs)
- [bindings/haskell/samples/SampleArm64.hs](bindings/haskell/samples/SampleArm64.hs)
- [bindings/haskell/samples/SampleM68k.hs](bindings/haskell/samples/SampleM68k.hs)
- [bindings/haskell/samples/SampleMips.hs](bindings/haskell/samples/SampleMips.hs)
- [bindings/haskell/samples/SampleSparc.hs](bindings/haskell/samples/SampleSparc.hs)
- [bindings/java/pom.xml](bindings/java/pom.xml)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/Makefile](bindings/ruby/Makefile)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/version.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [build.zig.zon](build.zig.zon)

</details>



This document provides an overview of the language bindings available for Unicorn Engine, explaining the system for synchronizing constants and the high-level architecture of the various wrappers. For details on the underlying C API, see [Core API](#2).

## Overview

Unicorn Engine is designed with a core-and-shell model where the primary logic resides in a native C library. To enable developers to use Unicorn in their preferred environments, the project maintains several language bindings. These bindings wrap the native `libunicorn` and provide idiomatic interfaces for CPU emulation.

```mermaid
flowchart TD
    subgraph "Core C Library"
        UnicornCore["libunicorn (C)"]
    end
    
    subgraph "Language Bindings"
        Python["Python Binding"]
        Go["Go Binding"]
        Rust["Rust Binding"]
        Java["Java Binding"]
        Ruby["Ruby Binding"]
        DotNet[".NET Binding"]
        Pascal["Pascal Binding"]
        Zig["Zig Binding"]
    end
    
    UnicornCore --> Python
    UnicornCore --> Go
    UnicornCore --> Rust
    UnicornCore --> Java
    UnicornCore --> Ruby
    UnicornCore --> DotNet
    UnicornCore --> Pascal
    UnicornCore --> Zig
```

Sources: [CMakeLists.txt:72-89](), [bindings/Makefile:22-29]()

## Constant Generation System

To ensure consistency across all languages, Unicorn uses a centralized constant generation system. The script `const_generator.py` parses the C header files in `include/unicorn/` and generates language-specific source files containing architecture IDs, error codes, hook types, and register definitions.

### const_generator.py
This script uses a template-based approach to generate constants for Python, Ruby, Go, Java, .NET, Pascal, and Zig. It reads from headers such as `unicorn.h`, `arm.h`, and `x86.h` [bindings/const_generator.py:7-10]().

| Language | Output File Pattern | Example Source |
| :--- | :--- | :--- |
| **Python** | `python/unicorn/%s_const.py` | [bindings/python/unicorn/unicorn_const.py:1-22]() |
| **Go** | `go/unicorn/%s_const.go` | [bindings/go/unicorn/unicorn_const.go:1-24]() |
| **Rust** | Handled via `bindgen` in `build.rs` | [Cargo.toml:74-75]() |
| **Ruby** | `ruby/unicorn_gem/lib/unicorn_engine/%s_const.rb` | [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb:1-24]() |
| **.NET** | `dotnet/UnicornEngine/Const/%s.fs` | [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:26-36]() |
| **Pascal** | `pascal/unicorn/%sConst.pas` | [bindings/pascal/unicorn/UnicornConst.pas:1-27]() |

### Code Entity Mapping
The following diagram illustrates how the `const_generator.py` script bridges the gap between the C source and various language-specific entities.

```mermaid
flowchart LR
    subgraph "C Source (include/unicorn/)"
        H_Common["unicorn.h"]
        H_Arch["x86.h, arm.h, etc."]
    end

    subgraph "Generator Script"
        Gen["const_generator.py"]
    end

    subgraph "Generated Entities"
        PyConst["UC_ARCH_X86 (Python)"]
        GoConst["ARCH_X86 (Go)"]
        PasConst["UC_ARCH_X86 (Pascal)"]
        ZigConst["x86Const (Zig)"]
    end

    H_Common --> Gen
    H_Arch --> Gen
    Gen --> PyConst
    Gen --> GoConst
    Gen --> PasConst
    Gen --> ZigConst
```

Sources: [bindings/const_generator.py:11-152](), [bindings/Makefile:22-29]()

## Python Bindings

The Python binding is the most mature wrapper. It provides the `Uc` class to manage the emulator lifecycle and `UcError` for exception handling. It supports both Python 2 and Python 3 and uses a `setup.py` script that can either find a pre-installed `libunicorn` or build it from source during installation.

For details, see [Python Bindings](#4.1).

Sources: [bindings/python/Makefile:8-16](), [bindings/python/unicorn/unicorn_const.py:1-10]()

## Rust Bindings

The Rust ecosystem for Unicorn consists of two main components:
1. **`unicorn-engine-sys`**: A low-level FFI crate that uses `bindgen` to generate bindings directly from C headers [Cargo.toml:33-51]().
2. **`unicorn-engine`**: A high-level, safe wrapper that provides a more ergonomic Rust API [Cargo.toml:1-3]().

For details, see [Rust Bindings](#4.2).

Sources: [Cargo.toml:68-80]()

## Go Bindings

The Go bindings use CGo to bridge the Go runtime with the C library. The constants are generated into `unicorn_const.go`, and the core logic is encapsulated in the `unicorn` package.

For details, see [Go Bindings](#4.3).

Sources: [bindings/go/unicorn/unicorn_const.go:1-53](), [bindings/Makefile:24-24]()

## Other Bindings

Unicorn supports a wide variety of other environments:
* **.NET**: F# and C# bindings are available, primarily using F# for the core logic and constant definitions [bindings/dotnet/UnicornEngine/UnicornEngine.fsproj:1-14]().
* **Java**: Uses JNI and includes a Maven-based build system (`pom.xml`).
* **Ruby**: Distributed as the `unicorn-engine` gem [bindings/ruby/Makefile:6-8]().
* **Haskell, Pascal, Zig, and VB6**: Various levels of community-maintained bindings located in the `bindings/` directory.

For details, see [Other Bindings](#4.5).

Sources: [bindings/const_generator.py:72-152](), [bindings/Makefile:25-29]()

## Binding Interaction Flow

The following sequence demonstrates how a language binding (like Python or Go) interacts with the C Core during a typical emulation session.

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Bind as "Language Binding"
    participant Core as "uc.c (C Core)"

    User->>Bind: New Engine(UC_ARCH_X86, UC_MODE_64)
    Bind->>Core: uc_open()
    Core-->>Bind: uc_engine* handle
    Bind-->>User: Engine Object

    User->>Bind: mem_map(0x1000, 0x1000)
    Bind->>Core: uc_mem_map(handle, 0x1000, 0x1000, UC_PROT_ALL)
    
    User->>Bind: reg_write(UC_X86_REG_RAX, 100)
    Bind->>Core: uc_reg_write(handle, UC_X86_REG_RAX, &val)

    User->>Bind: emu_start(0x1000, 0x2000)
    Bind->>Core: uc_emu_start(handle, 0x1000, 0x2000, 0, 0)
    
    Note over Core: TCG execution...

    Core-->>Bind: UC_ERR_OK
    Bind-->>User: Success
```

Sources: [bindings/python/unicorn/unicorn_const.py:12-51](), [bindings/go/unicorn/unicorn_const.go:14-52]()

---

