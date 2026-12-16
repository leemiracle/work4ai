<!-- source: DeepWiki mcp.deepwiki.com · repo Aorimn/dislocker · page 1 Overview · fetched 2026-11-16 -->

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

