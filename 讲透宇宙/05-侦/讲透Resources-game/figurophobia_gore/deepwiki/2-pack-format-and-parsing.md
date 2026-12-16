<!-- source: DeepWiki mcp.deepwiki.com · repo figurophobia/gore · page 2 Pack Format and Parsing · fetched 2026-11-16 -->

# Pack Format and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pck.rs](src/pck.rs)

</details>



The purpose of this section is to outline how `gore` interacts with Godot PCK archive containers. The engine packs game assets, scripts, and resources into `.pck` or `.zip` files, or appends them directly onto the end of executable binaries. The `gore` codebase handles locating, validating, and parsing these structures across multiple format iterations (v0 through v4) via `src/pck.rs`.

As a PARENT page, this document provides a high-level overview of container parsing. For granular low-level details, refer to the child pages:
- [PCK Header and File Table](#2.1)
- [Pack Location in Binaries](#2.2)

## PCK Parsing Pipeline Architecture

The following diagram illustrates the high-level architecture of the container parsing pipeline, mapping logical concepts to concrete code entities in `src/pck.rs`.

```mermaid
graph TD
    File["Binary or PCK File"] -->|Bytes| MagicCheck["src/pck.rs:PACK_MAGIC"]
    MagicCheck -->|Header Parsing| Header["src/pck.rs:PckHeader"]
    Header -->|Plausibility Check| Validate["src/pck.rs:PckHeader::looks_valid()"]
    Validate -->|Directory Offset| FileTable["src/pck.rs:PckEntry"]
```

Sources: `src/pck.rs:9-46`, `src/pck.rs:143-160`

## PCK Header and File Table Overview

Godot archive headers specify major and minor engine versions, global flags, file base offsets, and directory offsets. `gore` encapsulates these fields inside the `PckHeader` struct [src/pck.rs:32-46]. Individual resources within the archive are represented as `PckEntry` items [src/pck.rs:163-171], storing relative file paths, uncompressed sizes, cryptographic checksums (`md5`), and file-specific flags.

Different format versions (v0 to v4) modify how offsets and flags are interpreted. For instance, v0 and v1 lack flags and explicit file base descriptors [src/pck.rs:86-103], whereas newer versions support encrypted directories (`PACK_DIR_ENCRYPTED`) and relative file bases (`PACK_REL_FILEBASE`) [src/pck.rs:18-23].

For deep technical details on header byte layouts, flag bitmasks, and version differences, see [PCK Header and File Table](#2.1).

Sources: `src/pck.rs:32-183`

## Pack Location and Relaxation Flow

When dealing with standalone `.pck` files or self-contained game executables, `gore` must locate where the pack container begins. This involves scanning binaries for the little-endian magic bytes `GDPC` (`0x4350_4447`) [src/pck.rs:9-10]. To support games with obfuscated or renamed signatures, `gore` provides a relaxed parsing mode (`parse_relaxed`) that bypasses the magic check [src/pck.rs:63-69].

```mermaid
graph TD
    Input["Raw Byte Slice"] --> Decision{"Check Magic?"}
    Decision -->|Standard| Strict["src/pck.rs:PckHeader::parse()"]
    Decision -->|Renamed Magic| Relaxed["src/pck.rs:PckHeader::parse_relaxed()"]
    Strict --> Inner["src/pck.rs:PckHeader::parse_inner()"]
    Relaxed --> Inner
    Inner --> Accept["src/pck.rs:accept()"]
```

Sources: `src/pck.rs:57-70`, `src/pck.rs:186-194`

For full details on locating heuristics, PE/ELF section parsing, and handling appended packs in binaries, see [Pack Location in Binaries](#2.2).

Sources: `src/pck.rs:57-140`

---

