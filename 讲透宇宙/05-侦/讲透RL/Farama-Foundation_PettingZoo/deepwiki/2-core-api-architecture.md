<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 2 Core API Architecture · fetched 2026-11-13 -->

# Core API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/aec.md](docs/api/aec.md)
- [docs/api/parallel.md](docs/api/parallel.md)
- [docs/content/basic_usage.md](docs/content/basic_usage.md)
- [docs/index.md](docs/index.md)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)

</details>



This page provides a high-level overview of the core API architecture in PettingZoo, focusing on the two fundamental environment types—Agent Environment Cycle (AEC) and Parallel—and how they interact through conversion utilities. For installation instructions, see [Installation Guide](#1.1). For basic usage examples, see [Basic Usage](#1.2).

## Overview of Core API Design

PettingZoo's core architecture revolves around two primary API patterns for multi-agent reinforcement learning (MARL) environments:
1. **Agent Environment Cycle (AEC)** — For sequential turn-based environments.
2. **Parallel** — For simultaneous-action environments.

These two environment types form the foundation upon which all PettingZoo environments are built, providing standardized interfaces for agent interactions and extending through robust wrapper hierarchies.

```mermaid
classDiagram
    class "AECEnv[AgentID, ObsType, ActionType]" {
        +agents: list[AgentID]
        +possible_agents: list[AgentID]
        +agent_selection: AgentID
        +rewards: dict[AgentID, float]
        +terminations: dict[AgentID, bool]
        +truncations: dict[AgentID, bool]
        +reset(seed, options) None
        +step(action) None
        +observe(agent) ObsType|None
        +last() tuple
        +agent_iter() AECIterable
    }
    
    class "ParallelEnv[AgentID, ObsType, ActionType]" {
        +agents: list[AgentID]
        +possible_agents: list[AgentID]
        +reset(seed, options) tuple
        +step(actions) tuple
        +render() Any
        +close() None
    }
    
    class "BaseWrapper" {
        -env: AECEnv
        +__getattr__(name) Any
        +unwrapped AECEnv
    }
    
    class "BaseParallelWrapper" {
        -env: ParallelEnv
        +__getattr__(name) Any
        +unwrapped ParallelEnv
    }
    
    "BaseWrapper" --|> "AECEnv[AgentID, ObsType, ActionType]"
    "BaseParallelWrapper" --|> "ParallelEnv[AgentID, ObsType, ActionType]"
```

Sources: [pettingzoo/utils/env.py:27-255](), [pettingzoo/utils/env.py:281-395](), [pettingzoo/utils/wrappers/base.py:11-57](), [pettingzoo/utils/wrappers/base_parallel.py:9-53]()

## 2.1. AEC (Agent Environment Cycle) API

The AEC (Agent Environment Cycle) API models environments sequentially where agents take turns acting. This design allows PettingZoo to represent any general multi-agent problem, including turn-based games, variable agent counts, and asymmetric information. 

For detailed information on `AECEnv` methods, `agent_selection`, dead steps, handling terminations/truncations, and cumulative rewards, see [AEC (Agent Environment Cycle) API](#2.1).

Sources: [pettingzoo/utils/env.py:27-193]()

## 2.2. Parallel API

The Parallel API provides an interface where all agents act simultaneously in each step. This model corresponds to Partially Observable Stochastic Games (POSGs) and is frequently preferred by algorithms that process multi-agent trajectories in vector or tensor form.

For a detailed explanation of `ParallelEnv`, simultaneous stepping, dict-based observations/rewards, and agent lifecycles, see [Parallel API](#2.2).

Sources: [pettingzoo/utils/env.py:281-395]()

## 2.3. Converting Between APIs

PettingZoo provides utility functions and wrappers to convert between AEC and Parallel environments, allowing users to select the most appropriate execution model for their algorithms.

For detailed usage and explanations of `aec_to_parallel`, `parallel_to_aec`, `turn_based_aec_to_parallel`, and when to use each, see [Converting Between APIs](#2.3).

```mermaid
graph TD
    subgraph "Conversion Functions"
        A2P["aec_to_parallel(aec_env)"]
        P2A["parallel_to_aec(par_env)"]
        T2P["turn_based_aec_to_parallel(aec_env)"]
    end
    
    subgraph "Wrapper Classes"
        A2PW["aec_to_parallel_wrapper"]
        P2AW["parallel_to_aec_wrapper"]
        T2PW["turn_based_aec_to_parallel_wrapper"]
        OEW["OrderEnforcingWrapper"]
    end
    
    A2P -- "Uses" --> A2PW
    P2A -- "Uses" --> P2AW
    P2A -- "Wraps with" --> OEW
    T2P -- "Uses" --> T2PW
    
    A2PW -- "Checks" --> META["metadata['is_parallelizable']"]
```

Sources: [pettingzoo/utils/conversions.py:44-75](), [pettingzoo/utils/conversions.py:105-233]()

---

