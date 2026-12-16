<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [go.mod](go.mod)

</details>



`gho` is a pure-Go library and command-line interface (CLI) designed for reading, writing, parsing, and fixing Norton Ghost `GHO` disk images and associated spanned `.ghs` files [README.md:1-10](). Implemented entirely in Go without any C dependencies or CGo requirements, it provides a single-binary utility for interacting with Ghost 11.x through 12.x image formats [README.md:7-19]().

The codebase is organized as a Go module (`github.com/nyarime/gho`) targeting Go 1.21 and later [go.mod:1-3](). It exposes high-level APIs for image inspection, partition decompression, image creation, and header flag modifications [README.md:11-47]().

```mermaid
graph TD
    CLI["CLI Tool (cmd/gho)"] -->|Calls| Lib["Library API (github.com/nyarime/gho)"]
    Lib -->|Parser Pipeline| OpenFn["gho.Open()"]
    Lib -->|Creation Pipeline| CreateFn["gho.Create()"]
    Lib -->|Fixup Pipeline| FixupFn["gho.ModifyHeader()"]
    OpenFn --> ImgStruct["gho.Image Struct"]
    CreateFn --> WriterStruct["gho.Writer Struct"]
    FixupFn --> Cipher["CRC-16 Stream Cipher & PRNG"]

    subgraph "Code Entity Space"
    OpenFn
    CreateFn
    FixupFn
    ImgStruct
    WriterStruct
    Cipher
    end
```
*Sources: [README.md:1-47](), [go.mod:1-3]()*

## Key Capabilities and Supported Formats

The library supports multiple compression tiers and operational workflows, handling standard single-file images as well as multi-file span archives (`.ghs`) [README.md:11-20]().

| Ghost Version | Compression Type | Supported Operations |
|---|---|---|
| 11.x–12.x | None (`Z0`) | Read, Write [README.md:168]() |
| 11.x–12.x | Fast LZ (`Z1`) | Read, Write [README.md:169]() |
| 11.x–12.x | High/zlib (`Z3`–`Z9`) | Read, Write [README.md:170]() |
| Encrypted | CRC-16 Stream Cipher | Read, Write [README.md:171]() |
| Span Files | Multi-file (`.ghs`) | Read [README.md:172]() |

*Sources: [README.md:164-173]()*

```mermaid
graph TD
    UserOps["User Operations"] --> ReadPath["Read Path: gho.Open()"]
    UserOps --> WritePath["Write Path: gho.Create()"]
    UserOps --> FixupPath["Fixup Path: gho.ModifyHeader()"]

    ReadPath --> Decompress["Partition Decompression"]
    WritePath --> Compress["Block Compression Selection"]
    FixupPath --> HeaderMod["PRNG Cipher Header Mutation"]

    Decompress --> FastLZ["FastLZDecompress / ZlibDecompress"]
    Compress --> FastLZComp["FastLZCompress / ZlibCompress"]
    HeaderMod --> CRC16["CRC16Cipher"]

    subgraph "Code Execution Flow"
    ReadPath
    WritePath
    FixupPath
    Decompress
    Compress
    HeaderMod
    FastLZ
    FastLZComp
    CRC16
    end
```
*Sources: [README.md:65-121]()`*

## Child Pages & Detailed Documentation

This parent page serves as a high-level index for the `gho` codebase. Detailed technical specifications, structural layouts, and algorithm internals are documented in the following child pages:

- **[Getting Started](#1.1)** — Covers module installation via `go get`, building the CLI binary, `go.mod` configuration, repository layout, `.gitignore` rules, and the MIT licensing terms [README.md:21-29, 181-183]().
- **[GHO File Format Reference](#1.2)** — Details the low-level on-disk binary format, including the 512-byte file header, 10-byte record headers (`type`, `magic`, `body_len`), Track 0 records, partition descriptors, FEEF partition headers, continuation records, end records, and compressed block framing [README.md:122-154]().

*Sources: [README.md:21-29](), [README.md:122-154](), [README.md:181-183](), [go.mod:1-3]()*

---

