<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile.cbm](Makefile.cbm)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [pkg/npm/README.md](pkg/npm/README.md)
- [tests/repro/repro_issue1692.c](tests/repro/repro_issue1692.c)
- [tests/repro/repro_main.c](tests/repro/repro_main.c)
- [tests/repro/repro_parallel_determinism.c](tests/repro/repro_parallel_determinism.c)
- [tests/repro/repro_ts_inherited_method.c](tests/repro/repro_ts_inherited_method.c)
- [tests/test_main.c](tests/test_main.c)

</details>



This guide provides resources for contributors and developers extending the **codebase-memory-mcp** system, focusing on build and dependency management, CI/CD and release processes, testing patterns, and security considerations. It acts as a high-level roadmap linking to detailed child pages covering these topics in depth.

---

## Dependencies and Build System

The **codebase-memory-mcp** project is a **pure C binary**, fully rewritten from the original Go implementation as of v0.5.0 [CONTRIBUTING.md:5-6](). The build system is orchestrated by `Makefile.cbm`, which handles compilation, linking, linting, and testing across multiple configurations and sanitizer builds.

### Key Highlights
- **Makefile.cbm** provides targets to build the production binary (`cbm`), run tests with sanitizers (ASan, UBSan, TSan), lint the codebase, and clean build artifacts [Makefile.cbm:4-8]().
- **Vendored Dependencies**: The project vendors essential C libraries to guarantee performance, reproducibility, and zero external runtime dependencies. These include:
  - `sqlite3` for the on-disk knowledge graph backing store
  - `mimalloc` for efficient memory allocation, replacing malloc/free in production builds
  - `yyjson` JSON parsing
  - `xxhash` fast hashing routines
  - `tre` regex engine
  - `zstd` and `lz4` compression libraries
  - `nomic-embed-code` for semantic vector embeddings compiled into the binary
  - Hashing and utility libraries like `verstable`, `wyhash`
  
  The production build binds Tree-sitter runtime and SQLite to `mimalloc` for consistent memory management [internal/cbm/cbm.c:19-25](), [Makefile.cbm:75-78]().

- **Tree-sitter Integration**: Parsing of 162 languages relies on vendored Tree-sitter grammars and a custom runtime API (`ts_runtime`) bundled under `internal/cbm/vendored/ts_runtime/` [Makefile.cbm:30-36](), [THIRD_PARTY.md:10,39]().
- **Platform Compatibility**: The build supports Linux, macOS, and Windows (via MinGW-w64), including necessary link flags such as `ws2_32`, `psapi`, and `advapi32` on Windows [Makefile.cbm:125-130]().
- **Script Helpers**: Shell scripts like `build.sh`, `env.sh`, and `clean.sh` wrap Makefile targets and set environment variables to ease building on different platforms.

