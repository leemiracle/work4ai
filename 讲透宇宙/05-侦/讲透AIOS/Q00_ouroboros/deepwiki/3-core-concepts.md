<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 3 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/auto/ledger_seed.py](src/ouroboros/auto/ledger_seed.py)
- [src/ouroboros/core/seed.py](src/ouroboros/core/seed.py)
- [src/ouroboros/core/seed_contract.py](src/ouroboros/core/seed_contract.py)
- [src/ouroboros/core/seed_contract_prompt.py](src/ouroboros/core/seed_contract_prompt.py)
- [tests/e2e/test_full_workflow.py](tests/e2e/test_full_workflow.py)
- [tests/e2e/test_session_persistence.py](tests/e2e/test_session_persistence.py)
- [tests/unit/auto/test_ledger_seed.py](tests/unit/auto/test_ledger_seed.py)
- [tests/unit/orchestrator/test_seed_prompt.py](tests/unit/orchestrator/test_seed_prompt.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [uv.lock](uv.lock)

</details>



This page introduces the fundamental concepts that differentiate Ouroboros from traditional AI development tools. It covers the specification-first philosophy, the structure of a Seed specification, the evolutionary loop architecture, Socratic interview methodology, ambiguity scoring, and convergence detection.

For detailed implementation guidance, see:
- [The Ouroboros Philosophy](#3.1)
- [The Evolutionary Loop](#3.2)
- [Socratic Interview and Ambiguity Scoring](#3.3)
- [Seed Generation and Ontology](#3.4)
- [Convergence and Termination](#3.5)

---

## Overview

Ouroboros is a self-improving AI workflow system designed to turn vague ideas into verified, working codebases. It functions as an **Agent OS** [README.md:41-45]() that replaces ad-hoc prompting with a structured execution contract. 

The system is defined by a multi-phase orchestration pipeline:
1.  **Interview & Crystallization** — Refining requirements through Socratic questioning [README.md:44-45]().
2.  **Seed Generation** — Transforming interviews into a YAML-based `Seed` specification once ambiguity is sufficiently low [README.md:156-156]().
3.  **Execution** — Running workflows through various backends (Claude Code, Codex, GitHub Copilot, etc.) via the `OrchestratorRunner` [README.md:115-115]().
4.  **Evaluation** — A 3-stage verification pipeline (Mechanical, Semantic, Consensus) to ensure quality [README.md:158-158]().
5.  **Evolution** — Refining the specification based on execution results via the `EvolutionaryLoop` [README.md:181-185]().

Sources: [README.md:41-45](), [README.md:154-159](), [README.md:181-185]()

---

## Specification-First Development

Ouroboros operates on the principle that most AI coding fails at the input stage, not the output. The bottleneck is human clarity, not AI capability [README.md:91-91](). The system enforces a workflow where intent is locked into an immutable `Seed` before code is written.

### The Problem: Input Ambiguity
- **Vague prompts**: AI guesses intent, leading to rework.
- **No spec**: Architecture drifts mid-build without a source of truth.
- **Manual QA**: Subjective "looks good" review is not a verification gate [README.md:93-97]().

### The Solution: Bridging Space
Ouroboros bridges the gap between natural language intent and code entity execution through formal gates.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["'Vague Idea'"]
        B["'Socratic Interview'"]
    end

    subgraph "Code Entity Space"
        C["socratic-interviewer"]
        D["Seed (YAML)"]
        E["OrchestratorRunner"]
    end

    A -->|"ooo interview"| C
    C -->|"Ambiguity ≤ 0.2"| D
    D -->|"ooo run"| E
    E -->|"Results"| F["EvaluationPipeline"]
    
    C -->|"Ambiguity > 0.2"| B
    B --> C
```
**Diagram: Bridging Natural Language to Code Execution**

For details, see [The Ouroboros Philosophy](#3.1).

Sources: [README.md:91-97](), [CLAUDE.md:73-75]()

---

## The Evolutionary Loop

The evolutionary loop is the mechanism that drives continuous improvement. Ouroboros (the serpent eating its own tail) symbolizes this architecture: the output of the evaluation phase becomes the input for the next generation's specification [README.md:187-189]().

### Loop Architecture
The system uses an evolutionary cycle to transition between generations, utilizing "Wonder" to identify unknowns and "Reflect" to update the ontology [README.md:185-185]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        W["'Wonder: What is unknown?'"]
        R["'Reflect: How to improve?'"]
    end

    subgraph "Code Entity Space"
        WE["WonderEngine"]
        RE["ReflectEngine"]
        EL["EvolutionaryLoop"]
        S["Seed (YAML)"]
    end

    W --> WE
    R --> RE
    WE --> EL
    RE --> EL
    EL -->|"Generates"| S
    S -->|"Execute"| OR["OrchestratorRunner"]
    OR -->|"Evaluate"| EP["EvaluationPipeline"]
    EP --> WE
```
**Diagram: The Evolutionary Cycle Entities**

For details, see [The Evolutionary Loop](#3.2).

Sources: [README.md:172-177](), [README.md:181-185]()

---

## Socratic Interview and Ambiguity Scoring

The system blocks execution until requirements reach a mathematical clarity threshold. This is managed by the `socratic-interviewer` agent [CLAUDE.md:93-93]().

### Ambiguity Formula
Ambiguity is calculated as: `1 − Σ(clarityᵢ × weightᵢ)` [README.md:210-210]().
The system requires an **Ambiguity score ≤ 0.2** before it will allow the generation of an executable `Seed` [README.md:222-222]().

### Scoring Dimensions
Weights vary based on whether the project is Greenfield or Brownfield [README.md:215-220]():
- **Goal Clarity**: 35-40% weight.
- **Constraint Clarity**: 25-30% weight.
- **Success Criteria**: 25-30% weight.
- **Context Clarity**: 15% (Brownfield only).

For details, see [Socratic Interview and Ambiguity Scoring](#3.3).

Sources: [README.md:207-233](), [CLAUDE.md:93-93]()

---

## Seed Generation and Ontology

A `Seed` is an immutable specification that serves as the execution contract [README.md:41-45](). It crystallizes the interview into a structured format.

### Seed Components
- **Goal**: The primary objective.
- **Constraints**: Hard limitations (e.g., tech stack).
- **Acceptance Criteria (AC)**: Measurable success conditions.
- **Ontology**: The schema defining the data model and structural definitions of the domain [README.md:239-243]().

For details, see [Seed Generation and Ontology](#3.4).

Sources: [README.md:156-156](), [README.md:239-243]()

---

## Convergence and Termination

The loop does not run indefinitely. It terminates when the specification "converges"—meaning the requirements have stabilized across generations.

### Termination Conditions
- **Convergence**: Reaching a similarity threshold (default ≥0.95) between successive ontologies [README.md:191-191]().
- **Stagnation**: Detecting when the loop no longer yields improvements.
- **Exhaustion**: Reaching a maximum generation limit.

For details, see [Convergence and Termination](#3.5).

Sources: [README.md:191-191](), [README.md:198-203]()

---

## Ralph: Persistent Loops

`ooo ralph` is a specialized mode for persistent, long-running loops. It continues to evolve the project until convergence is reached, even across session boundaries [README.md:193-195](). It reconstructs the project lineage from the `EventStore` to ensure continuity [README.md:195-195]().

Sources: [README.md:193-203](), [CLAUDE.md:81-81]()

---

