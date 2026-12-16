<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 7 Firmware Metadata Parsing · fetched 2026-11-16 -->

# Firmware Metadata Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/device_tree.go](cmd/ipsw/cmd/device_tree.go)
- [cmd/ipsw/cmd/info.go](cmd/ipsw/cmd/info.go)
- [pkg/devicetree/devicetree.go](pkg/devicetree/devicetree.go)
- [pkg/devicetree/image.go](pkg/devicetree/image.go)
- [pkg/devicetree/pmgr.go](pkg/devicetree/pmgr.go)
- [pkg/devicetree/props.go](pkg/devicetree/props.go)
- [pkg/devicetree/props_test.go](pkg/devicetree/props_test.go)
- [pkg/info/info.go](pkg/info/info.go)
- [pkg/kernelcache/kernelcache.go](pkg/kernelcache/kernelcache.go)
- [pkg/ota/types/device_map.go](pkg/ota/types/device_map.go)
- [pkg/plist/build_manifest.go](pkg/plist/build_manifest.go)
- [pkg/plist/plist.go](pkg/plist/plist.go)
- [pkg/plist/restore.go](pkg/plist/restore.go)

</details>



Firmware metadata parsing is the process of extracting and interpreting structural information from Apple firmware archives (`IPSW`/`OTA` files). This metadata describes device capabilities, component manifests, build identities, hardware configurations, and file system mappings. The `ipsw` tool parses these metadata files to enable firmware extraction, device identification, component location, and signing request generation.

