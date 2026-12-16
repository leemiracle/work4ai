<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 5 Compression Subsystem · fetched 2026-11-16 -->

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

