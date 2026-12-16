<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 4 Composable Applications: Components and Compositions · fetched 2026-11-16 -->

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

