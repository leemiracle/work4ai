<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 4 Simulation and Execution · fetched 2026-11-13 -->

# Simulation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grid2op/Environment/maskedEnvironment.py](grid2op/Environment/maskedEnvironment.py)
- [grid2op/Environment/multiMixEnv.py](grid2op/Environment/multiMixEnv.py)
- [grid2op/Environment/timedOutEnv.py](grid2op/Environment/timedOutEnv.py)
- [grid2op/Episode/CompactEpisodeData.py](grid2op/Episode/CompactEpisodeData.py)
- [grid2op/Episode/EpisodeData.py](grid2op/Episode/EpisodeData.py)
- [grid2op/MakeEnv/Make.py](grid2op/MakeEnv/Make.py)
- [grid2op/MakeEnv/MakeFromPath.py](grid2op/MakeEnv/MakeFromPath.py)
- [grid2op/Observation/serializableObservationSpace.py](grid2op/Observation/serializableObservationSpace.py)
- [grid2op/Runner/aux_fun.py](grid2op/Runner/aux_fun.py)
- [grid2op/Runner/runner.py](grid2op/Runner/runner.py)
- [grid2op/tests/test_ChronicsHandler.py](grid2op/tests/test_ChronicsHandler.py)
- [grid2op/tests/test_CompactEpisodeData.py](grid2op/tests/test_CompactEpisodeData.py)
- [grid2op/tests/test_EpisodeData.py](grid2op/tests/test_EpisodeData.py)
- [grid2op/tests/test_Runner.py](grid2op/tests/test_Runner.py)
- [grid2op/tests/test_generate_classes.py](grid2op/tests/test_generate_classes.py)

</details>



This page covers the systems responsible for running power grid simulations, executing episodes, and managing simulation results in Grid2Op. These systems orchestrate the interaction between agents and environments, handle data storage, and provide both single-episode and batch execution capabilities.

