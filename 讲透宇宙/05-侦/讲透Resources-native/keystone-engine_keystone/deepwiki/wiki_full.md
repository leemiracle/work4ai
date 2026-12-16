# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [bindings/README](bindings/README)
- [bindings/csharp/README.md](bindings/csharp/README.md)
- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [bindings/vb6/keystone.def](bindings/vb6/keystone.def)
- [bindings/vb6/keystone.lib](bindings/vb6/keystone.lib)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)

</details>



Keystone Engine is a lightweight multi-platform, multi-architecture assembler framework that allows developers to convert assembly language into machine code (binary). This document provides a high-level overview of the Keystone project's architecture, capabilities, and components.

## Purpose and Scope

Keystone serves as a versatile assembly framework with the following key purposes:

- Convert assembly instructions to their binary machine code representation
- Support multiple CPU architectures and instruction sets
- Provide a clean, consistent API across different platforms
- Enable integration into various programming languages via bindings

For detailed API reference and usage instructions, see [Core API](#2) and [API Reference](#2.1).

## Key Features

Keystone offers several distinctive features that set it apart from other assemblers:

- **Multi-architecture Support**: Assembles code for ARM, ARM64, MIPS, X86, PowerPC, Sparc, SystemZ, Hexagon, EVM (Ethereum Virtual Machine), and RISC-V architectures
- **Cross-platform**: Works on Windows, macOS, Linux, and other Unix-based systems
- **Customizable Syntax**: Supports multiple assembly syntax styles (Intel, AT&T, NASM)
- **Symbol Resolution**: Provides callback mechanisms for resolving symbols
- **Thread-safety**: Designed for concurrent use in multi-threaded applications
- **Extensive Language Support**: Official bindings for Python, Ruby, Go, Rust, C#, NodeJS, Java, and many other languages

Sources: [README.md:8-16](), [include/keystone/keystone.h:56-69]()

## System Architecture

### High-Level Architecture

```mermaid
flowchart TB
    User["User Application"] --> API["Keystone API"]
    API --> Backends["Architecture-specific Backends"]
    Backends --> LLVM["LLVM MC Layer"]
    
    Backends --> X86["X86 Assembly"]
    Backends --> ARM["ARM Assembly"]
    Backends --> ARM64["AArch64 Assembly"]
    Backends --> MIPS["MIPS Assembly"]
    Backends --> RISCV["RISC-V Assembly"]
    Backends --> Other["Other Architectures"]
    
    LLVM --> MCParser["MCParser"]
    LLVM --> MCCodeEmitter["MCCodeEmitter"]
    LLVM --> MCAsmBackend["MCAsmBackend"]
    
    User --> Bindings["Language Bindings"]
    Bindings --> PythonBinding["Python"]
    Bindings --> RustBinding["Rust"]
    Bindings --> CSharpBinding["C#"]
    Bindings --> OtherBindings["Other Languages"]
    
    User --> KSTool["kstool (CLI)"]
```

Sources: [llvm/keystone/ks.cpp:260-525](), [README.md:13-14](), [bindings/README:1-17]()

### Core Components

```mermaid
classDiagram
    class Engine {
        +Architecture arch
        +Mode mode
        +ErrorCode errnum
        +open(arch, mode)
        +close()
        +assemble(code, address)
        +option(type, value)
    }
    
    class ErrorHandler {
        +errno()
        +strerror(code)
    }
    
    class Assembler {
        +MCContext context
        +MCStreamer streamer
        +MCParser parser
        +MCCodeEmitter emitter
    }
    
    class Architecture {
        ARM
        ARM64
        MIPS
        X86
        PPC
        SPARC
        SYSTEMZ
        HEXAGON
        EVM
        RISCV
    }
    
    class Mode {
        LITTLE_ENDIAN
        BIG_ENDIAN
        16bit/32bit/64bit
        ARM/THUMB
    }
    
    Engine -- ErrorHandler
    Engine -- Assembler
    Engine -- Architecture
    Engine -- Mode
```

Sources: [include/keystone/keystone.h:57-99](), [llvm/keystone/ks.cpp:203-256]()

## API Workflow

The following sequence diagram illustrates the typical workflow when using Keystone:

```mermaid
sequenceDiagram
    participant App as Application
    participant KS as Keystone Engine
    participant Backend as Target Backend
    participant LLVM as LLVM Components
    
    App->>KS: ks_open(architecture, mode)
    KS->>KS: Initialize engine
    KS->>Backend: Select target backend
    KS-->>App: Return engine handle
    
    opt Configure Options
        App->>KS: ks_option(handle, option, value)
        KS->>Backend: Apply configuration
    end
    
    App->>KS: ks_asm(handle, assembly, address)
    KS->>Backend: Parse assembly
    Backend->>LLVM: Create MCInst
    Backend->>LLVM: Process MCInst
    LLVM->>Backend: Return encoded bytes
    Backend->>KS: Return machine code
    KS-->>App: Return encoded bytes
    
    App->>KS: ks_free(encoded)
    
    App->>KS: ks_close(handle)
    KS->>KS: Clean up resources
```

Sources: [llvm/keystone/ks.cpp:604-716](), [include/keystone/keystone.h:232-339]()

## Core API Functions

Keystone provides a simple API for assembly operations:

| Function | Purpose | Description |
|----------|---------|------------|
| `ks_version()` | Version information | Returns API version information |
| `ks_arch_supported()` | Capability check | Checks if an architecture is supported |
| `ks_open()` | Initialization | Creates a new Keystone engine instance |
| `ks_option()` | Configuration | Sets options for the engine |
| `ks_asm()` | Assembling | Converts assembly string to machine code |
| `ks_errno()` | Error handling | Gets the last error code |
| `ks_strerror()` | Error handling | Gets a string description of an error |
| `ks_free()` | Memory management | Frees memory allocated by `ks_asm()` |
| `ks_close()` | Cleanup | Closes the Keystone engine instance |

Sources: [include/keystone/keystone.h:218-339](), [llvm/keystone/ks.cpp:28-550]()

## Supported Architectures and Modes

Keystone supports a wide range of architectures and modes:

| Architecture | Modes | Description |
|--------------|-------|-------------|
| ARM | ARM, Thumb, V8 | 32-bit ARM architecture |
| ARM64 (AArch64) | Little-endian | 64-bit ARM architecture |
| MIPS | MIPS32, MIPS64, Big/Little-endian | MIPS architecture |
| X86 | 16-bit, 32-bit, 64-bit | x86 and x86-64 architectures |
| PowerPC | PPC32, PPC64, Big/Little-endian | PowerPC architecture |
| Sparc | Sparc32, Sparc64 | Sparc architecture |
| SystemZ | - | IBM SystemZ architecture |
| Hexagon | - | Qualcomm Hexagon architecture |
| EVM | - | Ethereum Virtual Machine |
| RISC-V | RISCV32, RISCV64 | RISC-V architecture |

Sources: [include/keystone/keystone.h:56-100](), [llvm/keystone/ks.cpp:274-512]()

## Assembly Process

The assembly process in Keystone follows these steps:

```mermaid
flowchart LR
    Start["Input Assembly Code"] --> Parse["Parse Assembly"]
    Parse --> MCInst["Create MCInst Representation"]
    MCInst --> MatchPatterns["Match Instruction Patterns"]
    MatchPatterns --> Encode["Encode to Machine Code"]
    Encode --> ApplyFixups["Apply Fixups/Relocations"]
    ApplyFixups --> End["Final Machine Code"]
```

Sources: [llvm/keystone/ks.cpp:636-641](), [llvm/keystone/ks.cpp:666-679]()

## Error Handling

Keystone provides detailed error reporting for issues encountered during assembly. The error codes are categorized into general errors, assembly parsing errors, and architecture-specific errors:

| Error Category | Description | Error Code Range |
|----------------|-------------|-----------------|
| General errors | API-related errors like invalid parameters | 0-127 |
| Assembly errors | Generic parsing errors | 128-511 |
| Architecture-specific errors | Backend-specific assembly errors | 512+ |

The `ks_errno()` function returns the last error code, while `ks_strerror()` provides a human-readable description of the error.

Sources: [include/keystone/keystone.h:102-160](), [llvm/keystone/ks.cpp:41-148]()

## Language Bindings

Keystone supports numerous programming languages through bindings:

| Language | Maintainer | Location |
|----------|------------|----------|
| Python | Keystone Team | bindings/python |
| Ruby | Sascha Schirra | bindings/ruby |
| Go | Remco Verhoef | bindings/go |
| Rust | Remco Verhoef | bindings/rust |
| Node.js | Ingmar Steen | bindings/nodejs |
| C# | Marco Fornaro | bindings/csharp |
| PowerShell | Ruben Boonen | bindings/powershell |
| Java | Jämes Ménétrey | bindings/java |
| Haskell | Adrian Herrera | bindings/haskell |
| OCaml | Aziem Chawdhary | bindings/ocaml |
| VB6 | David Zimmer | bindings/vb6 |

Sources: [bindings/README:1-17](), [CREDITS.TXT:40-54]()

## Basic Usage Example

Here's a simplified representation of Keystone's usage pattern:

1. Initialize the engine with the target architecture and mode
2. Configure options if needed
3. Assemble the code
4. Process the result (machine code)
5. Free resources
6. Close the engine

For specific code examples and details on API usage, see [API Reference](#2.1) and [Target Architecture Support](#4).

Sources: [include/keystone/keystone.h:232-339]()

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [kstool/CMakeLists.txt](kstool/CMakeLists.txt)
- [kstool/getopt.cpp](kstool/getopt.cpp)
- [kstool/getopt.h](kstool/getopt.h)
- [kstool/kstool.cpp](kstool/kstool.cpp)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)
- [llvm/keystone/ks_priv.h](llvm/keystone/ks_priv.h)
- [suite/fuzz/gentargets.sh](suite/fuzz/gentargets.sh)

</details>



The Core API of Keystone Assembler Engine provides the fundamental functions required to assemble code for supported architectures. This document explains the main API functions, data types, and common usage patterns for interacting with the Keystone engine. For information about language-specific bindings, see [Language Bindings](#6).

## Overview of Core API

The Keystone Core API provides a consistent interface for assembling code across multiple architectures. It handles the entire process from parsing assembly text to generating machine code bytes, while exposing a minimal set of functions for simplicity and ease of use.

```mermaid
graph TD
    subgraph "Keystone Core API"
        A["Engine Management"] --> |"ks_open()"|B["Initialization"]
        B --> |"ks_option()"|C["Configuration"]
        C --> |"ks_asm()"|D["Assembly"]
        D --> |"ks_free()"|E["Memory Management"]
        E --> |"ks_close()"|F["Finalization"]
        
        G["Error Handling"] --> |"ks_errno()"|H["Error Code"]
        H --> |"ks_strerror()"|I["Error Description"]
    end
    
    subgraph "User Application"
        UA["User Code"] --> |"uses"|A
        D --> |"returns"|UB["Machine Code"]
        H --> |"reports"|UC["Error State"]
    end
```

Sources: [include/keystone/keystone.h:218-339](), [llvm/keystone/ks.cpp:28-598]()

## Core API Function Categories

The Keystone Core API consists of the following function categories:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Version Management | `ks_version()` | Retrieve API version information |
| Architecture Support | `ks_arch_supported()` | Check if an architecture is supported |
| Engine Management | `ks_open()`, `ks_close()` | Create and destroy engine instances |
| Assembly | `ks_asm()` | Convert assembly code to machine code |
| Options | `ks_option()` | Configure engine options |
| Error Handling | `ks_errno()`, `ks_strerror()` | Retrieve and interpret error information |
| Memory Management | `ks_free()` | Free memory allocated by the engine |

Sources: [include/keystone/keystone.h:218-339](), [llvm/keystone/ks.cpp:28-716]()

## API Lifecycle and Workflow

The typical workflow when using the Keystone API follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant KS as "Keystone API"
    
    App->>KS: ks_open(architecture, mode)
    KS-->>App: Return engine handle
    
    App->>KS: ks_option(handle, option, value)
    KS-->>App: Return status
    
    App->>KS: ks_asm(handle, assembly, address)
    KS-->>App: Return encoded bytes
    
    App->>KS: ks_free(encoded)
    
    App->>KS: ks_close(handle)
```

Sources: [kstool/kstool.cpp:95-359](), [include/keystone/keystone.h:243-260](), [include/keystone/keystone.h:325-330]()

## Engine Management

### Initialization and Finalization

To use Keystone, you must first initialize an engine instance with the desired architecture and mode, then clean up when done.

```mermaid
graph LR
    A["ks_open(arch, mode, &ks)"] --> B["Engine Handle"]
    B --> C["Use Engine"]
    C --> D["ks_close(ks)"]
```

#### ks_open

```c
ks_err ks_open(ks_arch arch, int mode, ks_engine **ks);
```

Creates a new instance of the Keystone engine for the specified architecture and mode.

- Parameters:
  - `arch`: The architecture to use (e.g., `KS_ARCH_X86`, `KS_ARCH_ARM`)
  - `mode`: Mode flags (e.g., `KS_MODE_32`, `KS_MODE_ARM`)
  - `ks`: Pointer to receive the engine handle

- Return value: `KS_ERR_OK` on success, or an error code

#### ks_close

```c
ks_err ks_close(ks_engine *ks);
```

Releases all resources used by the engine instance.

- Parameters:
  - `ks`: Engine handle returned by `ks_open()`

- Return value: `KS_ERR_OK` on success, or an error code

Sources: [include/keystone/keystone.h:243-260](), [llvm/keystone/ks.cpp:259-550]()

## Assembly Operations

### Assembling Code

The main functionality of Keystone is to assemble code, converting text assembly into machine code bytes.

```mermaid
graph TD
    A["Assembly Text"] --> B["ks_asm()"]
    B --> C["Machine Code"]
    B --> D["Count of Statements"]
    B --> |"On Error"|E["Error State"]
```

#### ks_asm

```c
int ks_asm(ks_engine *ks, const char *string, uint64_t address, 
           unsigned char **encoding, size_t *encoding_size, 
           size_t *stat_count);
```

Assembles the given assembly string into machine code.

- Parameters:
  - `ks`: Engine handle
  - `string`: Assembly string (use `;` or `\n` to separate statements)
  - `address`: Address where the code will run (for relative addressing)
  - `encoding`: Pointer to receive the encoded bytes (must be freed with `ks_free()`)
  - `encoding_size`: Pointer to receive the size of encoded data
  - `stat_count`: Pointer to receive the number of statements successfully processed

- Return value: 0 on success, -1 on failure

Sources: [include/keystone/keystone.h:325-330](), [llvm/keystone/ks.cpp:604-716]()

## Options and Configuration

Keystone allows configuring various options for the engine.

#### ks_option

```c
ks_err ks_option(ks_engine *ks, ks_opt_type type, size_t value);
```

Sets options for the engine.

- Parameters:
  - `ks`: Engine handle
  - `type`: Option type (e.g., `KS_OPT_SYNTAX`)
  - `value`: Option value (e.g., `KS_OPT_SYNTAX_INTEL`)

- Return value: `KS_ERR_OK` on success, or an error code

Available options:

| Option Type | Description | Possible Values |
|-------------|-------------|----------------|
| `KS_OPT_SYNTAX` | Assembly syntax for x86 | `KS_OPT_SYNTAX_INTEL`, `KS_OPT_SYNTAX_ATT`, `KS_OPT_SYNTAX_NASM` |
| `KS_OPT_SYM_RESOLVER` | Symbol resolver callback | Function pointer to resolver function |

Sources: [include/keystone/keystone.h:297-298](), [llvm/keystone/ks.cpp:554-591]()

## Error Handling

Keystone provides detailed error reporting through error codes and descriptive messages.

```mermaid
graph LR
    A["ks_asm() returns -1"] --> B["ks_errno(ks)"]
    B --> C["Error Code"]
    C --> D["ks_strerror(code)"]
    D --> E["Error Description"]
```

#### ks_errno

```c
ks_err ks_errno(ks_engine *ks);
```

Returns the last error code from the engine.

- Parameters:
  - `ks`: Engine handle

- Return value: Error code from `ks_err` enum

#### ks_strerror

```c
const char *ks_strerror(ks_err code);
```

Returns a human-readable description of the error.

- Parameters:
  - `code`: Error code from `ks_errno()`

- Return value: String describing the error

Error codes fall into several categories:

| Error Range | Description |
|-------------|-------------|
| 0-127 | API and general errors |
| 128-511 | Generic assembly errors |
| 512+ | Architecture-specific errors |

Common error codes:

| Error Code | Description |
|------------|-------------|
| `KS_ERR_OK` | No error |
| `KS_ERR_NOMEM` | Out of memory |
| `KS_ERR_ARCH` | Unsupported architecture |
| `KS_ERR_MODE` | Invalid/unsupported mode |
| `KS_ERR_ASM_MNEMONICFAIL` | Invalid mnemonic |
| `KS_ERR_ASM_INVALIDOPERAND` | Invalid operand |

Sources: [include/keystone/keystone.h:271-284](), [llvm/keystone/ks.cpp:40-147]()

## Architecture and Mode Support

Keystone supports multiple architectures and operation modes.

```mermaid
graph TD
    A["Keystone"] --> B["Architectures"]
    B --> C["KS_ARCH_X86"]
    B --> D["KS_ARCH_ARM"]
    B --> E["KS_ARCH_ARM64"]
    B --> F["KS_ARCH_MIPS"]
    B --> G["KS_ARCH_PPC"]
    B --> H["KS_ARCH_SPARC"]
    B --> I["KS_ARCH_SYSTEMZ"]
    B --> J["KS_ARCH_HEXAGON"]
    B --> K["KS_ARCH_EVM"]
    B --> L["KS_ARCH_RISCV"]
    
    A --> M["Modes"]
    M --> N["Word Size"]
    N --> O["KS_MODE_16/32/64"]
    M --> P["Endianness"]
    P --> Q["KS_MODE_LITTLE/BIG_ENDIAN"]
    M --> R["Processor Modes"]
    R --> S["KS_MODE_ARM/THUMB"]
    R --> T["KS_MODE_V8"]
```

#### Architecture Check

```c
bool ks_arch_supported(ks_arch arch);
```

Checks if the given architecture is supported.

- Parameters:
  - `arch`: Architecture to check

- Return value: True if supported, false otherwise

Sources: [include/keystone/keystone.h:57-68](), [include/keystone/keystone.h:72-100](), [llvm/keystone/ks.cpp:152-188]()

## Memory Management

Keystone allocates memory for the encoded instructions that must be explicitly freed.

#### ks_free

```c
void ks_free(unsigned char *p);
```

Frees memory allocated by `ks_asm()`.

- Parameters:
  - `p`: Pointer to memory allocated by `ks_asm()`

Sources: [include/keystone/keystone.h:338-339](), [llvm/keystone/ks.cpp:594-598]()

## Symbol Resolution

Keystone allows custom resolution of undefined symbols during assembly through a callback mechanism.

```mermaid
graph TD
    A["Assembly with Symbols"] --> B["ks_asm()"]
    B --> |"Symbol Lookup"|C["Custom Symbol Resolver"]
    C --> |"Return Symbol Value"|B
    B --> D["Assembled Code"]
```

#### Symbol Resolver Callback

```c
typedef bool (*ks_sym_resolver)(const char *symbol, uint64_t *value);
```

Callback function to resolve symbol values.

- Parameters:
  - `symbol`: Symbol name to resolve
  - `value`: Pointer to store the resolved value

- Return value: True if the symbol was resolved, false otherwise

Register a symbol resolver with `ks_option(ks, KS_OPT_SYM_RESOLVER, (size_t)resolver_func)`.

Sources: [include/keystone/keystone.h:167-170]()

## API Usage Example

Here's a simple example showing the full API lifecycle:

```c
#include <keystone/keystone.h>
#include <stdio.h>
#include <stdlib.h>

int main() {
    ks_engine *ks;
    ks_err err;
    size_t count;
    unsigned char *encode;
    size_t size;
    
    // Initialize engine in X86-32 mode
    err = ks_open(KS_ARCH_X86, KS_MODE_32, &ks);
    if (err != KS_ERR_OK) {
        printf("ERROR: failed on ks_open(), error = %s\n", ks_strerror(err));
        return -1;
    }
    
    // Assemble a simple instruction
    if (ks_asm(ks, "add eax, ebx", 0, &encode, &size, &count) != 0) {
        printf("ERROR: failed on ks_asm() with count = %zu, error = %s\n", 
               count, ks_strerror(ks_errno(ks)));
        return -1;
    }
    
    // Print the encoded bytes
    printf("Assembled: ");
    for (size_t i = 0; i < size; i++) {
        printf("%02x ", encode[i]);
    }
    printf("\n");
    
    // Free memory and close engine
    ks_free(encode);
    ks_close(ks);
    
    return 0;
}
```

Sources: [kstool/kstool.cpp:95-359]()

## Internal Structure

The Keystone engine has a complex internal structure that connects to LLVM's backend for assembly processing.

```mermaid
graph TD
    A["ks_engine Struct"] --> B["Architecture (arch)"]
    A --> C["Mode (mode)"]
    A --> D["Error Number (errnum)"]
    A --> E["Syntax (syntax)"]
    
    A --> F["LLVM Components"]
    F --> G["TargetRegistry (TheTarget)"]
    F --> H["SourceMgr (SrcMgr)"]
    F --> I["MCAsmBackend (MAB)"]
    F --> J["MCRegisterInfo (MRI)"]
    F --> K["MCAsmInfo (MAI)"]
    F --> L["MCInstrInfo (MCII)"]
    F --> M["MCSubtargetInfo (STI)"]
    F --> N["MCObjectFileInfo (MOFI)"]
    
    A --> O["Symbol Resolver"]
```

Sources: [llvm/keystone/ks_priv.h:37-64]()

## API Versioning

Keystone uses semantic versioning with API_MAJOR and API_MINOR components.

```mermaid
graph LR
    A["ks_version()"] --> B["API Version"]
    B --> C["KS_API_MAJOR (0)"]
    B --> D["KS_API_MINOR (9)"]
```

Sources: [include/keystone/keystone.h:41-48](), [llvm/keystone/ks.cpp:28-37]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone.py](bindings/python/keystone/keystone.py)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/python/sample.py](bindings/python/sample.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [bindings/ruby/sample.rb](bindings/ruby/sample.rb)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)

</details>



This document describes the core C API of the Keystone Assembler Engine, which provides functions for assembling code across multiple CPU architectures. It covers the key functions, error handling mechanisms, and options available for customizing assembly behavior. For information about language bindings, see [Language Bindings](#6).

## Overview

The Keystone API provides a consistent interface for assembly operations across different architectures. The typical workflow follows this pattern:

```mermaid
flowchart LR
    A["ks_open()"] --> B["ks_option()"]
    B --> C["ks_asm()"]
    C --> D["ks_free()"]
    D --> E["ks_close()"]
```

Sources: [include/keystone/keystone.h:219-339](), [llvm/keystone/ks.cpp:28-716]()

## Core API Functions

### Version Information

#### ks_version

```c
unsigned int ks_version(unsigned int *major, unsigned int *minor)
```

Returns the version of the Keystone engine.

- **Parameters**:
  - `major`: Pointer to receive the major version number
  - `minor`: Pointer to receive the minor version number
- **Return value**: Combined version number (`(major << 8) + minor`)
- **Example**:
  ```c
  unsigned int major, minor, combined;
  combined = ks_version(&major, &minor);
  printf("Keystone version: %u.%u\n", major, minor);
  ```

Sources: [include/keystone/keystone.h:219-219](), [llvm/keystone/ks.cpp:28-37]()

#### ks_arch_supported

```c
bool ks_arch_supported(ks_arch arch)
```

Determines if the given architecture is supported by the library.

- **Parameters**:
  - `arch`: Architecture type (one of `KS_ARCH_*` constants)
- **Return value**: `true` if the architecture is supported, otherwise `false`

Sources: [include/keystone/keystone.h:229-230](), [llvm/keystone/ks.cpp:152-188]()

### Engine Management

#### ks_open

```c
ks_err ks_open(ks_arch arch, int mode, ks_engine **result)
```

Creates a new instance of the Keystone engine.

- **Parameters**:
  - `arch`: Architecture type (one of `KS_ARCH_*` constants)
  - `mode`: Hardware mode (combination of `KS_MODE_*` constants)
  - `result`: Pointer to receive the engine handle
- **Return value**: Error code (`KS_ERR_OK` on success)
- **Error codes**:
  - `KS_ERR_NOMEM`: Out of memory
  - `KS_ERR_ARCH`: Unsupported architecture
  - `KS_ERR_MODE`: Invalid/unsupported mode
  - `KS_ERR_VERSION`: Version mismatch

Sources: [include/keystone/keystone.h:243-244](), [llvm/keystone/ks.cpp:259-525]()

#### ks_close

```c
ks_err ks_close(ks_engine *ks)
```

Closes a Keystone engine instance and releases associated resources.

- **Parameters**:
  - `ks`: Handle returned by `ks_open()`
- **Return value**: Error code (`KS_ERR_OK` on success)
- **Error codes**:
  - `KS_ERR_HANDLE`: Invalid handle

Sources: [include/keystone/keystone.h:259-260](), [llvm/keystone/ks.cpp:528-551]()

### Assembly Operations

#### ks_asm

```c
int ks_asm(ks_engine *ks, const char *string, uint64_t address, 
           unsigned char **encoding, size_t *encoding_size, size_t *stat_count)
```

Assembles a string of assembly code into machine code.

- **Parameters**:
  - `ks`: Handle returned by `ks_open()`
  - `string`: NULL-terminated assembly string (use `;` or `\n` to separate statements)
  - `address`: Address of the first instruction (or 0 to ignore)
  - `encoding`: Pointer to receive the array of bytes containing the machine code
  - `encoding_size`: Pointer to receive the size of the generated machine code
  - `stat_count`: Pointer to receive the number of statements successfully processed
- **Return value**: 0 on success, -1 on failure
- **Notes**:
  - The `encoding` buffer is dynamically allocated and must be freed with `ks_free()`
  - On failure, call `ks_errno()` to get the specific error code

Sources: [include/keystone/keystone.h:325-330](), [llvm/keystone/ks.cpp:604-716]()

#### ks_free

```c
void ks_free(unsigned char *p)
```

Frees memory allocated by `ks_asm()`.

- **Parameters**:
  - `p`: Pointer to the memory allocated by `ks_asm()`
- **Return value**: None

Sources: [include/keystone/keystone.h:338-339](), [llvm/keystone/ks.cpp:594-598]()

### Error Handling

#### ks_errno

```c
ks_err ks_errno(ks_engine *ks)
```

Reports the last error number when an API function fails.

- **Parameters**:
  - `ks`: Handle returned by `ks_open()`
- **Return value**: Error code (`KS_ERR_*` constant)

Sources: [include/keystone/keystone.h:272-272](), [llvm/keystone/ks.cpp:40-44]()

#### ks_strerror

```c
const char *ks_strerror(ks_err code)
```

Returns a string describing a given error code.

- **Parameters**:
  - `code`: Error code (one of `KS_ERR_*` constants)
- **Return value**: Pointer to a string describing the error

Sources: [include/keystone/keystone.h:284-284](), [llvm/keystone/ks.cpp:47-148]()

### Options Management

#### ks_option

```c
ks_err ks_option(ks_engine *ks, ks_opt_type type, size_t value)
```

Sets options for the Keystone engine at runtime.

- **Parameters**:
  - `ks`: Handle returned by `ks_open()`
  - `type`: Type of option to set (one of `KS_OPT_*` constants)
  - `value`: Option value
- **Return value**: Error code (`KS_ERR_OK` on success)
- **Options**:
  - `KS_OPT_SYNTAX`: Assembly syntax options (e.g., `KS_OPT_SYNTAX_INTEL`, `KS_OPT_SYNTAX_ATT`)
  - `KS_OPT_SYM_RESOLVER`: Symbol resolver callback

Sources: [include/keystone/keystone.h:298-298](), [llvm/keystone/ks.cpp:554-591]()

## API Workflow Diagram

The following diagram illustrates the typical workflow using the Keystone API:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant KS as "Keystone Engine"
    
    App->>KS: ks_version()
    KS-->>App: Version information
    
    App->>KS: ks_arch_supported(ARCH)
    KS-->>App: true/false
    
    App->>KS: ks_open(arch, mode, &engine)
    KS-->>App: engine handle
    
    App->>KS: ks_option(engine, option_type, value)
    KS-->>App: KS_ERR_OK
    
    App->>KS: ks_asm(engine, asm_code, addr, &encoding, &size, &count)
    KS-->>App: 0 (success) or -1 (failure)
    
    App->>KS: ks_free(encoding)
    
    opt On Error
        App->>KS: ks_errno(engine)
        KS-->>App: error code
        App->>KS: ks_strerror(error_code)
        KS-->>App: error string
    end
    
    App->>KS: ks_close(engine)
    KS-->>App: KS_ERR_OK
```

Sources: [include/keystone/keystone.h:219-339](), [llvm/keystone/ks.cpp:28-716]()

## Architecture and Mode Constants

Keystone supports multiple architectures, each with specific modes:

| Architecture Constant | Description | Applicable Modes |
|----------------------|-------------|-----------------|
| `KS_ARCH_ARM` | ARM architecture | `KS_MODE_ARM`, `KS_MODE_THUMB`, `KS_MODE_V8`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` |
| `KS_ARCH_ARM64` | AArch64/ARM64 | `KS_MODE_LITTLE_ENDIAN` |
| `KS_ARCH_MIPS` | MIPS architecture | `KS_MODE_MIPS32`, `KS_MODE_MIPS64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` |
| `KS_ARCH_X86` | X86 architecture | `KS_MODE_16`, `KS_MODE_32`, `KS_MODE_64`, `KS_MODE_LITTLE_ENDIAN` |
| `KS_ARCH_PPC` | PowerPC architecture | `KS_MODE_PPC32`, `KS_MODE_PPC64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` |
| `KS_ARCH_SPARC` | Sparc architecture | `KS_MODE_SPARC32`, `KS_MODE_SPARC64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` |
| `KS_ARCH_SYSTEMZ` | SystemZ architecture | `KS_MODE_BIG_ENDIAN` |
| `KS_ARCH_HEXAGON` | Hexagon architecture | `KS_MODE_BIG_ENDIAN` |
| `KS_ARCH_EVM` | Ethereum Virtual Machine | - |
| `KS_ARCH_RISCV` | RISC-V architecture | `KS_MODE_RISCV32`, `KS_MODE_RISCV64`, `KS_MODE_LITTLE_ENDIAN` |

Sources: [include/keystone/keystone.h:57-69](), [include/keystone/keystone.h:72-100](), [llvm/keystone/ks.cpp:259-525]()

```mermaid
flowchart TD
    A["Keystone Engine"] --> B["Architecture Selection"]
    B --> C1["KS_ARCH_X86"]
    B --> C2["KS_ARCH_ARM"]
    B --> C3["KS_ARCH_ARM64"]
    B --> C4["KS_ARCH_MIPS"]
    B --> C5["KS_ARCH_PPC"]
    B --> C6["KS_ARCH_SPARC"]
    B --> C7["KS_ARCH_SYSTEMZ"]
    B --> C8["KS_ARCH_HEXAGON"]
    B --> C9["KS_ARCH_EVM"]
    B --> C10["KS_ARCH_RISCV"]
    
    C1 --> D1["Mode Selection"]
    D1 --> E1["KS_MODE_16"]
    D1 --> E2["KS_MODE_32"]
    D1 --> E3["KS_MODE_64"]
    
    C2 --> D2["Mode Selection"]
    D2 --> F1["KS_MODE_ARM"]
    D2 --> F2["KS_MODE_THUMB"]
    D2 --> F3["KS_MODE_V8"]
    
    subgraph "Endianness (for most architectures)"
        G1["KS_MODE_LITTLE_ENDIAN"]
        G2["KS_MODE_BIG_ENDIAN"]
    end
```

Sources: [include/keystone/keystone.h:57-100]()

## Error Code Constants

Keystone defines various error codes to indicate different failure conditions:

| Error Constant | Value | Description |
|----------------|-------|-------------|
| `KS_ERR_OK` | 0 | No error (success) |
| `KS_ERR_NOMEM` | 1 | Out of memory |
| `KS_ERR_ARCH` | 2 | Unsupported architecture |
| `KS_ERR_HANDLE` | 3 | Invalid handle |
| `KS_ERR_MODE` | 4 | Invalid/unsupported mode |
| `KS_ERR_VERSION` | 5 | Unsupported version |
| `KS_ERR_OPT_INVALID` | 6 | Invalid option |
| `KS_ERR_ASM_*` | 128+ | Assembly-specific errors |
| `KS_ERR_ASM_ARCH_*` | 512+ | Architecture-specific assembly errors |

Sources: [include/keystone/keystone.h:109-160](), [llvm/keystone/ks.cpp:47-148]()

## Syntax Options

For X86 architecture, Keystone supports different assembly syntax options:

| Syntax Option | Description |
|---------------|-------------|
| `KS_OPT_SYNTAX_INTEL` | Intel syntax (default for X86) |
| `KS_OPT_SYNTAX_ATT` | AT&T syntax |
| `KS_OPT_SYNTAX_NASM` | NASM syntax |
| `KS_OPT_SYNTAX_MASM` | MASM syntax (currently unsupported) |
| `KS_OPT_SYNTAX_GAS` | GNU GAS syntax |
| `KS_OPT_SYNTAX_RADIX16` | All immediates in hex format |

Sources: [include/keystone/keystone.h:180-187](), [llvm/keystone/ks.cpp:554-591]()

## Symbol Resolution

Keystone provides a mechanism to resolve unknown symbols during assembly via a callback function:

```c
typedef bool (*ks_sym_resolver)(const char *symbol, uint64_t *value);
```

This function is registered using the `KS_OPT_SYM_RESOLVER` option with `ks_option()`. When Keystone encounters an unknown symbol, it calls this function to try to resolve it.

- **Parameters**:
  - `symbol`: Symbol name to resolve
  - `value`: Pointer to receive the symbol value
- **Return value**: `true` if the symbol was resolved, `false` otherwise

Example:
```c
bool my_symbol_resolver(const char *symbol, uint64_t *value) {
    if (strcmp(symbol, "my_label") == 0) {
        *value = 0x1000;
        return true;
    }
    return false;
}

// Later, register the callback
ks_option(ks, KS_OPT_SYM_RESOLVER, (size_t)my_symbol_resolver);
```

Sources: [include/keystone/keystone.h:163-170](), [llvm/keystone/ks.cpp:585-587]()

## Language Bindings API Interface Diagram

The C API is wrapped by various language bindings that provide more idiomatic interfaces:

```mermaid
flowchart TD
    A["Keystone C API"] --> B["Language Bindings"]
    B --> C1["Python"]
    B --> C2["Ruby"]
    B --> C3["Node.js"]
    B --> C4["Go"]
    B --> C5["PowerShell"]
    B --> C6["Other Languages"]
    
    C1 --> D1["keystone.Ks Class"]
    D1 --> E1["ks_open()"]
    D1 --> E2["ks_asm()"]
    D1 --> E3["ks_close()"]
    
    C1 --> D2["Error Handling"]
    D2 --> F1["KsError Exception"]
    
    subgraph "C API Functions"
        G1["ks_version()"]
        G2["ks_arch_supported()"]
        G3["ks_open()"]
        G4["ks_option()"]
        G5["ks_asm()"]
        G6["ks_errno()"]
        G7["ks_strerror()"]
        G8["ks_free()"]
        G9["ks_close()"]
    end
```

Sources: [bindings/python/keystone/keystone.py:1-246](), [bindings/nodejs/consts/keystone.js:1-95](), [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb:1-97](), [bindings/go/keystone/keystone_const.go:1-112](), [bindings/powershell/Keystone/Const/keystone_h.cs:1-95]()

## Complete Usage Example

Here's a complete example showing how to use the Keystone API to assemble X86 code:

```c
#include <stdio.h>
#include <keystone/keystone.h>

int main() {
    ks_engine *ks;
    ks_err err;
    size_t count;
    unsigned char *encode;
    size_t size;
    
    // Initialize engine
    err = ks_open(KS_ARCH_X86, KS_MODE_32, &ks);
    if (err != KS_ERR_OK) {
        printf("ERROR: failed on ks_open(), error = %u\n", err);
        return 1;
    }
    
    // Set AT&T syntax (optional)
    ks_option(ks, KS_OPT_SYNTAX, KS_OPT_SYNTAX_ATT);
    
    // Assemble code
    if (ks_asm(ks, "movl %eax, %ebx; addl $4, %ebx", 0, &encode, &size, &count) != 0) {
        printf("ERROR: ks_asm() failed & count = %zu, error = %u\n",
                count, ks_errno(ks));
        return 1;
    }
    
    // Print assembled bytes
    printf("Assembled: ");
    for (size_t i = 0; i < size; i++) {
        printf("%02x ", encode[i]);
    }
    printf("\nStatement count: %zu\n", count);
    
    // Free resources
    ks_free(encode);
    ks_close(ks);
    
    return 0;
}
```

Sources: [bindings/python/sample.py:1-99](), [bindings/ruby/sample.rb:1-61]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone.py](bindings/python/keystone/keystone.py)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/python/sample.py](bindings/python/sample.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [bindings/ruby/sample.rb](bindings/ruby/sample.rb)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)

</details>



This page documents the error handling mechanisms in the Keystone Assembler Engine. It explains how errors are reported, categorized, and managed both in the core C API and in language bindings. For information about the overall API structure, see [Core API](#2).

## Error Reporting Mechanism

Keystone implements a comprehensive error reporting system that allows applications to identify and handle various error conditions that may occur during assembly operations.

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant API as "Keystone API"
    participant Engine as "Keystone Engine"
    
    User->>API: Call API function (e.g., ks_asm)
    API->>Engine: Process request
    alt Success
        Engine-->>API: Return KS_ERR_OK (0) or 0
        API-->>User: Return success
    else Failure
        Engine->>Engine: Set errnum field
        Engine-->>API: Return error code or -1
        API-->>User: Return error
        User->>API: Call ks_errno(engine)
        API->>Engine: Get errnum field
        Engine-->>API: Return error code
        API-->>User: Return error code
        User->>API: Call ks_strerror(error_code)
        API-->>User: Return error message
    end
```

When an error occurs in Keystone:

1. The error code is stored in the `errnum` field of the `ks_engine` structure
2. API functions typically return an error code or -1 to indicate failure
3. Applications can retrieve the specific error code using `ks_errno()`
4. Human-readable error messages can be obtained using `ks_strerror()`

Sources: [llvm/keystone/ks.cpp:41-44]()/[llvm/keystone/ks.cpp:47-148]()

### Key Error Functions

Keystone provides two main functions for error handling:

```c
ks_err ks_errno(ks_engine *ks);
const char *ks_strerror(ks_err code);
```

- `ks_errno()` returns the error code from the most recent operation
- `ks_strerror()` returns a human-readable description of the error code

Sources: [llvm/keystone/ks.cpp:41-44]()/[llvm/keystone/ks.cpp:47-148]()

## Error Categories and Codes

Keystone error codes are organized into three main categories:

```mermaid
graph TD
    Errors["Keystone Error Codes"] --> General["General Errors (0-127)"]
    Errors --> AsmGeneric["Generic Assembly Errors (128-511)"]
    Errors --> AsmArch["Architecture-specific Assembly Errors (512+)"]
    
    General --> KS_ERR_OK["KS_ERR_OK (0): No error"]
    General --> KS_ERR_NOMEM["KS_ERR_NOMEM (1): Out of memory"]
    General --> KS_ERR_ARCH["KS_ERR_ARCH (2): Invalid architecture"]
    General --> KS_ERR_HANDLE["KS_ERR_HANDLE (3): Invalid handle"]
    General --> KS_ERR_MODE["KS_ERR_MODE (4): Invalid mode"]
    General --> KS_ERR_VERSION["KS_ERR_VERSION (5): API version mismatch"]
    General --> KS_ERR_OPT_INVALID["KS_ERR_OPT_INVALID (6): Invalid option"]
    
    AsmGeneric --> KS_ERR_ASM_EXPR_TOKEN["KS_ERR_ASM_EXPR_TOKEN (128): Unknown token"]
    AsmGeneric --> KS_ERR_ASM_DIRECTIVE["KS_ERR_ASM_DIRECTIVE_* (129-139): Directive errors"]
    AsmGeneric --> KS_ERR_ASM_SYMBOL["KS_ERR_ASM_SYMBOL_* (142-144): Symbol errors"]
    AsmGeneric --> OtherASM["Other assembly parsing errors"]
    
    AsmArch --> KS_ERR_ASM_INVALIDOPERAND["KS_ERR_ASM_INVALIDOPERAND (512): Invalid operand"]
    AsmArch --> KS_ERR_ASM_MISSINGFEATURE["KS_ERR_ASM_MISSINGFEATURE (513): Missing CPU feature"]
    AsmArch --> KS_ERR_ASM_MNEMONICFAIL["KS_ERR_ASM_MNEMONICFAIL (514): Invalid mnemonic"]
```

### General Errors (0-127)

These errors relate to API usage and configuration issues:

| Error Code | Value | Description |
|------------|-------|-------------|
| KS_ERR_OK | 0 | No error (operation successful) |
| KS_ERR_NOMEM | 1 | Out of memory |
| KS_ERR_ARCH | 2 | Unsupported architecture |
| KS_ERR_HANDLE | 3 | Invalid handle |
| KS_ERR_MODE | 4 | Invalid/unsupported mode |
| KS_ERR_VERSION | 5 | Different API version between core & binding |
| KS_ERR_OPT_INVALID | 6 | Invalid option |

### Generic Assembly Errors (128-511)

These errors indicate problems with the assembly syntax independent of architecture:

| Error Code | Description |
|------------|-------------|
| KS_ERR_ASM_EXPR_TOKEN | Unknown token in expression |
| KS_ERR_ASM_DIRECTIVE_VALUE_RANGE | Literal value out of range for directive |
| KS_ERR_ASM_SYMBOL_MISSING | Cannot find a symbol |
| KS_ERR_ASM_SYMBOL_REDEFINED | Invalid symbol redefined |
| KS_ERR_ASM_TOKEN_INVALID | Invalid input token |
| KS_ERR_ASM_UNSUPPORTED | Unsupported token yet |

### Architecture-specific Errors (512+)

These errors are related to specific CPU architectures:

| Error Code | Description |
|------------|-------------|
| KS_ERR_ASM_INVALIDOPERAND | Invalid operand |
| KS_ERR_ASM_MISSINGFEATURE | Missing CPU feature |
| KS_ERR_ASM_MNEMONICFAIL | Invalid mnemonic |

Sources: [include/keystone/keystone.h:108-160]()

## Error Handling in API Functions

Each API function in Keystone handles errors in a specific way:

### ks_open

```c
ks_err ks_open(ks_arch arch, int mode, ks_engine **result);
```

- Returns `KS_ERR_ARCH` if the architecture is not supported
- Returns `KS_ERR_MODE` if the mode is invalid for the specified architecture
- Returns `KS_ERR_NOMEM` if memory allocation fails
- Returns `KS_ERR_OK` on success

Sources: [llvm/keystone/ks.cpp:260-525]()

### ks_asm

```c
int ks_asm(ks_engine *ks, const char *string, uint64_t address,
           unsigned char **encoding, size_t *encoding_size,
           size_t *stat_count);
```

- Returns 0 on success, -1 on failure
- Sets the `errnum` field in the `ks_engine` structure
- Common errors include parsing errors, memory allocation failures, and architecture-specific errors

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ks_asm as "ks_asm()"
    participant Parser as "MCAsmParser"
    participant Backend as "Target Backend"
    
    App->>Ks_asm: Call with assembly string
    Ks_asm->>Parser: Parse assembly
    
    alt Parsing Success
        Parser->>Backend: Generate machine code
        Backend-->>Ks_asm: Return encoded instructions
        Ks_asm-->>App: Return 0 (success) + encoded bytes
    else Parsing Error
        Parser->>Parser: Set error code (KsError)
        Parser-->>Ks_asm: Return error status
        Ks_asm->>Ks_asm: Set ks->errnum
        Ks_asm-->>App: Return -1 (failure)
        App->>App: Call ks_errno() + ks_strerror()
    end
```

Sources: [llvm/keystone/ks.cpp:604-716]()

### ks_close and ks_option

- `ks_close()` returns `KS_ERR_HANDLE` if the handle is invalid, otherwise `KS_ERR_OK`
- `ks_option()` returns `KS_ERR_OPT_INVALID` for invalid options, otherwise `KS_ERR_OK`

Sources: [llvm/keystone/ks.cpp:529-551]()/[llvm/keystone/ks.cpp:555-591]()

## Error Handling in Language Bindings

Language bindings wrap the C API's error handling mechanisms to provide idiomatic error handling for their languages.

### Python Binding

The Python binding wraps errors in a `KsError` exception class:

```mermaid
classDiagram
    class KsError {
        errno: int
        message: str
        stat_count: int
        __init__(errno, count)
        get_asm_count()
        __str__()
    }

    class Ks {
        _arch: int
        _mode: int
        _syntax: int
        __init__(arch, mode)
        asm(string, addr, as_bytes)
        syntax
        sym_resolver
    }

    Ks ..> KsError: raises
```

Example of error handling in Python:

```python
try:
    encoding, count = ks.asm("invalid instruction")
except KsError as e:
    print("Error: %s (error code = %u)" % (e, e.errno))
    print("Failed instruction count: %u" % e.get_asm_count())
```

Sources: [bindings/python/keystone/keystone.py:100-115]()/[bindings/python/keystone/keystone.py:212-213]()

### Other Language Bindings

Other language bindings implement similar patterns:

- **Ruby**: Raises exceptions with error messages
- **Node.js**: Returns error objects with codes and messages
- **Go**: Returns error interfaces that describe the problem

Each binding adapts to the error handling idioms of its language while preserving the original error information from the C API.

Sources: [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb]()/[bindings/nodejs/consts/keystone.js]()/[bindings/go/keystone/keystone_const.go]()

## Best Practices for Error Handling

When using Keystone, follow these best practices for error handling:

1. **Always check return values** from API functions to detect errors
2. **Use `ks_errno()` and `ks_strerror()`** to get detailed error information
3. For the `ks_asm()` function:
   - Check if the return value is 0 (success) or -1 (failure)
   - If failure, use `ks_errno()` to get the specific error code
   - Use `ks_strerror()` to get a human-readable error message

4. **When using language bindings**:
   - Use try/catch or equivalent mechanisms to handle exceptions
   - Inspect the error object/exception for detailed information
   - Check the documentation for binding-specific error handling

### Example: Error Handling in C

```c
ks_engine *ks;
unsigned char *encoding;
size_t size, count;
ks_err err;

// Initialize engine
if ((err = ks_open(KS_ARCH_X86, KS_MODE_32, &ks)) != KS_ERR_OK) {
    printf("ERROR: failed on ks_open(), error = %s\n", ks_strerror(err));
    return -1;
}

// Try to assemble code
if (ks_asm(ks, "mov eax, invalid", 0, &encoding, &size, &count) != 0) {
    err = ks_errno(ks);
    printf("ERROR: failed on ks_asm() with count = %zu, error = %s\n", 
           count, ks_strerror(err));
    return -1;
}

// Free resources
ks_free(encoding);
ks_close(ks);
```

### Example: Error Handling in Python

```python
from keystone import *

try:
    # Initialize engine
    ks = Ks(KS_ARCH_X86, KS_MODE_32)
    
    # Try to assemble code
    encoding, count = ks.asm("mov eax, invalid")
except KsError as e:
    print("ERROR: %s" % e)
```

Sources: [bindings/python/sample.py]()/[llvm/keystone/ks.cpp]()

By following these patterns and using the provided error handling mechanisms, you can build robust applications that gracefully handle errors when working with the Keystone Assembler Engine.

---

# Page: Assembly Processing Pipeline

# Assembly Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/include/llvm/MC/MCAsmLayout.h](llvm/include/llvm/MC/MCAsmLayout.h)
- [llvm/include/llvm/MC/MCAssembler.h](llvm/include/llvm/MC/MCAssembler.h)
- [llvm/lib/MC/ELFObjectWriter.cpp](llvm/lib/MC/ELFObjectWriter.cpp)
- [llvm/lib/MC/MCAsmBackend.cpp](llvm/lib/MC/MCAsmBackend.cpp)
- [llvm/lib/MC/MCAssembler.cpp](llvm/lib/MC/MCAssembler.cpp)
- [llvm/lib/MC/MCFragment.cpp](llvm/lib/MC/MCFragment.cpp)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



## Purpose

This page documents the internal process that transforms assembly source code into machine code in the Keystone Engine. It covers the step-by-step flow from parsing raw assembly text to generating executable binary output, including the handling of operands, expressions, and relocations.

For details about specific target architecture implementations, see [Target Architecture Support](#4), and for information about the API used to interact with this pipeline, see [Core API](#2).

## Assembly Processing Overview

The Keystone assembler processes assembly code through a pipeline consisting of two main phases:

1. **Parsing Phase**: Transforms assembly text into internal instruction representations
2. **Encoding Phase**: Converts these representations into machine code

```mermaid
flowchart LR
    Input["Assembly Source"] --> Parsing
    Parsing --> MCInst["Internal Representation\n(MCInst)"]
    MCInst --> Encoding
    Encoding --> Output["Machine Code"]
    
    subgraph "Parsing Phase"
        Parsing
    end
    
    subgraph "Encoding Phase"
        Encoding
    end
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:267-270](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:818-819]()

## Parsing Phase

The parsing phase transforms raw assembly text into an internal representation that the assembler can process. This involves lexical analysis, instruction parsing, and operand handling.

### Lexical Analysis

Assembly source code is first processed by a lexical analyzer that breaks the input into tokens, such as:
- Instruction mnemonics
- Registers
- Immediate values
- Memory operand expressions
- Directives

The lexer processes the input stream one token at a time, handling both assembly syntax and comments, according to the appropriate assembly dialect (AT&T or Intel).

```mermaid
flowchart LR
    Source["Assembly Source"] --> Lexer["Lexer (AsmLexer)"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["Parser (MCAsmParser)"]
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:120-126](), [llvm/lib/MC/MCParser/AsmParser.cpp:599-671]()

### Instruction Parsing

The parser consumes the token stream to recognize instructions and their operands. It creates an internal representation for each instruction using `MCInst` objects, which store:

- The instruction opcode
- Operands (registers, immediates, memory references)
- Any prefixes or modifiers

For x86 assembly, this process is handled differently based on the assembly dialect:

```mermaid
flowchart TD
    Parser["Parser"] --> SyntaxCheck["Check Syntax Type"]
    SyntaxCheck -->|AT&T Syntax| ATTParser["ParseATTOperand()"]
    SyntaxCheck -->|Intel Syntax| IntelParser["ParseIntelOperand()"]
    ATTParser --> CreateMCInst["Create MCInst"]
    IntelParser --> CreateMCInst
    CreateMCInst --> Verify["Verify and Adjust Operands"]
    
    subgraph "Instruction Operand Parsing"
        SyntaxCheck
        ATTParser
        IntelParser
        Verify
    end
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-796](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:911-912]()

