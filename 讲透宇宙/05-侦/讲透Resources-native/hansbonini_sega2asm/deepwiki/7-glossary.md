<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 7 Glossary · fetched 2026-11-16 -->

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