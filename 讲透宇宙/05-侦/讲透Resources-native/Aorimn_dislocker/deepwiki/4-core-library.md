<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · page 4 Core Library · fetched 2026-11-16 -->

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [cmake/FindFUSE.cmake](cmake/FindFUSE.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/dislocker.c](src/dislocker.c)
- [src/mbed_install.sh](src/mbed_install.sh)

</details>



This page describes the internal structure of `libdislocker`: the shared library that all five user-facing tools are built on. It covers the major source modules, the central `dis_context_t` context type, and the public API functions that manage the lifecycle of a BitLocker volume session. For installation and build instructions see [Installation](#2). For a higher-level architectural overview see [Architecture](#3). For documentation on the individual tools that consume this library see [User Tools](#5).

---

## Source Module Map

The library is assembled from the source files listed in [src/CMakeLists.txt:53-66]() and can be grouped into six functional areas:

| Group | Source files | Responsibility |
|---|---|---|
| **Core** | `dislocker.c`, `common.c`, `config.c` | Context lifecycle, configuration, shared utilities |
| **Metadata** | `metadata/metadata.c`, `metadata/datums.c`, `metadata/vmk.c`, `metadata/fvek.c`, `metadata/extended_info.c`, `metadata/guid.c`, `metadata/print_metadata.c` | BitLocker volume header and datum parsing |
| **Key access** | `accesses/accesses.c`, `accesses/stretch_key.c`, `accesses/rp/recovery_password.c`, `accesses/user_pass/user_pass.c`, `accesses/bek/bekfile.c` | VMK/FVEK retrieval for all protector types |
| **Encryption** | `encryption/encommon.c`, `encryption/decrypt.c`, `encryption/encrypt.c`, `encryption/diffuser.c`, `encryption/crc32.c`, `encryption/aes-xts.c` | Sector-level AES-CBC/XTS with optional Elephant diffuser |
| **I/O** | `inouts/inouts.c`, `inouts/prepare.c`, `inouts/sectors.c` | Raw volume I/O, sector read/write dispatch, threading |
| **Utilities** | `xstd/xstdio.c`, `xstd/xstdlib.c`, `ntfs/clock.c`, `ntfs/encoding.c` | Logging, safe allocation, NTFS encoding helpers |

Sources: [src/CMakeLists.txt:53-66]()

---

## The `dis_context_t` Structure

`dis_context_t` (a pointer to `struct _dis_ctx`, declared in `dislocker.priv.h`) is the single opaque handle passed between every library function. All state for one open BitLocker volume session lives inside it.

**Top-level fields** (as observed through usage in `src/dislocker.c`):

| Field | Type | Description |
|---|---|---|
| `cfg` | `dis_cfg_t` | Parsed configuration: volume path, flags, verbosity, offsets |
| `fve_fd` | `int` | Raw file descriptor for the volume (`-1` until opened) |
| `metadata` | `dis_metadata_t` | Parsed BitLocker metadata object |
| `io_data` | `dis_iodata_t` | Runtime I/O state: sector size, volume size, VMK, FVEK, crypt context, function pointers |
| `curr_state` | `dis_state_e` | Initialization progress tracker |

`io_data` in turn holds:

| Sub-field | Role |
|---|---|
| `volume_fd` | Mirrored from `fve_fd` for I/O functions |
| `volume_size` | Total usable volume size in bytes |
| `sector_size` | Bytes per sector from metadata |
| `vmk` | Decrypted Volume Master Key bytes |
| `fvek` | Full Volume Encryption Key bytes |
| `crypt` | `dis_crypt_t` — AES context with function-pointer dispatch |
| `decrypt_region` | Function pointer: decrypts one contiguous block |
| `encrypt_region` | Function pointer: encrypts one contiguous block |
| `volume_state` | Boolean: `TRUE` when volume state is safe for I/O |
| `metadata` | Back-pointer to metadata for virtualization queries |

Sources: [src/dislocker.c:74-96](), [src/dislocker.c:159-163](), [src/dislocker.c:227-243]()

---

## Public API

The following functions form the complete external surface of the library for C consumers. Ruby bindings (`Init_libdislocker`) wrap a subset of these when `_HAVE_RUBY` is defined.

**Module: context lifecycle** — `src/dislocker.c`

| Function | Signature summary | Purpose |
|---|---|---|
| `dis_new` | `dis_context_t dis_new()` | Allocate and zero-initialise a context; disable core dumps |
| `dis_initialize` | `int dis_initialize(dis_context_t)` | Open volume, parse metadata, retrieve keys, set up crypto |
| `dislock` | `int dislock(dis_context_t, uint8_t*, off_t, size_t)` | Sector-aligned decrypt-read |
| `enlock` | `int enlock(dis_context_t, uint8_t*, off_t, size_t)` | Sector-aligned encrypt-write |
| `dis_destroy` | `int dis_destroy(dis_context_t)` | Free all resources, close volume fd |
| `get_fvevol_fd` | `int get_fvevol_fd(dis_context_t)` | Return raw volume file descriptor |

**Global**: `int dis_errno` (declared in `src/dislocker.c`) carries low-level error codes from within the library, separate from `errno`.

Sources: [src/dislocker.c:74-704]()

---

## Initialization Flow

The diagram below maps the `dis_initialize` call sequence to the exact functions invoked in each subsystem.

**Diagram: `dis_initialize` call sequence**

```mermaid
sequenceDiagram
    participant caller as "Caller (tool)"
    participant core as "dislocker.c"
    participant meta as "metadata/metadata.c"
    participant acc as "accesses/accesses.c"
    participant enc as "encryption/encommon.c"
    participant prep as "inouts/prepare.c"

    caller->>core: "dis_new()"
    core-->>caller: "dis_context_t"

    caller->>core: "dis_initialize(dis_ctx)"
    core->>core: "dis_open(volume_path)"
    core->>meta: "dis_metadata_initialize(metadata)"
    meta-->>core: "DIS_RET_SUCCESS or error"

    alt "volume not already decrypted"
        core->>acc: "dis_get_access(dis_ctx)"
        acc-->>core: "VMK + FVEK loaded into io_data"
        core->>enc: "dis_crypt_new(sector_size, algorithm)"
        enc-->>core: "dis_crypt_t"
        core->>enc: "init_keys(dataset, fvek, crypt)"
    end

    core->>prep: "prepare_crypt(dis_ctx)"
    prep-->>core: "decrypt_region / encrypt_region set"
    core->>meta: "check_state(metadata)"
    core-->>caller: "DIS_RET_SUCCESS or error"
```

Sources: [src/dislocker.c:99-276]()

---

## `dis_new` — Context Allocation

[src/dislocker.c:74-96]()

1. Calls `dis_malloc(sizeof(struct _dis_ctx))` and zeroes the allocation.
2. Unless compiled with `__DIS_CORE_DUMPS` (debug builds only), calls `setrlimit(RLIMIT_CORE, {0,0})` to prevent sensitive key material appearing in core dumps.
3. Sets `fve_fd = -1` as the sentinel for "not yet open".
4. Returns the context or `NULL` on failure.

---

## `dis_initialize` — Volume Preparation

[src/dislocker.c:99-276]()

The sequence of operations:

1. **Logging setup** — `dis_stdio_init(verbosity, log_file)` configures output.
2. **Volume open** — `dis_open(volume_path, O_RDWR|O_LARGEFILE)`. If write access fails, retries with `O_RDONLY` and sets `DIS_FLAG_READ_ONLY` on the context flags.
3. **State advancement** — `checkupdate_dis_state(dis_ctx, DIS_STATE_AFTER_OPEN_VOLUME)`.
4. **Metadata parsing** — allocates a `dis_metadata_config_t`, creates a metadata object via `dis_metadata_new`, then calls `dis_metadata_initialize`. See [Metadata Subsystem](#4.2).
5. **Key retrieval** — if `curr_state != METADATA_STATE_DECRYPTED`, calls `dis_get_access(dis_ctx)` to obtain the VMK and FVEK. See [Key Management](#4.3).
6. **Crypto init** — `dis_crypt_new(sector_size, algorithm)` allocates the cipher context; `init_keys(dataset, fvek, crypt)` loads AES key schedules.
7. **I/O preparation** — `prepare_crypt(dis_ctx)` wires `decrypt_region` and `encrypt_region` function pointers in `io_data`.
8. **Volume state check** — unless `DIS_FLAG_DONT_CHECK_VOLUME_STATE` is set, calls `check_state(metadata)`. If the check fails, returns `DIS_RET_ERROR_VOLUME_STATE_NOT_SAFE`.

On any error, `dis_destroy(dis_ctx)` is called before returning.

---

## `dislock` — Decrypt Read

[src/dislocker.c:281-430]()

Handles the case where a read request straddles sector boundaries.

```
Sector:   |___1___|___2___|___3___|___4___|___5___|
Request:           |______________|
```

- Computes `sector_start = offset / sector_size` and `sector_count` including any partial boundary sectors.
- Allocates `size + sector_to_add * sector_size` bytes.
- Calls `io_data.decrypt_region(...)` for the complete sector range.
- Copies `size` bytes starting at `buf + (offset % sector_size)` into the caller's buffer.
- Returns number of bytes copied, or a negative `errno`-style value on error.

---

## `enlock` — Encrypt Write

[src/dislocker.c:435-671]()

The write path is more complex because it must handle the **virtualized region** (Windows 7 BitLocker boot sectors backed up elsewhere on disk):

1. If `DIS_FLAG_READ_ONLY` is set, returns `-EACCES` immediately.
2. Calls `dis_metadata_is_overwritten` to reject writes that would corrupt metadata or reserved NTFS sectors.
3. **Virtualized area redirect**: for version `V_SEVEN` volumes, writes targeting `offset < virtualized_size` are redirected to `offset + boot_sectors_backup`. If the write spans both the virtualized and non-virtualized regions, the call recurses to handle each half separately.
4. Reads and decrypts the full affected sector range via `io_data.decrypt_region`.
5. Overlays the caller's data into the decrypted buffer with `memcpy`.
6. Re-encrypts and writes via `io_data.encrypt_region`.

Returns total bytes written (sum of recursive results when a split occurred).

---

## `dis_destroy` — Cleanup

[src/dislocker.c:675-697]()

Frees resources in order:

1. `dis_free(io_data.vmk)` and `dis_free(io_data.fvek)` — zeroize key material.
2. `dis_crypt_destroy(io_data.crypt)` — tear down AES contexts.
3. `dis_metadata_destroy(metadata)`.
4. `dis_free_args(dis_ctx)` — release config strings.
5. `dis_close(io_data.volume_fd)`.
6. `dis_stdio_end()` — flush/close log.
7. `dis_free(dis_ctx)` — free the context itself.

---

## Module Dependency Map

**Diagram: `libdislocker` internal module dependencies**

```mermaid
graph TD
    dislocker_c["dislocker.c\n(dis_new / dis_initialize\ndislock / enlock / dis_destroy)"]

    config_c["config.c\n(dis_getopts / dis_setopt)"]
    meta_c["metadata/metadata.c\n(dis_metadata_initialize)"]
    datums_c["metadata/datums.c\n(datum parsing)"]
    vmk_c["metadata/vmk.c\n(VMK datum lookup)"]
    fvek_c["metadata/fvek.c\n(get_fvek)"]
    guid_c["metadata/guid.c\n(format_guid)"]
    print_meta_c["metadata/print_metadata.c\n(dis_print_volume_header)"]

    access_c["accesses/accesses.c\n(dis_get_access)"]
    stretch_c["accesses/stretch_key.c\n(stretch_key)"]
    rp_c["accesses/rp/recovery_password.c"]
    up_c["accesses/user_pass/user_pass.c"]
    bek_c["accesses/bek/bekfile.c"]

    encommon_c["encryption/encommon.c\n(dis_crypt_new / init_keys)"]
    decrypt_c["encryption/decrypt.c\n(read_decrypt_sectors)"]
    encrypt_c["encryption/encrypt.c\n(encrypt_write_sectors)"]
    diffuser_c["encryption/diffuser.c\n(Elephant diffuser)"]
    aes_xts_c["encryption/aes-xts.c"]

    prepare_c["inouts/prepare.c\n(prepare_crypt)"]
    sectors_c["inouts/sectors.c\n(sector dispatch)"]
    inouts_c["inouts/inouts.c\n(dis_open/read/write/lseek)"]

    dislocker_c --> config_c
    dislocker_c --> meta_c
    dislocker_c --> access_c
    dislocker_c --> encommon_c
    dislocker_c --> prepare_c

    meta_c --> datums_c
    meta_c --> vmk_c
    meta_c --> fvek_c
    meta_c --> guid_c
    meta_c --> print_meta_c

    access_c --> stretch_c
    access_c --> rp_c
    access_c --> up_c
    access_c --> bek_c
    access_c --> vmk_c
    access_c --> fvek_c

    encommon_c --> decrypt_c
    encommon_c --> encrypt_c
    decrypt_c --> diffuser_c
    encrypt_c --> diffuser_c
    decrypt_c --> aes_xts_c
    encrypt_c --> aes_xts_c

    prepare_c --> sectors_c
    sectors_c --> decrypt_c
    sectors_c --> encrypt_c
    sectors_c --> inouts_c
```

Sources: [src/CMakeLists.txt:53-66](), [src/dislocker.c:36-49]()

---

## Subsystem Pages

The following child pages document each major subsystem in detail:

| Page | Title | Covers |
|---|---|---|
| [4.1](#4.1) | Lifecycle and Configuration | Full `dis_context_t` lifecycle; `dis_getopts`, `dis_opt_e`, flags, `dis_setopt`/`dis_getopt` |
| [4.2](#4.2) | Metadata Subsystem | `dis_metadata_initialize`, `volume_header_t`, `bitlocker_information_t`, CRC32, VBR patching |
| [4.2.1](#4.2.1) | Datum Structures | `datum_header_safe_t`, type enumerations, all concrete datum types, GUID utilities |
| [4.3](#4.3) | Key Management | VMK/FVEK hierarchy, `dis_get_access`, `get_fvek`, file-based key loading |
| [4.3.1](#4.3.1) | Access Methods | Clear key, user password, recovery password, BEK file — implementation details |
| [4.4](#4.4) | Encryption and I/O | `dis_crypt_t`, AES-CBC/XTS/Elephant, sector threading, `dis_open`/`dis_read`/`dis_write` |

---

