<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 9 Development Guide · fetched 2026-11-26 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/latest.yaml](.github/workflows/latest.yaml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/development.md](docs/development.md)
- [llama/server/CMakePresets.json](llama/server/CMakePresets.json)
- [scripts/build_docker.sh](scripts/build_docker.sh)
- [scripts/push_docker.sh](scripts/push_docker.sh)
- [scripts/tag_latest.sh](scripts/tag_latest.sh)

</details>



This page serves as the parent guide for developers contributing to Ollama, providing a high-level overview of the build setup, development workflow, platform compilation configurations, testing strategies, shared utilities, and release processes. Ollama combines a Go application layer with native C/C++ inference backends compiled via CMake [docs/development.md:1-27]().

For detailed, step-by-step instructions on any of these topics, please refer to the dedicated child pages linked below:
- Toolchain requirements and build commands: see [Building from Source](#9.1)
- Platform-specific build parameters and script options: see [Platform-Specific Build Details](#9.2)
- Testing strategy and CI workflows: see [Testing and Quality Assurance](#9.3)
- Helper packages and dependency configuration: see [Shared Utility Packages](#9.4)
- Release automation and distribution workflows: see [Release Process](#9.5)
- Documentation structure and Mintlify setup: see [Documentation Site](#9.6)

---

## 1. Building from Source

Ollama requires Go, CMake 3.24 or newer, a C/C++ compiler, and Ninja to build from source [docs/development.md:3-8](). Developers can iterate purely on the Go codebase against an existing native payload or perform full native compilation from the repository root [docs/development.md:10-27]().

Title: Natural Language to Build Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        devIdea["Developer modifies code"]
    end
    
    subgraph "Code Entity Space"
        rootCMake["CMakeLists.txt"]
        devDoc["docs/development.md"]
        buildDir["build/lib/ollama"]
    end
    
    devIdea --> devDoc
    devDoc --> rootCMake
    rootCMake --> buildDir
```
Sources: [docs/development.md:3-27]()

For complete instructions on toolchain installation, preset selection, dependency installation, and compilation commands, see [Building from Source](#9.1).

Sources: [docs/development.md:1-33]()

---

## 2. Platform-Specific Build Details

Different operating systems and hardware accelerators require specific build configurations and script hooks. Ollama supports Apple Silicon via Metal and MLX engines, Windows with Visual Studio, CUDA, ROCm, and Vulkan, and Linux with multi-stage GPU Docker builds [docs/development.md:60-157]().

Title: Platform Script Architecture Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        platformTarget["Target OS and GPU Backend Selection"]
    end
    
    subgraph "Code Entity Space"
        buildDocker["scripts/build_docker.sh"]
        pushDocker["scripts/push_docker.sh"]
        dockerfile["Dockerfile"]
    end
    
    platformTarget --> dockerfile
    dockerfile --> buildDocker
    buildDocker --> pushDocker
```
Sources: [scripts/build_docker.sh:1-35](), [scripts/push_docker.sh:1-14]()

For details on platform-specific build scripts, CMake configurations, llama.cpp/MLX superbuild pinning and patches, GPU library builds, and cross-compilation setups, see [Platform-Specific Build Details](#9.2).

Sources: [docs/development.md:60-157]()

---

## 3. Testing and Quality Assurance

Quality assurance relies on standard Go unit tests, patch verification workflows, and comprehensive integration test suites [docs/development.md:170-176](). CI/CD definitions ensure that code changes apply and pass validation across Linux, Windows, and macOS environments.

For details on the integration test suite, test tags, unit test organization, benchmark tooling, and CI workflows, see [Testing and Quality Assurance](#9.3).

Sources: [docs/development.md:170-176]()

---

## 4. Shared Utility Packages

The Ollama codebase utilizes several cross-cutting helper packages to maintain clean separation of concerns across components. These include formatting helpers (`format/`), progress tracking (`progress/`), terminal input handling (`readline/`), logging utilities (`logutil/`), concurrent map synchronization (`types/syncmap`), ordered maps (`internal/orderedmap`), and model reference parsing (`internal/modelref`). 

For a complete overview of cross-cutting helper packages, Go dependency management, and lint configuration, see [Shared Utility Packages](#9.4).

Sources: [CONTRIBUTING.md:54-58]()

---

## 5. Release Process

Releasing new versions of Ollama involves versioning synchronization, multi-architecture artifact building, code signing and notarization, Docker image publishing, and distribution through official channels.

Title: Release Automation Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        releaseEvent["GitHub Release Publication Event"]
    end
    
    subgraph "Code Entity Space"
        latestYaml[".github/workflows/latest.yaml"]
        tagScript["scripts/tag_latest.sh"]
        dockerBuild["scripts/build_docker.sh"]
    end
    
    releaseEvent --> latestYaml
    latestYaml --> tagScript
    tagScript --> dockerBuild
```
Sources: [.github/workflows/latest.yaml:1-24](), [scripts/tag_latest.sh:1-13](), [scripts/build_docker.sh:1-35]()

For details on the release workflow, artifact compilation, signing procedures, and publishing mechanisms, see [Release Process](#9.5).

Sources: [scripts/build_docker.sh:1-35](), [scripts/tag_latest.sh:1-13](), [.github/workflows/latest.yaml:1-24]()

---

## 6. Documentation Site

Ollama's official documentation is built on Mintlify. It relies on a structured configuration (`docs.json`), OpenAPI specifications (`openapi.yaml`), MDX page layouts, custom styling, and automated tooling to keep API references in sync with the codebase.

For details on the documentation site navigation, MDX organization, and extract-examples tooling, see [Documentation Site](#9.6).

Sources: [README.md:145-152]()

---

