# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [compress/huff_nemesis2.go](compress/huff_nemesis2.go)
- [compress/huff_sloane.go](compress/huff_sloane.go)
- [compress/lz_bluesky.go](compress/lz_bluesky.go)
- [compress/lz_elmerswd.go](compress/lz_elmerswd.go)
- [compress/lzh_refpack.go](compress/lzh_refpack.go)
- [main.go](main.go)
- [splitter/splitter.go](splitter/splitter.go)

</details>



sega2asm is a Sega Mega Drive / Genesis ROM disassembler and splitter. It ingests a compiled ROM image alongside a YAML project configuration, symbol files, and character maps, then decomposes the binary into structured Motorola 68000 (`m68k`) assembly, Zilog Z80 (`z80`) assembly, raw binaries, graphics sheets (`.png`), PCM audio (`.wav`), and text assets. The generated assembly code is designed to be compatible with `clownassembler` [README.md:1-7]().

For installation instructions, build commands, CLI flag references (`-c`, `-s`, `-t`, `-v`, `--dry-run`), and the `detect` subcommand, see [Getting Started & CLI](#1.1). For pre-configured project setups such as *Altered Beast* and *Spider-Man vs Kingpin*, see [Example Projects](#1.2). For auxiliary tooling like emulator shell scripts, see [Optional Tooling](#1.3).

---

## High-Level Pipeline

The disassembly and splitting process is orchestrated by `splitter.Splitter.Run()` in [splitter/splitter.go:35-220](). The pipeline reads configuration inputs, loads and verifies the ROM binary via SHA1 checksums, initializes global symbol tables and character maps, and loops through user-defined memory segments to dispatch them to specialized segment processors.

```mermaid
graph TD
    A["Main CLI Entrypoint<br/>`main.go:newRootCmd`"] -->|Load YAML Config| B["Splitter Orchestrator<br/>`splitter.Splitter.Run`"]
    B -->|Load ROM & Verify| C["ROM Parser<br/>`types.LoadROM`"]
    B -->|Load Symbols & TBL| D["Symbol & Charmap Engine<br/>`types.LoadSymbols`"]
    B -->|Iterate Segments| E["Segment Dispatcher<br/>`segments.Lookup`"]
    E -->|Process Header/Binary| F["Header/Bin Processor<br/>`segments`"]
    E -->|Process Code| G["M68K/Z80 Disassembler<br/>`disasm`"]
    E -->|Process Assets| H["Compression & GFX Codecs<br/>`compress` & `gfx`"]
    F & G & H --> I["Output Emission<br/>`ports.asm`, `variables.asm`, `.asm`, Assets"]

    subgraph "Pipeline Execution Space"
        B
        C
        D
        E
    end
    subgraph "Core Subsystems"
        F
        G
        H
        I
    end
```

**Sources:** [splitter/splitter.go:35-220](), [main.go:25-88]()

---

## Repository Layout

The codebase is modularly structured across several packages, separating configuration loading, ROM manipulation, CPU disassemblers, compression codecs, and graphics conversion routines.

```mermaid
graph LR
    Root["sega2asm Repo"] --> Main["`main.go`<br/>CLI entrypoint & cobra commands"]
    Root --> Splitter["`splitter/`<br/>`Splitter.Run` orchestration"]
    Root --> Types["`types/`<br/>Config, symbols, charmap, bit readers"]
    Root --> Segments["`segments/`<br/>Segment type handlers"]
    Root --> Disasm["`disasm/`<br/>M68K & Z80 CPU backends"]
    Root --> Compress["`compress/`.<br/>Compression codecs & signature detection"]
    Root --> Gfx["`gfx/`<br/>Bit-depth codecs & tile/PNG converters"]
    Root --> Optional["`optional/`<br/>Emulator helper scripts"]

    subgraph "Core Packages"
        Splitter
        Types
        Segments
        Disasm
        Compress
        Gfx
    end
```

- `main.go`: Implements the command-line interface using `cobra`, including the root splitter command and the `detect` signature scanner [main.go:1-118]().
- `splitter/`: Contains pipeline logic, hardware register generation (`ports.asm`), RAM variable exports (`variables.asm`), and main glue assembly emission [splitter/splitter.go:1-228]().
- `types/`: Houses data structures for configurations, symbol tables, charmaps (.tbl), ROM readers, bitstream utilities, and algorithm registries [types/]() *(see child pages for details)*.
- `segments/`: Dispatches segment types (`header`, `m68k`, `z80`, `gfx`, `gfxcomp`, `pcm`, `text`, `bin`) to their respective handlers [README.md:12-22]().
- `disasm/`: Provides M68000 and Z80 instruction decoders, flow control analysis, and effective address evaluation [README.md:1-7]().
- `compress/`: Implements over 30 Genesis compression algorithms (such as `huffnemesis`, `lzkosinski`, `mixedenigma`, `lzhrefpack`) and signature auto-detection [README.md:24-33]().
- `gfx/`: Handles 1bpp, 2bpp, 4bpp, and 8bpp tile conversion to and from PNG graphic sheets.
- `optional/`: Auxiliary emulator scripts like `gensr57shell.lua`.

**Sources:** [README.md:1-416](), [main.go:1-118](), [splitter/splitter.go:1-228]()

---

## Child Pages

For deep technical details on specific subsystems, refer to the following child documentation pages:

- [Getting Started & CLI](#1.1) — Installation procedures, build instructions, Cobra CLI flags (`-c`, `-s`, `-t`, `-v`, `--dry-run`), the `detect` subcommand, release workflows, and `.gitignore` conventions.
- [Example Projects](#1.2) — Detailed walkthroughs of project configurations under `example/` (such as *Altered Beast* and *Spider-Man vs Kingpin* YAML schemas, symbol files, and `.tbl` character maps) and guidance on authoring custom project configs.
- [Optional Tooling](#1.3) — Documentation for auxiliary utilities, including the `optional/gensr57shell.lua` Gens emulator helper script.

**Sources:** [README.md:1-7](), [main.go:75-111]()

---

# Page: Getting Started & CLI

# Getting Started & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [compress/huff_nemesis2.go](compress/huff_nemesis2.go)
- [compress/huff_sloane.go](compress/huff_sloane.go)
- [compress/lz_bluesky.go](compress/lz_bluesky.go)
- [compress/lz_elmerswd.go](compress/lz_elmerswd.go)
- [compress/lzh_refpack.go](compress/lzh_refpack.go)
- [example/alteredbeast_sjis.tbl](example/alteredbeast_sjis.tbl)
- [main.go](main.go)

</details>



This leaf page details the installation, build process, Cobra command-line interface (CLI) flags, the `detect` subcommand, the GitHub Actions release workflow, and `.gitignore` conventions for `sega2asm`.

---

## Installation & Building

`sega2asm` requires a modern Go environment (Go 1.22+). To build the binary from source, clone the repository and run the standard Go build command:

```bash
git clone https://github.com/hansbonini/sega2asm.git
cd sega2asm
go build -o sega2asm .
```

The application initializes its package dependencies, loading compression codecs via side-effect imports in `main.go` (`[main.go:8-9]()`), and compiles into a standalone binary.

Sources: [`main.go:1-119`]()

---

## Command-Line Interface (CLI) & Cobra Flags

The CLI is structured around [Cobra](https://github.com/spf13/cobra), defining a root command (`newRootCmd`) that accepts an optional configuration YAML argument or flag [main.go:25-88]().

```
+-----------------------------------------------------------------+
|                  CLI Execution Space (`main.go`)                |
|                                                                 |
|   `main()` ---> `newRootCmd()`                                  |
|                    |                                            |
|                    +--> Parse Flags (`-c`, `-s`, `-t`, `-v`, ...) |
|                    |                                            |
|                    +--> `types.LoadConfig(configFile)`          |
|                    |                                            |
|                    +--> `splitter.New(cfg, options)`            |
|                    |                                            |
|                    +--> `sp.Run()`                              |
+-----------------------------------------------------------------+
```

### Supported Flags

| Flag | Shorthand | Description | Code Binding |
|---|---|---|---|
| `--config` | `-c` | Configuration YAML file path | `[main.go:77]()` |
| `--symbols` | `-s` | Symbols file (overrides configuration path) | `[main.go:78]()` |
| `--charmap` | `-t` | Charmap `.tbl` file (overrides configuration path) | `[main.go:79]()` |
| `--verbose` | `-v` | Enables verbose logging output during splitting | `[main.go:80]()` |
| `--dry-run` | *(none)* | Parses configuration and symbols without writing output files | `[main.go:81]()` |

If no configuration file is specified via `-c` or positional arguments, `newRootCmd` outputs usage information and exits [main.go:40-46](). When flags are supplied, `types.LoadConfig` initializes the project structure [main.go:51](), after which overrides are applied [main.go:56-61]() before instantiating and executing `splitter.New` [main.go:63-68]().

Sources: [`main.go:25-88`]()

---

## The `detect` Subcommand

`sega2asm` provides an auxiliary subcommand, `detect`, defined in `newDetectCmd()` [main.go:90-111](). This subcommand scans a raw ROM binary for known compression algorithm signatures registered in the `types` package.

```
+--------------------------------------------------------------------+
|                Detection Pipeline (`newDetectCmd`)                 |
|                                                                    |
|   `detect <rom>` ---> `os.ReadFile(args[0])`                       |
|                          |                                         |
|                          v                                         |
|                       `types.Detect(data)`                         |
|                          |                                         |
|                          v                                         |
|             Iterate & Print Matches (`$06X  %s`)                   |
+--------------------------------------------------------------------+
```

### Execution Behavior
1. Reads the target ROM file into memory (`os.ReadFile`) [main.go:96]().
2. Invokes `types.Detect(data)` to perform signature pattern matching across all registered codecs [main.go:100]().
3. Prints any matches found, displaying the hexadecimal ROM offset and algorithm name [main.go:105-107](). If no signatures match, it reports that no known compression signatures were found [main.go:101-103]().

Sources: [`main.go:90-111`]()

---

## Release Workflow & Cross-Compilation

Automated releases are handled via GitHub Actions in [.github/workflows/release.yml](.github/workflows/release.yml) [.github/workflows/release.yml:1-85](). The workflow triggers upon pushing a version tag matching `v*` [.github/workflows/release.yml:4-6]().

```
+--------------------------------------------------------------------+
|               CI/CD Release Pipeline (`release.yml`)               |
|                                                                    |
|   Tag Push (`v*`) ---> Setup Go 1.22                               |
|                            |                                       |
|                            v                                       |
|                  Build Multi-Platform Binaries                     |
|                  (`windows/amd64`, `linux/amd64`, etc.)            |
|                            |                                       |
|                            v                                       |
|                  Create Archives (`zip` / `tar.gz`)                |
|                            |                                       |
|                            v                                       |
|                  Publish GitHub Release (`ncipollo`)               |
+--------------------------------------------------------------------+
```

### Compilation Flags
During the build matrix step, `go build` is executed with linker flags (`-ldflags`) to strip debugging symbols and inject version metadata [.github/workflows/release.yml:49-51]():
- `-s -w`: Strips symbol tables and DWARF debugging information to minimize binary footprint.
- `-X main.Version`: Injects the Git tag version.
- `-X main.BuildTime`: Injects the UTC build timestamp.
- `-X main.GitCommit`: Injects the specific commit SHA.

Binaries are compiled for `windows/amd64`, `linux/amd64`, `linux/arm64`, `darwin/amd64`, and `darwin/arm64` [.github/workflows/release.yml:35](), archived into `.zip` or `.tar.gz` bundles [.github/workflows/release.yml:56-74](), and published via `ncipollo/release-action` [.github/workflows/release.yml:77-85]().

Sources: [.github/workflows/release.yml:1-85]()

---

## `.gitignore` Conventions

The root `.gitignore` file enforces standard repository cleanliness by excluding build outputs, compiled binaries, and temporary project analysis markdown files [.gitignore:1-3]():

```text
out
sega2asm
Altered Beast (USA, Europe).md
```

- `out`: The default output directory where disassembled assembly, extracted graphics (`.png`), and audio assets are written by the splitter.
- `sega2asm`: Compiled local executable binaries.
- `*.md`: Generated project summary reports or documentation logs.

Sources: [.gitignore:1-3]()

---

# Page: Example Projects

# Example Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [example/alteredbeast.yaml](example/alteredbeast.yaml)
- [example/alteredbeast_sjis.tbl](example/alteredbeast_sjis.tbl)
- [example/alteredbeast_symbols.txt](example/alteredbeast_symbols.txt)
- [example/spidermanvskingpin.yaml](example/spidermanvskingpin.yaml)
- [example/spidermanvskingpin_default.tbl](example/spidermanvskingpin_default.tbl)
- [example/spidermanvskingpin_symbols.txt](example/spidermanvskingpin_symbols.txt)

</details>



## Purpose and Scope
This wiki page provides a comprehensive technical walkthrough of the reference project configurations provided in the `example/` directory of `sega2asm`. It details the structural design of configuration YAML files (focusing on *Altered Beast* and *Spider-Man vs. Kingpin*), symbol files (`_symbols.txt`), Thingy-format character maps (`.tbl`), and the workflow for authoring a custom Sega Mega Drive / Genesis disassembly project.

---

## 1.2.1 Configuration YAML Architecture
Project configurations in `sega2asm` are defined via declarative YAML manifests. These files specify ROM metadata, verification hashes, global compilation options, and a sequential list of address segments defining how the binary stream is interpreted.

The *Altered Beast* configuration (`[example/alteredbeast.yaml:1-319]()`) demonstrates standard ROM partitioning, mixing raw header data, M68000 assembly blocks, embedded palettes (`type: bin`), and fine-grained instruction/data `hints`. 

```mermaid
graph TD
    YAML["example/alteredbeast.yaml"] --> GlobalOpts["Options Block (Platform, Region, Paths)"]
    YAML --> Segments["Segments Array (Header, M68k, Bin)"]
    Segments --> HintBlocks["Inline Hints (ptr_table, data_byte, text)"]
    GlobalOpts --> OutputGen["Splitter Pipeline Output Directories"]
    Segments --> DisasmEngine["Per-Segment Disassembler Dispatch"]
```
*Diagram 1: Configuration Loading and Segment Dispatch Pipeline.*  
Sources: `[example/alteredbeast.yaml:1-319]()`

In contrast, the *Spider-Man vs. Kingpin* configuration (`[example/spidermanvskingpin.yaml:1-38]()`) highlights compressed graphics assets, leveraging specialized stream processors (`type: gfxcomp`) coupled with compression metadata (`compression: huffsloane`) located in high ROM addresses (`0x0007F658–0x0007FD87`).

Sources: `[example/alteredbeast.yaml:1-319]()`, `[example/spidermanvskingpin.yaml:1-38]()`

---

## 1.2.2 Symbol Tables and Memory Mapping
Symbol files provide symbolic names for absolute ROM execution addresses and RAM variable locations, improving the readability of generated assembly code. 

The *Altered Beast* symbol table (`[example/alteredbeast_symbols.txt:1-71]()`) uses a key-value mapping format where labels are equated to hex addresses. Subroutines and hardware vectors are mapped in ROM space (e.g., `load_animtbl = $0000419a`, `nemesis_decomp = $0000c29c`), while system variables target Work RAM space (`DIFFICULTY = $FFFFFE04`, `SEGARD_DECOMP_BUFFER = $FFFFF400`).

```mermaid
graph TD
    SymFile["example/alteredbeast_symbols.txt"] --> LoadSym["Symbol Parser Engine"]
    LoadSym --> ROMAddresses["ROM Subroutines (load_animtbl, nemesis_decomp)"]
    LoadSym --> RAMAddresses["RAM Variables (DIFFICULTY, SEGARD_DECOMP_BUFFER)"]
    ROMAddresses --> AsmOutput["M68000 Assembly Generation"]
    RAMAddresses --> AsmOutput
```
*Diagram 2: Symbol Mapping Resolution Flow.*  
Sources: `[example/alteredbeast_symbols.txt:1-71]()`

Sources: `[example/alteredbeast_symbols.txt:1-71]()`, `[example/spidermanvskingpin_symbols.txt:1-2]()`

---

## 1.2.3 Character Mapping and Text Translation
To process embedded string literals and text graphics, `sega2asm` supports Thingy-style `.tbl` character mapping files. 

The *Altered Beast* Shift-JIS table (`[example/alteredbeast_sjis.tbl:1-483]()`) maps single-byte and multi-byte hex sequences to human-readable characters. It defines ASCII ranges (`20= `, `41=A`, `5A=Z`) (`[example/alteredbeast_sjis.tbl:7-101]()`), half-width Katakana (`A1=｡`, `DF=ﾟ`) (`[example/alteredbeast_sjis.tbl:103-166]()`), Hiragana blocks (`82A0=あ`, `82F1=ん`) (`[example/alteredbeast_sjis.tbl:168-252]()`), and full-width alphanumeric equivalents (`824F=０`, `8260=Ａ`) (`[example/alteredbeast_sjis.tbl:421-483]()`). 

Empty tables like `[example/spidermanvskingpin_default.tbl:1-1]()` serve as passthrough placeholders when custom translation mapping is unrequired.

Sources: `[example/alteredbeast_sjis.tbl:1-483]()`, `[example/spidermanvskingpin_default.tbl:1-1]()`

---

## 1.2.4 Authoring Your Own Project
To author a custom disassembly project for a new Mega Drive / Genesis ROM:

1. **Obtain and Verify ROM**: Compute the SHA-1 checksum of the target ROM to ensure alignment with specific revisions (as demonstrated by the *Altered Beast* REV02 hash `38945360D824D2FB9535B4FD7F25B9AA9B32F019` in `[example/alteredbeast.yaml:4]()`).
2. **Create YAML Manifest**: Define the options block (`platform: genesis`, `region: ntsc`, base and build output paths) (`[example/alteredbeast.yaml:6-19]`).
3. **Partition Segments**: Map out the ROM address space sequentially. Start with a `header` segment (`[example/alteredbeast.yaml:24-27]()`), followed by `m68k` code segments, raw `bin` blocks for palettes (`[example/alteredbeast.yaml:115-120]()`), and compressed graphics (`gfxcomp`) for assets (`[example/spidermanvskingpin.yaml:26-31]()`).
4. **Define Hints**: Insert precise offsets within code segments to override disassembler heuristics (e.g., specifying pointer tables via `ptr_table`, raw data via `data_byte`, or inline strings via `text`) (`[example/alteredbeast.yaml:39-63]()`).
5. **Supply Auxiliary Files**: Build accompanying symbol tables (`_symbols.txt`) and character mapping tables (`.tbl`) to resolve code subroutines and text formatting.

Sources: `[example/alteredbeast.yaml:1-319]`, `[example/spidermanvskingpin.yaml:1-38]()`, `[example/alteredbeast_symbols.txt:1-71]()`, `[example/alteredbeast_sjis.tbl:1-483]()`

---

# Page: Optional Tooling

# Optional Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optional/gensr57shell.lua](optional/gensr57shell.lua)

</details>



## Purpose and Scope

The `optional/` directory provides supplementary scripting utilities designed to assist in reverse-engineering Sega Mega Drive / Genesis ROMs for use with `sega2asm`. Specifically, `optional/gensr57shell.lua` `[optional/gensr57shell.lua:1-151]()` integrates with the Gens R57SHELL Mod emulator to dynamically trace M68000 execution, calculate real-time code coverage, identify referenced data pointers via instruction pattern matching, and export a fully structured `segments.yaml` configuration file tailored for the `sega2asm` pipeline.

---

## Gens Emulator Helper Script (`gensr57shell.lua`)

The Gens helper script operates as a Lua plugin inside the Gens R57SHELL Mod environment. It hooks into the emulator's execution monitoring and graphics rendering loops to record which parts of the ROM are actively executed during gameplay or automated test suites.

### System Architecture and Code Entity Mapping

The following diagram bridges the high-level tracing concepts to their concrete implementations within `optional/gensr57shell.lua` `[optional/gensr57shell.lua:1-151]()`:

```mermaid
graph TD
    subgraph NaturalLanguage["Execution Tracing Concepts"]
        ROMSizeDetect["Dynamic ROM Size Detection"]
        ExecHook["M68K Execution Interceptor"]
        FlowCtrl["Control Flow & Subroutine Tracker"]
        DataRef["Data Reference Extractor"]
        YAMLGen["Segments Configuration Exporter"]
        HUD["Emulator Overlay & UI"]
    end

    subgraph CodeSpace["gensr57shell.lua Code Entities"]
        ROMSizeFn["get_dynamic_rom_size()"]
        RegExec["memory.registerexec()"]
        CloseFn["close_current()"]
        DataSegFn["add_data_seg()"]
        ExportFn["export_to_yaml()"]
        GUIReg["gui.register()"]
    end

    ROMSizeDetect --> ROMSizeFn
    ExecHook --> RegExec
    FlowCtrl --> CloseFn
    DataRef --> DataSegFn
    YAMLGen --> ExportFn
    HUD --> GUIReg
```
Sources: `[optional/gensr57shell.lua:14-151]()`

---

## Execution Hook and Flow Analysis

The script initializes by determining the active ROM size dynamically using `get_dynamic_rom_size()` `[optional/gensr57shell.lua:14-19]`, falling back to reading the ROM size header vector at `0x0001A4` or defaulting to 4MB (`0x400000`) `[optional/gensr57shell.lua:16-18]`.

Execution tracing is driven by `memory.registerexec()` `[optional/gensr57shell.lua:77-112]`, which invokes a callback on every instruction PC address encountered during emulation:

```mermaid
graph TD
    Start["memory.registerexec Callback"] --> CheckSize{{"pc < ROM_SIZE?"}}
    CheckSize -- No --> Exit["Return"]
    CheckSize -- Yes --> MarkDisc["mark_discovered(pc, 2)"]
    MarkDisc --> ReadOp["Read Opcode (memory.readwordunsigned)"]
    ReadOp --> CheckTerm{{"Flow Terminator? (RTS/JMP)"}}
    CheckTerm -- Yes --> CloseCurr["close_current(pc + 2)"]
    CheckTerm -- No --> CheckCall{{"Subroutine Call? (BSR/JSR)"}}
    CheckCall -- Yes --> CloseCall["close_current(pc + 4)"]
    CheckCall -- No --> CheckData{{"Data Reference? (LEA/MOVE.L)"}}
    CheckData -- Yes --> AddData["add_data_seg(ptr, size)"]
    CheckData -- No --> End["Continue Execution"]
```
Sources: `[optional/gensr57shell.lua:77-112]()`

### Key Flow-Control Functions

- **`mark_discovered(addr, size)`**: Iterates through a byte range starting at `addr` for `size` bytes, populating the `bitmask` table with status `1` to signify verified code or data coverage `[optional/gensr57shell.lua:29-37]`.
- **`get_real_coverage()`**: Computes the percentage of unique bytes touched relative to `ROM_SIZE` `[optional/gensr57shell.lua:40-46]`.
- **`close_current(end_addr)`**: Finalizes the active code block (`current_start`), registering it in the `segments` table as an `m68k` code segment under subdirectory `code` with a name formatted as `sub_%06X` `[optional/gensr57shell.lua:48-62]`.

Sources: `[optional/gensr57shell.lua:29-62]()`

---

## Data Reference Tracking and YAML Export

As instructions execute, the script inspects specific addressing modes to discover embedded pointers to data assets:

- **Absolute Long Loads (`LEA`, `PEA`)**: Opcode patterns `0x41F9` and `0x4879` extract a 32-bit absolute address (`ptr`) via `memory.readlongunsigned(pc + 2)` and register a initial 2-byte binary data segment `[optional/gensr57shell.lua:101-104]`.
- **Immediate Long Moves (`MOVE.L #imm, An/Dn`)**: Opcode mask `0xF1FF == 0x203C` captures 4-byte immediate pointers, registering a 4-byte binary data segment `[optional/gensr57shell.lua:105-107]`.
- **PC-Relative Displacements (`LEA (disp, PC)`)**: Opcode `0x41FA` resolves relative offsets to target data addresses `[optional/gensr57shell.lua:108-111]`.

```mermaid
graph TD
    subgraph DataTracking["Data Segment Discovery Flow"]
        Instruction["Instruction Opcode Match"] --> LEAPEA{{"0x41F9 or 0x4879?"}}
        LEAPEA -- Yes --> ReadLong1["Read Long Pointer at pc + 2"]
        ReadLong1 --> RegData2["add_data_seg(ptr, 2)"]
        
        LEAPEA -- No --> MoveL{{"MOVE.L Immediate 0x203C?"}}
        MoveL -- Yes --> ReadLong2["Read Long Pointer at pc + 2"]
        ReadLong2 --> RegData4["add_data_seg(ptr, 4)"]

        MoveL -- No --> PCRel{{"PC-Relative 0x41FA?"}}
        PCRel -- Yes --> ReadWord["Read Word Offset at pc + 2"]
        ReadWord --> RegDataPC["add_data_seg(pc + 2 + offset, 2)"]
    end
    
    subgraph ExportPipeline["YAML Generation Pipeline"]
        KeyHit["User Presses 'S' Key"] --> ExportFn["export_to_yaml()"]
        ExportFn --> SortSegs["Sort Segments by Address"]
        SortSegs --> Continuity["Calculate Continuity / End Addresses"]
        Continuity --> WriteFile["Write segments.yaml"]
    end
    
    RegData2 -.-> KeyHit
    RegData4 -.-> KeyHit
    RegDataPC -.-> KeyHit
```
Sources: `[optional/gensr57shell.lua:101-141]()`

### Export Configuration Structure

The `export_to_yaml()` function `[optional/gensr57shell.lua:114-141]` serializes the discovered segment map into `segments.yaml` (`OUTPUT_FILE`) `[optional/gensr57shell.lua:12]`. It enforces address continuity by setting each segment's end address to the start address of the subsequent segment (or `ROM_SIZE` for the final entry) `[optional/gensr57shell.lua:126-131]`, ensuring compatibility with `sega2asm` parser requirements.

---

## HUD and Interactive Controls

The script registers a graphical overlay using `gui.register()` `[optional/gensr57shell.lua:143-151]` to provide real-time feedback within the emulator viewport:

- Displays the current tracing PC (`Tracing: %06X`) or an `Idle` status.
- Renders the exact real-time coverage percentage (`Real Map: %.4f%%`) calculated by `get_real_coverage()` `[optional/gensr57shell.lua:40-46, 143-149]`.
- Listens for keyboard input polling (`input.get()['S']`), triggering `export_to_yaml()` when the user presses the `S` key `[optional/gensr57shell.lua:150]`.

Sources: `[optional/gensr57shell.lua:143-151]()`

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [splitter/splitter.go](splitter/splitter.go)
- [types/processor.go](types/processor.go)

</details>



This section provides an overview of the core engine and shared types layer in `sega2asm`. The core engine orchestrates the disassembler pipeline, configures segment iteration, manages shared primitives, and coordinates symbol and charmap resolution across ROM segments.

For detailed technical references, see the child pages:
- Splitter Pipeline: [Splitter Pipeline](#2.1)
- Configuration & Symbols: [Configuration & Symbols](#2.2)
- Shared Primitives (`types` package): [Shared Primitives (types package)](#2.3)

---

## Splitter Orchestration & Pipeline Architecture

The orchestration layer centers around the `Splitter` struct (`splitter/splitter.go`) [splitter/splitter.go:21-27] and its lifecycle execution method `Run()` [splitter/splitter.go:35-220]. It manages the primary execution workflow: loading the ROM binary [splitter/splitter.go:39-49], performing SHA-1 verification against configuration parameters [splitter/splitter.go:51-58], parsing symbol files [splitter/splitter.go:61-66], loading character maps [splitter/splitter.go:74-81], and ensuring output directory structures are initialized [splitter/splitter.go:83-95].

The engine then iterates through each configured segment in sequence, utilizing the processor registry to dispatch handling functions for specific segment types (such as code, header, graphics, or binary blobs) [splitter/splitter.go:116-174].

```mermaid
graph TD
    A["YAML Config"] --> B["splitter.New()"]
    B --> C["Splitter.Run()"]
    C --> D["types.LoadROM()"]
    C --> E["types.LoadSymbols()"]
    C --> F["types.LoadCharmap()"]
    D --> G["Segment Iteration Loop"]
    E --> G
    F --> G
    G --> H["segments.Lookup()"]
    H --> I["ProcessFunc(ctx)"]
    I --> J["Emit Assembly & Assets"]

    sub:Sources ["Sources: splitter/splitter.go:35-220, types/processor.go:10-21"]
    style sub:Sources fill:none,stroke:none
```

---

## Configuration, Symbols, and Charactor Mapping

The configuration system parses project definitions from YAML files, establishing global options, segmented address boundaries, and disassembler hints. Symbol management maps memory addresses to human-readable labels, while character map configurations (`.tbl`) facilitate the conversion of raw byte sequences into readable character strings during text segment decoding.

For details on schema definition, configuration structures, and parsing routines, see [Configuration & Symbols](#2.2).

```mermaid
graph LR
    YAML["YAML Config File"] --> Config["types.Config"]
    Symbols["Symbols File"] --> SymTable["types.SymbolTable"]
    Charmap[".tbl Charmap File"] --> CharMap["types.CharMap"]
    
    Config --> Splitter["splitter.Splitter"]
    SymTable --> Splitter
    CharMap --> Splitter

    sub:Sources ["Sources: splitter/splitter.go:39-82"]
    style sub:Sources fill:none,stroke:none
```

---

## Shared Primitives and Segment Context Layer

The `types` package (`types/processor.go`) provides fundamental data structures and interfaces shared across all segment processors and disassembler backends [types/processor.go:1-11]. This includes the core `Context` struct [types/processor.go:37-54], the `Result` output structure [types/processor.go:30-35], and the segment processor registration mechanism (`Register`, `Lookup`) [types/processor.go:13-20].

```mermaid
graph TD
    Context["types.Context"] --> ROM["types.ROM"]
    Context --> Seg["types.Segment"]
    Context --> Syms["types.SymbolTable"]
    Context --> Charmap["types.CharMap"]
    
    ProcessFunc["types.ProcessFunc"] --> Result["types.Result"]
    Result --> Includes["[]types.Include"]
    Result --> Hints["[]string"]

    sub:Sources ["Sources: types/processor.go:10-54"]
    style sub:Sources fill:none,stroke:none
```

For details on byte utilities, bit-stream readers, Huffman table builders, and decompression interfaces, see [Shared Primitives (types package)](#2.3).

---

# Page: Splitter Pipeline

# Splitter Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [splitter/splitter.go](splitter/splitter.go)
- [types/rom.go](types/rom.go)

</details>



## Purpose and Scope
This page details the implementation and execution lifecycle of `Splitter.Run` in the `splitter` package (`splitter/splitter.go:35-220`). The splitter pipeline serves as the central orchestration engine for `sega2asm`, transforming a binary Sega Mega Drive/Genesis ROM image into a structured set of assembly source files (`.asm`), raw binary assets, graphics, and audio files based on a YAML configuration schema.

---

## 1. Lifecycle Orchestration (`Splitter.Run`)

The main execution flow is managed by the `Splitter` struct (`splitter/splitter.go:21-27`), initialized via `New()` (`splitter/splitter.go:29-32`). The `Run` method executes a sequential series of verification, setup, processing, and emission steps.

```mermaid
graph TD
    Start["Splitter.Run"] --> LoadROM["types.LoadROM & Header Parse"]
    LoadROM --> CheckSHA["SHA1 Verification"]
    CheckSHA --> LoadSyms["types.LoadSymbols & Segment Injection"]
    LoadSyms --> LoadCharmap["types.LoadCharmap"]
    LoadCharmap --> MkDirs["Create Directories (asm, asset, build)"]
    MkDirs --> BuildCtx["Build segments.Context"]
    BuildCtx --> SegLoop["Segment Processing Loop & Z80 Lookahead"]
    SegLoop --> WriteMeta["Emit ports.asm & variables.asm"]
    WriteMeta --> WriteMain["Emit Main ASM Glue File"]
    WriteMain --> Report["Symbol Match Report & Split Hints"]
    Report --> End["Complete"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style End fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: High-level code entity data flow for `Splitter.Run`.*

**Sources:**
- `splitter/splitter.go:21-220`

---

## 2. ROM Loading and Verification

The pipeline begins by fetching the target binary path from the configuration (`cfg.Options.TargetPath`) and invoking `types.LoadROM` (`splitter/splitter.go:39-47`).

- **SMD De-interleaving:** `LoadROM` inspects the loaded byte slice for the standard Super Magic Drive (SMD) header signature (`0xAA`, `0xBB` at offset 8) (`types/rom.go:45-48`, `types/rom.go:59-61`). If detected, `deSMD` reorganizes the 16KB interleaved blocks back into a linear flat binary ROM image (`types/rom.go:63-79`).
- **Header Parsing:** `parseROMHeader` extracts standard metadata from the Mega Drive ROM header located at `$000100-$0001FF`, including internal names, checksums, and ROM/RAM address bounds (`types/rom.go:52`, `types/rom.go:81-104`).
- **SHA1 Validation:** If a `SHA1` hash string is specified in the configuration, `Splitter.Run` computes the SHA1 checksum of `r.Data` and compares it case-insensitively (`splitter/splitter.go:52-58`).

```mermaid
graph TD
    Load["types.LoadROM"] --> ReadFile["os.ReadFile"]
    ReadFile --> CheckSMD{"isSMD?"}
    CheckSMD -- Yes --> DeSMD["deSMD Interleaved Blocks"]
    CheckSMD -- No --> RawROM["Raw Flat Binary"]
    DeSMD --> ParseHdr["parseROMHeader ($0100-$01FF)"]
    RawROM --> ParseHdr
    ParseHdr --> Ret["Return *types.ROM"]

    style Load fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: ROM loading and header parsing routine.*

**Sources:**
- `splitter/splitter.go:38-59`
- `types/rom.go:39-104`

---

## 3. Asset and Symbol Initialization

Following ROM validation, the splitter loads auxiliary debugging and translation assets:

1. **Symbol Tables:** `types.LoadSymbols` reads the symbol file defined in `cfg.Options.SymbolsPath` (`splitter/splitter.go:61-65`). 
2. **Segment Name Injection:** Each configured segment's name is dynamically injected into the symbol table via `syms.Add(uint32(seg.Start), seg.Name)` with lower precedence than the explicit symbol file (`splitter/splitter.go:67-72`).
3. **Charmaps:** `types.LoadCharmap` parses text translation tables (`.tbl`) from `cfg.Options.CharmapPath` to support localized text segment decoding (`splitter/splitter.go:75-81`).

**Sources:**
- `splitter/splitter.go:60-82`

---

## 4. Directory Setup & Context Construction

The engine configures the target output layout using base paths from the configuration (`splitter/splitter.go:84-87`):
- `asmDir`: Assembly source output directory.
- `assetDir`: Extracted binary and graphics asset directory.
- `buildDir`: Build artifacts directory.

If `DryRun` is false, `os.MkdirAll` ensures these directories exist with `0755` permissions (`splitter/splitter.go:89-95`). A shared `segments.Context` struct is then instantiated to pass state, loggers, ROM references, symbols, and charmaps to individual segment processors (`splitter/splitter.go:98-109`).

**Sources:**
- `splitter/splitter.go:83-110`

---

## 5. Segment Processing Loop & Z80 Lookahead

The core work of the splitter happens in a linear iteration over `cfg.Segments` (`splitter/splitter.go:116-174`). Each segment undergoes range validation before processor lookup.

### Z80 Lookahead Optimization
When a segment type is identified as `z80`, the pipeline executes a lookahead loop over subsequent segments (`splitter/splitter.go:138-155`). If consecutive `bin` segments share the same `SubDir`, they are absorbed as embedded data chunks (`ctx.ExtraBins`), reducing fragmentation and simplifying audio driver disassembly emission.

```mermaid
graph TD
    Loop["Segment Loop"] --> CheckType{"seg.Type == z80?"}
    CheckType -- Yes --> Lookahead["Scan Subsequent Segments"]
    Lookahead --> MatchBin{"next.Type == bin & SubDir match?"}
    MatchBin -- Yes --> Absorb["Write Bin & Append to ExtraBins"]
    Absorb --> Advance["Increment Index i++"]
    MatchBin -- No --> Break["Break Lookahead"]
    CheckType -- No --> Lookup["segments.Lookup(seg.Type)"]
    Break --> Lookup
    Advance --> Lookup
    Lookup --> InvokeProc["Execute Processor Function fn(ctx)"]

    style Loop fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Segment iteration and Z80 lookahead mechanism.*

**Sources:**
- `splitter/splitter.go:111-174`

---

## 6. Output Generation: Ports, Variables, and Main Assembly Glue

Once all segments have been processed, the splitter finalizes the output workspace:

- **Hardware Registers (`ports.asm`):** If `HeaderOutput` is enabled, `s.writePorts` emits hardware port mappings for VDP, Z80, and I/O controllers into `asmDir/include/ports.asm` and prepends it to the include list (`splitter/splitter.go:179-186`).
- **RAM Variables (`variables.asm`):** Symbols falling into RAM address spaces are emitted into `variables.asm` and added to the include list (`splitter/splitter.go:187-194`).
- **Main Assembly Glue (`<basename>.asm`):** `s.writeMainASM` aggregates all generated include entries and ROM end points into a master assembly project file (`splitter/splitter.go:197-204`).
- **Reporting:** Final statistics—including matched label ratios (`s.labelHits / s.labelTotal`) and accumulated split hints—are printed to the console (`splitter/splitter.go:206-218`).

**Sources:**
- `splitter/splitter.go:178-220`

---

# Page: Configuration & Symbols

# Configuration & Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [types/addr.go](types/addr.go)
- [types/charmap.go](types/charmap.go)
- [types/config.go](types/config.go)
- [types/hex.go](types/hex.go)
- [types/label.go](types/label.go)
- [types/symbol.go](types/symbol.go)

</details>



## Purpose and Scope

This page documents the configuration, symbol management, character mapping, and numerical parsing subsystems implemented in the `types` package. These modules form the foundation of `sega2asm`, enabling the disassembler and splitter to parse YAML project specifications, load external symbol definitions and `.tbl` character maps, and resolve ROM addresses and hexadecimal integers during execution.

Sources: `types/config.go:1-126`(), `types/symbol.go:1-135`(), `types/charmap.go:1-93`(), `types/hex.go:1-38`(), `types/addr.go:1-21`(), `types/label.go:1-18`()

---

## YAML Configuration Schema & Loading

The splitter project configuration is defined via a YAML file. The `types` package provides structures to unmarshal this schema, apply sensible defaults, and normalize relative file paths against the configuration file's directory.

### Core Configuration Structures

The root structure is `Config`, which contains project metadata, global `ConfigOptions`, and a slice of `Segment` definitions [types/config.go:11-17]().

```go
type Config struct {
	Name     string          `yaml:"name"`
	SHA1     string          `yaml:"sha1"`
	Options  ConfigOptions   `yaml:"options"`
	Segments []Segment       `yaml:"segments"`
}
```

- **`ConfigOptions`**: Controls global settings such as `Platform` (defaulting to `"genesis"`), `Region` (defaulting to `"ntsc"`), output directories (`AsmPath`, `AssetPath`, `BuildPath`), and external file references (`SymbolsPath`, `CharmapPath`, `TargetPath`) [types/config.go:20-36]().
- **`Segment`**: Defines a contiguous address range (`Start`, `End`) within the ROM, processing `Type` (e.g., `code`, `gfx`, `bin`, `pcm`), `Compression`, bit-depth (`BPP`), `OutputPath`, and inline disassembly `Hints` [types/config.go:39-52]().
- **`Hint`**: Specifies inline overrides for specific ROM offsets, such as pointer tables, data blocks, or sub-labels [types/config.go:55-62]().
- **`HexInt`**: A custom `uint32` wrapper implementing `yaml.Unmarshaler` to transparently parse hexadecimal (`$XXXX`, `0xXXXX`) or decimal strings [types/config.go:64-65]().

### Configuration Loading Pipeline

Configuration loading is orchestrated by `LoadConfig(path string)` [types/config.go:68-126]():
1. Reads the YAML file from disk.
2. Unmarshals the contents into a `Config` instance.
3. Resolves relative paths (`TargetPath`, `SymbolsPath`, `CharmapPath`) against the configuration directory (`filepath.Dir(path)`).
4. Populates default options (`Platform = "genesis"`, `Region = "ntsc"`, `AsmPath = "asm"`, etc.) if left unspecified.
5. Sets default segment properties (e.g., `SampleRate = 7040` for PCM segments, `Compression = "none"`).

Sources: `types/config.go:11-144`()

```mermaid
graph TD
    A["LoadConfig(path string)"] --> B["os.ReadFile(path)"]
    B --> C["yaml.Unmarshal(data, &cfg)"]
    C --> D["Resolve Relative Paths"]
    D --> E["Apply Defaults & HexInt Unmarshal"]
    E --> F["Return *Config"]

    sub:Sources ["Sources: types/config.go:68-144"]
```

Sources: `types/config.go:68-144`()

---

## Symbol Table & Label Maps

Symbol management allows human-readable labels to be mapped to raw ROM addresses and vice versa.

### SymbolTable and Symbol Parsing

`SymbolTable` manages lookups in both directions (`ByAddr` and `ByName`) while preserving an ordered list of definitions (`Ordered`) [types/symbol.go:17-21]():

```go
type SymbolTable struct {
	ByAddr  map[uint32]string
	ByName  map[string]uint32
	Ordered []Symbol
}
```

`LoadSymbols(path string)` parses external symbol files, ignoring blank lines and comments (`//`, `;`, `#`) [types/symbol.go:38-71](). It supports several line formats via `parseSymbolLine` [types/symbol.go:73-110]():
- `labelname = $XXXXXX`
- `$XXXXXX labelname`
- `XXXXXX:labelname`
- `XXXXXX labelname`

Explicit entries loaded via `LoadSymbols` take precedence over automatically generated labels. The `Add(addr uint32, name string)` method inserts new symbols only if neither the address nor the name already exists [types/symbol.go:125-135]().

### Label Maps and Fallbacks

`LabelMap` is defined as a type alias for `map[Addr]string` [types/label.go:8](). When an address lacks an explicit symbol, `LookupOrHex` provides a standardized fallback label in the format `loc_%06X` [types/label.go:12-17]():

```go
func LookupOrHex(labels LabelMap, addr Addr) string {
	if name, ok := labels[addr]; ok {
		return name
	}
	return fmt.Sprintf("loc_%06X", addr)
}
```

Sources: `types/symbol.go:11-135`(), `types/label.go:8-18`()

```mermaid
graph TD
    A["LoadSymbols(path string)"] --> B["Scanner Loop over file"]
    B --> C["parseSymbolLine(line)"]
    C --> D["Store in ByAddr & ByName maps"]
    D --> E["SymbolTable struct"]
    
    F["LookupOrHex(labels, addr)"] --> G{"Exists in Map?"}
    G -- Yes --> H["Return Symbol Name"]
    G -- No --> I["Return loc_XXXXXX Fallback"]

    sub:Sources ["Sources: types/symbol.go:31-110, types/label.go:10-17"]
```

Sources: `types/symbol.go:31-110`(), `types/label.go:10-17`()

---

## Charmap & .tbl Parsing

Text and string assets in retro games often utilize custom byte encodings. `CharMap` implements standard THINGY and WindHex `.tbl` file parsing to translate ROM byte sequences into readable strings [types/charmap.go:11-16]().

### CharMap Implementation

The `CharMap` structure tracks entries and the maximum byte length (`maxLen`) of keys to optimize multi-byte lookups [types/charmap.go:13-16]():

```go
type CharMap struct {
	entries map[string]string
	maxLen  int
}
```

- **`LoadCharmap(path string)`**: Opens a `.tbl` file, strips comments (`/`, `;`), and parses `HEX=Character` lines into uppercase hex keys and string values [types/charmap.go:19-51]().
- **`Lookup(data []byte, pos int)`**: Scans downwards from `maxLen` to 1 byte, matching byte slices against loaded keys and returning the decoded string and number of consumed bytes [types/charmap.go:55-70]().
- **`DecodeString(data []byte, terminator byte)`**: Decodes a byte slice sequentially until a terminator byte (typically `0x00`) is encountered, substituting unrecognized bytes with `{$XX}` format [types/charmap.go:73-89]().

Sources: `types/charmap.go:13-92`()

---

## Address and Hex Helpers

The package supplies shared primitives for numerical representation and address range manipulation:

- **`ParseHex(s string)`**: Parses strings formatted as `$XXXX` (asm68k style), `0xXXXX` / `0XXXXX` (C-style), bare hex digits, or plain base-10 integers into a `uint32` [types/hex.go:9-38]().
- **`Addr`**: A semantic type alias for `uint32` representing a ROM address [types/addr.go:4-5]().
- **`AddrRange`**: Represents a contiguous address span `[Start, End)` with helper methods `Size()` and `Contains(addr Addr)` [types/addr.go:7-21]().

Sources: `types/hex.go:9-38`(), `types/addr.go:4-21`()

---

# Page: Shared Primitives (types package)

# Shared Primitives (types package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [types/bitreader.go](types/bitreader.go)
- [types/bytes.go](types/bytes.go)
- [types/compress.go](types/compress.go)
- [types/gfx.go](types/gfx.go)
- [types/hufftable.go](types/hufftable.go)
- [types/nibwriter.go](types/nibwriter.go)
- [types/processor.go](types/processor.go)
- [types/rom.go](types/rom.go)
- [types/winbuf.go](types/winbuf.go)

</details>



## Purpose and Scope

The `types` package serves as the core foundation for the `sega2asm` codebase. It provides fundamental data structures, low-level binary readers, bitstream parsers, compression/graphics subsystem interfaces, and the segment processor registry. These primitives are shared across the splitting pipeline, segment processors, disassemblers, and compression decoders.

Sources: `types/rom.go:1-112](), [types/processor.go:1-54](), [types/compress.go:1-125]()`

---

## ROM Management and Byte Utilities

The `ROM` structure [types/rom.go:31-37]() encapsulates a loaded Mega Drive binary, its parsed ROM header [types/rom.go:11-29](), and entry vector state. `LoadROM` [types/rom.go:39-57]() automatically inspects files for interleaved Super Magic Drive (`.smd`) headers (`0xAA5B` signature) [types/rom.go:59-61]() and de-interleaves them into a linear binary [types/rom.go:63-79]().

Byte utilities in `types/bytes.go` and reader methods on `ROM` provide safe, bounds-checked big-endian accessors (`Read8`, `Read16`, `Read32`, `ReadBEU16`, `ReadBEU32`) [types/rom.go:106-128](), [types/bytes.go:5-21]().

```mermaid
graph TD
    A["RawROMFile"] --> B["types.LoadROM"]
    B --> C{{"isSMD?"}}
    C -->|Yes| D["types.deSMD"]
    C -->|No| E["types.ROM"]
    D --> E
    E --> F["types.parseROMHeader"]
    F --> G["types.ROMHeader"]
```
Sources: `types/rom.go:39-104](), [types/bytes.go:5-21]()`

---

## Processor Registry and Execution Context

Segment processors register themselves with the global registry map via `Register` and are retrieved using `Lookup` [types/processor.go:13-20](). All processors conform to the `ProcessFunc` signature [types/processor.go:10-11]():

```go
type ProcessFunc func(ctx *Context) (*Result, error)
```

The `Context` struct [types/processor.go:37-54]() holds shared processing state—including the loaded `ROM`, current `Segment`, symbol tables (`SymbolTable`), charmaps (`CharMap`), and directory paths—while `Result` [types/processor.go:30-35]() captures emitted include files, binary flags, assembly hints, and label hit counters.

```mermaid
graph TD
    A["CLIOrchestrator"] --> B["types.Context"]
    B --> C["types.Lookup"]
    C --> D["types.ProcessFunc"]
    D --> E["types.Result"]
    E --> F["types.Include"]
```
Sources: `types/processor.go:10-76]()`

---

## Bitstream Readers

The `types` package implements multiple specialized bitstream readers to support diverse bit-packing schemes found in Mega Drive asset compression formats:

* `MSBBitReader`: MSB-first reader with byte-at-a-time refill [types/bitreader.go:14-19]().
* `LSBDescReader` & `MSBDescReader`: 8-bit descriptor-byte driven bit popters [types/bitreader.go:70-77](), [types/bitreader.go:117-124]().
* `MSBWordBitReader`: 16-bit big-endian word refill backed by a 32-bit shifting buffer [types/bitreader.go:167-172](), mirroring the M68K `ROL.L` instruction pattern common in Genesis decompression routines [types/bitreader.go:165-166](). It supports peeking, consumption, and push-back (`GiveBack`) [types/bitreader.go:194-218]().

Sources: `types/bitreader.go:14-232]()`

---

## Huffman Tables and Nibble Writer

For entropy-coded assets (such as Nemesis-compressed graphics), `types` supplies canonical Huffman table builders and nibble-packing utilities:

* `HuffTable256`: A 256-entry direct-mapped lookup table [types/hufftable.go:9-12]() built via canonical bit-counts (`BuildHuffTable256Canonical`) [types/hufftable.go:17-41]() or explicit pairs (`BuildHuffTable256Pairs`) [types/hufftable.go:46-62](), decoding codes up to 8 bits in length [types/hufftable.go:66-74]().
* `NibbleWriter`: Packs 4-bit nibbles MSB-first into 32-bit big-endian longwords [types/nibwriter.go:5-14](). It supports optional XOR delta-encoding accumulators (`xorMode`) utilized by tile decoders [types/nibwriter.go:14-22](), [types/nibwriter.go:77-90]().

Sources: `types/hufftable.go:4-74](), [types/nibwriter.go:5-97]()`

---

## Sliding Window Buffer

LZ-family decompressors rely on `WinBuf`, a sliding-window ring buffer [types/winbuf.go:3-9](). It allocates a power-of-two circular buffer with a bitmask index [types/winbuf.go:13-19](), providing efficient byte emission (`Emit`) [types/winbuf.go:22-26]() and back-reference copying (`CopyFrom`, `CopyDist`) [types/winbuf.go:29-46]().

Sources: `types/winbuf.go:3-47]()`

---

## Compression and Graphics Interfaces

The package defines high-level interfaces for compression algorithm registry and graphics rendering:

* **Compression**: `Algorithm` descriptors classify compression routines by `Family` (`FamilyLZ`, `FamilyHuffman`, `FamilyRLE`, etc.) [types/compress.go:9-22](), [types/compress.go:54-59](). Algorithms register themselves via `RegisterAlgorithm` [types/compress.go:68-77](), while `Detect` scans ROM binaries for known byte signatures (`CompressSig`) to automatically identify compression schemes [types/compress.go:111-190]().
* **Graphics**: `TileDecoder` abstracts bit-depth encoding (1, 2, 4, 8 bpp) [types/gfx.go:11-17](). `DumpTiles` converts raw planar tile data into decoded PNG images utilizing customizable `GfxOptions` (tiles per row, bit depth, color palettes, scaling) [types/gfx.go:33-93]().

```mermaid
graph TD
    A["RawCompressedBytes"] --> B["types.Detect"]
    B --> C["types.Match"]
    C --> D["types.Decompress"]
    E["RawTileBytes"] --> F["types.DumpTiles"]
    F --> G["types.TileDecoder"]
    G --> H["types.GfxOptions"]
```
Sources: `types/compress.go:9-190](), [types/gfx.go:11-93]()`

---

# Page: Segment Processors

# Segment Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segments/bin.go](segments/bin.go)
- [segments/header.go](segments/header.go)
- [segments/segments.go](segments/segments.go)

</details>



This page provides a high-level overview of how ROM segments are registered, configured, and dispatched in `sega2asm`. The segment processor subsystem is responsible for translating raw blocks of Mega Drive ROM data into structured assembly source files, binary assets, and decoded graphics or text resources.

For detailed technical implementations, refer to the child pages:
- [Header and Binary Segments](#3.1)
- [Code Segments (m68k / z80)](#3.2)
- [Graphics, PCM and Text Segments](#3.3)

---

## Overview of Segment Dispatch

The `segments` package implements per-type ROM segment processors [segments/segments.go:1-4] and acts as a thin wrapper around the shared registration registry in the `types` package [segments/segments.go:16-18]. Each segment processor registers its handler function during package initialization (`init()`) using a self-registration pattern [segments/segments.go:2-3].

Dispatch is driven by the central splitter pipeline, which iterates through the segments defined in a project's configuration file. For each segment, the engine invokes the registered `ProcessFunc` [segments/segments.go:10], passing a shared `Context` struct [segments/segments.go:11] that provides access to the ROM reader, symbol tables, output directories, and dry-run flags. The processor returns a `Result` struct [segments/segments.go:12] detailing generated include files [segments/segments.go:13], symbol updates, or binary flags.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Config["Config / YAML"] --> Runner["types.Context"]
    Runner --> Lookup["segments.Lookup(seg.Type)"]
    Lookup --> ProcFunc["types.ProcessFunc"]
    ProcFunc -->|Header| HeaderProc["segments.processHeader"]
    ProcFunc -->|Binary| BinProc["segments.processBin"]
    HeaderProc --> Res["types.Result"]
    BinProc --> Res
    
    classDef plain fill:#fff,stroke:#000,stroke-width:1px;
    class Config,Runner,Lookup,ProcFunc,HeaderProc,BinProc,Res plain;
```
*Figure 1: Segment Dispatch Flow from configuration parsing to processor execution.*

Sources: `segments/segments.go:1-19`, `segments/header.go:10-12`, `segments/bin.go:5-7`

---

## 3.1 Header and Binary Segments

The header segment processor (`processHeader`) handles the initialization vector table ($000000–$0000FF) and the Mega Drive ROM header ($000100–$0001FF) [segments/header.go:38, segments/header.go:72]. It generates structured assembly files such as `interrupts.asm` and `header.asm` complete with label resolutions and hardware vector names [segments/header.go:22-23, segments/header.go:44-67].

The binary segment processor (`processBin`) handles raw data dumps [segments/bin.go:9-21]. It ensures target asset directories exist and writes out raw ROM slices unaltered as `.bin` assets for later inclusion via `incbin` directives [segments/bin.go:10-20].

For deep technical details on vector table parsing, header field mapping, and binary extraction flags, see [Header and Binary Segments](#3.1).

Sources: `segments/header.go:1-103`, `segments/bin.go:1-22`

---

## 3.2 Code Segments (m68k / z80)

Code segments constitute the bulk of disassembled ROM content. They process Motorola 68000 and Z80 instruction streams, managing control flow, instruction decoding, jump table identification, and label resolution. 

Processors in this category utilize inline hints (`ptr_table`, `data_*`, `bin`, `skip`) to guide disassembly boundaries and segregate code from embedded data tables. The resulting assembly is emitted with proper label cross-referencing and integrated into the project's main glue files.

For comprehensive coverage of instruction stream decoding, hint handling, and label generation, see [Code Segments (m68k / z80)](#3.2).

Sources: `segments/segments.go:1-19`

---

## 3.3 Graphics, PCM and Text Segments

Graphics segments decode planar tile data (such as 4bpp Genesis tiles) using the `gfx` and `gfxcomp` subsystems, optionally decompressing compressed tile blocks and writing out human-editable PNG assets or raw tile files.

PCM segments extract digitized audio samples for sound driver integration, while text segments decode string data utilizing custom character map (`.tbl`) files.

For details on tile decoders, audio extraction, and charmap-based text decoding, see [Graphics, PCM and Text Segments](#3.3).

Sources: `segments/segments.go:1-19`

---

# Page: Header and Binary Segments

# Header and Binary Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segments/bin.go](segments/bin.go)
- [segments/header.go](segments/header.go)

</details>



This page documents section 3.1 of the `sega2asm` engine: the segment processors responsible for handling the Mega Drive ROM system structures (`processHeader`) and raw binary file dumping (`processBin`).

---

## 1. Purpose and Scope

The segment processor package (`segments`) implements handlers mapped to configuration segment types. Specifically, this page covers:
- **Header Segments (`header`)**: Parsing and emitting the Motorola 68000 Interrupt Vector Table ($000000–$0000FF) and the Mega Drive ROM Header fields ($000100–$0001FF) into formatted assembly source files (`interrupts.asm` and `header.asm`) [segments/header.go:38-97]().
- **Binary Segments (`bin`)**: Extracting raw byte blocks directly from the ROM image and persisting them as standalone binary asset files (`.bin`) for later inclusion via assembler directives (`incbin`) [segments/bin.go:9-21]().

---

## 2. Header Segment Processor (`processHeader`)

The `header` segment processor registers itself via an `init()` function [segments/header.go:10-12]() and executes `processHeader` [segments/header.go:14]() to decode the foundational system vectors and cart metadata required by any standard Mega Drive ROM project.

### Implementation Details

1. **Path Resolution**: Determines the output directory based on `seg.SubDir` or defaults to the lowercase string `header`, creating `interrupts.asm` inside that folder and `header.asm` via `ctx.SegPath(ctx.AsmDir, ".asm")` [segments/header.go:16-23]().
2. **Dry Run Support**: If `ctx.DryRun` is set, it bypasses file system writes and returns the expected include paths [segments/header.go:25-30]().
3. **Interrupt Vector Table Generation**: Reads 32 exception vectors (from address `$000000` through `$00007F`) and 32 user/hardware TRAP vectors (from `$000080` through `$0000FF`) using `ctx.ROM.Read32` [segments/header.go:60-67](). Labels are resolved against the project symbol table (`ctx.Syms`) or formatted as hexadecimal literals [segments/header.go:54-59]().
4. **ROM Header Fields Generation**: Extracts structured ROM metadata fields from `r.Header` (such as system name, copyright, domestic/overseas names, serial numbers, checksum, and region codes) and formats them into `dc.b` and `dc.w` assembly instructions [segments/header.go:78-94]().

### Data Flow Diagram: Header Processing

```mermaid
graph TD
    A["Start processHeader"] --> B{"ctx.DryRun?"}
    B -- Yes --> C["Return Result with Include paths"]
    B -- No --> D["MkdirAll segDir"]
    D --> E["Read 64 Vectors via ROM.Read32"]
    E --> F["Resolve vector targets using Syms"]
    F --> G["Write interrupts.asm"]
    G --> H["Read ROM.Header metadata struct"]
    H --> I["Write header.asm"]
    I --> J["Return Result with Includes list"]
```
*Sources: [segments/header.go:14-103]()*

---

## 3. Binary Segment Processor (`processBin`)

The `bin` segment processor registers the `"bin"` type [segments/bin.go:5-7]() and handles raw data extraction via `processBin` [segments/bin.go:9]().

### Implementation Details

1. **Asset Path Setup**: Computes the output destination filename using `ctx.SegPath(ctx.AssetDir, ".bin")` [segments/bin.go:10]().
2. **Dry Run Support**: Returns an early `Result` containing the target asset path, starting address, and segment name without touching disk [segments/bin.go:11-13]().
3. **Raw Extraction**: Ensures the parent directory exists (`ctx.EnsureDir`) [segments/bin.go:14-16]() and dumps the raw byte slice from `ctx.ROMData()` directly into the destination file via `os.WriteFile` with read-write permissions `0644` [segments/bin.go:17-20]().

### Data Flow Diagram: Binary Asset Dumping

```mermaid
graph TD
    A["Start processBin"] --> B{"ctx.DryRun?"}
    B -- Yes --> C["Return Result IsBinary=true (DryRun)"]
    B -- No --> D["ctx.EnsureDir outPath"]
    D --> E["Extract ctx.ROMData()"]
    E --> F["os.WriteFile outPath"]
    F --> G["Return Result IsBinary=true"]
```
*Sources: [segments/bin.go:9-21]()*

---

## 4. Summary of Output Artifacts

| Segment Type | Key Functions | Generated Files | Primary Role |
| :--- | :--- | :--- | :--- |
| `header` | `processHeader` [segments/header.go:14]() | `interrupts.asm`, `header.asm` | Emits 68K vector table and cartridge metadata. |
| `bin` | `processBin` [segments/bin.go:9]() | `*.bin` | Dumps raw binary chunks for `incbin` inclusion. |

*Sources: [segments/header.go:10-103](), [segments/bin.go:5-21]*

---

# Page: Code Segments (m68k / z80)

# Code Segments (m68k / z80)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segments/code.go](segments/code.go)
- [types/code/analyse.go](types/code/analyse.go)
- [types/code/hints.go](types/code/hints.go)

</details>



This page details the implementation of the code segment processor within `segments/code.go`, along with hint management (`types/code/hints.go`) and control flow analysis (`types/code/analyse.go`). These components handle the disassembly output for Motorola 68000 (m68k) and Zilog Z80 (z80) architectures, resolve symbol labels, process data hints, and emit valid assembler source files.

---

## 1. Code Segment Registration and Dispatch

The segment package registers processor functions for both CPU architectures upon initialization [segments/code.go:15-18](). 

### M68K Processing (`processM68K`)
The `processM68K` function manages the full disassembly and assembly generation lifecycle for a Motorola 68000 code segment [segments/code.go:20-152]().
1. **Directory Setup & Dry-Run:** Resolves the output path using `ctx.SegPath(ctx.AsmDir, ".asm")`. If `ctx.DryRun` is active, it returns early with include paths [segments/code.go:21-24](). Otherwise, it ensures the target directory exists [segments/code.go:25-28]().
2. **Disassembly Initialization:** Retrieves segment boundaries (`start`, `end`), ROM byte slices, and symbol tables [segments/code.go:30-34](). Hints are mapped via `code.BuildHintsMap(seg.Hints)` [segments/code.go:36](), and the block is disassembled via `m68k.DisassembleBlock` [segments/code.go:37]().
3. **VDP Annotation & Branch Collection:** Resolves the VDP control port symbol (defaulting to `0xC00004` or its hardware port name) and initializes a `code.VDPAnnotator` [segments/code.go:40-46](). It iterates through disassembly results to collect valid internal branch targets (`res.Target`) [segments/code.go:48-54]().
4. **Assembly Emission Loop:** Iterates through disassembled instructions and interleaved hints, flushing hints in offset order, emitting labels (`syms.Label`, `EntryPoint`, segment names, or `loc_%06X`), and appending instruction texts or VDP annotations [segments/code.go:86-138]().

### Z80 Processing (`processZ80`)
The `processZ80` function processes Zilog Z80 sound driver or co-processor segments [segments/code.go:154-206]().
1. **Disassembly:** Pulls the Z80 origin address (`ctx.Seg.Z80Org`) and calls `z80.DisassembleBlock` [segments/code.go:167-168]().
2. **Emission:** Writes the `org` directive, matches symbol labels against addresses, writes instruction text, and appends any `ExtraBins` linked to the segment [segments/code.go:170-200]().

Diagram: M68K Processing and Flow Dispatch
```mermaid
graph TD
    A["processM68K"] --> B["code.BuildHintsMap"]
    A --> C["m68k.DisassembleBlock"]
    A --> D["code.NewVDPAnnotator"]
    C --> E["Branch Target Collection"]
    B --> F["Hint & Instruction Interleaving Loop"]
    E --> F
    D --> F
    F --> G["os.WriteFile (.asm output)"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[segments/code.go:20-206]()`

---

## 2. Hint Handling and Directive Emission (`types/code/hints.go`)

Hints allow developers to override raw disassembly by forcing specific byte ranges to be interpreted as data structures, pointers, VDP command streams, or binary blobs.

### Hint Map Construction
`BuildHintsMap` converts a slice of `types.Hint` configuration structures into an offset-keyed map for $O(1)$ lookup during code emission [types/code/hints.go:12-19]().

### Directive Emission (`EmitHint`)
`EmitHint` writes specific assembler directives depending on the hint type configuration [types/code/hints.go:22-126]():
* `data_byte`, `data_word`, `data_long`: Emits `dc.b`, `dc.w`, or `dc.l` directives with hexadecimal formatting [types/code/hints.go:36-49]().
* `ptr_table`: Decodes 32-bit absolute pointers and resolves them to known symbol labels or hex addresses [types/code/hints.go:50-58]().
* `vdp_regs`, `vdp_cmds`: Formats VDP register and command words/longs with descriptive inline comments via `vdpWordComment` and `vdpLongComment` [types/code/hints.go:59-78]().
* `ptr_table_rel`: Decodes 16-bit relative table offsets against a base address (`hint.Base`), emitting label subtraction expressions (`dc.w target-base`) [types/code/hints.go:79-97]().
* `bin`: Dumps raw binary blobs to disk and emits an `incbin` directive [types/code/hints.go:98-113]().
* `text`: Decodes strings using a character map (`types.CharMap`) or falls back to sanitized ASCII [types/code/hints.go:114-120]().
* `skip`: Emits an `even` alignment/padding directive [types/code/hints.go:121-122]().

Diagram: Hint Emission Pipeline
```mermaid
graph TD
    A["EmitHint"] --> B{"hint.Type"}
    B -->|data_byte/word/long| C["dc.b / dc.w / dc.l"]
    B -->|ptr_table| D["Resolve Symbol / dc.l"]
    B -->|vdp_regs/cmds| E["Format with VDP Comments"]
    B -->|ptr_table_rel| F["Relative Label Math (dc.w target-base)"]
    B -->|bin| G["Write Binary Blob & incbin"]
    B -->|text| H["Decode via CharMap / ASCII"]
    B -->|skip| I["even directive"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[types/code/hints.go:12-126]()`

---

## 3. Control Flow Analysis and Split Suggestions (`types/code/analyse.go`)

To assist configuration authors in partitioning raw binary ranges into logical subroutines and segments, `SuggestM68KSplits` analyzes control flow patterns across disassembled instructions [types/code/analyse.go:17-19]().

### Analysis Logic
1. **Flow Tracking:** Iterates through `m68k.Result` items, tallying `FlowCall` destination frequencies (`callCount`) and noting instructions appearing immediately after flow terminators (`FlowReturn`, `FlowJump`, `FlowHalt`) [types/code/analyse.go:29-46]().
2. **Mid-Function Termination Checks:** Scans backwards from the end of the segment to verify if the final code instruction terminates properly. If a segment ends mid-function (without an `rts`, `jmp`, or `halt`), it flags a boundary warning and attempts to scan forward in the ROM data for the next RTS instruction (`0x4E75` or `0x4E73`) to suggest an extended segment boundary [types/code/analyse.go:48-82]().
3. **Boundary Generation:** Consolidates multi-reference JSR targets and post-terminator entry points into sorted split boundaries, formatting YAML-ready segment declarations [types/code/analyse.go:85-165]().

Diagram: Flow Analysis and Split Recommendation
```mermaid
graph TD
    A["SuggestM68KSplits"] --> B["Scan m68k.Result Flow Types"]
    B --> C["Count JSR Targets & Terminators"]
    B --> D["Check Segment End Boundary Health"]
    C --> E["Identify Split Candidates"]
    D --> F["Generate Boundary Warnings & Fixes"]
    E --> G["Output YAML Split Suggestions"]
    F --> G

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[types/code/analyse.go:17-166]()`

---

# Page: Graphics, PCM and Text Segments

# Graphics, PCM and Text Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segments/gfx.go](segments/gfx.go)
- [segments/pcm.go](segments/pcm.go)
- [segments/text.go](segments/text.go)
- [types/audio/audio.go](types/audio/audio.go)

</details>



## Purpose and Scope

Section 3.3 covers the implementation and data flow of specialized non-code data segment processors within `sega2asm`. These processors—located in the `segments` package—handle graphics assets (`gfx` and `gfxcomp`), PCM audio samples (`pcm`), and raw text strings (`text`). They ingest raw byte slices from the ROM image (`Context.ROMData()`) and transform them into human-editable source assets (PNG images, WAV audio files, and decoded text files) while preserving the original binary payload for assembler inclusion via `incbin`.

Sources: `segments/gfx.go:1-57`(), `segments/pcm.go:1-38`(), `segments/text.go:1-37`()

---

## Graphics Segments (`gfx` and `gfxcomp`)

Graphics segments represent VDP tile data stored in the Mega Drive ROM. The `segments` package registers two variants: `"gfx"` (uncompressed planar tile data) and `"gfxcomp"` (compressed planar tile data requiring prior decompression) [segments/gfx.go:11-14]().

### Implementation and Data Flow

The core processing logic resides in `processGFX(ctx *Context, compressed bool)` defined in `segments/gfx.go` [segments/gfx.go:16](). 

1. **Path Resolution & Dry Run**: Determines output paths for the binary asset (`.bin`) and reference PNG (`.png`) via `ctx.SegPath()` [segments/gfx.go:17-18](). If `ctx.DryRun` is active, it returns a stub `Result` without performing file I/O [segments/gfx.go:19-21]().
2. **Binary Extraction**: Ensures the target directory exists and writes the raw ROM segment data to a `.bin` file, ensuring complete binary round-tripping for the assembler [segments/gfx.go:22-31]().
3. **Decompression (Conditional)**: If `compressed` is true, it calls `types.Decompress(ctx.Seg.Compression, rawData)` [segments/gfx.go:35-36](). Upon success, the decompressed payload is saved to a `.decompressed.bin` auxiliary file for analysis [segments/gfx.go:41-44]().
4. **PNG Rendering**: Renders the tile data into a visual reference PNG using `types.DumpTiles(gfxData, pngPath, opts)` [segments/gfx.go:48]() with default options (`TilesPerRow: 16`, `Scale: 2`, and `BPP: ctx.Seg.BPP`) [segments/gfx.go:47]().

```mermaid
graph TD
    Start([processGFX Entry]) --> CheckDry{ctx.DryRun?}
    CheckDry -->|Yes| ReturnStub[Return Result Stub]
    CheckDry -->|No| WriteBin[os.WriteFile .bin]
    WriteBin --> CheckComp{compressed?}
    CheckComp -->|Yes| Decompress[types.Decompress]
    Decompress --> WriteDec[.decompressed.bin Output]
    CheckComp -->|No| RenderTiles[types.DumpTiles]
    WriteDec --> RenderTiles
    RenderTiles --> ReturnRes[Return Result Incbin]
```
Sources: `segments/gfx.go:1-57`()

---

## PCM Audio Segments (`pcm`)

PCM audio segments extract raw pulse-code modulation audio data from the ROM, converting them into standard `.wav` files for review while preserving the original binary stream.

### Implementation and Data Flow

Audio segment handling is implemented in `processPCM(ctx *Context)` within `segments/pcm.go` [segments/pcm.go:13](), leveraging helper functions from the `types/audio` package (`types/audio/audio.go`) [types/audio/audio.go:1-56]().

1. **Binary Dump**: Writes the raw ROM byte slice to a `.bin` asset path [segments/pcm.go:19-26]().
2. **WAV Conversion**: Normalizes the sample rate via `audio.NormalizeSampleRate(rate)` (falling back to `DefaultSampleRate` = 7040 Hz if unspecified) [segments/pcm.go:28](), [types/audio/audio.go:31-40]().
3. **RIFF Header Generation**: `audio.WritePCMAsWAV()` creates a standard 44-byte RIFF WAV header for 8-bit unsigned mono PCM using `audio.WriteWAVHeader()` and appends the raw sample buffer [types/audio/audio.go:10-29](), [types/audio/audio.go:42-56]().

```mermaid
graph TD
    PCMStart([processPCM Entry]) --> WriteBin[os.WriteFile .bin]
    WriteBin --> NormRate[audio.NormalizeSampleRate]
    NormRate --> CreateWAV[os.Create .wav File]
    CreateWAV --> WriteHeader[audio.WriteWAVHeader 44-byte RIFF]
    WriteHeader --> WriteData[Append Raw PCM Bytes]
    WriteData --> PCMEnd([Return Result])
```
Sources: `segments/pcm.go:1-38`(), `types/audio/audio.go:1-57`()

---

## Text Segments (`text`)

Text segments extract string data from the ROM, decoding byte streams into readable text files using custom character mappings (`.tbl` charmaps) or standard ASCII fallback rules [segments/text.go:1-36]().

### Implementation and Data Flow

Text segment decoding is managed by `processText(ctx *Context)` in `segments/text.go` [segments/text.go:12]().

1. **Path & Dry Run Check**: Resolves the target `.txt` output path, bypassing file generation if `ctx.DryRun` is set [segments/text.go:13-16]().
2. **Charmap Decoding**: Inspects `ctx.Charmap`. If non-empty, it decodes the ROM byte slice using `ctx.Charmap.DecodeString(data, 0x00)` [segments/text.go:23-24]().
3. **ASCII Fallback**: If no charmap is associated with the context, it applies `strings.Map` to filter printable ASCII characters within the range `0x20` to `0x7F`, replacing unprintable bytes with `'.'` [segments/text.go:25-32]().
4. **File Emission**: Writes the decoded string output to the `.txt` asset path [segments/text.go:33-35]().

```mermaid
graph TD
    TextStart([processText Entry]) --> CheckCharmap{ctx.Charmap.Empty?}
    CheckCharmap -->|No| DecodeCharmap[ctx.Charmap.DecodeString]
    CheckCharmap -->|Yes| FallbackASCII[strings.Map Printable ASCII]
    DecodeCharmap --> WriteTxt[os.WriteFile .txt]
    FallbackASCII --> WriteTxt
    WriteTxt --> TextEnd([Return Result Include])
```
Sources: `segments/text.go:1-37`()

---

## System-to-Code Architecture Bridge

The following diagram maps the high-level data segment categories to their concrete implementation modules and execution functions across the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        GFX["Graphics Processing"]
        PCM["Audio Processing"]
        TXT["Text Decoding"]
    end

    subgraph "CodeEntitySpace"
        GGo["segments/gfx.go:processGFX"]
        GTypes["types/gfx.go:DumpTiles"]
        PGo["segments/pcm.go:processPCM"]
        PAudio["types/audio/audio.go:WritePCMAsWAV"]
        TGo["segments/text.go:processText"]
        TCharmap["types/charmap.go:DecodeString"]
    end

    GFX --> GGo
    GGo --> GTypes
    PCM --> PGo
    PGo --> PAudio
    TXT --> TGo
    TGo --> TCharmap
```
Sources: `segments/gfx.go:1-57`(), `segments/pcm.go:1-38`(), `segments/text.go:1-37`(), `types/audio/audio.go:1-57`()

---

# Page: Disassemblers

# Disassemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disasm/disasm.go](disasm/disasm.go)
- [disasm/m68k/m68k.go](disasm/m68k/m68k.go)
- [disasm/z80/z80.go](disasm/z80/z80.go)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope

The `disasm` package and its sub-packages provide CPU disassembler backends and shared state-tracking primitives for the `sega2asm` codebase. The architecture decouples stream navigation from instruction decoding, allowing both Motorola 68000 and Zilog Z80 processors to share a common base cursor abstraction while emitting syntax-compatible assembly outputs for external assemblers.

This is a parent page providing a high-level overview of the disassembler subsystems. For detailed technical specifics, refer to the child pages:
- [M68000 Disassembler](#4.1)
- [Z80 Disassembler & Shared Core](#4.2)
- [Code Analysis & VDP Decoding](#4.3)

---

## Shared Core Infrastructure (`disasm`)

The foundation of all disassembly passes in `sega2asm` resides in `disasm/disasm.go`, which defines the stream navigation state and baseline formatting structures [disasm/disasm.go:1-29](). 

- **`disasm.Cursor`**: Manages byte stream traversal over raw ROM segments. It encapsulates the binary data slice, a memory base address (`Base`), a symbol table (`Labels`), and the current byte offset (`Pos`) [disasm/disasm.go:15-23](). Helpers like `PC()` and `Remaining()` calculate current execution addresses and check buffer bounds [disasm/disasm.go:25-29]().
- **`disasm.BaseResult`**: Provides standard fields common to any CPU instruction result, including the instruction's virtual address (`Addr`), raw byte slice (`Bytes`), text representation (`Text`), and validity flag (`IsValid`) [disasm/disasm.go:6-13]().

```mermaid
title "Disassembler Core and CPU Backends Architecture"
graph TD
    A["disasm.Cursor"] -->|Embeds| B["m68k.Disassembler"]
    A -->|Embeds| C["z80.Disassembler"]
    D["disasm.BaseResult"] -->|Embeds| E["m68k.Result"]
    D -->|Alias| F["z80.Result"]
    
    subgraph "Shared Core"
        A
        D
    end
    
    subgraph "M68000 Backend"
        B
        E
    end
    
    subgraph "Z80 Backend"
        C
        F
    end
```

Sources: [disasm/disasm.go:1-29]()

---

## Motorola 68000 Disassembler

The Motorola 68000 disassembler parses M68K instruction opcodes and Effective Addresses (EAs) to produce assembly code compatible with Clownacy's `clownassembler` (`asm68k` clone) [disasm/m68k/m68k.go:1-12](). 

The backend tracks control-flow characteristics (`FlowKind`) such as subroutine calls (`FlowCall`), unconditional jumps (`FlowJump`), conditional branches (`FlowBranch`), and returns (`FlowReturn`) [disasm/m68k/m68k.go:18-29](). It also automatically pre-loads Sega Genesis hardware port registers into its symbol map during initialization [disasm/m68k/m68k.go:45-56]().

For detailed coverage of instruction decoding, effective address calculation, jump table detection, and hardware port labeling, see [M68000 Disassembler](#4.1).

```mermaid
title "M68000 Disassembler Processing Flow"
graph LR
    G["types.LabelMap"] -->|Merged with HW Ports| H["m68k.New()"]
    H --> I["m68k.Disassembler"]
    I -->|Next()| J["m68k.Result"]
    J -->|FlowKind & Target| K["Control-Flow Analysis"]
```

Sources: [disasm/m68k/m68k.go:1-56]()

---

## Zilog Z80 Disassembler

The Z80 backend disassembles sound driver and secondary processor code typically executed by the Genesis sound CPU [disasm/z80/z80.go:1-19](). It embeds `disasm.Cursor` to handle stream tracking and uses `disasm.BaseResult` directly for instruction results [disasm/z80/z80.go:13-19](). 

Unrecognized opcodes fallback to raw byte definitions (`defb`), while standard control flow instructions resolve jump and branch destinations against the shared label map [disasm/z80/z80.go:29-47]().

For detailed opcodes decoding tables, prefix handling (`CB`, `DD`, `ED`, `FD`), and integration dependencies, see [Z80 Disassembler & Shared Core](#4.2).

Sources: [disasm/z80/z80.go:1-27](), [go.mod:1-12]()

---

## Code Analysis and VDP Decoding

Beyond direct instruction-by-instruction translation, the disassembly engine performs high-level structural analysis over code segments. This includes detecting pointer tables, data blocks, skipped regions, and parsing VDP (Video Display Processor) register commands [4.3]().

For information on flow graph construction, inline hint handling, and VDP command interpreters, see [Code Analysis & VDP Decoding](#4.3).

---

# Page: M68000 Disassembler

# M68000 Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disasm/m68k/m68k.go](disasm/m68k/m68k.go)

</details>



## Purpose and Scope
The `m68k` package (`disasm/m68k`) implements a Motorola 68000 disassembler designed to output assembly syntax compatible with Clownacy's `clownassembler` (`clown68000`) [disasm/m68k/m68k.go:1-4](). It handles instruction decoding, effective address (EA) resolution, control-flow classification (`FlowKind`), and pre-loads Genesis hardware register names into the symbol table.

Sources: `disasm/m68k/m68k.go:1-12`

---

## Core Architecture and Structs

The disassembler state is centered around the `Disassembler` struct, which embeds the generic `disasm.Cursor` from the shared disassembler framework [disasm/m68k/m68k.go:37-42](). 

```mermaid
classDiagram
    direction TB
    class Cursor {
        +[]byte Data
        +uint32 Base
        +int Pos
        +LabelMap Labels
        +PC() uint32
    }
    class Disassembler {
        +FlowKind lastFlow
        +uint32 lastTarget
        +New(data []byte, baseAddr uint32, labels types.LabelMap) *Disassembler
        +Next() Result
        -decode() (string, bool)
    }
    class Result {
        +BaseResult BaseResult
        +FlowKind Flow
        +uint32 Target
    }
    class BaseResult {
        +uint32 Addr
        +[]byte Bytes
        +string Text
        +bool IsValid
    }
    Cursor <|-- Disassembler : embeds
    BaseResult <|-- Result : embeds
    Disassembler --> Result : produces
```
*Figure 1: Class hierarchy and relationships within the `m68k` package.*

Sources: `disasm/m68k/m68k.go:30-56`

---

## The Disassembly Lifecycle and `Next()`

The primary entry point for advancing through a ROM block is `Disassembler.Next()`, which inspects the instruction stream at the current cursor position, decodes the opcode, manages instruction byte lengths, and falls back to raw data (`dc.w`) if decoding fails [disasm/m68k/m68k.go:58-91]().

```mermaid
sequenceDiagram
    participant User
    participant Disassembler as Disassembler
    participant Decoder as decode()
    participant Result as Result

    User->>Disassembler: Next()
    alt Pos + 2 > len(Data)
        Disassembler-->>User: Result(IsValid: false)
    else Sufficient Data
        Disassembler->>Decoder: decode()
        Decoder-->>Disassembler: text, ok
        alt not ok (Invalid Opcode)
            Disassembler->>Disassembler: Read BE U16 as dc.w
        end
        Disassembler->>Result: Construct Result{Addr, Bytes, Text, Flow, Target}
        Result-->>User: Return Result
    end
```
*Figure 2: Execution flow of `Disassembler.Next()`.*

Sources: `disasm/m68k/m68k.go:58-91`

---

## Control-Flow Tracking (`FlowKind`)

To facilitate code analysis, splitters, and cross-reference generation, instructions are categorized by their control-flow behavior via the `FlowKind` enumeration [disasm/m68k/m68k.go:18-28]().

| `FlowKind` Constant | Associated Instructions | Behavior Description |
| :--- | :--- | :--- |
| `FlowNone` | Standard ops (`move`, `add`, etc.) | Sequential execution continues to the next instruction. |
| `FlowCall` | `jsr`, `bsr` | Subroutine invocation. |
| `FlowReturn` | `rts`, `rte`, `rtr` | Return from subroutine/exception. |
| `FlowJump` | `jmp`, `bra` | Unconditional transfer of control (no return link). |
| `FlowBranch` | Conditional branches (`bne`, `beq`, `bcc`, etc.) | Conditional control transfer. |
| `FlowHalt` | `illegal`, `stop` | Processor execution halts or traps. |

Each decoded `Result` exposes `Flow` (`FlowKind`) and `Target` (`uint32` address if statically resolvable, otherwise `0`) [disasm/m68k/m68k.go:30-35]().

Sources: `disasm/m68k/m68k.go:18-35`

---

## Effective Address Decoding and Genesis Hardware Port Mapping

The disassembler constructor `New()` accepts raw ROM data, a base address, and user-supplied labels [disasm/m68k/m68k.go:44-56](). It initializes the internal label map by merging built-in Genesis hardware ports (`genesisHWPorts`) with user overrides [disasm/m68k/m68k.go:47-54]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        HW["Genesis Hardware Registers"]
        UserSym["User Symbol Table"]
    end

    subgraph CodeSpace["Code Entity Space"]
        HP["genesisHWPorts map"]
        L["labels parameter"]
        M["New(data, baseAddr, labels)"]
        C["Disassembler struct"]
        EA["decodeEA()"]
    end

    HW --> HP
    UserSym --> L
    HP --> M
    L --> M
    M --> C
    C --> EA
```
*Fixture 3: Mapping hardware ports and symbols into the disassembler instance.*

When operands are decoded via methods like `decodeEA()`, memory addresses matching known Genesis hardware ports are automatically substituted with their symbolic names (e.g., `$C00000` mapped to `vdp_data`), ensuring readable assembly output.

Sources: `disasm/m68k/m68k.go:44-56`

---

# Page: Z80 Disassembler & Shared Core

# Z80 Disassembler & Shared Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disasm/disasm.go](disasm/disasm.go)
- [disasm/z80/z80.go](disasm/z80/z80.go)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



## Purpose and Scope
This page details the implementation of the Z80 disassembler subsystem (`disasm/z80`) and the shared low-level cursor and result abstractions (`disasm`) used across CPU backends in `sega2asm`. On the Sega Mega Drive / Genesis, the Z80 processor is primarily responsible for running sound drivers (such as the Z80/YM2612 sound engine code). This page also documents the project's Go module dependencies defined in `go.mod`.

Sources: [disasm/z80/z80.go:1-4](), [disasm/disasm.go:1-5](), [go.mod:1-12]()

---

## 1. Shared Disassembly Infrastructure (`disasm` Package)

The `disasm` package provides foundational primitives inherited by all CPU-specific disassemblers (such as M68000 and Z80). It separates binary traversal state from formatting results.

- **`disasm.BaseResult`**: Holds common instruction formatting metadata including the starting address (`Addr`), consumed raw bytes (`Bytes`), generated assembly text (`Text`), and a boolean indicating whether decoding succeeded (`IsValid`) [disasm/disasm.go:6-13]().
- **`disasm.Cursor`**: Tracks read state across a binary blob. It stores the underlying slice (`Data`), the base memory offset (`Base`), the symbol mapping table (`Labels`), and the byte offset cursor (`Pos`) [disasm/disasm.go:15-23]().
- **Cursor Methods**: 
  - `PC()`: Computes the current absolute memory address (`Base + Pos`) [disasm/disasm.go:25-26]().
  - `Remaining()`: Computes unread bytes remaining in the buffer (`len(Data) - Pos`) [disasm/disasm.go:28-29]().

```mermaid
graph TD
    A["“Disassembly Driver”"] --> B["“disasm.Cursor”"]
    B --> C["“PC() uint32”"]
    B --> D["“Remaining() int”"]
    E["“CPU Backend”"] -->|“Embeds”| B
    E -->|“Returns”| F["“disasm.BaseResult”"]

    subgraph "disasm/disasm.go"
        B
        C
        D
        F
    end
```
*Diagram 1: Shared Core Disassembly Primitives*

Sources: [disasm/disasm.go:1-29]()

---

## 2. Z80 Opcode Decoding & Sound Driver Support (`disasm/z80`)

The `disasm/z80` package implements a full Z80 instruction decoder tailored for Sega sound driver binaries.

### Core Structures & Constructors
- **`z80.Result`**: Type alias pointing directly to `disasm.BaseResult` [disasm/z80/z80.go:13-14]().
- **`z80.Disassembler`**: Embeds `disasm.Cursor` to inherit stream positioning and label lookup capabilities [disasm/z80/z80.go:16-19]().
- **`z80.New()`**: Instantiates a new disassembler with provided binary data, base load address, and an initialized `types.LabelMap` (allocating a fresh map if `nil`) [disasm/z80/z80.go:21-27]().

### Decoding Lifecycle (`Next` and helpers)
The `Next()` method advances the cursor, attempts to decode a single instruction via `decode()`, and returns a structured `Result` [disasm/z80/z80.go:29-47](). If decoding fails (`ok == false`), it falls back to a raw byte emission (`defb`) [disasm/z80/z80.go:37-40]().

Helper stream readers extract operands:
- `rb()`: Reads a single byte and increments position [disasm/z80/z80.go:49-56]().
- `rw()`: Reads a 16-bit little-endian word [disasm/z80/z80.go:58-62]().
- `rel()`: Reads a relative branch offset (`int8`) and resolves it to an absolute address [disasm/z80/z80.go:64-67]().
- `label(addr)`: Resolves an address to an existing symbol name from `Labels` or formats it as a hex string (`$%04X`) [disasm/z80/z80.go:69-74]().

```mermaid
graph TD
    A["“z80.Disassembler.Next()”"] --> B{{"“d.Pos >= len(d.Data)?”"}}
    B -- "Yes" --> C["“Return Invalid Result”"]
    B -- "No" --> D["“z80.Disassembler.decode()”"]
    D --> E{{"“Valid Opcode?”"}}
    E -- "Yes" --> F["“Construct Result with Bytes & Text”"]
    E -- "No" --> G["“Fallback: defb format”"]
    F --> H["“Return Result”"]
    G --> H

    subgraph "disasm/z80/z80.go"
        A
        B
        D
        F
        G
    end
```
*Diagram 2: Z80 Instruction Decoding Pipeline*

Sources: [disasm/z80/z80.go:1-185]()

---

## 3. Go Module Dependencies (`go.mod`)

The project uses Go modules (`go 1.21`) for dependency management [go.mod:1-3](). The core runtime requirements and indirect tool dependencies are listed below.

| Dependency | Purpose | Type |
| :--- | :--- | :--- |
| `gopkg.in/yaml.v3` | YAML project configuration parser | Direct (`go.mod:5`) |
| `github.com/spf13/cobra` | CLI command and flag framework | Indirect (`go.mod:9`) |
| `github.com/spf13/pflag` | POSIX/GNU-standard command-line flags | Indirect (`go.mod:10`) |
| `github.com/inconshreveable/mousetrap` | Windows CLI execution helper for Cobra | Indirect (`go.mod:8`) |

Sources: [go.mod:1-12]()

---

# Page: Code Analysis & VDP Decoding

# Code Analysis & VDP Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [types/code/analyse.go](types/code/analyse.go)
- [types/code/hints.go](types/code/hints.go)
- [types/code/vdp.go](types/code/vdp.go)

</details>



The `types/code` package provides high-level code analysis routines, inline data hint rendering, and Sega Mega Drive/Genesis Video Display Processor (VDP) command and register annotation helpers. It bridges the gap between raw disassembly instruction streams and structured, human-readable assembly output by performing control-flow analysis, translating byte arrays via rich type hints, and decoding hardware-specific VDP configurations.

---

## 1. Control-Flow Analysis & Split Suggestions

The analysis engine evaluates a sequence of M68000 disassembly results to identify control-flow patterns, detect truncated function boundaries, and automatically suggest segment splits based on jump/call targets and block terminators [types/code/analyse.go:17-166]().

### Flow Tracking and Boundary Detection

The function `SuggestM68KSplits` iterates through disassembly results (`m68k.Result`) to build execution statistics [types/code/analyse.go:19-46]():
* **`m68k.FlowCall`**: Tracks target addresses of `jsr` instructions to identify subroutines and calculate call counts (`callCount`) [types/code/analyse.go:35-40]().
* **`m68k.FlowReturn` / `m68k.FlowJump` / `m68k.FlowHalt`**: Marks instruction blocks that terminate control flow, setting a `prevTerminator` flag to locate code residing immediately after block terminators (`afterTerminator`) [types/code/analyse.go:41-45]().

If a segment terminates without a valid return, jump, or halt instruction (indicating that the segment ends mid-function), the analyzer issues a warning and scans the ROM forward to locate the next `rts` ($4E75$) or `rte` ($4E73$) instruction, offering an updated segment boundary configuration [types/code/analyse.go:48-82]().

```mermaid
graph TD
    A["ROM Data & M68K Results"] --> B["SuggestM68KSplits"]
    B --> C["Scan Flow Kinds (FlowCall, FlowJump, FlowReturn)"]
    C --> D["Detect Mid-Function Endings"]
    D --> E["Aggregate callCount & afterTerminator Maps"]
    E --> F["Generate YAML Split Suggestions"]
    
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [types/code/analyse.go:19-166]()*

---

## 2. Inline Hint Handling & Assembly Emission

When disassembling binary data segments or raw data blocks within code sections, explicit or inferred hints dictate how bytes are converted into assembler directives (`dc.*`, `incbin`, etc.).

### Hint Map Construction and Emission

`BuildHintsMap` indexes a slice of `types.Hint` structures by their byte offsets for $O(1)$ lookup [types/code/hints.go:13-19](). `EmitHint` consumes these hints and writes formatted assembly lines to a `strings.Builder` [types/code/hints.go:22-126]().

The following hint types are supported:
* **`data_byte` / `data_word` / `data_long`**: Emits raw numeric data using `dc.b`, `dc.w`, or `dc.l` directives [types/code/hints.go:36-49]().
* **`ptr_table`**: Parses 32-bit absolute addresses and resolves them against the symbol table, falling back to hexadecimal formatting if no symbol matches [types/code/hints.go:50-58]().
* **`vdp_regs` / `vdp_cmds`**: Emits VDP configuration words/longwords appended with descriptive comments generated by VDP decoders [types/code/hints.go:59-78]().
* **`ptr_table_rel`**: Decodes 16-bit relative offset pointer tables against a reference base address (`hint.Base`), calculating target labels dynamically [types/code/hints.go:79-97]().
* **`bin`**: Dumps the raw byte slice into an external binary file within the asset output directory and emits an `incbin` directive [types/code/hints.go:98-113]().
* **`text`**: Decodes character strings using an assigned character map (`types.CharMap`) or falls back to sanitized ASCII [types/code/hints.go:114-120]().
* **`skip`**: Inserts padding directives like `even` [types/code/hints.go:121-123]().

```mermaid
graph TD
    A["types.Hint List"] --> B["BuildHintsMap"]
    B --> C["EmitHint Dispatcher"]
    C --> D["Data Directives: data_byte, data_word, data_long"]
    C --> E["Pointers: ptr_table, ptr_table_rel"]
    C --> F["Hardware Config: vdp_regs, vdp_cmds"]
    C --> G["Assets & Text: bin, text, skip"]

    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [types/code/hints.go:13-126]()*

---

## 3. VDP Register and Command Decoding Helpers

To make VDP configuration code readable, the `types/code` package includes pattern matchers and commentary generators that annotate VDP control port operations (`$C00004`) [types/code/vdp.go:11-232]().

### VDP Annotator and Comment Generators

`NewVDPAnnotator` constructs regular expressions targeting `move.w` and `move.l` instructions interacting with the VDP control port or a user-defined control symbol (`ctrlSym`) [types/code/vdp.go:16-26](). 

When `Annotate` processes a disassembly line, it delegates to hardware decoding functions [types/code/vdp.go:28-45]():
* **`vdpWordComment`**: Identifies VDP register write commands (`$8000` through `$9FFF`) and decodes the target register number and value using `vdpRegDesc` [types/code/vdp.go:47-54]().
* **`vdpLongComment`**: Parses 32-bit VDP command words, separating high and low words. If a command is not a register write, it extracts the Command Data bits (`cd`) and target VRAM/CRAM/VSRAM address using `vdpMemType` [types/code/vdp.go:56-76]().
* **`vdpMemType`**: Maps command bits (`cd`) to memory operations such as `VRAM read`, `VRAM write`, `CRAM write`, `VSRAM write`, and various DMA modes (`DMA fill`, `VRAM DMA write`, `VRAM DMA copy`) [types/code/vdp.go:78-105]().
* **`vdpRegDesc`**: Provides detailed semantic descriptions for VDP registers 0 through 23 (e.g., Mode 1/2/3/4 settings, plane base addresses, scroll sizes, auto-increment rates, and DMA length/source registers) [types/code/vdp.go:107-232]().

```mermaid
graph TD
    A["Disassembly Line"] --> B["VDPAnnotator.Annotate"]
    B --> C{"Instruction Type"}
    C -->|"move.w #val, ctrl"| D["vdpWordComment"]
    C -->|"move.l #val, ctrl"| E["vdpLongComment"]
    D --> F["vdpRegDesc"]
    E --> G["vdpMemType & vdpWordComment"]
    F --> H["Annotated Assembly Line"]
    G --> H

    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [types/code/vdp.go:11-232]()*

---

# Page: Compression Subsystem

# Compression Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compress/huff_nemesis2.go](compress/huff_nemesis2.go)
- [compress/huff_sloane.go](compress/huff_sloane.go)
- [compress/lz_bluesky.go](compress/lz_bluesky.go)
- [compress/lz_elmerswd.go](compress/lz_elmerswd.go)
- [compress/lzh_refpack.go](compress/lzh_refpack.go)
- [compress/none.go](compress/none.go)
- [types/compress.go](types/compress.go)

</details>



The compression subsystem (`compress/`) provides a unified framework for decompressing graphics, mappings, and asset data across hundreds of Sega Mega Drive / Genesis titles. It classifies decompression routines into distinct families (LZ, LZSS, LZH, Huffman, RLE, and Mixed) [types/compress.go:9-22](), registers them dynamically via package initialization (`init()`), and implements automated signature scanning to identify compressed blocks within raw ROM images [types/compress.go:119-190]().

```mermaid
graph TD
    subgraph "Registry and Detection (types package)"
        A["types.RegisterAlgorithm"] --> B["types.compressRegistry"]
        C["types.RegisterSignature"] --> D["types.compressSigs"]
        D --> E["types.Detect"]
    end
    subgraph "Compression Package (compress package)"
        F["compress.init()"] --> A
        F --> C
        G["compress.Decompress"] --> B
    end
    
    Sources: [types/compress.go:61-190](), [compress/none.go:5-12]()
```

For detailed specifications, see the child pages:
- [Registration and Signature Detection](#5.1)
- [LZ / LZSS Codecs](#5.2)
- [Huffman and LZH Codecs](#5.3)
- [RLE and Mixed Codecs](#5.4)

---

## 5.1 Registration and Signature Detection

Algorithm registration and detection are managed centrally by the `types` package [types/compress.go:61-190](). Each format registers its metadata, `Decompressor` callback function, and optional byte-pattern signatures inside its file's `init()` function [types/compress.go:67-124]().

The subsystem includes a built-in pass-through codec named `none`, which copies uncompressed data verbatim [compress/none.go:5-12](). 

For detailed information on `RegisterAlgorithm`, `RegisterSignature`, `Detect()`, algorithm metadata, and the `none` passthrough codec, see [Registration and Signature Detection](#5.1).

Sources: [types/compress.go:61-190](), [compress/none.go:1-12]()

---

## 5.2 LZ / LZSS Codecs

The Lempel-Ziv family comprises sliding-window dictionary codecs that replace repeated byte sequences with back-references [types/compress.go:13-17](). The codebase implements numerous proprietary vendor variants—such as Kosinski, Saxman, Comper, BlueSky (`DecompressLZBlueSky`), Elmer's SWD (`DecompressLZElmerSWD`), Namco, and dozens of others—tailored to specific Genesis development houses [README.md:31-33](), [compress/lz_bluesky.go:44-112](), [compress/lz_elmerswd.go:51]().

```mermaid
graph TD
    subgraph "LZ / LZSS Execution Flow"
        H["Compressed ROM Bytes"] --> I["types.Decompress"]
        I --> J["compress.DecompressLZBlueSky"]
        I --> K["compress.DecompressLZElmerSWD"]
        J --> L["Ring Buffer & Sliding Window"]
        K --> L
        L --> M["Decompressed Output Bytes"]
    end

    Sources: [types/compress.go:89-100](), [compress/lz_bluesky.go:44-112](), [compress/lz_elmerswd.go:51]()
```

For detailed sliding-window dictionary codecs (Kosinski+, Saxman, Comper, Chameleon, BlueSky, Gaibrain, Climax, Konami, Namco, NexTech, STI, Technosoft, Ancient, Bandai, PowerPack, Rage, Rocket, Treasure, Factor5, Beam, Compile, Sculptured, Blizzard, Faxman, Koei), see [LZ / LZSS Codecs](#5.2).

Sources: [README.md:31-33](), [compress/lz_bluesky.go:1-112](), [compress/lz_elmerswd.go:1-169]()

---

## 5.3 Huffman and LZH Codecs

Entropy-coded formats combine canonical Huffman tables with bitstream readers or nibble writers [types/compress.go:16-17](). Notable implementations include Nemesis and Nemesis2 (which supports XOR delta mode) (`DecompressHuffNemesis2`), Burt Sloane's nibble-packed Huffman (`DecompressHuffSloane`), and hybrid LZH formats like EA Canada's RefPack (`DecompressLZHRefpack`) [compress/huff_nemesis2.go:43-128](), [compress/huff_sloane.go:28-157](), [compress/lzh_refpack.go:19-53]().

For detailed canonical Huffman decoders (Nemesis, Nemesis2, Sloane) and hybrid LZH formats (RefPack, RNC, Westone, LucasArts, Exp-Golomb Climax), see [Huffman and LZH Codecs](#5.3).

Sources: [compress/huff_nemesis2.go:1-128](), [compress/huff_sloane.go:1-157](), [compress/lzh_refpack.go:1-53]()

---

## 5.4 RLE and Mixed Codecs

Run-length encoding (RLE) and mixed scanline schemes process repetitive runs of pixels or tile indices [types/compress.go:18-19](). Formats in this category handle specialized mapping structures, bit-packed tilemaps, and delta-encoded scanlines (e.g., Enigma, Segard, GameArts, and MicroProse delta formats) [README.md:30]().

For detailed run-length codecs and mixed/scanline schemes (Enigma, ITL, MicroProse delta scanline, Segard, GameArts, Vermilion, Bahamut, SC), see [RLE and Mixed Codecs](#5.4).

Sources: [README.md:24-33](), [types/compress.go:9-22]()

---

# Page: Registration and Signature Detection

# Registration and Signature Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compress/none.go](compress/none.go)
- [main.go](main.go)
- [types/compress.go](types/compress.go)

</details>



## Purpose and Scope

This section covers the core compression subsystem mechanics responsible for algorithm metadata classification, global registration, execution dispatch, and automated signature-based routine detection within Sega Mega Drive / Genesis ROM images. These capabilities are primarily implemented in `types/compress.go` and supported by the default passthrough codec in `compress/none.go`.

Sources: `[types/compress.go:1-190](), [compress/none.go:1-12]()`

---

## Algorithm Metadata and Classification

The compression subsystem categorizes algorithms into fundamental technical families using the `Family` integer enumeration (`[types/compress.go:9-22]()`). Each algorithm is described by an `Algorithm` struct containing its configuration identifier, family classification, textual description, and a `Decompressor` function handle (`[types/compress.go:53-59]()`).

### Compression Families

| Family Constant | Underlying Technique |
| :--- | :--- |
| `FamilyLZ` | Lempel-Ziv sliding window with back-references `[types/compress.go:13]()` |
| `FamilyLZSS` | LZSS variant using flag-driven literal/match streams `[types/compress.go:14]()` |
| `FamilyLZ77` | LZ77 variant using control bytes and offset/length pairs `[types/compress.go:15]()` |
| `FamilyLZH` | Combination of LZ back-references and Huffman entropy coding `[types/compress.go:16]()` |
| `FamilyHuffman` | Pure canonical or prefix Huffman entropy coding `[types/compress.go:17]()` |
| `FamilyRLE` | Run-length encoding `[types/compress.go:18]()` |
| `FamilyMixed` | Composite schemes (e.g., RLE combined with LZ or delta scanlines) `[types/compress.go:19]()` |
| `FamilyExpGolomb` | Exponential-Golomb / spatial coding `[types/compress.go:20]()` |
| `FamilyNone` | Uncompressed pass-through data `[types/compress.go:21]()` |

String representations for these families are resolved via `Family.String()` (`[types/compress.go:25-48]()`).

Sources: `[types/compress.go:9-48]()`

### Registry Management

Algorithms are stored in an internal package-level registry map and an ordered slice to preserve insertion sequence (`[types/compress.go:61-66]()`):

* `RegisterAlgorithm(a Algorithm)`: Populates `compressRegistry` and appends to `compressAlgorithms` (`[types/compress.go:67-77]()`).
* `LookupAlgorithm(name string)`: Retrieves an `Algorithm` descriptor by its YAML-compatible name string (`[types/compress.go:79-82]()`).
* `Algorithms()`: Returns all registered algorithms in registration order (`[types/compress.go:84-87]()`).
* `Decompress(compression string, src []byte)`: Resolves the requested algorithm (defaulting to `"none"` if empty) and executes its `Decompress` function (`[types/compress.go:89-100]()`).

```mermaid
graph TD
    Client["Client Code"] -->|Calls| Decompress["types.Decompress(name, src)"]
    Decompress -->|Checks Empty| Check{"name == ''?"}
    Check -->|Yes| Default["Default to 'none'"]
    Check -->|No| Lookup["types.LookupAlgorithm(name)"]
    Default --> Lookup
    Lookup -->|Found| Exec["Algorithm.Decompress(src)"]
    Lookup -->|Nil| Err["Return Error"]

    subgraph Registry State
        RegMap["compressRegistry map[string]*Algorithm"]
        RegSlice["compressAlgorithms []*Algorithm"]
    end

    Register["types.RegisterAlgorithm"] --> RegMap
    Register --> RegSlice
```
Sources: `[types/compress.go:61-100]()`

---

## The `none` Passthrough Codec

The `none` codec represents uncompressed, verbatim data blocks. It is registered automatically via an `init()` block in `compress/none.go` (`[compress/none.go:5-12]()`). 

The decompressor allocates a destination buffer matching the size of the source slice and performs a direct byte copy (`[compress/none.go:7-11]()`):

```go
Decompress: func(src []byte) ([]byte, error) {
    dst := make([]byte, len(src))
    copy(dst, src)
    return dst, nil
}
```

Sources: `[compress/none.go:1-12]()`

---

## Signature Detection Engine

To identify compressed assets inside raw ROM binary dumps without explicit configuration hints, `types` provides a signature detection mechanism driven by `CompressSig` structures (`[types/compress.go:110-116]()`).

### `CompressSig` Structure

Each registered signature definition contains (`[types/compress.go:110-116]()`):
* `Name string`: The compression format identifier matching a registered algorithm.
* `Sig []byte`: The raw byte pattern (magic bytes or routine header) to search for.
* `WordAligned bool`: If true, matches occurring at odd ROM offsets are discarded.
* `Validator func(rom []byte, offset int) bool`: Optional callback function to perform deeper heuristic validation on candidate locations.

Signatures are registered globally via `RegisterSignature(s CompressSig)` (`[types/compress.go:121-125]()`).

Sources: `[types/compress.go:110-125]()`

### Detection Flow (`types.Detect`)

The `Detect(rom []byte) []Match` function scans the entire ROM buffer for known signatures through several filtering and sorting phases (`[types/compress.go:127-190]()`):

1. **Byte Scanning:** Iterates through the ROM using `bytes.Index` to locate occurrences of `entry.Sig` (`[types/compress.go:135-141]()`).
2. **Alignment Filtering:** If `WordAligned` is enabled, candidates where `absOff % 2 != 0` are skipped (`[types/compress.go:142-146]()`).
3. **Custom Validation:** If a `Validator` function is defined, it is executed; failing validation causes the candidate to be skipped (`[types/compress.go:147-150]()`).
4. **Initial Sorting:** Candidates are sorted primarily by ascending ROM offset (`Offset`), and secondarily by descending signature length (`sigLen`), prioritizing longer, more specific signatures (`[types/compress.go:159-164]()`).
5. **Containment Suppression:** Filters out fully nested or redundant overlapping signature matches (`[types/compress.go:166-180]()`).
6. **Final Sorting:** Returns a slice of `Match` structs sorted strictly by offset (`[types/compress.go:182-189]()`).

```mermaid
graph TD
    Start["types.Detect(rom)"] --> LoopSigs["Iterate compressSigs"]
    LoopSigs --> FindBytes["bytes.Index(rom[off:], entry.Sig)"]
    FindBytes --> CheckFound{"Found?"}
    CheckFound -->|No| NextSig["Next Signature"]
    CheckFound -->|Yes| CheckAlign{"entry.WordAligned && absOff%2 != 0?"}
    
    CheckAlign -->|Yes| SkipAlign["Advance offset + 1"]
    CheckAlign -->|No| CheckVal{"entry.Validator != nil?"}
    
    CheckVal -->|Yes| RunVal["entry.Validator(rom, absOff)"]
    RunVal -->|False| SkipVal["Advance offset + 1"]
    RunVal -->|True| AddCand["Append Candidate"]
    CheckVal -->|No| AddCand
    
    AddCand --> Advance["Advance offset + 1"]
    Advance --> FindBytes
    
    NextSig --> SortCand["Sort candidates by Offset & Length"]
    SortCand --> FilterContained["Remove fully contained matches"]
    FilterContained --> FinalSort["Sort matches by Offset"]
    FinalSort --> ReturnMatches["Return []types.Match"]
```
Sources: `[types/compress.go:127-190]()`

---

## CLI Integration

The signature detection engine is exposed via the `detect` CLI subcommand defined in `main.go` (`[main.go:90-111]()`). 

When invoked via `sega2asm detect <rom>`, the command reads the target ROM file into memory (`[main.go:96-99]()`), invokes `types.Detect(data)` (`[main.go:100]()`), and prints all discovered routine signatures formatted with hexadecimal offsets and algorithm identifiers (`[main.go:101-108]()`).

```mermaid
graph LR
    CLI["CLI Command: sega2asm detect"] --> ReadROM["os.ReadFile(args[0])"]
    ReadROM --> Scan["types.Detect(data)"]
    Scan --> CheckMatch{"Matches found?"}
    CheckMatch -->|No| PrintNone["Print 'No known compression signatures found.'"]
    CheckMatch -->|Yes| PrintList["Print Format: $%06X  %s"]
```
Sources: `[main.go:90-111]()`

---

# Page: LZ / LZSS Codecs

# LZ / LZSS Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compress/lz77_climax.go](compress/lz77_climax.go)
- [compress/lz_ancient.go](compress/lz_ancient.go)
- [compress/lz_bandai.go](compress/lz_bandai.go)
- [compress/lz_beam.go](compress/lz_beam.go)
- [compress/lz_chameleon.go](compress/lz_chameleon.go)
- [compress/lz_climax.go](compress/lz_climax.go)
- [compress/lz_comper.go](compress/lz_comper.go)
- [compress/lz_compile.go](compress/lz_compile.go)
- [compress/lz_factor5.go](compress/lz_factor5.go)
- [compress/lz_gaibrain.go](compress/lz_gaibrain.go)
- [compress/lz_konami.go](compress/lz_konami.go)
- [compress/lz_kosinski.go](compress/lz_kosinski.go)
- [compress/lz_kosinski_plus.go](compress/lz_kosinski_plus.go)
- [compress/lz_namco.go](compress/lz_namco.go)
- [compress/lz_nextech.go](compress/lz_nextech.go)
- [compress/lz_powerpack.go](compress/lz_powerpack.go)
- [compress/lz_rage.go](compress/lz_rage.go)
- [compress/lz_rocket.go](compress/lz_rocket.go)
- [compress/lz_sculptured.go](compress/lz_sculptured.go)
- [compress/lz_sti.go](compress/lz_sti.go)
- [compress/lz_technosoft.go](compress/lz_technosoft.go)
- [compress/lz_treasure.go](compress/lz_treasure.go)
- [compress/lzss_blizzard.go](compress/lzss_blizzard.go)
- [compress/lzss_faxman.go](compress/lzss_faxman.go)
- [compress/lzss_koei.go](compress/lzss_koei.go)
- [compress/lzss_saxman.go](compress/lzss_saxman.go)

</details>



## Purpose and Scope

This page documents the sliding-window dictionary compression and decompression subsystem within the `compress/` package of `sega2asm`. These algorithms unpack compressed Mega Drive / Genesis ROM assets—including graphics tiles, nametables, sound driver data, and level layouts—into raw binary streams for analysis or re-assembly. 

The compression subsystem implements a wide variety of proprietary and standard LZ77/LZSS variants used by developers across the 16-bit era, including Kosinski, Saxman, Comper, Chameleon, BlueSky, Gaibrain, Climax, Konami, Namco, NexTech, STI, Technosoft, Ancient, Bandai, PowerPack, Rage, Rocket, Treasure, Factor5, Beam, Compile, Sculptured, Blizzard, Faxman, and Koei.

---

## 1. Shared Sliding-Window Primitives & Prerequisite Abstractions

The LZ codecs leverage common helper types defined in the `types` package to manage ring buffers, bitstreams, and descriptor bytes.

- `types.WinBuf`: Manages circular sliding windows with configurable size, initial cursor positions, and fill patterns [compress/lz_konami.go:41]().
- `types.LSBDescReader`: Consumes 8-bit descriptor streams least-significant-bit first [compress/lz_konami.go:40]().
- `types.MSBBitReader`: Consumes bit-packed streams most-significant-bit first without byte boundary alignment [compress/lz_sti.go:43]().

### Code-Entity Architecture: Codecs to Implementation Functions

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["Gaibrain LZSS"]
        K1["Konami Variant 1"]
        K2["Konami Variant 2"]
        K3["Konami Variant 3"]
        NMC["Namco LZ"]
        STR["Strike Variant"]
        NX["NexTech / Wolfteam LZ"]
        STI["STI Comix Zone LZ"]
        TEC["Technosoft LZ"]
        ANC["Ancient LZ+RLE"]
        BND["Bandai LZ"]
        CHM["Chameleon LZSS"]
        CLM["Climax Bitstream LZ"]
        SCP["Sculptured Software LZ"]
    end

    subgraph "CodeEntitySpace"
        D1["DecompressLZGaibrain\ncompress/lz_gaibrain.go:41"]
        D2["DecompressLZKonami1\ncompress/lz_konami.go:19"]
        D3["DecompressLZKonami2\ncompress/lz_konami.go:67"]
        D4["DecompressLZKonami3\ncompress/lz_konami.go:109"]
        D5["DecompressLZNamco\ncompress/lz_namco.go:18"]
        D6["DecompressLZStrike\ncompress/lz_namco.go:35"]
        D7["DecompressLZNextech\ncompress/lz_nextech.go:14"]
        D8["DecompressLZSTI\ncompress/lz_sti.go:36"]
        D9["DecompressLZTechnosoft\ncompress/lz_technosoft.go:13"]
        D10["DecompressLZAncient\ncompress/lz_ancient.go:17"]
        D11["DecompressLZBandai\ncompress/lz_bandai.go:22"]
        D12["DecompressLZChameleon\ncompress/lz_chameleon.go:20"]
        D13["DecompressLZClimax\ncompress/lz_climax.go:26"]
        D14["DecompressLZSculptured\ncompress/lz_sculptured.go:51"]
    end

    G --> D1
    K1 --> D2
    K2 --> D3
    K3 --> D4
    NMC --> D5
    STR --> D6
    NX --> D7
    STI --> D8
    TEC --> D9
    ANC --> D10
    BND --> D11
    CHM --> D12
    CLM --> D13
    SCP --> D14
```
Sources: [compress/lz_gaibrain.go:9](), [compress/lz_konami.go:9](), [compress/lz_namco.go:10](), [compress/lz_nextech.go:10](), [compress/lz_sti.go:10](), [compress/lz_technosoft.go:5](), [compress/lz_ancient.go:9](), [compress/lz_bandai.go:9](), [compress/lz_chameleon.go:9](), [compress/lz_climax.go:9](), [compress/lz_sculptured.go:9]()

---

## 2. Konami, Namco, and NexTech Window Codecs

### Konami Variants (1, 2, and 3)
Konami codecs operate on a `0x400`-byte sliding window (`types.WinBuf`) with LSB-first descriptor streams [compress/lz_konami.go:40]().
- **Variant 1**: Uses `0x3C0` cursor and `0x20` fill [compress/lz_konami.go:41](). Handles long back-references, short back-references (`0x80`), and stream termination (`0x1F`) [compress/lz_konami.go:47]().
- **Variant 2**: Simplified descriptor stream where bit=1 emits a literal and bit=0 reads a big-endian word encoding length (`((word & 0xFC00) >> 10) + 1`) and offset (`word & 0x3FF`) [compress/lz_konami.go:78]().
- **Variant 3**: Uses `0x3DF` cursor with `0x00` fill, adding repeat runs (`0xC0–0xFF`) [compress/lz_konami.go:132]().

### Namco & Strike
Namco and Strike codecs use `0x1000`-byte (`lznamco`) or `0x800`-byte (`lzstrike`) sliding windows with big-endian word match encodings [compress/lz_namco.go:21]().
- Decompression loops check LSB descriptor bits: bit=1 emits a literal byte via `win.Emit()`, while bit=0 reads a big-endian word containing a length `(lo & 0x0F) + 3` and offset `((lo & 0xF0) << 4) | hi` [compress/lz_namco.go:48]().

### NexTech / Wolfteam
`LZNextech` and `LZWolfteam` share the Namco match format but introduce a non-uniform sliding window initialization pattern (`initWindowNextech`) and a little-endian dword header specifying compressed and uncompressed sizes [compress/lz_nextech.go:17]().

```mermaid
graph TD
    Start["Start Decompression"] --> CheckHeader["Read Header & Init WinBuf"]
    CheckHeader --> ReadBit{"Pop Descriptor Bit (LSB)"}
    ReadBit -- "Bit = 1" --> EmitLiteral["Emit Literal Byte to Ring Buffer"]
    ReadBit -- "Bit = 0" --> ReadMatch["Read Match Word (Offset & Length)"]
    EmitLiteral --> CheckDone{"Uncompressed Size Reached?"}
    ReadMatch --> CopyRef["Copy from Ring Buffer (win.CopyFrom)"]
    CopyRef --> CheckDone
    CheckDone -- "No" --> ReadBit
    CheckDone -- "Yes" --> ReturnOut["Return Output Slice"]
```
Sources: [compress/lz_konami.go:40](), [compress/lz_namco.go:40](), [compress/lz_nextech.go:31]()

---

## 3. Bitstream and Multi-Mode Dictionary Codecs

### Gaibrain Variable-Split LZSS
`DecompressLZGaibrain` parses a big-endian header where bits 15-14 define the mode (controlling offset/length bit splits) and bits 13-0 define the chunk count [compress/lz_gaibrain.go:46](). Each chunk contains an 8-bit MSB-first flag byte dictating literal bytes or back-references [compress/lz_gaibrain.go:35]().

### Climax & Sculptured Software
- **Climax Bitstream LZ** (`DecompressLZClimax`): A complex bitstream format featuring addx word-chaining, inline literal copies, rotated 12-bit offsets, and word-repeat RLE [compress/lz_climax.go:17]().
- **Sculptured Software** (`DecompressLZSculptured`): Multi-mode LZ+RLE used in *Mortal Kombat 3* with 6 modes controlled by a 4-byte header (`u16be` mode + `u16be` parameter) [compress/lz_sculptured.go:11]().

### STI, Technosoft, Ancient, and Bandai
- **STI (`lzsti`)**: Bit-packed MSB-first stream with 10-bit absolute ring buffer offsets and 4-bit lengths [compress/lz_sti.go:30]().
- **Technosoft (`lztechnosoft`)**: Identical to Namco matching but lacks a size header, consuming all input bytes [compress/lz_technosoft.go:13]().
- **Ancient (`lzancient`)**: Block-based format with 2-bit control prefixes selecting LZ back-references, RLE, or literal runs [compress/lz_ancient.go:25]().
- **Bandai (`lzbandai`)**: Uses a `0x2000`-byte window with little-endian 2-byte word commands [compress/lz_bandai.go:25]().
- **Chameleon (`lzchameleon`)**: Separates literal and descriptor sub-streams using an offset header [compress/lz_chameleon.go:22]().

---

## 4. Codec Registry & Signature Auto-Detection

All LZ / LZSS codecs register themselves with the global `types` package during package initialization (`init()`), registering algorithm metadata, decompression routines, and byte signatures for auto-detection [compress/lz_gaibrain.go:9]().

```mermaid
graph TD
    subgraph "Initialization Phase"
        I1["init() in lz_*.go"] --> RegAlg["types.RegisterAlgorithm(...)"]
        I1 --> RegSig["types.RegisterSignature(...)"]
    end

    subgraph "Execution Phase"
        Run["Detect() / Decompress()"] --> Lookup["Query Algorithm Registry"]
        Lookup --> Exec["Execute Decompress Function (e.g. DecompressLZKonami1)"]
        Exec --> Output["Produce Decoded Asset Payload"]
    end
```
Sources: [compress/lz_gaibrain.go:9](), [compress/lz_konami.go:9](), [compress/lz_namco.go:10]()

---

# Page: Huffman and LZH Codecs

# Huffman and LZH Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compress/expgolomb_climax.go](compress/expgolomb_climax.go)
- [compress/huff_nemesis.go](compress/huff_nemesis.go)
- [compress/huff_nemesis2.go](compress/huff_nemesis2.go)
- [compress/huff_sloane.go](compress/huff_sloane.go)
- [compress/lz_bluesky.go](compress/lz_bluesky.go)
- [compress/lz_elmerswd.go](compress/lz_elmerswd.go)
- [compress/lzh_lucasarts.go](compress/lzh_lucasarts.go)
- [compress/lzh_refpack.go](compress/lzh_refpack.go)
- [compress/lzh_rnc.go](compress/lzh_rnc.go)
- [compress/lzh_westone.go](compress/lzh_westone.go)
- [types/hufftable.go](types/hufftable.go)

</details>



This section details the canonical Huffman decoders (`huffnemesis`, `huffnemesis2`, `huffsloane`) and hybrid LZH (Lempel-Ziv-Huffman) decompression engines (`lzhrefpack`, `lzhrnc`, `lzhwestone`, `lzhlucasarts`, and `expgolombclimax`) implemented within the `compress/` package and supported by shared primitives in the `types/` package.

---

## 1. Canonical Huffman & Nibble Run Codecs

The Mega Drive graphics subsystem frequently relies on nibble-packed, Huffman-coded tile data. The codebase provides dedicated decoders for Nemesis, Nemesis2, and Burt Sloane formats.

### Nemesis and Nemesis2 (`huffnemesis`, `huffnemesis2`)
Standard Nemesis (`DecompressHuffNemesis`) processes variable-length codebook runs terminated by `0xFF` [compress/huff_nemesis.go:42-58](). Nemesis2 (`DecompressHuffNemesis2`) introduces a canonical Huffman table model built via `types.BuildHuffTable256Canonical` [compress/huff_nemesis2.go:61-86]().

Both formats feature an optional XOR delta mode (controlled by bit 15 of the 16-bit header) where output nibbles are differentially accumulated [compress/huff_nemesis.go:46-47](), [compress/huff_nemesis2.go:49-50](). The decoded stream is fed into `types.NibbleWriter` which handles packed longword output and optional XOR delta unwrapping [compress/huff_nemesis2.go:91-125]().

```mermaid
graph TD
    subgraph "Nemesis2 Pipeline"
    A["SrcByteSlice"] --> B["DecompressHuffNemesis2"]
    B --> C["ExtractHeaderWord"]
    C --> D["BuildHuffTable256Canonical"]
    D --> E["MSBWordBitReader"]
    E --> F["NibbleWriter"]
    F --> G["DecompressedTileData"]
    end
```
Sources: [compress/huff_nemesis.go:42-155](), [compress/huff_nemesis2.go:26-128](), [types/hufftable.go:14-41]()

### Burt Sloane Huffman (`huffsloane`)
Decompressed by `DecompressHuffSloane`, this scheme uses code-length and symbol pairs terminated by `0xFF` to construct a 256-entry lookup table via `types.BuildHuffTable256Pairs` [compress/huff_sloane.go:37-96](). The bitstream reader uses a 16-bit word buffer with byte-refill logic when available bits drop below 9 [compress/huff_sloane.go:98-132]().

Sources: [compress/huff_sloane.go:28-157](), [types/hufftable.go:43-62]()

---

## 2. Hybrid LZH and Adaptive Formats

Hybrid codecs combine dictionary-based sliding-window back-references (LZ) with Huffman or arithmetic coding structures.

### EA Canada RefPack (`lzhrefpack`)
RefPack streams are identified by the magic byte `0xFB` at offset `0x01` [compress/lzh_refpack.go:37-43](). `DecompressLZHRefpack` dispatches to format-specific handlers:
- **Format `0x10` (`decompressRefpack10`)**: Byte-oriented LZSS variant supporting short, medium, and large matches alongside literal runs [compress/lzh_refpack.go:45-177]().
- **Formats `0x30`, `0x32`, `0x34` (`decompressRefpack30`)**: Huffman-coded streams utilizing `refpackBitReader` with rotating 32-bit shift registers (`d3`) mimicking 68000 register models, combined with optional 1st- or 2nd-order byte delta un-filters [compress/lzh_refpack.go:48-49], [compress/lzh_refpack.go:180-241]().

Sources: [compress/lzh_refpack.go:19-241]()

### Rob Northen Compression (`lzhrnc`, `lzhrnc1`, `lzhrnc2`)
RNC formats are auto-detected via `DecompressLZHRNC` [compress/lzh_rnc.go:224-240]():
- **Method 1 (`DecompressLZHRNC1`)**: Combines custom canonical Huffman table construction (`buildRNCTable`, `decodeRNC`) with LZ back-references across multiple compressed chunks [compress/lzh_rnc.go:58-172]().
- **Method 2 (`DecompressLZHRNC2`)**: Uses variable-length LZ bitstreams without Huffman tables (`rncBR`) [compress/lzh_rnc.go:174-222]().

Sources: [compress/lzh_rnc.go:122-240]()

### Westone Huffman+LZ (`lzhwestone`, `mixedwestone`)
Implemented in `DecompressLZHWestone`, this format constructs a dynamic Huffman tree from the bitstream using `buildWestoneTree` and `westoneBR` [compress/lzh_westone.go:35-129](). Symbols decode to literal bytes or back-references [compress/lzh_westone.go:153-194](). `DecompressMixedWestone` provides a block-based alternative handling sparse bitmaps and planar bit-spreads [compress/lzh_westone.go:197-229]().

Sources: [compress/lzh_westone.go:153-205]()

### LucasArts Adaptive Huffman (`lzhlucasarts`)
`DecompressLZHLucasArts` employs an adaptive Huffman tree (`lzhDecoder`) maintaining symbol frequencies up to `lzhMaxFreq` (`0x8000`) with periodic tree reconstruction (`reconst`, `update`) [compress/lzh_lucasarts.go:95-235]().

Sources: [compress/lzh_lucasarts.go:95-235]()

---

## 3. Exp-Golomb Climax Codec

`DecompressExpGolombClimax` handles specialised 4bpp tile graphics from titles like *Shining Force* [compress/expgolomb_climax.go:17-34]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    N1["BitstreamInput"] --> N2["ExpGolombUnaryDecoding"]
    N2 --> N3["SpatialNavigationPass"]
    N3 --> N4["VDP_TileRearrangement"]
    end
    subgraph "CodeEntitySpace"
    C1["DecompressExpGolombClimax"] --> C2["readBit"]
    C2 --> C3["writeNib"]
    C3 --> C4["Phase3_Rearrange"]
    end
    N1 -.-> C1
    N4 -.-> C4
```
Sources: [compress/expgolomb_climax.go:17-216]()

The algorithm operates in three phases [compress/expgolomb_climax.go:34-34]():
1. **Bitstream Decoding (`readBit`)**: Consumes Exp-Golomb coded position deltas with unary prefix counts into a flat nibble buffer [compress/expgolomb_climax.go:52-140]().
2. **Nibble Packing**: Groups adjacent nibble pairs into bytes with repeat-fill tracking (`fill`) [compress/expgolomb_climax.go:142-185]().
3. **VDP Tile Rearrangement**: Reorders the packed bitmap into 32-byte tiles grouped in 4×4 tile blocks (`phase3`) [compress/expgolomb_climax.go:187-214]().

Sources: [compress/expgolomb_climax.go:17-216]()

---

# Page: RLE and Mixed Codecs

# RLE and Mixed Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compress/mixed_enigma.go](compress/mixed_enigma.go)
- [compress/mixed_itl.go](compress/mixed_itl.go)
- [compress/mixed_microprose.go](compress/mixed_microprose.go)
- [compress/rle_bahamut.go](compress/rle_bahamut.go)
- [compress/rle_gamearts.go](compress/rle_gamearts.go)
- [compress/rle_sc.go](compress/rle_sc.go)
- [compress/rle_segard.go](compress/rle_segard.go)
- [compress/rle_vermilion.go](compress/rle_vermilion.go)

</details>



## Purpose and Scope

This page documents the implementation details of Run-Length Encoded (RLE) and mixed/scanline compression algorithms within the `sega2asm` compression subsystem (`compress/` package). These codecs handle specialized graphics, map data, and delta-encoded asset streams utilized across various Sega Mega Drive/Genesis titles. Specifically, this covers algorithms registered under `types.FamilyRLE` and `types.FamilyMixed`.

Sources: `[compress/rle_segard.go:9-95]`, `[compress/mixed_enigma.go:8-182]()`

---

## 1. Run-Length Encoding (RLE) Subsystems

The RLE family comprises algorithms that compress repetitive byte patterns, frequently targeting tile graphics, fonts, or dungeon maps. 

### SegaRD (`rlesegard`)
The Sega RD format uses a block-based layout terminated by a `0xFF` count marker. Each block decodes into a 32-byte tile row using color-mask pairs followed by literal bytes.
- **Implementation**: `DecompressRLESegard` reads a count byte, followed by `count` iterations of a color byte paired with a 32-bit big-endian mask (`[compress/rle_segard.go:32-94]()`).
- **Data Flow**: Mask bits select active positions in a 32-byte window for the corresponding color, while unmasked positions pull trailing literal bytes.

Sources: `[compress/rle_segard.go:9-95]()`

### Game Arts 4-Plane RLE (`rlegamearts`)
Found in titles like *Alisia Dragoon*, this algorithm unpacks 4-plane Mega Drive tile graphics through an independent planar stream structure.
- **Header**: A 16-byte header containing a 16-bit word count, an 8-byte lookup table for opcodes `0x00–0x1F`, and 3 plane stream offsets (`[compress/rle_segard.go:13-24]`, implemented in `[compress/rle_gamearts.go:36-70]()`).
- **Interleaving**: Decoded planes are interleaved via `rleGameArtsInterleave` into standard Mega Drive 4bpp tile format using the plane order `[3, 2, 0, 1]` (`[compress/rle_gamearts.go:189-207]()`).

Sources: `[compress/rle_gamearts.go:9-207]()`

### Sword of Vermilion RLE (`rlevermilion`)
Used for dungeon maps in *Sword of Vermilion*, this format contains no header and terminates naturally upon reaching the end of the input stream.
- **Rules**: Bytes below `0x80` represent literal bytes. Bytes `0x80` and above denote an RLE run where the count equals `(byte - 0x80) + 1`, followed by the fill value byte (`[compress/rle_vermilion.go:30-58]()`).

Sources: `[compress/rle_vermilion.go:8-59]()`

### Software Creations RLE (`rlesc`)
Employed in titles such as *Maximum Carnage* and *The Tick*, this scheme relies on a designated escape byte.
- **Rules**: The first byte of the stream acts as the escape trigger (`[compress/rle_sc.go:22-35]()`). When encountered, the subsequent two bytes specify the fill value and run length (`[compress/rle_sc.go:36-58]()`).

Sources: `[compress/rle_sc.go:1-59]()`

### Bahamut Senki Byteplane RLE (`rlebahamut`)
Designed for font and tile data, this format uses byteplane-interleaved command nibbles.
- **Implementation**: `DecompressRLEBahamut` parses an entry count and initial compression byte, splitting execution into even and odd plane decompression passes using seven distinct command nibbles (`[compress/rle_bahamut.go:18-248]()`).

Sources: `[compress/rle_bahamut.go:1-248]()`

```mermaid
graph TD
    A["InputCompressedStream"] --> B{FamilyCheck}
    B -->|FamilyRLE| C["DecompressRLESegard"]
    B -->|FamilyRLE| D["DecompressRLEGameArts"]
    B -->|FamilyRLE| E["DecompressRLEVermilion"]
    B -->|FamilyRLE| F["DecompressRLESC"]
    B -->|FamilyRLE| G["DecompressRLEBahamut"]
    C --> H["Raw32ByteBlocks"]
    D --> I["PlanarInterleaved4bpp"]
    E --> J["LiteralAndRunExpandedBytes"]
    F --> K["EscapeTriggeredRuns"]
    G --> L["ByteplaneInterleavedWords"]
```
Sources: `[compress/rle_segard.go:9-95]`, `[compress/rle_gamearts.go:36-70]`, `[compress/rle_vermilion.go:38-59]`, `[compress/rle_sc.go:30-59]`, `[compress/rle_bahamut.go:43-248]()`

---

## 2. Mixed and Scanline Compression Schemes

Mixed codecs combine bit-packed control streams, delta encodings, or word-increment strategies specifically tailored for tilemap and scanline-based graphics.

### Enigma Tilemap Compression (`mixedenigma`)
Enigma (also known as clownlzss) is utilized for encoding Mega Drive VDP block map data as literal or incrementing words with bit-inlined attributes (`[compress/mixed_enigma.go:19-37]()`).
- **Control Stream**: Processes an 8-bit descriptor byte (MSB first) to determine whether to emit incrementing words (`incrWord`), literal words (`litWord`), or inline-bit blended graphics tiles (`[compress/mixed_enigma.go:59-178]()`).

Sources: `[compress/mixed_enigma.go:1-182]()`

### I.T.L. Delta Scheme (`mixeditl`)
The I.T.L format processes data in 32-byte blocks by combining non-zero-byte literal selection with a running XOR chain (`[compress/mixed_itl.go:9-12]()`).
- **Data Flow**: Token bytes determine which positions receive literal bytes versus zero bytes, followed by a dword running XOR pass across the resulting block (`[compress/mixed_itl.go:16-52]()`).

Sources: `[compress/mixed_itl.go:1-55]()`

### MicroProse Delta Scanline (`mixedmicroprose`)
Used in titles such as *Star Trek: The Next Generation - Echoes from the Past*, this format reconstructs 4-byte scanlines (representing 8 pixels at 4bpp) relative to preceding scanlines using a nibble-aligned command bitstream (`[compress/mixed_microprose.go:20-48]()`).
- **Commands**: Supports RLE repetition, color fills, byte-reversed mirror backs (`MirrorBack`, `MirrorBackExt`), raw scanline copies, mask-based pixel modifications (`SetByMask`), and horizontal shifts (`[compress/mixed_microprose.go:92-237]()`).

Sources: `[compress/mixed_microprose.go:1-252]()`

---

## 3. Code-Entity to Subsystem Mapping

The following diagram illustrates the relationship between the natural language subsystem groupings and their concrete Go function and file definitions within the `compress/` package.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RLE["Run-Length Codecs"]
        Mixed["Mixed & Scanline Schemes"]
    end

    subgraph "CodeEntitySpace"
        S1["compress/rle_segard.go: DecompressRLESegard"]
        S2["compress/rle_gamearts.go: DecompressRLEGameArts"]
        S3["compress/rle_vermilion.go: DecompressRLEVermilion"]
        S4["compress/rle_sc.go: DecompressRLESC"]
        S5["compress/rle_bahamut.go: DecompressRLEBahamut"]
        M1["compress/mixed_enigma.go: DecompressMixedEnigma"]
        M2["compress/mixed_itl.go: DecompressMixedITL"]
        M3["compress/mixed_microprose.go: DecompressMixedMicroprose"]
    end

    RLE --> S1
    RLE --> S2
    RLE --> S3
    RLE --> S4
    RLE --> S5
    Mixed --> M1
    Mixed --> M2
    Mixed --> M3
```
Sources: `[compress/rle_segard.go:9-95]`, `[compress/rle_gamearts.go:9-208]`, `[compress/rle_vermilion.go:8-60]`, `[compress/rle_sc.go:1-60]`, `[compress/rle_bahamut.go:8-249]`, `[compress/mixed_enigma.go:8-183]`, `[compress/mixed_itl.go:5-55]`, `[compress/mixed_microprose.go:9-252]()`

---

# Page: Graphics Conversion

# Graphics Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfx/bpp4.go](gfx/bpp4.go)
- [types/gfx.go](types/gfx.go)

</details>



The `gfx/` package and `types.DumpTiles` provide support for converting planar tile data into PNG images and back. The Sega Mega Drive VDP native tile format stores pixels as 4-bit, 2-bit, or 1-bit planar data packed into 32-byte (for 4bpp) chunks per 8x8 pixel tile.

For details, see [Bit-Depth Codecs (1/2/4/8 bpp)](#[6.1]()) and [Tile/PNG Output Pipeline](#[6.2]()).

## Overview of Graphics Subsystem

The graphics subsystem bridges raw binary data extracted from ROM segments with standard image formats. It relies on the `TileDecoder` interface defined in `types/gfx.go`, which handles different bit depths (`1`, `2`, `4`, and `8` bpp).

```mermaid
graph TD
    A["ROM Data / Decompressed Asset"] -->|types.DumpTiles| B[types.GfxOptions]
    B -->|gfxDecoder| C[gfx.bpp4 / bpp1 / bpp2 / bpp8]
    C -->|Decode Tile| D[image.NewRGBA]
    D -->|png.Encode| E[PNG File Output]

    sub:CodeEntities["Code Entity Space"]
        C -->|"gfx/bpp4.go:11"| F["bpp4 struct"]
        A -->|"types/gfx.go:46"| G["DumpTiles()"]
    end
```
*Diagram 1: High-level flow from raw tile data to PNG output via `types.DumpTiles` and `gfx` decoders.*

Sources: `types/gfx.go:33-94`, `gfx/bpp4.go:1-47`

## Code Structure and Interfaces

The core interface and orchestration functions are part of the `types` package, while individual bit-depth codecs reside in the `gfx` package and register themselves via `init()` functions.

```mermaid
classDiagram
    class TileDecoder {
        <<interface>>
        +BPP() int
        +BytesPerTile() int
        +DefaultPalette() []color.RGBA
        +Decode(tile []byte, setPixel func(col, row, colorIdx int))
    }
    class bpp4 {
        +BPP() int
        +BytesPerTile() int
        +DefaultPalette() []color.RGBA
        +Decode(tile []byte, set func(col, row, idx int))
    }
    class GfxOptions {
        +TilesPerRow int
        +BPP int
        +Palette []color.RGBA
        +Scale int
    }
    TileDecoder <|.. bpp4 : implements
    GfxOptions --> TileDecoder : uses
```
*Diagram 2: Relationship between `TileDecoder`, `bpp4`, and `GfxOptions`.*

Sources: `types/gfx.go:11-38`, `gfx/bpp4.go:9-47`

## Sub-Topics and Child Pages

- **Bit-Depth Codecs (1/2/4/8 bpp)**: Per-bit-depth tile encoders and decoders located in `gfx/bpp1.go`, `gfx/bpp2.go`, `gfx/bpp4.go`, and `gfx/bpp8.go`, detailing the Genesis 4bpp tile format layout. See [Bit-Depth Codecs (1/2/4/8 bpp)](#[6.1]()).
- **Tile/PNG Output Pipeline**: How graphics segments combine decompression routines, bit-depth converters, and palettes to generate PNG sprite sheets or raw binary assets. See [Tile/PNG Output Pipeline](#[6.2]()).

Sources: `types/gfx.go:1-94`, `gfx/bpp4.go:1-47`

---

# Page: Bit-Depth Codecs (1/2/4/8 bpp)

# Bit-Depth Codecs (1/2/4/8 bpp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfx/bpp1.go](gfx/bpp1.go)
- [gfx/bpp2.go](gfx/bpp2.go)
- [gfx/bpp4.go](gfx/bpp4.go)
- [gfx/bpp8.go](gfx/bpp8.go)

</details>



This page details the bit-depth tile encoders and decoders located in the `gfx/` package (`gfx/bpp1.go`, `gfx/bpp2.go`, `gfx/bpp4.go`, and `gfx/bpp8.go`), with a particular focus on the native Sega Mega Drive/Genesis 4bpp tile format. These codecs convert between linear byte streams and 8x8 pixel tile data used across graphics segments and rendering pipelines.

## Purpose and Scope

The `gfx` package implements decoding routines for various bit-depth formats (1, 2, 4, and 8 bits per pixel) to support diverse asset types across retro hardware targets. Each codec implements a standardized interface (`types.RegisterGfxDecoder`) [gfx/bpp1.go:9] providing tile byte-length metadata, default gray-scale or monochrome palettes, and pixel extraction logic for 8x8 pixel blocks.

## Codec Architecture & Interface Implementation

Every bit-depth codec type conforms to an implicit or explicit graphics decoder interface requiring three core methods:
- `BPP()`: Returns the bits per pixel (1, 2, 4, or 8).
- `BytesPerTile()`: Returns the total number of bytes consumed by a single 8x8 pixel tile.
- `DefaultPalette()`: Generates a slice of `image.RGBA` entries providing fallback colors when no external palette is supplied.
- `Decode(tile []byte, set func(col, row, idx int))`: Iterates over the raw tile data buffer and invokes the callback `set` for each coordinate `(col, row)` with the corresponding color palette index `idx`.

### Codec Entity Relationship

The following diagram maps the structural relationship between the segment orchestration layer, the bit-depth codec implementations, and shared types.

```mermaid
graph TD
    subgraph "sega2asm/types"
        A["RegisterGfxDecoder"]
    end
    subgraph "sega2asm/gfx"
        B["bpp1\ngfx/bpp1.go"] -->|"init()"| A
        C["bpp2\ngfx/bpp2.go"] -->|"init()"| A
        D["bpp4\ngfx/bpp4.go"] -->|"init()"| A
        E["bpp8\ngfx/bpp8.go"] -->|"init()"| A
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [gfx/bpp1.go:1-32](), [gfx/bpp2.go:1-36](), [gfx/bpp4.go:1-47](), [gfx/bpp8.go:1-33]()*

---

## 1bpp Codec (`gfx/bpp1.go`)

The 1bpp codec handles monochrome 8x8 tiles occupying 8 bytes per tile (64 pixels $\times$ 1 bit).

- **Bytes Per Tile:** 8 bytes [gfx/bpp1.go:14].
- **Palette:** 2-entry black and white palette [gfx/bpp1.go:16-21].
- **Bit Arrangement:** Each byte represents one row where bit 7 corresponds to the leftmost pixel [gfx/bpp1.go:24].

```go
// Decode decodes one 8x8 1bpp tile.
// 8 bytes: each byte is one row, bit 7 = leftmost pixel.
func (bpp1) Decode(tile []byte, set func(col, row, idx int)) {
	for row := 0; row < 8; row++ {
		b := tile[row]
		for col := 0; col < 8; col++ {
			set(col, row, int((b>>(7-uint(col)))&1))
		}
	}
}
```

Sources: [gfx/bpp1.go:1-32]()

---

## 2bpp Codec (`gfx/bpp2.go`)

The 2bpp codec manages 4-color tiles occupying 16 bytes per tile (64 pixels $\times$ 2 bits).

- **Bytes Per Tile:** 16 bytes [gfx/bpp2.go:14].
- **Palette:** 4-entry grayscale palette [gfx/bpp2.go:16-23].
- **Bit Arrangement:** Each byte holds 4 pixels packed at 2 bits each, arranged MSB-first [gfx/bpp2.go:26].

```go
// Decode decodes one 8x8 2bpp tile.
// 16 bytes: each byte holds 4 pixels (2 bits each), MSB first.
func (bpp2) Decode(tile []byte, set func(col, row, idx int)) {
	for row := 0; row < 8; row++ {
		for col := 0; col < 4; col++ {
			b := tile[row*2+col/2]
			shift := uint(6 - (col%2)*4)
			set(col*2, row, int((b>>shift)&3))
			set(col*2+1, row, int((b>>(shift-2))&3))
		}
	}
}
```

Sources: [gfx/bpp2.go:1-36]()

---

## 4bpp Genesis Native Codec (`gfx/bpp4.go`)

The 4bpp codec is the primary format used by the Sega Mega Drive/Genesis Video Display Processor (VDP). It encodes 16-color tiles into 32 bytes per tile (64 pixels $\times$ 4 bits).

- **Bytes Per Tile:** 32 bytes [gfx/bpp4.go:14].
- **Palette:** 16-entry grayscale palette where index 0 acts as transparent black [gfx/bpp4.go:16-35].
- **Bit Arrangement:** Each byte holds 2 pixels (4 bits each), with the high nibble representing the left pixel and the low nibble representing the right pixel [gfx/bpp4.go:37-38].

```go
// Decode decodes one 8x8 4bpp tile (Mega Drive native format).
// 32 bytes: each byte holds 2 pixels (4 bits each), high nibble first.
func (bpp4) Decode(tile []byte, set func(col, row, idx int)) {
	for row := 0; row < 8; row++ {
		for col := 0; col < 4; col++ {
			b := tile[row*4+col]
			set(col*2, row, int((b>>4)&0x0F))
			set(col*2+1, row, int(b&0x0F))
		}
	}
}
```

### 4bpp Tile Decoding Flow
The decoding process iterates row-by-row, reading 4 bytes per row to extract 8 pixels via nibble shifting.

```mermaid
graph TD
    Start["Decode(tile []byte, set)"] --> RowLoop["For row = 0 to 7"]
    RowLoop --> ColLoop["For col = 0 to 3"]
    ColLoop --> ReadByte["b := tile[row * 4 + col]"]
    ReadByte --> ExtractHigh["High Nibble: (b >> 4) & 0x0F"]
    ReadByte --> ExtractLow["Low Nibble: b & 0x0F"]
    ExtractHigh --> SetPixels["Call set(col*2, row, high)\nCall set(col*2 + 1, row, low)"]
    ExtractLow --> SetPixels
    SetPixels --> NextCol{More cols?}
    NextCol -->|Yes| ColLoop
    NextCol -->|No| NextRow{More rows?}
    NextRow -->|Yes| RowLoop
    NextRow -->|No| End["Done"]

    style Start fill:none,stroke:#000,stroke-width:1px
    style RowLoop fill:none,stroke:#000,stroke-width:1px
    style ColLoop fill:none,stroke:#000,stroke-width:1px
    style ReadByte fill:none,stroke:#000,stroke-width:1px
    style ExtractHigh fill:none,stroke:#000,stroke-width:1px
    style ExtractLow fill:none,stroke:#000,stroke-width:1px
    style SetPixels fill:none,stroke:#000,stroke-width:1px
    style NextCol fill:none,stroke:#000,stroke-width:1px
    style NextRow fill:none,stroke:#000,stroke-width:1px
    style End fill:none,stroke:#000,stroke-width:1px
```
*Sources: [gfx/bpp4.go:37-47]()*

---

## 8bpp Codec (`gfx/bpp8.go`)

The 8bpp codec handles 256-color tiles occupying 64 bytes per tile (64 pixels $\times$ 8 bits).

- **Bytes Per Tile:** 64 bytes [gfx/bpp8.go:14].
- **Palette:** 256-entry linear grayscale palette generated programmatically [gfx/bpp8.go:16-23].
- **Bit Arrangement:** Exactly one byte per pixel in direct sequential order [gfx/bpp8.go:25-26].

```go
// Decode decodes one 8x8 8bpp tile.
// 64 bytes: one byte per pixel.
func (bpp8) Decode(tile []byte, set func(col, row, idx int)) {
	for row := 0; row < 8; row++ {
		for col := 0; col < 8; col++ {
			set(col, row, int(tile[row*8+col]))
		}
	}
}
```

Sources: [gfx/bpp8.go:1-33]()

---

## Summary of Codec Specifications

| Codec File | Bits Per Pixel (`BPP`) | Bytes Per Tile (`BytesPerTile`) | Pixel Storage Format |
| :--- | :--- | :--- | :--- |
| `gfx/bpp1.go` | 1 | 8 bytes [gfx/bpp1.go:14] | 1 bit per pixel, MSB-left row bytes [gfx/bpp1.go:24] |
| `gfx/bpp2.go` | 2 | 16 bytes [gfx/bpp2.go:14] | 2 bits per pixel, 4 pixels/byte MSB-first [gfx/bpp2.go:26] |
| `gfx/bpp4.go` | 4 | 32 bytes [gfx/bpp4.go:14] | 4 bits per pixel, 2 pixels/byte high nibble first [gfx/bpp4.go:38] |
| `gfx/bpp8.go` | 8 | 64 bytes [gfx/bpp8.go:14] | 1 byte per pixel linear layout [gfx/bpp8.go:26] |

Sources: [gfx/bpp1.go:1-32](), [gfx/bpp2.go:1-36](), [gfx/bpp4.go:1-47](), [gfx/bpp8.go:1-33]()

---

# Page: Tile/PNG Output Pipeline

# Tile/PNG Output Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [segments/gfx.go](segments/gfx.go)
- [types/gfx.go](types/gfx.go)

</details>



## Purpose and Scope

The Tile/PNG Output Pipeline is responsible for transforming raw or compressed ROM byte slices into structured asset files during disassembly. Specifically, it handles graphics segments (`gfx` and `gfxcomp`), applies optional format-specific decompression, executes bit-depth-aware tile decoding, and renders visual references as Portable Network Graphics (`.png`) alongside raw binary dumps (`.bin`). 

Sources: `segments/gfx.go:1-57()`, `types/gfx.go:1-94()`

---

## Segment Processor Integration

Graphics segments are registered in the `segments` package under two distinct types: `gfx` for raw binary tile data and `gfxcomp` for compressed tile data [segments/gfx.go:11-14()]. 

The orchestration function `processGFX` manages the entire extraction lifecycle:
1. **Dry Run Handling**: If `ctx.DryRun` is enabled, it bypasses disk writes and returns an inclusion record pointing to the raw binary path [segments/gfx.go:19-21()].
2. **Raw Asset Output**: Writes the raw segment byte slice (`ctx.ROMData()`) to disk as a `.bin` file [segments/gfx.go:26-31()].
3. **Decompression (Optional)**: If `compressed` is set to `true`, `types.Decompress` is invoked using the segment's configured compression algorithm. Successful decodes are additionally written to a `.decompressed.bin` file [segments/gfx.go:34-46()].
4. **PNG Rendering**: Passes the resulting tile data to `types.DumpTiles` utilizing `types.GfxOptions` (defaulting to 16 tiles per row, a scale factor of 2, and the segment's specified bits-per-pixel `BPP`) [segments/gfx.go:47-52()].

```mermaid
graph TD
    subgraph "Natural Language Space -> Code Entity Space"
        SegmentEntry["Segment Dispatcher init()"] --> ProcessFunc["processGFX()"]
        ProcessFunc --> WriteBin["os.WriteFile(.bin)"]
        ProcessFunc --> CheckComp{"compressed?"}
        CheckComp -- "Yes" --> Decompress["types.Decompress()"]
        Decompress --> WriteDec["os.WriteFile(.decompressed.bin)"]
        CheckComp -- "No" --> Render["types.DumpTiles()"]
        Decompress --> Render
        Render --> WritePNG["png.Encode()"]
    end
```
Sources: `segments/gfx.go:11-57()`

---

## Tile Decoding and Rendering Engine

The core rendering mechanics reside in `types/gfx.go`, establishing an extensible interface for bit-depth tile decoders (`1`, `2`, `4`, and `8` BPP) [types/gfx.go:11-17()].

### Key Data Structures and Functions
* `TileDecoder`: Interface defining `BPP()`, `BytesPerTile()`, `DefaultPalette()`, and `Decode(tile []byte, setPixel func(col, row, colorIdx int))` [types/gfx.go:11-17()].
* `gfxDecoders`: Registry map associating bit-depth integers to concrete `TileDecoder` implementations, defaulting to 4 BPP if an unregistered depth is requested [types/gfx.go:19-30()].
* `GfxOptions`: Struct configuring sheet layout (`TilesPerRow`), bit depth (`BPP`), custom color palettes (`Palette`), and pixel scaling (`Scale`) [types/gfx.go:33-38()].
* `TileCount`: Utility function calculating total complete 8x8 tiles present in a byte slice for a given bit depth [types/gfx.go:40-43()].
* `DumpTiles`: Main entry point for PNG generation [types/gfx.go:46-94()]. It instantiates an RGBA image buffer of dimensions derived from `TilesPerRow`, iterates through each tile, invokes the decoder callback, scales pixels according to `Scale`, and streams the encoded PNG output to disk [types/gfx.go:69-93()].

```mermaid
graph TD
    subgraph "Pipeline Execution Flow"
        DT["types.DumpTiles()"] --> InitOpts["Normalize GfxOptions"]
        InitOpts --> GetDec["types.gfxDecoder(opts.BPP)"]
        GetDec --> CalcDim["Calculate Image Dimensions (cols/rows)"]
        CalcDim --> CreateImg["image.NewRGBA()"]
        CreateImg --> TileLoop["For Each Tile"]
        TileLoop --> DecodeCall["TileDecoder.Decode()"]
        DecodeCall --> SetPixel["Scale & Set Pixels in image.RGBA"]
        SetPixel --> EncodePNG["png.Encode()"]
    end
```
Sources: `types/gfx.go:11-94()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [compress/huff_nemesis2.go](compress/huff_nemesis2.go)
- [compress/huff_sloane.go](compress/huff_sloane.go)
- [compress/lz_bluesky.go](compress/lz_bluesky.go)
- [compress/lz_elmerswd.go](compress/lz_elmerswd.go)
- [compress/lzh_refpack.go](compress/lzh_refpack.go)
- [disasm/m68k/m68k.go](disasm/m68k/m68k.go)
- [segments/segments.go](segments/segments.go)
- [splitter/splitter.go](splitter/splitter.go)
- [types/compress.go](types/compress.go)

</details>



This page provides a comprehensive technical reference for the domain terms, architectural abstractions, file formats, and code symbols used throughout the `sega2asm` codebase. It serves as a dictionary connecting high-level Sega Mega Drive / Genesis emulation concepts to their concrete Go implementations.

---

## Hardware & System Architecture

### VDP (Video Display Processor)
The Sega Mega Drive's custom graphics processor responsible for rendering planes, sprites, and handling palettes. In `sega2asm`, hardware register access and commands are decoded and referenced during disassembly and symbol generation (`[disasm/m68k/m68k.go]()`).

### VRAM, CRAM, and VSRAM
The three distinct memory spaces managed by the VDP:
- **VRAM** (Video RAM): Stores tile patterns and map definitions.
- **CRAM** (Color RAM): Stores the 64 active palette colors (15-bit BGR).
- **VSRAM** (Vertical Scroll RAM): Stores scroll offsets for VDP planes.

### 4bpp Tile
The fundamental Genesis graphics building block. A tile consists of an 8x8 pixel grid where each pixel is represented by a 4-bit palette index (0–15). Tiles are stored in planar format (1 byte per row per 2-pixel pair) and converted to/from linear images by `[compress/huff_nemesis2.go]()` and the graphics subsystem.

### M68K (Motorola 68000)
The main 16/32-bit CPU of the Sega Mega Drive running at 7.67 MHz. Code segments of type `m68k` are processed by the internal M68000 disassembler, producing output compatible with `clownassembler` (`[disasm/m68k/m68k.go:31-91]`).

### Z80
The secondary 8-bit CPU used primarily for audio processing and communicating with the Yamaha YM2612 and SN76489 chips. Processed via `[splitter/splitter.go:138-155]`.

### PSG (Programmable Sound Generator)
The Texas Instruments SN76489 sound chip integrated into the VDP for square wave synthesis and noise generation, referenced in audio and port mapping contexts.

---

## Splitter & Configuration Engine

### Segment
A defined contiguous block of ROM mapped to a specific processor or output type (e.g., `header`, `m68k`, `z80`, `gfx`, `bin`) within the YAML configuration file (`[splitter/splitter.go:116-174]`).

### Hint
An automated suggestion emitted during disassembly or analysis instructing the developer on where to split raw data blocks or how to reclassify regions (`[splitter/splitter.go:210-217]`).

### `ptr_table`
An inline hint kind indicating that a region of memory contains an array of direct pointers to subroutines or data assets, used to guide flow analysis (`[disasm/m68k/m68k.go]()`).

### `incbin`
An assembly directive emitted by segment processors to include extracted binary assets or raw blobs directly into the generated assembly output (`[splitter/splitter.go:111-172]`).

### SHA1 Verification
An integrity check performed immediately after loading a ROM to ensure the target file matches the expected cryptographic hash specified in the configuration (`[splitter/splitter.go:52-58]`).

### Dry-Run
An execution mode (`Options.DryRun`) where the splitter performs ROM parsing, validation, and segment processing without writing any files to disk (`[splitter/splitter.go:89-95]`).

### Symbol Table
A mapping structure associating ROM memory addresses with symbolic labels, loaded from symbol files or automatically derived from segment boundaries (`[splitter/splitter.go:60-72]`).

### `ports.asm`
An automatically generated assembly include file containing symbolic definitions for all Genesis hardware registers and VDP/PSG ports (`[splitter/splitter.go:226-235]`).

### `variables.asm`
An automatically generated assembly include file containing RAM variable definitions and symbol assignments extracted from the symbol table (`[splitter/splitter.go:187-194]`).

### Result / Include
Data structures returned by segment processors (`types.Result` and `types.Include`) containing paths to generated assembly files, binary includes, and deferred split hints (`[splitter/splitter.go:165-172]`).

---

## Compression & Data Formats

### Nemesis / Nemesis2
A popular Huffman-based tile compression algorithm used extensively in Sega Genesis titles. Nemesis2 introduces canonical Huffman tables and optional XOR delta longword modes (`[compress/huff_nemesis2.go:11-24]`).

### Kosinski
An LZ-style sliding-window compression format utilizing bit-stream control flags to manage literal bytes and back-references (`[README.md:31-31]`).

### Enigma
A mixed bit-packed compression format specialized for tilemaps, name tables, and background layout mappings (`[README.md:30-30]`).

### RefPack
EA Canada's multi-format compression scheme supporting byte-oriented LZSS, Huffman entropy coding, and 1st/2nd-order byte delta un-filtering (`[compress/lzh_refpack.go:8-17]`).

### Canonical Huffman
A prefix-code Huffman structure where code lengths are sorted numerically, allowing efficient representation using bit-length counts and symbol lists (`[compress/huff_nemesis2.go:61-85]`).

### Bitstream Reader
A stream utility (`MSBWordBitReader`) that reads 16-bit big-endian words and extracts arbitrary bit-lengths using rotating shift registers (`[compress/huff_nemesis2.go:88-88]`, `[compress/lzh_refpack.go:180-214]`).

### Ring Buffer
A circular history buffer used by sliding-window LZ codecs (such as BlueSky LZ) to store recent output bytes for back-reference copying (`[compress/lz_bluesky.go:25-28]`).

### Signature Detection
The automated process of scanning raw ROM bytes for known initialization signatures or byte patterns to identify compression algorithms (`[types.compress.go:127-190]`).

---

## Architecture-to-Code Mapping Diagrams

The following diagrams illustrate how abstract domain concepts and architectural subsystems map directly to concrete Go packages and functions within `sega2asm`.

### Splitter Pipeline Architecture

```mermaid
graph TD
    Config["YAML Configuration"] --> SplitterRun["Splitter.Run() [splitter/splitter.go:35-220]"]
    SplitterRun --> LoadROM["types.LoadROM() [splitter/splitter.go:44]"]
    SplitterRun --> VerifySHA["crypto/sha1 [splitter/splitter.go:52-58]"]
    SplitterRun --> LoadSyms["types.LoadSymbols() [splitter/splitter.go:61]"]
    SplitterRun --> SegmentLoop["Segment Processing Loop [splitter/splitter.go:117-174]"]
    SegmentLoop --> Lookup["segments.Lookup() [splitter/splitter.go:159]"]
    Lookup --> ProcM68K["M68K Disassembler [disasm/m68k/m68k.go]"]
    Lookup --> ProcBin["Binary Dump [splitter/splitter.go:147]"]
    SplitterRun --> WriteOutputs["Emit ports.asm & main.asm [splitter/splitter.go:178-204]"]

    subgraph "Natural Language Space"
        A["ROM Splitter"]
        B["Hardware Ports"]
    end

    subgraph "Code Entity Space"
        C["splitter.Splitter"]
        D["splitter.writePorts"]
    end

    A -.-> C
    B -.-> D
```
*Sources: [splitter/splitter.go:35-220]*, `[disasm/m68k/m68k.go:31-91]()`

### Compression Subsystem Architecture

```mermaid
graph TD
    ROMData["Raw ROM Bytes"] --> Detect["types.Detect() [types/compress.go:127]"]
    Detect --> Match["types.Match [types/compress.go:103]"]
    Match --> Decompress["types.Decompress() [types/compress.go:89]"]
    Decompress --> LookupAlg["types.LookupAlgorithm() [types/compress.go:80]"]
    LookupAlg --> Nemesis2["DecompressHuffNemesis2 [compress/huff_nemesis2.go:43]"]
    LookupAlg --> BlueSky["DecompressLZBlueSky [compress/lz_bluesky.go:44]"]
    LookupAlg --> RefPack["DecompressLZHRefpack [compress/lzh_refpack.go:37]"]
    
    Nemesis2 --> BitReader["types.NewMSBWordBitReader [compress/huff_nemesis2.go:88]"]
    RefPack --> RefpackReader["refpackBitReader [compress/lzh_refpack.go:180]"]

    subgraph "Natural Language Space"
        E["Signature Detection"]
        F["Bitstream Reader"]
    end

    subgraph "Code Entity Space"
        G["types.Detect"]
        H["types.MSBWordBitReader"]
    end

    E -.-> G
    F -.-> H
```
*Sources: [types/compress.go:68-190]*, `[compress/huff_nemesis2.go:43-128]()`, `[compress/lzh_refpack.go:37-214]()`