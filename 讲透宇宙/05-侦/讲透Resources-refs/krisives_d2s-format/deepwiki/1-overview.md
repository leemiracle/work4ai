<!-- source: DeepWiki mcp.deepwiki.com · repo krisives/d2s-format · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `d2s-format` repository is a documentation-only specification project that details the binary file layout of Diablo II `.d2s` save files [README.md:6-10](). The codebase is structured around a single comprehensive specification file (`README.md`) that outlines byte offsets, bit-level packings, checksum calculation algorithms, and variable-length data blocks [README.md:16-58](). 

This parent page provides a high-level summary of the specification scope and points to detailed child pages covering format conventions and version compatibility.

```mermaid
graph TD
    Repo["d2s-format Repository"] --> Readme["README.md Specification"]
    Readme --> Header["765-Byte Fixed Header"]
    Readme --> Variable["Variable-Length Sections"]
    Header --> Checksum["Checksum (0x0C) [README.md:26]"]
    Header --> Identity["Character Identity [README.md:24-34]"]
    Variable --> Stats["Stats Section [README.md:56]"]
    Variable --> Items["Item Lists [README.md:57]"]
```
*Sources: [README.md:6-58]*

---

## 1.1 Format Fundamentals and Conventions

Diablo II save files are binary blobs structured with a fixed 765-byte header followed by variable-length game data sections [README.md:16-19](). All multi-byte integers within the format adhere to little-endian byte ordering, reflecting the native architecture of the x86 systems Diablo II was built for [README.md:12-14](). 

Parsing the format requires handling both byte-aligned offsets in the header and unaligned bitfield extractions in the variable-length sections (such as stats and items). For details, see [Format Fundamentals and Conventions](#1.1).

```mermaid
graph LR
    FileStart[""FileOffset: 0x00""] --> Header[""FixedHeader: 765Bytes [README.md:18]""]
    Header --> VariableStart[""VariableOffset: 0x2FD [README.md:56]""]
    VariableStart --> Stats[""StatsBlock""]
    Stats --> Items[""ItemListsBlock""]
```
*Sources: [README.md:16-57]*

---

## 1.2 File Versions and Compatibility

The save file format evolved across different game expansions and patch cycles. The file version is stored as a 4-byte integer at offset `0x04` in the header [README.md:24](). 

Recognized version identifiers range from legacy classic releases (version `71` for v1.00–v1.06) up to modern expansion patches (version `96` for v1.10+) [README.md:61-67](). Parsers must inspect this version field to correctly interpret shifts in field alignments, quest flags, and item serialization layouts. For details, see [File Versions and Compatibility](#1.2).

```mermaid
graph TD
    VersionField[""VersionId @ 0x04 [README.md:24]""] --> V71[""Version 71: v1.00-v1.06 [README.md:63]""]
    VersionField --> V87[""Version 87: v1.07 / Exp v1.08 [README.md:64]""]
    VersionField --> V89[""Version 89: Classic v1.08 [README.md:65]""]
    VersionField --> V92[""Version 92: v1.09 [README.md:66]""]
    VersionField --> V96[""Version 96: v1.10+ [README.md:67]""]
```
*Sources: [README.md:24], [README.md:59-68]*

---

