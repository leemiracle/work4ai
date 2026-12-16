<!-- source: DeepWiki mcp.deepwiki.com · repo hanruihua/rl_rvo_nav · page 6 Policy Testing and Evaluation · fetched 2026-12-07 -->

# Policy Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_test/policy_test.py](rl_rvo_nav/policy_test/policy_test.py)
- [rl_rvo_nav/policy_test/post_train.py](rl_rvo_nav/policy_test/post_train.py)

</details>



This document covers the policy testing and evaluation system in the rl_rvo_nav codebase. The system provides comprehensive tools for evaluating trained reinforcement learning policies in multi-robot navigation scenarios, measuring performance metrics, and generating visualizations.

For information about the training process that produces these policies, see [Training System](#3). For details about specific test environment configurations, see [Test Environment Configurations](#6.3).

## Testing Framework Architecture

The policy testing system is built around two main components: the command-line interface script and the core evaluation engine.

```mermaid
graph TB
    CLI["policy_test.py<br/>Command Line Interface"]
    PT["post_train<br/>Evaluation Engine"]
    ENV["mrnav Gym Environment<br/>Testing Environment"]
    POLICY["rnn_ac Policy<br/>Trained Model"]
    
    subgraph "Input Sources"
        ARGS["Command Line Arguments<br/>--model_path, --world_name, etc."]
        PICKLED["Pickled Training Args<br/>model_save/*/args"]
        MODEL["Model Files<br/>.pt checkpoints"]
        WORLD["World Config<br/>.yaml files"]
    end
    
    subgraph "Output Results"
        METRICS["Performance Metrics<br/>Success rate, Episode length"]
        VISUALS["Visualizations<br/>Trajectories, Animations"]
        LOGS["Result Files<br/>result.txt"]
    end
    
    CLI --> ARGS
    CLI --> PICKLED
    CLI --> PT
    PT --> ENV
    PT --> POLICY
    PT --> MODEL
    ENV --> WORLD
    PT --> METRICS
    PT --> VISUALS
    PT --> LOGS
    
    style CLI fill:#e3f2fd
    style PT fill:#e8f5e8
    style ENV fill:#fff3e0
    style POLICY fill:#f3e5f5
```

**Testing System Architecture**

The system follows a modular design where the command-line script handles argument parsing and setup, while the `post_train` class manages the actual evaluation process.

Sources: [rl_rvo_nav/policy_test/policy_test.py:1-52](), [rl_rvo_nav/policy_test/post_train.py:9-32]()

## Core Testing Components

### Command Line Interface

The main testing script `policy_test.py` provides extensive configuration options through command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--policy_type` | 'drl' | Type of policy to test |
| `--model_path` | 'policy_train/model_save' | Base path to saved models |
| `--model_name` | 'r4_0/r4_0_250.pt' | Specific model file to load |
| `--world_name` | 'policy_test_world.yaml' | Test environment configuration |
| `--robot_number` | 4 | Number of robots in test scenario |
| `--num_episodes` | 100 | Number of test episodes to run |
| `--dis_mode` | 3 | Robot distribution mode (3=circle, 2=random, 5=corridor) |

The script loads training arguments from pickled files to ensure consistent configuration between training and testing phases [rl_rvo_nav/policy_test/policy_test.py:38-40]().

### post_train Evaluation Engine

The `post_train` class serves as the core evaluation engine with the following key responsibilities:

```mermaid
graph LR
    subgraph "post_train Class Methods"
        INIT["__init__<br/>Initialize parameters"]
        POLICY_TEST["policy_test<br/>Main evaluation loop"]
        LOAD_POLICY["load_policy<br/>Model loading"]
    end
    
    subgraph "Evaluation Process"
        EPISODE["Episode Execution<br/>Environment interaction"]
        METRICS["Metric Collection<br/>Success rate, speed, length"]
        SAVE["Result Saving<br/>Files, visualizations"]
    end
    
    INIT --> POLICY_TEST
    POLICY_TEST --> LOAD_POLICY
    POLICY_TEST --> EPISODE
    EPISODE --> METRICS
    METRICS --> SAVE
    
    style INIT fill:#e3f2fd
    style POLICY_TEST fill:#e8f5e8
    style LOAD_POLICY fill:#fff3e0
```

**post_train Class Architecture**

The class handles policy loading, episode execution, and result collection in a unified interface.

Sources: [rl_rvo_nav/policy_test/post_train.py:9-32](), [rl_rvo_nav/policy_test/post_train.py:33-51]()

## Policy Loading and Execution

### Model Loading Process

The system supports two types of model loading based on the `policy_dict` parameter:

**Direct Model Loading** (policy_dict=False):
```python
model = torch.load(filename)
model.eval()
```

**Checkpoint Loading** (policy_dict=True):
```python
model = rnn_ac(...)  # Initialize architecture
check_point = torch.load(filename)
model.load_state_dict(check_point['model_state'], strict=True)
model.eval()
```

The loaded model is wrapped in a function that handles tensor conversion and applies the specified standard deviation factor for action noise [rl_rvo_nav/policy_test/post_train.py:122-142]().

### Action Generation Process

During testing, the system generates actions for each robot individually:

```mermaid
graph LR
    OBS["Robot Observation<br/>o[i]"]
    MODEL["Policy Model<br/>model_action"]
    ACTION_INC["Action Increment<br/>a_inc"]
    CUR_VEL["Current Velocity<br/>cur_vel"]
    ABS_ACTION["Absolute Action<br/>abs_action"]
    
    OBS --> MODEL
    MODEL --> ACTION_INC
    ACTION_INC --> ABS_ACTION
    CUR_VEL --> ABS_ACTION
    
    ABS_ACTION --> ENV["Environment<br/>Step Function"]
```

**Action Generation Flow**

The system converts incremental policy actions to absolute velocities using the current robot velocity and an acceleration factor.

Sources: [rl_rvo_nav/policy_test/post_train.py:54-68]()

## Performance Metrics and Evaluation

### Episode Execution Loop

The main evaluation loop tracks multiple performance indicators:

```mermaid
graph TB
    START["Episode Start<br/>env.reset()"]
    ACTION["Generate Actions<br/>For all robots"]
    STEP["Environment Step<br/>env.step_ir()"]
    COLLECT["Collect Metrics<br/>Speed, reward, done"]
    
    subgraph "Termination Conditions"
        SUCCESS["All robots reach goals<br/>np.min(info) == True"]
        FAILURE["Collision or timeout<br/>np.max(d) or ep_len == max_ep_len"]
    end
    
    subgraph "Metrics Tracked"
        EP_RET["Episode Return<br/>Cumulative reward"]
        EP_LEN["Episode Length<br/>Number of steps"]
        SPEED["Average Speed<br/>Robot velocities"]
        SUCCESS_RATE["Success Rate<br/>Successful episodes / total"]
    end
    
    START --> ACTION
    ACTION --> STEP
    STEP --> COLLECT
    COLLECT --> SUCCESS
    COLLECT --> FAILURE
    SUCCESS --> EP_RET
    SUCCESS --> EP_LEN
    SUCCESS --> SPEED
    FAILURE --> EP_RET
    
    style SUCCESS fill:#e8f5e8
    style FAILURE fill:#ffebee
```

**Episode Evaluation Flow**

Each episode runs until completion, collecting comprehensive performance metrics throughout the process.

Sources: [rl_rvo_nav/policy_test/post_train.py:44-94]()

### Performance Statistics

The system calculates and reports the following performance statistics:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| Success Rate | `successful_episodes / total_episodes` | Overall policy effectiveness |
| Average Episode Length | `mean(successful_episode_lengths)` | Navigation efficiency |
| Standard Deviation Length | `std(successful_episode_lengths)` | Consistency measure |
| Average Speed | `mean(robot_speeds_per_episode)` | Movement efficiency |
| Standard Deviation Speed | `std(robot_speeds_per_episode)` | Speed consistency |

Results are saved to both console output and text files for later analysis [rl_rvo_nav/policy_test/post_train.py:109-119]().

## Visualization and Output

### Rendering and Trajectory Visualization

The system supports multiple visualization modes:

- **Real-time rendering**: Visual display during episode execution
- **Trajectory saving**: Recording robot paths for analysis
- **Animation generation**: Creating GIF files of complete episodes
- **Figure saving**: Saving individual frames in various formats (PNG, EPS)

Visualization is controlled through command-line flags like `--render`, `--save`, and `--show_traj` [rl_rvo_nav/policy_test/post_train.py:51-52]().

### Result Output Format

Test results are saved in a structured text format containing:
- Policy name and configuration
- Success rate percentage
- Statistical measures (mean and standard deviation) for episode length and speed
- Timestamp and test parameters

This format enables easy comparison across different policies and configurations.

Sources: [rl_rvo_nav/policy_test/post_train.py:115-119](), [rl_rvo_nav/policy_test/policy_test.py:20-28]()

---