For information about creating and configuring environments, see [Core Environment System](#3). For details about integrating with RL frameworks, see [RL Framework Integration](#5).

## Core Simulation Architecture

The simulation and execution system in Grid2Op is built around several key components that work together to orchestrate power grid simulations.

```mermaid
graph TB
    subgraph "Simulation Control"
        RUNNER["Runner<br/>Main Orchestrator"]
        AUX_RUN["_aux_run_one_episode()<br/>Episode Execution"]
        AUX_PAR["_aux_one_process_parrallel()<br/>Parallel Helper"]
    end
    
    subgraph "Environment Management"
        MAKE["grid2op.make()<br/>Environment Factory"]
        ENV["Environment<br/>Grid Simulation"]
        MULTIMIX["MultiMixEnvironment<br/>Multi-Scenario"]
        TIMEDOUT["TimedOutEnvironment<br/>Time Constraints"]
        MASKED["MaskedEnvironment<br/>Line Masking"]
    end
    
    subgraph "Episode Storage"
        EPISODE["EpisodeData<br/>Standard Storage"]
        COMPACT["CompactEpisodeData<br/>Efficient Storage"]
        DISK["Disk Storage<br/>.npz/.json files"]
    end
    
    subgraph "Execution Modes"
        SEQ["_run_sequential()<br/>Single Process"]
        PAR["_run_parrallel()<br/>Multi Process"]
        BATCH["run()<br/>Batch Execution"]
    end
    
    RUNNER --> AUX_RUN
    RUNNER --> SEQ
    RUNNER --> PAR
    PAR --> AUX_PAR
    AUX_PAR --> AUX_RUN
    
    MAKE --> ENV
    MAKE --> MULTIMIX
    ENV --> TIMEDOUT
    ENV --> MASKED
    
    AUX_RUN --> ENV
    AUX_RUN --> EPISODE
    AUX_RUN --> COMPACT
    EPISODE --> DISK
    COMPACT --> DISK
    
    SEQ --> BATCH
    PAR --> BATCH
    
    style RUNNER fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style AUX_RUN fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style ENV fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Runner/runner.py:62-1158](), [grid2op/Runner/aux_fun.py:40-103](), [grid2op/MakeEnv/Make.py:287-557]()

## Episode Execution Flow

The core simulation loop follows a well-defined pattern that handles agent-environment interaction, data collection, and state management.

```mermaid
graph TB
    subgraph "Episode Initialization"
        RESET["env.reset()"]
        SEED["Agent/Env Seeding"]
        INIT_OBS["Initial Observation"]
        ALLOC["Memory Allocation"]
    end
    
    subgraph "Step Loop"
        GET_ACT["agent.act(obs, reward)"]
        ENV_STEP["env.step(action)"]
        STORE_DATA["Store Episode Data"]
        CHECK_DONE["Check Done/Max Iter"]
    end
    
    subgraph "Data Management"
        ACTIONS["actions[t] = action"]
        OBS["observations[t+1] = obs"]
        REWARDS["rewards[t] = reward"]
        ENV_ACTS["env_actions[t] = env_action"]
        TIMES["times[t] = duration"]
        LEGAL["legal[t] = action_legal"]
    end
    
    subgraph "Episode Completion"
        EPISODE_DATA["EpisodeData Creation"]
        SAVE_DISK["Save to Disk"]
        RETURN_STATS["Return Statistics"]
    end
    
    RESET --> SEED
    SEED --> INIT_OBS
    INIT_OBS --> ALLOC
    ALLOC --> GET_ACT
    
    GET_ACT --> ENV_STEP
    ENV_STEP --> STORE_DATA
    STORE_DATA --> CHECK_DONE
    CHECK_DONE -->|Continue| GET_ACT
    CHECK_DONE -->|Done| EPISODE_DATA
    
    STORE_DATA --> ACTIONS
    STORE_DATA --> OBS
    STORE_DATA --> REWARDS
    STORE_DATA --> ENV_ACTS
    STORE_DATA --> TIMES
    STORE_DATA --> LEGAL
    
    EPISODE_DATA --> SAVE_DISK
    SAVE_DISK --> RETURN_STATS
    
    style GET_ACT fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style ENV_STEP fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style STORE_DATA fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [grid2op/Runner/aux_fun.py:106-350](), [grid2op/Episode/EpisodeData.py:166-339]()

## Runner System Architecture

The `Runner` class serves as the main orchestrator for simulation execution, providing both high-level interfaces and low-level control over simulation parameters.

```mermaid
graph TB
    subgraph "Runner Core"
        RUNNER_INIT["Runner.__init__()<br/>Setup Configuration"]
        RUN_METHOD["run()<br/>Main Entry Point"]
        RUN_ONE["run_one_episode()<br/>Single Episode"]
    end
    
    subgraph "Execution Strategies"
        RUN_SEQ["_run_sequential()<br/>Single Thread"]
        RUN_PAR["_run_parrallel()<br/>Multi Thread"]
        NEW_ENV["_new_env()<br/>Environment Factory"]
    end
    
    subgraph "Configuration"
        PARAMS["parameters: Parameters"]
        BACKEND["backendClass: Backend"]
        AGENT["agentClass/agentInstance"]
        CHRONICS["chronics_handler"]
        SPACES["action/observation spaces"]
    end
    
    subgraph "Results"
        STATS["Episode Statistics"]
        EPISODE_DATA["Detailed Episode Data"]
        PATHS["File Paths"]
    end
    
    RUNNER_INIT --> PARAMS
    RUNNER_INIT --> BACKEND
    RUNNER_INIT --> AGENT
    RUNNER_INIT --> CHRONICS
    RUNNER_INIT --> SPACES
    
    RUN_METHOD --> RUN_SEQ
    RUN_METHOD --> RUN_PAR
    RUN_ONE --> NEW_ENV
    RUN_SEQ --> RUN_ONE
    RUN_PAR --> RUN_ONE
    
    RUN_ONE --> STATS
    RUN_ONE --> EPISODE_DATA
    RUN_ONE --> PATHS
    
    style RUNNER_INIT fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style RUN_METHOD fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style NEW_ENV fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Runner/runner.py:351-768](), [grid2op/Runner/runner.py:810-1028]()

## Episode Data Storage

Grid2Op provides two main approaches for storing episode data, each optimized for different use cases.

| Storage Type | Class | Use Case | Storage Format | Memory Efficiency |
|--------------|--------|----------|----------------|-------------------|
| Standard | `EpisodeData` | Analysis & Debugging | Individual .npz files | Moderate |
| Compact | `CompactEpisodeData` | Large-scale Training | Single .npz archive | High |

```mermaid
graph TB
    subgraph "Episode Data Types"
        EPISODE["EpisodeData<br/>Standard Format"]
        COMPACT["CompactEpisodeData<br/>Compact Format"]
    end
    
    subgraph "Data Components"
        ACTIONS["actions: Action vectors"]
        OBS["observations: Observation vectors"]
        REWARDS["rewards: Reward values"]
        ENV_ACTS["env_actions: Environment modifications"]
        ATTACKS["attacks: Opponent actions"]
        META["meta: Episode metadata"]
        TIMES["times: Execution timings"]
        LEGAL["legal/ambiguous: Action validity"]
    end
    
    subgraph "Storage Backend"
        NPZ["NumPy .npz Archives"]
        JSON["JSON Metadata"]
        DISK["Disk Storage"]
    end
    
    subgraph "Access Methods"
        FROM_DISK["from_disk()<br/>Load from storage"]
        TO_DISK["to_disk()<br/>Save to storage"]
        LIST_EP["list_episode()<br/>Discover episodes"]
    end
    
    EPISODE --> ACTIONS
    EPISODE --> OBS
    EPISODE --> REWARDS
    EPISODE --> ENV_ACTS
    EPISODE --> ATTACKS
    EPISODE --> META
    EPISODE --> TIMES
    EPISODE --> LEGAL
    
    COMPACT --> ACTIONS
    COMPACT --> OBS
    COMPACT --> REWARDS
    COMPACT --> ENV_ACTS
    COMPACT --> ATTACKS
    COMPACT --> META
    COMPACT --> TIMES
    COMPACT --> LEGAL
    
    ACTIONS --> NPZ
    OBS --> NPZ
    REWARDS --> NPZ
    META --> JSON
    
    NPZ --> DISK
    JSON --> DISK
    
    DISK --> FROM_DISK
    TO_DISK --> DISK
    LIST_EP --> DISK
    
    style EPISODE fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style COMPACT fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style NPZ fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Episode/EpisodeData.py:29-131](), [grid2op/Episode/CompactEpisodeData.py:16-79]()

