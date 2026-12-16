<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 4 Embedded Data Management · fetched 2026-11-16 -->

# Embedded Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/device_list.go](cmd/ipsw/cmd/device_list.go)
- [cmd/ipsw/cmd/device_list_gen.go](cmd/ipsw/cmd/device_list_gen.go)
- [cmd/ipsw/cmd/updatedb.go](cmd/ipsw/cmd/updatedb.go)
- [hack/make/json_mini](hack/make/json_mini)
- [pkg/info/data/ipsw_db.gz](pkg/info/data/ipsw_db.gz)
- [pkg/info/data/ipsw_db.json](pkg/info/data/ipsw_db.json)
- [pkg/info/data/procs.gz](pkg/info/data/procs.gz)
- [pkg/info/data/procs.json](pkg/info/data/procs.json)
- [pkg/info/db.go](pkg/info/db.go)
- [pkg/xcode/data/device_traits.gz](pkg/xcode/data/device_traits.gz)
- [pkg/xcode/data/device_traits.json](pkg/xcode/data/device_traits.json)

</details>



The `ipsw` project embeds several compressed databases directly into its binary to facilitate offline operation, providing critical metadata for firmware analysis, OTA downloads, and device identification. These databases are bundled at compile time using Go's `//go:embed` directive [pkg/info/db.go:19-20]() and are decompressed on demand at runtime via `GetIpswDB()` [pkg/info/db.go:93-107]().

This page provides a high-level parent overview of the embedded data systems. For deep technical details, see the child pages:
- [FCS Keys Database](#4.1) — Detail the FCS keys database used for AEA decryption, including update mechanisms
- [Asset Audiences Database](#4.2) — Explain the asset audience IDs used for targeting beta/release OTA updates
- [Device and Processor Databases](#4.3) — Document the device traits database and processor information used for device identification

---

## Overview of Embedded Databases

The `ipsw` binary relies on multiple static assets compressed into gzip format to minimize final binary size while preserving rich semantic data for offline execution.

Title: Embedded Data Files and Access Infrastructure
```mermaid
graph TB
    subgraph "EmbeddedDataFiles"["Embedded Data Files"]
        ProcsGz["procs.gz<br/>Processor/SoC Information"]
        IpswDbGz["ipsw_db.gz<br/>Device Traits & Boards"]
        FcsGz["fcs-keys.gz<br/>AEA Decryption Keys"]
    end
    
    subgraph "AccessFunctions"["Access Functions"]
        GetIpswDB["GetIpswDB()"]
        Unwrap["aea.Unwrap()"]
    end
    
    subgraph "UsageContexts"["Usage Contexts"]
        InfoParse["info.Parse()"]
        DeviceList["ipsw device-info"]
        Decrypt["ipsw extract --aea"]
    end
    
    IpswDbGz --> GetIpswDB
    GetIpswDB --> InfoParse
    GetIpswDB --> DeviceList
    FcsGz --> Unwrap
    Unwrap --> Decrypt
```

Sources: [pkg/info/db.go:19-20](), [pkg/info/db.go:93-107]()

---

## Data Embedding Mechanism

All embedded databases follow a consistent build-time minification and compression lifecycle. Human-readable JSON files are minified via tools like `jq`, compressed with gzip, and embedded directly into Go package source files [hack/make/json_mini:4-32]().

Title: Data Minification and Embedding Pipeline
```mermaid
graph LR
    SourceJSON["Source Data<br/>JSON Files"]
    JQMin["jq -c<br/>Minification"]
    GzipComp["gzip -cn<br/>Compression"]
    EmbedFile["//go:embed<br/>*.gz"]
    Runtime["Runtime Access<br/>gzip.NewReader()"]
    
    SourceJSON --> JQMin
    JQMin --> GzipComp
    GzipComp --> EmbedFile
    EmbedFile --> Runtime
```

At runtime, functions like `GetIpswDB()` instantiate a `gzip.NewReader` around the byte slice to decode the structure into strong Go types such as `Device` [pkg/info/db.go:35-43]() and `Board` [pkg/info/db.go:22-33]().

Sources: [pkg/info/db.go:19-20](), [pkg/info/db.go:35-43](), [pkg/info/db.go:93-107](), [hack/make/json_mini:4-32]()

---

## FCS Keys Database

For detailed information on AEA decryption keys and update mechanisms, see [FCS Keys Database](#4.1).

The FCS (Firmware Content Store) keys database stores encryption keys required to decrypt Apple Encrypted Archive (AEA) files. These keys enable `ipsw` to unpack modern encrypted firmware components during extraction workflows.

Sources: [pkg/info/db.go:19-20]()

---

## Asset Audiences Database

For detailed information on audience IDs and targeting update tracks, see [Asset Audiences Database](#4.2).

The asset audiences database tracks Apple's Pallas OTA update channels and audience identifiers. This metadata allows `ipsw` to query specific firmware update tracks such as developer betas, public releases, and internal device pools.

Sources: [cmd/ipsw/cmd/updatedb.go:24-41]()

---

## Device and Processor Databases

For detailed information on device boards, chips, and SoC specifications, see [Device and Processor Databases](#4.3).

The `ipsw_db.gz` and `procs.gz` files supply hardware mapping data. `ipsw_db.gz` maps product identifiers (e.g., `iPhone17,1`) to internal board configurations via the `Device` and `Board` structs [pkg/info/db.go:22-45](). Meanwhile, `procs.gz` defines chip microarchitecture, core counts, and cache layouts [pkg/info/data/procs.json:1]().

Sources: [pkg/info/db.go:22-45](), [pkg/info/data/procs.json:1]()

---

## Summary Table

| Database | File Path | Content Type | Primary Usage |
| :--- | :--- | :--- | :--- |
| **Device Traits** | `pkg/info/data/ipsw_db.gz` | Device/Board JSON | `ipsw info`, `ipsw extract` |
| **Processors** | `pkg/info/data/procs.gz` | CPU/GPU Spec JSON | `ipsw info`, DeviceTree parsing |
| **FCS Keys** | `pkg/aea/data/fcs-keys.gz` | AEA Decryption Keys | `ipsw extract --aea` |

Sources: [pkg/info/db.go:19-20](), [pkg/info/data/procs.gz]()

---