This page provides a high-level overview of the metadata parsing subsystem. For deep technical details, see the child pages linked below:
- [Info Parsing System and API](#7.1) — Detail the `Info` struct, parsing entrypoints, and query methods for firmware metadata
- [BuildManifest and Restore Plists](#7.2) — Explain BuildManifest structure, BuildIdentities, Restore.plist, component manifests, and the `pl`/`plist` commands
- [DeviceTree Parsing and Decryption](#7.3) — Detail DeviceTree format, IMG3/IM4P containers, recursive parsing, and property types
- [IMG3 and IMG4 Image Formats](#7.4) — Explain Apple's image container formats, ASN.1 structure, compression, and encryption. Covers img4 personalization and IM4R recovery tags.
- [TSS Signing and SHSH Blobs](#7.5) — Detail TSS request generation, signing workflow, RestoreRequestRules, and personalization
- [OTA Payload Structure and Parsing](#7.6) — Explain OTA package format, pbzx containers, YAA1 archives, payload extraction, bxdiff patching, and RSR updates

For downloading firmware files that contain this metadata, see [Download System](#5).

---

## Metadata Type Overview

Apple firmware archives contain multiple metadata files that describe different aspects of the firmware build. Each file serves a specific purpose in the restoration and analysis workflow, mapping physical assets to internal Go data structures like `BuildManifest` [pkg/plist/build_manifest.go:13-19](), `Restore` [pkg/plist/restore.go:11-27](), and `ProcessorDB` [pkg/info/info.go:53-53]().

Diagram: Firmware Metadata Components to Code Entities
```mermaid
graph TB
    subgraph "ArchiveFiles"
        BM["BuildManifest.plist"] --> BMStruct["BuildManifest<br/>pkg/plist/build_manifest.go:13-19"]
        RP["Restore.plist"] --> RPStruct["Restore<br/>pkg/plist/restore.go:11-27"]
        AI["AssetData/Info.plist"] --> AIStruct["AssetDataInfo<br/>pkg/plist/plist.go:35-58"]
        OI["Info.plist"] --> OIStruct["OTAInfo<br/>pkg/plist/plist.go:88-96"]
        DT["DeviceTree.im4p"] --> DTStruct["DeviceTree<br/>pkg/devicetree/devicetree.go:51-55"]
    end

    subgraph "EmbeddedSupportData"
        PR["procs.gz"] --> PRStruct["ProcessorDB<br/>pkg/info/info.go:25-53"]
    end
```
Sources: [pkg/info/info.go:25-53](), [pkg/plist/build_manifest.go:13-19](), [pkg/plist/restore.go:11-27](), [pkg/plist/plist.go:35-96](), [pkg/devicetree/devicetree.go:51-55]()

---

## Bridging Natural Language to Code Entities

To understand how high-level Apple firmware concepts map directly onto internal Go structures and parsing modules, the architecture bridges natural language firmware descriptions to specific code entities across the `pkg/info`, `pkg/plist`, and `pkg/devicetree` packages.

Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["FirmwareArchiveMetadata"]
        NL2["DeviceHardwareConfiguration"]
        NL3["BuildManifestIdentities"]
    end

    subgraph "CodeEntitySpace"
        CE1["info.Info<br/>pkg/info/info.go:31-34"]
        CE2["devicetree.DeviceTree<br/>pkg/devicetree/devicetree.go:51-55"]
        CE3["plist.BuildManifest<br/>pkg/plist/build_manifest.go:13-19"]
        CE4["plist.Restore<br/>pkg/plist/restore.go:11-27"]
    end

    NL1 --> CE1
    NL1 --> CE3
    NL1 --> CE4
    NL2 --> CE2
    NL3 --> CE3
```
Sources: [pkg/info/info.go:31-34](), [pkg/plist/build_manifest.go:13-19](), [pkg/plist/restore.go:11-27](), [pkg/devicetree/devicetree.go:51-55]()

---

## The Info Struct and Query System

The central data structure for firmware metadata is the `info.Info` struct defined in `pkg/info/info.go`, which aggregates all parsed metadata into a unified interface [pkg/info/info.go:31-34](). For comprehensive details, see [Info Parsing System and API](#7.1).

Diagram: Info Struct Composition
```mermaid
graph LR
    subgraph "pkg/info"
        A["Info<br/>pkg/info/info.go:31-34"] --> B["Plists<br/>pkg/plist/plist.go:21-33"]
        A --> C["DeviceTrees<br/>pkg/devicetree/devicetree.go:33-33"]
    end

    subgraph "pkg/plist"
        B --> D["BuildManifest<br/>pkg/plist/build_manifest.go:13-19"]
        B --> E["Restore<br/>pkg/plist/restore.go:11-27"]
        B --> F["AssetDataInfo<br/>pkg/plist/plist.go:35-58"]
        B --> G["OTAInfo<br/>pkg/plist/plist.go:88-96"]
        B --> H["SystemVersion"]
    end

    subgraph "pkg/devicetree"
        C --> I["DeviceTree<br/>pkg/devicetree/devicetree.go:51-55"]
    end
```
Sources: [pkg/info/info.go:31-34](), [pkg/plist/plist.go:21-33](), [pkg/devicetree/devicetree.go:33-55](), [pkg/plist/build_manifest.go:13-19](), [pkg/plist/restore.go:11-27]()

---

## BuildManifest and Restore Plists

The `BuildManifest.plist` is the core metadata file that describes firmware components, build identities, and supported devices. It contains `BuildIdentities`, which are collections of components required for a specific board/chip combination [pkg/plist/build_manifest.go:13-19](). The `Restore.plist` complements the manifest by providing device mappings and identifying specific file systems used during the restoration process [pkg/plist/restore.go:11-27](). For complete details, see [BuildManifest and Restore Plists](#7.2).

Sources: [pkg/plist/build_manifest.go:13-19](), [pkg/plist/restore.go:11-27]()

---

## DeviceTree Metadata

DeviceTree files contain hardware configuration data in a hierarchical node structure. They are typically stored in `IMG3` or `IMG4` (`IM4P`) containers [pkg/devicetree/devicetree.go:30-36](), [pkg/devicetree/image.go:15-41](). The `DeviceTree.Summary()` method extracts key hardware information from the tree structure, including SoC generation, board config, and CPU cluster types [pkg/devicetree/devicetree.go:76-157](). For full parsing routines, container decryption, and property type handling, see [DeviceTree Parsing and Decryption](#7.3).

Sources: [pkg/devicetree/devicetree.go:30-55](), [pkg/devicetree/devicetree.go:76-157](), [pkg/devicetree/image.go:15-41]()

---

## Image Container Formats (IMG3/IMG4)

Apple uses specialized ASN.1 based containers for firmware components such as kernels, device trees, iBoot, and SEP firmware. `ipsw` provides deep parsing for these structures, including extracting payloads, manifests, and handling container payloads [pkg/kernelcache/kernelcache.go:111-141](), [pkg/devicetree/image.go:15-68](). For complete details on ASN.1 parsing, compression, and encryption handling, see [IMG3 and IMG4 Image Formats](#7.4).

Sources: [pkg/kernelcache/kernelcache.go:111-141](), [pkg/devicetree/image.go:15-68]()

---

## TSS Signing and SHSH Blobs

Firmware restoration and personalization require communicating with Apple's TSS (Ticket Signing Service) server to obtain cryptographic signing tickets (SHSH blobs). The metadata parsing subsystem extracts required parameters from `BuildManifest.plist` to construct valid TSS requests based on `RestoreRequestRules` [pkg/plist/build_manifest.go:13-61](). For details on request generation, signing workflows, and local personalization, see [TSS Signing and SHSH Blobs](#7.5).

Sources: [pkg/plist/build_manifest.go:13-61]()

---

## OTA Payload Structure and Parsing

Over-The-Air (OTA) update packages utilize specialized structures such as `pbzx` compressed streams, `YAA1` archive formats, incremental `bxdiff` patches, and Rapid Security Response (`RSR`) payload containers. These require custom parsing logic distinct from standard IPSW zip archives. For detailed breakdown of OTA structures and extraction routines, see [OTA Payload Structure and Parsing](#7.6).

Sources: [pkg/plist/plist.go:21-58]()

---

## Command-Line Usage

The `ipsw info` and `ipsw dtree` commands provide high-level access to the parsing logic.

**Basic Info Display:**
```bash
ipsw info <IPSW/OTA>
```
Displays version, build, OS type, and supported devices using `info.Parse` [cmd/ipsw/cmd/info.go:64-174]().

**DeviceTree Parsing:**
```bash
ipsw dtree --summary <DeviceTree.im4p>
```
Outputs model, board configuration, product name, SoC name, and timestamp using `devicetree.Summary` [cmd/ipsw/cmd/device_tree.go:81-157]().

Sources: [cmd/ipsw/cmd/info.go:64-174](), [cmd/ipsw/cmd/device_tree.go:81-157]()

---

