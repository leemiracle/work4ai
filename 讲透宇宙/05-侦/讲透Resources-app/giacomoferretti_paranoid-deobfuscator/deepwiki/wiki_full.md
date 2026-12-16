# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [paranoid_deobfuscator/__init__.py](paranoid_deobfuscator/__init__.py)

</details>



paranoid-deobfuscator is a specialized static analysis utility designed to reverse string encryption and obfuscation applied by the [Paranoid](https://github.com/MichaelRocks/paranoid) and [LSParanoid](https://github.com/LSPosed/LSParanoid) obfuscation schemes on Android application binaries [README.md:1-13](). It targets disassembled Smali assembly files, recovering original strings to facilitate reverse engineering and security audits.

---

## 1.1. Purpose & Scope

The primary objective of `paranoid-deobfuscator` is to parse Android Smali code, locate scrambled string chunks and decryption invocations (such as calls to `getString`), reconstruct the original plain-text strings using XorShift-based state tracking, and rewrite the Smali files in-place [README.md:1-13](). 

This page provides a high-level summary of the tool's architecture, problem domain, and repository layout. For concrete setup instructions and step-by-step disassembly/assembly workflows, see [Getting Started & Workflows](#1.1). For an in-depth mathematical and conceptual explanation of how the Paranoid obfuscation scheme operates and how reconstruction is performed, see [How Paranoid Obfuscation Works](#1.2).

Sources: `README.md:1-13`, `paranoid_deobfuscator/__init__.py:15-27`

---

## 1.2. The Paranoid & LSParanoid Obfuscation Problem

Paranoid and LSParanoid are compile-time obfuscators for Android DEX bytecode that target string literals. Instead of storing strings in plaintext within the DEX file, the obfuscator:
1. Extracts all string literals into encrypted chunk arrays.
2. Replaces direct string references with calls to synthetic decryption methods (typically identified by specific signature constants).
3. Utilizes pseudo-random number generators (PRNGs) such as XorShift seeded with runtime or compile-time constants to index and decode string chunks dynamically.

Static analysis tools fail to read these obfuscated binaries because strings appear as meaningless byte arrays or index lookups. `paranoid-deobfuscator` solves this by statically evaluating the decryption routines, computing the chunk indices, and replacing the obfuscated helper invocations back into direct string loading instructions.

```mermaid
graph TD
    ObfuscatedAPK[""Obfuscated APK / DEX""[APK/DEX]] -->| "apktool d / baksmali d" | SmaliDir[""Smali Directory""[Smali Directory]]
    SmaliDir -->| "ParanoidSmaliDeobfuscator" | DeobEngine[""Deobfuscation Engine""[paranoid_deobfuscator.paranoid.parser]]
    DeobEngine -->| "Reconstruct Strings" | CleanSmali[""Deobfuscated Smali""[Clean Smali]]
    CleanSmali -->| "apktool b / smali a" | FinalBinary[""Clean APK / DEX""[Clean Binary]]
```

Sources: `README.md:79-92`

---

## 1.3. Repository Architecture & Layout

The codebase is organized into modular subpackages handling CLI parsing, low-level Smali instruction modeling, and high-level cryptographic/obfuscation state machine resolution.

```mermaid
graph TD
    Root[""Repository Root""[paranoid-deobfuscator]] --> CLI[""CLI Module""[paranoid_deobfuscator.cli]]
    Root --> SmaliPkg[""Smali Parsing Library""[paranoid_deobfuscator.smali]]
    Root --> ParanoidPkg[""Obfuscation Engine""[paranoid_deobfuscator.paranoid]]
    
    CLI -->| "Invokes" | ParanoidPkg
    ParanoidPkg -->| "Uses Models" | SmaliPkg
```

### Module Responsibilities

| Package / Module | Role & Primary Entities |
| :--- | :--- |
| `paranoid_deobfuscator.cli` | Click-based command tree (`deobfuscate` and `helpers`) [README.md:38-77]. |
| `paranoid_deobfuscator.smali` | Instruction parsing regexes (`SmaliInstr*`), class/field/method models, and register state tracking (`SmaliRegister`). |
| `paranoid_deobfuscator.paranoid` | State machine parser (`ParanoidSmaliParser`), string chunk reconstruction algorithms, and encoding signature constants. |

Sources: `README.md:38-77`, `paranoid_deobfuscator/__init__.py:1-27`

---

## 1.4. Related Child Pages

- **[Getting Started & Workflows](#1.1)** — Covers installation via Poetry/pip, APK workflows using `apktool`, DEX workflows using `smali`/`baksmali`, verbose logging flags, and version metadata handling.
- **[How Paranoid Obfuscation Works](#1.2)** — Covers the underlying Paranoid scheme details including string chunks, `getString` ID encoding, XorShift random state generation, chunk bounds (`MAX_CHUNK_LENGTH`), and numpy-backed arithmetic reversal.

Sources: `README.md:1-109`, `paranoid_deobfuscator/__init__.py:1-27`

---

# Page: Getting Started & Workflows

# Getting Started & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paranoid_deobfuscator/__init__.py](paranoid_deobfuscator/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose & Scope

This page covers the initial setup, installation procedures, version metadata management, and operational workflows for `paranoid-deobfuscator`. It details how the command-line interface (CLI) is exposed via Poetry configuration, how version metadata is structured, and the step-by-step procedures required to process compiled Android APK and DEX targets using auxiliary tools (`apktool`, `baksmali`, and `smali`).

Sources: `[pyproject.toml:1-35]`, `[README.md:1-96]`, `[paranoid_deobfuscator/__init__.py:1-27]()`

---

## Installation & Environment Setup

`paranoid-deobfuscator` can be installed via standard Python packaging tools or built locally using Poetry. The package requires Python `^3.10` and depends on `click` for command-line parsing and `numpy` for numeric chunk reconstruction arithmetic `[pyproject.toml:21-25]()`.

### Installation Options

* **Using `pip`**:
  ```bash
  pip install paranoid-deobfuscator
  ```
* **Using `pipx` (Recommended for CLI isolation)**:
  ```bash
  pipx install paranoid-deobfuscator
  ```
* **Local Development via Poetry**:
  Clone the repository and install dependencies including development and test groups:
  ```bash
  git clone https://github.com/giacomoferretti/paranoid-deobfuscator
  cd paranoid-deobfuscator
  poetry install
  ```

Sources: `[README.md:19-33]`, `[pyproject.toml:21-32]()`

---

## CLI Entrypoint & Version Metadata

The CLI entrypoint is defined in `pyproject.toml` under `[tool.poetry.scripts]`, mapping the `paranoid-deobfuscator` executable directly to `paranoid_deobfuscator.__main__:cli` `[pyproject.toml:33-34]()`.

### Version Metadata

Version information is centralized in `paranoid_deobfuscator/__init__.py`. The version components and issue tracking variables are defined as follows:

```python
__version_major__ = 3
__version_minor__ = 0
__version_patch__ = 2
__version_metadata__ = ""
__version__ = f"{__version_major__}.{__version_minor__}.{__version_patch__}{__version_metadata__}"
__issue_tracker__ = "https://github.com/giacomoferretti/paranoid-deobfuscator/issues"
```

The `report_github_issue_message` function formats error reporting templates when unexpected parsing exceptions occur `[paranoid_deobfuscator/__init__.py:23-27]()`.

### Global CLI Options

The top-level CLI accepts a verbosity flag `-v` / `--verbose` which configures logging output levels during the deobfuscation pass `[README.md:43-45]()`.

Sources: `[pyproject.toml:1-35]`, `[paranoid_deobfuscator/__init__.py:15-27]`, `[README.md:38-50]()`

---

## Workflows

The deobfuscator operates on disassembled Smali files rather than raw binary DEX or APK files directly. Therefore, standard reverse-engineering utilities must be used to unpack and repack the target application.

```mermaid
graph TD
    subgraph "External Tool Space"
        ApktoolDecode["apktool d app.apk"]
        BaksmaliDecode["baksmali d classes.dex"]
        ApktoolBuild["apktool b app"]
        SmaliAssemble["smali a out"]
    end

    subgraph "Code Entity Space"
        CliMain["paranoid_deobfuscator.__main__:cli"]
        DeobfuscateCmd["paranoid_deobfuscator.cli:deobfuscate"]
        Engine["paranoid_deobfuscator.paranoid.parser:ParanoidSmaliParser"]
    end

    AppApk["app.apk"] --> ApktoolDecode
    ApktoolDecode --> SmaliFiles["Smali Directory (app/)"]
    SmaliFiles --> CliMain
    
    ClassesDex["classes.dex"] --> BaksmaliDecode
    BaksmaliDecode --> OutDir["Smali Directory (out/)"]
    OutDir --> CliMain

    CliMain --> DeobfuscateCmd
    DeobfuscateCmd --> Engine
    
    Engine --> RewrittenFiles["Rewritten Smali Files"]
    RewrittenFiles --> ApktoolBuild
    RewrittenFiles --> SmaliAssemble
    
    ApktoolBuild --> DeobfuscatedApk["Deobfuscated APK"]
    SmaliAssemble --> DeobfuscatedDex["classes.dex"]
```
*Figure 1: End-to-end execution flow bridging external packaging tools with core Python code entities.*

Sources: `[README.md:79-92]()`

---

### APK Workflow (Apktool)

When targeting an Android Application Package (`.apk`), use [Apktool](https://github.com/iBotPeaches/Apktool) to decode the resource and smali files, execute the deobfuscator, and rebuild the APK.

1. **Decode the APK**:
   ```bash
   apktool d app.apk
   ```
   This generates a directory named `app/` containing the disassembled smali code.

2. **Run the Deobfuscator**:
   ```bash
   paranoid-deobfuscator deobfuscate app
   ```
   Or using python directly:
   ```bash
   python -m paranoid_deobfuscator app
   ```

3. **Rebuild the APK**:
   ```bash
   apktool b app
   ```

Sources: `[README.md:79-84]()`

---

### DEX Workflow (Smali / Baksmali)

When targeting a raw Dalvik Executable (`classes.dex`), use `baksmali` to disassemble, run the deobfuscator, and assemble back using `smali`.

1. **Disassemble the DEX**:
   ```bash
   baksmali d classes.dex
   ```
   This generates an output directory (`out/`) containing smali files.

2. **Run the Deobfuscator**:
   ```bash
   paranoid-deobfuscator deobfuscate out
   ```

3. **Assemble back to DEX**:
   ```bash
   smali a out
   ```
   This produces a deobfuscated `classes.dex` file.

Sources: `[README.md:86-91]()`

---

## CLI Command Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        CLI["paranoid_deobfuscator.__main__:cli"]
        DeobfuscateCommand["paranoid_deobfuscator.cli:deobfuscate"]
        HelpersCommand["paranoid_deobfuscator.cli:helpers"]
        ExtStrings["paranoid_deobfuscator.cli:extract_strings"]
        ExtChunks["paranoid_deobfuscator.cli:extract_chunks"]
        DeobString["paranoid_deobfuscator.cli:deobfuscate_string"]
    end

    CLI -->|"--verbose, -v"| DeobfuscateCommand
    CLI -->|"--verbose, -v"| HelpersCommand
    HelpersCommand --> ExtStrings
    HelpersCommand --> ExtChunks
    HelpersCommand --> DeobString
```
*Figure 2: Mapping of CLI commands to underlying entrypoint modules.*

Sources: `[pyproject.toml:33-34]`, `[README.md:38-77]()`

---

# Page: How Paranoid Obfuscation Works

# How Paranoid Obfuscation Works

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py](paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py)
- [paranoid_deobfuscator/paranoid/RandomHelper.py](paranoid_deobfuscator/paranoid/RandomHelper.py)

</details>



This page provides a conceptual and technical explanation of the string obfuscation scheme implemented by the [Paranoid](https://github.com/MichaelRocks/paranoid) and [LSParanoid](https://github.com/LSPosed/LSParanoid) compilers (`v0.3.0+`), and details how `paranoid-deobfuscator` mathematically reverses it to reconstruct original strings during static analysis.

---

## 1. Overview of the Paranoid Scheme

The Paranoid obfuscation engine replaces literal strings within an Android application's DEX bytecode with encoded 64-bit integer identifiers. At runtime, these identifiers are passed to a generated helper method (`DeobfuscatorHelper.getString`) along with a collection of string chunks stored in the application's resources or generated fields. 

Deobfuscation requires reversing this process by:
1. Parsing the 64-bit obfuscated string ID.
2. Initializing a pseudo-random number generator (PRNG) state using a MurmurHash3-derived hashing function.
3. Iterating through the PRNG state stream to decode the starting chunk index and string length.
4. Extracting characters from the string chunks and re-assembling them into unicode-escaped byte sequences.

Sources:
- `README.md:10-13`
- `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:15-18`

---

## 2. PRNG and Random State (`RandomHelper`)

The cryptographic/pseudorandom foundation of Paranoid relies on a custom PRNG state machine converted directly from the upstream Java implementations. It utilizes a MurmurHash3 "Mix4" variant for seeding and a custom shift-rotate state evolution function.

### Seeding and State Evolution
- `RandomHelper.seed(x)` takes a 64-bit integer, applies XOR and bit shifts, and multiplies by large constants (`0x62A9D9ED799705F5` and `0xCB24D0A5C88C35B3`) to generate an initial 32-bit state shifted into a 64-bit integer (`[paranoid_deobfuscator/paranoid/RandomHelper.py:24-32]()`).
- `RandomHelper.next(state)` advances the 64-bit PRNG state by splitting it into 16-bit registers (`s0` and `s1`), applying bitwise rotations via `RandomHelper.rotl()`, and combining them back into a new 64-bit integer state (`[paranoid_deobfuscator/paranoid/RandomHelper.py:42-64]()`).

```mermaid
graph TD
    A["Obfuscated ID (64-bit int)"] --> B["RandomHelper.seed(x)"]
    B --> C["MurmurHash3 Mix4 Variant"]
    C --> D["Initial PRNG State (64-bit)"]
    D --> E["RandomHelper.next(state)"]
    E --> F["Bitwise Rotation & Mixing (rotl)"]
    F --> G["Next PRNG State"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: PRNG Initialization and State Evolution Flow*

Sources:
- `paranoid_deobfuscator/paranoid/RandomHelper.py:24-64`

---

## 3. String Chunks and Indexing

To prevent storing plaintext strings consecutively, Paranoid splits application strings across an array of chunk segments. Each chunk has a maximum length defined by `MAX_CHUNK_LENGTH`:

```python
MAX_CHUNK_LENGTH = 0x1FFF
```
*(Source: `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:25-25`)*

When a character needs to be retrieved during deobfuscation, `DeobfuscatorHelper.getCharAt()` computes the specific chunk partition and offset using modulo and integer division arithmetic against `MAX_CHUNK_LENGTH`:

```python
chunk = chunks[int(char_index / MAX_CHUNK_LENGTH)]
char = chunk[int(char_index % MAX_CHUNK_LENGTH)]
```
*(Source: `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:51-52`)*

Sources:
- `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:25-54`

---

## 4. String Reconstruction Algorithm (`DeobfuscatorHelper.getString`)

The core string recovery routine (`DeobfuscatorHelper.getString`) orchestrates the reversal of the encoded string ID. 

### Data Flow and Execution Steps
1. **ID Normalization**: The input ID is converted to an unsigned 64-bit integer via `utils.to_int(id, 64, signed=False)` (`[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:29-29]()`).
2. **Seed & Initial State**: The lower 32 bits of the ID seed the PRNG (`[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:31-32]()`).
3. **Index Extraction**: Successive calls to `RandomHelper.next()` extract bits that are XORed with the upper bits of the ID to resolve the starting character index (`[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:33-37]()`).
4. **Length & Character Iteration**: The string length and individual characters are decoded sequentially by advancing the PRNG state and combining character values via bitwise operations (`[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:38-45]()`).

```mermaid
graph TD
    ID["getString(id, chunks)"] --> Norm["utils.to_int(id)"]
    Norm --> Seed["RandomHelper.seed()"]
    Seed --> Next1["RandomHelper.next()"]
    Next1 --> Extract["Compute Index & Length"]
    Extract --> Loop["Iterate length times"]
    Loop --> GetChar["DeobfuscatorHelper.getCharAt()"]
    GetChar --> Format["Map to unicode-escape bytes"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Deobfuscation Pipeline and Data Flow*

Sources:
- `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:28-47`

---

## 5. Summary of Key Code Entities

The following table maps the conceptual entities of the Paranoid scheme to their concrete codebase implementations:

| Conceptual Entity | Code Entity / Function | File Location |
| :--- | :--- | :--- |
| **PRNG Seeder** | `RandomHelper.seed()` | `paranoid_deobfuscator/paranoid/RandomHelper.py:25-33` |
| **State Evolution** | `RandomHelper.next()` | `paranoid_deobfuscator/paranoid/RandomHelper.py:42-64` |
| **Bitwise Rotation** | `RandomHelper.rotl()` | `paranoid_deobfuscator/paranoid/RandomHelper.py:35-40` |
| **String Decoder** | `DeobfuscatorHelper.getString()` | `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:28-46` |
| **Character Lookup** | `DeobfuscatorHelper.getCharAt()` | `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:49-54` |
| **Chunk Limit Constant** | `MAX_CHUNK_LENGTH` | `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:25-25` |

Sources:
- `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:25-54`
- `paranoid_deobfuscator/paranoid/RandomHelper.py:25-64`

---

# Page: CLI Layer

# CLI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/__main__.py](paranoid_deobfuscator/__main__.py)
- [paranoid_deobfuscator/commands/__init__.py](paranoid_deobfuscator/commands/__init__.py)

</details>



## Purpose and Scope

The CLI layer provides the user-facing command-line interface for `paranoid-deobfuscator`, implemented using the `click` package [paranoid_deobfuscator/__main__.py:17]. It coordinates execution entrypoints, global options such as verbosity configuration, and delegates execution to specialized command modules.

Sources: [paranoid_deobfuscator/__main__.py:15-37]()

---

## Click-Based Command Tree and Entrypoint Wiring

The command-line interface is initialized in `paranoid_deobfuscator/__main__.py` through the root `cli` Click group [paranoid_deobfuscator/__main__.py:24-26]. This root group registers global options, configures runtime logging levels based on the user's choices, and aggregates the subcommand groups.

The `-v` / `--verbose` option toggles the logging level between `logging.INFO` and `logging.DEBUG` and adjusts the logging format string to include logger names [paranoid_deobfuscator/__main__.py:25-30]. The command tree binds two main subcommand namespaces: `deobfuscate` and `helpers` [paranoid_deobfuscator/__main__.py:33-34].

```mermaid
title "CLI Entrypoint and Command Tree Wiring"
graph TD
    Main["paranoid_deobfuscator/__main__.py"] -->|defines| CliGroup["cli() @click.group()"]
    CliGroup -->|option| VerboseOpt["-v / --verbose flag"]
    VerboseOpt -->|sets level & format| LoggingConfig["logging.basicConfig()"]
    CliGroup -->|adds command| DeobfuscateCmd["deobfuscate.cli"]
    CliGroup -->|adds command| HelpersCmd["helpers.cli"]
```
Sources: [paranoid_deobfuscator/__main__.py:24-37]()

---

## deobfuscate Command

The `deobfuscate` command is the core execution pipeline of `paranoid-deobfuscator`. It scans input directories or files containing Smali code, executes a two-pass discovery and rewriting process, handles complex block structures like `try`-blocks and `nop` instructions safely, and performs atomic file writes.

For deep technical details on the two-pass pipeline, instruction filtering, try-block handling, and atomic writes, see [deobfuscate Command](#2.1).

Sources: [paranoid_deobfuscator/__main__.py:33](), [paranoid_deobfuscator/commands/__init__.py:1-1]()

---

## helpers Commands

The `helpers` command group provides administrative and low-level diagnostic subcommands. These include utilities to extract raw string arrays (`extract-strings`), extract obfuscated chunk dictionaries (`extract-chunks`), and directly deobfuscate specific encrypted string identifiers (`deobfuscate-string`), often interacting with intermediate JSON chunk artifacts.

For detailed descriptions of each helper subcommand and their JSON data contracts, see [helpers Commands](#2.2).

Sources: [paranoid_deobfuscator/__main__.py:34](), [paranoid_deobfuscator/commands/__init__.py:1-1]()

---

```mermaid
title "CLI Command Hierarchy to Code Entities"
graph LR
    Entry["__main__.py:cli()"] -->|subcommand| DeobF["deobfuscate.cli"]
    Entry -->|subcommand| Helpers["helpers.cli"]
    Helpers -->|subcommand| ExtStr["extract-strings"]
    Helpers -->|subcommand| ExtChk["extract-chunks"]
    Helpers -->|subcommand| DeobStr["deobfuscate-string"]
```
Sources: [paranoid_deobfuscator/__main__.py:24-37]()

---

# Page: deobfuscate Command

# deobfuscate Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/commands/deobfuscate.py](paranoid_deobfuscator/commands/deobfuscate.py)

</details>



This page documents section 2.1 of the CLI layer, detailing the implementation of the `ParanoidSmaliDeobfuscator` class and the two-pass discovery and rewriting pipeline within `paranoid-deobfuscator`. It covers string decryption state tracking, try-block and NOP handling, register state maintenance, and atomic temporary file operations.

---

## Core Pipeline & Architecture

The `ParanoidSmaliDeobfuscator` class orchestrates the analysis and modification of obfuscated Smali source files. It reads an input Smali file line-by-line, tracks virtual and physical register states, identifies calls to the string decryption target method, resolves the encrypted string chunks using the Paranoid decryption engine, and writes the rewritten code out via atomic temporary files.

The following class diagram illustrates the primary components and data structures used during the deobfuscation process:

```mermaid
classDiagram
    class ParanoidSmaliDeobfuscator {
        +filepath: pathlib.Path | str
        +file: TextIO
        +tmp_file: NamedTemporaryFile
        +target_method: paranoid.SmaliMethod
        +obfuscated_chunks: List[str]
        +state: State
        +__init__(filepath, target_method, obfuscated_chunks)
        +process(line: str, line_num: int) str | None
        +_reset_state(key_to_reset: str | None)
        +get_fully_qualified_class_name(line: str) str
    }

    class SmaliRegisterEncoder {
        +default(o)
    }

    class ParanoidSmaliDeobfuscatorError {
        +message: str
        +extra: Dict[str, Any]
        +__init__(message, extra)
    }

    class State {
        +class_name: str
        +registers: Dict[str, SmaliRegister]
        +last_deobfuscated_string: str | None
        +inside_try_block: bool
    }

    ParanoidSmaliDeobfuscator --> SmaliRegisterEncoder : "uses"
    ParanoidSmaliDeobfuscator --> ParanoidSmaliDeobfuscatorError : "raises"
    ParanoidSmaliDeobfuscator --> State : "maintains"
```

*Sources: [paranoid_deobfuscator/commands/deobfuscate.py:37-93]()*, *[paranoid_deobfuscator/commands/deobfuscate.py:107-185]*

---

## State Management & Register Tracking

The deobfuscator maintains a local execution state per method or file scope, represented by the `State` TypedDict structure [paranoid_deobfuscator/commands/deobfuscate.py:56-61](). The state tracks:
- `class_name`: The fully-qualified name of the class currently being parsed [paranoid_deobfuscator/commands/deobfuscate.py:57]().
- `registers`: A mapping of register names (e.g., `v0`, `v1`, `p0`) to `SmaliRegister` instances [paranoid_deobfuscator/commands/deobfuscate.py:58]().
- `last_deobfuscated_string`: The string result from the most recent `getString` invocation, reset if flow control or new invokes occur [paranoid_deobfuscator/commands/deobfuscate.py:59]().
- `inside_try_block`: A boolean flag indicating whether the parser is currently inside a try-catch block [paranoid_deobfuscator/commands/deobfuscate.py:60]().

When processing a Smali line, the parser inspects instruction prefixes:
1. **Class declarations (`.class`)**: Extracts and stores the fully-qualified class name [paranoid_deobfuscator/commands/deobfuscate.py:121-123]().
2. **Constants (`const`)**: Parses constant instructions using `SmaliInstrConst` and binds constant register values like `SmaliRegisterConst` [paranoid_deobfuscator/commands/deobfuscate.py:126-133]().
3. **Static method invocations (`invoke-static`)**: Detects target string decryption method calls by checking matching classes, method signatures, return types, and argument lengths [paranoid_deobfuscator/commands/deobfuscate.py:136-162]().

*Sources: [paranoid_deobfuscator/commands/deobfuscate.py:56-162]()*

---

## Try-Block & NOP Handling

Obfuscated Paranoid code often wraps string retrieval logic inside try-catch blocks to hinder analysis or handle dynamic chunk resolution exceptions. `ParanoidSmaliDeobfuscator` tracks these boundaries explicitly via labels:

- `:try_start` flags set `inside_try_block` to `True` [paranoid_deobfuscator/commands/deobfuscate.py:112-114]().
- `:try_end` flags reset `inside_try_block` to `False` [paranoid_deobfuscator/commands/deobfuscate.py:116-118]().

When instructions or decryption calls are replaced or removed, comments such as `REMOVED_COMMENT` are injected containing the version metadata (`deobfuscator_version`), preserving file structure integrity without violating Smali syntax rules [paranoid_deobfuscator/commands/deobfuscate.py:32-34]().

*Sources: [paranoid_deobfuscator/commands/deobfuscate.py:32-34](), [paranoid_deobfuscator/commands/deobfuscate.py:112-118]*

---

## Atomic Temp-File Writes

To ensure that file modifications are robust and prevent data corruption or partial writes during execution, `ParanoidSmaliDeobfuscator` uses atomic write patterns backed by Python's `NamedTemporaryFile` [paranoid_deobfuscator/commands/deobfuscate.py:75]().

The sequence of file handling is outlined below:
1. The input file is opened in read mode (`r`) [paranoid_deobfuscator/commands/deobfuscate.py:74]().
2. A temporary file (`tmp_file`) is created in the same directory as the target file to ensure matching filesystem mount points for atomic renames [paranoid_deobfuscator/commands/deobfuscate.py:75]().
3. Processed and rewritten lines are streamed into `tmp_file`.
4. Upon successful completion, the temporary file replaces the original target file.

```mermaid
sequenceDiagram
    participant CLI as "DeobfuscateCommand"
    participant Engine as "ParanoidSmaliDeobfuscator"
    participant FS as "Filesystem"

    CLI->>Engine: "__init__(filepath, target_method, chunks)"
    Engine->>FS: "open(filepath, 'r')"
    Engine->>FS: "NamedTemporaryFile(dir=filepath.parent)"
    loop Line Processing
        Engine->>Engine: "process(line, line_num)"
        Engine->>FS: "Write modified/unmodified line to tmp_file"
    end
    Engine->>FS: "Close and replace original filepath with tmp_file"
```

*Sources: [paranoid_deobfuscator/commands/deobfuscate.py:62-76]()*, *[paranoid_deobfuscator/commands/deobfuscate.py:107-185]*

---

# Page: helpers Commands

# helpers Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/commands/helpers.py](paranoid_deobfuscator/commands/helpers.py)

</details>



The `helpers` command group provides auxiliary command-line utilities within `paranoid-deobfuscator` for inspecting, extracting, and auditing Paranoid-obfuscated Android applications at the Smali level without executing a full rewriting pass. These subcommands (`extract-strings`, `extract-chunks`, and `deobfuscate-string`) allow security analysts to inspect hidden string arrays, serialize chunk artifacts to JSON, and deobfuscate specific integer keys interactively.

Sources: `paranoid_deobfuscator/commands/helpers.py:28-30`

---

## Command Group Architecture

The `helpers` group is defined using the `click` library as a command group entrypoint. It acts as a namespace for secondary analytical subcommands that do not perform full APK/DEX code rewriting, but instead extract state artifacts or run single-string queries.

```mermaid
graph TD
    A["CLI Entrypoint: cli()"] --> B["Command: extract_strings()"]
    A --> C["Command: extract_chunks()"]
    A --> D["Command: deobfuscate_string()"]
    B --> E["SmaliParser: ParanoidSmaliParser"]
    C --> E
    E --> F["Constants: PARANOID_GET_STRING_CONST_SIGNATURE"]
```

Sources: `paranoid_deobfuscator/commands/helpers.py:28-30`

---

## `extract-strings` Subcommand

The `extract-strings` subcommand scans a directory containing extracted Smali files, identifies the single `getString` method signature and its corresponding obfuscated string array field, decodes the Unicode string chunks, parses all invocations of the target method across the codebase, and prints every deobfuscated string alongside its integer identifier.

### Implementation Details

1. **Smali Discovery & Parsing**: Iterates over all `.smali` files in the target directory using `pathlib.Path.rglob("*.smali")` and feeds line-by-line inputs into `paranoid.ParanoidSmaliParser` [paranoid_deobfuscator/commands/helpers.py:40-45]().
2. **Method & Field Fingerprinting**: Collects methods matching `PARANOID_GET_STRING_CONST_SIGNATURE`, argument types, and return types [paranoid_deobfuscator/commands/helpers.py:48-55](). Simultaneously, it tracks fields with type `[Ljava/lang/String;` representing obfuscated string chunks [paranoid_deobfuscator/commands/helpers.py:57-59]().
3. **Chunk Decoding & Evaluation**: Decodes extracted raw chunks via `decode_unicode_chunks` [paranoid_deobfuscator/commands/helpers.py:117](), collects call arguments to the target `getString` method [paranoid_deobfuscator/commands/helpers.py:111](), and passes them to `paranoid.deobfuscate_string()` [paranoid_deobfuscator/commands/helpers.py:127]().

```mermaid
graph TD
    subcol["Natural Language & Code Mapping"]
    TargetDir["Target Directory: target"] --> RGlob["File Search: rglob('*.smali')"]
    RGlob --> Parser["Parser Engine: ParanoidSmaliParser"]
    Parser --> Fingerprint["Method Signature Check: PARANOID_GET_STRING_CONST_SIGNATURE"]
    Fingerprint --> Chunks["Chunk Extraction: potential_obfuscated_string_arrays"]
    Chunks --> Decode["Unicode Decoder: decode_unicode_chunks"]
    Decode --> Deobf["String Deobfuscation: deobfuscate_string"]
```

Sources: `paranoid_deobfuscator/commands/helpers.py:33-128`, `paranoid_deobfuscator/encoding.py:22`

---

## `extract-chunks` Subcommand

The `extract-chunks` subcommand locates the obfuscated string array within a target Smali directory and serializes the raw chunk structures into a standalone JSON file artifact. This JSON artifact can later be used for offline analysis or targeted string reconstruction without needing access to the original Smali codebase.

### Data Flow for JSON Artifacts

```mermaid
graph TD
    A["Smali Files: target"] --> B["ParanoidSmaliParser"]
    B --> C["Field Filter: type == '[Ljava/lang/String;'"]
    C --> D["Raw Chunks Extraction"]
    D --> E["JSON Serialization: output"]
```

Sources: `paranoid_deobfuscator/commands/helpers.py:130-175`

---

## `deobfuscate-string` Subcommand

The `deobfuscate-string` subcommand takes an integer key and a serialized JSON chunk artifact (generated by `extract-chunks`), reconstructs the original string using the Paranoid deobfuscation algorithm, and outputs the plain-text result. This provides a lightweight interface for reverse engineers analyzing individual string identifiers observed during dynamic analysis or native debugging.

Sources: `paranoid_deobfuscator/commands/helpers.py:28-175`

---

# Page: Smali Analysis Library

# Smali Analysis Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/smali/__init__.py](paranoid_deobfuscator/smali/__init__.py)
- [paranoid_deobfuscator/smali/instructions.py](paranoid_deobfuscator/smali/instructions.py)

</details>



The `smali` subpackage provides core parsing, structural modeling, and data flow primitives for handling Smali assembly representations within `paranoid-deobfuscator`. It acts as the foundational layer that translates raw text-based Smali files into structured Python objects, enabling high-level code analysis, field/method signature inspection, and register-level state tracking during the deobfuscation pipeline.

Sources: `paranoid_deobfuscator/smali/__init__.py:1-165` [paranoid_deobfuscator/smali/__init__.py:1-164](), `paranoid_deobfuscator/smali/instructions.py:1-165` [paranoid_deobfuscator/smali/instructions.py:1-165]()

---

## Architecture Overview

The smali analysis library bridges textual Smali assembly code with structured object-oriented models used by the parser and deobfuscation engine. It is divided into three primary functional areas: instruction parsing, structural data modeling (`SmaliField` and `SmaliMethod`), and register state tracking.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Smali Text File"] --> B["Instruction Patterns"]
        A --> C["Class Definitions"]
    end
    
    subgraph "Code Entity Space"
        B --> D["SmaliInstrConst / SmaliInstrInvokeStatic\nparanoid_deobfuscator/smali/instructions.py"]
        C --> E["SmaliField & SmaliMethod\nparanoid_deobfuscator/smali/__init__.py"]
        D --> F["Register State Trackers"]
        E --> F
    end

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: `paranoid_deobfuscator/smali/__init__.py:1-165` [paranoid_deobfuscator/smali/__init__.py:1-164](), `paranoid_deobfuscator/smali/instructions.py:1-165` [paranoid_deobfuscator/smali/instructions.py:1-165]()

---

## 3.1 Instruction Parsing

Instruction parsing handles the translation of individual Smali opcodes—such as constant assignments, method invocations, array allocations, and field references—into strongly-typed instruction objects. The module defines regex patterns and corresponding wrapper classes with unified `.parse()` contracts and equality semantics.

For details, see [Instruction Parsing](#3.1).

Sources: `paranoid_deobfuscator/smali/instructions.py:15-165` [paranoid_deobfuscator/smali/instructions.py:15-165]()

---

## 3.2 Smali Data Models

Structural components like fields and methods are represented by `SmaliField` and `SmaliMethod` classes. These models support parsing from raw string definitions (e.g., `.field` and `.method` declarations), handling type descriptors, managing modifiers, and serializing back to valid Smali syntax via `to_smali()`.

For details, see [Smali Data Models](#3.2).

Sources: `paranoid_deobfuscator/smali/__init__.py:18-165` [paranoid_deobfuscator/smali/__init__.py:18-164]()

---

## 3.3 Register State Tracking

Register state tracking models the flow of values across Dalvik registers (`v0`, `p0`, etc.) within basic blocks. By representing registers as specific subclasses (`SmaliRegisterConst`, `SmaliRegisterString`, `SmaliRegisterArray`), the analyzer can trace data propagation, constant loading, and string chunk reconstruction required to reverse obfuscation schemas.

For details, see [Register State Tracking](#3.3).

Sources: `paranoid_deobfuscator/smali/__init__.py:1-165` [paranoid_deobfuscator/smali/__init__.py:1-164]()

---

## Subpackage Component Mapping

The following diagram illustrates how external processing streams interface with the concrete classes inside `paranoid_deobfuscator.smali`.

```mermaid
graph LR
    Input["Smali Source Line"] --> Matcher{"Opcode Matcher"}
    Matcher -->|Const Op| CI["SmaliInstrConst\nparanoid_deobfuscator/smali/instructions.py"]
    Matcher -->|Invoke Op| II["SmaliInstrInvokeStatic\nparanoid_deobfuscator/smali/instructions.py"]
    Matcher -->|Field Decl| FD["SmaliField\nparanoid_deobfuscator/smali/__init__.py"]
    Matcher -->|Method Decl| MD["SmaliMethod\nparanoid_deobfuscator/smali/__init__.py"]

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: `paranoid_deobfuscator/smali/__init__.py:18-165` [paranoid_deobfuscator/smali/__init__.py:18-164](), `paranoid_deobfuscator/smali/instructions.py:48-126` [paranoid_deobfuscator/smali/instructions.py:48-126]()

---

# Page: Instruction Parsing

# Instruction Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/smali/instructions.py](paranoid_deobfuscator/smali/instructions.py)

</details>



## Purpose and Scope
This page details the instruction parsing subsystem located in `paranoid_deobfuscator/smali/instructions.py`. It covers the regex-based parsing engine, supported Smali opcodes, the parsing contract implemented by `SmaliInstr*` classes, and their equality semantics.

Sources: `paranoid_deobfuscator/smali/instructions.py:1-165`

---

## Regex-Based Smali Instruction Parsing

The instruction parsing module relies on compiled regular expressions to tokenize and extract fields from raw Smali instruction strings. These patterns handle standard register identifiers (`[vp][0-9]+`), numeric constants, fully qualified class names, and type descriptors.

```mermaid
graph TD
    RawSmali["Raw Smali Instruction String"] --> RegexEngine["Regex Matcher (paranoid_deobfuscator/smali/instructions.py)"]
    RegexEngine -->|CONST| SmaliInstrConst["SmaliInstrConst"]
    RegexEngine -->|CONST_STRING| SmaliInstrConstString["SmaliInstrConstString"]
    RegexEngine -->|INVOKE_STATIC| SmaliInstrInvokeStatic["SmaliInstrInvokeStatic"]
    RegexEngine -->|INVOKE_STATIC_RANGE| SmaliInstrInvokeStaticRange["SmaliInstrInvokeStaticRange"]
    RegexEngine -->|NEW_ARRAY| SmaliInstrNewArray["SmaliInstrNewArray"]

    sublink1["paranoid_deobfuscator/smali/instructions.py:28-45"]
    sublink2["paranoid_deobfuscator/smali/instructions.py:48-165"]
```
*Figure 1: Instruction Parsing Mapping from Raw Strings to Entity Models.*

Sources: `paranoid_deobfuscator/smali/instructions.py:28-45`

---

## Supported Opcodes and Regex Patterns

The module compiles several key regular expressions to match Dalvik/Smali opcodes:

* `CONST`: Matches `const`, `const/4`, `const/16`, `const/high16`, and wide variants, capturing the target register and hexadecimal value `[paranoid_deobfuscator/smali/instructions.py:28]()`.
* `CONST_STRING`: Matches `const-string` instructions, capturing the target register and string literal `[paranoid_deobfuscator/smali/instructions.py:29]()`.
* `NEW_ARRAY`: Matches `new-array` allocations along with target register, size register, and type descriptor `[paranoid_deobfuscator/smali/instructions.py:30-32]()`.
* `AGET_APUT`: Matches array get/put variations across types `[paranoid_deobfuscator/smali/instructions.py:33-35]()`.
* `SGET_SPUT`: Matches static field read/write operations `[paranoid_deobfuscator/smali/instructions.py:36-38]()`.
* `INVOKE_STATIC` and `INVOKE_STATIC_RANGE`: Matches static method calls with explicit argument lists or range specifiers `[paranoid_deobfuscator/smali/instructions.py:39-44]()`.
* `MOVE_RESULT`: Matches result-moving instructions `[paranoid_deobfuscator/smali/instructions.py:45]()`.

Sources: `paranoid_deobfuscator/smali/instructions.py:28-45`

---

## `SmaliInstr*` Classes and Parse Contracts

Each supported instruction family provides a corresponding Python class. Every instruction class exposes an initialization method (`__init__`), a static `parse(data: str)` method, and custom equality semantics (`__eq__`).

```mermaid
classDiagram
    class SmaliInstrConst {
        +str register
        +int value
        +str _raw
        +parse(data: str) SmaliInstrConst
        +__eq__(other: Any) bool
    }
    class SmaliInstrConstString {
        +str register
        +str value
        +str _raw
        +parse(data: str) SmaliInstrConstString
        +__eq__(other: Any) bool
    }
    class SmaliInstrInvokeStatic {
        +list[str] registers
        +str class_name
        +str method
        +str _raw
        +parse(data: str) SmaliInstrInvokeStatic
        +__eq__(other: Any) bool
    }
    class SmaliInstrInvokeStaticRange {
        +list[str] registers
        +str class_name
        +str method
        +str _raw
        +parse(data: str) SmaliInstrInvokeStaticRange
        +__eq__(other: Any) bool
    }
    class SmaliInstrNewArray {
        +str register
        +str size_register
        +str type_descriptor
        +str _raw
        +parse(data: str) SmaliInstrNewArray
    }
```
*Figure 2: Structure of Smali Instruction Classes.*

### Constant Instructions
`SmaliInstrConst` handles constant numerical assignments. It strips whitespace, matches against `CONST`, and casts the value from hexadecimal or decimal format using `int(m.group(2), 0)` `[paranoid_deobfuscator/smali/instructions.py:48-65]()`.

`SmaliInstrConstString` parses string loading operations, extracting the destination register and string literal payload `[paranoid_deobfuscator/smali/instructions.py:74-92]()`.

### Static Invocations
`SmaliInstrInvokeStatic` parses standard static method invocations (`[paranoid_deobfuscator/smali/instructions.py:100-120]`). It extracts comma-separated registers, the target class name, and the method descriptor.

`SmaliInstrInvokeStaticRange` parses range-based static invocations (`[paranoid_deobfuscator/smali/instructions.py:128-150]`), splitting range expressions denoted by `..`.

### Array Allocation
`SmaliInstrNewArray` captures array initialization parameters including the destination register, size register, and type descriptor `[paranoid_deobfuscator/smali/instructions.py:158-165]`.

Sources: `paranoid_deobfuscator/smali/instructions.py:48-165`

---

## Equality Semantics

Equality is implemented across all instruction classes via the `__eq__` special method. Two instruction instances are considered equal if and only if:
1. They are instances of the exact same instruction class (`isinstance(other, self.__class__)`).
2. All corresponding attributes (such as `register`, `value`, `class_name`, `method`, or `registers`) match.

If the compared object is of a different type, `__eq__` returns `NotImplemented` `[paranoid_deobfuscator/smali/instructions.py:67-71, 93-97, 121-125, 151-155]`.

Sources: `paranoid_deobfuscator/smali/instructions.py:67-155`

---

# Page: Smali Data Models

# Smali Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/smali/__init__.py](paranoid_deobfuscator/smali/__init__.py)

</details>



## Purpose and Scope

This page documents the data models used to represent Smali fields and methods within the `paranoid_deobfuscator.smali` subpackage. These models provide structured representations, parsing logic for Smali string declarations, type signature decoding, and round-trip serialization back to Smali text format. 

Sources: `paranoid_deobfuscator/smali/__init__.py:1-164`()

---

## 1. SmaliField Representation and Parsing

The `SmaliField` class models Smali field declarations (e.g., `.field public static final foo:Ljava/lang/String; = "bar"`). It captures the field name, type descriptor, access modifiers, containing class name, and an optional initial value.

### Key Attributes & Methods
* **`__init__`**: Initializes fields `name`, `type`, `modifiers`, `class_name`, and `init_value` [paranoid_deobfuscator/smali/__init__.py:18-32]().
* **`from_string`**: A class method that accepts a raw Smali field string, splits tokens, extracts initial assignment values (delimited by `=`), handles access modifiers, and parses the field name and type separated by `:` [paranoid_deobfuscator/smali/__init__.py:33-50]().
* **`to_smali`**: Serializes the `SmaliField` instance back into a valid Smali field declaration string, appending the initializer if present [paranoid_deobfuscator/smali/__init__.py:51-56]().

```mermaid
graph TD
    FieldString["Smali Field String"] -->|from_string| ParseParts["Split Tokens & Check '='"]
    ParseParts --> Extract["Extract name, type, modifiers, init_value"]
    Extract --> Create["SmaliField Instance"]
    Create -->|to_smali| Serialize["Reconstruct .field String"]

    subparanoid_deobfuscator_smali_init["paranoid_deobfuscator/smali/__init__.py"]
```
Sources: `paranoid_deobfuscator/smali/__init__.py:18-74`()

---

## 2. SmaliMethod Representation and Signature Parsing

The `SmaliMethod` class models method signatures, return types, argument lists, access modifiers, and containing classes.

### Signature Decomposition Logic
Method parsing relies on specialized static helper functions to unpack JVM/DEX type signatures:
* **`parse_arguments_string`**: Iterates character-by-character through the raw argument type descriptor string. It tracks fully-qualified class names starting with `L` and ending with `;`, as well as primitive type characters (`V`, `Z`, `B`, `S`, `C`, `I`, `J`, `F`, `D`), slicing them into individual argument descriptors [paranoid_deobfuscator/smali/__init__.py:91-120]().
* **`parse_method_signature`**: Splits method signature strings around `(` and `)` delimiters to separate the method name, argument string block, and return type descriptor [paranoid_deobfuscator/smali/__init__.py:121-131]().
* **`from_string`**: Parses full `.method` declaration lines, extracts modifiers, and delegates signature parsing to `parse_method_signature` [paranoid_deobfuscator/smali/__init__.py:132-144]().
* **`to_smali`**: Generates standard Smali method definitions [paranoid_deobfuscator/smali/__init__.py:145-147]().

```mermaid
graph TD
    MethodString["Smali Method Line"] -->|from_string| ParseSig["parse_method_signature"]
    ParseSig --> SplitParts["Split name, arguments_raw, return_type"]
    SplitParts --> ParseArgs["parse_arguments_string"]
    ParseArgs --> ScanChars["Scan DEX Type Descriptors L...; or Primitives"]
    ScanChars --> BuildMethod["SmaliMethod Instance"]
    BuildMethod -->|to_smali| SerializeMethod["Reconstruct .method Signature"]

    subparanoid_deobfuscator_smali_init["paranoid_deobfuscator/smali/__init__.py"]
```
Sources: `paranoid_deobfuscator/smali/__init__.py:76-164`()

---

## 3. Structural Equality and Hashing

Both `SmaliField` and `SmaliMethod` implement custom equality (`__eq__`) and hashing (`__hash__`) semantics. This allows instances to be used securely as dictionary keys or stored within sets during static analysis passes.

* **`SmaliField.__eq__`**: Compares `name`, `type`, `modifiers`, `class_name`, and `init_value` [paranoid_deobfuscator/smali/__init__.py:60-70]().
* **`SmaliField.__hash__`**: Computes a hash tuple over all internal attributes [paranoid_deobfuscator/smali/__init__.py:72-73]().
* **`SmaliMethod.__eq__`**: Compares `method`, `arguments`, `return_type`, `modifiers`, and `class_name` [paranoid_deobfuscator/smali/__init__.py:151-161]().
* **`SmaliMethod.__hash__`**: Computes a hash tuple including frozen argument tuples and modifier tuples [paranoid_deobfuscator/smali/__init__.py:163-164]().

Sources: `paranoid_deobfuscator/smali/__init__.py:57-74`(), `paranoid_deobfuscator/smali/__init__.py:148-164`()

---

# Page: Register State Tracking

# Register State Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/paranoid/__init__.py](paranoid_deobfuscator/paranoid/__init__.py)
- [paranoid_deobfuscator/smali/register.py](paranoid_deobfuscator/smali/register.py)

</details>



## Purpose and Scope

This page documents the register tracking architecture within `paranoid-deobfuscator`. Specifically, it covers the abstract base class `SmaliRegister` and its concrete subclasses (`SmaliRegisterConst`, `SmaliRegisterArray`, and `SmaliRegisterString`), which model values held in Smali execution registers. It also details how register maps are maintained within `ParanoidSmaliParser.State` to model data flow during static analysis and deobfuscation.

Sources: `paranoid_deobfuscator/smali/register.py:16-73`, `paranoid_deobfuscator/paranoid/__init__.py:108-125`

---

## SmaliRegister Class Hierarchy

The foundation of register state modeling is built upon the `SmaliRegister` abstract base class located in `paranoid_deobfuscator/smali/register.py`. Every register state tracker wraps an underlying value, enforces type safety via `validate_value()`, and provides serialization capabilities.

```mermaid
classDiagram
    direction TB
    class SmaliRegister {
        <<abstract>>
        +object value
        +__init__(value)
        +validate_value(value)*
        +get_value() object
        +get_type()* str
        +to_dict() dict
    }
    class SmaliRegisterConst {
        +validate_value(value)
        +get_type() str
    }
    class SmaliRegisterArray {
        +validate_value(value)
        +get_type() str
    }
    class SmaliRegisterString {
        +validate_value(value)
        +get_type() str
    }
    SmaliRegister <|-- SmaliRegisterConst
    SmaliRegister <|-- SmaliRegisterArray
    SmaliRegister <|-- SmaliRegisterString
```
*Figure 1: Class hierarchy bridging abstract register modeling to concrete implementations (`SmaliRegister`, `SmaliRegisterConst`, `SmaliRegisterArray`, `SmaliRegisterString`).*

Sources: `paranoid_deobfuscator/smali/register.py:16-43`

---

## Concrete Register Subclasses

Depending on the instruction type parsed from Smali code, registers hold distinct types of data. The codebase defines three concrete subclasses of `SmaliRegister` to validate and categorize these payloads:

| Class Name | Expected Value Type | Validation Rule | Type Identifier | File Location |
| :--- | :--- | :--- | :--- | :--- |
| `SmaliRegisterConst` | `int` | `isinstance(value, int)` | `"const"` | `[paranoid_deobfuscator/smali/register.py:45-53]()` |
| `SmaliRegisterArray` | `list` | `isinstance(value, list)` | `"array"` | `[paranoid_deobfuscator/smali/register.py:55-63]()` |
| `SmaliRegisterString` | `str` | `isinstance(value, str)` | `"string"` | `[paranoid_deobfuscator/smali/register.py:65-72]()` |

When a value is assigned to any subclass instance, `__init__` automatically invokes `validate_value(value)` to raise a `ValueError` upon type mismatch:

```python
class SmaliRegisterConst(SmaliRegister):
    def validate_value(self, value):
        if not isinstance(value, int):
            raise ValueError("For 'const', value must be an int")

    @classmethod
    def get_type(cls):
        return "const"
```

Sources: `paranoid_deobfuscator/smali/register.py:45-73`

---

## Register Maps and Data Flow in ParanoidSmaliParser

Data flow across Smali instructions is modeled using state dictionaries managed by `ParanoidSmaliParser`. The parser maintains a mapping of register names (e.g., `"v0"`, `"p1"`) to `SmaliRegister` instances within its `State` TypedDict structure.

```mermaid
graph TD
    ParserUpdate["ParanoidSmaliParser.update(line)"] --> CheckInstr["Instruction Analysis"]
    CheckInstr -->|ConstAssignment| CreateConst["SmaliRegisterConst(value)"]
    CheckInstr -->|ArrayAssignment| CreateArray["SmaliRegisterArray(value)"]
    CheckInstr -->|StringAssignment| CreateString["SmaliRegisterString(value)"]
    
    CreateConst --> StateStore["ParanoidSmaliParser.State.registers[reg_name]"]
    CreateArray --> StateStore
    CreateString --> StateStore
    
    StateStore --> DataFlow["Model Data Flow & Deobfuscation"]
```
*Figure 2: Data flow pipeline mapping Smali instruction updates to `ParanoidSmaliParser.State` register dictionaries.*

### State Structure and Reset Mechanics

The parser state dictionary initializes register maps and tracks method boundaries. The `_reset_state()` method clears or re-initializes these dictionaries when transitioning between methods:

```python
    class State(TypedDict):
        in_method: bool
        in_static_constructor: bool
        current_method: SmaliMethod | None
        registers: Dict[str, register.SmaliRegister]
        calls_to_target_method: List[Any]
```

When serializing exceptions or debugging parser states, `SmaliRegisterEncoder` converts `SmaliRegister` instances into dictionaries using their `to_dict()` method:

```python
class SmaliRegisterEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, register.SmaliRegister):
            return o.to_dict()
        return super().default(o)
```

Sources: `paranoid_deobfuscator/paranoid/__init__.py:28-32`, `paranoid_deobfuscator/paranoid/__init__.py:108-125`, `paranoid_deobfuscator/paranoid/__init__.py:146-158`

---

# Page: Paranoid Deobfuscation Engine

# Paranoid Deobfuscation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/paranoid/__init__.py](paranoid_deobfuscator/paranoid/__init__.py)
- [paranoid_deobfuscator/paranoid/utils.py](paranoid_deobfuscator/paranoid/utils.py)
- [paranoid_deobfuscator/smali/register.py](paranoid_deobfuscator/smali/register.py)

</details>



The `paranoid` subpackage provides the core deobfuscation engine for reversing Paranoid and LSParanoid string obfuscation schemes found in Android DEX/Smali code. It implements a stateful Smali parser, register tracking models, and cryptographic/pseudo-random string reconstruction helpers.

For deep technical details, refer to the child pages:
- [ParanoidSmaliParser](#4.1)
- [String Reconstruction Algorithm](#4.2)
- [Encoding & Signature Constants](#4.3)

Sources: [paranoid_deobfuscator/paranoid/__init__.py:1-60]()

---

## 4.1 ParanoidSmaliParser

The `ParanoidSmaliParser` class manages the state machine used to parse Smali files line-by-line, extracting class metadata, static fields, methods, instruction sequences, and register allocations [paranoid_deobfuscator/paranoid/__init__.py:59-179]. It maintains parsing contexts such as method entry/exit and static initializers (`<clinit>`), and captures calls made to target obfuscation routines.

For complete details on state transitions, instruction handling, and error reporting, see [ParanoidSmaliParser](#4.1).

### Parser Architecture

```mermaid
graph TD
    A["ParanoidSmaliParser"] --> B["_reset_state()"]
    A --> C["get_fully_qualified_class_name()"]
    A --> D["update()"]
    D --> E["SmaliRegisterEncoder"]
    A --> F["ParanoidSmaliParserError"]
```
*Figure 1: ParanoidSmaliParser class structure bridging natural language parsing concepts to code entities.*

Sources: [paranoid_deobfuscator/paranoid/__init__.py:28-179]()

---

## 4.2 String Reconstruction Algorithm

String deobfuscation relies on reversing the chunk-based packing algorithm implemented by the target app. The engine utilizes `DeobfuscatorHelper`, `RandomHelper`, and numeric transformation utilities like `to_int` to handle 32-bit and 64-bit integer arithmetic via `numpy` [paranoid_deobfuscator/paranoid/utils.py:18-78].

For details on the chunk indexing, XorShift random state generation, and decoding steps, see [String Reconstruction Algorithm](#4.2).

### Reconstruction Pipeline

```mermaid
graph LR
    A["utils.to_int()"] --> B["RandomHelper"]
    B --> C["DeobfuscatorHelper"]
    C --> D["ReconstructedString"]
```
*Figure 2: Data flow for integer casting and string reconstruction.*

Sources: [paranoid_deobfuscator/paranoid/utils.py:18-77]()

---

## 4.3 Encoding & Signature Constants

The subpackage handles string escaping rules (such as unicode and Smali character escapes) and identifies obfuscated method signatures using predefined `PARANOID_*` constants. 

For complete documentation on escaping utilities and detection signatures, see [Encoding & Signature Constants](#4.3).

Sources: [paranoid_deobfuscator/paranoid/__init__.py:1-25]()

---

# Page: ParanoidSmaliParser

# ParanoidSmaliParser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/paranoid/__init__.py](paranoid_deobfuscator/paranoid/__init__.py)
- [paranoid_deobfuscator/smali/register.py](paranoid_deobfuscator/smali/register.py)

</details>



## Purpose and Scope
The `ParanoidSmaliParser` acts as the core stateful parser for analyzing Smali files within the `paranoid` subpackage (`[paranoid_deobfuscator/paranoid/__init__.py:59-82]()`). It processes Smali bytecode line-by-line, maintaining an internal state machine that tracks class context, static constructors, fields, methods, execution registers, and target method invocations required to reverse Paranoid string obfuscation.

---

## State Machine Design & Data Structures

The parser maintains its state through a typed dictionary structure (`ParanoidSmaliParser.State`) which records whether parsing is currently inside a method or static constructor, tracks active registers, and collects target method calls (`[paranoid_deobfuscator/paranoid/__init__.py:108-125]()`).

```mermaid
graph TD
    PS["ParanoidSmaliParser"] --> ST["State TypedDict"]
    ST --> IM["in_method: bool"]
    ST --> ISC["in_static_constructor: bool"]
    ST --> CM["current_method: SmaliMethod"]
    ST --> REG["registers: Dict[str, SmaliRegister]"]
    ST --> CALLS["calls_to_target_method: List[Any]"]
    PS --> FD["fields: Dict[SmaliField, Field]"]
    PS --> MD["methods: Dict[SmaliMethod, Method]"]

    subschars["Code Entity Space"]
    click PS href "paranoid_deobfuscator/paranoid/__init__.py"
    click ST href "paranoid_deobfuscator/paranoid/__init__.py"
    click REG href "paranoid_deobfuscator/smali/register.py"
```
*Figure 1: ParanoidSmaliParser State Architecture linking Natural Language concepts to `ParanoidSmaliParser` and `SmaliRegister` classes.*

Sources: `[paranoid_deobfuscator/paranoid/__init__.py:59-125]()`, `[paranoid_deobfuscator/smali/register.py:19-43]()`

---

## Initialization and State Reset

The parser is initialized with an optional target method and a target filename, setting up tracking collections and invoking `_reset_state()` to clear runtime variables (`[paranoid_deobfuscator/paranoid/__init__.py:126-135]()`). 

The `_reset_state()` method allows resetting either the entire parser state or a specific key within the state dictionary back to its default values (`[paranoid_deobfuscator/paranoid/__init__.py:136-158]()`).

```
Sources: [paranoid_deobfuscator/paranoid/__init__.py:126-158]()
```

---

## Class Definition and Parsing Utilities

`ParanoidSmaliParser` provides static helper methods to extract metadata from Smali files. Specifically, `get_fully_qualified_class_name(line: str)` inspects a line, validates that it begins with `.class`, and extracts the fully-qualified class identifier (`[paranoid_deobfuscator/paranoid/__init__.py:159-176]`). If the line does not match expectations, a `ParanoidSmaliParserError` is raised.

Sources: `[paranoid_deobfuscator/paranoid/__init__.py:159-176]()`

---

## Register State Tracking

Execution registers are modeled using specialized subclasses inheriting from the base `SmaliRegister` class (`[paranoid_deobfuscator/smali/register.py:19-43]()`). The parser tracks these within the `registers` state dictionary:

- `SmaliRegisterConst`: Represents integer constant assignments (`[paranoid_deobfuscator/smali/register.py:45-54]()`).
- `SmaliRegisterArray`: Represents array allocations and data chunks (`[paranoid_deobfuscator/smali/register.py:55-64]()`).
- `SmaliRegisterString`: Represents string constants (`[paranoid_deobfuscator/smali/register.py:65-72]()`).

Sources: `[paranoid_deobfuscator/smali/register.py:19-72]()`

---

## Error Reporting and JSON Serialization

When parsing anomalies occur, the parser raises `ParanoidSmaliParserError` (`[paranoid_deobfuscator/paranoid/__init__.py:35-57]()`). This exception supports custom extra context dictionaries which are serialized during string formatting using `SmaliRegisterEncoder` (`[paranoid_deobfuscator/paranoid/__init__.py:28-33]()`).

```mermaid
graph TD
    EX["ParanoidSmaliParserError"] --> MSG["message: str"]
    EX --> EXT["extra: Dict[str, Any]"]
    EXT --> ENC["SmaliRegisterEncoder"]
    ENC --> TO["to_dict()"]
    TO --> SR["SmaliRegister"]

    subschars["Error Handling Flow"]
    click EX href "paranoid_deobfuscator/paranoid/__init__.py"
    click ENC href "paranoid_deobfuscator/paranoid/__init__.py"
    click SR href "paranoid_deobfuscator/smali/register.py"
```
*Figure 2: Exception handling and register serialization workflow using `ParanoidSmaliParserError` and `SmaliRegisterEncoder`.*

Sources: `[paranoid_deobfuscator/paranoid/__init__.py:28-57]()`, `[paranoid_deobfuscator/smali/register.py:41-43]()`

---

# Page: String Reconstruction Algorithm

# String Reconstruction Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py](paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py)
- [paranoid_deobfuscator/paranoid/RandomHelper.py](paranoid_deobfuscator/paranoid/RandomHelper.py)
- [paranoid_deobfuscator/paranoid/utils.py](paranoid_deobfuscator/paranoid/utils.py)

</details>



## Purpose and Scope

This page covers the technical implementation of the string reconstruction algorithm in the `paranoid` subpackage. It details how encrypted string IDs and chunk repositories are transformed back into plain-text strings. The pipeline relies on MurmurHash3-based pseudo-random number generation, numpy-accelerated 64-bit arithmetic, chunk indexing constraints, and robust integer conversion utilities ported from the Java implementations of `Paranoid` and `LSParanoid`.

Sources: `[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:1-54]()`, `[paranoid_deobfuscator/paranoid/RandomHelper.py:1-64]()`, `[paranoid_deobfuscator/paranoid/utils.py:1-77]()`

---

## Integer Conversion Mechanics (`utils.to_int`)

Before any bitwise operations or cryptographic mixing occur, numerical inputs must be normalized to specific bit sizes and signedness representations using `utils.to_int()`. This utility function validates bit boundaries (`8`, `16`, `32`, or `64`) and range constraints before returning the appropriate numpy integer type (`np.int8`, `np.uint16`, `np.int64`, etc.).

```python
def to_int(num: np.integer | int, bit_size: int = 32, signed: bool = True) -> np.integer:
    ...
```

The function handles explicit views when converting between signed and unsigned types to preserve exact bit patterns under overflow conditions, which is required by the original Java-based deobfuscation logic.

Sources: `[paranoid_deobfuscator/paranoid/utils.py:18-77]()`

---

## Pseudo-Random Number Generator (`RandomHelper`)

The `RandomHelper` module implements the pseudo-random state transitions required to decrypt characters from obfuscated string pools. It incorporates a MurmurHash3 "Mix4" variant for seeding and a custom 16-bit word-mixing state machine for step-by-step evolution.

### Seeding (`RandomHelper.seed`)

The `seed()` function takes a 64-bit integer ID, normalizes it, and applies MurmurHash3 mixing constants (`0x62A9D9ED799705F5` and `0xCB24D0A5C88C35B3`) inside a suppressed numpy error state block to ignore overflow warnings during bitwise operations.

```mermaid
graph TD
    InputID["InputID(_x)"] --> BitwiseXor["BitwiseXorAndShift"]
    BitwiseXor --> MultiplyConst1["Multiply0x62A9D9ED799705F5"]
    MultiplyConst1 --> BitwiseXor2["BitwiseXorAndShift2"]
    BitwiseXor2 --> MultiplyConst2["Multiply0xCB24D0A5C88C35B3"]
    MultiplyConst2 --> ShiftRight["ShiftRight32"]
    ShiftRight --> SeedState["ReturnSeedState"]
```
*Figure 1: Seeding Data Flow in `RandomHelper.seed()`*

Sources: `[paranoid_deobfuscator/paranoid/RandomHelper.py:25-33]()`

### State Transitions (`RandomHelper.next` and `RandomHelper.rotl`)

The `next()` function processes a 64-bit state by splitting it into 16-bit words (`s0` and `s1`), applying left rotations via `rotl()`, and performing non-linear bitwise mixing before reassembling the words into a new 64-bit state.

```mermaid
graph TD
    InputState["InputState(_state)"] --> SplitWords["SplitToS0AndS1"]
    SplitWords --> RotateLeft["RotlAndAdd"]
    RotateLeft --> MixWords["XorAndShiftMix"]
    MixWords --> Reassemble["Reassemble64BitResult"]
    Reassemble --> OutputState["NextState"]
```
*Figure 2: RNG State Step in `RandomHelper.next()`*

Sources: `[paranoid_deobfuscator/paranoid/RandomHelper.py:35-64]()`

---

## String Reconstruction Engine (`DeobfuscatorHelper`)

The core deobfuscation logic resides in `DeobfuscatorHelper.getString()`. It orchestrates the entire decryption pipeline, mapping an obfuscated string ID and a list of string chunks back to a Python `bytes` object encoded in unicode-escape format.

### Execution Flow

```mermaid
graph TD
    Start["getString(id, chunks)"] --> ToInt["utils.to_int(_id)"]
    ToInt --> SeedRNG["RandomHelper.seed"]
    SeedRNG --> Next1["RandomHelper.next"]
    Next1 --> ExtractLow["ExtractLowBits(low)"]
    ExtractLow --> Next2["RandomHelper.next"]
    Next2 --> ExtractHigh["ExtractHighBits(high)"]
    ExtractHigh --> CalcIndex["ComputeIndex"]
    CalcIndex --> GetChar["getCharAt(index, chunks, state)"]
    GetChar --> ExtractLength["ExtractLength"]
    ExtractLength --> LoopChars["LoopOverLength"]
    LoopChars --> GetNextChar["getCharAt(index + x + 1)"]
    GetNextChar --> FormatOutput["EncodeUnicodeEscape"]
    FormatOutput --> End["ReturnBytes"]
```
*Figure 3: String Reconstruction Pipeline in `DeobfuscatorHelper`*

Sources: `[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:28-47]()`

### Character Extraction (`DeobfuscatorHelper.getCharAt`)

Individual characters are fetched dynamically using `getCharAt()`. This helper function steps the RNG forward, calculates the target chunk using `MAX_CHUNK_LENGTH`, extracts the character, and mixes its ordinal value back into the state variable using numpy uint64 shifts.

```python
def getCharAt(char_index, chunks, state):
    next_state = RandomHelper.next(state)
    chunk = chunks[int(char_index / MAX_CHUNK_LENGTH)]
    char = chunk[int(char_index % MAX_CHUNK_LENGTH)]

    return np.int64(np.uint64(next_state) ^ (np.uint64(ord(char)) << np.uint16(32)))
```

Sources: `[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:49-54]()`

---

## Chunk Indexing & `MAX_CHUNK_LENGTH` Mechanics

Paranoid obfuscation partitions string tables into chunk repositories to prevent strings from appearing sequentially or in plain text inside DEX files. 

- **`MAX_CHUNK_LENGTH`**: Defined as `0x1FFF` (8,191 characters).
- **Index Resolution**: The global character index (`char_index`) is mapped to a specific chunk and offset via integer division and modulo operations:
  - Chunk Index: `int(char_index / MAX_CHUNK_LENGTH)`
  - Offset in Chunk: `int(char_index % MAX_CHUNK_LENGTH)`

Sources: `[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:25-25]`, `[paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py:49-54]()`

---

# Page: Encoding & Signature Constants

# Encoding & Signature Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paranoid_deobfuscator/constants.py](paranoid_deobfuscator/constants.py)
- [paranoid_deobfuscator/encoding.py](paranoid_deobfuscator/encoding.py)

</details>



## Purpose and Scope

This section covers the low-level string manipulation, character encoding, and signature constant definitions used across the deobfuscation engine. Specifically, it details `paranoid_deobfuscator/encoding.py` for handling Unicode transformations and Smali string escaping, and `paranoid_deobfuscator/constants.py` for the cryptographic and bytecode signature constants (`PARANOID_*`) utilized to detect and target obfuscated `getString` methods injected by the Paranoid protection scheme.

---

## Unicode and Smali Escaping Helpers (`encoding.py`)

The `paranoid_deobfuscator/encoding.py` module provides utility functions to transition text between raw Python strings, Unicode escape sequences, and Smali-safe literal formats. These helpers ensure that reconstructed strings containing special characters, non-ASCII symbols, or control codes can be safely written back into Smali assembly files without breaking syntax rules.

### Key Functions

*   `decode_unicode(data: str)` [paranoid_deobfuscator/encoding.py:19-33](): Decodes a string containing Unicode escape sequences (e.g., `\\u30b9`) into actual Unicode characters via `.encode().decode("unicode-escape")`.
*   `encode_unicode(data: str)` [paranoid_deobfuscator/encoding.py:36-50](): Encodes literal Unicode characters into their respective escape sequence representation using `.encode("unicode-escape").decode()`.
*   `decode_unicode_chunks(chunks: List[str])` [paranoid_deobfuscator/encoding.py:53-67](): Applies `decode_unicode` across an iterable list of encoded string chunks.
*   `encode_smali_string(data: str | bytes)` [paranoid_deobfuscator/encoding.py:70-92](): Normalizes input (converting `bytes` to `str` if necessary), passes it through `encode_unicode`, and escapes double quotes, single quotes, and hex byte sequences (`\\x` converted to `\\u00`) to match Smali specifications.

### Data Flow: Smali String Encoding

```
Title: "Smali String Encoding Pipeline"
"Input Data (str | bytes)" [/"Input Data"/] --> checkType{"Is bytes?"}
checkType -->|Yes| decodeBytes["bytes(data).decode()"] --> encodeUnicode
checkType -->|No| encodeUnicode["encode_unicode(data)"]
encodeUnicode --> replaceQuotes["Replace quotes and \\x with \\u00"]
replaceQuotes --> "Smali-Safe Output" [/"Output String"/]
```

Sources: `paranoid_deobfuscator/encoding.py`

---

## Signature Constants (`constants.py`)

The `paranoid_deobfuscator/constants.py` module defines the structural fingerprints used by the parser and matching engines to identify Paranoid string- decryption routines inside compiled or disassembled DEX code.

### Constants Overview

*   `PARANOID_GET_STRING_CONST_SIGNATURE` [paranoid_deobfuscator/constants.py:15-26](): An array of 10 integers representing numeric constants, bit-shifts, and XOR masks characteristic of the Paranoid `getString` decryption loop implementation.
*   `PARANOID_GET_STRING_ARGUMENTS` [paranoid_deobfuscator/constants.py:27-27](): Method argument signature descriptor, set to `["J"]` (taking a 64-bit long identifier).
*   `PARANOID_GET_STRING_RETURN_TYPE` [paranoid_deobfuscator/constants.py:28-28](): Return type descriptor, set to `"Ljava/lang/String;"`.

### Method Detection Integration

```
Title: "Signature Matching Entity Association"
subgraph Constants [paranoid_deobfuscator/constants.py]
  PARANOID_GET_STRING_CONST_SIGNATURE
  PARANOID_GET_STRING_ARGUMENTS
  PARANOID_GET_STRING_RETURN_TYPE
end

subgraph Parser [paranoid_deobfuscator/paranoid/parser.py]
  ParanoidSmaliParser
end

Constants -->|Validated by| ParanoidSmaliParser
```

Sources: `paranoid_deobfuscator/constants.py`, `paranoid_deobfuscator/encoding.py`

---

# Page: Project Infrastructure

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides a high-level overview of the project infrastructure supporting `paranoid-deobfuscator`, encompassing packaging configuration, dependency management, linting rules, automated testing pipelines, and repository governance assets. The project relies on modern Python packaging standards via Poetry, static analysis through Ruff, and automated validation via GitHub Actions.

For detailed documentation on specific infrastructural sub-topics, consult the child pages linked below:
- Build, Packaging & Tooling: See [Build, Packaging & Tooling](#5.1)
- Testing & CI: See [Testing & CI](#5.2)
- Repository Governance: See [Repository Governance](#5.3)

---

## 5.1 Build, Packaging & Tooling

The project packaging and environment management are defined in `pyproject.toml` [pyproject.toml:1-53](). Poetry is used to manage dependencies, specifying a minimum Python version of `^3.10` [pyproject.toml:22](), core runtime requirements such as `click` and `numpy` [pyproject.toml:23-24](), and distinct dependency groups for testing (`pytest`, `pytest-cov`) [pyproject.toml:26-29]() and development (`ruff`) [pyproject.toml:30-32](). 

Console script entrypoints are configured to expose the main CLI interface, mapping the `paranoid-deobfuscator` command directly to `paranoid_deobfuscator.__main__:cli` [pyproject.toml:33-35](). Code formatting and lint rule selections (including pycodestyle errors/warnings, pyflakes, and isort) are governed by the `[tool.ruff]` and `[tool.ruff.lint]` blocks [pyproject.toml:36-46]().

```mermaid
graph TD
    A["pyproject.toml"] --> B["PoetryDependencies"]
    A --> C["RuffLinting"]
    A --> D["PytestConfig"]
    A --> E["ConsoleScriptEntrypoint"]
    
    B --> B1["click: ^8.1.7"]
    B --> B2["numpy: ^2.1.3"]
    
    C --> C1["tool.ruff.lint"]
    
    D --> D1["tool.pytest.ini_options"]
    
    E --> E1["paranoid-deobfuscator = paranoid_deobfuscator.__main__:cli"]

    subpair1["Sources: pyproject.toml:21-35, pyproject.toml:36-50"]
```
*Figure 5.1: High-level mapping of configuration targets defined within pyproject.toml.*

Sources: `pyproject.toml:1-54`

For full details, see [Build, Packaging & Tooling](#5.1).

---

## 5.2 Testing & CI

Automated testing and quality assurance are anchored by `pytest` and configured directly within `pyproject.toml` [pyproject.toml:48-50](). Test runs automatically measure code coverage via `pytest-cov`, targeting the `paranoid_deobfuscator` package and generating HTML coverage reports [pyproject.toml:49]().

Continuous Integration workflows handle execution of the test suite across multiple target environments, validate code style compliance via Ruff, and ensure regression safety against known obfuscation samples (such as issue regression tests).

```mermaid
graph TD
    A["GitHubActionsWorkflow"] --> B["RuffLintCheck"]
    A --> C["PytestExecution"]
    
    C --> D["CoverageMeasurement"]
    D --> E["HTMLReportGeneration"]

    subpair2["Sources: pyproject.toml:48-50"]
```
*Figure 5.2: CI verification and execution pipeline structure.*

Sources: `pyproject.toml:48-50`

For full details, see [Testing & CI](#5.2).

---

## 5.3 Repository Governance

Repository governance files establish community standards, ownership boundaries, and contribution workflows. The project includes funding profiles to support maintenance [.github/FUNDING.yml:1-3](), specifying platform integrations for financial contributions such as PayPal, Ko-fi, and Liberapay [.github/FUNDING.yml:1-3]().

Additionally, repository templates, licensing documentation (Apache-2.0) [pyproject.toml:7](), maintainer mapping (`CODEOWNERS`), and automated stale-issue management work together to sustain open-source health.

```mermaid
graph TD
    A["RepositoryGovernance"] --> B["FUNDING.yml"]
    A --> C["LicenseApache2"]
    A --> D["IssueTemplatesAndStaleBot"]
    
    B --> B1["paypal.me/hexile0"]
    B --> B2["ko_fi: giacomoferretti"]
    B --> B3["liberapay: giacomoferretti"]

    subpair3["Sources: pyproject.toml:7, .github/FUNDING.yml:1-3"]
```
*Figure 5.3: Overview of repository governance assets and funding channels.*

Sources: `.github/FUNDING.yml:1-3`, `pyproject.toml:7`

For full details, see [Repository Governance](#5.3).

---

# Page: Build, Packaging & Tooling

# Build, Packaging & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



### Purpose and Scope
This page documents the build system, package metadata, dependency specifications, development tooling configuration, and artifact exclusions for `paranoid-deobfuscator`. It covers the Poetry configuration defined in `pyproject.toml`, dependency groups for testing and linting, console script entrypoint wiring, ruff lint rules, pytest options, the dependency lockfile (`poetry.lock`), and version-controlled ignore patterns (`.gitignore`).

Sources: [pyproject.toml:1-53](), [.gitignore:1-15](), [poetry.lock:1-72]()

---

## Project Metadata & Poetry Configuration

The project is packaged and managed using Poetry, adhering to PEP 621 and PEP 517 standards via `poetry-core`. The root configuration is established in `pyproject.toml` under the `[tool.poetry]` and `[build-system]` sections.

```toml
[tool.poetry]
name = "paranoid-deobfuscator"
version = "3.0.2"
description = "Deobfuscate \"paranoid\" obfuscated apps"
authors = ["Giacomo Ferretti <giacomo.ferretti.00@gmail.com>"]
readme = "README.md"
license = "Apache-2.0"
repository = "https://github.com/giacomoferretti/paranoid-deobfuscator"
packages = [{ include = "paranoid_deobfuscator" }]
```

The metadata declares the package name, current version (`3.0.2`), license type (`Apache-2.0`), and scopes the source distribution strictly to the `paranoid_deobfuscator` package directory. PyPI classifiers target developers, information technology, security research, and Python modules.

```mermaid
graph TD
    A["pyproject.toml"] --> B["tool.poetry metadata"]
    A --> C["tool.poetry.dependencies"]
    A --> D["tool.poetry.group.test"]
    A --> E["tool.poetry.group.dev"]
    A --> F["tool.poetry.scripts"]
    A --> G["tool.ruff linting"]
    A --> H["tool.pytest.ini_options"]
    B --> I["paranoid_deobfuscator package"]
    F --> J["paranoid_deobfuscator.__main__:cli"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Project configuration structure in pyproject.toml mapping metadata and tooling sections.*

Sources: [pyproject.toml:1-16](), [pyproject.toml:51-53]()

---

## Dependency Management & Dependency Groups

Core runtime dependencies and optional/development toolchains are explicitly declared with semantic version constraints. 

```toml
[tool.poetry.dependencies]
python = "^3.10"
click = "^8.1.7"
numpy = "^2.1.3"

[tool.poetry.group.test.dependencies]
pytest = "^8.3.3"
pytest-cov = "^6.0.0"

[tool.poetry.group.dev.dependencies]
ruff = "^0.7.2"
```

- **Runtime Dependencies**: Requires Python `>=3.10`, `click >=8.1.7` for the command-line interface, and `numpy >=2.1.3` for high-performance unsigned 64-bit arithmetic required by the XorShift-based string reconstruction engine.
- **Test Group**: Integrates `pytest >=8.3.3` and `pytest-cov >=6.0.0` for running test suites and generating code coverage metrics.
- **Development Group**: Incorporates `ruff >=0.7.2` for linting and code formatting.

Sources: [pyproject.toml:21-32]()

---

## Console Script Entrypoint

Poetry maps executable console commands directly to the CLI entrypoint function via the `[tool.poetry.scripts]` table.

```toml
[tool.poetry.scripts]
paranoid-deobfuscator = "paranoid_deobfuscator.__main__:cli"
```

When installed, the script exposes the `paranoid-deobfuscator` command in the user's environment, invoking the `cli` Click group defined inside `paranoid_deobfuscator.__main__`.

```mermaid
graph LR
    A["CLI Command: paranoid-deobfuscator"] -->|invokes| B["paranoid_deobfuscator.__main__:cli"]
    B -->|delegates to| C["Click Command Tree"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Console script entrypoint mapping to package execution logic.*

Sources: [pyproject.toml:33-35]()

---

## Linter & Test Tooling Configuration

Static analysis, linting behavior, and test suite execution parameters are centrally configured within `pyproject.toml`.

### Ruff Configuration
```toml
[tool.ruff]
line-length = 120
fix = true

[tool.ruff.lint]
select = [
    "E",  # pycodestyle errors
    "W",  # pycodestyle warnings
    "F",  # pyflakes
    "I",  # isort
]
```
Ruff enforces a maximum line length of `120` characters, enables automatic fixing (`fix = true`), and checks pycodestyle errors (`E`), pycodestyle warnings (`W`), pyflakes (`F`), and import sorting (`I`).

### Pytest Configuration
```toml
[tool.pytest.ini_options]
addopts = "--cov=paranoid_deobfuscator --cov-report html"
```
Pytest is configured to run tests with built-in coverage measurement targeting the `paranoid_deobfuscator` package, automatically outputting an HTML coverage report.

Sources: [pyproject.toml:36-50]()

---

## Artifact Exclusion & Version Locking

### Version Locking (`poetry.lock`)
Exact dependency resolution states, hashes, and download URLs for transitive dependencies (such as `colorama` and `coverage`) are locked via Poetry in `poetry.lock`. This guarantees reproducible builds across environments.

```toml
[[package]]
name = "click"
version = "8.1.7"
description = "Composable command line interface toolkit"
optional = false
python-versions = ">=3.7"
```

### Git Ignores (`.gitignore`)
Build outputs, local python bytecode caches, test coverage directories, sample APK/DEX files, and temporary working directories are excluded from version control via `.gitignore`:

```text
# Packages
/dist/*

# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Unit test / coverage reports
htmlcov/
.coverage
.coverage.*

tests/samples
.old
```

Sources: [.gitignore:1-15](), [poetry.lock:1-12]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [tests/test_encoding.py](tests/test_encoding.py)
- [tests/test_issue18.py](tests/test_issue18.py)
- [tests/test_paranoid.py](tests/test_paranoid.py)
- [tests/test_smali.py](tests/test_smali.py)

</details>



## Purpose and Scope
This page details the testing infrastructure and Continuous Integration (CI) pipelines for `paranoid-deobfuscator`. It covers the layout and mechanics of the unit and regression test suite (`pytest`), the code coverage metrics configuration (`.coveragerc`), and automated build validation workflows via GitHub Actions (`.github/workflows/run_tests.yml`).

---

## Test Suite Architecture & Modules
The test suite resides in the `tests/` directory and is organized by subsystem. It validates parsing correctness, cryptographic and pseudo-random calculations, string encoding boundaries, and regression edge cases.

### Smali Subpackage Tests (`test_smali.py`)
`tests/test_smali.py` exercises the parsing and serialization mechanics of Smali structural components and instructions. Using `pytest.mark.parametrize`, it tests round-trip conversions for `SmaliMethod` [tests/test_smali.py:30-76](), `SmaliField` [tests/test_smali.py:78-166](), and instruction classes such as `SmaliInstrConst` [tests/test_smali.py:168-183]().

### Paranoid Obfuscation Engine Tests (`test_paranoid.py`)
`tests/test_paranoid.py` validates the numerical and cryptographic state machine used to reconstruct obscured strings. It tests `utils.to_int()` [tests/test_paranoid.py:22-30](), seed generation via `RandomHelper.seed()` [tests/test_paranoid.py:32-40](), bit rotation via `RandomHelper.rotl()` [tests/test_paranoid.py:42-67](), state advancement via `RandomHelper.next()` [tests/test_paranoid.py:69-82](), and string extraction via `DeobfuscatorHelper.getString()` [tests/test_paranoid.py:89-98]().

### Encoding Subpackage Tests (`test_encoding.py`)
`tests/test_encoding.py` verifies correct handling of Unicode escaping and Smali string transformations. It tests `decode_unicode()`, `decode_unicode_chunks()`, `encode_unicode()`, and `encode_smali_string()` across standard and control-character ranges [tests/test_encoding.py:16-71]().

### Regression Tests (`test_issue18.py`)
`tests/test_issue18.py` serves as a regression suite addressing parsing failures caused by obscure non-ASCII and Arabic characters in obfuscated names. It explicitly validates `SmaliField` [tests/test_issue18.py:25-36](), `SmaliInstrSGetSPut` [tests/test_issue18.py:38-53](), and `SmaliInstrInvokeStaticRange` [tests/test_issue18.py:55-69]() containing complex unicode tokens.

```mermaid
graph TD
    TestSuite["Test Suite Architecture"] --> TestSmali["tests/test_smali.py"]
    TestSuite --> TestParanoid["tests/test_paranoid.py"]
    TestSuite --> TestEncoding["tests/test_encoding.py"]
    TestSuite --> TestIssue18["tests/test_issue18.py"]

    TestSmali --> SmaliModel["SmaliMethod / SmaliField / SmaliInstrConst"]
    TestParanoid --> ParanoidModel["RandomHelper / DeobfuscatorHelper / utils"]
    TestEncoding --> EncodingModel["encode_smali_string / decode_unicode"]
    TestIssue18 --> RegressionModel["SmaliInstrInvokeStaticRange / SmaliInstrSGetSPut"]
```
Sources: [tests/test_smali.py:1-183](), [tests/test_paranoid.py:1-98](), [tests/test_encoding.py:1-71](), [tests/test_issue18.py:1-69]()

---

## Code Coverage Configuration
Code coverage is tracked and filtered using the `.coveragerc` configuration file [.coveragerc:1-2](). 

To maintain signal-to-noise ratio in coverage reports, the configuration explicitly omits test fixtures, entrypoint scripts, and interactive command-line interface implementations:
- Test suites (`*/tests/*`) [.coveragerc:2]()
- Package main entrypoint (`paranoid_deobfuscator/__main__.py`) [.coveragerc:2]()
- CLI command bindings (`paranoid_deobfuscator/commands/*`) [.coveragerc:2]()

Sources: [.coveragerc:1-2]()

---

## CI Pipeline & GitHub Actions Workflows
Automated testing is defined in `.github/workflows/run_tests.yml` [.github/workflows/run_tests.yml:1-25](). The workflow triggers on every push event [.github/workflows/run_tests.yml:3]() and runs across a matrix of Python versions (`3.10`, `3.11`, `3.12`, `3.13`) [.github/workflows/run_tests.yml:8-10]() on an `ubuntu-latest` runner environment [.github/workflows/run_tests.yml:7]().

### Workflow Execution Steps
1. **Checkout**: Checks out the repository using `actions/checkout@v3` [.github/workflows/run_tests.yml:13]().
2. **Setup Python**: Configures the targeted Python matrix version using `actions/setup-python@v4` [.github/workflows/run_tests.yml:14-17]().
3. **Dependency Installation**: Upgrades `pip`, installs `poetry`, and installs dependencies including test groups (`poetry install --with test`) [.github/workflows/run_tests.yml:18-22]().
4. **Test Execution**: Executes the test suite via `poetry run pytest` [.github/workflows/run_tests.yml:23-25]().

```mermaid
graph TD
    Trigger["Push Event"] --> Workflow[".github/workflows/run_tests.yml"]
    Workflow --> Matrix["Matrix Python-Version 3.10 to 3.13"]
    Matrix --> Checkout["actions/checkout@v3"]
    Checkout --> SetupPython["actions/setup-python@v4"]
    SetupPython --> InstallDeps["poetry install --with test"]
    InstallDeps --> RunPytest["poetry run pytest"]
```
Sources: [.github/workflows/run_tests.yml:1-25]()

---

# Page: Repository Governance

# Repository Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/01_bug_report.yml](.github/ISSUE_TEMPLATE/01_bug_report.yml)
- [.github/assets/after.png](.github/assets/after.png)
- [.github/assets/before.png](.github/assets/before.png)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope
This page documents the repository governance model, licensing terms, maintenance automation, community contribution infrastructure, and visual documentation assets for `paranoid-deobfuscator`. It covers how issues are managed, who maintains ownership, how contributions are licensed under the Apache 2.0 framework, and how automated workflows streamline repository maintenance.

---

## 1. Licensing Model
The repository is licensed under the **Apache License, Version 2.0**, providing explicit patent and copyright grants to users and contributors while requiring preservation of copyright notices, license texts, and modification markers.

```
+-------------------------------------------------------+
                LICENSE (Apache 2.0)
+-------------------------------------------------------+
| - Definitions (Section 1)                             |
| - Grant of Copyright License (Section 2)              |
| - Grant of Patent License (Section 3)                 |
| - Redistribution Conditions (Section 4)               |
+-------------------------------------------------------+
```
Sources: [LICENSE:1-126]()

---

## 2. Code Ownership and Maintainers
Repository access and review responsibilities are managed via the `CODEOWNERS` file. All core paths and pull requests fall under the direct review authority of the primary maintainer, `@giacomoferretti`.

```
+-------------------------------------------------------+
                  .github/CODEOWNERS
+-------------------------------------------------------+
| Path: *                                               |
| Owner: @giacomoferretti                               |
+-------------------------------------------------------+
```
Sources: [.github/CODEOWNERS:1-1]()

---

## 3. Issue Reporting and Bug Report Templates
To maintain high-quality bug reports, the project uses a structured issue template (`.github/ISSUE_TEMPLATE/01_bug_report.yml`). This template enforces a structured description, reproduction steps, environment specifications (OS, Python version), and a mandatory report information block simulating `DeobfuscatorHelper_getString` output.

```mermaid
graph TD
    A["UserIssueSubmission"] --> B["GitHubIssueTemplate"]
    B --> C["BugReportForm [.github/ISSUE_TEMPLATE/01_bug_report.yml:1-54]"]
    C --> D["DeobfuscatorHelper_getString Validation Block"]
    D --> E["ParsedParanoidChunkPayload"]

    subgraph "Natural Language Space"
        A
        B
    end

    subgraph "Code Entity Space"
        C
        D
        E
    end
```
Sources: [.github/ISSUE_TEMPLATE/01_bug_report.yml:1-53]()

---

## 4. Maintenance Automation: Stale Issue Bot
Repository housekeeping is automated via GitHub Actions using the official stale action (`actions/stale@v9`). The workflow runs daily on a cron schedule (`0 0 * * *`) to flag and track inactive issues bearing the `waiting-for-issuer` label.

```mermaid
graph TD
    A["GitHubActionsScheduler"] -->|Cron: 0 0 * * *| B["StaleWorkflow [.github/workflows/stale.yml:1-16]"]
    B --> C["actions/stale@v9 Action Engine"]
    C --> D["CheckLabel: waiting-for-issuer"]
    D --> E["MarkIssueStaleAfter30Days"]

    subgraph "Natural Language Space"
        A
        D
        E
    end

    subgraph "Code Entity Space"
        B
        C
    end
```
Sources: [.github/workflows/stale.yml:1-15]()

---

## 5. Funding and Community Sponsorship
Financial support configuration is handled via `.github/FUNDING.yml`, exposing custom payment links and platform integrations to sustain open-source development.

* **Custom Link**: `paypal.me/hexile0`
* **Ko-fi**: `giacomoferretti`
* **Liberapay**: `giacomoferretti`

Sources: [.github/FUNDING.yml:1-3]()

---

## 6. Documentation Assets
The repository contains visual comparison assets stored in `.github/assets/` to illustrate the visual impact of deobfuscation on target applications or disassembly listings in the project README.

* `.github/assets/before.png`: Disassembly / decompiled view prior to deobfuscation.
* `.github/assets/after.png`: Cleaned disassembly view following deobfuscation execution.

Sources: [.github/assets/before.png:1-1](), [.github/assets/after.png:1-1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [paranoid_deobfuscator/commands/deobfuscate.py](paranoid_deobfuscator/commands/deobfuscate.py)
- [paranoid_deobfuscator/paranoid/__init__.py](paranoid_deobfuscator/paranoid/__init__.py)
- [paranoid_deobfuscator/smali/instructions.py](paranoid_deobfuscator/smali/instructions.py)
- [paranoid_deobfuscator/smali/register.py](paranoid_deobfuscator/smali/register.py)

</details>



## Purpose and Scope
This page defines domain-specific terms, tooling concepts, and internal code entities used across the `paranoid-deobfuscator` codebase. It bridges high-level reverse engineering terminology with concrete Python classes, regex patterns, and parser states implemented in the project.

---

## Technical Definitions & Code References

### Apktool
A third-party tool used for reverse engineering Android APK binaries. It decodes resources and disassembles DEX bytecode into Smali files, and conversely rebuilds modified Smali directories back into packaged APKs [`README.md:79-83]().

Sources: `README.md:79-83`

### Baksmali / Smali
`baksmali` is the disassembler implementation for the DEX (Dalvik Executable) format, and `smali` is its corresponding assembler. In the context of static analysis workflows, they are used to convert raw `.dex` files into human-readable text representations and back [`README.md:86-90]().

Sources: `README.md:86-90`

### Chunk
An encrypted or obfuscated segment of string data stored within arrays inside the obfuscated application. The deobfuscator extracts these chunks to reconstruct original strings via JSON artifacts or helper commands [`README.md:75](), `paranoid_deobfuscator/commands/helpers.py`.

Sources: `README.md:75`, `paranoid_deobfuscator/commands/helpers.py`

### Clinit (`<clinit>`)
The static constructor method of a class in Dalvik bytecode. In Paranoid-obfuscated applications, class static initializers frequently set up decryption keys, chunk arrays, and seed states. The parser tracks whether it is currently inside a static constructor via `ParanoidSmaliParser.State` [`paranoid_deobfuscator/paranoid/__init__.py:114`].

Sources: `paranoid_deobfuscator/paranoid/__init__.py:114`

### DEX (Dalvik Executable)
The compiled bytecode format executed by the Android Runtime (ART) and Dalvik virtual machine. Deobfuscation targets Smali code generated from DEX files.

Sources: `README.md:86-90`

### getString
The target method invocation pattern introduced by the Paranoid obfuscation scheme. At runtime, calls to this method take integer identifiers and return the decrypted string. The deobfuscator identifies these calls to replace them with static string literals (`paranoid_deobfuscator/paranoid/__init__.py:66](), `paranoid_deobfuscator/commands/deobfuscate.py:65]()).

Sources: `paranoid_deobfuscator/paranoid/__init__.py:66`, `paranoid_deobfuscator/commands/deobfuscate.py:65`

### Nop
The no-operation instruction in Smali bytecode. While not explicitly modeled as a separate class, instruction parsing skips or handles control flow around execution boundaries.

Sources: `paranoid_deobfuscator/smali/instructions.py:28-45`

### Paranoid / LSParanoid
Open-source string obfuscation tools designed for Android applications [`README.md:1-14](). They encrypt literal strings at compile-time and insert decryption routines using XorShift random states and chunk indices.

Sources: `README.md:1-14`

### Register
Dalvik virtual machine registers (`v0`-`v15` for locals, `p0`-`p15` for parameters) modeled inside the analysis package to track data flow and constant propagation (`paranoid_deobfuscator/smali/register.py:19-43]()).

Sources: `paranoid_deobfuscator/smali/register.py:19-43`

### SmaliRegisterConst
A concrete subclass of `SmaliRegister` representing constant integer values assigned to registers during execution tracing (`paranoid_deobfuscator/smali/register.py:45-54]()).

Sources: `paranoid_deobfuscator/smali/register.py:45-54`

### Target Method
The specific decryption method signature (`SmaliMethod`) searched for during the parsing and rewriting passes [`paranoid_deobfuscator/paranoid/__init__.py:66](), `paranoid_deobfuscator/commands/deobfuscate.py:65]()).

Sources: `paranoid_deobfuscator/paranoid/__init__.py:66`, `paranoid_deobfuscator/commands/deobfuscate.py:65`

### Try Block
Exception handling regions bound by `:try_start` and `:try_end` labels. The deobfuscator tracks entry and exit from these blocks to ensure instruction rewriting does not disrupt exception dispatching (`paranoid_deobfuscator/commands/deobfuscate.py:112-118]()).

Sources: `paranoid_deobfuscator/commands/deobfuscate.py:112-118`

### Type Descriptor
Dalvik type representations (such as `Ljava/lang/String;`, `I`, or `[B`) matched via regular expressions during instruction parsing (`paranoid_deobfuscator/smali/instructions.py:25]()).

Sources: `paranoid_deobfuscator/smali/instructions.py:25`

### Unicode Escape
Special character encoding and decoding routines handled in string translation utilities (`paranoid_deobfuscator/encoding.py`).

Sources: `paranoid_deobfuscator/encoding.py`

---

## Architecture to Code Mappings

### Diagram: Domain Term to Code Entity Mapping
```mermaid
graph TD
    TermRegister["Register"] --> CodeRegister["SmaliRegister"]
    TermConst["SmaliRegisterConst"] --> CodeConst["SmaliRegisterConst.val"]
    TermTarget["Target Method"] --> CodeTarget["SmaliMethod"]
    TermParser["Paranoid Parser"] --> CodeParser["ParanoidSmaliParser"]
    TermInstr["Instruction Parse"] --> CodeInstr["SmaliInstrConst"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `paranoid_deobfuscator/smali/register.py:19-54`, `paranoid_deobfuscator/paranoid/__init__.py:59-125`, `paranoid_deobfuscator/smali/instructions.py:48-65`

### Diagram: String Deobfuscation Flow Mapping
```mermaid
graph TD
    ObfuscatedCall["getString Call"] --> Parser["ParanoidSmaliDeobfuscator"]
    Parser --> RegCheck["SmaliRegisterConst"]
    RegCheck --> Helper["DeobfuscatorHelper.getString"]
    Helper --> Random["RandomHelper"]
    Random --> OutputString["Decrypted String Literal"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `paranoid_deobfuscator/commands/deobfuscate.py:136-185`, `paranoid_deobfuscator/paranoid/DeobfuscatorHelper.py`, `paranoid_deobfuscator/paranoid/RandomHelper.py`