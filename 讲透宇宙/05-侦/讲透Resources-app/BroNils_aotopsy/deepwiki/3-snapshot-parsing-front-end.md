<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 3 Snapshot Parsing Front-End · fetched 2026-11-16 -->

# Snapshot Parsing Front-End

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/fill.go](internal/cluster/fill.go)
- [internal/cluster/funckind_sdk_test.go](internal/cluster/funckind_sdk_test.go)
- [internal/cluster/instancefill_test.go](internal/cluster/instancefill_test.go)
- [internal/snapshot/version.go](internal/snapshot/version.go)

</details>



## Purpose and Scope

The Snapshot Parsing Front-End is responsible for ingesting raw `libapp.so` ELF containers, extracting snapshot regions, identifying the target Dart version and build configuration, and parsing the complex clustered object graph. It bridges the gap between binary artifacts on disk and structured internal Go representations of Dart classes, functions, code objects, and object pools. 

For deep technical dives into individual phases, refer to the child sections linked below:
- [ELF and Snapshot Extraction](#3.1)
- [Cluster Deserialization (alloc and fill)](#3.2)
- [Code Image, PC Descriptors and Stack Maps](#3.3)
- [VM Ground Truth: sdk, vmtables, thraudit](#3.4)

```mermaid
graph TD
    A["libapp.so ELF"] --> B["internal/elfx"]
    B --> C["Snapshot Region Extraction"]
    C --> D["snapshot.VersionProfile"]
    D --> E["Cluster Deserialization internal/cluster"]
    E --> F["Object Graph & Code Images"]

    subclass A,B,C,D,E,F nodeStyle
```
*Sources: `internal/snapshot/version.go:15-107`*, `internal/cluster/fill.go:15-73`

---

## 3.1 ELF and Snapshot Extraction

The front-end begins by parsing the ELF container using `internal/elfx` to locate embedded AOT snapshot segments and symbol tables. It extracts the raw snapshot byte stream and detects the Dart version, pointer compression state, and build modes (`BuildProduct`, `BuildRelease`, `BuildDebug`) via `snapshot.VersionProfile` and features string analysis.

For complete details on symbol extraction, section carving, version profiles, and fuzz targets, see [ELF and Snapshot Extraction](#3.1).

*Sources: `internal/snapshot/version.go:15-107`*

---

## 3.2 Cluster Deserialization (alloc and fill)

Object deserialization operates in a strict two-phase census: allocation (`cluster_alloc`) followed by filling (`fillspec` and individual `fill_*` handlers). The front-end parses metadata for classes, functions, instances, pools, strings, and references, mapping raw binary layouts onto structures like `NamedObject` and `FuncTypeInfo`.

```mermaid
graph TD
    G["snapshot.VersionProfile"] --> H["cluster_alloc Phase"]
    H --> I["Fill Phase internal/cluster/fill.go"]
    I --> J["NamedObject & FuncTypeInfo"]
    I --> K["readFillInstance internal/cluster/instancefill_test.go"]

    subclass G,H,I,J,K nodeStyle
```
*Sources: `internal/cluster/fill.go:15-73`*, `internal/cluster/instancefill_test.go:32-80`

For instance fields, unboxed layouts, and class-cluster bitmap associations, see [Cluster Deserialization (alloc and fill)](#3.2).

*Sources: `internal/cluster/fill.go:15-73`*, `internal/cluster/instancefill_test.go:32-80`

---

## 3.3 Code Image, PC Descriptors and Stack Maps

Beyond heap objects, the snapshot contains native code instructions and metadata tables. The front-end slices `CodeImage` structures, extracts instruction tables, decodes `PcDescriptors` via SLEB128, and processes try regions, `CompressedStackMaps`, code source maps, dispatch tables, and receiver slots.

For details on instruction slicing, PC mapping, and stack map decoders, see [Code Image, PC Descriptors and Stack Maps](#3.3).

*Sources: `internal/cluster/fill.go:1-73`*

---

## 3.4 VM Ground Truth: sdk, vmtables, thraudit

To interact correctly with Dart VM execution structures, the front-end relies on `internal/sdk` for register roles and VM predicates, and `internal/vmtables` for versioned `Thread` field offsets, stub names, and dispatch orderings. Thread layout drift is continually audited via extraction tooling like `tools/extract_thr.go`.

For offset tables, stub definitions, and drift-auditing tooling, see [VM Ground Truth: sdk, vmtables, thraudit](#3.4).

*Sources: `internal/snapshot/version.go:36-65`*

---

