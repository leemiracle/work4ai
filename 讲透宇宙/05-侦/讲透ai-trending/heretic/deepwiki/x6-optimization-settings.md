<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page Optimization Settings · fetched 2026-12-07 -->

# Optimization Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.default.toml](config.default.toml)
- [src/heretic/config.py](src/heretic/config.py)

</details>



## Purpose and Scope

This page documents the configuration parameters that control the Optuna-based hyperparameter optimization study in Heretic. These settings define the scale of the optimization run (`n_trials`, `n_startup_trials`), state persistence (`study_checkpoint_dir`), and the active evaluation and modification plugins (`scorers`, `modifiers`) along with their optimization directions.

For dataset configuration parameters, see [config.default.toml:120-135]() and [src/heretic/config.py:41-87](). For model loading parameters, see [config.default.toml:4-38]() and [src/heretic/config.py:203-231]().

Sources: [config.default.toml:4-135](), [src/heretic/config.py:41-231]()

## Overview of Optimization Settings

The optimization subsystem is governed by settings parsed into the Pydantic `Settings` model [src/heretic/config.py:203-231]() and configured via TOML [config.default.toml:74-97]().

| Setting | Default | Type | Purpose |
|---|---|---|---|
| `n_trials` | `100` | int | Total number of trial combinations to evaluate during the study [config.default.toml:91](). |
| `n_startup_trials` | `30` | int | Number of initial trials using random sampling before switching to TPE [config.default.toml:94](). |
| `study_checkpoint_dir` | `"checkpoints"` | str | Directory path for saving and loading Optuna study progress [config.default.toml:97](). |
| `scorers` | KeywordRate, KLDivergence | list[`ScorerConfig`] | List of active scorer plugins and their objective optimization directions [config.default.toml:77-80](). |
| `modifiers` | ARA | list[`ModifierConfig`] | List of modifier plugins (currently single-entry) [config.default.toml:86-88](). |

Sources: [config.default.toml:74-97](), [src/heretic/config.py:90-181]()

### Natural Language to Code Entity Space Mapping

**Diagram: Mapping Optimization Settings to Code Entities**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Trials["Total Trial Count"]
        NL_Startup["Exploration Warmup"]
        NL_Checkpoint["Study Persistence Directory"]
        NL_Scorers["Evaluation Objectives & Scorers"]
        NL_Modifiers["Model Modification Plugin"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SettingsClass["Settings (src/heretic/config.py)"]
        ScorerConfigCls["ScorerConfig (src/heretic/config.py)"]
        ModifierConfigCls["ModifierConfig (src/heretic/config.py)"]
        OptunaStudy["optuna.create_study()"]
        EvaluatorMod["Evaluator (src/heretic/evaluator.py)"]
    end

    NL_Trials -->|"n_trials"| SettingsClass
    NL_Startup -->|"n_startup_trials"| SettingsClass
    NL_Checkpoint -->|"study_checkpoint_dir"| SettingsClass
    NL_Scorers -->|"scorers"| ScorerConfigCls
    NL_Modifiers -->|"modifiers"| ModifierConfigCls

    SettingsClass --> OptunaStudy
    ScorerConfigCls --> EvaluatorMod
```

Sources: [src/heretic/config.py:90-231](), [src/heretic/evaluator.py:1-50]()

## Detailed Parameter Descriptions

### n_trials and n_startup_trials

The `n_trials` parameter dictates the total budget of hyperparameter combinations evaluated by the orchestrator [config.default.toml:91](). The `n_startup_trials` parameter determines how many initial trials utilize uniform random sampling for exploration before Tree-structured Parzen Estimators (TPE) take over for guided exploitation [config.default.toml:94]().

Sources: [config.default.toml:91-94]()

### study_checkpoint_dir

Specifies the local directory where Optuna study states are serialized using `JournalStorage` [config.default.toml:97](). This enables resuming interrupted optimization runs without losing trial history.

Sources: [config.default.toml:97]()

### Scorers and Optimization Directions

The `scorers` list defines which evaluation plugins are invoked during each trial, what instance names they carry, and whether their resulting metrics should be minimized, maximized, or tracked without optimization (`none`) [config.default.toml:74-80](). Each entry is validated against the `ScorerConfig` Pydantic model [src/heretic/config.py:90-139]().

```mermaid
graph LR
    subgraph Config["ScorerConfig (src/heretic/config.py)"]
        Plugin["plugin: str"]
        Optimization["optimization: Literal['minimize', 'maximize', 'none']"]
        InstanceName["instance_name: str | None"]
    end

    subgraph Execution["Evaluator Execution"]
        EvalGetScore["Evaluator.get_score()"]
        OptunaObjective["Optuna Trial Objective"]
    end

    Plugin --> EvalGetScore
    Optimization --> OptunaObjective
    InstanceName --> EvalGetScore
```

Sources: [config.default.toml:74-80](), [src/heretic/config.py:90-139](), [src/heretic/evaluator.py:1-100]()

### Modifiers

The `modifiers` list defines the model modification algorithms applied during trials [config.default.toml:82-88](). Configured via `ModifierConfig` [src/heretic/config.py:140-181](), it currently expects a single active modifier plugin (e.g., `ARA`) [config.default.toml:84-88]().

Sources: [config.default.toml:82-88](), [src/heretic/config.py:140-181]()

Sources: [config.default.toml:4-135](), [src/heretic/config.py:41-231](), [src/heretic/evaluator.py:1-100]()

---

