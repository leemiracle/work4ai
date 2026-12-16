<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 11 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/getting-started/configuration.md](docs/guide/getting-started/configuration.md)
- [docs/usage/FEATURES.md](docs/usage/FEATURES.md)
- [src/core/config.rs](src/core/config.rs)
- [src/discover/fish_script.rs](src/discover/fish_script.rs)
- [tests/fish_wrap_test.rs](tests/fish_wrap_test.rs)

</details>



This section provides deep dives into specific complex implementations and advanced RTK features, acting as a parent overview for subsystems that require specialized handling. It is intended for contributors and technical users who need to understand the underlying mechanics of RTK's token optimization and pipeline engines.

For general architectural concepts, see [Core Concepts](#3). For adding new commands, see [Adding New Commands](#10.2).

## Scope and Purpose

The advanced topics sections document implementation details that are not required for basic RTK usage but are essential for contributors and advanced operators who need to:

-   Handle piped input and standard input stream filters (`rtk pipe`).
-   Understand complex test runner output parsers and failure-only filtering.
-   Configure package manager routing and lockfile detection.
-   Examine diff condensation internals, hunk pairing, and invisible differences.
-   Manage the security and trust model, including hook integrity and custom filters.

## System Architecture: Code Entity Space

This diagram maps natural language concepts to the actual code entities and files that implement advanced subsystems in RTK.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        PipeSub[""Pipes_and_Stdin_Filters""]
        TestSub[""Test_Runner_Integration""]
        PkgSub[""Package_Manager_Detection""]
        DiffSub[""Diff_Condensation""]
        SecSub[""Security_and_Trust_Model""]
    end

    subgraph "Code_Entity_Space"
        PipeMod[""src/core/pipeline_cmd.rs""]
        TestMod[""src/parser/mod.rs""]
        PkgMod[""src/cmds/js/pnpm.rs""]
        DiffMod[""src/core/diff.rs""]
        SecMod[""src/hooks/permissions.rs""]
    end

    PipeSub --> PipeMod
    TestSub --> TestMod
    PkgSub --> PkgMod
    DiffSub --> DiffMod
    SecSub --> SecMod
```

Sources: [src/core/config.rs:119-166](), [src/discover/fish_script.rs:1-49]()

## Execution Flow: Advanced Subsystems

The following diagram illustrates how advanced execution paths interact with core routing and safety mechanisms.

```mermaid
graph LR
    subgraph "Input_Routing"
        Cmd[""Command_String""]
        Check[""try_wrap_with_probes""]
    end

    subgraph "Subsystem_Execution"
        Pipe[""stdin_filters""]
        Test[""OutputParser""]
        Diff[""FileComparison""]
    end

    subgraph "Safety_Guards"
        Guard[""never_worse""]
        Trust[""PermissionVerdict""]
    end

    Cmd --> Check
    Check --> Pipe
    Check --> Test
    Check --> Diff
    Pipe --> Guard
    Test --> Guard
    Diff --> Guard
    Guard --> Trust
```

Sources: [src/core/config.rs:119-166](), [src/discover/fish_script.rs:43-121]()

## Detailed Sub-Topics

RTK's advanced features are split into the following child pages for deep dives:

### 11.1. Pipes and Stdin Filters

This section explains how RTK handles piped input and output, focusing on `rtk pipe` and stdin-mode filters like `read_stdin`, `diff stdin`, and `curl stdin`. It covers the pipeline safety classification and the `pipeline_stdin` tests that ensure correct behavior.
For details, see [Pipes and Stdin Filters](#11.1).

### 11.2. Test Runner Integration

This section details RTK's sophisticated failure-only filtering across various test runners. It explains the 3-tier fallback system in `OutputParser` and how RTK handles complex JSON schemas for Vitest and Playwright, achieving significant output reduction by focusing on failures. It also covers patterns for `pytest`, `cargo test`/`nextest`, `go test` NDJSON, `ctest`, `surefire`, and `.trx` formats.
For details, see [Test Runner Integration](#11.2).

### 11.3. Package Manager Detection and Commands

This section describes how RTK detects package managers (`pnpm`, `yarn`, `npm`) based on lockfiles and routes commands accordingly. It covers the implementation of `package_manager_exec`, `npx`/`bunx` routing, and `pip`/`uv` integrations. It also explains how install-output filters are applied to condense verbose installation logs.
For details, see [Package Manager Detection and Commands](#11.3).

### 11.4. Diff Condensation Internals

This section delves into the internal mechanisms of RTK's diff condensation. It explains concepts like `FileComparison`, `DiffResult`, and `Hunk` pairing. It also covers the handling of invisible differences (CRLF, trailing newline), binary files, and the byte-accuracy tests that ensure fidelity.
For details, see [Diff Condensation Internals](#11.4).

### 11.5. Security and Trust Model

This section outlines RTK's security posture, including the `SECURITY.md` policy and `semgrep` scanning. It details the custom filter trust model (`rtk trust`/`untrust`), how hook integrity hashes are managed, and the safe handling of untrusted command strings to prevent injection vulnerabilities.
For details, see [Security and Trust Model](#11.5).

Sources: [src/core/config.rs:119-166](), [src/discover/fish_script.rs:43-121](), [tests/fish_wrap_test.rs:1-52]()

---

