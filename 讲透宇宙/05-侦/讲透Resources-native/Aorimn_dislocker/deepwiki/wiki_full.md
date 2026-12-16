# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [src/dislocker.bb](src/dislocker.bb)
- [src/dislocker.rb](src/dislocker.rb)

</details>



This page introduces Dislocker: what it is, what problems it solves, which encryption configurations it supports, and which tools it provides. For installation steps, see [Installation](#2). For architectural internals, see [Architecture](#3).

---

## What Is Dislocker?

Dislocker is an open-source software package, licensed under GPLv2, that provides read and write access to BitLocker-encrypted volumes on non-Windows operating systems. It is structured as a shared library (`libdislocker`) with five separate executables built on top of it.

The core library handles all BitLocker-specific work: parsing volume metadata, retrieving encryption keys using one of several key-protector methods, and performing sector-level encryption and decryption. The executables expose that functionality to users in different ways — either as a FUSE filesystem, a flat decrypted file, or inspection utilities.

Sources: [README.md:1-16](), [INSTALL.md:1-15]()

---

## Supported Platforms

Dislocker runs on Linux, macOS, and FreeBSD. It does not run on Windows.

| Platform | Notes |
|---|---|
| Linux x86 / x86_64 | Primary target |
| macOS | Requires macFUSE (via Homebrew) |
| FreeBSD | Uses `gmake` instead of `make`; device-level access supported |

Sources: [INSTALL.md:100-105](), [README.md:1-6]()

---

## Supported BitLocker Configurations

Dislocker can access volumes encrypted by Windows Vista through Windows 10.

| Windows Version | Encryption Mode | Key Size | Notes |
|---|---|---|---|
| Vista | AES-CBC | 128-bit, 256-bit | Without Elephant diffuser |
| 7 | AES-CBC | 128-bit, 256-bit | With or without Elephant diffuser |
| 8 / 8.1 | AES-CBC | 128-bit, 256-bit | With or without Elephant diffuser |
| 10 (v1511+) | AES-XTS | 128-bit, 256-bit | Added in Dislocker v0.6 |
| BitLocker-To-Go | AES-CBC / AES-XTS | 128-bit, 256-bit | USB / FAT32 partitions |

BitLocker-To-Go volumes present a dual format: they are simultaneously a valid FAT32 filesystem (containing Windows unlock executables) and a BitLocker volume. Dislocker treats the entire partition as the volume in both cases.

Sources: [README.md:6-11](), [README.md:51-67](), [CHANGELOG.md:40-43](), [src/dislocker.bb:4-11]()

---

## System Structure

The following diagram shows how the five executables relate to `libdislocker` and to the external dependencies.

**Component Relationships**

```mermaid
graph TD
    subgraph "User-Facing Binaries"
        A["dislocker-fuse"]
        B["dislocker-file"]
        C["dislocker-metadata"]
        D["dislocker-bek"]
        E["dislocker-find (Ruby script)"]
    end

    subgraph "libdislocker"
        F["Metadata Subsystem"]
        G["Key Management"]
        H["Encryption / I/O"]
        I["dis_context_t lifecycle"]
    end

    subgraph "External Dependencies"
        J["mbedTLS 3"]
        K["FUSE 3"]
        L["pthreads"]
        M["Ruby (optional)"]
    end

    A --> F
    A --> G
    A --> H
    A --> I
    B --> F
    B --> G
    B --> H
    B --> I
    C --> F
    C --> I
    D --> F
    E --> M

    H --> J
    A --> K
    H --> L
```

Sources: [README.md:12-31](), [INSTALL.md:6-16]()

---

## The Five User-Facing Tools

All five tools share a common initialization pattern: `dis_new` → `dis_getopts` → `dis_initialize` → work → `dis_destroy`. For detailed documentation on each tool, see [User Tools](#5).

| Binary | Type | Purpose |
|---|---|---|
| `dislocker-fuse` | Executable | Mounts a BitLocker volume via FUSE; exposes a virtual file named `dislocker-file` for NTFS access |
| `dislocker-file` | Executable | Decrypts an entire BitLocker volume linearly into a flat NTFS image file on disk |
| `dislocker-metadata` | Executable | Prints volume header, BitLocker information, and dataset metadata from a live volume |
| `dislocker-bek` | Executable | Parses and prints the contents of a `.bek` (BitLocker External Key) file |
| `dislocker-find` | Ruby script | Scans connected disks for BitLocker signatures; requires Ruby bindings at compile time |

### dislocker-fuse

`dislocker-fuse` dynamically decrypts sectors on demand. After the mount succeeds, a file named `dislocker-file` appears in the mount point. That file behaves like a raw NTFS partition — it can be loop-mounted separately. Writes to `dislocker-file` are encrypted and written back to the underlying BitLocker partition. See [dislocker-fuse](#5.1).

### dislocker-file

`dislocker-file` reads the entire BitLocker volume, decrypts it sector by sector, and writes a complete NTFS image to a specified output path. This requires free disk space equal to the volume size, but subsequent NTFS access is faster. Changes to the output file do not affect the original BitLocker volume. See [dislocker-file](#5.2).

### Utility Programs

`dislocker-metadata`, `dislocker-bek`, and `dislocker-find` are inspection and diagnostic tools. They do not modify any data. See [Utility Programs](#5.3).

Sources: [README.md:16-31](), [README.md:80-103](), [INSTALL.md:118-140]()

---

## Data Flow Summary

**Decryption data flow — from encrypted partition to usable NTFS**

```mermaid
flowchart LR
    P["BitLocker Partition\n(block device or image)"]
    M["dis_metadata_initialize\n(parse volume_header_t,\nbitlocker_information_t)"]
    K["dis_get_access\n(VMK retrieval,\nFVEK decryption)"]
    C["dis_crypt_t\n(AES-CBC / AES-XTS\nsector decrypt)"]
    O1["FUSE mount\n(dislocker-fuse)"]
    O2["Flat NTFS image\n(dislocker-file)"]

    P --> M
    M --> K
    K --> C
    C --> O1
    C --> O2
```

Sources: [README.md:16-31](), [CHANGELOG.md:85-95]()

---

## Version and License

| Item | Value |
|---|---|
| Current version | 0.7.3 |
| License | GNU General Public License v2 |
| Original author | Romain Coltel, Hervé Schauer Consultants |

Version numbers are set in [CMakeLists.txt:44-47](). The full license text is in [LICENSE.txt:1-340]().

Sources: [CMakeLists.txt:1-7](), [CMakeLists.txt:44-47](), [CHANGELOG.md:1-6]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [cmake/FindFUSE.cmake](cmake/FindFUSE.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/dislocker.bb](src/dislocker.bb)
- [src/dislocker.rb](src/dislocker.rb)
- [src/mbed_install.sh](src/mbed_install.sh)

</details>



This page covers building and installing Dislocker from source on Linux, macOS, and FreeBSD. It documents required packages, the standard CMake build sequence, optional build flags, and how to build individual binaries. For an explanation of what each binary does, see [User Tools](#5). For a detailed breakdown of the CMake build system internals (option variables, dependency finders, compiler flags), see [Build System](#6).

---

## Requirements

Dislocker requires the following tools and libraries before building:

| Dependency | Purpose | Minimum Version |
|---|---|---|
| `gcc` or `clang` | C compiler | — |
| `cmake` | Build system | 3.5 |
| `make` (or `gmake` on FreeBSD) | Build execution | — |
| `pkg-config` | Library discovery | — |
| FUSE 3 headers | FUSE filesystem support | 3.14 |
| mbedTLS 3 headers | AES/SHA cryptography | 3.x |
| Ruby headers | Optional — enables `dislocker-find` | — |

The FUSE dependency is located via `pkg-config` using `fuse3` as the module name ([cmake/FindFUSE.cmake:13]()). mbedTLS is located via a custom finder ([src/CMakeLists.txt:121]()).

### Package installation by platform

**Debian / Ubuntu:**
```sh
sudo apt-get install gcc cmake make libfuse3-dev libmbedtls-dev ruby-dev pkgconf
```

**Fedora:**
```sh
sudo dnf install gcc cmake make fuse-devel mbedtls3.6-devel ruby-devel rubypick
```
Alternatively, use the packaged RPM: `dnf install dislocker fuse-dislocker`

**RHEL / CentOS / Scientific Linux:**
```sh
sudo yum install gcc cmake make fuse-devel mbedtls-devel ruby-devel /usr/bin/ruby
```
Alternatively, use the EPEL RPM: `yum install dislocker fuse-dislocker`

**FreeBSD:**
```sh
pkg install cmake gmake fusefs-libs mbedtls3
```

**macOS (Homebrew):**
```sh
brew install cmake pkgconf mbedtls
brew install Caskroom/cask/macfuse
```

Sources: [INSTALL.md:1-51](), [.travis.yml:19-24]()

---

## Standard Build Sequence

Run all commands from the **repository root**, not from `src/`. Running `cmake` inside `src/` directly is explicitly rejected ([src/CMakeLists.txt:20-23]()).

```sh
cmake .
make
sudo make install
```

- `cmake .` — configures the build, detects dependencies, generates Makefiles.
- `make` — compiles `libdislocker` (shared library) and all enabled binaries.
- `sudo make install` — installs the library, binaries, and man pages to system paths.

To generate binaries without installing:
```sh
cmake .
make
```

To uninstall:
```sh
sudo make uninstall
```

The uninstall target is generated from [cmake/cmake_uninstall.cmake.in]() and registered in [CMakeLists.txt:52-58]().

Sources: [INSTALL.md:53-93](), [CMakeLists.txt:20-58]()

---

## macOS-Specific Notes

On macOS, CMake is configured to search for installed libraries before frameworks to avoid picking up system-level stubs ([src/CMakeLists.txt:26-29]()):

```cmake
set(CMAKE_FIND_FRAMEWORK Last)
```

Additionally, macOS links `libiconv` explicitly ([src/CMakeLists.txt:94]()):

```cmake
set (LIB ${LIB} iconv)
```

The `src/mbed_install.sh` script handles a special case where Homebrew has an older version of mbedTLS (2.0.0) that needs to be replaced by a patched build from source ([src/mbed_install.sh:1-18]()).

The Homebrew formula at [src/dislocker.rb]() automates the full install:
```sh
brew install src/dislocker.rb
```
This runs `cmake`, `make`, and `make install` via the formula's `install` block ([src/dislocker.rb:18-22]()).

Sources: [src/CMakeLists.txt:26-29](), [src/CMakeLists.txt:89-101](), [src/mbed_install.sh:1-18](), [src/dislocker.rb:7-23](), [INSTALL.md:58-63]()

---

## FreeBSD-Specific Notes

On FreeBSD, `/usr/local/lib` is added to the linker search path explicitly ([src/CMakeLists.txt:99]()):

```cmake
link_directories ( ${LINK_DIRECTORIES} /usr/local/lib )
```

The build sequence is identical to Linux except that `gmake` replaces `make`:

```sh
cmake .
gmake
sudo gmake install
```

Sources: [src/CMakeLists.txt:98-100](), [INSTALL.md:67-69]()

---

## Build Flow

The following diagram shows how the build process maps to the source files and outputs.

**Diagram: cmake/make build flow**

```mermaid
flowchart TD
    CMakeRoot["CMakeLists.txt\n(root)"] --> CMakeSrc["src/CMakeLists.txt"]
    CMakeRoot --> UninstallTarget["cmake_uninstall.cmake"]

    CMakeSrc --> FindMbedTLS["cmake/FindMbedTLS\n(MbedTLS REQUIRED)"]
    CMakeSrc --> FindFUSE["cmake/FindFUSE.cmake\n(fuse3 via pkg-config)"]
    CMakeSrc --> FindRuby["FindRuby\n(optional)"]

    FindMbedTLS --> libdislocker["libdislocker.so\n(SHARED library)"]
    FindFUSE --> libdislocker
    FindRuby -->|"if found"| libdislocker

    libdislocker --> BinFuse["dislocker-fuse\n(requires FUSE)"]
    libdislocker --> BinFile["dislocker-file"]
    libdislocker --> BinMeta["dislocker-metadata"]
    libdislocker --> BinBek["dislocker-bek"]
    FindRuby -->|"if found"| BinFind["dislocker-find\n(.rb script)"]

    BinFuse --> Install["make install\n(bindir, libdir, mandir)"]
    BinFile --> Install
    BinMeta --> Install
    BinBek --> Install
    BinFind --> Install
    libdislocker --> Install
```

Sources: [CMakeLists.txt:20-58](), [src/CMakeLists.txt:118-277]()

---

## Optional Build Flags

CMake variables can be passed at configure time with `-D<VAR>=<VALUE>`.

| CMake Variable | Default | Description |
|---|---|---|
| `WARN_FLAGS` | `"-Wall -Wextra"` | Compiler warning flags |
| `HARDEN_FLAGS` | `"-fstack-protector -fstrict-aliasing -D_FORTIFY_SOURCE=2 -O1"` | Security hardening flags |
| `WITH_FUSE` | `ON` | Enable FUSE support; set to `OFF` to build without it |
| `WITH_RUBY` | `AUTO` | Enable Ruby bindings: `ON`, `OFF`, or `AUTO` |
| `CFLAGS` | — | Additional C compiler flags |
| `LDFLAGS` | — | Additional linker flags |
| `LIB_INSTALL_DIR` | `lib` or `lib64` | Override the library install directory |

The `WARN_FLAGS` default intentionally omits `-Werror` in the recommended invocation. If `-Werror` causes build failures on older compilers (e.g., GCC < 4.3 or Ubuntu 10.04), override it:

```sh
cmake -D WARN_FLAGS:STRING="-Wall -Wextra" .
```

To build without FUSE (e.g., library-only use):
```sh
cmake -DWITH_FUSE=OFF .
```

To explicitly disable Ruby bindings:
```sh
cmake -DWITH_RUBY=OFF .
```

Sources: [src/CMakeLists.txt:68-115](), [src/CMakeLists.txt:125-160](), [INSTALL.md:83-93]()

---

## Building Individual Binaries

Any single binary target can be built in isolation. After running `cmake .`, pass the target name to `make`:

```sh
cmake .
make dislocker-fuse
```

Available named targets:

| Target name | Output | Notes |
|---|---|---|
| `dislocker-fuse` | `dislocker-fuse` binary | Requires `FUSE_FOUND` |
| `dislocker-file` | `dislocker-file` binary | Always available |
| `dislocker-metadata` | `dislocker-metadata` binary | Always available |
| `dislocker-bek` | `dislocker-bek` binary | Always available |
| `dislocker-find` | `dislocker-find` Ruby script | Requires `RUBY_FOUND` |

The targets are defined in [src/CMakeLists.txt:218-277](). Each binary is linked against `libdislocker` (`target_link_libraries` on lines 221, 237, 249, 255).

Sources: [src/CMakeLists.txt:218-277](), [INSTALL.md:118-141](), [README.md:98-103]()

---

## Binary and Install Path Layout

The following diagram maps CMake variables to the filesystem paths where outputs land after `make install`.

**Diagram: Install path resolution**

```mermaid
flowchart LR
    PREFIX["CMAKE_INSTALL_PREFIX\n(e.g. /usr/local)"] --> libdir["libdir\n= PREFIX/lib or lib64"]
    PREFIX --> bindir["bindir\n= PREFIX/bin"]
    PREFIX --> sharedir["sharedir\n= PREFIX/share"]
    sharedir --> mandir["mandir\n= sharedir/man"]

    libdir --> LibTarget["libdislocker.so\n(LIBRARY DESTINATION)"]
    bindir --> BinTargets["dislocker-fuse\ndislocker-file\ndislocker-metadata\ndislocker-bek\ndislocker-find"]
    mandir --> ManPages["dislocker-fuse.1.gz\ndislocker-file.1.gz\ndislocker-find.1.gz"]

    LIB_INSTALL_DIR["LIB_INSTALL_DIR\n(override)"] -->|"if set"| libdir
```

Sources: [src/CMakeLists.txt:163-200](), [src/CMakeLists.txt:206-232]()

---

# Page: Architecture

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

# Page: Core Library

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

# Page: Lifecycle and Configuration

# Lifecycle and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/config.h](include/dislocker/config.h)
- [src/config.c](src/config.c)
- [src/dislocker.c](src/dislocker.c)

</details>



This page covers the full lifecycle of the `dis_context_t` object — from allocation through I/O operations to teardown — and the configuration system that governs its behavior. It describes the functions in `src/dislocker.c` and `src/config.c`, and the `dis_opt_e`/`dis_state_e` types defined in `include/dislocker/config.h`.

For details on the metadata parsing that happens during initialization, see page [4.2](#4.2). For key retrieval (VMK/FVEK) called from `dis_initialize`, see page [4.3](#4.3). For the encryption and I/O layer that `dislock`/`enlock` delegate to, see page [4.4](#4.4). For how the user-facing tools invoke this lifecycle, see page [5](#5).

---

## Overview: The `dis_context_t` Lifecycle

Every operation in libdislocker revolves around a single opaque handle, `dis_context_t` (defined as a pointer to `struct _dis_ctx`). The expected call sequence is:

**Lifecycle diagram — function names map directly to `src/dislocker.c` and `src/config.c`**

```mermaid
flowchart TD
    A["dis_new()"] --> B["dis_getopts() or dis_setopt()"]
    B --> C["dis_initialize()"]
    C --> D{"I/O loop"}
    D --> E["dislock() — read/decrypt"]
    D --> F["enlock() — encrypt/write"]
    E --> D
    F --> D
    D --> G["dis_destroy()"]
```

Sources: [src/dislocker.c:74-697]()

---

## `dis_new` — Allocation

[src/dislocker.c:74-96]()

`dis_new()` allocates and zero-initializes a `struct _dis_ctx`. It performs two additional steps:

1. **Core dump suppression**: Unless compiled with `__DIS_CORE_DUMPS` defined, it calls `setrlimit(RLIMIT_CORE, ...)` to set both soft and hard limits to zero. This prevents secrets (passwords, key material) from appearing in core dumps. If `setrlimit` fails, `dis_new` frees the allocation and returns `NULL`.
2. **File descriptor sentinel**: Sets `dis_ctx->fve_fd = -1` to mark it as uninitialized.

If `dis_new` returns `NULL`, no further lifecycle functions should be called.

---

## Configuration

Configuration must be applied to `dis_context_t` **after** `dis_new` and **before** `dis_initialize`. There are two mechanisms: command-line parsing via `dis_getopts`, and programmatic access via `dis_setopt`/`dis_getopt`.

### `dis_getopts` — Command-line Parsing

[src/config.c:253-413]()

`dis_getopts(dis_ctx, argc, argv)` wraps `getopt_long(3)` using the `_dis_options` table defined at [src/config.c:142-160](). Each recognized flag delegates to a `dis_setopt` call.

| Short | Long | Argument | `dis_opt_e` set |
|---|---|---|---|
| `-c` | `--clearkey` | none | `DIS_OPT_USE_CLEAR_KEY` |
| `-f` | `--bekfile` | required | `DIS_OPT_USE_BEK_FILE`, `DIS_OPT_SET_BEK_FILE_PATH` |
| `-F` | `--force-block` | optional N | `DIS_OPT_FORCE_BLOCK` (1–3) |
| `-k` | `--fvek` | required | `DIS_OPT_USE_FVEK_FILE`, `DIS_OPT_SET_FVEK_FILE_PATH` |
| `-K` | `--vmk` | required | `DIS_OPT_USE_VMK_FILE`, `DIS_OPT_SET_VMK_FILE_PATH` |
| `-l` | `--logfile` | required | `DIS_OPT_LOG_FILE_PATH` |
| `-O` | `--offset` | required | `DIS_OPT_VOLUME_OFFSET` |
| `-o` | `--options` | required | Parsed via `parse_options()` |
| `-p` | `--recovery-password` | optional | `DIS_OPT_USE_RECOVERY_PASSWORD`, `DIS_OPT_SET_RECOVERY_PASSWORD` |
| `-q` | `--quiet` | none | `DIS_OPT_VERBOSITY` → `L_QUIET` |
| `-r` | `--readonly` / `--ro` | none | `DIS_OPT_READ_ONLY` |
| `-s` | `--stateok` | none | `DIS_OPT_DONT_CHECK_VOLUME_STATE` |
| `-u` | `--user-password` | optional | `DIS_OPT_USE_USER_PASSWORD`, `DIS_OPT_SET_USER_PASSWORD` |
| `-v` | `--verbosity` | none | increments `cfg->verbosity` |
| `-V` | `--volume` | required | `DIS_OPT_VOLUME_PATH` |

**Return value**: on success, returns `optind` (the index of the first unprocessed argument, i.e. remaining FUSE arguments). Returns `-1` on error.

**Side effects on sensitive strings**: After recording a password or recovery password, `dis_getopts` overwrites the `argv` slot with `'X'` characters via `hide_opt()` [src/config.c:41-52]().

**Default decryption method**: If no decryption method flag was given, `dis_getopts` defaults to `DIS_USE_CLEAR_KEY` [src/config.c:401-402]().

Sources: [src/config.c:253-413](), [src/config.c:142-160]()

---

### `dis_opt_e` — Option Enumeration

[include/dislocker/config.h:33-56]()

`dis_opt_e` names every configurable property. Options are grouped into two categories:

```mermaid
flowchart LR
    subgraph "Command-line options (dis_getopts)"
        O1["DIS_OPT_VOLUME_PATH"]
        O2["DIS_OPT_USE_CLEAR_KEY"]
        O3["DIS_OPT_USE_BEK_FILE / DIS_OPT_SET_BEK_FILE_PATH"]
        O4["DIS_OPT_USE_RECOVERY_PASSWORD / DIS_OPT_SET_RECOVERY_PASSWORD"]
        O5["DIS_OPT_USE_USER_PASSWORD / DIS_OPT_SET_USER_PASSWORD"]
        O6["DIS_OPT_USE_FVEK_FILE / DIS_OPT_SET_FVEK_FILE_PATH"]
        O7["DIS_OPT_USE_VMK_FILE / DIS_OPT_SET_VMK_FILE_PATH"]
        O8["DIS_OPT_VERBOSITY"]
        O9["DIS_OPT_LOG_FILE_PATH"]
        O10["DIS_OPT_FORCE_BLOCK"]
        O11["DIS_OPT_VOLUME_OFFSET"]
        O12["DIS_OPT_READ_ONLY"]
        O13["DIS_OPT_DONT_CHECK_VOLUME_STATE"]
    end
    subgraph "Library developer options"
        O14["DIS_OPT_INITIALIZE_STATE"]
    end
```

`DIS_OPT_INITIALIZE_STATE` accepts a `dis_state_e` value and causes `dis_initialize` to return early after reaching the named initialization stage. See the [Initialization States](#initialization-states) section below.

Sources: [include/dislocker/config.h:33-56]()

---

### `decryption_mean` — Bitmask

`dis_config_t` contains an `unsigned` field `decryption_mean`. Each `DIS_OPT_USE_*` option sets a corresponding bit. The named bit values are:

| Bit constant | Set by |
|---|---|
| `DIS_USE_CLEAR_KEY` | `-c` / `DIS_OPT_USE_CLEAR_KEY` |
| `DIS_USE_BEKFILE` | `-f` / `DIS_OPT_USE_BEK_FILE` |
| `DIS_USE_RECOVERY_PASSWORD` | `-p` / `DIS_OPT_USE_RECOVERY_PASSWORD` |
| `DIS_USE_USER_PASSWORD` | `-u` / `DIS_OPT_USE_USER_PASSWORD` |
| `DIS_USE_FVEKFILE` | `-k` / `DIS_OPT_USE_FVEK_FILE` |
| `DIS_USE_VMKFILE` | `-K` / `DIS_OPT_USE_VMK_FILE` |

Only the first matching bit is acted upon by `dis_get_access` during initialization (see page [4.3](#4.3)).

Sources: [src/config.c:520-526](), [src/config.c:554-634]()

---

### `DIS_FLAG_READ_ONLY` and `DIS_FLAG_DONT_CHECK_VOLUME_STATE`

These two flags live in `dis_config_t.flags` (a separate `unsigned` bitmask from `decryption_mean`).

| Flag | Meaning |
|---|---|
| `DIS_FLAG_READ_ONLY` | Prevents `enlock` from writing. Also set automatically when the volume can only be opened `O_RDONLY`. |
| `DIS_FLAG_DONT_CHECK_VOLUME_STATE` | Skips the `check_state()` call at the end of `dis_initialize`. Use when mounting a volume known to be in a transitional BitLocker state. |

Helper functions `dis_is_read_only(dis_ctx)` and `dis_is_volume_state_checked(dis_ctx)` provide boolean accessors for these flags [src/config.c:818-830]().

Sources: [src/config.c:674-696](), [src/dislocker.c:261-267](), [src/dislocker.c:464-468]()

---

### `dis_setopt` and `dis_getopt`

[src/config.c:537-710]() and [src/config.c:424-517]()

These are the programmatic API for manipulating any `dis_opt_e` field without parsing a command line. Both take a `dis_context_t`, a `dis_opt_e` constant, and a `void*`.

- **`dis_setopt`**: Writes the value. Strings are `strdup`'d; previous strings are `free`'d first. Passing `NULL` as `opt_value` clears/resets to default. For `DIS_FLAG_READ_ONLY` and `DIS_FLAG_DONT_CHECK_VOLUME_STATE`, the value is an `int*` interpreted as a boolean.
- **`dis_getopt`**: Reads the value into `*opt_value`. For boolean flags, returns `(void*) TRUE` or `(void*) FALSE`. For scalar types like `DIS_OPT_FORCE_BLOCK`, returns the value cast to `(void*)`.

---

## `dis_initialize` — Full Initialization Pipeline

[src/dislocker.c:99-276]()

`dis_initialize` orchestrates all steps needed to make the context ready for I/O. The diagram below maps each step to the function(s) it calls:

**`dis_initialize` internal flow**

```mermaid
flowchart TD
    A["Check cfg.volume_path"] --> B["dis_open() O_RDWR|O_LARGEFILE"]
    B -->|"fails"| C["dis_open() O_RDONLY|O_LARGEFILE"]
    C -->|"fails"| ERR1["return DIS_RET_ERROR_FILE_OPEN"]
    C -->|"success"| D["Set DIS_FLAG_READ_ONLY"]
    B -->|"success"| E["dis_ctx->io_data.volume_fd = fve_fd"]
    D --> E
    E --> F["checkupdate_dis_state(DIS_STATE_AFTER_OPEN_VOLUME)"]
    F --> G["dis_metadata_config_new() + dis_metadata_new()"]
    G --> H["dis_metadata_initialize()"]
    H -->|"error"| ERR2["dis_destroy + return error"]
    H -->|"success"| I{"curr_state == METADATA_STATE_DECRYPTED?"}
    I -->|"yes"| PREP["prepare_crypt()"]
    I -->|"no"| J["dis_get_access() — VMK + FVEK"]
    J -->|"error"| ERR3["dis_destroy + return error"]
    J -->|"success"| K["dis_crypt_new()"]
    K --> L["init_keys()"]
    L --> PREP
    PREP --> M{"DIS_FLAG_DONT_CHECK_VOLUME_STATE?"}
    M -->|"flag set"| DONE["curr_state = DIS_STATE_COMPLETE_EVERYTHING"]
    M -->|"flag not set"| N["check_state()"]
    N -->|"ok"| DONE
    N -->|"bad"| ERR4["return DIS_RET_ERROR_VOLUME_STATE_NOT_SAFE"]
```

**Key transitions:**
- `dis_metadata_initialize` is covered in page [4.2](#4.2).
- `dis_get_access` is covered in page [4.3](#4.3).
- `dis_crypt_new` and `init_keys` are covered in page [4.4](#4.4).

Sources: [src/dislocker.c:99-276]()

---

### Initialization States (`dis_state_e`)

[include/dislocker/config.h:65-74]()

`dis_state_e` allows `dis_initialize` to stop early, useful for introspection tools (e.g. `dislocker-metadata`). Set via `DIS_OPT_INITIALIZE_STATE`.

| Value | Meaning |
|---|---|
| `DIS_STATE_COMPLETE_EVERYTHING` | Default; run to completion |
| `DIS_STATE_AFTER_OPEN_VOLUME` | Stop after opening the volume file |
| `DIS_STATE_AFTER_VOLUME_HEADER` | Stop after parsing `volume_header_t` |
| `DIS_STATE_AFTER_VOLUME_CHECK` | Stop after basic volume signature check |
| `DIS_STATE_AFTER_BITLOCKER_INFORMATION_CHECK` | Stop after parsing `bitlocker_information_t` |
| `DIS_STATE_AFTER_VMK` | Stop after VMK retrieval |
| `DIS_STATE_AFTER_FVEK` | Stop after FVEK derivation |
| `DIS_STATE_BEFORE_DECRYPTION_CHECKING` | Stop before volume-state check |

`dis_ctx->curr_state` tracks where initialization has reached. Both `dislock` and `enlock` assert `curr_state == DIS_STATE_COMPLETE_EVERYTHING` before proceeding.

Sources: [include/dislocker/config.h:65-74](), [src/dislocker.c:296-299](), [src/dislocker.c:449-453]()

---

## `dislock` — Decryption Read

[src/dislocker.c:281-430]()

`dislock(dis_ctx, buffer, offset, size)` reads `size` bytes from the virtual decrypted view of the volume at `offset`, storing results into `buffer`. It returns the number of bytes read or a negative `errno` value.

**Sector alignment handling:**

Because AES operates on whole sectors, `dislock` expands the requested byte range to cover all touched sectors:

```mermaid
flowchart LR
    A["offset, size"] --> B["sector_start = offset / sector_size"]
    A --> C["sector_count = size/sector_size + sector_to_add"]
    B --> D["decrypt_region(sector_start * sector_size, sector_count)"]
    C --> D
    D --> E["memcpy(buffer, buf + offset%sector_size, size)"]
```

`sector_to_add` is 0, 1, or 2 depending on whether `offset` and `offset+size` fall on exact sector boundaries [src/dislocker.c:366-372]().

`decrypt_region` is a function pointer in `dis_iodata_t` dispatched to the sector-level I/O layer described in page [4.4](#4.4).

**Preconditions checked:**
- `curr_state == DIS_STATE_COMPLETE_EVERYTHING`
- `io_data.volume_state == TRUE`
- `size > 0`, `size <= INT_MAX`
- `offset >= 0`
- `offset < volume_size` (skipped if volume is already in decrypted state)

Sources: [src/dislocker.c:281-430]()

---

## `enlock` — Encryption Write

[src/dislocker.c:435-671]()

`enlock(dis_ctx, buffer, offset, size)` writes `size` bytes from `buffer` into the encrypted volume at `offset`. Returns bytes written or a negative `errno`.

**Additional preconditions beyond `dislock`:**
- `DIS_FLAG_READ_ONLY` must **not** be set — returns `-EACCES` otherwise.
- `dis_metadata_is_overwritten()` must return success — protects metadata regions from overwriting.

**Virtualized area redirection (BitLocker 7 only):**

Windows 7 BitLocker volumes back up the first sectors. When a write targets `offset < virtualized_size`, `enlock` redirects it:

```mermaid
flowchart TD
    A["offset < virtualized_size?"] -->|"no"| NORMAL["Normal sector-aligned write"]
    A -->|"yes"| B{"offset + size <= virtualized_size?"}
    B -->|"yes — fully inside"| C["offset += boot_sectors_backup\nwrite redirected"]
    B -->|"no — straddles boundary"| D["Recurse: enlock for virtualized portion"]
    D --> E["Continue with remainder past virtualized_size"]
    E --> NORMAL
```

[src/dislocker.c:524-558]()

**Write-modify-write cycle:**

For sector-aligned I/O, `enlock` must first read and decrypt the affected sectors, patch the relevant bytes, then re-encrypt and write them back [src/dislocker.c:623-657]():

1. `decrypt_region(sector_start * sector_size, sector_count)` → `buf`
2. `memcpy(buf + (offset % sector_size), buffer, size)`
3. `encrypt_region(sector_start * sector_size, sector_count, buf)` → disk

Both `decrypt_region` and `encrypt_region` are function pointers in `dis_iodata_t`.

Sources: [src/dislocker.c:435-671]()

---

## `dis_destroy` — Teardown

[src/dislocker.c:675-697]()

`dis_destroy(dis_ctx)` releases all resources in the following order:

| Step | Resource freed |
|---|---|
| `dis_free(io_data.vmk)` | VMK key material |
| `dis_free(io_data.fvek)` | FVEK key material |
| `dis_crypt_destroy(io_data.crypt)` | Cipher contexts |
| `dis_metadata_destroy(metadata)` | Metadata structures |
| `dis_free_args(dis_ctx)` | Config strings (passwords zeroed via `memclean`) |
| `dis_close(io_data.volume_fd)` | Volume file descriptor |
| `dis_stdio_end()` | Log output |
| `dis_free(dis_ctx)` | Context allocation |

`dis_destroy` is safe to call after a partially-completed `dis_initialize` (e.g. on error paths), because each field is checked for `NULL` before freeing.

`dis_free_args` [src/config.c:718-747]() specifically uses `memclean` (not `free`) for `recovery_password`, `user_password`, `bek_file`, `fvek_file`, and `vmk_file` to zero-wipe sensitive data before deallocation.

Sources: [src/dislocker.c:675-697](), [src/config.c:718-747]()

---

## Full Lifecycle Summary

**Code entity map for the entire lifecycle**

```mermaid
flowchart TD
    subgraph "Allocation — src/dislocker.c"
        NEW["dis_new()\nalloc struct _dis_ctx\nsetrlimit RLIMIT_CORE=0"]
    end
    subgraph "Configuration — src/config.c"
        GETOPTS["dis_getopts()\ngetopt_long -> dis_setopt calls"]
        SETOPT["dis_setopt(dis_opt_e, void*)"]
        GETOPT["dis_getopt(dis_opt_e, void**)"]
    end
    subgraph "Initialization — src/dislocker.c"
        INIT["dis_initialize()\ndis_open -> dis_metadata_initialize\n-> dis_get_access -> dis_crypt_new\n-> init_keys -> prepare_crypt\n-> check_state"]
    end
    subgraph "I/O — src/dislocker.c"
        DISLOCK["dislock(buf, offset, size)\ndecrypt_region function pointer"]
        ENLOCK["enlock(buf, offset, size)\ndecrypt_region + patch + encrypt_region"]
    end
    subgraph "Teardown — src/dislocker.c"
        DESTROY["dis_destroy()\nfree keys, metadata, config, fd"]
    end
    NEW --> GETOPTS
    NEW --> SETOPT
    GETOPTS --> INIT
    SETOPT --> INIT
    GETOPT -.->|"read config"| SETOPT
    INIT --> DISLOCK
    INIT --> ENLOCK
    DISLOCK --> DESTROY
    ENLOCK --> DESTROY
```

Sources: [src/dislocker.c:74-697](), [src/config.c:253-830](), [include/dislocker/config.h:33-74]()

---

# Page: Metadata Subsystem

# Metadata Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/accesses/accesses.h](include/dislocker/accesses/accesses.h)
- [include/dislocker/metadata/datums.h](include/dislocker/metadata/datums.h)
- [include/dislocker/metadata/guid.h](include/dislocker/metadata/guid.h)
- [include/dislocker/metadata/metadata.priv.h](include/dislocker/metadata/metadata.priv.h)
- [src/inouts/inouts.c](src/inouts/inouts.c)
- [src/metadata/metadata.c](src/metadata/metadata.c)
- [src/metadata/print_metadata.c](src/metadata/print_metadata.c)

</details>



## Purpose and Scope

This page describes how Dislocker reads, validates, and maintains BitLocker volume metadata. Specifically, it covers:

- The `dis_metadata_initialize` pipeline (volume header reading, CRC32 validation, region computation)
- The on-disk structures: `volume_header_t`, `bitlocker_information_t`, `bitlocker_dataset_t`, `bitlocker_validations_t`
- Vista vs. Windows 7 version handling and offset calculation differences
- The virtualized region map that tells the I/O layer which disk areas to present as zeroes
- VBR signature-swap functions used during sector-level reads on Vista volumes
- The `dis_metadata_is_overwritten` write guard
- State checking and printing utilities

For the datum type system that lives _inside_ the metadata, see [Datum Structures](#4.2.1). For how metadata is used to obtain the VMK and FVEK, see [Key Management](#4.3).

---

## Core Data Structures

**Primary definitions**: [include/dislocker/metadata/metadata.priv.h]()

**Diagram: Structure Relationships**

```mermaid
flowchart TD
    disctx["dis_context_t\n(dislocker.priv.h)"]
    dismeta["_dis_metadata\n(metadata.priv.h:259-290)"]
    volhdr["volume_header_t\n(metadata.priv.h:53-107)\n512 bytes, first sector on disk"]
    blinfo["bitlocker_information_t\n(metadata.priv.h:156-183)\nheap-allocated metadata blob"]
    blds["bitlocker_dataset_t\n(metadata.priv.h:117-130)\nembedded in information at offset 0x40"]
    regions["dis_regions_t virt_region[5]\n(metadata.priv.h:249-255)\naddr+size pairs for zeroed regions"]
    cfg["_dis_metadata_config\nfve_fd, offset, force_block, readonly"]
    xinfo["extended_info_t\n(extended_info.h)\nWindows 8+ only, nullable"]

    disctx -->|"->metadata"| dismeta
    dismeta -->|"volume_header*"| volhdr
    dismeta -->|"information*"| blinfo
    blinfo -->|"embedded field"| blds
    dismeta -->|"dataset* points into information"| blds
    dismeta -->|"virt_region[]"| regions
    dismeta -->|"cfg"| cfg
    dismeta -->|"xinfo"| xinfo
```

Sources: [include/dislocker/metadata/metadata.priv.h:259-290]()

### `_dis_metadata` fields

[include/dislocker/metadata/metadata.priv.h:259-290]()

| Field | Type | Notes |
|---|---|---|
| `volume_header` | `volume_header_t*` | Heap-allocated copy of the 512-byte VBR |
| `information` | `bitlocker_information_t*` | The validated metadata block (one of three on-disk copies) |
| `dataset` | `bitlocker_dataset_t*` | Pointer _into_ `information`; no separate allocation |
| `eow_information` | `bitlocker_eow_infos_t*` | EOW header; transient, only set during header check |
| `virt_region[5]` | `dis_regions_t[]` | Disk regions presented as zeroes to the NTFS layer |
| `nb_virt_region` | `size_t` | Count of active entries in `virt_region` |
| `virtualized_size` | `off_t` | Byte count of the NTFS boot-sector backup region |
| `xinfo` | `extended_info_t*` | Windows 8 extended virtualization info; NULL on Win7 |
| `cfg` | `dis_metadata_config_t` | fd, partition offset, force_block, readonly flag |

### `volume_header_t`

[include/dislocker/metadata/metadata.priv.h:52-107]()

The first 512 bytes of a BitLocker partition. It uses a `union` to cover both standard BitLocker and BitLocker-To-Go layouts.

| Field | Offset | Description |
|---|---|---|
| `signature[8]` | 0x03 | `"-FVE-FS-"`, `"NTFS    "`, or `"MSWIN4.1"` |
| `sector_size` | 0x0B | Physical sector size in bytes (typically 512) |
| `sectors_per_cluster` | 0x0D | Used for Vista offset math |
| `metadata_lcn` | 0x38 | Vista only: logical cluster number for first metadata block |
| `guid` | 0xA0 | Volume GUID; identifies EOW vs. standard layout |
| `information_off[3]` | 0xB0 | Windows 7/8: absolute byte offsets to the three metadata copies |
| `eow_information_off[2]` | 0xC8 | Windows 8 EOW layout only |
| `bltg_guid` | 0x1A8 | BitLocker-To-Go GUID |
| `bltg_header[3]` | 0x1B8 | BitLocker-To-Go metadata offsets |

### `bitlocker_information_t`

[include/dislocker/metadata/metadata.priv.h:156-183]()

The header of each of the three redundant metadata copies on disk.

| Field | Offset | Description |
|---|---|---|
| `signature[8]` | 0x00 | `"-FVE-FS-"` |
| `size` | 0x08 | Metadata size; multiply by 16 for V_SEVEN, use as-is for V_VISTA |
| `version` | 0x0A | 1 = Vista (`V_VISTA`), 2 = Windows 7+ (`V_SEVEN`) |
| `curr_state` | 0x0C | Current encryption state (see state table below) |
| `next_state` | 0x0E | Target encryption state |
| `encrypted_volume_size` | 0x10 | Encrypted volume size in bytes |
| `convert_size` | 0x18 | Conversion region size (valid when `curr_state == 2`) |
| `nb_backup_sectors` | 0x1C | Number of backed-up boot sectors |
| `information_off[3]` | 0x20 | Offsets to all three metadata copies (present in all copies) |
| `boot_sectors_backup` | 0x38 | V_SEVEN: address of NTFS boot-sector backup |
| `mftmirror_backup` | 0x38 | V_VISTA: MFT mirror LCN (same field, different interpretation) |
| `dataset` | 0x40 | Embedded `bitlocker_dataset_t` (0x30 bytes) |

### `bitlocker_dataset_t`

[include/dislocker/metadata/metadata.priv.h:117-130]()

Embedded at offset 0x40 within each `bitlocker_information_t`. Datums (key protectors) follow immediately after this header.

| Field | Offset | Description |
|---|---|---|
| `size` | 0x00 | Total dataset size including datums |
| `header_size` | 0x08 | Always `0x30`; offset to first datum |
| `copy_size` | 0x0C | In-memory dataset size |
| `guid` | 0x10 | Dataset GUID |
| `algorithm` | 0x24 | Cipher identifier (AES-CBC 128/256, AES-XTS 128/256) |
| `timestamp` | 0x28 | NTFS timestamp of last modification |

### `bitlocker_validations_t`

[include/dislocker/metadata/metadata.priv.h:201-206]()

An 8-byte structure that follows each metadata copy on disk. Its `crc32` field is compared against a CRC32 computed over the entire metadata blob.

### Encryption States

[include/dislocker/metadata/metadata.priv.h:139-148]()

| Value | Constant | Meaning |
|---|---|---|
| 0 | `METADATA_STATE_NULL` | Uninitialized |
| 1 | `METADATA_STATE_DECRYPTED` | Volume is being encrypted (initial state) |
| 2 | `METADATA_STATE_SWITCHING_ENCRYPTION` | Encryption/decryption in progress (unsafe) |
| 3 | `METADATA_STATE_EOW_ACTIVATED` | Encrypt-on-write mode |
| 4 | `METADATA_STATE_ENCRYPTED` | Fully encrypted (normal operational state) |
| 5 | `METADATA_STATE_SWITCH_ENCRYPTION_PAUSED` | Paused mid-conversion (safe but warn) |

---

## `dis_metadata_initialize` Pipeline

[src/metadata/metadata.c:201-341]()

This is the single entry point for the entire metadata subsystem. It is called from `dis_initialize` in the library lifecycle (see [Lifecycle and Configuration](#4.1)).

**Diagram: Initialization Pipeline**

```mermaid
flowchart TD
    entry["dis_metadata_initialize(dis_meta)"]
    s1["get_volume_header()\nseek to cfg->offset, read sizeof(volume_header_t)"]
    s1b{"volume_header->sector_size == 0?"}
    s1c["ioctl(BLKSSZGET) fallback\nor default 512\nexFAT / Windows 10 1903"]
    s2["print_volume_header() at L_DEBUG"]
    s3["checkupdate_dis_meta_state(DIS_STATE_AFTER_VOLUME_HEADER)"]
    s4["check_volume_header()\nValidate signature + volume GUID\nHandle EOW if present"]
    s5["checkupdate_dis_meta_state(DIS_STATE_AFTER_VOLUME_CHECK)"]
    s6["begin_compute_regions()\nResolve 3 metadata offsets\ninto virt_region[0..2].addr"]
    s7["get_metadata_lazy_checked()\nTry each of 3 copies\nCRC32-validate vs bitlocker_validations_t"]
    s8{"information->version > V_SEVEN?"}
    serr["Return DIS_RET_ERROR_METADATA_VERSION_UNSUPPORTED"]
    s9["get_dataset()\nPoint dataset* to information->dataset\nValidate copy_size, header_size, size"]
    s10["print_information() + print_data() at L_DEBUG"]
    s11["checkupdate_dis_meta_state(DIS_STATE_AFTER_BITLOCKER_INFORMATION_CHECK)"]
    s12["end_compute_regions()\nSet virt_region[0..2].size\nFind datum_virtualization_t\nSet virt_region[3] and optionally [4]"]
    done["Return DIS_RET_SUCCESS"]

    entry --> s1
    s1 --> s1b
    s1b -->|"Yes"| s1c
    s1b -->|"No"| s2
    s1c --> s2
    s2 --> s3
    s3 --> s4
    s4 --> s5
    s5 --> s6
    s6 --> s7
    s7 --> s8
    s8 -->|"Yes"| serr
    s8 -->|"No"| s9
    s9 --> s10
    s10 --> s11
    s11 --> s12
    s12 --> done
```

The `checkupdate_dis_meta_state` macro (defined in [include/dislocker/metadata/metadata.priv.h:34-41]()) records the current phase into `cfg->curr_state` and returns early if it matches `cfg->init_stop_at`. This mechanism allows tools like `dislocker-metadata` (see [Utility Programs](#5.3)) to stop the pipeline at a specific phase for inspection purposes.

Sources: [src/metadata/metadata.c:201-341]()

---

## Volume Header Parsing

[src/metadata/metadata.c:371-391]()

`get_volume_header` seeks to `cfg->offset` (the partition start, accounting for disk layout) and reads exactly `sizeof(volume_header_t)` = 512 bytes into a heap-allocated `volume_header_t`.

An exFAT / Windows 10 1903 compatibility workaround follows: if `volume_header->sector_size` is zero after the read, the code issues an `ioctl(BLKSSZGET)` system call to query the block device and falls back to 512 if that also returns zero.

[src/metadata/metadata.c:228-235]()

---

## Signature and GUID Validation

[src/metadata/metadata.c:424-530]()

`check_volume_header` performs two checks:

1. **Signature check**: Compares `volume_header->signature` against `BITLOCKER_SIGNATURE` (`"-FVE-FS-"`) and `BITLOCKER_TO_GO_SIGNATURE` (`"MSWIN4.1"`). If neither matches, the function returns `FALSE`.

2. **GUID check** (Windows 7+ only; skipped for Vista since there is no GUID in the Vista VBR):
   - If the GUID matches `INFORMATION_OFFSET_GUID`: standard layout, proceed normally.
   - If the GUID matches `EOW_INFORMATION_OFFSET_GUID`: Encrypt-on-Write mode. The EOW information is read from `volume_header->eow_information_off[0]` and validated with its own CRC32 (via `get_eow_check_valid`). **EOW volumes are refused for write access** (`cfg->readonly` must be set).
   - Any other GUID: unsupported, return `FALSE`.

The GUID values `INFORMATION_OFFSET_GUID` and `EOW_INFORMATION_OFFSET_GUID` are defined as globals in `src/metadata/guid.c`.

---

## Metadata Offset Computation

[src/metadata/metadata.c:547-617]()

`begin_compute_regions` populates `virt_region[0..2].addr` (the three metadata copy offsets) differently depending on the volume format.

**Diagram: Offset Resolution by Version**

```mermaid
flowchart TD
    sig{"volume_header->signature"}
    v7check{"metadata_lcn == 0?"}
    v7path["V_SEVEN path\nvirt_region[0].addr = information_off[0]\nvirt_region[1].addr = information_off[1]\nvirt_region[2].addr = information_off[2]"]
    vistapath["V_VISTA path\nnew_offset = metadata_lcn * sectors_per_cluster * sector_size\nvirt_region[0].addr = new_offset\nRead metadata at new_offset to get offsets [1] and [2]"]
    bltgpath["BitLocker-To-Go path\nvirt_region[0..2].addr = bltg_header[0..2]"]

    sig -->|"BITLOCKER_SIGNATURE"| v7check
    v7check -->|"Yes"| v7path
    v7check -->|"No"| vistapath
    sig -->|"BITLOCKER_TO_GO_SIGNATURE"| bltgpath
```

| Version | How offsets are found |
|---|---|
| V_SEVEN (`metadata_lcn == 0`) | Directly from `volume_header->information_off[3]` |
| V_VISTA (`metadata_lcn != 0`) | Computed as `metadata_lcn × sectors_per_cluster × sector_size`; copies 1 and 2 are read from the first metadata block itself |
| BitLocker-To-Go | From `volume_header->bltg_header[3]` |

Sources: [src/metadata/metadata.c:547-617]()

---

## Metadata Reading and CRC32 Validation

[src/metadata/metadata.c:948-1057]()

`get_metadata_lazy_checked` tries each of the three metadata copies in order (unless `force_block != 0`, in which case only that block is read without validation).

For each candidate:

1. Call `get_metadata` at `virt_region[current].addr + disk_offset` to heap-allocate the full metadata blob.
2. Determine `metadata_size`: for V_SEVEN, `information->size << 4`; for V_VISTA, `information->size` directly.
3. Read the `bitlocker_validations_t` structure located at `virt_region[current].addr + metadata_size`.
4. Compute `crc32(metadata_blob, metadata_size)` using [src/encryption/crc32.c]().
5. If `computed_crc32 == validations.crc32`, this copy is valid; break.
6. Otherwise, free the buffer and try the next copy.

`get_metadata` itself reads the `bitlocker_information_t` header first to determine total size, then reads the remainder in a single `dis_read` call.

[src/metadata/metadata.c:764-828]()

> **Note**: A SHA-256–based validation datum is also present inside each metadata block (inside `bitlocker_validations_t`'s payload), but using it requires the decrypted VMK and is not currently implemented in Dislocker. Only the CRC32 check is performed.

Sources: [src/metadata/metadata.c:948-1057](), [src/metadata/metadata.c:764-828]()

---

## Version Handling

[src/metadata/metadata.c:298-308]()

After reading a valid metadata block, `dis_metadata_initialize` checks `information->version`:

```
if (information->version > V_SEVEN) → reject
```

Only `V_VISTA` (1) and `V_SEVEN` (2) are supported. The version also drives differences throughout the subsystem:

| Decision point | V_VISTA | V_SEVEN |
|---|---|---|
| Offset resolution | `metadata_lcn` × cluster math | Direct from `information_off[]` |
| Metadata size field | Used as-is | Multiplied by 16 |
| Metadata file size alignment | Cluster-size aligned (0x4000) | Sector-size aligned (0x10000) |
| Boot-sector backup region | Not present | `virt_region[3]` from `datum_virtualization_t` |
| VBR fixup on sector read | FVE↔NTFS signature swap | Not needed |

`get_version_from_volume_header` (an inline helper) distinguishes Vista from Seven by checking `volume_header->metadata_lcn`: if it is zero, the volume is Seven-format.

[src/metadata/metadata.c:401-413]()

---

## Virtual Region Management

[src/metadata/metadata.c:627-750]()

BitLocker presents certain on-disk regions as zero-filled to the NTFS layer. `end_compute_regions` computes the sizes of the three metadata-copy regions and discovers additional regions.

**The five possible virtual regions (`virt_region[]`)**:

| Index | Present when | `addr` | `size` |
|---|---|---|---|
| `[0]` | Always | First metadata copy offset | `metafiles_size` |
| `[1]` | Always | Second metadata copy offset | `metafiles_size` |
| `[2]` | Always | Third metadata copy offset | `metafiles_size` |
| `[3]` | V_SEVEN only | `information->boot_sectors_backup` | `datum_virtualization->nb_bytes` |
| `[4]` | V_SEVEN + `curr_state == SWITCHING_ENCRYPTION` | `information->encrypted_volume_size` | `information->convert_size` |

**Metadata file size calculation**:

- V_VISTA: `metafiles_size = (cluster_size + 0x3FFF) & ~(cluster_size - 1)`
- V_SEVEN: `metafiles_size = ~(sector_size - 1) & (sector_size + 0xFFFF)` → typically `0x10000` (64 KiB) with 512-byte sectors

For `virt_region[3]`, the `datum_virtualization_t` datum is located by calling `get_next_datum` searching for `DATUMS_VALUE_VIRTUALIZATION_INFO` (type 15). If the dataset-bounded traversal misses it (it may reside near the end of the 64 KiB metadata block past `dataset->copy_size`), a fallback linear scan is triggered.

[src/metadata/metadata.c:681-709]()

The linear scan (`find_virtualization_linear_from_metafile`) reads the full 64 KiB of the first metadata copy from disk and scans for a `datum_header_safe_t` with `value_type == DATUMS_VALUE_VIRTUALIZATION_INFO`.

[src/metadata/metadata.c:100-149]()

**Windows 8 extended info**: If the `datum_virtualization_t` blob is larger than its canonical V_SEVEN header size (`0x18`), the extra bytes are the `extended_info_t xinfo` payload, and `dis_meta->xinfo` is set to point to it.

[src/metadata/metadata.c:732-739]()

Sources: [src/metadata/metadata.c:627-750]()

---

## State Checking

[src/metadata/metadata.c:1158-1214]()

`check_state` reads `information->curr_state` and `information->next_state` after metadata is loaded and returns `FALSE` in dangerous situations.

| `curr_state` | Severity | Behaviour |
|---|---|---|
| `METADATA_STATE_SWITCHING_ENCRYPTION` | Fatal | Logs error, returns FALSE; volume is mid-conversion and unsafe |
| `METADATA_STATE_SWITCH_ENCRYPTION_PAUSED` | Warning | Logs warning, returns TRUE; safe to read but do not resume conversion |
| `METADATA_STATE_DECRYPTED` | Warning | Logs warning; volume is being encrypted in parallel |
| Any other | OK | Returns TRUE silently |

`check_state` is called from `dis_initialize` (in `dislocker.c`) after metadata is loaded. The `-s` / `DIS_FLAG_DONT_CHECK_VOLUME_STATE` flag bypasses this check (see [Lifecycle and Configuration](#4.1)).

---

## VBR Conversion Functions (Vista)

[src/metadata/metadata.c:1217-1268]()

On Vista volumes, the first sector presented to the NTFS layer must look like a valid NTFS boot record, but the on-disk copy has the `-FVE-FS-` signature and a `metadata_lcn` in place of `mft_mirror`. Two functions swap the sector in-place:

- **`dis_metadata_vista_vbr_fve2ntfs(dis_meta, vbr)`**: Replaces `signature` with `NTFS_SIGNATURE` (`"NTFS    "`) and fills `mft_mirror` from `dis_meta->volume_header->mft_mirror`.
- **`dis_metadata_vista_vbr_ntfs2fve(dis_meta, vbr)`**: Restores `signature` to `BITLOCKER_SIGNATURE` and recomputes `metadata_lcn` from `information_off[0] / (sectors_per_cluster × sector_size)`.

These are called from the sector-level I/O layer (`inouts/sectors.c`) when reading or writing sector 0 of a Vista volume.

---

## `dis_metadata_is_overwritten` Guard

[src/metadata/metadata.c:1271-1307]()

```c
int dis_metadata_is_overwritten(dis_metadata_t dis_meta, off_t offset, size_t size);
```

Called from the `enlock` write path to prevent any write that would overwrite BitLocker metadata or virtualized regions. It iterates all `nb_virt_region` entries and checks two overlap conditions:

1. `offset` falls inside `[region.addr, region.addr + region.size)`, or
2. The write range `[offset, offset + size)` starts before the region but extends into it.

Returns `DIS_RET_ERROR_METADATA_FILE_OVERWRITE` if any overlap is found, `DIS_RET_SUCCESS` otherwise.

---

## Printing Utilities

[src/metadata/print_metadata.c]()

A set of functions for human-readable diagnostic output. All take a `DIS_LOGS level` parameter and only emit output if the current log level is at or above `level`.

| Function | Prints |
|---|---|
| `print_volume_header(level, dis_meta)` | All `volume_header_t` fields including GUID and information offsets |
| `print_information(level, dis_meta)` | All `bitlocker_information_t` fields including state strings; calls `print_dataset` |
| `print_dataset(level, dis_meta)` | `bitlocker_dataset_t` header: GUID, cipher algorithm, timestamp |
| `print_data(level, dis_meta)` | Iterates all datums in the dataset and calls `print_one_datum` for each |
| `print_eow_infos(level, dis_meta)` | `bitlocker_eow_infos_t` fields: sector sizes, CRC32, region count |

`print_information` calls `get_state_str` (defined in the same file at [src/metadata/print_metadata.c:95-101]()) to convert a `dis_metadata_state_t` integer to a human-readable string from the `states_str[]` table.

In `dis_metadata_initialize`, `print_volume_header` is called immediately after the VBR is read, and `print_information` + `print_data` are called after the metadata is validated, both at `L_DEBUG` level.

These same functions are exposed to the `dislocker-metadata` utility (see [Utility Programs](#5.3)) to produce its human-readable volume report.

Sources: [src/metadata/print_metadata.c]()

---

# Page: Datum Structures

# Datum Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/accesses/accesses.h](include/dislocker/accesses/accesses.h)
- [include/dislocker/metadata/datums.h](include/dislocker/metadata/datums.h)
- [include/dislocker/metadata/guid.h](include/dislocker/metadata/guid.h)
- [include/dislocker/metadata/metadata.priv.h](include/dislocker/metadata/metadata.priv.h)
- [src/metadata/datums.c](src/metadata/datums.c)
- [src/metadata/guid.c](src/metadata/guid.c)

</details>



This page describes the datum type system that BitLocker uses to store metadata entries, and how Dislocker parses and traverses them. Datums are the individual records embedded inside a `bitlocker_dataset_t` — they hold keys, encryption parameters, GUIDs, and layout information. For the surrounding metadata pipeline that reads and validates the dataset as a whole, see [Metadata Subsystem](#4.2). For how key-protector datums are used to recover the VMK and FVEK, see [Key Management](#4.3).

---

## The Datum Header

Every datum on disk begins with an 8-byte fixed-layout header, regardless of its type.

**`datum_header_safe_t`** — defined in [include/dislocker/metadata/datums.h:101-113]()

| Field | Type | Size | Description |
|---|---|---|---|
| `datum_size` | `uint16_t` | 2 | Total size of the datum including header and payload |
| `entry_type` | `dis_datums_entry_type_t` | 2 | Role of this datum within the dataset |
| `value_type` | `dis_datums_value_type_t` | 2 | Structural type, selects which concrete struct to cast to |
| `error_status` | `uint16_t` | 2 | Status flag; expected to be 0 for valid datums |

A `static_assert` enforces that `sizeof(struct _header_safe) == 8`.

The `datum_size` field spans the entire datum — header plus any type-specific fields plus any payload bytes that follow. When iterating through a dataset, the next datum begins at `current_datum + datum_size`.

Sources: [include/dislocker/metadata/datums.h:101-113]()

---

## Value Type Enumeration

`dis_datums_value_type_t` is a `uint16_t` typedef. The `value_types` enum defines 20 named constants (`NB_DATUMS_VALUE_TYPES = 20`):

[include/dislocker/metadata/datums.h:45-72]()

| Value | Constant | Concrete struct | Notes |
|---|---|---|---|
| 0 | `DATUMS_VALUE_ERASED` | `datum_erased_t` | Should be zero-filled |
| 1 | `DATUMS_VALUE_KEY` | `datum_key_t` | Raw key material with cipher algo |
| 2 | `DATUMS_VALUE_UNICODE` | `datum_unicode_t` | UTF-16 string payload |
| 3 | `DATUMS_VALUE_STRETCH_KEY` | `datum_stretch_key_t` | Password-derived key with salt; has nested datum |
| 4 | `DATUMS_VALUE_USE_KEY` | `datum_use_key_t` | Key-usage record; has nested datum |
| 5 | `DATUMS_VALUE_AES_CCM` | `datum_aes_ccm_t` | AES-CCM encrypted blob with nonce and MAC |
| 6 | `DATUMS_VALUE_TPM_ENCODED` | `datum_tpm_enc_t` | TPM-wrapped data |
| 7 | `DATUMS_VALUE_VALIDATION` | `datum_generic_type_t` | SHA-256 hash validation record |
| 8 | `DATUMS_VALUE_VMK` | `datum_vmk_t` | Volume Master Key protector; has nested datum(s) |
| 9 | `DATUMS_VALUE_EXTERNAL_KEY` | `datum_external_t` | External/BEK file key; has nested datum |
| 10 | `DATUMS_VALUE_UPDATE` | `datum_generic_type_t` | Has nested datum |
| 11 | `DATUMS_VALUE_ERROR` | `datum_generic_type_t` | |
| 12 | `DATUMS_VALUE_ASYM_ENC` | `datum_generic_type_t` | Windows 7+ only |
| 13 | `DATUMS_VALUE_EXPORTED_KEY` | `datum_generic_type_t` | Windows 7+ only |
| 14 | `DATUMS_VALUE_PUBLIC_KEY` | `datum_generic_type_t` | Windows 7+ only |
| 15 | `DATUMS_VALUE_VIRTUALIZATION_INFO` | `datum_virtualization_t` | NTFS boot sector backup info; Windows 7+ |
| 16–19 | `DATUMS_VALUE_SIMPLE_*` / `DATUMS_VALUE_CONCAT_HASH_KEY` | `datum_generic_type_t` | Windows 7+ only |

Sources: [include/dislocker/metadata/datums.h:45-72](), [src/metadata/datums.c:34-57]()

---

## Entry Type Enumeration

`dis_datums_entry_type_t` is also a `uint16_t` typedef. `NB_DATUMS_ENTRY_TYPES = 12`.

[include/dislocker/metadata/datums.h:76-94]()

| Value | Constant | Role |
|---|---|---|
| 0 | `DATUMS_ENTRY_UNKNOWN1` | |
| 1 | `DATUMS_ENTRY_UNKNOWN2` | |
| 2 | `DATUMS_ENTRY_VMK` | VMK protector record |
| 3 | `DATUMS_ENTRY_FVEK` | FVEK record (`FveDatasetVmkGetFvek`) |
| 4–10 | `DATUMS_ENTRY_UNKNOWN3`–`UNKNOWN9` | |
| 6 | `DATUMS_ENTRY_STARTUP_KEY` | |
| 7 | `DATUMS_ENTRY_ENCTIME_INFORMATION` | |
| 11 | `DATUMS_ENTRY_FVEK_2` | FVEK record (`TryObtainKey`) |

The combination of `entry_type` and `value_type` uniquely identifies how a datum should be used. For example, the VMK protector for a password will have `entry_type == DATUMS_ENTRY_VMK` and `value_type == DATUMS_VALUE_VMK`.

Sources: [include/dislocker/metadata/datums.h:76-94](), [src/metadata/datums.c:62-76]()

---

## The `datum_value_types_prop` Table

A static constant array maps each value type index to two properties used at runtime:

[include/dislocker/metadata/datums.h:235-278]()

```
value_types_properties_t {
    uint16_t size_header;       // total header size (including datum_header_safe_t)
    uint8_t  has_nested_datum;  // 1 if nested datum follows header, 0 otherwise
    uint8_t  zero;              // padding
}
```

**`datum_value_types_prop[]`** — summary:

| Type | `size_header` | `has_nested_datum` |
|---|---|---|
| ERASED | `0x08` | 0 |
| KEY | `0x0c` | 0 |
| UNICODE | `0x08` | 0 |
| STRETCH_KEY | `0x1c` | 1 |
| USE_KEY | `0x0c` | 1 |
| AES_CCM | `0x24` | 0 |
| TPM_ENCODED | `0x0c` | 0 |
| VALIDATION | `0x08` | 0 |
| VMK | `0x24` | 1 |
| EXTERNAL_KEY | `0x20` | 1 |
| UPDATE | `0x2c` | 1 |
| ERROR | `0x34` | 0 |
| VIRTUALIZATION_INFO | `0x18` | 0 |

`size_header` is used by `get_payload_safe` to compute the payload offset and size. `has_nested_datum` is checked by `get_nested_datum` before computing the pointer to the embedded sub-datum.

Sources: [include/dislocker/metadata/datums.h:235-278]()

---

## Concrete Datum Structures

All structures are declared with `#pragma pack(1)` to prevent padding. Each begins with an embedded `datum_header_safe_t header`.

**Datum type layout overview:**

```mermaid
classDiagram
    class "datum_header_safe_t" {
        uint16_t datum_size
        uint16_t entry_type
        uint16_t value_type
        uint16_t error_status
    }

    class "datum_key_t" {
        datum_header_safe_t header
        cipher_t algo
        uint16_t padd
        uint8_t key_bytes[]
    }

    class "datum_stretch_key_t" {
        datum_header_safe_t header
        cipher_t algo
        uint16_t padd
        uint8_t salt[16]
        datum_key_t nested
    }

    class "datum_aes_ccm_t" {
        datum_header_safe_t header
        uint8_t nonce[12]
        uint8_t mac[16]
        uint8_t ciphertext[]
    }

    class "datum_vmk_t" {
        datum_header_safe_t header
        guid_t guid
        uint8_t nonce[12]
        datum nested_datums[]
    }

    class "datum_external_t" {
        datum_header_safe_t header
        guid_t guid
        ntfs_time_t timestamp
        datum nested_datums[]
    }

    class "datum_virtualization_t" {
        datum_header_safe_t header
        uint64_t ntfs_boot_sectors
        uint64_t nb_bytes
        extended_info_t xinfo
    }

    class "datum_use_key_t" {
        datum_header_safe_t header
        cipher_t algo
        uint16_t padd
        datum nested
    }

    class "datum_tpm_enc_t" {
        datum_header_safe_t header
        uint32_t unknown
        uint8_t payload[]
    }

    "datum_key_t" --> "datum_header_safe_t" : "starts with"
    "datum_stretch_key_t" --> "datum_header_safe_t" : "starts with"
    "datum_aes_ccm_t" --> "datum_header_safe_t" : "starts with"
    "datum_vmk_t" --> "datum_header_safe_t" : "starts with"
    "datum_external_t" --> "datum_header_safe_t" : "starts with"
    "datum_virtualization_t" --> "datum_header_safe_t" : "starts with"
    "datum_use_key_t" --> "datum_header_safe_t" : "starts with"
    "datum_tpm_enc_t" --> "datum_header_safe_t" : "starts with"
```

Sources: [include/dislocker/metadata/datums.h:134-223]()

### `datum_key_t` (type 1)

[include/dislocker/metadata/datums.h:142-147]()

Stores a raw cryptographic key. The `algo` field is a `cipher_t` value (e.g., `AES_128_DIFFUSER`, `AES_XTS_256`). The key bytes follow immediately after the struct. `cipherstr()` in [src/metadata/datums.c:90-158]() converts `cipher_t` to a human-readable string.

### `datum_stretch_key_t` (type 3)

[include/dislocker/metadata/datums.h:158-164]()

Used for password-derived keys. Contains a 16-byte `salt` field. A nested `datum_key_t` follows at offset `0x1c` (the `size_header` of this type). The key-stretching algorithm uses this salt in SHA-256 iterations (documented in [Access Methods](#4.3.1)).

### `datum_aes_ccm_t` (type 5)

[include/dislocker/metadata/datums.h:177-182]()

Wraps an AES-CCM encrypted payload. Contains:
- `nonce[12]` — the 12-byte nonce used in AES-CCM
- `mac[16]` — the 16-byte authentication tag

The ciphertext follows the struct. This is the primary wrapper used to encrypt the VMK under a key derived from a password, recovery key, or BEK file.

### `datum_vmk_t` (type 8)

[include/dislocker/metadata/datums.h:194-199]()

A Volume Master Key protector record. Contains:
- `guid[16]` — uniquely identifies this VMK protector
- `nonce[12]` — used for the outer AES-CCM layer

One or more nested datums follow at offset `0x24`. Typically, the nested datums contain a `datum_aes_ccm_t` wrapping the VMK, possibly preceded by a `datum_stretch_key_t`. `is_recvoery_key()` in [src/metadata/datums.c:428-449]() scans nested datums to detect whether a VMK is a recovery-key protector (checking for value type `0x15`).

### `datum_external_t` (type 9)

[include/dislocker/metadata/datums.h:204-208]()

An External Key (BEK file) protector record. Contains:
- `guid[16]` — must match the GUID stored in the `.bek` file
- `timestamp` — NTFS `ntfs_time_t` encoding of creation time

Nested datums follow at offset `0x20`.

### `datum_virtualization_t` (type 15)

[include/dislocker/metadata/datums.h:212-223]()

Describes the layout of the NTFS virtualized region:
- `ntfs_boot_sectors` — byte offset of the backed-up NTFS boot sectors
- `nb_bytes` — how many bytes are backed up

An `extended_info_t xinfo` field follows the two 64-bit fields. For Windows 8+ volumes, `xinfo` contains additional layout data and is considered present when `datum_size > 0x18` (the `size_header` for this type).

Sources: [include/dislocker/metadata/datums.h:134-223](), [src/metadata/datums.c:534-557]()

---

## Datum Traversal Functions

These functions are defined in [src/metadata/datums.c]() and declared in [include/dislocker/metadata/datums.h:288-331]().

**Traversal function relationships:**

```mermaid
flowchart TD
    A["get_next_datum(dis_meta, entry_type, value_type, datum_begin, datum_result)"]
    B["get_header_safe(data, header)"]
    C["get_nested_datum(datum, datum_nested)"]
    D["get_nested_datumvaluetype(datum, value_type, datum_nested)"]
    E["datum_value_type_must_be(datum, value_type)"]
    F["get_payload_safe(data, payload, size_payload)"]
    G["datum_value_types_prop[]"]

    A -->|"calls per iteration"| B
    C -->|"reads"| G
    C -->|"calls"| B
    D -->|"calls"| C
    D -->|"iterates calling"| B
    E -->|"calls"| B
    F -->|"calls"| B
    F -->|"reads"| G
```

Sources: [src/metadata/datums.c:607-776](), [include/dislocker/metadata/datums.h:317-329]()

### `get_header_safe`

[src/metadata/datums.c:192-209]()

Copies the first 8 bytes of a memory pointer into a `datum_header_safe_t`. Returns `FALSE` if `datum_size < sizeof(datum_header_safe_t)`.

### `get_payload_safe`

[src/metadata/datums.c:220-248]()

Allocates and returns a copy of the bytes after the datum's type-specific header. Uses `datum_value_types_prop[value_type].size_header` to compute the payload start. The caller must `free()` the returned pointer.

### `get_next_datum`

[src/metadata/datums.c:607-674]()

Iterates forward through the `bitlocker_dataset_t` looking for a datum matching `entry_type` and `value_type`. The search starts after `datum_begin` (or from the start of the dataset if `datum_begin` is NULL). Passing `UINT16_MAX` for either type acts as a wildcard.

Key logic:
- The dataset boundary `limit` is computed as `dataset + dataset->size`.
- Iteration advances by `header.datum_size` each step.
- Stops and returns `FALSE` if `datum + 8 >= limit`.

### `get_nested_datum`

[src/metadata/datums.c:684-705]()

For datum types where `has_nested_datum == 1`, returns a pointer to the byte immediately after the type-specific header (at offset `size_header` within the parent datum). Returns `FALSE` if the type does not have a nested datum.

### `get_nested_datumvaluetype`

[src/metadata/datums.c:716-751]()

Extends `get_nested_datum` by walking through successive nested datums until one with the requested `value_type` is found, or the parent datum's boundary is exceeded.

### `datum_value_type_must_be`

[src/metadata/datums.c:761-776]()

Convenience validator: calls `get_header_safe` and returns `TRUE` only if `header.value_type == value_type`.

### `dis_metadata_has_clear_key`

[src/metadata/datums.c:786-796]()

Searches the dataset for a VMK datum covering the protector range `0x00`–`0xff`, which indicates an unencrypted (clear) key. Delegates to `get_vmk_datum_from_range` in `vmk.c`.

---

## Dataset Iteration Pattern

The following diagram shows how `get_next_datum` is used in context — the typical call sequence for extracting a VMK followed by its nested AES-CCM blob.

```mermaid
sequenceDiagram
    participant "caller" as "caller (e.g. get_vmk_from_clearkey)"
    participant "get_next_datum" as "get_next_datum()"
    participant "get_nested_datumvaluetype" as "get_nested_datumvaluetype()"
    participant "dataset" as "bitlocker_dataset_t*"

    "caller"->>+"get_next_datum": "entry_type=VMK, value_type=VMK, begin=NULL"
    "get_next_datum"->>+"dataset": "iterate from dataset+header_size"
    "dataset"-->>-"get_next_datum": "datum_vmk_t* found"
    "get_next_datum"-->>-"caller": "datum_result = datum_vmk_t*"

    "caller"->>+"get_nested_datumvaluetype": "datum=datum_vmk_t*, value_type=AES_CCM"
    "get_nested_datumvaluetype"->>+"get_nested_datum": "datum=datum_vmk_t*"
    "get_nested_datum"-->>-"get_nested_datumvaluetype": "ptr at offset 0x24"
    "get_nested_datumvaluetype"-->>-"caller": "datum_aes_ccm_t* found"
```

Sources: [src/metadata/datums.c:607-674](), [src/metadata/datums.c:716-751]()

---

## GUID Utilities

GUIDs appear in `datum_vmk_t`, `datum_external_t`, `volume_header_t`, and `bitlocker_dataset_t`. They are 16-byte arrays typed as `guid_t`.

Defined in [include/dislocker/metadata/guid.h]() and [src/metadata/guid.c]().

### `format_guid`

[src/metadata/guid.c:51-80]()

Converts a raw `uint8_t[16]` into the canonical `XXXXXXXX-XXXX-XXXX-XXXX-XXXXXXXXXXXX` string format (upper-case hex, 37 bytes including the null terminator). The byte-order conversion follows Windows GUID little-endian conventions for the first three groups.

### `check_match_guid`

[src/metadata/guid.c:90-110]()

Performs a byte-by-byte equality check of two `guid_t` values. Returns `TRUE` if all 16 bytes match.

### Predefined GUIDs

[src/metadata/guid.c:32-40]()

| Constant | Value (hex) | Purpose |
|---|---|---|
| `INFORMATION_OFFSET_GUID` | `4967d63b-2e29-4ad8-8399-f6a339e3d001` | Identifies a standard BitLocker metadata block |
| `EOW_INFORMATION_OFFSET_GUID` | `92a84d3b-dd80-4d0e-9e4e-b1e3284eaed8` | Identifies an EOW (Encrypt-on-Write) metadata block |

The metadata parser uses `check_match_guid` against these two constants to decide how to interpret each of the three metadata copies referenced by `volume_header_t.information_off[]`.

Sources: [src/metadata/guid.c:32-110](), [include/dislocker/metadata/guid.h:31-39]()

---

## Print Dispatch Table

[include/dislocker/metadata/datums.h:333-356]()

A static function pointer table `print_datum_tab[NB_DATUMS_VALUE_TYPES]` maps each value type index to its corresponding print function:

```
print_datum_tab[value_type](level, datum_ptr)
```

Called by `print_one_datum()` in [src/metadata/datums.c:257-266](), which first prints the common header via `print_header()` and then dispatches to the type-specific function. Types without a dedicated printer fall back to `print_datum_generic`, which hex-dumps the payload.

The same dispatch pattern is replicated in the optional Ruby bindings via `rb_datum_to_s_tab` in [src/metadata/datums.c:1266-1288]().

Sources: [include/dislocker/metadata/datums.h:333-356](), [src/metadata/datums.c:257-266]()

---

# Page: Key Management

# Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/accesses/user_pass/user_pass.h](include/dislocker/accesses/user_pass/user_pass.h)
- [src/accesses/accesses.c](src/accesses/accesses.c)
- [src/accesses/user_pass/check_user_pass.c](src/accesses/user_pass/check_user_pass.c)
- [src/accesses/user_pass/user_pass.c](src/accesses/user_pass/user_pass.c)
- [src/metadata/fvek.c](src/metadata/fvek.c)
- [src/metadata/vmk.c](src/metadata/vmk.c)

</details>



This page covers the VMK/FVEK key hierarchy, the `dis_get_access` orchestration function, and the file-based key loading fallbacks. The detailed mechanics of each individual key-protector method (clear key, user password, recovery password, BEK file) are documented in [Access Methods](#4.3.1). The datum structures that carry key material (e.g. `datum_key_t`, `datum_aes_ccm_t`) are described in [Datum Structures](#4.2.1).

---

## Key Hierarchy

BitLocker uses a two-layer key hierarchy. The **Volume Master Key (VMK)** is stored in the volume metadata, encrypted by one or more key protectors. The **Full Volume Encryption Key (FVEK)** is stored in the metadata encrypted with the VMK. The FVEK is the key actually used to encrypt and decrypt individual sectors.

**VMK/FVEK Key Hierarchy**

```mermaid
flowchart TD
    Protector["Key Protector\n(password / recovery key / BEK / clear key)"]
    VMKEnc["Encrypted VMK\n(datum_aes_ccm_t in metadata)"]
    VMKPlain["Decrypted VMK\n(datum_key_t)"]
    FVEKEnc["Encrypted FVEK\n(datum_aes_ccm_t in metadata)"]
    FVEKPlain["Decrypted FVEK\n(datum_key_t)"]
    Sectors["Encrypted Sectors"]

    Protector -->|"decrypts"| VMKEnc
    VMKEnc --> VMKPlain
    VMKPlain -->|"decrypts"| FVEKEnc
    FVEKEnc --> FVEKPlain
    FVEKPlain -->|"encrypts / decrypts"| Sectors
```

Sources: [src/accesses/accesses.c:37-210](), [src/metadata/fvek.c:44-141]()

---

## `dis_get_access`: Orchestration Function

`dis_get_access` in [src/accesses/accesses.c:37-210]() is the single entry point that coordinates all key retrieval. It is called from `dis_initialize` (see [Lifecycle and Configuration](#4.1)).

The function operates in two stages:

1. **Obtain the VMK** by iterating over the configured `decryption_mean` bitmask until one method succeeds.
2. **Decrypt the FVEK** using the obtained VMK (or load it directly if `DIS_USE_FVEKFILE` was used).

**`dis_get_access` Control Flow**

```mermaid
flowchart TD
    Start["dis_get_access(dis_ctx)"]
    Loop{"decryption_mean != 0?"}
    ClearKey{"DIS_USE_CLEAR_KEY set?"}
    UserPass{"DIS_USE_USER_PASSWORD set?"}
    RecovPass{"DIS_USE_RECOVERY_PASSWORD set?"}
    BEK{"DIS_USE_BEKFILE set?"}
    FVEKFile{"DIS_USE_FVEKFILE set?"}
    VMKFile{"DIS_USE_VMKFILE set?"}
    Fail["return DIS_RET_ERROR_VMK_RETRIEVAL"]
    VMKOk["dis_ctx->io_data.vmk = vmk_datum\ncheckupdate_dis_state(DIS_STATE_AFTER_VMK)"]
    GetFVEK["get_fvek(dis_meta, vmk_datum, &fvek_datum)"]
    FVEKCheck["Validate fvek_typed_datum->algo range"]
    FVEKOk["dis_ctx->io_data.fvek = fvek_typed_datum\ncheckupdate_dis_state(DIS_STATE_AFTER_FVEK)"]
    Done["return DIS_RET_SUCCESS"]

    Start --> Loop
    Loop -->|"yes"| ClearKey
    Loop -->|"no"| Fail
    ClearKey -->|"yes"| ClearKey2["get_vmk_from_clearkey()"]
    ClearKey2 -->|"success"| VMKOk
    ClearKey2 -->|"fail: clear bit"| UserPass
    ClearKey -->|"no"| UserPass
    UserPass -->|"yes"| UP2["get_vmk_from_user_pass()"]
    UP2 -->|"success"| VMKOk
    UP2 -->|"fail: clear bit"| RecovPass
    UserPass -->|"no"| RecovPass
    RecovPass -->|"yes"| RP2["get_vmk_from_rp()"]
    RP2 -->|"success"| VMKOk
    RP2 -->|"fail: clear bit"| BEK
    RecovPass -->|"no"| BEK
    BEK -->|"yes"| BEK2["get_vmk_from_bekfile()"]
    BEK2 -->|"success"| VMKOk
    BEK2 -->|"fail: clear bit"| FVEKFile
    BEK -->|"no"| FVEKFile
    FVEKFile -->|"yes"| FF2["build_fvek_from_file()"]
    FF2 -->|"success"| VMKOk
    FF2 -->|"fail: clear bit"| VMKFile
    FVEKFile -->|"no"| VMKFile
    VMKFile -->|"yes"| VF2["get_vmk_from_file()"]
    VF2 -->|"success"| VMKOk
    VF2 -->|"fail: clear bit"| Loop
    VMKFile -->|"no (else)"| Fail
    VMKOk --> GetFVEK
    GetFVEK -->|"decryption_mean != DIS_USE_FVEKFILE"| FVEKCheck
    FVEKCheck --> FVEKOk
    FVEKOk --> Done
```

Sources: [src/accesses/accesses.c:37-210]()

### `decryption_mean` Bitmask

Each bit in `cfg.decryption_mean` enables one retrieval method. On failure, the corresponding bit is cleared and the loop retries. On success, the bit is isolated and the loop exits.

| Flag | VMK Function | Notes |
|---|---|---|
| `DIS_USE_CLEAR_KEY` | `get_vmk_from_clearkey` | Unencrypted VMK in metadata |
| `DIS_USE_USER_PASSWORD` | `get_vmk_from_user_pass` | SHA-256 + stretch |
| `DIS_USE_RECOVERY_PASSWORD` | `get_vmk_from_rp` | 48-digit recovery key |
| `DIS_USE_BEKFILE` | `get_vmk_from_bekfile` | External key file (.bek) |
| `DIS_USE_FVEKFILE` | `build_fvek_from_file` | Bypasses VMK entirely |
| `DIS_USE_VMKFILE` | `get_vmk_from_file` | Raw VMK bytes from file |

After a successful VMK retrieval, the plaintext credential (password or recovery password) is zeroed and freed immediately using `memclean` [src/accesses/accesses.c:77-83]() [src/accesses/accesses.c:98-106]().

Sources: [src/accesses/accesses.c:48-153]()

---

## FVEK Decryption: `get_fvek`

`get_fvek` in [src/metadata/fvek.c:44-141]() decrypts the FVEK using the plaintext VMK. It is called by `dis_get_access` whenever the `DIS_USE_FVEKFILE` path was not taken.

**Steps performed by `get_fvek`:**

1. **Locate the FVEK datum** in metadata: calls `get_next_datum` searching for an entry of type `DATUMS_ENTRY_FVEK` with value type `DATUMS_VALUE_AES_CCM`.
2. **Validate the VMK datum type**: asserts that `vmk_datum` has value type `DATUMS_VALUE_KEY` using `datum_value_type_must_be`.
3. **Extract the raw VMK key bytes**: calls `get_payload_safe(vmk_datum, &vmk_key, &vmk_key_size)` to obtain a pointer to the key material inside the `datum_key_t`.
4. **Decrypt the FVEK**: calls `decrypt_key` (AES-CCM), passing:
   - the ciphertext portion of the `datum_aes_ccm_t` (offset by `size_header`)
   - the MAC field `fvek->mac`
   - the nonce field `fvek->nonce`
   - the VMK key bytes and their bit-length
5. On success, writes the decrypted `datum_key_t` pointer into `*fvek_datum`.

**`get_fvek` Internal Flow**

```mermaid
sequenceDiagram
    participant A as "dis_get_access"
    participant F as "get_fvek\n(fvek.c)"
    participant D as "get_next_datum\n(datums.c)"
    participant P as "get_payload_safe\n(datums.c)"
    participant C as "decrypt_key\n(decrypt.c)"

    A->>F: "get_fvek(dis_meta, vmk_datum, &fvek_datum)"
    F->>D: "get_next_datum(DATUMS_ENTRY_FVEK, DATUMS_VALUE_AES_CCM)"
    D-->>F: "datum_aes_ccm_t* fvek"
    F->>P: "get_payload_safe(vmk_datum, &vmk_key, &vmk_key_size)"
    P-->>F: "raw VMK key bytes"
    F->>C: "decrypt_key(ciphertext, fvek->mac, fvek->nonce, vmk_key, key_bits)"
    C-->>F: "decrypted datum_key_t*"
    F-->>A: "TRUE / fvek_datum populated"
```

Sources: [src/metadata/fvek.c:44-141]()

---

## File-Based Key Loading

Two fallback paths load key material directly from files, bypassing the normal metadata-based protector mechanism.

### `build_fvek_from_file`

Defined in [src/metadata/fvek.c:156-239](). Loads the FVEK directly from a binary file, skipping VMK decryption entirely. The expected file format is:

| Offset | Size | Field |
|---|---|---|
| 0 | 2 bytes | Encryption method (`cipher_t`), e.g. `0x8001`–`0x8004` |
| 2 | 32 or 64 bytes | Raw FVEK key bytes (32 bytes for 128-bit, 64 for 256-bit) |

Valid file sizes are `sizeof(cipher_t) + 32` and `sizeof(cipher_t) + 64`. The function:

1. Opens `cfg->fvek_file` via `dis_open`.
2. Checks the file size against both valid values.
3. Reads the encryption method and key bytes.
4. Allocates a `datum_key_t` and populates its header fields (`entry_type = 3`, `value_type = DATUMS_VALUE_KEY`, `error_status = 1`).
5. Copies the key bytes immediately after the `datum_key_t` struct in memory.

The resulting `*fvek_datum` is a synthesized `datum_key_t` as if it had been decrypted from metadata.

Sources: [src/metadata/fvek.c:156-239]()

### `get_vmk_from_file`

Defined in [src/metadata/vmk.c:306-369](). Loads a raw 32-byte VMK from a file. The file must be exactly 32 bytes.

Steps:
1. Opens `cfg->vmk_file` via `dis_open`.
2. Validates the file is exactly `sizeof(vmk_keys)` (32) bytes.
3. Reads the 32 bytes.
4. Allocates and populates a `datum_key_t` with `algo = AES_256_DIFFUSER`, `entry_type = 3`, `value_type = DATUMS_VALUE_KEY`.
5. Copies the raw key bytes after the struct.

The resulting VMK datum is then used normally by `get_fvek` to decrypt the FVEK from metadata.

Sources: [src/metadata/vmk.c:306-369]()

---

## Common VMK Decryption: `get_vmk`

All non-file VMK methods ultimately call `get_vmk` in [src/metadata/vmk.c:145-211](). This function performs the final AES-CCM decryption of the encrypted VMK datum.

```
int get_vmk(datum_aes_ccm_t* vmk_datum, uint8_t* recovery_key, size_t key_size, datum_key_t** vmk)
```

It calls `decrypt_key` with:
- The ciphertext portion of the `datum_aes_ccm_t` (offset by `size_header` from `datum_value_types_prop`)
- `vmk_datum->mac` and `vmk_datum->nonce`
- The derived or extracted `recovery_key` and its bit-length

On failure, any partially-allocated `*vmk` buffer is freed and `NULL`-assigned. On success, `*vmk` points to a `datum_key_t` containing the plaintext VMK.

**VMK Lookup Helpers**

Two helper functions locate the right encrypted VMK datum in metadata before `get_vmk` is called:

| Function | Location | Purpose |
|---|---|---|
| `get_vmk_datum_from_guid` | [src/metadata/vmk.c:223-249]() | Iterates VMK datums, returns one matching a specific GUID (used by BEK method) |
| `get_vmk_datum_from_range` | [src/metadata/vmk.c:262-297]() | Iterates VMK datums, returns one whose nonce bytes `[10:12]` fall in `[min_range, max_range]` (used by user-password and recovery-password methods to find the correct protector slot) |

Sources: [src/metadata/vmk.c:145-297]()

---

## Code Entity Map

**Key Management: Source Files and Symbols**

```mermaid
graph TD
    accesses_c["src/accesses/accesses.c"]
    fvek_c["src/metadata/fvek.c"]
    vmk_c["src/metadata/vmk.c"]
    user_pass_c["src/accesses/user_pass/user_pass.c"]
    decrypt_c["src/encryption/decrypt.c"]

    dis_get_access["dis_get_access()"]
    get_fvek_fn["get_fvek()"]
    build_fvek_from_file["build_fvek_from_file()"]
    get_vmk_fn["get_vmk()"]
    get_vmk_from_file["get_vmk_from_file()"]
    get_vmk_datum_from_range["get_vmk_datum_from_range()"]
    get_vmk_datum_from_guid["get_vmk_datum_from_guid()"]
    get_vmk_from_clearkey["get_vmk_from_clearkey()"]
    get_vmk_from_user_pass["get_vmk_from_user_pass()"]
    decrypt_key["decrypt_key()"]

    accesses_c --> dis_get_access
    fvek_c --> get_fvek_fn
    fvek_c --> build_fvek_from_file
    vmk_c --> get_vmk_fn
    vmk_c --> get_vmk_from_file
    vmk_c --> get_vmk_datum_from_range
    vmk_c --> get_vmk_datum_from_guid
    vmk_c --> get_vmk_from_clearkey
    user_pass_c --> get_vmk_from_user_pass

    dis_get_access --> get_fvek_fn
    dis_get_access --> build_fvek_from_file
    dis_get_access --> get_vmk_from_clearkey
    dis_get_access --> get_vmk_from_user_pass
    dis_get_access --> get_vmk_from_file

    get_fvek_fn --> decrypt_key
    get_vmk_fn --> decrypt_key
    get_vmk_from_clearkey --> get_vmk_fn
    get_vmk_from_user_pass --> get_vmk_fn

    decrypt_c --> decrypt_key
```

Sources: [src/accesses/accesses.c:1-211](), [src/metadata/fvek.c:1-239](), [src/metadata/vmk.c:1-369](), [src/accesses/user_pass/user_pass.c:1-178]()

---

## State Tracking

After each stage completes, `dis_get_access` advances the context state via `checkupdate_dis_state`:

- After VMK is obtained → `DIS_STATE_AFTER_VMK` [src/accesses/accesses.c:167]()
- After FVEK is obtained → `DIS_STATE_AFTER_FVEK` [src/accesses/accesses.c:207]()

Both the VMK pointer (`dis_ctx->io_data.vmk`) and FVEK pointer (`dis_ctx->io_data.fvek`) are stored in the `io_data` field of the `dis_context_t`, where they are consumed by the encryption/decryption layer described in [Encryption and I/O](#4.4).

Sources: [src/accesses/accesses.c:165-208]()

---

# Page: Access Methods

# Access Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/accesses/user_pass/user_pass.h](include/dislocker/accesses/user_pass/user_pass.h)
- [include/dislocker/xstd/xstdio.h](include/dislocker/xstd/xstdio.h)
- [src/accesses/accesses.c](src/accesses/accesses.c)
- [src/accesses/bek/bekfile.c](src/accesses/bek/bekfile.c)
- [src/accesses/rp/recovery_password.c](src/accesses/rp/recovery_password.c)
- [src/accesses/user_pass/check_user_pass.c](src/accesses/user_pass/check_user_pass.c)
- [src/accesses/user_pass/user_pass.c](src/accesses/user_pass/user_pass.c)
- [src/dislocker-bek.c](src/dislocker-bek.c)
- [src/xstd/xstdio.c](src/xstd/xstdio.c)

</details>



This page documents the four key-protector access methods that Dislocker uses to retrieve the Volume Master Key (VMK) from BitLocker metadata: **clear key**, **user password**, **recovery password**, and **BEK file**. The VMK is then used to derive the Full Volume Encryption Key (FVEK). For an overview of the VMK/FVEK key hierarchy and the `dis_get_access` orchestration function that calls into these methods, see [Key Management](#4.3).

---

## Overview

Each access method is responsible for locating the correct encrypted-VMK datum in the BitLocker metadata, deriving or extracting a decryption key from the credential supplied by the user, and calling `get_vmk()` to decrypt the VMK via AES-CCM.

The selection of which method(s) to try is controlled by the `decryption_mean` bitmask in `dis_config_t`. The orchestration loop in `dis_get_access()` ([src/accesses/accesses.c:38-153]()) iterates over enabled flags and stops at the first success.

| Flag constant | Method | Entry point |
|---|---|---|
| `DIS_USE_CLEAR_KEY` | Clear key | `get_vmk_from_clearkey()` |
| `DIS_USE_USER_PASSWORD` | User password | `get_vmk_from_user_pass()` |
| `DIS_USE_RECOVERY_PASSWORD` | Recovery password | `get_vmk_from_rp()` |
| `DIS_USE_BEKFILE` | BEK file | `get_vmk_from_bekfile()` |
| `DIS_USE_FVEKFILE` | FVEK file (bypass VMK) | `build_fvek_from_file()` |
| `DIS_USE_VMKFILE` | VMK file | `get_vmk_from_file()` |

The last two entries (`FVEKFILE`, `VMKFILE`) load raw key material directly from files and are documented in [Key Management](#4.3). This page covers the first four.

**Method selection flow (dis_get_access)**

```mermaid
flowchart TD
    A["dis_get_access()"] --> B{"decryption_mean != 0?"}
    B -- yes --> C{"DIS_USE_CLEAR_KEY set?"}
    C -- yes --> D["get_vmk_from_clearkey()"]
    D -- success --> Z["VMK obtained, break"]
    D -- fail --> E["clear DIS_USE_CLEAR_KEY bit"]
    E --> F{"DIS_USE_USER_PASSWORD set?"}
    C -- no --> F
    F -- yes --> G["get_vmk_from_user_pass()"]
    G -- success --> Z
    G -- fail --> H["clear DIS_USE_USER_PASSWORD bit"]
    H --> I{"DIS_USE_RECOVERY_PASSWORD set?"}
    F -- no --> I
    I -- yes --> J["get_vmk_from_rp()"]
    J -- success --> Z
    J -- fail --> K["clear DIS_USE_RECOVERY_PASSWORD bit"]
    K --> L{"DIS_USE_BEKFILE set?"}
    I -- no --> L
    L -- yes --> M["get_vmk_from_bekfile()"]
    M -- success --> Z
    M -- fail --> N["clear DIS_USE_BEKFILE bit"]
    N --> B
    B -- no --> ERR["DIS_RET_ERROR_VMK_RETRIEVAL"]
    Z --> P["get_fvek() using VMK"]
```

Sources: [src/accesses/accesses.c:38-153]()

---

## Clear Key

**Entry point:** `get_vmk_from_clearkey()` (declared in `include/dislocker/accesses/bek/bekfile.h`)

A clear key is an unencrypted VMK datum stored directly in the BitLocker metadata. This protector is used when a volume has been suspended (e.g., during a Windows Update or BitLocker management operation). When present, `get_vmk_from_clearkey()` locates the datum without requiring any credential — no salt extraction, stretching, or decryption step is needed.

The function scans the metadata dataset for a VMK datum with the appropriate protector type and returns it directly if found.

**When used:** BitLocker-suspended volumes. Not typically present on volumes that are actively protected.

Sources: [src/accesses/accesses.c:50-56]()

---

## User Password

**Entry point:** `get_vmk_from_user_pass()` → `get_vmk_from_user_pass2()`  
**Source:** [src/accesses/user_pass/user_pass.c]()

### Password Acquisition

If `cfg->user_password` is `NULL`, `get_vmk_from_user_pass2()` calls `prompt_up()` ([src/accesses/user_pass/user_pass.c:330-377]()) to obtain the password interactively. `prompt_up()` checks the `DISLOCKER_PASSWORD` environment variable first; if set, it reads from there without prompting. Otherwise it calls `my_getpass()`, which disables terminal echo via `tcsetattr` and reads from `stdin` using `getline()`.

```
DISLOCKER_PASSWORD env var set?
  → yes: read password from environment
  → no:  prompt "Enter the user password:" with echo disabled
```

Sources: [src/accesses/user_pass/user_pass.c:330-377]()

### Key Derivation Pipeline

The function `user_key()` ([src/accesses/user_pass/user_pass.c:248-321]()) computes the intermediate key from the raw UTF-8 password:

```
user_password (UTF-8)
  → toutf16() [or asciitoutf16() fallback]
  → UTF-16 representation
  → SHA-256(UTF-16)
  → SHA-256(result)   ← double-hashed intermediate
  → stretch_user_key(double_hash, salt, result_key)
  → 32-byte stretched key
```

The **salt** (16 bytes) is extracted from the nested `DATUMS_VALUE_STRETCH_KEY` datum inside the VMK datum. The VMK datum itself is found using `get_vmk_datum_from_range()` with a range of `0x2000` exactly ([src/accesses/user_pass/user_pass.c:92]()).

**User password VMK derivation**

```mermaid
flowchart LR
    UP["user_password (UTF-8)"] --> C1["toutf16()"]
    C1 --> U16["UTF-16 string"]
    U16 --> S1["SHA256()"]
    S1 --> S2["SHA256()"]
    S2 --> SK["stretch_user_key(hash, salt)"]
    SALT["salt (16 bytes)\nfrom datum_stretch_key_t"] --> SK
    SK --> IK["32-byte intermediate key"]
    IK --> DECR["get_vmk(datum_aes_ccm_t, key, 32)"]
    AESCCM["datum_aes_ccm_t\nnested in VMK datum"] --> DECR
    DECR --> VMK["decrypted VMK"]
```

Sources: [src/accesses/user_pass/user_pass.c:59-177](), [src/accesses/user_pass/user_pass.c:248-321]()

### Metadata Traversal

| Step | Function called | Result |
|---|---|---|
| Find VMK datum | `get_vmk_datum_from_range(dis_meta, 0x2000, 0x2000, ...)` | outer VMK datum |
| Extract salt | `get_nested_datumvaluetype(..., DATUMS_VALUE_STRETCH_KEY, ...)` | `datum_stretch_key_t` |
| Extract encrypted blob | `get_nested_datumvaluetype(..., DATUMS_VALUE_AES_CCM, ...)` | `datum_aes_ccm_t` |
| Decrypt VMK | `get_vmk(aesccm_datum, user_hash, 32, vmk_datum)` | `datum_key_t*` |

After the VMK is successfully obtained, `dis_get_access()` zeroes and frees `cfg->user_password` via `memclean()` ([src/accesses/accesses.c:76-83]()).

Sources: [src/accesses/user_pass/user_pass.c:59-177](), [src/accesses/accesses.c:63-85]()

---

## Recovery Password

**Entry point:** `get_vmk_from_rp()` → `get_vmk_from_rp2()`  
**Source:** [src/accesses/rp/recovery_password.c]()

### Format

A BitLocker recovery password consists of **8 blocks of 6 decimal digits**, separated by hyphens:

```
XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX-XXXXXX
```

Total length: `8 × 6 + 7` = **55 characters** (48 digits + 7 hyphens).

Constants defined in [src/accesses/rp/recovery_password.c:34-36]():

```c
#define NB_RP_BLOCS   8
#define NB_DIGIT_BLOC 6
```

### Block Validation (`valid_block`)

Each 6-digit block must satisfy three checks ([src/accesses/rp/recovery_password.c:196-271]()):

| Check | Condition |
|---|---|
| 1. Divisibility | `block % 11 == 0` |
| 2. Upper bound | `block < 720896` (= 2¹⁶ × 11) |
| 3. Checksum | `(d[0] - d[1] + d[2] - d[3] + d[4]) % 11 == d[5]` (alternating digit sum mod 11) |

If valid, the block is stored as `uint16_t` via `block / 11`. The checksum modulo is handled carefully for negative results in C ([src/accesses/rp/recovery_password.c:246-249]()).

### Intermediate Key Derivation

`intermediate_key()` ([src/accesses/rp/recovery_password.c:336-402]()) performs the following steps:

```
recovery_password (55-char string)
  → is_valid_key()     ← validates all 8 blocks, stores block/11 as uint16_t[8]
  → for each uint16_t: emit little-endian bytes
  → 16-byte "distilled password"
  → stretch_recovery_key(distilled, salt, result_key)
  → 32-byte intermediate key
```

The salt (16 bytes) is extracted from a nested `DATUMS_VALUE_STRETCH_KEY` datum, similar to the user password path. The VMK datum is located with `get_vmk_datum_from_range(dis_meta, 0x800, 0xfff, ...)` ([src/accesses/rp/recovery_password.c:94]()).

**Recovery password key derivation**

```mermaid
flowchart LR
    RP["recovery_password\n(55 chars)"] --> IV["is_valid_key()\nvalidate 8 blocks"]
    IV --> BLK["uint16_t[8]\nblock_i / 11"]
    BLK --> LE["little-endian byte\nsequence (16 bytes)"]
    SALT["salt (16 bytes)\nfrom datum_stretch_key_t"] --> SR["stretch_recovery_key()"]
    LE --> SR
    SR --> IK["32-byte intermediate key"]
    IK --> GV["get_vmk(datum_aes_ccm_t, key, 32)"]
    AESCCM["datum_aes_ccm_t\nnested in VMK datum"] --> GV
    GV --> VMK["decrypted VMK"]
```

Sources: [src/accesses/rp/recovery_password.c:336-402](), [src/accesses/rp/recovery_password.c:62-185]()

### Interactive Prompt (`prompt_rp`)

`prompt_rp()` ([src/accesses/rp/recovery_password.c:411-577]()) opens `/dev/tty` in raw non-canonical mode via `get_input_fd()`. It reads digits one at a time, ignores hyphens, supports backspace across block boundaries, and validates each block in real-time via `valid_block()`. Once all 8 blocks pass, it hides the entered password onscreen (replacing with `XXXXXX` tokens) before returning.

The loop uses `select()` to wait for input on the tty fd ([src/accesses/rp/recovery_password.c:470]()).

Multiple VMK datums in the recovery-password range are tried in sequence: the loop in `get_vmk_from_rp2()` ([src/accesses/rp/recovery_password.c:88-182]()) passes `prev_vmk_datum` to `get_vmk_datum_from_range()` each iteration to advance past already-tried datums.

Sources: [src/accesses/rp/recovery_password.c:411-577](), [src/accesses/rp/recovery_password.c:62-185]()

---

## BEK File

**Entry point:** `get_vmk_from_bekfile()` → `get_vmk_from_bekfile2()`  
**Source:** [src/accesses/bek/bekfile.c]()

A `.bek` (BitLocker Encryption Key) file is a USB-based external key stored on a removable drive. It contains a `bitlocker_dataset_t` structure with a `datum_external_t` datum that holds a GUID and an embedded raw key.

### BEK File Structure

`get_bek_dataset()` ([src/accesses/bek/bekfile.c:265-319]()) reads the BEK file:

1. Read `sizeof(bitlocker_dataset_t)` bytes for the header.
2. Allocate `dataset.size` bytes.
3. Read the remaining `dataset.size - sizeof(bitlocker_dataset_t)` bytes for the payload.

### VMK Decryption Pipeline

`get_vmk_from_bekfile2()` ([src/accesses/bek/bekfile.c:72-255]()) performs:

```mermaid
flowchart TD
    BF["bek_file path"] --> OPEN["dis_open(bek_file, O_RDONLY)"]
    OPEN --> GBD["get_bek_dataset(fd, &bek_dataset)"]
    GBD --> SDT["dis_metadata_set_dataset(dis_meta, bek_dataset)\ntemporarily swap dataset"]
    SDT --> GND["get_next_datum(..., DATUMS_VALUE_EXTERNAL_KEY, ...)"]
    GND --> EXT["datum_external_t\n(contains GUID + nested key)"]
    EXT --> GUID["extract guid from datum_external_t.guid"]
    EXT --> NK["get_nested_datumvaluetype(..., DATUMS_VALUE_KEY, ...)\nextract nested raw key"]
    NK --> PAY["get_payload_safe()\nrecovery_key bytes + rk_size"]
    GUID --> GLK["get_vmk_datum_from_guid(dis_meta, key_guid, vmk_datum)\nlook up matching VMK in volume metadata"]
    GLK --> AESND["get_nested_datumvaluetype(..., DATUMS_VALUE_AES_CCM, ...)\nfrom matched VMK datum"]
    AESND --> DEC["get_vmk(datum_aes_ccm_t, recovery_key, rk_size, vmk_datum)"]
    PAY --> DEC
    DEC --> VMK["decrypted VMK (datum_key_t*)"]
```

The GUID extracted from `datum_external_t` is used to look up the correct VMK datum in the *volume's* metadata (not the BEK file) via `get_vmk_datum_from_guid()`. This ensures that the BEK file is matched to the correct volume.

After extracting the key from the BEK dataset, the `bek_dataset` is zeroed and freed via `memclean()` before the VMK decryption step ([src/accesses/bek/bekfile.c:194]()).

| Step | Function | Datum type |
|---|---|---|
| Parse BEK file | `get_bek_dataset()` | `bitlocker_dataset_t` |
| Find external key datum | `get_next_datum()` | `DATUMS_VALUE_EXTERNAL_KEY` |
| Get GUID | direct field: `datum_external_t.guid` | — |
| Get raw key bytes | `get_payload_safe()` on nested `DATUMS_VALUE_KEY` | `DATUMS_VALUE_KEY` |
| Find VMK in volume | `get_vmk_datum_from_guid()` | VMK datum matched by GUID |
| Decrypt VMK | `get_vmk(datum_aes_ccm_t, recovery_key, rk_size)` | `datum_key_t*` |

Sources: [src/accesses/bek/bekfile.c:72-255](), [src/accesses/bek/bekfile.c:265-319]()

---

## Common Final Step

All four methods conclude by calling `get_vmk()` with a `datum_aes_ccm_t` (the encrypted VMK blob) and the derived or extracted key material. `get_vmk()` performs AES-CCM decryption and writes the resulting `datum_key_t*` into the `vmk_datum` out-parameter. On success, this datum is stored in `dis_ctx->io_data.vmk` ([src/accesses/accesses.c:165]()) and control returns to `dis_get_access()`, which proceeds to call `get_fvek()`.

For details on `get_fvek()`, `stretch_user_key()`, `stretch_recovery_key()`, and the `datum_aes_ccm_t` / `datum_key_t` structures, see [Key Management](#4.3) and [Datum Structures](#4.2.1).

Sources: [src/accesses/accesses.c:165-209]()

---

# Page: Encryption and I/O

# Encryption and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [include/dislocker/common.h](include/dislocker/common.h)
- [include/dislocker/encryption/encommon.h](include/dislocker/encryption/encommon.h)
- [include/dislocker/metadata/extended_info.h](include/dislocker/metadata/extended_info.h)
- [include/dislocker/ntfs/encoding.h](include/dislocker/ntfs/encoding.h)
- [include/dislocker/ssl_bindings.h](include/dislocker/ssl_bindings.h)
- [src/common.c](src/common.c)
- [src/encryption/decrypt.c](src/encryption/decrypt.c)
- [src/encryption/encommon.c](src/encryption/encommon.c)
- [src/encryption/encrypt.c](src/encryption/encrypt.c)
- [src/inouts/prepare.c](src/inouts/prepare.c)
- [src/inouts/sectors.c](src/inouts/sectors.c)
- [src/logs/event_descriptors.h](src/logs/event_descriptors.h)
- [src/ntfs/encoding.c](src/ntfs/encoding.c)

</details>



## Purpose and Scope

This page covers the full encryption stack in libdislocker: the `dis_crypt_t` context that manages cipher state, the three sector-level encryption modes BitLocker uses, the MbedTLS abstraction macros in `ssl_bindings.h`, the sector I/O pipeline (`read_decrypt_sectors` / `encrypt_write_sectors`) including per-version sector fixup logic and optional multithreading, and the low-level I/O wrappers. It also covers the character encoding utilities used during password processing.

For how the FVEK is derived and passed in, see [Key Management](#4.3). For how `dislock` and `enlock` call into this layer, see [Lifecycle and Configuration](#4.1).

---

## The `dis_crypt_t` Context

`dis_crypt_t` (a pointer to `struct _dis_crypt`) is the central cipher state object. It holds AES key schedules and function pointers dispatched at sector encrypt/decrypt time. All sector-level operations receive it as an opaque handle.

### Construction and Destruction

| Function | Source | Description |
|---|---|---|
| `dis_crypt_new(sector_size, disk_cipher)` | [src/encryption/encommon.c:43-67]() | Allocates and initialises `struct _dis_crypt`, selects `encrypt_fn` / `decrypt_fn` |
| `dis_crypt_set_fvekey(crypt, algorithm, fvekey)` | [src/encryption/encommon.c:69-114]() | Loads FVEK bytes into AES key schedule contexts |
| `dis_crypt_destroy(crypt)` | [src/encryption/encommon.c:116-120]() | Frees the context |

`dis_crypt_new` selects function pointers based on the `cipher_t` value:

```
AES_128/256_DIFFUSER  →  encrypt_cbc_with_diffuser / decrypt_cbc_with_diffuser
AES_XTS_128/256       →  encrypt_xts / decrypt_xts
(anything else)       →  encrypt_cbc_without_diffuser / decrypt_cbc_without_diffuser
```

### Cipher Identifiers

Defined in `include/dislocker/encryption/encommon.h`:

| Constant | Value | Notes |
|---|---|---|
| `AES_128_DIFFUSER` | `0x8000` | CBC-128 + Elephant diffuser |
| `AES_256_DIFFUSER` | `0x8001` | CBC-256 + Elephant diffuser |
| `AES_128_NO_DIFFUSER` | `0x8002` | CBC-128 only |
| `AES_256_NO_DIFFUSER` | `0x8003` | CBC-256 only |
| `AES_XTS_128` | `0x8004` | XTS-128 |
| `AES_XTS_256` | `0x8005` | XTS-256 |

The range `0x2000–0x2005` (`AES_CCM_256_*`, `VMK`, etc.) identifies key-wrapping algorithms used during metadata parsing, not disk-sector encryption.

### Key Loading via `dis_crypt_set_fvekey`

The FVEK byte array is split differently per algorithm:

[src/encryption/encommon.c:69-114]()

| Algorithm | `FVEK_E/D_ctx` key offset | `TWEAK_E/D_ctx` key offset |
|---|---|---|
| `AES_128_NO_DIFFUSER` | `fvekey+0x00`, 128 bits | — |
| `AES_256_NO_DIFFUSER` | `fvekey+0x00`, 256 bits | — |
| `AES_128_DIFFUSER` | `fvekey+0x00`, 128 bits | `fvekey+0x20`, 128 bits |
| `AES_256_DIFFUSER` | `fvekey+0x00`, 256 bits | `fvekey+0x20`, 256 bits |
| `AES_XTS_128` | `fvekey+0x00`, 128 bits | `fvekey+0x10`, 128 bits |
| `AES_XTS_256` | `fvekey+0x00`, 256 bits | `fvekey+0x20`, 256 bits |

**Dispatch flow diagram:**

```mermaid
flowchart TD
    A["dis_crypt_new(sector_size, disk_cipher)"] --> B{"disk_cipher"}
    B -- "AES_128/256_DIFFUSER" --> C["encrypt_fn = encrypt_cbc_with_diffuser\ndecrypt_fn = decrypt_cbc_with_diffuser\nflags |= DIS_ENC_FLAG_USE_DIFFUSER"]
    B -- "AES_XTS_128/256" --> D["encrypt_fn = encrypt_xts\ndecrypt_fn = decrypt_xts"]
    B -- "AES_128/256_NO_DIFFUSER" --> E["encrypt_fn = encrypt_cbc_without_diffuser\ndecrypt_fn = decrypt_cbc_without_diffuser"]
    C --> F["dis_crypt_set_fvekey(crypt, algorithm, fvekey)"]
    D --> F
    E --> F
    F --> G["AES key schedules loaded into dis_aes_contexts_t\n(FVEK_E_ctx, FVEK_D_ctx, TWEAK_E_ctx, TWEAK_D_ctx)"]
```

Sources: [src/encryption/encommon.c:43-120](), [include/dislocker/encryption/encommon.h:31-78]()

---

## AES Bindings Abstraction Layer

All AES calls in the encryption and decryption code go through macros defined in `include/dislocker/ssl_bindings.h`. This isolates the rest of the codebase from the MbedTLS API.

| Macro | MbedTLS mapping |
|---|---|
| `SHA256(input, len, output)` | `mbedtls_sha256(input, len, output, 0)` |
| `AES_CONTEXT` | `mbedtls_aes_context` |
| `AES_SETENC_KEY(ctx, key, size)` | `mbedtls_aes_setkey_enc(ctx, key, size)` |
| `AES_SETDEC_KEY(ctx, key, size)` | `mbedtls_aes_setkey_dec(ctx, key, size)` |
| `AES_ECB_ENC(ctx, mode, in, out)` | `mbedtls_aes_crypt_ecb(ctx, mode, in, out)` |
| `AES_CBC(ctx, mode, size, iv, in, out)` | `mbedtls_aes_crypt_cbc(ctx, mode, size, iv, in, out)` |
| `AES_XTS(ctx1, ctx2, mode, size, iv, in, out)` | `dis_aes_crypt_xts(...)` (always) |
| `AES_XEX(ctx1, ctx2, mode, size, iv, in, out)` | `mbedtls_aes_crypt_xex(...)` if `MBEDTLS_CIPHER_MODE_XEX`, else `dis_aes_crypt_xex(...)` |

The constants `AES_ENCRYPT` and `AES_DECRYPT` map to `MBEDTLS_AES_ENCRYPT` / `MBEDTLS_AES_DECRYPT` when using MbedTLS.

Sources: [include/dislocker/ssl_bindings.h:1-66]()

---

## Sector Encryption Modes

Each sector operation (decrypt or encrypt) dispatches through `crypt->decrypt_fn` or `crypt->encrypt_fn`. The three concrete implementations are described below.

### Mode 1: AES-CBC without Diffuser

**Functions:** `decrypt_cbc_without_diffuser`, `encrypt_cbc_without_diffuser`

IV generation: The sector address is encrypted with `FVEK_E_ctx` using AES-ECB. The result is used as the IV for AES-CBC over the full sector.

[src/encryption/decrypt.c:421-437]()  
[src/encryption/encrypt.c:68-84]()

```mermaid
flowchart LR
    SA["sector_address (off_t)"] --> ECB["AES_ECB_ENC(FVEK_E_ctx, sector_address)"]
    ECB --> IV["IV (16 bytes)"]
    IV --> CBC["AES_CBC(FVEK_D_ctx, AES_DECRYPT, sector_size, IV, sector, buffer)"]
    SEC["sector bytes"] --> CBC
    CBC --> OUT["decrypted buffer"]
```

### Mode 2: AES-CBC with Elephant Diffuser

**Functions:** `decrypt_cbc_with_diffuser`, `encrypt_cbc_with_diffuser`

The Elephant diffuser is a sector-level whitener applied on top of AES-CBC. Two 128-bit sector-key halves are derived from the sector address using `TWEAK_E_ctx`.

**Decryption order:**

[src/encryption/decrypt.c:449-490]()

1. Derive `sector_key[32]` from `sector_address` via two AES-ECB calls with `TWEAK_E_ctx`.
2. AES-CBC decrypt with `decrypt_cbc_without_diffuser`.
3. Apply `diffuserB_decrypt(buffer, sector_size, ...)`.
4. Apply `diffuserA_decrypt(buffer, sector_size, ...)`.
5. XOR each byte of `buffer` with `sector_key[byte % 32]`.

**Encryption is the strict reverse:** apply sector key XOR, then diffuserA_encrypt, then diffuserB_encrypt, then AES-CBC encrypt.

```mermaid
flowchart TD
    subgraph "decrypt_cbc_with_diffuser"
        S["sector (ciphertext)"]
        S --> step1["AES_CBC decrypt (FVEK_D_ctx)"]
        step1 --> step2["diffuserB_decrypt"]
        step2 --> step3["diffuserA_decrypt"]
        step3 --> step4["XOR sector_key (derived from TWEAK_E_ctx + sector_address)"]
        step4 --> OUT["plaintext buffer"]
    end
```

### Mode 3: AES-XTS

**Functions:** `decrypt_xts`, `encrypt_xts`

IV = `sector_address / sector_size` (i.e., the sector number, not the byte offset). Uses `FVEK_D_ctx` (or `FVEK_E_ctx`) as the data key and `TWEAK_E_ctx` as the tweak key.

[src/encryption/decrypt.c:502-528]()  
[src/encryption/encrypt.c:149-175]()

```mermaid
flowchart LR
    SA["sector_address / sector_size"] --> IV["IV (16 bytes, zero-padded)"]
    IV --> XTS["AES_XTS(FVEK_D_ctx, TWEAK_E_ctx, AES_DECRYPT, sector_size, IV, sector, buffer)"]
    SEC["sector bytes"] --> XTS
    XTS --> OUT["decrypted buffer"]
```

Sources: [src/encryption/decrypt.c:1-529](), [src/encryption/encrypt.c:1-175]()

---

## Sector-Level I/O Pipeline

Sector reads and writes are handled in `src/inouts/sectors.c`. These functions receive a `dis_iodata_t*` that bundles the volume file descriptor, partition offset, metadata handle, crypto context, and volume size.

### `read_decrypt_sectors`

[src/inouts/sectors.c:101-197]()

1. Compute absolute offset: `sector_start + io_data->part_off`.
2. `pread` all requested sectors into `input`.
3. Dispatch to `thread_decrypt` (directly or via `pthread_create`).
4. Free `input`; caller owns `output`.

### `encrypt_write_sectors`

[src/inouts/sectors.c:212-289]()

1. Allocate `output` buffer.
2. Dispatch to `thread_encrypt`.
3. `pwrite` encrypted `output` at `sector_start + io_data->part_off`.

**Sector pipeline diagram:**

```mermaid
flowchart TD
    A["read_decrypt_sectors(io_data, nb_read_sector, sector_size, sector_start, output)"]
    A --> B["pread(io_data->volume_fd, input, size, sector_start + io_data->part_off)"]
    B --> C{"NB_THREAD > 0?"}
    C -- "yes" --> D["pthread_create × NB_THREAD\n→ thread_decrypt(thread_arg_t)"]
    C -- "no" --> E["thread_decrypt(thread_arg_t) (direct call)"]
    D --> F["pthread_join × NB_THREAD"]
    E --> F
    F --> G["output returned to caller"]

    H["encrypt_write_sectors(io_data, nb_write_sector, sector_size, sector_start, input)"]
    H --> I{"NB_THREAD > 0?"}
    I -- "yes" --> J["pthread_create × NB_THREAD\n→ thread_encrypt(thread_arg_t)"]
    I -- "no" --> K["thread_encrypt(thread_arg_t) (direct call)"]
    J --> L["pthread_join × NB_THREAD"]
    K --> L
    L --> M["pwrite(io_data->volume_fd, output, size, sector_start + io_data->part_off)"]
```

### Multithreading: `NB_THREAD`

`NB_THREAD` is a compile-time constant defined at the top of `src/inouts/sectors.c`:

[src/inouts/sectors.c:43-46]()

```
#define NB_THREAD 0
```

When `NB_THREAD == 0`, no threads are spawned; decryption/encryption runs in the caller's thread. When compiled with a nonzero value, `pthread_t thread[NB_THREAD]` is declared and each thread handles every `NB_THREAD`-th sector starting at its thread index. The `thread_arg_t` structure carries per-thread state:

[src/inouts/sectors.c:49-62]()

| Field | Type | Purpose |
|---|---|---|
| `nb_loop` | `size_t` | Total number of sector iterations |
| `nb_threads` | `uint16_t` | Thread count (stride between iterations) |
| `thread_begin` | `unsigned int` | First sector index for this thread |
| `sector_size` | `uint16_t` | Bytes per sector |
| `sector_start` | `off_t` | Starting sector offset |
| `input` / `output` | `uint8_t*` | Shared buffers (sector-aligned regions) |
| `io_data` | `dis_iodata_t*` | Volume context |

### Per-Sector Decision Logic in `thread_decrypt`

[src/inouts/sectors.c:297-415]()

For each sector offset, the thread applies the following logic in order:

```mermaid
flowchart TD
    A["sector offset computed"] --> B["dis_metadata_is_overwritten(metadata, offset, sector_size)"]
    B -- "DIS_RET_ERROR_METADATA_FILE_OVERWRITE" --> C["memset(output, 0, sector_size) — zero out metadata region"]
    B -- "not overwritten" --> D{"version?"}
    D -- "V_SEVEN and sector_offset < nb_backup_sectors" --> E["fix_read_sector_seven(io_data, offset, input, output)"]
    D -- "V_SEVEN and offset >= encrypted_volume_size" --> F["memcpy(output, input) — not yet encrypted"]
    D -- "V_VISTA and sector_offset in special range" --> G{"sector_offset < 1 or last sector?"}
    G -- "yes" --> H["fix_read_sector_vista(io_data, input, output)"]
    G -- "no" --> I["memcpy(output, input)"]
    D -- "otherwise" --> J["decrypt_sector(io_data->crypt, input, offset, output)"]
```

`thread_encrypt` mirrors this logic for the write path, with Vista fixup applied via `fix_write_sector_vista`.

### Sector Fixup Functions

| Function | Version | Read/Write | Purpose |
|---|---|---|---|
| `fix_read_sector_seven` | Windows 7 | Read | Reads actual NTFS boot sectors from `backup_sectors_addr`; decrypts if within encrypted volume |
| `fix_read_sector_vista` | Vista | Read | Copies sector; calls `dis_metadata_vista_vbr_fve2ntfs` to patch the FVE signature back to NTFS |
| `fix_write_sector_vista` | Vista | Write | Copies sector; calls `dis_metadata_vista_vbr_ntfs2fve` to convert NTFS signature to FVE |

[src/inouts/sectors.c:511-616]()

Sources: [src/inouts/sectors.c:1-617](), [src/inouts/prepare.c:98-142]()

---

## I/O Structure Preparation: `prepare_crypt`

Before any sector I/O can occur, `prepare_crypt` in `src/inouts/prepare.c` populates the `dis_iodata_t` embedded in the `dis_context_t`. It also calls `init_keys` to load the FVEK into the `dis_crypt_t` context.

[src/inouts/prepare.c:98-142]()

`dis_iodata_t` fields populated by `prepare_crypt`:

| Field | Source |
|---|---|
| `metadata` | `dis_ctx->metadata` |
| `part_off` | `dis_ctx->cfg.offset` |
| `sector_size` | `dis_inouts_sector_size(dis_ctx)` |
| `decrypt_region` | `read_decrypt_sectors` (function pointer) |
| `encrypt_region` | `encrypt_write_sectors` (function pointer) |
| `encrypted_volume_size` | `dis_metadata_encrypted_volume_size(metadata)` |
| `backup_sectors_addr` | `dis_metadata_ntfs_sectors_address(metadata)` |
| `nb_backup_sectors` | `dis_metadata_backup_sectors_count(metadata)` |

For Vista volumes, `encrypted_volume_size` is derived from the VBR and padded by one sector to include the DBR backup.

`init_keys` (called earlier in the pipeline) extracts the raw FVEK bytes from the `datum_key_t` payload and calls `dis_crypt_set_fvekey`:

[src/inouts/prepare.c:43-89]()

Sources: [src/inouts/prepare.c:1-142]()

---

## AES-CCM Key Decryption

`decrypt_key` in `src/encryption/decrypt.c` is distinct from sector decryption — it is used to decrypt VMK and FVEK datums from the metadata. It implements AES-CCM (Counter with CBC-MAC).

[src/encryption/decrypt.c:62-167]()

The function:
1. Sets an AES-ECB encryption key from `key` / `keybits`.
2. Calls `aes_ccm_encrypt_decrypt` — counter-mode CTR decryption of the input buffer using the nonce.
3. Calls `aes_ccm_compute_unencrypted_tag` — recomputes the CBC-MAC over the decrypted plaintext.
4. Compares the two MACs (`mac_first` vs `mac_second`). If they differ, decryption is considered invalid and returns `FALSE`.

The nonce length is hardcoded to `0xc` (12 bytes) at the call site. This corresponds to the nonce embedded in the `datum_aes_ccm_t` structure (see [Datum Structures](#4.2.1)).

Sources: [src/encryption/decrypt.c:62-167]()

---

## Common I/O Wrappers

All file operations in the library go through wrapper functions defined in `src/common.c`. These check return values and log errors uniformly. Prototypes are declared in `include/dislocker/common.h`.

[src/common.c:49-254]()

| Function | Underlying syscall | Notes |
|---|---|---|
| `dis_open(file, flags)` | `open(2)` | Truncates long filenames in error messages |
| `dis_close(fd)` | `close(2)` | Logs error on failure |
| `dis_read(fd, buf, count)` | `read(2)` | **FreeBSD**: block-alignment handling (see below) |
| `dis_write(fd, buf, count)` | `write(2)` | Straightforward wrapper |
| `dis_lseek(fd, offset, whence)` | `lseek(2)` | Straightforward wrapper |

### FreeBSD `dis_read` Block Alignment

On FreeBSD, block devices are character devices that require sector-aligned reads. `dis_read` handles this transparently:

[src/common.c:128-199]()

1. Records current position via `lseek(fd, 0, SEEK_CUR)`.
2. Computes the nearest 512-byte-aligned start offset.
3. Rounds the byte count up to the next 512-byte multiple.
4. Seeks to the aligned offset.
5. Reads the aligned block into a temporary buffer.
6. `memcpy`s only the originally requested bytes into the caller's buffer.
7. Restores the file position to `original_offset + original_count`.
8. Returns `old_count` to fake the expected return value.

This logic is conditionally compiled under `#ifdef __FREEBSD`.

Sources: [src/common.c:49-254](), [include/dislocker/common.h:68-73]()

---

## Character Encoding Utilities

Password processing requires converting between character encodings. Functions are in `src/ntfs/encoding.c`.

[src/ntfs/encoding.c:1-402]()

| Function | Purpose |
|---|---|
| `asciitoutf16(ascii, utf16)` | Converts a null-terminated ASCII string to UTF-16 (little-endian) by zero-extending each byte |
| `utf16towchars(utf16, utf16_length, utf32)` | Converts UTF-16 to a `wchar_t` array (which may be 32-bit on the platform) by widening each element |
| `toutf16(inbuffer, outbuffer)` | Converts a locale-encoded string to UTF-16LE using `iconv(3)` |
| `getlocalcharset()` | Detects the current locale's charset by calling `setlocale(LC_ALL, "")` and scanning against `buildcharactersetslist()` |
| `buildcharactersetslist()` | Returns a static `char**` array of all known iconv charset names, terminated by `"DISLOCKER-END_OF_LIST"` |

`toutf16` is the primary function used during user-password access (see [Access Methods](#4.3.1)). It opens an `iconv_t` descriptor from the detected locale charset to `UTF-16LE`, converts the input buffer, then closes the descriptor.

`getlocalcharset` searches for the longest matching entry in the `buildcharactersetslist()` array within the environment's locale string. If no match is found, it returns `NULL` and `toutf16` aborts.

Sources: [src/ntfs/encoding.c:1-402](), [include/dislocker/ntfs/encoding.h:1-48]()

---

## End-to-End Sector Read Flow

The following diagram maps the full read path from a `dislock` call down to raw disk bytes, naming the actual functions and structures involved.

```mermaid
sequenceDiagram
    participant caller as "dislock (dislocker.c)"
    participant sectors as "read_decrypt_sectors (sectors.c)"
    participant thread as "thread_decrypt (sectors.c)"
    participant fix7 as "fix_read_sector_seven (sectors.c)"
    participant fixV as "fix_read_sector_vista (sectors.c)"
    participant dec as "decrypt_sector (decrypt.c)"
    participant fn as "crypt->decrypt_fn"

    caller->>sectors: "read_decrypt_sectors(io_data, nb, sector_size, sector_start, output)"
    sectors->>sectors: "pread(volume_fd, input, size, sector_start+part_off)"
    sectors->>thread: "thread_decrypt(thread_arg_t*)"
    loop "for each sector"
        thread->>thread: "dis_metadata_is_overwritten() → zero out?"
        alt "V_SEVEN, early sector"
            thread->>fix7: "fix_read_sector_seven(io_data, offset, input, output)"
            fix7->>dec: "decrypt_sector(crypt, input, to, output)"
            dec->>fn: "crypt->decrypt_fn(&crypt->ctx, sector_size, sector, offset, buffer)"
        else "V_VISTA, sector 0 or last"
            thread->>fixV: "fix_read_sector_vista(io_data, input, output)"
            fixV->>fixV: "dis_metadata_vista_vbr_fve2ntfs(metadata, output)"
        else "normal sector"
            thread->>dec: "decrypt_sector(crypt, input, offset, output)"
            dec->>fn: "crypt->decrypt_fn(...)"
        end
    end
    sectors-->>caller: "output buffer populated"
```

Sources: [src/inouts/sectors.c:101-415](), [src/encryption/decrypt.c:394-528]()

---

# Page: User Tools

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

# Page: dislocker-fuse

# dislocker-fuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/darwin/dislocker-fuse.1](man/darwin/dislocker-fuse.1)
- [man/freebsd/dislocker-fuse.1](man/freebsd/dislocker-fuse.1)
- [man/linux/dislocker-fuse.1](man/linux/dislocker-fuse.1)
- [src/dislocker-file.c](src/dislocker-file.c)
- [src/dislocker-fuse.c](src/dislocker-fuse.c)

</details>



## Purpose and Scope

This page documents the `dislocker-fuse` binary: how it presents a BitLocker-encrypted volume as a FUSE filesystem, the FUSE callback table it implements, argument handling, and how to access the inner NTFS partition after mounting. The page covers `src/dislocker-fuse.c` and its associated man pages.

For the flat-file decryption alternative that writes the entire volume to disk, see [dislocker-file](#5.2). For the underlying library functions (`dislock`, `enlock`, `dis_initialize`, etc.) invoked by this tool, see [Core Library](#4) and [Lifecycle and Configuration](#4.1).

---

## Overview

`dislocker-fuse` takes a BitLocker-encrypted block device (or image file) and a mount-point directory. It initializes the Dislocker library, then hands control to FUSE, which presents a virtual filesystem at the mount point. That filesystem contains exactly one file: `dislocker-file`. Reading from or writing to `dislocker-file` transparently decrypts or re-encrypts the underlying BitLocker volume on the fly.

**Startup flow diagram**

```mermaid
flowchart TD
    A["main()"] --> B["dis_new()"]
    B --> C["dis_getopts(dis_ctx, argc, argv)"]
    C --> D{"volume path\nset?"}
    D -- "No" --> E["dis_setopt(dis_ctx,\nDIS_OPT_VOLUME_PATH,\nargv[param_idx])"]
    E --> F["dis_initialize(dis_ctx)"]
    D -- "Yes" --> F
    F --> G["build new_argv\n(argv[0] + remaining args)"]
    G --> H["fuse_main(new_argc, new_argv,\n&fs_oper, NULL)"]
    H --> I["dis_destroy(dis_ctx)"]
```

Sources: [src/dislocker-fuse.c:189-285]()

---

## Virtual Filesystem Layout

The FUSE mount exposes a minimal read-only directory structure:

```
<mountpoint>/
└── dislocker-file      (regular file, size = volume size)
```

The filename is fixed as `"dislocker-file"`, defined by the macro `NTFS_FILENAME` in [src/dislocker-fuse.c:39](). The full path within the FUSE namespace is `NTFS_FILERELATIVEPATH` (`"/dislocker-file"`).

File permissions on `dislocker-file` depend on whether the volume was opened read-only:

| Mode | `st_mode` bits |
|---|---|
| Read/write | `S_IFREG \| 0666` |
| Read-only (`-r`) | `S_IFREG \| 0444` |

The file size reported to FUSE is obtained from `dis_inouts_volume_size(dis_ctx)`.

Sources: [src/dislocker-fuse.c:38-83]()

---

## FUSE Callback Table (`fs_oper`)

The `fuse_operations` struct `fs_oper` is registered at [src/dislocker-fuse.c:177-183](). Only five callbacks are implemented:

```mermaid
classDiagram
    class fs_oper {
        +getattr : fs_getattr
        +readdir : fs_readdir
        +open    : fs_open
        +read    : fs_read
        +write   : fs_write
    }
    class fs_getattr {
        "path == '/'       → S_IFDIR|0555"
        "path == '/dislocker-file' → S_IFREG|mode"
        "other             → -ENOENT"
    }
    class fs_readdir {
        "filler('.', '..',\n'dislocker-file')"
    }
    class fs_open {
        "rejects non-dislocker-file paths"
        "enforces O_RDONLY when read-only"
    }
    class fs_read {
        "delegates to dislock(dis_ctx, buf, offset, size)"
    }
    class fs_write {
        "delegates to enlock(dis_ctx, buf, offset, size)"
    }
    fs_oper --> fs_getattr
    fs_oper --> fs_readdir
    fs_oper --> fs_open
    fs_oper --> fs_read
    fs_oper --> fs_write
```

### Callback Details

| Callback | Signature location | Behavior |
|---|---|---|
| `fs_getattr` | [src/dislocker-fuse.c:57-83]() | Returns directory stat for `/`; file stat (size from `dis_inouts_volume_size`) for `/dislocker-file`; `-ENOENT` for anything else |
| `fs_readdir` | [src/dislocker-fuse.c:85-105]() | Only accepts path `/`; fills `.`, `..`, `dislocker-file` |
| `fs_open` | [src/dislocker-fuse.c:107-131]() | Rejects wrong paths with `-ENOENT`; when read-only, rejects non-`O_RDONLY` flags with `-EACCES` |
| `fs_read` | [src/dislocker-fuse.c:133-153]() | Calls `dislock(dis_ctx, buf, offset, size)`; returns byte count or negative errno |
| `fs_write` | [src/dislocker-fuse.c:155-173]() | Calls `enlock(dis_ctx, buf, offset, size)`; returns byte count or negative errno |

Sources: [src/dislocker-fuse.c:57-183]()

---

## Argument Handling

`dislocker-fuse` parses its own options first, then forwards the remaining arguments directly to `fuse_main`.

**Argument partitioning diagram**

```mermaid
flowchart LR
    argv["argv[0..argc-1]"] --> parser["dis_getopts(dis_ctx,\nargc, argv)"]
    parser -- "returns param_idx" --> split{" "}
    split -- "argv[0..param_idx-1]\n(dislocker options)" --> dislocker["dis_initialize(dis_ctx)"]
    split -- "argv[param_idx]\n(volume path, if not set\nvia -V)" --> volpath["DIS_OPT_VOLUME_PATH"]
    split -- "argv[param_idx+1..argc-1]\n(mount point + FUSE flags)" --> fuse["fuse_main(new_argc,\nnew_argv, &fs_oper, NULL)"]
```

The `new_argv` array passed to `fuse_main` is constructed as `argv[0]` (program name) followed by all remaining positional arguments after `param_idx`. This means the mount-point directory and any FUSE-specific flags (e.g., `-d`, `-s`, `-o allow_other`) are passed through unchanged.

Sources: [src/dislocker-fuse.c:246-273]()

---

## Command-Line Options

| Option | Long form | Argument | Description |
|---|---|---|---|
| `-c` | `--clearkey` | — | Decrypt using clear key found on volume (default) |
| `-f` | `--bekfile` | `BEK_FILE` | Decrypt using a `.bek` file (USB key) |
| `-F` | `--force-block` | `[N]` | Force metadata block N (1–3); default is block 1 if N omitted |
| `-h` | — | — | Print help and exit |
| `-k` | `--fvek` | `FVEK_FILE` | Decrypt using raw FVEK file (66-byte format, see below) |
| `-K` | `--vmk` | `VMK_FILE` | Decrypt using raw VMK file |
| `-l` | `--logfile` | `LOG_FILE` | Write log messages to file (default: stdout) |
| `-O` | `--offset` | `OFFSET` | Byte offset of the BitLocker partition within the device (default: 0) |
| `-p` | `--recovery-password` | `[RECOVERY_PASSWORD]` | Decrypt using 48-digit recovery password; prompts if omitted |
| `-q` | `--quiet` | — | Suppress all output; takes priority over `-v` |
| `-r` | `--readonly` | — | Open volume read-only |
| `-s` | `--stateok` | — | Skip volume state check |
| `-u` | `--user-password` | `[USER_PASSWORD]` | Decrypt using user password; prompts if omitted |
| `-v` | `--verbosity` | — | Increase verbosity (repeatable) |
| `-V` | `--volume` | `VOLUME` | Path to BitLocker volume or image |
| `--` | — | — | End of dislocker options; subsequent args go to FUSE |

After `--`, all remaining arguments are passed directly to `fuse_main`. The mount-point directory is always required as the last positional argument.

Sources: [man/linux/dislocker-fuse.1:14-77]()

---

## FVEK File Format

When using `-k`, the FVEK file must be exactly 66 bytes:

| Bytes | Content |
|---|---|
| 0–1 | Encryption type: `0x8000`–`0x8003` (AES-128/256, with/without Elephant diffuser) |
| 2–65 | 512-bit FVEK key material |

Sources: [man/linux/dislocker-fuse.1:78-86]()

---

## Post-Mount: Accessing the NTFS Partition

After `dislocker-fuse` has mounted the virtual filesystem, `dislocker-file` can be mounted as a regular NTFS partition using OS-specific tooling.

### Linux

```sh
# Step 1: Mount the BitLocker volume
dislocker-fuse -V /dev/sda2 -u -- /mnt/ntfs

# Step 2: Mount the inner NTFS image
mount -o loop /mnt/ntfs/dislocker-file /mnt/clear
```

Unmounting (in reverse order):

```sh
umount /mnt/clear && umount /mnt/ntfs
```

### macOS

```sh
# Step 1: Mount the BitLocker volume
dislocker-fuse -V encrypted.bitlocker -f /path/to/file.BEK -- ntfs/

# Step 2: Attach as a block device
hdiutil attach -imagekey diskimage-class=CRawDiskImage -nomount ntfs/dislocker-file

# Step 3: Mount the NTFS partition
mkdir /Volumes/blah && mount -t ntfs /dev/disk1 /Volumes/blah
```

Unmounting:

```sh
umount /Volumes/blah && hdiutil detach /dev/disk1 && umount /mnt/ntfs/
```

### FreeBSD

```sh
# Step 1: Mount the BitLocker volume
dislocker-fuse -V /dev/sda2 -u -- /mnt/ntfs

# Step 2: Mount the inner NTFS image
mount -o loop /mnt/ntfs/dislocker-file /mnt/clear
```

Sources: [man/linux/dislocker-fuse.1:87-113](), [man/darwin/dislocker-fuse.1:87-115](), [man/freebsd/dislocker-fuse.1:87-113]()

---

## Relationship to libdislocker

`dislocker-fuse` is a thin FUSE adapter over the core library. It does not contain any encryption or I/O logic itself.

```mermaid
flowchart TD
    userspace["User / NTFS tools"]
    fuse_kernel["FUSE kernel module"]
    dislocker_fuse["dislocker-fuse\n(src/dislocker-fuse.c)"]
    fs_oper_box["fs_oper callbacks\n(fs_read, fs_write, fs_getattr,\nfs_readdir, fs_open)"]
    dislock_fn["dislock(dis_ctx, buf, offset, size)"]
    enlock_fn["enlock(dis_ctx, buf, offset, size)"]
    dis_ctx_box["dis_context_t  dis_ctx\n(global)"]
    libdislocker["libdislocker\n(encryption / metadata / I/O)"]

    userspace -->|"read/write dislocker-file"| fuse_kernel
    fuse_kernel -->|"FUSE upcalls"| fs_oper_box
    fs_oper_box --> dislocker_fuse
    dislocker_fuse --> dislock_fn
    dislocker_fuse --> enlock_fn
    dislock_fn --> dis_ctx_box
    enlock_fn --> dis_ctx_box
    dis_ctx_box --> libdislocker
```

The global `dis_ctx` variable ([src/dislocker-fuse.c:51]()) is initialized once in `main` and shared by all FUSE callbacks for the lifetime of the mount.

Sources: [src/dislocker-fuse.c:51-52](), [src/dislocker-fuse.c:133-173](), [src/dislocker-fuse.c:189-285]()

---

# Page: dislocker-file

# dislocker-file

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/darwin/dislocker-file.1](man/darwin/dislocker-file.1)
- [man/freebsd/dislocker-file.1](man/freebsd/dislocker-file.1)
- [man/linux/dislocker-file.1](man/linux/dislocker-file.1)
- [src/dislocker-file.c](src/dislocker-file.c)
- [src/dislocker-fuse.c](src/dislocker-fuse.c)

</details>



## Purpose and Scope

This page documents the `dislocker-file` binary: what it does, how its decryption loop works, its command-line interface, storage requirements, and how to mount the resulting output file on Linux, macOS, and FreeBSD.

`dislocker-file` produces a flat, standalone NTFS image by linearly decrypting an entire BitLocker volume to disk. This is distinct from `dislocker-fuse` (see [5.1](#5.1)), which instead exposes the decrypted content on-demand through a FUSE virtual filesystem without writing the full image anywhere.

---

## Overview

`dislocker-file` reads a BitLocker-encrypted block device, decrypts every sector from start to finish, and writes the result into a plain file on the local filesystem. The output file is a complete NTFS image that can be loop-mounted like any raw disk image.

Key characteristics:

| Property | Value |
|---|---|
| Source file | `src/dislocker-file.c` |
| Output | Flat NTFS image file |
| Decryption style | Linear, full-volume |
| Chunk size | `NB_READ_SECTOR` = 16 sectors per read |
| Output file pre-existence | Refused — will not overwrite an existing file |
| Read/write mode | Read-only mode creates the output file with mode `0400`; otherwise `0600` |
| FUSE dependency | None |

---

## Initialization

`dislocker-file` uses the same initialization contract as all other Dislocker tools (described in [4.1](#4.1) and [5](#5)):

**Execution flow — `main` in `src/dislocker-file.c`**

```
diagram: main() startup sequence
```

```mermaid
flowchart TD
    A["main()"] --> B["dis_new()"]
    B --> C["dis_getopts(dis_ctx, argc, argv)"]
    C --> D["dis_initialize(dis_ctx)"]
    D --> E{"param_idx valid?"}
    E -- "no" --> F["Exit: no NTFS_FILE given"]
    E -- "yes" --> G["ntfs_file = argv[param_idx]"]
    G --> H{"access(ntfs_file, F_OK) == 0?"}
    H -- "file exists" --> I["Exit: refuse to overwrite"]
    H -- "file absent" --> J["file_main(ntfs_file, dis_ctx)"]
    J --> K["dis_destroy(dis_ctx)"]
    K --> L["return ret"]
```

Sources: [src/dislocker-file.c:155-210]()

---

## Decryption Loop — `file_main`

The core work happens in the static function `file_main` [src/dislocker-file.c:86-147](). It performs a straightforward sequential read-decrypt-write loop until the entire volume has been processed.

**Diagram: `file_main` data flow**

```mermaid
flowchart LR
    subgraph "BitLocker Volume (block device)"
        BD["encrypted sectors"]
    end
    subgraph "file_main loop"
        dislock["dislock(dis_ctx, buffer, offset, buf_size)"]
        dis_write["dis_write(fd_ntfs, buffer, buf_size)"]
    end
    subgraph "Output File (NTFS image)"
        NF["decrypted.ntfs"]
    end

    BD -->|"NB_READ_SECTOR sectors"| dislock
    dislock -->|"decrypted bytes in buffer"| dis_write
    dis_write --> NF
```

Sources: [src/dislocker-file.c:86-147]()

### Step-by-step

1. **Buffer allocation** — A heap buffer of `NB_READ_SECTOR * dis_inouts_sector_size(dis_ctx)` bytes is allocated. With the default sector size of 512 bytes this is 8 192 bytes per chunk; with 4096-byte sectors it is 65 536 bytes. [src/dislocker-file.c:101-102]()

2. **Output file creation** — `dis_open_file` wraps `open(2)` with `O_CREAT|O_RDWR|O_LARGEFILE`. On macOS and FreeBSD, `O_LARGEFILE` is defined to `0` because large-file support is the default on those platforms. [src/dislocker-file.c:41-43](), [src/dislocker-file.c:108]()

3. **Read loop** — While `offset < decrypting_size`, the loop calls `dislock()` to decrypt `buf_size` bytes starting at `offset`, then `dis_write()` to append those bytes to the output file. [src/dislocker-file.c:121-139]()

4. **Progress reporting** — After each write, the percentage complete is recalculated. If it has changed since the last update, a `\r`-overwritten status line is printed to stdout. [src/dislocker-file.c:132-138]()

5. **Cleanup** — After the loop finishes, the buffer is freed and the file descriptor is closed with `dis_close`. [src/dislocker-file.c:143-144]()

---

## Command-Line Interface

**Synopsis** (from [man/linux/dislocker-file.1:7-9]()):

```
dislocker-file [-hqrsv] [-l LOG_FILE] [-O OFFSET]
               [-V VOLUME DECRYPTMETHOD -F[N]] [--] NTFS_FILE

DECRYPTMETHOD = { -p[RECOVERY_PASSWORD] | -f BEK_FILE
                | -u[USER_PASSWORD]     | -k FVEK_FILE
                | -K VMK_FILE          | -c }
```

All flags before `--` are identical to `dislocker-fuse` (see [5.1](#5.1)) and are parsed by `dis_getopts`. The single positional argument that follows is different:

| Argument | Description |
|---|---|
| `NTFS_FILE` | Path of the file to create. Must not already exist. The decrypted NTFS image is written here. |

### Common flags

| Flag | Description |
|---|---|
| `-V VOLUME` | Path to the BitLocker-encrypted block device |
| `-p[RECOVERY_PASSWORD]` | Unlock with recovery password |
| `-u[USER_PASSWORD]` | Unlock with user password (prompts if omitted) |
| `-f BEK_FILE` | Unlock with a `.bek` startup key file |
| `-k FVEK_FILE` | Supply the FVEK directly from a file |
| `-K VMK_FILE` | Supply the VMK directly from a file |
| `-c` | Clear key (no encryption protector) |
| `-O OFFSET` | Byte offset of the BitLocker partition within the device |
| `-l LOG_FILE` | Redirect log output to a file |
| `-r` | Read-only mode |
| `-s` | Do not check volume state |
| `-v` | Increase verbosity |
| `-q` | Quiet mode |
| `-F[N]` | Number of decryption threads (`N` defaults to system CPU count) |
| `--` | Separator between Dislocker options and `NTFS_FILE` |

Sources: [man/linux/dislocker-file.1:1-46](), [src/dislocker-file.c:155-210]()

---

## Storage Requirements

The output file will be exactly as large as the encrypted BitLocker partition (reported by `dis_inouts_volume_size`). Before running `dislocker-file`, verify that the filesystem hosting `NTFS_FILE` has at least that much free space.

The tool does **not** check available space before starting. If the destination fills up mid-decryption, `dis_write` will fail silently or the OS will return an error. A comment in the source acknowledges this as a known TODO [src/dislocker-file.c:202]().

---

## Mounting the Output Image

Once `dislocker-file` finishes, the NTFS image can be mounted directly without running any Dislocker tool again. The image has no ongoing relationship with the original encrypted volume.

### Linux

```sh
# Decrypt
dislocker-file -V /dev/sda2 -p563200-557084-108284-218900-019151-415437-694144-239976 -- decrypted.ntfs

# Mount
mount -o loop decrypted.ntfs /mnt/clear

# Unmount
umount /mnt/clear
```

### macOS

```sh
# Decrypt
dislocker-file -V /dev/disk2s3 -u -- decrypted.ntfs

# Attach as block device
hdiutil attach -imagekey diskimage-class=CRawDiskImage -nomount decrypted.ntfs

# Mount (device name returned by hdiutil)
mkdir /Volumes/blah && mount -t ntfs /dev/disk3 /Volumes/blah

# Unmount
umount /Volumes/blah && hdiutil detach /dev/disk3
```

### FreeBSD

```sh
# Decrypt
dislocker-file -V /dev/ada0s2 -u -- decrypted.ntfs

# Mount (requires ntfs-3g or similar)
mount -o loop decrypted.ntfs /mnt/clear

# Unmount
umount /mnt/clear
```

Sources: [man/linux/dislocker-file.1:22-45](), [man/darwin/dislocker-file.1:22-48](), [man/freebsd/dislocker-file.1:22-45]()

---

## Relationship to Other Components

```mermaid
flowchart TD
    main["main() in dislocker-file.c"]
    dis_new["dis_new()"]
    dis_getopts["dis_getopts()"]
    dis_initialize["dis_initialize()"]
    file_main["file_main()"]
    dislock["dislock()"]
    dis_write["dis_write()"]
    dis_destroy["dis_destroy()"]
    libdislocker["libdislocker"]
    ntfs_image["NTFS image file on disk"]

    main --> dis_new
    main --> dis_getopts
    main --> dis_initialize
    main --> file_main
    main --> dis_destroy

    file_main --> dislock
    file_main --> dis_write

    dislock --> libdislocker
    dis_write --> ntfs_image
```

- `dis_new`, `dis_getopts`, `dis_initialize`, and `dis_destroy` are all provided by `libdislocker`. Their internals are documented in [4.1](#4.1).
- `dislock` performs sector-aligned decryption using the encryption stack described in [4.4](#4.4).
- `dis_write` is a common I/O wrapper also described in [4.4](#4.4).

Sources: [src/dislocker-file.c:86-210]()

---

# Page: Utility Programs

# Utility Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dislocker/xstd/xstdio.h](include/dislocker/xstd/xstdio.h)
- [man/darwin/dislocker-fuse.1](man/darwin/dislocker-fuse.1)
- [man/freebsd/dislocker-fuse.1](man/freebsd/dislocker-fuse.1)
- [man/linux/dislocker-fuse.1](man/linux/dislocker-fuse.1)
- [src/accesses/bek/bekfile.c](src/accesses/bek/bekfile.c)
- [src/dislocker-bek.c](src/dislocker-bek.c)
- [src/dislocker-metadata.c](src/dislocker-metadata.c)
- [src/xstd/xstdio.c](src/xstd/xstdio.c)

</details>



This page documents the three smaller utility programs shipped with Dislocker: `dislocker-metadata`, `dislocker-bek`, and `dislocker-find`. These tools are focused on inspection and discovery rather than decryption or mounting. For the two main decryption tools, see [dislocker-fuse](#5.1) and [dislocker-file](#5.2). For the metadata subsystem internals that these tools expose, see [Metadata Subsystem](#4.2).

---

## Overview

| Program | Source | Purpose |
|---|---|---|
| `dislocker-metadata` | `src/dislocker-metadata.c` | Print all BitLocker metadata from a volume |
| `dislocker-bek` | `src/dislocker-bek.c` | Parse and display the contents of a `.bek` USB key file |
| `dislocker-find` | `src/dislocker-find.rb` | Ruby script; scan connected disks for BitLocker signatures |

None of these tools decrypt volume data or require a key protector. `dislocker-metadata` and `dislocker-bek` are built unconditionally; `dislocker-find` requires Ruby and is controlled by the `WITH_RUBY` CMake option (see [Build System](#6)).

---

## dislocker-metadata

### Purpose

`dislocker-metadata` opens a BitLocker-encrypted volume read-only, runs the metadata parsing pipeline, and prints the volume header, BitLocker information block, full dataset, and any clear key present.

### Command-Line Interface

```
dislocker-metadata [-hov] [-V VOLUME]
```

| Option | Description |
|---|---|
| `-h` | Print help and exit |
| `-o OFFSET` | Partition byte offset within the device (base 10, default `0`) |
| `-v` | Increase verbosity from `L_INFO` to `L_DEBUG` |
| `-V VOLUME` | Path to the BitLocker volume or device node (required) |

No decryption method flag is needed. The tool works solely from the metadata headers and does not attempt to retrieve the FVEK or VMK.

Sources: [src/dislocker-metadata.c:52-62]()

### Execution Flow

**dislocker-metadata execution pipeline**

```mermaid
flowchart TD
    A["main()"] --> B["dis_open(volume_path, O_RDONLY)"]
    B --> C["dis_metadata_config_new()"]
    C --> D["dis_metadata_new(dis_meta_cfg)"]
    D --> E["dis_metadata_initialize(dis_metadata)"]
    E --> F["print_volume_header(L_INFO, dis_metadata)"]
    F --> G["print_information(L_INFO, dis_metadata)"]
    G --> H["print_data(L_INFO, dis_metadata)"]
    H --> I{"dis_metadata_has_clear_key()"}
    I -->|"yes"| J["print_one_datum(L_INFO, vmk_clear_key_datum)"]
    I -->|"no"| K["log: No clear key found"]
    J --> L["dis_close / dis_metadata_destroy"]
    K --> L
```

Sources: [src/dislocker-metadata.c:66-171]()

### Key Implementation Details

- The volume is opened with `dis_open(volume_path, O_RDONLY|O_LARGEFILE)` directly — not via the full `dis_initialize` path used by `dislocker-fuse` and `dislocker-file`.
- `dis_metadata_config_t` is populated manually: `fve_fd`, `offset`, and `readonly = 1` are set before passing to `dis_metadata_new`.
- `dis_metadata_initialize` does all the real work: reading the volume header, locating the FVE metadata blocks, and parsing the dataset. On failure it exits with `EXIT_FAILURE`.
- Four print functions are called in sequence, each writing to `L_INFO` level output:

| Function | What It Prints |
|---|---|
| `print_volume_header` | Boot sector fields, sector size, FVE offsets |
| `print_information` | `bitlocker_information_t` fields: version, state, encrypted size |
| `print_data` | All datums in the metadata dataset |
| `print_one_datum` | The VMK datum if a clear key is found |

- `dis_metadata_has_clear_key` searches the parsed dataset for an unencrypted VMK and, if found, hands back the datum pointer for display.

Sources: [src/dislocker-metadata.c:115-168]()

---

## dislocker-bek

### Purpose

`dislocker-bek` reads a `.bek` (BitLocker Encryption Key) file from a USB key, parses its internal `bitlocker_dataset_t` structure, and prints the dataset header and the external key datum it contains. It does not interact with a BitLocker volume at all.

### Command-Line Interface

```
dislocker-bek [-h] [-f file.bek]
```

| Option | Description |
|---|---|
| `-h` | Print help and exit |
| `-f FILE` | Path to the `.bek` file (required) |

Sources: [src/dislocker-bek.c:40-47]()

### Execution Flow

**dislocker-bek execution pipeline**

```mermaid
flowchart TD
    A["main()"] --> B["dis_open(filename, O_RDONLY)"]
    B --> C["get_bek_dataset(fd, &bek_dataset)"]
    C --> D["dis_close(fd)"]
    D --> E["dis_new()"]
    E --> F["dis_metadata_config_new()"]
    F --> G["dis_metadata_new(dis_meta_cfg)"]
    G --> H["dis_metadata_set_dataset(dis_metadata, bek_dataset)"]
    H --> I["print_dataset(L_INFO, dis_metadata)"]
    I --> J["print_one_datum(L_INFO, bek_dataset + 0x30)"]
    J --> K["dis_free / dis_metadata_destroy / dis_destroy"]
```

Sources: [src/dislocker-bek.c:50-134]()

### Key Implementation Details

- **`get_bek_dataset`** (defined in `src/accesses/bek/bekfile.c`) reads the `bitlocker_dataset_t` header from the file descriptor, allocates a buffer of `dataset.size` bytes, and reads the remaining datums into it. It validates that `dataset.size > sizeof(bitlocker_dataset_t)` before proceeding.
- Unlike `dislocker-metadata`, no `dis_metadata_initialize` is called. Instead, `dis_metadata_set_dataset` injects the BEK buffer directly into a freshly allocated `dis_metadata_t` object. This lets the existing `print_dataset` function work without a volume.
- The external key datum (type `DATUMS_VALUE_EXTERNAL_KEY`) starts at offset `0x30` inside the BEK dataset buffer and is printed individually via `print_one_datum`. This datum holds the GUID used to match against the VMK in a volume's metadata, as well as the nested key datum that performs the actual AES-CCM decryption.
- A `dis_context_t` is created via `dis_new()` only because `get_fvevol_fd(dis_ctx)` is used to populate `dis_meta_cfg->fve_fd`; the context itself is not initialized further.
- `dis_metadata_config_t` fields `force_block`, `offset`, and `init_stop_at` are all set to `0` since there is no volume to seek through.

Sources: [src/dislocker-bek.c:96-131](), [src/accesses/bek/bekfile.c:265-319]()

### BEK Dataset Structure

```mermaid
block-beta
    columns 1
    block:hdr["bitlocker_dataset_t header (fixed size)"]
        A["size, version, GUID, timestamp"]
    end
    block:datums["Datums (variable length)"]
        B["datum_external_t at offset 0x30\n(type: DATUMS_VALUE_EXTERNAL_KEY)\ncontains: GUID + nested datum_key_t"]
    end
```

Sources: [src/accesses/bek/bekfile.c:265-319](), [src/dislocker-bek.c:106-128]()

---

## dislocker-find

### Purpose

`dislocker-find` is an optional Ruby script that scans connected storage devices for volumes containing BitLocker signatures. It automates what would otherwise be manual `grep`/`dd` inspection to locate which partition holds an encrypted volume.

### Requirements

- Ruby must be present at build time.
- The `WITH_RUBY` CMake option must be enabled (it defaults to on when Ruby is found). See [Build System](#6) for details.

### Invocation

```
dislocker-find
```

No arguments are required. The script scans system block devices, checks each for the BitLocker signature (`-FVE-FS-` at the expected offset in the volume boot record), and prints matching device paths.

### Relationship to Other Tools

`dislocker-find` is purely a discovery aid. Once a BitLocker partition is identified, its device path is passed to `dislocker-fuse` or `dislocker-file` via the `-V` option to perform decryption.

---

## Shared Infrastructure

Both `dislocker-metadata` and `dislocker-bek` use the same logging infrastructure as the full library:

- `dis_stdio_init(verbosity, NULL)` sets the output level before any other calls.
- All messages go through `dis_printf(level, ...)` which respects the configured verbosity and prepends a timestamp and level label.
- `dis_open` / `dis_close` from the common I/O layer wrap platform-specific file open calls (see [Encryption and I/O](#4.4)).

**Shared utility entry point pattern**

```mermaid
flowchart LR
    CLI["CLI arguments"] --> Parse["getopt() loop"]
    Parse --> Init["dis_stdio_init(verbosity, NULL)"]
    Init --> Open["dis_open(path, flags)"]
    Open --> Meta["metadata or bek parse"]
    Meta --> Print["print_* functions"]
    Print --> Cleanup["dis_close / dis_metadata_destroy"]
```

Sources: [src/dislocker-metadata.c:115-118](), [src/dislocker-bek.c:83-84]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindFUSE.cmake](cmake/FindFUSE.cmake)
- [cmake/FindPackageHandleStandardArgs.cmake](cmake/FindPackageHandleStandardArgs.cmake)
- [cmake/FindPackageMessage.cmake](cmake/FindPackageMessage.cmake)
- [cmake/FindRuby.cmake](cmake/FindRuby.cmake)
- [cmake/cmake_uninstall.cmake.in](cmake/cmake_uninstall.cmake.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/dislocker.bb](src/dislocker.bb)
- [src/dislocker.rb](src/dislocker.rb)
- [src/mbed_install.sh](src/mbed_install.sh)

</details>



This page documents the CMake build system used to compile and install Dislocker: its file layout, version derivation, dependency discovery, compiler flags, installation targets, CI pipeline, and platform-specific packaging. For information about installing the resulting binaries as an end user, see the Installation page ([2](#2)). For the tools that are produced by this build, see User Tools ([5](#5)).

---

## Overview

Dislocker uses CMake (minimum version 3.5) as its build system. The build is split across two `CMakeLists.txt` files:

| File | Role |
|---|---|
| [CMakeLists.txt:1-59]() | Top-level: sets version, author, Git metadata, delegates to `src/` |
| [src/CMakeLists.txt:1-290]() | Source-level: defines all compiler flags, finds dependencies, declares all targets |

Custom CMake modules live in the `cmake/` directory:

| File | Role |
|---|---|
| [cmake/FindFUSE.cmake]() | Locates FUSE3 via `pkg-config` |
| [cmake/FindMbedTLS.cmake]() | Locates MbedTLS (version 3 required) |
| [cmake/FindRuby.cmake]() | Locates Ruby interpreter and development headers |
| [cmake/FindPackageHandleStandardArgs.cmake]() | Standard result reporting for `find_package` |
| [cmake/FindPackageMessage.cmake]() | Deduplication helper for find-package status messages |
| [cmake/cmake_uninstall.cmake.in]() | Template for the `uninstall` target |

**Build flow diagram:**

```mermaid
flowchart TD
    TL["CMakeLists.txt\n(top-level)"]
    SRC["src/CMakeLists.txt"]
    MODS["cmake/ modules"]
    TL -->|"add_subdirectory"| SRC
    SRC -->|"find_package(MbedTLS)"| MODS
    SRC -->|"find_package(FUSE)"| MODS
    SRC -->|"find_package(Ruby)"| MODS
    SRC -->|"add_library"| LIB["libdislocker (SHARED)"]
    SRC -->|"add_executable"| BINS["dislocker-fuse\ndislocker-file\ndislocker-metadata\ndislocker-bek\ndislocker-find"]
    BINS -->|"target_link_libraries"| LIB
```

Sources: [CMakeLists.txt:1-59](), [src/CMakeLists.txt:1-30]()

---

## Version Numbering

The version is defined statically in [CMakeLists.txt:44-47]():

```
VERSION_MAJOR = 0
VERSION_MINOR = 7
VERSION_RELEASE = 3
VERSION = "0.7.3"
```

At configure time, CMake also queries Git for additional debug version metadata. If `git` is found on `PATH`, the following two commands are run [CMakeLists.txt:27-40]():

- `git rev-parse --abbrev-ref HEAD` → `GIT_RELEASE_BRANCH`
- `git log -n 1 --pretty=format:%t` → `GIT_RELEASE_COMMIT`

These are combined and passed to the compiler as `-DVERSION_DBG="<branch>:<commit>"`.

The shared library version is applied via `set_target_properties` using `VERSION` and `SOVERSION` [src/CMakeLists.txt:205]():

```
SOVERSION = "<MAJOR>.<MINOR>"   e.g. "0.7"
VERSION   = "0.7.3"
```

Sources: [CMakeLists.txt:25-47](), [src/CMakeLists.txt:205]()

---

## Preprocessor Definitions

The following `-D` definitions are set unconditionally for all compiled sources [src/CMakeLists.txt:31-45]():

| Definition | Value |
|---|---|
| `PROGNAME` | `"dislocker"` (from `PROJECT_NAME`) |
| `AUTHOR` | `"Romain Coltel"` |
| `VERSION` | `"0.7.3"` |
| `_FILE_OFFSET_BITS` | `64` (enables large file support) |
| `__OS` | `CMAKE_SYSTEM_NAME` (e.g. `"Linux"`) |
| `__LINUX` / `__DARWIN` / `__FREEBSD` | Set from uppercased system name |
| `__ARCH` | `"x86_64"` or `"x86"` |
| `__ARCH_X86_64` or `__ARCH_X86` | Architecture guard macro |

In debug builds, `DEBUG` and `__DIS_CORE_DUMPS` are additionally defined [src/CMakeLists.txt:86]().

Sources: [src/CMakeLists.txt:31-86]()

---

## CMake Options and Variables

### User-Configurable Options

| Variable | Type | Default | Meaning |
|---|---|---|---|
| `WITH_FUSE` | `option` (bool) | `ON` | Enable FUSE support; required for `dislocker-fuse` |
| `WITH_RUBY` | `STRING` | `"AUTO"` | Enable Ruby bindings: `ON`, `OFF`, or `AUTO` |
| `WARN_FLAGS` | `STRING` | `"-Wall -Wextra"` | Compiler warning flags |
| `HARDEN_FLAGS` | `STRING` | see below | Security hardening flags |
| `CFLAGS` | environment | — | Appended to `CMAKE_C_FLAGS` if set |
| `RPM_OPT_FLAGS` / `RPM_LD_FLAGS` | environment | — | For RPM-based packaging integration |
| `LIB_INSTALL_DIR` / `libdir` | path | `${prefix}/lib[64]` | Library installation directory |
| `bindir` | path | `${prefix}/bin` | Binary installation directory |
| `mandir` | path | `${prefix}/share/man` | Man page installation directory |

### `WITH_RUBY` Logic

[src/CMakeLists.txt:125-141]() shows three behaviors:

- `OFF` — Ruby bindings are skipped; `ruby.c` is excluded from `SOURCES`.
- `ON` — Ruby is required; CMake aborts if not found.
- `AUTO` (default) — Ruby is detected; bindings are silently disabled if not found.

### `WITH_FUSE` Logic

[src/CMakeLists.txt:146-160]() — `WITH_FUSE` defaults to `ON`. If FUSE cannot be found and `WITH_FUSE=ON`, CMake aborts with a fatal error. When `WITH_FUSE=OFF`, the `dislocker-fuse` target is not built.

Sources: [src/CMakeLists.txt:68-161]()

---

## Compiler Flags

### Warning Flags

Set via `WARN_FLAGS`, defaulting to `-Wall -Wextra` [src/CMakeLists.txt:68-70](). On Linux/FreeBSD, `-Wconversion` is added [src/CMakeLists.txt:97]().

### Hardening Flags

`HARDEN_FLAGS` defaults to [src/CMakeLists.txt:71-73]():

```
-fstack-protector -fstrict-aliasing -D_FORTIFY_SOURCE=2 -O1
```

All sources also receive `-fPIC` [src/CMakeLists.txt:75]().

### Linker Hardening

Applied conditionally per compiler [src/CMakeLists.txt:103-109]():

| Compiler | Extra flags |
|---|---|
| GCC (`CMAKE_COMPILER_IS_GNUCC`) | `-Wl,-z,now -Wl,-z,relro` |
| Clang | `-Qunused-arguments` |
| Other | Warning message only |

Binaries (not the shared library) are built with `-pie -fPIE` via `LINK_FLAGS` [src/CMakeLists.txt:223,238,250,256]().

### macOS-Specific Flags

On Darwin [src/CMakeLists.txt:89-101]():
- `CMAKE_FIND_FRAMEWORK` is set to `Last` to prevent system frameworks shadowing installed libraries.
- The shared linker flag `-Wl,-bind_at_load` is added.
- `iconv` is added to the link libraries.

### FreeBSD-Specific

`/usr/local/lib` is added to `link_directories` [src/CMakeLists.txt:99]().

**Compiler flags composition diagram:**

```mermaid
flowchart LR
    BASE["-fPIC"]
    WARN["WARN_FLAGS\n-Wall -Wextra"]
    HARDEN["HARDEN_FLAGS\n-fstack-protector\n-D_FORTIFY_SOURCE=2\n-O1"]
    GCC["-Wl,-z,now\n-Wl,-z,relro"]
    CLANG["-Qunused-arguments"]
    EXTRA["CFLAGS / RPM_OPT_FLAGS"]
    CMAKE_C_FLAGS["CMAKE_C_FLAGS"]
    BASE --> CMAKE_C_FLAGS
    WARN --> CMAKE_C_FLAGS
    HARDEN --> CMAKE_C_FLAGS
    GCC -->|"if GNUCC"| CMAKE_C_FLAGS
    CLANG -->|"if Clang"| CMAKE_C_FLAGS
    EXTRA --> CMAKE_C_FLAGS
```

Sources: [src/CMakeLists.txt:68-115]()

---

## Dependency Discovery

### MbedTLS

[src/CMakeLists.txt:121-122]() calls `find_package(MbedTLS 3 REQUIRED)`. This is handled by `cmake/FindMbedTLS.cmake`. On success, the import target `MbedTLS::mbedcrypto` is added to the link libraries. Version 3 is the minimum required; the build fails if not found.

### FUSE

[cmake/FindFUSE.cmake]() uses `pkg_check_modules(FUSE REQUIRED fuse3)` — it delegates entirely to `pkg-config`. The following variables are populated:

- `FUSE_INCLUDE_DIRS`
- `FUSE_LIBRARIES`
- `FUSE_LIBRARY_DIRS`
- `FUSE_FOUND`

[src/CMakeLists.txt:149-157]() then uses these to set up include directories and link libraries.

### Ruby

[cmake/FindRuby.cmake]() searches for the `ruby` executable (covering versions 1.8–2.7 via names like `ruby2.7`, `ruby27`, etc.), then interrogates `RbConfig::CONFIG` to find:

- `Ruby_ARCH_DIR` / `Ruby_HDR_DIR` — header locations
- `Ruby_POSSIBLE_LIB_DIR` — library search path
- `Ruby_LIBRARY` — the actual `.so`/`.dylib`

The `_RUBY_VALIDATE_INTERPRETER` function [cmake/FindRuby.cmake:188-225]() validates that the discovered executable runs and reports the expected version.

`FIND_PACKAGE_HANDLE_STANDARD_ARGS` from [cmake/FindPackageHandleStandardArgs.cmake]() is invoked at the end of `FindRuby.cmake` [cmake/FindRuby.cmake:477-479]() to set `RUBY_FOUND` and emit a standard status message via [cmake/FindPackageMessage.cmake]().

**Dependency discovery flow:**

```mermaid
flowchart TD
    SRC["src/CMakeLists.txt"]

    SRC -->|"find_package(MbedTLS 3 REQUIRED)"| FM["cmake/FindMbedTLS.cmake"]
    FM -->|"sets MbedTLS::mbedcrypto"| LIB["libdislocker"]

    SRC -->|"find_package(FUSE)"| FF["cmake/FindFUSE.cmake"]
    FF -->|"pkg_check_modules(fuse3)"| PC["pkg-config"]
    PC -->|"FUSE_LIBRARIES\nFUSE_INCLUDE_DIRS"| LIB

    SRC -->|"find_package(Ruby)"| FR["cmake/FindRuby.cmake"]
    FR -->|"find_program ruby"| RUBY["ruby executable"]
    RUBY -->|"RbConfig::CONFIG queries"| FR
    FR -->|"FIND_PACKAGE_HANDLE_STANDARD_ARGS"| FPHSA["cmake/FindPackageHandleStandardArgs.cmake"]
    FPHSA -->|"RUBY_FOUND"| SRC
```

Sources: [cmake/FindFUSE.cmake](), [cmake/FindRuby.cmake:1-491](), [cmake/FindPackageHandleStandardArgs.cmake](), [src/CMakeLists.txt:118-161]()

---

## Source Files and Targets

### Library Sources

The `SOURCES` variable [src/CMakeLists.txt:53-66]() lists all C files compiled into `libdislocker`:

| Module group | Files |
|---|---|
| Core | `dislocker.c`, `common.c`, `config.c` |
| Extended stdlib | `xstd/xstdio.c`, `xstd/xstdlib.c` |
| Metadata | `metadata/datums.c`, `metadata/metadata.c`, `metadata/vmk.c`, `metadata/fvek.c`, `metadata/extended_info.c`, `metadata/guid.c`, `metadata/print_metadata.c` |
| Access methods | `accesses/stretch_key.c`, `accesses/accesses.c`, `accesses/rp/recovery_password.c`, `accesses/user_pass/user_pass.c`, `accesses/bek/bekfile.c` |
| Encryption | `encryption/encommon.c`, `encryption/decrypt.c`, `encryption/encrypt.c`, `encryption/diffuser.c`, `encryption/crc32.c`, `encryption/aes-xts.c` |
| NTFS utilities | `ntfs/clock.c`, `ntfs/encoding.c` |
| I/O | `inouts/inouts.c`, `inouts/prepare.c`, `inouts/sectors.c` |
| Ruby (conditional) | `ruby.c` (added when `RUBY_FOUND`) |

### Build Targets

**Targets diagram (mapping target names to source files and output artifacts):**

```mermaid
flowchart LR
    SOURCES["SOURCES list\n(25 C files)"]
    RUBY_C["ruby.c\n(conditional)"]

    SOURCES --> LIB["add_library: dislocker SHARED\n→ libdislocker.so / .dylib"]
    RUBY_C -->|"if RUBY_FOUND"| LIB
    LIB -->|"APPLE only"| BUNDLE["add_library: dislocker_bundle MODULE\n→ dislocker.bundle"]

    LIB --> FUSE["add_executable: dislocker-fuse\n(if FUSE_FOUND)\nFUSE_USE_VERSION=314"]
    LIB --> FILE["add_executable: dislocker-file"]
    LIB --> META["add_executable: dislocker-metadata"]
    LIB --> BEK["add_executable: dislocker-bek"]
    RUBYSCRIPT["dislocker-find.rb.in\n→ dislocker-find.rb\n→ dislocker-find"] -->|"configure_file + custom_target\n(if RUBY_FOUND)"| FIND["add_custom_target: dislocker-find"]
```

Sources: [src/CMakeLists.txt:203-277]()

### Man Pages

Each binary target has a `POST_BUILD` custom command that gzip-compresses the relevant man page from `man/<osname>/` into `${CMAKE_BINARY_DIR}/man/` [src/CMakeLists.txt:224-232](). The compressed pages are then installed to `${mandir}/man1`.

After installing `dislocker-fuse`, a symlink `dislocker` → `dislocker-fuse` is created in both `${bindir}` and `${mandir}/man1` [src/CMakeLists.txt:231-232]().

---

## RPATH Configuration

[src/CMakeLists.txt:191-200]() configures RPATH so that installed binaries can locate `libdislocker` without requiring `LD_LIBRARY_PATH`:

| Setting | Value |
|---|---|
| `CMAKE_SKIP_BUILD_RPATH` | `FALSE` — RPATH is embedded during build |
| `CMAKE_BUILD_WITH_INSTALL_RPATH` | `FALSE` — build RPATH ≠ install RPATH |
| `CMAKE_INSTALL_RPATH_USE_LINK_PATH` | `TRUE` — linker paths added to install RPATH |
| `CMAKE_INSTALL_RPATH` | Set to `${libdir}` if it is not a system-implicit directory |

CMake policy `CMP0042` is set to `NEW` to handle macOS `@rpath` correctly [src/CMakeLists.txt:191-193]().

Sources: [src/CMakeLists.txt:190-200]()

---

## Installation Targets

| Target type | CMake call | Default destination |
|---|---|---|
| Shared library | `install(TARGETS dislocker LIBRARY ...)` | `${libdir}` (e.g. `/usr/local/lib`) |
| macOS bundle | `install(TARGETS dislocker_bundle ...)` | `${libdir}` |
| Binaries | `install(TARGETS <bin> RUNTIME ...)` | `${bindir}` (e.g. `/usr/local/bin`) |
| Man pages | `install(FILES <bin>.1.gz ...)` | `${mandir}/man1` |
| Ruby script | `install(PROGRAMS dislocker-find ...)` | `${bindir}` |

The `libdir` is determined with a fallback chain [src/CMakeLists.txt:171-185]():
1. Use `LIB_INSTALL_DIR` if set (for RPM/BitBake).
2. Use `libdir` if set.
3. Use `${prefix}/lib64` if that directory exists.
4. Fall back to `${prefix}/lib`.

An `uninstall` target is generated from [cmake/cmake_uninstall.cmake.in](), which reads `install_manifest.txt` and removes each listed file.

Sources: [src/CMakeLists.txt:162-232](), [cmake/cmake_uninstall.cmake.in]()

---

## CI Pipeline

The Travis CI configuration [.travis.yml]() defines a build matrix across compilers and OS images:

| OS | Image | Compilers |
|---|---|---|
| Linux | Ubuntu Focal | clang, gcc |
| Linux | Ubuntu Bionic | clang, gcc |
| Linux | Ubuntu Xenial | clang, gcc |
| macOS | Xcode 11.6 | clang, gcc |

### `before_install` steps

| Platform | Commands |
|---|---|
| Linux | `apt-get install libfuse-dev ruby-dev libmbedtls-dev` |
| macOS | `brew install macfuse`, then `./src/mbed_install.sh` |

`src/mbed_install.sh` [src/mbed_install.sh]() handles the case where Homebrew has an old MbedTLS 2.0.0 — it clones the ARM MbedTLS repository, checks out `mbedtls-2.0.0`, cherry-picks a required patch, builds, and installs from source.

### `install` steps

| Platform | CMake invocation |
|---|---|
| Linux | `cmake .` |
| macOS | `cmake . -DCMAKE_C_COMPILER=/usr/bin/clang` |

Followed by `make VERBOSE=1` and `sudo make install` on both.

### `script` step

Runs the `travis-test` custom target [src/CMakeLists.txt:282-289](), which invokes each binary with `-h` and checks that the `dislocker` man page is accessible:

```
dislocker-fuse -h
dislocker-file -h
dislocker-metadata -h
dislocker-bek -h
dislocker-find -h
man -w dislocker
```

Sources: [.travis.yml](), [src/CMakeLists.txt:282-289](), [src/mbed_install.sh]()

---

## Platform-Specific Packaging

### Homebrew Formula

[src/dislocker.rb]() is a Homebrew formula that packages version 0.7.2:

```
depends_on 'mbedtls'
depends_on 'cmake'
# osxfuse installed separately as a cask
```

The `install` block runs the standard `cmake` / `make` / `make install` sequence using `std_cmake_args`. The OSXFUSE dependency is intentionally excluded from the formula (must be installed via `brew install --cask macfuse`).

### BitBake Recipe

[src/dislocker.bb]() is a Yocto/OpenEmbedded recipe for use in embedded Linux builds. Key fields:

| Field | Value |
|---|---|
| `DEPENDS` | `mbedtls fuse` |
| `inherit` | `cmake` |
| `EXTRA_OECMAKE` | `-DLIB_INSTALL_DIR=${baselib}` |
| Source | `https://github.com/Aorimn/dislocker/archive/v${PV}.tar.gz` |

The `LIB_INSTALL_DIR` override ensures the library lands in the correct multilib path for the target architecture.

Sources: [src/dislocker.rb](), [src/dislocker.bb]()