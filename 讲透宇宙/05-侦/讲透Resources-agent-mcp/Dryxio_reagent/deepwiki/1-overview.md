<!-- source: DeepWiki mcp.deepwiki.com · repo Dryxio/reagent · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agent-setup.md](docs/agent-setup.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/tooling-upgrade-plan.md](docs/tooling-upgrade-plan.md)
- [pyproject.toml](pyproject.toml)
- [src/re_agent/backend/ghidra_bridge.py](src/re_agent/backend/ghidra_bridge.py)
- [tests/fixtures/sample_config.yaml](tests/fixtures/sample_config.yaml)

</details>



## Purpose and Scope

ReAgent is an open-source AI reverse-engineering agent that leverages Ghidra and Large Language Models—including Claude, Codex, and OpenAI-compatible models—to autonomously reconstruct, verify, and validate C/C++ functions from compiled binaries [README.md:8-13](). This document serves as the top-level parent page for the ReAgent documentation wiki, detailing the high-level architecture, pipeline flow, repository layout, and navigation to specialized child pages.

Sources: [README.md:8-13]()

## High-Level Architecture

ReAgent is organized as a layered processing pipeline [docs/architecture.md:3-13](). Binary evidence is extracted via a pluggable backend protocol, processed through an iterative reverser/checker feedback loop, validated against structural and build/test gates, and evaluated for semantic parity before final reporting [README.md:30-44]().

Title: "ReAgent Pipeline Execution Flow"
```mermaid
graph TD
    Title["ReAgent Pipeline Execution Flow"]
    CLI["re_agent.cli.main:main"] --> Config["re_agent.config.loader"]
    Config --> Orch["re_agent.orchestrator"]
    Orch --> Backend["re_agent.backend.ghidra_bridge:GhidraBridgeBackend"]
    Backend --> Loop["re_agent.agents.loop"]
    Loop --> Verifier["re_agent.verification.candidate"]
    Verifier --> Parity["re_agent.verification.parity"]
    Parity --> Reports["re_agent.reports"]
```

Sources: [README.md:30-44](), [docs/architecture.md:3-13](), [pyproject.toml:52]()

## Repository Layout and Code Entities

The codebase structure maps directly to the system layers, separating CLI dispatch, core data models, orchestration runners, LLM providers, and verification logic into modular packages under `src/re_agent/` [pyproject.toml:60]().

Title: "Code Entity Space Mapping for Core Subsystems"
```mermaid
graph LR
    Title["Code Entity Space Mapping for Core Subsystems"]
    subgraph "Entry Point"
    CLI["re_agent.cli.main:main"]
    end
    subgraph "Backend Layer"
    Bridge["re_agent.backend.ghidra_bridge:GhidraBridgeBackend"]
    end
    subgraph "Agent Layer"
    Loop["re_agent.agents.loop"]
    end
    subgraph "Verification Layer"
    Candidate["re_agent.verification.candidate:CandidateValidator"]
    end
    CLI --> Bridge
    Bridge --> Loop
    Loop --> Candidate
```

Sources: [pyproject.toml:52-60](), [src/re_agent/backend/ghidra_bridge.py:22-34]()

## Child Pages

For detailed documentation on specific subsystems, refer to the following child pages:

- [Getting Started](#1.1) — Installation (`auto-re-agent[headless]`), Ghidra bridge setup, `re-agent init` profiles, and executing a first reverse run [README.md:95-148]().
- [Packaging, CI and Releases](#1.2) — `pyproject.toml` metadata and optional dependencies, ruff/mypy/pytest linting and test configuration, GitHub Actions workflows, and release conventions [pyproject.toml:45-85]().
- [Examples](#1.3) — The `examples/gta_timer` differential-harness example, covering `reference.py`, `build_candidate.py`, and running emulation benchmarks [docs/architecture.md:39-41]().

Sources: [README.md:95-148](), [pyproject.toml:45-85](), [docs/architecture.md:39-41]()

---