## Advanced Execution Scenarios

Grid2Op supports several specialized environment types that extend the basic simulation capabilities for specific research and operational scenarios.

### MultiMixEnvironment

The `MultiMixEnvironment` enables training across multiple environment configurations, each representing different operational scenarios or grid topologies.

```mermaid
graph TB
    subgraph "MultiMix Structure"
        MULTIMIX["MultiMixEnvironment<br/>Container"]
        MIX1["Mix 1<br/>Environment A"]
        MIX2["Mix 2<br/>Environment B"] 
        MIX3["Mix N<br/>Environment N"]
    end
    
    subgraph "Mix Selection"
        CURRENT["current_env<br/>Active Mix"]
        INDEX["env_index<br/>Current Index"]
        ITERATOR["__iter__()<br/>Mix Iterator"]
        GETITEM["__getitem__()<br/>Direct Access"]
    end
    
    subgraph "Shared Components"
        GRID["GridObjects<br/>Shared Grid Structure"]
        SPACES["Action/Observation Spaces"]
        BACKEND["Backend Configuration"]
    end
    
    MULTIMIX --> MIX1
    MULTIMIX --> MIX2
    MULTIMIX --> MIX3
    
    MULTIMIX --> CURRENT
    MULTIMIX --> INDEX
    MULTIMIX --> ITERATOR
    MULTIMIX --> GETITEM
    
    MIX1 --> GRID
    MIX2 --> GRID
    MIX3 --> GRID
    
    GRID --> SPACES
    GRID --> BACKEND
    
    style MULTIMIX fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style CURRENT fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [grid2op/Environment/multiMixEnv.py:76-552]()

### Specialized Environment Wrappers

Grid2Op provides environment wrappers that modify simulation behavior for specific research scenarios.

| Environment Type | Class | Purpose | Key Features |
|------------------|--------|---------|--------------|
| Timed | `TimedOutEnvironment` | Real-time constraints | Automatic do-nothing actions on timeout |
| Masked | `MaskedEnvironment` | Line protection | Prevents disconnection of specified lines |

```mermaid
graph TB
    subgraph "Base Environment"
        BASE["Environment<br/>Core Simulation"]
    end
    
    subgraph "Timing Wrapper"
        TIMED["TimedOutEnvironment<br/>Time Constraints"]
        TIMEOUT["time_out_ms<br/>Action Timeout"]
        DN_ACTS["Do-Nothing Actions<br/>On Timeout"]
    end
    
    subgraph "Masking Wrapper"
        MASKED["MaskedEnvironment<br/>Line Protection"]
        MASK["lines_of_interest<br/>Protected Lines"]
        INF_LIMITS["Infinite Thermal Limits<br/>For Masked Lines"]
    end
    
    BASE --> TIMED
    BASE --> MASKED
    
    TIMED --> TIMEOUT
    TIMED --> DN_ACTS
    
    MASKED --> MASK
    MASKED --> INF_LIMITS
    
    style BASE fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    style TIMED fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style MASKED fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [grid2op/Environment/timedOutEnv.py:22-95](), [grid2op/Environment/maskedEnvironment.py:21-127]()

