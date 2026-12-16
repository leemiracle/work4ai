<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · extra page Fork Catalog, Scratch Templates and objdiff · fetched 2026-11-16 -->

# Fork Catalog, Scratch Templates and objdiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/forks/catalog.py](src/decompnet/forks/catalog.py)
- [src/decompnet/forks/csource.py](src/decompnet/forks/csource.py)
- [src/decompnet/forks/datadiff.py](src/decompnet/forks/datadiff.py)
- [src/decompnet/forks/ds_template/tools/configure.py](src/decompnet/forks/ds_template/tools/configure.py)
- [src/decompnet/forks/ds_template/tools/ninja_syntax.py](src/decompnet/forks/ds_template/tools/ninja_syntax.py)
- [src/decompnet/forks/ds_template/tools/same.py](src/decompnet/forks/ds_template/tools/same.py)
- [src/decompnet/forks/ghidra_scripts/DecompWtfExport.java](src/decompnet/forks/ghidra_scripts/DecompWtfExport.java)
- [src/decompnet/forks/literals.py](src/decompnet/forks/literals.py)
- [src/decompnet/forks/objdiff.py](src/decompnet/forks/objdiff.py)
- [src/decompnet/forks/scratch_dsd.py](src/decompnet/forks/scratch_dsd.py)
- [src/decompnet/forks/scratch_dtk.py](src/decompnet/forks/scratch_dtk.py)
- [src/decompnet/scoring.py](src/decompnet/scoring.py)
- [tests/test_ds_rom_check.py](tests/test_ds_rom_check.py)
- [tests/test_dtksplits.py](tests/test_dtksplits.py)
- [tests/test_fork_link.py](tests/test_fork_link.py)
- [tests/test_forks.py](tests/test_forks.py)

</details>



This page details the implementation of public decompilation cataloging, project scratch template generation (GameCube/Wii via `scratch_dtk` and DS via `scratch_dsd`), contributor layout parsing via `dtksplits`, diffing integration through `objdiff`, and data/literal analysis tools (`datadiff`, `literals`, `csource`, and Ghidra export scripts).

---

## 1. Public Decompilation Catalog and Normalization

The public repository listing module provides cached project normalization for community decompilation projects previously indexed by decomp.dev (`[src/decompnet/forks/catalog.py:1-5]`). 

When decomp.dev retired its directory endpoint, local installs transitioned to relying on cached metadata or direct repository URL referencing (`[src/decompnet/forks/catalog.py:3-5]`). The normalization function extracts platforms, match percentages, function counts, and commit timestamps, sorting them by recent activity (`[src/decompnet/forks/catalog.py:19-32]`).

```mermaid
graph TD
    A["Catalog Cache file" / "cache: Path"] -->|read_text| B["normalize()" / "src/decompnet/forks/catalog.py:19"]
    B --> C["PLATFORMS Map" / "src/decompnet/forks/catalog.py:12"]
    B --> D["Sorted Project List" / "src/decompnet/forks/catalog.py:31"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/catalog.py:1-52]()*

---

## 2. Scratch Project Templates (`scratch_dtk` and `scratch_dsd`)

When initializing decompilation projects from scratch for custom ROMs, `decomp.wtf` deploys architecture-specific project generator engines: `scratch_dtk.py` for GameCube/Wii (`dtk-template`) and `scratch_dsd.py` for Nintendo DS (`ds-decomp`).

### GameCube and Wii (`scratch_dtk`)
`scratch_dtk` parses DOL programs and disc images (ISO, GCM, RVZ, WIA, WBFS, CISO, GCZ) using decomp-toolkit (`dtk`) (`[src/decompnet/forks/scratch_dtk.py:37-103]`). It handles:
- VFS extraction (`[src/decompnet/forks/scratch_dtk.py:111-149]`).
- CodeWarrior linker fallback mechanics via `_next_linker()` when internal linker errors or binary mismatches occur (`[src/decompnet/forks/scratch_dtk.py:56-73]`).
- Comment version mapping based on CodeWarrior compiler revisions (`[src/decompnet/forks/scratch_dtk.py:41-53]`).

### Nintendo DS (`scratch_dsd`)
`scratch_dsd` extracts DS ROM headers, validates ARM9 programs and overlays, and partitions code segments into manageable unit files (~4 KiB each) to fit agent context windows (`[src/decompnet/forks/scratch_dsd.py:46-162]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        GC["GameCube / Wii ROM"]
        DS["Nintendo DS ROM (.nds)"]
    end

    subgraph "Code Entity Space"
        GC -->|"disc_id()"| A["src/decompnet/forks/scratch_dtk.py:121"]
        DS -->|"is_nds()"| B["src/decompnet/forks/scratch_dsd.py:46"]
        A --> C["_dtk()" / "src/decompnet/forks/scratch_dtk.py:106"]
        B --> D["_modules()" / "src/decompnet/forks/scratch_dsd.py:123"]
        C --> E["ForkProject Initialization"]
        D --> E
    end

    style GC fill:#fff,stroke:#333,stroke-width:2px
    style DS fill:#fff,stroke:#333,stroke-width:2px
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/scratch_dtk.py:1-149](), [src/decompnet/forks/scratch_dsd.py:1-166]()*