### Expression Handling

The parser also handles complex expressions that may appear in assembly code, such as:
- Arithmetic expressions (e.g., `[base + index*scale + disp]` in Intel syntax)
- Label references
- Section-relative addresses

Expressions are parsed into an abstract syntax tree represented by `MCExpr` objects, which can later be evaluated to concrete values during encoding.

```mermaid
flowchart TD
    Parser["Parser"] --> Expr["Parse Expression"]
    Expr --> BinOp["Parse Binary Operator"]
    Expr --> Paren["Parse Parenthesized Expression"]
    Expr --> Value["Parse Primary Value"]
    
    BinOp --> AST["Expression AST (MCExpr)"]
    Paren --> AST
    Value --> AST
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:246-253](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:797-802]()

## Encoding Phase

Once instructions are parsed into the internal representation, they must be encoded into the appropriate machine code.

### Pattern Matching

For each parsed instruction, the assembler needs to determine the correct machine code pattern:

1. The parsed instruction is matched against target-specific instruction patterns
2. The best matching pattern is selected based on operand types and constraints
3. If no match is found, an error is reported

```mermaid
flowchart TD
    MCInst["MCInst"] --> Match["Match Instruction Pattern"]
    Match --> |Found| FoundPattern["Select Best Pattern"]
    Match --> |Not Found| Error["Error Handling"]
    FoundPattern --> Encode["Emit Machine Code"]
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:827-841]()

### Instruction Encoding

The encoding step transforms the matched instruction into its binary representation:

1. The target-specific `MCCodeEmitter` is used to produce the machine code
2. Special encodings for prefixes, opcodes, ModR/M bytes, and SIB bytes are applied
3. Operands are encoded according to their type and instruction format

```mermaid
flowchart LR
    MCInst["MCInst"] --> CodeEmitter["MCCodeEmitter"]
    CodeEmitter --> EncodeOpcode["Encode Opcode/Prefix"]
    EncodeOpcode --> EncodeOperands["Encode Operands"]
    EncodeOperands --> EncodeMemOp["Encode Memory Operands"]
    EncodeOperands --> EncodeImm["Encode Immediates"]
    EncodeMemOp --> Output["Machine Code"]
    EncodeImm --> Output
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:156-158](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:384-629]()

### Fixups and Relocations

Some references in assembly code can't be fully resolved during assembly, requiring fixups or relocations:

1. References to labels or symbols whose addresses aren't yet known
2. PC-relative addressing that requires computing offsets
3. References that may need to be adjusted by a linker

The assembler handles these through a fixup mechanism:

```mermaid
flowchart TD
    Encoding["Encoding"] --> Fixups["Detect Fixup Needs"]
    Fixups --> |Can Resolve| Evaluate["Evaluate Fixup"]
    Fixups --> |Can't Resolve| Record["Record Relocation"]
    Evaluate --> Apply["Apply Fixup Value"]
    Record --> Output["Output with Relocation Info"]
    Apply --> Output
```

Sources: [llvm/lib/MC/MCAssembler.cpp:147-262](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:304-381]()

## End-to-End Pipeline

The following diagram presents the complete assembly processing pipeline in Keystone:

```mermaid
flowchart TD
    AsmSource["Assembly Source"] --> Lexer["Lexer (AsmLexer)"]
    Lexer --> TokenStream["Token Stream"]
    TokenStream --> Parser["Parser (MCAsmParser)"]
    Parser --> TargetParser["Target Parser (X86AsmParser)"]
    TargetParser --> CreateMCInst["Create MCInst"]
    CreateMCInst --> MatchInst["Match & Validate Instruction"]
    MatchInst --> Emitter["Code Emitter (X86MCCodeEmitter)"]
    Emitter --> EncodeInst["Encode Instruction"]
    EncodeInst --> Fixups["Process Fixups"]
    Fixups --> MachineCode["Machine Code"]
    
    subgraph "Parsing Phase"
        Lexer
        TokenStream
        Parser
        TargetParser
        CreateMCInst
        MatchInst
    end
    
    subgraph "Encoding Phase"
        Emitter
        EncodeInst
        Fixups
    end
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:710-714](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:827-828](), [llvm/lib/MC/MCAssembler.cpp:472-488]()

## Key Components and Their Interactions

The following diagram illustrates the key classes involved in the assembly processing pipeline and their interactions:

```mermaid
classDiagram
    class MCAsmParser {
        +parseStatement()
        +parseExpression()
        +Lex()
    }
    
    class MCTargetAsmParser {
        +ParseInstruction()
        +MatchAndEmitInstruction()
    }
    
    class X86AsmParser {
        +ParseRegister()
        +ParseATTOperand()
        +ParseIntelOperand()
    }
    
    class MCInst {
        +getOpcode()
        +getOperand()
        +addOperand()
    }
    
    class MCCodeEmitter {
        +encodeInstruction()
    }
    
    class X86MCCodeEmitter {
        +EmitByte()
        +EmitImmediate()
        +EmitMemModRMByte()
    }
    
    class MCAssembler {
        +evaluateFixup()
        +layoutFragment()
        +writeObject()
    }
    
    class MCAsmLayout {
        +getFragmentOffset()
        +getSymbolOffset()
    }
    
    MCAsmParser --> MCTargetAsmParser : uses
    MCTargetAsmParser <|-- X86AsmParser : implements
    X86AsmParser --> MCInst : creates
    MCInst --> MCCodeEmitter : input to
    MCCodeEmitter <|-- X86MCCodeEmitter : implements
    X86MCCodeEmitter --> MCAssembler : uses
    MCAssembler --> MCAsmLayout : creates
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:120-130](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:63-916](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-172](), [llvm/lib/MC/MCAssembler.cpp:46-52]()

## Special Handling for X86 Architecture

The X86 architecture has several unique aspects in the assembly processing pipeline:

### Address Size and Operand Resolution

In x86 assembly, the same mnemonic might represent different instruction encodings based on:
- Operating mode (16/32/64-bit)
- Operand sizes (8/16/32/64-bit)
- Address forms (register base, scaled index, displacement)

The parser resolves these ambiguities by examining:
- Architecture mode
- Instruction prefixes
- Explicit size specifiers

```mermaid
flowchart TD
    ParseOp["Parse Operand"] --> CheckType["Check Operand Type"]
    CheckType -->|Register| ParseReg["Parse Register"]
    CheckType -->|Memory| ParseMem["Parse Memory Operand"]
    CheckType -->|Immediate| ParseImm["Parse Immediate"]
    
    ParseMem --> DetectForm["Detect Addressing Form"]
    DetectForm -->|Base+Offset| BaseOffset["Base+Displacement"]
    DetectForm -->|SIB| SIBForm["Scale-Index-Base"]
    DetectForm -->|RIP-relative| RIPRel["RIP-relative"]
    
    BaseOffset --> MemEncoding["Memory Encoding"]
    SIBForm --> MemEncoding
    RIPRel --> MemEncoding
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:384-424](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:384-424]()

### RIP-Relative Addressing

64-bit x86 code can use RIP-relative addressing, which is handled specially:

1. The parser identifies memory references using RIP as the base register
2. During encoding, these references are converted to PC-relative offsets
3. The fixup mechanism handles the calculation of the appropriate displacement

| Addressing Form | Syntax Example | Encoding Form |
|-----------------|----------------|---------------|
| RIP-relative | `[RIP+0x1000]` | ModR/M with special encoding |
| Absolute | `[0x401000]` | ModR/M with 32-bit displacement |
| Base+Index+Disp | `[RAX+RCX*2+0x10]` | ModR/M + SIB + displacement |

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:406-430]()

## Error Handling

Throughout the assembly processing pipeline, various error conditions are detected and handled:

1. **Parser errors**: Syntax errors, unknown mnemonics, invalid operands
2. **Encoding errors**: Instructions that can't be encoded in the current mode
3. **Fixup errors**: References that can't be resolved

Error handling in the pipeline uses a combination of:
- Early validation during parsing to catch syntax errors
- Later validation during matching/encoding to catch semantic errors
- Error codes propagated back to the API caller

```mermaid
flowchart TD
    Input["Input"] --> Parser["Parser"]
    Parser -->|Valid| Encoder["Encoder"]
    Parser -->|Invalid| ParserError["Parser Error"]
    Encoder -->|Valid| Output["Output"]
    Encoder -->|Invalid| EncoderError["Encoder Error"]
    
    ParserError --> ReturnError["Return Error Code"]
    EncoderError --> ReturnError
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:710-723](), [llvm/lib/MC/MCAssembler.cpp:147-164]()

## Integration with the Keystone API

The assembly processing pipeline is exposed to users through the Keystone API, primarily through the `ks_asm` function. The pipeline's components are initialized when a Keystone engine instance is created:

1. The appropriate target and syntax mode are selected
2. The parser, assembler, and encoder components are initialized
3. When the user calls `ks_asm()`, the pipeline processes the input and returns the output

Each stage reports errors through the API's error code mechanism, which can be queried by applications using the engine.

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:673-769](), [llvm/lib/MC/MCAssembler.cpp:476-471]()

---

# Page: Parsing Phase

# Parsing Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/include/llvm/MC/MCParser/MCAsmLexer.h](llvm/include/llvm/MC/MCParser/MCAsmLexer.h)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp](llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp)
- [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp](llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp)
- [llvm/lib/Target/ARM/MCTargetDesc/ARMTargetStreamer.cpp](llvm/lib/Target/ARM/MCTargetDesc/ARMTargetStreamer.cpp)
- [llvm/lib/Target/ARM/MCTargetDesc/CMakeLists.txt](llvm/lib/Target/ARM/MCTargetDesc/CMakeLists.txt)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/all_archs_branch_addr.py](suite/regress/all_archs_branch_addr.py)
- [suite/regress/arm_adr_thumb.py](suite/regress/arm_adr_thumb.py)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



This page documents the parsing phase of the Keystone Assembler Engine, which is the first major step in the assembly process. During this phase, assembly language text is converted into an internal representation that can be processed by the encoding phase to generate machine code. For information about how parsed instructions are converted to machine code, see [Encoding Phase](#3.2).

## Parsing Process Overview

The parsing phase transforms assembly language source code into an internal representation called MCInst (Machine Code Instruction). This process involves lexical analysis to break the input into tokens, followed by syntactic analysis to build valid instruction representations.

```mermaid
flowchart TD
    Source["Assembly Source Text"] --> Lexer["MCAsmLexer"]
    Lexer --> |"Tokens"| Parser["MCAsmParser"]
    Parser --> |"Generic Parsing"| TargetParser["Target-specific Parser\n(X86AsmParser, ARMAsmParser, etc.)"]
    TargetParser --> |"Parse Mnemonic & Operands"| Operands["MCParsedAsmOperand objects"]
    Operands --> MCInst["MCInst object with opcode and operands"]
    MCInst --> EncodingPhase["Encoding Phase"]
    
    style Source fill:#f9f9f9,stroke:#333,stroke-width:1px
    style EncodingPhase fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:99-128](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-796]()

## Core Components

### Lexer

The MCAsmLexer breaks down assembly source text into tokens such as identifiers, numbers, symbols, and operators. It's the foundation of the parsing process.

```mermaid
classDiagram
    class MCAsmLexer {
        -SmallVector<AsmToken> CurTok
        -SMLoc ErrLoc
        -std::string Err
        +Lex() AsmToken
        +getTok() AsmToken
        +peekTok() AsmToken
    }
    
    class AsmToken {
        -TokenKind Kind
        -StringRef Str
        -APInt IntVal
        +getKind() TokenKind
        +getString() StringRef
        +getIntVal() int64_t
        +getLoc() SMLoc
    }
    
    MCAsmLexer "1" --> "*" AsmToken : produces
```

Sources: [llvm/include/llvm/MC/MCParser/MCAsmLexer.h:132-227](), [llvm/lib/MC/MCParser/AsmParser.cpp:655-672]()

### Parser

The MCAsmParser is the base parser that handles assembly language constructs that are common across architectures, such as directives, labels, and expressions. It delegates architecture-specific parsing to the target parsers.

```mermaid
classDiagram
    class MCAsmParser {
        -AsmLexer Lexer
        -MCContext& Ctx
        -MCStreamer& Out
        +parseStatement() bool
        +parseExpression() bool
        +parseDirective() bool
    }
    
    class MCTargetAsmParser {
        +ParseInstruction() bool
        +MatchAndEmitInstruction() bool
        +ParseRegister() bool
    }
    
    class X86AsmParser {
        -ParseOperand() X86Operand*
        -ParseATTOperand() X86Operand*
        -ParseIntelOperand() X86Operand*
        -ParseMemOperand() X86Operand*
    }
    
    class ARMAsmParser {
        -parseOperand() bool
        -parseMemory() bool
        -parseRegisterList() bool
    }
    
    MCAsmParser <|-- MCTargetAsmParser
    MCTargetAsmParser <|-- X86AsmParser
    MCTargetAsmParser <|-- ARMAsmParser
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:120-530](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:63-916]()

## Parsing Workflow

When an assembly instruction is parsed, the following sequence of events typically occurs:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Streamer as "MCStreamer"
    participant Parser as "MCAsmParser"
    participant TargetParser as "Target Specific Parser"
    participant Lexer as "MCAsmLexer"
    
    User->>Streamer: Pass assembly code
    Streamer->>Parser: Process assembly code
    
    loop For each statement
        Parser->>Lexer: Lex()
        Lexer-->>Parser: Return token
        
        Parser->>Parser: Parse statement
        
        alt Is instruction
            Parser->>TargetParser: ParseInstruction()
            TargetParser->>Lexer: Get mnemonic
            
            loop For each operand
                TargetParser->>Lexer: Lex operand tokens
                Lexer-->>TargetParser: Return tokens
                TargetParser->>TargetParser: Parse operand
            end
            
            TargetParser->>TargetParser: Create MCInst
            TargetParser-->>Parser: Return success/failure
            
        else Is directive
            Parser->>Parser: Parse directive
        else Is label
            Parser->>Parser: Handle label
        end
    end
    
    Parser-->>Streamer: Return parsed instructions
    Streamer-->>User: Return success/error
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:674-768](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-918]()

## Expression Parsing

A key aspect of the parsing phase is handling expressions, particularly in operands. Keystone uses a recursive descent parser to handle expressions like `[base+index*scale+disp]` in x86 assembly.

### X86 Expression Parsing

The X86AsmParser contains state machines for parsing complex expressions, especially for Intel syntax. The `IntelExprStateMachine` handles parsing of expressions like `[EBP+ECX*4+16]`.

```mermaid
stateDiagram-v2
    [*] --> PLUS: Start
    PLUS --> REGISTER: See register
    PLUS --> INTEGER: See immediate
    PLUS --> LPAREN: See '('
    
    REGISTER --> PLUS: See '+'
    REGISTER --> MINUS: See '-'
    REGISTER --> MULTIPLY: See '*'
    REGISTER --> RBRAC: See ']'
    
    INTEGER --> PLUS: See '+'
    INTEGER --> MINUS: See '-'
    INTEGER --> RBRAC: See ']'
    
    MULTIPLY --> INTEGER: Scale factor
    MULTIPLY --> REGISTER: Index register
    
    LPAREN --> REGISTER: See register
    LPAREN --> INTEGER: See immediate
    
    RPAREN --> PLUS: See '+'
    RPAREN --> MINUS: See '-'
    RPAREN --> RBRAC: See ']'
    
    RBRAC --> [*]: End of memory operand
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:299-750]()

