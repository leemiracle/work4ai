<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 4 Utility Functions and Wrappers · fetched 2026-11-13 -->

# Utility Functions and Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/api/utils.md](docs/api/utils.md)
- [docs/api/wrappers.md](docs/api/wrappers.md)
- [docs/api/wrappers/pz_wrappers.md](docs/api/wrappers/pz_wrappers.md)
- [docs/api/wrappers/shimmy_wrappers.md](docs/api/wrappers/shimmy_wrappers.md)
- [docs/api/wrappers/supersuit_wrappers.md](docs/api/wrappers/supersuit_wrappers.md)
- [docs/content/environment_creation.md](docs/content/environment_creation.md)
- [pettingzoo/utils/agent_selector.py](pettingzoo/utils/agent_selector.py)
- [pettingzoo/utils/capture_stdout.py](pettingzoo/utils/capture_stdout.py)
- [pettingzoo/utils/wrappers/__init__.py](pettingzoo/utils/wrappers/__init__.py)
- [pettingzoo/utils/wrappers/clip_reward.py](pettingzoo/utils/wrappers/clip_reward.py)
- [pettingzoo/utils/wrappers/nan_zeros.py](pettingzoo/utils/wrappers/nan_zeros.py)
- [pettingzoo/utils/wrappers/pad_action_space.py](pettingzoo/utils/wrappers/pad_action_space.py)
- [pettingzoo/utils/wrappers/pad_observations.py](pettingzoo/utils/wrappers/pad_observations.py)
- [test/clip_reward_test.py](test/clip_reward_test.py)
- [test/nan_zeros_test.py](test/nan_zeros_test.py)
- [test/pad_action_space_test.py](test/pad_action_space_test.py)

</details>



This page provides an overview of the utilities and wrapper library shipped in `pettingzoo/utils`. These components are designed to enhance, validate, transform, and evaluate multi-agent environments, bridging core APIs with custom training logic. 

For detailed information, see the child pages:
- [Environment Wrappers](#4.1) — Core validation wrappers (`OrderEnforcingWrapper`, `TerminateIllegalWrapper`, `AssertOutOfBoundsWrapper`, `ClipOutOfBoundsWrapper`, `CaptureStdoutWrapper`), observation/action transforms, recording, and multi-episode wrappers.
- [Agent Selection and Management](#4.2) — `AgentSelector`, `agent_iter()`, agent lifecycle management (`possible_agents` vs `agents`), and dynamic agent creation/removal.
- [Observation and Action Spaces](#4.3) — Gymnasium space usage, action masks, state spaces, observation saving, and evaluation helpers like `random_demo()` and `average_total_reward()`.

## Overview of Utilities and Wrappers

```mermaid
graph TD
    subgraph "PettingZoo Utilities and Wrappers"
        wrappers["Environment Wrappers<br>pettingzoo/utils/wrappers"]
        agent_mgmt["Agent Management<br>AgentSelector"]
        env_eval["Environment Evaluation<br>random_demo, average_total_reward, save_observation"]
    end
    
    subgraph "Child Topics"
        c1["4.1 Environment Wrappers<br>Transforms & Validation"]
        c2["4.2 Agent Selection and Management<br>Agent Iteration & Lifecycle"]
        c3["4.3 Observation and Action Spaces<br>Gymnasium Spaces & Helpers"]
    end
    
    wrappers --> c1
    agent_mgmt --> c2
    env_eval --> c3
```

Sources: [pettingzoo/utils/wrappers/__init__.py:1-91](), [pettingzoo/utils/agent_selector.py:9-78]()

---

## 4.1 Environment Wrappers

PettingZoo provides base wrapper classes (`BaseWrapper` and `BaseParallelWrapper`) as well as a rich collection of transformation and validation wrappers. Wrappers allow users to modify environment behaviors cleanly without altering underlying game code.

For complete details on core validation wrappers, base classes, observation/action transform wrappers (such as padding, dtype conversion, reshaping, rescaling, color reduction, max observation, scaling actions, sticky actions, clipping rewards, and NaN-to-zero replacements), and recording/multi-episode wrappers, see [Environment Wrappers](#4.1).

Sources: [pettingzoo/utils/wrappers/__init__.py:1-91](), [docs/api/wrappers/pz_wrappers.md:1-160]()

---

## 4.2 Agent Selection and Management

Managing turn-taking order in Agent Environment Cycle (AEC) environments and tracking active versus possible agents is handled by built-in utilities like `AgentSelector` and standard iterator protocols (`agent_iter()`).

For details on how agent selection works internally, managing `possible_agents` versus `agents`, and patterns for dynamic agent creation and removal, see [Agent Selection and Management](#4.2).

Sources: [pettingzoo/utils/agent_selector.py:9-78](), [docs/content/environment_creation.md:75-112]()

---

## 4.3 Observation and Action Spaces

PettingZoo environments integrate tightly with Gymnasium spaces, supporting `Box`, `Discrete`, and composite structures. Helper utilities facilitate inspection, debugging, observation persistence, and baseline evaluation.

For details on Gymnasium space usage, action masks, state spaces, observation saving via `save_observation()`, and evaluation helpers (`random_demo()`, `average_total_reward()`), see [Observation and Action Spaces](#4.3).

Sources: [docs/api/utils.md:1-214](), [pettingzoo/utils/capture_stdout.py:5-30]()

---

