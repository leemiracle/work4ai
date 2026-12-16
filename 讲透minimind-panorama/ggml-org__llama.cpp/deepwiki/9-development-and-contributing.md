<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 9 Development and Contributing · fetched 2026-11-26 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/settings.json](.gemini/settings.json)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [skills/code-review/SKILL.md](skills/code-review/SKILL.md)
- [tests/test-export-graph-ops.cpp](tests/test-export-graph-ops.cpp)
- [tests/test-rpc-multi-server.cpp](tests/test-rpc-multi-server.cpp)
- [tests/test-rpc-multi-server.sh](tests/test-rpc-multi-server.sh)
- [tests/test-rpc-unreachable.cpp](tests/test-rpc-unreachable.cpp)
- [tools/rpc/CMakeLists.txt](tools/rpc/CMakeLists.txt)

</details>



## Purpose and scope

This page is a high-level guide to developing and contributing to `llama.cpp`. It connects the build, test, CI/CD, and upstream GGML synchronization topics; use the child pages for implementation details. For user-facing build instructions, see [Installation and Building](#2.1).

Sources: [README.md:103]()

---

## Overview

Contributions span the core library, GGML and its backends, tools, tests, and conversion code. `CODEOWNERS` maps many of these areas to reviewers and collaborators, while `CONTRIBUTING.md` and `README.md` set expectations for proposing, testing, and maintaining changes. Changes should be focused and supportable across the project’s platforms and backends [README.md:103]().

### Contribution areas mapped to code entities

```mermaid
graph LR
    contributor["Contributor"]
    core["Core inference"]
    ggml["GGML tensor library"]
    tests["Tests"]
    tools["Tools and server"]
    conversion["Model conversion"]
    coreFiles["src/"]
    ggmlFiles["ggml/src/"]
    testFiles["tests/"]
    toolFiles["tools/server/"]
    conversionFiles["conversion/"]
    contributor --> core
    contributor --> ggml
    contributor --> tests
    contributor --> tools
    contributor --> conversion
    core --> coreFiles
    ggml --> ggmlFiles
    tests --> testFiles
    tools --> toolFiles
    conversion --> conversionFiles
```

Sources: [README.md:103]()

---

## Development Environment and Guidelines

### AI usage policy and agent guidelines

AI-assisted code is permitted under strict conditions, but contributors are responsible for understanding, reviewing, and defending every submitted change. Meaningful AI assistance must be disclosed according to the contribution guidance in `CONTRIBUTING.md` and related agent rules. The project emphasizes human understanding and long-term ownership of changes [README.md:103]().

### Coding standards and pull requests

Before starting, search for related issues and pull requests. Feature proposals should begin with discussion in an issue; bug-fix pull requests should include a reproducible issue and regression test. Keep changes focused, consider cross-platform compatibility, and avoid unnecessary dependencies [README.md:103]().

Sources: [README.md:103]()

---

## Build System and Configuration

The build and configuration guide covers the project’s CMake setup, platform configuration, cross-compilation, Swift package support, and the `app/` entry point. The root `CMakeLists.txt` manages options such as `LLAMA_BUILD_IS_DEV` [CMakeLists.txt:14-22]() and extra build artifacts [CMakeLists.txt:131-140](). For details, see [Build System and Configuration](#9.1).

### CMake component mapping

```mermaid
graph LR
    root["CMakeLists.txt"]
    cmake["cmake/"]
    testCmake["examples/test-cmake/CMakeLists.txt"]
    testTarget["test-cmake"]
    root --> testCmake
    cmake --> root
    testCmake --> testTarget
```

Sources: [CMakeLists.txt:1-50](), [examples/test-cmake/CMakeLists.txt:1-16]()

---

## Testing Infrastructure

Testing is part of the contribution workflow: bug fixes need regression tests, and GGML operator changes should include corresponding backend tests. Contributors are also asked to check perplexity and performance when relevant and to run the full CI locally where possible. For test organization and local execution guidance, see [Testing Infrastructure](#9.2). [README.md:103]()

### Test registration mapped to code entities

```mermaid
graph LR
    cmake["examples/test-cmake/CMakeLists.txt"]
    testTarget["test-cmake"]
    source["examples/test-cmake/test-cmake.cpp"]
    cmake --> testTarget
    testTarget --> source
```

Sources: [examples/test-cmake/CMakeLists.txt:1-16]()

---

## CI/CD Pipeline

CI/CD is a separate area of the developer workflow, with its detailed workflows, build matrix, release process, Docker images, Nix, and benchmarks covered by [CI/CD Pipeline](#9.3). The repository assigns workflows under `.github/workflows/` to handle continuous integration and release automation [README.md:12-14]().

Sources: [README.md:12-14]()

---

## GGML Synchronization and Contributing

GGML is an important contribution area, and the repository tracks ownership across its core and backend directories. Changes to GGML should follow the project’s testing guidance, including backend consistency checks for operator changes. Scripts under `scripts/` include sync-related paths, and the child page explains the synchronization workflow in detail. For details, see [GGML Synchronization and Contributing](#9.4). [README.md:74-75]()

### Contribution workflow mapped to code entities

```mermaid
graph LR
    proposal["Issue or discussion"]
    change["Focused code change"]
    test["Regression or backend test"]
    review["Pull request review"]
    readme["README.md"]
    testFiles["tests/"]
    ggmlFiles["ggml/src/"]
    proposal --> change
    change --> test
    test --> review
    readme --> proposal
    readme --> test
    test --> testFiles
    change --> ggmlFiles
```

Sources: [README.md:74-75,103]()

### Pull request expectations

Separate unrelated changes into focused pull requests. Check for existing work first; include tests for bug fixes, and provide relevant quality or performance evidence when changes may affect inference. Maintainers wait for CI results before merging and may decline changes that do not fit the project’s architecture or maintenance capacity [README.md:103]().

Sources: [README.md:103]()

---

For detailed guidance, continue to the child pages:

- [Build System and Configuration](#9.1)
- [Testing Infrastructure](#9.2)
- [CI/CD Pipeline](#9.3)
- [GGML Synchronization and Contributing](#9.4)

---

