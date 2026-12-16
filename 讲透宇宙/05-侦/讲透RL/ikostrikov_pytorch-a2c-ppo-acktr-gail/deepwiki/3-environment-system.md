<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 3 Environment System · fetched 2026-12-07 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/envs.py](a2c_ppo_acktr/envs.py)
- [evaluation.py](evaluation.py)

</details>



The Environment System in the pytorch-a2c-ppo-acktr-gail repository provides a standardized interface for reinforcement learning algorithms to interact with various simulation environments. It handles environment creation, preprocessing, vectorization, observation normalization, and frame stacking to ensure that different environments can be used consistently with the implemented algorithms.

For information about how this system integrates with the training loop, see [Training System](#2).

## Environment Creation Process

The environment creation is managed through two primary functions:

1. `make_env`: Creates a single environment with appropriate wrappers
2. `make_vec_envs`: Creates multiple environments and combines them into a vectorized environment

```mermaid
graph TD
    subgraph "Environment Creation Process"
        make_vec_envs["make_vec_envs()"] -->|"Creates multiple"| make_env["make_env()"]
        make_env -->|"Returns"| thunk["_thunk() closure"]
        thunk -->|"Creates based on ID"| EnvType{"env_id type?"}
        EnvType -->|"dm.*"| DMC["dmc2gym.make()"]
        EnvType -->|"other"| GYM["gym.make()"]
        
        DMC & GYM -->|"Apply wrappers"| Wrappers["Environment Wrappers"]
        
        make_vec_envs -->|"Vectorizes using"| VecType{"num_processes > 1?"}
        VecType -->|"Yes"| SubprocVecEnv["SubprocVecEnv"]
        VecType -->|"No"| DummyVecEnv["DummyVecEnv"]
        
        SubprocVecEnv & DummyVecEnv -->|"May apply"| VecNormalize["VecNormalize"]
        VecNormalize -->|"Always applies"| VecPyTorch["VecPyTorch"]
        VecPyTorch -->|"May apply"| VecPyTorchFrameStack["VecPyTorchFrameStack"]
    end
```

Sources: [a2c_ppo_acktr/envs.py:35-80](), [a2c_ppo_acktr/envs.py:83-114]()

## Supported Environment Types

The system supports multiple environment types:

| Environment Type | Creation Method | Additional Support |
|------------------|-----------------|-------------------|
| OpenAI Gym | `gym.make()` | General environments |
| Atari Games | `gym.make()` | Special preprocessing wrappers |
| DeepMind Control Suite | `dmc2gym.make()` | Domain/task specification |
| Roboschool | `gym.make()` | Imported if available |
| PyBullet | `gym.make()` | Imported if available |

Sources: [a2c_ppo_acktr/envs.py:19-32](), [a2c_ppo_acktr/envs.py:37-42]()

## Environment Wrappers

Environment wrappers modify the behavior of environments or preprocess observations. The system uses various types of wrappers:

```mermaid
graph TD
    subgraph "Environment Wrapper Hierarchy"
        BaseWrappers["Base Gym Wrappers"] -->|"Single Env Wrappers"| TimeLimitMask["TimeLimitMask"]
        BaseWrappers -->|"Single Env Wrappers"| TransposeObs["TransposeObs"]
        BaseWrappers -->|"Single Env Wrappers"| TransposeImage["TransposeImage"]
        
        AtariWrappers["Atari-Specific Wrappers"] --> NoopResetEnv["NoopResetEnv"]
        AtariWrappers --> MaxAndSkipEnv["MaxAndSkipEnv"]
        AtariWrappers --> EpisodicLifeEnv["EpisodicLifeEnv"]
        AtariWrappers --> FireResetEnv["FireResetEnv"]
        AtariWrappers --> WarpFrame["WarpFrame"]
        AtariWrappers --> ClipRewardEnv["ClipRewardEnv"]
        
        VecWrappers["Vectorized Env Wrappers"] --> VecNormalize["VecNormalize"]
        VecWrappers --> VecPyTorch["VecPyTorch"]
        VecWrappers --> VecPyTorchFrameStack["VecPyTorchFrameStack"]
    end
```

Sources: [a2c_ppo_acktr/envs.py:118-127](), [a2c_ppo_acktr/envs.py:138-164](), [a2c_ppo_acktr/envs.py:167-190](), [a2c_ppo_acktr/envs.py:193-213](), [a2c_ppo_acktr/envs.py:218-259]()

### Basic Wrappers

- **TimeLimitMask**: Marks transitions that occur due to time limits in the environment
  - Important for correct value estimation since time-limited terminations aren't true episode ends

- **TransposeImage**: Transposes image observations to the format expected by PyTorch (BCHW)
  - Converts from environment's (H,W,C) format to PyTorch's (C,H,W) format

Sources: [a2c_ppo_acktr/envs.py:118-127](), [a2c_ppo_acktr/envs.py:146-164]()

### Atari-Specific Wrappers

For Atari environments, specialized preprocessing is applied:

| Wrapper | Purpose |
|---------|---------|
| NoopResetEnv | Performs random number of no-op actions at episode start |
| MaxAndSkipEnv | Skips frames (usually 4) to reduce computation |
| EpisodicLifeEnv | Treats loss of life as end of episode |
| FireResetEnv | Presses FIRE button to start games that require it |
| WarpFrame | Resizes frames to 84x84 and converts to grayscale |
| ClipRewardEnv | Clips rewards to {-1, 0, 1} |

Sources: [a2c_ppo_acktr/envs.py:44-66]()

### Vectorized Environment Wrappers

Vectorized environments allow running multiple environment instances in parallel:

- **VecPyTorch**: Converts observations to PyTorch tensors and handles action conversion
  - Translates between NumPy arrays and PyTorch tensors
  - Ensures proper device placement (CPU/GPU)

- **VecNormalize**: Normalizes observations and optionally rewards
  - Tracks running mean and standard deviation
  - Can be toggled between training and evaluation modes
  - Essential for stable training on environments with varying scales

- **VecPyTorchFrameStack**: Stacks multiple frames together for temporal information
  - Important for partially observable environments
  - Default of 4 frames for image observations

Sources: [a2c_ppo_acktr/envs.py:167-190](), [a2c_ppo_acktr/envs.py:193-213](), [a2c_ppo_acktr/envs.py:218-259]()

## Environment Interaction Flow

The Environment System interacts with other components in the reinforcement learning framework as follows:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant envs as "Vectorized Environment"
    participant policy as "Policy Network"
    participant storage as "RolloutStorage"
    
    main->>envs: "reset()"
    envs-->>main: "initial observations"
    
    loop For each step in rollout
        main->>policy: "act(observations, hidden_states, masks)"
        policy-->>main: "actions, values, action_log_probs, hidden_states"
        main->>envs: "step(actions)"
        envs-->>main: "next_obs, rewards, dones, infos"
        main->>storage: "insert(obs, hidden_states, actions, values, rewards, masks)"
    end
    
    main->>policy: "get_value(final_obs)"
    policy-->>main: "final_value"
    main->>storage: "compute_returns(final_value, gamma, gae_lambda)"
```

Sources: [a2c_ppo_acktr/envs.py:83-114](), [evaluation.py:8-48]()

## Usage in Evaluation

The Environment System is also used during evaluation through the `evaluate` function:

1. Create evaluation environments using `make_vec_envs` with a different seed
2. If observation normalization is used, the statistics are shared from the training environments
3. Evaluation runs until a sufficient number of episodes are completed
4. Mean reward is calculated across completed episodes

Sources: [evaluation.py:8-48]()

## Key Implementation Details

### make_env Function

The `make_env` function creates a thunk (closure) that sets up an environment with appropriate wrappers:

1. Creates base environment based on ID
2. Applies specialized Atari preprocessing if needed
3. Sets the random seed
4. Adds `TimeLimitMask` if the environment has a time limit
5. Adds monitoring wrapper if logging is enabled
6. Applies additional Atari preprocessing if needed
7. Transposes image observations for PyTorch compatibility

Sources: [a2c_ppo_acktr/envs.py:35-80]()

### make_vec_envs Function

The `make_vec_envs` function creates multiple environments and combines them:

1. Creates multiple environment thunks using `make_env`
2. Combines them using `SubprocVecEnv` (parallel) or `DummyVecEnv` (sequential)
3. Applies `VecNormalize` for 1D observation spaces
4. Wraps with `VecPyTorch` to convert to PyTorch tensors
5. Applies `VecPyTorchFrameStack` if needed

Sources: [a2c_ppo_acktr/envs.py:83-114]()

### VecPyTorch

The `VecPyTorch` wrapper handles the conversion between NumPy arrays and PyTorch tensors:

- Converts observations from NumPy to PyTorch tensors
- Converts actions from PyTorch to NumPy for the environment
- Ensures tensors are on the correct device (CPU/GPU)

Sources: [a2c_ppo_acktr/envs.py:167-190]()

### VecNormalize

The `VecNormalize` wrapper normalizes observations and optionally rewards:

- Extends `VecNormalize_` from stable-baselines3
- Adds `train()` and `eval()` methods to control statistic updates
- Normalizes observations using running mean and variance

Sources: [a2c_ppo_acktr/envs.py:193-213]()

### VecPyTorchFrameStack

The `VecPyTorchFrameStack` wrapper stacks multiple frames along the first dimension:

- Maintains a tensor of stacked observations
- Updates the stack with each new observation
- Resets the stack when an episode ends
- Ensures proper device placement (CPU/GPU)

Sources: [a2c_ppo_acktr/envs.py:218-259]()

---

