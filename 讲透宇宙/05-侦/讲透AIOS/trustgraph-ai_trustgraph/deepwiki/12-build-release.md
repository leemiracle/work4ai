<!-- source: DeepWiki mcp.deepwiki.com · repo trustgraph-ai/trustgraph · page 12 Build & Release · fetched 2026-11-16 -->

# Build & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



This page documents the build, packaging, and release infrastructure for TrustGraph. It describes the Makefile-based build system, the multi-container architecture, CI/CD pipelines via GitHub Actions, and the generation of deployment artifacts.

---

## Overview

TrustGraph's release infrastructure is designed to produce a synchronized set of artifacts across Python packages and container images, all tied to a single version derived from Git tags.

1.  **Python Packages**: Modular source distributions (`sdist`) for each component, published to PyPI.
2.  **Container Images**: A suite of functional OCI images (base, flow, bedrock, vertexai, hf, ocr, docling, mcp) pushed to Docker Hub with multi-architecture support (amd64/arm64).
3.  **Automated CI/CD**: GitHub Actions workflows that handle testing, building, and publishing.

---

## Artifacts Produced

### Python Packages

The build system injects version metadata into specific Python files before packaging to ensure consistency across the modular ecosystem. Each package is defined by its own directory and built into a source distribution.

| Package Directory           | PyPI Name               | Version File Injected                       |
|----------------------------|------------------------|----------------------------------------------|
| `trustgraph/`              | `trustgraph`           | `trustgraph/trustgraph_version.py` [Makefile:52]()       |
| `trustgraph-base/`         | `trustgraph-base`      | `trustgraph/base_version.py` [Makefile:44]()             |
| `trustgraph-flow/`         | `trustgraph-flow`      | `trustgraph/flow_version.py` [Makefile:45]()             |
| `trustgraph-vertexai/`     | `trustgraph-vertexai`  | `trustgraph/vertexai_version.py` [Makefile:46]()         |
| `trustgraph-bedrock/`      | `trustgraph-bedrock`   | `trustgraph/bedrock_version.py` [Makefile:47]()          |
| `trustgraph-embeddings-hf/`| `trustgraph-embeddings-hf` | `trustgraph/embeddings_hf_version.py` [Makefile:48]()   |
| `trustgraph-cli/`          | `trustgraph-cli`       | `trustgraph/cli_version.py` [Makefile:49]()              |
| `trustgraph-ocr/`          | `trustgraph-ocr`       | `trustgraph/ocr_version.py` [Makefile:50]()              |
| `trustgraph-docling/`      | `trustgraph-docling`   | `trustgraph/docling_version.py` [Makefile:51]()          |
| `trustgraph-mcp/`          | `trustgraph-mcp`       | `trustgraph/mcp_version.py` [Makefile:53]()              |

Sources: [Makefile:23-35](), [Makefile:41-54]()

---

### Container Images

Images are built using `podman` (default) [Makefile:6]() or `docker` and tagged with the global `VERSION`. The `CONTAINER_BASE` is set to `docker.io/trustgraph` defining the Docker Hub namespace [Makefile:39]().

| Container Target      | Image Repository and Tag Example                      |
|----------------------|-------------------------------------------------------|
| `container-base`     | `docker.io/trustgraph/trustgraph-base:${VERSION}`     |
| `container-flow`     | `docker.io/trustgraph/trustgraph-flow:${VERSION}`     |
| `container-bedrock`  | `docker.io/trustgraph/trustgraph-bedrock:${VERSION}`  |
| `container-vertexai` | `docker.io/trustgraph/trustgraph-vertexai:${VERSION}` |
| `container-hf`       | `docker.io/trustgraph/trustgraph-hf:${VERSION}`       |
| `container-ocr`      | `docker.io/trustgraph/trustgraph-ocr:${VERSION}`      |
| `container-docling`  | `docker.io/trustgraph/trustgraph-docling:${VERSION}`  |
| `container-mcp`      | `docker.io/trustgraph/trustgraph-mcp:${VERSION}`      |

Each container target depends on the `update-package-versions` target for version synchronization and builds the image from a specified Containerfile [Makefile:73-77]().

Sources: [Makefile:39](), [Makefile:55-58](), [Makefile:73-77]()

---

## Version Derivation

### Version Injection Overview

The `VERSION` variable is established by parsing the latest Git tag (e.g., `v1.2.3`) during CI, stripping the `v` prefix to produce `1.2.3` as the semantic version string. This version value is then injected consistently into:

- Python version files for each package `[Makefile:41-54]()`
- A JSON Net version descriptor for templating `[Makefile:131-133]()`
- Container image tags for Docker/Podman builds `[Makefile:39]()`  

