<!-- source: DeepWiki mcp.deepwiki.com · repo ATRAPSLLC/dotscope · page 7 Assembly Modification and Writing · fetched 2026-11-16 -->

# Assembly Modification and Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dotscope/src/cilassembly/cleanup/compaction.rs](dotscope/src/cilassembly/cleanup/compaction.rs)
- [dotscope/src/cilassembly/mod.rs](dotscope/src/cilassembly/mod.rs)
- [dotscope/src/cilassembly/writer/generator.rs](dotscope/src/cilassembly/writer/generator.rs)
- [dotscope/src/cilassembly/writer/heaps/streaming.rs](dotscope/src/cilassembly/writer/heaps/streaming.rs)

</details>



The assembly modification and writing layer of dotscope enables type-safe, efficient mutation of .NET assemblies, cleanup of unreferenced metadata, and complete regeneration of valid PE/ECMA-335 binaries. This infrastructure is anchored by [`dotscope/src/cilassembly/mod.rs`](dotscope/src/cilassembly/mod.rs:1-165), which wraps an immutable [`crate::metadata::cilassemblyview::CilAssemblyView`] with a copy-on-write change tracking layer.

The modification pipeline spans three primary domains: change tracking and high-level builders, semantic cleanup and compaction, and streaming PE regeneration.

```mermaid
graph TD
    subgraph "Assembly Modification Architecture"
        CA["CilAssembly (dotscope/src/cilassembly/mod.rs)"] --> AC["AssemblyChanges (dotscope/src/cilassembly/changes)"]
        AC --> CE["Cleanup Engine (dotscope/src/cilassembly/cleanup)"]
        CE --> PG["PeGenerator (dotscope/src/cilassembly/writer/generator.rs)"]
        PG --> SW["Streaming Heaps (dotscope/src/cilassembly/writer/heaps/streaming.rs)"]
    end
```
Sources: `dotscope/src/cilassembly/mod.rs:1-165`, `dotscope/src/cilassembly/writer/generator.rs:1-105`, `dotscope/src/cilassembly/writer/heaps/streaming.rs:1-50`

---

## 7.1 Change Tracking and Builders

The change tracking subsystem utilizes copy-on-write semantics to avoid duplicating untouched assembly data. Original metadata heaps (`#Strings`, `#Blob`, `#GUID`, `#US`) and tables are accessed via the immutable view, while modifications are captured chronologically inside `AssemblyChanges`. High-level structural builders (such as `MethodBuilder` and `ClassBuilder`) abstract away low-level RID allocation and signature encoding.

For details on heap additions, table row edits, change models, and high-level injection APIs, see [Change Tracking and Builders](#7.1).

```mermaid
graph LR
    UserAPI["MethodBuilder / ClassBuilder"] --> CilAssembly["CilAssembly (dotscope/src/cilassembly/mod.rs)"]
    CilAssembly --> Changes["AssemblyChanges"]
    Changes --> Heaps["HeapChanges & TableModifications"]
```
Sources: `dotscope/src/cilassembly/mod.rs:1-165`

---

## 7.2 Cleanup Engine

Assemblies undergoing deobfuscation or automated modification often accumulate orphaned types, dead methods, and unreferenced heap entries. The cleanup engine analyzes reachability from root metadata tokens, propagates cascades to remove dependent dead items, and compacts metadata heaps. Heap compaction routines coordinate with stream writers to prune unreferenced data while handling complex ECMA-335 offset constraints like substring references.

For details on `CleanupRequest`, `CleanupStats`, reachability analysis, orphan cascade removal, and heap compaction, see [Cleanup Engine](#7.2).

```mermaid
graph TD
    Assembly["CilAssembly (dotscope/src/cilassembly/mod.rs)"] --> CleanupReq["CleanupRequest"]
    CleanupReq --> Reachability["Reachability Analysis"]
    Reachability --> Cascade["Orphan Cascade Removal"]
    Cascade --> Compaction["mark_unreferenced_heap_entries (dotscope/src/cilassembly/cleanup/compaction.rs)"]
```
Sources: `dotscope/src/cilassembly/cleanup/compaction.rs:1-115`

---

## 7.3 PE Writer and Fixups

Once mutations and cleanups are finalized, [`PeGenerator`](dotscope/src/cilassembly/writer/generator.rs:1-182) serializes the assembly back into a valid PE/COFF file. The writer adopts a streaming approach using [`WriteContext`](dotscope/src/cilassembly/writer/context.rs) where headers, sections, streams, and method bodies are written sequentially. Forward-referenced offsets, placeholder RVAs, data directories, and PE checksums are resolved during a final fixup pass.

For details on streaming generation, heap deduplication, section table reconstruction, and COR20 header fixups, see [PE Writer and Fixups](#7.3).

```mermaid
graph TD
    Gen["PeGenerator (dotscope/src/cilassembly/writer/generator.rs)"] --> WriteCtx["WriteContext"]
    WriteCtx --> Stream["stream_strings_heap (dotscope/src/cilassembly/writer/heaps/streaming.rs)"]
    Stream --> Fixups["apply_all_fixups"]
```
Sources: `dotscope/src/cilassembly/writer/generator.rs:1-83`, `dotscope/src/cilassembly/writer/heaps/streaming.rs:1-100`

---

