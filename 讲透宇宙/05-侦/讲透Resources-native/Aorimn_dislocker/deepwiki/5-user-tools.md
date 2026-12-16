<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · page 5 User Tools · fetched 2026-11-16 -->

# User Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [src/dislocker-file.c](src/dislocker-file.c)
- [src/dislocker-fuse.c](src/dislocker-fuse.c)

</details>



This page introduces the five user-facing executables built from the Dislocker source tree. It focuses on what each binary does, the shared lifecycle contract they all follow, and where to find deeper documentation for each one.

For details on the underlying library functions these tools call (`dislock`, `enlock`, `dis_metadata_initialize`, etc.), see [Core Library](#4). For build instructions, see [Installation](#2).

---

## Overview

Dislocker provides five executables. Two are primary access tools and three are diagnostic or utility programs:

| Binary | Type | Purpose |
|---|---|---|
| `dislocker-fuse` | Primary | FUSE-based dynamic read/write access to a BitLocker volume |
| `dislocker-file` | Primary | Linear full-volume decryption into a flat NTFS image file |
| `dislocker-metadata` | Utility | Print parsed metadata from a BitLocker volume |
| `dislocker-bek` | Utility | Parse and print contents of a `.bek` (BitLocker External Key) file |
| `dislocker-find` | Utility | Ruby script that scans connected disks for BitLocker signatures |

Each binary can be built independently by passing its name as the make target:

```bash
cmake .
make dislocker-fuse
```

Sources: [INSTALL.md:118-141](), [README.md:80-102]()

---

## Shared Initialization Contract

All binaries that open a BitLocker volume (`dislocker-fuse`, `dislocker-file`, and `dislocker-metadata`) follow the same four-step lifecycle using the `libdislocker` API:

**Lifecycle diagram: shared initialization contract**

```mermaid
flowchart TD
    A["dis_new()"] --> B["dis_getopts(dis_ctx, argc, argv)"]
    B --> C["dis_initialize(dis_ctx)"]
    C --> D["tool-specific work"]
    D --> E["dis_destroy(dis_ctx)"]
```

| Step | Function | Responsibility |
|---|---|---|
| Allocate | `dis_new()` | Allocates `dis_context_t`; disables core dumps |
| Configure | `dis_getopts()` | Parses CLI flags into the context; returns index of first non-option argument |
| Initialize | `dis_initialize()` | Opens the volume, parses metadata, retrieves keys, sets up the crypto context |
| Work | tool-specific | `fuse_main`, `file_main`, metadata print, etc. |
| Teardown | `dis_destroy()` | Frees all allocated resources |

The return value of `dis_getopts()` is the `param_idx` — the index into `argv` of the first positional argument after all recognized flags. Each binary uses this index to find its own required positional argument (volume path, output file path, or mount point).

Sources: [src/dislocker-fuse.c:204-282](), [src/dislocker-file.c:167-209]()

---

## Binary Source Files and Entry Points

**Diagram: binary source files and their key symbols**

```mermaid
flowchart LR
    fuse_c["src/dislocker-fuse.c"] --> fuse_main_fn["main()"]
    fuse_c --> fs_oper["fs_oper (fuse_operations)"]
    fs_oper --> fs_getattr["fs_getattr()"]
    fs_oper --> fs_readdir["fs_readdir()"]
    fs_oper --> fs_open["fs_open()"]
    fs_oper --> fs_read["fs_read() -> dislock()"]
    fs_oper --> fs_write["fs_write() -> enlock()"]

    file_c["src/dislocker-file.c"] --> file_main_fn["main()"]
    file_c --> file_main["file_main(ntfs_file, dis_ctx)"]
    file_main --> dislock_call["dislock()"]
    file_main --> dis_write_call["dis_write()"]
```

Sources: [src/dislocker-fuse.c:57-183](), [src/dislocker-file.c:86-147]()

---

## Summary of Each Tool

### dislocker-fuse

Mounts a BitLocker volume as a FUSE filesystem. After initialization, it builds a reduced `argv` containing only the mount point and any remaining FUSE options, then calls `fuse_main()` with the `fs_oper` callback table. The filesystem presents a single virtual file named `dislocker-file` (defined as `NTFS_FILENAME` in [src/dislocker-fuse.c:39]()). Reads on that file delegate to `dislock()`; writes delegate to `enlock()`.

See [dislocker-fuse](#5.1) for full documentation.

### dislocker-file

Decrypts the entire BitLocker volume sequentially into a flat output file. The `file_main()` function reads `NB_READ_SECTOR` (16) sectors at a time via `dislock()` and writes them directly to the output file via `dis_write()`. The output path is passed as the first positional argument after all flags. The output file must not already exist; the tool aborts if it does.

See [dislocker-file](#5.2) for full documentation.

### dislocker-metadata, dislocker-bek, dislocker-find

These three smaller programs are described together. `dislocker-metadata` calls `dis_initialize()` and then prints parsed volume metadata. `dislocker-bek` uses `get_bek_dataset()` to parse a standalone `.bek` file without opening a full volume. `dislocker-find` is an optional Ruby script (available only when the library is compiled with Ruby bindings) that scans disk devices for BitLocker signatures.

See [Utility Programs](#5.3) for full documentation.

---

## Relationship to libdislocker

None of the five binaries implement decryption logic directly. All crypto, metadata parsing, and key management is provided by `libdislocker`. The binaries are thin wrappers that handle argument parsing, output routing (FUSE callbacks vs. flat file writes vs. stdout printing), and the shared `dis_new`/`dis_getopts`/`dis_initialize`/`dis_destroy` lifecycle.

**Diagram: binaries as wrappers over libdislocker**

```mermaid
flowchart TD
    subgraph "User-facing binaries"
        FUSE["dislocker-fuse\n(src/dislocker-fuse.c)"]
        FILE["dislocker-file\n(src/dislocker-file.c)"]
        META["dislocker-metadata"]
        BEK["dislocker-bek"]
        FIND["dislocker-find (Ruby)"]
    end

    subgraph "libdislocker API"
        NEW["dis_new()"]
        OPTS["dis_getopts()"]
        INIT["dis_initialize()"]
        DISLOCK["dislock()"]
        ENLOCK["enlock()"]
        DESTROY["dis_destroy()"]
        METAINIT["dis_metadata_initialize()"]
        BEK_FN["get_bek_dataset()"]
    end

    FUSE --> NEW
    FUSE --> OPTS
    FUSE --> INIT
    FUSE --> DISLOCK
    FUSE --> ENLOCK
    FUSE --> DESTROY

    FILE --> NEW
    FILE --> OPTS
    FILE --> INIT
    FILE --> DISLOCK
    FILE --> DESTROY

    META --> INIT
    META --> METAINIT

    BEK --> BEK_FN
```

Sources: [src/dislocker-fuse.c:204-284](), [src/dislocker-file.c:155-210](), [README.md:14-31]()

---

