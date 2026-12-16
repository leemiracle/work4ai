<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/harness2_pipeline.png](assets/harness2_pipeline.png)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)

</details>



Harness² is a plug-and-play framework designed for recursive agent harnessing in open-world environments where agents encounter tasks unseen during harness design [README.md:23-24]. A **harness** encompasses all systems surrounding a base model that enable it to function as an agent—including prompts, tools, memory, skills, and orchestration—while **harnessing** refers to the automated process of optimizing that system [README.md:19-21]. Harness² achieves this by keeping model weights fixed and recursively refining the execution harness across two distinct levels [README.md:23-25]: task-level and harnessing-level recursion [README.md:27-33].

Sources: `README.md:1-48`, `harness2/core/schedule.py:15-46`

---

## Core Concepts & Pipeline

The Harness² architecture operates through two primary recursive loops [README.md:23-33]:

1. **Task-Level Recursion**: Refines the execution harness for a specific task using a contrastive **Propose–Probe–Compose** mechanism [README.md:27-30]. The agent executor runs the initial harness, candidate edits are proposed by model channels, probes execute these candidates on the same task, and a composer aggregates behavioral contrasts without relying on ground-truth feedback [README.md:27-30, README.md:36-39].
2. **Harnessing-Level Recursion**: Updates a persistent *improvement harness* with adopted components and lesson ledgers gathered from individual task executions, guiding future refinements across tasks [README.md:31-33, README.md:36-39].

### Eight Editable Harness Components

Around the base model, Harness² manages eight distinct editable components grouped by their runtime roles [README.md:68-79]:
* **Context Construction**: System prompt, guardrails, memory, and skills [README.md:76-78].
* **Tool Interface**: Tool guidance and scripts [README.md:76-78].
* **Delegation & Middleware**: Subagents and plugins [README.md:76-78].

Diagram: Harness Components to Code Runtime Architecture
```mermaid
graph TD
    subgraph Context_Space ["Context Construction Space"]
        SP["System Prompt\n`harness2/core/tree.py`"]
        GR["Guardrails\n`harness2/core/tree.py`"]
        MEM["Memory\n`harness2/core/tree.py`"]
        SK["Skills\n`harness2/core/tree.py`"]
    end

    subgraph Tool_Space ["Tool & Interface Space"]
        TG["Tool Guidance\n`harness2/core/tree.py`"]
        SCR["Scripts\n`harness2/core/tree.py`"]
    end

    subgraph Orchestration_Space ["Orchestration & Middleware Space"]
        SUB["Subagents\n`harness2/core/tree.py`"]
        PLG["Plugins\n`harness2/core/tree.py`"]
    end

    ModelEngine["Base Model Weights\n(Fixed)"] --> SP & GR & MEM & SK & TG & SCR & SUB & PLG
```
Sources: `README.md:19-48`, `README.md:68-80`

---

## Repository Layout & System Architecture

The repository structures its execution engines, benchmark adapters, CLI entrypoints, and third-party harnesses into modular directories [README.md:81-148, harness2/core/schedule.py:15-46].

Diagram: System Architecture and Code Entity Bridge
```mermaid
graph TB
    subgraph CLI_Entrypoints ["CLI Layer"]
        H2Run["harness2 run\n`harness2/cli.py`"]
        H2Setup["harness2-setup\n`harness2/cli.py`"]
        H2Demo["harness2-demo\n`harness2/cli.py`"]
    end

    subgraph Core_Engine ["Core Harness Engine (`harness2/core`)"]
        Prop["Proposer & Channels\n`harness2/core/proposer.py`"]
        Comp["Composer & Probes\n`harness2/core/composer.py`"]
        Lib["Library & Ledger\n`harness2/core/library.py`"]
    end

    subgraph Benchmark_Adapters ["Benchmark Integrations (`harness2/benchmarks`)"]
        JB["JobBench Adapter\n`harness2/benchmarks/jobbench.py`"]
        LAB["LAB Adapter\n`harness2/benchmarks/lab.py`"]
        WB["WorkBuddy Adapter\n`harness2/benchmarks/workbuddy.py`"]
    end

    subgraph Substrates ["Executors (`harness2/substrates`)"]
        OC["OpenCode Executor\n`harness2/substrates/opencode.py`"]
        CX["Codex Executor\n`harness2/substrates/codex.py`"]
    end

    H2Run --> Core_Engine
    H2Setup --> Benchmark_Adapters
    Core_Engine --> Substrates
    Benchmark_Adapters --> Substrates
```
Sources: `README.md:81-148`, `harness2/core/schedule.py:15-46`

---

## Child Pages

For detailed documentation, configuration options, installation steps, and local walkthroughs, refer to the child pages:

- **[Getting Started & Installation](#1.1)** — Covers environment installation via `uv`, required environment variables, benchmark setup flows (`harness2-setup` / `harness2-check`), and preflight execution checks [README.md:81-128].
- **[Configuration](#1.2)** — Details configuration knobs in `harness2/config.py`, model definitions, communication channels, environment variables, and fallback defaults.
- **[Demo Walkthrough](#1.3)** — Explains the local deterministic mode executed via `harness2-demo` and the specific harness workflows it exercises without external model credentials [README.md:83-94].

Sources: `README.md:81-139`, `tests/test_requested_mode_resume.py:28-65`

---

