<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 8 Bundle Management · fetched 2026-11-19 -->

# Bundle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bundle/bundle.go](bundle/bundle.go)
- [bundle/bundle_test.go](bundle/bundle_test.go)
- [bundle/store.go](bundle/store.go)
- [bundle/store_test.go](bundle/store_test.go)
- [download/download.go](download/download.go)
- [loader/errors.go](loader/errors.go)
- [loader/loader.go](loader/loader.go)
- [loader/loader_test.go](loader/loader_test.go)
- [plugins/bundle/config.go](plugins/bundle/config.go)
- [plugins/bundle/plugin.go](plugins/bundle/plugin.go)
- [plugins/bundle/status.go](plugins/bundle/status.go)
- [storage/disk/disk.go](storage/disk/disk.go)
- [storage/errors.go](storage/errors.go)
- [storage/inmem/inmem.go](storage/inmem/inmem.go)
- [storage/interface.go](storage/interface.go)
- [storage/storage.go](storage/storage.go)

</details>



This page provides an overview of OPA's bundle system: what bundles are, how they are structured, how they are loaded from disk or downloaded from remote sources, and how they are managed at runtime by the bundle plugin. For deeper treatment of each area, see the child pages:

- [Bundle Structure](#8.1) — internal format, manifest, file types
- [Bundle Loading](#8.2) — reading bundles from disk or tarball
- [Bundle Distribution](#8.3) — HTTP and OCI download, activation, merging
- [Bundle Verification](#8.4) — signing, signature checking, key configuration

For the runtime plugin that manages bundle lifecycle, see [Bundle Plugin](#7.4). For the discovery plugin which itself uses bundles to deliver OPA configuration, see [Discovery Plugin](#7.5).

---

## What Is a Bundle?

A **bundle** is a packaged artifact containing Rego policy files, structured data files, optional WebAssembly modules, and a manifest. OPA instances can consume bundles either at startup (from local paths) or continuously from remote HTTP or OCI endpoints. The bundle mechanism is the primary way to distribute policy and data to OPA at scale.

Bundles come in two types:

| Type | Constant | Description |
|------|----------|-------------|
| Snapshot | `SnapshotBundleType` | Full replacement of a policy/data scope |
| Delta | `DeltaBundleType` | Incremental patch applied on top of existing state |

These constants are declared in [bundle/bundle.go:24-25]().

---

## Key Packages

| Package | Path | Role |
|---------|------|------|
| `bundle` | `bundle/bundle.go` | Core types: `Bundle`, `Manifest`, `Reader`, `Writer` |
| `loader` | `loader/loader.go` | High-level file loading: `FileLoader`, `AsBundle`, `AllRegos` |
| `plugins/bundle` | `plugins/bundle/plugin.go` | Runtime bundle `Plugin`, `Loader` interface |
| `plugins/bundle` (config) | `plugins/bundle/config.go` | `Config`, `Source`, `ConfigBuilder` |
| `download` | `download/download.go` | `Downloader`, `Update` type |

All of these packages in the root module are thin shims that delegate to their counterparts under `v1/` (e.g., `github.com/open-policy-agent/opa/v1/bundle`), applying the `DefaultRegoVersion` where needed [bundle/bundle.go:80-86](), [loader/loader.go:41]().

---

## System Architecture

**Bundle system component relationships:**

```mermaid
graph TD
    A["Remote HTTP / OCI Endpoint"] -->|"HTTP poll/trigger"| B["download.Downloader"]
    C["Local Filesystem"] -->|"path"| D["bundle.DirectoryLoader\n/ NewTarballLoaderWithBaseURL"]
    B -->|"download.Update"| E["plugins/bundle.Plugin"]
    D -->|"bundle.DirectoryLoader"| F["bundle.NewCustomReader"]
    F -->|"bundle.Bundle"| E
    E -->|"Activate()"| G["storage.Store"]
    E -->|"report status"| H["plugins.Manager"]
    I["loader.FileLoader"] -->|"AsBundle()"| F
    J["bundle.NewWriter"] -->|"NewWriter()"| K["io.Writer"]
```

Sources: [bundle/bundle.go:76-100](), [plugins/bundle/plugin.go:17-31](), [download/download.go:16-27](), [loader/loader.go:95-102](), [bundle/store.go:90-92]()

---

## Core Types

**Mapping of named concepts to code entities:**

```mermaid
graph LR
    subgraph "bundle package"
        B["Bundle struct"]
        M["Manifest struct"]
        R["Reader struct"]
        W["Writer struct"]
        MF["ModuleFile struct"]
        WF["WasmModuleFile struct"]
        PF["PlanModuleFile struct"]
        SC["SignaturesConfig struct"]
        DS["DecodedSignature struct"]
        FI["FileInfo struct"]
    end

    subgraph "plugins/bundle package"
        PL["Plugin struct"]
        CFG["Config struct"]
        SRC["Source struct"]
        CB["ConfigBuilder struct"]
        LDR["Loader interface"]
    end

    subgraph "download package"
        DW["Downloader struct"]
        UP["Update struct"]
    end

    B --> M
    B --> MF
    B --> WF
    B --> PF
    B --> SC
    R -->|"produces"| B
    W -->|"serializes"| B
    PL -->|"configured by"| CFG
    CFG -->|"contains"| SRC
    PL -->|"uses"| LDR
    DW -->|"emits"| UP
    UP -->|"carries"| B
```

Sources: [bundle/bundle.go:28-77](), [plugins/bundle/plugin.go:13-26](), [plugins/bundle/config.go:33-43](), [download/download.go:16-22]()

---

## Bundle Contents

A bundle archive (typically a `.tar.gz`) may contain the following recognized file types:

| File Extension / Name | Constant | Content |
|-----------------------|----------|---------|
| `.rego` | `RegoExt` | Rego policy source files |
| `/policy.wasm` | `WasmFile` | Compiled WebAssembly module |
| `/plan.json` | `PlanFile` | Compiled plan (IR) |
| `/.manifest` | `ManifestExt` | Metadata: revision, roots, rego version |
| `/signatures.json` | `SignaturesFile` | JWTs covering file digests |

All constants are declared in [bundle/bundle.go:16-26]().

The `Manifest` type records metadata such as the bundle revision and owned roots [bundle/bundle.go:55-57](). The `DefaultSizeLimitBytes` constant caps individual file sizes during reading [bundle/bundle.go:23]().

---

## Loading and Activating Bundles

### Bundle Loading
The `loader` package provides high-level entry points for assembling bundles from various sources [loader/loader.go:5-16]():
- `FileLoader.AsBundle(path)` — loads a path as a bundle (tarball or directory) [loader/loader.go:100-102]().
- `AllRegos(paths)` — loads only `.rego` files into a `Result` [loader/loader.go:106-110]().
- `GetBundleDirectoryLoader(path)` — returns a loader for files in a directory [loader/loader.go:45-47]().

A `Reader` is used to finalize the loading process:
- `NewCustomReader(loader)` — preferred; uses a `DirectoryLoader` implementation [bundle/bundle.go:85-87]().

### Bundle Activation
Once loaded, a bundle is "activated" into the OPA storage layer using the `bundle.Activate` function [bundle/store.go:90-92](). This process:
1. Loads policies and data into the `storage.Store`.
2. Records the manifest in storage at `BundlesBasePath` [bundle/store.go:16-17]().
3. Compiles the policies using the provided `ast.Compiler`.

---

## Writing and Merging Bundles

### Writing
`NewWriter(w io.Writer)` returns a `Writer` that serializes a `Bundle` to a gzipped tar stream [bundle/bundle.go:98-100]().

### Merging
When OPA receives multiple bundle sources, it can merge them into a single result:
- `Merge(bundles []*Bundle)` — Merges bundles using `DefaultRegoVersion` [bundle/bundle.go:106-108]().
- `MergeWithRegoVersion(bundles, regoVersion, usePath)` — Merges and sets per-file rego version annotations in the result manifest [bundle/bundle.go:118-124]().

Conflict detection for merging relies on root path analysis:
- `RootPathsOverlap(pathA, pathB string) bool` [bundle/bundle.go:127-129]().
- `RootPathsContain(roots []string, path string) bool` [bundle/bundle.go:132-134]().

---

## Runtime Distribution via Plugin

The `plugins/bundle` package houses the runtime bundle management plugin [plugins/bundle/plugin.go:18-19]().

**Bundle plugin activation flow:**

```mermaid
sequenceDiagram
    participant "plugins/bundle.Plugin" as P
    participant "download.Downloader" as D
    participant "bundle.Bundle" as B
    participant "storage.Store" as S

    P->>D: "Start() — begin polling"
    D-->>P: "Update{Bundle: b}"
    P->>P: "Verify signatures (if configured)"
    P->>S: "Activate(ActivateOpts{Bundles: b})"
    S-->>P: "Success"
    loop "Polling Interval"
        D-->>P: "Next Update"
    end
```

Sources: [plugins/bundle/plugin.go:17-31](), [download/download.go:16-27](), [bundle/store.go:90-92]()

### Plugin Configuration
The `Config` type ([plugins/bundle/config.go:40]()) maps bundle names to `Source` objects. Each `Source` ([plugins/bundle/config.go:43]()) defines where and how to download bundles from remote services.

Configuration is parsed via:
- `ParseBundlesConfig(config, services)` — Parse the modern `bundles:` config map [plugins/bundle/config.go:23-25]().
- `NewConfigBuilder()` — Fluent builder for constructing `Config` [plugins/bundle/config.go:28-30]().

---

## Download Mechanism

The `download` package provides the low-level HTTP polling mechanism.

`New(config Config, client rest.Client, path string)` creates a `Downloader` [download/download.go:25-27](). The downloader:
1. Issues HTTP GET requests against the configured `path`.
2. Emits `Update` values containing either a `*Bundle` or an `Error` [download/download.go:16-22]().
3. Respects cache headers (like ETags) to minimize bandwidth.

---

## Rego Version Handling

Every bundle reader applies a `RegoVersion` so that `.rego` files are parsed with the correct language rules. `NewReader` and `NewCustomReader` in [bundle/bundle.go:79-87]() apply `ast.DefaultRegoVersion`. 

When loading via the `loader` package, `NewFileLoader()` also defaults to `ast.DefaultRegoVersion` [loader/loader.go:39-41](). If specific versions are required for individual files, they can be specified in the `.manifest` or via `RegoWithOpts` [loader/loader.go:118-124]().

---

