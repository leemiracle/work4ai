<!-- source: DeepWiki mcp.deepwiki.com · repo anestisb/vdexExtractor · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.h](src/common.h)
- [src/vdexExtractor.c](src/vdexExtractor.c)
- [src/vdex_api.c](src/vdex_api.c)
- [src/vdex_api.h](src/vdex_api.h)

</details>



This page describes the overall module structure of vdexExtractor: how `main()` selects and executes one of three operational modes, the version-dispatch mechanism in `vdex_api`, and the layered dependency chain from the entry point down through per-version parsers, processing backends, decompilers, and the shared DEX layer. It also defines the three primary data structures that carry state across layers: `runArgs_t`, `infiles_t`, and `vdex_api_env_t`.

For details on the DEX/CDEX binary format itself, see [DEX and CDEX File Format](#3). For per-version Vdex parsing internals, see [Per-Version Vdex Parsers](#4.1). For the unquickening logic, see [Unquickening Decompiler](#4.3). For the shared infrastructure (logging, I/O, output writing), see [Infrastructure](#5).

---

## Module Layers

The codebase is organized into five layers. Each layer depends only on layers below it.

**Layer diagram: module dependency stack**

```mermaid
graph TD
    subgraph "Entry Point"
        main["vdexExtractor.c\nmain()"]
    end

    subgraph "Version Dispatch"
        vdex_api["vdex_api.c\nvdex_api_env_t\nvdexApi_initEnv()\nvdexApi_printApiLevel()\nvdexApi_updateChecksums()"]
    end

    subgraph "Per-Version Vdex Layer"
        v006["vdex/vdex_006.c"]
        v010["vdex/vdex_010.c"]
        v019["vdex/vdex_019.c"]
        v021["vdex/vdex_021.c"]
    end

    subgraph "Processing Backends + Decompilers"
        b006["vdex/vdex_backend_006.c"]
        b010["vdex/vdex_backend_010.c"]
        b019["vdex/vdex_backend_019.c"]
        d006["vdex/vdex_decompiler_006.c"]
        d010["vdex/vdex_decompiler_010.c"]
        d019["vdex/vdex_decompiler_019.c"]
    end

    subgraph "Shared DEX Layer"
        dex["dex/dex.c"]
        dex_instr["dex/dex_instruction.c"]
    end

    subgraph "Infrastructure"
        utils["utils.c"]
        log["log.c"]
        out_writer["out_writer.c"]
        common_h["common.h"]
    end

    main --> vdex_api
    main --> utils
    main --> log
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

    b006 --> dex
    b010 --> dex
    b019 --> dex
    b006 --> out_writer
    b010 --> out_writer
    b019 --> out_writer

    dex --> dex_instr
```

Sources: [src/vdexExtractor.c:1-40](), [src/vdex_api.c:1-63](), [src/vdex_api.h:1-38](), [src/common.h:1-104]()

---

## Entry Point: `main()` and the Three Operational Modes

`main()` in [src/vdexExtractor.c:64-288]() is the sole entry point. After parsing command-line flags into `runArgs_t` and enumerating input files into `infiles_t`, it dispatches to exactly one of three modes based on the flags present.

**Operational mode selection diagram**

```mermaid
flowchart TD
    A["main() entry"] --> B["Parse CLI args into runArgs_t\nEnumerate files into infiles_t\nvia utils_init()"]
    B --> C{"runArgs_t.getApi == true?"}
    C -- "Yes" --> D["vdexApi_printApiLevel(files[0])\nPrint API level string\nexit"]
    C -- "No" --> E{"runArgs_t.newCrcFile != NULL?"}
    E -- "Yes" --> F["utils_processFileWithCsums()\nvdexApi_updateChecksums()\nWrite _updated.vdex\nexit"]
    E -- "No" --> G["Standard extraction loop\nfor each file:"]
    G --> H["utils_mapFileToRead()"]
    H --> I["vdexApi_initEnv(buf, pVdex)\nSelect version backend"]
    I --> J["pVdex->dumpHeaderInfo(buf)"]
    J --> K{"runArgs_t.dumpDeps?"}
    K -- "Yes" --> L["pVdex->dumpDepsInfo(buf)"]
    K -- "No" --> M
    L --> M["pVdex->process(file, buf, sz, &pRunArgs)\nReturns count of extracted Dex files"]
    M --> N["munmap + close fd\nnext file"]
```

Sources: [src/vdexExtractor.c:171-287]()

The three modes are mutually exclusive:

| Mode | Trigger flag | Entry point function | Output |
|---|---|---|---|
| API level query | `--get-api` | `vdexApi_printApiLevel()` | Prints `API-NN` to stdout |
| Checksum update | `--new-crc=<path>` | `vdexApi_updateChecksums()` | Writes `_updated.vdex` |
| Standard extraction | (default) | `pVdex->process()` via vtable | Writes `.dex` / `.cdex` files |

---

## Primary Data Structures

Three structs carry all shared state. They are defined in [src/common.h:85-100]() and [src/vdex_api.h:28-32]().

### `infiles_t`

Holds the resolved list of input files produced by `utils_init()`.

```
typedef struct {
  char *inputFile;   // original path provided via -i
  char **files;      // array of resolved file paths
  size_t fileCnt;    // count of entries in files[]
} infiles_t;
```

[src/common.h:85-89]()

### `runArgs_t`

Carries all user-controlled runtime options parsed from CLI flags. Passed by pointer to every processing function that needs to respect user choices.

| Field | Type | CLI flag | Default |
|---|---|---|---|
| `outputDir` | `char *` | `-o` | `NULL` (same dir as input) |
| `fileOverride` | `bool` | `-f` | `false` |
| `unquicken` | `bool` | `--no-unquicken` inverts | `true` |
| `enableDisassembler` | `bool` | `--dis` | `false` |
| `ignoreCrc` | `bool` | `--ignore-crc-error` | `false` |
| `dumpDeps` | `bool` | `--deps` | `false` |
| `newCrcFile` | `char *` | `--new-crc=<path>` | `NULL` |
| `getApi` | `bool` | `--get-api` | `false` |

[src/common.h:91-100]()

### `vdex_api_env_t`

A function-pointer vtable that `vdexApi_initEnv()` populates with the correct per-version implementations. `main()` holds a single stack-allocated instance and calls all version-specific operations exclusively through this struct.

```
typedef struct {
  void (*dumpHeaderInfo)(const u1 *);
  void (*dumpDepsInfo)(const u1 *);
  int  (*process)(const char *, const u1 *, size_t, const runArgs_t *);
} vdex_api_env_t;
```

[src/vdex_api.h:28-32]()

---

## Version Dispatch: `vdex_api`

`vdexApi_initEnv()` in [src/vdex_api.c:35-63]() probes the file's magic bytes by calling each version's `isValidVdex` function in order. The first match wins and its three function pointers are written into the caller's `vdex_api_env_t`.

**vtable population diagram**

```mermaid
flowchart LR
    subgraph "vdexApi_initEnv(buf, env)"
        probe["Probe magic bytes\nin order: 006 → 010 → 019 → 021"]
    end

    probe -- "vdex_006_isValidVdex()" --> E006["env->dumpHeaderInfo = vdex_006_dumpHeaderInfo\nenv->dumpDepsInfo   = vdex_006_dumpDepsInfo\nenv->process        = vdex_006_process"]
    probe -- "vdex_010_isValidVdex()" --> E010["env->dumpHeaderInfo = vdex_010_dumpHeaderInfo\nenv->dumpDepsInfo   = vdex_010_dumpDepsInfo\nenv->process        = vdex_010_process"]
    probe -- "vdex_019_isValidVdex()" --> E019["env->dumpHeaderInfo = vdex_019_dumpHeaderInfo\nenv->dumpDepsInfo   = vdex_019_dumpDepsInfo\nenv->process        = vdex_019_process"]
    probe -- "vdex_021_isValidVdex()" --> E021["env->dumpHeaderInfo = vdex_021_dumpHeaderInfo\nenv->dumpDepsInfo   = vdex_021_dumpDepsInfo\nenv->process        = vdex_021_process"]
    probe -- "no match" --> ERR["return false\nmain skips file"]
```

Sources: [src/vdex_api.c:35-63]()

The mapping between Vdex version strings, Android API levels, and implementation modules:

| Vdex version | Android API | Parser | Backend | Decompiler |
|---|---|---|---|---|
| `006` | 26 (Oreo) | `vdex/vdex_006.c` | `vdex/vdex_backend_006.c` | `vdex/vdex_decompiler_006.c` |
| `010` | 27 (Oreo MR1) | `vdex/vdex_010.c` | `vdex/vdex_backend_010.c` | `vdex/vdex_decompiler_010.c` |
| `019` | 28 (Pie) | `vdex/vdex_019.c` | `vdex/vdex_backend_019.c` | `vdex/vdex_decompiler_019.c` |
| `021` | 29 (Q) | `vdex/vdex_021.c` | `vdex/vdex_backend_019.c` | `vdex/vdex_decompiler_019.c` |

Note: version `021` reuses the `019` backend and decompiler — `vdex_021_process` delegates to the same logic.

Beyond `vdexApi_initEnv()`, the `vdex_api` module exposes two standalone functions that do not use the vtable:

- `vdexApi_printApiLevel(filename)` — maps magic bytes to an `API-NN` string and prints it. Used exclusively in `--get-api` mode. [src/vdex_api.c:142-172]()
- `vdexApi_updateChecksums(filename, nCsums, checksums, pRunArgs)` — rewrites location checksum fields in-place using the version-specific `SetLocationChecksum` accessor, then calls `outWriter_VdexFile`. Used exclusively in `--new-crc` mode. [src/vdex_api.c:65-140]()

---

## Standard Extraction: Internal Control Flow

When operating in standard extraction mode, control flows from `main()` through the vtable down into each versioned layer. The diagram below maps function call relationships to concrete source symbols.

```mermaid
sequenceDiagram
    participant main as "main()\nvdexExtractor.c"
    participant api as "vdexApi_initEnv()\nvdex_api.c"
    participant backend as "vdex_NNN_process()\nvdex_backend_NNN.c"
    participant decomp as "vdex_decompiler_NNN_decompile()\nvdex_decompiler_NNN.c"
    participant dex as "dex_*()\ndex/dex.c"
    participant out as "outWriter_DexFile()\nout_writer.c"

    main->>api: "vdexApi_initEnv(buf, pVdex)"
    api-->>main: "populated vdex_api_env_t"
    main->>backend: "pVdex->process(file, buf, sz, pRunArgs)"
    backend->>dex: "dex_getClassDef(), dex_readClassDataMethod()\ndex_getCodeItemInfo(), dex_unhideAccessFlags()"
    backend->>decomp: "decompile(pDexFile, pCodeItem,\nquickeningInfo, offset)"
    decomp->>dex: "dexInstr_getOpcode()\ndexInstr_SetOpcode()\ndexInstr_SetVRegB()"
    backend->>dex: "dex_repairDexCRC()"
    backend->>out: "outWriter_DexFile(pRunArgs, file, dexBuf, sz)"
```

Sources: [src/vdexExtractor.c:219-270](), [src/vdex_api.c:35-63]()

---

## Infrastructure Dependencies

`main()` directly uses the following infrastructure modules. These are never called from version-specific code — they belong exclusively to the entry-point and `vdex_api` layer.

| Module | Used for |
|---|---|
| `utils.c` — `utils_init()` | Recursive directory scan, populate `infiles_t` |
| `utils.c` — `utils_mapFileToRead()` | `mmap` each input file to a `u1*` buffer |
| `utils.c` — `utils_isValidDir()` | Validate `--output` path before processing |
| `utils.c` — `utils_processFileWithCsums()` | Parse CRC file for `--new-crc` mode |
| `log.c` — `log_setMinLevel()` | Apply `--debug` level |
| `log.c` — `log_initLogFile()` | Open `--log-file` destination |
| `log.c` — `log_setDisStatus()` | Gate disassembler output on `--dis` or `--deps` |
| `log.c` — `log_closeLogFile()` | Called inside `exitWrapper()` before `exit()` |

Sources: [src/vdexExtractor.c:147-170](), [src/vdexExtractor.c:243-254](), [src/vdexExtractor.c:33-36]()

The `exitWrapper()` function defined at [src/vdexExtractor.c:33-36]() is the single exit path for the process. It calls `log_closeLogFile()` before `exit()` to ensure log file handles are flushed. Its declaration is in [src/common.h:102]() so that any module can call it on fatal error.

---