## Architecture-Specific Parsing

Each supported architecture in Keystone has its own parser that handles the specific syntax and semantics of that architecture's assembly language.

### X86 Syntax Variants

The X86AsmParser supports both AT&T and Intel syntax:

| Feature | AT&T Syntax | Intel Syntax |
|---------|-------------|--------------|
| Operand Order | Source, Destination | Destination, Source |
| Register Naming | %eax | EAX |
| Immediate Prefix | $ | none |
| Memory Operand | disp(%base,%index,scale) | [base+index*scale+disp] |
| Method | ParseATTOperand() | ParseIntelOperand() |

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:787-795]()

### ARM Parsing

The ARMAsmParser handles ARM-specific constructs like predication (conditional execution), register lists, and shifting:

```mermaid
flowchart TD
    ARMInst["ARM Instruction\n(e.g., 'ADD r0, r1, r2, LSL #2')"] --> |"Parse"| Mnemonic["Mnemonic\n(ADD)"]
    ARMInst --> |"Parse"| Cond["Condition Code\n(optional)"]
    ARMInst --> |"Parse"| Operands["Operands\n(r0, r1, r2 LSL #2)"]
    
    Operands --> Dest["Destination Register\n(r0)"]
    Operands --> Src1["Source Register 1\n(r1)"]
    Operands --> ShiftOp["Shifted Operand\n(r2 LSL #2)"]
    
    ShiftOp --> SrcReg["Source Register\n(r2)"]
    ShiftOp --> ShiftType["Shift Type\n(LSL)"]
    ShiftOp --> ShiftAmt["Shift Amount\n(#2)"]
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:402-439]()

## Operand Parsing

The parsing of operands is one of the most complex parts of the parsing phase. Each architecture supports different types of operands with their own syntax rules.

### X86 Operand Types

The X86 architecture supports various operand types that require specific parsing logic:

| Operand Type | Example | Parser Method |
|--------------|---------|--------------|
| Register | EAX | ParseRegister() |
| Immediate | $0x10 or 10h | parsePrimaryExpr() |
| Memory | [EAX+4*EBX+10] | ParseMemOperand() |
| Memory (AT&T) | 10(%eax,%ebx,4) | ParseMemOperand() |

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:968-1091](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-805]()

## Error Handling

The parser includes robust error handling to provide meaningful feedback when assembly code contains errors:

```mermaid
flowchart TD
    Error["Error Detection"] --> Syntax["Syntax Errors\n(Invalid tokens)"]
    Error --> Semantic["Semantic Errors\n(Invalid operands)"]
    Error --> Arch["Architecture Errors\n(Unsupported features)"]
    
    Syntax --> Token["Invalid token"]
    Syntax --> Unexpected["Unexpected token"]
    
    Semantic --> RegMismatch["Register size mismatch"]
    Semantic --> InvalidMem["Invalid memory reference"]
    
    Arch --> UnsupportedInst["Unsupported instruction"]
    Arch --> UnsupportedAddressing["Unsupported addressing mode"]
    
    Error --> |"Report"| ErrorCode["Error Code\n(KS_ERR_*)"]
    Error --> |"Report"| ErrorMsg["Error Message"]
```

Sources: [llvm/lib/MC/MCParser/AsmParser.cpp:600-620](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:752-769]()

## Internal Representation

The end result of the parsing phase is a collection of MCInst objects, each representing a machine instruction with its opcode and operands. This internal representation serves as the input to the encoding phase.

```mermaid
classDiagram
    class MCInst {
        -unsigned Opcode
        -SmallVector~MCOperand~ Operands
        +getOpcode() unsigned
        +getOperand(unsigned) MCOperand
        +addOperand(MCOperand)
    }
    
    class MCOperand {
        -union {
            -unsigned RegVal
            -int64_t ImmVal
            -const MCExpr* ExprVal
        }
        +isReg() bool
        +isImm() bool
        +isExpr() bool
        +getReg() unsigned
        +getImm() int64_t
        +getExpr() const MCExpr*
    }
    
    MCInst "1" *-- "*" MCOperand: contains
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:818-828]()

## Integration with Encoding Phase

After the parsing phase is complete, the internal representation is passed to the encoding phase, which is responsible for generating the actual machine code. The output of the parsing phase (MCInst objects) serves as the direct input to the encoding phase.

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:156-181](), [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:71-93]()

---

# Page: Encoding Phase

# Encoding Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/include/llvm/MC/MCAsmLayout.h](llvm/include/llvm/MC/MCAsmLayout.h)
- [llvm/include/llvm/MC/MCAssembler.h](llvm/include/llvm/MC/MCAssembler.h)
- [llvm/lib/MC/ELFObjectWriter.cpp](llvm/lib/MC/ELFObjectWriter.cpp)
- [llvm/lib/MC/MCAsmBackend.cpp](llvm/lib/MC/MCAsmBackend.cpp)
- [llvm/lib/MC/MCAssembler.cpp](llvm/lib/MC/MCAssembler.cpp)
- [llvm/lib/MC/MCFragment.cpp](llvm/lib/MC/MCFragment.cpp)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



The Encoding Phase in Keystone is the critical process where parsed assembly instructions are transformed into machine code bytes. This phase takes the internal representation of instructions created during the [Parsing Phase](#3.1) and converts them into their corresponding binary encodings according to the target architecture's instruction set.

This document describes how Keystone implements the encoding process, the key components involved, and how fixups and relocations are handled to produce the final machine code.

## Encoding Pipeline Overview

The encoding phase follows a well-defined pipeline that transforms instructions from their parsed representation to binary machine code.

```mermaid
flowchart TD
    subgraph "Encoding Pipeline"
        direction LR
        MCInst["MCInst (Parsed Instruction)"] --> CodeEmitter["Target-specific MCCodeEmitter"]
        CodeEmitter --> EncodeInstruction["encodeInstruction()"]
        EncodeInstruction --> EvaluateFixups["Evaluate Fixups"]
        EvaluateFixups --> EmitMachineCode["Emit Machine Code"]
    end
    
    ParsedOps["Parsed Operands"] -->|used by| MCInst
    MCFixups["MCFixups"] -->|resolved during| EvaluateFixups
    Layout["MCAsmLayout"] -->|provides offsets for| EvaluateFixups
    EmitMachineCode -->|writes to| ObjWriter["MCObjectWriter"]
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:156-171](), [llvm/lib/MC/MCAssembler.cpp:147-263]()

## Key Components of the Encoding Phase

### MCCodeEmitter

The `MCCodeEmitter` is the core component responsible for converting instruction representations (`MCInst`) into machine code. Keystone implements target-specific emitters (such as `X86MCCodeEmitter`) to handle the encoding logic for each supported architecture.

```mermaid
classDiagram
    direction LR
    class MCCodeEmitter {
        <<abstract>>
        +encodeInstruction(MCInst, stream, fixups, STI, error)
    }
    
    class X86MCCodeEmitter {
        -MCContext& Ctx
        -MCInstrInfo& MCII
        +encodeInstruction(MCInst, stream, fixups, STI, error)
        -EmitByte(unsigned char, curByte, OS)
        -EmitConstant(uint64_t, Size, curByte, OS)
        -EmitImmediate(MCOperand, SMLoc, Size, fixupKind, curByte, OS, fixups, error)
        -EmitMemModRMByte(MCInst, Op, RegOpcodeField, TSFlags, curByte, OS, fixups, STI)
    }
    
    MCCodeEmitter <|-- X86MCCodeEmitter
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-171]()

The `X86MCCodeEmitter` implements encoding logic specific to x86/x64 architectures, including:

1. Opcode emission
2. ModR/M byte encoding 
3. SIB byte encoding
4. Immediate operand emission
5. Handling of addressing modes

### MCAssembler and MCAsmLayout

The `MCAssembler` manages the overall assembly process, while `MCAsmLayout` maintains layout information for code fragments and symbols.

```mermaid
classDiagram
    direction LR
    class MCAssembler {
        +MCContext& Context
        +MCAsmBackend& Backend
        +MCCodeEmitter& Emitter
        +MCObjectWriter& Writer
        +evaluateFixup(MCAsmLayout, MCFixup, MCFragment, MCValue&, uint64_t&)
        +computeFragmentSize(MCAsmLayout, MCFragment)
        +getFragmentOffset(Fragment)
        +getSymbolOffset(Symbol)
    }
    
    class MCAsmLayout {
        +MCAssembler& Assembler
        +SectionOrder: vector<MCSection*>
        +LastValidFragment: map
        +getFragmentOffset(MCFragment)
        +getSymbolOffset(MCSymbol)
        +isFragmentValid(MCFragment)
        +layoutFragment(MCFragment)
    }
    
    MCAssembler "1" -- "1" MCAsmLayout: uses
```

Sources: [llvm/include/llvm/MC/MCAssembler.h:58-238](), [llvm/include/llvm/MC/MCAsmLayout.h:29-103]()

## Instruction Encoding Process

The encoding process is primarily implemented in the `encodeInstruction()` method of the architecture-specific `MCCodeEmitter` class:

1. The emitter receives an `MCInst` object containing the parsed instruction
2. It determines the appropriate encoding format based on instruction attributes
3. It emits the instruction prefix bytes (if any)
4. It emits the opcode byte(s)
5. It emits the ModR/M and SIB bytes (if necessary)
6. It emits immediate operands and displacement values

For x86 architecture, the encoding process is particularly complex due to the variable-length instruction format, multiple addressing modes, and prefixes.

```mermaid
flowchart TD
    MCInst["MCInst"] --> CheckTSFlags["Check Target-Specific Flags"]
    CheckTSFlags --> EmitPrefixes["Emit Prefixes"]
    EmitPrefixes --> EmitOpcode["Emit Opcode"]
    EmitOpcode --> HasModRM{Has ModRM?}
    HasModRM -- Yes --> EmitModRM["Emit ModRM Byte"]
    HasModRM -- No --> HasImmediate{Has Immediate?}
    EmitModRM --> HasSIB{Needs SIB?}
    HasSIB -- Yes --> EmitSIB["Emit SIB Byte"]
    HasSIB -- No --> HasDisplacement{Has Displacement?}
    EmitSIB --> HasDisplacement
    HasDisplacement -- Yes --> EmitDisplacement["Emit Displacement"]
    HasDisplacement -- No --> HasImmediate
    EmitDisplacement --> HasImmediate
    HasImmediate -- Yes --> EmitImmediate["Emit Immediate"]
    HasImmediate -- No --> Done["Done"]
    EmitImmediate --> Done
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:156-171](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:304-381]()

## Fixups and Relocations

Fixups are used to represent parts of the instruction that require special handling during encoding, typically when the exact value is not known at encoding time:

1. **Symbol references**: When referencing a symbol whose address is not yet known
2. **PC-relative offsets**: For jump and call instructions with targets not yet resolved
3. **Section-relative offsets**: For accessing data in other sections

```mermaid
flowchart TD
    subgraph "Fixup Resolution Process"
        direction LR
        MCFixup["MCFixup"] --> |contains| FixupValue["MCExpr (Fixup Value)"]
        FixupValue --> EvaluateExpr["Evaluate Expression"]
        EvaluateExpr --> IsResolved{Fully Resolved?}
        IsResolved -- Yes --> EmitValue["Emit Value"]
        IsResolved -- No --> CreateRelocation["Create Relocation"]
        CreateRelocation --> EmitPlaceholder["Emit Placeholder"]
    end
    
    MCAssembler --> |evaluates| EvaluateExpr
    MCAsmLayout --> |provides symbol & fragment offsets| EvaluateExpr
```

Sources: [llvm/lib/MC/MCAssembler.cpp:147-263](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:304-381]()

### Fixup Processing

When a fixup is encountered during encoding, Keystone follows these steps:

1. Try to evaluate the fixup expression based on current layout information
2. If the expression is fully resolved, compute the final value and emit it
3. If not fully resolved (e.g., refers to undefined symbols):
   - If a symbol resolver is registered, attempt to resolve using it
   - Otherwise, report an error (`KS_ERR_ASM_SYMBOL_MISSING`)

## Common Encoding Scenarios

### Memory Operand Encoding in x86

Memory operands in x86 require multiple components to be encoded:

```mermaid
flowchart LR
    MemOperand["Memory Operand"] --> SegOverride["Segment Override (optional)"]
    MemOperand --> ModRM["ModR/M Byte"]
    ModRM --> |if needed| SIB["SIB Byte"]
    ModRM --> |if needed| Displacement["Displacement (1, 2, or 4 bytes)"]
    
    subgraph "ModR/M Byte"
        direction TB
        Mod["Mod (2 bits)"] --- Reg["Reg (3 bits)"]
        Reg --- RM["R/M (3 bits)"]
    end
    
    subgraph "SIB Byte"
        direction TB
        Scale["Scale (2 bits)"] --- Index["Index (3 bits)"]
        Index --- Base["Base (3 bits)"]
    end
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:383-630]()

### RIP-Relative Addressing in x64

The x64 architecture supports RIP-relative addressing, which is handled specially during encoding:

1. Check if the memory operand uses RIP-relative addressing
2. Emit ModR/M byte with specific encoding (Mod=00, R/M=101)
3. Encode the displacement value relative to the instruction pointer
4. Apply appropriate fixups for symbol references

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:404-429]()

## Example Encoding Flow

Here's a practical example of the encoding process for a common x86 instruction:

| Assembly | Parse Phase Output | Encode Phase Output |
|----------|-------------------|---------------------|
| `MOV EAX, [EBX+4]` | `MCInst{Opcode=MOV32rm, Operands=[EAX, EBX, NoReg, 1, Disp=4, NoSeg]}` | `8B 43 04` |
| `JMP 0x1000` | `MCInst{Opcode=JMP_1, Operands=[ImmTarget=0x1000]}` | `E9 FB 0F 00 00` (if current address = 0x0) |
| `ADD QWORD PTR [RAX], 1` | `MCInst{Opcode=ADD64mi8, Operands=[RAX, NoReg, 1, Disp=0, NoSeg, Imm=1]}` | `48 83 00 01` |

The encoding phase handles:
- Selecting the appropriate instruction encoding based on operands
- Generating the correct addressing mode encoding
- Calculating relative offsets for branches
- Applying prefixes for operand size overrides (e.g., 64-bit operations in x64 mode)

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:304-381](), [suite/test_xedparse.py:17-147]()

## Encoding Architecture Specifics

While the encoding process follows the same general pattern across architectures, each target has its own specific encoding logic. Some examples:

### x86/x64 Architecture

- Variable-length instructions (1-15 bytes)
- Complex addressing modes with ModR/M and SIB bytes
- Instruction prefixes for operand size, address size, segment overrides
- Special handling for RIP-relative addressing in 64-bit mode

### ARM Architecture

- Fixed-length instructions (4 bytes in ARM mode, 2 bytes in Thumb mode)
- Conditional execution encoding
- Specialized encodings for different instruction categories
- Immediate value rotation or encoding

### RISC-V Architecture

- Fixed-length base instructions (4 bytes)
- Compressed instructions (2 bytes)
- Highly regular encoding patterns

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-171]()

## Conclusion

The Encoding Phase in Keystone is a complex but well-structured process that transforms parsed instructions into machine code. It leverages target-specific encoding logic while maintaining a common framework for handling fixups, relocations, and symbol resolution.

The architecture of this phase allows Keystone to support multiple instruction sets while providing a consistent interface for assembling code across different target architectures.

For information about how fixups and relocations are finalized, see [Fixups and Relocations](#3.3).

---

# Page: Fixups and Relocations

# Fixups and Relocations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [llvm/include/llvm/MC/MCAsmBackend.h](llvm/include/llvm/MC/MCAsmBackend.h)
- [llvm/include/llvm/MC/MCAsmLayout.h](llvm/include/llvm/MC/MCAsmLayout.h)
- [llvm/include/llvm/MC/MCAssembler.h](llvm/include/llvm/MC/MCAssembler.h)
- [llvm/include/llvm/MC/MCFixup.h](llvm/include/llvm/MC/MCFixup.h)
- [llvm/include/llvm/Support/ELF.h](llvm/include/llvm/Support/ELF.h)
- [llvm/lib/MC/ELFObjectWriter.cpp](llvm/lib/MC/ELFObjectWriter.cpp)
- [llvm/lib/MC/MCAsmBackend.cpp](llvm/lib/MC/MCAsmBackend.cpp)
- [llvm/lib/MC/MCAssembler.cpp](llvm/lib/MC/MCAssembler.cpp)
- [llvm/lib/MC/MCFragment.cpp](llvm/lib/MC/MCFragment.cpp)

</details>



This page documents the fixup and relocation system within Keystone's assembly process. This system is essential for handling symbolic references and calculating final values for instruction operands that can't be fully determined during initial assembly.

For information about the parsing phase, see [Parsing Phase](#3.1), and for details on the encoding phase, see [Encoding Phase](#3.2).

## What are Fixups and Relocations?

During assembly, when Keystone encounters a symbol reference or an expression in an instruction operand, it may not immediately know the final value to encode. The assembler creates a "fixup" to mark the location that needs to be patched with the correct value later.

**Fixups** are internal representations of locations in the instruction stream that need values calculated or filled in.

**Relocations** are records in the output file that tell a linker how to modify binary code when loading it, typically used for external references that can't be resolved during assembly.

```mermaid
flowchart TD
    subgraph "Assembly Process"
        ASM["Assembly Code\n(with symbols)"] --> PARSE["Parse Instruction"]
        PARSE --> ENCODE["Encode Instruction"]
        ENCODE --> FIXUP["Create Fixups\nfor symbol references"]
        FIXUP --> EVALUATE["Evaluate Fixups"]
        EVALUATE --> DECISION{"Can resolve?"}
        DECISION -- "Yes" --> APPLY["Apply value directly"]
        DECISION -- "No" --> RELOC["Create Relocation"]
    end
    
    APPLY --> OUTPUT["Final binary with\nresolved values"]
    RELOC --> OBJECT["Object file with\nrelocation records"]
```

Sources: [llvm/lib/MC/MCAssembler.cpp:147-263](), [llvm/lib/MC/MCAssembler.cpp:662-690](), [llvm/include/llvm/MC/MCFixup.h:56-70]()

## Fixup Structure and Types

A fixup in Keystone contains several key components:

1. **Offset**: Position in the fragment where the value needs to be applied
2. **Value**: An MCExpr representing the value/expression that needs evaluation
3. **Kind**: Specifies how to encode the value (size, PC-relative, etc.)
4. **Location**: Source location information for error reporting

```mermaid
classDiagram
    class MCFixup {
        -MCExpr* Value
        -uint32_t Offset
        -unsigned Kind
        -SMLoc Loc
        +create(Offset, Value, Kind)
        +getKind()
        +getOffset()
        +getValue()
    }
    
    class MCFixupKind {
        <<enumeration>>
        FK_Data_1
        FK_Data_2
        FK_Data_4
        FK_Data_8
        FK_PCRel_1
        FK_PCRel_2
        FK_PCRel_4
        FK_PCRel_8
        ...
        FirstTargetFixupKind
    }
    
    MCFixup --> MCFixupKind : uses
```

Keystone supports a range of standard fixup types, including:

| Fixup Type   | Description                          | Size (bits) |
|--------------|--------------------------------------|-------------|
| FK_Data_N    | Direct value insertion               | 8, 16, 32, 64 |
| FK_PCRel_N   | PC-relative value                    | 8, 16, 32, 64 |
| FK_GPRel_N   | GP-relative value (MIPS, etc.)       | 8, 16, 32, 64 |
| FK_SecRel_N  | Section-relative value               | 8, 16, 32, 64 |
| Target-specific | Architecture-dependent fixups     | Varies      |

Sources: [llvm/include/llvm/MC/MCFixup.h:22-54](), [llvm/include/llvm/MC/MCFixup.h:70-95](), [llvm/lib/MC/MCAsmBackend.cpp:23-44]()

## Fixup Processing Workflow

### 1. Fixup Creation

Fixups are created during instruction encoding when the assembler encounters a value that cannot be immediately resolved, such as a symbol reference or complex expression.

```mermaid
sequenceDiagram
    participant App as Assembly Code
    participant Encoder as MCCodeEmitter
    participant Fixup as MCFixup 
    participant Fragment as MCFragment
    
    App->>Encoder: Encode instruction
    Encoder->>Encoder: Encounter symbol reference
    Encoder->>Fixup: create(offset, symbolExpr, kind)
    Fixup->>Fragment: Add fixup to fragment
```

### 2. Fixup Evaluation

During the assembly layout phase, Keystone attempts to evaluate all fixups:

```mermaid
flowchart TD
    Start["Start Layout"] --> EvalFixups["Evaluate Fixups"]
    EvalFixups --> ProcessFixup["Process each fixup"]
    
    ProcessFixup --> Evaluate["evaluateFixup()\nCalculate value"]
    Evaluate --> Decision{"Is fully\nresolvable?"}
    
    Decision -- "Yes" --> SetValue["Calculate final value"]
    Decision -- "No" --> CreateReloc["Create relocation"]
    
    SetValue --> ApplyFixup["applyFixup()\nPatch instruction bytes"]
    CreateReloc --> RecordReloc["Record relocation entry"]
    
    ApplyFixup --> Next["Process next fixup"]
    RecordReloc --> Next
```

The `evaluateFixup()` method ([llvm/lib/MC/MCAssembler.cpp:147-263]()) attempts to resolve the expression in each fixup to a concrete value. It handles:

- Constant values
- Symbol addresses
- Complex expressions (A-B+C)
- PC-relative adjustments
- Symbol resolution callbacks

Sources: [llvm/lib/MC/MCAssembler.cpp:662-690](), [llvm/lib/MC/MCAssembler.cpp:738-770]()

## Relocation Generation

When a fixup cannot be fully resolved during assembly (typically because it references external symbols or requires link-time calculation), Keystone generates a relocation entry in the output file.

### Relocation Entry Structure

```mermaid
classDiagram
    class ELFRelocationEntry {
        uint64_t Offset
        MCSymbol* Symbol
        unsigned Type
        uint64_t Addend
    }
    
    class Relocation {
        r_offset
        r_info (symbol index + type)
        r_addend (for RELA formats)
    }
    
    ELFRelocationEntry --> Relocation : becomes
```

The decision to create a relocation rather than directly applying a value is made in `shouldRelocateWithSymbol()` ([llvm/lib/MC/ELFObjectWriter.cpp:434-530]()). Relocations are typically generated when:

1. The reference is to an undefined symbol
2. The symbol is weak or global (may be preempted)
3. The reference is to a mergeable section with a non-zero offset
4. The architecture requires the relocation (e.g., for TLS or PLT references)

Sources: [llvm/lib/MC/ELFObjectWriter.cpp:552-661](), [llvm/lib/MC/MCAssembler.cpp:662-690]()

## Target-Specific Fixup Handling

Different CPU architectures have unique relocation types and encoding methods. Keystone handles this through the `MCAsmBackend` interface, which provides target-specific implementations for:

```mermaid
classDiagram
    class MCAsmBackend {
        <<interface>>
        +getFixupKindInfo(Kind)
        +applyFixup(Fixup, Data, Value, IsPCRel)
        +processFixupValue(Fixup, Value, IsResolved)
        +fixupNeedsRelaxation(Fixup, Value, Fragment)
    }
    
    class TargetAsmBackend {
        -Specific implementation
    }
    
    TargetAsmBackend --|> MCAsmBackend : implements
```

The key target-specific methods include:

1. **getFixupKindInfo()**: Provides information about how to encode a fixup type
2. **applyFixup()**: Applies a fixup value to the instruction bytes
3. **fixupNeedsRelaxation()**: Determines if a fixup might require instruction resizing
4. **processFixupValue()**: Adjusts the fixup value if necessary for the target

Sources: [llvm/include/llvm/MC/MCAsmBackend.h:66-122](), [llvm/lib/MC/MCAsmBackend.cpp:19-53]()

## Symbol Resolution and Missing Symbols

Keystone provides a symbol resolver callback mechanism to handle undefined symbols. When a fixup references an undefined symbol, Keystone will:

1. Check if a symbol resolver callback is registered
2. Call the resolver to get the symbol value
3. Use the provided value if the resolver handles the symbol
4. Report an error if the symbol cannot be resolved

This allows applications using Keystone to resolve symbols dynamically during assembly:

```mermaid
flowchart TD
    EvalFixup["Evaluate Fixup"] --> SymCheck{"Symbol\ndefined?"}
    SymCheck -- "Yes" --> UseSymOffset["Use symbol offset"]
    SymCheck -- "No" --> ResolverCheck{"Resolver\nregistered?"}
    
    ResolverCheck -- "Yes" --> CallResolver["Call resolver\ncallback"]
    ResolverCheck -- "No" --> Error["Return error\nKS_ERR_ASM_SYMBOL_MISSING"]
    
    CallResolver --> ResolverResult{"Symbol\nresolved?"}
    ResolverResult -- "Yes" --> UseResolvedValue["Use resolved value"]
    ResolverResult -- "No" --> Error
```

Sources: [llvm/lib/MC/MCAssembler.cpp:205-223]()

## Fixup Application

Once a fixup value is determined, it needs to be encoded into the instruction bytes. This is handled by the `applyFixup()` method in the target-specific backend.

The encoding process typically involves:

1. Calculating the bits that need to be modified
2. Applying any necessary transformations (like PC-relative adjustments)
3. Encoding the bits according to instruction format rules
4. Writing the encoded value back to the instruction bytes

Each architecture has its own rules for how values are encoded in instructions, which is why this is handled by target-specific code.

Sources: [llvm/include/llvm/MC/MCAsmBackend.h:90-92](), [llvm/lib/MC/MCAssembler.cpp:738-770]()

## Summary

Keystone's fixup and relocation system is a critical part of the assembly process, allowing for:

1. Deferred resolution of symbol references
2. Complex expression evaluation
3. Architecture-specific value encoding
4. Generation of relocations for linker processing

This system bridges the gap between assembly-time and link-time symbol resolution, enabling assembly of code with external references and position-dependent calculations.

---

# Page: Target Architecture Support

# Target Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



This page documents the architecture support in the Keystone Assembler Engine, explaining which CPU architectures are supported, how they are initialized, and how to use architecture-specific features. For information about the core API, see [Core API](#2).

## Overview of Supported Architectures

Keystone supports multiple CPU architectures through a modular design built on LLVM's Machine Code (MC) layer. Each architecture is represented by an enumeration value in the `ks_arch` type defined in the public API.

```mermaid
graph TD
    A["Keystone Engine"] --> B["Architecture Support"]
    B --> C1["KS_ARCH_ARM"]
    B --> C2["KS_ARCH_ARM64"]
    B --> C3["KS_ARCH_MIPS"]
    B --> C4["KS_ARCH_X86"]
    B --> C5["KS_ARCH_PPC"]
    B --> C6["KS_ARCH_SPARC"]
    B --> C7["KS_ARCH_SYSTEMZ"]
    B --> C8["KS_ARCH_HEXAGON"]
    B --> C9["KS_ARCH_EVM"]
    B --> C10["KS_ARCH_RISCV"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style C2 fill:#f9f9f9,stroke:#333
    style C3 fill:#f9f9f9,stroke:#333
    style C4 fill:#f9f9f9,stroke:#333
    style C5 fill:#f9f9f9,stroke:#333
    style C6 fill:#f9f9f9,stroke:#333
    style C7 fill:#f9f9f9,stroke:#333
    style C8 fill:#f9f9f9,stroke:#333
    style C9 fill:#f9f9f9,stroke:#333
    style C10 fill:#f9f9f9,stroke:#333
```

Sources: [include/keystone/keystone.h:57-69](), [llvm/keystone/ks.cpp:155-187]()

## Architecture and Mode Combinations

Each architecture supports specific modes that can be combined with the architecture when initializing the engine. The available modes include endianness options and architecture-specific settings.

| Architecture | Supported Modes | Description |
|--------------|----------------|-------------|
| ARM | `KS_MODE_ARM`, `KS_MODE_THUMB`, `KS_MODE_V8`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` | ARM 32-bit with various execution states |
| ARM64 | `KS_MODE_LITTLE_ENDIAN` | AArch64 architecture |
| MIPS | `KS_MODE_MIPS32`, `KS_MODE_MIPS64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` | MIPS 32/64-bit with endianness options |
| X86 | `KS_MODE_16`, `KS_MODE_32`, `KS_MODE_64` | X86 with different bit widths |
| PPC | `KS_MODE_PPC32`, `KS_MODE_PPC64`, `KS_MODE_LITTLE_ENDIAN`, `KS_MODE_BIG_ENDIAN` | PowerPC 32/64-bit with endianness options |
| SPARC | `KS_MODE_SPARC32`, `KS_MODE_SPARC64`, `KS_MODE_BIG_ENDIAN` | SPARC architecture |
| SystemZ | - | S390X architecture |
| Hexagon | - | Hexagon architecture |
| EVM | - | Ethereum Virtual Machine architecture |
| RISCV | `KS_MODE_RISCV32`, `KS_MODE_RISCV64`, `KS_MODE_LITTLE_ENDIAN` | RISC-V 32/64-bit |

Sources: [include/keystone/keystone.h:72-100](), [llvm/keystone/ks.cpp:274-417]()

## Architecture Initialization Process

The architecture initialization happens in the `ks_open()` function. This process involves several steps to set up the appropriate LLVM backend components for the specified architecture.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ksOpen as "ks_open()"
    participant ksStruct as "ks_struct"
    participant InitKs as "InitKs()"
    participant LLVMComponents as "LLVM Components"
    
    User->>ksOpen: Call with arch, mode, &ks
    ksOpen->>ksStruct: Create new engine instance
    ksOpen->>ksOpen: Validate architecture and mode
    ksOpen->>ksOpen: Determine triple name based on arch/mode
    ksOpen->>InitKs: Initialize backend components
    InitKs->>LLVMComponents: createMCRegInfo
    InitKs->>LLVMComponents: createMCAsmInfo
    InitKs->>LLVMComponents: createMCInstrInfo
    InitKs->>LLVMComponents: createMCSubtargetInfo
    InitKs->>LLVMComponents: createMCAsmBackend
    InitKs-->>ksOpen: Return initialization status
    ksOpen-->>User: Return engine handle or error
```

Sources: [llvm/keystone/ks.cpp:203-255](), [llvm/keystone/ks.cpp:259-525]()

Key components initialized for each architecture:

1. **MCRegisterInfo** - Register definitions and information
2. **MCAsmInfo** - Assembly syntax information 
3. **MCInstrInfo** - Instruction definitions
4. **MCSubtargetInfo** - CPU features and capabilities
5. **MCAsmBackend** - Assembly backend for instruction encoding

## Architecture-Specific Assembly Process

When the user calls `ks_asm()` to convert assembly code to machine code, the engine uses the following components to handle architecture-specific assembly:

```mermaid
flowchart TD
    A["ks_asm()"] --> B["Initialize MCContext"]
    B --> C["Create MCCodeEmitter"]
    C --> D["Create MCObjectStreamer"]
    D --> E["Create MCAsmParser"]
    E --> F["Create MCTargetAsmParser"]
    F --> G["Configure syntax options"]
    G --> H["Run parser on assembly string"]
    H --> I["Encode instructions to machine code"]
    I --> J["Return encoded bytes"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
```

Sources: [llvm/keystone/ks.cpp:604-716](), [llvm/lib/MC/MCParser/AsmParser.cpp:674-768]()

The architecture-specific parsers (like `X86AsmParser` for x86) handle the assembly syntax recognition and conversion to LLVM's internal MCInst representation. The architecture-specific code emitters (like `X86MCCodeEmitter`) then convert these instructions to the final machine code.

## Special Architecture Handling

### EVM (Ethereum Virtual Machine)

EVM is handled differently from other architectures. Instead of using LLVM's machine code infrastructure, Keystone directly maps EVM opcodes to their binary representations.

```c
// EVM special handling in ks_asm()
if (ks->arch == KS_ARCH_EVM) {
    unsigned short opcode = EVM_opcode(assembly);
    if (opcode == (unsigned short)-1) {
        return -1;
    }
    *insn_size = 1;
    *stat_count = 1;
    encoding = (unsigned char *)malloc(*insn_size);
    encoding[0] = opcode;
    *insn = encoding;
    return 0;
}
```

Source: [llvm/keystone/ks.cpp:617-631]()

### X86 Architecture

X86 supports multiple assembly syntax styles that can be configured using `ks_option()`:

- Intel syntax: `KS_OPT_SYNTAX_INTEL` (default)
- AT&T syntax: `KS_OPT_SYNTAX_ATT`
- NASM syntax: `KS_OPT_SYNTAX_NASM`

Example:
```c
ks_option(ks, KS_OPT_SYNTAX, KS_OPT_SYNTAX_ATT);
```

Source: [llvm/keystone/ks.cpp:555-592]()

## Architecture Detection and Validation

You can check if a particular architecture is supported at runtime using the `ks_arch_supported()` function:

```c
if (ks_arch_supported(KS_ARCH_X86)) {
    // X86 is supported
}
```

This function checks if the architecture was enabled during the build of Keystone:

```c
bool ks_arch_supported(ks_arch arch) {
    switch (arch) {
#ifdef LLVM_ENABLE_ARCH_ARM
        case KS_ARCH_ARM:   return true;
#endif
        // ... other architectures ...
        default:            return false;
    }
}
```

Source: [llvm/keystone/ks.cpp:152-188]()

## Architecture-Specific Error Codes

Some errors are specific to certain architectures. These errors have codes starting from `KS_ERR_ASM_ARCH (512)`:

| Error Code | Description |
|------------|-------------|
| `KS_ERR_ASM_INVALIDOPERAND` | Invalid operand for the architecture |
| `KS_ERR_ASM_MISSINGFEATURE` | Missing CPU feature required for the instruction |
| `KS_ERR_ASM_MNEMONICFAIL` | Invalid mnemonic for the architecture |

Source: [include/keystone/keystone.h:156-160]()

## Architecture Registration and Initialization

When Keystone starts, it initializes support for all enabled architectures through LLVM's target registration mechanism:

```c
static ks_err InitKs(int arch, ks_engine *ks, std::string TripleName) {
    static bool initialized = false;
    if (!initialized) {
        initialized = true;
        // Initialize targets and assembly parsers.
        llvm_ks::InitializeAllTargetInfos();
        llvm_ks::InitializeAllTargetMCs();
        llvm_ks::InitializeAllAsmParsers();
    }
    // ... architecture-specific initialization ...
}
```

Source: [llvm/keystone/ks.cpp:203-255]()

## Using Multiple Architectures

To use multiple architectures in your application, you can create multiple engine instances with different architecture/mode combinations:

```c
ks_engine *ks_x86, *ks_arm, *ks_arm64;

// Initialize X86 engine in 32-bit mode
ks_open(KS_ARCH_X86, KS_MODE_32, &ks_x86);

// Initialize ARM engine in Thumb mode
ks_open(KS_ARCH_ARM, KS_MODE_THUMB, &ks_arm);

// Initialize ARM64 engine
ks_open(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN, &ks_arm64);

// Clean up when done
ks_close(ks_x86);
ks_close(ks_arm);
ks_close(ks_arm64);
```

Each engine instance maintains its own internal state for the specific architecture, allowing you to assemble code for different CPUs concurrently.

Sources: [include/keystone/keystone.h:243-244](), [include/keystone/keystone.h:258-260]()

---

# Page: X86 Architecture

# X86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/ADT/StringRef.h](llvm/include/llvm/ADT/StringRef.h)
- [llvm/lib/MC/MCParser/AsmParser.cpp](llvm/lib/MC/MCParser/AsmParser.cpp)
- [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp](llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp)
- [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp](llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp)
- [suite/regress/arm_blx_rel_thumb.py](suite/regress/arm_blx_rel_thumb.py)
- [suite/regress/test1.py](suite/regress/test1.py)
- [suite/regress/x64_bigint.py](suite/regress/x64_bigint.py)
- [suite/regress/x64_issue9.py](suite/regress/x64_issue9.py)
- [suite/regress/x64_rip_relative.py](suite/regress/x64_rip_relative.py)
- [suite/regress/x86_ds_default.py](suite/regress/x86_ds_default.py)
- [suite/regress/x86_int_3.py](suite/regress/x86_int_3.py)
- [suite/regress/x86_issue9.py](suite/regress/x86_issue9.py)
- [suite/regress/x86_jmp0.py](suite/regress/x86_jmp0.py)
- [suite/regress/x86_jmp_0x33_08.py](suite/regress/x86_jmp_0x33_08.py)
- [suite/regress/x86_jmp_ptr5.py](suite/regress/x86_jmp_ptr5.py)
- [suite/regress/x86_nasm.py](suite/regress/x86_nasm.py)
- [suite/regress/x86_nasm_directives.py](suite/regress/x86_nasm_directives.py)
- [suite/regress/x86_ss_default.py](suite/regress/x86_ss_default.py)
- [suite/test_xedparse.py](suite/test_xedparse.py)

</details>



This document details the X86 architecture support in the Keystone Engine, including 16-bit, 32-bit, and 64-bit modes, instruction parsing, addressing modes, and encoding specifics. For information about other architectures, see their respective pages in the [Target Architecture Support](#4) section.

## Overview

The X86 architecture backend in Keystone provides assembly functionality for x86 and x86-64 instruction sets. It supports various modes (16-bit, 32-bit, and 64-bit) and multiple assembly syntaxes (Intel, AT&T, and NASM).

```mermaid
graph TD
    subgraph "X86 Architecture Component Overview"
        User["User Code"] --> |"ks_asm()"| KS["Keystone API"]
        KS --> X86Backend["X86 Backend"]
        X86Backend --> X86Parser["X86AsmParser"]
        X86Backend --> X86Encoder["X86MCCodeEmitter"]
        X86Parser --> |"Generates"| MCInst["MCInst"]
        MCInst --> X86Encoder
        X86Encoder --> |"Produces"| MachineCode["Machine Code"]
    end
    
    subgraph "Syntax Support"
        X86Parser --> IntelSyntax["Intel Syntax"]
        X86Parser --> ATTSyntax["AT&T Syntax"]
        X86Parser --> NASMSyntax["NASM Syntax"]
    end
    
    subgraph "X86 Mode Support"
        X86Backend --> Mode16["16-bit Mode"]
        X86Backend --> Mode32["32-bit Mode"]
        X86Backend --> Mode64["64-bit Mode"]
    end
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:63-916](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-179]()

## X86 Assembly Processing Pipeline

The X86 architecture in Keystone follows a multi-stage process to convert assembly text into machine code:

```mermaid
flowchart LR
    Assembly["Assembly Source"] --> Lexer["Lexical Analysis"]
    Lexer --> Parser["X86AsmParser"]
    Parser --> |"Parse operands"| Operands["Operand Parsing"]
    Operands --> |"Create MCInst"| MCInst["MCInst"]
    MCInst --> |"Match patterns"| InstrMatch["Instruction Matching"]
    InstrMatch --> |"Encode instruction"| CodeEmitter["X86MCCodeEmitter"]
    CodeEmitter --> |"Emit prefixes"| Prefixes["Prefix Emission"]
    Prefixes --> |"Emit opcode"| Opcode["Opcode Emission"]
    Opcode --> |"Emit ModRM/SIB"| ModRM["ModRM/SIB Encoding"]
    ModRM --> |"Emit immediates"| Immediates["Immediate Encoding"]
    Immediates --> |"Finalize encoding"| MachineCode["Machine Code"]
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-828](), [llvm/lib/MC/MCParser/AsmParser.cpp:674-769](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:156-382]()

## X86 Parser Architecture

The `X86AsmParser` class is the central component responsible for parsing X86 assembly instructions. It recognizes syntax variations, different addressing modes, and builds the internal representation of instructions.

```mermaid
classDiagram
    class MCTargetAsmParser {
        +ParseInstruction()
        +ParseRegister()
        +ParseDirective()
    }
    
    class X86AsmParser {
        -MCAsmParser& Parser
        -MCInstrInfo& MII
        -bool is64BitMode()
        -bool is32BitMode()
        -bool is16BitMode()
        -SwitchMode()
        +ParseInstruction()
        +ParseOperand()
        +ParseATTOperand()
        +ParseIntelOperand()
        +ParseMemOperand()
        +EmitInstruction()
        -MatchAndEmitInstruction()
    }
    
    class X86Operand {
        +CreateReg()
        +CreateImm()
        +CreateMem()
    }
    
    MCTargetAsmParser <|-- X86AsmParser
    X86AsmParser --> X86Operand : creates
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:63-916]()

## Addressing Modes

X86 architecture supports various addressing modes, which are handled by specific parsing logic in the X86AsmParser class.

### Memory Addressing Modes Table

| Addressing Mode | Syntax Example (Intel) | Description | Implementation |
|-----------------|------------------------|-------------|----------------|
| Direct | `[0x1000]` | Direct memory access | `ParseIntelMemOperand` |
| Register Indirect | `[eax]` | Access memory via register | `ParseMemOperand` |
| Base+Displacement | `[eax+0x10]` | Base register plus constant | `EmitMemModRMByte` |
| Base+Index | `[eax+ebx]` | Base register plus index register | `EmitMemModRMByte` |
| Scale-Index-Base | `[eax+ebx*4]` | Base register plus scaled index | `EmitSIBByte` |
| RIP-relative | `[rip+0x100]` | PC-relative addressing (64-bit only) | Special case in `EmitMemModRMByte` |

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:384-630](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:795-806]()

### X86 Memory Addressing Encoding

The encoding of memory operands involves several components, particularly the ModR/M and SIB bytes:

```mermaid
graph TD
    subgraph "ModR/M Byte Structure"
        ModRM["ModR/M Byte"] --> Mod["Mod (2 bits)"]
        ModRM --> Reg["Reg/Opcode (3 bits)"]
        ModRM --> RM["R/M (3 bits)"]
    end
    
    subgraph "SIB Byte Structure"
        SIB["SIB Byte"] --> Scale["Scale (2 bits)"]
        SIB --> Index["Index (3 bits)"]
        SIB --> Base["Base (3 bits)"]
    end
    
    ModRM --> |"R/M=4"| SIB
    
    subgraph "Examples"
        E1["[eax]"] --> |"ModR/M=00 000 000"| Simple
        E2["[eax+disp8]"] --> |"ModR/M=01 000 000"| Disp8
        E3["[eax+ebx*4]"] --> |"ModR/M=00 000 100, SIB"| ComplexSIB
        E4["[rip+disp32]"] --> |"ModR/M=00 000 101"| RIPrel
    end
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:132-147](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:384-630]()

## Instruction Encoding

The `X86MCCodeEmitter` class handles the encoding of X86 instructions into machine code. This involves:

1. Emitting instruction prefixes
2. Emitting the opcode
3. Emitting ModR/M and SIB bytes (if needed)
4. Emitting displacement and immediate values

```mermaid
flowchart TD
    subgraph "X86 Instruction Encoding"
        MCInst["MCInst"] --> Encode["encodeInstruction()"]
        Encode --> CheckPrefix["Check for prefixes"]
        CheckPrefix --> EmitPrefix["Emit prefixes if needed"]
        EmitPrefix --> EmitOpcode["Emit opcode"]
        EmitOpcode --> CheckMemOp["Check for memory operand"]
        CheckMemOp -->|"Has memory operand"| EmitModRM["Emit ModR/M/SIB"]
        CheckMemOp -->|"No memory operand"| CheckRegOp["Check for register operand"]
        CheckRegOp --> EmitRegModRM["Emit register ModR/M"]
        EmitModRM --> EmitImm["Emit immediates"]
        EmitRegModRM --> EmitImm
        EmitImm --> FinalMachineCode["Final machine code"]
    end
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-179](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:304-382]()

## Mode Support

X86 architecture in Keystone supports three execution modes:

1. **16-bit mode**: Uses 16-bit registers and addressing
2. **32-bit mode**: Uses 32-bit registers and addressing (default)
3. **64-bit mode**: Uses 64-bit registers and addressing

The mode affects:
- Register availability
- Instruction encoding
- Default operand sizes
- Addressing modes

```mermaid
graph TD
    subgraph "X86 Mode Selection"
        UserCode["User Code"] --> |"KS_MODE_16"| Mode16["16-bit Mode"]
        UserCode --> |"KS_MODE_32"| Mode32["32-bit Mode (Default)"]
        UserCode --> |"KS_MODE_64"| Mode64["64-bit Mode"]
    end
    
    subgraph "Mode-Specific Features"
        Mode16 --> Seg16["Segment:Offset Addressing"]
        Mode16 --> Reg16["16-bit Registers"]
        
        Mode32 --> Flat32["Flat 32-bit Addressing"]
        Mode32 --> Reg32["32-bit Registers"]
        
        Mode64 --> Flat64["Flat 64-bit Addressing"]
        Mode64 --> Reg64["64-bit Registers"]
        Mode64 --> RIP["RIP-relative Addressing"]
    end
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:854-882]()

## Syntax Support

Keystone supports three main assembly syntaxes for X86:

### Syntax Comparison Table

| Feature | Intel Syntax | AT&T Syntax | NASM Syntax |
|---------|-------------|-------------|-------------|
| Direction | `dest, src` | `src, dest` | `dest, src` |
| Register Prefix | None | `%` prefix | None |
| Immediate Prefix | None | `$` prefix | None |
| Memory Reference | `[address]` | `address` | `[address]` |
| Segment Override | `segment:[address]` | `%segment:address` | `segment:[address]` |
| Directives | `.directive` | `.directive` | `directive` or `[directive]` |

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:884-886](), [suite/regress/x86_nasm.py:15-24](), [suite/regress/x86_nasm_directives.py:15-30]()

