<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [cmake/FindFUSE.cmake](cmake/FindFUSE.cmake)
- [include/dislocker/dislocker.h](include/dislocker/dislocker.h)
- [include/dislocker/encryption/decrypt.h](include/dislocker/encryption/decrypt.h)
- [include/dislocker/encryption/encommon.priv.h](include/dislocker/encryption/encommon.priv.h)
- [include/dislocker/encryption/encrypt.h](include/dislocker/encryption/encrypt.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/dislocker.c](src/dislocker.c)
- [src/mbed_install.sh](src/mbed_install.sh)

</details>



This page provides a high-level structural overview of the Dislocker system: its shared library, the five executables that consume it, external dependencies, and the major internal subsystems with their relationships. For detailed coverage of individual subsystems, see [Core Library](#4), [User Tools](#5), and [Build System](#6).

---

## System Overview

Dislocker is organized as a **shared library** (`libdislocker`) surrounded by a set of thin executable wrappers. All user-facing programs link against the library and call the same lifecycle API. The library itself is partitioned into four major internal subsystems: metadata parsing, key management, encryption, and sector I/O.

**Top-level component diagram**

```mermaid
graph TD
  subgraph "User-facing Binaries"
    BF["dislocker-fuse"]
    BFile["dislocker-file"]
    BMeta["dislocker-metadata"]
    BBek["dislocker-bek"]
    BFind["dislocker-find (Ruby)"]
  end

  subgraph "libdislocker"
    API["Public API\ndis_new / dis_initialize\ndislock / enlock / dis_destroy"]
    META["Metadata Subsystem\nmetadata/ datums/"]
    KEYS["Key Management\naccesses/"]
    CRYPT["Encryption\nencryption/"]
    INOUT["Sector I/O\ninouts/"]
  end

  subgraph "External Dependencies"
    FUSE["FUSE3\nlibfuse3"]
    MBEDTLS["MbedTLS 3\nlibmbedcrypto"]
    PTHREAD["pthreads\nlibpthread"]
    RUBY["Ruby (optional)\nlibruby"]
    ICONV["libiconv\nmacOS only"]
  end

  BF --> API
  BFile --> API
  BMeta --> API
  BBek --> API
  BFind --> RUBY

  API --> META
  API --> KEYS
  API --> CRYPT
  API --> INOUT

  BF --> FUSE
  CRYPT --> MBEDTLS
  INOUT --> PTHREAD
  libdislocker --> RUBY
  libdislocker --> ICONV
```

Sources: [src/CMakeLists.txt:52-66](), [src/CMakeLists.txt:118-161](), [README.md:12-32]()

---

## External Dependencies

| Dependency | Purpose | Required? | CMake find module |
|---|---|---|---|
| **MbedTLS 3** (`libmbedcrypto`) | AES-CBC, AES-XTS, SHA-256, AES-CCM primitives | Yes | `cmake/FindMbedTLS.cmake` |
| **FUSE3** (`libfuse3`) | Virtual filesystem for `dislocker-fuse` | Yes (unless `-DWITH_FUSE=OFF`) | `cmake/FindFUSE.cmake` |
| **pthreads** | Multi-threaded sector I/O | Yes | system |
| **Ruby** (`libruby`) | Optional bindings + `dislocker-find` script | No (`WITH_RUBY=AUTO`) | CMake built-in `FindRuby` |
| **libiconv** | UTF-16 password encoding on macOS | macOS only | system |

FUSE is located via `pkg_check_modules(FUSE REQUIRED fuse3)` inside `cmake/FindFUSE.cmake`. The `fuse3` package name explicitly requires FUSE API version 3; version 2 is not supported.

Sources: [src/CMakeLists.txt:118-161](), [cmake/FindFUSE.cmake:1-15](), [INSTALL.md:7-15]()

---

## Internal Subsystems

The library source tree under `src/` groups files into subsystem directories. Each subsystem corresponds to a distinct concern in the decryption pipeline.

**Subsystem-to-source mapping**

| Subsystem | Source files | Responsibility |
|---|---|---|
| Core / lifecycle | `dislocker.c`, `common.c`, `config.c` | `dis_context_t` lifecycle, configuration parsing |
| Metadata | `metadata/metadata.c`, `metadata/datums.c`, `metadata/vmk.c`, `metadata/fvek.c`, `metadata/guid.c`, `metadata/extended_info.c`, `metadata/print_metadata.c` | Parse BitLocker volume header, `bitlocker_information_t`, datum structures |
| Key management | `accesses/accesses.c`, `accesses/stretch_key.c`, `accesses/rp/recovery_password.c`, `accesses/user_pass/user_pass.c`, `accesses/bek/bekfile.c` | Obtain VMK via password/recovery key/BEK, derive FVEK |
| Encryption | `encryption/encommon.c`, `encryption/decrypt.c`, `encryption/encrypt.c`, `encryption/diffuser.c`, `encryption/crc32.c`, `encryption/aes-xts.c` | AES-CBC, AES-XTS, Elephant diffuser, per-sector cipher dispatch |
| Sector I/O | `inouts/inouts.c`, `inouts/prepare.c`, `inouts/sectors.c` | Sector-aligned read/write, multi-threaded decrypt/encrypt |
| NTFS utilities | `ntfs/clock.c`, `ntfs/encoding.c` | Character encoding (UTF-16 passwords), NTFS timestamp helpers |
| Extended stdlib | `xstd/xstdio.c`, `xstd/xstdlib.c` | Logging (`dis_printf`), safe allocators (`dis_malloc`) |

Sources: [src/CMakeLists.txt:53-66]()

---

## Public Library API

All five executables (and any external consumers) interact with `libdislocker` exclusively through the functions declared in `include/dislocker/dislocker.h`.

**Lifecycle sequence diagram**

```mermaid
sequenceDiagram
  participant C as "Caller (binary)"
  participant L as "libdislocker"
  participant V as "BitLocker Volume"

  C->>L: "dis_new()"
  note over L: "allocate _dis_ctx, disable core dumps"
  L-->>C: "dis_context_t"

  C->>L: "dis_getopts() / dis_setopt()"
  note over L: "populate cfg: volume_path, decryption_mean, flags"

  C->>L: "dis_initialize(dis_ctx)"
  L->>V: "dis_open() — O_RDWR or O_RDONLY"
  L->>L: "dis_metadata_initialize()"
  note over L: "parse volume_header_t, bitlocker_information_t"
  L->>L: "dis_get_access()"
  note over L: "derive VMK then FVEK"
  L->>L: "dis_crypt_new() + init_keys()"
  note over L: "select encrypt_fn / decrypt_fn"
  L->>L: "prepare_crypt()"
  L-->>C: "DIS_RET_SUCCESS"

  loop "Read requests"
    C->>L: "dislock(dis_ctx, buffer, offset, size)"
    L->>V: "sector-aligned read"
    L->>L: "decrypt_region()"
    L-->>C: "decrypted bytes"
  end

  loop "Write requests"
    C->>L: "enlock(dis_ctx, buffer, offset, size)"
    L->>V: "sector-aligned read-decrypt-modify-encrypt-write"
    L-->>C: "bytes written"
  end

  C->>L: "dis_destroy(dis_ctx)"
  note over L: "free VMK, FVEK, crypt ctx, metadata, close fd"
```

Sources: [include/dislocker/dislocker.h:1-104](), [src/dislocker.c:74-697]()

| Function | Signature | Description |
|---|---|---|
| `dis_new` | `dis_context_t dis_new()` | Allocate and zero-initialize `_dis_ctx`; disable core dumps |
| `dis_initialize` | `int dis_initialize(dis_context_t)` | Open volume, parse metadata, derive keys, set up crypto |
| `dislock` | `int dislock(dis_context_t, uint8_t*, off_t, size_t)` | Sector-aligned decrypt-and-copy read |
| `enlock` | `int enlock(dis_context_t, uint8_t*, off_t, size_t)` | Sector-aligned read-modify-encrypt write |
| `dis_destroy` | `int dis_destroy(dis_context_t)` | Free all resources and close volume fd |
| `get_fvevol_fd` | `int get_fvevol_fd(dis_context_t)` | Expose the raw volume file descriptor |

Sources: [include/dislocker/dislocker.h:43-103](), [src/dislocker.c:74-96](), [src/dislocker.c:99-276]()

---

## Data Flow: Encrypted Partition → Decrypted Output

The pipeline from raw on-disk bytes to usable plaintext has four stages.

**Decryption data-flow diagram**

```mermaid
flowchart LR
  subgraph "On-Disk"
    PART["BitLocker Partition\n(block device or image)"]
  end

  subgraph "Metadata Stage"
    VH["volume_header_t\n(sector 0)"]
    BI["bitlocker_information_t\n(FVE region)"]
    DATUMS["datum tree\n(VMK, FVEK, etc.)"]
  end

  subgraph "Key Stage"
    VMK["VMK\n(Volume Master Key)"]
    FVEK["FVEK\n(Full Volume Encryption Key)"]
  end

  subgraph "Crypto Stage"
    CRYPT["dis_crypt_t\n(dis_crypt_new)"]
    FN["decrypt_fn pointer\n(cbc / cbc+diffuser / xts)"]
  end

  subgraph "I/O Stage"
    DREG["decrypt_region()\ninouts/sectors.c"]
    EREG["encrypt_region()\ninouts/sectors.c"]
  end

  subgraph "Consumer"
    BUF["caller buffer\n(dislock / enlock)"]
  end

  PART -->|"dis_open()"| VH
  VH --> BI
  BI --> DATUMS
  DATUMS -->|"dis_get_access()"| VMK
  VMK -->|"get_fvek()"| FVEK
  FVEK -->|"init_keys()"| CRYPT
  CRYPT --> FN
  PART -->|"sector read"| DREG
  FN --> DREG
  DREG -->|"plaintext sectors"| BUF
  BUF -->|"modified data"| EREG
  FN --> EREG
  EREG -->|"ciphertext sectors"| PART
```

Sources: [src/dislocker.c:99-276](), [src/dislocker.c:281-430](), [src/dislocker.c:435-671]()

### Stage details

1. **Metadata stage** — `dis_metadata_initialize()` reads the `volume_header_t` at sector 0 to locate the FVE metadata regions, then parses `bitlocker_information_t` and the datum tree inside it. See [Metadata Subsystem](#4.2) and [Datum Structures](#4.2.1).

2. **Key stage** — `dis_get_access()` iterates configured access methods (clear key, user password, recovery password, BEK file) to unwrap the VMK, then calls `get_fvek()` to decrypt the FVEK from the VMK using AES-CCM. See [Key Management](#4.3) and [Access Methods](#4.3.1).

3. **Crypto stage** — `dis_crypt_new()` allocates a `_dis_crypt` struct ([include/dislocker/encryption/encommon.priv.h:52-73]()), selects either `decrypt_cbc_without_diffuser`, `decrypt_cbc_with_diffuser`, or `decrypt_xts` as the `decrypt_fn` function pointer based on the volume's `algorithm` field, and mirrors the same for `encrypt_fn`. `init_keys()` loads the FVEK bytes into the MbedTLS AES key schedule contexts. See [Encryption and I/O](#4.4).

4. **I/O stage** — `dislock()` and `enlock()` align the caller's `offset`/`size` pair to sector boundaries, then invoke `decrypt_region` or `encrypt_region` (stored as function pointers in `dis_iodata_t`). The sector functions in `inouts/sectors.c` use pthreads to parallelize work across `NB_THREAD` threads. See [Encryption and I/O](#4.4).

Sources: [src/dislocker.c:188-243](), [include/dislocker/encryption/decrypt.h:40-78](), [include/dislocker/encryption/encrypt.h:35-59](), [include/dislocker/encryption/encommon.priv.h:52-73]()

---

## Five User-Facing Executables

Each binary is a thin wrapper. All share the same `dis_new` → `dis_getopts` → `dis_initialize` → work → `dis_destroy` contract. Full documentation for each is in [User Tools](#5).

| Binary | FUSE required | Primary use |
|---|---|---|
| `dislocker-fuse` | Yes | Mount volume; expose `dislocker-file` virtual file via FUSE callbacks |
| `dislocker-file` | No | Linearly decrypt entire volume into a flat NTFS image |
| `dislocker-metadata` | No | Print volume header and metadata without decrypting content |
| `dislocker-bek` | No | Parse and print a `.bek` (BitLocker External Key) file |
| `dislocker-find` | No (Ruby) | Scan connected disks for BitLocker signatures |

`dislocker-fuse` is also installed as the plain `dislocker` symlink ([src/CMakeLists.txt:231]()). `dislocker-find` is only built and installed when Ruby headers are present ([src/CMakeLists.txt:259-277]()).

Sources: [src/CMakeLists.txt:218-277](), [INSTALL.md:117-141](), [README.md:80-103]()

---

## Optional Ruby Bindings

When compiled with Ruby headers (`-D_HAVE_RUBY`), `libdislocker` exposes a `Dislocker` Ruby module via `Init_libdislocker()` in `src/dislocker.c`. The module defines `initialize`, `dislock`, `enlock`, and `destroy` methods. The `dislocker-find` script is the only current consumer. The Ruby implementations of `dislock` and `enlock` are stubs pending full implementation ([src/dislocker.c:727-745]()).

Sources: [src/dislocker.c:711-777](), [src/CMakeLists.txt:125-141]()

---

