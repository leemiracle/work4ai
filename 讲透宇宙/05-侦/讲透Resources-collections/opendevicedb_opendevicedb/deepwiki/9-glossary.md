<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 9 Glossary · fetched 2026-11-16 -->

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