### Syntax Processing

```mermaid
flowchart TD
    subgraph "Syntax-Specific Parsing"
        Input["Assembly Input"] --> SyntaxCheck["Check Assembly Dialect"]
        SyntaxCheck -->|"Intel Syntax"| IntelParse["Parse Intel Syntax"]
        SyntaxCheck -->|"AT&T Syntax"| ATTParse["Parse AT&T Syntax"]
        SyntaxCheck -->|"NASM Syntax"| NASMParse["Parse NASM Syntax"]
        
        IntelParse --> IntelOperand["ParseIntelOperand()"]
        ATTParse --> ATTOperand["ParseATTOperand()"]
        NASMParse --> NASMDir["Process NASM Directives"]
        
        IntelOperand --> CommonMCInst["Create MCInst"]
        ATTOperand --> CommonMCInst
        NASMDir --> CommonMCInst
    end
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:786-845](), [llvm/lib/MC/MCParser/AsmParser.cpp:519-526]()

## RIP-Relative Addressing in 64-bit Mode

RIP-relative addressing is a special addressing mode in 64-bit mode, which uses the instruction pointer as a base register for memory access. Keystone has special handling for this addressing mode.

```mermaid
graph TD
    subgraph "RIP-Relative Addressing"
        Instr["Instruction with memory operand"] --> Check64["Check if 64-bit mode"]
        Check64 -->|"Yes"| CheckBaseReg["Check base register"]
        CheckBaseReg -->|"RIP or no base"| UseRIPRel["Use RIP-relative encoding"]
        CheckBaseReg -->|"Other register"| UseNormal["Use normal encoding"]
        UseRIPRel --> CalcDisp["Calculate displacement relative to next instruction"]
        CalcDisp --> EncodeRIPRel["Encode with ModRM=00 000 101"]
    end
```

Sources: [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:400-430](), [suite/regress/x64_rip_relative.py:15-24]()

## Common X86 Instructions and Encodings

Examples of common X86 instruction encodings handled by the Keystone X86 backend:

| Instruction (Intel Syntax) | 32-bit Encoding | 64-bit Encoding | Notes |
|----------------------------|-----------------|------------------|-------|
| `MOV EAX, EBX` | `89 D8` | `89 D8` | Register-to-register move |
| `JMP 0x0` | `EB FE` | `EB FE` | Short relative jump to current address |
| `MOV DWORD PTR [EAX], 1` | `C7 00 01 00 00 00` | N/A | Store immediate to memory |
| `MOV QWORD PTR [RAX], 1` | N/A | `48 C7 00 01 00 00 00` | 64-bit store immediate |
| `MOV RAX, 0x1122334455` | N/A | `48 B8 55 44 33 22 11 00 00 00` | 64-bit immediate load |
| `MOV QWORD PTR [RIP+0x100], 1` | N/A | `48 C7 05 FA 00 00 00 01 00 00 00` | RIP-relative addressing |

Sources: [suite/test_xedparse.py:50-197](), [suite/regress/x64_bigint.py:15-27](), [suite/regress/x86_jmp0.py:15-31]()

## Common Issues and Solutions

Some common issues in X86 assembly with Keystone and their solutions:

1. **Segment Override Prefixes**: By default, Keystone doesn't emit unnecessary segment override prefixes (e.g., DS: or SS:)
2. **64-bit Register Availability**: In 32-bit mode, 64-bit registers like RAX are not available
3. **Immediate Size Limits**: Different instructions have different immediate size limitations
4. **Addressing Mode Restrictions**: Some addressing modes are restricted in certain modes (e.g., 16-bit mode has specific base+index register combinations)

Sources: [suite/regress/x86_ss_default.py:15-25](), [suite/regress/x86_ds_default.py:15-22](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:941-1016]()

## Internal Components and Classes

The main classes involved in X86 architecture support are:

1. **X86AsmParser**: Parses X86 assembly instructions
2. **X86Operand**: Represents various types of X86 operands (register, immediate, memory)
3. **X86MCCodeEmitter**: Converts parsed instructions to machine code
4. **IntelExprStateMachine**: Handles parsing of complex Intel-syntax memory expressions

```mermaid
classDiagram
    class X86AsmParser {
        -MCInstrInfo& MII
        -ParseInstructionInfo* InstInfo
        +MatchAndEmitInstruction()
        +ParseOperand()
        +EmitInstruction()
    }
    
    class X86MCCodeEmitter {
        -MCContext& Ctx
        +encodeInstruction()
        -EmitByte()
        -EmitConstant()
        -EmitImmediate()
        -EmitMemModRMByte()
    }
    
    class IntelExprStateMachine {
        -unsigned BaseReg
        -unsigned IndexReg
        -unsigned Scale
        -int64_t Imm
        +getBaseReg()
        +getIndexReg()
        +getScale()
        +getImm()
    }
    
    X86AsmParser --> X86MCCodeEmitter : uses
    X86AsmParser --> IntelExprStateMachine : uses for Intel syntax
```

Sources: [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:63-321](), [llvm/lib/Target/X86/AsmParser/X86AsmParser.cpp:320-750](), [llvm/lib/Target/X86/MCTargetDesc/X86MCCodeEmitter.cpp:34-179]()

## Conclusion

The X86 architecture backend in Keystone provides robust support for assembling x86 and x86-64 instructions with various syntax options. The parser and emitter components handle the complexities of the x86 instruction set, including different addressing modes, instruction prefixes, and mode-specific features.

Understanding the X86 backend architecture is essential for extending or modifying Keystone's X86 support, as well as for users who need to understand how their assembly code is processed and encoded.

---

# Page: ARM Architecture

# ARM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/MC/MCParser/MCAsmLexer.h](llvm/include/llvm/MC/MCParser/MCAsmLexer.h)
- [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp](llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp)
- [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp](llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp)
- [llvm/lib/Target/ARM/MCTargetDesc/ARMTargetStreamer.cpp](llvm/lib/Target/ARM/MCTargetDesc/ARMTargetStreamer.cpp)
- [llvm/lib/Target/ARM/MCTargetDesc/CMakeLists.txt](llvm/lib/Target/ARM/MCTargetDesc/CMakeLists.txt)
- [suite/regress/all_archs_branch_addr.py](suite/regress/all_archs_branch_addr.py)
- [suite/regress/arm_adr_thumb.py](suite/regress/arm_adr_thumb.py)
- [suite/regress/arm_blx_rel_thumb.py](suite/regress/arm_blx_rel_thumb.py)
- [suite/regress/test1.py](suite/regress/test1.py)
- [suite/regress/x64_bigint.py](suite/regress/x64_bigint.py)
- [suite/regress/x86_ds_default.py](suite/regress/x86_ds_default.py)
- [suite/regress/x86_int_3.py](suite/regress/x86_int_3.py)
- [suite/regress/x86_jmp0.py](suite/regress/x86_jmp0.py)
- [suite/regress/x86_jmp_ptr5.py](suite/regress/x86_jmp_ptr5.py)
- [suite/regress/x86_nasm.py](suite/regress/x86_nasm.py)
- [suite/regress/x86_nasm_directives.py](suite/regress/x86_nasm_directives.py)

</details>



This page documents the ARM architecture support in the Keystone Assembler Engine. It covers how Keystone implements assembly for ARM instructions, including the different instruction sets (ARM, Thumb, Thumb-2), encoding formats, and features specific to ARM architecture. For information about other architectures, refer to [X86 Architecture](#4.1), [AArch64 and MIPS Architectures](#4.3), or [RISC-V Architecture](#4.4).

## ARM Instruction Set Overview

Keystone supports both ARM mode and Thumb mode instruction sets:

- **ARM mode**: 32-bit fixed-length instructions
- **Thumb mode**: 16-bit and 32-bit (Thumb-2) mixed-length instructions
- **ARMv4 through ARMv8**: Various architecture versions with their specific instructions

The ARM support includes various features like conditional execution, different addressing modes, barrel shifter operations, and vector instructions.

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:248-293]()

## ARM Architecture Implementation

The ARM architecture support in Keystone is implemented as a target backend that translates assembly text into machine code. The implementation follows the general LLVM architecture but with ARM-specific components.

```mermaid
flowchart TB
    subgraph "Keystone API Layer"
        ks_asm["ks_asm()"]
    end

    subgraph "ARM Backend Components"
        ARMAsmParser["ARMAsmParser"]
        ARMMCCodeEmitter["ARMMCCodeEmitter"]
        ARMMCTargetDesc["ARMMCTargetDesc"]
    end

    subgraph "LLVM MC Layer"
        MCInst["MCInst Representation"]
        MCFixup["MCFixup (Relocations)"]
        MCStreamer["MCStreamer"]
    end

    ks_asm --> ARMAsmParser
    ARMAsmParser --> MCInst
    MCInst --> ARMMCCodeEmitter
    ARMMCCodeEmitter --> MCFixup
    ARMMCCodeEmitter --> "Machine Code"
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:132-398](), [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:37-95]()

## ARM Assembly Parsing

The `ARMAsmParser` class is responsible for parsing ARM assembly syntax into LLVM's internal representation (MCInst objects). This involves:

1. **Tokenization**: Breaking the assembly text into tokens like instructions, operands, etc.
2. **Instruction Matching**: Matching the tokens to known ARM instructions
3. **Operand Parsing**: Extracting registers, immediates, and addressing modes
4. **Semantic Validation**: Ensuring the instruction and operands are valid for the current ARM mode

The parser handles both ARM and Thumb syntax, toggling between them based on directives or the specified mode.

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Ks as "Keystone API"
    participant Parser as "ARMAsmParser"
    participant LLVM as "LLVM MC Layer"
    
    App->>Ks: ks_asm("mov r0, #1")
    Ks->>Parser: ParseInstruction()
    Parser->>Parser: Parse mnemonic "mov"
    Parser->>Parser: Parse operands "r0" and "#1"
    Parser->>LLVM: Create MCInst
    LLVM->>Parser: Return MCInst
    Parser->>Ks: Return parsed instruction
    Ks->>App: Return encoded bytes
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:385-386]()

### ARM Mode Detection

The ARM backend uses several methods to determine whether to use ARM or Thumb mode:

```cpp
bool isThumb() const {
  // FIXME: Can tablegen auto-generate this?
  return getSTI().getFeatureBits()[ARM::ModeThumb];
}

bool isThumbOne() const {
  return isThumb() && !getSTI().getFeatureBits()[ARM::FeatureThumb2];
}

bool isThumbTwo() const {
  return isThumb() && getSTI().getFeatureBits()[ARM::FeatureThumb2];
}
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:248-257]()

### ARM Version Detection

The ARM backend can detect various ARM architecture versions and extensions:

```cpp
bool hasV6Ops() const {
  return getSTI().getFeatureBits()[ARM::HasV6Ops];
}

bool hasV7Ops() const {
  return getSTI().getFeatureBits()[ARM::HasV7Ops];
}

bool hasV8Ops() const {
  return getSTI().getFeatureBits()[ARM::HasV8Ops];
}
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:261-272]()

## ARM Operand Handling

The ARM backend uses the `ARMOperand` class to represent various types of operands such as:

- Registers
- Immediate values
- Memory references 
- Shifter operands
- Vector operands

Each operand type has specific validation methods to ensure it meets ARM architecture constraints.

```mermaid
classDiagram
    class ARMOperand {
        +KindTy Kind
        +SMLoc StartLoc, EndLoc
        +isReg() bool
        +isImm() bool
        +isMem() bool
        +getImm() const MCExpr*
        +getReg() unsigned
    }
    
    ARMOperand -- "k_Register" : Kind
    ARMOperand -- "k_Immediate" : Kind
    ARMOperand -- "k_Memory" : Kind
    ARMOperand -- "k_ShiftedRegister" : Kind
    ARMOperand -- "k_VectorList" : Kind
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:403-579]()

## ARM Instruction Encoding

After parsing, the `ARMMCCodeEmitter` class converts the MCInst representation to binary machine code. This involves:

1. **Instruction Selection**: Finding the appropriate encoding for each instruction
2. **Operand Encoding**: Converting operands to their binary representation
3. **Fixup Generation**: Creating relocations for labels and symbols
4. **Post-processing**: Special handling for Thumb2 instructions

ARM has complex encoding rules that vary based on the instruction class and ARM/Thumb mode.

### ARM vs Thumb Encoding

The encoding process differs significantly between ARM and Thumb modes:

```cpp
bool isThumb(const MCSubtargetInfo &STI) const {
  return STI.getFeatureBits()[ARM::ModeThumb];
}

bool isThumb2(const MCSubtargetInfo &STI) const {
  return isThumb(STI) && STI.getFeatureBits()[ARM::FeatureThumb2];
}
```

Sources: [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:56-61]()

### Branch Instruction Encoding

The ARM backend has specialized encoding for branch instructions, which require calculating relative offsets:

```mermaid
flowchart TD
    Start["Branch Instruction (b, bl, blx)"]
    CheckMode["Check ARM/Thumb Mode"]
    CalcOffset["Calculate Branch Offset"]
    EncodeARMBranch["Encode ARM Branch Format"]
    EncodeThumbBranch["Encode Thumb Branch Format"]
    EncodeThumb2Branch["Encode Thumb-2 Branch Format"]
    AddFixup["Add Relocation for Labels"]
    End["Final Encoded Instruction"]
    
    Start --> CheckMode
    CheckMode -->|"ARM Mode"| CalcOffset
    CheckMode -->|"Thumb Mode"| CalcOffset
    CalcOffset -->|"ARM Mode"| EncodeARMBranch
    CalcOffset -->|"Thumb Mode (16-bit)"| EncodeThumbBranch
    CalcOffset -->|"Thumb-2 Mode (32-bit)"| EncodeThumb2Branch
    EncodeARMBranch --> AddFixup
    EncodeThumbBranch --> AddFixup
    EncodeThumb2Branch --> AddFixup
    AddFixup --> End
```

Sources: [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:606-672](), [suite/regress/arm_blx_rel_thumb.py:1-23]()

## ARM-Specific Features

### Conditional Execution

ARM supports conditional execution of instructions using condition codes:

```cpp
StringRef splitMnemonic(StringRef Mnemonic, unsigned &PredicationCode,
                        bool &CarrySetting, unsigned &ProcessorIMod,
                        StringRef &ITMask);
```

This function extracts condition codes from mnemonics (e.g., "addeq" for "add if equal").

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:239-241]()

### IT Blocks (If-Then)

Thumb-2 supports IT (If-Then) blocks for conditional execution:

```cpp
struct {
  ARMCC::CondCodes Cond;    // Condition for IT block.
  unsigned Mask:4;          // Condition mask for instructions.
  bool FirstCond;           // Explicit flag for the first instruction
  unsigned CurPosition;     // Current position in parsing of IT block.
} ITState;
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:149-167]()

### Addressing Modes

ARM supports various addressing modes for memory operations:

| Addressing Mode | Example Syntax | Description |
|-----------------|----------------|-------------|
| Register Offset | `[r0, r1]` | Base register + offset register |
| Immediate Offset | `[r0, #4]` | Base register + immediate |
| Pre-indexed | `[r0, #4]!` | Update base register before access |
| Post-indexed | `[r0], #4` | Update base register after access |
| Scaled Register | `[r0, r1, LSL #2]` | Base register + shifted register |

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:502-514](), [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:159-162]()

## Usage Examples

### Basic ARM Assembly

```python
from keystone import *

# Initialize ARM in ARM mode
ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)

# Assemble simple instruction
encoding, count = ks.asm(b"add r0, r1, r2")
print("Encoded bytes:", [hex(x) for x in encoding])
```

### Thumb Mode Assembly

```python
from keystone import *

# Initialize ARM in Thumb mode
ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)

# Assemble instructions in Thumb mode
encoding, count = ks.asm(b"movs r0, #1\nadd r0, r1")
print("Encoded bytes:", [hex(x) for x in encoding])
```

Sources: [suite/regress/arm_blx_rel_thumb.py:1-23](), [suite/regress/arm_adr_thumb.py:1-16]()

### Branch Instructions

Branch instructions handle address calculation automatically:

```python
# Initialize ARM in Thumb mode
ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)

# Branch to an absolute address (with current PC at 0x865351d4)
encoding, count = ks.asm(b"blx 0x86535200", addr=0x865351d4)
# Results in encoding: [0x0, 0xf0, 0x14, 0xe8]
```

Sources: [suite/regress/arm_blx_rel_thumb.py:1-23](), [suite/regress/all_archs_branch_addr.py:19-29]()

## ARM vs Thumb Mode Differences

| Feature | ARM Mode | Thumb Mode | Thumb-2 Mode |
|---------|----------|------------|--------------|
| Instruction Width | 32-bit | 16-bit | 16-bit and 32-bit |
| Instruction Density | Lower | Higher | Higher |
| Performance | High | Medium | High |
| Conditional Execution | All instructions | Limited (IT blocks) | Limited (IT blocks) |
| Register Access | All registers | Limited | All registers |
| Encoding Method | Fixed 32-bit | Compressed 16-bit | Mixed 16/32-bit |

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:248-257](), [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:56-61]()

## Implementation Details

### ARM Parser and Encoder Classes

The ARM backend in Keystone consists of two main components:

1. **ARMAsmParser**: Parses ARM assembly syntax
2. **ARMMCCodeEmitter**: Encodes ARM instructions to machine code

These components interact with LLVM's MC (Machine Code) layer.

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:132-398](), [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:37-95]()

### ARM Instruction Flow

```mermaid
flowchart LR
    AsmString["ARM Assembly String"]
    Tokenizer["MCAsmLexer (Tokenization)"]
    ARMAsmParser["ARMAsmParser"]
    MCInst["MCInst"]
    ARMMCCodeEmitter["ARMMCCodeEmitter"]
    MachineCode["Machine Code Bytes"]
    
    AsmString --> Tokenizer
    Tokenizer --> ARMAsmParser
    ARMAsmParser --> MCInst
    MCInst --> ARMMCCodeEmitter
    ARMMCCodeEmitter --> MachineCode
```

Sources: [llvm/lib/Target/ARM/AsmParser/ARMAsmParser.cpp:385-396](), [llvm/lib/Target/ARM/MCTargetDesc/ARMMCCodeEmitter.cpp:434-437](), [llvm/include/llvm/MC/MCParser/MCAsmLexer.h:133-162]()

---

# Page: AArch64 and MIPS Architectures

# AArch64 and MIPS Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/lib/MC/MCParser/DarwinAsmParser.cpp](llvm/lib/MC/MCParser/DarwinAsmParser.cpp)
- [llvm/lib/Target/AArch64/AArch64GenAsmMatcher.inc](llvm/lib/Target/AArch64/AArch64GenAsmMatcher.inc)
- [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp](llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp)
- [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp](llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp)
- [llvm/lib/Target/ARM/ARMGenAsmMatcher.inc](llvm/lib/Target/ARM/ARMGenAsmMatcher.inc)
- [llvm/lib/Target/Mips/AsmParser/MipsAsmParser.cpp](llvm/lib/Target/Mips/AsmParser/MipsAsmParser.cpp)
- [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp](llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp)
- [llvm/lib/Target/PowerPC/PPCGenAsmMatcher.inc](llvm/lib/Target/PowerPC/PPCGenAsmMatcher.inc)
- [llvm/lib/Target/Sparc/SparcGenAsmMatcher.inc](llvm/lib/Target/Sparc/SparcGenAsmMatcher.inc)
- [llvm/lib/Target/SystemZ/SystemZGenAsmMatcher.inc](llvm/lib/Target/SystemZ/SystemZGenAsmMatcher.inc)

