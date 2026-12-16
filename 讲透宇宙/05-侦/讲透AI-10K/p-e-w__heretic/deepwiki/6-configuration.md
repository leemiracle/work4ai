<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 6 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.default.toml](config.default.toml)
- [src/heretic/config.py](src/heretic/config.py)

</details>



This page provides an overview of Heretic's configuration system, detailing how configuration values flow from various sources into the core `Settings` class, how parameters are organized, and what configuration profiles are shipped with the package. 

Heretic relies on Pydantic's `BaseSettings` framework to manage configuration loading, type coercion, and validation [src/heretic/config.py:203-224](). Because this is a parent page, high-level principles and architecture are outlined below. For deep technical details, refer to the following child pages:
- For implementation mechanics of settings loading, source priority, and plugin namespaces, see [Configuration System](#6.1).
- For a comprehensive reference of available top-level configuration parameters, see [Configuration Reference](#6.2).
- For pre-configured TOML profiles tailored for specific tasks, see [Config Profiles](#6.3).

---

## Configuration Architecture and Sources

Heretic's configuration is centralized in the `Settings` class defined in `src/heretic/config.py`. It integrates multiple configuration sources with a strict precedence order, allowing users to override defaults via TOML files, environment variables, or command-line flags.

### Settings Class and Source Precedence

```mermaid
graph TD
    CLI["CLI Arguments<br/>CliSettingsSource"]
    Env["Environment Variables<br/>EnvSettingsSource<br/>(HERETIC_*)"]
    DotEnv[".env File"]
    Toml["TOML File<br/>TomlConfigSettingsSource<br/>(HERETIC_CONFIG_FILE)"]
    Defaults["Default Values<br/>config.default.toml"]

    subcode["Settings Class<br/>src/heretic/config.py:Settings"]
    
    CLI --> subcode
    Env --> subcode
    DotEnv --> subcode
    Toml --> subcode
    Defaults --> subcode

    subcode --> ConfigInstance["Validated Settings Instance"]

    style subcode stroke-width:2px
```

**Diagram: Configuration Source Precedence to Settings**

The configuration sources are evaluated from highest to lowest priority:
1. Programmatic initialization (passing arguments directly to `Settings(...)`).
2. CLI arguments parsed via Pydantic's `CliSettingsSource`.
3. Environment variables prefixed with `HERETIC_` via `EnvSettingsSource`.
4. Local `.env` files.
5. TOML configuration files loaded via `TomlConfigSettingsSource` (controlled by `HERETIC_CONFIG_FILE` or defaulting to `config.toml`) [src/heretic/config.py:194-200]().
6. Built-in fallback defaults defined in classes and `config.default.toml`.

**Sources:** [src/heretic/config.py:194-224](), [config.default.toml:1-120]()

---

## High-Level Configuration Categories

The configuration parameters are grouped into several logical areas that control model ingestion, optimization runs, datasets, and plugin bindings.

### Core Areas
- **Model Loading:** Parameters governing model file paths, tensor dtype fallbacks (`dtypes`), quantization strategies (`quantization`), device allocation maps (`device_map`), and CPU offloading (`offload_outputs_to_cpu`) [config.default.toml:6-35]().
- **Optimization & Trials:** Controls for Optuna study execution including trial counts (`n_trials`), startup exploration trials (`n_startup_trials`), and checkpoint paths (`study_checkpoint_dir`) [config.default.toml:90-98]().
- **Plugins (`scorers` and `modifiers`):** Declarative lists of plugin specifications (`ScorerConfig`, `ModifierConfig`) mapping to python classes or paths, accompanied by namespaced section blocks (`[scorer.*]` and `[modifier.*]`) [src/heretic/config.py:90-180](), [config.default.toml:74-88]().
- **Datasets & Prompts:** Specifications for training and batch-profiling prompts (`SingleDatasetSpecification`, `DatasetSpecification`) [src/heretic/config.py:41-87]().
- **Generation & Chain-of-Thought:** Settings for token response lengths (`max_response_length`), system prompts (`system_prompt`), and CoT skipping blocks (`chain_of_thought_blocks`) [config.default.toml:42-69]().

For details on model loading settings, see [Model Loading Settings](#6.2.1). For optimization settings, see [Optimization Settings](#6.2.2). For dataset specifications, see [Dataset Configuration](#6.2.3). For generation and CoT options, see [Chain-of-Thought and Generation Settings](#6.2.4).

**Sources:** [src/heretic/config.py:41-180](), [config.default.toml:1-120]()

---

## Shipped Configuration Profiles

Heretic ships with a collection of specialized TOML profiles in the repository root designed to alter model behavior for specific objectives (such as removing sycophancy, humor, or slop, or targeting specific classification/evaluation benchmarks). 

### Available Profiles
- **`config.noslop.toml`**: Targets conversational filler and low-quality output patterns.
- **`config.nohumor.toml`**: Adjusts scoring weights to suppress forced humor or lighthearted disclaimers.
- **`config.nosyco.toml`**: Focuses optimization on eliminating excessive agreement and sycophantic tendencies.
- **`config.terse.toml`**: Optimizes models for direct, concise responses without verbosity.
- **`config.piqa.toml`**: Configures scorers and datasets focused on physical commonsense reasoning.
- **`config.classifier.toml`**: Integrates classification-based refusal detection strategies.
- **`config.emotions.toml`**: Tunes emotional framing and tone modification parameters.

For full descriptions and technical breakdowns of each profile, see [Config Profiles](#6.3).

**Sources:** [config.default.toml:1-120]()

---

