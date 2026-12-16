# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [SPEC.md](SPEC.md)
- [docs/outreach/messages/2026-11-10/opentabletdriver-import.md](docs/outreach/messages/2026-11-10/opentabletdriver-import.md)
- [news/2026-10-17-whats-inside.md](news/2026-10-17-whats-inside.md)
- [news/2026-11-10-mice-tablets-razer.md](news/2026-11-10-mice-tablets-razer.md)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/mcp/server.json](packages/mcp/server.json)

</details>



OpenDeviceDB is an open directory of devices whose protocols or firmware have been reverse-engineered, designed to prevent humans and AI agents from duplicating existing reverse-engineering work [`README.md:10-11`]. It aggregates over 30,000 devices across 37 external source databases (`OpenWrt`, `Zigbee2MQTT`, `libgphoto2`, `Tasmota`, `ESPHome`, etc.) and combines them with hand-curated YAML device records, free reusable web components, an MCP (Model Context Protocol) server for AI agents, and static site generation (`README.md:13-28`, `SPEC.md:17-24`).

This is a parent wiki page providing a high-level system overview. For detailed instructions, workspace setup, and repository conventions, see [Getting Started and Repo Conventions](#1.1). For policies, licensing, and changelogs, see [Project Policy, Licensing and News](#1.2).

---

## System Architecture and Code Entities

The repository is structured as an npm monorepo with workspaces (`package.json:6-9`), maintaining zero server-side databases (`SPEC.md:31`). All site pages, API endpoints, and MCP search backends are compiled directly from file-system records under `data/` using `@opendevicedb/core` (`SPEC.md:31,80-83`).

```mermaid
graph TD
  User["Human / AI Agent"] -->|"Browser / CLI / MCP"| Core["@opendevicedb/core (`packages/core/src/index.ts`)"]
  Core -->|"Validates Schema"| Schema["`schema/device.schema.json`"]
  Core -->|"Reads Curated"| Curated["Curated Records (`data/devices/**/*.yaml`)"]
  Core -->|"Reads Snapshots"| Imported["Imported Snapshots (`data/imported/*.json`)"]
  Core -->|"Generates Views"| Site["Astro Static Site (`site/`)"]
  Core -->|"Exposes Tools"| MCP["MCP Server (`packages/mcp`)"]
  
  subclassDef default fill:none,stroke:#333,stroke-width:1px;
```

**Sources:** `package.json:6-9`, `SPEC.md:28-34,76-84`, `packages/core/package.json:6-9`

---

## Repository Layout and Workspaces

The repository layout divides responsibilities into data storage, parsing packages, frontend applications, and specifications:

| Directory / Workspace | Role and Contents |
|-----------------------|-------------------|
| `data/devices/` | Hand-curated YAML records organized by vendor and model (`SPEC.md:28,77`). |
| `data/imported/` | Automated JSON snapshots fetched from external ecosystem databases (`SPEC.md:32,78`). |
| `packages/core/` | TypeScript core library handling schema validation, loading, merging, and searching (`SPEC.md:80`, `packages/core/package.json:6-9`). |
| `packages/importers/` | Importer modules that fetch, parse, and normalize external sources (`SPEC.md:81`). |
| `packages/mcp/` | Model Context Protocol server exposing search, lookup, and claim tools to AI agents (`README.md:19`, `SPEC.md:82`). |
| `packages/components/` | Reusable web components and application modules (`README.md:38-40`). |
| `site/` | Astro static site generating the user directory, device pages, and JSON API endpoints (`SPEC.md:83-89`). |
| `knowledge/` | Specifications and implementation notes for composable applications and pilots (`README.md:41-42`). |
| `docs/` | Research documentation, experimental indexes (such as `docs/fwupd-index.md`), and outreach ledgers (`README.md:44-49`). |

**Sources:** `README.md:38-49`, `SPEC.md:76-84`, `package.json:6-9`

---

## Data and Processing Pipeline

Data flows from external upstream databases and hand-written YAML entries through validation scripts into static assets and the MCP server.

```mermaid
graph LR
  External["External Sources"] -->|"npm run import (`packages/importers`)"| Imported["`data/imported/*.json`"]
  Curated["`data/devices/**/*.yaml`"] -->|"Schema Check (`packages/core`)"| Validator["`npm run validate` (`schema/device.schema.json`)"]
  Imported --> Validator
  Validator --> Output["Static API (`site/`) & MCP Server (`packages/mcp`)"]
  
  subclassDef default fill:none,stroke:#333,stroke-width:1px;
```

**Sources:** `README.md:52-57`, `SPEC.md:28-34,76-84`

---

## Key Workflows and npm Scripts

Root management scripts coordinate validation, data imports, frontend development, and agent servers:

```json
{
  "scripts": {
    "validate": "npm run validate -w @opendevicedb/core",
    "import": "npm run import -w @opendevicedb/importers --",
    "dev": "npm run dev -w site",
    "mcp": "npm run start -w @opendevicedb/mcp",
    "components:build": "node scripts/build-components.ts --write"
  }
}
```
* `npm run validate`: Verifies all device records against `schema/device.schema.json` (`README.md:53`).
* `npm run import -- all`: Refreshes external snapshots in `data/imported/` (`README.md:54`).
* `npm run dev`: Launches the Astro website locally (`README.md:55`).
* `npm run mcp`: Starts the MCP server on stdio (`README.md:56`).

**Sources:** `package.json:10-27`, `README.md:51-57`

---

## Child Pages

For granular technical specifications, refer to the child pages:
- [Getting Started and Repo Conventions](#1.1) — Installation procedures, npm script references, workspace layouts, Node/Rust runtime requirements, and SPEC.md/POLICY.md enforcement rules.
- [Project Policy, Licensing and News](#1.2) — POLICY.md guidelines, LICENSE-DATA terms, evidence and claim standards, and release changelog history.

**Sources:** `README.md:36`, `SPEC.md:1-47`

---

# Page: Getting Started and Repo Conventions

# Getting Started and Repo Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [LICENSE-DATA.md](LICENSE-DATA.md)
- [POLICY.md](POLICY.md)
- [SPEC.md](SPEC.md)
- [data/devices/pebble/pebble-time.yaml](data/devices/pebble/pebble-time.yaml)
- [data/devices/ryze/tello.yaml](data/devices/ryze/tello.yaml)
- [data/devices/spotify/car-thing.yaml](data/devices/spotify/car-thing.yaml)
- [news/2026-10-17-hello-opendevicedb.md](news/2026-10-17-hello-opendevicedb.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/server.ts](packages/mcp/src/server.ts)
- [site/public/.well-known/mcp-registry-auth](site/public/.well-known/mcp-registry-auth)

</details>



## Purpose and Scope

This page covers the foundational environment setup, workspace layout, core `npm` scripts, and repository governance rules for OpenDeviceDB (`opendevicedb`). It serves as the primary technical entry point for developers, contributors, and AI agents interacting with the repository structure, validation pipelines, and compliance policies defined in `SPEC.md` and `POLICY.md`.

---

## Prerequisites, Node, and Rust Versions

OpenDeviceDB is structured as an npm workspaces monorepo managed via native npm [package.json:5-9](). 

- **Node.js**: Version `>=22` is strictly required across all packages and root configurations [package.json:28-30]().
- **Rust Toolchain**: Required for building WebAssembly components and low-level probe host code (via scripts like `scripts/build-probe-wasm.ts` [package.json:23-26]() and Rust target directories defined in [/.gitignore:12-14]()).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    Developer["DeveloperEnvironment"] -->|InstallsVia| Node22["Node.js>=22"]
    Developer -->|CompilesWasmVia| Rustc["rustc/cargo"]
    Node22 -->|ExecutesRoot| RootPkg["package.json"]
    RootPkg -->|ManagesWorkspaces| Workspaces["Workspaces (packages/*, site)"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Environment and Workspace Binding*

**Sources:** [package.json:1-31](), [/.gitignore:1-14]()

---

## Workspace Layout and Repository Structure

The repository is organized into distinct packages, data directories, and static assets. There is no traditional server-side database; the filesystem acts as the primary source of truth (`P1`) [SPEC.md:28-31]().

```
schema/device.schema.json     Normative schema for device records
data/devices/**.yaml          Curated vendor device records
data/imported/<source>.json   Automated importer snapshots
packages/core                 Core validation, merging, and search logic (@opendevicedb/core)
packages/importers            External source data fetchers and normalizers (@opendevicedb/importers)
packages/mcp                  Model Context Protocol server for AI agents (@opendevicedb/mcp)
packages/components           Reusable frontend/WASM UI and processing components (@opendevicedb/components)
site/                         Astro static documentation and catalog site
scripts/                      Automation scripts (triage, validation, WASM build wrappers)
```

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    FS["FilesystemRepository"] -->|SchemaNormative| Schema["schema/device.schema.json"]
    FS -->|CuratedYaml| Devices["data/devices/**/*.yaml"]
    FS -->|ImporterSnapshots| Imported["data/imported/<source>.json"]
    FS -->|CoreLib| CorePkg["packages/core/src/index.ts"]
    FS -->|MCPServer| McpPkg["packages/mcp/src/server.ts"]
    FS -->|AstroSite| SitePkg["site/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Filesystem Mapping to Code Entities*

**Sources:** [SPEC.md:73-84](), [package.json:1-9]()

---

## NPM Scripts and Core Workflows

Root script orchestration delegates execution to monorepo workspaces [package.json:10-30]():

| Script Command | Target Workspace / Script | Description |
|---|---|---|
| `npm run validate` | `@opendevicedb/core` via `node src/cli-validate.ts` | Validates all YAML device records against `schema/device.schema.json` [package.json:11-11](), [packages/core/package.json:10-14]() |
| `npm run import` | `@opendevicedb/importers` | Executes external registry fetchers and writes snapshots to `data/imported/` [package.json:12-12]() |
| `npm run fwupd:index` | `@opendevicedb/importers` | Generates the experimental fwupd declaration index [package.json:13-13]() |
| `npm run build` | `@opendevicedb/core` & `site` | Builds core validation tooling and static site assets [package.json:14-14]() |
| `npm run dev` | `site` | Launches the Astro local development server [package.json:15-15]() |
| `npm run mcp` | `@opendevicedb/mcp` via `node src/server.ts` | Starts the Model Context Protocol stdio server for AI agents [package.json:16-16](), [packages/mcp/src/server.ts:1-54]() |
| `npm run components:build` | `scripts/build-components.ts --write` | Compiles and writes component manifests [package.json:17-17]() |
| `npm run components:check` | `scripts/build-components.ts` | Verifies component manifest synchronization [package.json:18-18]() |
| `npm run probe:build` | `scripts/build-probe-wasm.ts` | Compiles low-level ultrasound probe host WebAssembly [package.json:23-23]() |

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    UserCmd["npm run validate"] -->|InvokesRoot| RootScript["package.json:validate"]
    RootScript -->|ExecutesWorkspace| CoreValidate["packages/core/src/cli-validate.ts"]
    CoreValidate -->|ReadsSchema| SchemaFile["schema/device.schema.json"]
    CoreValidate -->|ReadsYaml| YamlRecords["data/devices/**/*.yaml"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 3: Validation Pipeline Data Flow*

**Sources:** [package.json:10-31](), [packages/core/package.json:1-20](), [packages/mcp/src/server.ts:1-54]()

---

## SPEC.md Core Principles

The project architecture is governed by six core principles (`P1`–`P6`) outlined in `SPEC.md`:

1. **P1 — Files in git are the database**: Curated devices are stored as standalone YAML files under `data/devices/<vendor>/<model>.yaml` [SPEC.md:28-31](). There is no live server-side database; site builds and static endpoints (`/api/index.json`) are generated directly from repository contents [SPEC.md:86-93]().
2. **P2 — Aggregate, don't duplicate**: External databases are snapshot-imported into `data/imported/<source>.json` [SPEC.md:32-36](). Curated YAML records override and enrich these imported records [SPEC.md:33-34](). Standard published protocols (MTP, AirScan) are excluded [SPEC.md:35-36]().
3. **P3 — Claims prevent duplicate work**: A `claims` entry documents active reverse-engineering work scopes with explicit expiration timers [SPEC.md:37-38]().
4. **P4 — AI output is not trusted by default**: Every interface contains a `confidence` rating, and every record includes a `verification` array requiring a reproducible hardware test [SPEC.md:39-41]().
5. **P5 — Legally boring**: Protocol descriptions, original code, and documentation links are hosted. Proprietary firmware images, extracted keys, credentials, and safety function bypasses (Remote ID, geofencing, regulatory limits) are strictly excluded [SPEC.md:42-45]().
6. **P6 — Independent and open**: Source code is licensed under **AGPL-3.0-or-later**, data under **CC-BY-SA-4.0**, and the agent skill file (`packages/mcp/SKILL.md`) is **CC0** to allow broad embedding [SPEC.md:46-46]().

**Sources:** [SPEC.md:26-47]()

---

## POLICY.md Rules and Compliance

Contributions must adhere to the compliance boundaries specified in `POLICY.md`:

- **Accepted Content**: Contributor-written protocol descriptions, message formats, captures, and open-licensed original SDKs, drivers, or replacement firmware [POLICY.md:6-10]().
- **Refused Content**: Proprietary firmware binaries, vendor source code, extracted keys, and tools designed to defeat regulatory safety, compliance, emissions, or physical interlocks [POLICY.md:11-19]().
- **Device Requests (`wanted`)**: Requests violating safety or compliance rules are labelled `policy` and closed [POLICY.md:20-24](). Disputed content can be reported via issues labelled `policy` for review and quarantine [POLICY.md:30-32]().

**Sources:** [POLICY.md:1-32]()

---

# Page: Project Policy, Licensing and News

# Project Policy, Licensing and News

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-DATA.md](LICENSE-DATA.md)
- [POLICY.md](POLICY.md)
- [data/devices/pebble/pebble-time.yaml](data/devices/pebble/pebble-time.yaml)
- [data/devices/ryze/tello.yaml](data/devices/ryze/tello.yaml)
- [data/devices/spotify/car-thing.yaml](data/devices/spotify/car-thing.yaml)
- [news/2026-10-17-hello-opendevicedb.md](news/2026-10-17-hello-opendevicedb.md)
- [news/2026-10-17-whats-inside.md](news/2026-10-17-whats-inside.md)
- [news/2026-11-01-asteroidos-watches.md](news/2026-11-01-asteroidos-watches.md)
- [news/2026-11-10-chdk-components-and-corrections.md](news/2026-11-10-chdk-components-and-corrections.md)

</details>



## Purpose and Scope
This page documents the governance framework, content safety guardrails, intellectual property licensing, evidence standards, and historical changelog infrastructure of OpenDeviceDB. It covers the rules defined in `POLICY.md` and `LICENSE-DATA.md`, the operational semantics for device support claims, and the news/changelog architecture located in the `news/` directory.

---

## 1. Content Policy and Guardrails (`POLICY.md`)

The governance of OpenDeviceDB is codified in `POLICY.md`. The project focuses strictly on interoperability, repair, and legal reverse engineering. Contributions and device requests are filtered through explicit acceptance and refusal criteria.

### Accepted Contributions
- **Protocol Descriptions**: Independent message formats, bus captures, and command sequences produced by contributors [POLICY.md:6-7]().
- **Original Code**: Openly licensed Software Development Kits (SDKs), drivers, and replacement firmware [POLICY.md:8]().
- **External References**: Links to teardowns, Federal Communications Commission (FCC) filings, vendor documentation, and upstream projects [POLICY.md:9]().

### Refused Categories and Safety Guardrails
To maintain legal sustainability and ethical boundaries, contributions are automatically rejected or removed if they include:
- **Proprietary Binaries**: Extracted firmware images, vendor source code, cryptographic keys, certificates, or authentication credentials [POLICY.md:12]().
- **Safety System Bypass**: Mechanisms designed to disable regulatory or physical safety interlocks [POLICY.md:13-16]():
  - Drone Remote ID or geofencing / no-fly zone enforcement.
  - Radio power output, frequency regulatory limits, or emissions controls.
  - Automotive emissions or vehicle safety systems.
  - Medical device safety interlocks.
  - Home appliance safety mechanisms (door locks, thermal cut-outs, microwave interlocks).
- **Unauthorized Access**: Exploits targeting accounts or hardware not owned by the operator [POLICY.md:17]().
- **DRM Circumvention**: Code or documentation intended for copyright infringement [POLICY.md:18]().

### Request Triage and Takedown Workflow
User-submitted device requests (`wanted` issues) undergo screening. Requests violating safety policies are labeled `policy` and closed [POLICY.md:20-23](). Disputed content reported via issues with the `policy` label is immediately hidden pending triage and review [POLICY.md:30-32]().

```mermaid
title "Policy Triage and Issue Workflow"
flowchart TD
  UserSubmission["User GitHub Issue / Contribution"] --> PolicyCheck{"Matches POLICY.md Rules?"}
  PolicyCheck -- "Yes: Open Protocol / Code / Reference" --> Accept["Accept and Merge into Directory"]
  PolicyCheck -- "No: Refused / Safety Bypass / Keys" --> Label["Apply \"policy\" Label"]
  Label --> Close["Close Issue / Hide Content Pending Review"]
```
*Sources: [POLICY.md:1-32]*

---

## 2. Data Licensing and Upstream Provenance (`LICENSE-DATA.md`)

OpenDeviceDB splits intellectual property terms between native repository contents and imported external snapshots.

- **Directory Data and News**: All contents within `data/` and `news/` are licensed under the **Creative Commons Attribution-ShareAlike 4.0 International license (CC BY-SA 4.0)** [LICENSE-DATA.md:1-3]().
- **Imported Snapshots**: Data snapshots ingested into `data/imported/` retain the original licensing terms established by their upstream sources. Each imported record explicitly tracks its license within its snapshot metadata block [LICENSE-DATA.md:5-6]().

```mermaid
title "Data Licensing and Provenance Architecture"
flowchart TD
  RepoData["Repository Data (data/ & news/)"] --> CC["CC BY-SA 4.0 License"]
  ImportedData["Imported Snapshots (data/imported/)"] --> Upstream["Upstream Source License (Recorded in Metadata)"]
  CuratedRecord["Curated Record (data/devices/*)"] --> ProvenanceBlock["provenance: sources: [curated], ai_assisted"]
```
*Sources: [LICENSE-DATA.md:1-7]*, `data/devices/spotify/car-thing.yaml:1-23`

---

## 3. Evidence and Claim Standards

Device support claims follow strict schema definitions to prevent overstating interoperability. Each device record explicitly declares its operational status and validation provenance.

### Status Semantics
- `open-firmware`: Vendor software can be completely replaced with alternatives such as LineageOS, coreboot, or custom firmware (e.g., `spotify/car-thing`, `pebble/pebble-time`) [data/devices/spotify/car-thing.yaml:7](), [data/devices/pebble/pebble-time.yaml:5]().
- `controllable`: Devices operated via open local or network protocols while maintaining stock firmware (e.g., `ryze/tello`) [data/devices/ryze/tello.yaml:8]().
- `partial-protocol`: Protocols or hardware support ports are documented only in part or remain experimental [news/2026-10-17-whats-inside.md:21-23]().

### Provenance Structure
Records explicitly declare whether human curators or automated pipelines generated the entry, preventing speculative hardware claims from entering the production database [data/devices/spotify/car-thing.yaml:19-21]().

```yaml
provenance:
  sources: [curated]
  ai_assisted: false
```
*Sources: [data/devices/spotify/car-thing.yaml:19-22]*, [data/devices/ryze/tello.yaml:24-27]()

---

## 4. News and Release Tracking (`news/`)

Releases, architectural milestones, and dataset metrics are chronicled as Markdown posts within the `news/` directory. Each entry includes frontmatter specifying publication metadata, summaries, and categorized tags.

### Key Release Posts
- **`news/2026-10-17-hello-opendevicedb.md`**: Initial project launch announcement, detailing the MCP server interface (`npx -y @opendevicedb/mcp`), database scale (21,000+ devices), and core licensing terms [news/2026-10-17-hello-opendevicedb.md:1-36]().
- **`news/2026-10-17-whats-inside.md`**: Deep dive into hardware categorization (open firmware vs controllable stock devices) and category breakdowns [news/2026-10-17-whats-inside.md:1-57]().
- **`news/2026-11-01-asteroidos-watches.md`**: Integration of AsteroidOS watch metadata (67 new entries, 3 enriched records) [news/2026-11-01-asteroidos-watches.md:1-42]().
- **`news/2026-11-10-chdk-components-and-corrections.md`**: Addition of CHDK camera firmware targets (191 cameras), browser-based component execution apps, Aquacomputer cooling hwmon integration, and upstream correction protocols [news/2026-11-10-chdk-components-and-corrections.md:1-90]().

```mermaid
title "Changelog and Release Pipeline"
flowchart TD
  MarkdownPost["Markdown Post (news/YYYY-MM-DD-title.md)"] --> FrontmatterParse["Parse Frontmatter (title, date, summary, tags)"]
  FrontmatterParse --> SiteBuild["Astro Site Generation (site/)"]
  SiteBuild --> RSSFeed["RSS and News Feed Endpoints"]
```
*Sources: [news/2026-11-10-chdk-components-and-corrections.md:1-6]*, [news/2026-10-17-hello-opendevicedb.md:1-6]()

---

# Page: Device Data Model and Catalogue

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

# Page: Device Schema and Core Package

# Device Schema and Core Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [SPEC.md](SPEC.md)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/browser.ts](packages/core/src/browser.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/test/core.test.ts](packages/core/test/core.test.ts)
- [schema/device.schema.json](schema/device.schema.json)

</details>



## Purpose and Scope

The `@opendevicedb/core` package provides the foundational data model, YAML loading, JSON schema validation, record merging, and search/lookup routines for the entire OpenDeviceDB ecosystem. It is utilized across the Astro static site (`site/`), the MCP server (`packages/mcp`), and the external database importers (`packages/importers`) as defined in `SPEC.md`. 

This page documents the normative device record schema (`schema/device.schema.json`), the browser-safe type definitions and indexers (`packages/core/src/browser.ts`), the Node.js loading and merging engine (`packages/core/src/index.ts`), and the unit test suite (`packages/core/test/core.test.ts`).

---

## 1. Normative Device Schema (`schema/device.schema.json`)

All curated device records (`data/devices/**/*.yaml`) must conform strictly to `schema/device.schema.json`, which is written against JSON Schema Draft 2020-12 `[schema/device.schema.json:1-3]()`. 

The schema enforces strict validation (`"additionalProperties": false`) across all object levels to prevent typographical errors in device records. The root object requires specific mandatory fields: `id`, `vendor`, `model`, `category`, `status`, and `updated` `[schema/device.schema.json:5-7]`.

### Key Schema Field Specifications

- **`id`**: Must match the pattern `^[a-z0-9]+(-[a-z0-9]+)*/[a-z0-9]+(-[a-z0-9]+)*$` representing `<vendor-slug>/<model-slug>` `[schema/device.schema.json:9]()`.
- **`category`**: Restricted to a closed enum of 34 technology domains (e.g., `drone`, `camera`, `router`, `vacuum-robot`, `medical`, `test-instrument`) `[schema/device.schema.json:13-20]()`.
- **`identifiers`**: Contains optional arrays for hardware fingerprints: `fcc_id`, `usb` (validated via pattern `^[0-9a-f]{4}:[0-9a-f]{4}$`), `ble_names`, `chips`, `sku`, and `zigbee_model` `[schema/device.schema.json:22-33]()`.
- **`status`**: Governs protocol maturity progression: `unknown`, `in-progress`, `partial-protocol`, `controllable`, or `open-firmware` `[schema/device.schema.json:34]()`.
- **`projects` & `freedom`**: Each project entry defines software associated with the device. The nested `freedom` object tracks remaining proprietary dependencies (`nonfree` enum array) and cloud dependency (`cloud` enum: `none`, `setup-only`, `optional`, `required`, `unknown`) `[schema/device.schema.json:56-82]()`.
- **`install`**: R1 install routes detailing installation methods (`host-software`, `web-serial`, `ota-exploit`, etc.), brick risk, reversibility, and guides `[schema/device.schema.json:86-108]()`.

```mermaid
graph TD
    DataYAML["data/devices/vendor/model.yaml"] -->|"parseRecordYaml()"| Parse["JavaScript Object"]
    Parse -->|"validate(record)"| AjvEngine["Ajv2020 Compiler"]
    AjvEngine -->|"schema/device.schema.json"| SchemaCheck{"Is Valid?"}
    SchemaCheck -->|Errors| ErrList["Return Error Array"]
    SchemaCheck -->|Success| ValidRecord["DeviceRecord Entity"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Validation data flow from raw YAML files through AJV validation to validated domain entities.*

**Sources:**
- `schema/device.schema.json`
- `packages/core/src/index.ts`

---

## 2. Browser-Safe Core & Indexing (`packages/core/src/browser.ts`)

To support client-side interactive search and filtering on the static Astro website, `packages/core/src/browser.ts` provides zero-Node.js-dependency utilities, type definitions, slugification functions, and search indexers `[packages/core/src/browser.ts:1-3]()`.

### Core Data Structures and Types

The module exports foundational TypeScript types shared across the codebase:
- `DeviceRecord`: The full representation of a device record `[packages/core/src/browser.ts:38-55]()`.
- `Status`: Union type of protocol maturity states `[packages/core/src/browser.ts:4]()`.
- `Claim`: Tracks active reverse-engineering efforts with expiration dates `[packages/core/src/browser.ts:8]()`.
- `InstallRoute`: Describes methods for deploying open firmware/software `[packages/core/src/browser.ts:22-36]()`.
- `IndexEntry`: A flattened summary projection of a `DeviceRecord` optimized for search indexing `[packages/core/src/browser.ts:104-120]()`.

### Slugification and Effective Status

- **`slugify(s)`**: Normalizes vendor and model strings by stripping diacritics, replacing `+` with `-plus`, stripping non-alphanumeric characters, and collapsing hyphens `[packages/core/src/browser.ts:69-77]()`.
- **`makeId(vendor, model)`**: Combines slugified vendor and model strings into standard identifiers `[packages/core/src/browser.ts:79-81]()`.
- **`effectiveStatus(r, on)`**: Evaluates live claims against the current date. If a record has status `unknown` but holds an active, unexpired claim (`liveClaims(r, on).length > 0`), its effective display status elevates to `in-progress` `[packages/core/src/browser.ts:89-98]()`.

### Indexing and Search Helpers

- **`easiestInstall(r)`**: Computes the minimum install difficulty (`easy`, `medium`, `hard`) across all routes in a record `[packages/core/src/browser.ts:124-127]()`.
- **`bestCloud(r)`**: Calculates the least cloud dependency across associated projects `[packages/core/src/browser.ts:131-134]()`.
- **`toIndexEntry(r, on)`**: Projects a full `DeviceRecord` into a lightweight `IndexEntry` `[packages/core/src/browser.ts:136-152]()`.

```mermaid
graph TD
    Record["DeviceRecord"] -->|"toIndexEntry()"| Entry["IndexEntry"]
    Entry -->|"keys()"| Cache["WeakMap SearchKeys Cache"]
    Cache -->|"search(idx, query)"| Results["Ranked Matching Entries"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Index generation and search cache pipeline in `packages/core/src/browser.ts`.*

**Sources:**
- `packages/core/src/browser.ts`

---

## 3. Node Engine, Loading & Merging (`packages/core/src/index.ts`)

The main entry point `packages/core/src/index.ts` provides Node.js-specific disk operations, YAML parsing, AJV validation compilation, and dataset merging `[packages/core/src/index.ts:1-12]`.

### Validation and Parsing

- **`validate(record)`**: Compiles `schema/device.schema.json` using `ajv/dist/2020.js` with `ajv-formats` on first invocation, caching the compiled validator. Returns an array of human-readable error strings containing instance paths and validation failure messages `[packages/core/src/index.ts:23-31]()`.
- **`parseRecordYaml(text)`**: Parses YAML input and runs `normalizeDates()` to convert YAML Date objects into ISO `YYYY-MM-DD` strings required by the schema `[packages/core/src/index.ts:46-56]()`.

### Dataset Loading and Merging

- **`loadCurated()` & `loadSnapshots()`**: Recursively walks `data/devices` for `.yaml` records and `data/imported` for JSON snapshots respectively `[packages/core/src/browser.ts:66-75]()`.
- **`mergeRecords(a, b)`**: Merges two records where `a` (curated record) takes precedence over `b` (imported snapshot). 
  - Scalar fields prefer `a`.
  - Lists (`aliases`, `identifiers`, `interfaces`, `projects`, `install`, `claims`, `verification`, `sources`) are unioned and deduplicated `[packages/core/src/index.ts:104-123]()`.
  - `status` adopts the further progression rank `[packages/core/src/index.ts:110]()`.
- **`loadAll()`**: Loads all curated records and imported snapshots, merging overlapping identifiers by ID, and returns a sorted array of canonical records `[packages/core/src/index.ts:127-136]()`.

### Lookup Routines

- **`lookup(records, q)`**: Searches a record collection by specific query parameters (`vendor`, `model`, `fcc_id`, `usb`, `ble_name`, `zigbee_model`). Exact hardware identifiers take precedence over name matching `[packages/core/src/index.ts:149-161]()`.

```mermaid
graph TD
    CuratedDir["data/devices/**/*.yaml"] -->|"loadCurated()"| CuratedList["Curated Records"]
    ImportedDir["data/imported/*.json"] -->|"loadSnapshots()"| SnapshotList["Imported Snapshots"]
    CuratedList -->|"mergeRecords()"| MapMerge["Map by Record ID"]
    SnapshotList -->|"mergeRecords()"| MapMerge
    MapMerge -->|"loadAll()"| CanonicalList["Sorted Canonical Records"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Data loading and merge sequence in `packages/core/src/index.ts`.*

**Sources:**
- `packages/core/src/index.ts`

---

## 4. Testing and Invariants (`packages/core/test/core.test.ts`)

The core package test suite (`packages/core/test/core.test.ts`) runs via Node.js native test runner (`node --test`) and validates key invariants `[packages/core/package.json:13]`:

- **Slugification & ID generation**: Verifies that vendor/model strings with special characters (e.g., `Café+ Pro`) normalize correctly `[packages/core/test/core.test.ts:7-11]()`.
- **Record Merging**: Confirms that merging prioritizes advanced status levels and unions project lists without duplicating entries `[packages/core/test/core.test.ts:13-19]()`.
- **Freedom Properties**: Tests that project freedom attributes respect curated overrides and reject invalid non-free enums or malformed structures via AJV validation `[packages/core/test/core.test.ts:21-46]()`.
- **Claims & Effective Status**: Validates active versus expired claim logic (`effectiveStatus`) `[packages/core/test/core.test.ts:48-52]()`.
- **Search & Lookup**: Asserts that `search()` and `lookup()` correctly resolve hardware identifiers (like FCC IDs) and vendor/model queries `[packages/core/test/core.test.ts:54-65]()`.

**Sources:**
- `packages/core/test/core.test.ts`
- `packages/core/package.json`

---

# Page: Hand-written Device Records

# Hand-written Device Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/devices/aquacomputer/aquaero-5-6.yaml](data/devices/aquacomputer/aquaero-5-6.yaml)
- [data/devices/aquacomputer/aquastream-ultimate.yaml](data/devices/aquacomputer/aquastream-ultimate.yaml)
- [data/devices/aquacomputer/aquastream-xt.yaml](data/devices/aquacomputer/aquastream-xt.yaml)
- [data/devices/aquacomputer/d5-next.yaml](data/devices/aquacomputer/d5-next.yaml)
- [data/devices/aquacomputer/farbwerk-360.yaml](data/devices/aquacomputer/farbwerk-360.yaml)
- [data/devices/aquacomputer/farbwerk.yaml](data/devices/aquacomputer/farbwerk.yaml)
- [data/devices/aquacomputer/high-flow-next.yaml](data/devices/aquacomputer/high-flow-next.yaml)
- [data/devices/aquacomputer/high-flow-usb-mps-flow.yaml](data/devices/aquacomputer/high-flow-usb-mps-flow.yaml)
- [data/devices/aquacomputer/leakshield.yaml](data/devices/aquacomputer/leakshield.yaml)
- [data/devices/aquacomputer/octo.yaml](data/devices/aquacomputer/octo.yaml)
- [data/devices/aquacomputer/poweradjust-3.yaml](data/devices/aquacomputer/poweradjust-3.yaml)
- [data/devices/aquacomputer/quadro.yaml](data/devices/aquacomputer/quadro.yaml)
- [data/devices/bosch/home-connect-appliances.yaml](data/devices/bosch/home-connect-appliances.yaml)
- [data/devices/dji/neo-2.yaml](data/devices/dji/neo-2.yaml)
- [data/devices/espruino/bangle-js-2.yaml](data/devices/espruino/bangle-js-2.yaml)
- [data/devices/gaggenau/home-connect-appliances.yaml](data/devices/gaggenau/home-connect-appliances.yaml)
- [data/devices/huawei/alp-l29.yaml](data/devices/huawei/alp-l29.yaml)
- [data/devices/macro-video/s300.yaml](data/devices/macro-video/s300.yaml)
- [data/devices/midea/air-conditioners.yaml](data/devices/midea/air-conditioners.yaml)
- [data/devices/midea/clothes-dryers.yaml](data/devices/midea/clothes-dryers.yaml)
- [data/devices/midea/dehumidifiers.yaml](data/devices/midea/dehumidifiers.yaml)
- [data/devices/midea/dishwashers.yaml](data/devices/midea/dishwashers.yaml)
- [data/devices/midea/front-load-washers.yaml](data/devices/midea/front-load-washers.yaml)
- [data/devices/midea/microwave-ovens.yaml](data/devices/midea/microwave-ovens.yaml)
- [data/devices/midea/refrigerators.yaml](data/devices/midea/refrigerators.yaml)
- [data/devices/midea/top-load-washers.yaml](data/devices/midea/top-load-washers.yaml)
- [data/devices/neff/home-connect-appliances.yaml](data/devices/neff/home-connect-appliances.yaml)
- [data/devices/realtek/rtl8812au.yaml](data/devices/realtek/rtl8812au.yaml)
- [data/devices/realtek/rtl8812bu.yaml](data/devices/realtek/rtl8812bu.yaml)
- [data/devices/xiongmai/ipg-x2-wq-bl.yaml](data/devices/xiongmai/ipg-x2-wq-bl.yaml)

</details>



## Purpose and Scope

This page covers the structure, semantics, and authoring guidelines for curated device records located under `data/devices/<vendor>/<model>.yaml`. Unlike automated scraper snapshots stored in `data/imported/`, hand-written records represent human-curated or AI-assisted technical descriptions of devices with reverse-engineered protocols, host drivers, or open firmware. 

These YAML files serve as the primary source of truth for the OpenDeviceDB catalogue, feeding schema validation tests, website generation, and MCP server lookup tools.

Sources:
- `[data/devices/realtek/rtl8812bu.yaml:1-133]()`
- `[data/devices/dji/neo-2.yaml:1-43]()`

---

## Anatomy of a Curated Record

Each device YAML file conforms strictly to the JSON schema defined in `schema/device.schema.json`. A complete record captures device identifiers, protocol interfaces, installation routes, associated projects, and provenance metadata.

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `id` | string | Unique namespaced identifier (`vendor/model-slug`). |
| `vendor` | string | Canonical manufacturer name. |
| `model` | string | Commercial model designation. |
| `aliases` | string[] | Alternative names, regional brandings, or chip variants. |
| `category` | string | Device class (e.g., `peripheral`, `drone`, `wearable`, `ip-camera`, `phone`). |
| `identifiers` | object | Hardware identifiers (`usb`, `pci`, `bluetooth`, `chips`, `mac_oui`). |
| `status` | string | Lifecycle/openness status (`controllable`, `partial-protocol`, `open-firmware`, `unsupported`). |
| `summary` | string | Comprehensive technical description of protocol state and constraints. |
| `interfaces` | array | Specific communication channels, transports, and specs. |
| `install` | array | Actionable installation routes for drivers, firmware, or tools. |
| `projects` | array | Upstream software projects, libraries, or drivers interacting with the device. |
| `provenance` | object | Attribution, sources list, AI assistance flags, and toolchains used. |

Sources:
- `[data/devices/realtek/rtl8812bu.yaml:1-133]()`
- `[data/devices/xiongmai/ipg-x2-wq-bl.yaml:1-85]()`

---

## Status Values and Evidence Standards

Curated records assign a standardized `status` reflecting the degree of openness and protocol control achieved. Evidence must be backed by links to source code, protocol documentation, or validation logs.

```mermaid
graph TD
    A["DeviceRecord"] --> B["status: open-firmware"]
    A --> C["status: controllable"]
    A --> D["status: partial-protocol"]
    A --> E["status: unsupported"]
    
    B --> B1["Fully open source firmware / toolchains (e.g., Espruino Bangle.js)"]
    C --> C1["Fully driven by upstream/out-of-tree open drivers (e.g., Realtek rtw88)"]
    D --> D1["Reverse-engineered local APIs or partial client implementations (e.g., DJI Neo 2, Macro-Video S300)"]
    E --> E1["Locked firmware or missing documentation"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

Sources:
- `[data/devices/realtek/rtl8812bu.yaml:74-85]()`
- `[data/devices/espruino/bangle-js-2.yaml:1-28]()`
- `[data/devices/dji/neo-2.yaml:5-13]()`

---

## Install Routes and Operational Metadata

The `install` array provides structured paths for deploying software, host drivers, or alternative firmware. Each entry defines installation methods, dependencies, and risk assessments.

```yaml
install:
- project: Linux rtw88 driver
  method: host-software
  guide: https://github.com/morrownr/USB-WiFi/blob/main/home/USB_WiFi_Chipsets.md
  difficulty: easy
  tools:
  - Linux 6.2 or later with linux-firmware
  opens_device: false
  mains_powered: false
  brick_risk: none
  reversible: 'yes'
  notes: 'Plug it in: a recent kernel loads the driver by itself.'
```

Supported installation methods include `host-software`, `usb-bootloader`, `ota-firmware`, and `hardware-mod`. Fields like `brick_risk` (`none`, `low`, `medium`, `high`) and `reversible` (`yes`, `no`, `partial`) protect users by explicitly stating operational hazards.

Sources:
- `[data/devices/realtek/rtl8812bu.yaml:93-105]()`
- `[data/devices/huawei/alp-l29.yaml:16-29]()`

---

## Cross-Vendor Implementation Examples

Curated records span diverse hardware classes, illustrating how different transport layers and proprietary constraints are documented.

### 1. Peripherals and Drivers: Realtek USB Wi-Fi (`realtek/rtl8812bu.yaml`)
Documents USB vendor/product IDs (`0bda:b812`, etc.), reliance on proprietary firmware blobs (`rtw88/rtw8822b_fw.bin`), and integration into the mainline Linux `rtw88` driver stack.

### 2. Drones and Partial Protocols: DJI Neo 2 (`dji/neo-2.yaml`)
Demonstrates local BLE setup over GATT/DUML and Wi-Fi SWUDP/DUML communication. Details experimental MIT-licensed Python clients enabling virtual-stick control and video reception on stock firmware without cloud dependency.

### 3. Wearables and Open Firmware: Espruino Bangle.js 2 (`espruino/bangle-js-2.yaml`)
Represents an `open-firmware` device running programmable JavaScript firmware under the MPL-2.0 license, paired with the Bangle.js App Loader tool.

### 4. Hardware Monitoring: Aquacomputer Peripherals (`aquacomputer/poweradjust-3.yaml`, `leakshield.yaml`)
Covers USB HID transport interfaces exposed via Linux `hwmon` drivers (`aquacomputer_d5next`), documenting sensor inputs (temperature, flow, pressure) while noting that device firmware remains closed-source.

### 5. Smart Home and IoT Appliances: Midea and Home Connect (`midea/refrigerators.yaml`, `bosch/home-connect-appliances.yaml`)
Captures cloud-connected or local API integrations for white goods, categorizing network transports, companion applications, and cloud dependencies.

Sources:
- `[data/devices/realtek/rtl8812bu.yaml:1-133]()`
- `[data/devices/dji/neo-2.yaml:1-43]()`
- `[data/devices/espruino/bangle-js-2.yaml:1-28]()`
- `[data/devices/aquacomputer/poweradjust-3.yaml:1-60]()`

---

## Validation and Core Processing Workflow

Hand-written YAML records are loaded, parsed, and validated against the core TypeScript package (`packages/core`) during CI builds and local testing scripts.

```mermaid
graph TD
    YAML["data/devices/<vendor>/<model>.yaml"] -->|Read & Parse| Parse["packages/core/src/index.ts"]
    Parse --> Validate["packages/core/src/cli-validate.ts"]
    Validate --> Schema["schema/device.schema.json"]
    Schema -->|Pass / Fail| Output["Validation Report / AST"]
    Output --> Detect["packages/core/src/detect.ts"]
    Output --> SiteGen["site/ src/pages/devices/"]
    Output --> MCPServer["packages/mcp/ server.ts"]

    classDef default stroke:#000,fill:#fff,color:#000;
```

The validation pipeline ensures referential integrity, correct vendor slug formatting, valid USB/PCI identifier patterns, and adherence to mandatory provenance fields.

Sources:
- `[data/devices/realtek/rtl8812bu.yaml:1-133]()`
- `[data/devices/dji/neo-2.yaml:1-43]()`

---

# Page: Ultrasound Probe Protocol Specs

# Ultrasound Probe Protocol Specs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/devices/bmv/ul10-5e.yaml](data/devices/bmv/ul10-5e.yaml)
- [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml](data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml)
- [docs/specs/uc5-2s-usb.md](docs/specs/uc5-2s-usb.md)

</details>



## Purpose and Scope

This page provides a deep technical dive into the reverse-engineered protocol specifications, USB transport layers, command framing structures, and envelope/SRI data pipelines for two portable ultrasound probes cataloged in OpenDeviceDB: the **BMV UL10-5E linear probe (`04b4:00f1`)** [data/devices/bmv/ul10-5e.yaml:1-12]() and the **PUIS FX2 convex probe (`04b4:4611`)** [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:1-13](). It details endpoint topologies, host command serialization, packet parsers, and host-side Rust/WASM decoding components.

Sources: [data/devices/bmv/ul10-5e.yaml:1-12](), [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:1-13]()

---

## 1. Hardware Transports and USB Enumeration

Both devices interface via Cypress EZ-USB FX2-based USB architectures requiring vendor-specific bulk and interrupt endpoints. 

### BMV UL10-5E (`04b4:00f1`)
The BMV UL10-5E enumerates at high speed (`480 Mb/s`) with maximum packet sizes of `512 bytes` across bulk OUT endpoints (`01`, `02`, `03`) and bulk IN endpoints (`81`, `82`, `83`) [data/devices/bmv/ul10-5e.yaml:23-23](). Control-IN identity queries target specific request types:
* `c0/b0` (value `0`, index `0`, length `8`) [data/devices/bmv/ul10-5e.yaml:26-27]()
* `c0/bb` (value `3`, index `0`, length `32`) [data/devices/bmv/ul10-5e.yaml:27-27]()
* `c0/bb` (value `3`, index `32`, length `32`) [data/devices/bmv/ul10-5e.yaml:27-27]()

These reads confirm reported text `UL10-5E/ID7` and ASCII version `V1.350` terminated with two NUL bytes [data/devices/bmv/ul10-5e.yaml:35-35]().

### PUIS FX2 Convex Probe (`04b4:4611`)
The PUIS FX2 probe uses bulk OUT `02`, interrupt IN `81` (64-byte descriptor maximum, with Linux adjusting `bInterval` from `0` to `7`), and bulk IN `86`/`88` (512-byte descriptor maximum) [docs/specs/uc5-2s-usb.md:9-13](). Host data requests allocate `16,384 bytes` on DATA endpoint `86` and `512 bytes` on message endpoint `88` [docs/specs/uc5-2s-usb.md:11-13](). Control-IN identity queries use:
* `c0/a6` (value `0000`, index `0000`, length `8`, returning `20 01`, candidate firmware display `1.32`) [docs/specs/uc5-2s-usb.md:20-20]()
* `c0/a9` (value `1f00`, index `0000`, length `32`, returning product text `UC5-2S` and product ID `1435`) [docs/specs/uc5-2s-usb.md:21-21]()
* `c0/a9` (value `1f20`, index `0000`, length `32`, returning storage identity) [docs/specs/uc5-2s-usb.md:22-22]()

Product and storage strings terminate at `ff` [docs/specs/uc5-2s-usb.md:25-25](). Message `PID0` reports raw probe `ID0` and `connection0`, which remain distinct from control-IN product ID `1435` [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:27-28](), [docs/specs/uc5-2s-usb.md:33-35]().

```mermaid
graph TD
    subgraph HostSystem ["Host System (Linux / WASM)"]
        USBHostDriver["USB Host Driver"]
        ConvexDecoder["components/ultrasound/convex-decoder/1.0.0"]
    end

    subgraph ProbeDevice ["USB Ultrasound Hardware"]
        FX2Controller["Cypress FX2 Controller (04b4:4611 / 04b4:00f1)"]
        EndpointOUT["Bulk OUT 02 / OUT 01"]
        EndpointIN["Bulk IN 86 / IN 81 (DATA)"]
        EndpointMsg["Bulk IN 88 / IN 82 (Messages)"]
    end

    USBHostDriver -->|"Transfer 16384B Requests"| EndpointIN
    USBHostDriver -->|"Transfer 512B Requests"| EndpointMsg
    ConvexDecoder -->|"Control/Command OUT"| EndpointOUT
    EndpointIN -->|"Raw RAM Receive Streams"| ConvexDecoder
```
*Figure 1: USB transport and endpoint topology for the convex and linear probes, bridging host software components to device endpoints.*

Sources: [data/devices/bmv/ul10-5e.yaml:23-35](), [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:27-28](), [docs/specs/uc5-2s-usb.md:9-25]()

---

## 2. Command Framing and Lifecycle Planning

Host command serialization relies on fixed-size buffers sent over bulk OUT channels. 

### PUIS FX2 Command Architecture
Static constructor analysis resolves the type 99 command buffer: `DataProcess` constructs `HWCmdMsgBuffer(99, 2)` where field `+4` selects wire type 2 and `GetCmdType` returns internal kind `99` [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:109-112](). 

Start and Freeze commands serialize a `512-byte` packet structured as follows [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:112-115](), [docs/specs/uc5-2s-usb.md:47-53]():
```text
5a5aa5a5 00000002 00000000 00000000 00060001 VALUE 00000002 a5a55a5a
VALUE = 0 for Start; 1 for Freeze
(followed by 480 zero-padding bytes)
```
The command builder and lifecycle planner are implemented in `components/ultrasound/convex-decoder/1.0.0/src/convex_command.rs` and `components/ultrasound/convex-decoder/1.0.0/src/convex_lifecycle.rs` [docs/specs/uc5-2s-usb.md:44-46](). Successful acquisition sequences execute 19 host OUT transfers, consisting of 13 configuration packets, Start, and final Freeze [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:43-45](), [docs/specs/uc5-2s-usb.md:58-61]().

### BMV UL10-5E Command Structure
Native command packets for the UL10-5E are `512 bytes` long, starting with four `5a` bytes, eight zero bytes, up to 124 little-endian `u32` words starting at offset `12`, and four `a5` bytes at offset `508` [data/devices/bmv/ul10-5e.yaml:28-29](). Statically identified commands include Start (`a0020000`) and Freeze (`a0010000`) [data/devices/bmv/ul10-5e.yaml:30-31]().

```mermaid
graph TD
    subgraph LifecycleEngine ["components/ultrasound/convex-decoder/1.0.0"]
        LifecyclePlanner["convex_lifecycle.rs"]
        CommandCodec["convex_command.rs"]
        MessageDecoder["convex_messages.rs"]
    end

    subgraph CommandPayloads ["Serialized 512B Buffers"]
        StartPacket["Start Packet (VALUE=0)"]
        FreezePacket["Freeze Packet (VALUE=1)"]
        ConfigPackets["13x Configuration Packets"]
    end

    LifecyclePlanner -->|"Builds State"| CommandCodec
    CommandCodec -->|"Serializes LE32 Words + Padding"| StartPacket
    CommandCodec -->|"Serializes LE32 Words + Padding"| FreezePacket
    CommandCodec -->|"Serializes Init Stream"| ConfigPackets
    MessageDecoder -->|"Parses 512B IN Messages"| LifecyclePlanner
```
*Figure 2: Host command serialization and lifecycle management mapping state transitions to serialized byte buffers.*

Sources: [data/devices/bmv/ul10-5e.yaml:28-31](), [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:109-115](), [docs/specs/uc5-2s-usb.md:44-61]()

---

## 3. Envelope, SRI, and Stream Pipelines

Raw data streams received from bulk IN endpoints require multi-stage frame parsing and envelope processing.

### Framing and Stream Parsers
The stream parser (`components/ultrasound/convex-decoder/1.0.0/src/framing.rs`) processes global candidate headers of `1,024 bytes` beginning with two little-endian `7fff0000` markers [docs/specs/uc5-2s-usb.md:71-73](). 
* Frame ID is stored as `u32` at offset `0x0c` [docs/specs/uc5-2s-usb.md:74-74]().
* Mode is stored as `u8` at offset `0x10` [docs/specs/uc5-2s-usb.md:74-74]().
* `P` (PRF) is stored as `u16` at offset `0x18` [docs/specs/uc5-2s-usb.md:74-75]().
* `N` (focus lines) is stored as `u16` at offset `0x1c` [docs/specs/uc5-2s-usb.md:75-75]().

Individual lines retain a `32-byte` prefix [docs/specs/uc5-2s-usb.md:75-75](). For mode 0 (`P896`, `N32`), captured groups retain 32 lines of 7,200 bytes (1,800 words) each [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:31-32](), [docs/specs/uc5-2s-usb.md:80-82]().

### BMV UL10-5E Envelope and K0–K4 Pipelines
The BMV UL10-5E processing pipeline computes signed FIR filters, weighted delay/aperture summation, table-driven symmetric FIR `sin/cos`, and hypot envelopes (`K0` through `K4` stages) [data/devices/bmv/ul10-5e.yaml:61-63, 69-71]().
* **K0 → K1 → K2**: Computes mathematical envelopes from hash-verified input groups across all 36 preset/depth address schedules [data/devices/bmv/ul10-5e.yaml:69-72]().
* **K3**: Applies reduction, logarithmic compression, PostDTGC, and binary-32 `UNORM8` round-even policies [data/devices/bmv/ul10-5e.yaml:81-83]().
* **K4**: Preserves quantized bytes while reformatting lanes with clamp-to-edge addressing [data/devices/bmv/ul10-5e.yaml:83-84]().

Active Spatial Resolution Improvement (SRI) temporal state and intermediates (`UNORM8`, `SNORM8`, `SIGNED_INT8`) are mapped statically in the decoder [data/devices/bmv/ul10-5e.yaml:75-77]().

Sources: [data/devices/bmv/ul10-5e.yaml:61-84](), [docs/specs/uc5-2s-usb.md:71-82]()

---

## 4. Software Replay and Component Architectures

To ensure reproducibility without external vendor software or live hardware connection, OpenDeviceDB hosts isolated Rust and WebAssembly (WASM) components.

### Replay Components
* **`components/ultrasound/convex-decoder/1.0.0`**: Shared Rust memory core and acquisition host libraries managing message decoding, command building, and lifecycle rules [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:58-61]().
* **`components/ultrasound/convex-open-image/0.1.0`**: Original Rust/WASM image replay module performing host-side reconstruction of recorded `DATA` payloads using default filter/palette profiles [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:48-57]().
* **`components/ultrasound/convex-open-image/0.1.1`**: Native host replay component verifying receive journals, ordinals, and block hashes before producing candidate image rasters [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:38-47]().

```mermaid
graph TD
    subgraph ComponentRegistry ["Component Registry Space"]
        ConvexDecoderPkg["components/ultrasound/convex-decoder/1.0.0"]
        ConvexOpenImage010["components/ultrasound/convex-open-image/0.1.0"]
        ConvexOpenImage011["components/ultrasound/convex-open-image/0.1.1"]
    end

    subgraph DataFlow ["Pipeline Execution"]
        RawData["Recorded DATA Snapshot (.bin)"]
        FramingParser["framing.rs Parser"]
        EnvelopePipeline["K0-K4 Envelope & SRI Pipeline"]
        WASMArtifact["WASM / Native Raster Output (.png / .rgba)"]
    end

    RawData --> FramingParser
    FramingParser --> ConvexDecoderPkg
    ConvexDecoderPkg --> EnvelopePipeline
    EnvelopePipeline --> ConvexOpenImage011
    ConvexOpenImage011 --> WASMArtifact
    ConvexOpenImage010 -.->|"Older profile"| WASMArtifact
```
*Figure 3: Software component hierarchy and data flow from recorded snapshots to WASM raster output.*

Sources: [data/devices/unknown/puis-fx2-convex-usb-probe-04b4-4611.yaml:38-69](), [docs/specs/uc5-2s-usb.md:111-125]()

---

# Page: Importers Pipeline

# Importers Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/imported/openrazer.json](data/imported/openrazer.json)
- [data/research/fwupd-index.json](data/research/fwupd-index.json)
- [docs/fwupd-index.md](docs/fwupd-index.md)
- [packages/importers/package.json](packages/importers/package.json)
- [packages/importers/src/cli-fwupd-index.ts](packages/importers/src/cli-fwupd-index.ts)
- [packages/importers/src/fwupd-index.ts](packages/importers/src/fwupd-index.ts)
- [packages/importers/src/index.ts](packages/importers/src/index.ts)
- [packages/importers/src/sources/openrazer.ts](packages/importers/src/sources/openrazer.ts)
- [packages/importers/test/fwupd-index.test.ts](packages/importers/test/fwupd-index.test.ts)
- [packages/importers/test/openrazer.test.ts](packages/importers/test/openrazer.test.ts)

</details>



The purpose of this page is to provide a high-level overview of the `packages/importers` pipeline (`@opendevicedb/importers`), which automates the ingestion, parsing, normalization, and validation of device metadata from upstream third-party repositories into unified `DeviceRecord` schemas (`[packages/importers/package.json:1-21]()`). These imported datasets form the baseline snapshot catalogue stored in `data/imported/`, bridging community drivers, tables of hardware, and firmware documentation into OpenDeviceDB's core validation layer.

For detailed anatomy, implementation patterns, and individual domain importers, see the child pages below.

---

## Importers Pipeline Architecture

The ingestion process is driven by an ordered registry of importers exposed by `SOURCES` (`[packages/importers/src/index.ts:43-51]()`). Each source implements a common `Source` interface (`[packages/importers/src/lib.ts]()`) defining asynchronous fetch routines, parsing helpers, and normalization logic that transforms foreign data structures into standardized device records.

```mermaid
graph TD
  sub0[""Upstream Repositories / APIs (GitHub, Table of Hardware, READMEs)""] -->|"fetch() / githubRaw()"| sub1[""Source Importers (packages/importers/src/sources/*.ts)""]
  sub1 -->|"parseReadme() / parseJson()"| sub2[""Raw Items / Device Entities""]
  sub2 -->|"fromDevices() / normalize"| sub3[""DeviceRecord Array""]
  sub3 -->|"finalize()"| sub4[""Validation & Snapshots (data/imported/*.json)""]

  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class sub1,sub3,sub4 code;
```
*Figure 1: High-level data flow through the importers pipeline from upstream fetching to normalized `DeviceRecord` snapshots.*

Sources are executed sequentially or in parallel batches via CLI commands like `npm run import` (`[packages/importers/package.json:10-10]()`), producing reproducible JSON snapshot outputs in `data/imported/`.

Sources: `[packages/importers/src/index.ts:1-51]()`, `[packages/importers/package.json:1-21]()`

---

## 3.1. Writing a Source Importer

Writing a new source importer involves creating a module under `packages/importers/src/sources/` that adheres to the `Source` interface. Shared helper utilities—such as `fetchJson`, `githubRaw`, `clean`, `mapLimit`, and `finalize` (`[packages/importers/src/lib.ts]()`)—handle HTTP retrieval, error management, rate limiting, and schema validation.

For details on the anatomical structure of a source module, camera ID resolution helpers (`camera-ids.ts`), provenance tracking, install route mappings, and test patterns in `packages/importers/test/`, see [Writing a Source Importer](#3.1).

Sources: `[packages/importers/src/sources/openrazer.ts:1-81]()`, `[packages/importers/test/openrazer.test.ts:1-42]()`, `[data/imported/openrazer.json:1-13]()`

---

## 3.2. Camera and Photography Sources

Camera and optical hardware integrations ingest records from projects such as CHDK, libgphoto2, pktriggercord, Magic Lantern, fujihack, and OpenMemories. These sources frequently require complex identity de-duplication, resolving overlapping USB/PTP vendor-model IDs and mapping legacy camera firmware variants onto unified records.

For details on camera source modules and identity de-duplication rules, see [Camera and Photography Sources](#3.2).

Sources: `[packages/importers/src/index.ts:27-31]()`

---

## 3.3. Networking, IoT and Firmware Sources

Networking and smart home ecosystems present large-scale hardware matrices, including OpenWrt Tables of Hardware (ToH), zigbee2mqtt device definitions, ESPHome and Tasmota configurations, cloudcutter flashing profiles, thingino camera firmware, and mobile operating systems like LineageOS and postmarketOS, alongside 3D printer firmwares such as Marlin and Klipper.

For details on parsing complex YAML/JSON hardware databases and firmware support manifests, see [Networking, IoT and Firmware Sources](#3.3).

Sources: `[packages/importers/src/index.ts:2-6]()`, `[packages/importers/src/index.ts:11-16]()`, `[packages/importers/src/index.ts:19-20]()`

---

## 3.4. Peripheral, Input and Lab Device Sources

Peripheral, input device, and laboratory instrument importers ingest hardware identifiers and driver capabilities from projects including openrazer, libratbag, OpenTabletDriver, QMK, libwacom, OpenPrinting/SANE, Betaflight, EdgeTX, and AsteroidOS.

For details on peripheral HID/USB mappings, input driver tables, and specialized lab equipment importers, see [Peripheral, Input and Lab Device Sources](#3.4).

Sources: `[packages/importers/src/index.ts:21-26]()`, `[packages/importers/src/index.ts:32-38]()`, `[packages/importers/src/sources/openrazer.ts:1-81]()`

---

## 3.5. fwupd Declaration Index

The experimental `fwupd` index module (`[packages/importers/src/fwupd-index.ts]()`) provides a specialized research tool separate from the primary physical device catalogue. It parses upstream `fwupd` quirk files (e.g., Logitech HID++, SteelSeries, and UF2 plugins) at an immutable commit revision (`[data/research/fwupd-index.json:1-22]()`) without inferring retail device support, support statuses, or automatic hardware mappings (`[docs/fwupd-index.md:1-51]()`).

```mermaid
graph TD
  sub0[""fwupd/fwupd Upstream Git Repo""] -->|"githubRaw()"| sub1[""parseFwupdQuirks() in packages/importers/src/fwupd-index.ts""]
  sub1 -->|"buildFwupdSampleIndex()"| sub2[""Quirk Declarations""]
  sub2 -->|"npm run fwupd:index"| sub3[""Research Output (data/research/fwupd-index.json)""]
  sub3 -->|"findFwupdDeclarations()"| sub4[""Exact Source-Instance Lookup""]

  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class sub1,sub2,sub3,sub4 code;
```
*Figure 2: Pipeline workflow for the experimental `fwupd` declaration index, keeping quirk sections decoupled from the device catalogue.*

For details on running the CLI tool (`[packages/importers/src/cli-fwupd-index.ts]()`), regression testing (`[packages/importers/test/fwupd-index.test.ts]()`), and architectural boundaries, see [fwupd Declaration Index](#3.5).

Sources: `[docs/fwupd-index.md:1-51]()`, `[packages/importers/src/cli-fwupd-index.ts:1-25]()`, `[packages/importers/src/fwupd-index.ts:1-88]()`, `[packages/importers/test/fwupd-index.test.ts:1-124]()`, `[data/research/fwupd-index.json:1-22]()`

---

# Page: Writing a Source Importer

# Writing a Source Importer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/import.yml](.github/workflows/import.yml)
- [data/imported/chdk.json](data/imported/chdk.json)
- [data/imported/esphome.json](data/imported/esphome.json)
- [data/imported/openrazer.json](data/imported/openrazer.json)
- [data/imported/tasmota.json](data/imported/tasmota.json)
- [data/imported/thingino.json](data/imported/thingino.json)
- [packages/importers/src/camera-ids.ts](packages/importers/src/camera-ids.ts)
- [packages/importers/src/index.ts](packages/importers/src/index.ts)
- [packages/importers/src/lib.ts](packages/importers/src/lib.ts)
- [packages/importers/src/sources/chdk.ts](packages/importers/src/sources/chdk.ts)
- [packages/importers/src/sources/esphome.ts](packages/importers/src/sources/esphome.ts)
- [packages/importers/src/sources/openrazer.ts](packages/importers/src/sources/openrazer.ts)
- [packages/importers/src/sources/tasmota.ts](packages/importers/src/sources/tasmota.ts)
- [packages/importers/src/sources/thingino.ts](packages/importers/src/sources/thingino.ts)
- [packages/importers/test/chdk.test.ts](packages/importers/test/chdk.test.ts)
- [packages/importers/test/importers.test.ts](packages/importers/test/importers.test.ts)
- [packages/importers/test/openrazer.test.ts](packages/importers/test/openrazer.test.ts)

</details>



## Purpose and Scope
This document covers the implementation details of source modules within `packages/importers`. Source importers fetch external hardware databases, device support tables, or firmware repositories (such as CHDK, OpenRazer, ESPHome, and Tasmota) and parse them into canonical `DeviceRecord` arrays. These snapshots are validated and written to `data/imported/` for integration into the OpenDeviceDB catalogue.

---

## 1. Anatomy of a Source Module

A source module conforms to the `Source` interface defined in `packages/importers/src/lib.ts` and registered in the global `SOURCES` array (`[packages/importers/src/index.ts:43-51]()`). Each module is responsible for retrieving raw data (via HTTP, GitHub raw content, or APIs), parsing text, HTML, markdown, or JSON structures, and returning an array of validated `DeviceRecord` objects.

The data flow from raw external artifacts to structured device records is structured as follows:

```mermaid
graph TD
    sub5["External Source Artifacts"]
    sub5 -->|HTML/Markdown/JSON| fn1["Source.fetch() in src/sources/<module>.ts"]
    fn1 -->|Raw Text/DOM| fn2["Parser functions e.g. parseBuilds() or parseReadme()"]
    fn2 -->|Structured Items| fn3["Builder functions e.g. fromBuilds() or fromDevices()"]
    fn3 -->|DeviceRecord[]| fn4["finalize() from src/lib.ts"]
    fn4 -->|Validated Snapshots| db["data/imported/<source>.json"]

    style fn1 fill:#fff,stroke:#000,stroke-width:1px
    style fn2 fill:#fff,stroke:#000,stroke-width:1px
    style fn3 fill:#fff,stroke:#000,stroke-width:1px
    style fn4 fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Importer data transformation pipeline connecting external data to canonical snapshots.*

Sources: `[packages/importers/src/index.ts:1-51]()`, `[packages/importers/src/sources/chdk.ts:100-113]()`, `[packages/importers/src/sources/openrazer.ts:70-80]()`

---

## 2. Shared Helpers (`lib.ts` and `camera-ids.ts`)

The `packages/importers/src/lib.ts` module provides common utility functions for fetching resources, handling GitHub raw requests, cleaning strings, and generating standard freedom statements.

For camera-centric sources (such as Magic Lantern, CHDK, OpenMemories, pktriggercord, and Fujihack), `packages/importers/src/camera-ids.ts` prevents duplicate device entries. Because camera bodies are often referred to by varying commercial names (e.g., "EOS 7D Mark II", "ILCE-7RM2", "Alpha A7R II"), the camera identity module resolves these against existing records loaded from `libgphoto2`.

```mermaid
graph TD
    cam["cameraIdentity(vendor, model)"] -->|slugify & normalize| ck["cameraKey(model, loose)"]
    ck -->|Strict Match| cache["knownCameras() Map"]
    ck -->|Loose Match '~'| cache
    cache -->|Hit Found| merge["Merge with existing DeviceRecord ID & Aliases"]
    cache -->|Miss| newid["makeId(vendor, model)"]

    style cam fill:#fff,stroke:#000,stroke-width:1px
    style ck fill:#fff,stroke:#000,stroke-width:1px
    style cache fill:#fff,stroke:#000,stroke-width:1px
    style merge fill:#fff,stroke:#000,stroke-width:1px
    style newid fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Camera identity resolution flow inside `cameraIdentity()` and `existingCameras()`.*

Sources: `[packages/importers/src/camera-ids.ts:14-61]()`, `[packages/importers/src/sources/chdk.ts:70-74]()`

---

## 3. Provenance and Install Routes

Every `DeviceRecord` generated by an importer must declare its provenance and provide structured installation routes (`InstallRoute[]`) adhering to core validation rules (`[packages/core/src/index.ts]()`).

* **Provenance**: Tracks the origin source name under `provenance: { sources: ["<source-name>"] }` (`[data/imported/chdk.json:8]()`, `[data/imported/openrazer.json:8]()`).
* **Install Routes**: Define how software or firmware is loaded onto the hardware. Supported methods include `sd-card`, `host-software`, `serial`, `ota-exploit`, `web-serial`, and `usb-bootloader` (`[packages/importers/src/sources/chdk.ts:45-57]()`, `[packages/importers/src/sources/openrazer.ts:61-64]()`). Fields detail difficulty, brick risk, reversibility, required tools, and firmware constraints.

Sources: `[packages/importers/src/sources/chdk.ts:45-57]()`, `[packages/importers/src/sources/openrazer.ts:61-65]()`, `[data/imported/chdk.json:1-13]()`

---

## 4. Test Patterns and CI Integration

Importers are thoroughly tested using Node's native test runner (`node:test`) under `packages/importers/test/`. Tests mock network inputs or raw HTML/Markdown snippets to verify parser robustness, alias splitting, platform mapping, and core schema validation via `validate()` (`[packages/importers/test/chdk.test.ts:30-55]()`, `[packages/importers/test/openrazer.test.ts:23-42]()`).

In production, importers are executed locally or via GitHub Actions workflow (`[.github/workflows/import.yml:1-39]()`), which runs `npm run import -- <source>`, validates snapshots, and commits changes back to `data/imported/`.

Sources: `[.github/workflows/import.yml:1-40]`, `[packages/importers/test/chdk.test.ts:1-67]()`, `[packages/importers/test/openrazer.test.ts:1-42]()`

---

# Page: Camera and Photography Sources

# Camera and Photography Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/import.yml](.github/workflows/import.yml)
- [data/imported/chdk.json](data/imported/chdk.json)
- [data/imported/fujihack.json](data/imported/fujihack.json)
- [data/imported/magiclantern.json](data/imported/magiclantern.json)
- [data/imported/openmemories.json](data/imported/openmemories.json)
- [data/imported/openwrt.json](data/imported/openwrt.json)
- [data/imported/pktriggercord.json](data/imported/pktriggercord.json)
- [packages/importers/src/camera-ids.ts](packages/importers/src/camera-ids.ts)
- [packages/importers/src/sources/chdk.ts](packages/importers/src/sources/chdk.ts)
- [packages/importers/src/sources/fujihack.ts](packages/importers/src/sources/fujihack.ts)
- [packages/importers/src/sources/magiclantern.ts](packages/importers/src/sources/magiclantern.ts)
- [packages/importers/src/sources/openmemories.ts](packages/importers/src/sources/openmemories.ts)
- [packages/importers/src/sources/openwrt.ts](packages/importers/src/sources/openwrt.ts)
- [packages/importers/src/sources/pktriggercord.ts](packages/importers/src/sources/pktriggercord.ts)
- [packages/importers/test/cameras.test.ts](packages/importers/test/cameras.test.ts)
- [packages/importers/test/chdk.test.ts](packages/importers/test/chdk.test.ts)
- [packages/importers/test/openwrt.test.ts](packages/importers/test/openwrt.test.ts)

</details>



## Purpose and Scope

This leaf page details the implementation of camera and photography source importers within `packages/importers/src/sources/` [packages/importers/src/sources/chdk.ts:1-113](), `packages/importers/src/sources/pktriggercord.ts:1-124](), and `packages/importers/src/sources/fujihack.ts:1-104](). It covers the canonical camera identity de-duplication and merging architecture located in `packages/importers/src/camera-ids.ts:1-61]()`, which prevents duplicate records when multiple sources reference the same camera model under different regional spellings or catalog designations.

---

## Camera Identity De-duplication and Merging

Cameras are frequently sold under different regional names (e.g., European IXUS branding versus American PowerShot / ELPH branding, or Sony Alpha vs. ILCE series designations) and are tracked by multiple upstream repositories. To prevent splintered entries, `packages/importers/src/camera-ids.ts` implements a normalization and lookup engine that merges newly imported camera records into existing records (predominantly sourced from `libgphoto2`).

### Key Functions and Data Flow

- `cameraKey(model: string, loose = true): string`: Defined in `packages/importers/src/camera-ids.ts:14-24()`, this function transforms model names into normalized slugs. It strips vendor prefixes (e.g., `Canon-`, `EOS-`, `Alpha-`, `ILCE-`, `DSC-`, `Pentax-`), maps roman numerals to digits (`ii` $\rightarrow$ `2`, `iii` `->` `3`), and optionally drops feature suffixes (`IS`, `HS`, `Ti`) when `loose` is set to `true`.
- `existingCameras(records: DeviceRecord[]): Map<string, DeviceRecord | null>`: Defined in `packages/importers/src/camera-ids.ts:30-42()`, this builds a lookup index mapping strict and loose keys (`~` prefix) to existing `DeviceRecord` entries. Ambiguous loose keys matching multiple distinct records map to `null`.
- `knownCameras(): Map<string, DeviceRecord | null>`: Defined in `packages/importers/src/camera-ids.ts:47-50()`, this reads snapshot files via `loadSnapshots()` [packages/importers/src/camera-ids.ts:5-48]() and filters for `libgphoto2` records.
- `cameraIdentity(vendor: string, model: string, known = knownCameras())`: Defined in `packages/importers/src/camera-ids.ts:56-61()`, this checks the `known` map. If a match is found via strict or loose keys, it returns the existing record's `id`, `vendor`, and `model`, appending the variant name to `aliases`. Otherwise, it generates a new ID via `makeId(vendor, model)` [packages/importers/src/camera-ids.ts:5-60]().

```mermaid
graph TD
    sub:Input["Raw Vendor & Model Name"] --> fnKey["cameraKey(model, loose)"]
    fnKey --> slug["Normalized Slug"]
    slug --> checkStrict["Strict Key Lookup"]
    slug --> checkLoose["Loose Key Lookup"]
    checkStrict -- "Hit" --> mergeId["Existing Canonical ID"]
    checkLoose -- "Unique Hit" --> mergeId
    checkLoose -- "Ambiguous Match" --> fallback["makeId(vendor, model)"]
    checkStrict -- "Miss" --> fallback
    mergeId --> out["Merged DeviceRecord Identity"]
    fallback --> out
```
Sources: `packages/importers/src/camera-ids.ts:1-61()`, `packages/importers/test/cameras.test.ts:1-41()`

---

## CHDK Importer

The CHDK (Canon Hack Development Kit) importer (`packages/importers/src/sources/chdk.ts:1-114]`) scrapes autobuild tables from `mighty-hoernsche.de` [packages/importers/src/sources/chdk.ts:13-13]() to extract firmware builds for Canon PowerShot and IXUS compact cameras.

### Implementation Details

- `parseBuilds(html: string, trunk: boolean): ChdkBuild[]`: Defined in `packages/importers/src/sources/chdk.ts:22-37()`, this function parses HTML rows, extracts model strings, firmware versions, and platform codes from zip download links.
- `splitNames(model: string)`: Defined in `packages/importers/src/sources/chdk.ts:40-43()`, this splits combined model strings (e.g., `"PowerShot SD880 IS / IXUS 870 IS"`) into a primary model name and secondary aliases.
- `fromBuilds(builds: ChdkBuild[], known = knownCameras(), date = today())`: Defined in `packages/importers/src/sources/chdk.ts:62-98()`, this groups builds by platform, invokes `cameraIdentity` to merge with existing records [packages/importers/src/sources/chdk.ts:74-74](), and constructs a `DeviceRecord` with status `"controllable"`, an `sd-card` installation route [packages/importers/src/sources/chdk.ts:45-57](), and `GPL-2.0-only` firmware freedom notes [packages/importers/src/sources/chdk.ts:90-91]().

```mermaid
graph TD
    HTML["mighty-hoernsche.de HTML"] --> parse["parseBuilds()"]
    parse --> builds["ChdkBuild[] Array"]
    builds --> group["Group by Platform & Model"]
    group --> identity["cameraIdentity()"]
    identity --> record["DeviceRecord (status: controllable)"]
    record --> validate["Validation & Snapshot Write"]
```
Sources: `packages/importers/src/sources/chdk.ts:1-114()`, `packages/importers/test/chdk.test.ts:1-68()`

---

## pktriggercord Importer

The `pktriggercord` importer (`packages/importers/src/sources/pktriggercord.ts:1-124]`) extracts Pentax and Samsung DSLR support data from `asalamon74/pktriggercord` [packages/importers/src/sources/pktriggercord.ts:17-17](), reading both `pslr_model.c` and `README.md` at a pinned commit revision fetched via `headRevision()` [packages/importers/src/sources/pktriggercord.ts:107-112]().

### Implementation Details

- `parseModels(c: string)`: Defined in `packages/importers/src/sources/pktriggercord.ts:21-23()`, extracts model strings from C initializer arrays.
- `parseReadme(md: string)`: Defined in `packages/importers/src/sources/pktriggercord.ts:44-63()`, classifies cameras into support tiers (`supported`, `limited`, `testing`, `not-working`) [packages/importers/src/sources/pktriggercord.ts:31-31]() based on Markdown section headers [packages/importers/src/sources/pktriggercord.ts:37-37](), extracting firmware constraints and bug notes from HTML tags [packages/importers/src/sources/pktriggercord.ts:55-56]().
- `fromModel(...)`: Defined in `packages/importers/src/sources/pktriggercord.ts:82-104()`, maps supported/limited tiers to `"controllable"` or `"partial-protocol"` statuses, registers the `Pentax remote control (SCSI over USB)` interface [packages/importers/src/sources/pktriggercord.ts:99-99](), and establishes host-software installation routes [packages/importers/src/sources/pktriggercord.ts:65-79]().

```mermaid
graph TD
    Repo["GitHub asalamon74/pktriggercord"] --> fetch["headRevision() & githubRaw()"]
    fetch --> cFile["pslr_model.c"]
    fetch --> mdFile["README.md"]
    cFile --> parseM["parseModels()"]
    mdFile --> parseR["parseReadme()"]
    parseM & parseR --> fromModel["fromModel()"]
    fromModel --> rec["DeviceRecord (SCSI over USB interface)"]
```
Sources: `packages/importers/src/sources/pktriggercord.ts:1-124()`, `data/imported/pktriggercord.json:1-40()`

---

## Fujihack Importer

The `fujihack` importer (`packages/importers/src/sources/fujihack.ts:1-104]`) performs a shallow, sparse git clone of `fujihack/fujihack` [packages/importers/src/sources/fujihack.ts:18-18]() to parse C header files inside `/model/*.h` [packages/importers/src/sources/fujihack.ts:82-82]().

### Implementation Details

- `parseHeader(file: string, text: string)`: Defined in `packages/importers/src/sources/fujihack.ts:33-37()`, parses `#define MODEL_NAME` and extracts firmware version numbers from file names (e.g., `xt2_440.h` $\rightarrow$ firmware `4.40`).
- `fromPorts(...)`: Defined in `packages/importers/src/sources/fujihack.ts:52-74()`, creates records with status `"partial-protocol"`. If the firmware matches documented upstream experimental debugger ports (`DEBUGGER_PORTS`) [packages/importers/src/sources/fujihack.ts:25-28](), an `sd-card` installation route with high brick risk and partial reversibility is attached [packages/importers/src/sources/fujihack.ts:39-50]().

```mermaid
graph TD
    Git["Sparse Git Clone /model/*.h"] --> read["readModels()"]
    read --> parse["parseHeader()"]
    parse --> ports["FujiPort[] Array"]
    ports --> checkDebug["Check DEBUGGER_PORTS whitelist"]
    checkDebug -- "Whitelisted" --> inst["Attach SD-Card Install Route (High Brick Risk)"]
    checkDebug -- "Research Header Only" --> noInst["Partial Protocol Record Without Install Route"]
    inst & noInst --> out["DeviceRecord[] Collection"]
```
Sources: `packages/importers/src/sources/fujihack.ts:1-104()`, `data/imported/fujihack.json:1-19()`

---

# Page: Networking, IoT and Firmware Sources

# Networking, IoT and Firmware Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/imported/cloudcutter.json](data/imported/cloudcutter.json)
- [data/imported/coreboot.json](data/imported/coreboot.json)
- [data/imported/esphome.json](data/imported/esphome.json)
- [data/imported/gadgetbridge.json](data/imported/gadgetbridge.json)
- [data/imported/klipper.json](data/imported/klipper.json)
- [data/imported/libgphoto2.json](data/imported/libgphoto2.json)
- [data/imported/lineageos.json](data/imported/lineageos.json)
- [data/imported/marlin.json](data/imported/marlin.json)
- [data/imported/openrgb.json](data/imported/openrgb.json)
- [data/imported/openwrt.json](data/imported/openwrt.json)
- [data/imported/pktriggercord.json](data/imported/pktriggercord.json)
- [data/imported/postmarketos.json](data/imported/postmarketos.json)
- [data/imported/rockbox.json](data/imported/rockbox.json)
- [data/imported/rtl_433.json](data/imported/rtl_433.json)
- [data/imported/tasmota.json](data/imported/tasmota.json)
- [data/imported/tuya-local.json](data/imported/tuya-local.json)
- [data/imported/valetudo.json](data/imported/valetudo.json)
- [data/imported/zigbee2mqtt.json](data/imported/zigbee2mqtt.json)
- [data/imported/zwave-js.json](data/imported/zwave-js.json)
- [packages/importers/src/lib.ts](packages/importers/src/lib.ts)
- [packages/importers/src/sources/cloudcutter.ts](packages/importers/src/sources/cloudcutter.ts)
- [packages/importers/src/sources/esphome.ts](packages/importers/src/sources/esphome.ts)
- [packages/importers/src/sources/libgphoto2.ts](packages/importers/src/sources/libgphoto2.ts)
- [packages/importers/src/sources/lineageos.ts](packages/importers/src/sources/lineageos.ts)
- [packages/importers/src/sources/openrgb.ts](packages/importers/src/sources/openrgb.ts)
- [packages/importers/src/sources/openwrt.ts](packages/importers/src/sources/openwrt.ts)
- [packages/importers/src/sources/pktriggercord.ts](packages/importers/src/sources/pktriggercord.ts)
- [packages/importers/src/sources/rtl_433.ts](packages/importers/src/sources/rtl_433.ts)
- [packages/importers/src/sources/tasmota.ts](packages/importers/src/sources/tasmota.ts)
- [packages/importers/src/sources/zigbee2mqtt.ts](packages/importers/src/sources/zigbee2mqtt.ts)
- [packages/importers/test/cameras.test.ts](packages/importers/test/cameras.test.ts)
- [packages/importers/test/cloudcutter.test.ts](packages/importers/test/cloudcutter.test.ts)
- [packages/importers/test/openwrt.test.ts](packages/importers/test/openwrt.test.ts)
- [packages/importers/test/zigbee2mqtt.test.ts](packages/importers/test/zigbee2mqtt.test.ts)

</details>



This page documents the importer modules in `packages/importers/src/sources/` that ingest hardware catalogues, device indices, and firmware compatibility registries for networking equipment, IoT devices, smart home hubs, mobile platforms, and 3D printing controllers [packages/importers/src/sources/openwrt.ts:1-12, packages/importers/src/sources/zigbee2mqtt.ts:1-6, packages/importers/src/sources/esphome.ts:1-5](). These data pipelines transform third-party upstream datasets into normalized `DeviceRecord` entries stored under `data/imported/` [data/imported/openwrt.json:1-8, data/imported/zigbee2mqtt.json:1-8, data/imported/esphome.json:1-8]().

---

## OpenWrt Table of Hardware (ToH) Pipeline

The OpenWrt ToH importer parses the official dataset dump (`toh.json`) provided by the OpenWrt wiki [packages/importers/src/sources/openwrt.ts:1-10](). It filters entries based on support status, maps device types to catalog categories, and constructs installation routes linked to the official OpenWrt Firmware Selector [packages/importers/src/sources/openwrt.ts:14-34, 56-91]().

### Data Flow and Parsing Architecture

```mermaid
graph TD
    subgraph "Upstream Source"
        A["toh.json Data Dump"] -->|fetchJson| B["fromToh() Parser"]
    end
    subgraph "Processing Logic in openwrt.ts"
        B --> C["tohCategory() deviceType mapping"]
        B --> D["releaseImage() URL matching"]
        B --> E["imageProfiles() profiles.json mapping"]
        B --> F["tohInstall() INSTALL_WAYS regex rules"]
    end
    subgraph "Normalized Output"
        C --> G["DeviceRecord category"]
        D --> H["Firmware Selector URL"]
        E --> H
        F --> I["InstallRoute array"]
        G --> J["data/imported/openwrt.json"]
        H --> J
        I --> J
    end
```
*Sources: [packages/importers/src/sources/openwrt.ts:1-112](), [data/imported/openwrt.json:1-16](), [packages/importers/test/openwrt.test.ts:1-91]()*

### Key Functions and Transformation Logic

- `tohCategory(deviceType)`: Maps OpenWrt string values like `"wifi router"`, `"travel router"`, and `"modem"` to normalized categories (`router`, `single-board`, `ip-camera`, `other`) [packages/importers/src/sources/openwrt.ts:15-33]().
- `releaseImage(u)`: Extracts release directory, version, target architecture, and filename from download URLs [packages/importers/src/sources/openwrt.ts:62-65]().
- `imageProfiles(profilesJson)`: Builds a `Map` linking image filenames to profile IDs using `profiles.json` datasets [packages/importers/src/sources/openwrt.ts:68-72]().
- `tohInstall(e, profiles)`: Iterates through `INSTALL_WAYS` rule matching arrays to generate `InstallRoute` objects complete with difficulty ratings, required tools, brick risks, and firmware selector integration [packages/importers/src/sources/openwrt.ts:74-111, packages/importers/test/openwrt.test.ts:23-42]().

Sources: `[packages/importers/src/sources/openwrt.ts:1-212]`, `[data/imported/openwrt.json:1-16]`, `[packages/importers/test/openwrt.test.ts:1-92]`

---

## Zigbee2MQTT Integration Registry

The Zigbee2MQTT importer reads adapter converter definitions from the `zigbee-herdsman-converters` ecosystem, extracting vendors, models, zigbee model fingerprints, and exposure types [packages/importers/src/sources/zigbee2mqtt.ts:1-17]().

### Device Identity and Pairing Routing

```mermaid
graph TD
    subgraph "Code Space: packages/importers/src/sources/zigbee2mqtt.ts"
        A["Z2mDefinition[] Array"] -->|fromDefinitions()| B["z2mCategory() Description & Expose Analysis"]
        A --> C["z2mInstall() Pairing Route Builder"]
        C --> D["z2mPage() URL Slug Normalization"]
    end
    subgraph "Output Space: data/imported/zigbee2mqtt.json"
        B --> E["DeviceRecord Record Generation"]
        C --> E
        D --> E
        E --> F["Validation via @opendevicedb/core"]
    end
```
*Sources: [packages/importers/src/sources/zigbee2mqtt.ts:1-112](), [data/imported/zigbee2mqtt.json:1-15](), [packages/importers/test/zigbee2mqtt.test.ts:1-86]()*

### Implementation Details

- `z2mCategory(description, exposes)`: Evaluates regex pattern matching against device descriptions (`DESCRIPTION_CATEGORIES`) and falls back to expose arrays (`light`, `switch`, `sensor`) [packages/importers/src/sources/zigbee2mqtt.ts:20-40]().
- `z2mInstall(page, pages, customFirmware)`: Produces pairing installation routes. When dealing with specialized conversions like the `LYWSD03MMC`, it preserves firmware prerequisites separately from native Zigbee models [packages/importers/src/sources/zigbee2mqtt.ts:58-76, packages/importers/test/zigbee2mqtt.test.ts:30-57]().
- `z2mPage(model)`: Normalizes model slugs to align with docgen requirements, substituting characters like `+` and `&` with `_` [packages/importers/src/sources/zigbee2mqtt.ts:47-50, packages/importers/test/zigbee2mqtt.test.ts:24-28]().

Sources: `[packages/importers/src/sources/zigbee2mqtt.ts:1-160]`, `[data/imported/zigbee2mqtt.json:1-15]`, `[packages/importers/test/zigbee2mqtt.test.ts:1-87]`

---

## ESPHome and Tasmota Importers

The ESPHome importer parses YAML frontmatter from `esphome/esphome-devices` markdown files (`src/docs/devices/<name>/index.md`) [packages/importers/src/sources/esphome.ts:1-7](). Similarly, the Tasmota importer ingests device templates from Blakadder's repository [packages/importers/src/sources/tasmota.ts:1-6]().

### Chip Architecture and Mains Detection

| Importer | Source Repository / Format | Chip Mappings (`identifiers.chips`) | Install Method Routing |
| :--- | :--- | :--- | :--- |
| **ESPHome** | `esphome/esphome-devices` (Markdown + YAML Frontmatter) | `ESP8266`, `ESP32`, `BK72xx`, `RTL87xx`, `RP2040` [packages/importers/src/sources/esphome.ts:23-31]() | `web-serial`, `ota-exploit`, `serial`, `usb-bootloader` [packages/importers/src/sources/esphome.ts:74-123]() |
| **Tasmota** | `templates.blakadder.com` (JSON Templates) | `ESP8266`, `ESP32-C3`, `CB2S`, `WBR2` [data/imported/tasmota.json:8-16]() | `serial`, `web-serial`, `ota-exploit` (tuya-convert) [data/imported/tasmota.json:8-16]() |

- `esphomeInstall(...)`: Determines installation routes based on `difficulty` levels (1 to 5) and `made-for-esphome` flags, applying mains warnings (`MAINS_WARNING`) for plugs and wall switches [packages/importers/src/sources/esphome.ts:42-123]().
- `esphomeChips(...)`: Splits board strings and maps them to canonical chip family identifiers [packages/importers/src/sources/esphome.ts:34-35]().

Sources: `[packages/importers/src/sources/esphome.ts:1-168]`, `[data/imported/esphome.json:1-17]`, `[data/imported/tasmota.json:1-16]`

---

## Cloudcutter and OTA Exploit Sources

Cloudcutter and Tuya-convert integrations capture devices that rely on stock Tuya firmware vulnerabilities for over-the-air flashing without physical disassembly [packages/importers/src/sources/esphome.ts:87-96, data/imported/tasmota.json:14-16]().

- **Exploit Constraint Handling**: Importers flag firmware constraints explicitly (e.g. restricting `tuya-convert` to pre-2020 patches and `tuya-cloudcutter` to listed vulnerable profile versions) [packages/importers/src/sources/esphome.ts:88-95]().
- **Reversibility and Risk Assessment**: Routes generated via OTA exploits are classified with `method: "ota-exploit"`, `brick_risk: "low"`, and `reversible: "partial"` [packages/importers/src/sources/esphome.ts:88-95]().

Sources: `[packages/importers/src/sources/esphome.ts:1-168]`, `[data/imported/cloudcutter.json:1-10]`, `[data/imported/tasmota.json:1-16]`

---

## Mobile and Embedded Firmware Sources

Other specialized networking, mobile, and firmware ecosystem sources include:
- **LineageOS & postmarketOS**: Ingests device trees, kernel configurations, and supported hardware flags for mobile handsets and single-board computers [data/imported/lineageos.json:1-10, data/imported/postmarketos.json:1-10]().
- **Marlin & Klipper**: Parses printer configuration repositories and board definitions for 3D printing controllers and CNC firmware [data/imported/marlin.json:1-10, data/imported/klipper.json:1-10]().
- **Thingino & Coreboot**: Processes open-source IP camera firmware matrices and libre BIOS/UEFI motherboard compatibility records [data/imported/coreboot.json:1-10]().

Sources: `[data/imported/lineageos.json:1-10]`, `[data/imported/postmarketos.json:1-10]`, `[data/imported/marlin.json:1-10]`, `[data/imported/klipper.json:1-10]`, `[data/imported/coreboot.json:1-10]`

---

# Page: Peripheral, Input and Lab Device Sources

# Peripheral, Input and Data Source Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/imported/asteroidos.json](data/imported/asteroidos.json)
- [data/imported/betaflight.json](data/imported/betaflight.json)
- [data/imported/edgetx.json](data/imported/edgetx.json)
- [data/imported/libratbag.json](data/imported/libratbag.json)
- [data/imported/libwacom.json](data/imported/libwacom.json)
- [data/imported/openprinting.json](data/imported/openprinting.json)
- [data/imported/openrazer.json](data/imported/openrazer.json)
- [data/imported/opentabletdriver.json](data/imported/opentabletdriver.json)
- [data/imported/qmk.json](data/imported/qmk.json)
- [data/imported/sane.json](data/imported/sane.json)
- [packages/importers/src/index.ts](packages/importers/src/index.ts)
- [packages/importers/src/sources/asteroidos.ts](packages/importers/src/sources/asteroidos.ts)
- [packages/importers/src/sources/betaflight.ts](packages/importers/src/sources/betaflight.ts)
- [packages/importers/src/sources/edgetx.ts](packages/importers/src/sources/edgetx.ts)
- [packages/importers/src/sources/libratbag.ts](packages/importers/src/sources/libratbag.ts)
- [packages/importers/src/sources/libwacom.ts](packages/importers/src/sources/libwacom.ts)
- [packages/importers/src/sources/openprinting.ts](packages/importers/src/sources/openprinting.ts)
- [packages/importers/src/sources/openrazer.ts](packages/importers/src/sources/openrazer.ts)
- [packages/importers/src/sources/opentabletdriver.ts](packages/importers/src/sources/opentabletdriver.ts)
- [packages/importers/src/sources/qmk.ts](packages/importers/src/sources/qmk.ts)
- [packages/importers/test/asteroidos.test.ts](packages/importers/test/asteroidos.test.ts)
- [packages/importers/test/betaflight.test.ts](packages/importers/test/betaflight.test.ts)
- [packages/importers/test/edgetx.test.ts](packages/importers/test/edgetx.test.ts)
- [packages/importers/test/libratbag.test.ts](packages/importers/test/libratbag.test.ts)
- [packages/importers/test/openrazer.test.ts](packages/importers/test/openrazer.test.ts)
- [packages/importers/test/opentabletdriver.test.ts](packages/importers/test/opentabletdriver.test.ts)

</details>



## Purpose and Scope

This page documents the peripheral, input, wearable, and laboratory device importers located in `packages/importers/src/sources/`. These modules bridge external upstream device declarations—such as Linux kernel drivers (`openrazer`), gaming peripheral configuration databases (`libratbag`), user-mode graphic tablet configs (`opentabletdriver`), and wearable operating system registries (`asteroidos`)—into normalized OpenDeviceDB `DeviceRecord` JSON snapshots stored under `data/imported/`.

Sources are registered in priority order within the central `SOURCES` registry array [packages/importers/src/index.ts:44-51](). Each importer conforms to the `Source` interface [packages/importers/src/lib.ts:39-40](), implementing a custom `fetch()` routine that retrieves remote assets, parses structured text or configuration formats, normalizes identifiers, and produces valid records for validation via `@opendevicedb/core`.

---

## 1. Peripheral and Gaming Input Importers

Peripherals like keyboards, mice, graphic tablets, and lighting controllers often maintain rich device lists in custom configuration languages, INI files, or Markdown documentation tables. Importers for these devices extract hardware identifiers (such as USB `VID:PID` pairs) and vendor/model strings, merging connection variants while preserving distinct editions.

### OpenRazer (`openrazer`)

The OpenRazer importer parses the upstream `README.md` device support tables from the `openrazer/openrazer` repository [packages/importers/src/sources/openrazer.ts:11-30](). 

- **Parsing Strategy**: `parseReadme()` locates the `## Device Support` heading, iterates through Markdown subheadings (`###`) for categorization, and matches table rows containing device names and USB `VID:PID` identifiers [packages/importers/src/sources/openrazer.ts:17-30]().
- **Name Normalization**: `splitName()` strips connection suffixes like `(Wired)`, `(Wireless)`, or `(Receiver)`, merging variant IDs into a single record while preserving years and distinct editions [packages/importers/src/sources/openrazer.ts:33-42]().
- **Record Construction**: `fromDevices()` generates records with `status: "controllable"` and attaches provenance linking back to the precise GitHub release reference [packages/importers/src/sources/openrazer.ts:47-68]().

```mermaid
graph TD
    A["fetchJson() /api/repos/openrazer/openrazer/releases/latest"] --> B["githubRaw() README.md"]
    B --> C["parseReadme() extract tables & sections"]
    C --> D["splitName() clean connection variants"]
    D --> E["fromDevices() build DeviceRecord[]"]
    E --> F["finalize() validate against core schema"]

    subgraph "Code Entity Space"
    C
    D
    E
    end

    Sources: packages/importers/src/sources/openrazer.ts:11-80
```

### Libratbag (`libratbag`)

The `libratbag` importer parses `.device` INI-style configuration files from `libratbag/libratbag` [packages/importers/src/sources/libratbag.ts:10-25]().

- **Parsing Strategy**: `parseDevice()` extracts the `[Device]` section, reading `DeviceMatch` keys containing semicolon-delimited bus and `VID:PID` identifiers (e.g., `usb:046d:4082`, `bluetooth:046d:b023`) [packages/importers/src/sources/libratbag.ts:17-25]().
- **Vendor/Model Splitting**: `splitName()` parses multi-model slash listings (e.g., `Logitech Gaming Mouse G102/G103/G203`) into discrete model identifiers while discarding generic chip profiles and protocol entries [packages/importers/src/sources/libratbag.ts:37-56]().

Sources: [packages/importers/src/sources/openrazer.ts:1-81](), [packages/importers/src/sources/libratbag.ts:1-101]()

---

## 2. Graphic Tablet and Wearable Importers

Graphic tablets and smartwatches require specialized parsing of directory structures, configuration JSON files, and compatibility matrices.

### OpenTabletDriver (`opentabletdriver`)

The `opentabletdriver` importer crawls configuration files under `OpenTabletDriver.Configurations/Configurations/` and cross-references support states in `TABLETS.md` [packages/importers/src/sources/opentabletdriver.ts:11-40]().

- **Configuration Parsing**: `parseConfig()` reads JSON files containing `DigitizerIdentifiers` and `AuxiliaryDeviceIdentifiers`, normalizing `VendorID` and `ProductID` integers into zero-padded hexadecimal strings [packages/importers/src/sources/opentabletdriver.ts:20-29]().
- **Status Integration**: `parseTabletsMd()` parses upstream support tables to append upstream status flags (e.g., `Supported`, `Has Quirks`) into the device summary, filtering out entries marked `Questionable` [packages/importers/src/sources/opentabletdriver.ts:32-65]().

```mermaid
graph TD
    A["githubFiles() traverse configurations"] --> B["mapLimit() parseConfig() json"]
    B --> C["parseTabletsMd() read TABLETS.md"]
    C --> D["fromTablets() combine metadata & ids"]
    D --> E["Output DeviceRecord[]"]

    subgraph "Code Entity Space"
    B
    C
    D
    end

    Sources: packages/importers/src/sources/opentabletdriver.ts:11-79
```

### AsteroidOS (`asteroidos`)

The `asteroidos` importer processes `pages/watches-support.json` from the `AsteroidOS/asteroidos.org` repository [packages/importers/src/sources/asteroidos.ts:10-106]().

- **Identity Matching**: `watchIdentity()` extracts retail brand names and model variants while isolating hardware codenames and SKU numbers [packages/importers/src/sources/asteroidos.ts:32-41]().
- **Record Building**: `fromWatches()` filters for upstream-supported devices with valid installation guides, mapping platform limitations and build constraints without assuming blob-free firmware status [packages/importers/src/sources/asteroidos.ts:43-91]().

Sources: [packages/importers/src/sources/opentabletdriver.ts:1-80](), [packages/importers/src/sources/asteroidos.ts:1-106]()

---

## 3. Specialized Lab, Audio, Flight, and Printing Importers

In addition to primary peripherals and wearables, the importers package includes modules for specialized device classes registered in `SOURCES` [packages/importers/src/index.ts:21-38]():

- **QMK (`qmk`)**: Imports mechanical keyboard definitions, matrix layouts, and microcontroller targets.
- **Betaflight & EdgeTX (`betaflight`, `edgetx`)**: Imports flight controller targets, radio control firmwares, and hardware definitions.
- **SANE & OpenPrinting (`sane`, `openprinting`)**: Imports scanner drivers, backend compatibility lists, and printer description data (PPD/PWG).
- **libwacom (`libwacom`)**: Parses tablet metadata tablet files used by desktop environments.

These sources share common utility helpers in `lib.ts` for HTTP fetching (`fetchJson`, `githubRaw`), concurrency limiting (`mapLimit`), and record finalization (`finalize`) [packages/importers/src/index.ts:39-41]().

Sources: [packages/importers/src/index.ts:21-51]()

---

# Page: fwupd Declaration Index

# fwupd Declaration Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/research/fwupd-index.json](data/research/fwupd-index.json)
- [docs/fwupd-index.md](docs/fwupd-index.md)
- [docs/outreach/messages/2026-11-04/fwupd-index-followup.md](docs/outreach/messages/2026-11-04/fwupd-index-followup.md)
- [docs/outreach/messages/2026-11-04/fwupd-index-pr.md](docs/outreach/messages/2026-11-04/fwupd-index-pr.md)
- [packages/importers/package.json](packages/importers/package.json)
- [packages/importers/src/cli-fwupd-index.ts](packages/importers/src/cli-fwupd-index.ts)
- [packages/importers/src/fwupd-index.ts](packages/importers/src/fwupd-index.ts)
- [packages/importers/test/fwupd-index.test.ts](packages/importers/test/fwupd-index.test.ts)

</details>



## Purpose and Scope

The fwupd declaration index is an experimental research component located within `@opendevicedb/importers` (`packages/importers/src/fwupd-index.ts` [packages/importers/src/fwupd-index.ts:1]()). Its primary purpose is to ingest, preserve, and index raw upstream quirk declarations from `fwupd/fwupd` [packages/importers/src/fwupd-index.ts:5]() without mapping them to retail devices, creating false support claims, or mixing them into the primary device catalogue (`data/devices/`) [docs/fwupd-index.md:5](). 

Quirk files define low-level plugin linkages, runtime identifiers, bootloaders, proxy devices, and family declarations (such as Logitech HID++, SteelSeries, and UF2) [docs/fwupd-index.md:5](). Treating these raw definitions directly as retail products would yield inaccurate support claims; thus, this index is maintained strictly as a separate research dataset (`data/research/fwupd-index.json`) [docs/fwupd-index.md:5]().

Sources: [docs/fwupd-index.md:1-8](), [packages/importers/src/fwupd-index.ts:1-7]()

---

## Architecture and Data Flow

The data flow for generating and querying the fwupd declaration index proceeds from the CLI entry point (`packages/importers/src/cli-fwupd-index.ts` [packages/importers/src/cli-fwupd-index.ts:1]()) to the builder and parser functions (`packages/importers/src/fwupd-index.ts` [packages/importers/src/fwupd-index.ts:77]()), using an immutable 40-character Git commit SHA to fetch exact source files from the upstream repository via `githubRaw`.

```mermaid
graph TD
    CLI["packages/importers/src/cli-fwupd-index.ts"] -->|"calls buildFwupdSampleIndex()"| Builder["packages/importers/src/fwupd-index.ts: buildFwupdSampleIndex"]
    Builder -->|"invokes githubRaw"| Fetch["Upstream GitHub raw endpoint"]
    Fetch -->|"returns quirk text"| Parser["packages/importers/src/fwupd-index.ts: parseFwupdQuirks"]
    Parser -->|"validates SHA via checkFwupdRevision"| Valid["Parsed FwupdDeclaration[]"]
    Valid -->|"returns FwupdIndex"| CLI
    CLI -->|"writes JSON atomically"| Output["data/research/fwupd-index.json"]
    Query["Consumer Script"] -->|"calls findFwupdDeclarations()"| IndexReader["packages/importers/src/fwupd-index.ts: findFwupdDeclarations"]
    IndexReader -->|"queries"| Output
```
*Figure 1: Data flow bridging the CLI entry point to output generation and lookup functions.*

Sources: [packages/importers/src/cli-fwupd-index.ts:1-25](), [packages/importers/src/fwupd-index.ts:77-88]()

---

## Core Implementation and Interfaces

The core module `packages/importers/src/fwupd-index.ts` [packages/importers/src/fwupd-index.ts:1]() defines strict TypeScript interfaces for quirk records and index metadata.

```mermaid
graph TD
    Index["FwupdIndex Interface"] -->|"contains scope & metadata"| Meta["revision, repository, scope"]
    Index -->|"contains declarations"| Decl["FwupdDeclaration Interface"]
    Decl -->|"properties"| Prop["QuirkProperty[] key, value, line"]
    ParserFunc["parseFwupdQuirks"] -->|"produces"| Decl
    FinderFunc["findFwupdDeclarations"] -->|"filters"| Decl
    ValueFunc["fwupdPropertyValues"] -->|"extracts values from"| Prop
```
*Figure 2: Type relationships across core index structures and accessor functions.*

### Interfaces and Data Structures
- `QuirkProperty`: Represents a single key-value assignment within a quirk section, keeping track of its source `line` number [packages/importers/src/fwupd-index.ts:8]().
- `FwupdDeclaration`: Represents a parsed quirk block, capturing the `plugin`, file `path`, starting `line`, `instance_id`, optional `namespace`, raw `properties` array, generated `source_url`, and plugin `documentation_url` [packages/importers/src/fwupd-index.ts:9-18]().
- `FwupdIndex`: Root container holding `schema_version`, `kind` (`"fwupd-quirk-declarations"`), `repository`, `revision`, `upstream_license_url`, `scope`, and the flat list of `declarations` [packages/importers/src/fwupd-index.ts:19-27]().

### Key Functions
- `checkFwupdRevision(revision: string)`: Validates that the provided revision is a full 40-character lowercase commit SHA using `/^[a-f0-9]{40}$/` [packages/importers/src/fwupd-index.ts:29-31]().
- `parseFwupdQuirks(text: string, path: string, revision: string)`: Parses raw `.quirk` file text line-by-line. It preserves source order, retains duplicate declarations and keys, ignores comments (`#` or `;`), extracts headings as `instance_id` strings, and throws explicit errors on unknown syntax rather than silently discarding data [packages/importers/src/fwupd-index.ts:37-66]().
- `fwupdPropertyValues(entry: FwupdDeclaration, key: string)`: Returns an array of raw string values matching a specific property key within a declaration [packages/importers/src/fwupd-index.ts:69-70]().
- `findFwupdDeclarations(index: FwupdIndex, instance: string)`: Performs an exact source-instance string match against `instance_id` without normalizing or resolving inheritance [packages/importers/src/fwupd-index.ts:73-74]().
- `buildFwupdSampleIndex(revision: string, read)`: Assembles the multi-plugin sample index across `FWUPD_SAMPLE_PLUGINS` (`logitech-hidpp`, `steelseries`, `uf2`) at the specified immutable revision [packages/importers/src/fwupd-index.ts:77-88]().

Sources: [packages/importers/src/fwupd-index.ts:1-88]()

---

## CLI Script and Build Workflow

The CLI script `packages/importers/src/cli-fwupd-index.ts` [packages/importers/src/cli-fwupd-index.ts:1]() exposes the index builder to package scripts via npm:

```sh
npm run fwupd:index -- <immutable-fwupd-sha> <output.json>
```

### Execution Flow
1. Extracts `revision` and `output` destination path arguments from `process.argv` [packages/importers/src/cli-fwupd-index.ts:7]().
2. Invokes `buildFwupdSampleIndex(revision)` to fetch and parse all scoped plugins [packages/importers/src/cli-fwupd-index.ts:13]().
3. Resolves the destination path relative to `REPO_ROOT` and ensures parent directories exist via `mkdirSync` [packages/importers/src/cli-fwupd-index.ts:15-16]().
4. Serializes the index to disk atomically using `writeFileSync` only after a fully successful fetch and parse phase. Any network or parsing failure terminates with a non-zero exit code and leaves existing target files untouched [packages/importers/src/cli-fwupd-index.ts:14-25]().

Sources: [packages/importers/src/cli-fwupd-index.ts:1-25](), [packages/importers/package.json:10-11]()

---

## Research Data Output Structure

The generated output file `data/research/fwupd-index.json` [data/research/fwupd-index.json:1]() records snapshot metadata alongside individual section declarations. An abbreviated structure is shown below:

```json
{
 "schema_version": 1,
 "kind": "fwupd-quirk-declarations",
 "repository": "fwupd/fwupd",
 "revision": "17b23256a336478d6b5d71b714e7b4be7570a50f",
 "upstream_license_url": "https://github.com/fwupd/fwupd/blob/17b23256a336478d6b5d71b714e7b4be7570a50f/COPYING",
 "scope": [
  "logitech-hidpp",
  "steelseries",
  "uf2"
 ],
 "declarations": [
  {
   "plugin": "logitech-hidpp",
   "path": "plugins/logitech-hidpp/logitech-hidpp.quirk",
   "line": 2,
   "instance_id": "HIDRAW\\VEN_046D&DEV_C52B",
   "namespace": "HIDRAW",
   "properties": [
    {"key": "Plugin", "value": "logitech_hidpp", "line": 3},
    {"key": "GType", "value": "FuLogitechHidppRuntimeUnifying", "line": 4}
   ],
   "source_url": "https://github.com/fwupd/fwupd/blob/17b23256a336478d6b5d71b714e7b4be7570a50f/plugins/logitech-hidpp/logitech-hidpp.quirk#L2",
   "documentation_url": "https://github.com/fwupd/fwupd/blob/17b23256a336478d6b5d71b714e7b4be7570a50f/plugins/logitech-hidpp/README.md"
  }
 ]
}
```

Sources: [data/research/fwupd-index.json:1-22]()

---

## Testing and Verification

The test suite in `packages/importers/test/fwupd-index.test.ts` [packages/importers/test/fwupd-index.test.ts:1]() validates parser behavior against regressions, strict matching rules, and error handling.

### Test Categories
- **Identity separation**: Ensures runtime entities (e.g., `HIDRAW\VEN_046D&DEV_C52B`) and bootloader modes (e.g., `USB\VID_046D&PID_AAAA`) remain distinct and are not implicitly merged or converted into retail device records [packages/importers/test/fwupd-index.test.ts:52-64]().
- **Receiver and peripheral boundaries**: Verifies that receiver tunnels, Bluetooth entries, and peripheral instances retain separate declarations and flags without unconditional matching [packages/importers/test/fwupd-index.test.ts:66-76]().
- **Documentation links**: Confirms that entries like the SteelSeries Rival 100 retain source README links without inferring support status or firmware availability [packages/importers/test/fwupd-index.test.ts:78-86]().
- **Shared bootloaders**: Validates that UF2 family declarations (e.g., `UF2\FAMILY_E48BFF56`) are preserved as schema references rather than expanded into lists of supported retail boards [packages/importers/test/fwupd-index.test.ts:87-97]().
- **Syntax rejection**: Asserts that malformed syntax, unclosed sections, orphan properties, or unpinned revisions throw immediate errors [packages/importers/test/fwupd-index.test.ts:107-114]().

Sources: [packages/importers/test/fwupd-index.test.ts:1-124]()

---

# Page: Composable Applications: Components and Compositions

# Composable Applications: Components and Compositions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/README.md](components/README.md)
- [components/ultrasound/convex-open-image/0.1.1/Cargo.lock](components/ultrasound/convex-open-image/0.1.1/Cargo.lock)
- [components/ultrasound/convex-open-image/0.1.1/Cargo.toml](components/ultrasound/convex-open-image/0.1.1/Cargo.toml)
- [components/ultrasound/convex-open-image/0.1.1/README.md](components/ultrasound/convex-open-image/0.1.1/README.md)
- [components/ultrasound/convex-open-image/0.1.1/component.json](components/ultrasound/convex-open-image/0.1.1/component.json)
- [components/ultrasound/convex-open-image/0.1.1/decoder.wasm](components/ultrasound/convex-open-image/0.1.1/decoder.wasm)
- [components/ultrasound/convex-open-image/0.1.1/shared-sources.json](components/ultrasound/convex-open-image/0.1.1/shared-sources.json)
- [components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs](components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs)
- [components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs](components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs)
- [components/ultrasound/convex-open-image/0.1.1/src/lib.rs](components/ultrasound/convex-open-image/0.1.1/src/lib.rs)
- [packages/components/test/registry.test.ts](packages/components/test/registry.test.ts)

</details>



OpenDeviceDB provides a composable application architecture that decouples reusable software units (`components/`), their wiring into executable graphs (`compositions/`), the validation engine (`packages/components/`), and the pilot contracts defined under `knowledge/` [components/README.md:1-7](). This framework enables secure, sandboxed execution of WebAssembly (WASM) modules, device data decoders, and user interface components without requiring direct low-level hardware access or native host compilation.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|"DeviceSpecs"| sub6["CodeEntitySpace"]
    sub6 -->|"RegistryLoad"| sub1["components/"]
    sub6 -->|"WiringGraph"| sub2["compositions/"]
    sub1 -->|"Validation"| sub3["packages/components/"]
    sub2 -->|"Validation"| sub3
    sub3 -->|"Contracts"| sub4["knowledge/"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub1 fill:none,stroke:#000,stroke-width:1px
    style sub2 fill:none,stroke:#000,stroke-width:1px
    style sub3 fill:none,stroke:#000,stroke-width:1px
    style sub4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.1: Bridging natural language specifications to the `components/`, `compositions/`, and `packages/components/` code entities.*

Sources: [components/README.md:1-7](), [components/ultrasound/convex-open-image/0.1.1/component.json:1-75]()

---

## 4.1 Component Manifests and Registry

Components live independently of device records and are governed by strict versioning and immutability rules [components/README.md:1-14](). Every component defines its metadata, interface roles, permissions, and cryptographic file hashes in a `component.json` manifest [components/ultrasound/convex-open-image/0.1.1/component.json:1-75](). Sources referenced before porting use `source-referenced` or `port-in-progress` states, whereas only validated, supported releases are executable [components/README.md:9-13](). 

The registry loader (`loadRegistry`) and validation engine in `packages/components/` enforce contract matching, prevent circular dependencies, and verify that compiled WASM artifacts match their declared source hashes [packages/components/test/registry.test.ts:1-86](). Published versions are immutable; any change to source files or permissions requires a new version [components/README.md:11-13]().

For details, see [Component Manifests and Registry](#4.1) in the child pages.

Sources: [components/README.md:1-22](), [components/ultrasound/convex-open-image/0.1.1/component.json:1-75](), [packages/components/test/registry.test.ts:1-86]()

---

## 4.2 Ultrasound Decoder and Replay Components

The ultrasound pilot architecture demonstrates complex sensor stream processing through composable WASM modules and native host binaries. Key components include `ultrasound/convex-decoder`, `ultrasound/convex-open-image`, `ultrasound/recorded-data`, `ultrasound/preview-source`, and `video/frame-viewer` [components/README.md:32-63](), [components/ultrasound/convex-open-image/0.1.1/component.json:1-75](). 

These modules handle receive-journal verification, envelope parsing, and binomial FIR filtering (`(1 + z^-1)^15 / 2^15`) to reconstruct images from recorded `.bin`, `.odb-capture`, or `.odb-stream` files [components/README.md:40-47](), [components/ultrasound/convex-open-image/0.1.1/README.md:1-46](). The native host boundary validates per-read hashes, transfer counts, and storage bounds before feeding data into the decoder session [components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:1-178]().

```mermaid
graph TD
    sub7["NaturalLanguageSpace"] -->|"UltrasoundProbeSpecs"| sub8["CodeEntitySpace"]
    sub8 -->|"RecordedData"| sub9["ultrasound/recorded-data"]
    sub9 -->|"StreamPush"| sub10["OpenSession"]
    sub10 -->|"BinomialFilter"| sub11["odb-convex-decoder"]
    sub11 -->|"RgbaFrames"| sub12["video/frame-viewer"]

    style sub7 fill:none,stroke:#000,stroke-width:1px
    style sub8 fill:none,stroke:#000,stroke-width:1px
    style sub9 fill:none,stroke:#000,stroke-width:1px
    style sub10 fill:none,stroke:#000,stroke-width:1px
    style sub11 fill:none,stroke:#000,stroke-width:1px
    style sub12 fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.2: Ultrasound replay pipeline from recorded data streams to the `OpenSession` decoder and `video/frame-viewer` UI.*

For details, see [Ultrasound Decoder and Replay Components](#4.2) in the child pages.

Sources: [components/README.md:32-63](), [components/ultrasound/convex-open-image/0.1.1/README.md:1-124](), [components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:1-178]()

---

## 4.3 Compositions and Reproducible WASM Builds

Compositions define application graphs using `odb-composition/1` manifests that connect input streams, transformation nodes, and display targets [packages/components/test/registry.test.ts:1-54](). The composition engine validates node compatibility, port contracts, and detects graph cycles or disconnected inputs [packages/components/test/registry.test.ts:34-46]().

To guarantee execution integrity across hosts, WASM artifacts are compiled using pinned toolchains (`wasm32-wasip1`, Rust 1.99.0) with repository and Cargo cache path normalization [components/README.md:36-38](), [components/ultrasound/convex-open-image/0.1.1/README.md:79-84](). Shared processing sources are locked via `shared-sources.json` manifests, ensuring that compiler variations or upstream modifications cannot alter binary output hashes [components/README.md:63](), [components/ultrasound/convex-open-image/0.1.1/shared-sources.json:1-134]().

For details, see [Compositions and Reproducible WASM Builds](#4.3) in the child pages.

Sources: [components/README.md:36-63](), [components/ultrasound/convex-open-image/0.1.1/shared-sources.json:1-134](), [packages/components/test/registry.test.ts:1-54]()

---

# Page: Component Manifests and Registry

# Component Manifests and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/README.md](components/README.md)
- [components/ultrasound/convex-open-image/0.1.1/Cargo.lock](components/ultrasound/convex-open-image/0.1.1/Cargo.lock)
- [components/ultrasound/convex-open-image/0.1.1/Cargo.toml](components/ultrasound/convex-open-image/0.1.1/Cargo.toml)
- [components/ultrasound/convex-open-image/0.1.1/README.md](components/ultrasound/convex-open-image/0.1.1/README.md)
- [components/ultrasound/convex-open-image/0.1.1/component.json](components/ultrasound/convex-open-image/0.1.1/component.json)
- [components/ultrasound/convex-open-image/0.1.1/decoder.wasm](components/ultrasound/convex-open-image/0.1.1/decoder.wasm)
- [components/ultrasound/convex-open-image/0.1.1/shared-sources.json](components/ultrasound/convex-open-image/0.1.1/shared-sources.json)
- [components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs](components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs)
- [components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs](components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs)
- [components/ultrasound/convex-open-image/0.1.1/src/lib.rs](components/ultrasound/convex-open-image/0.1.1/src/lib.rs)
- [packages/components/test/open-image.test.ts](packages/components/test/open-image.test.ts)
- [packages/components/test/registry.test.ts](packages/components/test/registry.test.ts)

</details>



## Purpose and Scope

The `components/` directory houses OpenDeviceDB's free, reusable processing modules, UI elements, and transport interfaces independently of hardware device records `[components/README.md:1-4]()`. This page details the `component.json` format (`odb-component/1`), component versioning and immutability rules, lifecycle states (`source-referenced` versus supported/`available` states), and the validation/registry code implemented in `packages/components` and build scripts `[components/README.md:9-13]()`.

Sources: `[components/README.md:1-14]()`

---

## 1. Component Manifest Format (`component.json`)

Each component defines its metadata, runtime contract, ports, and permissions in a JSON manifest located at `<namespace>/<name>/<version>/component.json` `[components/README.md:9-10]()`. The format conforms to the `odb-component/1` specification schema `[components/ultrasound/convex-open-image/0.1.1/component.json:1-4]().`

Key structural fields in `component.json`:
* `format`: Declares the schema identifier, strictly `odb-component/1` `[components/ultrasound/convex-open-image/0.1.1/component.json:2]()`.
* `id`: Namespaced identifier (e.g., `ultrasound/convex-open-image`) `[components/ultrasound/convex-open-image/0.1.1/component.json:3]()`.
* `version`: Semantic version string (e.g., `0.1.1`) `[components/ultrasound/convex-open-image/0.1.1/component.json:4]()`.
* `status`: Operational state (`available`, `source-referenced`, or `port-in-progress`) `[components/README.md:11-12](), [components/ultrasound/convex-open-image/0.1.1/component.json:5]()`.
* `targets`: Supported deployment environments (e.g., `["browser"]`) `[components/ultrasound/convex-open-image/0.1.1/component.json:12-14]()`.
* `roles`: Component classification roles (e.g., `["processing"]`) `[components/ultrasound/convex-open-image/0.1.1/component.json:15-17]()`.
* `source`: Reference pointer to the primary source file, its SHA-256 hash, build instructions, and auxiliary source files `[components/ultrasound/convex-open-image/0.1.1/component.json:18-48]()`.
* `artifact`: Optional compiled binary path (e.g., `decoder.wasm`) and its corresponding SHA-256 hash `[components/ultrasound/convex-open-image/0.1.1/component.json:49-52]()`.
* `runtime`: Execution engine details, export entry points, and ABI contracts (e.g., `odb.ultrasound.decode/1`) `[components/ultrasound/convex-open-image/0.1.1/component.json:53-57]()`.
* `ports`: Input and output stream contracts (e.g., `odb.usb.bytes/1`, `odb.video.frame/1`) `[components/ultrasound/convex-open-image/0.1.1/component.json:58-69]()`.

Sources: `[components/ultrasound/convex-open-image/0.1.1/component.json:1-75](), [components/README.md:9-14]()`

---

## 2. Versioning and Immutability

OpenDeviceDB enforces strict immutability across all published component versions `[components/README.md:12-13]()`:
* Once a version (e.g., `0.1.1`) is published, its manifest, artifact, and referenced source files are immutable `[components/README.md:12-13]()`.
* Any modification to source files, compilation flags, permissions, or artifact binaries requires incrementing the component version `[components/README.md:12-13]()`.
* The registry validation suite verifies that file contents match their SHA-256 checksums declared in `component.json` and associated locks `[packages/components/test/registry.test.ts:15-17]()`.

Sources: `[components/README.md:9-14](), [packages/components/test/registry.test.ts:15-23]()`

---

## 3. Source-Referenced vs. Supported States

Components transition through distinct lifecycle states based on implementation maturity:
1. **Source-Referenced (`source-referenced` / `port-in-progress`)**: Used when a protocol or processing pipeline has documented source references or ports in progress, but executable binaries or complete harnesses are not yet validated `[components/README.md:11-12]()`.
2. **Supported (`available`)**: Fully tested components with verified WASM artifacts, matching source locks (`shared-sources.json`), and passing test fixtures `[components/README.md:12](), [components/ultrasound/convex-open-image/0.1.1/component.json:5]()`. Only validated, supported releases are executable within compositions `[components/README.md:11-12]()`.

Sources: `[components/README.md:9-12](), [components/ultrasound/convex-open-image/0.1.1/component.json:5]()`

---

## 4. Registry and Validation Architecture

The TypeScript package `packages/components` provides the core logic for loading, validating, and inspecting components and compositions. 

### Key Functions and Modules
* `loadRegistry()`: Scans the repository for component manifests and composition files, parsing them into an in-memory registry model `[packages/components/test/registry.test.ts:11]()`.
* `inspectComponent()`: Analyzes component WASM binaries, verifying memory bounds, import restrictions (e.g., restricted to `wasi_snapshot_preview1` subset), and function signatures without executing untrusted code `[packages/components/test/open-image.test.ts:14-21](), [packages/components/test/registry.test.ts:62-72]()`.
* `repositoryFile()`: Resolves and sanitizes file paths within the repository root, preventing path traversal attacks and symlink escapes `[packages/components/test/registry.test.ts:74-86]()`.

### Security and Sandbox Policy
The registry never executes build commands supplied by component manifests `[components/README.md:25-26]()`. Instead, compilation is handled deterministically via repository build scripts. Furthermore, WASM inspection rejects unauthorized imports, `start` functions, or incorrect type signatures `[packages/components/test/registry.test.ts:62-72]()`.

Sources: `[components/README.md:25-26](), [packages/components/test/registry.test.ts:15-86](), [packages/components/test/open-image.test.ts:14-21]()`

---

## 5. Architectural Data Flow

### Diagram: Component Loading and Registry Validation Flow
This diagram bridges the natural language conceptual space of component publication to the concrete code entities in `packages/components`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Component Manifest (component.json)"] --> B["Source Files & WASM Artifact"]
        B --> C["Source Lock (shared-sources.json)"]
    end

    subgraph "Code Entity Space"
        A --> D["loadRegistry() in packages/components"]
        B --> E["inspectComponent()"]
        C --> F["repositoryFile() path checks"]
        D --> G["validateComposition()"]
        E --> H["WebAssembly.instantiate() / WASI check"]
    end

    style A stroke:#333,stroke-width:2px
    style D stroke:#333,stroke-width:2px
```

Sources: `[components/README.md:9-13](), [packages/components/test/registry.test.ts:7-23]()`

---

### Diagram: Component Lifecycle and Immutability State Machine
```mermaid
stateDiagram-v2
    [*] --> SourceReferenced: "Add manifest at namespace/name/version/component.json"
    SourceReferenced --> PortInProgress: "Begin porting implementation"
    PortInProgress --> Available: "Pass WASM inspection and fixtures"
    Available --> Immutable: "Publish version (locked hash)"
    Immutable --> [*]: "Modifications require new version"

    state SourceReferenced {
        [*] --> Unexecutable
    }
    state Available {
        [*] --> ExecutableInCompositions
    }
```

Sources: `[components/README.md:9-13](), [components/ultrasound/convex-open-image/0.1.1/component.json:5]()`

---

# Page: Ultrasound Decoder and Replay Components

# Ultrasound Decoder and Replay Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/README.md](components/README.md)
- [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs](components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs)
- [components/ultrasound/convex-decoder/1.0.0/component.json](components/ultrasound/convex-decoder/1.0.0/component.json)
- [components/ultrasound/convex-decoder/1.0.0/decoder.wasm](components/ultrasound/convex-decoder/1.0.0/decoder.wasm)
- [components/ultrasound/convex-open-image/0.1.0/README.md](components/ultrasound/convex-open-image/0.1.0/README.md)
- [components/ultrasound/convex-open-image/0.1.0/component.json](components/ultrasound/convex-open-image/0.1.0/component.json)
- [components/ultrasound/convex-open-image/0.1.0/shared-sources.json](components/ultrasound/convex-open-image/0.1.0/shared-sources.json)
- [components/ultrasound/convex-open-image/0.1.1/Cargo.lock](components/ultrasound/convex-open-image/0.1.1/Cargo.lock)
- [components/ultrasound/convex-open-image/0.1.1/Cargo.toml](components/ultrasound/convex-open-image/0.1.1/Cargo.toml)
- [components/ultrasound/convex-open-image/0.1.1/README.md](components/ultrasound/convex-open-image/0.1.1/README.md)
- [components/ultrasound/convex-open-image/0.1.1/component.json](components/ultrasound/convex-open-image/0.1.1/component.json)
- [components/ultrasound/convex-open-image/0.1.1/decoder.wasm](components/ultrasound/convex-open-image/0.1.1/decoder.wasm)
- [components/ultrasound/convex-open-image/0.1.1/shared-sources.json](components/ultrasound/convex-open-image/0.1.1/shared-sources.json)
- [components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs](components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs)
- [components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs](components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs)
- [components/ultrasound/convex-open-image/0.1.1/src/lib.rs](components/ultrasound/convex-open-image/0.1.1/src/lib.rs)
- [compositions/ultrasound/convex-capture/composition.json](compositions/ultrasound/convex-capture/composition.json)
- [packages/components/src/probe-replay.ts](packages/components/src/probe-replay.ts)
- [scripts/build-probe-wasm.ts](scripts/build-probe-wasm.ts)

</details>



This page documents the technical implementation, data flow, and runtime architecture of OpenDeviceDB's ultrasound decoding and recording replay components. It covers the `convex-decoder` and `convex-open-image` (v0.1.0/v0.1.1) Rust/WASM processing engines, the native `replay_open` binary, capture verification utilities, and the browser-based `ProbeReplaySession` host system (`packages/components/src/probe-replay.ts`).

Sources: [`components/README.md:1-64`](), [`components/ultrasound/convex-open-image/0.1.1/component.json:1-75`](), [`packages/components/src/probe-replay.ts:1-84`]()

---

## 1. Core Decoder Architecture and Shared Processing

The core ultrasound decoding capability is implemented in Rust and compiled to WebAssembly (`wasm32-wasip1`) as well as native static/dynamic libraries. The architecture separates transport and storage from mathematical image reconstruction.

### The `odb-convex-decoder` and `convex-open-image` Crates
The `ultrasound/convex-open-image` component (versions `0.1.0` and `0.1.1`) relies on the pinned shared processing library `odb-convex-decoder@1.0.0`. The file locks and exact file hashes are specified in `shared-sources.json` to ensure deterministic builds across targets.

```json
{
  "format": "odb-source-lock/1",
  "component": "ultrasound/convex-decoder@1.0.0",
  "files": [...]
}
```

The reconstruction profile utilizes an exact integer-recurrence implementation of a symmetric 16-tap binomial finite impulse response (FIR) filter:

$$\frac{(1 + z^{-1})^{15}}{2^{15}}$$

This filter is constructed via `binomial16_half()` in `components/ultrasound/convex-open-image/0.1.1/src/lib.rs:44-54`:

```rust
pub fn binomial16_half() -> [f32; 8] {
    let mut c = 1u32;
    std::array::from_fn(|i| {
        if i > 0 {
            c = c * (16 - i as u32) / i as u32;
        }
        c as f32 / 32768.
    })
}
```

Sources: [`components/ultrasound/convex-open-image/0.1.1/Cargo.toml:1-21`](), [`components/ultrasound/convex-open-image/0.1.1/shared-sources.json:1-135`](), [`components/ultrasound/convex-open-image/0.1.1/src/lib.rs:44-54`]()

### The `OpenSession` Interface
The primary entry point for callers consuming decoded frames is the `OpenSession` struct (`components/ultrasound/convex-open-image/0.1.1/src/lib.rs:119-143`). It wraps the underlying engine session, applies display configurations, and manages continuous push processing.

```mermaid
graph TD
    A["DisplaySettings"] -->|ImageProfile| B[OpenSession]
    C["RawDataBytes"] -->|push| B
    B -->|push_rgba| D["Vec<RgbaFrame>"]
    D -->|opaque| E["Opaque512x512PNG"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Session Data Flow for `OpenSession`*

Sources: [`components/ultrasound/convex-open-image/0.1.1/src/lib.rs:119-151`]()

---

## 2. Native Replay Host and Journal Snapshot Pipeline

Release `0.1.1` introduces a verified native recording host binary (`replay_open`) designed to evaluate archived receive journals safely without touching hardware or executing archived USB control commands.

### Capture Verification (`capture::snapshot`)
Before any frame processing occurs, the host snapshots the input directory via `capture::snapshot` (`components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:98-145`). It enforces strict security and structural constraints:
1. Validates that input paths are regular files, rejecting symlinks and device nodes (`components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:21-27`).
2. Enforces strict bounds: a maximum manifest size of 16 MiB, up to 10,000 reads, and an absolute ceiling of 163,840,000 DATA bytes (`components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:12-14`).
3. Verifies schema versions (`probe-receive-v1` or `probe-receive-memory-v1`), endpoints (`0x86`), transfer type (`bulk`), and payload sizes (`16,384` bytes) (`components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:111-125`).

```mermaid
sequenceDiagram
    participant Host as replay_open
    participant Cap as capture::snapshot
    participant Sess as OpenSession
    participant Out as FileSystem

    Host->>Cap: snapshot(inputPath)
    Cap-->>Host: Immutable Owned DATA Buffers
    Host->>Out: write_new("replay.json", processing)
    loop For Each Read Packet
        Host->>Sess: session.push(bytes)
        Sess-->>Host: RgbaFrame[]
        Host->>Out: write_new("{sequence:06}.png")
    end
    Host->>Sess: session.finish()
    Host->>Out: write_new("images.json")
    Host->>Out: write_new("replay.json", completed)
```
*Figure 2: Native Execution Flow of `replay_open`*

Sources: [`components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:12-149`](), [`components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs:18-73`]()

---

## 3. Browser Replay Session & Host Contract

In browser environments, replay and preview operations are orchestrated by `ProbeReplaySession` (`packages/components/src/probe-replay.ts:20-83`). 

### Session Lifecycle and Component Composition
The session coordinates three distinct component types defined in a composition manifest:
1. **Source Node**: Provides raw probe bytes via `recordedProbeBytes()` (`packages/components/src/probe-replay.ts:38`).
2. **Decoder Node**: Must match `ultrasound/convex-open-image` (`0.1.0` or `0.1.1`) implementing ABI `odb.ultrasound.decode/1` (`packages/components/src/probe-replay.ts:39-42`).
3. **Display/UI Nodes**: Up to 4 video renderers implementing `odb.video-ui/1` (`packages/components/src/probe-replay.ts:40-41`).

```typescript
export class ProbeReplaySession {
  readonly composition: Composition;
  private controller = new AbortController();
  private renderers: VideoRenderer[] = [];
  private decoder?: ReplayDecoder;
  private started = false;
  private session = crypto.randomUUID();
  private registry: Registry;
  private host: ProbeReplayHost;
  done: Promise<void> = Promise.resolve();
  
  constructor(composition: Composition, registry: Registry, host: ProbeReplayHost) {
    this.composition = lockComposition(composition, registry);
    this.registry = registry; this.host = host;
  }
  // ...
}
```

Sources: [`packages/components/src/probe-replay.ts:20-83`]()

---

## 4. Complete Code-Entity Architecture Bridge

To connect the conceptual ultrasound replay pipeline to the actual repository codebase, the following diagram maps natural language operations to precise module, function, and file names.

```mermaid
graph TB
    sub[Natural Language Space]
    sub2[Code Entity Space]

    A[Local Recording File] --> B[packages/components/src/probe-replay.ts]
    B -->|ProbeReplaySession| C[components/ultrasound/recorded-data/1.0.0/source.ts]
    C -->|recordedProbeBytes| D[components/ultrasound/convex-open-image/0.1.1/src/lib.rs]
    D -->|OpenSession::push| E[odb_convex_decoder::Session]
    E -->|push_rgba| F[components/ultrasound/preview-source/1.0.0/source.ts]
    F -->|VideoRenderer::update| G[site/src/components FrameViewer]

    H[Native Receive Journal] --> I[components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs]
    I -->|main/run| J[components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs]
    J -->|capture::snapshot| K[components/ultrasound/convex-open-image/0.1.1/src/lib.rs]

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Mapping System Concepts to Code Entities*

Sources: [`components/README.md:32-64`](), [`packages/components/src/probe-replay.ts:1-84`](), [`components/ultrasound/convex-open-image/0.1.1/src/lib.rs:1-151`](), [`components/ultrasound/convex-open-image/0.1.1/src/bin/replay_open.rs:1-80`](), [`components/ultrasound/convex-open-image/0.1.1/src/bin/capture/mod.rs:1-178`]()

---

# Page: Compositions and Reproducible WASM Builds

# Compositions and Reproducible WASM Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs](components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs)
- [components/ultrasound/convex-decoder/1.0.0/component.json](components/ultrasound/convex-decoder/1.0.0/component.json)
- [components/ultrasound/convex-decoder/1.0.0/decoder.wasm](components/ultrasound/convex-decoder/1.0.0/decoder.wasm)
- [components/ultrasound/convex-open-image/0.1.0/README.md](components/ultrasound/convex-open-image/0.1.0/README.md)
- [components/ultrasound/convex-open-image/0.1.0/component.json](components/ultrasound/convex-open-image/0.1.0/component.json)
- [components/ultrasound/convex-open-image/0.1.0/shared-sources.json](components/ultrasound/convex-open-image/0.1.0/shared-sources.json)
- [compositions/ultrasound/convex-capture/composition.json](compositions/ultrasound/convex-capture/composition.json)
- [compositions/ultrasound/convex-replay/composition.json](compositions/ultrasound/convex-replay/composition.json)
- [scripts/build-open-image-wasm.ts](scripts/build-open-image-wasm.ts)
- [scripts/build-probe-wasm.ts](scripts/build-probe-wasm.ts)

</details>



## Purpose and Scope
This document details the architecture of composable applications within OpenDeviceDB, defined via `odb-composition/1` manifests, node and connection graphs, and lock hashes [compositions/ultrasound/convex-replay/composition.json:1-69](). It also covers the deterministic, reproducible WebAssembly (WASM) build pipeline used for Rust-based components targeting `wasm32-wasip1`, including source verification (`odb-source-lock/1`), compiler metadata normalization via `reproducible-rustc.rs`, and execution scripts (`build-open-image-wasm.ts` and `build-probe-wasm.ts`) [.github/workflows/ci.yml:23-51]().

---

## 1. Composition Manifests (`odb-composition/1`) and Connection Graphs

OpenDeviceDB compositions bind multiple runtime components into functional pipelines without requiring local backend servers or manual configuration. Applications like ultrasound replay or live capture are declared using the `odb-composition/1` format specification [compositions/ultrasound/convex-replay/composition.json:1-69](), [compositions/ultrasound/convex-capture/composition.json:1-69]().

A composition file (such as `compositions/ultrasound/convex-replay/composition.json`) consists of:
*   **Metadata**: Format identifier (`odb-composition/1`), purpose (`application`), unique string ID, title, description, and applicable device identifiers [compositions/ultrasound/convex-replay/composition.json:1-9]().
*   **Nodes**: An array of component instances instantiated within the pipeline, each assigned a local identifier, component reference, version string, and parameter map [compositions/ultrasound/convex-replay/composition.json:10-29]().
*   **Connections**: Directed dataflow edges connecting producer ports to consumer ports (e.g., `source.bytes` to `decoder.bytes`, `decoder.frames` to `display.frames`) [compositions/ultrasound/convex-replay/composition.json:30-39]().
*   **Layout**: UI arrangement parameters for visual components [compositions/ultrasound/convex-replay/composition.json:40-49]().
*   **Lock**: Cryptographic lock entries ensuring component integrity by pinning `manifest_sha256` and `artifact_sha256` hashes [compositions/ultrasound/convex-replay/composition.json:50-68]().

### Composition Dataflow Architecture

The following diagram illustrates how composition specifications map runtime nodes and connections to concrete package artifacts and execution streams:

```mermaid
graph TD
    subgraph "Composition Manifest Space"
        Comp["compositions/ultrasound/convex-replay/composition.json"] --> Nodes["nodes[]: source, decoder, display"]
        Comp --> Conns["connections[]: source.bytes -> decoder.bytes"]
        Comp --> Locks["lock[]: manifest_sha256 & artifact_sha256"]
    end

    subgraph "Component Registry Space"
        Nodes --> SourceNode["components/ultrasound/recorded-data/1.0.0"]
        Nodes --> DecoderNode["components/ultrasound/convex-open-image/0.1.1"]
        Nodes --> DisplayNode["components/video/frame-viewer/1.0.0"]
    end

    subgraph "Runtime Execution Pipeline"
        SourceNode -->|"Byte Stream (odb.usb.bytes/1)"| DecoderNode
        DecoderNode -->|"Frame Stream (odb.video.frame/1)"| DisplayNode
    end
```

**Sources:** [compositions/ultrasound/convex-replay/composition.json:1-69](), [compositions/ultrasound/convex-capture/composition.json:1-69]()

---

## 2. Reproducible WASM Build Pipeline

To guarantee that WebAssembly binaries compiled from Rust components are bit-for-bit reproducible across different host environments, OpenDeviceDB utilizes strict build harnesses (`scripts/build-open-image-wasm.ts` and `scripts/build-probe-wasm.ts`) operating under pinned toolchain constraints [scripts/build-open-image-wasm.ts:1-48](), [scripts/build-probe-wasm.ts:1-29]().

### Build Pipeline Execution Flow

The build scripts enforce source-only compilation, strip host-dependent environment variables, apply path remappings, and verify output integrity against locked registry artifacts:

```mermaid
graph TD
    subgraph "Build Entrypoints"
        ScriptOpen["scripts/build-open-image-wasm.ts"]
        ScriptProbe["scripts/build-probe-wasm.ts"]
    end

    subgraph "Source Verification"
        ScriptOpen --> SharedLock["shared-sources.json (odb-source-lock/1)"]
        SharedLock --> VerifyHashes["SHA-256 Validation against convex-decoder/1.0.0"]
    end

    subgraph "Compiler Wrapper Isolation"
        VerifyHashes --> Wrapper["components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs"]
        Wrapper --> EnvClean["Delete RUSTFLAGS & RUSTC_WORKSPACE_WRAPPER"]
        EnvClean --> EnvSet["Set RUSTC_WRAPPER=odb-reproducible-rustc"]
    end

    subgraph "Cargo Compilation"
        EnvSet --> Remap["--remap-path-prefix for Repository & Cargo Home"]
        Remap --> Cargo["cargo +1.99.0 build --target wasm32-wasip1 --locked"]
        Cargo --> OutputWasm["target/wasm32-wasip1/release/probe_open_image.wasm"]
    end

    subgraph "Verification Check"
        OutputWasm --> CheckFlag{--check flag present?}
        CheckFlags -->|Yes| Diff["Compare binary buffer with decoder.wasm"]
        CheckFlags -->|No| Copy["Copy to decoder.wasm"]
    end
```

**Sources:** [scripts/build-open-image-wasm.ts:1-48](), [scripts/build-probe-wasm.ts:1-29](), [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:1-63]()

---

## 3. Source Lock Verification (`shared-sources.json`)

Derivative components such as `ultrasound/convex-open-image` depend on shared source files from the base decoder component (`ultrasound/convex-decoder@1.0.0`) [components/ultrasound/convex-open-image/0.1.0/shared-sources.json:1-134](). 

This relationship is locked via a `shared-sources.json` manifest adhering to the `odb-source-lock/1` format [components/ultrasound/convex-open-image/0.1.0/shared-sources.json:1-4]()`:

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `format` | String | Must equal `odb-source-lock/1` [components/ultrasound/convex-open-image/0.1.0/shared-sources.json:2]() |
| `component` | String | Reference to the upstream source component (e.g., `ultrasound/convex-decoder@1.0.0`) [components/ultrasound/convex-open-image/0.1.0/shared-sources.json:3]() |
| `files` | Array | List of tracked file objects containing relative `path` and expected `sha256` checksums [components/ultrasound/convex-open-image/0.1.0/shared-sources.json:4-133]() |

During build execution, `scripts/build-open-image-wasm.ts` validates every file listed in `shared-sources.json` against the local filesystem [scripts/build-open-image-wasm.ts:17-22]():
1. Verifies the format string is `odb-source-lock/1` [scripts/build-open-image-wasm.ts:18]().
2. Ensures all file paths reside within `components/ultrasound/convex-decoder/1.0.0/` and contain no directory traversal tokens (`.`) [scripts/build-open-image-wasm.ts:20]().
3. Computes live SHA-256 hashes of each file and throws an error if any mismatch is detected [scripts/build-open-image-wasm.ts:21]().

**Sources:** [scripts/build-open-image-wasm.ts:17-22](), [components/ultrasound/convex-open-image/0.1.0/shared-sources.json:1-134]()

---

## 4. Compiler Metadata Normalization (`reproducible-rustc.rs`)

Rust and Cargo embed host-dependent metadata (such as absolute file paths, compilation timestamps, and local compiler build hashes) into compiled artifacts, which breaks build reproducibility. OpenDeviceDB solves this using a custom compiler wrapper script: `components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs` [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:1-63]().

### Normalization Logic

The wrapper intercepts `rustc` command-line arguments when compiling locked local crates (`odb_convex_decoder` and `probe_open_image`) [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:12-17]():
1. **Argument Parsing**: Scans command-line arguments to identify `--crate-name`, `--target`, and `--cfg` flags [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:6-23]().
2. **Feature Sorting**: Extracts all conditional configuration flags (`--cfg`), sorts them alphabetically, and joins them to ensure deterministic ordering regardless of host discovery order [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:19-24]().
3. **Metadata Stripping**: Removes existing `-C metadata=` arguments to prevent host-specific compiler increments from leaking into the binary [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:31-44]().
4. **Deterministic Metadata Injection**: Appends a normalized metadata flag [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:45]():
   ```rust
   let metadata = format!(
       "metadata=odb-locked-local-v1:{name}:{version}:{target}:{}",
       cfg.join(";")
   );
   ```

### Environment Sanitization

In addition to command-line normalization, build scripts strip host environment variables like `RUSTFLAGS` and `RUSTC_WORKSPACE_WRAPPER`, setting `RUSTC_WRAPPER` to the compiled `odb-reproducible-rustc` binary [scripts/build-open-image-wasm.ts:28-31](). They also pass encoded flags via `CARGO_ENCODED_RUSTFLAGS` [scripts/build-open-image-wasm.ts:33-39]():
* `-C link-arg=--max-memory=268435456`
* `-C codegen-units=1`
* `--remap-path-prefix=<repository>=.`
* `--remap-path-prefix=<cargo_home>=/cargo`

**Sources:** [components/ultrasound/convex-decoder/1.0.0/build/reproducible-rustc.rs:1-63](), [scripts/build-open-image-wasm.ts:28-42]()

---

# Page: MCP Server and Agent Interface

# MCP Server and Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [package-lock.json](package-lock.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/backend.ts](packages/mcp/src/backend.ts)
- [packages/mcp/src/server.ts](packages/mcp/src/server.ts)
- [packages/mcp/src/tools.ts](packages/mcp/src/tools.ts)
- [site/public/.well-known/mcp-registry-auth](site/public/.well-known/mcp-registry-auth)

</details>



The Model Context Protocol (MCP) server package (`packages/mcp`) enables AI assistants (such as Claude) to interact directly with OpenDeviceDB. Through this interface, AI agents can look up device specifications, check reverse-engineering status, claim devices for research, and publish structured findings back into the ecosystem [packages/mcp/package.json:1-62](). 

This parent page provides a high-level overview of how the MCP server initializes transport layers, selects backends, enforces safety policies, and exposes tools. For comprehensive technical details, consult the child pages:
- **[Server, Transport and Backends](#5.1)** — Covers server instantiation, `StdioServerTransport`, read-only versus write-enabled backends, environment variable configuration (`ODB_REPO`, `ODB_API_URL`), and registry domain verification.
- **[Tools, CLI and Policy](#5.2)** — Covers the complete tool catalogue (`lookup_device`, `search_components`, `resolve_composition`, etc.), `policy.ts` guardrails, command-line usage via `cli.ts`, `SKILL.md` agent instructions, and test fixtures.

---

## Architecture Overview

The MCP server operates as a bridge between AI agent prompt contexts and OpenDeviceDB's structured device data and reusable components. 

```mermaid
graph TD
    A["AI Agent MCP Client"] -->|"stdio / StdioServerTransport"| B["createServer() in packages/mcp/src/server.ts"]
    B -->|"Query Dispatch"| C["Backend Interface in packages/mcp/src/backend.ts"]
    C -->|"Local Checkout"| D["LocalBackend class"]
    C -->|"Static API"| E["RemoteBackend class"]
    D -->|"Modifies"| F["YAML Records under data/devices/"]
    E -->|"Reads"| G["Hosted Endpoints /api/"]
```
Sources: `[packages/mcp/src/server.ts:13-46](), [packages/mcp/src/backend.ts:26-77]()`

For details on the transport layer, configuration variables, and domain verification, see [Server, Transport and Backends](#5.1).

---

## Tool Execution and Guardrails

When an agent invokes tools, requests flow through input validation schemas into core logic functions. Safety policies intercept submissions to prevent restricted operations (such as bypassing medical interlocks or drone geofencing).

```mermaid
graph TD
    H["Agent Tool Call"] -->|"Zod Schema Validation"| I["Tool Handler in packages/mcp/src/tools.ts"]
    I -->|"Content Screening"| J["policyScan() in packages/mcp/src/policy.ts"]
    J -->|"Refusal or Approval"| K["@opendevicedb/core Validation"]
    K -->|"Commit / Output"| L["Filesystem / Result Object"]
```
Sources: `[packages/mcp/src/tools.ts:1-54](), [packages/mcp/src/backend.ts:47-77]()`

For details on individual tools, the command-line interface, and policy rules, see [Tools, CLI and Policy](#5.2).

---

# Page: Server, Transport and Backends

# Server, Transport and Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [package-lock.json](package-lock.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/backend.ts](packages/mcp/src/backend.ts)
- [packages/mcp/src/server.ts](packages/mcp/src/server.ts)
- [packages/mcp/src/tools.ts](packages/mcp/src/tools.ts)
- [site/public/.well-known/mcp-registry-auth](site/public/.well-known/mcp-registry-auth)

</details>



## Purpose and Scope

This page covers the architecture of the OpenDeviceDB Model Context Protocol (MCP) server package (`@opendevicedb/mcp`). It details how the server is instantiated via `createServer`, how it communicates over standard input/output using `StdioServerTransport`, how data backends (`LocalBackend` and `RemoteBackend`) abstract local repository checkouts versus remote static APIs, how environment variables (`ODB_REPO` and `ODB_API_URL`) govern backend selection, and how registry domain verification is established via `.well-known` endpoints.

Sources: [packages/mcp/src/server.ts:1-54](), [packages/mcp/src/backend.ts:1-43]()

---

## Server Initialization and MCP Protocol

The MCP server entry point initializes an instance of `McpServer` from the `@modelcontextprotocol/sdk`, configuring server instructions and registering tools [packages/mcp/src/server.ts:13-24](). 

Tools are classified as read-only or state-mutating using the `READ_ONLY` set [packages/mcp/src/server.ts:10-11](). Each registered tool wraps its execution context, returning serialized JSON responses or error markers (`isError: true`) [packages/mcp/src/server.ts:25-44](). The server binds to `StdioServerTransport` for standard input/output communication with agent hosts [packages/mcp/src/server.ts:52]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["isMain"] -->|connects| B["StdioServerTransport"]
        C["createServer"] -->|instantiates| D["McpServer"]
        D -->|registers| E["TOOLS"]
        E -->|checks| F["READ_ONLY"]
    end

    style A fill:#none,stroke:#333
    style B fill:#none,stroke:#333
    style C fill:#none,stroke:#333
    style D fill:#none,stroke:#333
    style E fill:#none,stroke:#333
    style F fill:#none,stroke:#333
```

Sources: [packages/mcp/src/server.ts:1-54]()

---

## Backend Abstraction Interface

Data operations are mediated through the `Backend` TypeScript interface [packages/mcp/src/backend.ts:26-43](). This interface abstracts away whether data is read directly from a local git repository or fetched from a remote static JSON API.

Two primary classes implement the `Backend` interface:
1. `LocalBackend`: Operates directly on a local repository checkout [packages/mcp/src/backend.ts:47-77](). It provides full read-write capabilities, writing device YAML records directly to disk.
2. `RemoteBackend`: Operates against a remote static API endpoint [packages/mcp/src/backend.ts:97-202](). It is strictly read-only, caching HTTP responses for a duration defined by `CACHE_TTL_MS` [packages/mcp/src/backend.ts:83]().

| Backend Property / Method | `LocalBackend` Implementation | `RemoteBackend` Implementation |
|---------------------------|-------------------------------|--------------------------------|
| `kind` | `"local"` [packages/mcp/src/backend.ts:48]() | `"remote"` [packages/mcp/src/backend.ts:98]() |
| `root` | File system path string [packages/mcp/src/backend.ts:49]() | `undefined` [packages/mcp/src/backend.ts:99]() |
| `index()` | Evaluates `loadAll()` and builds index entries [packages/mcp/src/backend.ts:66]() | Fetches and normalizes `/api/index.json` [packages/mcp/src/backend.ts:138-144]() |
| `get(id)` | Searches local filesystem records [packages/mcp/src/backend.ts:67]() | Fetches slim/full records via API endpoints [packages/mcp/src/backend.ts:124-134]() |

```mermaid
graph TD
    subgraph "Code Entity Space"
        API["Backend"] -->|implemented by| LB["LocalBackend"]
        API -->|implemented by| RB["RemoteBackend"]
        LB -->|reads/writes| FS["LocalFilesystem"]
        RB -->|fetches| HTTP["RemoteStaticAPI"]
    end
```

Sources: [packages/mcp/src/backend.ts:1-202]()

---

## Environment Configuration (`ODB_REPO` and `ODB_API_URL`)

The server determines its data backend strategy from environment variables via initialization helpers [packages/mcp/src/server.ts:51](). 
* When `ODB_REPO` is specified, the server instantiates a `LocalBackend`, enabling local file edits and git-backed workflows.
* When `ODB_API_URL` (or the default public endpoint) is used, a `RemoteBackend` is configured. 

If a write operation (such as `claim_device` or `publish_findings`) is attempted against a read-only backend, the tool returns a failure response instructing the user to clone the repository, set `ODB_REPO`, and submit a pull request [packages/mcp/src/tools.ts:38-44]().

Sources: [packages/mcp/src/backend.ts:1-54](), [packages/mcp/src/tools.ts:38-44]()

---

## Registry Domain Verification

To establish authenticity within the MCP client ecosystem, the site publishes a cryptographic domain verification file located at `/.well-known/mcp-registry-auth` [site/public/.well-known/mcp-registry-auth:1](). This file contains Ed25519 public key signatures (`v=MCPv1; k=ed25519; p=...`) deployed via GitHub Pages workflows [.github/workflows/pages.yml:31-32]().

```mermaid
graph TD
    subgraph "Deployment and Verification Flow"
        WF["pages.yml"] -->|packages site/dist| ARTIFACT["GitHubPagesArtifact"]
        ARTIFACT -->|serves file| WELLKNOWN[".well-known/mcp-registry-auth"]
        WELLKNOWN -->|verifies domain| MCPClient["MCPClientRegistry"]
    end
```

Sources: [.github/workflows/pages.yml:1-49](), [site/public/.well-known/mcp-registry-auth:1]()

---

# Page: Tools, CLI and Policy

# Tools, CLI and Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/rea-device-investigation.md](docs/tutorials/rea-device-investigation.md)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/SKILL.md](packages/mcp/SKILL.md)
- [packages/mcp/src/backend.ts](packages/mcp/src/backend.ts)
- [packages/mcp/src/cli.ts](packages/mcp/src/cli.ts)
- [packages/mcp/src/policy.ts](packages/mcp/src/policy.ts)
- [packages/mcp/src/tools.ts](packages/mcp/src/tools.ts)
- [packages/mcp/test/fixture.ts](packages/mcp/test/fixture.ts)
- [packages/mcp/test/server.test.ts](packages/mcp/test/server.test.ts)
- [packages/mcp/test/tools.test.ts](packages/mcp/test/tools.test.ts)
- [site/src/layouts/Base.astro](site/src/layouts/Base.astro)
- [site/src/pages/agents.astro](site/src/pages/agents.astro)
- [site/src/pages/index.astro](site/src/pages/index.astro)

</details>



This page details the implementation of the `@opendevicedb/mcp` package, covering its tool catalogue, data backends, command-line interface (`cli.ts`), content policy guardrails (`policy.ts`), agent skill definitions (`SKILL.md`), and test fixtures.

---

## 1. Tool Catalogue and Backend Architecture

The MCP server abstracts data storage behind a unified `Backend` interface defined in `[packages/mcp/src/backend.ts:26-43]()`. It supports two modes:
1. **`LocalBackend`**: Operates directly on a local repository checkout (`[packages/mcp/src/backend.ts:47-77]()`), supporting both read and write operations (`lookup`, `search`, `claim`, `publish`).
2. **`RemoteBackend`**: Operates in read-only mode over the static API published by the Astro site (`[packages/mcp/src/backend.ts:97-144]()`), utilizing a 10-minute caching layer (`[packages/mcp/src/backend.ts:83-83]()`).

The server exposes core device tools (`[packages/mcp/src/tools.ts]()`) and component/composition tools (`[packages/mcp/src/components-tools.ts]()`):
- `lookup_device`: Queries device metadata by ID, vendor/model, or hardware identifiers (FCC ID, USB `vid:pid`, BLE name, Zigbee model), returning the full record, active claims, and a context-aware recommendation (`[packages/mcp/README.md:22-22]()`).
- `search_devices`: Performs ranked searches across names, aliases, and identifiers with filtering by category and status (`[packages/mcp/README.md:23-23]()`).
- `claim_device`: Records a temporary work claim (max 90 days) on a device, creating a schema-valid stub if needed (`[packages/mcp/README.md:24-24]()`, `[packages/mcp/src/tools.ts:90-125]()`).
- `publish_findings`: Merges verified findings, interfaces, install routes, and project links into a curated YAML record after validation and policy screening (`[packages/mcp/README.md:25-25]()`).
- `request_device`: Interacts with community device requests (`[packages/mcp/README.md:26-26]()`).
- `list_sources`: Returns aggregated database snapshots and metadata (`[packages/mcp/README.md:27-27]()`).

### Diagram: Natural Language Space to Code Entity Space (Backend and Tool Dispatch)

```mermaid
graph TD
    A["Agent/Client Request"] -->|MCP Transport| B["server.ts"]
    B --> C{Backend Selection}
    C -->|ODB_REPO set| D["LocalBackend [packages/mcp/src/backend.ts:47-77]"]
    C -->|ODB_API_URL set| E["RemoteBackend [packages/mcp/src/backend.ts:97-144]"]
    D --> F["tools.ts / components-tools.ts"]
    E --> F
    F -->|lookup_device| G["lookupDevice() [packages/mcp/src/tools.ts]"]
    F -->|claim_device| H["claimDevice() [packages/mcp/src/tools.ts]"]
    F -->|publish_findings| I["publishFindings() [packages/mcp/src/tools.ts]"]
```

Sources: `[packages/mcp/src/backend.ts:26-144](), [packages/mcp/src/tools.ts:1-125](), [packages/mcp/README.md:20-28]()`

---

## 2. Command-Line Interface (`cli.ts`)

The command-line interface (`[packages/mcp/src/cli.ts:1-68]()`) provides direct shell access to the exact same tools implemented for the MCP server. 

### Implementation Details
- **Command Mapping**: Maps top-level arguments (`lookup`, `search`, `claim`, `publish`, `request`, `sources`) to their respective tool definitions (`[packages/mcp/src/cli.ts:15-22]`).
- **Argument Parsing**: Converts CLI flag arguments (supporting both dash-separated and underscore-separated styles, e.g., `--fcc-id` or `--patch-file`) into tool input payloads (`[packages/mcp/src/cli.ts:32-53]()`).
- **Validation**: Uses Zod strict parsing against each tool's schema input shape before execution (`[packages/mcp/src/cli.ts:59-64]()`).
- **Execution**: Invokes the tool implementation using a backend instantiated via environment variables (`[packages/mcp/src/cli.ts:65-65]()`).

Sources: `[packages/mcp/src/cli.ts:1-68]()`

---

## 3. Policy Guardrails and Content Screening (`policy.ts`)

To prevent the inclusion of restricted content or regulatory violations, `[packages/mcp/src/policy.ts:1-34]()` implements an automated keyword screening utility (`policyScan`).

### Guardrail Rules
The scanner checks string fields against regular expressions targeting:
1. Defeating drone Remote ID (`[packages/mcp/src/policy.ts:7-7]()`).
2. Defeating geofencing or no-fly enforcement (`[packages/mcp/src/policy.ts:8-9]()`).
3. Bypassing safety interlocks, door locks, or thermal cut-outs on mains-powered appliances (`[packages/mcp/src/policy.ts:10-10]()`).
4. Hosting or linking proprietary firmware images, binary blobs, or dumps (`[packages/mcp/src/policy.ts:12-15]()`).

When a violation is detected, `policyRefusal` halts write operations, prevents file creation, and outputs a reference message pointing to `POLICY.md` (`[packages/mcp/src/tools.ts:46-54]()`).

Sources: `[packages/mcp/src/policy.ts:1-34](), [packages/mcp/src/tools.ts:46-54]()`

---

## 4. Agent Skill Integration (`SKILL.md`)

The package includes `[packages/mcp/SKILL.md:1-71]()`, licensed under CC0-1.0, enabling AI coding agents to adopt OpenDeviceDB workflows natively.

### Diagram: Natural Language Space to Code Entity Space (Agent Workflow)

```mermaid
graph TD
    A["User Asks to Reverse Engineer Device"] -->|Collect Identifiers| B["lookup_device Tool"]
    B -->|Code Entity| C["lookupDevice() [packages/mcp/src/tools.ts]"]
    C -->|Check Status & Claims| D{Status Evaluation}
    D -->|Open Firmware / Controllable| E["Use Existing Project / SDK"]
    D -->|No Record Found| F["claim_device Tool [packages/mcp/src/tools.ts]"]
    F -->|Create Curated YAML Stub| G["writeRecord() / schema validation"]
    H["Work & Capture Protocol"] -->|Finish Work| I["publish_findings Tool [packages/mcp/src/tools.ts]"]
    I -->|Policy Screen| J["policyScan() [packages/mcp/src/policy.ts]"]
    J -->|Pass Validation| K["Generate git / PR Next Steps"]
```

Sources: `[packages/mcp/SKILL.md:1-71](), [packages/mcp/src/tools.ts](), [packages/mcp/src/policy.ts]()`

---

## 5. Test Fixtures and Unit Verification

Testing is handled via Node's native test runner (`node --test`), operating on temporary isolated mock repositories.

### Fixture and Test Infrastructure
- **`[packages/mcp/test/fixture.ts:1-58]()`**: Constructs a temporary directory populated with standard schema files, mock curated device records (`SKY`, `TELLO`, `ARCHER`), and imported snapshot JSON payloads.
- **`[packages/mcp/test/tools.test.ts:1-388]()`**: Validates individual tool logic, ensuring correct fallback behaviors, schema compliance during claims and publications, and proper enforcement of policy guardrails.

Sources: `[packages/mcp/test/fixture.ts:1-58](), [packages/mcp/test/tools.test.ts:1-388]()`

---

# Page: Website (site/)

# Website (site/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/0c9df34c795273eef8636c450d9a3500.txt](site/public/0c9df34c795273eef8636c450d9a3500.txt)
- [site/src/integrations/sitemap.ts](site/src/integrations/sitemap.ts)
- [site/src/pages/contribute.astro](site/src/pages/contribute.astro)
- [site/src/pages/devices/[vendor]/[model].astro](site/src/pages/devices/[vendor]/[model].astro)
- [site/src/pages/devices/index.astro](site/src/pages/devices/index.astro)

</details>



The `site/` directory contains the Astro-based static site generator and web application for OpenDeviceDB. Its primary role is compiling repository data (`data/`) and workspace packages (`@opendevicedb/core`, `@opendevicedb/components`) into a high-performance static website and API bundle (`/api/index.json`). The build system resolves the repository root via environment variables, transpiles workspace TypeScript dependencies, and generates sitemaps and static search indices [site/astro.config.mjs:1-29]().

```mermaid
graph TD
    RootEnv["Process.env.ODB_REPO"] -->|Configures Root| AstroConfig["site/astro.config.mjs"]
    AstroConfig -->|Integrates Device JSON| DeviceJsonInteg["site/src/integrations/device-json.ts"]
    AstroConfig -->|Integrates Components| CompInteg["site/src/integrations/components.ts"]
    AstroConfig -->|Generates Sitemap| SitemapInteg["site/src/integrations/sitemap.ts"]
    AstroConfig -->|Bundles Core Package| CorePkg["@opendevicedb/core"]
    AstroConfig -->|Bundles Components Package| CompPkg["@opendevicedb/components"]
```
Sources: [site/astro.config.mjs:1-29]()

## Pages, Routing and Device Views

The site routing layer utilizes Astro file-based routing to serve directory views, individual device specifications, contribution guides, wanted queues, news updates, RSS feeds, and static API endpoints [site/src/pages/devices/[vendor]/[model].astro:1-215](), [site/src/pages/devices/index.astro:1-93](). Dynamic routes like `site/src/pages/devices/[vendor]/[model].astro` use `getStaticPaths()` to enumerate all records loaded from the core database layer, rendering status badges, install routes, verification metadata, and live claims [site/src/pages/devices/[vendor]/[model].astro:14-22](). 

For full details on page structures, API endpoints, and routing logic, see [Pages, Routing and Device Views](#6.1).

```mermaid
graph TD
    Browser["User Browser"] -->|Requests Device Path| DevicePage["site/src/pages/devices/[vendor]/[model].astro"]
    Browser -->|Requests Directory Path| DirectoryPage["site/src/pages/devices/index.astro"]
    Browser -->|Requests Contribute Guide| ContributePage["site/src/pages/contribute.astro"]
    DevicePage -->|Fetches Data & Status| DataLib["site/lib/data.ts"]
    DirectoryPage -->|Executes Client Search| SearchScript["site/scripts/directory.ts"]
    SitemapHook["site/src/integrations/sitemap.ts"] -->|Builds xml| Output["Static Dist Output"]
```
Sources: [site/src/pages/devices/[vendor]/[model].astro:1-215](), [site/src/pages/devices/index.astro:1-93](), [site/src/pages/contribute.astro:1-58](), [site/src/integrations/sitemap.ts:1-43]()

## Front-end Assets, Styling and Client Scripts

Client-side behavior, styling, design assets, and interactive components are managed across `site/src/` and `site/public/`. The directory search interface relies on dedicated client scripts (`site/scripts/directory.ts`) to handle real-time faceted filtering across vendors, categories, and identifiers without server roundtrips [site/src/pages/devices/index.astro:90-92](). Design elements, typography, and layout components (such as `<GetStarted />` and `<DeviceApplications />`) ensure a consistent experience across devices.

For implementation details on CSS styles, directory search scripts, UI components, and verification files, see [Front-end Assets, Styling and Client Scripts](#6.2).

Sources: [site/src/pages/devices/index.astro:90-92](), [site/src/pages/devices/[vendor]/[model].astro:1-81]()

---

# Page: Pages, Routing and Device Views

# Pages, Routing and Device Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/rea-device-investigation.md](docs/tutorials/rea-device-investigation.md)
- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/0c9df34c795273eef8636c450d9a3500.txt](site/public/0c9df34c795273eef8636c450d9a3500.txt)
- [site/src/integrations/sitemap.ts](site/src/integrations/sitemap.ts)
- [site/src/layouts/Base.astro](site/src/layouts/Base.astro)
- [site/src/pages/agents.astro](site/src/pages/agents.astro)
- [site/src/pages/contribute.astro](site/src/pages/contribute.astro)
- [site/src/pages/devices/[vendor]/[model].astro](site/src/pages/devices/[vendor]/[model].astro)
- [site/src/pages/devices/index.astro](site/src/pages/devices/index.astro)
- [site/src/pages/index.astro](site/src/pages/index.astro)

</details>



This page details the implementation of the OpenDeviceDB website layer located under `site/`. Built using Astro, the site acts as a static compile-time visualization of the repository's YAML records, schemas, and aggregated sources, while providing dynamic client-side filtering and static API endpoints.

---

## 1. Astro Build Pipeline and Configuration

The Astro configuration (`site/astro.config.mjs`) manages static site generation, workspace package bundling, and integrations. Because core modules export TypeScript directly, Vite is configured to transpile `@opendevicedb/core` and `@opendevicedb/components` within the SSR environment [site/astro.config.mjs:1-29]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Repository Data (YAML & JSON)"] -->|Read at build time| B["Astro Bundler"]
    end
    subgraph "Code Entity Space"
        B --> C["site/astro.config.mjs"]
        C --> D["deviceJson() Integration"]
        C --> E["components() Integration"]
        C --> F["sitemap() Integration"]
        D --> G["Static JSON API Outputs (/api/*.json)"]
        E --> H["Component Registry Registry"]
        F --> I["sitemap.xml & robots.txt"]
    end

    classDef default font-family:monospace;
```
*Sources: [site/astro.config.mjs:1-29]()*

The shared layout (`site/src/layouts/Base.astro`) provides global headers, custom fonts (`technor-regular.woff2`, `geist-400.ttf`), Content Security Policy metadata, and RSS autodiscovery links (`/rss.xml`) [site/src/layouts/Base.astro:1-93]().

| Layout Element | Implementation Details | File Source |
| --- | --- | --- |
| `<Base>` Component | Configures title, description, and dynamic layout classes (`is-home`, `is-device`) | `site/src/layouts/Base.astro:7-40` |
| Navigation Structure | Primary navigation arrays (`/devices/`, `/contribute/`, `/wanted/`, `/news/`) with collapsible submenus | `site/src/layouts/Base.astro:15-18` |
| Security Headers | CSP directive `frame-src blob:; object-src 'none'` | `site/src/layouts/Base.astro:34` |

*Sources: [site/src/layouts/Base.astro:1-93]()*

---

## 2. Dynamic Device Routing and Views

Device routing relies on dynamic paths generated via Astro's `getStaticPaths()` function in `site/src/pages/devices/[vendor]/[model].astro` [site/src/pages/devices/[vendor]/[model].astro:14-19](). Each record mapped from `db().records` produces a distinct static route.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Device Catalogue Record"] -->|Build execution| B["getStaticPaths()"]
    end
    subgraph "Code Entity Space"
        B --> C["site/src/pages/devices/[vendor]/[model].astro"]
        C --> D["effectiveStatus()"]
        C --> E["sortInstallRoutes()"]
        C --> F["liveClaims()"]
        C --> G["GetStarted.astro & DeviceApplications.astro"]
    end

    classDef default font-family:monospace;
```
*Sources: [site/src/pages/devices/[vendor]/[model].astro:14-22](), [site/src/pages/devices/[vendor]/[model].astro:78-81]()*

The device detail view combines metadata panels, status badges, install guides (`GetStarted.astro`), and application mappings (`DeviceApplications.astro`) [site/src/pages/devices/[vendor]/[model].astro:60-132]().

The index view (`site/src/pages/devices/index.astro`) initializes a search directory with facet counters (category, status, source, install difficulty, and cloud independence) [site/src/pages/devices/index.astro:1-93](). Client-side search execution is delegated to `site/scripts/directory.ts`.

*Sources: [site/src/pages/devices/[vendor]/[model].astro:1-132](), [site/src/pages/devices/index.astro:1-93]()*

---

## 3. Static API Endpoints and Data Integration

To support remote AI agents and external CLI tools like `usb-rea`, Astro integrations generate static JSON endpoints at build time [site/src/pages/agents.astro:62-70](). 

| Endpoint Path | Description | Data Structure |
| --- | --- | --- |
| `/api/index.json` | Complete device catalogue summary index | `id, vendor, model, aliases, category, status, sources, identifiers, claims, verified, install, updated` |
| `/api/devices/<vendor>/<model>.json` | Full normalized record payload | Merged YAML record including installation routes |
| `/api/sources.json` | Aggregated provenance sources | License information, snapshot dates, entry counts |
| `/api/wanted.json` | Ranked device feature requests | `id, vendor, model, category, identifiers, votes, url, issues, opened` |

*Sources: [site/src/pages/agents.astro:62-70]()*

---

## 4. Specialized Pages: Detect, Components, Sources, Wanted, News & RSS

The site exposes several functional pages catering to different user workflows:
* **Detect (`/detect/`)**: Client-side hardware discovery supporting USB and Bluetooth device identification against repository signatures [site/src/pages/index.astro:26-30]().
* **Agents (`/agents/`)**: Installation guides for `@opendevicedb/mcp` across AI coding environments (Claude Code, Claude Desktop, Cursor), detailing the core workflow: look up (`lookup_device`), claim (`claim_device`), work, and publish (`publish_findings`) [site/src/pages/agents.astro:1-76]().
* **Contribute (`/contribute/`)**: Pull request workflows, schema validation directives (`npm run validate`), record specifications, status levels, and partial finding templates [site/src/pages/contribute.astro:1-126]().
* **Wanted (`/wanted/`)**: Ranks open device requests by community votes, integrating with GitHub issues via `wantedIssueUrl` [site/src/pages/contribute.astro:108-117]().

*Sources: [site/src/pages/agents.astro:1-76](), [site/src/pages/contribute.astro:1-126](), [site/src/pages/index.astro:26-30]()*

---

## 5. Sitemap and SEO Integration

Sitemap compilation is handled by a custom Astro integration (`site/src/integrations/sitemap.ts`) hooked into the `astro:build:done` lifecycle event [site/src/integrations/sitemap.ts:1-43]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rendered Pages Output"] -->|Post-build hook| B["astro:build:done"]
    end
    subgraph "Code Entity Space"
        B --> C["site/src/integrations/sitemap.ts"]
        C --> D["urlset() Generator"]
        D --> E{"URL Count > 45,000?"}
        E -->|Yes| F["Generate Sitemap Index Chunks"]
        E -->|No| G["Write sitemap.xml"]
        C --> H["Write robots.txt"]
    end

    classDef default font-family:monospace;
```
*Sources: [site/src/integrations/sitemap.ts:14-43]()*

The integration filters out 404 pages and internal API paths, chunking sitemaps if URLs exceed 45,000 entries to comply with standard search engine limits, and generates an accompanying `robots.txt` referencing the sitemap index [site/src/integrations/sitemap.ts:21-39]().

*Sources: [site/src/integrations/sitemap.ts:1-43]()*

---

# Page: Front-end Assets, Styling and Client Scripts

# Front-end Assets, Styling and Client Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [news/2026-10-17-get-started.md](news/2026-10-17-get-started.md)
- [site/package.json](site/package.json)
- [site/public/google7cb5d78bc128f1e3.html](site/public/google7cb5d78bc128f1e3.html)
- [site/src/components/GetStarted.astro](site/src/components/GetStarted.astro)
- [site/src/scripts/directory.ts](site/src/scripts/directory.ts)
- [site/src/styles/global.css](site/src/styles/global.css)

</details>



The `site/` package implements the OpenDeviceDB web application using the Astro framework. This page details the styling foundations (`global.css`), client-side interactive islands (`directory.ts`), reusable component architecture (`GetStarted.astro`), verification assets, and UI testing infrastructure.

---

## 1. Styling Foundation and Design System (`global.css`)

The global styling layer establishes the OpenDeviceDB design system, derived from Figma foundations, combining custom CSS variables with local font declarations. The color palette is optimized for dark mode defaults (`color-scheme: dark`) with specific status indicator tokens (`--st-*`).

Key layout and typography foundations defined in `site/src/styles/global.css`:
- **Typography**: Imports local web fonts including `Technor` (display), `Geist` (sans-serif), `Geist Mono` (monospace), `Manrope`, and `Inter` via `@font-face` rules [site/src/styles/global.css:1-10]().
- **Color Tokens**: Defines surface levels (`--bg`, `--surface`, `--surface-2`), text variants (`--text`, `--muted`, `--subtle`), borders (`--border`), and accent highlights (`--accent`) [site/src/styles/global.css:12-21]().
- **Status Variables**: Color-codes various device states (`--st-unknown`, `--st-in-progress`, `--st-partial-protocol`, `--st-controllable`, `--st-open-firmware`) [site/src/styles/global.css:17-18]().
- **Base Elements**: Resets box sizing, layout margins, focus rings (`:focus-visible`), and scroll behavior [site/src/styles/global.css:22-53]().

```mermaid
graph TD
    Root["CSS_Root_Variables :root"] --> ColorTokens["Color & Surface Tokens --bg, --surface, --accent"]
    Root --> StatusTokens["Status Tokens --st-controllable, --st-open-firmware"]
    Root --> Typography["Font Declarations Technor, Geist, Geist Mono"]
    Typography --> BaseStyles["Global Layout & Elements body, pre, code, .container"]
```
Sources: [site/src/styles/global.css:1-53]()

---

## 2. Interactive Search Island (`directory.ts`)

The device directory uses a client-side search script (`directory.ts`) that functions as an interactive Astro island. Rather than rendering all entries server-side or shipping a monolithic DOM, it lazily loads catalog data and filters records locally in the browser.

### Data Loading and Index Merging
The `load()` function fetches both `/api/index.json` and `/api/wanted.json` on the first user interaction or when the URL contains search parameters [site/src/scripts/directory.ts:1-38](). Missing or failing requests to `wanted.json` are gracefully ignored, keeping the core directory functional [site/src/scripts/directory.ts:33-34](). Requests for devices absent from the catalog are transformed via `wantedToIndexEntry()` and appended as searchable entities [site/src/scripts/directory.ts:40-45]().

### Search Execution and URL Synchronization
Search operations leverage the browser-compatible package `@opendevicedb/core/browser` [site/src/scripts/directory.ts:5](). Filter inputs (category, status, source, install difficulty, cloud requirement) are read from the form elements and synchronized with the browser history state using `syncUrl()` [site/src/scripts/directory.ts:87-98](). Results are paginated at 50 items per page [site/src/scripts/directory.ts:8]().

```mermaid
graph TD
    UserQuery["User Input qEl, catEl, stEl"] --> LoadIndex["load() fetches /api/index.json & /api/wanted.json"]
    LoadIndex --> MergeEntries["Merge IndexEntry[] and WantedEntry[] via wantedToIndexEntry()"]
    MergeEntries --> FilterPool["Filter by sources, install difficulty, cloud status"]
    FilterPool --> CoreSearch["Execute search() from @opendevicedb/core/browser"]
    CoreSearch --> Paginate["Slice results (PAGE = 50)"]
    Paginate --> RenderDOM["render() updates #results DOM & syncUrl()"]
```
Sources: [site/src/scripts/directory.ts:1-118]()

---

## 3. Reusable UI Components (`GetStarted.astro`)

Device detail pages incorporate the `GetStarted.astro` component to render step-by-step installation guides and routes [site/src/components/GetStarted.astro:1-12](). 

### Route Processing and Difficulty Semantics
`GetStarted.astro` accepts a `DeviceRecord` and an array of `InstallReport` entries as properties [site/src/components/GetStarted.astro:11-12](). It sorts available install routes via `sortInstallRoutes()` and summarizes community reports using `summarizeReports()` and `reportsForRoute()` [site/src/components/GetStarted.astro:13-26]().

Key characteristics of install routes rendered by the component:
- **Difficulty Mapping**: Categorizes routes as `easy` ("No tools, the device stays closed"), `medium` ("Needs a cable or the command line"), or `hard` ("Opening, soldering or a programmer") [site/src/components/GetStarted.astro:16-20]().
- **Safety Guards**: Identifies dangerous mains-powered routes using `isDangerousRoute()` to inject safety warnings and restrict action buttons to official guides rather than automated installers [site/src/components/GetStarted.astro:26-54]().

```mermaid
graph TD
    DeviceRecord["DeviceRecord.install"] --> SortRoutes["sortInstallRoutes()"]
    SortRoutes --> MapCards["map() over routes"]
    MapCards --> SummarizeReports["summarizeReports(reportsForRoute())"]
    MapCards --> CheckDanger["isDangerousRoute(route)"]
    CheckDanger --> RenderArticle["Render <article class=\"route\">"]
    RenderArticle --> RenderActions["Render Official Guide / Installer links & Report link"]
```
Sources: [site/src/components/GetStarted.astro:1-92]()

---

## 4. Verification Files and UI Testing Infrastructure

### Verification Files
The `site/public/` directory hosts integration files such as Google Search Console verification HTML fragments (`google7cb5d78bc128f1e3.html`) required for domain ownership validation [site/public/google7cb5d78bc128f1e3.html:1]().

### UI Testing Setup
UI testing and accessibility compliance are driven via Playwright and Axe testing dependencies configured within `site/package.json`:
- **`check:ui`**: Executes `playwright test` for end-to-end user interface verification [site/package.json:11]()
- **Dependencies**: Integrates `@axe-core/playwright` and `@playwright/test` under `devDependencies` [site/src/package.json:20-23]()

```mermaid
graph TD
    PlaywrightConfig["site/package.json check:ui"] --> RunPlaywright["npx playwright test"]
    RunPlaywright --> AxeCore["@axe-core/playwright Accessibility Audits"]
    RunPlaywright --> AstroPreview["astro preview / dev server"]
```
Sources: [site/public/google7cb5d78bc128f1e3.html:1](), [site/package.json:1-24]()

---

# Page: Contribution, CI and Operations

# Contribution, CI and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [compositions/ultrasound/convex-replay/composition.json](compositions/ultrasound/convex-replay/composition.json)
- [scripts/build-open-image-wasm.ts](scripts/build-open-image-wasm.ts)
- [site/public/0c9df34c795273eef8636c450d9a3500.txt](site/public/0c9df34c795273eef8636c450d9a3500.txt)
- [site/src/integrations/sitemap.ts](site/src/integrations/sitemap.ts)
- [site/src/pages/contribute.astro](site/src/pages/contribute.astro)
- [site/src/pages/devices/[vendor]/[model].astro](site/src/pages/devices/[vendor]/[model].astro)
- [site/src/pages/devices/index.astro](site/src/pages/devices/index.astro)

</details>



## Purpose and Scope

This page provides an overview of how changes flow through OpenDeviceDB, spanning community contributions, continuous integration (CI) workflows, automated validation scripts, and operational triage. OpenDeviceDB operates as a git-backed registry where all modifications—including curated device records, firmware findings, claims, and build pipelines—are integrated via pull requests or automated agent submissions `[site/src/pages/contribute.astro:60-65]`. 

As a parent page, this section summarizes the operational lifecycle and routes readers to detailed child pages:
- For automated testing, GitHub Actions workflows, deployment pipelines, and operational scripts, see [CI Workflows and Scripts](#7.1).
- For instructions on contributing device YAML files, making claims, handling evidence requirements, and investigative tutorials, see [Contributing Devices and Corrections](#7.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User / AI Agent Contribution"] --> B["GitHub Pull Request"]
        C["Device Request / Wanted Issue"] --> D["Automated Triage"]
    end

    subgraph "Code Entity Space"
        B --> E["GitHub Actions ci.yml workflow [.github/workflows/ci.yml:1-51]()"]
        E --> F["Validation Scripts npm run validate"]
        E --> G["WASM Compilation build-open-image-wasm.ts [scripts/build-open-image-wasm.ts:1-48]()"]
        D --> H["Wanted Triage & Reports scripts/"]
    end

    Sources: [.github/workflows/ci.yml:1-51](), [scripts/build-open-image-wasm.ts:1-48](), [site/src/pages/contribute.astro:60-65]()
```

---

## Change Flow and Operational Lifecycle

The OpenDeviceDB ecosystem ensures data integrity and build reproducibility by enforcing rigorous automated checks before any record or component is merged into the `main` branch. Contributions typically originate from human contributors or AI agents utilizing the Model Context Protocol (MCP) server `[site/src/pages/contribute.astro:60-65]`.

### The Contribution Pipeline

When a contributor updates or adds a device record under `data/devices/<vendor>/<model>.yaml`, standard verification procedures must execute locally and within the CI environment `[site/src/pages/contribute.astro:67-73]`:
1. **Fork and Edit**: Curated files override imported baseline data `[site/src/pages/contribute.astro:69-77]`.
2. **Schema & Rule Validation**: Running `npm run validate` checks every record against `schema/device.schema.json` `[site/src/pages/contribute.astro:71-71]`.
3. **Automated Testing**: CI jobs validate core packages, importers, knowledge specifications, and WASM build integrity `[.github/workflows/ci.yml:7-22]`.

```mermaid
graph TD
    subgraph "Contribution Lifecycle"
        S1["YAML Device Record data/devices/"] --> S2["npm run validate schema/device.schema.json"]
        S2 --> S3["CI Pipeline Workflow [.github/workflows/ci.yml:1-51]()"]
        S3 --> S4["WASM Reproducibility Check [scripts/build-open-image-wasm.ts:1-48]()"]
        S4 --> S5["Deployment & Static Site Generation site/"]
    end

    Sources: [.github/workflows/ci.yml:1-51](), [scripts/build-open-image-wasm.ts:1-48](), [site/src/pages/contribute.astro:69-77]()
```

---

## CI Workflows and Scripts

Continuous integration is orchestrated via GitHub Actions workflows and a suite of validation scripts located in `scripts/`. The primary test workflow executes across Linux environments using Node.js and Rust toolchains to verify TypeScript packages, Python/Node validation utilities, and WASM compilation artifacts `[.github/workflows/ci.yml:7-52]`.

For detailed documentation on workflow configurations (`ci.yml`, `import.yml`, `pages.yml`), issue-driven update mechanisms, and operational scripts (`validate-knowledge`, `wanted-triage`, `pack-probe-resources`), see [CI Workflows and Scripts](#7.1).

Sources: `[.github/workflows/ci.yml:1-51]()`, `[scripts/build-open-image-wasm.ts:1-48]()`

---

## Contributing Devices and Corrections

Contributing to OpenDeviceDB ranges from submitting small protocol findings (`partial` interfaces with honest confidence ratings) to documenting complete installation routes and hardware claims `[site/src/pages/contribute.astro:84-125]`. Contributors can utilize issue templates, the web contribution guide `[site/src/pages/contribute.astro:59-65]`, or device claim mechanisms that register active reverse-engineering efforts to prevent duplicated work `[site/src/pages/contribute.astro:98-105]`.

For detailed guidance on issue templates, device request and claim flows, evidence standards, and investigative walkthroughs, see [Contributing Devices and Corrections](#7.2).

Sources: `[site/src/pages/contribute.astro:59-125]()`, `[site/src/pages/devices/[vendor]/[model].astro:1-132]()`

---

# Page: CI Workflows and Scripts

# CI Workflows and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/import.yml](.github/workflows/import.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [compositions/ultrasound/convex-replay/composition.json](compositions/ultrasound/convex-replay/composition.json)
- [data/imported/chdk.json](data/imported/chdk.json)
- [package-lock.json](package-lock.json)
- [packages/importers/src/camera-ids.ts](packages/importers/src/camera-ids.ts)
- [packages/importers/src/sources/chdk.ts](packages/importers/src/sources/chdk.ts)
- [packages/importers/test/chdk.test.ts](packages/importers/test/chdk.test.ts)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/server.ts](packages/mcp/src/server.ts)
- [scripts/build-open-image-wasm.ts](scripts/build-open-image-wasm.ts)
- [site/public/.well-known/mcp-registry-auth](site/public/.well-known/mcp-registry-auth)

</details>



## Purpose and Scope
This page details the continuous integration (CI) workflows, automated importers, deployment pipelines, and operational scripts that maintain the integrity of the OpenDeviceDB codebase. These workflows run on GitHub Actions to enforce schema compliance, validate component manifests, verify reproducible WebAssembly (WASM) builds, fetch external device snapshots, and publish the static Astro site with real-time issue synchronization.

Sources: [.github/workflows/ci.yml:1-51](), [.github/workflows/import.yml:1-39](), [.github/workflows/pages.yml:1-49]()

---

## 1. Core Continuous Integration Pipelines (`ci.yml`)

The primary CI pipeline is defined in `.github/workflows/ci.yml` and executes on every pull request and push to the `main` branch. It is split into two primary concurrent jobs: `test` and `probe-wasm`.

### The `test` Job
The `test` job sets up Node.js (Node 26 with npm caching enabled), installs workspace dependencies via `npm ci`, and executes the complete validation suite across packages:
- `npm run validate`: Validates device records, schemas, and structure.
- `npm run knowledge:check`: Validates the pilot contracts and domain knowledge specs.
- `npm run components:check` and `npm run components:test`: Validates and tests reusable component manifests.
- Workspace unit tests: Runs node test runners for `@opendevicedb/core`, `@opendevicedb/importers`, `@opendevicedb/mcp`, and raw scripts (`node --test scripts/*.test.ts`).

### The `probe-wasm` Job
The `probe-wasm` job ensures cross-compilation reliability for reverse-engineered ultrasound probe decoders. It installs a pinned Rust toolchain (`1.99.0` with the `wasm32-wasip1` target), executes reproducibility wrappers (`reproducible-rustc.rs`), runs Cargo tests for decoder crates, and verifies build outputs against locked artifacts using `scripts/build-open-image-wasm.ts`.

```mermaid
graph TD
    Trigger[("Push / Pull Request")] --> CI[.github/workflows/ci.yml]
    CI --> JobTest["Job: test"]
    CI --> JobWasm["Job: probe-wasm"]
    
    JobTest --> NodeSetup["actions/setup-node (v26)"]
    NodeSetup --> NpmCI["npm ci"]
    NpmCI --> Validate["npm run validate"]
    NpmCI --> KnowledgeCheck["npm run knowledge:check"]
    NpmCI --> CompTest["npm run components:test"]
    NpmCI --> CoreTest["npm test -w @opendevicedb/core"]
    NpmCI --> ImporterTest["npm test -w @opendevicedb/importers"]
    NpmCI --> McpTest["npm test -w @opendevicedb/mcp"]
    
    JobWasm --> RustSetup["rustup toolchain install 1.99.0"]
    RustSetup --> TargetAdd["rustup target add wasm32-wasip1"]
    TargetAdd --> RustcTest["reproducible-rustc.rs test"]
    TargetAdd --> CargoTest["cargo test --locked"]
    CargoTest --> WasmCheck["npm run probe:open:check"]
    WasmCheck --> ArtifactUpload["actions/upload-artifact@v4 (on failure)"]
```
Sources: [.github/workflows/ci.yml:1-51]()

---

## 2. Remote Importer Workflow (`import.yml`)

Certain external data sources (such as the CHDK autobuild server at `mighty-hoernsche.de`) are rate-limited or unreachable from standard local networks. The `import.yml` workflow allows manual or scheduled execution of scrapers on GitHub's network.

### Execution Flow
1. **Workflow Dispatch**: Triggered manually via `workflow_dispatch` with an input parameter specifying the target source (defaulting to `chdk`).
2. **Environment Setup**: Provisions Node.js 24 and runs `npm ci`.
3. **Data Fetching and Normalization**: Executes `npm run import -- "$SOURCE"`, which queries upstream sources, parses records, and updates snapshots in `data/imported/` (e.g., `data/imported/chdk.json`).
4. **Validation & Commit**: Runs `npm run validate` to ensure normalized records conform to the device schema, then automatically commits changes back to the active branch using the `github-actions[bot]` persona.

```mermaid
graph TD
    Dispatch["workflow_dispatch (input: source)"] --> ImportYml[.github/workflows/import.yml]
    ImportYml --> Checkout["actions/checkout@v5"]
    Checkout --> SetupNode["actions/setup-node (v24)"]
    SetupNode --> RunImport["npm run import -- $SOURCE"]
    RunImport --> ScriptLogic["packages/importers/src/sources/chdk.ts"]
    ScriptLogic --> WriteSnapshot["data/imported/chdk.json"]
    WriteSnapshot --> Validate["npm run validate"]
    Validate --> GitCommit["git commit -m 'Import: refresh $SOURCE'"]
    GitCommit --> GitPush["git push"]
```
Sources: [.github/workflows/import.yml:1-39](), [data/imported/chdk.json:1-13](), [packages/importers/src/sources/chdk.ts:100-113]()

---

## 3. Deployment and Issue-Driven Synchronization (`pages.yml`)

The static site and MCP registry authentication files are deployed via `.github/workflows/pages.yml`. 

### Triggers
- **Push**: Commits to the `main` branch.
- **Schedule**: Cron trigger (`17 */6 * * *`) to automatically drop expired claims and refresh wanted request counts.
- **Issues**: Triggers on `[opened, closed, reopened, edited, deleted]` to keep device requests (`wanted.json`) and install reports synchronized with GitHub Issues.

### Build and Packaging
The `build` job runs validation, builds the Astro site (`npm run build -w site`), and bundles the output using a custom `tar` command. Unlike standard actions that drop dotfiles, this step preserves critical verification files like `site/public/.well-known/mcp-registry-auth` required for MCP Registry domain verification.

```mermaid
graph TD
    Triggers["Push / Cron (6h) / Issues API"] --> PagesYml[.github/workflows/pages.yml]
    PagesYml --> BuildJob["Job: build"]
    BuildJob --> SetupNode["actions/setup-node (v26)"]
    SetupNode --> NpmCI["npm ci"]
    NpmCI --> Validate["npm run validate"]
    Validate --> AstroBuild["npm run build -w site (reads issues API)"]
    AstroBuild --> PackageTar["tar --directory site/dist -cvf artifact.tar (preserves .well-known/mcp-registry-auth)"]
    PackageTar --> UploadArtifact["actions/upload-artifact@v4 (github-pages)"]
    UploadArtifact --> DeployJob["Job: deploy (actions/deploy-pages@v4)"]
```
Sources: [.github/workflows/pages.yml:1-49]()

---

## 4. Build and Operational Scripts (`scripts/`)

The repository includes automation scripts in the `scripts/` directory to manage knowledge validation, issue triage, and deterministic WASM compilation.

### Reproducible WASM Compilation (`scripts/build-open-image-wasm.ts`)
The `scripts/build-open-image-wasm.ts` script handles deterministic builds for ultrasound image processing components. It prevents workspace environment drift through the following mechanisms:
1. **Source Lock Verification**: Validates file hashes against `shared-sources.json` to ensure upstream decoder sources have not been altered.
2. **Deterministic Rustc Wrapper**: Compiles and invokes a custom compiler wrapper (`reproducible-rustc.rs`) to strip non-deterministic paths, metadata, and timestamps.
3. **Target Configuration**: Enforces `--target wasm32-wasip1`, single code generation units (`codegen-units=1`), and path prefix remapping (`--remap-path-prefix`).

```mermaid
graph TD
    ScriptCall["node scripts/build-open-image-wasm.ts --version X.Y.Z [--check]"] --> ReadLock[Read shared-sources.json]
    ReadLock --> HashCheck{Verify SHA256 hashes}
    HashCheck -->|Mismatch| Error[Throw Error: Shared source changed]
    HashCheck -->|Match| CompileWrapper["Compile reproducible-rustc.rs"]
    CompileWrapper --> EnvSetup["Set RUSTC_WRAPPER & CARGO_ENCODED_RUSTFLAGS"]
    EnvSetup --> CargoBuild["cargo build --target wasm32-wasip1 --release --locked"]
    CargoBuild --> OutputWasm["decoder.wasm artifact generated"]
    OutputWasm --> CheckMode{Is --check flag set?}
    CheckMode -->|Yes| CompareBytes["Compare binary against existing decoder.wasm"]
    CheckMode -->|No| CopyArtifact["Copy built WASM to component root"]
```
Sources: [scripts/build-open-image-wasm.ts:1-48]()

---

---

# Page: Contributing Devices and Corrections

# Contributing Devices and Corrections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorials/rea-device-investigation.md](docs/tutorials/rea-device-investigation.md)
- [glama.json](glama.json)
- [site/public/0c9df34c795273eef8636c450d9a3500.txt](site/public/0c9df34c795273eef8636c450d9a3500.txt)
- [site/src/integrations/sitemap.ts](site/src/integrations/sitemap.ts)
- [site/src/layouts/Base.astro](site/src/layouts/Base.astro)
- [site/src/pages/agents.astro](site/src/pages/agents.astro)
- [site/src/pages/contribute.astro](site/src/pages/contribute.astro)
- [site/src/pages/devices/[vendor]/[model].astro](site/src/pages/devices/[vendor]/[model].astro)
- [site/src/pages/devices/index.astro](site/src/pages/devices/index.astro)
- [site/src/pages/index.astro](site/src/pages/index.astro)

</details>



## Purpose and Scope

This page documents the technical workflows, data standards, and validation pipelines for contributing device records, corrections, partial findings, and installation routes to OpenDeviceDB. Contributions flow through GitHub pull requests, structured YAML files under `data/devices/`, or automated tool calls via the Model Context Protocol (MCP) server. 

Sources: [site/src/pages/contribute.astro:1-126](), [site/src/pages/agents.astro:1-76]()

---

## 1. The Pull Request and Curation Workflow

All permanent updates to the database are stored as curated YAML records under `data/devices/<vendor>/<model>.yaml` [site/src/pages/contribute.astro:10-73](). When a user or AI agent submits a contribution, it follows a strict schema validation pipeline provided by `@opendevicedb/core` [site/src/pages/contribute.astro:70-73]().

```mermaid
graph TD
  User["User / AI Agent"] -->|"Submit YAML / MCP"| PR["GitHub Pull Request"]
  PR -->|"Trigger CI"| Val["npm run validate"]
  Val -->|"Check schema"| Schema["schema/device.schema.json"]
  Schema -->|"Pass"| Build["Astro Static Build site/"]
  Build -->|"Deploy"| Live["opendevicedb.org"]

  style User fill:none,stroke:#000,stroke-width:2px
  style PR fill:none,stroke:#000,stroke-width:2px
  style Val fill:none,stroke:#000,stroke-width:2px
  style Schema fill:none,stroke:#000,stroke-width:2px
  style Build fill:none,stroke:#000,stroke-width:2px
  style Live fill:none,stroke:#000,stroke-width:2px
```

*Figure 1: Contribution data flow from local submission to production deployment, validated via `schema/device.schema.json`.*

Sources: [site/src/pages/contribute.astro:67-77]()

---

## 2. Device Request and Claim Lifecycle

To prevent duplicated reverse-engineering efforts, OpenDeviceDB implements a two-pronged coordination model: **Requests** for unlisted or unsupported hardware, and **Claims** for active investigations.

### Device Requests
When a device is missing or has no usable open-source implementation (`wantedOpen` status determined by `statusRank(status) < statusRank("partial-protocol")`), users and agents use `wantedIssueUrl` to open a tracking issue [site/src/pages/devices/[vendor]/[model].astro:38-42](). Community members express interest via GitHub thumbs-up reactions, which are aggregated onto the `/wanted/` directory [site/src/pages/contribute.astro:107-116]().

### Active Claims
When an investigator begins working on a device, they add a claim block to the YAML record. This exposes the device with an `in-progress` status badge on the frontend [site/src/pages/contribute.astro:98-105]() and flags it during MCP agent lookups [site/src/pages/agents.astro:44-51]().

```yaml
claims:
  - who: Jane Doe
    contact: https://github.com/janedoe
    scope: BLE control protocol
    since: 2026-10-17
    expires: 2026-11-16
    agent: claude-code
```

Claims enforce an expiration limit (maximum 90 days) to prevent stale locks from blocking other contributors [site/src/pages/contribute.astro:101-102]().

```mermaid
graph TD
  Lookup["lookup_device"] --> Check{"Device Usable?"}
  Check -->|"No"| Want["request_device / wanted.json"]
  Check -->|"Yes / In Progress"| Claim["claim_device"]
  Claim -->|"Set Expiration"| LiveClaim["liveClaims() in data.ts"]
  LiveClaim -->|"Display badge"| Frontend["devices/[vendor]/[model].astro"]

  style Lookup fill:none,stroke:#000,stroke-width:2px
  style Check fill:none,stroke:#000,stroke-width:2px
  style Want fill:none,stroke:#000,stroke-width:2px
  style Claim fill:none,stroke:#000,stroke-width:2px
  style LiveClaim fill:none,stroke:#000,stroke-width:2px
  style Frontend fill:none,stroke:#000,stroke-width:2px
```

*Figure 2: Lifecycle flow of device lookups, claims, and frontend rendering handled by `liveClaims` and `wantedById`.*

Sources: [site/src/pages/contribute.astro:98-116](), [site/src/pages/devices/[vendor]/[model].astro:38-40]()

---

## 3. Evidence Standards and Partial Findings

OpenDeviceDB encourages iterative contributions. Full protocol reverse engineering is not required to submit a record; partial findings are welcomed if accompanied by transparent confidence levels and provenance data [site/src/pages/contribute.astro:84-91]().

### Partial Findings Format
Interfaces document discovered service UUIDs, command frame headers, or register maps with an honest confidence score [site/src/pages/contribute.astro:84-91]().

```yaml
interfaces:
  - name: BLE light control
    transport: ble
    status: partial
    confidence: low
    notes: >-
      Commands go to characteristic 0000ffe1 (service 0000ffe0), 7-byte frames
      starting 0x7e, ending 0xef; byte 3 = brightness 0-100. Seen in captures,
      not replayed yet.
```

### Verification Standards
Verification records distinguish between static analysis and dynamic execution. A finding is marked as `hardware-replay` only when a reproducible test has been executed on physical hardware against a stated firmware version [site/src/pages/agents.astro:53-57]().

```yaml
verification:
  - method: hardware-replay
    by: Jane Doe
    date: 2026-11-10
    firmware: "1.4.2"
    notes: tests/replay_takeoff_land.py passes on two units
```

Sources: [site/src/pages/contribute.astro:84-96](), [site/src/pages/agents.astro:53-60]()

---

## 4. Tutorial: Investigating a Device with REA and OpenDeviceDB

The repository provides structured guidance for conducting scoped device investigations in `docs/tutorials/rea-device-investigation.md` [docs/tutorials/rea-device-investigation.md:1-111](). The investigation loop consists of five operational phases:

1. **Look Up First:** Query the database using the website, static API (`/api/devices/<vendor>/<model>.json`), or MCP server (`lookup_device`) to verify existing documentation, hardware revisions, and firmware dependencies [docs/tutorials/rea-device-investigation.md:22-45]().
2. **Choose One Open Question:** Select a single unanswered protocol interaction or command structure (e.g., verifying SD-card search payload responses) rather than attempting a full device overhaul [docs/tutorials/rea-device-investigation.md:47-64]().
3. **Plan with the REA Template:** Establish a formal hypotheses template documenting starting state, expected inputs, expected outputs based on sources, and local capture scopes [docs/tutorials/rea-device-investigation.md:65-95]().
4. **Investigate:** Execute the single scoped action, compare packet capture fields against notes, and record negative or partial results [docs/tutorials/rea-device-investigation.md:96-103]().
5. **Contribute Scoped Findings:** Submit corrections via the MCP `claim_device` and `publish_findings` tools or a pull request, updating protocol notes and maintaining clear provenance [docs/tutorials/rea-device-investigation.md:104-111]().

Sources: [docs/tutorials/rea-device-investigation.md:1-111]()

---

# Page: Community Outreach Program

# Community Outreach Program

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/outreach/README.md](docs/outreach/README.md)
- [docs/outreach/log.json](docs/outreach/log.json)
- [docs/outreach/manual-posting.md](docs/outreach/manual-posting.md)
- [docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md](docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md)
- [docs/outreach/messages/2026-11-04/colmap.md](docs/outreach/messages/2026-11-04/colmap.md)
- [docs/outreach/messages/2026-11-04/flashrom-developers.md](docs/outreach/messages/2026-11-04/flashrom-developers.md)
- [docs/outreach/messages/2026-11-04/hydrabus.md](docs/outreach/messages/2026-11-04/hydrabus.md)
- [docs/outreach/messages/2026-11-04/inav-source-followup.md](docs/outreach/messages/2026-11-04/inav-source-followup.md)
- [docs/outreach/messages/2026-11-04/openmvs.md](docs/outreach/messages/2026-11-04/openmvs.md)
- [docs/outreach/messages/2026-11-04/printalyzer-derek-konigsberg.md](docs/outreach/messages/2026-11-04/printalyzer-derek-konigsberg.md)
- [docs/outreach/messages/2026-11-04/pslab-fossasia.md](docs/outreach/messages/2026-11-04/pslab-fossasia.md)
- [docs/outreach/messages/2026-11-04/qmk.md](docs/outreach/messages/2026-11-04/qmk.md)
- [docs/outreach/messages/2026-11-04/sensor-watch.md](docs/outreach/messages/2026-11-04/sensor-watch.md)
- [docs/outreach/messages/2026-11-10/qcodes.md](docs/outreach/messages/2026-11-10/qcodes.md)
- [docs/outreach/research.md](docs/outreach/research.md)

</details>



The Community Outreach Program (`docs/outreach`) serves as the persistent operational journal for OpenDeviceDB adoption work, upstream communication, and community research [docs/outreach/README.md:1-3]. Its primary purpose is to prevent duplicate efforts, maintain transparent records of project contact, enforce strict data-privacy filters, and establish unambiguous status semantics for every outreach action [docs/outreach/README.md:3-10, docs/outreach/log.json:6-20]. 

This page provides a high-level overview of the outreach architecture, privacy enforcement policies, and status models. For granular details on tracking logs and historical messages, see the child pages below:
- For ledger lifecycles, research notes, and manual posting guidelines, see [Outreach Ledger and Research Process](#8.1).
- For historical message archives by date and upstream integrations (such as fwupd, QMK, and liquidctl), see [Message Archive and Upstream Contributions](#8.2).

## Outreach Architecture and Privacy Rules

The outreach subsystem is organized around a core journal [`docs/outreach/README.md`](), a structured machine-readable contact log [`docs/outreach/log.json`](), research candidate summaries [`docs/outreach/research.md`](), manual posting guides [`docs/outreach/manual-posting.md`](), and a date-partitioned message archive [`docs/outreach/messages/`](). 

To protect personal privacy and comply with strict AI-policy and data-minimization standards, the outreach framework enforces a rigorous boundary: only public project contacts and outgoing professional messages are tracked [docs/outreach/log.json:6-6]. All mailbox identifiers, mail headers, confirmation tokens, physical addresses, phone numbers, and private correspondence are strictly excluded from the repository [docs/outreach/log.json:6-6].

```mermaid
graph TD
    A["OutreachRoot"] --> B["README.md"]
    A --> C["log.json"]
    A --> D["research.md"]
    A --> E["manual-posting.md"]
    A --> F["messages/"]
    
    B --> G["PersistentJournal"]
    C --> H["ContactRegister"]
    D --> I["CommunityAnalysis"]
    E --> J["ManualChannels"]
    F --> K["ArchiveByDate"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [docs/outreach/README.md:1-9](), [docs/outreach/log.json:1-33]()

## Status Semantics and Lifecycle Management

To avoid exaggerating community engagement or conflating an automated notification with human adoption, `docs/outreach/log.json` defines rigid status semantics for every entry [docs/outreach/log.json:7-20]. A sent message is never assumed to be read, a moderation hold is not a publication, and an automatic acknowledgement is never categorized as a substantive response [docs/outreach/README.md:12-15].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LS1["OutgoingMessageSent"]
        LS2["ModerationQueue"]
        LS3["CommunityResponse"]
    end

    subgraph "CodeEntitySpace"
        CS1["log.json : status=sent"]
        CS2["log.json : status=held_for_moderation"]
        CS3["log.json : status=substantive_response_received"]
        CS4["README.md : ContactRegister"]
    end

    LS1 --> CS1
    LS2 --> CS2
    LS3 --> CS3
    CS1 --> CS4
    CS2 --> CS4
    CS3 --> CS4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [docs/outreach/log.json:7-20](), [docs/outreach/README.md:12-53]()

The defined statuses distinguish between simple transmission, moderation states, and active human interactions, providing clear guardrails for automated agents and human maintainers alike [docs/outreach/log.json:7-20].

Sources: [docs/outreach/log.json:1-20](), [docs/outreach/README.md:1-15]()

## Child Pages Overview

The documentation for the Community Outreach Program branches into two detailed child topics:

- **[Outreach Ledger and Research Process](#8.1)**: Explains the structure of `log.json`, the lifecycle of outreach statuses, candidate research notes in `research.md`, the persistent journal in `README.md`, manual-posting tracking in `manual-posting.md`, and compliance categories for AI-assisted operations.
- **[Message Archive and Upstream Contributions](#8.2)**: Details the layout of `docs/outreach/messages/` partitioned by date, alongside case studies of representative upstream pull requests and discussions (including fwupd, liquidctl, OpenWrt, QMK, aquacomputer hwmon, Theengs, PyMeasure, and usb-rea).

Sources: [docs/outreach/README.md:1-9](), [docs/outreach/log.json:1-21]()

---

# Page: Outreach Ledger and Research Process

# Outreach Ledger and Research Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/outreach/README.md](docs/outreach/README.md)
- [docs/outreach/log.json](docs/outreach/log.json)
- [docs/outreach/manual-posting.md](docs/outreach/manual-posting.md)
- [docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md](docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md)
- [docs/outreach/messages/2026-11-04/colmap.md](docs/outreach/messages/2026-11-04/colmap.md)
- [docs/outreach/messages/2026-11-04/flashrom-developers.md](docs/outreach/messages/2026-11-04/flashrom-developers.md)
- [docs/outreach/messages/2026-11-04/hydrabus.md](docs/outreach/messages/2026-11-04/hydrabus.md)
- [docs/outreach/messages/2026-11-04/inav-source-followup.md](docs/outreach/messages/2026-11-04/inav-source-followup.md)
- [docs/outreach/messages/2026-11-04/openmvs.md](docs/outreach/messages/2026-11-04/openmvs.md)
- [docs/outreach/messages/2026-11-04/printalyzer-derek-konigsberg.md](docs/outreach/messages/2026-11-04/printalyzer-derek-konigsberg.md)
- [docs/outreach/messages/2026-11-04/pslab-fossasia.md](docs/outreach/messages/2026-11-04/pslab-fossasia.md)
- [docs/outreach/messages/2026-11-04/qmk.md](docs/outreach/messages/2026-11-04/qmk.md)
- [docs/outreach/messages/2026-11-04/sensor-watch.md](docs/outreach/messages/2026-11-04/sensor-watch.md)
- [docs/outreach/messages/2026-11-10/qcodes.md](docs/outreach/messages/2026-11-10/qcodes.md)
- [docs/outreach/research.md](docs/outreach/research.md)

</details>



## Purpose and Scope

The `docs/outreach/` subsystem establishes a structured framework for managing community research, upstream communication, contact tracking, and AI-policy compliance within OpenDeviceDB. Because the directory indexes reverse-engineered protocols, firmware, and open hardware components across diverse domains (such as medical devices, lab instruments, and embedded IoT hardware), outreach requires rigorous provenance tracking. 

The scope of this subsystem covers:
- Structured contact logging and lifecycle management via `docs/outreach/log.json` [docs/outreach/log.json:1-2300]().
- Persistent research baselines and candidate community mapping via `docs/outreach/research.md` [docs/outreach/research.md:1-821]().
- Manual-posting tracking and community-specific posting policies via `docs/outreach/manual-posting.md` [docs/outreach/manual-posting.md:1-230]().
- Persistent journal navigation via `docs/outreach/README.md` [docs/outreach/README.md:1-211]().
- Archived outgoing professional messages and public discussion contributions under `docs/outreach/messages/` [docs/outreach/README.md:8](), maintaining strict AI-assistance policy disclosures and verification flags.

Sources: `docs/outreach/log.json` [docs/outreach/log.json:1-2300](), `docs/outreach/research.md` [docs/outreach/research.md:1-821](), `docs/outreach/README.md` [docs/outreach/README.md:1-211](), `docs/outreach/manual-posting.md` [docs/outreach/manual-posting.md:1-230]()

---

## The Outreach Ledger Architecture (`log.json`)

The machine-readable outreach ledger is defined in `docs/outreach/log.json` [docs/outreach/log.json:1-2300](). It records outgoing professional messages, public GitHub discussion contributions, mailing list submissions, and their verification states.

### Data Model and Schema

The ledger JSON object contains top-level metadata and a primary `contacts` array:
- `schema_version`: Integer specifying the ledger schema version (`1`) [docs/outreach/log.json:2]().
- `project`: Target repository identifier (`"OpenDeviceDB"`) [docs/outreach/log.json:3]().
- `last_verified_at`: ISO 8601 timestamp of the last verification sweep [docs/outreach/log.json:4]().
- `scope`: Textual disclaimer clarifying that entries represent recoverable working-session history rather than complete lifetime contact logs [docs/outreach/log.json:5]().
- `privacy`: Explicit boundaries governing stored records [docs/outreach/log.json:6]().
- `status_semantics`: Dictionary defining each allowed `status` string [docs/outreach/log.json:7-20]().
- `contacts`: Array of contact objects containing name, channel, status, recipient, timestamps, subject, message file reference, contact source URL, verification flags, and next actions [docs/outreach/log.json:21-33]().

### Privacy Rules

To protect personal data and comply with communication policies, `docs/outreach/log.json` enforces strict privacy boundaries:
- Only public project contacts and outgoing professional messages are recorded [docs/outreach/log.json:6]().
- Mailbox identifiers, mail headers, confirmation/cancellation tokens, physical residence details, phone numbers, and personal correspondence are strictly excluded [docs/outreach/log.json:6]().
- Private replies received are recorded with restricted metadata, ensuring raw correspondence text remains uncommitted and private [docs/outreach/log.json:98-102]().

### Status Semantics

The ledger defines exact operational meanings for contact statuses to prevent overstating engagement or adoption:
- `sent`: Outgoing email observed; delivery, public distribution, and human interest are unestablished [docs/outreach/log.json:8]().
- `sent_and_read_back`: Stored outgoing email, recipient, and content read back successfully; no delivery or engagement claim [docs/outreach/log.json:9]().
- `published`: Public GitHub permalink observed [docs/outreach/log.json:10]().
- `published_and_read_back`: Public GitHub author and exact outgoing content read back successfully [docs/outreach/log.json:11]().
- `automatic_acknowledgement`: Automatic reply only [docs/outreach/log.json:12]().
- `held_for_moderation`: Mailing-list notice confirms a hold; publication is unestablished [docs/outreach/log.json:13]().
- `subscription_help_requested`: Subscription remains unconfirmed; list-owner assistance requested without resending original post [docs/outreach/log.json:14]().
- `declined_do_not_contact`: Community declined interaction; no further contact [docs/outreach/log.json:15]().
- `substantive_response_received`: Concrete human response observed; not evidence that an integration is implemented [docs/outreach/log.json:16]().
- `subscription_requested`: Administrative subscription request sent and read back [docs/outreach/log.json:17]().
- `private_response_received`: Reply to private correspondence observed; contents remain private [docs/outreach/log.json:18]().
- `human_response_received_owner_only`: Human reply requests communication without AI assistance; automated drafts are halted [docs/outreach/log.json:19]().

```mermaid
title "Outreach Ledger Data Flow and JSON Schema Mapping"

graph TD
    Root["docs/outreach/log.json"] --> Meta["Top-Level Metadata schema_version, last_verified_at, scope, privacy"]
    Root --> Semantics["status_semantics Dictionary sent, published, held_for_moderation, substantive_response_received..."]
    Root --> ContactsArray["contacts Array"]
    
    ContactsArray --> ContactObj["Contact Object name, channel, status, recipient, sent_at, subject, message, contact_source, outgoing_text_verified, next_action"]
    
    ContactObj --> MessageRef["messages/YYYY-MM-DD/filename.md"]
    ContactObj --> SourceRef["Public Source URL or Contact Page"]
    
    style Root fill:none,stroke:#333,stroke-width:2px
    style ContactsArray fill:none,stroke:#333,stroke-width:1px
    style ContactObj fill:none,stroke:#333,stroke-width:1px
```
Sources: `docs/outreach/log.json` [docs/outreach/log.json:1-2300]()

---

## Research Baseline and Candidate Communities (`research.md` and `README.md`)

The research process is documented in `docs/outreach/research.md` [docs/outreach/research.md:1-821]() and summarized in `docs/outreach/README.md` [docs/outreach/README.md:1-211](). It establishes historical baselines (e.g., baseline date `2026-11-04`) and segregates public community engagement into distinct technical domains [docs/outreach/research.md:3]().

### Open Medical, Scientific, and Biosensing Hardware

Research entries in this category evaluate alignment with open science and health hardware standards:
- **OSHWA / Open Healthware**: Education guide resources and contact routing via `OpenHealthware@oshwa.org` [docs/outreach/research.md:9]().
- **Openwater**: Open-LIFU and Open-Motion overlap with ultrasound and optical imaging protocols [docs/outreach/research.md:10]().
- **OpenBCI**: Biosensing boards, firmware, and acquisition formats [docs/outreach/research.md:11]().
- **Open Source Imaging Initiative (OSI²)**: Open imaging catalogue and reproducible documentation mapping [docs/outreach/research.md:12]().
- **Glia & Open Source Medical Supplies**: Local fabrication and medical design networks [docs/outreach/research.md:13-14]().
- **OpenFlexure, Open-Source Leg, EmotiBit, BrainFlow, and Tympan**: Evaluation of hardware SDKs, sensor interfaces (such as AS5048B), and firmware dependencies [docs/outreach/research.md:15-19]().

### Firmware, Drivers, and Device Discovery

Research entries in this category track upstream feedback regarding schema design, target mapping, and hardware identity:
- **EdgeTX**: Community feedback distinguishing open-firmware hardware from reclaimed closed hardware, tracking release series `fw.json` [docs/outreach/research.md:28]().
- **OpenPrinting**: Foomatic-db printer records and parser mappings [docs/outreach/research.md:29]().
- **thingino**: Camera profile hardware variants [docs/outreach/research.md:30]().
- **Betaflight & Inav**: Firmware targets versus unique physical hardware products [docs/outreach/research.md:31]().
- **rtl_433, Zigbee2MQTT, Tasmota, and Z-Wave JS**: Upstream machine-readable definitions and conditional parameter handling [docs/outreach/research.md:32-35]().

```mermaid
title "Outreach Status Lifecycle and Verification Flow"

graph TD
    Draft["Outgoing Message Draft"] --> Verify["outgoing_text_verified = true"]
    Verify --> ChannelSend{Choose Channel}
    
    ChannelSend -->|Email| EmailStatus["Status: sent / held_for_moderation / automatic_acknowledgement"]
    ChannelSend -->|GitHub Discussion| GHStatus["Status: published / published_and_read_back"]
    
    EmailStatus --> Response{Response Type?}
    GHStatus --> Response
    
    Response -->|None| Await["Await Substantive Response / No Duplicate Send"]
    Response -->|Human Reply| Substantive["Status: substantive_response_received / private_response_received"]
    Response -->|AI Restriction| OwnerOnly["Status: human_response_received_owner_only Halt Automated Drafts"]
    Response -->|Rejection| Declined["Status: declined_do_not_contact Terminate Contact"]
    
    style Draft fill:none,stroke:#333,stroke-width:2px
    style Response fill:none,stroke:#333,stroke-width:2px
```
Sources: `docs/outreach/research.md` [docs/outreach/research.md:1-821](), `docs/outreach/README.md` [docs/outreach/README.md:1-211]()

---

## Manual-Posting Tracking and Upstream Engagement (`manual-posting.md`)

`docs/outreach/manual-posting.md` [docs/outreach/manual-posting.md:1-230]() provides guidance on where the project owner can post personally, distinguishing between direct community forums and automated contact routes.

### Primary and Secondary Posting Channels

- **OpenRGB on Lemmy**: Recommended as the primary community posting target (`!OpenRGB@lemmy.today`) for presenting imported device records and gathering feedback [docs/outreach/manual-posting.md:5-10]().
- **Other Tracks**: Evaluates rules, matrix rooms, and discussion forums for OpenRTX, xpadneo, Bluepad32, Klipper, Gadgetbridge, AsteroidOS, OpenKinect, SoapySDR, Marlin, LineageOS, and coreboot [docs/outreach/manual-posting.md:16-26]().
- **Existing Open Threads**: Tracks active discussions (such as `fwupd` discussion `11346` and experimental quirk declarations) where follow-up responses should occur within the existing thread rather than creating new announcements [docs/outreach/manual-posting.md:32]().

Sources: `docs/outreach/manual-posting.md` [docs/outreach/manual-posting.md:1-230]()

---

## AI-Policy Compliance and Message Archiving (`messages/`)

All outgoing professional emails, GitHub issue comments, and discussion posts are archived chronologically under `docs/outreach/messages/` [docs/outreach/README.md:8](). 

### Message Anatomy and Policy Disclosures

Each archived message file (e.g., `docs/outreach/messages/2026-11-10/qcodes.md` [docs/outreach/messages/2026-11-10/qcodes.md:1-41]() or `docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md` [docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md:1-32]()) contains:
- YAML frontmatter or Markdown metadata headers recording publication timestamps, communication channels, public URLs, channel sources, and verification status.
- Explicit historical preservation notices clarifying that the file represents a historical artifact whose version statements and record counts must not be reused as current runtime facts.
- Mandatory AI-policy compliance statements (e.g., `"Written with AI assistance"` or `"Prepared with AI assistance"`), ensuring total transparency in automated assistance during drafting while reserving human review and sending responsibility.

Sources: `docs/outreach/messages/2026-11-10/qcodes.md` [docs/outreach/messages/2026-11-10/qcodes.md:1-41](), `docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md` [docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md:1-32]()

---

# Page: Message Archive and Upstream Contributions

# Message Archive and Upstream Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr-update.md](docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr-update.md)
- [docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr.md](docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr.md)
- [docs/outreach/messages/2026-11-04/atc-mithermometer-update.md](docs/outreach/messages/2026-11-04/atc-mithermometer-update.md)
- [docs/outreach/messages/2026-11-04/atc-mithermometer.md](docs/outreach/messages/2026-11-04/atc-mithermometer.md)
- [docs/outreach/messages/2026-11-04/bangle-js-2-links-pr.md](docs/outreach/messages/2026-11-04/bangle-js-2-links-pr.md)
- [docs/outreach/messages/2026-11-04/espruino.md](docs/outreach/messages/2026-11-04/espruino.md)
- [docs/outreach/messages/2026-11-04/fujihack-scope-pr.md](docs/outreach/messages/2026-11-04/fujihack-scope-pr.md)
- [docs/outreach/messages/2026-11-04/fujihack.md](docs/outreach/messages/2026-11-04/fujihack.md)
- [docs/outreach/messages/2026-11-04/fwupd-identifier-proposal.md](docs/outreach/messages/2026-11-04/fwupd-identifier-proposal.md)
- [docs/outreach/messages/2026-11-04/fwupd-index-followup.md](docs/outreach/messages/2026-11-04/fwupd-index-followup.md)
- [docs/outreach/messages/2026-11-04/fwupd-index-pr.md](docs/outreach/messages/2026-11-04/fwupd-index-pr.md)
- [docs/outreach/messages/2026-11-04/fwupd-quirks-followup.md](docs/outreach/messages/2026-11-04/fwupd-quirks-followup.md)
- [docs/outreach/messages/2026-11-04/hackrf.md](docs/outreach/messages/2026-11-04/hackrf.md)
- [docs/outreach/messages/2026-11-04/liquidctl-aleksa-hwmon-followup.md](docs/outreach/messages/2026-11-04/liquidctl-aleksa-hwmon-followup.md)
- [docs/outreach/messages/2026-11-04/liquidctl-shared-index-followup.md](docs/outreach/messages/2026-11-04/liquidctl-shared-index-followup.md)
- [docs/outreach/messages/2026-11-04/liquidctl-shared-index-pr.md](docs/outreach/messages/2026-11-04/liquidctl-shared-index-pr.md)
- [docs/outreach/messages/2026-11-04/liquidctl.md](docs/outreach/messages/2026-11-04/liquidctl.md)
- [docs/outreach/messages/2026-11-04/lywsd03mmc-firmware-issue.md](docs/outreach/messages/2026-11-04/lywsd03mmc-firmware-issue.md)
- [docs/outreach/messages/2026-11-04/opentabletdriver.md](docs/outreach/messages/2026-11-04/opentabletdriver.md)
- [docs/outreach/messages/2026-11-04/openwrt-installation-issue.md](docs/outreach/messages/2026-11-04/openwrt-installation-issue.md)
- [docs/outreach/messages/2026-11-04/openwrt.md](docs/outreach/messages/2026-11-04/openwrt.md)
- [docs/outreach/messages/2026-11-04/tympan.md](docs/outreach/messages/2026-11-04/tympan.md)
- [docs/outreach/messages/2026-11-04/z2m-firmware-prerequisite-pr.md](docs/outreach/messages/2026-11-04/z2m-firmware-prerequisite-pr.md)
- [docs/outreach/messages/2026-11-10/hwidx-reply.md](docs/outreach/messages/2026-11-10/hwidx-reply.md)
- [docs/outreach/messages/2026-11-10/pymeasure-reply.md](docs/outreach/messages/2026-11-10/pymeasure-reply.md)
- [docs/outreach/messages/2026-11-10/pymeasure-sample.md](docs/outreach/messages/2026-11-10/pymeasure-sample.md)
- [docs/outreach/messages/2026-11-10/rea-tutorial-draft.md](docs/outreach/messages/2026-11-10/rea-tutorial-draft.md)
- [docs/outreach/messages/2026-11-10/rea-tutorial-outline.md](docs/outreach/messages/2026-11-10/rea-tutorial-outline.md)
- [docs/outreach/messages/2026-11-10/theengs-decoder-reply.md](docs/outreach/messages/2026-11-10/theengs-decoder-reply.md)
- [docs/outreach/messages/2026-11-10/theengs-decoder-sample.md](docs/outreach/messages/2026-11-10/theengs-decoder-sample.md)
- [docs/outreach/messages/2026-11-10/usb-rea-reply.md](docs/outreach/messages/2026-11-10/usb-rea-reply.md)

</details>



## Purpose and Scope
This section details the message archive stored under `docs/outreach/messages/`, which preserves historical records of communication, draft pull requests, sample data packages, and coordination threads with external project maintainers. The archive tracks upstream engagement across various domains—including sensor drivers (`aquacomputer hwmon`, `liquidctl`), device decoders (`Theengs`), measurement instrumentation (`PyMeasure`), firmware ecosystems (`OpenWrt`, `QMK`, `Zigbee2MQTT`), and client tool integrations (`usb-rea`, `hwidx`). 

---

## 1. Archive Directory Structure and Temporal Layout

The message archive organizes all outreach artifacts chronologically by date in `YYYY-MM-DD` subdirectories under `docs/outreach/messages/`. Each Markdown file within these directories represents a distinct communication event, pull request proposal, review reply, or sample dataset shared with an external maintainer.

```mermaid
graph TD
    Root["docs/outreach/messages/"] --> Dir04["2026-11-04/"]
    Root --> Dir10["2026-11-10/"]
    
    Dir04 --> File01["aquacomputer-hwmon-pr.md"]
    Dir04 --> File02["aquacomputer-hwmon-pr-update.md"]
    Dir04 --> File03["liquidctl-aleksa-hwmon-followup.md"]
    Dir04 --> File04["z2m-firmware-prerequisite-pr.md"]
    
    Dir10 --> File11["theengs-decoder-sample.md"]
    Dir10 --> File12["pymeasure-sample.md"]
    Dir10 --> File13["usb-rea-reply.md"]
    Dir10 --> File14["rea-tutorial-draft.md"]

    subsch["Artifact Schema"]
    subsch --> meta["Metadata Headers: Published, Channel, Public URL, Verification"]
    subsch --> body["Body: Proposal details, sample tables, or discussion notes"]
```

Sources: [docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr.md:1-23](), [docs/outreach/messages/2026-11-10/theengs-decoder-sample.md:1-32]()

---

## 2. Representative Upstream PRs and Discussions

### Aquacomputer hwmon and Liquidctl Coordination
Engagements with the `liquidctl` ecosystem and community contributors (such as `aleksamagicka`) resulted in coordinated catalogue proposals. For instance, OpenDeviceDB draft pull request `#28` introduced 12 curated records covering the `aquacomputer_d5next` Linux hwmon driver overview rows and HID USB match entries [docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr.md:12-17]().

```mermaid
graph TD
    Sub["aleksamagicka/aquacomputer_d5next-hwmon"] -->|Source Suggestion| Liq["liquidctl/liquidctl #942"]
    Liq -->|Downstream Proposal| PR28["opendevicedb/opendevicedb PR #28"]
    PR28 -->|Catalogue Records| YAML["data/devices/aquacomputer/*.yaml"]
    PR28 -->|CI Validation| Val["npm run validate"]
```

Sources: [docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr.md:1-23](), [docs/outreach/messages/2026-11-04/aquacomputer-hwmon-pr-update.md:1-24](), [docs/outreach/messages/2026-11-04/liquidctl-aleksa-hwmon-followup.md:1-21]()

### Zigbee2MQTT Firmware Prerequisite Proposals
Draft pull request `#27` ("fix: retain custom Zigbee firmware prerequisites") addressed discrepancies where devices such as the Xiaomi LYWSD03MMC were listed without indicating that custom Zigbee firmware is required when used outside of standard Bluetooth boundaries [docs/outreach/messages/2026-11-04/z2m-firmware-prerequisite-pr.md:14-16](). The importer was updated to preserve custom firmware prerequisites across white-label definitions without inventing automated flashing procedures [docs/outreach/messages/2026-11-04/z2m-firmware-prerequisite-pr.md:16-18]().

Sources: [docs/outreach/messages/2026-11-04/z2m-firmware-prerequisite-pr.md:1-22]()

### Theengs Decoder Sampling
Outreach to Theengs Decoder involved sharing an eight-device sample extracted from device pages to verify classification boundaries, gateway-required properties, and grouped identifiers (e.g., `LYWSD03MMC`, `IBS-TH1`, `H5075`) [docs/outreach/messages/2026-11-10/theengs-decoder-sample.md:5-24](). The correspondence established clear distinctions between advertisement-decoded properties, OpenMQTTGateway-dependent controls, and client-side decryption requirements [docs/outreach/messages/2026-11-10/theengs-decoder-reply.md:11-19]().

Sources: [docs/outreach/messages/2026-11-10/theengs-decoder-sample.md:1-32](), [docs/outreach/messages/2026-11-10/theengs-decoder-reply.md:1-21]()

### PyMeasure Instrument Drivers
A sample of five PyMeasure v0.16.0 instruments (including the Keithley 2400 SourceMeter and HP 34401A multimeter) was compiled to verify how driver classes map to OpenDeviceDB records [docs/outreach/messages/2026-11-10/pymeasure-sample.md:11-21](). Records link to pinned driver versions and documentation while explicitly stating that repository tests indicate driver availability rather than direct hardware verification by OpenDeviceDB [docs/outreach/messages/2026-11-10/pymeasure-sample.md:23-24]().

Sources: [docs/outreach/messages/2026-11-10/pymeasure-sample.md:1-31](), [docs/outreach/messages/2026-11-10/pymeasure-reply.md:1-21]()

### Client Integrations: usb-rea and hwidx
Discussions with `usb-rea` maintainers aligned static API consumption patterns (querying `/api/index.json` by USB VID:PID) with offline caching and multi-match handling [docs/outreach/messages/2026-11-10/usb-rea-reply.md:11-18](). Similarly, discussions with the Hardware Index (`hwidx`) established pointer-only integration strategies that route through stable board identifiers and maintain license compliance before metadata imports [docs/outreach/messages/2026-11-10/hwidx-reply.md:13-24]().

Sources: [docs/outreach/messages/2026-11-10/usb-rea-reply.md:1-22](), [docs/outreach/messages/2026-11-10/hwidx-reply.md:1-25]()

### Investigation Tutorials and REA Workflows
Tutorial drafts such as `docs/tutorials/rea-device-investigation.md` were shared in discussion threads with `rea` project contributors, structuring device inquiries around a five-step process: lookup, question selection, template planning, investigation, and scoped contribution [docs/outreach/messages/2026-11-10/rea-tutorial-draft.md:11-15](), [docs/outreach/messages/2026-11-10/rea-tutorial-outline.md:11-18]().

Sources: [docs/outreach/messages/2026-11-10/rea-tutorial-draft.md:1-17](), [docs/outreach/messages/2026-11-10/rea-tutorial-outline.md:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [SPEC.md](SPEC.md)
- [compositions/ultrasound/convex-replay/composition.json](compositions/ultrasound/convex-replay/composition.json)
- [data/devices/bmv/ul10-5e.yaml](data/devices/bmv/ul10-5e.yaml)
- [docs/outreach/README.md](docs/outreach/README.md)
- [docs/outreach/log.json](docs/outreach/log.json)
- [docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md](docs/outreach/messages/2026-11-04/awesome-embedded-iot-security-fkie-pr.md)
- [docs/outreach/messages/2026-11-04/flashrom-developers.md](docs/outreach/messages/2026-11-04/flashrom-developers.md)
- [docs/outreach/messages/2026-11-04/qmk.md](docs/outreach/messages/2026-11-04/qmk.md)
- [docs/outreach/messages/2026-11-10/opentabletdriver-import.md](docs/outreach/messages/2026-11-10/opentabletdriver-import.md)
- [docs/outreach/messages/2026-11-10/qcodes.md](docs/outreach/messages/2026-11-10/qcodes.md)
- [docs/outreach/research.md](docs/outreach/research.md)
- [news/2026-11-10-mice-tablets-razer.md](news/2026-11-10-mice-tablets-razer.md)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/browser.ts](packages/core/src/browser.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/test/core.test.ts](packages/core/test/core.test.ts)
- [packages/mcp/server.json](packages/mcp/server.json)
- [schema/device.schema.json](schema/device.schema.json)
- [scripts/build-open-image-wasm.ts](scripts/build-open-image-wasm.ts)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for codebase-specific terms, architectural primitives, protocol envelopes, and status semantics used across OpenDeviceDB. Each entry cites the underlying implementation files, schema definitions, or composition manifests where the term is defined and enforced.

---

## 1. Core Device Data Model & Lifecycle

### DeviceRecord
The canonical representation of a device schema instance. Defined normatively in `schema/device.schema.json` and parsed/managed in `packages/core/src/browser.ts` and `packages/core/src/index.ts`. A `DeviceRecord` contains metadata (`id`, `vendor`, `model`, `aliases`, `category`), hardware identifiers (`identifiers`), open-source implementation references (`projects`), status flags (`status`), installation pathways (`install`), and developer claims (`claims`).

- Sources: `schema/device.schema.json`, `packages/core/src/index.ts` [schema/device.schema.json:1-120](), `packages/core/src/browser.ts` [packages/core/src/browser.ts:1-100]()

### InstallRoute
An explicit installation method and guide defined within a `DeviceRecord` or imported snapshot (`install[]`). It details how to flash or load open firmware onto a device, including the method type, difficulty level, risk warnings, and a link to the official guide.

- Sources: `schema/device.schema.json`, `SPEC.md` [SPEC.md:48-64]()

### Status Values
The progression lifecycle of device protocol reverse-engineering and support, ordered by completeness in `packages/core/src/browser.ts`:
- `unknown`: Listed device with no public protocol information [SPEC.md:65-72]().
- `in-progress`: Active developer claims exist, but no usable protocol result is published [SPEC.md:65-72]().
- `partial-protocol`: Portions of the protocol (e.g., telemetry, data readout) are documented [SPEC.md:65-72]().
- `controllable`: The hardware can be fully operated via open code over stock firmware [SPEC.md:65-72]().
- `open-firmware`: A complete drop-in free replacement firmware is available [SPEC.md:65-72]().

- Sources: `schema/device.schema.json`, `packages/core/src/browser.ts` [packages/core/src/browser.ts:1-50](), `SPEC.md` [SPEC.md:65-72]()

### Claim
A structured developer reservation entry (`claims[]`) within a `DeviceRecord` stating who is working on a device, their contact info, scope of work, start date, and expiration timestamp. Claims prevent duplicate reverse-engineering efforts across agents and humans.

- Sources: `schema/device.schema.json`, `SPEC.md` [SPEC.md:37-43]()

### wanted.json / Wanted Requests
Open device requests submitted via GitHub issue templates (`.github/ISSUE_TEMPLATE/wanted.yml`) and aggregated into `/api/wanted.json` by core utilities (`packages/core`). Requests accumulate interest via author creation and issue reactions (`+1` votes), driving triage scripts and visibility on the `/wanted/` website page.

- Sources: `SPEC.md` [SPEC.md:95-119](), `packages/core/src/index.ts` [packages/core/src/index.ts:1-161]()

```mermaid
graph TD
    A[""CuratedYAML:data/devices"""] -->|"parseRecordYaml"| B[""CodeEntity:DeviceRecord"""]
    C[""ImportedJSON:data/imported"""] -->|"loadSnapshots"| D[""CodeEntity:Snapshot"""]
    B -->|"mergeRecords"| E[""CodeEntity:loadAll"""]
    D -->|"mergeRecords"| E
    E -->|"lookup"| F[""CodeEntity:LookupQuery"""]
```
*Sources: `packages/core/src/index.ts` [packages/core/src/index.ts:1-161]*, `schema/device.schema.json` [schema/device.schema.json:1-120]*

---

## 2. Importers, Sources & Aggregation

### Source / SOURCES
An external upstream database or hardware compatibility list (HCL) registry (e.g., OpenWrt ToH, Zigbee2MQTT, libgphoto2) integrated via modules in `packages/importers`. Each importer fetches, parses, and normalizes upstream records into unified `DeviceRecord` snapshots stored under `data/imported/<source>.json`.

- Sources: `packages/importers`, `SPEC.md` [SPEC.md:32-36]()

### Provenance
Metadata tracking the origin of a device record or interface (`provenance`), including contributing upstream sources (`sources[]`), whether AI assistance was utilized (`ai_assisted`), and specific tools involved (`tools[]`).

- Sources: `schema/device.schema.json`, `packages/core/src/browser.ts` [packages/core/src/browser.ts:1-80]()

### Table of Hardware (ToH)
Upstream compatibility catalogs (such as OpenWrt's ToH) cataloging supported router models, chipsets, and flash layouts, aggregated by `packages/importers`.

- Sources: `README.md` [README.md:21-28](), `SPEC.md` [SPEC.md:8-10]()

### Freedom Filters
Website and core filtering logic allowing users to isolate devices requiring zero vendor cloud services or identifying non-free binary blobs (e.g., proprietary Wi-Fi firmware or baseband drivers).

- Sources: `README.md` [README.md:17-18](), `site/`

---

## 3. Ultrasound & Signal Processing Terminology

### SRI (Speckle Reduction Imaging)
An image processing filtering stage mapped statically in ultrasound probe decoders (e.g., BMV UL10-5E) operating across UNORM8/SNORM8/SIGNED_INT8 intermediates and temporal state buffers.

- Sources: `data/devices/bmv/ul10-5e.yaml` [data/devices/bmv/ul10-5e.yaml:65-76]()

### DTGC (Digital Time Gain Compensation)
Gain adjustment stage applied across depth samples in ultrasound capture pipelines, offsetting signal attenuation over distance.

- Sources: `data/devices/bmv/ul10-5e.yaml` [data/devices/bmv/ul10-5e.yaml:65-83]()

### K0–K4 Envelopes
The sequential computational pipeline stages implemented in Rust component decoders for raw ultrasound frame processing:
- `K0`: Raw input framing and header validation [data/devices/bmv/ul10-5e.yaml:69-72]()
- `K1`: FIR filtering and signed sample lane separation [data/devices/bmv/ul10-5e.yaml:70-74]()
- `K2`: Hypot/envelope detection [data/devices/bmv/ul10-5e.yaml:70-74]()
- `K3`: Reduction, logarithmic compression, and DTGC application [data/devices/bmv/ul10-5e.yaml:80-84]()
- `K4`: Quantization, reformatting, and clamp-to-edge raster generation [data/devices/bmv/ul10-5e.yaml:80-85]()

- Sources: `data/devices/bmv/ul10-5e.yaml` [data/devices/bmv/ul10-5e.yaml:69-85]()

### 19OUT Payloads
Vendor-specific command and data framing structures exchanged over USB bulk endpoints (e.g., BMV UL10-5E command sequences).

- Sources: `data/devices/bmv/ul10-5e.yaml` [data/devices/bmv/ul10-5e.yaml:23-38]()

### gulaman-phantom
An experimental Rust-based diagnostic trial utility used for parsing RAM reception captures and validating strict complete line frames without live hardware attachment.

- Sources: `data/devices/bmv/ul10-5e.yaml` [data/devices/bmv/ul10-5e.yaml:12-15](), `.gitignore` [.gitignore:12-14]()

---

## 4. Compositions, Components & WASM Builds

### odb-composition/1
The JSON manifest format for composable applications linking independent WASM components into reactive data-flow graphs (e.g., connecting raw file sources to decoders and frame viewers).

- Sources: `compositions/ultrasound/convex-replay/composition.json` [compositions/ultrasound/convex-replay/composition.json:1-10]()

### odb-source-lock/1 / Component Lock
Integrity lock array (`lock[]`) within composition manifests containing SHA-256 hashes of component manifests and compiled WASM binary artifacts (`artifact_sha256`) to ensure bit-reproducible execution.

- Sources: `compositions/ultrasound/convex-replay/composition.json` [compositions/ultrasound/convex-replay/composition.json:50-68]()

### wasm32-wasip1
The WebAssembly system interface target architecture used for compiling Rust component crates into sandboxed, platform-agnostic binary modules.

- Sources: `.github/workflows/ci.yml` [.github/workflows/ci.yml:30-34]()

### reproducible-rustc
Build script and verification harness ensuring that Rust compiler outputs for WASM components maintain deterministic identity normalization across builds.

- Sources: `.github/workflows/ci.yml` [.github/workflows/ci.yml:33-37]()

```mermaid
graph TD
    A[""NaturalLanguage:CompositionManifest"""] -->|"odb-composition/1"| B[""CodeEntity:Composition"""]
    B -->|"LockVerification"| C[""CodeEntity:ComponentLockEntry"""]
    D[""NaturalLanguage:WasmTarget"""] -->|"wasm32-wasip1"| E[""CodeEntity:reproducible-rustc"""]
```
*Sources: `compositions/ultrasound/convex-replay/composition.json` [compositions/ultrasound/convex-replay/composition.json:1-69]*, `.github/workflows/ci.yml` [.github/workflows/ci.yml:23-52]*

---

## 5. MCP Protocol & Agent Tools

### MCP Tool Names
Exposed Model Context Protocol functions enabling AI agents to query the OpenDeviceDB repository programmatically:
- `search_devices`: Ranked matching by vendor, model, aliases, or identifiers [SPEC.md:124-124]().
- `lookup_device`: Exact single-match lookup returning full records and live claims [SPEC.md:125-125]().
- `search_components`: Query composable application components.
- `resolve_composition`: Validate and resolve WASM component dependency graphs.

- Sources: `packages/mcp`, `SPEC.md` [SPEC.md:120-125]()

---

## 6. Outreach, Journal & Indexing

### Receive Journal
The persistent outreach ledger (`docs/outreach/log.json` and `docs/outreach/README.md`) tracking professional communications, community introductions, upstream discussions, and collaboration research.

- Sources: `docs/outreach/log.json` [docs/outreach/log.json:1-21](), `docs/outreach/README.md` [README.md:1-10]()

### Outreach Status Semantics
Precise definitions governing contact states recorded in `log.json`:
- `sent`: Outgoing email observed; delivery and human interest unestablished [docs/outreach/log.json:7-9]().
- `sent_and_read_back`: Outgoing message stored and verified against recipient records [docs/outreach/log.json:7-11]().
- `published`: Public GitHub permalink observed [docs/outreach/log.json:10-11]().
- `held_for_moderation`: Mailing-list moderation hold confirmed [docs/outreach/log.json:12-14]().
- `substantive_response_received`: Concrete human reply observed [docs/outreach/log.json:16-17]().

- Sources: `docs/outreach/log.json` [docs/outreach/log.json:7-20]()

### fwupd Declaration Index
An experimental research index (`docs/fwupd-index.md` and `data/research/fwupd-index.json`) tracking plugin identifiers and upstream firmware declaration metadata, maintained separately from the core device catalogue.

- Sources: `README.md` [README.md:44-47](), `docs/fwupd-index.md`