</details>



This page documents how Keystone Engine implements support for the AArch64 (ARM64) and MIPS instruction set architectures. It covers the assembly parsing, instruction encoding, and key components specific to these architectures within the Keystone codebase. For information about X86 architecture support, see [X86 Architecture](#4.1). For information about ARM architecture, see [ARM Architecture](#4.2).

## AArch64 Architecture

AArch64 (or ARM64) is the 64-bit execution state of the ARMv8 architecture. Keystone's implementation provides comprehensive support for assembling AArch64 instructions.

### AArch64 Assembly Parsing

The AArch64 assembly parser is responsible for converting assembly text into machine code instructions. The parser is implemented through the `AArch64AsmParser` class which extends `MCTargetAsmParser`.

```mermaid
classDiagram
    class MCTargetAsmParser {
        +ParseInstruction()
        +ParseDirective()
        +MatchAndEmitInstruction()
    }
    class AArch64AsmParser {
        -StringRef Mnemonic
        -StringMap~pair~bool, unsigned~~ RegisterReqs
        +bool ParseInstruction()
        +bool ParseRegister()
        +bool ParseDirective()
        +bool showMatchError()
        +bool parseOperand()
    }
    class AArch64Operand {
        -KindTy Kind
        -MCContext& Ctx
        +bool isReg()
        +bool isImm()
        +bool isToken()
        +bool isShifter()
        +bool isExtend()
    }
    MCTargetAsmParser <|-- AArch64AsmParser
    AArch64AsmParser -- AArch64Operand : creates and uses
```

The parser processes assembly instructions through the following workflow:

```mermaid
flowchart TD
    A["Assembly Text"] --> B["AArch64AsmParser::ParseInstruction()"]
    B --> C["Parse Mnemonic"]
    C --> D["Parse Operands"]
    D --> E["parseOperand() for each operand"]
    E --> F["Create AArch64Operand objects"]
    F --> G["MatchAndEmitInstruction()"]
    G --> H["Convert to MCInst"]
    H --> I["Encode with AArch64MCCodeEmitter"]
    I --> J["Machine Code"]
```

The parser handles different types of operands including registers, immediates, memory addresses, and special operands like shifts and extends.

Sources: [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp:1-147](), [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp:148-324]()

### AArch64 Operand Handling

`AArch64Operand` represents a parsed machine instruction operand and provides methods to validate and extract information from different types of operands.

Key operand types include:
- Registers (GPR, FPR, Vector registers)
- Immediates (with various constraints)
- Memory references
- Shifts and extends
- Tokens and conditions

The operand class provides numerous methods to validate constraints such as:
- Valid immediate ranges
- Register class compatibility
- Shift and extend amount validity
- Vector element access validity

Sources: [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp:150-400](), [llvm/lib/Target/AArch64/AsmParser/AArch64AsmParser.cpp:401-600]()

### AArch64 Code Emission

The `AArch64MCCodeEmitter` class is responsible for converting the parsed and matched instructions (represented as `MCInst` objects) into their binary representation.

```mermaid
classDiagram
    class MCCodeEmitter {
        +getBinaryCodeForInstr()
        +encodeInstruction()
    }
    class AArch64MCCodeEmitter {
        -MCContext& Ctx
        +uint64_t getBinaryCodeForInstr()
        +unsigned getMachineOpValue()
        +uint32_t getAddSubImmOpValue()
        +uint32_t getBranchTargetOpValue()
        +uint32_t getMoveWideImmOpValue()
        +void encodeInstruction()
    }
    MCCodeEmitter <|-- AArch64MCCodeEmitter
```

The emitter handles various encoding tasks:

1. **Instruction encoding** - Converting MCInst to binary representation
2. **Operand encoding** - Special handling for different operand types 
3. **Fixup generation** - For relocatable references
4. **Optimizations** - For particular instruction patterns

Sources: [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp:27-65](), [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp:66-146]()

### AArch64 Instruction Encoding Process

The encoding process for AArch64 instructions follows these steps:

```mermaid
flowchart TD
    A["MCInst Object"] --> B["getBinaryCodeForInstr()"]
    B --> C["Encode each operand"]
    C --> D1["getMachineOpValue() for registers"]
    C --> D2["getAddSubImmOpValue() for immediates"]
    C --> D3["getBranchTargetOpValue() for branches"]
    C --> D4["getLoadLiteralOpValue() for load literals"]
    C --> D5["getMoveWideImmOpValue() for move immediates"]
    D1 --> E["Combine encoded fields"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    E --> F["Apply fixups for relocations"]
    F --> G["32-bit instruction word"]
```

Different instruction types have specialized encoding methods:

- **Branch instructions**: Handled by `getBranchTargetOpValue()`
- **Memory operations**: Handled by `getLdStUImm12OpValue()`
- **Immediate operations**: Handled by `getMoveWideImmOpValue()`, `getAddSubImmOpValue()`
- **Vector operations**: Handled by `getVecShifterOpValue()`, `getMoveVecShifterOpValue()`

Sources: [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp:147-245](), [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp:246-350]()

## MIPS Architecture

MIPS (Microprocessor without Interlocked Pipeline Stages) is a RISC-based instruction set architecture. Keystone supports both 32-bit and 64-bit MIPS variants.

### MIPS Assembly Parsing

The MIPS assembly parser is implemented in the `MipsAsmParser` class which extends `MCTargetAsmParser`. It handles parsing of MIPS assembly instructions with support for various MIPS ISA extensions and ABI variants.

```mermaid
classDiagram
    class MCTargetAsmParser {
        +ParseInstruction()
        +ParseDirective()
        +MatchAndEmitInstruction()
    }
    class MipsAsmParser {
        -MipsABIInfo ABI
        -SmallVector~MipsAssemblerOptions~ AssemblerOptions
        -bool IsLittleEndian
        +bool ParseInstruction()
        +bool ParseRegister()
        +bool ParseDirective()
        +bool parseOperand()
        +bool isGP64bit()
        +bool isFP64bit()
    }
    class MipsOperand {
        -KindTy Kind
        -MipsAsmParser& AsmParser
        +bool isReg()
        +bool isImm()
        +unsigned getGPR32Reg()
        +unsigned getGPR64Reg()
    }
    class MipsAssemblerOptions {
        -unsigned ATReg
        -bool Reorder
        -bool Macro
        -FeatureBitset Features
    }
    MCTargetAsmParser <|-- MipsAsmParser
    MipsAsmParser -- MipsOperand : creates and uses
    MipsAsmParser *-- MipsAssemblerOptions : maintains
```

The parser provides rich support for MIPS-specific features:

1. **ISA Variants** - MIPS32/64, microMIPS
2. **ABI Support** - O32, N32, N64, FPXX
3. **Directives** - .set, .module, .ent, .cpload, etc.
4. **Pseudo-Instructions** - Expansions to actual machine instructions

Sources: [llvm/lib/Target/Mips/AsmParser/MipsAsmParser.cpp:106-184](), [llvm/lib/Target/Mips/AsmParser/MipsAsmParser.cpp:185-266]()

### MIPS Operand Handling

`MipsOperand` represents a parsed MIPS machine instruction operand. It handles the various operand types for MIPS instructions:

```mermaid
flowchart TD
    A["MipsOperand"] --> B{Kind?}
    B -->|k_Immediate| C["Constant or expression value"]
    B -->|k_Memory| D["Base + Offset address"]
    B -->|k_PhysRegister| E["Physical register"]
    B -->|k_RegisterIndex| F["Register index"]
    B -->|k_Token| G["Simple token"]
    B -->|k_RegList| H["Register list"]
    B -->|k_RegPair| I["Register pair"]
    
    F --> J{RegKind?}
    J -->|RegKind_GPR| K["GPR (General Purpose Register)"]
    J -->|RegKind_FGR| L["FGR (Floating-point Register)"]
    J -->|RegKind_FCC| M["FCC (Floating-point Condition Code)"]
    J -->|RegKind_ACC| N["ACC (Accumulator)"]
    J -->|RegKind_MSA128| O["MSA (MIPS SIMD Architecture)"]
```

The operand class provides numerous validation methods:
- `isImmWithinRange`: Check if immediate is within specified bounds
- `getGPR32Reg`/`getGPR64Reg`: Extract register numbers
- `isSImm16`: Check for signed 16-bit immediate
- `isMemoryOperand`: Validate memory address format

Sources: [llvm/lib/Target/Mips/AsmParser/MipsAsmParser.cpp:557-700]()

### MIPS Code Emission

The `MipsMCCodeEmitter` class handles the conversion of parsed MIPS instructions into their binary representation. It supports both big-endian and little-endian encoding.

```mermaid
classDiagram
    class MCCodeEmitter {
        +getBinaryCodeForInstr()
        +encodeInstruction()
    }
    class MipsMCCodeEmitter {
        -MCContext& Ctx
        -bool IsLittleEndian
        +void EmitByte()
        +void EmitInstruction()
        +uint32_t getBranchTargetOpValue()
        +uint32_t getBranchTarget26OpValue()
        +void encodeInstruction()
    }
    MCCodeEmitter <|-- MipsMCCodeEmitter
```

The MIPS code emitter provides:

1. **Endianness handling** - Support for both big and little-endian encoding
2. **Instruction lowering** - For pseudo instructions and large shifts
3. **Branch target encoding** - PC-relative addressing calculations
4. **MicroMIPS support** - Special handling for microMIPS encoding

Sources: [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:31-80](), [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:115-150]()

### MIPS Instruction Encoding Process

The encoding process for MIPS instructions follows these steps:

```mermaid
flowchart TD
    A["MCInst Object"] --> B["Check for Instruction Lowering"]
    B --> C["getBinaryCodeForInstr()"]
    C --> D["Encode each operand"]
    D --> E1["getMachineOpValue() for registers"]
    D --> E2["getBranchTargetOpValue() for branches"]
    D --> E3["getJumpTargetOpValue() for jumps"]
    D --> E4["getMemEncoding() for memory ops"]
    E1 --> F["Combine encoded fields"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G["Apply microMIPS transformation if needed"]
    G --> H["Handle endianness"]
    H --> I["32-bit instruction word"]
```

The emitter has special handling for microMIPS encoding, which requires byte reordering and different opcodes compared to standard MIPS encoding.

Sources: [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:147-219](), [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:220-286]()

## Architecture Integration with Keystone Core

Both AArch64 and MIPS architectures integrate with the Keystone Engine core through a consistent interface. 

```mermaid
flowchart TD
    A["Keystone API (ks_asm)"] --> B["Target-specific MCTargetAsmParser"]
    B --> C1["AArch64AsmParser"] & C2["MipsAsmParser"]
    C1 --> D1["ParseInstruction()"]
    C2 --> D2["ParseInstruction()"]
    D1 --> E1["MatchAndEmitInstruction()"]
    D2 --> E2["MatchAndEmitInstruction()"]
    E1 --> F1["AArch64MCCodeEmitter::encodeInstruction()"]
    E2 --> F2["MipsMCCodeEmitter::encodeInstruction()"]
    F1 --> G["Binary Machine Code"]
    F2 --> G
```

The key integration points include:

1. **Architecture Registration** - Each architecture registers its parsers and emitters with Keystone
2. **Common Interface** - All architectures implement the same base interfaces
3. **Feature Flags** - Architecture-specific features are exposed through feature flags
4. **Error Handling** - Common error reporting mechanism across all architectures

Architectures can be selected and configured through the Keystone API:

```c
// Initialize AArch64 engine in little endian mode
ks_engine *ks;
ks_open(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN, &ks);

// Initialize MIPS engine (MIPS32)  
ks_engine *ks;
ks_open(KS_ARCH_MIPS, KS_MODE_MIPS32, &ks);
```

Sources: [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp:175-180](), [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:36-47]()

## Architecture-Specific Features and Optimizations

### AArch64 Features

The AArch64 implementation in Keystone includes several optimizations and special handling:

1. **Large Shifts** - Instructions like DSLL with shift amounts >= 32 are automatically lowered to their appropriate variants (DSLL32)
2. **MOVZ/MOVN Selection** - The emitter can select between MOVZ and MOVN instructions based on which would produce shorter code
3. **PC-relative Addressing** - Special handling for PC-relative addressing modes like ADR and ADRP
4. **Vector Operations** - Comprehensive support for NEON vector instructions and addressing modes

Sources: [llvm/lib/Target/AArch64/MCTargetDesc/AArch64MCCodeEmitter.cpp:493-522]()

### MIPS Features

The MIPS implementation provides:

1. **Instruction Lowering** - For DSLL, DSRL, DSRA, DROTR instructions with large shift amounts
2. **DEXT/DINS Instruction Selection** - Based on position and size operands
3. **Endianness Handling** - Support for both big and little-endian encoding with appropriate byte swapping
4. **MicroMIPS Support** - Special encoding for the compressed microMIPS instruction set
5. **Branch Target Optimization** - For PC-relative branches and jumps

Sources: [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:52-82](), [llvm/lib/Target/Mips/MCTargetDesc/MipsMCCodeEmitter.cpp:83-113]()

## Summary

Keystone provides robust support for both AArch64 and MIPS architectures through a consistent architecture interface pattern. The implementation leverages LLVM's MC layer infrastructure while providing architecture-specific optimizations. Both architectures follow the same general pattern:

1. An assembly parser that extends `MCTargetAsmParser`
2. Operand classes that handle parsing and validation
3. A code emitter that extends `MCCodeEmitter`
4. Special handling for architecture-specific features

This modular design enables Keystone to support multiple architectures while maintaining a consistent API and allowing for architecture-specific optimizations.

---

# Page: RISC-V Architecture

# RISC-V Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llvm/include/llvm/ADT/Triple.h](llvm/include/llvm/ADT/Triple.h)
- [llvm/lib/MC/MCObjectFileInfo.cpp](llvm/lib/MC/MCObjectFileInfo.cpp)
- [llvm/lib/MC/MCParser/MCTargetAsmParser.cpp](llvm/lib/MC/MCParser/MCTargetAsmParser.cpp)
- [llvm/lib/Support/Triple.cpp](llvm/lib/Support/Triple.cpp)
- [llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp](llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVAsmBackend.cpp](llvm/lib/Target/RISCV/MCTargetDesc/RISCVAsmBackend.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVAsmBackend.h](llvm/lib/Target/RISCV/MCTargetDesc/RISCVAsmBackend.h)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.cpp](llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCAsmInfo.cpp](llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCAsmInfo.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCTargetDesc.cpp](llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCTargetDesc.cpp)
- [llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCTargetDesc.h](llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCTargetDesc.h)
- [llvm/lib/Target/RISCV/RISCVGenAsmMatcher.inc](llvm/lib/Target/RISCV/RISCVGenAsmMatcher.inc)
- [llvm/lib/Target/RISCV/RISCVGenCompressInstEmitter.inc](llvm/lib/Target/RISCV/RISCVGenCompressInstEmitter.inc)
- [llvm/lib/Target/RISCV/RISCVGenInstrInfo.inc](llvm/lib/Target/RISCV/RISCVGenInstrInfo.inc)
- [llvm/lib/Target/RISCV/RISCVGenMCCodeEmitter.inc](llvm/lib/Target/RISCV/RISCVGenMCCodeEmitter.inc)
- [llvm/lib/Target/RISCV/RISCVGenRegisterInfo.inc](llvm/lib/Target/RISCV/RISCVGenRegisterInfo.inc)
- [llvm/lib/Target/RISCV/RISCVGenSubtargetInfo.inc](llvm/lib/Target/RISCV/RISCVGenSubtargetInfo.inc)
- [llvm/lib/Target/RISCV/RISCVGenSystemOperands.inc](llvm/lib/Target/RISCV/RISCVGenSystemOperands.inc)
- [llvm/lib/Target/RISCV/TargetInfo/RISCVTargetInfo.cpp](llvm/lib/Target/RISCV/TargetInfo/RISCVTargetInfo.cpp)
- [llvm/lib/Target/RISCV/TargetInfo/RISCVTargetInfo.h](llvm/lib/Target/RISCV/TargetInfo/RISCVTargetInfo.h)

</details>



This document explains the RISC-V architecture support in Keystone Assembler Engine, covering both 32-bit (RV32) and 64-bit (RV64) variants. It describes the implementation details, assembly parsing, encoding mechanisms, and supported features of RISC-V in Keystone.

For general information about Keystone's architecture-independent components, see [Core API](#2). For assembly processing details, see [Assembly Processing Pipeline](#3).

## Overview of RISC-V Support

Keystone provides comprehensive support for the RISC-V instruction set architecture through two main target architectures: RV32 (32-bit) and RV64 (64-bit). The implementation follows the RISC-V modular design philosophy with a base ISA and optional extensions.

### Supported Features

The RISC-V implementation in Keystone includes support for:

| Feature | Description |
|---------|-------------|
| Base ISA | RV32I (32-bit) and RV64I (64-bit) base integer instructions |
| Extension M | Integer multiplication and division |
| Extension A | Atomic memory operations |
| Extension F | Single-precision floating-point |
| Extension D | Double-precision floating-point |
| Extension C | Compressed 16-bit instructions |
| RV32E | Embedded variant with reduced register set (16 rather than 32 GPRs) |

These features can be selectively enabled or disabled through the Keystone API's feature flags.

Sources: [llvm/lib/Target/RISCV/RISCVGenSubtargetInfo.inc:13-46](), [llvm/lib/Target/RISCV/TargetInfo/RISCVTargetInfo.cpp:29-32]()

### RISC-V Architecture Components

```mermaid
graph TD
    User["User Application"] --> |"uses"| API["Keystone API"]
    API --> |"creates"| RISCV["RISCV Target"]
    RISCV --> |"creates"| Parser["RISCVAsmParser"]
    RISCV --> |"creates"| CodeEmitter["RISCVMCCodeEmitter"]
    RISCV --> |"creates"| Backend["RISCVAsmBackend"]
    
    Parser --> |"produces"| MCInst["MCInst Instructions"]
    MCInst --> |"encoded by"| CodeEmitter
    CodeEmitter --> |"generates"| MachineCode["Machine Code & Fixups"]
    MachineCode --> |"resolved by"| Backend
    Backend --> |"produces"| FinalBinary["Final Binary"]
    
    subgraph "Core Components"
        Parser
        CodeEmitter
        Backend
    end
```

Sources: [llvm/lib/Target/RISCV/MCTargetDesc/RISCVMCTargetDesc.cpp:38-97](), [llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp:40-174]()

## Register Set

RISC-V defines several register sets that are implemented in Keystone. These include general-purpose integer registers, floating-point registers, and control/status registers.

### Integer Registers (X0-X31)

RISC-V has 32 general-purpose integer registers (16 for RV32E variant), each 32 or 64 bits wide depending on the base architecture.

| Register Number | ABI Name | Description |
|-----------------|----------|-------------|
| x0 | zero | Hardwired zero |
| x1 | ra | Return address |
| x2 | sp | Stack pointer |
| x3 | gp | Global pointer |
| x4 | tp | Thread pointer |
| x5-x7 | t0-t2 | Temporary registers |
| x8 | s0/fp | Saved register / frame pointer |
| x9 | s1 | Saved register |
| x10-x11 | a0-a1 | Function arguments / return values |
| x12-x17 | a2-a7 | Function arguments |
| x18-x27 | s2-s11 | Saved registers |
| x28-x31 | t3-t6 | Temporary registers |

### Floating-Point Registers (F0-F31)

When the F or D extensions are enabled, 32 floating-point registers are available:

| Register Number | ABI Name | Description |
|-----------------|----------|-------------|
| f0-f7 | ft0-ft7 | FP temporaries |
| f8-f9 | fs0-fs1 | FP saved registers |
| f10-f17 | fa0-fa7 | FP arguments/return values |
| f18-f27 | fs2-fs11 | FP saved registers |
| f28-f31 | ft8-ft11 | FP temporaries |

```mermaid
graph TD
    subgraph "Register Files"
        GPR["Integer Registers (32- or 64-bit)"] --> X0["x0 (zero)"]
        GPR --> X1["x1 (ra)"]
        GPR --> X2["x2 (sp)"]
        GPR --> Xdots1["..."]
        GPR --> X31["x31 (t6)"]
        
        FPR["Floating-Point Registers (when F/D enabled)"] --> F0["f0 (ft0)"]
        FPR --> F1["f1 (ft1)"]
        FPR --> Fdots["..."]
        FPR --> F31["f31 (ft11)"]
    end
    
    CSR["Control & Status Registers"] --> CSR_FFLAGS["fflags (0x001)"]
    CSR --> CSR_FRM["frm (0x002)"]
    CSR --> CSR_FCSR["fcsr (0x003)"]
    CSR --> CSR_DOTS["..."]
    CSR --> CSR_MCAUSE["mcause (0x342)"]
```

Sources: [llvm/lib/Target/RISCV/RISCVGenRegisterInfo.inc:19-117](), [llvm/lib/Target/RISCV/RISCVGenRegisterInfo.inc:282-607]()

## Assembly Parsing and Encoding

### Assembly Parsing Process

The RISC-V assembly parsing in Keystone follows a systematic process to convert text into machine code:

```mermaid
sequenceDiagram
    participant User as "Keystone API"
    participant Parser as "RISCVAsmParser"
    participant Matcher as "RISCVGenAsmMatcher"
    participant Emitter as "RISCVMCCodeEmitter"
    participant Backend as "RISCVAsmBackend"
    
    User->>Parser: Parse assembly string
    activate Parser
    Parser->>Parser: Tokenize instruction
    Parser->>Parser: Parse operands
    Parser->>Matcher: Match instruction pattern
    activate Matcher
    Matcher-->>Parser: Return matched instruction
    deactivate Matcher
    
    Parser->>Emitter: Encode instruction
    activate Emitter
    Emitter->>Emitter: Apply encoding rules
    Emitter->>Emitter: Generate fixups
    Emitter-->>Backend: Pass fixups
    Emitter-->>Parser: Return encoded bytes
    deactivate Emitter
    
    activate Backend
    Backend->>Backend: Apply fixups
    Backend-->>Parser: Return final encoding
    deactivate Backend
    
    Parser-->>User: Return machine code
    deactivate Parser
```

The parsing process involves several key components:

1. **RISCVAsmParser**: Handles parsing of RISC-V assembly syntax, including operands like registers, immediates, and system registers.
2. **Instruction Matching**: Uses the auto-generated RISCVGenAsmMatcher to match text to internal instruction representations.
3. **Encoding**: Converts the matched instructions to binary format using RISCVMCCodeEmitter.
4. **Fixup Application**: Manages relocations and adjustments through RISCVAsmBackend.

Sources: [llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp:68-246](), [llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp:784-849]()

### Operand Handling

RISC-V operands are parsed and validated according to their types:

| Operand Type | Description | Example |
|--------------|-------------|---------|
| Register | General-purpose or floating-point register | `x1`, `ra`, `f3` |
| Immediate | Constant value | `42`, `0xff`, `-16` |
| System Register | Control and status register | `mstatus`, `fcsr` |
| Symbolic Reference | Label or symbol | `loop:`, `func` |
| Fence Arguments | Memory ordering specifiers | `iorw` |

The parser validates operand constraints, such as immediate value ranges, register class membership, and alignment requirements.

Sources: [llvm/lib/Target/RISCV/AsmParser/RISCVAsmParser.cpp:196-731]()

## Instruction Encoding

### Instruction Formats

RISC-V uses several standard instruction formats, which Keystone encodes according to the specification:

| Format | Description | Example |
|--------|-------------|---------|
| R-type | Register-register operations | `add x1, x2, x3` |
| I-type | Immediate and load operations | `addi x1, x2, 10` |
| S-type | Store operations | `sw x1, 8(x2)` |
| B-type | Branch operations | `beq x1, x2, label` |
| U-type | Upper immediate operations | `lui x1, 0x12345` |
| J-type | Jump operations | `jal x1, label` |

### Fixups and Relocations

The RISCVAsmBackend handles various types of fixups necessary for RISC-V code generation:

```mermaid
graph TD
    Fixup["RISCV Fixup Types"] --> Branch["Branch Fixups"]
    Fixup --> Jump["Jump Fixups"]
    Fixup --> HiLo["HI/LO Fixups"]
    Fixup --> PCRel["PC-Relative Fixups"]
    Fixup --> TLS["Thread-Local Storage Fixups"]
    
    Branch --> B["fixup_riscv_branch"]
    Branch --> RVC_B["fixup_riscv_rvc_branch"]
    
    Jump --> J["fixup_riscv_jal"]
    Jump --> RVC_J["fixup_riscv_rvc_jump"]
    
    HiLo --> Hi20["fixup_riscv_hi20"]
    HiLo --> Lo12["fixup_riscv_lo12_i/s"]
    
    PCRel --> PCR_Hi["fixup_riscv_pcrel_hi20"]
    PCRel --> PCR_Lo["fixup_riscv_pcrel_lo12_i/s"]
    
    TLS --> TLSGd["fixup_riscv_tls_gd_hi20"]
    TLS --> TLSIe["fixup_riscv_tls_got_hi20"]
```

The fixups handle tasks like:

1. Resolving branch and jump target addresses
2. Generating PC-relative addressing
3. Splitting 32-bit constants into high/low parts
4. Supporting thread-local storage models
5. Adjusting immediate fields to their correct positions in instructions

Sources: [llvm/lib/Target/RISCV/MCTargetDesc/RISCVAsmBackend.cpp:25-361](), [llvm/lib/Target/RISCV/MCTargetDesc/RISCVAsmBackend.h:97-146]()

## RISC-V Extensions and Features

Keystone supports several RISC-V standard extensions:

### Compressed Instructions (Extension C)

The C extension provides 16-bit compressed versions of common 32-bit instructions to improve code density. Keystone includes support for compressing and decompressing these instructions.

The compression mechanism automatically converts eligible 32-bit instructions to their 16-bit equivalents when the C extension is enabled:

```mermaid
graph LR
    subgraph "32-bit Instruction"
        ADD["add rd, rs1, rs2"]
        ADDI["addi rd, rs1, imm"]
        LW["lw rd, imm(rs1)"]
        SW["sw rs2, imm(rs1)"]
    end
    
    subgraph "16-bit Compressed"
        C_ADD["c.add rd, rs2"]
        C_ADDI["c.addi rd, imm"]
        C_LW["c.lw rd, imm(rs1)"]
        C_SW["c.sw rs2, imm(rs1)"]
    end
    
    ADD -->|"when possible"| C_ADD
    ADDI -->|"when possible"| C_ADDI
    LW -->|"when possible"| C_LW
    SW -->|"when possible"| C_SW
```

Compression is subject to constraints such as register numbers (typically limited to x8-x15) and immediate value ranges.

Sources: [llvm/lib/Target/RISCV/RISCVGenCompressInstEmitter.inc:122-304]()

### Atomic Operations (Extension A)

The A extension provides atomic memory operations used for synchronization between multiple processors or threads:

- Atomic Load-Reserved/Store-Conditional (LR/SC)
- Atomic fetch-and-op operations (AMOADD, AMOAND, AMOOR, etc.)
- Atomic swap operations (AMOSWAP)

### Floating-Point Extensions (F/D)

Extensions F and D provide single-precision and double-precision floating-point capabilities:

- F extension: 32-bit IEEE 754-2008 floating-point operations
- D extension: 64-bit IEEE 754-2008 floating-point operations
- Includes operations like FADD, FSUB, FMUL, FDIV, and conversions

## ABI and ELF Support

Keystone supports different RISC-V ABIs which affect register usage and calling conventions:

| ABI | Description |
|-----|-------------|
| ILP32/LP64 | Base integer ABI (32-bit/64-bit) |
| ILP32F/LP64F | With F extension (float ABI) |
| ILP32D/LP64D | With D extension (double ABI) |
| ILP32E | Embedded ABI with reduced register set |

The chosen ABI is reflected in the ELF flags set in the produced object files.

```mermaid
graph TD
    ABI["RISCV ABI"] --> ILP32["ILP32/LP64<br>Base Integer ABI"]
    ABI --> ILP32F["ILP32F/LP64F<br>Float ABI"]
    ABI --> ILP32D["ILP32D/LP64D<br>Double ABI"]
    ABI --> ILP32E["ILP32E<br>Embedded ABI"]
    
    ELF["ELF Flags"] --> EF_RISCV_RVC["EF_RISCV_RVC<br>Compressed Extension"]
    ELF --> EF_RISCV_FLOAT_ABI["EF_RISCV_FLOAT_ABI_*<br>Floating-point ABI"]
    ELF --> EF_RISCV_RVE["EF_RISCV_RVE<br>RV32E Base ISA"]
```

The ABI is determined based on the target triple and the enabled features.

Sources: [llvm/lib/Target/RISCV/MCTargetDesc/RISCVELFStreamer.cpp:38-55]()

## Supported Subtarget Features

Keystone's RISC-V implementation supports various subtarget features that can be enabled or disabled:

| Feature | Flag | Description |
|---------|------|-------------|
| 64-bit mode | `Feature64Bit` | Enables RV64 instruction set |
| RV32E | `FeatureRV32E` | Reduced register set (16 GPRs) |
| Extension A | `FeatureStdExtA` | Atomic memory operations |
| Extension C | `FeatureStdExtC` | Compressed instructions |
| Extension D | `FeatureStdExtD` | Double-precision floating-point |
| Extension F | `FeatureStdExtF` | Single-precision floating-point |
| Extension M | `FeatureStdExtM` | Integer multiplication and division |
| Relax | `FeatureRelax` | Enable linker relaxation hints |

These features can be selectively enabled when creating a Keystone engine instance.

Sources: [llvm/lib/Target/RISCV/RISCVGenSubtargetInfo.inc:35-46](), [llvm/lib/Target/RISCV/RISCVGenSubtargetInfo.inc:127-144]()

## System Registers

RISC-V defines various control and status registers (CSRs) that can be accessed using the `csrr`, `csrw`, and related instructions. Keystone supports these CSRs:

| CSR Name | Number | Description |
|----------|--------|-------------|
| `fflags` | 0x001 | Floating-point accrued exception flags |
| `frm` | 0x002 | Floating-point dynamic rounding mode |
| `fcsr` | 0x003 | Floating-point control and status register |
| `mstatus` | 0x300 | Machine status register |
| `mtvec` | 0x305 | Machine trap-handler base address |
| `mepc` | 0x341 | Machine exception program counter |
| `mcause` | 0x342 | Machine trap cause |
| ... | ... | ... |

These registers can be accessed in assembly code through CSR instructions like `csrr rd, csr` and `csrw csr, rs1`.

Sources: [llvm/lib/Target/RISCV/RISCVGenSystemOperands.inc:7-65]()

## Conclusion

The RISC-V architecture support in Keystone provides comprehensive capabilities for assembling RISC-V code for both 32-bit and 64-bit targets with support for standard extensions. The modular nature of RISC-V is reflected in the implementation, allowing users to select exactly the features and extensions they need for their specific use case.

---

# Page: Building Keystone

# Building Keystone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakeUninstall.in](CMakeUninstall.in)
- [docs/COMPILE-NIX.md](docs/COMPILE-NIX.md)
- [docs/COMPILE-WINDOWS.md](docs/COMPILE-WINDOWS.md)
- [llvm/keystone/CMakeLists.txt](llvm/keystone/CMakeLists.txt)
- [make-common.sh](make-common.sh)
- [make-lib.sh](make-lib.sh)
- [make-share.sh](make-share.sh)
- [nmake-dll.bat](nmake-dll.bat)
- [nmake-lib.bat](nmake-lib.bat)
- [pkg-config.pc.cmake](pkg-config.pc.cmake)

</details>



This document provides comprehensive instructions for building the Keystone assembler engine from source code across different platforms. It covers the build system architecture, dependencies, build options, and platform-specific instructions.

## Build System Overview

Keystone uses CMake as its build system infrastructure, with specialized scripts for different platforms and build configurations. These scripts provide convenient wrappers around the CMake commands with appropriate defaults.

