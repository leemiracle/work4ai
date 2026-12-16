<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 4 Core Features · fetched 2026-11-16 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/assemble.py](app/assemble.py)
- [app/disassemble.py](app/disassemble.py)

</details>



## Purpose and Scope

This page provides an overview of the three core features that define disasm.pro's functionality: **assembly**, **disassembly**, and **configuration management**. These features work together to provide real-time bidirectional conversion between assembly language and machine code across multiple CPU architectures.

For detailed documentation on specific features:
- Assembly implementation details, see [Assembly Process](#4.1)
- Disassembly implementation details, see [Disassembly Process](#4.2)  
- Architecture configuration system, see [Multi-Architecture Support](#4.3)
- Settings persistence and synchronization, see [Settings Management](#4.4)

For information about the WebSocket communication layer enabling these features, see [Real-Time Communication](#3.3).

---

## Feature Overview

disasm.pro provides three interconnected features that operate in real-time through WebSocket-based communication:

| Feature | Purpose | Primary Handler | Engine |
|---------|---------|-----------------|--------|
| **Assembly** | Convert assembly language to machine code | `assemble()` in [app/assemble.py:38-65]() | Keystone |
| **Disassembly** | Convert machine code to assembly language | `disassemble()` in [app/disassemble.py:29-51]() | Capstone |
| **Configuration** | Manage architecture, mode, endianness, and offset settings | `get_settings()` and related handlers | Flask Session |

These features are designed to work bidirectionally—users can type in either editor pane, and the corresponding output appears instantly in the other pane.

**Sources:** [README.md:1-17](), [app/assemble.py:38-65](), [app/disassemble.py:29-51]()

---

## Core Feature Interaction

The following diagram shows how the three core features interact with each other and with the underlying engine infrastructure:

```mermaid
graph TB
    subgraph "User Interface Layer"
        AsmInput["Assembly Input<br/>(asm_editor)"]
        MachInput["Machine Code Input<br/>(machine_editor)"]
        ConfigUI["Configuration Controls<br/>(ARCH/MODE/ENDIAN/OFFSET)"]
    end
    
    subgraph "WebSocket Event Layer"
        AssembleEvent["'assemble' event"]
        DisassembleEvent["'disassemble' event"]
        UpdateSettingsEvent["'update_settings' event"]
        GetSettingsEvent["'get_settings' event"]
    end
    
    subgraph "Core Feature Handlers"
        AssembleHandler["assemble()<br/>app/assemble.py:38"]
        DisassembleHandler["disassemble()<br/>app/disassemble.py:29"]
        SettingsHandler["get_settings()<br/>app/settings.py"]
    end
    
    subgraph "Session State"
        SessionSettings["Flask session['settings']<br/>{ARCH, MODE, ENDIAN, OFFSET}"]
    end
    
    subgraph "Engine Instances"
        KeystoneInst["keystone_instances<br/>app/assemble.py:9"]
        CapstoneInst["capstone_instances<br/>app/disassemble.py:8"]
    end
    
    subgraph "External Engines"
        Keystone["Keystone Engine<br/>Ks class"]
        Capstone["Capstone Engine<br/>Cs class"]
    end
    
    AsmInput --> AssembleEvent
    MachInput --> DisassembleEvent
    ConfigUI --> UpdateSettingsEvent
    ConfigUI --> GetSettingsEvent
    
    AssembleEvent --> AssembleHandler
    DisassembleEvent --> DisassembleHandler
    UpdateSettingsEvent --> SettingsHandler
    GetSettingsEvent --> SettingsHandler
    
    SettingsHandler --> SessionSettings
    
    AssembleHandler --> SessionSettings
    DisassembleHandler --> SessionSettings
    
    SessionSettings -.->|"selects instance"| KeystoneInst
    SessionSettings -.->|"selects instance"| CapstoneInst
    
    AssembleHandler --> KeystoneInst
    DisassembleHandler --> CapstoneInst
    
    KeystoneInst --> Keystone
    CapstoneInst --> Capstone
    
    AssembleHandler -.->|"'assembled' event"| MachInput
    DisassembleHandler -.->|"'disassembled' event"| AsmInput
```

**Sources:** [app/assemble.py:38-65](), [app/disassemble.py:29-51](), [app/__init__.py]()

---

## Bidirectional Conversion Flow

The system supports two primary conversion operations that work in opposite directions:

### Assembly Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant AsmEditor as "asm_editor"
    participant Socket as "ninja_socketio"
    participant Handler as "assemble()"
    participant Settings as "get_settings()"
    participant KS as "Keystone Ks"
    participant MachEditor as "machine_editor"
    
    User->>AsmEditor: "Type assembly code"
    AsmEditor->>Socket: "emit('assemble', {code: text})"
    Socket->>Handler: "Route to @ninja_socketio.on('assemble')"
    Handler->>Settings: "get_settings()"
    Settings-->>Handler: "{ARCH, MODE, ENDIAN, OFFSET}"
    Handler->>KS: "asm_new(code, offset)"
    KS-->>Handler: "assembled_code bytes"
    Handler->>Socket: "emit('assembled', assembled_code)"
    Socket-->>MachEditor: "Update with hex output"
    MachEditor-->>User: "Display machine code"
```

**Sources:** [app/assemble.py:38-65]()

### Disassembly Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant MachEditor as "machine_editor"
    participant Socket as "ninja_socketio"
    participant Handler as "disassemble()"
    participant Settings as "get_settings()"
    participant CS as "Capstone Cs"
    participant AsmEditor as "asm_editor"
    
    User->>MachEditor: "Type machine code"
    MachEditor->>Socket: "emit('disassemble', {code: bytes})"
    Socket->>Handler: "Route to @ninja_socketio.on('disassemble')"
    Handler->>Settings: "get_settings()"
    Settings-->>Handler: "{ARCH, MODE, ENDIAN, OFFSET}"
    Handler->>CS: "disasm(code_bytes, offset)"
    CS-->>Handler: "instruction objects"
    Handler->>Handler: "Format as text"
    Handler->>Socket: "emit('disassembled', output)"
    Socket-->>AsmEditor: "Update with assembly"
    AsmEditor-->>User: "Display instructions"
```

**Sources:** [app/disassemble.py:29-51]()

---

## Assembly Feature

The assembly feature converts assembly language source code into machine code bytes. It operates through the `assemble()` handler which processes code line-by-line to enable correlation between source lines and their corresponding machine code output.

### Key Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Handler** | `@ninja_socketio.on('assemble')` decorator at [app/assemble.py:38]() |
| **Engine** | Keystone engine (`Ks` class) instantiated per configuration |
| **Input Format** | Plain text assembly code with optional labels and directives |
| **Output Format** | Byte array sent via `emit('assembled', assembled_code)` at [app/assemble.py:61]() |
| **Special Feature** | Line-to-line correlation via `asm_new()` method from Keystone fork |

### Line-to-Line Correlation

The system uses a forked version of Keystone that provides `asm_new()` method [app/assemble.py:59]() to maintain correlation between source lines and output bytes. This enables the UI to highlight corresponding lines in both editors.

**Sources:** [README.md:5-6](), [app/assemble.py:38-65]()

---

## Disassembly Feature

The disassembly feature converts machine code bytes back into human-readable assembly instructions. It processes byte sequences through Capstone and formats the output as text.

### Key Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Handler** | `@ninja_socketio.on('disassemble')` decorator at [app/disassemble.py:29]() |
| **Engine** | Capstone engine (`Cs` class) retrieved from `capstone_instances` dictionary |
| **Input Format** | Nested list of byte values `[[byte, byte, ...], ...]` |
| **Output Format** | Formatted string with mnemonic and operands per line |
| **Processing** | Iterates through `disasm()` generator at [app/disassemble.py:44]() |

### Output Formatting

Each instruction is formatted as `"{mnemonic} {op_str}\n"` at [app/disassemble.py:45](), producing standard assembly syntax suitable for re-assembly.

**Sources:** [app/disassemble.py:29-51]()

---

## Configuration Management

Configuration management allows users to select the target architecture and operational parameters that affect both assembly and disassembly behavior.

### Configuration Parameters

| Parameter | Purpose | Storage Location | Affects |
|-----------|---------|------------------|---------|
| **ARCH** | CPU architecture (x86, ARM, MIPS, SPARC, PPC) | `session['settings']['ARCH']` | Engine instance selection |
| **MODE** | Operational mode (16/32/64-bit, ARM/Thumb, etc.) | `session['settings']['MODE']` | Instruction encoding/decoding |
| **ENDIAN** | Byte order (little/big endian) | `session['settings']['ENDIAN']` | Multi-byte value interpretation |
| **OFFSET** | Starting address for code | `session['settings']['OFFSET']` | Address calculation in output |

### Configuration Flow

```mermaid
graph LR
    UserSelect["User selects config<br/>in dropdown"]
    UpdateEvent["'update_settings' event"]
    SettingsHandler["Settings handler<br/>stores in session"]
    SessionDict["session['settings']"]
    NextOp["Next assemble/disassemble"]
    
    UserSelect --> UpdateEvent
    UpdateEvent --> SettingsHandler
    SettingsHandler --> SessionDict
    SessionDict --> NextOp
    
    NextOp --> GetSettings["get_settings()<br/>retrieves config"]
    GetSettings --> SelectInstance["Selects correct<br/>engine instance"]
    SelectInstance --> Execute["Executes operation"]
```

The `get_settings()` function retrieves the current configuration from the Flask session at [app/assemble.py:41]() and [app/disassemble.py:32](), which is then used to select the appropriate pre-initialized engine instance.

**Sources:** [app/assemble.py:41-47](), [app/disassemble.py:32-38]()

---

## Supported Architectures

disasm.pro supports five major CPU architectures with multiple operational modes:

| Architecture | Modes | Typical Use Cases |
|-------------|-------|-------------------|
| **x86/x64** | 16-bit, 32-bit, 64-bit | CTF challenges, Windows/Linux shellcode |
| **ARM/ARMv8** | ARM mode, Thumb mode, AArch64 | Mobile exploitation, embedded systems |
| **MIPS** | MIPS32, MIPS64 | Router firmware, embedded devices |
| **SPARC** | SPARC32 | Legacy Unix systems |
| **PowerPC** | PPC32, PPC64 | macOS (legacy), gaming consoles |

Each architecture-mode-endian combination has a pre-initialized engine instance stored in either `keystone_instances` [app/assemble.py:9]() or `capstone_instances` [app/disassemble.py:8]() for fast access during operations.

**Sources:** [README.md:10-16](), [app/assemble.py:9](), [app/disassemble.py:8]()

---

## Error Handling

Both assembly and disassembly operations include unified error handling:

```mermaid
graph TD
    Operation["Assembly or<br/>Disassembly Operation"]
    TryBlock["Try block executes"]
    Success["Success"]
    Exception["Exception caught"]
    
    Operation --> TryBlock
    TryBlock -->|"No errors"| Success
    TryBlock -->|"Error occurs"| Exception
    
    Success --> EmitResult["emit('assembled')<br/>or emit('disassembled')"]
    
    Exception --> ParseError["str(e).split('(')[0]"]
    ParseError --> EmitError["emit('error', message)"]
    EmitError --> DisplayUI["Display in msg-box"]
```

The error handler at [app/assemble.py:62-65]() and [app/disassemble.py:48-51]() extracts the first part of engine error messages and emits them to the client via the `'error'` event, which displays in the UI's message box.

**Sources:** [app/assemble.py:62-65](), [app/disassemble.py:48-51]()

---

## Feature Integration

The three core features work together to provide a cohesive user experience:

1. **Configuration** is applied before each operation through `get_settings()`
2. **Assembly** and **Disassembly** use the configured settings to select engine instances
3. Both operations emit results that update the opposite editor pane
4. Errors from any operation are handled uniformly and displayed to the user

This integration enables the "real-time" experience where users can freely type in either editor and see instant results in the other, with all operations respecting the current architecture configuration.

For implementation details of each feature, refer to the child pages listed at the beginning of this document.

**Sources:** [app/assemble.py:38-65](), [app/disassemble.py:29-51](), [README.md:1-6]()

---

