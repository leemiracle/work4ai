<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 3 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/chess.ini](config/chess.ini)
- [config/default.ini](config/default.ini)
- [config/robocode.ini](config/robocode.ini)

</details>



## Purpose and Scope

The Configuration System provides a hierarchical INI-based configuration engine that drives every run in PufferLib. It manages execution metadata, vectorization scale, neural policy dimensions, PPO training hyperparameters, self-play opponent pools, and hyperparameter sweep spaces. 

Every training or evaluation run starts by loading `config/default.ini`, which defines global baseline values across all subsystems [config/default.ini:1-226](). Environment-specific files (such as `config/robocode.ini` and `config/chess.ini`) override these defaults to tailor physics, rewards, and network architectures to specific tasks [config/robocode.ini:1-140](), [config/chess.ini:1-69]().

For deep technical details on specific keys, see the [default.ini Reference](#3.1). For information on environment-specific overrides and automated hyperparameter optimization, see [Per-Environment Configs and Sweep Spaces](#3.2).

Title: Configuration Hierarchy and Subsystems
```mermaid
graph TB
    subgraph "Configuration Files"
        DEFAULT["config/default.ini<br/>Global Defaults"]
        ENV_INI["config/<env_name>.ini<br/>Environment Overrides"]
    end
    
    subgraph "INI Sections"
        BASE["[base]<br/>Metadata & Paths"]
        VEC["[vec]<br/>Vectorization"]
        SELFPLAY["[selfplay]<br/>Policy Pools"]
        BOT_EVAL["[bot_eval]<br/>Scripted Ladders"]
        ENV["[env]<br/>C-Env Kwargs"]
        POLICY["[policy]<br/>Model Dims"]
        TRAIN["[train]<br/>PPO Hyperparams"]
        SWEEP["[sweep]<br/>Search Spaces"]
    end
    
    DEFAULT --> BASE
    DEFAULT --> VEC
    DEFAULT --> SELFPLAY
    DEFAULT --> BOT_EVAL
    DEFAULT --> ENV
    DEFAULT --> POLICY
    DEFAULT --> TRAIN
    DEFAULT --> SWEEP
    
    ENV_INI -.overrides.-> BASE
    ENV_INI -.overrides.-> VEC
    ENV_INI -.overrides.-> SELFPLAY
    ENV_INI -.overrides.-> ENV
    ENV_INI -.overrides.-> POLICY
    ENV_INI -.overrides.-> TRAIN
    ENV_INI -.overrides.-> SWEEP
```
**Sources:** [config/default.ini:1-226](), [config/robocode.ini:1-140]()

---

## Configuration File Structure

PufferLib organizes configuration files into logical sections, each controlling a distinct subsystem of the C/CUDA training and evaluation pipeline. 

- **`[base]`**: General execution settings including environment name, global random seed, CUDA graph enablement, and logging/checkpoint paths [config/default.ini:1-29]().
- **`[vec]`**: Vectorization parameters controlling total agent count, multi-buffering depth, CPU worker threads, and historical policy allocation [config/default.ini:30-41]().
- **`[selfplay]`**: Self-play policy pool configuration, opponent timeout steps, evaluation pool sizes, and bot ladder integration [config/default.ini:48-64]().
- **`[bot_eval]`**: Per-rung environment overrides for evaluating models against scripted bot ladders [config/default.ini:65-68]().
- **`[env]`**: Arbitrary keyword arguments passed directly to the environment's C binding function (`puf_init`) [config/default.ini:70-74]().
- **`[policy]`**: Neural network architecture dimensions such as hidden layer size and layer depth [config/default.ini:75-78]().
- **`[train]`**: Optimization hyperparameters including learning rate, discount factor ($\gamma$), GAE parameter ($\lambda$), clip coefficients, and entropy bonuses [config/default.ini:79-111]().
- **`[sweep]` and `[sweep.*]`**: Automated optimization configurations and distribution bounds for hyperparameter sweeps [config/default.ini:112-226]().

For a complete section-by-section breakdown of all keys and their runtime meanings, see [default.ini Reference](#3.1).

**Sources:** [config/default.ini:1-226]()

---

## Per-Environment Overrides and Sweep Spaces

Environment-specific configuration files customize default parameters for particular environments in the Ocean suite. For instance, `config/robocode.ini` adjusts agent counts, reward coefficients, domain randomization (`dr`), and bot ladder rungs [config/robocode.ini:1-41](), while `config/chess.ini` configures game-specific limits and transposition rules [config/chess.ini:1-30]().

Additionally, configuration files embed `[sweep.*]` sections that define search distributions (such as `uniform`, `log_normal`, `logit_normal`, and `uniform_pow2`) used by the Bayesian optimization engine to tune hyperparameters automatically.

For detailed examples of environment configuration files and sweep space definitions, see [Per-Environment Configs and Sweep Spaces](#3.2).

**Sources:** [config/robocode.ini:1-140](), [config/chess.ini:1-69]()

---