```mermaid
graph TD
    SourceCode["Keystone Source Code"] --> BuildSystem["Build System"]
    BuildSystem --> CMake["CMake Configuration"]
    BuildSystem --> BuildScripts["Build Scripts"]
    
    BuildScripts --> UnixScripts["Unix Scripts"]
    BuildScripts --> WindowsScripts["Windows Scripts"]
    
    UnixScripts --> MakeShare["make-share.sh<br>Shared Library"]
    UnixScripts --> MakeLib["make-lib.sh<br>Static Library"]
    UnixScripts --> MakeCommon["make-common.sh<br>Common Build Logic"]
    
    WindowsScripts --> NMakeDLL["nmake-dll.bat<br>Windows DLL"]
    WindowsScripts --> NMakeLib["nmake-lib.bat<br>Windows LIB"]
    
    CMake --> MainCMake["Root CMakeLists.txt"]
    CMake --> LLVMCMake["llvm/keystone/CMakeLists.txt"]
    
    BuildSystem --> BuildOutput["Build Output"]
    BuildOutput --> Libraries["Libraries<br>keystone.dll/lib"]
    BuildOutput --> KSTool["kstool Utility"]
```

Sources: [make-share.sh](), [make-lib.sh](), [make-common.sh](), [nmake-dll.bat](), [nmake-lib.bat](), [CMakeLists.txt](), [llvm/keystone/CMakeLists.txt]()

## Build Dependencies

### Required Software

* **CMake** (version 2.8.7 or later) - Required for all platforms
* **C++ Compiler with C++11 support**:
  * GCC on Linux
  * Clang on macOS
  * Microsoft Visual Studio on Windows (2013 or newer)
* **Python** - Required for Windows builds

### Platform-Specific Dependencies

| Platform | Dependencies |
|----------|--------------|
| Linux    | GNU Make or equivalent |
| macOS    | Xcode Command Line Tools, optionally Homebrew for installing CMake |
| Windows  | Microsoft Visual Studio 2013 or newer |

Sources: [docs/COMPILE-NIX.md:6-16](), [docs/COMPILE-WINDOWS.md:5-14]()

## Build Options

The Keystone build system provides several configurable options:

```mermaid
graph TD
    BuildOptions["Build Options"] --> LibraryType["Library Type"]
    BuildOptions --> BuildType["Build Type"]
    BuildOptions --> TargetArch["Target Architectures"]
    BuildOptions --> PlatformSpecific["Platform-Specific Options"]
    
    LibraryType --> Shared["Shared Library<br>BUILD_SHARED_LIBS=ON"]
    LibraryType --> Static["Static Library<br>BUILD_SHARED_LIBS=OFF"]
    
    BuildType --> Release["Release Build<br>CMAKE_BUILD_TYPE=Release"]
    BuildType --> Debug["Debug Build<br>CMAKE_BUILD_TYPE=Debug"]
    
    TargetArch --> AllArch["All Architectures<br>LLVM_TARGETS_TO_BUILD=all"]
    TargetArch --> SelectedArch["Selected Architectures<br>e.g., AArch64;X86"]
    
    PlatformSpecific --> MacOSUniversal["macOS Universal<br>CMAKE_OSX_ARCHITECTURES"]
    PlatformSpecific --> Lib64["Linux lib64<br>(lib64 option)"]
```

Sources: [make-common.sh](), [CMakeLists.txt:10-15](), [docs/COMPILE-NIX.md:36-43](), [docs/COMPILE-WINDOWS.md:27-34]()

### Library Types

* **Shared Library** (`BUILD_SHARED_LIBS=ON`):
  * DLL on Windows, `.so` on Linux, `.dylib` on macOS
  * More efficient when multiple programs use the library
  * Can be updated without recompiling applications

* **Static Library** (`BUILD_SHARED_LIBS=OFF`):
  * `.lib` on Windows, `.a` on Unix systems
  * No runtime dependencies on the Keystone library
  * Can be linked directly into applications

### Build Types

* **Release Build** (`CMAKE_BUILD_TYPE=Release`): Optimized for performance
* **Debug Build** (`CMAKE_BUILD_TYPE=Debug`): Includes debug symbols and assertions

### Target Architectures

By default, Keystone builds support for all architectures:

```
AArch64, ARM, Hexagon, Mips, PowerPC, Sparc, SystemZ, X86, RISCV
```

You can specify a subset of architectures to reduce build time and binary size.

Sources: [llvm/keystone/CMakeLists.txt:13-21](), [docs/COMPILE-NIX.md:36-43]()

## Build Workflow

The typical build workflow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant BuildScripts
    participant CMake
    participant Compiler
    participant LinkStep
    
    User->>BuildScripts: Execute build script
    Note right of User: make-share.sh, make-lib.sh,<br>nmake-dll.bat, or nmake-lib.bat
    BuildScripts->>CMake: Configure with options
    Note right of BuildScripts: Sets BUILD_SHARED_LIBS,<br>CMAKE_BUILD_TYPE, etc.
    CMake->>Compiler: Generate build files
    Compiler->>Compiler: Compile source files
    Note right of Compiler: LLVM modules,<br>keystone components
    Compiler->>LinkStep: Link object files
    LinkStep->>User: Return built libraries
    Note right of LinkStep: keystone.dll/.so/.lib/.a
```

Sources: [make-share.sh](), [make-lib.sh](), [nmake-dll.bat](), [nmake-lib.bat]()

## Building on Unix-like Systems (Linux and macOS)

### Basic Build Process

1. Install dependencies:

   On Ubuntu:
   ```
   sudo apt-get install cmake
   ```

   On macOS with Homebrew:
   ```
   brew install cmake
   ```

2. Clone the Keystone repository and navigate to its directory.

3. Create a build directory and enter it:
   ```
   mkdir build
   cd build
   ```

4. Build a shared library:
   ```
   ../make-share.sh
   ```

   Or build a static library:
   ```
   ../make-lib.sh
   ```

5. Install Keystone:
   ```
   sudo make install
   ```

Sources: [docs/COMPILE-NIX.md:18-29](), [docs/COMPILE-NIX.md:44-53]()

### Unix Build Options

The `make-share.sh` and `make-lib.sh` scripts accept several options:

| Option | Description |
|--------|-------------|
| `debug` | Build with debug information |
| `lib32` | Build 32-bit libraries on a 64-bit system |
| `lib64` | Install libraries in the lib64 directory (for some Linux distributions) |
| `macos-universal` | Build universal binaries on macOS (for both i386 and x86_64) |
| `lib_only` | Build only the libraries, skip kstool utility |

Example:
```
../make-share.sh debug lib64
```

Sources: [make-share.sh:4-16](), [make-lib.sh:4-16](), [make-common.sh:1-37]()

### Custom Architecture Selection

To build only specific architectures, use the CMake command directly:

```
cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DLLVM_TARGETS_TO_BUILD="AArch64;X86" -G "Unix Makefiles" ..
make -j8
```

Sources: [docs/COMPILE-NIX.md:36-43](), [docs/COMPILE-NIX.md:62-73]()

## Building on Windows

### Using Visual Studio Command Prompt

1. Install dependencies:
   - CMake
   - Microsoft Visual Studio 2013 or newer
   - Python

2. Open the Visual Studio Command Prompt.

3. Clone the Keystone repository and navigate to its directory.

4. Create a build directory:
   ```
   mkdir build
   cd build
   ```

5. Build a DLL file:
   ```
   ..\nmake-dll.bat
   ```

   Or build a LIB file:
   ```
   ..\nmake-lib.bat
   ```

Sources: [docs/COMPILE-WINDOWS.md:17-34]()

### Windows Build Options

The `nmake-dll.bat` and `nmake-lib.bat` scripts accept parameters to specify which architectures to build:

```
..\nmake-dll.bat X86 ARM
```

If no architectures are specified, all architectures are built by default.

Sources: [nmake-dll.bat:6](), [nmake-lib.bat:6](), [docs/COMPILE-WINDOWS.md:30-33]()

### Build Outputs on Windows

* DLL file: `build\llvm\bin\keystone.dll`
* LIB file: `build\llvm\lib\keystone.lib`
* kstool utility (built with static library): `build\kstool\kstool.exe`

Sources: [docs/COMPILE-WINDOWS.md:46-50]()

## Installation

### Unix-like Systems

After building, install Keystone with:

```
sudo make install
```

This installs:
- Libraries to `/usr/local/lib` or `/usr/local/lib64`
- Header files to `/usr/local/include/keystone`
- kstool utility to `/usr/local/bin`
- pkg-config file to `/usr/local/lib/pkgconfig` or `/usr/local/lib64/pkgconfig`

On some Linux distributions, you may need to update the dynamic linker:

```
sudo ldconfig
```

Sources: [docs/COMPILE-NIX.md:76-85](), [CMakeLists.txt:86-108]()

### Windows

On Windows, there's no automated installation. You need to manually:
1. Copy the DLL/LIB files to your application's directory or a system directory
2. Copy the header files to your development environment

## Build Configuration Relationship

The following diagram shows how build script files relate to each other:

```mermaid
graph TD
    MakeCommon["make-common.sh"] --> MakeShare["make-share.sh"]
    MakeCommon --> MakeLib["make-lib.sh"]
    
    MakeShare --> CMake["cmake (shared)"]
    MakeLib --> CMake["cmake (static)"]
    
    NMakeDLL["nmake-dll.bat"] --> WinCMake["cmake (Windows DLL)"]
    NMakeLib["nmake-lib.bat"] --> WinCMake["cmake (Windows LIB)"]
    
    CMake --> RootCMake["CMakeLists.txt (root)"]
    WinCMake --> RootCMake
    
    RootCMake --> LLVMDir["llvm/ directory"]
    LLVMDir --> KeystoneCMake["llvm/keystone/CMakeLists.txt"]
    
    RootCMake --> PkgConfig["pkg-config.pc.cmake"]
    RootCMake --> Uninstall["CMakeUninstall.in"]
