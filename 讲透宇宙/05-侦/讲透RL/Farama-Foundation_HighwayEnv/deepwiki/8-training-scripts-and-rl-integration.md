<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 8 Training Scripts and RL Integration · fetched 2026-11-13 -->

# Training Scripts and RL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/README.md](scripts/README.md)
- [scripts/highway_planning.ipynb](scripts/highway_planning.ipynb)
- [scripts/intersection_social_dqn.ipynb](scripts/intersection_social_dqn.ipynb)
- [scripts/sb3_highway_dqn.py](scripts/sb3_highway_dqn.py)
- [scripts/sb3_highway_dqn_cnn.py](scripts/sb3_highway_dqn_cnn.py)
- [scripts/sb3_highway_ppo.py](scripts/sb3_highway_ppo.py)
- [scripts/sb3_highway_ppo_transformer.py](scripts/sb3_highway_ppo_transformer.py)
- [scripts/sb3_racetracks_ppo.py](scripts/sb3_racetracks_ppo.py)
- [scripts/utils.py](scripts/utils.py)

</details>



This section provides an overview of the `scripts/` directory, which contains practical examples for training Reinforcement Learning (RL) agents, interactive tutorials, and validation benchmarks within the `highway-env` framework [scripts/README.md:1-37](). These scripts demonstrate integration with popular libraries like **Stable Baselines3 (SB3)** and the **rl-agents** research framework, covering algorithms such as DQN, PPO, and SAC, as well as specialized architectures like Social Attention, Hindsight Experience Replay (HER), and transformers [scripts/README.md:5-37]().

### RL Integration Ecosystem

The codebase is designed to be fully compatible with the Gymnasium API, allowing for seamless integration with external RL libraries. The following diagram illustrates how training scripts bridge the gap between environment definitions and agent implementations.

**Agent-Environment Interaction Flow**
```mermaid
graph TD
    subgraph "Training Scripts (scripts/)"
        SB3_DQN["sb3_highway_dqn.py"]
        SB3_PPO["sb3_highway_ppo.py"]
        Notebooks["Jupyter Notebooks"]
    end

    subgraph "External Libraries"
        SB3["Stable Baselines3"]
        RL_Agents["rl-agents"]
    end

    subgraph "highway-env Core"
        Gym_API["Gymnasium API"]
        Env["AbstractEnv Subclasses"]
    end

    SB3_DQN --> SB3
    SB3_PPO --> SB3
    Notebooks --> RL_Agents
    SB3 --> Gym_API
    RL_Agents --> Gym_API
    Gym_API --> Env
```
**Sources:** [scripts/sb3_highway_dqn.py:1-12](), [scripts/highway_planning.ipynb:27-30]()

---

### Stable Baselines3 Integration

The repository includes several standalone Python scripts that use **Stable Baselines3** to solve various driving tasks. These scripts serve as templates for defining models, setting up tensorboard logging, and implementing evaluation loops with video recording [scripts/sb3_highway_dqn.py:16-45]().

*   **DQN & PPO:** Basic implementations for `highway-fast-v0` using Multi-Layer Perceptrons (MLP) [scripts/sb3_highway_dqn.py:16-30](), [scripts/sb3_highway_ppo.py:19-30]().
*   **CNN Policies:** Example of using `GrayscaleObservation` to train a `CnnPolicy` directly from image data [scripts/sb3_highway_dqn_cnn.py:8-19]().
*   **Attention Mechanisms:** A specialized script for `EgoAttention` (Transformer-like) architectures that process the list of neighboring vehicles as a sequence [scripts/sb3_highway_ppo_transformer.py:112-126]().
*   **Continuous Control:** PPO implementation for the `racetrack-v0` environment [scripts/sb3_racetracks_ppo.py:16-27]().

