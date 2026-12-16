<!-- source: DeepWiki mcp.deepwiki.com · repo figurophobia/gore · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/keyfind.rs](src/keyfind.rs)
- [src/pck.rs](src/pck.rs)

</details>



## Purpose and Scope

This page defines the core terminology, container flags, cryptographic mechanisms, and recovery structures used throughout the `gore` codebase and the Godot reverse engineering pipeline. Each definition includes technical specifications, contextual implementation notes, and code pointers to facilitate navigation of the source tree.

Sources: [`README.md:1-22()`, `src/pck.rs:1-4()`, `src/keyfind.rs:1-12()`]

---

## Container and Format Definitions

### PCK
Godot's standard distribution container format (.pck) used to bundle game assets, scripts, and resource tables into a single archive or append them directly to an executable binary.

Sources: [`README.md:11-15()`, `src/pck.rs:1-4()`]

### GDPC
The 4-byte little-endian magic signature (`0x4350_4447`, spelling "GDPC" in ASCII) that marks the beginning of a Godot pack header [src/pck.rs:9-10()]. Parsers look for this sequence to locate embedded or standalone packs [src/pck.rs:57-61()].

Sources: [`src/pck.rs:9-11()`, `src/pck.rs:57-61()`]

### file_base
A header field (`file_base`) representing the base offset used to calculate absolute file data positions [src/pck.rs:42-43()]. Depending on the format version and flags, it can be an absolute offset or relative to the start of the pack container [src/pck.rs:108-113()].

Sources: [`src/pck.rs:42-43()`, `src/pck.rs:108-113()`]

### dir_offset
An absolute offset (`dir_offset`) pointing directly to the file table (directory) within the containing file [src/pck.rs:44-45()]. It allows direct indexing of entries without sequential scanning [src/pck.rs:115-121()].

Sources: [`src/pck.rs:44-45()`, `src/pck.rs:115-121()`]

### PACK_* flags
Bitmask flags defined in pack and file headers. Pack-level flags include `PACK_DIR_ENTCRYPTED` (`1 << 0`), `PACK_REL_FILEBASE` (`1 << 1`), and `PACK_SPARSE_BUNDLE` (`1 << 2`) [src/pck.rs:18-23()]. File-level flags include `PACK_FILE_ENCRYPTED` (`1 << 0`), `PACK_FILE_REMOVAL` (`1 << 1`), and `PACK_FILE_DELTA` (`1 << 2`) [src/pck.rs:25-30()].

Sources: [`src/pck.rs:18-30()`]

### Sparse Bundle
A pack format flag (`PACK_SPARSE_BUNDLE`) typically encountered in mobile (Android/iOS) or segmented exports, indicating that file chunks or entries may be non-contiguous or lazily mapped [src/pck.rs:23()].

Sources: [`src/pck.rs:22-24()`]

```mermaid
graph TD
    A["ContainerBinary"] --> B["PckHeader"]
    B -->|Contains| C["PACK_DIR_ENCRYPTED"]
    B -->|Contains| D["PACK_REL_FILEBASE"]
    B -->|Contains| E["PACK_SPARSE_BUNDLE"]
    B -->|PointsTo| F["file_base"]
    B -->|PointsTo| G["dir_offset"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Pack Header Flag Layout and Code Entities.*

Sources: [`src/pck.rs:18-46()`]

---

## Cryptography and Key Recovery

### FileAccessEncrypted
Godot engine's internal subsystem responsible for reading and writing encrypted files and directories using AES-256-CFB. `gore` mimics this decryption scheme during pack inspection and extraction.

Sources: [`src/crypto.rs:1-10()`, `src/keyfind.rs:7-11()`]

### Oracle
A structural validation mechanism (`Oracle`) that evaluates candidate cryptographic keys against encrypted file table headers [src/pck.rs:35-42()]. Because the first decrypted blocks must yield a valid path length and path string, the pack itself acts as a zero-false-positive oracle during parallel brute-force searches [src/keyfind.rs:7-11(), `src/keyfind.rs:45-51()`].

Sources: [`src/keyfind.rs:7-12()`, `src/keyfind.rs:35-51()`]

### Tiers
Strictness levels (`Tier`) applied by the `Oracle` when inspecting decrypted plaintexts (`Strict`, `Loose`, `Weak`, `Utf8`) [src/keyfind.rs:20-33()]. They govern allowed byte ranges and path start conditions during key recovery scans [src/keyfind.rs:75-103()].

Sources: [`src/keyfind.rs:20-33()`, `src/keyfind.rs:75-103()`]

```mermaid
graph TD
    A["EncryptedBlob"] --> B["Oracle::new"]
    B --> C["Oracle::test"]
    C --> D["Tier::Strict"]
    C --> E["Tier::Loose"]
    C --> F["Tier::Weak"]
    C --> G["Tier::Utf8"]
    D --> H["KeyHitValidation"]
    E --> H
    F --> H
    G --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Oracle and Tier Evaluation Flow.*

Sources: [`src/keyfind.rs:35-104()`]

---

## Tooling and Project Recovery

### GDRE Tools
The upstream backend project (`gdsdecomp`) integrated via CLI invocation to handle full Godot project recovery, including script decompilation and texture conversion [README.md:14-15(), `README.md:117-126()`].

Sources: [`README.md:11-15()`, `README.md:117-126()`]

### GDExtension
Godot's native plugin architecture. Games often ship compiled dynamic libraries (`.dll`, `.so`, `.dylib`) for specific plugins like FMOD, Spine, or Sentry [README.md:138-141()]. `gore plugins` restores or downloads missing platform libraries [README.md:138-140()].

Sources: [`README.md:138-141()`]

### Hardened Engines
Binaries that have undergone symbol stripping, section obfuscation, or custom packing. `gore` addresses these via relaxed header parsing (`parse_relaxed`) and multi-pass parallel chunk scanning [src/pck.rs:67-69(), `src/keyfind.rs:125-139()`].

Sources: [`src/pck.rs:67-69()`, `src/keyfind.rs:125-139()`]

### EditorSpec
The target specification ensuring that recovered projects are opened with the correct Godot editor version and runtime variant (such as the .NET build for C# games) [README.md:141-144()].

Sources: [`README.md:141-144()`]

### DLC Merge
A multi-pack combination workflow where expansion packs or patches (`dlc.pck`) are extracted first, followed by the base pack (`game.pck`), ensuring authoritative project settings (`project.binary`) take precedence [README.md:181-189()].

Sources: [`README.md:181-189()`]