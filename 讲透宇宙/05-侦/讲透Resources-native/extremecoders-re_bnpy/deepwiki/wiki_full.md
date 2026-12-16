# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



`bnpy` is a Binary Ninja architecture plugin designed to disassemble raw Python 2.7 bytecode (`README.md:1-3`). Because Binary Ninja typically targets compiled native binaries (such as ELF or PE executables), `bnpy` bridges the gap by registering a custom architecture (`plugin.json:2-4`) that interprets Python stack-machine opcodes. This allows reverse engineers to inspect Python applications using Binary Ninja's graph and linear views (`README.md:77-83`).

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Python27Bytecode"] --> B["BinaryNinjaPlugin"]
    B --> C["GraphAndLinearViews"]
    end

    subgraph "Code Entity Space"
    D["plugin.json"] --> E["architecture"]
    F["README.md"] --> G["marshal.load"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
```
*Figure 1: High-level mapping between natural language architecture concepts and repository code entities.*

Sources: `README.md:1-86`, `plugin.json:1-19`

---

## 1.1. Installation and Plugin Manifest

The plugin configuration is defined in `plugin.json`, which specifies the plugin's metadata, architecture type, and compatibility requirements (`plugin.json:1-19`). Installation involves cloning the repository directly into the Binary Ninja plugins directory (`README.md:5-11`). 

For full details on manifest properties (such as `api: python2` and `minimumBinaryNinjaVersion`) and directory setup, see [Installation and Plugin Manifest](#1.1).

Sources: `README.md:5-11`, `plugin.json:1-19`

---

## 1.2. Usage Workflow: Extracting Bytecode from .pyc

Compiled Python files (`.pyc`) contain a header (magic number and timestamp) followed by a marshaled code object (`README.md:15-28`). To analyze bytecode in Binary Ninja, analysts must use Python's `marshal` module to extract the `co_code` attribute and write it to a raw binary file (`README.md:15-32`). For nested code objects contained within `co_consts`, a recursive traversal script is required (`README.md:36-62`).

```mermaid
graph TD
    subgraph "Natural Language Space"
    H["CompiledPycFile"] --> I["MarshalExtraction"]
    I --> J["NestedCodeObjects"]
    J --> K["BinaryNinjaAnalysis"]
    end

    subgraph "Code Entity Space"
    L["example.pyc"] --> M["marshal.load"]
    M --> N["co_code"]
    N --> O["types.CodeType"]
    end

    H -.-> L
    I -.-> M
    I -.-> N
    J -.-> O
```
*Figure 2: Extraction workflow bridging pyc processing concepts to internal Python types.*

For step-by-step code snippets, script implementations for recursive extraction, and architecture selection instructions (`P`), see [Usage Workflow: Extracting Bytecode from .pyc](#1.2).

Sources: `README.md:13-62`

---

# Page: Installation and Plugin Manifest

# Installation and Plugin Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [plugin.json](plugin.json)

</details>



This page covers the installation procedure for the `bnpy` plugin within the Binary Ninja environment, details the structural configuration defined in `plugin.json` [plugin.json:1-20](), and outlines licensing terms [LICENSE:1-21]().

---

## 1. Installation Procedure

Binary Ninja discovers plugins dynamically by scanning specific user-level and system-level directories upon startup. Because `bnpy` is packaged as an architecture plugin, it must be placed directly into the Binary Ninja user plugins directory so that the core loader can parse its manifest [plugin.json:1-20]() and load the initialization script.

The target directory varies by operating system:
* **Linux:** `~/.binaryninja/plugins/`
* **macOS:** `~/Library/Application Support/Binary Ninja/plugins/`
* **Windows:** `%APPDATA%\Binary Ninja\plugins\`

To install `bnpy`, clone the repository into the plugins folder:

```bash
cd ~/.binaryninja/plugins/
git clone https://github.com/extremecoders-re/bnpy.git
```

### Diagram: Plugin Directory Layout and Loading Flow
The following diagram illustrates how Binary Ninja interacts with the cloned repository structure during startup:

```mermaid
graph TD
    UserEnvironment["UserSystemEnvironment"] -->|ClonesTo| TargetDir["BinaryNinjaPluginsDirectory"]
    TargetDir -->|Contains| RepoFolder["bnpy/"]
    RepoFolder -->|ParsedByLoader| Manifest["plugin.json"]
    RepoFolder -->|ExecutedByEngine| InitFile["__init__.py"]
    Manifest -->|DefinesMetadata| Core["BinaryNinjaCore"]
    InitFile -->|RegistersArchitecture| Core
```
*Sources: [plugin.json:1-20]()*

---

## 2. Plugin Manifest (`plugin.json`)

The `plugin.json` file [plugin.json:1-20]() sits at the root of the repository and declares configuration parameters, dependencies, and metadata required by Binary Ninja's plugin management system.

### Field Definitions

| Field Key | Type | Value in `bnpy` | Description |
| :--- | :--- | :--- | :--- |
| `plugin.name` | String | `"bnpy"` [plugin.json:3-3]() | The unique human-readable name of the plugin. |
| `plugin.type` | Array | `["architecture"]` [plugin.json:4-4]() | Declares the plugin category; indicates it provides a custom processor architecture. |
| `plugin.api` | String | `"python2"` [plugin.json:5-5]D | Specifies the required Binary Ninja Python API binding version. |
| `plugin.description` | String | `"Python 2.7 architecture plugin."` [plugin.json:6-6]() | Short summary of plugin functionality. |
| `plugin.longdescription` | String | `"This is a Python 2.7 architecture plugin..."` [plugin.json:7-7]() | Detailed description displayed in plugin manager UI. |
| `plugin.version` | String | `"1.0 alpha"` [plugin.json:13-13]() | Current version specifier. |
| `plugin.author` | String | `"extremecoders"` [plugin.json:14-14]() | Author identifier. |
| `plugin.minimumBinaryNinjaVersion` | Object | Dev: `"1.0.dev-576"`<br>Release: `"9999"` [plugin.json:15-18]() | Enforces a floor on the Binary Ninja version required to run the plugin. |

### Diagram: Manifest Schema to Binary Ninja Core Mapping
This diagram bridges natural language configuration fields to the internal Binary Ninja subsystem entities that consume them:

```mermaid
graph TD
    subgraph plugin.json
        KeyName["plugin.name: bnpy"]
        KeyType["plugin.type: architecture"]
        KeyAPI["plugin.api: python2"]
        KeyMinVer["plugin.minimumBinaryNinjaVersion"]
    end

    subgraph BinaryNinjaCore
        PluginManager["BinaryNinjaPluginManager"]
        ArchitectureRegistry["ArchitectureRegistry"]
        EnvironmentVerifier["EnvironmentVerifier"]
    end

    KeyName -->|Identifies| PluginManager
    KeyType -->|TriggersRegistration| ArchitectureRegistry
    KeyAPI -->|ValidatesRuntime| PluginManager
    KeyMinVer -->|GuardsCompatibility| EnvironmentVerifier
```
*Sources: [plugin.json:1-20]()*

---

## 3. Licensing

The plugin is provided under the MIT License, allowing modification, distribution, and use under the conditions specified in the license text [LICENSE:1-21](). The licensing terms are also embedded directly into the manifest under `plugin.license` [plugin.json:8-11]().

* **License Name:** `MIT` [plugin.json:9-9](), [LICENSE:1-1]()
* **Copyright Holder:** `extremecoders` [plugin.json:10-10](), [LICENSE:3-3]()
* **Conditions:** The copyright notice and permission notice must be included in all copies or substantial portions of the software [plugin.json:10-10](), [LICENSE:12-14]().

*Sources: [plugin.json:1-20](), [LICENSE:1-22]*

---

# Page: Usage Workflow: Extracting Bytecode from .pyc

# Usage Workflow: Extracting Bytecode from .pyc

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the usage workflow for preparing and extracting raw bytecode from Python compiled files (`.pyc`) so they can be disassembled using the `bnpy` Binary Ninja architecture plugin. Because `bnpy` currently operates on raw binary instruction streams rather than parsing full `.pyc` containers directly, preprocessing is required [README.md:3-36]().

---

## 1. Preprocessing and Unmarshalling Python Bytecode

Python 2.7 compiled files begin with a header containing a compilation magic number and a timestamp. To extract the underlying code object, this header must be skipped before passing the remaining payload to Python's built-in `marshal` module [README.md:20-27]().

```python
import marshal

# Open the pyc file in binary read mode
pyc_file = open('example.pyc', 'rb')

# Skip the 8-byte magic number and timestamp header
pyc_file.seek(8)

# Unmarshal the serialized code object
code_object = marshal.load(pyc_file)
```

The data flow for unmarshalling a root `.pyc` file is illustrated below:

```mermaid
graph TD
    pyc["example.pyc"] --> seek["pyc_file.seek(8)"]
    seek --> load["marshal.load()"]
    load --> obj["code_object"]
    obj --> code["code_object.co_code"]
    code --> bin["py_code.bin"]
```
*Figure 1.1: Data flow from a `.pyc` file to a raw binary instruction stream.*

Sources: [README.md:20-32]()

---

## 2. Dumping Root Bytecode to Binary

Once the `code_object` is retrieved via `marshal.load()`, its raw bytecode instruction stream is accessible via the `co_code` attribute [README.md:27-28](). This byte string can be written directly to a binary file (`.bin`) to be ingested by Binary Ninja [README.md:30-31]().

| Attribute / Function | Description |
|----------------------|-------------|
| `pyc_file.seek(8)`   | Bypasses the 8-byte header (magic number + timestamp) in Python 2.7 `.pyc` files [README.md:24]() |
| `marshal.load()`     | Deserializes the compiled byte stream into a Python code object [README.md:27]() |
| `co_code`            | Contains the raw instruction stream string consumed by `bnpy` [README.md:28]() |

Sources: [README.md:20-32]()

---

## 3. Recursive Traversal of Nested Code Objects

A `.pyc` file frequently contains multiple nested code objects (e.g., inner functions, lambdas, or comprehensions) embedded within the parent code object's `co_consts` tuple [README.md:36-36](). To analyze all nested scopes, a recursive traversal script must inspect elements of `co_consts` and check for instances of `types.CodeType` [README.md:36-62]().

```python
import marshal
import types

file_num = 0

def parse(code_object):
    global file_num
    open('py_code_' + str(file_num) + '.bin', 'wb').write(code_object.co_code)
    file_num += 1

    for const in code_object.co_consts:
        if isinstance(const, types.CodeType):
            parse(const)
```

The recursive architecture of the extraction workflow is structured as follows:

```mermaid
graph TD
    start["marshal.load()"] --> parseCall["parse(code_object)"]
    parseCall --> write["Write co_code to py_code_N.bin"]
    write --> iterate["Iterate code_object.co_consts"]
    iterate --> check{"isinstance(const, types.CodeType)"}
    check -- Yes --> parseCall
    check -- No --> nextConst["Process Next Constant"]
```
*Figure 1.2: Recursive traversal workflow for extracting nested code objects from `co_consts`.*

Sources: [README.md:38-62]()

---

## 4. Loading into Binary Ninja and Architecture Selection

After dumping the raw bytecode files (`.bin`), load the target binary file into Binary Ninja [README.md:34](). Because the file contains raw architecture-specific bytes without standard container headers, Binary Ninja will not automatically detect the architecture. 

To instruct Binary Ninja to apply the `bnpy` disassembler:
1. Open the `.bin` file in Binary Ninja.
2. Press `P` on the keyboard to manually trigger the architecture selection dialog [README.md:34]().
3. Select **Python** as the target architecture.

Sources: [README.md:34-34]()

---

# Page: Architecture Plugin Internals

# Architecture Plugin Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)

</details>



The core implementation of the Python 2.7 architecture plugin is centralized in `__init__.py` [__init__.py:1-89]. The module defines the `Python` class which inherits from Binary Ninja's base `Architecture` class [__init__.py:7]. This page provides a high-level overview of the `Python` architecture class, its callback structure, and how it interfaces with Binary Ninja to support Python bytecode analysis.

```mermaid
title "Python Architecture Plugin Class Hierarchy"
graph TD
    Parent["binaryninja.Architecture"] --> PythonClass["Python"]
    PythonClass --> MethodInfo["Python.perform_get_instruction_info"]
    PythonClass --> MethodText["Python.perform_get_instruction_text"]
    PythonClass --> MethodIL["Python.perform_get_instruction_low_level_il"]
    PythonClass --> MethodReg["Python.register"]
```
Sources: `__init__.py:7-89`

---

## 2.1. Instruction Decoding and Control Flow

The `perform_get_instruction_info` method [__init__.py:16-52] is responsible for parsing raw bytecode streams, determining instruction lengths (1 or 3 bytes), and identifying control flow transfers. It unpacks the first byte as an opcode and checks it against Python standard library disassembly definitions (`dis.opmap`) [__init__.py:17-22]. Instructions requiring arguments utilize `dis.HAVE_ARGUMENT` as a threshold to parse a 2-byte signed integer operand [__init__.py:27-36]. Control flow destinations and branch types—such as conditional jumps, unconditional loops, and function returns—are registered via `InstructionInfo.add_branch` [__init__.py:30-51].

For detailed information on opcode unpacking, argument thresholds, and branch mappings, see [Instruction Decoding and Control Flow](#2.1).

Sources: `__init__.py:16-52`

---

## 2.2. Disassembly Text Rendering

Textual representation and disassembly formatting are handled by the `perform_get_instruction_text` method [__init__.py:55-81]. This callback parses the instruction stream, instantiates `InstructionTextToken` elements [__init__.py:66], and applies appropriate token types (`InstructionToken`, `OperandSeparatorToken`, `PossibleAddressToken`, and `IntegerToken`) [__init__.py:66-78]. It differentiates between absolute jumps (`dis.hasjabs`) and relative jumps (`dis.hasjrel`) [__init__.py:72-76] to compute accurate target addresses for rendering.

For detailed information on token types, operand padding, and address resolution, see [Disassembly Text Rendering](#2.2).

Sources: `__init__.py:55-81`

---

## 2.3. Registration and Limitations / Roadmap

The plugin registers the architecture with Binary Ninja using `Python.register()` at module initialization [__init__.py:89]. Low-level intermediate language (LLIL) lifting is currently stubbed out via `perform_get_instruction_low_level_il`, which returns `None` [__init__.py:84-86], meaning advanced analysis features relying on LLIL are not yet supported.

```mermaid
title "Binary Ninja Core Integration Flow"
graph TD
    Init["__init__.py"] --> Reg["Python.register"]
    Reg --> BN["BinaryNinja Architecture Registry"]
    BN --> Info["perform_get_instruction_info"]
    BN --> Text["perform_get_instruction_text"]
    BN --> IL["perform_get_instruction_low_level_il (Unimplemented)"]
```
Sources: `__init__.py:84-89`

For detailed information on architecture registration, unimplemented LLIL lifting, and future roadmap items, see [Registration and Limitations / Roadmap](#2.3).

Sources: `__init__.py:84-89`

---

# Page: Instruction Decoding and Control Flow

# Instruction Decoding and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)

</details>



## Purpose and Scope

This page covers the technical implementation of instruction decoding and control flow analysis within the `bnpy` Binary Ninja architecture plugin. Specifically, it details the `Python.perform_get_instruction_info` method, which is responsible for parsing raw byte streams into Binary Ninja `InstructionInfo` objects, handling variable instruction lengths (1 vs. 3 bytes), validating opcodes against Python 2.7 `dis` module mappings, and mapping control flow primitives (such as conditional jumps, unconditional jumps, loops, and function returns) to Binary Ninja's `BranchType` enumeration.

Sources: [__init__.py:7-52]()

---

## Instruction Decoding Workflow

When Binary Ninja requests architecture details for a given offset, it invokes `Python.perform_get_instruction_info(self, data, addr)`. The decoding process follows a strict sequence:

1. **Opcode Extraction**: The first byte of the instruction stream (`data[0]`) is unpacked using little-endian unsigned char format (`<B`) to retrieve the integer opcode [__init__.py:16-17]().
2. **Validation**: The opcode is checked against valid opcodes defined in `dis.opmap.values()` [__init__.py:22](). If the opcode is invalid, `i_info` is set to `None` [__init__.py:23]().
3. **Length and Argument Analysis**:
   - If `opkode < dis.HAVE_ARGUMENT`, the instruction is 1 byte long and takes no arguments [__init__.py:27-29]().
   - If `opkode >= dis.HAVE_ARGUMENT`, the instruction is 3 bytes long. A 2-byte signed integer argument is unpacked from `data[1:3]` using little-endian short format (`<h`) [__init__.py:33-35]().

```mermaid
graph TD
    A["Raw Byte Stream data, addr"] --> B["Python.perform_get_instruction_info"]
    B --> C["struct.unpack('<B', data[0])"]
    C --> D{"opkode in dis.opmap.values()?"}
    D -- "No" --> E["Return None Invalid Instruction"]
    D -- "Yes" --> F{"opkode < dis.HAVE_ARGUMENT?"}
    F -- "Yes" --> G["Set i_info.length = 1"]
    F -- "No" --> H["struct.unpack('<h', data[1:3])"]
    H --> I["Set i_info.length = 3 and extract arg"]
    
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```

Sources: [__init__.py:16-52]()

---

## Control Flow and Branch Type Mapping

For instructions that alter control flow, `perform_get_instruction_info` instantiates an `InstructionInfo` object and registers specific branches using `InstructionInfo.add_branch()`. 

### Return Instructions
- **`RETURN_VALUE`**: Mapped to `BranchType.FunctionReturn` [__init__.py:30-31]().

### Conditional Jumps
Python 2.7 bytecode includes conditional jump instructions that evaluate the top of the stack and either fall through or jump to an absolute target:
- **`JUMP_IF_FALSE_OR_POP`**, **`POP_JUMP_IF_FALSE`**:
  - `BranchType.TrueBranch` points to the fall-through address (`addr + 3`) [__init__.py:38-39]().
  - `BranchType.FalseBranch` points to the absolute target (`arg`) [__init__.py:40]().
- **`JUMP_IF_TRUE_OR_POP`**, **`POP_JUMP_IF_TRUE`**:
  - `BranchType.TrueBranch` points to the absolute target (`arg`) [__init__.py:42-43]().
  - `BranchType.FalseBranch` points to the fall-through address (`addr + 3`) [__init__.py:44]().

### Unconditional Jumps and Loops
- **`JUMP_ABSOLUTE`**, **`CONTINUE_LOOP`**:
  - Mapped to `BranchType.UnconditionalBranch` at absolute target `arg` [__init__.py:46-47]().
- **`FOR_ITER`**, **`JUMP_FORWARD`**:
  - Mapped to `BranchType.UnconditionalBranch` at relative target calculated as `addr + arg + 3` [__init__.py:49-50]().

```mermaid
graph TD
    A["Python.perform_get_instruction_info"] --> B{"Check mnemonic"}
    B -- "RETURN_VALUE" --> C["i_info.add_branch BranchType.FunctionReturn"]
    B -- "JUMP_IF_FALSE_OR_POP / POP_JUMP_IF_FALSE" --> D["TrueBranch: addr + 3 <br/> FalseBranch: arg"]
    B -- "JUMP_IF_TRUE_OR_POP / POP_JUMP_IF_TRUE" --> E["TrueBranch: arg <br/> FalseBranch: addr + 3"]
    B -- "JUMP_ABSOLUTE / CONTINUE_LOOP" --> F["UnconditionalBranch: arg"]
    B -- "FOR_ITER / JUMP_FORWARD" --> G["UnconditionalBranch: addr + arg + 3"]

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
```

Sources: [__init__.py:30-50]()

---

# Page: Disassembly Text Rendering

# Disassembly Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)

</details>



## Purpose and Scope
This page details the implementation of instruction text rendering within the `bnpy` architecture plugin. Specifically, it covers how raw Python 2.7 bytecode streams are converted into structured text tokens using Binary Ninja's `InstructionTextToken` API inside `Python.perform_get_instruction_text` [__init__.py:55-81]().

Sources: [__init__.py:55-81]()

---

## Instruction Text Generation and Token Types
The `Python.perform_get_instruction_text` method [__init__.py:55-81]() is responsible for transforming raw bytes (`data`) at a specific address (`addr`) into a list of semantic tokens and returning the total instruction length.

The rendering routine follows these steps:
1. **Opcode Extraction**: The first byte of `data` is unpacked using little-endian unsigned char format (`<B`) [__init__.py:56]().
2. **Validity Check**: The extracted opcode (`opkode`) is validated against `dis.opmap.values()` [__init__.py:58-60](). If invalid, the function returns `None` [__init__.py:60]().
3. **Mnemonic Resolution**: The instruction mnemonic is retrieved via `dis.opname[opkode]` [__init__.py:63]() and wrapped in an `InstructionTextToken` of type `InstructionTextTokenType.InstructionToken` [__init__.py:66]().
4. **Argument Parsing**: If the opcode exceeds or equals `dis.HAVE_ARGUMENT`, a 2-byte signed short integer (`<h`) is unpacked from bytes `1` through `3` [__init__.py:68-69](). Spacing is adjusted using an `OperandSeparatorToken` calculated dynamically based on the mnemonic length (`22 - len(mnemonic)`) [__init__.py:70]().

### Token Types Table

| Token Type Class | Binary Ninja Enum (`InstructionTextTokenType`) | Usage in `bnpy` |
| :--- | :--- | :--- |
| Instruction | `InstructionToken` | Renders the opcode mnemonic (`dis.opname[opkode]`) [__init__.py:66]() |
| Separator | `OperandSeparatorToken` | Aligns operands with dynamic whitespace padding (` ''.rjust(...)`) [__init__.py:70]() |
| Address | `PossibleAddressToken` | Renders target addresses for absolute and relative jumps in hexadecimal format [__init__.py:73](), [__init__.py:76]() |
| Integer | `IntegerToken` | Renders generic integer arguments (non-jumps) as decimal strings [__init__.py:78]() |

Sources: [__init__.py:55-81]()

---

## Operand Formatting: Absolute vs. Relative Jump Targets
When an instruction takes an argument (`opkode >= dis.HAVE_ARGUMENT`), `bnpy` differentiates how the operand value is displayed based on Python's disassembler classification maps (`dis.hasjabs` and `dis.hasjrel`):

- **Absolute Jumps (`dis.hasjabs`)**: The operand `arg` represents an absolute target offset within the code object. It is formatted as a hexadecimal string using `format(arg, 'x')` and emitted as a `PossibleAddressToken` [__init__.py:72-73]().
- **Relative Jumps (`dis.hasjrel`)**: The operand `arg` represents a relative offset. The target address is computed as `addr + arg + 3` (accounting for the 3-byte instruction length) and formatted as a hexadecimal string `PossibleAddressToken` [__init__.py:75-76]().
- **Standard Arguments**: All other arguments are rendered as standard decimal integers using `IntegerToken` [__init__.py:77-78]().

Sources: [__init__.py:68-81]()

---

## Tokenization Data Flow Diagram
The following diagram bridges the natural language concept of instruction text rendering to the specific code entities inside `__init__.py`.

```mermaid
graph TD
    A["Raw Byte Stream data"] --> B["Python.perform_get_instruction_text"]
    B --> C["struct.unpack('<B', data[0])"]
    C --> D{"opkode in dis.opmap.values()?"}
    D -- No --> E["Return None"]
    D -- Yes --> F["dis.opname[opkode]"]
    F --> G["InstructionTextToken(InstructionToken)"]
    G --> H{"opkode >= HAVE_ARGUMENT?"}
    H -- No --> I["Return tokens, length=1"]
    H -- Yes --> J["struct.unpack('<h', data[1:3])"]
    J --> K{"opkode in dis.hasjabs?"}
    K -- Yes --> L["PossibleAddressToken(format(arg, 'x'))"]
    K -- No --> M{"opkode in dis.hasjrel?"}
    M -- Yes --> N["PossibleAddressToken(format(addr + arg + 3, 'x'))"]
    M -- No --> O["IntegerToken(str(arg))"]
    L --> P["Return tokens, length=3"]
    N --> P
    O --> P
```
Sources: [__init__.py:55-81]()

---

## Jump Resolution Architecture
The mapping from Python bytecode metadata categories to Binary Ninja token types is structured as follows:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["Absolute Jump Target"]
        NL2["Relative Jump Target"]
        NL3["Generic Integer Argument"]
    end

    subgraph "Code Entity Space (__init__.py)"
        CE1["dis.hasjabs"] -->|Matches| T1["InstructionTextTokenType.PossibleAddressToken"]
        CE2["dis.hasjrel"] -->|Matches| T2["InstructionTextTokenType.PossibleAddressToken"]
        CE3["Else Condition"] -->|Matches| T3["InstructionTextTokenType.IntegerToken"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
```
Sources: [__init__.py:68-81]()

---

# Page: Registration and Limitations / Roadmap

# Registration and Limitations / Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



## Purpose and Scope

This page details the plugin registration mechanism, current architectural limitations, unimplemented features (such as Low-Level IL lifting and native `.pyc` BinaryView support), and the future roadmap for the `bnpy` architecture plugin.

---

## Plugin Registration (`Python.register()`)

The `bnpy` plugin registers its custom architecture by inheriting from Binary Ninja's base `Architecture` class [__init__.py:7-14]() and invoking the `.register()` method on the `Python` class [__init__.py:89]().

When loaded by Binary Ninja, the interpreter executes `__init__.py`, initializing the class attributes `name` ('Python'), `max_instr_length` (3 bytes), and the dummy stack pointer (`sp` register info) required by Binary Ninja's architecture model [__init__.py:7-14](). Finally, `Python.register()` binds the class to Binary Ninja's architecture registry, enabling users to select 'Python' as an architecture via the UI or API [README.md:34]().

```mermaid
graph TD
    PythonClass["Python"] -->|"inherits from"| ArchitectureBase["Architecture"]
    PythonClass -->|"defines metadata"| RegConfig["name, max_instr_length, regs"]
    PythonClass -->|"invokes"| RegisterMethod["Python.register()"]
    RegisterMethod -->|"binds to"| BinNinjaCore["Binary Ninja Architecture Registry"]
```
*Diagram 1: Natural Language Space mapping to code entities for architecture registration.*

Sources: [__init__.py:7-89](), [README.md:34]()

---

## Unimplemented Low-Level IL Lifting

Currently, `bnpy` does not implement instruction semantics for Binary Ninja's Low-Level IL (LLIL). The lifting method `perform_get_instruction_low_level_il` is stubbed out to return `None`:

```python
    def perform_get_instruction_low_level_il(self, data, addr, il):
        #Not implemented
        return None
```
*(Cited from [__init__.py:84-87]())*

### Implications of Missing LLIL
* **No Data Flow Analysis:** Because IL is absent, Binary Ninja cannot build variable use-def chains or track stack/register state across bytecode instructions.
* **Restricted View Support:** Analysis is limited to linear disassembly token rendering and basic block control flow graph (CFG) generation via `perform_get_instruction_info` [__init__.py:16-52](), without high-level expression trees.

```mermaid
graph TD
    subcode["Code Entity Space"]
    LLILMethod["perform_get_instruction_low_level_il"] -->|"returns None"| MissingIL["No Low-Level IL Available"]
    MissingIL -->|"restricts"| Analysis["Binary Ninja Analysis Engine"]
    Analysis -->|"disables"| Features["Dataflow, Variable Tracking, SSA"]
end
```
*Diagram 2: Mapping architectural limitations to specific codebase functions.*

Sources: [__init__.py:84-87]()

---

## BinaryView TODO and Upstream API Blockers

A primary item on the roadmap is implementing a full-fledged `BinaryView` to natively ingest and parse `.pyc` files directly within Binary Ninja [README.md:66](). 

### Current Workaround
Because a native `BinaryView` is not yet available, users must manually extract bytecode streams from compiled Python files using Python's `marshal` module and write them to raw `.bin` files before loading them into Binary Ninja [README.md:15-32]().

### Upstream API Limitations
Implementing a native `.pyc` BinaryView is blocked by current limitations in the Binary Ninja API, tracked upstream via the following issues cited in the project roadmap [README.md:66-72]():
* **Issue #133:** [Vector35/binaryninja-api #133](https://github.com/Vector35/binaryninja-api/issues/133)
* **Issue #551:** [Vector35/binaryninja-api #551](https://github.com/Vector35/binaryninja-api/issues/551)
* **Issue #728:** [Vector35/binaryninja-api #728](https://github.com/Vector35/binaryninja-api/issues/728)

Sources: [README.md:15-72]()

---

## Roadmap: Constant Inlining and Constant Pools

Beyond BinaryView implementation and LLIL lifting [README.md:66-67](), future improvements target the readability of disassembled instructions [README.md:68]().

| Roadmap Item | Target Code Entity / Context | Description |
| :--- | :--- | :--- |
| **Constant Inlining** | `perform_get_instruction_text` [__init__.py:55-81]() | Inline `co_consts` and `co_names` directly into disassembly operands rather than displaying raw numeric indices [README.md:68](). |
| **IL Lifting** | `perform_get_instruction_low_level_il` [__init__.py:84-87]() | Implement stack-machine to register/IL translation for Python opcodes. |
| **Native BinaryView** | `BinaryView` subclass (Future) | Enable direct loading of `.pyc` files without external `marshal` preprocessing scripts [README.md:15-32, 66](). |

Sources: [README.md:15-72](), [__init__.py:55-87]()

---

# Page: Documentation Assets

# Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/1.png](images/1.png)
- [images/2.png](images/2.png)

</details>



The purpose of this section is to provide a high-level overview of the visual assets located in the `images/` directory [images/1.png:1-1] and [images/2.png:1-1]. These assets serve as documentation references illustrating how `bnpy` renders disassembled Python 2.7 bytecode within the Binary Ninja user interface.

As a parent page, this document outlines the available screenshots at a conceptual level. For detailed breakdowns of what each asset portrays and how it is integrated into project documentation, refer to the child pages:
- For the control flow graph representation, see [Graph View Screenshot](#3.1).
- For the sequential instruction listing, see [Linear View Screenshot](#3.2).

## Documentation Asset Mapping

The following diagram illustrates how documentation references and UI rendering outputs connect the `images/` assets with Binary Ninja's core views.

```mermaid
graph TD
    Readme["README.md"] --> Img1["images/1.png"]
    Readme --> Img2["images/2.png"]
    Img1 --> GraphView["BinaryNinjaGraphView"]
    Img2 --> LinearView["BinaryNinjaLinearView"]
    PythonArch["Python(Architecture)"] --> GraphView
    PythonArch --> LinearView
```
Sources: `images/1.png:1-34`, `images/2.png:1-21`

## Overview of Visual Artifacts

The repository maintains specific visual records to demonstrate the correctness and usability of the `Python(Architecture)` plugin implementation. These images provide immediate visual validation of instruction decoding, basic block construction, and control flow edge generation.

### Pipeline and Rendering Flow

```mermaid
graph LR
    Bytecode["CoCodeBinary"] --> Arch["Python(Architecture)"]
    Arch --> BNUI["BinaryNinjaUI"]
    BNUI --> GraphShot["images/1.png"]
    BNUI --> LinearShot["images/2.png"]
```
Sources: `images/1.png:1-1`, `images/2.png:1-1`

### Graph View Asset
The `images/1.png` asset captures the control flow graph view of a processed Python code object. For details, see [Graph View Screenshot](#3.1).
Sources: `images/1.png:1-34`

### Linear View Asset
The `images/2.png` asset captures the linear disassembly layout, showcasing instruction tokens and operand formatting. For details, see [Linear View Screenshot](#3.2).
Sources: `images/2.png:1-21`

---

# Page: Graph View Screenshot

# Graph View Screenshot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/1.png](images/1.png)

</details>



## Purpose and Scope

This section documents `images/1.png`, which illustrates the Graph View rendered by Binary Ninja when analyzing raw Python 2.7 bytecode using the `bnpy` architecture plugin. It details what visual elements are present in the screenshot, how Binary Ninja's control flow graph (CFG) engine interacts with the plugin's instruction decoding callbacks, and where the asset is referenced in the project documentation.

Sources: [README.md:74-80]()

---

## README Reference and Documentation Context

The `README.md` file includes a dedicated screenshot section that highlights both the graph and linear disassembly views provided by Binary Ninja [README.md:74-84](). Specifically, `images/1.png` is embedded under the `### Graph view` subsection [README.md:77-79]().

```markdown
## Screenshot

### Graph view

![](images/1.png)

### Linear view

![](images/2.png)
```

To produce the state shown in `images/1.png`, a user extracts raw bytecode from a `.pyc` file (via `marshal.load()` and accessing `co_code`), dumps it to disk (e.g., `py_code.bin`), loads the binary blob into Binary Ninja, and selects `Python` as the target architecture by pressing `P` [README.md:15-35]().

Sources: [README.md:15-84]()

---

## Visual Anatomy of the Graph View

The Graph View (`images/1.png`) displays the control flow graph (CFG) of the disassembled Python bytecode. Key features visible in this view include:

1. **Basic Blocks**: Groupings of sequential Python bytecode instructions (`co_code`) that execute without branching.
2. **Control Flow Edges**: Directed arrows representing transitions between basic blocks, driven by Python jump opcodes (such as `POP_JUMP_IF_FALSE`, `JUMP_ABSOLUTE`, or `RETURN_VALUE`).
3. **Instruction Tokens**: Formatted disassembly lines showing instruction mnemonics and operands (e.g., stack indices, constant references, or jump targets) rendered via Binary Ninja's token system.

### Architecture Rendering Pipeline

```mermaid
graph TD
    A["UserPycFile"] -->| "marshal.load()" | B["CodeObject"]
    B -->| "co_code extraction" | C["PyCodeBinFile"]
    C -->| "Loaded into BinaryView" | D["BinaryNinjaCore"]
    D -->| "perform_get_instruction_info" | E["bnpyArchitecturePlugin"]
    D -->| "perform_get_instruction_text" | E
    E -->| "Returns InstructionInfo & Tokens" | F["GraphViewUI"]
    F -->| "Renders images/1.png" | G["CFGDisplay"]

    subgraph "Code Entity Space"
    D
    E
    F
    end

    subgraph "Natural Language Space"
    A
    B
    C
    G
    end
```

Sources: [README.md:15-62](), [README.md:74-80]()

---

## Control Flow Resolution in Graph View

Binary Ninja constructs the graph layout shown in `images/1.png` by querying the architecture plugin for instruction boundaries and branch semantics. 

```mermaid
sequenceDiagram
    participant BN as BinaryNinjaCore
    participant Plugin as bnpyArchitecturePlugin
    
    BN->>Plugin: perform_get_instruction_info(data, addr)
    Plugin-->>BN: InstructionInfo (length, branch types)
    BN->>Plugin: perform_get_instruction_text(data, addr)
    Plugin-->>BN: List[InstructionTextToken], length
    Note over BN,Plugin: CFG edges established based on jump opcodes and RETURN_VALUE
    BN->>UI: Render Graph View (images/1.png)
```

Sources: [README.md:74-80]()

---

# Page: Linear View Screenshot

# Linear View Screenshot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/2.png](images/2.png)

</details>



## Purpose and Scope

This page provides full technical documentation for the linear view screenshot asset located at `images/2.png` [images/2.png:1-21](), which illustrates the linear disassembly output rendered by the `bnpy` Binary Ninja architecture plugin. It details how the screenshot is referenced within `README.md` [README.md:81-83]() and correlates the visual elements in the Binary Ninja UI with the underlying Python 2.7 bytecode instruction rendering logic.

Sources: [README.md:81-83](), [images/2.png:1-21]()

---

## README Reference and Context

The screenshot file `images/2.png` [images/2.png:1-21]() is referenced directly under the documentation section for the linear view in `README.md` [README.md:81-83](). 

```markdown
### Linear view

![](images/2.png)
```
*Cited from [README.md:81-83]()*

When a raw bytecode binary file (extracted via `marshal` or recursive code object dumping) is loaded into Binary Ninja and the user presses `P` to select Python as the architecture [README.md:34](), Binary Ninja invokes the architecture plugin methods to render both graph and linear views. While the graph view (`images/1.png`) shows basic block control flow routing, the linear view (`images/2.png`) presents a sequential listing of instructions, opcodes, operands, and jump targets.

Sources: [README.md:13-36](), [README.md:81-83](), [images/2.png:1-21]()

---

## Visual Anatomy of the Linear View

The linear view render shown in `images/2.png` [images/2.png:1-21]() displays several key syntactic components produced by the `bnpy` architecture plugin:

1. **Address / Offset Column**: Sequential byte offsets corresponding to the raw `co_code` string stream [README.md:28]().
2. **Opcode Representation**: Mnemonic names corresponding to Python 2.7 bytecode instructions (derived from `dis.opname`).
3. **Operand Formatting**: Instruction parameters, such as integer constants, variable indices (`co_names`), or relative/absolute jump offsets resolved by the architecture plugin.
4. **Tokenization**: Structured tokens generated by `perform_get_instruction_text` utilizing Binary Ninja's `InstructionTextToken` structures.

```mermaid
graph TD
    A["UserAction:LoadBinary"] --> B["BinaryNinja:BinaryView"]
    B --> C["PythonArchitecture:__init__.py"]
    C --> D["InstructionDecoding:perform_get_instruction_info"]
    C --> E["TextRendering:perform_get_instruction_text"]
    E --> F["UIComponent:LinearView(images/2.png)"]

    subgraph "Code Entity Space"
    C
    D
    E
    end

    subgraph "Natural Language Space"
    A
    B
    F
    end
```
*Diagram 1: Bridging Natural Language Space (Linear View Screenshot) to Code Entity Space (`bnpy` architecture and text rendering functions).*

Sources: [README.md:28](), [README.md:34](), [images/2.png:1-21]()

---

## Technical Pipeline: From Bytecode Stream to Linear UI

The rendering pipeline that produces the visual output captured in `images/2.png` [images/2.png:1-21]() follows a strict data flow from raw binary streams to UI tokens.

```mermaid
sequenceDiagram
    participant User as "User"
    participant BN as "BinaryNinjaCore"
    participant PyArch as "Python(Architecture)"
    participant Tokenizer as "perform_get_instruction_text"

    User->>BN: "Load py_code.bin & Select Arch 'P'"
    BN->>PyArch: "Request instruction info & disassembly text"
    PyArch->>Tokenizer: "Unpack opcode and argument bytes"
    Tokenizer-->>PyArch: "Return InstructionTextToken list"
    PyArch-->>BN: "Provide formatted lines"
    BN-->>User: "Render Linear View (images/2.png)"
```
*Diagram 2: Sequence of function calls translating bytecode stream into the linear disassembly display.*

Sources: [README.md:34](), [images/2.png:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [plugin.json](plugin.json)

</details>



## Purpose and Scope
This page provides a comprehensive glossary of core terms, data structures, Python standard library modules, Binary Ninja API classes, and bytecode concepts utilized throughout the `bnpy` architecture plugin codebase. It bridges natural language descriptions with exact code entities and definitions used across `__init__.py` and `README.md`.

---

## Glossary Entries

### `bnpy`
The project name and GitHub repository identifier (`https://github.com/extremecoders-re/bnpy`) for the Binary Ninja architecture plugin designed to disassemble raw Python 2.7 bytecode streams [README.md:1-3]().

- **Sources**: [README.md:1-3]()

### `.pyc`
A compiled Python bytecode file format generated by the Python interpreter (version 2.7 in this context). It contains a magic number, timestamp, and a marshaled code object [README.md:15-27]().

- **Sources**: [README.md:15-27]()

### `marshal`
Python's standard library module used for serializing and deserializing Python objects. In `bnpy`, `marshal.load()` is used to unpack the compiled code object from a `.pyc` file stream after skipping the 8-byte header [README.md:18-27]().

- **Sources**: [README.md:18-27]()

### `co_code`
An attribute of a Python code object (`types.CodeType`) containing the raw string/bytes of compiled bytecode instructions. Extracted and dumped to `.bin` files for analysis in Binary Ninja [README.md:28-31]().

- **Sources**: [README.md:28-31]()

### `co_consts`
A tuple attribute of a Python code object containing literal constants used by the bytecode, which may recursively embed nested `types.CodeType` objects for functions or code blocks [README.md:36-52]().

- **Sources**: [README.md:36-52]()

### `co_names`
A tuple attribute of a Python code object containing strings for global variables, attributes, and method names referenced by the bytecode [README.md:68]().

- **Sources**: [README.md:68]()

### `types.CodeType`
The Python type representing a compiled code block. Used in recursive parsing scripts to identify nested code objects inside `co_consts` [README.md:40-52]().

- **Sources**: [README.md:40-52]()

### `Architecture`
A Binary Ninja API base class (`binaryninja.Architecture`) subclassed by `Python` in `__init__.py` to define custom instruction decoding, disassembly rendering, and register sets for an unsupported or custom target architecture [__init__.py:7-13]().

- **Sources**: [__init__.py:7-13]()

### `InstructionInfo`
A Binary Ninja API class used within `perform_get_instruction_info` to report instruction length and control flow branch destinations (`BranchType`) [__init__.py:18-52]().

- **Sources**: [__init__.py:18-52]()

### `BranchType`
A Binary Ninja API enumeration specifying the nature of control flow transfers (e.g., `BranchType.FunctionReturn`, `BranchType.TrueBranch`, `BranchType.FalseBranch`, `BranchType.UnconditionalBranch`) [__init__.py:31-50]().

- **Sources**: [__init__.py:31-50]()

### `InstructionTextToken`
A Binary Ninja API class used inside `perform_get_instruction_text` to construct formatted disassembly output using token types like `InstructionTextTokenType.InstructionToken`, `OperandSeparatorToken`, `PossibleAddressToken`, and `IntegerToken` [__init__.py:66-78]().

- **Sources**: [__init__.py:66-78]()

### `LLIL` (Low Level Intermediate Language)
Binary Ninja's low-level intermediate representation. In `bnpy`, `perform_get_instruction_low_level_il` is currently a stub returning `None` as IL lifting is unimplemented [__init__.py:84-86]().

- **Sources**: [__init__.py:84-86]()

### `BinaryView`
A Binary Ninja API concept representing a view over binary data. A full-fledged `BinaryView` for `.pyc` files is planned to replace manual extraction scripts, pending upstream API improvements [README.md:64-66]().

- **Sources**: [README.md:64-66]()

### `dis.opmap`, `dis.opname`, `dis.HAVE_ARGUMENT`, `dis.hasjabs`, `dis.hasjrel`
Modules and attributes from Python's standard `dis` module used to map bytecode opcodes to mnemonics, check argument thresholds, and identify absolute vs. relative jump instructions during decoding and rendering [__init__.py:3-76]().

- **Sources**: [__init__.py:3-76]()

### Graph vs. Linear View
Binary Ninja UI perspectives showing control flow graphs (branching blocks via `images/1.png`) and sequential instruction listings (`images/2.png`) [README.md:77-83]().

- **Sources**: [README.md:77-83]()

---

## Entity Mapping Diagram

The following diagram maps high-level glossary concepts to their concrete code entities and file locations within `bnpy`.

```mermaid
graph TD
    A["Natural Language Concept"] --> B["Code Entity / API Class"]
    
    subgraph NaturalSpace ["Natural Language Space"]
        N1["Raw Bytecode Stream"]
        N2["Architecture Definition"]
        N3["Instruction Decoding"]
        N4["Disassembly Rendering"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        C1["README.md:co_code"]
        C2["__init__.py:Python(Architecture)"]
        C3["__init__.py:perform_get_instruction_info"]
        C4["__init__.py:perform_get_instruction_text"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
```
Sources: [README.md:28](), [__init__.py:7](), [__init__.py:16](), [__init__.py:55]()

---

## Control Flow & API Data Mapping Diagram

```mermaid
graph TD
    subgraph DataFlow ["Bytecode Processing Data Flow"]
        D1["example.pyc"] -->|marshal.load| D2["types.CodeType"]
        D2 -->|co_code bytes| D3["py_code.bin"]
        D3 -->|Binary Ninja Load| D4["Python(Architecture)"]
        D4 -->|perform_get_instruction_info| D5["InstructionInfo & BranchType"]
        D4 -->|perform_get_instruction_text| D6["InstructionTextToken"]
    end
```
Sources: [README.md:21-34](), [__init__.py:16-81]()