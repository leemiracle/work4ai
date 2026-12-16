<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 1 PettingZoo Overview · fetched 2026-11-13 -->

# PettingZoo Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [pettingzoo/__init__.py](pettingzoo/__init__.py)
- [pettingzoo/utils/__init__.py](pettingzoo/utils/__init__.py)
- [setup.py](setup.py)

</details>



PettingZoo is a Python library for conducting research in multi-agent reinforcement learning (MARL), functioning as a multi-agent counterpart to [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) [README.md:7-7](). It provides a standardized API and registration system for managing cooperative, competitive, and mixed-sum multi-agent environments [docs/index.md:65-75]().

For detailed installation instructions for environment families, see [Installation Guide](#1.1). For quick start guides on running simulation loops, see [Basic Usage](#1.2), and for internal registry mechanisms, see [Environment Registry and make()](#1.3).

## System Architecture & Core Concepts

PettingZoo decouples environment specification from execution via registration modules and two foundational environment interface classes: `AECEnv` and `ParallelEnv` [pettingzoo/__init__.py:5-14](). 

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 --> sub1

    A["Environment Initialization"] --> B["pettingzoo.make"]
    B --> C["pettingzoo.env_registry.registration.aec_registry"]
    B --> D["pettingzoo.env_registry.registration.parallel_registry"]
    
    C --> E["pettingzoo.utils.env.AECEnv"]
    D --> F["pettingzoo.utils.env.ParallelEnv"]

    E --> G["Sequential Agent Cycle Loop"]
    F --> H["Parallel Simultaneous Step Loop"]
```
*Figure 1: Architecture mapping high-level MARL concepts to entrypoints (`make`), registries (`aec_registry`, `parallel_registry`), and core classes (`AECEnv`, `ParallelEnv`).*

Sources: [pettingzoo/__init__.py:5-14](), [README.md:40-70]()

## Installation Guide (1.1)

PettingZoo supports modular installation groups corresponding to different environment families (such as `atari`, `classic`, `butterfly`, `sisl`, and `testing`) [README.md:20-27](). Because certain environment dependencies have complex native library requirements, users can install specific subsets or the entire collection via pip extras [README.md:20-28]().

For detailed instructions on dependency management, platform compatibility, and troubleshooting, see [Installation Guide](#1.1).

Sources: [README.md:20-28](), [docs/content/basic_usage.md:6-15]()

## Basic Usage (1.2)

Environments are instantiated using `make()` and iterated through either sequential agent loops (`agent_iter()` and `last()`) or parallel dictionaries [README.md:42-57](), [docs/api/parallel.md:27-36]().

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 --> sub1

    A["Environment Setup"] --> B["pettingzoo.make()"]
    B --> C["Reset Environment"] --> D["env.reset()"]
    D --> E["Iterate Agents"] --> F["env.agent_iter()"]
    F --> G["Fetch Agent State & Reward"] --> H["env.last()"]
    H --> I["Submit Action"] --> J["env.step()"]
```
*Figure 2: Basic interaction workflow linking high-level execution steps to methods like `env.reset()`, `env.agent_iter()`, `env.last()`, and `env.step()`.*

For complete code examples, configuration parameters, and action masking integration, see [Basic Usage](#1.2).

Sources: [README.md:42-57](), [docs/content/basic_usage.md:16-144]()

## Environment Registry and make()

Environment specs and module mappings are managed by the registry package located in `pettingzoo.env_registry.registration` [pettingzoo/__init__.py:5-13](). Functions such as `register()`, `spec()`, and `pprint_registry` allow dynamic registration of custom or third-party environments into `aec_registry` and `parallel_registry` [pettingzoo/__init__.py:5-13](), [docs/content/basic_usage.md:34-51]().

For detailed mechanics of environment lookup, versioning suffixes, and registry inspection, see [Environment Registry and make()](#1.3).

Sources: [pettingzoo/__init__.py:5-13](), [docs/content/basic_usage.md:34-51]()

---

