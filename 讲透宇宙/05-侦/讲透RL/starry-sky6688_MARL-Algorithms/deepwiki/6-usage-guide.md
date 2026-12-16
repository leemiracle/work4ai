<!-- source: DeepWiki mcp.deepwiki.com · repo starry-sky6688/MARL-Algorithms · page 6 Usage Guide · fetched 2026-11-13 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This guide provides comprehensive instructions for using the MARL-Algorithms repository. It covers basic usage, training models, evaluating trained agents, and visualizing results. For algorithm-specific details, see [Algorithms](#5), and for system architecture information, see [System Architecture](#2).

## Basic Usage Overview

The MARL-Algorithms repository provides implementations of various multi-agent reinforcement learning algorithms for StarCraft II micromanagement tasks. The basic usage flow is illustrated below:

```mermaid
flowchart TD
    A["Initialize Environment\n(main.py)"] --> B["Configure Algorithm\n(arguments.py)"]
    B --> C{"Training or\nEvaluation?"}
    C -->|"Training"| D["Run Training\n(runner.run())"]
    C -->|"Evaluation"| E["Evaluate Model\n(runner.evaluate())"]
    D --> F["Save Model\n(saved_model/)"]
    F --> E
    E --> G["View Results\n(result/)"]
```

**Diagram: Basic Usage Workflow**

Sources: [main.py:6-39](), [README.md:48-56]()

## Command-Line Usage

The primary entry point for the codebase is `main.py`. Here's how to use it for basic operations:

### Training a Model

To train a model with default parameters:

```bash
python main.py --map=3m --alg=qmix
```

This command trains a QMIX agent on the 3m StarCraft II map. The training results and model will be saved automatically.

### Evaluating a Model

To load and evaluate a previously trained model:

```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True
```

This loads the trained QMIX model for the 3m map and evaluates its performance.

Sources: [README.md:48-56](), [main.py:33-38]()

## Algorithm Selection

The repository supports multiple MARL algorithms that can be selected using the `--alg` parameter. Algorithm selection and configuration is handled as shown below:

```mermaid
flowchart TD
    A["main.py"] --> B{"Algorithm Type?"}
    B -->|"coma"| C["get_coma_args()"]
    B -->|"central_v"| D["get_centralv_args()"]
    B -->|"reinforce"| E["get_reinforce_args()"]
    B -->|"mixer-based"| F["get_mixer_args()"]
    
    C --> G{"Communication?"}
    D --> G
    E --> G
    F --> G
    
    G -->|"commnet"| H["get_commnet_args()"]
    G -->|"g2anet"| I["get_g2anet_args()"]
    G -->|"no communication"| J["Final Configuration"]
    
    H --> J
    I --> J
    
    J --> K["Create Runner"]
```

**Diagram: Algorithm Selection and Configuration Flow**

Note that CommNet and G2ANet require external training algorithms, so they are typically used with a base algorithm like `reinforce+commnet` or `central_v+g2anet`.

Sources: [main.py:7-20](), [README.md:3-10]()

## Training Models

### Configuration Options

The training process can be customized with various command-line arguments:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--alg` | Algorithm to use | qmix |
| `--map` | StarCraft II map | 3m |
| `--difficulty` | Game difficulty | 7 (VeryHard) |
| `--seed` | Random seed | 123 |
| `--n_steps` | Total time steps | 2000000 |
| `--n_episodes` | Number of episodes | 1 |
| `--last_action` | Whether to use last action in observation | True |
| `--reuse_network` | Whether to reuse network | True |

For a complete list of command-line options, see [Command-line Arguments](#1.2).

### Algorithm-specific Training

Different algorithms may require specific parameters. Here are examples of training commands for various algorithms:

1. Training with QMIX:
   ```bash
   python main.py --map=3m --alg=qmix
   ```

2. Training with COMA:
   ```bash
   python main.py --map=3m --alg=coma
   ```

3. Training with CommNet using REINFORCE:
   ```bash
   python main.py --map=3m --alg=reinforce+commnet
   ```

4. Training with G2ANet using Central-V:
   ```bash
   python main.py --map=3m --alg=central_v+g2anet
   ```

Sources: [README.md:53-54](), [main.py:7-20]()

## Evaluating Models

### Basic Evaluation

To evaluate a trained model:

```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True
```

This loads the model from the default save location and evaluates it on the specified map.

### Understanding Evaluation Results

When evaluating a model, the system will output:
- Win rate: The percentage of episodes where agents successfully complete the mission
- Episode rewards: The cumulative rewards obtained in each episode

Example output:
```
The win rate of qmix is 0.85
```

Sources: [main.py:35-37](), [README.md:56]()

## Visualizing Results

### Result Directory Structure

Training and evaluation results are saved in the `./result` directory. The results include:

- Training curves (win rate over time)
- Evaluation metrics
- Performance comparisons (when running multiple algorithms)

### Replay Functionality

To save and view StarCraft II replays of your agent's behavior:

1. Set the `replay_dir` parameter to an absolute path in `./common/arguments.py`
2. Run evaluation with replay saving enabled
3. Access the saved replays in your specified directory

Example:
```bash
python main.py --map=3m --alg=qmix --evaluate=True --load_model=True --save_replay=True
```

Sources: [README.md:74-76](), [README.md:62-63]()

## Batch Training and Evaluation

The repository supports running multiple training runs for statistical analysis. The main.py file is configured to run 8 independent training sessions by default:

```python
for i in range(8):
    # Set up arguments and environment
    # ...
    runner = Runner(env, args)
    if not args.evaluate:
        runner.run(i)
    else:
        win_rate, _ = runner.evaluate()
        # ...
```

You can modify the loop to adjust the number of runs or remove it entirely for a single training session.

Sources: [main.py:7-38]()

## Common Usage Patterns

### Typical Training and Evaluation Workflow

```mermaid
flowchart TD
    A["Setup Environment\nand Parameters"] --> B["Train Model\n(runner.run())"]
    B --> C["Save Model"]
    C --> D["Load Model\n(--load_model=True)"]
    D --> E["Evaluate Model\n(--evaluate=True)"]
    E --> F["Visualize Results\n(./result/)"]
    E --> G["View Replays\n(replay_dir)"]
```

**Diagram: Typical Training and Evaluation Workflow**

Sources: [main.py:6-39](), [README.md:48-56](), [README.md:74-76]()

## Troubleshooting

### Common Issues and Solutions

1. **Environment Setup Issues**:
   - Ensure all dependencies are installed via `pip install -r requirements.txt`
   - Verify StarCraft II is properly installed

2. **Training Problems**:
   - For out-of-memory errors, reduce batch size
   - For poor performance, try different hyperparameters or algorithms

3. **Evaluation Issues**:
   - If model loading fails, check that the model path exists
   - If replays aren't saving, ensure the replay directory is an absolute path

For more details on the codebase structure, see [System Architecture](#2) and [Agent System](#3).

Sources: [README.md:24-30](), [README.md:74-76]()

---

