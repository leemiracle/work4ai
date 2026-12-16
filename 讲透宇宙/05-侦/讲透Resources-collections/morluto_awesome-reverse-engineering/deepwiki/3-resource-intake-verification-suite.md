<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · page 3 Resource Intake Verification Suite · fetched 2026-11-16 -->

# Resource Intake Verification Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/README.md](examples/resource-intake/README.md)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)

</details>



The Resource Intake Verification Suite (`examples/resource-intake/`) provides a bounded, reproducible verification framework designed to validate reverse engineering tools, libraries, and parsers against independent, self-authored fixtures [examples/resource-intake/README.md:1-4](). Rather than functioning as an exhaustive test suite or a guarantee of full platform/version coverage, the suite acts as a verifiable cross-section of ten core tooling categories plus a separate decompiler evaluation runner [examples/resource-intake/README.md:1-4]().

For details on how the suite manages runtime execution, dependency constraints, specialized sub-runners, and output manifests, refer to the child sections below.

---

## 1. Runner Architecture and Verification Pipeline

The verification runner, implemented in `examples/resource-intake/verify.py`, orchestrates the execution pipeline for all bounded fixtures [examples/resource-intake/verify.py:1-24](). It processes command-line arguments, checks prerequisite runtimes and dependency version pins, sets up isolated temporary working directories, executes per-tool verification functions, and aggregates the outcomes into structured results [examples/resource-intake/README.md:7-15]().

```mermaid
---
title: "Resource Intake Runner Execution Flow"
---
flowchart TD
    CLI["verify.py CLI Args"] --> EnvCheck["Environment & Dependency Checks"]
    EnvCheck --> TempWork["Create Temp Workdir"]
    TempWork --> ToolExec["Per-Tool Verification Functions"]
    ToolExec --> Aggregate["Result Aggregation"]
    Aggregate --> Artifacts["Write results.json"]
    
    subgraph CodebaseEntities ["Codebase Entities"]
        CLI --> pyScript["verify.py"]
        ToolExec --> hermesFunc["verify_hermes_dec()"]
        Artifacts --> jsonOut["results.json"]
    end
```
Sources: [examples/resource-intake/README.md:7-15](), [examples/resource-intake/verify.py:1-24]()

