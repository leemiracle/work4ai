<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Il2CppDumper · page 6 Integration with Disassemblers · fetched 2026-11-16 -->

# Integration with Disassemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ghidra.py](Il2CppDumper/ghidra.py)
- [Il2CppDumper/ida.py](Il2CppDumper/ida.py)
- [Il2CppDumper/ida_py3.py](Il2CppDumper/ida_py3.py)
- [Il2CppDumper/ida_with_struct.py](Il2CppDumper/ida_with_struct.py)
- [Il2CppDumper/ida_with_struct_py3.py](Il2CppDumper/ida_with_struct_py3.py)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page documents how Il2CppDumper integrates with popular reverse engineering disassemblers to enhance analysis of IL2CPP binaries. Il2CppDumper generates scripts and supporting files that, when loaded into disassemblers, provide metadata-rich context for binary analysis workflows. For information about how these files are generated, see [Output Generation](#5).

## Overview

Il2CppDumper's disassembler integration enhances reverse engineering workflows by:

1. Identifying and labeling IL2CPP methods in the binary
2. Adding meaningful names to string literals
3. Applying type information to relevant structures
4. Creating proper function boundaries

Currently, Il2CppDumper supports integration with:
- IDA Pro
- Ghidra
- Binary Ninja

```mermaid
flowchart LR
    subgraph "Il2CppDumper Process"
        A["IL2CPP Binary"] --> B["Il2CppDumper"]
        C["global-metadata.dat"] --> B
        B --> D["Output Files"]
    end
    
    subgraph "Output Files"
        D --> E1["script.json"]
        D --> E2["stringliteral.json"]
        D --> E3["il2cpp.h"]
    end
    
    subgraph "Disassembler Scripts"
        E1 --> F1["ida.py/ida_with_struct.py"]
        E2 --> F1
        E3 --> F1
        
        E1 --> F2["ghidra.py/ghidra_with_struct.py"]
        E2 --> F2
        E3 --> F2
        
        E1 --> F3["Il2CppBinaryNinja"]
        E2 --> F3
        E3 --> F3
    end
    
    subgraph "Disassemblers"
        F1 --> G1["IDA Pro"]
        F2 --> G2["Ghidra"]
        F3 --> G3["Binary Ninja"]
    end
```

Sources: [README.md:42-70](), [Il2CppDumper/ida.py](), [Il2CppDumper/ghidra.py]()

## Generated Output Files

Il2CppDumper produces several files that enable integration with disassemblers:

| File | Purpose |
|------|---------|
| script.json | Contains method addresses, names, signatures, and other metadata |
| stringliteral.json | Contains string literal information extracted from the binary |
| il2cpp.h | C/C++ structure definitions for IL2CPP types |
| ida.py | IDA Pro script for basic integration |
| ida_with_struct.py | IDA Pro script with structure type information |
| ghidra.py | Ghidra script for basic integration |
| ghidra_with_struct.py | Ghidra script with structure type information |
| Il2CppBinaryNinja | Binary Ninja integration plugin |

Sources: [README.md:42-70]()

## Script.json Structure

The `script.json` file is the primary interface between Il2CppDumper and disassembler scripts. It contains several key sections:

```mermaid
classDiagram
    class "script.json" {
        ScriptMethod[]
        ScriptString[]
        ScriptMetadata[]
        ScriptMetadataMethod[]
        Addresses[]
    }
    
    class "ScriptMethod" {
        Address: ulong
        Name: string
        Signature: string
    }
    
    class "ScriptString" {
        Address: ulong
        Value: string
    }
    
    class "ScriptMetadata" {
        Address: ulong
        Name: string
        Signature: string
    }
    
    class "ScriptMetadataMethod" {
        Address: ulong
        Name: string
        MethodAddress: ulong
    }
    
    "script.json" -- "ScriptMethod"
    "script.json" -- "ScriptString"
    "script.json" -- "ScriptMetadata"
    "script.json" -- "ScriptMetadataMethod"
```

Sources: [Il2CppDumper/ida.py:4-10](), [Il2CppDumper/ghidra.py:4-10]()

## Disassembler Integration Process

The process of using Il2CppDumper with disassemblers involves the following steps:

1. Run Il2CppDumper on the IL2CPP binary and metadata
2. Load the binary into the disassembler of choice
3. Run the appropriate script for your disassembler
4. The script processes the information and enhances the disassembler's database

```mermaid
sequenceDiagram
    participant User
    participant Il2CppDumper
    participant Files
    participant Script
    participant Disassembler
    
    User->>Il2CppDumper: Run with IL2CPP binary and metadata
    Il2CppDumper->>Files: Generate output files
    User->>Disassembler: Load IL2CPP binary
    User->>Script: Run appropriate script
    Script->>Files: Load script.json
    Script->>Files: Optionally load il2cpp.h
    Script->>Disassembler: Apply naming
    Script->>Disassembler: Create function boundaries
    Script->>Disassembler: Apply type information
    Script->>Disassembler: Add comments
    Disassembler->>User: Enhanced binary analysis
```

Sources: [Il2CppDumper/ida.py:32-74](), [Il2CppDumper/ghidra.py:28-86]()

## IDA Pro Integration

Il2CppDumper provides two scripts for IDA Pro:

1. `ida.py` - Basic integration that applies naming and comments
2. `ida_with_struct.py` - Enhanced integration that also applies structure type information from the il2cpp.h file

### Basic Script Functionality

The IDA script performs the following operations:

1. Loads the `script.json` file
2. Creates proper function boundaries based on address ranges
3. Sets function names based on method information
4. Adds comments for string literals
5. Labels and comments metadata structures

```mermaid
flowchart TD
    A["Load script.json"] --> B["Process data by category"]
    
    B --> C1["Addresses"]
    B --> C2["ScriptMethod"]
    B --> C3["ScriptString"]
    B --> C4["ScriptMetadata"]
    B --> C5["ScriptMetadataMethod"]
    
    C1 --> D1["Create function boundaries"]
    C2 --> D2["Set function names"]
    C3 --> D3["Label string literals<br>Add string content as comments"]
    C4 --> D4["Label metadata structures<br>Add comments"]
    C5 --> D5["Label metadata method entries<br>Add method information as comments"]
```

Sources: [Il2CppDumper/ida.py:32-74]()

### Using IDA Pro Scripts

To use the IDA Pro integration:

1. Open the IL2CPP binary in IDA Pro
2. Run the appropriate script:
   - For basic naming: File > Script File > Select `ida.py`
   - For naming with type information: File > Script File > Select `ida_with_struct.py`
3. When prompted, select the `script.json` file
4. If using `ida_with_struct.py`, also select the `il2cpp.h` file when prompted
5. Wait for the script to complete

The `ida_with_struct.py` script additionally parses function signatures and applies them to the corresponding functions in IDA, enhancing type information.

Sources: [Il2CppDumper/ida.py:32-74](), [Il2CppDumper/ida_with_struct.py:32-85]()

## Ghidra Integration

Similar to IDA Pro, Il2CppDumper provides scripts for Ghidra:

1. `ghidra.py` - Basic integration for Ghidra
2. `ghidra_with_struct.py` - Enhanced integration with structure type information

### Ghidra Script Functionality

The Ghidra script follows a similar approach to the IDA script:

1. Loads the `script.json` file
2. Creates proper function boundaries
3. Sets function names
4. Labels string literals and adds comments
5. Labels metadata structures

```mermaid
flowchart TD
    A["User loads IL2CPP binary in Ghidra"] --> B["User runs ghidra.py script"]
    B --> C["Script requests script.json file"]
    C --> D["Script processes data categories"]
    
    D --> E1["Methods: Rename functions"]
    D --> E2["Strings: Add labels and comments"]
    D --> E3["Metadata: Add structure names"]
    D --> E4["Methods: Create function boundaries"]
    
    E1 --> F["Enhanced Ghidra database"]
    E2 --> F
    E3 --> F
    E4 --> F
```

Sources: [Il2CppDumper/ghidra.py:28-86]()

### Using Ghidra Scripts

To use the Ghidra integration:

1. Import the IL2CPP binary into a Ghidra project
2. Go to Window > Script Manager
3. Find and run the `ghidra.py` script
4. When prompted, select the `script.json` file
5. Wait for the script to complete

For WASM (WebAssembly) files, a special `ghidra_wasm.py` script is available that works in conjunction with the Ghidra WASM plugin.

Sources: [README.md:61-63](), [Il2CppDumper/ghidra.py:28-86]()

## Binary Ninja Integration

Il2CppDumper also provides integration with Binary Ninja through the `Il2CppBinaryNinja` output. The integration works similarly to the IDA and Ghidra scripts, applying names, comments, and type information to the Binary Ninja database.

## Advanced: Script Data Fields

The disassembler scripts process five main data categories from the `script.json` file:

| Field | Description |
|-------|-------------|
| ScriptMethod | IL2CPP method information (address, name, signature) |
| ScriptString | String literal information (address, value) |
| ScriptMetadata | IL2CPP metadata structures (address, name, signature) |
| ScriptMetadataMethod | Metadata method entries (address, name, method address) |
| Addresses | Array of function addresses to establish function boundaries |

These fields can be selectively processed by modifying the `processFields` list at the top of each script.

```python
processFields = [
    "ScriptMethod",
    "ScriptString",
    "ScriptMetadata",
    "ScriptMetadataMethod",
    "Addresses",
]
```

Sources: [Il2CppDumper/ida.py:4-10](), [Il2CppDumper/ghidra.py:4-10]()

## Troubleshooting

Common issues when using the disassembler integration:

1. **Incorrect base address**: If functions are not properly named, the disassembler may have loaded the binary at a different base address than Il2CppDumper assumed. Both tools need to agree on the base address for the integration to work correctly.

2. **Missing structure information**: When using the `*_with_struct.py` scripts, ensure the `il2cpp.h` file is correctly selected when prompted.

3. **Python version compatibility**: IDA Pro scripts come in both Python 2 (`ida.py`, `ida_with_struct.py`) and Python 3 (`ida_py3.py`, `ida_with_struct_py3.py`) versions. Use the appropriate script for your IDA Pro Python environment.

Sources: [Il2CppDumper/ida.py](), [Il2CppDumper/ida_py3.py]()

---

