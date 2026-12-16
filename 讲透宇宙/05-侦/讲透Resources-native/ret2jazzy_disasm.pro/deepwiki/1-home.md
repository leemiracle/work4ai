<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 1 Home · fetched 2026-11-16 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces **disasm.pro**, a web-based multi-architecture assembler and disassembler with real-time processing capabilities. This page covers the core purpose, capabilities, supported architectures, and primary use cases of the system. For detailed installation instructions, see [Getting Started](#2). For architectural details of how the system works internally, see [System Architecture](#3).

**Sources:** [README.md:1-63]()

---

## What is disasm.pro

disasm.pro is a real-time assembler/disassembler that provides **line-to-line correlation** between assembly instructions and their corresponding machine code bytes. The system operates as a web application, allowing users to type assembly code and instantly see the generated machine code, or input machine code bytes and immediately see the disassembled instructions.

The application serves as a frontend wrapper around two powerful engines:
- **Keystone Engine**: Used for assembly (converting assembly → machine code)
- **Capstone Engine**: Used for disassembly (converting machine code → assembly)

A key differentiator is the use of a forked version of Keystone that enables **line-to-line assembling**, which maintains precise correspondence between each line of assembly source and the resulting bytes.

**Sources:** [README.md:2-5](), [README.md:4-5]()

---

## Core Capabilities

### Assembly and Disassembly Operations

```mermaid
graph LR
    subgraph "User Input"
        AsmCode["Assembly Code<br/>(text)"]
        MachCode["Machine Code<br/>(hex bytes)"]
    end
    
    subgraph "Processing Engines"
        Keystone["Keystone Engine<br/>keystone submodule"]
        Capstone["Capstone Engine<br/>capstone library"]
    end
    
    subgraph "Output"
        MachResult["Machine Code<br/>(hex bytes)"]
        AsmResult["Assembly Code<br/>(text)"]
    end
    
    AsmCode -->|"assemble"| Keystone
    Keystone --> MachResult
    
    MachCode -->|"disassemble"| Capstone
    Capstone --> AsmResult
    
    MachResult -.->|"feedback loop"| MachCode
    AsmResult -.->|"feedback loop"| AsmCode
```

**Diagram: Bidirectional Assembly/Disassembly Flow**

The system provides two primary operations:

1. **Assembly**: Converts human-readable assembly instructions into machine code bytes
   - Input: Assembly code typed into the `asm_editor`
   - Processing: Handled by `assemble.py` using Keystone instances
   - Output: Hex-formatted machine code displayed in `machine_editor`

2. **Disassembly**: Converts machine code bytes into assembly instructions
   - Input: Hex bytes typed into the `machine_editor`
   - Processing: Handled by `disassemble.py` using Capstone instances
   - Output: Assembly instructions displayed in `asm_editor`

Both operations occur in **real-time** through WebSocket communication (`Flask-SocketIO`), providing instant feedback as users type.

**Sources:** [README.md:2](), Diagram 1 from high-level analysis, Diagram 3 from high-level analysis

---

## Supported Architectures

disasm.pro supports five major CPU architecture families with various operational modes:

| Architecture | Bit Widths | Special Modes | Constant Prefix |
|-------------|-----------|---------------|-----------------|
| **x86/x64** | 16-bit, 32-bit, 64-bit | Protected mode, Real mode | `KS_ARCH_X86` |
| **ARM** | 32-bit, 64-bit (ARMv8) | ARM mode, Thumb mode | `KS_ARCH_ARM` / `KS_ARCH_ARM64` |
| **MIPS** | 32-bit, 64-bit | MIPS32, MIPS64 | `KS_ARCH_MIPS` |
| **SPARC** | 32-bit | SPARC V8 | `KS_ARCH_SPARC` |
| **PowerPC** | 32-bit, 64-bit | PPC32, PPC64 | `KS_ARCH_PPC` |

Each architecture can be configured with:
- **Mode**: Determines bit width and instruction set variant
- **Endianness**: Little-endian or Big-endian byte ordering
- **Base Offset**: Starting address for instruction addressing

Architecture constants are defined in both client-side ([app/static/js/constants.js]()) and server-side ([app/constants.py]()) code to ensure synchronization between frontend dropdowns and backend processing.

**Sources:** [README.md:10-16](), Diagram 2 from high-level analysis

---

## Primary Use Cases

### CTF Competition Analysis

The system excels at analyzing small code snippets quickly during Capture The Flag competitions. Key benefits:
- **Rapid iteration**: Real-time feedback eliminates compile-test cycles
- **Multiple architectures**: Switch between target architectures instantly
- **Instruction verification**: Confirm exact byte sequences for exploits

### Shellcode Development

When developing position-independent shellcode:
- **Byte-level visibility**: See exact machine code for each instruction
- **Offset calculation**: Configure base offsets to test addressing modes
- **Null-byte detection**: Identify problematic bytes that break exploits
- **Cross-architecture testing**: Validate shellcode across different platforms

### Reverse Engineering Tasks

For analyzing unknown binary code:
- **Quick disassembly**: Paste hex bytes and get immediate disassembly
- **Instruction reference**: Verify instruction encoding and operand formats
- **Architecture detection**: Test multiple architectures to identify the correct one

**Sources:** [README.md:5](), [README.md:7]()

---

## Key Features

### Line-to-Line Correlation

The forked Keystone engine maintains **precise correspondence** between source lines and output bytes. This means:
- Each line of assembly produces a clearly delineated set of bytes
- Users can trace which instructions produce which bytes
- Multi-instruction macros expand with clear boundaries

### Real-Time Processing

All assembly and disassembly operations occur **instantaneously** through WebSocket connections:
- No page reloads or explicit "submit" actions required
- Type in one editor, see results in the other immediately
- Configuration changes update both editors in real-time

### Assembler Directive Support

The system supports most standard assembler directives:
- Data definition directives (`.byte`, `.word`, `.long`, etc.)
- Label definitions
- Basic expressions and address calculations

**Note:** Full macro support is limited. Complex macro expansions may not work as expected.

**Sources:** [README.md:2](), [README.md:18]()

---

## System Component Overview

```mermaid
graph TB
    subgraph "Browser_Client"
        UI["index.html<br/>Main UI"]
        JSController["index.js<br/>Main Controller"]
        AsmHandler["assemble.js<br/>Assembly Handler"]
        DisasmHandler["disassemble.js<br/>Disassembly Handler"]
        ConstJS["constants.js<br/>Architecture Definitions"]
        AceLib["Ace Editor Library<br/>Code Editors"]
    end
    
    subgraph "Flask_Backend"
        FlaskApp["app/__init__.py<br/>Flask Application"]
        SocketIO["Flask-SocketIO<br/>ninja_socketio"]
        AsmRoute["app/assemble.py<br/>Assembly Handler"]
        DisasmRoute["app/disassemble.py<br/>Disassembly Handler"]
        SettingsRoute["app/settings.py<br/>Settings Manager"]
        ConstPy["app/constants.py<br/>Architecture Config"]
    end
    
    subgraph "External_Engines"
        KeystoneEng["keystone/<br/>Assembly Engine<br/>(Git Submodule)"]
        CapstoneEng["capstone<br/>Disassembly Engine<br/>(Python Library)"]
    end
    
    UI --> JSController
    UI --> AceLib
    JSController --> AsmHandler
    JSController --> DisasmHandler
    JSController --> ConstJS
    
    JSController -.->|"WebSocket"| SocketIO
    AsmHandler -.->|"emit('assemble')"| SocketIO
    DisasmHandler -.->|"emit('disassemble')"| SocketIO
    
    SocketIO --> FlaskApp
    SocketIO --> AsmRoute
    SocketIO --> DisasmRoute
    SocketIO --> SettingsRoute
    
    AsmRoute --> ConstPy
    DisasmRoute --> ConstPy
    SettingsRoute --> ConstPy
    
    AsmRoute --> KeystoneEng
    DisasmRoute --> CapstoneEng
```

**Diagram: High-Level Component Architecture**

The system consists of three primary layers:

1. **Browser Client**: HTML interface with Ace Editor-powered code editors and JavaScript controllers that handle user interactions
2. **Flask Backend**: Python web server that manages WebSocket connections, session state, and delegates to assembly/disassembly engines
3. **External Engines**: Pre-compiled native libraries (Keystone and Capstone) that perform the actual assembly and disassembly operations

Communication between client and server uses **WebSocket events** through Flask-SocketIO, enabling the real-time processing behavior. The backend maintains engine instances for all supported architecture/mode/endianness combinations, pre-initialized for fast switching.

**Sources:** Diagram 1 from high-level analysis, [app/__init__.py](), [ninja.py]()

---

## Application Entry Point

The application is launched through the `ninja.py` script, which:
1. Initializes the Flask application instance
2. Configures Flask-SocketIO for WebSocket support
3. Starts the development server on a configurable host and port

```
python3 ninja.py
```

This serves the web interface at `http://localhost:8000` by default.

**Sources:** [README.md:54-58](), [ninja.py]()

---

## Next Steps

- **Installation**: To set up disasm.pro locally, follow the build instructions in [Getting Started](#2)
- **Architecture Details**: Learn how the system is structured internally in [System Architecture](#3)
- **Feature Documentation**: Explore specific features like assembly process in [Assembly Process](#4.1) and disassembly in [Disassembly Process](#4.2)
- **UI Guide**: Understand the web interface layout and controls in [User Interface](#5)

---

