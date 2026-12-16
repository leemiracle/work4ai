<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 4 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This guide provides comprehensive instructions for using the RIS-MISO Deep Reinforcement Learning system. It covers the two primary usage modes: training models from scratch and reproducing published results. For installation and setup, see [Getting Started](#2). For detailed technical explanations of the algorithms and models, see [Technical Details](#5).

**Child Pages**:
- [Training from Scratch (main.py)](#4.1) - Detailed parameter reference and custom experiment configuration
- [Reproducing Paper Results (reproduce.py)](#4.2) - Generating figures 4-12 from the research paper
- [Configuration Parameters](#4.3) - Complete reference of all system and training parameters

---

## Primary Entry Points

The system provides two command-line interfaces for different use cases:

```mermaid
graph TB
    user[User]
    
    subgraph "Training Mode"
        main["main.py<br/>Train new models"]
        train_config["Configuration Arguments<br/>--num_antennas<br/>--num_RIS_elements<br/>--lr, --decay, etc."]
        train_out["Outputs:<br/>./Learning Curves/<br/>./Models/"]
    end
    
    subgraph "Reproduction Mode"
        reproduce["reproduce.py<br/>Regenerate paper figures"]
        repro_config["Configuration Arguments<br/>--figure_num"]
        repro_out["Outputs:<br/>./Learning Figures/"]
    end
    
    user -->|"python main.py [args]"| main
    user -->|"python reproduce.py [args]"| reproduce
    
    main --> train_config
    train_config --> train_out
    
    reproduce --> repro_config
    repro_config --> repro_out
```

**Sources**: [README.md:20-101](), [main.py:17-164]()

---

## Command-Line Interface Overview

### main.py Arguments

The `main.py` script accepts three categories of arguments that configure the training process:

**Argument Categories and Code Mapping**

```mermaid
graph LR
    subgraph "Experiment Configuration"
        exp_type["--experiment_type<br/>choices: custom, power,<br/>rsi_elements,<br/>learning_rate, decay"]
        seed["--seed<br/>default: 0"]
        gpu["--gpu<br/>default: 0"]
    end
    
    subgraph "System Parameters"
        M["--num_antennas<br/>default: 4<br/>→ args.num_antennas"]
        N["--num_RIS_elements<br/>default: 4<br/>→ args.num_RIS_elements"]
        K["--num_users<br/>default: 4<br/>→ args.num_users"]
        power["--power_t<br/>default: 30<br/>→ args.power_t"]
        awgn["--awgn_var<br/>default: 0.01<br/>→ args.awgn_var"]
    end
    
    subgraph "Training Hyperparameters"
        lr["--lr<br/>default: 0.001<br/>→ agent.actor_lr<br/>→ agent.critic_lr"]
        decay["--decay<br/>default: 0.00001<br/>→ agent.actor_decay<br/>→ agent.critic_decay"]
        tau["--tau<br/>default: 0.001<br/>→ agent.tau"]
        discount["--discount<br/>default: 0.99<br/>→ agent.discount"]
        batch_size["--batch_size<br/>default: 16"]
        buffer["--buffer_size<br/>default: 100000"]
    end
    
    subgraph "Training Control"
        episodes["--num_eps<br/>default: 10<br/>→ args.num_eps"]
        timesteps["--num_time_steps_per_eps<br/>default: 10000<br/>→ args.num_time_steps_per_eps"]
        save["--save_model<br/>flag"]
        load["--load_model<br/>filename"]
    end
```

**Sources**: [main.py:18-50](), [README.md:54-101]()

---

## Basic Usage Workflow

### Training a New Model

The typical workflow for training a model involves:

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant main.py
    participant env["environment.RIS_MISO"]
    participant agent["DDPG.DDPG"]
    participant filesystem["File System"]
    
    User->>Shell: python main.py --experiment_type custom<br/>--num_antennas 4 --num_RIS_elements 4<br/>--num_users 4 --power_t 30<br/>--lr 0.001 --num_eps 10
    
    Shell->>main.py: Parse arguments
    main.py->>main.py: Set seeds<br/>torch.manual_seed(args.seed)<br/>np.random.seed(args.seed)
    
    main.py->>env: Initialize RIS_MISO<br/>(M=4, N=4, K=4, awgn_var=0.01)
    env-->>main.py: state_dim, action_dim
    
    main.py->>agent: Initialize DDPG<br/>(state_dim, action_dim, lr=0.001, ...)
    agent-->>main.py: Initialized agent
    
    main.py->>filesystem: Create directory<br/>./Learning Curves/custom/
    
    loop num_eps = 10 episodes
        main.py->>env: reset()
        env-->>main.py: initial_state
        
        loop num_time_steps_per_eps = 10000 steps
            main.py->>main.py: whiten(state)
            main.py->>agent: select_action(state)
            agent-->>main.py: action
            
            main.py->>env: step(action)
            env-->>main.py: next_state, reward, done
            
            main.py->>agent: update_parameters(replay_buffer, batch_size)
        end
        
        main.py->>filesystem: Save episode results<br/>4_4_4_30_0.001_1e-05_episode_N.npy
    end
    
    alt --save_model flag set
        main.py->>agent: save("./Models/4_4_4_30_0.001_1e-05")
        agent->>filesystem: Save actor, critic, optimizers
    end
```

**Sources**: [main.py:51-164]()

---

## Experiment Types and Output Organization

The `--experiment_type` argument determines output directory organization and filename conventions:

| Experiment Type | Output Directory | Filename Pattern | Use Case |
|----------------|------------------|------------------|----------|
| `custom` | `./Learning Curves/custom/` | `M_N_K_power_lr_decay.npy` | General experimentation with arbitrary parameters |
| `power` | `./Learning Curves/power/` | `{power_value}.npy` | Sweep transmission power levels |
| `rsi_elements` | `./Learning Curves/rsi_elements/` | `{N_value}.npy` | Vary number of RIS elements |
| `learning_rate` | `./Learning Curves/learning_rate/` | `{lr_value}.npy` | Tune learning rate hyperparameter |
| `decay` | `./Learning Curves/decay/` | `{decay_value}.npy` | Tune weight decay regularization |

**File Format**: All output files are NumPy `.npy` arrays with shape `(num_episodes, num_time_steps_per_eps)` containing instant reward values at each timestep.

**Sources**: [main.py:20-21](), [main.py:57-60](), [README.md:69-72]()

---

## File Output Structure

```mermaid
graph TB
    root[Project Root]
    
    root --> curves["./Learning Curves/"]
    root --> models["./Models/"]
    root --> figures["./Learning Figures/"]
    
    curves --> custom["custom/<br/>M_N_K_power_lr_decay_episode_N.npy"]
    curves --> power["power/<br/>-10.npy, 0.npy, 10.npy, ..."]
    curves --> ris["rsi_elements/<br/>4.npy, 8.npy, 16.npy, ..."]
    curves --> lr["learning_rate/<br/>0.0001.npy, 0.001.npy, ..."]
    curves --> decay_dir["decay/<br/>1e-05.npy, 1e-06.npy, ..."]
    
    models --> actor["filename_actor<br/>torch.save(actor.state_dict())"]
    models --> critic["filename_critic<br/>torch.save(critic.state_dict())"]
    models --> actor_opt["filename_actor_optimizer<br/>torch.save(optimizer.state_dict())"]
    models --> critic_opt["filename_critic_optimizer<br/>torch.save(optimizer.state_dict())"]
    
    figures --> fig4["figure_4.png"]
    figures --> fig5["figure_5.png"]
    figures --> fig_etc["..."]
```

**File Creation Logic**:
- Directories are created automatically if they don't exist: [main.py:59-63]()
- Filenames encode hyperparameters: [main.py:57]()
- Episode results saved incrementally: [main.py:160]()
- Models saved only if `--save_model` flag is set: [main.py:162-163]()

**Sources**: [main.py:57-63](), [main.py:160](), [main.py:162-163]()

---

## Common Usage Patterns

### Pattern 1: Quick Training with Default Parameters

```bash
# Train with all defaults (M=4, N=4, K=4, power_t=30, lr=0.001, decay=1e-5)
python main.py --experiment_type custom --num_eps 10
```

Output location: `./Learning Curves/custom/4_4_4_30.0_0.001_1e-05_episode_1.npy` through `episode_10.npy`

---

### Pattern 2: Custom System Configuration

```bash
# Train larger system: 8 antennas, 16 RIS elements, 8 users
python main.py --experiment_type custom \
    --num_antennas 8 \
    --num_RIS_elements 16 \
    --num_users 8 \
    --power_t 20 \
    --num_eps 5 \
    --save_model
```

Output:
- Learning curves: `./Learning Curves/custom/8_16_8_20.0_0.001_1e-05_episode_N.npy`
- Model checkpoints: `./Models/8_16_8_20.0_0.001_1e-05_{actor|critic|actor_optimizer|critic_optimizer}`

---

### Pattern 3: Hyperparameter Tuning

```bash
# Experiment with different learning rates
python main.py --experiment_type learning_rate --lr 0.01 --num_eps 10
python main.py --experiment_type learning_rate --lr 0.001 --num_eps 10
python main.py --experiment_type learning_rate --lr 0.0001 --num_eps 10
```

Output: `./Learning Curves/learning_rate/{0.01.npy, 0.001.npy, 0.0001.npy}`

---

### Pattern 4: Reproducing Paper Results

```bash
# Reproduce Figure 4 from the paper
python reproduce.py --figure_num 4

# Reproduce all figures (4-12)
for i in {4..12}; do python reproduce.py --figure_num $i; done
```

Output: `./Learning Figures/figure_4.png` through `figure_12.png`

See [Reproducing Paper Results](#4.2) for details.

---

### Pattern 5: Loading and Continuing Training

```bash
# Initial training with model saving
python main.py --experiment_type custom --num_eps 5 --save_model

# Continue training from saved checkpoint
python main.py --experiment_type custom \
    --load_model "4_4_4_30.0_0.001_1e-05" \
    --num_eps 5 \
    --save_model
```

**Note**: The load mechanism expects files in `./models/` directory (lowercase) as shown in [main.py:99](), but saves to `./Models/` (capitalized) as shown in [main.py:163](). Ensure directory consistency when loading models.

**Sources**: [main.py:97-99](), [main.py:162-163]()

---

## State Whitening Preprocessing

The training loop applies whitening transformation to states before feeding them to the agent:

```python
# From main.py:13-14
def whiten(state):
    return (state - np.mean(state)) / np.std(state)
```

This preprocessing:
- Centers state features to zero mean
- Scales to unit variance
- Applied at: [main.py:114](), [main.py:133](), [main.py:156]()
- Improves neural network training stability

**Sources**: [main.py:13-14](), [main.py:114](), [main.py:133](), [main.py:156]()

---

## Training Progress Monitoring

During training, the system prints real-time progress information:

```
Time step: 1 Episode Num: 1 Reward: 5.432
Time step: 2 Episode Num: 1 Reward: 5.789
...
Time step: 10000 Episode Num: 1 Reward: 8.234

Total T: 10000 Episode Num: 1 Episode T: 10000 Max. Reward: 8.456
```

**Output Components**:
- Per-timestep reward: [main.py:141]()
- Episode summary with maximum reward achieved: [main.py:148]()
- Episode results saved automatically: [main.py:160]()

**Sources**: [main.py:141](), [main.py:148](), [main.py:160]()

---

## Important Training Considerations

### Training Duration

**Recommended Settings** (as of recent updates):
- `--num_time_steps_per_eps`: ~10,000 (reduced from previous 20,000)
- Rationale: Reduced computational complexity after power computation fixes

**Warning from README**:
> "DRL agents can suddenly diverge, also known as the _deadly triad_, when they utilize off-policy learning, deep function approximation, and bootstrapping. These three entities are combined in the DDPG algorithm. Therefore, as a reinforcement learning researcher, I suggest you not increase the training duration significantly; otherwise, you may observe sudden and infeasible divergence in the learning."

See [Training Stability Issues](#9.1) for troubleshooting divergence.

**Sources**: [README.md:12](), [main.py:39]()

---

### Channel Estimation Error

By default, the system assumes perfect channel estimation. To simulate realistic conditions with channel estimation errors:

```bash
python main.py --channel_est_error True --awgn_var 0.01
```

- Default: `False` (perfect channel knowledge)
- When `True`: Adds noise to channel estimates
- Controlled by `awgn_var` parameter

**Sources**: [main.py:42](), [README.md:9]()

---

### Random Seed Control

For reproducible experiments, the system sets seeds for both PyTorch and NumPy:

```python
# From main.py:67-69
torch.manual_seed(args.seed)
np.random.seed(args.seed)
```

Change seed for different random initializations:

```bash
python main.py --seed 42
```

**Sources**: [main.py:67-69]()

---

## Next Steps

For detailed information on specific usage scenarios:

- **[Training from Scratch](#4.1)**: Complete parameter reference, advanced configuration options, and experiment design
- **[Reproducing Paper Results](#4.2)**: Figure-by-figure reproduction guide with expected outputs
- **[Configuration Parameters](#4.3)**: Comprehensive reference for all system, training, and algorithm parameters

For understanding the underlying systems:

- **[System Architecture](#3)**: How components interact during training
- **[DDPG Algorithm Implementation](#3.2)**: Neural network architectures and update rules
- **[RIS-MISO Environment](#3.3)**: Channel modeling and reward computation
- **[Technical Details](#5)**: Deep dive into wireless communication model and RL algorithms

**Sources**: README.md table of contents, wiki page hierarchy

---

