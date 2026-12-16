<!-- source: DeepWiki mcp.deepwiki.com · repo anestisb/vdexExtractor · page 4 Vdex File Processing · fetched 2026-11-16 -->

# Vdex File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/vdex/vdex_019.h](src/vdex/vdex_019.h)
- [src/vdex_api.c](src/vdex_api.c)
- [src/vdex_api.h](src/vdex_api.h)

</details>



This page introduces the Vdex file format family, explains the mapping between Android API levels and Vdex format versions, describes the sections that make up a Vdex file, and outlines how the per-version parser, backend, and decompiler modules collaborate within the dispatch architecture.

For implementation details of each sub-component, see:
- [Per-Version Vdex Parsers](#4.1)
- [Processing Backends](#4.2)
- [Unquickening Decompiler](#4.3)
- [Verified Dependencies](#4.4)
- [Vdex Version Dispatch (vdex_api)](#2.2)

---

## What Is a Vdex File?

A Vdex file is a container format introduced in Android API-26 (Oreo) by the ART runtime's `dex2oat` compiler. It is always produced alongside an Oat file and stores:

1. **Optimized (quickened) Dex bytecode** — the Dex files embedded inside have had certain opcodes replaced with faster "quick" variants that reference internal vtable offsets.
2. **Quickening metadata** — the data required to reverse the quick opcode transformations back to standard Dex bytecode.
3. **VerifierDeps** — pre-computed resolution outcomes from `MethodVerifier`, allowing ART to skip re-verification on subsequent boots.

vdexExtractor reads these containers, reverses the quickening transformations, and writes standard `.dex` (or `.cdex`) files to disk.

Sources: [README.md:1-7](), [README.md:59-87]()

---

## API Level to Vdex Version Mapping

Each major Android release introduced a new Vdex format version identified by a three-digit version string embedded in the file header.

| Vdex Version | Android API Level | Android Release | Notable Changes |
|---|---|---|---|
| `006` | API-26 | Oreo | Initial Vdex format |
| `010` | API-27 | Oreo MR1 | Updated format |
| `019` | API-28 | Pie | Compact Dex (CDex), separate DexSection header, shared data section |
| `021` | API-29 | Android Q | Updated format |

The version string is read from bytes 4–7 of the file header. `vdexApi_initEnv` in [src/vdex_api.c:35-63]() tests each version's magic validator in order and populates a `vdex_api_env_t` vtable with the matching implementation.

Sources: [src/vdex_api.c:142-172](), [src/vdex_api.h:28-38]()

---

## Vdex File Layout

The internal section layout differs somewhat between versions 006/010 and 019/021. The sections common across all versions are described below.

**Version 006/010 Layout:**

```
[ File Header            ]  magic, version, numberOfDexFiles, checksums array size, deps size, opt size
[ Location Checksums     ]  u4 × numberOfDexFiles  (CRC32 of each embedded Dex)
[ Dex Files              ]  raw Dex bytecode, potentially quickened
[ VerifierDeps Section   ]  per-Dex dependency blobs
[ QuickeningInfo Section ]  per-Dex quickening index data
```

**Version 019/021 Layout:**

The format was restructured to support Compact Dex and a shared data section:

```
[ VerifierDepsHeader     ]  magic, verifierDepsVersion, dexSectionVersion, numberOfDexFiles, verifierDepsSize
[ Location Checksums     ]  u4 × numberOfDexFiles
[ DexSectionHeader       ]  dexSize, dexSharedDataSize, quickeningInfoSize  (one per Dex)
[ quicken_table_off[N]   ]  offset into QuickeningInfo for Dex[N]
[ Dex / CDex Files       ]  raw Dex or Compact Dex bytecode
[ VerifierDeps           ]  uint8[D][] per-Dex dependency blobs
[ QuickeningInfo         ]  uint8[D][] quickening data + uint32[D][] offset tables
```

The split between a `VerifierDepsHeader` and an optional `DexSectionHeader` in 019/021 is captured in the `vdexHeader_019` and `vdexDexSectHeader_019` structs in [src/vdex/vdex_019.h:34-46]().

**Vdex 019 Section Layout Diagram:**

```mermaid
block-beta
  columns 1
  block:file["vdex_019 file"]
    A["vdexHeader_019\n(magic, verifierDepsVersion,\ndexSectionVersion,\nnumberOfDexFiles,\nverifierDepsSize)"]
    B["Location Checksums\n(u4 × numberOfDexFiles)"]
    C["vdexDexSectHeader_019 × N\n(dexSize, dexSharedDataSize,\nquickeningInfoSize)"]
    D["quicken_table_off[0..N]\n+ DEX[0..N] bytecode"]
    E["VerifierDeps blobs\n(uint8[D][])"]
    F["QuickeningInfo\n(uint8[D][] data\n+ uint32[D][] offset tables)"]
  end
```

Sources: [src/vdex/vdex_019.h:34-77](), [src/vdex_api.c:35-63]()

---

## Version Dispatch Architecture

The dispatch layer abstracts all version-specific logic behind a single `vdex_api_env_t` struct containing three function pointers. Once `vdexApi_initEnv` selects the right backend, the rest of `main()` calls through these pointers without further version awareness.

**Dispatch Selection Diagram:**

```mermaid
flowchart TD
    input["u1* cursor\n(mmap'd Vdex file)"]
    initEnv["vdexApi_initEnv\nsrc/vdex_api.c"]

    input --> initEnv

    initEnv --> chk006["vdex_006_isValidVdex(cursor)"]
    initEnv --> chk010["vdex_010_isValidVdex(cursor)"]
    initEnv --> chk019["vdex_019_isValidVdex(cursor)"]
    initEnv --> chk021["vdex_021_isValidVdex(cursor)"]

    chk006 -- "true" --> env006["env.dumpHeaderInfo = vdex_006_dumpHeaderInfo\nenv.dumpDepsInfo  = vdex_006_dumpDepsInfo\nenv.process       = vdex_006_process"]
    chk010 -- "true" --> env010["env.dumpHeaderInfo = vdex_010_dumpHeaderInfo\nenv.dumpDepsInfo  = vdex_010_dumpDepsInfo\nenv.process       = vdex_010_process"]
    chk019 -- "true" --> env019["env.dumpHeaderInfo = vdex_019_dumpHeaderInfo\nenv.dumpDepsInfo  = vdex_019_dumpDepsInfo\nenv.process       = vdex_019_process"]
    chk021 -- "true" --> env021["env.dumpHeaderInfo = vdex_021_dumpHeaderInfo\nenv.dumpDepsInfo  = vdex_021_dumpDepsInfo\nenv.process       = vdex_021_process"]

    env006 & env010 & env019 & env021 --> vtable["vdex_api_env_t populated\nsrc/vdex_api.h"]
```

Sources: [src/vdex_api.c:35-63](), [src/vdex_api.h:28-38]()

---

## Module Collaboration per Vdex Version

Each supported Vdex version is served by three cooperating modules:

| Role | Version 006 | Version 010 | Version 019 | Version 021 |
|---|---|---|---|---|
| **Parser** | `vdex_006.c/.h` | `vdex_010.c/.h` | `vdex_019.c/.h` | `vdex_021.c/.h` |
| **Backend** | `vdex_backend_006.c` | `vdex_backend_010.c` | `vdex_backend_019.c` | *(shares 019)* |
| **Decompiler** | `vdex_decompiler_006.c` | `vdex_decompiler_010.c` | `vdex_decompiler_019.c` | *(shares 019)* |

**Module Responsibility Diagram:**

```mermaid
graph LR
    subgraph parser ["Parser Layer (vdex_NNN.c)"]
        P1["Header struct access\n(vdexHeader_NNN)"]
        P2["Section boundary calc\n(DexBegin / DexEnd)"]
        P3["Dex file iteration\n(GetNextDexFileData)"]
        P4["VerifierDeps extraction\n(GetVerifierDeps)"]
        P5["QuickeningInfo extraction\n(GetQuickeningInfo)"]
    end

    subgraph backend ["Backend Layer (vdex_backend_NNN.c)"]
        B1["process() entry point"]
        B2["Class/method iteration"]
        B3["Access flag unhiding\n(dex_unhideAccessFlags)"]
        B4["Quickening offset lookup"]
        B5["CDex shared data rebuild"]
        B6["CRC repair\n(dex_repairDexCRC)"]
        B7["Output\n(outWriter_DexFile)"]
    end

    subgraph decompiler ["Decompiler Layer (vdex_decompiler_NNN.c)"]
        D1["decompile()\nopcode rewrite"]
        D2["walk()\ndisassemble only"]
    end

    subgraph dex ["DEX Layer (dex.c, dex_instruction.c)"]
        DEX1["Header / class / method access"]
        DEX2["Opcode get/set\n(dexInstr_getOpcode / SetOpcode)"]
    end

    P1 & P2 & P3 & P4 & P5 --> B1
    B1 --> B2 --> B3 --> B4 --> D1 & D2
    D1 --> B5 --> B6 --> B7
    D1 & D2 --> DEX2
    B2 & B3 --> DEX1
```

Sources: [src/vdex_api.c:35-63](), [src/vdex/vdex_019.h:134-162]()

---

## Processing Pipeline Summary

When a single Vdex file is processed, the flow through these modules is:

1. **`utils_mapFileToRead`** — memory-maps the file into a `u1*` buffer.
2. **`vdexApi_initEnv`** — probes the magic bytes and selects the correct per-version backend, populating a `vdex_api_env_t`.
3. **`env->dumpHeaderInfo`** — logs the Vdex header fields (invoked unconditionally).
4. **`env->dumpDepsInfo`** — parses and logs the VerifierDeps section (only if `--deps` flag is set).
5. **`env->process`** — the main work: iterates Dex files, iterates classes and methods, optionally decompiles quickened opcodes, reconstructs CDex shared data if needed, repairs CRC, and writes output files via `outWriter_DexFile`.

The `--no-unquicken` flag causes `process()` to skip the decompiler's `decompile()` path and call only `walk()` (disassembly without bytecode modification). The `--dis` flag enables the integrated disassembler output alongside either path.

For the full per-instruction rewrite logic, see [Unquickening Decompiler](#4.3). For the VerifierDeps data structures and parse flow, see [Verified Dependencies](#4.4).

Sources: [README.md:38-56](), [src/vdex_api.c:35-63](), [src/vdex/vdex_019.h:134-162]()

---

