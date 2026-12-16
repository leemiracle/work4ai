<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 8 External Tool Integration · fetched 2026-11-16 -->

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binja_script.py](binja_script.py)
- [ida_script.py](ida_script.py)
- [pwndbg/commands/ghidra.py](pwndbg/commands/ghidra.py)
- [pwndbg/commands/rizin.py](pwndbg/commands/rizin.py)
- [pwndbg/ghidra.py](pwndbg/ghidra.py)
- [pwndbg/radare2.py](pwndbg/radare2.py)
- [pwndbg/rizin.py](pwndbg/rizin.py)

</details>



This document describes how pwndbg integrates with external reverse engineering and analysis tools. pwndbg provides integration capabilities with several major reverse engineering platforms, enabling users to leverage their features during debugging sessions.

## Overview

pwndbg supports integration with the following external tools:

- IDA Pro: Bidirectional integration via XML-RPC
- Ghidra: Decompilation capabilities via Radare2/Rizin bridge
- Binary Ninja: Integration via XML-RPC
- Radare2/Rizin: Direct integration for analysis tasks

These integrations enable enhanced debugging workflows by combining GDB's debugging capabilities with the analysis features of specialized reverse engineering tools.

### External Tool Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        User["User"] -- "commands" --> Pwndbg["pwndbg Core"]
        Pwndbg --> IDA["IDA Pro Integration"]
        Pwndbg --> Ghidra["Ghidra Integration"]
        Pwndbg --> BN["Binary Ninja Integration"]
        Pwndbg --> R2["Radare2/Rizin Integration"]
    end
    
    IDA -- "XML-RPC" --> IDAXMLRPC["ida_script.py XML-RPC Server"]
    Ghidra --> GhidraR2["r2ghidra/rzghidra plugin"]
    BN -- "XML-RPC" --> BNXMLRPC["binja_script.py XML-RPC Server"]
    R2 --> R2Pipe["r2pipe/rzpipe"]
    
    GhidraR2 --> R2Pipe
```

Sources: [ida_script.py](), [pwndbg/ghidra.py](), [binja_script.py](), [pwndbg/radare2.py](), [pwndbg/rizin.py]()

## IDA Pro Integration

pwndbg communicates with IDA Pro through an XML-RPC server running inside IDA. This enables bidirectional communication where pwndbg can query IDA for analysis information and synchronize state.

### IDA Pro Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        PwndbgIDA["pwndbg IDA Client"]
    end
    
    PwndbgIDA -- "XML-RPC over HTTP" --> IDAXMLRPC["XML-RPC Server"]
    
    subgraph "IDA Pro (ida_script.py)"
        IDAXMLRPC --> IDAPythonAPI["IDA Python API"]
        IDAPythonAPI --> Decompile["decompile()"]
        IDAPythonAPI --> DecompileContext["decompile_context()"]
        IDAPythonAPI --> IDAPI["idaapi/idc functions"]
        IDAPythonAPI --> Versions["versions()"]
    end
```

Sources: [ida_script.py:1-186]()

### Key Components

1. **XML-RPC Server**
   - Runs inside IDA Pro and listens on a configurable port (default: 31337)
   - Exposes IDA API functions through XML-RPC
   - Handles marshalling of complex data types

2. **Functions Exposed**
   - `decompile()` - Decompiles functions using Hex-Rays decompiler
   - `decompile_context()` - Gets decompiled code with context around specified address
   - Standard IDA API functions from `idaapi` and `idc` modules
   - `versions()` - Reports IDA and Python versions

3. **Server Configuration**
   - Host: Controlled by `PWNDBG_IDA_SERVER_HOST` environment variable (default: 127.0.0.1)
   - Port: Controlled by `PWNDBG_IDA_SERVER_PORT` environment variable (default: 31337)

### Setup Process

1. Run the `ida_script.py` script inside IDA Pro
2. The script starts an XML-RPC server and keeps it running in the background
3. pwndbg can then connect to the server to access IDA's functionality

Sources: [ida_script.py:159-176]()

## Ghidra Integration