---

## 3. Contributor Layout Parsing (`dtksplits`)

The `dtksplits` module facilitates round-trip parsing and manipulation of `splits.txt` and `configure.py` files in dtk-template projects (`[tests/test_dtksplits.py:1-7]`).

Key capabilities include:
- `Splits.parse()` and `Splits.render()` for section layout management (`[tests/test_dtksplits.py:51-54]`).
- Library collection parsing via `dtksplits.libs()` (`[tests/test_dtksplits.py:58-61]`).
- Automatic object insertion into neighbor libraries matching neighboring compilation flags via `dtksplits.add_objects()` (`[tests/test_dtksplits.py:64-70]`).
- Section deduplication (`_unique_sections`) and overlapping function resolution (`_overlap_hint`) (`[tests/test_dtksplits.py:82-116]`).

*Sources: [tests/test_dtksplits.py:1-139]()*

---

## 4. Objdiff Integration and Binary Diffing

`decomp.wtf` uses `objdiff-cli` as its core diff engine across all supported architectures (`[src/decompnet/forks/objdiff.py:1-3]`). 

### Key Classes and Functions
- `report(project, out)`: Generates progress reports (`objdiff report.proto` JSON), handling missing target/base objects gracefully (`[src/decompnet/forks/objdiff.py:50-70]`).
- `FunctionDiff`: Dataclass capturing match percentages, instruction rows (`(marker, target, base)`), unit scores, renamed symbols, and literal mismatches (`[src/decompnet/forks/objdiff.py:73-107]`).
- `REPORT_OPTIONS`: Strict default flags ensuring consistent progress measurement (`functionRelocDiffs: none`, `combineDataSections: true`, `ppc.calculatePoolRelocations: false`) (`[src/decompnet/forks/objdiff.py:18-23]`).

```mermaid
graph TD
    A["objdiff.json Config" / "src/decompnet/forks/objdiff.py:56"] --> B["objdiff report generate" / "src/decompnet/forks/objdiff.py:59"]
    B --> C["JSON Report Output" / "src/decompnet/forks/objdiff.py:60"]
    C --> D["FunctionDiff Dataclass" / "src/decompnet/forks/objdiff.py:74"]
    D --> E["Match Validation" / "src/decompnet/forks/objdiff.py:88"]
    D --> F["Literal Check" / "src/decompnet/forks/objdiff.py:85"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/objdiff.py:1-147]()*

---

## 5. Data Diffing, Literals and C-Source Manipulation

Once functions match, linking requires matching data sections (constants, strings, tables, globals) (`[src/decompnet/forks/datadiff.py:1-9]`).

### `datadiff` and `literals`
- `datadiff.compare()` reads target and base ELF objects directly, ignoring debug sections and aligning symbols to compare item keys and relocation pointers (`[src/decompnet/forks/datadiff.py:22-121]`).
- `literals.py` detects constant discrepancies (e.g., float vs double precision, precise immediate values) even when instruction disassembly matches (`[src/decompnet/forks/objdiff.py:85-96]`).
- `csource.py` manages function extraction and insertion within C source files during agent editing iterations (`[tests/test_forks.py:57-58]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Linker Failure / Unmatched Data"]
        NL2["Instruction Match but Data Mismatch"]
    end

    subgraph "Code Entity Space"
        NL1 --> A["datadiff.compare()" / "src/decompnet/forks/datadiff.py:97"]
        NL2 --> B["FunctionDiff.literals" / "src/decompnet/forks/objdiff.py:85"]
        A --> C["_items()" / "src/decompnet/forks/datadiff.py:53"]
        B --> D["literals_note()" / "src/decompnet/forks/objdiff.py:91"]
    end

    style NL1 fill:#fff,stroke:#333,stroke-width:2px
    style NL2 fill:#fff,stroke:#333,stroke-width:2px
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/datadiff.py:1-122]*, [src/decompnet/forks/objdiff.py:73-96]()*

---

## 6. Tooling and Exporters

### Ghidra Integration
The repository supplies `DecompWtfExport.java` under `src/decompnet/forks/ghidra_scripts/` to export function signatures, symbols, and annotations from Ghidra into a layout ingestible by `decomp.wtf`.

### DS Template Tooling
The DS template includes helper utilities like `tools/same.py`, which validates rebuilt ROM byte-for-byte compatibility against baseroms, reporting exact differences across headers, ARM programs, overlays, and file allocation tables (`[src/decompnet/forks/ds_template/tools/same.py:1-144]`). `tools/configure.py` handles ninja build file generation for the DS target environment (`[src/decompnet/forks/ds_template/tools/configure.py:1-118]`).

*Sources: [src/decompnet/forks/ds_template/tools/same.py:1-144]*, [src/decompnet/forks/ds_template/tools/configure.py:1-117]()*

---