```

Sources: [make-common.sh](), [make-share.sh](), [make-lib.sh](), [nmake-dll.bat](), [nmake-lib.bat](), [CMakeLists.txt](), [llvm/keystone/CMakeLists.txt](), [pkg-config.pc.cmake](), [CMakeUninstall.in]()

## Verifying Your Build

Test your Keystone build with the kstool utility:

On Unix-like systems:
```
kstool x32 "add eax, ebx"
```

On Windows:
```
kstool.exe x32 "add eax, ebx"
```

If kstool returns the correct assembled bytes, your build is working correctly.

Sources: [docs/COMPILE-NIX.md:91-95](), [docs/COMPILE-WINDOWS.md:53-57]()

## Advanced Configuration

### Custom Installation Directories

Use the `CMAKE_INSTALL_PREFIX` variable to specify a custom installation directory:

```
cmake -DCMAKE_INSTALL_PREFIX=/custom/path -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON ..
```

Sources: [docs/COMPILE-NIX.md:68-73]()

### Additional CMake Variables

Other useful CMake variables include:

| Variable | Description | Default |
|----------|-------------|---------|
| `CMAKE_BUILD_TYPE` | Set to Release or Debug | Release |
| `LLVM_TARGETS_TO_BUILD` | Semicolon-separated list of target architectures | "all" |
| `BUILD_SHARED_LIBS` | ON for shared libraries, OFF for static libraries | Depends on script |
| `KEYSTONE_BUILD_STATIC_RUNTIME` | Embed static runtime | ON |
| `BUILD_LIBS_ONLY` | Build only libraries, skip kstool | 0 |

Sources: [CMakeLists.txt:10-15](), [make-common.sh:9-11]()

## Continuous Integration

Keystone uses Travis CI for automated building and testing across multiple platforms, ensuring build compatibility on Linux, macOS, and Windows. The CI configuration builds both static and shared libraries with different compilers.

Sources: [.travis.yml]()

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakeUninstall.in](CMakeUninstall.in)
- [docs/COMPILE-NIX.md](docs/COMPILE-NIX.md)
- [docs/COMPILE-WINDOWS.md](docs/COMPILE-WINDOWS.md)
- [llvm/keystone/CMakeLists.txt](llvm/keystone/CMakeLists.txt)
- [make-common.sh](make-common.sh)
- [make-lib.sh](make-lib.sh)
- [make-share.sh](make-share.sh)
- [nmake-dll.bat](nmake-dll.bat)
- [nmake-lib.bat](nmake-lib.bat)
- [pkg-config.pc.cmake](pkg-config.pc.cmake)

</details>



This document details the architecture of the Keystone Assembler Engine's build system. It explains how the build system is structured, how it works across different platforms, and how it supports various CPU architectures. For specific platform build instructions, see [Platform-Specific Building](#5.2).

## Overview of Build System

Keystone uses CMake as its primary build system, allowing for cross-platform compatibility. The build system supports compiling Keystone as either static or shared libraries on Windows, Linux, macOS, and other Unix-like systems.

```mermaid
flowchart TD
    UserInput["User Input"] --> |"Unix/macOS"| ShellScripts["Shell Scripts
    make-lib.sh / make-share.sh"]
    UserInput --> |"Windows"| BatchFiles["Batch Files
    nmake-lib.bat / nmake-dll.bat"]
    
    ShellScripts --> |"configures"| CMake["CMake System"]
    BatchFiles --> |"configures"| CMake
    
    CMake --> |"generates"| BuildFiles["Build Files"]
    
    BuildFiles --> |"Unix/macOS"| UnixMake["Unix Make"]
    BuildFiles --> |"Windows"| NMake["NMake"]
    
    UnixMake --> |"produces"| UnixLibs["libkeystone.a / libkeystone.so / libkeystone.dylib"]
    NMake --> |"produces"| WinLibs["keystone.lib / keystone.dll"]
    
    UnixLibs --> |"optional"| Install["Installation"]
    WinLibs --> |"optional"| Install
    
    Install --> |"installs"| LibraryFiles["Library Files"]
    Install --> |"installs"| HeaderFiles["Header Files"]
    Install --> |"installs"| KSTool["kstool (if enabled)"]
    Install --> |"installs"| PkgConfig["pkg-config File"]
```

Sources: [make-lib.sh](file:///make-lib.sh), [make-share.sh](file:///make-share.sh), [nmake-lib.bat](file:///nmake-lib.bat), [nmake-dll.bat](file:///nmake-dll.bat), [CMakeLists.txt](file:///CMakeLists.txt)

## Build System Components

The build system consists of several key components:

| Component | File(s) | Purpose |
|-----------|---------|---------|
| Main CMake Configuration | CMakeLists.txt | Primary configuration for the project |
| LLVM CMake Configuration | llvm/keystone/CMakeLists.txt | Configures linking with LLVM components |
| Unix/macOS Build Scripts | make-lib.sh, make-share.sh | Scripts to build static/shared libraries on Unix-like systems |
| Common Script Functions | make-common.sh | Common functions used by Unix/macOS build scripts |
| Windows Build Scripts | nmake-lib.bat, nmake-dll.bat | Scripts to build static/shared libraries on Windows |
| Package Config Template | pkg-config.pc.cmake | Template for generating pkg-config file |
| Uninstall Script | CMakeUninstall.in | Template for generating uninstall target |

Sources: [CMakeLists.txt](file:///CMakeLists.txt), [llvm/keystone/CMakeLists.txt](file:///llvm/keystone/CMakeLists.txt), [make-common.sh](file:///make-common.sh), [pkg-config.pc.cmake](file:///pkg-config.pc.cmake), [CMakeUninstall.in](file:///CMakeUninstall.in)

## Build Process Flow

The build process follows a consistent flow regardless of platform:

```mermaid
sequenceDiagram
    participant User
    participant Scripts as Build Scripts
    participant CMake
    participant Make as Make/NMake
    participant System as System Installation
    
    User->>Scripts: Run build script
    Note right of Scripts: make-lib.sh/make-share.sh (Unix)<br>nmake-lib.bat/nmake-dll.bat (Windows)
    
    Scripts->>CMake: Configure with options
    Note right of CMake: Sets BUILD_SHARED_LIBS<br>Sets LLVM_TARGETS_TO_BUILD<br>Sets CMAKE_BUILD_TYPE
    
    CMake->>Make: Generate build files
    Make->>Make: Compile source files
    Make->>Make: Link library
    
    opt User runs installation
        Make->>System: Install library
        Make->>System: Install headers
        Make->>System: Install kstool (if enabled)
        Make->>System: Install pkg-config
    end
```

Sources: [make-lib.sh](file:///make-lib.sh), [make-share.sh](file:///make-share.sh), [nmake-lib.bat](file:///nmake-lib.bat), [nmake-dll.bat](file:///nmake-dll.bat), [CMakeLists.txt:77-118](file:///CMakeLists.txt:77-118)

## Configuration and Build Options

Keystone's build system provides several configuration options:

### Common Build Options

| Option | Purpose | Used In |
|--------|---------|---------|
| BUILD_SHARED_LIBS | Controls whether to build static or shared libraries | All build scripts |
| LLVM_TARGETS_TO_BUILD | Specifies which architectures to build support for | All build scripts |
| CMAKE_BUILD_TYPE | Sets build type (Release/Debug) | All build scripts |
| BUILD_LIBS_ONLY | If enabled, skips building kstool | Unix/macOS scripts |
| LLVM_BUILD_32_BITS | If enabled, builds 32-bit libraries on 64-bit systems | Unix/macOS scripts |
| CMAKE_OSX_ARCHITECTURES | For MacOS universal binaries | Unix/macOS scripts |

Sources: [make-common.sh](file:///make-common.sh), [CMakeLists.txt:10-11](file:///CMakeLists.txt:10-11), [make-lib.sh:4-16](file:///make-lib.sh:4-16), [make-share.sh:4-16](file:///make-share.sh:4-16)

### Platform-Specific Settings

```mermaid
flowchart LR
    Config["CMake Configuration"] --> UnixConfig["Unix/macOS Config"]
    Config --> WindowsConfig["Windows Config"]
    
    UnixConfig --> UnixCompiler["GCC/Clang Settings
    - Hidden visibility
    - GNU Installation dirs"]
    
    WindowsConfig --> MSVCCompiler["MSVC Settings
    - /EHsc exception handling
    - Static/Dynamic runtime"]
    
    UnixConfig --> KSTool["kstool (Always built if not BUILD_LIBS_ONLY)"]
    WindowsConfig --> KSTool["kstool (Only built for static libs)"]
```

Sources: [CMakeLists.txt:41-70](file:///CMakeLists.txt:41-70), [CMakeLists.txt:76-84](file:///CMakeLists.txt:76-84)

## Source File Organization

The build system organizes source files by component and architecture:

```mermaid
flowchart TD
    SourceFiles["Source Files"] --> CoreSources["Core Sources"]
    SourceFiles --> ArchSources["Architecture-Specific Sources"]
    
    CoreSources --> MC["MC Layer
    lib/MC/*.cpp"]
    CoreSources --> Support["Support Layer
    lib/Support/*.c*"]
    CoreSources --> Target["Target Base
    lib/Target/*.cpp"]
    
    ArchSources --> X86["X86
    lib/Target/X86/*.cpp"]
    ArchSources --> ARM["ARM
    lib/Target/ARM/*.cpp"]
    ArchSources --> AArch64["AArch64
    lib/Target/AArch64/*.cpp"]
    ArchSources --> MIPS["MIPS
    lib/Target/Mips/*.cpp"]
    ArchSources --> PowerPC["PowerPC
    lib/Target/PowerPC/*.cpp"]
    ArchSources --> Sparc["Sparc
    lib/Target/Sparc/*.cpp"]
    ArchSources --> SystemZ["SystemZ
    lib/Target/SystemZ/*.cpp"]
    ArchSources --> RISCV["RISCV
    lib/Target/RISCV/*.cpp"]
    ArchSources --> Hexagon["Hexagon
    lib/Target/Hexagon/*.cpp"]
    
    MC --> KeystoneLib["keystone Library"]
    Support --> KeystoneLib
    Target --> KeystoneLib
    X86 --> KeystoneLib
    ARM --> KeystoneLib
    AArch64 --> KeystoneLib
    MIPS --> KeystoneLib
    PowerPC --> KeystoneLib
    Sparc --> KeystoneLib
    SystemZ --> KeystoneLib
    RISCV --> KeystoneLib
    Hexagon --> KeystoneLib
```

Sources: [llvm/keystone/CMakeLists.txt:3-27](file:///llvm/keystone/CMakeLists.txt:3-27)

## Architecture Selection Mechanism

Keystone's build system allows selective compilation of architecture support:

```mermaid
flowchart TD
    LLVMTargets["LLVM_TARGETS_TO_BUILD"] --> |"Default: all"| AllTargets["All Architectures"]
    LLVMTargets --> |"Example: AArch64;X86"| SelectedTargets["Selected Architectures"]
    
    AllTargets --> CompileAll["Compile All Architecture Sources"]
    SelectedTargets --> CompileSelected["Compile Only Selected Sources"]
    
    CompileAll --> LargerLibrary["Larger Library Size
    More Architecture Support"]
    CompileSelected --> SmallerLibrary["Smaller Library Size
    Limited Architecture Support"]
```

Sources: [make-lib.sh:21](file:///make-lib.sh:21), [make-share.sh:21](file:///make-share.sh:21), [nmake-lib.bat:37-40](file:///nmake-lib.bat:37-40), [nmake-dll.bat:37-40](file:///nmake-dll.bat:37-40), [llvm/keystone/CMakeLists.txt:25-27](file:///llvm/keystone/CMakeLists.txt:25-27)

## Integration with Package Managers

The build system generates a pkg-config file for easier integration with other build systems:

```mermaid
flowchart TD
    CMake["CMake Build"] --> |"generates"| PkgConfig["keystone.pc"]
    
    PkgConfig --> |"installed to"| PkgConfigDir["${CMAKE_INSTALL_PREFIX}/lib${LLVM_LIBDIR_SUFFIX}/pkgconfig"]
    
    PkgConfig --> PkgName["Name: keystone"]
    PkgConfig --> PkgDesc["Description: Keystone assembler engine"]
    PkgConfig --> PkgVersion["Version: ${KEYSTONE_VERSION_MAJOR}.${KEYSTONE_VERSION_MINOR}"]
    PkgConfig --> PkgLibdir["libdir=${PKG_CONFIG_LIBDIR}"]
    PkgConfig --> PkgIncludedir["includedir=${PKG_CONFIG_INCLUDEDIR}"]
    PkgConfig --> PkgLibs["Libs: -L\${libdir} -lkeystone"]
    PkgConfig --> PkgCflags["Cflags: -I\${includedir}"]
```

Sources: [CMakeLists.txt:86-108](file:///CMakeLists.txt:86-108), [pkg-config.pc.cmake](file:///pkg-config.pc.cmake)

## Travis CI Integration

The build system is integrated with Travis CI for continuous integration testing:

| Build Configuration | Description |
|---------------------|-------------|
| Linux GCC/Clang | Builds static library with all architectures |
| macOS GCC/Clang | Builds static library with all architectures |
| Windows nmake 32-bit | Builds both DLL and static library for x86 |
| Windows nmake 64-bit | Builds both DLL and static library for all architectures |
| macOS Homebrew | Tests Homebrew formula installation |

Sources: [.travis.yml](file:///.travis.yml)

## Uninstallation Support

The build system provides an uninstall target to remove installed files:

```mermaid
flowchart LR
    CMake["CMake Build"] --> |"generates"| Uninstall["uninstall target"]
    
    Uninstall --> |"reads"| Manifest["install_manifest.txt"]
    Manifest --> |"contains"| FilesList["List of installed files"]
    
    Uninstall --> |"removes"| InstalledFiles["Installed Files"]
```

Sources: [CMakeLists.txt:110-119](file:///CMakeLists.txt:110-119), [CMakeUninstall.in](file:///CMakeUninstall.in)

## Build Outputs

The build system produces different outputs depending on the configuration:

| Configuration | Primary Output | Location | Additional Outputs |
|---------------|---------------|----------|-------------------|
| Unix/macOS Static | libkeystone.a | build/llvm/lib/ | kstool (if enabled) |
| Unix/macOS Shared | libkeystone.so (Linux)<br>libkeystone.dylib (macOS) | build/llvm/lib/ | kstool (if enabled) |
| Windows Static | keystone.lib | build\llvm\lib\ | kstool.exe (if enabled) |
| Windows Shared | keystone.dll, keystone.lib | build\llvm\bin\ | - |

Sources: [docs/COMPILE-NIX.md:18-67](file:///docs/COMPILE-NIX.md:18-67), [docs/COMPILE-WINDOWS.md:20-49](file:///docs/COMPILE-WINDOWS.md:20-49)

---

# Page: Platform-Specific Building

# Platform-Specific Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakeUninstall.in](CMakeUninstall.in)
- [docs/COMPILE-NIX.md](docs/COMPILE-NIX.md)
- [docs/COMPILE-WINDOWS.md](docs/COMPILE-WINDOWS.md)
- [llvm/keystone/CMakeLists.txt](llvm/keystone/CMakeLists.txt)
- [make-common.sh](make-common.sh)
- [make-lib.sh](make-lib.sh)
- [make-share.sh](make-share.sh)
- [nmake-dll.bat](nmake-dll.bat)
- [nmake-lib.bat](nmake-lib.bat)
- [pkg-config.pc.cmake](pkg-config.pc.cmake)

</details>



This page provides detailed instructions for building the Keystone assembler engine on different operating systems. It covers the build processes for Unix-like systems (Linux, macOS) and Windows, including platform-specific options and customizations. For information about the overall build system architecture and design, see [Build System Architecture](#5.1).

## Build System Overview

The Keystone build system is primarily CMake-based but provides platform-specific convenience scripts to simplify the build process. These scripts configure CMake appropriately for each platform and handle common build scenarios.

```mermaid
flowchart TD
    subgraph "Unix-like Systems"
        MakeShare["make-share.sh"]
        MakeLib["make-lib.sh"]
        MakeCommon["make-common.sh"]
        
        MakeShare -->|"includes"| MakeCommon
        MakeLib -->|"includes"| MakeCommon
    end
    
    subgraph "Windows"
        NMakeDLL["nmake-dll.bat"]
        NMakeLib["nmake-lib.bat"]
    end
    
    MakeShare -->|"configures"| CMake["CMake Configuration"]
    MakeLib -->|"configures"| CMake
    NMakeDLL -->|"configures"| CMake
    NMakeLib -->|"configures"| CMake
    
    CMake -->|"generates"| Makefile["Makefile/NMake"]
    
    Makefile -->|"builds"| SharedLib["Shared Library\n(keystone.dll/.so/.dylib)"]
    Makefile -->|"builds"| StaticLib["Static Library\n(keystone.lib/.a)"]
    Makefile -->|"builds"| KsTool["kstool\n(Command Line Tool)"]
```

**Build Types and Outputs**

```mermaid
flowchart LR
    subgraph "Build Types"
        Static["Static Library Build"]
        Shared["Shared Library Build"]
        Debug["Debug Build"]
        Release["Release Build\n(Default)"]
    end
    
    subgraph "Output Files"
        StaticFile["keystone.lib/.a"]
        SharedFile["keystone.dll/.so/.dylib"]
        KsToolFile["kstool/kstool.exe"]
    end
    
    Static --> StaticFile
    Static -->|"includes when\nnot lib_only"| KsToolFile
    Shared --> SharedFile
    
    Debug -->|"includes debug\nsymbols"| StaticFile
    Debug -->|"includes debug\nsymbols"| SharedFile
    Release --> StaticFile
    Release --> SharedFile
```

Sources: [make-share.sh](), [make-lib.sh](), [make-common.sh](), [nmake-dll.bat](), [nmake-lib.bat](), [CMakeLists.txt]()

## Building on Unix-like Systems (Linux, macOS)

### Dependencies

Before building Keystone on Unix-like systems, you need to install CMake:

- On macOS: `brew install cmake`
- On Ubuntu: `sudo apt-get install cmake`

### Build Process

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. To build a shared library (recommended):
   ```bash
   ../make-share.sh
   ```

3. To build a static library instead:
   ```bash
   ../make-lib.sh
   ```

4. Install Keystone:
   ```bash
   sudo make install
   ```
   
   On some Linux distributions, you might need to update the dynamic linker:
   ```bash
   sudo ldconfig
   ```

### Build Options

The build scripts accept several options that can be combined:

| Option | Description |
|--------|-------------|
| `debug` | Build with debug information |
| `lib_only` | Skip building kstool and only build libraries |
| `lib32` | Build 32-bit libraries on 64-bit systems |
| `macos-universal` | Build universal binaries on macOS (i386 and x86_64) |
| `macos-no-universal` | Do not build universal binaries on macOS (default) |
| `lib64` | For Linux distributions that use $PREFIX/lib64 for x64 libraries |

Examples:
```bash
# Build debug shared library
../make-share.sh debug

# Build static library with 32-bit support
../make-lib.sh lib32

# Build shared library for Fedora/RHEL/SUSE (lib64)
../make-share.sh lib64
```

Sources: [docs/COMPILE-NIX.md:1-102](), [make-share.sh:1-24](), [make-lib.sh:1-24](), [make-common.sh:1-38]()

## Building on Windows

### Dependencies

For Windows builds, you need:
- CMake (download from http://www.cmake.org)
- Microsoft Visual Studio 2013 or newer
- Python (download from https://www.python.org)

### Build Process

1. Open the Visual Studio Command Prompt
2. Create a build directory:
   ```cmd
   mkdir build
   cd build
   ```

3. To build a DLL file (dynamic library):
   ```cmd
   ..\nmake-dll.bat
   ```
   The DLL will be generated at `build\llvm\bin\keystone.dll`

4. To build a static library:
   ```cmd
   ..\nmake-lib.bat
   ```
   The LIB will be generated at `build\llvm\lib\keystone.lib`

   When building the static library, a tool named `kstool.exe` is also compiled and available under `build\kstool`.

### Target Architecture Options

Both Windows build scripts accept optional architecture parameters:

```cmd
..\nmake-dll.bat x86 arm
```

This would build a DLL with support for only x86 and ARM architectures.

Sources: [docs/COMPILE-WINDOWS.md:1-65](), [nmake-dll.bat:1-44](), [nmake-lib.bat:1-44]()

## Common Build Options

Both Unix and Windows builds share several CMake options that can be directly specified when advanced customization is needed.

### Specifying Target Architectures

By default, Keystone builds with support for all architectures: AArch64, ARM, Hexagon, Mips, PowerPC, Sparc, SystemZ, X86, and RISCV. To build with support for only specific architectures, you can use the `LLVM_TARGETS_TO_BUILD` CMake variable:

```bash
# Unix-like systems
cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DLLVM_TARGETS_TO_BUILD="AArch64;X86" -G "Unix Makefiles" ..
make -j8

# Windows
cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON -DLLVM_TARGETS_TO_BUILD="AArch64;X86" -G "NMake Makefiles" ..
nmake
```

### Installation Directories

You can customize installation directories using CMake's GNUInstallDirs variables:

```bash
cmake -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -G "Unix Makefiles" ..
```

This will install libraries to `/usr/lib` (or `/usr/lib64` on some systems) and headers to `/usr/include`.

Sources: [docs/COMPILE-NIX.md:37-74](), [docs/COMPILE-WINDOWS.md:27-44](), [CMakeLists.txt:1-124]()

## Build Process Internals

The build process follows this sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "Build Script"
    participant CMake as "CMake"
    participant Make as "Make/NMake"
    participant KS as "Keystone Files"
    
    User->>Script: Run platform script (make-share.sh, nmake-dll.bat, etc.)
    Script->>CMake: Configure build with options
    CMake->>Make: Generate Makefile
    Make->>KS: Compile source files
    Make->>KS: Link libraries
    Make->>User: Build products (libraries/tools)
    User->>Make: "make install" (Unix-like only)
    Make->>User: Install libraries and headers
```

### Key Build Components

| Component | Description | File Path |
|-----------|-------------|-----------|
| Core Build Configuration | Main CMake configuration | [CMakeLists.txt]() |
| Unix Shared Library Build | Script to build shared library | [make-share.sh]() |
| Unix Static Library Build | Script to build static library | [make-lib.sh]() |
| Unix Common Build Logic | Common build options for Unix | [make-common.sh]() |
| Windows DLL Build | Script to build DLL on Windows | [nmake-dll.bat]() |
| Windows LIB Build | Script to build static library on Windows | [nmake-lib.bat]() |
| LLVM-specific Configuration | CMake configuration for LLVM parts | [llvm/keystone/CMakeLists.txt]() |

Sources: [CMakeLists.txt:1-124](), [make-share.sh:1-24](), [make-lib.sh:1-24](), [make-common.sh:1-38](), [nmake-dll.bat:1-44](), [nmake-lib.bat:1-44](), [llvm/keystone/CMakeLists.txt:1-72]()

## Testing the Build

After building Keystone, you can test it using the included command-line tool `kstool`:

```bash
# Unix-like systems
kstool x32 "add eax, ebx"

# Windows
kstool.exe x32 "add eax, ebx"
```

The tool will show the machine code generated for the given assembly instruction.

For more advanced usage examples, see the sample code in the repository:
- C samples: `samples/` directory
- Python samples: `bindings/python/` directory

Sources: [docs/COMPILE-NIX.md:91-102](), [docs/COMPILE-WINDOWS.md:53-64]()

## Cross-Platform Build Options and Requirements

```mermaid
flowchart TD
    subgraph "Build Requirements"
        cmake["CMake (All Platforms)"]
        make["Make (Unix)"]
        nmake["NMake (Windows)"]
        vs["Visual Studio (Windows)"]
        python["Python (For Bindings)"]
    end
    
    subgraph "Build Options"
        shared["BUILD_SHARED_LIBS"]
        buildtype["CMAKE_BUILD_TYPE"]
        targets["LLVM_TARGETS_TO_BUILD"]
        prefix["CMAKE_INSTALL_PREFIX"]
        lib64["lib64 (Linux distros)"]
        universal["macos-universal (macOS)"]
        bits32["lib32 (32-bit build)"]
        libs_only["BUILD_LIBS_ONLY"]
    end
    
    shared -->|"ON"| DLL["keystone.dll/.so/.dylib"]
    shared -->|"OFF"| Static["keystone.lib/.a"]
    
    buildtype -->|"Release"| Release["Optimized Build"]
    buildtype -->|"Debug"| Debug["Debug Symbols"]
    
    targets -->|"all"| AllArch["All Architectures"]
    targets -->|"AArch64;X86"| SelectedArch["Selected Architectures"]
    
    cmake --- AllPlatforms["Required for all platforms"]
    make --- UnixOnly["Required for Unix builds"]
    nmake --- WinOnly["Required for Windows builds"]
    vs --- WinOnly
    
    lib64 --- LinuxOnly["Linux-specific option"]
    universal --- MacOnly["macOS-specific option"]
```

Sources: [docs/COMPILE-NIX.md:1-102](), [docs/COMPILE-WINDOWS.md:1-65](), [CMakeLists.txt:1-124](), [.travis.yml:1-68]()

## Build System Integration

The Keystone build system also generates a pkg-config file (`keystone.pc`) during installation, which helps integrate Keystone into other build systems:

```bash
# Using pkg-config with Keystone
gcc -o myapp myapp.c $(pkg-config --cflags --libs keystone)
```

Additionally, an uninstall target is provided to remove installed files:

```bash
# From the build directory
sudo make uninstall
```

Sources: [CMakeLists.txt:86-119](), [pkg-config.pc.cmake:1-8](), [CMakeUninstall.in:1-22]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/Makefile](bindings/Makefile)
- [bindings/python/keystone/keystone.py](bindings/python/keystone/keystone.py)
- [bindings/python/sample.py](bindings/python/sample.py)
- [bindings/ruby/sample.rb](bindings/ruby/sample.rb)
- [include/keystone/riscv.h](include/keystone/riscv.h)
- [llvm/CMakeLists.txt](llvm/CMakeLists.txt)
- [llvm/include/llvm/MC/MCInstrDesc.h](llvm/include/llvm/MC/MCInstrDesc.h)
- [llvm/include/llvm/Object/ELFObjectFile.h](llvm/include/llvm/Object/ELFObjectFile.h)
- [llvm/include/llvm/Support/ELFRelocs/RISCV.def](llvm/include/llvm/Support/ELFRelocs/RISCV.def)

</details>



## Overview

Keystone Assembler Engine provides language bindings for multiple programming languages, allowing developers to use its powerful assembly capabilities from their preferred environments. This page documents the available language bindings, their architecture, and how to use them effectively.

For information about the core API that these bindings interface with, see [Core API](#2).

Sources: [bindings/Makefile:15-16]()

## Architecture of Language Bindings

The Keystone language bindings follow a consistent architectural pattern, providing idiomatic interfaces to the native C API while maintaining uniform functionality across languages.

### Language Binding Architecture

```mermaid
graph LR
    API["Keystone C API"] --> Python["Python Binding"]
    API --> Ruby["Ruby Binding"]
    API --> Rust["Rust Binding"]
    API --> NodeJS["Node.js Binding"]
    API --> CSharp["C# Binding"]
    API --> Go["Go Binding"]
    API --> Other["Other Bindings"]
    
    subgraph "Common Binding Layer Pattern"
        HighLevel["High-level Idiomatic API"]
        LowLevel["Low-level FFI"]
        ConstGen["Generated Constants"]
    end
    
    Python --> HighLevel
    Ruby --> HighLevel
    Rust --> HighLevel
    Rust --> LowLevel
    Python --> ConstGen
    Ruby --> ConstGen
```

Sources: [bindings/Makefile:15-16](), [bindings/python/keystone/keystone.py:136-199]()

### Binding Implementation Pattern

Most Keystone language bindings implement a similar pattern:

1. **Low-level FFI**: Direct interface to the Keystone C API using Foreign Function Interface
2. **Generated Constants**: Architecture-specific constants that are auto-generated from the C headers
3. **High-level API**: Idiomatic interface that follows language-specific conventions

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Binding as Language Binding
    participant API as Keystone C API
    participant Engine as Keystone Engine Core
    
    App->>Binding: Create assembler instance
    Binding->>API: ks_open()
    API->>Engine: Initialize engine
    API-->>Binding: Return handle
    
    App->>Binding: Set options (e.g., syntax)
    Binding->>API: ks_option()
    API-->>Binding: Return status
    
    App->>Binding: Assemble code
    Binding->>API: ks_asm()
    API->>Engine: Process assembly
    Engine-->>API: Return encoded bytes
    API-->>Binding: Return bytes and count
    Binding-->>App: Return bytes in language-native format
    
    App->>Binding: Clean up
    Binding->>API: ks_close()
    API->>Engine: Free resources
```

Sources: [bindings/python/keystone/keystone.py:87-95](), [bindings/python/keystone/keystone.py:136-168]()

## Available Language Bindings

Keystone officially supports the following language bindings:

| Language | Status | Implementation Details |
|----------|--------|------------------------|
| Python   | Stable | Full support via ctypes FFI |
| Ruby     | Stable | Ruby native extension |
| Rust     | Stable | Uses Rust FFI and idiomatic Rust patterns |
| Go       | Stable | Uses cgo to interface with C API |
| Node.js  | Stable | Node native extension |
| C#       | Stable | P/Invoke for .NET integration |
| OCaml    | Stable | OCaml C bindings |
| PowerShell | Stable | Uses .NET binding |
| VB6      | Available | COM interface |
| Haskell  | Available | Haskell FFI |

Sources: [bindings/Makefile:40-90]()

## Using the Python Binding

The Python binding is one of the most complete and well-documented bindings. Here's a detailed look at how it works and how to use it.

### Installation

The Python binding can be installed via pip:

```
pip install keystone-engine
```

### Basic Usage Pattern

```python
from keystone import *

# Initialize engine for X86 architecture, 32-bit mode
ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Assemble the code
encoding, count = ks.asm("add eax, ecx")

# Print the encoded bytes
print("Encoded: ", [hex(i) for i in encoding])
```

Sources: [bindings/python/sample.py:10-20](), [bindings/python/keystone/keystone.py:136-226]()

### Python Binding Architecture

```mermaid
classDiagram
    class Ks {
        +__init__(arch, mode)
        +asm(code, addr, as_bytes)
        +syntax
        +sym_resolver
        -_ksh: c_void_p
    }
    
    class KsError {
        +errno
        +message
        +stat_count
        +get_asm_count()
    }
    
    class FFI_Functions {
        +ks_version()
        +ks_arch_supported()
        +ks_open()
        +ks_close()
        +ks_errno()
        +ks_option()
        +ks_asm()
        +ks_free()
    }
    
    Ks --> KsError: raises
    Ks --> FFI_Functions: calls
```

Sources: [bindings/python/keystone/keystone.py:100-115](), [bindings/python/keystone/keystone.py:136-226]()

### Key Components of the Python Binding

1. **Library Loading**: Automatically finds and loads the appropriate Keystone shared library for the platform
2. **Ks Class**: Main interface for assembling code
3. **Error Handling**: Uses the `KsError` class to handle and report errors
4. **Symbol Resolution**: Provides a callback mechanism for resolving symbols
5. **Constants**: Architecture-specific constants imported from modules

Sources: [bindings/python/keystone/keystone.py:20-74](), [bindings/python/keystone/keystone.py:100-115]()

### Example: Symbol Resolution

```python
def sym_resolver(symbol, value):
    if symbol == "_label":
        value[0] = 0x1000
        return True
    return False

ks = Ks(KS_ARCH_X86, KS_MODE_32)
ks.sym_resolver = sym_resolver
encoding, count = ks.asm("jmp _label")
```

Sources: [bindings/python/sample.py:24-47](), [bindings/python/keystone/keystone.py:187-199]()

## Using the Ruby Binding

The Ruby binding provides a similar interface to the Python binding.

### Basic Usage

```ruby
require 'keystone'
include Keystone

# Initialize engine for X86 architecture, 32-bit mode
ks = Ks.new(KS_ARCH_X86, KS_MODE_32)

# Assemble the code
encoding, count = ks.asm("add eax, ecx")

# Print the encoded bytes
puts "Encoded: #{encoding.bytes.map { |b| "0x%02x" % b }.join(' ')}"
```

Sources: [bindings/ruby/sample.rb:10-22]()

## Using Other Language Bindings

All Keystone language bindings follow a similar pattern, making it easy to transition between languages. The typical workflow is:

1. Initialize the assembler with architecture and mode
2. Optionally set syntax or other options
3. Assemble code to get encoded bytes
4. Free resources when done

### Common Architecture Constants

All bindings provide constants for specifying architectures, modes, and options:

| Category | Common Constants |
|----------|------------------|
| Architectures | `KS_ARCH_X86`, `KS_ARCH_ARM`, `KS_ARCH_ARM64`, `KS_ARCH_MIPS`, etc. |
| Modes | `KS_MODE_16`, `KS_MODE_32`, `KS_MODE_64`, `KS_MODE_LITTLE_ENDIAN`, etc. |
| Syntax Options | `KS_OPT_SYNTAX_INTEL`, `KS_OPT_SYNTAX_ATT`, etc. |
| Error Codes | `KS_ERR_OK`, `KS_ERR_NOMEM`, `KS_ERR_ARCH`, etc. |

Sources: [bindings/python/keystone/keystone.py:7-8]()

## Implementation Details

### Dynamic Library Loading

Most bindings dynamically load the Keystone shared library at runtime. The Python binding, for example, searches for the library in several locations:

1. In the same directory as the binding module
2. In default system paths
3. In Python's library directory
4. In platform-specific locations (e.g., `/usr/local/lib/` on Unix systems)

Sources: [bindings/python/keystone/keystone.py:20-74]()

### Foreign Function Interface

The bindings use Foreign Function Interface (FFI) mechanisms to call into the C API. In Python, this is done using the `ctypes` module, which sets up function prototypes and handles data marshaling:

```python
# Setup function prototypes
_setup_prototype(_ks, "ks_open", kserr, c_uint, c_uint, POINTER(ks_engine))
_setup_prototype(_ks, "ks_asm", c_int, ks_engine, c_char_p, c_uint64, POINTER(POINTER(c_ubyte)), POINTER(c_size_t), POINTER(c_size_t))
```

Sources: [bindings/python/keystone/keystone.py:87-95]()

### Constant Generation

Constants for architectures, modes, and error codes are automatically generated from the C headers to ensure consistency across bindings:

```mermaid
graph TD
    Headers["C Header Files<br>keystone.h, *.h"] --> Generator["Constant Generator<br>const_generator.py"]
    Generator --> PythonConst["Python Constants<br>*.py"]
    Generator --> RustConst["Rust Constants<br>mod.rs"]
    Generator --> GoConst["Go Constants<br>*.go"]
    Generator --> OtherConst["Other Language<br>Constants"]
```

Sources: [bindings/Makefile:17-23]()

## Building and Testing Language Bindings

Keystone includes a build system for compiling and testing all language bindings:

```mermaid
graph LR
    Make["make bindings"] --> GenConst["Generate Constants"]
    GenConst --> BuildBindings["Build Language Bindings"]
    BuildBindings --> RunTests["Run Tests"]
    
    subgraph "Testing Framework"
        RunTests --> CompareOutput["Compare Output with Expected"]
        CompareOutput --> ReportResults["Report Test Results"]
    end
```

The build system ensures that all bindings produce consistent results by comparing their output with the expected output from the C API.

Sources: [bindings/Makefile:25-74]()

## Conclusion

The Keystone language bindings provide a convenient way to use the Keystone Assembler Engine from various programming languages. They follow a consistent pattern, making it easy to learn and use regardless of your preferred language.

For more detailed information about specific language bindings, refer to:
- [Python Bindings](#6.1)
- [Rust Bindings](#6.2)
- [Haskell and Other Bindings](#6.3)

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/keystone/riscv_const.go](bindings/go/keystone/riscv_const.go)
- [bindings/nodejs/consts/riscv.js](bindings/nodejs/consts/riscv.js)
- [bindings/python/keystone/keystone.py](bindings/python/keystone/keystone.py)
- [bindings/python/keystone/riscv_const.py](bindings/python/keystone/riscv_const.py)
- [bindings/python/sample.py](bindings/python/sample.py)
- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/ruby/sample.rb](bindings/ruby/sample.rb)

</details>



The Python bindings for Keystone Engine provide a high-level, Pythonic interface to the Keystone assembler framework. These bindings allow Python applications to easily convert assembly code into machine code for various architectures. For information about other language bindings, see [Language Bindings](#6).

## Overview

The Python bindings wrap the Keystone C API using Python's `ctypes` library, providing an object-oriented interface that's easy to use while maintaining full access to Keystone's functionality. The bindings support all architectures and features available in the core Keystone engine.

```mermaid
graph TD
    subgraph "Python Application"
        PyApp["Python Application"]
    end
    
    subgraph "Python Bindings"
        PyModule["keystone Module"]
        KsClass["Ks Class"]
        ErrorHandling["KsError Class"]
        ArchConsts["Architecture Constants"]
    end
    
    subgraph "Native Library"
        CLibrary["Keystone C Library"]
        CAPI["C API Functions"]
    end
    
    PyApp -->|"imports"| PyModule
    PyApp -->|"instantiates"| KsClass
    PyModule -->|"defines"| KsClass
    PyModule -->|"defines"| ErrorHandling
    PyModule -->|"imports"| ArchConsts
    KsClass -->|"calls via ctypes"| CAPI
    ErrorHandling -->|"wraps"| CAPI
    CAPI -->|"part of"| CLibrary
```

Sources: [bindings/python/keystone/keystone.py]()

## Installation

The Python bindings can be installed using pip:

```
pip install keystone-engine
```

When installed through pip, the package will either:
1. Use pre-built binaries of the Keystone library (on Windows)
2. Build the library from source (on Linux, macOS, and other platforms)

The setup process handles all the necessary compilation and linking of the native Keystone library.

Sources: [bindings/python/setup.py]()

## Basic Usage

Here's a simple example of using the Python bindings to assemble x86 code:

```python
from keystone import *

# Initialize engine in X86-32 mode
ks = Ks(KS_ARCH_X86, KS_MODE_32)

# Assemble a string of assembly
encoding, count = ks.asm("add eax, ecx")

print("Encoded bytes:")
for i in encoding:
    print("%02x " % i, end='')
print("\nStatements assembled: %d" % count)
```

The example initializes a Keystone engine for x86 architecture in 32-bit mode, then assembles the instruction "add eax, ecx" into machine code.

Sources: [bindings/python/sample.py:10-20]()

### Architecture and Mode Selection

When creating a Keystone engine instance, you must specify the architecture and mode:

```python
ks = Ks(architecture, mode)
```

The most commonly used architectures and modes include:

| Architecture | Constant | Available Modes |
|--------------|----------|-----------------|
| x86 | KS_ARCH_X86 | KS_MODE_16, KS_MODE_32, KS_MODE_64 |
| ARM | KS_ARCH_ARM | KS_MODE_ARM, KS_MODE_THUMB, KS_MODE_BIG_ENDIAN |
| ARM64 | KS_ARCH_ARM64 | KS_MODE_LITTLE_ENDIAN, KS_MODE_BIG_ENDIAN |
| MIPS | KS_ARCH_MIPS | KS_MODE_MIPS32, KS_MODE_MIPS64, KS_MODE_BIG_ENDIAN |
| PowerPC | KS_ARCH_PPC | KS_MODE_PPC32, KS_MODE_PPC64, KS_MODE_BIG_ENDIAN |
| SPARC | KS_ARCH_SPARC | KS_MODE_SPARC32, KS_MODE_SPARC64, KS_MODE_BIG_ENDIAN |
| SystemZ | KS_ARCH_SYSTEMZ | KS_MODE_BIG_ENDIAN |
| Hexagon | KS_ARCH_HEXAGON | KS_MODE_BIG_ENDIAN |
| EVM | KS_ARCH_EVM | - |

Sources: [bindings/python/keystone/keystone.py:229-244](), [bindings/python/sample.py:51-95]()

### Syntax Options

For architectures that support multiple assembly syntaxes (like x86), you can specify the syntax:

```python
# Set AT&T syntax (default is Intel for x86)
ks.syntax = KS_OPT_SYNTAX_ATT
```

Available syntax options include:
- KS_OPT_SYNTAX_INTEL (default for x86)
- KS_OPT_SYNTAX_ATT
- KS_OPT_SYNTAX_NASM
- KS_OPT_SYNTAX_MASM
- KS_OPT_SYNTAX_GAS
- KS_OPT_SYNTAX_RADIX16

Sources: [bindings/python/keystone/keystone.py:171-184](), [bindings/python/sample.py:55-65]()

## API Reference

### Ks Class

The `Ks` class is the main interface to the Keystone engine:

```mermaid
classDiagram
    class Ks {
        +__init__(arch, mode)
        +__del__()
        +syntax
        +sym_resolver
        +asm(string, addr, as_bytes)
    }
    
    class KsError {
        +__init__(errno, count)
        +get_asm_count()
        +__str__()
        +errno
        +message
        +stat_count
    }
    
    Ks ..> KsError : raises
```

Sources: [bindings/python/keystone/keystone.py:136-226]()

#### Constructor

```python
Ks(arch, mode)
```

- `arch`: The architecture to use (one of the KS_ARCH_* constants)
- `mode`: The mode to use (combination of KS_MODE_* constants)

#### Methods

- **asm(string, addr=0, as_bytes=False)**: Assembles a string of assembly code
  - `string`: The assembly code to assemble
  - `addr`: Base address for the code being assembled (used for calculating offsets)
  - `as_bytes`: If True, returns the encoded bytes as a Python bytes object; if False, returns a list of integers
  - Returns: A tuple (encoding, count) where encoding is the machine code and count is the number of statements assembled

#### Properties

- **syntax**: Gets or sets the assembly syntax
- **sym_resolver**: Sets a callback function for resolving symbols

### Error Handling

Errors are handled through the `KsError` exception class:

```python
try:
    encoding, count = ks.asm("invalid instruction")
except KsError as e:
    print("Error: %s" % e)
    print("Error code: %d" % e.errno)
    print("Statements assembled: %d" % e.get_asm_count())
```

The `KsError` class provides:
- `errno`: The error code
- `message`: A human-readable error message
- `stat_count`: The number of statements successfully assembled before the error

Sources: [bindings/python/keystone/keystone.py:100-115]()

### Utility Functions

The module provides several utility functions:

- **ks_version()**: Returns the version of the core Keystone engine
- **version_bind()**: Returns the version of the Python bindings
- **ks_arch_supported(arch)**: Checks if a particular architecture is supported
- **debug()**: Prints debugging information

Sources: [bindings/python/keystone/keystone.py:119-244]()

## Advanced Usage

### Symbol Resolution

The Python bindings support custom symbol resolution, which allows you to resolve symbol references during assembly:

```python
def sym_resolver(symbol, value):
    if symbol == "my_label":
        value[0] = 0x1000  # Set the address of "my_label" to 0x1000
        return True  # Return True to indicate we handled this symbol
    return False  # Return False if we don't know this symbol

ks = Ks(KS_ARCH_X86, KS_MODE_32)
ks.sym_resolver = sym_resolver
encoding, count = ks.asm("jmp my_label")
```

The symbol resolver is a callback function that takes:
- `symbol`: The name of the symbol to resolve (as a string)
- `value`: A pointer to a uint64_t where the resolved value should be stored

It should return True if the symbol was resolved, or False if not.

Sources: [bindings/python/keystone/keystone.py:187-200](), [bindings/python/sample.py:24-47]()

## Implementation Details

### Library Loading

The Python bindings attempt to load the native Keystone library from several locations:

1. The same directory as the keystone.py file
2. Default system paths
3. Python library directory
4. /usr/local/lib/ on Linux/Darwin systems

```mermaid
flowchart TB
    Start["Load Library"] --> Try1{"Try module directory"}
    Try1 -->|Success| End["Use Library"]
    Try1 -->|Fail| Try2{"Try system paths"}
    Try2 -->|Success| End
    Try2 -->|Fail| Try3{"Try Python lib directory"}
    Try3 -->|Success| End
    Try3 -->|Fail| Try4{"Try /usr/local/lib/"}
    Try4 -->|Success| End
    Try4 -->|Fail| Error["Raise ImportError"]
```

Sources: [bindings/python/keystone/keystone.py:20-74]()

### Function Prototyping

The bindings set up C function prototypes for all the Keystone API functions using `ctypes`:

```python
_setup_prototype(_ks, "ks_open", kserr, c_uint, c_uint, POINTER(ks_engine))
_setup_prototype(_ks, "ks_asm", c_int, ks_engine, c_char_p, c_uint64, 
                 POINTER(POINTER(c_ubyte)), POINTER(c_size_t), POINTER(c_size_t))
# etc.
```

This allows Python to correctly call the C functions with the right parameter and return types.

Sources: [bindings/python/keystone/keystone.py:78-95]()

### Building and Distribution

The `setup.py` script handles building and distributing the Python package. It:

1. Copies the Keystone source files into the package source directory
2. Builds the native library (if pre-built binaries aren't available)
3. Packages everything into a Python package that can be installed with pip

```mermaid
flowchart TD
    Setup["setup.py"] -->|"if sdist"| CopySources["Copy Source Files"]
    Setup -->|"if build"| BuildLib["Build Library"]
    Setup -->|"if install"| InstallPkg["Install Package"]
    
    CopySources --> SourceDir["src/ Directory"]
    BuildLib --> LibsDir["keystone/ Directory"]
    
    subgraph "Build Process"
        BuildLib -->|"Windows"| NMake["nmake-dll.bat"]
        BuildLib -->|"Unix-like"| MakeShare["make-share.sh"]
        NMake --> WinObj["Windows Object Files"]
        MakeShare --> UnixObj["Unix Object Files"]
        WinObj --> CopyWin["Copy Library to keystone/"]
        UnixObj --> CopyUnix["Copy Library to keystone/"]
    end
    
    InstallPkg --> Package["keystone-engine Package"]
```

Sources: [bindings/python/setup.py:47-133](), [bindings/python/setup.py:135-155]()

## Package Structure

The Python bindings are organized as follows:

```
keystone-engine/
├── keystone/
│   ├── __init__.py
│   ├── keystone.py         # Main interface
│   ├── keystone_const.py   # General constants
│   ├── arm_const.py        # ARM-specific constants
│   ├── arm64_const.py      # ARM64-specific constants
│   ├── evm_const.py        # EVM-specific constants
│   ├── hexagon_const.py    # Hexagon-specific constants
│   ├── mips_const.py       # MIPS-specific constants
│   ├── ppc_const.py        # PowerPC-specific constants
│   ├── riscv_const.py      # RISC-V-specific constants
│   ├── sparc_const.py      # SPARC-specific constants
│   ├── systemz_const.py    # SystemZ-specific constants
│   ├── x86_const.py        # x86-specific constants
│   └── libkeystone.[so/dll/dylib]  # Native library
└── setup.py                # Installation script
```

Sources: [bindings/python/keystone/keystone.py:7](), [bindings/python/keystone/riscv_const.py]()

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/const_generator.py](bindings/const_generator.py)
- [bindings/rust/.gitignore](bindings/rust/.gitignore)
- [bindings/rust/Cargo.toml](bindings/rust/Cargo.toml)
- [bindings/rust/Makefile](bindings/rust/Makefile)
- [bindings/rust/README.md](bindings/rust/README.md)
- [bindings/rust/examples/asm.rs](bindings/rust/examples/asm.rs)
- [bindings/rust/keystone-sys/Cargo.toml](bindings/rust/keystone-sys/Cargo.toml)
- [bindings/rust/keystone-sys/build.rs](bindings/rust/keystone-sys/build.rs)
- [bindings/rust/keystone-sys/src/keystone_const.rs](bindings/rust/keystone-sys/src/keystone_const.rs)
- [bindings/rust/keystone-sys/src/lib.rs](bindings/rust/keystone-sys/src/lib.rs)
- [bindings/rust/src/lib.rs](bindings/rust/src/lib.rs)
- [bindings/rust/tests/keystone.rs](bindings/rust/tests/keystone.rs)

</details>



This document describes the Rust bindings for the Keystone Assembler Engine. It explains how to install, configure, and use these bindings in Rust applications, as well as details about their architecture and implementation.

## Introduction

The Keystone Rust bindings provide a way to use the Keystone Assembler Engine in Rust applications. The bindings are organized as two Rust crates:

1. `keystone-sys` - Low-level FFI bindings to the Keystone C API
2. `keystone` - High-level, idiomatic Rust wrapper around the FFI bindings

These bindings allow Rust developers to convert assembly language into machine code using the underlying Keystone engine.

Sources: [bindings/rust/README.md:1-4](), [bindings/rust/src/lib.rs:1-17]()

## Architecture

The Rust bindings follow a layered architecture pattern commonly used in FFI bindings for Rust.

```mermaid
flowchart TD
    subgraph "Rust Application"
        RustApp["User Application"]
    end
    
    subgraph "High-level API (keystone crate)"
        Keystone["Keystone Struct"]
        AsmResult["AsmResult Struct"]
        HighLevelAPI["High-level Functions"]
    end
    
    subgraph "Low-level API (keystone-sys crate)"
        FFI["FFI Functions"]
        Constants["Keystone Constants"]
    end
    
    subgraph "Native Library"
        KeystoneLib["Keystone C Library"]
    end
    
    RustApp --> Keystone
    RustApp --> HighLevelAPI
    Keystone --> FFI
    HighLevelAPI --> Constants
    FFI --> KeystoneLib
```

### Key Components

1. **High-level API** (`keystone` crate):
   - `Keystone` struct: Main entry point for using the assembler
   - `AsmResult` struct: Represents the result of assembly operations
   - Utility functions for version checking and error handling

2. **Low-level API** (`keystone-sys` crate):
   - Direct FFI bindings to the C functions
   - Automatically generated constants from C headers
   - Build script for linking with the Keystone C library

Sources: [bindings/rust/src/lib.rs:19-31](), [bindings/rust/keystone-sys/src/lib.rs:1-19]()

## Installation

### Adding Dependencies

To use the Keystone bindings in a Rust project, add the dependency to your `Cargo.toml`:

```toml
[dependencies]
keystone = "0.9.2"
```

By default, the crate will attempt to build Keystone from source, which requires CMake and a C/C++ compiler.

### Using System-Installed Keystone

If you already have Keystone installed on your system, you can use the `use_system_keystone` feature:

```toml
[dependencies.keystone]
version = "0.9.2"
default-features = false
features = ["use_system_keystone"]
```

This option uses `pkg-config` to locate the system-installed Keystone library.

Sources: [bindings/rust/README.md:27-44](), [bindings/rust/Cargo.toml:1-26](), [bindings/rust/keystone-sys/Cargo.toml:1-27]()

## Build System

The build system for the Rust bindings has two main approaches:

```mermaid
flowchart TD
    Start["Build Process"]
    
    subgraph "Feature Selection"
        CheckFeature{"Feature?"}
        SystemLib["use_system_keystone"]
        CMakeBuild["build_keystone_cmake"]
    end
    
    subgraph "System Library Path"
        PkgConfig["pkg-config finds Keystone library"]
        LinkSystem["Link against system library"]
    end
    
    subgraph "Build from Source"
        CreateSymlink["Create symlink to Keystone source"]
        CMake["Run CMake build"]
        LinkBuild["Link against built library"]
    end
    
    Start --> CheckFeature
    CheckFeature -- "use_system_keystone" --> PkgConfig
    CheckFeature -- "build_keystone_cmake (default)" --> CreateSymlink
    
    PkgConfig --> LinkSystem
    CreateSymlink --> CMake
    CMake --> LinkBuild
```

The build script (`build.rs`) handles:

1. When using `build_keystone_cmake` (default):
   - Creates a symlink to the Keystone source if needed
   - Configures and builds Keystone using CMake
   - Sets up appropriate linker flags

2. When using `use_system_keystone`:
   - Uses `pkg-config` to find and link against the system-installed Keystone library

Sources: [bindings/rust/keystone-sys/build.rs:1-54](), [bindings/rust/keystone-sys/Cargo.toml:13-26]()

## Constant Generation

The constants used in the bindings (architecture values, options, error codes, etc.) are automatically generated from the C headers using a Python script:

```mermaid
flowchart LR
    Headers["Keystone C Headers"]
    Generator["const_generator.py"]
    Constants["keystone_const.rs"]
    
    Headers --> Generator
    Generator --> Constants
```

This script parses the C header files and generates Rust code with appropriate enums, constants, and bitflags for use in the bindings.

Sources: [bindings/const_generator.py:34-106](), [bindings/rust/keystone-sys/src/keystone_const.rs:1-123]()

## Basic Usage

Here's a basic example of using the Keystone Rust bindings:

1. Create a new Keystone engine instance with the desired architecture and mode
2. Set options if needed
3. Assemble the code
4. Use the resulting machine code

The core workflow is:

```mermaid
sequenceDiagram
    participant App as Rust App
    participant Engine as Keystone Engine
    participant Native as Native Library
    
    App->>Engine: Keystone::new(arch, mode)
    Engine->>Native: ks_open()
    Native-->>Engine: engine handle
    Engine-->>App: Keystone struct
    
    App->>Engine: engine.option(opt_type, value)
    Engine->>Native: ks_option()
    Native-->>Engine: status
    Engine-->>App: Result<(), Error>
    
    App->>Engine: engine.asm(code, address)
    Engine->>Native: ks_asm()
    Native-->>Engine: encoded bytes
    Engine-->>App: Result<AsmResult, Error>
```

Example code:

```rust
use keystone::{Keystone, Arch, Mode, OptionType, OptionValue};

fn main() {
    let engine = Keystone::new(Arch::X86, Mode::MODE_32)
        .expect("Could not initialize Keystone engine");
    
    engine.option(OptionType::SYNTAX, OptionValue::SYNTAX_NASM)
        .expect("Could not set option to nasm syntax");
    
    let result = engine.asm("mov ah, 0x80".to_string(), 0)
        .expect("Could not assemble");
    
    println!("ASM result: {}", result);
}
```

Sources: [bindings/rust/README.md:4-25](), [bindings/rust/examples/asm.rs:1-21]()

## API Reference

### High-Level API (`keystone` crate)

#### Main Structures

| Structure | Description |
|-----------|-------------|
| `Keystone` | Main struct representing a Keystone engine instance |
| `AsmResult` | Result of an assembly operation, containing encoded bytes and statistics |

#### Key Methods

| Method | Description |
|--------|-------------|
| `Keystone::new(arch, mode)` | Creates a new engine instance for the specified architecture and mode |
| `Keystone::option(opt_type, value)` | Sets an option on the engine |
| `Keystone::asm(code, address)` | Assembles the given code at the specified address |
| `Keystone::error()` | Returns the last error that occurred |

#### Utility Functions

| Function | Description |
|----------|-------------|
| `version()` | Returns the version of the Keystone engine |
| `bindings_version()` | Returns the version of the bindings |
| `arch_supported(arch)` | Checks if the specified architecture is supported |
| `error_msg(error)` | Returns a string description of an error code |

Sources: [bindings/rust/src/lib.rs:33-168]()

### Low-Level API (`keystone-sys` crate)

The low-level API provides direct FFI bindings to the C functions:

| Function | Description |
|----------|-------------|
| `ks_version()` | Get Keystone version |
| `ks_arch_supported()` | Check if an architecture is supported |
| `ks_open()` | Initialize Keystone engine |
| `ks_asm()` | Assemble code |
| `ks_errno()` | Get the last error code |
| `ks_strerror()` | Get a string description of an error code |
| `ks_option()` | Set an option |
| `ks_close()` | Close a Keystone engine instance |
| `ks_free()` | Free memory allocated by Keystone |

Sources: [bindings/rust/keystone-sys/src/lib.rs:27-51]()

## Error Handling

The bindings use Rust's `Result` type for error handling. The `Error` type is a bitflags struct generated from the C header files that represents the various error codes that can be returned by Keystone operations.

```rust
let result = engine.asm("mov ah, 0x80".to_string(), 0);
match result {
    Ok(asm_result) => println!("Assembled: {}", asm_result),
    Err(error) => println!("Error: {}", error),
}
```

The `Error` type implements `Display` for easy formatting of error messages.

Sources: [bindings/rust/keystone-sys/src/keystone_const.rs:70-122](), [bindings/rust/keystone-sys/src/lib.rs:53-72]()

## Memory Management

The Rust bindings take care of proper memory management:

1. The `Keystone` struct implements `Drop`, which automatically calls `ks_close()` when the struct goes out of scope
2. The `asm()` method automatically calls `ks_free()` after copying the encoded bytes into a Rust `Vec<u8>`

This ensures that memory is properly freed and prevents memory leaks.

Sources: [bindings/rust/src/lib.rs:148-151](), [bindings/rust/src/lib.rs:164-168]()

## Testing

The bindings include a test suite that verifies:
- Version compatibility between bindings and engine
- Architecture support detection
- Basic assembly operations
- Error handling for invalid assembly

When running tests, it's important to note that only one test thread should be used because Keystone isn't thread-safe.

```
cargo test -- --test-threads=1
```

Sources: [bindings/rust/tests/keystone.rs:1-50](), [bindings/rust/Makefile:20-22]()

## Relationship with Other Bindings

The Rust bindings are part of a larger ecosystem of language bindings for Keystone:

```mermaid
flowchart LR
    KeystoneC["Keystone C API"]
    RustBindings["Rust Bindings"]
    PythonBindings["Python Bindings"]
    GoBind["Go Bindings"]
    RubyBind["Ruby Bindings"]
    NodeJSBind["Node.js Bindings"]
    CSharpBind["C# Bindings"]
    
    KeystoneC --> RustBindings
    KeystoneC --> PythonBindings
    KeystoneC --> GoBind
    KeystoneC --> RubyBind
    KeystoneC --> NodeJSBind
    KeystoneC --> CSharpBind
    
    ConstGen["const_generator.py"] --> RustBindings
    ConstGen --> PythonBindings
    ConstGen --> GoBind
    ConstGen --> RubyBind
    ConstGen --> NodeJSBind
    ConstGen --> CSharpBind
```

The `const_generator.py` script generates constants for all language bindings, ensuring consistency across different implementations.

Sources: [bindings/const_generator.py:11-107]()

## Conclusion

The Rust bindings for Keystone provide both a low-level FFI interface and a high-level Rust-idiomatic API for working with the Keystone assembler engine. The bindings handle memory management and provide a convenient interface for assembly operations while maintaining compatibility with the underlying C library.

For more information about the Keystone engine itself, see [Overview](#1). For information about other language bindings, see [Language Bindings](#6).

---

# Page: Haskell and Other Bindings

# Haskell and Other Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/Makefile](bindings/Makefile)
- [bindings/haskell/README.md](bindings/haskell/README.md)
- [bindings/haskell/keystone.cabal](bindings/haskell/keystone.cabal)
- [bindings/haskell/samples/Sample.hs](bindings/haskell/samples/Sample.hs)
- [bindings/haskell/src/Keystone.hs](bindings/haskell/src/Keystone.hs)
- [bindings/haskell/src/Keystone/CPU/Arm.chs](bindings/haskell/src/Keystone/CPU/Arm.chs)
- [bindings/haskell/src/Keystone/CPU/Arm64.chs](bindings/haskell/src/Keystone/CPU/Arm64.chs)
- [bindings/haskell/src/Keystone/CPU/Hexagon.chs](bindings/haskell/src/Keystone/CPU/Hexagon.chs)
- [bindings/haskell/src/Keystone/CPU/Mips.chs](bindings/haskell/src/Keystone/CPU/Mips.chs)
- [bindings/haskell/src/Keystone/CPU/Ppc.chs](bindings/haskell/src/Keystone/CPU/Ppc.chs)
- [bindings/haskell/src/Keystone/CPU/Sparc.chs](bindings/haskell/src/Keystone/CPU/Sparc.chs)
- [bindings/haskell/src/Keystone/CPU/SystemZ.chs](bindings/haskell/src/Keystone/CPU/SystemZ.chs)
- [bindings/haskell/src/Keystone/Internal/Core.chs](bindings/haskell/src/Keystone/Internal/Core.chs)
- [bindings/haskell/src/Keystone/Internal/Util.hs](bindings/haskell/src/Keystone/Internal/Util.hs)
- [include/keystone/riscv.h](include/keystone/riscv.h)
- [llvm/CMakeLists.txt](llvm/CMakeLists.txt)
- [llvm/include/llvm/MC/MCInstrDesc.h](llvm/include/llvm/MC/MCInstrDesc.h)
- [llvm/include/llvm/Object/ELFObjectFile.h](llvm/include/llvm/Object/ELFObjectFile.h)
- [llvm/include/llvm/Support/ELFRelocs/RISCV.def](llvm/include/llvm/Support/ELFRelocs/RISCV.def)

</details>



This document details the Haskell bindings for the Keystone Assembler Engine as well as other available language bindings. It explains how these bindings are structured, how they interface with the core Keystone API, and how to use them in your projects. For information about the core API itself, see [Core API](#2).

## Overview of Keystone Language Bindings

Keystone provides multiple language bindings to make the assembler engine accessible across different programming environments. These bindings follow a consistent design pattern, where a thin FFI (Foreign Function Interface) layer wraps the Keystone C API, and an idiomatic layer provides language-appropriate abstractions on top.

```mermaid
graph TD
    subgraph "Keystone Engine Core"
        C_API["Keystone C API"]
    end
    
    subgraph "Language Bindings"
        Haskell["Haskell Bindings"]
        Python["Python Bindings"]
        Rust["Rust Bindings"]
        Go["Go Bindings"]
        Ruby["Ruby Bindings"]
        NodeJS["NodeJS Bindings"]
        OCaml["OCaml Bindings"]
    end
    
    C_API --> Haskell
    C_API --> Python
    C_API --> Rust
    C_API --> Go
    C_API --> Ruby
    C_API --> NodeJS
    C_API --> OCaml
    
    subgraph "Applications"
        HaskellApp["Haskell Applications"]
        PythonApp["Python Applications"]
        RustApp["Rust Applications"]
        GoApp["Go Applications"]
    end
    
    Haskell --> HaskellApp
    Python --> PythonApp
    Rust --> RustApp
    Go --> GoApp
```

Sources: [bindings/Makefile:15-63]()

## Haskell Bindings Architecture

The Haskell bindings for Keystone follow a modular architecture, providing both a low-level interface to the C API and a high-level idiomatic Haskell API.

```mermaid
graph TD
    subgraph "Public API"
        Keystone["Keystone Module"]
        Keystone --> CPUModules["CPU-Specific Modules"]
        CPUModules --> ARM["Keystone.CPU.Arm"]
        CPUModules --> ARM64["Keystone.CPU.Arm64"]
        CPUModules --> X86["Keystone.CPU.X86"]
        CPUModules --> MIPS["Keystone.CPU.Mips"]
        CPUModules --> PPC["Keystone.CPU.Ppc"]
        CPUModules --> SPARC["Keystone.CPU.Sparc"]
        CPUModules --> SYSTEMZ["Keystone.CPU.SystemZ"]
        CPUModules --> HEXAGON["Keystone.CPU.Hexagon"]
    end
    
    subgraph "Internal Implementation"
        Core["Keystone.Internal.Core"]
        KeystoneInternal["Keystone.Internal.Keystone"]
        Util["Keystone.Internal.Util"]
        
        Core --> KeystoneInternal
        Util --> KeystoneInternal
    end
    
    Keystone --> Core
    Keystone --> KeystoneInternal
    
    subgraph "FFI Layer"
        CoreFFI["C2HS FFI Bindings"]
        WrapperC["C Wrapper Functions"]
    end
    
    Core --> CoreFFI
    CoreFFI --> WrapperC
    
    WrapperC --> KeystoneC["Keystone C API"]
```

Sources: [bindings/haskell/keystone.cabal:17-39](), [bindings/haskell/src/Keystone.hs:12-32](), [bindings/haskell/src/Keystone/Internal/Core.chs:13-51]()

The Haskell bindings consist of several key components:

1. **Public API** (`Keystone.hs`): Provides the main API that users interact with, including functions for assembly, error handling, and engine configuration.

2. **Architecture-Specific Modules**: Each supported CPU architecture has its own module that defines architecture-specific error codes and constants.

3. **Internal Implementation**:
   - `Keystone.Internal.Core`: Defines core types and the FFI interface
   - `Keystone.Internal.Keystone`: Implements the core functionality
   - `Keystone.Internal.Util`: Provides utility functions

4. **FFI Layer**: Uses C2HS (C to Haskell) to interface with the native Keystone C API.

## Installing and Using the Haskell Bindings

### Installation

The Haskell bindings can be installed using Cabal after installing the Keystone core library:

1. Install the Keystone core library (follow instructions in [Building Keystone](#5))
2. Install the Haskell bindings:

```
cd bindings/haskell
cabal install
```

For projects using the Stack build tool, add the following to your `stack.yaml`:

```yaml
extra-deps:
- git: https://github.com/keystone-engine/keystone
  subdir: bindings/haskell
```

For Cabal projects, add to your `cabal.project` file:

```
source-repository-package
  type: git
  location: https://github.com/keystone-engine/keystone
  subdir:
    bindings/haskell
  tag: master
```

Sources: [bindings/haskell/README.md:1-51]()

### Basic Usage

The Haskell API follows a monadic pattern using the `Assembler` monad (which is an `ExceptT Error IO` monad) for error handling. Here's the typical workflow:

```mermaid
sequenceDiagram
    participant App as Application
    participant KS as "Keystone Module"
    participant Engine as "Keystone Engine"
    
    App->>KS: runAssembler
    activate KS
    KS->>KS: open Architecture [Mode]
    KS->>Engine: ksOpen
    Engine-->>KS: engine handle
    
    opt Configure Options
        KS->>Engine: ksOption
    end
    
    KS->>Engine: ksAsm (assembly, address)
    Engine-->>KS: encoded bytes, count
    
    KS->>Engine: ksFree
    KS-->>App: (ByteString, Int)
    deactivate KS
```

Sources: [bindings/haskell/src/Keystone.hs:46-105](), [bindings/haskell/samples/Sample.hs:15-35]()

### Example Code

Here's how to use the Haskell bindings:

1. Import the `Keystone` module
2. Use the `runAssembler` function to execute assembler operations
3. Inside the `Assembler` monad:
   - Open a Keystone engine instance with `open`
   - Set options with `option` if needed
   - Assemble code with `assemble`
4. Handle the result (either encoded bytes or an error)

This example demonstrates assembling X86 code:

```haskell
import Keystone
import qualified Data.ByteString as BS

main :: IO ()
main = do
    result <- runAssembler $ do
        ks <- open ArchX86 [Mode32]
        option ks OptSyntax SyntaxIntel
        assemble ks ["mov eax, 1", "add eax, ebx"] Nothing
    
    case result of
        Right (encode, count) -> do
            putStrLn $ "Assembled " ++ show count ++ " instructions"
            putStrLn $ "Size: " ++ show (BS.length encode) ++ " bytes"
        
        Left err -> putStrLn $ "Error: " ++ strerror err
```

Sources: [bindings/haskell/samples/Sample.hs:1-75]()

## Other Language Bindings

### Available Bindings

Keystone offers bindings for multiple programming languages, all following a similar pattern but adapted to each language's idioms:

| Language | Directory | Build System Integration |
|----------|-----------|--------------------------|
| Python   | `bindings/python` | Primary binding, used for testing |
| Rust     | `bindings/rust` | Cargo-based package |
| Go       | `bindings/go` | Go module |
| NodeJS   | `bindings/nodejs` | npm package |
| Ruby     | `bindings/ruby` | Gem package |
| OCaml    | `bindings/ocaml` | Custom build |
| Haskell  | `bindings/haskell` | Cabal package |

Sources: [bindings/Makefile:15-91]()

### Common Binding Architecture Pattern

While implementation details vary by language, most bindings follow this architectural pattern:

```mermaid
graph TD
    subgraph "Common Binding Architecture"
        RawAPI["Raw FFI Layer"]
        Constants["Generated Constants"]
        IdioAPI["Idiomatic API Layer"]
        Utilities["Helper Utilities"]
        
        RawAPI --> IdioAPI
        Constants --> IdioAPI
        Utilities --> IdioAPI
    end
    
    subgraph "User Code"
        Application["User Application"]
    end
    
    IdioAPI --> Application
    
    subgraph "Native Library"
        CLibrary["Keystone C Library (libkeystone)"]
    end
    
    RawAPI --> CLibrary
```

Sources: [bindings/Makefile:17-23]()

Key architectural elements common across bindings:

1. **Raw FFI Layer**: Direct binding to the C API functions
2. **Generated Constants**: Architecture-specific constants generated from the C headers
3. **Idiomatic API Layer**: Language-appropriate abstractions
4. **Error Handling**: Mechanisms suitable for the host language (exceptions, result types, etc.)

### Building and Testing Bindings

The Keystone build system includes targets for building and testing various language bindings:

1. **Constant Generation**: Most bindings use a Python script to generate language-specific constant definitions from the C headers
2. **Regression Testing**: Bindings implement test cases to compare their output with the C API
3. **Samples**: Each binding provides sample code demonstrating basic usage

To build all bindings:
```
cd bindings && make
```

To build and test a specific binding (e.g., Haskell):
```
cd bindings/haskell && make
```

Sources: [bindings/Makefile:17-91]()

## Conclusion

The Haskell bindings for Keystone provide a type-safe, functional interface to the Keystone assembler engine. They follow the same architectural pattern as other language bindings, with a low-level FFI interface wrapped by an idiomatic API. This allows Haskell developers to leverage Keystone's powerful assembly capabilities while maintaining the type safety and expressiveness of Haskell.

When choosing which binding to use, consider the integration needs of your project and the idioms of your preferred programming language. All bindings provide access to the core functionality of Keystone, with differences primarily in how they expose that functionality in a language-appropriate way.

---

# Page: Command-Line Tool (kstool)

# Command-Line Tool (kstool)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kstool/CMakeLists.txt](kstool/CMakeLists.txt)
- [kstool/getopt.cpp](kstool/getopt.cpp)
- [kstool/getopt.h](kstool/getopt.h)
- [kstool/kstool.cpp](kstool/kstool.cpp)
- [llvm/keystone/ks_priv.h](llvm/keystone/ks_priv.h)
- [suite/fuzz/gentargets.sh](suite/fuzz/gentargets.sh)

</details>



`kstool` is the official command-line utility for the Keystone Assembler Engine. It provides a simple interface to convert assembly language into machine code, supporting all architectures and modes available in Keystone. For information about the Keystone API itself, see the [Core API](#2) documentation.

## Overview

`kstool` serves as both a convenient utility for quick assembly tasks and a demonstration of how to use the Keystone API in applications. It takes assembly instructions as input and outputs the corresponding machine code bytes.

```mermaid
flowchart LR
    subgraph "Input Sources"
        cmd["Command Line Arguments"]
        stdin["Standard Input (Unix only)"]
    end
    
    subgraph "kstool"
        parser["Argument Parser"]
        engine["Keystone Engine"]
    end
    
    subgraph "Output Formats"
        text["Hexadecimal Text"]
        binary["Raw Binary"]
    end
    
    cmd --> parser
    stdin --> parser
    parser --> engine
    engine --> text
    engine --> binary
```

Sources: [kstool/kstool.cpp:95-359]()

## Command-Line Syntax

The basic syntax for kstool is:

```
kstool [-b] <arch+mode> <assembly-string> [start-address-in-hex-format]
```

Where:
- `-b`: Optional flag to output raw binary instead of formatted text
- `<arch+mode>`: Architecture and mode specification (e.g., `x64` for 64-bit x86)
- `<assembly-string>`: The assembly code to convert
- `[start-address-in-hex-format]`: Optional parameter specifying the address where the code will be loaded (used for calculating relative addresses)

Sources: [kstool/kstool.cpp:21-93]()

## Usage Examples

### Basic Usage

Convert a simple x86-64 instruction to machine code:

```
$ kstool x64 "mov rax, 1"
mov rax, 1 = [ 48 c7 c0 01 00 00 00 ]
```

### Using Binary Output

Output raw binary data:

```
$ kstool -b x64 "mov rax, 1" > instruction.bin
```

### Specifying Start Address

Assemble with a specific start address:

```
$ kstool x64 "jmp 0x1000" 0x1000
jmp 0x1000 = [ eb fe ]
```

### Reading from Standard Input

On Unix-like systems, you can pipe assembly code to kstool:

```
$ echo "mov rax, 1" | kstool x64
mov rax, 1 = [ 48 c7 c0 01 00 00 00 ]
```

Sources: [kstool/kstool.cpp:95-159]()

## Supported Architectures and Modes

`kstool` supports all architectures and modes implemented in the Keystone engine. The table below shows the available options for the `<arch+mode>` parameter:

| Architecture | Mode Options | Description |
|--------------|--------------|-------------|
| x86 | x16, x32, x64 | 16/32/64-bit mode with Intel syntax |
| x86 | x16att, x32att, x64att | 16/32/64-bit mode with AT&T syntax |
| x86 | x16nasm, x32nasm, x64nasm | 16/32/64-bit mode with NASM syntax |
| ARM | arm, armbe | ARM mode, little/big endian |
| ARM | thumb, thumbbe | Thumb mode, little/big endian |
| ARM | armv8, armv8be | ARMv8 mode, little/big endian |
| ARM | thumbv8, thumbv8be | ARMv8 Thumb mode, little/big endian |
| ARM64 | arm64 | AArch64 |
| Hexagon | hexagon | Hexagon processors |
| MIPS | mips, mipsbe | MIPS 32-bit, little/big endian |
| MIPS | mips64, mips64be | MIPS 64-bit, little/big endian |
| PowerPC | ppc32be | PowerPC 32-bit, big endian |
| PowerPC | ppc64, ppc64be | PowerPC 64-bit, little/big endian |
| SPARC | sparc, sparcbe | SPARC 32-bit, little/big endian |
| SPARC | sparc64be | SPARC 64-bit, big endian |
| SystemZ | systemz | IBM SystemZ (S390x) |
| EVM | evm | Ethereum Virtual Machine |
| RISC-V | riscv32, riscv64 | RISC-V 32/64-bit, little endian |

Sources: [kstool/kstool.cpp:22-89](), [llvm/keystone/ks_priv.h:22-32]()

## Internal Workflow

The following diagram illustrates the internal workflow of `kstool` and how it interacts with the Keystone engine:

```mermaid
sequenceDiagram
    participant User
    participant kstool as "kstool"
    participant KS as "Keystone Engine"
    
    User->>kstool: Invokes with arguments
    kstool->>kstool: Parse command-line options
    kstool->>kstool: Identify architecture and mode
    kstool->>KS: ks_open(arch, mode)
    KS-->>kstool: Return engine handle
    
    alt Syntax options specified
        kstool->>KS: ks_option(handle, KS_OPT_SYNTAX, syntax)
    end
    
    kstool->>KS: ks_asm(handle, assembly, address)
    KS->>KS: Process assembly code
    KS-->>kstool: Return encoded bytes
    
    alt Binary output requested
        kstool->>User: Output raw bytes
    else
        kstool->>User: Output formatted hex bytes
    end
    
    kstool->>KS: ks_free(encoded)
    kstool->>KS: ks_close(handle)
```

Sources: [kstool/kstool.cpp:95-359]()

## Error Handling

kstool reports errors encountered during assembly with a descriptive error message. When an error occurs, the tool displays:
- The error code
- The error message from Keystone
- The position (count) where the error was encountered

Example error output:
```
ERROR: failed on ks_asm() with count = 1, error = 'invalid instruction' (code = 7)
```

Sources: [kstool/kstool.cpp:329-331]()

## Code Organization

```mermaid
graph TD
    subgraph "kstool"
        main["main()"]
        usage["usage()"]
        parseArgs["Argument Parsing"]
        setupEngine["Engine Setup"]
        assembly["Assembly Process"]
        output["Output Formatting"]
    end
    
    subgraph "Keystone API"
        ksOpen["ks_open()"]
        ksOption["ks_option()"]
        ksAsm["ks_asm()"]
        ksFree["ks_free()"]
        ksClose["ks_close()"]
    end
    
    main --> usage
    main --> parseArgs
    main --> setupEngine
    main --> assembly
    main --> output
    
    setupEngine --> ksOpen
    setupEngine --> ksOption
    assembly --> ksAsm
    output --> ksFree
    output --> ksClose
```

Sources: [kstool/kstool.cpp:21-359]()

## Building kstool

kstool is built as part of the Keystone engine build process. On Unix-like systems, it's automatically built when you build Keystone. On Windows, it requires the `getopt` implementation included in the repository.

The build system handles the differences between platforms:

```mermaid
graph TD
    CMake["CMakeLists.txt"]
    
    subgraph "Platform Detection"
        ifMSVC{"MSVC Compiler?"}
    end
    
    subgraph "Source Files"
        kstoolCpp["kstool.cpp"]
        getoptCpp["getopt.cpp (Windows only)"]
    end
    
    subgraph "Dependencies"
        keystoneLib["libkeystone"]
    end
    
    CMake --> ifMSVC
    ifMSVC -->|Yes| getoptCpp
    ifMSVC -->|No| kstoolCpp
    getoptCpp --> keystoneLib
    kstoolCpp --> keystoneLib
```

Sources: [kstool/CMakeLists.txt:1-19]()

## Platform-Specific Considerations

- On Unix-like systems (Linux, macOS), kstool can read assembly code from standard input, allowing it to be used in shell pipelines.
- On Windows, reading from standard input is not supported.
- The getopt implementation is included for Windows compatibility, as the standard library on Windows does not provide this function.

Sources: [kstool/kstool.cpp:8-19](), [kstool/getopt.h:1-14](), [kstool/getopt.cpp:1-75]()

---

# Page: Testing and Regression

# Testing and Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/Makefile](bindings/Makefile)
- [include/keystone/riscv.h](include/keystone/riscv.h)
- [llvm/CMakeLists.txt](llvm/CMakeLists.txt)
- [llvm/include/llvm/MC/MCInstrDesc.h](llvm/include/llvm/MC/MCInstrDesc.h)
- [llvm/include/llvm/Object/ELFObjectFile.h](llvm/include/llvm/Object/ELFObjectFile.h)
- [llvm/include/llvm/Support/ELFRelocs/RISCV.def](llvm/include/llvm/Support/ELFRelocs/RISCV.def)
- [suite/regress/arm_blx_rel_thumb.py](suite/regress/arm_blx_rel_thumb.py)
- [suite/regress/test1.py](suite/regress/test1.py)
- [suite/regress/x64_bigint.py](suite/regress/x64_bigint.py)
- [suite/regress/x86_ds_default.py](suite/regress/x86_ds_default.py)
- [suite/regress/x86_int_3.py](suite/regress/x86_int_3.py)
- [suite/regress/x86_jmp0.py](suite/regress/x86_jmp0.py)
- [suite/regress/x86_jmp_ptr5.py](suite/regress/x86_jmp_ptr5.py)
- [suite/regress/x86_nasm.py](suite/regress/x86_nasm.py)
- [suite/regress/x86_nasm_directives.py](suite/regress/x86_nasm_directives.py)

</details>



This page documents the testing infrastructure and regression testing suite of the Keystone Assembler Engine. It provides an overview of how Keystone verifies its functionality across different architectures and binding languages, how tests are organized, and how to run and create tests to verify fixes or new features.

## Overview of Testing Infrastructure

Keystone employs a structured approach to testing with a focus on regression tests that ensure once-fixed issues remain fixed and that new features work as expected across all supported architectures and languages.

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        Core["Core C Tests"]
        Bindings["Language Binding Tests"]
        Regression["Regression Tests"]
        Samples["Sample Programs"]
    end

    Core --> TestExecution["Test Execution"]
    Bindings --> TestExecution
    Regression --> TestExecution
    Samples --> TestExecution

    TestExecution --> Results["Test Results"]
    Results --> |"Pass/Fail"| Verification["Verification"]

    Verification --> |"Fail"| IssueTracking["Issue Tracking"]
    Verification --> |"Pass"| CI["Continuous Integration"]
```

Sources: [bindings/Makefile:17-24](), [suite/regress/test1.py:1-23]()

## Regression Test Framework

Keystone's regression tests are primarily written in Python, leveraging the Python binding of Keystone to test assembly operations across different architectures and edge cases. The regression test framework is built around a `RegressTest` base class that test cases extend.

```mermaid
classDiagram
    class RegressTest {
        +runTest()
        +assertEqual()
    }
    
    class TestX86 {
        +runTest()
    }
    
    class TestARM {
        +runTest()
    }
    
    class TestRISCV {
        +runTest()
    }
    
    RegressTest <|-- TestX86
    RegressTest <|-- TestARM
    RegressTest <|-- TestRISCV
```

Sources: [suite/regress/x86_nasm.py:12-23](), [suite/regress/arm_blx_rel_thumb.py:12-20](), [suite/regress/x64_bigint.py:12-28]()

### Test Structure and Organization

The regression tests are organized in the `suite/regress/` directory by architecture and feature. Each test typically follows this pattern:

1. Initialize a Keystone engine for a specific architecture/mode
2. Assemble a code snippet that tests a particular feature or regression
3. Assert that the encoded bytes match the expected output

Here's a typical test file structure:

```
suite/regress/
├── regress.py                # Base test framework
├── x86_nasm.py               # x86 NASM syntax tests
├── x86_jmp0.py               # Test for a specific x86 instruction
├── arm_blx_rel_thumb.py      # ARM-specific tests
└── ...                       # Other architecture and feature tests
```

Sources: [suite/regress/x86_nasm.py:1-31](), [suite/regress/x86_jmp0.py:1-36](), [suite/regress/arm_blx_rel_thumb.py:1-23]()

## Test Execution Workflow

The testing process in Keystone follows a differential testing approach where the output of test cases is compared against known correct output. This is orchestrated by the Makefile in the bindings directory.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant CSample as C Samples
    participant Binding as Language Binding
    participant Compare as Diff Comparison

    Dev->>Make: make samples
    Make->>CSample: Build C samples
    CSample->>Make: Generate expected output
    Make->>Binding: Run binding tests
    Binding->>Make: Generate actual output
    Make->>Compare: Compare expected vs actual
    Compare->>Dev: Report differences
```

Sources: [bindings/Makefile:25-49](), [bindings/Makefile:66-73]()

## Test Types and Coverage

### Architecture Tests

Keystone has regression tests for all supported architectures. These tests verify that assembly instructions are correctly encoded for each architecture.

| Architecture | Test Files | Features Tested |
|--------------|------------|-----------------|
| x86/x64      | x86_nasm.py, x86_jmp0.py, x64_bigint.py | NASM syntax, jumps, big integers |
| ARM          | arm_blx_rel_thumb.py | Relative BLX in Thumb mode |
| MIPS         | Various | Common instructions |
| SPARC        | Various | Common instructions |
| RISCV        | Various | Common instructions |

Sources: [suite/regress/x86_nasm.py:1-31](), [suite/regress/x64_bigint.py:1-31](), [suite/regress/arm_blx_rel_thumb.py:1-23]()

### Syntax Tests

Keystone supports multiple assembly syntaxes, particularly for x86, and tests ensure these work correctly.

| Syntax | Test Files | Features Tested |
|--------|------------|-----------------|
| Intel (default) | Various x86 tests | Default syntax operations |
| AT&T | x86_jmp0.py | AT&T specific syntax |
| NASM | x86_nasm.py, x86_nasm_directives.py | NASM syntax and directives |

Sources: [suite/regress/x86_nasm.py:16-17](), [suite/regress/x86_jmp0.py:17-21]()

### Feature-Specific Tests

Tests also target specific features or edge cases that have been problematic in the past.

| Feature | Test Files | Description |
|---------|------------|-------------|
| Big Integers | x64_bigint.py | Tests handling of large immediate values |
| Jump Instructions | x86_jmp0.py | Tests various jump instructions |
| Memory References | x86_jmp_ptr5.py | Tests memory operand encoding |
| NASM Directives | x86_nasm_directives.py | Tests NASM-specific directives |

Sources: [suite/regress/x64_bigint.py:4-6](), [suite/regress/x86_jmp0.py:3-6](), [suite/regress/x86_jmp_ptr5.py:3-6]()

## Running Tests

Tests can be run using the Makefile in the bindings directory. The most common commands are:

```bash
# Run all tests
make samples

# Test a specific language binding
make sample_python

# Check the output against expected results
make sample_diff
```

The test process:
1. Builds C sample programs to generate expected output
2. Runs equivalent tests through language bindings
3. Compares outputs to verify they match

Sources: [bindings/Makefile:25-49](), [bindings/Makefile:66-73]()

## Creating New Regression Tests

When fixing bugs or adding features, it's important to add regression tests to prevent future regressions. Here's the process for creating a new test:

1. Create a new Python file in `suite/regress/` following the naming convention
2. Implement a class that extends `RegressTest`
3. Implement the `runTest` method with your test case
4. Document the GitHub issue being fixed (if applicable)

Example template for a new test:

```python
#!/usr/bin/python

# Github issue: #123456
# Author: Your Name

from keystone import *
import regress

class TestArch(regress.RegressTest):
    def runTest(self):
        # Initialize Keystone engine
        ks = Ks(KS_ARCH_X86, KS_MODE_32)
        # Assemble test code
        encoding, count = ks.asm(b"test instruction")
        # Assert expected result
        self.assertEqual(encoding, [0x12, 0x34])

if __name__ == '__main__':
    regress.main()
```

Sources: [suite/regress/test1.py:1-23](), [suite/regress/x86_nasm.py:1-31]()

## Test Coverage and Quality Assurance

The regression test suite aims to cover:

1. All supported architectures (X86, ARM, MIPS, SPARC, RISCV, etc.)
2. All supported assembly syntaxes
3. Edge cases and special instructions
4. Previously fixed bugs to prevent regressions

```mermaid
graph TD
    subgraph "Test Coverage Areas"
        Arch["Architecture Support"]
        Syntax["Assembly Syntax"]
        Features["Special Features"]
        Bugs["Regression Tests"]
    end

    Arch --> X86["X86/X64 Tests"]
    Arch --> ARM["ARM Tests"]
    Arch --> MIPS["MIPS Tests"]
    Arch --> RISCV["RISC-V Tests"]
    Arch --> Others["Other Architectures"]

    Syntax --> Intel["Intel Syntax"]
    Syntax --> ATT["AT&T Syntax"]
    Syntax --> NASM["NASM Syntax"]

    Features --> BigInts["Big Integers"]
    Features --> Directives["Assembly Directives"]
    Features --> MemRefs["Memory References"]

    Bugs --> GHIssues["GitHub Issues"]
    Bugs --> EdgeCases["Edge Cases"]
```

Sources: [bindings/Makefile:7-13](), [suite/regress/x86_nasm.py:3-6](), [suite/regress/x64_bigint.py:3-6]()

## Integration with Build System

Keystone's testing infrastructure is integrated with its build system. The LLVM-based build configuration includes options for enabling and running tests.

| CMake Option | Description |
|--------------|-------------|
| LLVM_BUILD_TESTS | Controls whether to build LLVM unit tests |
| LIT_ARGS | Arguments to pass to the LLVM integrated tester |

Sources: [llvm/CMakeLists.txt:278-282](), [llvm/CMakeLists.txt:293-294]()

When building Keystone from source, tests can be enabled and run as part of the build process to ensure the build is functioning correctly.

## Cross-language Testing

One of Keystone's strengths is its multiple language bindings. The testing infrastructure verifies that all language bindings produce the same results.

```mermaid
flowchart TD
    subgraph "Language Bindings Tests"
        Python["Python Bindings"]
        Rust["Rust Bindings"]
        Go["Go Bindings"]
        NodeJS["NodeJS Bindings"]
        Ruby["Ruby Bindings"]
    end

    CSamples["C Reference Samples"] --> ExpectedOutput["Expected Output"]
    
    Python --> PythonOutput["Python Output"]
    Rust --> RustOutput["Rust Output"]
    Go --> GoOutput["Go Output"]
    NodeJS --> NodeOutput["NodeJS Output"]
    Ruby --> RubyOutput["Ruby Output"]
    
    PythonOutput --> Comparison["Comparison"]
    RustOutput --> Comparison
    GoOutput --> Comparison
    NodeOutput --> Comparison
    RubyOutput --> Comparison
    ExpectedOutput --> Comparison
    
    Comparison --> Results["Test Results"]
```

Sources: [bindings/Makefile:40-61](), [bindings/Makefile:84-89]()

## Conclusion

Keystone's testing infrastructure ensures the reliability and correctness of the assembler engine across multiple architectures and programming languages. The regression test suite particularly helps maintain backward compatibility and prevents the reintroduction of fixed bugs.

Contributors to Keystone are encouraged to add tests for new features or bug fixes to maintain the quality and reliability of the codebase.