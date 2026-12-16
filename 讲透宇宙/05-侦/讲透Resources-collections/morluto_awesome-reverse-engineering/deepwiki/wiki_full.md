# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/priority-candidates.md](docs/priority-candidates.md)

</details>



The `awesome-reverse-engineering` repository provides a structured, curated catalog of reverse engineering tools, learning resources, and methodologies, paired with an evidence-backed verification tooling suite and strict provenance documentation [README.md:1-10, docs/priority-candidates.md:1-10]. 

The repository bridges high-level domain knowledge with verifiable, reproducible technical artifacts. It serves practitioners seeking tools for binary analysis, malware research, protocol inspection, firmware extraction, and AI-assisted workflows [README.md:11-30].

Sources: [README.md:1-30](), [docs/priority-candidates.md:1-10]()

---

## The Three Pillars

The architecture of the repository rests upon three core pillars that connect human-readable classification with rigorous code-level validation:

1. **The Catalog (`README.md`)**: A structured taxonomy and "Start here" routing matrix mapping practical reverse-engineering tasks to specific tool categories, ranging from assembly learning resources to instruction lifters [README.md:11-55].
2. **Review and Provenance Documentation (`docs/`)**: Systematic evaluation ledgers (`docs/priority-candidates.md`) that track tool criteria, commit snapshots, license boundaries, and evidence scopes (`reproduced` versus `documented`) [docs/priority-candidates.md:1-10].
3. **Resource Intake Verification Suite (`examples/`)**: Bounded, reproducible execution scripts and fixtures that validate component behavior, dependency pinning, and environmental constraints [docs/priority-candidates.md:7-8].

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
      A["Catalog Taxonomy" / README.md] --> B["Start Here Routing Matrix" / README.md:13-30]
      C["Review Documentation" / docs/priority-candidates.md] --> D["Priority Candidates Ledger" / docs/priority-candidates.md:1-10]
      E["Verification Suite" / examples/resource-intake] --> F["Bounded Reproducible Fixtures" / docs/priority-candidates.md:7-8]
```
Sources: [README.md:13-30](), [docs/priority-candidates.md:1-10]()

---

## High-Level Repository Organization

The repository layout separates catalog metadata, documentation, and automated verification logic into distinct top-level directories and configuration files.

### Diagram: Repository Structure and Child Navigation

```mermaid
graph TD
      Root["Awesome Reverse Engineering" / README.md] --> P1["Overview Page (Parent 1)"]
      P1 --> Child1["Repository Layout and Conventions (1.1)"]
      P1 --> Child2["Getting Started (1.2)"]
      Root --> Docs["Documentation / docs/"]
      Root --> Examples["Verification Examples / examples/"]
```
Sources: [README.md:1-56]()

---

## Child Pages

This parent page introduces the repository's high-level philosophy and pillars. For comprehensive technical breakdowns, refer to the following child pages:

- **[Repository Layout and Conventions](#1.1)** — Detailed walk-through of top-level files (`README.md`, `LICENSE` [LICENSE:1-12]), directories (`docs/`, `examples/`, `tests/`, `.github/`), and lychee link-checker configurations.
- **[Getting Started](#1.2)** — Environment setup instructions for Python 3.11 virtual environments, JDK 17, Node 22, requirement installation, and running the verification test suite locally.

Sources: [README.md:1-56](), [LICENSE:1-12](), [docs/priority-candidates.md:1-25]()

---

# Page: Repository Layout and Conventions

# Repository Layout and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [examples/resource-intake/BranchDemo.java](examples/resource-intake/BranchDemo.java)
- [examples/resource-intake/Probe.java](examples/resource-intake/Probe.java)
- [examples/resource-intake/malduck_modules/duckcfg/__init__.py](examples/resource-intake/malduck_modules/duckcfg/__init__.py)
- [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar](examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar)
- [lychee.toml](lychee.toml)

</details>



This page walks through the top-level files and directories that structure the `awesome-reverse-engineering` repository [README.md:1](). It defines the architectural conventions, asset organizations, configuration parameters, and governance policies governing the catalog and its evidence-backed verification suite.

---

## Top-Level Architecture and Layout

The repository is organized into a primary catalog entry point (`README.md`), validation logic (`tests/`), verification fixtures (`examples/`), documentation (`docs/`), CI/CD automation (`.github/`), and administrative configuration files (`lychee.toml`, `LICENSE`, `.gitignore`).

```mermaid
graph TD
    Root["Repo Root"] --> Readme["README.md"]
    Root --> LycheeCfg["lychee.toml"]
    Root --> License["LICENSE"]
    Root --> GitIgnore[".gitignore"]
    Root --> ExDir["examples/"]
    Root --> DocsDir["docs/"]
    Root --> TestsDir["tests/"]
    Root --> GithubDir[".github/"]

    ExDir --> ResIntake["examples/resource-intake/"]
    ResIntake --> DuckCfg["malduck_modules/duckcfg/__init__.py"]
    ResIntake --> BranchDemo["BranchDemo.java"]

    GithubDir --> Workflows[".github/workflows/"]
    GithubDir --> SectionArt[".github/section-art/"]

    sub-1["Catalog Routing"]
    Readme --> sub-1
    sub-1 --> StartMatrix["Start here Table README.md:11-30"]

    sub-2["Link Validation"]
    LycheeCfg --> sub-2
    sub-2 --> Exclusions["exclude (lychee.toml:12-17)"]

    Sources: README.md:1-56, lychee.toml:1-18, LICENSE:1-122, .gitignore:1-5
```

### Core Top-Level Files

- **`README.md`**: Serves as the primary catalog containing the metadata, taxonomy, 'Start here' task-routing matrix, and tool classifications [README.md:1-30](). It references section art assets stored in `.github/section-art/` [README.md:59]().
- **`lychee.toml`**: Configures the `lychee` link checker tool, establishing concurrency limits (`max_concurrency = 4`), retry behavior, request timeouts, and explicit URL exclusions for domains known to return HTTP 403 to automated clients (such as Intel, Reddit, and Chrome Developer documentation) [lychee.toml:1-17]().
- **`LICENSE`**: Establishes the project's legal dedication under the Creative Commons CC0 1.0 Universal Public Domain Dedication framework [LICENSE:1-121]().
- **`.gitignore`**: Excludes transient caches, package artifacts, and editor state files such as `.DS_Store`, `.lycheecache`, `lychee/`, and `__pycache__/` [.gitignore:1-4]().

Sources: README.md:1-56, lychee.toml:1-18, LICENSE:1-122, .gitignore:1-5

---

## Directories and Asset Conventions

The repository divides its supporting assets, verification code, and documentation into distinct subdirectories following strict naming and organization patterns.

```mermaid
graph TD
    SubLayout["Directory Layout"] --> Examples["examples/"]
    SubLayout --> Docs["docs/"]
    SubLayout --> Tests["tests/"]
    SubLayout --> GitHub[".github/"]

    Examples --> Intake["resource-intake/"]
    Intake --> MalduckMod["malduck_modules/duckcfg/"]
    MalduckMod --> InitPy["__init__.py (DuckCfg Extractor)"]
    MalduckMod --> YaraRule["duckcfg.yar"]
    Intake --> JavaSrc["BranchDemo.java & Probe.java"]

    Docs --> PriorityCand["priority-candidates.md & .json"]
    Docs --> CatalogRev["catalog-expansion-review.md"]

    Tests --> PrereqTest["test_resource_prerequisites.py"]

    GitHub --> SecArt[".github/section-art/"]
    SecArt --> LearningPng["learning.png"]

    Sources: examples/resource-intake/malduck_modules/duckcfg/__init__.py:1-26, examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7, examples/resource-intake/BranchDemo.java:1-17
```

### Directory Breakdown

- **`examples/`**: Contains bounded verification fixtures, custom parsing modules, and executable probe scripts. For instance, `examples/resource-intake/malduck_modules/duckcfg/` hosts a self-authored Malduck extractor (`DuckCfg`) and associated YARA rules (`duckcfg.yar`) used to validate configuration parsing pipelines [examples/resource-intake/malduck_modules/duckcfg/__init__.py:1-25](), [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7](). JVM verification samples such as `BranchDemo.java` and `Probe.java` test decompilation accuracy against switch-expression handling [examples/resource-intake/BranchDemo.java:1-16](), [examples/resource-intake/Probe.java:1-7]().
- **`docs/`**: Houses provenance documentation, candidate ledgers, and expansion reviews (detailed in Section 4).
- **`tests/`**: Contains automated integration and prerequisite assertions, including dependency pin checkers and protocol reader robustness tests.
- **`.github/`**: Stores GitHub Actions workflow definitions, issue templates, social preview badges [README.md:5](), and section header illustrations (e.g., `.github/section-art/learning.png`) referenced within the catalog [README.md:59]().

Sources: examples/resource-intake/malduck_modules/duckcfg/__init__.py:1-26, examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7, examples/resource-intake/BranchDemo.java:1-17, examples/resource-intake/Probe.java:1-8

---

## Configuration and Tooling Conventions

The repository maintains strict operational boundaries for external resource verification and automated checks, governed by configuration files at the root level.

### Link Verification Policy (`lychee.toml`)
Automated link validation handles rate limits and restrictive web application firewalls via explicit exclusion regexes [lychee.toml:12-17](). The configuration enforces:
- `max_concurrency = 4` to prevent triggering rate-limiting blockades [lychee.toml:1]()
- `timeout = 30` seconds per request [lychee.toml:4]()
- Explicit exclusions for domains with known anti-bot measures (Intel PIN documentation, Reddit subheadings, and Chrome DevTools guides) [lychee.toml:12-17]()

```mermaid
graph TD
    LycheeConfig["lychee.toml Config"] --> Concurrency["max_concurrency = 4 (lychee.toml:1)"]
    LycheeConfig --> Retries["max_retries = 3 (lychee.toml:2)"]
    LycheeConfig --> Timeout["timeout = 30s (lychee.toml:4)"]
    LycheeConfig --> Exclusions["exclude list (lychee.toml:12-17)"]

    Exclusions --> Intel["Intel Pin URL (lychee.toml:14)"]
    Exclusions --> Reddit["Reddit RE Subreddit (lychee.toml:15)"]
    Exclusions --> Chrome["Chrome DevTools (lychee.toml:16)"]

    Sources: lychee.toml:1-18
```

Sources: lychee.toml:1-18

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resource-examples.yml](.github/workflows/resource-examples.yml)
- [examples/resource-intake/README.md](examples/resource-intake/README.md)
- [examples/resource-intake/hbc_fixture.js](examples/resource-intake/hbc_fixture.js)
- [examples/resource-intake/requirements.txt](examples/resource-intake/requirements.txt)

</details>



## Purpose and Scope

This page outlines the local setup and execution procedures for the `awesome-reverse-engineering` resource verification environment. It details the runtime requirements—specifically Python 3.11, JDK 17, and Node.js 22—along with operating system dependencies, virtual environment configuration, installation of pinned package requirements from `[examples/resource-intake/requirements.txt](), and the execution workflows for both the prerequisite tests and the bounded resource intake verification runner (`verify.py`).

Sources: `[examples/resource-intake/README.md:1-5](), [examples/resource-intake/requirements.txt:1-11]()`

---

## 1. Runtime Environment and Prerequisites

To successfully execute the verification suite and prerequisite checks, the host system must provision specific language runtimes and native libraries. The environment mirrors the continuous integration pipeline defined in `[.github/workflows/resource-examples.yml]()`.

### Runtime Matrix

| Runtime / Tool | Minimum Version | Purpose / Component |
| --- | --- | --- |
| **Python** | 3.11 | Core runner, pip package execution, environment orchestration (`[examples/resource-intake/README.md:5]()`) |
| **JDK** | 17 (Temurin) | Java compiler and runtime for testing Vineflower decompiler fixtures (`[examples/resource-intake/README.md:5]()`, `[.github/workflows/resource-examples.yml:35-38]()`) |
| **Node.js** | 22 | Hermes compiler and bytecode fixture compilation (`[examples/resource-intake/README.md:5-16]()`, `[.github/workflows/resource-examples.yml:39-41]()`) |
| **libusb-1.0** | 1.0 (Linux) | Native library dependency required by MemProcFS (`[examples/resource-intake/README.md:18](), [.github/workflows/resource-examples.yml:44-45]()`) |

Sources: `[examples/resource-intake/README.md:5-18](), [.github/workflows/resource-examples.yml:25-45]()`

---

## 2. Local Virtual Environment and Dependency Installation

To prevent pollution of global package spaces and ensure exact alignment with pinned component constraints, dependencies must be installed within an isolated Python 3.11 virtual environment (`venv`).

### Linux / macOS Setup

From the repository root, execute the following shell script to create a temporary or local virtual environment, upgrade package utilities, and install pinned dependencies from `[examples/resource-intake/requirements.txt]()`:

```bash
resource_examples_dir="$(mktemp -d)"
python3.11 -m venv "$resource_examples_dir/venv"
"$resource_examples_dir/venv/bin/python" -m pip install -r examples/resource-intake/requirements.txt
```

### Windows Setup

On Windows systems with Python 3.11 and JDK 17+ installed, run the equivalent PowerShell commands:

```powershell
$resourceExamplesDir = Join-Path ([System.IO.Path]::GetTempPath()) ("resource-examples-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $resourceExamplesDir | Out-Null
py -3.11 -m venv (Join-Path $resourceExamplesDir "venv")
$resourcePython = Join-Path $resourceExamplesDir "venv\Scripts\python.exe"
& $resourcePython -m pip install -r examples/resource-intake/requirements.txt
```

Sources: `[examples/resource-intake/README.md:5-31](), [examples/resource-intake/requirements.txt:1-11]()`

---

## 3. Prerequisite Test Suite Execution

Before running the full verification suite, validate environment prerequisites using the test suite runner (`test_resource_prerequisites.py`). This guarantees that dependency pins, Java installations, and compiler components are correctly resolved.

```bash
python -m unittest discover -s tests -p test_resource_prerequisites.py -v
```

In the GitHub Actions workflow, this acts as an early gatekeeper before heavier native tools or downloads are invoked:

```yaml
- name: Check prerequisite diagnostics
  run: python -m unittest discover -s tests -p test_resource_prerequisites.py -v
```

Sources: `[.github/workflows/resource-examples.yml:42-43]()`

---

## 4. Execution Flow Architecture

The initialization and verification data flow connects external runtime components, virtual environment boundaries, prerequisite checks, and the intake runner `verify.py`.

```mermaid
graph TD
    subgraph "Host Environment"
        PY["Python 3.11"]
        JDK["JDK 17"]
        NODE["Node.js 22"]
        LIB["libusb-1.0-0"]
    end

    subgraph "Virtual Environment Setup"
        VENV["venv creation"]
        PIP["pip install -r requirements.txt"]
    end

    subgraph "Gate & Verification"
        PREREQ["test_resource_prerequisites.py"]
        VERIFY["verify.py"]
        RES["results.json / Artifacts"]
    end

    PY --> VENV
    JDK --> PREREQ
    NODE --> PREREQ
    LIB --> VERIFY
    VENV --> PIP
    PIP --> PREREQ
    PREREQ --> VERIFY
    VERIFY --> RES
```
Sources: `[examples/resource-intake/README.md:5-18](), [.github/workflows/resource-examples.yml:25-57]()`

---

## 5. Running the Resource Intake Verification Suite

Once dependencies are installed and prerequisites pass, execute `verify.py` to run the bounded verification fixtures (Construct, Scapy, YARA-X, Vineflower, Malduck, hermes-dec, MemProcFS, boofuzz, Keystone, and esptool).

```bash
python examples/resource-intake/verify.py --output "$resource_examples_dir/results"
```

### Operational Considerations & Platform Limits

