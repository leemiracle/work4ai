<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.rst](README.rst)
- [main.py](main.py)

</details>



This page provides installation instructions, dependencies, and basic usage examples for the PyTorch DDPG implementation. It covers the command-line interface and demonstrates how to run training and testing workflows on standard OpenAI Gym environments.

For detailed information about the DDPG algorithm components, see [Core DDPG Components](#3). For training process details and evaluation metrics, see [Training and Evaluation](#5).

## Installation and Dependencies

### System Requirements

The following dependencies are required to run this implementation:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.4+ | Runtime environment |
| PyTorch | 0.1.9+ | Deep learning framework |
| OpenAI Gym | Latest | Reinforcement learning environments |
| NumPy | Latest | Numerical computations |

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ghliu/pytorch-ddpg
   cd pytorch-ddpg
   ```

2. **Install dependencies:**
   ```bash
   pip install torch gym numpy
   ```

3. **Verify installation:**
   ```bash
   python main.py --help
   ```

Sources: [README.rst:9-13](), [main.py:3-12]()

## Command-Line Interface

The system is controlled through [main.py:88-149]() with extensive command-line arguments for configuring training and testing parameters.

### Basic Usage Patterns

```mermaid
flowchart TD
    CLI["python main.py"] --> MODE{Mode Selection}
    
    MODE -->|"--mode train"| TRAIN["Training Mode"]
    MODE -->|"--mode test"| TEST["Testing Mode"]
    
    TRAIN --> TRAIN_ARGS["Training Arguments<br/>--env, --train_iter<br/>--warmup, --validate_steps"]
    TEST --> TEST_ARGS["Testing Arguments<br/>--resume, --validate_episodes"]
    
    TRAIN_ARGS --> TRAIN_EXEC["train() function<br/>main.py:16-75"]
    TEST_ARGS --> TEST_EXEC["test() function<br/>main.py:76-86"]
    
    TRAIN_EXEC --> COMPONENTS["DDPG Agent<br/>NormalizedEnv<br/>Evaluator"]
    TEST_EXEC --> LOAD_MODEL["Load trained model<br/>Run evaluation"]
```

### Core Configuration Parameters

The most important command-line arguments are organized by category:

| Category | Argument | Default | Description |
|----------|----------|---------|-------------|
| **Mode** | `--mode` | `train` | Operation mode: `train` or `test` |
| **Environment** | `--env` | `Pendulum-v0` | OpenAI Gym environment name |
| **Training** | `--train_iter` | `200000` | Total training iterations |
| **Training** | `--warmup` | `100` | Random action steps before training |
| **Network** | `--hidden1` | `400` | First hidden layer size |
| **Network** | `--hidden2` | `300` | Second hidden layer size |
| **Learning** | `--rate` | `0.001` | Critic learning rate |
| **Learning** | `--prate` | `0.0001` | Actor learning rate |
| **Memory** | `--bsize` | `64` | Batch size for training |
| **Memory** | `--rmsize` | `6000000` | Replay memory size |
| **Evaluation** | `--validate_steps` | `2000` | Steps between evaluations |
| **Output** | `--output` | `output` | Output directory for results |

Sources: [main.py:90-120]()

## Quick Start Examples

### Training a New Agent

The simplest way to start training is using the default Pendulum environment:

```bash
python main.py --debug
```

This command:
1. Initializes the `Pendulum-v0` environment via [NormalizedEnv](#4)
2. Creates a [DDPG](#3.1) agent with default network architectures
3. Runs the [train()](#5.1) function for 200,000 iterations
4. Outputs progress and saves models to `output/Pendulum-v0-run0/`

For a different environment with custom parameters:

```bash
python main.py --env MountainCarContinuous-v0 \
                --validate_episodes 100 \
                --max_episode_length 2500 \
                --ou_sigma 0.5 \
                --debug
```

### Testing a Trained Agent

After training completes, test the learned policy:

```bash
python main.py --mode test --debug
```

This loads the most recent model from the default resume path and runs evaluation episodes with visualization.

To test a specific saved model:

```bash
python main.py --mode test \
                --resume output/Pendulum-v0-run0 \
                --validate_episodes 10 \
                --debug
```

Sources: [README.rst:17-47](), [main.py:139-148]()

## System Initialization Flow

```mermaid
flowchart TD
    START["Script Start<br/>main.py:88"] --> PARSE["Argument Parsing<br/>argparse.ArgumentParser<br/>main.py:90-120"]
    
    PARSE --> OUTPUT_DIR["Output Directory Setup<br/>get_output_folder()<br/>main.py:121"]
    
    OUTPUT_DIR --> ENV_INIT["Environment Initialization<br/>NormalizedEnv(gym.make())<br/>main.py:125"]
    
    ENV_INIT --> SEED{Seed provided?}
    SEED -->|"args.seed > 0"| SET_SEED["Set Random Seeds<br/>main.py:127-129"]
    SEED -->|"args.seed <= 0"| AGENT_INIT
    SET_SEED --> AGENT_INIT
    
    AGENT_INIT["Agent Creation<br/>DDPG(nb_states, nb_actions, args)<br/>main.py:135"]
    
    AGENT_INIT --> EVAL_INIT["Evaluator Creation<br/>Evaluator(args)<br/>main.py:136-137"]
    
    EVAL_INIT --> MODE_DISPATCH{Mode Selection}
    MODE_DISPATCH -->|"train"| TRAIN_CALL["train() function call<br/>main.py:140-141"]
    MODE_DISPATCH -->|"test"| TEST_CALL["test() function call<br/>main.py:144-145"]
```

### Key Initialization Components

The initialization process creates three main system components:

1. **Environment Wrapper**: `NormalizedEnv` wraps the raw Gym environment
2. **DDPG Agent**: Main learning algorithm with actor-critic networks
3. **Evaluator**: Performance monitoring and validation system

Each component receives configuration from the parsed command-line arguments, allowing flexible experimentation with different hyperparameters.

Sources: [main.py:125-149]()

## Output Structure

Training runs generate organized output in the following directory structure:

```
output/
└── {environment-name}-run{N}/
    ├── actor.pkl          # Trained actor network weights
    ├── critic.pkl         # Trained critic network weights  
    ├── validate_reward.png # Training progress visualization
    └── validate_reward.csv # Raw validation data
```

The output directory name is automatically generated using [util.py]() functions based on the environment name and run number to prevent overwrites.

Sources: [main.py:121-123](), [.gitignore:1]()

## Troubleshooting Common Issues

### Environment Installation

If you encounter Gym environment errors, ensure all Gym dependencies are installed:

```bash
pip install 'gym[classic_control]'
```

### Memory Issues

For systems with limited RAM, reduce the replay memory size:

```bash
python main.py --rmsize 1000000
```

### GPU Support

While not explicitly configured in the current arguments, PyTorch will automatically use CUDA if available. Monitor GPU memory usage during training of large networks.

Sources: [main.py:118]() (commented CUDA argument)

---

