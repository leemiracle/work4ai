<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 8 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/go-c-cpp.yml](.github/workflows/go-c-cpp.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [builder/Dockerfile](builder/Dockerfile)
- [builder/Makefile.release](builder/Makefile.release)
- [builder/init_env.sh](builder/init_env.sh)
- [functions.mk](functions.mk)
- [main.go](main.go)
- [variables.mk](variables.mk)

</details>



This page serves as the entry point for engineers looking to contribute to eCapture or build custom functionality on top of its eBPF framework. It provides a high-level overview of the build system, the process for extending the tool with new probes, and the automated quality assurance pipelines.

## Development Overview

eCapture development requires a specialized toolchain to handle the dual nature of the project: C-based eBPF kernel programs and a Go-based userspace control plane. The project uses a sophisticated multi-stage build process to handle eBPF bytecode compilation (both CO-RE and non-CO-RE), static linking of native libraries, and cross-platform packaging for Linux and Android.

### Key Build Components

| Component | Responsibility |
| :--- | :--- |
| **Makefile** | Defines primary targets like `all`, `nocore`, `ebpf`, and `build` [Makefile:4-15](). |
| **variables.mk** | Centralizes tool paths (`CMD_CLANG`, `CMD_GO`), versioning logic, and architecture detection [variables.mk:1-34](). |
| **functions.mk** | Contains reusable macros for tool version checking (`.checkver_clang`) and the `gobuild` logic [functions.mk:12-54](). |
| **libpcap** | Statically compiled as a git submodule to ensure network capture capabilities are portable [Makefile:177-186](). |
| **init_env.sh** | Shell script to automate the installation of dependencies (Clang, LLVM, Go) on Ubuntu systems [builder/init_env.sh:1-106](). |

For detailed toolchain requirements and step-by-step instructions, see [Compilation and Build](#8.1).

### Build Pipeline Flow

The following diagram illustrates the transition from source code to a functional eCapture binary.

**eCapture Build Pipeline: Source to Binary**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Compile eBPF Code"]
        S2["Link Static Libs"]
        S3["Embed Bytecode"]
        S4["Build Go Binary"]
    end

    subgraph "Code Entity Space"
        direction TB
        KERN["kern/*.c"]
        LIBP["lib/libpcap/"]
        BC["bytecode/*.o"]
        ASSETS["assets/ebpf_probe.go"]
        BIN["bin/ecapture"]

        KERN -- "make ebpf" --> BC
        LIBP -- "make lib/libpcap.a" --> BC
        BC -- "go-bindata" --> ASSETS
        ASSETS -- "gobuild macro" --> BIN
    end

    S1 -.-> KERN
    S2 -.-> LIBP
    S3 -.-> ASSETS
    S4 -.-> BIN
```
Sources: [Makefile:6-10](), [Makefile:163-165](), [functions.mk:47-54]()

---

## Extending eCapture

eCapture is designed to be extensible. Adding a new probe involves implementing specific Go interfaces in the `internal/domain` layer, writing corresponding eBPF C code in `kern/`, and registering the new module with the central factory.

The project supports two primary eBPF loading modes:
*   **CO-RE (Compile Once – Run Everywhere)**: Uses BTF (BPF Type Format) for portability across kernel versions [Makefile:117-127]().
*   **Non-CO-RE**: Compiles against specific kernel headers for older systems [Makefile:139-159]().

For a step-by-step walkthrough on adding a new capture target, see [How to Add a New Probe](#8.2).

---

## CI/CD and Quality Assurance

eCapture uses GitHub Actions to automate testing, security analysis, and the multi-platform release lifecycle. The CI ensures that every pull request and merge to the master branch is validated across `x86_64` and `arm64` architectures.

### Automated Workflows

*   **GO/C/C++ CI (`go-c-cpp.yml`)**: Triggered on every push/PR to master, v2, or v1 branches [.github/workflows/go-c-cpp.yml:1-6](). It performs linting via `golangci-lint` and executes builds for both CO-RE and non-CO-RE modes on multiple architectures [.github/workflows/go-c-cpp.yml:38-65]().
*   **Security Analysis (`codeql-analysis.yml`)**: Runs CodeQL scanning for `cpp` and `go` languages to identify potential vulnerabilities [.github/workflows/codeql-analysis.yml:32-37]().
*   **Release Pipeline (`release.yml`)**: Triggered by version tags (e.g., `v*`). It automates the creation of GitHub releases, generates release notes using the GitHub API, and handles binary packaging [.github/workflows/release.yml:1-5](), [.github/workflows/release.yml:89-98]().

### Release Lifecycle

The release process is orchestrated by `builder/Makefile.release`. It generates various distribution formats:
1.  **Tarballs**: Compressed archives created via the `release_tar` macro, containing the binary and documentation [builder/Makefile.release:102-112](), [functions.mk:62-76]().
2.  **Packages**: Automated generation of `.deb` files via `dpkg-deb` [builder/Makefile.release:141-157]() and `.rpm` files using `rpmbuild` [Makefile:65-71]().
3.  **Docker Images**: Multi-arch (`linux/amd64`, `linux/arm64`) images published to Docker Hub using `builder/Dockerfile` [.github/workflows/release.yml:163-173]().

**Release Automation Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions"
        TAG["git tag v*"]
        REL_WF["release.yml"]
        DOCK_WF["build-docker-image"]
    end

    subgraph "Build Logic"
        MK_REL["builder/Makefile.release"]
        DOCK_FILE["builder/Dockerfile"]
    end

    subgraph "Artifacts"
        DEB["build_deb target"]
        TAR["release_tar macro"]
        DOCK_HUB["Docker Hub Image"]
    end

    TAG --> REL_WF
    REL_WF -- "make release" --> MK_REL
    MK_REL --> DEB
    MK_REL --> TAR
    TAG --> DOCK_WF
    DOCK_WF -- "docker build" --> DOCK_FILE
    DOCK_FILE --> DOCK_HUB
```
Sources: [.github/workflows/release.yml:1-5](), [builder/Makefile.release:10-11](), [builder/Dockerfile:35-39](), [functions.mk:62-76]()

For a deeper dive into the automated testing infrastructure and CI configuration, see [Testing Strategy and CI/CD](#8.3).

---
Sources:
- [Makefile:1-15]()
- [variables.mk:1-137]()
- [functions.mk:1-76]()
- [.github/workflows/go-c-cpp.yml:1-128]()
- [.github/workflows/release.yml:1-174]()
- [builder/Makefile.release:1-157]()
- [builder/init_env.sh:1-106]()
- [builder/Dockerfile:1-39]()

---

