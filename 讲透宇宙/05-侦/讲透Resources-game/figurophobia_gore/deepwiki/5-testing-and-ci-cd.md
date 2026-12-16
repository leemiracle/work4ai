<!-- source: DeepWiki mcp.deepwiki.com · repo figurophobia/gore · page 5 Testing and CI/CD · fetched 2026-11-16 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [tests/pck_roundtrip.rs](tests/pck_roundtrip.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the quality gates, automated testing infrastructure, and continuous integration (CI) pipelines established for `gore`. The validation framework ensures that PCK parsing, cryptographic decryption, oracle key recovery, and project file extraction operate correctly across multiple platforms and Godot format versions.

As a parent page, this section introduces the primary testing architectures and continuous integration pipelines. For deep technical details, refer to the child pages:
- [Integration Tests](#5.1) — Synthetic pack builder, `encrypt_blob`, roundtrip and CLI tests.
- [CI and Release Workflows](#5.2) — `ci.yml` checks and release.yml cross-platform matrix build, version validation, artifact publishing.

---

## Quality Gate Architecture

The quality assurance pipeline combines automated static analysis, strict code formatting enforcement, and comprehensive integration test suites executed on every push and pull request.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CodeFormatting"] --> B["StaticAnalysis"]
        B --> C["IntegrationTesting"]
        C --> D["CrossPlatformMatrix"]
    end
    subgraph "CodeEntitySpace"
        A --> E["cargo_fmt [.github/workflows/ci.yml:22]()"]
        B --> F["cargo_clippy [.github/workflows/ci.yml:23]()"]
        C --> G["pck_roundtrip_tests [tests/pck_roundtrip.rs:86]()"]
        D --> H["ci_workflow [.github/workflows/ci.yml:10]()"]
    end
```
Sources: `[.github/workflows/ci.yml:10-25]`, `[tests/pck_roundtrip.rs:86-169]()`

---

## 5.1. Integration Tests

Integration testing in `gore` centers around verifying end-to-end functionality—from crafting synthetic Godot pack containers to recovering encryption keys and extracting project files [tests/pck_roundtrip.rs:1-84](). 

The test suite constructs plain and encrypted PCK archives dynamically, verifying header parsing, table decryption via AES-256-CFB routines, and file extraction matching original payloads [tests/pck_roundtrip.rs:86-169]().

```mermaid
graph LR
    subgraph "TestExecution"
        I["SyntheticPackBuilder [tests/pck_roundtrip.rs:31]()"] --> J["EncryptionBlock [tests/pck_roundtrip.rs:9]()"]
        J --> K["PckOpenValidation [tests/pck_roundtrip.rs:97]()"]
        K --> L["OracleKeyScan [tests/pck_roundtrip.rs:151]()"]
        L --> M["FileExtractionCheck [tests/pck_roundtrip.rs:128]()"]
    end
```
Sources: `[tests/pck_roundtrip.rs:9-169]()`

For full details on synthetic pack construction, cryptographic blob generation, and CLI test harnesses, see [Integration Tests](#5.1).

---

## 5.2. CI and Release Workflows

The continuous integration architecture uses GitHub Actions to automate linting, formatting checks, and multi-platform compilation matrix tests [.github/workflows/ci.yml:1-24](). 

The main test workflow runs across Linux (`ubuntu-latest`), Windows (`windows-latest`), and macOS (`macos-latest`), ensuring platform-independent correctness of file path handling and binary parsing logic [.github/workflows/ci.yml:10-15]().

```mermaid
graph TD
    subgraph "PipelineSteps"
        N["CheckoutCode [.github/workflows/ci.yml:17]()"] --> O["SetupRustToolchain [.github/workflows/ci.yml:18]()"]
        O --> P["CacheDependencies [.github/workflows/ci.yml:21]()"]
        P --> Q["FormatCheck [.github/workflows/ci.yml:22]()"]
        Q --> R["ClippyAnalysis [.github/workflows/ci.yml:23]()"]
        R --> S["ReleaseTests [.github/workflows/ci.yml:24]()"]
    end
```
Sources: `[.github/workflows/ci.yml:17-24]()`

For details on workflow jobs, matrix definitions, version validation checks, and artifact publishing scripts, see [CI and Release Workflows](#5.2).

---

