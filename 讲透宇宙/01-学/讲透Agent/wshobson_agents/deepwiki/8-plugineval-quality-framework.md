<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 8 PluginEval Quality Framework · fetched 2026-11-13 -->

# PluginEval Quality Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/plugin-eval/README.md](plugins/plugin-eval/README.md)
- [plugins/plugin-eval/pyproject.toml](plugins/plugin-eval/pyproject.toml)
- [plugins/plugin-eval/src/plugin_eval/__init__.py](plugins/plugin-eval/src/plugin_eval/__init__.py)
- [plugins/plugin-eval/src/plugin_eval/engine.py](plugins/plugin-eval/src/plugin_eval/engine.py)
- [plugins/plugin-eval/src/plugin_eval/layers/__init__.py](plugins/plugin-eval/src/plugin_eval/layers/__init__.py)
- [plugins/plugin-eval/src/plugin_eval/layers/judge.py](plugins/plugin-eval/src/plugin_eval/layers/judge.py)
- [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py](plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py)
- [plugins/plugin-eval/src/plugin_eval/py.typed](plugins/plugin-eval/src/plugin_eval/py.typed)
- [plugins/plugin-eval/tests/__init__.py](plugins/plugin-eval/tests/__init__.py)
- [plugins/plugin-eval/tests/conftest.py](plugins/plugin-eval/tests/conftest.py)
- [plugins/plugin-eval/tests/test_engine.py](plugins/plugin-eval/tests/test_engine.py)
- [plugins/plugin-eval/tests/test_judge.py](plugins/plugin-eval/tests/test_judge.py)
- [plugins/plugin-eval/tests/test_monte_carlo.py](plugins/plugin-eval/tests/test_monte_carlo.py)
- [plugins/plugin-eval/uv.lock](plugins/plugin-eval/uv.lock)

</details>



PluginEval is a three-layer quality evaluation framework designed to measure, certify, and improve the quality of plugins and skills within the `claude-code-workflows` marketplace [plugins/plugin-eval/README.md:3-3](). It provides a rigorous, data-driven approach to answering "How good is this plugin?" by combining deterministic analysis with semantic and statistical evaluation.

The framework evaluates components across 10 quality dimensions, detects common anti-patterns, and assigns standardized quality badges.

## Evaluation Architecture Overview

The system operates through a multi-layered pipeline, where each subsequent layer increases in depth, cost, and semantic understanding. The core of this system is the `EvalEngine` [plugins/plugin-eval/src/plugin_eval/engine.py:60-60](), which coordinates the execution of these layers.

| Layer | Method | Speed | Cost | Scope |
| :--- | :--- | :--- | :--- | :--- |
| **Layer 1** | **Static Analysis** | < 2s | Free | Structural integrity, frontmatter, and anti-patterns [plugins/plugin-eval/README.md:22-22](). |
| **Layer 2** | **LLM Judge** | ~30s | 4 calls | Semantic accuracy, triggering, and output quality [plugins/plugin-eval/README.md:23-23](). |
| **Layer 3** | **Monte Carlo** | ~2-5m | 50+ calls | Statistical reliability and confidence intervals [plugins/plugin-eval/README.md:24-24](). |

