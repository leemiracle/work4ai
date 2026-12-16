<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environments/__init__.py](environments/__init__.py)
- [utils.py](utils.py)

</details>



The `episodic-transformer-memory-ppo` repository supports a variety of environments ranging from simple vector-based control tasks to complex visual memory challenges. All environments are integrated into the training pipeline through a standardized interface, allowing the `PPOTrainer` and `Worker` systems to interact with them uniformly.

## Environment Interface

To be compatible with the codebase, any environment must implement a common interface. This ensures that the parallel `Worker` processes can execute steps and collect transitions regardless of the underlying task.

### Required Properties and Methods
*   **`observation_space`**: Defines the format of observations (Visual `Box` or Vector `Box`). [README.md:212-221]()
*   **`action_space`**: Supports `Discrete` or `MultiDiscrete` action spaces. [README.md:212-221]()
*   **`max_episode_steps`**: Defines the horizon of a single episode. [README.md:212-221]()
*   **`reset()`**: Resets the environment state and returns the initial observation. [README.md:212-221]()
*   **`step(action)`**: Executes an action and returns `(observation, reward, done, info)`. [README.md:212-221]()
*   **`render()`**: Visualizes the environment state (used primarily in `enjoy.py`). [README.md:212-221]()

### Environment Factory
The instantiation of these environments is centralized in `utils.py`. The `create_env` function uses the configuration's `type` and `name` keys to return the appropriate wrapped environment instance.

**Environment Selection Logic**
```mermaid
graph TD
    A["utils.create_env(config)"] --> B{"config['type']"}
    B -- "PocMemoryEnv" --> C["PocMemoryEnv"]
    B -- "CartPole / CartPoleMasked" --> D["CartPole"]
    B -- "Minigrid" --> E["Minigrid Wrapper"]
    B -- "MemoryGym Tasks" --> F["MemoryGymWrapper"]
```
Sources: [utils.py:11-31]()

---

## Supported Environment Families

### PocMemoryEnv and CartPole
These environments serve as baseline benchmarks for the agent. `PocMemoryEnv` is a 1D grid task specifically designed to test an agent's ability to remember a goal that becomes invisible (masked) after the first step. `CartPole` and its masked variant provide classic control challenges, where masking the velocity forces the agent to rely on temporal context (memory) to determine the pole's momentum.

For details, see [PocMemoryEnv and CartPole](#3.1).

### MiniGrid Environment
The MiniGrid integration uses a specialized wrapper to provide 3x84x84 visual observations. It simplifies the standard MiniGrid complexity by providing an egocentric 3x3 view of the agent's surroundings and reducing the action space to three essential movements: forward, rotate left, and rotate right. This environment is ideal for testing spatial memory in a discrete grid world.

For details, see [MiniGrid Environment](#3.2).

### MemoryGym Environments
MemoryGym provides high-fidelity 2D tasks specifically designed to challenge long-term episodic memory. The `MemoryGymWrapper` integrates several tasks including `MortarMayhem` (sequence memorization) and `MysteryPath` (path persistence). It handles the conversion of observations to the `CHW` format required by the visual CNN encoder and manages environment-specific seeds for reproducible training.

For details, see [MemoryGym Environments](#3.3).

---

## System Mapping

The following diagram bridges the high-level environment categories to their specific implementation classes and the factory function that manages them.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Factory Logic"
        U["utils.py"] -- "calls" --> CE["create_env()"]
    end

    subgraph "Environment Classes"
        CE -- "instantiates" --> P["PocMemoryEnv"]
        CE -- "instantiates" --> CP["CartPole"]
        CE -- "instantiates" --> MG["Minigrid"]
        CE -- "instantiates" --> MGW["MemoryGymWrapper"]
    end

    subgraph "Files"
        P --- F1["environments/poc_memory_env.py"]
        CP --- F2["environments/cartpole_env.py"]
        MG --- F3["environments/minigrid_env.py"]
        MGW --- F4["environments/memory_gym_env.py"]
    end
```

Sources: [utils.py:6-9](), [utils.py:11-31](), [README.md:10-21]()

---