pwndbg integrates with Ghidra's decompiler through a bridge using either Radare2 or Rizin. This allows decompiling functions during debugging sessions without requiring direct Ghidra interaction.

### Ghidra Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        GhidraCmd["ghidra command"] --> GhidraDecompile["pwndbg.ghidra.decompile()"]
    end
    
    subgraph "Ghidra Integration Flow"
        GhidraDecompile --> R2Config["r2decompiler config"]
        R2Config -->|"radare2"| R2Pipe["pwndbg.radare2.r2pipe()"]
        R2Config -->|"rizin"| RzPipe["pwndbg.rizin.rzpipe()"]
        R2Pipe --> R2Ghidra["r2ghidra plugin (pdg command)"]
        RzPipe --> RzGhidra["rzghidra plugin (pdg command)"]
        R2Ghidra --> DecompiledCode["Decompiled Code"]
        RzGhidra --> DecompiledCode
    end
```

Sources: [pwndbg/ghidra.py:1-113](), [pwndbg/commands/ghidra.py:1-27]()

### Key Components

1. **Configuration**
   - `r2decompiler` parameter selects between Radare2 and Rizin as the bridge
   - Default is "radare2"

2. **Decompilation Process**
   - `pwndbg.ghidra.decompile()` function handles the decompilation workflow
   - Uses either `pwndbg.radare2.r2pipe()` or `pwndbg.rizin.rzpipe()` based on configuration
   - Executes the `pdg` command to invoke the Ghidra decompiler
   - Returns formatted and syntax-highlighted source code

3. **Requirements**
   - Radare2 with r2ghidra plugin or Rizin with rzghidra plugin
   - r2pipe or rzpipe Python library

### Usage

The `ghidra` command provides an interface to the decompilation functionality:

```
ghidra [function]
```

If no function is specified, it uses the current function at the program counter.

Sources: [pwndbg/commands/ghidra.py:10-26]()

## Binary Ninja Integration

pwndbg integrates with Binary Ninja through an XML-RPC server similar to the IDA Pro integration. This enables leveraging Binary Ninja's analysis capabilities during debugging.

### Binary Ninja Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg"
        PwndbgBN["pwndbg Binary Ninja Client"]
    end
    
    PwndbgBN -- "XML-RPC over HTTP" --> BNXMLRPC["XML-RPC Server"]
    
    subgraph "Binary Ninja (binja_script.py)"
        BNXMLRPC --> ServerHandler["ServerHandler class"]
        ServerHandler --> Operations["Operations"]
        Operations --> NavigateTo["navigate_to()"]
        Operations --> DecompileFunc["decompile_func()"]
        Operations --> GetSymbol["get_symbol()"]
        Operations --> PCTag["update_pc_tag()"]
        Operations --> BPTags["get_bp_tags()/toggle_breakpoint()"]
    end
```

Sources: [binja_script.py:1-426]()

### Key Components

1. **XML-RPC Server**
   - Implemented in the `binja_script.py` plugin for Binary Ninja
   - Listens on a configurable port (default: 31337)
   - Server handler class provides Binary Ninja functionality

2. **Functions Exposed**
   - Navigation: `navigate_to()` to jump to addresses in Binary Ninja
   - Decompilation: `decompile_func()` at various IL levels (LLIL, MLIL, HLIL)
   - Symbol information: `get_symbol()`, `get_func_info()`, `get_data_info()`
   - Tagging: `update_pc_tag()`, `get_bp_tags()` for synchronizing state
   - Type information: `get_func_type()`, `get_var_offset_from_sp()`

3. **Server Configuration**
   - Host: Controlled by `PWNDBG_BINJA_SERVER_HOST` environment variable (default: 127.0.0.1)
   - Port: Controlled by `PWNDBG_BINJA_SERVER_PORT` environment variable (default: 31337)

### Setup Process

1. Load the `binja_script.py` script as a plugin in Binary Ninja
2. Use the "pwndbg\Start integration on current view" command to start the server
3. pwndbg can then connect to access Binary Ninja functionality

Sources: [binja_script.py:370-390](), [binja_script.py:413-425]()