For a deep dive into the evaluation pipeline and the `EvalEngine`, see [Evaluation Architecture & Layers](#8.1).

### System Mapping: Code Entity Space

The following diagram bridges the high-level evaluation concepts to the specific code entities and files that implement them.

**PluginEval Core Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quality Score"]
        B["Anti-Pattern Detection"]
        C["Certification Badge"]
    end

    subgraph "Code Entity Space (plugin-eval/)"
        D["EvalEngine (engine.py)"]
        E["StaticAnalyzer (layers/static.py)"]
        F["JudgeAnalyzer (layers/judge.py)"]
        G["MonteCarloAnalyzer (layers/monte_carlo.py)"]
        H["ParsedSkill (parser.py)"]
    end

    A -- "Calculates composite score" --> D
    D -- "Executes" --> E
    D -- "Executes" --> F
    D -- "Executes" --> G
    B -- "Identified by" --> E
    C -- "Assigned by" --> D
    E -- "Parses" --> H
    F -- "Parses" --> H
    G -- "Parses" --> H
    
    linkStyle default stroke-width:2px;
```
Sources: [plugins/plugin-eval/src/plugin_eval/engine.py:60-60](), [plugins/plugin-eval/src/plugin_eval/engine.py:77-78](), [plugins/plugin-eval/src/plugin_eval/engine.py:82-89](), [plugins/plugin-eval/src/plugin_eval/engine.py:91-103](), [plugins/plugin-eval/src/plugin_eval/parser.py:1-1](), [plugins/plugin-eval/src/plugin_eval/layers/static.py:1-1](), [plugins/plugin-eval/src/plugin_eval/layers/judge.py:1-1](), [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:1-1]()

## Scoring & Statistical Rigor

PluginEval does not rely on a single heuristic. It uses a composite scoring formula that weights 10 distinct dimensions, such as `triggering_accuracy` (0.25) and `orchestration_fitness` (0.20) [plugins/plugin-eval/src/plugin_eval/engine.py:22-33](). To ensure these scores are reliable, the framework employs advanced statistical methods:

*   **Wilson Score CI, Clopper-Pearson CI**: Used for calculating confidence intervals on binary success rates [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:15-17]().
*   **Bootstrap CI**: For estimating the distribution of composite scores during Monte Carlo simulations [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:14-14]().
*   **Coefficient of Variation**: Measures the relative variability of output quality in Monte Carlo simulations [plugins/plugin-eval/src/plugin_eval/layers/monte_carlo.py:16-16]().

The `EvalEngine` is responsible for blending scores from different layers based on predefined weights [plugins/plugin-eval/src/plugin_eval/engine.py:167-175]() and applying anti-pattern penalties [plugins/plugin-eval/src/plugin_eval/engine.py:177-177]().

For details on weights, grading scales, and math, see [Statistical Methods & Scoring](#8.2).

## CLI & Claude Code Integration

The framework is accessible via both a standalone Python CLI and integrated slash commands within Claude Code [plugins/plugin-eval/README.md:28-34](). The CLI entry point is defined in `plugin_eval.cli:app` [plugins/plugin-eval/pyproject.toml:29-29]().

### Command Reference

| CLI Command | Claude Code | Description |
| :--- | :--- | :--- |
| `plugin-eval score` | `/eval` | Quick or standard scoring of a plugin path [plugins/plugin-eval/README.md:13-13](). |
| `plugin-eval certify` | `/certify` | Deep evaluation across all layers to award a badge [plugins/plugin-eval/README.md:16-16](). |
| `plugin-eval compare` | `/compare` | Head-to-head analysis of two skills [plugins/plugin-eval/README.md:17-17](). |
| `plugin-eval init` | — | Build corpus for Elo ranking [plugins/plugin-eval/README.md:18-18](). |

### Integration Diagram
The following diagram illustrates how the CLI interacts with the internal logic and the user interface.

**Execution Flow: CLI to Code**
```mermaid
graph LR
    subgraph "User Interface"
        UI1["/eval slash command"]
        UI2["plugin-eval CLI"]
    end

    subgraph "Execution Logic (plugin-eval/src/plugin_eval/)"
        EX1["EvalEngine.evaluate_skill()"]
        EX2["EvalEngine.evaluate_plugin()"]
        EX3["cli.py (Typer app)"]
        EX4["reporter.py (Output Formatting)"]
    end

    subgraph "Output Formats"
        O1["JSON"]
        O2["Markdown"]
        O3["HTML"]
    end

    UI1 -- "Triggers" --> EX1
    UI2 -- "Calls" --> EX3
    EX3 -- "Invokes" --> EX1
    EX3 -- "Invokes" --> EX2
    EX1 -- "Generates" --> EX4
    EX2 -- "Generates" --> EX4
    EX4 -- "Outputs" --> O1
    EX4 -- "Outputs" --> O2
    EX4 -- "Outputs" --> O3
```
Sources: [plugins/plugin-eval/src/plugin_eval/engine.py:71-71](), [plugins/plugin-eval/src/plugin_eval/engine.py:131-131](), [plugins/plugin-eval/src/plugin_eval/cli.py:1-1](), [plugins/plugin-eval/src/plugin_eval/reporter.py:1-1](), [plugins/plugin-eval/pyproject.toml:29-29]()

For usage instructions and reporting options, see [PluginEval CLI & Reporting](#8.3).

## Installation

PluginEval is located in `plugins/plugin-eval/` and managed via `uv` [plugins/plugin-eval/README.md:8-9](). The `llm` optional dependency is required for Layer 2 (LLM Judge) and Layer 3 (Monte Carlo) evaluations [plugins/plugin-eval/pyproject.toml:15-17]().

```bash
cd plugins/plugin-eval
uv sync --extra llm  # Install with LLM support for Layer 2 & 3
```
Sources: [plugins/plugin-eval/README.md:8-10](), [plugins/plugin-eval/pyproject.toml:15-17]()

---

