<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [test.sh](test.sh)

</details>



This document provides a comprehensive guide to setting up and running the deep-rl-tensorflow framework. It covers installation requirements, command-line usage, configuration options, and basic execution examples to get you started with training and evaluating deep reinforcement learning agents.

For detailed information about the underlying architecture and components, see [Core Architecture](#3). For configuration reference documentation, see [Configuration Reference](#9).

## Prerequisites and Installation

The framework requires Python 2.7 and several key dependencies. The core requirements include TensorFlow 0.12.0, OpenAI Gym for environments, and supporting libraries for numerical computation and visualization.

### Required Dependencies

| Package | Purpose | Installation |
|---------|---------|-------------|
| TensorFlow 0.12.0 | Deep learning framework | Follow official TensorFlow installation guide |
| OpenAI Gym | Reinforcement learning environments | `pip install -U 'gym[all]'` |
| tqdm | Progress bars | `pip install tqdm` |
| OpenCV2/Scipy | Image processing | `pip install scipy` |

Install all prerequisites with the following command:

```bash
pip install -U 'gym[all]' tqdm scipy
```

**Note**: The `gym[all]` installation includes dependencies for `doom-py` which may require additional system-level packages on some platforms.

Sources: [README.md:15-33]()

## Command-Line Interface

The framework uses TensorFlow's flag system for configuration management. All execution happens through `main.py` with extensive command-line arguments that control every aspect of training and evaluation.

### Main Execution Flow

```mermaid
graph TD
    CLI["Command Line Arguments"] --> TFFlags["tf.app.flags system"]
    TFFlags --> MainFunc["main() function"]
    MainFunc --> EnvCreation["Environment Creation"]
    MainFunc --> NetworkCreation["Network Creation"] 
    MainFunc --> AgentCreation["Agent Creation"]
    AgentCreation --> TrainMode{"is_train flag"}
    TrainMode -->|True| Training["agent.train()"]
    TrainMode -->|False| Evaluation["agent.play()"]
    
    EnvCreation --> ToyEnv["ToyEnvironment"]
    EnvCreation --> AtariEnv["AtariEnvironment"]
    
    NetworkCreation --> CNN["CNN networks"]
    NetworkCreation --> MLPSmall["MLPSmall networks"]
    
    AgentCreation --> DeepQ["DeepQ agent"]
```

Sources: [main.py:100-179]()

### Core Configuration Categories

The configuration system divides parameters into logical groups:

| Category | Key Flags | Purpose |
|----------|-----------|---------|
| **Agent** | `agent_type`, `double_q` | Algorithm selection and variants |
| **Network** | `network_header_type`, `network_output_type` | Neural network architecture |  
| **Environment** | `env_name`, `observation_dims` | Environment configuration |
| **Training** | `is_train`, `batch_size`, `learning_rate` | Training hyperparameters |
| **Debug** | `display`, `log_level`, `random_seed` | Development and debugging |

Sources: [main.py:12-75]()

## Configuration System Architecture

The framework uses a sophisticated configuration system that dynamically selects components based on flag values. Understanding this system is crucial for effective usage.

### Component Selection Logic

```mermaid
graph TD
    Flags["tf.app.flags.FLAGS"] --> AgentSelect{"agent_type"}
    Flags --> EnvSelect{"env_name contains"}
    Flags --> NetworkSelect{"network_header_type"}
    
    AgentSelect -->|"DQN"| DeepQAgent["DeepQ agent class"]
    
    EnvSelect -->|"Corridor, FrozenLake"| ToyEnv["ToyEnvironment"]
    EnvSelect -->|"other names"| AtariEnv["AtariEnvironment"]
    
    NetworkSelect -->|"nature, nips"| CNNNet["CNN network"]
    NetworkSelect -->|"mlp"| MLPNet["MLPSmall network"]
    
    DeepQAgent --> TrainAgent["TrainAgent variable"]
    ToyEnv --> EnvInstance["env instance"]
    AtariEnv --> EnvInstance
    CNNNet --> PredNetwork["pred_network"]
    CNNNet --> TargetNetwork["target_network"] 
    MLPNet --> PredNetwork
    MLPNet --> TargetNetwork
```

Sources: [main.py:86-90](), [main.py:126-168]()

## Basic Usage Examples

### Standard DQN Training

Train a basic DQN agent on Breakout using the NIPS architecture without GPU:

```bash
python main.py --network_header_type=nips --env_name=Breakout-v0 --use_gpu=False
```

This command configures:
- `network_header_type=nips`: Uses the lighter CNN architecture from the original NIPS paper
- `env_name=Breakout-v0`: Selects Atari Breakout environment
- `use_gpu=False`: Forces CPU-only execution

### Nature DQN Training

Train with the deeper Nature DQN architecture:

```bash
python main.py --network_header_type=nature --env_name=Breakout-v0
```

The Nature architecture provides better performance but requires more computational resources.

### Double DQN Training

Enable Double Q-learning to reduce overestimation bias:

```bash
python main.py --double_q=True --env_name=Breakout-v0
```

### Dueling Architecture with Double Q-learning

Combine multiple improvements for state-of-the-art performance:

```bash
python main.py --double_q=True --network_output_type=dueling --env_name=Breakout-v0
```

Sources: [README.md:35-49]()

## Debugging with Simple Environments

For development and debugging, use the MLP network with corridor environments. These simpler setups train faster and are easier to analyze.

### Basic MLP Training

```bash
python main.py --network_header_type=mlp --network_output_type=normal \
  --observation_dims='[16]' --env_name=CorridorSmall-v5 \
  --t_learn_start=0.1 --learning_rate_decay_step=0.1 \
  --history_length=1 --n_action_repeat=1 --t_ep_end=10 \
  --display=True --learning_rate=0.025 --learning_rate_minimum=0.0025
```

### All Variants Testing

The test script demonstrates all major algorithm combinations:

```bash
# Standard DQN
python main.py --network_header_type=mlp --network_output_type=normal \
  --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False

# Dueling DQN  
python main.py --network_header_type=mlp --network_output_type=dueling \
  --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False

# Double DQN
python main.py --network_header_type=mlp --network_output_type=normal \
  --double_q=True --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False

# Dueling Double DQN
python main.py --network_header_type=mlp --network_output_type=dueling \
  --double_q=True --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False
```

Sources: [README.md:51-56](), [test.sh:1-13]()

## Understanding Training vs Evaluation

The framework supports both training and evaluation modes controlled by the `is_train` flag.

### Training Mode (Default)

When `is_train=True` (default), the agent executes the full training loop:
- Epsilon-greedy exploration with decaying epsilon
- Experience replay buffer collection  
- Neural network parameter updates
- Periodic target network synchronization
- Model checkpointing and statistics logging

### Evaluation Mode

When `is_train=False`, the agent runs in evaluation mode:
- Uses learned policy without exploration (epsilon = `ep_end`)
- No parameter updates or learning
- Focuses on performance measurement

```bash
# Training (default)
python main.py --env_name=Breakout-v0

# Evaluation only
python main.py --env_name=Breakout-v0 --is_train=False
```

Sources: [main.py:173-176]()

## Scaling and Performance Configuration

The framework includes a scaling system for large numbers and GPU configuration options.

### Scale Factor System

Many timing-related parameters are multiplied by the `scale` factor (default: 10000) to allow convenient specification of large numbers:

- `memory_size=100` becomes `1,000,000` after scaling
- `t_train_max=5000` becomes `50,000,000` training steps
- `t_target_q_update_freq=1` becomes `10,000` steps between target updates

### GPU Configuration

```bash
# Force GPU usage with NCHW data format
python main.py --use_gpu=True --env_name=Breakout-v0

# Force CPU usage with NHWC data format  
python main.py --use_gpu=False --env_name=Breakout-v0
```

The `use_gpu` flag automatically configures:
- Data format: `NCHW` for GPU, `NHWC` for CPU
- TensorFlow session configuration
- Memory growth settings

Sources: [main.py:46-53](), [main.py:104-111](), [main.py:121-123]()

## Next Steps

Once you have the framework running successfully:

1. **Understand the Architecture**: Review [Core Architecture](#3) for detailed component explanations
2. **Explore Environments**: See [Environment Types](#6) for supported environment configurations  
3. **Customize Networks**: Learn about [Network Architectures](#5) for different neural network options
4. **Monitor Training**: Check [Monitoring and Statistics](#7) for tracking training progress
5. **Advanced Configuration**: Reference [Configuration Reference](#9) for all available options

The framework provides extensive logging and visualization capabilities to help you understand training dynamics and performance characteristics.

---

