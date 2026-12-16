<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · page 4 Advanced Analysis · fetched 2026-11-16 -->

# Advanced Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/exceptions.py](refinery/lib/exceptions.py)
- [refinery/lib/executable.py](refinery/lib/executable.py)
- [refinery/lib/inno/__init__.py](refinery/lib/inno/__init__.py)
- [refinery/lib/inno/archive.py](refinery/lib/inno/archive.py)
- [refinery/lib/inno/emulator.py](refinery/lib/inno/emulator.py)
- [refinery/lib/inno/ifps.py](refinery/lib/inno/ifps.py)
- [refinery/lib/inno/symbols.py](refinery/lib/inno/symbols.py)
- [refinery/lib/intervals.py](refinery/lib/intervals.py)
- [refinery/lib/lief.py](refinery/lib/lief.py)
- [refinery/units/formats/archive/innopwd.py](refinery/units/formats/archive/innopwd.py)
- [refinery/units/formats/archive/xtinno.py](refinery/units/formats/archive/xtinno.py)
- [refinery/units/formats/exe/vstack.py](refinery/units/formats/exe/vstack.py)
- [refinery/units/formats/ifps.py](refinery/units/formats/ifps.py)
- [refinery/units/formats/ifpsstr.py](refinery/units/formats/ifpsstr.py)
- [test/lib/test_emulator.py](test/lib/test_emulator.py)
- [test/lib/test_interval.py](test/lib/test_interval.py)
- [test/units/formats/archive/test_innopwd.py](test/units/formats/archive/test_innopwd.py)
- [test/units/formats/archive/test_xtinno.py](test/units/formats/archive/test_xtinno.py)
- [test/units/formats/exe/test_vstack.py](test/units/formats/exe/test_vstack.py)
- [test/units/formats/test_ifps.py](test/units/formats/test_ifps.py)

</details>



Advanced Analysis provides Binary Refinery's sophisticated capabilities for dynamic analysis and specialized format processing. This system combines executable emulation for runtime analysis with specialized analyzers for complex installer and archive formats.

