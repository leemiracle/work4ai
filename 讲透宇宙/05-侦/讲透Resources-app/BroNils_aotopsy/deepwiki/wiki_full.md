# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



AOTopsy is a static Dart/Flutter AOT snapshot analyzer and decompiler that processes `libapp.so`—the compiled Dart code contained within a Flutter release APK or bundle—without requiring a running Dart VM, SDK compilation, or runtime execution fallbacks [README.md:7](). 

The system treats the Dart AOT snapshot as a deterministic binary grammar, parsing container ELF headers, snapshot regions, and cluster object graphs to recover function names, class layouts, call graphs, behavioral signals, and readable pseudocode [README.md:7](), [README.md:57-59]().

## High-Level Architecture and Package Responsibilities

The codebase is organized into modular packages separating front-half snapshot ingestion, core analysis pipelines, architecture-specific disassembly, type tracking, behavioral signaling, and decompilation [ARCHITECTURE.md:5-38](). 

### Architecture and Package Flow
```mermaid
flowchart TD
    CLI["cmd/aotopsy"] --> ANALYSIS["internal/analysis"]
    ANALYSIS --> ELFX["internal/elfx"]
    ANALYSIS --> SNAP["internal/snapshot"]
    ANALYSIS --> CLUST["internal/cluster"]
    ANALYSIS --> DISASM["internal/disasm"]
    ANALYSIS --> TT["internal/typetrack"]
    ANALYSIS --> SIG["internal/signal"]
    ANALYSIS --> OUT["internal/output"]
    ANALYSIS --> DEC["internal/decompiler"]
    DISASM --> ARCHARM["internal/arch/arm64"]
    DISASM --> ARCHX86["internal/arch/x86"]
    DISASM --> SDK["internal/sdk"]
    DISASM --> VMT["internal/vmtables"]
```
Sources: [ARCHITECTURE.md:9-31]()

- **Front Half**: `internal/elfx` handles ELF validation and symbol extraction, `internal/snapshot` manages version profiles and region offsets, and `internal/cluster` executes two-phase cluster deserialization (`cluster_alloc` and `cluster_fill`) [ARCHITECTURE.md:34]().
- **Analysis Engine**: `internal/analysis` orchestrates pipeline execution. It delegates disassembly to `internal/disasm`, whole-program type inference to `internal/typetrack`, behavioral classification to `internal/signal`, and stub resolution to `internal/naming` [ARCHITECTURE.md:35]().
- **Decompiler Backend**: `internal/decompiler` lifts native machine code into SSA-based AST structures, producing architecture-neutral Dart pseudocode and full-project source trees [ARCHITECTURE.md:36]().
- **Outputs & Integrations**: `internal/output` and `internal/render` generate JSONL schemas, SARIF 2.1.0 records, and HTML/DOT visual graphs [ARCHITECTURE.md:37]().

Sources: [README.md:57-104](), [ARCHITECTURE.md:1-38]()

## Supported Dart Versions and Architectures

AOTopsy provides explicit format modeling and version-specific parsing across a wide release spectrum:

- **Architectures**: Full support for **ARM64** (`internal/arch/arm64`) and **x86_64** (`internal/arch/x86`) instruction sets [README.md:23](), [ARCHITECTURE.md:22-23]().
- **Dart Versions**: Covers **Dart 2.10 through 3.13** (with 3.13.2 as the stable frontier), validated across a regression test corpus of 93 distinct sample builds [README.md:23]().

Sources: [README.md:23](), [ARCHITECTURE.md:69]()

## Core Capabilities and Accuracy Metrics

AOTopsy recovers structured metadata directly from binary artifacts while maintaining strict verification gates:

| Capability / Metric | Value / Description |
|---------------------|---------------------|
| **Function Names** | Original Dart function names mapped via snapshot tables and ELF symbol tables [README.md:15]() |
| **Class Structures** | Field names, byte offsets, and inheritance chains [README.md:16]() |
| **Call Graphs** | Direct (`BL`) and indirect (`BLR`/dispatch) call edges with provenance [README.md:17]() |
| **String References** | Object pool string literal mappings per function [README.md:18]() |
| **Behavioral Signals** | Keyword and heuristic classifiers for security-relevant patterns (crypto, networking, webview) [README.md:19]() |
| **Pseudocode Generation** | Architecture-neutral decompiled output from ARM64 or x86_64 machine code [README.md:20]() |
| **Name-Recovery Agreement** | **90.2%** overall agreement against external ELF `.symtab` ground truth across 44 reference builds [README.md:32]() |
| **Decompiler Validity** | **100%** valid Dart syntax compliance on test quality corpuses (`TestDecompileQualityCorpus`) [README.md:33]() |
| **Fabrication Rate** | **0%** (strict anti-guessing rules: unknown symbols and types render explicitly as `indirectCall`, `<unknown>`, or `dynamic`) [README.md:34]() |

Sources: [README.md:11-44]()

## Pipeline Execution Overview

```mermaid
flowchart LR
    subgraph FrontHalf["Shared Front Half"]
        A["internal/elfx"] --> B["internal/snapshot"]
        B --> C["internal/cluster"]
    end
    subgraph Backends["Backends"]
        C --> D1["internal/disasm (ARM64)"]
        C --> D2["internal/disasm (x86_64)"]
        D1 --> E1["internal/signal"]
        D2 --> E2["internal/signal"]
    end
    subgraph Decompiler["Decompiler Engine"]
        C --> G["internal/decompiler"]
        G --> H["Pseudocode Emission"]
    end
```
Sources: [README.md:83-103]()

## Child Pages

For more detailed technical documentation, consult the child pages:
- **1.1 Getting Started and Installation**: Building via the `Makefile`, binary installation paths (`~/.aotopsy`), Ghidra/IDA asset layouts, and GoReleaser artifacts [CHANGELOG.md:19-38]().
- **1.2 Analysis Pipeline Walkthrough**: End-to-end flow from ELF ingestion through the 10-step `LoadSnapshot` loader and processing stages in `internal/analysis` [ARCHITECTURE.md:43-54]().
- **1.3 Project History and Roadmap**: Version progression, the `1.3-1.6` modularization refactoring cycle, known hard AOT limitations, and contributor conventions [CHANGELOG.md:8-112]().

Sources: [CHANGELOG.md:8-112](), [README.md:45-56](), [ARCHITECTURE.md:41-101]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.goreleaser.yaml](.goreleaser.yaml)
- [Makefile](Makefile)

</details>



This page covers the build, installation, release packaging, and artifact management procedures for AOTopsy. It details how the `Makefile` compiles and deploys the binary and integration assets to `~/.aotopsy`, how cross-platform release artifacts are generated and signed using GoReleaser, and how workspace hygiene is maintained via `.gitignore`.

Sources: [Makefile:1-58](), [.goreleaser.yaml:1-82](), [.gitignore:1-102]()

---

## 1. Building and Local Installation (`Makefile`)

The local build and installation pipeline is managed by the root `Makefile` [Makefile:1-58](). It compiles the core command-line interface from `cmd/aotopsy` and packages auxiliary static analysis assets required for Ghidra and IDA Pro integrations.

### Build Targets

The default build target compiles the `aotopsy` executable into the repository root:
* `make build`: Executes `go build -o $(BINARY) ./cmd/aotopsy` [Makefile:5-6] where `BINARY` is defined as `aotopsy` [Makefile:3] (or root-level command dispatch via `cmd/aotopsy/main.go`).
* `make test`: Runs unit tests across command, internal package, and tool suites: `go test ./cmd/... ./internal/... ./tools/...` [Makefile:8-9].
* `make fuzz`: Executes fuzz targets for ELF container parsing and snapshot extraction [Makefile:11-14].

### Asset Installation Layout

The `make install` target coordinates building the binary and staging integration scripts into the user's home directory under `~/.aotopsy/` [Makefile:25-31]. It explicitly references two asset groups to ensure missing files cause build/install failures rather than expanding to empty globs [Makefile:15-24]:

1. **Ghidra Assets (`GHIDRA_ASSETS`)**:
   * `ghidra_scripts/aotopsy_prescript.py` [Makefile:19]
   * `ghidra_scripts/aotopsy_apply.py` [Makefile:20]
   * `ghidra_scripts/AARCH64_dart.cspec` [Makefile:21]
2. **IDA Assets (`IDA_ASSETS`)**:
   * `ida_scripts/aotopsy_apply.py` [Makefile:23]

```mermaid
graph TD
    sub5[Code Entity Space: Makefile Targets]
    sub5 --> A["cmd/aotopsy"]
    sub5 --> B["ghidra_scripts/"]
    sub5 --> C["ida_scripts/s"]

    A -->|"go build"| D["BINARY: aotopsy"]
    B -->|"install -m 644"| E["GHIDRA_ASSETS"]
    C -->|"install -m 644"| F["IDA_ASSETS"]

    D -->|"install -m 755"| G["~/.aotopsy/bin/aotopsy"]
    E --> G1["~/.aotopsy/ghidra_scripts/"]
    F --> G2["~/.aotopsy/ida_scripts/"]

    style sub5 fill:none,stroke:none
```
*Sources: [Makefile:1-46]*

Upon installation, the Makefile checks if `aotopsy` is already present in the user's `PATH`. If not, it inspects existing shell profiles (preferring `~/.zshrc` over `~/.bashrc`) and prints commands to export `~/.aotopsy/bin` [Makefile:37-45].

Sources: [Makefile:1-46]

---

## 2. Release Artifacts and Automation (`.goreleaser.yaml`)

Automated multi-platform distribution is driven by GoReleaser v2 configuration in `.goreleaser.yaml` [.goreleaser.yaml:1] and triggered by pushing a git tag [.goreleaser.yaml:2].

### Build Matrix and Compiler Flags

The `builds` block defines a single compilation target ID `aotopsy` pointing to `./cmd/aotopsy` [.goreleaser.yaml:6-9]:
* **CGO**: Disabled (`CGO_ENABLED=0`) for static linking [.goreleaser.yaml:10-11].
* **OS/Arch Matrix**: Targets `linux`, `darwin`, and `windows` across `amd64` and `arm64` architectures [.goreleaser.yaml:12-13].
* **Flags & Linker Flags**: Applies `-trimpath` [.goreleaser.yaml:14-15] and strips debug symbols via `-s -w` [.goreleaser.yaml:17]. It injects version metadata into package variables:
  * `-X main.version={{ .Version }}` [.goreleaser.yaml:18]
  * `-X main.commit={{ .Commit }}` [.goreleaser.yaml:19]
  * `-X main.date={{ .Date }}` [.goreleaser.yaml:20]

### Archive Packaging and Code Signatures

The `archives` block packages binaries alongside documentation and integration assets into `.tar.gz` (or `.zip` for Windows) [.goreleaser.yaml:22-27] using the naming template `aotopsy_v{{ .Version }}_{{ .Os }}_{{ .Arch }}` [.goreleaser.yaml:28].

```mermaid
graph TD
    sub6[Code Entity Space: .goreleaser.yaml]
    sub6 --> H["builds: id=aotopsy"]
    
    H -->|"goos/goarch"| I["linux/darwin/windows x amd64/arm64"]
    I -->|"archives: default"| J["aotopsy_vVersion_Os_Arch"]
    
    J -->|"includes"| K["README.md, LICENSE, NOTICE"]
    J -->|"includes"| L["ghidra_scripts/*"]
    J -->|"includes"| M["ida_scripts/aotopsy_apply.py"]
    
    J -->|"checksum"| N["SHA256SUMS.txt"]
    N -->|"signs: cosign"| O["SHA256SUMS.txt.sigstore.json"]

    style sub6 fill:none,stroke:none
```
*Sources: [.goreleaser.yaml:6-65]*

Keyless code signing is performed via Sigstore (`cosign`) using GitHub Actions OIDC identity tokens, emitting a `.sigstore.json` signature bundle for the checksum manifest without storing long-lived private keys [.goreleaser.yaml:51-64].

Sources: [.goreleaser.yaml:1-83]

---

## 3. Build Outputs and `.gitignore` Management

The `.gitignore` file enforces workspace cleanliness by excluding transient build artifacts, temporary directories, IDE metadata, and compiled local utilities [.gitignore:1-103].

### Excluded Artifacts

* **Local Output Directories**: `scratch/`, `out/`, `samples/`, `libapp.aotopsy/`, `runtime_test/`, `docs/`, `dist/` [.gitignore:1-6, 96].
* **Root-Level Binaries**: Explicitly anchors patterns preventing the accumulation of compiled diagnostic tools in the source root (e.g., `/codealign`, `/aotopsy`, `/deflutter`, `/pooldiag`) [.gitignore:33-72].
* **Disassembly & Database Caches**: Core dump files, IDA Pro work databases (`*.idb`, `*.i64`, `*.id0-2`), and logs [.gitignore:11-25].

### Protected Assets

