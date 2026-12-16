<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 1 Vector Overview · fetched 2026-11-22 -->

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