For full details, see [Dependencies and Build System](#7.1).

Sources: [Makefile.cbm:1-139](), [CONTRIBUTING.md:1-72](), [internal/cbm/cbm.c:19-25](), [THIRD_PARTY.md:10,39]()

---

## CI/CD and Release Process

Continuous Integration (CI) and Continuous Delivery (CD) are implemented using GitHub Actions workflows that automate linting, testing, security audits, and multi-platform release builds.

### Workflow and Release Overview
- **Automated Linting and Static Checks**: The `scripts/lint.sh` runs tools including `clang-tidy`, `cppcheck`, and `clang-format` on every PR and push [scripts/lint.sh:1-2]().
- **Comprehensive Testing**: The `scripts/test.sh` runs all C test suites with sanitizers (ASan, UBSan, TSan) [scripts/test.sh:1-2]().
- **Security Gates**: Releases must pass an 8-layer security audit covering string scanning for dangerous calls, vendored dependency integrity, UI audit, install audit, network egress restrictions, fuzz testing, and frontend integrity [SECURITY.md:98-125]().
- **Release Builds**: Multi-platform release builds produce three candidate executables (unstripped, debug-stripped, stripped) per platform variant, each submitted to VirusTotal for scanning [SECURITY.md:121-125]().

### Release Pipeline Diagram

```mermaid
graph TB
  subgraph "CI Pipeline"
    Lint["scripts/lint.sh"]
    Test["scripts/test.sh"]
    Audit["make -f Makefile.cbm security"]
  end

  subgraph "Release Process"
    Build["_build.yml (Multi-platform Builds)"]
    Sign["Cosign Signing"]
    SBOM["SBOM Generation"]
    VirusTotal["VirusTotal Scan"]
    Publish["GitHub Release"]
  end

  Lint --> Test
  Test --> Audit
  Audit --> Build
  Build --> Sign
  Sign --> SBOM
  SBOM --> VirusTotal
  VirusTotal --> Publish
```

For full details, see [CI/CD and Release Process](#7.2).

Sources: [CONTRIBUTING.md:23-50](), [SECURITY.md:98-125](), [Makefile.cbm:4-8](), [scripts/security-audit.sh:34-47](), [scripts/lint.sh:1-2](), [scripts/test.sh:1-2]()

---

## Testing Patterns

Testing is extensive, supporting stable development and correctness across the codebase and its many language passes.

### Test Categories
- **Foundation Tests**: Validate foundational utilities such as arena allocators and hash tables.
- **Language-Specific**: Tests validate Tree-sitter extraction and Hybrid LSP semantic resolution for supported languages, e.g. Python, C#, TypeScript, PHP, Go, Rust.
- **Pipeline Integration Tests**: Found in `tests/test_pipeline.c`, covering multi-pass indexing logic and incremental indexing.
- **Bug Reproductions**: `tests/repro/repro_main.c` and associated repro suites hold reproduction-first tests for open bugs, each suite dedicated to a particular issue [tests/repro/repro_main.c:1-16]().
- **Parse Coverage**: Special tests verify that partial or failed parses signal through the system correctly.
- **Sanitizer Support**: Builds and tests run under AddressSanitizer (ASan), UndefinedBehaviorSanitizer (UBSan), and ThreadSanitizer (TSan) using build flags.
- **Security Tests**: The `security-audit.sh` enforces static code checks and security allowlists.
- **Pre-commit Hooks**: Automate linting, security gate tests, and test execution before commits [scripts/hooks/pre-commit:1-16]().
- **Benchmarking**: Scripts measure index speed and query latency to prevent regressions.

### Test Execution Flow

```mermaid
sequenceDiagram
  participant Dev as "Developer"
  participant TestScript as "scripts/test.sh"
  participant Runner as "tests/test_main.c"
  participant Framework as "test_framework.h"
  participant LSPTests as "Language LSP Tests"
  participant ReproSuites as "Bug Reproduction Suites"

  Dev->>TestScript: Invoke "scripts/test.sh"
  TestScript->>Runner: Trigger "make -f Makefile.cbm test"
  Runner->>Framework: Initialize test counters
  Runner->>LSPTests: Run language-specific extraction and LSP tests
  LSPTests-->>Runner: Return results
  Runner->>ReproSuites: Run repro bug suites
  ReproSuites-->>Runner: Return results
  Runner-->>Dev: Report test summary and exit code
```

For full details, see [Testing Patterns](#7.3).

Sources: [tests/test_main.c:1-20](), [CONTRIBUTING.md:23-34](), [scripts/security-audit.sh:1-60](), [scripts/hooks/pre-commit:9-16](), [internal/cbm/cbm.c:6-12](), [tests/repro/repro_main.c:1-16]()

---

## Test Infrastructure and VM Harness

Dedicated child pages cover the test infrastructure managed under `test-infrastructure/`. This includes Docker images for various sanitizer and compatibility environments, orchestration via `docker-compose`, and utility scripts like `run.sh` to ease local dev testing.

Additionally, a Windows VM provisioning and smoke test harness exist to validate installation and critical contracts automatically on Windows platforms, ensuring robust CI coverage.

For details, see [Test Infrastructure and VM Harness](#7.4).

---

## Security and Supply Chain

Security is a first-class concern in **codebase-memory-mcp**. The project provides:

- A detailed [SECURITY.md](SECURITY.md) policy outlining threat models, responsibility, and release practices.
- Multi-layer security gates for static allow-list auditing of dangerous API usage (`system()`, `popen()`, `fork()`, etc.), binary string analyses for suspicious calls, and UI audits.
- VirusTotal scanning of release candidates with a stringent zero-tolerance policy.
- Local-only processing guarantees: the tool reads codebases and writes agent config but never transmits code externally.
- Vendored dependency integrity checks and license compliances.
- Maintainer and CODEOWNERS processes to review critical security patches, configuration, and release artifacts.

For details, see [Security and Supply Chain](#7.5).

Sources: [SECURITY.md:1-140](), [CONTRIBUTING.md:44-50]()

---

# Bridging "Natural Language Space" to "Code Entity Space"

The diagrams below map abstract development topics to concrete C code files and entities in the repository. This aids contributors in finding relevant implementation points.

### Diagram 1: Build & Extraction Mapping

```mermaid
graph LR
  subgraph "Natural Language Space"
    "Language Grammar"["Language Grammar"]
    "Entity Extraction"["Entity Extraction"]
    "Type Inference"["Type Inference"]
    "Build System"["Build System"]
  end

  subgraph "Code Entity Space"
    TSGrammars["internal/cbm/vendored/grammars/<lang>/"]
    TS_Runtime["internal/cbm/vendored/ts_runtime/"]
    LangSpecsC["internal/cbm/lang_specs.c"]
    CBM_C["internal/cbm/cbm.c"]
    CBM_H["internal/cbm/cbm.h"]
    LSP_Impls["internal/cbm/lsp/*.c"]
    MakefileCBM["Makefile.cbm"]
  end

  "Language Grammar" --> TSGrammars
  "Language Grammar" --> TS_Runtime
  "Language Grammar" --> LangSpecsC
  "Entity Extraction" --> CBM_C
  "Entity Extraction" --> CBM_H
  "Type Inference" --> LSP_Impls
  "Build System" --> MakefileCBM
  MakefileCBM --> TSGrammars
  MakefileCBM --> TS_Runtime
  MakefileCBM --> LangSpecsC
  MakefileCBM --> CBM_C
  MakefileCBM --> LSP_Impls
```
Sources: [internal/cbm/cbm.h:9-178](), [internal/cbm/cbm.c:1-16](), [THIRD_PARTY.md:39](), [Makefile.cbm:1-8]()

### Diagram 2: Security and Pipeline Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    "Security Audit"["Security Audit"]
    "Memory Management"["Memory Management"]
    "Indexing Pipeline"["Indexing Pipeline"]
    "Testing Framework"["Testing Framework"]
  end

  subgraph "Code Entity Space"
    SecurityAuditScript["scripts/security-audit.sh"]
    SecurityAllowlist["scripts/security-allowlist.txt"]
    Mimalloc["vendored/mimalloc/"]
    ArenaC["src/foundation/arena.c"]
    PipelineC["src/pipeline/pipeline.c"]
    PassUnified["src/pipeline/pass_*.c"]
    TestMainC["tests/test_main.c"]
    TestFrameworkH["test_framework.h"]
    ReproMainC["tests/repro/repro_main.c"]
  end

  "Security Audit" --> SecurityAuditScript
  "Security Audit" --> SecurityAllowlist
  "Memory Management" --> Mimalloc
  "Memory Management" --> ArenaC
  "Indexing Pipeline" --> PipelineC
  "Indexing Pipeline" --> PassUnified
  "Testing Framework" --> TestMainC
  "Testing Framework" --> TestFrameworkH
  "Testing Framework" --> ReproMainC
```
Sources: [Makefile.cbm:46-51](), [CONTRIBUTING.md:51-72](), [scripts/security-audit.sh:4-10](), [internal/cbm/cbm.c:1-15](), [tests/test_main.c:1-5](), [tests/repro/repro_main.c:1-16]()

---

For all topics covered, contributors are encouraged to consult the respective child pages for detailed technical information and instructions.

# Child Pages

- [Dependencies and Build System](#7.1)
- [CI/CD and Release Process](#7.2)
- [Testing Patterns](#7.3)
- [Test Infrastructure and VM Harness](#7.4)
- [Security and Supply Chain](#7.5)

---

