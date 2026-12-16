<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 7 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/ci-caching.md](.agents/ci-caching.md)
- [.github/backend-matrix.yml](.github/backend-matrix.yml)
- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [.github/workflows/backend_build.yml](.github/workflows/backend_build.yml)
- [.github/workflows/backend_build_darwin.yml](.github/workflows/backend_build_darwin.yml)
- [.github/workflows/backend_pr.yml](.github/workflows/backend_pr.yml)
- [.github/workflows/base-images.yml](.github/workflows/base-images.yml)
- [.github/workflows/build-test.yaml](.github/workflows/build-test.yaml)
- [.github/workflows/bump_deps.yaml](.github/workflows/bump_deps.yaml)
- [.github/workflows/image-pr.yml](.github/workflows/image-pr.yml)
- [.github/workflows/image.yml](.github/workflows/image.yml)
- [.github/workflows/image_build.yml](.github/workflows/image_build.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/secscan.yaml](.github/workflows/secscan.yaml)
- [.github/workflows/test-extra.yml](.github/workflows/test-extra.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/tests-aio.yml](.github/workflows/tests-aio.yml)
- [.github/workflows/tests-e2e.yml](.github/workflows/tests-e2e.yml)
- [.github/workflows/tests-pii-ner-e2e.yml](.github/workflows/tests-pii-ner-e2e.yml)
- [.github/workflows/tests-ui-e2e.yml](.github/workflows/tests-ui-e2e.yml)
- [.github/workflows/yaml-check.yml](.github/workflows/yaml-check.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [backend/Dockerfile.base-grpc-builder](backend/Dockerfile.base-grpc-builder)
- [backend/index.yaml](backend/index.yaml)
- [core/http/react-ui/e2e/addons-refresh.spec.js](core/http/react-ui/e2e/addons-refresh.spec.js)
- [docs/content/contributing/build-from-source.md](docs/content/contributing/build-from-source.md)
- [scripts/changed-backends.js](scripts/changed-backends.js)
- [scripts/lib/backend-filter.mjs](scripts/lib/backend-filter.mjs)
- [scripts/lib/backend-filter_test.mjs](scripts/lib/backend-filter_test.mjs)

</details>



This page outlines the LocalAI build system, which manages the compilation of the core Go binary, various gRPC backends, and container images. The build system is driven by a GNU Makefile [Makefile:1-11](), Docker multi-stage builds [Dockerfile:1-26](), and GitHub Actions workflows [.github/workflows/image.yml:1-79]().

---

## Overview

The LocalAI build system encompasses several core responsibilities:
- Compiling the core Go binary (`local-ai`) for the API server and backend orchestration [Makefile:6-11]().
- Orchestrating the build of numerous gRPC backends (such as `llama-cpp`, `whisper`, `vllm`) via backend-specific pattern rules [Makefile:1-5]().
- Managing C++ and Python dependencies and build rules [Makefile:1-5]().
- Generating multi-stage Docker container images supporting multiple hardware acceleration backends and architectures [Dockerfile:1-135]().

### Build Orchestration Architecture

The following diagram captures the high-level interaction between the `Makefile`, core components, backends, and GitHub Actions used for CI/CD, bridging system names to code entities:

```mermaid
graph TD
    subgraph "Build_Entrypoints"
        M["Makefile"]
        GA["GitHub_Actions"]
    end

    subgraph "Core_Components"
        LAI["local-ai (cmd/local-ai)"]
        LCH["local-ai-launcher (cmd/launcher)"]
    end

    subgraph "Backend_Entities"
        LCPP["backends/llama-cpp"]
        VLLM["backends/vllm"]
        DIFF["backends/diffusers"]
        WHIS["backends/whisper"]
    end

    M -->| "go build" | LAI
    M -->| "go build" | LCH
    M -->| "make backends/..." | LCPP
    M -->| "make backends/..." | VLLM
    M -->| "make backends/..." | DIFF
    M -->| "make backends/..." | WHIS

    GA -->| "Container Image Build Workflows" | D["Docker Image Generation"]
    D -->| "Uses Dockerfile and Makefile" | M
```

Sources: [Makefile:1-10](), [.github/workflows/image.yml:1-79]()

---

## Makefile Orchestration

The root `Makefile` coordinates local development tasks, dependencies, and backend builds. It features non-parallel execution blocks for dependent C++ backends [Makefile:1-4](), standard Go toolchain configuration with custom build tags like `nosqlite` and `purego_utp` [Makefile:6-37](), and version injection via linker flags [Makefile:52-70]().

For detailed information on main Makefile targets, backend pattern rules, test/lint/coverage targets, and add-on builds, see [Makefile Orchestration](#7.1).

Sources: [Makefile:1-125]()

---

## Docker Image Builds

LocalAI leverages a multi-stage `Dockerfile` [Dockerfile:1-26]() to assemble container images across multiple architectures and hardware variants. The build process incorporates base OS dependencies, hardware driver installers [Dockerfile:28-135](), and uses GitHub Actions matrix workflows [.github/workflows/image.yml:1-156]() to push images via digest [/.github/workflows/image_build.yml:151-181]().

For details about multi-stage Dockerfiles, build matrix strategies, base images, and image variants, see [Docker Image Builds](#7.2).

Sources: [Dockerfile:1-145](), [.github/workflows/image.yml:1-156](), [.github/workflows/image_build.yml:1-189]()

---

## Hardware Acceleration Support

Hardware acceleration is a critical component of the build system, allowing LocalAI to run efficiently on CPU, NVIDIA CUDA [Dockerfile:100-141](), AMD ROCm [Dockerfile:35-40](), Intel OneAPI, and Vulkan [Dockerfile:50-98]() runtimes. Configuration is governed by the `BUILD_TYPE` environment variable and associated compilation flags [Makefile:22-28]().

For an in-depth look at `BUILD_TYPE` configuration, GPU driver inclusion, detection logic (`pkg/vram`, `pkg/xsysinfo`), and compile flags, see [Hardware Acceleration Support](#7.3).

Sources: [Makefile:22-28](), [Dockerfile:28-141]()

---

## Code Entity to Build Target Mapping

To connect high-level system components with their build targets, the following diagram relates source code entities to Makefile targets and produced artifacts:

```mermaid
graph LR
    subgraph "Source_Entities"
        CMD_LAI["cmd/local-ai"]
        CMD_LCH["cmd/local-ai-launcher"]
        PROTO["pkg/grpc/proto/backend.proto"]
        UI["core/http/react-ui"]
    end

    subgraph "Makefile_Targets"
        T_BUILD["build (local-ai binary)"]
        T_LCH["build-launcher (local-ai-launcher)"]
        T_PROTO["protogen-go (gRPC Generation)"]
        T_UI["react-ui (React UI build)"]
    end

    subgraph "Output_Artifacts"
        A_BIN["local-ai (executable)"]
        A_LCH["local-ai-launcher (executable)"]
        A_GRPC["Go gRPC generated files (*.pb.go)"]
        A_DIST["core/http/react-ui/dist (UI static files)"]
    end

    CMD_LAI --> T_BUILD --> A_BIN
    CMD_LCH --> T_LCH --> A_LCH
    PROTO --> T_PROTO --> A_GRPC
    UI --> T_UI --> A_DIST

    T_BUILD -->| depends on | T_PROTO
    T_BUILD -->| depends on | T_UI
```

Sources: [Makefile:1-125]()

---

## Continuous Integration and Release

The build system integrates deeply with GitHub Actions for automated testing, scanning, and publishing:
- **Testing and Coverage:** Automated test suites run on Linux with coverage gating against a baseline [ .github/workflows/test.yml:88-160]().
- **Security Scanning:** Gosec scans Go sources and module files periodically [.github/workflows/secscan.yaml:1-52]().
- **Release Automation:** Goreleaser handles cross-platform release binaries and desktop launcher packaging [.github/workflows/release.yaml:1-59]().

Sources: [.github/workflows/test.yml:88-160](), [.github/workflows/secscan.yaml:1-52](), [.github/workflows/release.yaml:1-59]()

---

## Child Pages

- [Makefile Orchestration](#7.1) — Main Makefile targets, backend pattern rules, test/lint/coverage targets, add-on and UI build targets.
- [Docker Image Builds](#7.2) — Multi-stage Dockerfiles, build matrix strategy, base images and image variant generation.
- [Hardware Acceleration Support](#7.3) — BUILD_TYPE configuration, GPU driver inclusion, GPU/VRAM detection (`pkg/vram`, `pkg/xsysinfo`) and compile flags.

Sources: [Makefile:1-125](), [Dockerfile:1-145](), [.github/workflows/image.yml:1-156]()

---

