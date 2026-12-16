<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/migration_v1_to_v2.md](docs/migration_v1_to_v2.md)
- [pyproject.toml](pyproject.toml)

</details>



## Introduction and Scope

**Heretic** is a tool for training-free language model modification [pyproject.toml:2-4](). Rather than performing expensive post-training or fine-tuning, Heretic applies mathematical steering techniques—such as directional ablation and arbitrary-rank adaptation—to modify model weights directly [README.md:34-38](). It allows users to remove censorship, suppress undesirable behaviors like slop or sycophancy, and alter alignment profiles on consumer hardware [README.md:9-13]().

This wiki page serves as the parent overview for Heretic's documentation. It provides a high-level introduction to the system and links to detailed child pages covering installation, core terminology, and migration paths.

**Sources:** [pyproject.toml:2-4](), [README.md:9-38]()

---

## Getting Started

Heretic is packaged as a Python command-line utility installable via `pip` or `uv` [README.md:81](). The primary entry point is the `heretic` command [pyproject.toml:63-64](), which invokes the orchestration workflow defined in `src/heretic/main.py` [src/heretic/main.py:131-140](). 

When executed against a target language model (e.g., `heretic Qwen/Qwen3-4B-Instruct-2507`) [README.md:82](), the tool profiles system hardware [README.md:99-100](), loads prompt datasets, computes activation vectors, and optimizes model modifications across multiple trials using Optuna [src/heretic/main.py:459-603](). Advanced CLI flags allow users to evaluate existing models (`--evaluate-model`) or reproduce previous optimization runs (`--reproduce`, `--collect-reproducibles`).

For step-by-step installation instructions, CLI flag references, and first-run workflows, see [Getting Started](#1.1).

### Natural Language to Code Mapping: Execution Entrypoint

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_CLI["CLI Command Execution"]
        NL_Workflow["First-Run Workflow & Optimization"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Main["heretic.main:main()<br/>pyproject.toml:64"]
        CE_Run["heretic.main:run()<br/>src/heretic/main.py:131"]
        CE_Settings["heretic.config:Settings<br/>src/heretic/config.py"]
    end

    NL_CLI --> CE_Main
    CE_Main --> CE_Run
    CE_Run --> CE_Settings

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```

**Sources:** [pyproject.toml:63-64](), [README.md:81-107](), [src/heretic/main.py:131-603](), [src/heretic/config.py]()

---

## Key Concepts

Heretic relies on several core architectural and mathematical concepts to steer model behavior without degrading general capabilities. At the center of this mechanism are **modifiers** (such as classic abliteration and Arbitrary-Rank Ablation or ARA) that manipulate transformer residual streams based on contrastive prompts, and **scorers** (such as `KeywordRate` and `KLDivergence`) that evaluate the model during multi-objective optimization [README.md:34-49]().

During optimization, Optuna manages trial parameters, leveraging LoRA adapters [pyproject.toml:37]() for non-destructive weight manipulation. Successful runs generate a **Heretic Grimoire** (`reproduce.json` and associated study artifacts) that guarantees exact reproducibility across environments [src/heretic/utils.py]().

For detailed definitions of refusal directions, residual streams, Pareto optimization, and plugin structures, see [Key Concepts](#1.2).

### Natural Language to Code Mapping: Core Abstraction Concepts

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Modifier["Model Modifier Plugins (ARA / Abliteration)"]
        NL_Scorer["Behavioral Scorers (KeywordRate / KL Divergence)"]
        NL_Grimoire["Reproducibility Grimoire Artifacts"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Model["heretic.model:Model<br/>src/heretic/model.py"]
        CE_Evaluator["heretic.evaluator:Evaluator<br/>src/heretic/evaluator.py"]
        CE_Utils["heretic.utils:collect_reproducibles<br/>src/heretic/utils.py"]
    end

    NL_Modifier --> CE_Model
    NL_Scorer --> CE_Evaluator
    NL_Grimoire --> CE_Utils

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```

**Sources:** [pyproject.toml:37](), [README.md:34-49](), [src/heretic/model.py](), [src/heretic/evaluator.py](), [src/heretic/utils.py]()

---

## Migrating from Heretic 1.x to Heretic 2.x

Heretic 2.x introduces a modular plugin architecture and configuration schema that is **not** backwards-compatible with Heretic 1.x configuration files [README.md:93-97](). Key breaking changes include the introduction of namespaced configuration tables (`[modifier.*]` and `[scorer.*]`) [docs/migration_v1_to_v2.md:38-67](), the removal of legacy research plotting features [docs/migration_v1_to_v2.md:13-25](), and the removal of hardcoded KL divergence balancing scales [docs/migration_v1_to_v2.md:26-30]().

Users upgrading from v1 to v2 must update their `config.toml` files to reflect plugin-specific namespaces (such as moving abliteration parameters under `[modifier.Abliteration]` and refusal evaluation prompts under `[scorer.KeywordRate]`) [docs/migration_v1_to_v2.md:38-67]().

For a complete breakdown of breaking changes and step-by-step instructions on updating old configuration files, see [Migrating from Heretic 1.x to 2.x](#1.3).

**Sources:** [README.md:93-97](), [docs/migration_v1_to_v2.md:1-67]()

---

