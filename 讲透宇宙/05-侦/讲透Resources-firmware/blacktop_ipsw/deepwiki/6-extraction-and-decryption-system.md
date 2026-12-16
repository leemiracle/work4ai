<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 6 Extraction and Decryption System · fetched 2026-11-16 -->

# Extraction and Decryption System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/download/download_ipsw.go](cmd/ipsw/cmd/download/download_ipsw.go)
- [cmd/ipsw/cmd/download/download_ota.go](cmd/ipsw/cmd/download/download_ota.go)
- [cmd/ipsw/cmd/extract.go](cmd/ipsw/cmd/extract.go)
- [internal/commands/extract/extract.go](internal/commands/extract/extract.go)
- [internal/utils/utils.go](internal/utils/utils.go)
- [pkg/dyld/extract.go](pkg/dyld/extract.go)

</details>



The Extraction and Decryption System is a core subsystem of `ipsw` responsible for retrieving, decrypting, and extracting firmware components, encrypted archives, disk images, and shared caches from Apple IPSW and OTA packages. It coordinates command-line flags, configuration structures, cryptographic decryption pipelines, and cross-platform file mounting to provide seamless access to internal firmware structures.

For details on specific extraction workflows and command usage, see [Extraction Commands and Workflows](#6.1). For AEA encryption internals, see [AEA1 Encryption and Decryption](#6.2). For DMG handling, see [DMG Mounting and File Access](#6.3). For specialized component extractions, see [Kernelcache Extraction and Processing](#6.4), [Dyld Shared Cache Extraction](#6.5), and [Firmware Component Extraction](#6.6). For pattern searching, see [Pattern Matching and Search](#6.7), and for binary entitlements, see [Entitlements Extraction and Database](#6.8).

---

## System Architecture and Code Entity Mapping

The extraction architecture centers around `extract.Config`, which orchestrates component extraction based on user flags, IPSW metadata, and remote or local archive sources [internal/commands/extract/extract.go:67-120](). The following diagram bridges natural language concepts to the precise Go code entities implementing them across packages.

Title: "Extraction System Code Entity Mapping"
```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["extractCmd<br/>(cmd/ipsw/cmd/extract.go)"]
    end
    
    subgraph "Orchestration Layer"
        CONFIG["extract.Config<br/>(internal/commands/extract/extract.go)"]
        INFO["info.Info<br/>(pkg/info)"]
    end
    
    subgraph "Decryption & Parsing"
        AEA["aea.Decrypt()<br/>(pkg/aea/decrypt.go)"]
        IMG4["img4.DecryptPayload()<br/>(pkg/img4)"]
        KERNEL["kernelcache.ParseImg4Data()<br/>(pkg/kernelcache)"]
        DYLD["dyld.DscExtractionPlan()<br/>(pkg/dyld/extract.go)"]
    end
    
    subgraph "File System & Mounts"
        MOUNT["utils.MountDMG()<br/>(internal/utils/macos.go)"]
        SEARCH["utils.SearchZip()<br/>(internal/utils)"]
    end
    
    CLI --> CONFIG
    CONFIG --> INFO
    CONFIG --> AEA
    CONFIG --> IMG4
    CONFIG --> KERNEL
    CONFIG --> DYLD
    CONFIG --> MOUNT
    CONFIG --> SEARCH
```
Sources: [cmd/ipsw/cmd/extract.go:39-107](), [internal/commands/extract/extract.go:67-120](), [pkg/dyld/extract.go:124-153]()

---

## 6.1 Extraction Commands and Workflows

The `extract` command group provides a unified interface (`ipsw extract` or aliases `e`, `ex`) supporting local files, remote URLs via HTTP range requests, and OTA archives [cmd/ipsw/cmd/extract.go:110-112](). Configurations are encapsulated in `extract.Config` [internal/commands/extract/extract.go:67-120](), handling flags such as `--kernel`, `--dyld`, `--dtree`, `--dmg`, `--iboot`, `--sep`, `--sptm`, `--exclave`, and `--pattern` [cmd/ipsw/cmd/extract.go:42-60]().

For detailed command structures, option combinations, remote extraction strategies, and end-to-end user workflows, see [Extraction Commands and Workflows](#6.1).
Sources: [cmd/ipsw/cmd/extract.go:42-107](), [internal/commands/extract/extract.go:67-120]()

---

## 6.2 AEA1 Encryption and Decryption

Modern Apple Encrypted Archives (`.aea`) secure DMG payloads and OTA update components using Apple's proprietary archive format. The decryption subsystem handles HPKE key unwrapping, HKDF key derivation, cluster metadata parsing, and parallelized AES-CTR decryption of compressed segments [pkg/aea/decrypt.go:5-30](). It integrates with fallback key sources such as local PEM databases and Apple Wiki key lookups.

For deep dives into the Apple Encrypted Archive format specification, HPKE unwrapping steps, FCS key management, and decryption pipeline internals, see [AEA1 Encryption and Decryption](#6.2).
Sources: [pkg/aea/decrypt.go:5-30](), [internal/commands/extract/extract.go:157-172]()

---

## 6.3 DMG Mounting and File Access

Disk Image (`.dmg`) files contained within IPSWs store the root filesystems (`FileSystem.dmg`), system services (`SystemOS.dmg`), and application environments. The mounting engine (`utils.MountDMG`) abstracts cross-platform file access, utilizing `hdiutil` natively on macOS and `apfs-fuse` or loop devices on Linux [internal/utils/macos.go:188-207](). It also covers the `disk` subcommand group (`dmg`, `apfs`, `hfs`).

For comprehensive information on DMG handling, cross-platform mounting strategies, and APFS/HFS filesystem traversal, see [DMG Mounting and File Access](#6.3).
Sources: [internal/utils/macos.go:188-207](), [pkg/dyld/extract.go:84-115]()

---

## 6.4 Kernelcache Extraction and Processing

Kernelcache binaries are delivered inside IMG4/IM4P containers, often encrypted and compressed using LZFSE or LZSS algorithms. The kernelcache extraction pipeline locates the correct kernel for target devices using `info.Info` metadata, unwraps IM4P containers, applies decryption keys when available, decompresses payloads, and handles device-specific filtering [internal/commands/extract/extract.go:157-172]().

For technical details on IMG4 container unwrapping, LZFSE/LZSS decompression routines, and device filtering logic, see [Kernelcache Extraction and Processing](#6.4).
Sources: [internal/commands/extract/extract.go:44-53](), [internal/commands/extract/extract.go:157-172]()

---

## 6.5 Dyld Shared Cache Extraction

The `dyld_shared_cache` files contain pre-linked dynamic libraries for iOS, macOS, and companion operating systems. Extracting them requires parsing build manifests, mounting appropriate OS or Cryptex DMGs (such as `SystemOS` and `RosettaOS` cryptexes for macOS 15+), and executing architecture-specific extraction plans via `dyld.DscExtractionPlan()` [pkg/dyld/extract.go:124-153]().

For instructions on extracting `dyld_shared_cache` across different IPSW types, handling macOS cryptex volumes, and managing multi-architecture extraction steps, see [Dyld Shared Cache Extraction](#6.5).
Sources: [pkg/dyld/extract.go:57-153](), [pkg/dyld/extract.go:84-115]()

---

## 6.6 Firmware Component Extraction

Beyond kernels and shared caches, IPSWs contain numerous specialized firmware components vital to hardware bring-up and security. These include bootloaders (`iBoot`), Secure Enclave processors (`SEP`), System Software Trusted Monitors (`SPTM` and `TXM`), Exclave bundles, DeviceTree descriptions, IM4P keybags, trustcaches, and auxiliary processor firmwares (`AOP`, `DCP`, `GPU`, `ANE`).

For specifications on extracting and decrypting specific hardware firmware images and security bundles, see [Firmware Component Extraction](#6.6).
Sources: [cmd/ipsw/cmd/extract.go:48-53](), [internal/commands/extract/extract.go:129-154]()

---

## 6.7 Pattern Matching and Search

When extracting arbitrary files or searching for specific assets across large IPSW archives and mounted DMGs, `ipsw` provides regex-based pattern matching capabilities [cmd/ipsw/cmd/extract.go:59](). The pattern engine scans zip file entries or traverses mounted filesystem hierarchies to filter and copy matching files [internal/utils/utils.go:191-224]().

For details on regex-based file extraction, DMG searching parameters, and filtering options, see [Pattern Matching and Search](#6.7).
Sources: [cmd/ipsw/cmd/extract.go:59](), [internal/utils/utils.go:191-224]()

---

## 6.8 Entitlements Extraction and Database

Binaries within IPSW archives and shared caches contain XML/plist entitlements granting security capabilities and sandbox permissions. The entitlements subsystem extracts these entitlements from Mach-O binaries, generates searchable databases, supports diffing between versions, integrates with Supabase backends, and provides entitlement cross-references (`ent xrefs`) to locate entitlement-check callsites.

For an overview of binary entitlements extraction, database storage, diffing workflows, and xref analysis, see [Entitlements Extraction and Database](#6.8).
Sources: [cmd/ipsw/cmd/extract.go:39-107]()

---

