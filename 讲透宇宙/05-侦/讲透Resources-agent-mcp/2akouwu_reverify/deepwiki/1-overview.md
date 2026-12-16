<!-- source: DeepWiki mcp.deepwiki.com · repo 2akouwu/reverify · page 1 Overview · fetched 2026-11-16 -->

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

