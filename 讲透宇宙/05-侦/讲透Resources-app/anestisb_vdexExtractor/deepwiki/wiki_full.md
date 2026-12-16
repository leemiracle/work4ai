# Page: Overview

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

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bin/.gitignore](bin/.gitignore)
- [jni/Android.mk](jni/Android.mk)
- [jni/Application.mk](jni/Application.mk)
- [make.sh](make.sh)
- [src/Makefile](src/Makefile)

</details>



This page covers how to compile `vdexExtractor` from source: host builds using `gcc` or `clang`, cross-compilation for Android targets using the NDK, the structure of the build system, debug build flags, and where compiled binaries are placed. For documentation on running the compiled binary and its command-line options, see [Command-Line Reference](#1.2).

---

## Prerequisites

### System Tools

The build system requires `make` to be available on `$PATH`. The `make.sh` script verifies this before proceeding ([make.sh:26-27]()).

### External Library: zlib

The only external library dependency is **zlib**. It must be installed on the host system before building. The linker flag `-lz` is added unconditionally in both the host Makefile and the Android NDK build file ([src/Makefile:27](), [jni/Android.mk:29]()).

| Platform | Installation command |
|---|---|
| macOS (Homebrew) | `brew install zlib-devel` |
| macOS (MacPorts) | `port install zlib` |
| Linux (apt) | `apt install libz-dev` |
| Windows (Cygwin) | Install `zlib-devel` from Cygwin installer |
| Other Unix | Check available package manager or build from source |

### Android NDK (cross-compilation only)

Cross-compiling for Android additionally requires the Android NDK. Either set the `NDK` environment variable to the NDK root directory, or ensure `ndk-build` is on `$PATH`. The `build_cross_android` function in `make.sh` auto-detects the NDK location via `which ndk-build` if `$NDK` is not set ([make.sh:44-50]()).

---

## Build System Overview

**Build system layout — entry point and file roles**

```mermaid
graph TD
    make_sh["make.sh\n(entry point, target dispatch)"]
    src_makefile["src/Makefile\n(host build rules)"]
    android_mk["jni/Android.mk\n(NDK module definition)"]
    application_mk["jni/Application.mk\n(NDK ABI + platform config)"]
    bin_dir["bin/\n(output directory for all targets)"]

    make_sh -- "make -C src" --> src_makefile
    make_sh -- "ndk-build" --> android_mk
    android_mk -- "APP_ABI, APP_PLATFORM" --> application_mk
    src_makefile -- "cp vdexExtractor ../bin/" --> bin_dir
    android_mk -- "cp bin/$cpu/vdexExtractor bin/vdexExtractor-android-$cpu" --> bin_dir
```

Sources: [make.sh](), [src/Makefile](), [jni/Android.mk](), [jni/Application.mk]()

The top-level entry point is `make.sh`. It dispatches to one of two build backends depending on the target argument:

- **Host builds**: delegates to `src/Makefile` via `make -C src`
- **Android builds**: delegates to the NDK via `ndk-build` using configuration in `jni/Android.mk` and `jni/Application.mk`

---

## Host Build (`gcc` / `clang`)

### Invoking the Build

From the repository root, run `make.sh` with an optional compiler argument:

| Command | Compiler used |
|---|---|
| `./make.sh` | `gcc` (default, or `$CC` if set) |
| `./make.sh gcc` | `gcc` explicitly |
| `./make.sh clang` | `clang` explicitly |

The `build` function in `make.sh` passes the compiler to the Makefile as `CC=$compiler` ([make.sh:77-97]()).

### What the Makefile Does

`src/Makefile` compiles all `.c` files found recursively in `src/` and its subdirectories into a single `vdexExtractor` executable. The source discovery uses `wildcard` on `*.c` and `*/*.c` patterns ([src/Makefile:52]()).

**CFLAGS applied to every compilation unit:**

| Flag | Purpose |
|---|---|
| `-c -std=c11` | C11 standard |
| `-D_GNU_SOURCE` | Enable GNU extensions |
| `-Wall -Wextra -Werror` | Strict warnings, treat as errors |
| `-Wno-pointer-to-int-cast` | Applied on 32-bit targets only |
| `-DVERSION=\"dev-<git-sha>\"` | Embeds short git hash as version string |

**Linker flags:**

| Flag | Purpose |
|---|---|
| `-lm` | Math library |
| `-lz` | zlib |

The version string is embedded at compile time using `git rev-parse --short HEAD` ([src/Makefile:44-45]()).

### 32-bit Target Handling

When compiling on a 32-bit host (`LONG_BIT=32`) or cross-compiling for a 32-bit target (detected by `-m32` in `CFLAGS`), the Makefile appends `-Wno-pointer-to-int-cast` to suppress pointer-size warnings ([src/Makefile:33-42]()).

### Output Location

After linking, the `vdexExtractor` binary is copied from `src/vdexExtractor` to `bin/vdexExtractor` ([src/Makefile:62]()).

---

## Debug Builds

Pass `DEBUG=true` as an environment variable before invoking `make.sh`:

```
DEBUG=true ./make.sh
DEBUG=true ./make.sh clang
```

The `make.sh` script reads the `DEBUG` variable and forwards it as `DEBUG=$DEBUG_BUILD` to the Makefile ([make.sh:135-139](), [make.sh:93]()).

When `DEBUG=true`, the Makefile appends `-g -ggdb` to both `CFLAGS` and `LDFLAGS`, enabling full debug symbol generation ([src/Makefile:28-31]()).

For the Android NDK path, `DEBUG=true` triggers:
- `NDK_DEBUG=1 APP_OPTIM=debug V=1` passed to `ndk-build`
- Debug binaries are read from `obj/local/<cpu>/` instead of `libs/<cpu>/` ([make.sh:55-56](), [make.sh:65-68]())

---

## Android Cross-Compilation

### Invoking

```
./make.sh cross-android
```

This calls `build_cross_android` in `make.sh`, which invokes `ndk-build` from the repository root ([make.sh:42-75]()).

### NDK Build Configuration

**`jni/Application.mk`** configures the target platform and ABI list:

| Setting | Value |
|---|---|
| `APP_PLATFORM` | `android-26` (minimum API level 26 / Oreo) |
| `APP_ABI` | `armeabi-v7a arm64-v8a x86 x86_64` |

**`jni/Android.mk`** defines the build module:

- `LOCAL_MODULE`: `vdexExtractor`
- Sources: all `.c` files from `../src/` and `../src/*/` ([jni/Android.mk:24-26]())
- `LOCAL_CFLAGS`: same flags as the host Makefile (`-c -std=c11 -D_GNU_SOURCE -Wall -Wextra -Werror` plus embedded git version) ([jni/Android.mk:27-32]())
- `LOCAL_LDFLAGS`: `-lm -lz`
- Build type: `BUILD_EXECUTABLE`

### Output Binaries

The `build_cross_android` function copies one binary per ABI into `bin/` with an architecture suffix ([make.sh:70-74]()):

| ABI | Output binary |
|---|---|
| `armeabi-v7a` | `bin/vdexExtractor-android-armeabi-v7a` |
| `arm64-v8a` | `bin/vdexExtractor-android-arm64-v8a` |
| `x86` | `bin/vdexExtractor-android-x86` |
| `x86_64` | `bin/vdexExtractor-android-x86_64` |

---

## Cleaning

```
./make.sh clean
```

The `clean` target runs `make clean -C src`, which removes all `.o` object files and the `src/vdexExtractor` intermediate binary. If `ndk-build` is available, it also runs `ndk-build clean` ([make.sh:99-113](), [src/Makefile:65-68]()). The `bin/` directory contents are intentionally not cleaned by the Makefile (they are git-ignored via `bin/.gitignore`).

---

## Build Flow Summary

**Full build dispatch flow**

```mermaid
flowchart TD
    CLI["./make.sh [target]"]
    check_make["commandExists make"]
    read_debug["DEBUG env var\n→ DEBUG_BUILD=true/false"]
    dispatch{"target argument"}

    gcc_path["build gcc\nCC=gcc DEBUG=\$DEBUG_BUILD\nmake -C src"]
    clang_path["build clang\nCC=clang DEBUG=\$DEBUG_BUILD\nmake -C src"]
    default_path["build ''\nCC=\$CC or gcc\nmake -C src"]
    android_path["build_cross_android\nndk-build [NDK_DEBUG=1 APP_OPTIM=debug]"]
    clean_path["clean\nmake clean -C src\nndk-build clean"]

    src_makefile["src/Makefile\ncompiles src/**/*.c\nlinks -lm -lz\noutputs bin/vdexExtractor"]
    ndk_build["ndk-build\njni/Android.mk + Application.mk\ncompiles per ABI\noutputs bin/vdexExtractor-android-ABI"]

    CLI --> check_make
    check_make --> read_debug
    read_debug --> dispatch

    dispatch -- "gcc" --> gcc_path
    dispatch -- "clang" --> clang_path
    dispatch -- "(empty)" --> default_path
    dispatch -- "cross-android" --> android_path
    dispatch -- "clean" --> clean_path

    gcc_path --> src_makefile
    clang_path --> src_makefile
    default_path --> src_makefile
    android_path --> ndk_build
```

Sources: [make.sh](), [src/Makefile](), [jni/Android.mk](), [jni/Application.mk]()

---

# Page: Command-Line Reference

# Command-Line Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/vdexExtractor.c](src/vdexExtractor.c)

</details>



This page documents every flag and option accepted by the `vdexExtractor` binary, covering the three mutually-distinct operational modes and all modifier flags that affect processing behavior. Argument parsing is implemented in [src/vdexExtractor.c:64-145]().

For information on how the main function uses these options to orchestrate processing, see [Architecture](#2). For details on the output files produced, see [Output Writer](#5.3).

---

## Synopsis

```
bin/vdexExtractor -i <path> [options]
```

---

## Operational Modes

`vdexExtractor` has three distinct modes of operation. They are mutually exclusive: `--get-api` and `--new-crc` each branch early in `main()` and skip the standard extraction loop.

**Mode decision diagram:**

```mermaid
flowchart TD
    A["Invoke vdexExtractor"] --> B{"--get-api set?"}
    B -- "Yes" --> C["vdexApi_printApiLevel\n(expects exactly 1 file)"]
    B -- "No" --> D{"--new-crc set?"}
    D -- "Yes" --> E["utils_processFileWithCsums\nvdexApi_updateChecksums\n(expects exactly 1 file)"]
    D -- "No" --> F["Standard extraction loop\nvdexApi_initEnv -> process()"]
    C --> G["Exit"]
    E --> G
    F --> G
```

Sources: [src/vdexExtractor.c:173-214]()

---

### Mode 1: Standard Extraction (default)

Processes one or more Vdex files: validates the Vdex header, selects the version backend via `vdexApi_initEnv`, optionally dumps VerifierDeps, optionally enables the disassembler, then calls the version-specific `process()` function which unquickens bytecode and writes `.dex` or `.cdex` output files.

**Relevant flags:** `-i`, `-o`, `-f`, `--no-unquicken`, `--deps`, `--dis`, `--ignore-crc-error`, `-v`, `-l`

---

### Mode 2: `--get-api`

Reads magic bytes from exactly one input Vdex file and prints the corresponding Android API level to stdout. Implemented via `vdexApi_printApiLevel` [src/vdexExtractor.c:179]().

Exits with failure if more than one file is provided, or if the file is not a recognized Vdex format.

**Required:** `-i <single vdex file>`  
**Typical use:** scripting — e.g., used by `tools/deodex/run.sh` to select the correct `compact_dex_converter` binary. See [Bulk Deodex Tool](#6.3).

---

### Mode 3: `--new-crc=<path>`

Reads a set of CRC checksums from a text file (one per line) and patches the location checksum table inside exactly one input Vdex file. The modified Vdex is written as `_updated.vdex`. Implemented via `utils_processFileWithCsums` and `vdexApi_updateChecksums` [src/vdexExtractor.c:197-203]().

Exits with failure if more than one file is provided, or if the checksum file cannot be parsed.

**Required:** `-i <single vdex file>`, `--new-crc <checksum file>`  
**Typical use:** automated by `scripts/update-vdex-location-checksums.sh`. See [Checksum Update Script](#6.2).

---

## All Flags Reference

The table below lists every accepted flag, its short form (if any), whether it takes an argument, the default value, and which `runArgs_t` field or variable it populates.

| Long Flag | Short | Argument | Default | Field / Variable | Description |
|---|---|---|---|---|---|
| `--input` | `-i` | `<path>` | *(required)* | `pFiles.inputFile` | Input directory (recursively scanned) or single Vdex file path. |
| `--output` | `-o` | `<path>` | Same as input | `pRunArgs.outputDir` | Directory where extracted Dex files are written. |
| `--file-override` | `-f` | — | `false` | `pRunArgs.fileOverride` | Allow overwriting an output file if it already exists. |
| `--no-unquicken` | — | — | `false` (unquickening enabled) | `pRunArgs.unquicken = false` | Skip the unquickening decompiler; Dex bytecode is written as-is with quickened opcodes intact. |
| `--deps` | — | — | `false` | `pRunArgs.dumpDeps` | Dump VerifierDeps section contents (extra strings, type assignability sets, class/field/method resolution dependencies). Output goes to log file or stdout. |
| `--dis` | — | — | `false` | `pRunArgs.enableDisassembler` | Enable the integrated bytecode disassembler. Output is routed via `log_dis` to the log file or stdout. |
| `--ignore-crc-error` | — | — | `false` | `pRunArgs.ignoreCrc` | Suppress fatal errors when the recomputed Adler-32 CRC of a decompiled Dex file does not match the header value. Useful for out-of-order optimized classes (see issue #3). |
| `--new-crc` | — | `<path>` | — | `pRunArgs.newCrcFile` | Path to a text file containing location checksums. Activates **Mode 3**. |
| `--get-api` | — | — | `false` | `pRunArgs.getApi` | Print Android API level derived from Vdex magic bytes. Activates **Mode 2**. |
| `--debug` | `-v` | `LEVEL` | `3` (INFO) | `logLevel` | Log verbosity: `0`=FATAL, `1`=ERROR, `2`=WARN, `3`=INFO, `4`=DEBUG. |
| `--log-file` | `-l` | `<path>` | stdout | `logFile` | Redirect disassembler (`--dis`) and/or VerifierDeps (`--deps`) output to the specified file. Normal progress messages are always printed to stdout. |
| `--help` | `-h` | — | — | — | Print usage and exit. |

Sources: [src/vdexExtractor.c:88-100](), [src/vdexExtractor.c:64-77]()

---

## Flag-to-Code Mapping

**Diagram: how each parsed option maps to `runArgs_t` fields and downstream code**

```mermaid
flowchart LR
    subgraph "getopt_long parsing loop"
        oi["'-i' / --input"] --> pFilesInput["pFiles.inputFile"]
        oo["'-o' / --output"] --> outputDir["pRunArgs.outputDir"]
        of["'-f' / --file-override"] --> fileOverride["pRunArgs.fileOverride"]
        x101["0x101 / --no-unquicken"] --> unquicken["pRunArgs.unquicken = false"]
        x102["0x102 / --dis"] --> enableDis["pRunArgs.enableDisassembler"]
        x103["0x103 / --deps"] --> dumpDeps["pRunArgs.dumpDeps"]
        x104["0x104 / --new-crc"] --> newCrcFile["pRunArgs.newCrcFile"]
        x105["0x105 / --ignore-crc-error"] --> ignoreCrc["pRunArgs.ignoreCrc"]
        x106["0x106 / --get-api"] --> getApi["pRunArgs.getApi"]
        ov["'-v' / --debug"] --> logLevel["logLevel -> log_setMinLevel()"]
        ol["'-l' / --log-file"] --> logFile["logFile -> log_initLogFile()"]
    end

    subgraph "Downstream consumers"
        outputDir --> outWriter["outWriter_DexFile\noutWriter_VdexFile"]
        fileOverride --> outWriter
        unquicken --> process["vdex_backend_NNN.c\nprocess()"]
        enableDis --> log_setDisStatus["log_setDisStatus(true)"]
        dumpDeps --> dumpDepsInfo["pVdex->dumpDepsInfo()"]
        newCrcFile --> vdexApi_updateChecksums["vdexApi_updateChecksums()"]
        getApi --> vdexApi_printApiLevel["vdexApi_printApiLevel()"]
        ignoreCrc --> process
        logLevel --> log_setMinLevel["log_setMinLevel()"]
        logFile --> log_initLogFile["log_initLogFile()"]
    end
```

Sources: [src/vdexExtractor.c:102-145](), [src/vdexExtractor.c:173-278]()

---

## Log Level Values

The `-v` / `--debug` flag accepts an integer in the range `[0, 4]`. Values outside this range cause a fatal error [src/vdexExtractor.c:148-150]().

| Value | Name | Effect |
|---|---|---|
| `0` | `l_FATAL` | Only fatal errors |
| `1` | `l_ERROR` | Errors and above |
| `2` | `l_WARN` | Warnings and above |
| `3` | `l_INFO` | *(default)* Informational messages and above |
| `4` | `l_DEBUG` | All messages including per-file debug traces |

Sources: [src/vdexExtractor.c:66](), [src/vdexExtractor.c:148-151]()

---

## Usage Examples

**Extract DEX files from a single Vdex file:**
```
bin/vdexExtractor -i /tmp/BasicDreams.vdex -o /tmp -f
```

**Dump VerifierDeps without extraction:**
```
bin/vdexExtractor -i /tmp/BasicDreams.vdex -o /tmp --deps -f
```

**Extract and disassemble, saving output to a log file:**
```
bin/vdexExtractor -i /tmp/Videos.vdex -o /tmp -f --dis -l /tmp/dis.log
```

**Skip unquickening (write optimized bytecode as-is):**
```
bin/vdexExtractor -i /tmp/foo.vdex -o /tmp --no-unquicken
```

**Query the Android API level for a Vdex file:**
```
bin/vdexExtractor -i /tmp/foo.vdex --get-api
```

**Update location checksums from a CRC list file:**
```
bin/vdexExtractor -i /tmp/foo.vdex --new-crc /tmp/crcs.txt -o /tmp
```

Sources: [README.md:38-56](), [README.md:90-125](), [README.md:141-146]()

---

## Defaults Summary

The `runArgs_t` struct is initialized with the following defaults in `main()`:

| Field | Default value |
|---|---|
| `outputDir` | `NULL` (use input file's directory) |
| `fileOverride` | `false` |
| `unquicken` | `true` |
| `enableDisassembler` | `false` |
| `ignoreCrc` | `false` |
| `dumpDeps` | `false` |
| `newCrcFile` | `NULL` |
| `getApi` | `false` |

Sources: [src/vdexExtractor.c:68-77]()

---

# Page: Architecture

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

# Page: Common Types and Definitions

# Common Types and Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.h](src/common.h)

</details>



This page documents the foundational definitions in `src/common.h`: fixed-width integer typedefs, unaligned variants, branch-prediction hints, the `CHECK` assertion macro family, and the two primary configuration structs (`runArgs_t` and `infiles_t`). These definitions are included by virtually every module in the codebase.

For the logging system that `CHECK` depends on, see [5.1](#5.1). For the utility functions that consume `infiles_t`, see [5.2](#5.2). For the top-level orchestration that populates `runArgs_t`, see [2](#2).

---

## Integer Typedefs

`common.h` defines short-hand aliases over the standard `<stdint.h>` fixed-width types. These names are used throughout all parser, backend, and decompiler modules.

[src/common.h:47-57]()

| Typedef | Underlying type | Width | Signedness |
|---|---|---|---|
| `u1` | `uint8_t` | 8-bit | unsigned |
| `u2` | `uint16_t` | 16-bit | unsigned |
| `u4` | `uint32_t` | 32-bit | unsigned |
| `u8` | `uint64_t` | 64-bit | unsigned |
| `s1` | `int8_t` | 8-bit | signed |
| `s2` | `int16_t` | 16-bit | signed |
| `s4` | `int32_t` | 32-bit | signed |
| `s8` | `int64_t` | 64-bit | signed |

Two additional alignment-1 variants handle reading 32-bit values from potentially unaligned addresses in memory-mapped file buffers:

| Typedef | Attribute | Underlying type |
|---|---|---|
| `unaligned_u4` | `__attribute__((__aligned__(1)))` | `uint32_t` |
| `unaligned_s4` | `__attribute__((__aligned__(1)))` | `int32_t` |

[src/common.h:56-57]()

These are used when interpreting raw byte buffers (e.g., mmap'd Vdex or DEX files) where the data at a given byte offset is not guaranteed to be word-aligned.

---

## Branch-Prediction Hints

[src/common.h:40-45]()

Two macros wrap GCC/Clang's `__builtin_expect` to provide branch-prediction hints:

| Macro | Expansion | Meaning |
|---|---|---|
| `LIKELY(x)` | `__builtin_expect(!!(x), 1)` | The condition is expected to be true in the common case |
| `UNLIKELY(x)` | `__builtin_expect(!!(x), 0)` | The condition is expected to be false in the common case |

`UNLIKELY` is used directly inside `CHECK_IMPL` to ensure that the fatal logging path does not pollute the branch predictor's hot path.

---

## CHECK Assertion Macros

The `CHECK` family provides compile-time-annotated runtime assertions. All variants are built on the internal `CHECK_IMPL` base macro.

[src/common.h:59-72]()

**`CHECK_IMPL` internals:**

```
CHECK_IMPL(c1, op, c2)
  → casts both operands to u8
  → evaluates: if UNLIKELY(!(v1 op v2))
  → calls: LOGMSG(l_FATAL, "(<c1>) <op> (<c2>)", v1, v2)
```

Casting to `u8` before comparison is intentional — it prevents implicit sign-extension issues when comparing mixed-width types. On failure, `LOGMSG` at level `l_FATAL` is invoked, which terminates the process via the logging system (see [5.1](#5.1)).

The following macros are defined on top of `CHECK_IMPL`:

| Macro | Condition checked | Typical use |
|---|---|---|
| `CHECK(a)` | `a != 0` | Assert a non-null / non-zero value |
| `CHECK_EQ(a, b)` | `a == b` | Assert two values are equal |
| `CHECK_NE(a, b)` | `a != b` | Assert two values differ |
| `CHECK_LT(a, b)` | `a < b` | Assert strict less-than |
| `CHECK_LE(a, b)` | `a <= b` | Assert less-than-or-equal |
| `CHECK_GT(a, b)` | `a > b` | Assert strict greater-than |
| `CHECK_GE(a, b)` | `a >= b` | Assert greater-than-or-equal |

**Diagram: CHECK macro call chain**

```mermaid
flowchart TD
    A["CHECK_EQ(a, b)"] --> B["CHECK_IMPL((a), ==, (b))"]
    C["CHECK_LT(a, b)"] --> B
    D["CHECK(a)"] --> B
    E["CHECK_GE(a, b)"] --> B
    B --> F["cast both sides to u8"]
    F --> G["UNLIKELY(!(v1 op v2))"]
    G -- "false (common path)" --> H["continue execution"]
    G -- "true (assertion failed)" --> I["LOGMSG(l_FATAL, ...)"]
    I --> J["exitWrapper / process termination"]
```

Sources: [src/common.h:59-72]()

---

## `runArgs_t` — Runtime Configuration

`runArgs_t` is the single struct that aggregates all parsed CLI flags. It is populated by argument parsing in `vdexExtractor.c` and passed by pointer to every major subsystem that needs to know the operational mode or user preferences.

[src/common.h:91-100]()

| Field | Type | Purpose |
|---|---|---|
| `outputDir` | `char *` | Path to the directory where extracted DEX files are written |
| `fileOverride` | `bool` | When true, overwrite existing output files instead of skipping |
| `unquicken` | `bool` | When true, apply unquickening decompilation (default mode) |
| `enableDisassembler` | `bool` | When true, run the integrated DEX disassembler during processing |
| `ignoreCrc` | `bool` | When true, continue processing even if CRC validation fails |
| `dumpDeps` | `bool` | When true, parse and print the VerifierDeps section |
| `newCrcFile` | `char *` | Path to a file containing new CRC values for `--new-crc` mode |
| `getApi` | `bool` | When true, report the detected Vdex API level and exit |

**Diagram: `runArgs_t` fields mapped to CLI flags**

```mermaid
graph LR
    subgraph "runArgs_t struct"
        outputDir["outputDir"]
        fileOverride["fileOverride"]
        unquicken["unquicken"]
        enableDisassembler["enableDisassembler"]
        ignoreCrc["ignoreCrc"]
        dumpDeps["dumpDeps"]
        newCrcFile["newCrcFile"]
        getApi["getApi"]
    end

    subgraph "CLI flags (vdexExtractor.c)"
        f1["--output / -o"]
        f2["--file-override"]
        f3["--no-unquicken (inverts)"]
        f4["--dis"]
        f5["--ignore-crc-error"]
        f6["--deps"]
        f7["--new-crc"]
        f8["--get-api"]
    end

    f1 --> outputDir
    f2 --> fileOverride
    f3 --> unquicken
    f4 --> enableDisassembler
    f5 --> ignoreCrc
    f6 --> dumpDeps
    f7 --> newCrcFile
    f8 --> getApi
```

Sources: [src/common.h:91-100]()

---

## `infiles_t` — Input File List

`infiles_t` holds the resolved list of input files to process. It is populated by `utils_init` / `utils_readdir` (see [5.2](#5.2)) and iterated by the main file-processing loop in `vdexExtractor.c`.

[src/common.h:85-89]()

| Field | Type | Purpose |
|---|---|---|
| `inputFile` | `char *` | The raw path as provided by the user (single file or directory) |
| `files` | `char **` | Heap-allocated array of resolved individual file paths |
| `fileCnt` | `size_t` | Number of entries in `files` |

When the user specifies a directory, `utils_readdir` recursively scans it and populates `files` with every matching `.vdex` path found. When a single file path is given, `files` contains exactly one entry.

---

## `exitWrapper`

[src/common.h:102]()

```c
extern void exitWrapper(int);
```

`exitWrapper` is declared as an external function in `common.h` and defined in `vdexExtractor.c`. It is called by the logging system's `l_FATAL` path after emitting an error message, ensuring a controlled process exit. The single `int` parameter is the exit status code passed to the underlying `exit()` call.

---

## Program Identity Constants

[src/common.h:74-83]()

Three preprocessor constants define program identity:

| Constant | Value | Use |
|---|---|---|
| `PROG_NAME` | `"vdexExtractor"` | Used in log output and `--help` text |
| `PROG_VERSION` | `"0.6.0"` (release) or `VERSION` (dev) | Reported via `--version` flag |
| `PROG_AUTHORS` | Multi-line string | Displayed in `--help` output |

The `IS_DEV_VER` preprocessor symbol (commented out by default) switches `PROG_VERSION` from the hardcoded release string to the `VERSION` macro, which would be supplied by the build system.

---

## Dependency Overview

**Diagram: `common.h` as a shared foundation**

```mermaid
graph TD
    common_h["src/common.h"]

    subgraph "Provides"
        types["u1/u2/u4/u8, s1/s2/s4/s8\nunaligned_u4, unaligned_s4"]
        macros["LIKELY, UNLIKELY\nCHECK, CHECK_EQ, CHECK_NE\nCHECK_LT, CHECK_LE, CHECK_GT, CHECK_GE"]
        structs["runArgs_t\ninfiles_t"]
        decl["extern exitWrapper(int)"]
        consts["PROG_NAME\nPROG_VERSION\nPROG_AUTHORS"]
    end

    common_h --> types
    common_h --> macros
    common_h --> structs
    common_h --> decl
    common_h --> consts

    log_h["src/log.h"] --> common_h

    common_h --> vdexExtractor_c["src/vdexExtractor.c"]
    common_h --> vdex_api_c["src/vdex_api.c"]
    common_h --> dex_c["src/dex.c"]
    common_h --> utils_c["src/utils.c"]
    common_h --> backends["src/vdex_backend_*.c"]
    common_h --> parsers["src/vdex_006/010/019/021.c"]
```

Sources: [src/common.h:1-104]()

---

# Page: Vdex Version Dispatch

# Vdex Version Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vdex/vdex_019.h](src/vdex/vdex_019.h)
- [src/vdex_api.c](src/vdex_api.c)
- [src/vdex_api.h](src/vdex_api.h)

</details>



This page documents the version dispatch abstraction layer in `src/vdex_api.c` and `src/vdex_api.h`. It covers the `vdex_api_env_t` vtable structure, the `vdexApi_initEnv` function that selects the correct per-version backend by probing magic bytes, and the two standalone functions `vdexApi_printApiLevel` and `vdexApi_updateChecksums`.

For documentation on the per-version parsers and headers themselves (e.g., `vdexHeader_006`, `vdex_019_GetNextDexFileData`), see [Per-Version Vdex Parsers](#4.1). For the processing backends and decompilers invoked through this layer, see [Processing Backends](#4.2) and [Unquickening Decompiler](#4.3).

---

## Role in the Architecture

The codebase supports four Vdex format versions, each with distinct binary layouts, header structures, and processing logic. Rather than scattering version checks throughout `main()`, all version-specific behaviour is hidden behind a small vtable — `vdex_api_env_t`. The entry point (`vdexExtractor.c`) calls `vdexApi_initEnv` once per file; from that point on it works exclusively through the populated function pointers, with no further version awareness.

**Version-to-API-level mapping:**

| Vdex Version String | Android API Level | Parser Header | Backend |
|---|---|---|---|
| `006` | API 26 (Oreo) | `vdex_006.h` | `vdex_backend_006.c` |
| `010` | API 27 (Oreo MR1) | `vdex_010.h` | `vdex_backend_010.c` |
| `019` | API 28 (Pie) | `vdex_019.h` | `vdex_backend_019.c` |
| `021` | API 29 (Android 10) | `vdex_021.h` | `vdex_backend_019.c` (shared) |

Sources: [src/vdex_api.c:35-63](), [src/vdex_api.c:142-172]()

---

## The `vdex_api_env_t` Vtable

`vdex_api_env_t` is a plain C struct of three function pointers defined in [src/vdex_api.h:28-32](). Once populated by `vdexApi_initEnv`, callers invoke all per-file operations through this struct.

| Field | Signature | Purpose |
|---|---|---|
| `dumpHeaderInfo` | `void (*)(const u1 *)` | Log Vdex header fields to configured output |
| `dumpDepsInfo` | `void (*)(const u1 *)` | Parse and log the VerifierDeps section |
| `process` | `int (*)(const char *, const u1 *, size_t, const runArgs_t *)` | Run class/method iteration, unquickening, and DEX extraction |

The `process` pointer carries the file path (`const char *`), the memory-mapped buffer (`const u1 *`), the buffer size (`size_t`), and the full runtime configuration (`const runArgs_t *`).

**Diagram: `vdex_api_env_t` struct and its concrete implementations**

```mermaid
classDiagram
    class vdex_api_env_t {
        +dumpHeaderInfo(const u1*)
        +dumpDepsInfo(const u1*)
        +process(const char*, const u1*, size_t, const runArgs_t*)
    }

    class vdex_006 {
        +vdex_006_dumpHeaderInfo()
        +vdex_006_dumpDepsInfo()
        +vdex_006_process()
    }

    class vdex_010 {
        +vdex_010_dumpHeaderInfo()
        +vdex_010_dumpDepsInfo()
        +vdex_010_process()
    }

    class vdex_019 {
        +vdex_019_dumpHeaderInfo()
        +vdex_019_dumpDepsInfo()
        +vdex_019_process()
    }

    class vdex_021 {
        +vdex_021_dumpHeaderInfo()
        +vdex_021_dumpDepsInfo()
        +vdex_021_process()
    }

    vdex_api_env_t <|.. vdex_006 : "version 006"
    vdex_api_env_t <|.. vdex_010 : "version 010"
    vdex_api_env_t <|.. vdex_019 : "version 019"
    vdex_api_env_t <|.. vdex_021 : "version 021"
```

Sources: [src/vdex_api.h:28-32](), [src/vdex_api.c:35-63]()

---

## `vdexApi_initEnv` — Version Detection and Dispatch

`vdexApi_initEnv` is the sole entry point for version selection. It takes a pointer to the memory-mapped Vdex file buffer and an output `vdex_api_env_t *` to populate.

Internally, it calls each version's `isValidVdex` function in a fixed priority order (006 → 010 → 019 → 021). The first match wins. Each `isValidVdex` function validates both the 4-byte magic prefix (`vdex`) and the version bytes embedded in the header.

**Diagram: `vdexApi_initEnv` control flow**

```mermaid
flowchart TD
    A["vdexApi_initEnv(cursor, env)"] --> B["vdex_006_isValidVdex(cursor)"]
    B -- "true" --> C["env->dumpHeaderInfo = vdex_006_dumpHeaderInfo\nenv->dumpDepsInfo = vdex_006_dumpDepsInfo\nenv->process = vdex_006_process\nreturn true"]
    B -- "false" --> D["vdex_010_isValidVdex(cursor)"]
    D -- "true" --> E["env->dumpHeaderInfo = vdex_010_dumpHeaderInfo\nenv->dumpDepsInfo = vdex_010_dumpDepsInfo\nenv->process = vdex_010_process\nreturn true"]
    D -- "false" --> F["vdex_019_isValidVdex(cursor)"]
    F -- "true" --> G["env->dumpHeaderInfo = vdex_019_dumpHeaderInfo\nenv->dumpDepsInfo = vdex_019_dumpDepsInfo\nenv->process = vdex_019_process\nreturn true"]
    F -- "false" --> H["vdex_021_isValidVdex(cursor)"]
    H -- "true" --> I["env->dumpHeaderInfo = vdex_021_dumpHeaderInfo\nenv->dumpDepsInfo = vdex_021_dumpDepsInfo\nenv->process = vdex_021_process\nreturn true"]
    H -- "false" --> J["LOGMSG(l_ERROR, Unsupported Vdex version)\nreturn false"]
```

If `vdexApi_initEnv` returns `false`, the calling loop in `main()` skips the file and continues to the next input.

Sources: [src/vdex_api.c:35-63]()

---

## `vdexApi_printApiLevel` — API Level Reporting

`vdexApi_printApiLevel` [src/vdex_api.c:142-172]() maps a Vdex file directly to its Android API level string and prints it to stdout via `log_raw`. It does **not** populate a `vdex_api_env_t`; it is a standalone utility for the `--get-api` operational mode (see [Command-Line Reference](#1.2)).

The function:
1. Memory-maps the input file with `utils_mapFileToRead`.
2. Probes using the same four `isValidVdex` calls in the same order.
3. Calls `log_raw` with the corresponding API level string (`"API-26\n"`, `"API-27\n"`, `"API-28\n"`, or `"API-29\n"`).
4. Returns `false` (without printing) for unrecognised versions.
5. Unmaps the file unconditionally via `munmap` in the `fini` label.

**Version → API level output:**

| `isValidVdex` check | `log_raw` output |
|---|---|
| `vdex_006_isValidVdex` | `API-26` |
| `vdex_010_isValidVdex` | `API-27` |
| `vdex_019_isValidVdex` | `API-28` |
| `vdex_021_isValidVdex` | `API-29` |

Sources: [src/vdex_api.c:142-172]()

---

## `vdexApi_updateChecksums` — In-Place Location Checksum Patching

`vdexApi_updateChecksums` [src/vdex_api.c:65-140]() implements the `--new-crc` operational mode. It modifies the location checksum array stored in a Vdex file's header section and writes the result to a new `_updated.vdex` file.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `inVdexFileName` | `const char *` | Path to source Vdex file |
| `nCsums` | `int` | Number of checksum values provided |
| `checksums` | `u4 *` | Array of new CRC-32 values |
| `pRunArgs` | `const runArgs_t *` | Runtime config (output directory etc.) |

**Control flow:**

1. Memory-maps the input file with `utils_mapFileToRead`.
2. Probes version using the four `isValidVdex` functions.
3. Casts the buffer to the version-specific header type (e.g., `vdexHeader_006`, `vdexHeader_010`, `vdexHeader_019`, `vdexHeader_021`) to read `numberOfDexFiles`.
4. Validates that `nCsums == numberOfDexFiles`; returns an error if they differ.
5. Iterates over each index `i` and calls the version-specific `SetLocationChecksum(buf, i, checksums[i])`.
6. Passes the modified buffer to `outWriter_VdexFile` to write `_updated.vdex`.
7. Unmaps and closes the file descriptor at `fini`.

**Version-specific `SetLocationChecksum` functions used:**

| Version | Function called |
|---|---|
| 006 | `vdex_006_SetLocationChecksum` |
| 010 | `vdex_010_SetLocationChecksum` |
| 019 | `vdex_019_SetLocationChecksum` |
| 021 | `vdex_021_SetLocationChecksum` |

Because `SetLocationChecksum` operates on the live mmap buffer, modifications are made in memory before the entire buffer is written out as a new file by `outWriter_VdexFile`. The original input file is never modified.

Sources: [src/vdex_api.c:65-140]()

---

## Summary: Public API of `vdex_api`

```
src/vdex_api.h
```

| Function | Used by | Purpose |
|---|---|---|
| `vdexApi_initEnv(cursor, env)` | `main()` (standard extraction mode) | Populate `vdex_api_env_t` for a given file |
| `vdexApi_printApiLevel(inVdexFileName)` | `main()` (`--get-api` mode) | Print `API-NN` string to stdout |
| `vdexApi_updateChecksums(inVdexFileName, nCsums, checksums, pRunArgs)` | `main()` (`--new-crc` mode) | Patch location checksums, write `_updated.vdex` |

Sources: [src/vdex_api.h:34-36](), [src/vdex_api.c:35-172]()

---

# Page: DEX and CDEX File Format

# DEX and CDEX File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dex.c](src/dex.c)
- [src/dex.h](src/dex.h)

</details>



This page documents the binary format of standard DEX and Compact DEX (CDEX) files as modeled in the vdexExtractor codebase. It covers magic byte identification, header memory layouts, section organization, ID table structures, class and code item representations, and CDEX-specific encoding differences.

For the parsing API built on top of these structures (accessor functions, LEB128 utilities, CRC computation), see [DEX Parsing API](#3.1). For instruction-level encoding within code items, see [Instruction Processing](#3.2). For how DEX/CDEX files are embedded within Vdex containers, see [Vdex File Processing](#4).

---

## File Type Identification

The `dexType` enum ([src/dex.h:75]()) classifies any buffer as one of three values:

| Value | Meaning |
|---|---|
| `kDexInvalid` (0) | Not a recognized DEX or CDEX file |
| `kNormalDex` (1) | Standard DEX file |
| `kCompactDex` (2) | Compact DEX (CDEX) file |

The function `dex_checkType` ([src/dex.c:346-356]()) performs a `memcmp` against the leading magic bytes of a buffer and returns the appropriate `dexType`. All subsequent accessor functions dispatch on this type to read from either `dexHeader` or `cdexHeader`.

### Magic Bytes and Supported Versions

**Standard DEX** magic is the 4-byte sequence `dex\n`, followed by a 4-byte version string and a null terminator. Supported versions are defined in `kDexMagicVersions` ([src/dex.h:59-67]()):

| Version String | Android Release |
|---|---|
| `035\0` | Baseline |
| `037\0` | — |
| `038\0` | Android O |
| `039\0` | Beyond Android O |

**Compact DEX** magic is the 4-byte sequence `cdex`, followed by a version string. The only supported version is defined in `kCDexMagicVersions` ([src/dex.h:69-73]()):

| Version String | Android Release |
|---|---|
| `001\0` | Android P and above |

The `dexMagic` struct ([src/dex.h:77-80]()) holds both fields:

```
typedef struct __attribute__((packed)) {
  char dex[4];   // "dex\n" or "cdex"
  char ver[4];   // e.g. "035\0"
} dexMagic;
```

---

## Header Structures

### Standard DEX: `dexHeader`

Defined at [src/dex.h:82-106](). All fields are `u4` (32-bit unsigned little-endian), packed with no padding.

**Diagram: `dexHeader` Field Layout**

```mermaid
block-beta
  columns 1
  block:hdr["dexHeader (112 bytes)"]
    A["magic (8 bytes): dexMagic"]
    B["checksum: u4 — Adler-32 of bytes after this field"]
    C["signature (20 bytes): SHA-1"]
    D["fileSize: u4"]
    E["headerSize: u4 — must equal sizeof(dexHeader)"]
    F["endianTag: u4"]
    G["linkSize: u4 / linkOff: u4"]
    H["mapOff: u4"]
    I["stringIdsSize: u4 / stringIdsOff: u4"]
    J["typeIdsSize: u4 / typeIdsOff: u4"]
    K["protoIdsSize: u4 / protoIdsOff: u4"]
    L["fieldIdsSize: u4 / fieldIdsOff: u4"]
    M["methodIdsSize: u4 / methodIdsOff: u4"]
    N["classDefsSize: u4 / classDefsOff: u4"]
    O["dataSize: u4 / dataOff: u4"]
  end
```

Sources: [src/dex.h:82-106]()

### Compact DEX: `cdexHeader`

Defined at [src/dex.h:108-138](). It is a strict superset of `dexHeader` — the first 112 bytes are identical, followed by six additional CDEX-only fields.

| Field | Type | Description |
|---|---|---|
| `featureFlags` | `u4` | Bitmask of optional CDEX features enabled |
| `debugInfoOffsetsPos` | `u4` | File offset of the debug info offsets section |
| `debugInfoOffsetsTableOffset` | `u4` | Offset of the lookup table within the debug info offsets section |
| `debugInfoBase` | `u4` | Base value used when decoding debug info offsets |
| `ownedDataBegin` | `u4` | Start of data section exclusively owned by this CDEX file |
| `ownedDataEnd` | `u4` | End (exclusive) of data section exclusively owned by this CDEX file |

The `ownedDataBegin` and `ownedDataEnd` fields are critical when extracting CDEX files from a Vdex container, because multiple CDEX files within a single Vdex share a data section. The backend uses these fields to reconstruct the standalone CDEX file by appending the owned data slice. See [Processing Backends](#4.2) for details.

**Diagram: `cdexHeader` Extension over `dexHeader`**

```mermaid
block-beta
  columns 1
  block:base["dexHeader fields (112 bytes) — identical layout"]
    F1["magic, checksum, signature, fileSize, headerSize, endianTag"]
    F2["linkSize, linkOff, mapOff"]
    F3["stringIds, typeIds, protoIds, fieldIds, methodIds, classDefs, data"]
  end
  block:ext["cdexHeader-only extension (24 bytes)"]
    E1["featureFlags: u4"]
    E2["debugInfoOffsetsPos: u4"]
    E3["debugInfoOffsetsTableOffset: u4"]
    E4["debugInfoBase: u4"]
    E5["ownedDataBegin: u4"]
    E6["ownedDataEnd: u4"]
  end
  base --> ext
```

Sources: [src/dex.h:108-138](), [src/dex.c:580-608]()

---

## Section Organization

Every DEX or CDEX file is organized as a set of indexed sections. The header contains a `(size, offset)` pair for each section. Offsets are byte offsets from the start of the file.

**Diagram: DEX Section Map**

```mermaid
flowchart TD
  H["dexHeader / cdexHeader"]
  SI["String ID Table\n(stringIdsSize × dexStringId)"]
  TI["Type ID Table\n(typeIdsSize × dexTypeId)"]
  PI["Proto ID Table\n(protoIdsSize × dexProtoId)"]
  FI["Field ID Table\n(fieldIdsSize × dexFieldId)"]
  MI["Method ID Table\n(methodIdsSize × dexMethodId)"]
  CD["Class Def Table\n(classDefsSize × dexClassDef)"]
  DA["Data Section\n(string data, code items,\nclass data, annotations, ...)"]
  MAP["Map List\n(dexMapList at mapOff)"]

  H -->|"stringIdsOff"| SI
  H -->|"typeIdsOff"| TI
  H -->|"protoIdsOff"| PI
  H -->|"fieldIdsOff"| FI
  H -->|"methodIdsOff"| MI
  H -->|"classDefsOff"| CD
  H -->|"dataOff"| DA
  H -->|"mapOff"| MAP

  SI -->|"stringDataOff → data section"| DA
  PI -->|"parametersOff → data section"| DA
  CD -->|"classDataOff → data section"| DA
  CD -->|"staticValuesOff → data section"| DA
```

Sources: [src/dex.h:82-106](), [src/dex.c:468-578]()

> **CDEX data address:** In standard DEX, all section offsets are relative to the start of the file buffer. In CDEX, the data section may be located at a different base address, resolved by `dex_getDataAddr` ([src/dex.c:610-616]()). For normal DEX, it returns `cursor`; for CDEX, it returns `cursor + dex_getDataOff(cursor)`. All data-relative lookups (string data, class data, proto parameters) use `dex_getDataAddr` rather than the raw buffer pointer.

---

## ID Table Entry Structures

These fixed-size, packed structs form the index tables that reference data in the data section.

**Diagram: ID Structures and Their Relationships**

```mermaid
erDiagram
  dexStringId {
    u4 stringDataOff
  }
  dexTypeId {
    u4 descriptorIdx
  }
  dexProtoId {
    u4 shortyIdx
    u4 returnTypeIdx
    u4 parametersOff
  }
  dexFieldId {
    u2 classIdx
    u2 typeIdx
    u4 nameIdx
  }
  dexMethodId {
    u2 classIdx
    u2 protoIdx
    u4 nameIdx
  }
  dexClassDef {
    u4 classIdx
    u4 accessFlags
    u4 superclassOdx
    u4 interfacesOff
    u4 sourceFileIdx
    u4 annotationsOff
    u4 classDataOff
    u4 staticValuesOff
  }

  dexTypeId ||--|| dexStringId : "descriptorIdx -> string"
  dexFieldId ||--|| dexTypeId : "classIdx -> type"
  dexFieldId ||--|| dexTypeId : "typeIdx -> type"
  dexFieldId ||--|| dexStringId : "nameIdx -> string"
  dexMethodId ||--|| dexTypeId : "classIdx -> type"
  dexMethodId ||--|| dexProtoId : "protoIdx -> proto"
  dexMethodId ||--|| dexStringId : "nameIdx -> string"
  dexProtoId ||--|| dexStringId : "shortyIdx -> string"
  dexProtoId ||--|| dexTypeId : "returnTypeIdx -> type"
  dexClassDef ||--|| dexTypeId : "classIdx -> type"
```

Sources: [src/dex.h:140-175]()

---

## Class Data Structures

Class bodies are stored in the data section, referenced by `dexClassDef.classDataOff`. They are encoded as a sequence of ULEB128 values, not as fixed-size structs.

### `dexClassDataHeader`

Parsed by `dex_readClassDataHeader` ([src/dex.c:816-821]()):

| Field | Type | Description |
|---|---|---|
| `staticFieldsSize` | ULEB128 → `u4` | Number of static fields |
| `instanceFieldsSize` | ULEB128 → `u4` | Number of instance fields |
| `directMethodsSize` | ULEB128 → `u4` | Number of direct methods |
| `virtualMethodsSize` | ULEB128 → `u4` | Number of virtual methods |

### `dexField`

Parsed by `dex_readClassDataField` ([src/dex.c:823-826]()):

| Field | Type | Description |
|---|---|---|
| `fieldIdx` | ULEB128 → `u4` | Index delta into field ID table |
| `accessFlags` | ULEB128 → `u4` | Encoded access flags (may include hidden API bits) |

### `dexMethod`

Parsed by `dex_readClassDataMethod` ([src/dex.c:828-832]()):

| Field | Type | Description |
|---|---|---|
| `methodIdx` | ULEB128 → `u4` | Index delta into method ID table |
| `accessFlags` | ULEB128 → `u4` | Encoded access flags |
| `codeOff` | ULEB128 → `u4` | Byte offset to the code item, or 0 if abstract/native |

---

## Code Item Structures

### Standard DEX: `dexCode`

Defined at [src/dex.h:198-218](). 4-byte aligned, all fields are fixed-size.

| Field | Type | Description |
|---|---|---|
| `registersSize` | `u2` | Total register count (locals + parameters) |
| `insSize` | `u2` | Words of incoming arguments |
| `outsSize` | `u2` | Words of outgoing argument space |
| `triesSize` | `u2` | Number of `try_item` entries |
| `debugInfoOff` | `u4` | File offset to debug info stream |
| `insnsSize` | `u4` | Instruction array length in 16-bit code units |
| `insns[1]` | `u2[]` | Bytecode array |

### Compact DEX: `cdexCode`

Defined at [src/dex.h:220-231](). 2-byte aligned with a compact encoding.

| Field | Type | Description |
|---|---|---|
| `fields` | `u2` | Packed nibbles: `[registers_size:4][ins_size:4][outs_size:4][tries_size:4]` |
| `insnsCountAndFlags` | `u2` | `flags:5` (pre-header flags) \| `insnsCount:11` |
| `insns[1]` | `u2[]` | Bytecode array |

The compact encoding requires decoding via `dex_DecodeCDexFields` ([src/dex.c:1302-1349]()). When any of the 4-bit nibble fields overflow (value ≥ 16), the excess is stored in optional **pre-header** `u2` words placed immediately before the `cdexCode` struct in memory. The presence of each pre-header word is indicated by bits in `insnsCountAndFlags`:

| Bit Flag Constant | Bit Position | Pre-header Contains |
|---|---|---|
| `kFlagPreHeaderRegisterSize` | 0 | Extra `registersSize` |
| `kFlagPreHeaderInsSize` | 1 | Extra `insSize` |
| `kFlagPreHeaderOutsSize` | 2 | Extra `outsSize` |
| `kFlagPreHeaderTriesSize` | 3 | Extra `triesSize` |
| `kFlagPreHeaderInsnsSize` | 4 | Extra `insnsCount` (split over two `u2` words: high 16 bits then low 16 bits) |

The instruction count shift is defined as `kInsnsSizeShift = 5`, so `insnsCountAndFlags >> 5` gives the low 11 bits of the instruction count.

Sources: [src/dex.h:33-48](), [src/dex.h:220-231](), [src/dex.c:1302-1349]()

---

## Checksum

Both `dexHeader` and `cdexHeader` include a `checksum` field at byte offset 8 (immediately after the 8-byte magic). The checksum is an **Adler-32** of all bytes in the file starting from byte offset 12 (i.e., excluding the magic and the checksum field itself).

- `dex_computeDexCRC` ([src/dex.c:692-698]()) computes the Adler-32 using zlib's `adler32`.
- `dex_repairDexCRC` ([src/dex.c:700-703]()) recomputes and writes it back in-place.

The constant `non_sum = sizeof(dexMagic) + sizeof(u4)` (= 8 + 4 = 12) determines the skip region.

---

## Validation Functions

| Function | Location | What it checks |
|---|---|---|
| `dex_checkType` | [src/dex.c:346-356]() | Magic prefix only; returns `dexType` |
| `dex_isValidDex` | [src/dex.c:358-378]() | `headerSize == sizeof(dexHeader)` AND magic AND version string in `kDexMagicVersions` |
| `dex_isValidCDex` | [src/dex.c:380-402]() | `headerSize == sizeof(cdexHeader)` AND magic AND version string in `kCDexMagicVersions` |

Sources: [src/dex.c:346-402](), [src/dex.h:51-73]()

---

## Accessor Dispatch Pattern

Every header field has a corresponding accessor function in `dex.c` that dispatches on `dex_checkType` to read from the correct struct type. For example, `dex_getStringIdsSize` ([src/dex.c:468-474]()) reads from `dexHeader` or `cdexHeader` depending on the detected type. CDEX-only fields (`featureFlags`, `debugInfoOffsetsPos`, etc.) use `CHECK(dex_checkType(cursor) == kCompactDex)` to enforce they are only called on CDEX buffers.

**Diagram: Accessor Dispatch**

```mermaid
flowchart TD
  caller["Caller passes const u1* cursor"]
  check["dex_checkType(cursor)\nmemcmp kDexMagic / kCDexMagic"]
  normal["Cast to dexHeader*\nread field"]
  compact["Cast to cdexHeader*\nread field"]
  cdex_only["CDEX-only accessors\n(dex_getFeatureFlags,\ndex_getOwnedDataBegin, ...)"]
  guard["CHECK(kCompactDex)\naborts if called on normal DEX"]

  caller --> check
  check -->|"kNormalDex"| normal
  check -->|"kCompactDex"| compact
  compact --> cdex_only
  cdex_only --> guard
```

Sources: [src/dex.c:468-608](), [src/dex.h:292-322]()

---

## Access Flag Encoding (Hidden API Bits)

Android's hidden API restriction mechanism encodes extra metadata into the access flags field of class data entries in a Vdex file. The unhiding process is handled by `dex_unhideAccessFlags` ([src/dex.c:1373-1381]()) and `dex_decodeAccessFlagsFromDex` ([src/dex.c:1364-1371]()).

The encoding uses two bits within the `accessFlags` ULEB128:
- **First bit:** `kAccVisibilityFlags` determines if the first hidden bit is set (checked via `IsFirstBitSet`).
- **Second bit:** Depends on whether `kAccNative` is set — either `kAccDexHiddenBitNative` or `kAccDexHiddenBit`.

The `dex_unhideAccessFlags` function walks back through the ULEB128 stream using `dex_reverseSearchULeb128`, then overwrites the flags value in-place with `dex_updateULeb128`. For methods, it walks back an extra ULEB128 field (the `methodIdx` delta) before reaching the `accessFlags`.

Sources: [src/dex.c:1364-1381](), [src/dex.h:417-420]()

---

# Page: DEX Parsing API

# DEX Parsing API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dex.c](src/dex.c)
- [src/dex.h](src/dex.h)

</details>



The DEX Parsing API is the shared low-level library for reading, validating, and modifying DEX and Compact DEX (CDex) file buffers in memory. It is implemented in [src/dex.c]() and declared in [src/dex.h](). All higher-level subsystems — the per-version Vdex processing backends, the unquickening decompilers, and the integrated disassembler — call into this API rather than reading DEX binary structures directly.

This page covers type detection, header field access, section-table lookups, string and signature extraction, LEB128 encoding utilities, class data and code item access, access flag manipulation, and CRC computation. For the instruction-level API that this layer depends on, see [Instruction Processing](#3.2). For the disassembler functions that consume the output of these accessors, see [Integrated Disassembler](#3.3). For the file format structures themselves, see [DEX and CDEX File Format](#3).

---

## Overview

Every function in the API accepts a `const u1 *cursor` pointing to the start of a mapped DEX or CDex file buffer. The API is format-transparent: most accessors branch internally on `dex_checkType()` so callers do not need to distinguish between `dexHeader` and `cdexHeader` manually.

**Function families at a glance:**

| Category | Representative functions |
|---|---|
| Type detection & validation | `dex_checkType`, `dex_isValidDex`, `dex_isValidCDex` |
| Header field accessors | `dex_getMagic`, `dex_getFileSize`, `dex_getStringIdsSize`, … |
| CDex-only header accessors | `dex_getFeatureFlags`, `dex_getOwnedDataBegin`, … |
| Section-table lookups | `dex_getStringId`, `dex_getClassDef`, `dex_getMethodId`, … |
| String & signature extraction | `dex_getStringDataByIdx`, `dex_getMethodSignature`, `dex_getProtoSignature` |
| LEB128 encoding | `dex_readULeb128`, `dex_writeULeb128`, `dex_updateULeb128`, `dex_readSLeb128` |
| Class data / code item access | `dex_readClassDataHeader`, `dex_readClassDataMethod`, `dex_getCodeItemInfo` |
| Access flag manipulation | `dex_decodeAccessFlagsFromDex`, `dex_unhideAccessFlags` |
| CRC | `dex_computeDexCRC`, `dex_repairDexCRC` |
| Descriptor conversion | `dex_descriptorToDot`, `dex_descriptorClassToDot`, `dex_descriptorClassToDotLong` |
| Disassembler control | `dex_setDisassemblerStatus`, `dex_dumpInstruction` |

---

## Type Detection and Validation

**Figure 1 — Type detection call graph**

```mermaid
flowchart TD
    caller["Caller (backend / validator)"]
    dex_checkType["dex_checkType(cursor)\nreturns dexType enum"]
    isValid["dex_isValidDex(cursor)\nor dex_isValidCDex(cursor)"]
    kNormalDex["kNormalDex (1)"]
    kCompactDex["kCompactDex (2)"]
    kDexInvalid["kDexInvalid (0)"]
    kDexMagic["kDexMagic[] = 'dex\\n'"]
    kCDexMagic["kCDexMagic[] = 'cdex'"]
    kDexMagicVersions["kDexMagicVersions\n035 037 038 039"]
    kCDexMagicVersions["kCDexMagicVersions\n001"]

    caller --> dex_checkType
    caller --> isValid
    dex_checkType --> kNormalDex
    dex_checkType --> kCompactDex
    dex_checkType --> kDexInvalid
    dex_checkType --> kDexMagic
    dex_checkType --> kCDexMagic
    isValid --> kDexMagicVersions
    isValid --> kCDexMagicVersions
```

Sources: [src/dex.c:346-402](), [src/dex.h:51-75]()

### `dex_checkType`

[src/dex.c:346-356]()

Compares the first four bytes of the buffer against `kDexMagic` (`dex\n`) and `kCDexMagic` (`cdex`). Returns `dexType`:

| Return value | Meaning |
|---|---|
| `kNormalDex` (1) | Standard DEX |
| `kCompactDex` (2) | Compact DEX |
| `kDexInvalid` (0) | Unrecognised magic |

### `dex_isValidDex` / `dex_isValidCDex`

[src/dex.c:358-402]()

Performs deeper validation beyond the magic prefix:

- Checks that `headerSize` equals the expected struct size (`sizeof(dexHeader)` or `sizeof(cdexHeader)`).
- Iterates `kDexMagicVersions` (4 versions: `035`, `037`, `038`, `039`) or `kCDexMagicVersions` (1 version: `001`) to confirm the version string at `magic.ver` is known.

These functions are called by per-version Vdex parsers before handing off to backends.

---

## Data Structures

The following packed structs, defined in [src/dex.h:77-270](), are the in-memory representations of DEX binary sections. The API reads them by casting the raw buffer pointer.

**Figure 2 — Core struct relationships**

```mermaid
classDiagram
    class dexHeader {
        dexMagic magic
        u4 checksum
        u1 signature[20]
        u4 fileSize
        u4 headerSize
        u4 endianTag
        u4 stringIdsSize / Off
        u4 typeIdsSize / Off
        u4 protoIdsSize / Off
        u4 fieldIdsSize / Off
        u4 methodIdsSize / Off
        u4 classDefsSize / Off
        u4 dataSize / Off
    }
    class cdexHeader {
        <<extends dexHeader fields>>
        u4 featureFlags
        u4 debugInfoOffsetsPos
        u4 debugInfoOffsetsTableOffset
        u4 debugInfoBase
        u4 ownedDataBegin
        u4 ownedDataEnd
    }
    class dexStringId {
        u4 stringDataOff
    }
    class dexTypeId {
        u4 descriptorIdx
    }
    class dexProtoId {
        u4 shortyIdx
        u4 returnTypeIdx
        u4 parametersOff
    }
    class dexFieldId {
        u2 classIdx
        u2 typeIdx
        u4 nameIdx
    }
    class dexMethodId {
        u2 classIdx
        u2 protoIdx
        u4 nameIdx
    }
    class dexClassDef {
        u4 classIdx
        u4 accessFlags
        u4 superclassOdx
        u4 classDataOff
        u4 sourceFileIdx
    }
    class dexCode {
        u2 registersSize
        u2 insSize
        u2 outsSize
        u2 triesSize
        u4 debugInfoOff
        u4 insnsSize
        u2 insns[]
    }
    class cdexCode {
        u2 fields
        u2 insnsCountAndFlags
        u2 insns[]
    }
    class dexMethod {
        u4 methodIdx
        u4 accessFlags
        u4 codeOff
    }
    class dexField {
        u4 fieldIdx
        u4 accessFlags
    }
    class dexClassDataHeader {
        u4 staticFieldsSize
        u4 instanceFieldsSize
        u4 directMethodsSize
        u4 virtualMethodsSize
    }

    dexHeader --> dexStringId : stringIdsOff
    dexHeader --> dexTypeId : typeIdsOff
    dexHeader --> dexProtoId : protoIdsOff
    dexHeader --> dexFieldId : fieldIdsOff
    dexHeader --> dexMethodId : methodIdsOff
    dexHeader --> dexClassDef : classDefsOff
    dexClassDef --> dexClassDataHeader : classDataOff
    dexClassDataHeader --> dexField : static/instance fields
    dexClassDataHeader --> dexMethod : direct/virtual methods
    dexMethod --> dexCode : codeOff
```

Sources: [src/dex.h:77-270]()

---

## Header Field Accessors

All accessors follow the pattern: cast the buffer to `dexHeader *` or `cdexHeader *` based on `dex_checkType()`, then return the field value. All return `u4`.

**Common header accessors** — [src/dex.c:404-578]()

| Function | Field returned |
|---|---|
| `dex_getMagic` | `magic` (`dexMagic` struct) |
| `dex_getChecksum` | `checksum` |
| `dex_getFileSize` | `fileSize` |
| `dex_getHeaderSize` | `headerSize` |
| `dex_getEndianTag` | `endianTag` |
| `dex_getLinkSize` / `dex_getLinkOff` | `linkSize` / `linkOff` |
| `dex_getMapOff` | `mapOff` |
| `dex_getStringIdsSize` / `dex_getStringIdsOff` | `stringIdsSize` / `stringIdsOff` |
| `dex_getTypeIdsSize` / `dex_getTypeIdsOff` | `typeIdsSize` / `typeIdsOff` |
| `dex_getProtoIdsSize` / `dex_getProtoIdsOff` | `protoIdsSize` / `protoIdsOff` |
| `dex_getFieldIdsSize` / `dex_getFieldIdsOff` | `fieldIdsSize` / `fieldIdsOff` |
| `dex_getMethodIdsSize` / `dex_getMethodIdsOff` | `methodIdsSize` / `methodIdsOff` |
| `dex_getClassDefsSize` / `dex_getClassDefsOff` | `classDefsSize` / `classDefsOff` |
| `dex_getDataSize` / `dex_getDataOff` | `dataSize` / `dataOff` |

**CDex-only accessors** — [src/dex.c:580-608]()

These functions call `CHECK(dex_checkType(cursor) == kCompactDex)` before accessing fields; using them on a standard DEX buffer is a fatal error.

| Function | Field |
|---|---|
| `dex_getFeatureFlags` | `featureFlags` |
| `dex_getDebugInfoOffsetsPos` | `debugInfoOffsetsPos` |
| `dex_getDebugInfoOffsetsTableOffset` | `debugInfoOffsetsTableOffset` |
| `dex_getDebugInfoBase` | `debugInfoBase` |
| `dex_getOwnedDataBegin` | `ownedDataBegin` |
| `dex_getOwnedDataEnd` | `ownedDataEnd` |

### Data Base Address

`dex_getDataAddr` — [src/dex.c:610-616]()

For standard DEX, this returns `cursor` (the data section starts at offset 0 relative to the file). For CDex, it returns `cursor + dex_getDataOff(cursor)`. All offset-based lookups into the data section go through this function.

---

## Section-Table Lookups

These functions take a file buffer and an index, validate it against the corresponding `*Size` field using `CHECK_LT`, and return a typed pointer into the buffer.

**Figure 3 — Lookup flow for a method ID**

```mermaid
flowchart LR
    caller["Caller\n(e.g. backend loop)"]
    getMethodId["dex_getMethodId(dexFileBuf, idx)"]
    check["CHECK_LT(idx,\ndex_getMethodIdsSize(dexFileBuf))"]
    base["dexMethodId *base =\ndexFileBuf + dex_getMethodIdsOff(dexFileBuf)"]
    ret["return &base[idx]"]

    caller --> getMethodId --> check --> base --> ret
```

Sources: [src/dex.c:835-874]()

| Function | Index type | Returns |
|---|---|---|
| `dex_getStringId(buf, idx)` | `u4` | `const dexStringId *` |
| `dex_getTypeId(buf, idx)` | `u2` | `const dexTypeId *` |
| `dex_getProtoId(buf, idx)` | `u2` | `const dexProtoId *` |
| `dex_getFieldId(buf, idx)` | `u4` | `const dexFieldId *` |
| `dex_getMethodId(buf, idx)` | `u4` | `const dexMethodId *` |
| `dex_getClassDef(buf, idx)` | `u2` | `const dexClassDef *` |

All lookups are zero-cost aside from the bounds check; no copying occurs.

---

## String and Signature Extraction

**Figure 4 — String resolution chain**

```mermaid
flowchart TD
    dex_getStringByTypeIdx["dex_getStringByTypeIdx(buf, typeIdx)"]
    dex_getTypeId["dex_getTypeId(buf, typeIdx)"]
    dex_getStringDataByIdx["dex_getStringDataByIdx(buf, descriptorIdx)"]
    dex_getStringDataAndUtf16LengthByIdx["dex_getStringDataAndUtf16LengthByIdx(buf, idx, &len)"]
    dex_getStringDataAndUtf16Length["dex_getStringDataAndUtf16Length(buf, pStringId, &len)"]
    dex_readULeb128["dex_readULeb128(&ptr)\n(reads UTF-16 length prefix)"]
    raw["raw MUTF-8 string bytes"]

    dex_getStringByTypeIdx --> dex_getTypeId
    dex_getStringByTypeIdx --> dex_getStringDataByIdx
    dex_getStringDataByIdx --> dex_getStringDataAndUtf16LengthByIdx
    dex_getStringDataAndUtf16LengthByIdx --> dex_getStringDataAndUtf16Length
    dex_getStringDataAndUtf16Length --> dex_readULeb128
    dex_readULeb128 --> raw
```

Sources: [src/dex.c:876-932]()

### String Access

- `dex_getStringDataAndUtf16Length(buf, pStringId, utf16_length)` — resolves the `stringDataOff` in a `dexStringId`, reads the ULEB128 UTF-16 length prefix, and returns a pointer to the raw MUTF-8 bytes. The caller receives the length via an output parameter.
- `dex_getStringDataByIdx(buf, idx)` — convenience wrapper; discards the length.
- `dex_getStringByTypeIdx(buf, typeIdx)` — resolves a type index to its descriptor string in one call.

### Signature Extraction

- `dex_getMethodSignature(buf, pMethodId)` — delegates to `dex_getProtoSignature` via `pMethodId->protoIdx`.
- `dex_getProtoSignature(buf, pProtoId)` — [src/dex.c:904-932]() — dynamically allocates and returns a string in the form `(Lparam1;Lparam2;)Lreturn;`. Iterates `dex_getProtoParameters` to build the parameter list. **The caller is responsible for freeing the returned string.**
- `dex_getProtoParameters(buf, pProtoId)` — returns the `dexTypeList *` for the parameter list, or `NULL` if `parametersOff == 0`.

### Descriptor Helpers

| Function | Input | Output |
|---|---|---|
| `dex_getTypeDescriptor(buf, pTypeId)` | `dexTypeId *` | raw descriptor string (e.g. `Ljava/lang/String;`) |
| `dex_getFieldName(buf, pField)` | `dexFieldId *` | field name string |
| `dex_getFieldTypeDescriptor(buf, pField)` | `dexFieldId *` | field type descriptor |
| `dex_getFieldDeclaringClassDescriptor(buf, pField)` | `dexFieldId *` | class descriptor |
| `dex_getMethodName(buf, pMethod)` | `dexMethodId *` | method name string |
| `dex_getMethodDeclaringClassDescriptor(buf, pMethod)` | `dexMethodId *` | class descriptor |

Sources: [src/dex.c:943-970]()

---

## LEB128 Utilities

DEX stores class data fields, method indices, access flags, and code offsets as LEB128 sequences. These utilities read and write them in-place.

| Function | Direction | Type | Notes |
|---|---|---|---|
| `dex_readULeb128(pStream)` | read | unsigned | Advances `*pStream` past the value. Tolerates garbage high bits in byte 5. |
| `dex_writeULeb128(dest, value)` | write | unsigned | Returns pointer past the written bytes. |
| `dex_readSLeb128(data)` | read | signed | Sign-extends from the stop bit. |
| `dex_reverseSearchULeb128(end_ptr)` | scan | — | Walks backwards to find the start of a LEB128 value. Enforced to walk at most 5 bytes. |
| `dex_updateULeb128(dest, value)` | overwrite | unsigned | Rewrites a LEB128 in place. The new value must be `<=` the old value (checked via `CHECK_LE`). Pads with continuation bytes to preserve allocated space. |

Sources: [src/dex.c:714-781]()

`dex_updateULeb128` is the mechanism used by `dex_unhideAccessFlags` to rewrite access flags without displacing subsequent data in the class data stream.

---

## Class Data and Code Item Access

### Reading Class Data

Class data is stored as a sequence of LEB128-encoded fields in the data section. The three readers advance a cursor pointer:

- `dex_readClassDataHeader(cursor, pHeader)` — reads four ULEB128 counts: `staticFieldsSize`, `instanceFieldsSize`, `directMethodsSize`, `virtualMethodsSize`. [src/dex.c:816-821]()
- `dex_readClassDataField(cursor, pField)` — reads `fieldIdx` and `accessFlags`. [src/dex.c:823-826]()
- `dex_readClassDataMethod(cursor, pMethod)` — reads `methodIdx`, `accessFlags`, and `codeOff`. [src/dex.c:828-832]()

A typical class iteration pattern in backends:

```
dex_readClassDataHeader(&cursor, &header);
for each static field:  dex_readClassDataField(&cursor, &field)
for each instance field: dex_readClassDataField(&cursor, &field)
for each direct method:  dex_readClassDataMethod(&cursor, &method)
for each virtual method: dex_readClassDataMethod(&cursor, &method)
```

### Code Item Access

`dex_getCodeItemInfo(dexFileBuf, pDexMethod, &pCode, &codeSize)` — [src/dex.c:1351-1362]()

Abstracts the difference between `dexCode` (standard DEX) and `cdexCode` (Compact DEX):

- **Standard DEX**: casts `dataAddr + codeOff` to `dexCode *`, extracts `insns` pointer and `insnsSize`.
- **CDex**: casts to `cdexCode *`, extracts `insns` pointer, and calls `dex_DecodeCDexFields` with `decodeOnlyInsrCnt=true` to get the instruction count from the packed `insnsCountAndFlags` field.

### CDex Code Item Decoding

`dex_DecodeCDexFields(pCdexCode, insnsCount, registersSize, insSize, outsSize, triesSize, decodeOnlyInsrCnt)` — [src/dex.c:1302-1349]()

CDex packs `registers_size`, `ins_size`, `outs_size`, and `tries_size` into four 4-bit nibbles of the `fields` word, with overflow values stored in pre-header extension words before the `cdexCode` struct. The constants governing this are defined in [src/dex.h:33-47]():

| Constant | Meaning |
|---|---|
| `kRegistersSizeShift` (12) | Bit offset of `registers_size` in `fields` |
| `kInsSizeShift` (8) | Bit offset of `ins_size` |
| `kOutsSizeShift` (4) | Bit offset of `outs_size` |
| `kTriesSizeSizeShift` (0) | Bit offset of `tries_size` |
| `kInsnsSizeShift` (5) | Shift for the instruction count out of `insnsCountAndFlags` |
| `kFlagPreHeaderCombined` | Mask of all pre-header extension flags |

`dex_getFirstInstrOff(cursor, pDexMethod)` returns the byte offset of the first instruction, accounting for the size difference between `dexCode` and `cdexCode` structs. [src/dex.c:705-712]()

---

## Access Flag Decoding and Unhiding

ART uses two hidden flag bits within DEX access flags to encode hidden API restriction levels. These bits must be removed before writing a standard DEX output.

**Figure 5 — Access flag unhiding sequence**

```mermaid
flowchart TD
    rawFlags["raw accessFlags from class data stream\n(may contain hidden API bits)"]
    decode["dex_decodeAccessFlagsFromDex(dex_access_flags)\nIsFirstBitSet → XOR kAccVisibilityFlags\nGetSecondFlag → clear kAccDexHiddenBit or kAccDexHiddenBitNative"]
    newFlags["clean access flags\n(standard visibility bits only)"]
    unhide["dex_unhideAccessFlags(data_ptr, new_access_flags, is_method)"]
    reverse1["dex_reverseSearchULeb128(data_ptr)\nlocate start of accessFlags ULEB128"]
    reverse2["if is_method:\n  dex_reverseSearchULeb128 again\n  (skip methodIdx field)"]
    update["dex_updateULeb128(data_ptr, new_access_flags)\noverwrite in place"]

    rawFlags --> decode --> newFlags --> unhide
    unhide --> reverse1 --> reverse2 --> update
```

Sources: [src/dex.c:1364-1381](), [src/dex.h:271-277]()

- `dex_decodeAccessFlagsFromDex(flags)` — [src/dex.c:1364-1371]() — returns the access flags with hidden API bits stripped.
- `dex_unhideAccessFlags(data_ptr, new_access_flags, is_method)` — [src/dex.c:1373-1381]() — `data_ptr` must point **just past** the last byte of the encoded access flags field. The function reverse-searches to find the LEB128 start, skips an additional LEB128 if `is_method` (to get past `methodIdx`), then calls `dex_updateULeb128`.

---

## CRC Computation and Repair

`dex_computeDexCRC(buf, fileSz)` — [src/dex.c:692-698]()

Computes an Adler-32 checksum over the file buffer, skipping the first `sizeof(dexMagic) + sizeof(u4)` bytes (magic and the checksum field itself). Uses `adler32()` from zlib.

`dex_repairDexCRC(buf, fileSz)` — [src/dex.c:700-703]()

Calls `dex_computeDexCRC` and writes the result back into the checksum field at `buf + sizeof(dexMagic)`. The buffer must be writable. This is called by all backends after unquickening and before writing output. See [Processing Backends](#4.2).

---

## Descriptor Conversion

These functions convert internal DEX type descriptor strings to human-readable dot-notation form for display in dumps and disassembly output.

| Function | Input example | Output example |
|---|---|---|
| `dex_descriptorToDot` | `Ljava/lang/String;` | `java.lang.String` |
| `dex_descriptorToDot` | `[I` | `int[]` |
| `dex_descriptorClassToDot` | `Ljava/lang/String;` | `String` (simple name only) |
| `dex_descriptorClassToDotLong` | `Ljava/lang/String;` | `java.lang.String` (trims `L`/`;`, replaces `/` with `.`) |

Sources: [src/dex.c:1225-1300]()

`dex_descriptorToDot` handles primitive type labels (`I` → `int`, `Z` → `boolean`, etc.) via the internal `primitiveTypeLabel()` helper. Array prefixes (`[`) are counted and converted to `[]` suffixes. Both `$` and `/` separators are replaced with `.`.

---

## Disassembler Control

`dex_setDisassemblerStatus(bool)` and `dex_getDisassemblerStatus()` — [src/dex.c:1383-1384]()

Toggle the module-static `enableDisassembler` flag. When `false`, `dex_dumpInstruction` returns immediately without output. This gate is controlled by backends in response to the `--dis` CLI flag.

`dex_dumpHeaderInfo(cursor)` — [src/dex.c:618-690]()

Dumps all common header fields at `l_DEBUG` log level. For CDex files it additionally logs the six CDex-specific fields. Called via the `dumpHeaderInfo` vtable pointer in `vdex_api_env_t`.

`dex_dumpClassInfo` and `dex_dumpMethodInfo` are documented in [Integrated Disassembler](#3.3).

---

## Dependency Map

**Figure 6 — Who calls the DEX Parsing API**

```mermaid
flowchart TD
    vdex_backend_006["vdex_backend_006.c\nprocess()"]
    vdex_backend_010["vdex_backend_010.c\nprocess()"]
    vdex_backend_019["vdex_backend_019.c\nprocess()"]
    vdex_decompiler_006["vdex_decompiler_006.c\ndecompile()"]
    vdex_decompiler_010["vdex_decompiler_010.c\ndecompile()"]
    vdex_decompiler_019["vdex_decompiler_019.c\ndecompile()"]
    out_writer["out_writer.c\noutWriter_DexFile()\ndex_checkType()"]
    dex_api["vdex_api.c\nvdexApi_initEnv"]

    subgraph dex_layer ["dex.c / dex.h"]
        checkType["dex_checkType"]
        headerAccess["header accessors\ndex_getStringIdsSize etc."]
        sectionLookup["section lookups\ndex_getClassDef\ndex_getMethodId etc."]
        stringExtract["string / sig extraction\ndex_getStringDataByIdx\ndex_getMethodSignature"]
        leb128["LEB128\ndex_readULeb128\ndex_updateULeb128"]
        classData["class data\ndex_readClassDataMethod\ndex_getCodeItemInfo"]
        accessFlags["access flags\ndex_unhideAccessFlags\ndex_decodeAccessFlagsFromDex"]
        crc["CRC\ndex_computeDexCRC\ndex_repairDexCRC"]
    end

    vdex_backend_006 --> checkType & sectionLookup & classData & accessFlags & crc
    vdex_backend_010 --> checkType & sectionLookup & classData & accessFlags & crc
    vdex_backend_019 --> checkType & sectionLookup & classData & accessFlags & crc
    vdex_decompiler_006 --> leb128 & classData
    vdex_decompiler_010 --> leb128 & classData
    vdex_decompiler_019 --> leb128 & classData
    out_writer --> checkType
    dex_api --> headerAccess
```

Sources: [src/dex.h:279-421](), [src/dex.c:346-1384]()

---

# Page: Instruction Processing

# Instruction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dex_instruction.c](src/dex_instruction.c)
- [src/dex_instruction.h](src/dex_instruction.h)
- [src/dex_instruction_list.h](src/dex_instruction_list.h)

</details>



This page documents the DEX bytecode instruction model as implemented in `src/dex_instruction.c`, `src/dex_instruction.h`, and `src/dex_instruction_list.h`. It covers opcode enumeration, instruction encoding formats, the per-opcode descriptor tables, operand accessor and setter functions, size calculation, and behavioral predicates.

This layer is used directly by the unquickening decompilers (for opcode rewriting) and the disassembler (for operand decoding and output). For the unquickening process that uses these functions, see [4.3](#4.3). For the disassembler that builds on them, see [3.3](#3.3).

---

## Source Files

| File | Role |
|------|------|
| `src/dex_instruction_list.h` | X-macro table defining all 256 opcodes and their metadata |
| `src/dex_instruction.h` | Type definitions, enum declarations, static descriptor tables, function prototypes |
| `src/dex_instruction.c` | Implementations of all `dexInstr_*` functions |

---

## Opcode Table: `DEX_INSTRUCTION_LIST`

All opcode definitions live in a single X-macro in [src/dex_instruction_list.h:23-279](). Each entry has the signature:

```
V(opcode, instruction_code, name, format, index, flags, extended_flags, verifier_flags)
```

| Field | Type | Example |
|-------|------|---------|
| `opcode` | hex byte | `0x6E` |
| `instruction_code` | C enum name | `INVOKE_VIRTUAL` |
| `name` | string literal | `"invoke-virtual"` |
| `format` | `Format` enum | `k35c` |
| `index` | `IndexType` enum | `kIndexMethodRef` |
| `flags` | `Flags` bitmask | `kContinue \| kThrow \| kInvoke` |
| `extended_flags` | `ExtendedFlags` bitmask | `0` |
| `verifier_flags` | `VerifyFlag` bitmask | `kVerifyRegBMethod \| kVerifyVarArgNonZero` |

This single macro is expanded three times in `dex_instruction.h` to produce:

1. The `Code` enum — maps names like `INVOKE_VIRTUAL` to integer opcode values.
2. The `kInstructionNames[]` array — maps opcode integers to printable strings.
3. The `kInstructionDescriptors[]` array — maps opcode integers to `instrDesc_t` structs.

**Macro expansion diagram**

```mermaid
flowchart TD
    M["DEX_INSTRUCTION_LIST macro\n(dex_instruction_list.h)"]
    M -->|"INSTRUCTION_ENUM expansion"| CE["Code enum\ne.g. INVOKE_VIRTUAL = 0x6E"]
    M -->|"INSTRUCTION_NAME expansion"| KN["kInstructionNames[]\nstring lookup table"]
    M -->|"INSTRUCTION_DESCR expansion"| KD["kInstructionDescriptors[]\ninstrDesc_t lookup table"]
```

Sources: [src/dex_instruction_list.h:23-279](), [src/dex_instruction.h:37-41](), [src/dex_instruction.h:172-194]()

---

## Enumerations

### `Code` — Opcode Identifiers

[src/dex_instruction.h:37-41]()

Generated from `DEX_INSTRUCTION_LIST` via `INSTRUCTION_ENUM`. Each constant equals its one-byte opcode value. Notable entries relevant to unquickening:

| Constant | Opcode | Notes |
|----------|--------|-------|
| `NOP` | `0x00` | Also encodes pseudo-instructions when `code_ptr[0] != 0` |
| `CHECK_CAST` | `0x1F` | Target of NOP-encoded quickened check-cast |
| `IGET` | `0x52` | Target of `IGET_QUICK` rewrite |
| `IPUT` | `0x59` | Target of `IPUT_QUICK` rewrite |
| `INVOKE_VIRTUAL` | `0x6E` | Target of `INVOKE_VIRTUAL_QUICK` rewrite |
| `RETURN_VOID` | `0x0E` | Target of `RETURN_VOID_NO_BARRIER` rewrite |
| `RETURN_VOID_NO_BARRIER` | `0x73` | ART-specific, must be unquickened |
| `IGET_QUICK` | `0xE3` | Quickened, index_type = `kIndexFieldOffset` |
| `IPUT_QUICK` | `0xE6` | Quickened, index_type = `kIndexFieldOffset` |
| `INVOKE_VIRTUAL_QUICK` | `0xE9` | Quickened, index_type = `kIndexVtableOffset` |
| `INVOKE_VIRTUAL_RANGE_QUICK` | `0xEA` | Quickened, index_type = `kIndexVtableOffset` |

### `Format` — Instruction Encoding Formats

[src/dex_instruction.h:45-79]()

Each format name encodes the code-unit count and operand layout. The naming convention is: the leading digit indicates the code-unit width of the instruction, remaining characters describe operand sizes.

| Format | Code Units | Operand Layout |
|--------|-----------|----------------|
| `k10x` | 1 | op (no operands) |
| `k12x` | 1 | op vA, vB |
| `k11n` | 1 | op vA, #+B |
| `k11x` | 1 | op vAA |
| `k10t` | 1 | op +AA (branch) |
| `k20t` | 2 | op +AAAA |
| `k21c` | 2 | op vAA, thing@BBBB |
| `k22c` | 2 | op vA, vB, thing@CCCC |
| `k35c` | 3 | op {vC..vG}, thing@BBBB (varargs) |
| `k3rc` | 3 | op {vCCCC..v(CCCC+AA-1)}, thing@BBBB (range) |
| `k45cc` | 4 | op {vC..vG}, meth@BBBB, proto@HHHH |
| `k4rcc` | 4 | op {vCCCC..}, meth@BBBB, proto@HHHH |
| `k51l` | 5 | op vAA, #+BBBBBBBBBBBBBBBB (wide literal) |

Pseudo-instructions (`kPackedSwitchSignature`, `kSparseSwitchSignature`, `kArrayDataSignature`) are encoded as special NOP variants and have variable length.

### `IndexType` — Reference Index Categories

[src/dex_instruction.h:81-94]()

Used in `instrDesc_t` to classify what the constant-pool index in an instruction refers to.

| Constant | Meaning |
|----------|---------|
| `kIndexNone` | No index |
| `kIndexTypeRef` | Type reference |
| `kIndexStringRef` | String reference |
| `kIndexMethodRef` | Method reference |
| `kIndexFieldRef` | Field reference |
| `kIndexFieldOffset` | ART field offset (quickened) |
| `kIndexVtableOffset` | ART vtable offset (quickened) |
| `kIndexMethodAndProtoRef` | Method + prototype (polymorphic) |
| `kIndexCallSiteRef` | Call site reference |
| `kIndexMethodHandleRef` | Method handle reference |
| `kIndexProtoRef` | Prototype reference |

`kIndexFieldOffset` and `kIndexVtableOffset` are the two values that mark an instruction as quickened; `dexInstr_isQuickened` tests for exactly these two.

### `Flags` — Behavioral Flags

[src/dex_instruction.h:96-105]()

| Flag | Value | Meaning |
|------|-------|---------|
| `kBranch` | `0x01` | Conditional or unconditional branch |
| `kContinue` | `0x02` | Execution continues to next instruction |
| `kSwitch` | `0x04` | Switch statement |
| `kThrow` | `0x08` | May throw an exception |
| `kReturn` | `0x10` | Returns from method |
| `kInvoke` | `0x20` | Method invocation |
| `kUnconditional` | `0x40` | Unconditional branch |
| `kExperimental` | `0x80` | Experimental opcode |

---

## Instruction Descriptor: `instrDesc_t`

[src/dex_instruction.h:160-166]()

```
typedef struct {
  u4 verify_flags;
  Format format;
  IndexType index_type;
  u1 flags;
  s1 size_in_code_units;
} instrDesc_t;
```

The `size_in_code_units` field uses `-1` as a sentinel for the `NOP` opcode and variable-length pseudo-instructions; all other formats have a positive fixed size determined at compile time by the `INSTRUCTION_SIZE` macro [src/dex_instruction.h:177-183]().

The complete table `kInstructionDescriptors[]` is indexed directly by opcode byte value, giving O(1) lookup for all per-opcode metadata.

---

## Opcode Access Functions

All functions accept a `u2 *code_ptr` pointing at the first 16-bit code unit of the instruction.

### Get and Set Opcode

| Function | Signature | Description |
|----------|-----------|-------------|
| `dexInstr_getOpcode` | `Code (u2*)` | Returns low byte of `code_ptr[0]` |
| `dexInst_getOpcodeStr` | `const char*(u2*)` | Returns entry from `kInstructionNames` |
| `dexInstr_SetOpcode` | `void (u2*, Code)` | Replaces low byte of `code_ptr[0]`, preserving the upper byte |

Implementation of `dexInstr_SetOpcode` [src/dex_instruction.c:61-64]():

```
code_ptr[0] = (code_ptr[0] & 0xff00) | opcode;
```

This is the core operation used during unquickening — it rewrites a quickened opcode in-place while leaving all operand bits untouched.

---

## Operand Accessors

DEX instructions encode operands as virtual registers (vA, vB, vC) and sometimes a fourth operand (vH for `k45cc`/`k4rcc` formats). Each accessor family has:

- A predicate (`hasVRegX`) that returns whether the current instruction has that operand.
- A generic dispatcher (`getVRegX`) that switches on format.
- Format-specific functions (`getVRegX_NNc`) for direct use when the format is already known.

**Operand layout by format**

```mermaid
flowchart LR
    subgraph "code_ptr word layout"
        W0["code_ptr[0]\nbits 15-8: vA or count\nbits 7-0: opcode"]
        W1["code_ptr[1]\nvB or index"]
        W2["code_ptr[2]\nvC or register list"]
        W3["code_ptr[3]\nvH (k45cc/k4rcc only)"]
    end
```

### VRegA

[src/dex_instruction.h:203-231](), [src/dex_instruction.c:66-315]()

Always encoded in bits 15–8 of `code_ptr[0]`, except for `k35c` and `k45cc` where the count field labeled "A" in the spec sits in bits 15–12 (`InstB`). The generic `dexInstr_getVRegA` dispatches to the correct format-specific function.

Format-specific setter: `dexInstr_SetVRegA_10x`, `dexInstr_SetVRegA_21c`.

### VRegB

[src/dex_instruction.h:233-257](), [src/dex_instruction.c:317-525]()

Location varies by format:

| Format | vB location | Type |
|--------|-------------|------|
| `k11n`, `k12x`, `k22b/c/s/t` | bits 15–12 of `code_ptr[0]` | `u1` |
| `k21c`, `k21h`, `k21s`, `k21t`, `k22x`, `k35c`, `k3rc` | `code_ptr[1]` | `u2` |
| `k31c`, `k31i`, `k31t` | `code_ptr[1] \| (code_ptr[2] << 16)` | `u4` |
| `k51l` | four words assembled into 64 bits | `u8` |

`dexInstr_getWideVRegB` is a convenience alias for `dexInstr_getVRegB_51l`.

Setters: `dexInstr_SetVRegB_3rc`, `dexInstr_SetVRegB_35c`, `dexInstr_SetVRegB_21c`.

### VRegC

[src/dex_instruction.h:259-270](), [src/dex_instruction.c:527-623]()

Present only in formats: `k22b`, `k22c`, `k22s`, `k22t`, `k23x`, `k35c`, `k3rc`, `k45cc`, `k4rcc`.

| Format | vC location |
|--------|-------------|
| `k22b` | high byte of `code_ptr[1]` (signed) |
| `k22c`, `k22s`, `k22t` | `code_ptr[1]` |
| `k23x` | high byte of `code_ptr[1]` (unsigned) |
| `k35c`, `k45cc` | low nibble of `code_ptr[2]` |
| `k3rc`, `k4rcc` | `code_ptr[2]` |

Setter: `dexInstr_SetVRegC_22c`.

### VRegH

[src/dex_instruction.h:272-276](), [src/dex_instruction.c:625-706]()

Present only in `k45cc` and `k4rcc` formats. Always read from `code_ptr[3]`. Used for the prototype reference in `invoke-polymorphic` instructions.

---

## VarArgs Handling

[src/dex_instruction.c:650-696]()

`dexInstr_HasVarArgs` returns true for formats `k35c` and `k45cc`. `dexInstr_getVarArgs` unpacks up to `kMaxVarArgRegs` (5) individual register numbers from the packed `regList` field in `code_ptr[2]` into a caller-supplied `u4 arg[5]` array. The fifth argument, if present, is taken from `InstA(code_ptr)`.

```mermaid
flowchart TD
    A["dexInstr_getVarArgs(code_ptr, arg[])"]
    A --> B["regList = code_ptr[2]"]
    A --> C["count = InstB(code_ptr)  // vA field"]
    C -->|"count >= 5"| D["arg[4] = InstA(code_ptr)"]
    C -->|"count >= 4"| E["arg[3] = regList >> 12 & 0x0f"]
    C -->|"count >= 3"| F["arg[2] = regList >> 8 & 0x0f"]
    C -->|"count >= 2"| G["arg[1] = regList >> 4 & 0x0f"]
    C -->|"count >= 1"| H["arg[0] = regList & 0x0f"]
```

Sources: [src/dex_instruction.c:650-696](), [src/dex_instruction.h:168]()

---

## Size Calculation

[src/dex_instruction.c:772-779]()

`dexInstr_SizeInCodeUnits(u2 *code_ptr)` returns the number of 16-bit code units occupied by the instruction. For most opcodes the size is fixed and stored directly in `instrDesc_t.size_in_code_units`. When that field is negative (i.e., the opcode is `NOP` or encodes a pseudo-instruction), it delegates to `SizeInCodeUnitsComplexOpcode`.

### Variable-Length Pseudo-Instructions

[src/dex_instruction.c:25-47]()

These are encoded as NOP words with a non-zero high byte acting as a signature:

| `code_ptr[0]` | Type | Size formula |
|---------------|------|-------------|
| `0x0100` (`kPackedSwitchSignature`) | Packed switch table | `4 + code_ptr[1] * 2` |
| `0x0200` (`kSparseSwitchSignature`) | Sparse switch table | `2 + code_ptr[1] * 4` |
| `0x0300` (`kArrayDataSignature`) | Array fill data | `4 + (element_size * length + 1) / 2` |
| `low byte == 0` | Plain NOP | `1` |

The array data length is assembled from `code_ptr[2] | (code_ptr[3] << 16)` to handle 32-bit element counts.

---

## Behavioral Predicates

[src/dex_instruction.c:738-770](), [src/dex_instruction.h:288-295]()

All predicates operate by indexing into `kInstructionDescriptors` with the current opcode and testing the `flags` or `index_type` fields.

| Function | Condition tested |
|----------|-----------------|
| `dexInstr_isBranch` | `flags & kBranch` |
| `dexInstr_isUnconditional` | `flags & kUnconditional` |
| `dexInstr_isSwitch` | `flags & kSwitch` |
| `dexInstr_isThrow` | `flags & kThrow` |
| `dexInstr_isReturn` | `flags & kReturn` |
| `dexInstr_isInvoke` | `flags & kInvoke` |
| `dexInstr_isBasicBlockEnd` | `isBranch \|\| isReturn \|\| opcode == THROW` |
| `dexInstr_isQuickened` | `index_type == kIndexFieldOffset \|\| index_type == kIndexVtableOffset` |

`dexInstr_isQuickened` is the gating check used in the decompiler backends to decide whether an instruction needs to be rewritten during unquickening.

---

## Relationship to the Processing Pipeline

The diagram below maps the key code entities in this layer to the callers that depend on them.

```mermaid
flowchart TD
    subgraph "dex_instruction layer"
        GO["dexInstr_getOpcode(u2*)"]
        SO["dexInstr_SetOpcode(u2*, Code)"]
        GB["dexInstr_getVRegB / dexInstr_getVRegC"]
        SB["dexInstr_SetVRegB_35c / SetVRegB_3rc / SetVRegC_22c"]
        SZ["dexInstr_SizeInCodeUnits(u2*)"]
        IQ["dexInstr_isQuickened(u2*)"]
        GA["dexInstr_getVarArgs(u2*, u4[])"]
        KD["kInstructionDescriptors[]"]
        KN["kInstructionNames[]"]
    end

    subgraph "decompiler backends"
        D006["vdex_decompiler_006.c"]
        D010["vdex_decompiler_010.c"]
        D019["vdex_decompiler_019.c"]
    end

    subgraph "disassembler"
        DIS["dex.c: dex_dumpInstruction"]
    end

    D006 & D010 & D019 -->|"detect quickened opcodes"| IQ
    D006 & D010 & D019 -->|"replace opcode in-place"| SO
    D006 & D010 & D019 -->|"read / write method index operand"| GB
    D006 & D010 & D019 -->|"write restored field index"| SB
    D006 & D010 & D019 -->|"advance code pointer"| SZ

    DIS -->|"print opcode name"| KN
    DIS -->|"decode operands"| GO
    DIS -->|"format-specific operand reads"| GB
    DIS -->|"vararg decoding"| GA
    DIS -->|"format lookup"| KD
```

Sources: [src/dex_instruction.h:198-298](), [src/dex_instruction.c:55-779]()

---

# Page: Integrated Disassembler

# Integrated Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dex.c](src/dex.c)
- [src/dex_instruction.c](src/dex_instruction.c)
- [src/dex_instruction.h](src/dex_instruction.h)
- [src/dex_instruction_list.h](src/dex_instruction_list.h)
- [src/log.c](src/log.c)

</details>



This page covers the integrated DEX bytecode disassembler built into `src/dex.c`. It explains how per-instruction and per-structural-element output is generated, how the disassembler is gated on and off, how type descriptors are converted to human-readable names, and how all disassembler output is routed through `log_dis`.

For the instruction model (opcodes, formats, operand accessors) that the disassembler consumes, see [Instruction Processing](#3.2). For the logging system that disassembler output passes through, see [Logging System](#5.1).

---

## Overview

The disassembler is not a standalone tool. It is embedded in the DEX processing pipeline and activated by the `--dis` CLI flag. When enabled, it emits human-readable text for every class, method, and instruction encountered during processing. The output destination is controlled independently and can be redirected to a log file.

**Key source files:**

| File | Role |
|---|---|
| `src/dex.c` | All disassembler functions and the `enableDisassembler` gate |
| `src/log.c` | `log_dis` output routing and `dis_enabled` gate |
| `src/dex_instruction.c` | Operand accessors used during instruction formatting |
| `src/dex_instruction.h` | `kInstructionDescriptors`, `kInstructionNames`, `IndexType` used for index resolution |

---

## Enable/Disable Gate

The disassembler has two independent boolean guards that must both be true for output to be produced.

**Diagram: Disassembler Enable/Disable Gates**

```mermaid
flowchart TD
    A["--dis CLI flag\n(runArgs_t.enableDisassembler)"]
    B["dex_setDisassemblerStatus(true)\nsrc/dex.c\nsets enableDisassembler"]
    C["log_setDisStatus(true)\nsrc/log.c\nsets dis_enabled"]

    D["dex_dumpInstruction()\nchecks enableDisassembler first\n→ early return if false"]
    E["log_dis()\nchecks dis_enabled\n→ returns without output if false"]

    F(["Disassembler output written\nto log_disOut"])

    A --> B
    A --> C
    B --> D
    D --> E
    E --> F
```

**Sources:** [src/dex.c:27](), [src/dex.c:1022-1023](), [src/log.c:34](), [src/log.c:46-47](), [src/log.c:155-161]()

The static variable `enableDisassembler` is declared at file scope in `src/dex.c`:

```c
static bool enableDisassembler = false;
```

`dex_setDisassemblerStatus` sets this flag. `dex_dumpInstruction` checks it at entry and returns immediately if false. This is a fast-path skip that avoids operand decoding overhead when disassembly is not needed.

`log_dis` has its own separate `dis_enabled` flag managed by `log_setDisStatus` in `src/log.c`. Both flags must be set for any output to reach the output stream.

---

## Descriptor-to-Dot Conversion

DEX type descriptors use JVM internal format (`Ljava/lang/String;`, `[I`, `V`). The disassembler converts these to dot-notation before printing them.

| Function | Input Example | Output Example |
|---|---|---|
| `dex_descriptorToDot` | `Ljava/lang/String;` | `java.lang.String` |
| `dex_descriptorClassToDot` | `Ljava/lang/String;` | `java.lang.String` (strips `L` prefix and `;` suffix) |
| (primitive) | `I`, `Z`, `V` | `int`, `boolean`, `void` |

`dex_descriptorClassToDot` is called from `dex_dumpClassInfo` at [src/dex.c:975]() to produce the human-readable class name. `dex_descriptorToDot` is the more general form used for field and method type descriptors.

The static helper `primitiveTypeLabel` at [src/dex.c:214-237]() handles the single-character primitive mappings (`B`→`byte`, `C`→`char`, `D`→`double`, `F`→`float`, `I`→`int`, `J`→`long`, `S`→`short`, `V`→`void`, `Z`→`boolean`).

---

## Structured Dump Functions

Three functions emit structural information about a DEX file's contents. They are called from the per-version processing backends during class and method iteration.

**Diagram: Structured Dump Function Hierarchy and Output Channels**

```mermaid
flowchart TD
    subgraph "src/dex.c"
        H["dex_dumpHeaderInfo(cursor)\noutputs via LOGMSG(l_DEBUG)"]
        C["dex_dumpClassInfo(dexFileBuf, idx)\noutputs via log_dis()"]
        M["dex_dumpMethodInfo(dexFileBuf,\npDexMethod, localIdx, type)\noutputs via log_dis()"]
        I["dex_dumpInstruction(dexFileBuf,\ncodePtr, codeOffset,\ninsnIdx, highlight)\noutputs via log_dis()"]
    end

    subgraph "src/log.c"
        LOGMSG["LOGMSG(l_DEBUG)\nlog_msg() → stdout/log_fd\ngated by log_minLevel"]
        LOGDIS["log_dis()\ngated by dis_enabled\nwrites to log_disOut"]
    end

    H --> LOGMSG
    C --> LOGDIS
    M --> LOGDIS
    I --> LOGDIS
```

**Sources:** [src/dex.c:618-690](), [src/dex.c:972-1000](), [src/dex.c:1002-1018](), [src/dex.c:1020-1023](), [src/log.c:155-161]()

### `dex_dumpHeaderInfo`

[src/dex.c:618-690]()

Emits all header fields for a DEX or CDex file using `LOGMSG(l_DEBUG, ...)`. Output goes through the standard log system (not `log_dis`) and is visible only when the log level is `l_DEBUG`. It handles both `kNormalDex` and `kCompactDex` header layouts, conditionally printing CDex-specific fields (`featureFlags`, `debugInfoOffsetsPos`, `debugInfoOffsetsTableOffset`, `debugInfoBase`, `ownedDataBegin`, `ownedDataEnd`) when the file is a Compact DEX.

Fields printed include: magic, checksum, SHA-1 signature (hex), fileSize, headerSize, endianTag, linkSize/linkOff, mapOff, all section sizes and offsets.

### `dex_dumpClassInfo`

[src/dex.c:972-1000]()

Takes a DEX buffer pointer and a class definition index. It retrieves the `dexClassDef` via `dex_getClassDef`, resolves the class descriptor, converts it with `dex_descriptorClassToDot`, and formats access flags with the static `createAccessFlagStr` helper. All output goes to `log_dis`.

Fields printed:
- Class index, human-readable name, and raw descriptor
- Access flags (hex and string form, e.g., `PUBLIC ABSTRACT`)
- Source file name, `classDataOff`
- Field and method counts from `dexClassDataHeader` (static/instance fields, direct/virtual methods)

### `dex_dumpMethodInfo`

[src/dex.c:1002-1018]()

Takes a DEX buffer, a `dexMethod` pointer, a local index, and a type string (`"direct"` or `"virtual"`). It resolves the full method name and signature through `dex_getMethodId`, `dex_getStringDataByIdx`, and `dex_getMethodSignature`. All output goes to `log_dis`.

Fields printed:
- Method type, global method index, name, and signature
- Access flags (hex and string form)
- `codeOff` (hex and decimal)

---

## Single-Instruction Disassembly: `dex_dumpInstruction`

[src/dex.c:1020-]()

This is the core disassembly function. It formats one instruction at a time and routes output through `log_dis`.

**Signature:**
```c
void dex_dumpInstruction(
    const u1 *dexFileBuf,
    u2        *codePtr,
    u4         codeOffset,
    u4         insnIdx,
    bool       highlight);
```

| Parameter | Description |
|---|---|
| `dexFileBuf` | Pointer to the start of the DEX file buffer |
| `codePtr` | Pointer to the current instruction (16-bit code units) |
| `codeOffset` | Byte offset of the instruction within the code item, used for display |
| `insnIdx` | Index of the instruction within the code item |
| `highlight` | If `true`, prefix the line with `[new]` to indicate a newly decompiled instruction |

**Output line format:**

```
[new] 000a14: 52 10 3d 00              |    0: iget v0, v1, Landroid/app/Activity;.mActive:Z // field@003d
      000a18: 38 00 04 00              |    1: if-eqz v0, 0005 // +0004
```

- Lines with `highlight=true` are prefixed with `[new]` (6 chars).
- Lines with `highlight=false` are prefixed with 6 spaces.
- The byte offset is printed as a 6-digit hex value followed by `:`.
- Up to 8 raw 16-bit code units are printed in little-endian byte pairs; if the instruction is wider than 7 units, `...` replaces the last slot.
- The instruction mnemonic is looked up from `kInstructionNames` via `dexInstr_getOpcode`.
- Operands and index references are resolved by the static `indexString` helper.

---

## Index String Resolution: `indexString`

[src/dex.c:54-211]()

This static helper produces the human-readable operand string appended after the mnemonic and register names. It is called only from `dex_dumpInstruction`.

**Resolution logic:**

1. Determine the primary index value from the instruction's operand slot (vB or vC depending on format), using `dexInstr_getVRegB` or `dexInstr_getVRegC`.
2. For `k45cc`/`k4rcc` formats, also extract a secondary index (`vH`) for the proto reference.
3. Look up `kInstructionDescriptors[opcode].index_type` to determine how to resolve the index.

**Diagram: `indexString` Index Type Dispatch**

```mermaid
flowchart TD
    IS["indexString(dexFileBuf, codePtr, bufSize)"]

    FMT["format from\nkInstructionDescriptors\n→ extract index vB or vC"]
    IDX["index_type from\nkInstructionDescriptors"]

    IS --> FMT --> IDX

    IDX --> T1["kIndexTypeRef\n→ dex_getStringByTypeIdx\ntype@XXXX"]
    IDX --> T2["kIndexStringRef\n→ dex_getStringDataByIdx\nstring@XXXX"]
    IDX --> T3["kIndexMethodRef\n→ dex_getMethodId\n→ dex_getMethodSignature\nclass.name:sig // method@XXXX"]
    IDX --> T4["kIndexFieldRef\n→ dex_getFieldId\nclass.name:type // field@XXXX"]
    IDX --> T5["kIndexVtableOffset\n[XXXX] // vtable #XXXX"]
    IDX --> T6["kIndexFieldOffset\n[obj+XXXX]"]
    IDX --> T7["kIndexMethodAndProtoRef\n→ method + dex_getProtoSignature\nmethod@XXXX, proto@XXXX"]
    IDX --> T8["kIndexCallSiteRef\ncall_site@XXXX"]
```

**Sources:** [src/dex.c:54-211](), [src/dex_instruction.h:81-94]()

If the resolved buffer is too small for the output, `indexString` recurses with a larger allocation (`outSize + 1`). The caller is responsible for `free`ing the returned string.

---

## Access Flag Formatting

The static `createAccessFlagStr` function at [src/dex.c:247-335]() is called from `dex_dumpClassInfo` and `dex_dumpMethodInfo` to convert a raw `u4` flags word into a space-separated string (e.g., `"PUBLIC STATIC FINAL"`).

It takes a `dexAccessFor` enum value to select the correct string table:

| `dexAccessFor` value | Context |
|---|---|
| `kDexAccessForClass` | Class-level flags (`INTERFACE`, `ABSTRACT`, `ENUM`, etc.) |
| `kDexAccessForMethod` | Method-level flags (`SYNCHRONIZED`, `NATIVE`, `CONSTRUCTOR`, etc.) |
| `kDexAccessForField` | Field-level flags (`VOLATILE`, `TRANSIENT`, `ENUM`, etc.) |

The returned string is heap-allocated and must be freed by the caller ([src/dex.c:998](), [src/dex.c:1016]()).

---

## Output Routing via `log_dis`

[src/log.c:155-161]()

All disassembler output (from `dex_dumpClassInfo`, `dex_dumpMethodInfo`, `dex_dumpInstruction`) is written via `log_dis`. This function:

- Returns immediately if `dis_enabled` is `false`.
- Writes to the `log_disOut` file pointer, which is initialized to `stdout` and redirected to an opened file if `--log-file` is specified ([src/log.c:49-61]()).
- Does **not** add timestamps, log level prefixes, or color codes — output is raw formatted text suitable for parsing or diffing.

`dex_dumpHeaderInfo` is the exception: it uses `LOGMSG(l_DEBUG, ...)` and writes to `log_fd` (stdout), not to `log_disOut`. It is never redirected to the log file.

**Sources:** [src/log.c:34-43](), [src/log.c:49-68](), [src/log.c:155-161]()

---

# Page: Vdex File Processing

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

# Page: Per-Version Vdex Parsers

# Per-Version Vdex Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vdex/vdex_006.c](src/vdex/vdex_006.c)
- [src/vdex/vdex_010.c](src/vdex/vdex_010.c)
- [src/vdex/vdex_019.c](src/vdex/vdex_019.c)
- [src/vdex/vdex_019.h](src/vdex/vdex_019.h)

</details>



This page documents the three per-version Vdex parser modules — `vdex_006`, `vdex_010`, and `vdex_019` — which implement all format-level knowledge for their respective Vdex file versions. Each parser is responsible for header validation, section boundary computation, DEX file iteration, checksum access, and extraction of the VerifierDeps and QuickeningInfo sections into a common `vdex_data_array_t` descriptor.

These parsers are selected at runtime by the version dispatch layer (see [Vdex Version Dispatch](#2.2)) and invoked through the `vdex_api_env_t` vtable. The processing logic that operates *on top of* the parsed data — class/method iteration, unquickening, CRC repair, and DEX output — lives in the backend modules documented in [Processing Backends](#4.2). The verified dependency data structures parsed from the VerifierDeps section are covered in [Verified Dependencies](#4.4).

---

## API Level to Module Mapping

| Android API Level | Vdex Version | Parser Module | Backend Module |
|---|---|---|---|
| API 26 | 006 | `src/vdex/vdex_006.c` | `vdex_backend_006.c` |
| API 27 | 010 | `src/vdex/vdex_010.c` | `vdex_backend_010.c` |
| API 28 | 019 | `src/vdex/vdex_019.c` | `vdex_backend_019.c` |
| API 29 | 021 | `src/vdex/vdex_021.c` | (delegates to 019) |

Version 006 and 010 share the same header layout and differ only in their version string. Version 019 introduces a substantially restructured header and a separate DEX section header.

---

## Header Structures

### vdex_006 and vdex_010

Both formats use `vdexHeader_006` / `vdexHeader_010` (identical layouts, different version strings). The quickening info size is stored directly in the main header.

**`vdexHeader_006` / `vdexHeader_010` fields:**

| Field | Type | Description |
|---|---|---|
| `magic` | `u1[4]` | Must equal `kVdexMagic` (`"vdex"`) |
| `version` | `u1[4]` | `"006\0"` or `"010\0"` |
| `numberOfDexFiles` | `u4` | Count of embedded DEX files |
| `dexSize` | `u4` | Total byte size of all DEX data |
| `verifierDepsSize` | `u4` | Byte size of VerifierDeps section |
| `quickeningInfoSize` | `u4` | Byte size of QuickeningInfo section |

Sources: [src/vdex/vdex_006.c:130-159](), [src/vdex/vdex_010.c:130-159]()

---

### vdex_019

Version 019 splits the single version field into two independent version strings and moves DEX-section-specific sizes into a separate `vdexDexSectHeader_019` that follows the checksum table.

**`vdexHeader_019` fields** [src/vdex/vdex_019.h:34-40]():

| Field | Type | Description |
|---|---|---|
| `magic` | `u1[4]` | Must equal `kVdexMagic` |
| `verifierDepsVersion` | `u1[4]` | Must equal `kVdexDepsVer_019` (`"019\0"`) |
| `dexSectionVersion` | `u1[4]` | `"002\0"` (has DEX) or `"000\0"` (empty) |
| `numberOfDexFiles` | `u4` | Count of embedded DEX files |
| `verifierDepsSize` | `u4` | Byte size of VerifierDeps section |

**`vdexDexSectHeader_019` fields** [src/vdex/vdex_019.h:42-46]():

| Field | Type | Description |
|---|---|---|
| `dexSize` | `u4` | Combined byte size of all DEX files |
| `dexSharedDataSize` | `u4` | Byte size of the CDex shared data region |
| `quickeningInfoSize` | `u4` | Byte size of QuickeningInfo section |

Sources: [src/vdex/vdex_019.h:34-46]()

---

## File Layout Diagrams

**Vdex 006 / 010 Binary Layout**

```mermaid
block-beta
  columns 1
  block:hdr["vdexHeader_006 / vdexHeader_010\n(magic, version, numberOfDexFiles, dexSize, verifierDepsSize, quickeningInfoSize)"]
  end
  block:cs["Location Checksums\n(VdexChecksum × numberOfDexFiles)"]
  end
  block:dex["DEX section\n(DEX[0] ... DEX[N])"]
  end
  block:vd["VerifierDeps\n(verifierDepsSize bytes)"]
  end
  block:qi["QuickeningInfo\n(quickeningInfoSize bytes)"]
  end
```

Sources: [src/vdex/vdex_006.c:53-128](), [src/vdex/vdex_010.c:53-128]()

---

**Vdex 019 Binary Layout**

```mermaid
block-beta
  columns 1
  block:hdr["vdexHeader_019\n(magic, verifierDepsVersion, dexSectionVersion, numberOfDexFiles, verifierDepsSize)"]
  end
  block:cs["Location Checksums\n(VdexChecksum × numberOfDexFiles)"]
  end
  block:dsh["vdexDexSectHeader_019\n(dexSize, dexSharedDataSize, quickeningInfoSize)"]
  end
  block:dex["DEX section with preheaders\n(QuickeningTableOffsetType + DEX[0], ..., QuickeningTableOffsetType + DEX[N])"]
  end
  block:shr["Shared Data\n(dexSharedDataSize bytes — CDex)"]
  end
  block:vd["VerifierDeps\n(verifierDepsSize bytes)"]
  end
  block:qi["QuickeningInfo\n(quickening data + offset tables)"]
  end
```

Sources: [src/vdex/vdex_019.h:48-72](), [src/vdex/vdex_019.c:64-154]()

---

## Validation Functions

Each parser module provides three tiers of validation.

**Per-module validation function summary:**

| Check | vdex_006 | vdex_010 | vdex_019 |
|---|---|---|---|
| Magic bytes | `vdex_006_isMagicValid` | `vdex_010_isMagicValid` | `vdex_019_isMagicValid` |
| Version string | `vdex_006_isVersionValid` | `vdex_010_isVersionValid` | `vdex_019_IsVerifierDepsVersionValid` + `vdex_019_IsDexSectionVersionValid` |
| Combined check | `vdex_006_isValidVdex` | `vdex_010_isValidVdex` | `vdex_019_isValidVdex` |

All three use `memcmp` against compile-time constant byte arrays. The 019 module checks **two** version strings: `verifierDepsVersion` must match `kVdexDepsVer_019` (`"019\0"`), and `dexSectionVersion` must match either `kVdexDexSectVer_019` (`"002\0"`) or `kDexSectVerEmpty_019` (`"000\0"`).

The `vdex_019_hasDexSection` function returns `true` only when `dexSectionVersion == "002\0"`, gating all DEX-section access [src/vdex/vdex_019.c:53-57](). The 006/010 equivalent checks `pVdexHeader->dexSize != 0` [src/vdex/vdex_006.c:43-46]().

Sources: [src/vdex/vdex_006.c:29-46](), [src/vdex/vdex_010.c:29-46](), [src/vdex/vdex_019.c:29-57]()

---

## Section Boundary Computation

**Diagram: Section offset computation call graph**

```mermaid
flowchart TD
  subgraph v006_010["vdex_006 / vdex_010"]
    A["vdex_NNN_DexBegin"]
    B["sizeof(vdexHeader_NNN)\n+ GetSizeOfChecksumsSection"]
    A --> B
    C["vdex_NNN_DexEnd"]
    D["DexBegin + pVdexHeader->dexSize"]
    C --> D
    E["vdex_NNN_GetVerifierDeps"]
    F["DexEnd (data)\nDexEndOffset (offset)\npVdexHeader->verifierDepsSize"]
    E --> F
    G["vdex_NNN_GetQuickeningInfo"]
    H["GetVerifierDeps + verifierDepsSize"]
    G --> H
  end

  subgraph v019["vdex_019"]
    I["vdex_019_DexBegin"]
    J["GetDexSectionHeaderOffset\n+ sizeof(vdexDexSectHeader_019)"]
    I --> J
    K["vdex_019_GetDexSectionHeaderOffset"]
    L["sizeof(vdexHeader_019)\n+ GetSizeOfChecksumsSection"]
    K --> L
    M["vdex_019_DexEnd"]
    N["DexBegin + pDexSectHeader->dexSize"]
    M --> N
    O["vdex_019_GetVerifierDeps"]
    P["GetVerifierDepsStartOffset\n(after dexSize + dexSharedDataSize)"]
    O --> P
    Q["vdex_019_GetQuickeningInfo"]
    R["GetVerifierDeps + verifierDepsSize\nsize from pDexSectHeader->quickeningInfoSize"]
    Q --> R
  end
```

Sources: [src/vdex/vdex_006.c:53-128](), [src/vdex/vdex_019.c:64-154]()

### Key difference: VerifierDeps offset in vdex_019

In 006/010 the VerifierDeps section starts immediately after the DEX data. In 019 it starts after both the DEX data **and** the shared data region (`dexSharedDataSize`). The helper `vdex_019_GetVerifierDepsStartOffset` handles this branching logic [src/vdex/vdex_019.c:109-120]().

---

## DEX File Iteration

Both `vdex_006_GetNextDexFileData` and `vdex_010_GetNextDexFileData` work identically: they accept a running offset `curOffset` initialised to zero and advance it by `dex_getFileSize(dexBuf)` on each call, yielding a pointer to the next DEX buffer [src/vdex/vdex_006.c:71-102]().

`vdex_019_GetNextDexFileData` differs in one important respect: each DEX file in the 019 format is **preceded** by a `QuickeningTableOffsetType` (a `u4` preheader). The iterator skips this 4-byte prefix before returning the DEX pointer, and advances `curDexEndOff` by `sizeof(QuickeningTableOffsetType) + dex_getFileSize(dexBuf)` [src/vdex/vdex_019.c:195-241]().

**Iteration logic comparison:**

```mermaid
flowchart LR
  subgraph "006 / 010 GetNextDexFileData"
    A1["curOffset == 0?"]
    B1["dexBuf = DexBegin"]
    C1["curOffset += dex_getFileSize"]
    D1["return dexBuf"]
    A1 -- yes --> B1 --> C1 --> D1
    A1 -- no --> E1["dexBuf = cursor + curOffset"]
    E1 --> F1["validate dexBuf+size <= DexEnd"]
    F1 --> C1
  end

  subgraph "019 GetNextDexFileData"
    A2["curDexEndOff == 0?"]
    B2["begin = DexBegin"]
    C2["dexBuf = begin + sizeof(QuickeningTableOffsetType)"]
    D2["curDexEndOff += size + sizeof(QTOffset)"]
    E2["return dexBuf"]
    A2 -- yes --> B2 --> C2 --> D2 --> E2
    A2 -- no --> F2["begin = cursor + curDexEndOff"]
    F2 --> G2["dexBuf = begin + sizeof(QuickeningTableOffsetType)"]
    G2 --> H2["validate boundaries vs DexEnd"]
    H2 --> D2
  end
```

Sources: [src/vdex/vdex_006.c:71-102](), [src/vdex/vdex_010.c:71-102](), [src/vdex/vdex_019.c:195-241]()

---

## Location Checksums

All three parsers expose get/set access to the per-file location checksum array stored immediately after their respective main header.

| Function | Offset Computation |
|---|---|
| `vdex_006_GetLocationChecksum(cursor, fileIdx)` | `cursor + sizeof(vdexHeader_006)` |
| `vdex_010_GetLocationChecksum(cursor, fileIdx)` | `cursor + sizeof(vdexHeader_010)` |
| `vdex_019_GetLocationChecksum(cursor, fileIdx)` | `cursor + sizeof(vdexHeader_019)` |

The corresponding `Set` functions write directly through the same pointer, enabling in-place patching used by the `--new-crc` mode (see [Vdex Version Dispatch](#2.2)).

All three guard against out-of-bounds index using `CHECK_LT(fileIdx, pVdexHeader->numberOfDexFiles)`.

Sources: [src/vdex/vdex_006.c:104-112](), [src/vdex/vdex_010.c:104-112](), [src/vdex/vdex_019.c:95-107]()

---

## Section Extraction into `vdex_data_array_t`

The `vdex_data_array_t` type (defined in `vdex_common.h`) holds three fields: `data` (pointer), `offset` (byte offset from file start), and `size` (byte count). All six extraction functions below populate one of these descriptors.

**Function map:**

```mermaid
graph LR
  subgraph "vdex_006 / vdex_010"
    GA["vdex_NNN_GetVerifierDeps\n→ data = DexEnd\n  offset = DexEndOffset\n  size = verifierDepsSize"]
    GB["vdex_NNN_GetQuickeningInfo\n→ data = vDeps.data + verifierDepsSize\n  offset = vDeps.offset + verifierDepsSize\n  size = quickeningInfoSize"]
  end

  subgraph "vdex_019"
    GC["vdex_019_GetVerifierDeps\n→ offset = GetVerifierDepsStartOffset\n  size = verifierDepsSize"]
    GD["vdex_019_GetQuickeningInfo\n→ data = vDeps.data + vDeps.size\n  size = pDexSectHeader->quickeningInfoSize\n  (NULL if no Dex section)"]
    GE["vdex_019_GetQuickenInfoOffsetTable\n→ reads preheader u4 at dexBuf[-1]\n  slices into QuickeningInfo"]
  end

  GA --> GB
  GC --> GD
  GD --> GE
```

`vdex_019_GetQuickenInfoOffsetTable` is unique to version 019. It reads a `u4` stored in the 4 bytes immediately before the DEX buffer (`((u4 *)dexBuf)[-1]`) to find the offset of the per-DEX quickening offset table within the QuickeningInfo blob [src/vdex/vdex_019.c:144-154](). This is used by the 019 backend to resolve per-method quickening data.

Sources: [src/vdex/vdex_006.c:114-128](), [src/vdex/vdex_010.c:114-128](), [src/vdex/vdex_019.c:109-154]()

---

## Sanity Checks

Each parser provides a `SanityCheck(cursor, bufSz)` function that validates section offsets against the total file size to prevent out-of-bounds reads before processing begins.

Both checks follow the same pattern for all three versions:

1. Retrieve VerifierDeps via `GetVerifierDeps`; reject if `offset + minimum_size > bufSz`.
2. Retrieve QuickeningInfo via `GetQuickeningInfo`; reject if `offset + size > bufSz`.

The minimum size threshold differs slightly between versions (9 bytes for 006 [src/vdex/vdex_006.c:166](), 7 bytes for 010 and 019 [src/vdex/vdex_010.c:166]() [src/vdex/vdex_019.c:248]()).

Sources: [src/vdex/vdex_006.c:161-185](), [src/vdex/vdex_010.c:161-185](), [src/vdex/vdex_019.c:243-267]()

---

## Header Info Dump

`vdex_006_dumpHeaderInfo`, `vdex_010_dumpHeaderInfo`, and `vdex_019_dumpHeaderInfo` emit structured header field data at `l_DEBUG` log level using `LOGMSG_RAW`. All three log the same core fields (number of DEX files, VerifierDeps size/offset, QuickeningInfo size/offset, per-file checksums).

The 019 variant additionally logs:
- `verifierDepsVersion` and `dexSectionVersion` separately
- `dex section header offset`
- `dexSize` and `dexSharedDataSize` from `vdexDexSectHeader_019`

Sources: [src/vdex/vdex_006.c:130-159](), [src/vdex/vdex_010.c:130-159](), [src/vdex/vdex_019.c:156-193]()

---

## `process()` Entry Point

Each parser module's `process()` function is the target of the `vdex_api_env_t.process` function pointer set by `vdexApi_initEnv`. Its responsibilities are narrow:

1. Call `dex_setDisassemblerStatus` to gate disassembly output based on `pRunArgs->enableDisassembler`.
2. Start a wall-clock timer via `utils_startTimer`.
3. Delegate to the corresponding backend: `vdex_backend_NNN_process(VdexFileName, cursor, bufSz, pRunArgs)`.
4. Log elapsed time at `l_DEBUG`.

**`process()` delegation per version:**

```mermaid
flowchart TD
  A["vdex_006_process"] --> B["vdex_backend_006_process"]
  C["vdex_010_process"] --> D["vdex_backend_010_process"]
  E["vdex_019_process"] --> F["vdex_backend_019_process"]
```

Similarly, `vdex_NNN_dumpDepsInfo` is a one-line passthrough to `vdex_backend_NNN_dumpDepsInfo`.

Sources: [src/vdex/vdex_006.c:187-208](), [src/vdex/vdex_010.c:187-208](), [src/vdex/vdex_019.c:269-290]()

---

# Page: Processing Backends

# Processing Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vdex/vdex_backend_006.c](src/vdex/vdex_backend_006.c)
- [src/vdex/vdex_backend_010.c](src/vdex/vdex_backend_010.c)
- [src/vdex/vdex_backend_019.c](src/vdex/vdex_backend_019.c)

</details>



This page covers the three processing backend modules (`vdex_backend_006.c`, `vdex_backend_010.c`, `vdex_backend_019.c`), which implement the per-Dex-file iteration, access flag restoration, quickening offset lookup, unquickening dispatch, CRC repair, and output writing for each supported Vdex version. For the Vdex parser modules that expose the raw section data consumed by these backends, see [Per-Version Vdex Parsers](#4.1). For the instruction-level rewrite logic that the backends invoke, see [Unquickening Decompiler](#4.3). For the VerifierDeps dump logic that also lives in these files, see [Verified Dependencies](#4.4).

---

## Backend Modules by Version

| Vdex Version | Android API | Backend File | Process Function | Deps Dump Function |
|---|---|---|---|---|
| 006 | API-26 | `src/vdex/vdex_backend_006.c` | `vdex_backend_006_process` | `vdex_backend_006_dumpDepsInfo` |
| 010 | API-27 | `src/vdex/vdex_backend_010.c` | `vdex_backend_010_process` | `vdex_backend_010_dumpDepsInfo` |
| 019 | API-28 | `src/vdex/vdex_backend_019.c` | `vdex_backend_019_process` | `vdex_backend_019_dumpDepsInfo` |

Each backend exposes exactly two public functions. They are called through the `vdex_api_env_t` vtable populated by `vdexApi_initEnv` (see [Vdex Version Dispatch](#2.2)).

Sources: [src/vdex/vdex_backend_006.c:335-493](), [src/vdex/vdex_backend_010.c:347-511](), [src/vdex/vdex_backend_019.c:393-677]()

---

## Common process() Entry Point Flow

All three `process()` functions follow the same high-level structure, with per-version differences in quickening offset lookup and CDex handling.

**Diagram: process() high-level flow (all backends)**

```mermaid
flowchart TD
    A["process(VdexFileName, cursor, bufSz, pRunArgs)"]
    A --> B["vdex_NNN_SanityCheck(cursor, bufSz)"]
    B -->|"fail"| ERR1["return -1"]
    B -->|"pass"| C{"vdex_019 only:\nvdex_019_hasDexSection?"}
    C -->|"no dex data"| RET0["return 0"]
    C -->|"yes / not 019"| D["for each dex_file_idx in numberOfDexFiles"]
    D --> E["vdex_NNN_GetNextDexFileData(cursor, &offset)"]
    E --> F["dex_dumpHeaderInfo(dexFileBuf)"]
    F --> G["dex_isValidDex / dex_isValidCDex"]
    G -->|"invalid"| SKIP["continue (skip file)"]
    G -->|"valid"| H["vdex_NNN_GetQuickeningInfo"]
    H --> I["init quickening iterator\n(version-specific)"]
    I --> J["019 only: hashset_create()\nunquickened_code_items"]
    J --> K["for each class def\ndex_getClassDef"]
    K --> L["dex_readClassDataHeader"]
    L --> M["iterate static fields\ndex_readClassDataField\ndex_unhideAccessFlags"]
    M --> N["iterate instance fields\ndex_readClassDataField\ndex_unhideAccessFlags"]
    N --> O["iterate direct methods\ndex_readClassDataMethod"]
    O --> P["dex_unhideAccessFlags (method)"]
    P --> Q["lookup quickening offset\n(version-specific)"]
    Q --> R{"pRunArgs->unquicken?"}
    R -->|"yes"| S["vdex_decompiler_NNN_decompile"]
    R -->|"no"| T["vdex_decompiler_NNN_walk"]
    S --> U["iterate virtual methods\n(same pattern as direct)"]
    T --> U
    U --> V["019: hashset_destroy"]
    V --> W["CDex? reconstruct shared data section\n(019 only)"]
    W --> X["CRC check / repair"]
    X --> Y["outWriter_DexFile"]
    Y --> D
    D -->|"done"| Z["return numberOfDexFiles"]
```

Sources: [src/vdex/vdex_backend_006.c:335-493](), [src/vdex/vdex_backend_010.c:347-511](), [src/vdex/vdex_backend_019.c:393-677]()

---

## Per-Version Feature Comparison

| Feature | 006 | 010 | 019 |
|---|---|---|---|
| Sanity check | `vdex_006_SanityCheck` | `vdex_010_SanityCheck` | `vdex_019_SanityCheck` |
| Dex section check | (implied) | (implied) | `vdex_019_hasDexSection` |
| Quickening info retrieval | `vdex_006_GetQuickeningInfo` | `vdex_010_GetQuickeningInfo` | `vdex_019_GetQuickeningInfo` + `vdex_019_GetQuickenInfoOffsetTable` |
| Quickening lookup mechanism | Linear pointer advance | Code-item offset iterator | Compact offset table (`getOffset`) |
| Access flag unhiding: fields | No | No | Yes (`dex_unhideAccessFlags`) |
| Access flag unhiding: methods | No | No | Yes (`dex_unhideAccessFlags`) |
| Code item dedup (hashset) | No | No | Yes (`hashset_t`) |
| CompactDex (CDex) support | No | No | Yes |
| Validates all quicken data consumed | Yes (pointer check) | Yes (`QuickeningInfoIt_Done`) | N/A (offset-based, no exhaustion check) |

Sources: [src/vdex/vdex_backend_006.c:335-493](), [src/vdex/vdex_backend_010.c:347-511](), [src/vdex/vdex_backend_019.c:393-677]()

---

## Quickening Offset Lookup Mechanisms

The biggest structural difference between backends is how each one maps a method to its quickening data blob. All three mechanisms sit between the method iterator and the call to `vdex_decompiler_NNN_decompile`.

### Version 006: Linear Pointer

[src/vdex/vdex_backend_006.c:345-348]()

The entire quickening blob is a flat sequence. Each method's entry is prefixed by a `u4` length. The backend maintains `quickening_info_ptr` and advances it manually after each method:

```
[u4 size][blob...][u4 size][blob...] ...
```

After processing all Dex files, the pointer must equal `quickening_info_end` or an error is reported.

[src/vdex/vdex_backend_006.c:417-429](), [src/vdex/vdex_backend_006.c:487-490]()

### Version 010: Code-Item Offset Iterator

[src/vdex/vdex_backend_010.c:30-57]()

The quickening blob contains a per-Dex-file index table at its tail. `QuickeningInfoIt_Init` locates the correct slice for the current Dex file index. The iterator exposes:

| Function | Role |
|---|---|
| `QuickeningInfoIt_Init` | Initialize iterator for a given Dex file index |
| `QuickeningInfoIt_Done` | Returns true when all entries are consumed |
| `QuickeningInfoIt_Advance` | Move to the next entry |
| `QuickeningInfoIt_GetCurrentCodeItemOffset` | Return the code item byte offset for the current entry |
| `GetCurrentQuickeningInfo` | Fill a `vdex_data_array_t` with the quickening data for the current entry |

The backend matches `curDexMethod.codeOff` against `QuickeningInfoIt_GetCurrentCodeItemOffset()` and only calls `GetCurrentQuickeningInfo` and `QuickeningInfoIt_Advance` when they match.

[src/vdex/vdex_backend_010.c:429-444](), [src/vdex/vdex_backend_010.c:480-501]()

### Version 019: Compact Offset Table

[src/vdex/vdex_backend_019.c:30-76]()

Version 019 uses a bit-packed compact offset table. The global state consists of three file-static variables:

- `pCompactOffsetTable_19` — pointer to the table of 32-bit chunk offsets
- `compactOffsetMinOffset_19` — minimum quickening offset, subtracted from encoded values
- `pCompactOffsetDataBegin_19` — base of the data blocks

`initCompactOffset` reads the table header to populate these, and `getOffset(index)` decodes the offset for a given global method index using a 16-bit bitmask per block of 16 methods (`kElementsPerIndex = 16`) and LEB128-encoded deltas.

**Diagram: compact offset table decode path (019)**

```mermaid
flowchart TD
    A["getOffset(index)"]
    A --> B["block_idx = index / 16\nbit_idx = index % 16"]
    B --> C["chunk_offset = pCompactOffsetTable_19[block_idx]"]
    C --> D["block = pCompactOffsetDataBegin_19 + chunk_offset"]
    D --> E["read u16 bit_mask from block"]
    E --> F{"bit_mask & (1 << bit_idx) == 0?"}
    F -->|"yes"| G["return 0 (not quickened)"]
    F -->|"no"| H["count = popcount(bit_mask << (ptr_bits - 1 - bit_idx))"]
    H --> I["current_offset = compactOffsetMinOffset_19"]
    I --> J["loop count times:\ncurrent_offset += dex_readULeb128(&block)"]
    J --> K["return current_offset"]
```

Once the offset is known, `getQuickeningInfoAt` extracts the relevant sub-array from the global quickening blob:

[src/vdex/vdex_backend_019.c:84-95]()

An offset of `0` means the method has no quickening data.

Sources: [src/vdex/vdex_backend_006.c:417-458](), [src/vdex/vdex_backend_010.c:30-57](), [src/vdex/vdex_backend_019.c:30-95]()

---

## Access Flag Unhiding

Starting with version 019, ART encodes hidden API restriction metadata into the high bits of field and method access flags within the class data section. The backend restores original access flags by calling `dex_unhideAccessFlags` for every field and method, regardless of whether unquickening is enabled.

[src/vdex/vdex_backend_019.c:472-491](), [src/vdex/vdex_backend_019.c:500-504]()

In backends 006 and 010, fields are iterated and skipped without calling `dex_unhideAccessFlags`.

[src/vdex/vdex_backend_006.c:390-400](), [src/vdex/vdex_backend_010.c:401-413]()

---

## Code Item Deduplication (019 Only)

In version 019, multiple class definitions in a CDex file may share the same code item (due to deduplication in the shared data section). To avoid unquickening the same code item twice (which would corrupt the data), the backend maintains a `hashset_t` per Dex file:

[src/vdex/vdex_backend_019.c:441-446]()

Before decompiling any method, the backend calls `dex_getCodeItemInfo` to obtain the code pointer and checks `hashset_is_member`. If the code item is already present in the set, it calls the walk-only path (`vdex_decompiler_019_walk`) and skips decompilation. Otherwise, it inserts the pointer into the set and proceeds.

[src/vdex/vdex_backend_019.c:511-537]()

The hashset is destroyed at the end of each Dex file's processing loop.

[src/vdex/vdex_backend_019.c:602-603]()

Sources: [src/vdex/vdex_backend_019.c:441-603]()

---

## Compact DEX Shared Data Reconstruction (019 Only)

CDex files store a deduplicated shared data section outside the main file body (pointed to by `dataOff` in the `cdexHeader`). When writing an extracted file, this shared section must be appended immediately after the main section to produce a self-contained output.

[src/vdex/vdex_backend_019.c:605-632]()

The reconstruction steps are:

1. Read `pCdexHeader->fileSize` (size of the main section) and `pCdexHeader->dataSize` (size of the shared section).
2. Record `origDataAddr = dex_getDataAddr(dexFileBuf)` (the in-memory address of the shared section).
3. Patch `pCdexHeader->dataOff = pCdexHeader->fileSize` so the header reflects the new layout.
4. Update `pCdexHeader->fileSize += shared_section_size`.
5. Allocate a new buffer of size `pCdexHeader->fileSize` and `memcpy` both sections into it.

**Diagram: CDex buffer reconstruction (019)**

```mermaid
flowchart LR
    subgraph "In-memory (mmap'd Vdex)"
        A["dexFileBuf\n[main section]\nfileSize bytes"]
        B["origDataAddr\n[shared data section]\ndataSize bytes"]
    end
    subgraph "Output buffer (cdexBuf)"
        C["[main section copy]\nmainSectionSize bytes"]
        D["[shared data copy]\nshared_section_size bytes"]
    end
    A -->|"memcpy"| C
    B -->|"memcpy"| D
```

After reconstruction, `dataBuf` and `dataSize` point to the merged buffer, which is then passed to CRC repair and `outWriter_DexFile`. The buffer is `free`'d after the write.

Sources: [src/vdex/vdex_backend_019.c:605-668]()

---

## CRC Verification and Repair

After all methods in a Dex file are processed, each backend verifies or repairs the Adler-32 checksum stored in the Dex header.

**Diagram: CRC logic (all backends)**

```mermaid
flowchart TD
    A{"pRunArgs->unquicken?"}
    A -->|"yes"| B{"dex_checkType == kCompactDex?"}
    B -->|"yes (CDex)"| C["dex_repairDexCRC(dataBuf, dataSize)\n(always repair CDex)"]
    B -->|"no (DEX)"| D["curChecksum = dex_computeDexCRC(dataBuf, dataSize)"]
    D --> E{"curChecksum == dex_getChecksum(dataBuf)?"}
    E -->|"match"| OK["proceed"]
    E -->|"mismatch"| F{"pRunArgs->ignoreCrc?"}
    F -->|"yes"| G["dex_repairDexCRC(dataBuf, dataSize)"]
    F -->|"no"| H["LOGMSG error\nreturn -1"]
    A -->|"no (walk-only)"| I["dex_repairDexCRC(dataBuf, dataSize)\n(always repair when not decompiling)"]
```

The rationale for the unconditional repair in walk-only mode is that `vdex_decompiler_NNN_walk` may log disassembly without modifying bytes, but the original Vdex CRC will not match the extracted Dex CRC. Repair ensures downstream tools can validate the output file.

Sources: [src/vdex/vdex_backend_006.c:462-479](), [src/vdex/vdex_backend_010.c:480-502](), [src/vdex/vdex_backend_019.c:634-658]()

---

## Output

After CRC handling, each backend calls `outWriter_DexFile` with the Vdex filename, the current Dex file index, and the final buffer:

[src/vdex/vdex_backend_006.c:481-484](), [src/vdex/vdex_backend_010.c:504-507](), [src/vdex/vdex_backend_019.c:660-663]()

`outWriter_DexFile` constructs the output filename (using `dex_file_idx` to generate `classes.dex`, `classes2.dex`, etc.), selects `.dex` or `.cdex` as the suffix based on `dex_checkType`, and writes the buffer to disk. See [Output Writer](#5.3) for details.

On success, `process()` returns `numberOfDexFiles`. On error, it returns `-1`.

---

## Decompiler and Walk Dispatch

**Diagram: per-version decompiler and walk function calls**

```mermaid
flowchart TD
    subgraph "006"
        B006["vdex_backend_006_process"]
        B006 -->|"unquicken"| D006["vdex_decompiler_006_decompile(dexFileBuf, &curDexMethod,\nquickening_info_ptr, quickening_size, true)"]
        B006 -->|"walk-only"| W006["vdex_decompiler_006_walk(dexFileBuf, &curDexMethod)"]
    end
    subgraph "010"
        B010["vdex_backend_010_process"]
        B010 -->|"unquicken"| D010["vdex_decompiler_010_decompile(dexFileBuf, &curDexMethod,\n&curQuickInfo, true)"]
        B010 -->|"walk-only"| W010["vdex_decompiler_010_walk(dexFileBuf, &curDexMethod)"]
    end
    subgraph "019"
        B019["vdex_backend_019_process"]
        B019 -->|"unquicken (new item)"| D019["vdex_decompiler_019_decompile(dexFileBuf, &curDexMethod,\n&quickenData, true)"]
        B019 -->|"already seen (hashset)"| W019a["vdex_decompiler_019_walk(dexFileBuf, &curDexMethod)"]
        B019 -->|"walk-only"| W019b["vdex_decompiler_019_walk(dexFileBuf, &curDexMethod)"]
    end
```

Sources: [src/vdex/vdex_backend_006.c:417-458](), [src/vdex/vdex_backend_010.c:429-476](), [src/vdex/vdex_backend_019.c:510-598]()

---

# Page: Unquickening Decompiler

# Unquickening Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hashset/hashset.c](src/hashset/hashset.c)
- [src/hashset/hashset.h](src/hashset/hashset.h)
- [src/vdex/vdex_decompiler_006.c](src/vdex/vdex_decompiler_006.c)
- [src/vdex/vdex_decompiler_010.c](src/vdex/vdex_decompiler_010.c)
- [src/vdex/vdex_decompiler_010.h](src/vdex/vdex_decompiler_010.h)
- [src/vdex/vdex_decompiler_019.c](src/vdex/vdex_decompiler_019.c)
- [src/vdex/vdex_decompiler_019.h](src/vdex/vdex_decompiler_019.h)

</details>



This page covers the three decompiler modules (`vdex_decompiler_006`, `vdex_decompiler_010`, `vdex_decompiler_019`) responsible for reversing ART's quickening optimizations at the bytecode level. It explains what quickening is, which opcodes are affected, how each version reads quickening metadata, and how the in-place instruction rewrites are performed.

For how the decompiler is invoked within the larger per-file processing loop, see the Processing Backends page ([4.2](#4.2)). For the instruction accessor functions (`dexInstr_SetOpcode`, `dexInstr_SetVRegB`, etc.) that the decompilers call, see the Instruction Processing page ([3.2](#3.2)).

---

## What Is Quickening?

When Android installs an APK, the ART runtime optimizes DEX bytecode through a process called **quickening**. Quickening replaces certain standard DEX opcodes with ART-internal variants that embed pre-resolved vtable indices and field offsets directly into the instruction word. This eliminates lookup overhead at runtime but produces bytecode that is not valid standard DEX and cannot be read by any tool other than ART itself.

**Unquickening** is the reverse process: restoring the original standard opcodes and reconstructing the correct DEX indices from the companion QuickeningInfo section stored in the Vdex file.

When `--no-unquicken` is passed on the command line, the decompiler is bypassed entirely and the walk-only path is used instead.

---

## Quickened Opcode Mapping

The following table lists every quickened opcode handled by the decompilers and the standard opcode it is restored to.

| Quickened Opcode | Restored To | Handler |
|---|---|---|
| `RETURN_VOID_NO_BARRIER` | `RETURN_VOID` | inline in main loop |
| `NOP` (used as CHECK_CAST) | `CHECK_CAST` | `DecompileNop()` |
| `IGET_QUICK` | `IGET` | `DecompileInstanceFieldAccess()` |
| `IGET_WIDE_QUICK` | `IGET_WIDE` | `DecompileInstanceFieldAccess()` |
| `IGET_OBJECT_QUICK` | `IGET_OBJECT` | `DecompileInstanceFieldAccess()` |
| `IGET_BOOLEAN_QUICK` | `IGET_BOOLEAN` | `DecompileInstanceFieldAccess()` |
| `IGET_BYTE_QUICK` | `IGET_BYTE` | `DecompileInstanceFieldAccess()` |
| `IGET_CHAR_QUICK` | `IGET_CHAR` | `DecompileInstanceFieldAccess()` |
| `IGET_SHORT_QUICK` | `IGET_SHORT` | `DecompileInstanceFieldAccess()` |
| `IPUT_QUICK` | `IPUT` | `DecompileInstanceFieldAccess()` |
| `IPUT_BOOLEAN_QUICK` | `IPUT_BOOLEAN` | `DecompileInstanceFieldAccess()` |
| `IPUT_BYTE_QUICK` | `IPUT_BYTE` | `DecompileInstanceFieldAccess()` |
| `IPUT_CHAR_QUICK` | `IPUT_CHAR` | `DecompileInstanceFieldAccess()` |
| `IPUT_SHORT_QUICK` | `IPUT_SHORT` | `DecompileInstanceFieldAccess()` |
| `IPUT_WIDE_QUICK` | `IPUT_WIDE` | `DecompileInstanceFieldAccess()` |
| `IPUT_OBJECT_QUICK` | `IPUT_OBJECT` | `DecompileInstanceFieldAccess()` |
| `INVOKE_VIRTUAL_QUICK` | `INVOKE_VIRTUAL` | `DecompileInvokeVirtual()` |
| `INVOKE_VIRTUAL_RANGE_QUICK` | `INVOKE_VIRTUAL_RANGE` | `DecompileInvokeVirtual()` |

The mapping is identical across all three versions; only the mechanism for reading the replacement index differs.

Sources: [src/vdex/vdex_decompiler_006.c:114-183](), [src/vdex/vdex_decompiler_010.c:113-181](), [src/vdex/vdex_decompiler_019.c:124-208]()

---

## Module Structure

Each version exposes exactly two public functions, declared in its header file.

**Diagram: Public API of the three decompiler modules**

```mermaid
graph TD
    subgraph "vdex_decompiler_006.c / .h"
        d006decompile["vdex_decompiler_006_decompile(dexFileBuf, pDexMethod, quickening_info, quickening_size, decompile_return_instruction)"]
        d006walk["vdex_decompiler_006_walk(dexFileBuf, pDexMethod)"]
    end
    subgraph "vdex_decompiler_010.c / .h"
        d010decompile["vdex_decompiler_010_decompile(dexFileBuf, pDexMethod, pQuickInfo, decompile_return_instruction)"]
        d010walk["vdex_decompiler_010_walk(dexFileBuf, pDexMethod)"]
    end
    subgraph "vdex_decompiler_019.c / .h"
        d019decompile["vdex_decompiler_019_decompile(dexFileBuf, pDexMethod, quickenData, decompile_return_instruction)"]
        d019walk["vdex_decompiler_019_walk(dexFileBuf, pDexMethod)"]
    end
    backend006["vdex_backend_006.c"] --> d006decompile & d006walk
    backend010["vdex_backend_010.c"] --> d010decompile & d010walk
    backend019["vdex_backend_019.c"] --> d019decompile & d019walk
```

Sources: [src/vdex/vdex_decompiler_006.c:97-207](), [src/vdex/vdex_decompiler_010.h:32-35](), [src/vdex/vdex_decompiler_019.h:32-35]()

---

## Code Iterator (All Versions)

All three decompilers use an identical module-level code iterator pattern implemented with four static globals:

| Variable | Type | Role |
|---|---|---|
| `code_ptr` | `u2 *` | Current instruction pointer |
| `code_end` | `u2 *` | One past last instruction word |
| `dex_pc` | `u4` | Current DEX program counter (in code units) |
| `cur_code_off` | `u4` | Current byte offset from file start |

Three static functions manage the iterator:

- `initCodeIterator(pCode, codeSize, startCodeOff)` — initialises all four globals.
- `isCodeIteratorDone()` — returns true when `code_ptr >= code_end`.
- `codeIteratorAdvance()` — calls `dexInstr_SizeInCodeUnits(code_ptr)` to compute the step, then advances all four globals accordingly.

Sources: [src/vdex/vdex_decompiler_006.c:30-49](), [src/vdex/vdex_decompiler_010.c:37-56](), [src/vdex/vdex_decompiler_019.c:39-64]()

---

## Per-Version Quickening Info Formats

The three versions differ significantly in how the QuickeningInfo blob is structured and how indices are retrieved from it.

### Version 006 — PC-keyed ULEB128 pairs

Version 006 stores quickening data as a sequence of `(dex_pc, index)` pairs, each encoded as two consecutive ULEB128 values. Two pointer globals track consumption:

- `quickening_info_ptr` — current read position
- `quickening_info_end` — end of the blob

`GetIndexAt(dex_pc)` reads one `(pc, index)` pair and asserts that the stored PC matches the expected PC. For `NOP` instructions, `DecompileNop` first peeks ahead to check whether the next PC matches the current instruction before consuming any data; if it does not match, the NOP is left alone.

[src/vdex/vdex_decompiler_006.c:27-61]()

### Version 010 — Sequential u16 array

Version 010 stores quickening data as a flat array of little-endian `u2` (16-bit) values. The total number of entries is derived by dividing the blob size by two:

```
NumberOfIndices(bytes) = bytes / sizeof(u2)
```

Three globals manage state:

- `quicken_info_ptr` — base pointer of the array
- `quicken_info_number_of_indices` — total entry count
- `quicken_index` — current read position (index into array)

`GetData(index)` reads `quicken_info_ptr[index*2] | (quicken_info_ptr[index*2+1] << 8)`. `NextIndex()` reads `GetData(quicken_index)` and increments `quicken_index`, asserting it does not exceed `quicken_info_number_of_indices`.

[src/vdex/vdex_decompiler_010.c:27-63]()

### Version 019 — ULEB128-prefixed u16 array

Version 019 uses the same u16 array layout as version 010, but the blob begins with a ULEB128-encoded count of entries rather than deriving the count from the byte size:

```
quicken_info_number_of_indices = dex_readULeb128(&quicken_info_ptr)
```

`initQuickenInfoTable` reads this prefix and advances `quicken_info_ptr` past it before any index reads occur. The sentinel value `kDexNoIndex16` (`0xFFFF`) is used in the NOP case to distinguish a real `NOP` (no quickening applied) from a `CHECK_CAST` encoded as `NOP`.

[src/vdex/vdex_decompiler_019.c:27-48](), [src/vdex/vdex_decompiler_019.c:66-71]()

**Diagram: Quickening info format comparison**

```mermaid
graph LR
    subgraph "006: ULEB128 pairs"
        A006["[ULEB128 dex_pc | ULEB128 index] ..."]
    end
    subgraph "010: flat u16 array"
        A010["[u2 index0][u2 index1] ... (count = size/2)"]
    end
    subgraph "019: prefixed u16 array"
        A019["[ULEB128 count][u2 index0][u2 index1] ..."]
    end
```

Sources: [src/vdex/vdex_decompiler_006.c:51-61](), [src/vdex/vdex_decompiler_010.c:31-35](), [src/vdex/vdex_decompiler_019.c:31-48]()

---

## Instruction Rewrite Logic

Three static helper functions perform the actual in-place bytecode rewrite. They are identical across all three versions except that version 006 passes `dex_pc` to `GetIndexAt` while versions 010/019 use the sequential `NextIndex()`.

### `DecompileInstanceFieldAccess(insns, new_opcode)`

Handles all `IGET_*_QUICK` and `IPUT_*_QUICK` variants.

1. Reads one index via `NextIndex()` (or `GetIndexAt(dex_pc)` in v006).
2. Calls `dexInstr_SetOpcode(insns, new_opcode)` to replace the opcode.
3. Calls `dexInstr_SetVRegC_22c(insns, index)` to write the field index into the C register slot of the 22c-format instruction.

Sources: [src/vdex/vdex_decompiler_006.c:81-85](), [src/vdex/vdex_decompiler_010.c:79-83](), [src/vdex/vdex_decompiler_019.c:87-91]()

### `DecompileInvokeVirtual(insns, new_opcode, is_range)`

Handles `INVOKE_VIRTUAL_QUICK` and `INVOKE_VIRTUAL_RANGE_QUICK`.

1. Reads one index.
2. Calls `dexInstr_SetOpcode(insns, new_opcode)`.
3. If `is_range` is true, calls `dexInstr_SetVRegB_3rc(insns, index)` (3rc format); otherwise calls `dexInstr_SetVRegB_35c(insns, index)` (35c format).

Sources: [src/vdex/vdex_decompiler_006.c:87-95](), [src/vdex/vdex_decompiler_010.c:85-93](), [src/vdex/vdex_decompiler_019.c:93-101]()

### `DecompileNop(insns [, dex_pc])`

Handles the `NOP`-encoded `CHECK_CAST` case.

- **Version 006:** First peeks at the next stored PC without consuming it. If it does not match the current `dex_pc`, returns false (genuine NOP). If it matches, calls `GetIndexAt(dex_pc)` twice to read the reference register index and the type index.
- **Versions 010/019:** Reads two sequential indices. If the first equals `kDexNoIndex16` (`0xFFFF`), the NOP is genuine and the function returns false. Otherwise, the second index is the type index.

In both cases, if a rewrite is warranted:

1. `dexInstr_SetOpcode(insns, CHECK_CAST)`
2. `dexInstr_SetVRegA_21c(insns, reference_index)`
3. `dexInstr_SetVRegB_21c(insns, type_index)`

Sources: [src/vdex/vdex_decompiler_006.c:63-79](), [src/vdex/vdex_decompiler_010.c:65-77](), [src/vdex/vdex_decompiler_019.c:73-85]()

---

## Main Decompile Loop

**Diagram: `vdex_decompiler_NNN_decompile` control flow**

```mermaid
flowchart TD
    A["Enter vdex_decompiler_NNN_decompile"] --> B{"quickenData->size == 0\nAND !decompile_return_instruction?"}
    B -- Yes --> RET_TRUE["return true (no-op)"]
    B -- No --> C["dex_getCodeItemInfo → pCode, codeSize"]
    C --> D["dex_getFirstInstrOff → startCodeOff"]
    D --> E["initQuickenInfoTable (019 only: read ULEB128 count)"]
    E --> F["initCodeIterator(pCode, codeSize, startCodeOff)"]
    F --> LOOP{"isCodeIteratorDone()?"}
    LOOP -- Done --> VALID
    LOOP -- Not done --> G["dexInstr_getOpcode(code_ptr)"]
    G --> SW{switch opcode}
    SW -- "RETURN_VOID_NO_BARRIER" --> H["dexInstr_SetOpcode(RETURN_VOID)"]
    SW -- "NOP" --> I["DecompileNop → may rewrite to CHECK_CAST"]
    SW -- "IGET/IPUT_*_QUICK" --> J["DecompileInstanceFieldAccess"]
    SW -- "INVOKE_VIRTUAL[_RANGE]_QUICK" --> K["DecompileInvokeVirtual"]
    SW -- "other" --> L["hasCodeChange = false"]
    H & I & J & K --> M{"hasCodeChange?"}
    M -- Yes --> N["dex_dumpInstruction (after)"]
    M -- No --> ADV
    N --> ADV["codeIteratorAdvance()"]
    ADV --> LOOP
    VALID{"quicken_index ==\nquicken_info_number_of_indices?"}
    VALID -- Yes --> OK["return true"]
    VALID -- No --> ERR["LOGMSG(l_ERROR) → return false"]
```

Sources: [src/vdex/vdex_decompiler_019.c:103-228](), [src/vdex/vdex_decompiler_010.c:95-201](), [src/vdex/vdex_decompiler_006.c:97-197]()

---

## Boundary Validation

After the loop completes, each version checks that all quickening info was consumed.

### Versions 010 and 019

```
if (quicken_index != quicken_info_number_of_indices) { ... }
```

- If `quicken_index == 0`: logs an error about potentially duplicate methods but does **not** return false (considered non-fatal).
- Otherwise: logs the number of unprocessed items and returns `false`.

Sources: [src/vdex/vdex_decompiler_010.c:189-199](), [src/vdex/vdex_decompiler_019.c:216-225]()

### Version 006

```
if (quickening_info_ptr != quickening_info_end) { ... }
```

Same non-fatal / fatal split as above, but uses pointer arithmetic rather than index comparison. Note there is a tautological condition in the source at [src/vdex/vdex_decompiler_006.c:185-193]() where both branches check `quickening_info_ptr == quickening_info_end`; the intent of the first branch was to check `quickening_info_ptr == quickening_info` (i.e., zero consumption).

---

## `RETURN_VOID_NO_BARRIER` Handling

`RETURN_VOID_NO_BARRIER` is a special case that does not consume any quickening index. It is rewritten to `RETURN_VOID` unconditionally whenever the `decompile_return_instruction` parameter is `true`. This flag is controlled by the backend and is typically set when the Vdex version requires it. No entry in the quickening info blob corresponds to this opcode.

Sources: [src/vdex/vdex_decompiler_006.c:118-122](), [src/vdex/vdex_decompiler_010.c:117-121](), [src/vdex/vdex_decompiler_019.c:128-132]()

---

## Walk-Only Path

When `--no-unquicken` is active or when the backend calls `_walk` instead of `_decompile`, the decompiler iterates over the code but makes no modifications. It calls `dex_dumpInstruction` on each instruction for disassembly output and then advances the iterator.

Version 019's `vdex_decompiler_019_walk` additionally handles Compact DEX code items: it checks `dex_checkType(dexFileBuf)` and reads from `cdexCode` (calling `dex_DecodeCDexFields`) rather than `dexCode` when the file type is not `kNormalDex`.

Sources: [src/vdex/vdex_decompiler_006.c:199-207](), [src/vdex/vdex_decompiler_010.c:203-211](), [src/vdex/vdex_decompiler_019.c:230-250]()

---

## `RETURN_VOID_NO_BARRIER` vs Index-Consuming Opcodes

A key invariant is that `RETURN_VOID_NO_BARRIER` does **not** consume a quickening index. The `NOP`/`CHECK_CAST` case consumes **two** indices (reference + type). All other quickened opcodes consume **one** index each. The loop relies on `NextIndex()` being called exactly the right number of times; the post-loop boundary check validates this.

| Opcode Category | Indices Consumed |
|---|---|
| `RETURN_VOID_NO_BARRIER` | 0 |
| `NOP` (genuine) | 1 (v010/v019: consumed to check sentinel) |
| `NOP` → `CHECK_CAST` | 2 (reference\_index + type\_index) |
| `IGET_*_QUICK` / `IPUT_*_QUICK` | 1 |
| `INVOKE_VIRTUAL[_RANGE]_QUICK` | 1 |

Sources: [src/vdex/vdex_decompiler_010.c:65-77](), [src/vdex/vdex_decompiler_019.c:66-84]()

---

## Disassembler Integration

Both code paths (`_decompile` and `_walk`) call `dex_dumpInstruction` for every instruction. In the decompile path it is called **before** any rewrite (with `false` as the last argument) and then again **after** the rewrite (with `true`) only if `hasCodeChange` is set. The `log_dis` call before the loop logs the size of the quickening data blob for the current method.

These calls are gated by the disassembler enable flag; if `--dis` was not passed, `dex_dumpInstruction` is a no-op. See [3.3](#3.3) for details on the disassembler.

Sources: [src/vdex/vdex_decompiler_019.c:122-126](), [src/vdex/vdex_decompiler_019.c:210-213]()

---

# Page: Verified Dependencies

# Verified Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vdex/vdex_backend_006.c](src/vdex/vdex_backend_006.c)
- [src/vdex/vdex_backend_010.c](src/vdex/vdex_backend_010.c)
- [src/vdex/vdex_backend_019.c](src/vdex/vdex_backend_019.c)

</details>



This page documents the **VerifierDeps** section embedded in Vdex files: its purpose, binary layout, the in-memory data structures used to represent it, the parse and cleanup flows, and the output produced by the `--deps` flag. For background on the Vdex file format as a whole, see [Vdex File Processing](#4). For the per-version backends that host this logic, see [Processing Backends](#4.2).

---

## Purpose

ART's `MethodVerifier` resolves class, field, and method references during DEX bytecode verification. Recording the *outcomes* of those resolutions — which types are assignable to which, which fields resolve to which classes, which methods are present and with what flags — allows the runtime to skip full re-verification on subsequent boots, provided the dependencies have not changed.

These outcomes are stored in the **VerifierDeps** section of the Vdex file, one block per embedded DEX file. vdexExtractor parses and displays this section when invoked with the `--deps` flag.

---

## Data Structures

Each version of the Vdex format uses its own set of parallel structures. The structures are identical in layout across versions; only their type names carry version suffixes (`_006`, `_010`, `_019`).

### Top-Level Container

```
vdexDeps_NNN
├── numberOfDexFiles  : u4
└── pVdexDepData[]   : vdexDepData_NNN[numberOfDexFiles]
```

### Per-DEX Dependency Block (`vdexDepData_NNN`)

| Field | Type | Description |
|---|---|---|
| `extraStrings` | `vdexDepStrings_NNN` | Strings not present in the DEX string table |
| `assignTypeSets` | `vdexDepTypeSet_NNN` | Pairs `(src, dst)` where `src` must be assignable to `dst` |
| `unassignTypeSets` | `vdexDepTypeSet_NNN` | Pairs `(src, dst)` where `src` must **not** be assignable to `dst` |
| `classes` | `vdexDepClassResSet_NNN` | Classes that must (or must not) resolve with given access flags |
| `fields` | `vdexDepFieldResSet_NNN` | Fields with expected declaring class and access flags |
| `methods` *(010, 019)* | `vdexDepMethodResSet_NNN` | All methods combined |
| `directMethods` *(006 only)* | `vdexDepMethodResSet_006` | Direct (static/private/constructor) methods |
| `virtualMethods` *(006 only)* | `vdexDepMethodResSet_006` | Virtual methods |
| `interfaceMethods` *(006 only)* | `vdexDepMethodResSet_006` | Interface methods |
| `unvfyClasses` | `vdexDepUnvfyClassesSet_NNN` | Classes deferred to runtime verification |

### Resolution Entry Layouts

**Type set entry** (`vdexDepSet_NNN`):

| Field | Type |
|---|---|
| `dstIndex` | `u4` — string ID of the destination type |
| `srcIndex` | `u4` — string ID of the source type |

**Class resolution entry** (`vdexDepClassRes_NNN`):

| Field | Type |
|---|---|
| `typeIdx` | `u4` — DEX type index |
| `accessFlags` | `u4` — expected flags, or `kUnresolvedMarker` |

**Field resolution entry** (`vdexDepFieldRes_NNN`):

| Field | Type |
|---|---|
| `fieldIdx` | `u4` — DEX field index |
| `accessFlags` | `u4` — expected flags, or `kUnresolvedMarker` |
| `declaringClassIdx` | `u4` — string ID of the declaring class |

**Method resolution entry** (`vdexDepMethodRes_NNN`):

| Field | Type |
|---|---|
| `methodIdx` | `u4` — DEX method index |
| `accessFlags` | `u4` — expected flags, or `kUnresolvedMarker` |
| `declaringClassIdx` | `u4` — string ID of the declaring class |

**Unverified class entry** (`vdexDepUnvfyClass_NNN`):

| Field | Type |
|---|---|
| `typeIdx` | `u4` — DEX type index |

### `kUnresolvedMarker`

When `accessFlags` equals `kUnresolvedMarker`, the referenced symbol could not be resolved during the original verification pass. The dump output translates this to the string `"must not"` (for classes) or `"unresolved"` (for fields and methods), rather than printing a numeric flag value.

Sources: [src/vdex/vdex_backend_019.c:102-175](), [src/vdex/vdex_backend_010.c:64-137](), [src/vdex/vdex_backend_006.c:34-107]()

---

## String ID Resolution

String IDs used in `vdexDepSet_NNN` and `declaringClassIdx` fields span two namespaces:

```
if (stringId < dex_getStringIdsSize(dexFileBuf)):
    → DEX string table  (dex_getStringDataByIdx)
else:
    → extraStrings array (adjusted by subtracting DEX string count)
```

This is implemented by `getStringFromId` in each backend file.

**Diagram: String ID Resolution**

```mermaid
flowchart TD
    A["stringId (u4)"] --> B{"stringId < dex_getStringIdsSize?"}
    B -- "yes" --> C["dex_getStringDataByIdx(dexFileBuf, stringId)"]
    B -- "no" --> D["adjusted = stringId - numIdsInDex"]
    D --> E["extraStrings.strings[adjusted]"]
```

Sources: [src/vdex/vdex_backend_019.c:177-190](), [src/vdex/vdex_backend_010.c:139-152](), [src/vdex/vdex_backend_006.c:109-122]()

---

## Parsing Flow: `initDepsInfo`

`initDepsInfo` is called from the `dumpDepsInfo` entry point before any output is produced. It reads the raw VerifierDeps bytes and populates the in-memory tree of structures.

**Diagram: `initDepsInfo` parsing flow**

```mermaid
flowchart TD
    A["vdex_backend_NNN_dumpDepsInfo(vdexFileBuf)"] --> B["vdex_NNN_GetVerifierDeps → vdex_data_array_t vDeps"]
    B --> C{"vDeps.size == 0?"}
    C -- "yes" --> D["return NULL"]
    C -- "no" --> E["utils_malloc: vdexDeps_NNN + pVdexDepData[numberOfDexFiles]"]
    E --> F["set depsDataStart = vDeps.data\ndepsDataEnd = vDeps.data + vDeps.size"]
    F --> G["for each DEX file i"]
    G --> H["vdex_NNN_GetNextDexFileData → dexFileBuf"]
    H --> I["decodeDepStrings → extraStrings"]
    I --> J["decodeDepTypeSet → assignTypeSets"]
    J --> K["decodeDepTypeSet → unassignTypeSets"]
    K --> L["decodeDepClasses → classes"]
    L --> M["decodeDepFields → fields"]
    M --> N["decodeDepMethods → methods (or 3x in v006)"]
    N --> O["decodeDepUnvfyClasses → unvfyClasses"]
    O --> P{"more DEX files?"}
    P -- "yes" --> G
    P -- "no" --> Q["CHECK_LE(depsDataStart, depsDataEnd)"]
    Q --> R["return pVdexDeps"]
```

### LEB128 Decoding

Every count and every index in the VerifierDeps section is encoded as an **unsigned LEB128** value. The helper `decodeUint32WithOverflowCheck` wraps `dex_readULeb128` and asserts that the read pointer is still within bounds before each read.

Extra strings are stored as consecutive null-terminated byte sequences. `decodeDepStrings` reads a count, then advances the cursor by `strlen + 1` for each string, storing a direct pointer into the mapped file buffer rather than copying.

Sources: [src/vdex/vdex_backend_019.c:192-243](), [src/vdex/vdex_backend_010.c:154-204](), [src/vdex/vdex_backend_006.c:150-206]()

---

## Version Differences

**Diagram: `vdexDepData_NNN` structure across versions**

```mermaid
classDiagram
    class vdexDepData_006 {
        +vdexDepStrings_006 extraStrings
        +vdexDepTypeSet_006 assignTypeSets
        +vdexDepTypeSet_006 unassignTypeSets
        +vdexDepClassResSet_006 classes
        +vdexDepFieldResSet_006 fields
        +vdexDepMethodResSet_006 directMethods
        +vdexDepMethodResSet_006 virtualMethods
        +vdexDepMethodResSet_006 interfaceMethods
        +vdexDepUnvfyClassesSet_006 unvfyClasses
    }
    class vdexDepData_010 {
        +vdexDepStrings_010 extraStrings
        +vdexDepTypeSet_010 assignTypeSets
        +vdexDepTypeSet_010 unassignTypeSets
        +vdexDepClassResSet_010 classes
        +vdexDepFieldResSet_010 fields
        +vdexDepMethodResSet_010 methods
        +vdexDepUnvfyClassesSet_010 unvfyClasses
    }
    class vdexDepData_019 {
        +vdexDepStrings_019 extraStrings
        +vdexDepTypeSet_019 assignTypeSets
        +vdexDepTypeSet_019 unassignTypeSets
        +vdexDepClassResSet_019 classes
        +vdexDepFieldResSet_019 fields
        +vdexDepMethodResSet_019 methods
        +vdexDepUnvfyClassesSet_019 unvfyClasses
    }
```

The sole structural difference between format versions is that version 006 stores method dependencies in three separate sets — `directMethods`, `virtualMethods`, and `interfaceMethods` — while versions 010 and 019 fold all three into a single `methods` set. Consequently, `initDepsInfo` in `vdex_backend_006.c` calls `decodeDepMethods` three times [src/vdex/vdex_backend_006.c:193-199](), while the 010 and 019 variants call it once each.

Sources: [src/vdex/vdex_backend_006.c:193-199](), [src/vdex/vdex_backend_010.c:196-200](), [src/vdex/vdex_backend_019.c:234-239]()

---

## `destroyDepsInfo` Cleanup

`destroyDepsInfo` performs the reverse of allocation in `initDepsInfo`. It iterates over each `vdexDepData_NNN` entry and calls `free` on all heap-allocated inner arrays, then frees `pVdexDepData` and the top-level `vdexDeps_NNN` struct itself.

Note that `extraStrings.strings` is an array of `char *` pointers allocated by `utils_calloc`; the strings themselves are direct pointers into the mmap'd file buffer and are **not** individually freed.

Sources: [src/vdex/vdex_backend_019.c:261-273](), [src/vdex/vdex_backend_010.c:222-234](), [src/vdex/vdex_backend_006.c:226-240]()

---

## `dumpDepsInfo` Output

The public entry point for each backend is:

| Backend | Function |
|---|---|
| `vdex_backend_006.c` | `vdex_backend_006_dumpDepsInfo` |
| `vdex_backend_010.c` | `vdex_backend_010_dumpDepsInfo` |
| `vdex_backend_019.c` | `vdex_backend_019_dumpDepsInfo` |

These are registered in the `vdex_api_env_t` vtable as the `dumpDepsInfo` function pointer and are called by `main` when `--deps` is passed (see [Vdex Version Dispatch](#2.2)).

All output goes through `log_dis`, which routes to the configured log file or stdout (see [Logging System](#5.1)).

**Diagram: `dumpDepsInfo` call and output structure**

```mermaid
flowchart TD
    A["pVdex->dumpDepsInfo(vdexFileBuf)"] --> B["initDepsInfo(vdexFileBuf)"]
    B --> C{"pVdexDeps == NULL?"}
    C -- "yes" --> W["LOGMSG l_WARN: Malformed"]
    C -- "no" --> D{"hasDepsData?"}
    D -- "no" --> CL["goto cleanup"]
    D -- "yes" --> E["log_dis: --- Vdex Deps Info ---"]
    E --> F["for each DEX file i"]
    F --> G["log_dis: extra strings"]
    G --> H["log_dis: assignable type sets"]
    H --> I["log_dis: unassignable type sets"]
    I --> J["log_dis: class dependencies"]
    J --> K["log_dis: field dependencies"]
    K --> L["log_dis: method dependencies"]
    L --> M["log_dis: unverified classes"]
    M --> N{"more DEX files?"}
    N -- "yes" --> F
    N -- "no" --> O["log_dis: --- EOF Vdex Deps Info ---"]
    O --> CL
    CL --> P["destroyDepsInfo(pVdexDeps)"]
```

### Output Format per Category

The text output for each category per DEX file follows this pattern (using version 019 as representative):

| Category | Output format |
|---|---|
| Extra strings | `'<string>'` indexed `0000`–`NNNN` |
| Assignable type sets | `'<src>' must be assignable to '<dst>'` |
| Unassignable type sets | `'<src>' must not be assignable to '<dst>'` |
| Class dependencies | `'<type>' 'must'/'must not' be resolved with access flags '<flags>'` |
| Field dependencies | `'<declaring>'->'{name}':'<type>'` then either `unresolved` or `in class '<cls>' and have the access flags '<flags>'` |
| Method dependencies | `'<declaring>'->'<name>':'<sig>'` then `unresolved` or `in class '<cls>', have the access flags '<flags>'` |
| Unverified classes | `'<type>' is expected to be verified at runtime` |

For **class** and **field** and **method** entries, when `accessFlags == kUnresolvedMarker`, the output substitutes the resolution failure text instead of printing a numeric flag value.

For field and method entries, the type/name/signature strings are resolved through DEX accessors (`dex_getFieldDeclaringClassDescriptor`, `dex_getFieldName`, `dex_getFieldTypeDescriptor`, `dex_getMethodSignature`, etc.) applied to the index stored in the entry.

Version 006 splits method output into three separate sections — `direct method dependencies`, `virtual method dependencies`, `interface method dependencies` — via the helper `dumpDepsMethodInfo` [src/vdex/vdex_backend_006.c:124-148]().

Sources: [src/vdex/vdex_backend_019.c:275-391](), [src/vdex/vdex_backend_010.c:236-345](), [src/vdex/vdex_backend_006.c:242-333]()

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.h](src/common.h)
- [src/log.c](src/log.c)
- [src/out_writer.c](src/out_writer.c)
- [src/utils.c](src/utils.c)

</details>



This page describes the shared infrastructure subsystems that underpin all processing in vdexExtractor: the logging system, file and memory utilities, the output writer, and the foundational common types. These modules have no dependencies on Vdex- or DEX-specific logic and are consumed freely by every other layer in the codebase.

For the foundational type definitions and assertion macros defined in `common.h`, see [Common Types and Definitions](#2.1). For detailed coverage of each subsystem, see the child pages: [Logging System](#5.1), [Utility Functions](#5.2), and [Output Writer](#5.3).

---

## Module Map

The diagram below shows the four infrastructure modules, the files that implement them, and which other subsystems depend on them.

**Infrastructure Modules and Their Consumers**

```mermaid
graph TD
    subgraph infra ["Infrastructure"]
        common_h["common.h\n(types, macros, runArgs_t, infiles_t)"]
        log_c["log.c / log.h\n(log_msg, log_dis, log_raw)"]
        utils_c["utils.c / utils.h\n(mmap, alloc, dir scan, timer)"]
        out_writer_c["out_writer.c / out_writer.h\n(outWriter_DexFile, outWriter_VdexFile)"]
    end

    subgraph consumers ["Consumers"]
        main_c["vdexExtractor.c\n(main)"]
        vdex_api["vdex_api.c"]
        backends["vdex_backend_NNN.c"]
        parsers["vdex_NNN.c"]
        dex_c["dex.c"]
        decompilers["vdex_decompiler_NNN.c"]
    end

    common_h --> main_c
    common_h --> vdex_api
    common_h --> backends
    common_h --> parsers
    common_h --> dex_c
    common_h --> decompilers

    log_c --> main_c
    log_c --> backends
    log_c --> parsers
    log_c --> dex_c
    log_c --> utils_c

    utils_c --> main_c
    utils_c --> backends
    utils_c --> out_writer_c

    out_writer_c --> backends
```

Sources: [src/common.h:1-104](), [src/log.c:1-169](), [src/utils.c:1-404](), [src/out_writer.c:1-122]()

---

## Subsystem Summary

| Module | Files | Primary Role |
|---|---|---|
| Common Types | `src/common.h` | Fixed-width integer types, `runArgs_t`, `infiles_t`, `CHECK` macros |
| Logging | `src/log.c`, `src/log.h` | Level-filtered output, TTY color, disassembler routing, file output |
| Utilities | `src/utils.c`, `src/utils.h` | File mmap, memory allocation, directory scan, string buffers, checksums |
| Output Writer | `src/out_writer.c`, `src/out_writer.h` | Filename formatting, `.dex`/`.cdex`/`_updated.vdex` file writing |

---

## Common Types (`common.h`)

`common.h` is included by virtually every `.c` file. It establishes the shared vocabulary for the entire codebase.

**Type aliases:**

| Alias | Underlying Type |
|---|---|
| `u1` | `uint8_t` |
| `u2` | `uint16_t` |
| `u4` | `uint32_t` |
| `u8` | `uint64_t` |
| `s1` | `int8_t` |
| `s2` | `int16_t` |
| `s4` | `int32_t` |
| `s8` | `int64_t` |
| `unaligned_u4` | `uint32_t` with `__aligned__(1)` |
| `unaligned_s4` | `int32_t` with `__aligned__(1)` |

**Key structs:**

- `runArgs_t` — holds all runtime configuration: `outputDir`, `fileOverride`, `unquicken`, `enableDisassembler`, `ignoreCrc`, `dumpDeps`, `newCrcFile`, `getApi`. Passed by pointer throughout the processing pipeline.
- `infiles_t` — holds the resolved input file list: `inputFile` (the original CLI argument), `files` (expanded array of paths), `fileCnt` (count).

**Assertion macros** (`CHECK_IMPL`, `CHECK`, `CHECK_EQ`, `CHECK_NE`, `CHECK_LT`, `CHECK_LE`, `CHECK_GT`, `CHECK_GE`) evaluate a condition and invoke `LOGMSG(l_FATAL, ...)` on failure, which calls `exitWrapper`. The `LIKELY`/`UNLIKELY` wrappers are thin aliases over `__builtin_expect`.

Sources: [src/common.h:40-103]()

---

## Logging System (`log.c`)

The logging module provides a single entry point `log_msg` that all `LOGMSG`/`LOGMSG_P`/`LOGMSG_RAW`/`DISPLAY` macros expand into. It also provides `log_dis` for disassembler-routed output and `log_raw` for undecorated stdout output.

**Log flow:**

```mermaid
flowchart TD
    A["LOGMSG / LOGMSG_P / LOGMSG_RAW / DISPLAY macro"]
    B["log_msg(dl, perr, raw_print, is_display, ...)"]
    C{"dl > log_minLevel?"}
    D["return (filtered)"]
    E{"is_display?"}
    F["write to STDOUT_FILENO"]
    G["write to log_fd (default: STDOUT_FILENO)"]
    H{"log_isTTY?"}
    I["prepend ANSI color prefix\nappend reset"]
    J{"dl == l_FATAL?"}
    K["exitWrapper(EXIT_FAILURE)"]

    A --> B --> C
    C -- yes --> D
    C -- no --> E
    E -- yes --> F
    E -- no --> G
    F & G --> H
    H -- yes --> I --> J
    H -- no --> J
    J -- yes --> K

    L["log_dis(fmt, ...)"]
    M{"dis_enabled?"}
    N["vfprintf(log_disOut, ...)"]
    L --> M -- yes --> N
    M -- no --> O["return"]
```

**Key module-level state:**

| Variable | Purpose |
|---|---|
| `log_minLevel` | Filters messages below this level (default: `l_INFO`) |
| `log_isTTY` | Whether stdout is a terminal; gates ANSI escape codes |
| `inside_line` | Tracks whether a newline is needed before a structured entry |
| `dis_enabled` | Gates `log_dis` output |
| `log_fd` | File descriptor for structured log output (default: `STDOUT_FILENO`) |
| `log_disOut` | `FILE*` for disassembler output (default: `stdout`, or a log file) |

`log_initLogFile` opens a named file and redirects `log_disOut` to it. `log_closeLogFile` flushes and closes it. `log_setMinLevel` and `log_setDisStatus` are the external control points called from `main`.

For full macro documentation and level enumeration, see [Logging System](#5.1).

Sources: [src/log.c:31-168]()

---

## Utility Functions (`utils.c`)

`utils.c` groups several unrelated but commonly needed capabilities. The table below maps each function to its category and signature.

**Function Reference:**

| Category | Function | Purpose |
|---|---|---|
| File list | `utils_init(infiles_t*)` | Stat input path; populate `infiles_t` from single file or recursive dir scan |
| File list | `utils_readdir(infiles_t*, basePath)` | Internal recursive `readdir` loop; appends to `files[]` |
| File I/O | `utils_mapFileToRead(fileName, fileSz*, fd*)` | `open` + `mmap` with `MAP_PRIVATE`; returns `u1*` buffer |
| File I/O | `utils_writeToFd(fd, buf, fileSz)` | Retry loop over `write()` until all bytes flushed |
| Memory | `utils_malloc(sz)` | `malloc` + `l_FATAL` on NULL |
| Memory | `utils_calloc(sz)` | `utils_malloc` + `memset` to zero |
| Memory | `utils_realloc(ptr, sz)` | `realloc` + `l_FATAL` on NULL |
| Memory | `utils_crealloc(ptr, old_sz, new_sz)` | `utils_realloc` + zero-fill new region |
| String | `utils_pseudoStrAppend(charBuf**, sz*, off*, str)` | Dynamically resizing char buffer; grows in 512-byte chunks |
| Checksum | `utils_processFileWithCsums(filePath, nCsums*)` | Parse hex CRC file, return `u4[]` array |
| Debug | `utils_hexDump(desc, addr, len)` | Hex+ASCII dump at `l_DEBUG` level |
| Debug | `utils_bin2hex(str, strLen)` | Returns heap-allocated hex string |
| Timing | `utils_startTimer(timespec*)` | `clock_gettime(CLOCK_PROCESS_CPUTIME_ID)` |
| Timing | `utils_endTimer(timespec*)` | Returns nanosecond delta |
| Path | `utils_fileBasename(path)` | `strrchr('/')` + `strdup`; returns heap string |
| Path | `utils_isValidDir(path)` | `stat` + `S_ISDIR` check |
| Alignment | `utils_roundDown(x, n)` | Align down to power-of-two boundary |
| Alignment | `utils_roundUp(x, n)` | Align up to power-of-two boundary |
| Alignment | `utils_allignUp(x, n)` | Alias for `utils_roundUp` |

**File input resolution flow:**

```mermaid
flowchart TD
    A["utils_init(pFiles)"]
    B["stat(pFiles->inputFile)"]
    C{"S_ISDIR?"}
    D["utils_readdir (recursive)\nappend regular files to pFiles->files[]"]
    E{"S_ISREG?"}
    F["pFiles->files[0] = inputFile\npFiles->fileCnt = 1"]
    G["error: not file or dir"]

    A --> B --> C
    C -- yes --> D
    C -- no --> E
    E -- yes --> F
    E -- no --> G
```

**Memory allocation contract:** All `utils_malloc`, `utils_calloc`, `utils_realloc`, and `utils_crealloc` functions treat a NULL return as fatal and call `LOGMSG(l_FATAL, ...)`, which invokes `exitWrapper`. Callers never need to NULL-check these return values.

For complete documentation, see [Utility Functions](#5.2).

Sources: [src/utils.c:29-403]()

---

## Output Writer (`out_writer.c`)

The output writer provides two file-writing functions and a shared filename formatter. It sits between the processing backends and the filesystem.

**Output filename construction** (`outWriter_formatName`):

```mermaid
flowchart LR
    A["rootPath (outputDir or NULL)"]
    B["fName (input vdex path)"]
    C["dexIdx (0-based)"]
    D["suffix (\"dex\" or \"cdex\")"]
    E["outWriter_formatName(outBuf, outBufLen, ...)"]
    F{"dexIdx == 0?"}
    G["\"&lt;base&gt;_classes.&lt;suffix&gt;\""]
    H["\"&lt;base&gt;_classes&lt;N+1&gt;.&lt;suffix&gt;\""]
    I{"rootPath == NULL?"}
    J["same dir as input"]
    K["rootPath + utils_fileBasename(formattedName)"]

    A & B & C & D --> E --> F
    F -- yes --> G --> I
    F -- no --> H --> I
    I -- yes --> J
    I -- no --> K
```

**`outWriter_DexFile`** calls `dex_checkType(buf)` to decide between a `.dex` or `.cdex` suffix, then opens the file with `O_CREAT | O_RDWR` (and `O_EXCL` unless `fileOverride` is set) and calls `utils_writeToFd`.

**`outWriter_VdexFile`** always appends `_updated.vdex` to the base name and writes the modified Vdex buffer. This is the path used by the `--new-crc` mode.

| Function | Output Pattern | Used By |
|---|---|---|
| `outWriter_DexFile` | `<base>_classes[N].dex` or `.cdex` | `vdex_backend_NNN.c` process loop |
| `outWriter_VdexFile` | `<base>_updated.vdex` | `vdexApi_updateChecksums` via `main` |

For complete documentation, see [Output Writer](#5.3).

Sources: [src/out_writer.c:28-121]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/log.c](src/log.c)
- [src/log.h](src/log.h)

</details>



This page documents the logging subsystem implemented in [src/log.c]() and [src/log.h](). It covers the log level enumeration, the core `log_msg` function, the public macro API, the disassembler output channel (`log_dis`), the raw output function (`log_raw`), and the lifecycle functions for configuring and shutting down the logger.

The logging system is a dependency of virtually every other module in the codebase. For how the disassembler uses `log_dis` and `log_setDisStatus`, see the Integrated Disassembler section ([3.3](#3.3)). For how `CHECK` macros interact with logging, see Common Types and Definitions ([2.1](#2.1)).

---

## Log Levels

The log level type is defined in [src/log.h:28]():

```c
typedef enum { l_FATAL = 0, l_ERROR, l_WARN, l_INFO, l_DEBUG, l_MAX_LEVEL } log_level_t;
```

| Enum Value | Numeric | Meaning |
|---|---|---|
| `l_FATAL` | 0 | Unrecoverable error; calls `exitWrapper(EXIT_FAILURE)` after printing |
| `l_ERROR` | 1 | Recoverable error condition |
| `l_WARN` | 2 | Warning; processing continues |
| `l_INFO` | 3 | Informational message (default minimum level) |
| `l_DEBUG` | 4 | Verbose debug output; enabled with `--debug` CLI flag |
| `l_MAX_LEVEL` | 5 | Sentinel; not used directly |

The default minimum level is `l_INFO`, set during module initialization. Any message with a level value **greater than** `log_minLevel` is silently discarded ([src/log.c:93]()).

---

## Module State

The logging module maintains five file-static variables:

| Variable | Type | Purpose |
|---|---|---|
| `log_minLevel` | `unsigned int` | Minimum level threshold; messages below are dropped |
| `log_isTTY` | `bool` | Whether `stdout` is a TTY; controls ANSI color emission |
| `inside_line` | `bool` | Tracks whether a partial line (no trailing `\n`) is in progress |
| `dis_enabled` | `bool` | Gates `log_dis` output; toggled by backends before/after disassembly |
| `log_fd` | `int` | File descriptor for standard log output (defaults to `STDOUT_FILENO`) |
| `log_disOut` | `FILE *` | Output stream for disassembler output (defaults to `stdout`) |

These are initialized by `log_init`, which runs automatically as a GCC constructor attribute ([src/log.c:38-43]()).

---

## Initialization and Teardown

**Diagram: Log module lifecycle**

```mermaid
sequenceDiagram
    participant "Binary startup" as startup
    participant "log_init()" as init
    participant "main()" as main
    participant "log_initLogFile()" as initFile
    participant "log_closeLogFile()" as closeFile

    startup->>init: "constructor attribute: runs before main()"
    init->>init: "log_minLevel = l_INFO"
    init->>init: "log_fd = STDOUT_FILENO"
    init->>init: "log_isTTY = isatty(log_fd)"
    init->>init: "log_disOut = stdout"

    main->>initFile: "log_initLogFile(runArgs.logFile)"
    initFile->>initFile: "fopen(logFile, ab+) → log_disOut"
    main->>main: "...processing..."
    main->>closeFile: "log_closeLogFile()"
    closeFile->>closeFile: "fflush + fclose log_disOut (if not stdout)"
```

Sources: [src/log.c:38-68]()

`log_initLogFile` opens the log file in append-binary mode (`ab+`). If the path is `NULL`, it returns `true` immediately, leaving `log_disOut` pointed at `stdout`. On failure to open, it falls back to `stdout` and emits an error message. `log_closeLogFile` flushes and closes only if `log_disOut != stdout` to avoid closing the standard stream.

---

## `log_msg` Internals

`log_msg` is the single underlying function that all macros call. Its full signature is:

```c
void log_msg(log_level_t dl, bool perr, bool raw_print, bool is_display,
             const char *file, const char *func, int line,
             const char *fmt, ...);
```

**Diagram: `log_msg` decision flow**

```mermaid
flowchart TD
    A["log_msg called"] --> B{"dl > log_minLevel?"}
    B -- "Yes" --> Z["return (drop message)"]
    B -- "No" --> C{"dis_enabled &&\nlog_disOut == stdout?"}
    C -- "Yes" --> D["fflush(log_disOut)"]
    C -- "No" --> E
    D --> E{"is_display?"}
    E -- "Yes" --> F["curLogFd = STDOUT_FILENO"]
    E -- "No" --> G["curLogFd = log_fd"]
    F --> H{"inside_line &&\n!raw_print?"}
    G --> H
    H -- "Yes" --> I["dprintf(curLogFd, newline)"]
    H -- "No" --> J
    I --> J{"log_isTTY?"}
    J -- "Yes" --> K["emit ANSI color prefix"]
    J -- "No" --> L
    K --> L{"raw_print?"}
    L -- "Yes" --> M["update inside_line\nbased on trailing newline"]
    L -- "No" --> N{"debug mode or\nnon-TTY?"}
    N -- "Yes" --> O["emit full header:\nlevel + pid + date + file:line + func"]
    N -- "No" --> P["emit short header:\nlevel only"]
    M --> Q["vdprintf(fmt, args)"]
    O --> Q
    P --> Q
    Q --> R{"perr?"}
    R -- "Yes" --> S["append strerror(errno)"]
    R -- "No" --> T
    S --> T{"log_isTTY?"}
    T -- "Yes" --> U["emit ANSI reset"]
    T -- "No" --> V
    U --> V{"raw_print?"}
    V -- "No" --> W["dprintf newline"]
    V -- "Yes" --> X{"dl == l_FATAL?"}
    W --> X
    X -- "Yes" --> Y["exitWrapper(EXIT_FAILURE)"]
    X -- "No" --> END["return"]
```

Sources: [src/log.c:70-153]()

### Header Format

The verbosity of the log header depends on two conditions checked in `log_msg`:

| Condition | Header emitted |
|---|---|
| `log_minLevel >= l_DEBUG` OR `!log_isTTY` | Full: `[LEVEL] [PID] YYYY/MM/DD HH:MM:SS (file:line func)` |
| All other cases | Short: `[LEVEL]` |

`is_display` messages always bypass this and go directly to `STDOUT_FILENO`, regardless of whether a log file is configured.

### ANSI Color Map

Colors are emitted only when `log_isTTY` is true ([src/log.c:82-86]()):

| Level | ANSI Code | Effect |
|---|---|---|
| `l_FATAL` | `\033[1;31m` | Bold red |
| `l_ERROR` | `\033[1;35m` | Bold magenta |
| `l_WARN` | `\033[1;33m` | Bold yellow |
| `l_INFO` | `\033[1m` | Bold |
| `l_DEBUG` | `\033[0;37m` | Light gray |

The reset code `\033[0m` is written after every colored message.

### `inside_line` Tracking

The `inside_line` flag handles the case where partial lines (without a trailing newline) are written using `LOGMSG_RAW`. If a subsequent non-raw message is emitted while `inside_line` is true, a newline is prepended to avoid corrupting the output layout ([src/log.c:110-112]()). When `raw_print` is true, `inside_line` is set based on whether `fmt` ends in `\n` ([src/log.c:118-124]()).

---

## Public Macro API

All callers use the following macros defined in [src/log.h:40-47](), which inject `__FILE__`, `__FUNCTION__`, and `__LINE__` automatically:

**Diagram: Macro to `log_msg` parameter mapping**

```mermaid
graph LR
    subgraph "Macros (log.h)"
        LOGMSG["LOGMSG(ll, ...)"]
        LOGMSG_P["LOGMSG_P(ll, ...)"]
        LOGMSG_RAW["LOGMSG_RAW(ll, ...)"]
        DISPLAY["DISPLAY(ll, ...)"]
    end

    subgraph "log_msg parameters"
        perr["perr"]
        raw_print["raw_print"]
        is_display["is_display"]
    end

    LOGMSG -->|"perr=false\nraw_print=false\nis_display=false"| perr
    LOGMSG_P -->|"perr=true\nraw_print=false\nis_display=false"| perr
    LOGMSG_RAW -->|"perr=false\nraw_print=true\nis_display=false"| raw_print
    DISPLAY -->|"perr=false\nraw_print=false\nis_display=true"| is_display
```

Sources: [src/log.h:40-47]()

| Macro | `perr` | `raw_print` | `is_display` | Typical use |
|---|---|---|---|---|
| `LOGMSG(ll, ...)` | `false` | `false` | `false` | Standard structured log message |
| `LOGMSG_P(ll, ...)` | `true` | `false` | `false` | Log with appended `strerror(errno)` |
| `LOGMSG_RAW(ll, ...)` | `false` | `true` | `false` | Partial-line output without header |
| `DISPLAY(ll, ...)` | `false` | `false` | `true` | Always writes to `stdout`, bypasses log file |

---

## Disassembler Output Channel

```c
void log_dis(const char *fmt, ...);
```

`log_dis` is a dedicated output function for the integrated DEX disassembler. It writes to `log_disOut` (either `stdout` or a log file opened by `log_initLogFile`) using `vfprintf`. It is gated by `dis_enabled`; if `dis_enabled` is `false`, the function returns immediately ([src/log.c:155-161]()).

The gate is controlled by two functions:

```c
void log_setDisStatus(bool status);   // enable or disable log_dis output
bool log_getDisStatus();              // query current state
```

Processing backends call `log_setDisStatus(true)` before disassembling code items and `log_setDisStatus(false)` afterward to suppress disassembly output when the `--dis` flag is not set.

When `dis_enabled` is true and `log_disOut` is `stdout`, `log_msg` flushes `log_disOut` before writing its own output, to prevent interleaving ([src/log.c:96]()).

---

## Raw Output

```c
void log_raw(const char *fmt, ...);
```

`log_raw` writes directly to `stdout` with no level filtering, no header, and no color. It is used for fixed output formats such as the `--get-api` mode result, where the output must be machine-parseable ([src/log.c:163-168]()).

---

## Configuration Functions

| Function | Signature | Effect |
|---|---|---|
| `log_setMinLevel` | `void log_setMinLevel(log_level_t)` | Sets the minimum level; messages above this level are dropped |
| `log_setDisStatus` | `void log_setDisStatus(bool)` | Enables or disables `log_dis` output |
| `log_getDisStatus` | `bool log_getDisStatus()` | Returns current disassembler output gate state |
| `log_initLogFile` | `bool log_initLogFile(const char *)` | Opens a file for `log_disOut`; `NULL` is a no-op |
| `log_closeLogFile` | `void log_closeLogFile()` | Flushes and closes `log_disOut` if it is not `stdout` |

Sources: [src/log.c:45-68](), [src/log.h:30-34]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils.c](src/utils.c)
- [src/utils.h](src/utils.h)

</details>



This page documents `src/utils.c` and `src/utils.h`, which provide shared infrastructure used across the entire vdexExtractor codebase: directory scanning, memory-mapped file I/O, buffered writes, memory allocation wrappers, dynamic string buffers, checksum file parsing, timing, and alignment helpers.

For log output used inside these functions, see the Logging System ([5.1](#5.1)). For the output file writer that consumes the file descriptors opened here, see the Output Writer ([5.3](#5.3)). For the `infiles_t` and `u1`/`u4` types referenced throughout, see Common Types and Definitions ([2.1](#2.1)).

---

## Function Overview

| Function | Signature | Purpose |
|---|---|---|
| `utils_init` | `bool (infiles_t *)` | Populate `infiles_t` from a file path or directory |
| `utils_readdir` | `bool (infiles_t *, const char *)` | Recursive directory walker (static) |
| `utils_mapFileToRead` | `u1 *(const char *, off_t *, int *)` | `mmap` a file read-only into memory |
| `utils_writeToFd` | `bool (int, const u1 *, off_t)` | Buffered write loop to a file descriptor |
| `utils_malloc` | `void *(size_t)` | `malloc` with fatal-on-failure |
| `utils_calloc` | `void *(size_t)` | Zero-initialized allocation |
| `utils_realloc` | `void *(void *, size_t)` | `realloc` with fatal-on-failure |
| `utils_crealloc` | `void *(void *, size_t, size_t)` | `realloc` + zero-fill new region |
| `utils_pseudoStrAppend` | `void (const char **, size_t *, size_t *, const char *)` | Append to a dynamically-grown string buffer |
| `utils_processFileWithCsums` | `u4 *(const char *, int *)` | Parse a hex-per-line checksum file |
| `utils_startTimer` | `void (struct timespec *)` | Record CPU clock snapshot |
| `utils_endTimer` | `long (struct timespec *)` | Compute nanosecond delta from snapshot |
| `utils_isValidDir` | `bool (const char *)` | Check that a path is a directory |
| `utils_fileBasename` | `char *(char const *)` | Extract filename from a path |
| `utils_roundDown` | `uintptr_t (uintptr_t, uintptr_t)` | Align down to power-of-two boundary |
| `utils_roundUp` | `uintptr_t (uintptr_t, uintptr_t)` | Align up to power-of-two boundary |
| `utils_allignUp` | `uintptr_t (uintptr_t, uintptr_t)` | Alias for `utils_roundUp` |
| `utils_hexDump` | `void (char *, const u1 *, int)` | Debug hex dump via `LOGMSG_RAW` |
| `utils_bin2hex` | `char *(const unsigned char *, const size_t)` | Binary buffer to hex string |

Sources: [src/utils.h:30-53](), [src/utils.c:29-403]()

---

## Directory Scanning and Input File Population

**Diagram: Input File Resolution Flow**

```mermaid
flowchart TD
    A["utils_init(infiles_t*)"] --> B{"stat(inputFile)"}
    B -- "S_ISDIR" --> C["utils_readdir(pFiles, basePath)"]
    B -- "S_ISREG" --> D["pFiles->files[0] = inputFile\npFiles->fileCnt = 1"]
    B -- "error" --> E["LOGMSG_P l_ERROR\nreturn false"]
    C --> F{"readdir loop"}
    F -- "entry == NULL" --> G["closedir\nreturn true"]
    F -- "S_ISDIR" --> C
    F -- "S_ISREG && size > 0" --> H["realloc pFiles->files\nstrdup path\npFiles->fileCnt++"]
    H --> F
    F -- "not regular / empty" --> I["LOGMSG l_DEBUG\nskip"]
    I --> F
```

Sources: [src/utils.c:29-148]()

### `utils_init`

[src/utils.c:104-148]()

Called by `main()` before the processing loop. It expects `pFiles->inputFile` to be set. The function:

1. Allocates an initial `files` array slot.
2. Calls `stat()` on `inputFile`.
3. If the path is a directory, delegates to `utils_readdir` recursively.
4. If the path is a regular file, inserts it directly as `files[0]` with `fileCnt = 1`.
5. Returns `false` on any error, including an empty directory.

### `utils_readdir` (static)

[src/utils.c:29-100]()

Recursively walks a directory tree using `opendir`/`readdir`. For each entry:

- Skips `.` and `..`.
- Recurses into subdirectories.
- Skips non-regular files and zero-length files.
- Appends the full path to `pFiles->files` via `realloc` + `strdup`.

`EINTR` is handled in the `readdir` loop to restart on signal interruption.

---

## File I/O

### `utils_mapFileToRead`

[src/utils.c:164-186]()

Opens a file in read-only mode and maps it into process memory using `mmap`. The mapping uses `MAP_PRIVATE | PROT_READ | PROT_WRITE` so that unquickening decompilers can modify bytes in the private copy without affecting the original file.

```
u1 *buf = utils_mapFileToRead(fileName, &fileSz, &fd);
```

- Returns a pointer to the mapped buffer, or `NULL` on failure.
- Sets `*fileSz` to the file size obtained from `fstat`.
- Sets `*fd` to the open file descriptor (caller must `close` it after `munmap`).

### `utils_writeToFd`

[src/utils.c:150-162]()

Writes a byte buffer to a file descriptor in a loop, handling partial writes and `EINTR`. Used by `out_writer.c` when flushing `.dex` or `.cdex` output files.

```
bool ok = utils_writeToFd(fd, buf, fileSz);
```

Returns `false` if `write()` returns a negative value for any reason other than `EINTR`.

Sources: [src/utils.c:150-186]()

---

## Memory Allocation

All allocation wrappers treat out-of-memory as a fatal condition, logging via `LOGMSG(l_FATAL, ...)` and relying on the logging system to abort the process (see [5.1](#5.1)).

**Diagram: Allocation Wrapper Relationships**

```mermaid
graph TD
    utils_calloc["utils_calloc(sz)"] --> utils_malloc["utils_malloc(sz)\nmalloc → FATAL on NULL"]
    utils_calloc --> memset["memset(p, 0, sz)"]
    utils_crealloc["utils_crealloc(ptr, old_sz, new_sz)"] --> utils_realloc["utils_realloc(ptr, new_sz)\nrealloc → FATAL on NULL"]
    utils_crealloc --> memset2["memset(ret + old_sz, 0,\nnew_sz - old_sz)"]
    utils_pseudoStrAppend["utils_pseudoStrAppend(...)"] --> utils_calloc
    utils_pseudoStrAppend --> utils_crealloc
```

Sources: [src/utils.c:253-283]()

| Function | Underlying call | Zero-fills new region? |
|---|---|---|
| `utils_malloc` | `malloc` | No |
| `utils_calloc` | `utils_malloc` + `memset` | Yes (entire block) |
| `utils_realloc` | `realloc` | No |
| `utils_crealloc` | `utils_realloc` + `memset` | Yes (new bytes only) |

### `utils_malloc`

[src/utils.c:253-260]()

Thin wrapper around `malloc`. Calls `LOGMSG(l_FATAL, ...)` if allocation returns `NULL`.

### `utils_calloc`

[src/utils.c:262-266]()

Calls `utils_malloc` then `memset`s the entire buffer to `'\0'`.

### `utils_realloc`

[src/utils.c:268-276]()

Wraps `realloc`. On failure, calls `LOGMSG_P(l_FATAL, ...)` and `free`s the original pointer before the fatal exit path executes.

### `utils_crealloc`

[src/utils.c:278-283]()

Calls `utils_realloc` then zeroes the newly appended region from `old_sz` to `new_sz`. Used when growing a buffer that must remain zero-padded in its extended area.

---

## Dynamic String Buffer

### `utils_pseudoStrAppend`

[src/utils.c:285-330]()

Manages a heap-allocated string buffer that grows automatically in 512-byte chunks. The caller maintains three values across calls:

| Parameter | Type | Role |
|---|---|---|
| `charBuf` | `const char **` | Pointer-to-pointer to the buffer; updated on resize |
| `charBufSz` | `size_t *` | Total allocated size in bytes (including null terminator slot) |
| `charBufOff` | `size_t *` | Current write offset (next byte to write) |
| `strToAppend` | `const char *` | String to append at offset |

**Initialization:** Pass `*charBuf = NULL` and `*charBufSz = 0` on the first call; the function allocates the initial 512-byte block via `utils_calloc`.

**Resize logic:** If the appended string would exceed `*charBufSz - 1` bytes, the buffer is grown by at least one additional 512-byte chunk via `utils_crealloc`. This ensures the final byte is always available for null termination.

**Usage pattern** (from `vdex_backend` and dep-dump code):
```c
const char *buf = NULL;
size_t bufSz = 0, bufOff = 0;
utils_pseudoStrAppend(&buf, &bufSz, &bufOff, "some text");
utils_pseudoStrAppend(&buf, &bufSz, &bufOff, " more text");
// buf now contains "some text more text\0"
```

A buffer size of exactly 1 is treated as a fatal error (it would leave no room for content alongside the null terminator).

Sources: [src/utils.c:285-330]()

---

## Checksum File Parsing

### `utils_processFileWithCsums`

[src/utils.c:343-376]()

Reads a text file where each line contains a single hexadecimal checksum value. Returns a heap-allocated array of `u4` values and sets `*nCsums` to the count. Used by the `--new-crc` mode in `main()` to load per-DEX CRC values produced by `scripts/update-vdex-location-checksums.sh` (see [6.2](#6.2)).

- Opens the file in binary mode with `fopen`.
- Reads lines with `getline`, converting each via `strtoull(..., 16)`.
- Grows the output array with `utils_realloc` on each iteration.
- Returns `NULL` on `fopen` failure.

---

## Timing

### `utils_startTimer` / `utils_endTimer`

[src/utils.c:332-341]()

Thin wrappers around `clock_gettime(CLOCK_PROCESS_CPUTIME_ID, ...)`.

- `utils_startTimer(struct timespec *pTimeSpec)` — records the current CPU time into `*pTimeSpec`.
- `utils_endTimer(struct timespec *pTimeSpec)` — returns the nanosecond delta between now and the stored snapshot (`tv_nsec` difference only; does not account for `tv_sec` overflow, so suitable for short intervals only).

---

## Path and Directory Helpers

### `utils_fileBasename`

[src/utils.c:378-385]()

Returns a `strdup`'d copy of the filename component of `path` by searching for the last `/`. If no `/` is found, duplicates the entire string. The caller is responsible for `free`ing the result.

### `utils_isValidDir`

[src/utils.c:387-394]()

Calls `stat()` on `path` and returns `true` if `S_ISDIR(buf.st_mode)`. Logs via `LOGMSG(l_ERROR, ...)` on `stat` failure.

---

## Alignment Helpers

[src/utils.c:396-403]()

All three functions require that `n` is a power of two, enforced by `CHECK(isPowerOfTwo(n))` ([src/utils.c:102](), [src/utils.c:397]()). Violating this triggers the `CHECK` abort path.

| Function | Formula | Description |
|---|---|---|
| `utils_roundDown(x, n)` | `x & -n` | Largest multiple of `n` ≤ `x` |
| `utils_roundUp(x, n)` | `roundDown(x + n - 1, n)` | Smallest multiple of `n` ≥ `x` |
| `utils_allignUp(x, n)` | delegates to `utils_roundUp` | Alias (note the intentional typo in the name) |

These are used in the Compact DEX reconstruction path inside `vdex_backend_019.c` when computing aligned section boundaries.

---

## Debug Utilities

### `utils_hexDump`

[src/utils.c:188-236]()

Dumps a byte buffer to the log at `l_DEBUG` level using `LOGMSG_RAW`. Output format is classic hex + ASCII side-by-side, 16 bytes per line with a 4-digit offset prefix. Only active when the log level is set to debug.

### `utils_bin2hex`

[src/utils.c:238-251]()

Converts a binary byte array to a lowercase hex string using branchless arithmetic. Allocates and returns a new `char *` buffer of size `strLen * 2 + 1`; the caller must `free` it.

---

## Interaction with Other Subsystems

**Diagram: utils.c Dependency Map**

```mermaid
graph TD
    main["vdexExtractor.c\n(main)"] -- "utils_init\nutils_mapFileToRead\nutils_processFileWithCsums\nutils_startTimer / utils_endTimer" --> utils_c["utils.c"]
    out_writer["out_writer.c\noutWriter_DexFile\noutWriter_VdexFile"] -- "utils_writeToFd\nutils_fileBasename\nutils_isValidDir" --> utils_c
    backends["vdex_backend_NNN.c"] -- "utils_malloc\nutils_calloc\nutils_realloc\nutils_crealloc\nutils_pseudoStrAppend\nutils_roundUp / utils_allignUp" --> utils_c
    vdex_parsers["vdex_NNN.c"] -- "utils_malloc\nutils_realloc" --> utils_c
    dex_c["dex.c"] -- "utils_malloc\nutils_calloc\nutils_pseudoStrAppend\nutils_hexDump\nutils_bin2hex" --> utils_c
    log_c["log.c"] -- "LOGMSG / LOGMSG_P / LOGMSG_RAW\n(used internally)" --> utils_c
    utils_c --> common_h["common.h\n(u1, u4, infiles_t)"]
```

Sources: [src/utils.h:30-53](), [src/utils.c:1-403]()

---

# Page: Output Writer

# Output Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/out_writer.c](src/out_writer.c)
- [src/utils.c](src/utils.c)

</details>



This page documents `src/out_writer.c` and its header `src/out_writer.h`, which are responsible for constructing output file paths and writing extracted DEX, CDEX, and modified Vdex data to disk. This module is the final step in the extraction pipeline; it does not parse or transform data. For file I/O primitives such as `utils_writeToFd` and `utils_fileBasename`, see [Utility Functions](#5.2). For the DEX type-detection function `dex_checkType` that determines file extension selection, see [DEX Parsing API](#3.1).

---

## Role in the Pipeline

The output writer sits at the tail end of the Vdex processing pipeline. After a backend has decompiled quickened opcodes, repaired the CRC, and (optionally) reconstructed Compact DEX shared data, it hands the final byte buffer to `outWriter_DexFile`. The `--new-crc` mode uses `outWriter_VdexFile` to persist a patched Vdex back to disk.

**Diagram: Output Writer's Position in the Processing Pipeline**

```mermaid
flowchart LR
    backend["vdex_backend_NNN.c\n(process)"]
    crc["dex_repairDexCRC"]
    outDex["outWriter_DexFile"]
    outVdex["outWriter_VdexFile"]
    disk1[".dex / .cdex file"]
    disk2["_updated.vdex file"]

    backend --> crc --> outDex --> disk1
    main["vdexExtractor.c\n(--new-crc mode)"] --> outVdex --> disk2
```

Sources: [src/out_writer.c:58-88](), [src/out_writer.c:90-121]()

---

## Functions

There are three public functions in this module.

| Function | Signature summary | Purpose |
|---|---|---|
| `outWriter_formatName` | `(outBuf, outBufLen, rootPath, fName, classId, suffix)` | Construct an output filename from input path components |
| `outWriter_DexFile` | `(pRunArgs, VdexFileName, dexIdx, buf, bufSize)` | Write an extracted DEX or CDEX buffer to a file |
| `outWriter_VdexFile` | `(pRunArgs, VdexFileName, buf, bufSz)` | Write a modified Vdex buffer to a `_updated.vdex` file |

---

## `outWriter_formatName`

[src/out_writer.c:28-56]()

This function constructs the output filename for an extracted DEX file. It does not open or write any file.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `outBuf` | `char *` | Destination buffer for the constructed path |
| `outBufLen` | `size_t` | Size of `outBuf` |
| `rootPath` | `const char *` | Output directory, or `NULL` to use input file's directory |
| `fName` | `const char *` | Input Vdex filename (may include directory and extension) |
| `classId` | `size_t` | Zero-based index of this DEX file within the Vdex |
| `suffix` | `const char *` | File extension, either `"dex"` or `"cdex"` |

**Naming logic:**

1. The `.vdex` (or any other) extension is stripped from `fName` by finding the last `.` character.
2. A formatted name is assembled:
   - If `classId == 0`: `<basename>_classes.<suffix>`
   - If `classId > 0`: `<basename>_classes<classId+1>.<suffix>`
3. If `rootPath` is `NULL`, the path prefix from `fName` is preserved as-is in the output.
4. If `rootPath` is provided, `utils_fileBasename` strips the directory component, and the result is placed under `rootPath`.

**Diagram: `outWriter_formatName` Filename Construction**

```mermaid
flowchart TD
    input["fName = \"/data/app/base.vdex\"\nclassId = 0\nsuffix = \"dex\""]
    strip["Strip extension:\nfNameLen = len(\"base\") portion"]
    format0{"classId == 0?"}
    fmt_a["formattedName =\n\"base_classes.dex\""]
    fmt_b["formattedName =\n\"base_classesN.dex\"\n(N = classId + 1)"]
    rootNull{"rootPath == NULL?"}
    outA["outBuf = formattedName\n(preserves original dir)"]
    outB["outBuf = rootPath + '/' + basename(formattedName)"]

    input --> strip --> format0
    format0 -- "Yes" --> fmt_a
    format0 -- "No" --> fmt_b
    fmt_a --> rootNull
    fmt_b --> rootNull
    rootNull -- "Yes" --> outA
    rootNull -- "No" --> outB
```

Sources: [src/out_writer.c:28-56]()

---

## `outWriter_DexFile`

[src/out_writer.c:58-88]()

This function writes a single extracted DEX or CDEX buffer to disk. It is called from each per-version backend's processing loop, once per embedded DEX file in the Vdex.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `pRunArgs` | `const runArgs_t *` | Global run configuration (provides `outputDir` and `fileOverride`) |
| `VdexFileName` | `const char *` | Input Vdex file path |
| `dexIdx` | `size_t` | Zero-based index of this DEX within the Vdex |
| `buf` | `const u1 *` | Pointer to the DEX/CDEX data to write |
| `bufSize` | `size_t` | Number of bytes to write |

**Behavior:**

1. Calls `outWriter_formatName` to build the output path, using `pRunArgs->outputDir` and `dexIdx`.
2. Calls `dex_checkType(buf)` to determine the extension:
   - `kNormalDex` → `"dex"`
   - Otherwise → `"cdex"`
3. Opens the output file with `O_CREAT | O_RDWR`. If `pRunArgs->fileOverride` is `false`, `O_EXCL` is added, preventing overwrite of an existing file.
4. Writes the buffer to the file descriptor using `utils_writeToFd`.
5. Returns `true` on success, `false` on any I/O error (file open failure or write failure).

**File open flags:**

| `fileOverride` | Flags used |
|---|---|
| `false` | `O_CREAT \| O_RDWR \| O_EXCL` |
| `true` | `O_CREAT \| O_RDWR` |

File permissions are always `0644`.

---

## `outWriter_VdexFile`

[src/out_writer.c:90-121]()

This function writes a modified Vdex buffer (e.g., after checksum patching via `--new-crc`) back to disk. The output always carries the `_updated.vdex` suffix and is never protected with `O_EXCL` — it always truncates and overwrites.

**Parameters:**

| Parameter | Type | Description |
|---|---|---|
| `pRunArgs` | `const runArgs_t *` | Global run configuration (provides `outputDir`) |
| `VdexFileName` | `const char *` | Input Vdex file path |
| `buf` | `u1 *` | Pointer to the modified Vdex data |
| `bufSz` | `off_t` | Number of bytes to write |

**Naming logic:**

- Extension is stripped from `VdexFileName`.
- If `outputDir` is `NULL`: output is `<original_path_without_ext>_updated.vdex`.
- If `outputDir` is set: output is `<outputDir>/<basename_without_ext>_updated.vdex`, using `utils_fileBasename` to strip directory components.

**Example:**

| Input path | `outputDir` | Output path |
|---|---|---|
| `/data/app/base.vdex` | `NULL` | `/data/app/base_updated.vdex` |
| `/data/app/base.vdex` | `/tmp/out` | `/tmp/out/base_updated.vdex` |

Sources: [src/out_writer.c:90-121]()

---

## Comparison: `outWriter_DexFile` vs `outWriter_VdexFile`

**Diagram: Side-by-Side Behavior**

```mermaid
flowchart TD
    subgraph "outWriter_DexFile"
        D1["outWriter_formatName\n(rootPath, fName, dexIdx, ext)"]
        D2["dex_checkType(buf)\n→ 'dex' or 'cdex'"]
        D3{"fileOverride?"}
        D4["open: O_CREAT|O_RDWR|O_EXCL"]
        D5["open: O_CREAT|O_RDWR"]
        D6["utils_writeToFd"]
        D1 --> D2 --> D3
        D3 -- "false" --> D4 --> D6
        D3 -- "true" --> D5 --> D6
    end

    subgraph "outWriter_VdexFile"
        V1["Strip ext + append\n'_updated.vdex'"]
        V2{"outputDir set?"}
        V3["Path = outputDir + '/' + basename"]
        V4["Path = original_dir + '_updated.vdex'"]
        V5["open: O_CREAT|O_RDWR\n(always overwrites)"]
        V6["utils_writeToFd"]
        V1 --> V2
        V2 -- "yes" --> V3 --> V5 --> V6
        V2 -- "no" --> V4 --> V5 --> V6
    end
```

| Aspect | `outWriter_DexFile` | `outWriter_VdexFile` |
|---|---|---|
| Extension selection | `dex_checkType(buf)` → `.dex` or `.cdex` | Always `_updated.vdex` |
| Overwrite control | Respects `fileOverride` flag (`O_EXCL` when `false`) | Always overwrites |
| Index in name | Yes (`dexIdx` → `_classes` / `_classesN`) | No |
| Uses `outWriter_formatName` | Yes | No (inline logic) |
| Called by | Per-version backends (`vdex_backend_NNN.c`) | `vdexExtractor.c` (`--new-crc` mode) |

Sources: [src/out_writer.c:58-121]()

---

## Dependencies

```mermaid
graph TD
    outwriter["out_writer.c"]
    dex["dex.c\n(dex_checkType)"]
    utils["utils.c\n(utils_writeToFd, utils_fileBasename)"]
    runargs["common.h\n(runArgs_t)"]
    backends["vdex_backend_006/010/019.c"]
    main["vdexExtractor.c"]

    backends -- "outWriter_DexFile" --> outwriter
    main -- "outWriter_VdexFile" --> outwriter
    outwriter --> dex
    outwriter --> utils
    outwriter --> runargs
```

Sources: [src/out_writer.c:23-27]()

---

# Page: Scripts and Tools

# Scripts and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/extract-apps-from-device.sh](scripts/extract-apps-from-device.sh)
- [scripts/update-vdex-location-checksums.sh](scripts/update-vdex-location-checksums.sh)
- [tools/deodex/.gitignore](tools/deodex/.gitignore)
- [tools/deodex/constants.sh](tools/deodex/constants.sh)
- [tools/deodex/run.sh](tools/deodex/run.sh)

</details>



This page describes the utility scripts and tools bundled with vdexExtractor that automate common workflows around the main binary. The scripts handle device-side acquisition, Vdex checksum repair, and bulk deodexing into standard Dex format. For documentation of the `vdexExtractor` binary itself and its CLI flags, see the [Command-Line Reference](#1.2). For the output writer that the main binary uses to produce `.dex` and `.cdex` files, see [Output Writer](#5.3).

---

## Overview

Three scripts/tools are included alongside the `vdexExtractor` binary:

| Script / Tool | Path | Primary Purpose |
|---|---|---|
| Device Extraction Script | `scripts/extract-apps-from-device.sh` | Pull ART compiler output (vdex, odex, art) and optionally APKs from a connected Android device via ADB |
| Checksum Update Script | `scripts/update-vdex-location-checksums.sh` | Patch location checksums inside a Vdex file using CRC values extracted from an APK |
| Bulk Deodex Tool | `tools/deodex/run.sh` + `tools/deodex/constants.sh` | Batch-deodex a directory of Vdex files, handling CompactDex conversion via `compact_dex_converter` |

All three scripts are designed to wrap around the `vdexExtractor` binary or produce input suitable for it. None of them reimplement extraction or decompilation logic; that remains in the main C codebase.

**Diagram: Script and Tool Dependency Overview**

```mermaid
flowchart TD
    user["User / CLI"]

    subgraph scripts_group ["scripts/"]
        extract_sh["extract-apps-from-device.sh"]
        update_crc_sh["update-vdex-location-checksums.sh"]
    end

    subgraph tools_group ["tools/deodex/"]
        run_sh["run.sh"]
        consts_sh["constants.sh"]
    end

    adb["adb (system tool)"]
    unzip["unzip (system tool)"]
    wget["wget (system tool)"]
    shasum["shasum (system tool)"]
    vdex_bin["bin/vdexExtractor"]
    cdex_conv["compact_dex_converter (downloaded binary)"]

    user --> extract_sh
    user --> update_crc_sh
    user --> run_sh

    extract_sh --> adb
    extract_sh -->|"produces .vdex files"| vdex_bin

    update_crc_sh --> unzip
    update_crc_sh -->|"--new-crc"| vdex_bin

    run_sh --> vdex_bin
    run_sh -->|"sources"| consts_sh
    run_sh --> wget
    run_sh --> shasum
    run_sh --> cdex_conv
    consts_sh -->|"URL + SHA256 constants"| run_sh
```

Sources: [scripts/extract-apps-from-device.sh:1-50](), [scripts/update-vdex-location-checksums.sh:1-50](), [tools/deodex/run.sh:1-55](), [tools/deodex/constants.sh:1-14]()

---

## Script Descriptions

### `scripts/extract-apps-from-device.sh`

Connects to an Android device over ADB, enumerates installed packages via `pm list packages`, and downloads their ART compiler output files (`.art`, `.dex`, `.odex`, `.vdex`) to a local directory. Optionally downloads the APK archives themselves. Supported since Android API 24.

Key behaviors:
- Enumerates connected devices via `adb devices -l` and prompts for selection when multiple devices are found.
- Detects device ISA/ABI list via `getprop ro.product.cpu.abilist` to locate the correct per-ABI OAT directory.
- Uses a two-step ADB file copy (`cp` to `/data/local/tmp/` then `adb pull`) via `downloadFileOverAdb` to work around SELinux restrictions on `dalvikcache_data_file` paths.
- Skips files that return a permission denied error without aborting the full run.
- `--system-apps` flag adds `-f` (no `-3`) to `pm list packages` to include system applications.

For full details, see [Device Extraction Script](#6.1).

**Usage:**
```
scripts/extract-apps-from-device.sh [options]
  -o|--output <dir>  : Output directory (default: '.')
  -d|--device <devID>: Device serial (default: interactive selection)
  --system-apps      : Include system apps
  --apks             : Also extract APK files
  -h|--help
```

Sources: [scripts/extract-apps-from-device.sh:44-55](), [scripts/extract-apps-from-device.sh:233-262](), [scripts/extract-apps-from-device.sh:264-334]()

---

### `scripts/update-vdex-location-checksums.sh`

Repairs the location checksum section of a Vdex file by extracting CRC values from a corresponding APK and patching them in-place using the `vdexExtractor --new-crc` mode.

Key behaviors:
- Uses `unzip -vl` to list Dex entries inside the APK, then extracts the CRC column via `sed` and `cut`.
- Writes those CRC values to a temporary file and passes it to `vdexExtractor` via the `--new-crc` flag.
- Produces an `_updated.vdex` file in the specified output directory (the naming is handled by `outWriter_VdexFile` in the main binary).

For full details, see [Checksum Update Script](#6.2).

**Usage:**
```
scripts/update-vdex-location-checksums.sh [options]
  -i|--input <file> : Input Vdex file
  -a|--app <file>   : Input APK file
  -o|--output <dir> : Output directory (default: '.')
  -h|--help
```

Sources: [scripts/update-vdex-location-checksums.sh:44-54](), [scripts/update-vdex-location-checksums.sh:106-118]()

---

### `tools/deodex/run.sh`

A bulk deodexing workflow that iterates over a directory of `.vdex` files, runs `vdexExtractor` to extract Dex or CompactDex files, and—when CompactDex is detected—downloads and invokes `compact_dex_converter` to produce standard Dex output. API-level detection uses `vdexExtractor --get-api`.

Key behaviors:
- Creates two intermediate directories under the output path: `vdexExtractor_decompiled/` and `vdexExtractor_deodexed/`.
- For each `.vdex` file, runs `vdexExtractor -i <file> -o <outDec> --ignore-crc-error`.
- If `.cdex` output is found instead of `.dex`, queries the API level with `vdexExtractor --get-api` and calls `deps_prepare_env` to check or download the appropriate `compact_dex_converter` binary for the host OS (`Linux` or `Darwin`).
- `compact_dex_converter` is downloaded from URLs defined in `constants.sh`, identified by per-OS, per-API-level variable names (e.g., `L_DEPS_URL_API_28`, `D_DEPS_URL_API_28`).
- SHA-256 integrity of the downloaded `.zip` is verified against signatures in `constants.sh` (e.g., `L_DEPS_API_28_SIG`) using `shasum -a256`.
- With `--keep`, the `vdexExtractor_decompiled/` intermediate directory is preserved; otherwise it is deleted on completion.

For full details, see [Bulk Deodex Tool](#6.3).

**Usage:**
```
tools/deodex/run.sh [options]
  -i|--input <path> : Directory with Vdex files or single file
  -o|--output <dir> : Output directory (default: '.')
  -k|--keep         : Keep intermediate files
  -h|--help
```

Sources: [tools/deodex/run.sh:44-54](), [tools/deodex/run.sh:172-258](), [tools/deodex/constants.sh:1-14]()

---

## Workflow Relationships

**Diagram: Data Flow Between Scripts and the Main Binary**

```mermaid
flowchart LR
    subgraph acquire ["Acquire Phase"]
        extract_sh["extract-apps-from-device.sh\n(adb pull)"]
    end

    subgraph vdex_files ["Vdex Files on Disk"]
        vdex["*.vdex"]
    end

    subgraph patch ["Patch Phase"]
        update_crc["update-vdex-location-checksums.sh\n(unzip + --new-crc)"]
        apk["*.apk"]
        updated_vdex["*_updated.vdex"]
    end

    subgraph bulk ["Bulk Deodex Phase"]
        run_sh["tools/deodex/run.sh"]
        vdexExtractor_decompiled["vdexExtractor_decompiled/\n*.dex or *.cdex"]
        cdex_conv["compact_dex_converter"]
        vdexExtractor_deodexed["vdexExtractor_deodexed/\n*.dex"]
    end

    subgraph main_binary ["bin/vdexExtractor"]
        extract_mode["standard extraction\n(-i ... -o ...)"]
        newcrc_mode["--new-crc mode"]
        getapi_mode["--get-api mode"]
    end

    extract_sh -->|"adb pull"| vdex

    vdex --> update_crc
    apk --> update_crc
    update_crc -->|"--new-crc"| newcrc_mode
    newcrc_mode --> updated_vdex

    vdex --> run_sh
    run_sh -->|"extraction"| extract_mode
    extract_mode --> vdexExtractor_decompiled
    vdexExtractor_decompiled -->|"if .cdex found"| run_sh
    run_sh -->|"--get-api"| getapi_mode
    getapi_mode -->|"API level"| run_sh
    run_sh --> cdex_conv
    cdex_conv --> vdexExtractor_deodexed
    vdexExtractor_decompiled -->|"if .dex found (copy)"| vdexExtractor_deodexed
```

Sources: [tools/deodex/run.sh:192-249](), [scripts/update-vdex-location-checksums.sh:106-118](), [scripts/extract-apps-from-device.sh:302-334]()

---

## System Requirements

| Script | Required Tools |
|---|---|
| `extract-apps-from-device.sh` | `adb`, `mkdir`, `dirname`, `sed`, `grep` |
| `update-vdex-location-checksums.sh` | `unzip`, `mkdir`, `dirname`, `sed`, `grep` |
| `tools/deodex/run.sh` | `mkdir`, `dirname`, `wget`, `shasum`, `unzip` |

All scripts check for their dependencies at startup using a `commandExists` helper (implemented as `type "$1" &> /dev/null`) and abort with an error message if any required tool is missing.

The `tools/deodex/run.sh` script further requires:
- The compiled `bin/vdexExtractor` binary to exist at `../../bin/vdexExtractor` relative to the script's location [tools/deodex/run.sh:28]().
- Network access (via `wget`) to download `compact_dex_converter` binaries when processing CompactDex output (API-28 / API-29).

Sources: [scripts/extract-apps-from-device.sh:29-30](), [scripts/update-vdex-location-checksums.sh:30-31](), [tools/deodex/run.sh:30-31](), [tools/deodex/run.sh:56-59]()

---

## `compact_dex_converter` Dependency Management

The `tools/deodex/run.sh` script manages versioned precompiled `compact_dex_converter` binaries. These binaries are not bundled in the repository (excluded by [tools/deodex/.gitignore:1]()); they are downloaded on first use and cached locally.

**Diagram: `deps_prepare_env` Function Logic**

```mermaid
flowchart TD
    call["deps_prepare_env(api_level)"]
    check_bin{"bin/compact_dex_converter\nexists?"}
    check_sig{"needs_deps_update(api_level):\nSHA256 of deps.zip\n== constants.sh SIG?"}
    download["deps_download(api_level):\nwget URL → deps.zip\nunzip → hostTools/$HOST_OS/api-$api_level/"]
    ready["compact_dex_converter ready"]

    call --> check_bin
    check_bin -->|"no"| download
    check_bin -->|"yes"| check_sig
    check_sig -->|"outdated"| download
    check_sig -->|"current"| ready
    download --> ready
```

Download URLs and SHA-256 signatures are stored as readonly variables in `tools/deodex/constants.sh`. Variable names follow the pattern `{L|D}_DEPS_URL_API_{28|29}` for URLs and `{L|D}_DEPS_API_{28|29}_SIG` for signatures, where `L` = Linux and `D` = Darwin.

Sources: [tools/deodex/run.sh:60-115](), [tools/deodex/constants.sh:1-14]()

---

# Page: Device Extraction Script

# Device Extraction Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/extract-apps-from-device.sh](scripts/extract-apps-from-device.sh)
- [scripts/update-vdex-location-checksums.sh](scripts/update-vdex-location-checksums.sh)

</details>



This page documents `scripts/extract-apps-from-device.sh`, a Bash utility that pulls ART compiler output files (`.vdex`, `.odex`, `.art`, `.dex`) and optionally APK archives from a connected Android device over ADB. The extracted Vdex files are the primary input for the main `vdexExtractor` binary.

For documentation on how to process the extracted Vdex files after they are downloaded, see the main tool's [Command-Line Reference](#1.2) and [Architecture](#2) pages. For the related checksum patching script, see [Checksum Update Script](#6.2). For the automated deodexing workflow, see [Bulk Deodex Tool](#6.3).

---

## Prerequisites

The script requires the following tools to be present on the host `PATH`. It checks for all of them at startup and aborts if any are missing.

[scripts/extract-apps-from-device.sh:29-29]()

| Tool | Purpose |
|------|---------|
| `adb` | Android Debug Bridge — all device communication |
| `mkdir` | Output directory creation |
| `dirname` | Remote path manipulation |
| `sed` | Package list parsing |
| `grep` | Device list filtering |

Android API level 24 (Nougat) or higher is required on the target device. Older releases are rejected:

[scripts/extract-apps-from-device.sh:394-399]()

---

## Command-Line Options

[scripts/extract-apps-from-device.sh:44-55]()

| Flag | Argument | Default | Description |
|------|----------|---------|-------------|
| `-o` / `--output` | `<dir>` | `.` (current directory) | Destination for all downloaded files |
| `-d` / `--device` | `<devID>` | *(interactive)* | ADB serial of a specific device; skips interactive selection |
| `--system-apps` | — | `false` | Include system-installed packages (in addition to user apps) |
| `--apks` | — | `false` | Also download the APK archive for each package |
| `-h` / `--help` | — | — | Print usage and exit |

---

## High-Level Execution Flow

**Script execution flow**

```mermaid
flowchart TD
    A["Start"] --> B["Check SYS_TOOLS"]
    B --> C["Parse CLI arguments"]
    C --> D["processConnectedDevices()"]
    D --> E{"TARGET_DEVICE set?"}
    E -- "No" --> F["getConnectedDevices()\nadb devices -l"]
    F --> G{"Multiple devices?"}
    G -- "Yes" --> H["Interactive prompt\nread devArrOff"]
    G -- "No" --> I["Use only device"]
    H --> I
    E -- "Yes" --> J["Validate device in DEVICES_ARRAY"]
    J --> K["isDevAuthorized()"]
    I --> K
    K --> L["Create OUTPUT_DIR"]
    L --> M["getDevApi() >= 24?"]
    M -- "No" --> N["error: Unsupported API\nabort 1"]
    M -- "Yes" --> O["extractInstalledApps()"]
    O --> P["info: Extracted data stored"]
    P --> Q["abort 0"]
```

Sources: [scripts/extract-apps-from-device.sh:336-404]()

---

## Device Selection and Authorization

### `getConnectedDevices`

[scripts/extract-apps-from-device.sh:135-159]()

Starts the ADB server (`adb start-server`), then runs `adb devices -l` and parses the output into the global `DEVICES_ARRAY`. Empty lines and the header line are filtered out.

### `processConnectedDevices`

[scripts/extract-apps-from-device.sh:161-212]()

Manages target device selection:

- If `TARGET_DEVICE` is unset and multiple devices are connected, the function displays each device's serial, authorization status, and build fingerprint (`getDevFingerprint`) and prompts the user to enter a numeric index.
- If `TARGET_DEVICE` is set via `-d`, it verifies the serial exists in `DEVICES_ARRAY`.
- After selection, `isDevAuthorized` is called. An unauthorized device (one where `adb shell id` returns `device unauthorized`) causes an immediate abort.

**Device selection logic**

```mermaid
flowchart TD
    start["processConnectedDevices()"] --> check{"TARGET_DEVICE == ''?"}
    check -- "Yes" --> count{"len(DEVICES_ARRAY) > 1?"}
    count -- "Yes" --> list["Print each device:\nserial, fingerprint, AUTH status"]
    list --> prompt["userIn: Enter device choice\nread devArrOff"]
    prompt --> validate["Validate devArrOff range"]
    validate --> assign["TARGET_DEVICE = DEVICES_ARRAY[devArrOff]"]
    count -- "No" --> assign
    check -- "No" --> arraycheck["arrayHasStr TARGET_DEVICE DEVICES_ARRAY"]
    arraycheck --> assign
    assign --> authcheck["isDevAuthorized(TARGET_DEVICE)"]
    authcheck -- "Unauthorized" --> fail["error + abort 1"]
    authcheck -- "Authorized" --> done["Return"]
```

Sources: [scripts/extract-apps-from-device.sh:161-212]()

---

## ISA / ABI Detection

### `getDevSupportedISAs`

[scripts/extract-apps-from-device.sh:86-94]()

Reads `ro.product.cpu.abilist` from the device (via `getDevCpuAbiList`) and maps each ABI to an ISA string via `getFormattedISA`. Duplicate ISA strings are removed with `uniq`, and the result is a space-separated list used in the remote path construction loop.

### `getFormattedISA`

[scripts/extract-apps-from-device.sh:96-115]()

| Android ABI (`ro.product.cpu.abilist`) | ISA string used in OAT paths |
|----------------------------------------|------------------------------|
| `armeabi` | `arm` |
| `armeabi-v7a` | `arm` |
| `arm64-v8a` | `arm64` |
| `x86` | `x86` |
| `x86-64` | `x86-64` |

---

## Package Enumeration

### `extractInstalledApps`

[scripts/extract-apps-from-device.sh:264-334]()

Runs `pm list packages` on the device. The filter passed to `pm` depends on `EXTRACT_SYSTEM_APPS`:

| `EXTRACT_SYSTEM_APPS` value | `pm` flags used | Packages included |
|-----------------------------|-----------------|-------------------|
| `false` (default) | `-3 -f` | Third-party (user-installed) only |
| `true` | `-f` | All packages (user + system) |

The output is parsed line by line. Each line has the form:

```
package:/path/to/app.apk=com.example.package
```

- `packagePath` = `/path/to/app.apk`
- `packageName` = `com.example.package`

---

## File Download

### `downloadFileOverAdb`

[scripts/extract-apps-from-device.sh:233-262]()

Direct `adb pull` of files under `/data/dalvik-cache` is blocked by SELinux (`dalvikcache_data_file` context). The function works around this by:

1. `adb shell cp <remoteFile> /data/local/tmp/temp.file`
2. `adb pull /data/local/tmp/temp.file <localDst>`
3. `adb shell rm /data/local/tmp/temp.file`

If step 2 results in `Permission denied` (e.g., for protected system app files without root access), the error is swallowed and the file is silently skipped. All other errors abort the script.

### `remoteFileReadable`

[scripts/extract-apps-from-device.sh:214-231]()

Uses `adb shell "if [ -r \"$remoteFile\" ]; then echo 'yes'; else echo 'no'; fi"` to test whether a remote path is readable before attempting a download. Only readable files are passed to `downloadFileOverAdb`.

---

## Remote Path Construction and Output Layout

The script distinguishes two installation locations:

**Path construction by app location**

```mermaid
flowchart TD
    path{"appPath starts\nwith /data/app/?"}
    path -- "Yes (user app)" --> ua_root["remoteSrcRoot =\ndirname(appPath)/oat"]
    path -- "Yes (user app)" --> ua_suffix["formatedBaseSuffix = 'base'"]
    path -- "No (dalvik-cache)" --> dc_root["remoteSrcRoot =\n/data/dalvik-cache"]
    path -- "No (dalvik-cache)" --> dc_suffix["formatedBaseSuffix =\n'@'-encoded path + '@classes'"]

    ua_root --> loop
    ua_suffix --> loop
    dc_root --> loop
    dc_suffix --> loop

    loop["For each artFile in ART_FILE_FORMATS\nFor each abi in getDevSupportedISAs()"]
    loop --> remote["remoteSrc =\nremoteSrcRoot/abi/suffix.artFile"]
    remote --> readable{"remoteFileReadable?"}
    readable -- "Yes" --> download["downloadFileOverAdb()"]
    readable -- "No" --> skip["Skip"]
```

Sources: [scripts/extract-apps-from-device.sh:302-333]()

`ART_FILE_FORMATS` is defined as `("art" "dex" "vdex" "odex")`.

[scripts/extract-apps-from-device.sh:30-30]()

### Output File Naming

For a package named `com.example.app` on an `arm64` device:

| Source type | Condition | Local filename |
|-------------|-----------|---------------|
| APK | `--apks` flag set | `com.example.app.apk` |
| `.vdex` | always attempted | `com.example.app.arm64.vdex` |
| `.odex` | always attempted | `com.example.app.arm64.odex` |
| `.art` | always attempted | `com.example.app.arm64.art` |
| `.dex` (oat) | always attempted | `com.example.app.arm64.oat` |

Note: files with the `dex` extension from the `ART_FILE_FORMATS` array are saved with the `.oat` suffix locally (this reflects that on-device `.dex` files in the OAT directory are actually OAT-formatted files).

[scripts/extract-apps-from-device.sh:322-327]()

---

## Temporary Files and Cleanup

The script creates a temporary working directory at startup:

[scripts/extract-apps-from-device.sh:27-27]()

```
TMP_WORK_DIR=$(mktemp -d /tmp/vdex-extractor.XXXXXX)
```

All intermediate files (ADB log files, package list) are written here. The `abort` function removes `TMP_WORK_DIR` unconditionally before exiting. A `trap` on `SIGHUP`, `SIGINT`, and `SIGTERM` ensures cleanup on interruption:

[scripts/extract-apps-from-device.sh:336-336]()

---

## Example Usage

```
# Extract user app ART files from the default (only) connected device
$ scripts/extract-apps-from-device.sh -o /tmp/art_data

# Extract all apps (including system) and their APKs from a specific device
$ scripts/extract-apps-from-device.sh --system-apps --apks -d emulator-5554 -o /tmp/art_data

# Check available options
$ scripts/extract-apps-from-device.sh -h
```

After extraction, the `.vdex` files in the output directory can be processed directly by `vdexExtractor`:

```
$ bin/vdexExtractor -i /tmp/art_data -o /tmp/dex_output
```

---

# Page: Checksum Update Script

# Checksum Update Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/extract-apps-from-device.sh](scripts/extract-apps-from-device.sh)
- [scripts/update-vdex-location-checksums.sh](scripts/update-vdex-location-checksums.sh)

</details>



This page documents `scripts/update-vdex-location-checksums.sh`, a utility that automates the process of patching location checksums in a Vdex file to match the CRC values of `.dex` entries found in a corresponding APK archive. This is done by driving `vdexExtractor`'s `--new-crc` mode.

For general information about how `--new-crc` and other CLI modes are implemented inside the binary, see [2.2](#2.2). For information about how the updated Vdex output file is written, see [5.3](#5.3).

---

## Background: Location Checksums

Every Vdex file contains a location checksum table — one 32-bit CRC value per embedded DEX file. ART uses these values during class loading to verify that the bytecode on disk matches what was compiled. When a DEX file inside an APK is modified or replaced, the Vdex location checksums become stale and ART will reject the file.

The script solves this by:
1. Reading the CRC-32 values that `unzip` already stores per-entry in the APK's ZIP directory.
2. Writing those values to a temporary text file.
3. Handing that file to `vdexExtractor --new-crc`, which patches the Vdex checksum table in place and writes an `_updated.vdex` output.

---

## Prerequisites

The following tools must be available on `PATH`:

| Tool | Purpose |
|------|---------|
| `unzip` | List APK ZIP entries and extract per-entry CRC-32 values |
| `sed` | Normalize whitespace in `unzip` output |
| `grep` | Filter `unzip` listing to `.dex` files only |
| `mkdir` | Create output directory if missing |
| `dirname` | Locate `vdexExtractor` binary relative to the script |

The `vdexExtractor` binary must be compiled and present at `../bin/vdexExtractor` relative to the script's own directory (i.e., `bin/vdexExtractor` from the repository root).

Sources: [scripts/update-vdex-location-checksums.sh:28-31]()

---

## Usage

```
$ scripts/update-vdex-location-checksums.sh [options]
  options:
    -i|--input <file> : Input Vdex file to repair location checksum(s) within
    -a|--app <file>   : Input Apk file to extract location checksum(s) from
    -o|--output <dir> : Directory to save updated Vdex file (default is '.')
    -h|--help         : This help message
```

Both `-i` and `-a` are required. If either is missing, the script prints the usage message and exits with code 1.

Sources: [scripts/update-vdex-location-checksums.sh:44-54](), [scripts/update-vdex-location-checksums.sh:101-104]()

---

## Processing Pipeline

**Diagram: Script Execution Flow**

```mermaid
flowchart TD
    A["User CLI: -i <vdex> -a <apk> -o <dir>"]
    B["Validate required args\n(INPUT_VDEX, INPUT_BC non-empty)"]
    C["unzip -vl INPUT_BC\n(list APK ZIP entries verbosely)"]
    D["grep 'dex$'\n(filter to .dex entries only)"]
    E["sed 's/  */ /g'\n(normalize whitespace)"]
    F["cut -d ' ' -f8\n(extract CRC-32 column)"]
    G["Write to checksums.txt\nin TMP_WORK_DIR"]
    H["vdexExtractor -i INPUT_VDEX\n-o OUTPUT_DIR\n--new-crc checksums.txt"]
    I["outWriter_VdexFile\nwrites <basename>_updated.vdex"]
    J["rm -rf TMP_WORK_DIR\n(abort cleanup)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [scripts/update-vdex-location-checksums.sh:106-118]()

---

## CRC Extraction Detail

The script uses a single pipeline to extract CRC values from the APK:

```
unzip -vl "$INPUT_BC" | grep "dex$" | sed 's/  */ /g' | cut -d " " -f8 > "$checksumsFile"
```

The `unzip -vl` output format produces lines such as:

```
  Length   Method    Size  Cmpr    Date    Time   CRC-32   Name
  1234567  Defl:N   987654  20% 2023-01-01 12:00 abcd1234  classes.dex
```

The pipeline steps are:

| Step | Command | Effect |
|------|---------|--------|
| 1 | `unzip -vl "$INPUT_BC"` | Verbose listing of all ZIP entries with CRC-32 |
| 2 | `grep "dex$"` | Retains only lines where the filename ends with `dex` |
| 3 | `sed 's/  */ /g'` | Collapses consecutive spaces to a single space |
| 4 | `cut -d " " -f8` | Selects the 8th space-delimited field, which is the CRC-32 hex value |

The resulting `checksums.txt` file contains one CRC hex string per line, one per `.dex` file found in the APK, in ZIP-directory order.

> **Note:** The script contains a `TODO` comment at [scripts/update-vdex-location-checksums.sh:111]() indicating that direct CRC extraction from standalone `.dex` files (not inside an APK) is not yet implemented.

Sources: [scripts/update-vdex-location-checksums.sh:106-109]()

---

## Invocation of `vdexExtractor --new-crc`

**Diagram: Script-to-Binary Interface**

```mermaid
flowchart LR
    script["update-vdex-location-checksums.sh"]
    checksums["checksums.txt\n(TMP_WORK_DIR/checksums.txt)\none CRC hex per line"]
    bin["vdexExtractor\n(bin/vdexExtractor)"]
    api["vdexApi_updateChecksums\n(vdex_api.c)"]
    writer["outWriter_VdexFile\n(out_writer.c)"]
    output["<basename>_updated.vdex"]

    script -- "--new-crc checksums.txt" --> bin
    script -- "-i INPUT_VDEX" --> bin
    script -- "-o OUTPUT_DIR" --> bin
    checksums --> bin
    bin --> api
    api --> writer
    writer --> output
```

The script passes three arguments to the binary:

| Flag | Value |
|------|-------|
| `-i` | The input Vdex file path (`INPUT_VDEX`) |
| `-o` | The output directory (`OUTPUT_DIR`) |
| `--new-crc` | Path to the generated `checksums.txt` in `TMP_WORK_DIR` |

`vdexExtractor` reads the checksum file via `utils_processFileWithCsums` (see [5.2](#5.2)), patches each location checksum entry in the Vdex header region using `vdexApi_updateChecksums` (see [2.2](#2.2)), and writes the result via `outWriter_VdexFile` (see [5.3](#5.3)) as `<original-basename>_updated.vdex` in the specified output directory.

Sources: [scripts/update-vdex-location-checksums.sh:113-116](), [README.md:311-325]()

---

## Temporary Directory and Cleanup

The script creates a temporary working directory at startup:

```bash
readonly TMP_WORK_DIR=$(mktemp -d /tmp/vdex-extractor.XXXXXX)
```

The `checksums.txt` file is written inside this directory. The `abort` function removes it unconditionally on both normal exit and on receipt of `SIGHUP`, `SIGINT`, or `SIGTERM`.

Sources: [scripts/update-vdex-location-checksums.sh:27](), [scripts/update-vdex-location-checksums.sh:39-42](), [scripts/update-vdex-location-checksums.sh:60]()

---

## Error Handling

| Condition | Behavior |
|-----------|----------|
| Missing required system tool | Error message, `abort 1` |
| Neither `-i` nor `-a` provided | Usage printed, `abort 1` |
| `unzip` fails (not a ZIP archive) | Error message printed; script continues due to `|| {` block without explicit `abort` |
| `vdexExtractor` exits non-zero | Error message, `abort 1` |
| Signal received | `abort 1` via trap |

> **Caveat:** The `unzip` failure path at [scripts/update-vdex-location-checksums.sh:107-109]() prints an error but does not call `abort`. If the input APK is not a valid ZIP archive, `checksums.txt` will be empty and `vdexExtractor` will be invoked with an empty checksum file, which may produce unexpected results.

Sources: [scripts/update-vdex-location-checksums.sh:66-70](), [scripts/update-vdex-location-checksums.sh:101-104](), [scripts/update-vdex-location-checksums.sh:107-109](), [scripts/update-vdex-location-checksums.sh:113-116]()

---

# Page: Bulk Deodex Tool

# Bulk Deodex Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/deodex/.gitignore](tools/deodex/.gitignore)
- [tools/deodex/constants.sh](tools/deodex/constants.sh)
- [tools/deodex/run.sh](tools/deodex/run.sh)

</details>



This page documents `tools/deodex/run.sh` and its companion `tools/deodex/constants.sh`. Together they implement an end-to-end automated workflow that converts one or more `.vdex` files into plain `.dex` files, including handling the Compact Dex (`.cdex`) format introduced in Android Pie (API-28). For background on why `.cdex` files require a separate conversion step, see the Vdex File Processing page [4](#4) and the Processing Backends page [4.2](#4.2). For documentation on the `vdexExtractor` binary that `run.sh` calls, see the Command-Line Reference [1.2](#1.2).

---

## Overview

Starting from Android Pie (API-28), the ART runtime emits Compact Dex files inside `.vdex` containers. `vdexExtractor` can unquicken and extract these files, but cannot by itself convert `.cdex` back to standard `.dex` because that requires a Dex IR. The `run.sh` tool fills this gap:

1. Calls `vdexExtractor` to unquicken and extract `.dex` or `.cdex` files into an intermediate directory.
2. If the output is `.cdex`, detects the API level of the input, downloads and verifies the correct precompiled `compact_dex_converter` binary, and runs it to produce `.dex` output.
3. Optionally discards the intermediate directory.

The tool processes all `.vdex` files found under an input path in a single invocation and reports the total number of successfully deodexed binaries.

Sources: [tools/deodex/run.sh:1-60](), [README.md:327-348]()

---

## File Layout

```
tools/deodex/
├── run.sh          # Main orchestration script
├── constants.sh    # Download URLs and SHA256 signatures for compact_dex_converter
├── .gitignore      # Excludes hostTools/ from version control
└── hostTools/      # Created at runtime; gitignored
    └── <OS>/
        └── api-<level>/
            ├── deps.zip
            └── bin/
                └── compact_dex_converter
```

The `hostTools/` directory is populated on first run and is excluded from the repository via [tools/deodex/.gitignore:1]().

Sources: [tools/deodex/run.sh:26-28](), [tools/deodex/.gitignore:1]()

---

## Processing Pipeline

**Diagram: `run.sh` end-to-end flow**

```mermaid
flowchart TD
    A(["Input: -i path (file or dir)"])
    B["find *.vdex files\n(INPUT_DIR)"]
    C["vdexExtractor -i file -o outDec\n--ignore-crc-error"]
    D{"*.dex found\nin outDec?"}
    E["cp outDec/* outDeodexBase/\n(already standard DEX)"]
    F{"*.cdex found\nin outDec?"}
    G["warn: skip file"]
    H["vdexExtractor --get-api -i file\n→ apiLevel"]
    I["deps_prepare_env apiLevel\n(download / verify compact_dex_converter)"]
    J["compact_dex_converter -w outDeodexBase\n cdexFiles..."]
    K["rename *.cdex → *.dex\nin outDeodexBase"]
    L{"KEEP_TMP == false?"}
    M["rm -rf vdexExtractor_decompiled"]
    N(["Output: vdexExtractor_deodexed/"])

    A --> B --> C --> D
    D -- Yes --> E --> L
    D -- No --> F
    F -- Yes --> H --> I --> J --> K --> L
    F -- No --> G --> L
    L -- Yes --> M --> N
    L -- No --> N
```

Sources: [tools/deodex/run.sh:192-257]()

---

## Command-Line Interface

`run.sh` accepts three options:

| Flag | Argument | Default | Description |
|---|---|---|---|
| `-i` / `--input` | `<path>` | *(required)* | Directory containing `.vdex` files, or a single `.vdex` file |
| `-o` / `--output` | `<dir>` | current directory | Root directory for all output |
| `-k` / `--keep` | *(none)* | `false` | Keep the intermediate `vdexExtractor_decompiled/` directory after completion |
| `-h` / `--help` | *(none)* | — | Print usage and exit |

**Example invocation:**

```
tools/deodex/run.sh -i /tmp/vdex_samples -o /tmp/deodexed_samples
```

The script requires the following host tools to be available on `PATH`: `mkdir`, `dirname`, `wget`, `shasum`, `unzip`. Missing tools cause an early fatal error [tools/deodex/run.sh:124-130]().

Sources: [tools/deodex/run.sh:44-54](), [tools/deodex/run.sh:132-156]()

---

## Output Directory Structure

The script creates two subdirectories under the `--output` path:

| Directory | Purpose |
|---|---|
| `<output>/vdexExtractor_decompiled/` | Intermediate per-Vdex subdirectories with `.dex` or `.cdex` outputs and log files |
| `<output>/vdexExtractor_deodexed/` | Final per-Vdex subdirectories with fully converted `.dex` files |

Each per-Vdex subdirectory inside `vdexExtractor_decompiled/` is named after the `.vdex` base filename and contains:

- `decompiled/` — output of `vdexExtractor`
- `dec_log.txt` — stdout/stderr of the `vdexExtractor` invocation
- `conv_log.txt` — stdout/stderr of the `compact_dex_converter` invocation (only for `.cdex` inputs)

Sources: [tools/deodex/run.sh:172-199]()

---

## API Level Detection

When the extracted output contains `.cdex` files, `run.sh` must select the correct `compact_dex_converter` binary because the binary is built per-API-level from AOSP sources.

Detection uses the `--get-api` flag of `vdexExtractor`:

```
apiLevel=$($VDEX_EXTRACTOR_BIN --get-api -i "$file" || echo "")
```

The returned string is expected to match the pattern `API-[0-9]{1,2}`. The hyphens are then replaced with underscores (`API_28`, `API_29`, etc.) to match the variable naming conventions used in `constants.sh` [tools/deodex/run.sh:221-226]().

Sources: [tools/deodex/run.sh:220-229]()

---

## Dependency Management

**Diagram: `deps_prepare_env` logic and related functions**

```mermaid
flowchart TD
    depsPrepare["deps_prepare_env(api_level)"]
    checkBin{"compact_dex_converter\nexists at\nhostTools/OS/api-level/bin/?"}
    checkSig["needs_deps_update(api_level)\nsha256(deps.zip) vs constants.sh SIG var"]
    depsDownload["deps_download(api_level)\nwget URL → deps.zip\nunzip deps.zip"]
    ready["compact_dex_converter ready"]

    depsPrepare --> checkBin
    checkBin -- "No (first run)" --> depsDownload
    checkBin -- "Yes" --> checkSig
    checkSig -- "mismatch (outdated)" --> depsDownload
    checkSig -- "match" --> ready
    depsDownload --> ready
```

### URL and Signature Constants (`constants.sh`)

The download URLs and expected SHA256 signatures for each OS/API-level combination are defined in [tools/deodex/constants.sh:1-13]() and sourced by `run.sh` at startup via `. "$CONSTS_SCRIPT"`.

Variable naming follows a strict pattern that the script resolves via indirect expansion (`${!varname}`):

| Variable pattern | Meaning |
|---|---|
| `L_DEPS_URL_API_<level>` | Linux download URL for `api-<level>` deps |
| `D_DEPS_URL_API_<level>` | Darwin (macOS) download URL for `api-<level>` deps |
| `L_DEPS_API_<level>_SIG` | SHA256 of the Linux `deps.zip` |
| `D_DEPS_API_<level>_SIG` | SHA256 of the Darwin `deps.zip` |

The OS is detected once at startup via `HOST_OS="$(uname -s)"` [tools/deodex/run.sh:31](). The value is `Linux` or `Darwin`, which determines the prefix (`L_` or `D_`) used when resolving the variable name.

Currently defined constants cover API-28 (Linux + Darwin) and API-29 (Linux only). No Darwin URL for API-29 is present in `constants.sh`.

**SHA256 integrity check (`needs_deps_update`):**

`needs_deps_update` runs `shasum -a256` on the locally cached `deps.zip` and compares the result against the matching `*_SIG` variable from `constants.sh`. If they differ, `deps_download` is called to re-fetch [tools/deodex/run.sh:85-102]().

Sources: [tools/deodex/run.sh:60-115](), [tools/deodex/constants.sh:1-13]()

---

## Compact Dex Conversion

When `.cdex` files are present, the script invokes `compact_dex_converter` directly:

```
$cdexConvBin -w "$outDeodexBase" "${cdexFiles[@]}"
```

The `-w` flag specifies the output directory. All `.cdex` files found under `outDec/` are passed as positional arguments in a single call. After conversion, the output files (still named with `.cdex` extension) are renamed to `.dex` via `mv` [tools/deodex/run.sh:233-245]().

The `compact_dex_converter` binary itself is compiled from AOSP sources using `libdexlayout` (a Dex IR library), which is why it cannot be built as part of this repository. The precompiled binaries are fetched from the URLs defined in `constants.sh`.

Sources: [tools/deodex/run.sh:230-245](), [README.md:239-278]()

---

## Relationship to `vdexExtractor` Binary

**Diagram: components invoked by `run.sh`**

```mermaid
graph LR
    runSH["run.sh"]
    constSH["constants.sh\n(L_DEPS_URL_*, D_DEPS_URL_*\nL_DEPS_*_SIG, D_DEPS_*_SIG)"]
    vdexBin["bin/vdexExtractor\n(-i, -o, --ignore-crc-error)\n(--get-api)"]
    cdexConv["hostTools/OS/api-N/bin/\ncompact_dex_converter\n(-w outDir cdexFiles...)"]
    wget["wget\n(download deps.zip)"]
    shasum["shasum -a256\n(verify deps.zip)"]

    runSH -- "sources" --> constSH
    runSH -- "extraction + API detection" --> vdexBin
    runSH -- "cdex→dex conversion" --> cdexConv
    runSH -- "download deps" --> wget
    runSH -- "integrity check" --> shasum
```

`run.sh` expects `vdexExtractor` at the fixed path `../../bin/vdexExtractor` relative to the script's own directory [tools/deodex/run.sh:28](). If the binary is absent, the script exits with an error before processing any files [tools/deodex/run.sh:182-185]().

Sources: [tools/deodex/run.sh:26-29](), [tools/deodex/run.sh:182-209]()

---

## Error Handling

The script runs under `set -e` (exit on error) and `set -u` (exit on undefined variable) [tools/deodex/run.sh:22-23](). A `trap` on `SIGINT` and `SIGTERM` calls `abort 1` for clean exit [tools/deodex/run.sh:117]().

Specific failure points and their handling:

| Failure condition | Behavior |
|---|---|
| Required system tool not found | `error` message + `abort 1` before processing starts |
| `vdexExtractor` binary missing | `error` message + `abort 1` |
| `vdexExtractor` extraction fails | `error` + print `dec_log.txt` + `abort 1` |
| `--get-api` returns unexpected format | `echo` + `abort 1` |
| `deps.zip` download fails | `echo` + `abort 1` |
| `deps.zip` unzip fails | `echo` + `abort 1` |
| `compact_dex_converter` fails | `error` + print `conv_log.txt` + `abort 1` |
| No decompiled output found for a file | `warn` + skip that file (non-fatal) |

Sources: [tools/deodex/run.sh:117-240]()