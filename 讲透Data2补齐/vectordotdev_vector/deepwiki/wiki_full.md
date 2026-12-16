# Page: Vector Overview

# Vector Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [README.md](README.md)
- [config/examples/stdio.yaml](config/examples/stdio.yaml)
- [lib/codecs/Cargo.toml](lib/codecs/Cargo.toml)
- [lib/docs-renderer/Cargo.toml](lib/docs-renderer/Cargo.toml)
- [lib/file-source/Cargo.toml](lib/file-source/Cargo.toml)
- [lib/k8s-e2e-tests/Cargo.toml](lib/k8s-e2e-tests/Cargo.toml)
- [lib/k8s-test-framework/Cargo.toml](lib/k8s-test-framework/Cargo.toml)
- [lib/loki-logproto/Cargo.toml](lib/loki-logproto/Cargo.toml)
- [lib/opentelemetry-proto/Cargo.toml](lib/opentelemetry-proto/Cargo.toml)
- [lib/prometheus-parser/Cargo.toml](lib/prometheus-parser/Cargo.toml)
- [lib/vector-api-client/Cargo.toml](lib/vector-api-client/Cargo.toml)
- [lib/vector-buffers/Cargo.toml](lib/vector-buffers/Cargo.toml)
- [lib/vector-common/Cargo.toml](lib/vector-common/Cargo.toml)
- [lib/vector-config-common/Cargo.toml](lib/vector-config-common/Cargo.toml)
- [lib/vector-config-macros/Cargo.toml](lib/vector-config-macros/Cargo.toml)
- [lib/vector-config/Cargo.toml](lib/vector-config/Cargo.toml)
- [lib/vector-core/Cargo.toml](lib/vector-core/Cargo.toml)
- [lib/vector-lookup/Cargo.toml](lib/vector-lookup/Cargo.toml)
- [lib/vector-stream/Cargo.toml](lib/vector-stream/Cargo.toml)
- [lib/vector-tap/Cargo.toml](lib/vector-tap/Cargo.toml)
- [vdev/Cargo.toml](vdev/Cargo.toml)
- [website/content/en/docs/administration/monitoring.md](website/content/en/docs/administration/monitoring.md)
- [website/content/en/docs/reference/api.md](website/content/en/docs/reference/api.md)
- [website/content/en/docs/setup/installation/_index.md](website/content/en/docs/setup/installation/_index.md)
- [website/content/en/docs/setup/installation/manual/vector-installer.md](website/content/en/docs/setup/installation/manual/vector-installer.md)
- [website/content/en/docs/setup/quickstart.md](website/content/en/docs/setup/quickstart.md)
- [website/content/en/guides/developer/debugging.md](website/content/en/guides/developer/debugging.md)
- [website/content/en/guides/getting-started/getting-started.md](website/content/en/guides/getting-started/getting-started.md)
- [website/content/en/highlights/2020-07-09-add-musl-and-glibc-support-to-install-sh.md](website/content/en/highlights/2020-07-09-add-musl-and-glibc-support-to-install-sh.md)
- [website/cue/reference/administration/example_docker_install_commands.cue](website/cue/reference/administration/example_docker_install_commands.cue)
- [website/cue/reference/administration/install_commands.cue](website/cue/reference/administration/install_commands.cue)
- [website/cue/reference/administration/interfaces/vector_installer.cue](website/cue/reference/administration/interfaces/vector_installer.cue)
- [website/layouts/index.redirects](website/layouts/index.redirects)
- [website/layouts/shortcodes/docker-example-install-scripts.html](website/layouts/shortcodes/docker-example-install-scripts.html)

</details>



## Purpose and Scope

Vector is a tool for building observability pipelines. This page introduces its high-level purpose and codebase organization; it does not document runtime behavior or individual component implementations in depth. The root package describes Vector as a tool for building observability pipelines, and the repository is organized as a Cargo workspace with the `vector` application and supporting crates. [Cargo.toml:1-11]()

For details, see [Workspace Structure](#1.1), [Core Libraries](#1.2), and [Component Architecture](#1.3).

Sources: [Cargo.toml:1-11]()

---

## What is Vector

Vector is the root Rust package and executable named `vector`. Its stated purpose is to build observability pipelines. The workspace includes libraries for shared infrastructure, buffering, configuration, codecs, and file-source support; these crates provide building blocks around the main package. [Cargo.toml:1-11]()[Cargo.toml:100-143]()

At a high level, Vector’s pipeline role is to collect observability data, transform it, and route it to destinations. The repository overview here stays at that level: details about the workspace, libraries, and component types belong on the linked child pages.

Sources: [Cargo.toml:1-11]()[Cargo.toml:100-143]()

---

## Cargo Workspace Structure

The root `Cargo.toml` declares a Cargo workspace containing the `vector` package and a set of crates under `lib/`, as well as `vdev` and test-support packages. The visible workspace members include `vector-core`, `vector-buffers`, `vector-config`, `vector-common`, and `codecs`. [Cargo.toml:100-143]()

The workspace is the codebase’s organizing boundary: crates can be developed together while separating shared functionality and specialized packages. For a complete explanation of workspace membership and internal organization, see [Workspace Structure](#1.1).

### Workspace Members Overview

**Diagram: Workspace names mapped to Cargo package entities**

```mermaid
graph LR
    Root["root Cargo.toml"] --> App["vector"]
    Root --> Core["lib/vector-core"]
    Root --> Buffers["lib/vector-buffers"]
    Root --> Config["lib/vector-config"]
    Root --> Common["lib/vector-common"]
    Root --> Codecs["lib/codecs"]
    Root --> Vdev["vdev"]
```

Sources: [Cargo.toml:100-143]()

### Key Workspace Crates

| Package or crate | Location | High-level role evidenced by the workspace manifests |
|---|---|---|
| `vector` | Repository root | Application package and executable. [Cargo.toml:1-11]() |
| `vector-core` | `lib/vector-core` | Core library; depends on `vector-buffers`, `vector-common`, and configuration crates. [lib/vector-core/Cargo.toml:1-7]()[lib/vector-core/Cargo.toml:59-63]() |
| `vector-buffers` | `lib/vector-buffers` | Buffer library used as a dependency by `vector-core`. [lib/vector-buffers/Cargo.toml:1-6]()[lib/vector-core/Cargo.toml:59-60]() |
| `vector-config` | `lib/vector-config` | Configuration library used by `vector-core` and `vector-buffers`. [lib/vector-config/Cargo.toml:1-10]()[lib/vector-core/Cargo.toml:61-62]()[lib/vector-buffers/Cargo.toml:32-33]() |
| `vector-common` | `lib/vector-common` | Shared library used by `vector-core`, `vector-buffers`, and `codecs`. [lib/vector-common/Cargo.toml:1-10]()[lib/vector-core/Cargo.toml:60-62]()[lib/vector-buffers/Cargo.toml:32-33]()[lib/codecs/Cargo.toml:56-60]() |
| `codecs` | `lib/codecs` | Codec package with optional Arrow, Parquet, OpenTelemetry, and syslog features. [lib/codecs/Cargo.toml:1-9]()[lib/codecs/Cargo.toml:84-91]() |
| `vdev` | `vdev` | Development and CI utility CLI package. [vdev/Cargo.toml:1-11]() |

Sources: [Cargo.toml:1-11]()[lib/vector-core/Cargo.toml:1-7]()[lib/vector-core/Cargo.toml:59-63]()[lib/vector-buffers/Cargo.toml:1-6]()[lib/vector-config/Cargo.toml:1-10]()[lib/vector-common/Cargo.toml:1-10]()[lib/codecs/Cargo.toml:1-9]()[lib/codecs/Cargo.toml:84-91]()[vdev/Cargo.toml:1-11]()

---

## Component-Based Architecture

Vector’s observability-pipeline purpose is to collect, transform, and route data. This parent page presents those as the high-level pipeline stages; implementation details about sources, transforms, sinks, feature flags, and component specifications are covered in [Component Architecture](#1.3). [Cargo.toml:1-11]()

The workspace manifests show related infrastructure packages, including `vector-core`, `vector-buffers`, `vector-config`, `codecs`, and `file-source`. They establish the crate relationships but do not, by themselves, describe the full runtime flow between individual components. [Cargo.toml:100-143]()

### Pipeline Concepts and Code Entities

**Diagram: Pipeline concepts mapped to workspace entities**

```mermaid
graph LR
    Collect["Collect observability data"] --> Sources["source components"]
    Sources --> Process["Transform data"]
    Process --> Transforms["transform components"]
    Transforms --> Route["Route data"]
    Route --> Sinks["sink components"]
    Core["vector-core"] --- Sources
    Core --- Transforms
    Core --- Sinks
    Buffers["vector-buffers"] --- Core
    Config["vector-config"] --- Core
    Codecs["codecs"] --- Sources
    Codecs --- Sinks
```

Sources: [Cargo.toml:1-11]()[Cargo.toml:100-143]()[lib/vector-core/Cargo.toml:59-63]()[lib/codecs/Cargo.toml:56-60]()

### Workspace Dependencies as Architectural Links

**Diagram: Named packages and declared dependency edges**

```mermaid
graph LR
    App["vector"] --> Core["vector-core"]
    Core --> Buffers["vector-buffers"]
    Core --> Common["vector-common"]
    Core --> Config["vector-config"]
    Buffers --> Config
    Buffers --> Common
    Codecs["codecs"] --> Core
    Codecs --> Common
    FileSource["file-source"] --> Common
    FileSource --> FileSourceCommon["file-source-common"]
```

This diagram shows dependency relationships declared in the provided manifests, not a complete runtime data-flow graph. [lib/vector-core/Cargo.toml:59-63]()[lib/vector-buffers/Cargo.toml:32-33]()[lib/codecs/Cargo.toml:56-60]()[lib/file-source/Cargo.toml:21-23]()

Sources: [lib/vector-core/Cargo.toml:59-63]()[lib/vector-buffers/Cargo.toml:32-33]()[lib/codecs/Cargo.toml:56-60]()[lib/file-source/Cargo.toml:21-23]()

---

## Core Libraries

The manifests identify several foundational crates and their declared dependencies. For example, `vector-core` depends on `vector-buffers`, `vector-common`, and configuration crates; `vector-buffers` also depends on `vector-config` and `vector-common`. `codecs` and `file-source` use `vector-common` as well. [lib/vector-core/Cargo.toml:59-63]()[lib/vector-buffers/Cargo.toml:32-33]()[lib/codecs/Cargo.toml:56-60]()[lib/file-source/Cargo.toml:21-23]()

These dependencies illustrate how shared libraries connect specialized packages to common infrastructure. See [Core Libraries](#1.2) for details on the responsibilities and organization of the foundational crates.

Sources: [lib/vector-core/Cargo.toml:59-63]()[lib/vector-buffers/Cargo.toml:32-33]()[lib/codecs/Cargo.toml:56-60]()[lib/file-source/Cargo.toml:21-23]()

---

## Development Infrastructure

The workspace includes `vdev`, whose package description identifies it as a CLI for Vector development and CI workflows. The root package also declares integration and end-to-end test targets, while `lib/k8s-e2e-tests` defines feature-gated Kubernetes test targets. [vdev/Cargo.toml:1-11]()[Cargo.toml:32-43]()[lib/k8s-e2e-tests/Cargo.toml:26-43]()

These entries establish that development tooling and tests live alongside the application and libraries in the workspace. They are noted here only as part of the repository overview; development workflow details are outside this page’s scope.

Sources: [vdev/Cargo.toml:1-11]()[Cargo.toml:32-43]()[lib/k8s-e2e-tests/Cargo.toml:26-43]()

---

For deeper information, continue to the child pages:

- [Workspace Structure](#1.1)
- [Core Libraries](#1.2)
- [Component Architecture](#1.3)

---

# Page: Workspace Structure

# Workspace Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [lib/codecs/Cargo.toml](lib/codecs/Cargo.toml)
- [lib/docs-renderer/Cargo.toml](lib/docs-renderer/Cargo.toml)
- [lib/file-source/Cargo.toml](lib/file-source/Cargo.toml)
- [lib/k8s-e2e-tests/Cargo.toml](lib/k8s-e2e-tests/Cargo.toml)
- [lib/k8s-test-framework/Cargo.toml](lib/k8s-test-framework/Cargo.toml)
- [lib/loki-logproto/Cargo.toml](lib/loki-logproto/Cargo.toml)
- [lib/opentelemetry-proto/Cargo.toml](lib/opentelemetry-proto/Cargo.toml)
- [lib/prometheus-parser/Cargo.toml](lib/prometheus-parser/Cargo.toml)
- [lib/vector-api-client/Cargo.toml](lib/vector-api-client/Cargo.toml)
- [lib/vector-buffers/Cargo.toml](lib/vector-buffers/Cargo.toml)
- [lib/vector-common/Cargo.toml](lib/vector-common/Cargo.toml)
- [lib/vector-config-common/Cargo.toml](lib/vector-config-common/Cargo.toml)
- [lib/vector-config-macros/Cargo.toml](lib/vector-config-macros/Cargo.toml)
- [lib/vector-config/Cargo.toml](lib/vector-config/Cargo.toml)
- [lib/vector-core/Cargo.toml](lib/vector-core/Cargo.toml)
- [lib/vector-lookup/Cargo.toml](lib/vector-lookup/Cargo.toml)
- [lib/vector-stream/Cargo.toml](lib/vector-stream/Cargo.toml)
- [lib/vector-tap/Cargo.toml](lib/vector-tap/Cargo.toml)
- [vdev/Cargo.toml](vdev/Cargo.toml)

</details>



## Purpose and Scope

This document describes the organization of Vector's Cargo workspace, covering the monorepo structure with 93+ crates, dependency management, and how internal libraries are organized. For information about the runtime component architecture (sources, transforms, sinks), see [Component Architecture](#1.3). For details about the core libraries’ APIs and functionality, see [Core Libraries](#1.2).

---

## Workspace Organization

Vector uses a **Cargo workspace** to manage its monorepo structure, defined in [Cargo.toml:100-143](). The workspace includes the main `vector` binary crate located at the repository root and numerous library crates primarily under the `lib/` directory.

The workspace members cover a wide range of functionality including core logic, configuration, protocol parsing, data encoding, tooling, and testing infrastructure.

### System Entity Mapping

The diagram below connects the conceptual system components with their respective Cargo crates and codebase locations, bridging the "Natural Language Space" to "Code Entity Space". This enables developers to quickly locate the code responsible for each subsystem.

```mermaid
graph TB
    %% Root binary
    root["vector (binary)<br/>Cargo.toml"]

    %% Core infrastructure
    vcore["vector-core<br/>lib/vector-core"]
    vbuffers["vector-buffers<br/>lib/vector-buffers"]
    vconfig["vector-config<br/>lib/vector-config"]
    vcommon["vector-common<br/>lib/vector-common"]
    vlib["vector-lib<br/>lib/vector-lib"]

    %% Configuration schema helpers
    vconfigcommon["vector-config-common<br/>lib/vector-config-common"]
    vconfigmacros["vector-config-macros<br/>lib/vector-config-macros"]

    %% VRL (Vector Remap Language)
    vrlcategory["vector-vrl/category<br/>lib/vector-vrl/category"]
    vrlcli["vector-vrl/cli<br/>lib/vector-vrl/cli"]
    vrldnstap["vector-vrl/dnstap-parser<br/>lib/vector-vrl/dnstap-parser"]
    vrldocbuilder["vector-vrl/doc-builder<br/>lib/vector-vrl/doc-builder"]
    vrlenrichment["vector-vrl/enrichment<br/>lib/vector-vrl/enrichment"]
    vrlfunctions["vector-vrl/functions<br/>lib/vector-vrl/functions"]
    vrlmetrics["vector-vrl/metrics<br/>lib/vector-vrl/metrics"]
    vrltests["vector-vrl/tests<br/>lib/vector-vrl/tests"]
    vrlplayground["vector-vrl/web-playground<br/>lib/vector-vrl/web-playground"]

    %% Data processing crates
    codecs["codecs<br/>lib/codecs"]
    lookup["vector-lookup<br/>lib/vector-lookup"]
    stream["vector-stream<br/>lib/vector-stream"]

    %% Protocol parser crates
    dnsmsg["dnsmsg-parser<br/>lib/dnsmsg-parser"]
    loki["loki-logproto<br/>lib/loki-logproto"]
    prometheus["prometheus-parser<br/>lib/prometheus-parser"]
    otel["opentelemetry-proto<br/>lib/opentelemetry-proto"]

    %% File source processing
    filesource["file-source<br/>lib/file-source"]
    filesourcecommon["file-source-common<br/>lib/file-source-common"]

    %% Utilities & tooling
    fakedata["fakedata<br/>lib/fakedata"]
    apiclient["vector-api-client<br/>lib/vector-api-client"]
    tap["vector-tap<br/>lib/vector-tap"]
    top["vector-top<br/>lib/vector-top"]
    vdev["vdev<br/>vdev"]

    %% Testing infrastructure
    k8sframework["k8s-test-framework<br/>lib/k8s-test-framework"]
    k8se2e["k8s-e2e-tests<br/>lib/k8s-e2e-tests"]

    %% Documentation
    docsrenderer["docs-renderer<br/>lib/docs-renderer"]

    %% Relations
    root --> vcore
    root --> vbuffers
    root --> vconfig
    root --> codecs
    root --> filesource

    vcore --> vcommon
    vcore --> vbuffers
    vcore --> vconfig
    vcore --> lookup

    vconfig --> vconfigcommon
    vconfig --> vconfigmacros

    codecs --> lookup
    codecs --> vcore
```

**Sources:** [Cargo.toml:100-143](), [lib/vector-core/Cargo.toml:11-64](), [lib/codecs/Cargo.toml:15-64]()

---

## Workspace Member Categories

Vector's workspace is logically categorized to separate fundamental system components, domain-specific protocols, and developer support tools:

| Category             | Crates                                                                                  | Purpose                                                                                              |
|----------------------|-----------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| **Core Infrastructure** | `vector-core`, `vector-buffers`, `vector-config`, `vector-common`, `vector-lib`          | Core event model, buffering system, configuration management, and shared utilities.                 |
| **VRL Integration**     | `vector-vrl/category`, `vector-vrl/cli`, `vector-vrl/functions`, etc.                   | Implementation of Vector Remap Language (VRL) runtime, standard library, parsers, and playground.  |
| **Data Processing**     | `codecs`, `vector-lookup`, `vector-stream`                                             | Encoding, decoding (Avro, Protobuf, JSON, etc.) and field path/value lookup mechanisms.            |
| **Protocol Parsing**    | `dnsmsg-parser`, `loki-logproto`, `prometheus-parser`, `opentelemetry-proto`            | Specialized protocol parsers for different observability formats.                                  |
| **File Processing**     | `file-source`, `file-source-common`                                                    | Core logic and utilities for file tailing, rotation, and checkpointing.                            |
| **Configuration**      | `vector-config-common`, `vector-config-macros`                                         | Procedural macros and common config utilities supporting the configuration system.                  |
| **Utilities**          | `fakedata`                                                                              | Test data generation utilities.                                                                    |
| **API & Tooling**      | `vector-api-client`, `vector-tap`, `vector-top`, `vdev`                                | Internal API clients, CLI tools for debugging, monitoring, and development workflows.              |
| **Testing**            | `k8s-test-framework`, `k8s-e2e-tests`                                                  | Infrastructure and end-to-end testing tools for Kubernetes environments.                            |
| **Documentation**      | `docs-renderer`                                                                        | Documentation generation and rendering utilities.                                                  |

**Sources:** [Cargo.toml:100-143](), [vdev/Cargo.toml:1-18](), [lib/k8s-e2e-tests/Cargo.toml:1-8]()

---

## Workspace Dependency Management

Dependency versioning and feature flags are centrally managed for consistent builds across all workspace members. This is primarily defined in the workspace-level dependencies section at [Cargo.toml:165-194]().

Key shared dependencies include:

```toml
[workspace.dependencies]
# Async runtime and utilities
tokio = { version = "1.45.1", default-features = false }
futures = { version = "0.3.32", default-features = false, features = ["std"] }
async-trait = { version = "0.1.89", default-features = false }

# Serialization libraries
serde = { version = "1.0.219", default-features = false, features = ["derive", "rc"] }
serde_json = { version = "1.0.143", default-features = false, features = ["raw_value"] }
toml = { version = "0.9.8", default-features = false, features = ["parse", "display"] }

# Vector internal libraries via path deps
vector-config = { path = "lib/vector-config" }
vector-core = { path = "lib/vector-core" }
vector-common = { path = "lib/vector-common" }
```

Individual workspace members then refer to these dependencies via `.workspace = true` to ensure coherent versions across the build. For instance, `vector-core` depends on `tokio` and `serde` from the workspace, visible in [lib/vector-core/Cargo.toml:11-67]().

**Sources:** [Cargo.toml:165-194](), [lib/vector-core/Cargo.toml:11-67]()

---

## Core Library Dependency Graph

Vector’s core libraries are designed with a layered dependency pattern to reduce coupling and facilitate clear separation of responsibilities.

```mermaid
graph TD
    vmacros["vector-common-macros"]
    vconfigcommon["vector-config-common"]
    vconfigmacros["vector-config-macros"]

    vconfig["vector-config"]
    vcommon["vector-common"]
    lookup["vector-lookup"]

    vbuffers["vector-buffers"]
    vcore["vector-core"]

    vlib["vector-lib"]

    vconfigmacros --> vconfigcommon
    vconfig --> vconfigcommon
    vconfig --> vconfigmacros

    vcommon --> vmacros
    vcommon --> vconfig

    lookup --> vconfig
    lookup --> vconfigmacros

    vbuffers --> vconfig
    vbuffers --> vcommon

    vcore --> vcommon
    vcore --> vconfig
    vcore --> vbuffers
    vcore --> lookup

    vlib --> vcore
    vlib --> vconfig
```

### Dependency Flow Explanation

1. **Foundation Layer**:  
   - `vector-common-macros` provides procedural macro utilities.  
   - `vector-config-common` offers shared config utilities and base traits.  

2. **Configuration Layer**:  
   - `vector-config` is the configuration core, managing parsing, validation, and schema [lib/vector-config/Cargo.toml:16-34]().

3. **Infrastructure Layer**:  
   - `vector-buffers` provides buffering and queue mechanisms for event flow [lib/vector-buffers/Cargo.toml:11-36]().

4. **Core Logic**:  
   - `vector-core` centralizes event types, processing abstractions, and core logic integrating config, buffering, and other common utilities [lib/vector-core/Cargo.toml:11-65]().

5. **High-level Utilities**:  
   - `vector-lib` builds upon the core to offer higher-level application abstractions.

**Sources:** [lib/vector-core/Cargo.toml:11-65](), [lib/vector-buffers/Cargo.toml:11-36](), [lib/vector-config/Cargo.toml:16-34]()

---

## Binary Targets

The workspace declares multiple binary targets, each serving a distinct role in the Vector ecosystem:

| Binary                   | Path                                      | Purpose                                                  | Required Features           |
|--------------------------|-------------------------------------------|----------------------------------------------------------|-----------------------------|
| `vector`                 | `src/main.rs`                             | Primary vector observability pipeline executable          | None                        |
| `secret-backend-example` | `src/config/loading/secret_backend_example.rs` | Example backend for secret management integration          | `secret-backend-example`    |
| `vdev`                   | `vdev/src/main.rs`                        | Developer workflow CLI for tasks like build, test, check  | None                        |
| `generate-avro-fixtures` | `lib/codecs/tests/bin/generate-avro-fixtures.rs` | Generate example Avro-encoded data for test suites         | None                        |

This modular approach allows separation of concerns, facilitating development and testing workflows.

**Sources:** [Cargo.toml:20-31](), [vdev/Cargo.toml:1-18](), [lib/codecs/Cargo.toml:11-14]()

---

## Build Profiles and Minimum Supported Rust Version (MSRV)

### Build Profiles

Vector defines optimized build profiles in the root `[profile]` section at [Cargo.toml:45-52]().

- **Release Profile**:  
  - No debug symbols (`debug = false`)  
  - Single codegen unit for better optimization (`codegen-units = 1`)  
  - Link Time Optimization enabled (`lto = "fat"`)  

- **Bench Profile**:  
  - Includes debug symbols for benchmarking and formatting analysis (`debug = true`).

These profiles are chosen to balance runtime performance and developer usability.

### Minimum Supported Rust Version (MSRV)

Vector requires Rust **1.95** as the minimum compiler version, ensuring use of modern Rust language features and ecosystem compatibility [Cargo.toml:15]().

**Sources:** [Cargo.toml:15-52]()

---

## License Compliance

The workspace maintains a detailed third-party license catalog in [LICENSE-3rdparty.csv:1-70]() tracking licenses of transitive dependencies. This file is critical during release automation to ensure legal and compliance verification for the distributed binary.

The file includes components, sources, licenses, and copyright information.

**Sources:** [LICENSE-3rdparty.csv:1-70]()

---

# Summary

This page provides a comprehensive overview of the Vector Cargo workspace architecture, including member organization, dependency management, build profiles, licensing, and tooling. The workspace is architected for modularity, scalability, and maintainability of the 93+ crates comprising the observability pipeline system.

- The system entities align closely with workspace crates aligned for clarity.
- Core libraries are layered for clear responsibility separation.
- Dependency versions are centrally managed for uniformity.
- Multiple binaries serve core runtime, tooling, and test data generation roles.
- Testing and Kubernetes infrastructure are isolated into dedicated workspace crates.

For deeper dives into Vector's internals, developers should explore documentation pages related to [Core Libraries](#1.2), [Component Architecture](#1.3), and subsequent subsystem pages.

---

**Sources Summary:**  
- [Cargo.toml:15-143](), [Cargo.toml:165-194]()  
- [lib/vector-core/Cargo.toml:11-67]()  
- [lib/vector-buffers/Cargo.toml:11-36]()  
- [lib/vector-config/Cargo.toml:16-34]()  
- [lib/codecs/Cargo.toml:11-64]()  
- [vdev/Cargo.toml:1-18]()  
- [lib/k8s-e2e-tests/Cargo.toml:1-8]()  
- [LICENSE-3rdparty.csv:1-70]()

---

# Page: Core Libraries

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [changelog.d/prometheus_kubernetes_sd.feature.md](changelog.d/prometheus_kubernetes_sd.feature.md)
- [lib/codecs/Cargo.toml](lib/codecs/Cargo.toml)
- [lib/docs-renderer/Cargo.toml](lib/docs-renderer/Cargo.toml)
- [lib/file-source/Cargo.toml](lib/file-source/Cargo.toml)
- [lib/k8s-e2e-tests/Cargo.toml](lib/k8s-e2e-tests/Cargo.toml)
- [lib/k8s-test-framework/Cargo.toml](lib/k8s-test-framework/Cargo.toml)
- [lib/loki-logproto/Cargo.toml](lib/loki-logproto/Cargo.toml)
- [lib/opentelemetry-proto/Cargo.toml](lib/opentelemetry-proto/Cargo.toml)
- [lib/prometheus-parser/Cargo.toml](lib/prometheus-parser/Cargo.toml)
- [lib/vector-api-client/Cargo.toml](lib/vector-api-client/Cargo.toml)
- [lib/vector-buffers/Cargo.toml](lib/vector-buffers/Cargo.toml)
- [lib/vector-common/Cargo.toml](lib/vector-common/Cargo.toml)
- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-config-common/Cargo.toml](lib/vector-config-common/Cargo.toml)
- [lib/vector-config-macros/Cargo.toml](lib/vector-config-macros/Cargo.toml)
- [lib/vector-config-macros/src/configurable.rs](lib/vector-config-macros/src/configurable.rs)
- [lib/vector-config/Cargo.toml](lib/vector-config/Cargo.toml)
- [lib/vector-config/src/configurable.rs](lib/vector-config/src/configurable.rs)
- [lib/vector-config/src/external/indexmap.rs](lib/vector-config/src/external/indexmap.rs)
- [lib/vector-config/src/lib.rs](lib/vector-config/src/lib.rs)
- [lib/vector-config/src/metadata.rs](lib/vector-config/src/metadata.rs)
- [lib/vector-config/src/stdlib.rs](lib/vector-config/src/stdlib.rs)
- [lib/vector-config/tests/integration/smoke.rs](lib/vector-config/tests/integration/smoke.rs)
- [lib/vector-core/Cargo.toml](lib/vector-core/Cargo.toml)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [lib/vector-lookup/Cargo.toml](lib/vector-lookup/Cargo.toml)
- [lib/vector-stream/Cargo.toml](lib/vector-stream/Cargo.toml)
- [lib/vector-tap/Cargo.toml](lib/vector-tap/Cargo.toml)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/sinks/util/buffer/compression.rs](src/sinks/util/buffer/compression.rs)
- [src/sinks/util/service.rs](src/sinks/util/service.rs)
- [src/sinks/util/service/concurrency.rs](src/sinks/util/service/concurrency.rs)
- [src/sources/prometheus/kubernetes_service_discovery.rs](src/sources/prometheus/kubernetes_service_discovery.rs)
- [src/sources/prometheus/mod.rs](src/sources/prometheus/mod.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)
- [vdev/Cargo.toml](vdev/Cargo.toml)

</details>



## Purpose and Scope

This page describes Vector’s shared Rust libraries and their roles as indicated by the workspace manifest and crate dependency declarations. It focuses on the foundational crates, their declared dependencies, and feature boundaries; implementation details not present in the supplied files are not inferred. [Cargo.toml:100-143]()

Sources: [Cargo.toml:100-143]()

---

## Library Dependency Structure

The workspace declares libraries including `vector-core`, `vector-buffers`, `vector-common`, `vector-config`, `vector-config-common`, `vector-config-macros`, `vector-lookup`, `vector-stream`, `vector-lib`, `vector-tap`, and `codecs`. [Cargo.toml:102-139]()

The diagram summarizes only dependency edges explicitly declared in the provided manifests. It does not imply runtime call order. [lib/vector-core/Cargo.toml:59-63](), [lib/vector-buffers/Cargo.toml:32-33](), [lib/vector-common/Cargo.toml:62-64](), [lib/vector-config/Cargo.toml:31-33](), [lib/codecs/Cargo.toml:56-61](), [lib/vector-api-client/Cargo.toml:31-34]()

**Diagram: Declared Core-Crate Dependencies**

```mermaid
graph TB
    VectorCore["vector-core"]
    VectorBuffers["vector-buffers"]
    VectorCommon["vector-common"]
    VectorConfig["vector-config"]
    ConfigCommon["vector-config-common"]
    ConfigMacros["vector-config-macros"]
    VectorLookup["vector-lookup"]
    Codecs["codecs"]
    ApiClient["vector-api-client"]
    VectorHttp["vector-http"]
    VRL["vrl"]

    VectorCore --> VectorBuffers
    VectorCore --> VectorCommon
    VectorCore --> VectorConfig
    VectorCore --> ConfigCommon
    VectorCore --> VectorLookup
    VectorCore --> VRL
    VectorBuffers --> VectorConfig
    VectorBuffers --> VectorCommon
    VectorCommon --> VectorConfig
    VectorCommon --> ConfigMacros
    VectorConfig --> ConfigCommon
    VectorConfig --> ConfigMacros
    Codecs --> VectorCore
    Codecs --> VectorCommon
    Codecs --> VectorConfig
    ApiClient --> VectorCore
    ApiClient --> VectorCommon
    ApiClient --> VectorHttp
```

Sources: [lib/vector-core/Cargo.toml:59-63](), [lib/vector-buffers/Cargo.toml:32-33](), [lib/vector-common/Cargo.toml:62-64](), [lib/vector-config/Cargo.toml:31-33](), [lib/codecs/Cargo.toml:56-61](), [lib/vector-api-client/Cargo.toml:31-34]()

---

## vector-core

`vector-core` is a workspace library that declares dependencies on `vector-buffers`, `vector-common`, `vector-config`, `vector-config-common`, `vector-lookup`, and VRL. Its manifest also declares dependencies for async execution, event and data representation, serialization, metrics, networking, and TLS. [lib/vector-core/Cargo.toml:11-63]()

The crate’s declared feature flags include optional Lua integration, test support, two TLS crypto-provider choices, and `typed-trace`. The manifest comments that `typed-trace` is off by default pending a source, transform, or sink consumer. [lib/vector-core/Cargo.toml:100-109]()

| Manifest feature | Declared effect |
|---|---|
| `lua` | Enables the optional `mlua` dependency and `vrl/lua`. [lib/vector-core/Cargo.toml:100-103]() |
| `test` | Enables `vector-common/test` and `proptest`. [lib/vector-core/Cargo.toml:100-103]() |
| `tls-aws-lc` | Enables Rustls and Tonic AWS-LC features. [lib/vector-core/Cargo.toml:104-107]() |
| `tls-ring` | Enables Rustls and Tonic Ring features. [lib/vector-core/Cargo.toml:104-107]() |
| `typed-trace` | Declares an internal typed trace event feature. [lib/vector-core/Cargo.toml:108-109]() |

**Diagram: `vector-core` Manifest Dependencies**

```mermaid
graph LR
    VectorCore["vector-core"]
    EventRuntime["tokio futures bytes serde"]
    Telemetry["metrics metrics-tracing-context metrics-util"]
    Network["tonic rustls socket2"]
    SharedLibraries["vector-buffers vector-common vector-config"]
    Lookup["vector-lookup"]
    VRL["vrl"]

    VectorCore --> EventRuntime
    VectorCore --> Telemetry
    VectorCore --> Network
    VectorCore --> SharedLibraries
    VectorCore --> Lookup
    VectorCore --> VRL
```

Sources: [lib/vector-core/Cargo.toml:11-63](), [lib/vector-core/Cargo.toml:100-109]()

---

## vector-buffers

`vector-buffers` is a workspace library whose manifest declares async-stream and async-trait support, byte-oriented storage dependencies, `crossbeam-queue`, memory mapping, metrics, serialization-related dependencies, and Tokio. It depends on `vector-config` and on `vector-common` with the `byte_size_of` feature enabled. [lib/vector-buffers/Cargo.toml:11-35]()

Its manifest defines `antithesis-disk-asserts` as an optional feature that enables `antithesis_sdk` and `serde_json`, and declares a `test` feature. The manifest also registers a `sized_records` benchmark and a `buffer_perf` example. [lib/vector-buffers/Cargo.toml:37-63]()

**Diagram: `vector-buffers` Declared Building Blocks**

```mermaid
graph TB
    VectorBuffers["vector-buffers"]
    Async["async-stream async-trait tokio"]
    Queues["crossbeam-queue crossbeam-utils"]
    Storage["memmap2 fslock bytes"]
    Serialization["rkyv bytecheck serde"]
    Metrics["metrics"]
    Shared["vector-config vector-common"]

    VectorBuffers --> Async
    VectorBuffers --> Queues
    VectorBuffers --> Storage
    VectorBuffers --> Serialization
    VectorBuffers --> Metrics
    VectorBuffers --> Shared
```

Sources: [lib/vector-buffers/Cargo.toml:11-39](), [lib/vector-buffers/Cargo.toml:58-63]()

---

## vector-lookup

`vector-lookup` is named as a workspace member and is declared as the package dependency `lookup` by `vector-core`; the `codecs` crate also declares it under the dependency name `lookup`. The supplied manifests do not expose its internal types or lookup behavior, so this page limits the description to those dependency relationships. [Cargo.toml:123-129](), [lib/vector-core/Cargo.toml:26-30](), [lib/codecs/Cargo.toml:33-36]()

Sources: [Cargo.toml:123-129](), [lib/vector-core/Cargo.toml:26-30](), [lib/codecs/Cargo.toml:33-36]()

---

## vector-lib

`vector-lib` is listed as a workspace member. Its manifest contents were not included in the supplied file excerpts, so the crate’s exported API and dependency relationships cannot be described here without additional evidence. [Cargo.toml:123-129]()

Sources: [Cargo.toml:123-129]()

---

## vector-common

`vector-common` is a workspace library with default features `btreemap`, `conversion`, `tokenize`, `encoding`, and `sensitive_string`. It also declares `byte_size_of` as an optional feature. [lib/vector-common/Cargo.toml:12-38]()

The manifest declares shared dependencies including compression libraries, `bytes` as an optional dependency, serialization libraries, metrics, Tokio, tracing, VRL, `vector-config`, and `vector-common-macros`. [lib/vector-common/Cargo.toml:39-64]()

**Diagram: `vector-common` Feature Declarations**

```mermaid
graph LR
    VectorCommon["vector-common"]
    Defaults["default"]
    BTreeMap["btreemap"]
    Conversion["conversion"]
    Tokenize["tokenize"]
    Encoding["encoding"]
    SensitiveString["sensitive_string"]
    ByteSizeOf["byte_size_of"]

    VectorCommon --> Defaults
    Defaults --> BTreeMap
    Defaults --> Conversion
    Defaults --> Tokenize
    Defaults --> Encoding
    Defaults --> SensitiveString
    VectorCommon -.-> ByteSizeOf
```

Sources: [lib/vector-common/Cargo.toml:12-38]()

---

## vector-config

`vector-config` declares dependencies on `serde`, `serde_json`, `serde_with`, `snafu`, TOML, tracing, VRL, and the companion crates `vector-config-common` and `vector-config-macros`. Its manifest also includes integration tests. [lib/vector-config/Cargo.toml:12-34]()

The supplied manifest establishes these crate dependencies but does not include the implementation of configuration loading, validation, schema generation, or configuration macros. Details of those behaviors are therefore outside the scope of this page. [lib/vector-config/Cargo.toml:16-34]()

Sources: [lib/vector-config/Cargo.toml:12-34]()

---

## codecs

`codecs` is a workspace library that declares dependencies on `vector-core`, `vector-common`, `vector-config`, and `vector-vrl-functions`. The manifest also lists format and protocol dependencies including Apache Avro, CSV, Protobuf, and MessagePack-related crates. [Cargo.toml:102-107](), [lib/codecs/Cargo.toml:15-64]()

Its declared optional features include `arrow`, `parquet`, `opentelemetry`, `typed-trace`, and `syslog`. The manifest connects `typed-trace` to the corresponding `vector-core` and optional OpenTelemetry-protobuf features. [lib/codecs/Cargo.toml:84-91]()

| Feature | Manifest declaration |
|---|---|
| `arrow` | Enables the optional Arrow dependency and its `chrono-tz` feature. [lib/codecs/Cargo.toml:84-86]() |
| `parquet` | Enables the optional Parquet dependency and `arrow`. [lib/codecs/Cargo.toml:84-87]() |
| `opentelemetry` | Enables the optional `opentelemetry-proto` dependency. [lib/codecs/Cargo.toml:87-89]() |
| `typed-trace` | Enables `vector-core/typed-trace` and the optional `opentelemetry-proto/typed-trace` feature. [lib/codecs/Cargo.toml:88-90]() |
| `syslog` | Enables optional syslog-related dependencies. [lib/codecs/Cargo.toml:50-52](), [lib/codecs/Cargo.toml:90-91]() |

Sources: [lib/codecs/Cargo.toml:15-64](), [lib/codecs/Cargo.toml:84-91]()

---

## Protocol Libraries

The workspace manifest lists protocol- and format-oriented crates including `opentelemetry-proto`, `prometheus-parser`, `loki-logproto`, and `datadog-proto`. The supplied excerpts do not include those crates’ manifests or implementation files, so their protocol behavior and generated-code details are not characterized here. [Cargo.toml:102-116]()

Sources: [Cargo.toml:102-116]()

---

## Workspace Organization

The root workspace manifest includes the application crate (`"."`) and library paths under `lib/`, including `codecs`, `vector-buffers`, `vector-common`, `vector-config`, `vector-core`, `vector-lib`, `vector-lookup`, `vector-stream`, and several protocol, test, and VRL crates. It also includes `vdev` and an Antithesis harness. [Cargo.toml:100-143]()

The manifests for `vector-core`, `vector-buffers`, `vector-common`, `vector-config`, and `codecs` set edition `2024` and `publish = false`. [lib/vector-core/Cargo.toml:1-6](), [lib/vector-buffers/Cargo.toml:1-6](), [lib/vector-common/Cargo.toml:1-7](), [lib/vector-config/Cargo.toml:1-7](), [lib/codecs/Cargo.toml:1-6]()

Sources: [Cargo.toml:100-143](), [lib/vector-core/Cargo.toml:1-6](), [lib/vector-buffers/Cargo.toml:1-6](), [lib/vector-common/Cargo.toml:1-7](), [lib/vector-config/Cargo.toml:1-7](), [lib/codecs/Cargo.toml:1-6]()

---

# Mapping Natural Language Names to Code Entities

The diagram connects the library names used in this page to the crate package names and manifest dependency declarations. These are code-entity identifiers useful for navigating the repository; the diagram does not claim specific runtime call behavior. [Cargo.toml:117-129](), [lib/vector-core/Cargo.toml:59-63](), [lib/vector-buffers/Cargo.toml:32-33](), [lib/vector-config/Cargo.toml:31-33](), [lib/codecs/Cargo.toml:56-61]()

```mermaid
graph LR
    PipelinePrimitives["Shared pipeline primitives"]
    EventRuntime["vector-core"]
    Buffering["vector-buffers"]
    Configuration["vector-config"]
    SharedUtilities["vector-common"]
    FieldLookup["vector-lookup"]
    Serialization["codecs"]

    PipelinePrimitives --> EventRuntime
    PipelinePrimitives --> Buffering
    PipelinePrimitives --> Configuration
    PipelinePrimitives --> SharedUtilities
    EventRuntime --> FieldLookup
    EventRuntime --> Buffering
    EventRuntime --> Configuration
    EventRuntime --> SharedUtilities
    Serialization --> EventRuntime
    Serialization --> Configuration
```

Sources: [Cargo.toml:117-129](), [lib/vector-core/Cargo.toml:59-63](), [lib/vector-buffers/Cargo.toml:32-33](), [lib/vector-config/Cargo.toml:31-33](), [lib/codecs/Cargo.toml:56-61]()

---

# Summary

The supplied manifests show a core dependency group built around `vector-core`, `vector-buffers`, `vector-common`, `vector-config`, and `codecs`. They also document feature boundaries for shared utilities, buffering, TLS and typed traces, and optional codec integrations. The workspace manifest places these crates alongside supporting libraries and protocol-specific crates. [Cargo.toml:100-139](), [lib/vector-core/Cargo.toml:100-109](), [lib/vector-buffers/Cargo.toml:37-39](), [lib/vector-common/Cargo.toml:12-38](), [lib/codecs/Cargo.toml:84-91]()

Sources: [Cargo.toml:100-139](), [lib/vector-core/Cargo.toml:100-109](), [lib/vector-buffers/Cargo.toml:37-39](), [lib/vector-common/Cargo.toml:12-38](), [lib/codecs/Cargo.toml:84-91]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/REVIEWING.md](docs/REVIEWING.md)
- [docs/RUST_STYLE.md](docs/RUST_STYLE.md)
- [docs/USER_EXPERIENCE_DESIGN.md](docs/USER_EXPERIENCE_DESIGN.md)
- [docs/specs/component.md](docs/specs/component.md)
- [docs/specs/configuration.md](docs/specs/configuration.md)
- [docs/specs/instrumentation.md](docs/specs/instrumentation.md)
- [docs/specs/target.md](docs/specs/target.md)
- [lib/vector-core/src/event/typed_trace/attributes.rs](lib/vector-core/src/event/typed_trace/attributes.rs)
- [lib/vector-core/src/event/typed_trace/enums.rs](lib/vector-core/src/event/typed_trace/enums.rs)
- [lib/vector-core/src/event/typed_trace/flags.rs](lib/vector-core/src/event/typed_trace/flags.rs)
- [lib/vector-core/src/event/typed_trace/ids.rs](lib/vector-core/src/event/typed_trace/ids.rs)
- [lib/vector-core/src/event/typed_trace/mod.rs](lib/vector-core/src/event/typed_trace/mod.rs)
- [lib/vector-core/src/event/typed_trace/span.rs](lib/vector-core/src/event/typed_trace/span.rs)
- [src/internal_events/mod.rs](src/internal_events/mod.rs)
- [src/sinks/mod.rs](src/sinks/mod.rs)
- [src/sources/mod.rs](src/sources/mod.rs)
- [src/sources/util/body_decoding.rs](src/sources/util/body_decoding.rs)
- [src/sources/util/http/encoding.rs](src/sources/util/http/encoding.rs)
- [src/sources/util/http/mod.rs](src/sources/util/http/mod.rs)
- [src/sources/util/mod.rs](src/sources/util/mod.rs)
- [src/sources/util/wrappers.rs](src/sources/util/wrappers.rs)
- [src/transforms/exclusive_route/config.rs](src/transforms/exclusive_route/config.rs)
- [src/transforms/exclusive_route/mod.rs](src/transforms/exclusive_route/mod.rs)
- [src/transforms/exclusive_route/transform.rs](src/transforms/exclusive_route/transform.rs)
- [src/transforms/mod.rs](src/transforms/mod.rs)
- [website/AGENTS.md](website/AGENTS.md)
- [website/cue/reference/urls.cue](website/cue/reference/urls.cue)
- [website/data/redirects.yaml](website/data/redirects.yaml)

</details>



## Purpose and scope

Vector organizes data processing around three component types: **sources**, which ingest data; **transforms**, which process it; and **sinks**, which deliver it. This page describes their roles in the pipeline, where their modules are declared, how feature-gated conditional compilation exposes them, and the shared rules in the component specification. [AGENTS.md:7-23](), [docs/specs/component.md:32-49]()

Sources: [AGENTS.md:7-23](), [docs/specs/component.md:32-49]()

---

## Module Organization

The application’s component modules are `src/sources/`, `src/transforms/`, and `src/sinks/`. Their `mod.rs` files declare component modules and re-export shared interfaces: `Source` and related source types, transform traits, and `VectorSink`. Individual component modules are conditionally compiled with `#[cfg(...)]` attributes. [src/sources/mod.rs:1-4](), [src/sources/mod.rs:100-103](), [src/transforms/mod.rs:1-4](), [src/transforms/mod.rs:41-44](), [src/sinks/mod.rs:1-7](), [src/sinks/mod.rs:124-126]()

### Pipeline from component names to implementation modules

The configuration-level component categories correspond to distinct implementation namespaces. In the runtime pipeline, sources supply events, transforms process or route them, and sinks provide destinations. Vector’s component specification describes its processing model as a directed acyclic graph whose nodes are components. [docs/specs/component.md:32-38](), [AGENTS.md:17-23]()

```mermaid
flowchart LR
    Source["Source<br/>src/sources/mod.rs<br/>Source"]
    Events["Vector events"]
    Transform["Transform<br/>src/transforms/mod.rs<br/>Transform"]
    Sink["Sink<br/>src/sinks/mod.rs<br/>VectorSink"]
    Source --> Events
    Events --> Transform
    Transform --> Sink
```

Sources: [docs/specs/component.md:32-38](), [src/sources/mod.rs:100-103](), [src/transforms/mod.rs:41-44](), [src/sinks/mod.rs:124-126]()

The module declarations show examples such as `sources-file`, `transforms-remap`, and `sinks-elasticsearch`. The source and transform module files expose several such declarations; the sink module similarly gates its integration modules. These declarations establish the relationship between feature names and component modules. [src/sources/mod.rs:28-34](), [src/transforms/mod.rs:28-35](), [src/sinks/mod.rs:50-56]()

| Component type | Module namespace | Example declaration | Shared interface exported here |
|---|---|---|---|
| Source | `src/sources/` | `#[cfg(feature = "sources-file")] pub mod file;` | `Source`, `SourceError`, `opaque_source`, `source_with_error` |
| Transform | `src/transforms/` | `#[cfg(feature = "transforms-remap")] pub mod remap;` | `FunctionTransform`, `OutputBuffer`, `SyncTransform`, `TaskTransform`, `Transform`, and output types |
| Sink | `src/sinks/` | `#[cfg(feature = "sinks-elasticsearch")] pub mod elasticsearch;` | `VectorSink`, `Healthcheck` |

Sources: [src/sources/mod.rs:28-34](), [src/sources/mod.rs:100-103](), [src/transforms/mod.rs:28-44](), [src/sinks/mod.rs:50-56](), [src/sinks/mod.rs:124-126]()

### Component modules mapped to code entities

This diagram associates component names and feature identifiers with the module paths that declare them. It shows declaration sites, not the implementation details of each individual component. [src/sources/mod.rs:28-34](), [src/sources/mod.rs:43-56](), [src/transforms/mod.rs:16-31](), [src/sinks/mod.rs:50-56](), [src/sinks/mod.rs:75-80]()

```mermaid
flowchart TB
    Sources["sources"]
    File["sources-file<br/>src/sources/file"]
    Kafka["sources-kafka<br/>src/sources/kafka"]
    HttpServer["sources-http_server<br/>src/sources/http_server"]
    Transforms["transforms"]
    Remap["transforms-remap<br/>src/transforms/remap"]
    Filter["transforms-filter<br/>src/transforms/filter"]
    Sinks["sinks"]
    Elasticsearch["sinks-elasticsearch<br/>src/sinks/elasticsearch"]
    FileSink["sinks-file<br/>src/sinks/file"]

    Sources --> File
    Sources --> Kafka
    Sources --> HttpServer
    Transforms --> Remap
    Transforms --> Filter
    Sinks --> Elasticsearch
    Sinks --> FileSink
```

Sources: [src/sources/mod.rs:28-34](), [src/sources/mod.rs:43-56](), [src/transforms/mod.rs:16-31](), [src/sinks/mod.rs:50-56](), [src/sinks/mod.rs:75-80]()

---

## Feature Flag System and Conditional Compilation

Component modules use Cargo feature names with type-specific prefixes, including `sources-`, `transforms-`, and `sinks-`. The corresponding `#[cfg(feature = "...")]` attributes in module declarations control whether a module is included in a build. Some declarations also use `#[cfg(any(...))]` to compile shared modules when one or more related features are enabled; platform restrictions can be combined with features using attributes such as `#[cfg(all(unix, feature = "..."))]`. [src/sources/mod.rs:20-34](), [src/sources/mod.rs:51-56](), [src/transforms/mod.rs:10-18](), [src/sinks/mod.rs:16-24]()

| Component type | Feature-name pattern | Example module declaration |
|---|---|---|
| Source | `sources-*` | `sources-file` gates `sources::file` |
| Transform | `transforms-*` | `transforms-remap` gates `transforms::remap` |
| Sink | `sinks-*` | `sinks-file` gates `sinks::file` |

Sources: [src/sources/mod.rs:28-34](), [src/transforms/mod.rs:28-31](), [src/sinks/mod.rs:50-56]()

The declarations demonstrate feature-specific compilation at the module boundary. They also show that the feature model is not limited to one feature per shared module: for example, sink modules can be gated by `any(...)`, while sources can combine platform and feature conditions. [src/sinks/mod.rs:16-24](), [src/sinks/mod.rs:43-49](), [src/sources/mod.rs:20-22](), [src/sources/mod.rs:30-34]()

### Feature gates mapped to module declarations

This diagram follows the feature identifiers to their `mod.rs` declaration sites. It does not assume default features or aggregate features; those are not established by these declarations. [src/sources/mod.rs:28-34](), [src/transforms/mod.rs:28-31](), [src/sinks/mod.rs:50-56]()

```mermaid
flowchart LR
    SourceFeature["sources-file"]
    SourceDecl["src/sources/mod.rs<br/>cfg feature sources-file<br/>pub mod file"]
    TransformFeature["transforms-remap"]
    TransformDecl["src/transforms/mod.rs<br/>cfg feature transforms-remap<br/>pub mod remap"]
    SinkFeature["sinks-file"]
    SinkDecl["src/sinks/mod.rs<br/>cfg feature sinks-file<br/>pub mod file"]

    SourceFeature --> SourceDecl
    TransformFeature --> TransformDecl
    SinkFeature --> SinkDecl
```

Sources: [src/sources/mod.rs:28-29](), [src/transforms/mod.rs:28-29](), [src/sinks/mod.rs:54-56]()

---

## Component Specification

The component specification sets common behavioral rules for source, transform, and sink development. It defines the terms **MUST**, **SHOULD**, and **MAY** using RFC 2119 meanings, and states that its requirements generally apply to all component types unless specified otherwise. [docs/specs/component.md:1-8](), [docs/specs/component.md:40-49]()

### Naming Conventions

The specification requires source and sink names to use lowercase ASCII alphanumeric characters and underscores, and to be nouns named after the integrated protocol or service. A source or sink may use an event-type suffix such as `logs`, `metrics`, or `traces` when it is specific to that type. Transform names use the same character restrictions but MUST be verbs describing the transform’s broad purpose. [docs/specs/component.md:51-69]()

Sources: [docs/specs/component.md:51-69]()

### Configuration Rules

For a component connecting to a downstream target, the specification says it SHOULD expose either an `endpoint` string for one destination or an `endpoints` array of strings for multiple destinations. If multiple settings would otherwise be used to construct an endpoint, the explicit endpoint option MUST override that construction. [docs/specs/component.md:71-85]()

For a component listening for connections, the specification says it SHOULD expose a `listen` option formatted as `<protocol>:<address>`. The specified protocol forms include `unix+stream`, `unix+datagram`, `unix` (equivalent to `unix+stream`), `tcp`, and `udp`; the address format depends on the protocol. [docs/specs/component.md:87-101]()

Sources: [docs/specs/component.md:71-101]()

### Instrumentation and Observability

The specification requires components to be instrumented. It lists `ComponentEventsReceived` as a required event for all components when they receive Vector events from an upstream component; it must be emitted immediately after events are created or received and before modification or metadata is added. The event’s properties include the event count and estimated JSON byte size, and its metrics include the received-event and received-byte counters. [docs/specs/component.md:103-113](), [docs/specs/component.md:127-148]()

Instrumentation can be batched: the specification allows emitting an event for a batch if the resulting telemetry state is equivalent to emitting the corresponding events individually. [docs/specs/component.md:109-125]()

Sources: [docs/specs/component.md:103-125](), [docs/specs/component.md:127-148]()

---

## Sources: Data Ingestion Components

Sources are the pipeline’s ingestion components. The source module declares integrations such as `file`, `kafka`, `http_server`, and `kubernetes_logs` behind their respective feature gates. It re-exports the `Source`, `SourceError`, `opaque_source`, and `source_with_error` interfaces from `vector_lib::source`. [src/sources/mod.rs:28-34](), [src/sources/mod.rs:43-56](), [src/sources/mod.rs:100-103]()

Source utilities are grouped under `src/sources/util/`. The utility module declares shared facilities, including decompression, multiline configuration, networking, HTTP helpers, and wrappers; additional utilities are gated by the features or platforms that use them. [src/sources/util/mod.rs:1-43](), [src/sources/util/mod.rs:45-79]()

Sources: [src/sources/mod.rs:28-34](), [src/sources/mod.rs:43-56](), [src/sources/mod.rs:100-103](), [src/sources/util/mod.rs:1-43](), [src/sources/util/mod.rs:45-79]()

---

## Transforms: Event Processing Components

Transforms implement event processing and routing between pipeline stages. The transform module re-exports the `FunctionTransform`, `SyncTransform`, `TaskTransform`, and `Transform` interfaces, along with output-buffer and output types, from `vector_lib::transform`. Individual transform modules are gated by feature declarations; for example, `filter` and `remap` are gated by `transforms-filter` and `transforms-remap`. [src/transforms/mod.rs:18-19](), [src/transforms/mod.rs:28-29](), [src/transforms/mod.rs:41-44]()

The module’s tests include a helper that assembles a source, a transform, and a sink using `ConfigBuilder`, then starts a topology. This illustrates how the component categories are connected for a test pipeline; it does not define the entire production topology lifecycle. [src/transforms/mod.rs:84-107]()

### Transform interfaces and test pipeline

The interface re-exports and test helper connect transform implementation types to the source–transform–sink configuration shape. [src/transforms/mod.rs:41-44](), [src/transforms/mod.rs:84-107]()

```mermaid
flowchart LR
    UnitTestStreamSourceConfig["UnitTestStreamSourceConfig"]
    ConfigBuilder["ConfigBuilder"]
    TransformConfig["TransformConfig"]
    TransformTraits["FunctionTransform<br/>SyncTransform<br/>TaskTransform<br/>Transform"]
    UnitTestStreamSinkConfig["UnitTestStreamSinkConfig"]
    StartTopology["start_topology"]
    UnitTestStreamSourceConfig --> ConfigBuilder
    ConfigBuilder --> TransformConfig
    TransformConfig --> TransformTraits
    TransformTraits --> UnitTestStreamSinkConfig
    UnitTestStreamSinkConfig --> StartTopology
```

Sources: [src/transforms/mod.rs:41-44](), [src/transforms/mod.rs:84-107]()

---

## Sinks: Data Output Components

Sinks are the pipeline’s output components. The sink module conditionally declares destination integrations and re-exports `VectorSink` from `vector_lib::sink`. It also defines `Healthcheck` as a boxed future returning the application’s result type, and declares common sink build and healthcheck error types. [src/sinks/mod.rs:8-24](), [src/sinks/mod.rs:33-56](), [src/sinks/mod.rs:124-148]()

Sources: [src/sinks/mod.rs:8-24](), [src/sinks/mod.rs:33-56](), [src/sinks/mod.rs:124-148]()

---

## Summary

Sources, transforms, and sinks are separate component categories connected as nodes in Vector’s directed acyclic graph processing model. Their module declarations use feature-gated conditional compilation, and their shared interfaces are re-exported from the source, transform, and sink modules. The component specification provides common rules for naming, endpoint and listen configuration, and instrumentation. [docs/specs/component.md:32-49](), [src/sources/mod.rs:100-103](), [src/transforms/mod.rs:41-44](), [src/sinks/mod.rs:124-126](), [docs/specs/component.md:51-101](), [docs/specs/component.md:103-148]()

Sources: [docs/specs/component.md:32-49](), [src/sources/mod.rs:100-103](), [src/transforms/mod.rs:41-44](), [src/sinks/mod.rs:124-126](), [docs/specs/component.md:51-101](), [docs/specs/component.md:103-148]()

---

# Page: Application System

# Application System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)

</details>



## Purpose and Scope

The Application System coordinates Vector’s command-line entry, configuration preparation, topology startup, and runtime control. This parent page summarizes how those responsibilities fit together; detailed explanations are in the child pages listed below. [src/app.rs:49-63](), [src/app.rs:65-125](), [src/cli.rs:22-30]()

- [Application Lifecycle and CLI](#2.1)
- [Configuration Loading and Compilation](#2.2)
- [Topology Construction](#2.3)
- [Runtime Management and Hot Reloading](#2.4)

Sources: [src/app.rs:49-63](), [src/app.rs:65-125](), [src/cli.rs:22-30]()

---

## Application Lifecycle Overview

At a high level, CLI options determine how configuration paths and runtime settings are supplied. `ApplicationConfig::from_opts` prepares those paths and related startup options, loads configuration, and delegates to `from_config`; the latter starts an initialized, validated `RunningTopology`. [src/cli.rs:77-102](), [src/app.rs:65-100](), [src/app.rs:102-125]()

### Initialization Sequence

```mermaid
flowchart TB
    subgraph "CLI and startup"
        A["Opts::get_matches()"]
        B["Application::prepare_start()"]
        A --> B
    end

    subgraph "Configuration"
        C["ApplicationConfig::from_opts()"]
        D["load_configs()"]
        E["ApplicationConfig::from_config()"]
        C --> D
        D --> E
    end

    subgraph "Topology"
        F["RunningTopology::start_init_validated()"]
        E --> F
    end

    B --> C
```

The diagram maps the user-facing startup sequence to the available code entities. The shown implementation confirms `Opts::get_matches`, `Application::prepare_start`, the configuration-loading call, and topology initialization; it does not show the full runtime event loop. [src/cli.rs:32-39](), [src/app.rs:65-100](), [src/app.rs:102-115](), [src/app.rs:185-202]()

Sources: [src/cli.rs:32-39](), [src/app.rs:65-100](), [src/app.rs:102-115](), [src/app.rs:185-202]()

---

## CLI Argument Parsing and Application Lifecycle

`Opts` contains `RootOpts` and an optional `SubCommand`; `Opts::get_matches` uses Clap to parse arguments. Root options include configuration file and directory paths, thread and health-check settings, logging controls, and configuration watching. [src/cli.rs:22-39](), [src/cli.rs:77-102](), [src/cli.rs:134-180]()

The CLI module imports command handlers including `validate`, `unit_test`, and `graph`, with `top` and `tap` included under feature flags. The application startup path is represented by `Application::run` and `prepare_start`. See [Application Lifecycle and CLI](#2.1) for command execution and lifecycle details. [src/cli.rs:10-20](), [src/app.rs:185-202]()

```mermaid
graph TB
    A["Opts"] --> B["RootOpts"]
    A --> C["SubCommand"]
    B --> D["config_paths"]
    B --> E["config_dirs"]
    B --> F["threads"]
    B --> G["watch_config"]
    C --> H["validate"]
    C --> I["unit_test"]
    C --> J["graph"]
    C --> K["top feature-gated"]
    C --> L["tap feature-gated"]
```

This diagram associates CLI concepts with symbols and handlers present in the code. `top` and `tap` imports are conditional on their respective features. [src/cli.rs:10-20](), [src/cli.rs:22-30](), [src/cli.rs:77-102](), [src/cli.rs:134-180]()

Sources: [src/cli.rs:10-20](), [src/cli.rs:22-39](), [src/cli.rs:77-102](), [src/cli.rs:134-180](), [src/app.rs:185-202]()

For details, see [Application Lifecycle and CLI](#2.1).

Sources: [src/cli.rs:10-39](), [src/app.rs:185-202]()

---

## Configuration Loading and Compilation

`ConfigPath` represents either a file—with an optional format hint—or a directory. `Config` holds global and schema options alongside configured sources, transforms, sinks, enrichment tables, tests, secrets, and graceful-shutdown duration. [src/config/mod.rs:122-126](), [src/config/mod.rs:154-168]()

`ConfigBuilder` is the intermediate configuration structure. Its `build_with_warnings` method delegates to `compiler::compile`, which performs component and graph validation, resolves configured inputs into output IDs, validates sinks, and propagates acknowledgements before returning a compiled `Config`. [src/config/builder.rs:14-18](), [src/config/builder.rs:154-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:87-146]()

```mermaid
flowchart LR
    A["ConfigPath: File or Dir"] --> B["ApplicationConfig::from_opts()"]
    B --> C["load_configs()"]
    C --> D["Config"]
    D --> E["RunningTopology::start_init_validated()"]
    F["ConfigBuilder"] --> G["build_with_warnings()"]
    G --> H["compiler::compile()"]
    H --> I["Graph::new()"]
    H --> J["validate_sinks()"]
    H --> K["propagate_acknowledgements()"]
```

The diagram separates the application startup route from the builder compilation route: the shown `ApplicationConfig` code calls `load_configs` and then `RunningTopology::start_init_validated`, while `ConfigBuilder` delegates compilation to `compiler::compile`. [src/app.rs:65-100](), [src/app.rs:102-115](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:132-146]()

Sources: [src/config/mod.rs:122-126](), [src/config/mod.rs:154-168](), [src/app.rs:65-115](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:132-146]()

For configuration sources, secret and provider handling, enrichment tables, and compilation details, see [Configuration Loading and Compilation](#2.2). [src/config/builder.rs:32-66](), [src/config/mod.rs:30-51]()

Sources: [src/config/builder.rs:32-66](), [src/config/mod.rs:30-51]()

---

## Topology Construction

The compiled configuration is the input to topology startup: `ApplicationConfig::from_config` invokes `RunningTopology::start_init_validated` and returns an error exit code if startup does not produce a topology. [src/app.rs:102-125]()

Configuration compilation prepares graph connections and checks graph inputs, types, and cycles. The `Graph` represents nodes and edges; its input resolution uses available outputs and records unresolved-input diagnostics. See [Topology Construction](#2.3) for component instantiation, task spawning, and acknowledgement details. [src/config/compiler.rs:66-85](), [src/config/graph.rs:99-120](), [src/config/graph.rs:130-153]()

```mermaid
flowchart LR
    A["ConfigBuilder"] --> B["compiler::compile()"]
    B --> C["graph_builder::expanded_nodes()"]
    C --> D["Graph::new()"]
    D --> E["Graph::check_inputs()"]
    D --> F["Graph::typecheck()"]
    D --> G["Graph::check_for_cycles()"]
    B --> H["RunningTopology::start_init_validated()"]
```

This maps configuration graph entities to the startup call. The compiler builds expanded nodes and checks the graph; application startup subsequently passes the compiled configuration to `RunningTopology::start_init_validated`. [src/config/compiler.rs:47-85](), [src/app.rs:102-115]()

Sources: [src/config/compiler.rs:47-85](), [src/config/graph.rs:99-153](), [src/app.rs:102-115]()

For topology assembly and execution mechanics, see [Topology Construction](#2.3).

Sources: [src/config/compiler.rs:47-85](), [src/app.rs:102-115]()

---

## Runtime Management and Hot Reloading

The application’s configuration contains the primary `RunningTopology`, a graceful-crash receiver, and a list for internal topologies. When API support is enabled, it also stores API options; `setup_api` starts a gRPC server when configured as enabled and signals an API failure through the topology abort channel if startup fails. [src/app.rs:49-63](), [src/app.rs:144-181]()

`SignalTo` defines control messages for component reloads, disk or builder-based configuration reloads, enrichment-table reloads, shutdown, and immediate quit. `SignalPair::new` creates a handler/receiver pair and connects OS signals to the handler. See [Runtime Management and Hot Reloading](#2.4) for reload orchestration, graceful shutdown, and utilization tracking. [src/signal.rs:15-31](), [src/signal.rs:64-85]()

### Runtime Control Messages

| Runtime concern | Code entity | Role |
|---|---|---|
| Application configuration | `ApplicationConfig` | Holds the running topology and related startup state. [src/app.rs:49-63]() |
| Topology startup | `RunningTopology::start_init_validated` | Starts the topology from a configuration. [src/app.rs:102-115]() |
| Reload and shutdown requests | `SignalTo` | Represents reload, shutdown, and quit control messages. [src/signal.rs:15-31]() |
| OS signal forwarding | `SignalPair::new` | Sets up signal handling and returns the handler/receiver pair. [src/signal.rs:64-85]() |

Sources: [src/app.rs:49-63](), [src/app.rs:102-115](), [src/signal.rs:15-31](), [src/signal.rs:64-85]()

For details, see [Runtime Management and Hot Reloading](#2.4).

Sources: [src/app.rs:49-63](), [src/signal.rs:15-31](), [src/signal.rs:64-85]()

---

## Summary

The application runtime connects CLI parsing to configuration loading, configuration compilation, and topology startup. Runtime control messages provide the application with a vocabulary for reload and shutdown requests. The child pages cover each stage in detail. [src/cli.rs:22-39](), [src/app.rs:65-125](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/signal.rs:15-31]()

| Subsystem | Responsibility | Child page |
|---|---|---|
| Application lifecycle and CLI | Parse options and coordinate startup. [src/cli.rs:22-39](), [src/app.rs:185-202]() | [Application Lifecycle and CLI](#2.1) |
| Configuration loading and compilation | Load configuration and compile a validated `Config`. [src/app.rs:65-100](), [src/config/builder.rs:139-164]() | [Configuration Loading and Compilation](#2.2) |
| Topology construction | Validate graph connections and start the topology. [src/config/compiler.rs:66-85](), [src/app.rs:102-115]() | [Topology Construction](#2.3) |
| Runtime management and hot reloading | Represent runtime control and reload/shutdown signals. [src/signal.rs:15-31]() | [Runtime Management and Hot Reloading](#2.4) |

Sources: [src/cli.rs:22-39](), [src/app.rs:65-125](), [src/app.rs:185-202](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-85](), [src/signal.rs:15-31]()

---

# Page: Application Lifecycle and CLI

# Application Lifecycle and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/tap/cmd.rs](src/tap/cmd.rs)
- [src/tap/mod.rs](src/tap/mod.rs)
- [src/top/cmd.rs](src/top/cmd.rs)
- [src/top/mod.rs](src/top/mod.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)
- [website/cue/reference/cli.cue](website/cue/reference/cli.cue)

</details>



## Purpose and Scope

This page describes Vector’s CLI option model, the available evidence for its command implementations, and the application startup path visible in the supplied source excerpts. It covers `validate`, `test`, `graph`, `top`, and `tap`, plus configuration-to-topology initialization and API setup. The provided `src/app.rs` excerpt ends at line 203, so details of later application phases—such as the main event loop, shutdown sequence, and signal-specific behavior—cannot be verified here. [src/app.rs:185-203]()

Sources: [src/app.rs:185-203](), [src/cli.rs:22-39]()

---

## CLI Architecture Overview

The CLI is modeled with Clap’s `Parser` derive. `Opts` combines flattened root-level options in `RootOpts` with an optional `SubCommand`; `Opts::get_matches()` builds the command with the version from `get_version()`, parses the process arguments, and converts the matches into `Opts`. [src/cli.rs:8-39]()

`RootOpts` includes configuration inputs, healthcheck behavior, worker-thread and chunk-size settings, verbosity controls, environment-variable interpolation, output formatting, and configuration watching options. Several options are associated with environment variables, including `VECTOR_CONFIG`, `VECTOR_CONFIG_DIR`, `VECTOR_THREADS`, and `VECTOR_WATCH_CONFIG`. [src/cli.rs:77-195]()

The CLI’s logging-level calculation accounts for selected subcommands: `validate`, `graph`, `test`, and several other listed commands adjust the effective verbosity relative to ordinary application execution. [src/cli.rs:41-70]()

### CLI Option Parsing Flow

```mermaid
flowchart TD
    Main["main entrypoint"] --> GetMatches["Opts::get_matches"]
    GetMatches --> ParsedOpts["Opts"]
    ParsedOpts --> RootOpts["RootOpts"]
    ParsedOpts --> SubCommand["Option<SubCommand>"]
    RootOpts --> ConfigInputs["config paths and directories"]
    RootOpts --> RuntimeOptions["threads, logging, watch settings"]
    SubCommand --> Dispatch["subcommand execution"]
```

Sources: [src/cli.rs:8-39](), [src/cli.rs:41-70](), [src/cli.rs:77-195]()

---

## Application Entrypoint and Initialization

`Application::run(extra_context)` invokes `prepare_start`. If preparation returns an error code, `run` exits the process with that code; otherwise it drives the returned application future using `runtime.block_on(app.run())`. `prepare_start` calls `prepare`, then calls `app.start(runtime.handle())`, returning the runtime and started application together. [src/app.rs:185-202]()

The provided excerpt does not include `src/main.rs` or the implementation of `prepare`, so the executable’s exact call chain into `Application::run`, the runtime construction steps, and the point at which subcommands are dispatched cannot be established from these excerpts. [src/app.rs:185-203]()

### Application Initialization Flow

```mermaid
flowchart TD
    Entrypoint["Application::run"]
    Entrypoint --> PrepareStart["Application::prepare_start"]
    PrepareStart --> Prepare["Application::prepare"]
    PrepareStart --> Start["app.start"]
    Start --> StartedApp["StartedApplication"]
    StartedApp --> RuntimeBlockOn["runtime.block_on(app.run)"]
```

Sources: [src/app.rs:185-202]()

---

## CLI Argument Model

`Opts` is the top-level parsed argument structure. Its `root` field is populated from `RootOpts` using Clap’s `flatten` attribute, and its `sub_command` field is an optional Clap subcommand. [src/cli.rs:22-30]()

`RootOpts` supports configuration files and directories, explicit TOML/JSON/YAML path lists, healthcheck requirements, worker-thread count, source chunk sizing, verbosity, quiet mode, environment interpolation, log format, color behavior, and configuration watching. [src/cli.rs:77-195]()

| Option area | Relevant fields | Source |
|---|---|---|
| Configuration paths | `config_paths`, `config_dirs`, `config_paths_toml`, `config_paths_json`, `config_paths_yaml` | [src/cli.rs:77-132]() |
| Health and processing | `require_healthy`, `threads`, `chunk_size_events` | [src/cli.rs:134-145]() |
| Logging | `verbose`, `quiet`, `log_format`, `color` | [src/cli.rs:147-176]() |
| Configuration watching | `watch_config`, `watch_config_method` | [src/cli.rs:178-195]() |
| Environment interpolation | `dangerously_allow_env_var_interpolation` | [src/cli.rs:155-162]() |

Sources: [src/cli.rs:22-39](), [src/cli.rs:77-195]()

### Logging-Level Selection

`Opts::log_level()` maps quiet and verbose counts to `info`, `debug`, `trace`, `warn`, `error`, or `off`. For `validate`, `graph`, `test`, and other explicitly matched subcommands, it adjusts the counts before mapping them; other commands use the root counts directly. [src/cli.rs:41-70]()

Sources: [src/cli.rs:41-70]()

---

## Subcommand Execution

The CLI module imports command modules for `validate`, `unit_test`, and `graph`; it conditionally imports `tap` under `api-client` and `top` under the `top` feature. The `Opts` type has an optional `SubCommand`, but the provided `src/cli.rs` excerpt does not include the enum or its execution method. Consequently, this excerpt establishes the command-module relationships, but not the complete dispatch implementation. [src/cli.rs:10-20](), [src/cli.rs:22-30]()

### `validate`

`validate::validate` accepts validation options, a mutable `SignalHandler`, and a color setting, and returns an `ExitCode`. It first calls `validate_config`; if configuration validation cannot produce a config, it returns a configuration error. It then validates transforms and sinks, and—unless `no_environment` is set—performs environment validation. [src/validate.rs:179-211]()

The validation options include controls for environment checks, secret resolution, healthchecks, warning treatment, configuration paths, and environment-variable interpolation. [src/validate.rs:76-159]()

### `test`

The configuration unit-test module exposes `build_unit_tests_main`, which prepares configuration inputs, interpolates environment variables according to the global setting, bootstraps log-schema defaults, loads a builder with secrets, and passes it to `build_unit_tests`. [src/config/unit_test/mod.rs:98-118]()

`build_unit_tests` removes configured sources and sinks from the builder, processes each test definition, and accumulates test-build errors. A built `UnitTest` runs a validated topology, waits for sources to finish, stops the topology, and collects results from test-sink receivers. [src/config/unit_test/mod.rs:66-95](), [src/config/unit_test/mod.rs:120-165]()

### `graph`

The CLI module imports `graph`, and the CUE CLI reference contains a `graph` command entry. The supplied excerpts do not show the Rust implementation or its dispatch path, so graph output behavior is not detailed here. [src/cli.rs:17-20](), [website/cue/reference/cli.cue:234-236]()

### `top`

The CLI module conditionally imports `top` when the `top` feature is enabled. The provided source excerpts do not include the `top` command implementation or its API interaction details. [src/cli.rs:14-15]()

### `tap`

The CLI module conditionally imports `tap` when the `api-client` feature is enabled. The tap command parses its configured URL, constructs a client, and checks API health before continuing with the client. If the URL is invalid, it returns a usage error; if the API cannot be reached, it returns an unavailable error. [src/cli.rs:12-13](), [src/tap/cmd.rs:10-38]()

`tap_internal` creates a stdout output channel and a `TapRunner` with the requested inputs and output patterns. It selects between signal reception and tap execution. A shutdown or quit signal ends the loop; successful execution ends normally; fatal tap errors are printed and stop execution; nonfatal errors can trigger reconnection after a delay unless reconnection is disabled. [src/tap/cmd.rs:41-106]()

### Command-to-Code Relationships

```mermaid
flowchart LR
    Opts["Opts"]
    SubCommand["Option<SubCommand>"]
    Opts --> SubCommand
    SubCommand --> Validate["validate module"]
    SubCommand --> UnitTest["unit_test module"]
    SubCommand --> Graph["graph module"]
    SubCommand --> Top["top module, feature top"]
    SubCommand --> Tap["tap module, feature api-client"]
    Validate --> ValidateFn["validate::validate"]
    UnitTest --> BuildTests["build_unit_tests_main"]
    UnitTest --> RunTest["UnitTest::run"]
    Tap --> TapCmd["tap::cmd"]
    TapCmd --> TapInternal["tap_internal"]
```

Sources: [src/cli.rs:10-30](), [src/validate.rs:179-211](), [src/config/unit_test/mod.rs:66-118](), [src/tap/cmd.rs:10-50]()

---

## Main Application Lifecycle

### `Application` and `ApplicationConfig`

`Application` stores the parsed `RootOpts`, an `ApplicationConfig`, and a `SignalPair`. [src/app.rs:59-63]()

`ApplicationConfig` contains configuration paths, the main `RunningTopology`, a graceful-crash receiver, internal topologies, extra context, and—when the API feature is enabled—API options. [src/app.rs:49-57]()

`ApplicationConfig::from_opts` derives configuration paths from the root options, constructs an optional watcher configuration when watching is enabled, derives a graceful-shutdown duration unless the limit is disabled, and calls `load_configs`. On successful loading, it passes the resulting config to `from_config`. [src/app.rs:65-100]()

`ApplicationConfig::from_config` starts the main topology through `RunningTopology::start_init_validated`. If startup does not yield a topology, it returns a configuration exit code; otherwise it stores the topology and its graceful-crash receiver. [src/app.rs:102-126]()

### Configuration-to-Topology Initialization

```mermaid
flowchart TD
    RootOpts["RootOpts"]
    FromOpts["ApplicationConfig::from_opts"]
    ConfigPaths["config_paths_with_formats"]
    Watcher["watcher_config, if enabled"]
    LoadConfigs["load_configs"]
    FromConfig["ApplicationConfig::from_config"]
    StartTopology["RunningTopology::start_init_validated"]
    AppConfig["ApplicationConfig"]

    RootOpts --> FromOpts
    FromOpts --> ConfigPaths
    FromOpts --> Watcher
    FromOpts --> LoadConfigs
    ConfigPaths --> LoadConfigs
    Watcher --> LoadConfigs
    LoadConfigs --> FromConfig
    FromConfig --> StartTopology
    StartTopology --> AppConfig
```

Sources: [src/app.rs:65-126]()

---

## API Server Initialization

When compiled with the `api` feature, `ApplicationConfig::setup_api` starts a gRPC server only if API configuration is enabled. It supplies the topology config and topology watch handle to `GrpcServer::start`. On success it emits `ApiStarted` with the server address. On failure it logs the error and sends an `ApiFailed` shutdown error through the topology’s abort channel. When the API is disabled, it logs that API-backed commands such as `top` and `tap` require enabling the API. [src/app.rs:144-182]()

Sources: [src/app.rs:144-182]()

---

## Signal Handling and Shutdown

`Application` stores a `SignalPair`, and `ApplicationConfig::from_opts` passes a mutable `SignalHandler` into configuration loading. These excerpts establish that signal-related types participate in application initialization and that configuration loading receives the handler. They do not include `src/signal.rs`, the rest of `src/app.rs`, or the application run-loop and shutdown implementations; therefore the signal variants, reload behavior, shutdown ordering, and graceful-shutdown timeout handling cannot be described reliably from the supplied code. [src/app.rs:28-39](), [src/app.rs:65-97](), [src/app.rs:59-63]()

Sources: [src/app.rs:28-39](), [src/app.rs:59-97]()

---

## Configuration Compilation Boundary

The runtime initialization path receives a `Config` and starts a validated topology. The supplied configuration code shows that `ConfigBuilder::build_with_warnings` delegates to `compiler::compile`. That compiler expands input globs, checks component shape, resources, outputs, and values, constructs and checks the component graph, resolves inputs, validates sinks, propagates acknowledgements, and returns the compiled config with warnings when successful. [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-49](), [src/config/compiler.rs:66-85](), [src/config/compiler.rs:87-149]()

This is the boundary relevant to this page: application startup consumes the compiled configuration, while detailed configuration loading and compilation belong to the configuration-focused page. [src/app.rs:102-115](), [src/config/builder.rs:139-164]()

Sources: [src/app.rs:102-115](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-149]()

---

## Summary: Natural Language to Code Entities

```mermaid
flowchart TD
    CliArguments["CLI arguments"]
    ParsedOptions["Opts::get_matches"]
    RootOptions["RootOpts"]
    OptionalCommand["Option<SubCommand>"]
    CliArguments --> ParsedOptions
    ParsedOptions --> RootOptions
    ParsedOptions --> OptionalCommand

    ApplicationStartup["Application startup"]
    Run["Application::run"]
    PrepareStart["Application::prepare_start"]
    ConfigFromOpts["ApplicationConfig::from_opts"]
    ConfigFromConfig["ApplicationConfig::from_config"]
    InitTopology["RunningTopology::start_init_validated"]
    ApplicationStartup --> Run
    Run --> PrepareStart
    ConfigFromOpts --> ConfigFromConfig
    ConfigFromConfig --> InitTopology

    ValidateCommand["validate command"]
    ValidateFunction["validate::validate"]
    ValidateCommand --> ValidateFunction

    TestCommand["test command"]
    BuildUnitTests["build_unit_tests_main"]
    UnitTestRun["UnitTest::run"]
    TestCommand --> BuildUnitTests
    BuildUnitTests --> UnitTestRun

    TapCommand["tap command"]
    TapCmd["tap::cmd"]
    TapInternal["tap_internal"]
    TapCommand --> TapCmd
    TapCmd --> TapInternal
```

Sources: [src/cli.rs:22-39](), [src/app.rs:185-202](), [src/app.rs:65-126](), [src/validate.rs:179-211](), [src/config/unit_test/mod.rs:66-118](), [src/tap/cmd.rs:10-50]()

---

## References

- CLI option parsing and root options: [src/cli.rs:8-39](), [src/cli.rs:77-195]()
- CLI logging-level selection: [src/cli.rs:41-70]()
- Application types and configuration initialization: [src/app.rs:49-126]()
- Application run and preparation entrypoints: [src/app.rs:185-202]()
- API server setup: [src/app.rs:144-182]()
- Validation command behavior: [src/validate.rs:76-159](), [src/validate.rs:179-211]()
- Configuration unit-test construction and execution: [src/config/unit_test/mod.rs:66-165]()
- Tap command behavior: [src/tap/cmd.rs:10-106]()
- Configuration compilation boundary: [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-149]()

Sources: [src/cli.rs:8-195](), [src/app.rs:49-202](), [src/validate.rs:76-211](), [src/config/unit_test/mod.rs:66-165](), [src/tap/cmd.rs:10-106](), [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-149]()

---

# Page: Configuration Loading and Compilation

# Configuration Loading and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-config/src/external/mod.rs](lib/vector-config/src/external/mod.rs)
- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
- [lib/vector-core/src/config/proxy/no_proxy.rs](lib/vector-core/src/config/proxy/no_proxy.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/loading/config_builder.rs](src/config/loading/config_builder.rs)
- [src/config/loading/interpolation.rs](src/config/loading/interpolation.rs)
- [src/config/loading/loader.rs](src/config/loading/loader.rs)
- [src/config/loading/mod.rs](src/config/loading/mod.rs)
- [src/config/loading/representation.rs](src/config/loading/representation.rs)
- [src/config/loading/schema_coercion.rs](src/config/loading/schema_coercion.rs)
- [src/config/loading/schema_coercion/tests.rs](src/config/loading/schema_coercion/tests.rs)
- [src/config/loading/secret.rs](src/config/loading/secret.rs)
- [src/config/loading/secret_backend_example.rs](src/config/loading/secret_backend_example.rs)
- [src/config/loading/source.rs](src/config/loading/source.rs)
- [src/config/loading/tests/bool_or_struct.rs](src/config/loading/tests/bool_or_struct.rs)
- [src/config/loading/tests/compatibility.rs](src/config/loading/tests/compatibility.rs)
- [src/config/loading/tests/metric_tags.rs](src/config/loading/tests/metric_tags.rs)
- [src/config/loading/tests/mod.rs](src/config/loading/tests/mod.rs)
- [src/config/loading/tests/parse_first.rs](src/config/loading/tests/parse_first.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/providers/http.rs](src/providers/http.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/test_util/mock/config.rs](src/test_util/mock/config.rs)
- [src/test_util/mock/mod.rs](src/test_util/mock/mod.rs)
- [src/test_util/mock/sinks/basic.rs](src/test_util/mock/sinks/basic.rs)
- [src/test_util/mock/sources/basic.rs](src/test_util/mock/sources/basic.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)

</details>



## Purpose and Scope

This page follows configuration from CLI-selected paths through input preparation, secret discovery and retrieval, optional provider loading, builder compilation, and validation. It also distinguishes compile-time enrichment-table handling from runtime table loading, which is outside the implementation details available here. [src/cli.rs:77-132](), [src/config/loading/mod.rs:93-162](), [src/config/loading/mod.rs:165-196](), [src/config/compiler.rs:13-149](), [src/validate.rs:29-72]()

Sources: [src/cli.rs:77-132](), [src/config/loading/mod.rs:93-196](), [src/config/compiler.rs:13-149](), [src/validate.rs:29-72]()

---

## Configuration Path Processing

`ConfigPath` represents either a file with a `FormatHint` or a directory. CLI options accept paths through `--config` and format-specific flags, and directories through `--config-dir`; the corresponding environment variables are also defined on those options. [src/config/mod.rs:122-126](), [src/cli.rs:77-132]()

`merge_path_lists()` combines path lists with their format hints. `process_paths()` substitutes default paths when given an empty list, expands glob patterns, preserves each path’s file or directory variant, sorts and deduplicates the results, and stores them in `CONFIG_PATHS`. A pattern that matches no files logs an error and exits with the configuration exit code. [src/config/loading/mod.rs:93-101](), [src/config/loading/mod.rs:103-162]()

### Path Processing: CLI Inputs to `ConfigPath`

Sources: [src/cli.rs:77-132](), [src/config/mod.rs:122-126](), [src/config/loading/mod.rs:93-162]()

```mermaid
flowchart LR
    cli["RootOpts.config_paths"]
    fmt["RootOpts.config_paths_toml_json_yaml"]
    dirs["RootOpts.config_dirs"]
    merge["merge_path_lists()"]
    paths["ConfigPath::File / ConfigPath::Dir"]
    process["process_paths()"]
    glob["glob()"]
    stored["CONFIG_PATHS"]

    cli --> merge
    fmt --> merge
    dirs --> paths
    merge --> paths
    paths --> process
    process --> glob
    glob --> process
    process --> stored
```

Sources: [src/cli.rs:77-132](), [src/config/mod.rs:122-126](), [src/config/loading/mod.rs:93-162]()

The resulting paths can be passed to `load_from_paths()`, which uses `ConfigBuilderLoader` and builds a `Config`. The provider-and-secrets path is separate: `load_from_paths_with_provider_and_secrets()` delegates into asynchronous builder loading before returning a compiled configuration. [src/config/loading/mod.rs:165-196]()

Sources: [src/config/loading/mod.rs:165-196]()

---

## Loader Architecture

The loading module exposes `ConfigBuilderLoader`, `ParsedInputs`, and loader-related APIs, and separates implementation modules for parsing, merging, interpolation, representation, source handling, and secret handling. The detailed trait definitions and directory-scoping implementation are not included in the provided file excerpts, so this page does not describe their exact interfaces or behavior. [src/config/loading/mod.rs:1-30]()

The main intermediate representation is `ConfigBuilder`. It holds global options, schema and healthcheck options, component maps for enrichment tables, sources, sinks, and transforms, tests, an optional provider, secret backends, loading warnings, and internal loading controls. [src/config/builder.rs:14-83]()

### Configuration Data Model: Loader to Compiled Configuration

Sources: [src/config/loading/mod.rs:1-30](), [src/config/builder.rs:14-83](), [src/config/mod.rs:154-168]()

```mermaid
flowchart LR
    inputs["ParsedInputs"]
    loader["ConfigBuilderLoader"]
    builder["ConfigBuilder"]
    compile["compiler::compile()"]
    config["Config"]

    inputs --> loader
    loader --> builder
    builder --> compile
    compile --> config
```

Sources: [src/config/loading/mod.rs:1-30](), [src/config/builder.rs:14-83](), [src/config/compiler.rs:13-149]()

---

## Configuration Loading Pipeline

Configuration loading combines parsed input with optional environment interpolation and secret resolution. If a provider is configured, the builder’s provider is used to obtain a configuration builder; otherwise provider instantiation is skipped. The public asynchronous entry point documents errors for path loading, secret-backend lookup or retrieval, provider loading, compilation, and disk-buffer preconditions. [src/config/loading/mod.rs:178-196]()

The builder supports an optional `provider` field and stores secrets backends under `secret`. The HTTP provider fetches configuration content, parses it through `ConfigBuilderLoader`, returns an initial builder, and registers a polling stream that can request reloads. [src/config/builder.rs:57-66](), [src/providers/http.rs:133-149](), [src/providers/http.rs:151-179](), [src/providers/http.rs:181-216]()

### Loading Flow: File Inputs, Secrets, Provider, and Compilation

Sources: [src/config/loading/mod.rs:178-196](), [src/config/builder.rs:57-66](), [src/config/loading/secret.rs:106-157](), [src/providers/http.rs:133-149](), [src/providers/http.rs:181-216](), [src/config/builder.rs:139-164]()

```mermaid
flowchart TD
    paths["ConfigPath list"]
    load["load_builder_from_paths_with_secrets()"]
    secrets["SecretBackendLoader"]
    retrieve["retrieve_secrets()"]
    builder["ConfigBuilder"]
    provider["ProviderConfig::build()"]
    http["http_request_to_config_builder()"]
    compile["ConfigBuilder::build_with_warnings()"]
    result["Config + warnings"]

    paths --> load
    load --> secrets
    secrets --> retrieve
    retrieve --> builder
    builder --> provider
    provider --> http
    http --> compile
    builder --> compile
    compile --> result
```

Sources: [src/config/loading/mod.rs:178-196](), [src/config/loading/secret.rs:106-157](), [src/config/builder.rs:57-66](), [src/providers/http.rs:133-149](), [src/providers/http.rs:181-216](), [src/config/builder.rs:139-164]()

---

## Secret Resolution

Secret placeholders use the `SECRET[backend.key]` form. `COLLECTOR` captures a backend name and a key; the key portion can include dots, hyphens, and slashes. `SecretBackendLoader::visit_string()` scans string values, while its `merge()` implementation extracts and deserializes the `secret` configuration section into configured backends. [src/config/loading/secret.rs:25-35](), [src/config/loading/secret.rs:54-72]()

`retrieve_secrets()` returns an empty map when no placeholders were found. Otherwise, it looks up each referenced backend, calls `retrieve()` with the set of requested keys and a signal receiver, and collects the returned values under `backend.key` strings. Missing backends and retrieval failures are returned as errors. [src/config/loading/secret.rs:117-157]()

Environment interpolation is controlled by a process-wide setting. `set_env_var_interpolation()` may be called once; the setting defaults to false when unset. `SecretBackendLoader` initializes its interpolation setting from this process-wide value, and its loading path applies it to `ParsedInputs` before loading. [src/config/loading/mod.rs:38-58](), [src/config/loading/secret.rs:74-80](), [src/config/loading/secret.rs:106-114](), [src/config/loading/secret.rs:160-168]()

### Secret Discovery and Retrieval: Code Entities

Sources: [src/config/loading/secret.rs:25-35](), [src/config/loading/secret.rs:54-72](), [src/config/loading/secret.rs:106-157]()

```mermaid
sequenceDiagram
    participant inputs as ParsedInputs
    participant loader as SecretBackendLoader
    participant collector as COLLECTOR
    participant backend as SecretBackends
    participant result as secrets_HashMap

    inputs->>loader: load_prepared()
    loader->>loader: visit_string()
    loader->>collector: collect_secret_keys()
    collector-->>loader: backend_and_key_sets
    loader->>loader: retrieve_secrets()
    loop each configured backend
        loader->>backend: retrieve(keys, signal_rx)
        backend-->>loader: backend_secrets
    end
    loader-->>result: backend.key_to_value
```

Sources: [src/config/loading/secret.rs:25-35](), [src/config/loading/secret.rs:54-72](), [src/config/loading/secret.rs:106-157]()

The provided excerpts show secret discovery, backend lookup, and retrieval, but not the complete implementation that replaces placeholder text in the final configuration. Avoid inferring substitution details from the loader’s retrieval behavior alone. [src/config/loading/secret.rs:117-157]()

Sources: [src/config/loading/secret.rs:117-157]()

---

## Configuration Providers

`ConfigBuilder.provider` is optional and represents a source of configuration other than the usual files. The loading API documents provider bootstrap behavior: a builder containing a provider is used to obtain configuration from a remote source; otherwise provider instantiation is skipped. [src/config/builder.rs:57-63](), [src/config/loading/mod.rs:178-187]()

The HTTP provider’s `build()` requires a URL, creates an initial `ConfigBuilder` from the HTTP response, and registers `poll_http()` with the signal handler to poll for later configuration changes. Each successful poll emits `SignalTo::ReloadFromConfigBuilder`. The provider parses the response with the configured format and interpolation setting. [src/providers/http.rs:133-149](), [src/providers/http.rs:151-179](), [src/providers/http.rs:181-216]()

### HTTP Provider: Request, Parse, and Reload Signal

Sources: [src/providers/http.rs:77-131](), [src/providers/http.rs:133-179](), [src/providers/http.rs:181-216]()

```mermaid
flowchart LR
    build["HttpConfig::build()"]
    request["http_request()"]
    parse["http_request_to_config_builder()"]
    builder["ConfigBuilder"]
    poll["poll_http()"]
    signal["SignalTo::ReloadFromConfigBuilder"]

    build --> request
    request --> parse
    parse --> builder
    build --> poll
    poll --> parse
    parse --> signal
```

Sources: [src/providers/http.rs:77-131](), [src/providers/http.rs:133-179](), [src/providers/http.rs:181-216]()

---

## Configuration Compilation

`ConfigBuilder::build()` calls `build_with_warnings()`, logs the resulting warnings, and returns the compiled configuration. `build_with_warnings()` delegates to `compiler::compile()`. The compiler performs name checks, expands input globs, runs shape, resource, output, and value checks, then constructs and validates the graph. [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-47]()

The graph resolves component inputs and is checked for unresolved inputs, type mismatches, and cycles. Once graph construction has resolved input strings to `OutputId`s, those resolved inputs are installed on sinks, transforms, and enrichment tables. The compiler resolves test outputs, constructs `Config` if compilation has no accumulated errors, validates sinks, propagates acknowledgements, and appends configuration warnings. [src/config/compiler.rs:66-149]()

### Compilation Pipeline: `ConfigBuilder` to `Config`

Sources: [src/config/builder.rs:139-164](), [src/config/compiler.rs:13-149]()

```mermaid
flowchart TD
    builder["ConfigBuilder"]
    names["validation::check_names()"]
    globs["expand_globs()"]
    checks["check_shape() / check_resources() / check_outputs() / check_values()"]
    graph["Graph::new()"]
    inputs["graph.check_inputs()"]
    types["graph.typecheck()"]
    cycles["graph.check_for_cycles()"]
    resolve["Resolve OutputIds and test outputs"]
    config["Construct Config"]
    sinks["validate_sinks()"]
    acks["propagate_acknowledgements()"]
    warnings["validation::warnings()"]
    result["Config + warnings"]

    builder --> names
    names --> globs
    globs --> checks
    checks --> graph
    graph --> inputs
    inputs --> types
    types --> cycles
    cycles --> resolve
    resolve --> config
    config --> sinks
    sinks --> acks
    acks --> warnings
    warnings --> result
```

Sources: [src/config/compiler.rs:13-149]()

Validation errors are accumulated during the initial checks and graph checks; graph construction and unresolved-input errors can return early. The final `Config` is created only when the compiler has no accumulated errors, and sink validation errors prevent successful return. [src/config/compiler.rs:13-85](), [src/config/compiler.rs:116-149]()

Sources: [src/config/compiler.rs:13-85](), [src/config/compiler.rs:116-149]()

---

## Glob Expansion

`expand_globs()` builds candidate output identifiers from source outputs and transform outputs, using the configured log namespace when obtaining those outputs. It applies input-pattern expansion to each transform and sink. This occurs after component-name validation and before the compiler’s shape, resource, output, and value checks. [src/config/compiler.rs:16-45](), [src/config/compiler.rs:152-179]()

### Input Glob Expansion: Candidates to Component Inputs

Sources: [src/config/compiler.rs:152-179]()

```mermaid
flowchart LR
    sources["builder.sources"]
    transforms["builder.transforms"]
    candidates["OutputId candidate set"]
    transform_inputs["transform.inputs"]
    sink_inputs["sink.inputs"]
    expand["expand_globs_inner()"]

    sources --> candidates
    transforms --> candidates
    candidates --> expand
    transform_inputs --> expand
    sink_inputs --> expand
    expand --> transform_inputs
    expand --> sink_inputs
```

Sources: [src/config/compiler.rs:152-179]()

---

## Enrichment Table Loading

`ConfigBuilder` and the compiled `Config` both contain enrichment-table maps. During compilation, the compiler resolves each enrichment table’s inputs through the graph and stores those resolved inputs in the compiled configuration. The excerpts provided do not show the topology-stage implementation that loads table data into a runtime registry. [src/config/builder.rs:32-36](), [src/config/mod.rs:154-168](), [src/config/compiler.rs:103-109]()

Configuration validation also defines a `StubEnrichmentTable` for compile-time validation. Its row lookup methods are unreachable, while `add_index()` returns a placeholder index and `needs_reload()` returns false. This allows VRL validation to resolve table-name references without loading actual table data. [src/validate.rs:29-72]()

### Enrichment Tables: Builder, Compilation, and Validation Stub

Sources: [src/config/builder.rs:32-36](), [src/config/mod.rs:154-168](), [src/config/compiler.rs:103-109](), [src/validate.rs:29-72]()

```mermaid
flowchart LR
    builder["ConfigBuilder.enrichment_tables"]
    graph["graph.inputs_for_component()"]
    compiled["Config.enrichment_tables"]
    stub["StubEnrichmentTable"]
    vrl["VRL compile-time table reference validation"]

    builder --> graph
    graph --> compiled
    stub --> vrl
```

Sources: [src/config/builder.rs:32-36](), [src/config/mod.rs:154-168](), [src/config/compiler.rs:103-109](), [src/validate.rs:29-72]()

---

## Validation System

Configuration checks occur at more than one layer. `compiler::compile()` validates component names, component shape, resources, outputs, values, graph inputs, graph types, cycles, sinks, and acknowledgement propagation. The compiler also returns warnings collected from loading and configuration validation. [src/config/compiler.rs:13-47](), [src/config/compiler.rs:66-149]()

The `validate` command performs additional checks. Its top-level flow first calls `validate_config()`, then validates transforms and sinks with context. Unless `--no-environment` is set, it also creates a temporary directory and runs environment validation. The CLI exposes options for skipping environment checks and health checks, resolving secrets in the no-environment mode, and denying warnings. [src/validate.rs:76-103](), [src/validate.rs:179-211]()

| Validation stage | Role |
|---|---|
| `check_names()` | Rejects invalid component names before expansion. [src/config/compiler.rs:16-29]() |
| `expand_globs()` | Expands transform and sink input patterns. [src/config/compiler.rs:29-30](), [src/config/compiler.rs:152-179]() |
| `check_shape()`, `check_resources()`, `check_outputs()`, `check_values()` | Run builder-level configuration checks. [src/config/compiler.rs:31-45]() |
| `Graph::new()`, `check_inputs()`, `typecheck()`, `check_for_cycles()` | Build and validate the component graph. [src/config/compiler.rs:66-85]() |
| `validate_sinks()` | Validates direct sinks and enrichment-table-derived sinks. [src/config/compiler.rs:132-139](), [src/config/compiler.rs:181-204]() |
| `validate()` | Adds transform, sink-context, and optional environment checks. [src/validate.rs:179-211]() |

Sources: [src/config/compiler.rs:13-149](), [src/config/compiler.rs:181-204](), [src/validate.rs:76-103](), [src/validate.rs:179-211]()

---

## Application Integration

`ApplicationConfig::from_opts()` gets paths from `RootOpts`, builds optional watcher configuration, and calls `load_configs()` with health, empty-config, graceful-shutdown, and signal-handler settings. It then passes the result to `from_config()`. `from_config()` starts a `RunningTopology` through `RunningTopology::start_init_validated()` and returns a configuration exit code if startup fails. [src/app.rs:65-100](), [src/app.rs:102-126]()

This establishes the handoff: configuration loading produces a `Config`, while `ApplicationConfig` starts the runtime topology from that configuration. The detailed implementation of `load_configs()` is not included in the provided excerpt. [src/app.rs:65-126]()

### Application Handoff: Options to Running Topology

Sources: [src/app.rs:65-126]()

```mermaid
flowchart LR
    opts["RootOpts"]
    paths["config_paths_with_formats()"]
    load["load_configs()"]
    config["Config"]
    start["RunningTopology::start_init_validated()"]
    appconfig["ApplicationConfig"]

    opts --> paths
    paths --> load
    load --> config
    config --> start
    start --> appconfig
```

Sources: [src/app.rs:65-126]()

---

## Summary

- CLI configuration options produce file and directory paths represented by `ConfigPath`; `process_paths()` expands and deduplicates those paths. [src/cli.rs:77-132](), [src/config/mod.rs:122-126](), [src/config/loading/mod.rs:93-162]()
- `ConfigBuilder` is the loading and compilation intermediate representation, containing component definitions, optional provider configuration, secrets backends, and loading warnings. [src/config/builder.rs:14-83]()
- `SecretBackendLoader` discovers secret references and retrieves requested values from configured backends. [src/config/loading/secret.rs:54-72](), [src/config/loading/secret.rs:117-157]()
- Providers can supply a builder; the HTTP provider parses fetched content and can emit reload signals while polling. [src/config/loading/mod.rs:178-187](), [src/providers/http.rs:133-149](), [src/providers/http.rs:151-179]()
- `compiler::compile()` validates the builder, expands input globs, constructs and checks the graph, resolves inputs, validates sinks, propagates acknowledgements, and returns a `Config` with warnings. [src/config/compiler.rs:13-149]()
- Enrichment-table inputs are resolved during compilation. The validation command uses a stub table for compile-time name references; runtime table loading is not shown in the provided excerpts. [src/config/compiler.rs:103-109](), [src/validate.rs:29-72]()
- `ApplicationConfig` loads configuration from options and starts a validated `RunningTopology`. [src/app.rs:65-126]()

Sources: [src/cli.rs:77-132](), [src/config/mod.rs:122-126](), [src/config/loading/mod.rs:93-196](), [src/config/loading/secret.rs:54-157](), [src/config/builder.rs:14-83](), [src/config/compiler.rs:13-149](), [src/validate.rs:29-72](), [src/app.rs:65-126]()

---

## References to Key Files

- `src/app.rs` — Application configuration loading and topology-start handoff. [src/app.rs:65-126]()
- `src/cli.rs` — CLI file, directory, and format-specific configuration options. [src/cli.rs:77-132]()
- `src/config/mod.rs` — `ConfigPath` and compiled `Config` definitions. [src/config/mod.rs:122-168]()
- `src/config/loading/mod.rs` — Path processing, interpolation setting, and loading entry points. [src/config/loading/mod.rs:38-58](), [src/config/loading/mod.rs:93-196]()
- `src/config/loading/secret.rs` — Secret placeholder collection and retrieval. [src/config/loading/secret.rs:25-35](), [src/config/loading/secret.rs:54-72](), [src/config/loading/secret.rs:117-157]()
- `src/config/builder.rs` — `ConfigBuilder` fields and build methods. [src/config/builder.rs:14-83](), [src/config/builder.rs:139-164]()
- `src/config/compiler.rs` — Compilation, graph checks, input resolution, and sink validation. [src/config/compiler.rs:13-149](), [src/config/compiler.rs:181-204]()
- `src/providers/http.rs` — HTTP provider parsing, initial build, and polling. [src/providers/http.rs:77-131](), [src/providers/http.rs:133-216]()
- `src/validate.rs` — Validation command flow and compile-time enrichment-table stub. [src/validate.rs:29-72](), [src/validate.rs:179-211]()

Sources: [src/app.rs:65-126](), [src/cli.rs:77-132](), [src/config/mod.rs:122-168](), [src/config/loading/mod.rs:38-196](), [src/config/loading/secret.rs:25-157](), [src/config/builder.rs:14-164](), [src/config/compiler.rs:13-204](), [src/providers/http.rs:77-216](), [src/validate.rs:29-72](), [src/validate.rs:179-211]()

---

# End of page 2.2

---

# Page: Topology Construction

# Topology Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/cpu_time.rs](lib/vector-common/src/cpu_time.rs)
- [src/config/diff.rs](src/config/diff.rs)
- [src/config/enrichment_table.rs](src/config/enrichment_table.rs)
- [src/config/sink.rs](src/config/sink.rs)
- [src/config/sink_validated.rs](src/config/sink_validated.rs)
- [src/config/source.rs](src/config/source.rs)
- [src/config/transform.rs](src/config/transform.rs)
- [src/config/unix.rs](src/config/unix.rs)
- [src/config/watcher.rs](src/config/watcher.rs)
- [src/lib.rs](src/lib.rs)
- [src/sinks/console/config.rs](src/sinks/console/config.rs)
- [src/sinks/console/mod.rs](src/sinks/console/mod.rs)
- [src/sinks/console/sink.rs](src/sinks/console/sink.rs)
- [src/sinks/util/adaptive_concurrency/tests.rs](src/sinks/util/adaptive_concurrency/tests.rs)
- [src/test_util/mod.rs](src/test_util/mod.rs)
- [src/topology/builder.rs](src/topology/builder.rs)
- [src/topology/controller.rs](src/topology/controller.rs)
- [src/topology/mod.rs](src/topology/mod.rs)
- [src/topology/running.rs](src/topology/running.rs)
- [src/topology/test/doesnt_reload.rs](src/topology/test/doesnt_reload.rs)
- [src/topology/test/mod.rs](src/topology/test/mod.rs)
- [src/topology/test/reload.rs](src/topology/test/reload.rs)
- [src/topology/test/source_finished.rs](src/topology/test/source_finished.rs)
- [src/topology/test/transient_state.rs](src/topology/test/transient_state.rs)
- [src/transforms/aws_ec2_metadata.rs](src/transforms/aws_ec2_metadata.rs)
- [src/transforms/throttle/rate_limiter.rs](src/transforms/throttle/rate_limiter.rs)
- [src/transforms/throttle/transform.rs](src/transforms/throttle/transform.rs)
- [website/cue/reference/components/generated/transforms.cue](website/cue/reference/components/generated/transforms.cue)
- [website/cue/reference/components/sinks/console.cue](website/cue/reference/components/sinks/console.cue)
- [website/cue/reference/components/transforms/aws_ec2_metadata.cue](website/cue/reference/components/transforms/aws_ec2_metadata.cue)

</details>



## Purpose and Scope

This page describes the topology-construction boundary: how `TopologyPiecesBuilder` and its internal `Builder` prepare component tasks, buffers, fanout channels, and shared runtime context for a topology. The available implementation excerpts show the builder’s state and the interfaces it connects to; they do not include the complete build methods, so details not visible in those excerpts are not inferred here. [src/topology/builder.rs:131-145]()

Sources: [src/topology/builder.rs:131-145]()

## Core Architecture

### Overview

`src/topology` separates construction from running a topology. Its public module exports `TopologyPieces`, `RunningTopology`, `TopologyController`, and `SharedTopologyController`; the builder module is the construction entry point. [src/topology/mod.rs:13-18] [src/topology/mod.rs:33-37]()

The internal `Builder` holds references to a configuration and its `ConfigDiff`, along with per-build maps for output control channels, tasks, buffers, component inputs, healthchecks, and detach triggers. It also carries a source shutdown coordinator, accumulated errors, extra context, and utilization state. [src/topology/builder.rs:131-145]()

The builder file also declares process-wide enrichment-table and VRL-metrics registries, plus startup-configured source-sender and ready-array capacities. An async mutex is documented as preventing topology builds and enrichment-table reloads from interleaving the registry’s load transition. [src/topology/builder.rs:73-88] [src/topology/builder.rs:90-120]()

### Topology Construction Overview

**Diagram: Construction state and runtime pieces**

```mermaid
graph TB
    Config["Config"]
    Diff["ConfigDiff"]
    Builder["Builder"]
    Registries["ENRICHMENT_TABLES and METRICS_STORAGE"]
    Inputs["inputs: ComponentKey to BufferSender and Inputs"]
    Outputs["outputs: OutputId to ControlMessage sender"]
    Buffers["buffers: ComponentKey to BuiltBuffer"]
    Tasks["tasks and healthchecks: ComponentKey to Task"]
    Shutdown["shutdown_coordinator: SourceShutdownCoordinator"]
    Utilization["utilization_emitter and utilization_registry"]
    Config --> Builder
    Diff --> Builder
    Builder --> Registries
    Builder --> Inputs
    Builder --> Outputs
    Builder --> Buffers
    Builder --> Tasks
    Builder --> Shutdown
    Builder --> Utilization
```

Sources: [src/topology/builder.rs:73-78] [src/topology/builder.rs:131-145]()

## `TopologyPiecesBuilder` and Construction State

The available excerpts establish that `TopologyPiecesBuilder` is defined in `src/topology/builder.rs` and imported by `RunningTopology`. They do not show its constructor or `build` implementation, so this page does not prescribe method signatures or an exact call sequence. [src/topology/running.rs:29-36]()

The internal `Builder` receives configuration and diff references, a map of existing or prepared buffers, extra context, and an optional utilization registry. When a registry is supplied, it is reused; otherwise, `Builder::new` creates a `UtilizationEmitter` and its registry. [src/topology/builder.rs:147-162]()

| Builder state | Role shown by the implementation |
|---|---|
| `config`, `diff` | References to the configuration being built and its diff. [src/topology/builder.rs:131-134]() |
| `shutdown_coordinator` | Source shutdown coordination state initialized for the build. [src/topology/builder.rs:133-134] [src/topology/builder.rs:163-168]() |
| `errors` | Accumulates build error strings. [src/topology/builder.rs:134-136]() |
| `outputs` | Maps `OutputId` to fanout control-message senders. [src/topology/builder.rs:136-138]() |
| `tasks`, `healthchecks` | Maps component keys to runnable `Task` values. [src/topology/builder.rs:137-141]() |
| `buffers`, `inputs` | Stores built buffers and component input senders together with input identifiers. [src/topology/builder.rs:138-140]() |
| `detach_triggers` | Stores per-component fanout detach triggers. [src/topology/builder.rs:140-142]() |
| `extra_context` | Shared context passed into the builder. [src/topology/builder.rs:142-144]() |
| utilization fields | Holds an emitter when newly created and the registry used for the build. [src/topology/builder.rs:142-144] [src/topology/builder.rs:155-162]() |

Sources: [src/topology/builder.rs:131-168]()

## Component Instantiation and Task Preparation

Construction connects component configuration types to runtime task and channel types. For example, `TransformOuter` carries transform inputs and an erased transform implementation, while `TransformContext` provides globals, enrichment tables, metrics storage, schema definitions, a merged input schema, schema options, and extra context to transform construction. [src/config/transform.rs:56-86] [src/config/transform.rs:129-159]()

`SinkOuter` similarly holds its declared inputs, buffer and healthcheck options, and erased sink configuration. Its `build` method uses retained validated state and delegates to the `DynValidatedSink` boundary to obtain a `VectorSink` and healthcheck future. This means sink validation state is retained from configuration compilation for later construction. [src/config/sink.rs:56-97] [src/config/sink.rs:103-125]()

The builder’s state distinguishes component tasks and healthcheck tasks by component key. The provided excerpts do not show the code that constructs source, transform, or sink tasks, nor the exact order in which those tasks are created. [src/topology/builder.rs:137-141]()

### From configuration entities to builder entities

**Diagram: Configuration types and builder runtime state**

```mermaid
flowchart LR
    TransformOuter["TransformOuter"]
    TransformContext["TransformContext"]
    SinkOuter["SinkOuter"]
    ValidatedSink["DynValidatedSink build_dyn"]
    Builder["Builder"]
    ComponentInputs["inputs: BufferSender and Inputs"]
    TaskMaps["tasks and healthchecks"]
    TransformOuter --> TransformContext
    TransformContext --> Builder
    SinkOuter --> ValidatedSink
    ValidatedSink --> Builder
    Builder --> ComponentInputs
    Builder --> TaskMaps
```

Sources: [src/config/transform.rs:56-86] [src/config/transform.rs:129-159] [src/config/sink.rs:56-97] [src/config/sink.rs:103-125] [src/topology/builder.rs:131-145]()

## Buffers, Inputs, and Output Control

The builder stores `BuiltBuffer` values by component key and separately stores component input senders together with `Inputs<OutputId>`. The topology module defines `BuiltBuffer` as a buffer sender paired with a mutex-protected optional receiver stream. [src/topology/builder.rs:138-140] [src/topology/mod.rs:44-49]()

Output control is tracked separately: `Builder.outputs` maps an `OutputId` to an unbounded sender of `fanout::ControlMessage`. The topology module re-exports the fanout types for internal topology use, while `RunningTopology` stores the resulting output control channels. [src/topology/builder.rs:136-138] [src/topology/mod.rs:10-10] [src/topology/running.rs:64-70]()

**Diagram: Buffer and fanout identifiers across construction and runtime**

```mermaid
flowchart LR
    BuiltBuffer["BuiltBuffer"]
    BufferSender["BufferSender EventArray"]
    BuilderInputs["Builder.inputs"]
    OutputId["OutputId"]
    ControlMessages["fanout::ControlMessage sender"]
    BuilderOutputs["Builder.outputs"]
    RunningInputs["RunningTopology.inputs"]
    RunningOutputs["RunningTopology.outputs"]
    BuiltBuffer --> BufferSender
    BufferSender --> BuilderInputs
    OutputId --> BuilderOutputs
    BuilderOutputs --> ControlMessages
    BuilderInputs --> RunningInputs
    ControlMessages --> RunningOutputs
```

Sources: [src/topology/mod.rs:10-10] [src/topology/mod.rs:44-49] [src/topology/builder.rs:136-140] [src/topology/running.rs:64-70]()

## Graph Validation and Type Checking

Transform and sink configuration carry input identifiers, and transform context includes schema definitions and a merged schema definition. These types provide the data required for schema-aware component construction, but the supplied excerpts do not show the topology builder’s graph-validation algorithm or its type-checking call sites. [src/config/transform.rs:56-66] [src/config/transform.rs:141-154] [src/config/sink.rs:56-67]()

The sink configuration’s validated state is populated during configuration compilation and retained so the topology builder can build the sink without re-validating it. This is a distinct validation boundary from any graph-level compatibility checks; the excerpts do not establish the specific graph errors or compatibility rules applied during topology construction. [src/config/sink.rs:88-97]()

Sources: [src/config/transform.rs:56-66] [src/config/transform.rs:141-154] [src/config/sink.rs:56-67] [src/config/sink.rs:88-97]()

## Acknowledgement and Shutdown Coordination

The builder includes a `SourceShutdownCoordinator`, and `RunningTopology` retains one for the running topology. `RunningTopology::sources_finished` returns the coordinator’s shutdown tripwire, while its shutdown documentation describes signaling sources and waiting for source, transform, and sink tasks to finish. [src/topology/builder.rs:133-134] [src/topology/running.rs:71-75] [src/topology/running.rs:141-168]()

These excerpts establish shutdown coordination and task-lifecycle relationships, but do not show the acknowledgement configuration, per-event finalizer handling, or the implementation that propagates acknowledgements through buffers and fanouts. Those mechanics are outside the code shown here. [src/topology/builder.rs:133-134] [src/topology/running.rs:141-168]()

Sources: [src/topology/builder.rs:133-134] [src/topology/running.rs:71-75] [src/topology/running.rs:141-168]()

## Integration with `RunningTopology`

`RunningTopology` stores the constructed input senders, output control channels, source tasks, other component tasks, shutdown coordinator, and detach triggers. Its constructor initializes these collections and creates a tap watch channel. [src/topology/running.rs:63-87] [src/topology/running.rs:89-115]()

The topology module’s `take_healthchecks` helper selects healthchecks for sinks in the diff’s changed or added sets and removes them from `TopologyPieces`. This is a concrete handoff from built topology pieces to runtime management. [src/topology/mod.rs:51-59]()

**Diagram: Builder and runtime entity relationship**

```mermaid
flowchart LR
    TopologyPiecesBuilder["TopologyPiecesBuilder"]
    Builder["Builder"]
    TopologyPieces["TopologyPieces"]
    TakeHealthchecks["take_healthchecks"]
    RunningTopology["RunningTopology"]
    Config["Config and ConfigDiff"]
    Config --> TopologyPiecesBuilder
    TopologyPiecesBuilder --> Builder
    Builder --> TopologyPieces
    TopologyPieces --> TakeHealthchecks
    TopologyPieces --> RunningTopology
```

Sources: [src/topology/running.rs:29-36] [src/topology/mod.rs:33-37] [src/topology/mod.rs:51-59]()

## Summary

The visible construction code centers on `Builder`, which holds configuration and diff references alongside component inputs, buffers, output control senders, tasks, healthchecks, shutdown coordination, extra context, and utilization state. [src/topology/builder.rs:131-145]()

Transform and sink configuration expose construction inputs and context; sinks retain validated state for the later `DynValidatedSink` build boundary. The runtime topology then holds task and channel state, and uses `SourceShutdownCoordinator` to observe source completion and coordinate shutdown. [src/config/transform.rs:56-86] [src/config/transform.rs:129-159] [src/config/sink.rs:88-125] [src/topology/running.rs:63-75] [src/topology/running.rs:141-168]()

The provided excerpts do not expose the builder’s complete build sequence, graph-validation implementation, or event-level acknowledgement propagation, so those behaviors are deliberately not specified here. [src/topology/builder.rs:131-145]()

Sources: [src/topology/builder.rs:131-145] [src/config/transform.rs:56-86] [src/config/transform.rs:129-159] [src/config/sink.rs:88-125] [src/topology/running.rs:63-75] [src/topology/running.rs:141-168]()

---

# Page: Runtime Management and Hot Reloading

# Runtime Management and Hot Reloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/diff.rs](src/config/diff.rs)
- [src/config/enrichment_table.rs](src/config/enrichment_table.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/lib.rs](src/lib.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/sinks/console/config.rs](src/sinks/console/config.rs)
- [src/sinks/console/mod.rs](src/sinks/console/mod.rs)
- [src/sinks/console/sink.rs](src/sinks/console/sink.rs)
- [src/sinks/util/adaptive_concurrency/tests.rs](src/sinks/util/adaptive_concurrency/tests.rs)
- [src/test_util/mod.rs](src/test_util/mod.rs)
- [src/topology/builder.rs](src/topology/builder.rs)
- [src/topology/controller.rs](src/topology/controller.rs)
- [src/topology/mod.rs](src/topology/mod.rs)
- [src/topology/running.rs](src/topology/running.rs)
- [src/topology/test/doesnt_reload.rs](src/topology/test/doesnt_reload.rs)
- [src/topology/test/mod.rs](src/topology/test/mod.rs)
- [src/topology/test/reload.rs](src/topology/test/reload.rs)
- [src/topology/test/source_finished.rs](src/topology/test/source_finished.rs)
- [src/topology/test/transient_state.rs](src/topology/test/transient_state.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)
- [website/cue/reference/components/sinks/console.cue](website/cue/reference/components/sinks/console.cue)

</details>



## Purpose and scope

This page documents the runtime structures and behaviors visible in the supplied code: `RunningTopology`, its shutdown entry point, application startup of the initial topology, and the utilization state carried into topology builds. The supplied excerpts do not include the implementations of `TopologyController`, signal dispatch, the reload phases, or utilization measurement and emission; those behaviors are therefore not detailed here. Sources: [src/topology/running.rs:63-87](), [src/topology/running.rs:152-168](), [src/app.rs:49-63](), [src/app.rs:104-125](), [src/topology/builder.rs:131-145]()

---

## Overview

`RunningTopology` represents a running pipeline. It stores component input senders, output control channels, task handles, shutdown coordination, the active `Config`, and optional utilization-related state. `ApplicationConfig::from_config` creates the initial topology by calling `RunningTopology::start_init_validated`; `ApplicationConfig` retains the resulting topology and a `ShutdownErrorReceiver`. Sources: [src/topology/running.rs:63-87](), [src/app.rs:49-57](), [src/app.rs:104-125]()

The visible runtime structure includes APIs for observing source completion and stopping the topology. The exact reload orchestration and signal-to-reload flow are not present in the supplied excerpts. Sources: [src/topology/running.rs:141-168]()

### Runtime entities: natural-language roles and code names

The diagram connects the runtime concepts to identifiers that can be searched in the code. It shows only relationships supported by the supplied excerpts. Sources: [src/app.rs:49-63](), [src/app.rs:104-125](), [src/topology/running.rs:63-87](), [src/topology/running.rs:133-139]()

```mermaid
flowchart LR
  app["ApplicationConfig"]
  startup["RunningTopology::start_init_validated"]
  topology["RunningTopology"]
  config["Config"]
  shutdown_rx["ShutdownErrorReceiver"]
  watch["RunningTopology::watch"]
  tap_resource["TapResource"]
  utilization["UtilizationRegistry"]

  app --> startup
  startup --> topology
  startup --> shutdown_rx
  topology --> config
  topology --> watch
  watch --> tap_resource
  topology --> utilization
```

Sources: [src/app.rs:49-57](), [src/app.rs:104-125](), [src/topology/running.rs:63-87](), [src/topology/running.rs:133-139]()

---

## Core Runtime Structures

### `RunningTopology`

`RunningTopology` owns the state needed to represent and operate a live topology. Its fields include component input senders (`inputs`), output control channels (`outputs`), source and component task handles, shutdown coordination, detach triggers, the active configuration, a shutdown-error sender, and a watch channel for topology observations. It also holds optional utilization and metrics task state, a pending reload set, sink-confinement gauges, and an orphaned disk-buffer scanner. Sources: [src/topology/running.rs:63-87]()

| Field | Role |
|---|---|
| `config` | The `Config` representing this running topology. `config()` provides a reference to it. [src/topology/running.rs:75-75](), [src/topology/running.rs:118-122]() |
| `inputs` | Component-keyed `BufferSender<EventArray>` values. [src/topology/running.rs:64-65]() |
| `outputs` | `OutputId`-keyed output control channels. [src/topology/running.rs:66-68]() |
| `source_tasks`, `tasks` | Handles for source tasks and other component tasks. [src/topology/running.rs:71-72]() |
| `shutdown_coordinator` | Used by `sources_finished()` to expose a future that completes when the topology’s sources have finished. [src/topology/running.rs:73-73](), [src/topology/running.rs:141-150]() |
| `detach_triggers` | Component-keyed disabled triggers retained by the topology. [src/topology/running.rs:74-74]() |
| `abort_tx` | An unbounded sender for `ShutdownError` values. [src/topology/running.rs:75-76]() |
| `watch` | A `TapResource` watch channel; `watch()` clones its receiver for observers. [src/topology/running.rs:77-77](), [src/topology/running.rs:133-139]() |
| `graceful_shutdown_duration` | Optional shutdown duration copied from the configuration when the topology is created. [src/topology/running.rs:78-78](), [src/topology/running.rs:89-115]() |
| `utilization_registry` | Optional registry stored with the topology. [src/topology/running.rs:79-79]() |
| `utilization_task`, `utilization_task_shutdown_trigger` | Optional utilization task and its shutdown trigger. [src/topology/running.rs:80-81]() |
| `metrics_task`, `metrics_task_shutdown_trigger` | Optional metrics task and its shutdown trigger. [src/topology/running.rs:82-83]() |
| `pending_reload` | Optional set of component keys accumulated for reload. [src/topology/running.rs:84-84](), [src/topology/running.rs:124-131]() |

`RunningTopology::new` initializes the maps and sets, creates the `TapResource` watch channel with a default value, copies `graceful_shutdown_duration` from `Config`, and initializes the optional utilization and metrics state to `None`. Sources: [src/topology/running.rs:89-115]()

`extend_reload_set` initializes `pending_reload` if absent; otherwise it extends the existing set with the supplied component keys. This establishes how the pending set is accumulated, but the supplied excerpt does not show where it is consumed. Sources: [src/topology/running.rs:124-131]()

### `TopologyController` and application ownership

The application module imports `TopologyController` and `SharedTopologyController` from `crate::topology`, but the supplied excerpt does not show their definitions or method implementations. It is therefore possible to identify these as runtime-facing topology types in the application’s dependency surface, but not to document their locking, reload behavior, API-server lifecycle, or shutdown orchestration from the available code. Sources: [src/app.rs:35-40]()

`ApplicationConfig` contains the initial `RunningTopology`, its `ShutdownErrorReceiver`, and a vector of internal topologies. `Application` in turn contains `RootOpts`, `ApplicationConfig`, and a `SignalPair`. The supplied lines establish these ownership relationships, but do not show how the signal pair is dispatched or how a controller is constructed. Sources: [src/app.rs:49-63]()

### Runtime ownership and code entities

This diagram maps application startup and ownership to concrete identifiers. The call from `ApplicationConfig::from_config` to `RunningTopology::start_init_validated` is visible; controller interactions and signal handling are intentionally omitted because their implementations are not included in the supplied excerpts. Sources: [src/app.rs:49-63](), [src/app.rs:104-125]()

```mermaid
flowchart TD
  application["Application"]
  opts["RootOpts"]
  app_config["ApplicationConfig"]
  signal_pair["SignalPair"]
  initial_config["Config"]
  start_init["RunningTopology::start_init_validated"]
  running["RunningTopology"]
  shutdown_receiver["ShutdownErrorReceiver"]
  internal["internal_topologies"]

  application --> opts
  application --> app_config
  application --> signal_pair
  app_config --> initial_config
  app_config --> start_init
  start_init --> running
  start_init --> shutdown_receiver
  app_config --> internal
```

Sources: [src/app.rs:49-63](), [src/app.rs:104-125]()

---

## Signal Handling and Event Loop Integration

`Application` stores a `SignalPair`, and `ApplicationConfig::from_opts` accepts a mutable `SignalHandler` while loading configuration. These signatures show that signal-related state participates in application initialization. The supplied excerpts do not include the signal definitions, platform-specific signal mappings, or the event loop that handles reload and shutdown requests; specific signal names and effects cannot be established here. Sources: [src/app.rs:59-63](), [src/app.rs:70-97]()

The initial configuration path derives a graceful-shutdown duration from `RootOpts`: unless `no_graceful_shutdown_limit` is set, the configured seconds are converted to `Duration` and passed into `load_configs`. Sources: [src/app.rs:70-97]()

Sources: [src/app.rs:59-63](), [src/app.rs:70-97]()

---

## Hot Reload Process and Lifecycle

The supplied code shows two pieces of reload-related state: `RunningTopology::pending_reload` and `extend_reload_set`, which accumulates component keys. It also shows the builder’s ability to reuse an existing `UtilizationRegistry` when one is supplied. The excerpts do not show the reload driver, configuration diff application, component shutdown/rebuild ordering, healthcheck path, rollback behavior, or the `TopologyController` implementation. Sources: [src/topology/running.rs:84-84](), [src/topology/running.rs:124-131](), [src/topology/builder.rs:131-162]()

### Reload state visible in the excerpts

| Mechanism | What the supplied code establishes |
|---|---|
| Pending reload set | An optional `HashSet<ComponentKey>` stored on `RunningTopology`. [src/topology/running.rs:84-84]() |
| Accumulation | `extend_reload_set` creates the set when absent and extends it when present. [src/topology/running.rs:124-131]() |
| Build-time utilization registry | `Builder::new` reuses a supplied `UtilizationRegistry`; without one, it creates a new `UtilizationEmitter` and registry. [src/topology/builder.rs:131-162]() |

No reload sequence diagram is included because the provided excerpts do not show the calls that would establish phase ordering.

Sources: [src/topology/running.rs:84-84](), [src/topology/running.rs:124-131](), [src/topology/builder.rs:131-162]()

---

## Graceful Shutdown

`RunningTopology::stop(self)` consumes the topology and returns a future whose output is a boolean. Its documented contract says the future resolves to `true` if all components finish before the graceful-shutdown deadline, or `false` if any component must be forcefully killed. The method’s implementation after its opening lines is not included in the supplied excerpt, so the detailed shutdown ordering and timeout mechanics cannot be described here. Sources: [src/topology/running.rs:152-168]()

`RunningTopology::sources_finished()` returns a boxed future based on the source shutdown coordinator’s shutdown tripwire. Its documentation describes this future as completing once all sources have finished, allowing a caller to wait for or detect that sources are no longer producing. Sources: [src/topology/running.rs:141-150]()

The configuration carries an optional `graceful_shutdown_duration`, and `RunningTopology::new` copies it into the running instance. `ApplicationConfig::from_opts` derives this setting from the CLI options and passes it into configuration loading. Sources: [src/config/mod.rs:154-168](), [src/topology/running.rs:89-115](), [src/app.rs:70-97]()

### Shutdown API flow

This diagram shows only the documented interfaces: source completion can be awaited separately, and `stop` consumes the topology and returns a completion future. Sources: [src/topology/running.rs:141-168]()

```mermaid
flowchart TD
  topology["RunningTopology"]
  sources_finished["RunningTopology::sources_finished"]
  coordinator["SourceShutdownCoordinator::shutdown_tripwire"]
  stop["RunningTopology::stop"]
  stop_future["Future<Output = bool>"]
  deadline["graceful_shutdown_duration"]

  topology --> sources_finished
  sources_finished --> coordinator
  topology --> stop
  stop --> stop_future
  topology --> deadline
```

Sources: [src/topology/running.rs:141-168]()

---

## Utilization Tracking

`RunningTopology` stores an optional `UtilizationRegistry`, an optional utilization task handle, and an optional trigger for shutting down that task. These fields establish that utilization state can be associated with a topology; the supplied excerpts do not show how utilization is measured, emitted, or stopped. Sources: [src/topology/running.rs:79-81]()

At build time, `Builder::new` accepts an optional registry. If present, it stores and reuses that registry without creating an emitter. If absent, it calls `UtilizationEmitter::new()` and stores both the emitter and the returned registry. The supplied builder excerpt does not show how the emitter is attached to components or how measurements are produced. Sources: [src/topology/builder.rs:131-162]()

| Runtime/build state | Meaning established by the code |
|---|---|
| `RunningTopology::utilization_registry` | Optional utilization registry retained by the running topology. [src/topology/running.rs:79-79]() |
| `RunningTopology::utilization_task` | Optional task handle associated with utilization. [src/topology/running.rs:80-80]() |
| `RunningTopology::utilization_task_shutdown_trigger` | Optional trigger associated with shutting down the utilization task. [src/topology/running.rs:81-81]() |
| `Builder::new(..., utilization_registry)` | Reuses a supplied registry, or creates an emitter and registry when none is supplied. [src/topology/builder.rs:147-162]() |

Sources: [src/topology/running.rs:79-81](), [src/topology/builder.rs:131-162]()

---

## Summary of Key Functions and Workflow

| Function or type | Location | Role established by the supplied code |
|---|---|---|
| `RunningTopology::new` | `src/topology/running.rs` | Initializes runtime state, including a watch channel and optional utilization/metrics state. [src/topology/running.rs:89-115]() |
| `RunningTopology::config` | `src/topology/running.rs` | Returns the configuration representing the running topology. [src/topology/running.rs:118-122]() |
| `RunningTopology::extend_reload_set` | `src/topology/running.rs` | Initializes or extends the pending set of component keys. [src/topology/running.rs:124-131]() |
| `RunningTopology::watch` | `src/topology/running.rs` | Clones the receiver used to observe topology changes for tap-related consumers. [src/topology/running.rs:133-139]() |
| `RunningTopology::sources_finished` | `src/topology/running.rs` | Returns a future that completes when the topology’s sources have finished. [src/topology/running.rs:141-150]() |
| `RunningTopology::stop` | `src/topology/running.rs` | Consumes the topology and returns a future indicating whether shutdown completed before the deadline. [src/topology/running.rs:152-168]() |
| `ApplicationConfig::from_config` | `src/app.rs` | Starts an initial validated topology and stores it with its shutdown-error receiver. [src/app.rs:104-125]() |
| `Builder::new` | `src/topology/builder.rs` | Reuses a supplied utilization registry or creates a new emitter and registry. [src/topology/builder.rs:147-162]() |

### Bridging diagram: reload-related concepts and code entities

Only the pending reload set and builder registry behavior are shown in the supplied code; the diagram does not assert a reload phase sequence. Sources: [src/topology/running.rs:84-84](), [src/topology/running.rs:124-131](), [src/topology/builder.rs:147-162]()

```mermaid
flowchart LR
  request["Component keys to reload"]
  method["RunningTopology::extend_reload_set"]
  pending["RunningTopology::pending_reload"]
  build["Builder::new"]
  reuse["Supplied UtilizationRegistry"]
  create["UtilizationEmitter::new"]
  registry["UtilizationRegistry"]

  request --> method
  method --> pending
  build --> reuse
  build --> create
  reuse --> registry
  create --> registry
```

Sources: [src/topology/running.rs:84-84](), [src/topology/running.rs:124-131](), [src/topology/builder.rs:147-162]()

Sources: [src/topology/running.rs:63-168](), [src/topology/builder.rs:131-162](), [src/app.rs:49-125]()

---

# Page: Event Processing

# Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)

</details>



## Purpose and scope

Vector’s event-processing layer provides the shared data model and interfaces used to represent logs, metrics, and traces. This parent page outlines how event representation, metadata, VRL, schemas, buffering, acknowledgements, internal telemetry, fanout, and codecs fit into the pipeline. For detailed implementation notes, see the linked child pages. [lib/vector-core/src/event/mod.rs:54-61]()

Sources: [lib/vector-core/src/event/mod.rs:54-61]()

---

## Core Event Types and Data Model

The `Event` enum has three variants: `Log(LogEvent)`, `Metric(Metric)`, and `Trace(TraceEvent)`. A `LogEvent` stores its fields in an `Arc`-wrapped value and provides separate access to `EventMetadata`; a `TraceEvent` wraps a `LogEvent`. The event module also exports shared types such as `Metric`, `MetricKind`, `MetricValue`, `EventFinalizers`, and `BatchNotifier`. [lib/vector-core/src/event/mod.rs:5-25,54-61](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/trace.rs:17-20]()

`EventMetadata` carries processing context alongside event data. Its fields include source and upstream identifiers, an optional schema definition, secrets, finalizers, and other metadata. For details on event variants, metadata, and lifecycle, see [Event Data Model](#3.1). [lib/vector-core/src/event/metadata.rs:62-74,76-113]()

### Code Entities Overview

```mermaid
graph TB
    Event["Event"]
    LogEvent["LogEvent"]
    Metric["Metric"]
    TraceEvent["TraceEvent"]
    EventMetadata["EventMetadata"]
    Inner["Inner"]
    Value["Value"]

    Event --> LogEvent
    Event --> Metric
    Event --> TraceEvent
    LogEvent --> Inner
    Inner --> Value
    LogEvent --> EventMetadata
    TraceEvent --> LogEvent
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/log_event.rs:53-74,157-164](), [lib/vector-core/src/event/trace.rs:17-20](), [lib/vector-core/src/event/metadata.rs:62-74]()

For details on the event variants, metadata, and lifecycle, see [Event Data Model](#3.1).

---

## Buffering and Flow Control

Buffers and flow-control mechanisms regulate how events move between components. Their implementation details—including queue capacity, full-buffer policies, memory and disk buffers, and backpressure—are covered in [Buffering and Flow Control](#3.2).

Sources: [lib/vector-core/src/lib.rs:21-41]()

---

## VRL Integration with Events

`VrlTarget` adapts `Event` values for VRL execution, representing logs, metrics, and traces as VRL targets. It can convert the resulting target back into events; in some cases, a VRL result can expand into multiple events. Metric targets also carry a tag mode, and `VrlTarget::new` precomputes metric values for fields accessed by a program. [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

The `remap` transform configures VRL programs and their error and abort handling, including whether dropped events are rerouted. VRL conditions compile programs and execute them against events through `VrlTarget`. For runtime, error-handling, and tooling details, see [VRL Integration](#3.3). [src/transforms/remap.rs:52-70,113-152](), [src/conditions/vrl.rs:35-82,91-108]()

### VRL to Event Adaptation

```mermaid
graph LR
    Event["Event"]
    VrlTarget["VrlTarget"]
    ProgramInfo["ProgramInfo"]
    TargetEvents["TargetEvents"]

    Event -->|"VrlTarget::new"| VrlTarget
    ProgramInfo -->|"metric field precomputation"| VrlTarget
    VrlTarget -->|"into_events"| TargetEvents
```

Sources: [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

For details on VRL integration, runtime execution, error handling, and related tooling, see [VRL Integration](#3.3).

---

## Schema System and Type Tracking

Schema-related processing connects event shape information with component behavior. `EventMetadata` includes an optional `schema::Definition`, documented as describing event shape and semantic meaning for logs. `VrlTarget` also exposes a schema-adjustment function associated with converting VRL targets back into events. [lib/vector-core/src/event/metadata.rs:104-113](), [lib/vector-core/src/event/vrl_target.rs:153-164]()

For details on `Definition`, `TypeState`, `LogNamespace`, type inference, and schema propagation, see [Schema System](#3.4).

### Schema Associations

```mermaid
graph LR
    LogEvent["LogEvent"]
    EventMetadata["EventMetadata"]
    Definition["schema::Definition"]
    VrlTarget["VrlTarget"]
    IntoEvents["VrlTarget::into_events"]

    LogEvent --> EventMetadata
    EventMetadata --> Definition
    VrlTarget --> IntoEvents
```

Sources: [lib/vector-core/src/event/metadata.rs:98-113](), [lib/vector-core/src/event/vrl_target.rs:153-170]()

---

## Acknowledgements and Event Finalization

The event module exports finalization types including `EventFinalizer`, `EventFinalizers`, `BatchNotifier`, and `BatchStatus`. `Event` implements finalizer extraction and merging by dispatching to the contained log, metric, or trace. For acknowledgement flow and delivery guarantees, see [Acknowledgements and Finalization](#3.5). [lib/vector-core/src/event/mod.rs:5-8,89-106]()

Sources: [lib/vector-core/src/event/mod.rs:5-8,89-106]()

---

## Internal Events and Metrics

Vector Core exposes modules for metrics and related functionality, and the event model includes event-count and tagging interfaces. The internal-events and metrics child page covers how component-boundary telemetry is emitted and exposed. [lib/vector-core/src/lib.rs:21-41](), [lib/vector-core/src/event/mod.rs:109-117]()

Sources: [lib/vector-core/src/lib.rs:21-41](), [lib/vector-core/src/event/mod.rs:109-117]()

See [Internal Events and Metrics](#3.6) for details.

---

## Fanout and Event Distribution

Vector Core exposes a `fanout` module as part of its shared library surface. The fanout child page documents event distribution, control messages, and topology changes. [lib/vector-core/src/lib.rs:21-25]()

Sources: [lib/vector-core/src/lib.rs:21-25]()

For details, see [Fanout and Event Distribution](#3.7).

---

## Codecs: Encoding and Decoding

The shared `vector-lib` library re-exports `codecs`, making codec functionality available through that library’s public API. Codec framing, supported formats, and decompression are covered in [Codecs: Encoding and Decoding](#3.8). [lib/vector-lib/src/lib.rs:1-2]()

Sources: [lib/vector-lib/src/lib.rs:1-2]()

---

## Event Processing Path

At a high level, events use the common `Event` representation as they pass through the system. Components can use VRL through `VrlTarget`, while event metadata carries context such as source identifiers and optional schema information. Buffering, acknowledgement, and distribution are separate pipeline concerns documented in their respective child pages. [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/metadata.rs:92-113](), [lib/vector-core/src/event/vrl_target.rs:127-170]()

```mermaid
graph LR
    Source["Source"]
    Event["Event"]
    Buffer["Buffering"]
    Transform["Transform"]
    VrlTarget["VrlTarget"]
    Fanout["Fanout"]
    Sink["Sink"]

    Source --> Event
    Event --> Buffer
    Buffer --> Transform
    Transform --> VrlTarget
    VrlTarget --> Transform
    Transform --> Fanout
    Fanout --> Sink
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:127-170](), [lib/vector-core/src/lib.rs:21-41]()

---

## Summary

Vector’s shared event model represents logs, metrics, and traces through `Event`, with `EventMetadata` carrying associated processing context. VRL adapts events through `VrlTarget`; schemas and finalizers are represented in the event system, while buffering, telemetry, fanout, and codecs have dedicated subsystem coverage. [lib/vector-core/src/event/mod.rs:5-25,54-61,89-106](), [lib/vector-core/src/event/metadata.rs:62-74,92-113](), [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

Sources: [lib/vector-core/src/event/mod.rs:5-25,54-61,89-106](), [lib/vector-core/src/event/metadata.rs:62-74,92-113](), [lib/vector-core/src/event/vrl_target.rs:60-79,127-170]()

Child pages:

- [Event Data Model](#3.1)
- [Buffering and Flow Control](#3.2)
- [VRL Integration](#3.3)
- [Schema System](#3.4)
- [Acknowledgements and Finalization](#3.5)
- [Internal Events and Metrics](#3.6)
- [Fanout and Event Distribution](#3.7)
- [Codecs: Encoding and Decoding](#3.8)

---

# Page: Event Data Model

# Event Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/codecs/tests/native_json.rs](lib/codecs/tests/native_json.rs)
- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/metric/mod.rs](lib/vector-core/src/event/metric/mod.rs)
- [lib/vector-core/src/event/metric/series.rs](lib/vector-core/src/event/metric/series.rs)
- [lib/vector-core/src/event/metric/tags.rs](lib/vector-core/src/event/metric/tags.rs)
- [lib/vector-core/src/event/metric/value.rs](lib/vector-core/src/event/metric/value.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/mod.rs](lib/vector-core/src/metrics/mod.rs)
- [lib/vector-core/src/metrics/recorder.rs](lib/vector-core/src/metrics/recorder.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/sinks/util/buffer/json.rs](src/sinks/util/buffer/json.rs)
- [src/sinks/util/buffer/metrics/mod.rs](src/sinks/util/buffer/metrics/mod.rs)
- [src/sinks/util/buffer/metrics/normalize.rs](src/sinks/util/buffer/metrics/normalize.rs)
- [src/sinks/util/buffer/metrics/split.rs](src/sinks/util/buffer/metrics/split.rs)
- [src/sinks/util/buffer/mod.rs](src/sinks/util/buffer/mod.rs)
- [src/sinks/util/buffer/vec.rs](src/sinks/util/buffer/vec.rs)
- [src/sources/apache_metrics/parser.rs](src/sources/apache_metrics/parser.rs)
- [src/sources/internal_metrics/delta.rs](src/sources/internal_metrics/delta.rs)
- [src/sources/internal_metrics/mod.rs](src/sources/internal_metrics/mod.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)
- [website/content/en/deprecations/enacted/internal-metrics-cardinality-total-metric.md](website/content/en/deprecations/enacted/internal-metrics-cardinality-total-metric.md)
- [website/cue/reference/components/sources/generated/internal_metrics.cue](website/cue/reference/components/sources/generated/internal_metrics.cue)
- [website/cue/reference/components/sources/generated/static_metrics.cue](website/cue/reference/components/sources/generated/static_metrics.cue)
- [website/generated/example-configs/sources/internal_metrics/advanced.yaml](website/generated/example-configs/sources/internal_metrics/advanced.yaml)

</details>



## Purpose and scope

This page describes Vector’s core event types—`Event::Log`, `Event::Metric`, and `Event::Trace`—and the structures they carry. It covers log storage and namespaces, shared event metadata, metric structure and value variants, and the event-level finalizer interfaces used in processing. [lib/vector-core/src/event/mod.rs:52-61]()

Sources: [lib/vector-core/src/event/mod.rs:52-61]()

---

## Event Type Hierarchy

Vector’s `Event` enum is the common representation for logs, metrics, and traces. Its variants hold `LogEvent`, `Metric`, or `TraceEvent`, respectively. [lib/vector-core/src/event/mod.rs:54-61]()

- `LogEvent` stores a value and `EventMetadata`. [lib/vector-core/src/event/log_event.rs:157-164]()
- `Metric` stores a metric series, metric data, and `EventMetadata`. [lib/vector-core/src/event/metric/mod.rs:53-66]()
- `TraceEvent` is a distinct event type in the event module. [lib/vector-core/src/event/mod.rs:17-18]()

### Event enum and variants

`Event` derives serialization and deserialization with snake-case variant names. It also provides variant-specific accessors and conversions, including `as_log()`, `as_metric()`, and fallible conversions such as `try_into_log()`. The `as_*` and `into_*` methods panic for a mismatched variant; the `try_into_*` methods return `None`. [lib/vector-core/src/event/mod.rs:54-61]()[lib/vector-core/src/event/mod.rs:119-213]()

### Diagram: Event variants and their core structures

```mermaid
graph TB
    Event["Event"]
    Event --> LogVariant["Event::Log"]
    Event --> MetricVariant["Event::Metric"]
    Event --> TraceVariant["Event::Trace"]
    LogVariant --> LogEvent["LogEvent"]
    MetricVariant --> Metric["Metric"]
    TraceVariant --> TraceEvent["TraceEvent"]
    LogEvent --> LogInner["Arc<Inner>"]
    LogEvent --> LogMetadata["EventMetadata"]
    Metric --> MetricSeries["MetricSeries"]
    Metric --> MetricData["MetricData"]
    Metric --> MetricMetadata["EventMetadata"]
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/metric/mod.rs:53-66]()

### Type coercion methods

Use the access method matching the event type when the variant is known. For example, `as_log()` borrows the contained `LogEvent`, `into_log()` consumes the event, and `try_into_log()` returns an `Option`. Corresponding metric methods are provided as well. [lib/vector-core/src/event/mod.rs:119-213]()

Sources: [lib/vector-core/src/event/mod.rs:119-213]()

---

## LogEvent Structure

### Internal representation and copy-on-write

`LogEvent` contains an `Arc<Inner>` and an `EventMetadata` value. `Inner` stores the event’s `fields` as a VRL `Value`, together with atomic caches for allocated byte size and estimated JSON-encoded size. [lib/vector-core/src/event/log_event.rs:53-63]()[lib/vector-core/src/event/log_event.rs:157-164]()

`value()` returns a shared reference to the fields. `value_mut()` uses `Arc::make_mut` to obtain mutable access and invalidates the size caches before returning the fields. This supports sharing the inner data until mutation requires a private copy. [lib/vector-core/src/event/log_event.rs:186-204]()

A default `Inner` initializes its fields as an empty object; its size caches start empty. [lib/vector-core/src/event/log_event.rs:130-139]()

### Diagram: LogEvent storage and mutation

```mermaid
graph LR
    LogEvent["LogEvent"]
    LogEvent --> InnerArc["inner: Arc<Inner>"]
    LogEvent --> Metadata["metadata: EventMetadata"]
    InnerArc --> Fields["fields: Value"]
    InnerArc --> SizeCache["size_cache"]
    InnerArc --> JsonCache["json_encoded_size_cache"]
    ValueCall["value()"] --> Fields
    MutableCall["value_mut()"] --> MakeMut["Arc::make_mut"]
    MakeMut --> Invalidate["invalidate size caches"]
    Invalidate --> Fields
```

Sources: [lib/vector-core/src/event/log_event.rs:53-74](), [lib/vector-core/src/event/log_event.rs:130-139](), [lib/vector-core/src/event/log_event.rs:157-204]()

### API highlights

| API | Role |
|---|---|
| `value()` | Returns a shared reference to the event value. [lib/vector-core/src/event/log_event.rs:186-188]() |
| `value_mut()` | Makes the inner value mutable through `Arc::make_mut` and invalidates the caches. [lib/vector-core/src/event/log_event.rs:190-196]() |
| `metadata()` / `metadata_mut()` | Borrow the event metadata immutably or mutably. [lib/vector-core/src/event/log_event.rs:198-204]() |
| `from_str_legacy()` | Creates a legacy log event, inserts the message using the configured message path, and inserts the current time when a timestamp path is configured. [lib/vector-core/src/event/log_event.rs:166-178]() |
| `from_bytes_legacy()` | Converts bytes lossily to a string and delegates to `from_str_legacy()`. [lib/vector-core/src/event/log_event.rs:180-184]() |
| `namespace()` | Returns `Vector` when the `vector` metadata path is present; otherwise returns `Legacy`. [lib/vector-core/src/event/log_event.rs:206-215]() |

Sources: [lib/vector-core/src/event/log_event.rs:166-215]()

### Log namespaces

`LogEvent::namespace()` detects the runtime namespace by checking whether the event contains the `vector` metadata path. The check returns `LogNamespace::Vector` when present and `LogNamespace::Legacy` otherwise. [lib/vector-core/src/event/log_event.rs:206-215]()

Sources: [lib/vector-core/src/event/log_event.rs:206-215]()

---

## Metric Structure

A `Metric` contains a `MetricSeries`, a `MetricData`, and `EventMetadata`. Its constructor initializes the series name and tags, time fields, kind, value, and metadata. [lib/vector-core/src/event/metric/mod.rs:53-99]()

### Metric components

| Component | Role |
|---|---|
| `MetricSeries` | Identifies the metric series, including its name and optional tags. [lib/vector-core/src/event/metric/mod.rs:167-174]() |
| `MetricData` | Holds metric data; the constructor initializes its timestamp, interval, kind, and value. [lib/vector-core/src/event/metric/mod.rs:89-99]() |
| `EventMetadata` | Stores the metric’s internal event metadata. [lib/vector-core/src/event/metric/mod.rs:63-66]() |

The API provides builder-style methods such as `with_name`, `with_namespace`, `with_timestamp`, `with_interval_ms`, `with_tags`, and `with_value`. [lib/vector-core/src/event/metric/mod.rs:101-165]()

Sources: [lib/vector-core/src/event/metric/mod.rs:53-99](), [lib/vector-core/src/event/metric/mod.rs:101-179]()

### Metric values and kinds

`Metric` stores its value as a `MetricValue`; the metric kind is a separate field in `MetricData`. The protobuf conversion code shown here handles counter, gauge, set, distribution, aggregated-histogram, and aggregated-summary payloads. This conversion code is a wire-format mapping; it should not be read as a complete definition of every internal metric value variant. [lib/vector-core/src/event/metric/mod.rs:89-99]()[lib/vector-core/src/event/proto.rs:155-196]()

| Protobuf value handled by conversion | Internal mapping shown |
|---|---|
| Counter | `MetricValue::Counter` [lib/vector-core/src/event/proto.rs:155-163]() |
| Gauge | `MetricValue::Gauge` [lib/vector-core/src/event/proto.rs:161-165]() |
| Set | `MetricValue::Set` [lib/vector-core/src/event/proto.rs:165-167]() |
| Distribution | `MetricValue::Distribution` [lib/vector-core/src/event/proto.rs:168-175]() |
| Aggregated histogram | `MetricValue::AggregatedHistogram` [lib/vector-core/src/event/proto.rs:176-195]() |
| Aggregated summary | Conversion begins at the end of the provided excerpt. [lib/vector-core/src/event/proto.rs:196-196]() |

Sources: [lib/vector-core/src/event/metric/mod.rs:89-99](), [lib/vector-core/src/event/proto.rs:155-196]()

### Metric tags and VRL representation

Metric tags are represented by `MetricTags`. `MetricTagMode` controls how tags are presented to and accepted from VRL or Lua: `Single` exposes scalar values, `Full` exposes arrays, and `Auto` follows the underlying single- or multi-value shape. [lib/vector-core/src/event/metric/mod.rs:28-38]()[lib/vector-core/src/event/vrl_target.rs:38-57]()

When `VrlTarget::new` receives a metric, it computes a VRL `Value` for the metric fields accessed by the program and stores it alongside the metric and selected tag mode. [lib/vector-core/src/event/vrl_target.rs:127-145]()

Sources: [lib/vector-core/src/event/metric/mod.rs:28-38](), [lib/vector-core/src/event/vrl_target.rs:38-57](), [lib/vector-core/src/event/vrl_target.rs:127-145]()

### Diagram: Metric data model and VRL boundary

```mermaid
graph TB
    Metric["Metric"]
    Metric --> Series["MetricSeries"]
    Metric --> Data["MetricData"]
    Metric --> Metadata["EventMetadata"]
    Series --> Name["name and namespace"]
    Series --> Tags["optional MetricTags"]
    Data --> Time["timestamp and interval"]
    Data --> Kind["MetricKind"]
    Data --> Value["MetricValue"]
    Event["Event::Metric"] --> NewTarget["VrlTarget::new"]
    NewTarget --> Precompute["precompute_metric_value"]
    Precompute --> TagMode["MetricTagMode"]
```

Sources: [lib/vector-core/src/event/metric/mod.rs:53-66](), [lib/vector-core/src/event/metric/mod.rs:81-99](), [lib/vector-core/src/event/vrl_target.rs:38-57](), [lib/vector-core/src/event/vrl_target.rs:127-145]()

---

## TraceEvent Structure

`TraceEvent` is a separate event type exported by the event module. The `VrlTarget` adapter converts `Event::Trace` into a trace target containing fields and metadata; when converting target values back to events, `TargetIter<TraceEvent>` creates trace events from object values or from log-shaped values. [lib/vector-core/src/event/mod.rs:17-18]()[lib/vector-core/src/event/vrl_target.rs:146-150]()[lib/vector-core/src/event/vrl_target.rs:111-124]()

Sources: [lib/vector-core/src/event/mod.rs:17-18](), [lib/vector-core/src/event/vrl_target.rs:111-124](), [lib/vector-core/src/event/vrl_target.rs:146-150]()

---

## EventMetadata Structure

`EventMetadata` wraps its inner metadata in `Arc<Inner>`, allowing the underlying data to be shared until mutation requires a mutable copy. It also contains a `last_transform_timestamp`, which records when the event last entered a transform buffer and is skipped during serialization. [lib/vector-core/src/event/metadata.rs:62-74]()

The inner metadata includes arbitrary metadata values, secrets, finalizers, source and upstream identifiers, an optional schema definition, dropped fields, metric-origin information, trace-layout information, and an optional source event ID. Some fields are specific to certain event types; for example, the source comments specify that Datadog metric-origin metadata is absent for logs and traces, and `trace_layout` is meaningful only for traces. [lib/vector-core/src/event/metadata.rs:76-140]()

| Field | Purpose |
|---|---|
| `value` | Arbitrary data stored with the event. [lib/vector-core/src/event/metadata.rs:80-84]() |
| `secrets` | Storage for secrets. [lib/vector-core/src/event/metadata.rs:85-88]() |
| `finalizers` | Event finalizers associated with the event. [lib/vector-core/src/event/metadata.rs:89-91]() |
| `source_id` / `source_type` | Identify the source component and its type. [lib/vector-core/src/event/metadata.rs:92-97]() |
| `upstream_id` | Identifies the component output associated with the event. [lib/vector-core/src/event/metadata.rs:98-103]() |
| `schema_definition` | Optional reference to a schema definition; the comment limits its validity to logs. [lib/vector-core/src/event/metadata.rs:104-113]() |
| `dropped_fields` | Retains selected values that may be needed after encoding drops fields. [lib/vector-core/src/event/metadata.rs:115-121]() |
| `datadog_origin_metadata` / `datadog_metric_unit` | Preserve Datadog-related metric information. [lib/vector-core/src/event/metadata.rs:123-130]() |
| `trace_layout` | Tracks the legacy trace-key layout associated with a trace event. [lib/vector-core/src/event/metadata.rs:132-135]() |
| `source_event_id` | Optional internal identifier for an event. [lib/vector-core/src/event/metadata.rs:137-140]() |

Sources: [lib/vector-core/src/event/metadata.rs:62-74](), [lib/vector-core/src/event/metadata.rs:76-140]()

### Diagram: EventMetadata and event processing context

```mermaid
graph TB
    EventMetadata["EventMetadata"]
    EventMetadata --> InnerArc["inner: Arc<Inner>"]
    EventMetadata --> TransformTime["last_transform_timestamp"]
    InnerArc --> Value["value"]
    InnerArc --> Secrets["secrets"]
    InnerArc --> Finalizers["finalizers"]
    InnerArc --> Source["source_id and source_type"]
    InnerArc --> Upstream["upstream_id"]
    InnerArc --> Schema["schema_definition"]
    InnerArc --> DroppedFields["dropped_fields"]
    InnerArc --> MetricOrigin["Datadog metric-origin fields"]
    InnerArc --> TraceLayout["trace_layout"]
    InnerArc --> EventId["source_event_id"]
```

Sources: [lib/vector-core/src/event/metadata.rs:62-74](), [lib/vector-core/src/event/metadata.rs:76-140]()

---

## Event Lifecycle and Finalization

### Event-level finalizer interface

The event module re-exports `EventFinalizers`, `EventFinalizer`, `Finalizable`, `MergeFinalizable`, and `BatchNotifier`. `Event` implements `Finalizable` by delegating `take_finalizers()` to the contained log, metric, or trace event. It also implements `MergeFinalizable` by delegating finalizer merging to the corresponding variant. [lib/vector-core/src/event/mod.rs:5-8]()[lib/vector-core/src/event/mod.rs:89-107]()

The event-level API establishes how finalizers are taken from or merged into an `Event`. The cited implementation does not, by itself, establish when a particular sink completes processing or what delivery guarantee a topology provides; those behaviors depend on the relevant component and runtime paths.

Sources: [lib/vector-core/src/event/mod.rs:5-8](), [lib/vector-core/src/event/mod.rs:89-107]()

### Diagram: Event finalizer delegation

```mermaid
flowchart TD
    Event["Event"]
    Event --> LogVariant["Event::Log"]
    Event --> MetricVariant["Event::Metric"]
    Event --> TraceVariant["Event::Trace"]
    LogVariant --> TakeLog["LogEvent::take_finalizers"]
    MetricVariant --> TakeMetric["Metric::take_finalizers"]
    TraceVariant --> TakeTrace["TraceEvent::take_finalizers"]
    LogVariant --> MergeLog["LogEvent::merge_finalizers"]
    MetricVariant --> MergeMetric["Metric::merge_finalizers"]
    TraceVariant --> MergeTrace["TraceEvent::merge_finalizers"]
```

Sources: [lib/vector-core/src/event/mod.rs:89-107]()

---

## Event lifecycle flow

At the event-model level, a source or other producer supplies an `Event` variant; transformations may adapt event data; and event finalizers can be taken or merged through the `Event` interface. The diagram connects those concepts to the available code entities without asserting an unshown source-to-sink acknowledgement sequence. [lib/vector-core/src/event/mod.rs:54-61]()[lib/vector-core/src/event/mod.rs:89-107]()[lib/vector-core/src/event/vrl_target.rs:127-151]()

### Diagram: Natural language concepts mapped to code entities

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Logs["Log data"]
        Metrics["Metric data"]
        Traces["Trace data"]
        SharedMetadata["Shared event metadata"]
        Transformation["VRL event adaptation"]
        Finalization["Finalizer handling"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        EventEnum["Event"]
        LogEventType["LogEvent"]
        MetricType["Metric"]
        TraceEventType["TraceEvent"]
        EventMetadataType["EventMetadata"]
        VrlTargetType["VrlTarget::new"]
        IntoEvents["VrlTarget::into_events"]
        FinalizableTrait["Finalizable"]
        MergeFinalizableTrait["MergeFinalizable"]
    end
    Logs --> EventEnum
    Metrics --> EventEnum
    Traces --> EventEnum
    EventEnum --> LogEventType
    EventEnum --> MetricType
    EventEnum --> TraceEventType
    SharedMetadata --> EventMetadataType
    Transformation --> VrlTargetType
    VrlTargetType --> IntoEvents
    Finalization --> FinalizableTrait
    Finalization --> MergeFinalizableTrait
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/mod.rs:89-107](), [lib/vector-core/src/event/metadata.rs:62-74](), [lib/vector-core/src/event/vrl_target.rs:127-151]()

### Diagram: Event lifecycle entities

```mermaid
flowchart TD
    Producer["Producer or component"]
    Producer --> EventValue["Event::Log / Event::Metric / Event::Trace"]
    EventValue --> Transform["Transform or event adapter"]
    Transform --> EventValue
    EventValue --> FinalizerInterface["Finalizable::take_finalizers"]
    EventValue --> MergeInterface["MergeFinalizable::merge_finalizers"]
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/mod.rs:89-107]()

---

## Natural language to code entity map

The principal code entities behind the event model are `Event`, `LogEvent`, `Metric`, `TraceEvent`, and `EventMetadata`. The event enum is implemented in `lib/vector-core/src/event/mod.rs`; the concrete log, metric, and metadata structures are defined in their respective event modules. [lib/vector-core/src/event/mod.rs:54-61]()[lib/vector-core/src/event/log_event.rs:157-164]()[lib/vector-core/src/event/metric/mod.rs:53-66]()[lib/vector-core/src/event/metadata.rs:62-80]()

### Diagram: Event model names and definitions

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        EventConcept["Event"]
        LogConcept["Log"]
        MetricConcept["Metric"]
        TraceConcept["Trace"]
        MetadataConcept["Metadata"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        EventEnum["Event in event/mod.rs"]
        LogVariant["Event::Log"]
        MetricVariant["Event::Metric"]
        TraceVariant["Event::Trace"]
        LogEventStruct["LogEvent in log_event.rs"]
        MetricStruct["Metric in metric/mod.rs"]
        TraceStruct["TraceEvent in trace.rs"]
        MetadataStruct["EventMetadata in metadata.rs"]
    end
    EventConcept --> EventEnum
    LogConcept --> LogVariant
    MetricConcept --> MetricVariant
    TraceConcept --> TraceVariant
    LogVariant --> LogEventStruct
    MetricVariant --> MetricStruct
    TraceVariant --> TraceStruct
    MetadataConcept --> MetadataStruct
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/metric/mod.rs:53-66](), [lib/vector-core/src/event/metadata.rs:62-80]()

---

## References

- `Event` variants and event-level finalizer delegation: [lib/vector-core/src/event/mod.rs:52-107]()
- `LogEvent`, `Inner`, and log accessors: [lib/vector-core/src/event/log_event.rs:53-74](), [lib/vector-core/src/event/log_event.rs:157-215]()
- `EventMetadata` and its inner fields: [lib/vector-core/src/event/metadata.rs:62-140]()
- `Metric` structure and constructor: [lib/vector-core/src/event/metric/mod.rs:53-99]()
- Metric-value protobuf conversions: [lib/vector-core/src/event/proto.rs:155-196]()
- VRL event adaptation and metric tag modes: [lib/vector-core/src/event/vrl_target.rs:38-57](), [lib/vector-core/src/event/vrl_target.rs:127-151]()

---

# Page: Buffering and Flow Control

# Buffering and Flow Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-buffers/benches/common.rs](lib/vector-buffers/benches/common.rs)
- [lib/vector-buffers/examples/buffer_perf.rs](lib/vector-buffers/examples/buffer_perf.rs)
- [lib/vector-buffers/src/config.rs](lib/vector-buffers/src/config.rs)
- [lib/vector-buffers/src/lib.rs](lib/vector-buffers/src/lib.rs)
- [lib/vector-buffers/src/topology/acks.rs](lib/vector-buffers/src/topology/acks.rs)
- [lib/vector-buffers/src/topology/builder.rs](lib/vector-buffers/src/topology/builder.rs)
- [lib/vector-buffers/src/topology/channel/receiver.rs](lib/vector-buffers/src/topology/channel/receiver.rs)
- [lib/vector-buffers/src/topology/channel/sender.rs](lib/vector-buffers/src/topology/channel/sender.rs)
- [lib/vector-buffers/src/topology/channel/tests.rs](lib/vector-buffers/src/topology/channel/tests.rs)
- [lib/vector-buffers/src/topology/test_util.rs](lib/vector-buffers/src/topology/test_util.rs)
- [lib/vector-buffers/src/variants/disk_v2/checkpoint_recovery.rs](lib/vector-buffers/src/variants/disk_v2/checkpoint_recovery.rs)
- [lib/vector-buffers/src/variants/disk_v2/common.rs](lib/vector-buffers/src/variants/disk_v2/common.rs)
- [lib/vector-buffers/src/variants/disk_v2/io.rs](lib/vector-buffers/src/variants/disk_v2/io.rs)
- [lib/vector-buffers/src/variants/disk_v2/ledger.rs](lib/vector-buffers/src/variants/disk_v2/ledger.rs)
- [lib/vector-buffers/src/variants/disk_v2/mod.rs](lib/vector-buffers/src/variants/disk_v2/mod.rs)
- [lib/vector-buffers/src/variants/disk_v2/reader.rs](lib/vector-buffers/src/variants/disk_v2/reader.rs)
- [lib/vector-buffers/src/variants/disk_v2/record.rs](lib/vector-buffers/src/variants/disk_v2/record.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/acknowledgements.rs](lib/vector-buffers/src/variants/disk_v2/tests/acknowledgements.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/basic.rs](lib/vector-buffers/src/variants/disk_v2/tests/basic.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/initialization.rs](lib/vector-buffers/src/variants/disk_v2/tests/initialization.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/invariants.rs](lib/vector-buffers/src/variants/disk_v2/tests/invariants.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/known_errors.rs](lib/vector-buffers/src/variants/disk_v2/tests/known_errors.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/mod.rs](lib/vector-buffers/src/variants/disk_v2/tests/mod.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/model/filesystem.rs](lib/vector-buffers/src/variants/disk_v2/tests/model/filesystem.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/model/mod.rs](lib/vector-buffers/src/variants/disk_v2/tests/model/mod.rs)
- [lib/vector-buffers/src/variants/disk_v2/tests/size_limits.rs](lib/vector-buffers/src/variants/disk_v2/tests/size_limits.rs)
- [lib/vector-buffers/src/variants/disk_v2/writer.rs](lib/vector-buffers/src/variants/disk_v2/writer.rs)
- [lib/vector-core/src/fanout.rs](lib/vector-core/src/fanout.rs)
- [rust-toolchain.toml](rust-toolchain.toml)
- [src/topology/test/backpressure.rs](src/topology/test/backpressure.rs)

</details>



## Purpose and Scope

This page describes how Vector buffers data between pipeline components and manages flow when downstream processing cannot keep up. It covers bounded queues, source sending, buffer utilization, full-buffer policies, persistent `disk_v2` buffers, and memory buffers. [lib/vector-buffers/src/lib.rs:1-4]()

Sources: [lib/vector-buffers/src/lib.rs:1-4]()

## Overview

Vector’s buffer library provides bounded channel-like functionality in two forms: in-memory buffers and on-disk buffers. Buffer configuration selects the backend and its capacity; `WhenFull` determines how sends behave when a stage has no available capacity. [lib/vector-buffers/src/lib.rs:1-4] [lib/vector-buffers/src/config.rs:33-41] [lib/vector-buffers/src/config.rs:85-127]()

**Diagram: Buffer configuration and runtime entities**

```mermaid
flowchart LR
    Config["BufferConfig / BufferType"] --> Memory["MemoryBuffer"]
    Config --> Disk["DiskV2Buffer"]
    Memory --> Queue["LimitedSender / LimitedReceiver"]
    Disk --> Adapter["SenderAdapter::DiskV2"]
    Queue --> Sender["BufferSender"]
    Adapter --> Sender
    Sender --> Policy["WhenFull"]
    Policy --> Block["Block"]
    Policy --> Drop["DropNewest"]
    Policy --> Overflow["Overflow"]
```

Sources: [lib/vector-buffers/src/lib.rs:46-76] [lib/vector-buffers/src/config.rs:14-21] [lib/vector-buffers/src/config.rs:33-41] [lib/vector-buffers/src/topology/builder.rs:7-13] [lib/vector-buffers/src/topology/channel/sender.rs:16-24]()

## Core Buffer Components

### LimitedQueue

The memory-channel backend uses `LimitedSender` and `LimitedReceiver`, exposed through the buffer topology channel. The sender adapter identifies this backend as `InMemory`; `SenderAdapter::send` forwards items to its `LimitedSender` asynchronously, and `try_send` forwards them without awaiting. [lib/vector-buffers/src/topology/channel/sender.rs:8-12] [lib/vector-buffers/src/topology/channel/sender.rs:16-24] [lib/vector-buffers/src/topology/channel/sender.rs:58-64] [lib/vector-buffers/src/topology/channel/sender.rs:99-104]()

The queue is bounded, and the memory configuration supports event-count and byte-size limits. When a send cannot proceed because capacity is unavailable, the configured `WhenFull` policy controls whether it waits, drops, or hands the item to another stage. [lib/vector-buffers/src/lib.rs:1-4] [lib/vector-buffers/src/config.rs:41-41] [lib/vector-buffers/src/config.rs:85-114] [lib/vector-buffers/src/lib.rs:46-75]()

**Diagram: Buffer topology construction**

```mermaid
flowchart LR
    Builder["TopologyBuilder::stage"] --> Build["TopologyBuilder::build"]
    Build --> Stages["TopologyStage"]
    Stages --> Parts["IntoBuffer::into_buffer_parts"]
    Parts --> Sender["BufferSender"]
    Parts --> Receiver["BufferReceiver"]
    Sender --> Backend["SenderAdapter"]
    Backend --> Memory["LimitedSender"]
    Backend --> Disk["disk_v2::BufferWriter"]
```

Sources: [lib/vector-buffers/src/topology/builder.rs:15-43] [lib/vector-buffers/src/topology/builder.rs:68-76] [lib/vector-buffers/src/topology/builder.rs:78-119] [lib/vector-buffers/src/topology/channel/sender.rs:16-24]()

### Buffer Capacity Types

`BufferType` configuration supports `memory` and `disk` kinds. For a memory buffer, configuration accepts either `max_events` or `max_size`, but not both; if neither is supplied, it uses the default event-count limit. Disk buffers require `max_size` and reject `max_events`. [lib/vector-buffers/src/config.rs:33-41] [lib/vector-buffers/src/config.rs:85-127]()

`memory_buffer_default_max_events` returns 500 events. A disk buffer’s `DiskUsage` associates a component key, data directory, and maximum disk size. [lib/vector-buffers/src/config.rs:156-161] [lib/vector-buffers/src/config.rs:164-199]()

| Configuration | Capacity meaning | Constraints |
|---|---|---|
| Memory `max_events` | Maximum event count. | Must be a positive integer; defaults to 500 when no memory limit is provided. [lib/vector-buffers/src/config.rs:50-53] [lib/vector-buffers/src/config.rs:110-112] [lib/vector-buffers/src/config.rs:156-161]() |
| Memory `max_size` | Maximum size in bytes. | Must be positive and representable as `usize`. [lib/vector-buffers/src/config.rs:96-108]() |
| Disk `max_size` | Maximum disk usage in bytes. | Required for the disk buffer configuration. [lib/vector-buffers/src/config.rs:116-126]() |

**Diagram: Memory buffer configuration variants**

```mermaid
flowchart LR
    Kind["BufferTypeKind::Memory"] --> Events["max_events"]
    Kind --> Size["max_size"]
    Events --> Capacity["MemoryBufferSize"]
    Size --> Capacity
    Default["memory_buffer_default_max_events"] --> Events
```

Sources: [lib/vector-buffers/src/config.rs:33-41] [lib/vector-buffers/src/config.rs:50-53] [lib/vector-buffers/src/config.rs:85-114] [lib/vector-buffers/src/config.rs:156-161]()

## Flow Control Policies

`WhenFull` defines the behavior when a buffer stage is full. `Block` is the default and waits for free space, applying backpressure upstream. `DropNewest` intentionally discards the incoming event instead of waiting. `Overflow` attempts to send to the next buffer stage and is only valid when another stage exists. [lib/vector-buffers/src/lib.rs:46-75]()

| Policy | Behavior |
|---|---|
| `Block` | Waits for free capacity. The documented effect is backpressure up the topology; data can accumulate at the edge while the source slows acceptance or consumption. [lib/vector-buffers/src/lib.rs:50-57]() |
| `DropNewest` | Drops the incoming event rather than waiting for capacity. [lib/vector-buffers/src/lib.rs:59-64]() |
| `Overflow` | Tries the next stage. The last stage must use a different policy; a topology with subsequent stages must use overflow for preceding stages. [lib/vector-buffers/src/lib.rs:66-75] [lib/vector-buffers/src/topology/builder.rs:78-97]() |

`TopologyBuilder::build` constructs stages from the inside out and validates policy placement. It reports an error if the last stage is `Overflow`, or if a stage with a following stage is configured as `Block` or `DropNewest`. [lib/vector-buffers/src/topology/builder.rs:109-119] [lib/vector-buffers/src/topology/builder.rs:120-139]()

**Diagram: Full-buffer policy paths**

```mermaid
flowchart TD
    Full["Buffer stage is full"] --> Policy{"WhenFull"}
    Policy -->|"Block"| Wait["Wait for free space"]
    Policy -->|"DropNewest"| Discard["Drop incoming item"]
    Policy -->|"Overflow"| Next["Attempt next buffer stage"]
    Next --> NextPolicy{"Next stage policy"}
    NextPolicy -->|"Block"| Wait
    NextPolicy -->|"DropNewest"| Discard
```

Sources: [lib/vector-buffers/src/lib.rs:46-75] [lib/vector-buffers/src/topology/builder.rs:78-97]()

### Blocking Behavior

The buffer library documents `Block` as applying backpressure up the topology: when a buffer is full, the sender waits for space, slowing upstream acceptance or consumption rather than dropping the event. [lib/vector-buffers/src/lib.rs:50-57]()

A topology test verifies this propagation from a single sink back to a source. It accounts for the sink’s accepted events, the default memory-buffer capacity, the source-sender buffer size, and one extra event that may be pulled from `SourceSender` but not yet sent to fanout. [src/topology/test/backpressure.rs:22-24] [src/topology/test/backpressure.rs:26-53]()

Sources: [lib/vector-buffers/src/lib.rs:50-57] [src/topology/test/backpressure.rs:22-53]()

### Non-Blocking Try Send

The `SenderAdapter` exposes `try_send` for both backends. For memory, it calls `LimitedSender::try_send` and converts a full result into `TryWriteOutcome::Full`, preserving the item. For disk, it calls `BufferWriter::try_write_record`. [lib/vector-buffers/src/topology/channel/sender.rs:99-104] [lib/vector-buffers/src/topology/channel/sender.rs:105-138]()

Sources: [lib/vector-buffers/src/topology/channel/sender.rs:99-138]()

## Disk Buffer (`disk_v2`) Implementation

`disk_v2` is a persistent buffer designed around a simple on-disk format, minimal reader/writer coordination, and recovery mechanisms for errors or corruption. Its design uses sequential records, checksums, data files, and a ledger tracking reader and writer progress. [lib/vector-buffers/src/variants/disk_v2/mod.rs:1-6] [lib/vector-buffers/src/variants/disk_v2/mod.rs:13-20] [lib/vector-buffers/src/variants/disk_v2/mod.rs:22-32] [lib/vector-buffers/src/variants/disk_v2/mod.rs:68-80]()

**Diagram: `disk_v2` entities and data flow**

```mermaid
flowchart LR
    Sender["SenderAdapter::DiskV2"] --> Writer["disk_v2::BufferWriter"]
    Writer --> Files["Data files"]
    Writer --> Ledger["Ledger"]
    Files --> Reader["BufferReader"]
    Ledger --> Reader
    Reader --> Events["Decoded buffer items"]
    Events --> Acks["Acknowledgements"]
    Acks --> Reader
    Reader --> Delete["Delete fully acknowledged data files"]
```

Sources: [lib/vector-buffers/src/topology/channel/sender.rs:16-24] [lib/vector-buffers/src/variants/disk_v2/mod.rs:55-80] [lib/vector-buffers/src/variants/disk_v2/mod.rs:100-132] [lib/vector-buffers/src/variants/disk_v2/ledger.rs:84-114]()

### Components Overview

- **`Ledger`** stores reader and writer progress, including the next writer record ID, current writer and reader data-file IDs, and the last record read. It is backed by a memory-mapped file and its fields are updated atomically. [lib/vector-buffers/src/variants/disk_v2/ledger.rs:84-114] [lib/vector-buffers/src/variants/disk_v2/mod.rs:68-80]()
- **`BufferWriter`** writes records sequentially to data files. A record that would exceed the current file’s maximum size causes the writer to flush and synchronize that file before opening the next one. [lib/vector-buffers/src/variants/disk_v2/mod.rs:100-108]()
- **`BufferReader`** reads records from files in order. Records remain part of buffer occupancy until acknowledged; a data file is scheduled for deletion after all of its records are fully acknowledged. [lib/vector-buffers/src/variants/disk_v2/mod.rs:119-132]()
- **`SenderAdapter::DiskV2`** wraps the `BufferWriter` in an `Arc<Mutex<...>>`. Its send path filters unencodable content, tracks dropped events and bytes, and writes the remaining item. [lib/vector-buffers/src/topology/channel/sender.rs:16-24] [lib/vector-buffers/src/topology/channel/sender.rs:58-95]()

Disk writes require encodable items, unlike memory buffers, which retain the in-memory representation. The adapter exposes this distinction through `requires_encodable_items`. [lib/vector-buffers/src/topology/channel/sender.rs:42-56]()

### Data File Constraints

The `disk_v2` design specifies data files of at most 128 MB, at most 65,536 files, and a maximum total buffer size of approximately 8 TB. Records are checksummed with CRC32C, written sequentially, and do not span multiple data files. [lib/vector-buffers/src/variants/disk_v2/mod.rs:13-20]()

When a write would exceed a data-file limit, the writer opens the next file. If the total size limit or file-count limit is reached, it waits until enough space is freed; data files are freed after their records have been read and acknowledged. [lib/vector-buffers/src/variants/disk_v2/mod.rs:100-117] [lib/vector-buffers/src/variants/disk_v2/mod.rs:125-132]()

Sources: [lib/vector-buffers/src/variants/disk_v2/mod.rs:13-20] [lib/vector-buffers/src/variants/disk_v2/mod.rs:100-117] [lib/vector-buffers/src/variants/disk_v2/mod.rs:125-132]()

## Source and Transform Buffers

Buffers connect component boundaries, providing bounded storage and a mechanism for propagating backpressure. The backpressure tests demonstrate that a slow sink limits how many events a source can emit through its buffer and sender capacity. [lib/vector-buffers/src/lib.rs:1-4] [src/topology/test/backpressure.rs:26-53]()

### SourceSender Architecture

The provided backpressure test identifies `SourceSender` as an intermediate source-side capacity in the topology and accounts for its buffer size when asserting the source’s total emitted events. It also documents one additional event that may be pulled from `SourceSender` but not yet sent into `Fanout`. [src/topology/test/backpressure.rs:19-24]()

**Diagram: Source-to-sink flow-control path**

```mermaid
flowchart LR
    Source["Source component"] --> SourceSender["SourceSender"]
    SourceSender --> Fanout["Fanout"]
    Fanout --> Buffer["BufferSender / buffer stage"]
    Buffer --> Sink["Sink component"]
    Sink -->|"slow consumption"| Buffer
    Buffer -->|"Block: wait for capacity"| Fanout
    Fanout -->|"backpressure propagates"| SourceSender
```

Sources: [src/topology/test/backpressure.rs:19-24] [src/topology/test/backpressure.rs:26-53] [lib/vector-buffers/src/topology/channel/sender.rs:16-24]()

The tests cover a serial source-to-sink topology and a source fanned out to two sinks. In the fanout case, the source is limited by the slower sink under the default behavior. A separate test configures one sink’s buffer with `WhenFull::DropNewest`; that dropping sink does not add blocking pressure, while the other sink still constrains the source. [src/topology/test/backpressure.rs:26-53] [src/topology/test/backpressure.rs:55-84] [src/topology/test/backpressure.rs:86-124]()

Sources: [src/topology/test/backpressure.rs:26-53] [src/topology/test/backpressure.rs:55-84] [src/topology/test/backpressure.rs:86-124]()

## Buffer Metrics and Utilization

Buffer topology stages can provide their own instrumentation or be instrumented by the builder. `IntoBuffer::provides_instrumentation` defaults to `false`; for stages without built-in instrumentation, the builder can instrument the sender and receiver using `ByteSizeOf` to calculate event size. A self-instrumenting stage must retain its `BufferUsageHandle` while in use. [lib/vector-buffers/src/topology/builder.rs:15-37]()

The builder creates a `BufferUsage` from the topology span, adds a handle for each stage, and passes a clone to `into_buffer_parts` during stage construction. [lib/vector-buffers/src/topology/builder.rs:120-152]()

**Diagram: Stage instrumentation and usage-handle flow**

```mermaid
flowchart LR
    Build["TopologyBuilder::build"] --> Usage["BufferUsage"]
    Usage --> Handle["BufferUsageHandle per stage"]
    Handle --> Into["IntoBuffer::into_buffer_parts"]
    Into --> Stage["Buffer stage"]
    Stage --> Instrumentation{"provides_instrumentation"}
    Instrumentation -->|"true"| Own["Stage retains handle and reports"]
    Instrumentation -->|"false"| Wrapper["BufferSender / BufferReceiver instrumentation"]
```

Sources: [lib/vector-buffers/src/topology/builder.rs:15-37] [lib/vector-buffers/src/topology/builder.rs:120-152]()

Disk-v2 exposes a `DiskBufferUsageSnapshot` type, and the disk sender records drops caused by filtering unencodable content. For partially filtered items, it tracks the difference in event count and byte size; fully filtered items are recorded as dropped. [lib/vector-buffers/src/lib.rs:27-30] [lib/vector-buffers/src/topology/channel/sender.rs:65-83]()

Sources: [lib/vector-buffers/src/lib.rs:27-30] [lib/vector-buffers/src/topology/channel/sender.rs:65-83]()

---

# Page: VRL Integration

# VRL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [lib/vector-vrl/cli/Cargo.toml](lib/vector-vrl/cli/Cargo.toml)
- [lib/vector-vrl/functions/Cargo.toml](lib/vector-vrl/functions/Cargo.toml)
- [lib/vector-vrl/tests/Cargo.toml](lib/vector-vrl/tests/Cargo.toml)
- [lib/vector-vrl/web-playground/Cargo.toml](lib/vector-vrl/web-playground/Cargo.toml)
- [lib/vector-vrl/web-playground/build.rs](lib/vector-vrl/web-playground/build.rs)
- [lib/vector-vrl/web-playground/public/assets/dd_icon_rgb.svg](lib/vector-vrl/web-playground/public/assets/dd_icon_rgb.svg)
- [lib/vector-vrl/web-playground/public/index.css](lib/vector-vrl/web-playground/public/index.css)
- [lib/vector-vrl/web-playground/public/index.html](lib/vector-vrl/web-playground/public/index.html)
- [lib/vector-vrl/web-playground/public/index.js](lib/vector-vrl/web-playground/public/index.js)
- [lib/vector-vrl/web-playground/src/lib.rs](lib/vector-vrl/web-playground/src/lib.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)

</details>



This page details how the Vector Remap Language (VRL) integrates with Vector's event system via `VrlTarget`, runtime execution, error handling, metric precomputation, and the VRL web playground.

For details about the VRL language itself, see [VRL Language](#5.2). For VRL standard library functions, see [VRL Standard Library](#5.3). For the remap transform that utilizes VRL, see [Remap Transform](#5.1).

---

## Purpose and Architecture

The VRL integration crate bridges Vector's structured event model (`Event`) and the VRL runtime execution environment (`vrl::compiler::runtime::Runtime`). Because Vector events encompass logs, metrics, and traces with complex metadata, while VRL operates on a uniform, generic value representation (`vrl::value::Value`), the integration layer manages this translation via an adapter pattern centered around `vector_core::event::vrl_target::VrlTarget`.

### System Architecture Overview

```mermaid
graph TB
    Event["Event<br/>(lib/vector-core/src/event/mod.rs:54)"]
    VrlTarget["VrlTarget<br/>(lib/vector-core/src/event/vrl_target.rs:60)"]
    TargetTrait["vrl::compiler::Target<br/>(target_get/insert/remove)"]
    Runtime["vrl::compiler::runtime::Runtime<br/>(resolve)"]
    TargetEvents["TargetEvents<br/>(lib/vector-core/src/event/vrl_target.rs:75)"]

    Event -->|"VrlTarget::new()"| VrlTarget
    VrlTarget -->|implements| TargetTrait
    TargetTrait -->|used by| Runtime
    Runtime -->|"resolve()"| TargetEvents

    subgraph "Event Variants"
      LogEvent["LogEvent<br/>(lib/vector-core/src/event/log_event.rs:158)"]
      Metric["Metric<br/>(lib/vector-core/src/event/metric.rs)"]
      TraceEvent["TraceEvent<br/>(lib/vector-core/src/event/trace.rs)"]
    end

    Event -.contains.- LogEvent
    Event -.contains.- Metric
    Event -.contains.- TraceEvent
    VrlTarget -.adapts.- LogEvent
    VrlTarget -.adapts.- Metric
    VrlTarget -.adapts.- TraceEvent
```

*Diagram 1: VRL Integration Architecture Mapping to Code Entities*

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-73](), [lib/vector-core/src/event/vrl_target.rs:128-151]()

---

## VrlTarget Adapter

The `VrlTarget` enum encapsulates three main variants to interact with the VRL runtime:

```mermaid
graph LR
    subgraph "VrlTarget Variants"
        LogVariant["VrlTarget::LogEvent(Value, EventMetadata)<br/>(lib/vector-core/src/event/vrl_target.rs:66)"]
        MetricVariant["VrlTarget::Metric { metric, value, tag_mode }<br/>(lib/vector-core/src/event/vrl_target.rs:67)"]
        TraceVariant["VrlTarget::Trace(Value, EventMetadata)<br/>(lib/vector-core/src/event/vrl_target.rs:72)"]
    end

    subgraph "VRL Target Trait"
        Get["target_get()"]
        Insert["target_insert()"]
        Remove["target_remove()"]
    end

    LogVariant -->|Delegates to Value| Get
    MetricVariant -->|Delegates to Cached Value| Get
    TraceVariant -->|Delegates to Value| Get
    Get --> Insert --> Remove
```

*Diagram 2: VrlTarget Variants and VRL Trait Operations*

### Log and Trace Events
- `VrlTarget::LogEvent` and `VrlTarget::Trace` wrap a VRL `Value` along with `EventMetadata` (`lib/vector-core/src/event/metadata.rs:66`).
- Field lookups and mutations (`target_get`, `target_insert`, `target_remove`) operate directly on the underlying `Value` object map.

### Metric Events
Metrics undergo a precomputation step because their native representation does not match a flat VRL object structure.
- `VrlTarget::new()` inspects `ProgramInfo` to identify which metric fields are accessed by the compiled program.
- `precompute_metric_value()` builds a temporary `Value` projection containing fields like `.name`, `.namespace`, `.timestamp`, `.kind`, and `.tags` [lib/vector-core/src/event/vrl_target.rs:134-145]().
- Metric tags are controlled via `MetricTagMode` (`Single`, `Full`, or `Auto`), dictating how multi-value tags are exposed to VRL [lib/vector-core/src/event/vrl_target.rs:39-58]().

Sources: [lib/vector-core/src/event/vrl_target.rs:60-73](), [lib/vector-core/src/event/vrl_target.rs:128-151](), [lib/vector-core/src/event/metadata.rs:66-74]()

---

## Event Conversion Flow

### Conversion into VrlTarget
When an event enters a VRL execution context (such as the `remap` transform or a VRL condition), `VrlTarget::new` converts the `Event` variant into the corresponding `VrlTarget` variant:

```mermaid
graph TD
    Event["Event<br/>(lib/vector-core/src/event/mod.rs:54)"]
    New["VrlTarget::new()<br/>(lib/vector-core/src/event/vrl_target.rs:128)"]
    Log["VrlTarget::LogEvent"]
    Metric["VrlTarget::Metric"]
    Trace["VrlTarget::Trace"]

    Event --> New
    New -->|Event::Log| Log
    New -->|Event::Metric| Metric
    New -->|Event::Trace| Trace
```

*Diagram 3: Event to VrlTarget Conversion Flow*

Sources: [lib/vector-core/src/event/vrl_target.rs:128-151]()

### Conversion Back to Events
After the VRL program completes via `Runtime::resolve`, `into_events()` transforms the `VrlTarget` back into one or more `Event` instances (`TargetEvents`):

```mermaid
graph TD
    VrlTarget["VrlTarget<br/>(lib/vector-core/src/event/vrl_target.rs:60)"]
    IntoEvents["VrlTarget::into_events()<br/>(lib/vector-core/src/event/vrl_target.rs:170)"]
    CheckType["Check Value Type"]
    One["TargetEvents::One"]
    Array["TargetEvents::Logs (TargetIter)"]

    VrlTarget --> IntoEvents --> CheckType
    CheckType -->|Value::Object| One
    CheckType -->|Value::Array| Array
```

*Diagram 4: Reconstructing Events via into_events*

Sources: [lib/vector-core/src/event/vrl_target.rs:170-216]()

---

## Runtime Execution and Error Handling

VRL programs execute via `vrl::compiler::runtime::Runtime`. In components like `RemapConfig` (`src/transforms/remap.rs:59`) or `VrlConfig` (`src/conditions/vrl.rs:24`), compilation happens upfront, and execution occurs per event.

```mermaid
graph TB
    Config["RemapConfig / VrlConfig"]
    Compile["vector_lib::compile_vrl()"]
    Program["vrl::compiler::Program"]
    Runtime["vrl::compiler::runtime::Runtime::resolve()"]
    Result["RuntimeResult"]

    Config --> Compile --> Program
    Program --> Runtime --> Result
    Result -->|Ok(val)| Success["Continue processing"]
    Result -->|Err(term)| Error["Apply drop_on_error / drop_on_abort"]
```

*Diagram 5: Runtime Execution and Termination Handling*

Errors encountered during runtime (such as fallible function failures or explicit `abort()` calls) are intercepted. Depending on component configuration (`drop_on_error`, `drop_on_abort`, `reroute_dropped`), the event is either dropped, routed to a `dropped` output stream, or passed downstream unmodified.

Sources: [src/transforms/remap.rs:113-152](), [src/conditions/vrl.rs:94-108]()

---

## VRL Web Playground

The `vector-vrl-web-playground` package provides an in-browser VRL evaluation environment compiled to WebAssembly (Wasm).

```mermaid
graph TD
    Browser["User (Monaco Editor)"]
    Wasm["vector-vrl-web-playground (cdylib)<br/>(lib/vector-vrl/web-playground/Cargo.toml:15)"]
    RunVrl["run_vrl()<br/>(lib/vector-vrl/web-playground/src/lib.rs)"]
    UI["Output Editor"]

    Browser -->|JSON Event + VRL Code| Wasm
    Wasm -->|invokes| RunVrl
    RunVrl -->|compiles & executes| UI
```

*Diagram 6: Wasm Playground Execution Flow*

Sources: [lib/vector-vrl/web-playground/Cargo.toml:14-22](), [lib/vector-vrl/web-playground/public/index.js:58-82]()

---

## Sources

- lib/vector-core/src/event/mod.rs:54-61
- lib/vector-core/src/event/vrl_target.rs:39-73, 128-151, 170-216
- lib/vector-core/src/event/metadata.rs:66-74
- src/transforms/remap.rs:59-152
- src/conditions/vrl.rs:24-108
- lib/vector-vrl/web-playground/Cargo.toml:14-22
- lib/vector-vrl/web-playground/public/index.js:58-82

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/codecs/src/decoding/format/bytes.rs](lib/codecs/src/decoding/format/bytes.rs)
- [lib/codecs/src/decoding/format/gelf.rs](lib/codecs/src/decoding/format/gelf.rs)
- [lib/codecs/src/decoding/format/json.rs](lib/codecs/src/decoding/format/json.rs)
- [lib/codecs/src/decoding/format/native.rs](lib/codecs/src/decoding/format/native.rs)
- [lib/codecs/src/decoding/format/native_json.rs](lib/codecs/src/decoding/format/native_json.rs)
- [lib/codecs/src/decoding/format/syslog.rs](lib/codecs/src/decoding/format/syslog.rs)
- [lib/vector-core/src/schema/definition.rs](lib/vector-core/src/schema/definition.rs)
- [lib/vector-core/src/schema/requirement.rs](lib/vector-core/src/schema/requirement.rs)
- [src/config/schema.rs](src/config/schema.rs)
- [src/topology/schema.rs](src/topology/schema.rs)
- [website/content/en/guides/advanced/custom-aggregations-with-lua.md](website/content/en/guides/advanced/custom-aggregations-with-lua.md)
- [website/content/en/guides/advanced/merge-multiline-logs-with-lua.md](website/content/en/guides/advanced/merge-multiline-logs-with-lua.md)
- [website/content/en/guides/advanced/parsing-csv-logs-with-lua.md](website/content/en/guides/advanced/parsing-csv-logs-with-lua.md)
- [website/content/en/guides/developer/config-autocompletion.md](website/content/en/guides/developer/config-autocompletion.md)
- [website/content/en/guides/getting-started/transformation.md](website/content/en/guides/getting-started/transformation.md)
- [website/content/en/guides/level-up/csv-enrichment-guide.md](website/content/en/guides/level-up/csv-enrichment-guide.md)
- [website/content/en/guides/level-up/log_namespace.md](website/content/en/guides/level-up/log_namespace.md)
- [website/content/en/guides/level-up/managing-complex-configs.md](website/content/en/guides/level-up/managing-complex-configs.md)
- [website/content/en/guides/level-up/managing-schemas.md](website/content/en/guides/level-up/managing-schemas.md)
- [website/content/en/guides/level-up/troubleshooting.md](website/content/en/guides/level-up/troubleshooting.md)
- [website/content/en/guides/level-up/vector-tap-guide.md](website/content/en/guides/level-up/vector-tap-guide.md)

</details>



The schema system describes event structure, metadata, semantic meanings, and the log namespaces a definition supports. It lets topology construction collect and validate schema information across source and transform outputs; codecs can also declare schemas for the events they decode. [lib/vector-core/src/schema/definition.rs:10-32]() [src/topology/schema.rs:21-35]() [lib/codecs/src/decoding/format/json.rs:43-66]()

Sources: [lib/vector-core/src/schema/definition.rs:10-32]() [src/topology/schema.rs:21-35]() [lib/codecs/src/decoding/format/json.rs:43-66]()

---

## Purpose and Scope

This page covers event schemas represented by `Definition`, namespace-dependent log structure, semantic meanings and requirements, codec schema declarations, and topology schema propagation. It does not cover Vector’s separate configuration-schema generation system. [lib/vector-core/src/schema/definition.rs:10-32]() [lib/vector-core/src/schema/requirement.rs:9-16]() [src/topology/schema.rs:21-35]()

The supplied code shows `Definition` storing VRL `Kind` information and topology code propagating definitions. It does not include the implementation of `TypeState` or VRL compiler integration, so those internals are not detailed here. [lib/vector-core/src/schema/definition.rs:15-32]() [src/topology/schema.rs:21-35]()

Sources: [lib/vector-core/src/schema/definition.rs:10-32]() [lib/vector-core/src/schema/requirement.rs:9-16]() [src/topology/schema.rs:21-35]()

---

## Schema Definition Structure

`Definition` stores the event kind, metadata kind, semantic-meaning pointers, and the set of log namespaces its schema supports. Its event and metadata types are expressed using VRL `Kind`. [lib/vector-core/src/schema/definition.rs:10-32]()

**Diagram: `Definition` and its schema state**

```mermaid
graph TB
    Definition["Definition"]
    EventKind["event_kind: Kind"]
    MetadataKind["metadata_kind: Kind"]
    Meanings["meaning: BTreeMap<String, MeaningPointer>"]
    Namespaces["log_namespaces: BTreeSet<LogNamespace>"]
    MeaningPointer["MeaningPointer"]
    Valid["Valid(OwnedTargetPath)"]
    Invalid["Invalid(BTreeSet<OwnedTargetPath>)"]

    Definition --> EventKind
    Definition --> MetadataKind
    Definition --> Meanings
    Definition --> Namespaces
    Meanings --> MeaningPointer
    MeaningPointer --> Valid
    MeaningPointer --> Invalid
```

Sources: [lib/vector-core/src/schema/definition.rs:10-47]()

`Definition::any` creates the most general definition: both kinds are `Kind::any()`, meanings start empty, and both `Legacy` and `Vector` namespaces are allowed. `new_with_default_metadata` takes an event kind and namespace set, and uses an object kind for metadata. The legacy helpers produce either an any-object or empty-object event kind. [lib/vector-core/src/schema/definition.rs:72-123]()

`MeaningPointer` is `Valid` when a meaning points to one path. During merging, two different paths for the same meaning are retained as `Invalid`, rather than immediately causing an error; this allows a downstream component to rectify the conflict. [lib/vector-core/src/schema/definition.rs:34-69]()

Sources: [lib/vector-core/src/schema/definition.rs:34-69]() [lib/vector-core/src/schema/definition.rs:72-123]()

### Type information and type inference

Schema types are represented with VRL `Kind`, including object, bytes, timestamp, integer, and unions of kinds. Codec schema declarations use these kinds to describe decoded fields; for example, the JSON decoder declares a JSON event kind, while the bytes decoder declares bytes. [lib/vector-core/src/schema/definition.rs:6-8]() [lib/codecs/src/decoding/format/json.rs:43-65]() [lib/codecs/src/decoding/format/bytes.rs:38-58]()

Topology construction passes input definitions into transform-output schema calculation. This is the visible schema input/output boundary for transforms in the supplied implementation. The available files do not show `TypeState` itself or establish how a transform converts these definitions into compiler type state. [src/topology/schema.rs:70-99]()

Sources: [lib/vector-core/src/schema/definition.rs:6-8]() [lib/codecs/src/decoding/format/json.rs:43-65]() [lib/codecs/src/decoding/format/bytes.rs:38-58]() [src/topology/schema.rs:70-99]()

---

## Schema Propagation Through Topology

`possible_definitions` returns possible `(OutputId, Definition)` pairs for a component’s inputs. It returns an empty list for empty inputs and caches results using schema-tracking enablement and the ordered inputs as the cache key. For each input, it obtains source output definitions or recursively resolves transform inputs and asks for the transform’s schema definitions. [src/topology/schema.rs:17-45]() [src/topology/schema.rs:47-107]()

**Diagram: Topology schema propagation through code entities**

```mermaid
graph LR
    Inputs["inputs: OutputId[]"]
    Cache["Cache: HashMap<(bool, Vec<OutputId>), Vec<(OutputId, Definition)>>"]
    SourceOutput["source_output_for_port"]
    SourceSchema["SourceOutput::schema_definition"]
    TransformInputs["transform_inputs"]
    Recursive["possible_definitions"]
    TransformOutput["transform_output_for_port"]
    TransformSchemas["schema_definitions"]
    Result["Vec<(OutputId, Definition)>"]

    Inputs --> Cache
    Cache --> SourceOutput
    SourceOutput --> SourceSchema
    SourceSchema --> Result
    Cache --> TransformInputs
    TransformInputs --> Recursive
    Recursive --> TransformOutput
    TransformOutput --> TransformSchemas
    TransformSchemas --> Result
```

Sources: [src/topology/schema.rs:17-45]() [src/topology/schema.rs:47-107]()

If a source or transform definition contains the `never` type, `possible_definitions` returns `Error::ContainsNever`. Missing referenced component or output-port data is treated as a topology misconfiguration and can trigger a panic, as described by the function’s documentation and the missing-port handling. [src/topology/schema.rs:21-29]() [src/topology/schema.rs:50-65]() [src/topology/schema.rs:70-98]()

`expanded_definitions` provides definitions for individual pipeline routes feeding a component. Its implementation expands source outputs by matching the input port and processes transform inputs separately; it also uses the schema-enabled setting and input list for cache lookups. [src/topology/schema.rs:110-128]() [src/topology/schema.rs:129-179]()

Sources: [src/topology/schema.rs:21-29]() [src/topology/schema.rs:50-65]() [src/topology/schema.rs:70-98]() [src/topology/schema.rs:110-179]()

### Build-phase behavior

Sources supply schemas through `SourceOutput::schema_definition`, and transforms supply schema definitions for their outputs. `possible_definitions` connects these declarations recursively, passing resolved input definitions to transform output calculation. [src/topology/schema.rs:47-60]() [src/topology/schema.rs:70-91]()

The topology cache key includes `config.schema_enabled()` and the ordered `OutputId` inputs. `expanded_definitions` also documents that it takes source definitions regardless of whether schema checking is enabled, on the assumption that the receiving component will not validate them when checking is disabled. [src/topology/schema.rs:17-19]() [src/topology/schema.rs:129-145]()

Sources: [src/topology/schema.rs:17-19]() [src/topology/schema.rs:47-60]() [src/topology/schema.rs:70-91]() [src/topology/schema.rs:129-145]()

### Runtime decoding and declared schemas

Codec configuration types expose `schema_definition(log_namespace)`. These definitions describe the output expected from decoding; the JSON decoder’s `parse` method also branches on namespace, adding a current timestamp to legacy log events when the configured timestamp path is absent. [lib/codecs/src/decoding/format/json.rs:43-66]() [lib/codecs/src/decoding/format/json.rs:103-151]()

For bytes decoding, the Vector namespace represents the event as root bytes and assigns the `"message"` meaning to the event root. In the Legacy namespace, bytes are inserted at the configured message key when one exists. The corresponding schema declaration uses the same namespace distinction. [lib/codecs/src/decoding/format/bytes.rs:38-58]() [lib/codecs/src/decoding/format/bytes.rs:68-90]()

Sources: [lib/codecs/src/decoding/format/json.rs:43-66]() [lib/codecs/src/decoding/format/json.rs:103-151]() [lib/codecs/src/decoding/format/bytes.rs:38-58]() [lib/codecs/src/decoding/format/bytes.rs:68-90]()

---

## Log Namespace: Legacy vs Vector

`Definition` records a set of possible `LogNamespace` values. Its `default_for_namespace` helper selects a default definition based on whether the set includes `Legacy`, `Vector`, both, or neither. [lib/vector-core/src/schema/definition.rs:28-32]() [lib/vector-core/src/schema/definition.rs:126-137]()

| Namespace | Schema behavior illustrated by the supplied code |
|---|---|
| `Legacy` | Codec schemas can use globally configured log-schema keys. The JSON decoder describes an object with unknown JSON fields and conditionally adds the configured timestamp field; the bytes decoder places data at the configured message key when present. [lib/codecs/src/decoding/format/json.rs:46-60]() [lib/codecs/src/decoding/format/bytes.rs:41-52]() |
| `Vector` | The JSON decoder declares a JSON event kind with default metadata. The bytes decoder declares a bytes event kind and assigns the event root the `"message"` meaning. [lib/codecs/src/decoding/format/json.rs:62-65]() [lib/codecs/src/decoding/format/bytes.rs:53-56]() |

Sources: [lib/vector-core/src/schema/definition.rs:28-32]() [lib/vector-core/src/schema/definition.rs:126-137]() [lib/codecs/src/decoding/format/json.rs:46-65]() [lib/codecs/src/decoding/format/bytes.rs:41-56]()

---

## Semantic Meanings and Requirements

A semantic meaning associates a logical identifier with a path inside the event kind; meanings in `Definition` cannot point to metadata. `MeaningPointer` records whether the meaning resolves to one path or has conflicting paths after a merge. [lib/vector-core/src/schema/definition.rs:22-26]() [lib/vector-core/src/schema/definition.rs:34-47]()

`Requirement` expresses semantic fields expected by a component. A requirement can specify a required meaning or an optional meaning, each paired with a required `Kind`. Optional means the meaning may be absent, but if it is present its kind must match. [lib/vector-core/src/schema/requirement.rs:9-31]() [lib/vector-core/src/schema/requirement.rs:52-68]()

`Requirement::validate` skips validation when the definition does not include the `Vector` namespace. Otherwise it checks for duplicate meaning paths, checks kinds when type validation is enabled, and reports a missing meaning when it is required. [lib/vector-core/src/schema/requirement.rs:75-143]()

Sources: [lib/vector-core/src/schema/definition.rs:22-26]() [lib/vector-core/src/schema/definition.rs:34-47]() [lib/vector-core/src/schema/requirement.rs:9-31]() [lib/vector-core/src/schema/requirement.rs:52-68]() [lib/vector-core/src/schema/requirement.rs:75-143]()

---

## Natural Language to Code Entity Space Mapping

**Diagram: Schema concepts mapped to implementation symbols**

```mermaid
graph LR
    Schema["Event schema"]
    Definition["Definition"]
    EventStructure["event_kind: Kind"]
    MetadataStructure["metadata_kind: Kind"]
    Meaning["meaning: BTreeMap<String, MeaningPointer>"]
    Namespace["log_namespaces: BTreeSet<LogNamespace>"]
    Propagation["Topology schema propagation"]
    Possible["possible_definitions"]
    Expanded["expanded_definitions"]
    RequirementConcept["Semantic input requirement"]
    Requirement["Requirement::validate"]
    CodecSchema["Decoder output schema"]
    JsonSchema["JsonDeserializerConfig::schema_definition"]
    BytesSchema["BytesDeserializerConfig::schema_definition"]

    Schema --> Definition
    Definition --> EventStructure
    Definition --> MetadataStructure
    Definition --> Meaning
    Definition --> Namespace
    Schema --> Propagation
    Propagation --> Possible
    Propagation --> Expanded
    Schema --> RequirementConcept
    RequirementConcept --> Requirement
    Schema --> CodecSchema
    CodecSchema --> JsonSchema
    CodecSchema --> BytesSchema
```

Sources: [lib/vector-core/src/schema/definition.rs:15-32]() [src/topology/schema.rs:21-35]() [src/topology/schema.rs:110-128]() [lib/vector-core/src/schema/requirement.rs:9-16]() [lib/vector-core/src/schema/requirement.rs:75-86]() [lib/codecs/src/decoding/format/json.rs:43-46]() [lib/codecs/src/decoding/format/bytes.rs:38-40]()

---

## Topology Schema Flow Detailed

**Diagram: Source and transform schema resolution**

```mermaid
graph TD
    Inputs["OutputId inputs"]
    Cache["Cache lookup"]
    SourcePort["source_output_for_port"]
    SourceDefinition["SourceOutput::schema_definition"]
    TransformInputs["transform_inputs"]
    RecursiveInputs["possible_definitions on transform inputs"]
    OutputPort["transform_output_for_port"]
    OutputDefinitions["schema_definitions"]
    NeverCheck["contains_never"]
    CachedResult["cache.insert"]
    Definitions["OutputId and Definition results"]

    Inputs --> Cache
    Cache --> SourcePort
    SourcePort --> SourceDefinition
    SourceDefinition --> NeverCheck
    Cache --> TransformInputs
    TransformInputs --> RecursiveInputs
    RecursiveInputs --> OutputPort
    OutputPort --> OutputDefinitions
    OutputDefinitions --> NeverCheck
    NeverCheck --> CachedResult
    CachedResult --> Definitions
```

Sources: [src/topology/schema.rs:17-19]() [src/topology/schema.rs:30-45]() [src/topology/schema.rs:47-107]()

`possible_definitions` is the recursive collection path: it resolves source output schemas directly and obtains transform output schemas using the recursively collected input definitions. It checks each result for `never` before caching the completed definitions. [src/topology/schema.rs:30-45]() [src/topology/schema.rs:47-107]()

Sources: [src/topology/schema.rs:30-45]() [src/topology/schema.rs:47-107]()

---

# Page: Acknowledgements and Finalization

# Acknowledgements and Finalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/config.rs](lib/vector-common/src/config.rs)
- [lib/vector-common/src/finalization.rs](lib/vector-common/src/finalization.rs)
- [src/sinks/humio/logs.rs](src/sinks/humio/logs.rs)
- [src/sinks/humio/metrics.rs](src/sinks/humio/metrics.rs)
- [src/sinks/humio/mod.rs](src/sinks/humio/mod.rs)
- [src/sinks/prometheus/exporter.rs](src/sinks/prometheus/exporter.rs)
- [src/sinks/prometheus/remote_write/config.rs](src/sinks/prometheus/remote_write/config.rs)
- [src/sinks/prometheus/remote_write/service.rs](src/sinks/prometheus/remote_write/service.rs)
- [src/sinks/prometheus/remote_write/tests.rs](src/sinks/prometheus/remote_write/tests.rs)
- [src/sinks/splunk_hec/common/acknowledgements.rs](src/sinks/splunk_hec/common/acknowledgements.rs)
- [src/sinks/splunk_hec/common/mod.rs](src/sinks/splunk_hec/common/mod.rs)
- [src/sinks/splunk_hec/common/service.rs](src/sinks/splunk_hec/common/service.rs)
- [src/sinks/splunk_hec/common/util.rs](src/sinks/splunk_hec/common/util.rs)
- [src/sinks/splunk_hec/logs/config.rs](src/sinks/splunk_hec/logs/config.rs)
- [src/sinks/splunk_hec/logs/encoder.rs](src/sinks/splunk_hec/logs/encoder.rs)
- [src/sinks/splunk_hec/logs/integration_tests.rs](src/sinks/splunk_hec/logs/integration_tests.rs)
- [src/sinks/splunk_hec/logs/sink.rs](src/sinks/splunk_hec/logs/sink.rs)
- [src/sinks/splunk_hec/logs/tests.rs](src/sinks/splunk_hec/logs/tests.rs)
- [src/sinks/splunk_hec/metrics/config.rs](src/sinks/splunk_hec/metrics/config.rs)
- [src/sinks/splunk_hec/metrics/encoder.rs](src/sinks/splunk_hec/metrics/encoder.rs)
- [src/sinks/splunk_hec/metrics/integration_tests.rs](src/sinks/splunk_hec/metrics/integration_tests.rs)
- [src/sinks/splunk_hec/metrics/sink.rs](src/sinks/splunk_hec/metrics/sink.rs)
- [src/sinks/splunk_hec/metrics/tests.rs](src/sinks/splunk_hec/metrics/tests.rs)
- [src/sources/splunk_hec/mod.rs](src/sources/splunk_hec/mod.rs)
- [website/cue/reference/components/sinks/prometheus_exporter.cue](website/cue/reference/components/sinks/prometheus_exporter.cue)
- [website/cue/reference/components/sinks/prometheus_remote_write.cue](website/cue/reference/components/sinks/prometheus_remote_write.cue)
- [website/cue/reference/components/sources/amqp.cue](website/cue/reference/components/sources/amqp.cue)
- [website/cue/reference/components/sources/demo_logs.cue](website/cue/reference/components/sources/demo_logs.cue)
- [website/cue/reference/components/sources/docker_logs.cue](website/cue/reference/components/sources/docker_logs.cue)
- [website/cue/reference/components/sources/file_descriptor.cue](website/cue/reference/components/sources/file_descriptor.cue)
- [website/cue/reference/components/sources/heroku_logs.cue](website/cue/reference/components/sources/heroku_logs.cue)
- [website/cue/reference/components/sources/http_server.cue](website/cue/reference/components/sources/http_server.cue)
- [website/cue/reference/components/sources/mqtt.cue](website/cue/reference/components/sources/mqtt.cue)
- [website/cue/reference/components/sources/prometheus_remote_write.cue](website/cue/reference/components/sources/prometheus_remote_write.cue)
- [website/cue/reference/components/sources/prometheus_scrape.cue](website/cue/reference/components/sources/prometheus_scrape.cue)
- [website/cue/reference/components/sources/splunk_hec.cue](website/cue/reference/components/sources/splunk_hec.cue)
- [website/cue/reference/services/splunk_client.cue](website/cue/reference/services/splunk_client.cue)

</details>



## Purpose and Scope

This page describes how acknowledgement and finalization connect an event to its eventual delivery outcome. It focuses on `BatchNotifier` usage in the supplied sink tests and Splunk HEC’s optional indexer-acknowledgement path. The available code excerpts do not include the definitions of the general event-finalizer types or source checkpoint handling, so those implementation details are not inferred here. [src/sinks/splunk_hec/logs/integration_tests.rs:7-13](), [src/sinks/splunk_hec/common/service.rs:34-39]()

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:7-13](), [src/sinks/splunk_hec/common/service.rs:34-39]()

---

## Core Components

The supplied implementation shows two acknowledgement mechanisms: a `BatchNotifier` attached to an event in a sink integration test, and an optional asynchronous indexer acknowledgement flow in `HecService`. [src/sinks/splunk_hec/logs/integration_tests.rs:155-168](), [src/sinks/splunk_hec/common/service.rs:34-39]()

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:155-168](), [src/sinks/splunk_hec/common/service.rs:34-39]()

### EventFinalizers and EventMetadata

The Splunk HEC source imports `EventMetadata`, and its configuration includes an acknowledgement setting. The provided excerpt does not show how `EventMetadata` stores finalizers or how finalizers are represented, so this page does not specify that internal structure. [src/sources/splunk_hec/mod.rs:21-40](), [src/sources/splunk_hec/mod.rs:123-127]()

Sources: [src/sources/splunk_hec/mod.rs:21-40](), [src/sources/splunk_hec/mod.rs:123-127]()

### BatchNotifier and BatchStatusReceiver

`BatchNotifier::new_with_receiver()` creates a notifier and a receiver in the Splunk HEC sink integration test. The test attaches the notifier to a `LogEvent`, drops its local notifier handle, runs the sink compliance helper, and asserts that the receiver reports `BatchStatus::Delivered`. This demonstrates that the sink’s processing path can resolve the batch status observed by the receiver. [src/sinks/splunk_hec/logs/integration_tests.rs:155-168]()

**Observed test flow**

| Step | Action |
|---|---|
| 1 | Create `(batch, receiver)` with `BatchNotifier::new_with_receiver()`. [src/sinks/splunk_hec/logs/integration_tests.rs:162-163]() |
| 2 | Attach `batch` to a `LogEvent` using `with_batch_notifier`. [src/sinks/splunk_hec/logs/integration_tests.rs:163-165]() |
| 3 | Drop the local `batch` handle, then run the event through the sink compliance helper. [src/sinks/splunk_hec/logs/integration_tests.rs:164-166]() |
| 4 | Assert that `receiver.try_recv()` returns `BatchStatus::Delivered`. [src/sinks/splunk_hec/logs/integration_tests.rs:166-168]() |

**Diagram: `BatchNotifier` acknowledgement test mapped to code entities**

```mermaid
flowchart LR
    Test["splunk_insert_message"]
    New["BatchNotifier::new_with_receiver"]
    Attach["LogEvent::with_batch_notifier"]
    Run["run_and_assert_sink_compliance"]
    Receiver["BatchStatusReceiver::try_recv"]
    Delivered["BatchStatus::Delivered"]

    Test --> New
    New --> Attach
    Attach --> Run
    Run --> Receiver
    Receiver --> Delivered
```

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:155-168]()

The same test pattern appears in the data-volume sink test: it attaches a notifier, runs the sink, and asserts `BatchStatus::Delivered`. [src/sinks/splunk_hec/logs/integration_tests.rs:175-195]()

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:175-195]()

### Finalizer Traits

The supplied excerpts do not include the definitions of `Finalizable`, `MergeFinalizable`, or the general event-finalizer implementation. `HecService::call` does, however, destructure a `HecRequest` to obtain `finalizers` and pass them into an `HttpRequest`; the excerpt does not show the implementation that ultimately resolves those finalizers. [src/sinks/splunk_hec/common/service.rs:118-145]()

Sources: [src/sinks/splunk_hec/common/service.rs:118-145]()

---

## Acknowledgement Flow

Acknowledgement behavior depends on the component path. The integration test exercises a `BatchNotifier` attached directly to an event. For Splunk HEC, `HecService` can additionally wait for an indexer acknowledgement after a successful HTTP response when that feature is configured and the response supplies an acknowledgement ID. [src/sinks/splunk_hec/logs/integration_tests.rs:155-168](), [src/sinks/splunk_hec/common/service.rs:147-180]()

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:155-168](), [src/sinks/splunk_hec/common/service.rs:147-180]()

### Fanout and Propagation

The provided files do not show the `Fanout` implementation or establish how finalizers behave when events are distributed to multiple sinks. The Splunk HEC service excerpt concerns a request and its finalizers, not fanout semantics. [src/sinks/splunk_hec/common/service.rs:118-145]()

Sources: [src/sinks/splunk_hec/common/service.rs:118-145]()

### VRL Integration and Finalization

The provided files do not show the `VrlTarget` implementation or establish how VRL transforms preserve or modify finalizers. No VRL-specific finalization behavior is documented here.

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:7-13]()

---

## Delivery Guarantees

An acknowledgement reports an outcome to an observer; by itself, the supplied code does not establish a general at-least-once guarantee or describe checkpoint persistence. The Splunk HEC component metadata identifies `prometheus_remote_write` as `at_least_once` and lists acknowledgements as enabled, while the `prometheus_scrape` source metadata also labels its delivery as `at_least_once` but lists acknowledgements as disabled. These metadata declarations describe those components and should not be generalized to all Vector sources and sinks. [website/cue/reference/components/sinks/prometheus_remote_write.cue:3-18](), [website/cue/reference/components/sources/prometheus_scrape.cue:3-17]()

Sources: [website/cue/reference/components/sinks/prometheus_remote_write.cue:3-18](), [website/cue/reference/components/sources/prometheus_scrape.cue:3-17]()

### Sink Implementation

For the Splunk HEC request service, `HecService::call` passes the request’s `finalizers` to its inner HTTP service. If the HTTP response is successful and indexer acknowledgements are active, the service parses the response body for an `ack_id`. When an ID is present, it sends the ID and a oneshot sender to the acknowledgement task, then awaits the returned `EventStatus`. [src/sinks/splunk_hec/common/service.rs:118-145](), [src/sinks/splunk_hec/common/service.rs:147-166]()

`HecService::new` starts `run_acknowledgements` when an acknowledgement client is provided. It also creates semaphore slots using the configured `max_pending_acks`; `poll_ready` waits for a slot before accepting another request when acknowledgements are active. [src/sinks/splunk_hec/common/service.rs:54-86](), [src/sinks/splunk_hec/common/service.rs:100-115]()

If a successful response has no acknowledgement ID, the service uses `EventStatus::Delivered`. It also falls back to `Delivered` when indexer acknowledgements are disabled, or when the response body cannot be parsed. If sending the ID to the acknowledgement task fails, it emits `SplunkIndexerAcknowledgementUnavailableError` and likewise falls back to `Delivered`. [src/sinks/splunk_hec/common/service.rs:149-180]()

**Diagram: Splunk HEC request and indexer acknowledgement mapped to code entities**

```mermaid
sequenceDiagram
    participant Sink as "HecLogsSink"
    participant Service as "HecService"
    participant Inner as "inner Service"
    participant AckTask as "run_acknowledgements"
    participant Waiter as "oneshot Receiver"

    Sink->>Service: "Service::call(HecRequest)"
    Note over Service: "HecService::poll_ready acquires ack slot when enabled"
    Service->>Inner: "call(HttpRequest with finalizers)"
    Inner-->>Service: "HTTP response"
    alt "Successful response with ack_id"
        Service->>AckTask: "send(ack_id, oneshot Sender)"
        AckTask-->>Waiter: "EventStatus"
        Service->>Waiter: "await"
    else "No ack_id, parse failure, or acknowledgements disabled"
        Note over Service: "Use EventStatus::Delivered"
    end
```

Sources: [src/sinks/splunk_hec/common/service.rs:54-86](), [src/sinks/splunk_hec/common/service.rs:100-115](), [src/sinks/splunk_hec/common/service.rs:118-180]()

### Scenario Matrix

| Scenario | Behavior evidenced by the supplied code |
|---|---|
| Sink integration test completes | The test expects the batch receiver to observe `BatchStatus::Delivered`. [src/sinks/splunk_hec/logs/integration_tests.rs:155-168]() |
| Successful HEC response with an `ack_id` | `HecService` submits the ID to the acknowledgement task and awaits the resulting `EventStatus`. [src/sinks/splunk_hec/common/service.rs:149-166]() |
| Successful HEC response without an `ack_id` | `HecService` uses `EventStatus::Delivered`, including when server-side indexer acknowledgements are unavailable or disabled. [src/sinks/splunk_hec/common/service.rs:167-180]() |
| Response body cannot be parsed as the expected acknowledgement response | The service emits `SplunkResponseParseError` and uses `EventStatus::Delivered`. [src/sinks/splunk_hec/common/service.rs:172-176]() |
| Acknowledgement task channel send fails | The service emits `SplunkIndexerAcknowledgementUnavailableError` and uses `EventStatus::Delivered`. [src/sinks/splunk_hec/common/service.rs:157-165]() |
| General sink failure, process crash, or checkpoint update | The supplied excerpts do not establish the finalizer outcome or checkpoint behavior for these cases. [src/sinks/splunk_hec/common/service.rs:118-180]() |

Sources: [src/sinks/splunk_hec/logs/integration_tests.rs:155-168](), [src/sinks/splunk_hec/common/service.rs:147-180]()

---

# Page: Internal Events and Metrics

# Internal Events and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/buffer.md](docs/specs/buffer.md)
- [lib/tracing-limit/benches/limit.rs](lib/tracing-limit/benches/limit.rs)
- [lib/tracing-limit/examples/basic.rs](lib/tracing-limit/examples/basic.rs)
- [lib/tracing-limit/examples/by_span.rs](lib/tracing-limit/examples/by_span.rs)
- [lib/tracing-limit/src/lib.rs](lib/tracing-limit/src/lib.rs)
- [lib/vector-buffers/src/buffer_usage_data.rs](lib/vector-buffers/src/buffer_usage_data.rs)
- [lib/vector-buffers/src/internal_events.rs](lib/vector-buffers/src/internal_events.rs)
- [lib/vector-buffers/src/topology/channel/limited_queue.rs](lib/vector-buffers/src/topology/channel/limited_queue.rs)
- [lib/vector-common/src/internal_event/metric_name.rs](lib/vector-common/src/internal_event/metric_name.rs)
- [lib/vector-core/src/source_sender/tests.rs](lib/vector-core/src/source_sender/tests.rs)
- [src/internal_events/adaptive_concurrency.rs](src/internal_events/adaptive_concurrency.rs)
- [src/internal_events/batch.rs](src/internal_events/batch.rs)
- [src/internal_events/common.rs](src/internal_events/common.rs)
- [src/internal_events/datadog_metrics.rs](src/internal_events/datadog_metrics.rs)
- [src/internal_events/datadog_traces.rs](src/internal_events/datadog_traces.rs)
- [src/internal_events/file.rs](src/internal_events/file.rs)
- [src/internal_events/heartbeat.rs](src/internal_events/heartbeat.rs)
- [src/internal_events/http.rs](src/internal_events/http.rs)
- [src/internal_events/kafka.rs](src/internal_events/kafka.rs)
- [src/internal_events/open.rs](src/internal_events/open.rs)
- [src/internal_events/pulsar.rs](src/internal_events/pulsar.rs)
- [src/internal_events/remap.rs](src/internal_events/remap.rs)
- [src/internal_events/socket.rs](src/internal_events/socket.rs)
- [src/internal_events/splunk_hec.rs](src/internal_events/splunk_hec.rs)
- [src/internal_events/tag_cardinality_limit.rs](src/internal_events/tag_cardinality_limit.rs)
- [src/internal_events/template.rs](src/internal_events/template.rs)
- [src/internal_events/websocket.rs](src/internal_events/websocket.rs)
- [src/internal_events/websocket_server.rs](src/internal_events/websocket_server.rs)
- [src/sources/host_metrics/process.rs](src/sources/host_metrics/process.rs)
- [src/sources/internal_logs.rs](src/sources/internal_logs.rs)
- [src/test_util/components.rs](src/test_util/components.rs)
- [src/trace.rs](src/trace.rs)
- [website/content/en/deprecations/enacted/process-runtime-counter-total-suffix.md](website/content/en/deprecations/enacted/process-runtime-counter-total-suffix.md)
- [website/cue/reference/components.cue](website/cue/reference/components.cue)
- [website/cue/reference/components/sinks.cue](website/cue/reference/components/sinks.cue)
- [website/cue/reference/components/sources.cue](website/cue/reference/components/sources.cue)
- [website/cue/reference/components/sources/internal_metrics.cue](website/cue/reference/components/sources/internal_metrics.cue)
- [website/cue/reference/components/transforms.cue](website/cue/reference/components/transforms.cue)

</details>



## Purpose and Scope

Vector’s internal events system is the instrumentation mechanism used to report operational activity, including component traffic, errors, and buffer utilization. Internal events are implemented as typed values whose `InternalEvent::emit` implementations can update metrics and emit tracing records. This page covers those event types, metric conventions and component-boundary measurements, the `internal_metrics` and `internal_logs` sources, and tracing rate limits. [src/internal_events/common.rs:11-42](), [src/internal_events/socket.rs:30-50](), [lib/vector-buffers/src/topology/channel/limited_queue.rs:29-34]()

Sources: [src/internal_events/common.rs:11-42](), [src/internal_events/socket.rs:30-50](), [lib/vector-buffers/src/topology/channel/limited_queue.rs:29-34]()

## Overview

Internal events connect component behavior to metric and tracing instrumentation. For example, `EndpointBytesReceived` emits a trace record and increments `ComponentReceivedBytesTotal`; `SocketEventsReceived` records received-event and event-byte counters and a histogram. The counter and histogram names are represented by canonical enums, including `CounterName` and `HistogramName`. [src/internal_events/common.rs:45-67](), [src/internal_events/socket.rs:53-75](), [lib/vector-common/src/internal_event/metric_name.rs:3-24](), [lib/vector-common/src/internal_event/metric_name.rs:137-165]()

### Event and metric flow

The following diagram maps system concepts to code entities: component code emits an internal event, its implementation updates metrics and may write tracing records, and the metrics are exposed through the `internal_metrics` source. The source metadata identifies its purpose as exposing Vector’s internal metrics to the pipeline. [src/internal_events/common.rs:45-67](), [src/internal_events/socket.rs:60-75](), [website/cue/reference/components/sources/internal_metrics.cue:3-9]()

**Diagram: Internal event instrumentation mapped to code entities**

```mermaid
flowchart LR
    Component["Component boundary"]
    Event["InternalEvent::emit"]
    Counter["CounterName::ComponentReceivedBytesTotal"]
    Trace["tracing::trace!"]
    Source["internal_metrics"]
    Component -->|"emit event"| Event
    Event -->|"counter!"| Counter
    Event -->|"structured record when implemented"| Trace
    Counter -->|"exposed as internal metric"| Source
```

Sources: [src/internal_events/common.rs:45-67](), [src/internal_events/socket.rs:36-50](), [website/cue/reference/components/sources/internal_metrics.cue:3-9]()

### Internal event implementations

An internal event typically stores the measurements and context needed for instrumentation. Its `emit` method determines which metrics to update and which tracing level and fields to use. For example, `SocketBytesReceived` records a byte counter tagged by protocol and a received-bytes histogram; `SocketBindError` emits an error record and increments `ComponentErrorsTotal` with error classification tags. [src/internal_events/socket.rs:30-50](), [src/internal_events/socket.rs:117-143]()

`emit` is also used as a function in the code shown here: `internal_logs::run` calls `emit(InternalLogsBytesReceived { ... })` and `emit(InternalLogsEventsReceived { ... })` while processing each internal log. [src/sources/internal_logs.rs:168-177]()

Sources: [src/internal_events/socket.rs:30-50](), [src/internal_events/socket.rs:117-143](), [src/sources/internal_logs.rs:168-177]()

## Architecture

Internal-event implementations use the shared `InternalEvent` trait and metric-name types from `vector_lib::internal_event`. Component-specific event structs define the measurements and context; their implementations use metric macros such as `counter!`, `histogram!`, and `gauge!`, and can emit tracing records such as `trace!` or `error!`. [src/internal_events/common.rs:3-9](), [src/internal_events/common.rs:22-42](), [src/internal_events/socket.rs:3-10](), [src/internal_events/file.rs:28-37]()

### Internal event pattern

**Diagram: Event types mapped to shared instrumentation APIs**

```mermaid
classDiagram
    class InternalEvent["vector_lib::internal_event::InternalEvent"] {
        <<trait>>
        +emit(self)
    }
    class EndpointBytesReceived["EndpointBytesReceived"] {
        +byte_size
        +protocol
        +endpoint
        +emit()
    }
    class SocketBytesReceived["SocketBytesReceived"] {
        +mode
        +byte_size
        +emit()
    }
    class FileOpen["FileOpen"] {
        +count
        +emit()
    }
    class CounterName["CounterName"] {
        ComponentReceivedBytesTotal
        ComponentErrorsTotal
    }
    InternalEvent <|.. EndpointBytesReceived
    InternalEvent <|.. SocketBytesReceived
    InternalEvent <|.. FileOpen
    EndpointBytesReceived --> CounterName
    SocketBytesReceived --> CounterName
```

`EndpointBytesReceived` emits a trace record and increments the received-byte counter using `protocol` and `endpoint` tags. `SocketBytesReceived` uses the socket mode as its protocol tag, increments the received-byte counter, and records the received-bytes histogram. `FileOpen` updates the `OpenFiles` gauge. [src/internal_events/common.rs:45-67](), [src/internal_events/socket.rs:30-50](), [src/internal_events/file.rs:28-37]()

Sources: [src/internal_events/common.rs:45-67](), [src/internal_events/socket.rs:30-50](), [src/internal_events/file.rs:28-37]()

### Metric names and naming conventions

`CounterName` is the canonical list of per-component internal counter names. Its derived `Display` and `AsRefStr` implementations use snake-case serialization, so names such as `ComponentReceivedEventsTotal` correspond to `component_received_events_total`. `HistogramName` also uses snake-case serialization and includes names such as `component_received_bytes` and `source_buffer_utilization`. [lib/vector-common/src/internal_event/metric_name.rs:3-24](), [lib/vector-common/src/internal_event/metric_name.rs:137-165]()

| Measurement area | Representative names | Meaning shown by the implementation |
|---|---|---|
| Component event and byte counters | `component_received_events_total`, `component_received_event_bytes_total`, `component_received_bytes_total`, `component_sent_events_total`, `component_sent_event_bytes_total`, `component_sent_bytes_total` | Counters for received or sent events and bytes. [lib/vector-common/src/internal_event/metric_name.rs:6-12]() |
| Errors and drops | `component_errors_total`, `component_discarded_events_total`, `buffer_discarded_events_total` | Counter names for component errors and discarded events. [lib/vector-common/src/internal_event/metric_name.rs:13-24]() |
| Buffer utilization | `source_buffer_utilization`, `transform_buffer_utilization` | Histogram names used for source and transform buffer utilization. [lib/vector-common/src/internal_event/metric_name.rs:139-165]() |
| Component error classification | `error_type`, `stage`, `error_code` | Example tags used when incrementing `component_errors_total`. [src/internal_events/common.rs:22-42](), [src/internal_events/socket.rs:123-141]() |

Sources: [lib/vector-common/src/internal_event/metric_name.rs:3-24](), [lib/vector-common/src/internal_event/metric_name.rs:137-165](), [src/internal_events/common.rs:22-42](), [src/internal_events/socket.rs:123-141]()

Metric tags describe the component or operation context. For example, socket byte metrics use `protocol`, and socket errors include `error_code`, `error_type`, `stage`, and `mode`. The component test utilities define expected tag sets for common source and sink patterns, including `protocol`, `endpoint`, `http_path`, `file`, and `region`. [src/internal_events/socket.rs:36-49](), [src/internal_events/socket.rs:123-141](), [src/test_util/components.rs:26-66]()

Sources: [src/internal_events/socket.rs:36-49](), [src/internal_events/socket.rs:123-141](), [src/test_util/components.rs:26-66]()

### Metric emission at component boundaries

Component-boundary instrumentation distinguishes traffic volume from event volume. Socket implementations, for example, instrument bytes received separately from events received; the event counter and event-byte counter are emitted by `SocketEventsReceived`. [src/internal_events/socket.rs:30-75]()

The component test framework expresses compliance expectations for source, transform, and sink categories. Source tests require byte and event receipt plus event sending; transform tests require receive and send events; push-based sink tests require byte and event sending. It also specifies buffer-metric families for sources and transforms. [src/test_util/components.rs:68-96](), [src/test_util/components.rs:110-155]()

| Component category | Expected internal events | Representative required counters |
|---|---|---|
| Sources | `BytesReceived`, `EventsReceived`, `EventsSent` | `component_received_bytes_total`, `component_received_events_total`, `component_sent_events_total` |
| Transforms | `EventsReceived`, `EventsSent` | `component_received_events_total`, `component_sent_events_total` |
| Push-based sinks | `BytesSent`, `EventsSent` | `component_sent_bytes_total`, `component_sent_events_total` |
| Component error tests | `Error` | `component_errors_total` |

These requirements are defined by `SOURCE_TESTS`, `TRANSFORM_TESTS`, `SINK_TESTS`, and `COMPONENT_TESTS_ERROR`; the table summarizes their declared event and counter lists. [src/test_util/components.rs:110-155]()

Sources: [src/test_util/components.rs:110-155]()

Buffer-channel instrumentation uses `BufferChannelKind::Source` or `BufferChannelKind::Transform` to select metric names. The source and transform variants select their respective utilization histograms and gauges, and can attach an `output` tag when metadata provides one. [lib/vector-buffers/src/topology/channel/limited_queue.rs:29-34](), [lib/vector-buffers/src/topology/channel/limited_queue.rs:109-119](), [lib/vector-buffers/src/topology/channel/limited_queue.rs:136-201]()

The component test requirements specify buffer metric name prefixes and suffixes: source metrics use the `source_buffer_` prefix and require an `output` tag; transform metrics use `transform_buffer_` and have no required tag in this test specification. [src/test_util/components.rs:68-96]()

Sources: [lib/vector-buffers/src/topology/channel/limited_queue.rs:29-34](), [lib/vector-buffers/src/topology/channel/limited_queue.rs:109-119](), [lib/vector-buffers/src/topology/channel/limited_queue.rs:136-201](), [src/test_util/components.rs:68-96]()

## The `internal_metrics` and `internal_logs` Sources

The two sources expose different parts of Vector’s own telemetry: `internal_metrics` exposes internal metrics, while `internal_logs` exposes internal log messages emitted by the running instance. [website/cue/reference/components/sources/internal_metrics.cue:3-9](), [src/sources/internal_logs.rs:25-29]()

### `internal_metrics` source

The component reference defines `internal_metrics` as a source that exposes Vector’s own internal metrics so they can be collected, processed, and routed like other metrics. Its reference metadata declares metrics output, a batch egress method, and no acknowledgements. [website/cue/reference/components/sources/internal_metrics.cue:3-17](), [website/cue/reference/components/sources/internal_metrics.cue:19-26](), [website/cue/reference/components/sources/internal_metrics.cue:39-52]()

The documented metric definitions include process-level and component-level metrics. For example, `active_endpoints` and `component_request_active` are gauges in the `vector` namespace with component tags; `started_total` and `reloaded_total` are counters in that namespace with internal metric tags. [website/cue/reference/components/sources/internal_metrics.cue:54-77](), [website/cue/reference/components/sources/internal_metrics.cue:141-163]()

The component reference defines default internal metric tags `pid` and `host`, and describes them as the process ID and hostname of the Vector instance. [website/cue/reference/components/sources/internal_metrics.cue:39-52]()

Sources: [website/cue/reference/components/sources/internal_metrics.cue:3-26](), [website/cue/reference/components/sources/internal_metrics.cue:39-77](), [website/cue/reference/components/sources/internal_metrics.cue:141-163]()

### `internal_logs` source

`InternalLogsConfig` defines the `internal_logs` source. Its settings allow overriding the host and process-ID field paths, and provide an optional per-source log-namespace setting. By default, the host field follows the global `log_schema.host_key`, and the process-ID field is `pid`. [src/sources/internal_logs.rs:25-54](), [src/sources/internal_logs.rs:56-69]()

When building the source, `InternalLogsConfig::build` subscribes with `TraceSubscription::subscribe()`, resolves the log namespace, and creates the `run` future. The source declares a log output and reports that it cannot acknowledge events. [src/sources/internal_logs.rs:105-143]()

**Diagram: `TraceSubscription` to `SourceSender` mapped to code entities**

```mermaid
flowchart LR
    TraceInit["trace::init"]
    Broadcast["BroadcastLayer"]
    Subscription["TraceSubscription::subscribe"]
    Early["TraceSubscription::buffered_events"]
    Stream["TraceSubscription::into_stream"]
    Run["internal_logs::run"]
    Metadata["LogNamespace::insert_source_metadata"]
    Sender["SourceSender"]
    TraceInit --> Broadcast
    Broadcast --> Subscription
    Subscription --> Early
    Subscription --> Stream
    Early --> Run
    Stream --> Run
    Run --> Metadata
    Metadata --> Sender
```

`internal_logs::run` prepends events captured during early buffering to the subscription stream, then stops the stream when shutdown is signaled. For each log, it emits internal byte- and event-received instrumentation, adds hostname metadata when available, adds process-ID metadata according to configuration, and forwards the event. [src/sources/internal_logs.rs:145-177](), [src/sources/internal_logs.rs:179-196]()

Sources: [src/trace.rs:38-57](), [src/sources/internal_logs.rs:105-127](), [src/sources/internal_logs.rs:145-196]()

The `internal_logs` processing loop warns in a code comment that it must not generate logs that would keep the loop running indefinitely, because it consumes the internal log stream. [src/sources/internal_logs.rs:163-167]()

Sources: [src/sources/internal_logs.rs:163-167]()

## Rate-Limited Tracing and the `tracing-limit` Crate

`trace::init` configures tracing layers, including a `RateLimitedLayer` for formatted output and an optional rate-limited broadcast layer. It accepts `internal_log_rate_limit` for the formatter and an optional `broadcast_rate_limit` for the layer that feeds the `internal_logs` source. [src/trace.rs:63-71](), [src/trace.rs:79-103](), [src/trace.rs:122-145]()

The source comments specify that the broadcast layer is unlimited by default so users can capture all internal Vector logs; callers can opt into a broadcast limit by passing `Some(rate)`. The formatter is rate-limited in both JSON and non-JSON branches using `internal_log_rate_limit`. [src/trace.rs:79-94](), [src/trace.rs:122-145]()

**Diagram: tracing layer configuration mapped to code entities**

```mermaid
flowchart TD
    Init["trace::init"]
    MetricsLayer["MetricsLayer"]
    RateArgument{"broadcast_rate_limit"}
    RateLimitedBroadcast["RateLimitedLayer::new(BroadcastLayer::new())"]
    UnlimitedBroadcast["BroadcastLayer::new()"]
    Formatter["tracing_subscriber::fmt::layer"]
    RateLimitedFormatter["RateLimitedLayer::new(formatter)"]
    Logs["internal_logs::TraceSubscription"]
    Init --> MetricsLayer
    Init --> RateArgument
    RateArgument -->|"Some(rate)"| RateLimitedBroadcast
    RateArgument -->|"None"| UnlimitedBroadcast
    RateLimitedBroadcast --> Logs
    UnlimitedBroadcast --> Logs
    Init --> Formatter
    Formatter --> RateLimitedFormatter
```

The diagram shows the layer construction in `trace::init`: the broadcast branch depends on whether `broadcast_rate_limit` is present, while the formatter is wrapped in a rate-limited layer in either output-format branch. [src/trace.rs:76-103](), [src/trace.rs:122-145]()

Sources: [src/trace.rs:76-103](), [src/trace.rs:122-145]()

The `metrics_layer_enabled` helper disables the tracing-to-metrics integration when `DISABLE_INTERNAL_METRICS_TRACING_INTEGRATION` is set to the string `true`; otherwise, `init` conditionally adds `MetricsLayer` filtered to `INFO` level. [src/trace.rs:59-61](), [src/trace.rs:76-78]()

Sources: [src/trace.rs:59-61](), [src/trace.rs:76-78]()

## Tracing Subscriptions and Buffering

`src/trace.rs` maintains an early log buffer, a flag controlling whether logs should be buffered, a list of subscribers awaiting buffered logs, and a broadcast sender for logs after topology initialization. The file comments describe the early buffer as holding internal log events between tracing initialization and the point when the topology reports successful startup. [src/trace.rs:38-57]()

`internal_logs::run` retrieves `subscription.buffered_events()` and chains those events ahead of `subscription.into_stream()`, then applies `take_until(shutdown)`. This preserves early buffered events before consuming the live stream. [src/sources/internal_logs.rs:156-161]()

**Diagram: early and live internal-log paths mapped to code entities**

```mermaid
flowchart LR
    EarlyBuffer["trace::BUFFER"]
    BufferedRead["TraceSubscription::buffered_events"]
    BroadcastSender["trace::SENDER"]
    LiveStream["TraceSubscription::into_stream"]
    Chain["stream::iter(...).chain(...)"]
    Shutdown["ShutdownSignal"]
    InternalLogsRun["internal_logs::run"]
    EarlyBuffer --> BufferedRead
    BufferedRead --> Chain
    BroadcastSender --> LiveStream
    LiveStream --> Chain
    Chain --> InternalLogsRun
    Shutdown --> InternalLogsRun
```

`BUFFER` and `SENDER` are declared in `src/trace.rs`; the source-side chaining and shutdown behavior are implemented in `internal_logs::run`. [src/trace.rs:38-57](), [src/sources/internal_logs.rs:145-161]()

Sources: [src/trace.rs:38-57](), [src/sources/internal_logs.rs:145-161]()

## Metric Compliance and Practical Conventions

`src/test_util/components.rs` provides component-compliance test specifications that list expected internal event suffixes, counter names, and, for sources and transforms, buffer-metric requirements. These specifications make event and metric expectations explicit for the component categories represented in the test framework. [src/test_util/components.rs:5-8](), [src/test_util/components.rs:98-108](), [src/test_util/components.rs:110-155]()

| Test specification | Required event suffixes | Counter requirements |
|---|---|---|
| `SOURCE_TESTS` | `BytesReceived`, `EventsReceived`, `EventsSent` | Tagged `component_received_bytes_total`; untagged received and sent event counters. [src/test_util/components.rs:110-121]() |
| `TRANSFORM_TESTS` | `EventsReceived`, `EventsSent` | Untagged received and sent event counters. [src/test_util/components.rs:131-142]() |
| `SINK_TESTS` | `BytesSent`, `EventsSent` | Tagged `component_sent_bytes_total`; untagged sent event counters. [src/test_util/components.rs:144-155]() |
| `COMPONENT_TESTS_ERROR` | `Error` | Tagged `component_errors_total`. [src/test_util/components.rs:123-129]() |

The test utility also declares shared tag sets for source, sink, HTTP, socket, file, and AWS patterns. File-based internal metrics can optionally include a `file` tag; the configuration explicitly notes that this tag has unbounded cardinality. [src/test_util/components.rs:26-66](), [src/internal_events/file.rs:15-26]()

Sources: [src/test_util/components.rs:26-66](), [src/test_util/components.rs:110-155](), [src/internal_events/file.rs:15-26]()

---

# Page: Fanout and Event Distribution

# Fanout and Event Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-buffers/benches/common.rs](lib/vector-buffers/benches/common.rs)
- [lib/vector-buffers/examples/buffer_perf.rs](lib/vector-buffers/examples/buffer_perf.rs)
- [lib/vector-buffers/src/config.rs](lib/vector-buffers/src/config.rs)
- [lib/vector-buffers/src/lib.rs](lib/vector-buffers/src/lib.rs)
- [lib/vector-buffers/src/topology/builder.rs](lib/vector-buffers/src/topology/builder.rs)
- [lib/vector-buffers/src/topology/channel/sender.rs](lib/vector-buffers/src/topology/channel/sender.rs)
- [lib/vector-buffers/src/topology/channel/tests.rs](lib/vector-buffers/src/topology/channel/tests.rs)
- [lib/vector-buffers/src/topology/test_util.rs](lib/vector-buffers/src/topology/test_util.rs)
- [lib/vector-core/src/fanout.rs](lib/vector-core/src/fanout.rs)
- [src/sinks/vector/compression.rs](src/sinks/vector/compression.rs)
- [src/sinks/vector/config.rs](src/sinks/vector/config.rs)
- [src/sinks/vector/mod.rs](src/sinks/vector/mod.rs)
- [src/sinks/vector/service.rs](src/sinks/vector/service.rs)
- [src/sinks/vector/sink.rs](src/sinks/vector/sink.rs)
- [src/sources/vector/mod.rs](src/sources/vector/mod.rs)
- [src/topology/test/backpressure.rs](src/topology/test/backpressure.rs)
- [tests/antithesis/scenarios/vector_to_vector_e2e_disk/head.yaml](tests/antithesis/scenarios/vector_to_vector_e2e_disk/head.yaml)
- [website/cue/reference/components/sinks/generated/vector.cue](website/cue/reference/components/sinks/generated/vector.cue)

</details>



## Purpose and Scope

This page describes how Vector’s `Fanout` distributes event arrays to downstream component buffers, how `ControlMessage` operations change fanout membership, and how the `vector` source and sink transfer events between Vector instances. [lib/vector-core/src/fanout.rs:15-65](), [src/sources/vector/mod.rs:46-50](), [src/sinks/vector/config.rs:48-119]()

Sources: [lib/vector-core/src/fanout.rs:15-65](), [src/sources/vector/mod.rs:46-50](), [src/sinks/vector/config.rs:48-119]()

## Overview

`Fanout` holds downstream senders keyed by `ComponentKey`. Its `new` method creates both a fanout and an unbounded control-message channel; the returned `ControlChannel` lets other code request changes to the fanout’s outputs. [lib/vector-core/src/fanout.rs:46-65]()

Each output sender wraps a `BufferSender<EventArray>`. A fanout therefore distributes to component buffers, rather than sending directly to sink or transform implementations. [lib/vector-core/src/fanout.rs:8-12](), [lib/vector-core/src/fanout.rs:15-29]()

**Natural Language to Code Entity Space: Fanout and Topology Buffers**

Title: Fanout Output and Control Connections

```mermaid
graph LR
    Upstream["Upstream component"]
    Fanout["Fanout"]
    BufferA["BufferSender<EventArray> for ComponentKey A"]
    BufferB["BufferSender<EventArray> for ComponentKey B"]
    ControlTx["ControlChannel: UnboundedSender<ControlMessage>"]
    ControlRx["Fanout.control_channel: UnboundedReceiver<ControlMessage>"]

    Upstream -->|"EventArray"| Fanout
    Fanout -->|"send to output"| BufferA
    Fanout -->|"send to output"| BufferB
    ControlTx -->|"ControlMessage"| ControlRx
    ControlRx --> Fanout
```

Sources: [lib/vector-core/src/fanout.rs:8-12](), [lib/vector-core/src/fanout.rs:15-29](), [lib/vector-core/src/fanout.rs:46-65]()

## Fanout Architecture

### Core Types

| Type | Role |
|---|---|
| `Fanout` | Stores output senders, receives control messages, and identifies the upstream component. [lib/vector-core/src/fanout.rs:48-52]() |
| `ControlMessage` | Enumerates operations that add, remove, pause, or replace an output. [lib/vector-core/src/fanout.rs:15-30]() |
| `ControlChannel` | Alias for `mpsc::UnboundedSender<ControlMessage>`, returned alongside a new `Fanout`. [lib/vector-core/src/fanout.rs:44-65]() |
| `BufferSender<EventArray>` | The output sender type held by the fanout. [lib/vector-core/src/fanout.rs:8-12](), [lib/vector-core/src/fanout.rs:15-29]() |

Sources: [lib/vector-core/src/fanout.rs:8-12](), [lib/vector-core/src/fanout.rs:15-65]()

**Code Entity Space: Fanout State and Protocol**

Title: Fanout Types

```mermaid
classDiagram
    class Fanout {
        -IndexMap~ComponentKey, Option~Sender~~ senders
        -UnboundedReceiver~ControlMessage~ control_channel
        -ComponentKey upstream_component
        +new(upstream_component) Fanout, ControlChannel
        +add(id, sink)
        +recv_control_message() bool
    }

    class ControlMessage {
        <<enumeration>>
        Add(ComponentKey, BufferSender<EventArray>)
        Remove(ComponentKey)
        Pause(ComponentKey)
        Replace(ComponentKey, BufferSender<EventArray>)
    }

    class ControlChannel {
        <<type alias>>
        UnboundedSender~ControlMessage~
    }

    Fanout --> ControlMessage : processes
    ControlChannel --> ControlMessage : carries
    Fanout --> BufferSender : stores outputs
```

Sources: [lib/vector-core/src/fanout.rs:15-30](), [lib/vector-core/src/fanout.rs:44-65]()

### Fanout State and Output Membership

`Fanout.senders` is an `IndexMap<ComponentKey, Option<Sender>>`. An entry with `Some(Sender)` represents a present output; an entry with `None` represents an output that has been paused and is awaiting replacement. [lib/vector-core/src/fanout.rs:48-52](), [lib/vector-core/src/fanout.rs:102-114]()

`add` inserts a new output and asserts that the component key is not already present. `remove` deletes an existing key and asserts that it exists. `pause` takes the sender out of a known entry, leaving the entry present but empty; `replace` fills such an empty entry with a new sender and asserts that the old sender was absent. Invalid or unexpected operations panic, including replacing an unknown output or replacing an output that is still present. [lib/vector-core/src/fanout.rs:67-114]()

Sources: [lib/vector-core/src/fanout.rs:48-52](), [lib/vector-core/src/fanout.rs:67-114]()

## Control Message Protocol

`ControlMessage` defines four operations: `Add(ComponentKey, BufferSender<EventArray>)`, `Remove(ComponentKey)`, `Pause(ComponentKey)`, and `Replace(ComponentKey, BufferSender<EventArray>)`. The enum’s custom `Debug` implementation reports the operation and component key, without formatting the sender itself. [lib/vector-core/src/fanout.rs:15-42]()

| Operation | Effect |
|---|---|
| `Add` | Adds an output for a key that is not already present. [lib/vector-core/src/fanout.rs:15-18](), [lib/vector-core/src/fanout.rs:67-78]() |
| `Remove` | Removes an existing output key. [lib/vector-core/src/fanout.rs:19-20](), [lib/vector-core/src/fanout.rs:80-85]() |
| `Pause` | Takes the sender from an existing output, leaving it awaiting replacement. [lib/vector-core/src/fanout.rs:21-27](), [lib/vector-core/src/fanout.rs:102-114]() |
| `Replace` | Installs a sender into an existing empty output entry. [lib/vector-core/src/fanout.rs:28-30](), [lib/vector-core/src/fanout.rs:87-100]() |

Sources: [lib/vector-core/src/fanout.rs:15-42](), [lib/vector-core/src/fanout.rs:67-114]()

### Message Processing and Replacement

`recv_control_message` awaits a message from the fanout’s control receiver. When one arrives, it calls `apply_control_message` and returns `true`; when the channel is closed, it returns `false`. `apply_control_message` dispatches each enum variant to the corresponding membership operation. [lib/vector-core/src/fanout.rs:116-142]()

When any output entry is empty, `wait_for_replacements` continues receiving and applying control messages until all entries have senders again. The method’s documented guarantee is that the fanout’s senders are ready for the next send when it returns, assuming the paused entries are replaced. If the control channel closes while entries remain empty, the implementation does not terminate the loop with an error or panic; its comment describes this as an unrecoverable state associated with a failed reload. [lib/vector-core/src/fanout.rs:144-172]()

**Natural Language to Code Entity Space: Dynamic Output Replacement**

Title: Pause and Replace Control Flow

```mermaid
sequenceDiagram
    participant Controller as ControlChannel sender
    participant Fanout as Fanout
    participant Outputs as Fanout.senders

    Controller->>Fanout: "Pause(ComponentKey)"
    Fanout->>Outputs: "take sender; retain empty entry"
    Note over Fanout,Outputs: "Empty entry means replacement is pending"
    Controller->>Fanout: "Replace(ComponentKey, BufferSender<EventArray>)"
    Fanout->>Outputs: "install sender in empty entry"
    Fanout->>Fanout: "wait_for_replacements continues until no entries are empty"
```

Sources: [lib/vector-core/src/fanout.rs:21-30](), [lib/vector-core/src/fanout.rs:87-114](), [lib/vector-core/src/fanout.rs:144-172]()

## Event Distribution and Backpressure

### Sending to Multiple Outputs

The fanout’s output type is `BufferSender<EventArray>`, and the module imports `EventArray` and `EventContainer` for event handling. [lib/vector-core/src/fanout.rs:8-12]() The supplied file excerpt does not show the implementation of the send path, so this page does not specify its polling strategy, cloning behavior, or completion semantics.

Sources: [lib/vector-core/src/fanout.rs:8-12]()

### Buffers and Backpressure

Vector’s buffer library provides bounded channel-like buffers in in-memory and on-disk variants. [lib/vector-buffers/src/lib.rs:1-4]() Its `WhenFull` policy controls what happens when a buffer is full: `Block` waits for space and propagates backpressure, `DropNewest` drops the event, and `Overflow` attempts to send to the next configured buffer stage. [lib/vector-buffers/src/lib.rs:46-76]()

`TopologyBuilder` builds buffer stages from the inside out and validates their `WhenFull` configuration. In particular, the last stage cannot use `Overflow`, and a stage preceding another stage cannot use `Block` or `DropNewest`. [lib/vector-buffers/src/topology/builder.rs:73-97](), [lib/vector-buffers/src/topology/builder.rs:115-140]()

A sender adapter dispatches sends to either a `LimitedSender` for the in-memory channel or a disk-v2 writer. [lib/vector-buffers/src/topology/channel/sender.rs:16-24](), [lib/vector-buffers/src/topology/channel/sender.rs:58-97]()

Sources: [lib/vector-buffers/src/lib.rs:1-4](), [lib/vector-buffers/src/lib.rs:46-76](), [lib/vector-buffers/src/topology/builder.rs:73-97](), [lib/vector-buffers/src/topology/builder.rs:115-140](), [lib/vector-buffers/src/topology/channel/sender.rs:16-24](), [lib/vector-buffers/src/topology/channel/sender.rs:58-97]()

### Backpressure Tests

Topology tests cover the effect of downstream buffer behavior on sources. `serial_backpressure` checks a single source and sink; `default_fan_out` checks a source with two sinks; and `buffer_drop_fan_out` checks that a sink configured to drop newest events does not add backpressure in the same way as a blocking sink. [src/topology/test/backpressure.rs:26-53](), [src/topology/test/backpressure.rs:55-84](), [src/topology/test/backpressure.rs:86-124]()

Sources: [src/topology/test/backpressure.rs:26-53](), [src/topology/test/backpressure.rs:55-84](), [src/topology/test/backpressure.rs:86-124]()

## Vector-to-Vector Source and Sink

The `vector` source and sink allow one Vector instance to receive events from another using the Vector gRPC protocol. The source configuration defines a listening socket address; the sink configuration selects a downstream address or routing configuration. [src/sources/vector/mod.rs:132-158](), [src/sinks/vector/config.rs:48-88]()

Sources: [src/sources/vector/mod.rs:132-158](), [src/sinks/vector/config.rs:48-88]()

### `vector` Source

The source’s internal `Service` implements `proto::Service` and holds a `SourceSender`, an acknowledgement setting, and a log namespace. Its `push_events` method converts each protocol event wrapper into an `Event`; a decoding failure emits `GrpcEventDecodeError` and returns an invalid-argument status. An empty request returns successfully without sending a batch. [src/sources/vector/mod.rs:46-69]()

For nonempty batches, the source inserts standard Vector source metadata into log events, registers and emits received-event count and byte-size telemetry, and applies a `BatchNotifier` when acknowledgements are enabled. It sends the event batch through `SourceSender::send_batch`; a send failure is returned as an unavailable status. [src/sources/vector/mod.rs:74-101]()

`handle_batch_status` awaits the batch status when a receiver is available. It maps `Errored` to an internal error, `Rejected` to data loss, and `Delivered` to success. [src/sources/vector/mod.rs:119-130]()

The shown `VectorConfig` fields include the listening `address`, optional TLS configuration, acknowledgements, gRPC keepalive settings, and an optional log-namespace override. Its default address is `0.0.0.0:6000`. [src/sources/vector/mod.rs:132-158](), [src/sources/vector/mod.rs:171-182]()

Sources: [src/sources/vector/mod.rs:46-69](), [src/sources/vector/mod.rs:74-101](), [src/sources/vector/mod.rs:119-130](), [src/sources/vector/mod.rs:132-158](), [src/sources/vector/mod.rs:171-182]()

### `vector` Sink

`src/sinks/vector` defines the sink module, configuration, service, sink, and compression modules. The `VectorConfig` shown in `src/sinks/vector/config.rs` accepts either the deprecated `address` option or `routing`, but the two are mutually exclusive. Routing configuration describes one or more downstream endpoints. [src/sinks/vector/mod.rs:4-9](), [src/sinks/vector/config.rs:48-88]()

The configuration supports `none`, `gzip`, and `zstd` request compression, batch settings, request settings, optional TLS, optional HTTP/2 keepalive, and acknowledgements. [src/sinks/vector/config.rs:90-119]() The address documentation states that an omitted scheme defaults to HTTPS, while `http://` explicitly selects a non-TLS connection. [src/sinks/vector/config.rs:59-80]()

Sources: [src/sinks/vector/mod.rs:4-9](), [src/sinks/vector/config.rs:48-88](), [src/sinks/vector/config.rs:90-119]()

### Pipeline Chaining

Title: Vector Sink to Vector Source

```mermaid
sequenceDiagram
    participant Sink as "VectorConfig sink"
    participant RPC as "Vector gRPC protocol"
    participant Service as "src/sources/vector Service"
    participant Pipeline as "SourceSender"

    Sink->>RPC: "PushEventsRequest"
    RPC->>Service: "push_events"
    Service->>Service: "Event::try_from wrappers"
    Service->>Pipeline: "send_batch(events)"
    Pipeline-->>Service: "batch delivery status when acknowledgements enabled"
    Service-->>RPC: "PushEventsResponse or gRPC Status"
    RPC-->>Sink: "response"
```

Sources: [src/sinks/vector/config.rs:48-119](), [src/sources/vector/mod.rs:46-69](), [src/sources/vector/mod.rs:74-103](), [src/sources/vector/mod.rs:119-130]()

---

# Page: Codecs: Encoding and Decoding

# Codecs: Encoding and Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/codecs/benches/codecs/otlp.rs](lib/codecs/benches/codecs/otlp.rs)
- [lib/codecs/src/decoding/config.rs](lib/codecs/src/decoding/config.rs)
- [lib/codecs/src/decoding/decoder.rs](lib/codecs/src/decoding/decoder.rs)
- [lib/codecs/src/decoding/format/mod.rs](lib/codecs/src/decoding/format/mod.rs)
- [lib/codecs/src/decoding/format/otlp.rs](lib/codecs/src/decoding/format/otlp.rs)
- [lib/codecs/src/decoding/format/protobuf.rs](lib/codecs/src/decoding/format/protobuf.rs)
- [lib/codecs/src/decoding/format/vrl.rs](lib/codecs/src/decoding/format/vrl.rs)
- [lib/codecs/src/decoding/framing/chunked_gelf.rs](lib/codecs/src/decoding/framing/chunked_gelf.rs)
- [lib/codecs/src/decoding/mod.rs](lib/codecs/src/decoding/mod.rs)
- [lib/codecs/src/encoding/chunking/mod.rs](lib/codecs/src/encoding/chunking/mod.rs)
- [lib/codecs/src/encoding/config.rs](lib/codecs/src/encoding/config.rs)
- [lib/codecs/src/encoding/encoder.rs](lib/codecs/src/encoding/encoder.rs)
- [lib/codecs/src/encoding/format/arrow.rs](lib/codecs/src/encoding/format/arrow.rs)
- [lib/codecs/src/encoding/format/avro.rs](lib/codecs/src/encoding/format/avro.rs)
- [lib/codecs/src/encoding/format/cef.rs](lib/codecs/src/encoding/format/cef.rs)
- [lib/codecs/src/encoding/format/csv.rs](lib/codecs/src/encoding/format/csv.rs)
- [lib/codecs/src/encoding/format/gelf.rs](lib/codecs/src/encoding/format/gelf.rs)
- [lib/codecs/src/encoding/format/json.rs](lib/codecs/src/encoding/format/json.rs)
- [lib/codecs/src/encoding/format/logfmt.rs](lib/codecs/src/encoding/format/logfmt.rs)
- [lib/codecs/src/encoding/format/mod.rs](lib/codecs/src/encoding/format/mod.rs)
- [lib/codecs/src/encoding/format/native_json.rs](lib/codecs/src/encoding/format/native_json.rs)
- [lib/codecs/src/encoding/format/parquet.rs](lib/codecs/src/encoding/format/parquet.rs)
- [lib/codecs/src/encoding/format/protobuf.rs](lib/codecs/src/encoding/format/protobuf.rs)
- [lib/codecs/src/encoding/format/text.rs](lib/codecs/src/encoding/format/text.rs)
- [lib/codecs/src/encoding/mod.rs](lib/codecs/src/encoding/mod.rs)
- [lib/codecs/src/encoding/serializer.rs](lib/codecs/src/encoding/serializer.rs)
- [lib/codecs/src/encoding/transformer.rs](lib/codecs/src/encoding/transformer.rs)
- [lib/codecs/src/lib.rs](lib/codecs/src/lib.rs)
- [lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/README.md](lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/README.md)
- [lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/logs/v1/logs.proto](lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/logs/v1/logs.proto)
- [lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/metrics/v1/metrics.proto](lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/metrics/v1/metrics.proto)
- [lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/trace/v1/trace.proto](lib/opentelemetry-proto/src/proto/opentelemetry-proto/opentelemetry/proto/trace/v1/trace.proto)
- [src/sinks/util/encoding.rs](src/sinks/util/encoding.rs)
- [src/sinks/util/statistic.rs](src/sinks/util/statistic.rs)

</details>



## Purpose and scope

The `lib/codecs` crate provides support for transforming between byte streams, byte messages, byte frames, and structured events. Its public API is organized around decoding and encoding, with separate framing, format, serializer, and decompression components. [lib/codecs/src/lib.rs:1-16]()

This page describes the crate’s decoding and encoding paths, representative format implementations, framing choices, decompression, and how sink encoding uses the codec API. The public codec exports also include formats whose implementation files are not included in the supplied excerpts; descriptions of those formats below are therefore limited to what those exports establish. [lib/codecs/src/lib.rs:17-43]()

Sources: [lib/codecs/src/lib.rs:1-43]()

## Codec responsibilities and data flow

At a high level, decoding turns incoming bytes into frames and then parses those frames into events. Encoding performs the reverse: it serializes events into bytes and, when configured with a framer, applies framing to the serialized output. The codec crate exposes these as distinct decoding and encoding modules. [lib/codecs/src/lib.rs:1-16]()

**Diagram: From byte input to events and back through the codec API**

```mermaid
flowchart LR
    Input["Byte stream or byte message"] --> FramingConfig["FramingConfig"]
    FramingConfig --> Framer["Framer and framing decoders"]
    Framer --> Frame["Byte frame"]
    Frame --> Deserializer["Deserializer format"]
    Deserializer --> Event["Event"]
    Event --> Serializer["Serializer format"]
    Serializer --> EncodedBytes["Serialized bytes"]
    EncodedBytes --> EncoderFramer["Encoding Framer"]
    EncoderFramer --> Output["Framed bytes"]
```

Sources: [lib/codecs/src/lib.rs:1-16](), [lib/codecs/src/decoding/mod.rs:1-9](), [lib/codecs/src/decoding/mod.rs:88-123](), [lib/codecs/src/encoding/mod.rs:1-10]()

The decoding API exposes `DecodingConfig`, `Decoder`, deserializer types, framing decoders, and decompression types. The encoding API exposes `EncodingConfig`, `Encoder`, `Serializer`, `Framer`, and format serializers. [lib/codecs/src/lib.rs:17-40]()

**Diagram: Natural language stages mapped to codec code entities**

```mermaid
flowchart LR
    BytesIn["Incoming bytes"] --> DecoderFramedRead["DecoderFramedRead"]
    DecoderFramedRead --> Decoder["Decoder"]
    Decoder --> Framer["Framer"]
    Framer --> BoxedFramer["BoxedFramer"]
    Framer --> FormatDeserializer["format::Deserializer"]
    FormatDeserializer --> Events["Event"]
    Events --> Encoder["Encoder"]
    Encoder --> Serializer["Serializer"]
    Encoder --> EncodingFramer["Framer"]
    EncodingFramer --> BytesOut["Outgoing bytes"]
```

Sources: [lib/codecs/src/lib.rs:8-16](), [lib/codecs/src/decoding/mod.rs:4-16](), [lib/codecs/src/encoding/mod.rs:4-10]()

## Decoding

### Framing

Framing determines how event boundaries are identified in raw bytes. `FramingConfig` is a tagged configuration enum whose `build` method selects and builds the corresponding `Framer` implementation. The available variants shown are `Bytes`, `CharacterDelimited`, `LengthDelimited`, `NewlineDelimited`, `OctetCounting`, `ChunkedGelf`, and `VarintLengthDelimited`. [lib/codecs/src/decoding/mod.rs:88-123](), [lib/codecs/src/decoding/mod.rs:167-177]()

| Framing method | Boundary convention |
|---|---|
| `Bytes` | Uses the underlying I/O boundaries as frames. [lib/codecs/src/decoding/mod.rs:97-100]() |
| `CharacterDelimited` | Separates frames with a configured character. [lib/codecs/src/decoding/mod.rs:101-103]() |
| `LengthDelimited` | Uses an unsigned big-endian 32-bit length prefix. [lib/codecs/src/decoding/mod.rs:104-106]() |
| `NewlineDelimited` | Separates frames with a newline. [lib/codecs/src/decoding/mod.rs:107-109]() |
| `OctetCounting` | Uses the octet-counting format. [lib/codecs/src/decoding/mod.rs:110-113]() |
| `ChunkedGelf` | Reassembles chunked GELF messages. [lib/codecs/src/decoding/mod.rs:115-118]() |
| `VarintLengthDelimited` | Uses a varint length prefix, compatible with protobuf length-delimited encoding. [lib/codecs/src/decoding/mod.rs:120-123]() |

The framing configuration’s `build` method matches each variant to its decoder configuration’s `build` method, producing the corresponding `Framer` variant. [lib/codecs/src/decoding/mod.rs:167-177]()

Sources: [lib/codecs/src/decoding/mod.rs:88-123](), [lib/codecs/src/decoding/mod.rs:167-177]()

### Framing errors and parsing errors

The decoding error type distinguishes failures to create frames from failures to parse a frame. `Error::FramingError` wraps a framing error, while `Error::ParsingError` wraps a `vector_common::Error`. Parsing errors are considered recoverable by `StreamDecodingError::can_continue`; framing errors delegate that decision to the wrapped error. [lib/codecs/src/decoding/mod.rs:51-60](), [lib/codecs/src/decoding/mod.rs:79-86]()

Sources: [lib/codecs/src/decoding/mod.rs:51-86]()

### Deserializers

The decoding module exports deserializer configurations and implementations for bytes, GELF, InfluxDB, JSON, MessagePack, native, native JSON, and protobuf. Syslog and OTLP deserializers are conditionally exported behind the `syslog` and `opentelemetry` features, respectively. The module also imports Avro and VRL deserializer types for its decoding configuration machinery. [lib/codecs/src/decoding/mod.rs:18-29](), [lib/codecs/src/decoding/mod.rs:48-49]()

| Format or family | Code entities and behavior established by the supplied files |
|---|---|
| JSON | `JsonDeserializer` and `JsonDeserializerConfig` are public decoding exports. [lib/codecs/src/decoding/mod.rs:18-25]() |
| Syslog | `SyslogDeserializer` and its configuration are exported when the `syslog` feature is enabled. [lib/codecs/src/decoding/mod.rs:26-29]() |
| Protobuf | `ProtobufDeserializerConfig` builds a `ProtobufDeserializer` using a descriptor set and message type. Parsing decodes a `DynamicMessage`, converts it to a VRL `Value`, and returns a log event. [lib/codecs/src/decoding/format/protobuf.rs:24-48](), [lib/codecs/src/decoding/format/protobuf.rs:108-113](), [lib/codecs/src/decoding/format/protobuf.rs:144-183]() |
| OTLP | `OtlpDeserializer` tries configured signal types in priority order. The implementation uses protobuf deserializers for logs, metrics, and traces; incoming OTLP metrics are represented as logs that preserve OTLP format. [lib/codecs/src/decoding/format/otlp.rs:36-58](), [lib/codecs/src/decoding/format/otlp.rs:95-118](), [lib/codecs/src/decoding/format/otlp.rs:170-185]() |
| GELF | `GelfDeserializer` and its configuration are public decoding exports. [lib/codecs/src/decoding/mod.rs:18-25]() |
| Native | `NativeDeserializer` and `NativeJsonDeserializer`, with their configurations, are public decoding exports. [lib/codecs/src/decoding/mod.rs:18-25]() |
| Avro and VRL | The decoding module imports `AvroDeserializer` and `VrlDeserializer` and their configurations. [lib/codecs/src/decoding/mod.rs:48-49]() |

Protobuf configuration includes the descriptor-set path, message type, and `use_json_names` option. The latter selects protobuf JSON field names instead of protobuf field names. Its configured output type is `DataType::Log`; during parsing, `LogNamespace::Legacy` may receive a timestamp if the configured timestamp field is absent. [lib/codecs/src/decoding/format/protobuf.rs:24-48](), [lib/codecs/src/decoding/format/protobuf.rs:76-106](), [lib/codecs/src/decoding/format/protobuf.rs:159-183]()

OTLP configuration controls which signal types are attempted and their order. By default, the configured order is logs, metrics, then traces; duplicate signal types are removed while preserving order. The deserializer uses the embedded OTLP descriptor set and enables JSON field names when constructing its protobuf deserializers. [lib/codecs/src/decoding/format/otlp.rs:36-58](), [lib/codecs/src/decoding/format/otlp.rs:126-167]()

**Diagram: Protobuf and OTLP parsing entities**

```mermaid
flowchart LR
    Frame["Byte frame"] --> ProtobufDeserializer["ProtobufDeserializer"]
    ProtobufDeserializer --> DynamicMessage["DynamicMessage::decode"]
    DynamicMessage --> ProtoToValue["proto_to_value"]
    ProtoToValue --> LogEvent["Event::Log"]
    Frame --> OtlpDeserializer["OtlpDeserializer"]
    OtlpDeserializer --> Signals["OtlpSignalType priority order"]
    Signals --> LogsDeserializer["logs_deserializer"]
    Signals --> MetricsDeserializer["metrics_deserializer"]
    Signals --> TracesDeserializer["traces_deserializer"]
    LogsDeserializer --> OtlpLog["Event::Log"]
    MetricsDeserializer --> OtlpMetricLog["OTLP-preserving Event::Log"]
    TracesDeserializer --> OtlpTrace["Event::Trace"]
```

Sources: [lib/codecs/src/decoding/format/protobuf.rs:144-183](), [lib/codecs/src/decoding/format/otlp.rs:95-118](), [lib/codecs/src/decoding/format/otlp.rs:126-167](), [lib/codecs/src/decoding/format/otlp.rs:170-185]()

### Chunked GELF framing and decompression

`ChunkedGelfDecoderConfig::build` constructs a `ChunkedGelfDecoder` from timeout, pending-message, maximum-length, and decompression options. The options include a message-completion timeout, a limit on pending incomplete messages, a maximum message payload length, and a decompression mode. [lib/codecs/src/decoding/framing/chunked_gelf.rs:47-67](), [lib/codecs/src/decoding/framing/chunked_gelf.rs:69-114]()

The defaults shown are a five-second timeout, a maximum of 4096 pending incomplete messages, and a maximum payload length of 128 MiB per message. The decoder also bounds aggregate buffered payload across incomplete messages to 128 MiB by default; raising the per-message maximum raises that aggregate limit to the same value. Unchunked messages are not buffered and are not subject to those two limits. [lib/codecs/src/decoding/framing/chunked_gelf.rs:21-29](), [lib/codecs/src/decoding/framing/chunked_gelf.rs:69-109]()

`ChunkedGelfDecompressionConfig` supports automatic detection, gzip, zlib, or no decompression. In automatic mode, `get_decompression` selects an implementation based on message magic bytes. [lib/codecs/src/decoding/framing/chunked_gelf.rs:111-149]()

Sources: [lib/codecs/src/decoding/framing/chunked_gelf.rs:21-29](), [lib/codecs/src/decoding/framing/chunked_gelf.rs:47-67](), [lib/codecs/src/decoding/framing/chunked_gelf.rs:69-149]()

### General decompression API

The decoding module publicly exports `DecompressionAlgorithm`, `DecompressionConfig`, and `Decompressor`. The supplied excerpts establish these API names but do not show their algorithm-selection or streaming implementation details. [lib/codecs/src/decoding/mod.rs:14-17]()

Sources: [lib/codecs/src/decoding/mod.rs:14-17]()

## Encoding

### Encoder, serializer, and framing APIs

The encoding module separates serializer formats from framing. It exports `Serializer` and `SerializerConfig`, encoding configuration types, encoder types, framing types, and a `Transformer`. Arrow batch encoding and Arrow-specific serializer APIs are feature-gated. [lib/codecs/src/encoding/mod.rs:4-20](), [lib/codecs/src/encoding/mod.rs:38-48]()

Encoding errors distinguish framing failures, serialization failures, and schema-constraint violations. This allows encoding callers to distinguish a failure to write frame boundaries from a format conversion failure or a violation such as a null value in a non-nullable field. [lib/codecs/src/encoding/mod.rs:50-76]()

Sources: [lib/codecs/src/encoding/mod.rs:4-20](), [lib/codecs/src/encoding/mod.rs:38-76]()

### Format serializers

The encoding module publicly exports serializers for Arrow, Avro, CEF, CSV, GELF, JSON, logfmt, native, protobuf, raw messages, and text. OTLP and syslog serializers are feature-gated, as is Parquet; Arrow serializer exports are feature-gated on `arrow`. [lib/codecs/src/encoding/mod.rs:13-37]()

| Serializer | Implementation details established by the supplied files |
|---|---|
| JSON | `JsonSerializer` accepts all event data types. It serializes logs, metrics, and traces; it can emit pretty JSON, and for metrics it can reduce tags to a single value when `MetricTagValues::Single` is selected. [lib/codecs/src/encoding/format/json.rs:44-73](), [lib/codecs/src/encoding/format/json.rs:75-80](), [lib/codecs/src/encoding/format/json.rs:107-136]() |
| Protobuf | `ProtobufSerializerConfig::build` loads a message descriptor from a descriptor-set file and message type. The serializer encodes logs and traces; the metric arm is unimplemented in the supplied implementation. [lib/codecs/src/encoding/format/protobuf.rs:19-44](), [lib/codecs/src/encoding/format/protobuf.rs:136-152]() |
| CSV | `CsvSerializerConfig::build` rejects an empty field list. `CsvSerializerOptions` configures the delimiter, quoting, escaping, buffer capacity, and ordered output fields. [lib/codecs/src/encoding/format/csv.rs:40-80](), [lib/codecs/src/encoding/format/csv.rs:83-140]() |
| Avro | `AvroSerializerConfig` accepts an Avro schema string; the implementation includes recursive coercion for logical types and named schemas. [lib/codecs/src/encoding/format/avro.rs:15-40](), [lib/codecs/src/encoding/format/avro.rs:152-173]() |
| GELF | `GelfSerializer` converts log events to GELF JSON and can provide a `GelfChunker` configured with the maximum chunk size. [lib/codecs/src/encoding/format/gelf.rs:115-154](), [lib/codecs/src/encoding/format/gelf.rs:156-165]() |
| Arrow | Arrow batch encoding and Arrow stream serializer types are exported when the `arrow` feature is enabled. [lib/codecs/src/encoding/mod.rs:13-20]() |
| CEF and text | `CefSerializer` and `TextSerializer` and their configurations are exported by the encoding module. [lib/codecs/src/encoding/mod.rs:21-29]() |

The CSV serializer’s configured `fields` determine both which values are emitted and their order. Missing fields serialize as empty strings; `Array`, `Object`, and `Regex` values are also represented as empty strings. [lib/codecs/src/encoding/format/csv.rs:132-140]()

For GELF, the serializer validates and coerces required fields before emitting JSON. Its documented errors include missing required fields, invalid field names, and values with unsupported types. [lib/codecs/src/encoding/format/gelf.rs:46-76](), [lib/codecs/src/encoding/format/gelf.rs:129-145](), [lib/codecs/src/encoding/format/gelf.rs:182-203]()

Sources: [lib/codecs/src/encoding/mod.rs:13-37](), [lib/codecs/src/encoding/format/json.rs:44-73](), [lib/codecs/src/encoding/format/json.rs:75-80](), [lib/codecs/src/encoding/format/json.rs:107-136](), [lib/codecs/src/encoding/format/protobuf.rs:19-44](), [lib/codecs/src/encoding/format/protobuf.rs:136-152](), [lib/codecs/src/encoding/format/csv.rs:40-80](), [lib/codecs/src/encoding/format/csv.rs:83-140](), [lib/codecs/src/encoding/format/avro.rs:15-40](), [lib/codecs/src/encoding/format/avro.rs:152-173](), [lib/codecs/src/encoding/format/gelf.rs:46-76](), [lib/codecs/src/encoding/format/gelf.rs:115-165](), [lib/codecs/src/encoding/format/gelf.rs:182-203]()

### Sink-side encoding flow

The sink utility implements encoding for individual events, event batches, and the `EncoderKind` dispatch enum. For a framed batch, it clones the encoder, writes any batch prefix, transforms each event, updates byte-size accounting, serializes or encodes each event according to the framer, and writes the batch suffix. [src/sinks/util/encoding.rs:29-79]()

For newline-delimited and character-delimited framed batches, the last event uses `serialize` rather than `encode`; other events use `encode`. For a single event with an unframed encoder, the utility transforms the event, serializes it, writes the bytes, and returns the byte count and grouped count/byte-size metadata. [src/sinks/util/encoding.rs:45-79](), [src/sinks/util/encoding.rs:81-100]()

When Arrow codecs are enabled, the batch path transforms all events before invoking the batch encoder. On encoding failure it emits a dropped-events internal event; the comment notes that codec error paths emit their own internal events for errors such as schema-generation or null-constraint failures. `EncoderKind` dispatches to either the framed encoder path or, when enabled, the batch encoder path. [src/sinks/util/encoding.rs:102-146](), [src/sinks/util/encoding.rs:148-164]()

**Diagram: Sink batch encoding mapped to implementation entities**

```mermaid
flowchart LR
    Events["Vec<Event>"] --> Transformer["Transformer::transform"]
    Transformer --> EncoderKind["EncoderKind"]
    EncoderKind --> Framed["Encoder<Framer>"]
    EncoderKind --> Batch["BatchEncoder"]
    Framed --> Prefix["batch_prefix"]
    Prefix --> Serialize["serialize or encode"]
    Serialize --> Framer["Framer"]
    Framer --> Suffix["batch_suffix"]
    Batch --> BatchEncode["BatchEncoder::encode"]
    Suffix --> Writer["write_all"]
    BatchEncode --> Writer
    Writer --> ByteCount["bytes_written and GroupedCountByteSize"]
```

Sources: [src/sinks/util/encoding.rs:29-79](), [src/sinks/util/encoding.rs:102-146](), [src/sinks/util/encoding.rs:148-164]()

## Feature-gated APIs and integration boundaries

Some codec APIs are conditional on crate features: Arrow batch encoding and serializers require `arrow`; OTLP decoding and encoding require `opentelemetry`; syslog decoding and encoding require `syslog`; Parquet serializer APIs require `parquet`. These gates determine which types are re-exported from the encoding and decoding modules. [lib/codecs/src/decoding/mod.rs:26-29](), [lib/codecs/src/encoding/mod.rs:13-37]()

At the sink boundary, the encoding utility adapts codec encoders to a writer-oriented interface and reports bytes written alongside grouped event-count and byte-size metadata. [src/sinks/util/encoding.rs:16-27](), [src/sinks/util/encoding.rs:29-79]()

Sources: [lib/codecs/src/decoding/mod.rs:26-29](), [lib/codecs/src/encoding/mod.rs:13-37](), [src/sinks/util/encoding.rs:16-27](), [src/sinks/util/encoding.rs:29-79]()

---

# Page: Sources

# Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/27199_journald_version_error.enhancement.md](changelog.d/27199_journald_version_error.enhancement.md)
- [src/internal_events/docker_logs.rs](src/internal_events/docker_logs.rs)
- [src/internal_events/gcp_pubsub.rs](src/internal_events/gcp_pubsub.rs)
- [src/internal_events/kubernetes_logs.rs](src/internal_events/kubernetes_logs.rs)
- [src/internal_events/mongodb_metrics.rs](src/internal_events/mongodb_metrics.rs)
- [src/internal_events/nginx_metrics.rs](src/internal_events/nginx_metrics.rs)
- [src/sources/aws_sqs/source.rs](src/sources/aws_sqs/source.rs)
- [src/sources/file.rs](src/sources/file.rs)
- [src/sources/gcp_pubsub.rs](src/sources/gcp_pubsub.rs)
- [src/sources/journald.rs](src/sources/journald.rs)
- [src/sources/kafka.rs](src/sources/kafka.rs)
- [src/sources/kubernetes_logs/mod.rs](src/sources/kubernetes_logs/mod.rs)
- [src/sources/splunk_hec/acknowledgements.rs](src/sources/splunk_hec/acknowledgements.rs)
- [website/content/en/docs/setup/installation/platforms/docker.md](website/content/en/docs/setup/installation/platforms/docker.md)
- [website/cue/reference/components/sources/gcp_pubsub.cue](website/cue/reference/components/sources/gcp_pubsub.cue)
- [website/cue/reference/components/sources/generated/journald.cue](website/cue/reference/components/sources/generated/journald.cue)
- [website/cue/reference/components/sources/journald.cue](website/cue/reference/components/sources/journald.cue)

</details>



## Purpose and Scope

Sources are Vector components that ingest data and emit events into a Vector pipeline. They cover a range of input patterns, including reading files, collecting system and Kubernetes logs, consuming message queues, and receiving data through network protocols. This parent page introduces those patterns and links to the child pages for implementation details. [src/sources/file.rs:59-64]()

For how ingested events continue through the pipeline, see [Transforms](#5). For details about delivering events to destinations, see [Sinks](#6).

Sources: [src/sources/file.rs:59-64](), [src/sources/kafka.rs:98-104](), [src/sources/kubernetes_logs/mod.rs:91-96]()

---

## Source Categories

The child pages group sources by where data originates and how Vector collects it. The examples below illustrate some of the patterns: file sources read from paths, system-log sources collect journal entries, message-queue sources consume broker messages, and Kubernetes log collection combines file ingestion with cluster metadata. For details, see the relevant child page. [src/sources/file.rs:59-67](), [src/sources/journald.rs:112-116](), [src/sources/kafka.rs:98-104](), [src/sources/kubernetes_logs/mod.rs:1-4]()

| Category | Examples | Details |
|---|---|---|
| File-based | `file`, `kubernetes_logs` | [File-Based Sources](#4.2) |
| System logs | `journald`, `docker_logs`, and other system-oriented sources | [System Log Sources](#4.3) |
| Message queues | `kafka`, `gcp_pubsub`, and cloud queue sources | [Message Queue Sources](#4.4) |
| Network protocols | HTTP, syslog, socket, and other protocol sources | [Network Protocol Sources](#4.5) |
| Metrics and monitoring | Host, service, and database metrics sources | [Metrics and Monitoring Sources](#4.6) |

Sources: [src/sources/file.rs:59-67](), [src/sources/kubernetes_logs/mod.rs:91-96](), [src/sources/journald.rs:112-116](), [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

### Ingestion Patterns and Code Entities

The source type names configured in Vector map to component implementations in the source code. For example, `file` is represented by `FileConfig`, while `kafka` is represented by `KafkaSourceConfig`. [src/sources/file.rs:59-64](), [src/sources/kafka.rs:98-104]()

**Diagram: Source type names and configuration entities**

```mermaid
flowchart LR
    File["file"] --> FileConfig["FileConfig"]
    KubernetesLogs["kubernetes_logs"] --> KubernetesLogsConfig["Config"]
    Journald["journald"] --> JournaldConfig["JournaldConfig"]
    Kafka["kafka"] --> KafkaSourceConfig["KafkaSourceConfig"]
    GcpPubsub["gcp_pubsub"] --> PubsubConfig["PubsubConfig"]
```

Sources: [src/sources/file.rs:59-64](), [src/sources/kubernetes_logs/mod.rs:91-96](), [src/sources/journald.rs:112-116](), [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

Sources differ in how they locate and receive input. `file` is configured with file patterns; `journald` reads journal entries through the `journalctl` interface; `kubernetes_logs` targets pod log files on a node; and `kafka` and `gcp_pubsub` consume messages from their respective queue services. See [File-Based Sources](#4.2), [System Log Sources](#4.3), and [Message Queue Sources](#4.4) for details. [src/sources/file.rs:59-76](), [src/sources/journald.rs:76-76](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kafka.rs:98-122](), [src/sources/gcp_pubsub.rs:117-147]()

**Diagram: Input patterns mapped to source implementation entities**

```mermaid
flowchart TD
    FilePaths["File patterns"] --> FileConfig["FileConfig"]
    JournalEntries["System journal"] --> Journalctl["journalctl"]
    Journalctl --> JournaldConfig["JournaldConfig"]
    PodLogFiles["Kubernetes pod log files"] --> KubernetesLogsConfig["Config"]
    KafkaMessages["Kafka topics"] --> KafkaSourceConfig["KafkaSourceConfig"]
    PubsubMessages["Pub/Sub subscription"] --> PubsubConfig["PubsubConfig"]
```

Sources: [src/sources/file.rs:59-76](), [src/sources/journald.rs:76-76](), [src/sources/journald.rs:112-116](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:91-96](), [src/sources/kafka.rs:98-122](), [src/sources/gcp_pubsub.rs:117-147]()

---

## Child Pages

### Source Architecture and Patterns

This page covers shared source architecture and patterns, including configuration, output, and ingestion infrastructure. For details, see [Source Architecture and Patterns](#4.1).

Sources: [src/sources/file.rs:30-37]()

### File-Based Sources

File-based ingestion includes the `file` source and `kubernetes_logs`. The former is configured with include and exclude path patterns; the latter collects pod log files from Kubernetes nodes. For details on file watching, checkpoints, rotation, and metadata annotation, see [File-Based Sources](#4.2). [src/sources/file.rs:59-76](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:91-96]()

Sources: [src/sources/file.rs:59-76](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:91-96]()

### System Log Sources

System-oriented sources include `journald` and `docker_logs`, along with other sources detailed on the child page. The `journald` source uses the `journalctl` command to interact with the system journal. For details, see [System Log Sources](#4.3). [src/sources/journald.rs:76-76](), [src/sources/journald.rs:112-116]()

Sources: [src/sources/journald.rs:76-76](), [src/sources/journald.rs:112-116]()

### Message Queue Sources

Message-queue sources ingest data from brokers and cloud messaging services. The codebase includes `kafka` and `gcp_pubsub` sources; the child page covers these and the other supported queue integrations. For details, see [Message Queue Sources](#4.4). [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

Sources: [src/sources/kafka.rs:98-104](), [src/sources/gcp_pubsub.rs:117-126]()

### Network Protocol Sources

Network protocol sources receive data through network-facing interfaces. This category includes sources such as HTTP, syslog, socket, and OpenTelemetry. For the supported protocols and their implementation patterns, see [Network Protocol Sources](#4.5).

Sources: [src/sources/gcp_pubsub.rs:23-24]()

### Metrics and Monitoring Sources

Metrics and monitoring sources collect telemetry from the host and external services. The child page covers host and service metrics sources, as well as related examples. For details, see [Metrics and Monitoring Sources](#4.6).

Sources: [src/internal_events/kubernetes_logs.rs:20-28](), [src/internal_events/kubernetes_logs.rs:47-61]()

---

# Page: Source Architecture and Patterns

# Source Architecture and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/tls_server_session_resumption.fix.md](changelog.d/tls_server_session_resumption.fix.md)
- [deprecation.d/amqp_tls_key_file_pkcs12.md](deprecation.d/amqp_tls_key_file_pkcs12.md)
- [lib/vector-core/src/config/proxy.rs](lib/vector-core/src/config/proxy.rs)
- [lib/vector-core/src/tls/incoming.rs](lib/vector-core/src/tls/incoming.rs)
- [lib/vector-core/src/tls/mod.rs](lib/vector-core/src/tls/mod.rs)
- [lib/vector-core/src/tls/reload.rs](lib/vector-core/src/tls/reload.rs)
- [lib/vector-core/src/tls/settings.rs](lib/vector-core/src/tls/settings.rs)
- [lib/vector-http/src/connector.rs](lib/vector-http/src/connector.rs)
- [src/amqp.rs](src/amqp.rs)
- [src/aws/auth.rs](src/aws/auth.rs)
- [src/aws/mod.rs](src/aws/mod.rs)
- [src/aws/region.rs](src/aws/region.rs)
- [src/aws/timeout.rs](src/aws/timeout.rs)
- [src/common/backoff.rs](src/common/backoff.rs)
- [src/common/datadog.rs](src/common/datadog.rs)
- [src/common/expansion.rs](src/common/expansion.rs)
- [src/common/http/error.rs](src/common/http/error.rs)
- [src/common/mod.rs](src/common/mod.rs)
- [src/http.rs](src/http.rs)
- [src/http/transport_tests.rs](src/http/transport_tests.rs)
- [src/http/transport_tests/http2.rs](src/http/transport_tests/http2.rs)
- [src/internal_events/http_client.rs](src/internal_events/http_client.rs)
- [src/internal_events/mod.rs](src/internal_events/mod.rs)
- [src/sinks/mod.rs](src/sinks/mod.rs)
- [src/sources/mod.rs](src/sources/mod.rs)
- [src/sources/prometheus/pushgateway.rs](src/sources/prometheus/pushgateway.rs)
- [src/sources/util/body_decoding.rs](src/sources/util/body_decoding.rs)
- [src/sources/util/http/encoding.rs](src/sources/util/http/encoding.rs)
- [src/sources/util/http/mod.rs](src/sources/util/http/mod.rs)
- [src/sources/util/mod.rs](src/sources/util/mod.rs)
- [src/sources/util/wrappers.rs](src/sources/util/wrappers.rs)
- [src/transforms/exclusive_route/config.rs](src/transforms/exclusive_route/config.rs)
- [src/transforms/exclusive_route/mod.rs](src/transforms/exclusive_route/mod.rs)
- [src/transforms/exclusive_route/transform.rs](src/transforms/exclusive_route/transform.rs)
- [src/transforms/mod.rs](src/transforms/mod.rs)
- [website/content/en/highlights/2022-03-22-0-21-0-upgrade-guide.md](website/content/en/highlights/2022-03-22-0-21-0-upgrade-guide.md)
- [website/cue/reference/components/aws.cue](website/cue/reference/components/aws.cue)
- [website/cue/reference/urls.cue](website/cue/reference/urls.cue)
- [website/data/redirects.yaml](website/data/redirects.yaml)

</details>



## Purpose and scope

This page describes the source-facing architecture visible in the supplied code: how source modules and shared utilities are organized, the TLS configuration types, and the HTTP and AWS client infrastructure that uses TLS and proxy settings. The supplied files do not include the definitions of `SourceConfig`, `SourceContext`, `SourceSender`, or the TCP/UDP/Unix socket utility implementations, so their detailed APIs and runtime behavior cannot be documented here without speculation. [src/sources/mod.rs:100-112](), [src/sources/util/mod.rs:1-79](), [lib/vector-core/src/tls/settings.rs:41-159]()

Sources: [src/sources/mod.rs:100-112](), [src/sources/util/mod.rs:1-79](), [lib/vector-core/src/tls/settings.rs:41-159]()

## Source Configuration and Initialization

### SourceConfig Trait

The supplied source-module file re-exports `Source`, `SourceError`, `opaque_source`, and `source_with_error` from `vector_lib::source`; it does not show the `SourceConfig` trait definition or a source configuration’s `build`, `outputs`, or `resources` methods. Those trait details therefore cannot be established from the available code. [src/sources/mod.rs:100-112]()

The source modules themselves are conditionally included in `src/sources/mod.rs`. For example, `http_server` is behind `sources-http_server`, `syslog` behind `sources-syslog`, and `socket` behind `sources-socket`; `journald` and `dnstap` additionally require a Unix target. [src/sources/mod.rs:20-23](), [src/sources/mod.rs:43-56](), [src/sources/mod.rs:83-98]()

Sources: [src/sources/mod.rs:20-23](), [src/sources/mod.rs:43-56](), [src/sources/mod.rs:83-112]()

### SourceContext

The supplied files do not include the `SourceContext` definition or source build call sites that would establish its fields and lifecycle. The source module exposes `Source` and related source types, while `src/sources/util/mod.rs` exposes shared source utilities; neither file documents a `SourceContext` API. [src/sources/mod.rs:100-112](), [src/sources/util/mod.rs:1-79]()

Sources: [src/sources/mod.rs:100-112](), [src/sources/util/mod.rs:1-79]()

## SourceSender Architecture

The available code does not include the `SourceSender` definition or its send methods. Accordingly, details such as channel ownership, downstream buffering, backpressure behavior, acknowledgement handling, and the semantics of batch sends cannot be confirmed from these files. [src/sources/mod.rs:100-112]()

Sources: [src/sources/mod.rs:100-112]()

### Data Flow Pattern

The diagram shows only the source-facing module boundary that is supported by the supplied code: source implementations are exposed through `src/sources/mod.rs`, and shared helpers are grouped under `src/sources/util/mod.rs`. The event-emission and downstream pipeline stages are not shown in the supplied files. [src/sources/mod.rs:83-112](), [src/sources/util/mod.rs:1-79]()

**Diagram: Source module and shared utility boundary**

```mermaid
flowchart LR
    SourceModules["src/sources/mod.rs"]
    SourceUtilityModules["src/sources/util/mod.rs"]
    VectorSourceTypes["vector_lib::source"]
    SourceModules -->|"re-exports Source, SourceError, opaque_source, source_with_error"| VectorSourceTypes
    SourceModules -->|"publishes util"| SourceUtilityModules
```

Sources: [src/sources/mod.rs:100-112](), [src/sources/util/mod.rs:1-79]()

### Batching and Transmission

The supplied files do not show source event batching, `SourceSender` transmission calls, or downstream buffer interaction. `src/sources/util/mod.rs` does expose framing wrappers and helpers such as `AfterRead`, `AfterReadExt`, and `LenientFramedRead`, but their implementation and relationship to event batches are not included. [src/sources/util/mod.rs:43-58]()

Sources: [src/sources/util/mod.rs:43-58]()

## Network Protocol Patterns

The source utility module provides feature-gated shared facilities for network-oriented sources, including `net`, `unix`, HTTP helpers, and gRPC helpers. The actual TCP, UDP, and Unix socket utility implementations are not included in the supplied file contents, so this section documents the exported module surface rather than listener or connection behavior. [src/sources/util/mod.rs:9-42]()

Sources: [src/sources/util/mod.rs:9-42]()

### TCP Source Pattern

`src/sources/util/mod.rs` conditionally publishes `net` when either `sources-utils-net-tcp` or `sources-utils-net-udp` is enabled. The supplied module declaration does not expose the `TcpSource` trait, a `run` method, listener handling, connection limits, or task-spawning behavior; those details cannot be confirmed here. [src/sources/util/mod.rs:32-33]()

**Diagram: Network utility feature gates and code entities**

```mermaid
flowchart TD
    TcpFeature["sources-utils-net-tcp"]
    UdpFeature["sources-utils-net-udp"]
    NetModule["src/sources/util/net"]
    UnixFeature["sources-utils-net-unix"]
    SocketFeature["sources-socket"]
    UnixModule["src/sources/util/unix"]
    UnixStreamBuilder["build_unix_stream_source"]
    UnixDatagramBuilder["build_unix_datagram_source"]
    TcpFeature --> NetModule
    UdpFeature --> NetModule
    UnixFeature --> UnixModule
    SocketFeature --> UnixModule
    UnixModule --> UnixStreamBuilder
    UnixModule --> UnixDatagramBuilder
```

Sources: [src/sources/util/mod.rs:25-42](), [src/sources/util/mod.rs:49-57]()

### HTTP Source Pattern

`src/sources/util/mod.rs` conditionally exposes HTTP source helpers. Depending on enabled features, it publishes the `http` module, re-exports `HttpSource` under `sources-utils-http-prelude`, and exposes helpers for headers, query parameters, and body decompression under their respective feature conditions. The implementation of `HttpSource` is not among the supplied file contents. [src/sources/util/mod.rs:11-24](), [src/sources/util/mod.rs:60-73]()

The separate `src/http.rs` file provides general HTTP facilities, including authentication configuration and `build_http_trace_layer`. Its `Auth` enum supports Basic, Bearer, Custom, and—when `aws-core` is enabled—AWS authentication. `Auth::apply` delegates to header application logic for the request. [src/http.rs:42-93](), [src/http.rs:114-145]()

**Diagram: HTTP source utilities and HTTP server telemetry entities**

```mermaid
flowchart LR
    HttpSourceFeature["sources-utils-http-prelude"]
    HttpUtilityModule["src/sources/util/http"]
    HttpSourceExport["HttpSource"]
    HeaderFeature["sources-utils-http-headers"]
    AddHeaders["add_headers"]
    QueryFeature["sources-utils-http-query"]
    AddQuery["add_query_parameters"]
    HttpServer["src/http.rs"]
    TraceLayer["build_http_trace_layer"]
    HttpSourceFeature --> HttpUtilityModule
    HttpUtilityModule --> HttpSourceExport
    HeaderFeature --> AddHeaders
    QueryFeature --> AddQuery
    HttpServer --> TraceLayer
```

Sources: [src/sources/util/mod.rs:11-24](), [src/sources/util/mod.rs:60-73](), [src/http.rs:166-185]()

Sources: [src/sources/util/mod.rs:11-24](), [src/sources/util/mod.rs:60-73](), [src/http.rs:42-93](), [src/http.rs:114-145](), [src/http.rs:166-185]()

### UDP and Unix Socket Patterns

The utility module publishes `net` behind the TCP/UDP utility features and, on Unix targets, publishes `unix` behind either `sources-socket` or `sources-utils-net-unix`. Under those Unix feature conditions, it re-exports `change_socket_permissions`; it also exposes `build_unix_datagram_source` for `sources-socket` and `build_unix_stream_source` for `sources-utils-net-unix`. The underlying socket-binding behavior and permission implementation are not shown in the supplied contents. [src/sources/util/mod.rs:25-42](), [src/sources/util/mod.rs:49-57]()

Sources: [src/sources/util/mod.rs:25-42](), [src/sources/util/mod.rs:49-57]()

## TLS Configuration

TLS configuration types are defined in `lib/vector-core/src/tls/settings.rs`. `TlsEnableableConfig` combines an optional `enabled` flag with flattened `TlsConfig` options; `TlsSourceConfig` adds an optional `client_metadata_key` and flattens the enableable configuration. `TlsConfig` contains certificate-verification and hostname-verification options, ALPN protocols, CA certificate, identity certificate and key files, key passphrase, and SNI server name. [lib/vector-core/src/tls/settings.rs:41-80](), [lib/vector-core/src/tls/settings.rs:83-159]()

### Identity and Verification

`verify_certificate` controls certificate validation; the type documentation describes this for both server-side client certificates and certificates from upstream servers. `verify_hostname` applies to outgoing connections. `ca_file` specifies an additional CA certificate, while `crt_file` and `key_file` configure an identity; the documentation says a non-PKCS#12 certificate file requires `key_file`. `client_metadata_key` is the source-specific field for client-certificate metadata. [lib/vector-core/src/tls/settings.rs:87-108](), [lib/vector-core/src/tls/settings.rs:117-150](), [lib/vector-core/src/tls/settings.rs:72-80]()

The supplied files do not show how a particular source constructs TLS settings or how client-certificate metadata is inserted into an event. [lib/vector-core/src/tls/settings.rs:72-80]()

Sources: [lib/vector-core/src/tls/settings.rs:41-80](), [lib/vector-core/src/tls/settings.rs:83-159]()

### TLS in HTTP and AWS Client Infrastructure

The HTTP server module imports `MaybeTlsIncomingStream` and `TlsError` from `vector_lib::tls`, indicating that its connection infrastructure uses the shared TLS layer. The provided lines do not show the complete server connection setup, so this should not be read as a description of a specific source’s TLS call path. [src/http.rs:24-30]()

AWS shared client construction explicitly creates client TLS settings with `MaybeTlsSettings::tls_client(tls_options)` and passes them into `SdkHttpClient`; `service_http_client` wraps the connector in an `AwsHttpClient` that also carries the region and enables byte-count emission. [src/aws/mod.rs:111-137]()

`ProxyConfig` supports HTTP and HTTPS proxy endpoints, a `no_proxy` list, and environment-based configuration. `merge_with_env` combines environment, global, and component configuration, with `merge` applying the other configuration’s proxy endpoint when present. [lib/vector-core/src/config/proxy.rs:16-68](), [lib/vector-core/src/config/proxy.rs:91-121]()

**Diagram: AWS service HTTP client construction**

```mermaid
flowchart LR
    TlsConfig["TlsConfig"]
    ProxyConfig["ProxyConfig"]
    TlsClientSettings["MaybeTlsSettings::tls_client"]
    SdkHttpClient["http_client::SdkHttpClient"]
    Connector["connector"]
    AwsHttpClient["AwsHttpClient"]
    ServiceHttpClient["service_http_client"]
    TlsConfig --> TlsClientSettings
    ProxyConfig --> SdkHttpClient
    TlsClientSettings --> SdkHttpClient
    SdkHttpClient --> Connector
    Connector --> AwsHttpClient
    AwsHttpClient --> ServiceHttpClient
```

Sources: [src/aws/mod.rs:111-137](), [lib/vector-core/src/tls/settings.rs:83-159](), [lib/vector-core/src/config/proxy.rs:16-68]()

Sources: [src/aws/mod.rs:111-137](), [src/http.rs:24-30](), [lib/vector-core/src/tls/settings.rs:83-159](), [lib/vector-core/src/config/proxy.rs:16-68](), [lib/vector-core/src/config/proxy.rs:91-121]()

## Internal Events and Metrics

The internal event module organizes event definitions by subsystem and feature gate. The supplied portion shows shared modules including `batch`, `common`, `http`, `socket`, `tcp`, `udp`, and Unix support on Unix targets. It does not show the individual event definitions or their emission call sites, so specific socket and HTTP event names and metric semantics cannot be reliably listed. [src/internal_events/mod.rs:30-32](), [src/internal_events/mod.rs:73-79](), [src/internal_events/mod.rs:134-147]()

### Common Socket and HTTP Events

`src/http.rs` imports `HttpServerRequestReceived` and `HttpServerResponseSent`, and documents `build_http_trace_layer` as producing HTTP telemetry for requests, responses, and handler duration. The supplied source utility module does not show the socket event definitions or emission behavior. [src/http.rs:32-34](), [src/http.rs:166-185]()

Sources: [src/http.rs:32-34](), [src/http.rs:166-185](), [src/internal_events/mod.rs:134-147]()

### Metric Emission

The AWS HTTP client construction enables byte-count emission for service requests through `AwsHttpClient { emit_bytes_sent: true, ... }`. The supplied source utility declarations do not provide enough implementation detail to describe network-source byte or event metrics. [src/aws/mod.rs:125-137]()

Sources: [src/aws/mod.rs:125-137](), [src/internal_events/mod.rs:134-147]()

## Log Namespace and Schema

The supplied files do not show `LogNamespace`, source event construction, or schema and metadata insertion behavior. Although `src/sources/mod.rs` lists the source modules and re-exports source runtime types, it does not establish how any particular source assigns event fields or metadata. [src/sources/mod.rs:83-112]()

Sources: [src/sources/mod.rs:83-112]()

---

# Page: File-Based Sources

# File-Based Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/27199_journald_version_error.enhancement.md](changelog.d/27199_journald_version_error.enhancement.md)
- [lib/file-source-common/src/internal_events.rs](lib/file-source-common/src/internal_events.rs)
- [lib/file-source/src/file_server.rs](lib/file-source/src/file_server.rs)
- [lib/file-source/src/file_watcher/mod.rs](lib/file-source/src/file_watcher/mod.rs)
- [lib/file-source/src/file_watcher/tests/bytes_unread.rs](lib/file-source/src/file_watcher/tests/bytes_unread.rs)
- [lib/file-source/src/file_watcher/tests/experiment.rs](lib/file-source/src/file_watcher/tests/experiment.rs)
- [lib/file-source/src/file_watcher/tests/experiment_no_truncations.rs](lib/file-source/src/file_watcher/tests/experiment_no_truncations.rs)
- [lib/file-source/src/file_watcher/tests/mod.rs](lib/file-source/src/file_watcher/tests/mod.rs)
- [lib/file-source/src/lib.rs](lib/file-source/src/lib.rs)
- [lib/file-source/src/paths_provider.rs](lib/file-source/src/paths_provider.rs)
- [src/internal_events/docker_logs.rs](src/internal_events/docker_logs.rs)
- [src/internal_events/gcp_pubsub.rs](src/internal_events/gcp_pubsub.rs)
- [src/internal_events/kubernetes_logs.rs](src/internal_events/kubernetes_logs.rs)
- [src/internal_events/mongodb_metrics.rs](src/internal_events/mongodb_metrics.rs)
- [src/internal_events/nginx_metrics.rs](src/internal_events/nginx_metrics.rs)
- [src/sources/aws_sqs/source.rs](src/sources/aws_sqs/source.rs)
- [src/sources/file.rs](src/sources/file.rs)
- [src/sources/gcp_pubsub.rs](src/sources/gcp_pubsub.rs)
- [src/sources/journald.rs](src/sources/journald.rs)
- [src/sources/kafka.rs](src/sources/kafka.rs)
- [src/sources/kubernetes_logs/k8s_paths_provider.rs](src/sources/kubernetes_logs/k8s_paths_provider.rs)
- [src/sources/kubernetes_logs/mod.rs](src/sources/kubernetes_logs/mod.rs)
- [src/sources/kubernetes_logs/namespace_metadata_annotator.rs](src/sources/kubernetes_logs/namespace_metadata_annotator.rs)
- [src/sources/kubernetes_logs/node_metadata_annotator.rs](src/sources/kubernetes_logs/node_metadata_annotator.rs)
- [src/sources/kubernetes_logs/parser/cri.rs](src/sources/kubernetes_logs/parser/cri.rs)
- [src/sources/kubernetes_logs/parser/docker.rs](src/sources/kubernetes_logs/parser/docker.rs)
- [src/sources/kubernetes_logs/parser/mod.rs](src/sources/kubernetes_logs/parser/mod.rs)
- [src/sources/kubernetes_logs/parser/test_util.rs](src/sources/kubernetes_logs/parser/test_util.rs)
- [src/sources/kubernetes_logs/partial_events_merger.rs](src/sources/kubernetes_logs/partial_events_merger.rs)
- [src/sources/kubernetes_logs/path_helpers.rs](src/sources/kubernetes_logs/path_helpers.rs)
- [src/sources/kubernetes_logs/pod_metadata_annotator.rs](src/sources/kubernetes_logs/pod_metadata_annotator.rs)
- [src/sources/splunk_hec/acknowledgements.rs](src/sources/splunk_hec/acknowledgements.rs)
- [website/content/en/docs/setup/installation/platforms/docker.md](website/content/en/docs/setup/installation/platforms/docker.md)
- [website/cue/reference/components/sources/file.cue](website/cue/reference/components/sources/file.cue)
- [website/cue/reference/components/sources/gcp_pubsub.cue](website/cue/reference/components/sources/gcp_pubsub.cue)
- [website/cue/reference/components/sources/generated/journald.cue](website/cue/reference/components/sources/generated/journald.cue)
- [website/cue/reference/components/sources/generated/kubernetes_logs.cue](website/cue/reference/components/sources/generated/kubernetes_logs.cue)
- [website/cue/reference/components/sources/journald.cue](website/cue/reference/components/sources/journald.cue)
- [website/cue/reference/components/sources/kubernetes_logs.cue](website/cue/reference/components/sources/kubernetes_logs.cue)

</details>



## Purpose and Scope

This page describes Vector’s `file` and `kubernetes_logs` sources and the shared file-reading infrastructure visible in the supplied code. It covers file discovery, reading, file identity, checkpoints, rotation behavior, line processing, and Kubernetes metadata annotation. [src/sources/file.rs:59-64](), [src/sources/kubernetes_logs/mod.rs:1-4](), [lib/file-source/src/file_server.rs:34-43]()

**Sources:** [src/sources/file.rs:59-64](), [src/sources/kubernetes_logs/mod.rs:1-4](), [lib/file-source/src/file_server.rs:34-43]()

## Architecture Overview

The `file` and `kubernetes_logs` source configurations use the shared `FileServer` and file-source types. `FileServer` polls paths, fingerprints discovered files, creates and schedules `FileWatcher` instances, and runs a checkpoint writer. The `file` source configures glob-based discovery; `kubernetes_logs` collects kubelet log files from the node’s `/var/log/pods` directory. [src/sources/file.rs:16-22](), [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:35-40](), [lib/file-source/src/file_server.rs:34-60](), [lib/file-source/src/file_server.rs:112-168]()

### Component Relationship Diagram

This diagram maps the source names and shared file-source responsibilities to code entities. [src/sources/file.rs:16-22](), [src/sources/kubernetes_logs/mod.rs:35-40](), [lib/file-source/src/file_server.rs:29-43]()

```mermaid
flowchart LR
    FileConfig["FileConfig<br/>src/sources/file.rs"] --> FileServer["FileServer<br/>lib/file-source/src/file_server.rs"]
    KubernetesConfig["Config<br/>src/sources/kubernetes_logs/mod.rs"] --> FileServer
    Glob["Glob and MatchOptions<br/>file paths provider"] --> FileServer
    K8sPathsProvider["K8sPathsProvider<br/>kubernetes log paths"] --> FileServer
    FileServer --> Fingerprinter["Fingerprinter<br/>file identity"]
    FileServer --> Checkpointer["Checkpointer<br/>read positions"]
    FileServer --> FileWatcher["FileWatcher<br/>per-file reader"]
    FileWatcher --> Line["Line"]
    Line --> SourceOutput["Source output"]
```

**Sources:** [src/sources/file.rs:16-22](), [src/sources/kubernetes_logs/mod.rs:35-40](), [lib/file-source/src/file_server.rs:29-43]()

## Core Components

### `FileConfig`

`FileConfig` is the configuration type for the `file` source. Its fields configure included and excluded paths, event fields, read position, age and line-size limits, checkpoint storage, discovery frequency, and fingerprinting. The configuration also includes `ignore_missing` for fingerprinting, as shown in the supplied definition. [src/sources/file.rs:59-76](), [src/sources/file.rs:78-109](), [src/sources/file.rs:111-139](), [src/sources/file.rs:141-165](), [src/sources/file.rs:167-168]()

| Field | Role |
|---|---|
| `include` | File patterns to match. [src/sources/file.rs:64-68]() |
| `exclude` | Patterns filtered out after include matching. [src/sources/file.rs:69-76]() |
| `file_key` | Optional event path for the originating file; an empty path suppresses the field. [src/sources/file.rs:78-85]() |
| `read_from` | Read-position configuration. [src/sources/file.rs:101-103]() |
| `ignore_checkpoints` | Controls whether existing checkpoints are considered when choosing the start position; checkpoints are still written. [src/sources/file.rs:95-99]() |
| `ignore_older_secs` | Optional age threshold for excluding old files. [src/sources/file.rs:104-109]() |
| `max_line_bytes` | Maximum line size before a line is discarded. [src/sources/file.rs:111-116]() |
| `data_dir` | Optional directory for persisted file checkpoints. [src/sources/file.rs:128-139]() |
| `offset_key` | Optional event field for a line’s starting byte offset. [src/sources/file.rs:141-148]() |
| `glob_minimum_cooldown_ms` | Delay between file-discovery calls. [src/sources/file.rs:150-163]() |
| `fingerprint` | Fingerprinting configuration. [src/sources/file.rs:164-165]() |

**Sources:** [src/sources/file.rs:59-76](), [src/sources/file.rs:78-109](), [src/sources/file.rs:111-139](), [src/sources/file.rs:141-168]()

### `FileServer`

`FileServer` is a generic file source that schedules reads across files and emits lines to an output sink. It polls rather than relying on filesystem notifications, and its configured paths need not exist at startup. Its configuration includes a `PathsProvider`, `Fingerprinter`, line and read limits, checkpoint directory, polling cooldown, rotation wait, and an internal-event emitter. [lib/file-source/src/file_server.rs:34-60]()

At startup, `FileServer::run` reads existing checkpoints, obtains paths from `paths_provider`, fingerprints discovered paths, collects file metadata, orders existing files by creation time, and calls `watch_new_file` for each. It then starts a background `checkpoint_writer` task. [lib/file-source/src/file_server.rs:99-105](), [lib/file-source/src/file_server.rs:112-168]()

The polling loop uses a backoff cap to avoid busy looping when there is no work. It also avoids globbing and writing checkpoints on every iteration. The implementation documents cooperative scheduling as an attempt to balance reads across files, while noting that aggressive rotation can cause a file to disappear before it is opened. [lib/file-source/src/file_server.rs:63-75](), [lib/file-source/src/file_server.rs:170-183]()

**Sources:** [lib/file-source/src/file_server.rs:34-60](), [lib/file-source/src/file_server.rs:63-75](), [lib/file-source/src/file_server.rs:99-105](), [lib/file-source/src/file_server.rs:112-183]()

#### File lifecycle diagram

The diagram summarizes the discovery and scheduling path visible in `FileServer::run`; it does not imply that every rotation or deletion outcome follows a single unconditional state transition. [lib/file-source/src/file_server.rs:99-105](), [lib/file-source/src/file_server.rs:112-168](), [lib/file-source/src/file_server.rs:170-183]()

```mermaid
stateDiagram-v2
    [*] --> "ReadCheckpoints"
    "ReadCheckpoints" --> "DiscoverPaths"
    "DiscoverPaths" --> "FingerprintPaths"
    "FingerprintPaths" --> "WatchNewFiles"
    "WatchNewFiles" --> "PollAndSchedule"
    "PollAndSchedule" --> "DiscoverPaths": "glob deadline reached"
    "PollAndSchedule" --> "PollAndSchedule": "read and backoff"
    "PollAndSchedule" --> "Shutdown": "shutdown signal"
```

**Sources:** [lib/file-source/src/file_server.rs:99-105](), [lib/file-source/src/file_server.rs:112-168](), [lib/file-source/src/file_server.rs:170-183]()

### `FileWatcher`

`FileServer` imports `FileWatcher` and `RawLineResult` from the file-watcher module, and its documented role is to manage reads from watched files. The available source excerpt establishes that `FileServer` maintains a map from `FileFingerprint` to `FileWatcher`; the implementation details of the watcher itself are not included in the supplied file contents. [lib/file-source/src/file_server.rs:29-30](), [lib/file-source/src/file_server.rs:112-113]()

**Sources:** [lib/file-source/src/file_server.rs:29-30](), [lib/file-source/src/file_server.rs:112-113]()

### Fingerprinting

`FileServer` uses a `Fingerprinter` to identify paths. During initial discovery, it calls `fingerprint_or_emit` for each path and adds paths with a returned file identity to the set of existing files. Those identities are used as keys in the `IndexMap<FileFingerprint, FileWatcher>` maintained for active readers. The supplied excerpts do not show the fingerprint strategies’ algorithms or configuration fields, so those details are not specified here. [lib/file-source/src/file_server.rs:11-14](), [lib/file-source/src/file_server.rs:112-128]()

**Sources:** [lib/file-source/src/file_server.rs:11-14](), [lib/file-source/src/file_server.rs:112-128]()

### Checkpointing

`FileServer::run` receives a `Checkpointer`, reads checkpoints before initial file setup, takes a checkpoint view, and passes that view to `watch_new_file`. It spawns `checkpoint_writer` in the background using the configured discovery cooldown and checkpoint shutdown signal. The `file` source configuration allows a source-specific `data_dir`; its documentation says the global `data_dir` is used by default. [lib/file-source/src/file_server.rs:99-105](), [lib/file-source/src/file_server.rs:112-117](), [lib/file-source/src/file_server.rs:152-168](), [src/sources/file.rs:128-139]()

The `FileServer::run` documentation distinguishes the signal that stops data output from the signal that stops the checkpoint writer after acknowledgements have completed. [lib/file-source/src/file_server.rs:81-105]()

**Sources:** [lib/file-source/src/file_server.rs:81-105](), [lib/file-source/src/file_server.rs:112-117](), [lib/file-source/src/file_server.rs:152-168](), [src/sources/file.rs:128-139]()

## Kubernetes Logs Source

The `kubernetes_logs` source collects the log files kubelet keeps under `/var/log/pods` on the Kubernetes node when Vector runs as a DaemonSet. Its module imports the shared `FileServer`, `Checkpointer`, `Fingerprinter`, and file-reading types, alongside Kubernetes API clients and reflector/watch facilities. [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:20-27](), [src/sources/kubernetes_logs/mod.rs:35-40]()

Its configuration includes Pod, Namespace, and node-related controls. For example, `self_node_name` identifies the local node, and the built-in Pod field filter uses it to watch Pods located on that node. `insert_namespace_fields` controls whether namespace metadata is collected. [src/sources/kubernetes_logs/mod.rs:121-149]()

The source module declares separate modules for path discovery, parsing, partial-event merging, and Pod, Namespace, and node metadata annotation. These components are imported into the parent module for use by the source. [src/sources/kubernetes_logs/mod.rs:67-82]()

**Sources:** [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:20-27](), [src/sources/kubernetes_logs/mod.rs:35-40](), [src/sources/kubernetes_logs/mod.rs:67-82](), [src/sources/kubernetes_logs/mod.rs:121-149]()

### Path discovery and metadata

The Kubernetes source’s declared collection directory is `/var/log/pods`, and its module describes that directory as the kubelet’s host-side Pod log location. The module imports `K8sPathsProvider` and declares a `k8s_paths_provider` submodule; the supplied excerpt does not include the provider implementation, so its detailed path-generation logic is not described here. [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:20-22](), [src/sources/kubernetes_logs/mod.rs:67-68]()

The component reference describes the output as an individual line from a Pod log file and lists the originating file, message, stream, and Kubernetes metadata fields. It includes Pod labels and annotations, Namespace labels and annotations, Pod identity and addressing fields, and container identity and image fields. [website/cue/reference/components/sources/kubernetes_logs.cue:62-80](), [website/cue/reference/components/sources/kubernetes_logs.cue:104-150](), [website/cue/reference/components/sources/kubernetes_logs.cue:152-216]()

**Sources:** [src/sources/kubernetes_logs/mod.rs:1-4](), [src/sources/kubernetes_logs/mod.rs:20-22](), [src/sources/kubernetes_logs/mod.rs:67-68](), [website/cue/reference/components/sources/kubernetes_logs.cue:62-80](), [website/cue/reference/components/sources/kubernetes_logs.cue:104-216]()

### Metadata annotation architecture

The Kubernetes source declares separate `PodMetadataAnnotator`, `NamespaceMetadataAnnotator`, and `NodeMetadataAnnotator` modules and imports their annotator types into the parent module. The Pod annotator’s `FieldsSpec` configures optional event paths for Pod name, namespace, UID, IP addresses, labels, annotations, node name, owner, and container fields. Its defaults map those values into the `kubernetes` event namespace. [src/sources/kubernetes_logs/mod.rs:67-82](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:26-37](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:39-85](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:87-134](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:136-172]()

#### Annotation flow diagram

This diagram associates Kubernetes metadata concepts with the annotator entities declared by the source. The supplied excerpts establish the entities and their roles, but do not show the runtime call order among the annotators. [src/sources/kubernetes_logs/mod.rs:67-82](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:1-2]()

```mermaid
flowchart LR
    LogLine["Pod log line"] --> PodMetadataAnnotator["PodMetadataAnnotator"]
    PodMetadataAnnotator --> KubernetesPodFields["kubernetes Pod and container fields"]
    NamespaceMetadataAnnotator["NamespaceMetadataAnnotator"] --> KubernetesNamespaceFields["kubernetes namespace fields"]
    NodeMetadataAnnotator["NodeMetadataAnnotator"] --> KubernetesNodeFields["kubernetes node fields"]
    KubernetesPodFields --> AnnotatedEvent["Annotated event"]
    KubernetesNamespaceFields --> AnnotatedEvent
    KubernetesNodeFields --> AnnotatedEvent
```

**Sources:** [src/sources/kubernetes_logs/mod.rs:67-82](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:1-2](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:26-37](), [src/sources/kubernetes_logs/pod_metadata_annotator.rs:136-172]()

## File Rotation and Handling

`FileServer` polls for changes rather than using filesystem notifications. It retains active file watchers in a map keyed by `FileFingerprint`, and its configuration includes `rotate_wait`, which is passed into the server as a rotation-related setting. The supplied implementation excerpt does not show the complete rotation-specific branches, so the exact behavior for each rotation strategy is not inferred here. [lib/file-source/src/file_server.rs:34-60](), [lib/file-source/src/file_server.rs:112-113]()

The `file` component reference documents common rotation behavior: when a log is moved and a new file is created, Vector can continue reading from its open handle while discovering the new file. It also discusses `copytruncate` as a distinct rotation strategy. These are documented component behaviors; the corresponding implementation branches are not present in the supplied source excerpt. [website/cue/reference/components/sources/file.cue:189-207]()

The component reference further states that a deleted watched file’s open handle is retained until EOF, and that the reader is discarded once the file is no longer matched by includes and has reached EOF. [website/cue/reference/components/sources/file.cue:140-147]()

**Sources:** [lib/file-source/src/file_server.rs:34-60](), [lib/file-source/src/file_server.rs:112-113](), [website/cue/reference/components/sources/file.cue:140-147](), [website/cue/reference/components/sources/file.cue:189-207]()

## Data Flow and Line Processing

### Read loop logic

`FileServer::run` takes an output sink for batches of `Line` values, a checkpoint writer, shutdown futures, and a `Checkpointer`. It initializes the checkpoint view and file watchers, then enters its polling loop. The implementation describes a backoff strategy that sleeps between reads to reduce CPU use and avoids performing a glob scan or writing checkpoints on every loop iteration. [lib/file-source/src/file_server.rs:99-117](), [lib/file-source/src/file_server.rs:152-183]()

#### File read flow diagram

This diagram maps the file-reading flow to the entities visible in the supplied `FileServer` implementation. The excerpt does not show the downstream conversion from `Line` into `LogEvent`, so the diagram stops at the output sink. [lib/file-source/src/file_server.rs:29-30](), [lib/file-source/src/file_server.rs:99-117](), [lib/file-source/src/file_server.rs:170-183]()

```mermaid
sequenceDiagram
    participant FileServer as "FileServer"
    participant PathsProvider as "PathsProvider"
    participant Fingerprinter as "Fingerprinter"
    participant FileWatcher as "FileWatcher"
    participant OutputSink as "Sink of Line batches"
    FileServer->>PathsProvider: "paths()"
    PathsProvider-->>FileServer: "paths"
    FileServer->>Fingerprinter: "fingerprint_or_emit(path)"
    Fingerprinter-->>FileServer: "FileFingerprint"
    FileServer->>FileWatcher: "watch_new_file(path, fingerprint)"
    loop "poll and schedule reads"
        FileServer->>FileWatcher: "read watched file"
        FileWatcher-->>FileServer: "RawLineResult"
        FileServer->>OutputSink: "send line batches"
    end
```

**Sources:** [lib/file-source/src/file_server.rs:29-30](), [lib/file-source/src/file_server.rs:99-117](), [lib/file-source/src/file_server.rs:170-183]()

### Line processing and multiline configuration

`FileConfig` includes a `message_start_indicator` build error for invalid regular expressions, and the source imports `LineAgg` and multiline configuration utilities. The `file` component reference says that lines can be merged using the multiline options. The supplied excerpts do not show the full runtime path connecting `FileServer` output, `LineAgg`, event construction, and `SourceSender`, so that call sequence is not asserted here. [src/sources/file.rs:46-57](), [src/sources/file.rs:29-29](), [src/sources/file.rs:41-42](), [website/cue/reference/components/sources/file.cue:57-59]()

**Sources:** [src/sources/file.rs:29-29](), [src/sources/file.rs:41-42](), [src/sources/file.rs:46-57](), [website/cue/reference/components/sources/file.cue:57-59]()

---

# Page: System Log Sources

# System Log Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/async_read.rs](src/async_read.rs)
- [src/docker.rs](src/docker.rs)
- [src/encoding_transcode.rs](src/encoding_transcode.rs)
- [src/generate_schema.rs](src/generate_schema.rs)
- [src/internal_events/apache_metrics.rs](src/internal_events/apache_metrics.rs)
- [src/internal_events/aws_ec2_metadata.rs](src/internal_events/aws_ec2_metadata.rs)
- [src/internal_events/aws_ecs_metrics.rs](src/internal_events/aws_ecs_metrics.rs)
- [src/internal_events/aws_kinesis_firehose.rs](src/internal_events/aws_kinesis_firehose.rs)
- [src/internal_events/dnstap.rs](src/internal_events/dnstap.rs)
- [src/internal_events/eventstoredb_metrics.rs](src/internal_events/eventstoredb_metrics.rs)
- [src/internal_events/exec.rs](src/internal_events/exec.rs)
- [src/internal_events/fluent.rs](src/internal_events/fluent.rs)
- [src/internal_events/journald.rs](src/internal_events/journald.rs)
- [src/internal_events/logplex.rs](src/internal_events/logplex.rs)
- [src/line_agg.rs](src/line_agg.rs)
- [src/sources/amqp.rs](src/sources/amqp.rs)
- [src/sources/demo_logs.rs](src/sources/demo_logs.rs)
- [src/sources/dnstap/mod.rs](src/sources/dnstap/mod.rs)
- [src/sources/docker_logs/mod.rs](src/sources/docker_logs/mod.rs)
- [src/sources/docker_logs/tests.rs](src/sources/docker_logs/tests.rs)
- [src/sources/exec/mod.rs](src/sources/exec/mod.rs)
- [src/sources/util/framestream.rs](src/sources/util/framestream.rs)

</details>



## Purpose and Scope

This page documents system-oriented sources that ingest data from operating-system facilities, subprocesses, DNS telemetry streams, and the Docker daemon. The available code excerpt provides implementation details for `exec`, `dnstap`, and `docker_logs`; it does not include the source implementation files for `journald` or `windows_event_log`, so those sources cannot be described at the same implementation depth here.

Sources: [src/sources/exec/mod.rs:43-89](), [src/sources/dnstap/mod.rs:39-81](), [src/sources/docker_logs/mod.rs:73-158]()

---

## Overview

### `journald` Source

The supplied files include `journald` internal-event definitions for invalid records, journal process startup failures, read failures, and checkpoint I/O failures. They establish the error-reporting categories, but do not include the source configuration or ingestion implementation needed to document its data flow or checkpoint behavior. [src/internal_events/journald.rs:8-30](), [src/internal_events/journald.rs:32-74](), [src/internal_events/journald.rs:76-122]()

Sources: [src/internal_events/journald.rs:8-122]()

### `windows_event_log` Source

The supplied files do not include the `windows_event_log` implementation. Its configuration, ingestion mechanism, and checkpoint behavior are therefore outside the implementation detail documented on this page.

Sources: No `windows_event_log` implementation file was included in the supplied contents.

### `exec` Source

`ExecConfig` defines a command and arguments, scheduled or streaming operation, environment settings, working directory, stderr inclusion, maximum buffer size, and framing and decoding configuration. [src/sources/exec/mod.rs:43-89]() `Mode` distinguishes scheduled execution from a command that runs until it exits, potentially being restarted. [src/sources/exec/mod.rs:91-101]()

Sources: [src/sources/exec/mod.rs:43-101]()

### `dnstap` Source

`DnstapConfig` selects a TCP or Unix-domain-socket listening mode and controls frame-size limits, raw-data handling, concurrent processing, hostname normalization, and log namespace behavior. [src/sources/dnstap/mod.rs:39-81](), [src/sources/dnstap/mod.rs:92-105]() The source implementation constructs a common frame handler and dispatches by mode; the TCP branch also derives TLS settings from its configuration. [src/sources/dnstap/mod.rs:183-195]()

Sources: [src/sources/dnstap/mod.rs:39-81](), [src/sources/dnstap/mod.rs:92-105](), [src/sources/dnstap/mod.rs:183-195]()

### `docker_logs` Source

`DockerLogsConfig` configures a connection to the Docker daemon and filters for containers, labels, and images. The configured Docker host takes precedence; otherwise, Docker connection defaults and the `DOCKER_HOST` environment variable are used by the shared Docker client setup. [src/sources/docker_logs/mod.rs:73-148](), [src/docker.rs:48-89]() The source also has options for partial-event handling. [src/sources/docker_logs/mod.rs:150-159]()

Sources: [src/sources/docker_logs/mod.rs:73-159](), [src/docker.rs:48-89]()

---

## Component Architecture

The diagram maps source names to implementation entities present in the supplied files. `journald` and `windows_event_log` are shown only as names: their source implementation files were not supplied.

### Code Entity Space: System Sources

```mermaid
graph TB
  subgraph "exec"
    ExecConfig["ExecConfig"]
    Mode["Mode"]
    Command["tokio::process::Command"]
    DecoderFramedRead["DecoderFramedRead"]
    SourceSender["SourceSender"]
    ExecConfig --> Mode
    ExecConfig --> Command
    Command --> DecoderFramedRead
    DecoderFramedRead --> SourceSender
  end

  subgraph "dnstap"
    DnstapConfig["DnstapConfig"]
    DnstapMode["Mode::Tcp or Mode::Unix"]
    CommonFrameHandler["CommonFrameHandler"]
    FrameStreamBuilders["build_framestream_tcp_source or build_framestream_unix_source"]
    DnstapParser["DnstapParser"]
    DnstapConfig --> DnstapMode
    DnstapMode --> CommonFrameHandler
    CommonFrameHandler --> FrameStreamBuilders
    FrameStreamBuilders --> DnstapParser
  end

  subgraph "docker_logs"
    DockerLogsConfig["DockerLogsConfig"]
    DockerLogsSource["DockerLogsSource"]
    DockerClient["docker"]
    DockerDaemon["Docker daemon"]
    DockerLogsConfig --> DockerLogsSource
    DockerLogsSource --> DockerClient
    DockerClient --> DockerDaemon
  end

  Journald["journald: implementation file not supplied"]
  WindowsEventLog["windows_event_log: implementation file not supplied"]
```

Sources: [src/sources/exec/mod.rs:8-12](), [src/sources/exec/mod.rs:28-38](), [src/sources/dnstap/mod.rs:6-8](), [src/sources/dnstap/mod.rs:22-28](), [src/sources/dnstap/mod.rs:183-195](), [src/sources/util/framestream.rs:22-24](), [src/sources/docker_logs/mod.rs:42-55](), [src/docker.rs:48-89]()

### Shared Framing and Stream Handling

The `dnstap` source uses the shared `framestream` utility. `FrameStreamReader::handle_frame` distinguishes control frames from data frames and returns data frames only while the reader is in `ReadingData` state. [src/sources/util/framestream.rs:167-198]() The utility defines control headers and a state machine for the Frame Streams protocol. [src/sources/util/framestream.rs:79-120]()

Sources: [src/sources/util/framestream.rs:79-120](), [src/sources/util/framestream.rs:167-198]()

---

## `dnstap` Source: Implementation Details

### Configuration and Build Dispatch

`DnstapConfig` contains a flattened `Mode`, a maximum frame length, optional raw-data-only behavior, concurrency settings, hostname normalization, and an optional log namespace override. [src/sources/dnstap/mod.rs:39-81]() The default maximum frame length is 100 KiB. [src/sources/dnstap/mod.rs:84-90]()

The `SourceConfig::build` implementation resolves the log namespace, creates a `CommonFrameHandler`, and selects the TCP or Unix mode. The TCP branch obtains optional TLS configuration and creates a TLS settings value before constructing the TCP frame handler. [src/sources/dnstap/mod.rs:183-195]()

Sources: [src/sources/dnstap/mod.rs:39-81](), [src/sources/dnstap/mod.rs:84-90](), [src/sources/dnstap/mod.rs:183-195]()

### Frame Streams and Data Frames

`FrameStreamReader` tracks whether it expects a control frame, the current control state, and whether the connection is bidirectional. [src/sources/util/framestream.rs:73-101]() An empty frame marks the next frame as a control frame; non-empty frames are returned as data only when the control state is `ReadingData`. [src/sources/util/framestream.rs:177-198]()

Sources: [src/sources/util/framestream.rs:73-101](), [src/sources/util/framestream.rs:177-198]()

### Schema and Raw Data

`schema_definition` uses `DnstapEventSchema` for parsed events. In raw-data-only mode, it defines a bytes-valued message field instead; the legacy namespace uses the configured global message key when available, while the Vector namespace uses the `message` path. [src/sources/dnstap/mod.rs:124-157]() The raw-data configuration describes raw frames as base64-encoded `rawData` event data. [src/sources/dnstap/mod.rs:62-66]()

Sources: [src/sources/dnstap/mod.rs:62-66](), [src/sources/dnstap/mod.rs:124-157]()

### Frame-Handling Flow

**Diagram: `dnstap` frame handling from socket mode to event parsing**

```mermaid
flowchart LR
  Config["DnstapConfig"]
  Mode["Mode::Tcp or Mode::Unix"]
  Listener["build_framestream_tcp_source or build_framestream_unix_source"]
  Reader["FrameStreamReader::handle_frame"]
  DataFrame["Data frame in ReadingData state"]
  Handler["CommonFrameHandler"]
  Parser["DnstapParser"]
  Event["Parsed event or raw-data event"]

  Config --> Mode
  Mode --> Listener
  Listener --> Reader
  Reader --> DataFrame
  DataFrame --> Handler
  Handler --> Parser
  Parser --> Event
```

Sources: [src/sources/dnstap/mod.rs:183-195](), [src/sources/util/framestream.rs:167-198]()

---

## `exec` Source: Subprocess-Based Ingestion

### Configuration and Modes

`ExecConfig` requires a command vector and provides optional environment variables, environment-clearing behavior, a working directory, stderr inclusion, maximum buffer size, framing, and decoding settings. [src/sources/exec/mod.rs:43-89]() Validation rejects an empty command and, in the shown validation logic, begins checking that the maximum buffer size is nonzero. [src/sources/exec/mod.rs:205-209]()

`Mode::Scheduled` runs a command on a schedule; its configuration includes an interval, with a default of 60 seconds. `Mode::Streaming` runs until the command exits and has a respawn setting, defaulting to enabled, with a default respawn interval of five seconds. [src/sources/exec/mod.rs:91-128](), [src/sources/exec/mod.rs:159-174]()

Sources: [src/sources/exec/mod.rs:43-89](), [src/sources/exec/mod.rs:91-128](), [src/sources/exec/mod.rs:159-174](), [src/sources/exec/mod.rs:205-209]()

### Output and Event-Processing Building Blocks

The module imports Tokio process and asynchronous I/O primitives, a bounded Tokio channel, and Vector decoding types, including `DecoderFramedRead`. [src/sources/exec/mod.rs:8-24]() It also defines field-name constants for `stdout`, `stderr`, `stream`, `pid`, `command`, and `host`. [src/sources/exec/mod.rs:192-201]() The supplied excerpt does not include the source run loop, so it does not establish the exact order of subprocess reads, decoding, event construction, or sending.

Sources: [src/sources/exec/mod.rs:8-24](), [src/sources/exec/mod.rs:192-201]()

### Execution and Error Instrumentation

`ExecEventsReceived` records received event counts and byte sizes, with the command as a metric dimension. [src/internal_events/exec.rs:15-40]() `ExecCommandExecuted` records exit status and execution duration. [src/internal_events/exec.rs:97-135]() The internal-event definitions also cover command failures, timeouts, and errors signaling a child process. [src/internal_events/exec.rs:43-95](), [src/internal_events/exec.rs:138-202]()

Sources: [src/internal_events/exec.rs:15-40](), [src/internal_events/exec.rs:43-95](), [src/internal_events/exec.rs:97-135](), [src/internal_events/exec.rs:138-202]()

### Execution Data Flow: Code Entities

**Diagram: `exec` entities involved in subprocess output ingestion**

```mermaid
flowchart LR
  Config["ExecConfig"]
  Mode["Mode::Scheduled or Mode::Streaming"]
  Process["tokio::process::Command"]
  Streams["stdout and stderr"]
  Framing["FramingConfig"]
  Decoding["DeserializerConfig"]
  Decoder["DecoderFramedRead"]
  Events["Event"]
  Output["SourceSender"]

  Config --> Mode
  Mode --> Process
  Process --> Streams
  Streams --> Framing
  Framing --> Decoding
  Decoding --> Decoder
  Decoder --> Events
  Events --> Output
```

Sources: [src/sources/exec/mod.rs:8-12](), [src/sources/exec/mod.rs:28-38](), [src/sources/exec/mod.rs:43-89]()

---

## `docker_logs` Source: Docker Daemon Ingestion

### Docker Connection and Filtering

`DockerLogsConfig` accepts an optional Docker host. Its documented fallback order is `DOCKER_HOST`, then the platform's default Docker socket or named pipe. [src/sources/docker_logs/mod.rs:86-99]() The shared `docker` function resolves an explicit host or `DOCKER_HOST`; without either, it connects with defaults. For configured hosts, it selects HTTP, HTTPS, or socket-based connection setup according to the URL scheme. [src/docker.rs:48-89]()

Container selection can be restricted using include/exclude container prefixes, labels, and image names. [src/sources/docker_logs/mod.rs:101-148]() The config documentation specifies that exclusions take precedence over inclusions when a container matches both. [src/sources/docker_logs/mod.rs:101-127]()

Sources: [src/sources/docker_logs/mod.rs:86-148](), [src/docker.rs:48-89]()

### Event Metadata and Partial Logs

The source defines field constants for image, container creation time, container name, stream, and container ID. [src/sources/docker_logs/mod.rs:61-71]() Its configuration includes a partial-event marker field and an `auto_partial_merge` option. [src/sources/docker_logs/mod.rs:150-159]() The source imports `LineAgg` and Docker log output types, indicating that line aggregation and Docker stream records are part of the implementation; the supplied excerpt does not include the relevant processing methods. [src/sources/docker_logs/mod.rs:11-23](), [src/sources/docker_logs/mod.rs:41-55]()

Sources: [src/sources/docker_logs/mod.rs:11-23](), [src/sources/docker_logs/mod.rs:41-71](), [src/sources/docker_logs/mod.rs:150-159]()

### Docker Client Connection Selection

**Diagram: `docker_logs` configuration to Docker client connection**

```mermaid
flowchart LR
  Config["DockerLogsConfig::docker_host"]
  Resolver["docker"]
  Explicit["Explicit Docker host"]
  Environment["DOCKER_HOST"]
  Defaults["Docker::connect_with_defaults"]
  Http["Docker::connect_with_http"]
  Https["Docker::connect_with_ssl"]
  Socket["Docker::connect_with_socket"]
  Daemon["Docker daemon"]

  Config --> Resolver
  Resolver --> Explicit
  Resolver --> Environment
  Resolver --> Defaults
  Explicit --> Http
  Explicit --> Https
  Explicit --> Socket
  Environment --> Http
  Environment --> Https
  Environment --> Socket
  Http --> Daemon
  Https --> Daemon
  Socket --> Daemon
  Defaults --> Daemon
```

Sources: [src/sources/docker_logs/mod.rs:86-99](), [src/docker.rs:48-89]()

---

## Summary Table: System Log Sources

| Source | Input mechanism documented by supplied files | Checkpointing or progress | Implementation coverage |
|---|---|---|---|
| `journald` | Internal-event definitions refer to journal process startup and reads. [src/internal_events/journald.rs:32-74]() | Checkpoint-related error events are defined; persistence behavior is not included. [src/internal_events/journald.rs:76-122]() | Internal events only |
| `windows_event_log` | Not available in supplied files | Not available in supplied files | No implementation file supplied |
| `exec` | Configured command and subprocess-related Tokio APIs. [src/sources/exec/mod.rs:8-12](), [src/sources/exec/mod.rs:43-89]() | No checkpoint configuration is visible in the supplied excerpt. [src/sources/exec/mod.rs:43-89]() | Configuration and partial module |
| `dnstap` | TCP or Unix Frame Streams listeners. [src/sources/dnstap/mod.rs:92-105](), [src/sources/dnstap/mod.rs:183-195]() | No checkpoint mechanism is shown in the supplied excerpt. [src/sources/dnstap/mod.rs:39-81]() | Configuration, build dispatch, schema, and shared frame handling |
| `docker_logs` | Docker daemon log API types and Docker client. [src/sources/docker_logs/mod.rs:11-20](), [src/docker.rs:48-89]() | No checkpoint configuration is visible in the supplied excerpt. [src/sources/docker_logs/mod.rs:73-159]() | Configuration and shared Docker connection setup |

Sources: [src/internal_events/journald.rs:32-122](), [src/sources/exec/mod.rs:8-12](), [src/sources/exec/mod.rs:43-89](), [src/sources/dnstap/mod.rs:39-81](), [src/sources/dnstap/mod.rs:92-105](), [src/sources/dnstap/mod.rs:183-195](), [src/sources/util/framestream.rs:167-198](), [src/sources/docker_logs/mod.rs:11-20](), [src/sources/docker_logs/mod.rs:73-159](), [src/docker.rs:48-89]()

---

# Page: Message Queue Sources

# Message Queue Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/27199_journald_version_error.enhancement.md](changelog.d/27199_journald_version_error.enhancement.md)
- [lib/vector-core/src/source_sender/errors.rs](lib/vector-core/src/source_sender/errors.rs)
- [src/common/mqtt.rs](src/common/mqtt.rs)
- [src/internal_events/docker_logs.rs](src/internal_events/docker_logs.rs)
- [src/internal_events/gcp_pubsub.rs](src/internal_events/gcp_pubsub.rs)
- [src/internal_events/kubernetes_logs.rs](src/internal_events/kubernetes_logs.rs)
- [src/internal_events/mongodb_metrics.rs](src/internal_events/mongodb_metrics.rs)
- [src/internal_events/mqtt.rs](src/internal_events/mqtt.rs)
- [src/internal_events/nginx_metrics.rs](src/internal_events/nginx_metrics.rs)
- [src/nats.rs](src/nats.rs)
- [src/net.rs](src/net.rs)
- [src/sink_ext.rs](src/sink_ext.rs)
- [src/sinks/mqtt/config.rs](src/sinks/mqtt/config.rs)
- [src/sinks/mqtt/integration_tests.rs](src/sinks/mqtt/integration_tests.rs)
- [src/sinks/mqtt/service.rs](src/sinks/mqtt/service.rs)
- [src/sinks/mqtt/sink.rs](src/sinks/mqtt/sink.rs)
- [src/sources/aws_kinesis_firehose/errors.rs](src/sources/aws_kinesis_firehose/errors.rs)
- [src/sources/aws_kinesis_firehose/filters.rs](src/sources/aws_kinesis_firehose/filters.rs)
- [src/sources/aws_kinesis_firehose/handlers.rs](src/sources/aws_kinesis_firehose/handlers.rs)
- [src/sources/aws_kinesis_firehose/mod.rs](src/sources/aws_kinesis_firehose/mod.rs)
- [src/sources/aws_kinesis_firehose/models.rs](src/sources/aws_kinesis_firehose/models.rs)
- [src/sources/aws_s3/mod.rs](src/sources/aws_s3/mod.rs)
- [src/sources/aws_s3/sqs.rs](src/sources/aws_s3/sqs.rs)
- [src/sources/aws_sqs/config.rs](src/sources/aws_sqs/config.rs)
- [src/sources/aws_sqs/source.rs](src/sources/aws_sqs/source.rs)
- [src/sources/file.rs](src/sources/file.rs)
- [src/sources/gcp_pubsub.rs](src/sources/gcp_pubsub.rs)
- [src/sources/journald.rs](src/sources/journald.rs)
- [src/sources/kafka.rs](src/sources/kafka.rs)
- [src/sources/kubernetes_logs/mod.rs](src/sources/kubernetes_logs/mod.rs)
- [src/sources/mqtt/config.rs](src/sources/mqtt/config.rs)
- [src/sources/mqtt/integration_tests.rs](src/sources/mqtt/integration_tests.rs)
- [src/sources/mqtt/source.rs](src/sources/mqtt/source.rs)
- [src/sources/nats/config.rs](src/sources/nats/config.rs)
- [src/sources/nats/integration_tests.rs](src/sources/nats/integration_tests.rs)
- [src/sources/nats/mod.rs](src/sources/nats/mod.rs)
- [src/sources/nats/source.rs](src/sources/nats/source.rs)
- [src/sources/pulsar.rs](src/sources/pulsar.rs)
- [src/sources/splunk_hec/acknowledgements.rs](src/sources/splunk_hec/acknowledgements.rs)
- [website/content/en/docs/setup/installation/platforms/docker.md](website/content/en/docs/setup/installation/platforms/docker.md)
- [website/cue/reference/components/sources/gcp_pubsub.cue](website/cue/reference/components/sources/gcp_pubsub.cue)
- [website/cue/reference/components/sources/generated/journald.cue](website/cue/reference/components/sources/generated/journald.cue)
- [website/cue/reference/components/sources/journald.cue](website/cue/reference/components/sources/journald.cue)

</details>



## Purpose and Scope

This page describes Vector sources that ingest events from message brokers and cloud messaging services. It covers the implementation details supported by the provided code excerpts; for components whose implementation files were listed but not shown, it identifies the relevant code paths without inferring their internal behavior. [src/sources/kafka.rs:98-104](), [src/sources/aws_sqs/config.rs:23-28](), [src/sources/gcp_pubsub.rs:117-126]()

Sources: [src/sources/kafka.rs:98-104](), [src/sources/aws_sqs/config.rs:23-28](), [src/sources/gcp_pubsub.rs:117-126]()

## Available Message Queue Sources

The source implementations represented in the provided file set include Kafka, AMQP, NATS, MQTT, Pulsar, AWS SQS, AWS S3, AWS Kinesis Firehose, and GCP Pub/Sub. The configuration structs shown in the excerpts register Kafka, SQS, S3, Firehose, and Pub/Sub as sources. [src/sources/kafka.rs:98-104](), [src/sources/aws_sqs/config.rs:23-28](), [src/sources/aws_s3/mod.rs:102-112](), [src/sources/aws_kinesis_firehose/mod.rs:32-38](), [src/sources/gcp_pubsub.rs:117-126]()

| Source | Code entry point shown or listed | Implementation detail established by the supplied excerpts |
|---|---|---|
| Kafka | `src/sources/kafka.rs` | `KafkaSourceConfig` contains broker, topic, group, timeout, and offset-related configuration. [src/sources/kafka.rs:98-175]() |
| AMQP | `src/sources/amqp.rs` | The source file is listed, but its contents were not provided. [src/sources/amqp.rs:1-1]() |
| NATS | `src/sources/nats/config.rs`, `src/sources/nats/source.rs`, `src/nats.rs` | Source-related files are listed, but their contents were not provided. [src/sources/nats/config.rs:1-1](), [src/sources/nats/source.rs:1-1](), [src/nats.rs:1-1]() |
| MQTT | `src/sources/mqtt/config.rs`, `src/sources/mqtt/source.rs` | Source-related files are listed, but their contents were not provided. [src/sources/mqtt/config.rs:1-1](), [src/sources/mqtt/source.rs:1-1]() |
| Pulsar | `src/sources/pulsar.rs` | The source file is listed, but its contents were not provided. [src/sources/pulsar.rs:1-1]() |
| AWS SQS | `src/sources/aws_sqs/config.rs`, `src/sources/aws_sqs/source.rs` | The source polls a queue, decodes message bodies, and can delete messages after processing. [src/sources/aws_sqs/config.rs:104-155](), [src/sources/aws_sqs/source.rs:98-178]() |
| AWS S3 | `src/sources/aws_s3/mod.rs`, `src/sources/aws_s3/sqs.rs` | The source’s configured strategy is SQS notifications; the SQS-side implementation is in `sqs.rs`. [src/sources/aws_s3/mod.rs:90-124]() |
| AWS Kinesis Firehose | `src/sources/aws_kinesis_firehose/mod.rs`, `src/sources/aws_kinesis_firehose/handlers.rs` | The source accepts HTTP requests and processes Firehose records through a handler. [src/sources/aws_kinesis_firehose/mod.rs:32-38](), [src/sources/aws_kinesis_firehose/handlers.rs:64-82]() |
| GCP Pub/Sub | `src/sources/gcp_pubsub.rs` | The source configures a project and subscription and uses a streaming-pull implementation. [src/sources/gcp_pubsub.rs:117-163]() |

Sources: [src/sources/kafka.rs:98-175](), [src/sources/amqp.rs:1-1](), [src/sources/nats/config.rs:1-1](), [src/sources/mqtt/config.rs:1-1](), [src/sources/pulsar.rs:1-1](), [src/sources/aws_sqs/config.rs:23-155](), [src/sources/aws_s3/mod.rs:90-124](), [src/sources/aws_kinesis_firehose/mod.rs:32-38](), [src/sources/gcp_pubsub.rs:117-163]()

## Common Architecture Patterns

The excerpts show two broad ingestion patterns: sources that pull messages from a remote service, and an HTTP source that receives pushed records. Decoding configuration is constructed in the SQS, Firehose, and Pub/Sub source code; decoded events are sent into Vector through `SourceSender` or the source context output. [src/sources/aws_sqs/config.rs:104-131](), [src/sources/aws_sqs/source.rs:98-165](), [src/sources/aws_kinesis_firehose/mod.rs:153-162](), [src/sources/aws_kinesis_firehose/handlers.rs:64-96](), [src/sources/gcp_pubsub.rs:41-54]()

### Message Metadata and Decoding

Kafka defines keys for message key, topic, partition, offset, headers, and timestamp. SQS decoding receives the message body, an extracted timestamp, a batch notifier, and the configured log namespace. Firehose adds source-related metadata and timestamps to log events, and can include selected common attributes. [src/sources/kafka.rs:70-75](), [src/sources/aws_sqs/source.rs:141-159](), [src/sources/aws_kinesis_firehose/handlers.rs:103-157]()

**Diagram: Message ingestion mapped to source code entities**

```mermaid
flowchart LR
    Kafka["Kafka broker"] --> KafkaConfig["KafkaSourceConfig"]
    KafkaConfig --> KafkaDecoder["Decoder configuration"]
    KafkaDecoder --> KafkaOutput["Source output"]

    Sqs["SQS queue"] --> SqsRun["SqsSource.run_once"]
    SqsRun --> SqsDecode["util.decode_message"]
    SqsDecode --> SqsOutput["SourceSender.send_batch"]

    Firehose["Firehose HTTP request"] --> FirehoseHandler["firehose"]
    FirehoseHandler --> FirehoseDecode["DecoderFramedRead"]
    FirehoseDecode --> FirehoseOutput["SourceSender"]
```

Sources: [src/sources/kafka.rs:70-75](), [src/sources/kafka.rs:98-104](), [src/sources/aws_sqs/source.rs:98-165](), [src/sources/aws_kinesis_firehose/handlers.rs:64-96]()

### Acknowledgements and Message Completion

SQS can associate receipts with a `BatchNotifier`; when acknowledgements are enabled, a finalizer task observes delivered batches and calls `delete_messages`. Without a finalizer receiver, the source can delete receipts directly after successfully sending the batch, subject to `delete_message`. The SQS configuration advertises acknowledgement capability. [src/sources/aws_sqs/source.rs:46-60](), [src/sources/aws_sqs/source.rs:136-178](), [src/sources/aws_sqs/config.rs:153-155]()

GCP Pub/Sub defines an `UnorderedFinalizer<Vec<String>>` for acknowledgement IDs and configures an acknowledgement deadline. The excerpt documents that messages not acknowledged before the deadline can be retransmitted. [src/sources/gcp_pubsub.rs:57-71](), [src/sources/gcp_pubsub.rs:165-179]()

**Diagram: SQS receipt lifecycle and acknowledgement code**

```mermaid
flowchart LR
    Queue["SQS queue"] --> Receive["SqsSource.run_once"]
    Receive --> Decode["util.decode_message"]
    Decode --> Send["SourceSender.send_batch"]
    Send --> BatchStatus["BatchNotifier status"]
    BatchStatus --> Finalizer["UnorderedFinalizer"]
    Finalizer --> Delete["delete_messages"]
    Delete --> Queue
```

Sources: [src/sources/aws_sqs/source.rs:46-60](), [src/sources/aws_sqs/source.rs:136-178]()

## Kafka Source Architecture

### Configuration and Consumer Setup

`KafkaSourceConfig` is registered as the `kafka` source. Its configuration includes `bootstrap_servers`, `topics`, and `group_id`; it also defines offset-reset behavior, session and drain timeouts, socket and fetch-wait timeouts, and the offset commit interval. [src/sources/kafka.rs:98-175]()

The source imports `rdkafka` consumer types including `StreamConsumer`, `BaseConsumer`, `Consumer`, `ConsumerContext`, and `StreamPartitionQueue`. The supplied excerpt establishes these dependencies but does not include the consumer construction or runtime loop. [src/sources/kafka.rs:17-26]()

**Diagram: Kafka configuration entities**

```mermaid
flowchart LR
    Config["KafkaSourceConfig"] --> Bootstrap["bootstrap_servers"]
    Config --> Topics["topics"]
    Config --> Group["group_id"]
    Config --> Consumer["rdkafka StreamConsumer"]
    Consumer --> TopicPartitions["TopicPartitionList"]
    Consumer --> SourceOutput["Vector source output"]
```

Sources: [src/sources/kafka.rs:17-26](), [src/sources/kafka.rs:98-175]()

### Offset and Shutdown Configuration

`auto_offset_reset` controls the configured reset strategy when a consumer group has no stored offsets. `commit_interval_ms` configures the frequency of offset commits. `drain_timeout_ms` bounds the time for draining pending acknowledgements during shutdown or partition revocation, and the configuration validates that it is less than `session_timeout_ms`. [src/sources/kafka.rs:77-88](), [src/sources/kafka.rs:123-175]()

Sources: [src/sources/kafka.rs:77-88](), [src/sources/kafka.rs:123-175]()

## AMQP, NATS, MQTT, and Pulsar

The supplied file list identifies an AMQP source at `src/sources/amqp.rs`, NATS source files at `src/sources/nats/config.rs` and `src/sources/nats/source.rs`, MQTT source files at `src/sources/mqtt/config.rs` and `src/sources/mqtt/source.rs`, and a Pulsar source at `src/sources/pulsar.rs`. Their file contents were not included, so this page does not infer their configuration fields, client libraries, event metadata, or acknowledgement behavior. [src/sources/amqp.rs:1-1](), [src/sources/nats/config.rs:1-1](), [src/sources/nats/source.rs:1-1](), [src/sources/mqtt/config.rs:1-1](), [src/sources/mqtt/source.rs:1-1](), [src/sources/pulsar.rs:1-1]()

Sources: [src/sources/amqp.rs:1-1](), [src/sources/nats/config.rs:1-1](), [src/sources/nats/source.rs:1-1](), [src/sources/mqtt/config.rs:1-1](), [src/sources/pulsar.rs:1-1]()

## AWS SQS and S3-SQS Ingestion

### AWS SQS Source

`AwsSqsConfig` builds an AWS SQS client and a `Decoder` from the configured framing and deserializer. It constructs `SqsSource` with the queue URL, polling interval, visibility timeout, deletion setting, acknowledgement setting, log namespace, and concurrency. The concurrency defaults to the available thread count unless `client_concurrency` is configured. [src/sources/aws_sqs/config.rs:104-131](), [src/sources/aws_sqs/config.rs:158-170]()

`SqsSource::run` starts the configured number of tasks. Each task repeatedly calls `run_once`, which requests up to `MAX_BATCH_SIZE` messages, applies the configured wait and visibility timeouts, decodes available message bodies, and sends the resulting events with `SourceSender::send_batch`. [src/sources/aws_sqs/source.rs:28-31](), [src/sources/aws_sqs/source.rs:46-91](), [src/sources/aws_sqs/source.rs:98-165]()

The queue receipt handles are collected for later deletion. When acknowledgement tracking is enabled, the source associates receipts with the batch receiver and deletes after delivery status is observed; otherwise, successful batch submission can trigger deletion directly. [src/sources/aws_sqs/source.rs:136-178]()

Sources: [src/sources/aws_sqs/config.rs:104-170](), [src/sources/aws_sqs/source.rs:28-31](), [src/sources/aws_sqs/source.rs:46-91](), [src/sources/aws_sqs/source.rs:98-178]()

### AWS S3 Source Using SQS Notifications

`AwsS3Config` registers `aws_s3` and has an SQS strategy. Its configuration includes S3 region or endpoint, compression, optional SQS settings, authentication, framing, and decoding. [src/sources/aws_s3/mod.rs:90-124](), [src/sources/aws_s3/mod.rs:102-168]()

The SQS-side implementation imports both SQS and S3 clients and defines a queue URL, polling interval, visibility timeout, message-deletion options, and polling concurrency. The shown excerpt establishes the configuration and dependencies; it does not include the complete object-notification parsing and object-fetching flow. [src/sources/aws_s3/sqs.rs:11-20](), [src/sources/aws_s3/sqs.rs:92-158]()

**Diagram: S3 notification ingestion entities**

```mermaid
flowchart LR
    Bucket["S3 bucket"] --> Notification["S3 bucket notification"]
    Notification --> Queue["SQS notification queue"]
    Queue --> SqsConfig["aws_s3 Config"]
    SqsConfig --> SqsClient["SqsClient"]
    SqsClient --> S3Client["S3Client"]
    S3Client --> Decode["framing and decoding"]
    Decode --> Pipeline["Vector source output"]
```

Sources: [src/sources/aws_s3/mod.rs:90-124](), [src/sources/aws_s3/sqs.rs:11-20](), [src/sources/aws_s3/sqs.rs:92-158]()

## GCP Pub/Sub Source

`PubsubConfig` registers the `gcp_pubsub` source and configures the project, subscription, endpoint, authentication, TLS, maximum stream concurrency, response-size threshold, polling interval, acknowledgement deadline, and retry delay. The acknowledgement deadline is validated against the source’s minimum and maximum constants. [src/sources/gcp_pubsub.rs:57-60](), [src/sources/gcp_pubsub.rs:103-113](), [src/sources/gcp_pubsub.rs:117-185]()

The implementation imports Tonic request, status, and metadata types, along with `GrpcTransport` and `Http2Client`. It defines a bounded acknowledgement-ID queue and an unordered finalizer for acknowledgement IDs. The provided excerpt shows these components and configuration, but not the complete streaming-pull request and response loop. [src/sources/gcp_pubsub.rs:21-35](), [src/sources/gcp_pubsub.rs:63-71]()

Sources: [src/sources/gcp_pubsub.rs:21-35](), [src/sources/gcp_pubsub.rs:57-71](), [src/sources/gcp_pubsub.rs:103-113](), [src/sources/gcp_pubsub.rs:117-185]()

## AWS Kinesis Firehose Source

`AwsKinesisFirehoseConfig` registers an HTTP-based source with an address, optional access keys, optional TLS, framing and decoding settings, acknowledgement configuration, keepalive options, and selected common attributes. Its `build` method constructs a decoder from framing and decoding configuration and resolves whether acknowledgements are enabled. [src/sources/aws_kinesis_firehose/mod.rs:32-38](), [src/sources/aws_kinesis_firehose/mod.rs:39-112](), [src/sources/aws_kinesis_firehose/mod.rs:153-162]()

The `firehose` handler receives a `FirehoseRequest`, iterates its records, decodes each record according to the configured compression mode, and passes the bytes through `DecoderFramedRead`. It adds batch notifiers when acknowledgements are enabled and enriches log events with Firehose source type, timestamps, request ID, source ARN, and configured common attributes. [src/sources/aws_kinesis_firehose/handlers.rs:64-96](), [src/sources/aws_kinesis_firehose/handlers.rs:103-157]()

The compression setting supports automatic detection, no decompression, or gzip. In automatic mode, the implementation checks record bytes for a format signature and forwards the record as-is if the detected decompression attempt fails. [src/sources/aws_kinesis_firehose/mod.rs:118-141]()

**Diagram: Firehose HTTP request path mapped to handler entities**

```mermaid
flowchart LR
    Client["AWS Kinesis Firehose"] --> Server["http::serve"]
    Server --> Handler["firehose"]
    Handler --> Record["FirehoseRequest.records"]
    Record --> Compression["decode_record"]
    Compression --> Framing["DecoderFramedRead"]
    Framing --> Metadata["Firehose event metadata"]
    Metadata --> Output["SourceSender"]
```

Sources: [src/sources/aws_kinesis_firehose/mod.rs:15-24](), [src/sources/aws_kinesis_firehose/mod.rs:153-162](), [src/sources/aws_kinesis_firehose/handlers.rs:64-96](), [src/sources/aws_kinesis_firehose/handlers.rs:103-157]()

## Performance and Reliability Configuration

The provided code exposes source-specific controls rather than one shared tuning interface:

| Source | Configuration controls shown | Effect established by the code |
|---|---|---|
| Kafka | `fetch_wait_max_ms`, `commit_interval_ms`, `session_timeout_ms`, `drain_timeout_ms` | Fetch wait, offset commit cadence, consumer session timeout, and acknowledgement drain bound. [src/sources/kafka.rs:135-175]() |
| AWS SQS | `poll_secs`, `visibility_timeout_secs`, `client_concurrency` | Receive wait, message invisibility period, and number of polling tasks. [src/sources/aws_sqs/config.rs:41-83]() |
| GCP Pub/Sub | `max_concurrency`, `full_response_size`, `poll_time_seconds`, `ack_deadline_secs` | Stream count, busy-response threshold, stream polling interval, and acknowledgement deadline. [src/sources/gcp_pubsub.rs:145-171]() |
| AWS Kinesis Firehose | `address`, `record_compression`, `framing`, `decoding`, `keepalive` | HTTP listener address and request record decoding behavior. [src/sources/aws_kinesis_firehose/mod.rs:39-40](), [src/sources/aws_kinesis_firehose/mod.rs:65-93](), [src/sources/aws_kinesis_firehose/mod.rs:118-141]() |

Sources: [src/sources/kafka.rs:135-175](), [src/sources/aws_sqs/config.rs:41-83](), [src/sources/gcp_pubsub.rs:145-171](), [src/sources/aws_kinesis_firehose/mod.rs:39-40](), [src/sources/aws_kinesis_firehose/mod.rs:65-93](), [src/sources/aws_kinesis_firehose/mod.rs:118-141]()

---

# Page: Network Protocol Sources

# Network Protocol Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deprecation.d/datadog-agent-disable-options.md](deprecation.d/datadog-agent-disable-options.md)
- [lib/opentelemetry-proto/build.rs](lib/opentelemetry-proto/build.rs)
- [lib/opentelemetry-proto/src/proto.rs](lib/opentelemetry-proto/src/proto.rs)
- [lib/prometheus-parser/build.rs](lib/prometheus-parser/build.rs)
- [lib/prometheus-parser/src/lib.rs](lib/prometheus-parser/src/lib.rs)
- [lib/prometheus-parser/src/line.rs](lib/prometheus-parser/src/line.rs)
- [src/internal_events/conditions.rs](src/internal_events/conditions.rs)
- [src/internal_events/tcp.rs](src/internal_events/tcp.rs)
- [src/internal_events/udp.rs](src/internal_events/udp.rs)
- [src/sinks/humio/logs.rs](src/sinks/humio/logs.rs)
- [src/sinks/humio/metrics.rs](src/sinks/humio/metrics.rs)
- [src/sinks/humio/mod.rs](src/sinks/humio/mod.rs)
- [src/sinks/prometheus/collector.rs](src/sinks/prometheus/collector.rs)
- [src/sinks/splunk_hec/common/acknowledgements.rs](src/sinks/splunk_hec/common/acknowledgements.rs)
- [src/sinks/splunk_hec/common/mod.rs](src/sinks/splunk_hec/common/mod.rs)
- [src/sinks/splunk_hec/common/service.rs](src/sinks/splunk_hec/common/service.rs)
- [src/sinks/splunk_hec/common/util.rs](src/sinks/splunk_hec/common/util.rs)
- [src/sinks/splunk_hec/logs/config.rs](src/sinks/splunk_hec/logs/config.rs)
- [src/sinks/splunk_hec/logs/encoder.rs](src/sinks/splunk_hec/logs/encoder.rs)
- [src/sinks/splunk_hec/logs/integration_tests.rs](src/sinks/splunk_hec/logs/integration_tests.rs)
- [src/sinks/splunk_hec/logs/sink.rs](src/sinks/splunk_hec/logs/sink.rs)
- [src/sinks/splunk_hec/logs/tests.rs](src/sinks/splunk_hec/logs/tests.rs)
- [src/sinks/splunk_hec/metrics/config.rs](src/sinks/splunk_hec/metrics/config.rs)
- [src/sinks/splunk_hec/metrics/encoder.rs](src/sinks/splunk_hec/metrics/encoder.rs)
- [src/sinks/splunk_hec/metrics/integration_tests.rs](src/sinks/splunk_hec/metrics/integration_tests.rs)
- [src/sinks/splunk_hec/metrics/sink.rs](src/sinks/splunk_hec/metrics/sink.rs)
- [src/sinks/splunk_hec/metrics/tests.rs](src/sinks/splunk_hec/metrics/tests.rs)
- [src/sinks/statsd/encoder.rs](src/sinks/statsd/encoder.rs)
- [src/sources/datadog_agent/apm_stats.rs](src/sources/datadog_agent/apm_stats.rs)
- [src/sources/datadog_agent/logs.rs](src/sources/datadog_agent/logs.rs)
- [src/sources/datadog_agent/metrics.rs](src/sources/datadog_agent/metrics.rs)
- [src/sources/datadog_agent/mod.rs](src/sources/datadog_agent/mod.rs)
- [src/sources/datadog_agent/tests.rs](src/sources/datadog_agent/tests.rs)
- [src/sources/fluent/mod.rs](src/sources/fluent/mod.rs)
- [src/sources/heroku_logs.rs](src/sources/heroku_logs.rs)
- [src/sources/http_client/client.rs](src/sources/http_client/client.rs)
- [src/sources/http_client/integration_tests.rs](src/sources/http_client/integration_tests.rs)
- [src/sources/http_client/tests.rs](src/sources/http_client/tests.rs)
- [src/sources/http_server.rs](src/sources/http_server.rs)
- [src/sources/logstash.rs](src/sources/logstash.rs)
- [src/sources/nginx_metrics/parser.rs](src/sources/nginx_metrics/parser.rs)
- [src/sources/opentelemetry/config.rs](src/sources/opentelemetry/config.rs)
- [src/sources/opentelemetry/grpc.rs](src/sources/opentelemetry/grpc.rs)
- [src/sources/opentelemetry/http.rs](src/sources/opentelemetry/http.rs)
- [src/sources/opentelemetry/integration_tests.rs](src/sources/opentelemetry/integration_tests.rs)
- [src/sources/opentelemetry/mod.rs](src/sources/opentelemetry/mod.rs)
- [src/sources/opentelemetry/request_control.rs](src/sources/opentelemetry/request_control.rs)
- [src/sources/opentelemetry/tests.rs](src/sources/opentelemetry/tests.rs)
- [src/sources/prometheus/parser.rs](src/sources/prometheus/parser.rs)
- [src/sources/prometheus/remote_write.rs](src/sources/prometheus/remote_write.rs)
- [src/sources/prometheus/scrape.rs](src/sources/prometheus/scrape.rs)
- [src/sources/socket/mod.rs](src/sources/socket/mod.rs)
- [src/sources/socket/tcp.rs](src/sources/socket/tcp.rs)
- [src/sources/socket/udp.rs](src/sources/socket/udp.rs)
- [src/sources/socket/unix.rs](src/sources/socket/unix.rs)
- [src/sources/splunk_hec/mod.rs](src/sources/splunk_hec/mod.rs)
- [src/sources/statsd/mod.rs](src/sources/statsd/mod.rs)
- [src/sources/statsd/parser.rs](src/sources/statsd/parser.rs)
- [src/sources/statsd/unix.rs](src/sources/statsd/unix.rs)
- [src/sources/syslog.rs](src/sources/syslog.rs)
- [src/sources/util/grpc/mod.rs](src/sources/util/grpc/mod.rs)
- [src/sources/util/http/prelude.rs](src/sources/util/http/prelude.rs)
- [src/sources/util/http/query.rs](src/sources/util/http/query.rs)
- [src/sources/util/http_client.rs](src/sources/util/http_client.rs)
- [src/sources/util/net/tcp/mod.rs](src/sources/util/net/tcp/mod.rs)
- [src/sources/util/unix_datagram.rs](src/sources/util/unix_datagram.rs)
- [src/sources/util/unix_stream.rs](src/sources/util/unix_stream.rs)
- [src/test_util/http.rs](src/test_util/http.rs)
- [tests/e2e/datadog-logs/data/vector.yaml](tests/e2e/datadog-logs/data/vector.yaml)
- [tests/e2e/datadog-metrics/data/vector.yaml](tests/e2e/datadog-metrics/data/vector.yaml)
- [website/content/en/docs/reference/configuration/sources/datadog_agent.md](website/content/en/docs/reference/configuration/sources/datadog_agent.md)
- [website/content/en/docs/reference/configuration/sources/opentelemetry.md](website/content/en/docs/reference/configuration/sources/opentelemetry.md)
- [website/cue/reference/components/sources/datadog_agent.cue](website/cue/reference/components/sources/datadog_agent.cue)
- [website/cue/reference/components/sources/generated/datadog_agent.cue](website/cue/reference/components/sources/generated/datadog_agent.cue)
- [website/cue/reference/components/sources/generated/http_server.cue](website/cue/reference/components/sources/generated/http_server.cue)
- [website/cue/reference/components/sources/generated/opentelemetry.cue](website/cue/reference/components/sources/generated/opentelemetry.cue)
- [website/cue/reference/components/sources/generated/prometheus_pushgateway.cue](website/cue/reference/components/sources/generated/prometheus_pushgateway.cue)
- [website/cue/reference/components/sources/generated/prometheus_remote_write.cue](website/cue/reference/components/sources/generated/prometheus_remote_write.cue)
- [website/cue/reference/components/sources/generated/prometheus_scrape.cue](website/cue/reference/components/sources/generated/prometheus_scrape.cue)
- [website/cue/reference/components/sources/generated/splunk_hec.cue](website/cue/reference/components/sources/generated/splunk_hec.cue)
- [website/cue/reference/components/sources/http_client.cue](website/cue/reference/components/sources/http_client.cue)
- [website/cue/reference/components/sources/opentelemetry.cue](website/cue/reference/components/sources/opentelemetry.cue)
- [website/generated/example-configs/sources/datadog_agent/advanced.yaml](website/generated/example-configs/sources/datadog_agent/advanced.yaml)

</details>



Network protocol sources ingest observability data sent over network endpoints. They parse protocol-specific wire formats and produce Vector events. This page covers HTTP server, syslog, Fluent, StatsD, Logstash, socket, OpenTelemetry, Prometheus scrape and remote write, Splunk HEC, and Datadog Agent sources. [src/sources/http_server.rs:36-45](), [src/sources/syslog.rs:43-55](), [src/sources/fluent/mod.rs:43-53](), [src/sources/logstash.rs:39-58](), [src/sources/socket/mod.rs:27-53](), [src/sources/prometheus/scrape.rs:65-86](), [src/sources/prometheus/remote_write.rs:40-51](), [src/sources/splunk_hec/mod.rs:88-97](), [src/sources/datadog_agent/mod.rs:80-93]()

For file-based data collection, see [4.2 File-Based Sources](). For message queue sources, see [4.4 Message Queue Sources](). For system logs, see [4.3 System Log Sources]().

Sources: [src/sources/http_server.rs:36-45](), [src/sources/syslog.rs:43-55](), [src/sources/fluent/mod.rs:43-53](), [src/sources/logstash.rs:39-58](), [src/sources/socket/mod.rs:27-53](), [src/sources/prometheus/scrape.rs:65-86](), [src/sources/prometheus/remote_write.rs:40-51](), [src/sources/splunk_hec/mod.rs:88-97](), [src/sources/datadog_agent/mod.rs:80-93]()

## Architecture Overview

Network sources use different ingestion patterns: servers accept pushed data, while `prometheus_scrape` periodically requests metrics from configured or discovered targets. Protocol implementations decode or parse incoming data into Vector events, then deliver those events to the source output. HTTP sources can share the `HttpSource` infrastructure; socket-oriented sources use TCP, UDP, or Unix domain socket modes. [src/sources/util/http/prelude.rs:37-65](), [src/sources/util/http/prelude.rs:133-166](), [src/sources/socket/mod.rs:35-53](), [src/sources/prometheus/scrape.rs:48-63](), [src/sources/prometheus/scrape.rs:65-102]()

### Network Protocol Source Types

**Protocol source categories and code entities**

```mermaid
graph TB
    subgraph NetworkSources["Network protocol sources"]
        subgraph HttpSources["HTTP ingestion"]
            HttpServer["http_server: SimpleHttpConfig"]
            SplunkHEC["splunk_hec: SplunkConfig"]
            DatadogAgent["datadog_agent: DatadogAgentConfig"]
            PromRemoteWrite["prometheus_remote_write: PrometheusRemoteWriteConfig"]
            OtlpHttp["opentelemetry: HTTP transport"]
        end
        subgraph SocketSources["TCP and Unix stream"]
            SyslogTcp["syslog: Mode::Tcp"]
            FluentTcp["fluent: FluentMode::Tcp"]
            LogstashTcp["logstash: LogstashConfig"]
            SocketTcp["socket: Mode::Tcp"]
            SocketUnix["socket: Mode::UnixStream"]
        end
        subgraph DatagramSources["UDP and Unix datagram"]
            SyslogUdp["syslog: Mode::Udp"]
            Statsd["statsd: StatsdConfig"]
            SocketUdp["socket: Mode::Udp"]
            SocketUnixDatagram["socket: Mode::UnixDatagram"]
        end
        subgraph PullSources["Prometheus scrape"]
            PromScrape["prometheus_scrape: PrometheusScrapeConfig"]
            StaticTargets["TargetConfig::Static"]
            KubernetesTargets["TargetConfig::Kubernetes"]
        end
    end
    HttpServer --> HttpSource["HttpSource::run"]
    PromRemoteWrite --> HttpSource
    SplunkHEC --> HecRoutes["splunk_hec routes"]
    DatadogAgent --> AgentRoutes["datadog_agent routes"]
    OtlpHttp --> OtlpHandlers["opentelemetry HTTP handlers"]
    SyslogTcp --> TcpSource["TcpSource"]
    FluentTcp --> TcpSource
    LogstashTcp --> TcpSource
    SocketTcp --> RawTcp["RawTcpSource"]
    SocketUnix --> SocketConfig["SocketConfig::build"]
    SyslogUdp --> UdpSource["UDP listener"]
    Statsd --> StatsdParser["StatsD parser"]
    SocketUdp --> SocketConfig
    SocketUnixDatagram --> SocketConfig
    PromScrape --> StaticTargets
    PromScrape --> KubernetesTargets
```

Sources: [src/sources/http_server.rs:36-45](), [src/sources/util/http/prelude.rs:37-65](), [src/sources/socket/mod.rs:27-53](), [src/sources/syslog.rs:73-123](), [src/sources/fluent/mod.rs:43-67](), [src/sources/logstash.rs:39-58](), [src/sources/prometheus/scrape.rs:48-86](), [src/sources/prometheus/remote_write.rs:40-51](), [src/sources/splunk_hec/mod.rs:88-97](), [src/sources/datadog_agent/mod.rs:80-93]()

### Common Request Processing Flow

The shared HTTP source abstraction defines event construction, optional body decoding, enrichment, and a `run` entry point. Its setup includes authentication matcher construction, acknowledgement handling, and HTTP method/path routing; individual source implementations supply protocol-specific `build_events` behavior. This is a shared pattern, not a claim that every HTTP protocol source uses `HttpSource::run`. [src/sources/util/http/prelude.rs:37-65](), [src/sources/util/http/prelude.rs:117-119](), [src/sources/util/http/prelude.rs:133-166]()

**HTTP request path through `HttpSource`**

```mermaid
sequenceDiagram
    participant Client as "HTTP client"
    participant Run as "HttpSource::run"
    participant Auth as "HttpServerAuthConfig::build"
    participant Decode as "HttpSource::decode"
    participant Build as "HttpSource::build_events"
    participant Enrich as "HttpSource::enrich_events"
    participant Output as "SourceContext output"

    Client->>Run: "request with method, path, headers, body"
    Run->>Auth: "build matcher during setup"
    Run->>Decode: "decode content encoding"
    Decode-->>Run: "decoded request body"
    Run->>Build: "build_events(body, headers, query, path)"
    Build-->>Run: "events"
    Run->>Enrich: "enrich events with request metadata"
    Enrich-->>Run: "enriched events"
    Run->>Output: "send events"
    Run-->>Client: "configured HTTP response"
```

Sources: [src/sources/util/http/prelude.rs:37-65](), [src/sources/util/http/prelude.rs:67-111](), [src/sources/util/http/prelude.rs:113-119](), [src/sources/util/http/prelude.rs:133-166]()

## Common Infrastructure

### HTTP Source Infrastructure

The `HttpSource` trait provides hooks for event enrichment, event construction, and body decoding, plus a `run` method that configures an HTTP listener. The shared `run` setup builds authentication when configured and prepares acknowledgement handling. [src/sources/util/http/prelude.rs:37-65](), [src/sources/util/http/prelude.rs:113-119](), [src/sources/util/http/prelude.rs:133-160]()

| Component | Purpose | Location |
|---|---|---|
| `HttpSource` | HTTP source interface: enrichment, namespace, name, event construction, and decoding | [src/sources/util/http/prelude.rs:37-65]() |
| `HttpSource::run` | HTTP listener setup, method routing, TLS/authentication setup, and acknowledgements | [src/sources/util/http/prelude.rs:133-166]() |
| `SimpleHttpConfig` | Configuration for the `http_server` source | [src/sources/http_server.rs:36-45]() |
| `HttpServerAuthConfig` | HTTP server authentication configuration used by HTTP source implementations | [src/sources/http_server.rs:18-29](), [src/sources/util/http/prelude.rs:25-35]() |
| `capped_body` | Imported by the shared HTTP utility for capped request-body handling | [src/sources/util/http/prelude.rs:24-35]() |

Sources: [src/sources/util/http/prelude.rs:24-65](), [src/sources/util/http/prelude.rs:133-160](), [src/sources/http_server.rs:18-45]()

### Socket Source Infrastructure

`SocketConfig` dispatches to TCP, UDP, Unix datagram, or Unix stream behavior. TCP setup constructs a decoder using stream framing; UDP setup uses message-based framing by default. For MessagePack on a stream socket, `stream_framing` requires explicit framing because the default byte framing would wait for the connection to close before emitting an event. [src/sources/socket/mod.rs:35-53](), [src/sources/socket/mod.rs:114-128](), [src/sources/socket/mod.rs:131-184]()

| Component | Purpose | Location |
|---|---|---|
| `SocketConfig` and `Mode` | Configuration and dispatch across socket types | [src/sources/socket/mod.rs:27-53]() |
| `stream_framing` | Resolves stream framing and rejects unframed MessagePack | [src/sources/socket/mod.rs:114-128]() |
| `RawTcpSource` | TCP socket source implementation constructed by `SocketConfig::build` | [src/sources/socket/mod.rs:131-167]() |
| `udp::udp` | UDP source implementation constructed by `SocketConfig::build` | [src/sources/socket/mod.rs:169-184]() |

Sources: [src/sources/socket/mod.rs:27-53](), [src/sources/socket/mod.rs:114-184]()

## HTTP Server Source

The `http_server` source is configured through `SimpleHttpConfig` and accepts HTTP requests at a configured address and path. Its configuration includes selectable request headers and query parameters, optional authentication, path matching, a response status code, TLS, framing, decoding, acknowledgements, and keepalive. [src/sources/http_server.rs:36-45](), [src/sources/http_server.rs:47-83](), [src/sources/http_server.rs:85-137]()

Header and query parameter selection supports wildcard patterns. Query parameters override body fields with conflicting names; selected headers are not added when the body already contains a conflicting field. [src/sources/http_server.rs:47-73]()

The source schema declares metadata for the configured path and for dynamically selected headers and query parameters. [src/sources/http_server.rs:140-167]()

Sources: [src/sources/http_server.rs:36-83](), [src/sources/http_server.rs:85-137](), [src/sources/http_server.rs:140-167]()

## Splunk HEC Source

The `splunk_hec` source is configured by `SplunkConfig`. It supports HEC event and raw endpoints, optional authorization tokens, TLS, acknowledgement configuration, keepalive, and separate codec settings for event and raw payloads. [src/sources/splunk_hec/mod.rs:88-157]()

When event decoding is configured, the source decodes the HEC envelope first and then applies the selected codec to its `event` field; one envelope may produce multiple events. The raw endpoint can similarly decode the decompressed request body, while its default behavior is one event per request body. [src/sources/splunk_hec/mod.rs:136-157](), [src/sources/splunk_hec/mod.rs:159-179]()

The source defines fields for Splunk channel, index, source, and sourcetype metadata. Its acknowledgement configuration is represented by `HecAcknowledgementsConfig` and related acknowledgement types. [src/sources/splunk_hec/mod.rs:57-63](), [src/sources/splunk_hec/mod.rs:78-86](), [src/sources/splunk_hec/mod.rs:123-131]()

Sources: [src/sources/splunk_hec/mod.rs:57-63](), [src/sources/splunk_hec/mod.rs:78-86](), [src/sources/splunk_hec/mod.rs:88-179]()

## Datadog Agent Source

The `datadog_agent` source accepts data collected by a Datadog Agent. `DatadogAgentConfig` controls accepted data types, whether data types use separate outputs, API-key storage, tag parsing, metric namespace splitting, TLS, framing, decoding, acknowledgements, and keepalive. [src/sources/datadog_agent/mod.rs:80-93](), [src/sources/datadog_agent/mod.rs:95-107](), [src/sources/datadog_agent/mod.rs:137-176]()

With `multiple_outputs` enabled, the source can expose separate outputs for enabled data types, including logs, metrics, traces, and APM stats. Its implementation is organized into logs, metrics, traces, APM stats, and LLM observability modules. [src/sources/datadog_agent/mod.rs:7-11](), [src/sources/datadog_agent/mod.rs:137-145]()

Tests exercise `decode_log_body` and verify decoded log fields and schema metadata. [src/sources/datadog_agent/tests.rs:127-173]()

Sources: [src/sources/datadog_agent/mod.rs:7-11](), [src/sources/datadog_agent/mod.rs:80-176](), [src/sources/datadog_agent/tests.rs:127-173]()

## Syslog Source

`SyslogConfig` supports TCP, UDP, and Unix stream listener modes. TCP mode includes optional keepalive, origin allowlisting, TLS, receive-buffer sizing, connection limits, and TLS handshake timeout; UDP mode has receive-buffer sizing. The source also configures maximum message length, host metadata, and log namespace. [src/sources/syslog.rs:43-70](), [src/sources/syslog.rs:73-123]()

The default configuration listens on `0.0.0.0:514` over TCP. The source resolves the host field from its configured `host_key` or the global log schema host key. [src/sources/syslog.rs:155-172](), [src/sources/syslog.rs:180-190]()

The module imports syslog deserialization and framing utilities, including `OctetCountingDecoder`; the exact framing behavior depends on the selected protocol configuration. [src/sources/syslog.rs:9-20]()

Sources: [src/sources/syslog.rs:9-20](), [src/sources/syslog.rs:43-123](), [src/sources/syslog.rs:155-190]()

## StatsD Source

The `statsd` source is part of the network protocol source set. Its implementation is in `src/sources/statsd/mod.rs`; the provided file inventory identifies that module, but does not include its contents. Consequently, implementation details such as supported transports, parser behavior, sanitization, and conversion options are not specified here.

Sources: [src/sources/statsd/mod.rs:1-1]()

## Logstash Source

`LogstashConfig` listens for data from a Logstash agent and configures the socket address, keepalive, origin allowlisting, TLS, receive-buffer size, connection limit, TLS handshake timeout, acknowledgements, and log namespace. Its default address is `0.0.0.0:5044`. [src/sources/logstash.rs:39-75](), [src/sources/logstash.rs:120-134]()

During `build`, the source creates a `LogstashSource` with a timestamp converter and legacy host key, prepares TLS settings, and calls `source.run` with the configured listener and acknowledgement settings. [src/sources/logstash.rs:142-177]()

Its schema definition describes timestamp, host, and TLS client metadata fields. The module imports capped decompression and TCP acknowledgement types; their detailed frame-processing behavior is outside the supplied excerpts. [src/sources/logstash.rs:24-27](), [src/sources/logstash.rs:77-117]()

Sources: [src/sources/logstash.rs:24-27](), [src/sources/logstash.rs:39-75](), [src/sources/logstash.rs:77-117](), [src/sources/logstash.rs:142-177]()

## Fluent Source

`FluentConfig` accepts TCP or Unix stream listener modes. The mode deserializer permits an explicit mode or a TCP configuration without a mode tag, with TCP as the default. [src/sources/fluent/mod.rs:43-67](), [src/sources/fluent/mod.rs:69-112]()

The module uses `rmp_serde` for MessagePack serialization and deserialization and defines Fluent message types in `message`. [src/sources/fluent/mod.rs:3-9](), [src/sources/fluent/mod.rs:34-35]()

Sources: [src/sources/fluent/mod.rs:3-9](), [src/sources/fluent/mod.rs:34-67](), [src/sources/fluent/mod.rs:69-145]()

## OpenTelemetry Source

The OpenTelemetry source is implemented across `src/sources/opentelemetry/` modules, including `config.rs`, `http.rs`, and `grpc.rs`. The provided file inventory identifies these transport and configuration files but does not include their contents, so this page does not assert specific service handlers, protocol versions, or decoding call paths.

Sources: [src/sources/opentelemetry/config.rs:1-1](), [src/sources/opentelemetry/http.rs:1-1](), [src/sources/opentelemetry/grpc.rs:1-1]()

## Socket Source

The `socket` source is a generic entry point for TCP, UDP, Unix datagram, and Unix stream sockets. Its `Mode` enum selects the implementation; Unix variants are platform-gated through `UnixOnly`. [src/sources/socket/mod.rs:35-53]()

For TCP, `SocketConfig::build` resolves stream framing, constructs a `DecodingConfig`, creates `RawTcpSource`, configures TLS, and calls `tcp.run`. For UDP, it chooses configured framing or the deserializer’s default message-based framing, builds a decoder, and calls `udp::udp`. [src/sources/socket/mod.rs:131-184]()

For stream sockets, MessagePack decoding requires explicitly configured framing; otherwise the source returns an error. [src/sources/socket/mod.rs:114-128]()

Sources: [src/sources/socket/mod.rs:35-53](), [src/sources/socket/mod.rs:114-184]()

## Prometheus Scrape Source

`prometheus_scrape` is a pull source: it periodically scrapes configured endpoints or target groups. `PrometheusScrapeConfig` accepts endpoint URLs or `TargetConfig` entries, with static URL targets and Kubernetes Pod discovery available when the Kubernetes feature is enabled. [src/sources/prometheus/scrape.rs:48-63](), [src/sources/prometheus/scrape.rs:65-86]()

The configuration includes scrape interval and timeout, optional instance and endpoint tags, `honor_labels` conflict handling, query parameters, request headers, TLS, and authentication. The configuration comments note that scrape requests run concurrently, so a scrape that exceeds the interval can overlap a subsequent scrape. [src/sources/prometheus/scrape.rs:88-145]()

Sources: [src/sources/prometheus/scrape.rs:48-63](), [src/sources/prometheus/scrape.rs:65-145]()

## Prometheus Remote Write Source

`prometheus_remote_write` receives metrics over HTTP POST. Its configuration includes the listening address and path, TLS, authentication, acknowledgements, keepalive, metadata conflict behavior, and optional filtering of samples with NaN values. [src/sources/prometheus/remote_write.rs:40-79]()

`PrometheusRemoteWriteConfig::build` constructs a `RemoteWriteSource` and invokes its HTTP `run` method. `RemoteWriteSource::decode` defaults request-body decompression to Snappy. `decode_body` parses a Prometheus `WriteRequest` protobuf and passes it to `parser::parse_request` with the configured metadata-conflict and NaN policies. The source declares metric output and acknowledgement support. [src/sources/prometheus/remote_write.rs:118-149](), [src/sources/prometheus/remote_write.rs:158-180](), [src/sources/prometheus/remote_write.rs:183-207]()

Sources: [src/sources/prometheus/remote_write.rs:40-79](), [src/sources/prometheus/remote_write.rs:118-149](), [src/sources/prometheus/remote_write.rs:158-207]()

---

# Page: Metrics and Monitoring Sources

# Metrics and Monitoring Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sources/apache_metrics/mod.rs](src/sources/apache_metrics/mod.rs)
- [src/sources/aws_ecs_metrics/mod.rs](src/sources/aws_ecs_metrics/mod.rs)
- [src/sources/eventstoredb_metrics/mod.rs](src/sources/eventstoredb_metrics/mod.rs)
- [src/sources/host_metrics/cgroups.rs](src/sources/host_metrics/cgroups.rs)
- [src/sources/host_metrics/cpu.rs](src/sources/host_metrics/cpu.rs)
- [src/sources/host_metrics/disk.rs](src/sources/host_metrics/disk.rs)
- [src/sources/host_metrics/filesystem.rs](src/sources/host_metrics/filesystem.rs)
- [src/sources/host_metrics/memory.rs](src/sources/host_metrics/memory.rs)
- [src/sources/host_metrics/mod.rs](src/sources/host_metrics/mod.rs)
- [src/sources/host_metrics/network.rs](src/sources/host_metrics/network.rs)
- [src/sources/mongodb_metrics/mod.rs](src/sources/mongodb_metrics/mod.rs)
- [src/sources/nginx_metrics/mod.rs](src/sources/nginx_metrics/mod.rs)
- [src/sources/okta/client.rs](src/sources/okta/client.rs)
- [src/sources/postgresql_metrics.rs](src/sources/postgresql_metrics.rs)
- [website/cue/reference/components/sources/apache_metrics.cue](website/cue/reference/components/sources/apache_metrics.cue)
- [website/cue/reference/components/sources/aws_ecs_metrics.cue](website/cue/reference/components/sources/aws_ecs_metrics.cue)
- [website/cue/reference/components/sources/host_metrics.cue](website/cue/reference/components/sources/host_metrics.cue)

</details>



## Purpose and scope

This page documents Vector sources that collect host and service metrics, along with the `demo_logs` and Redis sources. The available code excerpts cover `host_metrics`, PostgreSQL, MongoDB, Apache, Nginx, EventStoreDB, and AWS ECS. The `demo_logs` and Redis implementation files are not included in the provided excerpts, so their implementation details cannot be verified here.

Sources: [src/sources/host_metrics/mod.rs:47-145](), [src/sources/postgresql_metrics.rs:130-184](), [src/sources/mongodb_metrics/mod.rs:91-116](), [src/sources/apache_metrics/mod.rs:34-54](), [src/sources/nginx_metrics/mod.rs:76-106](), [src/sources/eventstoredb_metrics/mod.rs:30-54](), [src/sources/aws_ecs_metrics/mod.rs:62-106]()

## Host Metrics (`host_metrics`)

The `host_metrics` source examines local system data and generates metrics describing resource utilization, including CPU, memory, disk, and network utilization. Its component metadata describes it as a daemon-role, batch-output source with checkpointing and acknowledgements disabled. [website/cue/reference/components/sources/host_metrics.cue:6-27]()

`HostMetricsConfig` configures the scrape interval, enabled collectors, metric namespace, and collector-specific options. The default scrape interval is 15 seconds and the default namespace is `host`. [src/sources/host_metrics/mod.rs:104-145]()

### Collectors

`Collector` names the supported collector families. The cgroups and TCP variants are documented as Linux-only; the enum also includes CPU, process, disk, filesystem, load, host, memory, network, and temperature collectors. [src/sources/host_metrics/mod.rs:47-87]()

| Collector | Purpose |
|---|---|
| `CGroups` | Linux control-group metrics. [src/sources/host_metrics/mod.rs:52-56]() |
| `Cpu` | CPU utilization metrics. [src/sources/host_metrics/mod.rs:58-60]() |
| `Process` | Process utilization metrics. [src/sources/host_metrics/mod.rs:61-63]() |
| `Disk` | Disk I/O utilization metrics. [src/sources/host_metrics/mod.rs:64-66]() |
| `Filesystem` | Filesystem space utilization metrics. [src/sources/host_metrics/mod.rs:67-69]() |
| `Load` | System load average metrics. [src/sources/host_metrics/mod.rs:70-72]() |
| `Host` | Host metrics. [src/sources/host_metrics/mod.rs:73-75]() |
| `Memory` | Memory utilization metrics. [src/sources/host_metrics/mod.rs:76-78]() |
| `Network` | Network utilization metrics. [src/sources/host_metrics/mod.rs:79-81]() |
| `TCP` | TCP connection metrics; Linux only. [src/sources/host_metrics/mod.rs:82-84]() |
| `Temperature` | Component temperature metrics. [src/sources/host_metrics/mod.rs:85-87]() |

The default collector list begins with CPU, disk, filesystem, load, host, memory, network, and process. The supplied excerpt shows Linux-specific additions for cgroups and TCP, but does not include the remainder of the defaulting function. [src/sources/host_metrics/mod.rs:206-228]()

Sources: [src/sources/host_metrics/mod.rs:47-87](), [src/sources/host_metrics/mod.rs:104-145](), [src/sources/host_metrics/mod.rs:206-228]()

### Configuration and filtering

`FilterList` represents optional include and exclude lists; its patterns use glob matching. The host configuration exposes nested options for cgroups, disk, filesystem, network, and process collectors. [src/sources/host_metrics/mod.rs:89-102](), [src/sources/host_metrics/mod.rs:130-145]()

`CGroupsConfig` includes a hierarchy `levels` setting, an optional base cgroup path, group patterns, and a base directory intended for testing. The cgroups collector is documented as supporting cgroups v2 or hybrid mode on Linux. [src/sources/host_metrics/mod.rs:147-180]()

`FilesystemConfig` provides separate filters for devices, filesystems, and mount points. `filesystem_metrics` obtains partitions, applies those filters, reads usage, and emits free, total, used, and—on non-Windows platforms—used-ratio gauges. [src/sources/host_metrics/filesystem.rs:15-36](), [src/sources/host_metrics/filesystem.rs:62-146]()

`NetworkConfig` filters devices. `network_metrics` reads interface I/O counters, applies the device filter, and emits receive/transmit byte, packet, and error counters, with some counters conditionally available by platform. [src/sources/host_metrics/network.rs:15-24](), [src/sources/host_metrics/network.rs:31-101]()

Sources: [src/sources/host_metrics/mod.rs:89-102](), [src/sources/host_metrics/mod.rs:130-180](), [src/sources/host_metrics/filesystem.rs:15-36](), [src/sources/host_metrics/filesystem.rs:62-146](), [src/sources/host_metrics/network.rs:15-101]()

### Metric collection details

The CPU collector’s `cpu_metrics` method reads per-CPU times through `heim::cpu::times`, labels CPU-time counters with `cpu` and `mode` tags, and emits logical and physical CPU count gauges. CPU modes such as `io_wait` and `nice` are conditionally emitted on Linux. [src/sources/host_metrics/cpu.rs:19-84]()

On Linux, `cgroups_metrics` dispatches according to the detected cgroup mode. Hybrid mode scans both legacy and modern controller locations. `CGroupRecurser` applies the configured hierarchy depth and group filters; its CPU and memory loaders emit counters and gauges into the metrics buffer. [src/sources/host_metrics/cgroups.rs:45-67](), [src/sources/host_metrics/cgroups.rs:69-144](), [src/sources/host_metrics/cgroups.rs:146-189]()

The component schema describes metric families including CPU time, process utilization, cgroup CPU and memory, disk I/O, filesystem usage, load averages, uptime, and boot time. It also defines required `collector` and `host` tags for host metrics. [website/cue/reference/components/sources/host_metrics.cue:69-80](), [website/cue/reference/components/sources/host_metrics.cue:82-146]()

When running in Kubernetes, the component metadata documents a possible partition-usage error involving `/host/proc/sys/fs/binfmt_misc` and suggests excluding the device, filesystem, or mount point. The same metadata says the distributed Helm chart includes a workaround. [website/cue/reference/components/sources/host_metrics.cue:29-43]()

Sources: [src/sources/host_metrics/cpu.rs:19-84](), [src/sources/host_metrics/cgroups.rs:45-67](), [src/sources/host_metrics/cgroups.rs:69-189](), [website/cue/reference/components/sources/host_metrics.cue:29-43](), [website/cue/reference/components/sources/host_metrics.cue:69-146]()

### Diagram: Host Metrics from Configuration to Output

```mermaid
graph TD
    Config["HostMetricsConfig"] --> Collectors["Collector"]
    Collectors --> CPU["HostMetrics::cpu_metrics"]
    Collectors --> Cgroups["HostMetrics::cgroups_metrics"]
    Collectors --> Filesystem["HostMetrics::filesystem_metrics"]
    Collectors --> Network["HostMetrics::network_metrics"]
    CPU --> Buffer["MetricsBuffer"]
    Cgroups --> Buffer
    Filesystem --> Buffer
    Network --> Buffer
    Buffer --> Output["host_metrics metrics output"]
```

Sources: [src/sources/host_metrics/mod.rs:47-145](), [src/sources/host_metrics/cpu.rs:19-24](), [src/sources/host_metrics/cgroups.rs:45-49](), [src/sources/host_metrics/filesystem.rs:52-63](), [src/sources/host_metrics/network.rs:26-33]()

## PostgreSQL Metrics (`postgresql_metrics`)

`PostgresqlMetricsConfig` accepts PostgreSQL connection-URI endpoints, optional include and exclude database regular expressions, a scrape interval, a namespace, and optional TLS configuration containing a CA file. The documented default scrape interval is 15 seconds and the default namespace is `postgresql`. [src/sources/postgresql_metrics.rs:118-184](), [src/sources/postgresql_metrics.rs:186-197]()

The source implementation imports `tokio_postgres` client and row types, OpenSSL connector types, interval-stream utilities, and metric/event helpers. The available excerpt establishes these dependencies and configuration fields but does not show the source’s build or collection methods; details about its queries and result mapping are therefore not asserted here. [src/sources/postgresql_metrics.rs:10-45]()

Sources: [src/sources/postgresql_metrics.rs:10-45](), [src/sources/postgresql_metrics.rs:118-197]()

## MongoDB Metrics (`mongodb_metrics`)

`MongoDbMetricsConfig` accepts a list of MongoDB connection-string endpoints, a scrape interval, and a namespace. The default scrape interval is 15 seconds and the default namespace is `mongodb`. [src/sources/mongodb_metrics/mod.rs:91-136]()

During `build`, the source parses each endpoint into a `MongoDbMetrics` instance, then runs a periodic interval loop. Each tick collects from all configured instances concurrently with `join_all`, flattens the results, and sends them as a batch. The source declares a metrics output and does not support acknowledgements. [src/sources/mongodb_metrics/mod.rs:138-183]()

`MongoDbMetrics::new` parses client options, sets `direct_connection` to `true`, sanitizes the endpoint, and constructs `endpoint` and `host` tags before creating the MongoDB client. [src/sources/mongodb_metrics/mod.rs:185-203]()

Sources: [src/sources/mongodb_metrics/mod.rs:91-136](), [src/sources/mongodb_metrics/mod.rs:138-203]()

## Apache and Nginx Metrics

### Apache Metrics

`ApacheMetricsConfig` accepts `mod_status` endpoint URLs, a scrape interval, and a namespace. Its defaults are a 15-second interval and the `apache` namespace. In `build`, endpoints are parsed as HTTP URIs, an HTTP client is created, and the source task is constructed with the configured interval, namespace, shutdown signal, output sender, and client. [src/sources/apache_metrics/mod.rs:34-64](), [src/sources/apache_metrics/mod.rs:77-108]()

The `apache_metrics` routine creates an interval stream that ends on shutdown, iterates over configured URLs on each tick, sends GET requests, and accepts successful HTTP 200 responses for parsing. The supplied excerpt shows the call to `parser::parse` but does not show the remainder of its result handling. [src/sources/apache_metrics/mod.rs:152-206]()

### Nginx Metrics

`NginxMetricsConfig` accepts endpoints for NGINX instances with `ngx_http_stub_status_module` enabled, a scrape interval, a namespace, optional TLS, and optional authentication. Its default interval is 15 seconds and its default namespace is `nginx`. [src/sources/nginx_metrics/mod.rs:76-115]()

`build` creates TLS settings and an HTTP client, constructs an `NginxMetrics` instance for each endpoint, and runs an interval loop. At each tick it collects from the configured instances concurrently, flattens the results, and sends one metrics batch. The source declares a metrics output and does not support acknowledgements. [src/sources/nginx_metrics/mod.rs:119-169]()

`NginxMetrics::new` stores endpoint-specific tags for `endpoint` and `host`. The `parser` module defines the NGINX status parsing boundary, and the collection code begins after the excerpt shown here. [src/sources/nginx_metrics/mod.rs:32-34](), [src/sources/nginx_metrics/mod.rs:171-207]()

Sources: [src/sources/apache_metrics/mod.rs:34-108](), [src/sources/apache_metrics/mod.rs:152-206](), [src/sources/nginx_metrics/mod.rs:32-34](), [src/sources/nginx_metrics/mod.rs:76-169](), [src/sources/nginx_metrics/mod.rs:171-207]()

## EventStoreDB Metrics (`eventstoredb_metrics`)

`EventStoreDbConfig` configures a stats endpoint, scrape interval, and optional metric namespace. The default endpoint is `https://localhost:2113/stats`, the interval is 15 seconds, and the documented default namespace is `eventstoredb`. [src/sources/eventstoredb_metrics/mod.rs:30-65]()

The `eventstoredb` routine creates an HTTP client and parses the endpoint URI, then uses an interval stream that stops on shutdown. For each tick it sends a GET request, collects the response body, deserializes it into `Stats`, converts the stats to metrics, and sends the metrics as a batch. HTTP, body-collection, and JSON parsing errors are emitted through internal events; a closed output stream ends collection. [src/sources/eventstoredb_metrics/mod.rs:88-155]()

Sources: [src/sources/eventstoredb_metrics/mod.rs:30-86](), [src/sources/eventstoredb_metrics/mod.rs:88-155]()

## AWS ECS Metrics (`aws_ecs_metrics`)

`AwsEcsMetricsSourceConfig` configures the ECS task metadata endpoint, endpoint version, scrape interval, and namespace. The default interval is 15 seconds and the default namespace is `awsecs`. If no endpoint is supplied, the source selects an endpoint from `ECS_CONTAINER_METADATA_URI_V4`, then `ECS_CONTAINER_METADATA_URI`, and finally the version 2 address `http://169.254.170.2/v2`. Version discovery follows the same environment-variable precedence. [src/sources/aws_ecs_metrics/mod.rs:62-137]()

`stats_endpoint` appends `/stats` for version 2 and `/task/stats` for versions 3 and 4. `build` creates an HTTP client and passes the endpoint, interval, namespace, output sender, and shutdown signal to `aws_ecs_metrics`. The source declares a metrics output and does not support acknowledgements. [src/sources/aws_ecs_metrics/mod.rs:139-184]()

The collection routine uses a shutdown-aware interval stream and registers HTTP byte-received tracking. The supplied excerpt ends as its request loop begins, so response parsing and metric construction details are not described here. [src/sources/aws_ecs_metrics/mod.rs:186-197]()

Sources: [src/sources/aws_ecs_metrics/mod.rs:62-137](), [src/sources/aws_ecs_metrics/mod.rs:139-197]()

### Diagram: Monitoring Source Names and Code Entities

```mermaid
graph LR
    Host["host_metrics"] --> HostConfig["HostMetricsConfig"]
    HostConfig --> HostCollector["Collector"]
    HostCollector --> HostCpu["HostMetrics::cpu_metrics"]
    HostCollector --> HostCgroups["HostMetrics::cgroups_metrics"]
    PostgreSQL["postgresql_metrics"] --> PostgreSQLConfig["PostgresqlMetricsConfig"]
    MongoDB["mongodb_metrics"] --> MongoDBConfig["MongoDbMetricsConfig"]
    Apache["apache_metrics"] --> ApacheConfig["ApacheMetricsConfig"]
    ApacheConfig --> ApacheRun["apache_metrics"]
    Nginx["nginx_metrics"] --> NginxConfig["NginxMetricsConfig"]
    NginxConfig --> NginxInstance["NginxMetrics"]
    EventStoreDB["eventstoredb_metrics"] --> EventStoreConfig["EventStoreDbConfig"]
    EventStoreConfig --> EventStoreRun["eventstoredb"]
    ECS["aws_ecs_metrics"] --> ECSConfig["AwsEcsMetricsSourceConfig"]
    ECSConfig --> ECSRun["aws_ecs_metrics"]
```

Sources: [src/sources/host_metrics/mod.rs:47-145](), [src/sources/host_metrics/cpu.rs:19-24](), [src/sources/host_metrics/cgroups.rs:45-49](), [src/sources/postgresql_metrics.rs:130-184](), [src/sources/mongodb_metrics/mod.rs:91-96](), [src/sources/apache_metrics/mod.rs:34-38](), [src/sources/apache_metrics/mod.rs:152-163](), [src/sources/nginx_metrics/mod.rs:76-81](), [src/sources/nginx_metrics/mod.rs:171-180](), [src/sources/eventstoredb_metrics/mod.rs:30-37](), [src/sources/eventstoredb_metrics/mod.rs:88-93](), [src/sources/aws_ecs_metrics/mod.rs:62-70](), [src/sources/aws_ecs_metrics/mod.rs:186-193]()

## Demo Logs (`demo_logs`)

The `demo_logs` source is in scope for this page, but its implementation file was not included in the supplied code excerpts. Its configuration, generation loop, and event format cannot be verified from the available source material.

Sources: No implementation file for `demo_logs` was included in the provided excerpts.

## Redis Source (`redis`)

The Redis source is in scope for this page, but its implementation file was not included in the supplied code excerpts. Its configuration, connection handling, and message-consumption modes cannot be verified from the available source material.

Sources: No implementation file for the Redis source was included in the provided excerpts.

## Internal Metric Emission and Errors

These monitoring sources use internal events for collection and error reporting. For example, the EventStoreDB source registers byte-received and event-received handles, emits byte counts after collecting response bodies, reports HTTP and stats-parsing errors, and emits stream-closed errors when batch delivery fails. [src/sources/eventstoredb_metrics/mod.rs:99-100](), [src/sources/eventstoredb_metrics/mod.rs:110-145]()

The Apache source emits endpoint-byte information for successful responses and calls its parser with the response body, namespace, and current timestamp. [src/sources/apache_metrics/mod.rs:194-206]()

Sources: [src/sources/eventstoredb_metrics/mod.rs:99-145](), [src/sources/apache_metrics/mod.rs:194-206]()

---

# Page: Transforms

# Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)

</details>



Transforms modify, select, route, or convert events within a Vector topology. This page introduces the transform system and its relationship to event data and VRL; implementation details are covered in the child pages. Vector events can be logs, metrics, or traces. [lib/vector-core/src/event/mod.rs:54-61]()

For details about data ingestion and output, see [Sources](#4) and [Sinks](#6). Sources: [lib/vector-core/src/event/mod.rs:54-61]()

## Transform System Architecture

Transforms are part of Vector’s core component system. The core library exposes a transform module, and its event model includes log, metric, and trace variants. The `remap` transform uses VRL to modify data; other transforms provide specialized processing patterns. [lib/vector-core/src/lib.rs:21-41](), [lib/vector-core/src/event/mod.rs:54-61](), [src/transforms/remap.rs:52-60]()

### Transform Types and Traits

Transform configuration and execution are connected to the event-processing pipeline. `RemapConfig` is the configuration type for the `remap` transform; the transform module is exported by `vector-core`. For details on individual transform implementations, see [Remap Transform](#5.1) and [Other Transforms](#5.4). [src/transforms/remap.rs:52-60](), [lib/vector-core/src/lib.rs:38-41]()

**Transform configuration and code entities**

```mermaid
graph LR
    Pipeline["Data processing pipeline"] --> TransformModule["vector_core::transform"]
    TransformModule --> RemapConfig["RemapConfig"]
    RemapConfig --> ProgramConfig["source / file / files"]
    ProgramConfig --> VRL["Vector Remap Language"]
    TransformModule --> OtherTypes["Other transform types"]
```

Sources: [lib/vector-core/src/lib.rs:38-41](), [src/transforms/remap.rs:52-86]()

### Event Processing Pipeline

The `Event` enum represents logs, metrics, and traces. For VRL integration, `VrlTarget` adapts these event types to VRL’s target interface, and `into_events` converts the result back into event data. VRL can produce multiple log or trace events when the program assigns an array to the root value. [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-79](), [lib/vector-core/src/event/vrl_target.rs:166-179]()

**Event types and VRL adapter entities**

```mermaid
graph LR
    Event["Event"] --> Log["Event::Log"]
    Event --> Metric["Event::Metric"]
    Event --> Trace["Event::Trace"]
    Log --> VrlTarget["VrlTarget::new"]
    Metric --> VrlTarget
    Trace --> VrlTarget
    VrlTarget --> Runtime["VRL runtime"]
    Runtime --> TargetEvents["VrlTarget::into_events"]
    TargetEvents --> Output["Event output"]
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-79](), [lib/vector-core/src/event/vrl_target.rs:127-151](), [lib/vector-core/src/event/vrl_target.rs:166-179]()

## Built-in Transform Types

### Remap Transform

The `remap` transform applies a configured VRL program to events. Its configuration accepts a program as `source`, `file`, or `files`, and includes options for handling processing errors and aborts, including the optional `dropped` output via `reroute_dropped`. For details, see [Remap Transform](#5.1). [src/transforms/remap.rs:52-86](), [src/transforms/remap.rs:113-152]()

Sources: [src/transforms/remap.rs:52-86](), [src/transforms/remap.rs:113-152]()

### VRL Language

Vector Remap Language (VRL) is used by `remap` to manipulate event data. VRL also appears in event conditions: `VrlConfig` compiles an expression and requires its result type to be boolean. For details, see [VRL Language](#5.2). [src/transforms/remap.rs:52-60](), [src/conditions/vrl.rs:21-31](), [src/conditions/vrl.rs:51-69]()

Sources: [src/transforms/remap.rs:52-60](), [src/conditions/vrl.rs:21-31](), [src/conditions/vrl.rs:51-69]()

### VRL Standard Library

VRL functions are available to transform programs through the VRL integration. The remap implementation imports `MeaningList` from `vector_vrl_functions::set_semantic_meaning`; the library’s function-level behavior is documented on the child page. For details, see [VRL Standard Library](#5.3). [src/transforms/remap.rs:21-21]()

Sources: [src/transforms/remap.rs:21-21]()

### Other Transforms

Vector also provides transforms for filtering, routing, aggregation, deduplication, sampling, rate limiting, metadata enrichment, and conversion between event types. This page keeps those implementations at a high level; for the supported transform list and details, see [Other Transforms](#5.4).

Sources: [lib/vector-core/src/lib.rs:38-41]()

## Conditions System

Conditions evaluate events and are used to make decisions in component processing. The available condition variants include event-type checks, VRL expressions, and Datadog Search queries. VRL conditions compile with enrichment-table and metrics-storage context, and are restricted to boolean results. For details on how conditions are used by individual transforms, see [Other Transforms](#5.4). [src/conditions/mod.rs:24-50](), [src/conditions/mod.rs:99-120](), [src/conditions/vrl.rs:35-69]()

**Condition configuration and implementation entities**

```mermaid
graph LR
    ConditionConfig["ConditionConfig"] --> VrlConfig["VrlConfig"]
    ConditionConfig --> DatadogSearchConfig["DatadogSearchConfig"]
    VrlConfig --> CompileVRL["compile_vrl"]
    CompileVRL --> Program["Program"]
    Program --> Vrl["Vrl::run"]
    Vrl --> Condition["Condition::check"]
```

Sources: [src/conditions/mod.rs:24-50](), [src/conditions/mod.rs:99-139](), [src/conditions/vrl.rs:35-65](), [src/conditions/vrl.rs:85-127]()

## Internal Event Monitoring

The remap implementation imports and emits internal events for mapping errors and aborts. These events provide a way to observe transform processing failures. For details on remap error handling, see [Remap Transform](#5.1). [src/transforms/remap.rs:17-17](), [src/transforms/remap.rs:43-43]()

Sources: [src/transforms/remap.rs:17-17](), [src/transforms/remap.rs:43-43]()

---

# Page: Remap Transform

# Remap Transform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)

</details>



## Purpose and Scope

The remap transform runs a Vector Remap Language (VRL) program against events as they pass through a topology. Its configuration supports inline programs and program files, controls for metric tag representation and timezone, and options for handling errors, aborts, and dropped-event routing. This page covers the implementation details established by the supplied source excerpts; runtime execution, cache operations, output construction, and behavior tests are not described where their defining code was not included. [src/transforms/remap.rs:52-161]()

For language syntax and compilation concepts, see [VRL Language](#5.2). For other transform types, see [Other Transforms](#5.4).

Sources: [src/transforms/remap.rs:52-161]()

## Configuration Structure

`RemapConfig` is the configurable component definition for the `remap` transform. It accepts a program through `source`, `file`, or `files`; each field is marked as satisfying the shared `program` requirement. The supplied excerpt does not show the validation or loading logic that enforces that requirement. [src/transforms/remap.rs:52-86]()

### Configuration Fields

| Field | Type | Documented behavior |
|---|---|---|
| `source` | `Option<String>` | Inline VRL program to execute for each event. [src/transforms/remap.rs:59-70]() |
| `file` | `Option<PathBuf>` | Path to a VRL program file; relative paths are rooted at the current working directory. [src/transforms/remap.rs:72-78]() |
| `files` | `Option<Vec<PathBuf>>` | Paths to multiple VRL program files; relative paths are rooted at the current working directory. [src/transforms/remap.rs:80-86]() |
| `metric_tag_values` | `MetricTagValues` | Controls how metric tag values are exposed to and accepted from VRL: `single`, `full`, or `auto`. [src/transforms/remap.rs:88-100]() |
| `timezone` | `Option<TimeZone>` | Timezone used for timestamp conversions without an explicit timezone; overrides the global timezone when set. [src/transforms/remap.rs:102-111]() |
| `drop_on_error` | `bool` | Controls whether an event is dropped when VRL processing encounters an error. Defaults to `false`. [src/transforms/remap.rs:113-125]() |
| `drop_on_abort` | `bool` | Controls whether an event is dropped when VRL processing is manually aborted. Defaults to `true`. [src/transforms/remap.rs:127-139]() |
| `reroute_dropped` | `bool` | When enabled, sends dropped events to a specially named `dropped` output, with fields describing why they were dropped. Defaults to `false`. [src/transforms/remap.rs:141-152]() |
| `runtime` | `VrlRuntime` | Hidden configuration field for the VRL runtime. [src/transforms/remap.rs:154-156]() |

The configuration derives `Default` and denies unknown fields during deserialization. [src/transforms/remap.rs:57-59]()

Sources: [src/transforms/remap.rs:52-161]()

### Metric Tag Modes

Remap’s `metric_tag_values` setting determines the shape used to expose metric tags to VRL and how VRL assignments are interpreted. In `single` mode, tags are strings and a multi-value tag exposes its last assigned value; null values are ignored. In `full` mode, tags are arrays of strings or nulls. In `auto` mode, single-value tags are strings and multi-value tags are arrays; writes use the same scalar-versus-array convention. [src/transforms/remap.rs:88-100]()

The event adapter defines corresponding `MetricTagMode` variants: `Single`, `Full`, and `Auto`. Its documentation specifies that `Auto` reads tags using their underlying shape; writes of arrays with at least two elements produce multi-value tags, while a one-element array can normalize to a single-value tag. [lib/vector-core/src/event/vrl_target.rs:38-57]()

Sources: [src/transforms/remap.rs:88-100](), [lib/vector-core/src/event/vrl_target.rs:38-57]()

## Event and VRL Adapter

`Event` is an enum over `Log`, `Metric`, and `Trace`. `VrlTarget` adapts those event variants to VRL targets: logs and traces carry a VRL `Value` alongside `EventMetadata`, while metrics carry the metric, a VRL value, and a tag mode. [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-73]()

**Diagram: Vector event entities mapped to VRL target entities**

```mermaid
flowchart LR
    Event["Event"] --> LogVariant["Event::Log"]
    Event --> MetricVariant["Event::Metric"]
    Event --> TraceVariant["Event::Trace"]
    LogVariant --> VrlLog["VrlTarget::LogEvent"]
    MetricVariant --> VrlMetric["VrlTarget::Metric"]
    TraceVariant --> VrlTrace["VrlTarget::Trace"]
    VrlLog --> LogData["Value + EventMetadata"]
    VrlMetric --> MetricData["Metric + Value + MetricTagMode"]
    VrlTrace --> TraceData["Value + EventMetadata"]
```

Sources: [lib/vector-core/src/event/mod.rs:54-61](), [lib/vector-core/src/event/vrl_target.rs:60-73]()

`VrlTarget::new` consumes an `Event` and uses `ProgramInfo` and `MetricTagMode` when creating the target. For metrics, it calls `precompute_metric_value` to prepare the VRL value representation; for logs and traces, it separates the event payload from its metadata. [lib/vector-core/src/event/vrl_target.rs:127-151]()

**Diagram: `VrlTarget::new` connections between runtime concepts and code entities**

```mermaid
flowchart LR
    InputEvent["Event"] --> NewTarget["VrlTarget::new"]
    ProgramInfo["ProgramInfo"] --> NewTarget
    TagMode["MetricTagMode"] --> NewTarget
    NewTarget --> LogTarget["VrlTarget::LogEvent"]
    NewTarget --> MetricTarget["VrlTarget::Metric"]
    NewTarget --> TraceTarget["VrlTarget::Trace"]
    MetricTarget --> Precompute["precompute_metric_value"]
```

Sources: [lib/vector-core/src/event/vrl_target.rs:127-151]()

`VrlTarget::into_events` converts a target back into event output. Its documented contract allows one input event to become multiple events when VRL assigns an array to `.`. The visible implementation excerpt shows the log-target branches: an object becomes one event, and an array becomes an iterator of logs. [lib/vector-core/src/event/vrl_target.rs:166-183]()

Sources: [lib/vector-core/src/event/vrl_target.rs:166-183]()

## Error Handling and Dropped Events

The configuration distinguishes VRL errors from manual aborts. `drop_on_error` controls errors encountered during processing; `drop_on_abort` controls manually aborted processing. The configuration comments describe the alternative behavior as forwarding the original, unmodified event. When a dropped event is rerouted, `reroute_dropped` sends the original event to an output named `dropped` and annotates it with information about why it was dropped. [src/transforms/remap.rs:113-152]()

The supplied source excerpt does not include the runtime branches that implement these choices, the annotation fields, or the output-buffer routing calls. Therefore, this page does not specify those implementation details or claim a particular annotation layout. [src/transforms/remap.rs:113-152]()

Sources: [src/transforms/remap.rs:113-152]()

## Program Caching

The remap module defines `CacheKey` as a pair of `TableRegistry` and schema `Definition`, and `CacheValue` as a tuple of `Program`, `String`, and `MeaningList`. `RemapConfig` also contains a hidden, serde-skipped cache field whose declaration begins in the provided excerpt. The remainder of that declaration and the cache lookup, insertion, invalidation, or compilation flow are not shown, so their behavior cannot be established from the supplied contents. [src/transforms/remap.rs:48-50](), [src/transforms/remap.rs:154-161]()

Sources: [src/transforms/remap.rs:48-50](), [src/transforms/remap.rs:154-161]()

## Behavior Tests

The supplied `remap.rs` excerpt contains the configuration definition and stops before any test module or runtime implementation. It therefore does not establish which remap behavior tests exist or what cases they cover. [src/transforms/remap.rs:1-161]()

Sources: [src/transforms/remap.rs:1-161]()

---

# Page: VRL Language

# VRL Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-vrl/cli/Cargo.toml](lib/vector-vrl/cli/Cargo.toml)
- [lib/vector-vrl/functions/Cargo.toml](lib/vector-vrl/functions/Cargo.toml)
- [lib/vector-vrl/tests/Cargo.toml](lib/vector-vrl/tests/Cargo.toml)
- [lib/vector-vrl/web-playground/Cargo.toml](lib/vector-vrl/web-playground/Cargo.toml)
- [lib/vector-vrl/web-playground/build.rs](lib/vector-vrl/web-playground/build.rs)
- [lib/vector-vrl/web-playground/public/assets/dd_icon_rgb.svg](lib/vector-vrl/web-playground/public/assets/dd_icon_rgb.svg)
- [lib/vector-vrl/web-playground/public/index.css](lib/vector-vrl/web-playground/public/index.css)
- [lib/vector-vrl/web-playground/public/index.html](lib/vector-vrl/web-playground/public/index.html)
- [lib/vector-vrl/web-playground/public/index.js](lib/vector-vrl/web-playground/public/index.js)
- [lib/vector-vrl/web-playground/src/lib.rs](lib/vector-vrl/web-playground/src/lib.rs)
- [website/content/en/blog/vector-remap-language.md](website/content/en/blog/vector-remap-language.md)
- [website/content/en/docs/reference/configuration/unit-tests.md](website/content/en/docs/reference/configuration/unit-tests.md)
- [website/content/en/docs/reference/vrl/errors.md](website/content/en/docs/reference/vrl/errors.md)
- [website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md](website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md)
- [website/cue/reference/remap/concepts/assertions.cue](website/cue/reference/remap/concepts/assertions.cue)
- [website/cue/reference/remap/concepts/event.cue](website/cue/reference/remap/concepts/event.cue)
- [website/cue/reference/remap/errors/305_divide_by_zero_error.cue](website/cue/reference/remap/errors/305_divide_by_zero_error.cue)
- [website/cue/reference/remap/errors/651_unnecessary_error_coalescing_operation.cue](website/cue/reference/remap/errors/651_unnecessary_error_coalescing_operation.cue)
- [website/cue/reference/remap/expressions/assignment.cue](website/cue/reference/remap/expressions/assignment.cue)
- [website/cue/reference/remap/expressions/path.cue](website/cue/reference/remap/expressions/path.cue)
- [website/cue/reference/remap/features/high_quality_error_messages.cue](website/cue/reference/remap/features/high_quality_error_messages.cue)
- [website/cue/reference/remap/features/type_safety.cue](website/cue/reference/remap/features/type_safety.cue)
- [website/cue/reference/remap/literals/regular_expression.cue](website/cue/reference/remap/literals/regular_expression.cue)
- [website/cue/reference/remap/literals/string.cue](website/cue/reference/remap/literals/string.cue)
- [website/layouts/partials/admonition.html](website/layouts/partials/admonition.html)

</details>



## Purpose and Scope

This page describes the VRL (Vector Remap Language) material supported by the provided code and documentation: its documented syntax, the compilation and execution path used by the web playground, the type-state and target values visible in that path, the playground’s runtime environment, enrichment-related crate integration, and the VRL CLI crate’s declared dependencies and features. The available files do not expose the standalone CLI’s command implementation or Vector’s production `remap` compilation path, so those details are not inferred here. [lib/vector-vrl/web-playground/src/lib.rs:3-10](), [lib/vector-vrl/cli/Cargo.toml:1-19]()

Sources: [lib/vector-vrl/web-playground/src/lib.rs:3-10](), [lib/vector-vrl/cli/Cargo.toml:1-19]()

---

## Syntax and Language Reference

The supplied syntax reference describes regular-expression literals using the `r` sigil and single-quoted patterns. It identifies the underlying syntax as Rust regex syntax, documents combinable flags, and describes named capture groups. [website/cue/reference/remap/literals/regular_expression.cue:3-11](), [website/cue/reference/remap/literals/regular_expression.cue:20-37](), [website/cue/reference/remap/literals/regular_expression.cue:39-50]()

| Syntax element | Documented behavior |
|---|---|
| `r'...'` | Defines a regular-expression literal. [website/cue/reference/remap/literals/regular_expression.cue:9-11]() |
| Flags such as `i`, `m`, `x`, and `s` | Control matching behavior; flags can be combined. [website/cue/reference/remap/literals/regular_expression.cue:20-37]() |
| `?P<name>` capture declaration | Gives a capture group a name, which can be used to associate extracted values with keys. [website/cue/reference/remap/literals/regular_expression.cue:39-50]() |

The supplied upgrade documentation records that the modulo operator was removed in VRL 0.25.0 and recommends the `mod` function instead. It also documents metadata path syntax introduced in that release, including `%` paths and deletion with `del`. [website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md:33-48](), [website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md:119-129]()

Sources: [website/cue/reference/remap/literals/regular_expression.cue:3-50](), [website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md:33-48](), [website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md:119-129]()

---

## Compilation and Type System

The web playground’s Rust entry point imports the VRL compiler APIs `CompileConfig`, `TargetValue`, `TimeZone`, `TypeState`, and `compile_with_state`, along with `Runtime` and `Terminate`. Its `compile` function obtains the available Vector VRL functions through `vector_vrl_functions::all()`, creates a default `TypeState`, initializes a default runtime and compile configuration, and invokes `compile_with_state` with the source program, function set, type state, and configuration. [lib/vector-vrl/web-playground/src/lib.rs:3-10](), [lib/vector-vrl/web-playground/src/lib.rs:90-99](), [lib/vector-vrl/web-playground/src/lib.rs:126-129]()

A successful compile produces a program that the runtime resolves against a `TargetValue`. Compilation diagnostics are converted into a `VrlDiagnosticResult`; runtime termination is separately formatted from the termination’s expression error. The supplied implementation therefore distinguishes compile-time diagnostics from runtime errors. [lib/vector-vrl/web-playground/src/lib.rs:64-87](), [lib/vector-vrl/web-playground/src/lib.rs:126-129](), [lib/vector-vrl/web-playground/src/lib.rs:131-165]()

The visible type-system integration is limited to constructing `TypeState::default()` and passing it to `compile_with_state`. These files do not show the internal type-checking rules, inferred schemas, or production event type-state setup. [lib/vector-vrl/web-playground/src/lib.rs:97-99](), [lib/vector-vrl/web-playground/src/lib.rs:126-129]()

### Playground compilation flow

```mermaid
flowchart LR
    Input["Input { program, event }"] --> Compile["compile"]
    Functions["vector_vrl_functions::all()"] --> Compile
    TypeState["TypeState::default()"] --> Compile
    Config["CompileConfig::default()"] --> Compile
    Compile --> CompileWithState["compile_with_state"]
    CompileWithState -->| "success" | Program["compilation_result.program"]
    CompileWithState -->| "diagnostics" | DiagnosticList["DiagnosticList"]
    Program --> Runtime["Runtime::resolve"]
    Target["TargetValue { value, metadata, secrets }"] --> Runtime
    Timezone["TimeZone"] --> Runtime
    Runtime -->| "success" | Result["VrlCompileResult"]
    Runtime -->| "termination" | RuntimeError["VrlDiagnosticResult"]
```

Title: Playground compile-and-run data flow

Sources: [lib/vector-vrl/web-playground/src/lib.rs:90-129](), [lib/vector-vrl/web-playground/src/lib.rs:131-165]()

### Code entities and responsibilities

| Responsibility | Code entity | Role evidenced by the supplied files |
|---|---|---|
| Input transport | `Input` | Holds a program string and a VRL `Value` event. [lib/vector-vrl/web-playground/src/lib.rs:18-31]() |
| Function environment | `vector_vrl_functions::all()` | Supplies the functions passed to compilation. [lib/vector-vrl/web-playground/src/lib.rs:90-95]() |
| Compile-time state | `TypeState::default()` | Is passed to `compile_with_state`. [lib/vector-vrl/web-playground/src/lib.rs:96-99](), [lib/vector-vrl/web-playground/src/lib.rs:126-129]() |
| Compilation | `compile_with_state` | Compiles the input program and returns either a compilation result or diagnostics. [lib/vector-vrl/web-playground/src/lib.rs:126-129]() |
| Runtime target | `TargetValue` | Carries the event value, an empty object for metadata, and a `Secrets` value. [lib/vector-vrl/web-playground/src/lib.rs:120-124]() |
| Execution | `Runtime::resolve` | Executes the compiled program against the target and selected timezone. [lib/vector-vrl/web-playground/src/lib.rs:131-140]() |
| Diagnostic formatting | `VrlDiagnosticResult` | Formats compile diagnostics and runtime termination errors. [lib/vector-vrl/web-playground/src/lib.rs:57-87]() |

Sources: [lib/vector-vrl/web-playground/src/lib.rs:18-31](), [lib/vector-vrl/web-playground/src/lib.rs:57-87](), [lib/vector-vrl/web-playground/src/lib.rs:90-165]()

---

## External Environment and Enrichment Integration

### Runtime target and timezone

The playground constructs a `TargetValue` from the supplied event. The event becomes the target’s `value`; metadata starts as an empty object; and secrets start as `Secrets::new()`. The program runs with a timezone selected from the optional timezone string: absent, empty, or `"Default"` selects `TimeZone::default()`, while another string is parsed as a named timezone. An invalid identifier returns a diagnostic instead of silently using the default. [lib/vector-vrl/web-playground/src/lib.rs:96-124]()

The runtime measures execution with the browser Performance API when it is available; otherwise, it runs without recording elapsed time. On success, the result includes serialized event output, serialized last-expression output, the returned `Value`, the final target value, and optional elapsed time. [lib/vector-vrl/web-playground/src/lib.rs:131-162]()

### Enrichment crate boundary

The `vector-vrl-functions` crate declares a dependency on the `enrichment` crate. The supplied files do not show how enrichment tables are registered, exposed to VRL functions, or queried at compile time or runtime; those integration details cannot be established from this file set. [lib/vector-vrl/functions/Cargo.toml:12-24]()

#### Environment handoff: user-facing concepts to implementation entities

```mermaid
flowchart LR
    Program["VRL program"] --> Input["Input"]
    Event["Event JSON value"] --> Input
    Input --> Compile["compile"]
    Compile --> Functions["vector_vrl_functions::all()"]
    Compile --> TypeState["TypeState::default()"]
    Compile --> Compiler["compile_with_state"]
    Compiler --> ProgramResult["compilation_result.program"]
    ProgramResult --> Resolve["Runtime::resolve"]
    Resolve --> Target["TargetValue"]
    Target --> Value["target_value.value"]
    Target --> Metadata["target_value.metadata"]
    Target --> Secrets["target_value.secrets"]
    TimezoneInput["tz_str"] --> TimeZone["TimeZone"]
    TimeZone --> Resolve
```

Title: Playground environment mapped to VRL implementation entities

Sources: [lib/vector-vrl/web-playground/src/lib.rs:90-129](), [lib/vector-vrl/web-playground/src/lib.rs:131-140]()

Sources: [lib/vector-vrl/web-playground/src/lib.rs:90-140](), [lib/vector-vrl/functions/Cargo.toml:12-24]()

---

## VRL CLI

The standalone CLI is defined as the `vector-vrl-cli` Cargo package. Its manifest declares `clap`, `vector-vrl-functions`, and `vrl` dependencies, and enables the `vrl/stdlib` feature by default. The supplied manifest does not include the CLI’s entry point, argument definitions, commands, or execution flow, so those behaviors are not documented here. [lib/vector-vrl/cli/Cargo.toml:1-19]()

| Manifest item | Declared purpose or setting |
|---|---|
| Package | `vector-vrl-cli`, unpublished, edition 2024. [lib/vector-vrl/cli/Cargo.toml:1-7]() |
| Default feature | `vrl/stdlib`, described in the manifest as enabling the full VRL standard library. [lib/vector-vrl/cli/Cargo.toml:12-14]() |
| Dependencies | `clap`, `vector-vrl-functions`, and `vrl`. [lib/vector-vrl/cli/Cargo.toml:16-19]() |

Sources: [lib/vector-vrl/cli/Cargo.toml:1-19]()

---

## VRL Web Playground

The playground is a WebAssembly library built with `wasm-bindgen`. Its manifest enables the VRL standard library by default and enables VRL documentation support; it also depends on `vector-vrl-functions`. [lib/vector-vrl/web-playground/Cargo.toml:14-30]()

The JavaScript frontend initializes the WebAssembly module and loads Monaco concurrently. It binds the exported `run_vrl` function and version information, registers the `vrl` language, installs a tokenizer and completion provider, and creates separate editors for the program, input event, output event, and returned value. [lib/vector-vrl/web-playground/public/index.js:1-11](), [lib/vector-vrl/web-playground/public/index.js:44-49](), [lib/vector-vrl/web-playground/public/index.js:58-109]()

The Rust `run_vrl` export deserializes the JavaScript input into `Input`, calls `compile`, and serializes either the successful result or diagnostic result back to JavaScript. The browser UI provides a run action and documents Shift+Enter as the run shortcut. [lib/vector-vrl/web-playground/src/lib.rs:168-181](), [lib/vector-vrl/web-playground/public/index.js:122-127](), [lib/vector-vrl/web-playground/public/index.html:55-65]()

The frontend keeps a run-history key and maximum-entry setting, populates a history selector, and supports loading example programs into the program and event editors. [lib/vector-vrl/web-playground/public/index.js:13-18](), [lib/vector-vrl/web-playground/public/index.js:132-145](), [lib/vector-vrl/web-playground/public/index.js:153-172]()

### Playground request and response path

```mermaid
sequenceDiagram
    participant User as "Playground user"
    participant Frontend as "VrlWebPlayground"
    participant Wasm as "run_vrl"
    participant Compile as "compile"
    participant Compiler as "compile_with_state"
    participant Runtime as "Runtime::resolve"
    User->>Frontend: "Edit program and event; run"
    Frontend->>Wasm: "run_vrl(incoming, tz_str)"
    Wasm->>Compile: "Input and timezone"
    Compile->>Compiler: "program, functions, TypeState, CompileConfig"
    Compiler-->>Compile: "compilation result or diagnostics"
    Compile->>Runtime: "target_value, program, timezone"
    Runtime-->>Compile: "runtime result or Terminate"
    Compile-->>Wasm: "VrlCompileResult or VrlDiagnosticResult"
    Wasm-->>Frontend: "Serialized JsValue"
    Frontend-->>User: "Event output, returned value, or diagnostic"
```

Title: Browser playground execution path

Sources: [lib/vector-vrl/web-playground/public/index.js:44-49](), [lib/vector-vrl/web-playground/public/index.js:58-109](), [lib/vector-vrl/web-playground/src/lib.rs:90-181]()

Sources: [lib/vector-vrl/web-playground/Cargo.toml:14-30](), [lib/vector-vrl/web-playground/public/index.js:1-18](), [lib/vector-vrl/web-playground/public/index.js:44-109](), [lib/vector-vrl/web-playground/src/lib.rs:168-181]()

---

## Tests and Configuration Testing

The `vector-vrl-tests` package depends on `vrl` with the standard library enabled, `vector-vrl-functions` with the `dnstap` and `vrl-metrics` features, and the `enrichment` and `vector-vrl-metrics` crates. The manifest establishes these test-crate dependencies but does not show the test cases themselves. [lib/vector-vrl/tests/Cargo.toml:1-17]()

Vector configuration unit tests can exercise transforms by supplying inputs and checking outputs. The documentation describes using VRL conditions and assertions, including `assert` and `assert_eq`, to verify transformed event fields and values. [website/content/en/docs/reference/configuration/unit-tests.md:12-23](), [website/content/en/docs/reference/configuration/unit-tests.md:44-54](), [website/content/en/docs/reference/configuration/unit-tests.md:119-169]()

Sources: [lib/vector-vrl/tests/Cargo.toml:1-29](), [website/content/en/docs/reference/configuration/unit-tests.md:12-23](), [website/content/en/docs/reference/configuration/unit-tests.md:44-54](), [website/content/en/docs/reference/configuration/unit-tests.md:119-169]()

---

# Page: VRL Standard Library

# VRL Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rustfmt.toml](.rustfmt.toml)
- [lib/vector-vrl/functions/src/get_secret.rs](lib/vector-vrl/functions/src/get_secret.rs)
- [lib/vector-vrl/functions/src/remove_secret.rs](lib/vector-vrl/functions/src/remove_secret.rs)
- [lib/vector-vrl/functions/src/set_secret.rs](lib/vector-vrl/functions/src/set_secret.rs)
- [lib/vector-vrl/functions/src/set_semantic_meaning.rs](lib/vector-vrl/functions/src/set_semantic_meaning.rs)
- [vdev/src/commands/build/component_docs/mod.rs](vdev/src/commands/build/component_docs/mod.rs)
- [vdev/src/commands/build/component_docs/runner.rs](vdev/src/commands/build/component_docs/runner.rs)
- [vdev/src/commands/build/component_docs/schema.rs](vdev/src/commands/build/component_docs/schema.rs)
- [vdev/src/commands/build/component_docs/schema_core.rs](vdev/src/commands/build/component_docs/schema_core.rs)
- [vdev/src/commands/build/component_docs/schema_utils.rs](vdev/src/commands/build/component_docs/schema_utils.rs)
- [vdev/src/commands/build/component_examples.rs](vdev/src/commands/build/component_examples.rs)
- [vdev/src/commands/check/fmt.rs](vdev/src/commands/check/fmt.rs)
- [vdev/src/commands/fmt.rs](vdev/src/commands/fmt.rs)
- [vdev/src/utils/paths.rs](vdev/src/utils/paths.rs)
- [website/cue/reference.cue](website/cue/reference.cue)
- [website/cue/reference/components/sinks/generated/greptimedb_logs.cue](website/cue/reference/components/sinks/generated/greptimedb_logs.cue)
- [website/cue/reference/components/transforms/remap.cue](website/cue/reference/components/transforms/remap.cue)
- [website/cue/reference/remap/concepts/metrics.cue](website/cue/reference/remap/concepts/metrics.cue)
- [website/cue/reference/remap/expressions.cue](website/cue/reference/remap/expressions.cue)
- [website/cue/reference/remap/expressions/function_call.cue](website/cue/reference/remap/expressions/function_call.cue)
- [website/layouts/partials/badge.html](website/layouts/partials/badge.html)
- [website/layouts/partials/data.html](website/layouts/partials/data.html)

</details>



## Purpose and Scope

The Vector Remap Language (VRL) Standard Library provides over 200 built-in functions for data transformation within Vector's `remap` transform [website/cue/reference/components/transforms/remap.cue:3-12](). The library encompasses parsing, encoding, hashing, type checking, secret management, semantic meaning assignment, and enrichment table lookups [website/cue/reference/remap/expressions/function_call.cue:1-194]().

Functions are aggregated from three primary sources during VRL program compilation:
1. **VRL Core Standard Library**: Provided by the upstream `vrl` crate containing core language primitives and utilities.
2. **Vector Enrichment Functions**: Provided by `vector_lib::enrichment` for interacting with CSV, GeoIP, MMDB, and memory tables.
3. **Vector-Specific Functions**: Provided by `vector-vrl-functions`—including specialized modules for secret management (`get_secret`, `set_secret`, `remove_secret`) and semantic meaning assignment (`set_semantic_meaning`) [lib/vector-vrl/functions/src/get_secret.rs:1-91](), [lib/vector-vrl/functions/src/set_secret.rs:1-90](), [lib/vector-vrl/functions/src/set_semantic_meaning.rs:1-186]().

Sources: [website/cue/reference/components/transforms/remap.cue:3-12](), [lib/vector-vrl/functions/src/get_secret.rs:1-91](), [lib/vector-vrl/functions/src/set_secret.rs:1-90](), [lib/vector-vrl/functions/src/set_semantic_meaning.rs:1-186]()

---

## Function Categories and Implementation

VRL functions are grouped into logical categories governing data manipulation, type safety, and runtime behavior.

| Category | Purpose | Key Functions / Modules |
| :--- | :--- | :--- |
| **Type Checking** | Validating data types at runtime/compile-time | `is_string`, `is_boolean`, `is_array`, `is_object` |
| **Parsing & Encoding** | Decoding structured data and serializing formats | `parse_json`, `parse_syslog`, `parse_csv`, `encode_json` |
| **Cryptography & Hashing**| Generating hashes and cryptographic signatures | `sha256`, `md5`, `hmac` |
| **Secret Management** | Managing sensitive tokens in event metadata | `get_secret`, `set_secret`, `remove_secret` |
| **Semantic Meaning** | Associating semantic types to event fields | `set_semantic_meaning` |

Sources: [lib/vector-vrl/functions/src/get_secret.rs:23-75](), [lib/vector-vrl/functions/src/set_secret.rs:27-72](), [lib/vector-vrl/functions/src/set_semantic_meaning.rs:33-173]()

---

## Secret Management Functions

Vector provides specialized functions to manage secrets during event processing. These functions interact directly with event-level secret stores (`Context::target_mut().insert_secret`) [lib/vector-vrl/functions/src/set_secret.rs:21-23]().

* `get_secret`: Retrieves a secret value by key, returning bytes or `null` if not found [lib/vector-vrl/functions/src/get_secret.rs:13-20]().
* `set_secret`: Stores a secret key-value pair in the event context [lib/vector-vrl/functions/src/set_secret.rs:13-24]().
* `remove_secret`: Deletes a secret from the event context by key [lib/vector-vrl/functions/src/remove_secret.rs:13-17]().

### Secret Management Architecture

Title: "Secret Management Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["VRL Secret Expressions"]
    end

    subgraph "Code Entity Space"
        B["lib/vector-vrl/functions/src/get_secret.rs::GetSecret"]
        C["lib/vector-vrl/functions/src/set_secret.rs::SetSecret"]
        D["lib/vector-vrl/functions/src/remove_secret.rs::RemoveSecret"]
        E["vrl::prelude::Context"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
```

Sources: [lib/vector-vrl/functions/src/get_secret.rs:1-91](), [lib/vector-vrl/functions/src/set_secret.rs:1-90](), [lib/vector-vrl/functions/src/remove_secret.rs:1-81]()

---

## Semantic Meaning and Schema Tracking

The `set_semantic_meaning` function allows VRL scripts to statically annotate event or metadata fields with semantic types (e.g., `timestamp`, `host`, `message`) [lib/vector-vrl/functions/src/set_semantic_meaning.rs:35-71](). 

### Compilation and Validation

Unlike standard runtime functions, `set_semantic_meaning` executes entirely at compile time (`SetSemanticMeaning::compile`) and exerts no runtime overhead (`SetSemanticMeaningFn::resolve` returns `Value::Null`) [lib/vector-vrl/functions/src/set_semantic_meaning.rs:81-186](). It validates that:
1. The target path points to an external event or metadata field (local variables are rejected) [lib/vector-vrl/functions/src/set_semantic_meaning.rs:96-121]().
2. The target field exists in the `TypeState` schema [lib/vector-vrl/functions/src/set_semantic_meaning.rs:123-145]().
3. The semantic meaning is not multiply-assigned to conflicting fields within the same program [lib/vector-vrl/functions/src/set_semantic_meaning.rs:147-169]().

### Semantic Meaning Architecture

Title: "Semantic Meaning Compilation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        F["VRL set_semantic_meaning Call"]
    end

    subgraph "Code Entity Space"
        G["lib/vector-vrl/functions/src/set_semantic_meaning.rs::SetSemanticMeaning"]
        H["lib/vector-vrl/functions/src/set_semantic_meaning.rs::SetSemanticMeaningFn"]
        I["vrl::prelude::TypeState"]
    end

    F --> G
    G --> I
    G --> H
```

Sources: [lib/vector-vrl/functions/src/set_semantic_meaning.rs:1-186]()

---

## Enrichment Table Integration

Enrichment functions bridge VRL with Vector's internal `Table` registry, enabling lookups against various backend types:
* **File (CSV)**: Parses comma-separated values with type coercion [src/enrichment_tables/file.rs:1-122]().
* **GeoIP / MMDB**: MaxMind binary database lookups for IP geolocation [src/enrichment_tables/geoip.rs:1-117](), [src/enrichment_tables/mmdb.rs:1-51]().
* **Memory**: High-performance in-memory tables backed by `evmap` [src/enrichment_tables/memory/table.rs:114-143]().

Sources: [src/enrichment_tables/file.rs:67-69](), [src/enrichment_tables/geoip.rs:112-117](), [src/enrichment_tables/memory/table.rs:114-122]()

---

# Page: Other Transforms

# Other Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deny.toml](deny.toml)
- [lib/codecs/src/decoding/decompression.rs](lib/codecs/src/decoding/decompression.rs)
- [lib/vector-common/src/cpu_time.rs](lib/vector-common/src/cpu_time.rs)
- [lib/vector-common/src/decompression.rs](lib/vector-common/src/decompression.rs)
- [lib/vector-core/src/event/lua/event.rs](lib/vector-core/src/event/lua/event.rs)
- [lib/vector-core/src/event/lua/log.rs](lib/vector-core/src/event/lua/log.rs)
- [lib/vector-core/src/event/lua/metric.rs](lib/vector-core/src/event/lua/metric.rs)
- [lib/vector-core/src/event/lua/util.rs](lib/vector-core/src/event/lua/util.rs)
- [src/config/sink.rs](src/config/sink.rs)
- [src/config/sink_validated.rs](src/config/sink_validated.rs)
- [src/config/source.rs](src/config/source.rs)
- [src/config/transform.rs](src/config/transform.rs)
- [src/config/unix.rs](src/config/unix.rs)
- [src/config/validation.rs](src/config/validation.rs)
- [src/config/watcher.rs](src/config/watcher.rs)
- [src/internal_events/log_to_metric.rs](src/internal_events/log_to_metric.rs)
- [src/internal_events/lua.rs](src/internal_events/lua.rs)
- [src/internal_events/sample.rs](src/internal_events/sample.rs)
- [src/transforms/aws_ec2_metadata.rs](src/transforms/aws_ec2_metadata.rs)
- [src/transforms/delay.rs](src/transforms/delay.rs)
- [src/transforms/filter.rs](src/transforms/filter.rs)
- [src/transforms/log_to_metric.rs](src/transforms/log_to_metric.rs)
- [src/transforms/lua/v1/mod.rs](src/transforms/lua/v1/mod.rs)
- [src/transforms/lua/v2/mod.rs](src/transforms/lua/v2/mod.rs)
- [src/transforms/metric_to_log.rs](src/transforms/metric_to_log.rs)
- [src/transforms/reduce/config.rs](src/transforms/reduce/config.rs)
- [src/transforms/reduce/mod.rs](src/transforms/reduce/mod.rs)
- [src/transforms/route.rs](src/transforms/route.rs)
- [src/transforms/sample/config.rs](src/transforms/sample/config.rs)
- [src/transforms/sample/mod.rs](src/transforms/sample/mod.rs)
- [src/transforms/sample/tests.rs](src/transforms/sample/tests.rs)
- [src/transforms/sample/transform.rs](src/transforms/sample/transform.rs)
- [src/transforms/tag_cardinality_limit/config.rs](src/transforms/tag_cardinality_limit/config.rs)
- [src/transforms/tag_cardinality_limit/mod.rs](src/transforms/tag_cardinality_limit/mod.rs)
- [src/transforms/tag_cardinality_limit/tag_value_set.rs](src/transforms/tag_cardinality_limit/tag_value_set.rs)
- [src/transforms/tag_cardinality_limit/tests.rs](src/transforms/tag_cardinality_limit/tests.rs)
- [src/transforms/throttle/config.rs](src/transforms/throttle/config.rs)
- [src/transforms/throttle/mod.rs](src/transforms/throttle/mod.rs)
- [src/transforms/throttle/rate_limiter.rs](src/transforms/throttle/rate_limiter.rs)
- [src/transforms/throttle/transform.rs](src/transforms/throttle/transform.rs)
- [website/cue/reference/components/generated/transforms.cue](website/cue/reference/components/generated/transforms.cue)
- [website/cue/reference/components/transforms/aws_ec2_metadata.cue](website/cue/reference/components/transforms/aws_ec2_metadata.cue)
- [website/cue/reference/components/transforms/generated/remap.cue](website/cue/reference/components/transforms/generated/remap.cue)
- [website/cue/reference/components/transforms/generated/sample.cue](website/cue/reference/components/transforms/generated/sample.cue)
- [website/cue/reference/components/transforms/generated/tag_cardinality_limit.cue](website/cue/reference/components/transforms/generated/tag_cardinality_limit.cue)
- [website/cue/reference/components/transforms/tag_cardinality_limit.cue](website/cue/reference/components/transforms/tag_cardinality_limit.cue)
- [website/generated/example-configs/transforms/sample/advanced.yaml](website/generated/example-configs/transforms/sample/advanced.yaml)

</details>



## Purpose and scope

This page covers transforms other than Remap and the VRL language and standard library. It describes the implementations for which source excerpts are available here: `filter`, `route`, `log_to_metric`, `metric_to_log`, `aws_ec2_metadata`, and Lua v2. The requested transform set also includes `exclusive_route`, `aggregate`, `dedupe`, `reduce`, `sample`, `throttle`, `tag_cardinality_limit`, `delay`, and `window`; their implementation files are identified in the supplied file list, but their contents and line numbers were not provided. Detailed behavioral descriptions for those transforms therefore cannot be substantiated from the available source material.

Sources: [src/transforms/filter.rs:19-28](), [src/transforms/route.rs:17-23](), [src/transforms/log_to_metric.rs:42-78](), [src/transforms/metric_to_log.rs:30-69](), [src/transforms/aws_ec2_metadata.rs:93-146](), [src/transforms/lua/v2/mod.rs:73-112]()

## Overview

Transform configuration is represented by `TransformConfig`; each transform config builds a runtime `Transform`. `TransformContext` supplies shared context including enrichment tables, metrics storage, schema definitions, global options, and extra context. [src/config/transform.rs:28-48](), [src/config/transform.rs:129-159]()

The covered implementations provide condition-based filtering and routing, conversion between log and metric event types, EC2 metadata enrichment, and Lua scripting with lifecycle hooks and timers. [src/transforms/filter.rs:19-28](), [src/transforms/route.rs:61-96](), [src/transforms/log_to_metric.rs:42-78](), [src/transforms/metric_to_log.rs:30-69](), [src/transforms/aws_ec2_metadata.rs:93-146](), [src/transforms/lua/v2/mod.rs:73-112]()

### Code Entity Mapping: Transform Architecture

This diagram associates transform names with the configuration and runtime entities visible in the supplied source excerpts. `FunctionTransform`, `SyncTransform`, and `TaskTransform` identify distinct transform interfaces used by the shown implementations. [src/transforms/filter.rs:16-17](), [src/transforms/filter.rs:78-103](), [src/transforms/route.rs:1-4](), [src/transforms/route.rs:19-23](), [src/transforms/aws_ec2_metadata.rs:32-42]()

```mermaid
graph TD
    subgraph "Transform Configurations"
        FilterConfig["FilterConfig"] --> Filter["Filter"]
        RouteConfig["RouteConfig"] --> Route["Route"]
        LogToMetricConfig["LogToMetricConfig"] --> LogToMetric["LogToMetric"]
        MetricToLogConfig["MetricToLogConfig"] --> MetricToLog["MetricToLog"]
        Ec2Metadata["Ec2Metadata"] --> Ec2MetadataTransform["Ec2MetadataTransform"]
        LuaConfig["LuaConfig"] --> RuntimeTransform["RuntimeTransform"]
    end
    subgraph "Transform Interfaces"
        FunctionTransform["FunctionTransform"]
        SyncTransform["SyncTransform"]
        TaskTransform["TaskTransform"]
    end
    Filter --> FunctionTransform
    LogToMetric --> FunctionTransform
    MetricToLog --> FunctionTransform
    Route --> SyncTransform
    Ec2MetadataTransform --> TaskTransform
```

Sources: [src/transforms/filter.rs:16-17](), [src/transforms/filter.rs:78-103](), [src/transforms/route.rs:1-4](), [src/transforms/route.rs:19-23](), [src/transforms/log_to_metric.rs:35-38](), [src/transforms/metric_to_log.rs:18-27](), [src/transforms/aws_ec2_metadata.rs:32-42](), [src/transforms/lua/v2/mod.rs:6-18]()

## Filter Transform

`filter` evaluates a configured condition for each event. A matching event is forwarded; a non-matching event is dropped. The transform accepts all input data types and declares an output with all data-type bits and cloned input schema definitions. [src/transforms/filter.rs:19-28](), [src/transforms/filter.rs:58-71]()

### Implementation details

`FilterConfig::build` builds the configured `AnyCondition` using the enrichment tables and metrics storage from `TransformContext`, then wraps a `Filter` in a function transform. `Filter::transform` calls `Condition::check`; it pushes the event to the output buffer on a match and emits a `FilterEventsDropped` count otherwise. [src/transforms/filter.rs:42-50](), [src/transforms/filter.rs:78-103]()

The config validates its condition against the same context dependencies. The transform enables concurrency. [src/transforms/filter.rs:52-56](), [src/transforms/filter.rs:73-75]()

### Filter data flow

```mermaid
graph LR
    Input["Event"] --> Check["Condition::check"]
    Check -->| "Match" | Output["OutputBuffer::push"]
    Check -->| "No match" | DropMetric["FilterEventsDropped"]
```

Sources: [src/transforms/filter.rs:78-103]()

## Route Transform

`route` evaluates each event against configured named conditions and can send the event to multiple named outputs. Each route condition is built using the transform context's enrichment tables and metrics storage. [src/transforms/route.rs:25-41](), [src/transforms/route.rs:81-96]()

### Implementation details

`Route` implements `SyncTransform`. Its `transform` method checks every condition against a clone of the event and pushes the event to each output whose condition matches. It counts failed checks; if all conditions fail and `reroute_unmatched` is enabled, it pushes the original event to the `_unmatched` output. [src/transforms/route.rs:17-23](), [src/transforms/route.rs:44-59]()

`reroute_unmatched` defaults to `true`. Route output names `_unmatched` and `_default` are reserved by the config documentation, and structural validation rejects `_unmatched` as a user route name. When enabled, the config declares an `_unmatched` output in addition to the named route outputs. [src/transforms/route.rs:61-96](), [src/transforms/route.rs:127-147](), [src/transforms/route.rs:168-194]()

### Route data flow

```mermaid
graph TD
    Event["Event"] --> Conditions["Route::conditions"]
    Conditions -->| "Each matching condition" | NamedOutputs["Named route outputs"]
    Conditions -->| "No matches and reroute_unmatched" | Unmatched["_unmatched"]
    Conditions -->| "No matches and reroute_unmatched disabled" | Discard["No output"]
```

Sources: [src/transforms/route.rs:17-23](), [src/transforms/route.rs:44-59](), [src/transforms/route.rs:168-194]()

## Log to Metric Transform

`log_to_metric` converts log events into metric events according to configured metric specifications. `LogToMetricConfig` includes an optional list of metric configurations and an optional `all_metrics` setting. [src/transforms/log_to_metric.rs:42-78]()

### Metric configuration

Each `MetricConfig` specifies a source field, optional metric name and namespace overrides, optional templated tags, and a metric type. Supported metric type variants are `Counter`, `Histogram`, `Gauge`, `Set`, and `Summary`. Counter configuration includes `increment_by_value` and `kind`; the default metric kind is incremental, and the default for `increment_by_value` is false. [src/transforms/log_to_metric.rs:80-90](), [src/transforms/log_to_metric.rs:92-120](), [src/transforms/log_to_metric.rs:122-156](), [src/transforms/log_to_metric.rs:164-170]()

The config's `all_metrics` documentation describes a mode that processes all incoming events and converts recognized metric-shaped objects to log events; in that mode, the `metrics` field is ignored. [src/transforms/log_to_metric.rs:50-77]()

### Configuration-to-event path

```mermaid
graph TD
    Config["MetricConfig"] --> Field["field"]
    Config --> Overrides["name / namespace / tags"]
    Config --> Type["MetricTypeConfig"]
    Type --> Counter["Counter"]
    Type --> Histogram["Histogram"]
    Type --> Gauge["Gauge"]
    Type --> Set["Set"]
    Type --> Summary["Summary"]
    Field --> Conversion["LogToMetric"]
    Overrides --> Conversion
    Type --> Conversion
    Conversion --> MetricEvent["Metric event"]
```

Sources: [src/transforms/log_to_metric.rs:80-156](), [src/transforms/log_to_metric.rs:172-176]()

## Metric to Log Transform

`metric_to_log` converts metric events to log events. Its configuration provides an optional `host_tag`, timezone override, log namespace override, and `metric_tag_values` encoding option. [src/transforms/metric_to_log.rs:30-69]()

### Implementation details

`MetricToLogConfig::build_transform` constructs `MetricToLog`, using the configured timezone or the global timezone, the effective log namespace from the context, and the configured metric-tag encoding mode. Its `TransformConfig` implementation builds a function transform, accepts metric input only, and declares log output with a schema definition for the generated metric representation. [src/transforms/metric_to_log.rs:71-81](), [src/transforms/metric_to_log.rs:95-126]()

The schema definition includes fields for metric `name`, optional `namespace`, optional `tags`, `kind`, and metric-value structures such as `counter`, `gauge`, `set`, and `distribution`. [src/transforms/metric_to_log.rs:128-183]()

The `metric_tag_values` option controls tag representation: `single` displays the last non-bare tag value, `full` exposes all values, and `auto` uses the underlying shape. [src/transforms/metric_to_log.rs:59-68]()

Sources: [src/transforms/metric_to_log.rs:30-69](), [src/transforms/metric_to_log.rs:71-81](), [src/transforms/metric_to_log.rs:95-126](), [src/transforms/metric_to_log.rs:128-183]()

## AWS EC2 Metadata Transform

`aws_ec2_metadata` enriches events with metadata obtained from the EC2 metadata service. Its configuration supports an endpoint override, a namespace path for added fields, a refresh interval, selected metadata fields and instance tags, a request timeout, proxy settings, and a `required` setting. [src/transforms/aws_ec2_metadata.rs:93-146]()

### Implementation details

The default metadata endpoint is `http://169.254.169.254`; the default refresh interval is 10 seconds and the default refresh timeout is 1 second. The default field allowlist contains instance, networking, placement, region, subnet, VPC, and role metadata fields. Tags default to an empty list, and `required` defaults to true. [src/transforms/aws_ec2_metadata.rs:75-88](), [src/transforms/aws_ec2_metadata.rs:148-173]()

The implementation defines paths for metadata requests, including `/latest/api/token`, metadata fields, and the dynamic instance identity document. `Ec2MetadataTransform` holds metadata in an `Arc<ArcSwap<Vec<(MetadataKey, Bytes)>>>`, allowing the stored metadata snapshot to be shared and replaced. The transform's metadata keys pair a log path with a metric tag name. [src/transforms/aws_ec2_metadata.rs:44-74](), [src/transforms/aws_ec2_metadata.rs:89-91](), [src/transforms/aws_ec2_metadata.rs:175-184]()

### Metadata refresh and event enrichment entities

```mermaid
graph LR
    Config["Ec2Metadata"] --> Endpoint["endpoint"]
    Endpoint --> HttpClient["HttpClient"]
    HttpClient --> MetadataPaths["API_TOKEN / metadata paths"]
    MetadataPaths --> Snapshot["ArcSwap metadata state"]
    Snapshot --> Ec2Transform["Ec2MetadataTransform"]
    Ec2Transform --> Event["Event enrichment"]
```

Sources: [src/transforms/aws_ec2_metadata.rs:32-42](), [src/transforms/aws_ec2_metadata.rs:44-91](), [src/transforms/aws_ec2_metadata.rs:93-146](), [src/transforms/aws_ec2_metadata.rs:175-184]()

## Lua Transform (v2)

Lua v2 runs user-provided Lua code through a runtime transform. Its configuration includes optional Lua source, module search directories, lifecycle hooks, timers, and a metric-tag representation mode. [src/transforms/lua/v2/mod.rs:6-18](), [src/transforms/lua/v2/mod.rs:73-112]()

### Lifecycle and configuration

The `hooks.init` hook is called when the first event arrives, before `hooks.process`; the process hook handles incoming events. The configuration also describes a shutdown hook and timers, which can be used for periodic work. Hooks can be specified as inline Lua or by function name, and the documented hook interface uses an `emit` function to produce events. [src/transforms/lua/v2/mod.rs:131-158]()

Lua modules are loaded from `search_dirs`; when not specified, the default directories are derived from configuration paths. Metric tags can be exposed in `single` mode or `full` mode. In `single`, multi-valued tags expose the last assigned value and null values are ignored; `full` exposes tag values as arrays of strings or nulls. [src/transforms/lua/v2/mod.rs:50-70](), [src/transforms/lua/v2/mod.rs:90-112](), [src/transforms/lua/v2/mod.rs:114-129]()

The implementation defines build and runtime error categories for source evaluation, hook setup and execution, timer handlers, and Lua garbage collection. [src/transforms/lua/v2/mod.rs:21-48]()

Sources: [src/transforms/lua/v2/mod.rs:21-48](), [src/transforms/lua/v2/mod.rs:50-70](), [src/transforms/lua/v2/mod.rs:73-129](), [src/transforms/lua/v2/mod.rs:131-158]()

## Other transform implementations in scope

The supplied file list identifies implementation files for `exclusive_route`, `aggregate`, `dedupe`, `reduce`, `sample`, `throttle`, `tag_cardinality_limit`, `delay`, and `window`. However, the contents of those files were not included, so this page cannot accurately describe their configuration, data flow, key functions, or runtime behavior based on the available evidence. The `reduce` module excerpt only shows feature-gated module declarations: `config` and `merge_strategy` are enabled under reduce config features, while `transform` is gated by `transforms-impl-reduce`. [src/transforms/reduce/mod.rs:1-8]()

Sources: [src/transforms/reduce/mod.rs:1-8]()

---

# Page: Sinks

# Sinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/prometheus_kubernetes_sd.feature.md](changelog.d/prometheus_kubernetes_sd.feature.md)
- [lib/vector-config-macros/src/configurable.rs](lib/vector-config-macros/src/configurable.rs)
- [lib/vector-config/src/configurable.rs](lib/vector-config/src/configurable.rs)
- [lib/vector-config/src/external/indexmap.rs](lib/vector-config/src/external/indexmap.rs)
- [lib/vector-config/src/lib.rs](lib/vector-config/src/lib.rs)
- [lib/vector-config/src/metadata.rs](lib/vector-config/src/metadata.rs)
- [lib/vector-config/src/stdlib.rs](lib/vector-config/src/stdlib.rs)
- [lib/vector-config/tests/integration/smoke.rs](lib/vector-config/tests/integration/smoke.rs)
- [src/sinks/util/buffer/compression.rs](src/sinks/util/buffer/compression.rs)
- [src/sinks/util/service.rs](src/sinks/util/service.rs)
- [src/sinks/util/service/concurrency.rs](src/sinks/util/service/concurrency.rs)
- [src/sources/prometheus/kubernetes_service_discovery.rs](src/sources/prometheus/kubernetes_service_discovery.rs)
- [src/sources/prometheus/mod.rs](src/sources/prometheus/mod.rs)

</details>



## Purpose and scope

Sinks are Vector’s output components: they route processed data to external destinations. This page gives a high-level map of sink categories and shared output concerns; it links to child pages for implementation and destination-specific details. The sink utility code includes shared request-service abstractions and compression configuration. [src/sinks/util/service.rs:17-43](), [src/sinks/util/buffer/compression.rs:18-44]()

Sources: [src/sinks/util/service.rs:17-43](), [src/sinks/util/buffer/compression.rs:18-44]()

## Sink categories

The sinks covered by this section fall into three broad groups: observability platforms, storage backends, and streaming or messaging destinations. These groups distinguish the kinds of output systems Vector targets; individual sinks may have destination-specific configuration and behavior. [src/sinks/util/service.rs:17-43]()

| Group | Examples | Details |
|---|---|---|
| Observability platforms | Datadog, New Relic, Honeycomb, AppSignal, Prometheus, Loki, Splunk HEC, Humio | See [Observability Platform Sinks](#6.2). |
| Storage | S3, Elasticsearch, ClickHouse, WebHDFS, Azure Blob, GCP Cloud Storage, PostgreSQL | See [Storage Sinks](#6.3). |
| Streaming and messaging | Kafka, AMQP, NATS, MQTT, Pulsar, Redis, HTTP, file, console | See [Streaming and Messaging Sinks](#6.4). |

These categories are a guide to the destination-focused child pages, not a description of every sink’s implementation. Shared request handling, batching, healthchecks, and retry patterns are covered separately in [Sink Architecture](#6.1). [src/sinks/util/service.rs:17-43]()

Sources: [src/sinks/util/service.rs:17-43]()

## Output path: concepts and code entities

The following diagram connects the general idea of sending output with shared service types named in the code. `TowerBatchedSink` and `TowerPartitionSink` compose the `Svc` request service with batching abstractions. [src/sinks/util/service.rs:22-43]()

**Diagram: Output concepts and shared service types**

```mermaid
flowchart LR
    Events["Processed events"] --> Batch["Batch"]
    Events --> Partition["Partition"]
    Batch --> TowerBatchedSink["TowerBatchedSink"]
    Partition --> TowerPartitionSink["TowerPartitionSink"]
    TowerBatchedSink --> Svc["Svc"]
    TowerPartitionSink --> Svc
    Svc --> Destination["Output destination"]
```

Sources: [src/sinks/util/service.rs:22-43]()

## Shared output concerns

Sink configurations can share request middleware and data preparation options. The `TowerRequestConfig` type exposes settings for concurrency, timeouts, rate limits, retries, and adaptive concurrency; `Svc` composes request handling with timeout, retry, adaptive-concurrency, and rate-limit layers. [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166]()

Compression is represented by `Compression`, with `None`, `Gzip`, `Zlib`, `Zstd`, and `Snappy` variants. The type also provides content-encoding and filename-extension mappings. [src/sinks/util/buffer/compression.rs:18-44](), [src/sinks/util/buffer/compression.rs:75-105]()

| Concern | Code entity | Role |
|---|---|---|
| Request middleware | `TowerRequestConfig`, `Svc` | Configure and compose outbound request behavior. [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166]() |
| Concurrency | `Concurrency` | Select no, adaptive, or fixed request concurrency. [src/sinks/util/service/concurrency.rs:17-36]() |
| Compression | `Compression` | Represent compression algorithms and related metadata. [src/sinks/util/buffer/compression.rs:18-44](), [src/sinks/util/buffer/compression.rs:75-105]() |

For details on shared sink patterns, see [Sink Architecture](#6.1). [src/sinks/util/service.rs:40-43](), [src/sinks/util/buffer/compression.rs:18-44]()

Sources: [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166](), [src/sinks/util/service/concurrency.rs:17-36](), [src/sinks/util/buffer/compression.rs:18-44](), [src/sinks/util/buffer/compression.rs:75-105]()

**Diagram: Request configuration mapped to service middleware**

```mermaid
flowchart LR
    RequestConfig["TowerRequestConfig"] --> Concurrency["Concurrency"]
    RequestConfig --> AdaptiveSettings["AdaptiveConcurrencySettings"]
    RequestConfig --> TowerRequestLayer["TowerRequestLayer"]
    TowerRequestLayer --> Timeout["Timeout"]
    TowerRequestLayer --> Retry["Retry"]
    TowerRequestLayer --> AdaptiveLimit["AdaptiveConcurrencyLimit"]
    TowerRequestLayer --> RateLimit["RateLimit"]
    Timeout --> Svc["Svc"]
    Retry --> Svc
    AdaptiveLimit --> Svc
    RateLimit --> Svc
```

Sources: [src/sinks/util/service.rs:5-14](), [src/sinks/util/service.rs:26-43](), [src/sinks/util/service.rs:57-87](), [src/sinks/util/service.rs:105-166]()

## Child pages

- For shared sink patterns—including configuration, healthchecks, batching, compression, encoding, request building, adaptive concurrency, and retries—see [Sink Architecture](#6.1). [src/sinks/util/service.rs:105-166](), [src/sinks/util/buffer/compression.rs:18-44]()
- For Datadog, New Relic, Honeycomb, Prometheus, and other observability destinations, see [Observability Platform Sinks](#6.2).
- For object storage, databases, and other storage destinations, see [Storage Sinks](#6.3).
- For brokers, streaming systems, and general-purpose output destinations, see [Streaming and Messaging Sinks](#6.4).

Sources: [src/sinks/util/service.rs:105-166](), [src/sinks/util/buffer/compression.rs:18-44]()

---

# Page: Sink Architecture

# Sink Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/prometheus_kubernetes_sd.feature.md](changelog.d/prometheus_kubernetes_sd.feature.md)
- [lib/vector-config-macros/src/configurable.rs](lib/vector-config-macros/src/configurable.rs)
- [lib/vector-config/src/configurable.rs](lib/vector-config/src/configurable.rs)
- [lib/vector-config/src/external/indexmap.rs](lib/vector-config/src/external/indexmap.rs)
- [lib/vector-config/src/lib.rs](lib/vector-config/src/lib.rs)
- [lib/vector-config/src/metadata.rs](lib/vector-config/src/metadata.rs)
- [lib/vector-config/src/stdlib.rs](lib/vector-config/src/stdlib.rs)
- [lib/vector-config/tests/integration/smoke.rs](lib/vector-config/tests/integration/smoke.rs)
- [src/sinks/gcp/pubsub.rs](src/sinks/gcp/pubsub.rs)
- [src/sinks/greptimedb/logs/config.rs](src/sinks/greptimedb/logs/config.rs)
- [src/sinks/greptimedb/logs/http_request_builder.rs](src/sinks/greptimedb/logs/http_request_builder.rs)
- [src/sinks/greptimedb/logs/integration_tests.rs](src/sinks/greptimedb/logs/integration_tests.rs)
- [src/sinks/greptimedb/logs/mod.rs](src/sinks/greptimedb/logs/mod.rs)
- [src/sinks/greptimedb/metrics/config.rs](src/sinks/greptimedb/metrics/config.rs)
- [src/sinks/greptimedb/metrics/integration_tests.rs](src/sinks/greptimedb/metrics/integration_tests.rs)
- [src/sinks/greptimedb/metrics/mod.rs](src/sinks/greptimedb/metrics/mod.rs)
- [src/sinks/greptimedb/metrics/request.rs](src/sinks/greptimedb/metrics/request.rs)
- [src/sinks/greptimedb/metrics/request_builder.rs](src/sinks/greptimedb/metrics/request_builder.rs)
- [src/sinks/greptimedb/metrics/service.rs](src/sinks/greptimedb/metrics/service.rs)
- [src/sinks/greptimedb/metrics/sink.rs](src/sinks/greptimedb/metrics/sink.rs)
- [src/sinks/greptimedb/mod.rs](src/sinks/greptimedb/mod.rs)
- [src/sinks/influxdb/logs.rs](src/sinks/influxdb/logs.rs)
- [src/sinks/influxdb/metrics.rs](src/sinks/influxdb/metrics.rs)
- [src/sinks/influxdb/mod.rs](src/sinks/influxdb/mod.rs)
- [src/sinks/mezmo.rs](src/sinks/mezmo.rs)
- [src/sinks/sematext/metrics.rs](src/sinks/sematext/metrics.rs)
- [src/sinks/statsd/request_builder.rs](src/sinks/statsd/request_builder.rs)
- [src/sinks/util/batch.rs](src/sinks/util/batch.rs)
- [src/sinks/util/buffer/compression.rs](src/sinks/util/buffer/compression.rs)
- [src/sinks/util/builder.rs](src/sinks/util/builder.rs)
- [src/sinks/util/http.rs](src/sinks/util/http.rs)
- [src/sinks/util/metadata.rs](src/sinks/util/metadata.rs)
- [src/sinks/util/request_builder.rs](src/sinks/util/request_builder.rs)
- [src/sinks/util/service.rs](src/sinks/util/service.rs)
- [src/sinks/util/service/concurrency.rs](src/sinks/util/service/concurrency.rs)
- [src/sinks/util/sink.rs](src/sinks/util/sink.rs)
- [src/sources/prometheus/kubernetes_service_discovery.rs](src/sources/prometheus/kubernetes_service_discovery.rs)
- [src/sources/prometheus/mod.rs](src/sources/prometheus/mod.rs)
- [website/cue/reference/components/sinks/influxdb_logs.cue](website/cue/reference/components/sinks/influxdb_logs.cue)
- [website/cue/reference/components/sinks/influxdb_metrics.cue](website/cue/reference/components/sinks/influxdb_metrics.cue)

</details>



## Purpose and Scope

This page describes the sink implementation patterns visible in the provided code: how sink configurations declare their input and acknowledgement behavior, how validation and construction are separated, and how batching, encoding, compression, request services, healthchecks, concurrency, and retries fit together. The examples are representative implementations; sink-specific details vary by destination. [src/sinks/util/sink.rs:1-32]()

Sources: [src/sinks/util/sink.rs:1-32]()

---

## Sink Component Lifecycle

**Diagram: Configuration and runtime lifecycle**

```mermaid
flowchart LR
    Config["SinkConfig"]
    Input["input()"]
    Ack["acknowledgements()"]
    Validate["ValidatedSink::validate()"]
    Build["ValidatedSink::build()"]
    Sink["VectorSink"]
    Health["Healthcheck"]
    Runtime["Sink runtime"]

    Config --> Input
    Config --> Ack
    Config --> Validate
    Validate --> Build
    Build --> Sink
    Build --> Health
    Sink --> Runtime
    Health --> Runtime
```

Sink configuration implementations declare the accepted event type through `SinkConfig::input()` and expose acknowledgement configuration through `SinkConfig::acknowledgements()`. For example, `InfluxDbConfig` accepts metrics, while `InfluxDbLogsConfig` declares log input with schema requirements; `PubsubConfig` derives input type from its encoding configuration. [src/sinks/influxdb/metrics.rs:134-144](), [src/sinks/influxdb/logs.rs:152-167](), [src/sinks/gcp/pubsub.rs:116-126]()

The `ValidatedSink` implementation separates configuration checking from runtime construction. `validate()` creates a validated representation containing prepared values such as batch settings and URIs; `build()` then creates the runtime sink and returns it alongside a `Healthcheck`. For example, Pub/Sub validates its URI, batch limits, and encoding before building its encoder, HTTP client, service, healthcheck, and sink. [src/sinks/gcp/pubsub.rs:128-203]()

Healthchecks are destination-specific futures created during build. Pub/Sub builds one using its client and topic URI; Sematext builds one that requests the `health` endpoint and accepts `200 OK` or `204 No Content`. [src/sinks/gcp/pubsub.rs:174-180](), [src/sinks/sematext/metrics.rs:110-125](), [src/sinks/sematext/metrics.rs:171-184]()

Sources: [src/sinks/influxdb/metrics.rs:134-144](), [src/sinks/influxdb/logs.rs:152-167](), [src/sinks/gcp/pubsub.rs:116-203](), [src/sinks/sematext/metrics.rs:110-125]()

---

## Core Traits and Types

### `SinkConfig` and `ValidatedSink`

Sink configuration implementations provide at least an input declaration and acknowledgement settings through `SinkConfig`. The shown implementations use `Input::metric()`, `Input::log()`, or an encoding-derived input type. [src/sinks/influxdb/metrics.rs:134-144](), [src/sinks/influxdb/logs.rs:152-167](), [src/sinks/gcp/pubsub.rs:116-126]()

`ValidatedSink` associates a validated type with a configuration through `type Validated`. Its `validate()` method checks and prepares configuration, and its asynchronous `build()` method returns `(VectorSink, Healthcheck)`. In the Pub/Sub implementation, validation limits the batch size to the service payload limit and checks the encoding before runtime construction. [src/sinks/gcp/pubsub.rs:128-158]()

| Entity | Role |
|---|---|
| `SinkConfig` | Declares accepted input and acknowledgement configuration in the shown implementations. [src/sinks/influxdb/metrics.rs:134-144]() |
| `ValidatedSink` | Validates configuration and constructs runtime sink and healthcheck values. [src/sinks/gcp/pubsub.rs:128-158]() |
| `VectorSink` | Runtime sink value returned by `build()` in the shown implementations. [src/sinks/gcp/pubsub.rs:196-203](), [src/sinks/sematext/metrics.rs:171-184]() |
| `Healthcheck` | Healthcheck value returned alongside a runtime sink; sink implementations define the endpoint and accepted responses. [src/sinks/gcp/pubsub.rs:154-158](), [src/sinks/sematext/metrics.rs:110-125]() |

### Sink utility patterns

The sink utility module documents three use cases: streaming, single-partition batching, and multiple-partition batching. `StreamSink` is the stream-oriented utility; `BatchSink` and `PartitionBatchSink` pair a `tower::Service` with a `Batch` to buffer and dispatch requests. [src/sinks/util/sink.rs:1-20]()

`BatchSink` wraps a service and batch, flushing according to batch size or linger timeout. `PartitionBatchSink` adds partition-specific batches and linger timeouts. The module marks these two types as deprecated for new sink implementations. [src/sinks/util/sink.rs:75-90](), [src/sinks/util/sink.rs:160-186]()

Sources: [src/sinks/influxdb/metrics.rs:134-144](), [src/sinks/gcp/pubsub.rs:128-158](), [src/sinks/util/sink.rs:1-20](), [src/sinks/util/sink.rs:75-90](), [src/sinks/util/sink.rs:160-186]()

---

## Sink Module Organization

**Diagram: Shared sink utilities and the request-service stack**

```mermaid
flowchart TB
    SinkUtil["src/sinks/util/sink.rs"]
    StreamSink["StreamSink"]
    BatchSink["BatchSink"]
    PartitionBatchSink["PartitionBatchSink"]
    ServiceUtil["src/sinks/util/service.rs"]
    RequestSettings["TowerRequestConfig"]
    TowerStack["Svc"]
    Concurrency["Concurrency"]
    Compression["src/sinks/util/buffer/compression.rs"]
    Http["src/sinks/util/http.rs"]

    SinkUtil --> StreamSink
    SinkUtil --> BatchSink
    SinkUtil --> PartitionBatchSink
    BatchSink --> TowerStack
    PartitionBatchSink --> TowerStack
    ServiceUtil --> RequestSettings
    ServiceUtil --> TowerStack
    RequestSettings --> Concurrency
    Http --> TowerStack
    Compression --> Http
```

`src/sinks/util/sink.rs` describes the stream and batching sink patterns, while `src/sinks/util/service.rs` defines request middleware configuration and service type aliases. Compression is represented separately in `src/sinks/util/buffer/compression.rs`; HTTP sink implementations can compose these shared facilities with destination-specific request construction. [src/sinks/util/sink.rs:1-20](), [src/sinks/util/service.rs:40-55](), [src/sinks/util/service.rs:105-166](), [src/sinks/util/buffer/compression.rs:18-44]()

Sources: [src/sinks/util/sink.rs:1-20](), [src/sinks/util/service.rs:40-55](), [src/sinks/util/service.rs:105-166](), [src/sinks/util/buffer/compression.rs:18-44]()

---

## Data Flow Architecture

**Diagram: Event data flow through sink construction and dispatch**

```mermaid
flowchart LR
    Events["Events"]
    Config["SinkConfig"]
    Input["input()"]
    Validate["validate()"]
    Batch["BatchConfig and batcher"]
    Encode["Encoding configuration"]
    BuildRequest["Request builder"]
    Service["tower::Service"]
    Middleware["Retry, timeout, concurrency, rate limit"]
    Destination["Destination service"]
    Healthcheck["Healthcheck future"]

    Config --> Input
    Config --> Validate
    Validate --> Batch
    Events --> Batch
    Batch --> Encode
    Encode --> BuildRequest
    BuildRequest --> Service
    Service --> Middleware
    Middleware --> Destination
    Config --> Healthcheck
```

This is a conceptual flow rather than a required sequence for every sink: sink implementations choose their own batching and encoding arrangement. For instance, Pub/Sub validates an encoding and batch configuration, builds an encoder, then wraps its `HttpService` with Tower request settings and HTTP response retry logic. [src/sinks/gcp/pubsub.rs:128-152](), [src/sinks/gcp/pubsub.rs:168-202]()

### 1. Batching Stage

Batch settings can impose maximum event count, maximum byte size, and a timeout. The sink utility’s `BatchSink` uses a `Batch` scheme and dispatches based on batch size or linger timeout. [src/sinks/util/sink.rs:75-82]()

The configured limits are sink-specific. Pub/Sub defaults to 1,000 events, 10,000,000 bytes, and a one-second timeout, and its validation additionally enforces the 10 MB payload limit. InfluxDB log batches default to a 1,000,000-byte maximum and one second; InfluxDB metric batches default to 20 events and one second. [src/sinks/gcp/pubsub.rs:39-49](), [src/sinks/gcp/pubsub.rs:138-143](), [src/sinks/influxdb/logs.rs:60-67](), [src/sinks/influxdb/metrics.rs:56-63]()

### 2. Encoding Stage

Encoding is configured per sink and may determine the accepted input type. Pub/Sub derives its `SinkConfig::input()` value from `self.encoding.config().input_type()`, validates the encoding, and builds a serializer-backed `Encoder` for its message encoder. [src/sinks/gcp/pubsub.rs:116-126](), [src/sinks/gcp/pubsub.rs:138-152](), [src/sinks/gcp/pubsub.rs:168-172]()

InfluxDB log configuration includes a `Transformer` encoding setting, and the metrics implementation uses metric-specific normalization and encoding utilities. These examples illustrate that encoding may include sink-specific transformation and serialization rather than a single universal serializer path. [src/sinks/influxdb/logs.rs:93-100](), [src/sinks/influxdb/metrics.rs:39-50]()

### 3. Compression Stage

The shared `Compression` enum supports `None`, `Gzip`, `Zlib`, `Zstd`, and `Snappy`; gzip, zlib, and zstd carry compression levels. `is_compressed()` distinguishes `None` from the compression variants. [src/sinks/util/buffer/compression.rs:18-58]()

`content_encoding()` maps these variants to protocol names (`gzip`, `deflate`, `zstd`, or `snappy`) and returns no value for `None`. `accept_encoding()` provides the corresponding accepted-encoding name, and `extension()` maps variants to file extensions. These methods expose metadata for callers; the shown code does not establish that every sink applies compression. [src/sinks/util/buffer/compression.rs:75-105]()

### 4. Request Building

Request construction is sink-specific. The shared service module defines middleware around outbound requests, while HTTP sinks use request-builder and HTTP-service utilities. In the Pub/Sub example, the request builder is initialized with a `:publish` URI and authentication, then supplied to `HttpService`. [src/sinks/util/service.rs:57-87](), [src/sinks/gcp/pubsub.rs:182-194]()

HTTP retry policy can be chosen per sink. Pub/Sub configures `http_response_retry_logic(RetryStrategy::default())` when constructing its Tower service. The shared HTTP retry strategy supports `None`, `Default`, `All`, and `Custom` status-code policies; the default retries 429, 408, and server-error responses, but not `501 Not Implemented`. [src/sinks/gcp/pubsub.rs:188-194](), [src/sinks/util/http.rs:123-144](), [src/sinks/util/http.rs:158-205]()

### 5. Tower Service Stage

The shared `Svc<S, L>` alias composes a `RateLimit` around an `AdaptiveConcurrencyLimit`, a `Retry<FibonacciRetryPolicy<L>>`, and a `Timeout<S>`. `TowerRequestConfig` exposes concurrency, timeout, rate-limit, retry-attempt, retry-backoff, jitter, and adaptive-concurrency settings. [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:105-166]()

`ServiceBuilderExt::settings()` adds a `TowerRequestLayer` from request settings and retry logic. This provides a common way for sink implementations to apply outbound request behavior around a service. [src/sinks/util/service.rs:57-87]()

Sources: [src/sinks/util/sink.rs:75-82](), [src/sinks/gcp/pubsub.rs:39-49](), [src/sinks/gcp/pubsub.rs:128-202](), [src/sinks/influxdb/logs.rs:60-67](), [src/sinks/influxdb/metrics.rs:56-63](), [src/sinks/util/buffer/compression.rs:18-105](), [src/sinks/util/service.rs:40-87](), [src/sinks/util/service.rs:105-166](), [src/sinks/util/http.rs:123-205]()

---

## Adaptive Concurrency (ARC)

`Concurrency` supports three modes: `None` maps to one outstanding request, `Adaptive` delegates concurrency management to the adaptive request concurrency feature, and `Fixed(usize)` supplies a fixed limit. Configuration accepts the strings `"none"` and `"adaptive"` or a positive integer for a fixed limit. [src/sinks/util/service/concurrency.rs:17-36](), [src/sinks/util/service/concurrency.rs:51-59](), [src/sinks/util/service/concurrency.rs:62-119]()

`TowerRequestConfig` defaults concurrency to `Adaptive` and includes `AdaptiveConcurrencySettings`. The `Svc` alias places `AdaptiveConcurrencyLimit` inside the outer `RateLimit` layer and around the retry/timeout service composition. [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:90-103](), [src/sinks/util/service.rs:158-166]()

| Setting or entity | Meaning |
|---|---|
| `Concurrency::None` | Fixed concurrency of one. [src/sinks/util/service/concurrency.rs:21-26]() |
| `Concurrency::Adaptive` | Adaptive request concurrency mode; this is the default variant. [src/sinks/util/service/concurrency.rs:28-32]() |
| `Concurrency::Fixed(usize)` | Explicit fixed concurrency limit. [src/sinks/util/service/concurrency.rs:34-35]() |
| `TowerRequestConfig::adaptive_concurrency` | Holds adaptive concurrency settings for outbound requests. [src/sinks/util/service.rs:158-166]() |

Sources: [src/sinks/util/service/concurrency.rs:17-119](), [src/sinks/util/service.rs:40-43](), [src/sinks/util/service.rs:90-103](), [src/sinks/util/service.rs:158-166]()

---

## Retry Logic

`TowerRequestConfig` includes the maximum retry count, maximum retry duration, initial retry backoff, and jitter mode. The documented backoff policy follows the Fibonacci sequence; after the first retry fails, later backoffs use that sequence. [src/sinks/util/service.rs:105-109](), [src/sinks/util/service.rs:139-159]()

For HTTP response status codes, `RetryStrategy::retry_action()` returns success for successful status codes. `None` declines retries; `Default` retries 429 and 408, declines 501, retries other server errors, and declines other statuses; `All` retries non-success responses; `Custom` retries only configured status codes. [src/sinks/util/http.rs:158-205]()

Sink implementations select and compose retry logic with their services. Pub/Sub applies default HTTP response retry logic through `ServiceBuilder::settings()`. [src/sinks/gcp/pubsub.rs:188-194]()

Sources: [src/sinks/util/service.rs:105-109](), [src/sinks/util/service.rs:139-159](), [src/sinks/util/http.rs:158-205](), [src/sinks/gcp/pubsub.rs:188-194]()

---

## Internal Events and Metrics

The sink utility module imports and uses internal event facilities for events such as `EventsSent`, `CallError`, and byte-size accounting. Sink implementations also emit destination- or encoding-specific errors; for example, InfluxDB log configuration imports `InfluxdbEncodingError`, `LargeEventDroppedError`, and `SinkRequestBuildError`. [src/sinks/util/sink.rs:42-53](), [src/sinks/influxdb/logs.rs:33-40]()

The HTTP utility imports `EndpointBytesSent` and `SinkRequestBuildError`, and the sink utility’s service module imports `OpenGauge`. The provided excerpts establish these event types are used by sink infrastructure, but do not show their emission sites or metric semantics in full. [src/sinks/util/http.rs:36-40](), [src/sinks/util/service.rs:22-32]()

Sources: [src/sinks/util/sink.rs:42-53](), [src/sinks/influxdb/logs.rs:33-40](), [src/sinks/util/http.rs:36-40](), [src/sinks/util/service.rs:22-32]()

---

## Implementation Example: HTTP Sink Pattern

Pub/Sub demonstrates how a sink can connect configuration, validation, request construction, and Tower service middleware.

**Diagram: `PubsubConfig` to `HttpService`**

```mermaid
flowchart LR
    Events["Pub/Sub events"]
    Config["PubsubConfig"]
    Validate["ValidatedSink::validate()"]
    Validated["ValidatedPubsub"]
    Encoder["PubsubMessageEncoder"]
    RequestBuilder["PubsubServiceRequestBuilder"]
    HttpService["HttpService"]
    Settings["ServiceBuilder::settings()"]
    Sink["PubsubSink"]
    VectorSink["VectorSink"]
    Healthcheck["healthcheck()"]

    Config --> Validate
    Validate --> Validated
    Events --> Encoder
    Validated --> Encoder
    Validated --> RequestBuilder
    RequestBuilder --> HttpService
    HttpService --> Settings
    Settings --> Sink
    Sink --> VectorSink
    Config --> Healthcheck
```

1. **Validation:** `PubsubConfig::validate()` constructs the topic URI, validates batch settings against the 10 MB maximum, validates encoding, and retains batch settings and a transformer in `ValidatedPubsub`. [src/sinks/gcp/pubsub.rs:128-152]()
2. **Encoding:** `build()` creates a serializer and `PubsubMessageEncoder`, combining the transformer with an `Encoder`. [src/sinks/gcp/pubsub.rs:165-172]()
3. **Request and service:** The sink creates an authenticated `PubsubServiceRequestBuilder` for the `:publish` endpoint, constructs `HttpService`, and wraps it with request settings and default HTTP retry logic. [src/sinks/gcp/pubsub.rs:182-194]()
4. **Runtime values:** `build()` returns a `VectorSink` and healthcheck future. [src/sinks/gcp/pubsub.rs:196-203]()

Sources: [src/sinks/gcp/pubsub.rs:128-203](), [src/sinks/util/service.rs:57-87]()

---

## `tower::Service` Sink Pattern

A service-based sink adapts the asynchronous `futures::Sink` interface to outbound requests. The sink utility documentation states that service-based batching sinks spawn service requests independently and use a oneshot channel to report completion back to the sink. It also requires polling from a valid Tokio executor context. [src/sinks/util/sink.rs:22-32]()

`BatchSink` implements `Sink<EncodedEvent<...>>`: `start_send()` places incoming encoded events into its partition buffer, while readiness, flush, and close delegate to its inner sink. Its constructor maps the single partition’s inner buffer to the service request and creates a `PartitionBatchSink`. [src/sinks/util/sink.rs:102-117](), [src/sinks/util/sink.rs:131-158]()

For newer sink code, the module describes `StreamSink` as the streaming option and the batch wrappers as utilities for service-backed buffering and dispatch. The module explicitly marks `BatchSink` and `PartitionBatchSink` as deprecated for new sinks, so the exact utility chosen depends on the sink implementation. [src/sinks/util/sink.rs:7-20](), [src/sinks/util/sink.rs:75-90](), [src/sinks/util/sink.rs:160-186]()

**Diagram: Event-to-service dispatch**

```mermaid
sequenceDiagram
    participant Runtime as "Sink runtime"
    participant BatchSink as "BatchSink"
    participant Batch as "Batch and buffer"
    participant Service as "tower::Service"
    participant Future as "Service request future"

    Runtime->>BatchSink: "start_send(EncodedEvent)"
    BatchSink->>Batch: "buffer event"
    Batch-->>BatchSink: "batch ready or linger timeout"
    BatchSink->>Service: "dispatch request"
    Service->>Future: "execute asynchronously"
    Future-->>BatchSink: "completion via oneshot"
    BatchSink-->>Runtime: "flush or close completion"
```

The diagram summarizes the documented `BatchSink` contract: events are buffered and dispatched through a service, and service requests can be driven independently with completion tied back to the sink through a oneshot channel. [src/sinks/util/sink.rs:22-32](), [src/sinks/util/sink.rs:75-82](), [src/sinks/util/sink.rs:102-117]()

Sources: [src/sinks/util/sink.rs:22-32](), [src/sinks/util/sink.rs:75-90](), [src/sinks/util/sink.rs:102-158]()

---

# Page: Observability Platform Sinks

# Observability Platform Sinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-common/src/config.rs](lib/vector-common/src/config.rs)
- [lib/vector-common/src/finalization.rs](lib/vector-common/src/finalization.rs)
- [lib/vector-core/src/event/discriminant.rs](lib/vector-core/src/event/discriminant.rs)
- [src/internal_events/loki.rs](src/internal_events/loki.rs)
- [src/sinks/datadog/events/config.rs](src/sinks/datadog/events/config.rs)
- [src/sinks/datadog/events/mod.rs](src/sinks/datadog/events/mod.rs)
- [src/sinks/datadog/events/request_builder.rs](src/sinks/datadog/events/request_builder.rs)
- [src/sinks/datadog/events/service.rs](src/sinks/datadog/events/service.rs)
- [src/sinks/datadog/logs/config.rs](src/sinks/datadog/logs/config.rs)
- [src/sinks/datadog/logs/mod.rs](src/sinks/datadog/logs/mod.rs)
- [src/sinks/datadog/logs/service.rs](src/sinks/datadog/logs/service.rs)
- [src/sinks/datadog/logs/sink.rs](src/sinks/datadog/logs/sink.rs)
- [src/sinks/datadog/logs/tests.rs](src/sinks/datadog/logs/tests.rs)
- [src/sinks/datadog/metrics/config.rs](src/sinks/datadog/metrics/config.rs)
- [src/sinks/datadog/metrics/encoder.rs](src/sinks/datadog/metrics/encoder.rs)
- [src/sinks/datadog/metrics/encoder_v3.rs](src/sinks/datadog/metrics/encoder_v3.rs)
- [src/sinks/datadog/metrics/integration_tests.rs](src/sinks/datadog/metrics/integration_tests.rs)
- [src/sinks/datadog/metrics/mod.rs](src/sinks/datadog/metrics/mod.rs)
- [src/sinks/datadog/metrics/request_builder.rs](src/sinks/datadog/metrics/request_builder.rs)
- [src/sinks/datadog/metrics/service.rs](src/sinks/datadog/metrics/service.rs)
- [src/sinks/datadog/metrics/sink.rs](src/sinks/datadog/metrics/sink.rs)
- [src/sinks/datadog/metrics/tests.rs](src/sinks/datadog/metrics/tests.rs)
- [src/sinks/datadog/mod.rs](src/sinks/datadog/mod.rs)
- [src/sinks/datadog/test_utils.rs](src/sinks/datadog/test_utils.rs)
- [src/sinks/datadog/traces/apm_stats/aggregation.rs](src/sinks/datadog/traces/apm_stats/aggregation.rs)
- [src/sinks/datadog/traces/apm_stats/bucket.rs](src/sinks/datadog/traces/apm_stats/bucket.rs)
- [src/sinks/datadog/traces/apm_stats/flusher.rs](src/sinks/datadog/traces/apm_stats/flusher.rs)
- [src/sinks/datadog/traces/apm_stats/integration_tests.rs](src/sinks/datadog/traces/apm_stats/integration_tests.rs)
- [src/sinks/datadog/traces/apm_stats/mod.rs](src/sinks/datadog/traces/apm_stats/mod.rs)
- [src/sinks/datadog/traces/apm_stats/weight.rs](src/sinks/datadog/traces/apm_stats/weight.rs)
- [src/sinks/datadog/traces/config.rs](src/sinks/datadog/traces/config.rs)
- [src/sinks/datadog/traces/integration_tests.rs](src/sinks/datadog/traces/integration_tests.rs)
- [src/sinks/datadog/traces/mod.rs](src/sinks/datadog/traces/mod.rs)
- [src/sinks/datadog/traces/request_builder.rs](src/sinks/datadog/traces/request_builder.rs)
- [src/sinks/datadog/traces/service.rs](src/sinks/datadog/traces/service.rs)
- [src/sinks/datadog/traces/sink.rs](src/sinks/datadog/traces/sink.rs)
- [src/sinks/datadog/traces/tests.rs](src/sinks/datadog/traces/tests.rs)
- [src/sinks/loki/config.rs](src/sinks/loki/config.rs)
- [src/sinks/loki/event.rs](src/sinks/loki/event.rs)
- [src/sinks/loki/healthcheck.rs](src/sinks/loki/healthcheck.rs)
- [src/sinks/loki/integration_tests.rs](src/sinks/loki/integration_tests.rs)
- [src/sinks/loki/mod.rs](src/sinks/loki/mod.rs)
- [src/sinks/loki/service.rs](src/sinks/loki/service.rs)
- [src/sinks/loki/sink.rs](src/sinks/loki/sink.rs)
- [src/sinks/loki/tests.rs](src/sinks/loki/tests.rs)
- [src/sinks/new_relic/config.rs](src/sinks/new_relic/config.rs)
- [src/sinks/new_relic/encoding.rs](src/sinks/new_relic/encoding.rs)
- [src/sinks/new_relic/healthcheck.rs](src/sinks/new_relic/healthcheck.rs)
- [src/sinks/new_relic/mod.rs](src/sinks/new_relic/mod.rs)
- [src/sinks/new_relic/model.rs](src/sinks/new_relic/model.rs)
- [src/sinks/new_relic/service.rs](src/sinks/new_relic/service.rs)
- [src/sinks/new_relic/sink.rs](src/sinks/new_relic/sink.rs)
- [src/sinks/new_relic/tests.rs](src/sinks/new_relic/tests.rs)
- [src/sinks/prometheus/exporter.rs](src/sinks/prometheus/exporter.rs)
- [src/sinks/prometheus/remote_write/config.rs](src/sinks/prometheus/remote_write/config.rs)
- [src/sinks/prometheus/remote_write/service.rs](src/sinks/prometheus/remote_write/service.rs)
- [src/sinks/prometheus/remote_write/tests.rs](src/sinks/prometheus/remote_write/tests.rs)
- [src/sinks/util/auth.rs](src/sinks/util/auth.rs)
- [src/sinks/util/uri.rs](src/sinks/util/uri.rs)
- [src/topology/test/end_to_end.rs](src/topology/test/end_to_end.rs)
- [tests/e2e/datadog-metrics/README.md](tests/e2e/datadog-metrics/README.md)
- [tests/e2e/datadog-metrics/config/compose.yaml](tests/e2e/datadog-metrics/config/compose.yaml)
- [tests/e2e/datadog-metrics/config/test.yaml](tests/e2e/datadog-metrics/config/test.yaml)
- [tests/e2e/datadog-metrics/data/agent.yaml](tests/e2e/datadog-metrics/data/agent.yaml)
- [tests/e2e/datadog/metrics/mod.rs](tests/e2e/datadog/metrics/mod.rs)
- [tests/e2e/datadog/metrics/series.rs](tests/e2e/datadog/metrics/series.rs)
- [tests/e2e/datadog/metrics/sketches.rs](tests/e2e/datadog/metrics/sketches.rs)
- [tests/e2e/datadog/mod.rs](tests/e2e/datadog/mod.rs)
- [website/cue/reference/components/sinks/loki.cue](website/cue/reference/components/sinks/loki.cue)
- [website/cue/reference/components/sinks/prometheus_exporter.cue](website/cue/reference/components/sinks/prometheus_exporter.cue)
- [website/cue/reference/components/sinks/prometheus_remote_write.cue](website/cue/reference/components/sinks/prometheus_remote_write.cue)
- [website/cue/reference/components/sources/amqp.cue](website/cue/reference/components/sources/amqp.cue)
- [website/cue/reference/components/sources/demo_logs.cue](website/cue/reference/components/sources/demo_logs.cue)
- [website/cue/reference/components/sources/docker_logs.cue](website/cue/reference/components/sources/docker_logs.cue)
- [website/cue/reference/components/sources/file_descriptor.cue](website/cue/reference/components/sources/file_descriptor.cue)
- [website/cue/reference/components/sources/heroku_logs.cue](website/cue/reference/components/sources/heroku_logs.cue)
- [website/cue/reference/components/sources/http_server.cue](website/cue/reference/components/sources/http_server.cue)
- [website/cue/reference/components/sources/mqtt.cue](website/cue/reference/components/sources/mqtt.cue)
- [website/cue/reference/components/sources/prometheus_remote_write.cue](website/cue/reference/components/sources/prometheus_remote_write.cue)
- [website/cue/reference/components/sources/prometheus_scrape.cue](website/cue/reference/components/sources/prometheus_scrape.cue)
- [website/cue/reference/components/sources/splunk_hec.cue](website/cue/reference/components/sources/splunk_hec.cue)
- [website/cue/reference/services/splunk_client.cue](website/cue/reference/services/splunk_client.cue)

</details>



This page covers Vector sink implementations for observability platforms: their supported data types, configuration, and code paths. The supplied source excerpts provide implementation details for Datadog logs and metrics, Loki, and the Prometheus exporter; other requested platforms are covered only where the supplied files identify them. [src/sinks/datadog/mod.rs:20-34]()

Sources: `src/sinks/datadog/mod.rs`

## Overview

Observability platform sinks deliver telemetry from Vector to external systems, or expose metrics for a monitoring system to scrape. Datadog’s modules include logs, metrics, events, and traces; Loki accepts logs; and the Prometheus exporter exposes metric events over HTTP. [src/sinks/datadog/mod.rs:20-34]()[src/sinks/loki/config.rs:29-45]()[src/sinks/prometheus/exporter.rs:60-85]()

### Major Observability Platforms

The table summarizes the platforms and component names visible in the supplied files. A component name in the table does not imply implementation details beyond those supported by the excerpts. [src/sinks/datadog/mod.rs:20-34]()[src/sinks/loki/config.rs:29-45]()[src/sinks/prometheus/exporter.rs:60-85]()

| Platform | Data types / mode established by supplied files | Component names |
|---|---|---|
| Prometheus | Metric events exposed at an HTTP scrape endpoint | `prometheus_exporter` |
| Loki | Log events delivered to Loki | `loki` |
| Datadog | Logs, metrics, events, and traces modules | `datadog_logs`, `datadog_metrics`, `datadog_events`, `datadog_traces` |
| New Relic | Sink implementation files are listed, but their contents are not supplied | `new_relic` |
| Honeycomb | No implementation file or details supplied | — |
| AppSignal | No implementation file or details supplied | — |
| Splunk HEC | No implementation file or details supplied | — |
| Humio | No implementation file or details supplied | — |

Sources: `src/sinks/datadog/mod.rs:20-34`, `src/sinks/loki/config.rs:29-45`, `src/sinks/prometheus/exporter.rs:60-85`

### Data Flow Architecture

This diagram maps the supplied implementation entities to their observable roles. The Datadog logs and Loki paths build outbound requests; `prometheus_exporter` exposes a scrape endpoint rather than pushing metrics to a remote service. [src/sinks/datadog/logs/config.rs:139-168]()[src/sinks/datadog/logs/service.rs:156-213]()[src/sinks/loki/config.rs:25-45]()[src/sinks/prometheus/exporter.rs:60-85]()

**Diagram: Sink entities and external data flow**

```mermaid
flowchart LR
    Events["Vector events"] --> DatadogLogsConfig["DatadogLogsConfig"]
    DatadogLogsConfig --> LogSinkBuilder["LogSinkBuilder"]
    LogSinkBuilder --> LogApiRequest["LogApiRequest"]
    LogApiRequest --> LogApiService["LogApiService"]
    LogApiService --> Datadog["Datadog Logs API"]

    Events --> LokiConfig["LokiConfig"]
    LokiConfig --> LokiRequestBuilder["LokiRequestBuilder"]
    LokiRequestBuilder --> LokiRequest["LokiRequest"]
    LokiRequest --> LokiService["LokiService"]
    LokiService --> Loki["Loki push API"]

    Metrics["Metric events"] --> PrometheusExporterConfig["PrometheusExporterConfig"]
    PrometheusExporterConfig --> MetricsEndpoint["/metrics endpoint"]
    Prometheus["Prometheus scraper"] --> MetricsEndpoint
```

Sources: `src/sinks/datadog/logs/config.rs:139-168`, `src/sinks/datadog/logs/sink.rs:25-48`, `src/sinks/datadog/logs/service.rs:43-67`, `src/sinks/datadog/logs/service.rs:90-100`, `src/sinks/datadog/logs/service.rs:156-213`, `src/sinks/loki/config.rs:25-45`, `src/sinks/loki/sink.rs:103-165`, `src/sinks/prometheus/exporter.rs:60-85`

## Prometheus Sinks

The supplied implementation excerpt documents `prometheus_exporter`. The repository also lists a `prometheus_remote_write` component reference, but its implementation and configuration are not included in the supplied contents. [src/sinks/prometheus/exporter.rs:60-85]()

Sources: `src/sinks/prometheus/exporter.rs:60-85`

### `prometheus_exporter` Sink

`PrometheusExporterConfig` configures an endpoint that exposes metric events for Prometheus-compatible scraping. Its address defaults to `0.0.0.0:9598`; the documented endpoint path is `/metrics`. Configuration also includes optional authentication and TLS, histogram buckets and summary quantiles, distribution rendering behavior, a metric flush/expiration interval, timestamp suppression, and acknowledgement settings. [src/sinks/prometheus/exporter.rs:60-85]()[src/sinks/prometheus/exporter.rs:91-143]()[src/sinks/prometheus/exporter.rs:163-177]()

The flush interval controls metric expiration: metrics not seen since the previous flush are removed. A value of zero disables expiration, which can allow memory use to grow with unbounded series cardinality. [src/sinks/prometheus/exporter.rs:115-128]()

Sources: `src/sinks/prometheus/exporter.rs:60-85`, `src/sinks/prometheus/exporter.rs:91-143`, `src/sinks/prometheus/exporter.rs:163-177`

### `prometheus_remote_write` Sink

The supplied files list `website/cue/reference/components/sinks/prometheus_remote_write.cue`, but do not include its contents or the corresponding sink implementation. Therefore this page does not describe its encoding, compression, batching, or request behavior. [website/cue/reference/components/sinks/prometheus_remote_write.cue]()

Sources: `website/cue/reference/components/sinks/prometheus_remote_write.cue`

## Loki Sink

The `loki` sink is configured for log events and sends data to a Loki push endpoint. Its default path is `/loki/api/v1/push`; configuration includes endpoint, encoding, tenant ID, labels, structured metadata, compression, batching, authentication, TLS, and out-of-order handling. [src/sinks/loki/config.rs:25-45]()[src/sinks/loki/config.rs:46-128]()

Sources: `src/sinks/loki/config.rs:25-45`, `src/sinks/loki/config.rs:46-128`

### Architecture

`LokiRequestBuilder` implements the request-building interface for batches of `(PartitionKey, Vec<LokiRecord>)`. It separates tenant ID and event finalizers into request metadata, and builds a `LokiRequest` containing the compressed payload and request metadata. `KeyPartitioner` renders the tenant ID template for an event; a confinement violation is treated as an error that causes the caller to drop the event. [src/sinks/loki/sink.rs:44-89]()[src/sinks/loki/sink.rs:103-165]()

**Diagram: Loki configuration-to-request path**

```mermaid
flowchart TD
    LokiConfig["LokiConfig"] --> ValidatedLokiSink["ValidatedLokiSink"]
    Event["Event"] --> KeyPartitioner["KeyPartitioner"]
    KeyPartitioner --> TenantID["tenant_id"]
    Event --> EventEncoder["EventEncoder"]
    EventEncoder --> LokiRecord["LokiRecord"]
    LokiRecord --> RecordPartitioner["RecordPartitioner"]
    RecordPartitioner --> LokiRequestBuilder["LokiRequestBuilder"]
    TenantID --> LokiRequestBuilder
    LokiRequestBuilder --> LokiRequest["LokiRequest"]
    LokiRequest --> LokiService["LokiService"]
```

Sources: `src/sinks/loki/config.rs:5-19`, `src/sinks/loki/config.rs:29-45`, `src/sinks/loki/sink.rs:44-89`, `src/sinks/loki/sink.rs:91-101`, `src/sinks/loki/sink.rs:103-165`, `src/sinks/loki/sink.rs:168-178`

### Multi-Tenancy and Partitioning

The optional `tenant_id` configuration is a template. `KeyPartitioner` renders that template for each event; the resulting tenant ID is retained with request metadata when `LokiRequestBuilder` constructs the request. [src/sinks/loki/config.rs:46-55]()[src/sinks/loki/sink.rs:44-77]()[src/sinks/loki/sink.rs:137-165]()

Labels and structured metadata use template maps. The sink confines label-style template keys using `confine_template_keys`, and the configuration can remove fields from the event after their values are used as labels or structured metadata. [src/sinks/loki/config.rs:57-93]()[src/sinks/loki/sink.rs:28-42]()

The sink configuration defines `OutOfOrderAction`; the supplied configuration documentation describes the choices as relevant when Loki rejects out-of-order events. The supplied CUE component reference also states that events are sorted by timestamp and that missing timestamps are supplied monotonically. [src/sinks/loki/config.rs:167-180]()[website/cue/reference/components/sinks/loki.cue:94-103]()

Sources: `src/sinks/loki/config.rs:46-93`, `src/sinks/loki/config.rs:167-180`, `src/sinks/loki/sink.rs:28-77`, `src/sinks/loki/sink.rs:137-165`, `website/cue/reference/components/sinks/loki.cue:94-103`

## Datadog Sinks

Datadog sink modules are conditionally compiled for events, logs, metrics, and traces. Shared configuration in `LocalDatadogCommonConfig` handles endpoint, site, API key, TLS, and acknowledgements; `with_globals` combines local settings with global Datadog settings and errors if no API key is available. [src/sinks/datadog/mod.rs:20-34]()[src/sinks/datadog/mod.rs:36-90]()[src/sinks/datadog/mod.rs:92-127]()

**Diagram: Datadog names mapped to module and shared configuration entities**

```mermaid
flowchart LR
    Datadog["Datadog"] --> LocalDatadogCommonConfig["LocalDatadogCommonConfig"]
    LocalDatadogCommonConfig --> DatadogCommonConfig["DatadogCommonConfig"]
    DatadogCommonConfig --> BuildHealthcheck["build_healthcheck"]

    Datadog["Datadog"] --> Logs["logs"]
    Datadog["Datadog"] --> Metrics["metrics"]
    Datadog["Datadog"] --> Events["events"]
    Datadog["Datadog"] --> Traces["traces"]

    Logs --> DatadogLogsConfig["DatadogLogsConfig"]
    Logs --> LogSinkBuilder["LogSinkBuilder"]
    Logs --> LogApiService["LogApiService"]

    Metrics --> DatadogMetricsConfig["DatadogMetricsConfig"]
    Metrics --> DatadogMetricsEncoder["DatadogMetricsEncoder"]
```

Sources: `src/sinks/datadog/mod.rs:20-34`, `src/sinks/datadog/mod.rs:36-90`, `src/sinks/datadog/mod.rs:92-127`, `src/sinks/datadog/logs/config.rs:62-80`, `src/sinks/datadog/logs/sink.rs:25-48`, `src/sinks/datadog/logs/service.rs:90-100`, `src/sinks/datadog/metrics/config.rs:134-162`, `src/sinks/datadog/metrics/encoder.rs:152-178`

### `datadog_logs` Sink

`DatadogLogsConfig` defines the logs sink’s shared Datadog settings, compression, encoding, batch and request configuration, optional agent-format normalization, payload limit, and oversized-log truncation. The default uncompressed payload limit is 5,000,000 bytes. Its batch settings cap batches at 1,000 events, use a five-second timeout, and derive the byte target from the payload limit. [src/sinks/datadog/logs/config.rs:27-48]()[src/sinks/datadog/logs/config.rs:62-108]()

`DatadogLogsConfig::logs_endpoint` appends `/api/v2/logs` to the configured endpoint or the site-derived logs intake base. `build_processor` constructs the processing path with a client, Datadog origin, and batch settings. [src/sinks/datadog/logs/config.rs:139-168]()

`EventPartitioner` groups events by their event metadata API key. `LogSinkBuilder` configures a `LogSink` with the transformer, service, batching, compression, protocol, agent-conformance behavior, payload limit, and truncation option. [src/sinks/datadog/logs/sink.rs:25-48]()[src/sinks/datadog/logs/sink.rs:50-98]()

When normalizing a log event, `normalize_event` converts a non-object value into a message field, relocates recognized Datadog reserved semantic attributes, converts array-valued `ddtags` to a comma-delimited string, and converts a timestamp value to milliseconds. [src/sinks/datadog/logs/sink.rs:126-173]()

Sources: `src/sinks/datadog/logs/config.rs:27-48`, `src/sinks/datadog/logs/config.rs:62-108`, `src/sinks/datadog/logs/config.rs:139-168`, `src/sinks/datadog/logs/sink.rs:25-48`, `src/sinks/datadog/logs/sink.rs:50-98`, `src/sinks/datadog/logs/sink.rs:126-173`

### Datadog Logs Request Service

`LogApiService` implements `tower::Service<LogApiRequest>`. Its `call` method builds an HTTP POST with JSON content type, API-key and optional content-encoding headers, applies user headers and then Datadog origin headers, and sends the request through `HttpClient`. A successful send produces a response marked `EventStatus::Delivered`; `LogApiRetry` delegates retry classification to `DatadogApiError::is_retriable`. [src/sinks/datadog/logs/service.rs:30-41]()[src/sinks/datadog/logs/service.rs:90-137]()[src/sinks/datadog/logs/service.rs:156-213]()

**Diagram: Datadog logs request path**

```mermaid
flowchart LR
    Event["Event"] --> EventPartitioner["EventPartitioner"]
    EventPartitioner --> LogSink["LogSink"]
    LogSink --> LogApiRequest["LogApiRequest"]
    LogApiRequest --> LogApiService["LogApiService"]
    LogApiService --> HttpClient["HttpClient"]
    HttpClient --> DatadogLogsAPI["/api/v2/logs"]
    LogApiRetry["LogApiRetry"] --> DatadogApiError["DatadogApiError"]
```

Sources: `src/sinks/datadog/logs/sink.rs:25-35`, `src/sinks/datadog/logs/sink.rs:100-124`, `src/sinks/datadog/logs/service.rs:30-41`, `src/sinks/datadog/logs/service.rs:43-67`, `src/sinks/datadog/logs/service.rs:90-100`, `src/sinks/datadog/logs/service.rs:156-213`

### `datadog_metrics` Sink

`DatadogMetricsConfig` accepts metric events and supports series API v2 and v3. V3 is the default and uses `/api/intake/metrics/v3/series`; v2 uses `/api/v2/series`. Configuration includes a default namespace, batching, and request settings. [src/sinks/datadog/metrics/config.rs:37-72]()[src/sinks/datadog/metrics/config.rs:134-176]()

`DatadogMetricsEncoder` receives the selected endpoint and namespace, obtains endpoint-specific payload limits, and maintains encoder state including a compressor, buffered data, processed metrics, and byte-size telemetry. [src/sinks/datadog/metrics/encoder.rs:121-178]()

The configured endpoint limits are 5 MiB uncompressed and 512,000 bytes compressed for series endpoints, and 60 MiB uncompressed and 3,200,000 bytes compressed for sketches. [src/sinks/datadog/metrics/config.rs:83-107]()

Sources: `src/sinks/datadog/metrics/config.rs:37-72`, `src/sinks/datadog/metrics/config.rs:83-107`, `src/sinks/datadog/metrics/config.rs:134-176`, `src/sinks/datadog/metrics/encoder.rs:121-178`

### Datadog Events and Traces

The Datadog module declares `events` and `traces` modules behind the `sinks-datadog_events` and `sinks-datadog_traces` feature flags. The supplied contents do not include those modules’ configurations, encoders, services, or request paths, so those implementation details are not described here. [src/sinks/datadog/mod.rs:20-34]()

Sources: `src/sinks/datadog/mod.rs:20-34`

## New Relic Sink

The supplied file list identifies New Relic implementation files for configuration, sink, model, service, healthcheck, and tests. Their contents are not included, so request formats, supported event types, batching, retry behavior, and healthcheck semantics cannot be established from the supplied material. [src/sinks/new_relic/config.rs]()[src/sinks/new_relic/sink.rs]()[src/sinks/new_relic/model.rs]()[src/sinks/new_relic/service.rs]()[src/sinks/new_relic/healthcheck.rs]()

Sources: `src/sinks/new_relic/config.rs`, `src/sinks/new_relic/sink.rs`, `src/sinks/new_relic/model.rs`, `src/sinks/new_relic/service.rs`, `src/sinks/new_relic/healthcheck.rs`

## Other Requested Platforms

The supplied contents do not include implementation excerpts for Honeycomb, AppSignal, Splunk HEC, or Humio. Consequently, this page cannot substantiate their sink component names, supported event types, configuration fields, or delivery behavior. The supplied file list includes a Splunk HEC *source* reference, which is not evidence about the sink implementation. [website/cue/reference/components/sources/splunk_hec.cue]()

Sources: `website/cue/reference/components/sources/splunk_hec.cue`

## Common Sink Utilities

The supplied implementations show several shared patterns, though they do not establish that every observability sink uses them:

1. **Datadog configuration and healthcheck:** `DatadogCommonConfig::build_healthcheck` targets `/api/v1/validate`; the healthcheck sends a GET with the `DD-API-KEY` header and accepts an OK status. [src/sinks/datadog/mod.rs:143-167]()[src/sinks/datadog/mod.rs:170-187]()
2. **Compression:** Datadog logs default to Zstandard compression. Loki defaults to Snappy compression; its configuration notes that Snappy implies protobuf push requests. [src/sinks/datadog/logs/config.rs:122-128]()[src/sinks/loki/config.rs:21-23]()[src/sinks/loki/config.rs:101-105]()
3. **Per-event API keys:** Datadog log events are partitioned using the API key in event metadata. The `LogSink` documentation states that events without a key use the configured default key. [src/sinks/datadog/logs/sink.rs:25-35]()[src/sinks/datadog/logs/sink.rs:100-107]()
4. **Batching:** Datadog metrics set a default maximum of 100,000 events and a two-second batch timeout; endpoint-specific byte limits are resolved separately. [src/sinks/datadog/metrics/config.rs:26-35]()[src/sinks/datadog/metrics/config.rs:83-107]()
5. **Loki batching:** Loki’s default batch settings allow up to 100,000 events or 1,000,000 bytes, with a one-second timeout. [src/sinks/loki/config.rs:158-165]()

Sources: `src/sinks/datadog/mod.rs:143-187`, `src/sinks/datadog/logs/config.rs:122-128`, `src/sinks/datadog/logs/sink.rs:25-35`, `src/sinks/datadog/logs/sink.rs:100-107`, `src/sinks/datadog/metrics/config.rs:26-35`, `src/sinks/datadog/metrics/config.rs:83-107`, `src/sinks/loki/config.rs:21-23`, `src/sinks/loki/config.rs:101-105`, `src/sinks/loki/config.rs:158-165`

---

# Page: Storage Sinks

# Storage Sinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clippy.toml](clippy.toml)
- [deprecation.d/gcp-cloud-storage-api-key.md](deprecation.d/gcp-cloud-storage-api-key.md)
- [src/gcp.rs](src/gcp.rs)
- [src/sinks/aws_cloudwatch_logs/config.rs](src/sinks/aws_cloudwatch_logs/config.rs)
- [src/sinks/aws_cloudwatch_logs/healthcheck.rs](src/sinks/aws_cloudwatch_logs/healthcheck.rs)
- [src/sinks/aws_cloudwatch_logs/integration_tests.rs](src/sinks/aws_cloudwatch_logs/integration_tests.rs)
- [src/sinks/aws_cloudwatch_logs/mod.rs](src/sinks/aws_cloudwatch_logs/mod.rs)
- [src/sinks/aws_cloudwatch_logs/request.rs](src/sinks/aws_cloudwatch_logs/request.rs)
- [src/sinks/aws_cloudwatch_logs/request_builder.rs](src/sinks/aws_cloudwatch_logs/request_builder.rs)
- [src/sinks/aws_cloudwatch_logs/retry.rs](src/sinks/aws_cloudwatch_logs/retry.rs)
- [src/sinks/aws_cloudwatch_logs/service.rs](src/sinks/aws_cloudwatch_logs/service.rs)
- [src/sinks/aws_cloudwatch_logs/sink.rs](src/sinks/aws_cloudwatch_logs/sink.rs)
- [src/sinks/aws_s3/config.rs](src/sinks/aws_s3/config.rs)
- [src/sinks/aws_s3/integration_tests.rs](src/sinks/aws_s3/integration_tests.rs)
- [src/sinks/aws_s3/mod.rs](src/sinks/aws_s3/mod.rs)
- [src/sinks/aws_s3/sink.rs](src/sinks/aws_s3/sink.rs)
- [src/sinks/azure_blob/config.rs](src/sinks/azure_blob/config.rs)
- [src/sinks/azure_blob/integration_tests.rs](src/sinks/azure_blob/integration_tests.rs)
- [src/sinks/azure_blob/mod.rs](src/sinks/azure_blob/mod.rs)
- [src/sinks/azure_blob/request_builder.rs](src/sinks/azure_blob/request_builder.rs)
- [src/sinks/azure_blob/service.rs](src/sinks/azure_blob/service.rs)
- [src/sinks/azure_blob/sink.rs](src/sinks/azure_blob/sink.rs)
- [src/sinks/azure_blob/test.rs](src/sinks/azure_blob/test.rs)
- [src/sinks/azure_common/config.rs](src/sinks/azure_common/config.rs)
- [src/sinks/azure_common/connection_string.rs](src/sinks/azure_common/connection_string.rs)
- [src/sinks/azure_common/mod.rs](src/sinks/azure_common/mod.rs)
- [src/sinks/azure_common/shared_key_policy.rs](src/sinks/azure_common/shared_key_policy.rs)
- [src/sinks/clickhouse/arrow/parser.rs](src/sinks/clickhouse/arrow/parser.rs)
- [src/sinks/clickhouse/arrow/schema.rs](src/sinks/clickhouse/arrow/schema.rs)
- [src/sinks/clickhouse/config.rs](src/sinks/clickhouse/config.rs)
- [src/sinks/clickhouse/integration_tests.rs](src/sinks/clickhouse/integration_tests.rs)
- [src/sinks/clickhouse/mod.rs](src/sinks/clickhouse/mod.rs)
- [src/sinks/clickhouse/service.rs](src/sinks/clickhouse/service.rs)
- [src/sinks/clickhouse/sink.rs](src/sinks/clickhouse/sink.rs)
- [src/sinks/elasticsearch/common.rs](src/sinks/elasticsearch/common.rs)
- [src/sinks/elasticsearch/config.rs](src/sinks/elasticsearch/config.rs)
- [src/sinks/elasticsearch/encoder.rs](src/sinks/elasticsearch/encoder.rs)
- [src/sinks/elasticsearch/integration_tests.rs](src/sinks/elasticsearch/integration_tests.rs)
- [src/sinks/elasticsearch/mod.rs](src/sinks/elasticsearch/mod.rs)
- [src/sinks/elasticsearch/request_builder.rs](src/sinks/elasticsearch/request_builder.rs)
- [src/sinks/elasticsearch/retry.rs](src/sinks/elasticsearch/retry.rs)
- [src/sinks/elasticsearch/service.rs](src/sinks/elasticsearch/service.rs)
- [src/sinks/elasticsearch/sink.rs](src/sinks/elasticsearch/sink.rs)
- [src/sinks/elasticsearch/tests.rs](src/sinks/elasticsearch/tests.rs)
- [src/sinks/file/mod.rs](src/sinks/file/mod.rs)
- [src/sinks/gcp/cloud_storage.rs](src/sinks/gcp/cloud_storage.rs)
- [src/sinks/gcp/mod.rs](src/sinks/gcp/mod.rs)
- [src/sinks/gcp/stackdriver/logs/config.rs](src/sinks/gcp/stackdriver/logs/config.rs)
- [src/sinks/gcp/stackdriver/logs/encoder.rs](src/sinks/gcp/stackdriver/logs/encoder.rs)
- [src/sinks/gcp/stackdriver/logs/service.rs](src/sinks/gcp/stackdriver/logs/service.rs)
- [src/sinks/gcp/stackdriver/logs/tests.rs](src/sinks/gcp/stackdriver/logs/tests.rs)
- [src/sinks/gcp/stackdriver/metrics/config.rs](src/sinks/gcp/stackdriver/metrics/config.rs)
- [src/sinks/gcp/stackdriver/metrics/request_builder.rs](src/sinks/gcp/stackdriver/metrics/request_builder.rs)
- [src/sinks/gcp/stackdriver/metrics/sink.rs](src/sinks/gcp/stackdriver/metrics/sink.rs)
- [src/sinks/gcp_chronicle/chronicle_unstructured.rs](src/sinks/gcp_chronicle/chronicle_unstructured.rs)
- [src/sinks/gcp_chronicle/mod.rs](src/sinks/gcp_chronicle/mod.rs)
- [src/sinks/gcp_chronicle/partitioner.rs](src/sinks/gcp_chronicle/partitioner.rs)
- [src/sinks/gcs_common/config.rs](src/sinks/gcs_common/config.rs)
- [src/sinks/gcs_common/mod.rs](src/sinks/gcs_common/mod.rs)
- [src/sinks/gcs_common/service.rs](src/sinks/gcs_common/service.rs)
- [src/sinks/gcs_common/sink.rs](src/sinks/gcs_common/sink.rs)
- [src/sinks/honeycomb/config.rs](src/sinks/honeycomb/config.rs)
- [src/sinks/honeycomb/encoder.rs](src/sinks/honeycomb/encoder.rs)
- [src/sinks/honeycomb/request_builder.rs](src/sinks/honeycomb/request_builder.rs)
- [src/sinks/honeycomb/service.rs](src/sinks/honeycomb/service.rs)
- [src/sinks/honeycomb/sink.rs](src/sinks/honeycomb/sink.rs)
- [src/sinks/keep/config.rs](src/sinks/keep/config.rs)
- [src/sinks/papertrail.rs](src/sinks/papertrail.rs)
- [src/sinks/prelude.rs](src/sinks/prelude.rs)
- [src/sinks/s3_common/config.rs](src/sinks/s3_common/config.rs)
- [src/sinks/s3_common/mod.rs](src/sinks/s3_common/mod.rs)
- [src/sinks/s3_common/partitioner.rs](src/sinks/s3_common/partitioner.rs)
- [src/sinks/s3_common/service.rs](src/sinks/s3_common/service.rs)
- [src/sinks/s3_common/sink.rs](src/sinks/s3_common/sink.rs)
- [src/sinks/sematext/logs.rs](src/sinks/sematext/logs.rs)
- [src/sinks/util/compressor.rs](src/sinks/util/compressor.rs)
- [website/cue/reference/components/sinks/aws_cloudwatch_logs.cue](website/cue/reference/components/sinks/aws_cloudwatch_logs.cue)
- [website/cue/reference/components/sinks/clickhouse.cue](website/cue/reference/components/sinks/clickhouse.cue)
- [website/cue/reference/components/sinks/elasticsearch.cue](website/cue/reference/components/sinks/elasticsearch.cue)
- [website/cue/reference/components/sinks/generated/azure_blob.cue](website/cue/reference/components/sinks/generated/azure_blob.cue)
- [website/cue/reference/components/sinks/generated/clickhouse.cue](website/cue/reference/components/sinks/generated/clickhouse.cue)
- [website/cue/reference/components/sinks/generated/elasticsearch.cue](website/cue/reference/components/sinks/generated/elasticsearch.cue)
- [website/cue/reference/components/sinks/generated/gcp_cloud_storage.cue](website/cue/reference/components/sinks/generated/gcp_cloud_storage.cue)
- [website/cue/reference/components/sinks/generated/opensearch.cue](website/cue/reference/components/sinks/generated/opensearch.cue)
- [website/cue/reference/components/sinks/papertrail.cue](website/cue/reference/components/sinks/papertrail.cue)
- [website/generated/example-configs/sinks/azure_blob/advanced.yaml](website/generated/example-configs/sinks/azure_blob/advanced.yaml)

</details>



## Purpose and Scope

Storage sinks deliver Vector events to storage-oriented destinations, including object stores, databases, search systems, and cloud logging services. This page covers the storage sinks named in the section scope. The supplied source excerpts expose implementation details for Elasticsearch, S3, GCP Cloud Storage, Azure Blob, and AWS CloudWatch Logs; they do not include line-level implementation excerpts for the other named sinks.

Sources: [src/sinks/elasticsearch/config.rs:68-72](), [src/sinks/aws_s3/config.rs:59-66](), [src/sinks/gcp/cloud_storage.rs:66-73](), [src/sinks/azure_blob/config.rs:87-94]()

---

## Architecture Overview

The shown implementations follow a configuration-to-delivery pattern: sink configuration provides destination and encoding settings, while sink-specific components prepare and send requests. Elasticsearch makes this division explicit through `ElasticsearchCommon`, `ElasticsearchRequestBuilder`, and `ElasticsearchService`. The supplied S3 and GCS excerpts show their sink configuration and shared service/sink types, but not enough of their implementation to describe the complete request lifecycle. [src/sinks/elasticsearch/common.rs:43-54](), [src/sinks/elasticsearch/service.rs:34-43](), [src/sinks/elasticsearch/service.rs:73-84](), [src/sinks/aws_s3/config.rs:18-34](), [src/sinks/gcp/cloud_storage.rs:30-39]()

**Configuration-to-request flow for the implementations visible in the supplied excerpts**

```mermaid
flowchart LR
    Config["Sink configuration"] --> ESConfig["ElasticsearchConfig"]
    ESConfig --> Common["ElasticsearchCommon.parse_config"]
    Common --> RequestBuilder["HttpRequestBuilder"]
    RequestBuilder --> ESRequest["ElasticsearchRequest"]
    ESRequest --> Service["ElasticsearchService"]
    Service --> HttpClient["HttpClient"]
    Config --> S3Config["S3SinkConfig"]
    S3Config --> S3Sink["S3Sink"]
    S3Sink --> S3Service["S3Service"]
    Config --> GcsConfig["GcsSinkConfig"]
    GcsConfig --> GcsSink["GcsSink"]
    GcsSink --> GcsService["GcsService"]
```

Sources: [src/sinks/elasticsearch/common.rs:56-89](), [src/sinks/elasticsearch/service.rs:34-43](), [src/sinks/elasticsearch/service.rs:73-99](), [src/sinks/aws_s3/config.rs:18-34](), [src/sinks/gcp/cloud_storage.rs:30-39]()

---

## Storage Sink Categories

The supplied code excerpts directly identify these storage components and their destinations. The section scope also names additional sinks, but no corresponding implementation excerpts were supplied for them.

| Category | Sink | Evidence in supplied excerpts |
|---|---|---|
| Object storage | `aws_s3` | S3 bucket, object-key prefix, encoding, compression, and batch configuration. [src/sinks/aws_s3/config.rs:59-83](), [src/sinks/aws_s3/config.rs:122-158]() |
| Object storage | `azure_blob` | Azure Blob connection/authentication configuration and block/append blob types. [src/sinks/azure_blob/config.rs:59-84](), [src/sinks/azure_blob/config.rs:87-154]() |
| Object storage | `gcp_cloud_storage` | GCS bucket, object-key prefix, encoding, and compression configuration. [src/sinks/gcp/cloud_storage.rs:66-73](), [src/sinks/gcp/cloud_storage.rs:100-159]() |
| Search and indexing | `elasticsearch` | Elasticsearch/OpenSearch endpoint, authentication, bulk/data-stream mode, and request settings. [src/sinks/elasticsearch/config.rs:68-72](), [src/sinks/elasticsearch/config.rs:145-165](), [src/sinks/elasticsearch/mod.rs:61-79]() |
| Analytical storage | `clickhouse` | The file is listed among additional cluster files, but its contents were not provided. |
| Distributed file system | `webhdfs` | No implementation excerpt was provided. |
| Cloud logging | `aws_cloudwatch_logs` | Integration-test excerpt demonstrates sink configuration and log-event retrieval. [src/sinks/aws_cloudwatch_logs/integration_tests.rs:51-103]() |
| Other database sinks | `databend`, `doris`, `greptimedb`, `postgresql`, `databricks_zerobus` | No implementation excerpts were provided. |

Sources: [src/sinks/aws_s3/config.rs:59-83](), [src/sinks/azure_blob/config.rs:59-94](), [src/sinks/gcp/cloud_storage.rs:66-73](), [src/sinks/elasticsearch/config.rs:68-72](), [src/sinks/aws_cloudwatch_logs/integration_tests.rs:51-103]()

---

## Elasticsearch Sink

The `elasticsearch` sink indexes events through Elasticsearch’s bulk API and supports Elasticsearch and OpenSearch distributions. Its configuration includes endpoint selection, API version, bulk/data-stream mode, compression, encoding, batching, request settings, and authentication. [src/sinks/elasticsearch/config.rs:68-72](), [src/sinks/elasticsearch/config.rs:110-165]()

### Configuration and code entities

`ElasticsearchConfig` holds the sink configuration. `ElasticsearchCommon::parse_config` validates endpoint and authentication details, builds the bulk URI, sets request query parameters, and selects common mode settings. The bulk endpoint is formed as `/_bulk` with configured query parameters. [src/sinks/elasticsearch/config.rs:68-72](), [src/sinks/elasticsearch/common.rs:71-89](), [src/sinks/elasticsearch/common.rs:90-117](), [src/sinks/elasticsearch/common.rs:126-163]()

`ElasticsearchRequest` carries the encoded payload, finalizers, batch size, metadata, and original processed events. `HttpRequestBuilder::build_request` creates a POST request with `application/x-ndjson`, compression and configured headers, then applies basic or AWS authentication when configured. `ElasticsearchService` sends requests through the shared HTTP client. [src/sinks/elasticsearch/service.rs:34-43](), [src/sinks/elasticsearch/service.rs:101-107](), [src/sinks/elasticsearch/service.rs:120-179](), [src/sinks/elasticsearch/service.rs:73-99]()

**Elasticsearch names: configuration to delivery entities**

```mermaid
flowchart LR
    Config["ElasticsearchConfig"] --> Parse["ElasticsearchCommon.parse_config"]
    Mode["ElasticsearchMode"] --> CommonMode["ElasticsearchCommonMode"]
    Parse --> Common["ElasticsearchCommon"]
    Common --> BulkUri["bulk_uri"]
    Common --> Builder["HttpRequestBuilder"]
    Builder --> BuildRequest["HttpRequestBuilder.build_request"]
    BuildRequest --> Request["ElasticsearchRequest"]
    Request --> Service["ElasticsearchService"]
    Service --> Client["HttpClient"]
```

Sources: [src/sinks/elasticsearch/config.rs:68-72](), [src/sinks/elasticsearch/common.rs:43-54](), [src/sinks/elasticsearch/common.rs:71-89](), [src/sinks/elasticsearch/common.rs:144-163](), [src/sinks/elasticsearch/mod.rs:61-79](), [src/sinks/elasticsearch/service.rs:34-43](), [src/sinks/elasticsearch/service.rs:101-179]()

### Modes, versioning, and authentication

`ElasticsearchMode` supports bulk indexing and data-stream ingestion. Data-stream mode uses the bulk API’s `create` action; the documented mode behavior also maps an event `timestamp` field to `@timestamp` when applicable. [src/sinks/elasticsearch/mod.rs:61-79]()

`VersionType` represents `internal`, `external`, and `external_gte` versioning. Configuration validation rejects incompatible combinations, including external versioning without a document ID or without a version. [src/sinks/elasticsearch/mod.rs:129-153](), [src/sinks/elasticsearch/common.rs:109-124]()

Authentication is represented by `ElasticsearchAuthConfig`, with basic authentication and—when the relevant feature is enabled—AWS authentication. OpenSearch Serverless requires AWS authentication. [src/sinks/elasticsearch/mod.rs:35-59](), [src/sinks/elasticsearch/common.rs:92-101]()

### Request encoding and transport

The service request builder sets the bulk endpoint, NDJSON content type, compression headers, configured headers, and authentication. The service is implemented as a Tower `Service`; its documented role includes sending bulk requests through the shared native HTTP client and decoding compressed responses. [src/sinks/elasticsearch/service.rs:73-84](), [src/sinks/elasticsearch/service.rs:120-179](), [src/sinks/elasticsearch/service.rs:199-209]()

Sources: [src/sinks/elasticsearch/mod.rs:35-79](), [src/sinks/elasticsearch/mod.rs:129-153](), [src/sinks/elasticsearch/common.rs:90-124](), [src/sinks/elasticsearch/service.rs:73-84](), [src/sinks/elasticsearch/service.rs:120-179]()

---

## Object Storage Sinks: S3, Azure Blob, and GCP Cloud Storage

The supplied configuration excerpts show common object-storage concerns: bucket or container selection, object naming, event encoding, compression, batching, and authentication. The implementations use different sink/service types, so details should not be assumed to be identical across providers. [src/sinks/aws_s3/config.rs:59-83](), [src/sinks/azure_blob/config.rs:87-94](), [src/sinks/gcp/cloud_storage.rs:66-73]()

### AWS S3

`S3SinkConfig` configures the bucket and object-key naming. `key_prefix` can contain templates and can be combined with a formatted timestamp; UUID suffixes can be enabled to reduce object-name collisions. Encoding uses `EncodingConfigWithFraming`; compression and batching are separately configurable. [src/sinks/aws_s3/config.rs:59-83](), [src/sinks/aws_s3/config.rs:85-120](), [src/sinks/aws_s3/config.rs:122-158]()

When the Parquet codec feature is enabled, `S3BatchEncoding` provides batch encoding as Parquet. The configuration documentation says batch encoding bypasses the top-level compression setting because the columnar format handles its own internal compression. [src/sinks/aws_s3/config.rs:44-57](), [src/sinks/aws_s3/config.rs:131-138]()

The configuration imports `S3KeyPartitioner`, `S3Service`, and `S3Sink` from shared S3 modules. Their detailed call flow is not present in the supplied excerpts. [src/sinks/aws_s3/config.rs:26-34]()

### Azure Blob

`AzureBlobSinkConfig` supports connection-string, account-name, and endpoint configuration, with authentication settings. `AzureBlobType` distinguishes block blobs from append blobs: the configuration describes block mode as creating a uniquely named blob per batch and append mode as writing successive flushes to a stable-named blob. [src/sinks/azure_blob/config.rs:59-84](), [src/sinks/azure_blob/config.rs:87-154]()

Append mode imposes data-format constraints: framing must terminate each record, and compression must be concatenation-safe. The configuration notes that incompatible append settings are rejected at startup. [src/sinks/azure_blob/config.rs:71-84]()

The configuration imports `AzureBlobService` and `AzureBlobSink`, along with `AzureBlobRequestOptions`; their implementation bodies are not included in the supplied excerpts. [src/sinks/azure_blob/config.rs:26-36]()

### GCP Cloud Storage

`GcsSinkConfig` includes a bucket, optional ACL and storage class, custom metadata, key prefix, filename time format, UUID suffix behavior, extension, encoding, compression, and content type. The key prefix is templateable, and the timestamp format controls the time component of generated object keys. [src/sinks/gcp/cloud_storage.rs:66-73](), [src/sinks/gcp/cloud_storage.rs:74-112](), [src/sinks/gcp/cloud_storage.rs:114-170]()

GCP credentials are built through `GcpCredentialsConfig::build`. The visible implementation selects credentials from an explicit credentials path or `GOOGLE_APPLICATION_CREDENTIALS`; otherwise it uses an API key if supplied, or attempts implicit credentials. [src/gcp.rs:67-84](), [src/gcp.rs:86-105]()

The sink configuration references the shared `GcsSink`, `GcsService`, and `GcsRequest` types. Detailed request construction and delivery logic are not included in the supplied excerpt. [src/sinks/gcp/cloud_storage.rs:30-39]()

Sources: [src/sinks/aws_s3/config.rs:44-57](), [src/sinks/aws_s3/config.rs:59-83](), [src/sinks/aws_s3/config.rs:122-158](), [src/sinks/azure_blob/config.rs:59-84](), [src/sinks/azure_blob/config.rs:87-154](), [src/sinks/gcp/cloud_storage.rs:66-73](), [src/sinks/gcp/cloud_storage.rs:74-170](), [src/gcp.rs:86-105]()

---

## ClickHouse Sink

`src/sinks/clickhouse/config.rs` and `src/sinks/clickhouse/service.rs` are listed as additional files, but their contents are not included in the supplied material. As a result, this page cannot substantiate the ClickHouse configuration fields, encoding formats, request construction, retry behavior, or service call flow.

Sources: No ClickHouse implementation lines were supplied.

---

## WebHDFS Sink

No WebHDFS implementation file or source excerpt was supplied. Configuration, request protocol, batching, encoding, and retry behavior are therefore not described here.

Sources: No WebHDFS implementation lines were supplied.

---

## Azure Blob Sink

Azure Blob implementation details and configuration are covered under [Object Storage Sinks: S3, Azure Blob, and GCP Cloud Storage](#object-storage-sinks-s3-azure-blob-and-gcp-cloud-storage).

Sources: [src/sinks/azure_blob/config.rs:59-84](), [src/sinks/azure_blob/config.rs:87-154]()

---

## GCP Cloud Storage Sink

GCP Cloud Storage implementation details and configuration are covered under [Object Storage Sinks: S3, Azure Blob, and GCP Cloud Storage](#object-storage-sinks-s3-azure-blob-and-gcp-cloud-storage).

Sources: [src/sinks/gcp/cloud_storage.rs:66-73](), [src/sinks/gcp/cloud_storage.rs:74-170]()

---

## AWS CloudWatch Logs Sink

The supplied CloudWatch excerpt is an integration test. It constructs `CloudwatchLogsSinkConfig` with a templated stream name and group name, region/endpoint, encoding, resource-creation settings, batching, request settings, authentication, and acknowledgement settings; then builds the sink and checks the emitted log messages using the CloudWatch Logs client. [src/sinks/aws_cloudwatch_logs/integration_tests.rs:51-103]()

**CloudWatch test path: configuration build and observed output**

```mermaid
flowchart LR
    Config["CloudwatchLogsSinkConfig"] --> Build["config.build"]
    Build --> Sink["sink"]
    Events["random_lines_with_stream"] --> Compliance["run_and_assert_sink_compliance"]
    Sink --> Compliance
    Compliance --> Read["get_log_events"]
    Read --> Compare["Compare retrieved messages with input lines"]
```

Sources: [src/sinks/aws_cloudwatch_logs/integration_tests.rs:51-83](), [src/sinks/aws_cloudwatch_logs/integration_tests.rs:85-103]()

The excerpt does not include the sink’s request builder, service implementation, retry logic, or production healthcheck flow. Those details cannot be established from the integration-test lines alone.

Sources: [src/sinks/aws_cloudwatch_logs/integration_tests.rs:51-103]()

---

## Databend, Doris, GreptimeDB, PostgreSQL, and Databricks Zerobus

The section scope names Databend, Doris, GreptimeDB, PostgreSQL, and Databricks Zerobus, but no implementation excerpts for these sinks were supplied. Their configuration, data formats, batching, request lifecycle, authentication, and retry behavior are not described here because the available material does not support those details.

Sources: No implementation lines for these sinks were supplied.

---

## Request and Service Architecture

Elasticsearch provides the clearest request/service example in the supplied material. `ElasticsearchRequest` stores a payload and event finalizers alongside batch and request metadata. `HttpRequestBuilder::build_request` creates and authenticates the HTTP request, and `ElasticsearchService` implements Tower’s `Service` interface for `ElasticsearchRequest`. [src/sinks/elasticsearch/service.rs:34-43](), [src/sinks/elasticsearch/service.rs:101-179](), [src/sinks/elasticsearch/service.rs:199-209]()

The request builder applies basic authentication directly and performs AWS signing when AWS authentication is configured and the feature is enabled. [src/sinks/elasticsearch/service.rs:158-177]()

Sources: [src/sinks/elasticsearch/service.rs:34-43](), [src/sinks/elasticsearch/service.rs:101-179](), [src/sinks/elasticsearch/service.rs:199-209]()

---

## Healthchecks

The supplied excerpts show healthcheck-related symbols, but not enough implementation to document all sink healthchecks or assert that they are mandatory.

- Elasticsearch configuration imports `ElasticsearchHealthLogic`, and the shared common code documents client reuse for version probes, healthchecks, and bulk requests. [src/sinks/elasticsearch/config.rs:20-28](), [src/sinks/elasticsearch/common.rs:56-69]()
- GCP Cloud Storage configuration imports `build_healthcheck` from `gcs_common`. The implementation is not included in the supplied excerpt. [src/sinks/gcp/cloud_storage.rs:30-39]()
- The AWS CloudWatch integration test imports a `healthcheck` function, but the supplied test excerpt does not show its behavior. [src/sinks/aws_cloudwatch_logs/integration_tests.rs:17-21]()

Sources: [src/sinks/elasticsearch/config.rs:20-28](), [src/sinks/elasticsearch/common.rs:56-69](), [src/sinks/gcp/cloud_storage.rs:30-39](), [src/sinks/aws_cloudwatch_logs/integration_tests.rs:17-21]()

---

# Page: Streaming and Messaging Sinks

# Streaming and Messaging Sinks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benches/http.rs](benches/http.rs)
- [src/common/http/server_auth.rs](src/common/http/server_auth.rs)
- [src/common/websocket.rs](src/common/websocket.rs)
- [src/dns.rs](src/dns.rs)
- [src/internal_events/aws_sqs.rs](src/internal_events/aws_sqs.rs)
- [src/internal_events/http_client_source.rs](src/internal_events/http_client_source.rs)
- [src/internal_events/parser.rs](src/internal_events/parser.rs)
- [src/internal_events/prometheus.rs](src/internal_events/prometheus.rs)
- [src/internal_events/unix.rs](src/internal_events/unix.rs)
- [src/kafka.rs](src/kafka.rs)
- [src/sinks/aws_cloudwatch_metrics/integration_tests.rs](src/sinks/aws_cloudwatch_metrics/integration_tests.rs)
- [src/sinks/aws_cloudwatch_metrics/mod.rs](src/sinks/aws_cloudwatch_metrics/mod.rs)
- [src/sinks/aws_cloudwatch_metrics/tests.rs](src/sinks/aws_cloudwatch_metrics/tests.rs)
- [src/sinks/aws_kinesis/config.rs](src/sinks/aws_kinesis/config.rs)
- [src/sinks/aws_kinesis/firehose/config.rs](src/sinks/aws_kinesis/firehose/config.rs)
- [src/sinks/aws_kinesis/firehose/integration_tests.rs](src/sinks/aws_kinesis/firehose/integration_tests.rs)
- [src/sinks/aws_kinesis/firehose/record.rs](src/sinks/aws_kinesis/firehose/record.rs)
- [src/sinks/aws_kinesis/firehose/tests.rs](src/sinks/aws_kinesis/firehose/tests.rs)
- [src/sinks/aws_kinesis/mod.rs](src/sinks/aws_kinesis/mod.rs)
- [src/sinks/aws_kinesis/record.rs](src/sinks/aws_kinesis/record.rs)
- [src/sinks/aws_kinesis/service.rs](src/sinks/aws_kinesis/service.rs)
- [src/sinks/aws_kinesis/sink.rs](src/sinks/aws_kinesis/sink.rs)
- [src/sinks/aws_kinesis/streams/config.rs](src/sinks/aws_kinesis/streams/config.rs)
- [src/sinks/aws_kinesis/streams/integration_tests.rs](src/sinks/aws_kinesis/streams/integration_tests.rs)
- [src/sinks/aws_kinesis/streams/record.rs](src/sinks/aws_kinesis/streams/record.rs)
- [src/sinks/aws_s_s/sns/integration_tests.rs](src/sinks/aws_s_s/sns/integration_tests.rs)
- [src/sinks/axiom/config.rs](src/sinks/axiom/config.rs)
- [src/sinks/axiom/integration_tests.rs](src/sinks/axiom/integration_tests.rs)
- [src/sinks/axiom/mod.rs](src/sinks/axiom/mod.rs)
- [src/sinks/datadog/events/sink.rs](src/sinks/datadog/events/sink.rs)
- [src/sinks/datadog/events/tests.rs](src/sinks/datadog/events/tests.rs)
- [src/sinks/honeycomb/mod.rs](src/sinks/honeycomb/mod.rs)
- [src/sinks/http/batch.rs](src/sinks/http/batch.rs)
- [src/sinks/http/config.rs](src/sinks/http/config.rs)
- [src/sinks/http/mod.rs](src/sinks/http/mod.rs)
- [src/sinks/http/request_builder.rs](src/sinks/http/request_builder.rs)
- [src/sinks/http/service.rs](src/sinks/http/service.rs)
- [src/sinks/http/sink.rs](src/sinks/http/sink.rs)
- [src/sinks/http/tests.rs](src/sinks/http/tests.rs)
- [src/sinks/kafka/config.rs](src/sinks/kafka/config.rs)
- [src/sinks/kafka/request_builder.rs](src/sinks/kafka/request_builder.rs)
- [src/sinks/kafka/service.rs](src/sinks/kafka/service.rs)
- [src/sinks/kafka/sink.rs](src/sinks/kafka/sink.rs)
- [src/sinks/kafka/tests.rs](src/sinks/kafka/tests.rs)
- [src/sinks/keep/mod.rs](src/sinks/keep/mod.rs)
- [src/sinks/opentelemetry/mod.rs](src/sinks/opentelemetry/mod.rs)
- [src/sinks/socket.rs](src/sinks/socket.rs)
- [src/sinks/util/datagram.rs](src/sinks/util/datagram.rs)
- [src/sinks/util/mod.rs](src/sinks/util/mod.rs)
- [src/sinks/util/service/net/mod.rs](src/sinks/util/service/net/mod.rs)
- [src/sinks/util/service/net/unix.rs](src/sinks/util/service/net/unix.rs)
- [src/sinks/util/socket_bytes_sink.rs](src/sinks/util/socket_bytes_sink.rs)
- [src/sinks/util/tcp.rs](src/sinks/util/tcp.rs)
- [src/sinks/util/udp.rs](src/sinks/util/udp.rs)
- [src/sinks/util/unix.rs](src/sinks/util/unix.rs)
- [src/sinks/websocket/config.rs](src/sinks/websocket/config.rs)
- [src/sinks/websocket/mod.rs](src/sinks/websocket/mod.rs)
- [src/sinks/websocket/sink.rs](src/sinks/websocket/sink.rs)
- [src/sinks/websocket_server/buffering.rs](src/sinks/websocket_server/buffering.rs)
- [src/sinks/websocket_server/config.rs](src/sinks/websocket_server/config.rs)
- [src/sinks/websocket_server/mod.rs](src/sinks/websocket_server/mod.rs)
- [src/sinks/websocket_server/sink.rs](src/sinks/websocket_server/sink.rs)
- [src/sources/websocket/source.rs](src/sources/websocket/source.rs)
- [website/content/en/docs/reference/configuration/sinks/opentelemetry.md](website/content/en/docs/reference/configuration/sinks/opentelemetry.md)
- [website/content/en/highlights/2022-12-22-enhanced-metric-tags.md](website/content/en/highlights/2022-12-22-enhanced-metric-tags.md)
- [website/content/en/highlights/2023-01-17-0-27-0-upgrade-guide.md](website/content/en/highlights/2023-01-17-0-27-0-upgrade-guide.md)
- [website/cue/reference/components/generated/schema_definitions/core_option_option_vector_common_http_server_auth_httpserverauthconfig.cue](website/cue/reference/components/generated/schema_definitions/core_option_option_vector_common_http_server_auth_httpserverauthconfig.cue)
- [website/cue/reference/components/sinks/kafka.cue](website/cue/reference/components/sinks/kafka.cue)
- [website/cue/reference/components/sinks/opentelemetry.cue](website/cue/reference/components/sinks/opentelemetry.cue)
- [website/cue/reference/components/sinks/websocket.cue](website/cue/reference/components/sinks/websocket.cue)
- [website/cue/reference/components/sinks/websocket_server.cue](website/cue/reference/components/sinks/websocket_server.cue)

</details>



## Purpose and Scope

This page documents streaming, messaging, and protocol-oriented sink implementations represented in the supplied code excerpts. It focuses on Kafka, WebSocket, socket transports, and HTTP configuration, including their event flow, encoding, connection handling, and healthchecks. The requested AMQP, NATS, MQTT, Pulsar, Redis, file, console, blackhole, InfluxDB, Sematext, and Kinesis sinks are in scope, but their implementation files were not included in the supplied excerpts; details for those sinks are therefore not inferred here.

**Sources:** [src/sinks/kafka/config.rs:23-31](), [src/sinks/websocket/sink.rs:32-38](), [src/sinks/socket.rs:19-32](), [src/sinks/http/config.rs:45-50]()

## Streaming Sink Architecture

The supplied implementations show two patterns. Kafka adapts its event stream into requests and drives a rate-limited service. WebSocket and UDP implement `StreamSink<Event>` directly, managing connections and sending encoded data as events arrive. Shared sink utilities expose building blocks for batching, request construction, retries, services, buffers, and stream sinks.[src/sinks/kafka/sink.rs:75-113]()[src/sinks/websocket/sink.rs:183-191]()[src/sinks/util/mod.rs:1-55]()[src/sinks/util/udp.rs:184-216]()

**Sources:** [src/sinks/kafka/sink.rs:75-113](), [src/sinks/websocket/sink.rs:183-191](), [src/sinks/util/mod.rs:1-55](), [src/sinks/util/udp.rs:184-216]()

### Entity Mapping: Natural Language to Code Entity

The diagram connects sink names and runtime roles to code entities shown in the supplied excerpts.

Title: Streaming Sink Names and Code Entities

```mermaid
graph LR
    Kafka["Kafka sink"] --> KafkaConfig["KafkaSinkConfig"]
    KafkaConfig --> KafkaRuntime["KafkaSink"]
    KafkaRuntime --> Producer["FutureProducer"]
    Producer --> Stats["KafkaStatisticsContext"]

    WebSocket["WebSocket sink"] --> WebSocketConfig["WebSocketSinkConfig"]
    WebSocketConfig --> WebSocketRuntime["WebSocketSink"]
    WebSocketRuntime --> Connector["WebSocketConnector"]
    WebSocketRuntime --> Encoder["Encoder"]

    Socket["socket sink"] --> SocketConfig["SocketSinkConfig"]
    SocketConfig --> SocketModes["Mode::Tcp | Mode::Udp | Mode::UnixStream | Mode::UnixDatagram"]
    SocketModes --> UdpConfig["UdpSinkConfig"]
    UdpConfig --> UdpRuntime["UdpSink"]
```

**Sources:** [src/sinks/kafka/config.rs:23-31](), [src/sinks/kafka/sink.rs:31-38](), [src/kafka.rs:168-185](), [src/sinks/websocket/sink.rs:32-38](), [src/sinks/socket.rs:19-53](), [src/sinks/util/udp.rs:44-62](), [src/sinks/util/udp.rs:184-193]()

---

## Kafka Sink

The Kafka sink publishes events to Kafka topics. `KafkaSinkConfig` supplies bootstrap servers, a templated topic, encoding, compression, authentication, optional message key and headers, rate-limit settings, and acknowledgements.[src/sinks/kafka/config.rs:23-77]()[src/sinks/kafka/config.rs:93-132]()

### Producer Configuration and Authentication

`KafkaSinkConfig::to_rdkafka` creates a `ClientConfig`, sets bootstrap servers and timeouts, applies authentication, and configures compression and message timeout. It also validates batch and `librdkafka_options` interactions before building the client configuration.[src/sinks/kafka/config.rs:159-180]()

`KafkaAuthConfig::apply` selects the security protocol from the SASL and TLS enablement settings. When enabled, it applies SASL credentials and mechanism, plus TLS verification and certificate/key options.[src/kafka.rs:84-108]()[src/kafka.rs:110-160]()

`create_producer` builds a `FutureProducer` with `KafkaStatisticsContext`. The context associates statistics callbacks with the current tracing span and emits `KafkaStatisticsReceived` events.[src/sinks/kafka/sink.rs:40-50]()[src/kafka.rs:168-182]()

### Event-to-Message Flow

`KafkaSink::new` builds the producer, transformer, serializer, encoder, and rate-limited `KafkaService`. During `run_inner`, the sink renders the configured topic template for each event; a rendering error emits `TemplateRenderingError` and drops that event. The remaining events pass through `KafkaRequestBuilder`, which receives the optional key and headers paths and the transformer/encoder pair. Request-build errors are emitted as `SinkRequestBuildError`; successful requests are driven through the service under the `"kafka"` protocol.[src/sinks/kafka/sink.rs:52-73]()[src/sinks/kafka/sink.rs:75-113]()

**Sources:** [src/sinks/kafka/config.rs:23-77](), [src/sinks/kafka/config.rs:93-132](), [src/sinks/kafka/config.rs:159-180](), [src/sinks/kafka/sink.rs:40-73](), [src/sinks/kafka/sink.rs:75-113](), [src/kafka.rs:84-160]()

### Healthcheck

The Kafka healthcheck uses `healthcheck_topic` when configured. Otherwise, it tries to render the configured topic using a legacy empty log event. It then creates a `BaseProducer` in a blocking task and fetches metadata for the selected topic, subject to the supplied healthcheck timeout.[src/sinks/kafka/sink.rs:116-149]()

**Sources:** [src/sinks/kafka/sink.rs:116-149]()

---

## WebSocket and Network Sinks

### WebSocket Sink

`WebSocketSink` holds a `Transformer`, serializer-backed `Encoder`, `WebSocketConnector`, and optional ping interval and timeout. `create_sink_and_stream` connects with backoff and splits the WebSocket stream into a sender and receiver.[src/sinks/websocket/sink.rs:32-66]()

`handle_events` sends an initial ping and then selects among ping timer ticks, incoming WebSocket messages, and input events. It updates the last-pong time on pong messages and treats a missed configured timeout as an I/O timeout. For each event, it takes the finalizers, transforms and encodes the event, and sends either a binary or text message according to the serializer. Successful sends emit event and byte counters; encoding failures mark the finalizers errored. Connection closure emits `WebSocketConnectionShutdown`; other failures emit `WebSocketConnectionError`.[src/sinks/websocket/sink.rs:81-106]()[src/sinks/websocket/sink.rs:108-179]()

The `StreamSink<Event>` implementation fuses and peeks at the input stream, then creates a connection while events remain.[src/sinks/websocket/sink.rs:183-191]()

**Sources:** [src/sinks/websocket/sink.rs:32-66](), [src/sinks/websocket/sink.rs:81-106](), [src/sinks/websocket/sink.rs:108-179](), [src/sinks/websocket/sink.rs:183-191]()

### Socket Sink: TCP, UDP, and Unix Domain Sockets

`SocketSinkConfig` selects a `Mode`: TCP, UDP, Unix stream, or Unix datagram. TCP and Unix modes use encoding with framing; UDP uses an encoding configuration without the same framing wrapper. The sink’s declared input type is derived from the selected mode’s encoder configuration.[src/sinks/socket.rs:19-53]()[src/sinks/socket.rs:56-86]()[src/sinks/socket.rs:137-152]()

Validation parses and checks network addresses and encoding configuration, then constructs a `Transformer`. The shown code rejects Unix datagram mode on macOS and gates Unix variants by platform.[src/sinks/socket.rs:175-220]()

The UDP implementation parses the destination into host and port, resolves DNS, binds a socket, optionally configures its send-buffer size, and connects it to the destination. Connection attempts use exponential backoff; a successful connection emits `UdpSocketConnectionEstablished`, while failures emit `UdpSocketOutgoingConnectionError`.[src/sinks/util/udp.rs:74-92]()[src/sinks/util/udp.rs:139-181]()

`UdpSink` retains the connector, transformer, encoder, optional chunker, and a registered `BytesSent` event handle. Its `build` method returns a `VectorSink` and a connector-based healthcheck.[src/sinks/util/udp.rs:94-115]()[src/sinks/util/udp.rs:184-212]()

**Sources:** [src/sinks/socket.rs:19-53](), [src/sinks/socket.rs:56-86](), [src/sinks/socket.rs:137-152](), [src/sinks/socket.rs:175-220](), [src/sinks/util/udp.rs:74-92](), [src/sinks/util/udp.rs:94-115](), [src/sinks/util/udp.rs:139-181](), [src/sinks/util/udp.rs:184-212]()

---

## HTTP Sink

`HttpSinkConfig` configures the request URI, method, optional authentication, compression, encoding and framing, optional payload prefix and suffix, batching, request settings, TLS, acknowledgements, retry strategy, and confinement.[src/sinks/http/config.rs:45-106]()

`HttpMethod` supports `GET`, `HEAD`, `POST`, `PUT`, `DELETE`, `OPTIONS`, `TRACE`, and `PATCH`; conversion to the HTTP library’s `Method` maps each variant to its corresponding method.[src/sinks/http/config.rs:108-156]()

`build_http_client` derives TLS settings from the sink configuration and constructs an `HttpClient` with the sink context’s proxy.[src/sinks/http/config.rs:158-162]()

The HTTP healthcheck sends a `HEAD` request to the URI after resolving authentication and applying default URI parts. It succeeds only for `200 OK`; any other status becomes an unexpected-status healthcheck error.[src/sinks/http/config.rs:182-197]()

Headers are validated before use. If authentication is configured, an explicit `Authorization` header is rejected to prevent combining the two mechanisms.[src/sinks/http/config.rs:199-212]()

**Sources:** [src/sinks/http/config.rs:45-106](), [src/sinks/http/config.rs:108-156](), [src/sinks/http/config.rs:158-162](), [src/sinks/http/config.rs:182-212]()

---

## Other Requested Streaming and Messaging Sinks

The requested page scope also includes AMQP, NATS, MQTT, Pulsar, Redis, file, console, blackhole, InfluxDB, Sematext, and Kinesis sinks. Their implementation excerpts were not supplied, so this page does not assert their configuration fields, runtime entities, transport behavior, or request flow.

**Sources:** [src/sinks/kafka/config.rs:23-31](), [src/sinks/http/config.rs:45-50](), [src/sinks/socket.rs:19-22]()

---

## Implementation Diagram: Event Encoding and Transport Paths

The diagram summarizes the concrete paths shown in the supplied code: Kafka builds requests and drives a service; WebSocket transforms and encodes events into messages; UDP transforms and encodes events for socket output. The HTTP path shown is its configured client and healthcheck setup.

Title: Event Encoding and Transport Paths

```mermaid
graph LR
    Events["Event stream"] --> KafkaTopic["KafkaSink::run_inner"]
    KafkaTopic --> KafkaBuilder["KafkaRequestBuilder"]
    KafkaBuilder --> KafkaService["KafkaService"]
    KafkaService --> Producer["FutureProducer"]

    Events --> WebSocketInput["WebSocketSink::handle_events"]
    WebSocketInput --> WebSocketTransform["Transformer::transform"]
    WebSocketTransform --> WebSocketEncoder["Encoder::encode"]
    WebSocketEncoder --> WebSocketMessage["Message::Text | Message::Binary"]
    WebSocketMessage --> WebSocketConnection["WebSocketConnector connection"]

    Events --> UdpSink["UdpSink"]
    UdpSink --> UdpTransform["Transformer"]
    UdpTransform --> UdpEncoder["Encoder<Event>"]
    UdpEncoder --> UdpSocket["UdpSocket"]

    HttpConfig["HttpSinkConfig"] --> HttpClient["HttpClient"]
    HttpClient --> HttpHealthcheck["healthcheck: HEAD request"]
```

**Sources:** [src/sinks/kafka/sink.rs:75-113](), [src/sinks/kafka/sink.rs:31-38](), [src/sinks/websocket/sink.rs:81-106](), [src/sinks/websocket/sink.rs:129-164](), [src/sinks/websocket/sink.rs:58-66](), [src/sinks/util/udp.rs:184-212](), [src/sinks/http/config.rs:158-162](), [src/sinks/http/config.rs:182-197]()

---

## Internal Metrics and Events

The WebSocket sink registers `BytesSent` and `EventsSent` handles for the WebSocket protocol. After a successful send, it emits event-count and byte-size measurements. It also emits connection-error or shutdown events when sending or receiving fails.[src/sinks/websocket/sink.rs:104-106]()[src/sinks/websocket/sink.rs:156-175]()

The UDP connector emits connection-established and outgoing-connection-error events. The UDP sink registers a `BytesSent` handle for the UDP protocol.[src/sinks/util/udp.rs:163-175]()[src/sinks/util/udp.rs:184-212]()

Kafka producer statistics are delivered through `KafkaStatisticsContext::stats`, which enters the captured tracing span and emits `KafkaStatisticsReceived`.[src/kafka.rs:168-182]()

**Sources:** [src/sinks/websocket/sink.rs:104-106](), [src/sinks/websocket/sink.rs:156-175](), [src/sinks/util/udp.rs:163-175](), [src/sinks/util/udp.rs:184-212](), [src/kafka.rs:168-182]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/install.sh](distribution/install.sh)
- [website/content/en/highlights/2021-11-12-event-throttle-transform.md](website/content/en/highlights/2021-11-12-event-throttle-transform.md)
- [website/content/en/highlights/2021-11-18-csv-enrichment.md](website/content/en/highlights/2021-11-18-csv-enrichment.md)
- [website/content/en/releases/0.21.1.md](website/content/en/releases/0.21.1.md)
- [website/content/en/releases/0.21.2.md](website/content/en/releases/0.21.2.md)
- [website/cue/reference/administration/interfaces/kubectl.cue](website/cue/reference/administration/interfaces/kubectl.cue)
- [website/cue/reference/releases.cue](website/cue/reference/releases.cue)
- [website/cue/reference/releases/0.18.0.cue](website/cue/reference/releases/0.18.0.cue)
- [website/cue/reference/releases/0.21.0.cue](website/cue/reference/releases/0.21.0.cue)
- [website/cue/reference/releases/0.21.1.cue](website/cue/reference/releases/0.21.1.cue)
- [website/cue/reference/releases/0.21.2.cue](website/cue/reference/releases/0.21.2.cue)
- [website/cue/reference/versions.cue](website/cue/reference/versions.cue)

</details>



## Purpose and Scope

This page provides a high-level map of Vector’s deployment options: archive-based binary installation, container images, and Kubernetes manifests. It links to child pages for implementation details. The installer defaults to a release version and downloads a platform-specific archive; Kubernetes installation instructions are represented in the website’s `kubectl` reference metadata. [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [website/cue/reference/administration/interfaces/kubectl.cue:19-44]()

Sources: [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [website/cue/reference/administration/interfaces/kubectl.cue:19-44]()

## Deployment Methods Overview

The deployment methods provide different ways to put Vector into an operating environment: install a binary from a release archive, run a container image, or apply Kubernetes resources. The installer handles archive selection and extraction, while the Kubernetes reference describes preparing a namespace and Kustomize configuration before applying resources. [distribution/install.sh:128-212](), [website/cue/reference/administration/interfaces/kubectl.cue:34-44](), [website/cue/reference/administration/interfaces/kubectl.cue:45-79]()

**Deployment methods mapped to code entities**

```mermaid
graph LR
    Install["Binary installation"] --> Script["distribution/install.sh"]
    Script --> Archive["Platform-specific release archive"]
    Containers["Container deployment"] --> Docker["Docker images"]
    Kubernetes["Kubernetes deployment"] --> Kubectl["kubectl commands"]
    Kubectl --> Kustomize["Kustomize configuration"]
    Kustomize --> Manifests["distribution/kubernetes/vector-agent"]
```

The installer maps detected platform identifiers to archive target names. Its visible mapping covers macOS ARM64 and Linux GNU, musl, and ARM variants; consult the binary-installation child page for the full installation workflow. [distribution/install.sh:142-175]()

Sources: [distribution/install.sh:142-175](), [website/cue/reference/administration/interfaces/kubectl.cue:19-44]()

## Binary Installation

`distribution/install.sh` is an archive-based installer. It selects a release version, maps the detected architecture to an archive target, downloads and extracts the archive, and supports a configurable installation prefix. [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [distribution/install.sh:184-212]()

For details, see [Binary Installation](#7.1).

Sources: [distribution/install.sh:13-21](), [distribution/install.sh:128-175](), [distribution/install.sh:184-212]()

## Container Images

Container images are another deployment route. Release notes document Vector Docker images and a fix related to the default `data_dir`; this parent page does not enumerate image variants or build procedures. [website/cue/reference/releases/0.21.2.cue:25-31]()

For details, see [Container Images](#7.2).

Sources: [website/cue/reference/releases/0.21.2.cue:25-31]()

## Kubernetes Deployment

The Kubernetes reference describes a `kubectl` workflow that prepares a namespace and Kustomize configuration, generates a ConfigMap, verifies the rendered configuration, and applies the resources. It defines an Agent role using a DaemonSet and a `kubernetes_logs` source. The reference’s Aggregator example is commented out, so consult the Kubernetes child page for the deployment roles and supported manifests in detail. [website/cue/reference/administration/interfaces/kubectl.cue:34-44](), [website/cue/reference/administration/interfaces/kubectl.cue:45-79](), [website/cue/reference/administration/interfaces/kubectl.cue:108-136](), [website/cue/reference/administration/interfaces/kubectl.cue:138-159]()

**Kubernetes workflow mapped to code entities**

```mermaid
flowchart LR
    PrepareNamespace["prepare_namespace"] --> PrepareKustomization["prepare_kustomization"]
    PrepareKustomization --> Configure["configure"]
    Configure --> Verify["verify_config"]
    Verify --> Install["kubectl apply -k ."]
    Install --> Agent["vector-agent"]
    Agent --> DaemonSet["daemonset"]
    Agent --> LogsSource["kubernetes_logs"]
```

For details, see [Kubernetes Deployment](#7.3).

Sources: [website/cue/reference/administration/interfaces/kubectl.cue:34-44](), [website/cue/reference/administration/interfaces/kubectl.cue:45-79](), [website/cue/reference/administration/interfaces/kubectl.cue:108-136]()

---

# Page: Binary Installation

# Binary Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/examples/stdio.yaml](config/examples/stdio.yaml)
- [distribution/install.sh](distribution/install.sh)
- [website/content/en/docs/administration/monitoring.md](website/content/en/docs/administration/monitoring.md)
- [website/content/en/docs/reference/api.md](website/content/en/docs/reference/api.md)
- [website/content/en/docs/setup/installation/_index.md](website/content/en/docs/setup/installation/_index.md)
- [website/content/en/docs/setup/installation/manual/vector-installer.md](website/content/en/docs/setup/installation/manual/vector-installer.md)
- [website/content/en/docs/setup/quickstart.md](website/content/en/docs/setup/quickstart.md)
- [website/content/en/guides/developer/debugging.md](website/content/en/guides/developer/debugging.md)
- [website/content/en/guides/getting-started/getting-started.md](website/content/en/guides/getting-started/getting-started.md)
- [website/content/en/highlights/2020-07-09-add-musl-and-glibc-support-to-install-sh.md](website/content/en/highlights/2020-07-09-add-musl-and-glibc-support-to-install-sh.md)
- [website/content/en/highlights/2021-11-12-event-throttle-transform.md](website/content/en/highlights/2021-11-12-event-throttle-transform.md)
- [website/content/en/highlights/2021-11-18-csv-enrichment.md](website/content/en/highlights/2021-11-18-csv-enrichment.md)
- [website/content/en/releases/0.21.1.md](website/content/en/releases/0.21.1.md)
- [website/content/en/releases/0.21.2.md](website/content/en/releases/0.21.2.md)
- [website/cue/reference/administration/example_docker_install_commands.cue](website/cue/reference/administration/example_docker_install_commands.cue)
- [website/cue/reference/administration/install_commands.cue](website/cue/reference/administration/install_commands.cue)
- [website/cue/reference/administration/interfaces/kubectl.cue](website/cue/reference/administration/interfaces/kubectl.cue)
- [website/cue/reference/administration/interfaces/vector_installer.cue](website/cue/reference/administration/interfaces/vector_installer.cue)
- [website/cue/reference/releases.cue](website/cue/reference/releases.cue)
- [website/cue/reference/releases/0.18.0.cue](website/cue/reference/releases/0.18.0.cue)
- [website/cue/reference/releases/0.21.0.cue](website/cue/reference/releases/0.21.0.cue)
- [website/cue/reference/releases/0.21.1.cue](website/cue/reference/releases/0.21.1.cue)
- [website/cue/reference/releases/0.21.2.cue](website/cue/reference/releases/0.21.2.cue)
- [website/cue/reference/versions.cue](website/cue/reference/versions.cue)
- [website/layouts/index.redirects](website/layouts/index.redirects)
- [website/layouts/shortcodes/docker-example-install-scripts.html](website/layouts/shortcodes/docker-example-install-scripts.html)

</details>



## Purpose and scope

This page documents the binary-installation behavior visible in `distribution/install.sh`: its version and package-root defaults, command-line options, confirmation flow, platform detection and archive-name mapping, and archive extraction. It also identifies the limits of the available implementation details for package-manager and manual installation. [distribution/install.sh:1-21]()

Sources: [distribution/install.sh:1-21]()

## Installation Methods Overview

The supplied installer is a Bash script that selects a prebuilt archive and installs it under a local prefix. Its header describes platform detection followed by execution of an installation method; the shown implementation proceeds through `install_from_archive`. The README points users to installation documentation for other methods, but the available excerpts do not show the DEB, RPM, or MSI packaging implementations. [distribution/install.sh:1-7]()[distribution/install.sh:63-65]()[distribution/install.sh:125-126]()[README.md:32-33]()[README.md:120-124]()

| Method or artifact | What the available files establish |
|---|---|
| `distribution/install.sh` | Defaults to a Vector version and package root, parses installer options, and invokes archive installation. [distribution/install.sh:13-21]()[distribution/install.sh:63-126]() |
| Prebuilt archive | The installer constructs a versioned archive URL using the mapped archive architecture. [distribution/install.sh:142-175]() |
| DEB / RPM / MSI | These formats are within this page’s requested scope, but their build and installation behavior is not present in the supplied file excerpts. [README.md:120-124]() |
| Manual installation | The README identifies manual installation documentation, but its procedure is not included in the supplied excerpts. [README.md:120-124]() |

### Installation Methods Architecture

**Diagram: installer flow from user entry point to archive selection**

```mermaid
flowchart TD
    User["User runs vector-install"] --> Main["main()"]
    Main --> Args["Installer options"]
    Main --> ArchiveInstall["install_from_archive()"]
    ArchiveInstall --> Detect["get_architecture()"]
    Detect --> Map["Archive architecture mapping"]
    Map --> URL["PACKAGE_URL and archive filename"]
    URL --> Download["downloader"]
    Download --> Extract["tar extraction"]
    Extract --> Prefix["Installation prefix"]
```

Sources: [distribution/install.sh:13-21]()[distribution/install.sh:63-94]()[distribution/install.sh:128-192]()

## Shell Script Installation

`distribution/install.sh` describes itself as a downloadable installer. It uses `set -u`, defaults `VECTOR_VERSION` to `0.62.0`, removes a leading `v` from the version, and defaults `PACKAGE_ROOT` to `https://install.datadoghq.com/vector`. It builds `PACKAGE_URL` by appending the normalized version. `PACKAGE_ROOT` is documented in the script as an override for package mirrors. [distribution/install.sh:1-21]()

The `main()` function checks downloader availability with `downloader --check`, prints the installer header, initializes prompt and path-modification settings, parses options, and then calls `install_from_archive`. Unless `-y` disables the prompt, the script asks for confirmation before proceeding. [distribution/install.sh:63-69]()[distribution/install.sh:71-94]()[distribution/install.sh:96-126]()

The visible command-line options are `-y`, `--prefix`, `--no-modify-path`, and `-h`/`--help`. The default prefix is `$HOME/.vector`. Supplying `--prefix` sets the requested prefix, marks the new directory structure for use, and disables PATH modification. [distribution/install.sh:46-60]()[distribution/install.sh:67-90]()

### Installation Process Flow

**Diagram: `main()` and `install_from_archive()` data flow**

```mermaid
flowchart TD
    Start["main()"] --> Check["downloader --check"]
    Check --> Header["header()"]
    Header --> Defaults["Initialize prompt, modify_path, prefix"]
    Defaults --> Parse["Parse -y, --prefix, --no-modify-path, help"]
    Parse --> Confirm{"prompt is yes?"}
    Confirm -->|"Yes"| Read["Read confirmation from /dev/tty"]
    Confirm -->|"No"| Install["install_from_archive()"]
    Read --> Install
    Install --> Commands["Check required commands"]
    Commands --> Architecture["get_architecture()"]
    Architecture --> ArchiveMap["Map detected architecture"]
    ArchiveMap --> Download["Download archive"]
    Download --> Extract{"new directory structure?"}
    Extract -->|"No"| Strip["Extract with --strip-components=2"]
    Extract -->|"Yes"| Copy["Extract temporarily and copy files"]
```

Sources: [distribution/install.sh:63-126]()[distribution/install.sh:128-212]()

### Architecture Mapping

`install_from_archive()` calls `get_architecture()` and reads its result from `RETVAL`. It then maps the detected architecture to an archive architecture using shell `case` patterns. Unsupported values are passed to `err` with an `unsupported arch` message. [distribution/install.sh:142-147]()[distribution/install.sh:149-173]()

| Detected architecture pattern | Archive architecture |
|---|---|
| `aarch64-apple-darwin` | `arm64-apple-darwin` |
| `x86_64-*linux*-gnu` | `x86_64-unknown-linux-gnu` |
| `x86_64-*linux*-musl` | `x86_64-unknown-linux-musl` |
| `aarch64-*linux*` | `aarch64-unknown-linux-musl` |
| `armv7-*linux*-gnueabihf` | `armv7-unknown-linux-gnueabihf` |
| `armv7-*linux*-musleabihf` | `armv7-unknown-linux-musleabihf` |

Sources: [distribution/install.sh:142-173]()

**Diagram: platform detection result to archive identifier**

```mermaid
flowchart LR
    Detect["get_architecture()"] --> Retval["RETVAL"]
    Retval --> Darwin["aarch64-apple-darwin"]
    Retval --> Gnu["x86_64-*linux*-gnu"]
    Retval --> Musl["x86_64-*linux*-musl"]
    Retval --> Arm64["aarch64-*linux*"]
    Retval --> Armv7Gnu["armv7-*linux*-gnueabihf"]
    Retval --> Armv7Musl["armv7-*linux*-musleabihf"]
    Darwin --> MapDarwin["arm64-apple-darwin"]
    Gnu --> MapGnu["x86_64-unknown-linux-gnu"]
    Musl --> MapMusl["x86_64-unknown-linux-musl"]
    Arm64 --> MapArm64["aarch64-unknown-linux-musl"]
    Armv7Gnu --> MapArmv7Gnu["armv7-unknown-linux-gnueabihf"]
    Armv7Musl --> MapArmv7Musl["armv7-unknown-linux-musleabihf"]
    MapDarwin --> URL["Archive URL"]
    MapGnu --> URL
    MapMusl --> URL
    MapArm64 --> URL
    MapArmv7Gnu --> URL
    MapArmv7Musl --> URL
```

Sources: [distribution/install.sh:142-175]()

### Archive URL and extraction

The script forms the archive URL as `PACKAGE_URL/vector-${VECTOR_VERSION}-${_archive_arch}.tar.gz`. It creates a temporary directory, downloads the archive through `downloader`, and ensures the destination prefix exists before extraction. [distribution/install.sh:175-188]()

Without `--prefix`, the shown path extracts directly into the prefix using `tar -xzf` and `--strip-components=2`. With `--prefix`, the script extracts into a temporary directory and copies files into the requested layout: `bin` contents to `$prefix/bin`, optional `etc` contents to `$prefix/etc`, configuration files to `$prefix/share/vector/config`, and `README.md` and `LICENSE` to `$prefix/share/vector`. [distribution/install.sh:190-212]()

Sources: [distribution/install.sh:175-212]()

## Package Manager Installation

### DEB

The supplied excerpts do not include the DEB package build scripts, package metadata, or installation hooks. The README references package-manager installation documentation, but the actual DEB procedure cannot be established from the available content. [README.md:120-124]()

Sources: [README.md:120-124]()

### RPM

The supplied excerpts do not include RPM specifications or installation scripts. Consequently, details such as RPM file placement, service setup, users, and permissions are not documented here. [README.md:120-124]()

Sources: [README.md:120-124]()

### MSI

The supplied excerpts do not show an MSI package, Windows installer, or Windows-specific installation flow. The visible architecture mapping covers macOS and Linux patterns only. [distribution/install.sh:149-173]()

Sources: [distribution/install.sh:149-173]()

## Manual Installation

The README points to a manual-installation documentation page, but the page contents and manual extraction instructions are not included in the provided excerpts. The installer does establish the archive naming convention and shows how it extracts the downloaded tarball; those are the only manual-installation-adjacent mechanics documented by the available implementation. [README.md:120-124]()[distribution/install.sh:175-192]()

Sources: [README.md:120-124]()[distribution/install.sh:175-192]()

## Version Management

The installer defaults `VECTOR_VERSION` to `0.62.0` when the environment variable is unset or empty, then strips a leading `v` so either a bare release number or a tag-style value can be used. The website’s versions metadata also lists `0.62.0` first. [distribution/install.sh:13-16]()[website/cue/reference/versions.cue:3-6]()

The normalized version is incorporated into `PACKAGE_URL` and the archive filename. The exact downloaded path therefore depends on the chosen version, the package-root override, and the mapped archive architecture. [distribution/install.sh:18-21]()[distribution/install.sh:175-180]()

Sources: [distribution/install.sh:13-21]()[distribution/install.sh:175-180]()[website/cue/reference/versions.cue:3-6]()

## Implementation Details

### Installer entities and responsibilities

**Diagram: installer terminology mapped to implementation symbols**

```mermaid
flowchart LR
    Purpose["Select and install a prebuilt Vector binary"] --> Script["distribution/install.sh"]
    Script --> Entrypoint["main()"]
    Entrypoint --> Header["header()"]
    Entrypoint --> Usage["usage()"]
    Entrypoint --> ArchiveFunction["install_from_archive()"]
    ArchiveFunction --> ArchFunction["get_architecture()"]
    ArchFunction --> Result["RETVAL"]
    Result --> ArchMap["_archive_arch"]
    ArchMap --> PackageURL["PACKAGE_URL"]
    PackageURL --> Downloader["downloader"]
    Downloader --> ArchiveFile["_file"]
    ArchiveFile --> Tar["tar -xzf"]
    Tar --> Prefix["prefix"]
```

Sources: [distribution/install.sh:21-61]()[distribution/install.sh:63-126]()[distribution/install.sh:128-212]()

### Required command checks

Before detecting the architecture, `install_from_archive()` calls `need_cmd` for utilities used in the shown extraction and file-copy paths, including `dirname`, `pwd`, `basename`, `cp`, `mktemp`, `mkdir`, `rm`, `rmdir`, `grep`, `tar`, `head`, and `sed`. [distribution/install.sh:128-141]()

Sources: [distribution/install.sh:128-141]()

---

# Page: Container Images

# Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/docker/alpine/Dockerfile](distribution/docker/alpine/Dockerfile)
- [distribution/docker/debian/Dockerfile](distribution/docker/debian/Dockerfile)
- [distribution/docker/distroless-libc/Dockerfile](distribution/docker/distroless-libc/Dockerfile)
- [distribution/docker/distroless-static/Dockerfile](distribution/docker/distroless-static/Dockerfile)
- [regression/Dockerfile](regression/Dockerfile)
- [scripts/environment/install-debian-build-deps.sh](scripts/environment/install-debian-build-deps.sh)

</details>



This page describes Vector’s Docker image variants, how their Dockerfiles select and package build artifacts, the architecture-specific handling visible in those Dockerfiles, and the separate image used for regression testing. The available files do not specify image-publishing workflows or multi-architecture manifest configuration. [distribution/docker/alpine/Dockerfile:1-33](), [distribution/docker/debian/Dockerfile:1-30](), [distribution/docker/distroless-libc/Dockerfile:1-35](), [distribution/docker/distroless-static/Dockerfile:1-26](), [regression/Dockerfile:1-37]()

Sources: [distribution/docker/alpine/Dockerfile:1-33](), [distribution/docker/debian/Dockerfile:1-30](), [distribution/docker/distroless-libc/Dockerfile:1-35](), [distribution/docker/distroless-static/Dockerfile:1-26](), [regression/Dockerfile:1-37]()

## Image Variants

The Dockerfiles define four image variants. Alpine and `distroless-static` consume musl tarballs; Debian and `distroless-libc` install Debian packages in a builder stage. Their runtime contents and entrypoints differ. [distribution/docker/alpine/Dockerfile:1-33](), [distribution/docker/debian/Dockerfile:1-30](), [distribution/docker/distroless-libc/Dockerfile:1-35](), [distribution/docker/distroless-static/Dockerfile:1-26]()

| Variant | Runtime base | Build input | Runtime details |
| :--- | :--- | :--- | :--- |
| **Alpine** | Pinned `alpine:3.24` | `vector-*-unknown-linux-musl*.tar.gz`; extracts an architecture-selected archive. | Installs `ca-certificates` and `tzdata`; copies binaries, an example config, and `/var/lib/vector`; entrypoint is `/usr/local/bin/vector`. [distribution/docker/alpine/Dockerfile:1-33]() |
| **Debian** | Pinned `debian:trixie-slim` | `vector_*.deb`, installed with `dpkg -i` in the builder stage. | Installs `ca-certificates`, `tzdata`, `systemd`, and `libsasl2-2`; copies Vector’s binary, documentation, shared data, configuration, and state directory; entrypoint is `/usr/bin/vector`. [distribution/docker/debian/Dockerfile:1-30]() |
| **Distroless-libc** | Pinned `gcr.io/distroless/cc-debian13` | `vector_*.deb`, installed with `dpkg -i` in the builder stage. | Copies the binary, documentation, shared data, configuration, state directory, and staged `libz`; entrypoint is `/usr/bin/vector`. [distribution/docker/distroless-libc/Dockerfile:1-35]() |
| **Distroless-static** | Pinned `gcr.io/distroless/static` | `vector-*-unknown-linux-musl*.tar.gz`; extracts an architecture-selected archive. | Copies binaries, an example config, and `/var/lib/vector`; entrypoint is `/usr/local/bin/vector`. [distribution/docker/distroless-static/Dockerfile:1-26]() |

Each Dockerfile adds Open Container Initiative image URL, source, and documentation labels, runs `vector --version` as a build-time smoke test, and sets the Vector executable as its entrypoint. The executable path varies by variant. [distribution/docker/alpine/Dockerfile:17-33](), [distribution/docker/debian/Dockerfile:12-30](), [distribution/docker/distroless-libc/Dockerfile:20-35](), [distribution/docker/distroless-static/Dockerfile:14-26]()

Sources: [distribution/docker/alpine/Dockerfile:1-33](), [distribution/docker/debian/Dockerfile:1-30](), [distribution/docker/distroless-libc/Dockerfile:1-35](), [distribution/docker/distroless-static/Dockerfile:1-26]()

### Implementation Details

Each production Dockerfile uses a builder stage to unpack or install the supplied Vector artifact, then copies selected files into the runtime stage. The Debian-based Dockerfiles use `dpkg -i` on an architecture-selected `.deb`; the Alpine-based Dockerfiles extract a musl tarball. [distribution/docker/debian/Dockerfile:1-8](), [distribution/docker/distroless-libc/Dockerfile:1-14](), [distribution/docker/alpine/Dockerfile:1-13](), [distribution/docker/distroless-static/Dockerfile:1-8]()

- **Alpine and `distroless-static`:** Both use Alpine as the builder base and extract the musl archive. Alpine’s Dockerfile reads `TARGETPLATFORM` and selects `arm` when the target is `linux/arm/v6`; otherwise it uses the architecture reported by `/etc/apk/arch`. The `distroless-static` Dockerfile selects the archive using `/etc/apk/arch` directly. [distribution/docker/alpine/Dockerfile:1-11](), [distribution/docker/distroless-static/Dockerfile:1-6]()
- **Debian and `distroless-libc`:** Both install the `.deb` whose filename matches `dpkg --print-architecture`. The Debian runtime installs additional packages, while `distroless-libc` copies the installed files into a Distroless runtime. [distribution/docker/debian/Dockerfile:1-25](), [distribution/docker/distroless-libc/Dockerfile:1-30]()
- **`distroless-libc` dynamic dependency:** Its builder locates `libz.so.1` through the installed `zlib1g` package and stages the resolved library path. The Dockerfile comments explain that `distroless/cc` does not include zlib and that Vector, via `rdkafka`, links against it dynamically. [distribution/docker/distroless-libc/Dockerfile:10-14]()
- **Runtime files:** Alpine and `distroless-static` copy the archive’s binaries and example configuration; Debian and `distroless-libc` copy files installed from the Debian package. [distribution/docker/alpine/Dockerfile:26-28](), [distribution/docker/distroless-static/Dockerfile:19-21](), [distribution/docker/debian/Dockerfile:21-25](), [distribution/docker/distroless-libc/Dockerfile:25-30]()

Sources: [distribution/docker/alpine/Dockerfile:1-13](), [distribution/docker/alpine/Dockerfile:26-33](), [distribution/docker/debian/Dockerfile:1-8](), [distribution/docker/debian/Dockerfile:21-30](), [distribution/docker/distroless-libc/Dockerfile:1-14](), [distribution/docker/distroless-libc/Dockerfile:25-35](), [distribution/docker/distroless-static/Dockerfile:1-8](), [distribution/docker/distroless-static/Dockerfile:19-26]()

## Multi-Architecture Support

The Dockerfiles select artifacts based on architecture information available during the build. The Debian variants match the package name against `dpkg --print-architecture`; the Alpine variants use an architecture in the musl archive name. Alpine additionally maps `linux/arm/v6` to `arm` to handle the difference between `TARGETPLATFORM` and the architecture reported by Alpine’s `/etc/apk/arch`. These files show architecture-aware artifact selection, but do not establish the supported architecture list or how image manifests are published. [distribution/docker/debian/Dockerfile:5-6](), [distribution/docker/distroless-libc/Dockerfile:5-6](), [distribution/docker/alpine/Dockerfile:5-11](), [distribution/docker/distroless-static/Dockerfile:5-6]()

### Build-Time Mapping

The diagram maps each Dockerfile’s artifact-selection mechanism to its runtime variant. The special `linux/arm/v6` handling applies to `distribution/docker/alpine/Dockerfile`; the provided `distroless-static` Dockerfile uses `/etc/apk/arch` without that special case. [distribution/docker/alpine/Dockerfile:5-11](), [distribution/docker/distroless-static/Dockerfile:5-6](), [distribution/docker/debian/Dockerfile:5-6](), [distribution/docker/distroless-libc/Dockerfile:5-6]()

**Diagram: Dockerfile artifact selection and runtime variants**

```mermaid
flowchart TD
    musl_tar["vector-*-unknown-linux-musl*.tar.gz"]
    deb["vector_*.deb"]
    alpine_arch["TARGETPLATFORM and /etc/apk/arch"]
    static_arch["/etc/apk/arch"]
    deb_arch["dpkg --print-architecture"]
    alpine_dockerfile["distribution/docker/alpine/Dockerfile"]
    static_dockerfile["distribution/docker/distroless-static/Dockerfile"]
    debian_dockerfile["distribution/docker/debian/Dockerfile"]
    libc_dockerfile["distribution/docker/distroless-libc/Dockerfile"]
    alpine_runtime["Alpine runtime"]
    static_runtime["gcr.io/distroless/static runtime"]
    debian_runtime["Debian runtime"]
    libc_runtime["gcr.io/distroless/cc-debian13 runtime"]

    musl_tar --> alpine_dockerfile
    alpine_arch --> alpine_dockerfile
    alpine_dockerfile --> alpine_runtime
    musl_tar --> static_dockerfile
    static_arch --> static_dockerfile
    static_dockerfile --> static_runtime
    deb --> debian_dockerfile
    deb_arch --> debian_dockerfile
    debian_dockerfile --> debian_runtime
    deb --> libc_dockerfile
    deb_arch --> libc_dockerfile
    libc_dockerfile --> libc_runtime
```

Sources: [distribution/docker/alpine/Dockerfile:5-11](), [distribution/docker/debian/Dockerfile:5-6](), [distribution/docker/distroless-libc/Dockerfile:5-6](), [distribution/docker/distroless-static/Dockerfile:5-6]()

### Architecture Selection in the Dockerfiles

This diagram connects the platform-selection inputs and named Dockerfile entities to the commands that choose artifacts. It distinguishes the Alpine arm/v6 special case from the other shown selectors. [distribution/docker/alpine/Dockerfile:5-11](), [distribution/docker/distroless-static/Dockerfile:5-6](), [distribution/docker/debian/Dockerfile:5-6](), [distribution/docker/distroless-libc/Dockerfile:5-6]()

**Diagram: Architecture inputs to artifact-selection commands**

```mermaid
flowchart LR
    target["TARGETPLATFORM"]
    apk_arch["/etc/apk/arch"]
    armv6["linux/arm/v6"]
    dpkg_arch["dpkg --print-architecture"]
    alpine_run["RUN ARCH=...; tar -xvf"]
    static_run["RUN tar -xvf ... /etc/apk/arch"]
    deb_run["RUN dpkg -i vector_*_...deb"]
    alpine_file["distribution/docker/alpine/Dockerfile"]
    static_file["distribution/docker/distroless-static/Dockerfile"]
    debian_file["distribution/docker/debian/Dockerfile"]
    libc_file["distribution/docker/distroless-libc/Dockerfile"]
    musl_input["vector-*-unknown-linux-musl*.tar.gz"]
    deb_input["vector_*.deb"]

    target --> alpine_run
    apk_arch --> alpine_run
    armv6 --> alpine_run
    alpine_file --> alpine_run
    alpine_run --> musl_input
    apk_arch --> static_run
    static_file --> static_run
    static_run --> musl_input
    dpkg_arch --> deb_run
    debian_file --> deb_run
    libc_file --> deb_run
    deb_run --> deb_input
```

Sources: [distribution/docker/alpine/Dockerfile:5-11](), [distribution/docker/distroless-static/Dockerfile:5-6](), [distribution/docker/debian/Dockerfile:5-6](), [distribution/docker/distroless-libc/Dockerfile:5-6]()

## Specialized Development and Testing Images

`regression/Dockerfile` defines a multi-stage image build for a regression-testing binary. Its builder installs Debian build dependencies, prepares the Rust toolchain and `protoc`, then compiles the `vector` binary in release mode. Its runtime stage installs required packages and copies that binary into a Debian image. [regression/Dockerfile:1-37]()

### Regression Testing Image

The regression Dockerfile’s builder starts from `rust:${RUST_VERSION}-slim-trixie`. It copies `scripts/environment/` so `prepare.sh` can source sibling scripts, installs build dependencies with `install-debian-build-deps.sh`, runs `prepare.sh --modules=rustup`, and installs `protoc`. [regression/Dockerfile:4-17]()

The build copies the repository into `/vector`, uses BuildKit cache mounts for Cargo registry, Git, and target directories, and invokes `cargo build --bin vector --release` under `mold`. It copies `target/release/vector` to `/vector/vector` for the runtime stage. [regression/Dockerfile:19-24]()

The final stage uses a pinned Debian Trixie slim image, installs `zlib1g`, `ca-certificates`, and `libsasl2-2`, copies the binary to `/usr/bin/vector`, and creates `/var/lib/vector` with mode `0777`. It smoke-tests `/usr/bin/vector --version` and sets that executable as the entrypoint. [regression/Dockerfile:29-37]()

`install-debian-build-deps.sh` supplies the builder’s Debian packages, including compiler and build tools, `clang`, `cmake`, `libssl-dev`, `libsasl2-dev`, `zlib1g-dev`, and `mold`. [scripts/environment/install-debian-build-deps.sh:4-22]()

Sources: [regression/Dockerfile:1-37](), [scripts/environment/install-debian-build-deps.sh:1-22]()

### Regression Build Flow

The diagram shows the named build inputs and stages in `regression/Dockerfile`. `install-debian-build-deps.sh` provides build dependencies; `prepare.sh` and `install-protoc.sh` prepare the builder; the release binary is copied into the target image. [regression/Dockerfile:7-24](), [regression/Dockerfile:29-37](), [scripts/environment/install-debian-build-deps.sh:4-22]()

**Diagram: Regression Docker build stages and data flow**

```mermaid
flowchart TD
    deps_script["scripts/environment/install-debian-build-deps.sh"]
    prepare_script["scripts/environment/prepare.sh"]
    protoc_script["scripts/environment/install-protoc.sh"]
    regression_file["regression/Dockerfile"]
    builder["rust:${RUST_VERSION}-slim-trixie builder"]
    cargo_build["cargo build --bin vector --release"]
    mold["/usr/bin/mold -run"]
    binary["/vector/vector"]
    target["debian:trixie-slim target"]
    runtime_packages["zlib1g, ca-certificates, libsasl2-2"]
    vector_path["/usr/bin/vector"]
    smoke["/usr/bin/vector --version"]

    deps_script --> builder
    prepare_script --> builder
    protoc_script --> builder
    regression_file --> builder
    builder --> mold
    mold --> cargo_build
    cargo_build --> binary
    regression_file --> target
    runtime_packages --> target
    binary --> vector_path
    target --> smoke
```

Sources: [regression/Dockerfile:7-24](), [regression/Dockerfile:29-37](), [scripts/environment/install-debian-build-deps.sh:4-22]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/kubernetes/vector-agent/README.md](distribution/kubernetes/vector-agent/README.md)
- [distribution/kubernetes/vector-agent/configmap.yaml](distribution/kubernetes/vector-agent/configmap.yaml)
- [distribution/kubernetes/vector-agent/daemonset.yaml](distribution/kubernetes/vector-agent/daemonset.yaml)
- [distribution/kubernetes/vector-agent/kustomization.yaml](distribution/kubernetes/vector-agent/kustomization.yaml)
- [distribution/kubernetes/vector-agent/rbac.yaml](distribution/kubernetes/vector-agent/rbac.yaml)
- [distribution/kubernetes/vector-agent/serviceaccount.yaml](distribution/kubernetes/vector-agent/serviceaccount.yaml)
- [distribution/kubernetes/vector-aggregator/README.md](distribution/kubernetes/vector-aggregator/README.md)
- [distribution/kubernetes/vector-aggregator/configmap.yaml](distribution/kubernetes/vector-aggregator/configmap.yaml)
- [distribution/kubernetes/vector-aggregator/kustomization.yaml](distribution/kubernetes/vector-aggregator/kustomization.yaml)
- [distribution/kubernetes/vector-aggregator/service-headless.yaml](distribution/kubernetes/vector-aggregator/service-headless.yaml)
- [distribution/kubernetes/vector-aggregator/service.yaml](distribution/kubernetes/vector-aggregator/service.yaml)
- [distribution/kubernetes/vector-aggregator/serviceaccount.yaml](distribution/kubernetes/vector-aggregator/serviceaccount.yaml)
- [distribution/kubernetes/vector-aggregator/statefulset.yaml](distribution/kubernetes/vector-aggregator/statefulset.yaml)
- [distribution/kubernetes/vector-stateless-aggregator/README.md](distribution/kubernetes/vector-stateless-aggregator/README.md)
- [distribution/kubernetes/vector-stateless-aggregator/configmap.yaml](distribution/kubernetes/vector-stateless-aggregator/configmap.yaml)
- [distribution/kubernetes/vector-stateless-aggregator/deployment.yaml](distribution/kubernetes/vector-stateless-aggregator/deployment.yaml)
- [distribution/kubernetes/vector-stateless-aggregator/service-headless.yaml](distribution/kubernetes/vector-stateless-aggregator/service-headless.yaml)
- [distribution/kubernetes/vector-stateless-aggregator/service.yaml](distribution/kubernetes/vector-stateless-aggregator/service.yaml)
- [website/.hugo_build.lock](website/.hugo_build.lock)
- [website/content/en/blog/kubernetes-integration.md](website/content/en/blog/kubernetes-integration.md)
- [website/content/en/docs/administration/management.md](website/content/en/docs/administration/management.md)
- [website/content/en/docs/setup/deployment/roles.md](website/content/en/docs/setup/deployment/roles.md)
- [website/content/en/docs/setup/installation/package-managers/helm.md](website/content/en/docs/setup/installation/package-managers/helm.md)
- [website/content/en/docs/setup/installation/platforms/kubernetes.md](website/content/en/docs/setup/installation/platforms/kubernetes.md)
- [website/cue/reference/administration/interfaces/helm3.cue](website/cue/reference/administration/interfaces/helm3.cue)
- [website/cue/reference/administration/roles/aggregator.cue](website/cue/reference/administration/roles/aggregator.cue)
- [website/cue/reference/services/kubernetes.cue](website/cue/reference/services/kubernetes.cue)

</details>



This document details Vector's Kubernetes deployment architecture, covering three deployment patterns (Agent, Aggregator, Stateless-Aggregator), their Kubernetes resource definitions, RBAC configuration, networking setup, host volume mounts, and Helm chart integration. All manifests are located in `distribution/kubernetes/` and are auto-generated from the upstream Helm chart.

Sources:
[distribution/kubernetes/vector-agent/README.md:1-9]()
[distribution/kubernetes/vector-aggregator/README.md:1-7]()
[distribution/kubernetes/vector-stateless-aggregator/README.md:1-7]()

## Deployment Patterns

Vector provides three Kubernetes deployment patterns, each implemented with specific Kubernetes workload controllers and component labels:

| Pattern | Kubernetes Resource | Component Label | Purpose |
|---------|---------------------|-----------------|---------|
| **Agent** | `DaemonSet` | `app.kubernetes.io/component: agent` | Node-level log and metric collection via `kubernetes_logs` and `host_metrics` sources |
| **Aggregator** | `StatefulSet` | `app.kubernetes.io/component: aggregator` | Centralized data aggregation with stable network identity and disk persistence |
| **Stateless-Aggregator** | `Deployment` | `app.kubernetes.io/component: stateless-aggregator` | Load-balanced aggregation without state management requirements |

All deployments utilize the `docker.io/timberio/vector:0.62.0-distroless-libc` container image variant by default.

Sources:
[distribution/kubernetes/vector-agent/rbac.yaml:12-13]()
[distribution/kubernetes/vector-aggregator/service.yaml:11-12]()
[distribution/kubernetes/vector-stateless-aggregator/service.yaml:11-12]()
[distribution/kubernetes/vector-agent/daemonset.yaml:4-33]()

### Deployment Architecture and Code Mapping

The following diagram bridges natural language deployment roles to their concrete manifest file paths and code entity configurations within the repository structure.

Title: "Vector Kubernetes Architecture and Entity Mapping"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Deployment Roles"]
        AgentRole["Vector Agent Role"]
        AggregatorRole["Vector Aggregator Role"]
        StatelessRole["Vector Stateless Aggregator Role"]
    end

    subgraph CodeEntitySpace["Manifest and Config Entity Paths"]
        AgentManifest["distribution/kubernetes/vector-agent/daemonset.yaml"]
        AgentConfig["distribution/kubernetes/vector-agent/configmap.yaml"]
        AggManifest["distribution/kubernetes/vector-aggregator/statefulset.yaml"]
        AggConfig["distribution/kubernetes/vector-aggregator/configmap.yaml"]
        StatelessManifest["distribution/kubernetes/vector-stateless-aggregator/deployment.yaml"]
        StatelessConfig["distribution/kubernetes/vector-stateless-aggregator/configmap.yaml"]
    end

    AgentRole -->|implemented by| AgentManifest
    AgentRole -->|uses configuration| AgentConfig
    AggregatorRole -->|implemented by| AggManifest
    AggregatorRole -->|uses configuration| AggConfig
    StatelessRole -->|implemented by| StatelessManifest
    StatelessRole -->|uses configuration| StatelessConfig
```

Sources:
[distribution/kubernetes/vector-agent/daemonset.yaml:1-104]()
[distribution/kubernetes/vector-agent/configmap.yaml:1-42]()
[distribution/kubernetes/vector-aggregator/configmap.yaml:1-55]()

### Data Flow Topology

```mermaid
graph TB
    subgraph K8sCluster["Kubernetes Cluster"]
        subgraph Node1["Node 1"]
            AgentPod1["DaemonSet Pod: vector<br/>component=agent<br/>kubernetes_logs source<br/>host_metrics source"]
        end
        
        subgraph Node2["Node 2"]
            AgentPod2["DaemonSet Pod: vector<br/>component=agent<br/>kubernetes_logs source<br/>host_metrics source"]
        end
        
        subgraph NodeN["Node N"]
            AgentPodN["DaemonSet Pod: vector<br/>component=agent<br/>kubernetes_logs source<br/>host_metrics source"]
        end
        
        subgraph AggregatorPods["Aggregator Pods"]
            AggPod["StatefulSet Pod: vector-0<br/>component=aggregator<br/>serviceName: vector-headless"]
        end
        
        AgentPod1 -->|"vector source :6000"| VectorSvc["Service: vector<br/>ClusterIP"]
        AgentPod2 -->|"vector source :6000"| VectorSvc
        AgentPodN -->|"vector source :6000"| VectorSvc
        
        VectorSvc --> AggPod
        
        AggPod -->|"stdout / export sink"| ExtSystems["External Observability<br/>Platforms"]
    end
    
    ExternalClients["External Data Sources<br/>Datadog :8282<br/>Fluent :24224<br/>Logstash :5044<br/>etc."] -->|"protocol sources"| VectorSvc
```

Sources:
[distribution/kubernetes/vector-aggregator/service.yaml:1-44]()
[distribution/kubernetes/vector-aggregator/configmap.yaml:19-45]()
[distribution/kubernetes/vector-agent/daemonset.yaml:20-27]()

## Kubernetes Resource Structure

Each Vector deployment pattern relies on distinct Kubernetes resource objects.

### Vector Agent Resources

The Agent role runs on every node via a `DaemonSet`. It requires elevated RBAC permissions to interact with the Kubernetes API for pod and node discovery.

Title: "Agent Resource Relationship Diagram"
```mermaid
graph TB
    subgraph AgentResources["Agent Resource Definitions"]
        DaemonSet["DaemonSet<br/>metadata.name: vector<br/>metadata.namespace: default"]
        ConfigMap["ConfigMap<br/>metadata.name: vector<br/>data.agent.yaml"]
        ServiceAccount["ServiceAccount<br/>metadata.name: vector<br/>automountServiceAccountToken: true"]
        ClusterRole["ClusterRole<br/>metadata.name: vector<br/>rules: list/watch pods,nodes,namespaces"]
        ClusterRoleBinding["ClusterRoleBinding<br/>metadata.name: vector<br/>roleRef: ClusterRole/vector<br/>subjects: ServiceAccount/vector"]
    end
    
    DaemonSet -.->|"uses"| ServiceAccount
    DaemonSet -.->|"uses"| ConfigMap
    ClusterRoleBinding -->|"subjects[0].name"| ServiceAccount
    ClusterRoleBinding -->|"roleRef.name"| ClusterRole
    
    DaemonSet -->|"creates"| AgentPods["Agent Pods<br/>labels.component: agent"]
```

**Host Volume Mounts:**
The Agent daemonset mounts specific host paths for log ingestion and host metrics collection:
* `/var/log/` mounted to `/var/log/` (read-only) [distribution/kubernetes/vector-agent/daemonset.yaml:71-73]()
* `/var/lib/` mounted to `/var/lib/` (read-only) [distribution/kubernetes/vector-agent/daemonset.yaml:74-76]()
* `/proc` mounted to `/host/proc` (read-only) [distribution/kubernetes/vector-agent/daemonset.yaml:77-79]()
* `/sys` mounted to `/host/sys` (read-only) [distribution/kubernetes/vector-agent/daemonset.yaml:80-82]()
* Host path `/var/lib/vector` mounted to `/vector-data-dir` for persistent buffer data storage [distribution/kubernetes/vector-agent/daemonset.yaml:66-67,91-92]()

Sources:
[distribution/kubernetes/vector-agent/rbac.yaml:5-42]()
[distribution/kubernetes/vector-agent/serviceaccount.yaml:3-13]()
[distribution/kubernetes/vector-agent/daemonset.yaml:65-104]()

### Vector Aggregator Resources

The Aggregator role uses a `StatefulSet` (or `Deployment` for the stateless variant) combined with `Service` and `ConfigMap` definitions.

Title: "Aggregator Resource Topology"
```mermaid
graph TB
    subgraph AggregatorResources["Aggregator Resource Definitions"]
        StatefulSet["StatefulSet / Deployment<br/>metadata.name: vector<br/>labels.component: aggregator"]
        ConfigMap["ConfigMap<br/>metadata.name: vector<br/>data.aggregator.yaml"]
        ServiceAccount["ServiceAccount<br/>metadata.name: vector<br/>automountServiceAccountToken: true"]
        Service["Service<br/>metadata.name: vector<br/>spec.type: ClusterIP<br/>8 ports defined"]
        HeadlessService["Service<br/>metadata.name: vector-headless<br/>spec.clusterIP: None"]
    end
    
    StatefulSet -.->|"uses"| ServiceAccount
    StatefulSet -.->|"uses"| ConfigMap
    Service -->|"spec.selector"| AggPods["Aggregator Pods<br/>labels.component: aggregator"]
    HeadlessService -->|"spec.selector"| AggPods
```

Sources:
[distribution/kubernetes/vector-aggregator/configmap.yaml:3-55]()
[distribution/kubernetes/vector-aggregator/service.yaml:3-44]()
[distribution/kubernetes/vector-aggregator/service-headless.yaml:3-45]()
[distribution/kubernetes/vector-stateless-aggregator/service.yaml:3-44]()

## Configuration Details

### ConfigMap-based Configuration
Vector instances load their topology definitions from `ConfigMap` resources mounted into `/etc/vector/` [distribution/kubernetes/vector-agent/daemonset.yaml:68-70]().

**Agent Configuration (`agent.yaml`):**
* `kubernetes_logs`: Ingests container logs from the node [distribution/kubernetes/vector-agent/configmap.yaml:20-21]().
* `host_metrics`: Collects node-level hardware and OS metrics [distribution/kubernetes/vector-agent/configmap.yaml:22-30]().
* `internal_metrics`: Emits Vector internal telemetry [distribution/kubernetes/vector-agent/configmap.yaml:31-32]().

**Aggregator Configuration (`aggregator.yaml`):**
The Aggregator serves as an upstream ingestion gateway supporting multiple data collection protocols:

| Source ID | Type | Address | Purpose |
|-----------|------|---------|---------|
| `datadog_agent` | `datadog_agent` | `0.0.0.0:8282` | Receives Datadog Agent payloads [distribution/kubernetes/vector-aggregator/configmap.yaml:20-22]() |
| `fluent` | `fluent` | `0.0.0.0:24224` | Receives Fluent forward protocol [distribution/kubernetes/vector-aggregator/configmap.yaml:23-25]() |
| `logstash` | `logstash` | `0.0.0.0:5044` | Receives Logstash beats protocol [distribution/kubernetes/vector-aggregator/configmap.yaml:28-30]() |
| `splunk_hec` | `splunk_hec` | `0.0.0.0:8080` | Receives Splunk HEC events [distribution/kubernetes/vector-aggregator/configmap.yaml:31-33]() |
| `statsd` | `statsd` | `0.0.0.0:8125` | Receives StatsD metrics over TCP [distribution/kubernetes/vector-aggregator/configmap.yaml:34-37]() |
| `syslog` | `syslog` | `0.0.0.0:9000` | Receives Syslog streams over TCP [distribution/kubernetes/vector-aggregator/configmap.yaml:38-41]() |
| `vector` | `vector` | `0.0.0.0:6000` | Receives Vector-to-Vector protocol v2 [distribution/kubernetes/vector-aggregator/configmap.yaml:42-45]() |

Sources:
[distribution/kubernetes/vector-agent/configmap.yaml:14-42]()
[distribution/kubernetes/vector-aggregator/configmap.yaml:14-55]()

## Networking Configuration

Vector exposes ingestion ports via Kubernetes `Service` objects for both agent-to-aggregator and external data ingress.

### Service Types

1. **ClusterIP Service (`vector`)**
   Provides a stable virtual IP address that load-balances incoming traffic across all matching pod replicas [distribution/kubernetes/vector-aggregator/service.yaml:44]().
2. **Headless Service (`vector-headless`)**
   Configured with `clusterIP: None` to provide DNS A records pointing directly to individual pod IPs [distribution/kubernetes/vector-aggregator/service-headless.yaml:15-15](). Used for stateful clustering and direct peer routing.

### Service Port Mappings

| Port Name | Port Number | Protocol | Purpose |
|-----------|-------------|----------|---------|
| `datadog-agent` | 8282 | TCP | Datadog Agent ingestion |
| `fluent` | 24224 | TCP | Fluent forward protocol |
| `logstash` | 5044 | TCP | Logstash beats protocol |
| `splunk-hec` | 8080 | TCP | Splunk HTTP Event Collector |
| `statsd` | 8125 | TCP | StatsD metrics ingestion |
| `syslog` | 9000 | TCP | Syslog ingestion |
| `vector` | 6000 | TCP | Vector-to-Vector protocol v2 |
| `prom-exporter` | 9090 | TCP | Prometheus metrics scraping endpoint |

Sources:
[distribution/kubernetes/vector-aggregator/service.yaml:15-39]()
[distribution/kubernetes/vector-stateless-aggregator/service.yaml:15-39]()

## RBAC Permissions

Vector requires specific RBAC rules to query the Kubernetes API server for pod metadata enrichment.

### ClusterRole Definition
The `ClusterRole` grants read-only `list` and `watch` permissions over core cluster resources:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: vector
rules:
  - apiGroups: [""]
    resources:
      - namespaces
      - nodes
      - pods
    verbs:
      - list
      - watch
```

These API capabilities are consumed by the `kubernetes_logs` source to automatically tag log events with pod metadata, namespace labels, and node details.

Sources:
[distribution/kubernetes/vector-agent/rbac.yaml:5-23]()

## Helm Chart Usage and Manifest Generation

The Kubernetes resource manifests in `distribution/kubernetes/` are generated from the official `vector/vector` Helm chart via `make generate-kubernetes-manifests`.

### Role Configuration via Helm Values
The deployment topology is parameterized by the `role` value in the Helm chart:
* **Agent**: Configured via `role: Agent` with `service.enabled: false` [distribution/kubernetes/vector-agent/README.md:6-8]().
* **Stateless-Aggregator**: Configured via `role: Stateless-Aggregator` [distribution/kubernetes/vector-stateless-aggregator/README.md:6-6]().
* **Aggregator**: Default stateful set deployment configuration.

### Downward API Environment Variables
The Agent `DaemonSet` injects runtime metadata into Vector container processes using the Kubernetes Downward API:
* `VECTOR_SELF_NODE_NAME`: Binds to `spec.nodeName` [distribution/kubernetes/vector-agent/daemonset.yaml:41-44]()
* `VECTOR_SELF_POD_NAME`: Binds to `metadata.name` [distribution/kubernetes/vector-agent/daemonset.yaml:45-48]()
* `VECTOR_SELF_POD_NAMESPACE`: Binds to `metadata.namespace` [distribution/kubernetes/vector-agent/daemonset.yaml:49-52]()
* `PROCFS_ROOT`: Set to `/host/proc` for host metrics extraction [distribution/kubernetes/vector-agent/daemonset.yaml:53-54]()
* `SYSFS_ROOT`: Set to `/host/sys` [distribution/kubernetes/vector-agent/daemonset.yaml:55-56]()

Sources:
[distribution/kubernetes/vector-agent/README.md:1-9]()
[distribution/kubernetes/vector-stateless-aggregator/README.md:1-7]()
[distribution/kubernetes/vector-agent/daemonset.yaml:38-56]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [changelog.d/README.md](changelog.d/README.md)
- [vdev/src/commands/build/component_docs/schema_enum.rs](vdev/src/commands/build/component_docs/schema_enum.rs)
- [vdev/src/commands/build/debian_maintainer_scripts.rs](vdev/src/commands/build/debian_maintainer_scripts.rs)
- [vdev/src/commands/build/manifests.rs](vdev/src/commands/build/manifests.rs)
- [vdev/src/commands/changelog/mod.rs](vdev/src/commands/changelog/mod.rs)
- [vdev/src/commands/check/changelog_fragments.rs](vdev/src/commands/check/changelog_fragments.rs)
- [vdev/src/commands/check/events.rs](vdev/src/commands/check/events.rs)
- [vdev/src/commands/style.rs](vdev/src/commands/style.rs)
- [vdev/tests/changelog_fragments.rs](vdev/tests/changelog_fragments.rs)

</details>



This page summarizes Vector’s development workflow and how local checks, tests, CI, release preparation, and contribution conventions fit together. It is a parent page; follow the linked child pages for detailed procedures.

## Development workflow

Contributors make changes on a branch and submit them as pull requests. The contribution guide recommends small, focused commits and asks contributors proposing large or breaking changes to discuss them in an issue first. Pull requests describe the change, testing performed, and whether it affects users; user-facing changes generally need a changelog fragment or a deprecation notice. [CONTRIBUTING.md:44-56](), [CONTRIBUTING.md:102-118](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [changelog.d/README.md:45-54]()

**Development workflow: contribution guidance and validation**

```mermaid
flowchart LR
    Issue["Issue for large or breaking changes"] --> Branch["Branch and focused commits"]
    Branch --> Changes["Implement and test changes"]
    Changes --> PR["Pull request"]
    PR --> Review["Review and CI"]
    PR --> Notes["Changelog fragment or deprecation notice"]
    Notes --> Validate["vdev check changelog-fragments"]
    Validate --> Review
```

Sources: [CONTRIBUTING.md:44-56](), [CONTRIBUTING.md:102-118](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [changelog.d/README.md:25-37](), [vdev/src/commands/check/changelog_fragments.rs:32-89]()

For an overview of the local environment and developer tools, see [Environment Setup](#8.1).

## Testing and validation

Testing and validation span local checks, automated CI, and component-specific tests. The contributor guide requires tests for new sources, sinks, and transforms, with integration tests especially important when an integration talks to an external service. It also calls for instrumentation and documentation for new components. [CONTRIBUTING.md:58-92]()

The repository includes `vdev check changelog-fragments`, which checks for an appropriate new changelog fragment or deprecation announcement and validates touched fragments. `vdev check events` provides another validation path: it inspects internal-event and tracing definitions against instrumentation rules. [vdev/src/commands/check/changelog_fragments.rs:19-30](), [vdev/src/commands/check/changelog_fragments.rs:43-89](), [vdev/src/commands/check/events.rs:1-5]()

**Validation paths: contributor changes to repository checks**

```mermaid
flowchart LR
    ComponentChange["New source, sink, or transform"] --> ComponentTests["Tests and integration tests"]
    ComponentChange --> Instrumentation["Instrumentation"]
    ComponentChange --> ComponentDocs["Component documentation"]
    PRChange["Pull request changes"] --> ChangelogCheck["vdev check changelog-fragments"]
    PRChange --> EventCheck["vdev check events"]
    ComponentTests --> PRReview["Pull request review"]
    Instrumentation --> EventCheck
    ComponentDocs --> PRReview
    ChangelogCheck --> PRReview
    EventCheck --> PRReview
```

Sources: [CONTRIBUTING.md:58-92](), [vdev/src/commands/check/changelog_fragments.rs:19-30](), [vdev/src/commands/check/events.rs:1-5]()

For test types and infrastructure, see [Testing Infrastructure](#8.2).

## CI/CD pipeline

CI participates in contribution validation. The contribution guide notes that adding integration tests can require updating integration workflow matrices and change-detection filters. Changelog requirements are also enforced: a pull request needs a new changelog fragment or a qualifying deprecation announcement, unless the change is marked as not requiring a user-facing entry. [CONTRIBUTING.md:93-99](), [changelog.d/README.md:64-74]()

For workflow details, including CI checks and security scanning, see [CI/CD Pipeline](#8.3).

## Build and release

Changelog fragments provide release input: during a release, fragments are organized into release data, and the repository provides `vdev` commands to scaffold and validate them. This page does not detail the project’s platform build or artifact-publishing process. [changelog.d/README.md:25-37](), [changelog.d/README.md:56-62](), [vdev/src/commands/changelog/mod.rs:17-20]()

For build targets, packaging, distribution, and release procedures, see [Build and Release](#8.4).

## Dependency management

Dependency and license policies are part of the development workflow, but the details of dependency updates, license checks, and schema management are covered separately.

For details, see [Dependency Management](#8.5).

Sources: [CONTRIBUTING.md:27-28]()

## Contributing and RFC process

The contribution guide describes the branch and pull-request workflow. For a new source, sink, or transform, it asks contributors to discuss the proposal when needed and consider whether existing components can meet the use case, the integration’s demand and maintenance burden, and how it will be tested. New components should include tests, instrumentation, and documentation. [CONTRIBUTING.md:44-56](), [CONTRIBUTING.md:58-92]()

The pull-request template asks for a summary, references, testing details, and an assessment of user-facing changes. Changelog fragments are used for user-observable changes; deprecation announcements use `deprecation.d/`. [`.github/PULL_REQUEST_TEMPLATE.md:1-21`](), [changelog.d/README.md:45-54]()

For contribution conventions, changelog and deprecation fragments, code style, and the RFC process, see [Contributing and RFC Process](#8.6).

Sources: [CONTRIBUTING.md:44-92](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [changelog.d/README.md:45-54]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/vdev_publish.yml](.github/workflows/vdev_publish.yml)
- [.gitignore](.gitignore)
- [agents/skills/vector-components-maturity-eval/SKILL.md](agents/skills/vector-components-maturity-eval/SKILL.md)
- [docs/DEVELOPING.md](docs/DEVELOPING.md)
- [lib/codecs/benches/codecs/newline_bytes.rs](lib/codecs/benches/codecs/newline_bytes.rs)
- [lib/codecs/src/encoding/format/syslog.rs](lib/codecs/src/encoding/format/syslog.rs)
- [lib/opentelemetry-proto/src/typed_trace/convert/decode.rs](lib/opentelemetry-proto/src/typed_trace/convert/decode.rs)
- [lib/opentelemetry-proto/src/typed_trace/convert/synthesize.rs](lib/opentelemetry-proto/src/typed_trace/convert/synthesize.rs)
- [lib/opentelemetry-proto/src/typed_trace/tests.rs](lib/opentelemetry-proto/src/typed_trace/tests.rs)
- [scripts/environment/npm-tools/package-lock.json](scripts/environment/npm-tools/package-lock.json)
- [scripts/environment/npm-tools/package.json](scripts/environment/npm-tools/package.json)
- [scripts/environment/prepare.sh](scripts/environment/prepare.sh)
- [vdev/README.md](vdev/README.md)
- [vdev/src/commands/build/vector.rs](vdev/src/commands/build/vector.rs)
- [vdev/src/commands/check/rust.rs](vdev/src/commands/check/rust.rs)
- [vdev/src/commands/compose_tests/run.rs](vdev/src/commands/compose_tests/run.rs)
- [vdev/src/commands/crate_versions.rs](vdev/src/commands/crate_versions.rs)
- [vdev/src/commands/e2e/run.rs](vdev/src/commands/e2e/run.rs)
- [vdev/src/commands/integration/run.rs](vdev/src/commands/integration/run.rs)

</details>



This document covers setting up the development environment for building, testing, and working with Vector. It explains the Makefile-based environment abstraction, the `vdev` CLI tool, Docker-based development environments, and modular platform bootstrap scripts (`scripts/environment/prepare.sh`).

For information about the CI/CD pipeline that uses these environments, see [8.3](). For cross-compilation and release builds, see [8.4]().

---

## Overview

Vector provides two primary approaches for development environment setup:

1. **Local Development**: Direct installation of dependencies and tools on the host machine using platform-specific bootstrap scripts and `prepare.sh` [scripts/environment/prepare.sh:1-60]().
2. **Containerized Development**: Using Docker/Podman with pre-configured development containers to ensure environment parity across different machines [docs/DEVELOPING.md:40-75]().

The environment setup is orchestrated through:
- **Makefile**: Central environment abstraction and task execution [docs/DEVELOPING.md:127-133]().
- **vdev CLI**: Development task automation tool implemented as a Rust package under `vdev/` [vdev/README.md:1-10]().
- **Bootstrap Scripts**: Platform-specific dependency installation and version pinning (`scripts/environment/prepare.sh`) [scripts/environment/prepare.sh:1-22]().
- **Cargo Configuration**: Global flags, linker overrides, and cargo aliases (`.cargo/config.toml`) [.cargo/config.toml:1-48]().

---

## Environment Architecture and Bootstrap

The bootstrap process relies on `scripts/environment/prepare.sh` to install pinned versions of Rust tooling, cargo extensions, and Node.js-based quality tools. CI environments execute a companion composite GitHub Action (`.github/actions/setup/action.yml`) to provision the runner.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Bootstrap["Modular Preparation Script"]
        CIAction["CI Composite Setup Action"]
    end

    subgraph "Code Entity Space"
        PrepareSh["scripts/environment/prepare.sh"]
        EnsureToolchain["ensure_active_toolchain_is_installed()"]
        InstallTool["maybe_install_cargo_tool()"]
        ActionYaml[".github/actions/setup/action.yml"]
    end

    Bootstrap --> PrepareSh
    PrepareSh --> EnsureToolchain
    PrepareSh --> InstallTool
    CIAction --> ActionYaml
    ActionYaml --> PrepareSh
```

The script defines explicit tool versions to keep CI and local development synchronized [scripts/environment/prepare.sh:6-21]:
- `CARGO_DEB_VERSION`: `3.6.2` [scripts/environment/prepare.sh:7]()
- `CROSS_VERSION`: `0.2.5` [scripts/environment/prepare.sh:8]()
- `CARGO_NEXTEST_VERSION`: `0.9.152` [scripts/environment/prepare.sh:9]()
- `CARGO_DENY_VERSION`: `0.20.2` [scripts/environment/prepare.sh:10]()
- `CUE_VERSION`: `0.17.1` [scripts/environment/prepare.sh:16]()
- `MOLD_VERSION`: `2.40.4` [scripts/environment/prepare.sh:17]()

Sources: [scripts/environment/prepare.sh:1-42](), [.github/actions/setup/action.yml:1-96]()

---

## Makefile and Cargo Environment Abstraction

Vector includes a root `Makefile` and cargo configuration (`.cargo/config.toml`) that establish environment variables, target flags, and aliases [docs/DEVELOPING.md:127-133](), [.cargo/config.toml:1-24]().

Key configuration behaviors established in `.cargo/config.toml`:
- **Cargo Alias**: The `vdev` CLI is aliased for immediate invocation via `cargo vdev` [.cargo/config.toml:1-2]().
- **Memory Allocation**: Jemalloc is configured to assume 64KB pages (`JEMALLOC_SYS_WITH_LG_PAGE = "16"`) for cross-architecture compatibility [.cargo/config.toml:4-9]().
- **Deterministic Builds**: `ZERO_AR_DATE = "1"` and `SOURCE_DATE_EPOCH = "0"` ensure static archives and vendored C dependencies (like OpenSSL and `librdkafka`) produce identical binary artifacts [.cargo/config.toml:10-16]().
- **Lint Enforcement**: Workspace-wide clippy lints deny `warnings`, `print_stdout`, `print_stderr`, and `dbg_macro` [.cargo/config.toml:18-24]().

Sources: [.cargo/config.toml:1-48](), [docs/DEVELOPING.md:127-133]()

---

## The `vdev` CLI Tool

The `vdev` CLI tool is Vector's unified development utility, implemented under `vdev/` [vdev/README.md:1-10](). It handles code checking, release preparation, CUE generation, coverage planning, and integration test execution.

```mermaid
graph TB
    subgraph "Natural Language Space"
        VdevCLI["vdev Development Utility"]
        RustCheck["Rust Code Checker"]
    end

    subgraph "Code Entity Space"
        CliStruct["vdev::commands::check::rust::Cli"]
        ToolEnum["vdev::commands::check::rust::Tool"]
        BuildArgs["Cli::build_args()"]
        ExecFn["Cli::exec()"]
    end

    VdevCLI --> CliStruct
    CliStruct --> ToolEnum
    CliStruct --> BuildArgs
    BuildArgs --> ExecFn
```

The `Cli` struct in `vdev/src/commands/check/rust.rs` configures workspace checks, feature flag selection, and automatic formatting fixes [vdev/src/commands/check/rust.rs:10-25](). The `build_args` method constructs cargo invocations with appropriate `--workspace`, `--all-targets`, and feature permutations [vdev/src/commands/check/rust.rs:34-65]().

Sources: [vdev/README.md:1-60](), [vdev/src/commands/check/rust.rs:1-97]()

---

## Docker-Based Development Environment and Coverage

Vector utilizes Docker and containerized toolchains for integration testing and complex CI workflows, such as cross-compilation and coverage consolidation [.github/workflows/coverage.yml:1-20]().

The coverage workflow uses `vdev build coverage` across three discrete phases managed by the `vdev` binary [vdev/README.md:75-103]():
- `plan`: Records the tested commit, workflow run ID, and expected environment report schemas [.github/workflows/coverage.yml:42-53]().
- `seal`: Normalizes source paths and records producer report checksums and provenance.
- `publish`: Validates the complete collection of LCOV reports before submitting them to Datadog or summary artifacts [.github/workflows/coverage.yml:115-121]().

Sources: [.github/workflows/coverage.yml:1-150](), [vdev/README.md:75-103]()

---

## Common Development Workflows

### 1. Initial Setup (Local)
```bash
# Install required Rust and npm tools matching CI configuration
bash scripts/environment/prepare.sh
```
[docs/DEVELOPING.md:67-71]()

### 2. Building and Checking Code
```bash
# Validate code compilation and lints across workspace
cargo vdev check rust
# Run unit tests via nextest
cargo test
```
[docs/DEVELOPING.md:80-92]()

### 3. Integration Testing
```bash
# Run integration test suites using Docker containers
cargo vdev integration run amqp
```
[docs/DEVELOPING.md:92-97]()

Sources: [docs/DEVELOPING.md:40-106](), [vdev/README.md:62-74]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/k8s-e2e-tests/src/lib.rs](lib/k8s-e2e-tests/src/lib.rs)
- [lib/k8s-e2e-tests/tests/vector-agent.rs](lib/k8s-e2e-tests/tests/vector-agent.rs)
- [lib/k8s-e2e-tests/tests/vector-aggregator.rs](lib/k8s-e2e-tests/tests/vector-aggregator.rs)
- [lib/k8s-e2e-tests/tests/vector-dd-agent-aggregator.rs](lib/k8s-e2e-tests/tests/vector-dd-agent-aggregator.rs)
- [lib/k8s-e2e-tests/tests/vector.rs](lib/k8s-e2e-tests/tests/vector.rs)
- [lib/k8s-test-framework/src/framework.rs](lib/k8s-test-framework/src/framework.rs)
- [lib/k8s-test-framework/src/interface.rs](lib/k8s-test-framework/src/interface.rs)
- [lib/k8s-test-framework/src/kubernetes_version.rs](lib/k8s-test-framework/src/kubernetes_version.rs)
- [lib/k8s-test-framework/src/lib.rs](lib/k8s-test-framework/src/lib.rs)
- [lib/k8s-test-framework/src/pod.rs](lib/k8s-test-framework/src/pod.rs)
- [lib/k8s-test-framework/src/restart_rollout.rs](lib/k8s-test-framework/src/restart_rollout.rs)
- [lib/k8s-test-framework/src/vector.rs](lib/k8s-test-framework/src/vector.rs)
- [scripts/ci-setup-minikube.sh](scripts/ci-setup-minikube.sh)
- [scripts/deploy-chart-test.sh](scripts/deploy-chart-test.sh)
- [src/components/validation/mod.rs](src/components/validation/mod.rs)
- [src/components/validation/resources/event.rs](src/components/validation/resources/event.rs)
- [src/components/validation/resources/http.rs](src/components/validation/resources/http.rs)
- [src/components/validation/resources/mod.rs](src/components/validation/resources/mod.rs)
- [src/components/validation/runner/config.rs](src/components/validation/runner/config.rs)
- [src/components/validation/runner/io.rs](src/components/validation/runner/io.rs)
- [src/components/validation/runner/mod.rs](src/components/validation/runner/mod.rs)
- [src/components/validation/runner/telemetry.rs](src/components/validation/runner/telemetry.rs)
- [src/components/validation/sync.rs](src/components/validation/sync.rs)
- [src/components/validation/util.rs](src/components/validation/util.rs)
- [src/components/validation/validators/component_spec/mod.rs](src/components/validation/validators/component_spec/mod.rs)
- [src/components/validation/validators/mod.rs](src/components/validation/validators/mod.rs)
- [tests/e2e/Dockerfile](tests/e2e/Dockerfile)
- [tests/validation/components/sinks/http.yaml](tests/validation/components/sinks/http.yaml)
- [tests/validation/components/sources/http_client.yaml](tests/validation/components/sources/http_client.yaml)
- [tests/validation/components/sources/http_server.yaml](tests/validation/components/sources/http_server.yaml)
- [vdev/src/commands/compose_tests/show.rs](vdev/src/commands/compose_tests/show.rs)
- [vdev/src/commands/compose_tests/start.rs](vdev/src/commands/compose_tests/start.rs)
- [vdev/src/commands/compose_tests/stop.rs](vdev/src/commands/compose_tests/stop.rs)
- [vdev/src/commands/compose_tests/test.rs](vdev/src/commands/compose_tests/test.rs)
- [vdev/src/commands/e2e/show.rs](vdev/src/commands/e2e/show.rs)
- [vdev/src/commands/e2e/start.rs](vdev/src/commands/e2e/start.rs)
- [vdev/src/commands/e2e/stop.rs](vdev/src/commands/e2e/stop.rs)
- [vdev/src/commands/e2e/test.rs](vdev/src/commands/e2e/test.rs)
- [vdev/src/commands/integration/show.rs](vdev/src/commands/integration/show.rs)
- [vdev/src/commands/integration/start.rs](vdev/src/commands/integration/start.rs)
- [vdev/src/commands/integration/stop.rs](vdev/src/commands/integration/stop.rs)
- [vdev/src/commands/integration/test.rs](vdev/src/commands/integration/test.rs)
- [vdev/src/commands/test.rs](vdev/src/commands/test.rs)
- [vdev/src/testing/build.rs](vdev/src/testing/build.rs)
- [vdev/src/testing/config.rs](vdev/src/testing/config.rs)
- [vdev/src/testing/integration.rs](vdev/src/testing/integration.rs)
- [vdev/src/testing/mod.rs](vdev/src/testing/mod.rs)
- [vdev/src/testing/runner.rs](vdev/src/testing/runner.rs)
- [website/content/en/blog/vector-remap-language.md](website/content/en/blog/vector-remap-language.md)
- [website/content/en/docs/reference/configuration/unit-tests.md](website/content/en/docs/reference/configuration/unit-tests.md)
- [website/content/en/docs/reference/vrl/errors.md](website/content/en/docs/reference/vrl/errors.md)
- [website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md](website/content/en/highlights/2022-10-04-0-25-0-upgrade-guide.md)
- [website/cue/reference/remap/concepts/assertions.cue](website/cue/reference/remap/concepts/assertions.cue)
- [website/cue/reference/remap/concepts/event.cue](website/cue/reference/remap/concepts/event.cue)
- [website/cue/reference/remap/errors/305_divide_by_zero_error.cue](website/cue/reference/remap/errors/305_divide_by_zero_error.cue)
- [website/cue/reference/remap/errors/651_unnecessary_error_coalescing_operation.cue](website/cue/reference/remap/errors/651_unnecessary_error_coalescing_operation.cue)
- [website/cue/reference/remap/expressions/assignment.cue](website/cue/reference/remap/expressions/assignment.cue)
- [website/cue/reference/remap/expressions/path.cue](website/cue/reference/remap/expressions/path.cue)
- [website/cue/reference/remap/features/high_quality_error_messages.cue](website/cue/reference/remap/features/high_quality_error_messages.cue)
- [website/cue/reference/remap/features/type_safety.cue](website/cue/reference/remap/features/type_safety.cue)
- [website/cue/reference/remap/literals/regular_expression.cue](website/cue/reference/remap/literals/regular_expression.cue)
- [website/cue/reference/remap/literals/string.cue](website/cue/reference/remap/literals/string.cue)
- [website/layouts/partials/admonition.html](website/layouts/partials/admonition.html)

</details>



## Purpose and Scope

Vector’s testing infrastructure includes Rust tests, configuration-level transform tests, containerized integration tests, Kubernetes end-to-end tests, component validation, and performance and fault-injection testing. This page describes the implementation details supported by the supplied code excerpts; details of Antithesis and Criterion configuration are not present in those excerpts. [vdev/src/testing/runner.rs:25-54](), [website/content/en/docs/reference/configuration/unit-tests.md:12-42](), [src/components/validation/mod.rs:38-46](), [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62]()

Sources: [vdev/src/testing/runner.rs:25-54](), [website/content/en/docs/reference/configuration/unit-tests.md:12-42](), [src/components/validation/mod.rs:38-46](), [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62]()

---

## Test Categories and Code Entities

Vector has test paths at different levels: `vdev` selects and runs Rust tests; configuration unit tests exercise configured transforms; component validation runs component cases through a validation runner; and K8s E2E tests exercise a deployed Vector instance in a cluster. The diagram maps these concepts to the implementation entities visible in the supplied files. [vdev/src/commands/test.rs:10-31](), [website/content/en/docs/reference/configuration/unit-tests.md:12-23](), [src/components/validation/mod.rs:74-81](), [src/components/validation/runner/mod.rs:170-190](), [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62]()

### Mapping Concepts to Code

**Diagram: Testing concepts mapped to code entities**

```mermaid
graph TB
    VDEV["vdev test<br/>commands/test.rs: Cli::exec"] --> LOCAL["LocalTestRunner<br/>testing/runner.rs: TestRunner"]
    LOCAL --> NEXT["cargo nextest<br/>workspace tests"]
    CONFIG["Vector configuration tests<br/>tests and expected outputs"] --> TRANSFORM["Transform under test<br/>insert_at / extract_from"]
    COMPONENT["Component compliance cases<br/>ValidationConfiguration"] --> RUNNER["Runner::from_configuration"]
    RUNNER --> TOPOLOGY["TopologyBuilder"]
    RUNNER --> VALIDATOR["Validator"]
    K8S["Kubernetes E2E<br/>default_agent"] --> FRAMEWORK["make_framework / Framework"]
    FRAMEWORK --> AGENT["Helm-deployed Vector Agent"]
    AGENT --> ASSERT["MARKER log and compliance metrics"]
```

Sources: [vdev/src/commands/test.rs:73-120](), [vdev/src/testing/runner.rs:71-81](), [website/content/en/docs/reference/configuration/unit-tests.md:12-19](), [src/components/validation/mod.rs:119-178](), [src/components/validation/runner/mod.rs:170-190](), [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62](), [lib/k8s-e2e-tests/tests/vector-agent.rs:71-85](), [lib/k8s-e2e-tests/tests/vector-agent.rs:147-172]()

---

## Integration Testing Infrastructure

`vdev int` exposes integration test execution through the integration command. Its `Cli::exec` delegates to `compose_tests::test::exec`, passing an integration name, optional environment, retry count, extra test arguments, and a coverage flag. The delegated implementation is in a file named in the supplied file list, but its contents were not supplied, so the internal Compose lifecycle is not detailed here. [vdev/src/commands/integration/test.rs:6-13](), [vdev/src/commands/integration/test.rs:16-33](), [vdev/src/commands/integration/test.rs:35-45]()

Integration and E2E suites use `ComposeTestConfig`. The config includes environment variables, a matrix of environment values, runner settings, Cargo features, optional test names and filters, paths, and additional arguments. `ComposeConfig` models services, volumes, and networks, while `ComposeService` represents service-level settings such as image, command, mounts, environment, dependencies, and health checks. The test configuration is loaded from YAML by `ComposeTestConfig::parse_file`; the directory constants identify `integration` and `e2e` test categories. [vdev/src/testing/config.rs:18-27](), [vdev/src/testing/config.rs:81-128](), [vdev/src/testing/config.rs:146-169](), [vdev/src/testing/config.rs:186-198]()

### Runner model and execution

The shared runner layer defines `TestRunner::test`, which receives outer and inner environments, additional arguments, and coverage options. `ContainerTestRunner` adds container identity, image, networking, Docker socket, volume, and lifecycle operations. Its `ensure_running` method starts an existing container, unpauses it, recreates unusable states, or builds and starts a missing runner. [vdev/src/testing/runner.rs:71-81](), [vdev/src/testing/runner.rs:91-100](), [vdev/src/testing/runner.rs:102-149]()

The container runner uses `cargo nextest run` with `--no-fail-fast` and `--no-default-features`; test compilation uses `cargo nextest run --no-run`. `build_tests` executes the build in the runner container and uses the shared target volume. The runner code also defines persistent volumes for Cargo artifacts and the target directory. [vdev/src/testing/runner.rs:19-38](), [vdev/src/testing/runner.rs:39-42](), [vdev/src/testing/runner.rs:151-194]()

```mermaid
sequenceDiagram
    participant CLI as "vdev int"
    participant INT as "integration::Cli::exec"
    participant COMPOSE as "compose_tests::test::exec"
    participant CONFIG as "ComposeTestConfig"
    participant RUNNER as "ContainerTestRunner"
    participant NEXT as "cargo nextest"

    CLI->>INT: "integration, environment, retries, args, coverage"
    INT->>COMPOSE: "exec(ComposeTestLocalConfig::integration(), ...)"
    COMPOSE->>CONFIG: "suite configuration"
    COMPOSE->>RUNNER: "ensure_running"
    RUNNER->>RUNNER: "build / create / start as needed"
    COMPOSE->>NEXT: "test execution in runner container"
    NEXT-->>COMPOSE: "test result"
```

Sources: [vdev/src/commands/integration/test.rs:35-45](), [vdev/src/testing/config.rs:146-169](), [vdev/src/testing/runner.rs:91-100](), [vdev/src/testing/runner.rs:131-149](), [vdev/src/testing/runner.rs:170-194]()

---

## Kubernetes E2E Tests

The K8s E2E tests use `k8s_test_framework` through helpers in `lib/k8s-e2e-tests`. `make_framework` constructs a `Framework` from the test interface in the environment. Namespace and Helm override helpers create per-test names; `helm_chart_repo` uses `HELM_CHART_REPO` when set and otherwise returns the default chart repository. [lib/k8s-e2e-tests/src/lib.rs:23-28](), [lib/k8s-e2e-tests/src/lib.rs:34-53](), [lib/k8s-e2e-tests/src/lib.rs:104-113]()

### `default_agent` flow

The `default_agent` test deploys Vector as an Agent using Helm values and waits for the Vector DaemonSet rollout. It forwards port 9090, waits for Vector’s started metric, creates a pod that prints `MARKER`, and reads logs from the Vector pod associated with the test pod. The test checks that the message is `MARKER`, that it appears only once, and that source-compliance metrics are present. [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62](), [lib/k8s-e2e-tests/tests/vector-agent.rs:71-112](), [lib/k8s-e2e-tests/tests/vector-agent.rs:114-169](), [lib/k8s-e2e-tests/tests/vector-agent.rs:171-178]()

**Diagram: `default_agent` deployment and assertions**

```mermaid
sequenceDiagram
    participant TEST as "default_agent"
    participant FW as "Framework"
    participant HELM as "Helm chart"
    participant AGENT as "Vector Agent DaemonSet"
    participant POD as "test-pod"
    participant METRICS as "port-forward :9090"

    TEST->>FW: "make_framework"
    TEST->>FW: "helm_chart with HELM_VALUES_AGENT"
    FW->>HELM: "deploy Vector Agent"
    TEST->>FW: "wait_for_rollout daemonset"
    TEST->>METRICS: "port_forward and wait_until_ready"
    TEST->>METRICS: "wait_for_vector_started"
    TEST->>FW: "create test-pod: echo MARKER"
    POD->>AGENT: "container log"
    TEST->>FW: "read Vector pod logs"
    TEST->>TEST: "assert message MARKER occurs once"
    TEST->>METRICS: "assert SOURCE_COMPLIANCE_METRICS"
```

Sources: [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62](), [lib/k8s-e2e-tests/tests/vector-agent.rs:71-112](), [lib/k8s-e2e-tests/tests/vector-agent.rs:120-145](), [lib/k8s-e2e-tests/tests/vector-agent.rs:147-178]()

The helper `make_test_pod` builds a test pod using the `BUSYBOX_IMAGE` container helper; the library also provides pod constructors that accept labels, annotations, containers, and optional affinity. The test utilities generate randomized namespace names to reduce collisions between test runs. [lib/k8s-e2e-tests/src/lib.rs:21-21](), [lib/k8s-e2e-tests/src/lib.rs:34-46](), [lib/k8s-e2e-tests/src/lib.rs:128-163](), [lib/k8s-e2e-tests/src/lib.rs:165-211](), [lib/k8s-e2e-tests/tests/vector-agent.rs:120-128]()

Sources: [lib/k8s-e2e-tests/tests/vector-agent.rs:58-62](), [lib/k8s-e2e-tests/tests/vector-agent.rs:71-178](), [lib/k8s-e2e-tests/src/lib.rs:21-53](), [lib/k8s-e2e-tests/src/lib.rs:104-113](), [lib/k8s-e2e-tests/src/lib.rs:128-211]()

---

## Unit and Behavior Tests

### Rust unit tests

The `vdev test` command invokes `LocalTestRunner.test` with the selected test arguments and environment. It supports explicit feature flags, features supplied through the `FEATURES` environment variable, and feature derivation from a configuration file. When `--config` is selected, the command enables `--no-default-features`; it also suppresses the `default` feature from `FEATURES` in that case. The final test invocation targets the workspace. [vdev/src/commands/test.rs:10-31](), [vdev/src/commands/test.rs:42-71](), [vdev/src/commands/test.rs:73-120]()

`LocalTestRunner` uses `cargo nextest run --no-fail-fast`. The container runner likewise defines a Nextest command, with no default features, for containerized test execution. [vdev/src/testing/runner.rs:25-38](), [vdev/src/testing/runner.rs:42-42]()

### Configuration-level transform tests

Vector configuration unit tests run through the Vector `test` subcommand. A test specifies inputs inserted at a transform and expected outputs extracted from a transform; output conditions can use VRL assertions such as `assert!` and `assert_eq!`. Multiple configuration files can be passed together and are treated as one configuration. [website/content/en/docs/reference/configuration/unit-tests.md:12-42](), [website/content/en/docs/reference/configuration/unit-tests.md:44-105](), [website/content/en/docs/reference/configuration/unit-tests.md:119-169]()

This mechanism can test a single transform or a chain of transforms. The example configuration shows a `tests` entry supplying a log event at `add_metadata` and checking the output fields with VRL conditions. [website/content/en/docs/reference/configuration/unit-tests.md:12-19](), [website/content/en/docs/reference/configuration/unit-tests.md:121-169]()

Sources: [vdev/src/commands/test.rs:10-31](), [vdev/src/commands/test.rs:42-120](), [vdev/src/testing/runner.rs:25-42](), [website/content/en/docs/reference/configuration/unit-tests.md:12-42](), [website/content/en/docs/reference/configuration/unit-tests.md:44-105](), [website/content/en/docs/reference/configuration/unit-tests.md:119-169]()

---

## Validation Framework

The component validation framework lives in `src/components/validation/`. It defines the component types `Source`, `Transform`, and `Sink`; configuration wrappers for each type; test-case configuration; and `ValidationConfiguration`, which associates a component name and type with component configurations and a `LogNamespace`. The runner module is feature-gated by `component-validation-runner`. [src/components/validation/mod.rs:1-8](), [src/components/validation/mod.rs:38-72](), [src/components/validation/mod.rs:74-81](), [src/components/validation/mod.rs:119-132]()

### Runner, inputs, outputs, and resources

`Runner::from_configuration` constructs a runner from a `ValidationConfiguration`, a test-case data path, and extra context. The runner stores validators by name; `add_validator` rejects duplicate validator names. `RunnerResults` retains the test name, expectation, inputs, outputs, and validator results. [src/components/validation/runner/mod.rs:135-168](), [src/components/validation/runner/mod.rs:170-203]()

`RunnerInput` and `RunnerOutput` provide the runner’s component-boundary interfaces. Inputs can use an external resource or a controlled topology edge; outputs use the corresponding external or controlled mechanism. Their conversion methods require the matching edge to be supplied for controlled mode and reject conflicting external and controlled configurations. [src/components/validation/runner/mod.rs:37-83](), [src/components/validation/runner/mod.rs:85-133]()

`ResourceCodec` models encoding, encoding with framing, and decoding. It can derive an encoder or decoder in the opposite direction when a compatible codec mapping exists, and it reports the allowed event data types for the configured codec. [src/components/validation/resources/mod.rs:30-71](), [src/components/validation/resources/mod.rs:74-145]()

### HTTP resources

`HttpResourceConfig::spawn_as_input` dispatches by `ResourceDirection`: a `Pull` resource starts an HTTP server for a source to request events; a `Push` resource starts an HTTP client to send events to the source. For the pull-server path, input events are buffered in a `VecDeque`; a matching request consumes and encodes an event, while an empty queue returns an empty successful response. [src/components/validation/resources/http.rs:42-88](), [src/components/validation/resources/http.rs:119-168](), [src/components/validation/resources/http.rs:170-192]()

For outputs, `spawn_as_output` dispatches to an HTTP client for `Pull` or an HTTP server for `Push`. The HTTP resource uses the configured codec to encode or decode event data at the external-resource boundary. [src/components/validation/resources/http.rs:90-115](), [src/components/validation/resources/mod.rs:74-145]()

**Diagram: Component validation data path and HTTP resource integration**

```mermaid
graph LR
    CASE["TestCase / ValidationConfiguration"] --> RUNNER["Runner::from_configuration"]
    RUNNER --> INPUT["RunnerInput"]
    INPUT -->| "Controlled" | TOPOLOGY["TopologyBuilder"]
    INPUT -->| "External" | RESOURCE["ExternalResource"]
    RESOURCE --> HTTP["HttpResourceConfig::spawn_as_input"]
    HTTP --> CODEC["ResourceCodec"]
    TOPOLOGY --> COMPONENT["Source / Transform / Sink"]
    COMPONENT --> OUTPUT["RunnerOutput"]
    OUTPUT -->| "Controlled" | RUNNER
    OUTPUT -->| "External" | HTTP_OUT["HttpResourceConfig::spawn_as_output"]
    HTTP_OUT --> CODEC
    RUNNER --> VALIDATOR["Validator"]
    VALIDATOR --> RESULTS["RunnerResults"]
```

Sources: [src/components/validation/mod.rs:74-81](), [src/components/validation/mod.rs:119-132](), [src/components/validation/runner/mod.rs:24-35](), [src/components/validation/runner/mod.rs:37-133](), [src/components/validation/runner/mod.rs:135-168](), [src/components/validation/resources/http.rs:70-115](), [src/components/validation/resources/mod.rs:30-57]()

### Component compliance

The supplied K8s E2E test verifies compliance by asserting that `SOURCE_COMPLIANCE_METRICS` are present at Vector’s metrics endpoint after the source has processed the test pod’s log. The provided excerpts do not include the component-spec validator implementation or the full compliance metric definitions, so those details are not inferred here. [lib/k8s-e2e-tests/tests/vector-agent.rs:94-112](), [lib/k8s-e2e-tests/tests/vector-agent.rs:147-172]()

Sources: [lib/k8s-e2e-tests/tests/vector-agent.rs:94-112](), [lib/k8s-e2e-tests/tests/vector-agent.rs:147-172]()

---

## Benchmarking and Performance

The supplied excerpts do not include Criterion benchmark definitions, benchmark commands, or files under `benches/` and `tests/` that establish their implementation. The runner code does define test coverage execution using `cargo llvm-cov nextest`, with a workspace-wide command and a host output directory of `target/coverage`; this is coverage infrastructure, not evidence of Criterion benchmark behavior. [vdev/src/testing/runner.rs:43-54]()

Sources: [vdev/src/testing/runner.rs:43-54]()

---

## Antithesis Fault Injection

Antithesis is within the requested testing scope, but the supplied file excerpts do not show its configuration, test harness, execution flow, or fault-injection integration. No implementation details are stated here beyond identifying the subject as an area that requires its corresponding source files to document accurately.

Sources: [vdev/src/testing/runner.rs:1-17]()

---

## Code Coverage

The container runner defines a coverage command using `cargo llvm-cov nextest --workspace --no-fail-fast --no-default-features`, writes coverage inside the container to `/coverage`, and names the host output directory `target/coverage`. Coverage filenames can be scoped to an environment as `lcov-<environment>.info`, or use `lcov.info` when unscoped. [vdev/src/testing/runner.rs:43-54](), [vdev/src/testing/runner.rs:83-89]()

The integration-test CLI accepts `--coverage` and passes the value through to `compose_tests::test::exec`. The supplied excerpt does not show how that downstream command collects or merges coverage artifacts. [vdev/src/commands/integration/test.rs:27-45]()

Sources: [vdev/src/testing/runner.rs:43-54](), [vdev/src/testing/runner.rs:83-89](), [vdev/src/commands/integration/test.rs:27-45]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/actions/dd-token/action.yml](.github/actions/dd-token/action.yml)
- [.github/actions/install-vrl-doc-builder/action.yml](.github/actions/install-vrl-doc-builder/action.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/add_docs_review_label.yml](.github/workflows/add_docs_review_label.yml)
- [.github/workflows/build-test-runner.yml](.github/workflows/build-test-runner.yml)
- [.github/workflows/changes.yml](.github/workflows/changes.yml)
- [.github/workflows/check_docs_review.yml](.github/workflows/check_docs_review.yml)
- [.github/workflows/check_generated_vrl_docs.yml](.github/workflows/check_generated_vrl_docs.yml)
- [.github/workflows/check_generated_vrl_docs_comment.yml](.github/workflows/check_generated_vrl_docs_comment.yml)
- [.github/workflows/ci-integration-review.yml](.github/workflows/ci-integration-review.yml)
- [.github/workflows/ci-review-trigger.yml](.github/workflows/ci-review-trigger.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/component_features.yml](.github/workflows/component_features.yml)
- [.github/workflows/cross.yml](.github/workflows/cross.yml)
- [.github/workflows/deny.yml](.github/workflows/deny.yml)
- [.github/workflows/install-sh.yml](.github/workflows/install-sh.yml)
- [.github/workflows/integration-test.yml](.github/workflows/integration-test.yml)
- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/integration_windows.yml](.github/workflows/integration_windows.yml)
- [.github/workflows/k8s_e2e.yml](.github/workflows/k8s_e2e.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/master_merge_queue.yml](.github/workflows/master_merge_queue.yml)
- [.github/workflows/msrv.yml](.github/workflows/msrv.yml)
- [.github/workflows/protobuf.yml](.github/workflows/protobuf.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [.github/workflows/release_autotag.yml](.github/workflows/release_autotag.yml)
- [.github/workflows/release_manifests.yml](.github/workflows/release_manifests.yml)
- [.github/workflows/remove_docs_review_label.yml](.github/workflows/remove_docs_review_label.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/static-analysis.yml](.github/workflows/static-analysis.yml)
- [.github/workflows/test-make-command.yml](.github/workflows/test-make-command.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/unit_mac.yml](.github/workflows/unit_mac.yml)
- [.github/workflows/unit_windows.yml](.github/workflows/unit_windows.yml)
- [.github/workflows/vdev_autotag.yml](.github/workflows/vdev_autotag.yml)
- [AI_POLICY.md](AI_POLICY.md)
- [Makefile](Makefile)

</details>



## Purpose and scope

This page describes the GitHub Actions CI/CD implementation visible in the supplied workflow files: change detection, test orchestration, Kubernetes end-to-end testing, SMP regression detection, publishing inputs and build setup, and supply-chain security scanning. The supplied excerpts do not include the implementation of several other workflows named in the repository file list, so PR labeling and changelog enforcement are identified as areas whose implementation cannot be detailed from these contents.

Sources: [.github/workflows/test.yml:1-28](), [.github/workflows/changes.yml:1-30](), [.github/workflows/regression.yml:1-28](), [.github/workflows/scorecard.yml:1-20]()

## Overview

GitHub Actions workflows coordinate validation and publishing. For pull requests and merge-queue checks, `test.yml` calls the reusable `changes.yml` workflow and uses its outputs to conditionally run checks. Integration testing and Kubernetes E2E testing use separate workflows with their own triggers and gates. The regression workflow runs on a weekly schedule or by manual/reusable invocation. The publishing workflow accepts a ref and release channel, then generates metadata for build jobs. [`.github/workflows/test.yml:3-34`]() [`.github/workflows/integration.yml:11-39`]() [`.github/workflows/k8s_e2e.yml:15-37`]() [`.github/workflows/regression.yml:3-13`]() [`.github/workflows/publish.yml:6-64`]()

The workflows set explicit permissions, often limiting repository access to `contents: read`. Jobs that need additional capabilities declare them at job scope; for example, integration testing requests `id-token: write`, and Scorecard requests `security-events: write` and `id-token: write`. [`.github/workflows/test.yml:8-10`]() [`.github/workflows/integration.yml:41-54`]() [`.github/workflows/integration.yml:94-102`]() [`.github/workflows/scorecard.yml:17-32`]()

Sources: [.github/workflows/test.yml:1-34](), [.github/workflows/integration.yml:11-54](), [.github/workflows/k8s_e2e.yml:15-37](), [.github/workflows/regression.yml:3-13](), [.github/workflows/publish.yml:6-64](), [.github/workflows/scorecard.yml:17-32]()

## Workflow Architecture

**Title: Workflow Entry Points and Code Entities**

```mermaid
flowchart LR
    PR["pull_request"] --> Test["test.yml"]
    MQ["merge_group checks_requested"] --> Test
    Test --> Changes["changes.yml"]
    Changes --> Checks["test.yml conditional jobs"]
    PR --> Integration["integration.yml"]
    MQ --> Integration
    Dispatch["workflow_dispatch"] --> Integration
    Review["pull_request_review submitted"] --> ReviewTrigger["ci-integration-review.yml"]
    ReviewTrigger --> IntegrationRun["integration matrix"]
    DispatchK8s["workflow_dispatch"] --> K8s["k8s_e2e.yml"]
    ScheduleK8s["schedule Monday 01:00 UTC"] --> K8s
    ScheduleRegression["schedule Monday 07:00 UTC"] --> Regression["regression.yml"]
    ManualRegression["workflow_dispatch"] --> Regression
    ManualPublish["workflow_dispatch"] --> Publish["publish.yml"]
    BranchPush["push master"] --> Scorecard["scorecard.yml"]
    ScheduleScorecard["schedule Monday 06:00 UTC"] --> Scorecard
```

`test.yml` runs on `pull_request` and merge-queue `checks_requested` events, and invokes `changes.yml` as a reusable workflow. `integration.yml` supports reusable calls, manual dispatch, pull requests, and merge-queue checks. `k8s_e2e.yml` supports manual and reusable invocation, pull requests, merge-queue checks, and a Monday schedule. [`.github/workflows/test.yml:3-28`]() [`.github/workflows/integration.yml:13-33`]() [`.github/workflows/k8s_e2e.yml:20-37`]()

The regression workflow accepts manual or reusable calls and runs weekly; `publish.yml` accepts manual or reusable calls. Scorecard runs on branch-protection-rule events, a weekly schedule, and pushes to `master`. [`.github/workflows/regression.yml:30-50`]() [`.github/workflows/publish.yml:6-34`]() [`.github/workflows/scorecard.yml:5-15`]()

Sources: [.github/workflows/test.yml:3-28](), [.github/workflows/integration.yml:13-33](), [.github/workflows/k8s_e2e.yml:20-37](), [.github/workflows/regression.yml:30-50](), [.github/workflows/publish.yml:6-34](), [.github/workflows/scorecard.yml:5-15]()

## Smart Change Detection System

`changes.yml` is a reusable workflow for comparing base and head refs and exposing change-category outputs to callers. Its optional inputs include `base_ref`, `head_ref`, `source`, `int_tests`, and `e2e_tests`; its outputs include categories such as `source`, `dependencies`, `cue`, `scripts`, `k8s`, and per-service integration and E2E test indicators. [`.github/workflows/changes.yml:6-29`]() [`.github/workflows/changes.yml:30-167`]()

The workflow sets `BASE_SHA` and `HEAD_SHA` from explicitly supplied refs when present, otherwise using merge-group refs or pull-request base/head SHAs. Its `source` job is conditional on the `source` input and publishes outputs from its `filter` step. The provided excerpt does not include the full filter definitions or the integration/E2E jobs, so individual path rules and the exact generation of per-test outputs cannot be established here. [`.github/workflows/changes.yml:169-189`]()

**Title: Change Outputs Flow into CI Job Gates**

```mermaid
flowchart LR
    EventRefs["pull_request or merge_group refs"] --> ShaEnv["BASE_SHA and HEAD_SHA"]
    ShaEnv --> SourceJob["changes.yml source job"]
    SourceJob --> FilterOutputs["source dependencies cue scripts k8s"]
    FilterOutputs --> TestGate["test.yml needs.changes.outputs"]
    FilterOutputs --> IntegrationGate["integration.yml needs.changes.outputs"]
    FilterOutputs --> K8sGate["k8s_e2e.yml needs.changes.outputs"]
    TestGate --> ConditionalChecks["format lint unit and other checks"]
    IntegrationGate --> ServiceJobs["integration service matrix"]
    K8sGate --> K8sPlan["compute-k8s-test-plan"]
```

In `test.yml`, `needs.changes.outputs` controls jobs such as formatting, Clippy, package-repository tooling, unit tests, scripts, events, license checks, and CUE documentation checks. For instance, `check-clippy` runs when `source` or `test-yml` is true, while `check-licenses` runs when `dependencies` or `test-yml` is true. [`.github/workflows/test.yml:25-34`]() [`.github/workflows/test.yml:57-70`]() [`.github/workflows/test.yml:171-183`]()

The merge-queue path in `integration.yml` calls `changes.yml` with `source`, `int_tests`, and `e2e_tests` enabled. Its integration matrix downloads the `int_tests_changes` artifact for merge-group events and checks whether a service should run. [`.github/workflows/integration.yml:56-64`]() [`.github/workflows/integration.yml:157-181`]()

Sources: [.github/workflows/changes.yml:6-29](), [.github/workflows/changes.yml:30-167](), [.github/workflows/changes.yml:169-189](), [.github/workflows/test.yml:25-34](), [.github/workflows/test.yml:57-70](), [.github/workflows/test.yml:171-183](), [.github/workflows/integration.yml:56-64](), [.github/workflows/integration.yml:157-181]()

## Test Suite Workflows

### Primary Test Workflow

`test.yml` runs on pull requests and merge-queue checks. Its `changes` job calls `changes.yml`; downstream jobs use the returned outputs as conditions. Workflow-level settings include `cancel-in-progress: true`, a concurrency group based on workflow and ref, and CI-oriented environment variables such as `CI`, `PROFILE`, and `VECTOR_LOG`. [`.github/workflows/test.yml:3-28`]()

The visible jobs include formatting, Actionlint, Clippy, package-repository CLI checks, unit/component tests through a reusable workflow, TLS-provider tests, script checks, event checks, license checks, CUE documentation checks, and Markdown checks. Their conditions vary by change category. The `test` job calls the local `unit-tests.yml` reusable workflow with `default: true` and `component-validation: true`. [`.github/workflows/test.yml:30-55`]() [`.github/workflows/test.yml:57-103`]() [`.github/workflows/test.yml:105-169`]() [`.github/workflows/test.yml:171-202`]()

The TLS-provider job runs `vector-core` library tests across no TLS feature, `tls-ring`, `tls-aws-lc`, and both providers. For the `aws-lc` configuration, it additionally checks that `ring` is absent from the normal dependency tree. [`.github/workflows/test.yml:105-143`]()

| Visible job | Role and execution gate |
|---|---|
| `check-fmt` | Runs `make check-fmt` for source, test-workflow, or Prettier changes. [`.github/workflows/test.yml:30-42`]() |
| `check-actionlint` | Runs `make check-actionlint` when the Actionlint change output is true. [`.github/workflows/test.yml:43-55`]() |
| `check-clippy` | Runs `make check-clippy` for source or test-workflow changes. [`.github/workflows/test.yml:57-70`]() |
| `check-package-repositories` | Builds `vdev` and verifies repository commands are opt-in behind the `package-repositories` feature. [`.github/workflows/test.yml:72-92`]() |
| `test` | Calls `unit-tests.yml` with default tests and component validation enabled. [`.github/workflows/test.yml:93-103`]() |
| `test-tls-providers` | Exercises TLS provider feature combinations and verifies Ring absence for the applicable matrix entry. [`.github/workflows/test.yml:105-143`]() |
| `check-scripts` | Runs `make check-scripts` for script or test-workflow changes. [`.github/workflows/test.yml:145-156`]() |
| `check-events` | Runs `make check-events` for source or test-workflow changes. [`.github/workflows/test.yml:158-169`]() |
| `check-licenses` | Runs `make check-licenses` for dependency or test-workflow changes. [`.github/workflows/test.yml:171-183`]() |
| `check-docs` | Runs CUE checks and `website`’s `cue-build` for CUE or test-workflow changes. [`.github/workflows/test.yml:185-198`]() |

The supplied `test.yml` excerpt ends at line 202 of 299. Therefore, it does not establish the complete set of later jobs or any final aggregation job. [`.github/workflows/test.yml:185-202`]()

Sources: [.github/workflows/test.yml:3-28](), [.github/workflows/test.yml:30-55](), [.github/workflows/test.yml:57-103](), [.github/workflows/test.yml:105-143](), [.github/workflows/test.yml:145-169](), [.github/workflows/test.yml:171-202]()

### Integration Test Workflow

`integration.yml` runs service integration tests using a matrix. On merge-queue events, it calls `changes.yml` with integration and E2E detection enabled. The `build-test-runner` job is conditionally invoked and calls `build-test-runner.yml`; the integration job requires that build to succeed. The visible service matrix includes services such as `amqp`, `aws`, `kafka`, `postgres`, `redis`, and `webhdfs`. [`.github/workflows/integration.yml:56-92`]() [`.github/workflows/integration.yml:94-154`]()

For merge-queue events, the job downloads the `int_tests_changes` artifact. A step sets `should_run` to true for manual/reusable calls, certain explicitly enabled runs, or relevant preparation pull requests; it can also read the service-specific boolean from `int_tests_changes.json`. A checkout is performed only when that service should run. [`.github/workflows/integration.yml:157-187`]()

**Title: Integration Matrix Decision Flow**

```mermaid
flowchart TD
    Trigger["integration.yml trigger"] --> BuildGate["build-test-runner"]
    BuildGate --> Matrix["integration-tests service matrix"]
    Matrix --> MergeQueue["merge_group event"]
    MergeQueue --> Artifact["int_tests_changes artifact"]
    Matrix --> Decide["Determine if test should run"]
    Artifact --> Decide
    Decide --> ShouldRun["should_run true"]
    Decide --> Skip["should_run false"]
    ShouldRun --> Checkout["checkout selected ref"]
    Checkout --> ServiceTest["service integration test"]
```

The workflow has a separate manually dispatched `integration-test.yml` for running one named integration. It takes `test_name` as an input and invokes `cargo vdev --verbose integration run "$TEST_NAME" --retries 0`. [`.github/workflows/integration-test.yml:1-14`]() [`.github/workflows/integration-test.yml:31-64`]()

Review-comment commands are handled by `ci-integration-review.yml`. The visible logic supports `/ci-run-integration-all`, `/ci-run-all`, and service-specific `/ci-run-integration-<service>` commands; it checks team membership before setting a commit status pending, and uses a matrix to select matching integration jobs. [`.github/workflows/ci-integration-review.yml:1-31`]() [`.github/workflows/ci-integration-review.yml:54-86`]() [`.github/workflows/ci-integration-review.yml:98-169`]()

Sources: [.github/workflows/integration.yml:56-92](), [.github/workflows/integration.yml:94-154](), [.github/workflows/integration.yml:157-187](), [.github/workflows/integration-test.yml:1-14](), [.github/workflows/integration-test.yml:31-63](), [.github/workflows/ci-integration-review.yml:1-31](), [.github/workflows/ci-integration-review.yml:54-86](), [.github/workflows/ci-integration-review.yml:98-169]()

### Kubernetes E2E Tests

`k8s_e2e.yml` supports manual and reusable invocation, pull requests, merge-queue checks, and a weekly schedule. Its comments describe running on a pull request when `kubernetes_logs` changes and running all Kubernetes versions on the scheduled run. The visible job condition excludes pull requests and gates execution using change outputs and repository/event conditions. [`.github/workflows/k8s_e2e.yml:1-13`]() [`.github/workflows/k8s_e2e.yml:20-37`]() [`.github/workflows/k8s_e2e.yml:59-78`]()

The workflow builds an x86_64 GNU DEB package and uploads it as an artifact. `compute-k8s-test-plan` creates a dynamic matrix containing Minikube, Kubernetes versions, and container runtimes. The script selects all listed Kubernetes versions for scheduled runs; otherwise it filters to entries marked essential. The visible runtime choices are Docker and containerd. [`.github/workflows/k8s_e2e.yml:66-101`]() [`.github/workflows/k8s_e2e.yml:103-163`]()

Sources: [.github/workflows/k8s_e2e.yml:1-13](), [.github/workflows/k8s_e2e.yml:20-37](), [.github/workflows/k8s_e2e.yml:59-101](), [.github/workflows/k8s_e2e.yml:103-163]()

## Performance Regression Detection

`regression.yml` defines a scheduled and manually invocable regression suite. It compares a baseline ref with a comparison ref to evaluate performance changes. Inputs may be git refs resolvable by `git rev-parse`; defaults are the `origin/master` commit from seven days earlier for the baseline and the current `origin/master` for the comparison. [`.github/workflows/regression.yml:3-24`]() [`.github/workflows/regression.yml:30-50`]()

The `resolve-inputs` job checks out full history, resolves and validates the supplied refs, constructs tags from the resolved SHAs, and exports the SHAs and tags as job outputs. It also exports the SMP crate version as `0.29.1`. [`.github/workflows/regression.yml:61-75`]() [`.github/workflows/regression.yml:77-124`]()

**Title: Regression Input Resolution and Change Gate**

```mermaid
flowchart TD
    ManualInputs["baseline-sha and comparison-sha inputs"] --> ResolveInputs["resolve-inputs"]
    Defaults["origin/master history defaults"] --> ResolveInputs
    ResolveInputs --> ResolvedSHAs["BASELINE_SHA and COMPARISON_SHA"]
    ResolvedSHAs --> ChangeFilter["check-source-changed"]
    ChangeFilter --> PathComparison["dorny/paths-filter base and ref"]
    PathComparison --> SourceOutput["source_changed output"]
    SMPConfig["SINGLE_MACHINE_PERFORMANCE_API SMP_WARMUP_SECONDS SMP_REPLICAS"] --> RegressionRun["SMP experiments"]
```

`check-source-changed` compares the resolved baseline and comparison SHAs with `dorny/paths-filter`. The visible filters include all changed files and an ignore list covering selected workflow files, documentation, distribution, testing, website, Markdown, licenses, and codec test data. The excerpt begins an additional conservative check for newly added source files but ends before that logic and the downstream SMP execution jobs are shown. [`.github/workflows/regression.yml:126-162`]()

Workflow-level SMP settings include the `SINGLE_MACHINE_PERFORMANCE_API` secret, a 70-second warmup, and 100 replicas. The workflow description says the goal is to detect throughput degradation or increased variability between the two revisions. [`.github/workflows/regression.yml:18-26`]() [`.github/workflows/regression.yml:56-60`]()

The regression workflow has dedicated code owners: the workflow and `regression/config.yaml` are assigned to the Vector and Single Machine Performance teams. [`.github/CODEOWNERS:1-4`]()

Sources: [.github/workflows/regression.yml:3-26](), [.github/workflows/regression.yml:30-50](), [.github/workflows/regression.yml:56-60](), [.github/workflows/regression.yml:61-124](), [.github/workflows/regression.yml:126-162](), [.github/CODEOWNERS:1-4]()

## Build and Publish Pipeline

`publish.yml` is a manually invocable or reusable workflow. Its inputs specify a git ref, a `release`, `nightly`, or `custom` channel, and whether to skip publishing to Docker, S3, and GitHub. The shown workflow-level configuration sets `CHANNEL` from the input. [`.github/workflows/publish.yml:6-42`]()

The `generate-publish-metadata` job checks out the requested ref, runs the local setup action with `vdev: true`, and invokes `make ci-generate-publish-metadata`. Its outputs include the Vector version, build description, and release channel. [`.github/workflows/publish.yml:44-64`]()

The visible native GNU Linux build matrix includes x86_64 and aarch64 targets. The job builds in a pinned AlmaLinux 8 container, installs system dependencies, sets up Rust and packaging tools, and runs `make NATIVE=true package-${{ matrix.target }}-all`. It verifies GSSAPI support on x86_64 and uploads package artifacts. A separate cross-build job is shown beginning with a matrix of Linux targets. [`.github/workflows/publish.yml:66-90`]() [`.github/workflows/publish.yml:91-149`]() [`.github/workflows/publish.yml:151-174`]()

**Title: Publish Metadata to Linux Package Artifacts**

```mermaid
flowchart LR
    Input["publish.yml git_ref and channel"] --> MetadataJob["generate-publish-metadata"]
    MetadataJob --> Metadata["vector_version build_desc release_channel"]
    Metadata --> NativeBuild["build-linux-gnu-native"]
    Metadata --> CrossBuild["build-linux-cross"]
    NativeBuild --> PackageCommand["make NATIVE=true package target all"]
    PackageCommand --> Artifact["target/artifacts/vector files"]
    Artifact --> Upload["upload-artifact"]
```

The supplied `publish.yml` excerpt does not show the remaining build jobs or publishing jobs; platform and distribution coverage beyond the visible lines cannot be asserted here. [`.github/workflows/publish.yml:151-174`]()

Sources: [.github/workflows/publish.yml:6-42](), [.github/workflows/publish.yml:44-64](), [.github/workflows/publish.yml:66-90](), [.github/workflows/publish.yml:91-149](), [.github/workflows/publish.yml:151-174]()

## Makefile and Environment Preparation

The `Makefile` provides shared configuration used by CI recipes. It sets platform-dependent defaults for `OPERATING_SYSTEM` and `RUST_TARGET`, selects `cargo nextest run` by default or `cargo llvm-cov nextest --no-report` when `COVERAGE=true`, and preserves a caller-supplied `VDEV` value. [Makefile:12-31]() [Makefile:47-57]()

The publishing workflow uses `.github/actions/setup` and Make targets, including `make ci-generate-publish-metadata` and the package target for each native Linux matrix entry. The test workflow similarly uses Make targets for formatting, linting, scripts, events, licenses, and documentation checks. [`.github/workflows/publish.yml:54-64`]() [`.github/workflows/publish.yml:121-149`]() [`.github/workflows/test.yml:36-42`]() [`.github/workflows/test.yml:145-198`]()

Sources: [Makefile:12-31](), [Makefile:47-57](), [.github/workflows/publish.yml:54-64](), [.github/workflows/publish.yml:121-149](), [.github/workflows/test.yml:36-42](), [.github/workflows/test.yml:145-198]()

## Pull Request Labels and Changelog Enforcement

The supplied file list names workflows related to labeling and changelog/deprecation handling, including `labeler.yml`, `add_docs_review_label.yml`, `remove_docs_review_label.yml`, and `check_docs_review.yml`. However, their contents and the changelog-enforcement workflow contents were not provided. Therefore, the specific label rules, triggers, permissions, changelog validation commands, and failure behavior cannot be documented reliably from the available material. [`.github/CODEOWNERS:8-13`]()

The available CODEOWNERS configuration assigns documentation-related paths to the documentation team, including Markdown files, `docs/`, `deprecation.d/`, website content, and website CUE reference files. It also notes that documentation team paths should be kept in sync with `add_docs_review_label.yml`; that comment indicates a relationship, but does not reveal the workflow’s implementation. [`.github/CODEOWNERS:8-13`]()

Sources: [.github/CODEOWNERS:8-13]()

## Security and Compatibility Scanning

### OpenSSF Scorecard

`scorecard.yml` runs OpenSSF Scorecard on branch-protection-rule events, weekly, and on pushes to `master`. It sets default permissions to read-only and restricts the analysis job to the canonical `vectordotdev/vector` repository. The job grants `security-events: write` and `id-token: write`, runs `ossf/scorecard-action`, writes SARIF output, uploads a short-retention artifact, and uploads the SARIF to GitHub code scanning. [`.github/workflows/scorecard.yml:5-32`]() [`.github/workflows/scorecard.yml:34-75`]()

### Protobuf compatibility

`protobuf.yml` runs for pull requests that modify the workflow, `buf.vector.yaml`, `proto/**`, or `lib/vector-core/proto/**`, and for merge-queue checks. It runs Buf breaking-change detection against the `master` branch with linting and formatting disabled in that action, then separately checks formatting and lint for the listed Vector-owned protobuf files. [`.github/workflows/protobuf.yml:6-19`]() [`.github/workflows/protobuf.yml:21-49`]()

### License and dependency checks

The visible `test.yml` license job runs when dependencies or the test workflow change. It sets up the third-party Rust license tool and runs `make check-licenses`. The separate `deny.yml` workflow is named in the supplied file list, but its contents were not provided, so its exact cargo-deny policy and execution conditions are not described here. [`.github/workflows/test.yml:171-183`]()

**Title: Security and Compatibility Checks by Workflow**

```mermaid
flowchart LR
    MasterPush["push master"] --> Scorecard["scorecard.yml"]
    Weekly["weekly schedule"] --> Scorecard
    Scorecard --> Sarif["results.sarif"]
    Sarif --> Artifact["SARIF artifact"]
    Sarif --> CodeScanning["GitHub code scanning"]
    ProtoChanges["protobuf paths changed"] --> Protobuf["protobuf.yml"]
    Protobuf --> Breaking["Buf breaking check against master"]
    Protobuf --> OwnedProto["format and lint owned protos"]
    DependencyChanges["dependencies changed"] --> LicenseJob["test.yml check-licenses"]
    LicenseJob --> MakeCheck["make check-licenses"]
```

Sources: [.github/workflows/scorecard.yml:5-32](), [.github/workflows/scorecard.yml:34-74](), [.github/workflows/protobuf.yml:6-19](), [.github/workflows/protobuf.yml:21-49](), [.github/workflows/test.yml:171-183]()

---

# Page: Build and Release

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/minor-release.md](.github/ISSUE_TEMPLATE/minor-release.md)
- [.github/ISSUE_TEMPLATE/patch-release.md](.github/ISSUE_TEMPLATE/patch-release.md)
- [.github/workflows/custom_builds.yml](.github/workflows/custom_builds.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_housekeeping.yml](.github/workflows/release_housekeeping.yml)
- [.github/workflows/release_pr_check.yml](.github/workflows/release_pr_check.yml)
- [.github/workflows/release_prepare.yml](.github/workflows/release_prepare.yml)
- [distribution/msi/build.sh](distribution/msi/build.sh)
- [scripts/build-docker.sh](scripts/build-docker.sh)
- [scripts/package-msi.sh](scripts/package-msi.sh)
- [scripts/package-rpm.sh](scripts/package-rpm.sh)
- [scripts/release-s3.sh](scripts/release-s3.sh)
- [scripts/test-e2e-kubernetes.sh](scripts/test-e2e-kubernetes.sh)
- [vdev/src/app.rs](vdev/src/app.rs)
- [vdev/src/commands/build/publish_metadata.rs](vdev/src/commands/build/publish_metadata.rs)
- [vdev/src/commands/check/examples.rs](vdev/src/commands/check/examples.rs)
- [vdev/src/commands/check/mod.rs](vdev/src/commands/check/mod.rs)
- [vdev/src/commands/mod.rs](vdev/src/commands/mod.rs)
- [vdev/src/commands/package.rs](vdev/src/commands/package.rs)
- [vdev/src/commands/release/channel.rs](vdev/src/commands/release/channel.rs)
- [vdev/src/commands/release/generate_cue.rs](vdev/src/commands/release/generate_cue.rs)
- [vdev/src/commands/release/github.rs](vdev/src/commands/release/github.rs)
- [vdev/src/commands/release/mod.rs](vdev/src/commands/release/mod.rs)
- [vdev/src/commands/release/prepare.rs](vdev/src/commands/release/prepare.rs)
- [vdev/src/commands/release/release_notes.hbs](vdev/src/commands/release/release_notes.hbs)
- [vdev/src/commands/release/release_notes.rs](vdev/src/commands/release/release_notes.rs)
- [vdev/src/commands/release/versions.rs](vdev/src/commands/release/versions.rs)
- [vdev/src/commands/release/vrl_changelog.rs](vdev/src/commands/release/vrl_changelog.rs)
- [vdev/src/commands/release/workflow.rs](vdev/src/commands/release/workflow.rs)
- [vdev/src/commands/update/released_tree.rs](vdev/src/commands/update/released_tree.rs)
- [vdev/src/utils/command.rs](vdev/src/utils/command.rs)
- [vdev/src/utils/git.rs](vdev/src/utils/git.rs)
- [vdev/tests/release_workflow.rs](vdev/tests/release_workflow.rs)
- [website/content/en/releases/0.61.0.md](website/content/en/releases/0.61.0.md)
- [website/cue/reference/releases/0.58.0.cue](website/cue/reference/releases/0.58.0.cue)
- [website/cue/reference/releases/0.59.0.cue](website/cue/reference/releases/0.59.0.cue)
- [website/cue/reference/releases/0.60.0.cue](website/cue/reference/releases/0.60.0.cue)
- [website/cue/reference/releases/0.61.0.cue](website/cue/reference/releases/0.61.0.cue)
- [website/layouts/releases/single.html](website/layouts/releases/single.html)
- [website/tests/releases.spec.ts](website/tests/releases.spec.ts)

</details>



## Purpose and scope

This page documents the release-related behavior visible in the supplied code: `vdev` release preparation, the GitHub Actions release and nightly entry points, and S3 artifact publication. The supplied file contents do not expose the implementation details of the cross-compilation matrix, package builders, or Docker build script, so those mechanisms are identified only where the available workflow definitions provide evidence. [vdev/src/commands/release/prepare.rs:22-41](), [.github/workflows/release.yml:1-21](), [.github/workflows/nightly.yml:1-22](), [scripts/release-s3.sh:1-8]()

Sources: [vdev/src/commands/release/prepare.rs:22-41](), [.github/workflows/release.yml:1-21](), [.github/workflows/nightly.yml:1-22](), [scripts/release-s3.sh:1-8]()

## Overview

The release workflow is triggered by pushes of `v0.*` and `v1.*` tags. It delegates publishing to the reusable `publish.yml` workflow with `channel: release`; the nightly workflow invokes the same reusable workflow with `channel: nightly`, either on a scheduled run or by manual dispatch. The release job grants write permissions for GitHub releases and packages, plus an OIDC identity token for publishing artifacts through AWS. [`.github/workflows/release.yml:6-21`]() [`.github/workflows/nightly.yml:6-22`]() The post-publish release workflow also schedules website reset, housekeeping, and release follow-up jobs. [`.github/workflows/release.yml:23-135`]()

The supplied files establish that `publish.yml` is the shared publishing entry point, but do not include its contents. Consequently, the build matrix, exact cross-compilation commands, package-generation steps, and Docker image build/push details cannot be described from this evidence. The visible `vdev` command registry does show package and release subcommands, including `package archive`, `package deb`, `package msi`, `package rpm`, `release docker`, and `release s3`. [vdev/src/commands/mod.rs:122-129]()

Sources: [.github/workflows/release.yml:6-21](), [.github/workflows/release.yml:23-135](), [.github/workflows/nightly.yml:6-22](), [vdev/src/commands/mod.rs:122-129]()

## Build System Architecture

The code shown here supports a limited view of the build and release architecture: GitHub Actions selects a release channel and delegates to `publish.yml`; the `vdev` CLI exposes package and release commands; and the S3 script publishes artifacts from `target/artifacts`. The detailed build orchestration and cross-compilation implementation are not present in the supplied file contents. [`.github/workflows/release.yml:12-21`]() [`.github/workflows/nightly.yml:11-22`]() [vdev/src/commands/mod.rs:94-114]() [scripts/release-s3.sh:10-16]() [scripts/release-s3.sh:54-58]()

Title: Release Entry Points and Artifact Distribution

```mermaid
flowchart LR
    ReleaseTag["release.yml tag v0.* or v1.*"] --> PublishRelease["publish.yml channel release"]
    NightlyTrigger["nightly.yml schedule or workflow_dispatch"] --> PublishNightly["publish.yml channel nightly"]
    PublishRelease --> ArtifactTree["target/artifacts"]
    PublishNightly --> ArtifactTree
    ArtifactTree --> ReleaseS3["scripts/release-s3.sh"]
    ReleaseS3 --> S3Release["dd-cose-releases vector version"]
    ReleaseS3 --> S3Nightly["dd-cose-releases vector nightly date and latest"]
    ReleaseS3 --> S3Custom["dd-cose-releases vector custom version"]
```

Sources: [.github/workflows/release.yml:6-21](), [.github/workflows/nightly.yml:6-22](), [scripts/release-s3.sh:20-21](), [scripts/release-s3.sh:54-67](), [scripts/release-s3.sh:98-149]()

### Build tools and environment

`vdev` is a Clap-based command-line tool whose subcommands are assembled by `cli_commands!` and dispatched through each command’s `exec` method. Its registered command groups include `build`, `package`, `release`, and `version`. [vdev/src/commands/mod.rs:6-36]() [vdev/src/commands/mod.rs:53-71]() [vdev/src/commands/mod.rs:94-114]()

The registration tests identify package commands for archives, DEB, MSI, and RPM, and release commands for Docker and S3. This establishes the CLI surface, not the underlying package formats’ build steps or the platforms on which those steps run. [vdev/src/commands/mod.rs:116-129]()

| Concern | Code entity evidenced here | What the supplied contents establish |
|---|---|---|
| Command dispatch | `cli_commands!`, `Cli::exec` | Subcommands are generated and dispatched to their `exec` implementation. [vdev/src/commands/mod.rs:6-36]() |
| Package commands | `package archive`, `package deb`, `package msi`, `package rpm` | The command names are included in the CLI forwarding tests. [vdev/src/commands/mod.rs:122-129]() |
| Release commands | `release docker`, `release s3` | The command names are included in the CLI forwarding tests. [vdev/src/commands/mod.rs:122-129]() |
| S3 artifact input | `target/artifacts` | The S3 script copies this directory into temporary staging directories. [scripts/release-s3.sh:54-58]() |
| Script execution support | `CommandExt::script` | `vdev` resolves scripts beneath the repository’s `scripts` directory and uses an explicit shell on Windows. [vdev/src/app.rs:77-101]() |

Sources: [vdev/src/commands/mod.rs:6-36](), [vdev/src/commands/mod.rs:53-71](), [vdev/src/commands/mod.rs:94-129](), [scripts/release-s3.sh:54-58](), [vdev/src/app.rs:77-101]()

## Cross-Compilation Infrastructure

The supplied contents do not include the build workflow’s target matrix or the implementation that invokes cross-compilation. They therefore do not substantiate a list of supported target triples, runner types, toolchain setup, or cross-compilation commands. The release and nightly workflows both delegate to `publish.yml`, but only their inputs and permissions are shown. [`.github/workflows/release.yml:12-21`]() [`.github/workflows/nightly.yml:11-22`]()

Package command names are visible in `vdev`’s CLI tests, including `package archive`, `package deb`, `package msi`, and `package rpm`. Those names alone do not identify target coverage or the packaging implementation. [vdev/src/commands/mod.rs:122-129]()

| Build/release area | Evidence available in the supplied contents |
|---|---|
| Release channel | A tag-triggered workflow passes `channel: release` to `publish.yml`. [`.github/workflows/release.yml:6-21`]() |
| Nightly channel | A scheduled or manually dispatched workflow passes `channel: nightly` to `publish.yml`. [`.github/workflows/nightly.yml:6-22`]() |
| Package command names | `archive`, `deb`, `msi`, and `rpm` appear in the `vdev` CLI tests. [vdev/src/commands/mod.rs:122-129]() |
| Target triples and build runners | Not shown in the supplied file contents. |

Sources: [.github/workflows/release.yml:6-21](), [.github/workflows/nightly.yml:6-22](), [vdev/src/commands/mod.rs:122-129]()

## Release Workflow and Metadata

The release workflow runs when a `v0.*` or `v1.*` tag is pushed and calls `publish.yml` with the tag ref and the `release` channel. The release job requests permission to write releases and packages and to obtain an OIDC token. [`.github/workflows/release.yml:6-21`]()

The nightly workflow can run by schedule or `workflow_dispatch`; it is restricted to the `vectordotdev/vector` repository and calls `publish.yml` with the current ref and the `nightly` channel. [`.github/workflows/nightly.yml:6-22`]()

Title: Tag-to-Release Workflow and Follow-up Jobs

```mermaid
flowchart TD
    TagPush["push tag v0.* or v1.*"] --> ReleaseJob["Release job"]
    ReleaseJob --> Publish["publish.yml git_ref and channel release"]
    Publish --> WebsiteReset["release_website.yml"]
    Publish --> Housekeeping["release_housekeeping.yml"]
    Publish --> HelmCheck["prepare-helm-release"]
    Publish --> Homebrew["release-homebrew"]
    Housekeeping --> HelmCheck
```

Sources: [.github/workflows/release.yml:6-32](), [.github/workflows/release.yml:34-81](), [.github/workflows/release.yml:83-135]()

### Metadata generation

The release workflow passes `github.ref` as `git_ref` and the literal `release` as `channel` to `publish.yml`; the nightly workflow passes the current ref and `nightly`. The supplied contents do not include the `publish.yml` implementation or the body of `vdev/src/commands/build/publish_metadata.rs`, so the metadata fields and their generation steps cannot be confirmed here. [`.github/workflows/release.yml:18-22`]() [`.github/workflows/nightly.yml:18-22`]()

### Release follow-up

After the main `Release` job, `reset-website` invokes `release_website.yml` with the tag and release commit. `housekeeping` depends on both `Release` and `reset-website`. For the canonical repository, `prepare-helm-release` waits for `Release` and `housekeeping`; it checks that the tag is a stable `vMAJOR.MINOR.PATCH` tag and that it is the latest release before dispatching the Helm chart preparation workflow. [`.github/workflows/release.yml:23-32`]() [`.github/workflows/release.yml:34-81`]() [`.github/workflows/release.yml:126-135`]()

The Homebrew follow-up also requires a stable version tag, then dispatches the `homebrew-brew` release workflow with the version input. [`.github/workflows/release.yml:83-124`]()

Sources: [.github/workflows/release.yml:18-32](), [.github/workflows/release.yml:34-81](), [.github/workflows/release.yml:83-135](), [.github/workflows/nightly.yml:18-22]()

## Artifact Distribution

### Docker image publishing

The release and nightly workflows grant `packages: write`, with the release workflow comment identifying GitHub Container Registry (GHCR) as a destination. The `vdev` CLI test list includes a `release docker` command. The supplied contents do not show the Docker build script or image-publishing implementation, so image variants, supported architectures, tags, and registry destinations beyond the GHCR permission comment are not detailed here. [`.github/workflows/release.yml:13-18`]() [`.github/workflows/nightly.yml:11-22`]() [vdev/src/commands/mod.rs:122-129]()

### S3 and release assets

`scripts/release-s3.sh` stages files from `target/artifacts` in temporary directories and uploads them to the `dd-cose-releases` bucket. Its `s3_copy` helper invokes `aws s3 cp` with server-side encryption enabled. [scripts/release-s3.sh:20-25]() [scripts/release-s3.sh:54-58]()

Publication behavior depends on `CHANNEL`:

| Channel | S3 destination behavior | Verification |
|---|---|---|
| `nightly` | Renames staged artifact versions to `nightly`, then uploads to `vector/nightly/$DATE` and `vector/nightly/latest`. [scripts/release-s3.sh:60-67]() [scripts/release-s3.sh:98-107]() | Waits for `VERIFY_TIMEOUT` and compares downloaded artifacts against staged files, including dated and `latest` Linux archive paths. [scripts/release-s3.sh:109-120]() |
| `release` | Uploads artifacts beneath `vector/$VERSION`, then creates versionless aliases as copies in that version prefix. [scripts/release-s3.sh:27-47]() [scripts/release-s3.sh:122-126]() | Waits for `VERIFY_TIMEOUT` and verifies the versioned Linux archive. [scripts/release-s3.sh:128-133]() |
| `custom` | Uploads artifacts beneath `vector/custom/$VERSION`. [scripts/release-s3.sh:135-140]() | Waits for `VERIFY_TIMEOUT` and verifies the Linux archive. [scripts/release-s3.sh:142-147]() |

For release aliases, the script copies files rather than relying on redirects because the S3 REST endpoint does not follow website redirects. [scripts/release-s3.sh:27-37]() Artifact verification retries download or content mismatches up to seven times, with an increasing delay between attempts. [scripts/release-s3.sh:70-92]()

The provided contents do not show ECR publication or establish an ECR distribution path.

Sources: [.github/workflows/release.yml:13-18](), [.github/workflows/nightly.yml:11-22](), [vdev/src/commands/mod.rs:122-129](), [scripts/release-s3.sh:20-47](), [scripts/release-s3.sh:54-92](), [scripts/release-s3.sh:98-149]()

### Release preparation (`vdev`)

The `vdev release prepare` implementation defines CLI options for version selection and a `--dry-run` mode. Without an explicit version, a non-dry run requires a clean checkout on `master`, fetches the remote master and tags, and checks that local `HEAD` matches `origin/master`. With an explicit version, it fetches and checks out the main branch. [vdev/src/commands/release/prepare.rs:22-31]() [vdev/src/commands/release/prepare.rs:43-73]()

`Cli::exec` resolves the Vector and VRL versions, derives a `vMAJOR.MINOR` release branch and a preparation branch, and constructs a `Prepare` value. `Prepare::run` sequences branch creation, Vector version preparation, VRL pinning, release CUE generation, updates to the Kubernetes CLI CUE reference and `distribution/install.sh`, and publishing the release preparation. [vdev/src/commands/release/prepare.rs:74-108]() [vdev/src/commands/release/prepare.rs:111-125]()

`prepare_vector_version` updates the workspace package version from the expected `-dev` version to the release version and runs `cargo update -p vector`. [vdev/src/commands/release/prepare.rs:161-174]() The CUE generator reads changelog fragments, validates and renders release data, writes a release CUE file and release stub, formats the CUE file on a best-effort basis, and refreshes `versions.cue`. [vdev/src/commands/release/generate_cue.rs:77-123]() [vdev/src/commands/release/generate_cue.rs:184-199]()

Sources: [vdev/src/commands/release/prepare.rs:22-31](), [vdev/src/commands/release/prepare.rs:43-125](), [vdev/src/commands/release/prepare.rs:161-174](), [vdev/src/commands/release/generate_cue.rs:77-123](), [vdev/src/commands/release/generate_cue.rs:184-199]()

## Release Preparation and Publication Workflow

The minor-release checklist describes preparation through the GitHub Actions `Prepare release` workflow. For a minor release, maintainers review the generated website preparation PR and then squash-merge it directly into `master` on release day. That merge triggers the `Tag approved release` workflow, which creates the tag and release branch at the merge commit; the tag starts the release workflow. [`.github/ISSUE_TEMPLATE/minor-release.md:8-29`]() [`.github/ISSUE_TEMPLATE/minor-release.md:37-47`]()

The checklist instructs maintainers to keep the release freeze active until both release housekeeping and the Kubernetes manifests push have completed. After publication, maintainers confirm the release changelog, Homebrew release, Linux packages, Helm chart release, and manifests workflow, then wait for the unfreeze workflow to finalize the release. [`.github/ISSUE_TEMPLATE/minor-release.md:31-35`]() [`.github/ISSUE_TEMPLATE/minor-release.md:46-57`]()

The patch-release checklist describes a separate preparation path: create a preparation branch from the current release branch, cherry-pick release-milestone commits, update version and release documentation, and open a PR against the release branch. On release day, the checklist calls for rebasing and merging the preparation branch, tagging the release, and waiting for the release workflow. [`.github/ISSUE_TEMPLATE/patch-release.md:20-39`]() [`.github/ISSUE_TEMPLATE/patch-release.md:41-59`]()

Title: Minor Release Preparation and Publication

```mermaid
sequenceDiagram
    participant Maintainer as "Maintainer"
    participant Vdev as "cargo vdev release prepare"
    participant PreparePR as "prepare-v-website PR"
    participant Master as "master"
    participant TagWorkflow as "Tag approved release workflow"
    participant ReleaseWorkflow as "release.yml"
    participant Followups as "Website Helm Homebrew housekeeping"

    Maintainer->>Vdev: "Prepare release"
    Vdev->>PreparePR: "Generate and publish preparation changes"
    Maintainer->>PreparePR: "Review and approve"
    Maintainer->>Master: "Squash-merge on release day"
    Master->>TagWorkflow: "Merge triggers tag workflow"
    TagWorkflow->>ReleaseWorkflow: "Create tag at merge commit"
    ReleaseWorkflow->>Followups: "Publish and run follow-up jobs"
```

Sources: [vdev/src/commands/release/prepare.rs:111-125](), [.github/ISSUE_TEMPLATE/minor-release.md:17-29](), [.github/ISSUE_TEMPLATE/minor-release.md:37-47](), [.github/workflows/release.yml:6-32]()

## Release Notes and Website Data

`generate_cue::run` validates that the release is a single version bump, reads changelog fragments, prepares any breaking-change or VRL migration guide content, and renders the release description and CUE data. It writes the generated release CUE file and release stub, formats the CUE file when possible, and refreshes the versions reference. [vdev/src/commands/release/generate_cue.rs:77-123]() [vdev/src/commands/release/generate_cue.rs:127-199]()

The release page template loads the release data by version and renders the release date, description, highlights, changelog groups, and breaking changes. It associates breaking-change entries with an upgrade guide when one is available. [website/layouts/releases/single.html:6-23]() [website/layouts/releases/single.html:92-137]()

Sources: [vdev/src/commands/release/generate_cue.rs:77-123](), [vdev/src/commands/release/generate_cue.rs:127-199](), [website/layouts/releases/single.html:6-23](), [website/layouts/releases/single.html:92-137]()

## Workflow summary

The code-supported flow begins with release preparation, continues through a tag-triggered call to the reusable publishing workflow, and runs post-release jobs for website updates, housekeeping, and eligible Helm and Homebrew releases. Nightly publishing uses the same reusable workflow with a different channel. S3 publication stages `target/artifacts`, selects a destination based on the channel, and verifies downloaded artifacts. [vdev/src/commands/release/prepare.rs:111-125]() [`.github/workflows/release.yml:6-32`]() [`.github/workflows/release.yml:34-135`]() [`.github/workflows/nightly.yml:6-22`]() [scripts/release-s3.sh:54-58]() [scripts/release-s3.sh:98-149]()

Sources: [vdev/src/commands/release/prepare.rs:111-125](), [.github/workflows/release.yml:6-32](), [.github/workflows/release.yml:34-135](), [.github/workflows/nightly.yml:6-22](), [scripts/release-s3.sh:54-58](), [scripts/release-s3.sh:98-149]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-3rdparty.csv](LICENSE-3rdparty.csv)
- [agents/skills/vector-components-maturity-eval/SKILL.md](agents/skills/vector-components-maturity-eval/SKILL.md)
- [deny.toml](deny.toml)
- [docs/DEVELOPING.md](docs/DEVELOPING.md)
- [lib/codecs/Cargo.toml](lib/codecs/Cargo.toml)
- [lib/codecs/benches/codecs/newline_bytes.rs](lib/codecs/benches/codecs/newline_bytes.rs)
- [lib/codecs/src/decoding/decompression.rs](lib/codecs/src/decoding/decompression.rs)
- [lib/codecs/src/encoding/format/syslog.rs](lib/codecs/src/encoding/format/syslog.rs)
- [lib/docs-renderer/Cargo.toml](lib/docs-renderer/Cargo.toml)
- [lib/file-source/Cargo.toml](lib/file-source/Cargo.toml)
- [lib/k8s-e2e-tests/Cargo.toml](lib/k8s-e2e-tests/Cargo.toml)
- [lib/k8s-test-framework/Cargo.toml](lib/k8s-test-framework/Cargo.toml)
- [lib/loki-logproto/Cargo.toml](lib/loki-logproto/Cargo.toml)
- [lib/opentelemetry-proto/Cargo.toml](lib/opentelemetry-proto/Cargo.toml)
- [lib/opentelemetry-proto/src/typed_trace/convert/decode.rs](lib/opentelemetry-proto/src/typed_trace/convert/decode.rs)
- [lib/opentelemetry-proto/src/typed_trace/convert/synthesize.rs](lib/opentelemetry-proto/src/typed_trace/convert/synthesize.rs)
- [lib/opentelemetry-proto/src/typed_trace/tests.rs](lib/opentelemetry-proto/src/typed_trace/tests.rs)
- [lib/prometheus-parser/Cargo.toml](lib/prometheus-parser/Cargo.toml)
- [lib/vector-api-client/Cargo.toml](lib/vector-api-client/Cargo.toml)
- [lib/vector-buffers/Cargo.toml](lib/vector-buffers/Cargo.toml)
- [lib/vector-common/Cargo.toml](lib/vector-common/Cargo.toml)
- [lib/vector-common/src/decompression.rs](lib/vector-common/src/decompression.rs)
- [lib/vector-config-common/Cargo.toml](lib/vector-config-common/Cargo.toml)
- [lib/vector-config-macros/Cargo.toml](lib/vector-config-macros/Cargo.toml)
- [lib/vector-config/Cargo.toml](lib/vector-config/Cargo.toml)
- [lib/vector-core/Cargo.toml](lib/vector-core/Cargo.toml)
- [lib/vector-core/src/event/lua/event.rs](lib/vector-core/src/event/lua/event.rs)
- [lib/vector-core/src/event/lua/log.rs](lib/vector-core/src/event/lua/log.rs)
- [lib/vector-core/src/event/lua/metric.rs](lib/vector-core/src/event/lua/metric.rs)
- [lib/vector-core/src/event/lua/util.rs](lib/vector-core/src/event/lua/util.rs)
- [lib/vector-lookup/Cargo.toml](lib/vector-lookup/Cargo.toml)
- [lib/vector-stream/Cargo.toml](lib/vector-stream/Cargo.toml)
- [lib/vector-tap/Cargo.toml](lib/vector-tap/Cargo.toml)
- [src/internal_events/lua.rs](src/internal_events/lua.rs)
- [src/transforms/lua/v1/mod.rs](src/transforms/lua/v1/mod.rs)
- [src/transforms/lua/v2/mod.rs](src/transforms/lua/v2/mod.rs)
- [vdev/Cargo.toml](vdev/Cargo.toml)
- [vdev/src/commands/build/vector.rs](vdev/src/commands/build/vector.rs)
- [vdev/src/commands/check/rust.rs](vdev/src/commands/check/rust.rs)
- [vdev/src/commands/crate_versions.rs](vdev/src/commands/crate_versions.rs)

</details>



## Purpose and scope

This page describes the dependency-management mechanisms visible in the supplied repository files: Cargo workspace dependency declarations and lockfile, `cargo-deny` license and advisory policy, third-party license reporting and packaging, and the protobuf-related dependencies used by workspace crates. The supplied material identifies `.github/dependabot.yml` and `proto/` as relevant areas, but does not include their contents; their specific rules and schema-management workflow therefore cannot be established here.

Sources: [Cargo.toml:100-194](), [Cargo.lock:1-15](), [deny.toml:1-44](), [LICENSE-3rdparty.csv:1-3]()

## Overview

The root `Cargo.toml` defines a workspace and centralizes shared dependency declarations in `[workspace.dependencies]`. Workspace crates can inherit those declarations, while Cargo records resolved package versions and checksums in the generated `Cargo.lock` file. The repository also has a `deny.toml` policy for license and advisory checks, a third-party license inventory, and packaging metadata that includes license materials in DEB packages. [Cargo.toml:100-194]()[Cargo.lock:1-15]()[deny.toml:1-44]()[LICENSE-3rdparty.csv:1-3]()

Sources: [Cargo.toml:100-194](), [Cargo.lock:1-15](), [deny.toml:1-44](), [LICENSE-3rdparty.csv:1-3]()

### Dependency-management entities

The following diagram maps repository-level dependency-management concepts to the Cargo and license-report entities shown in the supplied files.

**Diagram: Workspace and license-management entities**

```mermaid
flowchart LR
    RootCargo["Cargo.toml"]
    WorkspaceMembers["[workspace].members"]
    SharedDependencies["[workspace.dependencies]"]
    VectorCoreManifest["lib/vector-core/Cargo.toml"]
    CodecsManifest["lib/codecs/Cargo.toml"]
    CargoLock["Cargo.lock"]
    DenyPolicy["deny.toml"]
    LicenseInventory["LICENSE-3rdparty.csv"]
    DebAssets["package.metadata.deb.assets"]

    RootCargo --> WorkspaceMembers
    RootCargo --> SharedDependencies
    SharedDependencies --> VectorCoreManifest
    SharedDependencies --> CodecsManifest
    RootCargo --> CargoLock
    DenyPolicy --> LicenseInventory
    LicenseInventory --> DebAssets
```

The diagram distinguishes declarations and artifacts: the manifests declare dependencies, the lockfile records resolved package data, `deny.toml` defines policy, and packaging metadata names license files and the CSV as package assets. The supplied excerpts do not show the command or CI job that connects these steps. [Cargo.toml:100-194]()[lib/vector-core/Cargo.toml:11-63]()[lib/codecs/Cargo.toml:15-63]()[Cargo.lock:1-15]()[deny.toml:1-29]()

Sources: [Cargo.toml:100-194](), [lib/vector-core/Cargo.toml:11-63](), [lib/codecs/Cargo.toml:15-63](), [Cargo.lock:1-15](), [deny.toml:1-29]()

## Workspace dependency management

The root `Cargo.toml` lists the workspace members and begins a shared `[workspace.dependencies]` table. Workspace members use Cargo manifests to declare their own dependencies; for example, `lib/vector-core/Cargo.toml` and `lib/codecs/Cargo.toml` reference shared dependencies with workspace inheritance, alongside crate-specific dependencies. [Cargo.toml:100-194]()[lib/vector-core/Cargo.toml:11-63]()[lib/codecs/Cargo.toml:15-63]()

The supplied root manifest excerpt shows workspace entries including `protobuf`, `prost`, `prost-build`, and `prost-reflect` among the shared dependency declarations. The lockfile is marked automatically generated and includes package versions, sources, checksums, and dependency lists. [Cargo.toml:165-194]()[Cargo.lock:1-19]()

### Centralized declarations and crate manifests

| Repository entity | Role evidenced in the supplied files |
|---|---|
| `Cargo.toml` | Declares workspace members and shared dependencies. [Cargo.toml:100-194]() |
| `lib/vector-core/Cargo.toml` | Declares crate dependencies, including workspace-inherited dependencies and `prost`/`prost-types`; declares `prost-build` as a build dependency. [lib/vector-core/Cargo.toml:11-73]() |
| `lib/codecs/Cargo.toml` | Declares codec dependencies including workspace-inherited `prost` and `prost-reflect`. [lib/codecs/Cargo.toml:15-63]() |
| `lib/vector-api-client/Cargo.toml` | Declares `prost`, `prost-types`, `tonic-prost-build`, and `prost-build` dependencies. [lib/vector-api-client/Cargo.toml:12-38]() |
| `Cargo.lock` | Records generated resolution data, including package name, version, source, checksum, and dependency entries in the shown portion. [Cargo.lock:1-19]() |

Sources: [Cargo.toml:100-194](), [lib/vector-core/Cargo.toml:11-73](), [lib/codecs/Cargo.toml:15-63](), [lib/vector-api-client/Cargo.toml:12-38](), [Cargo.lock:1-19]()

### Dependency declaration flow

**Diagram: Cargo dependency declarations and resolution artifacts**

```mermaid
flowchart TD
    RootManifest["Cargo.toml"]
    WorkspaceTable["[workspace.dependencies]"]
    MemberManifest["Workspace crate Cargo.toml"]
    WorkspaceInheritance["workspace = true"]
    CargoResolution["Cargo dependency resolution"]
    Lockfile["Cargo.lock"]

    RootManifest --> WorkspaceTable
    WorkspaceTable --> MemberManifest
    MemberManifest --> WorkspaceInheritance
    WorkspaceInheritance --> CargoResolution
    CargoResolution --> Lockfile
```

The manifests show shared declarations and workspace inheritance, and the lockfile identifies itself as automatically generated. The supplied files do not show the exact Cargo commands or CI workflow that produce or validate the lockfile. [Cargo.toml:165-194]()[lib/vector-core/Cargo.toml:11-63]()[Cargo.lock:1-15]()

Sources: [Cargo.toml:165-194](), [lib/vector-core/Cargo.toml:11-63](), [Cargo.lock:1-15]()

## License compliance

### `cargo-deny` policy

`deny.toml` defines an explicit `[licenses].allow` list. It also sets `private = { ignore = true }` and records case-by-case MPL-2.0 exceptions for named packages. The policy comments explain that MPL-2.0 packages are added case by case and that compliance depends on not modifying their source files. [deny.toml:1-29]()

The shown allow list includes `0BSD`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `BSL-1.0`, `CC0-1.0`, `CDLA-Permissive-2.0`, `ISC`, `MIT`, `MIT-0`, `BlueOak-1.0.0`, `Unicode-3.0`, `Unicode-DFS-2016`, and `Zlib`. The supplied configuration does not list OpenSSL in this allow list. [deny.toml:1-17]()

| Policy element | Configuration shown |
|---|---|
| Allowed license identifiers | Explicit list in `[licenses].allow`. [deny.toml:1-17]() |
| Private packages | `private.ignore` is set to `true`. [deny.toml:19]() |
| MPL-2.0 exceptions | Exceptions name `colored`, `vector-common-macros`, `vector-config-common`, `vector-config-macros`, and `vrl`. [deny.toml:21-29]() |

Sources: [deny.toml:1-29]()

### Advisory exceptions

The `[advisories]` section contains an `ignore` list with advisory IDs and reasons. The supplied entries document cases such as unpatched upstream issues, unmaintained dependencies, affected transitive dependency paths, and migration or compatibility constraints. These entries are explicit exceptions in the configuration; the supplied excerpt does not establish the CI command or workflow that evaluates them. [deny.toml:31-44]()

| Advisory ID | Recorded reason, summarized |
|---|---|
| `RUSTSEC-2023-0071` | RSA Marvin issue; upstream unpatched. [deny.toml:32-34]() |
| `RUSTSEC-2024-0388` | `derivative` is unmaintained. [deny.toml:33-35]() |
| `RUSTSEC-2024-0449` | `unsafe-libyaml` is unmaintained, with the reason describing its use through YAML dependencies and pending migration. [deny.toml:34-36]() |
| `RUSTSEC-2026-0235` | `rkyv 0.7` issue; upgrading the buffer serialization dependency requires a breaking migration. [deny.toml:35-37]() |
| `RUSTSEC-2026-0391` and `RUSTSEC-2026-0403` | Reasons describe affected `zstd`/`zstd-safe` transitive paths and the usage believed to be unaffected. [deny.toml:37-40]() |
| `RUSTSEC-2026-0542`, `RUSTSEC-2026-0543`, and `RUSTSEC-2026-0555` | Reasons describe `humantime`, `chrono`, and `chrono-tz` maintenance concerns and migration scope. [deny.toml:41-44]() |

Sources: [deny.toml:31-44]()

## Third-party license inventory and distribution

`LICENSE-3rdparty.csv` is a comma-separated inventory with the columns `Component`, `Origin`, `License`, and `Copyright`. The supplied rows illustrate that entries can record a single license identifier or an expression containing alternatives, such as `MIT OR Apache-2.0`. [LICENSE-3rdparty.csv:1-10]()

The root package’s DEB metadata includes `licenses/*` as package assets under `/usr/share/vector/licenses/`, along with `NOTICE` and `LICENSE-3rdparty.csv`. This establishes that the DEB packaging configuration includes those materials; the supplied files do not show how the license directory or CSV is generated. [Cargo.toml:56-71]()

| Artifact | Evidence and distribution role |
|---|---|
| `LICENSE-3rdparty.csv` | Lists third-party component, origin, license, and copyright fields. [LICENSE-3rdparty.csv:1-10]() |
| `licenses/*` | Included by DEB metadata as files under `/usr/share/vector/licenses/`. [Cargo.toml:56-70]() |
| `NOTICE` | Included by DEB metadata under `/usr/share/vector/NOTICE`. [Cargo.toml:67-70]() |
| `LICENSE-3rdparty.csv` package asset | Included by DEB metadata under `/usr/share/vector/LICENSE-3rdparty.csv`. [Cargo.toml:67-70]() |

Sources: [LICENSE-3rdparty.csv:1-10](), [Cargo.toml:56-71]()

## Automated dependency updates

The repository includes `.github/dependabot.yml` among the dependency-management files, but its contents were not supplied. Consequently, update schedules, ecosystems, grouping rules, labels, commit-message settings, and version-update behavior cannot be documented from the available evidence.

Sources: .github/dependabot.yml is listed among the additional files, but its contents and line numbers were not supplied.

## Protobuf schema and build dependency management

The supplied manifests show protobuf-related build and runtime dependencies, but do not include `proto/` schema files, protobuf CI configuration, or code-generation implementations. They therefore support documenting dependency declarations, not schema compatibility rules, generated-code ownership, or update procedures.

`lib/vector-core/Cargo.toml` declares `prost` and `prost-types` as dependencies and `prost-build` as a build dependency. `lib/vector-api-client/Cargo.toml` declares `prost`, `prost-types`, `tonic-prost-build`, and `prost-build`. `lib/codecs/Cargo.toml` declares `prost` and `prost-reflect`. The root workspace manifest also lists `protobuf` as a shared dependency. [Cargo.toml:165-194]()[lib/vector-core/Cargo.toml:38-40]()[lib/vector-core/Cargo.toml:72-74]()[lib/vector-api-client/Cargo.toml:12-18]()[lib/vector-api-client/Cargo.toml:36-38]()[lib/codecs/Cargo.toml:38-43]()

### Protobuf dependency entities

**Diagram: Protobuf dependencies mapped to workspace crates**

```mermaid
flowchart LR
    RootCargo["Cargo.toml"]
    SharedProtobuf["protobuf"]
    VectorCoreManifest["lib/vector-core/Cargo.toml"]
    ApiClientManifest["lib/vector-api-client/Cargo.toml"]
    CodecsManifest["lib/codecs/Cargo.toml"]
    Prost["prost"]
    ProstTypes["prost-types"]
    ProstBuild["prost-build"]
    TonicProstBuild["tonic-prost-build"]
    ProstReflect["prost-reflect"]

    RootCargo --> SharedProtobuf
    VectorCoreManifest --> Prost
    VectorCoreManifest --> ProstTypes
    VectorCoreManifest --> ProstBuild
    ApiClientManifest --> Prost
    ApiClientManifest --> ProstTypes
    ApiClientManifest --> ProstBuild
    ApiClientManifest --> TonicProstBuild
    CodecsManifest --> Prost
    CodecsManifest --> ProstReflect
```

This maps manifest declarations only. It does not assert which schemas are compiled, where generated code is emitted, or how schema changes are validated; those details require the omitted schema and build/workflow files. [Cargo.toml:165-194]()[lib/vector-core/Cargo.toml:38-40]()[lib/vector-core/Cargo.toml:72-74]()[lib/vector-api-client/Cargo.toml:12-18]()[lib/vector-api-client/Cargo.toml:36-38]()[lib/codecs/Cargo.toml:38-43]()

Sources: [Cargo.toml:165-194](), [lib/vector-core/Cargo.toml:38-40](), [lib/vector-core/Cargo.toml:72-74](), [lib/vector-api-client/Cargo.toml:12-18](), [lib/vector-api-client/Cargo.toml:36-38](), [lib/codecs/Cargo.toml:38-43]()

---

# Page: Contributing and RFC Process

# Contributing and RFC Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [changelog.d/README.md](changelog.d/README.md)
- [docs/REVIEWING.md](docs/REVIEWING.md)
- [docs/RUST_STYLE.md](docs/RUST_STYLE.md)
- [docs/USER_EXPERIENCE_DESIGN.md](docs/USER_EXPERIENCE_DESIGN.md)
- [docs/specs/component.md](docs/specs/component.md)
- [docs/specs/configuration.md](docs/specs/configuration.md)
- [docs/specs/instrumentation.md](docs/specs/instrumentation.md)
- [docs/specs/target.md](docs/specs/target.md)
- [lib/vector-core/src/event/typed_trace/attributes.rs](lib/vector-core/src/event/typed_trace/attributes.rs)
- [lib/vector-core/src/event/typed_trace/enums.rs](lib/vector-core/src/event/typed_trace/enums.rs)
- [lib/vector-core/src/event/typed_trace/flags.rs](lib/vector-core/src/event/typed_trace/flags.rs)
- [lib/vector-core/src/event/typed_trace/ids.rs](lib/vector-core/src/event/typed_trace/ids.rs)
- [lib/vector-core/src/event/typed_trace/mod.rs](lib/vector-core/src/event/typed_trace/mod.rs)
- [lib/vector-core/src/event/typed_trace/span.rs](lib/vector-core/src/event/typed_trace/span.rs)
- [vdev/src/commands/build/component_docs/schema_enum.rs](vdev/src/commands/build/component_docs/schema_enum.rs)
- [vdev/src/commands/build/debian_maintainer_scripts.rs](vdev/src/commands/build/debian_maintainer_scripts.rs)
- [vdev/src/commands/build/manifests.rs](vdev/src/commands/build/manifests.rs)
- [vdev/src/commands/changelog/mod.rs](vdev/src/commands/changelog/mod.rs)
- [vdev/src/commands/check/changelog_fragments.rs](vdev/src/commands/check/changelog_fragments.rs)
- [vdev/src/commands/check/events.rs](vdev/src/commands/check/events.rs)
- [vdev/src/commands/style.rs](vdev/src/commands/style.rs)
- [vdev/tests/changelog_fragments.rs](vdev/tests/changelog_fragments.rs)
- [website/AGENTS.md](website/AGENTS.md)

</details>



## Purpose and Scope

This document specifies the contribution guidelines, pull request workflows, code styling rules, specification compliance requirements, and the changelog/RFC processes for the Vector project. It is intended for onboarding developers and contributors to align with Vector's quality standards, automation tools (such as `vdev`), and review processes.

Sources: [CONTRIBUTING.md:1-43](), [AGENTS.md:1-12]()

---

## 1. Contribution Workflow and Pull Request Lifecycle

Contributing to Vector follows a structured path from issue discussion to code implementation, local pre-push validation, and pull request review.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Issue Phase"]
        A["OpenGitHubIssue"] --> B["ForkAndBranch"]
    end

    subgraph CodeEntitySpace ["Code & CI Validation Pipeline"]
        B --> C["MakeFmtCode"]
        C --> D["PrePushHookScript"]
        D --> E["vdevCheckChangelogFragments"]
        E --> F["GitHubPullRequestTemplate"]
    end

    A:::class1
    B:::class1
    C:::class2
    D:::class2
    E:::class2
    F:::class2
```
*Diagram 1: Pull Request Workflow bridging natural language task definition to `vdev` validation and CI checks.*

Sources: [CONTRIBUTING.md:44-100](), [.github/PULL_REQUEST_TEMPLATE.md:1-30](), [vdev/src/commands/check/changelog_fragments.rs:20-30]()

### Git Branches, Commits, and Pre-Push Hooks
All contributions must be developed on feature branches and submitted as pull requests [CONTRIBUTING.md:102-104](). Commits should be small, focused, and tell a clear story [CONTRIBUTING.md:116-118](). 

Contributors are strongly encouraged to install a pre-push Git hook at `.git/hooks/pre-push` to execute local verification commands automatically before pushing [CONTRIBUTING.md:121-148](), executing:
- `make fmt` [CONTRIBUTING.md:137]()
- `make check-licenses` [CONTRIBUTING.md:142]()
- `make check-fmt` [CONTRIBUTING.md:143]()
- `make check-clippy` [CONTRIBUTING.md:144]()
- `make check-generated-docs` [CONTRIBUTING.md:145]()
- `make check-actionlint` [CONTRIBUTING.md:147]()

Sources: [CONTRIBUTING.md:100-148]()

---

## 2. Code Style, Specifications, and Linting

Vector enforces strict coding standards for Rust, component architectures, configuration options, and internal event instrumentation.

### Rust Coding Conventions
Rust source files must follow the guidelines specified in `docs/RUST_STYLE.md`:
- **Imports (`use`)**: All `use` statements must reside at the top of the file/module or inside `mod tests` [docs/RUST_STYLE.md:8-10](). Group imports as `std` -> external crates -> internal (`crate::`) [docs/RUST_STYLE.md:38](). Import unused traits as `use std::io::Write as _` [docs/RUST_STYLE.md:42-49]().
- **Unit Tests**: Unit tests live in the same source file within a `#[cfg(test)] mod tests` submodule at the bottom of the file [docs/RUST_STYLE.md:54-58]().
- **Logging & Tracing**: Utilize the `tracing` framework structured macros (`trace!`, `debug!`, `info!`, `warn!`, `error!`) with explicit key-value fields rather than string interpolation [docs/RUST_STYLE.md:81-91]().
- **Metrics**: Update internal metrics using typed wrappers (`counter!`, `gauge!`, `histogram!`) re-exported via `vector_lib` [docs/RUST_STYLE.md:133-138](). Raw metric names are disallowed by `clippy.toml` [docs/RUST_STYLE.md:138]().

Sources: [docs/RUST_STYLE.md:1-177]()

### Component, Configuration, and Instrumentation Specifications
New sources, transforms, and sinks must comply with core architectural specifications:
- **Component Specification (`docs/specs/component.md`)**: Defines structural naming rules (sources/sinks as lowercase nouns; transforms as verbs) and required operational requirements like health checks and finalization [docs/specs/component.md:53-70]() [docs/specs/component.md:27-29]().
- **Configuration Specification (`docs/specs/configuration.md`)**: Mandates snake_case for entity and option naming, strong typing, and explicit time unit suffixes (`_secs`, `_ms`, `_ns`) [docs/specs/configuration.md:73-88]().
- **Instrumentation Specification (`docs/specs/instrumentation.md`)**: Requires event-driven telemetry following the `<Namespace><Noun><Verb>[Error]` template for internal events and Prometheus-compliant snake_case naming for metrics (`<namespace>_<name>_<unit>_total`) [docs/specs/instrumentation.md:40-65]().

Sources: [docs/specs/component.md:1-31](), [docs/specs/configuration.md:1-88](), [docs/specs/instrumentation.md:1-65]()

---

## 3. Changelog and Deprecation Enforcement

Vector employs a towncrier-based changelog collection mechanism (`changelog.d/`) to automatically aggregate release notes and generate upgrade guides [changelog.d/README.md:1-7]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & CLI Interface"]
        A["vdevChangelogNew"] --> B["MarkdownFragmentFile"]
    end

    subgraph CodeEntitySpace ["Changelog Parsing & Validation Crate"]
        B --> C["check_changelog_fragments"]
        C --> D["BreakingSections"]
        D --> E["parse_breaking_sections"]
        E --> F["is_valid_anchor"]
    end

    A:::class1
    B:::class1
    C:::class2
    D:::class2
    E:::class2
    F:::class2
```
*Diagram 2: Changelog validation mapping CLI scaffolds to verification functions and section parsers.*

Sources: [changelog.d/README.md:25-38](), [vdev/src/commands/check/changelog_fragments.rs:70-98](), [vdev/src/commands/changelog/mod.rs:59-114]()

### Fragment Scaffolding and Validation
Every pull request introducing user-facing changes must include a changelog fragment in `changelog.d/` or a deprecation notice in `deprecation.d/` [changelog.d/README.md:45-51]() [.github/PULL_REQUEST_TEMPLATE.md:15-21](). 

Developers scaffold fragments using `vdev`:
```bash
vdev changelog new <type> <slug>
```
Valid fragment types include `breaking`, `security`, `feature`, `enhancement`, and `fix` [changelog.d/README.md:96-104]().

The validation logic implemented in `vdev/src/commands/check/changelog_fragments.rs` ensures that:
- Every PR (unless labeled `no-changelog`) adds at least one valid fragment file [vdev/src/commands/check/changelog_fragments.rs:52-61]().
- Breaking fragments (`*.breaking.md`) are parsed by `parse_breaking_sections` [vdev/src/commands/changelog/mod.rs:135-181]() to guarantee a valid H1 title, a `## Summary` section, and a `## Migration` section.
- Anchors are validated via `is_valid_anchor` to avoid collisions with reserved headings [vdev/src/commands/changelog/mod.rs:74-114]().

Sources: [changelog.d/README.md:1-188](), [vdev/src/commands/check/changelog_fragments.rs:1-157](), [vdev/src/commands/changelog/mod.rs:1-181]()

---

## 4. The RFC and Design Proposal Process

For major architectural additions, breaking changes, or new paradigms spanning multiple subsystems, Vector utilizes an RFC (Request for Comments) and design-proposal process.

- **Proposal Submissions**: Contributors author a design document outlining the technical motivation, proposed API design, alternative solutions, and anticipated maintenance burden.
- **Review and Consensus**: Maintainers and core contributors evaluate the RFC against Vector's design principles (performance, safety, opinionated UX) [docs/USER_EXPERIENCE_DESIGN.md:42-130]().
- **Implementation**: Upon approval, the design proposal serves as the blueprint for pull requests, testing infrastructure, and documentation generation.

Sources: [CONTRIBUTING.md:44-57](), [docs/USER_EXPERIENCE_DESIGN.md:1-130]()

---

# Page: Enrichment Tables and Configuration Reference

# Enrichment Tables and Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/global_options.rs](lib/vector-core/src/config/global_options.rs)
- [src/enrichment_tables/file.rs](src/enrichment_tables/file.rs)
- [src/enrichment_tables/geoip.rs](src/enrichment_tables/geoip.rs)
- [src/enrichment_tables/memory/bloom_table.rs](src/enrichment_tables/memory/bloom_table.rs)
- [src/enrichment_tables/memory/config.rs](src/enrichment_tables/memory/config.rs)
- [src/enrichment_tables/memory/cuckoo_table.rs](src/enrichment_tables/memory/cuckoo_table.rs)
- [src/enrichment_tables/memory/internal_events.rs](src/enrichment_tables/memory/internal_events.rs)
- [src/enrichment_tables/memory/mod.rs](src/enrichment_tables/memory/mod.rs)
- [src/enrichment_tables/memory/source.rs](src/enrichment_tables/memory/source.rs)
- [src/enrichment_tables/memory/table.rs](src/enrichment_tables/memory/table.rs)
- [src/enrichment_tables/mmdb.rs](src/enrichment_tables/mmdb.rs)
- [src/enrichment_tables/mod.rs](src/enrichment_tables/mod.rs)
- [website/content/en/docs/reference/configuration/_index.md](website/content/en/docs/reference/configuration/_index.md)
- [website/cue/reference/configuration.cue](website/cue/reference/configuration.cue)
- [website/cue/reference/generated/configuration.cue](website/cue/reference/generated/configuration.cue)
- [website/cue/reference/remap/functions.cue](website/cue/reference/remap/functions.cue)

</details>



This section introduces Vector’s enrichment tables, global configuration, and the CUE-based documentation schema system. It connects the runtime concepts to their configuration and documentation representations; detailed behavior is covered in the child pages.

Sources: [src/enrichment_tables/mod.rs:23-35](), [lib/vector-core/src/config/global_options.rs:60-93](), [website/cue/reference/configuration.cue:1-16]()

## Enrichment Tables

Enrichment tables provide data that can be queried while processing events. Vector’s configuration supports file-based CSV tables, MaxMind GeoIP and MMDB databases, and—in builds with the relevant feature—in-memory tables. Each table implementation conforms to the shared `Table` interface; the `EnrichmentTables` enum represents the supported configuration variants. [src/enrichment_tables/mod.rs:6-21](), [src/enrichment_tables/mod.rs:23-68]()

| Table type | High-level role | Configuration and implementation |
|---|---|---|
| `file` | Reads CSV data; configuration can specify column types for coercion. | `FileConfig`, `FileSettings` [src/enrichment_tables/file.rs:50-74]() |
| `geoip` | Reads supported MaxMind GeoIP2 and GeoLite2 databases. | `GeoipConfig`, `Geoip` [src/enrichment_tables/geoip.rs:50-76](), [src/enrichment_tables/geoip.rs:114-120]() |
| `mmdb` | Reads MaxMind-format databases beyond the GeoIP-specific table’s supported products. | `MmdbConfig`, `Mmdb` [src/enrichment_tables/mmdb.rs:16-24](), [src/enrichment_tables/mmdb.rs:49-55]() |
| `memory` | Provides dynamically populated in-memory data, with options such as TTL, size limits, and probabilistic filters. | `MemoryConfig`, `Memory` [src/enrichment_tables/memory/config.rs:31-84](), [src/enrichment_tables/memory/table.rs:118-128]() |

The table implementations are intended for lookup use in event-processing configurations. Indexing can optimize exact-match searches; range searches fall back to scanning, so table type and query conditions are related design choices. For implementation, lookup behavior, and the VRL integration details, see [Enrichment Tables](#9.1). [src/enrichment_tables/mod.rs:23-35]()

### Enrichment Table System Architecture

This diagram connects the configuration names used by operators to the Rust types that represent and implement them. The runtime lookup path is represented at the shared `Table` interface; this page’s provided code excerpts do not identify a registry implementation.

**Configuration Names and Table Implementations**

```mermaid
flowchart LR
    User["Configuration: enrichment_tables"] --> Variants["EnrichmentTables"]
    Variants --> File["FileConfig"]
    Variants --> Geoip["GeoipConfig"]
    Variants --> Mmdb["MmdbConfig"]
    Variants --> Memory["MemoryConfig"]
    File --> FileImpl["file::FileConfig"]
    Geoip --> GeoipImpl["Geoip"]
    Mmdb --> MmdbImpl["Mmdb"]
    Memory --> MemoryImpl["Memory"]
    FileImpl --> Table["Table"]
    GeoipImpl --> Table
    MmdbImpl --> Table
    MemoryImpl --> Table
```

Sources: [src/enrichment_tables/mod.rs:6-21](), [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/file.rs:65-74](), [src/enrichment_tables/geoip.rs:100-120](), [src/enrichment_tables/mmdb.rs:35-55](), [src/enrichment_tables/memory/config.rs:31-35](), [src/enrichment_tables/memory/table.rs:118-128]()

## Global Configuration and TLS

Global options establish defaults or behavior that applies across a Vector instance. The `GlobalOptions` type includes settings such as `data_dir`, wildcard matching, the default log schema, telemetry, timezone, proxy configuration, acknowledgements, and internal-metric expiration. Some component settings can override global defaults—for example, the memory table has its own optional log namespace setting. [lib/vector-core/src/config/global_options.rs:60-116](), [lib/vector-core/src/config/global_options.rs:118-154](), [src/enrichment_tables/memory/config.rs:64-67]()

The configuration reference also covers API options and advanced configuration topics such as global options and template syntax. TLS configuration and related networking topics are part of the companion reference. For details and examples, see [Global Configuration and TLS](#9.2). [website/content/en/docs/reference/configuration/_index.md:231-242](), [website/cue/reference/generated/configuration.cue:5-27]()

Sources: [lib/vector-core/src/config/global_options.rs:60-154](), [src/enrichment_tables/memory/config.rs:64-67](), [website/content/en/docs/reference/configuration/_index.md:231-242](), [website/cue/reference/generated/configuration.cue:5-27]()

## Documentation and Schema System

Vector’s configuration documentation is backed by a CUE schema layer. `website/cue/reference/configuration.cue` composes generated configuration metadata with schema-level definitions, including enrichment-table output descriptions and a manual `expire_metrics` definition. The generated configuration data includes field types, defaults, descriptions, and requirements. [website/cue/reference/configuration.cue:3-16](), [website/cue/reference/configuration.cue:17-68](), [website/cue/reference/generated/configuration.cue:3-27]()

Rust configuration types use `configurable_component` metadata, and enrichment table configuration types implement `EnrichmentTableConfig` to build runtime tables. Separately, the CUE schema for VRL functions specifies categories and function metadata such as arguments, return types, examples, and deprecation status. This links code-level configuration and function definitions to their documented representations. For broader configuration, TLS, and template details, see [Global Configuration and TLS](#9.2); for enrichment implementation details, see [Enrichment Tables](#9.1). [src/enrichment_tables/file.rs:65-74](), [src/enrichment_tables/geoip.rs:100-112](), [website/cue/reference/remap/functions.cue:14-30](), [website/cue/reference/remap/functions.cue:32-61]()

**Natural Language to Code Entity Space: Configuration Metadata**

```mermaid
flowchart LR
    Docs["Configuration reference"] --> CueConfig["website/cue/reference/configuration.cue"]
    CueConfig --> Generated["website/cue/reference/generated/configuration.cue"]
    Generated --> FileMetadata["FileConfig metadata"]
    FileMetadata --> FileType["src/enrichment_tables/file.rs"]
    Generated --> GlobalFields["global configuration fields"]
    GlobalFields --> GlobalType["GlobalOptions"]
    GlobalType --> GlobalFile["lib/vector-core/src/config/global_options.rs"]
```

Sources: [website/content/en/docs/reference/configuration/_index.md:9-10](), [website/cue/reference/configuration.cue:3-16](), [website/cue/reference/configuration.cue:17-68](), [website/cue/reference/generated/configuration.cue:3-27](), [src/enrichment_tables/file.rs:65-74](), [lib/vector-core/src/config/global_options.rs:60-93]()

**Natural Language to Code Entity Space: Enrichment and VRL Documentation**

```mermaid
flowchart LR
    EnrichmentDocs["Enrichment table reference"] --> EnrichmentEnum["EnrichmentTables"]
    EnrichmentEnum --> FileConfig["FileConfig"]
    EnrichmentEnum --> GeoipConfig["GeoipConfig"]
    EnrichmentEnum --> MmdbConfig["MmdbConfig"]
    EnrichmentEnum --> MemoryConfig["MemoryConfig"]
    VrlFunctionDocs["VRL function reference"] --> FunctionSchema["website/cue/reference/remap/functions.cue"]
    FunctionSchema --> FunctionMetadata["remap.#Function"]
    FunctionMetadata --> Categories["function_categories"]
```

Sources: [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/file.rs:65-74](), [src/enrichment_tables/geoip.rs:50-76](), [src/enrichment_tables/mmdb.rs:16-24](), [src/enrichment_tables/memory/config.rs:31-35](), [website/cue/reference/remap/functions.cue:14-30](), [website/cue/reference/remap/functions.cue:32-61]()

---

# Page: Enrichment Tables

# Enrichment Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/global_options.rs](lib/vector-core/src/config/global_options.rs)
- [src/enrichment_tables/file.rs](src/enrichment_tables/file.rs)
- [src/enrichment_tables/geoip.rs](src/enrichment_tables/geoip.rs)
- [src/enrichment_tables/memory/bloom_table.rs](src/enrichment_tables/memory/bloom_table.rs)
- [src/enrichment_tables/memory/config.rs](src/enrichment_tables/memory/config.rs)
- [src/enrichment_tables/memory/cuckoo_table.rs](src/enrichment_tables/memory/cuckoo_table.rs)
- [src/enrichment_tables/memory/internal_events.rs](src/enrichment_tables/memory/internal_events.rs)
- [src/enrichment_tables/memory/mod.rs](src/enrichment_tables/memory/mod.rs)
- [src/enrichment_tables/memory/source.rs](src/enrichment_tables/memory/source.rs)
- [src/enrichment_tables/memory/table.rs](src/enrichment_tables/memory/table.rs)
- [src/enrichment_tables/mmdb.rs](src/enrichment_tables/mmdb.rs)
- [src/enrichment_tables/mod.rs](src/enrichment_tables/mod.rs)
- [website/content/en/docs/reference/configuration/_index.md](website/content/en/docs/reference/configuration/_index.md)
- [website/cue/reference/configuration.cue](website/cue/reference/configuration.cue)
- [website/cue/reference/generated/configuration.cue](website/cue/reference/generated/configuration.cue)
- [website/cue/reference/remap/functions.cue](website/cue/reference/remap/functions.cue)

</details>



## Purpose and scope

Enrichment tables let transforms augment events with data held in configured tables, including CSV files, MaxMind databases, and in-memory storage. This page describes the table types and their configuration and lookup behavior. The code excerpts available here define the table implementations and their common `Table` interface; they do not include the `TableRegistry` implementation or the VRL lookup call sites, so registry construction and dispatch details cannot be established from these sources. [src/enrichment_tables/mod.rs:1-6](), [src/enrichment_tables/mod.rs:23-35]()

Sources: [src/enrichment_tables/mod.rs:1-6](), [src/enrichment_tables/mod.rs:23-35]()

## Architecture and Table Registry

`EnrichmentTables` is the tagged configuration enum for the available table implementations. It uses `enum_dispatch` with `EnrichmentTableConfig`, whose implementation-specific `build` methods return boxed `Table` implementations. The `Table` trait and related lookup types are re-exported from `vector_lib::enrichment`. The provided code establishes this common interface, but does not show the `TableRegistry` type or the code that connects VRL functions to registry entries. [src/enrichment_tables/mod.rs:4-10](), [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/geoip.rs:100-111](), [src/enrichment_tables/mmdb.rs:35-46]()

### Data Flow and Registry Access

Configuration selects an `EnrichmentTables` variant. The corresponding configuration builds a concrete table; for example, `GeoipConfig::build` constructs `Geoip`, and `MmdbConfig::build` constructs `Mmdb`. Those concrete types implement the shared `Table` interface. The `Table` lookup methods accept conditions, optional selected fields, and other lookup parameters; how the `TableRegistry` supplies those arguments to a lookup is not shown in the provided files. [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/geoip.rs:100-111](), [src/enrichment_tables/mmdb.rs:35-46](), [src/enrichment_tables/mmdb.rs:108-141]()

**Configuration-to-table implementation map**

```mermaid
graph TD
    subgraph "Configuration"
        ET["EnrichmentTables"]
        FC["FileConfig"]
        GC["GeoipConfig"]
        MC["MemoryConfig"]
        MMC["MmdbConfig"]
    end

    subgraph "Table implementations"
        FT["File"]
        GT["Geoip"]
        MT["Memory"]
        MMDBT["Mmdb"]
        TABLE["Table"]
    end

    ET --> FC
    ET --> GC
    ET --> MC
    ET --> MMC
    FC -->|"build implementation not included in excerpts"| FT
    GC -->|"GeoipConfig::build"| GT
    MC -->|"build implementation not included in excerpts"| MT
    MMC -->|"MmdbConfig::build"| MMDBT
    FT --> TABLE
    GT --> TABLE
    MT --> TABLE
    MMDBT --> TABLE
    TABLE -->|"registry wiring not included in excerpts"| REGISTRY["TableRegistry"]
    REGISTRY -->|"VRL lookup call site not included in excerpts"| VRL["VRL"]
```

Sources: [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/geoip.rs:100-111](), [src/enrichment_tables/mmdb.rs:35-46](), [src/enrichment_tables/memory/table.rs:118-128]()

### Key Interfaces

- **`Table`**: The common table interface. The module re-exports it, along with `Condition` and `IndexHandle`. Implementations provide lookup methods; the MMDB implementation, for example, provides `find_table_row`, `find_table_rows`, `add_index`, `index_fields`, and `needs_reload`. [src/enrichment_tables/mod.rs:4-10](), [src/enrichment_tables/mmdb.rs:108-183]()
- **`EnrichmentTableConfig`**: Configuration trait used by the enum’s `enum_dispatch` declaration. The GeoIP and MMDB configuration implementations show `build` returning `Box<dyn Table + Send + Sync>`. [src/enrichment_tables/mod.rs:38-46](), [src/enrichment_tables/geoip.rs:100-111](), [src/enrichment_tables/mmdb.rs:35-46]()
- **`EnrichmentTables`**: A serde-tagged enum with `type` as the discriminator. It includes `File` and, behind feature gates, `Memory`, `Geoip`, and `Mmdb`. [src/enrichment_tables/mod.rs:38-68]()
- **Indexing**: The module documentation states that exact-match search fields can be indexed, while range searches fall back to sequential scanning. Individual implementations define what their indexes support; MMDB accepts exactly one index field. [src/enrichment_tables/mod.rs:23-35](), [src/enrichment_tables/mmdb.rs:159-170]()

Sources: [src/enrichment_tables/mod.rs:4-10](), [src/enrichment_tables/mod.rs:23-68](), [src/enrichment_tables/mmdb.rs:108-183]()

## Table Types

### 1. File-based (CSV) Tables

The `file` table reads a static file; the supported encoding in the provided implementation is CSV. `Encoding::Csv` controls whether the first row supplies column names and which character separates fields. Headers default to enabled, and the default delimiter is a comma. [src/enrichment_tables/file.rs:16-48](), [src/enrichment_tables/file.rs:122-124]()

`FileConfig` contains `file` settings and a `schema` map. The schema maps column names to conversion types, including `bool`, `string`, `float`, `integer`, `date`, and `timestamp`. Timestamp formats can be specified with a `timestamp|` prefix. The implementation’s `parse_column` uses this mapping when converting a value. [src/enrichment_tables/file.rs:65-79](), [src/enrichment_tables/file.rs:81-119](), [src/enrichment_tables/file.rs:126-140]()

The `EnrichmentTables::files_to_watch` method returns the configured file path for a file table, allowing the configuration layer to identify the file as a reload watch target. The actual watcher and reload procedure are not shown in the provided excerpts. [src/enrichment_tables/mod.rs:103-116]()

| Setting | Role |
|---|---|
| `file.path` | Path to the CSV data file. [src/enrichment_tables/file.rs:50-63]() |
| `file.encoding.type` | Encoding variant; `csv` is the supported variant shown. [src/enrichment_tables/file.rs:16-39]() |
| `file.encoding.include_headers` | Whether the first row names columns; defaults to `true`. [src/enrichment_tables/file.rs:25-33](), [src/enrichment_tables/file.rs:41-48]() |
| `file.encoding.delimiter` | Field separator; defaults to `,`. [src/enrichment_tables/file.rs:35-38](), [src/enrichment_tables/file.rs:122-124]() |
| `schema` | Per-column conversion specification, including timestamp formats. [src/enrichment_tables/file.rs:72-79](), [src/enrichment_tables/file.rs:81-119]() |

Sources: [src/enrichment_tables/file.rs:16-48](), [src/enrichment_tables/file.rs:50-63](), [src/enrichment_tables/file.rs:65-140](), [src/enrichment_tables/mod.rs:103-116]()

### 2. GeoIP (MaxMind) Tables

The `geoip` table is specialized for supported MaxMind GeoIP products. `GeoipConfig` takes a database path and a locale; the locale defaults to English. The recognized database types include ASN, ISP, connection type, city, and anonymous-IP products. Other database types are rejected with guidance to use the generic `mmdb` table. [src/enrichment_tables/geoip.rs:23-47](), [src/enrichment_tables/geoip.rs:50-88](), [src/enrichment_tables/geoip.rs:145-153]()

`Geoip::new` opens the file with `maxminddb::Reader`, identifies the database type from its metadata, and performs a test lookup before returning the table. It also records the file modification time. `lookup_value` decodes a record for an IP address and returns the matched network with the decoded data. The table’s `lookup` method builds an object map and can restrict returned fields using `select`. [src/enrichment_tables/geoip.rs:123-135](), [src/enrichment_tables/geoip.rs:137-173](), [src/enrichment_tables/geoip.rs:175-182]()

Sources: [src/enrichment_tables/geoip.rs:23-47](), [src/enrichment_tables/geoip.rs:50-88](), [src/enrichment_tables/geoip.rs:123-182]()

### 3. MMDB Tables

The generic `mmdb` table accepts a MaxMind-format database path. `Mmdb::new` opens the database and tests whether a lookup result can be decoded as an `ObjectMap`; it records the file modification time for change detection. [src/enrichment_tables/mmdb.rs:16-24](), [src/enrichment_tables/mmdb.rs:57-80]()

MMDB lookups accept one equality condition containing an IP address. Multiple conditions return `OnlyOneConditionAllowed`; a non-equality condition returns `OnlyEqualityConditionAllowed`; and a missing condition returns `MissingCondition`. A single-row lookup reports `NoRowsFound` or `MoreThanOneRowFound` if the results do not contain exactly one row. Optional `select` fields are parsed as value paths; unparseable paths are skipped. [src/enrichment_tables/mmdb.rs:82-105](), [src/enrichment_tables/mmdb.rs:108-157]()

`needs_reload` checks whether the database file’s current modification time is newer than the timestamp captured when the table was constructed. [src/enrichment_tables/mmdb.rs:177-183]()

Sources: [src/enrichment_tables/mmdb.rs:16-24](), [src/enrichment_tables/mmdb.rs:57-105](), [src/enrichment_tables/mmdb.rs:108-183]()

### 4. In-Memory Tables

The `memory` table is a dynamic cache. Its configuration includes a default TTL, a scan interval for expired entries, an optional flush interval, an optional maximum byte size, an optional TTL override field, and reload behavior. `ReloadBehavior` supports `clear-state` and `preserve-state`. [src/enrichment_tables/memory/config.rs:31-80](), [src/enrichment_tables/memory/config.rs:94-104]()

The main `Memory` implementation uses `evmap` read and write handles. It maintains thread-local read handles, protects the writer and metadata with a mutex, and uses a broadcast channel for expired items. `MemoryEntry` stores a serialized value, update time, and TTL; its conversion to an object map exposes `key`, decoded `value`, and remaining `ttl`. [src/enrichment_tables/memory/table.rs:56-96](), [src/enrichment_tables/memory/table.rs:112-149]()

Memory tables can also be configured as probabilistic filters: `TableFilter` has `Cuckoo` and `Bloom` variants. The configuration comments describe cuckoo filters as supporting removal and TTL, and bloom filters as supporting insertion and presence checks without TTL. [src/enrichment_tables/memory/config.rs:135-149]()

`MemorySourceConfig` enables source functionality, including periodic export, export batching, removal after export, and an `expired` output for expired items. The configuration reference describes the default and `expired` outputs and their activation conditions. The implementation of the source and sink wiring is not included in the provided excerpts. [src/enrichment_tables/memory/config.rs:106-133](), [website/cue/reference/configuration.cue:52-67]()

**Memory table integration**

```mermaid
graph LR
    INPUT["Pipeline input"] -->|"memory table writes; exact sink call site not included"| MEMORY["Memory"]
    MEMORY -->|"MemoryWriter and evmap write handle"| WRITE["evmap::WriteHandle"]
    MEMORY -->|"thread-local evmap read handle"| READ["evmap::ReadHandle"]
    READ -->|"Table lookup interface"| TABLE["Table"]
    TABLE -->|"registry and VRL call sites not included"| REGISTRY["TableRegistry"]
    MEMORY -->|"expired-item broadcast"| EXPIRED["expired item channel"]
    EXPIRED -->|"MemorySource implementation not included"| SOURCE["MemorySource"]
    SOURCE -->|"downstream source output"| OUTPUT["Pipeline output"]
```

Sources: [src/enrichment_tables/memory/table.rs:56-96](), [src/enrichment_tables/memory/table.rs:112-149](), [src/enrichment_tables/memory/config.rs:106-133](), [website/cue/reference/configuration.cue:52-67]()

Sources: [src/enrichment_tables/memory/config.rs:31-80](), [src/enrichment_tables/memory/config.rs:94-149](), [src/enrichment_tables/memory/table.rs:56-96](), [src/enrichment_tables/memory/table.rs:112-175](), [website/cue/reference/configuration.cue:52-67]()

## VRL Access and Metrics

The VRL function metadata schema includes an `Enrichment` function category. This establishes the documentation category, but the provided files do not include implementations of VRL enrichment functions or the call sites that access a `TableRegistry`. Accordingly, the exact VRL function names, registry lookup procedure, and runtime error mapping cannot be documented from these excerpts. [website/cue/reference/remap/functions.cue:32-60]()

At the table interface boundary, lookups use `Condition` values and may return one row or multiple rows; MMDB demonstrates these methods and their validation errors. The module documentation describes exact-match indexing and sequential scans for range searches. [src/enrichment_tables/mod.rs:23-35](), [src/enrichment_tables/mmdb.rs:108-157]()

### Internal Metrics

The memory-table internal-event definitions emit counters for reads, insertions, removals, TTL expirations, failed reads, and failed insertions. Flush events increment a flush counter and set gauges for object count and byte size. When enabled, the `include_key_tag` option adds a `key` metric tag; the configuration warns that key cardinality is unbounded. [src/enrichment_tables/memory/internal_events.rs:8-19](), [src/enrichment_tables/memory/internal_events.rs:21-58](), [src/enrichment_tables/memory/internal_events.rs:61-97](), [src/enrichment_tables/memory/internal_events.rs:100-188]()

| Event or metric purpose | Implementation evidence |
|---|---|
| Reads and insertions | `MemoryEnrichmentTableRead` and `MemoryEnrichmentTableInserted` emit counters. [src/enrichment_tables/memory/internal_events.rs:21-58]() |
| Removals and TTL expirations | `MemoryEnrichmentTableRemoved`, `MemoryEnrichmentTableTtlExpired`, and `MemoryEnrichmentTableTtlExpiredCount` emit counters. [src/enrichment_tables/memory/internal_events.rs:61-79](), [src/enrichment_tables/memory/internal_events.rs:100-135]() |
| Flush size and object count | `MemoryEnrichmentTableFlushed` increments the flush counter and sets the object-count and byte-size gauges. [src/enrichment_tables/memory/internal_events.rs:81-97]() |
| Failed reads and insertions | `MemoryEnrichmentTableReadFailed` and `MemoryEnrichmentTableInsertFailed` emit counters. [src/enrichment_tables/memory/internal_events.rs:138-188]() |
| Optional key tag | `include_key_tag` controls whether the key is attached to these metrics. [src/enrichment_tables/memory/internal_events.rs:8-19]() |

Sources: [src/enrichment_tables/memory/internal_events.rs:8-19](), [src/enrichment_tables/memory/internal_events.rs:21-188]()

---

# Page: Global Configuration and TLS

# Global Configuration and TLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.d/tls_server_session_resumption.fix.md](changelog.d/tls_server_session_resumption.fix.md)
- [deprecation.d/amqp_tls_key_file_pkcs12.md](deprecation.d/amqp_tls_key_file_pkcs12.md)
- [lib/vector-core/src/config/global_options.rs](lib/vector-core/src/config/global_options.rs)
- [lib/vector-core/src/config/proxy.rs](lib/vector-core/src/config/proxy.rs)
- [lib/vector-core/src/tls/incoming.rs](lib/vector-core/src/tls/incoming.rs)
- [lib/vector-core/src/tls/mod.rs](lib/vector-core/src/tls/mod.rs)
- [lib/vector-core/src/tls/reload.rs](lib/vector-core/src/tls/reload.rs)
- [lib/vector-core/src/tls/settings.rs](lib/vector-core/src/tls/settings.rs)
- [lib/vector-http/src/connector.rs](lib/vector-http/src/connector.rs)
- [src/amqp.rs](src/amqp.rs)
- [src/aws/auth.rs](src/aws/auth.rs)
- [src/aws/mod.rs](src/aws/mod.rs)
- [src/aws/region.rs](src/aws/region.rs)
- [src/aws/timeout.rs](src/aws/timeout.rs)
- [src/common/backoff.rs](src/common/backoff.rs)
- [src/common/datadog.rs](src/common/datadog.rs)
- [src/common/expansion.rs](src/common/expansion.rs)
- [src/common/http/error.rs](src/common/http/error.rs)
- [src/common/mod.rs](src/common/mod.rs)
- [src/enrichment_tables/file.rs](src/enrichment_tables/file.rs)
- [src/enrichment_tables/geoip.rs](src/enrichment_tables/geoip.rs)
- [src/enrichment_tables/memory/bloom_table.rs](src/enrichment_tables/memory/bloom_table.rs)
- [src/enrichment_tables/memory/config.rs](src/enrichment_tables/memory/config.rs)
- [src/enrichment_tables/memory/cuckoo_table.rs](src/enrichment_tables/memory/cuckoo_table.rs)
- [src/enrichment_tables/memory/internal_events.rs](src/enrichment_tables/memory/internal_events.rs)
- [src/enrichment_tables/memory/mod.rs](src/enrichment_tables/memory/mod.rs)
- [src/enrichment_tables/memory/source.rs](src/enrichment_tables/memory/source.rs)
- [src/enrichment_tables/memory/table.rs](src/enrichment_tables/memory/table.rs)
- [src/enrichment_tables/mmdb.rs](src/enrichment_tables/mmdb.rs)
- [src/enrichment_tables/mod.rs](src/enrichment_tables/mod.rs)
- [src/http.rs](src/http.rs)
- [src/http/transport_tests.rs](src/http/transport_tests.rs)
- [src/http/transport_tests/http2.rs](src/http/transport_tests/http2.rs)
- [src/internal_events/http_client.rs](src/internal_events/http_client.rs)
- [src/sources/prometheus/pushgateway.rs](src/sources/prometheus/pushgateway.rs)
- [website/content/en/docs/reference/configuration/_index.md](website/content/en/docs/reference/configuration/_index.md)
- [website/content/en/highlights/2022-03-22-0-21-0-upgrade-guide.md](website/content/en/highlights/2022-03-22-0-21-0-upgrade-guide.md)
- [website/cue/reference/components/aws.cue](website/cue/reference/components/aws.cue)
- [website/cue/reference/configuration.cue](website/cue/reference/configuration.cue)
- [website/cue/reference/generated/configuration.cue](website/cue/reference/generated/configuration.cue)
- [website/cue/reference/remap/functions.cue](website/cue/reference/remap/functions.cue)

</details>



This page covers Vector’s global configuration options, TLS configuration structures, proxy settings, IP allowlisting scope, template-syntax references, example configurations, and the CUE configuration reference. Global options are defined in `GlobalOptions`; TLS configuration is represented by reusable structures in `vector-core` and consumed by networking code. [lib/vector-core/src/config/global_options.rs:60-66]()[lib/vector-core/src/tls/settings.rs:41-87]()

Sources: [lib/vector-core/src/config/global_options.rs:60-66]()[lib/vector-core/src/tls/settings.rs:41-87]()

## Global Configuration Options

Global options live at the root of a Vector configuration file. The `GlobalOptions` struct defines defaults and settings shared across components. [lib/vector-core/src/config/global_options.rs:60-66]()[website/content/en/docs/reference/configuration/_index.md:21-30]()

| Option | Purpose | Implementation notes |
|---|---|---|
| `data_dir` | Directory for persisted Vector state, including disk buffers and file checkpoints. | Optional `PathBuf`; serde supplies `crate::default_data_dir` when omitted. Vector requires write permission to the directory. [lib/vector-core/src/config/global_options.rs:67-74]() |
| `wildcard_matching` | Controls whether wildcard inputs must match an existing input. | `WildcardMatching` has `strict` and `relaxed` variants; strict is the default. [lib/vector-core/src/config/global_options.rs:47-58]()[lib/vector-core/src/config/global_options.rs:76-82]() |
| `log_schema` | Default schema for event log fields. | Used when a component does not define a specific log schema. The option’s documentation warns that these settings are ignored when `schema.log_namespace` is true. [lib/vector-core/src/config/global_options.rs:84-93]() |
| `telemetry` | Controls emission of `source` and `service` tags on `component_sent_*` and `component_received_*` events. | Stored as a `Telemetry` value in `GlobalOptions`. [lib/vector-core/src/config/global_options.rs:95-101]() |
| `timezone` | Default timezone for timestamp conversions without an explicit zone. | Accepts a time-zone name or `local`; Vector and VRL represent timestamps in UTC. [lib/vector-core/src/config/global_options.rs:103-112]() |
| `proxy` | Shared HTTP(S) proxy configuration. | Supports HTTP and HTTPS proxy endpoints and a `no_proxy` list. Environment variables can also supply proxy settings. [lib/vector-core/src/config/global_options.rs:114-116]()[lib/vector-core/src/config/proxy.rs:16-26]()[lib/vector-core/src/config/proxy.rs:86-98]() |
| `acknowledgements` | Default acknowledgement behavior for sinks. | Deserialized as either a boolean or a structured value through `bool_or_struct`. [lib/vector-core/src/config/global_options.rs:118-130]() |
| `expire_metrics` | Legacy internal-metric expiration setting. | Deprecated in favor of `expire_metrics_secs` and hidden from normal configuration documentation. [lib/vector-core/src/config/global_options.rs:132-139]() |
| `expire_metrics_secs` | Default idle period before internal metrics are removed. | Its documentation recommends keeping metrics longer than the `internal_metrics` scrape interval. [lib/vector-core/src/config/global_options.rs:141-149]() |
| `expire_metrics_per_metric_set` | Per-metric-set expiration overrides. | Unmatched sets use the global expiration value. [lib/vector-core/src/config/global_options.rs:150-154]() |

`GlobalOptions` is configurable and derives `Default`. Its source explicitly notes that changes to the struct must also be reflected in `ConfigBuilder::append`. The supplied excerpt does not include that builder implementation, so this page does not describe the merge or startup path for other global fields. [lib/vector-core/src/config/global_options.rs:60-66]()

`ProxyConfig` reads lowercase environment-variable names first, then uppercase names. `from_env` checks `HTTP_PROXY`, `HTTPS_PROXY`, and `NO_PROXY`; `merge_with_env` combines environment, global, and component configuration. In `merge`, component values override configured HTTP/HTTPS proxy endpoints, while proxy enablement is combined with logical AND. [lib/vector-core/src/config/proxy.rs:8-14]()[lib/vector-core/src/config/proxy.rs:91-121]()

### Global options: configuration to code entities

This mapping associates user-facing configuration concepts with the implementation types and fields.

```mermaid
flowchart LR
    UserConfig["Root configuration"] --> GlobalOptions["GlobalOptions"]
    GlobalOptions --> DataDir["data_dir: Option<PathBuf>"]
    GlobalOptions --> WildcardMatching["wildcard_matching: Option<WildcardMatching>"]
    GlobalOptions --> LogSchema["log_schema: LogSchema"]
    GlobalOptions --> Telemetry["telemetry: Telemetry"]
    GlobalOptions --> TimeZone["timezone: Option<TimeZone>"]
    GlobalOptions --> ProxyConfig["proxy: ProxyConfig"]
    GlobalOptions --> Acknowledgements["acknowledgements: AcknowledgementsConfig"]
    GlobalOptions --> Expiration["expire_metrics_secs"]
    ProxyConfig --> FromEnv["ProxyConfig::from_env"]
    ProxyConfig --> Merge["ProxyConfig::merge_with_env"]
```

Sources: [lib/vector-core/src/config/global_options.rs:47-58]()[lib/vector-core/src/config/global_options.rs:60-154]()[lib/vector-core/src/config/proxy.rs:86-121]()

## TLS Configuration and Settings

TLS configuration is modeled by `TlsConfig`, `TlsEnableableConfig`, and `TlsSourceConfig`. `TlsEnableableConfig` adds an optional `enabled` flag and flattens a `TlsConfig` into the same serialized object. `TlsSourceConfig` adds an optional `client_metadata_key` for source-side client-certificate metadata. [lib/vector-core/src/tls/settings.rs:41-81]()

### TLS configuration fields

| Field | Role |
|---|---|
| `enabled` | Optional switch for requiring TLS on incoming or outgoing connections. Incoming TLS also requires an identity certificate. [lib/vector-core/src/tls/settings.rs:45-53]() |
| `verify_certificate` | Enables certificate-chain verification. Its description distinguishes server-side client-certificate validation from client-side upstream-certificate validation. [lib/vector-core/src/tls/settings.rs:87-98]() |
| `verify_hostname` | Enables verification that the remote hostname matches the certificate; applies to outgoing connections. [lib/vector-core/src/tls/settings.rs:100-108]() |
| `alpn_protocols` | Ordered list of ALPN protocols supported during negotiation. [lib/vector-core/src/tls/settings.rs:110-115]() |
| `ca_file` | Additional CA certificate input; accepts a path and documents DER, PEM, and inline PEM options. `ca_path` is an alias. [lib/vector-core/src/tls/settings.rs:117-123]() |
| `crt_file` | Certificate used to identify a server; supports DER, PEM, or PKCS#12 and inline PEM. For non-PKCS#12 certificates, `key_file` must also be set. `crt_path` is an alias. [lib/vector-core/src/tls/settings.rs:125-134]() |
| `key_file` | Private key used for server identity; supports DER, PEM (PKCS#8), or inline PEM. `key_path` is an alias. [lib/vector-core/src/tls/settings.rs:136-142]() |
| `key_pass` | Passphrase for an encrypted key file; only has an effect when `key_file` is set. [lib/vector-core/src/tls/settings.rs:144-150]() |
| `server_name` | SNI server name for outgoing connections. `server_name` is accepted as an alias for the field. [lib/vector-core/src/tls/settings.rs:152-158]() |

The TLS settings are configurable structures that deny unknown fields for `TlsEnableableConfig` and `TlsConfig`. The field descriptions caution against disabling certificate or hostname verification without understanding the security implications. [lib/vector-core/src/tls/settings.rs:41-53]()[lib/vector-core/src/tls/settings.rs:83-108]()

### TLS configuration flow: user settings to transport

`TlsConfig` is passed into `MaybeTlsSettings::tls_client` in the AWS connector implementation. That connector is then wrapped in an AWS `SharedHttpClient`; the service client path adds `AwsHttpClient` around the connector. This is one concrete transport integration, not a complete description of every source and sink TLS path. [src/aws/mod.rs:111-136]()

```mermaid
flowchart LR
    UserTLS["TLS options"] --> TlsConfig["TlsConfig"]
    TlsConfig --> TlsClient["MaybeTlsSettings::tls_client"]
    ProxyConfig["ProxyConfig"] --> Connector["connector"]
    TlsClient --> Connector
    Connector --> SdkHttpClient["http_client::SdkHttpClient"]
    SdkHttpClient --> SharedHttpClient["SharedHttpClient"]
    SharedHttpClient --> AwsHttpClient["AwsHttpClient"]
    AwsHttpClient --> ServiceClient["AWS service client transport"]
```

Sources: [lib/vector-core/src/tls/settings.rs:41-159]()[src/aws/mod.rs:49-60]()[src/aws/mod.rs:111-136]()

### TLS entity mapping

The diagram connects user-facing TLS concepts to code entities visible in the supplied implementation. `TlsEnableableConfig` and `TlsSourceConfig` are configuration structures; `connector` is the AWS transport integration point shown here. [lib/vector-core/src/tls/settings.rs:41-87]()[src/aws/mod.rs:111-136]()

```mermaid
flowchart TB
    IncomingTLS["Incoming TLS configuration"] --> TlsEnableableConfig["TlsEnableableConfig"]
    SourceClientMetadata["Source client certificate metadata"] --> TlsSourceConfig["TlsSourceConfig"]
    TlsSourceConfig --> TlsEnableableConfig
    OutgoingTLS["Outgoing TLS options"] --> TlsConfig["TlsConfig"]
    TlsEnableableConfig --> TlsConfig
    TlsConfig --> MaybeTlsSettings["MaybeTlsSettings::tls_client"]
    MaybeTlsSettings --> Connector["src/aws/mod.rs::connector"]
    Connector --> SdkHttpClient["http_client::SdkHttpClient"]
    Connector --> ServiceHTTP["service_http_client"]
```

Sources: [lib/vector-core/src/tls/settings.rs:41-87]()[src/aws/mod.rs:111-136]()

## IP Allowlisting

The supplied global-options definition does not include an IP allowlist field: the fields shown in `GlobalOptions` cover persistence, input wildcard matching, schema, telemetry, timezone, proxying, acknowledgements, and metric expiration. [lib/vector-core/src/config/global_options.rs:60-154]()

The supplied excerpts do not show a source or server configuration implementing IP allowlisting. Accordingly, this page does not describe allowlist field names, CIDR matching behavior, or request/connection enforcement points. The HTTP module excerpt defines status constants and HTTP authentication types, but does not establish IP allowlisting behavior. [src/http.rs:36-50]()

Sources: [lib/vector-core/src/config/global_options.rs:60-154]()[src/http.rs:36-50]()

## Template Syntax and Dynamic Field References

The configuration reference page links to a separate “Template Syntax” advanced reference, establishing it as part of the documented configuration surface. The supplied file excerpts do not contain the template parser, syntax rules, or runtime interpolation implementation, so exact template expressions and resolution behavior are not specified here. [website/content/en/docs/reference/configuration/_index.md:231-242]()

The configuration example uses date-pattern strings in the S3 sink’s `key_prefix` and Elasticsearch bulk `index` settings. The example establishes that those values appear in configuration, but does not by itself define the full template syntax or interpolation semantics. [website/content/en/docs/reference/configuration/_index.md:55-80]()

Sources: [website/content/en/docs/reference/configuration/_index.md:231-242]()[website/content/en/docs/reference/configuration/_index.md:55-80]()

## Example Configurations

The configuration reference provides a pipeline example in YAML, TOML, and JSON. The YAML example sets `data_dir`, configures a file source, remap and sample transforms, and Elasticsearch and AWS S3 sinks. The page documents `--config` as the CLI option for selecting a configuration file. [website/content/en/docs/reference/configuration/_index.md:12-81]()[website/content/en/docs/reference/configuration/_index.md:204-229]()

The example also demonstrates that a root-level `data_dir` can be configured alongside `sources`, `transforms`, and `sinks`. Its API section is shown disabled by default in the example. [website/content/en/docs/reference/configuration/_index.md:21-30]()

The supplied material does not include files from the repository’s `config/` directory, so no claims about those example files are made here.

Sources: [website/content/en/docs/reference/configuration/_index.md:12-81]()[website/content/en/docs/reference/configuration/_index.md:204-229]()

## Configuration Specification and Schema

The website configuration reference uses CUE metadata. `website/cue/reference/configuration.cue` defines the `configuration` metadata shape, including a `configuration` schema and `how_it_works`; it then combines generated configuration data with hand-authored overrides. The shown override documents the deprecated `expire_metrics` field and enrichment-table outputs. [website/cue/reference/configuration.cue:1-16]()[website/cue/reference/configuration.cue:17-68]()

The generated configuration metadata is included through `generated.configuration.configuration` and `generated.configuration.groups`. The generated file contains schema entries such as API settings and enrichment-table fields; for example, the API metadata records `address`, its default and examples, and the `enabled` default. [website/cue/reference/configuration.cue:13-16]()[website/cue/reference/generated/configuration.cue:3-27]()

`GlobalOptions` fields are marked with `configurable_component`, while TLS configuration structures and fields also use configurable annotations. This connects Rust configuration definitions with generated configuration metadata; the supplied excerpts do not show the code-generation command or complete validation pipeline. [lib/vector-core/src/config/global_options.rs:60-66]()[lib/vector-core/src/tls/settings.rs:41-87]()

### Configuration specification: code entity flow

This diagram maps the CUE documentation schema entities to generated metadata and the Rust configuration definitions. It shows the documented relationship, not an execution-time configuration-loading sequence. [website/cue/reference/configuration.cue:1-16]()[website/cue/reference/generated/configuration.cue:1-27]()[lib/vector-core/src/config/global_options.rs:60-66]()

```mermaid
flowchart LR
    RustConfig["GlobalOptions and configurable fields"] --> Generated["website/cue/reference/generated/configuration.cue"]
    Generated --> CUEReference["website/cue/reference/configuration.cue"]
    CUEReference --> Schema["configuration.configuration"]
    CUEReference --> Groups["configuration.groups"]
    CUEReference --> HowItWorks["configuration.how_it_works"]
```

Sources: [lib/vector-core/src/config/global_options.rs:60-66]()[lib/vector-core/src/tls/settings.rs:41-87]()[website/cue/reference/configuration.cue:1-16]()[website/cue/reference/configuration.cue:13-68]()[website/cue/reference/generated/configuration.cue:1-27]()

---

# Page: Observability and API

# Observability and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-api-client/build.rs](lib/vector-api-client/build.rs)
- [lib/vector-api-client/src/client.rs](lib/vector-api-client/src/client.rs)
- [lib/vector-api-client/src/error.rs](lib/vector-api-client/src/error.rs)
- [lib/vector-api-client/src/lib.rs](lib/vector-api-client/src/lib.rs)
- [lib/vector-tap/src/controller.rs](lib/vector-tap/src/controller.rs)
- [lib/vector-top/Cargo.toml](lib/vector-top/Cargo.toml)
- [lib/vector-top/src/dashboard.rs](lib/vector-top/src/dashboard.rs)
- [lib/vector-top/src/events.rs](lib/vector-top/src/events.rs)
- [lib/vector-top/src/input.rs](lib/vector-top/src/input.rs)
- [lib/vector-top/src/lib.rs](lib/vector-top/src/lib.rs)
- [lib/vector-top/src/metrics.rs](lib/vector-top/src/metrics.rs)
- [lib/vector-top/src/state.rs](lib/vector-top/src/state.rs)
- [proto/vector/observability.proto](proto/vector/observability.proto)
- [src/api/grpc/service.rs](src/api/grpc/service.rs)
- [src/api/grpc_server.rs](src/api/grpc_server.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [tests/vector_api/health.rs](tests/vector_api/health.rs)

</details>



Vector’s observability and API features expose runtime information and live events to monitoring tools. This page gives a high-level map of the gRPC API, the `tap` and `top` tools, allocation tracing, and the documentation system; detailed coverage is in the child pages. [src/api/grpc_server.rs:29-42](), [proto/vector/observability.proto:7-42]()

**Sources:** [src/api/grpc_server.rs:29-42](), [proto/vector/observability.proto:7-42]()

## Self-Observability Architecture

The observability API provides queries about a Vector instance and its configured components, along with streams for metrics, uptime, allocation data, and tapped events. Its server also exposes health checks and reflection. [proto/vector/observability.proto:7-42](), [src/api/grpc_server.rs:75-110]()

On Unix systems, `vector top` can display per-component allocated bytes when allocation tracing is available. The dashboard’s allocation-tracing column is conditional, and its state model tracks whether allocation data has been received. [lib/vector-top/src/dashboard.rs:36-39](), [lib/vector-top/src/dashboard.rs:151-173](), [lib/vector-top/src/state.rs:133-139]()

**Sources:** [proto/vector/observability.proto:7-42](), [src/api/grpc_server.rs:75-110](), [lib/vector-top/src/dashboard.rs:36-39](), [lib/vector-top/src/state.rs:133-139]()

### API and Runtime Inspection Flow

```mermaid
graph LR
    subgraph "VectorRuntime"
        ["WatchRx"] --> ["ObservabilityService"]
        ["ObservabilityService"] --> ["ObservabilityServer"]
        ["GrpcServer"] --> ["ObservabilityServer"]
    end
    subgraph "APIContract"
        ["ObservabilityServiceProto"] --> ["GetComponents"]
        ["ObservabilityServiceProto"] --> ["StreamComponentMetrics"]
        ["ObservabilityServiceProto"] --> ["StreamOutputEvents"]
        ["ObservabilityServiceProto"] --> ["GetCapabilities"]
    end
    ["ObservabilityServer"] --> ["ObservabilityServiceProto"]
    ["vector_api_client::Client"] --> ["ObservabilityServiceProto"]
    ["vector top"] --> ["vector_api_client::Client"]
```

**Sources:** [src/api/grpc_server.rs:20-23](), [src/api/grpc_server.rs:75-110](), [proto/vector/observability.proto:7-42](), [lib/vector-api-client/src/client.rs:15-38](), [lib/vector-top/src/metrics.rs:10-20]()

## Vector API and CLI Tools

`GrpcServer` starts the observability service on the configured API address. The service includes standard gRPC health reporting and reflection; the server also merges an HTTP `/health` route onto the same listener. [src/api/grpc_server.rs:29-42](), [src/api/grpc_server.rs:75-110](), [src/api/grpc_server.rs:158-168]()

The `vector-api-client` crate provides the Rust `Client` used to connect to the API and query instance metadata, components, and capabilities. The `vector top` dashboard consumes API data to present component metrics, while the tap subsystem captures matching log, metric, and trace events for inspection. For details, see [Vector API and Tap/Top](#10.1). [lib/vector-api-client/src/client.rs:29-38](), [lib/vector-top/src/metrics.rs:10-20](), [lib/vector-tap/src/controller.rs:105-113]()

**Sources:** [src/api/grpc_server.rs:29-42](), [src/api/grpc_server.rs:75-110](), [src/api/grpc_server.rs:158-168](), [lib/vector-api-client/src/client.rs:29-38](), [lib/vector-top/src/metrics.rs:10-20](), [lib/vector-tap/src/controller.rs:105-113]()

### Runtime Metrics and the `top` Dashboard

The API defines component queries and metric streams, including received and sent event and byte totals, throughput, errors, and allocation data. The `vector top` metrics task polls component information and processes streamed metrics into dashboard state; the dashboard renders component rows and conditionally includes a memory column on Unix. [proto/vector/observability.proto:83-119](), [proto/vector/observability.proto:121-190](), [lib/vector-top/src/metrics.rs:40-96](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/dashboard.rs:151-187]()

**Sources:** [proto/vector/observability.proto:83-119](), [proto/vector/observability.proto:121-190](), [lib/vector-top/src/metrics.rs:40-96](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/dashboard.rs:151-187]()

### `top` Metrics Path

```mermaid
graph LR
    ["ObservabilityService"] --> ["vector_api_client::Client"]
    ["vector_api_client::Client"] --> ["poll_components"]
    ["vector_api_client::Client"] --> ["received_bytes_totals"]
    ["vector_api_client::Client"] --> ["allocated_bytes"]
    ["poll_components"] --> ["state::EventType"]
    ["received_bytes_totals"] --> ["state::EventType"]
    ["allocated_bytes"] --> ["state::EventType"]
    ["state::EventType"] --> ["ComponentRow"]
    ["ComponentRow"] --> ["dashboard::Widgets"]
```

**Sources:** [lib/vector-top/src/metrics.rs:40-46](), [lib/vector-top/src/metrics.rs:143-169](), [lib/vector-top/src/metrics.rs:177-204](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/dashboard.rs:189-213]()

## Website and Documentation System

The website and documentation system is a separate part of Vector’s broader observability and API documentation story. Its Hugo website, CUE schemas, search, VRL documentation builder, and generated component documentation are covered in [Website and Documentation System](#10.2). **Sources:** No documentation-system implementation files were included in the supplied file contents.

## Internal Libraries

The `vector-api-client` crate contains the Rust gRPC client, and `vector-top` contains dashboard state, metric polling, and terminal rendering. The tap controller lives in `vector-tap` and defines payloads for tapped logs, metrics, traces, and notifications. [lib/vector-api-client/src/lib.rs:29-33](), [lib/vector-top/Cargo.toml:1-24](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-tap/src/controller.rs:105-113]()

**Sources:** [lib/vector-api-client/src/lib.rs:29-33](), [lib/vector-top/Cargo.toml:1-24](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-tap/src/controller.rs:105-113]()

---

# Page: Vector API and Tap/Top

# Vector API and Tap/Top

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-api-client/build.rs](lib/vector-api-client/build.rs)
- [lib/vector-api-client/src/client.rs](lib/vector-api-client/src/client.rs)
- [lib/vector-api-client/src/error.rs](lib/vector-api-client/src/error.rs)
- [lib/vector-api-client/src/lib.rs](lib/vector-api-client/src/lib.rs)
- [lib/vector-tap/src/controller.rs](lib/vector-tap/src/controller.rs)
- [lib/vector-top/Cargo.toml](lib/vector-top/Cargo.toml)
- [lib/vector-top/src/dashboard.rs](lib/vector-top/src/dashboard.rs)
- [lib/vector-top/src/events.rs](lib/vector-top/src/events.rs)
- [lib/vector-top/src/input.rs](lib/vector-top/src/input.rs)
- [lib/vector-top/src/lib.rs](lib/vector-top/src/lib.rs)
- [lib/vector-top/src/metrics.rs](lib/vector-top/src/metrics.rs)
- [lib/vector-top/src/state.rs](lib/vector-top/src/state.rs)
- [proto/vector/observability.proto](proto/vector/observability.proto)
- [src/api/grpc/mod.rs](src/api/grpc/mod.rs)
- [src/api/grpc/service.rs](src/api/grpc/service.rs)
- [src/api/grpc_server.rs](src/api/grpc_server.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [src/internal_telemetry/allocations/allocator/mod.rs](src/internal_telemetry/allocations/allocator/mod.rs)
- [src/internal_telemetry/allocations/allocator/stack.rs](src/internal_telemetry/allocations/allocator/stack.rs)
- [src/internal_telemetry/allocations/allocator/token.rs](src/internal_telemetry/allocations/allocator/token.rs)
- [src/internal_telemetry/allocations/allocator/tracing.rs](src/internal_telemetry/allocations/allocator/tracing.rs)
- [src/internal_telemetry/allocations/allocator/tracing_allocator.rs](src/internal_telemetry/allocations/allocator/tracing_allocator.rs)
- [src/internal_telemetry/allocations/mod.rs](src/internal_telemetry/allocations/mod.rs)
- [src/internal_telemetry/mod.rs](src/internal_telemetry/mod.rs)
- [src/tap/cmd.rs](src/tap/cmd.rs)
- [src/tap/mod.rs](src/tap/mod.rs)
- [src/top/cmd.rs](src/top/cmd.rs)
- [src/top/mod.rs](src/top/mod.rs)
- [src/topology/ready_arrays.rs](src/topology/ready_arrays.rs)
- [src/topology/task.rs](src/topology/task.rs)
- [tests/vector_api/health.rs](tests/vector_api/health.rs)
- [website/cue/reference/cli.cue](website/cue/reference/cli.cue)

</details>



## Purpose and scope

This page covers the gRPC-facing observability surface represented in the provided code: the API service’s metric and tap-related types, the `vector tap` command, the `vector top` command and dashboard state flow, and allocation-tracing telemetry. The available source excerpts do not show the gRPC server startup path or the definition of `SharedTopologyController`; those implementation details cannot be established from the cited files.

Sources: [src/api/grpc/service.rs:19-38](), [src/tap/cmd.rs:10-19](), [src/top/cmd.rs:17-20](), [src/internal_telemetry/allocations/mod.rs:1-4]()

---

## gRPC API Server

The gRPC service module uses Tonic request, response, and status types, imports tap-controller and topology-watch types, and refers to the observability protocol’s component, metric, event-stream, heartbeat, uptime, and allocation-tracing messages. These imports establish the service’s API surface, but the provided excerpt does not include the RPC method implementations or the server’s startup and binding code. [src/api/grpc/service.rs:19-38]()

The service contains helpers for converting internal metrics into API-facing component metrics. `get_metric_value` extracts counter and gauge values; `filter_and_group_metrics` groups matching metrics by `component_id`; and `filter_and_group_metrics_by_output` groups by `(component_id, output)`, using `_default` when no output tag is present. [src/api/grpc/service.rs:42-93]()

`extract_component_metrics` uses those grouped values to populate received/sent byte and event totals for each component. Throughput helpers calculate non-negative per-second deltas between current and previous snapshots. [src/api/grpc/service.rs:95-174]()

| API/service concern | Visible implementation evidence |
|---|---|
| Metric value extraction | `get_metric_value` handles counters and gauges. [src/api/grpc/service.rs:42-54]() |
| Per-component grouping | `filter_and_group_metrics` reads the `component_id` tag. [src/api/grpc/service.rs:56-70]() |
| Per-output grouping | `filter_and_group_metrics_by_output` reads `component_id` and `output`. [src/api/grpc/service.rs:72-93]() |
| Component totals | `extract_component_metrics` assembles received/sent bytes and events. [src/api/grpc/service.rs:95-127]() |
| Throughput | `calculate_throughput` and `calculate_throughput_by_output` compute deltas divided by interval seconds and clamp negative results to zero. [src/api/grpc/service.rs:129-174]() |
| RPC message families | The module imports component, metric, tap-event, heartbeat, uptime, capability, and allocation-tracing protocol types. [src/api/grpc/service.rs:28-38]() |

### SharedTopologyController

The visible gRPC service imports `TapController`, `TapPatterns`, and `TapPayload` from the tap controller module, along with `WatchRx` from the tap topology module. Those types show that the service is connected to tap control and topology-watch concepts. [src/api/grpc/service.rs:21-24]()

The supplied excerpts do not include a definition or use site for `SharedTopologyController`. Accordingly, its methods, ownership model, and relationship to topology reload or inspection cannot be specified here without going beyond the available source evidence.

Sources: [src/api/grpc/service.rs:21-24]()

---

## Tap Subsystem

The `tap` CLI command observes events associated with selected components. Its options include a sampling interval, API URL, per-interval event limit, output encoding, component-ID patterns, input/output selectors, quiet output, metadata output, reconnect behavior, and an optional duration. The interval is constrained to at least 100 ms and the event limit to at least one. [src/tap/mod.rs:12-59]()

When no component patterns or input/output selectors are supplied, `outputs_patterns` returns `*`; otherwise, it combines the `outputs_of` and component-ID patterns. `url` uses the explicitly provided URL or falls back to `default_grpc_url`. [src/tap/mod.rs:61-85]()

### Implementation and data flow

`cmd` parses the URL, creates an API client, and calls `connect` followed by `health` to check reachability. If the API is unavailable, it reports that the API must be enabled and returns an unavailable exit code. On success it calls `tap_internal` with the client. [src/tap/cmd.rs:10-38]()

`tap_internal` creates an `OutputChannel::Stdout` with an `EventFormatter` and constructs a `TapRunner` from the URL, input selectors, output patterns, and output channel. It runs either `run_tap_with_client` or `run_tap`, passing the interval, limit, duration, and quiet option. [src/tap/cmd.rs:46-80]()

The command listens for shutdown or quit signals while the tap operation runs. Fatal tap errors are printed and stop the command; non-fatal errors trigger a delay and retry unless `no_reconnect` is set. [src/tap/cmd.rs:60-103]()

### Tap components

| Component | Role |
|---|---|
| `Opts` | Defines the CLI’s sampling, endpoint, filtering, formatting, and reconnect options. [src/tap/mod.rs:12-59]() |
| `outputs_patterns` | Produces the component output patterns, defaulting to `*` when no selectors are supplied. [src/tap/mod.rs:61-79]() |
| `Client` | The CLI creates a client and uses its health check before starting the tap operation. [src/tap/cmd.rs:19-38]() |
| `TapRunner` | Receives the URL, patterns, and output channel, then runs the tap operation with the selected sampling options. [src/tap/cmd.rs:46-80]() |
| `EventFormatter` and `OutputChannel::Stdout` | Configure formatted event output to standard output. [src/tap/cmd.rs:51-57]() |

### API-to-tap flow

**Diagram: Tap CLI entities and the gRPC service boundary**

```mermaid
flowchart LR
    User["User"] --> TapCmd["src/tap/cmd.rs:cmd"]
    TapCmd --> Opts["src/tap/mod.rs:Opts"]
    Opts --> OutputsPatterns["Opts::outputs_patterns"]
    Opts --> Url["Opts::url"]
    TapCmd --> Client["vector_lib::api_client::Client"]
    Client --> Health["Client::health"]
    TapCmd --> TapRunner["vector_lib::tap::TapRunner"]
    TapRunner --> OutputChannel["OutputChannel::Stdout"]
    OutputChannel --> EventFormatter["EventFormatter"]
    TapRunner --> ServiceTypes["src/api/grpc/service.rs:TapController"]
    ServiceTypes --> Proto["proto::observability::StreamOutputEventsRequest"]
```

The diagram connects CLI entities to the gRPC-facing types visible in the service module. The supplied excerpts do not show the server-side call path between `TapRunner`, the RPC implementation, and topology event capture. [src/tap/cmd.rs:19-38](), [src/tap/cmd.rs:46-80](), [src/api/grpc/service.rs:21-38]()

Sources: [src/tap/mod.rs:12-85](), [src/tap/cmd.rs:10-106](), [src/api/grpc/service.rs:21-38]()

---

## Top Command and Utilization

The `top` command presents component metrics in a terminal dashboard. Its options include a sampling interval, API URL, humanized metric formatting, component glob patterns, sort and filter settings, and reconnect control. The default component pattern is `*`; the interval must be at least 100 ms. [src/top/mod.rs:13-56]()

`cmd` requires a TTY, parses the endpoint, checks API reachability with `Client::health`, and then calls `top`. The `top` function creates channels for metric/state events and UI events, initializes `State`, starts a `subscription` task, and passes the state receiver and UI channel into `init_dashboard`. [src/top/cmd.rs:17-100]()

### Metric subscription and state updates

`subscription` creates a new API client for each connection attempt. It initializes component state through `metrics::init_components`, sends `EventType::InitializeState`, then starts metric subscriptions through `metrics::subscribe`. It reports connected status, waits for metric-stream tasks to finish, aborts the component-polling task, and reports disconnection. If reconnection is disabled, it signals shutdown instead of continuing. [src/top/cmd.rs:103-167]()

The state model includes events for component initialization, uptime, received/sent byte and event totals and throughputs, errors, component addition/removal, connection status, and—on Unix—allocated bytes. `State` stores component rows, sorting and filtering state, connection status, uptime, and available metric information. [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/state.rs:125-140]()

The gRPC service’s visible metric helpers aggregate component metrics and calculate throughput from successive values. The `top` subscription delegates the actual RPC stream setup to `vector-top`’s `metrics` module, whose implementation is not included in the supplied excerpts. [src/api/grpc/service.rs:56-93](), [src/api/grpc/service.rs:95-174](), [src/top/cmd.rs:120-142]()

### Dashboard and state management

`top` initializes `State` with the configured sort and filter values, then uses `state::updater` to mediate event updates and UI state. It launches the subscription task separately from dashboard initialization and aborts that task when the dashboard exits. [src/top/cmd.rs:56-100]()

The dashboard defines columns for component identity, kind and type, event and byte metrics, errors, and—when compiled on Unix—memory used. The dashboard formatting helpers support thousands-separated and humanized numeric and byte values. [lib/vector-top/src/dashboard.rs:121-187](), [lib/vector-top/src/dashboard.rs:47-119]()

**Diagram: `top` command and state flow**

```mermaid
flowchart LR
    TopCmd["src/top/cmd.rs:cmd"] --> Client["vector_lib::api_client::Client"]
    Client --> Health["Client::health"]
    TopCmd --> TopFn["top"]
    TopFn --> StateUpdater["state::updater"]
    TopFn --> Subscription["subscription"]
    Subscription --> InitComponents["metrics::init_components"]
    InitComponents --> InitializeState["EventType::InitializeState"]
    Subscription --> MetricsSubscribe["metrics::subscribe"]
    MetricsSubscribe --> EventType["lib/vector-top/src/state.rs:EventType"]
    EventType --> StateUpdater
    StateUpdater --> Dashboard["init_dashboard"]
    Dashboard --> Widgets["lib/vector-top/src/dashboard.rs:Widgets"]
```

The diagram shows the CLI orchestration and event/state handoff. Metric stream setup is delegated to `metrics::init_components` and `metrics::subscribe`; their implementation is not in the supplied excerpts. [src/top/cmd.rs:56-100](), [src/top/cmd.rs:120-153](), [lib/vector-top/src/state.rs:39-62]()

Sources: [src/top/mod.rs:13-64](), [src/top/cmd.rs:17-167](), [lib/vector-top/src/state.rs:39-62](), [lib/vector-top/src/state.rs:125-140](), [lib/vector-top/src/dashboard.rs:47-119](), [lib/vector-top/src/dashboard.rs:121-187]()

---

## Allocation Tracing

Allocation tracing is exposed through internal telemetry. `TRACK_ALLOCATIONS` begins disabled, and `is_allocation_tracing_enabled` reads that flag. `init_allocation_tracing` initializes group metadata and starts a reporting thread that periodically calls `report_allocations`. [src/internal_telemetry/allocations/mod.rs:25-35](), [src/internal_telemetry/allocations/mod.rs:121-148]()

The grouped allocator checks `TRACK_ALLOCATIONS` on allocation and deallocation. When enabled, it stores an allocation-group ID alongside the allocation and invokes the tracer for allocation and deallocation sizes. [src/internal_telemetry/allocations/allocator/tracing_allocator.rs:28-52](), [src/internal_telemetry/allocations/allocator/tracing_allocator.rs:54-105]()

The reporting path aggregates per-thread allocation and deallocation deltas by group, then emits component allocation/deallocation counters and an allocated-bytes gauge tagged with component kind, type, and ID. [src/internal_telemetry/allocations/mod.rs:150-186]()

The API service imports allocation-tracing status and component allocated-bytes request/response protocol types. The `top` state model has a Unix-only allocated-bytes event and tracks whether allocation tracing is active; the dashboard includes a Unix-only “Memory Used” column. [src/api/grpc/service.rs:28-38](), [lib/vector-top/src/state.rs:57-60](), [lib/vector-top/src/state.rs:125-140](), [lib/vector-top/src/dashboard.rs:151-187]()

**Diagram: Allocation tracing to API and `top` state**

```mermaid
flowchart LR
    Allocator["GroupedTraceableAllocator"]
    TrackFlag["TRACK_ALLOCATIONS"]
    Tracer["MainTracer::trace_allocation"]
    Stats["GroupMemStatsStorage"]
    Reporter["report_allocations"]
    Telemetry["ComponentAllocatedBytes metric"]
    ApiTypes["StreamComponentAllocatedBytesRequest"]
    TopState["EventType::AllocatedBytes"]
    MemoryColumn["dashboard::columns::MEMORY_USED"]

    TrackFlag --> Allocator
    Allocator --> Tracer
    Tracer --> Stats
    Stats --> Reporter
    Reporter --> Telemetry
    Telemetry --> ApiTypes
    ApiTypes --> TopState
    TopState --> MemoryColumn
```

The allocator, reporting, API protocol types, and `top` state/dashboard all expose parts of this path; the supplied excerpts do not show the API RPC implementation connecting the telemetry metric to the streamed allocation response. [src/internal_telemetry/allocations/allocator/tracing_allocator.rs:28-52](), [src/internal_telemetry/allocations/mod.rs:97-119](), [src/internal_telemetry/allocations/mod.rs:150-186](), [src/api/grpc/service.rs:28-38](), [lib/vector-top/src/state.rs:57-60](), [lib/vector-top/src/dashboard.rs:151-187]()

Sources: [src/internal_telemetry/allocations/mod.rs:25-35](), [src/internal_telemetry/allocations/mod.rs:121-186](), [src/internal_telemetry/allocations/allocator/tracing_allocator.rs:28-105](), [src/api/grpc/service.rs:28-38](), [lib/vector-top/src/state.rs:57-60](), [lib/vector-top/src/state.rs:125-140](), [lib/vector-top/src/dashboard.rs:151-187]()

---

# Page: Website and Documentation System

# Website and Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_preview_sites.yml](.github/workflows/build_preview_sites.yml)
- [.github/workflows/create_preview_sites.yml](.github/workflows/create_preview_sites.yml)
- [.github/workflows/preview_site_trigger.yml](.github/workflows/preview_site_trigger.yml)
- [.github/workflows/website-tests.yml](.github/workflows/website-tests.yml)
- [.rustfmt.toml](.rustfmt.toml)
- [scripts/upload-test-results.sh](scripts/upload-test-results.sh)
- [vdev/src/commands/build/component_docs/mod.rs](vdev/src/commands/build/component_docs/mod.rs)
- [vdev/src/commands/build/component_docs/runner.rs](vdev/src/commands/build/component_docs/runner.rs)
- [vdev/src/commands/build/component_docs/schema.rs](vdev/src/commands/build/component_docs/schema.rs)
- [vdev/src/commands/build/component_docs/schema_core.rs](vdev/src/commands/build/component_docs/schema_core.rs)
- [vdev/src/commands/build/component_docs/schema_utils.rs](vdev/src/commands/build/component_docs/schema_utils.rs)
- [vdev/src/commands/build/component_examples.rs](vdev/src/commands/build/component_examples.rs)
- [vdev/src/commands/build/vrl_highlights.rs](vdev/src/commands/build/vrl_highlights.rs)
- [vdev/src/commands/build/vrl_highlights/VRL.sublime-syntax](vdev/src/commands/build/vrl_highlights/VRL.sublime-syntax)
- [vdev/src/commands/check/fmt.rs](vdev/src/commands/check/fmt.rs)
- [vdev/src/commands/fmt.rs](vdev/src/commands/fmt.rs)
- [vdev/src/utils/paths.rs](vdev/src/utils/paths.rs)
- [website/.gitignore](website/.gitignore)
- [website/Dockerfile](website/Dockerfile)
- [website/Makefile](website/Makefile)
- [website/README.md](website/README.md)
- [website/assets/css/style.css](website/assets/css/style.css)
- [website/assets/js/below.js](website/assets/js/below.js)
- [website/assets/js/search.tsx](website/assets/js/search.tsx)
- [website/assets/js/vrl-reload.js](website/assets/js/vrl-reload.js)
- [website/assets/sass/syntax.sass](website/assets/sass/syntax.sass)
- [website/config.toml](website/config.toml)
- [website/cue/reference.cue](website/cue/reference.cue)
- [website/cue/reference/components/sinks/generated/greptimedb_logs.cue](website/cue/reference/components/sinks/generated/greptimedb_logs.cue)
- [website/cue/reference/components/transforms/remap.cue](website/cue/reference/components/transforms/remap.cue)
- [website/cue/reference/remap/concepts/metrics.cue](website/cue/reference/remap/concepts/metrics.cue)
- [website/cue/reference/remap/expressions.cue](website/cue/reference/remap/expressions.cue)
- [website/cue/reference/remap/expressions/function_call.cue](website/cue/reference/remap/expressions/function_call.cue)
- [website/docker-compose.yml](website/docker-compose.yml)
- [website/layouts/blog/section.html](website/layouts/blog/section.html)
- [website/layouts/partials/badge.html](website/layouts/partials/badge.html)
- [website/layouts/partials/banner.html](website/layouts/partials/banner.html)
- [website/layouts/partials/data.html](website/layouts/partials/data.html)
- [website/layouts/partials/home/community.html](website/layouts/partials/home/community.html)
- [website/layouts/partials/home/hero.html](website/layouts/partials/home/hero.html)
- [website/layouts/partials/home/installation.html](website/layouts/partials/home/installation.html)
- [website/layouts/partials/javascript/search.html](website/layouts/partials/javascript/search.html)
- [website/package.json](website/package.json)
- [website/playwright.config.ts](website/playwright.config.ts)
- [website/tests/code-blocks.spec.ts](website/tests/code-blocks.spec.ts)
- [website/tests/fixtures.ts](website/tests/fixtures.ts)
- [website/tsconfig.json](website/tsconfig.json)
- [website/yarn.lock](website/yarn.lock)

</details>



The Vector documentation system is a multi-stage pipeline that bridges Rust source code entities with a high-performance, searchable web interface. It relies on **Hugo** for static site generation, **CUE** for robust metadata schema validation, **Pagefind** for static full-text search indexing, and specialized `vdev` build commands (`vdev build vrl-docs`, `vdev build component-examples`) to synchronize component configurations and VRL function documentation directly from the Rust codebase.

---

## System Architecture and Data Flow

The documentation pipeline ensures that as components (sources, transforms, sinks) and VRL functions are modified in the Rust crates, their documentation, configuration options, and telemetry data stay synchronized via CUE metadata files and Hugo templates.

### Documentation Data Flow Architecture

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        R_SRC["RustComponentSource"]
        R_MACRO["ConfigurableComponentMacro"]
        VRL_SRC["VrlFunctionSource"]
    end

    subgraph "GenerationLayer"
        VDEV_CMD["cargo_vdev_build_command"]
        CUE_ENGINE["CueSchemaEngine"]
    end

    subgraph "WebsiteSource"
        CUE_META["CueMetadataDir"]
        HUGO_CONT["HugoContentMarkdown"]
        HUGO_TMPL["HugoLayoutsPartials"]
    end

    subgraph "SearchAndDelivery"
        PAGEFIND["PagefindSearchIndex"]
        NETLIFY_SITE["NetlifyProductionSite"]
    end

    R_SRC -->|DecoratedWith| R_MACRO
    R_MACRO -->|ExtractedBy| VDEV_CMD
    VRL_SRC -->|ExtractedBy| VDEV_CMD
    VDEV_CMD -->|OutputsJson| CUE_META
    CUE_META -->|ValidatedBy| CUE_ENGINE
    CUE_ENGINE -->|InjectedInto| HUGO_TMPL
    HUGO_CONT -->|CompiledByHugo| NETLIFY_SITE
    HUGO_TMPL -->|CompiledByHugo| NETLIFY_SITE
    NETLIFY_SITE -->|IndexedBy| PAGEFIND
```
**Sources:** [website/README.md:15-70](), [website/Makefile:23-45](), [website/config.toml:7-40]()

---

## Component Metadata and CUE Schema

Vector uses the **CUE (Configure Unify Execute)** language to define the structure of component documentation and global configuration references. This guarantees type safety for component metadata, such as deployment roles, delivery guarantees, and input/output capabilities.

### CUE Schema Organization
*   **`#Component`**: The foundational definition for every source, transform, and sink.
*   **`#Classes`**: Classifies components by delivery guarantees (`at_least_once`, `best_effort`), deployment roles (`daemon`, `sidecar`, `aggregator`), and development statuses (`stable`, `beta`, `deprecated`) [website/cue/reference.cue:30-58]().
*   **`#Enum` / `#EnumVariant`**: Restricts configuration fields to valid enumerations, supporting deprecated variants with custom messages [website/cue/reference.cue:76-96]().
*   **Global Reference**: Shared types like `#CompressionAlgorithm`, `#EventType`, and `#OperatingSystemFamily` are defined centrally in `website/cue/reference.cue` [website/cue/reference.cue:20-57]().

### Component Configuration Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NAT_COMP["ComponentMetadataDoc"]
        NAT_FIELD["ConfigFieldDescription"]
    end

    subgraph "CodeEntitySpace"
        CUE_DEF["cue_reference_components_cue"]
        TRANSFORM_CUE["remap_cue_config"]
        DATA_HTML["data_html_layout"]
    end

    NAT_COMP -->|DefinedIn| CUE_DEF
    NAT_FIELD -->|ValidatedBy| TRANSFORM_CUE
    TRANSFORM_CUE -->|RenderedVia| DATA_HTML
    DATA_HTML -->|GeneratesHtml| HTML_OUT["RenderedDocumentationPage"]
```
**Sources:** [website/cue/reference.cue:1-100](), [website/cue/reference/components/transforms/remap.cue:1-40](), [website/layouts/partials/data.html:1-50]()

---

## Documentation Generation Pipeline

The documentation pipeline is orchestrated through the `vdev` CLI tool integrated into the `website/Makefile`.

### Makefile Build Targets
*   **`cue-build`**: Invokes `cargo vdev build docs-json` to compile CUE sources into `data/docs.json` for Hugo consumption [website/Makefile:27-29]().
*   **`generate-vrl-docs`**: Runs `cargo vdev build vrl-docs` to extract VRL function documentation and write them into `cue/reference/remap/functions` [website/Makefile:40-43]().
*   **`component-examples`**: Builds valid example configuration snippets via `cargo vdev build component-examples` [website/Makefile:33-36]().
*   **`highlight-vrl`**: Executes `cargo vdev build vrl-highlights` to pre-highlight VRL syntax in rendered pages before serving or indexing [website/Makefile:91-95]().

**Sources:** [website/Makefile:23-95](), [website/README.md:30-40]()

---

## Search Indexing with Pagefind

Vector documentation uses **Pagefind** to generate a high-performance static search index directly from the built HTML output.

### Search Pipeline Implementation
1.  **Static Indexing**: The `pagefind` command parses the output directory (`public/`) and generates an optimized search index during production and preview builds [website/Makefile:97-98]().
2.  **Watch Mode**: During local development, `pagefind:watch` runs a chokidar watcher over `public/**/*.html` to incrementally update search indexes [website/package.json:5-6]().
3.  **De-indexing**: Pages can be excluded from the Pagefind index by setting `noindex: true` in their front matter [website/README.md:73-81]().

**Sources:** [website/package.json:5-11](), [website/Makefile:96-99](), [website/README.md:66-81]()

---

## Frontend Rendering System

The frontend combines Hugo templates, Tailwind CSS, Alpine.js, and Tocbot to render structured CUE metadata into interactive documentation pages.

### Template Processing and Layouts
*   **`website/layouts/partials/data.html`**: The primary engine for rendering component configuration tables. It inspects configuration keys, processes type definitions, renders requirement badges (`required`, `optional`), and displays deprecation warnings [website/layouts/partials/data.html:5-94]().
*   **Tailwind CSS & PostCSS**: Tailwind provides utility classes, styled via `website/assets/css/style.css` and processed with PostCSS [website/README.md:55-58]().
*   **Alpine.js**: Manages interactive state, light/dark mode toggles, and UI components directly through inline HTML directives (`x-data`, `x-show`, `@click`) [website/README.md:44-48]().

**Sources:** [website/layouts/partials/data.html:1-100](), [website/assets/css/style.css:1-30](), [website/README.md:43-65]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/buffer.md](docs/specs/buffer.md)
- [lib/vector-buffers/src/buffer_usage_data.rs](lib/vector-buffers/src/buffer_usage_data.rs)
- [lib/vector-buffers/src/internal_events.rs](lib/vector-buffers/src/internal_events.rs)
- [lib/vector-buffers/src/topology/channel/limited_queue.rs](lib/vector-buffers/src/topology/channel/limited_queue.rs)
- [lib/vector-common/src/internal_event/metric_name.rs](lib/vector-common/src/internal_event/metric_name.rs)
- [lib/vector-common/src/lib.rs](lib/vector-common/src/lib.rs)
- [lib/vector-core/proto/event.proto](lib/vector-core/proto/event.proto)
- [lib/vector-core/src/config/log_schema.rs](lib/vector-core/src/config/log_schema.rs)
- [lib/vector-core/src/config/mod.rs](lib/vector-core/src/config/mod.rs)
- [lib/vector-core/src/event/arbitrary_impl.rs](lib/vector-core/src/event/arbitrary_impl.rs)
- [lib/vector-core/src/event/array.rs](lib/vector-core/src/event/array.rs)
- [lib/vector-core/src/event/log_event.rs](lib/vector-core/src/event/log_event.rs)
- [lib/vector-core/src/event/metadata.rs](lib/vector-core/src/event/metadata.rs)
- [lib/vector-core/src/event/mod.rs](lib/vector-core/src/event/mod.rs)
- [lib/vector-core/src/event/proto.rs](lib/vector-core/src/event/proto.rs)
- [lib/vector-core/src/event/test/serialization.rs](lib/vector-core/src/event/test/serialization.rs)
- [lib/vector-core/src/event/trace.rs](lib/vector-core/src/event/trace.rs)
- [lib/vector-core/src/event/vrl_target.rs](lib/vector-core/src/event/vrl_target.rs)
- [lib/vector-core/src/lib.rs](lib/vector-core/src/lib.rs)
- [lib/vector-core/src/metrics/ddsketch.rs](lib/vector-core/src/metrics/ddsketch.rs)
- [lib/vector-core/src/metrics/storage.rs](lib/vector-core/src/metrics/storage.rs)
- [lib/vector-core/src/source_sender/tests.rs](lib/vector-core/src/source_sender/tests.rs)
- [lib/vector-lib/Cargo.toml](lib/vector-lib/Cargo.toml)
- [lib/vector-lib/src/lib.rs](lib/vector-lib/src/lib.rs)
- [src/app.rs](src/app.rs)
- [src/cli.rs](src/cli.rs)
- [src/conditions/datadog_search.rs](src/conditions/datadog_search.rs)
- [src/conditions/is_log.rs](src/conditions/is_log.rs)
- [src/conditions/is_metric.rs](src/conditions/is_metric.rs)
- [src/conditions/mod.rs](src/conditions/mod.rs)
- [src/conditions/vrl.rs](src/conditions/vrl.rs)
- [src/config/builder.rs](src/config/builder.rs)
- [src/config/compiler.rs](src/config/compiler.rs)
- [src/config/diff.rs](src/config/diff.rs)
- [src/config/enrichment_table.rs](src/config/enrichment_table.rs)
- [src/config/graph.rs](src/config/graph.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/config/unit_test/mod.rs](src/config/unit_test/mod.rs)
- [src/config/unit_test/unit_test_components.rs](src/config/unit_test/unit_test_components.rs)
- [src/generate.rs](src/generate.rs)
- [src/graph.rs](src/graph.rs)
- [src/lib.rs](src/lib.rs)
- [src/list.rs](src/list.rs)
- [src/main.rs](src/main.rs)
- [src/service.rs](src/service.rs)
- [src/signal.rs](src/signal.rs)
- [src/sinks/console/config.rs](src/sinks/console/config.rs)
- [src/sinks/console/mod.rs](src/sinks/console/mod.rs)
- [src/sinks/console/sink.rs](src/sinks/console/sink.rs)
- [src/sinks/util/adaptive_concurrency/tests.rs](src/sinks/util/adaptive_concurrency/tests.rs)
- [src/sources/host_metrics/process.rs](src/sources/host_metrics/process.rs)
- [src/test_util/components.rs](src/test_util/components.rs)
- [src/test_util/mod.rs](src/test_util/mod.rs)
- [src/topology/builder.rs](src/topology/builder.rs)
- [src/topology/controller.rs](src/topology/controller.rs)
- [src/topology/mod.rs](src/topology/mod.rs)
- [src/topology/running.rs](src/topology/running.rs)
- [src/topology/test/doesnt_reload.rs](src/topology/test/doesnt_reload.rs)
- [src/topology/test/mod.rs](src/topology/test/mod.rs)
- [src/topology/test/reload.rs](src/topology/test/reload.rs)
- [src/topology/test/source_finished.rs](src/topology/test/source_finished.rs)
- [src/topology/test/transient_state.rs](src/topology/test/transient_state.rs)
- [src/transforms/remap.rs](src/transforms/remap.rs)
- [src/unit_test.rs](src/unit_test.rs)
- [src/validate.rs](src/validate.rs)
- [src/vector_windows.rs](src/vector_windows.rs)
- [website/content/en/deprecations/enacted/process-runtime-counter-total-suffix.md](website/content/en/deprecations/enacted/process-runtime-counter-total-suffix.md)
- [website/cue/reference/components.cue](website/cue/reference/components.cue)
- [website/cue/reference/components/sinks.cue](website/cue/reference/components/sinks.cue)
- [website/cue/reference/components/sinks/console.cue](website/cue/reference/components/sinks/console.cue)
- [website/cue/reference/components/sources.cue](website/cue/reference/components/sources.cue)
- [website/cue/reference/components/sources/internal_metrics.cue](website/cue/reference/components/sources/internal_metrics.cue)
- [website/cue/reference/components/transforms.cue](website/cue/reference/components/transforms.cue)

</details>



This glossary defines Vector-specific terms and code entities to help onboarding engineers connect project terminology to its implementation. It focuses on the event model, configuration and topology, VRL, and selected operational concepts represented in the provided code excerpts. [src/lib.rs:18-19]()

Sources: [src/lib.rs:18-19]()

## Core Concepts

### Event

An event is a unit of observability data processed by Vector. The available event variants are `Log`, `Metric`, and `Trace`; their shared `Event` definition is in the event module. [lib/vector-core/src/event/mod.rs:1-100]()

`LogEvent` stores its fields in an `Arc<Inner>` and keeps `EventMetadata` separately. Its mutable accessor uses `Arc::make_mut` and invalidates cached size estimates before returning mutable fields. [lib/vector-core/src/event/log_event.rs:53-74]()[lib/vector-core/src/event/log_event.rs:157-164]()[lib/vector-core/src/event/log_event.rs:186-204]()

Sources: [lib/vector-core/src/event/mod.rs:1-100](), [lib/vector-core/src/event/log_event.rs:53-74](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/log_event.rs:186-204]()

### Topology

A topology is the runtime arrangement of configured components and the tasks and channels that connect them. `RunningTopology` stores component inputs, outputs, source and component task handles, configuration, and shutdown-related state. [src/topology/running.rs:63-87]()

The topology builder’s internal `Builder` maintains maps for outputs, tasks, buffers, inputs, and healthchecks while assembling topology pieces. [src/topology/builder.rs:131-145]()

Sources: [src/topology/builder.rs:131-145](), [src/topology/running.rs:63-87]()

### Component

A component is a configured part of a Vector pipeline. `Config` stores source, transform, and sink definitions in separate collections, alongside enrichment-table definitions. [src/config/mod.rs:154-168]()

The configuration module re-exports the `SourceConfig`, `TransformConfig`, and `SinkConfig` interfaces, as well as their corresponding outer configuration types. [src/config/mod.rs:67-72]()

Sources: [src/config/mod.rs:154-168](), [src/config/mod.rs:67-72]()

### VRL (Vector Remap Language)

VRL is Vector’s transformation language. `RemapConfig` accepts a program as a string or one or more file paths, and its documentation describes executing that program for each event. [src/transforms/remap.rs:52-86]()

`VrlTarget` adapts `Event` variants to VRL-compatible targets. `VrlTarget::new` converts logs and traces into values with metadata, and prepares a metric value using program information and the configured metric tag mode. [lib/vector-core/src/event/vrl_target.rs:60-73]()[lib/vector-core/src/event/vrl_target.rs:127-151]()

Sources: [src/transforms/remap.rs:52-86](), [lib/vector-core/src/event/vrl_target.rs:60-73](), [lib/vector-core/src/event/vrl_target.rs:127-151]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Ack** | Short for acknowledgement. Sink configuration describes acknowledgements as a way for connected sources that support end-to-end acknowledgement to wait for sink delivery before acknowledging receipt upstream. | [website/cue/reference/components/sinks.cue:38-53]() |
| **CoW** | Copy-on-Write. `LogEvent` stores its inner fields in `Arc<Inner>` and obtains a mutable copy through `Arc::make_mut` when mutable access is requested. | [lib/vector-core/src/event/log_event.rs:157-164]()[lib/vector-core/src/event/log_event.rs:190-195]() |
| **Backpressure** | Flow control that limits buffering. The topology builder documents `READY_ARRAY_CAPACITY` as the capacity used by concurrent transform runners before applying backpressure. | [src/topology/builder.rs:86-88]()[src/topology/builder.rs:106-113]() |
| **Finalizer** | Event-completion and acknowledgement-related types are imported into `LogEvent` from the event module, including `EventFinalizers`, `Finalizable`, and `EventFinalizer`. | [lib/vector-core/src/event/log_event.rs:28-33]() |
| **SMP** | The supplied excerpts do not define this abbreviation. Avoid inferring its expansion from the glossary’s earlier wording; consult the relevant benchmark or CI documentation before using it. | — |

Sources: [website/cue/reference/components/sinks.cue:38-53](), [lib/vector-core/src/event/log_event.rs:28-33](), [lib/vector-core/src/event/log_event.rs:157-164](), [lib/vector-core/src/event/log_event.rs:190-195](), [src/topology/builder.rs:86-88](), [src/topology/builder.rs:106-113]()

---

## System Architecture Mapping

The following diagrams connect pipeline concepts to code entities visible in the provided excerpts.

### Data Flow: From Source to Sink

This diagram maps the pipeline’s natural-language stages to configuration and topology entities. The excerpts show the builder’s component input, output, buffer, and task collections; they do not show the complete runtime send/receive sequence. [src/topology/builder.rs:131-145]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["Source data"]
        B["Transform processing"]
        C["Buffering"]
        D["Sink delivery"]
    end

    subgraph "CodeEntitySpace"
        S["SourceSender"]
        I["Builder.inputs"]
        T["Task"]
        BUF["Builder.buffers"]
        O["Builder.outputs"]
        SK["SinkOuter"]
    end

    A --> S
    S --> I
    I --> T
    T --> BUF
    BUF --> O
    O --> SK
    SK --> D
```

Sources: [src/topology/builder.rs:131-145](), [src/topology/builder.rs:53-70]()

### Application Lifecycle Mapping

`ApplicationConfig::from_config` starts an initial validated `RunningTopology`. `RunningTopology` stores the configuration and task-related state; the builder maintains the collections used while assembling topology pieces. [src/app.rs:102-125]()[src/topology/running.rs:63-87]()[src/topology/builder.rs:131-145]()

```mermaid
graph LR
    subgraph "ConfigurationInputs"
        CFG["Config"]
        DIFF["ConfigDiff"]
    end

    subgraph "InternalOrchestrator"
        APP["ApplicationConfig::from_config"]
        BUILD["TopologyPiecesBuilder"]
        TASK["Task"]
        RT["RunningTopology"]
    end

    CFG --> APP
    APP --> RT
    CFG --> BUILD
    DIFF --> BUILD
    BUILD --> TASK
    BUILD --> RT
    RT --> TASK
```

Sources: [src/app.rs:102-125](), [src/topology/builder.rs:131-145](), [src/topology/running.rs:63-87]()

---

## Internal Libraries (Workspace Members)

The main crate re-exports `vector_lib::codecs` and exposes modules including `config`, `components`, `topology`, `transforms`, `sources`, and `sinks`. These are module paths in the main crate; this table does not assert workspace membership for crates whose manifests were not included in the supplied excerpts. [src/lib.rs:33-35]()[src/lib.rs:44-110]()

| Crate or module | Role shown by the provided excerpts | Code Pointer |
| :--- | :--- | :--- |
| `vector-core` | Supplies event types and configuration types re-exported by the main crate. | [src/lib.rs:117-119]() |
| `vector-lib` | Re-exported as `vector_lib` throughout the supplied code; the main crate re-exports its `codecs` module. | [src/lib.rs:33-35]() |
| `vector_lib::codecs` | Codec API re-exported for convenience by the main crate. | [src/lib.rs:33-35]() |
| `config` | Main-crate module containing configuration APIs and component configuration types. | [src/lib.rs:46-49]()[src/config/mod.rs:53-73]() |
| `topology` | Main-crate module for topology orchestration. | [src/lib.rs:106-110]() |
| `transforms` | Main-crate module for transforms. | [src/lib.rs:106-110]() |

Sources: [src/lib.rs:33-35](), [src/lib.rs:44-110](), [src/lib.rs:117-119](), [src/config/mod.rs:53-73]()

## Domain Concepts

### Fingerprinting

A fingerprinting definition or implementation is not present in the supplied excerpts. The earlier description relating fingerprinting to file checkpoints is therefore not asserted here.

Sources: —

### Adaptive Concurrency

The internal-metrics component specification lists metrics for adaptive concurrency, including averaged round-trip time, in-flight requests, and the selected concurrency limit. These metric definitions describe observable quantities; the supplied excerpts do not show the adaptive-concurrency implementation. [website/cue/reference/components/sources/internal_metrics.cue:168-184]()

Sources: [website/cue/reference/components/sources/internal_metrics.cue:168-184]()

### Fanout

The topology builder imports `Fanout` and `ControlMessage` from the topology fanout module and stores output control channels in its `outputs` map. The provided excerpt identifies these entities but does not show their distribution algorithm. [src/topology/builder.rs:53-57]()[src/topology/builder.rs:131-145]()

Sources: [src/topology/builder.rs:53-57](), [src/topology/builder.rs:131-145]()

### Enrichment Tables

The configuration model stores enrichment-table definitions in `Config.enrichment_tables`. The topology builder references a process-global `TableRegistry` and an asynchronous lock intended to prevent topology builds and enrichment-table reloads from interleaving registry loading operations. [src/config/mod.rs:154-168]()[src/topology/builder.rs:73-77]()

Sources: [src/config/mod.rs:154-168](), [src/topology/builder.rs:73-77]()

### Internal Events & Metrics

`internal_metrics` exposes Vector’s own internal metrics so they can be collected, processed, and routed like other metrics. Its component specification includes lifecycle counters such as `started_total`, `stopped_total`, `quit_total`, and `reloaded_total`. [website/cue/reference/components/sources/internal_metrics.cue:3-9]()[website/cue/reference/components/sources/internal_metrics.cue:141-163]()

The topology builder names `internal_logs` and `internal_metrics` as internal sources. [src/topology/builder.rs:123-130]()

Sources: [website/cue/reference/components/sources/internal_metrics.cue:3-9](), [website/cue/reference/components/sources/internal_metrics.cue:141-163](), [src/topology/builder.rs:123-130]()