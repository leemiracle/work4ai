<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/vcs.xml](.idea/vcs.xml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of how to install and run the RIS-MISO Deep Reinforcement Learning system. It covers the two primary workflows: training a DDPG agent from scratch using `main.py`, and reproducing published research results using `reproduce.py`. 

For detailed dependency specifications, see [Installation and Dependencies](#2.1). For step-by-step execution examples, see [Quick Start Guide](#2.2). For comprehensive configuration options, see [Configuration Parameters](#4.3).

---

## System Entry Points

The system provides two distinct entry points depending on your use case:

| Entry Point | Purpose | Primary Use Case |
|------------|---------|------------------|
| `main.py` | Train DDPG agent from scratch | Custom experiments, hyperparameter tuning, new system configurations |
| `reproduce.py` | Generate figures from paper | Verify published results, compare against baseline |

The following diagram illustrates the decision flow for selecting the appropriate entry point:

**Diagram: Entry Point Selection Workflow**

```mermaid
graph TD
    start["User Goal"]
    
    reproduce_q{"Want to reproduce<br/>paper figures?"}
    custom_q{"Need custom<br/>system parameters?"}
    pretrained_q{"Have pretrained<br/>model?"}
    
    reproduce["Use reproduce.py<br/>--figure_num 4-12"]
    train_scratch["Use main.py<br/>with --experiment_type"]
    train_custom["Use main.py<br/>with custom args"]
    load_model["Use main.py<br/>with --load_model"]
    
    start --> reproduce_q
    reproduce_q -->|"Yes"| reproduce
    reproduce_q -->|"No"| custom_q
    custom_q -->|"No"| pretrained_q
    custom_q -->|"Yes"| train_custom
    pretrained_q -->|"Yes"| load_model
    pretrained_q -->|"No"| train_scratch
    
    reproduce --> results_dir["./Learning Figures/"]
    train_scratch --> curves_dir["./Learning Curves/"]
    train_custom --> curves_dir
    load_model --> curves_dir
    
    curves_dir --> models_dir["./Models/<br/>(if --save_model)"]
```

**Sources:** [README.md:40-101]()

---

## Repository Structure

After cloning the repository, you will encounter the following directory structure:

**Diagram: Repository Layout**

```mermaid
graph TB
    root["RIS-MISO-Deep-Reinforcement-Learning/"]
    
    subgraph "Core Python Modules"
        main["main.py<br/>Training orchestrator"]
        reproduce["reproduce.py<br/>Figure reproduction"]
        ddpg["DDPG.py<br/>Actor-Critic agent"]
        env["environment.py<br/>RIS_MISO simulation"]
        utils["utils.py<br/>ExperienceReplayBuffer"]
    end
    
    subgraph "Configuration Files"
        requirements["requirements.txt<br/>Python dependencies"]
        idea[".idea/<br/>IDE configuration"]
    end
    
    subgraph "Output Directories (Created at Runtime)"
        learning_curves["Learning Curves/<br/>custom/<br/>power/<br/>rsi_elements/<br/>learning_rate/<br/>decay/"]
        learning_figures["Learning Figures/<br/>Figure_X.png"]
        models["Models/<br/>*_actor<br/>*_critic<br/>*_optimizer"]
    end
    
    root --> main
    root --> reproduce
    root --> ddpg
    root --> env
    root --> utils
    root --> requirements
    root --> idea
    
    main -.creates.-> learning_curves
    main -.creates.-> models
    reproduce -.creates.-> learning_figures
```

**Sources:** [README.md:1-115](), [requirements.txt:1-5]()

---

## Prerequisites and Installation

### System Requirements

The system requires a Python 3.x environment with the following dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 1.10.0 | Neural network implementation (Actor/Critic) |
| `numpy` | 1.21.4 | Numerical operations (channel matrices, rewards) |
| `scipy` | 1.5.4 | Scientific computing utilities |
| `matplotlib` | 3.3.4 | Visualization (learning curves, figures) |

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning
   cd RIS-MISO-Deep-Reinforcement-Learning
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

The [requirements.txt:1-4]() file specifies exact versions to ensure reproducibility.

**Sources:** [README.md:21-38](), [requirements.txt:1-5]()

---

## Basic Usage Patterns

### Pattern 1: Reproduce Published Results

To verify the paper's results without training, use `reproduce.py` with the `--figure_num` argument:

```bash
python reproduce.py --figure_num 4
```

This reads pre-computed results from `./Learning Curves/` and generates the corresponding figure in `./Learning Figures/`.

**Valid figure numbers:** 4, 5, 6, 7, 8, 9, 10, 11, 12 (as documented in [README.md:43-50]())

### Pattern 2: Train with Default Parameters

To train a model with default hyperparameters:

```bash
python main.py --experiment_type custom
```

This initializes:
- RIS_MISO environment with default system parameters (M, N, K)
- DDPG agent with Actor/Critic networks
- ExperienceReplayBuffer with capacity 100,000
- Training for 5,000 episodes with 20,000 timesteps per episode

### Pattern 3: Train with Custom Configuration

To train with specific system parameters:

```bash
python main.py \
    --experiment_type custom \
    --num_antennas 4 \
    --num_RIS_elements 16 \
    --num_users 2 \
    --power_t 10 \
    --lr 0.001 \
    --decay 0.00001
```

The output will be saved as `./Learning Curves/custom/4_16_2_10_0.001_1e-05.npy`.

**Sources:** [README.md:52-101]()

---

## Training Workflow Overview

The following diagram maps the high-level training process to specific code entities:

**Diagram: Training Execution Flow (main.py)**

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant argparse as "argparse.ArgumentParser"
    participant main as "main.py"
    participant RIS_MISO as "environment.RIS_MISO"
    participant DDPG_Agent as "DDPG.DDPG"
    participant Buffer as "utils.ExperienceReplayBuffer"
    participant FileSystem as "File I/O (numpy.save)"
    
    CLI->>argparse: "python main.py --args"
    argparse->>main: "args namespace"
    
    main->>RIS_MISO: "__init__(M, N, K, awgn_var)"
    RIS_MISO-->>main: "state_dim, action_dim"
    
    main->>DDPG_Agent: "__init__(state_dim, action_dim, ...)"
    main->>Buffer: "__init__(buffer_size=100000)"
    
    loop "num_eps episodes"
        main->>RIS_MISO: "reset()"
        RIS_MISO-->>main: "initial_state"
        
        loop "num_time_steps_per_eps"
            main->>DDPG_Agent: "select_action(state)"
            DDPG_Agent-->>main: "action (G, Φ)"
            
            main->>RIS_MISO: "step(action)"
            RIS_MISO-->>main: "next_state, reward, done"
            
            main->>Buffer: "add(transition)"
            
            alt "buffer.size > batch_size"
                main->>DDPG_Agent: "update_parameters(buffer, batch_size)"
            end
        end
        
        main->>FileSystem: "save episode_rewards.npy"
    end
    
    alt "--save_model flag"
        main->>DDPG_Agent: "save(filename)"
        DDPG_Agent->>FileSystem: "torch.save(networks)"
    end
```

**Sources:** [README.md:52-101](), High-Level Diagram 2

---

## Reproduction Workflow Overview

The reproduction workflow reads pre-computed training results and generates publication-quality figures:

**Diagram: Reproduction Execution Flow (reproduce.py)**

```mermaid
graph LR
    CLI["python reproduce.py<br/>--figure_num X"]
    argparse["argparse.ArgumentParser<br/>parse --figure_num"]
    
    reproduce["reproduce.py<br/>main function"]
    
    load_data["numpy.load()<br/>Read .npy files"]
    
    subgraph "Data Sources"
        power_dir["./Learning Curves/power/<br/>-10.npy, 0.npy, 10.npy, ..."]
        lr_dir["./Learning Curves/learning_rate/<br/>0.0001.npy, 0.001.npy, ..."]
        decay_dir["./Learning Curves/decay/<br/>1e-05.npy, 1e-06.npy, ..."]
    end
    
    process["Data Processing:<br/>Averaging, smoothing,<br/>confidence intervals"]
    
    plot["matplotlib.pyplot<br/>Figure generation"]
    
    save["plt.savefig()<br/>./Learning Figures/Figure_X.png"]
    
    CLI --> argparse
    argparse --> reproduce
    reproduce --> load_data
    
    load_data --> power_dir
    load_data --> lr_dir
    load_data --> decay_dir
    
    power_dir --> process
    lr_dir --> process
    decay_dir --> process
    
    process --> plot
    plot --> save
```

**Sources:** [README.md:40-50]()

---

## Key Configuration Parameters

The system's behavior is controlled by three categories of parameters:

### System Parameters (Physical Layer)

These define the wireless communication system:

| Parameter | Flag | Description | Default |
|-----------|------|-------------|---------|
| M | `--num_antennas` | Base station antennas | Varies by experiment |
| N | `--num_RIS_elements` | RIS elements | Varies by experiment |
| K | `--num_users` | Single-antenna users | Varies by experiment |
| P_t | `--power_t` | Transmit power (dB) | Varies by experiment |
| σ² | `--awgn_var` | AWGN variance | 0.01 |

### Hyperparameters (Learning Algorithm)

These control the DDPG training process:

| Parameter | Flag | Description | Default |
|-----------|------|-------------|---------|
| α | `--lr` | Learning rate (Adam) | 0.001 |
| λ | `--decay` | Weight decay (L2 regularization) | 0.00001 |
| τ | `--tau` | Target network soft update rate | 0.001 |
| γ | `--discount` | Reward discount factor | 0.99 |

### Training Parameters

These control the training loop:

| Parameter | Flag | Description | Default |
|-----------|------|-------------|---------|
| Episodes | `--num_eps` | Total training episodes | 5000 |
| Steps/Episode | `--num_time_steps_per_eps` | Timesteps per episode | 20000 |
| Batch Size | `--batch_size` | Minibatch size for updates | 16 |
| Buffer Size | `--buffer_size` | Replay buffer capacity | 100000 |

**Important Note:** As documented in [README.md:12](), the system is susceptible to the "deadly triad" divergence problem common in off-policy deep RL. It is recommended to use approximately 10,000 timesteps per episode rather than the default 20,000 to mitigate instability.

**Sources:** [README.md:66-101]()

---

## Experiment Types

The `--experiment_type` argument determines the output directory and default parameter sets:

| Type | Output Directory | Purpose |
|------|-----------------|---------|
| `custom` | `./Learning Curves/custom/` | User-defined parameter combinations |
| `power` | `./Learning Curves/power/` | Sweep transmit power levels |
| `rsi_elements` | `./Learning Curves/rsi_elements/` | Sweep RIS element counts |
| `learning_rate` | `./Learning Curves/learning_rate/` | Sweep learning rates |
| `decay` | `./Learning Curves/decay/` | Sweep weight decay values |

Each experiment type corresponds to a specific figure in the original paper (Figures 4-12).

**Sources:** [README.md:69-71](), High-Level Diagram 5

---

## Output Files and Persistence

### Learning Curves

Training results are saved as NumPy arrays with shape `(num_episodes, num_time_steps_per_eps)`:

```
./Learning Curves/
├── custom/
│   └── M_N_K_power_lr_decay.npy
├── power/
│   ├── -10.npy
│   ├── 0.npy
│   ├── 10.npy
│   └── ...
└── ...
```

As noted in [README.md:10-11](), results are now saved per episode, allowing visualization of specific episode performance via `result[episode_num]`.

### Model Checkpoints

When `--save_model` is specified, four files are saved in `./Models/`:

- `{filename}_actor` - Actor network parameters
- `{filename}_critic` - Critic network parameters  
- `{filename}_actor_optimizer` - Actor optimizer state
- `{filename}_critic_optimizer` - Critic optimizer state

These enable training resumption via `--load_model` flag.

**Sources:** [README.md:10-11](), [README.md:81-83]()

---

## Recent Updates and Known Issues

### Recent Improvements

As documented in [README.md:7-13]():

1. **Reduced Computational Complexity:** Fixed channel matrix computation inefficiencies
2. **Realistic Channel Estimation:** Added optional channel estimation error via `channel_est_error` flag
3. **Corrected Power Computation:** Power entities now correctly computed as scalar real values
4. **Improved Result Format:** Results saved with per-episode granularity

### Known Stability Issues

The system combines three elements that can cause training instability (the "deadly triad"):

1. Off-policy learning (experience replay)
2. Deep function approximation (neural networks)
3. Bootstrapping (temporal difference learning)

**Recommendation:** Use shorter training durations (~10,000 timesteps per episode) to reduce divergence risk.

**Sources:** [README.md:7-13]()

---

## Next Steps

- **For installation details:** See [Installation and Dependencies](#2.1)
- **For step-by-step examples:** See [Quick Start Guide](#2.2)
- **For comprehensive parameter reference:** See [Configuration Parameters](#4.3)
- **For understanding the system architecture:** See [System Architecture](#3)
- **For troubleshooting training issues:** See [Training Stability Issues](#9.1)

---

