<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 7 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [pettingzoo/__init__.py](pettingzoo/__init__.py)
- [pettingzoo/utils/__init__.py](pettingzoo/utils/__init__.py)
- [pettingzoo/utils/conversions.py](pettingzoo/utils/conversions.py)
- [pettingzoo/utils/env.py](pettingzoo/utils/env.py)
- [pettingzoo/utils/env_logger.py](pettingzoo/utils/env_logger.py)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/assert_out_of_bounds.py](pettingzoo/utils/wrappers/assert_out_of_bounds.py)
- [pettingzoo/utils/wrappers/base.py](pettingzoo/utils/wrappers/base.py)
- [pettingzoo/utils/wrappers/base_parallel.py](pettingzoo/utils/wrappers/base_parallel.py)
- [pettingzoo/utils/wrappers/capture_stdout.py](pettingzoo/utils/wrappers/capture_stdout.py)
- [pettingzoo/utils/wrappers/clip_out_of_bounds.py](pettingzoo/utils/wrappers/clip_out_of_bounds.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/order_enforcing.py](pettingzoo/utils/wrappers/order_enforcing.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [pettingzoo/utils/wrappers/terminate_illegal.py](pettingzoo/utils/wrappers/terminate_illegal.py)
- [setup.py](setup.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)

</details>



This page provides precise technical definitions of core PettingZoo-specific terms, architectural patterns, abstractions, and ecosystem components. Each entry links to the corresponding code entities and implementation files in the codebase.

---

## 7.1. Core Architecture Terms

### AEC (Agent Environment Cycle)
A multi-agent reinforcement learning execution model where agents take turns sequentially rather than simultaneously [README.md:40](). Modeled via the `AECEnv` class [pettingzoo/utils/env.py:29-66](), AEC ensures that exactly one agent is active (`agent_selection`) at any given timestep, simplifying credit assignment and preventing simultaneous action conflicts.

### ParallelEnv (Parallel API)
An environment representation where all active agents take actions simultaneously at each timestep. Modeled via the `ParallelEnv` class [pettingzoo/utils/env.py](), the parallel environment step function accepts a dictionary mapping agent identifiers to actions and returns dictionaries for observations, rewards, terminations, truncations, and infos.

### agent_selection
An attribute of an `AECEnv` instance (`env.agent_selection`) that designates the exact agent identifier whose turn it is to submit an action via `env.step(action)` [pettingzoo/utils/env.py:65](). It is updated automatically during environment transitions.

### possible_agents vs agents
* `possible_agents`: A list containing all agent identifiers that *may* appear across an entire episode [pettingzoo/utils/env.py:38](). This list remains static throughout the lifetime of the environment instance.
* `agents`: A list containing the agent identifiers currently active in the environment [pettingzoo/utils/env.py:47](). Agents are removed from `agents` as they terminate, truncate, or complete their terminal cleanup steps.

```mermaid
title "Natural Language Space to Code Entity Space: AEC Execution"
graph TD
    A["AgentEnvironmentCycleModel"] --> B["AECEnvClass"]
    B --> C["agent_selectionField"]
    B --> D["agent_iterMethod"]
    B --> E["stepMethod"]
    
    classDef default stroke:#000,stroke-width:2px;
```
Sources: [pettingzoo/utils/env.py:29-66]()

---

## 7.2. Execution and Lifecycle Terms

### Dead Step (Vacuous Step)
A mandatory cleanup step where a terminated or truncated agent must take a `None` action [pettingzoo/utils/env.py:42-44](). This allows the environment internals (such as `_was_dead_step`) to safely remove the agent from the active `agents` list while preserving internal state consistency.

### action_mask
A boolean array or vector (often included within observation dictionaries or info dictionaries) specifying which actions are legal (`True`) or illegal (`False`) for an agent at the current timestep. Utilized heavily in board and card games alongside wrappers like `TerminateIllegalWrapper` [pettingzoo/utils/wrappers/terminate_illegal.py]().

### Version Suffixes
Strict versioning tags (e.g., `_v0`, `_v3`, `_v6`) appended to all environment identifiers (e.g., `classic/tictactoe-v3`) [README.md:69-72](). When changes are made to environment dynamics, reward functions, or observation spaces that impact learning reproducibility, the version number is incremented.

Sources: [pettingzoo/utils/env.py:38-47](), [pettingzoo/utils/wrappers/terminate_illegal.py]()

---

## 7.3. Ecosystem and Integration Terms

### raw_env (Unwrapped Environment)
The innermost base environment instance underlying any wrapper stack. Accessed via the `.unwrapped` property [pettingzoo/utils/wrappers/base.py:30](), it exposes the core environment methods and attributes without wrapper overhead.

### Wrappers
Reusable components that modify environment behavior, observations, or actions. 
* AEC wrappers inherit from `BaseWrapper` [pettingzoo/utils/wrappers/base.py:12]() and delegate execution to `self.env`.
* Parallel wrappers inherit from `BaseParallelWrapper` [pettingzoo/utils/wrappers/base_parallel.py:12]().
* Validation wrappers like `OrderEnforcingWrapper` ensure strict method-call ordering [pettingzoo/utils/wrappers/order_enforcing.py:20-30]().

### ALE (Arcade Learning Environment)
The underlying C++ framework (`arcade-learning-environment`) integrated into PettingZoo's Atari environment family to emulate Atari 2600 ROMs across multi-agent configurations.

### RLCard
An open-source toolkit for reinforcement learning in card games. PettingZoo integrates RLCard to power several classical card game environments (such as Leduc Hold'em and Blackjack variants) with built-in action masking.

### SuperSuit
An external companion library developed by the Farama Foundation that provides a comprehensive collection of pre-processing wrappers (e.g., frame stacking, observation normalization, resizing) designed to work seamlessly with PettingZoo and Gymnasium environments [README.md:65-68]().

```mermaid
title "Natural Language Space to Code Entity Space: Wrapper Architecture"
graph TD
    A["EnvironmentWrapperConcept"] --> B["BaseWrapperClass"]
    B --> C["OrderEnforcingWrapperClass"]
    B --> D["BaseParallelWrapperClass"]
    C --> E["unwrappedProperty"]
    D --> E
    
    classDef default stroke:#000,stroke-width:2px;
```
Sources: [README.md:65-68](), [pettingzoo/utils/wrappers/base.py:12-32](), [pettingzoo/utils/wrappers/order_enforcing.py:20-30](), [pettingzoo/utils/wrappers/base_parallel.py:12-15]()