<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 21 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/device_tree.go](cmd/ipsw/cmd/device_tree.go)
- [cmd/ipsw/cmd/download/download_ota_json.go](cmd/ipsw/cmd/download/download_ota_json.go)
- [cmd/ipsw/cmd/download/download_ota_test.go](cmd/ipsw/cmd/download/download_ota_test.go)
- [cmd/ipsw/cmd/dyld/dyld_extract.go](cmd/ipsw/cmd/dyld/dyld_extract.go)
- [cmd/ipsw/cmd/img4/img4_create.go](cmd/ipsw/cmd/img4/img4_create.go)
- [cmd/ipsw/cmd/img4/img4_extract.go](cmd/ipsw/cmd/img4/img4_extract.go)
- [cmd/ipsw/cmd/img4/img4_im4m.go](cmd/ipsw/cmd/img4/img4_im4m.go)
- [cmd/ipsw/cmd/img4/img4_im4p.go](cmd/ipsw/cmd/img4/img4_im4p.go)
- [cmd/ipsw/cmd/img4/img4_im4r.go](cmd/ipsw/cmd/img4/img4_im4r.go)
- [cmd/ipsw/cmd/img4/img4_info.go](cmd/ipsw/cmd/img4/img4_info.go)
- [cmd/ipsw/cmd/info.go](cmd/ipsw/cmd/info.go)
- [hack/extras/Dyld.bt](hack/extras/Dyld.bt)
- [internal/download/asset_sets.go](internal/download/asset_sets.go)
- [internal/download/asset_sets_test.go](internal/download/asset_sets_test.go)
- [internal/download/data/audiences.gz](internal/download/data/audiences.gz)
- [internal/download/data/audiences.json](internal/download/data/audiences.json)
- [internal/download/ota.go](internal/download/ota.go)
- [internal/download/ota_records.go](internal/download/ota_records.go)
- [internal/download/ota_records_test.go](internal/download/ota_records_test.go)
- [internal/download/ota_test.go](internal/download/ota_test.go)
- [pkg/devicetree/devicetree.go](pkg/devicetree/devicetree.go)
- [pkg/devicetree/image.go](pkg/devicetree/image.go)
- [pkg/devicetree/pmgr.go](pkg/devicetree/pmgr.go)
- [pkg/devicetree/props.go](pkg/devicetree/props.go)
- [pkg/devicetree/props_test.go](pkg/devicetree/props_test.go)
- [pkg/dyld/file.go](pkg/dyld/file.go)
- [pkg/dyld/file_test.go](pkg/dyld/file_test.go)
- [pkg/dyld/format.go](pkg/dyld/format.go)
- [pkg/dyld/image.go](pkg/dyld/image.go)
- [pkg/dyld/image_test.go](pkg/dyld/image_test.go)
- [pkg/dyld/mmap_unix_test.go](pkg/dyld/mmap_unix_test.go)
- [pkg/dyld/objc.go](pkg/dyld/objc.go)
- [pkg/dyld/symbols.go](pkg/dyld/symbols.go)
- [pkg/dyld/types.go](pkg/dyld/types.go)
- [pkg/dyld/types_test.go](pkg/dyld/types_test.go)
- [pkg/dyld/utils.go](pkg/dyld/utils.go)
- [pkg/dyld/utils_test.go](pkg/dyld/utils_test.go)
- [pkg/img4/img4.go](pkg/img4/img4.go)
- [pkg/img4/img4_test.go](pkg/img4/img4_test.go)
- [pkg/img4/payload.go](pkg/img4/payload.go)
- [pkg/img4/payload_retype_test.go](pkg/img4/payload_retype_test.go)
- [pkg/img4/payload_test.go](pkg/img4/payload_test.go)
- [pkg/info/info.go](pkg/info/info.go)
- [pkg/kernelcache/kernelcache.go](pkg/kernelcache/kernelcache.go)
- [pkg/ota/types/asset.go](pkg/ota/types/asset.go)
- [pkg/ota/types/device_map.go](pkg/ota/types/device_map.go)
- [pkg/plist/build_manifest.go](pkg/plist/build_manifest.go)
- [pkg/plist/plist.go](pkg/plist/plist.go)
- [pkg/plist/restore.go](pkg/plist/restore.go)
- [www/docs/cli/ipsw/img4/create.md](www/docs/cli/ipsw/img4/create.md)

