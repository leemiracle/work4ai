<!-- source: DeepWiki mcp.deepwiki.com · repo boricj/ghidra-delinker-extension · page 2 Relocation Data Model · fetched 2026-11-16 -->

# Relocation Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java)
- [src/main/java/ghidra/program/model/relocobj/Relocation.java](src/main/java/ghidra/program/model/relocobj/Relocation.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java](src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java)
- [src/main/java/ghidra/program/model/relocobj/RelocationTable.java](src/main/java/ghidra/program/model/relocobj/RelocationTable.java)

</details>



## Purpose and Scope

The relocation data model (`ghidra.program.model.relocobj`) provides the internal representation for synthesized relocations within the `ghidra-delinker-extension`. When the analyzer processes a stripped binary, it identifies instructions and data references that depend on absolute addresses or symbol positions, converting them into explicit relocation entries. This page serves as a high-level overview of the relocation data structures, storage registries, supported types, and user interface components. 

For deep technical details, refer to the respective child pages:
- [RelocationTable Registry](#2.1)
- [Relocation Types](#2.2)
- [Relocation Table UI Plugin](#2.3)

```mermaid
graph TD
    Program["Program"] -->|Managed via singletons map| RelTable["RelocationTable<br/>src/main/java/ghidra/program/model/relocobj/RelocationTable.java"]
    RelTable -->|Stores in TreeMap| Rel["Relocation Interface<br/>src/main/java/ghidra/program/model/relocobj/Relocation.java"]
    Rel --> Abs["RelocationAbsolute"]
    Rel --> RelPC["RelocationRelativePC<br/>src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java"]
    Rel --> HiLow["RelocationHighPair / RelocationLowPair"]
    Rel --> MIPS["RelocationMIPS26"]
    RelTable --> Builders["Relocation Table Builders<br/>src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java"]
```
*Figure 1: High-level architecture of the relocation data model bridging natural concepts to core code classes.*

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java`, `src/main/java/ghidra/program/model/relocobj/Relocation.java`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java`

---

## 2.1. RelocationTable Registry

The `RelocationTable` class acts as a per-program singleton repository that stores and organizes all synthesized `Relocation` objects. Relocations are maintained in address-ordered storage using a `TreeMap<Address, Relocation>` to allow efficient range queries, ceiling key lookups, and address set filtering [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:33-45].

The registry provides factory methods (`addAbsolute`, `addRelativePC`, `addHighPair`, `addLowPair`, `addMIPS26`) to construct and register various relocation types while validating against conflicting entries [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:163-210]. Tables can be cleared globally or queried across specific `AddressSetView` ranges [src/main/java/ghidra/program/model/relocobj/RelocationTable.java:47-115].

For details, see [RelocationTable Registry](#2.1).

```mermaid
graph TD
    Lookup["RelocationTable.get(Program)"] --> Singletons["singletons Map<Long, RelocationTable>"]
    Singletons --> Table["RelocationTable instance"]
    Table --> TreeMap["relocations TreeMap<Address, Relocation>"]
    TreeMap --> AddMethods["addAbsolute / addRelativePC / addHighPair"]
```
*Figure 2: RelocationTable registry retrieval and storage workflow.*

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java`

---

## 2.2. Relocation Types

All relocation varieties implement the core `Relocation` interface or extend bitmask-oriented base classes such as `AbstractRelocationBitmask` [src/main/java/ghidra/program/model/relocobj/Relocation.java:18-36, src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:18]. 

Supported relocation categories include:
- **Absolute**: Direct address references with specific widths and bitmasks (e.g., `IMAGE_REL_AMD64_ADDR32` / `ADDR64`) [src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:48-79].
- **RelativePC**: Position-independent references supporting instruction-relative offsets, transparency flags, and trailing byte counts (such as MSVC `IMAGE_REL_AMD64_REL32_N` variants where reference points follow immediate trailing bytes) [src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java:58-68, src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java:85-127].
- **High/Low Pairs & MIPS26**: Specialized split-immediate and architecture-specific bitfield relocations for architectures like MIPS.

For details, see [Relocation Types](#2.2).

Sources: `src/main/java/ghidra/program/model/relocobj/Relocation.java`, `src/main/java/ghidra/program/model/relocobj/RelocationRelativePC.java`, `src/main/java/ghidra/app/util/exporter/coff/relocs/X86_64_CoffRelocationTableBuilder.java`

---

## 2.3. Relocation Table UI Plugin

To assist analysts in visualizing and auditing synthesized relocations, the extension includes a dedicated user interface component. The Relocation Table UI Plugin provides a tabular provider view backed by a custom table model and row mappers. It interacts directly with the `RelocationTable` registry to display active relocations, their target symbols, addresses, types, and addends across the current program workspace.

For details, see [Relocation Table UI Plugin](#2.3).

Sources: `src/main/java/ghidra/program/model/relocobj/RelocationTable.java`

---

