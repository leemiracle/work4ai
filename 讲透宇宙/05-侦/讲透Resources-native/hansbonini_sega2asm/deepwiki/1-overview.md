<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 1 Overview · fetched 2026-11-16 -->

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