</details>



This wiki page defines codebase-specific terms, technical jargon, abbreviations, and domain concepts used throughout the `ipsw` project, accompanied by precise code pointers, architectural mappings, and data flow diagrams.

---

## Core Firmware Concepts

### IPSW (iPhone Software)
The standard Apple device firmware update package. It is a ZIP archive containing the Operating System DMG, the **Kernelcache**, the **BuildManifest**, and various firmware components for co-processors.
- **Implementation**: Managed primarily via the `info` package which parses the archive's metadata and the `BuildManifest.plist`.
- **Code Pointer**: [pkg/info/info.go:31-35]()

Sources: [pkg/info/info.go:31-35]()

### OTA (Over-The-Air)
Incremental or full system updates delivered via Apple's MobileAsset service. Unlike IPSWs, OTAs often use specialized payload formats like `pbzx` or `YAA1`.
- **Implementation**: Handled by the OTA discovery logic and queried via the **Pallas** API endpoints [internal/download/ota.go:38-38](). The `Ota` struct encapsulates the OTA metadata and assets [internal/download/ota.go:79-85]().
- **Code Pointer**: [internal/download/ota.go:79-85]()

Sources: [internal/download/ota.go:38-85]()

### dyld_shared_cache (DSC)
A massive binary blob containing almost all system frameworks and libraries (dylibs) pre-linked into a single file to improve performance. Modern versions (`dyld4`) use a multi-cache architecture with `.symbols` sub-caches and UUID-based indexing [pkg/dyld/file.go:180-242]().
- **Implementation**: Represented by the `File` struct in the `dyld` package. It manages multiple sub-caches, memory mappings, and symbol tables keyed by UUID [pkg/dyld/file.go:69-117](). The `CacheHeader` struct defines the overall structure of the shared cache [pkg/dyld/types.go:128-157]().
- **Code Pointer**: [pkg/dyld/file.go:69-117]()

Sources: [pkg/dyld/file.go:69-242](), [pkg/dyld/types.go:128-157]()

### Kernelcache
A Mach-O binary containing the XNU kernel and all linked Kernel Extensions (KEXTs). It is typically wrapped in an **IMG4** container and compressed using LZFSE or LZSS.
- **Implementation**: Parsed and decompressed using the `kernelcache` package via `ParseImg4Data` [pkg/kernelcache/kernelcache.go:111-141]() and decompression pipelines. The `CompressedCache` struct holds the raw compressed data [pkg/kernelcache/kernelcache.go:30-35]().
- **Code Pointer**: [pkg/kernelcache/kernelcache.go:29-36](), [pkg/kernelcache/kernelcache.go:111-141]()

Sources: [pkg/kernelcache/kernelcache.go:29-36](), [pkg/kernelcache/kernelcache.go:111-141]()

---

## Data Structures and Formats

### IMG4 / IM4P / IM4M / IM4R
Apple's Image4 container format used for verifying and delivering firmware components.
- **IMG4**: The full ASN.1 container including payload, manifest, and restore information [pkg/img4/img4.go:159-163]().
- **IM4P (Payload)**: The actual binary data payload (e.g., kernel, iBoot). Represented by `img4.Payload` [pkg/img4/payload.go:1-20]().
- **IM4M (Manifest)**: The signature/manifest containing hashes and personalization data (SHSH). Represented by `img4.Manifest` [pkg/img4/manifest.go:1-20]().
- **IM4R (Recovery)**: A recovery-specific variant of the Image4 format containing recovery-related properties. Represented by `img4.Recovery` [pkg/img4/recovery.go:1-20]().

Sources: [pkg/img4/img4.go:159-163]()

### AEA (Apple Encrypted Archive)
A high-performance encrypted archive format used by Apple for certain firmware files. `ipsw` uses the `aea` package to decrypt these using **FCS Keys**.
- **Implementation**: The decryption logic handles HPKE key unwrapping using private keys.
- **Code Pointer**: [pkg/aea/decrypt.go:1-20]()

Sources: [pkg/aea/decrypt.go:1-20]()

### Pallas
The internal name for Apple's MobileAsset v2 API used to query for available OTA updates.
- **Implementation**: The discovery logic uses `AssetAudience` IDs to filter results via the `gdmf.apple.com` endpoint [internal/download/ota.go:38-38](). The `pallasRequest` struct defines the request payload [internal/download/ota.go:106-123]().
- **Code Pointer**: [internal/download/ota.go:38-38]()