For a deep dive into CLI argument parsing, dependency validation, runtime discovery, temporary workdir management, and result aggregation, see [verify.py Runner Architecture](#3.1). For details regarding individual tool fixtures—including Construct, Scapy, YARA-X, Vineflower, Malduck, hermes-dec, MemProcFS, boofuzz, Keystone/Capstone, and esptool—see [Per-Tool Verification Cases](#3.1.1). For specifics on synthetic raw image construction and page-table translation, see [MemProcFS Memory Probe](#3.1.2).

---

## 2. Environment, Dependencies and External Assets

Running the suite requires Python 3.11, JDK 17, Node.js 22, and an active internet connection to fetch pinned packages, the Vineflower JAR, and Hermes compiler tarballs [examples/resource-intake/README.md:5-16](). The suite utilizes strict cryptographic verification, downloading assets like Vineflower [examples/resource-intake/README.md:14]() and `hermes-compiler` [examples/resource-intake/verify.py:30-35]() and validating their SHA-256 digests before execution [examples/resource-intake/README.md:14](). Certain tools (such as MemProcFS and Keystone) impose strict platform constraints, executing exclusively on Linux x86-64 environments while gracefully recording as skipped on incompatible operating systems [examples/resource-intake/README.md:18-20]().

```mermaid
---
title: "Asset Verification and Environment Mapping"
---
flowchart LR
    Host["Host Platform (Linux/Darwin/Windows)"] --> PinCheck["dependency_pin_assertions"]
    PinCheck --> AssetDownload["urlopen() External Assets"]
    AssetDownload --> DigestVerify["hashlib.sha256() Check"]
    DigestVerify --> ExecTarget["Bounded Fixture Execution"]

    subgraph CodeEntities ["Verification Code Entities"]
        DigestVerify --> shaFunc["sha256() in verify.py"]
        AssetDownload --> hermesHelper["hermesc() in verify.py"]
    end
```
Sources: [examples/resource-intake/README.md:5-21](), [examples/resource-intake/verify.py:65-104]()

For details on `requirements.txt` version pins, platform markers, host matrix configurations, and external asset retrieval routines, see [Environment and Dependency Pinning](#3.2).

---

## 3. PyLingual Sub-Runner

In addition to the main `verify.py` pipeline, the suite includes a specialized sub-runner dedicated to evaluating PyLingual decompiler models across a CPython version matrix [SCOPING: This page has child pages](). This isolated workflow manages model weights, configuration parameters, and execution fixtures to produce verified JSON evidence artifacts [SCOPING: This page has child pages]().

```mermaid
---
title: "PyLingual Sub-Runner Verification Context"
---
flowchart TD
    Config["pinned_config.yaml"] --> SubRunner["run.py Sub-Runner"]
    SubRunner --> Fixtures["fixture.py Evaluation"]
    Fixtures --> CPythonMatrix["CPython Version Matrix"]
    CPythonMatrix --> OutputArtifact["verified.json Output"]

    subgraph CodeEntities ["Sub-Runner Entities"]
        SubRunner --> pyLingualRun["run.py"]
        Fixtures --> pyLingualFix["fixture.py"]
    end
```
Sources: [SCOPING: This page has child pages]()

For a complete walkthrough of the PyLingual evaluation structure, runner scripts, configuration files, version matrices, and output formatting, see [PyLingual Sub-Runner](#3.3).

---

## 4. Evidence Artifacts and Manifest Schemas

Upon successful execution, the verification suite captures inputs, hashes, execution statuses, golden bytes, and per-target logs, compiling them into comprehensive evidence artifacts [examples/resource-intake/README.md:14](). These artifacts provide an immutable audit trail verifying that each tool or parser behaves as expected against its defined fixture [examples/resource-intake/README.md:33-44]().

```mermaid
---
title: "Evidence Artifact Generation Flow"
---
flowchart TD
    ExecRun["verify.py Execution"] --> CaptureLogs["Capture Target Logs & Hashes"]
    CaptureLogs --> GoldenCheck["Verify Golden Bytes & Output"]
    GoldenCheck --> GenManifest["Generate results.json & verified.json"]

    subgraph CodeEntities ["Manifest Generation"]
        GenManifest --> jsonOutput["results.json"]
        GoldenCheck --> goldenBytes["GOLDEN bytes in verify.py"]
    end
```
Sources: [examples/resource-intake/README.md:14](), [examples/resource-intake/verify.py:28-29]()

For deep technical specifications regarding the schemas, hash tracking, status flags, golden byte definitions, and parsing of `results.json` and `verified.json`, see [Evidence Artifacts: results.json and verified.json](#3.4).

---

## Summary of Child Pages

| Child Section ID | Child Page Title | Primary Focus |
| :--- | :--- | :--- |
| **3.1** | [verify.py Runner Architecture](#3.1) | CLI arguments, dependency checks, runner lifecycle, and per-tool functions. |
| **3.1.1** | [Per-Tool Verification Cases](#3.1.1) | Bounded test fixtures (Construct, Scapy, YARA-X, Vineflower, Malduck, etc.). |
| **3.1.2** | [MemProcFS Memory Probe](#3.1.2) | Synthetic raw images, page-table construction, and `virt2phys` translation. |
| **3.2** | [Environment and Dependency Pinning](#3.2) | `requirements.txt`, platform markers, HOST_MATRIX, and SHA-256 asset validation. |
| **3.3** | [PyLingual Sub-Runner](#3.3) | CPython version matrix, model weights, and `verified.json` generation. |
| **3.4** | [Evidence Artifacts: results.json and verified.json](#3.4) | Manifest schemas, input hashes, execution statuses, and golden byte validation. |

Sources: [SCOPING: This page has child pages](), [examples/resource-intake/README.md:33-44]()

---

