<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 6 Filesystem & ROM Formats (zakuro-fs) · fetched 2026-11-16 -->

# Filesystem & ROM Formats (zakuro-fs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-fs/Cargo.toml](crates/zakuro-fs/Cargo.toml)
- [crates/zakuro-fs/src/cia.rs](crates/zakuro-fs/src/cia.rs)
- [crates/zakuro-fs/src/lib.rs](crates/zakuro-fs/src/lib.rs)
- [crates/zakuro/src/library.rs](crates/zakuro/src/library.rs)

</details>



## Purpose and Scope

The `zakuro-fs` crate provides memory-mapped ROM container parsing, archive extraction, compression handling, and a virtual layered filesystem for Nintendo 3DS titles. It handles the structural decoding of physical cartridge dumps, eShop installable archives, executable file systems, and read-only ROM file systems without eagerly reading entire multi-gigabyte images into memory, relying instead on `memmap2::Mmap` via `RomImage` [crates/zakuro-fs/src/lib.rs:85-105]().

This page provides a high-level overview of container formats and filesystem layering. For deep implementation details, see the child pages:
- [Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS](#6.1)
- [Layered FS, Patching & Mods](#6.2)

Sources: [crates/zakuro-fs/src/lib.rs:1-122]()

---

## 6.1 Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS

Nintendo 3DS software distribution relies on several nested container and archive formats. `zakuro-fs` defines specialized parsers for physical cartridge dumps (`Ncsd`), eShop packages (`Cia`), partition headers (`NcchHeader`), executable sections (`ExeFs`), and read-only file hierarchies (`RomFs`). Additionally, compressed executables (such as BLZ-compressed `.code` sections) are decompressed on-the-fly using LZ77 routines.

For complete details on container parsing, BLZ decompression, and diagnostic dump examples, see [Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS](#6.1).

### Container Parsing Architecture

```mermaid
graph TD
    RomImage["RomImage (lib.rs)"] --> NcsdParser["Ncsd (ncsd.rs)"]
    RomImage --> CiaParser["Cia (cia.rs)"]
    NcsdParser --> NcchPart["NcchHeader (ncch.rs)"]
    CiaParser --> NcchPart
    NcchPart --> ExeFsPart["ExeFs (exefs.rs)"]
    NcchPart --> RomFsPart["RomFs (romfs.rs)"]
    ExeFsPart --> Lz77Dec["lz77.rs"]
```
*Figure 1: Relationship between memory-mapped ROM images and underlying container parsers.*

Sources: [crates/zakuro-fs/src/lib.rs:1-17(), crates/zakuro-fs/src/cia.rs:1-124]()

---

## 6.2 Layered FS, Patching & Mods

To support game modifications, custom texture packs, custom code overrides, and translation patches, `zakuro-fs` implements a virtual filesystem overlay through `layered.rs`. This subsystem merges files from a user-supplied external mods directory over the base game's `RomFs` and `ExeFs` structures at runtime. It also incorporates binary patching support via IPS/BPS routines and handles package building utilities via `romfs_build`.

For detailed information on directory layouts, overlay priority rules, and patching mechanics, see [Layered FS, Patching & Mods](#6.2).

### Layered Filesystem and Overlay Architecture

```mermaid
graph TD
    BaseTitle["Title (lib.rs)"] --> BaseRomFs["RomFs (romfs.rs)"]
    BaseTitle --> BaseExeFs["ExeFs (exefs.rs)"]
    ModsDir["External Mods Directory"] --> LayeredOverlay["Layered (layered.rs)"]
    BaseRomFs --> LayeredOverlay
    BaseExeFs --> LayeredOverlay
    PatchEngine["Patch Engine (patch.rs)"] --> LayeredOverlay
```
*Figure 2: Integration of base ROM assets with external modifications and patching structures.*

Sources: [crates/zakuro-fs/src/lib.rs:1-140(), crates/zakuro-fs/src/layered.rs:1-10]()

---

