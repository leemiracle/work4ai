<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · page 3 Writing Images · fetched 2026-11-16 -->

# Writing Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixup.go](fixup.go)
- [writer.go](writer.go)

</details>



## Purpose and Scope

This page provides an architectural overview of the GHO image write path and header modification utilities. The write pipeline handles the creation of valid Norton Ghost disk images, sequence management via `Writer` [writer.go:17-23](), record serialization, compression, optional CRC-16 encryption, and post-creation header flag manipulation via `ModifyHeader` [fixup.go:35-91]().

This is a parent page. Detailed implementations are covered in the child pages:
- [Writer Internals](#3.1)
- [Header Fixup (ghofixup replication)](#3.2)

---

## 3.1. Writer Internals Overview

The `Writer` struct [writer.go:17-23]() manages the creation of a new GHO image file. Initialization occurs through `Create` or `NewWriter` [writer.go:25-46](), which immediately serializes the 512-byte file header via `writeFileHeader` [writer.go:73-82](). 

The writer processes structural records sequentially:
- **Track 0 / MBR data:** Written as type-6 records via `WriteTrack0` [writer.go:87-94]().
- **Partition data:** Streamed through `WritePartition` [writer.go:96-140](), which chunks raw partition streams into `BlockSize` blocks, dispatches compression (`FastLZCompress` or `ZlibCompress`) inside `writeBlock` [writer.go:142-182](), applies optional `CRC16Cipher` encryption, and prefixes each block with a 2-byte `stored_len` header.
- **Finalization:** The file is concluded via `Close` [writer.go:208-219](), which appends a `RecordTypeEnd` marker.

For deep dives into block loop mechanics, compression selection, and record framing, see [Writer Internals](#3.1).

```mermaid
---
title: "GHO Write Path Execution Flow"
---
graph TD
    A["Create path"] -->|calls| B["NewWriter writer.go:35-46"]
    B -->|invokes| C["writeFileHeader writer.go:73-82"]
    D["Writer writer.go:17-23"] -->|WriteTrack0 writer.go:87-94| E["writeRecord writer.go:184-206"]
    D -->|WritePartition writer.go:96-140| F["writeBlock writer.go:142-182"]
    F -->|applies| G["FastLZCompress or ZlibCompress"]
    F -->|applies| H["NewCRC16Cipher writer.go:117"]
    D -->|Close writer.go:208-219| E
```

Sources: [writer.go:1-219]()

---

## 3.2. Header Fixup Overview

The `ModifyHeader` function [fixup.go:35-91]() replicates the functionality of Norton Ghost's `ghofixup.exe` utility, enabling in-place modification of GHO file headers. It supports three primary modes:
- `FixupCD` ("cd"): Sets the spanned/CD bit at file offset 584 [fixup.go:12-15]().
- `FixupCDOff` ("cd-"): Clears the spanned/CD bit at offset 584 [fixup.go:12-15]().
- `FixupSpan` ("span"): Toggles the CD flag byte at header offset 55 [fixup.go:12-15]().

Because GHO headers are protected by a PRNG-based word-rotation cipher using the seed `0xFA08FD9E` [fixup.go:17-22](), `ModifyHeader` reads the header region, decrypts it in-place using `decryptHeader` [fixup.go:117-125](), applies the bitwise modification, re-encrypts using `encryptHeader` [fixup.go:127-136](), and writes the updated bytes back using `f.WriteAt` [fixup.go:87]().

For detailed PRNG byte calculations, word rotation implementations, and file offset mappings, see [Header Fixup (ghofixup replication)](#3.2).

```mermaid
---
title: "Header Fixup and PRNG Cipher Pipeline"
---
graph TD
    A["ModifyHeader fixup.go:35-91"] -->|reads header| B["io.ReadFull fixup.go:57"]
    B -->|passes bytes| C["decryptHeader fixup.go:117-125"]
    C -->|uses PRNG| D["fixupPRNG fixup.go:93-112"]
    C -->|modifies data| E["Bitwise Operations fixup.go:71-81"]
    E -->|passes bytes| F["encryptHeader fixup.go:127-136"]
    F -->|uses PRNG| D
    F -->|writes back| G["f.WriteAt fixup.go:87"]
```

Sources: [fixup.go:1-136]()

---

