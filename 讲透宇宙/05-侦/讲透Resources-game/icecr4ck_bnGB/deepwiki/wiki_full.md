# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [plugin.json](plugin.json)

</details>



bnGB is a Binary Ninja plugin that equips the disassembler with a Game Boy ROM loader and a complete architecture implementation for the Sharp LR35902 8-bit CPU. The plugin enables security analysts and reverse engineers to load raw Game Boy ROM images, map standard hardware memory regions, parse cartridge header metadata, and fully disassemble instruction streams adhering to the LR35902 instruction set.

For instructions on setting up the environment, system dependencies, and parsing the manifest fields, see [Installation and Plugin Manifest](#1.1). For details on how the extension hooks into Binary Ninja at startup, see [Plugin Registration and Entry Point](#1.2).

Sources: [plugin.json:1-21](), [README.md:1-55]()

## Plugin Components and Architecture

The bnGB codebase bridges Binary Ninja's core APIs with Game Boy hardware specifics through two primary classes: `GB` (representing the Sharp LR35902 architecture) and `GBView` (representing the Game Boy ROM binary view and memory layout). These components are imported and registered during plugin loading via the package entry point [__init__.py:1-5]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Plugin Entry Point"] --> B["Architecture Registration"]
      A --> C["Binary View Registration"]
    end
    subgraph "Code Entity Space"
      D["__init__.py"] --> E["GB.register()"]
      D --> F["GBView.register()"]
      E --> G["gb.py:GB"]
      F --> H["gbview.py:GBView"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: Mapping natural language concepts to code entities for plugin initialization.*

Sources: [__init__.py:1-5](), [plugin.json:1-7]()

## System Overview Diagram

```mermaid
graph TD
    subgraph "bnGBSystem"
        Init["__init__.py"] --> Arch["gb.py:GB"]
        Init --> View["gbview.py:GBView"]
        Arch --> Opcodes["opcodes_fetcher.py"]
    end
```
*Figure 2: High-level component relationship within the bnGB plugin structure.*

Sources: [__init__.py:1-5](), [plugin.json:1-7]()

---

# Page: Installation and Plugin Manifest

# Installation and Plugin Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



This page details the installation procedures, Binary Ninja version compatibility requirements, and the structural fields of the `plugin.json` manifest that configure `bnGB` as both a processor architecture and a binary view loader plugin.

Sources: [plugin.json:1-21](), [README.md:1-55]()

## Installation Procedure

The plugin is designed to be placed directly inside Binary Ninja's user plugins directory. Installation is performed via Git clone into the target plugins folder.

```bash
git clone https://github.com/icecr4ck/bnGB.git
```

```mermaid
graph TD
    User["UserTerminal"] -->|Executes| GitCommand["git clone https://github.com/icecr4ck/bnGB.git"]
    GitCommand -->|Populates| PluginDir["BinaryNinjaPluginsDirectory/bnGB"]
    PluginDir -->|Contains| ManifestFile["plugin.json"]
    PluginDir -->|Contains| InitScript["__init__.py"]

    style User fill:none,stroke:none
    style GitCommand fill:none,stroke:none
    style PluginDir fill:none,stroke:none
    style ManifestFile fill:none,stroke:none
    style InitScript fill:none,stroke:none
```
*Figure 1: Natural Language Space to Code Entity Space mapping for plugin deployment.*

Sources: [README.md:33-38]()

## Binary Ninja Version Requirements

Binary Ninja validates plugins against build requirements defined in the manifest and runtime environment. The plugin targets Python 3 and enforces a minimum build version.

| Requirement | Specification | Source Reference |
|-------------|---------------|------------------|
| API Support | `python3` | [plugin.json:5]() |
| Minimum Binary Ninja Build | `1200` | [plugin.json:20]() |
| Tested Release | `1.2.1921` | [README.md:44]() |
| Supported Operating Systems | `Darwin`, `Linux`, `Windows` | [plugin.json:12]() |

Sources: [plugin.json:5](), [plugin.json:12](), [plugin.json:20](), [README.md:42-44]()

## Plugin Manifest (`plugin.json`) Fields

The `plugin.json` file resides at the root of the repository and declares metadata used by Binary Ninja's plugin manager to register capabilities, set licensing information, and verify compatibility.

```mermaid
graph TD
    PluginJson["plugin.json"] --> MetadataVer["pluginmetadataversion: 2"]
    PluginJson --> Identifiers["name & version & author"]
    PluginJson --> Capabilities["type: architecture, binaryview"]
    PluginJson --> Runtime["api: python3"]
    PluginJson --> Constraints["minimumbinaryninjaversion: 1200"]

    style PluginJson fill:none,stroke:none
    style MetadataVer fill:none,stroke:none
    style Identifiers fill:none,stroke:none
    style Capabilities fill:none,stroke:none
    style Runtime fill:none,stroke:none
    style Constraints fill:none,stroke:none
```
*Figure 2: Structure of plugin.json fields mapped to Binary Ninja core registration hooks.*

### Field Breakdown

* `pluginmetadataversion`: Specifies the schema version of the plugin manifest (`2`). See [plugin.json:2]().
* `name`: Human-readable identifier (`"Game Boy Loader and Architecture Plugin"`). See [plugin.json:3]().
* `type`: Array declaring the Binary Ninja core components implemented by the plugin. It registers both `"architecture"` (for Sharp LR35902 disassembly) and `"binaryview"` (for ROM loading). See [plugin.json:4]().
* `api`: Restricted execution runtime environment (`["python3"]`). See [plugin.json:5]().
* `description` / `longdescription`: Short and expanded text summaries of plugin functionality. See [plugin.json:6-7]().
* `license`: Contains the license name (`"MIT"`) and full copyright text covering terms of distribution and usage. See [plugin.json:8-11]().
* `platforms`: Operating system targets supported by the repository (`["Darwin", "Linux", "Windows"]`). See [plugin.json:12]().
* `version`: Semantic version string of the plugin package (`"1.0.1"`). See [plugin.json:18]().
* `author`: Author identity and GitHub handle (`"Hugo Porcher (@icecr4ck)"`). See [plugin.json:19]().
* `minimumbinaryninjaversion`: Integer value (`1200`) checked by the Binary Ninja core loader to prevent loading on incompatible older builds. See [plugin.json:20]().

Sources: [plugin.json:1-21]()

---

# Page: Plugin Registration and Entry Point

# Plugin Registration and Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)

</details>



## Purpose and Scope

This page details the initialization and registration mechanism of the `bnGB` plugin. When Binary Ninja loads the plugin, it executes the root initialization script `__init__.py`. This script is responsible for importing the core architecture class (`GB`) and the binary view loader class (`GBView`), and subsequently registering them with the Binary Ninja core API at import time.

Sources: [`__init__.py:1-6`]()

---

## Initialization Sequence and Execution Flow

The plugin entry point is intentionally lightweight, serving purely as a bridge between the Binary Ninja plugin host and the internal components of `bnGB`. 

1. **Imports**: The module imports `GB` from `[__init__.py:1]()` (`.gb`) and `GBView` from `[__init__.py:2]()` (`.gbview`).
2. **Registration**: 
   - `GB.register()` is invoked on `[__init__.py:4]()` to register the Sharp LR35902 architecture with Binary Ninja.
   - `GBView.register()` is invoked on `[__init__.py:5]()` to register the Game Boy ROM binary view loader.

### Component Registration Architecture

The following diagram bridges natural language concepts of the plugin loader with the exact code entities invoked during startup.

```mermaid
graph TD
    BN["BinaryNinjaHost"] --> Init["__init__.py"]
    Init --> ImportGB["Import GB class from .gb"]
    Init --> ImportGBV["Import GBView class from .gbview"]
    ImportGB --> RegGB["GB.register()"]
    ImportGBV --> RegGBV["GBView.register()"]
    RegGB --> ArchReg["Register LR35902 Architecture"]
    RegGBV --> ViewReg["Register GB ROM BinaryView"]

    sub:CodeEntities["Code Entity Space"]
    Init -.-> __init__[ "__init__.py:1-6" ]
    RegGB -.-> gbReg[ "GB.register():__init__.py:4" ]
    RegGBV -.-> viewReg[ "GBView.register():__init__.py:5" ]
```
Sources: [`__init__.py:1-6`]()

---

## Registration Sequence Diagram

The following sequence details the chronological order of execution when Binary Ninja processes the plugin directory:

```mermaid
sequenceDiagram
    participant BN as BinaryNinja Core
    participant Init as __init__.py
    participant GB as GB (gb.py)
    participant GBV as GBView (gbview.py)

    BN->>Init: Load plugin module
    Init->>GB: from .gb import GB
    Init->>GBV: from .gbview import GBView
    Init->>GB: GB.register()
    Note over GB: Registers Sharp LR35902 architecture
    Init->>GBV: GBView.register()
    Note over GBV: Registers GB ROM BinaryView
```
Sources: [`__init__.py:1-6`]()

---

# Page: Architecture Plugin (GB)

# Architecture Plugin (GB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gb.py](gb.py)

</details>



The `GB` architecture plugin implements the Sharp LR35902 CPU architecture used in the Game Boy. It inherits from Binary Ninja's `Architecture` base class and provides core functionality for register definitions, flag management, instruction decoding, control flow graph construction, and disassembly text rendering within `gb.py`.

Sources: `gb.py:6-31`

---

## Architecture Overview & Sub-Components

```mermaid
graph TD
    A["GBArchitecturePlugin"] --> B["RegistersAndFlags"]
    A --> C["InstructionDecodingAndControlFlow"]
    A --> D["DisassemblyTextRendering"]
    B --> E["gb.py:GB"]
    C --> F["gb.py:decode_instruction"]
    C --> G["gb.py:perform_get_instruction_info"]
    D --> H["gb.py:perform_get_instruction_text"]
    D --> I["gb.py:get_token"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `gb.py:10-159`

---

## 2.1. Registers, Flags and Architecture Properties

The `GB` class defines the LR35902 register set, stack pointer, and processor flags. Properties such as `address_size`, `default_int_size`, and `max_instr_length` configure how Binary Ninja interacts with the architecture. Flag roles map CPU flags (`z`, `n`, `h`, `c`) to Binary Ninja standard flag roles, enabling analysis engines to understand arithmetic side effects.

For details, see [Registers, Flags and Architecture Properties](#2.1).

Sources: `gb.py:10-45`

---

## 2.2. Instruction Decoding and Control Flow

Instruction decoding is handled via `decode_instruction`, which reads opcode definitions fetched from the external opcode data tables. The `perform_get_instruction_info` method analyzes decoded instructions—specifically jumps (`JP`), relative branches (`JR`), subroutine calls (`CALL`), and returns (`RET`)—to populate Binary Ninja's control flow graph with appropriate branch types and targets.

For details, see [Instruction Decoding and Control Flow](#2.2).

Sources: `gb.py:52-111`

---

## 2.3. Disassembly Text Rendering

Disassembly rendering translates binary opcodes into human-readable text tokens. The `perform_get_instruction_text` method orchestrates token generation, while `get_token` handles specialized formatting for immediate values, memory addresses, registers, and symbol references (such as function call targets).

For details, see [Disassembly Text Rendering](#2.3).

Sources: `gb.py:113-156`

---

## Control Flow & Decoding Flow

```mermaid
graph TD
    subgraph "DataPipelineAndDecoding"
    J["ROMData"] --> K["gb.py:decode_instruction"]
    K --> L["gb.py:opcodes"]
    end
    subgraph "AnalysisAndRendering"
    K --> M["gb.py:perform_get_instruction_info"]
    K --> N["gb.py:perform_get_instruction_text"]
    N --> O["gb.py:get_token"]
    end

    style J fill:#fff,stroke:#333,stroke-width:1px
    style K fill:#fff,stroke:#333,stroke-width:1px
    style L fill:#fff,stroke:#333,stroke-width:1px
    style M fill:#fff,stroke:#333,stroke-width:1px
    style N fill:#fff,stroke:#333,stroke-width:1px
    style O fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `gb.py:4-156`

---

# Page: Registers, Flags and Architecture Properties

# Registers, Flags and Architecture Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gb.py](gb.py)

</details>



## Purpose and Scope

This section documents the foundational architecture properties, register definitions, flag roles, and flag write types implemented by the Sharp LR35902 (Game Boy) architecture plugin (`GB`) in `gb.py`. These definitions configure Binary Ninja's core engine to correctly understand data sizes, stack management, register naming, and processor status flags for the Game Boy platform.

Sources: `[gb.py:1-46]()`

---

## Architecture Properties and Constants

The `GB` class defines several core class-level properties inherited from Binary Ninja's `Architecture` base class. These properties govern instruction length constraints, pointer widths, and stack handling.

| Property | Value | Code Entity | Description |
| : బయ | :--- | :--- | :--- |
| `name` | `"GB"` | `GB.name` | Unique architecture identifier within Binary Ninja |
| `address_size` | `2` | `GB.address_size` | Byte width of memory addresses (16-bit pointers) |
| `default_int_size` | `1` | `GB.default_int_size` | Default integer/operand size in bytes (8-bit) |
| `max_instr_length` | `3` | `GB.max_instr_length` | Maximum encoded instruction length in bytes |
| `stack_pointer` | `'sp'` | `GB.stack_pointer` | Register designated as the hardware stack pointer |

Sources: `[gb.py:10-14]`, `[gb.py:32]()`

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Boy Architecture Properties"] --> B["Address Size (16-bit)"]
        A --> C["Default Integer Size (8-bit)"]
        A --> D["Maximum Instruction Length (3 bytes)"]
        A --> E["Stack Pointer Register"]
    end

    subgraph "Code Entity Space"
        B --> F["GB.address_size = 2"]
        C --> G["GB.default_int_size = 1"]
        D --> H["GB.max_instr_length = 3"]
        E --> I["GB.stack_pointer = 'sp'"]
    end
```

Sources: `[gb.py:10-14]`, `[gb.py:32]()`

---

## Register Set (`regs`)

The Sharp LR35902 features an 8-bit accumulator and working register set that can also be paired into 16-bit registers. The `GB` class defines these registers in the `regs` dictionary using `RegisterInfo` objects, specifying each register's name and size in bytes.

### 8-bit Registers
* **`a`**: Accumulator (`[gb.py:16]()`)
* **`b`, `c`, `d`, `e`, `h`, `l`**: General-purpose working registers (`[gb.py:17-23]()`)
* **`f`**: Flag register (`[gb.py:21]()`)

### 16-bit Registers and Pairs
* **`af`**: Accumulator and flags pair (`[gb.py:24]()`)
* **`bc`, `de`, `hl`**: 16-bit general-purpose data/address pointer pairs (`[gb.py:25-28]()`)
* **`cb`**: Auxiliary decoding/prefix identifier (`[gb.py:26]()`)
* **`sp`**: Stack Pointer (`[gb.py:29]()`)
* **`pc`**: Program Counter (`[gb.py:30]()`)

```mermaid
graph TD
    subgraph "Natural Language Space"
        RN["Register Definitions"] --> R8["8-bit Registers (a, b, c, d, e, f, h, l)"]
        RN --> R16["16-bit Register Pairs (af, bc, cb, de, hl, sp, pc)"]
    end

    subgraph "Code Entity Space"
        R8 --> EI["GB.regs = { 'a': RegisterInfo('a', 1), ... }"]
        R16 --> SI["GB.regs = { 'af': RegisterInfo('af', 2), ... }"]
    end
```

Sources: `[gb.py:15-31]()`

---

## Flags and Flag Roles

The Game Boy CPU maintains four status flags in the lower nibble of the `f` register. The `GB` architecture mapping exposes these flags to Binary Ninja's analysis engine, associating each hardware flag with a corresponding `FlagRole` enum.

* **`z`**: Zero Flag, mapped to `FlagRole.ZeroFlagRole` (`[gb.py:33]`, `[gb.py:36]()`)
* **`n`**: Subtract / Negative Flag, mapped to `FlagRole.NegativeSignFlagRole` (`[gb.py:33]`, `[gb.py:37]()`)
* **`h`**: Half Carry Flag, mapped to `FlagRole.HalfCarryFlagRole` (`[gb.py:33]`, `[gb.py:38]()`)
* **`c`**: Carry Flag, mapped to `FlagRole.CarryFlagRole` (`[gb.py:33]`, `[gb.py:39]()`)

Sources: `[gb.py:33]`, `[gb.py:35-40]()`

---

## Flag Write Types

Instructions modify status flags in specific patterns. The architecture defines three classification categories under `flag_write_types` and maps them to the specific subset of flags they affect via `flags_written_by_flag_write_type`.

* **`"*"`**: Modifies all four flags (`["c", "z", "h", "n"]`) (`[gb.py:34]`, `[gb.py:42]()`)
* **`"czn"`**: Modifies carry, zero, and negative flags (`["c", "z", "n"]`) (`[gb.py:34]`, `[gb.py:43]()`)
* **`"zn"`**: Modifies zero and negative flags (`["z", "n"]`) (`[gb.py:34]`, `[gb.py:44]()`)

```mermaid
graph TD
    subgraph "Natural Language Space"
        FT["Flag Write Classifications"] --> F1["All Flags (* icon)"]
        FT --> F2["Carry, Zero, Negative (czn)"]
        FT --> F3["Zero, Negative (zn)"]
    end

    subgraph "Code Entity Space"
        F1 --> C1["GB.flags_written_by_flag_write_type['*']"]
        F2 --> C2["GB.flags_written_by_flag_write_type['czn']"]
        F3 --> C3["GB.flags_written_by_flag_write_type['zn']"]
    end
```

Sources: `[gb.py:34]`, `[gb.py:41-45]()`

---

## Operand Decoding Helper

To validate whether an operand string corresponds to a known register within the architecture definition, `GB` provides the `decode_operand` method, which checks membership against `self.regs.keys()` (`[gb.py:47-50]()`).

Sources: `[gb.py:47-50]()`

---

# Page: Instruction Decoding and Control Flow

# Instruction Decoding and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gb.py](gb.py)

</details>



## Purpose and Scope
This page covers section 2.2 of the `bnGB` wiki, detailing instruction decoding, immediate value extraction, and control flow analysis for the Sharp LR35902 architecture plugin implemented in `gb.py`. It describes how byte streams are parsed into opcodes, how immediates and relative offsets are processed, and how Binary Ninja's `InstructionInfo` object is populated for control flow instructions (`JR`, `JP`, `RET`, and `CALL`).

---

## 1. Instruction Decoding (`decode_instruction`)

The `GB` architecture class parses raw byte streams via `decode_instruction(self, data, addr)` [gb.py:52-74](). This method fetches the first byte as the opcode, looks up metadata from the `opcodes` dictionary [gb.py:4-4, gb.py:57](), extracts instruction length and operand definitions, and unpacks immediate values based on instruction length.

```
+-----------------------------------------------------------------+
|                        GB.decode_instruction                    |
+-----------------------------------------------------------------+
  Input: data (bytes), addr (int)
    │
    ├─► Read opcode = data[0] [gb.py:55]()
    ├─► Lookup info = opcodes[hex(opcode)] [gb.py:57]()
    │     ├── mnemonic [gb.py:60]()
    │     ├── length [gb.py:61]()
    │     ├── operands [gb.py:63-66]()
    │     └── flags [gb.py:67]()
    │
    ├─► Extract Immediate Value [gb.py:68-73]()
    │     ├── length == 2: value = data[1] (8-bit)
    │     └── length == 3: value = struct.unpack('<H', data[1:3])[0] (16-bit)
    │
    └─► Return: instr, length, operands, flags, value [gb.py:74]()
```

### Code Entity Mapping
- `gb.py:GB.decode_instruction()`: Core decoding method that maps raw bytes to opcode metadata.
- `gb.py:GB.decode_operand()`: Helper method to validate register operands [gb.py:47-50]().

Sources: `gb.py:4-74`

---

## 2. Immediate and Relative Offset Extraction

For instructions involving immediate arguments or relative offsets, `decode_instruction` and `perform_get_instruction_info` handle data unpacking:
- **8-bit Immediates/Offsets (`d8`, `r8`, `a8`)**: Extracted from `data[1]`. Relative branch offsets (`r8`) are treated as signed 8-bit integers (`arg < 128 else (256-arg) * (-1)`) [gb.py:84-85]().
- **16-bit Immediates/Addresses (`d16`, `a16`)**: Unpacked using little-endian format via `struct.unpack('<H', data[1:3])[0]` [gb.py:71]().

Sources: `gb.py:52-111`

---

## 3. Control Flow Analysis (`perform_get_instruction_info`)

Control flow analysis is implemented in `perform_get_instruction_info(self, data, addr)` [gb.py:76-111](). It delegates decoding to `decode_instruction` and populates an `InstructionInfo` instance with branch types and targets for `JR`, `JP`, `RET`, and `CALL`.

```
+-------------------------------------------------------------------------+
|                    GB.perform_get_instruction_info                      |
+-------------------------------------------------------------------------+
  Input: data (bytes), addr (int)
    │
    ├─► Call decode_instruction(data, addr) [gb.py:77]()
    │
    ├─► Branch on instr [gb.py:83-110]()
    │     ├── 'JR' [gb.py:83-93]()
    │     │     ├── Conditional (0x28, 0x38, 0x20, 0x30): True/False branches
    │     │     └── Unconditional: UnconditionalBranch to addr + 2 + dest
    │     ├── 'JP' [gb.py:94-106]()
    │     │     ├── 0xe9 (JP HL): UnconditionalBranch to 0xdead
    │     │     ├── Conditional (0xca, 0xda, 0xc2, 0xd2): True/False branches
    │     │     └── Unconditional: UnconditionalBranch to arg
    │     ├── 'RET' [gb.py:107-108]()
    │     │     └── BranchType.FunctionReturn
    │     └── 'CALL' [gb.py:109-110]()
    │           └── BranchType.CallDestination to 16-bit target
    │
    └─► Return: InstructionInfo result [gb.py:111]()
```

### Branch Analysis Details

| Instruction Mnemonic | Opcode Examples | Branch Type(s) Added | Target Calculation |
| :--- | :--- | :--- | :--- |
| **JR** | `0x18` (Unconditional) | `BranchType.UnconditionalBranch` [gb.py:93]() | `addr + 2 + dest` [gb.py:93]() |
| **JR** | `0x28` (`Z`), `0x38` (`C`) | `BranchType.TrueBranch`, `BranchType.FalseBranch` [gb.py:87-88]() | True: `addr + 2 + dest`, False: `addr + 2` [gb.py:87-88]() |
| **JR** | `0x20` (`NZ`), `0x30` (`NC`) | `BranchType.TrueBranch`, `BranchType.FalseBranch` [gb.py:90-91]() | True: `addr + 2`, False: `addr + 2 + dest` [gb.py:90-91]() |
| **JP** | `0xc3` (Absolute) | `BranchType.UnconditionalBranch` [gb.py:106]() | `arg` (16-bit immediate) [gb.py:98, 106]() |
| **JP** | `0xe9` (`JP HL`) | `BranchType.UnconditionalBranch` [gb.py:96]() | `0xdead` (stub target) [gb.py:96]() |
| **JP** | `0xca` (`Z`), `0xda` (`C`) | `BranchType.TrueBranch`, `BranchType.FalseBranch` [gb.py:99-101]() | True: `arg`, False: `addr + 3` [gb.py:99-101]() |
| **RET** | `0xc9`, etc. | `BranchType.FunctionReturn` [gb.py:108]() | N/A (stack pop) |
| **CALL** | `0xcd` | `BranchType.CallDestination` [gb.py:110]() | 16-bit immediate (`arg`) [gb.py:110]() |

Sources: `gb.py:76-111`

---

# Page: Disassembly Text Rendering

# Disassembly Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gb.py](gb.py)

</details>



This page details section 2.3 of the `bnGB` architecture plugin (`GB`), covering disassembly text rendering, token generation via `get_token` and `perform_get_instruction_text`, and operand formatting rules [gb.py:113-156]().

---

## Purpose and Scope

The `GB` class implements Binary Ninja's architecture rendering hooks to transform raw ROM byte streams into structured, human-readable LR35902 assembly listings [gb.py:10-11, 113-156](). Text rendering bridges raw instruction decoding (`decode_instruction`) and Binary Ninja's UI token stream (`InstructionTextToken`), handling operand formatting, immediate values, memory addresses, and symbol annotations [gb.py:52-74, 113-140, 142-156]().

Sources: `gb.py`

---

## Instruction Text Rendering Pipeline (`perform_get_instruction_text`)

When Binary Ninja renders a disassembly line, it invokes `perform_get_instruction_text(data, addr)` on the `GB` architecture instance [gb.py:142-156](). 

The rendering sequence proceeds as follows:
1. **Instruction Decoding**: Calls `decode_instruction(data, addr)` to retrieve the mnemonic, instruction length, operand list, flags, and raw value [gb.py:52-74, 143](). If the opcode is invalid, `None` is returned [gb.py:146-147]().
2. **Mnemonic Tokenization**: Appends an `InstructionTextTokenType.InstructionToken` containing the lowercase mnemonic [gb.py:148]().
3. **Operand Padding and Formatting**: If operands exist, an `InstructionTextTokenType.OperandSeparatorToken` is added with dynamic padding whitespace (calculated to maintain column alignment based on mnemonic length) [gb.py:149-150]().
4. **Operand Tokenization**: Iterates through the operands list, calling `get_token(instr, operand, data)` for each, separated by an `OperandSeparatorToken` (`, `) when multiple operands are present [gb.py:151-154]().

```mermaid
graph TD
    A["perform_get_instruction_text"] --> B["decode_instruction"]
    B --> C["InstructionToken"]
    A --> D["OperandSeparatorToken"]
    A --> E["get_token"]
    E --> F["InstructionTextToken"]
    
    sub: "Code Entity Space"
    class A gb.py:142-156
    class B gb.py:52-74
    class E gb.py:113-140
    class F binaryninja.function:7
```
*Figure 1: Disassembly Text Rendering Data Flow mapping natural rendering steps to internal architecture methods.*

Sources: `gb.py:52-156`, `binaryninja.function:7`

---

## Operand Token Generation Rules (`get_token`)

Operand formatting is governed by `get_token(mnemonic, operand, data)`, which inspects operand strings using regular expressions to determine their semantic type and assign appropriate `InstructionTextTokenType` categories [gb.py:113-140]().

| Operand Pattern | Regex Match | Token Type Generated | Formatting Rule / Output Example |
| :--- | :--- | :--- | :--- |
| **8-bit Immediate / Offset** (`d8`, `r8`, `a8`) | `re.search(r'(d|r|a)8', operand)` | `IntegerToken` or `PossibleAddressToken` | If `(a8)`, formatted as `0xff%.2x` with address value `value|0xff00`; otherwise `0x%.2x` [gb.py:114-121]() |
| **16-bit Immediate** (`d16`, `a16`) | `re.search(r'(d|r|a)16', operand)` | `DataSymbolToken`, `PossibleAddressToken`, or `IntegerToken` | If mnemonic is `CALL`, generates a data symbol token (`sub_%x`); if `(a16)`, a possible address token (`0x%.4x`); otherwise an integer token [gb.py:122-132]() |
| **Registers** (`A`, `B`, `C`, `D`, `E`, `F`, `H`, `L`, `SP`, `PC`) | `re.search(r'A|B|C|D|E|F|H|L|(SP)|(PC)', operand)` | `RegisterToken` | Lowercase register representation [gb.py:133-139]() |

```mermaid
graph TD
    Start["get_token(mnemonic,operand,data)"] --> Check8["re.search(d8|r8|a8)"]
    Check8 -->|Match| Match8["re.match((a8))"]
    Match8 -->|Yes| TokA8["PossibleAddressToken (0xffXX)"]
    Match8 -->|No| TokD8["IntegerToken/PossibleAddressToken (0xXX)"]
    
    Start --> Check16["re.search(d16|r16|a16)"]
    Check16 -->|Match| CheckCall{"mnemonic == 'CALL'"}
    CheckCall -->|Yes| TokCall["DataSymbolToken (sub_XXXX)"]
    CheckCall -->|No| TokD16["PossibleAddressToken/IntegerToken (0xXXXX)"]
    
    Start --> CheckReg["re.search(Registers)"]
    CheckReg -->|Match| TokReg["RegisterToken"]

    sub: "Code Entity Space"
    class Start gb.py:113-140
    class Check8 gb.py:114
    class Check16 gb.py:122
    class CheckReg gb.py:133
    class TokA8 gb.py:119
    class TokD8 gb.py:117
    class TokCall gb.py:126
    class TokReg gb.py:135
```
*Figure 2: Operand Type Classification and Token Selection Mapping inside `get_token`.*

Sources: `gb.py:113-140`

---

# Page: Opcode Data Pipeline

# Opcode Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opcodes.json](opcodes.json)
- [opcodes_fetcher.py](opcodes_fetcher.py)

</details>



## Purpose and Scope

The Opcode Data Pipeline is responsible for storing, locating, and loading the instruction set architecture definitions for the Sharp LR35902 processor implemented by the `bnGB` Binary Ninja plugin. Rather than hardcoding instruction tables within the architecture logic, instruction metadata—including mnemonics, instruction lengths, execution cycles, flag mutations, and operands—is decoupled and maintained in a static JSON data file. 

This parent page provides a high-level overview of how opcode data is organized on disk and loaded into memory for the architecture module. For deep technical details, refer to the child pages:
- [opcodes.json Format](#3.1)
- [opcodes_fetcher Loader](#3.2)

---

## Pipeline Architecture Overview

The opcode data pipeline bridges static storage assets with runtime architecture consumers. The system reads structured JSON data from `opcodes.json`, processes file path resolution and JSON parsing via `opcodes_fetcher.py`, and exposes the resulting dictionary to consumers like `gb.py`.

```mermaid
graph TD
  File["opcodes.json"] -->|Read binary stream| Fetcher["opcodes_fetcher.py"]
  Fetcher -->|Resolve path using resolve()| PathUtil["os.path.dirname"]
  PathUtil -->|Parse contents via json.loads()| DataDict["opcodes dict"]
  DataDict -->|Expose unprefixed table| GBModule["gb.py"]
```
Sources: [opcodes_fetcher.py:1-13](), [opcodes.json:1-16]()

---

## 3.1 opcodes.json Format

The underlying instruction database is stored in `opcodes.json`. This file organizes instructions into major categories, notably `"unprefixed"` and cb-prefixed instruction tables [opcodes_fetcher.py:12](), [opcodes.json:1-3](). Each opcode entry is mapped by its hexadecimal opcode identifier and provides complete metadata describing its disassembly and execution attributes.

For detailed documentation on the exact JSON schema, field definitions (such as `mnemonic`, `length`, `cycles`, `flags`, `addr`, `operand1`, and `operand2`), and flag encoding conventions, see [opcodes.json Format](#3.1).

```mermaid
graph TD
  Root["opcodes.json Root"] --> Unprefixed["unprefixed table"]
  Unprefixed --> OpCode["0x1 entry"]
  OpCode --> F1["mnemonic: LD"]
  OpCode --> F2["length: 3"]
  OpCode --> F3["cycles: [12]"]
  OpCode --> F4["flags: [- - - -]"]
  OpCode --> F5["operand1: BC"]
  OpCode --> F6["operand2: d16"]
```
Sources: [opcodes.json:1-32]()

---

## 3.2 opcodes_fetcher Loader

The `opcodes_fetcher.py` module acts as the ingestion mechanism for the instruction database. It determines its runtime directory context using `os.path.dirname(os.path.realpath(__file__))` [opcodes_fetcher.py:5-8](), constructs an absolute path to `opcodes.json` via `resolve()` [opcodes_fetcher.py:5-11](), and parses the raw byte stream into Python dictionaries using `json.loads()` [opcodes_fetcher.py:11-12]().

For detailed coverage of path resolution edge cases, file handle management, and how the unprefixed opcode table is exposed to `gb.py`, see [opcodes_fetcher Loader](#3.2).

Sources: [opcodes_fetcher.py:1-13]()

---

# Page: opcodes.json Format

# 3.1 opcodes.json Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opcodes.json](opcodes.json)

</details>



## Purpose and Scope
This section details the structure and schema of `opcodes.json`, which serves as the core instruction definition database for the Sharp LR35902 architecture plugin in `bnGB`. The file provides comprehensive metadata for both unprefixed and CB-prefixed instruction sets, including mnemonics, instruction lengths, cycle timings, flag modification behaviors, and operand configurations required by the decoding and rendering pipelines [opcodes.json:1-363]().

Sources: `opcodes.json:1-363`

---

## Root Structure and Categories
The `opcodes.json` database is organized into primary instruction categories at the root level, separating standard opcodes from extended CB-prefixed opcodes. Each entry is keyed by its hexadecimal opcode value (e.g., `"0x0"`, `"0x1"`, `"0x10"`) [opcodes.json:2-261]().

```json
{
  "unprefixed": {
    "0x0": {
      "mnemonic": "NOP",
      "length": 1,
      "cycles": [4],
      "flags": ["-", "-", "-", "-"],
      "addr": "0x0"
    },
    ...
  }
}
```

Sources: `opcodes.json:1-16`

---

## Instruction Object Schema
Each opcode entry in the table is an object containing standardized fields that describe the instruction's syntax, execution cost, and side effects.

| Field Name | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `mnemonic` | `string` | The assembly instruction mnemonic. | `"LD"`, `"INC"`, `"NOP"` [opcodes.json:4-18]() |
| `length` | `integer` | Total size of the instruction in bytes (including prefix and immediates). | `1`, `2`, `3` [opcodes.json:5-19]() |
| `cycles` | `array[integer]` | Execution cycle counts (handles conditional branching variations). | `[4]`, `[12]`, `[20]` [opcodes.json:6-21]() |
| `flags` | `array[string]` | Status flag modifications (`Z`, `N`, `H`, `C`, `-`, `0`, `1`). | `["Z", "0", "H", "-"]` [opcodes.json:9-14]() |
| `addr` | `string` | Hex string representing the opcode index/identifier. | `"0x0"`, `"0x1"` [opcodes.json:15-29]() |
| `operand1` | `string` (optional) | Destination or first operand string. | `"BC"`, `"(BC)"`, `"B"` [opcodes.json:30-46]() |
| `operand2` | `string` (optional) | Source or second operand string. | `"d16"`, `"A"`, `"d8"` [opcodes.json:31-47]() |

Sources: `opcodes.json:1-110`

---

## Flag Notation Convention
The `flags` array consists of exactly four elements corresponding to the Sharp LR35902 CPU flags in order: **Zero (Z)**, **Subtract (N)**, **Half-Carry (H)**, and **Carry (C)**. 

The elements use specific symbols to denote how the instruction affects each flag:
* `"-"`: The flag is unaffected by the instruction [opcodes.json:9-14]().
* `"0"`: The flag is explicitly cleared (reset to 0) [opcodes.json:71-72]().
* `"1"`: The flag is explicitly set (to 1) [opcodes.json:86-87]().
* `"Z"`, `"H"`, `"C"`: The flag is updated based on the result of the arithmetic or logical operation [opcodes.json:71-74]().

Sources: `opcodes.json:9-121`

---

## Data Pipeline Architecture
The diagram below illustrates how `opcodes.json` is integrated into the instruction lookup pipeline, connecting the static JSON data format to the runtime architecture consumers.

```mermaid
graph TD
    A["opcodes.json"] -->|Loaded by| B["opcodes_fetcher.py"]
    B -->|Provides tables to| C["gb.py"]
    C -->|Decodes via| D["decode_instruction"]
    C -->|Renders via| E["perform_get_instruction_text"]

    subgraph "Data Space"
    A
    end

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```

Sources: `opcodes.json:1-363`

---

# Page: opcodes_fetcher Loader

# opcodes_fetcher Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gb.py](gb.py)
- [opcodes_fetcher.py](opcodes_fetcher.py)

</details>



The `opcodes_fetcher` module handles path resolution and initialization of the Game Boy unprefixed opcode definition table from a JSON data source, exposing it directly to the `GB` architecture implementation in `gb.py`.

Sources: `[opcodes_fetcher.py:1-13]()`, `[gb.py:4-4]()`

---

## Path Resolution (`resolve`)

To reliably locate companion asset files relative to the plugin directory regardless of the current working directory, `opcodes_fetcher.py` defines the `resolve` function.

```python
def resolve(name, basepath=None):
    if not basepath:
      basepath = os.path.dirname(os.path.realpath(__file__))
    return os.path.join(basepath, name)
```

The function accepts a filename string (`name`) and an optional `basepath`. If `basepath` is omitted, it evaluates the absolute path of the directory containing `opcodes_fetcher.py` using `os.path.dirname(os.path.realpath(__file__))` [opcodes_fetcher.py:5-7]. It then constructs and returns the target filesystem path via `os.path.join(basepath, name)` [opcodes_fetcher.py:8].

```mermaid
graph TD
    A["NaturalLanguageSpace:PluginDirectory"] -->|ResolvesPath| B["opcodes_fetcher.py:resolve()"]
    B -->|Evaluates| C["os.path.realpath(__file__)"]
    C -->|JoinsWith| D["opcodes.json"]
    D -->|YieldsAbsolutePath| E["opcodes_fetcher.py:opcodes_file"]

    sub5["Sources: [opcodes_fetcher.py:5-8]()"]
    style sub5 fill:none,stroke:none
```
Sources: `[opcodes_fetcher.py:5-8]()`

---

## JSON Loading and Table Extraction

Once the absolute path to `opcodes.json` is resolved, the module opens, decodes, and filters the instruction set database.

```python
opcodes_file = open(resolve("opcodes.json"),'rb')
opcodes = json.loads(opcodes_file.read())["unprefixed"]
opcodes_file.close()
```

The file is opened in binary read mode (`'rb'`) [opcodes_fetcher.py:11]. The raw byte stream is read and parsed via `json.loads()`, and dictionary indexing isolates the `"unprefixed"` opcode mapping [opcodes_fetcher.py:12]. Finally, the file descriptor is explicitly closed [opcodes_fetcher.py:13]. The resulting `opcodes` global variable is a dictionary mapping hexadecimal opcode strings (e.g., `'0x0'`, `'0xcb'`) to instruction metadata dictionaries containing keys such as `mnemonic`, `length`, `cycles`, `flags`, and `operands`.

Sources: `[opcodes_fetcher.py:10-13]()`

---

## Integration with Architecture (`gb.py`)

The loaded `opcodes` table is imported directly by `gb.py` to drive instruction decoding and property lookups during architectural analysis.

```python
from .opcodes_fetcher import opcodes
```

Within `GB.decode_instruction`, incoming instruction bytes are read, converted to a hexadecimal string key via `hex(opcode)`, and queried against the `opcodes` collection [gb.py:52-57].

```mermaid
graph TD
    A["opcodes_fetcher.py:resolve()"] -->|OpensFile| B["opcodes_fetcher.py:opcodes_file"]
    B -->|DecodesJSON| C["opcodes_fetcher.py:opcodes"]
    C -->|ImportedBy| D["gb.py:GB"]
    D -->|QueriesTable| E["gb.py:decode_instruction()"]

    sub3["Sources: [opcodes_fetcher.py:11-13](), [gb.py:4-4](), [gb.py:52-57]()"]
    style sub3 fill:none,stroke:none
```
Sources: `[gb.py:4-4]()`, `[gb.py:52-57](), [opcodes_fetcher.py:11-13]()`

---

# Page: Binary View (GBView)

# Binary View (GBView)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gbview.py](gbview.py)

</details>



The `GBView` class, implemented in `gbview.py`, serves as the core Game Boy ROM loader binary view for the `bnGB` Binary Ninja plugin. It inherits from Binary Ninja's `BinaryView` base class and is responsible for recognizing Game Boy ROM files, parsing their cartridge headers, configuring the 16-bit address space segments and sections, and registering hardware register symbols. 

For detailed information on specific subsystems, refer to the child pages:
- [ROM Validation and Header Parsing](#4.1)
- [Memory Map: Segments and Sections](#4.2)
- [Hardware Register Symbols and Entry Point](#4.3)

Sources: [gbview.py:11-120]()

---

## Overview of GBView Initialization Workflow

```mermaid
graph TD
    A["Raw Binary Data"] --> B["GBView.is_valid_for_data"]
    B --> C{"Signature Match?"}
    C -- "Yes" --> D["GBView.__init__"]
    C -- "No" --> E["Reject View"]
    D --> F["GBView.init"]
    F --> G["Parse Header & Unpack Fields"]
    F --> H["Setup Segments & Sections"]
    F --> I["Define Hardware Register Symbols"]
```
*Figure 1: High-level flow from raw file input to fully initialized `GBView`.*

Sources: [gbview.py:11-120]()

---

## 4.1. ROM Validation and Header Parsing

The `GBView` plugin determines if an input file is a valid Game Boy ROM by inspecting the mandatory Nintendo logo signature located at offset `0x104` and verifying the header structure at offset `0x134`. Once validated, `GBView.init` extracts metadata such as the ROM title, cartridge type, ROM/RAM bank counts, and checksum values using Python's `struct` module.

For detailed code walkthroughs of the signature matching algorithm and header unpacking logic, see [ROM Validation and Header Parsing](#4.1).

Sources: [gbview.py:31-54]()

---

## 4.2. Memory Map: Segments and Sections

Game Boy hardware maps fixed and switchable memory banks across a 16-bit address space. `GBView` sets up these regions using binary ninja automatic segments and sections. This includes `ROM0`, `ROM1`, Video RAM (`VRAM`), External/Work RAM (`RAM0`, `RAM1`), Echo RAM (`ECHO`), Object Attribute Memory (`OAM`), I/O Registers (`IO`), and High RAM (`HRAM`).

For detailed breakdowns of segment bounds, sizes, and section semantics, see [Memory Map: Segments and Sections](#4.2).

Sources: [gbview.py:56-78]()

---

## Memory Map and Code Entity Mapping

```mermaid
graph TD
    subgraph "Code Entities"
        GBV["GBView.init"]
        AS["add_auto_segment"]
        AST["add_auto_section"]
        SYM["define_auto_symbol"]
    end

    subgraph "Memory Spaces"
        R0["ROM0 (0x0000 - 0x3FFF)"]
        R1["ROM1 (0x4000 - 0x7FFF)"]
        VR["VRAM (0x8000 - 0x9FFF)"]
        IO_REG["IO Registers (FF00 - FF4A)"]
    end

    GBV --> AS
    GBV --> AST
    GBV --> SYM
    AS --> R0
    AS --> R1
    AS --> VR
    AS --> IO_REG
    SYM --> IO_REG
```
*Figure 2: Mapping between `GBView` methods and the resulting memory segments and symbol allocations.*

Sources: [gbview.py:56-120]()

---

## 4.3. Hardware Register Symbols and Entry Point

To assist reverse engineering, `GBView` defines automatic data symbols for Game Boy hardware registers mapped in the I/O and HRAM ranges (e.g., `P1`, `DIV`, `LCDC`, `LY`, `BGP`). It also establishes constants for the CPU entry point (`_start` at address `0x100`).

For a complete list of registered I/O symbols and entry point configurations, see [Hardware Register Symbols and Entry Point](#4.3).

Sources: [gbview.py:19-120]()

---

# Page: ROM Validation and Header Parsing

# ROM Validation and Header Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gbview.py](gbview.py)

</details>



## Purpose and Scope

This page details the implementation of ROM signature validation and header parsing within the Game Boy binary view class `GBView` (`[gbview.py:11-120]()`). Specifically, it covers the binary validation routine `is_valid_for_data` (`[gbview.py:30-38]()`) which inspects the Nintendo logo signature, and the subsequent header field unpacking performed during initialization (`[gbview.py:40-54]()`) starting at offset `0x134` (`[gbview.py:17]()`).

Sources: `[gbview.py:11-120]()`, `[README.md:15-32]()`

---

## ROM Signature Validation (`is_valid_for_data`)

Before Binary Ninja instantiates a `GBView` for a loaded file, it invokes the class method `is_valid_for_data(self, data)` (`[gbview.py:30-38]()`) to determine if the target file represents a valid Game Boy ROM. 

The validation sequence relies on two checks:
1. **Nintendo Graphic Logo Check**: The method reads `ROM_SIG_LEN` (48 bytes, `0x30`) starting from `ROM_SIG_OFFSET` (`0x104`) (`[gbview.py:14-16]()`). This byte sequence corresponds to the scrolling Nintendo graphic required by the Game Boy hardware header specification (`[README.md:18]()`). It is compared against the constant `ROM_SIG` (`[gbview.py:16]()`). If the signature does not match, validation immediately fails and returns `False` (`[gbview.py:32-34]()`).
2. **Header Presence Check**: The method reads `HDR_SIZE` (28 bytes, `0x1C`) starting from `HDR_OFFSET` (`0x134`) (`[gbview.py:17-18]()`). If the length of the read buffer is less than `HDR_SIZE`, it returns `False` (`[gbview.py:35-37]()`).

If both checks succeed, the method returns `True` (`[gbview.py:38]()`), allowing Binary Ninja to load the view.

```mermaid
graph TD
    Start["BinaryDataInput"] --> CheckSig["GBView.is_valid_for_data()"]
    CheckSig --> ReadLogo["Read 48 bytes at 0x104 ROM_SIG_OFFSET"]
    ReadLogo --> EvalLogo{"Matchs ROM_SIG?"}
    EvalLogo -- No --> ReturnFalse1["Return False"]
    EvalLogo -- Yes --> ReadHdr["Read 28 bytes at 0x134 HDR_OFFSET"]
    ReadHdr --> EvalHdr{"Length >= 0x1C?"}
    EvalHdr -- No --> ReturnFalse2["Return False"]
    EvalHdr -- Yes --> ReturnTrue["Return True"]

    sub5["gbview.py"]
    style Start fill:none,stroke:none
```

Sources: `[gbview.py:11-39]()`, `[README.md:15-18]()`

---

## Header Field Unpacking

Once the binary view is accepted, the `init(self)` method parses the ROM header located at offset `0x134` (`[gbview.py:40-54]()`). The header occupies 28 bytes (`HDR_SIZE`) and contains crucial cartridge metadata, version numbers, and checksums.

The parsing logic extracts and assigns fields to `GBView` instance attributes using slicing and `struct.unpack`:

* **ROM Title**: Bytes `0` to `14` (`hdr[0:15]`) store the uppercase ASCII title of the ROM (`[gbview.py:43]()`, `[README.md:20]()`).
* **Color Flag**: Byte `15` (`hdr[15]`) indicates Game Boy Color compatibility (`0x80` for GBC, `0` for classic GB) (`[gbview.py:44]()`, `[README.md:21]()`).
* **Licensee Code (New)**: Bytes `16` to `17` (`hdr[16:18]`) are unpacked as a 16-bit unsigned integer using `struct.unpack("H", ...)` (`[gbview.py:45]()`, `[README.md:22]()`).
* **Game Boy Type**: Byte `18` (`hdr[18]`) specifies GB or Super GB support (`[gbview.py:46]()`, `[README.md:23]()`).
* **Cartridge Type**: Byte `19` (`hdr[19]`) defines the memory bank controller (MBC) and hardware features (`[gbview.py:47]()`, `[README.md:24]()`).
* **ROM Size**: Byte `20` (`hdr[20]`) encodes the number of ROM banks (`[gbview.py:48]()`, `[README.md:25]()`).
* **RAM Size**: Byte `21` (`hdr[21]`) encodes the external RAM size (`[gbview.py:49]()`, `[README.md:26]()`).
* **Destination Code**: Byte `22` (`hdr[22]`) indicates Japanese or non-Japanese market (`[gbview.py:50]()`, `[README.md:27]()`).
* **Old Licensee Code**: Byte `23` (`hdr[23]`) (`[gbview.py:51]()`, `[README.md:28]()`).
* **Mask ROM Version**: Byte `24` (`hdr[24]`) (`[gbview.py:52]()`, `[README.md:29]()`).
* **Complement Check**: Byte `25` (`hdr[25]`) used for header validation (`[gbview.py:53]()`, `[README.md:30]()`).
* **Checksum**: Bytes `26` onward (`hdr[26:]`) are unpacked via `struct.unpack("H", ...)` as a 16-bit checksum (`[gbview.py:54]()`, `[README.md:31]()`).

```mermaid
graph TD
    ParentView["parent_view.read"] --> UnpackInit["GBView.init() at 0x134"]
    UnpackInit --> Title["rom_title = hdr[0:15]"]
    UnpackInit --> Color["color = hdr[15]"]
    UnpackInit --> Lic["licensee_code = struct.unpack H"]
    UnpackInit --> Cart["cart_type = hdr[19]"]
    UnpackInit --> Banks["rom_banks / ram_banks"]
    UnpackInit --> Check["checksum = struct.unpack H"]

    sub6["gbview.py"]
    style ParentView fill:none,stroke:none
```

Sources: `[gbview.py:40-55]()`, `[README.md:19-32]()`

---

# Page: Memory Map: Segments and Sections

# Memory Map: Segments and Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gbview.py](gbview.py)

</details>



## Purpose and Scope

This page details the memory map configuration implemented in `GBView.init` (`gbview.py`) [gbview.py:40-79](). The Game Boy's 16-bit address space ($0x0000$ to $0xFFFF$) is partitioned into fixed ROM banks, switchable/external RAM, internal work RAM, echo RAM, sprite attribute memory, I/O registers, and high RAM (HRAM). The `GBView` class maps these regions into Binary Ninja using `add_auto_segment` and `add_auto_section` APIs, establishing appropriate read, write, and execute permissions for each region.

Sources: [gbview.py:11-79]()

---

## ROM Segments and Sections (`ROM0` and `ROM1`)

The first 32 KB of the Game Boy address space is dedicated to cartridge ROM, split evenly into two 16 KB segments: `ROM0` and `ROM1`. 

* **`ROM0`**: Positioned at base address `0x0000` with a size of `0x4000` (16 KB) [gbview.py:20-21](). It is registered as an auto-segment with `SegmentFlag.SegmentReadable | SegmentFlag.SegmentExecutable` [gbview.py:58]() and mapped to an auto-section named `"ROM0"` with `SectionSemantics.ReadOnlyCodeSectionSemantics` [gbview.py:59]().
* **`ROM1`**: Positioned at base address `0x4000` (`ROM1_OFFSET`) with a size of `0x4000` (`ROM1_SIZE`) [gbview.py:22-23](). It shares the same read/execute segment flags [gbview.py:61](), but is assigned `SectionSemantics.ReadWriteDataSectionSemantics` in the section registry [gbview.py:62]().

```mermaid
graph TD
    subgraph "Code Entity Space: gbview.py"
        GBV[GBView] -->|Calls| AAS[add_auto_segment]
        GBV -->|Calls| AASec[add_auto_section]
        AASec -->|Defines| R0Sec["ROM0 (ReadOnlyCodeSectionSemantics)"]
        AASec -->|Defines| R1Sec["ROM1 (ReadWriteDataSectionSemantics)"]
    end
    
    subgraph "Game Boy Memory Space"
        R0["ROM0: 0x0000 - 0x3FFF"] -->|Mapped To| R0Sec
        R1["ROM1: 0x4000 - 0x7FFF"] -->|Mapped To| R1Sec
    end
```

Sources: [gbview.py:20-23](), [gbview.py:58-62]()

---

## RAM and Hardware Memory Mappings

Beyond the ROM banks, `GBView.init` maps the remaining system RAM, VRAM, echo memory, OAM, I/O control blocks, and HRAM into the Binary Ninja database via `self.add_auto_segment` [gbview.py:64-79](). All of these runtime memory regions are configured with read, write, and execute permissions (`SegmentFlag.SegmentReadable | SegmentFlag.SegmentWritable | SegmentFlag.SegmentExecutable`) and a file offset/length of `0` since they reside in volatile system RAM rather than the static ROM image.

The configured regions are:
* **VRAM**: Base address `0x8000`, size `0x2000` (8 KB) [gbview.py:66]()
* **RAM1 (External/Switchable RAM)**: Base address `0xA000`, size `0x2000` (8 KB) [gbview.py:67]()
* **RAM0 (Work RAM)**: Base address `0xC000`, size `0x2000` (8 KB) [gbview.py:68]()
* **ECHO (Echo RAM)**: Base address `0xE000`, size `0x1E00` (7.5 KB mirror of WRAM) [gbview.py:72]()
* **OAM (Sprite Attribute Table)**: Base address `0xFE00`, size `0xA0` (160 bytes) [gbview.py:74]()
* **IO (Unusable / I/O Space)**: Base address `0xFEA0`, size `0xE0` [gbview.py:76]()
* **HRAM (High RAM)**: Base address `0xFF80`, size `0x80` (128 bytes) [gbview.py:78]()

```mermaid
graph TD
    subgraph "Code Entity Space: GBView.init"
        Init["GBView.init"] -->|0x8000| VRAM["add_auto_segment VRAM"]
        Init -->|0xA000| RAM1["add_auto_segment RAM1"]
        Init -->|0xC000| RAM0["add_auto_segment RAM0"]
        Init -->|0xE000| ECHO["add_auto_segment ECHO"]
        Init -->|0xFE00| OAM["add_auto_segment OAM"]
        Init -->|0xFEA0| IO["add_auto_segment IO"]
        Init -->|0xFF80| HRAM["add_auto_segment HRAM"]
    end

    subgraph "Target Memory Map"
        VRAM -->|Size: 0x2000| VRAM_MEM["Video RAM"]
        RAM1 -->|Size: 0x2000| RAM1_MEM["Cartridge RAM"]
        RAM0 -->|Size: 0x2000| RAM0_MEM["Work RAM"]
        ECHO -->|Size: 0x1E00| ECHO_MEM["Echo RAM"]
        OAM -->|Size: 0x00A0| OAM_MEM["Sprite Attributes"]
        IO -->|Size: 0x00E0| IO_MEM["I/O Registers"]
        HRAM -->|Size: 0x0080| HRAM_MEM["High RAM"]
    end
```

Sources: [gbview.py:40-41](), [gbview.py:64-79]()

---

# Page: Hardware Register Symbols and Entry Point

# Hardware Register Symbols and Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gbview.py](gbview.py)

</details>



## Purpose and Scope

This section details how `GBView` establishes automatic symbols for Game Boy hardware registers mapped in the I/O and High RAM (HRAM) spaces, and configures the standard ROM execution entry point. By populating these symbols during view initialization, the binary view enables meaningful disassembly and cross-referencing for hardware-level interactions.

Sources: `[gbview.py:11-120]()`

---

## Entry Point Configuration

The Game Boy architecture boots execution from the fixed memory address `0x100`, immediately following the cartridge header and the 48-byte Nintendo graphic logo check. `GBView` defines this entry point constant as `START_ADDR` [gbview.py:19](). 

```mermaid
graph TD
    A["GBView"] -->|"Reads ROM_SIG"| B["Header Validation"]
    B -->|"Parses Metadata"| C["init()"]
    C -->|"Defines START_ADDR"| D["Entry Point 0x100"]
    
    classDef default fill:none,stroke:none;
```
*Figure 1: Entry point initialization flow in GBView.*

Sources: `[gbview.py:14-19](), [gbview.py:40-54]()`

---

## Hardware Register Symbol Definitions

During the binary view initialization routine (`GBView.init`) [gbview.py:40-120](), the plugin registers automatic data symbols for memory-mapped I/O control registers, audio channels (`NR10` through `NR52`), display control (`LCDC`, `STAT`, `SCY`, `SCX`, `LY`, `LYC`, `DMA`, `BGP`, `OBP0`, `OBP1`), and timers (`DIV`, `TIMA`, `TMA`, `TAC`). Each register is instantiated using Binary Ninja's `Symbol` class with `SymbolType.DataSymbol` at its specific hardware address in the `0xFF00` range [gbview.py:81-120]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        GV["GBView.init()"] -->|Calls| DAS["define_auto_symbol()"]
        DAS -->|Instantiates| SYM["Symbol"]
        SYM -->|Assigns Type| STS["SymbolType.DataSymbol"]
    end

    subgraph "Hardware Register Space"
        STS -->|"0xFF00"| P1["P1 / Joypad"]
        STS -->|"0xFF01"| SB["SB / Serial Data"]
        STS -->|"0xFF04"| DIV["DIV / Divider Register"]
        STS -->|"0xFF40"| LCDC["LCDC / LCD Control"]
        STS -->|"0xFF46"| DMA["DMA / DMA Transfer"]
    end

    classDef default fill:none,stroke:none;
```
*Figure 2: Mapping natural language hardware registers to Binary Ninja symbol types and addresses via GBView.*

### Summary of Mapped I/O Registers

| Address | Symbol Name | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `0xFF00` | `P1` | Joypad Register | `[gbview.py:81-81]()` |
| `0xFF01` | `SB` | Serial Transfer Data | `[gbview.py:82-82]()` |
| `0xFF02` | `SC` | Serial Transfer Control | `[gbview.py:83-83]()` |
| `0xFF04` | `DIV` | Divider Register | `[gbview.py:84-84]()` |
| `0xFF05` | `TIMA` | Timer Counter | `[gbview.py:85-85]()` |
| `0xFF06` | `TMA` | Timer Modulo | `[gbview.py:86-86]()` |
| `0xFF07` | `TAC` | Timer Control | `[gbview.py:87-87]()` |
| `0xFF0F` | `IF` | Interrupt Flag | `[gbview.py:88-88]()` |
| `0xFF40` | `LCDC` | LCD Control | `[gbview.py:110-110]()` |
| `0xFF41` | `STAT` | LCD Status | `[gbview.py:111-111]()` |
| `0xFF42` | `SCY` | Scroll Y | `[gbview.py:112-112]()` |
| `0xFF43` | `SCX` | Scroll X | `[gbview.py:113-113]()` |
| `0xFF44` | `LY` | LCD Y-Coordinate | `[gbview.py:114-114]()` |
| `0xFF45` | `LYC` | LY Compare | `[gbview.py:115-115]()` |
| `0xFF46` | `DMA` | DMA Transfer Start | `[gbview.py:116-116]()` |
| `0xFF47` | `BGP` | BG Palette Data | `[gbview.py:117-117]()` |
| `0xFF48` | `OBP0` | Object Palette 0 Data | `[gbview.py:118-118]()` |
| `0xFF49` | `OBP1` | Object Palette 1 Data | `[gbview.py:119-119]()` |
| `0xFF4A` | `WY` | Window Y Position | `[gbview.py:120-120]()` |

Sources: `[gbview.py:80-120]()`

---

# Page: Repository Meta

# Repository Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page provides a high-level overview of the repository metadata, licensing terms, and repository hygiene practices for `bnGB`. The codebase maintains standard open-source compliance via an MIT license and ensures clean version control tracking by excluding compiled Python artifacts.

For detailed information, see the respective child pages:
- [License](#5.1) — MIT license terms and attribution.
- [Git Hygiene](#5.2) — The `.gitignore` rules excluding Python bytecode.

```mermaid
graph TD
    RepoMeta["Repository Meta"] --> LicensePage["5.1 License"]
    RepoMeta --> HygienePage["5.2 Git Hygiene"]
    LicensePage --> LicenseFile["LICENSE"]
    HygienePage --> GitIgnoreFile[".gitignore"]

    classDef default stroke:#333,stroke-width:2px;
```
Sources: [LICENSE:1-7](), [.gitignore:1]()

---

## 5.1 License

The project is distributed under the MIT License, which grants users permission to deal in the software without restriction, subject to including the original copyright notice and permission notice in all copies or substantial portions of the software [LICENSE:1-7](). 

For full terms and attribution details, see [License](#5.1).

```mermaid
graph LR
    User["User/Developer"] -->|"Requests Permission"| MITLicense["LICENSE"]
    MITLicense -->|"Grants Rights"| FreeUse["Modification, Distribution, Sublicensing"]
    MITLicense -->|"Requires"| Attribution["Copyright & Permission Notice Retention"]

    classDef default stroke:#333,stroke-width:2px;
```
Sources: [LICENSE:1-7]()

---

## 5.2 Git Hygiene

To maintain a clean working directory and prevent unnecessary binary artifacts from being tracked in version control, the repository specifies exclusion rules for Python compiled bytecode files (`*.pyc`) [.gitignore:1]().

For details on the specific exclusion patterns, see [Git Hygiene](#5.2).

```mermaid
graph TD
    Dev["Developer Environment"] -->|"Compiles Python Source"| PyBytecode["*.pyc Files"]
    PyBytecode -.->|"Blocked By"| GitIgnore[".gitignore"]
    GitIgnore -->|"Ensures Clean State"| GitStatus["Git Repository Status"]

    classDef default stroke:#333,stroke-width:2px;
```
Sources: [.gitignore:1]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page details the licensing terms, copyright attribution, and distribution permissions governing the `bnGB` codebase. The project is distributed under the terms of the MIT License, which grants users broad permissions to use, modify, distribute, and sublicense the software, provided that the original copyright notice and permission notice are included in all copies or substantial portions of the software [LICENSE:1-7]().

Sources:
- `[LICENSE:1-7]()`

---

## MIT License Terms

The `bnGB` project is open-source software licensed under the MIT License. The complete text of the license is defined in the root `LICENSE` file [LICENSE:1-7](). 

The license terms explicitly grant:
- Freedom to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software [LICENSE:3-3]().
- The requirement that the copyright notice and permission notice must be included in all copies or substantial portions of the software [LICENSE:5-5]().
- The software is provided "AS IS", without warranty of any kind, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose, and non-infringement [LICENSE:7-7]().
- Limitation of liability protecting authors and copyright holders from any claim, damages, or other liability arising from the software or its usage [LICENSE:7-7]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MIT License Terms"]
        B["Software Distribution Rights"]
        C["Disclaimer of Warranty"]
    end
    
    subgraph "Code Entity Space"
        D["LICENSE:1-1" -->|"CopyrightHolder"| E["Hugo Porcher"]
        F["LICENSE:3-3" -->|"GrantsPermission"| G["UseModifyDistribute"]
        H["LICENSE:7-7" -->|"DefinesLiability"| I["NoWarrantyProvided"]
    end

    A --> D
    B --> F
    C --> H
```
*Figure 1: Mapping license text clauses to code entity metadata.*

Sources:
- `[LICENSE:1-7]()`

---

## Copyright and Attribution

Copyright for the `bnGB` codebase is held by Hugo Porcher as of 2020 [LICENSE:1-1](). Any redistribution of the plugin—whether in source or binary form, standalone or incorporated into larger Binary Ninja toolchains—must preserve this copyright attribution alongside the standard MIT permission text [LICENSE:3-5]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        J["Project Ownership"]
        K["Attribution Requirement"]
    end

    subgraph "Code Entity Space"
        L["LICENSE:1-1" -->|"CopyrightNotice"| M["Copyright2020HugoPorcher"]
        N["LICENSE:5-5" -->|"MandatoryInclusion"| O["RedistributionNotice"]
    end

    J --> L
    K --> N
```
*Figure 2: Attribution flow and copyright ownership mapping.*

Sources:
- `[LICENSE:1-1]()`
- `[LICENSE:3-5]()`

---

# Page: Git Hygiene

# Git Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This page details the repository configuration rules implemented in `bnGB` to maintain a clean source tree by excluding temporary build and runtime artifacts. Specifically, it examines the `.gitignore` configuration used to prevent local Python compilation files from being tracked in version control.

Sources: [.gitignore:1]()

---

## 1. Exclusion of Python Bytecode Artifacts

The `bnGB` repository uses a minimal exclusion pattern to filter out compiled Python bytecode files. When Python executes modules or imports scripts (such as plugin entry points and architecture definitions), the interpreter generates `.pyc` files within `__pycache__` directories or alongside source files to optimize subsequent load times. 

The configuration rule defined in [.gitignore:1]() explicitly matches any file ending with the `.pyc` extension:

```text
*.pyc
```

This pattern ensures that local compilation artifacts generated during Binary Ninja's runtime execution of the plugin are ignored by git status and commit tracking workflows.

```mermaid
graph TD
    sub:GitIgnored["Git Tracking System"]
    sub:FileSystem["Local Execution"]

    sub:FileSystem -->|"Generates Bytecode"| PycFile["*.pyc"]
    sub:GitIgnored -->|"Evaluates Pattern"| GitIgnoreConfig[".gitignore"]
    GitIgnoreConfig -->|"Matches"| PycFile
    sub:GitIgnored -->|"Excludes from Commit"| PycFile

    classDef default fill:none,stroke:none;
```
*Figure 1: Natural language to code entity space mapping for `bnGB` exclusion flow.*

Sources: [.gitignore:1]()

---

## 2. Repository Hygiene Data Flow

To understand how `.gitignore` interacts with the broader `bnGB` workspace, we examine the lifecycle of local development modifications versus generated bytecode files. When developers or Binary Ninja instances load the plugin modules, runtime compilation occurs locally without altering the tracked repository state.

```mermaid
graph LR
    SourceCode["Source Files (*.py)"] -->|"Interpreted by Python"| RuntimeEngine["Binary Ninja Runtime"]
    RuntimeEngine -->|"Emits Compiled Output"| BytecodeArtifact["*.pyc File"]
    GitCheck["git status"] -->|"Reads Rules"| GitIgnoreFile[".gitignore"]
    GitIgnoreFile -->|"Filters Out"| BytecodeArtifact
    GitCheck -->|"Reports Only"| SourceCode

    classDef default fill:none,stroke:none;
```
*Figure 2: Data flow pipeline showing the separation of tracked source code and ignored `.pyc` artifacts.*

Sources: [.gitignore:1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gb.py](gb.py)
- [gbview.py](gbview.py)
- [opcodes.json](opcodes.json)

</details>



The purpose of this page is to provide comprehensive definitions of Game Boy hardware terminology, Sharp LR35902 architecture concepts, and Binary Ninja API terms as they are utilized and implemented across the `bnGB` codebase. Code pointers and data structures are explicitly mapped to each term.

---

## 1. Game Boy Hardware and Architecture Terms

This section defines the hardware components of the Game Boy (Sharp LR35902 CPU) and how they correspond to architectural constants and register structures defined in `gb.py` and `gbview.py`.

### Registers and Flags
* **Registers**: The Sharp LR35902 features 8-bit registers (`a`, `b`, `c`, `d`, `e`, `f`, `h`, `l`) which can be paired into 16-bit registers (`af`, `bc`, `de`, `hl`), alongside dedicated 16-bit stack pointer (`sp`) and program counter (`pc`) registers [gb.py:15-31]().
* **Flags**: Four status flags (`z` - Zero, `n` - Negative/Subtract, `h` - Half Carry, `c` - Carry) maintained in the lower nibble of register `f` [gb.py:33](), mapped to Binary Ninja `FlagRole` enums [gb.py:35-40]().
* **Flag Write Types**: Categorization of how instructions modify flags (`*`, `czn`, `zn`) [gb.py:34](), mapped to specific flag sets [gb.py:41-45]().

### Memory Map and Regions
* **ROM0 / ROM1**: Fixed 16KB ROM bank (`0x0000-0x3FFF`) and switchable 16KB ROM bank (`0x4000-0x7FFF`) [README.md:15-16](), [gbview.py:20-23](), [gbview.py:58-62]().
* **VRAM**: Video RAM (`0x8000-0x9FFF`) used for tile and map data [gbview.py:66]().
* **RAM0 / RAM1**: Working RAM banks (`0xC000-0xDFFF` and `0xA000-0xBFFF`) [README.md:13](), [gbview.py:68-70]().
* **ECHO**: Echo of Working RAM (`0xE000-0xFDFF`) [gbview.py:72]().
* **OAM**: Object Attribute Memory (`0xFE00-0xFE9F`) for sprite attributes [gbview.py:74]().
* **IO / Hardware Registers**: I/O ports and control registers (`0xFF00-0xFF7F`) [gbview.py:76](), including display control (`LCDC`, `LY`) and audio (`NR10`-`NR52`) [gbview.py:81-120]().
* **HRAM**: High RAM (`0xFF80-0xFFFE`) located on the CPU [gbview.py:78]().

### Diagram: Hardware Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        A["Game Boy ROM Header"]
        B["CPU Registers (A, BC, HL, SP, PC)"]
        C["Status Flags (Z, N, H, C)"]
        D["Memory Segments (ROM0, VRAM, IO, HRAM)"]
    end

    subgraph Code_Entity_Space
        E["GBView.HDR_OFFSET (gbview.py:17)"]
        F["GB.regs (gb.py:15-31)"]
        G["GB.flag_roles (gb.py:35-40)"]
        H["GBView.init (gbview.py:40-78)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [README.md:10-31](), [gb.py:15-40](), [gbview.py:17-78]()

---

## 2. Binary Ninja API Terms

The plugin integrates heavily with Binary Ninja's core extensible architecture and analysis classes.

### Core API Classes
* **`BinaryView`**: Base class subclassed by `GBView` to represent a loaded Game Boy ROM binary image [gbview.py:11](). Handles signature verification [gbview.py:30-38]() and memory layout population [gbview.py:40-120]().
* **`Architecture`**: Base class subclassed by `GB` to implement custom instruction decoding, disassembly text rendering, and control flow graph generation for the Sharp LR35902 CPU [gb.py:10]().
* **`InstructionInfo`**: Object returned by `perform_get_instruction_info` to describe control flow transfers (jumps, calls, returns) using `BranchType` [gb.py:76-111]().
* **`InstructionTextToken`**: Granular token elements (registers, integers, mnemonics, addresses) generated during instruction text rendering in `get_token` and `perform_get_instruction_text` [gb.py:113-155]().
* **`Symbol`**: Data or code labels defined via `define_auto_symbol` to map hardware register addresses to names like `LCDC` or `DIV` [gbview.py:81-120]().

### Diagram: API Mapping to bnGB Implementation
```mermaid
graph TD
    subgraph Binary_Ninja_API
        API1["binaryninja.binaryview.BinaryView"]
        API2["binaryninja.architecture.Architecture"]
        API3["binaryninja.function.InstructionInfo"]
        API4["binaryninja.function.InstructionTextToken"]
    end

    subgraph Code_Entity_Space
        CE1["gbview.GBView (gbview.py:11)"]
        CE2["gb.GB (gb.py:10)"]
        CE3["GB.perform_get_instruction_info (gb.py:76-111)"]
        CE4["GB.get_token (gb.py:113-140)"]
    end

    API1 --> CE1
    API2 --> CE2
    API3 --> CE3
    API4 --> CE4
```
Sources: [gb.py:10-140](), [gbview.py:11-120]()

---

## 3. Opcode and Instruction Dataset Terms

Opcodes are parsed and interpreted based on external metadata structures stored in JSON format [opcodes.json:1-16]() and fetched at runtime [gb.py:4]().

### Opcode Metadata Fields
* **Mnemonic**: The textual assembly instruction identifier (e.g., `NOP`, `LD`, `ADD`, `JR`, `RET`) [opcodes.json:4]().
* **Length**: The total byte size of the instruction (1, 2, or 3 bytes) [gb.py:61](), [opcodes.json:5]().
* **Cycles**: Execution timing measured in machine cycles [opcodes.json:6-8]().
* **Operands**: Source and destination arguments specified as `operand1` and `operand2` (e.g., registers, immediate values `d8`/`d16`, or memory indirects `(BC)`, `(a16)`) [opcodes.json:30-31]().

Sources: [gb.py:4](), [opcodes.json:1-32]()