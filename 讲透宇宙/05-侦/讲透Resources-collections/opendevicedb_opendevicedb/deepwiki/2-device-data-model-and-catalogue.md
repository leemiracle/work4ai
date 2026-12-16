<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 2 Device Data Model and Catalogue · fetched 2026-11-16 -->

# Device Data Model and Catalogue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/devices/airspy/mini.yaml](data/devices/airspy/mini.yaml)
- [data/devices/airspy/r2.yaml](data/devices/airspy/r2.yaml)
- [data/devices/great-scott-gadgets/hackrf-one.yaml](data/devices/great-scott-gadgets/hackrf-one.yaml)
- [data/devices/nitrokey/3a-mini.yaml](data/devices/nitrokey/3a-mini.yaml)
- [data/devices/nitrokey/passkey.yaml](data/devices/nitrokey/passkey.yaml)
- [data/devices/sky-watcher/star-adventurer-gti.yaml](data/devices/sky-watcher/star-adventurer-gti.yaml)
- [data/devices/zwo/am5.yaml](data/devices/zwo/am5.yaml)
- [data/imported/gp2040-ce.json](data/imported/gp2040-ce.json)
- [data/imported/nut.json](data/imported/nut.json)
- [packages/core/src/browser.ts](packages/core/src/browser.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/test/core.test.ts](packages/core/test/core.test.ts)
- [schema/device.schema.json](schema/device.schema.json)

</details>



The Device Data Model and Catalogue subsystem defines the normative structure, validation rules, curation pipeline, and core utilities for all hardware records tracked in OpenDeviceDB. It bridges raw YAML device definitions, imported external snapshots from third-party databases, and runtime consumers (such as the Astro website, the MCP server, and automated tools) through `@opendevicedb/core`.