## Radare2/Rizin Integration

pwndbg provides direct integration with Radare2 and Rizin for advanced analysis tasks. This integration also serves as the foundation for the Ghidra decompilation bridge.

### Radare2/Rizin Integration Architecture

```mermaid
graph TD
    subgraph "pwndbg Commands"
        RzCmd["rz command"] --> LaunchRizin["Launch Rizin"]
        RzpipeCmd["rzpipe command"] --> ExecuteCommand["Execute rzpipe command"]
    end
    
    subgraph "pwndbg Libraries"
        LaunchRizin --> Subprocess["subprocess.call()"]
        ExecuteCommand --> RzPipeLib["pwndbg.rizin.rzpipe()"]
        RzPipeLib --> RzPipeOpen["rzpipe.open()"]
    end
    
    subgraph "External Tools"
        Subprocess --> RizinProcess["Rizin Process"]
        RzPipeOpen --> RzPipeAPI["Rizin via rzpipe"]
    end
```

Sources: [pwndbg/rizin.py:1-32](), [pwndbg/radare2.py:1-34](), [pwndbg/commands/rizin.py:1-69]()

### Key Components

1. **R2pipe/Rzpipe Wrappers**
   - `pwndbg.radare2.r2pipe()` - Creates and caches a connection to Radare2
   - `pwndbg.rizin.rzpipe()` - Creates and caches a connection to Rizin
   - Handles proper binary loading with correct base addresses for PIE binaries

2. **Command Interface**
   - `rz` command - Launches Rizin with the current binary
   - `rzpipe` command - Executes Rizin commands via rzpipe and returns results

3. **Features**
   - Automatic base address rebasing for PIE binaries
   - Optional seeking to current PC
   - Caching of pipe connections for performance
   - Command execution through pipes for programmatic access

### Usage

To launch Rizin with the current binary:
```
rz [--no-seek] [--no-rebase] [arguments]
```

To execute Rizin commands through rzpipe:
```
rzpipe [command]
```

Sources: [pwndbg/commands/rizin.py:15-68]()

## Integration Data Flow

The following diagram illustrates how data flows between pwndbg and the various external tools:

```mermaid
sequenceDiagram
    participant User
    participant Pwndbg
    participant IDA
    participant Ghidra
    participant BN as "Binary Ninja"
    participant R2 as "Radare2/Rizin"
    
    User->>Pwndbg: Execute command
    
    alt IDA Integration
        Pwndbg->>IDA: XML-RPC request
        IDA-->>Pwndbg: Analysis results
    else Ghidra Integration
        Pwndbg->>R2: r2pipe/rzpipe request
        R2->>Ghidra: pdg command (via plugin)
        Ghidra-->>R2: Decompiled code
        R2-->>Pwndbg: Formatted results
    else Binary Ninja Integration
        Pwndbg->>BN: XML-RPC request
        BN-->>Pwndbg: Analysis results
    else Direct Radare2/Rizin
        Pwndbg->>R2: r2pipe/rzpipe request
        R2-->>Pwndbg: Analysis results
    end
    
    Pwndbg-->>User: Display results
```

Sources: [ida_script.py](), [pwndbg/ghidra.py](), [binja_script.py](), [pwndbg/radare2.py](), [pwndbg/rizin.py]()

## Requirements Summary

| Integration | Requirements |
|-------------|--------------|
| IDA Pro     | - IDA Pro with Python support<br>- `ida_script.py` loaded in IDA |
| Ghidra      | - Radare2 with r2ghidra plugin or Rizin with rzghidra plugin<br>- r2pipe or rzpipe Python library |
| Binary Ninja | - Binary Ninja<br>- `binja_script.py` loaded as a plugin |
| Radare2/Rizin | - Radare2 or Rizin installed<br>- r2pipe or rzpipe Python library |

Sources: [pwndbg/ghidra.py:39-62](), [ida_script.py:51-54](), [binja_script.py:24-25]()

These integrations significantly enhance pwndbg's capabilities by leveraging specialized analysis features from established reverse engineering tools, allowing for more efficient debugging workflows.

---

