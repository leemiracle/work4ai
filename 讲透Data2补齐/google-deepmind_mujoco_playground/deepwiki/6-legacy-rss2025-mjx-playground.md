<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 6 Legacy RSS2025 MJX Playground · fetched 2026-11-22 -->

# Legacy RSS2025 MJX Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/docs/index.rst](mujoco_playground/docs/index.rst)
- [mujoco_playground/docs/sim2real.rst](mujoco_playground/docs/sim2real.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)

</details>



This page provides an overview of the frozen `rss2025/` snapshot in the repository [README.md:52-54](). This snapshot preserves the original release of MuJoCo Playground presented at RSS 2025, featuring a JAX-native environment suite powered by MuJoCo MJX and trained using the Brax reinforcement learning stack. While active development has migrated to the PyTorch and MuJoCo Warp framework (`reaf-sim`), the legacy snapshot remains fully functional for reproducibility and JAX-based research.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LS["Legacy RSS2025 Snapshot"]
        LE["Legacy Environment Suite"]
        LT["Legacy Training Stack"]
    end

    subgraph CodeSpace["Code Entity Space"]
        RS["rss2025/"]
        RM["rss2025/mujoco_playground"]
        RL["rss2025/learning"]
    end

    LS --> RS
    LE --> RM
    LT --> RL

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 1: Association between high-level legacy concepts and code entities in the `rss2025/` directory.*

**Sources:** [README.md:52-54]()

---

## 6.1. Legacy Environment Collections

The legacy snapshot encapsulates a wide array of simulation environments ported to MuJoCo MJX. These include classic control benchmarks from the `dm_control_suite`, diverse quadruped and bipedal locomotion models (such as Unitree Go1, Boston Dynamics Spot, Berkeley Humanoid, Unitree G1, Unitree H1, and Unitree T1), and complex manipulation platforms like the Leap Hand, Franka Panda, and ALOHA systems [README.md:52-54](). Each environment inherits from the core `MjxEnv` base class, providing batched GPU simulation, vectorized state representations, and automated environment registration.

For comprehensive details on environment configurations, physics properties, and sensor definitions, see [Legacy Environment Collections](#6.1).

**Sources:** [README.md:52-54]()

---

## 6.2. Legacy JAX/Brax Training and Notebooks

Training within the `rss2025/` snapshot relies on JAX-accelerated algorithms provided by Brax, located under `rss2025/learning` [README.md:52-54](). This stack includes optimized PPO and SAC training scripts, preset hyperparameter configurations, support for vision-based RL pipelines, and interactive tutorial Jupyter notebooks designed to demonstrate rapid prototyping and GPU-parallelized rollout generation.

```mermaid
graph LR
    subgraph "Legacy JAX Pipeline"
        ENV["rss2025/mujoco_playground/_src/mjx_env.py"]
        REG["rss2025/mujoco_playground/_src/registry.py"]
        BRAX["rss2025/learning/"]
    end

    ENV --> REG
    REG --> BRAX

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 2: Workflow from legacy environment definition to JAX/Brax training routines.*

For detailed information on training scripts, configuration presets, and running notebooks, see [Legacy JAX/Brax Training and Notebooks](#6.2).

**Sources:** [README.md:52-54]()

---

