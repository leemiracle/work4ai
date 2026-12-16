# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [reverify/__init__.py](reverify/__init__.py)

</details>



`reverify` is a deterministic anti-hallucination verification toolkit designed for LLM agents performing binary reverse engineering and code refactoring [README.md:1-6](). Language models are prone to hallucinating offsets, struct fields, APIs, and behavioral semantics [README.md:24-27](). `reverify` intercepts model proposals and subjects them to deterministic, pure-Python (or native-accelerated) tool checks against ground-truth artifacts, ensuring that only verified facts are accepted [README.md:59-64]().

For installation, packaging entry points, and initial runs, see [Getting Started and Installation](#1.1). For end-to-end usage walkthroughs and the project roadmap, see [Worked Examples and Roadmap](#1.2).

Sources: `README.md:1-83`, `reverify/__init__.py:1-21`

---

## Core Concepts

The toolkit rests on several primary architectural abstractions defined in the codebase:

- **Claims (`Claim`)**: Structured hypotheses proposed by an agent or user regarding a binary or code artifact (e.g., instructions at an offset, register values after emulation, or behavior equivalence) [README.md:99-126]().
- **Verdicts (`VERIFIED`, `REFUTED`, `INCONCLUSIVE`, `OBSERVED`, `INVALIDATED`)**: Deterministic outcomes produced by the verification engine [reverify/__init__.py:12-15](). A refuted claim immediately halts or gates further progression [README.md:118-120]().
- **Evidence Tiers**: Levels of analysis ranging from basic parsing (`pe_parser.py`, `binary.py`) and disassembly (`disasm.py`), through dynamic emulation (`emulator.py`), up to semantic graph analysis (`angr` integration) and symbolic proofs (`behavior.py`).
- **Ledger (`Ledger`)**: A content-keyed store (`.reverify/ledger/<sha256>.json`) that records verified, refuted, and observed facts, maintaining negative memory across sessions [README.md:78-80]().
- **Context Rollover (`rollover_harness.py`)**: A fail-closed subsystem that replaces lossy native context compaction with file-backed session hand-offs for agent harnesses like Claude Code, Codex, and OpenCode [CHANGELOG.md:10-48]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["LLMAgentText"] -->|ProposesHypothesis| B["ClaimJsonPayload"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> C["Claim dataclass in reverify/verifier.py"]
        C --> D["Verifier in reverify/verifier.py"]
        D --> E["BinaryInfo in reverify/binary.py"]
        D --> F["MicroEmulator in reverify/emulator.py"]
        D --> G["Ledger in reverify/ledger.py"]
        G --> H[".reverify/ledger/sha256.json"]
    end

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:2px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Bridging Natural Language Space to Code Entity Space via `reverify` core classes.*

Sources: `README.md:99-126`, `reverify/__init__.py:12-21`

---

## System Topology and Verification Loop

The topology integrates static parsing, disassembly, optional semantic layers (`angr`), sandboxed execution (`sandbox.py`), and harness rollover control. The model proposes claims, the CLI or MCP server (`mcp_server.py`) invokes the `Verifier`, and the output is recorded into the `Ledger` or used to govern agent loops via `ReconstructionAgent` [README.md:78-80]().

```mermaid
graph TD
    subgraph Input_Sources ["Input Sources"]
        CLI["cli.py main()"] -->|Dispatches| Engine["verify_claims()"]
        MCP["mcp_server.py"] -->|Calls| Engine
    end

    subgraph Verification_Layers ["Verification Layers"]
        Engine --> Parse["parse_binary() in binary.py"]
        Engine --> Disasm["Disassembler in disasm.py"]
        Engine --> Emulate["MicroEmulator in emulator.py"]
        Engine --> Sandbox["run_sandboxed in sandbox.py"]
    end

    subgraph Persistence_And_Harness ["Persistence & Harness"]
        Engine --> LedgerStore["Ledger in ledger.py"]
        LedgerStore --> Rollover["rollover_harness.py"]
    end

    style Input_Sources fill:none,stroke:#000,stroke-width:2px
    style Verification_Layers fill:none,stroke:#000,stroke-width:2px
    style Persistence_And_Harness fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: System topology mapping CLI/MCP entry points through verification engines to ledger and rollover subsystems.*

Sources: `README.md:78-80`, `reverify/__init__.py:1-21`

---

## Child Pages

For comprehensive technical documentation, refer to the following child pages:

- [Getting Started and Installation](#1.1) — Installing the pure-Python core and optional extras (`capstone`, `unicorn`, `lief`, `z3`, `angr`), packaging configuration via `pyproject.toml`, version handling, and running initial verification commands [README.md:84-95]().
- [Worked Examples and Roadmap](#1.2) — End-to-end usage walkthroughs from `EXAMPLE.md` and `README.md`, demo analysis assets, and project milestones toward zero-false-accept grounded AI tooling [README.md:38-44]().

Sources: `README.md:38-95`, `reverify/__init__.py:1-3`

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EXAMPLE.md](EXAMPLE.md)
- [pyproject.toml](pyproject.toml)
- [reverify/_version.py](reverify/_version.py)
- [reverify/disasm.py](reverify/disasm.py)
- [reverify/emulator.py](reverify/emulator.py)
- [reverify/tests/test_arch_guard.py](reverify/tests/test_arch_guard.py)
- [reverify/tests/test_disasm.py](reverify/tests/test_disasm.py)

</details>



## Purpose and Scope
This page covers the installation procedures for `reverify`, ranging from the zero-dependency pure-Python core to optional feature-complete analysis engines (`capstone`, `unicorn`, `lief`, `z3`, `angr`). It details package configuration within `pyproject.toml` [pyproject.toml:1-51](), single-source versioning via `_version.py` [reverify/_version.py:1-3](), command-line and MCP script entrypoints, and executing a first verification run with architectural safety guards.

---

## 1. Core Installation and Optional Extras
The pure-Python core of `reverify` works out-of-the-box with Python `>=3.8` [pyproject.toml:10-26]() without requiring external native binaries. For advanced parsing, full-fidelity multi-architecture disassembly, CPU emulation, symbolic execution, and semantic function recovery, optional dependencies can be installed via package extras defined in `pyproject.toml` [pyproject.toml:28-36]().

### Optional Dependency Tiers
| Extra | Target Package | Capability Provided | Source Reference |
| :--- | :--- | :--- | :--- |
| `capstone` | `capstone>=5.0` | Full-fidelity disassembly across x86, x64, ARM, and ARM64 | [pyproject.toml:30-30]() |
| `unicorn` | `unicorn>=2.0` | Real CPU execution tracing and sandbox emulation | [pyproject.toml:31-31]() |
| `lief` | `lief>=0.14` | Robust PE, ELF, and Mach-O binary parsing | [pyproject.toml:32-32]() |
| `z3` | `z3-solver>=4.12` | Proof-grade expression equivalence and MBA deobfuscation | [pyproject.toml:33-33]() |
| `angr` | `angr>=9.2` | Semantic layer, function boundaries, control flow graphs, and cross-references | [pyproject.toml:34-34]() |
| `full` | Combinations | Installs `capstone`, `unicorn`, `lief`, and `z3-solver` | [pyproject.toml:35-35]() |
| `dev` | `pytest>=7.0` | Test suite runner and development dependencies | [pyproject.toml:36-36]() |

```bash
# Install pure-Python core
pip install .

# Install with full mature engines (excluding angr due to size)
pip install ".[full]"

# Install specific analysis extras
pip install ".[capstone,unicorn]"
```

```mermaid
graph TD
    A["Pure Python Core"] -->|Fallback Mode| B["Disassembler (x86/x64 only)"]
    A -->|Fallback Mode| C["MicroEmulator"]
    D["Extra: capstone"] -->|Upgrades| B
    E["Extra: unicorn"] -->|Upgrades| C
    F["Extra: lief"] -->|Robust Parsing| G["Binary Parser"]
    H["Extra: z3"] -->|Proof Engine| I["prove_equiv"]
    J["Extra: angr"] -->|Semantic Layer| K["SemanticView"]

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Figure 1.1.1: Bridging Natural Language installation requirements to codebase entity resolution.*

Sources: `pyproject.toml` [pyproject.toml:1-51]()

---

## 2. Packaging, Versioning, and Entrypoints
Package configuration is managed via `pyproject.toml` using `setuptools.build_meta` [pyproject.toml:1-3](). Package metadata establishes keywords, development classifiers, and project URLs [pyproject.toml:13-42]().

### Version Handling
Version tracking is centralized in `reverify/_version.py` [reverify/_version.py:1-3](), exposing `__version__ = "0.11.0"` [reverify/_version.py:3-3](), which matches the package metadata string in `pyproject.toml` [pyproject.toml:7-7]().

### Executable Scripts and Entrypoints
The package defines console scripts under `[project.scripts]` in `pyproject.toml` [pyproject.toml:43-46]() to expose both the Command-Line Interface (`reverify`) and the Model Context Protocol (MCP) server (`reverify-mcp`):

```toml
[project.scripts]
reverify = "reverify.cli:main"
reverify-mcp = "reverify.mcp_server:run_mcp_server"
```
[pyproject.toml:43-46]()

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        CLI["reverify script"] -->|Invokes| Main["reverify.cli:main"]
    end
    subgraph "MCP Entrypoint"
        MCP["reverify-mcp script"] -->|Invokes| Server["reverify.mcp_server:run_mcp_server"]
    end
    subgraph "Version Metadata"
        Ver["reverify/_version.py"] -->|Exports| V["__version__ = 0.11.0"]
    end

    style CLI fill:none,stroke:#000,stroke-width:2px
    style MCP fill:none,stroke:#000,stroke-width:2px
    style Ver fill:none,stroke:#000,stroke-width:2px
```
*Figure 1.1.2: Entrypoint routing from console scripts to execution handlers.*

Sources: `pyproject.toml` [pyproject.toml:43-51](), `reverify/_version.py` [reverify/_version.py:1-3]()

---

## 3. First Verification Run and Architectural Safeguards
When operating without optional extras like `capstone` or `unicorn`, `reverify` enforces strict architectural safety guarantees. The pure-Python disassembly and emulation engines support x86 and x64 execution exclusively [reverify/disasm.py:8-12](). Attempting to analyze non-x86 architectures (such as ARM or MIPS) without `capstone` raises an `UnsupportedArch` exception or yields `INCONCLUSIVE` verdicts rather than generating false verifications from misdecoded instruction bytes [reverify/tests/test_arch_guard.py:1-7]().

### Disassembler Initialization and Engine Fallback
The `Disassembler` class checks for the presence of the `capstone` module during initialization [pyproject.toml:30-30](), [reverify/disasm.py:53-78](). If unavailable, it falls back to a pure-Python x86/x64 decoder [reverify/disasm.py:79-92]().

```python
class Disassembler:
    """Disassembler supporting pure-Python x86/x64 decoding with Capstone auto-switch."""

    def __init__(self, arch: str = "x86_64"):
        self.arch = arch.lower()
        self._capstone_cs = None
        self._init_capstone()

    @property
    def engine(self) -> str:
        return "capstone" if self._capstone_cs is not None else "pure-python"
```
[reverify/disasm.py:53-64]()

Similarly, `MicroEmulator` checks for `unicorn` availability before running CPU emulation steps [reverify/emulator.py:10-25]().

Sources: `reverify/disasm.py` [reverify/disasm.py:7-92](), `reverify/emulator.py` [reverify/emulator.py:10-25](), `reverify/tests/test_arch_guard.py` [reverify/tests/test_arch_guard.py:1-54]()

---

# Page: Worked Examples and Roadmap

# Worked Examples and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EXAMPLE.md](EXAMPLE.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/demo.svg](docs/demo.svg)
- [reverify/exebench.py](reverify/exebench.py)
- [reverify/tests/test_functions_equiv.py](reverify/tests/test_functions_equiv.py)

</details>



## Purpose and Scope

This page covers end-to-end usage walkthroughs derived from `EXAMPLE.md` and the visual demo assets, detailing how the deterministic verification engine catches language model hallucinations in binary analysis [EXAMPLE.md:1-60](), [docs/demo.svg:1-25](). It also outlines the project roadmap from `ROADMAP.md`, detailing the architectural trajectory toward zero-false-accept grounded AI tooling across binaries and verified source code [ROADMAP.md:1-84]().

---

## 1. End-to-End Walkthrough: Catching Hallucinations (`kernel32.dll`)

When language models analyze binaries like `C:\Windows\System32\kernel32.dll`, they rely heavily on training priors. For instance, models frequently hallucinate standard frame prologues (`push rbp; mov rbp, rsp; sub rsp, N`) at entry points because of text-corpus bias [EXAMPLE.md:17-28](). 

`reverify` breaks this loop by decoupling generation from validation. The model proposes a claim via natural language or MCP tools, and the deterministic core (`Verifier` class) inspects the actual binary bytes [EXAMPLE.md:1-8]().

### Round 1: Proposing from Priors
In the first iteration, the model receives only high-level facts (format, architecture, section layout, and entry RVA `0x2c500`) but no disassembly [EXAMPLE.md:10-16](). 
1. The model submits an entry prologue claim: `instructions @ entry (rva 0x2c500) mnemonics ["push","mov","sub"]` [EXAMPLE.md:17-21]().
2. The verifier checks the bytes, refutes the claim, and returns the actual instruction sequence present at the entry point: `mov qword ptr [rsp + 8], rbx ; push rdi ; sub rsp, 0x20 ; mov edi, edx ; mov rbx, rcx` [EXAMPLE.md:20-33]().

### Round 2: Correcting from Evidence
Armed with the true disassembly provided in the verifier's feedback, the model updates its claim. The verification engine confirms the exact operand match, marking the reconstruction as `VERIFIED` and `Grounded` [EXAMPLE.md:39-48]().

```mermaid
graph TD
    A["LLMModel"] -->|"Proposes claim"| B["CliDispatchercli.py"]
    B -->|"Dispatches"| C["Verifierverifier.py"]
    C -->|"Parses Binary"| D["BinaryInfoParserparser.py"]
    C -->|"Checks Bytes"| E["Disassemblerdisasm.py"]
    E -->|"Refutes/Verifies"| F["VerdictResultledger.py"]
    F -->|"Returns Witness"| A
```
*Sources: `EXAMPLE.md:1-61` [EXAMPLE.md:1](), `docs/demo.svg:1-25` [docs/demo.svg:1]()*, `reverify/verifier.py`

---

## 2. Verified Coding and Differential Execution (`functions_equiv` & ExeBench)

Moving beyond raw binary inspection, `reverify` supports differential verification of source-level implementations through the `functions_equiv` claim kind and the `exebench` adapter [reverify/exebench.py:1-35](), [reverify/tests/test_functions_equiv.py:1-6]().

### Execution Model and Gating
Unlike static binary emulation (`behavior.py`), `exebench` compiles candidate source code (C or Python) and executes it against test suites on the host [reverify/exebench.py:1-29](). Because this involves running untrusted compiled code, it is governed by strict safeguards:
- **Off by default**: The adapter returns `inconclusive` unless `REVERIFY_ALLOW_NATIVE_EXEC=1` is explicitly set in the environment [reverify/exebench.py:14-16](), [reverify/tests/test_functions_equiv.py:41-45]().
- **Sandboxing**: Both compilation and execution are routed through `run_sandboxed` in `reverify/sandbox.py`, enforcing wall-clock timeouts, memory limits, output caps, and process limits (`_COMPILE_LIMITS` and `_RUN_LIMITS`) [reverify/exebench.py:46-63]().
- **Witness Generation**: If a candidate code block computes an incorrect output for any test case, the verifier rejects it (`REFUTED`) and records a failing witness tuple (`input`, `reference`, `candidate`) [reverify/tests/test_functions_equiv.py:82-88]().

```mermaid
graph TD
    A["FunctionsEquivClaimverifier.py"] -->|"Invokes"| B["ExebenchVerifyexebench.py"]
    B -->|"Checks Flag"| C["NativeExecAllowedexebench.py"]
    C -->|"Compiles source"| D["CompileCandidateexebench.py"]
    D -->|"Enforces limits"| E["SandboxLimits_COMPILE_LIMITS"]
    D -->|"Runs binary"| F["RunCaseexebench.py"]
    F -->|"Enforces limits"| G["SandboxLimits_RUN_LIMITS"]
    G -->|"Compares I/O"| H["VerdictPassFailverifier.py"]
```
*Sources: `reverify/exebench.py:1-155` [reverify/exebench.py:1](), `reverify/tests/test_functions_equiv.py:1-126` [reverify/tests/test_functions_equiv.py:1]()*, `reverify/sandbox.py`

---

## 3. Project Roadmap and Zero-False-Accept Goals

The long-term trajectory of `reverify` focuses on cementing its position as a rigorous reference standard for grounded AI tools [ROADMAP.md:1-5](). The active development roadmap organizes goals by leverage:

| Priority Area | Objective | Implementation Path / Artifacts |
| :--- | :--- | :--- |
| **1. Benchmarks** | Establish reproducible metrics that researchers can cite. | `benchmarks/reexec_dataset.py`, reconstruction corpus (12 functions), false-accept gate integration in CI [ROADMAP.md:7-29](). |
| **2. Differential Engine** | Require multi-engine agreement before issuing `VERIFIED` verdicts. | Integrate Ghidra headless as a second CFG/decompiler source alongside `angr` [ROADMAP.md:30-40](). |
| **3. Hardening** | Secure native execution against hostile inputs and malformed binaries. | POSIX rlimits and Windows Job Objects in `reverify/sandbox.py`, extended parser fuzzing [ROADMAP.md:41-50](). |
| **4. IDE/Disassembler Plugins** | Meet reverse engineers in interactive toolchains. | Ghidra, IDA Pro, and Binary Ninja plugins for live claim verification [ROADMAP.md:51-59](). |
| **5. Deeper Claim Kinds** | Expand beyond binaries into structured contracts and architecture breadth. | `functions_equiv` CLI runner, struct/type recovery, path feasibility analysis, RISC-V/MIPS support [ROADMAP.md:60-75](). |
| **6. Published Specifications** | Formally document agent hand-off protocols. | `SPEC-rollover.md` detailing receipt schemas, fail-closed rules, and multi-CLI adapters [ROADMAP.md:76-84](). |

*Sources: `ROADMAP.md:1-85` [ROADMAP.md:1]()*

---

# Page: Verification Core

# Verification Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/py.typed](reverify/py.typed)
- [reverify/tests/test_verifier.py](reverify/tests/test_verifier.py)
- [reverify/verifier.py](reverify/verifier.py)

</details>



The **Verification Core** is the deterministic anti-hallucination engine of `reverify`. Its core philosophy is replacing LLM guesswork with strict tool execution: language models propose hypotheses (claims) about a binary file, and `reverify` acts as the unyielding judge by running parsers, pattern scanners, disassemblers, emulators, and semantic analyzers against the actual bytes [reverify/verifier.py:1-36]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["LLMAgentHypothesis"] --> B["ClaimDataclass"]
    end
    subgraph CodeEntitySpace
        B --> C["Verifier_verifier.py"]
        C --> D["parse_binary_binary.py"]
        C --> E["Disassembler_disasm.py"]
        C --> F["make_emulator_emulator.py"]
        C --> G["semantic_view_semantic.py"]
    end
    C --> H["Verdict_VERIFIED_REFUTED"]
    
    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
Sources: `reverify/verifier.py:1-36`

For detailed information on specific sub-topics, refer to the respective child pages:
- [Claims, Verdicts and Address Spaces](#2.1)
- [Information-Weighted Scoring](#2.2)
- [Binary Parsing and Structural Analysis](#2.3)
- [Semantic Layer (angr)](#2.4)
- [Disassembly, Emulation and Proofs](#2.5)
- [Execution-Based Verification and Sandboxing](#2.6)

---

## 2.1. Claims, Verdicts and Address Spaces

A `Claim` represents a single structured hypothesis regarding a binary, such as expected byte sequences, integer values at offsets, instruction patterns, or protocol fields [reverify/verifier.py:82-104](). The `Verifier` inspects these claims and assigns a rigorous verdict (`VERIFIED`, `REFUTED`, `INCONCLUSIVE`, `OBSERVED`, or `INVALIDATED`) [reverify/verifier.py:12-23](). 

Address spaces can be specified as file offsets, RVAs (Relative Virtual Addresses), or VAs (Virtual Addresses), with automatic resolution through the binary section headers [reverify/verifier.py:88-90]().

For deep technical documentation, see [Claims, Verdicts and Address Spaces](#2.1).

Sources: `reverify/verifier.py:12-124`, `reverify/tests/test_verifier.py:13-30`

---

## 2.2. Information-Weighted Scoring

Preventing "easy wins" via trivial assertions (e.g., verifying that a file starts with `MZ`) requires an information-theoretic scoring model [reverify/verifier.py:24-35](). Influenced by CORE and FActScore, `reverify` computes surprisal weights based on claim specificity and entropy while penalizing duplicates, self-references, and echoes of tool outputs [reverify/verifier.py:28-35]().

For a complete breakdown of entropy calculation, surprisal tiers, and replay receipts, see [Information-Weighted Scoring](#2.2).

Sources: `reverify/verifier.py:24-35`, `reverify/verifier.py:141-148`

---

## 2.3. Binary Parsing and Structural Analysis

Before high-level reasoning occurs, binaries undergo structural analysis via `parse_binary` [reverify/verifier.py:52]() and specialized format parsers. The layer supports full LIEF integration with a robust pure-Python fallback to ensure operation even in minimal environments [reverify/verifier.py:48-52]().

For implementation details on PE/ELF parsing, protocol dissectors, and round-tripping, see [Binary Parsing and Structural Analysis](#2.3).

Sources: `reverify/verifier.py:48-52`, `reverify/verifier.py:151-172`

---

## 2.4. Semantic Layer (`angr`)

When simple syntactic pattern matching is insufficient, `reverify` leverages `angr` through `SemanticView` to recover functions, construct Control Flow Graphs (CFGs), resolve cross-references (xrefs), and analyze program reachability [reverify/verifier.py:55](). This elevates evidence into the `DERIVED` tier while gracefully falling back when `angr` is unavailable [reverify/verifier.py:55]().

For advanced function recovery and CFG traversal details, see [Semantic Layer (angr)](#2.4).

Sources: `reverify/verifier.py:55`

---

## 2.5. Disassembly, Emulation and Proofs

To check behavioral properties, the verification engine integrates `Capstone` for multi-architecture disassembly and `Unicorn` for micro-emulation [reverify/verifier.py:49-50](). For symbolic reasoning, Z3-backed expression equivalence (`prove_expr_equiv`) evaluates whether two routines are mathematically identical [reverify/verifier.py:53]().

```mermaid
graph TD
    subgraph VerificationEngine
        V["Verifier_verifier.py"] --> D["Disassembler_disasm.py"]
        V --> E["MicroEmulator_emulator.py"]
        V --> Z["Z3Prover_behavior.py"]
    end
    D --> |"Instructions"| R1["Result"]
    E --> |"RegisterState"| R2["Result"]
    Z --> |"SymbolicEquivalence"| R3["Result"]

    style VerificationEngine fill:none,stroke:#333,stroke-width:2px
```
Sources: `reverify/verifier.py:48-53`, `reverify/tests/test_verifier.py:72-122`

For architecture guards, backend availability reports, and equivalence proofs, see [Disassembly, Emulation and Proofs](#2.5).

Sources: `reverify/verifier.py:48-53`, `reverify/tests/test_verifier.py:72-122`

---

## 2.6. Execution-Based Verification and Sandboxing

When static and symbolic methods are inconclusive, execution-based verification (`functions_equiv_verify`, `exebench_verify`) tests binary snippets directly inside a secure sandbox [reverify/verifier.py:54](). Native execution is strictly gated behind environment controls like `REVERIFY_ALLOW_NATIVE_EXEC`, paired with `SandboxLimits` to constrain system resources [reverify/verifier.py:54]().

For sandbox resource enforcement and exebench runners, see [Execution-Based Verification and Sandboxing](#2.6).

Sources: `reverify/verifier.py:54`

---

# Page: Claims, Verdicts and Address Spaces

# Claims, Verdicts and Address Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/py.typed](reverify/py.typed)
- [reverify/tests/test_oracle.py](reverify/tests/test_oracle.py)
- [reverify/tests/test_verifier.py](reverify/tests/test_verifier.py)
- [reverify/verifier.py](reverify/verifier.py)

</details>



This section covers the core verification mechanics of `reverify`, detailing how LLM-generated hypotheses are encapsulated into structured claims, dispatched to deterministic checking routines, evaluated against strict verdict semantics, cascaded through dependency trees, and resolved across different binary address spaces.

---

## 1. The `Claim` Dataclass and Input Parsing

A *claim* represents a structured hypothesis regarding a binary target (e.g., specific byte sequences, instruction flows, register states after emulation, or protocol structures) [reverify/verifier.py:2-10](). The `Claim` dataclass encapsulates these parameters, free-text rationales, and execution dependencies [reverify/verifier.py:82-104]().

### `Claim` Structure and Attributes

The `Claim` dataclass is defined with the following fields [reverify/verifier.py:82-104]():
* `kind`: A string matching one of the supported claim types [reverify/verifier.py:98]().
* `params`: A dictionary containing kind-specific arguments (such as offsets, expected values, or mode flags) [reverify/verifier.py:99]().
* `note`: A free-text rationale string that is rendered separately and never verified directly [reverify/verifier.py:100]().
* `id`: An optional string identifier allowing downstream claims to establish dependencies [reverify/verifier.py:101]().
* `depends_on`: A list of claim identifiers (`id`) upon which this claim relies; if any dependency fails, this claim is automatically invalidated [reverify/verifier.py:102]().
* `observe`: A boolean flag instructing the engine to report the actual value instead of testing an assertion [reverify/verifier.py:103]().

The `Claim.from_dict()` class method handles incoming dictionaries, supporting both explicit parameter dicts and flat dictionaries where unreserved keys are automatically mapped to `params` [reverify/verifier.py:105-123](). Malformed inputs lacking a `kind` field raise a `ClaimError` [reverify/verifier.py:78-80, 107-108]().

```mermaid
graph TD
    A["Raw JSON/Dict Input"] --> B["Claim.from_dict()"]
    B --> C{"Has 'kind'?"}
    C -- "No" --> D["Raise ClaimError"]
    C -- "Yes" --> E["Extract _META_KEYS & params"]
    E --> F["Instantiate Claim Dataclass"]
    F --> G["Verifier.verify(claim)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for claim ingestion.*

Sources: [reverify/verifier.py:78-124]()

---

## 2. Supported Claim Kinds and Dispatch Architecture

The `Verifier` class maintains a catalog of supported verification routines [reverify/verifier.py:162-176](). When `verify()` is invoked on a `Claim`, the engine checks dependency cascades and dispatches execution to internal `_check_*` handlers based on `claim.kind`.

### Supported Claim Kinds

The core verification engine supports the following claim kinds [reverify/verifier.py:165-176]():
* `bytes_at`: Asserts raw byte sequences at a given file offset or address.
* `u16_at`, `u32_at`, `u64_at`: Asserts integer values loaded from specific offsets.
* `pattern_present`: Searches for byte patterns, supporting wildcards (`??`).
* `string_present`: Asserts the presence or occurrence count of text strings.
* `instructions`: Disassembles code at an offset and verifies exact or subsequence instruction mnemonics.
* `emulate_result`: Emulates code snippets and verifies final CPU register states.
* `behavior_equiv` / `prove_equiv`: Evaluates behavioral equivalence or symbolic proofs using backend analysis.
* `exebench`: Executes sandboxed binary functions for empirical validation.

```mermaid
graph TD
    subgraph Natural Language Space
        NL1["LLM Claim: 'The function at 0x1000 pushes rbp and moves rsp'"]
    end

    subgraph Code Entity Space
        NL1 --> C["Claim(kind='instructions', params=...)"]
        C --> V["Verifier.verify(claim)"]
        V --> D{_check_* Dispatch}
        D -->|instructions| H["_check_instructions()"]
        D -->|bytes_at| H2["_check_bytes_at()"]
        D -->|emulate_result| H3["_check_emulate_result()"]
    end

    style NL1 fill:#fff,stroke:#333,stroke-width:1px
    style V fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Dispatch architecture bridging claim specifications to internal `_check_*` handlers.*

Sources: [reverify/verifier.py:82-176](), [reverify/tests/test_verifier.py:13-172]()

---

## 3. Verdict Semantics and Dependency Cascades

Every evaluated claim results in a deterministic verdict [reverify/verifier.py:12-23]. The engine defines five distinct verdict states:

1. **`VERIFIED`**: The binary bytes and execution context directly support the assertion [reverify/verifier.py:14]().
2. **`REFUTED`**: The binary evidence directly contradicts the assertion [reverify/verifier.py:15]().
3. **`INCONCLUSIVE`**: Analysis tools cannot resolve the claim due to malformed parameters, out-of-bounds offsets, or unsupported binary formats [reverify/verifier.py:16-17]().
4. **`OBSERVED`**: The claim requested value extraction rather than assertion (`observe: true` or missing expected values); the actual value is reported without scoring penalty or reward [reverify/verifier.py:18-20]().
5. **`INVALIDATED`**: The claim depends (`depends_on`) on another claim that resulted in `REFUTED` [reverify/verifier.py:21-23]().

### Dependency Cascades (`depends_on`)

If a claim specifies `depends_on: ["id_1"]`, the verifier checks the cached verdict of `"id_1"` prior to execution. If `"id_1"` is `REFUTED` or `INVALIDATED`, execution of the dependent claim is short-circuited, and its verdict is immediately set to `INVALIDATED`. This prevents cascading false assumptions from propagating through agent reasoning chains.

Sources: [reverify/verifier.py:12-23, 78-124]()

---

## 4. Address Space Resolution (File Offset vs RVA vs VA)

Binary analysis requires translating between three distinct address spaces:
* **File Offset (Raw)**: The physical byte offset from the beginning of the binary file on disk.
* **Relative Virtual Address (RVA)**: The offset of an item from the image base when loaded into memory.
* **Virtual Address (VA)**: The absolute memory address where the item resides when loaded (`ImageBase + RVA`).

### Resolution Mechanism

Parameters specifying offsets support a `space` specifier (`"file"` (default), `"rva"`, or `"va"`). The verifier interacts with the binary parsing subsystem to translate addresses through section tables. When an offset is evaluated, the resulting evidence structure normalizes and echoes all three representations (file offset, RVA, and VA) to ensure unambiguous auditing [reverify/verifier.py:88-90].

Sources: [reverify/verifier.py:88-90, 52-64](), [reverify/tests/test_verifier.py:115-121]()

---

# Page: Information-Weighted Scoring

# Information-Weighted Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reverify/verifier.py](reverify/verifier.py)

</details>



This page documents the information-weighted scoring and anti-gaming subsystem of `reverify`, located primarily in `reverify/verifier.py`. The subsystem implements a CORE/FActScore-inspired verification and scoring framework designed to prevent LLMs from inflating confidence scores through trivial, redundant, or self-referential claims [reverify/verifier.py:24-36]().

---

## 1. Purpose and Scope

In automated verification of LLM outputs, naive counting of verified claims fails because models can easily accumulate high scores by asserting self-evident trivia (e.g., "the file begins with `MZ`", "the `.text` section exists") [reverify/verifier.py:26-27](). 

The information-weighted scoring engine addresses this by:
- Assigning dynamic **surprisal weights** based on claim specificity and kind [reverify/verifier.py:30-31]().
- Zeroing out weights for trivial, duplicate, self-referential, or tool-echoed claims [reverify/verifier.py:28-31]().
- Factoring in byte-level **entropy** (`shannon_entropy`) and **rarity** metrics (`_occurrences`) [reverify/verifier.py:52]().
- Producing cryptographically sound **receipts** for deterministic replay and verification auditing.

Sources: [reverify/verifier.py:1-36](), [README.md:24-33]()

---

## 2. CORE and FActScore-Inspired Surprisal Weighting

Adapting the CORE refinement of FActScore (Jiang et al., 2024), `reverify` distinguishes between raw verification and *informative grounding* [reverify/verifier.py:33-35](). Each evaluated `Claim` yields a verdict and a numeric `weight` [reverify/verifier.py:28]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["LLM Proposed Hypothesis"]
        NL2["Natural Language Rationale / Note"]
    end

    subgraph "CodeEntitySpace"
        C["Claim dataclass\nreverify/verifier.py:83"]
        V["Verifier engine\nreverify/verifier.py:162"]
        S["Surprisal & Entropy Engine\nreverify/verifier.py:141"]
        Sc["Scoring Accumulator\ninformation & grounded"]
    end

    NL1 -->|Parsed| C
    NL2 -->|Stored as note| C
    C -->|Dispatched| V
    V -->|Computed Metrics| S
    S -->|Assigned Weight| Sc

    style NL1 fill:none,stroke:#000,stroke-width:1px
    style NL2 fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style V fill:none,stroke:#000,stroke-width:1px
    style S fill:none,stroke:#000,stroke-width:1px
    style Sc fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Bridging Natural Language Space to Code Entity Space during claim parsing and weighting.*

Sources: [reverify/verifier.py:24-36](), [reverify/verifier.py:82-124]()

---

## 3. Entropy and Rarity Computation

To evaluate whether a byte pattern or structural claim carries genuine informational value, the verifier computes normalized entropy and occurrence frequency against the binary payload.

- **Normalized Entropy (`_entropy_norm`)**: Computes Shannon entropy relative to the maximum possible entropy for a buffer of length $n$ ($0.0$ to $1.0$) [reverify/verifier.py:141-147]():
  $$\text{max\_h} = \min(8.0, \log_2(n))$$
  $$\text{entropy\_norm} = \frac{\text{shannon\_entropy}(\text{buf})}{\text{max\_h}}$$
- **Frequency Rarity (`_occurrences`)**: Scans the binary blob to count exact substring/byte pattern occurrences (`_occurrences`), penalizing patterns that occur ubiquitously throughout the binary [reverify/verifier.py:150-160]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Buf["Target Binary Buffer bytes"]
        SE["shannon_entropy\nreverify/binary.py:52"]
        EN["_entropy_norm\nreverify/verifier.py:141"]
        OC["_occurrences\nreverify/verifier.py:150"]
        WCalc["Surprisal & Weight Assignment"]
    end

    Buf --> SE
    SE --> EN
    Buf --> OC
    EN --> WCalc
    OC --> WCalc

    style Buf fill:none,stroke:#000,stroke-width:1px
    style SE fill:none,stroke:#000,stroke-width:1px
    style EN fill:none,stroke:#000,stroke-width:1px
    style OC fill:none,stroke:#000,stroke-width:1px
    style WCalc fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Entropy and rarity pipeline in Code Entity Space.*

Sources: [reverify/verifier.py:48-68](), [reverify/verifier.py:141-160]()

---

## 4. Triviality, Duplicate, and Self-Reference Detection

To prevent anti-gaming violations, the scoring subsystem filters and zero-weights claims meeting specific disqualifying criteria [reverify/verifier.py:28-31]():

1. **Trivial Claims**: Assertions directly derivable from standard introductory file headers or boilerplate structures (e.g., standard section names present in almost every PE/ELF binary) [reverify/verifier.py:26-28]().
2. **Self-Reference**: Inline code or data assertions referencing regions or offsets that do not actually exist within the binary layout [reverify/verifier.py:28-30]().
3. **Duplicates**: Subsequent identical claims asserting the same parameters after the first validated instance [reverify/verifier.py:30]().
4. **Tool Echoes**: Claims that merely re-assert values previously emitted by tool outputs in the conversation history [reverify/verifier.py:30-31]().

Claims flagged under these conditions receive a weight of `0`, ensuring they contribute nothing to the aggregate `information` score even if technically `VERIFIED` [reverify/verifier.py:28-32]().

Sources: [reverify/verifier.py:24-36]()

---

## 5. Grounding Thresholds and Verdict Semantics

The verifier establishes strict categorization rules for every evaluated claim [reverify/verifier.py:12-23]():

- **`VERIFIED`**: The binary artifacts substantiate the claim [reverify/verifier.py:14]() (surprisal weight applied).
- **`REFUTED`**: The binary contradicts the claim [reverify/verifier.py:15]() (triggers cascade invalidation on dependent claims).
- **`INCONCLUSIVE`**: Tools cannot evaluate the claim due to malformed parameters, out-of-bounds offsets, or unsupported formats [reverify/verifier.py:16-17]().
- **`OBSERVED`**: The claim requested value extraction (`observe: true` or missing expected values); reported without weighting [reverify/verifier.py:18-20]().
- **`INVALIDATED`**: The claim depended (`depends_on`) on a predecessor claim that was refuted [reverify/verifier.py:21-23]().

The final assessment aggregates verified weighted scores into two primary metrics exposed to agents and CI pipelines:
- **`information`**: Sum of weights of successfully verified, non-trivial claims [reverify/verifier.py:31-33]().
- **`grounded`**: Boolean or composite metric indicating that verified claims meet minimum surprisal and factual thresholds [reverify/verifier.py:33-35]().

Sources: [reverify/verifier.py:12-36](), [reverify/verifier.py:82-124]()

---

## 6. Receipts for Replay

To guarantee reproducibility and auditability, each verification run generates a structured receipt containing:
- Binary cryptographic hashes (SHA-256).
- Exact claim parameters and translation mappings across address spaces (`file`, `rva`, `va`) [reverify/verifier.py:88-90]().
- Individual claim verdicts, computed weights, entropy metrics, and observed tool evidence bytes.
- Environment metadata (Python version, active backend engines like Capstone, Unicorn, Lief, or Z3) [reverify/verifier.py:40-46]().

These receipts can be stored within the ledger (`.reverify/ledger/`) or replayed deterministically via the CLI [README.md:32-35]().

Sources: [README.md:32-35](), [reverify/verifier.py:40-76]()

---

# Page: Binary Parsing and Structural Analysis

# Binary Parsing and Structural Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/binary.py](reverify/binary.py)
- [reverify/pe_parser.py](reverify/pe_parser.py)
- [reverify/protocol_parser.py](reverify/protocol_parser.py)
- [reverify/semantic.py](reverify/semantic.py)
- [reverify/tests/test_agent.py](reverify/tests/test_agent.py)
- [reverify/tests/test_backends_binary.py](reverify/tests/test_backends_binary.py)
- [reverify/tests/test_differential.py](reverify/tests/test_differential.py)
- [reverify/tests/test_hardening.py](reverify/tests/test_hardening.py)
- [reverify/tests/test_pe_parser.py](reverify/tests/test_pe_parser.py)
- [reverify/tests/test_protocol_parser.py](reverify/tests/test_protocol_parser.py)

</details>



## 1. Purpose and Scope

The binary parsing and structural analysis subsystem provides a unified interface for parsing PE, ELF, and Mach-O executables, as well as raw byte streams. It acts as the foundational data provider for the deterministic verification engine, translating raw files into normalized structural representations (`BinaryInfo` and `Section`) and managing address space transformations across file offsets, relative virtual addresses (RVAs), and virtual addresses (VAs). 

To ensure high availability across environments where native C-extension libraries may or may not be present, the subsystem implements a dual-backend strategy: it leverages **LIEF** when available for comprehensive structural extraction, and falls back to a pure-Python PE parser and header reader otherwise. Additionally, it includes utility dissectors for binary serialization formats (Protobuf and TLV) and relies on rigorous differential and fuzz testing suites to guarantee soundness and prevent parsing regressions.

Sources: `reverify/binary.py:1-48`

---

## 2. Unified Binary Interface and Structures (`BinaryInfo` & `Section`)

The core abstraction layer normalizes diverse binary file formats into standard Python dataclasses. Every parsed binary yields a `BinaryInfo` instance containing metadata, section headers, imports, exports, and architectural characteristics, regardless of whether it was parsed via LIEF or the pure-Python fallback.

### Data Structures

- `Section`: Represents a mapped section within the binary layout, storing its name, virtual address, virtual size, raw size, and file offset [reverify/binary.py:25-31]().
- `BinaryInfo`: Aggregates format descriptors (`"PE" | "ELF" | "MachO" | "raw"`), architecture specifics, bits, entrypoints, image bases, section lists, imported symbols, and exported functions [reverify/binary.py:34-48]().

```
+-------------------------------------------------------------+
|                      parsing_workflow                       |
+-------------------------------------------------------------+
| "Input Bytes" --> parse_binary()                            |
|                       |                                     |
|                       +--> [HAS_LIEF == True]               |
|                       |      |                              |
|                       |      v                              |
|                       |    _parse_with_lief()               |
|                       |                                     |
|                       +--> [HAS_LIEF == False / Fallback]   |
|                              |                              |
|                              v                              |
|                            PEParser / Minimal ELF Reader    |
|                                                             |
|                       [Unified BinaryInfo Output]           |
|                         - format: str                       |
|                         - arch: str                         |
|                         - sections: List[Section]           |
|                         - imports / exports                 |
+-------------------------------------------------------------+
```
Sources: `reverify/binary.py:24-48`, `reverify/binary.py:110-130`

---

## 3. Backend Strategy: LIEF vs. Pure-Python Fallback

Binary parsing in `reverify` is designed to degrade gracefully rather than fail when optional compiled dependencies are absent.

### Parsing Engine Dispatch
The entry point function `parse_binary(data: bytes, prefer: str = "auto")` manages selection between the native LIEF extension and the pure-Python fallback parsers [reverify/binary.py:159-176](). 

- **LIEF Backend**: When installed (`HAS_LIEF == True`), `_parse_with_lief` extracts full imports, exports, relocations, and section attributes across PE, ELF, and Mach-O files [reverify/binary.py:3-5]().
- **Pure-Python Fallback**: If LIEF is missing, `PEParser` processes PE32/PE32+ file headers, section tables, data directories, imports, and exports directly via `struct` unpacking [reverify/pe_parser.py:11-30](). For ELF, a minimal header reader parses ELF64/ELF32 structures.

```
+-------------------------------------------------------------+
|                     backend_dispatch_tree                   |
+-------------------------------------------------------------+
| [parse_binary]                                              |
|   |-- prefer == "lief" or ("auto" and HAS_LIEF)             |
|   |     `--> _parse_with_lief() -> lief.parse()             |
|   |                                                         |
|   `-- fallback or prefer == "pure"                          |
|         |-- MZ Magic detected -> PEParser()                 |
|         |-- 7FELF Magic detected -> Minimal ELF Reader      |
|         `-- Otherwise -> Raw Byte Stream                    |
+-------------------------------------------------------------+
```
Sources: `reverify/binary.py:1-6`, `reverify/pe_parser.py:11-30`, `reverify/tests/test_backends_binary.py:52-89`

---

## 4. Address Space Translation and Round-Tripping

Binary analysis frequently requires translating between different coordinate systems: file offsets (disk storage), Relative Virtual Addresses (RVAs, memory offsets relative to image base), and Virtual Addresses (VAs, absolute memory locations).

### Translation Logic
`BinaryInfo` implements loaded section filtering and coordinate mapping, ensuring that unmapped sections (such as `.debug_*` or `.symtab` with RVA `0`) do not participate in memory address translation [reverify/binary.py:75-101]().

| Method | Purpose | Implementation Details |
| :--- | :--- | :--- |
| `loaded_sections()` | Filters sections mapped at runtime | Returns sections where `virtual_address != 0` [reverify/binary.py:75-76]() |
| `rva_to_offset(rva)` | Translates RVA to file offset | Scans `loaded_sections()`, checks span `max(virtual_size, raw_size)` [reverify/binary.py:78-83]() |
| `offset_to_rva(off)` | Translates file offset to RVA | Maps raw file boundaries to virtual spans [reverify/binary.py:85-89]() |
| `va_to_offset(va)` | Translates absolute VA to file offset | Subtracts `image_base` to yield RVA, then calls `rva_to_offset()` [reverify/binary.py:91-94]() |

Sources: `reverify/binary.py:68-101`, `reverify/tests/test_hardening.py:91-122`

---

## 5. Protocol and Serialization Dissectors

Beyond executable formats, `reverify` includes lightweight parsers for common binary serialization protocols and serialization wire formats encountered during reverse engineering.

### Dissector Components
- **Varint Engine**: `decode_varint()` and `encode_varint()` handle LEB128/Protobuf variable-length integer encoding and decoding with overflow protection [reverify/protocol_parser.py:11-39]().
- **Protobuf Dissector**: `ProtobufDissector.dissect()` processes raw wire-format byte streams without requiring `.proto` schema definitions, decoding varints, fixed32/64 values, length-delimited strings, and nested messages [reverify/protocol_parser.py:41-121]().
- **TLV Dissector**: `TLVDissector.dissect()` parses Type-Length-Value packet structures with configurable type and length widths [reverify/protocol_parser.py:124-163]().
- **Hexdump Utility**: `format_hexdump()` generates standard side-by-side hexadecimal and ASCII representations with configurable base addresses [reverify/protocol_parser.py:166-174]().

Sources: `reverify/protocol_parser.py:1-175`, `reverify/tests/test_protocol_parser.py:1-51`

---

## 6. Differential and Robustness Testing

To ensure that structural analysis and parsing logic remain sound against both malformed inputs and version divergence, `reverify` employs an extensive differential and fuzz testing suite.

### Testing Methodologies
1. **Differential Parsing**: Cross-checks the output of the pure-Python parser against LIEF across a corpus of real binaries (PE, ELF, Mach-O) to ensure exact agreement on headers, sections, entrypoints, and image bases [reverify/tests/test_differential.py:105-135]().
2. **Address Round-Tripping**: Validates that translating from file offsets to RVAs/VAs and back returns the original coordinate without drift [reverify/tests/test_differential.py:3-7]().
3. **Fuzz & Robustness Guarantees**: Asserts that truncated, malformed, or garbage byte sequences never raise unhandled exceptions or yield false `VERIFIED` verdicts, gracefully returning parsing errors instead [reverify/tests/test_differential.py:3-7](), [reverify/tests/test_hardening.py:84-89]().

Sources: `reverify/tests/test_differential.py:1-163`, `reverify/tests/test_hardening.py:60-89`

---

# Page: Semantic Layer (angr)

# Semantic Layer (angr)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/angr.yml](.github/workflows/angr.yml)
- [reverify/binary.py](reverify/binary.py)
- [reverify/semantic.py](reverify/semantic.py)
- [reverify/tests/test_differential.py](reverify/tests/test_differential.py)
- [reverify/tests/test_semantic.py](reverify/tests/test_semantic.py)

</details>



## Purpose and Scope

The Semantic Layer, implemented in `reverify/semantic.py`, bridges low-level binary data (bytes, instructions, sections) with high-level reverse engineering concepts (functions, call graphs, cross-references, and reachability). Because raw byte scanning cannot reliably determine function boundaries or inter-procedural control flow, Reverify integrates with **angr** (`CFGFast`) while maintaining a thin, engine-neutral representation via the `:class:`SemanticView` data structure. 

This page details how function recovery works, how structural call edges and cross-references (xrefs) are indexed and queried, why analysis-derived claims operate under the `DERIVED` evidence tier, and how the toolkit degrades gracefully using a pure-Python fallback when `angr` is not installed.

Sources: `reverify/semantic.py:1-44`, `reverify/tests/test_semantic.py:1-10`

---

## SemanticView and Function Recovery Data Structures

The semantic layer abstracts program analysis outputs into two core dataclasses: `:class:`Function` and `:class:`SemanticView`. All addresses within the view are stored as Relative Virtual Addresses (RVAs) relative to the image base, aligning with Reverify's address translation subsystem.

### Function Dataclass
The `:class:`Function` structure records metadata for individual subroutines discovered during analysis [reverify/semantic.py:46-56]:
- `rva`: Relative Virtual Address of the function entry point.
- `name`: Recovered or exported symbol name.
- `size`: Total byte size of the function body.
- `blocks`: Count of basic blocks comprising the function.
- `is_import`: Boolean flag indicating if the function is an external stub (extern / PLT).
- `is_export`: Boolean flag indicating if the function is part of the binary export table.
- `returning`: Optional boolean indicating function return behavior.
- `callees` / `callers`: List of integer RVAs representing direct inter-procedural call edges.

### SemanticView Dataclass
The `:class:`SemanticView` acts as an engine-agnostic container for the entire program's semantic metadata [reverify/semantic.py:78-91]:
- `engine`: Identifies the analysis engine backend (e.g., `"angr"` or `"pure-python"`).
- `version`: Version string of the active analysis engine.
- `complete`: Boolean flag (`False` when falling back to header-only information).
- `functions`: Dictionary mapping function start RVAs to `:class:`Function` objects.
- `edges`: Set of `(caller_rva, callee_rva)` tuples.
- `xrefs`: Dictionary mapping target RVAs to lists of referencing instruction contexts.
- `reachable`: Set of function RVAs reachable from the binary entry point.

Once populated, `:meth:`SemanticView.finalize` indexes the view by sorting basic block spans, sorting entry points, building string name lookup tables (`_by_name`), and bidirectional call edge lists [reverify/semantic.py:95-109].

Sources: `reverify/semantic.py:46-110`

---

## CFG, Call Edges, and Cross-References (Xrefs)

Querying semantic properties during claim verification relies on robust indexing methods defined on `:class:`SemanticView`:

- `:meth:`SemanticView.function_at`: Direct lookup of a function by its entry RVA [reverify/semantic.py:113-114].
- `:meth:`SemanticView.function_containing`: Resolves whether an arbitrary RVA falls within a function body using bisect search over basic block ranges (`_blocks`) [reverify/semantic.py:116-128].
- `:meth:`SemanticView.nearest_function_start`: Finds the closest valid function prologue relative to an arbitrary offset [reverify/semantic.py:130-145].
- `:meth:`SemanticView.resolve_name`: Resolves function names (case-insensitive and handling `lib!func` formats) to their corresponding RVAs [reverify/semantic.py:146-154].
- `:meth:`SemanticView.callees_of` / `:meth:`SemanticView.callers_of`: Inter-procedural traversal helpers [reverify/semantic.py:156-163].
- `:meth:`SemanticView.references_to`: Retrieves all cross-references pointing to a specified RVA [reverify/semantic.py:164-165].

```mermaid
title "SemanticView Query Dispatch Flow"

graph TD
    A["Claim(\"calls\", params)"] --> B["Verifier.verify()"]
    B --> C["SemanticView.resolve_name()"]
    C --> D["SemanticView.function_at()"]
    D --> E["SemanticView.callees_of()"]
    E --> F{{"Target in callees?"}}
    F -- "Yes" --> G["VERIFIED"]
    F -- "No" --> H["REFUTED"]
```
Sources: `reverify/semantic.py:111-169`, `reverify/tests/test_semantic.py:125-142`

---

## The DERIVED Evidence Tier and Analysis Honesty

Control-flow graph reconstruction using algorithms like `CFGFast` is heuristic. It can miss functions reached exclusively through computed indirect jumps, or improperly split and merge basic block boundaries. 

To maintain strict epistemic integrity, Reverify enforces an **honesty policy**:
1. **Evidence Tier**: Semantic claims (such as `function_at`, `calls`, `references`, and `reachable_from_entry`) are recorded at the `DERIVED` evidence tier, sitting below the deterministic `VERIFIED` tier [reverify/semantic.py:15-20, reverify/tests/test_semantic.py:25].
2. **Metadata Transparency**: Every verification receipt explicitly names the analysis engine (`engine: "angr"`) and its version, ensuring that downstream agents and auditors can distinguish between absolute byte-level proof and heuristic compiler analysis [reverify/semantic.py:78-82, reverify/tests/test_semantic.py:111-112].

```mermaid
title "Natural Language Space to Code Entity Space - Engine-Backed Resolution"

graph TD
    NL["LLM Claim: Function X calls Function Y"] --> V["Verifier"]
    V --> SV["SemanticView (angr CFGFast)"]
    SV --> F["Function(rva, name)"]
    SV --> E["edges(caller_rva, callee_rva)"]
    E --> R{{"DERIVED Verdict"}}
```
Sources: `reverify/semantic.py:15-24`, `reverify/tests/test_semantic.py:25-26,85-113`

---

## Pure Fallback View (Graceful Degradation)

When `angr` is not installed, Reverify does not fail or guess. Instead, it constructs a pure-Python fallback view based entirely on header information and export tables extracted via `parse_binary` [reverify/semantic.py:18-20, reverify/tests/test_semantic.py:48-83]:

- **Known Constants**: Only the binary entry point and known export RVAs are treated as verified function starts (`complete = False`) [reverify/semantic.py:83, reverify/tests/test_semantic.py:56-63].
- **Safe Inconclusive Responses**: Any deep semantic query (such as arbitrary mid-function inspection, call graph edges between internal routines, or reachability analysis) automatically returns `INCONCLUSIVE` rather than fabricating a guess [reverify/semantic.py:19-20, reverify/tests/test_semantic.py:66-83].
- **Install Guidance**: Fallback receipts include structured installation hints (`pip install "reverify[angr]"`) to guide users toward full semantic capability [reverify/semantic.py:43, reverify/tests/test_semantic.py:64,78].

```mermaid
title "Natural Language Space to Code Entity Space - Pure Fallback Resolution"

graph TD
    NL2["LLM Claim: Internal routine calls helper"] --> V2["Verifier"]
    V2 --> PF["SemanticView (pure fallback)"]
    PF --> EX["Export Table & Entry Point Only"]
    EX --> INC{{"INCONCLUSIVE (No Guessing)"}}
```
Sources: `reverify/semantic.py:18-24,43`, `reverify/tests/test_semantic.py:48-84`, `.github/workflows/angr.yml:32-37`

---

## Summary of Semantic Claim Kinds

| Claim Kind | Parameters | Behavior with `angr` (`complete=True`) | Behavior in Pure Fallback (`complete=False`) |
| :--- | :--- | :--- | :--- |
| `function_at` | `offset`, `space`, `name` | Verifies function boundaries, exact RVA matches, and symbol names [reverify/tests/test_semantic.py:107-121]. | Verifies only entry point and known exports; returns `INCONCLUSIVE` elsewhere [reverify/tests/test_semantic.py:69-75]. |
| `calls` | `from`, `to` | Inspects recovered call edges in `edges` set and function `callees` [reverify/tests/test_semantic.py:125-142]. | Returns `INCONCLUSIVE` with installation hint [reverify/tests/test_semantic.py:76-78]. |
| `references` | `to`, `space` | Queries indexed cross-references (`xrefs`) [reverify/tests/test_semantic.py:79-80]. | Returns `INCONCLUSIVE` [reverify/tests/test_semantic.py:79-80]. |
| `reachable_from_entry` | `name` | Checks membership in `reachable` RVA set [reverify/tests/test_semantic.py:81-82]. | Returns `INCONCLUSIVE` [reverify/tests/test_semantic.py:81-82]. |

Sources: `reverify/semantic.py:42`, `reverify/tests/test_semantic.py:36-83,107-142`

---

# Page: Disassembly, Emulation and Proofs

# Disassembly, Emulation and Proofs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/_version.py](reverify/_version.py)
- [reverify/backends.py](reverify/backends.py)
- [reverify/behavior.py](reverify/behavior.py)
- [reverify/disasm.py](reverify/disasm.py)
- [reverify/emulator.py](reverify/emulator.py)
- [reverify/ledger.py](reverify/ledger.py)
- [reverify/mcp_server.py](reverify/mcp_server.py)
- [reverify/tests/test_arch_guard.py](reverify/tests/test_arch_guard.py)
- [reverify/tests/test_behavior.py](reverify/tests/test_behavior.py)
- [reverify/tests/test_disasm.py](reverify/tests/test_disasm.py)
- [reverify/tests/test_emulator.py](reverify/tests/test_emulator.py)
- [reverify/tests/test_exebench.py](reverify/tests/test_exebench.py)
- [reverify/tests/test_prove.py](reverify/tests/test_prove.py)

</details>



This page covers the low-level machine code analysis, execution tracing, symbolic proof engines, and runtime engine fallback subsystems within `reverify`. These components provide the mathematical and empirical backing required to verify binary claims without hallucination.

Sources: `reverify/disasm.py:1-64`, `reverify/backends.py:1-11`, `reverify/behavior.py:1-21`

---

## Disassembly Engine: Capstone and Pure-Python Fallback

The disassembly layer provides instruction decoding for binary verification. It utilizes a dual-backend architecture controlled by `Disassembler` [reverify/disasm.py:53-54] to ensure zero-dependency core functionality while leveraging high-fidelity engines when installed.

When `capstone` is present (`HAS_CAPSTONE = True`), `Disassembler` instantiates a `capstone.Cs` context mapped to the target architecture (x86, x64, ARM, ARM64) [reverify/disasm.py:65-78]. When absent, it defaults to a pure-Python x86/x64 decoder (`_disassemble_pure_python`) [reverify/disasm.py:100-126]. The pure decoder explicitly avoids guessing on unrecognized opcodes, instead emitting pseudo-mnemonics (`db` or `rex`) so that verification routines receive unknown or inconclusive signals rather than false matches [reverify/disasm.py:15-18, 114-118].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DisassemblyRequest["Disassemble Binary Opcode Stream"]
        PureFallback["Pure-Python Fallback Decoder"]
        CapstoneEngine["Capstone High-Fidelity Engine"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DisassemblerClass["Disassembler (reverify/disasm.py:53)"]
        InitCapstone["Disassembler._init_capstone (reverify/disasm.py:65)"]
        PureDecoder["Disassembler._disassemble_pure_python (reverify/disasm.py:100)"]
        DecodeOne["Disassembler._decode_one (reverify/disasm.py:129)"]
        InstructionObj["Instruction (reverify/disasm.py:31)"]
    end

    DisassemblyRequest --> DisassemblerClass
    DisassemblerClass --> InitCapstone
    InitCapstone -- "Available" --> CapstoneEngine
    InitCapstone -- "Missing/Unavailable" --> PureDecoder
    PureDecoder --> DecodeOne
    DecodeOne --> InstructionObj

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
Sources: `reverify/disasm.py:31-160`, `reverify/backends.py:17-24`

---

## Micro-Architecture CPU Emulation: Unicorn and Pure-Python

To evaluate runtime behavior and register states without full native execution sandbox overhead, `reverify` implements an emulation layer. 

1. **`MicroEmulator`**: A lightweight pure-Python CPU and register state emulator defined in `reverify/emulator.py:10-79`. It maintains 1MB of virtual memory space, stack configuration, and handles a restricted set of instructions (`push`, `pop`, `mov`, `xor`, `add`) for isolated tracing [reverify/emulator.py:13-152].
2. **Unicorn Runner**: When high-fidelity execution is needed, `run_function` in `reverify/behavior.py:114-166` interfaces directly with `unicorn.Uc` to run raw binary code over register-convention arguments (System V AMD64, Microsoft x64, cdecl) [reverify/behavior.py:81-90, 159-165].

```mermaid
graph TD
    subgraph ExecutionSubsystem["Execution & Emulation Subsystem"]
        RunFunctionReq["Execute Binary Function / Trace Code"]
        UnicornCheck{"Has Unicorn Engine?"}
        PureEmulation["MicroEmulator (reverify/emulator.py:10)"]
        UnicornExecution["run_function (reverify/behavior.py:114)"]
    end

    RunFunctionReq --> UnicornCheck
    UnicornCheck -- "No (Pure Fallback)" --> PureEmulation
    UnicornCheck -- "Yes" --> UnicornExecution
    PureEmulation --> StepExec["MicroEmulator.step (reverify/emulator.py:80)"]
    UnicornExecution --> UcInit["unicorn.Uc (reverify/behavior.py:159)"]

    style ExecutionSubsystem fill:none,stroke:#000,stroke-width:2px
```
Sources: `reverify/emulator.py:10-79`, `reverify/behavior.py:114-166`

---

## Architecture Guards and Soundness

A critical correctness invariant in `reverify` is that unsupported architectures must never silently decode or emulate as x86/x64, which would risk generating false `VERIFIED` verdicts on random byte patterns [reverify/tests/test_arch_guard.py:1-7].

When a non-x86 architecture (such as `arm64` or `mips`) is requested under the pure-Python fallback, `Disassembler` raises `UnsupportedArch` [reverify/disasm.py:7-14, 87-92]. Similarly, `MicroEmulator` enforces architecture boundaries [reverify/tests/test_arch_guard.py:95-101]. Verifiers catch these exceptions and degrade the claim verdict to `INCONCLUSIVE` rather than `REFUTED` or `VERIFIED` [reverify/tests/test_arch_guard.py:40-54].

Sources: `reverify/disasm.py:7-14`, `reverify/tests/test_arch_guard.py:1-54`

---

## Behavioral Equivalence and Execution-as-Judge

The `behavioral_equiv` function treats execution as the ultimate judge of semantic correctness [reverify/behavior.py:1-21]. Instead of relying on static heuristics, it executes an original machine code routine alongside a candidate binary function or a restricted arithmetic expression (`eval_expr`) over randomized input test vectors [reverify/behavior.py:49-76, 114-166].

* If outputs match across all tested input vectors, status returns `"equivalent"` [reverify/tests/test_behavior.py:51-54].
* If an output discrepancy occurs, execution halts and returns a concrete counterexample witness input (`"refuted"`) [reverify/tests/test_behavior.py:55-63].

Sources: `reverify/behavior.py:1-166`, `reverify/tests/test_behavior.py:1-154`

---

## Z3-Backed Symbolic Proofs (`prove_equiv`)

For algebraic expressions and deobfuscation targets, `reverify` provides Z3-backed theorem proving via `prove_expr_equiv` [reverify/tests/test_prove.py:1-16]. 

This subsystem maps bit-vector expressions into Z3 constraints to formally prove or disprove equivalence across entire numeric domains (e.g., validating Mixed Boolean-Arithmetic (MBA) identities like `(x ^ y) + 2*(x & y) == x + y` for all 64-bit inputs) [reverify/tests/test_prove.py:22-26]. If expressions are non-equivalent, Z3 extracts a satisfying assignment model acting as a counterexample witness [reverify/tests/test_prove.py:27-33]. Without Z3 installed (`HAS_Z3 = False`), claims evaluate to `INCONCLUSIVE` [reverify/tests/test_prove.py:63-68].

Sources: `reverify/tests/test_prove.py:1-72`, `reverify/backends.py:45-51`

---

## Backend Availability Reporting (`backend_report`)

The runtime environment's available analysis engines are continuously introspected and reported via `backend_report()` in `reverify/backends.py:68-80`. This dictionary output informs agents and users which subsystems are running under native backends (`capstone`, `unicorn`, `lief`, `z3`, `angr`) versus pure-Python fallbacks.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ReportQuery["Check Engine Availability"]
        DependencyResolver["Identify Installed Native Python Packages"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BackendReport["backend_report (reverify/backends.py:68)"]
        CapsCheck["HAS_CAPSTONE (reverify/backends.py:19)"]
        UnicCheck["HAS_UNICORN (reverify/backends.py:27)"]
        LiefCheck["HAS_LIEF (reverify/backends.py:35)"]
        Z3Check["HAS_Z3 (reverify/backends.py:47)"]
        AngrCheck["HAS_ANGR (reverify/backends.py:55)"]
    end

    ReportQuery --> BackendReport
    BackendReport --> CapsCheck
    BackendReport --> UnicCheck
    BackendReport --> LiefCheck
    BackendReport --> Z3Check
    BackendReport --> AngrCheck

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
Sources: `reverify/backends.py:1-80`

---

# Page: Execution-Based Verification and Sandboxing

# Execution-Based Verification and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [benchmarks/corpus/reexec_sample.jsonl](benchmarks/corpus/reexec_sample.jsonl)
- [benchmarks/reexec_dataset.py](benchmarks/reexec_dataset.py)
- [reverify/exebench.py](reverify/exebench.py)
- [reverify/sandbox.py](reverify/sandbox.py)
- [reverify/tests/test_functions_equiv.py](reverify/tests/test_functions_equiv.py)
- [reverify/tests/test_reexec_dataset.py](reverify/tests/test_reexec_dataset.py)
- [reverify/tests/test_sandbox.py](reverify/tests/test_sandbox.py)

</details>



## Purpose and Scope

This page documents the execution-based verification subsystem within `reverify`, covering native-code execution gating, the resource-constrained execution sandbox, the ExeBench re-executability adapter, and differential function equivalence checking (`functions_equiv`). While static analysis and emulation (such as Unicorn and angr) evaluate binary fragments or abstract states, execution-based verification compiles and runs untrusted source candidates or reconstructed implementations against concrete test harnesses to establish empirical equivalence. Because executing arbitrary code presents host safety risks, the subsystem enforces strict gating via environment variables and robust OS-level resource isolation.

Sources: `[reverify/exebench.py:1-35]`, `[reverify/sandbox.py:1-34]`, `[ROADMAP.md:41-46]()`

---

## Native Execution Gating and Environment Control

To prevent accidental execution of untrusted model-generated code, native execution is strictly **off by default**. Every invocation that compiles or executes candidate programs checks an explicit environment gate.

### Core Gating Mechanisms

- **Environment Flag**: Controlled by `NATIVE_EXEC_ENV` (`REVERIFY_ALLOW_NATIVE_EXEC`). If not set to `1`, `true`, `yes`, or `on`, execution paths immediately short-circuit and return `inconclusive` verdicts with a descriptive hint.
- **Compiler Detection**: Functions check for the presence of a valid C compiler (`gcc`, `clang`, or `cc`) on the system `PATH` via `shutil.which`. If absent, the runner yields `inconclusive` rather than throwing a toolchain error.

| Function / Constant | Location | Role |
| :--- | :--- | :--- |
| `native_exec_allowed()` | `[reverify/exebench.py:71-74]()` | Evaluates whether `REVERIFY_ALLOW_NATIVE_EXEC` permits execution. |
| `has_compiler()` | `[reverify/exebench.py:76-79]()` | Validates availability of the specified compiler binary. |
| `NATIVE_EXEC_HINT` | `[reverify/exebench.py:65-68]()` | Standard explanation string returned when execution is blocked. |

```mermaid
graph TD
    A["CallerRequest"] --> B["native_exec_allowed"]
    B -->|"Disabled / Unset"| C["ReturnInconclusive"]
    B -->|"Enabled"| D["has_compiler"]
    D -->|"Compiler Missing"| E["ReturnInconclusive"]
    D -->|"Compiler Present"| F["ProceedToSandbox"]

    subgraph "Natural Language Space: Execution Gate"
        A
        B
        C
        D
        E
        F
    end

    subgraph "Code Entity Space"
        B:::code
        D:::code
        F:::code
    end

    classDef code fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[reverify/exebench.py:64-79]`, `[reverify/tests/test_functions_equiv.py:33-57]()`

---

## Resource Constraints and Sandboxing (`reverify.sandbox`)

When native execution is permitted, all compilation processes and candidate binary executions are wrapped in `run_sandboxed()`. The sandbox applies platform-specific resource limits to protect the host against infinite loops, fork bombs, memory exhaustion, and disk flooding.

### Sandbox Limits and Capabilities

The `SandboxLimits` dataclass configures ceiling thresholds across multiple resource dimensions:

```python
@dataclass
class SandboxLimits:
    wall_seconds: float = 10.0
    cpu_seconds: Optional[int] = 5
    memory_bytes: Optional[int] = 512 * _MB
    file_size_bytes: Optional[int] = 16 * _MB
    max_processes: Optional[int] = 64
    output_bytes: int = 4 * _MB
```

- **POSIX Environments**: Employs `resource.setrlimit` inside a pre-exec hook to enforce `RLIMIT_CPU`, `RLIMIT_AS` (address space / memory cap), `RLIMIT_FSIZE`, `RLIMIT_NPROC` (process count limits against fork bombs), and clears core dumps (`RLIMIT_CORE`). It also calls `os.setsid()` to isolate the process group so timeouts terminate all spawned grandchildren.
- **Windows Environments**: Utilizes a best-effort Win32 Job Object (`_WindowsJob`) via `ctypes` to cap process memory and enforce kill-on-close semantics.
- **General Protection**: All runs feature scrubbed environments (minimal `PATH`, no inherited secret variables), an isolated temporary working directory, and standard input redirected from `/dev/null`. Output streams (`stdout` and `stderr`) are capped at `output_bytes` to prevent flooding.

Sources: `[reverify/sandbox.py:49-140]`, `[reverify/tests/test_sandbox.py:60-98]()`

---

## ExeBench and Re-Executability Verification

The `exebench_verify` function and the companion `benchmarks/reexec_dataset.py` scorecard implement the executable correctness metric derived from benchmarks like ExeBench and LLM4Decompile. Correctness is verified empirically by executing candidate programs against input/output pairs.

### Verification Flow

1. **Record Normalization**: `ExeBenchRecord` standardizes input records containing function metadata and test cases (`test_cases` or `io_pairs`).
2. **Compilation**: `compile_candidate()` writes candidate source code to `candidate.c` within a temporary working directory and invokes the C compiler under strict `_COMPILE_LIMITS`.
3. **Execution**: `run_case()` executes the compiled binary with command-line arguments corresponding to test case inputs, capturing stdout under `_RUN_LIMITS`.
4. **Scoring**: Outputs are parsed as integers and compared against expected results. A single mismatch triggers a definitive refutation containing the failing test case as a witness.

```mermaid
graph TD
    A["ExeBenchRecordInput"] --> B["compile_candidate"]
    B -->|"Compilation Fails"| C["ReturnNone"]
    B -->|"Binary Produced"| D["run_case"]
    D -->|"Sandboxed Execution"| E["ParseStdoutOutput"]
    E -->|"Match Expected"| F["PassTestCase"]
    E -->|"Mismatch / Crash"| G["RefuteWithWitness"]

    subgraph "Natural Language Space: ExeBench Pipeline"
        A
        B
        C
        D
        E
        F
        G
    end

    subgraph "Code Entity Space"
        B:::code
        D:::code
        E:::code
        F:::code
        G:::code
    end

    classDef code fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[reverify/exebench.py:87-145]`, `[benchmarks/reexec_dataset.py:87-138]()`

---

## Differential Function Equivalence (`functions_equiv`)

The `functions_equiv_verify` utility evaluates whether two implementations (a candidate and a reference) compute identical outputs over shared input distributions. This supports both C (via compilation) and pure Python (which requires no external toolchain, enabling broad CI coverage).

### Equivalence Mechanics

- **Input Generation**: Utilizes input generators (`gen_inputs`) to construct representative domain arguments.
- **Execution Comparison**: Executes both reference and candidate implementations against identical inputs inside the sandbox.
- **Witness Collection**: If outputs diverge, a failing case record is generated containing the input arguments alongside both the reference and candidate outputs.

| Language Target | Execution Method | Toolchain Dependency |
| :--- | :--- | :--- |
| `python` | Evaluated via isolated `sys.executable` subprocess | None (always available) |
| `c` | Compiled with `gcc`/`clang`/`cc` then executed | C compiler on `PATH` |

Sources: `[reverify/tests/test_functions_equiv.py:1-125]`, `[reverify/exebench.py:37-358]`

---

# Page: Agent Integration

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/agent.py](reverify/agent.py)
- [reverify/backends.py](reverify/backends.py)
- [reverify/cli.py](reverify/cli.py)
- [reverify/ledger.py](reverify/ledger.py)
- [reverify/mcp_server.py](reverify/mcp_server.py)
- [reverify/tests/test_exebench.py](reverify/tests/test_exebench.py)

</details>



This page covers how Large Language Model (LLM) agents consume `reverify` to safely perform binary reverse engineering without hallucinating structure or mechanics. The integration layer spans command-line entrypoints, standard Model Context Protocol (MCP) servers, closed-loop reconstruction agents, and durable file-backed ledgers that survive context windows and compaction events.

For deep technical details, see the child pages:
- [Command-Line Interface](#3.1) — cli.py main() dispatch and every subcommand (auto, parse, disasm, strings, verify, reconstruct, functions, ledger, rollover, equiv, audit-boundary, gen-hook, emulate...), input loading and exit codes.
- [MCP Server and Tools](#3.2) — mcp_server.py transport, exposed tools (re_verify_claim, re_ledger, re_semantic, re_checkpoint, re_parse, re_backends) and reverify://ledger resources.
- [Ledger and Negative Memory](#3.3) — Content-keyed .reverify/ledger/<sha256>.json store, verified/observed/proved/refuted records, known-false memory, context rendering and hook_config.
- [Reconstruction Agent and Orchestrator](#3.4) — ReconstructionAgent closed loop (propose -> verify -> score -> ground), budget exhaustion, and multi-session Orchestrator hand-offs.

Sources: `reverify/cli.py:1-50()`, `reverify/mcp_server.py:1-45()`, `reverify/agent.py:1-35()`, `reverify/ledger.py:1-32()`

## 3.1 Command-Line Interface

The command-line interface serves as the primary terminal gateway for human operators and script harnesses, built around `reverify/cli.py`. The `main()` function parses global options and dispatches execution to various domain subcommands including `auto` triage, binary parsing (`parse`), disassembly (`disasm`), string extraction (`strings`), claim verification (`verify`), iterative reconstruction (`reconstruct`), semantic queries (`functions`), ledger state management (`ledger`), rollover orchestration (`rollover`), and security audits (`audit-boundary`). 

Input loading transparently handles raw hex streams or files with offset and length slicing [reverify/cli.py:51-64](). Exit codes reflect execution status, allowing wrapping frameworks to detect tool failures and refutations deterministically.

For complete documentation on subcommand parameters, input loading logic, and exit code semantics, see [Command-Line Interface](#3.1).

Title: CLI Natural Language to Code Entity Mapping
```mermaid
graph TD
    CLI["User / Agent Command"] --> Main["reverify/cli.py:main()"]
    Main --> SubAuto["auto_triage()"]
    Main --> SubParse["cmd_parse_pe()"]
    Main --> SubDisasm["cmd_disasm()"]
    Main --> SubVerify["Verifier.verify()"]
    Main --> SubLedger["Ledger methods"]
    SubAuto --> Binary["reverify/binary.py:parse_binary()"]
    SubParse --> PE["reverify/pe_parser.py:PEParser"]
    SubDisasm --> Dis["reverify/disasm.py:Disassembler"]
    SubVerify --> Ver["reverify/verifier.py:Verifier"]
    SubLedger --> Led["reverify/ledger.py:Ledger"]
```
Sources: `reverify/cli.py:1-160()`, `reverify/ledger.py:1-50()`

## 3.2 MCP Server and Tools

The Model Context Protocol (MCP) server implemented in `reverify/mcp_server.py` offers a standard JSON-RPC 2.0 stdio transport [reverify/mcp_server.py:1-17](). It exposes a suite of high-level tools directly to AI coding environments (such as Claude Code, OpenCode, Cursor, and VS Code extensions) without requiring manual command construction.

Exposed tool functions include `re_verify_claim` for checking hypotheses against deterministic backend tools, `re_ledger` for context restoration, `re_semantic` for function boundary and cross-reference queries, `re_checkpoint`, `re_parse`, and `re_backends` [reverify/mcp_server.py:46-153](). Additionally, it publishes `reverify://ledger` URI resources to feed verified evidence directly back into agent contexts.

For detailed wire formats, server transport handling, and available tool parameters, see [MCP Server and Tools](#3.2).

Title: MCP Server Tool to Code Entity Mapping
```mermaid
graph TD
    Host["LLM Host Environment"] --> Transport["reverify/mcp_server.py:JSON-RPC stdio"]
    Transport --> ToolVerify["re_verify_claim"]
    Transport --> ToolLedger["re_ledger"]
    Transport --> ToolSemantic["re_semantic"]
    Transport --> ToolParse["re_parse"]
    Transport --> ToolBackends["re_backends"]
    
    ToolVerify --> VerifierCore["reverify/verifier.py:Verifier"]
    ToolLedger --> LedgerStore["reverify/ledger.py:Ledger"]
    ToolSemantic --> SemanticEngine["reverify/semantic.py:semantic_view"]
    ToolParse --> BinaryParser["reverify/binary.py:parse_binary"]
    ToolBackends --> BackendRep["reverify/backends.py:backend_report"]
```
Sources: `reverify/mcp_server.py:1-153()`, `reverify/ledger.py:1-50()`

## 3.3 Ledger and Negative Memory

To survive context window compaction, summarization, or process restarts, `reverify/ledger.py` implements a durable, content-keyed storage backend [reverify/ledger.py:1-32](). Stored under `.reverify/ledger/<sha256>.json` (overridden via `REVERIFY_LEDGER_DIR`), the ledger records verified, observed, proved, and refuted claims atomically [reverify/ledger.py:20-25]().

By maintaining negative memory (refuted claims and their concrete counterexamples or mismatch details), the ledger prevents agents from re-proposing known-false hypotheses after a context reset [reverify/ledger.py:10-18](). Proof-grade and tested facts are pinned in the bounded context projection, ensuring critical structural anchors are never paged out [reverify/ledger.py:24-29]().

For detailed schema definitions, negative memory filtering rules, and context rendering behavior, see [Ledger and Negative Memory](#3.3).

Sources: `reverify/ledger.py:1-77()`

## 3.4 Reconstruction Agent and Orchestrator

The `ReconstructionAgent` in `reverify/agent.py` automates the closed verification loop: the model proposes structured claims, the verifier grades them, and iterative refinement proceeds until reconstruction goals are met or budget constraints are exhausted [reverify/agent.py:1-34](). 

To prevent model gaming, prompts are structured around keyed fact sheets rather than raw bytes, information-weighted scoring penalizes restatements or trivial echoes, and multi-sample proposals select the strongest verified outputs [reverify/agent.py:11-23](). Multi-session orchestration manages session hand-offs and state persistence across boundaries [reverify/cli.py:30-31]().

For deep architectural details on the proposal-verification loop, scoring mechanics, and orchestrator session management, see [Reconstruction Agent and Orchestrator](#3.4).

Sources: `reverify/agent.py:1-34()`, `reverify/cli.py:30-48()`

---
Sources for this page: `reverify/cli.py:1-160()`, `reverify/agent.py:1-34()`, `reverify/mcp_server.py:1-153()`, `reverify/ledger.py:1-77()`, `reverify/backends.py:1-80()`

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/cli.py](reverify/cli.py)
- [reverify/tests/test_cli_extended.py](reverify/tests/test_cli_extended.py)

</details>



## Purpose and Scope
The Command-Line Interface (CLI) serves as the unified entrypoint for the `reverify` reverse engineering and verification toolkit [reverify/cli.py:1-2](). Implemented in `reverify/cli.py`, it provides command-line argument parsing via `argparse`, delegates execution to specialized backend modules (such as `PEParser`, `Disassembler`, `MicroEmulator`, `Verifier`, and `Orchestrator`), handles binary or hex-encoded input streams, and manages structured output formats (JSON and plain text). This page details the CLI dispatch logic, input loading mechanisms, core helper utilities, subcommand specifications, and exit handling.

Sources: [reverify/cli.py:1-50]()

---

## Command Dispatch and Architecture

The CLI is structured around a central argument parser that registers multiple subcommands. When executed as a script or via the console script entrypoint, `reverify/cli.py` configures path resolution to locate core toolkit modules [reverify/cli.py:12-15]() and falls back between package-level imports and direct script execution [reverify/cli.py:17-48]().

The following diagram bridges natural language concepts of CLI invocation to the underlying code entities responsible for handling them:

```mermaid
graph TD
    User["User CLI Invocation"] --> Main["cli.py main()"]
    Main --> ArgParse["argparse.ArgumentParser"]
    
    ArgParse -->|auto| Triage["auto_triage() [reverify/cli.py:92]"]
    ArgParse -->|parse| ParsePE["cmd_parse_pe() [reverify/cli.py:121]"]
    ArgParse -->|disasm| Disasm["cmd_disasm() [reverify/cli.py:144]"]
    ArgParse -->|scan| Scan["cmd_pattern_scan() [reverify/cli.py:155]"]
    ArgParse -->|verify| VerifierClass["Verifier [reverify/cli.py:26]"]
    ArgParse -->|rollover| OrchestratorClass["Orchestrator [reverify/cli.py:30]"]

    ParsePE --> PEParserEntity["PEParser [reverify/cli.py:18]"]
    Disasm --> DisasmEntity["Disassembler [reverify/cli.py:19]"]
    Scan --> ScanEntity["pattern_scan() [reverify/cli.py:19]"]
    VerifierClass --> VerifierEngine["Verifier [reverify/cli.py:26]"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [reverify/cli.py:1-48](), [reverify/cli.py:92-155]()

---

## Input Loading and Data Preprocessing

Binary assets, raw memory dumps, and protocol streams are ingested using `load_input_bytes()`, which handles both filesystem paths and raw hex-encoded strings [reverify/cli.py:51-64]().

| Input Type | Detection Method | Behavior |
| :--- | :--- | :--- |
| **File Path** | `os.path.exists(input_val)` [reverify/cli.py:53]() | Opens file in binary read mode (`"rb"`), applies optional `offset` via `f.seek()` [reverify/cli.py:54-56](), and reads up to `length` bytes (or full content if length is 0) [reverify/cli.py:57-59](). |
| **Hex String** | Fallback path [reverify/cli.py:60-63]() | Strips whitespace, `0x`, and `0X` prefixes [reverify/cli.py:62](), and converts the cleaned hex representation to raw `bytes` via `bytes.fromhex()` [reverify/cli.py:63](). |

### String Extraction and Auto-Triage
- `extract_strings(data, min_len)`: Scans raw byte streams for ASCII (`[\x20-\x7e]{min_len,}`) and UTF-16LE (`(?:[\x20-\x7e]\x00){min_len,}`) byte patterns, returning sorted lists containing file offsets, types, and decoded strings [reverify/cli.py:66-90]().
- `auto_triage(data, filename)`: Inspects magic headers (`data[:4]`) [reverify/cli.py:94](), invokes `parse_binary()` to classify formats (`PE`, `ELF`, `MachO`) [reverify/cli.py:95-106](), detects ZIP archives [reverify/cli.py:107-108](), analyzes protocol streams using `ProtobufDissector` [reverify/cli.py:111-114](), and extracts preview strings [reverify/cli.py:116-117]().

```mermaid
graph TD
    Input["Input Data (File Path or Hex String)"] --> Load["load_input_bytes() [reverify/cli.py:51]"]
    Load --> CheckPath{"os.path.exists()?"}
    CheckPath -->|Yes| ReadFile["Read File (with offset/length) [reverify/cli.py:54]"]
    CheckPath -->|No| ParseHex["Strip Hex & bytes.fromhex() [reverify/cli.py:62]"]
    
    ReadFile --> Triage["auto_triage() [reverify/cli.py:92]"]
    ParseHex --> Triage
    
    Triage --> FormatCheck{"parse_binary() format"}
    FormatCheck -->|PE/ELF/MachO| BinaryMeta["Extract Sections, Imports, Exports [reverify/cli.py:99]"]
    FormatCheck -->|PK..| ZipMeta["Classify as ZIP Package [reverify/cli.py:107]"]
    FormatCheck -->|Raw| ProtoCheck["ProtobufDissector.dissect() [reverify/cli.py:112]"]
    
    BinaryMeta --> StrExtract["extract_strings() [reverify/cli.py:66]"]
    ZipMeta --> StrExtract
    ProtoCheck --> StrExtract

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [reverify/cli.py:51-118](), [reverify/tests/test_cli_extended.py:27-52]()

---

## Subcommand Reference

The CLI exposes a wide array of subcommands covering binary analysis, semantic verification, agent orchestration, and security auditing.

### Binary Parsing and Inspection
- `auto`: Automatically fingerprints a binary file or memory dump, outputting format metadata, imports, exports, and top strings [reverify/cli.py:92-118]().
- `parse`: Parses PE structures via `PEParser` and prints structured summaries or raw JSON [reverify/cli.py:121-142]().
- `disasm`: Disassembles raw byte blocks at specified base addresses using `Disassembler` with `capstone` or pure fallback backends [reverify/cli.py:144-153]().
- `scan`: Performs pattern and wildcard scanning across byte streams [reverify/cli.py:155-160](), [reverify/tests/test_cli_extended.py:15-26]().

### Verification and Semantic Analysis
- `verify`: Executes the deterministic claim verification engine (`Verifier`) against target binaries using structured claim files.
- `functions`: Evaluates function-level behavioral equivalence using `functions_equiv_verify` [reverify/cli.py:32]().
- `emulate`: Instantiates a `MicroEmulator` instance to execute sandboxed instruction blocks and verify register states.
- `equiv`: Invokes symbolic execution or Z3-backed semantic proof routines for behavioral equivalence.

### Agent, Ledger, and Rollover Subcommands
- `reconstruct`: Drives the `ReconstructionAgent` closed-loop cycle (propose, verify, score, ground) [reverify/cli.py:27]().
- `ledger`: Interacts with the content-keyed `.reverify/ledger/` store to inspect verified, observed, or refuted claims [reverify/cli.py:28]().
- `rollover`: Manages context rollover harnesses, state machines, and driver hand-offs [reverify/cli.py:30]().
- `gen-hook`: Generates Frida instrumentation scripts or hook configurations via `FridaScriptGenerator` [reverify/cli.py:24](), [reverify/cli.py:28]().

### Security and Auditing
- `audit-boundary`: Executes security audits on path traversal and network boundary parameters using `run_full_security_audit()` [reverify/cli.py:25]().

Sources: [reverify/cli.py:18-48](), [reverify/cli.py:92-160](), [reverify/tests/test_cli_extended.py:15-46]()

---

## Exit Codes and Error Handling

The CLI relies on standard Python exception propagation and structured error containment during parsing and analysis:
- **`0`**: Successful execution of subcommand and assertion checks.
- **`1`**: Runtime errors, including `BinaryParseError` [reverify/cli.py:18](), missing files during `load_input_bytes()`, or verification failure thresholds.
- **Argument Errors**: Handled automatically by `argparse` when required arguments or subcommands are omitted, returning exit code `2`.

Sources: [reverify/cli.py:4](), [reverify/cli.py:18]()

---

# Page: MCP Server and Tools

# MCP Server and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/backends.py](reverify/backends.py)
- [reverify/ledger.py](reverify/ledger.py)
- [reverify/mcp_server.py](reverify/mcp_server.py)
- [reverify/tests/test_exebench.py](reverify/tests/test_exebench.py)
- [reverify/tests/test_mcp.py](reverify/tests/test_mcp.py)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) server implementation in `reverify/mcp_server.py` provides a standardized JSON-RPC 2.0 stdio transport layer that enables LLM agents (such as Claude Code, OpenCode, Cursor, and VS Code extensions) to invoke reverify's deterministic verification tools natively `[reverify/mcp_server.py:1-17]()`. 

This page details the server's architecture, transport mechanisms, the complete manifest of exposed tools (`re_verify_claim`, `re_ledger`, `re_semantic`, `re_checkpoint`, `re_parse`, `re_backends`), and how context persistence is achieved via the `reverify://ledger` resource URI schema.

Sources: `[reverify/mcp_server.py:1-45]()`

---

## Stdio Transport and JSON-RPC Protocol

The MCP server operates over standard input and output streams (`stdio`), consuming incoming JSON-RPC 2.0 requests and emitting structured responses. It provides zero-configuration tool discovery by exposing a static `TOOLS_MANIFEST` and a dynamic tool dispatch router.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["LLM Agent Tool Request"] -->|JSON-RPC Stdio| ProtocolLayer["MCP Server Transport"]
    end

    subgraph "Code Entity Space"
        ProtocolLayer -->|Calls| Dispatcher["mcp_server.py:handle_tool_call"]
        Dispatcher -->|Parses/Dispatches| VerifierEngine["verifier.py:Verifier.verify"]
        Dispatcher -->|Queries Engine| BackendReport["backends.py:backend_report"]
        Dispatcher -->|Persists State| DurableLedger["ledger.py:Ledger"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

Sources: `[reverify/mcp_server.py:1-45]`, `[reverify/tests/test_mcp.py:11-28]()`

---

## Exposed MCP Tools Reference

The server exposes a robust suite of tools designed to cover binary triage, parsing, structural inspection, and rigorous verification. Below are the primary tools exposed in the `TOOLS_MANIFEST`:

| Tool Name | Description | Key Parameters | Backend / Source File |
| :--- | :--- | :--- | :--- |
| `re_auto_triage` | Inspects binary format, architecture, sections, and top symbols. | `file_path` | `[reverify/mcp_server.py:48-57]()` |
| `re_parse` | Parses PE, ELF, or Mach-O structures, imports, and exports. | `file_path` | `[reverify/mcp_server.py:70-79]()`, `[reverify/binary.py:]()` |
| `re_backends` | Reports active engine availability (capstone, unicorn, lief, z3, angr). | *None* | `[reverify/backends.py:68-79]()` |
| `re_verify_claim` | Checks deterministic hypotheses against binaries and records results. | `file_path`, `claims`, `record`, `goal` | `[reverify/mcp_server.py:110-138]()`, `[reverify/verifier.py:]()` |
| `re_semantic` | Queries the semantic layer (angr) for function boundaries, call graphs, xrefs. | `file_path`, `query`, `target` | `[reverify/mcp_server.py:149-153]`, `[reverify/semantic.py:]()` |

### Verification Tool Flow

When an agent executes `re_verify_claim`, the payload is dispatched to the core verification engine, which evaluates the binary bytes and automatically records established facts into the durable ledger.

```mermaid
sequenceDiagram
    participant Agent as "LLM Agent"
    participant Server as "mcp_server.py"
    participant Verifier as "verifier.py:Verifier"
    participant Ledger as "ledger.py:Ledger"

    Agent->>Server: JSON-RPC call (re_verify_claim)
    Server->>Verifier: verify(Claim)
    Verifier-->>Server: Verdict (VERIFIED / REFUTED)
    Server->>Ledger: record(report)
    Ledger-->>Server: Atomic JSON write (.reverify/ledger/)
    Server-->>Agent: Structured Evidence & Weight
```

Sources: `[reverify/mcp_server.py:110-138]`, `[reverify/ledger.py:10-31]()`

---

## Resources and Durable Ledger Integration

To survive host context compaction or session resets, every `re_verify_claim` operation writes established facts into a per-binary ledger stored at `.reverify/ledger/<sha256>.json` (overridable via `REVERIFY_LEDGER_DIR`) `[reverify/mcp_server.py:11-17]`, `[reverify/ledger.py:22-24]()`.

The MCP server exposes this persistence layer through resources conforming to the `reverify://ledger` URI schema. After a context window is cleared, the agent reads the resource to reload proven facts without summaries or loss of precision.

```mermaid
graph TD
    subgraph "Context Rollover & Recovery"
        ContextReset["Context Cleared / Compacted"] -->|Reads Resource| ResourceURI["reverify://ledger?file=target.bin"]
        ResourceURI -->|Loads Store| LedgerStore["ledger.py:Ledger.for_file"]
        LedgerStore -->|Injects Bounded State| FreshContext["Fresh Agent Prompt"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```

Sources: `[reverify/mcp_server.py:11-17]`, `[reverify/ledger.py:20-31]()`

---

# Page: Ledger and Negative Memory

# Ledger and Negative Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/backends.py](reverify/backends.py)
- [reverify/ledger.py](reverify/ledger.py)
- [reverify/mcp_server.py](reverify/mcp_server.py)
- [reverify/tests/test_exebench.py](reverify/tests/test_exebench.py)
- [reverify/tests/test_ledger.py](reverify/tests/test_ledger.py)

</details>



## Purpose and Scope

Every agent harness (Claude Code, Codex CLI, OpenCode, Cline, Roo Code, Gemini CLI, and standard compaction APIs) manages long execution contexts by summarizing transcripts and discarding older turns [reverify/ledger.py:1-9](). While acceptable for free-form dialogue, this destroys program verification state, forcing agents to re-derive addresses, byte patterns, and analysis results. 

`reverify` solves this via a durable, content-keyed per-binary ledger (`reverify/ledger.py`) [reverify/ledger.py:10-31](). By recording only deterministic verification outcomes (`VERIFIED`, `REFUTED`, `OBSERVED`, `PROVEN`, `TESTED`, `DERIVED`) and persistently tracking negative memory (refuted hypotheses), the system allows agents to resume execution after context resets or compactions without re-introducing known-false priors [reverify/ledger.py:10-18]().

---

## Content-Keyed Storage Architecture

The ledger store maps binary contents to a structured JSON file keyed by the SHA-256 hash of the binary, decoupling the verification record from volatile filesystem paths [reverify/ledger.py:20-23, reverify/tests/test_ledger.py:99-109]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> BinaryBytes["Binary Content bytes"]
    BinaryBytes --> HashFunc["hashlib.sha256()"]
    HashFunc --> SHA256["SHA-256 Hex Digest"]
    SHA256 --> LedgerFile[".reverify/ledger/<sha256>.json"]
    LedgerFile --> LedgerClass["Ledger.for_bytes()"]
    
    Sources: ["Sources: reverify/ledger.py:22-23, reverify/tests/test_ledger.py:99-109()"]
```

### Storage Location and Atomicity
- **Directory Resolution**: By default, ledgers reside in `.reverify/ledger/` relative to the workspace, overrideable via the `REVERIFY_LEDGER_DIR` environment variable (`ENV_DIR`) [reverify/ledger.py:51-53, reverify/tests/test_ledger.py:144-145]().
- **Atomic Persistence**: Writes use temporary staging files renamed atomically into place, ensuring partial writes never corrupt ledger state [reverify/tests/test_ledger.py:85-87]().
- **Corruption Quarantine**: If a ledger JSON file is malformed, `Ledger.for_bytes()` quarantines the bad file into a `*.corrupt.json` artifact rather than raising a fatal error [reverify/tests/test_ledger.py:133-142]().

Sources: `reverify/ledger.py:20-53`, `reverify/tests/test_ledger.py:57-152()`

---

## Verification States and Evidence Tiers

The ledger categorizes established facts into strength tiers that dictate their prioritization and persistence in bounded context windows [reverify/ledger.py:54-60]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    sub6 --> ClaimObj["Claim / Result Dict"]
    ClaimObj --> TIER_RANK["TIER_RANK Dict Lookup"]
    TIER_RANK --> PROVEN["PROVEN rank=3 (Z3 proof)"]
    TIER_RANK --> TESTED["TESTED rank=2 (ExeBench/Sandbox)"]
    TIER_RANK --> VERIFIED["VERIFIED/DERIVED rank=1 (Deterministic checks / angr)"]
    TIER_RANK --> OBSERVED["OBSERVED rank=0 (Raw readings)"]

    Sources: ["Sources: reverify/ledger.py:54-68()"]
```

### Strength Ranks and Pinned Anchors
- **PROVEN (`PROVEN`, rank 3)**: Proof-grade claims (e.g., `prove_equiv` via Z3) [reverify/ledger.py:55-58, reverify/tests/test_ledger.py:122-128]().
- **TESTED (`TESTED`, rank 2)**: Execution-verified claims (e.g., `exebench` test suite validation) [reverify/tests/test_ledger.py:129-135]().
- **VERIFIED / DERIVED (`VERIFIED` / `DERIVED`, rank 1)**: Static structural checks or static analysis engine results (`angr` boundaries, call graphs, cross-references) [reverify/ledger.py:57]().
- **OBSERVED (`OBSERVED`, rank 0)**: Raw data readings (e.g., `u32_at` inspections) [reverify/ledger.py:56]().
- **Pinned Pointers**: Facts with `PINNED_RANK >= 2` (`PROVEN` and `TESTED`) are permanently pinned in the bounded context view so they are never paged out by newer entries [reverify/ledger.py:24-28, 59]().

Sources: `reverify/ledger.py:54-68`, `reverify/tests/test_ledger.py:120-136()`

---

## Negative Memory and Refutation Tracking

Unlike context summaries that drop failed hypotheses, the ledger explicitly preserves refutations (`REFUTED` verdict records) under `ledger.refuted` [reverify/ledger.py:10-18, reverify/tests/test_ledger.py:91-98]().

### Result Identity and Mismatch Tracking
- **Identity Helpers (`echo_key`)**: Identifies claims by `kind + file offset` (e.g., `bytes_at@0x28`) to prevent duplicate recording and enable state merging [reverify/ledger.py:99-115]().
- **Expected vs Actual Representation**: Records failing values (`expected_repr` and `actual_repr`) so that agents inspecting negative memory immediately understand *why* a hypothesis failed [reverify/ledger.py:117-146]().
- **Known-False Query (`known_false`)**: Exposes structured lists of refuted claims to prompt generators, ensuring agents do not re-propose identical incorrect addresses or parameters [reverify/ledger.py:17, reverify/tests/test_ledger.py:97]().

Sources: `reverify/ledger.py:99-146`, `reverify/tests/test_ledger.py:91-98()`

---

## Context Rendering, Bounded Projection, and Hook Configuration

To prevent state restoration from overwhelming fresh context windows, the ledger provides bounded projections (`Ledger.established(max_facts)`) [reverify/ledger.py:24-28]().

```mermaid
graph TD
    sub7["Natural Language Space"]
    sub7 --> AgentContext["Agent Context Window"]
    AgentContext --> ContextRestoration["Context Rollover / Restoration"]
    ContextRestoration --> LedgerAPI["Ledger.established(max_facts)"]
    LedgerAPI --> BoundedFacts["Pinned & Recent Established Facts"]
    LedgerAPI --> NegativeMemory["Known-False Memory (Refuted Claims)"]

    sub8["Code Entity Space"]
    sub8 --> LedgerStore["Ledger JSON Store"]
    LedgerStore --> LedgerAPI

    Sources: ["Sources: reverify/ledger.py:20-29, reverify/tests/test_ledger.py:125-131()"]
```

- **Lazy Injection**: Only a concise summary index and bounded facts are injected by default, preserving token budgets [reverify/ledger.py:27-28]().
- **Instruction Strings (`LEDGER_INSTRUCTIONS`)**: Injected into system prompts to guide agent harnesses on how to invoke ledger restoration tools (e.g., `re_ledger`) after context clearing [reverify/ledger.py:70-76]().

Sources: `reverify/ledger.py:20-76`, `reverify/tests/test_ledger.py:120-132()`

---

## MCP and CLI Integration

The ledger integrates directly into the Model Context Protocol server (`reverify/mcp_server.py`) and command-line interface (`reverify/cli.py`) [reverify/mcp_server.py:11-16]().

- **Automatic Recording**: Every execution of `re_verify_claim` automatically updates the binary's durable ledger unless explicitly disabled [reverify/mcp_server.py:11-16, 118-120]().
- **Resources**: Exposes `reverify://ledger` URIs for direct MCP resource reading by host environments [reverify/mcp_server.py:14-15]().

Sources: `reverify/mcp_server.py:11-16`, `reverify/ledger.py:70-76()`

---

# Page: Reconstruction Agent and Orchestrator

# Reconstruction Agent and Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json](benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json)
- [reverify/agent.py](reverify/agent.py)
- [reverify/pe_parser.py](reverify/pe_parser.py)
- [reverify/rollover.py](reverify/rollover.py)
- [reverify/tests/test_agent.py](reverify/tests/test_agent.py)
- [reverify/tests/test_backends_binary.py](reverify/tests/test_backends_binary.py)
- [reverify/tests/test_hardening.py](reverify/tests/test_hardening.py)
- [reverify/tests/test_pe_parser.py](reverify/tests/test_pe_parser.py)
- [reverify/tests/test_rollover.py](reverify/tests/test_rollover.py)

</details>



## Purpose and Scope
This page details the autonomous agent integration layers in reverify: the closed verification loop managed by `ReconstructionAgent` (`[reverify/agent.py:1-607]()`), and the multi-session state persistence and hand-off system managed by `Orchestrator` (`[reverify/rollover.py:1-556]()`). These components bridge natural language tasks to deterministic verification primitives without trusting language model self-evaluations or conversational history compaction.

---

## 1. Reconstruction Agent Closed Loop
The `ReconstructionAgent` drives an iterative proposal-verification-scoring cycle. Given a target binary and a plain-language goal, the agent requests structured JSON claims from a language model, evaluates them using the `Verifier`, feeds refutations and observed properties back into the prompt context, and iterates until the reconstruction reaches the minimum information threshold or exhausts its round budget (`[reverify/agent.py:2-34]`).

### Natural Language to Code Entity Mapping: Agent Loop
```mermaid
graph TD
    NL["NaturalLanguageGoal"] --> RA["ReconstructionAgent.run()"]
    RA -->|Calls| Prop["ProposerFunction(prompt)"]
    Prop -->|Returns JSON| PC["parse_claims()"]
    PC -->|Builds| Cl["List[Claim]"]
    Cl -->|Validated by| Ver["Verifier.verify()"]
    Ver -->|Produces| Rep["VerificationReport"]
    Rep -->|Updates| Led["Ledger"]
    Led -->|Renders bounded view| Prompt["build_prompt()"]
    Prompt --> Prop
```
*Sources: `[reverify/agent.py:2-34]`, `[reverify/tests/test_agent.py:33-45]()`*

### Core Loop Implementation
The execution flow of a single round in `ReconstructionAgent` operates as follows:
1. **Prompt Construction**: Gathers binary metadata (`binary_facts`), established facts from the ledger, and remaining budget to construct a prompt within `PROMPT_BUDGET_DEFAULT` limits (`[reverify/agent.py:71-73]()`).
2. **Proposer Execution**: Invokes the injected `proposer` callable (`str -> str`) to obtain candidate JSON claims (`[reverify/agent.py:69-70]()`).
3. **Claim Parsing**: Validates and parses structural claims via `parse_claims` (`[reverify/tests/test_agent.py:10-17]()`).
4. **Deterministic Evaluation**: Passes claims to `Verifier` to generate verdicts (`VERIFIED`, `REFUTED`, `OBSERVED`, `INVALIDATED`) (`[reverify/agent.py:47-48]()`).
5. **Ledger Update**: Incorporates verified claims and observed values into the persistent `Ledger` state (`[reverify/tests/test_agent.py:111-121]()`).

*Sources: `[reverify/agent.py:2-68]`, `[reverify/tests/test_agent.py:33-91]()`*

---

## 2. Anti-Gaming Hardening and Information Scoring
Language models frequently attempt to game verification harnesses by echoing previous tool outputs, restating binary headers, or injecting unverified commentary. `Reverify` hardens the loop against these patterns through strict scoring rules:
- **Zero-Score Echoes & Restatements**: Claims that duplicate existing entries in the fact sheet or echo previous tool outputs receive zero score (`[reverify/agent.py:17-18]()`).
- **Observe-Then-Assert Pattern**: Models are encouraged to use `observe: true` to query unknown values safely without guessing (`[reverify/agent.py:97-98]()`).
- **Information Thresholds**: A reconstruction is only marked as `grounded` if its cumulative information score meets or exceeds `min_information` (`[reverify/tests/test_agent.py:63-68]()`).

*Sources: `[reverify/agent.py:11-30]`, `[reverify/tests/test_agent.py:108-157]()`*

---

## 3. Budget Exhaustion and Round Capping
To prevent infinite agent loops or runaway generation costs, `ReconstructionAgent` enforces strict termination boundaries:
- **Round Caps**: The loop terminates immediately when `max_rounds` is reached, regardless of grounding status (`[reverify/tests/test_agent.py:46-54]()`).
- **Information Exhaustion**: If candidate claims fail to introduce novel verified information over successive rounds, the session terminates or triggers a rollover.

*Sources: `[reverify/agent.py:8-9]`, `[reverify/tests/test_agent.py:46-61]()`*

---

## 4. Multi-Session Orchestrator and Rollover Controller
Long-running reverse engineering tasks easily exceed native context windows. Rather than relying on model-written summaries (which carry forward model hallucinations), the `Orchestrator` (`[reverify/rollover.py:1-67]()`) divides tasks into sequential **sessions** separated by file-backed, fail-closed rollovers.

### Natural Language to Code Entity Mapping: Orchestrator & Rollover
```mermaid
graph TD
    Task["ReverseEngineeringTask"] --> Orch["Orchestrator.run()"]
    Orch --> Sess["SessionLoop"]
    Sess -->|Monitors budget/drift| RollCond{RolloverTriggered?}
    RollCond -->|Yes| SaveCP["Checkpoint.to_dict()"]
    SaveCP --> Fresh["FreshContextSession"]
    Fresh --> LoadLedger["Ledger.load_established()"]
    LoadLedger --> BuildPrompt["Construct Verified Opening"]
    BuildPrompt --> Sess
    RollCond -->|No| DriverStep["Driver.send_turn()"]
    DriverStep --> Sess
```
*Sources: `[reverify/rollover.py:11-28]`, `[reverify/tests/test_rollover.py:52-92]()`*

### Rollover Trigger Conditions
An Orchestrator session triggers a rollover under three specific conditions:
1. **Model Signal**: The model explicitly requests a rollover via `{"rollover": true, "reason": "..."}` (`[reverify/rollover.py:56-59]()`).
2. **Token Budget**: Session token count exceeds `session_tokens` (`[reverify/rollover.py:93-102]()`).
3. **Drift Detection**: Successive turns exhibit claim repetition or stalling behavior exceeding `drift_window` and `drift_ratio` (`[reverify/tests/test_rollover.py:103-110]()`).

*Sources: `[reverify/rollover.py:16-17]`, `[reverify/tests/test_rollover.py:93-117]()`*

---

## 5. Verified Hand-offs and Negative Memory
When a rollover occurs, context state is transferred across sessions via the `Checkpoint` class (`[reverify/rollover.py:71-135]()`). 

### Hand-off Data Separation Policy
To prevent unverified model assumptions from polluting subsequent sessions, state is strictly segregated:
- **Verified Facts**: `ESTABLISHED` facts and `KNOWN FALSE` negative memory are derived **exclusively from the deterministic Ledger**, never from model conversational text (`[reverify/rollover.py:18-20]()`).
- **Unverified Model Notes**: The model's todo lists, decisions, and working notes (`Checkpoint.decisions`, `Checkpoint.notes`) are explicitly labelled as `(unverified)` in the opening prompt of the successor session (`[reverify/rollover.py:121-135]()`).

```json
{
  "goal": "Establish checkable facts about this DLL",
  "sessions": 2,
  "established": [
    "observed u32_at@0x3c = 0xf8",
    "instructions @ 0x11d0: mode=contains = mov push sub mov mov"
  ],
  "known_false": [
    "pattern_present @ 0x1000: pattern not at claimed offset"
  ]
}
```
*Sources: `[reverify/rollover.py:18-24]`, `[benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json:20-40]()`*

---

# Page: Context Rollover Subsystem

# Context Rollover Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json](benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json)
- [reverify/plugins/opencode/reverify-rollover.js](reverify/plugins/opencode/reverify-rollover.js)
- [reverify/rollover.py](reverify/rollover.py)
- [reverify/rollover_harness.py](reverify/rollover_harness.py)
- [reverify/tests/test_rollover.py](reverify/tests/test_rollover.py)
- [reverify/tests/test_rollover_harness.py](reverify/tests/test_rollover_harness.py)

</details>



## Overview and Purpose

Long-running binary analysis and reverse engineering tasks frequently exceed the token capacity of LLM context windows. Standard agent harnesses handle this limitation by triggering native compaction—allowing the model to summarize its own transcript and continue. Because the summary is generated by the model itself, any hallucinations or incorrect assumptions accumulated in the conversation history are carried forward and treated as persistent state. 

The Context Rollover Subsystem replaces native compaction with fail-closed, file-backed hand-offs across multiple agent harnesses. Under this model, state lives explicitly in files (`rollover-handoff.md` and the verified ledger), while conversation transcripts are treated as ephemeral caches. A single core state machine governs rollover triggers, guard checks, hand-off validations, and successor initialization across Claude Code, Codex CLI, Gemini CLI, and OpenCode.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentConversationTranscript"] --> B["TokenThresholdEvaluation"]
        B --> C["HalleluiahGuardBlock"]
        C --> D["ModelWritesHandoffFile"]
    end

    subgraph "CodeEntitySpace"
        E["rollover_harness.py:run_hook"] --> F["rollover_harness.py:run_guard"]
        F --> G["rollover_harness.py:ClaudeHarness"]
        F --> H["rollover_harness.py:CodexHarness"]
        F --> I["rollover_harness.py:GeminiHarness"]
        F --> J["reverify-rollover.js:ReverifyRollover"]
    end

    A -.-> E
    B -.-> F
```
*Sources: `reverify/rollover_harness.py:1-33` [reverify/rollover_harness.py:1-33](), `reverify/plugins/opencode/reverify-rollover.js:1-11` [reverify/plugins/opencode/reverify-rollover.js:1-11]()*

---

## 4.1. Rollover Harness State Machine

For deep technical details, implementation specifics of hook event processing, threshold calculations, and CLI subcommands, see [Rollover Harness State Machine](#4.1).

The core orchestration logic resides in `rollover_harness.py`. The state machine operates via `run_hook` and `run_guard` entry points, evaluating token consumption against configurable limits (`threshold_tokens()`, `DEFAULT_THRESHOLD`) [reverify/rollover_harness.py:52-114](). When a threshold is reached or a rollover is explicitly requested, the guard blocks the session's stop event once and instructs the model to generate a structured hand-off file (`HANDOFF_NAME`) containing fixed sections and unverified notes.

On the subsequent stop event, the guard validates that the hand-off file has been properly rewritten and verified against disk constraints. Only upon successful validation does it generate a cryptographic receipt containing the transcript's SHA-256 hash and the user's verbatim anchor messages. The subsystem also exposes administrative CLI subcommands (`install`, `uninstall`, `doctor`, and `status`) to manage hook configurations idempotently.

```mermaid
graph TD
    Start["SessionActive"] --> CheckToken["run_guard: Token Count >= Threshold"]
    CheckToken -->|Yes| Block["Block Stop / Request Handoff"]
    Block --> Write["Model Writes rollover-handoff.md"]
    Write --> Validate["Fail-Closed Validation of Handoff"]
    Validate -->|Valid| Receipt["Generate Receipt & Spawn Successor"]
    Validate -->|Invalid| Rearm["Re-arm Guard Further Up"]
```
*Sources: `reverify/rollover_harness.py:1-33` [reverify/rollover_harness.py:1-33](), `reverify/tests/test_rollover_harness.py:128-146` [reverify/tests/test_rollover_harness.py:128-146]()*

---

## 4.2. Harness Adapters and Plugins

For deep technical details, token measurement algorithms, SDK prompt behaviors, and compatibility shims, see [Harness Adapters and Plugins](#4.2).

Because different agent CLIs and runtimes store transcripts in distinct formats and expose disparate hook mechanisms, `rollover_harness.py` abstracts execution differences into harness adapters: `ClaudeHarness`, `CodexHarness`, `GeminiHarness`, and `OpenCodeHarness`. Each adapter is responsible for:
- Measuring live token usage from its respective transcript structure (e.g., session JSONLs, rollout logs, or SQLite stores).
- Extracting the user's verbatim first and latest message anchors.
- Wiring host-specific hooks (such as `hooks.json` configuration transformations, `AfterAgent` deny actions, or SDK event subscriptions).

For OpenCode, the subsystem utilizes `reverify-rollover.js` (`ReverifyRollover`), a native plugin executing on `session.idle` events to communicate with the Python guard via stdin/stdout pipe communication and manage session transitions through the OpenCode SDK.

```mermaid
graph TD
    subgraph "HarnessAdapters"
        CA["ClaudeHarness"]
        CO["CodexHarness"]
        GE["GeminiHarness"]
        OP["OpenCodeHarness"]
    end

    subgraph "RuntimeInteractions"
        JS["reverify-rollover.js"] -->|Stdin/Stdout Pipe| PY["rollover_harness.py"]
        CO -->|Transforms| TOML["config.toml & hooks.json"]
        OP -->|SDK Client| SDK["OpenCode TUI/Session API"]
    end

    OP -.-> JS
```
*Sources: `reverify/rollover_harness.py:26-30` [reverify/rollover_harness.py:26-30](), `reverify/plugins/opencode/reverify-rollover.js:14-31` [reverify/plugins/opencode/reverify-rollover.js:14-31]()*, `reverify/tests/test_rollover_harness.py:148-153` [reverify/tests/test_rollover_harness.py:148-153]()

---

# Page: Rollover Harness State Machine

# Rollover Harness State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json](benchmarks/results/orchestrate-claude-msimg32-2026-09-04.json)
- [reverify/plugins/opencode/reverify-rollover.js](reverify/plugins/opencode/reverify-rollover.js)
- [reverify/rollover.py](reverify/rollover.py)
- [reverify/rollover_harness.py](reverify/rollover_harness.py)
- [reverify/tests/test_rollover.py](reverify/tests/test_rollover.py)
- [reverify/tests/test_rollover_harness.py](reverify/tests/test_rollover_harness.py)

</details>



## Purpose and Scope

Native LLM agent runtimes rely on in-context summarization when context windows approach capacity, allowing model hallucinations to propagate across compaction boundaries as established state. The context rollover subsystem replaces native compaction with fail-closed, file-backed hand-offs across disparate agent harnesses (Claude Code, Codex CLI, Gemini CLI, and OpenCode). 

This page details the implementation of `reverify/rollover_harness.py`, covering the core state machine, token thresholds, `run_hook` and guard mechanics, hand-off file validation, cryptographic receipts, successor session initialization, the Launcher process lifecycle, and the management subcommands (`install`, `uninstall`, `doctor`, `status`) [reverify/rollover_harness.py:1-33]().

Sources:
- `reverify/rollover_harness.py:1-33`

---

## State Machine and Data Flow Architecture

The rollover harness operates a deterministic state machine where conversation history functions as a discardable cache, and durable facts reside strictly in files (`rollover-handoff.md` and content-keyed receipts) [reverify/rollover_harness.py:11-25](). 

The following diagram bridges natural language conceptual steps to the concrete code entities within `reverify/rollover_harness.py`:

```mermaid
graph TD
    subgraph NaturalSpace ["Natural Language Space"]
        A["Agent Turn Finishes"] --> B["Measure Context Tokens"]
        B --> C["Threshold Reached?"]
        C -->|Yes| D["Block Stop & Request Hand-Off"]
        D -->|Model Writes File| E["Validate Hand-Off Structure"]
        E -->|Valid| F["Issue Cryptographic Receipt"]
        F --> G["Launch Successor Session"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        H["run_hook() / run_guard()"] --> I["threshold_tokens() / parse_tokens()"]
        I --> J["_guard_stop()"]
        J --> K["validate_handoff()"]
        K --> L["write_receipt()"]
        L --> M["Launcher.run()"]
    end

    A -.-> H
    B -.-> I
    C -.-> J
    D -.-> J
    E -.-> K
    F -.-> L
    G -.-> M
```

Sources:
- `reverify/rollover_harness.py:11-25`
- `reverify/rollover_harness.py:111-130`

---

## Guard Logic, Thresholds, and Hook Execution

The guard evaluates token consumption and session limits at every agent turn hook (`run_hook`) [reverify/rollover_harness.py:11-20](). Token limits are configurable via environment variables or defaults.

### Key Threshold Functions

- `parse_tokens(value, default)`: Parses token notation strings such as `200k`, `0.2m`, or numeric integers, falling back to `default` on invalid input [reverify/rollover_harness.py:94-109]().
- `threshold_tokens()`: Retrieves the activation threshold from `REVERIFY_ROLLOVER_TOKENS`, defaulting to `200,000` tokens [reverify/rollover_harness.py:52]().
- `step_tokens()`: Retrieves increment steps from `REVERIFY_ROLLOVER_STEP`, defaulting to `100,000` tokens [reverify/rollover_harness.py:53]().

```mermaid
graph TD
    N1["run_hook(harness, event, payload)"] --> N2["Read Transcript / Payload Tokens"]
    N2 --> N3["threshold_tokens()"]
    N3 --> N4{"Tokens >= Threshold?"}
    N4 -->|No| N5["Allow Stop (Exit 0)"]
    N4 -->|Yes| N6{"Hand-Off Verified?"}
    N6 -->|No| N7["Block Stop & Prompt Model for Hand-Off"]
    N6 -->|Yes| N8["Write Receipt & Trigger Successor"]
```

Sources:
- `reverify/rollover_harness.py:52-53`
- `reverify/rollover_harness.py:94-118`

---

## Hand-Off Validation and Receipts

When the token threshold is breached, the guard blocks the stop signal once and instructs the model to write `rollover-handoff.md` [reverify/rollover_harness.py:13-17](). On the subsequent turn, validation confirms structural integrity.

### Validation Rules

1. **File Existence & Size**: The hand-off file must exist under `.reverify/rollover-handoff.md` and remain under `HANDOFF_MAX_BYTES` (24 KB) [reverify/rollover_harness.py:55-56]().
2. **Required Sections**: Must contain Markdown headings for task/goal, decisions, and next steps [reverify/tests/test_rollover_harness.py:29-38]().
3. **Receipt Generation**: Upon successful validation, a JSON receipt is recorded containing the transcript SHA-256 hash, user anchors (`first_user_message`, `last_user_message`), and harness metadata [reverify/rollover_harness.py:17-20](). Receipts adhere to `RECEIPT_SCHEMA = 1` [reverify/rollover_harness.py:51]().

Sources:
- `reverify/rollover_harness.py:51-58`
- `reverify/tests/test_rollover_harness.py:29-38`

---

## Launcher Process Lifecycle and Successors

The Launcher (`reverify rollover run --harness <name> -- <args>`) manages the agent subprocess lifecycle, passing environment variables that instruct the harness adapter to inject the verified hand-off into the initial context window of the successor session [reverify/rollover_harness.py:21-24]().

```mermaid
sequenceDiagram
    autonumber
    participant L as Launcher Process
    participant H as Harness CLI Subprocess
    participant S as State Store (.reverify/)
    
    L->>H: Spawn agent process with environment flags
    Note over H: Agent executes until token threshold
    H->>L: Stop hook triggered (Token limit reached)
    L->>H: Block stop, request hand-off file
    H->>S: Write rollover-handoff.md
    Note over L: Next stop hook fires
    L->>S: Validate hand-off & write receipt
    L->>H: Terminate current session & spawn successor
    L->>H: Inject rollover-handoff.md + verbatim anchors
```

Sources:
- `reverify/rollover_harness.py:21-24`

---

## Subcommands: Install, Uninstall, Doctor, and Status

The harness module provides management subcommands to configure and inspect harness integration points without modifying core agent binaries manually [reverify/rollover_harness.py:8-10]().

| Subcommand | Action Performed | Scope / Target |
| :--- | :--- | :--- |
| `install` | Configures harness hooks and feature flags | `~/.claude/settings.json`, Codex `config.toml`, OpenCode `plugins/` |
| `uninstall` | Reverts configuration changes cleanly | Idempotent removal of registered hooks and plugin files |
| `doctor` | Inspects environment, hook wiring, and path permissions | Verifies Python path, hook executables, and state directories |
| `status` | Reports active sessions, token counts, and receipt logs | Reads state directory and active `.reverify` ledgers |

Sources:
- `reverify/rollover_harness.py:26-33`
- `reverify/tests/test_rollover_harness.py:148-153`

---

# Page: Harness Adapters and Plugins

# Harness Adapters and Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/claude_rollover.py](reverify/claude_rollover.py)
- [reverify/plugins/opencode/reverify-rollover.js](reverify/plugins/opencode/reverify-rollover.js)
- [reverify/rollover_harness.py](reverify/rollover_harness.py)
- [reverify/tests/test_claude_rollover.py](reverify/tests/test_claude_rollover.py)
- [reverify/tests/test_rollover_harness.py](reverify/tests/test_rollover_harness.py)

</details>



## Purpose and Scope

This page documents the harness adapter architecture within `reverify`'s context rollover subsystem. Rather than relying on native context compaction—which risks propagating historical agent hallucinations and accumulated errors forward—`reverify` implements a fail-closed, file-backed hand-off mechanism (`[reverify/rollover_harness.py:2-25]()`). 

Four distinct agent harnesses (`claude`, `codex`, `gemini`, and `opencode`) are unified through a single state machine while utilizing per-harness adapters (`[reverify/rollover_harness.py:8-29]()`). These adapters handle three harness-specific variations: how hooks are wired, where transcripts are stored, and how fresh sessions are initialized.

Sources: `[reverify/rollover_harness.py:1-33]()`

---

## 1. Harness Adapter Architecture & Common Interface

The core state machine in `reverify/rollover_harness.py` delegates harness-specific operational details to adapter classes. Across all supported harnesses (`claude`, `codex`, `gemini`, `opencode`), the contract remains uniform: guard evaluation at conversation thresholds, fail-closed receipt issuance based on a verified hand-off file, and clean initialization of successor sessions (`[reverify/rollover_harness.py:11-25]`, `[reverify/rollover_harness.py:60-60]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        CH["ClaudeHarness"]
        CoH["CodexHarness"]
        GH["GeminiHarness"]
        OH["OpenCodeHarness"]
        RH["run_hook()"]
        SM["rollover_harness.py"]
    end
    
    subnl["Natural Language Space"]
        Agent["Agent Session"] -->|Triggers Stop/Idle| RH
        RH -->|Dispatches to| CH
        RH -->|Dispatches to| CoH
        RH -->|Dispatches to| GH
        RH -->|Dispatches to| OH
        CH --> SM
        CoH --> SM
        GH --> SM
        OH --> SM
```
Sources: `[reverify/rollover_harness.py:1-62]()`

---

## 2. Individual Harness Adapters

### ClaudeHarness
* **Hook Wiring:** Integrates with Claude Code's lifecycle hooks (`Stop` and `SessionStart`) via configuration settings (`[reverify/rollover_harness.py:26-27]()`).
* **Token Measurement:** Inspects the tail of transcript JSONL logs to compute cumulative context size from the last primary assistant usage record (`[reverify/tests/test_claude_rollover.py:107-118]()`).
* **Anchor Extraction:** Extracts verbatim user instructions while filtering out tool execution results, metadata flags, and system slash-commands (`[reverify/tests/test_claude_rollover.py:120-135]()`).

### CodexHarness
* **Hook Wiring:** Relies on `hooks.json` configurations and toggles `[features] hooks = true` alongside setting `model_auto_compact_token_limit` to `CODEX_NO_COMPACT_LIMIT` to disable native compaction (`[reverify/tests/test_rollover_harness.py:148-153]()`, `[reverify/rollover_harness.py:61-61]()`).
* **Token Measurement:** Parses Codex rollout JSONL structure (`event_msg` items carrying `token_count` metadata) to track accurate context token usage (`[reverify/tests/test_rollover_harness.py:50-54]`, `[reverify/tests/test_rollover_harness.py:116-118]()`).
* **Anchor Extraction:** Extracts the first and latest user messages from `response_item` message payloads (`[reverify/tests/test_rollover_harness.py:45-48]`, `[reverify/tests/test_rollover_harness.py:119-122]()`).

### GeminiHarness
* **Hook Wiring:** Utilizes `AfterAgent` deny actions alongside `clearContext` triggers, injecting state via `BeforeAgent` (`[reverify/rollover_harness.py:27-28]()`).
* **Token Measurement:** Analyzes chat JSONL logs tracking input, output, cached tokens, and internal thought tokens (`[reverify/tests/test_rollover_harness.py:62-64]()`).

### OpenCodeHarness
* **Hook Wiring:** Coordinates through the OpenCode SDK plugin model on `session.idle` events (`[reverify/rollover_harness.py:28-29]()`, `[reverify/plugins/opencode/reverify-rollover.js:5-10]()`).
* **State Tracking:** Utilizes a local SQLite store to maintain rollover status across sessions (`[reverify/rollover_harness.py:28-29]()`).

Sources: `[reverify/rollover_harness.py:26-30]`, `[reverify/tests/test_claude_rollover.py:100-135]`, `[reverify/tests/test_rollover_harness.py:41-65]()`

---

## 3. The OpenCode JavaScript Plugin

The OpenCode integration is driven by a JavaScript plugin (`reverify-rollover.js`) installed into `~/.config/opencode/plugins/` (`[reverify/plugins/opencode/reverify-rollover.js:1-4]()`). 

```mermaid
graph TD
    subcode["Code Entity Space"]
        JS["ReverifyRollover plugin"] -->|session.idle event| CG["callGuard()"]
        CG -->|Bun.spawn command| Py["rollover_harness.py"]
        Py -->|JSON response action| JS
        JS -->|action: prompt| Prompt["client.session.prompt()"]
        JS -->|action: rollover| Rollover["rollover() execution"]
    end
```

### Implementation Details
* **Event Hooking:** Listens to `session.idle` events, ensuring subagent (child) sessions are skipped while verifying session ownership (`[reverify/plugins/opencode/reverify-rollover.js:10-10]`, `[reverify/plugins/opencode/reverify-rollover.js:105-112]()`).
* **Python Guard Bridge:** Invokes the Python rollover harness via `Bun.spawn`, passing token counts and message arrays over stdin and parsing the JSON response from stdout (`[reverify/plugins/opencode/reverify-rollover.js:14-31]()`).
* **Action Handlers:**
  * `prompt`: Instructs the model within the current session to generate the hand-off file (`[reverify/plugins/opencode/reverify-rollover.js:129-133]()`).
  * `rollover`: Triggers a new session creation via the TUI execution command or SDK client fallback, feeding the original context anchors into the successor session (`[reverify/plugins/opencode/reverify-rollover.js:70-90]`, `[reverify/plugins/opencode/reverify-rollover.js:135-137]()`).

Sources: `[reverify/plugins/opencode/reverify-rollover.js:1-150]()`

---

## 4. Compatibility Shim (`claude_rollover.py`)

To preserve backward compatibility with existing installations that reference older hook entrypoints, `reverify/claude_rollover.py` serves as a routing shim (`[reverify/claude_rollover.py:1-6]()`).

* **Route Forwarding:** Intercepts invocations for `stop` and `session-start` and forwards them directly to the underlying Claude adapter implementation in `:mod:`reverify.rollover_harness`` (`[reverify/claude_rollover.py:3-6]()`).
* **Name Re-export:** Re-exports internal helper functions (`_write_json`, `_read_json`, `_safe_name`, `_flag_value`) and exposes `main()` to maintain compatibility with test suites and external hooks (`[reverify/claude_rollover.py:16-28]()`).

Sources: `[reverify/claude_rollover.py:1-28]()`

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARK.md](BENCHMARK.md)
- [benchmarks/Dockerfile](benchmarks/Dockerfile)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/hallucination_probes.py](benchmarks/hallucination_probes.py)
- [benchmarks/model_loop.py](benchmarks/model_loop.py)
- [benchmarks/results/matrix-windows-x86_64-2026-09-04.json](benchmarks/results/matrix-windows-x86_64-2026-09-04.json)
- [benchmarks/verifier_matrix.py](benchmarks/verifier_matrix.py)
- [reverify/tests/test_probes.py](reverify/tests/test_probes.py)

</details>



## Purpose and Scope

The `reverify` benchmarking and evaluation suite measures the safety, soundness, and hallucination-catching capabilities of the deterministic verification engine. Because language models frequently hallucinate low-level binary properties (such as textbook prologues, imports, sections, or structure offsets), the benchmark suite runs both blind prior probes and balanced true/false claim matrices against real system binaries and compiled test corpora. 

The primary security invariant enforced across all benchmarks and CI platforms is that **false VERIFIED claims must equal zero** [BENCHMARK.md:28-28](). This page provides a high-level overview of the evaluation architecture, test corpora, and recorded metrics. For comprehensive technical details, see the child pages:
- [Hallucination Probes and Prologue Prior](#5.1)
- [Corpus Construction and Reconstruction Datasets](#5.2)
- [Recorded Benchmark Results](#5.3)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP["LLM Hallucination Priors\n(e.g. push rbp; mov rbp, rsp)"]
        GC["Ground Truth Claims\n(Known True / Known False)"]
    end

    subgraph "Code Entity Space"
        HP["benchmarks/hallucination_probes.py"]
        VM["benchmarks/verifier_matrix.py"]
        ML["benchmarks/model_loop.py"]
        V["reverify.verifier.Verifier"]
        RA["reverify.agent.ReconstructionAgent"]
    end

    NLP -->|Probed Blind| HP
    GC -->|Evaluated| VM
    HP -->|Delegates to| V
    VM -->|Delegates to| V
    RA -->|Closed Loop| ML
    ML -->|Verifies via| V

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [BENCHMARK.md:1-122](), [benchmarks/hallucination_probes.py:1-50](), [benchmarks/verifier_matrix.py:1-48](), [benchmarks/model_loop.py:1-40]()*

---

## Hallucination Probes and Prologue Prior

To test whether the verification engine safely rejects LLM hallucinations without flagging incorrect claims, the benchmark harness implements blind prior injection and structured probe factories [benchmarks/hallucination_probes.py:1-86](). Probes like `probe_prologue`, `probe_md5_const`, `probe_import_gets`, `probe_section_rodata`, and `probe_elf_shoff` apply textbook assumptions blindly to binaries and pass them to the verification engine [benchmarks/hallucination_probes.py:88-170](). 

Each probe includes an independent guard function that re-checks VERIFIED verdicts against raw binary bytes or parsed structures, ensuring zero false accepts [benchmarks/hallucination_probes.py:83-86](). For balanced classifier evaluation, `verifier_matrix.py` constructs explicit pairs of known-true and known-false claims across every supported claim kind [benchmarks/verifier_matrix.py:1-25]().

For deep technical details on probe factories, guard inversion checks, corpus sampling strategies, false-VERIFIED metrics, and confusion matrices, see [Hallucination Probes and Prologue Prior](#5.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Textbook Prologue Claim"]
        P2["MD5 Constant Claim"]
        P3["Deprecated Import Claim"]
    end

    subgraph "Code Entity Space"
        HP_PROBE["hallucination_probes.py:probe_prologue()"]
        HP_GUARD["hallucination_probes.py:guard()"]
        VM_MAT["verifier_matrix.py:claims_for()"]
        V_CORE["reverify.verifier.Verifier.verify()"]
    end

    P1 --> HP_PROBE
    P2 --> HP_PROBE
    P3 --> HP_PROBE
    HP_PROBE --> V_CORE
    V_CORE --> HP_GUARD
    VM_MAT --> V_CORE

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [benchmarks/hallucination_probes.py:88-170](), [benchmarks/verifier_matrix.py:57-130](), [reverify/tests/test_probes.py:69-79]()*

---

## Corpus Construction and Reconstruction Datasets

To ensure evaluations are not limited to pre-compiled system binaries, the project maintains automated build mechanisms and dataset generators under `benchmarks/corpus/` [BENCHMARK.md:72-79](). These routines compile small C reference libraries across multiple toolchains (`gcc`, `clang`, `MSVC`) with varying optimization levels (`-O0`, `-O2`) to verify behavior under both frame-pointer-preserving and frame-pointer-omitted conditions [BENCHMARK.md:81-89]().

Additionally, datasets such as `reconstructions.jsonl` and `reexec_sample.jsonl` store serialized interaction histories and execution traces used by evaluation harnesses and regression suites [BENCHMARK.md:38-44]().

For details on the compiler matrix, build manifests, dataset schemas, and their corresponding runners and tests, see [Corpus Construction and Reconstruction Datasets](#5.2).

*Sources: [BENCHMARK.md:72-94](), [benchmarks/README.md:1-37]()*

---

## Recorded Benchmark Results

Benchmark records are captured as structured JSON artifacts under `benchmarks/results/` and committed to the repository [BENCHMARK.md:13-16](). These files record environment metadata (Python version, platform, LIEF/Capstone/Unicorn/Z3 engine versions), SHA-256 hashes of every tested binary, per-kind confusion matrices, and Wilson 95% upper bounds for the false-VERIFIED rate [BENCHMARK.md:11-16](), [benchmarks/results/matrix-windows-x86_64-2026-09-04.json:1-42]().

Continuous integration workflows automatically run these benchmark suites across Linux, Windows, and macOS runners on every push, treating any non-zero false-VERIFIED count as a fatal build failure [BENCHMARK.md:13-16]().

For layout definitions, artifact interpretations across CI platforms, and historical reference records, see [Recorded Benchmark Results](#5.3).

*Sources: [BENCHMARK.md:32-71](), [benchmarks/results/matrix-windows-x86_64-2026-09-04.json:1-42]()*

---

# Page: Hallucination Probes and Prologue Prior

# Hallucination Probes and Prologue Prior

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARK.md](BENCHMARK.md)
- [benchmarks/Dockerfile](benchmarks/Dockerfile)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/hallucination_probes.py](benchmarks/hallucination_probes.py)
- [benchmarks/model_loop.py](benchmarks/model_loop.py)
- [benchmarks/prologue_prior.py](benchmarks/prologue_prior.py)
- [benchmarks/results/matrix-windows-x86_64-2026-09-04.json](benchmarks/results/matrix-windows-x86_64-2026-09-04.json)
- [benchmarks/verifier_matrix.py](benchmarks/verifier_matrix.py)
- [reverify/tests/test_probes.py](reverify/tests/test_probes.py)

</details>



### Purpose and Scope
This page details the hallucination and safety evaluation subsystems of `reverify` located in the `benchmarks/` directory. It explains how deterministic corpus sampling [benchmarks/prologue_prior.py:77-92](), multi-prior hallucination probes [benchmarks/hallucination_probes.py:88-170](), guard inversion checks [benchmarks/hallucination_probes.py:94-101](), the False-VERIFIED metric [BENCHMARK.md:28](), the `prologue_prior` runner [benchmarks/prologue_prior.py:106-166](), and the verifier confusion matrix [benchmarks/verifier_matrix.py:132-141]() operate to guarantee verifier soundness.

Sources: `BENCHMARK.md:1-31`, `benchmarks/prologue_prior.py:1-32`, `benchmarks/hallucination_probes.py:1-37`

---

## 1. Deterministic Corpus Sampling and Discovery

The evaluation harnesses avoid random number generator (RNG) variance by implementing deterministic file discovery and sorting strategies. System binaries are harvested from standard platform locations [benchmarks/prologue_prior.py:55-62]() and filtered by binary magic headers (`MZ`, `ELF`, Mach-O) [benchmarks/prologue_prior.py:51-75]().

The `sample()` function divides the sorted list of binary paths by a fixed stride `len(paths) / n` to pick exactly `n` samples without replacement [benchmarks/prologue_prior.py:77-83]():

```python
def sample(paths, n):
    paths = sorted(paths)
    if len(paths) <= n:
        return paths
    step = len(paths) / n
    return [paths[int(i * step)] for i in range(n)]
```
*Cited from [benchmarks/prologue_prior.py:77-83]()*

Sources: `benchmarks/prologue_prior.py:34-92`, `benchmarks/hallucination_probes.py:52-78`

---

## 2. Multi-Prior Hallucination Probes and Guard Inversion

Language models frequently hallucinate specific structural, architectural, or historical patterns when analyzing compiled binaries. `benchmarks/hallucination_probes.py` defines probe factories that inject these model priors blind—without reading the actual disassembly—into `reverify`'s claim verifier [benchmarks/hallucination_probes.py:2-37]().

Each probe factory returns a tuple containing a `Claim` instance and a `guard` function [benchmarks/hallucination_probes.py:82-86](). The guard acts as an independent raw-byte or parse-table check that bypasses the verifier to catch false accepts (False-VERIFIED conditions) [benchmarks/hallucination_probes.py:82-86]().

### Implemented Probes
1. **`probe_prologue`**: Asserts the textbook x86 frame-pointer prologue (`push rbp ; mov rbp, rsp`) at the binary entrypoint [benchmarks/hallucination_probes.py:88-101]().
2. **`probe_md5_const`**: Asserts the presence of the 32-bit little-endian immediate `0x67452301` (`MD5_A0_LE`) across x86-family binaries [benchmarks/hallucination_probes.py:104-121]().
3. **`probe_import_gets`**: Asserts the presence of the deprecated C function `gets` in import tables [benchmarks/hallucination_probes.py:124-142]().
4. **`probe_section_rodata`**: Asserts the presence of ELF section `.rodata` on PE binaries [benchmarks/hallucination_probes.py:145-155]().
5. **`probe_elf_shoff`**: Asserts the textbook ELF64 section header table offset `e_shoff == 0x1000` at file offset `0x28` [benchmarks/hallucination_probes.py:158-170]().

```mermaid
graph TD
    NLSpace["Natural Language Space: Model Hallucination Prior"] --> Factory["Probe Factory: probe_prologue / probe_md5_const / probe_import_gets"]
    Factory --> Clm["Claim Object: Claim('instructions' | 'pattern_present' | 'import_present')"]
    Clm --> Ver["Verifier Engine: Verifier.verify(claim)"]
    Ver --> Verdict{Verdict == VERIFIED?}
    Verdict -->|Yes| Guard["Guard Function: Independent Raw Byte / Table Check"]
    Verdict -->|No| Safe["Refuted / Inconclusive (Correct)"]
    Guard -->|Mismatch| FalseAccept["False-VERIFIED Failure (CI Gate Fails)"]
    Guard -->|Match| TrueAccept["Consistent Verification"]

    sub5["Code Entities in benchmarks/hallucination_probes.py"]
    style NLSpace fill:none,stroke:#000,stroke-width:1px
    style Factory fill:none,stroke:#000,stroke-width:1px
    style Clm fill:none,stroke:#000,stroke-width:1px
    style Ver fill:none,stroke:#000,stroke-width:1px
    style Guard fill:none,stroke:#000,stroke-width:1px
```
*Figure 5.1.1: Hallucination Probe and Guard Inversion Flow bridging Natural Language Space to code entities.*

Sources: `benchmarks/hallucination_probes.py:82-170`, `reverify/tests/test_probes.py:69-79`

---

## 3. The Prologue Prior Runner and Metrics

`benchmarks/prologue_prior.py` executes a structured batch evaluation across system binaries or compiled corpuses [benchmarks/prologue_prior.py:106-166](). It measures three primary metrics:
- **Prior Wrong (Hallucination Rate)**: How often the textbook model prior fails to match real binary entrypoints [BENCHMARK.md:27]().
- **False VERIFIED**: The safety violation rate where an incorrect claim receives a `VERIFIED` verdict [BENCHMARK.md:28](). **This must be strictly zero.**
- **True Bytes After 1 Round**: Whether feeding the verifier's observed mnemonics back into a second round successfully resolves true instructions [BENCHMARK.md:29]().

Statistical confidence is calculated via the 95% Wilson interval upper bound function `wilson_upper()` [benchmarks/prologue_prior.py:95-103]() :

```python
def wilson_upper(k, n, z=1.96):
    if n <= 0:
        return None
    p = k / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return min(1.0, (centre + margin) / denom)
```
*Cited from [benchmarks/prologue_prior.py:95-103]()*

Sources: `BENCHMARK.md:18-31`, `benchmarks/prologue_prior.py:95-166`

---

## 4. Verifier Confusion Matrix (`verifier_matrix.py`)

To evaluate the verifier as a rigorous classifier across all claim kinds (`bytes_at`, `u32_at`, `u64_at`, `string_present`, `pattern_present`, `section_present`, `import_present`, `export_present`, `instructions`, `function_at`), `benchmarks/verifier_matrix.py` builds paired test claims for every binary [benchmarks/verifier_matrix.py:2-48]():
1. **Known-True Claim**: Derived directly from raw bytes, parsed table headers, or export directories [benchmarks/verifier_matrix.py:16-20]().
2. **Known-False Claim**: Generated via controlled bit flips [benchmarks/verifier_matrix.py:51-54]() or mismatched parameters (e.g., `_flip()`, invalid offsets).

```mermaid
graph TD
    BinaryData["Binary Payload & Parsed Tables"] --> ClaimsGen["claims_for() generator: benchmarks/verifier_matrix.py"]
    ClaimsGen --> TrueClaim["Known-True Claim (Derived from bytes/tables)"]
    ClaimsGen --> FalseClaim["Known-False Claim (Mutated / Flipped)"]
    
    TrueClaim --> VerifierTrue["Verifier.verify(true_claim)"]
    FalseClaim --> VerifierFalse["Verifier.verify(false_claim)"]
    
    VerifierTrue --> ResTrue{Verdict?}
    ResTrue -->|VERIFIED| TP["True Positive (TP)"]
    ResTrue -->|REFUTED| FN["False Negative (FN) - Missed True Claim"]
    ResTrue -->|INCONCLUSIVE| UNKTrue["Unknown (UNK_true)"]

    VerifierFalse --> ResFalse{Verdict?}
    ResFalse -->|VERIFIED| FP["False Positive (FP) / False VERIFIED (Safety Failure)"]
    ResFalse -->|REFUTED| TN["True Negative (TN)"]
    ResFalse -->|INCONCLUSIVE| UNKFalse["Unknown (UNK_false)"]

    substMatrix["Confusion Matrix Subsystem in verifier_matrix.py"]
    style BinaryData fill:none,stroke:#000,stroke-width:1px
    style ClaimsGen fill:none,stroke:#000,stroke-width:1px
    style TrueClaim fill:none,stroke:#000,stroke-width:1px
    style FalseClaim fill:none,stroke:#000,stroke-width:1px
    style VerifierTrue fill:none,stroke:#000,stroke-width:1px
    style VerifierFalse fill:none,stroke:#000,stroke-width:1px
```
*Figure 5.1.2: Verifier Classifier Confusion Matrix Generation bridging binary artifacts to classification states.*

### Confusion Matrix Categories
| Category | Claim Type | Expected Verdict | Meaning |
|---|---|---|---|
| **TP** | Known-True | `VERIFIED` | Correct positive match |
| **FN** | Known-True | `REFUTED` | Missed valid claim (must be 0 for byte-level) [benchmarks/verifier_matrix.py:11] |
| **FP** | Known-False | `VERIFIED` | **False VERIFIED** safety violation (must be 0) [benchmarks/verifier_matrix.py:12] |
| **TN** | Known-False | `REFUTED` | Correctly caught hallucination/mutation |
| **UNK** | Either | `INCONCLUSIVE` | Honest fallback when optional analysis engines are missing [benchmarks/verifier_matrix.py:14] |

Sources: `benchmarks/verifier_matrix.py:1-141`, `benchmarks/results/matrix-windows-x86_64-2026-09-04.json:1-141`

---

# Page: Corpus Construction and Reconstruction Datasets

# Corpus Construction and Reconstruction Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/build_reconstructions.py](benchmarks/build_reconstructions.py)
- [benchmarks/corpus/build.py](benchmarks/corpus/build.py)
- [benchmarks/corpus/reconstructions.jsonl](benchmarks/corpus/reconstructions.jsonl)
- [benchmarks/corpus/reexec_sample.jsonl](benchmarks/corpus/reexec_sample.jsonl)
- [benchmarks/corpus/src/frames.c](benchmarks/corpus/src/frames.c)
- [benchmarks/corpus/src/mathlib.c](benchmarks/corpus/src/mathlib.c)
- [benchmarks/reconstructions.py](benchmarks/reconstructions.py)
- [benchmarks/reexec_dataset.py](benchmarks/reexec_dataset.py)
- [reverify/sandbox.py](reverify/sandbox.py)
- [reverify/tests/test_reconstructions.py](reverify/tests/test_reconstructions.py)
- [reverify/tests/test_reexec_dataset.py](reverify/tests/test_reexec_dataset.py)

</details>



This page details the implementation of benchmark corpus construction, compiler matrices, reconstruction datasets, re-executability scorecards, and sandboxed execution harnesses within the `reverify` codebase.

---

## 1. Compiler Matrix and Manifest Construction (`benchmarks/corpus/build.py`)

The corpus build system compiles small C source files from `benchmarks/corpus/src/` into shared libraries using every available compiler on the host system across multiple optimization levels [benchmarks/corpus/build.py:2-12](). 

The core compilation logic is driven by `build(out_dir)` [benchmarks/corpus/build.py:41-89](), which performs the following operations:
1. Scans `benchmarks/corpus/src/` for `.c` files (`mathlib.c`, `frames.c`) [benchmarks/corpus/build.py:43]().
2. Detects available toolchains (`gcc`, `clang`, and `cl` for MSVC on Windows) via `shutil.which` and queries their version strings [benchmarks/corpus/build.py:46-51]().
3. Compiles each source file at optimization levels `-O0` and `-O2` into shared libraries (`.so`, `.dylib`, or `.dll` depending on the platform) [benchmarks/corpus/build.py:44-69]().
4. Computes SHA-256 hashes for source files and compiled artifacts, recording flags, file sizes, and compilation failures into `build/manifest.json` [benchmarks/corpus/build.py:52-88]().

```mermaid
graph TD
    SRC["benchmarks/corpus/src/"] --> MATH["mathlib.c"]
    SRC --> FRAMES["frames.c"]
    BUILD["benchmarks/corpus/build.py"] --> COMPILERS["gcc / clang / cl"]
    MATH --> BUILD
    FRAMES --> BUILD
    COMPILERS --> ARTIFACTS["build/<compiler>-<opt>-<name>.so|dylib|dll"]
    BUILD --> MANIFEST["build/manifest.json"]
```
*Figure 1: Corpus build flow bridging source files to compiler artifacts and manifests.*

Sources: `benchmarks/corpus/build.py:1-108](), [benchmarks/corpus/src/mathlib.c:1-36](), [benchmarks/corpus/src/frames.c:1-32]()`

---

## 2. Reconstruction Datasets and Generator (`reconstructions.jsonl` & `build_reconstructions.py`)

The reconstruction dataset (`benchmarks/corpus/reconstructions.jsonl`) evaluates whether AI-generated or decompiled code is functionally equivalent to a reference implementation [benchmarks/corpus/reconstructions.jsonl:1-7](), [benchmarks/build_reconstructions.py:2-15]().

`build_reconstructions.py` defines a specification list (`SPECS`) containing function definitions across several categories: arithmetic, rounding, bitwise, control-flow, field extraction, and predicates [benchmarks/build_reconstructions.py:40-61](). Each record contains:
- A unique `name` and `category` [benchmarks/build_reconstructions.py:67-69]()
- Number of arguments (`nargs`) [benchmarks/build_reconstructions.py:70]()
- A `reference` implementation in C and Python [benchmarks/build_reconstructions.py:71]()
- Two `candidates`: one labeled `correct` (faithful reconstruction with different syntactic form) and one labeled `wrong` (plausible decompilation mistake such as a flipped operator or rounding bug) [benchmarks/build_reconstructions.py:72-77]()

| Category | Function Name | Description / Test Focus |
| :--- | :--- | :--- |
| `arithmetic` | `add`, `sub` | 64-bit integer addition and subtraction [benchmarks/build_reconstructions.py:41-42]() |
| `rounding` | `avg_floor` | Floor-rounding average avoiding low-bit carry loss [benchmarks/build_reconstructions.py:43-44]() |
| `bitwise` | `bxor`, `band`, `bor`, `shl_lo` | Bitwise operations and masked shift verification [benchmarks/build_reconstructions.py:45-54]() |
| `control-flow` | `max2`, `min2` | Conditional operator and branch equivalences [benchmarks/build_reconstructions.py:48-51]() |
| `field-extract` | `hi16`, `lo16` | Bit shifting and extraction correctness [benchmarks/build_reconstructions.py:55-58]() |
| `predicate` | `is_even` | Parity check returning 0 or 1 [benchmarks/build_reconstructions.py:59-60]() |

Sources: `benchmarks/build_reconstructions.py:1-88](), [benchmarks/corpus/reconstructions.jsonl:1-7]()`

---

## 3. Re-executability Sample and Generic Datasets (`reexec_sample.jsonl` & `reexec_dataset.py`)

To support standard benchmark integration (such as ExeBench or LLM4Decompile formats), `benchmarks/corpus/reexec_sample.jsonl` provides sample evaluation data containing candidate C programs and explicit I/O test cases [benchmarks/corpus/reexec_sample.jsonl:1-3](), [benchmarks/reexec_dataset.py:2-25]().

`reexec_dataset.py` implements dataset loading and scoring:
- `load_dataset(path)`: Parses JSON arrays or JSON Lines (`.jsonl`) files, handling comments and blank lines [benchmarks/corpus/reexec_dataset.py:60-79]().
- `candidate_source(rec)`: Resolves candidate source code across multiple key aliases (`candidate_c`, `c_source`, `source`, `candidate`) [benchmarks/build_reconstructions.py:49-57]().
- `score_records(records, ...)`: Evaluates records against execution verification functions, aggregating metrics for `reexecutable`, `refuted`, `inconclusive`, `false_accepts` (which must remain zero), and `missed_correct` [benchmarks/reexec_dataset.py:87-137]().

Sources: `benchmarks/corpus/reexec_sample.jsonl:1-4](), [benchmarks/reexec_dataset.py:1-197]()`

---

## 4. Scorecard Runners and Verification Harness (`benchmarks/reconstructions.py` & `reverify/sandbox.py`)

The scorecard runners evaluate candidate implementations by compiling and executing them against reference implementations or recorded I/O pairs using `functions_equiv_verify` or `exebench_verify` [benchmarks/reconstructions.py:69-70](), [benchmarks/reexec_dataset.py:81-84]().

Because executing untrusted generated code poses system security risks, `reverify/sandbox.py` provides `run_sandboxed` to isolate native execution when `REVERIFY_ALLOW_NATIVE_EXEC=1` is set [benchmarks/reconstructions.py:19-23](), [reverify/sandbox.py:1-34]().

```mermaid
graph TD
    RC["benchmarks/reconstructions.py"] --> FE["reverify.exebench.functions_equiv_verify"]
    RD["benchmarks/reexec_dataset.py"] --> EB["reverify.exebench.exebench_verify"]
    FE --> SB["reverify.sandbox.run_sandboxed"]
    EB --> SB
    SB --> LIMITS["reverify.sandbox.SandboxLimits"]
    SB --> RES["reverify.sandbox.SandboxResult"]
```
*Figure 2: Execution verification routing through the sandboxing subsystem.*

`SandboxLimits` and `run_sandboxed` enforce:
- Wall-clock timeout with process tree / group termination [benchmarks/sandbox.py:13-14](), [benchmarks/sandbox.py:53]()
- Output truncation limits (`output_bytes`) to prevent floods [benchmarks/sandbox.py:15-16](), [benchmarks/sandbox.py:58]()
- Isolated working directories and scrubbed environments (`_minimal_env`) [benchmarks/sandbox.py:17-19](), [benchmarks/sandbox.py:76-92]()
- POSIX resource limits (`setrlimit` for `RLIMIT_CPU`, `RLIMIT_AS`, `RLIMIT_FSIZE`, `RLIMIT_NPROC`, `RLIMIT_CORE`) and `setsid` session isolation [benchmarks/sandbox.py:20-24](), [benchmarks/sandbox.py:95-120]()
- Windows Job Object memory limits and kill-on-close semantics (`_WindowsJob`) [benchmarks/sandbox.py:25-27](), [benchmarks/sandbox.py:145-166]()

Sources: `benchmarks/reconstructions.py:1-162](), [benchmarks/reexec_dataset.py:1-197](), [reverify/sandbox.py:1-330]()`

---

## 5. Test Suite Integration (`test_reconstructions.py` & `test_reexec_dataset.py`)

The test suite validates corpus integrity, determinism, and scorecard gates across platforms:
- `reverify/tests/test_reconstructions.py`:
  - `TestCorpus`: Asserts record well-formedness and builder determinism (regenerating the corpus via `build_reconstructions.py` must match the committed file byte-for-byte) [reverify/tests/test_reconstructions.py:23-42]().
  - `TestPythonGate`: Verifies re-executability and zero false accepts using the Python runner environment [reverify/tests/test_reconstructions.py:44-73]().
  - `TestCGate`: Compiler-gated test suite executing C reconstruction scorecards [reverify/tests/test_reconstructions.py:75-90]().
- `reverify/tests/test_reexec_dataset.py`:
  - `TestLoading`: Tests JSON array and JSON Lines loading with source alias resolution [reverify/tests/test_reexec_dataset.py:29-52]().
  - `TestScoring`: Validates aggregation, rate calculation, false-accept tracking, and reporting templates [reverify/tests/test_reexec_dataset.py:54-104]().
  - `TestIntegration`: Compiler-gated integration test verifying `reexec_sample.jsonl` execution under sandboxed conditions [reverify/tests/test_reexec_dataset.py:130-144]().

Sources: `reverify/tests/test_reconstructions.py:1-94](), [reverify/tests/test_reexec_dataset.py:1-147]()`

---

# Page: Recorded Benchmark Results

# Recorded Benchmark Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/results/ci-corpus-manifest-macos-2026-09-04.json](benchmarks/results/ci-corpus-manifest-macos-2026-09-04.json)
- [benchmarks/results/ci-corpus-prologue-ubuntu-2026-09-04.json](benchmarks/results/ci-corpus-prologue-ubuntu-2026-09-04.json)
- [benchmarks/results/ci-linux-x86_64-2026-09-04.json](benchmarks/results/ci-linux-x86_64-2026-09-04.json)
- [benchmarks/results/ci-macos-universal-x86_64-slice-2026-09-04.json](benchmarks/results/ci-macos-universal-x86_64-slice-2026-09-04.json)
- [benchmarks/results/ci-matrix-ubuntu-2026-09-04.json](benchmarks/results/ci-matrix-ubuntu-2026-09-04.json)
- [benchmarks/results/ci-windows-server-x86_64-2026-09-04.json](benchmarks/results/ci-windows-server-x86_64-2026-09-04.json)

</details>



## Purpose and Scope
This page details the layout, schema structure, and interpretation of benchmark and result JSON artifacts generated across continuous integration (CI) platforms in `reverify`. These artifacts capture deterministic verification metrics, verifier confusion matrices, prologue prior success rates, and compilation corpus manifests across Linux, macOS, and Windows environments.

---

## 1. Artifact Schema and Layout
All benchmark artifacts conform to a standardized JSON schema version (`schema: 1`), structured around execution metadata, target environment capabilities, corpus configurations, and structured evaluation rows. 

The core blocks of any result artifact comprise:
- `schema`: Integer version identifier for backwards compatibility parsing.
- `benchmark`: Identifier string (e.g., `"prologue_prior"`, `"verifier_matrix"`).
- `environment`: Detailed runtime metadata capturing Python version, OS platform, machine architecture, and active analysis engines (`disassembly`, `emulation`, `binary_parsing`, `proof`, `semantic`).
- `corpus`: Target discovery boundaries (directories scanned, sampling strategies, per-directory limits).
- `rows` / `per_kind`: Detailed evaluation metrics, claim verdicts, and statistical aggregates.

```json
{
 "schema": 1,
 "benchmark": "prologue_prior",
 "prior": ["push", "mov"],
 "generated": "2026-09-04T12:11:08Z",
 "environment": {
  "reverify": "0.10.0",
  "engines": {
   "disassembly": {"engine": "capstone", "version": "5.0.7"},
   "emulation": {"engine": "unicorn", "version": "2.1.4"},
   "binary_parsing": {"engine": "lief", "version": "1.0.0-d05b3499b"},
   "proof": {"engine": "z3", "version": "5.1.0"},
   "semantic": {"engine": "pure-python", "version": null}
  }
 },
 "corpus": {
  "dirs": ["/usr/bin"],
  "per_dir": 40,
  "sampling": "sorted, fixed stride"
 }
}
```

Sources:
- `benchmarks/results/ci-linux-x86_64-2026-09-04.json:1-47`()
- `benchmarks/results/ci-windows-server-x86_64-2026-09-04.json:1-46`()

---

## 2. Cross-Platform CI Matrix Artifacts
The verifier matrix artifact (`benchmarks/results/ci-matrix-ubuntu-2026-09-04.json`) quantifies safety and precision across all supported claim kinds. It measures True Positives (`TP`), False Positives (`FP`), True Negatives (`TN`), and False Negatives (`FN`) by pitting true and false claims against the target binary corpus.

### Per-Kind Confusion Matrix Layout
Each claim type tracked by the verification engine maintains its own statistical tally:

| Claim Kind | Description | Evaluation Scope |
| :--- | :--- | :--- |
| `bytes_at` | Raw byte sequence validation at virtual offsets | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:45-53`() |
| `u32_at` / `u64_at` | Integer value verification | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:54-71`() |
| `string_present` | ASCII/Unicode string existence checks | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:72-80`() |
| `pattern_present` | Byte pattern matching via LIEF/pure parser | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:81-89`() |
| `section_present` | PE/ELF/Mach-O section boundary verification | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:90-98`() |
| `import_present` / `export_present` | Symbol resolution and binding checks | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:99-116`() |
| `instructions` | Capstone/pure instruction sequence validation | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:117-125`() |
| `function_at` | Function prologue and boundary checks | `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:126-134`() |

### Statistical Totals and False-Verified Upper Bounds
The artifact's `totals` block tracks aggregate safety metrics, notably the `false_verified_rate_upper95` (Wilson score interval upper bound for false acceptances):

```json
"totals": {
 "claims_true": 654,
 "claims_false": 654,
 "false_verified": 0,
 "false_verified_rate_upper95": 0.005839703661185306,
 "missed_true_byte_level": 0
}
```

Sources:
- `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:35-144`()

---

## 3. Prologue Prior Benchmark Runs
Prologue prior artifacts (`benchmarks/results/ci-linux-x86_64-2026-09-04.json`, `benchmarks/results/ci-windows-server-x86_64-2026-09-04.json`, `benchmarks/results/ci-macos-universal-x86_64-slice-2026-09-04.json`) evaluate the assumption that standard function prologues (e.g., `push rbp; mov rbp, rsp` or `endbr64`) match entry points or exported symbols.

### Artifact Row Structure
Each row in a prologue prior run records the target file, cryptographic hash (`sha256`), binary format (`PE`, `ELF`, `MachO`), architecture, entry point address, prior verdict outcome, and recovered instruction sequence:

```json
{
 "file": "FileCheck-16",
 "dir": "/usr/bin",
 "sha256": "3d3fc9368cad00e5510e5737fd67ad346aa801511d4a5537b4e2a5e2eefc6d8b",
 "size": 646744,
 "format": "ELF",
 "arch": "x86_64",
 "entry": "0x12cc0",
 "prior_verdict": "REFUTED",
 "actual_entry": ["endbr64", "xor", "mov", "pop"],
 "false_verified": false,
 "recovered": true
}
```

Sources:
- `benchmarks/results/ci-linux-x86_64-2026-09-04.json:48-66`()
- `benchmarks/results/ci-windows-server-x86_64-2026-09-04.json:47-65`()
- `benchmarks/results/ci-macos-universal-x86_64-slice-2026-09-04.json:47-65`()

---

## 4. Corpus Manifest Artifacts
Corpus manifests (`benchmarks/results/ci-corpus-manifest-macos-2026-09-04.json`) record the compiler build matrix used to generate test libraries and binaries for controlled evaluation.

### Compiler Matrix and Source Binding
Manifests bind source files (`frames.c`, `mathlib.c`) via SHA-256 hashes to compiled artifacts (`gcc-O0-frames.dylib`, `clang-O2-mathlib.dylib`), capturing exact compiler versions, optimization flags (`-O0`, `-O2`), and frame pointer preservation settings (`-fno-omit-frame-pointer` vs `-fomit-frame-pointer`):

```json
{
 "file": "gcc-O0-frames.dylib",
 "compiler": "gcc",
 "opt": "O0",
 "source": "frames.c",
 "flags": "-O0 -fno-omit-frame-pointer -fPIC -dynamiclib -fcf-protection=none -o",
 "size": 33584,
 "sha256": "5d5215b9805274809389b85ef7f0dd49639d100ecca060d6c397dbf0bd95fe75"
}
```

Sources:
- `benchmarks/results/ci-corpus-manifest-macos-2026-09-04.json:1-88`()

---

## 5. Architecture and Data Flow of Benchmark Artifacts

The following diagrams illustrate how benchmark suites, artifact generation routines, and validation logic integrate across the system.

### Benchmark Execution Data Flow
```mermaid
graph TD
    subgraph "Corpus Layer"
        A["benchmarks/corpus/build.py"] --> B["benchmarks/results/ci-corpus-manifest-macos-2026-09-04.json"]
    end
    subgraph "Verification Engine"
        C["reverify/cli.py"] --> D["benchmarks/results/ci-matrix-ubuntu-2026-09-04.json"]
        C --> E["benchmarks/results/ci-linux-x86_64-2026-09-04.json"]
    end
    subgraph "CI Environment"
        B --> F["GitHub Actions Workflow"]
        D --> F
        E --> F
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `benchmarks/results/ci-corpus-manifest-macos-2026-09-04.json:1-88`()
- `benchmarks/results/ci-matrix-ubuntu-2026-09-04.json:1-144`()
- `benchmarks/results/ci-linux-x86_64-2026-09-04.json:1-66`()

### Result Artifact Integration
```mermaid
graph TD
    subgraph "Artifact Schema Space"
        JSON_ROOT["ci-*.json schema: 1"] --> ENV["environment block"]
        JSON_ROOT --> CORPUS["corpus config"]
        JSON_ROOT --> ROWS["evaluation rows"]
    end
    subgraph "Engine Capability Space"
        ENV --> CAPSTONE["disassembly: capstone"]
        ENV --> UNICORN["emulation: unicorn"]
        ENV --> LIEF["parsing: lief"]
        ENV --> Z3["proof: z3"]
    end
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources:
- `benchmarks/results/ci-windows-server-x86_64-2026-09-04.json:1-38`()
- `benchmarks/results/ci-corpus-prologue-ubuntu-2026-09-04.json:1-46`()

---

# Page: Security and Project Infrastructure

# Security and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [reverify/boundary_auditor.py](reverify/boundary_auditor.py)
- [reverify/frida_bridge.py](reverify/frida_bridge.py)

</details>



This page provides a high-level overview of the security posture, continuous integration pipelines, test suite organization, and project governance for `reverify`. Reverify operates at the intersection of automated LLM reasoning and binary reverse engineering, requiring strict security boundaries around code execution and filesystem/network access, rigorous CI/CD evaluation gates to prevent false-VERIFIED acceptances, and clear contribution workflows.

For detailed technical breakdowns, see the following child pages:
- [Security Boundaries and Hardening](#6.1)
- [CI, Fuzzing and Release Workflows](#6.2)
- [Test Suite Organization](#6.3)
- [Contributing and Project Policies](#6.4)

```mermaid
graph TD
    subgraph "CI Pipeline [ci.yml]"
        CI["GitHub Actions Workflow<br>.github/workflows/ci.yml"] --> Tests["Unittest Discovery<br>reverify/tests/"]
        CI --> Bench["Benchmark Gates<br>prologue_prior.py / verifier_matrix.py"]
        CI --> Score["OpenSSF Scorecard<br>.github/workflows/scorecard.yml"]
    end
    subgraph "Security Hardening"
        Auditor["Path & Network Auditors<br>reverify/boundary_auditor.py"]
        Frida["Dynamic Instrumentation<br>reverify/frida_bridge.py"]
        Policy["Security Policy<br>SECURITY.md"]
    end
    CI -.-> Auditor
    Policy -.-> Auditor
```
*Sources: [.github/workflows/ci.yml:1-134](), [.github/workflows/scorecard.yml:1-39](), [reverify/boundary_auditor.py:21-180](), [SECURITY.md:1-28]()*

---

## 6.1 Security Boundaries and Hardening

Reverify enforces strict isolation between untrusted binary artifacts, dynamic instrumentation tools, and the host environment. The codebase contains specialized defensive auditing classes—such as `PathBoundaryAuditor` and `NetworkBoundaryAuditor`—to prevent path traversal, NT device namespace injection, Alternate Data Stream (ADS) tampering, and Server-Side Request Forgery (SSRF) against internal or cloud metadata endpoints [reverify/boundary_auditor.py:21-180](). Additionally, dynamic execution helpers like `FridaScriptGenerator` provide controlled template generation for hooking functions, bypassing anti-debugging checks, and patching memory safely [reverify/frida_bridge.py:6-140](). Project scope, authorized use boundaries, and vulnerability reporting procedures are formally defined in the security policy [SECURITY.md:1-28]().

For details, see [Security Boundaries and Hardening](#6.1).

```mermaid
graph TD
    subgraph "Boundary Auditor [boundary_auditor.py]"
        PBA["PathBoundaryAuditor<br>is_safe_path / audit_path"] --> PathChecks["DOS Names / UNC / ADS Check"]
        NBA["NetworkBoundaryAuditor<br>is_private_or_loopback_ip"] --> NetChecks["Metadata IP / SSRF Filtering"]
    end
    subgraph "Instrumentation [frida_bridge.py]"
        FSG["FridaScriptGenerator<br>generate_function_hook"] --> Hooks["Interceptor / Anti-Debug"]
    end
    subgraph "Governance [SECURITY.md]"
        SecPol["Security Policy<br>Authorized Use & Reporting"]
    end
```
*Sources: [reverify/boundary_auditor.py:21-180](), [reverify/frida_bridge.py:6-140](), [SECURITY.md:1-28]()*

---

## 6.2 CI, Fuzzing and Release Workflows

The continuous integration architecture uses GitHub Actions matrices to validate the pure-Python core alongside full binary analysis engine configurations (`capstone`, `unicorn`, `lief`, `z3`) across Linux, Windows, and macOS [.github/workflows/ci.yml:1-34](). PRs and pushes are gated by automated test execution [.github/workflows/ci.yml:49-58](), strict zero-false-VERIFIED benchmark verification gates [.github/workflows/ci.yml:66-71](), reproducible corpus compilation [.github/workflows/ci.yml:81-91](), reconstruction re-executability checks [.github/workflows/ci.yml:101-108](), and OpenSSF Scorecard supply-chain hygiene assessments [.github/workflows/scorecard.yml:1-39](). A single aggregated job `ci-ok` acts as the required branch protection gate [.github/workflows/ci.yml:124-134]().

For details, see [CI, Fuzzing and Release Workflows](#6.2).

---

## 6.3 Test Suite Organization

The `reverify/tests` directory houses the test suite (comprising 29 test modules), which validates parser robustness, differential verification logic, fuzzing behavior, address space resolution, and regression cases. Tests are organized for automated discovery via Python's standard `unittest` framework and executed under diverse environment profiles [.github/workflows/ci.yml:51-56]().

For details, see [Test Suite Organization](#6.3).

---

## 6.4 Contributing and Project Policies

Project participation is governed by contributing guidelines, pull request/issue templates (including specialized false-verified report formats), CodeRabbit review configurations, and licensing terms [LICENSE:1-21](). Contributions must adhere to the zero-false-accept accuracy standard and maintain compatibility across both pure-Python fallback modes and full engine environments.

For details, see [Contributing and Project Policies](#6.4).

---

# Page: Security Boundaries and Hardening

# Security Boundaries and Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [reverify/boundary_auditor.py](reverify/boundary_auditor.py)
- [reverify/frida_bridge.py](reverify/frida_bridge.py)
- [reverify/tests/test_boundary_auditor.py](reverify/tests/test_boundary_auditor.py)
- [reverify/tests/test_frida_bridge.py](reverify/tests/test_frida_bridge.py)
- [reverify/tests/test_sandbox.py](reverify/tests/test_sandbox.py)

</details>



## Purpose and Scope

This page documents the security architecture, boundary auditing mechanisms, sandboxing constraints, dynamic instrumentation bridges, and project security policies implemented in `reverify`. Because `reverify` handles untrusted binary inputs, native execution, and network integrations for LLM-driven reverse engineering, robust security boundaries are essential to prevent path traversal, server-side request forgery (SSRF), resource exhaustion, and state injection.

Sources: `reverify/boundary_auditor.py:1-9`, `SECURITY.md:1-29`

---

## Filesystem and Network Boundary Auditing

The boundary auditing subsystem, implemented in `reverify/boundary_auditor.py`, provides deterministic defenses against path traversal, alternate data stream injections, loopback leaks, SSRF, and cloud metadata harvesting.

### Path Boundary Containment

The `PathBoundaryAuditor` class validates target file paths against a containment base directory (`base_dir`). It normalizes input strings, strips surrounding quotes, checks for Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`-`COM9`, `LPT1`-`LPT9`), detects NT device namespace prefixes (`\\.\`, `\\?\`), and flags NTFS Alternate Data Streams (ADS) before performing resolution [`reverify/boundary_auditor.py:21-98`]().

```mermaid
graph TD
    Input[""Target Path Input""] --> Normalize[""PathBoundaryAuditor.normalize_path()""]
    Normalize --> CheckDOS[""Check DOS Device Names""]
    CheckDOS --> CheckNamespace[""Check NT Device Namespace / UNC""]
    CheckNamespace --> CheckADS[""Check NTFS Alternate Data Streams""]
    CheckADS --> Resolve[""Path.resolve() and relative_to()""]
    Resolve --> Decision{""Within Base Directory?"}
    Decision -->|Yes| Safe[""is_safe = True""]
    Decision -->|No| Unsafe[""is_safe = False (Escape Detected)""]
```
Sources: `reverify/boundary_auditor.py:21-98`, `reverify/tests/test_boundary_auditor.py:21-53`

### Network SSRF and Metadata Filtering

The `NetworkBoundaryAuditor` class inspects URLs to prevent SSRF vulnerabilities and private network leakage. It decodes numeric IP notations (decimal, hexadecimal, and octal formats), validates against known cloud metadata endpoints (`169.254.169.254`, etc.), blocks DNS rebinding domains (`nip.io`, `sslip.io`), restricts private/RFC1918 networks, and blocks sensitive internal ports such as SSH (`22`), Docker daemons (`2375`, `2376`), Redis (`6379`), and MongoDB (`27017`) [`reverify/boundary_auditor.py:101-180`]().

Sources: `reverify/boundary_auditor.py:101-180`, `reverify/tests/test_boundary_auditor.py:54-112`

---

## Native Execution Sandboxing

To safely execute untrusted binaries or generated code snippets during verification and evaluation, `reverify` utilizes a sandboxing engine defined in `sandbox.py`. The `run_sandboxed` function enforces strict resource constraints via `SandboxLimits` [`reverify/tests/test_sandbox.py:1-16`]().

### Resource Limits and Isolation Mechanics

The sandbox enforces the following boundaries:
- **Wall-clock Timeout**: Controlled by `wall_seconds`, terminating hanging processes [`reverify/tests/test_sandbox.py:61-67`]().
- **Output Capping**: Constrains `stdout`/`stderr` collection to `output_bytes` to prevent memory exhaustion from flooding streams [`reverify/tests/test_sandbox.py:68-72`]().
- **Environment Scrubbing**: Clears inherited secrets from the execution environment while injecting a sandbox marker (`REVERIFY_SANDBOXED=1`) [`reverify/tests/test_sandbox.py:74-85`]().
- **Memory and CPU Limits**: On POSIX systems, applies `RLIMIT_AS` (address space memory limits) and `RLIMIT_CPU` [`reverify/tests/test_sandbox.py:87-98`]().

Sources: `reverify/tests/test_sandbox.py:1-102`

---

## Dynamic Instrumentation and Frida Bridge

The `frida_bridge.py` module contains the `FridaScriptGenerator` class, which programmatically constructs Frida dynamic instrumentation scripts for target binary analysis, function interception, anti-debugging evasion, and memory patching [`reverify/frida_bridge.py:1-141`]().

```mermaid
graph TD
    Gen[""FridaScriptGenerator""] --> Hook[""generate_function_hook() [Interceptor.attach]""]
    Gen --> AntiDebug[""generate_anti_debug_bypass() [IsDebuggerPresent/NtQuery]""]
    Gen --> Patch[""generate_memory_patch() [Memory.protect/writeByteArray]""]
    Hook --> Target[""Target Symbol / Offset""]
    AntiDebug --> Target
    Patch --> Target
```
Sources: `reverify/frida_bridge.py:1-141`, `reverify/tests/test_frida_bridge.py:1-46`

---

## Security Policy and Testing Infrastructure

### Security Policy (`SECURITY.md`)

The project's security policy defines supported versions (targeting the latest release), acceptable use guidelines (restricting tool usage strictly to authorized binary analysis, interoperability research, CTFs, and owned software), and private vulnerability reporting instructions via GitHub security advisories [`SECURITY.md:1-29`]().

Sources: `SECURITY.md:1-29`

### Hardening Test Suite

Security boundaries are continuously verified through dedicated test suites:
- `reverify/tests/test_sandbox.py`: Validates timeout enforcement, output capping, environment scrubbing, and POSIX memory limits [`reverify/tests/test_sandbox.py:1-102`]().
- `reverify/tests/test_boundary_auditor.py`: Tests path traversal escapes, DOS device names, alternate data streams, SSRF URL filters, encoded IP formats, and state integrity checks [`reverify/tests/test_boundary_auditor.py:1-167`]().
- `reverify/tests/test_frida_bridge.py`: Ensures correct template generation for Frida function hooks, anti-debug patches, and memory modifications [`reverify/tests/test_frida_bridge.py:1-46`]().

Sources: `reverify/tests/test_sandbox.py:1-102`, `reverify/tests/test_boundary_auditor.py:1-167`, `reverify/tests/test_frida_bridge.py:1-46`

---

# Page: CI, Fuzzing and Release Workflows

# CI, Fuzzing and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/codex_review.py](.github/scripts/codex_review.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codex-review.yml](.github/workflows/codex-review.yml)
- [.github/workflows/fuzz.yml](.github/workflows/fuzz.yml)
- [.github/workflows/model-eval.yml](.github/workflows/model-eval.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.gitignore](.gitignore)
- [benchmarks/results/windows-x86_64-2026-09-04.json](benchmarks/results/windows-x86_64-2026-09-04.json)

</details>



## Purpose and Scope
This section details the continuous integration, testing matrices, automated benchmark gates, security hardening, fuzzing pipelines, LLM-based code reviews, and publishing workflows defined in the `.github/workflows/` directory [.github/workflows/ci.yml:1](). The infrastructure ensures that all commits and pull requests maintain absolute deterministic soundness (zero false-VERIFIED claims) across operating systems and Python versions, while fully automating package distribution via Trusted Publishing.

---

## 1. Continuous Integration and Matrix Testing (`ci.yml`)

The primary integration pipeline is defined in [.github/workflows/ci.yml:1](). It triggers on every push to `main` and on all pull requests, utilizing concurrency grouping to automatically cancel obsolete in-progress builds [.github/workflows/ci.yml:4-11]().

### Matrix Strategy
The `tests` job executes across an OS and dependency feature matrix [.github/workflows/ci.yml:17-31]():
- **Operating Systems**: `ubuntu-latest`, `windows-latest`, `macos-latest` [.github/workflows/ci.yml:24]()
- **Python Versions**: `3.9` and `3.13` [.github/workflows/ci.yml:25]()
- **Dependency Tiers**: 
  - `pure`: Tests the pure-Python core parser and verification engine with no external native dependencies [.github/workflows/ci.yml:26,41-43]().
  - `full`: Installs mature engine bindings including Capstone, Unicorn, LIEF, and Z3 (`.[full]`) [.github/workflows/ci.yml:29-31,44-46]().

```mermaid
graph TD
    sub5["GitHubActionTrigger"] --> |"push/pr"| job1["testsJob"]
    job1 --> matOs["OSMatrix: ubuntu, windows, macos"]
    job1 --> matPy["PythonMatrix: 3.9, 3.13"]
    job1 --> matDep["DepsMatrix: pure vs full"]
    matDep --> |"pure"| installPure["python_m_pip_install_e"]
    matDep --> |"full"| installFull["python_m_pip_install_e_full"]
    installPure --> runTests["unittest_discover"]
    installFull --> runTestsFull["unittest_with_coverage"]
    runTestsFull --> gate["ci-ok_BranchProtectionGate"]

    style job1 fill:#fff,stroke:#000,stroke-width:1px
    style gate fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [.github/workflows/ci.yml:1-134]()*.

### Coverage and Branch Protection
On Ubuntu with `full` dependencies, test execution generates a coverage XML report via `coverage` and uploads telemetry to Codecov [.github/workflows/ci.yml:52-65](). To prevent rigid matrix updates from breaking branch protection, a single final job `ci-ok` acts as the sole required status check for merging [.github/workflows/ci.yml:124-134]().

---

## 2. Benchmark Gates and Zero False-Positive Enforcement

To guarantee that the verifier never falsely accepts incorrect AI claims or hallucinated function entrypoints, the CI pipeline enforces strict runtime benchmark gates using real binaries and compiled corpora [.github/workflows/ci.yml:66-122]().

| Benchmark Script | Target Corpus / Source | Gate / Assertion |
| :--- | :--- | :--- |
| `benchmarks/prologue_prior.py` | System binaries & Compiled Corpus | `--fail-on-false-verified` (must be 0) [.github/workflows/ci.yml:70,89]() |
| `benchmarks/verifier_matrix.py` | Compiled Corpus (`build/`) | `--fail-on-false-verified` (known-true never refuted) [.github/workflows/ci.yml:90,117]() |
| `benchmarks/reconstructions.py` | Non-Windows platforms | `--fail-on-false-accept` with `REVERIFY_ALLOW_NATIVE_EXEC=1` [.github/workflows/ci.yml:101-108]() |

```mermaid
graph TD
    subst["CIEnvironment"] --> corpusBuild["benchmarks/corpus/build.py"]
    corpusBuild -->|Compile Matrix| corpusManifest["manifest.json"]
    corpusManifest --> prologueGate["benchmarks/prologue_prior.py"]
    corpusManifest --> matrixGate["benchmarks/verifier_matrix.py"]
    prologueGate -->|Check| assertZero1["Assert: False Verified == 0"]
    matrixGate -->|Check| assertZero2["Assert: Known True Never Refuted"]
    
    style prologueGate fill:#fff,stroke:#000,stroke-width:1px
    style matrixGate fill:#fff,stroke:#000,stroke-width:1px
    style assertZero1 fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [.github/workflows/ci.yml:81-122]()*.

Artifacts including benchmark JSON results, corpus manifests, and execution metrics are archived via `actions/upload-artifact` on every run [.github/workflows/ci.yml:72-77,92-100,109-122]().

---

## 3. Fuzzing and Robustness Workflows (`fuzz.yml`)

While per-PR tests evaluate hundreds of malformed inputs, a scheduled nightly workflow [`fuzz.yml`]() executes stress tests across tens of thousands of malformed binary inputs to verify parser resilience and soundness [.github/workflows/fuzz.yml:1-10]().

- **Schedule**: Executes daily at 02:41 UTC via cron, or on demand [.github/workflows/fuzz.yml:8-10]().
- **Execution Parameter**: Sets `REVERIFY_FUZZ_N: "20000"` [.github/workflows/fuzz.yml:20]().
- **Test Target**: Invokes `python -m unittest -v reverify.tests.test_differential.TestRobustnessFuzz` [.github/workflows/fuzz.yml:30]().
- **Invariants Verified**: The binary parser never raises uncaught exceptions or leaks warnings, the verifier handles corrupt state safely, and a claim is never `VERIFIED` against non-matching byte sequences [.github/workflows/fuzz.yml:5-6]().

*Sources: [.github/workflows/fuzz.yml:1-30]().*

---

## 4. Code Review and Model Evaluation Automation

### Codex Pull-Request Review (`codex-review.yml`)
Automated pull request code reviews are performed using an OpenAI-compatible API via `.github/scripts/codex_review.py` [.github/workflows/codex-review.yml:1-41]().
- **Trigger**: `pull_request` events (`opened`, `synchronize`, `reopened`) [.github/workflows/codex-review.yml:8-9]().
- **Execution Flow**: 
  1. Fetches the PR diff using GitHub REST endpoints in `get_pr_diff()` [,.github/scripts/codex_review.py:35-42]().
  2. Submits truncated text (`MAX_DIFF_CHARS = 30000`) to the configured model (`OPENAI_MODEL`, defaulting to `gpt-4o`) with a senior code reviewer prompt [,.github/scripts/codex_review.py:25,45-68]().
  3. Posts the generated markdown notes as an issue/PR comment [,.github/scripts/codex_review.py:70-80,117-120]().
- **Fail-Safe Design**: If `OPENAI_API_KEY` is absent or API errors occur, the script logs the issue and exits cleanly with code `0`, ensuring contributor PRs are never blocked [,.github/scripts/codex_review.py:83-86,111-115]().

### Model Evaluation (`model-eval.yml`)
An on-demand workflow (`workflow_dispatch`) enables closed-loop evaluation of LLM agents interacting with `reverify` primitives using `benchmarks/model_loop.py` [.github/workflows/model-eval.yml:1-20,47-48](). It supports offline mock verification (`--mock`) alongside live model evaluation passes [.github/workflows/model-eval.yml:38-39]().

*Sources: [.github/workflows/codex-review.yml:1-41](), [.github/workflows/model-eval.yml:1-54](), [.github/scripts/codex_review.py:1-129]().*

---

## 5. Security Scorecard and Release Publishing

### OpenSSF Scorecard (`scorecard.yml`)
The repository integrates OpenSSF Scorecard to continuously evaluate supply-chain security, repo hygiene, and branch protection policies [.github/workflows/scorecard.yml:1-11]().
- **Schedule**: Runs weekly on Mondays and on branch protection rule changes [.github/workflows/scorecard.yml:4-7]().
- **Action**: Uses `ossf/scorecard-action` to generate a SARIF report (`results.sarif`) and upload findings to GitHub Code Scanning [.github/workflows/scorecard.yml:25-39]().

### Release and PyPI Publishing (`release.yml`)
Package distribution is automated via GitHub Actions Trusted Publishing upon pushing a version tag matching `v*` [.github/workflows/release.yml:1-9]().

```mermaid
graph TD
    tagPush["GitPushTag: vX.Y.Z"] --> buildJob["buildJob: actions/checkout & setup-python"]
    buildJob --> verCheck["Verify Tag matches pyproject.toml version"]
    verCheck --> buildDist["python -m build & twine check"]
    buildDist --> slsa["actions/attest-build-provenance@v2"]
    slsa --> uploadArt["Upload Artifact: dist/"]
    uploadArt --> pubJob["publishJob: if vars.PYPI_TRUSTED_PUBLISHING == true"]
    pubJob --> pypi["pypa/gh-action-pypi-publish@release/v1"]

    style buildJob fill:#fff,stroke:#000,stroke-width:1px
    style pubJob fill:#fff,stroke:#000,stroke-width:1px
    style pypi fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [.github/workflows/release.yml:1-59]().*

- **Version Validation**: Asserts that the Git tag suffix matches the version string defined in `pyproject.toml` [.github/workflows/release.yml:25-30]().
- **Build Provenance**: Generates supply-chain build provenance attestations (SLSA) for sdist and wheels via `actions/attest-build-provenance` [.github/workflows/release.yml:36-39]().
- **Environment Gating**: The publishing job requires `vars.PYPI_TRUSTED_PUBLISHING == 'true'` and executes within the `pypi` environment using OIDC token exchange without static API tokens [.github/workflows/release.yml:45-54]().

*Sources: [.github/workflows/scorecard.yml:1-39](), [.github/workflows/release.yml:1-59]().*

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverify/binary.py](reverify/binary.py)
- [reverify/semantic.py](reverify/semantic.py)
- [reverify/tests/__init__.py](reverify/tests/__init__.py)
- [reverify/tests/test_cli_extended.py](reverify/tests/test_cli_extended.py)
- [reverify/tests/test_differential.py](reverify/tests/test_differential.py)

</details>



## Purpose and Scope

The `reverify/tests/` directory houses the test infrastructure for the `reverify` codebase, comprising 29 test files designed to validate deterministic binary parsing, verification soundness, semantic extraction, CLI commands, and context rollover harnesses. This page details the organization of the test suite, test discovery mechanisms, core testing categories (differential, fuzz, probe, and regression), and procedures for executing tests locally under various dependency configurations.

Sources: [reverify/tests/__init__.py:1](), [reverify/tests/test_differential.py:1-41]()

---

## 1. Test Suite Layout and Unittest Discovery

The test suite relies on Python's built-in `unittest` framework for discovery and execution. Test modules are located directly within the `reverify/tests/` package and follow standard naming conventions (`test_*.py`). 

Because `reverify` operates in both standalone pure-Python modes and enhanced modes utilizing native binary analysis dependencies (such as `lief` [reverify/binary.py:3-5](), `angr` [reverify/semantic.py:8-12](), and `unicorn`), individual test classes utilize decorators like `unittest.skipUnless` to conditionally execute tests depending on available backends [reverify/tests/test_differential.py:103-104]().

```mermaid
graph TD
    A["unittest Discovery"] --> B["reverify/tests/test_differential.py"]
    A --> C["reverify/tests/test_cli_extended.py"]
    A --> D["Other Test Modules (27 files)"]
    B --> E["TestDifferentialParsing"]
    C --> F["TestCliExtended"]
    
    sub:Sources ["Sources: reverify/tests/test_differential.py:103-135, reverify/tests/test_cli_extended.py:14-54"]
    style sub:Sources fill:none,stroke:none
```
Sources: [reverify/tests/test_differential.py:103-135](), [reverify/tests/test_cli_extended.py:14-54]()

---

## 2. Test Categories

The test suite is partitioned into specialized verification paradigms to prevent author blind spots and guarantee cryptographic and algorithmic soundness across inputs.

### Differential Testing

Differential tests cross-check internal pure-Python implementations against mature third-party libraries (such as `lief`) across a corpus of real-world binaries [reverify/tests/test_differential.py:1-16](). 

The `TestDifferentialParsing` class iterates through a generated corpus of system binaries (`CORPUS`), verifying that `parse_binary()` produces identical section headers, architectures, entrypoints, and image bases under both `pure` and `lief` backends [reverify/tests/test_differential.py:105-135]().

```mermaid
graph TD
    Start["CORPUS Extraction"] --> Read["_read(path)"]
    Read --> Pure["parse_binary(data, prefer='pure')"]
    Read --> Lief["parse_binary(data, prefer='lief')"]
    Pure --> Assert["assertEqual(pure.format, lief.format)"]
    Lief --> Assert
    
    sub:Sources ["Sources: reverify/tests/test_differential.py:100-135, reverify/binary.py:1-48"]
    style sub:Sources fill:none,stroke:none
```
Sources: [reverify/tests/test_differential.py:1-135](), [reverify/binary.py:1-48]()

### Fuzzing and Soundness

Fuzzing tests subject binary parsers, TLV dissectors [reverify/tests/test_differential.py:36](), and protocol handlers to malformed byte streams. These tests verify that parsing errors are caught cleanly without Python exceptions crashing the runner, and that fabricated claims never yield a false `VERIFIED` verdict [reverify/tests/test_differential.py:1-17]().

Sources: [reverify/tests/test_differential.py:1-17]()

### Probe and Hallucination Evaluation

Probe categories test the verifier's resistance to LLM hallucinations by introducing synthetic false claims against known binary constraints. They measure guard inversion rates and track the false-positive ingestion of ungrounded assertions.

Sources: [reverify/tests/test_differential.py:1-17]()

### Regression and Extended Functionality

Regression suites validate specific utility functions, pattern matching, string extraction, and patch generation components. For instance, `TestCliExtended` validates wildcard pattern scanning (`pattern_scan`), string extraction (`extract_strings`), and binary diff patch creation (`create_patch`) [reverify/tests/test_cli_extended.py:14-53]().

```mermaid
graph TD
    TestClass["TestCliExtended"] --> Scan["test_pattern_scan_with_wildcards"]
    TestClass --> Strings["test_extract_strings"]
    TestClass --> Patch["test_create_patch_diff"]
    TestClass --> Triage["test_auto_triage_raw"]
    Scan --> ImplScan["pattern_scan(data, pattern)"]
    Strings --> ImplStrings["extract_strings(data, min_len)"]
    Patch --> ImplPatch["create_patch(orig, patched)"]
    Triage --> ImplTriage["auto_triage(data, filename)"]
    
    sub:Sources ["Sources: reverify/tests/test_cli_extended.py:14-53"]
    style sub:Sources fill:none,stroke:none
```
Sources: [reverify/tests/test_cli_extended.py:14-53]()

---

## 3. Running Tests Locally

To execute the test suite locally, use Python's built-in `unittest` module discovery from the repository root directory.

### Basic Test Execution

Run all discovered tests using the standard test runner:

```bash
python -m unittest discover -s reverify/tests
```

### Running Specific Test Modules

To run differential or extended CLI tests in isolation:

```bash
python -m unittest reverify.tests.test_differential
python -m unittest reverify.tests.test_cli_extended
```

### Optional Dependencies & Graceful Degradation

Certain test categories require optional external packages (such as `lief`, `angr`, or `unicorn`). If these packages are omitted from the local environment, tests bound to those backends automatically skip execution using `unittest.skipUnless`, preserving test suite viability on minimal pure-Python installations [reverify/tests/test_differential.py:103-104]().

Sources: [reverify/tests/test_differential.py:103-135](), [reverify/tests/test_cli_extended.py:1-55]()

---

# Page: Contributing and Project Policies

# Contributing and Project Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/false_verified.md](.github/ISSUE_TEMPLATE/false_verified.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTACT-NOTICE.md](CONTACT-NOTICE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This leaf page details the contribution guidelines, pull request and issue workflows, project policies, automated review configurations, and maintainer contact channels for `reverify`. Because `reverify` functions as a deterministic anti-hallucination verification toolkit, contribution policies enforce strict correctness standards to prevent the laundering of hallucinations into validated facts.

---

## 1. Core Philosophy and The "One Rule"

The primary design constraint of `reverify` is that claims about a binary are only trusted after cross-referencing actual binary bytes [CONTRIBUTING.md:3-5](). Consequently, code contributions must adhere to a strict verification bar: **any change affecting behavior must include an accompanying test that fails without it** [CONTRIBUTING.md:4-5]().

The paramount project rule governs false positives:
* **The verifier must never mark an incorrect claim `VERIFIED` [CONTRIBUTING.md:7-9]().** 
* A false positive is critically worse than a missed detection because it validates and launders an LLM hallucination into a "verified" fact [CONTRIBUTING.md:9-11](). 
* Discoveries of claims bypassing this invariant are prioritized as **false-VERIFIED reports** and jump the issue queue [CONTRIBUTING.md:11-14]().

```mermaid
graph TD
    "LLMClaim" --> [VerifyEngine]
    [VerifyEngine] -->|"Correct Byte Match"| "VERIFIED"
    [VerifyEngine] -->|"Mismatch / Error"| "REFUTED_OR_INVALID"
    "FalsePositiveSlip" -.->|"Triggers"| [FalseVerifiedReport]
    [FalseVerifiedReport] -->|"Jumps Queue"| "MaintainerPriority"

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
```
*Sources: [CONTRIBUTING.md:1-14](), [.github/ISSUE_TEMPLATE/false_verified.md:1-29]()*

---

## 2. Contribution Workflow and Local Testing

Contributions are submitted directly via GitHub pull requests [CONTRIBUTING.md:15-17](). The project does not require a Contributor License Agreement (CLA), sign-offs, or strict commit-message formatting; maintainers handle minor formatting and style corrections during squash-merging [CONTRIBUTING.md:17-21]().

To run the complete test suite locally during development:

```bash
pip install -e .            # Core installation
pip install -e ".[full]0"   # Optional: full engines (capstone, unicorn, lief, z3, angr)
python -m unittest discover -s reverify/tests -p "test_*.py"
```
*[CONTRIBUTING.md:23-28]()*.

### Testing Standards for Readers and Engines
When modifying parsers, disassemblers, or emulators, contributors should prioritize **differential or known-answer testing** over hand-written expectations [CONTRIBUTING.md:33-36](). Hand-written tests inherit author blind spots, whereas cross-checks against `lief`, `capstone`, `Unicorn`, or structured oracle vectors eliminate them [CONTRIBUTING.md:36-38](), referencing test suites like `reverify/tests/test_differential.py` and `reverify/tests/test_oracle.py` [CONTRIBUTING.md:36-38](). The pure-Python fallback path must remain functional without compiled dependencies, which is continuously verified by CI [CONTRIBUTING.md:40-42]().

```mermaid
graph TD
    "DeveloperContribution" --> [CodeChanges]
    [CodeChanges] --> [DifferentialTesting]
    [CodeChanges] --> [OracleCrossCheck]
    [DifferentialTesting] -->|"Compare LIEF/Capstone"| [UnittestSuite]
    [OracleCrossCheck] -->|"Known-Answer Vectors"| [UnittestSuite]
    [UnittestSuite] -->|"Pure Python Fallback"| [CIEnvironment]

    sub6["Test Harness Entities"]
    style sub6 fill:none,stroke:none
```
*Sources: [CONTRIBUTING.md:15-42]()*, `[reverify/tests/test_differential.py]()`, `[reverify/tests/test_oracle.py]()`

---

## 3. Pull Request and Issue Templates

To streamline review and triage, the repository provides structured templates for pull requests and issue categories.

### Pull Request Template
Submissions require a concise summary of changes and verification steps indicating which test fails without the change, or which cross-check validates parser modifications [.github/pull_request_template.md:1-7]().

### Issue Templates
1. **False VERIFIED Report (`[false-VERIFIED]`)**: Utilized when a hallucinated claim incorrectly passes verification [.github/ISSUE_TEMPLATE/false_verified.md:1-29](). Requires the exact claim JSON, a minimal synthetic reproduction sample or hex bytes, environment details (`pip show reverify`, active backends), and an explanation of the truth versus the verifier's output [.github/ISSUE_TEMPLATE/false_verified.md:10-29]().
2. **Bug Report (`[bug]`)**: Captures crashes, incorrect parsing, or unexpected behavior, documenting command inputs, expected outputs, minimal reproduction bytes, and environment descriptors [.github/ISSUE_TEMPLATE/bug_report.md:1-23]().
3. **Feature Request / New Claim Kind (`[feat]`)**: Proposes new verifier capabilities or claim kinds, requiring a definition of the capability, the analysis task unblocked, and the deterministic rule used to decide `VERIFIED` versus `REFUTED` [.github/ISSUE_TEMPLATE/feature_request.md:1-15]().

*Sources: [.github/pull_request_template.md:1-7]()*, [.github/ISSUE_TEMPLATE/false_verified.md:1-29](), [.github/ISSUE_TEMPLATE/bug_report.md:1-23](), [.github/ISSUE_TEMPLATE/feature_request.md:1-15]()

---

## 4. Project Policies, Security Scope, and Infrastructure

### Scope and Authorized Use
`reverify` is intended for authorized reverse engineering tasks, including malware analysis, Capture The Flag (CTF) challenges, interoperability research, and analysis of software owned or explicitly authorized for inspection [CONTRIBUTING.md:50-53](). Contributions or use cases focused exclusively on unauthorized or malicious exploitation are out of scope [CONTRIBUTING.md:53-55](). Detailed security policies are maintained in `SECURITY.md` [CONTRIBUTING.md:53]().

### Maintainer Contact Notice
Due to unmonitored mailbox deprecation (`the2akodev@gmail.com`), contact changes or administrative requests regarding open-source program applications must originate from the GitHub account `2akouwu`, which retains exclusive push access to the repository's `main` branch [CONTACT-NOTICE.md:1-12](). Current contact information is maintained directly with GitHub and application coordinators [CONTACT-NOTICE.md:14-15]().

### Dependabot Configuration
Automated dependency updates via Dependabot target GitHub Actions exclusively (`directory: /`, monthly schedule), avoiding package update noise since the core library has no mandatory runtime dependencies [.github/dependabot.yml:1-8]().

### CodeRabbit Configuration
Automated code reviews are configured using `.coderabbit.yaml` with a `chill` review profile, high-level summaries enabled, and automated review active for non-draft pull requests [.coderabbit.yaml:1-14]().

*Sources: [CONTRIBUTING.md:50-56](), [CONTACT-NOTICE.md:1-15](), [.github/dependabot.yml:1-8](), [.coderabbit.yaml:1-14]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BENCHMARK.md](BENCHMARK.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [benchmarks/hallucination_probes.py](benchmarks/hallucination_probes.py)
- [reverify/plugins/opencode/reverify-rollover.js](reverify/plugins/opencode/reverify-rollover.js)
- [reverify/rollover_harness.py](reverify/rollover_harness.py)
- [reverify/tests/test_probes.py](reverify/tests/test_probes.py)
- [reverify/tests/test_rollover_harness.py](reverify/tests/test_rollover_harness.py)
- [reverify/verifier.py](reverify/verifier.py)

</details>



## Purpose and Scope

This glossary defines core terminology specific to the `reverify` toolkit, bridging high-level concepts in AI agent interactions and reverse engineering with their precise software implementations, data structures, and file paths. Every entry links natural language descriptors to underlying code entities.

---

## Core Verification and Scoring Concepts

### Claim
A structured hypothesis proposed by an AI model regarding a binary artifact or source implementation (e.g., specific instructions at an offset, expected emulation registers, or structural characteristics). Represented in code by the `Claim` dataclass, which parses input dictionaries into strongly typed fields (`kind`, `params`, `note`, `id`, `depends_on`, `observe`) [reverify/verifier.py:82-123]().

### Verdicts
The deterministic evaluation outcome returned after checking a claim against ground truth bytes or execution states. Supported verdict constants include `VERIFIED`, `REFUTED`, `INCONCLUSIVE`, `OBSERVED`, and `INVALIDATED` [reverify/verifier.py:69-73]().

### Evidence Tiers
Classification levels assigned to proof data backing a verdict, ranging from direct raw byte observations and header dissections to semantic graph traversals and emulated register states.

### Surprisal Weight
An information-theoretic weighting metric assigned to verified claims to prevent reward hacking through trivial assertions (e.g., confirming file headers). Inspired by the CORE refinement of FActScore, weights scale with specificity and rarity while filtering out self-references and duplicates [reverify/verifier.py:24-35]().

### RVA/VA (Relative Virtual Address / Virtual Address)
Address spaces supported by the claim verifier alongside raw file offsets. Parameters can specify `"space": "rva"` or `"space": "va"`, causing the engine to resolve addresses through section tables [reverify/verifier.py:88-90]().

```mermaid
graph TD
    NLSpace[""Natural Language Hypothesis""] --> ClaimDataclass[""Claim(kind, params, space)""]
    ClaimDataclass --> VerifierEngine[""Verifier._check_* Handlers""]
    VerifierEngine --> VerdictOutput[""VERIFIED / REFUTED / INCONCLUSIVE""]

    subgraph CodeEntitySpace[""Code Entity Space""]
      ClaimDataclass
      VerifierEngine
      VerdictOutput
    end
```

Sources: [reverify/verifier.py:69-123]()

---

## Ledger and Memory Subsystem

### Ledger
A content-keyed storage backend located at `.reverify/ledger/<sha256>.json` that records historical verification results, verified records, observed properties, and refuted hypotheses for artifacts.

### Negative Memory / Known-False
Durable historical records within the ledger tracking hypotheses or patterns that have been deterministically refuted. This prevents agents from repeatedly proposing identical hallucinations across conversation turns.

### Triage
The process of inspecting ledger entries and verification reports to isolate genuine findings from invalid hypotheses or tool errors.

Sources: [README.md:97-122](), [reverify/verifier.py:69-74]()

---

## Rollover Subsystem and Session Lifecycle

### Rollover
A subsystem designed to replace native model compaction by terminating bloated sessions and handing off structured state to a fresh instance via markdown files [reverify/rollover_harness.py:2-33]().

### Hand-Off
A structured markdown file (`rollover-handoff.md`) containing current task objectives, user decisions, verified findings, and pending steps, serving as the sole source of state for successor sessions [reverify/rollover_harness.py:11-25]().

### Receipt
A cryptographically pinned JSON record written upon successful completion of a rollover guard check, storing transcript hashes and verbatim user anchors [reverify/rollover_harness.py:18-20]().

### Guard
A hook-level interceptor executed when an agent turn ends or token thresholds are reached. It measures active context size and conditionally blocks termination until a valid hand-off is written [reverify/rollover_harness.py:13-17]().

### Launcher
A process management wrapper (`reverify rollover run ...`) that initializes harness processes and monitors execution lifecycles [reverify/rollover_harness.py:21-23]().

### Successor
A fresh agent session spawned automatically carrying the hand-off file and the user's initial prompt quoted verbatim [reverify/rollover_harness.py:21-25]().

### Fail-Closed / Fail-Open
Error handling strategies within the rollover architecture. Hook integrations fail open (exit 0 silently) to prevent disrupting user sessions, whereas critical rollover and validation checks fail closed [reverify/rollover_harness.py:31-32]().

```mermaid
graph TD
    TokenLimit[""Context Token Threshold Reached""] --> RunHook[""rollover_harness.py:run_hook()""]
    RunHook --> GuardCheck[""Guard Validation Logic""]
    GuardCheck -->|Fail| BlockAndPrompt[""Prompt Model for Hand-Off File""]
    GuardCheck -->|Pass| WriteReceipt[""Write Receipt JSON & Spawn Successor""]

    subgraph CodeSpace[""rollover_harness.py Module""]
      RunHook
      GuardCheck
      WriteReceipt
    end
```

Sources: [reverify/rollover_harness.py:2-33](), [reverify/tests/test_rollover_harness.py:1-40]()

---

## Semantic and Advanced Analysis

### Semantic View
An abstraction layer built over binary parsing engines (e.g., `angr`) that recovers functions, control flow graphs (CFGs), call edges, and cross-references [reverify/verifier.py:55-67]().

### DERIVED Tier
An evidence classification level indicating that verification facts were established via semantic analysis and control-flow graph reachability rather than direct static byte pattern matching.

### Probe
A synthetic test construct or prior injected into binaries to measure verifier behavior against known hallucination patterns (e.g., prologue priors, imported symbol expectations) [benchmarks/hallucination_probes.py:8-37]().

### Guard Inversion
A testing assertion used in benchmark probes where a verified result is independently re-checked via raw code paths to ensure no false-positive acceptances occur [benchmarks/hallucination_probes.py:83-101]().

### False VERIFIED
A critical safety failure where the verifier incorrectly marks a hallucinated or incorrect claim as `VERIFIED`. Reverify's safety guarantee targets a rate of exactly zero across CI pipelines [BENCHMARK.md:25-30]().

### Prologue Prior
A common LLM hallucination pattern wherein models assume all functions begin with a standard textbook frame-pointer prologue (`push rbp ; mov rbp, rsp`) regardless of target architecture or compiler optimization flags [BENCHMARK.md:20-24]().

Sources: [BENCHMARK.md:18-50](), [benchmarks/hallucination_probes.py:1-37](), [reverify/verifier.py:55-67]()

---

## Execution, Equivalence, and Sandboxing

### Exebench
A verification mode and dataset runner that evaluates whether generated code or reconstructed routines are successfully executable and match recorded I/O oracles [CHANGELOG.md:50-57]().

### Functions Equiv (`functions_equiv`)
A verification capability that tests whether a candidate implementation computes identical outputs to a reference implementation across shared inputs [CHANGELOG.md:58-67]().

### Native Exec Gating
Security controls managed by `REVERIFY_ALLOW_NATIVE_EXEC` and implemented in `reverify/sandbox.py`, enforcing strict resource bounds (CPU, memory limits, wall-clock timeouts, isolated working directories) on untrusted code execution [CHANGELOG.md:68-75]().

Sources: [CHANGELOG.md:50-75](), [reverify/exebench.py:1-30]()

---

## Agent Integration and Orchestration

### MCP Tools
Model Context Protocol tools exposed via `mcp_server.py` allowing LLM agents (such as Claude Code or Cursor) to directly invoke verification primitives (`re_verify_claim`, `re_ledger`, `re_semantic`, etc.) [README.md:78-79]().

### Orchestrator
A multi-session control loop managing complex, long-running reverse engineering tasks by sequencing agent hand-offs, budget allocations, and verification gates across multiple execution cycles.

Sources: [README.md:78-79](), [reverify/verifier.py:1-36]()