For detailed configuration, model saving/loading patterns, and wrapper usage, see **[Stable Baselines3 Integration](#8.1)**.

**Sources:** [scripts/sb3_highway_dqn.py:35-42](), [scripts/sb3_highway_dqn_cnn.py:34-48](), [scripts/sb3_highway_ppo_transformer.py:166-187]()

---

### Jupyter Notebook Examples

The `scripts/` directory also hosts interactive notebooks that demonstrate advanced RL concepts and integration with the `rl-agents` library [scripts/README.md:1-37](). These notebooks are particularly useful for research-oriented workflows and Google Colab execution [scripts/README.md:1-37]().

| Notebook | Key Concept | Algorithm/Agent |
| :--- | :--- | :--- |
| `parking_her.ipynb` | Goal-conditioned RL | SB3 SAC + Hindsight Experience Replay [scripts/README.md:21-23]() |
| `highway_planning.ipynb` | Model-based planning | DeterministicPlannerAgent (OPD) [scripts/highway_planning.ipynb:59-65]() |
| `intersection_social_dqn.ipynb` | Social Attention | DQNAgent + Ego-Attention [scripts/intersection_social_dqn.ipynb:67-75]() |
| `parking_model_based.ipynb` | Dynamics Modeling | Model-based RL (Planning + Learning) [scripts/README.md:31-33]() |

For workflows involving goal-conditioned training, tree-search planning, and helper utilities from `scripts/utils.py`, see **[Jupyter Notebook Examples](#8.2)**.

**Sources:** [scripts/README.md:21-33](), [scripts/highway_planning.ipynb:59-65](), [scripts/intersection_social_dqn.ipynb:67-75]()

---

### Validation and Benchmark Scripts

In addition to training scripts and notebooks, the repository includes validation and regression testing utilities under `scripts/validate/` and `scripts/regression_test/`. These scripts are used to verify behavioral consistency across environment version updates and measure rendering performance (FPS benchmarking) [scripts/README.md:1-37]().

For details on neighbor detection comparisons, interpolation checks, and rendering performance benches, see **[Validation and Benchmark Scripts](#8.3)**.

**Sources:** [scripts/README.md:1-37]()

---

### Code Entity Mapping

The following diagram maps the training script components to the underlying codebase entities they manipulate.

**Training Script to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Script Components"
        Config["Config Dict"]
        Model["RL Model (DQN/PPO/SAC)"]
        Predict["model.predict()"]
    end

    subgraph "Code Entities"
        EnvClass["AbstractEnv"]
        ObsType["ObservationType"]
        ActType["ActionType"]
        Wrapper["RecordVideo / SubprocVecEnv"]
    end

    Config -- "defines" --> ObsType
    Config -- "defines" --> ActType
    Model -- "interacts with" --> EnvClass
    Predict -- "returns" --> ActType
    EnvClass -- "wrapped by" --> Wrapper
```
**Sources:** [scripts/sb3_highway_dqn.py:12-16](), [scripts/sb3_highway_dqn_cnn.py:11-19](), [scripts/sb3_highway_ppo.py:18-22]()

### Integration Patterns

Common patterns across these scripts include:
1.  **Environment Factory:** Using `gym.make` or `make_vec_env` to instantiate environments with specific `config` dictionaries [scripts/sb3_highway_dqn_cnn.py:8-22]().
2.  **Observation Customization:** Overriding default observations (e.g., to `GrayscaleObservation`) within the script to match policy requirements [scripts/sb3_highway_dqn_cnn.py:12-19]().
3.  **Visualization:** Using the `RecordVideo` wrapper and `env.render()` to generate MP4 files of agent performance [scripts/sb3_highway_dqn.py:40-55]().
4.  **Logging:** Integration with Tensorboard for monitoring training metrics like reward and loss [scripts/sb3_highway_dqn.py:29-30]().

**Sources:** [scripts/sb3_highway_dqn.py:29-44](), [scripts/sb3_highway_dqn_cnn.py:57-63](), [scripts/sb3_highway_ppo_transformer.py:11-13]()

---

