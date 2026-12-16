<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 7 Research Components · fetched 2026-12-07 -->

# Research Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/research/__init__.py](btgym/research/__init__.py)
- [setup.py](setup.py)

</details>



The `btgym.research` package is an **experimental RnD-grade subpackage** that lives alongside the core BTgym library. It contains forward-looking research directions: model-based trading strategies, advanced meta-learning algorithms, and strategy generations that explore more sophisticated observation preprocessing and training regimes. None of the code in this package should be treated as stable — it is explicitly excluded from the installed package distribution.

> **Scope of this document:** This page provides an overview of the `btgym/research/` directory, its status, internal organization, and the high-level research directions it contains. Detailed documentation of each subsystem is covered in child pages: for model-based data feeds and stochastic process models, see [Model-Based Components](#7.1). For algorithm extensions such as GuidedAAC and AMLDG, see [Advanced Algorithm Research](#7.2).

---

## Status and Stability

The `btgym/research/__init__.py` file opens with an explicit disclaimer:

[btgym/research/__init__.py:1-6]()

```
# This package contains RnD-grade code.
# Can be unstable, buggy, poor performing and generally is subject to change.
```

Reflecting this, `setup.py` explicitly excludes `btgym.research` from the distribution package list:

[setup.py:22-23]()

```python
packages = list(filter(lambda p: not p.startswith('btgym.research'), packages)) # removing due to syntax errors
```

This means `btgym.research` must be used directly from a cloned repository and is not installable via `pip install btgym`. Users of this package must clone the repo and import from the local checkout.

Sources: [btgym/research/__init__.py:1-6](), [setup.py:22-23]()

---

## Position in the Overall Architecture

The research package is layered on top of the stable core systems. It consumes and extends core components without modifying them.

**Research Components package dependency diagram:**

```mermaid
graph TD
  core_env["btgym.envs (BTgymEnv, PortfolioEnv)"]
  core_data["btgym.datafeed (BTgymDataDomain, BTgymMultiData)"]
  core_algo["btgym.algorithms (BaseAAC, BaseAacPolicy)"]
  core_strat["btgym.strategy (BTgymBaseStrategy)"]

  research["btgym.research (RnD package)"]

  model_based["btgym.research.model_based"]
  strat_gens["btgym.research.strategy_gen_5\nbtgym.research.strategy_gen_6"]
  guided["btgym.research.GuidedAAC\nbVAENA3C"]
  amldg["btgym.research.AMLDG"]
  ou_eval["btgym.research.ou_params_space_eval"]

  core_data --> research
  core_algo --> research
  core_strat --> research
  core_env --> research

  research --> model_based
  research --> strat_gens
  research --> guided
  research --> amldg
  research --> ou_eval
```

Sources: [README.md:241-248](), [setup.py:22-23]()

---

## Research Directions Overview

The research package covers three broad directions, each building on different parts of the core library.

| Direction | Subpackage(s) | Extends | Wiki Page |
|---|---|---|---|
| Model-based trading | `model_based`, `ou_params_space_eval` | `btgym.datafeed.synthetic`, `BTgymBaseStrategy` | [7.1](#7.1) |
| Strategy generations | `strategy_gen_5`, `strategy_gen_6` | `BTgymBaseStrategy`, data feeds | [7.1.3](#7.1.3) |
| Guided policy search | `GuidedAAC`, `bVAENA3C`, `GuidedPolicy_0_0` | `BaseAAC`, `BaseAacPolicy` | [7.2.1](#7.2.1) |
| Meta-learning | `AMLDG`, `MetaSubPolicy` | `BaseAAC`, data domain hierarchy | [7.2.2](#7.2.2) |

Sources: [README.md:200-248]()

---

## Research Direction 1: Model-Based Components

This direction introduces explicit probabilistic models of asset price dynamics (primarily Ornstein-Uhlenbeck processes) and uses them to generate synthetic training data and as additional inputs to trading policies. The goal is to reduce the amount of real historical data required by generating statistically faithful synthetic episodes.

Key sub-components (detailed in [7.1](#7.1)):

- **Stochastic process models** — `OUProcess`, `BivariateTSModel`, incremental statistics estimators, SSA (Singular Spectrum Analysis). See [7.1.1](#7.1.1).
- **Model-based data feeds** — `BivariateGenerator`, `BivariateDataSet` produce synthetic OHLC data for training alongside real test data. See [7.1.2](#7.1.2).
- **Pairs trading strategies and OUpAAC** — `PairSpreadStrategy_0`, `PairSpreadStrategy_1`, the `OUpAAC` framework. See [7.1.3](#7.1.3).
- **Parameter space evaluation** — `ou_params_space_eval` subpackage for exploring OU process hyperparameter sensitivity.

From the README, the model-based approach went through several development milestones:

> _11.12.2018:_ "combined model-based/model-free approach package in early development stage is added to `btgym.research`"
> _18.01.2019:_ "data model classes are under active development: common statistics incremental estimator classes, incremental Singular Spectrum Analysis, two-factor state-space model for a pair of asset prices"

Sources: [README.md:218-236]()

---

## Research Direction 2: Advanced Algorithm Research

This direction extends `BaseAAC` (see [5.1](#5.1)) with two major ideas:

### Guided Policy Search (GuidedAAC)

`GuidedAAC` adds an **expert imitation loss** alongside the standard RL loss. A teacher policy provides action labels, and a `guided_lambda` weight is annealed over `guided_decay_steps`, transitioning from imitation to pure RL over the course of training. Extensions include:

- `VerboseGuidedAAC` — additional logging
- `GuidedPolicy_0_0` — a compatible policy network variant
- `bVAENA3C` — beta-VAE state encoder combined with RL² style meta-learning context resets

See [7.2.1](#7.2.1) for full details.

### Meta-Learning: AMLDG

`AMLDG` (Asynchronous Meta-Learning for Domain Generalization) implements a meta-training loop where gradient updates computed on meta-train episodes are evaluated against held-out meta-test episodes before being applied. Components include:

- `SubAAC` — inner-loop training unit
- `MetaSubPolicy` — handles hyperparameter adaptation
- `trial_source_target_cycle` — manages the alternating meta-train/meta-test episode schedule

See [7.2.2](#7.2.2) for full details.

Sources: [README.md:200-202](), [README.md:290-293]()

---

## Strategy Generation Subpackages

The research package also contains progressive generations of trading strategies, labeled `strategy_gen_5` and `strategy_gen_6`. These are not algorithm variants but rather `BTgymBaseStrategy` subclasses that experiment with more sophisticated observation construction and preprocessing:

| Generation | Notable Features |
|---|---|
| `strategy_gen_5` | Parameter-free signal preprocessing, efficient feature normalization |
| `strategy_gen_6` | SSA decomposition of market data, data model state as policy input, variance-based normalization for broker statistics |

From the README:

> _17.11.2018:_ "new `btgym.research.strategy_gen_5` subpackage: efficient parameter-free signal preprocessing implemented"
> _18.01.2019:_ "`strategy_gen_6` data handling and pre-processing has been redesigned: market data SSA decomposition; data model state as additional input to policy"

Sources: [README.md:243-236]()

---

## Component Interaction Overview

The following diagram maps the research package's internal components to the core library interfaces they depend on.

**Research package: class-to-core-interface mapping:**

```mermaid
graph LR
  subgraph "btgym.research.model_based"
    OUProcess["OUProcess"]
    BivariateTSModel["BivariateTSModel"]
    BivariateGenerator["BivariateGenerator"]
    PairSpreadStrategy["PairSpreadStrategy_0/1"]
    OUpAAC["OUpAAC"]
  end

  subgraph "btgym.research (algorithms)"
    GuidedAAC["GuidedAAC"]
    bVAENA3C["bVAENA3C"]
    AMLDG["AMLDG"]
    SubAAC["SubAAC"]
  end

  subgraph "btgym.research (strategies)"
    StratGen5["strategy_gen_5"]
    StratGen6["strategy_gen_6"]
  end

  BaseAAC["btgym.algorithms.BaseAAC"]
  BaseAacPolicy["btgym.algorithms.BaseAacPolicy"]
  BTgymBaseStrategy["btgym.strategy.BTgymBaseStrategy"]
  BTgymMultiData["btgym.datafeed.BTgymMultiData"]
  SyntheticData["btgym.datafeed.synthetic"]

  OUProcess --> BivariateGenerator
  BivariateTSModel --> BivariateGenerator
  BivariateGenerator --> SyntheticData
  PairSpreadStrategy --> BTgymBaseStrategy
  OUpAAC --> GuidedAAC

  GuidedAAC --> BaseAAC
  bVAENA3C --> GuidedAAC
  AMLDG --> BaseAAC
  SubAAC --> AMLDG

  StratGen5 --> BTgymBaseStrategy
  StratGen6 --> BTgymBaseStrategy
  StratGen6 --> BivariateTSModel

  GuidedAAC --> BaseAacPolicy
  AMLDG --> BTgymMultiData
```

Sources: [README.md:200-248](), [btgym/research/__init__.py:1-6]()

---

## Roadmap Context

Several items on the project roadmap directly correspond to work housed in `btgym.research`:

| Roadmap Item | Status | Research Component |
|---|---|---|
| `RL^2 / MAML / DARLA adaptations` | In progress | `AMLDG`, `policy_rl2` |
| `learning from demonstrations` | Partially done | `GuidedAAC` |
| `risk-sensitive agents` | Not started | — |
| `multiple instruments trading` | Done (in core) | `strategy_gen_5/6` consume it |

Sources: [README.md:200-208]()

---

## Using Research Code

Because `btgym.research` is excluded from installed packages, it must be imported from a local clone:

```bash
git clone https://github.com/Kismuz/btgym.git
cd btgym
pip install -e .
```

After this, Python can import from `btgym.research` directly since the package is installed in editable mode and the source directory is on the path — even though `setup.py` does not register the subpackage.

> **Warning:** Syntax errors may exist in parts of `btgym.research`. The `setup.py` comment "removing due to syntax errors" confirms this. Import individual submodules with care and verify compatibility before use.

Sources: [setup.py:22-23](), [README.md:58-75]()

---

