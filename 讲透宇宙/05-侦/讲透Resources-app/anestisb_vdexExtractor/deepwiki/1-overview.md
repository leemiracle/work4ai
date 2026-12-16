<!-- source: DeepWiki mcp.deepwiki.com · repo anestisb/vdexExtractor · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/vdexExtractor.c](src/vdexExtractor.c)

</details>



This page introduces `vdexExtractor`: what it does, why it exists, the key terminology required to understand it, and a high-level map of the codebase modules and how they relate to each other.

For build instructions see [Building and Installation](#1.1). For CLI flag reference see [Command-Line Reference](#1.2). For architecture details see [Architecture](#2).

---

## What vdexExtractor Does

`vdexExtractor` is a command-line tool that reads Android **Vdex** files and extracts the **DEX** bytecode they contain, reversing the bytecode optimizations (quickening) that the ART runtime applied at install time. The output is standard `.dex` or `.cdex` files that can be analyzed with standard Android reverse engineering tools.

The tool provides three primary operational modes:

| Mode | Flag | Description |
|---|---|---|
| DEX extraction | *(default)* | Unquicken and write out all DEX files embedded in a Vdex |
| API level query | `--get-api` | Print the Android API level corresponding to the Vdex version |
| Checksum update | `--new-crc=<path>` | Patch location checksums inside a Vdex file |

Two optional augmentations can be applied during extraction:

| Flag | Effect |
|---|---|
| `--deps` | Dump the VerifierDeps section (classpath resolution records) |
| `--dis` | Enable the integrated DEX bytecode disassembler |
| `--no-unquicken` | Skip decompilation; only walk and optionally disassemble |

---

## Key Terminology

| Term | Meaning |
|---|---|
| **ART** | Android Runtime — the virtual machine that executes DEX bytecode on Android devices |
| **dex2oat** | ART's ahead-of-time compiler; produces `.oat` and `.vdex` files from `.dex` input |
| **Vdex** | *Verified DEX* — a container file format introduced in Android 8.0 (API 26) that stores the original DEX bytecode alongside quickening data and verifier dependencies |
| **DEX** | Dalvik Executable bytecode format; the portable bytecode executed by ART |
| **Compact DEX (CDex)** | An ART-internal DEX variant introduced in Android 9 (API 28) that compacts method headers and deduplicates shared data across multi-dex files |
| **Quickening** | A dex-to-dex optimization pass that replaces general opcodes with faster "quick" variants (e.g. `IGET` → `IGET_QUICK`) that embed resolved vtable offsets or field offsets directly, avoiding repeated resolution at runtime |
| **Unquickening** | The reverse process: restoring quickened opcodes back to their original portable forms using the `QuickeningInfo` blob stored in the Vdex file |
| **VerifierDeps** | A section of the Vdex file that records the outcomes of ART's `MethodVerifier` — which classes, fields, and methods were resolved from the classpath and with what access flags — enabling fast re-verification on subsequent boots |
| **OAT** | ART's native-code container; prior to Vdex, OAT files embedded the DEX. Since API 26, DEX lives in Vdex and OAT holds only native machine code |

---

## Supported Vdex Versions

The Vdex file format has changed across Android releases. `vdexExtractor` handles all known versions:

| Vdex Version | Android API | Android Release |
|---|---|---|
| 006 | API 26 | Android 8.0 Oreo |
| 010 | API 27 | Android 8.1 Oreo |
| 019 | API 28 | Android 9 Pie |
| 021 | API 29 | Android 10 Q |

Version detection is performed at runtime by `vdexApi_initEnv` in [src/vdex_api.c]() by inspecting the magic bytes at the start of the file.

---

## Codebase Module Map

The following diagram maps every major module to its source file and shows primary dependency relationships.

**Figure 1 — Source file dependency graph**

```mermaid
graph TD
    CLI["CLI / User"]

    subgraph entrypoint ["Entry Point"]
        main["vdexExtractor.c\nmain()"]
    end

    subgraph dispatch ["Version Dispatch"]
        vdex_api["vdex_api.c\nvdexApi_initEnv()\nvdex_api_env_t"]
    end

    subgraph parsers ["Per-Version Vdex Parsers"]
        v006["vdex_006.c"]
        v010["vdex_010.c"]
        v019["vdex_019.c"]
        v021["vdex_021.c"]
    end

    subgraph backends ["Processing Backends"]
        b006["vdex_backend_006.c"]
        b010["vdex_backend_010.c"]
        b019["vdex_backend_019.c"]
    end

    subgraph decompilers ["Unquickening Decompilers"]
        d006["vdex_decompiler_006.c"]
        d010["vdex_decompiler_010.c"]
        d019["vdex_decompiler_019.c"]
        hashset["hashset.c"]
    end

    subgraph dex ["DEX Layer"]
        dex_c["dex.c"]
        dex_instr["dex_instruction.c"]
        dex_list["dex_instruction_list.h"]
    end

    subgraph infra ["Infrastructure"]
        utils["utils.c"]
        log_c["log.c"]
        out_writer["out_writer.c"]
        common_h["common.h"]
    end

    CLI --> main
    main --> vdex_api
    main --> utils
    main --> log_c
    main --> common_h

    vdex_api --> v006
    vdex_api --> v010
    vdex_api --> v019
    vdex_api --> v021

    v006 --> b006
    v010 --> b010
    v019 --> b019

    b006 --> d006
    b010 --> d010
    b019 --> d019
    d019 --> hashset

    b006 --> dex_c
    b010 --> dex_c
    b019 --> dex_c
    b006 --> out_writer
    b010 --> out_writer
    b019 --> out_writer

    dex_c --> dex_instr
    dex_instr --> dex_list
```

Sources: [src/vdexExtractor.c:1-288](), [README.md:1-60]()

---

## Processing Pipeline

The following diagram traces a single `.vdex` file from disk read to `.dex` output, naming the specific functions involved at each stage.

**Figure 2 — Single-file processing pipeline**

```mermaid
flowchart TD
    A["Input: .vdex file path"]
    B["utils_mapFileToRead()\nmmap file into u1* buffer"]
    C["vdexApi_initEnv()\nprobe magic bytes\npopulate vdex_api_env_t vtable"]
    D["pVdex->dumpHeaderInfo(buf)\nlog Vdex header fields"]
    E{"--deps?"}
    F["pVdex->dumpDepsInfo(buf)\nparse VerifierDeps section"]
    G{"--no-unquicken?"}
    H["vdex_NNN_GetQuickeningInfo()\nextract quickening blob"]
    I["per-class loop\ndex_getClassDef()"]
    J["per-method loop\ndex_readClassDataMethod()\ndex_getCodeItemInfo()"]
    K["dex_unhideAccessFlags()\nrestore hidden API flags"]
    L["QuickeningInfoIt / compact offset\nlookup quickening data for code item"]
    M["vdex_decompiler_NNN_decompile()\nrewrite quickened opcodes\nvia dexInstr_SetOpcode / SetVRegB"]
    N["walk only\nvdex_decompiler_NNN_walk()"]
    O{"CDex?"}
    P["reconstruct shared data section\nadjust dataOff + fileSize"]
    Q["dex_repairDexCRC()\nrecompute Adler-32"]
    R["outWriter_DexFile()\nwrite .dex or .cdex"]
    S["Output: extracted DEX file"]

    A --> B --> C --> D --> E
    E -- "Yes" --> F --> G
    E -- "No" --> G
    G -- "No (default)" --> H --> I --> J --> K --> L --> M --> O
    G -- "Yes" --> N --> S
    O -- "Yes" --> P --> Q --> R --> S
    O -- "No" --> Q
```

Sources: [src/vdexExtractor.c:219-270](), [README.md:59-237]()

---

## Module Responsibilities

The table below summarises each source file's single responsibility within the tool.

| Source File | Role |
|---|---|
| `src/vdexExtractor.c` | Entry point: argument parsing, file loop orchestration, mode dispatch |
| `src/vdex_api.c` | Version detection and `vdex_api_env_t` vtable population |
| `src/vdex_006.c`, `vdex_010.c`, `vdex_019.c`, `vdex_021.c` | Per-version Vdex header parsing, section boundary calculation, VerifierDeps/QuickeningInfo extraction |
| `src/vdex_backend_006.c`, `_010.c`, `_019.c` | Per-version `process()` implementation: class/method iteration, quickening lookup, CDex reconstruction, CRC repair, file write |
| `src/vdex_decompiler_006.c`, `_010.c`, `_019.c` | Quickened-opcode rewrite logic per version |
| `src/dex.c` | DEX/CDex header parsing, accessor functions, CRC computation |
| `src/dex_instruction.c` | Opcode decode/encode, operand accessors, instruction sizing |
| `src/dex_instruction_list.h` | Static opcode name and descriptor tables |
| `src/hashset.c` | Hash set used by the 019 backend for code item deduplication |
| `src/utils.c` | File I/O (`mmap`), directory scanning, memory allocation wrappers |
| `src/log.c` | Levelled logging, TTY color, log file routing |
| `src/out_writer.c` | Output filename construction, `.dex`/`.cdex`/`.vdex` file write |
| `src/common.h` | Shared types (`u1`–`u8`), `runArgs_t`, `infiles_t`, `CHECK` macros |
| `scripts/extract-apps-from-device.sh` | ADB-based extraction of Vdex/OAT/APK from a connected device |
| `scripts/update-vdex-location-checksums.sh` | Automates `--new-crc` checksum patching from an APK |
| `tools/deodex/run.sh` | Bulk deodex workflow: `vdexExtractor` + `compact_dex_converter` |

Sources: [src/vdexExtractor.c:23-31](), [README.md:288-348]()

---

## Key Data Structures

Three structures carry state across the entire tool.

| Structure | Defined In | Purpose |
|---|---|---|
| `runArgs_t` | `src/common.h` | Holds all parsed CLI flags for a single run (output dir, mode flags, etc.) |
| `infiles_t` | `src/common.h` | Holds the resolved list of input file paths and their count |
| `vdex_api_env_t` | `src/vdex_api.h` | Vtable populated by `vdexApi_initEnv`; carries three function pointers — `dumpHeaderInfo`, `dumpDepsInfo`, and `process` — pointing to the correct per-version implementations |

The `vdex_api_env_t` vtable is the central abstraction that decouples the entry point from version-specific logic. Once `vdexApi_initEnv` has inspected the magic bytes and populated the vtable, all subsequent processing proceeds through the three function pointers without any further version checks. See [Architecture](#2) and [Vdex Version Dispatch](#2.2) for details.

**Figure 3 — Runtime data flow between key structures**

```mermaid
flowchart LR
    main["main()\nvdexExtractor.c"]

    subgraph structs ["Shared State"]
        runargs["runArgs_t\n(pRunArgs)"]
        infiles["infiles_t\n(pFiles)"]
        apienv["vdex_api_env_t\n(pVdex)"]
    end

    subgraph vtable ["vdex_api_env_t function pointers"]
        dhi["dumpHeaderInfo()"]
        ddi["dumpDepsInfo()"]
        proc["process()"]
    end

    subgraph impls ["Per-Version Implementations"]
        v006i["vdex_006_dumpHeaderInfo()\nvdex_006_dumpDepsInfo()\nvdex_backend_006_process()"]
        v010i["vdex_010_dumpHeaderInfo()\nvdex_010_dumpDepsInfo()\nvdex_backend_010_process()"]
        v019i["vdex_019_dumpHeaderInfo()\nvdex_019_dumpDepsInfo()\nvdex_backend_019_process()"]
    end

    main -- "populates" --> runargs
    main -- "populates via utils_init()" --> infiles
    main -- "populates via vdexApi_initEnv()" --> apienv

    apienv --> dhi
    apienv --> ddi
    apienv --> proc

    dhi -- "version 006" --> v006i
    ddi -- "version 010" --> v010i
    proc -- "version 019" --> v019i
```

Sources: [src/vdexExtractor.c:64-90](), [src/vdexExtractor.c:219-270]()

---

## Relationship to Android's ART Runtime

When `dex2oat` compiles an application at install time, it:

1. Applies **dex-to-dex optimizations** (quickening) to the DEX bytecode — replacing generic opcodes with faster variants that embed resolved offsets.
2. Stores the **original DEX bytecode plus the quickening index** inside a `.vdex` file.
3. Stores the **compiled native code** inside a paired `.oat` file.

Because the quickening data is always present in the Vdex container, `vdexExtractor` can fully reverse the transformation without needing to build `libart` or access the full AOSP source tree. This is the core design premise of the tool.

Sources: [README.md:59-74](), [README.md:239-255]()

---

## Further Reading

| Topic | Page |
|---|---|
| Building from source | [Building and Installation](#1.1) |
| All CLI flags | [Command-Line Reference](#1.2) |
| Module layering and data structures | [Architecture](#2) |
| DEX and CDex file format | [DEX and CDEX File Format](#3) |
| Per-version Vdex processing | [Vdex File Processing](#4) |
| Unquickening internals | [Unquickening Decompiler](#4.3) |
| VerifierDeps section | [Verified Dependencies](#4.4) |
| Device extraction script | [Device Extraction Script](#6.1) |
| Bulk deodex tool | [Bulk Deodex Tool](#6.3) |

---

