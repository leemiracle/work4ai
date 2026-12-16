<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 7 Command-Line Tool (kstool) · fetched 2026-11-16 -->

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

