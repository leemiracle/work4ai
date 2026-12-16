<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 3 Segment Processors · fetched 2026-11-16 -->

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

