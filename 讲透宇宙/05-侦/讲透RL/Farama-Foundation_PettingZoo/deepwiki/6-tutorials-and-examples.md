<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/PettingZoo · page 6 Tutorials and Examples · fetched 2026-11-13 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/.gitignore](docs/.gitignore)
- [docs/404.md](docs/404.md)
- [docs/content/tutorials.md](docs/content/tutorials.md)
- [docs/tutorials/cleanrl/implementing_PPO.md](docs/tutorials/cleanrl/implementing_PPO.md)
- [docs/tutorials/cleanrl/index.md](docs/tutorials/cleanrl/index.md)
- [docs/tutorials/index.md](docs/tutorials/index.md)
- [docs/tutorials/rllib/holdem.md](docs/tutorials/rllib/holdem.md)
- [docs/tutorials/rllib/index.md](docs/tutorials/rllib/index.md)
- [docs/tutorials/rllib/pistonball.md](docs/tutorials/rllib/pistonball.md)
- [docs/tutorials/tianshou/advanced.md](docs/tutorials/tianshou/advanced.md)
- [docs/tutorials/tianshou/beginner.md](docs/tutorials/tianshou/beginner.md)
- [docs/tutorials/tianshou/intermediate.md](docs/tutorials/tianshou/intermediate.md)

</details>



This page provides a high-level overview of available tutorials and examples for learning and using PettingZoo in multi-agent reinforcement learning (MARL) pipelines. These educational resources demonstrate how to integrate PettingZoo environments with major reinforcement learning libraries, execute basic training workflows, and apply advanced MARligence techniques. 

As a parent page, this overview outlines the main tutorial categories. For detailed code walkthroughs, setup scripts, and architectural specifics, please refer to the child pages:
- [Basic Training Examples](#6.1) — Simple introductory training scripts using Tianshou basics and CleanRL PPO.
- [Integration with RL Libraries](#6.2) — Comprehensive framework integrations including Ray/RLlib, Tianshou, CleanRL, Stable-Baselines3, and LangChain.
- [Advanced Training Techniques](#6.3) — Advanced training strategies such as AgileRL MADDPG/MATD3, self-play curriculum learning, action masking, and evolved policies.

```mermaid
graph TD
    subgraph "Tutorial Categories"
        BASIC["6.1 Basic Training Examples"]
        INTEGRATION["6.2 Integration with RL Libraries"]
        ADVANCED["6.3 Advanced Training Techniques"]
    end

    subgraph "Frameworks & Tools"
        TIANSHOU["Tianshou"]
        CLEANRL["CleanRL"]
        RLLIB["Ray/RLlib"]
        SB3["Stable-Baselines3"]
        AGILERL["AgileRL"]
    end

    BASIC --> TIANSHOU
    BASIC --> CLEANRL
    
    INTEGRATION --> RLLIB
    INTEGRATION --> TIANSHOU
    INTEGRATION --> CLEANRL
    INTEGRATION --> SB3
    
    ADVANCED --> AGILERL
    ADVANCED --> SB3
```

Sources: [docs/tutorials/rllib/index.md:1-46](), [docs/tutorials/cleanrl/index.md:1-44](), [docs/tutorials/tianshou/beginner.md:1-23]()

---

## 6.1. Basic Training Examples

The basic training examples introduce newcomers to the mechanics of connecting PettingZoo environments with training loops. These scripts showcase minimal implementations—such as random policy rollouts in classic board games [docs/tutorials/tianshou/beginner.md:1-23]() and single-file PPO training on butterfly environments [docs/tutorials/cleanrl/implementing_PPO.md:1-21]().

For complete code examples, step-by-step instructions, and baseline configurations, see [Basic Training Examples](#6.1).

Sources: [docs/tutorials/tianshou/beginner.md:1-23](), [docs/tutorials/cleanrl/implementing_PPO.md:1-21]()

---

## 6.2. Integration with RL Libraries

PettingZoo environments can be seamlessly integrated with industry-standard RL libraries using wrappers and preprocessing utilities (such as SuperSuit). Tutorials cover distributed scaling with Ray/RLlib [docs/tutorials/rllib/index.md:1-46](), modular multi-agent abstractions in Tianshou [docs/tutorials/tianshou/intermediate.md:1-22](), and single-file research implementations in CleanRL [docs/tutorials/cleanrl/index.md:1-44]().

```mermaid
flowchart LR
    subgraph "PettingZoo Env"
        ENV["Raw Environment\n(AEC / Parallel)"]
    end
    subgraph "Preprocessing"
        SS["SuperSuit Wrappers\n(Color, Dtype, Resize)"]
    end
    subgraph "RL Frameworks"
        RLLIB_SYS["Ray/RLlib"]
        TIAN_SYS["Tianshou"]
        CLEAN_SYS["CleanRL"]
    end

    ENV --> SS
    SS --> RLLIB_SYS
    SS --> TIAN_SYS
    SS --> CLEAN_SYS
```

For detailed setup guides, framework-specific environment wrappers, and logging configurations, see [Integration with RL Libraries](#6.2).

Sources: [docs/tutorials/rllib/index.md:1-46](), [docs/tutorials/tianshou/intermediate.md:1-22](), [docs/tutorials/cleanrl/index.md:1-44]()

---

## 6.3. Advanced Training Techniques

For researchers and practitioners looking beyond standard reinforcement learning pipelines, advanced tutorials explore sophisticated MARL algorithms and curriculum design. These include multi-agent deep deterministic policy gradients (MADDPG/MATD3) via AgileRL, self-play curriculum learning for zero-sum board games, action-masked policy optimization, and evolutionary algorithms.

For advanced configuration files, hyperparameter tuning guides, and self-play scripts, see [Advanced Training Techniques](#6.3).

Sources: [docs/tutorials/tianshou/advanced.md:1-25]()

---