For basic executable format processing, see [Format Processing](#3.1). For cryptographic operations that may complement emulation analysis, see [Cryptographic Operations](#3.4).

## System Architecture

**Advanced Analysis Architecture Overview**

```mermaid
graph TB
    subgraph "AdvancedAnalysis" ["Advanced Analysis Framework"]
        EmuSys["Executable Emulation"]
        SpecSys["Specialized Analyzers"]
        NetSys["Network & System Formats"]
        ScriptSys["Script & Python Analysis"]
    end
    
    subgraph "EmulationCore" ["Emulation Core"]
        vstack["vstack.py"]
        Emulator["Emulator (lib/emulator.py)"]
        VStackEmulatorMixin["VStackEmulator (vstack.py)"]
    end
    
    subgraph "Engines" ["Emulation Engines"]
        UnicornEmulator["UnicornEmulator"]
        SpeakeasyEmulator["SpeakeasyEmulator"] 
        IcicleEmulator["IcicleEmulator"]
    end
    
    subgraph "SpecializedFormats" ["Format Analyzers"]
        InnoSetup["Inno Setup Analysis"]
        NSISAnalysis["NSIS Analysis"]
        BatchPython["Batch & Python Analysis"]
    end
    
    EmuSys --> vstack
    vstack --> VStackEmulatorMixin
    VStackEmulatorMixin --> Emulator
    Emulator --> UnicornEmulator
    Emulator --> SpeakeasyEmulator
    Emulator --> IcicleEmulator
    
    SpecSys --> InnoSetup
    SpecSys --> NSISAnalysis
    ScriptSys --> BatchPython
```

Sources: [refinery/units/formats/exe/vstack.py:129-131](), [refinery/lib/emulator.py:135-138](), [refinery/lib/emulator.py:646-646](), [refinery/lib/emulator.py:752-752](), [refinery/lib/emulator.py:861-861]()

The advanced analysis system provides four main capabilities:
- **Executable Emulation**: Dynamic analysis through CPU emulation with multiple backend engines. For details, see [Executable Emulation](#4.1).
- **Inno Setup and NSIS Analysis**: Specialized analysis of installers including IFPS bytecode emulation. For details, see [Inno Setup and NSIS Analysis](#4.2).
- **Network and System Formats**: Processing of PCAPs, event logs, and system artifacts. For details, see [Network and System Formats](#4.3).
- **Batch and Python Analysis**: Emulation of Windows batch scripts and extraction of Python executables. For details, see [Batch Script and Python Analysis](#4.4).

## Executable Emulation

The executable emulation system provides dynamic analysis capabilities through multiple emulation engines. The `vstack` unit serves as the primary interface, offering CPU emulation with memory tracking and data extraction for various executable formats.

### Emulation Architecture

**Core Emulation Class Hierarchy**

```mermaid
classDiagram
    class Emulator {
        +Executable exe
        +EmuState state
        +Hook hooks
        +reset(state)
        +emulate(start, end)
        +call(function)
        +mem_read(address, size)
        +mem_write(address, data)
    }
    
    class VStackEmulator {
        +stackrange()
        +hook_api_call()
        +hook_mem_read()
        +hook_mem_write()
    }
    
    class EmuState {
        +EmuConfig cfg
        +int expected_address
        +list callstack
        +MemoryIntervalUnion memory
        +dict synthesized
        +dict visits
        +log(msg)
        +write(address, data)
    }
    
    class EmuConfig {
        +bool wait_calls
        +bool skip_calls
        +slice write_range
        +int max_visits
    }
    
    Emulator <|-- UnicornEmulator
    Emulator <|-- SpeakeasyEmulator
    Emulator <|-- IcicleEmulator
    VStackEmulator --|> Emulator
    EmuState --> EmuConfig
    VStackEmulator --> EmuState
```

Sources: [refinery/lib/emulator.py:135-145](), [refinery/units/formats/exe/vstack.py:72-91](), [refinery/units/formats/exe/vstack.py:129-131](), [refinery/units/formats/exe/vstack.py:36-69]()

### Emulation Engines

The system supports multiple backend engines through the `Engine` enumeration:

| Engine | Implementation | Capabilities |
|--------|---------------|-------------|
| `unicorn` | `UnicornEmulator` | General-purpose CPU emulation using the Unicorn engine [refinery/lib/emulator.py:646-750](). |
| `speakeasy` | `SpeakeasyEmulator` | Windows kernel and user-mode API emulation via Speakeasy [refinery/lib/emulator.py:861-1000](). |
| `icicle` | `IcicleEmulator` | High-performance emulation using the Icicle engine [refinery/lib/emulator.py:752-859](). |

Sources: [refinery/units/formats/exe/vstack.py:32-32](), [refinery/lib/emulator.py:646-1000]()

### Hook System and Memory Tracking

The emulation framework uses a `Hook` system to intercept execution events [refinery/lib/emulator.py:115-133](). Memory writes and modifications are tracked using the `MemoryIntervalUnion` class, which manages disjoint memory regions and their contents [refinery/lib/intervals.py:211-233]().

Sources: [refinery/lib/emulator.py:115-133](), [refinery/lib/intervals.py:211-233](), [refinery/units/formats/exe/vstack.py:87-87]()

## Inno Setup Analysis System

Binary Refinery provides comprehensive analysis capabilities for Inno Setup installers through a specialized emulation system that understands the IFPS (Inno Pascal Script) bytecode format.

### Architecture Overview

```mermaid
graph TB
    subgraph "Inno Components"
        ARC["InnoArchive (lib/inno/archive.py)"]
        IFP["IFPSFile (lib/inno/ifps.py)"]
        EMU["InnoSetupEmulator (lib/inno/emulator.py)"]
    end
    
    subgraph "Analysis Units"
        EXT["xtinno"]
        PWD["innopwd"]
        DIS["ifps"]
    end
    
    ARC --> IFP
    IFP --> EMU
    
    ARC --> EXT
    EMU --> PWD
    IFP --> DIS
```

Sources: [refinery/lib/inno/archive.py:29-31](), [refinery/lib/inno/emulator.py:47-68](), [refinery/units/formats/archive/xtinno.py:4-9](), [refinery/units/formats/archive/innopwd.py:3-13]()

### IFPS Emulation Engine

The `InnoSetupEmulator` provides a complete runtime environment for executing Inno Setup scripts. It manages `Variable` instances that represent Pascal script data types [refinery/lib/inno/emulator.py:101-210]().

- **`IFPSFile`**: Handles parsing and disassembly of compiled Pascal scripts [refinery/lib/inno/ifps.py:7-27]().
- **`Variable[T]`**: Represents global or stack variables, handling complex types like `TRecord` and `TArray` [refinery/lib/inno/emulator.py:101-238]().
- **`innopwd`**: Recovers installer passwords by emulating the setup process and monitoring for `NewPassword` events [refinery/units/formats/archive/innopwd.py:16-70]().

Sources: [refinery/lib/inno/emulator.py:6-7](), [refinery/lib/inno/ifps.py:1-4](), [refinery/units/formats/archive/innopwd.py:16-70]()

## Network and System Formats

This subsystem processes various forensic and network artifacts. It includes units for:
- **PCAP Processing**: Extraction of HTTP streams from network captures.
- **System Artifacts**: Parsing of Windows Event Logs (`evtx`), Registry hives (`winreg`), and Shortcut files (`lnk`).
- **Binary Formats**: Handling of ASN.1, Java Class files, and PHP serialization.

For details, see [Network and System Formats](#4.3).

## Batch and Python Analysis

This system focuses on script-based threats and packed Python applications:
- **Batch Emulation**: The `bat` unit implements a full lexer and parser to emulate complex Windows batch scripts.
- **Python Extraction**: The `xtpyi` unit extracts scripts from PyInstaller executables.
- **Bytecode Analysis**: Units like `pym` and `pyc` handle Python marshal data and bytecode disassembly.

For details, see [Batch Script and Python Analysis](#4.4).

## Miscellaneous Analysis Units

Additional specialized units provide capabilities for:
- **Key Detection**: `autoxor` and `xkey` for automated cryptographic key discovery.
- **Format Identification**: Integration with `magic` and MIME detection.
- **Platform Analysis**: Metadata extraction for MachO (`machometa`) and ELF (`elfslice`) files.

For details, see [Miscellaneous Analysis Units](#4.5).

---

