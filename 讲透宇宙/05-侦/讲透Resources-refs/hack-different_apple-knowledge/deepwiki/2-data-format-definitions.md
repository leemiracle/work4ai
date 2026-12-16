<!-- source: DeepWiki mcp.deepwiki.com · repo hack-different/apple-knowledge · page 2 Data Format Definitions · fetched 2026-11-16 -->

# Data Format Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.md](CREDITS.md)
- [README.md](README.md)
- [_data/credits.yaml](_data/credits.yaml)
- [_data/ipsw.yaml](_data/ipsw.yaml)
- [_data/mobile_assets.yaml](_data/mobile_assets.yaml)
- [_data/tipw_sync.yaml](_data/tipw_sync.yaml)

</details>



The Apple Knowledge repository provides a comprehensive collection of standardized definitions for Apple's proprietary data formats, protocols, and structures. This page explains how these data formats are organized, their purpose, and how they relate to each other in the repository's knowledge base.

## Purpose and Scope

The data format definitions serve as the foundational reference for reverse-engineered Apple formats. They provide machine-readable specifications in YAML format that can be:

- Used by various tools to parse and manipulate Apple's proprietary formats
- Accessed consistently through multiple programming languages
- Viewed as documentation for research and development

For specific format details, see the dedicated pages for [IMG4 and Security Architecture](#2.1), [SoC and Board Definitions](#2.2), [Boot Process and iBoot](#2.3), [Cryptographic Keys and Keybags](#2.4), [Factory Data Restore and APNS](#2.5), and [Kernel Extensions](#2.6).

## Data Organization Structure

### YAML Structure Pattern

```mermaid
graph TD
    Root["\"_data/ Directory\""] --> MetaSection["\"metadata Section\""]
    Root --> Collections["\"Format-Specific Collections\""]
    MetaSection --> Description["\"description: Format purpose\""]
    MetaSection --> Credits["\"credits: Attribution sources\""]
    Collections --> Records["\"Individual Records\""]
    Records --> Fields["\"Format-Specific Fields\""]
```

Each YAML file in the `_data` directory follows a consistent structure pattern:
1. A `metadata` section containing description and attribution information
2. One or more collections containing individual records
3. Records with format-specific fields and values

Sources: [_data/ipsw.yaml:1-5](), [_data/mobile_assets.yaml:1-5]()

## Primary Data Format Categories

The repository contains definitions for several categories of Apple data formats:

```mermaid
graph TD
    subgraph "Data Format Categories"
        Boot["\"Boot Process\""]
        Security["\"Security\""]
        Hardware["\"Hardware\""]
        System["\"System Configuration\""]
        Distribution["\"Distribution\""]
    end
    
    Boot --> iBoot["\"iBoot Configuration\n(iboot.yaml)\""]
    Boot --> SecureROM["\"SecureROM\n(securerom.yaml)\""]
    Boot --> BootArgs["\"Boot Arguments\n(boot_args.yaml)\""]
    
    Security --> IMG4["\"IMG4 Container Format\n(img4.yaml)\""]
    Security --> PKI["\"Public Key Infrastructure\n(pki.yaml)\""]
    Security --> Keys["\"Cryptographic Keys\n(keys.yaml)\""]
    Security --> Keybags["\"Keybags\n(keybags/*.yaml)\""]
    Security --> SEP["\"Secure Enclave\n(sep.yaml)\""]
    
    Hardware --> Cores["\"SoC Definitions\n(cores.yaml)\""]
    Hardware --> Baseband["\"Baseband\n(baseband.yaml)\""]
    Hardware --> SMC["\"System Management Controller\n(smc.yaml)\""]
    
    System --> NVRAM["\"NVRAM Variables\n(nvram.yaml)\""]
    System --> SysCfg["\"System Configuration\n(syscfg.yaml)\""]
    System --> UUID["\"Unique Identifiers\n(uuid.yaml)\""]
    
    Distribution --> IPSW["\"IPSW Firmware Files\n(ipsw.yaml)\""]
    Distribution --> MobileAssets["\"Mobile Assets\n(mobile_assets.yaml)\""]
    Distribution --> FDR["\"Factory Data Restore\n(fdr.yaml)\""]
```

Sources: [README.md:121-142](), [README.md:143-182](), [README.md:210-232]()

## Firmware Distribution Formats

### IPSW Files

IPSW (iPhone Software) files are Apple's standard package format for iOS, iPadOS, tvOS, and other operating system updates. The repository documents these files with extensive metadata.

```mermaid
graph TD
    subgraph "IPSW YAML Structure"
        IPSWCollection["\"ipsw_files Collection\""] --> IPSWEntry["\"Individual IPSW Entry\n(e.g., AppleTV2,1_4.1_8M89_Restore.ipsw)\""]
        IPSWEntry --> URLs["\"urls: Download sources\""]
        IPSWEntry --> Hashes["\"hashes: Cryptographic hashes\n(md5, sha1, sha2-*)\""]
        IPSWEntry --> IPSWMeta["\"metadata Section\""]
        IPSWMeta --> BuildNumber["\"build_number: Build identifier\""]
        IPSWMeta --> Version["\"version: OS version\""]
        IPSWMeta --> Products["\"products: Compatible devices\""]
        IPSWMeta --> BuildIDs["\"build_identities: Security identifiers\""]
    end
```

Example record from the IPSW database:

| Field | Example Value |
|-------|---------------|
| `urls[0].url` | `https://secure-appldnld.apple.com/AppleTV/061-8940.20100926.Tvtnz/AppleTV2,1_4.1_8M89_Restore.ipsw` |
| `hashes.sha1` | `68647d6ce163fc20891ca5bcff647c8eecc2b8d9` |
| `metadata.build_number` | `8M89` |
| `metadata.version` | `4.1` |
| `metadata.products` | `[iProd2,1, AppleTV2,1]` |
| `metadata.build_identities` | `[75d814d5f95dd137efcfd0e0daef1f2ba53cfda7, ef5e70c75a8cdf5c9bfabdd63f9a0defff9289e6]` |

Sources: [_data/ipsw.yaml:9-49]()

### Mobile Assets

Apple devices download various assets using a component called Mobile Asset Downloader. The `mobile_assets.yaml` file catalogs these asset types with their URLs and metadata.

```mermaid
graph TD
    subgraph "Mobile Assets YAML Structure"
        MobileAssets["\"mobile_assets Collection\""] --> Asset["\"Individual Asset Entry\""]
        Asset --> AssetURL["\"url: Asset catalog URL\""]
        Asset --> Description["\"description: Purpose of asset\""]
        Asset --> Tags["\"tags: Categorization labels\""]
        Asset --> Devices["\"devices: Compatible devices\""]
        Asset --> AssetType["\"asset_type: Internal identifier\""]
    end
```

Mobile assets include various component types:

| Asset Type | Description | Example Devices |
|------------|-------------|-----------------|
| `com.apple.MobileAsset.SoftwareUpdate` | HomePod OS updates | AudioAccessory1,1, AudioAccessory1,2 |
| `com.apple.bridgeOSIPSW` | T2 security chip updates | - |
| `com.apple.MobileAsset.MobileAccessoryUpdate.A2084.EA` | AirPods Pro firmware | AirPods2,2, iProd8,1 |
| `com.apple.MobileAsset.Font2` | Font resources | - |
| `com.apple.MobileAsset.VoiceServices.VoiceResources` | Voice synthesis data | - |

Sources: [_data/mobile_assets.yaml:6-59](), [_data/mobile_assets.yaml:208-257]()

## External Knowledge Integration

The repository integrates knowledge from external sources, particularly The iPhone Wiki. The sync state with these external resources is tracked in `tipw_sync.yaml`.

```mermaid
graph TD
    subgraph "The iPhone Wiki Sync Structure"
        Categories["\"tipw_categories\""] --> FirmwareKeys["\"tipw_firmware_keys: Category:All_Key_Pages\""]
        Categories --> Firmwares["\"tipw_firmwares: Category:Firmware\""]
        FirmwareKeys --> WikiPages["\"Individual Wiki Pages (by ID)\""]
        WikiPages --> Title["\"title: Wiki page title\""]
        WikiPages --> Status["\"complete: Import completion status\""]
        WikiPages --> SyncState["\"synced: Whether page is synchronized\""]
    end
```

Example wiki page sync record:

```yaml
657:
  title: Keys:Kirkwood 7A341 (iPhone2,1)
  complete: false
  synced: true
```

Sources: [_data/tipw_sync.yaml:1-20]()

## Data Format Access Methods

The repository processes the YAML definitions to generate libraries for multiple programming languages, allowing programmatic access to the data:

```mermaid
graph LR
    subgraph "Data Sources"
        YAML["\"YAML Files\n(_data/*.yaml)\""]
    end
    
    subgraph "Build Process"
        Python["\"Python Build\""]
        Ruby["\"Ruby Build\""]
        Node["\"Node.js Build\""]
        Jekyll["\"Jekyll Build\""]
    end
    
    subgraph "Access Methods"
        PyAPI["\"Python API: get_data()\""]
        RubyAPI["\"Ruby API\""]
        NodeAPI["\"Node.js API: getData()\""]
        Web["\"JSON/HTTP API\""]
    end
    
    YAML --> Python & Ruby & Node & Jekyll
    Python --> PyAPI
    Ruby --> RubyAPI
    Node --> NodeAPI
    Jekyll --> Web
```

The data can be accessed through:
1. Direct YAML file inspection in the repository
2. Language-specific packages (Python, Ruby, Node.js) 
3. Jekyll-generated documentation site

Sources: [README.md:31-37]()

## Security-Related Formats

Security is a major focus of the repository, with detailed documentation of Apple's security architecture components.

### Cryptographic Keys and Certificates

The repository contains definitions of various cryptographic keys, certificates, and related structures used in Apple's security architecture:

- Keys and key hierarchies
- Public Key Infrastructure (PKI) components
- Keybags for data protection
- Trust caches containing authorized binary hashes
- Certificate formats and chains

### IMG4 Container Format

IMG4 is Apple's signed firmware container format used to package and verify system components:

```
IMG4 Format Structure:
- Magic ("IMG4")
- Payload (IM4P: firmware/data)
- Manifest (IM4M: constraints and requirements)
- Signature (IM4S: cryptographic signature)
```

Tools for working with IMG4 files include:
- `img4lib` ([`xerub/img4lib`](https://github.com/xerub/img4lib))
- `PyIMG4` ([`m1stadev/PyIMG4`](https://github.com/m1stadev/PyIMG4))
- `img4tool` ([`tihmstar/img4tool`](https://github.com/tihmstar/img4tool))

Sources: [README.md:218-223]()

## Contributing to Data Formats

Contributions to the data format definitions follow specific guidelines:

1. Add or modify YAML files in the `_data` directory
2. Include appropriate metadata (description, credits)
3. Ensure machine-readability and consistent structure
4. Exclude proprietary or DMCA-protected content

The repository uses tools like `overcommit` to enforce quality checks on contributions.

Sources: [README.md:17-28](), [README.md:463-476]()

## Related Format Repositories and Tools

The Apple Knowledge repository is part of a broader ecosystem of tools for working with Apple formats:

| Category | Notable Tools |
|----------|---------------|
| Binary Analysis | `mootool`, `ktool`, `jtool2` |
| Firmware Handling | `ipsw`, `idevicerestore` |
| Bootloader Analysis | `iBoot-IDA`, `pongoOS` |
| Device Communication | `libimobiledevice`, `libirecovery` |

These tools can parse, analyze, or modify files using the formats defined in this repository.

Sources: [README.md:47-89](), [README.md:317-331]()

## Conclusion

This document provides an overview of the data format definitions in the Apple Knowledge repository. These definitions serve as a machine-readable reference for Apple's proprietary formats and protocols, enabling consistent access and analysis. For details on specific formats, refer to the corresponding sub-pages.

---

