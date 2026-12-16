<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 9 Configuration Reference · fetched 2026-12-07 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document provides a complete reference for all configuration options and command-line arguments available in the deep-rl-tensorflow framework. These configuration parameters control every aspect of the system including network architecture, training parameters, environment settings, and debugging options.

For information about how these configurations are used during training, see [Core Architecture](#3). For details about specific agent implementations, see [Deep Q-Network Implementation](#4).

## Configuration System Overview

The framework uses TensorFlow's `tf.app.flags` system to manage all configuration parameters. All flags are defined in [main.py:12-74]() and accessed through the global `conf` object created at [main.py:84]().

```mermaid
graph TD
    subgraph "Configuration Flow"
        CLI["Command Line Arguments"]
        TFFlags["tf.app.flags System"]
        ConfObj["conf = flags.FLAGS"]
        
        subgraph "Configuration Categories"
            DQN["DQN Settings<br/>agent_type, double_q<br/>network types"]
            Env["Environment<br/>env_name, observation_dims<br/>action repeat, history"]
            Train["Training<br/>batch_size, learning_rate<br/>epsilon values"]
            Timer["Timing<br/>scale factor<br/>training frequencies"]
            Debug["Debug<br/>display, log_level<br/>random_seed"]
        end
        
        subgraph "System Components"
            Agent["Agent Creation<br/>DeepQ"]
            Network["Network Creation<br/>CNN/MLP"]
            Environment["Environment Setup<br/>Atari/Toy"]
            Session["TensorFlow Session<br/>GPU configuration"]
        end
    end
    
    CLI --> TFFlags
    TFFlags --> ConfObj
    ConfObj --> DQN
    ConfObj --> Env
    ConfObj --> Train
    ConfObj --> Timer
    ConfObj --> Debug
    
    DQN --> Agent
    DQN --> Network
    Env --> Environment
    Debug --> Session
    Train --> Agent
    Timer --> Agent
```

Sources: [main.py:12-84](), [main.py:100-179]()

## Core Algorithm Configuration

These flags control the fundamental Deep Q-Network algorithm behavior and architecture selection.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `agent_type` | string | `'DQN'` | Agent implementation to use. Currently only supports DQN |
| `double_q` | boolean | `False` | Enable Double Q-learning to reduce overestimation bias |
| `network_header_type` | string | `'nips'` | Network architecture: `'mlp'`, `'nature'`, or `'nips'` |
| `network_output_type` | string | `'normal'` | Output layer type: `'normal'` or `'dueling'` |
| `use_gpu` | boolean | `True` | Whether to use GPU acceleration (affects data format) |

The `agent_type` flag determines which agent class is imported and instantiated at [main.py:86-90](). The `double_q` flag is passed to the agent constructor and affects the Q-value calculation method. Network configuration flags control which network classes are instantiated at [main.py:135-168]().

Sources: [main.py:15-19](), [main.py:86-90](), [main.py:135-168]()

## Environment Configuration

These parameters control the reinforcement learning environment setup and observation preprocessing.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `env_name` | string | `'Breakout-v0'` | OpenAI Gym environment name |
| `observation_dims` | string | `'[80, 80]'` | Dimensions for observation preprocessing |
| `history_length` | integer | `4` | Number of stacked frames for temporal information |
| `n_action_repeat` | integer | `1` | Number of times to repeat each action |
| `max_random_start` | integer | `30` | Maximum NOOP actions at episode start |
| `random_start` | boolean | `True` | Whether to use random episode initialization |
| `max_r` | integer | `+1` | Maximum value for reward clipping |
| `min_r` | integer | `-1` | Minimum value for reward clipping |
| `use_cumulated_reward` | boolean | `False` | Whether to use cumulative reward calculation |

Environment selection logic at [main.py:126-133]() uses the `env_name` to determine whether to create a `ToyEnvironment` or `AtariEnvironment`. The `observation_dims` parameter is evaluated as Python code at [main.py:102]().

Sources: [main.py:21-30](), [main.py:102](), [main.py:126-133]()

## Training Parameters

These flags control the training process, including batch sizes, learning rates, and exploration parameters.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `is_train` | boolean | `True` | Training mode (True) vs evaluation mode (False) |
| `batch_size` | integer | `32` | Minibatch size for neural network updates |
| `ep_start` | float | `1.0` | Initial epsilon value for ε-greedy exploration |
| `ep_end` | float | `0.01` | Final epsilon value for ε-greedy exploration |
| `discount_r` | float | `0.99` | Discount factor for future rewards |
| `max_delta` | integer | `None` | Maximum gradient clipping value |
| `min_delta` | integer | `None` | Minimum gradient clipping value |
| `max_grad_norm` | integer | `None` | Maximum gradient norm for clipping |

The training/evaluation mode is determined at [main.py:173-176]() where `agent.train()` or `agent.play()` is called based on the `is_train` flag.

Sources: [main.py:32-41](), [main.py:173-176]()

## Timing and Scale Configuration

The framework uses a scale multiplier system to make large timing values more manageable. Several timing parameters are automatically scaled at [main.py:104-106]().

```mermaid
graph LR
    subgraph "Scale System"
        Scale["scale = 10000"]
        
        subgraph "Base Values"
            MemSize["memory_size = 100"]
            TrainMax["t_train_max = 5000"]
            TargetUpdate["t_target_q_update_freq = 1"]
            LearnStart["t_learn_start = 5"]
        end
        
        subgraph "Scaled Values"
            ScaledMem["memory_size = 1,000,000"]
            ScaledTrain["t_train_max = 50,000,000"]
            ScaledTarget["t_target_q_update_freq = 10,000"]
            ScaledLearn["t_learn_start = 50,000"]
        end
    end
    
    Scale --> MemSize
    Scale --> TrainMax
    Scale --> TargetUpdate
    Scale --> LearnStart
    
    MemSize --> ScaledMem
    TrainMax --> ScaledTrain
    TargetUpdate --> ScaledTarget
    LearnStart --> ScaledLearn
```

| Flag | Type | Default | Scaled | Description |
|------|------|---------|---------|-------------|
| `scale` | integer | `10000` | N/A | Multiplier for timing parameters |
| `t_train_freq` | integer | `4` | No | Frequency of training updates |
| `memory_size` | integer | `100` | Yes | Experience replay buffer size |
| `t_target_q_update_freq` | integer | `1` | Yes | Target network update frequency |
| `t_test` | integer | `1` | Yes | Testing interval |
| `t_ep_end` | integer | `100` | Yes | Steps when epsilon reaches final value |
| `t_train_max` | integer | `5000` | Yes | Maximum training steps |
| `t_learn_start` | float | `5` | Yes | Steps before training begins |
| `learning_rate_decay_step` | float | `5` | Yes | Learning rate decay schedule |

Sources: [main.py:42-53](), [main.py:104-106]()

## Optimizer Configuration

These parameters control the RMSProp optimizer and learning rate scheduling.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `learning_rate` | float | `0.00025` | Initial learning rate |
| `learning_rate_minimum` | float | `0.00025` | Minimum learning rate floor |
| `learning_rate_decay` | float | `0.96` | Learning rate decay factor |
| `decay` | float | `0.99` | RMSProp decay parameter |
| `momentum` | float | `0.0` | RMSProp momentum parameter |
| `gamma` | float | `0.99` | Discount factor (duplicate of discount_r) |
| `beta` | float | `0.01` | RMSProp beta parameter |

Sources: [main.py:55-62]()

## Debug and Development Configuration

These flags control debugging output, reproducibility, and development features.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `display` | boolean | `False` | Show game screen during training |
| `log_level` | string | `'INFO'` | Logging verbosity level |
| `random_seed` | integer | `123` | Random seed for reproducibility |
| `tag` | string | `''` | Custom tag for model identification |
| `allow_soft_placement` | boolean | `True` | TensorFlow device placement flexibility |

The `random_seed` is applied to both TensorFlow and Python's random module at [main.py:97-98](). The `log_level` is used to configure the Python logger at [main.py:92-94]().

Sources: [main.py:64-71](), [main.py:92-98]()

## Configuration Validation and Processing

The framework performs several preprocessing steps on configuration values:

```mermaid
graph TB
    subgraph "Configuration Processing Pipeline"
        RawFlags["Raw Flag Values"]
        
        subgraph "Preprocessing Steps"
            EvalDims["eval(observation_dims)<br/>String to list conversion"]
            ScaleParams["Scale multiplication<br/>Timing parameters × scale"]
            DataFormat["Data format selection<br/>GPU: NCHW, CPU: NHWC"]
            ModelDir["Model directory creation<br/>Based on configuration hash"]
        end
        
        subgraph "Validation"
            AgentCheck["Agent type validation<br/>Only 'DQN' supported"]
            NetworkCheck["Network type validation<br/>mlp, nature, nips"]
            EnvCheck["Environment detection<br/>Toy vs Atari"]
        end
        
        ProcessedConf["Final Configuration Object"]
    end
    
    RawFlags --> EvalDims
    RawFlags --> ScaleParams
    RawFlags --> DataFormat
    RawFlags --> ModelDir
    
    EvalDims --> AgentCheck
    ScaleParams --> NetworkCheck
    DataFormat --> EnvCheck
    ModelDir --> ProcessedConf
    
    AgentCheck --> ProcessedConf
    NetworkCheck --> ProcessedConf
    EnvCheck --> ProcessedConf
```

Key processing steps include:

1. **Observation dimensions parsing**: [main.py:102]() converts the string representation to a Python list
2. **Scale multiplication**: [main.py:104-106]() applies the scale factor to timing parameters
3. **Data format selection**: [main.py:108-111]() sets NCHW for GPU and NHWC for CPU
4. **Agent validation**: [main.py:86-90]() ensures only supported agent types are used
5. **Network validation**: [main.py:135-168]() validates network header and output types

Sources: [main.py:100-111](), [main.py:86-90](), [main.py:135-168]()

## Common Configuration Patterns

Based on the usage examples in the repository, here are common configuration combinations:

### Basic Atari Training
```bash
python main.py --network_header_type=nature --env_name=Breakout-v0
```

### Double DQN with Dueling Networks
```bash
python main.py --double_q=True --network_output_type=dueling --env_name=Breakout-v0
```

### MLP Debugging Configuration
```bash
python main.py --network_header_type=mlp --network_output_type=normal \
  --observation_dims='[16]' --env_name=CorridorSmall-v5 \
  --t_learn_start=0.1 --learning_rate_decay_step=0.1 \
  --history_length=1 --n_action_repeat=1 --t_ep_end=10 \
  --display=True --learning_rate=0.025
```

Sources: [README.md:37-56]()

## Internal Configuration

The framework also maintains internal configuration that should not be modified directly:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `data_format` | string | `'NCHW'` | TensorFlow tensor data layout format |

This flag is automatically set based on the `use_gpu` setting and controls whether tensors use channels-first (NCHW) or channels-last (NHWC) formatting.

Sources: [main.py:72-74](), [main.py:108-111]()