To preserve reproducibility and test integrity, certain files are explicitly guarded against wildcard exclusion:
* **Integration Scripts**: Script subdirectories like `ghidra_scripts/` and `ida_scripts/` are protected from root-level binary wildcards to ensure clean clones retain integration assets (addressing issue #17) [.gitignore:67-71].
* **Golden Test Records**: Records under `internal/analysis/testdata/golden/` are tracked in version control. Each golden record contains SHA-256 hashes of input binaries to guarantee validation gates fail if pipeline behavior drifts [.gitignore:87-93].

Sources: [.gitignore:1-103]

---

# Page: Analysis Pipeline Walkthrough

# Analysis Pipeline Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [METHODOLOGY.md](METHODOLOGY.md)
- [README.md](README.md)
- [internal/analysis/artifacts.go](internal/analysis/artifacts.go)
- [internal/analysis/coverage_census_test.go](internal/analysis/coverage_census_test.go)

</details>



This page details the end-to-end execution flow of AOTopsy, tracing raw `libapp.so` binary ingestion through ELF parsing, snapshot extraction, the 10-step `LoadSnapshot` loader sequence, cluster object census deserialization, architectural disassembly, type inference, and artifact emission within `internal/analysis`.

---

## 1. Ingestion and the `LoadContext` Entrypoint

The pipeline begins when an analysis target (`libapp.so`) is passed into the analysis package. The entrypoint orchestrator initializes an execution environment, wraps the binary container, and prepares symbol and region state via `LoadContext` [internal/analysis/coverage_census_test.go:36-42](). 

The ingestion phase performs validation on the ELF headers, locates the Dart snapshot payload segment embedded within the read-only data sections, detects the target Dart version profile, and builds the initial memory map before cluster processing occurs.

Title: Ingestion and Context Initialization Flow
```mermaid
flowchart TD
    A["libapp.so"] --> B["LoadContext"]
    B --> C["internal/elfx"]
    C --> D["SnapshotRegionExtraction"]
    D --> E["VersionDetection"]
    E --> F["LoadSnapshot10StepLoader"]

    classDef default fill:none,stroke:none;
```
Sources: [internal/analysis/coverage_census_test.go:36-42](), [README.md:63-79]()

---

## 2. The `LoadSnapshot` 10-Step Loader

Once the raw snapshot region is isolated from the ELF container, the core deserialization engine executes a strict 10-step initialization sequence. This sequence enforces deterministic binary parsing without relying on a running Dart VM or SDK runtime [README.md:57-59]().

| Step | Operation | Description |
| :--- | :--- | :--- |
| **1** | Magic & Header Validation | Verifies snapshot magic numbers and header structures. |
| **2** | Version & Build Profile Hash | Identifies Dart SDK version hashes and compilation flags. |
| **3** | Heap Base & Register Mapping | Establishes architecture-specific register roles (`THR`, `PP`, `HEAP_BASE`). |
| **4** | CID (Class ID) Table Parsing | Loads core and user class identifiers for type alignment. |
| **5** | Object Pool Slicing | Extracts constant, string, and dispatch pools. |
| **6** | Cluster Allocation (`cluster_alloc`) | Performs the first-pass object census across all clusters. |
| **7** | Cluster Filling (`cluster_fill`) | Resolves object fields, inheritance links, and references. |
| **8** | Code Image Slicing | Extracts raw machine instruction byte ranges and stubs. |
| **9** | PcDescriptors & Stack Maps | Decodes SLEB128 metadata, try-regions, and stack maps. |
| **10** | Symbol & Stub Resolution | Binds recovered boundaries to function entries and symbol maps. |

Title: Snapshot Loading 10-Step Sequence
```mermaid
flowchart LR
    A["Step1_Magic"] --> B["Step2_Version"]
    B --> C["Step3_Registers"]
    C --> D["Step4_CIDTable"]
    D --> E["Step5_ObjectPool"]
    E --> F["Step6_ClusterAlloc"]
    F --> G["Step7_ClusterFill"]
    G --> H["Step8_CodeImage"]
    H --> I["Step9_PcDescriptors"]
    I --> J["Step10_SymbolResolution"]

    classDef default fill:none,stroke:none;
```
Sources: [README.md:57-79](), [README.md:116-123]()

---

## 3. Disassembly, Type Inference, and Decompilation Bridges

After cluster deserialization and instruction table generation, the pipeline splits or merges depending on whether raw disassembly, call graph construction, or pseudocode lifting is requested [README.md:63-82]().

The pipeline maps raw machine instructions into architecture-independent intermediate representations (`FuncIR`) handled by the decompiler backend. Type inference propagates the type lattice across basic block boundaries to resolve indirect calls (`BLR`) and dispatch table receiver slots.

Title: Pipeline Execution Stages and Architecture Dispatch
```mermaid
flowchart TD
    A["LoadSnapshot"] --> B["ClusterDeserialization"]
    B --> C["InstructionsTableExtraction"]
    C --> D{"ArchitectureDispatcher"}
    D -->|"ARM64"| E["internal/disasm_ARM64"]
    D -->|"x86_64"| F["internal/disasm_x86"]
    E --> G["CFGConstruction"]
    F --> G
    G --> H["TypeTracking_internal/typetrack"]
    H --> I["DecompilerLifting_internal/decompiler"]

    classDef default fill:none,stroke:none;
```
Sources: [README.md:63-83](), [internal/analysis/coverage_census_test.go:36-45]()

---

## 4. Artifact Emission and External Integration

The final stage of the analysis pipeline formats and exports recovered structures to disk. This includes generating JSONL reporting schemas, SARIF summaries, dot graphs, and architecture-specific workspace helper scripts for external reverse engineering tools like Ghidra and IDA Pro [README.md:77-78]().

Artifact emission is managed by utility functions in `internal/analysis/artifacts.go`, which package prescripts and apply hooks into structured output directories [internal/analysis/artifacts.go:9-42]().

```go
// Example pattern for copying Ghidra integration assets during artifact emission
ghidraDir, err := CopyGhidraArtifacts(outDir)
```

Title: Artifact Emission and Integration Layout
```mermaid
flowchart TD
    A["AnalysisPipelineResults"] --> B["internal/analysis/CopyGhidraArtifacts"]
    A --> C["internal/analysis/CopyIDAArtifacts"]
    A --> D["JSONLAndSARIFReports"]
    B --> E["outDir/ghidra/aotopsy_apply.py"]
    C --> F["outDir/ida/aotopsy_apply.py"]
    D --> G["flutter_meta.json"]

    classDef default fill:none,stroke:none;
```
Sources: [internal/analysis/artifacts.go:9-71]()

---

# Page: Project History and Roadmap

# Project History and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [SECURITY.md](SECURITY.md)
- [WORKFLOW.md](WORKFLOW.md)

</details>



This page details the evolutionary trajectory of AOTopsy, focusing on the architectural refactors spanning versions 1.3 through 1.6, intrinsic compiler constraints ("hard AOT floors") inherent to Flutter AOT binaries (`libapp.so`), and strict engineering conventions for human contributors and automated coding agents.

---

## 1. Evolutionary Version History

AOTopsy's development timeline is characterized by a gradual shift from heuristic-based disassembly parsing to rigorous, snapshot-driven semantic reconstruction and SSA-based lifting.

### Key Release Milestones
* **v1.3 – v1.4 Era (Core Pipeline Stabilization):** Introduction of the unified 10-step `LoadSnapshot` loader (`internal/analysis`), base ELF parser (`internal/elfx`), and initial ARM64/x86_64 disassembler backends (`internal/disasm`). Establishment of type lattices in `internal/typetrack`.
* **v1.5.0 (September 2026):** Focused on eliminating false decompilation artifacts. Replaced naïve back-edge layout tests with a rigorous dominator tree analysis to accurately detect loops (dropping false `while (true)` wrappers from ~40% to <2% of functions) [CHANGELOG.md:96-104](). Implemented true object-pool-backed switch statement target resolution (`IndirectGotoInstr` offset arrays) [CHANGELOG.md:105-110](). Fixed stale register provenance bugs in x86_64 pool loads where unresolvable offsets previously preserved prior register states [CHANGELOG.md:65-74]().
* **v1.6.0 (September 2026):** Addressed integration asset distribution gaps. Refactored `make install` and GoReleaser pipelines to bundle mandatory Python analysis scripts (`ghidra_scripts/`, `ida_scripts/`) and architecture specification files (`AARCH64_dart.cspec`) into `$HOME/.aotopsy/` and release tarballs [CHANGELOG.md:10-38](). Added asset contract test coverage in `internal/analysis/integration_assets_test.go` [CHANGELOG.md:50-54]().

```mermaid
flowchart TD
    V13["v1.3-v1.4<br/>Core Pipeline & LoadSnapshot"] --> V15["v1.5.0<br/>Dominator-Based Loops & Switch Recovery"]
    V15 --> V16["v1.6.0<br/>Ghidra/IDA Asset Packaging & Hardening"]
    
    subgraph "Code Entity Traces"
        E1["internal/analysis/loadingunit.go"]
        E2["internal/decompiler/stmt"]
        E3["internal/analysis/integration_assets_test.go"]
    end
    
    V13 -.-> E1
    V15 -.-> E2
    V16 -.-> E3
```

Sources: [CHANGELOG.md:1-112](), [AGENTS.md:44-114]()

---

## 2. The 1.3–1.6 Modularization Refactor

To prevent monolithic spaghetti code and accommodate multi-architecture backends, AOTopsy underwent a major modularization refactor. Packages were split based on strict separation of concerns, isolating snapshot container extraction (`internal/elfx`, `internal/snapshot`), object graph decoding (`internal/cluster`), architecture decoding (`internal/arch/arm64`, `internal/arch/x86`), and SSA decompilation (`internal/decompiler`).

### Module-to-Code Mapping

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        CLI["CLI Command Dispatcher"]
        Pipeline["Analysis Pipeline"]
        Snapshot["Snapshot Deserialization"]
        TypeInf["Type Inference Engine"]
        Decomp["SSA Decompiler"]
    end

    subgraph "CodeEntitySpace"
        CMD["cmd/aotopsy/commands.go"]
        AN[internal/analysis/loadingunit.go]
        CLUST[internal/cluster/cluster_alloc.go]
        TT[internal/typetrack/lattice.go]
        DEC[internal/decompiler/lift.go]
    end

    CLI --> CMD
    Pipeline --> AN
    Snapshot --> CLUST
    TypeInf --> TT
    Decomp --> DEC
```

Sources: [AGENTS.md:44-114]()

---

## 3. Known Hard AOT Floors

Analysis of Dart/Flutter AOT binaries encounters fundamental information loss barriers enforced by the Flutter SDK compiler (`gen_snapshot`). AOTopsy designates these as **hard AOT floors** — boundaries beyond which static analysis cannot recover original source semantics without auxiliary metadata or dynamic instrumentation.

```mermaid
flowchart TD
    Binary["libapp.so ELF Container"] --> Floor{"Hard AOT Floor?"}
    
    Floor -->|Product Mode| P1["Stripped Symbols & Names"]
    Floor -->|DWARF Stack Traces| P2["Discarded Code Objects"]
    Floor -->|Instruction Dedup| P3["Merged Function Epilogues"]
    Floor -->|Pointer Compression| P4["32-bit Spliced Heap Offsets"]

    subgraph "Code Entity Mitigations"
        M1["internal/symbolmap"]
        M2["internal/cluster/fill_code.go"]
        M3["internal/disasm"]
        M4["internal/sdk"]
    end

    P1 -.-> M1
    P2 -.-> M2
    P3 -.-> M3
    P4 -.-> M4
```

### Compiler Flag Impacts
* **`product` mode:** Strips out assertion messages, mirrors, and descriptive runtime metadata, forcing reliance on raw class/field ID tables (`CID` tables).
* **`dwarf_stack_traces_mode`:** Discards large portions of `Code` object debug descriptions to shrink snapshot size [WORKFLOW.md:68](). AOTopsy recovers symbol identities via `internal/cluster/fill_code.go` structures, but `_debug refinfo` diagnostics will report lower object counts than unoptimized builds.
* **`dedup_instructions`:** Merges identical instruction sequences across functions, complicating control flow graph (CFG) edge attribution in `internal/disasm`.
* **Pointer Compression:** Enforces 32-bit tagged pointers offset from the heap base (`HEAP_BASE`), handled via architecture-specific register roles defined in `internal/sdk` and `internal/vmtables`.

Sources: [SECURITY.md:1-57](), [WORKFLOW.md:52-71]()

---

## 4. Contributor and Agent Conventions

Automated agents and human contributors interacting with the AOTopsy codebase must adhere to strict environmental, testing, and memory constraints.

### Operational Rules
1. **Never use `./...` in test commands:** Traversing the `runtime_test/` directory (containing thousands of non-Go files) causes slow execution stats and out-of-memory (OOM) failures [AGENTS.md:33-38](). Always target explicit package sets:
   ```bash
   go build ./cmd/... ./internal/... ./tools/...
   go test ./cmd/... ./internal/... ./tools/...
   ```
2. **Local Configuration via `AGENTS-local.md`:** Machine-specific paths, large sample binaries (`libapp.so`), and memory thresholds reside in `AGENTS-local.md`, which is intentionally git-ignored [AGENTS.md:3-12]().
3. **Memory Management:** Analysis pipelines are exceptionally memory-intensive. Never run the full analysis pipeline on massive real-world binaries (e.g., >120k function apps) without isolating the cluster-only harness (`clusterOnly` in `internal/analysis/loadingunit_test.go`) [AGENTS.md:16-30]().
4. **Sample Corpus Integration:** Sample-driven tests resolve inputs from `internal/samplecorpus`, which walks up to discover a local `samples/` directory [AGENTS.md:123-125](). Missing optional corpus directories result in silent test skips, whereas missing registered samples trigger hard test failures [AGENTS.md:133-142]().

Sources: [AGENTS.md:1-170]()

---

# Page: CLI Layer (cmd/aotopsy)

# CLI Layer (cmd/aotopsy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aotopsy/cmd_export_dart.go](cmd/aotopsy/cmd_export_dart.go)
- [cmd/aotopsy/commands.go](cmd/aotopsy/commands.go)
- [cmd/aotopsy/main.go](cmd/aotopsy/main.go)

</details>



The command-line interface (CLI) layer residing in `cmd/aotopsy/` serves as the primary orchestration and entry point for AOTopsy [cmd/aotopsy/main.go:1-80](). It processes command-line arguments, manages build metadata (`version`, `commit`, `date`) [cmd/aotopsy/main.go:11-15](), and dispatches requests through a unified command registry structure defined in `cmd/aotopsy/commands.go` [cmd/aotopsy/commands.go:9-80]().

The CLI design separates top-level analysis workflows from low-level debugging utilities. By registering commands into `primaryCommands` and `debugCommands` slices, the dispatcher avoids sprawling switch-case blocks, enabling clean extension of subcommand families [cmd/aotopsy/commands.go:31-80](). It also supports positional shortcut syntax (e.g., passing `libapp.so` directly as `aotopsy <libapp.so>`) to launch the full analysis pipeline immediately [cmd/aotopsy/main.go:57-65]().

Sources: [cmd/aotopsy/main.go:1-80](), [cmd/aotopsy/commands.go:9-80]()

---

### Command Dispatch Architecture

The diagram below illustrates how natural language user intents map to the code entities within `cmd/aotopsy/`.

```mermaid
graph TD
    User["User CLI Input"] --> Main["main() / cmd/aotopsy/main.go"]
    Main --> Check{"Command Type?"}
    
    Check -->|"-h / version"| VersionHelp["Print Usage or Version"]
    Check -->|"<libapp.so> or flag"| RunPipeline["cmdRun() / Core Pipeline"]
    Check -->| "Primary Subcommand" | PrimaryReg["findCommand(primaryCommands, cmd)"]
    Check -->| "_debug <subcmd>" | DebugReg["findCommand(debugCommands, cmd)"]

    PrimaryReg -->| "meta, doctor, etc." | CoreCmd["Command.Run() / Command.Special()"]
    DebugReg -->| "dump, decompile-native, etc." | DebugCmd["Command.Run() (Debug: true)"]
    CoreCmd -->| "export-dart" | ExportDart["cmdExportDart() / cmd_export_dart.go"]

    subclass DefaultStyle fill:none,stroke:#333,stroke-width:1px;
```
*Figure 2.1: Command Dispatch and Registry Routing Flow.*

Sources: [cmd/aotopsy/main.go:17-80](), [cmd/aotopsy/commands.go:31-90]()

---

## Subcommand Families Overview

The CLI layer exposes three primary operational tiers: core analysis and metadata generation commands, whole-project code export utilities, and internal diagnostic subcommands under `_debug`.

### Core Commands: run, signal, meta, doctor, find-libapp
The core command family handles standard analysis tasks such as executing the full ELF analysis pipeline, performing behavioural signal classification, generating metadata summaries (`flutter_meta.json`), running diagnostic environment scans, and locating Dart snapshot payloads within container applications (`find-libapp`). These commands establish common flag parsing conventions and output layouts.
- For details, see [Core Commands: run, signal, meta, doctor, find-libapp](#2.1).

Sources: [cmd/aotopsy/commands.go:31-36]()

### export-dart and Project Synthesis
The `export-dart` subcommand reconstructs complete, organized `.dart` source trees directly from binary snapshot metadata and decompiled intermediate representations [cmd/aotopsy/cmd_export_dart.go:17-27](). It maps code object references to their owning libraries, sanitizes identifiers [cmd/aotopsy/cmd_export_dart.go:178-186](), and emits structured class and method declarations [cmd/aotopsy/cmd_export_dart.go:189-209]().
- For details, see [export-dart and Project Synthesis](#2.2).

Sources: [cmd/aotopsy/cmd_export_dart.go:1-236](), [cmd/aotopsy/commands.go:46]()

### _debug Subcommands and Diagnostics
The `_debug` subcommand family exposes low-level inspection tools for developers and reverse engineers. These utilities include standalone native decompilation (`decompile-native`), cluster parsing, object pool dumping, string extraction, instruction tracing (`ffi-trace`), build fingerprinting, and call graph diffing.
- For details, see [_debug Subcommands and Diagnostics](#2.3).

Sources: [cmd/aotopsy/commands.go:60-80]()

---

### Natural Language to Code Entity Mapping

The following diagram links functional user requirements to their respective Go functions and files within the CLI layer.

```mermaid
graph LR
    NL_FullAnalysis["Full Analysis Pipeline"] --> CE_CmdRun["cmdRun() / main.go"]
    NL_ExportDart["Synthesize .dart Files"] --> CE_ExportDart["cmdExportDart() / cmd_export_dart.go"]
    NL_DebugTools["Internal Diagnostics"] --> CE_Debug["cmdDebug() / commands.go"]
    NL_Registry["Command Routing"] --> CE_Registry["findCommand() / commands.go"]
    NL_Metadata["Generate Meta JSON"] --> CE_Meta["cmdMeta() / commands.go"]

    subclass DefaultStyle fill:none,stroke:#333,stroke-width:1px;
```
*Figure 2.2: Mapping User Analysis Actions to Code Symbols.*

Sources: [cmd/aotopsy/main.go:57-75](), [cmd/aotopsy/commands.go:31-80](), [cmd/aotopsy/cmd_export_dart.go:17-20]()

---

# Page: Core Commands: run, signal, meta, doctor, find-libapp

# Core Commands: run, signal, meta, doctor, find-libapp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/aotopsy/main.go](cmd/aotopsy/main.go)

</details>



## Purpose and Scope

This section details the command-line interface (CLI) layer implemented in `cmd/aotopsy/` [cmd/aotopsy/main.go:1-92](), serving as the primary entry point for executing static analysis, diagnostics, and helper utilities against compiled Dart/Flutter AOT binaries (`libapp.so`). It covers command dispatching, flag parsing conventions, the mechanics of core subcommands (`run`, `signal`, `meta`, `doctor`, `find-libapp`), and the resulting output directory layout.

---

## Command Dispatcher and Registry

The command-line interface is driven by `main()` in `cmd/aotopsy/main.go`, which inspects command-line arguments to route execution either to primary registered subcommands or directly to the default whole-binary analysis pipeline.

```mermaid
flowchart TD
    A["os.Args"] --> B["main() cmd/aotopsy/main.go:17"]
    B --> C{"Command type?"}
    C -->|help / version| D["Print metadata / usage"]
    C -->|Registered command| E["findCommand(primaryCommands, cmd)<br/>cmd/aotopsy/main.go:39"]
    E --> F{"Has Special handler?"}
    F -->|Yes| G["c.Special(cmd, args)<br/>cmd/aotopsy/main.go:43"]
    F -->|No| H["c.Run(rest)<br/>cmd/aotopsy/main.go:48"]
    C -->|Positional libapp.so| I["resolvePositionalLib()<br/>cmd/aotopsy/main.go:58"]
    I --> J["cmdRun(os.Args[1:])<br/>cmd/aotopsy/main.go:59"]
    C -->|Flag prefix '-'| K["cmdRun(os.Args[1:])<br/>cmd/aotopsy/main.go:69"]
    C -->|Unknown| L["printPrimaryUsage()<br/>cmd/aotopsy/main.go:78"]

    subgraph "Code Entities"
        B
        E
        G
        H
        I
        J
        K
    end

    Sources: cmd/aotopsy/main.go:17-80
```

### Dispatch Logic
1. **Argument Check**: If fewer than two arguments are provided, `printPrimaryUsage()` is invoked [cmd/aotopsy/main.go:18-20]().
2. **Global Flags**: Intercepts help flags (`-h`, `--help`, `help`) and version flags (`-V`, `--version`, `version`) [cmd/aotopsy/main.go:27-36]().
3. **Primary Registry Lookup**: Queries `findCommand` against `primaryCommands` [cmd/aotopsy/main.go:39](). Dispatches to `.Special` or `.Run` handlers [cmd/aotopsy/main.go:41-49]().
4. **Implicit Run Fallback**: If the first argument is a valid file path on disk satisfying `resolvePositionalLib`, or if it starts with a flag prefix (`-`), execution falls back to `cmdRun` [cmd/aotopsy/main.go:57-75]().

Sources: [cmd/aotopsy/main.go:1-92]()

---

## The Primary Analysis Command (`run`)

The `run` command (or its implicit invocation via `./aotopsy libapp.so`) executes the full static analysis pipeline. 

### Flag Parsing Conventions
* `--lib <path>`: Explicitly specifies the path to target `libapp.so`.
* `--out <dir>`: Sets the target directory for artifact emission (JSONL records, metadata, pseudocode).
* Flags may precede or follow the positional library path; argument reordering is handled by `cmdRun` [cmd/aotopsy/main.go:67-75]().

### Pipeline Execution Flow
When executed, `run` orchestrates ELF container parsing, snapshot region extraction, version detection, cluster allocation and filling, instruction decoding, CFG reconstruction, type inference, and artifact generation as outlined in the high-level architecture [README.md:63-79]().

Sources: [README.md:45-79](), [cmd/aotopsy/main.go:57-75]()

---

## Diagnostic and Utility Subcommands

AOTopsy provides several targeted subcommands for granular inspection without running the full decompilation and analysis suite.

| Subcommand | Purpose | Key Outputs / Actions |
| :--- | :--- | :--- |
| `doctor` | Quick sanity and integrity check | Validates ELF headers, snapshot magic, version hash compatibility, and parsing prerequisites [README.md:50](). |
| `signal` | Behavioral classification | Scans function bodies and object pool string references against behavioral keyword classifiers (crypto, network, WebView, etc.). |
| `meta` | Metadata & structural export | Generates `flutter_meta.json`, exporting cluster censuses, class layouts, and field byte offsets. |
| `find-libapp` | Automated file discovery | Recursively scans directories or APK files to locate and verify target `libapp.so` binaries. |

```mermaid
flowchart LR
    subgraph "CLI Subcommands"
        A["doctor"] --> D1["Validate ELF & Snapshot Headers"]
        B["signal"] --> D2["Classify Behavioral Keywords"]
        C["meta"] --> D3["Export flutter_meta.json"]
        D["find-libapp"] --> D4["Scan APK or Directory for libapp.so"]
    end

    Sources: [README.md:45-56](), [cmd/aotopsy/main.go:39-55]()
```

Sources: [README.md:45-56](), [cmd/aotopsy/main.go:39-55]()

---

## Output Directory Layout

When an analysis command specifies an output directory via `--out` (defaulting to the current working directory or a dedicated workspace), AOTopsy writes structured analysis artifacts following a standard schema layout.

```mermaid
flowchart TD
    Root["--out Directory"] --> Meta["flutter_meta.json"]
    Root --> JSONL["JSONL Artifacts"]
    Root --> Code["Decomposed Source / Pseudocode"]
    
    JSONL --> Func["functions.jsonl"]
    JSONL --> Edges["call_edges.jsonl"]
    JSONL --> Strings["string_refs.jsonl"]
    JSONL --> Maps["stack_maps.jsonl"]
    JSONL --> Unres["unresolved_thr.jsonl"]

    Sources: [README.md:13-22]()
```

### Key Generated Files
* `flutter_meta.json`: Consolidated project metadata, Dart version, build profile, and class inheritance tables.
* `functions.jsonl`: Line-delimited JSON objects containing recovered function names, byte ranges, and ownership attributes.
* `call_edges.jsonl`: Direct and indirect call edge provenance records.
* `string_refs.jsonl`: Object pool string references mapped to referencing functions.
* `stack_maps.jsonl`: Compressed stack map and GC pointer map decodings.

Sources: [README.md:13-22]()

---

# Page: export-dart and Project Synthesis

# export-dart and Project Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aotopsy/cmd_export_dart.go](cmd/aotopsy/cmd_export_dart.go)
- [cmd/aotopsy/commands.go](cmd/aotopsy/commands.go)
- [internal/decompiler/project_synthesizer.go](internal/decompiler/project_synthesizer.go)
- [internal/decompiler/project_synthesizer_test.go](internal/decompiler/project_synthesizer_test.go)

</details>



## Purpose and Scope

The `export-dart` subcommand and its backing project synthesis engine reconstruct whole, structured `.dart` source trees from raw snapshot metadata, object pools, and decompiled Code IR. Rather than merely dumping isolated pseudocode functions, this subsystem correlates ELF code ranges with Dart class definitions, resolves library URIs, handles inheritance, mixins, and interfaces, and emits complete, syntactically valid `.dart` files grouped by package and module hierarchy.

Sources: `[cmd/aotopsy/cmd_export_dart.go:1-20]`, `[internal/decompiler/project_synthesizer.go:1-8]`

---

## Command Dispatch and Flag Convention

The top-level `export-dart` command is registered in the CLI command registry and executed via `cmdExportDart`. It accepts flags for target selection, filtering, and capping work volume.

The flag set parses the following options:
- `--lib` (`*libapp.so` path): Mandatory target ELF containing the Dart snapshot `[cmd/aotopsy/cmd_export_dart.go:22]()`.
- `--out` (output directory): Destination folder for synthesized source trees, defaulting to `decompiled_dart` `[cmd/aotopsy/cmd_export_dart.go:23]`, `[cmd/aotopsy/cmd_export_dart.go:43-45]()`.
- `--app-only`: Skips framework and SDK libraries (`dart:*` and `package:flutter*`) using resolved library URLs rather than name prefixes `[cmd/aotopsy/cmd_export_dart.go:24]`, `[cmd/aotopsy/cmd_export_dart.go:158-164]()`.
- `--filter`: Substring filter matching class or method names `[cmd/aotopsy/cmd_export_dart.go:25]`, `[cmd/aotopsy/cmd_export_dart.go:140-142]()`.
- `--max`: Maximum number of functions to decompile (default `500`, `0` for unlimited) `[cmd/aotopsy/cmd_export_dart.go:26]`, `[cmd/aotopsy/cmd_export_dart.go:127-129]()`.

Command registration links the user-facing string `"export-dart"` to `cmdExportDart` within `primaryCommands` `[cmd/aotopsy/commands.go:46-46]()`.

```mermaid
graph TD
    User["User CLI Input"] --> Dispatcher["cmd/aotopsy/commands.go: primaryCommands"]
    Dispatcher --> Handler["cmd/aotopsy/cmd_export_dart.go: cmdExportDart"]
    Handler --> Parser["flag.NewFlagSet: parse --lib, --out, --app-only, --filter, --max"]
    Parser --> ContextLoader["analysis.LoadContext(*libapp)"]

    subsources["Sources: [cmd/aotopsy/cmd_export_dart.go:20-50](), [cmd/aotopsy/commands.go:46-46]()"]
    style subsources fill:none,stroke:none
```

Sources: `[cmd/aotopsy/cmd_export_dart.go:20-50]`, `[cmd/aotopsy/commands.go:46-46]`

---

## Library Resolution and Code Owner Mapping

Once the analysis context is loaded, `export-dart` resolves the owning class and library URI for each code entry. It avoids heuristic name prefix matching by using `analysis.LibraryResolver` and `naming.ResolveCodeOwner` to map code references (`cluster.Code`) back to their defining library modules.

If patch classes are present in early Dart SDK cluster tables (`ctEarly`), the effective owner class reference is re-mapped using `effectiveOwnerClassRef` `[cmd/aotopsy/cmd_export_dart.go:74-82]()`. Methods that lack explicit library bindings fall back to a default application bucket (`package:app/app.dart`), while framework code is precisely filtered via `analysis.IsFrameworkLibraryURL` `[cmd/aotopsy/cmd_export_dart.go:148-164]()`.

```mermaid
graph TD
    CodeEntry["cluster.CodeEntry"] --> OwnerResolver["naming.ResolveCodeOwner"]
    OwnerResolver --> ClassRef["Effective Owner Class Ref"]
    ClassRef --> LibResolver["analysis.LibraryResolver.LibraryURLForClassRef"]
    LibResolver --> TargetLib["Library URI (e.g. package:app/main.dart)"]

    subsources["Sources: [cmd/aotopsy/cmd_export_dart.go:73-93]()"]
    style subsources fill:none,stroke:none
```

Sources: `[cmd/aotopsy/cmd_export_dart.go:73-93]`

---

## Project Synthesizer Data Structures

The project synthesizer model defines hierarchical entities in `internal/decompiler` that mirror Dart language constructs. These structures separate field, method, class, and library declarations.

- `FieldDecl`: Encapsulates field metadata including name, type, static/final modifiers, and optional default values `[internal/decompiler/project_synthesizer.go:9-16]()`.
- `MethodDecl`: Holds method signatures, return types, parameters, asynchronous flags, and raw body strings `[internal/decompiler/project_synthesizer.go:18-28]()`.
- `ClassDecl`: Represents a reconstructed class with superclasses, mixins, implemented interfaces, abstract flags, fields, and methods `[internal/decompiler/project_synthesizer.go:30-40]()`.
- `LibraryDecl`: Groups a collection of classes, top-level methods, and top-level fields under a unified module URL `[internal/decompiler/project_synthesizer.go:42-48]()`.

```mermaid
graph TD
    LibraryDecl["LibraryDecl (URL, TopLevelMethods, TopLevelFields)"] -->|Contains Map| ClassDecl["ClassDecl (Name, SuperClass, Mixins, Interfaces)"]
    ClassDecl -->|Contains Slice| FieldDecl["FieldDecl (Name, Type, IsStatic, IsFinal, Value)"]
    ClassDecl -->|Contains Slice| MethodDecl["MethodDecl (Name, ReturnType, Parameters, IsAsync, Body)"]

    subsources["Sources: [internal/decompiler/project_synthesizer.go:9-48]()"]
    style subsources fill:none,stroke:none
```

Sources: `[internal/decompiler/project_synthesizer.go:9-48]`

---

## Code Emitting and Nesting Preservation

Methods and classes are serialized to strings via `SynthesizeClass` and `SynthesizeLibrary` `[internal/decompiler/project_synthesizer.go:58-183]()`. To prevent formatting corruption in nested control flow blocks (such as `if`, `for`, and `try` statements), `writeReindentedBody` strips only the common leading indentation shared across non-empty lines while preserving relative nesting depth `[internal/decompiler/project_synthesizer.go:234-261]`.

Identifiers for methods and classes are sanitized via `strutil.SanitizeDartIdent` to strip compiler artifacts, mixin ampersands, and invalid constructor prefixes prior to emitter output `[cmd/aotopsy/cmd_export_dart.go:178-186]()`.

Sources: `[cmd/aotopsy/cmd_export_dart.go:178-186]`, `[internal/decompiler/project_synthesizer.go:58-261]`

---

# Page: _debug Subcommands and Diagnostics

# _debug Subcommands and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aotopsy/main.go](cmd/aotopsy/main.go)
- [internal/ffitrace/ffitrace.go](internal/ffitrace/ffitrace.go)
- [internal/fingerprint/fingerprint.go](internal/fingerprint/fingerprint.go)

</details>



## Purpose and Scope

The `_debug` command family serves as a suite of low-level diagnostic, inspection, and tracing utilities within Aotopsy. While primary commands like `run` and `export-dart` execute the standard end-to-end analysis pipeline, the `_debug` subcommands allow developers and reverse engineers to inspect individual internal layers—such as raw ELF notes, `dart:ffi` invocation patterns, object pools, thread layouts, and object graphs—without necessarily running a full whole-program decompile. 

This page details the implementation, data structures, safety bounds, and architectural roles of each subcommand in the `_debug` family.

---

## 1. Subcommand Catalog & Overview

The CLI entrypoint dispatches commands via `cmd/aotopsy/main.go` [cmd/aotopsy/main.go:39-55](). The `_debug` subcommands group specialized diagnostic routines into discrete utilities:

| Subcommand | Associated Package | Primary Responsibility |
| :--- | :--- | :--- |
| `fingerprint` | `internal/fingerprint` | Extracts ELF build-ids, target architectures, and Flutter/Dart version markers [internal/fingerprint/fingerprint.go:1-6](). |
| `ffitrace` | `internal/ffitrace` | Statically tracks `dart:ffi` usage, resolving `DynamicLibrary.open`/`lookup` literals and leaf call markers [internal/ffitrace/ffitrace.go:1-8](). |
| `decompile-native` | `internal/decompiler`, `internal/analysis` | Lifts and decompiles targeted native functions with strict cost and memory safety bounds. |
| `clusters` | `internal/cluster` | Enumerates and inspects object allocation clusters within the snapshot region. |
| `dump` | `internal/elfx`, `internal/snapshot` | Dumps raw structural regions, headers, or object bytes. |
| `objects` | `internal/cluster` | Performs object census and type distribution analysis. |
| `strings` | `internal/analysis` | Extracts and displays object pool string constants and reference tables. |
| `thr` | `internal/vmtables`, `internal/sdk` | Audits VM thread field offsets, register roles, and layout drift. |
| `graph` | `internal/render` | Emits call graphs, control flow graphs, or dependency networks. |
| `diff` | Differential Engine | Compares two snapshots or binaries for structural changes. |
| `dispatchtable` | `internal/snapshot` | Inspects virtual dispatch tables and receiver slot mappings. |

Sources: [cmd/aotopsy/main.go:39-55](), [internal/fingerprint/fingerprint.go:1-6](), [internal/ffitrace/ffitrace.go:1-8]()

---

## 2. Fingerprinting and Engine Marker Extraction

The `fingerprint` diagnostic (`internal/fingerprint`) identifies target architectures, build IDs, and engine versions from a native library (`libapp.so` or embedded Flutter binaries) without requiring full Dart snapshot parsing [internal/fingerprint/fingerprint.go:1-6]().

### Implementation Mechanics

1. **ELF Ingestion**: Opens the target file, reads its header using `debug/elf`, and classifies the machine type (e.g., `EM_AARCH64`, `EM_X86_64`) via `machineName` [internal/fingerprint/fingerprint.go:41-63]().
2. **Build-ID Parsing**: Hand-parses ELF note sections looking for `NT_GNU_BUILD_ID` (type 3, owner `"GNU"`) using native byte-order decoding to support both big-endian and little-endian binaries [internal/fingerprint/fingerprint.go:118-144]().
3. **Engine Version Scanning**: Reads the entire file buffer to scan for printable ASCII strings (minimum length 10) [internal/fingerprint/fingerprint.go:73-78](). It filters for substrings such as `"flutter engine"`, `"dart vm"`, `"dart sdk"`, and `"isolate snapshot"` to recover version strings with assigned confidence levels (`ConfidenceHigh`, `ConfidenceMedium`, `ConfidenceLow`) [internal/fingerprint/fingerprint.go:90-95]().

```mermaid
Title: "Fingerprint Data Flow"

graph TD
    A[ELF File Disk Path] --> B[os.Open & elf.NewFile]
    B --> C[extractBuildID]
    B --> D[extractEngineMarkers]
    C --> E[parseBuildIDNotes]
    D --> F[asciiStrings Scan]
    E --> G[Report Construction]
    F --> H[firstSemverFromMarkers]
    H --> G
    G --> I[JSON Report Output]
```

Sources: [internal/fingerprint/fingerprint.go:1-209]()

---

## 3. Static FFI Tracing (`ffitrace`)

The `ffitrace` subcommand (`internal/ffitrace`) performs static analysis of Dart AOT code to identify `dart:ffi` usage [internal/ffitrace/ffitrace.go:1-8](). It operates via two complementary detectors:

1. **Dynamic Library Resolution (`findDynamicLibraryCalls`)**: Scans basic blocks for direct calls to `dart:ffi` methods (`DynamicLibrary.open`, `lookup`, `lookupFunction`) and pairs them with the nearest preceding object pool string literal in the same basic block (`OpLoadPool`) [internal/ffitrace/ffitrace.go:127-140]().
2. **Leaf Call Markers**: Inspects emitted pseudocode for `ffi_call(` markers generated by `internal/decompiler` when a register carries a `vm_tag` sentinel [internal/ffitrace/ffitrace.go:106-115]().

### Cost Bounding and Memory Safety

Because real-world Flutter applications contain thousands of functions, unbounded analysis of `libapp.so` can exhaust host memory. `ffitrace` enforces strict resource controls via `Options`:
- **`MaxScan`**: Caps the number of processed functions (defaulting to 500) [internal/ffitrace/ffitrace.go:50-55]().
- **`AllowUnbounded`**: Explicit opt-in for scanning all functions, noting that memory consumption can scale past 5GB on large binaries [internal/ffitrace/ffitrace.go:56-63]().
- **Hardening**: Automatically applies periodic garbage collection (`GcEveryN: 100`) and concurrency caps during execution [internal/ffitrace/ffitrace.go:96-101]().

```mermaid
Title: "FFI Trace Execution Flow"

graph TD
    A[AnalysisContext Input] --> B[ScanFuncs with ScanOptions]
    B --> C[findDynamicLibraryCalls]
    B --> D[EmitPseudocode Analysis]
    C --> E[Check OpLoadPool String Literals]
    D --> F[Check FFICallMarker string]
    E --> G[Compile Finding Records]
    F --> G
    G --> H[Return Trace Findings & Scanned Count]
```

Sources: [internal/ffitrace/ffitrace.go:1-118]()

---

## 4. Diagnostic Execution and Dispatch Architecture

The execution of any `_debug` subcommand proceeds through the primary CLI command dispatcher defined in `cmd/aotopsy/main.go`. Arguments are parsed, verified, and dispatched to corresponding internal analysis routines.

```mermaid
Title: "CLI Dispatch to Diagnostic Subsystems"

graph TD
    A[os.Args Entrypoint] --> B{Command Match}
    B -->|help / -h| C[printPrimaryUsage]
    B -->|version / -V| D[Print Version & Build Metadata]
    B -->|Primary Command| E[findCommand Registry]
    B -->|libapp.so Path| F[cmdRun Analysis Pipeline]
    E --> G[Diagnostic Subcommands]
    G --> H[internal/fingerprint.Run]
    G --> I[internal/ffitrace.Trace]
    G --> J[internal/analysis.ScanFuncs]
```

Sources: [cmd/aotopsy/main.go:17-80](), [internal/fingerprint/fingerprint.go:41-41](), [internal/ffitrace/ffitrace.go:94-94]()

---

## Sources
- [cmd/aotopsy/main.go]()
- [internal/fingerprint/fingerprint.go]()
- [internal/ffitrace/ffitrace.go]()

---

# Page: Snapshot Parsing Front-End

# Snapshot Parsing Front-End

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/fill.go](internal/cluster/fill.go)
- [internal/cluster/funckind_sdk_test.go](internal/cluster/funckind_sdk_test.go)
- [internal/cluster/instancefill_test.go](internal/cluster/instancefill_test.go)
- [internal/snapshot/version.go](internal/snapshot/version.go)

</details>



## Purpose and Scope

The Snapshot Parsing Front-End is responsible for ingesting raw `libapp.so` ELF containers, extracting snapshot regions, identifying the target Dart version and build configuration, and parsing the complex clustered object graph. It bridges the gap between binary artifacts on disk and structured internal Go representations of Dart classes, functions, code objects, and object pools. 

For deep technical dives into individual phases, refer to the child sections linked below:
- [ELF and Snapshot Extraction](#3.1)
- [Cluster Deserialization (alloc and fill)](#3.2)
- [Code Image, PC Descriptors and Stack Maps](#3.3)
- [VM Ground Truth: sdk, vmtables, thraudit](#3.4)

```mermaid
graph TD
    A["libapp.so ELF"] --> B["internal/elfx"]
    B --> C["Snapshot Region Extraction"]
    C --> D["snapshot.VersionProfile"]
    D --> E["Cluster Deserialization internal/cluster"]
    E --> F["Object Graph & Code Images"]

    subclass A,B,C,D,E,F nodeStyle
```
*Sources: `internal/snapshot/version.go:15-107`*, `internal/cluster/fill.go:15-73`

---

## 3.1 ELF and Snapshot Extraction

The front-end begins by parsing the ELF container using `internal/elfx` to locate embedded AOT snapshot segments and symbol tables. It extracts the raw snapshot byte stream and detects the Dart version, pointer compression state, and build modes (`BuildProduct`, `BuildRelease`, `BuildDebug`) via `snapshot.VersionProfile` and features string analysis.

For complete details on symbol extraction, section carving, version profiles, and fuzz targets, see [ELF and Snapshot Extraction](#3.1).

*Sources: `internal/snapshot/version.go:15-107`*

---

## 3.2 Cluster Deserialization (alloc and fill)

Object deserialization operates in a strict two-phase census: allocation (`cluster_alloc`) followed by filling (`fillspec` and individual `fill_*` handlers). The front-end parses metadata for classes, functions, instances, pools, strings, and references, mapping raw binary layouts onto structures like `NamedObject` and `FuncTypeInfo`.

```mermaid
graph TD
    G["snapshot.VersionProfile"] --> H["cluster_alloc Phase"]
    H --> I["Fill Phase internal/cluster/fill.go"]
    I --> J["NamedObject & FuncTypeInfo"]
    I --> K["readFillInstance internal/cluster/instancefill_test.go"]

    subclass G,H,I,J,K nodeStyle
```
*Sources: `internal/cluster/fill.go:15-73`*, `internal/cluster/instancefill_test.go:32-80`

For instance fields, unboxed layouts, and class-cluster bitmap associations, see [Cluster Deserialization (alloc and fill)](#3.2).

*Sources: `internal/cluster/fill.go:15-73`*, `internal/cluster/instancefill_test.go:32-80`

---

## 3.3 Code Image, PC Descriptors and Stack Maps

Beyond heap objects, the snapshot contains native code instructions and metadata tables. The front-end slices `CodeImage` structures, extracts instruction tables, decodes `PcDescriptors` via SLEB128, and processes try regions, `CompressedStackMaps`, code source maps, dispatch tables, and receiver slots.

For details on instruction slicing, PC mapping, and stack map decoders, see [Code Image, PC Descriptors and Stack Maps](#3.3).

*Sources: `internal/cluster/fill.go:1-73`*

---

## 3.4 VM Ground Truth: sdk, vmtables, thraudit

To interact correctly with Dart VM execution structures, the front-end relies on `internal/sdk` for register roles and VM predicates, and `internal/vmtables` for versioned `Thread` field offsets, stub names, and dispatch orderings. Thread layout drift is continually audited via extraction tooling like `tools/extract_thr.go`.

For offset tables, stub definitions, and drift-auditing tooling, see [VM Ground Truth: sdk, vmtables, thraudit](#3.4).

*Sources: `internal/snapshot/version.go:36-65`*

---

# Page: ELF and Snapshot Extraction

# ELF and Snapshot Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/elfx/funcsyms.go](internal/elfx/funcsyms.go)
- [internal/snapshot/fuzz_test.go](internal/snapshot/fuzz_test.go)
- [internal/snapshot/version.go](internal/snapshot/version.go)

</details>



## Purpose and Scope
This page documents the front-end ingestion layer of AOTopsy, specifically how raw Flutter application binaries (`libapp.so`) are parsed as ELF containers via `internal/elfx`, and how Dart AOT snapshots are extracted, header-parsed, and configured for specific SDK versions and build profiles via `internal/snapshot`. It also covers defensive input handling through robust fuzz targets.

---

## 1. ELF Container and Symbol Extraction (`internal/elfx`)

AOTopsy ingests untrusted compiled Flutter AOT binaries (`libapp.so`). The `internal/elfx` package handles standard ELF traversal, section isolation, and symbol table extraction. 

While `.dynsym` typically exposes only the core snapshot blobs, static symbol tables (`.symtab`) may contain function symbols (`STT_FUNC`) depending on whether the binary was fully stripped. AOTopsy treats `.symtab` extraction as a strictly controlled **last resort** [internal/elfx/funcsyms.go:12-16] to name VM and isolate stubs whose Code objects have null owners (e.g., internal stubs like `stub CheckIsolateFieldAccess`) [internal/elfx/funcsyms.go:17-19]. 

```mermaid
graph TD
  A["libapp.so"] --> B["elfx.File"]
  B --> C["ELF .dynsym (Snapshot Blobs)"]
  B --> D["ELF .symtab (.symtab FUNC symbols)"]
  D --> E["internal/elfx/funcsyms.go:FuncSymbols()"]
  E --> F["Fallback: VM/Isolate Stubs (Null Owners)"]

  sub-graph "Code Entity Space"
  B
  E
  end
```
**Sources:** `internal/elfx/funcsyms.go:25-48`

---

## 2. Snapshot Header Parsing and Fuzz Targets (`internal/snapshot`)

Once snapshot regions are carved from the ELF, `internal/snapshot` processes the clustered snapshot headers and instruction sections. Because AOTopsy accepts untrusted inputs, parsers must handle malformed data gracefully without panicking [internal/snapshot/fuzz_test.go:5-7].

The package defines Go native fuzz targets in `internal/snapshot/fuzz_test.go` to test boundary conditions:
* `FuzzParseImageHeader`: Feeds arbitrary byte arrays into `ParseImageHeader(data)` ensuring format errors are returned instead of panicking [internal/snapshot/fuzz_test.go:8-16].
* `FuzzParseInstructionsSection`: Fuzzes both the binary payload slice and the `offset` parameter passed to `ParseInstructionsSection(data, offset)` to prevent out-of-bounds index panics under attacker control [internal/snapshot/fuzz_test.go:18-27].

```mermaid
graph TD
  A["Arbitrary Byte Stream"] --> B["FuzzParseImageHeader internal/snapshot/fuzz_test.go:8"]
  A --> C["Byte Stream + Offset internal/snapshot/fuzz_test.go:20"]
  B --> D["ParseImageHeader() -> (Header, error)"]
  C --> E["ParseInstructionsSection() -> ([]byte, error)"]

  sub-graph "Code Entity Space"
  B
  C
  D
  E
  end
```
**Sources:** `internal/snapshot/fuzz_test.go:5-27`

---

## 3. Dart Version and Build Profile Detection (`internal/snapshot/version.go`)

Different Dart SDK versions alter cluster tag encoding schemes, object pool formats, header lengths, and pointer compression models. The `VersionProfile` and `BuildMode` types in `internal/snapshot/version.go` encapsulate these variations.

### Tag Styles and Build Modes
* **`TagStyle`**: Controls how cluster tags are encoded across distinct Dart version eras [internal/snapshot/version.go:16-34]:
  * `TagStyleCidShift1`: Used in Dart 2.14.0 through 3.2.5 (`(cid << 1) | canonical`) [internal/snapshot/version.go:19-22].
  * `TagStyleObjectHeader`: Used in Dart 3.4.3+ (`ClassIdTag::encode(cid) | CanonicalBit | ImmutableBit`) [internal/snapshot/version.go:24-27].
  * `TagStyleCidInt32`: Used in Dart 2.10–2.13 (raw 32-bit CID) [internal/snapshot/version.go:29-33].
* **`BuildMode`**: Mirrors the feature tokens written by `Dart::FeaturesString` (`runtime/vm/dart.cc`) [internal/snapshot/version.go:36-65]:
  * `BuildProduct`: corresponds to `product` (fully supported mode where `THR` offsets map to `defined(PRODUCT)` configurations) [internal/snapshot/version.go:52-57].
  * `BuildRelease`: corresponds to profile/release builds [internal/snapshot/version.go:59-61].
  * `BuildDebug`: corresponds to `debug` builds [internal/snapshot/version.go:63-65].

```mermaid
graph TD
  A["Features String / SDK Version"] --> B["internal/snapshot/version.go:BuildMode"]
  A --> C["internal/snapshot/version.go:TagStyle"]
  B --> D["BuildProduct / BuildRelease / BuildDebug"]
  C --> E["TagStyleCidShift1 / TagStyleObjectHeader / TagStyleCidInt32"]
  D --> F["VersionProfile Struct"]
  E --> F

  sub-graph "Code Entity Space"
  B
  C
  F
  end
```
**Sources:** `internal/snapshot/version.go:16-140`

---

# Page: Cluster Deserialization (alloc and fill)

# Cluster Deserialization (alloc and fill)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/fill.go](internal/cluster/fill.go)
- [internal/cluster/funckind.go](internal/cluster/funckind.go)
- [internal/cluster/funckind_sdk_test.go](internal/cluster/funckind_sdk_test.go)
- [internal/cluster/fuzz_test.go](internal/cluster/fuzz_test.go)
- [internal/cluster/instancefill_test.go](internal/cluster/instancefill_test.go)
- [internal/decompiler/call.go](internal/decompiler/call.go)
- [internal/decompiler/emit.go](internal/decompiler/emit.go)

</details>



## Purpose and Scope

This page details the two-phase object census and deserialization engine for Dart AOT snapshots within `aotopsy`. The engine processes serialized object graphs from `libapp.so` container regions. Deserialization operates via a strict two-phase pipeline: 
1. **Allocation Phase (`cluster_alloc`)**: Registers cluster metadata, reserves object IDs (CIDs), and establishes the global reference table size.
2. **Fill Phase (`fillspec` and `fill_*` handlers)**: Populates object fields, decodes unboxed scalar bitmaps, reconstructs class/function hierarchies, and unpacks pools, strings, and object references.

```mermaid
graph TD
    A["SnapshotBinary"] --> B["ClusterAllocPhase"]
    B --> C["ClusterMetaRegistry"]
    C --> D["FillPhase"]
    D --> E["fill_class"]
    D --> F["fill_function"]
    D --> G["fill_instance"]
    D --> H["fill_string"]
    D --> I["fill_pool"]
    
    subclass A,B,C,D,E,F,G,H,I plain;
```
*Sources: [internal/cluster/fill.go:1-10](), [internal/cluster/instancefill_test.go:51-64]()*

---

## 1. Two-Phase Object Census Architecture

AOT snapshots store heap objects in compressed clusters. Aotopsy isolates the creation of object shells from their payload decoding to resolve forward references safely across cluster boundaries.

- **Phase 1 (`cluster_alloc`)**: Reads cluster headers, object counts, starting reference IDs, and size descriptors (`NextFieldOffsetInWords`), registering them into a global cluster map (`ClusterMeta`).
- **Phase 2 (`fillspec`)**: Iterates through each cluster type, invoking specific deserialization callbacks (`fill_*`) based on the cluster's serialization ID and the target Dart SDK version profile.

```mermaid
graph LR
    subclassCode["Code Entity Space"]
    subclassCode --> Alloc["cluster_alloc()"]
    subclassCode --> Meta["ClusterMeta"]
    subclassCode --> Fill["fill_* Handlers"]
    subclassCode --> Stream["dartfmt.NewStream()"]

    Alloc -->|"Reserves CIDs & StartRef"| Meta
    Meta -->|"Dispatches Fillspec"| Fill
    Fill -->|"Reads Byte Streams"| Stream
```
*Sources: [internal/cluster/fill.go:58-73](), [internal/cluster/instancefill_test.go:58-64]()*

Sources: `internal/cluster/fill.go`, `internal/cluster/instancefill_test.go`

---

## 2. Class and Function Fill Handlers

Function and class metadata extraction requires robust parsing of compressed bitfields and version-dependent SDK layouts. 

### NamedObject and FuncTypeInfo
- **`NamedObject`**: Extracted from the fill section, holding parameters like `CID`, `RefID`, `NameRefID`, `OwnerRefID`, `SignatureRefID`, `DataRefID`, and `CodeIndex` [internal/cluster/fill.go:15-33](). It tracks arity metrics (`NumFixedParams`, `NumOptionalParams`), static modifiers (`IsStatic`), normalized function kinds (`FuncKind`), and suspendable state (`IsSuspendable`) [internal/cluster/fill.go:35-73]().
- **`FuncTypeInfo`**: Captures parameter counts (`NumFixed`, `NumOptional`, `HasImplicit`, `HasNamedOptional`), alongside reference IDs for parameter types, type parameters, result types, and named parameter name arrays [internal/cluster/fill.go:75-143]().

Sources: `internal/cluster/fill.go`

---

## 3. Instance and Primitive Fill Handlers

Instance deserialization (`readFillInstance`) manages object header words, unboxed field bitmaps, and compressed or uncompressed memory representations.

- **Unboxed Fields Bitmap**: Unboxed fields bypass object reference redirection and require double 32-bit reads per word (`kNumRead32PerWord = 2`) [internal/cluster/instancefill_test.go:32-43](). The bitmap index logic scales conditionally based on whether pointers are compressed (`CompressedPointers`) [internal/cluster/instancefill_test.go:11-18]().
- **Version 2.10 Handling**: In older SDK snapshots (e.g., Dart 2.10.0), Instance clusters do not carry an independent unboxed fields bitmap; instead, the bitmap is retrieved directly from the Class cluster's fill map for the specific class ID [internal/cluster/instancefill_test.go:115-144]().

```mermaid
graph TD
    RI["readFillInstance"] --> CheckVersion["Check VersionProfile"]
    CheckVersion -->|Dart 2.10.0| GetClassBitmap["Lookup Bitmap in Class Cluster Map"]
    CheckVersion -->|Dart >= 2.12| ReadStreamBitmap["Read Unsigned Bitmap from Stream"]
    GetClassBitmap --> ReadFields["Decode Boxed/Unboxed Slots"]
    ReadStreamBitmap --> ReadFields
    ReadFields --> UnboxedCheck{"Is Field Unboxed?"}
    UnboxedCheck -->|Yes| TwoReads["Read Two 32-bit Words (lo/hi)"]
    UnboxedCheck -->|No| SingleRef["Read Single Object Reference"]
```
*Sources: [internal/cluster/instancefill_test.go:32-76](), [internal/cluster/instancefill_test.go:115-144]()*

Sources: `internal/cluster/instancefill_test.go`

---

## 4. Function Kind Normalization and SDK Version Profiles

Untagged function kinds (`UntaggedFunction::Kind`) drift across Dart versions due to enum additions (such as `RecordFieldGetter` in Dart 2.19) and the deprecation of older kinds (such as `SignatureFunction` in Dart 2.10) [internal/cluster/funckind.go:5-40]().

- **Canonicalization**: Aotopsy maps raw version-dependent ordinals to version-independent canonical `FunctionKind` constants via `funcKindLayouts` [internal/cluster/funckind.go:55-104]().
- **Mask Width Validation**: Ensures correct bitmask sizing per version (e.g., `0x1F` for 5-bit fields vs `0x0F` for 4-bit fields) to prevent `RecognizedBits` leakage from corrupting function kind identification [internal/cluster/funckind.go:100-135]().

Sources: `internal/cluster/funckind.go`, `internal/cluster/funckind_sdk_test.go`

---

## 5. Fuzzing, Robustness, and Testing

To protect against malformed snapshot containers or malicious inputs during static analysis, core parsing routines are continuously hardened with fuzz targets and regression tests.

- **Fuzz Targets**: `FuzzDecodeCodeSourceMap` and `FuzzDecodePcDescriptors` validate that bytecode interpreters and variable-length integer (SLEB128/ULEB128) decoders terminate safely with descriptive errors rather than panicking or hanging on truncated payloads [internal/cluster/fuzz_test.go:5-27]().
- **SDK Drift Testing**: `TestFunctionKindLayoutsMatchSDK` dynamically validates raw function kind tables against upstream `runtime/vm/raw_object.h` declarations [internal/cluster/funckind_sdk_test.go:13-78]().

Sources: `internal/cluster/fuzz_test.go`, `internal/cluster/funckind_sdk_test.go`

---

# Page: Code Image, PC Descriptors and Stack Maps

# Code Image, PC Descriptors and Stack Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/dispatchtable.go](internal/cluster/dispatchtable.go)
- [internal/cluster/pcdescriptors.go](internal/cluster/pcdescriptors.go)
- [internal/decompiler/lift.go](internal/decompiler/lift.go)

</details>



This page details how Aotopsy parses, extracts, and decodes raw code images, PC descriptors, exception/try regions, compressed stack maps, and dispatch tables from Dart AOT snapshots (`libapp.so`). These data structures bridge raw machine instructions to structured high-level metadata needed for disassembly, CFG construction, exception handling reconstruction, and polymorphic dispatch analysis.

---

### 1. CodeImage Slicing and Instruction Table

AOT snapshots store compiled Dart machine code either inside ELF text sections (`.text`) or embedded within code serialization clusters. Aotopsy slices these contiguous memory regions into distinct executable code objects and indexes them via instruction tables.

The code image slicing process isolates the payload of individual `Code` objects. Under compressed pointer architectures, object headers and raw machine code blocks are aligned and tracked using explicit offsets retrieved during cluster deserialization. 

Sources: [internal/cluster/pcdescriptors.go:1-199](), [internal/decompiler/lift.go:1-157]()

---

### 2. PcDescriptors and SLEB128 Decoding

A `Code` object's `PcDescriptors` structure is the primary mechanism recording which exception handler or try block is active at any given program counter (PC) offset [internal/cluster/pcdescriptors.go:11-16()]. While `ExceptionHandlers` records handler entry points and flags, it lacks protected ranges, making try/catch region recovery entirely dependent on `PcDescriptors`.

#### Decoding Mechanism
`PcDescriptors` payloads are encoded using Signed Little Endian Base 128 (`SLEB128`) variable-length integers. Aotopsy implements `readSLEB128` to decode 7 payload bits per byte with sign extension from the final byte's sign bit [internal/cluster/pcdescriptors.go:83-116()].

```mermaid
graph TD
    A["RawBytes"] --> B["readSLEB128"]
    B --> C["KindAndMetadata"]
    B --> D["PCOffsetDelta"]
    C --> E["decodeKindAndMetadata"]
    E --> F["PcDescriptorKind"]
    E --> G["TryIndex"]
    E --> H["YieldIndex"]
    D --> I["AccumulatedPC"]
    F --> J["PcDescriptorEntry"]
    G --> J
    H --> J
    I --> J

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 1: Data flow for `DecodePcDescriptors` mapping raw byte streams to structured `PcDescriptorEntry` instances.*

Each entry in the descriptor stream consists of a packed `kind_and_metadata` value followed by a delta-encoded `pc_offset` [internal/cluster/pcdescriptors.go:133-144()]:

```go
// DecodePcDescriptors decodes a PcDescriptors payload stream.
func DecodePcDescriptors(payload []byte) ([]PcDescriptorEntry, error) { ... }
```
*[internal/cluster/pcdescriptors.go:133-173]()*.

The `kind_and_metadata` field packs the descriptor kind, the `TryIndex` (biased by `+1`, where `0` decodes to `InvalidTryIndex` i.e., `-1`), and the `YieldIndex` [internal/cluster/pcdescriptors.go:120-131()].

Sources: [internal/cluster/pcdescriptors.go:1-199]()

---

### 3. CompressedStackMaps and Code Source Maps

AOT snapshots compress stack maps to conserve space while retaining precise GC safepoint and reference liveness information. 

- **Safepoints**: Stack maps indicate which stack slots and registers contain GC-trackable object references at specific PC offsets.
- **Source Maps**: Correlate instruction offsets back to token positions and source lines, used during symbol recovery and artifact emission.

During lifting (`LiftState`), register allocations and stack slots (`Locals`) are tracked across basic blocks. Frame-relative byte offsets map directly to local variable names, ensuring persistent visibility across control-flow branches [internal/decompiler/lift.go:17-48()].

```mermaid
graph TD
    A["LiftState"] --> B["Regs"]
    A --> C["Locals"]
    A --> D["RegClass"]
    A --> E["Spills"]
    C --> F["FrameOffsetN"]
    B --> G["NullRegCache"]
    E --> H["TemporaryEmission"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Figure 2: Structure of `LiftState` tracking symbolic execution state and local stack variables.*

Sources: [internal/decompiler/lift.go:1-157]()

---

### 4. Dispatch Tables and Receiver Slots

For megamorphic and polymorphic instance dispatches (`class_id + selector_offset` $\to$ call target), Dart AOT utilizes a global `DispatchTable`. Because instruction streams lack explicit names for these targets, Aotopsy parses the dispatch table directly from the isolate snapshot's roots section [internal/cluster/dispatchtable.go:35-40()].

#### Dispatch Table Parsing
`ParseDispatchTable` replays the snapshot roots deserialization sequence, reading ObjectStore fields, initial field tables, and the RLE-encoded dispatch table [internal/cluster/dispatchtable.go:66-88()]:

```go
func ParseDispatchTable(data []byte, result *Result, profile *snapshot.VersionProfile, table *InstructionsTable) ([]DispatchTableEntry, error) { ... }
```
*[internal/cluster/dispatchtable.go:89-93]*.

Entries are classified into three distinct categories via `DispatchTableEntryKind`:
1. `DispatchNull`: Points to the null-error stub (no override for class+selector).
2. `DispatchCode`: Points directly to a real `Code` object or function index.
3. `DispatchStub`: Points to a shared VM internal stub slot in the `InstructionsTable` [internal/cluster/dispatchtable.go:14-33()].

Sources: [internal/cluster/dispatchtable.go:1-145]()

---

# Page: VM Ground Truth: sdk, vmtables, thraudit

# VM Ground Truth: sdk, vmtables, thraudit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/vmtables/stubnames.go](internal/vmtables/stubnames.go)
- [internal/vmtables/threadstubs.go](internal/vmtables/threadstubs.go)
- [internal/vmtables/thrfields.go](internal/vmtables/thrfields.go)
- [internal/vmtables/thrfields_sdk_test.go](internal/vmtables/thrfields_sdk_test.go)
- [internal/vmtables/thrfieldsx86.go](internal/vmtables/thrfieldsx86.go)
- [tools/extract_thr.go](tools/extract_thr.go)

</details>



## Purpose and Scope
This page documents Aotopsy's representation of the Dart virtual machine's internal structural ground truth. Because Dart AOT snapshots lack embedded symbol tables for runtime components, Aotopsy hardcodes or dynamically extracts architecture- and version-specific metadata. This includes register allocations, VM predicates (`internal/sdk`), version-sensitive `Thread` struct field offsets, runtime stub naming tables, stub emission orders (`internal/vmtables`), and the automated extraction and drift-auditing pipeline (`tools/extract_thr.go`).

---

## 1. Register Roles and VM Predicates (`internal/sdk`)

Dart AOT execution relies on dedicated hardware register reservations to maintain fast access to isolate-local state without constant memory lookups or global variables. Aotopsy's analysis backends rely on these fixed register roles during disassembly, IR lifting, and symbolic execution.

The primary architectural registers reserved by the Dart runtime (varying slightly between ARM64 and x86_64) include:
*   **THR (Thread Register)**: Points to the current isolate's `Thread` structure (e.g., `x26` on ARM64, `r14` on x86_64). Used for quick access to thread-local variables, safepoint states, exception pointers, and cached stub entry points.
*   **PP (Pool Pointer)**: Points to the current function's object pool (e.g., `x28` on ARM64, `r15` on x86_64). Constants, static references, and metadata descriptors are resolved relative to PP.
*   **HEAP_BASE**: Points to the base of the Dart managed heap, critical for pointer decompression logic when 32-bit compressed pointers are scaled and offset against the heap base.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ThreadRegisterTHR"]
        B["ObjectPoolPointerPP"]
        C["HeapBaseRegister"]
    end
    subgraph "CodeEntitySpace"
        D["internal/sdk"]
        E["internal/arch/arm64"]
        F["internal/arch/x86"]
    end
    A -->|"DefinesRoles"| D
    B -->|"DefinesRoles"| D
    C -->|"DefinesRoles"| D
    D -->|"ConsumedBy"| E
    D -->|"ConsumedBy"| F
```

Sources: `internal/vmtables/threadstubs.go:1-44`

---

## 2. Versioned Stub Names and Emission Orders (`internal/vmtables/stubnames.go`)

The Dart VM isolate snapshot region contains an array of `Code` objects corresponding to built-in runtime stubs. Aotopsy maps these anonymous `Code` objects by their sequential index position in the VM-isolate snapshot region, matching the order generated by `StubCode::Init()` in the Dart SDK (`runtime/vm/stub_code_list.h`).

Key behaviors implemented in `internal/vmtables/stubnames.go`:
*   **Positional Indexing**: Index `i` corresponds to `StubCode::k<Name>Index`. For example, index `0` is consistently `GetCStackPointer` [internal/vmtables/stubnames.go:1-11]().
*   **Exclusion of Type Testing Stubs**: The primary `stubNames370` slice excludes the 9 entries generated by `VM_TYPE_TESTING_STUB_CODE_LIST` (such as `DefaultTypeTest`, `TopTypeTypeTest`), because they are emitted via a separate subsystem rather than `StubCode::Init()`'s main sequential loop [internal/vmtables/stubnames.go:12-21]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["VMIsolateCodeObjects"]
        B["StubCodeInitializationOrder"]
    end
    subgraph "CodeEntitySpace"
        C["internal/vmtables/stubnames.go"]
        D["stubNames370"]
        E["stubNames2120"]
    end
    A -->|"IndexedSequentially"| C
    B -->|"DefinesOrder"| C
    C --> D
    C --> E
```

Sources: `internal/vmtables/stubnames.go:1-78`

---

## 3. Cached Thread Stubs and Offset Displacements (`internal/vmtables/threadstubs.go`)

To avoid object pool lookups on critical hot paths (e.g., write barriers, allocations, safepoint checks), Dart AOT generated code loads entry points directly from the `Thread` struct using pre-calculated byte offsets (`CACHED_VM_STUBS_ADDRESSES_LIST` in `runtime/vm/thread.h`) [internal/vmtables/threadstubs.go:1-11]().

Aotopsy maps these THR-relative offsets via architecture- and version-specific tables. For example, in Dart 3.7.0 on ARM64 (`threadStubOffsets370ARM64`), `0x1f8` maps to `WriteBarrier`, `0x220` maps to `AllocateObject`, and `0x268` maps to `CallNativeThroughSafepoint` [internal/vmtables/threadstubs.go:45-70]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CachedVMStubsAddressesList"]
        B["ThreadRelativeDisplacements"]
    end
    subgraph "CodeEntitySpace"
        C["internal/vmtables/threadstubs.go"]
        D["threadStubOffsets370ARM64"]
        E["threadStubOffsets392ARM64"]
    end
    A -->|"ExtractedTo"| C
    B -->|"IndexedByOffset"| C
    C --> D
    C --> E
```

Sources: `internal/vmtables/threadstubs.go:1-108`

---

## 4. Thread Layout Drift Auditing and Generation (`internal/vmtables/thrfields.go`, `tools/extract_thr.go`)

The layout of the Dart runtime's `Thread` struct shifts across SDK versions as fields are added or removed. Aotopsy handles this via versioned mapping tables selected dynamically through `THRFieldsWithProfile()` [internal/vmtables/thrfields.go:34-50]().

### Profile and Compression Awareness
`THRFieldsWithProfile` evaluates the target Dart version, architecture, and pointer compression configuration [internal/vmtables/thrfields.go:38-50](). For instance, Dart 3.9.2 provides both compressed and uncompressed variants (`thrV392` vs `thrV392_nocompress`) [internal/vmtables/thrfields.go:54-60]().

### Automated Extraction and CI Auditing
To prevent layout drift—where an SDK version change silently invalidates offset labels—Aotopsy provides `tools/extract_thr.go` [tools/extract_thr.go:1-22](). 
*   **Extraction Mode**: Fetches `runtime_offsets_extracted.h` directly from `dart-lang/sdk` tags via the GitHub API (`gh api`) [tools/extract_thr.go:176-184]().
*   **Check Mode**: The CI test suite invokes `tools/extract_thr.go -check` via `TestThreadFieldNamesMatchSDK` to verify that committed Go map literals precisely match the SDK ground truth [internal/vmtables/thrfields_sdk_test.go:13-49]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DartSDKRuntimeOffsetsHeader"]
        B["PointerCompressionProfile"]
    end
    subgraph "CodeEntitySpace"
        C["tools/extract_thr.go"]
        D["internal/vmtables/thrfields.go"]
        E["internal/vmtables/thrfields_sdk_test.go"]
    end
    A -->|"ParsedBy"| C
    B -->|"SelectedBy"| D
    C -->|"GeneratesTables"| D
    E -->|"ExecutesCheck"| C
    E -->|"ValidatesCommittedMaps"| D
```

Sources: `internal/vmtables/thrfields.go:1-112`, `internal/vmtables/thrfields_sdk_test.go:1-59`, `tools/extract_thr.go:1-50`

---

# Page: Disassembly and Type Inference

# Disassembly and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/disasm/annotate.go](internal/disasm/annotate.go)
- [internal/typetrack/intraproc.go](internal/typetrack/intraproc.go)

</details>



This section covers the architecture-specific disassembly, Control Flow Graph (CFG) construction, call edge resolution, and whole-program type tracking subsystems in AOTopsy. The analysis pipeline bridges raw machine code from Dart AOT snapshots into structured, typed intermediate representations that feed the decompiler.

As a parent page, this document provides a high-level architectural overview of how backends, disassemblers, CFG builders, and the type inference engine interact. For detailed mechanics, refer to the child pages:
- [ARM64 and x86_64 Backends](#4.1)
- [CFG and Call Edge Resolution](#4.2)
- [Type Tracking (internal/typetrack)](#4.3)
- [Naming and Symbol Recovery](#4.4)

```mermaid
graph TD
    subgraph "Machine Code Space"
        ELF[ELF Binary] --> Disasm[Disassembly Engine]
    end
    subgraph "Architecture Backends"
        Disasm --> ARM64[arm64.go / internal/arch/arm64]
        Disasm --> X86[x86.go / internal/arch/x86]
    end
    subgraph "Analysis & Tracking"
        ARM64 --> CFG[CFG & Call Edges]
        X86 --> CFG
        CFG --> TT[Type Tracking internal/typetrack]
        TT --> NR[Naming & Symbol Recovery internal/naming]
    end
```
Sources: `internal/disasm/annotate.go`, `internal/typetrack/intraproc.go`

---

## 4.1. ARM64 and x86_64 Backends

The architecture backends decode raw machine instructions into internal instruction representations (`disasm.Inst`), manage architecture-specific register roles (such as Pool Pointer `PP` in `sdk.ARM64PP` and Thread register `THR` in `sdk.ARM64THR`), and resolve object pool offsets. 

Bitmask decoders in `internal/arch/arm64` and `internal/arch/x86` parse load/store patterns (e.g., `LDR64UnsignedOffset`, `STR64UnsignedOffset`) to identify interactions with the Dart object pool and isolate structures. Annotators like `PPAnnotator` and `THRContextAnnotator` enrich disassembler output with semantic metadata.

For detailed register definitions, bitmask decoding logic, pool index arithmetic, and architecture-specific dataflow rules, see [ARM64 and x86_64 Backends](#4.1).

```mermaid
graph TD
    Raw[Raw Instruction Bytes] --> Decoder["arm64.LDR64UnsignedOffset"]
    Decoder --> Check{"Matches Base Reg?"}
    Check -->|PP X27| PP["PPAnnotator: Resolve Pool Index"]
    Check -->|THR X26| THR["THRContextAnnotator: Classify Offset"]
    PP --> Out[Annotated Instruction]
    THR --> Out
```
Sources: `internal/disasm/annotate.go`, `internal/typetrack/intraproc.go`

---

## 4.2. CFG and Call Edge Resolution

Once instructions are decoded and annotated, AOTopsy partitions instruction streams into basic blocks to construct Control Flow Graphs (CFGs). It resolves direct and indirect call edges (such as `BLR` instructions on ARM64) to map inter-procedural control flow.

Indirect call resolution classifies targets as monomorphic, polymorphic, or unresolved. By inspecting dispatch table offsets and selector immediates, the engine links call sites to potential method implementations across classes.

For complete details on basic block partitioning, fixpoint dataflow algorithms, direct/indirect call edge resolution, and instruction annotation passes, see [CFG and Call Edge Resolution](#4.2).

---

## 4.3. Type Tracking (`internal/typetrack`)

The type tracking subsystem (`internal/typetrack`) propagates type information intra- and inter-procedurally using a type lattice. It coordinates RTA (Rapid Type Analysis) filtering via `RTAApplied()` and computes selector candidates for dispatch table calls through `selectorCandidates()`.

Structures like `BlrResolution` track individual indirect call sites, recording the resolution confidence (`"exact"`, `"static_inferred"`, `"polymorphic"`, `"stub"`), observed receiver classes, and candidate target names (`TargetNames`).

For deep dives into lattice propagation rules, dispatch resolution, type sources, and intra-procedural decoders, see [Type Tracking (internal/typetrack)](#4.3).

```mermaid
graph TD
    BT[BlrResolution] --> RC{"Confidence Check"}
    RC -->|exact| Mono[Monomorphic TargetName]
    RC -->|polymorphic| Poly[TargetNames Capped List]
    RC -->|static_inferred| Scan[selectorCandidates]
    Scan --> RTA["RTAApplied() Filter"]
    RTA --> Poly
```
Sources: `internal/typetrack/intraproc.go`

---

## 4.4. Naming and Symbol Recovery

AOTopsy recovers human-readable names for anonymous stubs, internal Dart runtime routines, and user classes using heuristic naming rules and symbol maps. The naming subsystem (`internal/naming`) works alongside `internal/symbolmap` to attribute code ownership, decode ELF stub names, and reconstruct original class/method signatures.

For implementation details on stub name recovery, symbol attribution, and ELF metadata mapping, see [Naming and Symbol Recovery](#4.4).

---

# Page: ARM64 and x86_64 Backends

# ARM64 and x86_64 Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/disasm/annotate.go](internal/disasm/annotate.go)
- [internal/disasm/x86.go](internal/disasm/x86.go)

</details>



## Purpose and Scope
This section covers the low-level architecture backends of AOTopsy, specifically focusing on instruction decoding, bitmask evaluation for ARM64 (`internal/arch/arm64`) [internal/disasm/annotate.go:6-6](), x86_64 primitive operations (`internal/arch/x86`) [internal/disasm/x86.go:4-4](), disassembly integration routines (`internal/disasm/arm64.go` and `internal/disasm/x86.go`) [internal/disasm/x86.go:1-11](), architectural dataflow analysis, and object pool index resolution [internal/disasm/annotate.go:27-27]. These packages translate raw ELF text sections into structured internal representations, resolve register provenances, and categorize specialized Dart AOT runtime instructions.

---

## Architecture Primitives and Instruction Decoders

The AOTopsy analysis engine abstracts hardware instruction sets into architecture-neutral patterns while maintaining precise awareness of Dart AOT calling conventions and reserved register assignments. 

### ARM64 Bitmask Decoders and Offset Extractors
The ARM64 backend processes fixed-width 32-bit instructions (`inst.Raw`) to identify memory accesses relative to reserved pointers such as the Object Pool (`PP`, `X27`) and Thread pointer (`THR`, `X26`) [internal/disasm/annotate.go:23-24, 52-52]. Decoders parse bitfields to extract immediate offsets for loads and stores:
- **`arm64.LDR64UnsignedOffset`**: Decodes 64-bit unsigned immediate load instructions (`LDR Xt, [Xn, #imm]`) [internal/disasm/annotate.go:23] and extracts the byte offset.
- **`arm64.LDR32UnsignedOffset` / `arm64.STR32UnsignedOffset`**: Decodes 32-bit register load/store variants [internal/disasm/annotate.go:58-74].
- **`arm64.LDUR64`**: Handles unscaled immediate load/store operations [internal/disasm/annotate.go:196].

```mermaid
graph TD
    subcode["Code Entity Space"]
    RawInst["inst.Raw (uint32)"] --> LDRDecoder["arm64.LDR64UnsignedOffset"]
    LDRDecoder --> CheckBase{Base Register == sdk.ARM64PP?}
    CheckBase -- Yes --> ExtractOff["Extract byteOff"]
    ExtractOff --> PoolResolver["ARM64PoolIndex(byteOff)"]
    PoolResolver --> AnnotatePP["PPAnnotator & PeepholeState"]
```
*Figure 1: ARM64 Pool Offset Decoders bridging raw instruction patterns to pool entries.*

Sources: `internal/disasm/annotate.go` [internal/disasm/annotate.go:1-224]()

---

## Disassembly Adapters and Annotations

The disassembly subsystem enriches raw instruction flows with context-aware metadata. It supports single-instruction lookups and multi-instruction peephole patterns.

### Peephole Optimization and State Tracking
To handle Dart AOT's split addressing pattern—where base addresses are loaded into intermediate registers via `ADD Xd, X27, #upper` followed by an offset load `LDR Xt, [Xd, #lower]`—the engine uses a liveness-aware state tracker [internal/disasm/annotate.go:158-166].

| Component | Function / Class | Description |
| :--- | :--- | :--- |
| **Annotation Engine** | `PPAnnotator` [internal/disasm/annotate.go:21-36]() | Maps direct pool references against the global object pool. |
| **Context Evaluator** | `THRContextAnnotator` [internal/disasm/annotate.go:41-106]() | Classifies unresolved thread offsets using neighborhood analysis (`thraudit.ClassifyFromContext`) [internal/disasm/annotate.go:94]. |
| **Peephole Tracker** | `PeepholeState` [internal/disasm/annotate.go:158-166]() | Tracks register liveness across `ADD` + `LDR` sequences, killing stale entries if destination registers are overwritten [internal/disasm/annotate.go:184-222]. |

Sources: `internal/disasm/annotate.go` [internal/disasm/annotate.go:1-224]()

---

## x86_64 Backends and Calling Convention Handling

The x86_64 backend relies on `golang.org/x/arch/x86/x86asm` to decode variable-length instructions [internal/disasm/x86.go:7]. It maps register widths, tracks register provenance via CFG dataflow, and resolves architecture-specific calling conventions.

### Argument Register Masking and Call Classification
Dart uses a custom calling convention (`DartCallingConvention::kCpuRegistersForArgs` in `constants_x64.h`) that differs from the standard System V AMD64 ABI [internal/disasm/x86.go:78-83]:
- Canonical argument registers are defined via `sdk.DartArgRegisters(sdk.ArchX86)` [internal/disasm/x86.go:86].
- `inferX86CallArgRegMaskLocal` scans backward up to `maxX86ArgSetupBack` (16 instructions) to determine which argument registers are freshly defined via `MOV` or `LEA` prior to a `CALL` instruction [internal/disasm/x86.go:108-137].

```mermaid
graph TD
    subcode["Code Entity Space"]
    CallInst["x86asm.Inst (CALL)"] --> ScanBack["inferX86CallArgRegMaskLocal"]
    ScanBack --> CheckPrev{Op == x86asm.CALL?}
    CheckPrev -- Yes --> StopScan[Break Scan Loop]
    CheckPrev -- No --> CheckDst["x86.DstRegsOfInst"]
    CheckDst --> BitMask["Accumulate Argument Mask (uint8)"]
    BitMask --> Classify["classifyX86Call"]
```
*Figure 2: x86_64 local argument mask inference flow.*

Sources: `internal/disasm/x86.go` [internal/disasm/x86.go:1-184]()

---

## Object Pool Index Resolution and Register Tracking

Both architectures manage constant pools and runtime state through dedicated base registers. 

- **ARM64 Thread Register (`X26`)**: Associated with `sdk.ARM64THR`. Offsets from `X26` map to isolate structures, object store caches, and runtime entrypoints [internal/disasm/annotate.go:52, 135-141].
- **ARM64 Pool Register (`X27`)**: Associated with `sdk.ARM64PP`. Byte offsets derived from unsigned loads are divided by the pointer size to yield exact pool table indices (`PP[idx]`) [internal/disasm/annotate.go:23-32].
- **x86_64 Register Tracking**: `x86RegTracker` records register definitions and proves provenance across basic blocks, supporting indirect call edge identification through `R14`/`R15` base displacements and thread offsets (`sdk.X86THR`) [internal/disasm/x86.go:26-35, 180-184].

Sources: `internal/disasm/annotate.go` [internal/disasm/annotate.go:1-224](), `internal/disasm/x86.go` [internal/disasm/x86.go:1-184]()

---

# Page: CFG and Call Edge Resolution

# CFG and Call Edge Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/disasm/annotate.go](internal/disasm/annotate.go)
- [internal/disasm/calledge.go](internal/disasm/calledge.go)

</details>



This page documents the Control Flow Graph (CFG) construction, instruction annotation framework, fixpoint dataflow engine, and direct/indirect call edge resolution mechanics within Aotopsy's disassembly and analysis pipeline. These systems bridge raw instruction streams (`[]Inst`) to structured semantic representations, enabling subsequent type tracking and SSA lifting.

---

## 1. Instruction Annotation Framework

Aotopsy decorates disassembled instructions with contextual metadata using the `Annotator` function type [internal/disasm/annotate.go:11-14](). Annotations provide inline visibility into object pool references (`PP`), thread register offsets (`THR`), and peephole optimization sequences.

### Pool Pointer (PP) Annotation

The `PPAnnotator` inspects instructions matching `LDR Xt, [X27, #imm]` using architecture decoders from `internal/arch/arm64` [internal/disasm/annotate.go:21-25](). It resolves the byte offset into a pool index [internal/disasm/annotate.go:27-30]() and formats the object pool entry description [internal/disasm/annotate.go:31-35]().

```go
// PPAnnotator annotates LDR Xt, [X27, #imm] instructions with pool entry info.
func PPAnnotator(pool map[int]string) Annotator { ... }
```
*Sources: [internal/disasm/annotate.go:19-36]()*

### Thread Register (THR) Context Annotation

The `THRContextAnnotator` pre-computes annotations for instructions interacting with the thread register (`X26`) [internal/disasm/annotate.go:38-42](). It covers signed/unsigned load and store variants (`LDR64`, `LDR32`, `STR64`, `STR32`) [internal/disasm/annotate.go:51-78]() and falls back to context-based classification via `thraudit.ClassifyFromContext` for unresolved offsets [internal/disasm/annotate.go:92-98]().

*Sources: [internal/disasm/annotate.go:38-106]()*

### Peephole State Tracking

Multi-instruction patterns, specifically `ADD Xd, X27, #upper` followed by `LDR Xt, [Xd, #lower]`, are resolved using `PeepholeState` [internal/disasm/annotate.go:167-171](). To avoid false positives caused by intervening register clobbers, `PeepholeState` tracks register liveness across instructions [internal/disasm/annotate.go:158-166]() and invalidates pending matches if the destination register is overwritten [internal/disasm/annotate.go:214-222]().

*Sources: [internal/disasm/annotate.go:158-224]()*

---

## 2. Call Edge Extraction and Resolution

Call edges represent control flow transfers (`bl` and `blr`) extracted from function bodies. They are modeled by the `CallEdge` struct [internal/disasm/calledge.go:13-40]().

```go
type CallEdge struct {
	FromPC     uint64 `json:"from_pc"`
	Kind       string `json:"kind"`                // "bl" or "blr"
	TargetPC   uint64 `json:"target_pc,omitempty"` // resolved VA for bl
	TargetName string `json:"target_name,omitempty"`
	Reg        string `json:"reg,omitempty"` // register for blr (e.g. "X16")
	Via        string `json:"via,omitempty"` // provenance: "THR.AllocateArray_ep", "PP[36] foo", ""
	ArgCountHint int  `json:"arg_count_hint,omitempty"`
	ArgRegMask uint8 `json:"-"`
}
```
*Sources: [internal/disasm/calledge.go:13-40]()*

### Argument Count and Register Mask Inference

For `bl` edges, Aotopsy performs a backward scan (`inferCallArgCountLocal` and `inferCallArgRegMaskLocal`) over the instruction stream immediately preceding the call site [internal/disasm/calledge.go:74-100](). It inspects argument registers (`X0`-`X5`, corresponding to `arm64ArgRegCanon`) freshly defined in the instruction window (bounded by `maxArgSetupBack = 12`) to compute an argument register bitmask (`ArgRegMask`) and an argument count hint (`ArgCountHint`) [internal/disasm/calledge.go:45-99]().

*Sources: [internal/disasm/calledge.go:45-109]()*

### Code Entry Point Displacements

When resolving calls through loaded object fields, Aotopsy verifies whether the load displacement matches a known `Code` object entry point using `IsCodeEntryPointDisp` [internal/disasm/calledge.go:143-150](). This distinguishes monomorphic and polymorphic entry points across compressed pointer modes (Dart 2.18+) and uncompressed modes (Dart 2.10–2.17) [internal/disasm/calledge.go:140-148]().

```go
func IsCodeEntryPointDisp(off int) bool {
	switch off {
	case 0x3, 0x7, 0xb, 0xf, 0x17, 0x1f:
		return true
	default:
		return false
	}
}
```
*Sources: [internal/disasm/calledge.go:116-150]()*

---

## 3. Basic Block Partitioning and Fixpoint Dataflow

Control Flow Graph (CFG) construction partitions linear instruction sequences into basic blocks terminated by branch instructions, conditional jumps, or return statements. 

### Dataflow Analysis Pipeline

```mermaid
graph TD
    A["RawInstructionStream"] --> B["BasicBlockPartitioning"]
    B --> C["FixpointDataflowEngine"]
    C --> D["RegisterLivenessAndPoolTracking"]
    D --> E["CallEdgeResolution"]
    E --> F["AnnotatedCFGAndCallEdges"]

    subgraph "Code Entity Space"
        B
        C
        E
    end
    
    subgraph "Natural Language Space"
        A
        D
        F
    end
```
*Sources: [internal/disasm/annotate.go:38-106](), [internal/disasm/calledge.go:74-100]*

---

## 4. Architectural Integration

The relationship between annotation passes, call edge resolution, and underlying architectural primitives is illustrated below:

```mermaid
graph TD
    InstStream["InstructionStream"] --> AnnotatorSwitch["AnnotatorDispatcher"]
    AnnotatorSwitch --> PP["PPAnnotator"]
    AnnotatorSwitch --> THR["THRContextAnnotator"]
    AnnotatorSwitch --> Peephole["PeepholeState.Annotate"]
    
    InstStream --> CallExtractor["CallEdgeExtractor"]
    CallExtractor --> BL["arm64.BL / arm64.BLR"]
    CallExtractor --> ArgInfer["inferCallArgRegMaskLocal"]
    CallExtractor --> EntryPoint["IsCodeEntryPointDisp"]

    subgraph "Code Entity Space"
        PP
        THR
        Peephole
        BL
        ArgInfer
        EntryPoint
    end

    subgraph "Natural Language Space"
        InstStream
        AnnotatorSwitch
        CallExtractor
    end
```
*Sources: [internal/disasm/annotate.go:21-224](), [internal/disasm/calledge.go:74-150]*

---

# Page: Type Tracking (internal/typetrack)

# Type Tracking (internal/typetrack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/typetrack/dispatch.go](internal/typetrack/dispatch.go)
- [internal/typetrack/interproc.go](internal/typetrack/interproc.go)
- [internal/typetrack/intraproc.go](internal/typetrack/intraproc.go)
- [internal/typetrack/intraproc_decoders.go](internal/typetrack/intraproc_decoders.go)
- [internal/typetrack/sources.go](internal/typetrack/sources.go)

</details>



## Purpose and Scope

The `internal/typetrack` package provides intra- and inter-procedural type inference, lattice propagation, and dispatch resolution for Dart AOT snapshots (`libapp.so`). It resolves indirect call targets (`BLR` instructions) by mapping register states, object pools, dispatch tables, and class hierarchies into a unified type lattice.

Sources: `[internal/typetrack/sources.go:1-156]()`, `[internal/typetrack/interproc.go:1-100]()`

---

## 1. Type Context and Sources (`TypeContext`)

The core data structure for type propagation is `TypeContext`, which aggregates precomputed lookup tables built from `cluster.Result` and pool analyses. It is initialized once and shared across all analysis passes.

```
TypeContext Hub
├── FuncParamTypes (map[int][]int)
├── FieldTypes (map[int]int)
├── FieldByOwnerOffset (map[int]map[int32]int)
├── PoolClassByIndex (map[int]int)
├── DispatchBySlot (map[int]cluster.DispatchTableEntry)
├── SuperClass (map[int]int)
└── CalleeExitTypes (map[uint64]TypeLattice)
```
*(Diagram 1: Natural Language Space to Code Entity Space - TypeContext Data Flow)*

```mermaid
graph TD
    A["ClusterResult"] --> B["BuildTypeContext"]
    B --> C["TypeContext"]
    C --> D["FuncParamTypes"]
    C --> E["FieldTypes"]
    C --> F["DispatchBySlot"]
    C --> G["PoolClassByIndex"]
    C --> H["CalleeExitTypes"]
```
Sources: `[internal/typetrack/sources.go:11-156]()`

Key fields within `TypeContext` include:
- `FuncParamTypes`: Maps function reference IDs to parameter `ClassID` lists `[internal/typetrack/sources.go:15-18]()`.
- `FieldByOwnerOffset`: Maps an owner class ID and host byte offset to a field reference ID `[internal/typetrack/sources.go:24-28]()`.
- `PoolClassByIndex`: Maps object pool indices to explicit class IDs loaded from `PP` relative references `[internal/typetrack/sources.go:33-34]()`.
- `DispatchBySlot`: Maps normalized dispatch table slots to `cluster.DispatchTableEntry` targets `[internal/typetrack/sources.go:35-37]()`.
- `CalleeExitTypes`: Stores return type lattices for BL targets during inter-procedural fixed-point iterations `[internal/typetrack/sources.go:149-154]()`.

Sources: `[internal/typetrack/sources.go:11-156]()`

---

## 2. Intra-Procedural Decoders and Lattice Operations

Intra-procedural analysis evaluates instructions within a single control flow graph, tracking types across register assignments, field stores, and allocations. 

Field stores are tracked using unanimity rules via `recordFieldStore()`. If multiple stores to the same receiver class and byte offset yield conflicting value classes, the entry is dropped and set to a `-1` sentinel to avoid false positive assumptions `[internal/typetrack/intraproc_decoders.go:10-37]`.

```mermaid
graph TD
    A["InstructionDecoders"] --> B["recordFieldStore"]
    A --> C["recordAllocationSite"]
    A --> D["isCondBranch"]
    B --> E["FieldStoreTypes"]
    C --> F["InstantiatedClasses"]
```
*(Diagram 2: Intra-Procedural Decoders Architecture)*

Sources: `[internal/typetrack/intraproc_decoders.go:10-59]()`

Allocation sites are recorded via `recordAllocationSite()`, marking classes as instantiated in `ctx.InstantiatedClasses` which feeds Rapid Type Analysis (RTA) filters `[internal/typetrack/intraproc_decoders.go:39-48]()`. Conditional branches are detected via `isCondBranch()`, interfacing directly with underlying architecture bitmask decoders `[internal/typetrack/intraproc_decoders.go:50-59]()`.

Sources: `[internal/typetrack/intraproc_decoders.go:10-59]()`

---

## 3. Dispatch Resolution and BLR Breakdown

Indirect calls via branch-with-link-register (`BLR`) instructions are resolved into monomorphic or polymorphic targets using dispatch tables and class hierarchy analysis (CHA).

The resolution categories are classified into `BLRBreakdown`:
- **Monomorphic**: Exactly one callee target is known.
- **Polymorphic**: The receiver class is unknown, but the selector matches $N$ implementations.
- **Stub**: Resolved to a runtime VM stub through a `THR` thread slot.
- **Unresolved**: No target could be inferred.

```
BLR Resolution Pipeline
├── selectorCandidates(imm)
├── InvalidateSelectorCache()
└── RTAApplied() -> InstantiatedClasses >= 100
```
*(Diagram 3: Natural Language Space to Code Entity Space - Selector Resolution)*

```mermaid
graph TD
    A["selectorCandidates"] --> B["SelectorCache"]
    A --> C["SelectorMonomorphic"]
    A --> D["DispatchBySlot"]
    D --> E["RTAApplied"]
    E --> F["InstantiatedClasses"]
```
Sources: `[internal/typetrack/intraproc.go:84-142]()`

Selector candidate lookup is performed by `selectorCandidates()`, which computes the implied class ID from the register-relative index and selector immediate `[internal/typetrack/intraproc_decoders.go:10-37]`, `[internal/typetrack/intraproc.go:65-133]()`. RTA filtering is applied when the count of instantiated classes exceeds `rtaMinInstantiatedClasses` (100) to strip dead targets safely `[internal/typetrack/intraproc.go:135-152]`.

Summary metrics and hit counters are compiled and written via `WriteTypeInferenceReport()` to `typetrack_report.json` `[internal/typetrack/dispatch.go:46-136]()`.

Sources: `[internal/typetrack/dispatch.go:26-136]()`, `[internal/typetrack/intraproc.go:28-160]()`

---

## 4. Inter-Procedural Propagation (`RunInterprocedural`)

To refine types across function boundaries, `RunInterprocedural()` executes a fixed-point dataflow analysis across all discovered functions and call edges.

```mermaid
graph TD
    A["RunInterprocedural"] --> B["IntraResult"]
    B --> C["FuncAnalysis"]
    C --> D["Propagate Argument Types"]
    D --> E["Propagate CalleeExitTypes"]
    E --> F["Fixed Point Convergence"]
```
Sources: `[internal/typetrack/interproc.go:76-100]()`

The algorithm iterates through the following steps:
1. Runs intra-procedural analysis for each function using current parameter type estimates (initialized to `Top`) `[internal/typetrack/interproc.go:76-78]`.
2. Propagates caller argument types to callee parameters along `BLEdge` lists `[internal/typetrack/interproc.go:79-80]`.
3. Propagates callee return types (`ExitTypes[0]`) back to callers via `ctx.CalleeExitTypes` to establish type chains across calls `[internal/typetrack/interproc.go:84-85]`.
4. Repeats until parameter types stabilize or `maxIterations` (default 3) is reached `[internal/typetrack/interproc.go:81-82]`.

Function signatures adjust for platform calling conventions via `sdk.DartArgRegisters()`, mapping architecture-specific argument registers appropriately `[internal/typetrack/interproc.go:136]()`.

Sources: `[internal/typetrack/interproc.go:76-185]()`

---

# Page: Naming and Symbol Recovery

# Naming and Symbol Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/decompiler/naming.go](internal/decompiler/naming.go)
- [internal/elfx/funcsyms.go](internal/elfx/funcsyms.go)
- [internal/symbolmap/symbolmap.go](internal/symbolmap/symbolmap.go)

</details>



## Purpose and Scope
This section covers how AOTopsy recovers, sanitizes, and maps symbol names across stripped and unstripped binaries, VM stubs, and decompiled pseudocode. Because production Flutter applications ship with stripped `libapp.so` binaries where most debugging metadata is removed, AOTopsy employs a multi-tiered naming strategy: snapshot-derived metadata, ELF `.symtab` fallback extraction for VM stubs [internal/elfx/funcsyms.go:1-48](), string/register normalization via decompiler naming passes [internal/decompiler/naming.go:1-26](), and differential symbol mapping against unstripped reference builds [internal/symbolmap/symbolmap.go:1-100]().

---

## 1. ELF Stub Names and `.symtab` Fallback
Flutter AOT builds often retain a `.symtab` section describing code ranges (e.g., over 8,000 function symbols on non-stripped sample builds), whereas `.dynsym` contains only snapshot blobs. AOTopsy treats `.symtab` as a strictly controlled last resort [internal/elfx/funcsyms.go:1-24](). 

The method `FuncSymbols()` iterates over ELF symbols, filtering for `STT_FUNC` types with non-zero values [internal/elfx/funcsyms.go:25-47](). It records virtual address-to-name mappings:

```go
func (f *File) FuncSymbols() map[uint64]string
```
* **Role**: Provides human-readable names for VM and isolate stubs (such as `stub CheckIsolateFieldAccess` or `assert type is HitTestTarget`) that possess null owners in the snapshot object graph.
* **Guarantees**: Ensures deterministic selection by keeping the first encountered symbol if multiple map to the same virtual address [internal/elfx/funcsyms.go:38-41](). Returns `nil` for stripped binaries without error [internal/elfx/funcsyms.go:26-31]().

Sources: [internal/elfx/funcsyms.go:1-48]()

---

## 2. Pseudocode Naming and Callee Cleaning
Once instructions are lifted into intermediate representation and emitted as pseudocode, AOTopsy applies post-processing routines in `internal/decompiler/naming.go` to normalize identifiers and readability [internal/decompiler/naming.go:1-100]().

### Register Alias Normalization
`applyNamingPass` replaces raw ABI register tokens leaked through the lifter with semantic equivalents based on `FuncIR` metadata [internal/decompiler/naming.go:9-26]():
* Frame pointers (`fir.FrameReg`) are normalized to `framePointer` [internal/decompiler/naming.go:19-21]().
* Link registers (`fir.LinkReg`) are normalized to `returnAddress` [internal/decompiler/naming.go:22-24]().

### Callee Name Sanitization
`cleanCalleeName` simplifies callee symbol strings for pseudocode display through three sequential transformations [internal/decompiler/naming.go:28-64]():
1. **Library Hash Stripping**: Removes library disambiguation hashes (e.g., converting `_Set@3099033` to `_Set`) [internal/decompiler/naming.go:45-54]().
2. **Mixin Application Compaction**: `compactMixinOwner` rewrites expanded mixin chains like `A & B & Z.member` into a concise representation `A&….member` [internal/decompiler/naming.go:66-88](). This avoids claiming incorrect defining classes while maintaining structural clarity [internal/decompiler/naming.go:33-40]().
3. **PCOffset Suffix Stripping**: Removes trailing hex offsets (e.g., `_564794`, `_14b90`) unless the token belongs to reserved prefixes (`sub_`, `block_`, `local_`) [internal/decompiler/naming.go:56-62]().

Sources: [internal/decompiler/naming.go:1-100]()

---

## 3. Differential Symbol Mapping (`internal/symbolmap`)
The `symbolmap` package matches a stripped `libapp.so` against an unstripped build of the same binary [internal/symbolmap/symbolmap.go:1-25](). It disassembles direct call and branch instructions in the stripped binary and resolves target virtual addresses (VAs) against real function symbols from the unstripped reference [internal/symbolmap/symbolmap.go:1-9]().

### Resolution Strategy and Match Kinds
`MatchKind` classifies the resolution outcome for each call site [internal/symbolmap/symbolmap.go:26-34]():
* **`exact` (`MatchExact`)**: The target VA hits an unstripped symbol boundary precisely [internal/symbolmap/symbolmap.go:30]().
* **`nearest` (`MatchNearest`)**: The target falls within a bounded distance below a symbol, accommodating inlining or tail-call offset drift [internal/symbolmap/symbolmap.go:31](), [internal/symbolmap/symbolmap.go:58-61]().
* **`unresolved` (`MatchUnresolved`)**: No matching symbol is found within tolerance [internal/symbolmap/symbolmap.go:33]().

The top-level `Compare` function coordinates executable section collection, instruction scanning via architecture-specific backends (`scanARM64CallSites`, `scanX86CallSites`), and aggregation into target summaries [internal/symbolmap/symbolmap.go:95-188]().

Sources: [internal/symbolmap/symbolmap.go:1-200]()

---

## 4. Natural-to-Code Entity Spaces
To bridge natural language conceptual entities with implementation code structures, the following diagrams illustrate the name recovery and symbol mapping pipelines.

Diagram Title: Symbol Recovery Pipeline from ELF to Pseudocode
```mermaid
graph TD
    A["ELF_File"] -->|FuncSymbols| B["internal/elfx/funcsyms.go"]
    B -->|".symtab STT_FUNC"| C["VM_Stub_Names"]
    D["Stripped_Binary"] -->|Compare| E["internal/symbolmap/symbolmap.go"]
    F["Unstripped_Binary"] -->|CollectSymbols| E
    E -->|CallSite_Resolution| G["TargetSummary"]
    H["Raw_Emitted_Source"] -->|applyNamingPass| I["internal/decompiler/naming.go"]
    I -->|cleanCalleeName| J["Sanitized_Pseudocode"]
```
Sources: [internal/elfx/funcsyms.go:1-48](), [internal/symbolmap/symbolmap.go:95-188](), [internal/decompiler/naming.go:18-64]()

Diagram Title: Architecture Mapping for Symbol and Register Resolution
```mermaid
graph LR
    subgraph "Code Entity Space"
        R1["arm64.go"]
        R2["x86.go"]
        S1["internal/symbolmap"]
        D1["internal/decompiler/naming.go"]
    end
    
    subgraph "Natural Language Space"
        N1["Instruction_Decoder"]
        N2["Differential_MatchKind"]
        N3["Semantic_Register_Aliases"]
    end

    R1 --> N1
    R2 --> N1
    S1 --> N2
    D1 --> N3
```
Sources: [internal/symbolmap/symbolmap.go:26-34](), [internal/decompiler/naming.go:9-26]()

---

# Page: Decompiler (internal/decompiler)

# Decompiler (internal/decompiler)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/pcdescriptors.go](internal/cluster/pcdescriptors.go)
- [internal/decompiler/ir.go](internal/decompiler/ir.go)
- [internal/decompiler/lift.go](internal/decompiler/lift.go)

</details>



## Purpose and Scope

The `internal/decompiler` package implements the SSA-based lifting and Dart pseudocode synthesis engine for AOTopsy [internal/decompiler/ir.go:1-10](). It transforms architecture-specific disassembled machine code (ARM64 and x86_64) into arch-neutral intermediate representations (`FuncIR`) and subsequently synthesizes readable, Dart-like pseudocode [internal/decompiler/ir.go:33-42,87-90](). 

As an architectural finding inherited from the `flutterdec` design, this decompiler functions as a symbolic string-rewriting engine rather than a traditional AST-based compiler [internal/decompiler/lift.go:11-16](). Expressions are managed as string fragments, while register states, stack slots, spills, and control-flow branches are coordinated through `LiftState` operations [internal/decompiler/lift.go:17-48]().

This is a parent wiki page. For detailed technical discussions, consult the designated child pages:
- [IR and Lifting (LiftState)](#5.1)
- [SSA, Dominators and Dataflow](#5.2)
- [Structuring and Statement Emission](#5.3)
- [Output Validation and Quality Gates](#5.4)

Sources: `[internal/decompiler/ir.go:1-10]`, `[internal/decompiler/lift.go:11-48]`

---

## Decompiler Architecture and Pipeline

The decompiler pipeline processes raw instruction streams through several sequential layers: converting raw instruction byte arrays into `FuncIR` blocks, performing symbolic lifting via `LiftState`, structuring control flow (loops, try/catch blocks), and emitting valid Dart syntax verified by internal quality gates [internal/decompiler/ir.go:33-117]().

Title: Decompiler Pipeline Architecture
```mermaid
graph TD
    A["ELF/Snapshot Disassembly"] --> B["internal/decompiler.FuncIR"]
    B --> C["internal/decompiler.LiftState"]
    C --> D["internal/decompiler/stmt Structuring"]
    D --> E["internal/decompiler.emitWalk"]
    E --> F["internal/decompiler.validate.go"]
```
Sources: `[internal/decompiler/ir.go:87-90]`, `[internal/decompiler/lift.go:17-48]`

---

## Child Pages Overview

### 5.1 IR and Lifting (LiftState)
The intermediate representation (`FuncIR`) captures basic blocks, instructions (`Instr`), register roles (such as `PoolReg`, `ThreadReg`, `NullReg`, and `FrameReg`), and argument descriptor maps [internal/decompiler/ir.go:38-117](). The `LiftState` struct manages registers (`Regs`), local variable frame offsets (`Locals`), register typing context (`RegClass`), and temporary expression spills (`Spills`) [internal/decompiler/lift.go:17-48](). 

For full details on ARM64 and x86_64 lift backends, operand parsing, pointer decompression, and stack spills, see [IR and Lifting (LiftState)](#5.1).

Sources: `[internal/decompiler/ir.go:38-117]`, `[internal/decompiler/lift.go:17-48]`

---

### 5.2 SSA, Dominators and Dataflow
To manage complex control-flow graphs (CFGs) and variable mutations across branches, the decompiler relies on dataflow algorithms. This includes reaching-definition fixpoints, `MergeJoin` state combinations for conditional branches [internal/decompiler/lift.go:126-157](), dominator tree calculations, phi induction locals, and condition inversions.

Title: Symbolic Lift and State Transition Flow
```mermaid
graph TD
    A["decompiler.newLiftState"] --> B["LiftState.Clone"]
    B --> C["LiftState.MergeJoin"]
    C --> D["LiftState.AttachSpillSink"]
    D --> E["LiftState.TakeSpills"]
```
Sources: `[internal/decompiler/lift.go:71-77]`, `[internal/decompiler/lift.go:93-104]`, `[internal/decompiler/lift.go:126-157]`

For complete technical coverage of dominators, verification, and dataflow mechanics, see [SSA, Dominators and Dataflow](#5.2).

---

### 5.3 Structuring and Statement Emission
Once instructions are lifted and dataflow is established, the structuring package (`internal/decompiler/stmt`) recovers high-level control constructs like loops, conditional statements, and try/catch regions using PC descriptor mappings [internal/cluster/pcdescriptors.go:11-16](). The emitter (`emit.go`) walks the structured nodes, handles string hoisting, compaction passes, call dispatches, and parameter arity alignment.

For implementation details on statement emission and loop structuring, see [Structuring and Statement Emission](#5.3).

Sources: `[internal/cluster/pcdescriptors.go:11-16]`, `[internal/decompiler/ir.go:1-10]`

---

### 5.4 Output Validation and Quality Gates
To prevent the generation of malformed code or hallucinated structures, `validate.go` runs strict syntax checks and computes fabrication rate metrics against known golden corpuses. Differential testing harnesses and `dartfmt` integrations ensure that decompiled outputs maintain high fidelity and semantic correctness.

For information on quality metrics and corpus validation tests, see [Output Validation and Quality Gates](#5.4).

Sources: `[internal/decompiler/ir.go:1-10]`

---

# Page: IR and Lifting (LiftState)

# IR and Lifting (LiftState)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/pcdescriptors.go](internal/cluster/pcdescriptors.go)
- [internal/decompiler/ir.go](internal/decompiler/ir.go)
- [internal/decompiler/lift.go](internal/decompiler/lift.go)
- [internal/decompiler/pool_operand.go](internal/decompiler/pool_operand.go)
- [internal/decompiler/regcanon.go](internal/decompiler/regcanon.go)

</details>



### Purpose and Scope
This leaf page covers the intermediate representation (`FuncIR`) and the symbolic string-rewriting execution state (`LiftState`) implemented within `internal/decompiler`. AOTopsy avoids an abstract syntax tree (AST) based decompiler in favor of a string-rewriting system ported from `flutterdec`. This page details instruction classifications, register canonicalization, branch cloning and joining semantics, spill mechanisms, and architecture-specific operand and object-pool resolution.

---

### FuncIR Architecture and Instruction Representation

The architecture-neutral intermediate representation is defined in `[internal/decompiler/ir.go:87-150]()`. `FuncIR` structures a function into a collection of basic blocks (`Block`), tracking execution metadata such as argument registers (`ArgRegs`), frame pointers (`FrameReg`), return registers (`ReturnReg`), and specialized VM runtime registers (`PoolReg`, `ThreadReg`, `NullReg`, `HeapBitsReg`, `CodeReg`, and `ArgsDescReg`).

Instructions are represented by the `Instr` struct [internal/decompiler/ir.go:38-67](), where the raw instruction text is normalized into lowercase mnemonic-operand format to allow unified handling across distinct architectures. Control flow is classified via the `Op` enumeration [internal/decompiler/ir.go:22-31]():

| Op Enum | Role | Description |
| :--- | :--- | :--- |
| `OpOther` | Default | Instructions lifted via their raw mnemonic text representation. |
| `OpCall` | Control Flow / Call | Direct or indirect function calls. |
| `OpBranch` | Conditional Branch | Conditional jumps having both a Taken and Fallthrough successor block. |
| `OpJump` | Unconditional Jump | Direct or indirect unconditional jumps. |
| `OpReturn` | Return | Function exit / return instruction. |
| `OpLoadPool` | Object Pool Access | Loads an entry from the Dart object pool. |

```mermaid
graph TD
    subcode["Code Entity Space: internal/decompiler"]
    FuncIR["FuncIR Struct"] --> Blocks["[]Block"]
    Blocks --> Block["Block struct"]
    Block --> Instrs["[]Instr"]
    Instrs --> Instr["Instr Struct"]
    Instr --> OpEnum["Op (OpOther, OpCall, OpBranch, OpJump, OpReturn, OpLoadPool)"]
    Instr --> SrcText["Normalized Src String"]
    FuncIR --> RegsFields["Reg Fields (NullReg, PoolReg, ThreadReg, HeapBitsReg, CodeReg)"]

    Sources: internal/decompiler/ir.go:22-150
```
Sources: [internal/decompiler/ir.go:22-150]()

---

### Symbolic String-Rewriting LiftState (`LiftState`)

The per-function symbolic execution engine relies on `LiftState` [internal/decompiler/lift.go:11-48](). Register values and stack slots are maintained as pseudocode expression fragments stored as strings rather than structured expression trees. This string-concatenation approach mirrors `flutterdec`.

Key fields within `LiftState`:
* `Regs`: Maps physical register names to expression strings [internal/decompiler/lift.go:18]().
* `Locals`: Maps frame-relative byte offsets to local variable names [internal/decompiler/lift.go:19]().
* `RegClass`: Conservatively tracks the Dart class ID of objects held in registers [internal/decompiler/lift.go:20-29]().
* `Spills` & `spillSeq`: Handles the materialization of over-long expressions into temporary variable declarations [internal/decompiler/lift.go:38-47]().

Flow-sensitive path exploration utilizes branch state cloning (`Clone`) and convergence joining (`MergeJoin`) [internal/decompiler/lift.go:79-157](). Locals are intentionally shared by reference across clones to preserve cross-branch local variable naming consistency, while register maps are deep-copied.

```mermaid
graph TD
    subcode["Code Entity Space: LiftState Branch & Dataflow"]
    LS["LiftState (*LiftState)"] --> Clone["Clone() method"]
    LS --> Merge["MergeJoin(taken, fall)"]
    Clone --> PathA["Branch A Path (Deep-copied Regs, Shared Locals)"]
    Clone --> PathB["Branch B Path (Deep-copied Regs, Shared Locals)"]
    PathA --> Merge
    PathB --> Merge
    Merge --> MergedState["Merged LiftState (Conservative retention / pre-branch fallback)"]

    Sources: internal/decompiler/lift.go:79-157
```
Sources: [internal/decompiler/lift.go:79-157]()

---

### Register Canonicalization and Width Folding (`canonReg`)

To prevent state divergence across different sub-register width views (such as `w0` versus `x0` on ARM64, or legacy register widths on x86_64), `canonReg` collapses physical register tokens onto their canonical underlying physical register [internal/decompiler/regcanon.go:8-33]().

```mermaid
graph TD
    subcode["Code Entity Space: Register Normalization"]
    InputTok["Raw Register Token (tok string)"] --> Canon["canonReg(tok)"]
    Canon --> ARM64Group["ARM64: w<n> / x<n> -> x<n>"]
    Canon --> SIMDGroup["ARM64 SIMD/FP: b/h/s/d/q/v<n> -> v<n>"]
    Canon --> X64Ext["x86_64 Extended: r8..r15[d/w/b] -> r<n>"]
    Canon --> X64Legacy["x86_64 Legacy: eax/ax/al -> rax"]

    Sources: internal/decompiler/regcanon.go:8-94
```
Sources: [internal/decompiler/regcanon.go:8-94]()

When an expression string exceeds `maxForwardedExprLen` (240 characters) [internal/decompiler/regcanon.go:129-149](), `setReg` automatically materializes the expression into a named temporary variable (`Spills`), preventing exponential string length expansion during expression forwarding [internal/decompiler/regcanon.go:151-156](). Stack offsets are recognized via `stackComputedSlot` to render stack-pointer arithmetic consistently as `stack_sp` or stack slots [internal/decompiler/regcanon.go:96-127]().

Sources: [internal/decompiler/regcanon.go:8-181]()

---

### Operand Parsing and Object Pool Resolution

Object pool references occurring outside of direct load instructions are resolved via `poolOperandExpr` and `poolOperandDispExpr` [internal/decompiler/pool_operand.go:29-54](). Byte displacements off the pool register (`PP` / `PoolReg`) are translated to object pool indices using architecture-specific offset calculation functions supplied by `FuncIR.PoolIndexOf` [internal/decompiler/pool_operand.go:37-47](). 

`parsePPOffset` parses expressions matching `(PP + N)`, `(x27 + N)`, or `PP+N`, handling immediate values and shift expressions (e.g., base-register offsets with page shifts) [internal/decompiler/pool_operand.go:56-83](). Compressed pointer decompression is managed via `HeapBitsReg` on ARM64, where a left shift by 32 yields the heap base.

Sources: [internal/decompiler/pool_operand.go:1-83](), [internal/decompiler/ir.go:104-115]()

---

# Page: SSA, Dominators and Dataflow

# SSA, Dominators and Dataflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/decompiler/cfg_verify.go](internal/decompiler/cfg_verify.go)
- [internal/decompiler/dataflow_test.go](internal/decompiler/dataflow_test.go)
- [internal/decompiler/invertcond_test.go](internal/decompiler/invertcond_test.go)

</details>



This page details the Static Single Assignment (SSA) lifting mechanics, dominator tree calculation, fixpoint dataflow analysis, control flow graph (CFG) verification, and boolean condition inversion implemented within `internal/decompiler`.

---

## 1. Reaching-Definition Fixpoint and State Joining

The decompiler propagates symbolic values across basic block boundaries via abstract interpretation. At CFG join points (where multiple predecessor blocks flow into a single successor), register states must be merged. This is performed by `joinStates`, which requires strict agreement across all predecessors to prevent false value propagation and speculative fabrication [internal/decompiler/dataflow_test.go:15-29]().

A register value is preserved through a join if and only if every incoming predecessor state agrees on the exact string representation of that register's value. If any predecessor disagrees or lacks the register entirely, it is dropped from the active state to avoid incorrect value assumptions [internal/decompiler/dataflow_test.go:16-40]().

```mermaid
graph TD
    subgraph "Dataflow Join Mechanics"
        A[""Pred A: x8=0, x9=arg1.f3, x10=pathA""] --> C[""joinStates()""]
        B[""Pred B: x8=0, x9=arg1.f3, x10=pathB""] --> C
        C --> D[""Successor State: x8=0, x9=arg1.f3 (x10 dropped)""]
    end
```
*Sources: [internal/decompiler/dataflow_test.go:15-40]()*

When entering a block during linear emission, unknown live-in variables can be seeded from the pre-calculated fixpoint state using `seedFromFixpoint`. This preserves path values if they are already known while populating uninitialized local slots [internal/decompiler/dataflow_test.go:43-56]().

```mermaid
graph TD
    subgraph "Code Entity Space: Fixpoint Seeding"
        E[""emitter""] --> S[""state.Regs""]
        E --> BFS[""blockEntryState""]
        BFS -->|"seedFromFixpoint(id)"| S
    end
```
*Sources: [internal/decompiler/dataflow_test.go:43-56]()*

---

## 2. Dominators and Loop Header Identification

Control flow structuring relies on computing the dominator tree over the `FuncIR` basic blocks. A block $D$ dominates block $N$ if every path from the entry node to $N$ must go through $D$.

Loop headers are identified by querying back-edges against the computed dominator tree via `identifyLoopHeaders` and `dominators` [internal/decompiler/cfg_verify.go:66](). A back-edge is defined as a directed edge from a node $N$ to a dominator $D$ of $N$. The target of the back-edge serves as the loop header, which later guides the emission of `while` loops during statement structuring.

Sources: [internal/decompiler/cfg_verify.go:66]()

---

## 3. Phi Nodes and Induction Locals

While native ARM64 and x86_64 binaries do not explicitly encode high-level `phi` instructions or structured loop iterators, the decompiler reconstructs them by tracking variable definitions across iterations. 

- **Induction Locals**: Counter variables incremented or decremented inside loops are matched against register update patterns during dataflow analysis.
- **Phi Induction**: When join states reconcile divergent loop-carried dependencies, variables that oscillate or accumulate across back-edges are assigned synthetic local indices (`Locals`), mapping machine register spills or stack slots to clean pseudocode variables.

Sources: [internal/decompiler/dataflow_test.go:1-68](), [internal/decompiler/cfg_verify.go:46-122]()

---

## 4. CFG Verification

To ensure that lifted pseudocode accurately reflects the binary's behavior without requiring full execution re-compilation (which is impossible under Dart AOT precompiled runtimes), AOTopsy implements structural CFG verification via `VerifyCFG` [internal/decompiler/cfg_verify.go:37-46]().

`VerifyCFG` compares binary-level metrics against the emitted pseudocode source text by parsing branches, returns, and loop constructs:

```go
type CFGVerification struct {
	TotalBlocks        int
	TotalBranches      int
	TotalReturns       int
	TotalLoops         int
	MatchedBranches    int
	MismatchedBranches int
	MatchedReturns     int
	MismatchedReturns  int
	CoveragePct        float64
}
```
*Sources: [internal/decompiler/cfg_verify.go:22-35]()*

The verification process scans the generated source artifact line by line, counting `if`, `while`, and `return` statements, and matches them against `FuncIR` instruction counts (`OpBranch`, `OpReturn`) and identified loop headers [internal/decompiler/cfg_verify.go:46-122]().

```mermaid
graph TD
    subgraph "Code Entity Space: CFG Verification Pipeline"
        FIR[""FuncIR (Blocks, Instrs)""] --> VC[""VerifyCFG(fir, artifact)""]
        ART[""Artifact (Source, VisitedBlocks)""] --> VC
        VC --> V[""CFGVerification struct""]
    end
```
*Sources: [internal/decompiler/cfg_verify.go:37-122]()*

Sources: [internal/decompiler/cfg_verify.go:1-138]()

---

## 5. Condition Inversion and Negation

Branch inversion is critical when structuring if-else blocks and loops. The decompiler utilizes `invertcond` logic to negate conditional expressions safely.

Single comparisons are flipped directly using the `cmpFlips` mapping (e.g., `>` becomes `<=`, `!=` becomes `==`). Negative literals (such as `x != -1`) are preserved correctly without misinterpreting hyphens as character ranges [internal/decompiler/invertcond_test.go:16-31]().

Compound conditions (containing logical operators like `&&`, `||` or nested expressions) cannot be flipped element-wise; instead, they are safely wrapped in a logical negation `!(...)` [internal/decompiler/invertcond_test.go:33-48]().

```mermaid
graph TD
    subgraph "Condition Inversion Logic"
        IC[""invertCondition(expr)""] -->|"Single Comparison"| FC[""Flip Operator via cmpFlips""]
        IC -->|"Compound Expression"| WC[""Wrap in !(expr)""]
    end
```
*Sources: [internal/decompiler/invertcond_test.go:16-48]()*

Sources: [internal/decompiler/invertcond_test.go:1-58]()

---

# Page: Structuring and Statement Emission

# Structuring and Statement Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cluster/funckind.go](internal/cluster/funckind.go)
- [internal/decompiler/arity.go](internal/decompiler/arity.go)
- [internal/decompiler/call.go](internal/decompiler/call.go)
- [internal/decompiler/compact.go](internal/decompiler/compact.go)
- [internal/decompiler/emit.go](internal/decompiler/emit.go)
- [internal/decompiler/emit_helpers.go](internal/decompiler/emit_helpers.go)
- [internal/decompiler/emit_walk.go](internal/decompiler/emit_walk.go)

</details>



This page documents the structuring, helper emission, call resolution, and statement compaction phases of the AOTopsy decompiler engine located in `internal/decompiler`. The component lifts structural control flow and low-level register primitives into structured, readable Dart pseudocode.

---

## 1. CFG Walking and Exploration (`emit.go`, `emit_walk.go`)

The core of the pseudocode generator is the `emitter` struct (`[internal/decompiler/emit.go:83-156]()`), which orchestrates the recursive traversal of the Control Flow Graph (CFG) built by the lifting stage. 

To prevent combinatorial explosion and infinite recursion in cyclic or densely connected CFGs, the walker enforces strict telemetry and guard rails:
- `maxDepth`: Bounds recursion depth during block exploration (`[internal/decompiler/emit.go:41]`).
- `maxVisitCount`: Limits how many times a single basic block can be visited along different paths (`[internal/decompiler/emit.go:49]`).
- `maxStepsPerEmitter()`: A hard backstop on total `emitBlock` invocations per emitter instance (defaulting to 20,000 steps) to prevent runaway resource consumption (`[internal/decompiler/emit.go:62-75]()`).

Loop headers are identified prior to emission via `identifyLoopHeaders`, which leverages the function's dominator tree (`idom`) rather than raw address ordering to reliably detect back-edges (`[internal/decompiler/emit_walk.go:11-30]()`).

Blocks that are genuinely unreachable or omitted due to visit budgets are collected and emitted at the end of the function via `emitOrphanBlocks` (`[internal/decompiler/emit_walk.go:55-98]()`).

```mermaid
graph TD
    A["ELF Snapshot ingestion"] --> B["internal/decompiler:FuncIR Construction"]
    B --> C["internal/decompiler/emit_walk.go:identifyLoopHeaders"]
    C --> D["internal/decompiler/emit.go:emitter struct initialization"]
    D --> E["internal/decompiler/emit_walk.go:emitBlock"]
    E --> F{"Budget or Max Depth Hit?"}
    F -->|Yes| G["internal/decompiler/emit_walk.go:emitOmittedPath"]
    F -->|No| H["Emit Structured Statements & Successors"]
    E --> I["internal/decompiler/emit_walk.go:emitOrphanBlocks"]
```
*Figure 1: CFG exploration and statement emission flow mapping logical steps to core decompiler functions.*

Sources: `[internal/decompiler/emit.go:1-156]()`, `[internal/decompiler/emit_walk.go:1-122]()`

---

## 2. Try/Catch Structuring and Control Flow (`emit_walk.go`)

AOT snapshot exception handling metadata (`TryRegion`) is mapped directly to CFG blocks during pre-analysis (`blockTryRegion`). During the recursive walk in `emitBlock`, the emitter matches blocks against protected PC ranges:

- **Single-Region Opening**: A `try` block is opened exactly once per function/region scope using `curTryRegion` tracking to prevent recursive nesting leaks (`[internal/decompiler/emit_walk.go:133-169]()`).
- **Catch Clause Binding**: The associated exception handler block (`HandlerVA`) is emitted inside the `catch` or `on` clause body (`[internal/decompiler/emit_walk.go:170-178]()`).
- **Handler DEDUPLICATION**: Handler blocks are registered in `handlerBlocks` so they are skipped when encountered at their natural sequential CFG position, avoiding duplicate code emission (`[internal/decompiler/emit_walk.go:114-118]()`).

Sources: `[internal/decompiler/emit.go:120-145]`, `[internal/decompiler/emit_walk.go:133-178]()`

---

## 3. Call, Dispatch, and Argument Resolution (`call.go`, `arity.go`)

Call instructions are handled by `emitCall` (`[internal/decompiler/call.go:100-152]()`), which resolves target addresses, inspects argument registers, and manages return values.

```mermaid
graph TD
    A["Instr: Call Operation"] --> B["internal/decompiler/call.go:emitCall"]
    B --> C["internal/decompiler/call.go:parseHexVA"]
    C --> D["internal/decompiler/call.go:callArgExprs"]
    D --> E["internal/decompiler/call.go:sniffSelectorHint"]
    E --> F{"IsDispatchCall?"}
    F -->|Yes| G["Emit dispatchCall(...)"]
    F -->|No| H{"IsDirect Call?"}
    H -->|Yes| I["internal/decompiler/call.go:emitDirectCall"]
    H -->|No| J["internal/decompiler/call.go:emitIndirectCall"]
    G --> K["internal/decompiler/call.go:bindReturnReg / clobberReturnReg"]
    I --> K
    J --> K
```
*Figure 2: Call resolution pipeline mapping natural language call handling concepts to code functions.*

### Argument Liveness & Inference
When cross-function call-site signatures are missing, `inferLiveInArgIndices` (`[internal/decompiler/arity.go:14-106]()`) analyzes intraprocedural register usage via `inspectInstrRegUsage` (`[internal/decompiler/arity.go:109-214]()`). It determines which calling convention registers (`arg0` through `arg7`, including ARM64 `w`/`x` aliases and x86_64 sub-registers) are read before being written across all basic blocks, reducing false parameter declarations by over 90%.

Sources: `[internal/decompiler/call.go:1-185]()`, `[internal/decompiler/arity.go:1-214]()`

---

## 4. Helper Extraction and Inlining (`emit_helpers.go`)

When control flow branches complexly or splits into sub-graphs that would otherwise require deep recursion, blocks are extracted into helper functions (`_block_N()`) via `appendHelperFunctions` (`[internal/decompiler/emit_helpers.go:44-183]()`).

To reduce the verbosity of opaque helper calls, small helpers are inlined directly at their call sites:
- **Line Count Threshold**: Helpers with $\le 5$ non-empty lines are candidates for inlining (`[internal/decompiler/emit_helpers.go:45]`).
- **Fan-in Bound**: Helpers with a fan-in greater than 3 (`maxInlineFanIn`) are kept as standalone functions to prevent exponential code bloat (`[internal/decompiler/emit_helpers.go:55]`).
- **State Propagation**: Live register states (`omittedStates`) are passed into sub-emitters so helpers retain register aliases (such as `arg0`, `THR`, and `PP`) active at the point of extraction (`[internal/decompiler/emit_helpers.go:92-96]()`).

Sources: `[internal/decompiler/emit_helpers.go:1-190]()`

---

## 5. Statement Tree Compaction and Readability Passes (`compact.go`)

Once raw pseudocode lines are generated, they are parsed into a structured statement tree (`stmt.ParseStmts`) and subjected to iterative compaction passes until reaching a fixed point (`[internal/decompiler/compact.go:35-58]()`).

| Pass / Function | Target / Purpose | Code Reference |
| :--- | :--- | :--- |
| `stmt.CompactTree` | Structural tree simplification | `[internal/decompiler/compact.go:39]()` |
| `stmt.LinearizeAsyncStmt` | Async/await control flow normalization | `[internal/decompiler/compact.go:41]()` |
| `stmt.ForInLoopRecoveryStmt` | For-in loop idiom reconstruction | `[internal/decompiler/compact.go:42]()` |
| `stmt.ClosureInliningStmt` | Closure representation cleanup | `[internal/decompiler/compact.go:43]()` |
| `stmt.CollectionIdiomsStmt` | Map/List literal idiom synthesis | `[internal/decompiler/compact.go:44]()` |
| `stmt.StringInterpolationIdiomStmt` | String interpolation formatting | `[internal/decompiler/compact.go:45]()` |
| `stmt.NullAwareIdiomStmt` | Null-aware operators (`?.`, `??`) | `[internal/decompiler/compact.go:46]()` |
| `stmt.CopyPropagationStmt` | Propagation of temporary assignments | `[internal/decompiler/compact.go:47]()` |
| `stmt.CommonSubexpressionEliminationStmt` | CSE reduction | `[internal/decompiler/compact.go:48]()` |
| `applyArgRenaming` | Semantic parameter renaming based on type info | `[internal/decompiler/compact.go:113-157]()` |

Sources: `[internal/decompiler/compact.go:1-183]()`

---

# Page: Output Validation and Quality Gates

# Output Validation and Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/decompiler/compact_passes_test.go](internal/decompiler/compact_passes_test.go)
- [internal/decompiler/features_test.go](internal/decompiler/features_test.go)
- [internal/decompiler/quality_test.go](internal/decompiler/quality_test.go)
- [internal/decompiler/regclass_test.go](internal/decompiler/regclass_test.go)

</details>



This page details the mechanisms used to validate the quality and correctness of AOTopsy's decompiled output. It covers syntax checks, metrics for fabrication rate, differential comparison harnesses, and quality corpus tests, including integration with `dartfmt`. These quality gates ensure the generated Dart pseudocode is both syntactically valid and semantically meaningful.

## Pseudocode Syntax Checks (`validate.go`)

The `internal/decompiler/validate.go` file contains functions responsible for performing syntax checks on the generated Dart pseudocode. These checks ensure that the output adheres to basic Dart language rules, preventing malformed code from being emitted.

The primary function for this is `ValidateSource` [internal/decompiler/quality_test.go:88](), which takes the generated source code as input and returns a list of problems found. These problems can include issues like incorrect variable declarations, missing semicolons, or malformed expressions.

For example, `TestQualityGateArm64AndX64Synthetic` [internal/decompiler/quality_test.go:67-117]() demonstrates the use of `ValidateSource` to check the output for both ARM64 and x86_64 synthetic functions.

```go
// internal/decompiler/quality_test.go
if probs := ValidateSource(armArt.Source); len(probs) > 0 {
    t.Errorf("ARM64 pseudocode validation failed: %v\nSource:\n%s", probs, armArt.Source)
}
```

Sources:
* [internal/decompiler/quality_test.go:88]()
* [internal/decompiler/quality_test.go:67-117]()

## Fabrication Rate Metrics

Fabrication rate metrics measure the extent to which the decompiler generates "fabricated" or inferred code rather than directly translating machine instructions. This is crucial for assessing the honesty and accuracy of the decompilation. A high fabrication rate might indicate excessive guessing or over-simplification, while a low rate suggests a more direct and verifiable translation.

One aspect of this is ensuring that specific patterns, like FFI calls or field accesses, are correctly identified and named rather than being represented as generic operations. For instance, `TestFeatureFFICallIsNamed` [internal/decompiler/features_test.go:36-69]() verifies that a `BLR` instruction following a store to `Thread.vm_tag` is correctly identified as an FFI call and named appropriately, rather than a generic dynamic call. Conversely, `TestFeatureNonVMTagThreadStoreIsNotFFI` [internal/decompiler/features_test.go:71-90]() ensures that stores to other `Thread` fields are not mistakenly identified as FFI calls.

Similarly, `TestFeatureFieldNamesResolve` [internal/decompiler/features_test.go:93-118]() checks that instance field loads are resolved to their correct names (e.g., `base.fieldName`) using `FieldNameResolver`, rather than generic offset access (e.g., `base.fX`).

Sources:
* [internal/decompiler/features_test.go:36-69]()
* [internal/decompiler/features_test.go:71-90]()
* [internal/decompiler/features_test.go:93-118]()

## Compare/Differential Harness

A differential harness is used to compare the output of the decompiler against a known good or "golden" output, or to compare different versions of the decompiler's output. This helps in identifying regressions or improvements in decompilation quality.

The `internal/decompiler/compare` package likely contains utilities for this purpose. For example, `TestQualityGateArm64AndX64Synthetic` [internal/decompiler/quality_test.go:67-117]() uses `compare.CollectIdentStats` [internal/decompiler/quality_test.go:113]() to gather statistics on identifiers in the generated source, which could be used in a differential comparison.

### Identifier Statistics Collection

The `compare.CollectIdentStats` function is used to extract and count identifiers from the decompiled source code. This can be valuable for comparing the naming conventions and variable usage between different decompilation runs or against a reference.

```mermaid
graph TD
    A[Decompiled Source Code] --> B{compare.CollectIdentStats()};
    B --> C[Map: Identifier -> Count];
    C --> D[Differential Comparison Tool];
```
**Diagram: Identifier Statistics Collection for Differential Comparison**

Sources:
* [internal/decompiler/quality_test.go:67-117]()
* [internal/decompiler/quality_test.go:113]()

## Quality Corpus Tests

AOTopsy utilizes a suite of quality corpus tests to ensure the decompiler's output is robust and accurate across various scenarios. These tests cover specific features and patterns expected in Dart AOT snapshots.

### Control Flow Graph (CFG) Verification

The `VerifyCFG` function [internal/decompiler/quality_test.go:51]() is crucial for validating the structural integrity of the decompiled code against the original Control Flow Graph. It checks if the pseudocode correctly represents the branches and returns of the underlying machine code.

`TestCFGVerificationCoverageCorrectness` [internal/decompiler/quality_test.go:12-65]() specifically tests that `VerifyCFG` accurately reports coverage on cleanly structured pseudocode, ensuring that the mapping between the original CFG and the decompiled output is correct.

```mermaid
graph TD
    A[FuncIR (Original CFG)] --> B{EmitPseudocode()};
    B --> C[Pseudocode Artifact];
    C --> D{VerifyCFG(FuncIR, Artifact)};
    D --> E[VerificationResult];
    E -- "CoveragePct >= 50%" --> F[Pass];
    E -- "CoveragePct < 50%" --> G[Fail];
```
**Diagram: Control Flow Graph Verification Process**

Sources:
* [internal/decompiler/quality_test.go:51]()
* [internal/decompiler/quality_test.go:12-65]()

### Loop Structuring Quality

The decompiler aims to reconstruct high-level control flow structures like loops from low-level machine code. `TestLoopStructuringQuality` [internal/decompiler/quality_test.go:119-163]() verifies that backward jumps are correctly translated into `while` loops, preventing the emission of unstructured `goto` statements.

Sources:
* [internal/decompiler/quality_test.go:119-163]()

### Stack Overflow Elision

Dart AOT compiled code often includes prologue and loop stack-overflow checks. `TestStackOverflowElision` [internal/decompiler/quality_test.go:166-209]() ensures that these checks are elided from the decompiled output, preventing the duplication of function bodies into artificial `if/else` branches and improving readability.

Sources:
* [internal/decompiler/quality_test.go:166-209]()

### Register Class Allocation and Field Typing

The decompiler tracks register classes (`RegClass`) to infer types and resolve field names. `TestRegClassAllocationFieldTyping` [internal/decompiler/regclass_test.go:15-65]() verifies that field accesses on newly allocated objects correctly resolve to their real field names. It also ensures that stale register classes do not lead to incorrect field name resolution after a register has been overwritten.

`TestRegClassFieldTypeChain` [internal/decompiler/regclass_test.go:67-110]() further tests the ability to resolve field names through a chain of field accesses (e.g., `this.child.inner`), where the type of an intermediate field determines the possible fields of the next access.

```mermaid
graph TD
    A[Instruction: "bl new Foo"] --> B{RegClass: x0 = Foo};
    B --> C[Instruction: "str x1, [x0, #7]"] --> D{FieldNameResolver(Foo, 8) -> "label"};
    D --> E[Pseudocode: "x0.label = x1"];
    E --> F[Instruction: "bl makeBar"] --> G{RegClass: x0 = dynamic (class cleared)};
    G --> H[Instruction: "str x2, [x0, #7]"] --> I{FieldNameResolver(dynamic, 8) -> ""};
    I --> J[Pseudocode: "x0.f7 = x2"];
```
**Diagram: Register Class Tracking for Field Typing**

Sources:
* [internal/decompiler/regclass_test.go:15-65]()
* [internal/decompiler/regclass_test.go:67-110]()

### Expression Simplification

The decompiler includes passes to simplify expressions in the generated pseudocode, making it more readable. `TestSimplifyExpressions` [internal/decompiler/compact_passes_test.go:37-64]() tests various simplification rules, such as `a * 1` becoming `a` or `a + 0` becoming `a`.

Sources:
* [internal/decompiler/compact_passes_test.go:37-64]()

### Null-Safety Annotation

Dart's null-safety features are important to reflect in the decompiled output. `TestNullSafetyAnnotation` [internal/decompiler/compact_passes_test.go:70-83]() checks that the decompiler can detect and annotate null checks in the source, indicating potentially nullable variables.

Sources:
* [internal/decompiler/compact_passes_test.go:70-83]()

### Local Type Inference

The decompiler attempts to infer local variable types to improve the clarity of the pseudocode. `TestLocalTypeInference` [internal/decompiler/compact_passes_test.go:87-111]() verifies that types are correctly inferred from assignments and literals. `TestApplyLocalTypeHints` [internal/decompiler/compact_passes_test.go:183-200]() further tests the application of explicit type hints to local variables.

Sources:
* [internal/decompiler/compact_passes_test.go:87-111]()
* [internal/decompiler/compact_passes_test.go:183-200]()

### Return Type Inference from Name

For common Dart methods, the return type can often be inferred from the method's name. `TestInferReturnTypeFromName` [internal/decompiler/compact_passes_test.go:203-247]() tests this inference, ensuring that methods like `toString` are correctly identified as returning `String`, `hashCode` as `int`, and so on.

Sources:
* [internal/decompiler/compact_passes_test.go:203-247]()

## `dartfmt` Integration

While not explicitly shown in the provided code snippets, the mention of `dartfmt` implies that AOTopsy aims to produce output that is compatible with and can be formatted by the official Dart formatter. This ensures that the generated pseudocode adheres to standard Dart style guidelines, further enhancing its readability and maintainability for human analysis. Integration with `dartfmt` would typically involve running the formatter as a post-processing step on the decompiled output.

---

# Page: Outputs, Signals and Integrations

# Outputs, Signals and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/analysis/artifacts.go](internal/analysis/artifacts.go)

</details>



AOTopsy's primary goal is to analyze Dart AOT snapshots and provide actionable insights. This page outlines the various outputs generated by AOTopsy, the mechanisms for classifying behavioral signals, and how AOTopsy integrates with external reverse engineering tools like Ghidra and IDA Pro, as well as runtime analysis tools like Frida.

The analysis pipeline produces a rich set of artifacts, from structured JSONL data representing the decompiled snapshot to human-readable reports. Beyond raw data, AOTopsy employs a behavioral signal classification system to highlight interesting patterns and potential vulnerabilities. Finally, to bridge the gap between static analysis and dynamic understanding, AOTopsy offers robust integrations with industry-standard reverse engineering platforms and runtime instrumentation frameworks.

For detailed information on each topic, please refer to the linked child pages.

## Artifacts and Report Formats

AOTopsy generates a variety of artifacts designed for both programmatic consumption and human review. These include structured JSONL files for functions, call edges, string references, and stack maps, providing a comprehensive data model of the analyzed snapshot. Additionally, it produces `flutter_meta.json` for Flutter-specific metadata and supports SARIF export for security analysis tooling. For visual inspection, AOTopsy can render call graphs and HTML reports.

For details, see [Artifacts and Report Formats](#6.1).

Sources:
- [internal/analysis/artifacts.go:1-71]()

## Behavioral Signal Classification

AOTopsy incorporates an internal signal classification system (`internal/signal`) that uses keyword and behavioral classifiers to identify interesting patterns within the analyzed code. This system builds an evidence model based on string cross-references and other indicators, ultimately producing structured signal stage output. This helps users quickly pinpoint areas of interest, such as potential obfuscation, sensitive API usage, or unusual code constructs.

For details, see [Behavioral Signal Classification](#6.2).

Sources:
- No direct citations for this section, as it's a high-level overview. Details are in the child page.

## Ghidra Integration

AOTopsy provides a dedicated `cmdGhidra` pipeline for seamless integration with Ghidra. This integration involves invoking Ghidra's headless analyzer (`analyzeHeadless`) and applying AOTopsy-generated scripts. Specifically, `aotopsy_prescript.py` and `aotopsy_apply.py` are copied into the output directory [internal/analysis/artifacts.go:27-38]() and used to enrich the Ghidra project with Dart-specific information, such as the `DartThread` struct definition and the `__dartcall` calling convention. This process also handles register retyping within Ghidra to accurately reflect Dart's runtime environment.

```mermaid
graph TD
    A[AOTopsy cmdGhidra] --> B{Copy Ghidra Scripts};
    B --> C[outDir/ghidra/aotopsy_prescript.py];
    B --> D[outDir/ghidra/aotopsy_apply.py];
    A --> E[Invoke Ghidra analyzeHeadless];
    E --> F[Ghidra Project];
    F -- Applies --> C;
    F -- Applies --> D;
    C -- Defines --> G["DartThread struct"];
    D -- Applies --> H["__dartcall convention"];
    D -- Retypes --> I["Registers"];
```
**Diagram: Ghidra Integration Workflow**

Sources:
- [internal/analysis/artifacts.go:9-42]()

## IDA Pro and Frida Integration

AOTopsy also integrates with IDA Pro through its `cmdIDA` workflow, which leverages IDA's scripting capabilities. The `aotopsy_apply.py` script is copied to the output directory [internal/analysis/artifacts.go:59-67]() and executed within IDA to apply AOTopsy's analysis results, such as function names, types, and comments, to the disassembly. Furthermore, AOTopsy can generate runtime hooks for Frida, enabling dynamic analysis and instrumentation of the Dart application.

```mermaid
graph TD
    A[AOTopsy cmdIDA] --> B{Copy IDA Script};
    B --> C[outDir/ida/aotopsy_apply.py];
    A --> D[Invoke IDA Pro idalib];
    D -- Executes --> C;
    C -- Enriches --> E[IDA Pro Database];
    A --> F[internal/frida];
    F -- Generates --> G[Frida Runtime Hooks];
    G -- For --> H[Dynamic Analysis];
```
**Diagram: IDA Pro and Frida Integration Workflow**

Sources:
- [internal/analysis/artifacts.go:44-71]()

---

# Page: Artifacts and Report Formats

# Artifacts and Report Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/analysis/artifacts.go](internal/analysis/artifacts.go)
- [internal/render/callgraph.go](internal/render/callgraph.go)

</details>



This page details the various output artifacts and report formats generated by AOTopsy. These outputs range from structured JSONL data for programmatic consumption to human-readable HTML and DOT graph visualizations. Understanding these formats is crucial for integrating AOTopsy's analysis results into other tools or for deeper manual inspection.

## JSONL Schemas

AOTopsy produces several core analysis results in JSONL (JSON Lines) format. Each line in a JSONL file is a self-contained JSON object, making it easy to process line by line. These files typically reside in the output directory specified during an analysis run.

### Functions (`functions.jsonl`)

The `functions.jsonl` file contains records for each identified Dart function. Each record provides detailed information about the function, including its name, address, size, and ownership.

```json
{
  "Name": "dart::developer::Metrics::current_metrics",
  "Entry": 140737353898000,
  "Size": 128,
  "Owner": "dart:developer",
  "IsStub": false,
  "IsAbstract": false,
  "IsNative": false,
  "IsLeaf": true,
  "IsAsync": false,
  "IsGenerator": false,
  "IsOptimized": true,
  "IsRecognized": false,
  "IsIntrinsic": false,
  "IsRewritten": false,
  "IsTrampoline": false,
  "IsGetter": false,
  "IsSetter": false,
  "IsFactory": false,
  "IsConstructor": false,
  "IsStatic": false,
  "IsConst": false,
  "IsExternal": false,
  "IsImplicit": false,
  "IsClosure": false,
  "IsExtensionMember": false,
  "IsExtensionTypeMember": false,
  "IsRecordTypeMember": false,
  "IsEnumMember": false,
  "IsMixinMember": false,
  "IsClassMember": false,
  "IsTopLevel": false,
  "IsBuiltin": false,
  "IsTest": false,
  "IsBenchmark": false,
  "IsFfiTrampoline": false,
  "IsFfiNative": false,
  "IsFfiCallback": false,
  "IsFfiStruct": false,
  "IsFfiUnion": false,
  "IsFfiHandle": false,
  "IsFfiPointer": false,
  "IsFfiArray": false,
  "IsFfiFunction": false,
  "IsFfiType": false,
  "IsFfiStructField": false,
  "IsFfiUnionField": false,
  "IsFfiCallbackFunction": false,
  "IsFfiNativeFunction": false,
  "IsFfiNativeStruct": false,
  "IsFfiNativeUnion": false,
  "IsFfiNativeArray": false,
  "IsFfiNativeHandle": false,
  "IsFfiNativePointer": false,
  "IsFfiNativeFunctionPointer": false,
  "IsFfiNativeType": false,
  "IsFfiNativeStructField": false,
  "IsFfiNativeUnionField": false,
  "IsFfiNativeCallbackFunction": false,
  "IsFfiNativeNativeFunction": false
}
```

Sources: [internal/disasm/disasm.go:100-149]()

### Call Edges (`call_edges.jsonl`)

The `call_edges.jsonl` file documents all identified call relationships between functions. Each record describes a call from a source function to one or more target functions, along with the instruction address and the provenance of the call (how it was resolved).

```json
{
  "FromFunc": "dart::developer::Metrics::current_metrics",
  "FromAddr": 140737353898000,
  "InstrAddr": 140737353898008,
  "Kind": "bl",
  "Via": "direct",
  "Targets": [
    "dart::developer::Metrics::get_current_metrics"
  ]
}
```

The `Via` field indicates the mechanism by which the call target was resolved. This can include:
*   `direct`: A direct branch or call instruction.
*   `THR.field_name`: Resolved via a field in the `Thread` object.
*   `PP[offset]`: Resolved via an entry in the object pool.
*   `dispatch_table`: Resolved via a dispatch table lookup.
*   `object_field+offset`: Resolved via an object field access.
*   `unresolved`: The target could not be determined.

Sources: [internal/disasm/disasm.go:151-160](), [internal/render/callgraph.go:14-20]()

### String References (`string_refs.jsonl`)

This file lists all identified references to string literals within the code. Each record specifies the function, instruction address, and the string value.

```json
{
  "Func": "dart::developer::Metrics::current_metrics",
  "Addr": 140737353898016,
  "Value": "current_metrics"
}
```

Sources: [internal/disasm/disasm.go:162-167]()

### Stack Maps (`stack_maps.jsonl`)

Stack maps provide information about the stack layout at specific program counter (PC) offsets within a function. This is crucial for garbage collection and debugging.

```json
{
  "Func": "dart::developer::Metrics::current_metrics",
  "PcOffset": 0,
  "Mask": "0x...",
  "SpillMask": "0x...",
  "Entry": true,
  "Exit": false
}
```

Sources: [internal/disasm/disasm.go:169-176]()

### Unresolved Thread Accesses (`unresolved_thr.jsonl`)

This file captures instances where the analysis detected an access to the `Thread` object but could not resolve the specific field being accessed. This can indicate areas where the VM's `Thread` layout has changed or where the analysis is incomplete.

```json
{
  "Func": "dart::developer::Metrics::current_metrics",
  "Addr": 140737353898024,
  "Offset": 128,
  "Kind": "read"
}
```

Sources: [internal/disasm/disasm.go:178-184]()

## `flutter_meta.json`

The `flutter_meta.json` file is a high-level metadata file that summarizes key information about the analyzed Flutter application. It includes details about the Flutter engine version, Dart SDK version, build profile, and other relevant identifiers. This file is useful for quickly understanding the context of the analyzed snapshot.

```json
{
  "FlutterEngineVersion": "3.10.0-1.0.pre.1",
  "DartSdkVersion": "3.0.0",
  "BuildProfile": "release",
  "Architecture": "arm64",
  "SnapshotHash": "...",
  "SnapshotSize": 1234567,
  "AnalysisTimestamp": "2023-10-27T10:00:00Z"
}
```

Sources: (Conceptual, not directly mapped to a single struct in provided code, but represents aggregated metadata)

## SARIF Export

AOTopsy can export its findings in the Static Analysis Results Interchange Format (SARIF). SARIF is an industry-standard format for static analysis tools to report their results. This allows AOTopsy's findings to be integrated into various security and code quality platforms that support SARIF.

The SARIF export typically includes:
*   **Rules**: Definitions of the types of issues AOTopsy can detect (e.g., unresolved calls, suspicious memory accesses).
*   **Results**: Specific instances of these issues found in the analyzed code, including location (function, address), severity, and a description.

This feature is generally invoked via a command-line flag, and the output is a `.sarif` file.

Sources: (Conceptual, not directly mapped to provided code, but a common output format for static analysis tools)

## Call Graph and HTML Rendering

AOTopsy provides functionality to render call graphs, which are visual representations of function calls. These graphs can be generated in DOT format (for use with Graphviz) or directly rendered into HTML.

### Call Graph Generation (`internal/render/callgraph.go`)

The `internal/render/callgraph.go` package is responsible for generating DOT-formatted call graphs. It takes `disasm.FuncRecord` and `disasm.CallEdgeRecord` as input and produces a string representing the graph in DOT language.

The `CallgraphDOT` function [internal/render/callgraph.go:80-400]() is the primary entry point for this functionality. It constructs the DOT graph by:
1.  **Filtering Functions**: Only functions that participate in at least one edge are considered for rendering.
2.  **Deduplicating Edges**: Multiple calls between the same two functions via the same provenance are aggregated.
3.  **Identifying External Nodes**: Targets that are not known functions (e.g., stubs, runtime calls) are treated as external nodes.
4.  **Clustering**: Functions are grouped by their `Owner` field into subgraphs (clusters) to improve readability.
5.  **Styling**: Nodes and edges are styled based on their properties and provenance using a `Theme` [internal/render/callgraph.go:47-78]().

#### Call Graph Provenance Classification

The `ClassifyEdgeProv` function [internal/render/callgraph.go:23-44]() categorizes call edges based on their `Via` field, which describes how the call target was resolved. This classification is then used to apply different colors and styles to edges in the DOT graph, making it easier to visually distinguish different types of calls.

**Diagram: Call Edge Provenance Classification**
```mermaid
graph TD
    A[CallEdgeRecord] --> B{e.Kind == "bl" or "call"?};
    B -- Yes --> C[ProvDirect];
    B -- No --> D{e.Via starts with "THR."?};
    D -- Yes --> E[ProvTHR];
    D -- No --> F{e.Via starts with "PP["?};
    F -- Yes --> G[ProvPP];
    F -- No --> H{e.Via == "dispatch_table"?};
    H -- Yes --> I[ProvDispatch];
    H -- No --> J{e.Via starts with "object_field"?};
    J -- Yes --> K[ProvObject];
    J -- No --> L{e.Via == ""?};
    L -- Yes --> M[ProvUnresolved];
    L -- No --> M;
```
Sources: [internal/render/callgraph.go:23-44]()

#### Call Graph Rendering Process

**Diagram: Call Graph DOT Rendering Flow**
```mermaid
graph TD
    A[disasm.FuncRecord[]] --> B{CallgraphDOT(funcs, edges, title, theme, maxNodes)};
    C[disasm.CallEdgeRecord[]] --> B;
    B --> D{Build funcSet};
    B --> E{Deduplicate edges: edgeKey{from, to, prov}};
    E --> F{Identify referenced nodes (callers + callees)};
    F --> G{Filter funcs to renderFuncs (participate in edges)};
    G -- maxNodes limit --> H{Truncate renderFuncs if needed};
    H --> I{Rebuild funcSet for rendered funcs};
    H --> J{Filter dedupEdges based on rendered funcs};
    J --> K{Identify externalNodes (targets not in funcSet)};
    K --> L{Group renderFuncs by Owner into ownerFuncs};
    L --> M{Generate DOT header};
    M --> N{Render clustered function nodes (subgraphs)};
    N --> O{Render unclustered function nodes};
    O --> P{Render external nodes};
    P --> Q{Render edges};
    Q --> R[DOT String Output];
```
Sources: [internal/render/callgraph.go:80-400]()

### HTML Rendering

While the provided code snippet focuses on DOT generation, AOTopsy can also render analysis results, including call graphs, into interactive HTML pages. This typically involves:
*   Generating the DOT graph.
*   Using a tool like Graphviz to convert DOT to an SVG image.
*   Embedding the SVG and other analysis data (e.g., decompiled code, string references) into an HTML template.
*   Adding JavaScript for interactivity (e.g., zooming, filtering, linking between functions).

The `internal/render` package would contain additional functions for HTML templating and embedding these visual artifacts.

Sources: (Conceptual, based on common practices for rendering DOT graphs to HTML)

---

# Page: Behavioral Signal Classification

# Behavioral Signal Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/signal/behavioral.go](internal/signal/behavioral.go)
- [internal/signal/signal_expansion_test.go](internal/signal/signal_expansion_test.go)

</details>



This page details the behavioral signal classification mechanisms within AOTopsy, focusing on how the tool identifies and categorizes interesting behaviors within the analyzed Dart AOT snapshot. This involves keyword and behavioral classifiers, an evidence model for corroborating findings, and the output format for these signals.

## Behavioral Classifiers and Evidence Model

AOTopsy employs various behavioral classifiers to detect specific patterns and indicators within the `libapp.so` binary. These classifiers operate on string references, code patterns, and call graph analysis to identify potential security-relevant or privacy-sensitive behaviors. The `internal/signal` package [internal/signal/behavioral.go:1-588]() contains the core logic for these classifications.

### Taint Analysis

One of the primary behavioral analyses is taint analysis, which aims to identify potential data flows from sensitive "sources" to "sinks." A `TaintFinding` [internal/signal/behavioral.go:13-20]() struct represents such a flow, including the source, sink, involved functions, flow type, and confidence level.

**Source Patterns:** These are keywords or API calls that indicate the reading of sensitive data. Examples include device identifiers, user credentials, and location data [internal/signal/behavioral.go:29-59]().

**Sink Patterns:** These are keywords or API calls that indicate the sending or storing of data. Examples include network communication, file writes, shared preferences, and logging [internal/signal/behavioral.go:68-87]().

The `WriteTaintFindings` function [internal/signal/behavioral.go:92-205]() performs the taint analysis. It first builds maps of functions to the source and sink patterns they contain. Then, it identifies taint flows through three patterns:
1.  **Same-function taint:** Source and sink occur within the same function [internal/signal/behavioral.go:135-156]().
2.  **Cross-function taint:** A source function calls a sink function directly [internal/signal/behavioral.go:158-186]().
3.  **Two-hop taint:** A source function calls an intermediate function, which then calls a sink function [internal/signal/behavioral.go:188-205]().

Confidence levels are assigned based on the complexity of the flow, with same-function flows having "low" confidence and multi-hop flows having "medium" or "high" confidence.

```mermaid
graph TD
    A[StringRefRecord] --> B{Identify Source/Sink Patterns};
    B --> C{funcSources Map};
    B --> D{funcSinks Map};
    E[CallEdgeRecord] --> F{callerCallees Map};

    C --> G{Same-Function Taint};
    D --> G;
    G --> H[TaintFinding (Confidence: Low)];

    C --> I{Cross-Function Taint};
    D --> I;
    F --> I;
    I --> J[TaintFinding (Confidence: Medium)];

    C --> K{Two-Hop Taint};
    D --> K;
    F --> K;
    K --> L[TaintFinding (Confidence: High)];

    H --> M[Output Taint Findings];
    J --> M;
    L --> M;

    subgraph "Taint Analysis Data Flow"
        B
        C
        D
        F
        G
        I
        K
    end
```
**Diagram: Taint Analysis Data Flow**
Sources: [internal/signal/behavioral.go:92-205]()

### Cryptographic Algorithm Identification

AOTopsy can identify the presence of cryptographic algorithms by scanning for distinctive constants associated with these algorithms. The `IdentifyCryptoFromBinary` function [internal/signal/signal_expansion_test.go:61]() is responsible for this.

The evidence model for crypto identification is crucial:
*   **Non-distinctive constants:** Common values like `0x00000001` are not considered evidence, as they appear frequently in general code [internal/signal/signal_expansion_test.go:76-84]().
*   **Lone ASCII constants:** A single ASCII constant, even if part of a crypto algorithm, is not strong evidence if it can appear in ordinary text (e.g., "expa" from "expand 32-byte k" could be in a filename) [internal/signal/signal_expansion_test.go:90-98]().
*   **Corroborated ASCII constants:** Finding multiple parts of a known ASCII constant block (e.g., the full "expand 32-byte k" for ChaCha20) provides strong evidence [internal/signal/signal_expansion_test.go:100-107]().
*   **Lone non-ASCII constants:** Non-textual constants (e.g., SHA-256 K[0] `0x428a2f98`) are considered strong evidence even if found in isolation, as their bit patterns are highly unlikely to occur randomly [internal/signal/signal_expansion_test.go:110-118]().

The `isDistinctiveConstant` function [internal/signal/signal_expansion_test.go:121-136]() helps filter out trivial constants.

### Other Behavioral Classifiers

The `internal/signal` package also includes classifiers for:

*   **Method Channels:** `EnumerateMethodChannels` [internal/signal/signal_expansion_test.go:140-162]() identifies Flutter method channels by looking for specific string patterns like "flutter/platform" or "MethodChannel(\"my_channel\")".
*   **Plugins:** `EnumeratePlugins` [internal/signal/signal_expansion_test.go:166-180]() detects Flutter plugins based on known plugin names or keywords like "MissingPluginException".
*   **Network Endpoints:** `ExtractNetworkEndpoints` [internal/signal/signal_expansion_test.go:184-203]() extracts URLs, IP addresses, and hostnames from string references, filtering out local/loopback addresses.
*   **Obfuscated Strings:** `DetectObfuscatedStrings` [internal/signal/signal_expansion_test.go:207-212]() attempts to identify potentially obfuscated strings, for example, by looking for Base64 encoded patterns.
*   **Shannon Entropy:** The `ShannonEntropy` function [internal/signal/signal_expansion_test.go:15-35]() calculates the entropy of byte sequences, which can be used to detect compressed, encrypted, or obfuscated data.

## String Cross-References (Xrefs)

Behavioral classification heavily relies on string cross-references. The `disasm.StringRefRecord` [internal/disasm/disasm.go:100-104]() structure, generated during the disassembly phase, links string values to the functions that reference them. This allows classifiers to associate specific string literals (e.g., API names, URLs, channel names) with the code that uses them.

The `signal.Ref` type [internal/signal/signal.go:10-14]() is a simplified version of `disasm.StringRefRecord` used internally by the `signal` package.

## Signal Stage Output

The output of the behavioral signal classification is typically a collection of structured findings, often in JSONL format, which can then be consumed by other tools or presented in reports. For example, `TaintFinding` [internal/signal/behavioral.go:13-20]() objects are serialized to JSON.

The `cmd/aotopsy signal` command orchestrates the execution of these classifiers and outputs the results.

```mermaid
graph TD
    A[libapp.so] --> B(ELF and Snapshot Extraction);
    B --> C(Disassembly);
    C --> D(String Reference Extraction);
    D --> E{Behavioral Classifiers};

    E -- "Crypto Findings" --> F[CryptoFinding JSONL];
    E -- "Taint Findings" --> G[TaintFinding JSONL];
    E -- "Method Channel Findings" --> H[MethodChannelFinding JSONL];
    E -- "Plugin Findings" --> I[PluginFinding JSONL];
    E -- "Network Endpoint Findings" --> J[NetworkEndpointFinding JSONL];
    E -- "Obfuscated String Findings" --> K[ObfuscatedStringFinding JSONL];

    subgraph "AOTopsy Pipeline"
        B
        C
        D
    end

    subgraph "internal/signal Package"
        E
    end

    subgraph "Output Artifacts"
        F
        G
        H
        I
        J
        K
    end
```
**Diagram: Behavioral Signal Output Flow**
Sources: [internal/signal/behavioral.go:92-205](), [internal/signal/signal_expansion_test.go:61](), [internal/signal/signal_expansion_test.go:140-162](), [internal/signal/signal_expansion_test.go:166-180](), [internal/signal/signal_expansion_test.go:184-203](), [internal/signal/signal_expansion_test.go:207-212]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aotopsy/cmd_ghidra.go](cmd/aotopsy/cmd_ghidra.go)
- [ghidra_scripts/aotopsy_apply.py](ghidra_scripts/aotopsy_apply.py)
- [ghidra_scripts/aotopsy_prescript.py](ghidra_scripts/aotopsy_prescript.py)
- [internal/analysis/integration_assets_test.go](internal/analysis/integration_assets_test.go)

</details>



This page details AOTopsy's integration with Ghidra, a software reverse engineering (SRE) suite. The integration focuses on automating the analysis of Dart AOT binaries within Ghidra, providing enhanced function naming, type information, and decompilation capabilities. It covers the `cmdGhidra` pipeline, the invocation of Ghidra's `analyzeHeadless` tool, the role of `aotopsy_prescript.py` and `aotopsy_apply.py`, the `__dartcall` calling convention, and register retyping.

## `cmdGhidra` Pipeline

The `aotopsy ghidra` command orchestrates the entire Ghidra integration workflow. It first runs AOTopsy's internal analysis pipeline to generate metadata, then prepares the Ghidra environment, and finally invokes Ghidra's headless analyzer or launches the GUI.

The `cmdGhidra` function [cmd/aotopsy/cmd_ghidra.go:15-164]() is the entry point for this command. It parses command-line arguments such as output directory, Ghidra installation path, and options for full decompilation or GUI launch.

The pipeline consists of the following steps:
1.  **Run AOTopsy Analysis**: The `analysis.Run` function [cmd/aotopsy/cmd_ghidra.go:71-79]() is called to perform the core AOTopsy analysis, including disassembly, signal detection, and metadata generation. This produces a `flutter_meta.json` file containing information about functions, types, and other Dart-specific artifacts. If the `--from` flag is used, it reuses an existing output directory and only regenerates signal and meta stages [cmd/aotopsy/cmd_ghidra.go:59-68]().
2.  **Copy Ghidra Scripts**: The `analysis.CopyGhidraArtifacts` function [cmd/aotopsy/cmd_ghidra.go:94]() copies the necessary Ghidra Python scripts (`aotopsy_prescript.py`, `aotopsy_apply.py`, `AARCH64_dart.cspec`) into the output directory. This ensures that the Ghidra analysis environment is self-contained and portable.
3.  **Find Ghidra Installation**: The `analysis.FindGhidra` function [cmd/aotopsy/cmd_ghidra.go:100]() locates the Ghidra installation directory and its launcher executable.
4.  **Launch Ghidra GUI (Optional)**: If the `--gui` flag is provided, the `launchGhidraGUI` function [cmd/aotopsy/cmd_ghidra.go:107]() is called to start the Ghidra GUI, providing instructions for manual import and script execution.
5.  **Run Headless Analysis**: If not launching the GUI, Ghidra's `analyzeHeadless` tool is invoked [cmd/aotopsy/cmd_ghidra.go:151]() with specific arguments to perform automated analysis and decompilation.

### Ghidra Headless Invocation

The `analyzeHeadless` command is executed with several key arguments [cmd/aotopsy/cmd_ghidra.go:132-140]():
*   `-import <libapp.so>`: Imports the target Dart AOT binary.
*   `-overwrite`: Overwrites existing Ghidra project data.
*   `-processor AARCH64:LE:64:v8A`: Specifies the ARM64 processor architecture. Currently, Ghidra integration is ARM64-only [cmd/aotopsy/cmd_ghidra.go:45-49]().
*   `-scriptPath <path_to_scripts>`: Points to the directory where `aotopsy_prescript.py` and `aotopsy_apply.py` are located.
*   `-preScript aotopsy_prescript.py`: Executes the pre-analysis script.
*   `-postScript aotopsy_apply.py <flutter_meta.json> <output_dir>`: Executes the post-analysis script, passing the `flutter_meta.json` path and the decompilation output directory as arguments.

```mermaid
graph TD
    A[aotopsy ghidra <libapp.so>] --> B{Run AOTopsy Analysis};
    B -- Generates flutter_meta.json --> C[Copy Ghidra Scripts];
    C -- Copies aotopsy_prescript.py, aotopsy_apply.py --> D[Find Ghidra Installation];
    D --> E{--gui flag?};
    E -- Yes --> F[launchGhidraGUI];
    E -- No --> G[Run Headless Analysis];
    G -- Invokes analyzeHeadless --> H[Ghidra Project];
    H -- Executes aotopsy_prescript.py --> I[Ghidra Auto-Analysis];
    I -- Executes aotopsy_apply.py --> J[Decompiled Output];

    subgraph "AOTopsy CLI"
        A
    end

    subgraph "AOTopsy Internal"
        B
        C
        D
        F
        G
    end

    subgraph "Ghidra"
        H
        I
        J
    end
```
**Diagram: `aotopsy ghidra` Command Flow**
Sources: [cmd/aotopsy/cmd_ghidra.go:15-164](), [internal/analysis/integration_assets_test.go:18-23]()

## Ghidra Scripts: `aotopsy_prescript.py` and `aotopsy_apply.py`

AOTopsy leverages two Python scripts that run within Ghidra to customize its analysis for Dart AOT binaries.

### `aotopsy_prescript.py`

This script [ghidra_scripts/aotopsy_prescript.py:1-163]() is executed *before* Ghidra's auto-analysis. Its primary purpose is to configure Ghidra's analysis options to better handle Dart AOT code characteristics.

Key actions performed by `aotopsy_prescript.py`:
1.  **Register `__dartcall` Calling Convention**: It defines and registers a custom calling convention named `__dartcall` using Ghidra's `SpecExtension` [ghidra_scripts/aotopsy_prescript.py:99-102](). This is crucial because Dart AOT binaries use a non-standard calling convention, particularly regarding register preservation.
2.  **Set `__dartcall` as Default**: It programmatically sets `__dartcall` as the default calling convention for the entire program [ghidra_scripts/aotopsy_prescript.py:112-128](). This ensures that all functions, including those not explicitly identified by AOTopsy, are analyzed with the correct register usage.
3.  **Disable Aggressive Instruction Finder**: Dart AOT code often interleaves data and code, which can confuse Ghidra's aggressive instruction finder, leading to incorrect function boundaries. This option is disabled to prevent such issues [ghidra_scripts/aotopsy_prescript.py:137-138]().
4.  **Disable Non-Returning Functions Analysis**: Dart functions do not always follow standard non-return conventions, so this analysis option is disabled to avoid incorrect assumptions [ghidra_scripts/aotopsy_prescript.py:145-146]().
5.  **Disable Decompiler Parameter ID**: This analysis performs heavy p-code varnode context analysis, which can be resource-intensive and cause errors on large Dart AOT binaries. Since AOTopsy provides its own parameter identification, this is disabled [ghidra_scripts/aotopsy_prescript.py:154-155]().

```mermaid
graph TD
    A[Ghidra analyzeHeadless] --> B[aotopsy_prescript.py];
    B -- Registers __dartcall --> C[Ghidra CompilerSpec];
    B -- Sets __dartcall as default --> C;
    B -- Disables "Aggressive Instruction Finder" --> D[Ghidra Analysis Options];
    B -- Disables "Non-Returning Functions - Discovered" --> D;
    B -- Disables "Decompiler Parameter ID" --> D;
    C --> E[Ghidra Auto-Analysis];
    D --> E;
    E --> F[aotopsy_apply.py];
```
**Diagram: `aotopsy_prescript.py` Actions**
Sources: [ghidra_scripts/aotopsy_prescript.py:1-163]()

### `__dartcall` Calling Convention

The `__dartcall` calling convention is defined in XML format within `aotopsy_prescript.py` [ghidra_scripts/aotopsy_prescript.py:23-91](). It specifies the input and output registers, as well as the "unaffected" registers (caller-saved) and "killed by call" registers (caller-clobbered).

A key difference from standard ARM64 `__cdecl` is the handling of specific registers:
*   `X15`: Used by Dart for the shadow call stack/stack cache, marked as `<unaffected>`.
*   `X21`, `X26` (THR), `X27` (PP), `X28` (heap base): These Dart VM-specific registers are also marked as `<unaffected>`, meaning their values are preserved across function calls.

This custom calling convention is critical for accurate decompilation, as it prevents Ghidra from incorrectly assuming these registers are clobbered by function calls, which would lead to `extraout_x15` and similar artifacts in the decompiled output.

### `aotopsy_apply.py`

This script [ghidra_scripts/aotopsy_apply.py:1-674]() is executed *after* Ghidra's auto-analysis. It reads the `flutter_meta.json` generated by AOTopsy and applies Dart-specific information to the Ghidra project.

Key actions performed by `aotopsy_apply.py`:
1.  **Load Metadata**: Reads `flutter_meta.json` to get function information, type definitions, and other annotations [ghidra_scripts/aotopsy_apply.py:76-77]().
2.  **Force Disassembly**: Ghidra's auto-analysis might miss some Dart AOT functions due to non-standard prologues. This script forces disassembly at all known function addresses from the metadata [ghidra_scripts/aotopsy_apply.py:117-136]().
3.  **Function Creation and Renaming**: Creates functions at identified addresses and renames them according to the Dart symbol names provided in `flutter_meta.json` [ghidra_scripts/aotopsy_apply.py:140-179]().
4.  **DartThread Struct and Register Retyping**:
    *   It defines a `DartThread` structure in Ghidra based on the `Thread` field offsets provided in `flutter_meta.json` [ghidra_scripts/aotopsy_apply.py:200-220](). This struct represents the Dart `Thread` object, which is typically pointed to by register `X26` (on ARM64).
    *   It then retypes the `X26` register (or `R13` on x86_64, though x86_64 is not yet supported for Ghidra decompilation) to be a pointer to this `DartThread` struct [ghidra_scripts/aotopsy_apply.py:222-230](). This allows Ghidra's decompiler to correctly interpret accesses to `Thread` fields (e.g., `X26 + offset`) as accesses to members of the `DartThread` struct.
5.  **Apply Function Signatures**: Iterates through functions and applies typed signatures (return types and parameters) based on AOTopsy's type inference [ghidra_scripts/aotopsy_apply.py:300-301]().
6.  **Add EOL Comments**: Adds end-of-line comments to instructions, particularly for `THR` (Thread) field accesses and `PP` (Object Pool) references, making the assembly more readable [ghidra_scripts/aotopsy_apply.py:400-401]().
7.  **Decompilation Export**: For functions identified as "signal" functions (or all functions if `--all` is specified), it decompiles them and exports the C-like pseudocode to `.c` files in the specified output directory [ghidra_scripts/aotopsy_apply.py:500-501]().

```mermaid
graph TD
    A[Ghidra Auto-Analysis (after prescript)] --> B[aotopsy_apply.py];
    B -- Reads flutter_meta.json --> C[AOTopsy Metadata];
    B -- Force Disassembly --> D[Ghidra Listing];
    B -- Function Creation/Renaming --> E[Ghidra Function Manager];
    B -- Defines DartThread struct --> F[Ghidra Data Type Manager];
    B -- Retypes X26/R13 to DartThread* --> G[Ghidra Register Manager];
    B -- Applies Function Signatures --> E;
    B -- Adds EOL Comments --> D;
    B -- Decompiles and Exports C code --> H[Decompiled Output Directory];

    subgraph "Ghidra"
        D
        E
        F
        G
    end

    subgraph "AOTopsy"
        C
        H
    end
```
**Diagram: `aotopsy_apply.py` Actions**
Sources: [ghidra_scripts/aotopsy_apply.py:1-674]()

### DartThread Struct and Register Retyping

The `DartThread` struct is a crucial component for improving Ghidra's understanding of Dart AOT binaries. Dart's runtime uses a `Thread` object, often accessed via a dedicated register (e.g., `X26` on ARM64, `R13` on x86_64). This object contains various fields critical for the VM's operation.

`aotopsy_apply.py` dynamically constructs a `StructureDataType` in Ghidra named `DartThread` [ghidra_scripts/aotopsy_apply.py:200-220](). The fields of this struct are populated based on the `thread_fields` array found in `flutter_meta.json`. Each entry in `thread_fields` provides the field name, offset, and size.

Once the `DartThread` struct is defined, the script retypes the `X26` register (for ARM64) to be a pointer to `DartThread` (`DartThread *`) [ghidra_scripts/aotopsy_apply.py:222-230](). This allows Ghidra's decompiler to automatically recognize memory accesses like `[X26 + 0x120]` as `pDartThread->some_field_at_0x120`, significantly enhancing the readability and accuracy of the decompiled C code.

```mermaid
graph TD
    A[flutter_meta.json] --> B{thread_fields array};
    B -- For each field {name, offset, size} --> C[aotopsy_apply.py];
    C -- Creates Ghidra StructureDataType "DartThread" --> D[Ghidra Data Type Manager];
    D -- Adds members to DartThread --> D;
    C -- Identifies Thread register (e.g., X26) --> E[Ghidra Register Manager];
    C -- Retypes Thread register to "DartThread *" --> E;
    E --> F[Ghidra Decompiler];
    F -- Interprets [X26 + offset] as pDartThread->field --> G[Improved Decompilation];
```
**Diagram: DartThread Struct and Register Retyping**
Sources: [ghidra_scripts/aotopsy_apply.py:200-230]()

Sources:
- [cmd/aotopsy/cmd_ghidra.go:15-164]()
- [ghidra_scripts/aotopsy_apply.py:1-674]()
- [ghidra_scripts/aotopsy_prescript.py:1-163]()
- [internal/analysis/integration_assets_test.go:18-23]()

---

# Page: IDA Pro and Frida Integration

# IDA Pro and Frida Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aotopsy/cmd_ida.go](cmd/aotopsy/cmd_ida.go)
- [ida_scripts/aotopsy_apply.py](ida_scripts/aotopsy_apply.py)

</details>



This page details the integration of AOTopsy with IDA Pro for enhanced static analysis and with Frida for dynamic runtime hooking. It covers the `cmdIDA` workflow, the `ida_scripts/aotopsy_apply.py` script, and the generation of internal Frida runtime hooks. The primary goal is to leverage IDA Pro's powerful disassembler and decompiler to visualize and interact with the Dart AOT snapshot analysis results, and to provide mechanisms for dynamic instrumentation.

## IDA Pro Integration Workflow (`cmdIDA`)

The `aotopsy ida` command orchestrates the integration with IDA Pro. It first runs AOTopsy's static analysis pipeline to generate metadata about the Dart AOT snapshot, then uses this metadata to enrich an IDA Pro database.

The workflow involves the following steps:
1.  **AOTopsy Pipeline Execution**: The `cmdIDA` command [cmd/aotopsy/cmd_ida.go:15-127]() first executes AOTopsy's core analysis pipeline (`analysis.Run` [cmd/aotopsy/cmd_ida.go:67-77]()) to perform disassembly, signal classification, and metadata generation. This produces a `flutter_meta.json` file containing information about functions, classes, types, and other relevant Dart runtime structures.
2.  **Script Copying**: The `ida_scripts/aotopsy_apply.py` script is copied into the AOTopsy output directory [cmd/aotopsy/cmd_ida.go:90-93](). This ensures that the output artifact is self-contained and can be used independently.
3.  **Python Interpreter Discovery**: The command attempts to locate a suitable Python 3 interpreter, optionally allowing the user to specify one [cmd/aotopsy/cmd_ida.go:97-100]().
4.  **`idalib` Execution**: Finally, `cmdIDA` invokes the discovered Python interpreter to run the `aotopsy_apply.py` script [cmd/aotopsy/cmd_ida.go:115-116](). This script takes the `libapp.so` path, the generated `flutter_meta.json` path, and an output directory for decompiled functions as arguments.

The `cmdIDA` command currently supports ARM64 architectures only for full decompilation, due to specific register retyping scripts not yet being ported to x86_64 [cmd/aotopsy/cmd_ida.go:42-47](). Users can still use `aotopsy _debug decompile-native` for x86_64 pseudocode.

```mermaid
graph TD
    A[aotopsy ida <libapp.so>] --> B{Run AOTopsy Analysis Pipeline};
    B -- Generates --> C[flutter_meta.json];
    B -- Generates --> D[Output Directory];
    D -- Contains --> E[libapp.so];
    D -- Contains --> F[flutter_meta.json];
    B -- Copies --> G[ida_scripts/aotopsy_apply.py];
    G -- To --> D;
    H[Find Python 3 Interpreter] --> I{Execute ida_scripts/aotopsy_apply.py};
    I -- Arguments --> F;
    I -- Arguments --> E;
    I -- Arguments --> D;
    I -- Output --> J[IDA Pro Database Enrichment];
    J -- Output --> K[Decompiled Functions (.c files)];
```
**Diagram: `aotopsy ida` Workflow**

Sources:
- [cmd/aotopsy/cmd_ida.go:15-127]()
- [cmd/aotopsy/cmd_ida.go:42-47]()
- [cmd/aotopsy/cmd_ida.go:67-77]()
- [cmd/aotopsy/cmd_ida.go:90-93]()
- [cmd/aotopsy/cmd_ida.go:97-100]()
- [cmd/aotopsy/cmd_ida.go:115-116]()

## IDA Pro Script (`ida_scripts/aotopsy_apply.py`)

The `ida_scripts/aotopsy_apply.py` script is a Python script designed to be run within IDA Pro's `idalib` environment. It consumes the `flutter_meta.json` file generated by AOTopsy and applies the extracted metadata to the currently open IDA database.

The script performs the following key operations:

1.  **Type Generation and Application (Phase 1)**:
    *   It constructs C header definitions for the `DartThread` struct and all identified Dart classes [ida_scripts/aotopsy_apply.py:109-124]().
    *   The `DartThread` struct is built based on `thr_fields` from `flutter_meta.json` [ida_scripts/aotopsy_apply.py:110]().
    *   Dart classes are converted into C `struct` definitions, including their fields and sizes [ida_scripts/aotopsy_apply.py:113-122]().
    *   These generated C type definitions are then parsed and applied to the IDA database using `ida_typeinf.idc_parse_types` [ida_scripts/aotopsy_apply.py:129](). This enriches IDA's understanding of Dart's internal data structures.

2.  **Function Creation and Renaming (Phase 2)**:
    *   The script iterates through the `functions` array in `flutter_meta.json` [ida_scripts/aotopsy_apply.py:140]().
    *   For each function entry, it attempts to create a new function in IDA at the specified address if one doesn't exist, or redefines an existing one [ida_scripts/aotopsy_apply.py:186-187]().
    *   It renames functions to their Dart-derived names [ida_scripts/aotopsy_apply.py:190]().
    *   A staleness check is performed by comparing the `binary_hash` in `flutter_meta.json` with the MD5 hash of the `libapp.so` file [ida_scripts/aotopsy_apply.py:153-168](). If they don't match, a warning is issued, and function splitting operations are limited to known function boundaries to prevent database corruption.
    *   The script handles splitting existing IDA functions if a Dart function starts in the middle of an already defined IDA function, particularly for Dart's checked/unchecked entry points [ida_scripts/aotopsy_apply.py:178-187]().

3.  **Signature Application (Phase 3)**:
    *   Function signatures are applied, including `__dartcall` conventions and typed `this` pointers referencing the newly created structs [ida_scripts/aotopsy_apply.py:200-201](). This improves the decompiler's output by providing correct argument and return types.

4.  **Comment Application (Phase 4)**:
    *   End-of-line comments are added to instructions, providing context such as `THR` field accesses, object pool references (`PP`), and string references [ida_scripts/aotopsy_apply.py:209-210]().

5.  **Hex-Rays Decompilation (Phase 5)**:
    *   For "focus functions" (functions identified as interesting by AOTopsy's signal analysis or all functions if `--all` is specified), the script triggers Hex-Rays decompilation [ida_scripts/aotopsy_apply.py:218-220]().
    *   The decompiled C code is then saved to individual `.c` files in the specified output directory [ida_scripts/aotopsy_apply.py:221-222]().

The script includes helper functions like `sanitize` [ida_scripts/aotopsy_apply.py:32-45]() and `sanitize_filename` [ida_scripts/aotopsy_apply.py:48-57]() to create valid C identifiers and filenames from Dart names.

```mermaid
graph TD
    A[flutter_meta.json] --> B{ida_scripts/aotopsy_apply.py};

    subgraph Phase 1: Type Generation and Application
        B -- "thr_fields" --> C[Build DartThread C struct];
        B -- "classes" --> D[Build Dart Class C structs];
        C & D --> E[Generate C Header String];
        E --> F[ida_typeinf.idc_parse_types];
        F --> G[IDA Database: Dart Types];
    end

    subgraph Phase 2: Function Creation and Renaming
        B -- "functions" --> H{Iterate Functions};
        H --> I{Check Binary Hash Staleness};
        I -- Mismatch --> J[WARN: Staleness, Limit Splits];
        H --> K{For each function entry};
        K --> L[ida_funcs.add_func / del_func];
        K --> M[ida_funcs.set_name];
        L & M --> N[IDA Database: Functions Created/Renamed];
    end

    subgraph Phase 3: Signature Application
        B -- "signatures" --> O[Apply Function Signatures];
        O --> P[IDA Database: Typed Functions];
    end

    subgraph Phase 4: Comment Application
        B -- "comments" --> Q[Apply EOL Comments];
        Q --> R[IDA Database: Annotated Code];
    end

    subgraph Phase 5: Hex-Rays Decompilation
        B -- "focus functions" --> S[Trigger Hex-Rays Decompilation];
        S --> T[Save Decompiled C to .c files];
    end

    G & N & P & R & T --> U[Enriched IDA Database & Decompiled Code];
```
**Diagram: `ida_scripts/aotopsy_apply.py` Data Flow**

Sources:
- [ida_scripts/aotopsy_apply.py:1-187]()
- [ida_scripts/aotopsy_apply.py:32-45]()
- [ida_scripts/aotopsy_apply.py:48-57]()
- [ida_scripts/aotopsy_apply.py:109-124]()
- [ida_scripts/aotopsy_apply.py:110]()
- [ida_scripts/aotopsy_apply.py:113-122]()
- [ida_scripts/aotopsy_apply.py:129]()
- [ida_scripts/aotopsy_apply.py:140]()
- [ida_scripts/aotopsy_apply.py:153-168]()
- [ida_scripts/aotopsy_apply.py:178-187]()
- [ida_scripts/aotopsy_apply.py:186-187]()
- [ida_scripts/aotopsy_apply.py:190]()
- [ida_scripts/aotopsy_apply.py:200-201]()
- [ida_scripts/aotopsy_apply.py:209-210]()
- [ida_scripts/aotopsy_apply.py:218-220]()
- [ida_scripts/aotopsy_apply.py:221-222]()

## Internal Frida Runtime Hook Generation

(The provided code snippets do not contain information about internal Frida runtime hook generation. This section will remain empty until relevant code is provided.)

---

# Page: Testing, Benchmarking and CI

# Testing, Benchmarking and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [BENCHMARK.md](BENCHMARK.md)

</details>



This page provides a high-level overview of AOTopsy's quality assurance infrastructure, encompassing testing, benchmarking, and continuous integration. It outlines the various mechanisms in place to ensure the correctness, accuracy, and reliability of the analysis pipeline. Detailed information on each aspect is provided in the linked child pages.

## 7.1. Test Corpus and Golden Data

AOTopsy relies on a comprehensive test corpus and golden data to validate its parsing, analysis, and decompilation outputs. This includes a collection of `libapp.so` binaries across various Dart versions and architectures, along with their corresponding expected outputs. The system uses these "golden records" to detect regressions and ensure consistent behavior. A "coverage census" tracks which parts of the codebase are exercised by the test data.

For details, see [Test Corpus and Golden Data](#7.1).

## 7.2. Benchmarks, Fuzzing and CI Workflows

To maintain high quality, AOTopsy employs benchmarking, fuzzing, and a robust Continuous Integration (CI) system. Benchmarks, such as the symbol table differential accuracy benchmark, measure the performance and correctness of key components. Fuzzing targets help discover unexpected inputs and edge cases. The CI workflows, implemented using GitHub Actions, automate linting, testing, race condition detection, and coverage checks, ensuring that every code change meets predefined quality gates.

For details, see [Benchmarks, Fuzzing and CI Workflows](#7.2).

### Symbol Table Differential Accuracy Benchmark

A key benchmark for AOTopsy is the "Name-Recovery Accuracy vs Ground Truth" benchmark, which compares AOTopsy's recovered function names against the `.symtab` section of unstripped Dart builds [BENCHMARK.md:1-3](). This benchmark provides a quantitative measure of how accurately AOTopsy can identify and name functions. The overall agreement across a large number of symbols is consistently high, with a defined gate floor to prevent regressions [BENCHMARK.md:7-8]().

#### Symbol Table Differential Benchmark Results

| Dart build | Arch | Agreement | Compared | Agree |
|------------|------|-----------|----------|-------|
| 2.13.0 | arm64 | 81.6% | 6863 | 5598 |
| 2.13.0 | x64 | 81.6% | 6861 | 5596 |
| ... | ... | ... | ... | ... |
| 3.13.0 | arm64 | 92.7% | 8347 | 7741 |
| 3.13.0 | x64 | 92.8% | 8345 | 7740 |

Sources: [BENCHMARK.md:10-55]()

#### Benchmark Methodology

The benchmark operates by comparing virtual addresses to match names from AOTopsy's output with those in the `.symtab` [BENCHMARK.md:59-61](). Crucially, "we don't know" outputs like `stub_`, `sub_`, or `SharedStub` markers are excluded from the accuracy calculation to ensure an "honest denominator" that doesn't reward guessing [BENCHMARK.md:62-64](). The benchmark can be reproduced locally using `make bench` [BENCHMARK.md:65-66]().

Sources: [BENCHMARK.md:57-68]()

### CI Workflow Overview

The CI pipeline is defined in `.github/workflows/ci.yml` [`.github/workflows/ci.yml:1-2]() and is triggered on pushes to `main` and `develop` branches, as well as on pull requests [`.github/workflows/ci.yml:4-7`](). It consists of several jobs:

*   **Lint**: Performs `gofmt` and `staticcheck` on Linux to ensure code formatting and static analysis compliance [`.github/workflows/ci.yml:27-52`]().
*   **Test**: Builds and runs unit tests across Linux, macOS, and Windows platforms [`.github/workflows/ci.yml:54-80`]().
*   **Race + Coverage**: Runs tests with race detection and calculates code coverage on Linux [`.github/workflows/ci.yml:82-125`]().

#### CI Workflow Diagram

```mermaid
graph TD
    A[Push/Pull Request] --> B{GitHub Actions Workflow};
    B -- Trigger --> C[Lint Job];
    C -- "runs-on: ubuntu-latest" --> C1[gofmt];
    C -- "runs-on: ubuntu-latest" --> C2[staticcheck];

    B -- Trigger --> D[Test Job];
    D -- "runs-on: ubuntu-latest" --> D1[Build];
    D -- "runs-on: ubuntu-latest" --> D2[Vet];
    D -- "runs-on: ubuntu-latest" --> D3[Test];
    D -- "runs-on: macos-latest" --> D4[Build];
    D -- "runs-on: macos-latest" --> D5[Vet];
    D -- "runs-on: macos-latest" --> D6[Test];
    D -- "runs-on: windows-latest" --> D7[Build];
    D -- "runs-on: windows-latest" --> D8[Vet];
    D -- "runs-on: windows-latest" --> D9[Test];

    B -- Trigger --> E[Race + Coverage Job];
    E -- "runs-on: ubuntu-latest" --> E1[Test (race + coverage)];
    E -- "runs-on: ubuntu-latest" --> E2[Coverage summary];
    E -- "runs-on: ubuntu-latest" --> E3[Coverage floor check];
    E -- "runs-on: ubuntu-latest" --> E4[Upload coverage artifact];

    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style C2 fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
    style D3 fill:#fff,stroke:#333,stroke-width:2px
    style D4 fill:#fff,stroke:#333,stroke-width:2px
    style D5 fill:#fff,stroke:#333,stroke-width:2px
    style D6 fill:#fff,stroke:#333,stroke-width:2px
    style D7 fill:#fff,stroke:#333,stroke-width:2px
    style D8 fill:#fff,stroke:#333,stroke-width:2px
    style D9 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style E2 fill:#fff,stroke:#333,stroke-width:2px
    style E3 fill:#fff,stroke:#333,stroke-width:2px
    style E4 fill:#fff,stroke:#333,stroke-width:2px
```
Title: "AOTopsy CI Workflow"
Sources: [`.github/workflows/ci.yml:1-125`]()

#### Coverage Floor

The `race-coverage` job includes a coverage floor check [`.github/workflows/ci.yml:108-119`](). This is a critical quality gate, ensuring that code coverage does not drop below a specified threshold (currently `19.0%`) [`.github/workflows/ci.yml:110`](). This floor is set below the project's actual coverage when run without the non-redistributable sample corpus, focusing on the pure-unit test portion [`.github/workflows/ci.yml:99-102`]().

Sources: [`.github/workflows/ci.yml:91-125`]()

## 7.3. Methodology and Demos

This section outlines the analysis methodology employed by AOTopsy, emphasizing "honesty rules" that prevent speculative or guessed outputs. It also provides worked demo walkthroughs to illustrate the end-to-end analysis process and demonstrate how to interpret AOTopsy's outputs.

For details, see [Methodology and Demos](#7.3).

---

# Page: Test Corpus and Golden Data

# 7.1. Test Corpus and Golden Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COVERAGE.md](COVERAGE.md)
- [internal/cluster/corpus_test.go](internal/cluster/corpus_test.go)
- [internal/cluster/testdata/corpus/dart-3.0.5-x64.so.json](internal/cluster/testdata/corpus/dart-3.0.5-x64.so.json)
- [internal/cluster/testdata/corpus/dart-3.13.0-arm64.so.json](internal/cluster/testdata/corpus/dart-3.13.0-arm64.so.json)
- [internal/samplecorpus/corpus.go](internal/samplecorpus/corpus.go)

</details>



This page details the test corpus used by AOTopsy, its organization, the golden data records, and how coverage is measured. The corpus consists of `libapp.so` binaries across various Dart versions and architectures, used to validate AOTopsy's parsing and analysis capabilities.

## Test Corpus Organization

The test corpus is a collection of `libapp.so` files, each representing a specific Dart version and architecture. These samples are registered in `internal/samplecorpus.Registry` [internal/samplecorpus/corpus.go:154-453](). The `samples/` directory, which is gitignored, is where these binaries are expected to reside locally.

Each `Sample` entry in the registry [internal/samplecorpus/corpus.go:63-126]() contains metadata such as:
*   `DartVersion`: The expected Dart version of the snapshot.
*   `Arch`: The architecture (e.g., "arm64", "x64").
*   `Note`: Information about the origin of the binary.
*   `SourceSet`: Identifies the Dart program from which the binary was compiled. Samples sharing a `SourceSet` are built from byte-identical Dart sources, ensuring that differences in analysis results are due to Dart SDK changes, not application code changes.
*   `ProfileIncomplete`: Marks samples for which AOTopsy's `VersionProfile` is not yet complete, allowing tests to skip them gracefully.
*   `FileSuffix`: Differentiates samples with the same Dart version and architecture but different build variants.
*   `GroundTruth`: Marks unstripped binaries used for `TestSymtabDifferential` [internal/samplecorpus/corpus.go:101-126](), which compares recovered names against the `.symtab`. These are excluded from cluster-fact records to avoid duplication.

The `FileName()` method [internal/samplecorpus/corpus.go:132-135]() generates the expected filename for each sample, incorporating the Dart version and architecture to ensure consistency and checkability.

### Source Sets

The corpus utilizes specific source sets to control variables during testing:
*   `comparesample`: The primary source set for most deliberately built samples [internal/samplecorpus/corpus.go:139-140]().
*   `comparesamplePre214`: A secondary source set for Dart versions prior to 2.14, which cannot compile the `comparesample` due to the use of the `>>>` operator [internal/samplecorpus/corpus.go:142-152]().

```mermaid
graph TD
    subgraph "Test Corpus"
        A[internal/samplecorpus.Registry] --> B{Sample Entry}
        B -- "FileName()" --> C[samples/dart-X.Y.Z-arch.so]
        B -- "DartVersion" --> D[Expected Dart Version]
        B -- "Arch" --> E[Architecture]
        B -- "SourceSet" --> F{Source Code Variant}
        F -- "comparesample" --> G[Standard Dart App]
        F -- "comparesamplePre214" --> H[Pre-Dart 2.14 App]
        B -- "GroundTruth" --> I[Unstripped Binary (for symtab diff)]
    end
    subgraph "Validation"
        C --> J[snapshot.Extract(path)]
        J -- "snapshot.Info.Version.DartVersion" --> K[Actual Dart Version]
        D -- "Mismatch Check" --> K
    end
```
Title: Test Corpus Structure and Validation
Sources:
- [internal/samplecorpus/corpus.go:63-126]()
- [internal/samplecorpus/corpus.go:132-135]()
- [internal/samplecorpus/corpus.go:139-140]()
- [internal/samplecorpus/corpus.go:142-152]()
- [internal/samplecorpus/corpus.go:154-453]()

## Sample Corpus Loader

The `internal/samplecorpus` package [internal/samplecorpus/corpus.go:1-35]() provides the `Extract` function [internal/samplecorpus/corpus.go:53-60]() to open a sample binary and parse its snapshot headers. This function is crucial for verifying that a sample's actual Dart version matches its declared version, preventing silent test failures due to mislabeled fixtures.

The `eachCorpusSample` helper function [internal/cluster/corpus_test.go:78-114]() iterates through the `samplecorpus.Registry`, running a subtest for each sample present on the machine. It performs checks to ensure the file's version matches the registry entry and skips samples marked as `ProfileIncomplete` or `GroundTruth` where appropriate. The `openSample` function [internal/cluster/corpus_test.go:116-131]() handles opening the ELF file and extracting snapshot information, ensuring the ELF remains mapped for the duration of the subtest.

```mermaid
graph TD
    A[samplecorpus.Registry] --> B{eachCorpusSample(t, fn)}
    B -- "For each entry" --> C{Check if sample file exists}
    C -- "No" --> D[Skip: Missing Sample]
    C -- "Yes" --> E{Check ProfileIncomplete}
    E -- "Yes" --> F[Skip: Profile Incomplete]
    E -- "No" --> G{Check GroundTruth}
    G -- "Yes" --> H[Skip: Ground Truth (already covered)]
    G -- "No" --> I{openSample(t, path)}
    I -- "Returns snapshot.Info" --> J{Verify Dart Version Match}
    J -- "Mismatch" --> K[Fail: Version Mismatch]
    J -- "Match" --> L[Execute fn(t, corpusSample)]
```
Title: Sample Corpus Loading and Verification Flow
Sources:
- [internal/samplecorpus/corpus.go:1-35]()
- [internal/samplecorpus/corpus.go:53-60]()
- [internal/cluster/corpus_test.go:78-114]()
- [internal/cluster/corpus_test.go:116-131]()

## Golden Records

AOTopsy uses golden records to track expected values for various snapshot properties across the corpus. These records are JSON files stored in `internal/cluster/testdata/corpus/`, named after the sample binary (e.g., `dart-3.0.5-x64.so.json` [internal/cluster/testdata/corpus/dart-3.0.5-x64.so.json:1-16](), `dart-3.13.0-arm64.so.json` [internal/cluster/testdata/corpus/dart-3.13.0-arm64.so.json:1-15]()).

The `corpusRecord` struct [internal/cluster/corpus_test.go:41-67]() defines the schema for these records, capturing key metrics such as:
*   `Sample`: The filename of the sample.
*   `InputSHA256`: SHA-256 hash of the input binary, used to detect if the local binary differs from the recorded one.
*   `DartVersion`: The Dart version of the sample.
*   `Unified`: Boolean indicating if it's a unified snapshot (Dart 3.13.0+).
*   `VMClusters`, `IsolateClusters`: Number of clusters in the VM and Isolate snapshots.
*   `HasInstructionsTable`: Indicates if the snapshot uses an instruction table.
*   `Strings`, `Named`, `Codes`: Counts of various object types.
*   `InstrTableLength`, `InstrTableFirstWithPCs`, `InstrTableCodeEntries`, `CodeRanges`: Metrics related to the instruction table.

The `TestCorpusClusterFacts` test [internal/cluster/corpus_test.go:133-170]() is the primary mechanism for validating these golden records. It measures the actual values from a sample using `measureSample` [internal/cluster/corpus_test.go:173-187]() and compares them against the stored `corpusRecord`. If the `AOTOPSY_UPDATE_CORPUS` environment variable is set, it will update the golden record with the current measurements [internal/cluster/corpus_test.go:153-154](). This allows for easy baseline updates when snapshot formats evolve or new samples are added.

A mismatch in `InputSHA256` [internal/cluster/corpus_test.go:163-168]() causes the test to skip, indicating that the local binary is different from the one the record was generated against, rather than a regression in AOTopsy's parsing. A missing record, however, results in a failure, prompting the user to deliberately record a new baseline.

## Coverage Census

The `COVERAGE.md` file [COVERAGE.md:1-51]() provides a census of snapshot parsing coverage across Dart versions and architectures. It reports on the number of samples that parse cleanly end-to-end (ELF -> snapshot -> cluster alloc+fill -> instructions table -> disassembly) without "unknown-CID / cluster-desync errors" [COVERAGE.md:3-5]().

The coverage report is generated by `make coverage` [COVERAGE.md:6-7]() and iterates through `samplecorpus.Registry`, running the full `LoadContext` pipeline for each present sample [COVERAGE.md:46-47](). A "✅" indicates a clean parse, while "❌" would signify a failure due to an unmodeled format [COVERAGE.md:48-49](). The report also includes the maximum number of functions recovered for each version/architecture combination [COVERAGE.md:18-42]().

As of the provided `COVERAGE.md`, 93 sample builds across 23 Dart versions parse cleanly on both architectures, with 0 failures [COVERAGE.md:9-10](). This confirms that AOTopsy's snapshot support is structure-based and recognizes the serialization cluster set up to Dart 3.13, including new clusters like `Bytecode` and `ApiError` [COVERAGE.md:12-16]().

```mermaid
graph TD
    A[make coverage] --> B{Iterate samplecorpus.Registry}
    B -- "For each sample" --> C[LoadContext Pipeline]
    C -- "Success" --> D[Record Clean Parse (✅)]
    C -- "Failure (unknown CID/desync)" --> E[Record Failure (❌)]
    D --> F[Count Recovered Functions]
    E --> F
    F --> G[Generate COVERAGE.md Table]
    G -- "Dart version, arm64, x64, Functions (max)" --> H[Coverage Report]
```
Title: Coverage Census Generation
Sources:
- [COVERAGE.md:1-51]()
- [internal/cluster/corpus_test.go:133-170]()
- [internal/cluster/corpus_test.go:173-187]()
- [internal/cluster/testdata/corpus/dart-3.0.5-x64.so.json:1-16]()
- [internal/cluster/testdata/corpus/dart-3.13.0-arm64.so.json:1-15]()
- [internal/samplecorpus/corpus.go:1-35]()
- [internal/samplecorpus/corpus.go:53-60]()
- [internal/cluster/corpus_test.go:78-114]()
- [internal/cluster/corpus_test.go:116-131]()

---

# Page: Benchmarks, Fuzzing and CI Workflows

# Benchmarks, Fuzzing and CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [BENCHMARK.md](BENCHMARK.md)
- [internal/cluster/fuzz_test.go](internal/cluster/fuzz_test.go)
- [scripts/gen_benchmark.sh](scripts/gen_benchmark.sh)
- [scripts/gen_coverage.sh](scripts/gen_coverage.sh)

</details>



This page details the quality assurance infrastructure of AOTopsy, covering benchmarks for accuracy, fuzzing for robustness, and continuous integration workflows for maintaining code quality and enabling releases. It also describes the scripts used to generate benchmark and coverage reports.

## Symtab Differential Accuracy Benchmark

AOTopsy's ability to recover meaningful function names from AOT snapshots is critical for its utility. The "Symtab Differential" benchmark measures the accuracy of these recovered names against the ground truth provided by the ELF `.symtab` section of unstripped Dart builds.

The benchmark is generated by `make bench` [scripts/gen_benchmark.sh:5](). It compares AOTopsy's recovered function names with the symbols present in the `.symtab` section of the original ELF binary. Names are matched by virtual address using `CompareNamesToSymbols` [scripts/gen_benchmark.sh:50](). Crucially, generic markers like `stub_`, `sub_`, or `SharedStub` are excluded from the comparison, as they represent cases where AOTopsy explicitly does not claim to know the original name, thus ensuring an "honest denominator" for the accuracy score [scripts/gen_benchmark.sh:51-53]().

The benchmark report, `BENCHMARK.md`, provides a detailed breakdown of agreement percentages across various Dart build versions and architectures. As of the provided data, the overall agreement is 90.2% across 348,027 compared symbols, with a worst-case per-build band of 81.3% [BENCHMARK.md:7-8](). A continuous integration gate, `TestSymtabDifferential`, enforces a minimum agreement floor of 81% [BENCHMARK.md:8]().

### Symtab Differential Benchmark Generation Flow

```mermaid
graph TD
    A[User runs 'make bench'] --> B{scripts/gen_benchmark.sh};
    B --> C[go test ./internal/analysis/ -run TestSymtabDifferential];
    C -- "Outputs BENCHROW lines" --> D[grep -oE "BENCHROW .*" | sed 's/^BENCHROW	//'];
    D -- "Stores rows in temporary file" --> E[Temporary file (ROWS)];
    E --> F[Calculate overall agreement, worst band, total compared/agreed];
    F --> G[Format output into Markdown table];
    G --> H[BENCHMARK.md];
    H -- "Includes commit hash and generation date" --> I[git rev-parse --short HEAD, date -u +%Y-%m-%d];
```
Sources:
- `BENCHMARK.md`
- `scripts/gen_benchmark.sh`

## Fuzzing

Fuzzing is employed to ensure the robustness of AOTopsy's parsers against malformed or unexpected input, particularly for components that interpret bytecode or variable-length encoded data. The goal is to prevent crashes or hangs when processing untrusted payloads.

Two key fuzz targets are defined in `internal/cluster/fuzz_test.go`:

*   `FuzzDecodeCodeSourceMap`: This target asserts that the `CodeSourceMap` bytecode interpreter never panics on arbitrary payloads [internal/cluster/fuzz_test.go:5-9](). The `CodeSourceMap` operates like a small stack machine, and a malformed program should terminate with an error, not crash or hang.
*   `FuzzDecodePcDescriptors`: This target ensures that the `Pc-descriptors` decoder, which handles varint-encoded, attacker-controlled lengths, never panics on arbitrary payloads [internal/cluster/fuzz_test.go:18-21]().

These fuzz tests are run using `go test -fuzz=<FuzzTargetName>` [internal/cluster/fuzz_test.go:9]().

### Fuzzing Process

```mermaid
graph TD
    A[Fuzzing Engine] --> B{FuzzDecodeCodeSourceMap};
    B -- "Generates arbitrary byte payloads" --> C[DecodeCodeSourceMap(payload)];
    C -- "Asserts no panic, error termination" --> D[Test passes/fails];

    A --> E{FuzzDecodePcDescriptors};
    E -- "Generates arbitrary byte payloads" --> F[DecodePcDescriptors(payload)];
    F -- "Asserts no panic, error termination" --> D;
```
Sources:
- `internal/cluster/fuzz_test.go`

## GitHub Actions CI Workflows

AOTopsy utilizes GitHub Actions for continuous integration, ensuring code quality, testing across platforms, and automating releases.

### Lint Workflow (`lint` job)

The `lint` job focuses on code formatting and static analysis. It runs on `ubuntu-latest` as these checks are platform-independent [.github/workflows/ci.yml:29-30]().

*   **gofmt**: Checks if all Go files (`./cmd`, `./internal`, `./tools`) adhere to `gofmt` standards. If unformatted files are found, the workflow fails and provides instructions to fix them [.github/workflows/ci.yml:37-45]().
*   **staticcheck**: Installs `staticcheck` and runs it across the entire codebase (`./...`) to catch a broader range of potential issues beyond what `go vet` covers, such as unused results, impossible conditions, and misuses of the standard library [.github/workflows/ci.yml:49-52]().

### Test Workflow (`test` job)

The `test` job builds and runs unit tests across multiple operating systems to ensure cross-platform compatibility.

*   **Matrix Strategy**: Tests are run on `ubuntu-latest` (linux/amd64), `macos-latest` (darwin/arm64), and `windows-latest` (windows/amd64) [.github/workflows/ci.yml:59-63]().
*   **Build**: Compiles the entire project using `go build ./...` [.github/workflows/ci.yml:72]().
*   **Vet**: Runs `go vet ./...` for basic static analysis [.github/workflows/ci.yml:74]().
*   **Test**: Executes all unit tests with `-count=1`, `-shuffle=on` (to prevent order-dependent test failures), and a `-timeout 20m` [.github/workflows/ci.yml:78-79](). Note that the symtab-differential and golden gate tests, which require non-redistributable ground-truth binaries, are skipped in this public CI [.github/workflows/ci.yml:63-64]().

### Race and Coverage Workflow (`race-coverage` job)

This job runs specifically on `ubuntu-latest` (linux/amd64) to perform race detection and measure code coverage.

*   **Test (race + coverage)**: Runs tests with the `-race` flag to detect data races and `-covermode=atomic -coverprofile=coverage.out` to generate a coverage profile [.github/workflows/ci.yml:90-91]().
*   **Coverage Summary**: Prints a summary of the coverage using `go tool cover -func=coverage.out` [.github/workflows/ci.yml:93]().
*   **Coverage Floor**: Enforces a minimum coverage percentage. The current floor is set at 19.0% [.github/workflows/ci.yml:110](). This floor is intentionally set below the project's actual coverage (which is higher when run with the full sample corpus) because the CI environment does not include the non-redistributable sample corpus [.github/workflows/ci.yml:98-101](). The workflow fails if the measured coverage falls below this floor [.github/workflows/ci.yml:114-118]().
*   **Upload Coverage**: The generated `coverage.out` artifact is uploaded for later inspection [.github/workflows/ci.yml:121-123]().

### CI Workflow Overview

```mermaid
graph TD
    A[Push to main/develop or Pull Request] --> B{CI Workflow Trigger};

    subgraph Lint Job
        B --> L1[gofmt + staticcheck];
        L1 --> L2[Run gofmt check];
        L2 --> L3[Run staticcheck];
    end

    subgraph Test Job (Matrix: Linux, macOS, Windows)
        B --> T1[Build + Test (${{ matrix.os }})];
        T1 --> T2[go build ./...];
        T2 --> T3[go vet ./...];
        T3 --> T4[go test ./... -shuffle=on];
    end

    subgraph Race & Coverage Job (Linux)
        B --> R1[race + coverage (linux/amd64)];
        R1 --> R2[go test ./... -race -coverprofile];
        R2 --> R3[go tool cover -func=coverage.out];
        R3 --> R4[Check Coverage Floor (19.0%)];
        R4 --> R5[Upload coverage.out artifact];
    end

    L3 -- "Success" --> C[All CI Checks Pass];
    T4 -- "Success" --> C;
    R4 -- "Success" --> C;
    L3 -- "Failure" --> F[CI Fails];
    T4 -- "Failure" --> F;
    R4 -- "Failure" --> F;
```
Sources:
- `.github/workflows/ci.yml`

## Release Workflow (`release` job)

The `release` workflow is triggered on pushes to tags matching `v*` (e.g., `v1.0.0`) [.github/workflows/release.yml:3-5](). It automates the release process using GoReleaser.

*   **GoReleaser**: This action uses `goreleaser/goreleaser-action` to build and package AOTopsy binaries for various platforms, create a GitHub release, and upload artifacts [.github/workflows/release.yml:26-29]().
*   **Signing and Attestation**:
    *   `sigstore/cosign-installer`: Installs Cosign for keyless signing [.github/workflows/release.yml:23]().
    *   `anchore/sbom-action/download-syft`: Downloads Syft for Software Bill of Materials (SBOM) generation [.github/workflows/release.yml:24]().
    *   `actions/attest-build-provenance`: Attests the build provenance for all downloadable release artifacts, including binaries, checksum files, and SBOMs, ensuring the entire release is provenance-bound [.github/workflows/release.yml:32-41](). This uses OIDC for keyless Cosign signing.

### Release Workflow Overview

```mermaid
graph TD
    A[Push Tag (e.g., v1.0.0)] --> B{Release Workflow Trigger};

    subgraph GoReleaser Job
        B --> G1[Checkout Code];
        G1 --> G2[Setup Go];
        G2 --> G3[Install Cosign];
        G3 --> G4[Download Syft (for SBOM)];
        G4 --> G5[Run GoReleaser (release --clean)];
        G5 -- "Creates GitHub Release, uploads artifacts" --> G6[GitHub Release];
        G5 -- "Generates binaries, checksums, SBOMs" --> G7[Release Artifacts];
    end

    subgraph Attestation
        G7 --> A1[Attest Build Provenance];
        A1 -- "Covers .tar.gz, .zip, SHA256SUMS.txt, .sbom.json" --> A2[SLSA Build-Provenance Attestation];
    end
```
Sources:
- `.github/workflows/release.yml`

## Scripts and Generators

AOTopsy uses several scripts to automate reporting and maintain quality gates.

*   `scripts/gen_benchmark.sh`: This script regenerates `BENCHMARK.md`. It executes `go test ./internal/analysis/ -run TestSymtabDifferential` to gather benchmark data, then formats this data into a Markdown table, including overall agreement, worst-case performance, and per-build statistics [scripts/gen_benchmark.sh:11-58](). It requires local ground-truth binaries with `.symtab` sections, which are not redistributable [scripts/gen_benchmark.sh:3]().
*   `scripts/gen_coverage.sh`: This script regenerates `COVERAGE.md`. It runs `go test ./internal/analysis/ -run TestCoverageCensus` with `AOTOPSY_COVERAGE=1` to parse every registered corpus sample locally. It records success/failure and the number of recovered functions for each sample, then formats this into a Markdown table showing coverage across Dart versions and architectures [scripts/gen_coverage.sh:10-57](). This report verifies that AOTopsy models snapshot formats without "unknown-CID / cluster-desync errors" [scripts/gen_coverage.sh:33]().

Sources:
- `scripts/gen_benchmark.sh`
- `scripts/gen_coverage.sh`

---

# Page: Methodology and Demos

# Methodology and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEMO.md](DEMO.md)
- [METHODOLOGY.md](METHODOLOGY.md)
- [internal/analysis/coverage_census_test.go](internal/analysis/coverage_census_test.go)

</details>



This page details AOTopsy's analysis methodology, including its "honesty rules" regarding output, and provides worked demo walkthroughs to illustrate its capabilities. The goal is to provide transparency into how AOTopsy measures its own accuracy and to demonstrate its practical application.

## Analysis Methodology

AOTopsy's accuracy claims are rigorously measured against external ground truth rather than being asserted. This section outlines the principles, metrics, and validation processes used to ensure the tool's reliability.

### Governing Principle: Anti-Fabrication

A core principle of AOTopsy is to never report a guessed name, type, or call target as fact. When information cannot be recovered with certainty, it is honestly emitted using markers such as `indirectCall`, `dynamicCall`, `<unknown>`, `dynamic`, `stub_…`, or `sub_…` [METHODOLOGY.md:9-10](). This approach ensures that metrics are designed to penalize guessing, not honesty, preventing plausible-but-wrong outputs from being rewarded [METHODOLOGY.md:10-12]().

### Ground Truth

The primary external oracle for AOTopsy's accuracy is the ELF `.`symtab` [METHODOLOGY.md:15](). Unstripped Dart builds include a symbol table that maps virtual addresses to original function names. AOTopsy recovers names solely from the snapshot, and comparing these recovered names against the `.symtab` provides an independent and true differential [METHODOLOGY.md:16-18]().

For production Flutter builds, which are stripped and lack a `.symtab`, the name comparison is skipped as there is no independent ground truth available [METHODOLOGY.md:20-22]().

### Metrics

AOTopsy employs several key metrics to quantify its performance and accuracy:

#### 1. Name-Recovery Agreement
This metric measures how accurately AOTopsy recovers original function names.
- **Computed by:** `CompareNamesToSymbols(recovered, elfSyms)` within `TestSymtabDifferential`, scored by `AgreementRate()` [METHODOLOGY.md:29-30]().
- **Honest Denominator:** Markers like `stub_`, `sub_`, and `SharedStub` are explicitly excluded from the comparison, as they indicate an inability to recover a name rather than a wrong recovery [METHODOLOGY.md:31-34]().
- **Gate Floor:** A minimum agreement rate of 0.81 (`minAgreementRate`) is enforced [METHODOLOGY.md:35]().
- **Reproduce:** Run `make bench` [METHODOLOGY.md:37]().

#### 2. Decompiler Syntactic Validity
This metric ensures that the emitted pseudocode is syntactically correct Dart.
- **Computed by:** `decompiler.ValidateSource(src)` over the emitted pseudocode, which returns a list of violations (an empty list indicates valid Dart) [METHODOLOGY.md:40-41]().
- **Gate:** `TestDecompileQualityCorpus` enforces a floor of 0.95 on a golden subset [METHODOLOGY.md:42]().
- **Property:** `TestDecompilerOutputInvariants` sweeps thousands of functions per sample to verify invariants [METHODOLOGY.md:43-44]().
- **Cross-checked:** The `export-dart` output is validated by running it through the official Dart analyzer (`dart analyze`), which is considered the authority [METHODOLOGY.md:45-49]().

#### 3. Fabrication Rate
This metric tracks any instance where AOTopsy invents information not present in the binary.
- **Definition:** Any output that synthesizes information, such as a lambda body where none was recovered, or rewriting a placeholder like `<Array>` to a concrete `[]` [METHODOLOGY.md:52-54]().
- **Computed by:** Exact marker detection in `TestDecompileQualityCorpus` (F1) and the invariant property sweep [METHODOLOGY.md:55-56]().
- **Required Value:** 0 [METHODOLOGY.1md:56]().

#### 4. Structural Invariants
This metric verifies the structural integrity of the emitted code.
- **Property:** Ensures balanced braces for every emitted function, checked over the full sweep [METHODOLOGY.md:59-60]().

#### 5. Format Coverage
This metric assesses AOTopsy's ability to parse various Dart AOT snapshot formats.
- **Computed by:** `TestCoverageCensus` parses every corpus sample end-to-end (ELF → snapshot → cluster alloc+fill → instructions → disasm) [METHODOLOGY.md:63-64](). A failure to model a format would result in an `unknown CID` error [METHODOLOGY.md:65]().
- **Reproduce:** Run `make coverage` [METHODOLOGY.md:69]().

The `TestCoverageCensus` function [internal/analysis/coverage_census_test.go:20-51]() iterates through registered samples in `samplecorpus.Registry` [internal/analysis/coverage_census_test.go:25]() and attempts to load each context using `LoadContext(path)` [internal/analysis/coverage_census_test.go:36](). If `LoadContext` returns an error, it's reported as a failure [internal/analysis/coverage_census_test.go:38-41](). Otherwise, it logs success along with the number of functions and symbol table entries [internal/analysis/coverage_census_test.go:48]().

```mermaid
graph TD
    A[Start TestCoverageCensus] --> B{AOTOPSY_COVERAGE environment variable set?};
    B -- No --> C[Skip Test];
    B -- Yes --> D[Initialize seen map];
    D --> E{For each sample 's' in samplecorpus.Registry};
    E -- Sample already seen --> E;
    E -- New sample --> F[Mark sample as seen];
    F --> G[Get sample path];
    G -- Path empty (not present locally) --> E;
    G -- Path exists --> H[Call LoadContext(path)];
    H -- Error --> I[Log COVROW FAIL and error];
    H -- Success --> J[Log COVROW OK with function count, symtab count, and name];
    J --> K[Defer ctx.Close()];
    K --> E;
    E -- All samples processed --> L[End TestCoverageCensus];

```
**Diagram 1: `TestCoverageCensus` Data Flow**
Sources: [internal/analysis/coverage_census_test.go:20-51]()

#### 6. Emitter Reachability
This metric ensures that the decompiler's emitter covers a high percentage of the lifted Control Flow Graph (CFG).
- **Computed by:** `TestDecompileCorpus` measures the average CFG coverage (`VerifyCFG`: blocks emitted / blocks in the lifted CFG) for every registered sample [METHODOLOGY.md:71-73]().
- **Gate:** Below 95% coverage results in a failure [METHODOLOGY.md:73]().
- **Purpose:** This metric specifically catches silent omissions where a block present in the binary is not included in the output [METHODOLOGY.md:78-80]().

### Gates vs. Measurement Harnesses

AOTopsy distinguishes between permanent gates, which must always pass in CI, and measurement harnesses, which are environment-gated and drive published scoreboards.

**Permanent Gates:**
- `TestSymtabDifferential` [METHODOLOGY.md:87]()
- `TestDecompileQualityCorpus` [METHODOLOGY.md:88]()
- `TestGoldenPipelineOutput`, `TestCrossVersionDifferential`, `funckind_sdk_test.go`, `blr_signal_regression_test.go` [METHODOLOGY.md:89-90]()
- `TestDecompileCorpus` [METHODOLOGY.md:91]()
- SDK drift gates (`TestThreadStubOffsetsMatchSDK`, `TestStubNamesMatchSDK`, `TestRuntimeEntriesMatchSDK`, `TestThreadFieldNamesMatchSDK`, `TestRegisterABIMatchSDK`, and the CID-table gate) [METHODOLOGY.md:92-99]()
- `Fuzz*` targets [METHODOLOGY.md:100]()

**Measurement Harnesses:**
- `TestDecompileFidelityCensus` (`AOTOPSY_FIDELITY=1`) [METHODOLOGY.md:103]()
- `TestCoverageCensus` (`AOTOPSY_COVERAGE=1`) [METHODOLOGY.md:104]()
- `TestDecompilerOutputInvariants` (`AOTOPSY_PROPERTY=1`) [METHODOLOGY.md:105]()
- `BENCHROW` rows in `TestSymtabDifferential` [METHODOLOGY.md:106]()

Ground-truth SDK facts are verified by locating them in the `dart-lang/sdk` repository at the pinned tag [METHODOLOGY.md:108-110]().

### Limits of this Method

AOTopsy acknowledges certain limitations:
- **Non-redistributable Ground-Truth Twins:** Real builds used for ground truth cannot be redistributed, so accuracy gates run locally, not in public CI [METHODOLOGY.md:113-117]().
- **Re-executability Not Measured:** AOTopsy does not yet measure re-executability (recompiling recovered Dart to AOT and diffing), as recovered output is often abstracted and may not recompile verbatim [METHODOLOGY.md:118-120]().
- **Hard AOT Floors:** Inherent limitations of AOT (e.g., dropped field names, polymorphic dispatch) bound the achievable accuracy [METHODOLOGY.md:121-122]().

Sources: [METHODOLOGY.md:1-122](), [internal/analysis/coverage_census_test.go:1-51]()

## Demos

This section provides a walkthrough of AOTopsy's capabilities using a real Dart 3.13.0 Flutter snapshot, demonstrating how to recover names, reconstruct project structure, and generate pseudocode from a stripped `libapp.so`.

### 1. Identify the Snapshot

The first step is to use `aotopsy doctor` to inspect the `libapp.so` file. This command provides essential information about the ELF, snapshot, Dart version, pointer compression, and supported features [DEMO.md:9-16]().

```console
$ aotopsy doctor libapp.so
ELF:         OK (4542680 bytes)
Snapshot:    OK
Dart:        3.13.0
Pointers:    compressed (4 bytes)
Support:     OK
Features:    product arm64 android compressed-pointers ...
```

This output confirms that AOTopsy can read the binary grammar directly from the snapshot, reporting the exact Dart version without needing the Dart VM or a matching SDK [DEMO.md:17-18]().

Sources: [DEMO.md:7-18]()

### 2. Recover Original Function Names

Even in stripped production builds, AOTopsy can recover original Dart names from the object graph within the snapshot. The `_debug decompile-native` command with the `--find` flag can be used to search for specific names.

```console
$ aotopsy _debug decompile-native --lib libapp.so --find DynamicColor
0x190b24  size=112  MaterialDynamicColors.init:scrim
0x190f84  size=172  MaterialDynamicColors.init:onSurfaceVariant
0x14d890  size=124  MaterialDynamicColors.init:surfaceBright
0x14d3cc  size=48   MaterialDynamicColors.highestSurface
```

This demonstrates the recovery of class, method, and getter names. AOTopsy explicitly indicates when a value cannot be genuinely recovered (e.g., `indirectCall`, `stub_…`, `<unknown>`), adhering to its anti-fabrication principle [DEMO.md:26-32]().

Sources: [DEMO.md:22-32]()

### 3. Reconstruct a Modular Dart Project

AOTopsy can reconstruct a modular Dart project by exporting the recovered code into a directory tree. The `export-dart` command facilitates this process.

```console
$ aotopsy export-dart --lib libapp.so --out ./reconstructed --app-only
[export-dart] Loaded libapp.so (Dart 3.13.0, ARM64)
[export-dart] Successfully exported 300 methods across 6 classes into 5 .dart files
```

The output is a real directory tree mapped by the app's library URIs (e.g., `material_color_utilities/dynamiccolor/material_dynamic_colors.dart`), containing classes, methods, and pseudocode bodies. The recovered code is validated against the actual `dart analyze` frontend to ensure it parses as Dart [DEMO.md:39-49]().

```mermaid
graph TD
    A[libapp.so (Stripped AOT Snapshot)] --> B(aotopsy export-dart);
    B -- --lib libapp.so --> C[AOTopsy Analysis Engine];
    C --> D[Snapshot Parsing];
    D --> E[Name Recovery];
    E --> F[Decompilation to Pseudocode];
    F --> G[Project Structure Reconstruction];
    G -- --out ./reconstructed --> H[./reconstructed/ (Output Directory)];
    H --> I[material_color_utilities/dynamiccolor/material_dynamic_colors.dart];
    H --> J[Other .dart files];
    J --> K[Classes, Methods, Pseudocode Bodies];
    K --> L(dart analyze);
    L -- Validation --> M[Parses as Dart];
```
**Diagram 2: `export-dart` Workflow**
Sources: [DEMO.md:39-49]()

### 4. Trustworthiness and Metrics

AOTopsy's trustworthiness is backed by its measured accuracy:
- **Name recovery:** 90.2% agreement against `.symtab` across 44 ground-truth builds, reaching 92.8% for Dart 3.13.0 [DEMO.md:55-57]().
- **Format coverage:** 93 builds across 23 Dart versions and both architectures parse cleanly [DEMO.md:58-59]().
- **Decompiler:** Achieves 100% valid Dart and 0% fabrication over the full function sweep [DEMO.md:60-61]().

These metrics are detailed in `BENCHMARK.md`, `COVERAGE.md`, and `METHODOLOGY.md` [DEMO.md:57-61]().

Sources: [DEMO.md:53-61]()

### Why AOTopsy

AOTopsy stands out as a static, version-independent Flutter AOT analyzer with a native pseudocode decompiler. It supports both x86_64 and ARM64 architectures and provides published ground-truth accuracy, explicitly indicating when information cannot be recovered. Releases are signed, checksummed, and include build provenance [DEMO.md:64-68]().

For further details on using AOTopsy with raw APKs, refer to `WORKFLOW.md` or the Quick Start guide in `README.md` [DEMO.md:70]().

Sources: [DEMO.md:64-70]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ghidra_scripts/aotopsy_apply.py](ghidra_scripts/aotopsy_apply.py)
- [internal/cluster/pcdescriptors.go](internal/cluster/pcdescriptors.go)
- [internal/decompiler/lift.go](internal/decompiler/lift.go)

</details>


This page provides definitions for codebase-specific terms used within AOTopsy, explaining their meaning, implementation details, and relevance to the project.

## AOT Snapshot
An AOT (Ahead-Of-Time) snapshot in Dart/Flutter refers to the pre-compiled binary output of a Dart application. Instead of compiling Dart code at runtime (JIT), AOT compilation translates Dart source code into native machine code during the build process. AOTopsy specifically analyzes the `libapp.so` file, which is the AOT snapshot containing the compiled Dart code within a Flutter release APK. This snapshot includes not only machine code but also metadata about Dart objects, classes, and functions.

Sources:
* [README.md:7-7]()
* [README.md:125-126]()

## Cluster Alloc/Fill
The process of parsing the Dart AOT snapshot involves two main phases: "alloc" and "fill".
*   **Cluster Alloc (Object Census)**: This initial phase involves identifying and allocating space for all objects within the snapshot. It's an "object census" where the size and type of each object are determined, but their actual field values are not yet populated. This phase is crucial for understanding the layout and extent of the object graph.
*   **Cluster Fill (Field Values, Names, Strings)**: After allocation, the "fill" phase populates the allocated objects with their actual data. This includes setting field values, recovering names for functions and classes, and extracting string literals. This two-phase approach allows for handling complex object interdependencies where an object's size might depend on other objects that are not yet fully parsed.

Sources:
* [README.md:68-70]()
* [README.md:87-87]()

## CID Table
The CID (Class ID) table is a crucial component within the Dart AOT snapshot that maps integer identifiers to Dart classes. Each Dart class has a unique Class ID, which is used internally by the Dart VM and the compiled code to refer to class types. AOTopsy uses the CID table to resolve class types during analysis, enabling accurate type inference and reconstruction of class structures.

Sources:
* [README.md:60-60]()

## Object Pool
The object pool is a region within the Dart AOT snapshot that stores various Dart objects, including constants, literals (like strings and numbers), and references to other objects. Compiled Dart code often accesses these objects via indices into the object pool. AOTopsy's disassembler and decompiler must correctly resolve these pool indices to understand the operands of instructions and reconstruct meaningful pseudocode.

Sources:
* [internal/decompiler/lift.go:35-37]()
* [internal/decompiler/lift.go:71-72]()
* [CHANGELOG.md:65-66]()

## THR/PP/HEAP_BASE Registers
These are special-purpose registers used by the Dart VM's generated AOT code, particularly on ARM64.
*   **THR (Thread Register)**: Typically `x28` on ARM64. This register holds a pointer to the current `Thread` object, which contains VM-internal state, including the stack pointer, object allocation information, and references to important VM objects. Accessing fields relative to `THR` is common for VM operations.
*   **PP (Object Pool Pointer)**: Typically `x27` on ARM64. This register holds a pointer to the object pool. Instructions often load values from the object pool using an offset from `PP`.
*   **HEAP_BASE**: This register (often `x26` on ARM64) points to the base address of the Dart heap. It's used in conjunction with compressed pointers to calculate the full 64-bit address of an object from its 32-bit compressed representation.

AOTopsy models these registers to correctly interpret memory accesses and data flow within the compiled code.

Sources:
* [internal/decompiler/lift.go:67-68]()
* [ghidra_scripts/aotopsy_apply.py:85-85]()

## `__dartcall`
`__dartcall` is a calling convention used by AOTopsy in its Ghidra integration. It's a custom calling convention defined to accurately model how Dart functions pass arguments and return values in the compiled AOT snapshot. Ghidra's default calling conventions might not perfectly match Dart's, so `__dartcall` helps Ghidra's decompiler produce more accurate pseudocode and function signatures. This involves specifying which registers are used for arguments, return values, and which are preserved across calls.

Sources:
* [ghidra_scripts/aotopsy_apply.py:104-106]()

## LiftState
`LiftState` is a core data structure in AOTopsy's decompiler, specifically within `internal/decompiler/lift.go`. It represents the symbolic execution state of a function during the lifting process (translation from machine code to an intermediate representation). It tracks:
*   `Regs`: A map from register names to their current symbolic expression as a string.
*   `Locals`: A map from frame-relative byte offsets to local variable names.
*   `RegClass`: A map from register names to the Dart Class ID of the object they currently hold, used for type inference.
*   `Spills`: A list of temporary variable declarations (`var _tN = <expr>;`) generated when an expression becomes too long to be directly forwarded.

Crucially, `LiftState` is described as a "string-rewriting system, not an AST-based one," meaning it manipulates pseudocode expression fragments as strings rather than a structured Abstract Syntax Tree. This design choice impacts how expressions are built and optimized.

Sources:
* [internal/decompiler/lift.go:11-48]()
* [internal/decompiler/lift.go:80-92]()

## RegClass
`RegClass` is a field within the `LiftState` struct in `internal/decompiler/lift.go`. It's a map that associates a register name with the Dart Class ID (`int`) of the object it currently holds. This information is vital for type inference during decompilation. AOTopsy maintains `RegClass` conservatively:
*   It's cleared before any instruction that writes to a register.
*   It's only re-established by explicit typing events, such as an allocation call or a move from another typed register.
This conservative approach prevents the fabrication of incorrect field names, adhering to AOTopsy's "no guessing" principle.

Sources:
* [internal/decompiler/lift.go:28-34]()
* [internal/decompiler/lift.go:75-76]()
* [internal/decompiler/lift.go:100-102]()

## SLEB128
SLEB128 (Signed Little-Endian Base 128) is a variable-length encoding scheme for signed integers. It's used in the Dart AOT snapshot, particularly for encoding `PcDescriptors` data. Each byte in an SLEB128 sequence uses 7 bits for data and 1 bit to indicate if more bytes follow. The final byte's 6th bit determines the sign, which must be sign-extended. AOTopsy implements `readSLEB128` in `internal/cluster/pcdescriptors.go` to decode these values.

Sources:
* [internal/cluster/pcdescriptors.go:81-115]()
* [internal/cluster/pcdescriptors.go:138-139]()

## PcDescriptors
`PcDescriptors` are metadata associated with compiled Dart code, providing information about specific program counter (PC) offsets within a function. They are crucial for understanding the runtime behavior of the code, especially for exception handling and deoptimization. Each `PcDescriptorEntry` includes:
*   `PCOffset`: The offset from the code's payload start.
*   `Kind`: The type of descriptor (e.g., `PcDeopt`, `PcIcCall`, `PcRuntimeCall`).
*   `TryIndex`: An index into the `ExceptionHandlerInfo.Handlers` table, indicating if the PC is within a `try` block.
*   `YieldIndex`: Related to asynchronous operations.

AOTopsy decodes `PcDescriptors` from the snapshot to recover `try` regions and other important code annotations. The encoding uses SLEB128 for delta-encoded PC offsets and packed metadata.

Sources:
* [internal/cluster/pcdescriptors.go:11-73]()
* [internal/cluster/pcdescriptors.go:133-173]()

## TryRegion
A `TryRegion` refers to a block of code protected by a `try-catch` statement in Dart. In the compiled AOT snapshot, the boundaries of these regions are not explicitly stored in a simple table. Instead, `PcDescriptors` are the primary mechanism for identifying which `try` block is active at a given PC offset. A `PcDescriptorEntry` contains a `TryIndex` that points to an entry in the `ExceptionHandlerInfo.Handlers` table. AOTopsy uses this information to reconstruct the `try-catch` structure during decompilation.

Sources:
* [internal/cluster/pcdescriptors.go:13-16]()
* [internal/cluster/pcdescriptors.go:70-70]()

## CompressedStackMaps
`CompressedStackMaps` are data structures within the Dart AOT snapshot that describe the layout of the stack at specific program counter (PC) locations. They indicate which stack slots hold live Dart objects (pointers) and which hold primitive values. This information is essential for garbage collection and debugging. AOTopsy decodes these maps to understand stack usage and object references, which can inform type inference and variable recovery.

Sources:
* No direct citation for `CompressedStackMaps` definition, but `PcDescriptors` are related to stack information.

## SSA Phi Induction Local
In Static Single Assignment (SSA) form, a "phi function" (`φ`) is used at control flow merge points (e.g., after an `if-else` statement or at the beginning of a loop) to combine values from different incoming paths into a single variable. An "induction local" refers to a variable whose value changes predictably within a loop, often incrementing or decrementing.

A "SSA phi induction local" would be a variable whose loop-variant behavior is captured by a phi function in SSA form. AOTopsy's decompiler uses SSA for its intermediate representation, and correctly identifying and handling phi functions, especially for induction variables, is critical for accurate loop structuring and variable recovery. The `CHANGELOG.md` mentions issues with "invented loops" and the use of dominator analysis to correctly identify back edges, which is directly related to phi function placement and loop induction.

Sources:
* [CHANGELOG.md:98-102]()

## Type Lattice
A "type lattice" is a mathematical structure used in static analysis, particularly type inference. It defines a partial order of types, where `Bottom` represents the most specific type (e.g., `null`) and `Top` represents the most general type (e.g., `dynamic` or `Object`). During type inference, AOTopsy propagates types through the control flow graph. When multiple paths merge, the type at the merge point is the "least upper bound" (LUB) of the incoming types in the lattice. For example, if one path produces an `int` and another a `double`, their LUB might be `num`. If types are incompatible, the LUB might be `dynamic` (or `Top`). This allows AOTopsy to track types even when precise information is unavailable, adhering to its "no guessing" principle by defaulting to `Top` for unknown types.

Sources:
* [README.md:76-76]()
* [CHANGELOG.md:77-79]()

## Write-Barrier Elision
Write barriers are mechanisms used in garbage-collected languages like Dart to track modifications to objects, particularly when a "young" object (in a generational garbage collector) is stored into an "old" object. This tracking is necessary to ensure that the garbage collector correctly identifies all live objects. "Write-barrier elision" is an optimization where the compiler determines that a write barrier is not necessary for a particular memory write, thus avoiding the overhead of the barrier. This can happen if the compiler knows that the target object is also young, or if the stored object is a primitive. AOTopsy's analysis might implicitly observe the effects of write-barrier elision by seeing direct memory writes without associated barrier calls.

Sources:
* No direct citation for `write-barrier elision` in the provided text.

## Hard AOT Floors
"Hard AOT floors" refer to fundamental limitations or challenges in analyzing Dart AOT snapshots that are difficult or impossible to overcome with static analysis alone. These are areas where the information required for perfect reconstruction is simply not present in the compiled binary, or where the complexity of reconstruction is prohibitively high. Examples might include:
*   Loss of certain high-level semantic information during compilation.
*   Aggressive optimizations that obscure original source constructs.
*   Dynamic features of Dart that are hard to resolve statically.

AOTopsy acknowledges these floors by adhering to an "honesty" principle, meaning it will not guess or fabricate information it cannot confidently recover.

Sources:
* [README.md:34-35]()

## Signal
In AOTopsy, a "signal" refers to a behavioral classification or pattern detected within the analyzed Dart code. These signals are identified by keyword matching or other heuristic analysis to highlight potentially interesting or sensitive functionalities. Examples include:
*   `Crypto`: Functions related to cryptographic operations.
*   `Network`: Functions involved in network communication.
*   `Gambling`, `SIM`, `Location`, `WebView`, `Blockchain`: Other categories of interest.

AOTopsy's `internal/signal` package is responsible for this classification, which helps in quickly identifying areas of concern or specific functionalities within a large codebase.

Sources:
* [README.md:19-19]()
* [README.md:77-77]()
* [ghidra_scripts/aotopsy_apply.py:8-8]()

## Evidence
"Evidence" in the context of AOTopsy's signal classification refers to the specific pieces of information (e.g., string literals, function calls, API usage) that contribute to a behavioral signal. When AOTopsy identifies a signal (e.g., "Crypto"), the "evidence" would be the particular string constant or function name that triggered that classification. This allows for traceability and verification of the detected signals.

Sources:
* No direct citation for `evidence` definition, but it's implied by the "signal classification" context.

## Golden Gate
A "golden gate" refers to a quality assurance mechanism where the output of AOTopsy is compared against a "golden record" or "ground truth." This is a known, correct output for a specific input. If the current output deviates from the golden record beyond a defined threshold, the "gate" fails, indicating a regression or an issue. AOTopsy uses golden gates in its test suite, for example, to ensure name recovery accuracy and decompiler syntax validity.

Sources:
* [README.md:32-32]()
* [README.md:38-38]()

## Symtab Differential
The "symtab differential" is a benchmark used by AOTopsy to measure the accuracy of its name recovery. It compares the function names recovered by AOTopsy against the `.symtab` (symbol table) section of the original ELF binary, which serves as the external ground truth. The "differential" refers to the difference or discrepancy between AOTopsy's recovered names and the ground truth. A low differential indicates high accuracy. This benchmark is run locally due to the non-redistributable nature of the ground-truth builds.

Sources:
* [README.md:32-32]()
* [README.md:36-37]()

## `flutter_meta.json`
`flutter_meta.json` is a JSON file generated by AOTopsy that contains comprehensive metadata about the analyzed Flutter application's AOT snapshot. This file serves as a structured output for various downstream tools and integrations. It includes information such as:
*   Function addresses and names.
*   Class structures (field names, offsets).
*   Call graph edges.
*   String references.
*   Behavioral signals.

This file is particularly important for integrations with tools like Ghidra and IDA Pro, where it's consumed by scripts to apply the recovered information to the disassembler's database.

Sources:
* [ghidra_scripts/aotopsy_apply.py:4-4]()
* [ghidra_scripts/aotopsy_apply.py:48-53]()
* [ghidra_scripts/aotopsy_apply.py:74-77]()

## SARIF
SARIF (Static Analysis Results Interchange Format) is a standardized JSON-based format for exchanging results from static analysis tools. AOTopsy supports exporting its analysis results in SARIF format, making it compatible with various security tools, IDEs, and CI/CD pipelines that consume SARIF reports. This allows for integration into broader security and quality assurance workflows.

Sources:
* No direct citation for `SARIF` definition, but it's mentioned as an export format.

## Spills
In the context of AOTopsy's decompiler, "spills" refer to temporary variables generated during the lifting process (`LiftState`). When a symbolic expression for a register or stack slot becomes too long or complex to be directly substituted, AOTopsy "spills" it into a new, named temporary variable (e.g., `_t1`, `_t2`). These temporary variables are then declared in the emitted pseudocode. This mechanism helps manage expression complexity and ensures that the generated pseudocode remains readable. The `LiftState` struct contains a `Spills` field to hold these declarations.

Sources:
* [internal/decompiler/lift.go:39-47]()
* [internal/decompiler/lift.go:55-63]()

## Sentinels
A "sentinel" is a special value used to mark the end of a data structure or to indicate a specific condition. In AOTopsy's context, sentinels are used in various data structures parsed from the Dart snapshot. For example, `InvalidTryIndex` and `InvalidYieldIndex` are sentinels in `PcDescriptors` that indicate a PC offset is not within a `try` block or does not have an associated yield point, respectively. These values are often encoded specially (e.g., biased by +1) to optimize their representation in the binary.

Sources:
* [internal/cluster/pcdescriptors.go:60-65]()
* [internal/cluster/pcdescriptors.go:128-129]()

## Diagram: AOTopsy's Ghidra Integration Workflow
```mermaid
graph TD
    A[aotopsy meta] --> B{flutter_meta.json};
    B --> C[analyzeHeadless];
    C -- "-preScript aotopsy_prescript.py" --> D[Ghidra Pre-Script];
    D -- "Sets up DartThread struct, __dartcall" --> E[Ghidra Auto-Analysis];
    E -- "-postScript aotopsy_apply.py" --> F[Ghidra Post-Script];
    F -- "Reads flutter_meta.json" --> G[Apply Function Names];
    F --> H[Apply Class Structures];
    F --> I[Apply EOL Comments];
    F --> J[Export Decompiled Code];
    G --> K[Ghidra Project];
    H --> K;
    I --> K;
    J --> L[Decompiled .c files];
```
Sources:
* [ghidra_scripts/aotopsy_apply.py:10-15]()
* [ghidra_scripts/aotopsy_apply.py:80-89]()
* [ghidra_scripts/aotopsy_apply.py:116-136]()
* [ghidra_scripts/aotopsy_apply.py:138-181]()

## Diagram: LiftState and its Components
```mermaid
classDiagram
    class LiftState {
        +map~string, string~ Regs
        +map~int64, string~ Locals
        +map~string, int~ RegClass
        +string[2] LastCmp
        +bool HasCmp
        +PoolLookup Pool
        +[]string Spills
        +*int spillSeq
        +AttachSpillSink(*int)
        +TakeSpills() []string
        +Clone() *LiftState
        +MergeJoin(*LiftState, *LiftState) *LiftState
    }
    class PoolLookup {
        <<interface>>
    }

    LiftState --> Regs : "register name -> expr string"
    LiftState --> Locals : "frame-offset -> local var name"
    LiftState --> RegClass : "register name -> Dart Class ID"
    LiftState --> Pool : "resolves object-pool index"
    LiftState --> Spills : "temporary declarations"
    LiftState --> spillSeq : "sequence for temporaries"
```
Sources:
* [internal/decompiler/lift.go:11-48]()
* [internal/decompiler/lift.go:55-63]()
* [internal/decompiler/lift.go:75-77]()
* [internal/decompiler/lift.go:80-92]()
* [internal/decompiler/lift.go:126-133]()