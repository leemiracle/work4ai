<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 9 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/migration_v1_to_v2.md](docs/migration_v1_to_v2.md)
- [src/heretic/config.py](src/heretic/config.py)
- [src/heretic/modifier.py](src/heretic/modifier.py)
- [src/heretic/plugin.py](src/heretic/plugin.py)
- [tests/gemma-4e/SHA256SUMS.ci3](tests/gemma-4e/SHA256SUMS.ci3)
- [tests/test_plugin.py](tests/test_plugin.py)

</details>



## Purpose and Scope

This page provides technical definitions for codebase-specific terms, jargon, configuration properties, and architectural abstractions used across the Heretic codebase. It bridges high-level optimization concepts with their precise class and function implementations in `src/heretic`.

Sources: [src/heretic/config.py:1-646](), [src/heretic/plugin.py:1-405](), [src/heretic/modifier.py:1-185]()

---

## Architectural and Plugin Terms

### Scorer
A modular evaluation component that computes one or more objective values for a model during optimization. Scorers inherit from the `Scorer` abstract base class, declare evaluation datasets, and return `Score` objects.
*   **Implementation**: Configured via `ScorerConfig` and instantiated dynamically.
*   **Code Pointer**: [src/heretic/config.py:90-121]()

### Modifier
A modular transformation plugin that alters model weights or applies adapters based on optimizable parameters sampled by Optuna trials. Modifiers implement the `Modifier` abstract base class (`suggest_parameters`, `modify_model`, `reset_model`).
*   **Implementation**: Managed via `ModifierConfig` and `ModifierEntry`.
*   **Code Pointer**: [src/heretic/modifier.py:35-89]()

### Context
A runtime wrapper passed to plugins (`Context`) that provides controlled access to model generation, logit extraction, residual calculations, and dataset prompt loading. It caches responses within a trial context.
*   **Implementation**: Defined as `Context` containing `_model`, `_settings`, and a prompt-response cache.
*   **Code Pointer**: [src/heretic/plugin.py:159-195]()

### Instance Name (`instance_name`)
An optional identifier used to distinguish multiple instances of the same scorer or modifier plugin class within the configuration. It dictates the TOML subsection naming convention (e.g., `[scorer.KeywordRate_small]`).
*   **Implementation**: Validated against empty strings, whitespace, and dots via Pydantic validators.
*   **Code Pointer**: [src/heretic/config.py:114-138](), [src/heretic/config.py:156-180]()

Sources: [src/heretic/config.py:90-180](), [src/heretic/plugin.py:159-195](), [src/heretic/modifier.py:35-89]()

### Natural Language to Code: Plugin & Context Architecture
"Associating plugin concepts with their concrete Python classes in `src/heretic`."

```mermaid
graph TD
    subgraph "Configuration Space"
        SC["ScorerConfig"]
        MC["ModifierConfig"]
    end

    subgraph "Code Entity Space (plugin.py / modifier.py)"
        PL["load_plugin()"] --> SC_CLS["Scorer ABC"]
        PL --> MOD_CLS["Modifier ABC"]
        CTX["Context"] --> MODL["Model"]
    end

    SC --> PL
    MC --> PL
    MOD_CLS --> CTX
```
Sources: [src/heretic/plugin.py:66-156](), [src/heretic/modifier.py:35-60]()

---

## Modifiers and Optimization Concepts

### Abliteration
The classic directional modification technique that identifies a refusal direction in the residual stream and projects or orthogonalizes model weights to suppress refusal behaviors.
*   **Implementation**: Handled by the `Abliteration` modifier plugin, utilizing winsorization and row normalization.
*   **Code Pointer**: [docs/migration_v1_to_v2.md:38-54]()

### ARA (Arbitrary-Rank Ablation)
Heretic's default optimization-based modifier. It performs L-BFGS optimization over good and bad prompt residuals to find a low-rank directional adaptation matrix injected via LoRA.
*   **Implementation**: Subclasses `Modifier` to suggest low-rank parameters and apply structural adjustments.
*   **Code Pointer**: [src/heretic/modifier.py:35-89]()