Sources: [internal/download/ota.go:38-38](), [internal/download/ota.go:106-123]()

---

## System Entities Mapping

### Firmware & Cache Entity Mappings
The following diagram bridges natural language firmware concepts to the specific Go structs and files that implement them in `ipsw`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A_IPSW_Archive["IPSW Archive"]
        B_Shared_Cache["Shared Cache"]
        C_Kernel["Kernel"]
        D_Encrypted_Archive["Encrypted Archive"]
    end

    subgraph CodeEntitySpace
        A1_Info["pkg/info.Info"]
        B1_DyldFile["pkg/dyld.File"]
        C1_KernelPkg["pkg/kernelcache"]
        D1_AEAPkg["pkg/aea"]
        
        A2_BuildManifest["pkg/plist.BuildManifest"]
        B2_CacheHeader["pkg/dyld.CacheHeader"]
        C2_CompressedCache["pkg/kernelcache.CompressedCache"]
    end

    A_IPSW_Archive --- A1_Info
    A1_Info --> A2_BuildManifest
    B_Shared_Cache --- B1_DyldFile
    B1_DyldFile --> B2_CacheHeader
    C_Kernel --- C1_KernelPkg
    C1_KernelPkg --> C2_CompressedCache
    D_Encrypted_Archive --- D1_AEAPkg
```
Sources: [pkg/info/info.go:31-35](), [pkg/dyld/file.go:69-117](), [pkg/kernelcache/kernelcache.go:29-36]()

### OTA & Dyld Entity Mappings
This second bridge diagram maps OTA update structures and dynamic libraries to their underlying implementation entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        O_OTA["OTA Update Feed"]
        D_DSC["dyld_shared_cache"]
        K_Kext["Kernel Extension / KEXT"]
    end

    subgraph CodeEntitySpace
        O1_Ota["internal/download.Ota"]
        O2_Asset["pkg/ota/types.Asset"]
        D1_DyldFile["pkg/dyld.File"]
        D2_CacheImage["pkg/dyld.CacheImage"]
        K1_Kernel["pkg/kernelcache"]
    end

    O_OTA --- O1_Ota
    O1_Ota --> O2_Asset
    D_DSC --- D1_DyldFile
    D1_DyldFile --> D2_CacheImage
    K_Kext --- K1_Kernel
```
Sources: [internal/download/ota.go:79-85](), [pkg/dyld/file.go:69-117](), [pkg/dyld/image.go:272-295]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **KASLR** | Kernel Address Space Layout Randomization. The slide applied to the kernel at boot. | [pkg/crashlog/ips.go:110-111]() |
| **Dylib** | Dynamic Library. The Apple equivalent of a DLL or shared object. | [pkg/dyld/image.go:272-295]() |
| **FCS** | Firmware Content Store. Keys used to decrypt AEA archives. | [pkg/aea/decrypt.go:1-20]() |
| **KBag** | Keybag. Encrypted keys found in firmware metadata. | [pkg/img4/img4.go:159-163]() |
| **Slide** | The offset added to a binary's base address in memory due to ASLR. | [pkg/dyld/file.go:69-117]() |
| **Entitlements** | Key-value pairs embedded in a Mach-O that grant specific sandbox permissions. | [internal/commands/ent/ent.go:1-20]() |
| **Cryptex** | Encrypted repositories for system components like the shared cache. | [pkg/dyld/types.go:32-36]() |
| **DSC** | Shorthand for `dyld_shared_cache`. | [pkg/dyld/file.go:69-117]() |
| **PAC** | Pointer Authentication Code. Used in ARM64e to protect pointer integrity. | [pkg/dyld/file.go:28-45]() |
| **ObjC Optimization Tables** | Data structures within the dyld shared cache that optimize Objective-C runtime lookups. Represented by `ObjcOptT` or `ObjCOptimizationHeader`. | [pkg/dyld/objc.go:65-74](), [pkg/dyld/objc.go:82-95](), [pkg/dyld/objc.go:154-166]()