```mermaid
flowchart LR
    GitTag["GitTag(v1.2.3)"] --> Describe["git describe --tags"]
    Describe --> Strip["Strip 'v' prefix"]
    Strip --> VersionVar["VERSION=1.2.3"]

    subgraph InjectionPoints
        VersionVar --> PyVersionFiles["*_version.py files"]
        VersionVar --> JsonnetFile["templates/values/version.jsonnet"]
        VersionVar --> DockerTags["Container Image Tags"]
    end

    PyVersionFiles --> BuildSdists["python -m build (sdist)"]
    DockerTags --> DockerManifest["Docker Multi-arch Manifest"]
```

Sources: [Makefile:2-4](), [Makefile:41-54](), [Makefile:131-133]()

---

## Makefile Build System

The `Makefile` serves as the orchestration tool for building, packaging, containerizing, and publishing TrustGraph artifacts. It provides a unified interface for managing version injection and multi-architecture container builds supporting amd64 and arm64 platforms.

### Build Orchestration Flow

```mermaid
graph TD
    subgraph Preparation
        UpdateVersion["update-package-versions"]
        SetVersionJsonnet["set-version (version.jsonnet)"]
    end

    subgraph PythonPackages
        UpdateVersion --> BuildPackages["packages (sdist)"]
        BuildPackages --> PypiUpload["pypi-upload (twine)"]
    end

    subgraph ContainerImages
        UpdateVersion --> BuildPlatforms["platform-%-amd64/arm64"]
        BuildPlatforms --> CombineManifest["combine-manifest-%"]
        CombineManifest --> PushManifest["push-manifest-%"]
    end
```

### Key Makefile Targets

- `update-package-versions`: Writes the `VERSION` string to all `_version.py` files within each package directory to maintain consistent versioning [Makefile:41-54]().
- `packages`: Builds source distributions (`sdist`) for all Python packages by invoking `python -m build` in each package directory [Makefile:23-35]().
- `container-%`: Generic target to build individual container images by referring to their respective Containerfiles under `containers/` [Makefile:73-77]().
- `platform-%-amd64` and `platform-%-arm64`: Build single-architecture container images for CI parallelism [Makefile:88-96]().
- `combine-manifest-%`: Combines per-platform images into a single multi-architecture manifest [Makefile:108-116]().
- `push`, `push-container-%`, and `push-manifest-%`: Push images and manifests to Docker Hub [Makefile:62-70](), [Makefile:119-126]().

Sources: [Makefile:23-38](), [Makefile:55-77](), [Makefile:88-126]()

---

## CI/CD Pipeline

TrustGraph's automated CI/CD pipelines, running on GitHub Actions, leverage this Makefile infrastructure to:

- Build and test all Python packages independently.
- Produce both amd64 and arm64 container images using a matrix strategy.
- Inject version information from Git tags dynamically.
- Authenticate with PyPI and Docker Hub securely, including using OIDC and Docker token files [Makefile:134-137]().

This automation ensures that releases are atomic and that the Python ecosystem and container images are tightly synchronized through the shared versioning mechanism.

Sources: [Makefile:134-137]()

---

## Child Pages

For detailed technical specifications of each subsystem, refer to the following:

- [Package Build System](#12.1) — Details on Python package structure, `sdist` generation, and dependency management.
- [Container Architecture](#12.2) — Breakdown of the `Containerfile` definitions and image layering dependencies.
- [Makefile Build System](#12.3) — Complete reference of all Makefile targets, version injection, and orchestration.
- [CI/CD Pipeline](#12.4) — In-depth look at GitHub Actions workflows, matrix strategies, and OIDC authentication.
- [Release Process](#12.5) — Step-by-step guide to version tagging, PyPI upload, and Docker Hub push procedures.

---

## Bridging Natural Language Components to Code Entities

TrustGraph's build and release process links high-level system concepts to concrete code artifacts as illustrated below.

### Diagram: Components and Corresponding Code Entities in Build & Release

```mermaid
graph LR
    subgraph Natural_Language
        NL_Packages["Python Packages"]
        NL_Containers["Container Images"]
        NL_Version["Versioning"]
        NL_CI_CD["CI/CD Workflows"]
    end

    subgraph Code_Entity
        ME_Makefile["Makefile"]
        PF_Containerfiles["containers/Containerfile.*"]
        PV_VersionFiles["*_version.py files"]
        PJ_VersionJsonnet["templates/values/version.jsonnet"]
        GH_Workflows[".github/workflows/*.yaml"]
    end

    NL_Packages --> ME_Makefile
    NL_Packages --> PV_VersionFiles
    NL_Containers --> ME_Makefile
    NL_Containers --> PF_Containerfiles
    NL_Version --> ME_Makefile
    NL_Version --> PV_VersionFiles
    NL_Version --> PJ_VersionJsonnet
    NL_CI_CD --> GH_Workflows
    NL_CI_CD --> ME_Makefile
```

Sources: [Makefile:1-137]()

---

This page summarizes the core build and release framework that ensures TrustGraph's modular packages and container images are coherently versioned, built, and published. For exact usage and implementation details, refer to the linked child pages.

---