For detailed information, refer to the child pages:
- [Device Schema and Core Package](#2.1)
- [Hand-written Device Records](#2.2)
- [Ultrasound Probe Protocol Specs](#2.3)

---

## 2.1. Device Schema and Core Package

The normative structure of every device record is defined by a JSON Schema document [schema/device.schema.json:1-152](). This schema enforces strict property constraints, category enumerations, identifier patterns (such as USB vendor/product IDs formatted as `^[0-9a-f]{4}:[0-9a-f]{4}$`), and status progressions (`unknown`, `in-progress`, `partial-protocol`, `controllable`, `open-firmware`) [schema/device.schema.json:34]().

The `packages/core` package provides both Node-specific and browser-safe utility functions. The browser-safe runtime module [packages/core/src/browser.ts:1-207]() handles data types, slugification, record identification via `makeId` [packages/core/src/browser.ts:79-81](), life-cycle claims evaluation [packages/core/src/browser.ts:89-98](), and index entry generation [packages/core/src/browser.ts:136-152]() without importing any Node.js core modules. The full Node entry point [packages/core/src/index.ts:1-167]() incorporates Ajv [packages/core/src/index.ts:7-31]() for schema compilation and validation [packages/core/src/index.ts:23-31](), YAML parsing [packages/core/src/index.ts:54-56](), curated record loading [packages/core/src/index.ts:66-71](), imported snapshot ingestion [packages/core/src/index.ts:73-75](), record merging [packages/core/src/index.ts:104-124](), and multi-criteria lookup operations [packages/core/src/index.ts:149-161]().

For details, see [Device Schema and Core Package](#2.1).

Sources: [schema/device.schema.json:1-152](), [packages/core/src/browser.ts:1-207](), [packages/core/src/index.ts:1-167]()

---

## 2.2. Hand-written Device Records

Curated device records reside in the repository under `data/devices/<vendor>/<model>.yaml`. These records represent hand-verified entries encompassing status values, evidentiary documentation, project mappings, installation routes (`InstallRoute`), and verification records. Curated files override automated imported snapshots during the unified dataset build process [packages/core/src/index.ts:127-136]().

Examples span multiple hardware domains across the catalogue, including water-cooling systems (aquacomputer), smart home controllers (midea, home-connect), real-time operating systems and microcontrollers (espruino), consumer drones (dji), software-defined radios (hackrf, airspy), security tokens (nitrokey), and astronomical mounts (sky-watcher, zwo). Each hand-written YAML file must validate successfully against the central schema during CI checks.

For details, see [Hand-written Device Records](#2.2).

Sources: [data/devices/great-scott-gadgets/hackrf-one.yaml:1-44](), [data/devices/nitrokey/3a-mini.yaml:1-37](), [data/devices/airspy/mini.yaml:1-33]()

---

## 2.3. Ultrasound Probe Protocol Specs

The catalogue includes specialized, highly detailed reverse-engineering specifications and pipelines for medical imaging hardware. In particular, it covers deep dives into portable ultrasound probes such as the BMV UL10-5E (`04b4:00f1`) and the PUIS FX2 convex probe (`04b4:4611`). 

These entries document USB transport layers, command framing structures, envelope data extraction pipelines, and spatial resolution index (SRI) protocols, bridging raw hardware packets to browser-based rendering components and replay sessions.

For details, see [Ultrasound Probe Protocol Specs](#2.3).

Sources: [packages/core/src/browser.ts:38-55](), [schema/device.schema.json:13-20]()

---

## Data Model Architecture and Core Flow

The diagram below bridges the natural language space of user-authored YAML files and imported JSON snapshots to the code entities within `@opendevicedb/core` that ingest, validate, and search them.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    YAMLFiles["Curated YAML Files: data/devices/**/*.yaml"] --> ParseFn["parseRecordYaml() packages/core/src/index.ts"]
    JSONSnaps["Imported Snapshots: data/imported/*.json"] --> LoadSnaps["loadSnapshots() packages/core/src/index.ts"]
    
    sub6["CodeEntitySpace"]
    ParseFn --> ValFn["validate() packages/core/src/index.ts"]
    LoadSnaps --> MergeFn["mergeRecords() packages/core/src/index.ts"]
    ValFn --> LoadAll["loadAll() packages/core/src/index.ts"]
    MergeFn --> LoadAll
    LoadAll --> IndexFn["toIndexEntry() packages/core/src/browser.ts"]
    IndexFn --> SearchFn["search() packages/core/src/browser.ts"]
    IndexFn --> LookupFn["lookup() packages/core/src/index.ts"]
    
    style ParseFn fill:#none,stroke:#000,stroke-width:2px
    style LoadSnaps fill:#none,stroke:#000,stroke-width:2px
    style ValFn fill:#none,stroke:#000,stroke-width:2px
    style MergeFn fill:#none,stroke:#000,stroke-width:2px
    style LoadAll fill:#none,stroke:#000,stroke-width:2px
    style IndexFn fill:#none,stroke:#000,stroke-width:2px
    style SearchFn fill:#none,stroke:#000,stroke-width:2px
    style LookupFn fill:#none,stroke:#000,stroke-width:2px
```

Sources: [packages/core/src/index.ts:54-161](), [packages/core/src/browser.ts:136-176]()

---

## Core Validation and Merging Pipeline

The following diagram illustrates how device records flow through schema validation and merge resolution before being indexed for downstream consumers.

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    RawInput["Raw Device Record Input"] --> SchemaCheck["Ajv Schema Verification schema/device.schema.json"]
    
    sub8["CodeEntitySpace"]
    SchemaCheck -->|Valid| MergeLogic["mergeRecords() packages/core/src/index.ts"]
    SchemaCheck -->|Invalid| ErrorOut["Validation Error Array Packages/Core"]
    MergeLogic --> Deduplicate["uniqBy() & mergeProjects() packages/core/src/index.ts"]
    Deduplicate --> StatusRank["statusRank() packages/core/src/browser.ts"]
    StatusRank --> FinalRecord["Unified DeviceRecord Dataset"]
    
    style SchemaCheck fill:#none,stroke:#000,stroke-width:2px
    style MergeLogic fill:#none,stroke:#000,stroke-width:2px
    style Deduplicate fill:#none,stroke:#000,stroke-width:2px
    style StatusRank fill:#none,stroke:#000,stroke-width:2px
```

Sources: [packages/core/src/index.ts:23-124](), [packages/core/src/browser.ts:100]()

---

