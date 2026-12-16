<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 8 Evaluation and Visualization · fetched 2026-12-07 -->

# Evaluation and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [enjoy.py](enjoy.py)
- [visualize.ipynb](visualize.ipynb)

</details>



This page covers tools and methods for evaluating trained reinforcement learning agents and visualizing their performance in the PyTorch A2C/PPO/ACKTR/GAIL framework. Proper evaluation is critical for assessing how well trained agents perform, while visualization helps in understanding agent behavior and comparing different algorithms. For information about training the agents, see [Training System](#2).

## Agent Evaluation with enjoy.py

The primary tool for evaluating trained agents is `enjoy.py`, which loads a trained model and visualizes its performance in the environment. This script allows you to see how your trained agent behaves and can be used to create videos or analyze qualitative aspects of the learned policy.

```mermaid
flowchart TD
    subgraph "Agent Evaluation Flow"
        A["Parse Command Arguments"] --> B["Load Environment"]
        B --> C["Get Render Function"]
        C --> D["Load Trained Model"]
        D --> E["Initialize Agent State"]
        E --> F["Evaluation Loop"]
        
        F --> G["Agent Acts"]
        G --> H["Environment Steps"]
        H --> I["Render Environment"]
        I --> J{"Done?"}
        J -->|"No"| G
    end
```

### Command-Line Arguments

The `enjoy.py` script accepts several command-line arguments to configure the evaluation:

| Argument | Default | Description |
|----------|---------|-------------|
| `--seed` | 1 | Random seed for reproducibility |
| `--log-interval` | 10 | Log interval, one log per n updates |
| `--env-name` | 'PongNoFrameskip-v4' | Environment to evaluate on |
| `--load-dir` | './trained_models/' | Directory where trained models are stored |
| `--non-det` | False | Whether to use a non-deterministic policy |

### Basic Usage

To evaluate a trained agent, run:

```bash
python enjoy.py --env-name "PongNoFrameskip-v4"
```

This will load the trained model from `./trained_models/PongNoFrameskip-v4.pt` and run it in the environment with visualization.

### Evaluation Process

The evaluation process in `enjoy.py` follows these steps:

1. **Environment Setup**: The script first creates the environment specified by `--env-name` using the same wrappers as in training.

2. **Model Loading**: The trained actor-critic model is loaded from the specified directory:

```mermaid
flowchart LR
    A["Trained Model (.pt file)"] --> B["torch.load()"]
    B --> C["actor_critic model"]
    B --> D["obs_rms (normalization stats)"]
    D --> E["vec_norm.obs_rms"]
```

3. **Evaluation Loop**: The script enters an infinite loop where the agent interacts with the environment:
   - The agent selects actions based on the current observation
   - The environment advances one step
   - The environment is rendered to visualize the agent's behavior
   - Special handling is implemented for PyBullet environments to control the camera

Sources: [enjoy.py:1-97]()

## Visualizing Training Results

The repository includes a Jupyter notebook `visualize.ipynb` for analyzing and visualizing the performance of trained agents over time. This notebook uses functionality from OpenAI Baselines to generate learning curves from logs generated during training.

### Using visualize.ipynb

The visualization notebook provides tools to:
- Load training logs from specified directories
- Plot learning curves showing how performance evolves during training
- Average results across multiple random seeds to produce more reliable estimates

```mermaid
flowchart TD
    A["Log Files from Training"] --> B["Load Results (pu.load_results)"]
    B --> C["Process Data"]
    C --> D["Plot Results (pu.plot_results)"]
    D --> E["Visualization of Learning Curves"]
```

### Log File Structure

The visualization tool expects log directories to follow a specific format for averaging results across seeds:
- For experiment with name `name_exp0` and seeds 0 and 1, folders should be named `name_exp0-0` and `name_exp0-1`
- This allows the tool to identify which logs belong to the same experiment with different random seeds

### Plotting Options

The notebook uses `plot_results` function from Baselines with several customization options:

| Option | Description |
|--------|-------------|
| `average_group` | Whether to average results within the same group (experiments with different seeds) |
| `split_fn` | Function that splits data into different groups for plotting |
| `shaded_std` | Whether to show standard deviation as a shaded region |

### Example Usage

```python
# Load results from log directory
results = pu.load_results('logs/reacher/')

# Plot results, averaging across seeds
fig = pu.plot_results(results, average_group=True, split_fn=lambda _: '', shaded_std=False)
```

Sources: [visualize.ipynb:1-100]()

## Best Practices for Evaluation

When evaluating reinforcement learning agents and visualizing results, consider the following best practices:

### For Agent Evaluation

1. **Multiple Seeds**: Evaluate agents trained with multiple random seeds to account for variance in training.

2. **Deterministic vs. Stochastic Policies**: Use the `--non-det` flag to control whether the policy is deterministic or stochastic during evaluation:
   - Deterministic (default): Always takes the highest probability action
   - Non-deterministic: Samples from the action distribution (closer to training behavior)

3. **Environment Differences**: Note that some environments like PyBullet require special handling for visualization, which is implemented in `enjoy.py`.

4. **Normalization Consistency**: The script ensures that the same normalization statistics from training are used during evaluation.

```mermaid
flowchart LR
    subgraph "State Normalization Flow"
        A["Training"] --> B["Save obs_rms"]
        B --> C["Load obs_rms in enjoy.py"]
        C --> D["Apply Same Normalization"]
    end
```

### For Visualizing Results

1. **Log Organization**: Organize logs in a consistent format to enable proper averaging across seeds.

2. **Comparison Plot Setup**: When comparing different algorithms or hyperparameters, use the same environment and evaluation metrics.

3. **Statistical Significance**: Look at the variance across seeds to determine if differences between algorithms are significant.

4. **Render with Care**: When using `enjoy.py` for rendering, be aware that some environments require a display. For headless servers, consider using a virtual display.

Sources: [enjoy.py:35-69](), [visualize.ipynb:13-24]()

## Creating Videos of Trained Agents

You can record videos of your trained agents using the environment's built-in recording functionality. While not directly implemented in the codebase, this can be achieved with minimal modifications to `enjoy.py`.

### Steps to Record Videos:

1. **Add a monitor wrapper** to the environment creation process in `enjoy.py`:

```python
from gym.wrappers import Monitor
env = Monitor(env, './videos/', force=True)
```

2. **Run the agent** with the `enjoy.py` script as normal.

3. **Process the videos** if needed (e.g., convert to a more common format).

This approach will save video files for each episode that the agent completes during evaluation.

Sources: [enjoy.py:39-47]()

## Advanced Visualization Techniques

Beyond the basic visualization provided by `visualize.ipynb`, you might want to perform more advanced analyses of your agents' behavior.

### State Visitation Analysis

Analyzing which states the agent visits can provide insights into its exploration strategy and learned policy. This can be implemented by recording the observations during `enjoy.py` evaluation.

### Action Distribution Analysis

Understanding the distribution of actions chosen by the agent can help diagnose issues with the policy. This can be achieved by modifying `enjoy.py` to record actions taken by the agent.

### Value Function Visualization

For environments with low-dimensional state spaces, it can be helpful to visualize the learned value function. This requires extracting the value function from the trained model and plotting it across the state space.

```mermaid
flowchart TD
    subgraph "Advanced Visualization Options"
        A["Trained Agent"] --> B["State Visitation"]
        A --> C["Action Distribution"]
        A --> D["Value Function"]
        
        B --> E["Heatmaps/Plots"]
        C --> F["Histograms"]
        D --> G["Surface Plots"]
    end
```

---