## Parallel Execution and Batch Processing

The Runner supports both sequential and parallel execution modes for large-scale experiments and batch processing.

```mermaid
graph TB
    subgraph "Execution Control"
        RUN["runner.run()<br/>Main Interface"]
        NB_PROC["nb_process<br/>Process Count"]
        NB_EP["nb_episode<br/>Episode Count"]
    end
    
    subgraph "Sequential Mode"
        SEQ["_run_sequential()<br/>Single Process"]
        SEQ_LOOP["Episode Loop<br/>One by One"]
    end
    
    subgraph "Parallel Mode"
        PAR["_run_parrallel()<br/>Multi Process"]
        POOL["Pool(nb_process)<br/>Process Pool"]
        WORKER["_aux_one_process_parrallel()<br/>Worker Function"]
        EPISODE_SPLIT["Episode Distribution<br/>Across Workers"]
    end
    
    subgraph "Process Coordination"
        SEEDS["env_seeds/agent_seeds<br/>Reproducibility"]
        PARAMS["Parameter Copying<br/>Per Process"]
        RESULTS["Result Aggregation<br/>Cross-Process"]
    end
    
    RUN --> NB_PROC
    RUN --> NB_EP
    
    NB_PROC -->|== 1| SEQ
    NB_PROC -->|> 1| PAR
    
    SEQ --> SEQ_LOOP
    
    PAR --> POOL
    PAR --> EPISODE_SPLIT
    POOL --> WORKER
    
    WORKER --> SEEDS
    WORKER --> PARAMS
    WORKER --> RESULTS
    
    style RUN fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style PAR fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style WORKER fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

Sources: [grid2op/Runner/runner.py:969-1028](), [grid2op/Runner/aux_fun.py:40-103]()

## Key APIs and Usage Patterns

### Basic Runner Usage

```python
# Create and configure runner
runner = Runner(**env.get_params_for_runner(), agentClass=MyAgent)

# Run multiple episodes
results = runner.run(nb_episode=10, max_iter=100)

# Run with detailed episode data
results = runner.run(nb_episode=5, add_detailed_output=True)
for episode_id, name, reward, steps, max_steps, episode_data in results:
    # Access detailed episode information
    actions = episode_data.actions
    observations = episode_data.observations
```

### Parallel Execution

```python
# Parallel execution with seeding
results = runner.run(
    nb_episode=20,
    nb_process=4,
    env_seeds=[1, 2, 3, 4] * 5,  # Reproducible seeds
    agent_seeds=[10, 20, 30, 40] * 5
)
```

### Episode Data Management

```python
# Save episodes to disk
runner.run(nb_episode=5, path_save="/path/to/results")

# Load episodes from disk
episodes = EpisodeData.list_episode("/path/to/results")
for path, episode_name in episodes:
    episode = EpisodeData.from_disk(path, episode_name)
    # Analyze episode data
```

Sources: [grid2op/Runner/runner.py:1088-1158](), [grid2op/Episode/EpisodeData.py:437-514]()

---