1. **External Asset Downloads**: The runner automatically downloads [Vineflower 1.12.0](https://github.com/Vineflower/vineflower/releases/tag/1.12.0) and two `hermes-compiler` npm tarballs, verifying their SHA-256 digests prior to extraction and execution `[examples/resource-intake/README.md:14]()`.
2. **Platform-Specific Skips**:
   - **MemProcFS**: Runs exclusively on Linux x86-64 when `libusb-1.0` is present; skipped on other platforms `[examples/resource-intake/README.md:18]()`.
   - **Keystone / Capstone**: Pins are evaluated on Linux x86-64; ARM hosts lack prebuilt wheels and would require source compilation `[examples/resource-intake/README.md:20]()`.
3. **Artifact Generation**: Successful runs output a `results.json` manifest alongside generated fixture artifacts within the specified output directory `[examples/resource-intake/README.md:14]()`.

Sources: `[examples/resource-intake/README.md:1-21](), [.github/workflows/resource-examples.yml:48-57]()`

---

## 6. Verification Pipeline Execution Map

The following entity-relationship flow details the execution stages from workflow trigger to artifact persistence, emphasizing specific script entrypoints and modules.

```mermaid
graph LR
    subgraph "Trigger & Gate"
        WF["resource-examples.yml"] -->|Discovers| TP["test_resource_prerequisites.py"]
    end

    subgraph "Provisioning"
        TP -->|Validates| RT["Runtime Runtimes (Python, JDK, Node)"]
        RT -->|Installs| REQ["requirements.txt"]
    end

    subgraph "Execution Pipeline"
        REQ -->|Invokes| VP["verify.py"]
        VP -->|Executes Fixture| CN["Construct / Scapy / Vineflower / etc."]
        CN -->|Writes Manifest| RJ["results.json"]
    end

    RJ -->|Uploaded by| UA["actions/upload-artifact"]
```
Sources: `[examples/resource-intake/README.md:1-15](), [examples/resource-intake/requirements.txt:1-11](), [.github/workflows/resource-examples.yml:1-57]()`

---

# Page: The Catalog (README.md)

# The Catalog (README.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The catalog serves as the central index of the repository (`README.md`), structuring reverse engineering tools, frameworks, and learning resources into a task-oriented taxonomy [README.md:1-56](). This parent page outlines the catalog's structural organization, the `Start here` routing matrix, entry schemas, and visual assets, while delegating domain-specific deep dives to specialized child pages.

## 2. The Catalog Architecture and Taxonomy

The catalog indexes resources based on practitioner workflows rather than rigid alphabetical or technical groupings. Users enter the catalog through the `Start here` routing matrix [README.md:11-30](), which maps investigation tasks directly to designated sections within `README.md` [README.md:31-55](). Each catalog entry follows a standardized schema: a Markdown link pointing to the tool or resource upstream, a concise descriptive summary of its capabilities, and an explicit **commercial** marker where applicable [README.md:9]().

Visual section art (`.github/section-art/`) grounds each major category with a dedicated illustration (such as `.github/section-art/learning.png` [README.md:59] and `.github/section-art/file-triage.png` [README.md:85]), preserving consistent stylistic branding across the repository.

```mermaid
graph TD
    UserQuery["User Task / Query"] --> RoutingMatrix["Start here Routing Matrix README.md:11-30"]
    RoutingMatrix --> TriageTask["Identify File / Triage README.md:35"]
    RoutingMatrix --> NativeTask["Native Disassembly / Debugging README.md:36-37"]
    RoutingMatrix --> DynamicTask["Dynamic Instrumentation README.md:38"]
    RoutingMatrix --> AITask["AI-Assisted Analysis README.md:51"]

    TriageTask --> SecTriage["File identification and triage section README.md:35"]
    NativeTask --> SecNative["Native analysis and debuggers sections README.md:36-37"]
    DynamicTask --> SecDynamic["Dynamic instrumentation section README.md:38"]
    AITask --> SecAI["AI-assisted analysis section README.md:51"]

    SecTriage --> Child21["Child Page 2.1: Static & Native Tooling"]
    SecNative --> Child21
    SecDynamic --> Child22["Child Page 2.2: Dynamic & Malware"]
    SecAI --> Child23["Child Page 2.3: AI & MCP Integrations"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class UserQuery,RoutingMatrix,TriageTask,NativeTask,DynamicTask,AITask,SecTriage,SecNative,SecDynamic,SecAI,Child21,Child22,Child23 default;
```
*Figure 2.1: Mapping Natural Language User Tasks to Catalog Sections and Child Pages.*

Sources: `[README.md:1-56]()`

---

## 2.1. Static Analysis, Triage and Native Tooling Sections

The static analysis and native tooling segments of the catalog cover file identification, binary triage, interactive disassemblers, native decompilers, source-level and kernel debuggers, binary diffing engines, and structured file format parsers [README.md:35-36,46,48](). These sections catalog utilities used before execution occurs, allowing analysts to dissect PE, ELF, Mach-O, and custom binary formats.

```mermaid
graph TD
    CatalogRoot["README.md Contents README.md:31-56"] --> Triage["File Identification and Triage README.md:35"]
    CatalogRoot --> Native["Native Analysis README.md:36"]
    CatalogRoot --> Debug["Debuggers README.md:37"]
    CatalogRoot --> Diff["Binary Diffing and Patch Analysis README.md:48"]
    CatalogRoot --> Formats["File Formats README.md:46"]

    Triage --> TriageTools["Signatures and Triage Utilities"]
    Native --> NativeTools["Disassemblers and Decompilers"]
    Debug --> DebugTools["Native and System Debuggers"]
    Diff --> DiffTools["Patch and Binary Comparison"]
    Formats --> FormatTools["Format Parsers and Specs"]

    TriageTools --> Child21Target["Detailed in Child Page 2.1"]
    NativeTools --> Child21Target
    DebugTools --> Child21Target
    DiffTools --> Child21Target
    FormatTools --> Child21Target

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class CatalogRoot,Triage,Native,Debug,Diff,Formats,TriageTools,NativeTools,DebugTools,DiffTools,FormatTools,Child21Target default;
```
*Figure 2.2: Static Analysis and Native Tooling Taxonomy.*

For comprehensive tool listings, evaluation criteria, and operational caveats regarding static analysis tools, see [Static Analysis, Triage and Native Tooling Sections](#2.1).

Sources: `[README.md:31-56]()`

---

## 2.2. Dynamic, Malware, Firmware and Protocol Sections

When static examination is insufficient, analysts rely on dynamic instrumentation, tracing, deobfuscation frameworks, malware sandboxes, firmware rehosting utilities, and network protocol analyzers [README.md:38-40,44-45,49-50](). These catalog sections group environments designed to safely execute untrusted binaries, inspect runtime memory, emulate microcontroller hardware, and lift machine code into intermediate representations.

| Catalog Domain | Primary Investigation Focus | Representative Capabilities |
| --- | --- | --- |
| Dynamic instrumentation [README.md:38]() | Runtime hooking & tracing | Function interception, memory tracing, API logging |
| Deobfuscation [README.md:39]() | Anti-analysis bypass | Control flow flattening removal, unpacking, import reconstruction |
| Malware analysis [README.md:40]() | Sandbox & memory forensics | Behavioral reporting, memory image carving, IOC extraction |
| Firmware & hardware [README.md:45]() | Embedded systems | Flash extraction, hardware debugging, device emulation |
| Web & protocols [README.md:44]() | Network traffic & APIs | Packet crafting, fuzzing, protocol dissectors |
| Symbolic execution [README.md:49]() | Formal path exploration | Constraint solving, automated test-case generation |
| Instruction lifting [README.md:50]() | Semantics & IR conversion | Translating native opcodes into intermediate languages |

For detailed breakdowns of tools across these domains, see [Dynamic, Malware, Firmware and Protocol Sections](#2.2).

Sources: `[README.md:38-50]()`

---

## 2.3. AI-Assisted Analysis and MCP Integrations

The AI-assisted analysis category indexes modern extensions, Model Context Protocol (MCP) servers, and LLM agent integrations that interact directly with reverse-engineering environments [README.md:51](). These entries facilitate automated function naming, type recovery, vulnerability hunting, and natural-language querying across disassemblers and debuggers like IDA Pro, Ghidra, Binary Ninja, radare2, WinDbg, and Chrome DevTools.

For information regarding agent prerequisites, plugin installation workflows, and supported host environments, see [AI-Assisted Analysis and MCP Integrations](#2.3).

Sources: `[README.md:51]()`

---

## 2.4. Learning, Practice and Related Lists

The foundational and community-driven sections of the catalog provide educational pathways for newcomers and advanced practitioners alike [README.md:52-57,75](). These entries span structured assembly tutorials [README.md:61](), foundational and modern textbooks [README.md:75-83](), interactive CTF practice ranges, sample binary collections, and related awesome lists [README.md:53]().

For curated listings of books, training platforms, challenge environments, and community resources, see [Learning, Practice and Related Lists](#2.4).

Sources: `[README.md:52-83]()`

---

# Page: Static Analysis, Triage and Native Tooling Sections

# Static Analysis, Triage and Native Tooling Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/section-art/apps-protocols.png](.github/section-art/apps-protocols.png)
- [.github/section-art/binary-analysis.png](.github/section-art/binary-analysis.png)
- [.github/section-art/debugging.png](.github/section-art/debugging.png)
- [.github/section-art/diffing.png](.github/section-art/diffing.png)
- [.github/section-art/file-formats.png](.github/section-art/file-formats.png)
- [.github/section-art/file-triage.png](.github/section-art/file-triage.png)
- [README.md](README.md)

</details>



## Purpose and Scope

This page details the structural catalog sections dedicated to static file identification, triage, native disassembly and decompilation, debugging, binary diffing, and file format specifications within the `awesome-reverse-engineering` repository (`README.md`). It defines how raw binary artifacts are systematically categorized, routed, and investigated using curated industry tools and references.

Sources: [README.md:1-30]()

---

## 1. File Identification and Triage

The **File identification and triage** section provides tools and resources used to inspect unfamiliar binaries, determine architecture, identify packed or compiled languages, and extract embedded metadata before full-scale reverse engineering begins.

### Taxonomy and Routing
Users looking to identify an executable and its capabilities are routed directly from the root dispatch matrix to the triage anchor (`README.md:16`). 

```mermaid
graph TD
    A["UserTask:IdentifyExecutable"] --> B["StartHereMatrix:README.md"]
    B --> C["CatalogSection:FileIdentificationAndTriage"]
    C --> D["SectionArtAsset:.github/section-art/file-triage.png"]
    C --> E["Tools:DetectItEasy,File,Binwalk,YARA"]

    sub-1[Sources]
    style sub-1 fill:none,stroke:none
    sub-1 -.-> F["README.md:16-16"]
    sub-1 -.-> G[".github/section-art/file-triage.png:1-42"]
```
Sources: [README.md:11-16](), [.github/section-art/file-triage.png:1-42]()

### Catalog Coverage
Entries in this section focus on signature scanning, entropy analysis, and structural unpacking indicators. Triage assets leverage visual indicators and automated format markers as detailed in the section art asset `.github/section-art/file-triage.png`.

Sources: [README.md:84-115]()

---

## 2. Native Analysis, Disassemblers, and Decompilers

The **Native analysis** section catalogs tools that translate machine instructions into control flow graphs (CFGs), abstract syntax trees (ASTs), and high-level pseudocode representations for compiled binaries (x86, x64, ARM, MIPS, RISC-V).

### Architecture Mapping

```mermaid
graph TD
    A["UserTask:ReadNativeCode"] --> B["CatalogSection:NativeAnalysis"]
    B --> C["SectionArtAsset:.github/section-art/binary-analysis.png"]
    B --> D["ToolClass:DisassemblersAndDecompilers"]
    D --> E["Ghidra:TheGhidraBook"]
    D --> F["IDAPro:Commercial"]
    D --> G["BinaryNinja:Commercial"]
    D --> H["Radare2AndCutter"]

    sub-2[Sources]
    style sub-2 fill:none,stroke:none
    sub-2 -.-> I["README.md:17-17"]
    sub-2 -.-> J[".github/section-art/binary-analysis.png:1-51"]
```
Sources: [README.md:17-17](), [.github/section-art/binary-analysis.png:1-51]()

### Core Tooling Breakdown
| Tool / Resource | Category | Description |
| --- | --- | --- |
| **Ghidra** | Open Source | NSA-developed disassembler and decompiler suite with cross-architecture support and script automation (`README.md:82`) |
| **IDA Pro** | Commercial | Industry-standard native disassembler with advanced graph analysis and extension APIs |
| **Binary Ninja** | Commercial / Free | Analysis framework focusing on intermediate language (IL) lifts and modular architecture |
| **Radare2 / Cutter** | Open Source | CLI-first reverse engineering framework and its graphical front-end |

Sources: [README.md:80-83]()

---

## 3. Debuggers and Dynamic Inspection

When static inspection is insufficient, analysts transition to interactive debugging. The **Debuggers** catalog section outlines native, user-mode, and kernel-mode debugging utilities.

```mermaid
graph TD
    A["UserTask:StepThroughCode"] --> B["CatalogSection:Debuggers"]
    B --> C["SectionArtAsset:.github/section-art/debugging.png"]
    B --> D["Debuggers:x64dbg,WinDbg,GDB,LLDB"]

    sub-3[Sources]
    style sub-3 fill:none,stroke:none
    sub-3 -.-> E["README.md:17-17"]
    sub-3 -.-> F[".github/section-art/debugging.png:1-33"]
```
Sources: [README.md:17-17](), [.github/section-art/debugging.png:1-33]()

### Debugging Capabilities
* **x64dbg**: Open-source x64/x32 debugger for Windows with plugin architecture and dynamic patching support.
* **WinDbg**: Microsoft kernel and user-mode debugging toolchain used for OS internals and crash dump triage.
* **GDB / LLDB**: Standard Unix/Linux debugging environments integrated into cross-platform development toolchains.

Sources: [README.md:17-20]()

---

## 4. Binary Diffing and Patch Analysis

The **Binary diffing and patch analysis** catalog section covers tools designed to compare two binary variants (e.g., security patch analysis, firmware version diffing, and compiler optimization evaluations).

```mermaid
graph TD
    A["UserTask:CompareBuildsOrAuditDiffs"] --> B["CatalogSection:BinaryDiffing"]
    B --> C["SectionArtAsset:.github/section-art/diffing.png"]
    B --> D["Tools:Bindiff,GhidraDiff,Diaphora"]

    sub-4[Sources]
    style sub-4 fill:none,stroke:none
    sub-4 -.-> E["README.md:27-27"]
    sub-4 -.-> F[".github/section-art/diffing.png:1-44"]
```
Sources: [README.md:27-27](), [.github/section-art/diffing.png:1-44]()

### Key Diffing Methodologies
* **Structural CFG Matching**: Graph isomorphism algorithms matching basic blocks across compiler version changes.
* **Heuristic Byte Matching**: Fast diffing based on function hash signatures and imported symbols.

Sources: [README.md:27-28]()

---

## 5. File Formats and Structure References

The **File formats** section catalogs specifications, visual posters, and structural parsers for executable formats (PE, ELF, Mach-O), archives, and document structures.

```mermaid
graph TD
    A["UserTask:InspectBinaryFormat"] --> B["CatalogSection:FileFormats"]
    B --> C["SectionArtAsset:.github/section-art/file-formats.png"]
    B --> D["References:CorkamiPics,CorkamiPoCs"]

    sub-5[Sources]
    style sub-5 fill:none,stroke:none
    sub-5 -.-> E["README.md:25-25"]
    sub-5 -.-> F[".github/section-art/file-formats.png:1-46"]
```
Sources: [README.md:25-25](), [.github/section-art/file-formats.png:1-46]()

### Format Reference Resources
* **Corkami Visuals**: Architectural diagrams illustrating overlapping header fields, section alignments, and parser edge cases (`README.md:63`).
* **PoC Collections**: Minimal reproducible samples illustrating malformed headers and parser boundary vulnerabilities (`README.md:64`).

Sources: [README.md:63-64]()

---

# Page: Dynamic, Malware, Firmware and Protocol Sections

# Dynamic, Malware, Firmware and Protocol Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/section-art/firmware-hardware.png](.github/section-art/firmware-hardware.png)
- [.github/section-art/learning.png](.github/section-art/learning.png)
- [.github/section-art/web-protocols.png](.github/section-art/web-protocols.png)
- [README.md](README.md)

</details>



## Purpose and Scope

This leaf page details the catalog taxonomy, domain categorization, and structural organization for the runtime, security research, and systems-level sections of the repository. Specifically, it covers **dynamic instrumentation and tracing**, **deobfuscation and anti-analysis**, **malware analysis**, **firmware and hardware**, **web and protocols**, **symbolic execution and formal analysis**, and **instruction lifting and semantics** as defined in `README.md` [README.md:38-50](). These sections group tools designed for observing active program state, neutralizing anti-analysis countermeasures, inspecting malware artifacts, parsing embedded device images, dissecting network protocols, and performing automated program reasoning.

---

## Dynamic Instrumentation and Tracing

The dynamic instrumentation section catalogues utilities that hook, trace, and modify process execution at runtime without requiring static source modification. These tools interact directly with target address spaces, intercepting function calls, inspecting memory registers, and logging control-flow transitions.

### Core Capabilities and Tool Taxonomy
* **Process Interception & Scripting**: Frameworks like Frida allow runtime code injection and JavaScript-driven instrumentation of native applications across multiple operating systems.
* **Dynamic Binary Translation (DBT)**: Frameworks like Intel PIN and DynamoRIO provide APIs to build custom analysis tools that inspect or modify instructions on the fly as blocks execute.
* **Tracing & Logging**: Syscall tracing (`strace`), library call tracing (`ltrace`), and instruction-level logging tools provide immediate visibility into external interactions and input/output parameters.

```mermaid
graph TD
    A["TargetBinary"] --> B["DynamicInstrumentationEngine"]
    B --> C["FridaCodeInjection"]
    B --> D["IntelPIN_DBT"]
    B --> E["DynamoRIO_Client"]
    C --> F["RuntimeJavaScriptHooks"]
    D --> G["InstructionInspectionAPI"]
    E --> H["BasicBlockTraceLogger"]

    subgraph "Execution Flow"
    A
    B
    end

    subgraph "Catalog Categories [README.md:38-38]"
    C
    D
    E
    end
```
*Sources: [README.md:38-38]()*

---

## Deobfuscation and Anti-Analysis

The deobfuscation and anti-analysis catalog grouping focuses on tools used to defeat packing, code obfuscation, control-flow flattening, virtual-machine-based protection, and anti-debugging checks.

### Mechanisms and Solutions
* **Unpacking & Import Rebuilding**: Automated and semi-automated unpackers restore original entry points and reconstruct Import Address Tables (IAT) altered by packers like UPX, Themida, or custom loaders.
* **Anti-Debugging Countermeasures**: Plugins and kernel drivers (e.g., ScyllaHide) hook API calls (`IsDebuggerPresent`, `CheckRemoteDebuggerPresent`, `NtQueryInformationProcess`) and manipulate PEB flags to hide analysis environments.
* **Control-Flow Unflattening**: Symbolic execution and intermediate representation (IR) transforms simplify obfuscated state machines back into readable structured control flow.

```mermaid
graph TD
    A["ObfuscatedBinary [README.md:39-39]"] --> B["AntiAnalysisBypass"]
    B --> C["ScyllaHideDebuggerPlugin"]
    B --> D["AutomatedUnpacker"]
    D --> E["IATReconstruction"]
    D --> F["OEP_Finder"]
    E --> G["CleanPE_Binary"]
    F --> G

    subgraph "Code Entity Space"
    C
    D
    E
    F
    end
```
*Sources: [README.md:39-39]()*

---

## Malware Analysis

The malware analysis section indexes specialized sandboxes, memory forensics frameworks, signature scanners, and static-dynamic correlators tailored for examining malicious software samples.

### Key Components
* **Memory Forensics**: Frameworks like Volatility and MemProcFS analyze volatile RAM dumps to recover hidden processes, injected DLLs, network connections, and kernel hooks.
* **Signature Matching & Triage**: Pattern-matching engines like YARA and YARA-X evaluate files against custom rulesets to classify families and identify embedded payloads.
* **Behavioral Sandboxing**: Isolated execution environments record filesystem modifications, registry updates, and process spawn trees.

```mermaid
graph TD
    A["SuspiciousSample [README.md:40-40]"] --> B["MalwareAnalysisPipeline"]
    B --> C["YARA_X_Scanner"]
    B --> D["MemProcFS_MemoryProbe"]
    B --> E["SandboxedExecution"]
    C --> F["RuleMatchArtifacts"]
    D --> G["ProcessListAndInjections"]
    E --> H["BehavioralLogs"]

    subgraph "Natural Language Space: Malware Analysis Taxonomy"
    A
    B
    end

    subgraph "Code Entity Space: Verification Fixtures"
    C
    D
    end
```
*Sources: [README.md:40-40]()*

---

## Firmware and Hardware

This section covers utilities dedicated to extracting, parsing, emulating, and rehosting firmware binaries from routers, IoT devices, microcontrollers, and UEFI images.

### Architecture and Data Flow
* **Filesystem Extraction**: Tools like `binwalk`, `firmware-mod-kit`, and `unsquashfs` scan raw binary blobs for known file signatures, compressed archives, and custom bootloader headers.
* **Emulation & Rehosting**: System emulators like QEMU combined with hardware communication libraries allow running firmware user-space binaries or full system images outside physical hardware.
* **Hardware Interfacing**: Utilities interacting with JTAG, SWD, and UART serial interfaces for debugging and flash memory dumping.

```mermaid
graph TD
    A["RawFirmwareDump [README.md:45-45]"] --> B["BinwalkSignatureScan"]
    B --> C["FilesystemExtractor"]
    C --> D["SquashFS_CPIO_Parser"]
    C --> E["QEMU_SystemEmulation"]
    E --> F["RehostedPeripheralSimulation"]

    subgraph "Firmware Analysis Flow"
    A
    B
    C
    end
```
*Sources: [README.md:45-45]()*

---

## Web and Protocols

The web and protocols section indexes proxies, packet capture engines, protocol fuzzers, and packet construction libraries used for auditing network services and client-server communications.

### Core Modules
* **Traffic Interception**: HTTP/HTTPS proxies (e.g., mitmproxy, Burp Suite) allow inspection and modification of application-layer web traffic in real time.
* **Packet Crafting & Parsing**: Low-level socket and packet manipulation libraries like Scylla/Scapy enable custom network protocol implementation and stateful packet injection.
* **Protocol Fuzzing**: Frameworks like boofuzz generate malformed protocol inputs to uncover memory corruption or parsing vulnerabilities in network daemons.

```mermaid
graph TD
    A["NetworkInterface [README.md:44-44]"] --> B["ProtocolAnalyzer"]
    B --> C["ScapyPacketCrafting"]
    B --> D["BoofuzzFuzzingEngine"]
    B --> E["MitmproxyInterceptor"]
    C --> F["CustomProtocolFrames"]
    D --> G["StatefulMutations"]
    E --> H["HTTP_HTTPS_Streams"]

    subgraph "Web and Protocols Taxonomy"
    A
    B
    end
```
*Sources: [README.md:44-44]()*

---

## Symbolic Execution, Lifting, and Formal Analysis

These two adjacent catalog groupings deal with automated program reasoning, state space exploration, and translation of native instructions into clean intermediate representations.

### Symbolic Execution and Formal Analysis
Tools like `angr`, `Triton`, and `KLEE` replace concrete inputs with symbolic variables, allowing an analysis engine to systematically explore execution paths, solve path constraints via SMT solvers (e.g., Z3), and discover specific program states or vulnerabilities.

### Instruction Lifting and Semantics
Tools and libraries in this category parse native machine instructions (x86, ARM, MIPS) via engines like Capstone/Keystone and lift them into register transfer language (RTL) or intermediate representations (e.g., VEX, BAP, Ghidra P-code) for architecture-agnostic analysis and decompilation.

```mermaid
graph TD
    A["NativeBinaryCode [README.md:49-50]"] --> B["CapstoneDecomposition"]
    B --> C["InstructionLifter"]
    C --> D["IntermediateRepresentation_VEX_PCode"]
    D --> E["SymbolicExecutionEngine_Angr"]
    E --> F["SMT_Solver_Z3"]
    F --> G["PathConstraintsAndSolutions"]

    subgraph "Advanced Program Analysis Pipeline"
    A
    B
    C
    D
    E
    F
    end
```
*Sources: [README.md:49-50]()*

---

# Page: AI-Assisted Analysis and MCP Integrations

# AI-Assisted Analysis and MCP Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/section-art/ai-analysis.png](.github/section-art/ai-analysis.png)
- [README.md](README.md)

</details>



## Purpose and Scope

This page catalogs the repository's coverage of Model Context Protocol (MCP) servers and Large Language Model (LLM) agent integrations designed for reverse engineering. It details how modern tooling bridges natural language interfaces with native disassemblers, decompilers, debuggers, and inspection environments—including IDA Pro, Ghidra, Binary Ninja, radare2, WinDbg, and Chrome DevTools—along with their respective runtime prerequisites and structural dependencies [README.md:29](), [README.md:51]().

Sources: `README.md:29`, `README.md:51`

---

## Catalog Coverage of LLM Agents and MCP Servers

The catalog highlights tools that leverage LLMs and MCP specifications to query binary databases, navigate control flow graphs, inspect memory, and automate triage workflows. 

| Platform / Tool | Integration Mechanism | Core Capabilities | Prerequisites |
| --- | --- | --- | --- |
| **IDA Pro** | Python Plugin / MCP Bridge | Decompilation querying, cross-reference extraction, function renaming | IDA Pro SDK, Python 3.x, MCP client/server transport |
| **Ghidra** | PyGhidra / Headless Extension | Program analysis automation, BSim similarity matching, script execution | JDK 17, Ghidra API, Python bridge |
| **Binary Ninja** | Headless / Plugin API | Medium-Level Intermediate Language (MLIL) querying, type recovery | Binary Ninja Commercial/Personal, Python environment |
| **radare2** | `r2pipe` / MCP Server | Command-line execution, JSON output parsing, disassembly inspection | radare2 core, `r2pipe` python bindings |
| **WinDbg** | PyExt / Component Object Model (COM) | Kernel/user-mode memory inspection, thread state analysis, breakpoint automation | Windows SDK, WinDbg Preview / Debugging Tools for Windows |
| **Chrome DevTools** | Chrome DevTools Protocol (CDP) | JavaScript runtime inspection, network payload analysis, DOM manipulation | Chromium-based browser, Node.js control harness |

Sources: `README.md:11-30`, `README.md:51`

---

## Architecture: Natural Language Space to Code Entity Space (Agent Routing)

The following diagram bridges high-level natural language user queries to concrete code entities, routing agent instructions through MCP servers down to specific disassembler and debugger API modules.

```mermaid
graph TD
    UserQuery["UserNaturalLanguagePrompt"] --> AgentRouter["LLMAgentRouter"]
    
    subgraph "Natural Language Space"
        UserQuery
        AgentRouter
    end

    AgentRouter -->|JSON-RPC via MCP| MCPServer["ModelContextProtocolServer"]
    
    subgraph "Protocol Transport Layer"
        MCPServer
    end

    MCPServer -->|IDA API Call| IDAEngine["ida_funcs.get_func()"]
    MCPServer -->|Ghidra API Call| GhidraEngine["FlatProgramAPI.decompile()"]
    MCPServer -->|radare2 API Call| R2Engine["r2pipe.cmd('pdf')"]
    MCPServer -->|WinDbg COM Call| WinDbgEngine["IDebugDataSpaces::ReadVirtual()"]

    subgraph "Code Entity Space"
        IDAEngine
        GhidraEngine
        R2Engine
        WinDbgEngine
    end
```

Sources: `README.md:11-30`, `README.md:51`

---

## Prerequisites and Operational Requirements

Deploying AI-assisted reverse engineering integrations requires satisfying specific runtime dependencies and communication channels across diverse host environments:

* **Transport Protocols:** MCP implementations typically rely on Standard I/O (stdio) or Server-Sent Events (SSE) to transmit structured tool definitions and context between the host LLM client and the target analysis tool.
* **Environment Isolation:** Because tools like Ghidra and IDA Pro execute arbitrary native plugins or headless scripts (`PyGhidra`, IDAPython), isolated virtual environments (`venv`) or containerized wrappers are recommended to manage Python package versions and native bindings.
* **Asset Integrity:** LLM-driven workflows often depend on external weight files, embedding models, or parser modules that require pre-flight checksum validation [README.md:57-83]().

Sources: `README.md:11-30`, `README.md:57-83`

---

## Workflow: LLM Protocol Flow to Tool APIs

This diagram illustrates the step-by-step data flow from an agent execution step through the MCP protocol schema into specific tool-native analysis functions.

```mermaid
sequenceDiagram
    participant LLM as LLMClient
    participant MCP as ModelContextProtocolServer
    participant API as ToolNativeAPI
    participant Bin as BinaryDatabase

    LLM->>MCP: "AnalyzeFunctionCharacteristics()"
    Note over LLM,MCP: Natural Language Space Execution
    MCP->>API: invoke_disassembler_routine()
    Note over MCP,API: Protocol Mapping Layer
    API->>Bin: db_query_cfg_nodes()
    Note over API,Bin: Code Entity Space Execution
    Bin-->>API: return_raw_blocks()
    API-->>MCP: return_structured_json()
    MCP-->>LLM: return_agent_context()
```

Sources: `README.md:11-30`, `README.md:51`, `.github/section-art/ai-analysis.png:1-1`

---

# Page: Learning, Practice and Related Lists

# Learning, Practice and Related Lists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/section-art/practice.png](.github/section-art/practice.png)
- [.github/section-art/related-lists.png](.github/section-art/related-lists.png)
- [README.md](README.md)

</details>



The purpose and scope of this section is to catalog and examine the educational resources, foundational literature, hands-on practice ranges, CTF frameworks, and related awesome lists curated within the `README.md` catalog [README.md:33-53](). These entries form the baseline onboarding path for practitioners transitioning from basic programming to advanced binary analysis, reverse engineering, and formal vulnerability research.

---

## 1. Structured Learning and Architecture Training

The learning curriculum catalogued in `README.md` is organized around core competency domains: instruction set architectures, compiler internals, binary file formats, and operating system primitives [README.md:57-74](). Rather than presenting a flat list, the repository structures these resources to guide learners from basic instruction decoding to complex exploitation and malware triage.

```mermaid
graph TD
    Root["README.md Learning Section"] --> Arch["Architecture & Assembly"]
    Root --> Format["Formats & Internals"]
    Root --> Curricula["Structured Curricula"]
    
    Arch --> Azeria["Azeria Labs ARM Assembly"]
    Arch --> Godbolt["Compiler Explorer"]
    Arch --> Kevin["Reverse Engineering by Kevin Thomas"]
    
    Format --> CorkamiPics["Corkami Visual References"]
    Format --> CorkamiPocs["Corkami PoCs"]
    
    Curricula --> OST2["OpenSecurityTraining2"]
    Curricula --> PwnCollege["pwn.college"]
    Curricula --> Nightmare["Nightmare CTF"]
    Curricula --> RPISEC["RPISEC MBE"]
    
    style Root fill:none,stroke:#000,stroke-width:2px
    style Arch fill:none,stroke:#000,stroke-width:1px
    style Format fill:none,stroke:#000,stroke-width:1px
    style Curricula fill:none,stroke:#000,stroke-width:1px
```

*Diagram 1: Natural Language Space to Code Entity Space mapping for educational resources categorized in `README.md`.*

Sources: `[README.md:57-74]()`, `[.github/section-art/learning.png]()`

---

## 2. Definitive Literature and Textbooks

The books section (`README.md`, lines 75–83) highlights foundational monographs covering low-level hardware design, executable file format internals (ELF/PE), instrumentation, symbolic execution, and modern decompiler utilization [README.md:75-83]().

- **Hardware and Firmware:** *Hacking the Xbox* provides a historical and technical gateway into hardware trust roots and bus sniffing [README.md:79-79]().
- **Binary Analysis and Instrumentation:** *Practical Binary Analysis* bridges static analysis concepts with concrete parser implementations and dynamic instrumentation code [README.md:80-80]().
- **Malware Triage:** *Practical Malware Analysis* outlines structural analysis workflows for Windows binaries, despite its vintage [README.md:81-81]().
- **Advanced Decompilation:** *The Ghidra Book* (2nd Edition) details modern toolchain scripting, BSim architecture search, and `PyGhidra` integration [README.md:82-82]().

Sources: `[README.md:75-83]()`

---

## 3. Practice Ranges, CTFs, and Interactive Environments

Practical skill acquisition relies on interactive environments, vulnerable sample binaries, and capture-the-flag (CTF) platforms. The repository references ranges that allow practitioners to test disassembly theories against real software constructs [README.md:52-52]().

```mermaid
graph TD
    PracticeCore["Practice & Communities"] --> Hextree["Hextree Mobile/HW Labs"]
    PracticeCore --> Hasherezade["Malware Analysis Training"]
    PracticeCore --> Unicorn["Malware Unicorn RE101"]
    PracticeCore --> PwnCollegeInstance["pwn.college Dojo"]
    
    Hextree --> CommercialMarker["Commercial Offering"]
    Hasherezade --> WinInternals["Windows Internals Focus"]
    Unicorn --> x86Basics["x86 Assembly & Triage"]
    PwnCollegeInstance --> BrowserLinux["Browser-Accessible Linux Environment"]
    
    style PracticeCore fill:none,stroke:#000,stroke-width:2px
    style Hextree fill:none,stroke:#000,stroke-width:1px
    style Hasherezade fill:none,stroke:#000,stroke-width:1px
```

*Diagram 2: Practice and Community platform classification mapped from `README.md`.*

Sources: `[README.md:65-70]`, `[.github/section-art/practice.png]()`

---

## 4. Related Lists and Ecosystem Cross-References

The catalog maintains awareness of adjacent curation efforts within the open-source community. By cross-referencing specialized lists, `awesome-reverse-engineering` delegates granular sub-domain maintenance (such as exploit development toolkits, specific microarchitecture emulators, or niche cryptographic analysis suites) to dedicated repositories while retaining a unified top-level entry point [README.md:53-53]().

Visual assets associated with this section are governed by repository asset rules, located in `.github/section-art/related-lists.png` and rendered alongside the markdown structure to provide immediate visual context for community visitors.

Sources: `[README.md:53-53]()`, `[.github/section-art/related-lists.png]()`

---

# Page: Resource Intake Verification Suite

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

# Page: verify.py Runner Architecture

# verify.py Runner Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/README.md](examples/resource-intake/README.md)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)

</details>



The purpose of `verify.py` (`[examples/resource-intake/verify.py:1-24]()`) is to orchestrate an automated, self-contained execution pipeline that validates ten bounded reverse engineering and tool fixtures. The runner enforces exact dependency version pins, performs runtime discovery, downloads and cryptographically validates external assets (such as Vineflower JARs and Hermes compilers), executes tool-specific verification functions within a temporary working directory, and aggregates outputs into a structured results manifest.

As a parent wiki page, this document provides a high-level overview of the `verify.py` execution architecture. For exhaustive, tool-by-tool walkthroughs of each fixture, see [Per-Tool Verification Cases](#3.1.1). For details on the synthetic memory probe implementation, page tables, and LeechCore requirements, see [MemProcFS Memory Probe](#3.1.2).

---

## Execution Pipeline Overview

The execution flow of `verify.py` follows a linear pipeline managed from command-line invocation to final manifest generation. The runner validates environmental prerequisites before executing individual verification routines.

```mermaid
graph TD
  CLI["ArgumentParser CLI Arguments"] --> DepCheck["Package Version Assertions"]
  DepCheck --> AssetDisc["Runtime & Asset Discovery"]
  AssetDisc --> TempDir["Temporary Workdir Creation"]
  TempDir --> ToolExec["Per-Tool Verification Functions"]
  ToolExec --> Agg["Result Aggregation & results.json"]
```

Sources: `[examples/resource-intake/verify.py:1-36]()`, `[examples/resource-intake/README.md:1-15]()`

---

## Pipeline Stages and Runner Architecture

### 1. CLI Arguments and Configuration
The runner accepts CLI arguments via standard library argument parsing, notably supporting custom output directories and pre-downloaded external asset paths (`--output`, `--vineflower-jar`) [[examples/resource-intake/verify.py:1-24]()]. Constants define expected SHA-256 digests for external dependencies, golden byte streams for binary schemas, and expected branch evaluation oracles for Java and bytecode fixtures [[examples/resource-intake/verify.py:25-64]()].

### 2. Dependency Pin Checks and Runtime Discovery
Before executing individual fixtures, the runner checks installed Python package versions against strict version constraints (e.g., Construct, Scapy, YARA-X, Malduck, boofuzz) using `importlib.metadata` [[examples/resource-intake/verify.py:2-6]()]. It also discovers external runtimes such as Node.js and Java JDK 17, ensuring execution capability for JavaScript and bytecode verification targets [[examples/resource-intake/README.md:5-22]()].

### 3. External Asset Retrieval
For assets not distributed via Python wheels (such as Vineflower 1.12.0 and Hermes compiler npm tarballs), the runner downloads payloads via `urllib.request.urlopen` and calculates their SHA-256 hashes [[examples/resource-intake/verify.py:84-104]()]. If a digest mismatch occurs against pinned hashes (e.g., `JAR_SHA256` or `HERMESC` entries), execution aborts immediately [[examples/resource-intake/verify.py:26-35](), [examples/resource-intake/verify.py:92]()].

### 4. Per-Tool Verification Dispatch
The runner executes discrete verification functions for each fixture domain. Because certain tools depend on platform-specific libraries (such as Linux `libusb-1.0` for MemProcFS or x86-64 CPU architectures for Keystone), the runner conditionally skips or executes specific checks based on `platform.system()` and package availability [[examples/resource-intake/README.md:16-21]()].

```mermaid
graph TD
  VerifyRunner["verify.py Pipeline"] --> Construct["verify_construct()"]
  VerifyRunner --> Scapy["verify_scapy()"]
  VerifyRunner --> YARA["verify_yara()"]
  VerifyRunner --> Vineflower["verify_vineflower()"]
  VerifyRunner --> Malduck["verify_malduck()"]
  VerifyRunner --> Hermes["verify_hermes_dec()"]
  VerifyRunner --> MemProc["verify_memprocfs()"]
  VerifyRunner --> Boofuzz["verify_boofuzz()"]
  VerifyRunner --> Keystone["verify_keystone()"]
  VerifyRunner --> Esptool["verify_esptool()"]
  
  Construct -.-> Child1["Detailed Fixtures: [3.1.1]"]
  MemProc -.-> Child2["Memory Probe & DTB: [3.1.2]"]
```

Sources: `[examples/resource-intake/verify.py:106-136]()`, `[examples/resource-intake/README.md:33-45]()`

### 5. Temporary Workdir and Result Aggregation
All test compilation, extraction, parsing, and bytecode assembly occur inside a managed temporary work directory (`tempfile` / `mktemp`) [[examples/resource-intake/README.md:8-14]()]. Successful assertions write status artifacts and a consolidated `results.json` manifest to the selected output directory, retaining generated debug artifacts for downstream inspection [[examples/resource-intake/README.md:14]()].

Sources: `[examples/resource-intake/verify.py:1-24]()`, `[examples/resource-intake/README.md:1-15]()`

---

## Child Page References

- **Per-Tool Verification Cases ([Per-Tool Verification Cases](#3.1.1))**: Detailed breakdown of the verification logic, input schemas, expected outputs, and known constraints for Construct, Scapy, YARA-X, Vineflower, Malduck, hermes-dec, boofuzz, Keystone/Capstone, and esptool.
- **MemProcFS Memory Probe ([MemProcFS Memory Probe](#3.1.2))**: Walkthrough of `memprocfs_probe.py`, synthetic raw image generation, PML4/PDPT/PD/PT page table construction, DTB handling, virtual-to-physical address translation, and LeechCore native requirements.

---

# Page: Per-Tool Verification Cases

# Per-Tool Verification Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resource-examples.yml](.github/workflows/resource-examples.yml)
- [.gitignore](.gitignore)
- [examples/resource-intake/BranchDemo.java](examples/resource-intake/BranchDemo.java)
- [examples/resource-intake/Probe.java](examples/resource-intake/Probe.java)
- [examples/resource-intake/hbc_fixture.js](examples/resource-intake/hbc_fixture.js)
- [examples/resource-intake/malduck_modules/duckcfg/__init__.py](examples/resource-intake/malduck_modules/duckcfg/__init__.py)
- [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar](examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar)
- [examples/resource-intake/verified.json](examples/resource-intake/verified.json)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)
- [lychee.toml](lychee.toml)

</details>



## Purpose and Scope

This page provides a detailed technical walkthrough of the ten bounded verification fixtures implemented in `examples/resource-intake/verify.py` [examples/resource-intake/verify.py:1-136]() and supported by auxiliary test assets. Each verification case executes an isolated, deterministic check against a pinned library version to assert correct parsing, generation, emulation, disassembly, or manipulation capabilities without relying on external network access or live target infrastructure. The verification manifest is recorded in `examples/resource-intake/verified.json` [examples/resource-intake/verified.json:1-185]().

---

## Tool-by-Tool Architecture and Verification Walkthrough

```mermaid
graph TD
    subgraph "Verification Runner Space"
    CLI["verify.py CLI Entrypoint"] --> Runner["verify.py:run()"]
    end

    subgraph "Fixture Execution Space"
    Runner --> Construct["Construct Binary Structs"]
    Runner --> Scapy["Scapy Packet Processing"]
    Runner --> YaraX["YARA-X Rule Matching"]
    Runner --> Vineflower["Vineflower Decompilation"]
    Runner --> Malduck["Malduck Extractor"]
    Runner --> HermesDec["hermes-dec & hermesc"]
    Runner --> Boofuzz["boofuzz TRC1 Protocol"]
    Runner --> MemProcFS["MemProcFS Synthetic Probe"]
    Runner --> Keystone["Keystone/Capstone Assembler"]
    Runner --> EspTool["esptool Image Header Check"]
    end

    subgraph "Code Entity Space"
    Construct -.-> GoldenBytes["verify.py:GOLDEN"]
    Vineflower -.-> BranchDemo["BranchDemo.java"]
    Malduck -.-> DuckExtractor["malduck_modules/duckcfg/__init__.py"]
    HermesDec -.-> HBCFixture["hbc_fixture.js"]
    MemProcFS -.-> MemProbe["memprocfs_probe.py"]
    end
```
*Sources: [examples/resource-intake/verify.py:1-64](), [examples/resource-intake/verified.json:9-70](), [examples/resource-intake/BranchDemo.java:1-16]()*

---

### 1. Construct (`Construct`)
* **Version**: `2.10.70` [examples/resource-intake/verified.json:12]()
* **Scope**: Golden bytes parsing/building, magic validation, truncation handling, and trailing-data rejection [examples/resource-intake/verified.json:14]().
* **Implementation**: The Construct fixture defines a declarative binary structure matching the golden byte sequence `534d4b310500017472616365` (`SMK1` magic header followed by version and string payload) [examples/resource-intake/verify.py:28](). It asserts that building the model reproduces the exact byte sequence, and parsing invalid buffers raises explicit container or parsing exceptions when magic bytes are mismatched or trailing data is present.

*Sources: [examples/resource-intake/verify.py:28](), [examples/resource-intake/verified.json:10-15]()

---

### 2. Scapy (`Scapy`)
* **Version**: `2.8.0` [examples/resource-intake/verified.json:18]()
* **Scope**: Offline packet/PCAP round-trip construction and independent IP/UDP checksum calculation without network transmission [examples/resource-intake/verified.json:20]().
* **Implementation**: Uses Scapy packet layers (`IP`, `UDP`) to build synthetic datagrams, serializes them to raw byte strings, parses them back, and verifies independent checksum utilities like RFC 1071-style algorithms implemented in `verify.py` (`checksum()`) [examples/resource-intake/verify.py:69-76]().

*Sources: [examples/resource-intake/verify.py:69-76](), [examples/resource-intake/verified.json:16-21]()

---

### 3. YARA-X (`YARA-X`)
* **Version**: `1.21.0` [examples/resource-intake/verified.json:24]()
* **Scope**: Python API positive/negative rule matching and strict-regex compilation error enforcement [examples/resource-intake/verified.json:26]().
* **Implementation**: Compiles YARA-X rules via its Python bindings against synthetic byte arrays. It verifies that matching rules successfully identify target signatures, non-matching byte streams yield empty results, and malformed regular expressions correctly throw compilation exceptions (`CompileError`).

*Sources: [examples/resource-intake/verified.json:22-27]()

---

### 4. Vineflower (`Vineflower`)
* **Version**: `1.12.0` [examples/resource-intake/verified.json:30]()
* **Scope**: Java 17 record and switch expression decompilation, bytecode rebuild, main output, and five branch vectors [examples/resource-intake/verified.json:32]().
* **Implementation**: Compiles `BranchDemo.java` [examples/resource-intake/BranchDemo.java:1-16]() and `Probe.java` [examples/resource-intake/Probe.java:1-7]() using `javac 17`, executes Vineflower JAR to decompile the classes, and validates branch evaluation outcomes against expected outputs (`-1:-1`, `0:11`, `1:22`, `2:22`, `9:-1`) [examples/resource-intake/verify.py:29]().

```mermaid
graph LR
    JavaSrc["BranchDemo.java & Probe.java"] --> Javac["javac 17"]
    Javac --> ClassFiles["Compiled .class Bytecode"]
    ClassFiles --> Vineflower["Vineflower JAR (1.12.0)"]
    Vineflower --> Decompiled["Decompiled Java Source"]
    Decompiled --> Exec["Execution Verification"]
    Exec --> Expected["Expected Branch Vectors"]
```
*Sources: [examples/resource-intake/verify.py:29](), [examples/resource-intake/verified.json:28-34](), [examples/resource-intake/BranchDemo.java:1-16](), [examples/resource-intake/Probe.java:1-7]*

---

### 5. Malduck (`Malduck`)
* **Version**: `4.4.1` [examples/resource-intake/verified.json:36]()
* **Scope**: Self-authored YARA-triggered extractor (`duckcfg`) and RC4 configuration decryption; validation against wrong keys and missing markers [examples/resource-intake/verified.json:38]().
* **Implementation**: Utilizes a custom Malduck extractor class `DuckCfg` defined in `malduck_modules/duckcfg/__init__.py` [examples/resource-intake/malduck_modules/duckcfg/__init__.py:5-25]() paired with `duckcfg.yar` [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7](). The extractor reads an 8-byte RC4 key, decrypts a size-prefixed configuration payload, and parses command-and-control URLs, campaign identifiers, and sleep timers.

*Sources: [examples/resource-intake/malduck_modules/duckcfg/__init__.py:1-25](), [examples/resource-intake/malduck_modules/duckcfg/duckcfg.yar:1-7](), [examples/resource-intake/verified.json:35-39]()

---

### 6. hermes-dec (`hermes-dec`)
* **Version**: `0.1.8` [examples/resource-intake/verified.json:42]()
* **Scope**: Hermes Bytecode (HBC) versions 98 and 99 compilation at `-g0`/`-g1` optimization levels, header validation, disassembly, pseudo-code landmark verification, and debug-info parsing error handling [examples/resource-intake/verified.json:44]().
* **Implementation**: `verify_hermes_dec(work)` [examples/resource-intake/verify.py:106-136]() fetches pinned Hermes compiler packages (`hermesc`), compiles `hbc_fixture.js` [examples/resource-intake/examples/resource-intake/hbc_fixture.js:1-11](), and runs `hbc-file-parser`, `hbc-disassembler`, and `hbc-decompiler`. It asserts that `-g1` debug info parsing triggers expected type errors while disassembly retains structural landmarks like `Function #1 "classify"`.

```mermaid
graph TD
    JS["hbc_fixture.js"] --> Hermesc["hermesc Compiler (v98/v99)"]
    Hermesc --> HBC["HBC Binary (-g0 / -g1)"]
    HBC --> Parser["hbc-file-parser"]
    HBC --> Disasm["hbc-disassembler (.hasm)"]
    HBC --> Decomp["hbc-decompiler (.js)"]
    Parser --> AssertVersion["Verify Bytecode Version"]
    Disasm --> AssertLandmarks["Verify Function Landmarks"]
    Decomp --> NodeExec["Node.js Execution & Output Check"]
```
*Sources: [examples/resource-intake/verify.py:106-136](), [examples/resource-intake/hbc_fixture.js:1-10](), [examples/resource-intake/verified.json:40-45]()

---

### 7. boofuzz (`boofuzz`)
* **Version**: `0.4.2` [examples/resource-intake/verified.json:48]()
* **Scope**: Localhouse TRC1 protocol verification, default frame generation, 575 payload mutations with correct length/CRC checks, and session termination handling [examples/resource-intake/verified.json:50]().
* **Implementation**: Stands up a local loopback server session to test mutation generation for the TRC1 protocol. Asserts that 575 mutations maintain structural integrity, correct checksums, and that unread replies or stopped targets complete gracefully without runner crashes.

*Sources: [examples/resource-intake/verified.json:46-51]()

---

### 8. MemProcFS (`MemProcFS`)
* **Version**: `5.19.0` [examples/resource-intake/verified.json:54]()
* **Scope**: Synthetic raw memory image physical read, user-supplied DTB fallback process lookup, virtual memory read, `virt2phys` translation, and `/memory.pmem` extraction without Windows OS analysis [examples/resource-intake/verified.json:56]().
* **Implementation**: Executed via `memprocfs_probe.py`, constructing synthetic raw memory images containing PML4/PDPT/PD/PT paging structures to test page-table walks and virtual-to-physical address translation (`virt2phys`).

*Sources: [examples/resource-intake/verify.py:44-46](), [examples/resource-intake/verified.json:52-57]()

---

### 9. Keystone / Capstone (`Keystone`)
* **Versions**: Keystone `0.9.2`, Capstone `5.0.9` [examples/resource-intake/verified.json:60]()
* **Scope**: x86-64 and ARM64 instruction assembly and disassembly, hand-encoded byte validation, base-relative branches vs literal RIP displacement, and error code verification for unencodable immediates [examples/resource-intake/verified.json:62]().
* **Implementation**: Assembles strings like `push rbp; mov rbp, rsp` [examples/resource-intake/verify.py:50]() and ARM64 branch instructions using Keystone [examples/resource-intake/verify.py:52-55](), cross-validating the generated byte sequences against manually derived opcodes from architecture reference manuals.

*Sources: [examples/resource-intake/verify.py:47-55](), [examples/resource-intake/verified.json:58-63]()

---

### 10. esptool (`esptool`)
* **Version**: `5.6.0` [examples/resource-intake/verified.json:66]()
* **Scope**: Offline image information extraction on synthetic ESP32 memory images (headers, segments, checksums, and SHA-256 digests), chip ID auto-detection, and corruption handling [examples/resource-intake/verified.json:68]().
* **Implementation**: Constructs synthetic ESP32 bootloader/app binary images with header magic, segment descriptors, and checksum bytes. Asserts that checksum or hash mismatches, truncated segments, and chip overrides behave according to expected CLI exit codes and validation output.

*Sources: [examples/resource-intake/verify.py:56-63](), [examples/resource-intake/verified.json:64-69]()

---

Sources: [examples/resource-intake/verify.py:1-136](), [examples/resource-intake/verified.json:1-185](), [.github/workflows/resource-examples.yml:1-57]()

---

# Page: MemProcFS Memory Probe

# MemProcFS Memory Probe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/memprocfs_probe.py](examples/resource-intake/memprocfs_probe.py)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)
- [tests/test_resource_prerequisites.py](tests/test_resource_prerequisites.py)

</details>



This page details the implementation of the MemProcFS memory verification probe within the resource intake suite. It covers synthetic raw memory image generation, x86_64 page-table construction (PML4, PDPT, PD, PT), Directory Table Base (DTB) handling, virtual-to-physical address translation (`virt2phys`), and the native LeechCore and `libusb` runtime dependencies required for operation.

Sources: `examples/resource-intake/memprocfs_probe.py`, `examples/resource-intake/verify.py`, `tests/test_resource_prerequisites.py`

---

## Synthetic Raw Image and Page-Table Construction

The MemProcFS probe validates memory analysis capabilities by constructing a synthetic raw physical memory image coupled with a minimal, valid x86_64 paging hierarchy. Rather than depending on a full OS hibernation file or physical memory dump, the verification harness builds custom physical layouts in memory or temporary files.

The paging structures and target virtual addresses are defined via constants in the verification harness:

- `PML4`, `PDPT`, `PD`, `PT`: Physical offsets for page map level 4, page directory pointer, page directory, and page table structures [examples/resource-intake/verify.py:45-45]().
- `PAGE`: Physical base offset for mapped page data [examples/resource-intake/verify.py:45-45]().
- `FIXTURE_VA`: The target virtual address resolved during probing [examples/resource-intake/verify.py:46-46]().

```
Title: "Synthetic Page-Table Hierarchy Mapping"

graph TD
    subgraph "Natural Language Space"
        DTB["Directory Table Base"]
        PML4_DESC["Page Map Level 4"]
        PDPT_DESC["Page Directory Pointer Table"]
        PD_DESC["Page Directory"]
        PT_DESC["Page Table"]
        PHYS_PAGE["Physical Target Page"]
    end

    subgraph "Code Entity Space"
        DTB_CONST["dtb (sys.argv[2])"] --> PML4_NODE["PML4 (0x10000)"]
        PML4_NODE --> PDPT_NODE["PDPT (0x11000)"]
        PDPT_NODE --> PD_NODE["PD (0x12000)"]
        PD_NODE --> PT_NODE["PT (0x13000)"]
        PT_NODE --> PAGE_NODE["PAGE (0x345000)"]
    end

    DTB --> DTB_CONST
    PML4_DESC --> PML4_NODE
    PDPT_DESC --> PDPT_NODE
    PD_DESC --> PD_NODE
    PT_DESC --> PT_NODE
    PHYS_PAGE --> PAGE_NODE
```

Sources: `examples/resource-intake/verify.py`, `examples/resource-intake/memprocfs_probe.py`

---

## DTB Handling and Virtual-to-Physical Translation (`virt2phys`)

Once the synthetic raw memory image and its associated page tables are written, `memprocfs_probe.py` initializes the MemProcFS Virtual Machine Manager (`memprocfs.Vmm`) instance [examples/resource-intake/memprocfs_probe.py:8-8]().

### Key Initialization Parameters
- `-device image`: Points to the raw physical memory image file.
- `-dtb hex(dtb)`: Specifies the physical address of the Directory Table Base, instructing the VMM where to root address translation.
- `-disable-python` and `-disable-symbolserver`: Bypasses external network calls and secondary interpreter bindings during verification.

### Code Entity Integration (`memprocfs_probe.py`)
The script extracts process lists, reads physical memory directly, accesses virtual addresses via process contexts, and executes hardware-emulated virtual-to-physical translation:

```python
image, dtb, va = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0)
vmm = memprocfs.Vmm(["-device", image, "-dtb", hex(dtb), "-disable-python", "-disable-symbolserver"])
process = vmm.process_list()[0]
```
[examples/resource-intake/memprocfs_probe.py:7-9]()

The probe evaluates several memory introspection primitives:
- `vmm.memory.read(0x1000, 16)`: Reads raw physical memory bytes [examples/resource-intake/memprocfs_probe.py:11-11]().
- `process.memory.read(va, 16)`: Reads virtual memory through the process page tables [examples/resource-intake/memprocfs_probe.py:13-13]().
- `process.memory.virt2phys(va)`: Translates the virtual address `va` to its physical counterpart using the constructed paging structures [examples/resource-intake/memprocfs_probe.py:14-14]().
- `vmm.vfs.read("/memory.pmem", 16, 0x1000)`: Accesses physical memory via the Virtual File System interface [examples/resource-intake/memprocfs_probe.py:15-15]().

Sources: `examples/resource-intake/memprocfs_probe.py`

---

## LeechCore and `libusb` Native Requirements

MemProcFS relies heavily on LeechCore and underlying native libraries for hardware and file-backed memory acquisition. The test suite enforces platform restrictions, ensuring MemProcFS probes execute strictly on supported architectures (primarily Linux x86-64).

```
Title: "Native Dependency Resolution Pipeline"

graph TD
    subgraph "Natural Language Space"
        PackageCheck["Python Package Pin Check"]
        DynamicLib["Shared Library Search (ctypes.util)"]
        EnvPathConfig["LD_LIBRARY_PATH Configuration"]
        VMMInit["memprocfs.Vmm Initialization"]
    end

    subgraph "Code Entity Space"
        REQ_PINS["MEMPROCFS_PACKAGES"] --> VERIFY_MEM["verify_memprocfs()"]
        VERIFY_MEM --> FIND_LIB["ctypes.util.find_library('usb-1.0')"]
        FIND_LIB --> ENV_CONF["memprocfs_env()"]
        ENV_CONF --> EXEC_PROBE["memprocfs_probe.py"]
    end

    PackageCheck --> REQ_PINS
    DynamicLib --> FIND_LIB
    EnvPathConfig --> ENV_CONF
    VMMInit --> EXEC_PROBE
```

### Dependency Validation Rules
- **Python Packages**: Pinned via `MEMPROCFS_PACKAGES` (`memprocfs == 5.19.0`, `leechcorepyc == 2.23.3`) [examples/resource-intake/verify.py:44-44]().
- **Native Library (`libusb`)**: Checked dynamically using `ctypes.util.find_library("usb-1.0")`. If missing, the verifier aborts with an actionable error message [tests/test_resource_prerequisites.py:112-114]().
- **Environment Isolation**: `memprocfs_env()` manages library paths, appending wheel directories to `LD_LIBRARY_PATH` without overwriting existing entries [tests/test_resource_prerequisites.py:94-100]().

Sources: `examples/resource-intake/verify.py`, `tests/test_resource_prerequisites.py`

---

# Page: Environment and Dependency Pinning

# Environment and Dependency Pinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/memprocfs_probe.py](examples/resource-intake/memprocfs_probe.py)
- [examples/resource-intake/requirements.txt](examples/resource-intake/requirements.txt)
- [tests/test_resource_prerequisites.py](tests/test_resource_prerequisites.py)

</details>



## Purpose and Scope
This page details the environment and dependency pinning mechanisms used by the Resource Intake Verification Suite (`examples/resource-intake/`) [tests/test_resource_prerequisites.py:17](). To ensure reproducible, bounded verification across multiple host operating systems, the suite relies on strict version pinning in `requirements.txt` [examples/resource-intake/requirements.txt:1-11](), platform-specific conditional markers [examples/resource-intake/requirements.txt:7-10](), a host capability matrix (`HOST_MATRIX`) [tests/test_resource_prerequisites.py:25-31](), and cryptographic digest checks for external binaries such as the Vineflower decompiler JAR and `hermesc` [tests/test_resource_prerequisites.py:1-131]().

---

## 1. Dependency Manifest and Platform Markers

The core Python package requirements are declared with exact version specifiers in `examples/resource-intake/requirements.txt` [examples/resource-intake/requirements.txt:1-11](). Certain heavyweight or native dependencies (such as `memprocfs`, `leechcorepyc`, `keystone-engine`, and `capstone`) are restricted to Linux `x86_64` environments via Python environment markers [examples/resource-intake/requirements.txt:7-10]().

| Package Name | Pinned Version | Platform Marker | Role in Verification |
| :--- | :--- | :--- | :--- |
| `construct` | `2.10.70` | None (Always required) | Declarative binary parsing |
| `scapy` | `2.8.0` | None (Always required) | Packet manipulation and network protocols |
| `yara-x` | `1.21.0` | None (Always required) | Pattern matching and scanning |
| `hermes-dec` | `0.1.8` | None (Always required) | Hermes bytecode disassembly/decoding |
| `malduck` | `4.4.1` | None (Always required) | Malware analysis helper utilities |
| `boofuzz` | `0.4.2` | None (Always required) | Network protocol fuzzing framework |
| `memprocfs` | `5.19.0` | `sys_platform == "linux" and platform_machine == "x86_64"` | Physical memory analysis API |
| `leechcorepyc` | `2.23.3` | `sys_platform == "linux" and platform_machine == "x86_64"` | Low-level memory acquisition driver wrapper |
| `keystone-engine` | `0.9.2` | `sys_platform == "linux" and platform_machine == "x86_64"` | Multi-architecture assembler |
| `capstone` | `5.0.9` | `sys_platform == "linux" and platform_machine == "x86_64"` | Multi-architecture disassembly framework |
| `esptool` | `5.6.0` | None (Always required) | Espressif firmware flasher and utility |

The test suite parses these requirements dynamically using `requirements()` and evaluates markers via `marker_selects()` without requiring third-party parser packages [tests/test_resource_prerequisites.py:35-55]().

```mermaid
graph TD
    A["requirements.txt"] --> B["requirements() Generator"]
    B --> C{"Has Marker?"}
    C -->|No| D["Always Required Package"]
    C -->|Yes| E["marker_selects() Evaluation"]
    E -->|Matches Host| F["Included in Host Requirement Set"]
    E -->|Does Not Match| G["Skipped for Current Host"]

    sub5["Sources: tests/test_resource_prerequisites.py"]
    style sub5 fill:none,stroke:none
```
Sources: `examples/resource-intake/requirements.txt` [examples/resource-intake/requirements.txt:1-11](), `tests/test_resource_prerequisites.py` [tests/test_resource_prerequisites.py:35-55]()

---

## 2. Host Matrix and Capability Mapping

To validate that verification runs correctly or gracefully skips native probes depending on the execution context, the test suite defines `HOST_MATRIX` [tests/test_resource_prerequisites.py:25-31](). This data structure explicitly maps `(sys_platform, platform_machine)` tuples to the extra native packages expected on that host.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Linux x86_64 Host"]
        N2["macOS ARM64 Host"]
        N3["Windows AMD64 Host"]
    end

    subgraph "Code Entity Space"
        HM["HOST_MATRIX[('linux', 'x86_64')]"] --> P1["memprocfs"]
        HM --> P2["leechcorepyc"]
        HM --> P3["keystone-engine"]
        HM --> P4["capstone"]
        
        HM2["HOST_MATRIX[('darwin', 'arm64')]"] --> E2["Empty Set (No Native Extra)"]
        HM3["HOST_MATRIX[('win32', 'AMD64')]"] --> E3["Empty Set (No Native Extra)"]
    end

    N1 -.-> HM
    N2 -.-> HM2
    N3 -.-> HM3

    sub6["Sources: tests/test_resource_prerequisites.py"]
    style sub6 fill:none,stroke:none
```
Sources: `tests/test_resource_prerequisites.py` [tests/test_resource_prerequisites.py:25-31]()

The prerequisite verification test verifies that the calculated dependencies for each target host strictly match the union of always-required packages and the host-specific extra set [tests/test_resource_prerequisites.py:86-93]().

Sources: `tests/test_resource_prerequisites.py` [tests/test_resource_prerequisites.py:25-31](), [tests/test_resource_prerequisites.py:86-93]()

---

## 3. External Asset Downloads and SHA-256 Digest Verification

In addition to Python packages, certain tools require external runtime assets—specifically the Vineflower Java decompiler JAR and the `hermesc` compiler binary. To guarantee supply-chain integrity and reproducible analysis, these downloads are governed by strict verification pipelines:

1. **URL Resolution**: Assets are fetched from pinned upstream release URIs.
2. **Temporary Staging**: Files are downloaded into isolated temporary work directories.
3. **Cryptographic Check**: A SHA-256 checksum is computed over the downloaded payload and compared against an immutable expected digest.
4. **Failure Handling**: Mismatched digests or network failures abort the execution immediately with an actionable diagnostic message, bypassing raw Python tracebacks.

Sources: `tests/test_resource_prerequisites.py` [tests/test_resource_prerequisites.py:58-131]()

---

## 4. Prerequisite Checking and Diagnostic Gate

Before any verification pipeline executes, `verify.py` acts as a gatekeeper, ensuring that the Python environment satisfies all version constraints and required runtimes (such as JDK 17 for Vineflower).

```mermaid
graph TD
    A["CLI Execution: verify.py"] --> B["Check Python Package Versions"]
    B --> C{"Match requirements.txt?"}
    C -->|No| D["Raise SystemExit: Missing or Wrong Version"]
    C -->|Yes| E["Check Runtime Prerequisites (e.g. JDK 17)"]
    E --> F{"Valid Java Version Found?"}
    F -->|No| G["Raise SystemExit: Requires JDK 17"]
    F -->|Yes| H["Proceed to Resource Verification Suite"]

    sub7["Sources: tests/test_resource_prerequisites.py"]
    style sub7 fill:none,stroke:none
```
Sources: `tests/test_resource_prerequisites.py` [tests/test_resource_prerequisites.py:58-131]()

---

# Page: PyLingual Sub-Runner

# PyLingual Sub-Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/pylingual/fixture.py](examples/resource-intake/pylingual/fixture.py)
- [examples/resource-intake/pylingual/pinned_config.yaml](examples/resource-intake/pylingual/pinned_config.yaml)
- [examples/resource-intake/pylingual/run.py](examples/resource-intake/pylingual/run.py)
- [examples/resource-intake/pylingual/verified.json](examples/resource-intake/pylingual/verified.json)

</details>



## Purpose and Scope
This page details the implementation and data flow of the PyLingual sub-runner located in `examples/resource-intake/pylingual/`. The sub-runner evaluates the PyLingual neural Python decompiler across multiple CPython versions (`3.11`, `3.12`, `3.13`), ensuring that compiled bytecode fixtures are correctly decompiled and that their runtime semantics match the original source code via a dynamic behavioral oracle.

Sources: [examples/resource-intake/pylingual/run.py:1-10]()

---

## PyLingual Runner Pipeline (`run.py`)

The evaluation pipeline is orchestrated by `examples/resource-intake/pylingual/run.py`. It automates CPython compilation, PyLingual execution via isolated environments, and behavioral verification using an injected Python oracle script.

### Key Functions and Control Flow

* `main()`: Entry point defined at `[examples/resource-intake/pylingual/run.py:85-139]()`. Parses CLI arguments (`--pylingual`, `--output`), sets up a temporary working directory via `tempfile.mkdtemp()`, captures baseline expectations from the `3.12` reference execution, and iterates over `VERSIONS` (`3.11`, `3.12`, `3.13`).
* `python(version, *args)`: Helper at `[examples/resource-intake/pylingual/run.py:45-47]()` that executes target CPython binaries using `uv run --python`.
* `observe(version, path)`: Helper at `[examples/resource-intake/pylingual/run.py:50-53]()` that executes the `ORACLE` string against a target source or decompiled file, returning a JSON dictionary containing extracted `behavior` and `syntax_errors`.
* `pylingual_environment(executable)`: Function at `[examples/resource-intake/pylingual/run.py:60-72]()` that inspects the git checkout and uses `importlib.metadata` to record versions of `torch`, `transformers`, and `xdis`.
* `tokenizer_revisions()`: Function at `[examples/resource-intake/pylingual/run.py:75-82()` that scans `pinned_config.yaml` and reads resolved Hugging Face cache reference files.

### Diagram: PyLingual Evaluation Data Flow

```mermaid
graph TD
    A["CLIArguments"] --> B["main()"]
    B --> C["observe() [run.py:50]"]
    C --> D["COMPILE [run.py:41]"]
    D --> E["Generated .pyc Bytecode"]
    E --> F["PyLingualDecompiler [args.pylingual]"]
    F --> G["Decompiled Output .py"]
    G --> H["ORACLE [run.py:17]"]
    H --> I["Behavior Manifest"]
    I --> J["verified.json"]

    sub-graph Natural_Language_Space
        A
        I
        J
    end

    sub-graph Code_Entity_Space
        B
        C
        D
        E
        F
        G
        H
    end
```

Sources: [examples/resource-intake/pylingual/run.py:1-139]()

---

## Fixture and Dynamic Oracle Design (`fixture.py`)

The verification target is defined in `examples/resource-intake/pylingual/fixture.py`, containing distinct functional patterns: branching (`classify`), loops (`checksum`), exception handling (`parse_port`), list comprehensions (`squares`), and f-strings (`label`).

### Behavioral Oracle

To evaluate functions independently—preventing a syntax error in one function from masking others—`run.py` embeds an `ORACLE` script [examples/resource-intake/pylingual/run.py:17-40]() that splits the source file by function definitions (`def `), compiles each chunk individually, executes predefined input arguments, and serializes the result dictionary to JSON.

| Function Name | Input Vectors | Evaluated Behavior |
| :--- | :--- | :--- |
| `classify` | `(-3, 0, 4, 7)` | Returns classification strings (`negative`, `zero`, `even`, `odd`) [examples/resource-intake/pylingual/fixture.py:4-9]() |
| `checksum` | `(b"trace", bytes([0, 1, 0, 2]), b"")` | Computes rolling arithmetic checksum [examples/resource-intake/pylingual/fixture.py:12-18]() |
| `parse_port` | `("8080", "x", "0", "70000")` | Tests try/except block and range validations [examples/resource-intake/pylingual/fixture.py:21-28]() |
| `squares` | `(8)` | List comprehension over range [examples/resource-intake/pylingual/fixture.py:31-32]() |
| `label` | `("trace", 7)` | Formatted string expansion [examples/resource-intake/pylingual/fixture.py:35-36]() |

### Diagram: Bytecode Compilation and Oracle Verification Loop

```mermaid
graph TD
    FixturePY["fixture.py"] -->|compile| PycFile["fixture.{version}.pyc"]
    PycFile --> PyLingualExec["pylingual -c pinned_config.yaml"]
    PyLingualExec --> DecompiledPY["decompiled_fixture.{version}.py"]
    DecompiledPY --> OracleExec["python -c ORACLE"]
    OracleExec --> BehaviorDict["Behavior Dictionary"]
    BehaviorDict --> MatchCheck{"Matches Expected?"}
    MatchCheck -->|Yes| SuccessRecord["Append to results list"]
    MatchCheck -->|No| SystemExit["Raise SystemExit error"]
```

Sources: [examples/resource-intake/pylingual/fixture.py:1-36](), [examples/resource-intake/pylingual/run.py:17-40]()

---

## Model Configuration and Version Matrix (`pinned_config.yaml`)

PyLingual relies on version-specific neural segmentation and statement models trained for each CPython release. These are pinned in `examples/resource-intake/pylingual/pinned_config.yaml` to ensure deterministic evaluation outcomes across runs.

### Configuration Structure

* `v3.11`: Pins `syssec-utd/py311-pylingual-v1-segmenter` (`db194efaa3...`) and `syssec-utd/py311-pylingual-v1-statement` (`5d359e2fdb...`) [examples/resource-intake/pylingual/pinned_config.yaml:3-12]().
* `v3.12`: Pins `syssec-utd/py312-pylingual-v1-segmenter` (`70caa2ed79...`) and `syssec-utd/py312-pylingual-v1-statement` (`3a01f4ae75...`) [examples/resource-intake/pylingual/pinned_config.yaml:14-23]().
* `v3.13`: Pins `syssec-utd/py313-pylingual-v3-segmenter` (`b7cdaf8237...`) and `syssec-utd/py313-pylingual-v3-statement` (`9251d889a7...`) [examples/resource-intake/pylingual/pinned_config.yaml:25-34]().

Sources: [examples/resource-intake/pylingual/pinned_config.yaml:1-34]()

---

## Verification Output Schema (`verified.json`)

The final artifact generated by `run.py` is `examples/resource-intake/pylingual/verified.json`. It captures the verification state, host environment, package versions, tokenizer commit hashes, expected behavior vectors, and per-version test outcomes.

### Top-Level Manifest Keys

* `checked_at`: ISO 8601 date string [examples/resource-intake/pylingual/verified.json:2]() of execution.
* `host`: Platform string descriptor [examples/resource-intake/pylingual/verified.json:3-5]().
* `pylingual`: Dictionary containing repository URL, git commit hash, install command, and runtime package versions (`torch`, `transformers`, `xdis`) [examples/resource-intake/pylingual/verified.json:6-14]().
* `tokenizer_revisions_observed`: Map of Hugging Face tokenizer repositories to their resolved commit revisions [examples/resource-intake/pylingual/verified.json:16-23]().
* `expected`: Baseline behavior dictionary produced by CPython `3.12` [examples/resource-intake/pylingual/verified.json:24-50]().
* `results`: Array of per-CPython version evaluation blocks containing compiler info, `.pyc` SHA-256 hashes, flagged compilation/control-flow failures, syntax error lists, and observed execution behaviors [examples/resource-intake/pylingual/verified.json:51-165]().
* `inputs`: Array of input file paths and their respective SHA-256 hashes (`fixture.py`, `pinned_config.yaml`, `run.py`) [examples/resource-intake/pylingual/verified.json:166-179]().

Sources: [examples/resource-intake/pylingual/verified.json:1-180]()

---

# Page: Evidence Artifacts: results.json and verified.json

# Evidence Artifacts: results.json and verified.json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/pylingual/fixture.py](examples/resource-intake/pylingual/fixture.py)
- [examples/resource-intake/pylingual/pinned_config.yaml](examples/resource-intake/pylingual/pinned_config.yaml)
- [examples/resource-intake/pylingual/verified.json](examples/resource-intake/pylingual/verified.json)
- [examples/resource-intake/verified.json](examples/resource-intake/verified.json)

</details>



The `results.json` and `verified.json` artifacts act as the cryptographic and functional source of truth for the Resource Intake Verification Suite. Located within `examples/resource-intake/` and `examples/resource-intake/pylingual/`, these manifests capture execution metadata, host environments, cryptographic input hashes, functional verification scopes, and specific tool metrics (such as golden bytes, decompiler outputs, and memory probe parameters).

Sources: `examples/resource-intake/verified.json:1-185` [examples/resource-intake/verified.json:1-185](), `examples/resource-intake/pylingual/verified.json:1-180` [examples/resource-intake/pylingual/pylingual/verified.json:1-180]()

---

## Schema Structure of Verification Manifests

Both the primary verification runner artifact (`verified.json`) and the PyLingual sub-runner artifact share a structured JSON layout designed for deterministic parsing by CI workflows and local test suites. 

The top-level keys in the primary manifest include:
*   `checked_at`: An ISO-8601 timestamp recording when the verification run occurred.
*   `host`: System metadata capturing the runner platform, Python interpreter version, Java compiler (`javac`) version, and Node.js runtime version.
*   `results`: An array of objects defining each verified target, its version, its pass/fail status, and a detailed functional scope string.
*   `inputs`: An inventory of input files consumed by the test fixtures mapped directly to their SHA-256 cryptographic digests.
*   Tool-specific configuration and output blocks (e.g., `golden_hex`, `vineflower_artifact`, `malduck`, `hermes_dec`, `boofuzz`, `memprocfs`, `keystone`, `esptool`).

```json
{
  "checked_at": "2026-10-28T05:42:18.555714+00:00",
  "host": {
    "platform": "Linux-6.1.0-54-cloud-amd64-x86_64-with-glibc2.36",
    "python": "3.11.15",
    "javac": "javac 17.0.21",
    "node": "v20.20.2"
  },
  "results": [ ... ],
  "inputs": [ ... ]
}
```

Sources: `examples/resource-intake/verified.json:1-104` [examples/resource-intake/verified.json:1-104]()

---

## Input Cryptographic Integrity and Hashing

To ensure that verification runs are immune to silent input tampering or drift, every test asset, fixture script, configuration file, and runner module is hashed using SHA-256. The `inputs` array records the relative file path and its corresponding 256-bit hex digest.

Key entries tracked in the primary manifest include:
*   `BranchDemo.java` and `Probe.java` [examples/resource-intake/verified.json:73-78]()
*   `hbc_fixture.js` [examples/resource-intake/verified.json:81-83]()
*   `malduck_modules/duckcfg/__init__.py` and `duckcfg.yar` [examples/resource-intake/verified.json:85-92]()
*   `memprocfs_probe.py` [examples/resource-intake/verified.json:93-95]()
*   `verify.py` and `requirements.txt` [examples/resource-intake/verified.json:97-103]()

Similarly, the PyLingual sub-manifest records inputs like `fixture.py`, `pinned_config.yaml`, and `run.py`.

Sources: `examples/resource-intake/verified.json:71-104` [examples/resource-intake/verified.json:71-104](), `examples/resource-intake/pylingual/verified.json:166-179` [examples/resource-intake/pylingual/verified.json:166-179]()

---

## Statuses, Scopes, and Target Metrics

Each element in the `results` array exposes a strict evaluation status (`passed` or `failed`) accompanied by a detailed `scope` descriptor. These scope strings document the exact functional assertions verified during the test run.

```mermaid
graph TD
    subgraph "Manifest Schema Space"
    A["checked_at"] --> B["host"]
    B --> C["results"]
    C --> D["name: ToolName"]
    C --> E["version: SemVer"]
    C --> F["result: passed/failed"]
    C --> G["scope: FunctionalScope"]
    C --> H["inputs: SHA256Map"]
    end

    subgraph "Code Entity Space"
    I["verify.py"] --> J["aggregate_results()"]
    J --> K["write_manifest()"]
    K --> L["verified.json"]
    end

    C -.->|"serialized by"| K
    H -.->|"validated by"| I

    classDef default stroke:#333,fill:#fff;
```
*Sources: `examples/resource-intake/verified.json:1-70` [examples/resource-intake/verified.json:1-70](), `examples/resource-intake/verified.json:97-99` [examples/resource-intake/verified.json:97-99]()*

### Tool-Specific Output Artifact Blocks

Beyond pass/fail indicators, the JSON manifests store specialized telemetry and output metrics for individual analysis domains:

*   **Construct**: Validates golden bytes, parse/build round-trips, wrong magic numbers, truncation, and trailing-data rejection [examples/resource-intake/verified.json:10-15]().
*   **Vineflower**: Records the download URL, SHA-256 digest (`vineflower_artifact`), expected main evaluation return (`expected_main`), and branch vector outcomes (`expected_branches`) [examples/resource-intake/verified.json:29-33, 106-117]().
*   **Malduck**: Stores sample hashes and expected configuration parameters (`family`, `urls`, `campaign`, `sleep`) extracted from the `duckcfg` module [examples/resource-intake/verified.json:35-39, 118-129]().
*   **Hermes-dec**: Tracks compiler URLs for Hermes bytecode versions 98 and 99, HBC SHA-256 digests across `-g0` and `-g1` debug flags, and differential execution outputs (`original_output` vs `pseudocode_output`) [examples/resource-intake/verified.json:41-45, 130-153]().
*   **Boofuzz**: Records mutation test case counts, frames sent before target stoppage, and the default TRC1 protocol frame [examples/resource-intake/verified.json:47-51, 154-158]().
*   **MemProcFS**: Stores synthetic raw memory image hashes, DTB offsets, and verified virtual-to-physical address translation pairs [examples/resource-intake/verified.json:53-57, 159-164]().
*   **Keystone / Capstone**: Captures assembly source strings, hand-encoded machine bytes for x86-64 and ARM64, and branch displacements [examples/resource-intake/verified.json:59-63, 165-176]().
*   **Esptool**: Records offline image headers, entry points, checksums, validation hashes, and error injection responses [examples/resource-intake/verified.json:65-69, 177-184]().

Sources: `examples/resource-intake/verified.json:9-184` [examples/resource-intake/verified.json:9-184]()

---

## PyLingual Verification Manifest Structure

The PyLingual runner outputs a distinct verification manifest (`examples/resource-intake/pylingual/verified.json`) that evaluates neural decompiler output across multiple CPython versions (3.11, 3.12, and 3.13).

```mermaid
graph TD
    subgraph "PyLingual Manifest Space"
    M1["pylingual block"] --> M2["commit & repo metadata"]
    M1 --> M3["tokenizer_revisions_observed"]
    M1 --> M4["expected behavioral outputs"]
    M1 --> M5["results array per Python version"]
    M5 --> M6["pyc_sha256"]
    M5 --> M7["syntax_errors & flagged_failures"]
    M5 --> M8["behavior validation dict"]
    end

    subgraph "Code Entity Space"
    P1["pylingual/run.py"] --> P2["pylingual/fixture.py"]
    P2 --> P3["pinned_config.yaml"]
    P3 --> P4["Decompiler Evaluation Engine"]
    P4 --> P5["verified.json output"]
    end

    M1 -.->|"produced by"| P4
    M3 -.->|"resolved from"| P3

    classDef default stroke:#333,fill:#fff;
```
*Sources: `examples/resource-intake/pylingual/verified.json:1-180` [examples/resource-intake/pylingual/verified.json:1-180](), `examples/resource-intake/pylingual/pinned_config.yaml:1-35` [examples/resource-intake/pylingual/pinned_config.yaml:1-34]()*

Key structural components of the PyLingual manifest include:
*   `pylingual`: Environment metadata containing repository URL, pinned commit SHA, installation command (`uv sync --frozen`), and library versions (torch, transformers, xdis) [examples/resource-intake/pylingual/verified.json:6-14]().
*   `tokenizer_revisions_observed`: Exact Hugging Face revision hashes resolved for tokenizer models across Python versions [examples/resource-intake/pylingual/verified.json:16-23]().
*   `expected`: Baseline functional outputs for test functions defined in `fixture.py` (`checksum`, `classify`, `label`, `parse_port`, `squares`) [examples/resource-intake/pylingual/verified.json:24-50]().
*   `results`: Per-version test execution objects recording compiled `.pyc` SHA-256 hashes, syntax error arrays, flagged semantic failures (e.g., "Compilation Error" or "Different control flow"), and observed runtime behaviors [examples/resource-intake/pylingual/verified.json:51-165]().

Sources: `examples/resource-intake/pylingual/verified.json:1-180` [examples/resource-intake/pylingual/verified.json:1-180]()

---

# Page: Review and Provenance Documentation

# Review and Provenance Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog-expansion-review.json](docs/catalog-expansion-review.json)
- [docs/catalog-expansion-review.md](docs/catalog-expansion-review.md)
- [docs/priority-candidates.md](docs/priority-candidates.md)

</details>



The `docs/` directory maintains structured metadata, review ledgers, and evaluation snapshots for resources tracked in the repository `README.md`. Because reverse-engineering tools and links shift rapidly, the project enforces commit pinning, explicit evidence boundaries, and scheduled review cadences to ensure catalog integrity. 

For a high-level view of how these documents relate to verification tooling and CI pipelines, see the [Resource Intake Verification Suite](#3) and [Automation and Contribution Workflow](#5).

Sources: `docs/priority-candidates.md:1-10`[], `docs/catalog-expansion-review.md:1-8`[]

## 4.1 Priority Candidates Ledger

The priority candidates ledger (`docs/priority-candidates.md` and `docs/priority-candidates.json`) tracks high-value tooling candidates through structured records `[docs/priority-candidates.md:1-25]()`. Each entry captures research priority tiers, evidence types (such as `reproduced` versus `documented`), scope limitations, and link verification policies.

For comprehensive details on record schemas, evaluation criteria, and edge cases, see [Priority Candidates Ledger](#4.1).

Sources: `docs/priority-candidates.md:1-25`[]

## 4.2 Catalog Expansion Review

The catalog expansion review (`docs/catalog-expansion-review.md` and `docs/catalog-expansion-review.json`) documents baseline snapshots—such as the 51-entry intake expansion—while explicitly defining evidence and license boundaries `[docs/catalog-expansion-review.json:1-30]()`. Entries are pinned to specific source commits and dates to prevent drift between upstream project evolution and repository documentation.

For details on snapshot metrics, license boundaries, and commit pinning, see [Catalog Expansion Review](#4.2).

Sources: `docs/catalog-expansion-review.json:1-30]`, `docs/catalog-expansion-review.md:1-28`[]

## 4.3 List Review and Browser Tools Review

The `docs/list-review.md` page pairs with `docs/list-review-data.json` to provide comparative metrics against external lists, tracking coverage gaps and overlapping tooling. Additionally, `docs/browser-tools-review.md` and related C probes like `examples/browser-tools/probe.c` analyze browser-based tooling and native integration constraints.

For metrics comparisons, tool evaluations, and probe implementations, see [List Review and Browser Tools Review](#4.3).

Sources: `docs/priority-candidates.md:1-9`[], `docs/catalog-expansion-review.md:1-7`[]

***

### Diagram: Natural Language Concepts to Provenance Entity Mapping

```mermaid
graph TD
    NL_Priority[""Research Priority & Ledger Spec""] --> Code_PriorityJson[""docs/priority-candidates.json""]
    NL_Priority --> Code_PriorityMd[""docs/priority-candidates.md""]
    
    NL_Expansion[""Catalog Expansion Snapshot""] --> Code_ExpJson[""docs/catalog-expansion-review.json""]
    NL_Expansion --> Code_ExpMd[""docs/catalog-expansion-review.md""]

    Sources: docs/priority-candidates.md:1-10[], docs/catalog-expansion-review.json:1-10[]
```

### Diagram: Review Artifacts to Verification Pipeline Mapping

```mermaid
graph TD
    NL_ListReview[""List Comparative Metrics""] --> Code_ListJson[""docs/list-review-data.json""]
    NL_ListReview --> Code_ListMd[""docs/list-review.md""]

    NL_BrowserTool[""Browser Tooling & Probes""] --> Code_BrowserMd[""docs/browser-tools-review.md""]
    NL_BrowserTool --> Code_ProbeSrc[""examples/browser-tools/probe.c""]

    Sources: docs/catalog-expansion-review.md:1-9[]
```

---

# Page: Priority Candidates Ledger

# Priority Candidates Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/priority-candidates.json](docs/priority-candidates.json)
- [docs/priority-candidates.md](docs/priority-candidates.md)

</details>



## Purpose and Scope

The Priority Candidates Ledger establishes the provenance, evaluation criteria, and metadata schema for resources evaluated under research issues (such as issue #6) for the Awesome Reverse Engineering catalog [docs/priority-candidates.md:1-6](). Managed across `docs/priority-candidates.md` (human-readable review summary) and `docs/priority-candidates.json` (machine-readable snapshot), this ledger records intake metrics, source commit pins, research priority tiers, evidence types, and reproduction scopes for entries added beyond the baseline dataset [docs/priority-candidates.md:3-9](), [docs/priority-candidates.json:1-6]().

Sources: `docs/priority-candidates.md:1-10](), `docs/priority-candidates.json:1-10]()

---

## JSON Record Schema (`docs/priority-candidates.json`)

The machine-readable manifest `docs/priority-candidates.json` provides a structured record for each catalog entry, capturing tracking metadata, version control references, licensing observations, and validation statuses [docs/priority-candidates.json:1-130](). 

### Top-Level Manifest Fields
- `research_issue`: URL string pointing to the GitHub tracking issue (e.g., issue #6) [docs/priority-candidates.json:2]()
- `baseline_entries`: Integer count of catalog entries prior to the intake batch (e.g., `116`) [docs/priority-candidates.json:3]()
- `added_entries`: Integer count of newly reviewed entries added in the intake batch (e.g., `23`) [docs/priority-candidates.json:4]()
- `reviewed_at`: ISO 8601 date string denoting the review execution timestamp (`YYYY-MM-DD`) [docs/priority-candidates.json:5]()
- `records`: Array of individual resource objects [docs/priority-candidates.json:6]()

### Per-Record Schema Properties
Each object in the `records` array contains the following key-value pairs:
- `name`: Display string of the tool or resource [docs/priority-candidates.json:8]()
- `url`: Canonical upstream repository URL [docs/priority-candidates.json:9]()
- `section`: Target catalog taxonomy section [docs/priority-candidates.json:10]()
- `description`: Concise summary of functionality and constraints [docs/priority-candidates.json:11]()
- `research_priority`: Priority tier assignment (`A0`, `A1`, etc.) [docs/priority-candidates.json:12]()
- `checked_at`: Date of last verification pass [docs/priority-candidates.json:13]()
- `next_review`: Scheduled date for subsequent review [docs/priority-candidates.json:14]()
- `evidence_type`: Validation depth classification (`reproduced` or `documented`) [docs/priority-candidates.json:15]()
- `task`: Specific operational use-case evaluated [docs/priority-candidates.json:16]()
- `incremental_value`: Delineation of unique utility relative to existing catalog items [docs/priority-candidates.json:17]()
- `constraints`: Host, platform, dependency, or licensing limitations [docs/priority-candidates.json:18]()
- `next_check`: Planned follow-up verification task [docs/priority-candidates.json:19]()
- `sources`: Array of exact source URLs or file paths reviewed [docs/priority-candidates.json:20-23]()
- `source_commit`: Full 40-character Git commit hash pinning the reviewed snapshot [docs/priority-candidates.json:24]()
- `license_api`: License identifier reported by GitHub API or scanned SPDX metadata [docs/priority-candidates.json:25]()
- `license_api_is_complete_audit`: Boolean flag indicating whether automated license checks constitute a formal legal audit [docs/priority-candidates.json:26]()
- `canonical_repo`: Upstream `owner/repository` slug [docs/priority-candidates.json:27]()
- `archived`: Boolean flag indicating repository archival status [docs/priority-candidates.json:28]()
- `default_branch_commit_at`: Timestamp of the default branch commit [docs/priority-candidates.json:29]()
- `github_release`: Nested object containing release metadata (`tag_name`, `published_at`, `html_url`) [docs/priority-candidates.json:30-34]()
- `reproduction`: Path to bounded verification script or harness (if reproduced) [docs/priority-candidates.json:35]()
- `reproduced_scope`: Specific operational bounds validated during testing [docs/priority-candidates.json:36]()
- `source_browser_urls`: Direct permalinks to source files at the pinned `source_commit` [docs/priority-candidates.json:37-40]()

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Priority Candidates Ledger JSON"] --> B["Record Schema Definition"]
        B --> C["Metadata Fields"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["docs/priority-candidates.json"] --> E["records Array"]
        E --> F["source_commit Property"]
        E --> G["evidence_type Property"]
        E --> H["research_priority Property"]
    end

    A -.-> D
    C -.-> E
```
Sources: `docs/priority-candidates.json:1-130]()

---

## Research Priority Tiers and Evidence Types

Entries tracked in the ledger are categorized by research priority and depth of empirical verification [docs/priority-candidates.md:5-9](), [docs/priority-candidates.json:12](), [docs/priority-candidates.json:15]().

### Research Priority Tiers
- **A0**: Core priority candidates subjected to immediate deep review, dependency pinning, and (where feasible) bounded local execution via the resource-intake verification suite [docs/priority-candidates.md:15-19](), [docs/priority-candidates.json:12]() (e.g., `YARA-X`, `Scapy`, `Construct`, `Vineflower`).
- **A1**: Secondary priority candidates evaluated via source inspection, architectural review, and documentation assessment without active local test harness execution [docs/priority-candidates.md:21-25]() (e.g., `CyberChef`, `ghidriff`, `oletools`, `AssetRipper`, `Speakeasy`, `strace`, `checksec`).

### Evidence Types
1. **Reproduced**: Restricted strictly to the bounded test case described in `examples/resource-intake/README.md`. It does not imply comprehensive verification of the upstream tool's full capability matrix. Examples include `YARA-X` (Python API matching and strict-regex `CompileError`), `Scapy` (offline packet/PCAP round-trip and checksum calculation without transmitting live traffic), `Construct` (golden bytes parsing/building and malformed magic rejection), and `Vineflower` (Java 17 record/switch expression decompilation) [docs/priority-candidates.md:7](), [docs/priority-candidates.json:35-36]().
2. **Documented**: Upstream capabilities, constraints, and source documentation were scrutinized, but local execution was omitted due to specialized hardware, iOS/device dependencies, commercial licensing barriers, or browser-agent environments [docs/priority-candidates.md:7]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        T["Research Priority Assessment"] --> P0["Tier A0: Deep Review & Execution"]
        T --> P1["Tier A1: Source & Doc Review"]
        P0 --> E0["Evidence Type: Reproduced"]
        P1 --> E1["Evidence Type: Documented"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        JSON["docs/priority-candidates.json"] --> Rec["records[]"]
        Rec --> RP["research_priority: 'A0' / 'A1'"]
        Rec --> ET["evidence_type: 'reproduced' / 'documented'"]
        Rec --> RS["reproduced_scope: String"]
    end

    T -.-> JSON
    P0 -.-> RP
    E0 -.-> ET
```
Sources: `docs/priority-candidates.md:5-9](), `docs/priority-candidates.json:1-130]()

---

## Source Provenance and Link Exceptions

To maintain reproducibility over time, every intake candidate links to immutable permalinks pinned to specific commit hashes rather than floating branch heads [docs/priority-candidates.json:24](), [docs/priority-candidates.json:37-40]().

### Provenance Tracking Conventions
- **Commit Pinning**: `source_commit` captures the exact 40-character Git SHA active during the review window, ensuring that source code references do not drift [docs/priority-candidates.json:24]().
- **License Metadata**: The `license_api` field records SPDX identifiers retrieved from GitHub metadata. The companion boolean flag `license_api_is_complete_audit` is explicitly set to `false` to denote that automated repository metadata does not replace a formal legal license review [docs/priority-candidates.json:25-26]().
- **Link Exceptions and Validation**: External URLs and raw source links are validated periodically by automated workflow runners (such as `links.yml` and `lychee.toml`). Known HTTP 403 or transient rate-limit exceptions are documented and configured to prevent false-positive build failures.

Sources: `docs/priority-candidates.md:5-9](), `docs/priority-candidates.json:20-40]()

---

# Page: Catalog Expansion Review

# Catalog Expansion Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/catalog-expansion-review.json](docs/catalog-expansion-review.json)
- [docs/catalog-expansion-review.md](docs/catalog-expansion-review.md)

</details>



This page documents the architecture, metadata schema, provenance tracking, and boundary definitions for the catalog expansion review (`docs/catalog-expansion-review.json` and `docs/catalog-expansion-review.md`). The review snapshot covers 51 newly cataloged reverse-engineering resources, tracking their source commits, licensing metadata, evidence limits, and task descriptions without claiming full runtime execution verification across every target.

Sources: [docs/catalog-expansion-review.md:1-10](), [docs/catalog-expansion-review.json:1-8]()

---

## 1. Snapshot Schema and Metadata Architecture

The machine-readable catalog expansion snapshot is structured as a JSON document containing global review metadata and a collection of individual resource records. 

### Top-Level Metadata Fields
The root object of `docs/catalog-expansion-review.json` defines baseline verification states and temporal boundaries:
* `checked_at`: Timestamp indicating when the review snapshot was validated (`2026-10-25`).
* `next_review`: Scheduled recheck timestamp (`2026-11-25`).
* `baseline_main`: Git commit hash representing the repository baseline (`6d530add7680a5e45fd56f00712f06c689c82681`).
* `scope`: Narrative summary of the expansion scope (51 new entries plus preserved specialized tools).
* `evidence_boundary`: Explicit scoping declaration regarding primary-source walkthroughs versus execution verification.
* `license_boundary`: Disclaimer regarding API license metadata limits.

### Record Schema Structure
Each entry in the `records` array conforms to a strict JSON schema designed to capture provenance and constraints:
* `name`: Canonical resource name (e.g., `Corkami PoCs`, `REDasm`, `rev.ng`).
* `url`: Primary upstream resource URL.
* `description`: Concise technical summary of the tool or dataset.
* `evidence_type`: Classification of verification level (set to `"documented"` for the 51 expanded entries).
* `execution_verified`: Boolean flag (`false` for unexecuted document walkthroughs).
* `task_and_output`: Expected analysis task or artifact produced.
* `constraints`: Preconditions, operational limits, or hardware dependencies.
* `sources`: Array of direct source URIs (such as raw README files).
* `source_commit`: Pinned upstream Git commit hash for reproducibility.
* `source_date`: ISO-8601 timestamp of the pinned upstream commit.
* `archived`: Boolean flag indicating upstream project archiving status.
* `license_api`: Upstream license identifier string (or `null`).
* `license_api_is_complete_audit`: Boolean audit completeness flag.

```mermaid
title "Catalog Expansion JSON Metadata Architecture"
graph TD
    Root["CatalogExpansionReviewRoot"] --> Meta["Global Metadata: checked_at, baseline_main, scope"]
    Root --> Bounds["Boundaries: evidence_boundary, license_boundary"]
    Root --> Recs["records[] Array"]
    Recs --> Rec["RecordEntity"]
    Rec --> Ident["Identity: name, url, description"]
    Rec --> Prov["Provenance: source_commit, source_date, sources[]"]
    Rec --> State["State: evidence_type, execution_verified, archived"]
    Rec --> Qual["Qualifiers: task_and_output, constraints, license_api"]
```
Sources: [docs/catalog-expansion-review.json:1-27](), [docs/catalog-expansion-review.md:1-12]()

---

## 2. Evidence and License Boundaries

A central tenet of the catalog expansion review is the explicit demarcation of evidence boundaries. 

### Evidence Boundary Definition
For the 51 newly added catalog entries, the `evidence_type` is classified as `documented`. This establishes that:
1. The entries have undergone primary-source and document walkthroughs.
2. `execution_verified` is strictly `false` because no claims are made that every application, target file format, hardware device, or operating system has been actively executed within the test harness.
3. Operational prerequisites (such as specific RAM requirements for Malware Unicorn RE101 labs or kernel version dependencies for `bpftrace`) are cataloged as constraints rather than verified execution outputs.

### License Boundary Definition
The `license_boundary` field clarifies that `license_api` values represent metadata retrieved from upstream APIs rather than a complete legal audit of bundled code, sample payloads, codecs, or hardware license dependencies. For instance, frameworks like `rev.ng` carry a complex mix of GPLv2 (due to QEMU components) and MIT terms across individual files, which cannot be fully resolved by simple API metadata strings.

```mermaid
title "Natural Language Space to Code Entity Space: Evidence Boundaries"
graph LR
    NL["Natural Language Concepts: Unexecuted PoCs & Courses"] --> Schema["JSON Schema Entity: records[]"]
    sub:Schema --> EV["execution_verified: false"]
    sub:Schema --> ET["evidence_type: documented"]
    sub:Schema --> SC["source_commit: '6d277c83...'"]
    Schema --> Bound["Constraint Enforcement: constraints & license_api"]
```
Sources: [docs/catalog-expansion-review.json:5-7](), [docs/catalog-expansion-review.md:5-7]()

---

## 3. Source Commit Pinning and Reproducibility Tracking

To ensure that catalog references do not rot or silently drift against upstream modifications, every resource entry incorporates git-level source pinning.

### Pinning Mechanisms
* **Commit Hashes**: Fields like `source_commit` bind the catalog entry to an immutable upstream revision (e.g., `6d277c83efdceb6916ee8c6efe6ff0639cc6193f` for Corkami PoCs [docs/catalog-expansion-review.json:20-22](), and `acf72d45009140fed514c1dfa429122f01a2f6c0` for Malware Analysis Training [docs/catalog-expansion-review.json:58-60]()).
* **Raw Content URIs**: The `sources` array points directly to immutable raw file paths (e.g., raw README endpoints) rather than mutable branch heads.
* **Release Metadata**: Complex tools like `REDasm` include structured release tags (`v4.0.0-beta3`) alongside commit hashes to correlate releases with documentation state [docs/catalog-expansion-review.json:122-126]().

```mermaid
title "Source Commit Pinning Data Flow"
graph TD
    Upstream["Upstream Repository (GitHub)"] --> RawFile["Raw Content URI (sources[])"]
    Upstream --> Commit["Pinned Commit Hash (source_commit)"]
    RawFile --> JSONSnapshot["docs/catalog-expansion-review.json"]
    Commit --> JSONSnapshot
    JSONSnapshot --> MarkdownTable["docs/catalog-expansion-review.md Table"]
```
Sources: [docs/catalog-expansion-review.json:9-127](), [docs/catalog-expansion-review.md:11-28]()

---

# Page: List Review and Browser Tools Review

# List Review and Browser Tools Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/browser-tools-review.md](docs/browser-tools-review.md)
- [docs/list-review-data.json](docs/list-review-data.json)
- [docs/list-review.md](docs/list-review.md)
- [examples/browser-tools/probe.c](examples/browser-tools/probe.c)

</details>



## Purpose and Scope

This page documents the evaluation architecture for external resource inventories and browser-based tooling integrated into the repository. It covers two primary analytical components under `docs/`: 
1. A comparative audit of 21 curated reverse-engineering repository lists (`docs/list-review.md`, `docs/list-review-data.json`) [docs/list-review.md:1-41]().
2. A browser-tool intake review (`docs/browser-tools-review.md`) backed by a self-contained, public-domain CC0-1.0 C test fixture (`examples/browser-tools/probe.c`) [docs/browser-tools-review.md:1-19]().

---

## Comparative List Review Architecture and Metrics

The repository evaluates existing community lists to assess curation longevity, maintenance frequency, and structural health. The evaluation framework parses repository metadata, default-branch commit histories, and structural organization across eight general lists and twelve specialist collections [docs/list-review.md:3-41]().

### Data Schema and Collection Workflow (`docs/list-review-data.json`)

The backing dataset `docs/list-review-data.json` tracks repository metadata points, including star counts, fork statuses, archival flags, root files, and recent commit arrays for target README paths [docs/list-review-data.json:1-51]().

```mermaid
graph TD
  A["GitHub API Metadata Oracle"] -->|JSON Snapshot| B["docs/list-review-data.json"]
  B --> C["checked_at timestamp & method"]
  B --> D["repositories array"]
  D --> E["wtsxDev/reverse-engineering"]
  D --> F["alphaSeclab/awesome-reverse-engineering"]
  D --> G["extremecoders-re/re-list"]
  E --> H["recent_readme_commits[]"]
  F --> H
  G --> H
  H --> I["docs/list-review.md Markdown Tables"]

  classDef default font-family:monospace;
```
*Figure 1: Data flow from repository metadata collection to analytical markdown rendering.*

**Sources:** `docs/list-review-data.json:1-51`, `docs/list-review.md:1-41`

### General vs. Specialist Repository Findings

The review classifies lists into distinct maintenance tiers:
* **General Lists (e.g., `wtsxDev/reverse-engineering`, `alphaSeclab/awesome-reverse-engineering`, `tylerha97/awesome-reversing`)**: High star counts (up to 10,481 stars), but historical default-branch README updates often terminate around 2019 despite later repository push activity [docs/list-review.md:7-25]().
* **Specialist Collections (e.g., `rshipp/awesome-malware-analysis`, `onethawt/idaplugins-list`)**: Deep focus on specific sub-domains like malware workflows or IDA plugins, though many exhibit long intervals between README updates [docs/list-review.md:34-41]().

**Sources:** `docs/list-review.md:7-41`, `docs/list-review-data.json:4-173`

---

## Browser Tools Review and Workbench Workflows

The browser-tools review (`docs/browser-tools-review.md`) audits three hosted WebAssembly/JavaScript binaries (`Rubber Room`, `Hex Harbinger`, and `Struct Smith`) provided by Nitramine to evaluate their utility as browser-native reverse-engineering workbenches [docs/browser-tools-review.md:3-14]().

### Test Fixture Implementation (`examples/browser-tools/probe.c`)

To test binary visualization, disassembly inspection, and debugger emulation without third-party proprietary binaries or malware, the repository uses a deterministic, self-authored C fixture (`examples/browser-tools/probe.c`) [docs/browser-tools-review.md:17-19]()].

```c
/* Self-authored public-domain review fixture (CC0-1.0). */
#include <windows.h>

__declspec(dllexport) __attribute__((noinline)) int probe(int n) {
    return n < 0 ? -1 : n * 2 + 1;
}

void entry(void) {
    ExitProcess((UINT)probe(21));
}
```
*Listing 1: Source implementation of the browser tools verification target [examples/browser-tools/probe.c:1-10]().*

**Sources:** `examples/browser-tools/probe.c:1-11`, `docs/browser-tools-review.md:17-19`

### Compilation and Tool Execution Pipeline

The compilation process targets Win32 PE consoles using MinGW-w64 [docs/browser-tools-review.md:21-30]()]. The following architecture maps the build execution steps and validation pathways across the browser tools:

```mermaid
graph TD
  A["examples/browser-tools/probe.c"] -->|x86_64-w64-mingw32-gcc| B["probe.exe Binary"]
  B --> C["Rubber Room Workbench"]
  B --> D["Hex Harbinger Workbench"]
  B --> E["Struct Smith Workbench"]
  
  C -->|Disassembly Check| F["Validate probe symbol & 6 instructions"]
  C -->|Debugger Emulation| G["Execute ExitProcess with return code 43"]
  C -->|DECOMP View| H["Observe Pseudocode Limitations"]
  
  D -->|Header Template Audit| I["Verify MZ/PE magic & section headers"]
  E -->|Spec Language Validation| J["Parse PE schema & trigger E2701 on syntax error"]

  classDef default font-family:monospace;
```
*Figure 2: Execution and validation pipeline for browser-based workbenches using `probe.exe`.*

**Sources:** `examples/browser-tools/probe.c:1-11`, `docs/browser-tools-review.md:17-53`

### Observed Tool Limitations and Oracle Checks

Review of the browser workbenches identified specific functional boundaries:
1. **Decompilation Constraints**: Rubber Room's experimental DECOMP view generates C-like pseudocode that omits result calculations and return values for `probe(n)`, preventing its use for faithful source recovery [docs/browser-tools-review.md:11-35]().
2. **File Size Limits**: Struct Smith rejects input files larger than 64 MiB before parsing [docs/browser-tools-review.md:13]().
3. **Byte-level Oracle Verification**: Python assertions validate the generated PE headers independently of browser UI state [docs/browser-tools-review.md:40-51]()]:

```python
from pathlib import Path
import struct

data = Path('/tmp/browser-tools-review/probe.exe').read_bytes()
assert data[:2] == b'MZ'
nt = struct.unpack_from('<I', data, 0x3C)[0]
assert data[nt:nt + 4] == b'PE\0\0'
assert struct.unpack_from('<HH', data, nt + 4) == (0x8664, 6)
```

**Sources:** `docs/browser-tools-review.md:11-53`, `examples/browser-tools/probe.c:1-11`

---

# Page: Automation and Contribution Workflow

# Automation and Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resource-examples.yml](.github/workflows/resource-examples.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/resource-intake/hbc_fixture.js](examples/resource-intake/hbc_fixture.js)

</details>



## Purpose and Scope

This page provides a high-level overview of the repository's automation pipelines, validation checks, and contribution governance models. The automation stack ensures that all evidence artifacts, link references, and resource prerequisites remain functional across updates. For deep technical implementations, see the child pages:
- [CI: Resource Examples Workflow](#5.1)
- [Link Checking (links.yml and lychee.toml)](#5.2)
- [Prerequisite Test Suite](#5.3)
- [Contributing, Ownership and Templates](#5.4)

---

## 5.1 CI: Resource Examples Workflow

The continuous integration pipeline is defined in `.github/workflows/resource-examples.yml` [,.github/workflows/resource-examples.yml:1-58](). It triggers on pushes and pull requests affecting the catalog root, priority documents, intake verification suite, or test files [,.github/workflows/resource-examples.yml:3-18](). 

The workflow provisions a multi-runtime environment containing Python `3.11`, Java `17` (Temurin distribution), and Node `22` [,.github/workflows/resource-examples.yml:32-41](). It enforces prerequisite checks, installs system dependencies (`libusb-1.0-0`), executes pinned Python requirements, and runs bounded verification scripts before uploading evidence artifacts with a 30-day retention policy [,.github/workflows/resource-examples.yml:42-57]().

### Diagram: CI Execution Pipeline

```mermaid
graph TD
    Trigger[""GitHub push / pull_request""] -->|""paths filter""| Job[""Job: examples (ubuntu-latest)""]
    Job --> SetupPy[""actions/setup-python (3.11)""]
    Job --> SetupJava[""actions/setup-java (17)""]
    Job --> SetupNode[""actions/setup-node (22)""]
    SetupPy --> TestGate[""test_resource_prerequisites.py""]
    Job --> SysDep[""apt-get install libusb-1.0-0""]
    SysDep --> PipInstall[""pip install -r requirements.txt""]
    TestGate --> RunVerify[""verify.py --output RUNNER_TEMP""]
    PipInstall --> RunVerify
    RunVerify --> Upload[""actions/upload-artifact (resource-intake-evidence)""]

    sub-trigger["".github/workflows/resource-examples.yml""] -.-> Trigger
    sub-job["".github/workflows/resource-examples.yml:25-28""] -.-> Job
    sub-verify["".github/workflows/resource-examples.yml:49-49""] -.-> RunVerify
```
*Sources: [.github/workflows/resource-examples.yml:1-57]()*

For detailed breakdown of triggers, multi-runtime provisioning, and artifact retention, see [CI: Resource Examples Workflow](#5.1).

---

## 5.2 Link Checking (`links.yml` and `lychee.toml`)

Automated link validation ensures external references in the catalog and documentation remain active. Contributors and maintainers rely on periodic scans using the `lychee` link checker engine to flag dead URLs, redirects, or blocks.

Local validation can be executed directly via the CLI as described in contributor guides [CONTRIBUTING.md:29-33]():
```sh
lychee --no-progress README.md CONTRIBUTING.md 'docs/*.md'
```

For configuration schemas, exclusions, and HTTP status code handling (such as known `403` exceptions), see [Link Checking (links.yml and lychee.toml)](#5.2).

---

## 5.3 Prerequisite Test Suite

Before executing resource verification scripts, the test harness validates host requirements, dependency pins, and protocol-read resilience. The core entry point for this validation phase is `tests/test_resource_prerequisites.py`, which is executed as a pre-flight gate inside the CI workflow [,.github/workflows/resource-examples.yml:42-43]().

### Diagram: Prerequisite Validation Mapping

```mermaid
graph TD
    CI[""Resource Examples Workflow""] -->|""Calls unittest discover""| TestScript[""tests/test_resource_prerequisites.py""]
    TestScript --> PinAssert[""Dependency Pin Assertions""]
    TestScript --> JDKCheck[""JDK / Java Version Checks""]
    TestScript --> HermescFetch[""Hermesc Retrieval Verification""]
    TestScript --> ProtocolTest[""Trc1Server Protocol Resilience""]

    sub-ci["".github/workflows/resource-examples.yml:42-43""] -.-> CI
    sub-test[""tests/test_resource_prerequisites.py""] -.-> TestScript
```
*Sources: [.github/workflows/resource-examples.yml:42-43](), [tests/test_resource_prerequisites.py]*

For full assertions, environment checks, and protocol resilience tests, see [Prerequisite Test Suite](#5.3).

---

## 5.4 Contributing, Ownership and Templates

Contribution guidelines are established in `CONTRIBUTING.md` [CONTRIBUTING.md:1-39](). Submissions require concrete task descriptions, canonical links, commercial licensing disclosures, and host tool restrictions [CONTRIBUTING.md:5-12](). 

Entries must follow strict alphabetical ordering within their respective sections using the standard markdown format [CONTRIBUTING.md:13-17]():
```markdown
- [Project name](https://example.com/) - What it does and when someone would use it.
```

For complete submission rules, `CODEOWNERS` configurations, pull request templates, and asset conventions, see [Contributing, Ownership and Templates](#5.4).

Sources:
- [.github/workflows/resource-examples.yml:1-57]()
- [CONTRIBUTING.md:1-39]()

---

# Page: CI: Resource Examples Workflow

# CI: Resource Examples Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resource-examples.yml](.github/workflows/resource-examples.yml)
- [examples/resource-intake/hbc_fixture.js](examples/resource-intake/hbc_fixture.js)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)

</details>



### Purpose and Scope
This page details the implementation and execution pipeline of the continuous integration workflow defined in `.github/workflows/resource-examples.yml` [locks `.github/workflows/resource-examples.yml:1-57`](). The workflow acts as an automated verification gate, ensuring that the repository's reproducible resource intake examples, dependency pins, and prerequisite requirements remain sound across commits and pull requests.

---

### Workflow Triggers and Path Filtering

The resource examples workflow is configured to evaluate changes selectively to conserve CI resources while maintaining strict verification guarantees. It listens to three primary GitHub Actions event triggers:
1. `push` events targeting the `main` branch.
2. `pull_request` events targeting any base branch.
3. Manual dispatches via `workflow_dispatch`.

For `push` and `pull_request` events, execution is constrained by a path filter matrix. The workflow triggers only if modifications affect documentation, workflow definitions, prerequisite tests, or the resource intake suite itself [.github/workflows/resource-examples.yml:3-19]().

```yaml
on:
  push:
    branches: [main]
    paths:
      - 'README.md'
      - 'docs/priority-candidates.*'
      - 'examples/resource-intake/**'
      - 'tests/test_resource_prerequisites.py'
      - '.github/workflows/resource-examples.yml'
  pull_request:
    paths:
      - 'README.md'
      - 'docs/priority-candidates.*'
      - 'examples/resource-intake/**'
      - 'tests/test_resource_prerequisites.py'
      - '.github/workflows/resource-examples.yml'
  workflow_dispatch:
```

Sources: [.github/workflows/resource-examples.yml:3-20]()

---

### Multi-Runtime Provisioning and Environment Setup

The runner executes on `ubuntu-latest` with a strict `timeout-minutes` threshold of 10 minutes [.github/workflows/resource-examples.yml:25-27](). Security permissions are locked down to `contents: read` [.github/workflows/resource-examples.yml:21-23](). 

To satisfy the diverse requirements of the verification suite (which covers Java decompilers, Node-based JavaScript engines, and native Python libraries), the job provisions three distinct runtime environments alongside system packages [.github/workflows/resource-examples.yml:28-47]():

* **Source Checkout**: Uses `actions/checkout` with credential persistence disabled [.github/workflows/resource-examples.yml:29-31]().
* **Python Runtime**: Configures Python version `3.11` via `actions/setup-python` [.github/workflows/resource-examples.yml:32-34]().
* **Java Runtime**: Configures Eclipse Temurin JDK `17` via `actions/setup-java` [.github/workflows/resource-examples.yml:35-38]().
* **Node.js Runtime**: Configures Node.js version `22` via `actions/setup-node` [.github/workflows/resource-examples.yml:39-41]().
* **System Libraries**: Installs `libusb-1.0-0` via `apt-get` to support native LeechCore bindings required by MemProcFS probes [.github/workflows/resource-examples.yml:44-45]().
* **Python Dependencies**: Installs pinned packages specified in `examples/resource-intake/requirements.txt` using `pip` [.github/workflows/resource-examples.yml:46-47]().

```mermaid
graph TD
    Trigger["Workflow Triggers"] --> Checkout["actions/checkout"]
    Checkout --> SetupPython["actions/setup-python v3.11"]
    Checkout --> SetupJava["actions/setup-java temurin-17"]
    Checkout --> SetupNode["actions/setup-node v22"]
    SetupPython --> SysPkg["apt-get install libusb-1.0-0"]
    SetupJava --> SysPkg
    SetupNode --> SysPkg
    SysPkg --> PipInstall["pip install -r examples/resource-intake/requirements.txt"]
```

Sources: [.github/workflows/resource-examples.yml:21-47]()

---

### Prerequisite Gate

Before executing the heavy resource verification runner, the workflow enforces a prerequisite gate [locks .github/workflows/resource-examples.yml:42-43](). This step executes `tests/test_resource_prerequisites.py` via Python's `unittest` module to validate local environment sanity, tool availability, and version constraints.

```yaml
      - name: Check prerequisite diagnostics
        run: python -m unittest discover -s tests -p test_resource_prerequisites.py -v
```

If any prerequisite check fails (such as an invalid Java version, missing compiler binaries, or broken import assertions), the workflow aborts immediately, preventing wasted compute time on invalid environments.

Sources: [.github/workflows/resource-examples.yml:42-43]()

---

### Bounded Verification Execution

Once the prerequisite gate passes and dependencies are installed, the workflow invokes the primary verification harness `examples/resource-intake/verify.py` [.github/workflows/resource-examples.yml:48-49](). It directs output artifacts to the ephemeral GitHub runner temporary directory (`$RUNNER_TEMP/resource-intake`).

```yaml
      - name: Reproduce the bounded examples
        run: python examples/resource-intake/verify.py --output "$RUNNER_TEMP/resource-intake"
```

The script `verify.py` coordinates ten narrow, independent resource examples—including YARA-X, Scapy packet checksum verification, Vineflower decompilation, Malduck config unpacking, Hermes bytecode generation/degeneration, Boofuzz protocol fuzzing, MemProcFS synthetic image probing, Keystone/Capstone assembly roundtrips, and Esptool firmware header parsing.

```mermaid
graph TD
    PrereqPassed["Prerequisite Gate Passed"] --> RunVerify["python examples/resource-intake/verify.py"]
    RunVerify --> OutputDir["Write to RUNNER_TEMP/resource-intake"]
    OutputDir --> ResultsJSON["Generate results.json"]
    OutputDir --> VerifiedJSON["Generate verified.json"]
```

Sources: [.github/workflows/resource-examples.yml:48-49](), [examples/resource-intake/verify.py:1-136]()

---

### Artifact Retention and Data Flow

To ensure complete transparency and enable post-execution auditing, the workflow uploads all generated evidence artifacts upon completion [locks .github/workflows/resource-examples.yml:50-57](). The `always()` conditional execution ensures that artifacts are collected even if verification steps fail.

```yaml
      - name: Upload reproduction results
        if: always()
        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
        with:
            name: resource-intake-evidence
            path: ${{ runner.temp }}/resource-intake/
            if-no-files-found: warn
            retention-days: 30
```

* **Artifact Name**: `resource-intake-evidence`
* **Source Path**: `${{ runner.temp }}/resource-intake/`
* **Retention Policy**: Retained for `30` days.
* **Failure Handling**: Warns if no files are found (`if-no-files-found: warn`).

Sources: [.github/workflows/resource-examples.yml:50-57]()

---

# Page: Link Checking (links.yml and lychee.toml)

# Link Checking (links.yml and lychee.toml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/links.yml](.github/workflows/links.yml)
- [docs/priority-candidates.json](docs/priority-candidates.json)
- [examples/resource-intake/BranchDemo.java](examples/resource-intake/BranchDemo.java)
- [examples/resource-intake/Probe.java](examples/resource-intake/Probe.java)
- [lychee.toml](lychee.toml)

</details>



The purpose of this page is to document the automated link validation infrastructure within the repository. It details the scheduling configuration, the `lychee` tool settings, file exclusions, and handling of known HTTP 403 exceptions encountered by automated scrapers and GitHub Actions runners.

---

## 1. Automated Link Validation Pipeline (`links.yml`)

The link verification workflow is defined in `.github/workflows/links.yml`. It runs automatically across multiple triggers to ensure that all documentation references, repository links, and external tool URLs remain active.

The workflow executes on push and pull request events when markdown files, the workflow configuration, or the lychee configuration are modified [.github/workflows/links.yml:3-14](). Additionally, it runs on a weekly cron schedule (`23 6 * * 1`) and supports manual invocation via `workflow_dispatch` [.github/workflows/links.yml:15-17]().

```
Title: "Link Checking GitHub Actions Execution Pipeline"

graph TD
    subgraph "Triggers"
        push_event["push"] --> job_node["links"]
        pr_event["pull_request"] --> job_node
        cron_event["schedule: '23 6 * * 1'"] --> job_node
        manual_event["workflow_dispatch"] --> job_node
    end

    subgraph "Code Entity Space"
        job_node["jobs: links"] --> checkout_step["actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09"]
        checkout_step --> lychee_step["lycheeverse/lychee-action@e7477775783ea5526144ba13e8db5eec57747ce8"]
        lychee_step --> config_file["lychee.toml"]
        lychee_step --> target_docs["README.md CONTRIBUTING.md docs/*.md"]
    end
```
Sources: [.github/workflows/links.yml:1-35]()

The job runs on an `ubuntu-latest` runner with a ten-minute timeout and restricted read permissions (`contents: read`) [.github/workflows/links.yml:19-25](). It invokes `lycheeverse/lychee-action` with parameters pointing to root markdown files and the `docs/` directory [._github/workflows/links.yml:30-35]().

---

## 2. Lychee Configuration (`lychee.toml`)

Link checking parameters are controlled centrally via `lychee.toml`. This configuration tunes performance, retries, and network timeouts to prevent flaky failures from transient network conditions.

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `max_concurrency` | `4` | Limits parallel HTTP requests to avoid rate-limiting [lychee.toml:1]() |
| `max_retries` | `3` | Number of retry attempts for failed requests [lychee.toml:2]() |
| `retry_wait_time` | `5` | Seconds to wait between retry attempts [lychee.toml:3]() |
| `timeout` | `30` | Maximum request timeout in seconds [lychee.toml:4]() |

Sources: [lychee.toml:1-5]()

```
Title: "Lychee Configuration Data Flow"

graph LR
    subgraph "Code Entity Space"
        lychee_toml["lychee.toml"] -->|reads config| lychee_engine["lychee Link Checker"]
        github_action["links.yml"] -->|passes args| lychee_engine
        lychee_engine -->|queries| target_urls["Markdown Target URLs"]
        lychee_engine -->|evaluates| exclusion_list["exclude Array"]
    end
```
Sources: [lychee.toml:1-17](), [.github/workflows/links.yml:30-35]()

---

## 3. Exclusions and Known 403 Exceptions

Certain external web resources aggressively block automated clients, User-Agents, or specific IP ranges associated with cloud providers like GitHub Actions. To prevent CI failures while maintaining documentation integrity, these endpoints are explicitly listed in the `exclude` array of `lychee.toml`.

```
Title: "Exclusion Handling Architecture"

graph TD
    subgraph "Code Entity Space"
        url_input["Discovered URL"] --> lychee_eval["lychee.toml exclude Patterns"]
        lychee_eval -->|Matches Regex| excluded_status["Skipped / Ignored"]
        lychee_eval -->|No Match| live_check["HTTP GET Request"]
        live_check -->|Returns 403 Forbidden| failure_alert["CI Job Failure"]
        live_check -->|Returns 200 OK| success_status["Pass"]
    end
```
Sources: [lychee.toml:12-17]()

The excluded targets and their operational justifications are:

1. **Example Domains**:
   - `^https://example\.com/` — Excluded to support placeholder documentation links [lychee.toml:13]().
2. **Intel Developer Zone (Pin)**:
   - `^https://www\.intel\.com/content/www/us/en/developer/articles/tool/pin-a-dynamic-binary-instrumentation-tool\.html$` — Intel's web infrastructure returns HTTP 403 to automated clients. The page is verified manually and tracked alongside candidate records [lychee.toml:7](), [lychee.toml:14]().
3. **Reddit Subreddits**:
   - `^https://www\.reddit\.com/r/ReverseEngineering/$` — Reddit blocks GitHub Actions data center runners with HTTP 403 responses [lychee.toml:8](), [lychee.toml:15]().
4. **Google Chrome Developers**:
   - `^https://developer\.chrome\.com/docs/devtools/$` — Chrome DevTools documentation rejects automated scraping agents with HTTP 403. Official content is retrieved periodically and pinned against review dates in `docs/priority-candidates.md` [lychee.toml:9-11](), [lychee.toml:16]().

Sources: [lychee.toml:6-17](), [docs/priority-candidates.json:1-41]()

---

# Page: Prerequisite Test Suite

# Prerequisite Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/memprocfs_probe.py](examples/resource-intake/memprocfs_probe.py)
- [tests/test_resource_prerequisites.py](tests/test_resource_prerequisites.py)

</details>



## Purpose and Scope

The prerequisite test suite located at `tests/test_resource_prerequisites.py` provides deterministic validation for the environment provisioning logic implemented in `examples/resource-intake/verify.py` [tests/test_resource_prerequisites.py:1-21](). It ensures that missing dependencies raise actionable error messages instead of raw stack traces, exact version pins in `requirements.txt` are enforced, platform-specific host matrices match expected dependencies, Java Runtime Environment (JDK 17+) requirements are correctly verified, and native libraries like `libusb-1.0` are properly detected [tests/test_resource_prerequisites.py:58-130]().

Sources: `tests/test_resource_prerequisites.py:1-131`

---

## Dynamic Runner Loading and Test Architecture

To test `verify.py` without forcing it into the global site-packages or requiring a full pre-installed environment during test discovery, `tests/test_resource_prerequisites.py` dynamically loads the script as an independent module using Python's `importlib.util` [tests/test_resource_prerequisites.py:17-20](). 

Key architectural patterns in this setup:
* **Isolated Script Resolution**: Computes the path relative to the test file location to locate `examples/resource-intake/verify.py` [tests/test_resource_prerequisites.py:17]().
* **Module Spec Execution**: Instantiates a module spec via `importlib.util.spec_from_file_location()` and executes it into a dedicated `verifier` module namespace [tests/test_resource_prerequisites.py:18-20]().
* **Zero-Dependency Bootstrapping**: The test file imports standard library modules only, allowing prerequisite diagnostics to run even when third-party packages are completely absent [tests/test_resource_prerequisites.py:1-15]().

Sources: `tests/test_resource_prerequisites.py:1-21`

---

## Host Matrix and Dependency Pin Assertions

The test suite validates dependency declarations by parsing `requirements.txt` and evaluating target host compatibility against a hardcoded `HOST_MATRIX` [tests/test_resource_prerequisites.py:23-56]().

### Host Matrix Mapping
`HOST_MATRIX` explicitly maps target operating system and machine architectures to expected optional or platform-specific Python packages [tests/test_resource_prerequisites.py:25-31]():
* `("linux", "x86_64")`: Requires `memprocfs`, `leechcorepyc`, `keystone-engine`, and `capstone` [tests/test_resource_prerequisites.py:26]()
* `("linux", "aarch64")`, `("darwin", "arm64")`, `("darwin", "x86_64")`, `("win32", "AMD64")`: Empty extra sets [tests/test_resource_prerequisites.py:27-30]()

### Marker Evaluation and Version Checks
The helper functions `requirements()` and `marker_selects()` parse requirement strings, strip comments, and evaluate requirement markers (such as `sys_platform` and `platform_machine`) [tests/test_resource_prerequisites.py:35-55](). The test `Prerequisites.test_requirement_markers_match_verifier_on_each_host()` simulates every combination in `HOST_MATRIX` using `unittest.mock.patch` to verify that `verifier.required_packages()` aligns with expectations [tests/test_resource_prerequisites.py:86-93]().

```mermaid
graph TD
    A["requirements.txt"] -->|Parsed By| B["requirements()"]
    B -->|Yields name, pinned, marker| C["marker_selects()"]
    C -->|Evaluates Target Host| D["HOST_MATRIX"]
    D -->|Validates Against| E["Prerequisites.test_requirement_markers_match_verifier_on_each_host"]
```
Sources: `tests/test_resource_prerequisites.py:23-93`

---

## Runtime Environment Checks: JDK and Native Libraries

The prerequisite test suite validates external runtime dependencies that cannot be managed solely via `pip`, specifically focusing on Java development kits and native shared objects.

### Java Version Validation
`Prerequisites.test_java_versions_on_either_output_stream()` and `Prerequisites.test_old_or_unknown_java_is_rejected()` test `verifier.require_java()` across various stdout and stderr stream configurations [tests/test_resource_prerequisites.py:116-130](). 
* **Accepted Versions**: JDK 17 and JDK 21 outputs from either `javac` or `java` executables are successfully recognized [tests/test_resource_prerequisites.py:117-124]().
* **Rejected Versions**: Older versions such as JDK 11, Java 1.8 (Java 8), or malformed output strings trigger an actionable `SystemExit` indicating that JDK 17 is required [tests/test_resource_prerequisites.py:125-130]().

### Native Library Discovery (`libusb-1.0` and MemProcFS)
* **Libusb Check**: `Prerequisites.test_missing_libusb_is_actionable()` mocks `ctypes.util.find_library` returning `None` to assert that missing libusb-1.0 bindings generate a clear system exit [tests/test_resource_prerequisites.py:112-115]().
* **Library Path Handling**: `Prerequisites.test_leechcore_path_keeps_existing_library_path()` validates that `verifier.memprocfs_env()` correctly prepends wheel directories to `LD_LIBRARY_PATH` without overwriting pre-existing paths [tests/test_resource_prerequisites.py:94-100]().

```mermaid
graph TD
    A["Environment Probe"] -->|Java Execution| B["require_java()"]
    B -->|Validates Stream Output| C["test_java_versions_on_either_output_stream"]
    B -->|Rejects Legacy Runtimes| D["test_old_or_unknown_java_is_rejected"]
    A -->|Native Library Search| E["ctypes.util.find_library"]
    E -->|Asserts Actionable Error| F["test_missing_libusb_is_actionable"]
```
Sources: `tests/test_resource_prerequisites.py:94-130`

---

# Page: Contributing, Ownership and Templates

# Contributing, Ownership and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/rea-social-preview.png](.github/rea-social-preview.png)
- [.github/section-art/contributing.png](.github/section-art/contributing.png)
- [.github/section-art/license.png](.github/section-art/license.png)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope
This document details the contribution governance, repository ownership rules, pull request workflows, visual asset conventions, and licensing frameworks for the codebase. It governs how developers and domain experts suggest tools, structure submissions, pass automated verification gates, and maintain metadata integrity across the curated reverse engineering catalog.

Sources: `CONTRIBUTING.md:1-40](), [.github/CODEOWNERS:1-2](), [.github/pull_request_template.md:1-14]()`

---

## Contribution Governance and Rules (`CONTRIBUTING.md`)
The contribution workflow enforces strict standards for adding, updating, or removing catalog entries. Submissions must avoid bulk imports, prioritize canonical sources, and follow precise Markdown formatting conventions [CONTRIBUTING.md:1-26]().

### Submission Criteria
- **Section Placement**: New entries must be added to the most relevant domain section and sorted alphabetically [CONTRIBUTING.md:7]().
- **Canonical Linking**: Links must point directly to the canonical project repository, official documentation, or upstream homepage rather than content aggregators [CONTRIBUTING.md:8]().
- **Description Format**: Descriptions must be a single, concise sentence explaining the concrete task the tool helps with, strictly ending with a period [CONTRIBUTING.md:9]().
- **Metadata Disclosure**: Commercial licensing, required host tools, platform restrictions, and the contributor's personal or commercial relationship to the project must be explicitly disclosed [CONTRIBUTING.md:10-25]().

### Local Verification and Maintenance
Before submitting pull requests, contributors are expected to run local link validation using `lychee` against the repository documentation [CONTRIBUTING.md:27-33](). Automated workflows and weekly cron jobs run equivalent checks to detect archived repositories, broken URLs, or moved homepages [CONTRIBUTING.md:35-37]().

```mermaid
graph TD
    Contributor[Contributor] -->|Submits PR| PRTemplate["pull_request_template.md"]
    PRTemplate -->|Triggers| CIWorkflow["GitHub Actions CI"]
    CIWorkflow -->|Executes Link Check| LycheeConfig["lychee.toml"]
    LycheeConfig -->|Validates URLs| CanonicalSources["Canonical Repositories"]
    
    subclass Contributors, PRTemplate, CIWorkflow, LycheeConfig, CanonicalSources entitySpace;
```
*Diagram 1: Contribution submission and validation data flow linking developer actions to configuration entities.*

Sources: `CONTRIBUTING.md:1-40](), [.github/pull_request_template.md:1-14]()`

---

## Pull Request Workflow and Templates (`pull_request_template.md`)
To standardize review cycles, every pull request initialized against the repository must conform to the template defined in [.github/pull_request_template.md:1-14]().

### Template Structure
1. **Resource or Correction**: A concise textual description of the proposed addition or the specific problem with an existing entry [.github/pull_request_template.md:1-3]().
2. **Why it belongs here**: Detailed justification covering the specific reverse engineering task facilitated, contributor experience, evidence of utility, host tool dependencies, and licensing considerations [.github/pull_request_template.md:5-7]().
3. **Checks**: Mandatory verification checkboxes confirming canonical link validity, punctuation correctness, alphabetical sorting, and table-of-contents consistency [.github/pull_request_template.md:9-14]().

```mermaid
graph TD
    PR[PullRequest] --> SectionCheck["Alphabetical & Section Check"]
    PR --> LicenseCheck["Commercial & Host Tool Disclosure"]
    PR --> LinkCheck["Canonical URL Validation"]
    
    SectionCheck -->|Verified via| CONTRIBUTING["CONTRIBUTING.md"]
    LicenseCheck -->|Verified via| PRTemplate["pull_request_template.md"]
    LinkCheck -->|Verified via| Lychee["lychee.toml"]
```
*Diagram 2: Pull request verification mapping validation checks to their governing code and configuration files.*

Sources: `[.github/pull_request_template.md:1-14](), [CONTRIBUTING.md:1-39]()`

---

## Repository Ownership and Access Control (`CODEOWNERS`)
Repository-level ownership and code review routing are governed by [.github/CODEOWNERS:1-2](). The file defines default maintainer assignments for all paths within the repository, ensuring that modifications to source files, documentation, and workflows undergo review by designated leads [sources: [.github/CODEOWNERS:1-2]()].

```
* @kaoru0822-kitauji @N0zoM1z0
```
*[.github/CODEOWNERS:1-2]() defines the default reviewers assigned to all pull requests.*

Sources: `[.github/CODEOWNERS:1-2]()`

---

## Asset Conventions, Section Art, and Social Previews
The repository maintains a consistent visual identity through curated graphic assets, social preview banners, and domain-specific section artwork.

- **Social Preview**: [.github/rea-social-preview.png:1-20]() provides the Open Graph banner image utilized across GitHub social embeds.
- **Section Art**: Graphic elements such as [.github/section-art/contributing.png:1-10]() and [.github/section-art/license.png:1-10]() supply thematic iconography for documentation pages and wiki indexes.

Sources: `[.github/rea-social-preview.png:1-20](), [.github/section-art/contributing.png:1-10](), [.github/section-art/license.png:1-10]()`

---

## Licensing and Legal Boundaries
The repository operates under strict open-source licensing boundaries. While catalog metadata and documentation are made freely available for educational and technical reference, individual tools cataloged within the repository remain subject to their respective upstream licenses (e.g., MIT, GPL, Apache 2.0, or proprietary commercial terms) [CONTRIBUTING.md:10](). Contributors must verify that suggested additions clearly document any proprietary restrictions or compilation requirements [CONTRIBUTING.md:10]().

Sources: `[CONTRIBUTING.md:1-39]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/priority-candidates.json](docs/priority-candidates.json)
- [examples/resource-intake/memprocfs_probe.py](examples/resource-intake/memprocfs_probe.py)
- [examples/resource-intake/verified.json](examples/resource-intake/verified.json)
- [tests/test_resource_prerequisites.py](tests/test_resource_prerequisites.py)

</details>



This leaf page defines domain terminology, reverse-engineering concepts, and codebase-specific jargon used across the `awesome-reverse-engineering` repository, complete with code pointers, data structures, and architectural relationships.

Sources: [README.md:1-30](), [docs/priority-candidates.json:1-41](), [examples/resource-intake/verified.json:1-70](), [tests/test_resource_prerequisites.py:25-31]()

---

## 1. Binary Analysis and Reverse Engineering Domain Terms

### Triage
The initial process of rapidly identifying file types, compiler toolchains, packed structures, and basic capabilities of an unknown binary before deep manual analysis or debugging. In the catalog, this corresponds to sections such as [README.md:35]().

### HBC (Hermes Bytecode)
The custom bytecode format executed by the Hermes JavaScript engine (used heavily in React Native applications). In the resource intake pipeline, Hermes bytecode versions 98 and 99 are parsed, disassembled, and tested for landmark extraction [examples/resource-intake/verified.json:41-45]().

### DTB (Directory Table Base)
The physical memory address of a CPU architecture's top-level page directory (e.g., CR3 register on x86). In memory forensics, knowing or searching for the correct DTB is mandatory to resolve virtual addresses to physical memory offsets. It is passed explicitly to memory analysis APIs [examples/resource-intake/memprocfs_probe.py:8]() and verified in manifests [examples/resource-intake/verified.json:161]().

### virt2phys
The operation of translating a virtual memory address within a process context to its corresponding physical RAM offset. This is performed via memory inspection APIs during memory forensics validation [examples/resource-intake/memprocfs_probe.py:14](), [examples/resource-intake/verified.json:56]().

### Golden Bytes
Known-good, invariant byte sequences or magic headers associated with a specific file format, protocol frame, or compiled artifact used by verification scripts to confirm correct parsing or building behavior [examples/resource-intake/verified.json:14, 105]().

### TRC1 Frame
A synthetic protocol frame structure used as a local fixture in testing fuzzing harnesses and packet parsers [examples/resource-intake/verified.json:50, 157]().

### Firmware Rehosting
The technique of executing or emulating firmware binaries (or components of them, such as bootloaders and peripheral drivers) outside of physical hardware, typically via system emulation or user-space emulation layers.

### Symbolic Execution
An advanced static analysis technique where programs are executed with symbolic inputs instead of concrete values, generating mathematical constraints on program paths to discover inputs that reach specific branches or trigger vulnerabilities.

### Instruction Lifting
The process of translating native machine instructions (e.g., x86, ARM) into an intermediate representation (IR) or higher-level semantic language to simplify analysis, decompilation, and automated reasoning.

Sources: [README.md:35](), [examples/resource-intake/verified.json:41-57, 105, 157](), [examples/resource-intake/memprocfs_probe.py:8-14]()

---

## 2. Codebase-Specific Architecture and Data Structures

### MCP (Model Context Protocol)
An open protocol enabling AI models to securely connect to external data sources and tools. In the catalog, MCP integrations provide structured context bridges for debuggers and reverse-engineering frameworks [README.md:29]().

### HOST_MATRIX
A dictionary mapping platform tuples (`sys_platform`, `platform_machine`) to the specific set of optional Python packages required for intake verification on that host [tests/test_resource_prerequisites.py:25-31]().

```
Diagram: HOST_MATRIX Resolution Flow
+------------------------------------+
| tests/test_resource_prerequisites.py|
| HOST_MATRIX configuration          |
+------------------------------------+
                  |
                  v
       [Evaluates sys_platform]
                  |
        +---------+---------+
        |                   |
        v                   v
  [Linux/x86_64]      [Darwin/ARM64]
        |                   |
        v                   v
+------------------+ +------------------+
| Add memprocfs,   | | Empty set (no    |
| keystone-engine, | | native extras    |
| capstone         | | required)        |
+------------------+ +------------------+
```

Sources: [tests/test_resource_prerequisites.py:25-31]()

### duckcfg
A self-authored malware configuration extraction module and YARA rule fixture evaluated by Malduck during resource intake validation [examples/resource-intake/verified.json:38, 85-90]().

### evidence_type
A provenance metadata field in priority ledger records describing the tier of verification backing a catalog entry (e.g., `reproduced` vs `documented`) [docs/priority-candidates.json:15, 50, 81]().

### reproduced_scope
A descriptive string within priority records and verification JSON manifests detailing the exact operational boundaries successfully tested for a tool fixture [docs/priority-candidates.json:36, 101](), [examples/resource-intake/verified.json:10-69]().

### research_priority
A triage classification tag (e.g., `A0`) assigned to candidate tools in the evaluation ledger to prioritize review cadence and integration depth [docs/priority-candidates.json:12, 47, 78]().

### link_exceptions
Known URL paths or domains exempt from standard automated link-checker validation (e.g., intentional 403 endpoints or transient authentication gates).

Sources: [docs/priority-candidates.json:12-50](), [examples/resource-intake/verified.json:35-90]()

---

## 3. Resource Intake Verification Jargon

### Bounded Example
A minimal, deterministic, self-contained test case designed to execute offline within strict timeout and resource limits, verifying a tool's core parser, decompiler, or extraction logic without external network dependencies.

### Resource Intake Evidence
The immutable collection of verification artifacts—including execution logs, dependency hashes, version outputs, and JSON manifests—generated by the intake runner to prove tool reproducibility [examples/resource-intake/verified.json:1-185]().

```
Diagram: Resource Intake Verification Data Flow
+-------------------------------------------------+
| examples/resource-intake/verify.py              |
| Execution Pipeline                              |
+-------------------------------------------------+
          |
          +---> [Check requirements.txt pins]
          |     [tests/test_resource_prerequisites.py]
          |
          +---> [Execute bounded tool fixtures]
          |     - Construct, Scapy, YARA-X, etc.
          |     - memprocfs_probe.py
          |
          v
+-------------------------------------------------+
| Generated Manifests                             |
| - examples/resource-intake/verified.json        |
| - Result logs & golden bytes validation         |
+-------------------------------------------------+
```

Sources: [examples/resource-intake/verified.json:1-185](), [tests/test_resource_prerequisites.py:25-31]()