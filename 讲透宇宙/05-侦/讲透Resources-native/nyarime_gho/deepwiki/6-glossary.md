<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crypto.go](crypto.go)
- [defines.go](defines.go)
- [fastlz.go](fastlz.go)
- [span.go](span.go)

</details>



## Purpose and Scope

This page provides precise technical definitions for format terms, architectural concepts, and core codebase entities used throughout the `gho` pure-Go Norton Ghost disk image library and CLI tool. Each entry references the specific Go symbols, constants, and files where the concept is implemented or parsed.

Sources: [README.md:1-20](), [defines.go:1-32]()

---

## Format and Disk Image Terms

### GHO
The primary file extension and format for single-file Norton Ghost disk or partition images (versions 11.x–12.x). A GHO file begins with a 512-byte file header containing the `0xEFFE` magic bytes (`FileMagic`), a file type identifier (`FileType`), and a compression type (`Compression`).

Sources: [README.md:7-19](), [defines.go:39-60](), [defines.go:91-100]()

### GHS
The file extension used for span continuation files created when Norton Ghost splits a large image across multiple volumes. Span files are discovered automatically alongside the primary `.gho` file via `OpenSpanned` and concatenated virtually using `multiReaderAt`.

Sources: [span.go:12-40](), [span.go:79-124]()

### FEEF Header
A 512-byte partition header prefixed with the `0xEFFE` magic value (`FileMagic`) that appears immediately before a sequence of compressed blocks for a given partition. It mirrors the structure of the primary file header, carrying per-partition compression modes and metadata.

Sources: [README.md:134-135](), [defines.go:46-48](), [defines.go:101-110]()

### Track 0
The initial disk region stored in a GHO image under record type `0x0006` (`RecordTypeTrack0`). It includes a 6-byte mini-header (`Track0Header`) followed by the Master Boot Record (MBR) and cylinder/sector boot records.

Sources: [README.md:130](), [defines.go:64-68](), [defines.go:84-90]()

### Record Types
Control structures marking the boundaries of different data sections within a GHO file. Every record features a 10-byte header (`Record`) consisting of a 32-bit type/flags field, a 32-bit magic value (`0x012F18D8`), and a 16-bit body length (`BodyLen`).

```
+-------------------------------------------------------+
| Record Field Mapping & Struct                         |
|                                                       |
| [4B Type (TypeCode() & 0xFFFF)] -> Record.Type        |
| [4B Magic (0x012F18D8)]        -> Record.Magic       |
| [2B BodyLen]                    -> Record.BodyLen     |
+-------------------------------------------------------+
```

Sources: [defines.go:26-31](), [defines.go:62-68](), [defines.go:111-123]()

### Spans
In the context of the file format, a contiguous range of compressed blocks bounded by file offsets (`Span` struct). In the context of multi-file sets, `.ghs` volumes managed by `OpenSpanned`.

Sources: [span.go:12-40](), [defines.go:134-138]()

### stored_len
A 2-byte little-endian length prefix prepended to every compressed block within a GHO image. It represents the total length of the block frame including the 2-byte length field itself. The actual payload length (`comp_len`) is calculated as `stored_len - 2`.

Sources: [README.md:136-137](), [defines.go:19-25]()

---

## Compression and Cipher Terms

### Fast LZ (Z1)
A custom LZ77 compression variant reverse-engineered from Norton Ghost 11.5.1. It uses 16-bit control words (where bit 0 represents a literal byte and bit 1 represents a match reference) along with a 4096-entry hash table (`FastLZHashSize`) and a specialized hash function. Implemented by `FastLZDecompress` and `FastLZCompress`.

Sources: [README.md:149-163](), [fastlz.go:8-173]()

### Z0–Z9
Compression modes ranging from uncompressed (`CompressionNone` / Z0, value `0`), Fast LZ (`CompressionFast` / Z1, value `2`), up to zlib high-compression variants (`CompressionHigh3` through `CompressionHigh9`, values `3`–`9`).

Sources: [README.md:166-170](), [defines.go:70-82]()

### Sentinel
A fixed 18-byte buffer (`fastLZSentinel = []byte("123456789012345678")`) used by the Fast LZ decompressor to initialize hash entries and handle out-of-bounds references gracefully during early decompression cycles.

Sources: [fastlz.go:3-7](), [fastlz.go:101-106]()

### PRNG Cipher / CRC-16 Stream Cipher
A stream cipher implementation (`CRC16Cipher`) used for encrypting and decrypting GHO images. It feeds password bytes into a running CRC-16 state (using the ARC polynomial `0xA001`) and XORs each data byte with the low byte of the state. Header manipulation functions also employ a PRNG cipher seeded with `0xFA08FD9E` for flag updates.

Sources: [README.md:171](), [crypto.go:8-86]()

---

## Architecture and Reader Terms

### multiReaderAt
An internal type (`multiReaderAt`) that implements a virtual `io.ReaderAt` across multiple concatenated files (`.gho` and `.ghs` span files) while automatically skipping the 512-byte header on all span files past index zero.

Sources: [span.go:79-124](), [span.go:127-192]()

---

## Natural Language to Code Entity Mappings

The following diagrams bridge natural language concepts to concrete code entities within the repository.

### Diagram 1: Reader and Span Pipeline Mapping

```mermaid
graph TD
    A["Natural Language: Spanned Image Set (.gho + .ghs)"] --> B["Code: OpenSpanned(primaryPath) [span.go:23]"]
    B --> C["Code: findSpanFiles(primaryPath) [span.go:43]"]
    C --> D["Code: newMultiReaderAt(allPaths) [span.go:89]"]
    D --> E["Code: multiReaderAt struct [span.go:79]"]
    E --> F["Code: ReadAt(p []byte, off int64) [span.go:127]"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [span.go:23-192]()

### Diagram 2: Decompression and Cipher Code Entity Mapping

```mermaid
graph TD
    A["Natural Language: Fast LZ Compressed Block (Z1)"] --> B["Code: FastLZDecompress() [fastlz.go:24]"]
    B --> C["Code: fastLZHash() [fastlz.go:170]"]
    B --> D["Code: fastLZSentinel [fastlz.go:6]"]
    
    E["Natural Language: Encrypted GHO Stream"] --> F["Code: CRC16Cipher struct [crypto.go:18]"]
    F --> G["Code: NewCRC16Cipher() [crypto.go:40]"]
    G --> H["Code: Decrypt() / Encrypt() [crypto.go:58,72]"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [fastlz.go:6-173](), [crypto.go:18-78]()