Sources: [pkg/dyld/file.go:28-117](), [pkg/dyld/types.go:32-36](), [pkg/dyld/image.go:272-295](), [pkg/dyld/objc.go:65-74](), [pkg/dyld/objc.go:82-95](), [pkg/dyld/objc.go:154-166](), [internal/commands/ent/ent.go:1-20](), [pkg/aea/decrypt.go:1-20](), [pkg/img4/img4.go:159-163](), [pkg/crashlog/ips.go:110-111]()

---

## Crash Analysis Domain

### IPS (Incident Processing System)
The modern JSON-based crash log format used by Apple (BugType 210, 309, etc.).
- **Implementation**: Parsed via the `crashlog` package to extract metadata, threads, and binary images. The `Ips` struct represents the parsed crash log.
- **Code Pointer**: [pkg/crashlog/ips.go:129-131]()

Sources: [pkg/crashlog/ips.go:129-131]()

### Symbolication
The process of resolving memory addresses in a crash log or binary back to human-readable function names and source lines using symbol tables or cache address tables (`A2STable`).
- **Implementation**: Handled by the symbolication pipelines across `dyld` and `kernelcache`. The `symbolicateCmd` in the CLI orchestrates this process. The `AddressToSymbol` field in `dyld.File` is a key component [pkg/dyld/file.go:96-96]().
- **Code Pointer**: [cmd/ipsw/cmd/symbolicate.go:99-101](), [pkg/dyld/file.go:96-96]()

Sources: [cmd/ipsw/cmd/symbolicate.go:99-101](), [pkg/dyld/file.go:96-96]()

### Crash Log Data Flow
```mermaid
sequenceDiagram
    participant CLI as "cmd/ipsw/symbolicate"
    participant IPS as "pkg/crashlog.Ips"
    participant DSC as "pkg/dyld.File"
    participant KC as "pkg/kernelcache"
    participant SYMSERV as "internal/syms/server"

    CLI->>IPS: "Open(crashlogPath)"
    IPS->>IPS: "Parse Header & Payload"
    IPS->>IPS: "Extract Threads & Frames"
    alt With IPSW/DSC provided
        CLI->>KC: "Load Kernel Symbols (from IPSW)"
        CLI->>DSC: "Open(dyld_shared_cache)"
        DSC->>DSC: "Build AddressToSymbol (A2STable)"
    else With Symbol Server
        CLI->>SYMSERV: "Query Symbols for Addresses"
    end
    CLI->>IPS: "Apply Symbolication to Frames"
    IPS-->>CLI: "Return Symbolicated Report"
```
Sources: [pkg/crashlog/ips.go:129-131](), [cmd/ipsw/cmd/symbolicate.go:99-101](), [pkg/dyld/file.go:96-96](), [internal/syms/server/server.go:1-20]()

---

## Processor & Device Metadata

### CPID / CPUID
The Chip ID (e.g., `0x8263` for A17 Pro). `ipsw` maintains an internal database of these to identify hardware capabilities.
- **Implementation**: Processor info is queried via embedded JSON databases, specifically `procs.gz` [pkg/info/info.go:25-26](). The `ProcessorDB` type manages this data [pkg/info/info.go:55-69]().
- **Code Pointer**: [pkg/info/info.go:36-54](), [pkg/info/info.go:55-69]()

Sources: [pkg/info/info.go:36-54](), [pkg/info/info.go:55-69](), [pkg/info/info.go:25-26]()

### Device Traits
Metadata mapping product types (e.g., `iPhone16,1`) to marketing names, internal board IDs, and architectures.
- **Implementation**: Stored in embedded datasets within the `info` package, often derived from `BuildManifest.plist` and `DeviceTree` data. The `Summary` struct in `pkg/devicetree` provides a high-level overview [pkg/devicetree/devicetree.go:63-73]().
- **Code Pointer**: [pkg/info/info.go:31-35](), [pkg/devicetree/devicetree.go:63-73]()

Sources: [pkg/info/info.go:31-35](), [pkg/devicetree/devicetree.go:63-73]()

### Asset Audience
A UUID used to target specific OTA updates (e.g., Developer Beta, Public Beta).
- **Implementation**: Managed via discovery models in the download infrastructure. The `AssetAudienceIDs` type represents this collection [internal/download/ota.go:147-147]().
- **Code Pointer**: [internal/download/ota.go:125-138]()

Sources: [internal/download/ota.go:125-138](), [internal/download/ota.go:147-147]()