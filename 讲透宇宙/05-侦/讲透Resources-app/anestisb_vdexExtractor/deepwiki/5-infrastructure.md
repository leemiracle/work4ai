<!-- source: DeepWiki mcp.deepwiki.com · repo anestisb/vdexExtractor · page 5 Infrastructure · fetched 2026-11-16 -->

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