### Slop
Excessive, formulaic, or overly verbose language patterns produced by language models. Heretic provides configuration profiles (`config.noslop.toml`) to suppress these tendencies using custom scorer plugins.
*   **Implementation**: Targeted via specialized scorer datasets and keyword matching.
*   **Code Pointer**: [README.md:40-49]()

### Sycophancy
The tendency of language models to agree with user biases or leading prompts rather than providing objective facts. Heretic targets this behavior via `config.nosyco.toml` profiles.
*   **Implementation**: Co-optimized using multi-objective Optuna studies.
*   **Code Pointer**: [README.md:40-49]()

### Pareto Front
The set of optimal trial solutions in a multi-objective optimization study where no objective can be improved without worsening another (e.g., reducing refusal rate vs. minimizing KL divergence damage).
*   **Implementation**: Managed via Optuna's multi-objective trial Pareto tracking during study optimization.
*   **Code Pointer**: [src/heretic/modifier.py:35-89]()

Sources: [README.md:40-49](), [docs/migration_v1_to_v2.md:38-54](), [src/heretic/modifier.py:35-89]()

---

## Technical Mechanisms and Data Structures

### Residual Stream
The internal hidden state vector sequence flowing through transformer layers. Heretic extracts these states via forward hooks to analyze refusal directions and compute geometric properties.
*   **Implementation**: Accessed via `Model.get_residuals_batched` exposed through `Context.get_residuals`.
*   **Code Pointer**: [src/heretic/plugin.py:185-186]()

### Winsorization
A data preprocessing technique that bounds extreme activation values by clamping them at specified quantiles (e.g., `winsorization_quantile`), preventing outlier residual spikes from distorting geometric calculations.
*   **Implementation**: Applied during residual vector aggregation across prompt sets.
*   **Code Pointer**: [docs/migration_v1_to_v2.md:45-45]()

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning mechanism used by Heretic to apply modifications without mutating original model weights in-place, enabling clean trial resets and adapter exports.
*   **Implementation**: Integrated via the `peft` library within modifier execution cycles.
*   **Code Pointer**: [src/heretic/modifier.py:35-89]()

### `bnb_4bit` (BitsAndBytes 4-bit Quantization)
A quantization method that loads models in 4-bit precision to dramatically reduce VRAM requirements, allowing large model modification on consumer gaming hardware.
*   **Implementation**: Defined in `QuantizationMethod` enum for runtime model configuration loading.
*   **Code Pointer**: [src/heretic/config.py:31-34]()

### Chain-of-Thought Block (CoT block)
Token sequences defining the boundaries of model reasoning steps (e.g., ``), configured as initializer and finalizer pairs (`chain_of_thought_blocks`).
*   **Implementation**: Used during prompt formatting and response generation filtering.
*   **Code Pointer**: [docs/migration_v1_to_v2.md:32-36]()

### `reproduce.json`
An artifact file generated after running a study that records complete configuration states, hyperparameter choices, and dependency metadata to enable exact reproduction of modified models.
*   **Implementation**: Collected and verified via reproducibility orchestration routines.
*   **Code Pointer**: [src/heretic/config.py:220-225]()

Sources: [src/heretic/config.py:31-34](), [src/heretic/plugin.py:185-186](), [docs/migration_v1_to_v2.md:32-48]()

### Natural Language to Code: Configuration & Quantization Mapping
"Mapping configuration enums and quantization settings to their internal structures."

```mermaid
graph LR
    subgraph "Configuration Enum"
        QM["QuantizationMethod.BNB_4BIT"]
    end

    subgraph "Model Loading (config.py)"
        SET["Settings.quantization"]
    end

    subgraph "Execution Entity Space"
        LOAD["Model.load_model()"]
        BNB["bitsandbytes.nn.Linear4bit"]
    end

    QM --> SET
    SET --> LOAD
    LOAD --> BNB
```
Sources: [src/heretic/config.py:31-34](), [src/heretic/config.py:203-224]()