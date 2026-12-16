<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the RIS-MISO Deep Reinforcement Learning system, which implements a solution for optimizing Reconfigurable Intelligent Surface (RIS) assisted wireless communication systems using the Deep Deterministic Policy Gradient (DDPG) algorithm. The system jointly learns transmit beamforming matrices and RIS phase shift configurations to maximize sum rate in multiuser Multi-Input Single-Output (MISO) networks for sixth generation (6G) wireless applications.

For detailed installation instructions and running your first experiment, see [Getting Started](#2). For in-depth technical details on the wireless communication model and neural network architecture, see [Technical Details](#5). For information on the Phase-Dependent Amplitude (PDA) extension, see [Phase-Dependent Amplitude Model](#7.1).

**Sources**: [README.md:1-3]()

---

## System Purpose

The system addresses a complex optimization problem in wireless communications: how to configure a Reconfigurable Intelligent Surface (RIS) and base station transmit beamforming to maximize throughput in a multiuser environment. Traditional optimization approaches struggle with this problem due to:

- **Non-convex objective functions** arising from coupled optimization variables
- **High-dimensional continuous action spaces** (precoding matrices and phase shift configurations)
- **Dynamic channel conditions** requiring adaptive solutions

The system employs deep reinforcement learning to learn optimal control policies without requiring explicit channel state information or iterative optimization at deployment time. The DDPG agent learns to map channel observations directly to joint beamforming and phase shift decisions through experience.

**Key Optimization Variables:**

| Variable | Dimension | Physical Meaning | Constraints |
|----------|-----------|------------------|-------------|
| **G** (Precoding Matrix) | ℂ^(M×K) | Base station beamforming vectors for K users | Power constraint: tr(G^H·G) ≤ P_t |
| **Φ** (Phase Shift Matrix) | ℂ^(N×N) diagonal | RIS reflection coefficients | Unit modulus: \|φ_n\| = 1, ∀n |

**Objective**: Maximize sum rate Σ_k log₂(1 + SINR_k) over all K users

**Sources**: [README.md:1-13](), [environment.py]()

---

## Core System Components

The following diagram maps the system's conceptual architecture to concrete code entities:

```mermaid
graph TB
    subgraph "Entry Points"
        main["main.py<br/>Training Orchestrator"]
        reproduce["reproduce.py<br/>Result Reproduction"]
    end
    
    subgraph "Algorithm Implementation"
        ddpg_class["DDPG class<br/>(DDPG.py)"]
        actor_net["Actor network<br/>select_action()"]
        critic_net["Critic network<br/>Q-value estimation"]
        target_actor["Target Actor<br/>Soft updates"]
        target_critic["Target Critic<br/>Soft updates"]
    end
    
    subgraph "Environment Simulation"
        ris_miso["RIS_MISO class<br/>(environment.py)"]
        reset_method["reset()<br/>Initialize channels"]
        step_method["step(action)<br/>Compute reward"]
        channel_gen["_generate_channel()<br/>H_1, H_2 matrices"]
    end
    
    subgraph "Supporting Infrastructure"
        replay_buffer["ExperienceReplayBuffer<br/>(utils.py)"]
        add_method["add()<br/>Store transitions"]
        sample_method["sample()<br/>Batch sampling"]
    end
    
    subgraph "Output Artifacts"
        learning_curves["./Learning Curves/<br/>experiment_type/"]
        models_dir["./Models/<br/>Network checkpoints"]
        npy_files[".npy files<br/>(episodes × timesteps)"]
    end
    
    main --> ddpg_class
    main --> ris_miso
    main --> replay_buffer
    reproduce --> learning_curves
    
    ddpg_class --> actor_net
    ddpg_class --> critic_net
    ddpg_class --> target_actor
    ddpg_class --> target_critic
    
    ris_miso --> reset_method
    ris_miso --> step_method
    ris_miso --> channel_gen
    
    replay_buffer --> add_method
    replay_buffer --> sample_method
    
    actor_net -->|"action = G + Φ"| step_method
    step_method -->|"state, reward, done"| add_method
    sample_method -->|"batch"| critic_net
    
    main --> learning_curves
    main --> npy_files
    ddpg_class --> models_dir
```

**Component Descriptions:**

- **`main.py`**: Orchestrates the complete training loop, managing episodes, timesteps, and data persistence [main.py:1-200]()
- **`DDPG` class**: Implements the DDPG algorithm with actor-critic architecture and target networks [DDPG.py]()
- **`RIS_MISO` class**: Simulates the wireless communication environment, computing channel responses and sum rate rewards [environment.py]()
- **`ExperienceReplayBuffer` class**: Stores and samples experience tuples (s, a, s', r, done) for off-policy learning [utils.py]()
- **`reproduce.py`**: Loads pre-saved learning curves to regenerate paper figures 4-12 [reproduce.py]()

**Sources**: [main.py](), [DDPG.py](), [environment.py](), [utils.py](), [reproduce.py]()

---

## The Optimization Problem

The system models a wireless communication scenario with the following physical setup:

```mermaid
graph LR
    BS["Base Station (BS)<br/>M = 4 antennas<br/>Transmit power P_t"]
    RIS["Reconfigurable<br/>Intelligent Surface<br/>N elements<br/>(16-256 range)"]
    U1["User 1"]
    U2["User 2"]
    UK["User K<br/>(K = 4 total)"]
    
    BS -->|"Precoding G<br/>ℂ^(M×K)"| RIS
    RIS -->|"Phase shifts Φ<br/>ℂ^(N×N)"| U1
    RIS -->|"Reflected signals"| U2
    RIS -->|"H_2: RIS→Users"| UK
    
    BS -.->|"H_1: BS→RIS<br/>ℂ^(N×M)"| RIS
```

**System Parameters** (from [README.md:84-100]()):

| Parameter | Symbol | Default | Description |
|-----------|--------|---------|-------------|
| Antennas | M | 4 | Base station antennas |
| RIS Elements | N | varies | Reflecting elements (experiment: 16-256) |
| Users | K | 4 | Single-antenna users |
| Transmit Power | P_t | varies | Constraint in dB (experiment: -10 to 30) |
| AWGN Variance | σ² | 0.01 | Channel noise variance |

**Channel Model:**
- **H_1** ∈ ℂ^(N×M): Channel from base station to RIS (Rayleigh fading)
- **H_2** ∈ ℂ^(N×K): Channel from RIS to users (Rayleigh fading)
- Channels are regenerated each episode via `RIS_MISO.reset()` [environment.py]()
- Optional channel estimation error can be enabled via `channel_est_error` flag [README.md:9]()

**State Space**: Concatenation of real and imaginary parts of H_1 and H_2 flattened into a vector

**Action Space**: Continuous, representing the concatenated real/imaginary components of G and Φ

**Reward Signal**: Sum rate Σ_k log₂(1 + SINR_k), where SINR_k depends on received signal power, interference, and noise

**Sources**: [README.md:84-100](), [environment.py]()

---

## DDPG Algorithm Overview

The system implements the Deep Deterministic Policy Gradient (DDPG) algorithm, an actor-critic method suitable for continuous control problems. DDPG is chosen because:

1. **Continuous Action Spaces**: Precoding matrices and phase shifts are continuous-valued
2. **Deterministic Policies**: Enables efficient gradient computation through the actor network
3. **Off-Policy Learning**: Experience replay improves sample efficiency

**Core Algorithm Components:**

```mermaid
graph TB
    state["State s<br/>(channel matrices H_1, H_2)"]
    actor["Actor Network μ(s|θ^μ)<br/>State → Action<br/>(G, Φ)"]
    env["RIS_MISO Environment<br/>step(action)"]
    reward["Reward r<br/>(sum rate)"]
    next_state["Next state s'"]
    
    buffer["Experience Replay Buffer<br/>ExperienceReplayBuffer<br/>Capacity: 100,000"]
    
    critic["Critic Network Q(s,a|θ^Q)<br/>State,Action → Q-value"]
    target_actor["Target Actor μ'(s|θ^μ')"]
    target_critic["Target Critic Q'(s,a|θ^Q')"]
    
    state --> actor
    actor -->|"action a"| env
    env --> reward
    env --> next_state
    
    state -->|"transition"| buffer
    reward -->|"(s,a,s',r,done)"| buffer
    next_state -->|"tuple"| buffer
    
    buffer -->|"sample batch"| critic
    buffer -->|"sample batch"| target_actor
    target_actor -->|"a' = μ'(s')"| target_critic
    target_critic -->|"y = r + γQ'(s',a')"| critic
    
    critic -->|"TD error"| actor
    actor -.->|"Soft update<br/>τ = 0.001"| target_actor
    critic -.->|"Soft update<br/>τ = 0.001"| target_critic
```

**Update Mechanisms:**

1. **Critic Update**: Minimize TD error (y - Q(s,a))² where y = r + γ·Q'(s', μ'(s'))
2. **Actor Update**: Maximize expected Q-value ∇_θ^μ Q(s, μ(s|θ^μ))
3. **Target Network Soft Update**: θ' ← τθ + (1-τ)θ', with τ = 0.001 [README.md:98]()

**Stability Considerations**: The system employs off-policy learning, function approximation, and bootstrapping—the "deadly triad" that can cause divergence. Training duration should be limited to ~10,000 timesteps per episode to mitigate this [README.md:12]().

**Sources**: [README.md:3](), [README.md:98-100](), [DDPG.py]()

---

## System Workflow

The following sequence illustrates a complete training cycle with specific code references:

```mermaid
sequenceDiagram
    participant User
    participant main_py as "main.py"
    participant DDPG_cls as "DDPG class"
    participant Actor as "Actor.forward()"
    participant RIS_MISO_cls as "RIS_MISO class"
    participant Buffer as "ExperienceReplayBuffer"
    participant FileSystem as "File I/O"
    
    User->>main_py: "python main.py --args"
    main_py->>main_py: "Parse args<br/>(M, N, K, power_t, lr, decay)"
    
    main_py->>RIS_MISO_cls: "env = RIS_MISO(args)"
    RIS_MISO_cls-->>main_py: "state_dim, action_dim"
    
    main_py->>DDPG_cls: "agent = DDPG(state_dim, action_dim, ...)"
    DDPG_cls-->>main_py: "Initialized with 4 networks"
    
    main_py->>Buffer: "buffer = ExperienceReplayBuffer(100000)"
    
    loop "num_eps episodes"
        main_py->>RIS_MISO_cls: "state = env.reset()"
        RIS_MISO_cls->>RIS_MISO_cls: "_generate_channel()<br/>Create H_1, H_2"
        RIS_MISO_cls-->>main_py: "state (flattened channels)"
        
        loop "num_time_steps_per_eps"
            main_py->>main_py: "state_whitened = whiten(state)"
            main_py->>DDPG_cls: "action = agent.select_action(state)"
            DDPG_cls->>Actor: "forward(state)"
            Actor->>Actor: "Power normalization<br/>Phase normalization"
            Actor-->>DDPG_cls: "action"
            DDPG_cls-->>main_py: "action + exploration_noise"
            
            main_py->>RIS_MISO_cls: "next_state, reward, done = env.step(action)"
            RIS_MISO_cls->>RIS_MISO_cls: "Update G, Φ<br/>Compute H_eff = H_2^H·Φ·H_1<br/>Calculate SINR<br/>Sum rate = Σlog₂(1+SINR_k)"
            RIS_MISO_cls-->>main_py: "next_state, reward, done"
            
            main_py->>Buffer: "buffer.add(state, action, next_state, reward, done)"
            
            alt "buffer size > batch_size"
                main_py->>DDPG_cls: "agent.update_parameters(buffer, batch_size)"
                DDPG_cls->>Buffer: "batch = buffer.sample(batch_size)"
                Buffer-->>DDPG_cls: "transitions"
                DDPG_cls->>DDPG_cls: "Compute TD targets<br/>Update critic (MSE loss)<br/>Update actor (policy gradient)<br/>Soft update targets (τ=0.001)"
            end
        end
        
        main_py->>FileSystem: "Save episode rewards<br/>to .npy file"
    end
    
    alt "save_model flag"
        main_py->>DDPG_cls: "agent.save(filename)"
        DDPG_cls->>FileSystem: "Save 4 networks + 2 optimizers"
    end
```

**Key Code Paths:**

- Training loop: [main.py:~100-200]()
- State whitening: Applied before action selection to normalize channel matrices
- Action selection: [DDPG.py]() `select_action()` method adds Gaussian exploration noise
- Environment step: [environment.py]() computes effective channel H_eff = H_2^H·Φ·H_1 and sum rate
- Parameter updates: [DDPG.py]() `update_parameters()` performs actor-critic updates with target network soft updates

**Sources**: [main.py](), [DDPG.py](), [environment.py](), [utils.py]()

---

## Key Features

### 1. Experiment Types

The system supports five experiment configurations via the `--experiment_type` argument:

| Type | Purpose | Parameter Varied |
|------|---------|------------------|
| `custom` | User-defined configuration | All parameters customizable |
| `power` | Transmit power analysis | `power_t` ∈ {-10, 0, 10, 20, 30} dB |
| `rsi_elements` | RIS size analysis | `num_RIS_elements` (various N values) |
| `learning_rate` | Optimizer tuning | `lr` ∈ {1e-5, 1e-4, 1e-3, 1e-2} |
| `decay` | Regularization tuning | `decay` ∈ {1e-6, 1e-5, 1e-4, 1e-3} |

**Sources**: [README.md:56-69](), [main.py]()

### 2. Result Reproduction

The `reproduce.py` script enables regeneration of Figures 4-12 from the original research paper using pre-saved learning curves:

```bash
python reproduce.py --figure_num 4
```

This loads corresponding `.npy` files from `./Learning Curves/` and generates publication-quality plots.

**Sources**: [README.md:40-50](), [reproduce.py]()

### 3. Recent Improvements (Updated Repository)

Key enhancements documented in [README.md:7-14]():

- **Reduced Computational Complexity**: Fixed channel matrix computation reducing unnecessary operations
- **Realistic Channel Estimation**: Optional AWGN noise via `channel_est_error` flag
- **Corrected Power Computations**: Power entities now properly scalar and real-valued
- **Enhanced Data Format**: Results saved as `(num_episodes, num_timesteps)` arrays for per-episode analysis
- **Training Recommendations**: Reduced timesteps (~10,000) to mitigate deadly triad divergence

### 4. Model Persistence

Trained models can be saved and loaded:

```bash
# Save during training
python main.py --save_model ...

# Load for continued training or inference
python main.py --load_model path/to/model ...
```

Models are saved in `./Models/` containing:
- Actor network weights
- Critic network weights  
- Actor optimizer state
- Critic optimizer state

**Sources**: [README.md:81-82](), [main.py](), [DDPG.py]()

---

## Repository Structure

The codebase follows a modular organization:

```
RIS-MISO-Deep-Reinforcement-Learning/
├── main.py                    # Training orchestrator and entry point
├── reproduce.py               # Paper figure reproduction script
├── DDPG.py                   # DDPG algorithm implementation
├── environment.py            # RIS_MISO environment simulation
├── utils.py                  # Experience replay buffer
├── requirements.txt          # Python dependencies
├── README.md                # Documentation and usage guide
├── Learning Curves/         # Training results organized by experiment type
│   ├── custom/
│   ├── power/
│   ├── rsi_elements/
│   ├── learning_rate/
│   └── decay/
├── Learning Figures/        # Reproduced paper figures
└── Models/                  # Saved network checkpoints
```

**Sources**: [README.md](), repository structure analysis

---

## Technical Foundation

The system is built on the following software stack:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.x | Core language |
| PyTorch | 1.10.0 | Deep learning framework (neural networks, GPU acceleration) |
| NumPy | 1.21.4 | Numerical computing (array operations, channel generation) |
| SciPy | 1.5.4 | Scientific computing utilities |
| Matplotlib | 3.3.4 | Visualization and plotting |

For installation instructions, see [Installation and Dependencies](#2.1). For detailed network architecture specifications, see [Neural Network Architecture](#5.2).

**Sources**: [README.md:21-27](), [requirements.txt]()

---

## Next Steps

- **New Users**: Begin with [Quick Start Guide](#2.2) to run your first training experiment
- **Researchers**: Review [Wireless Communication Model](#5.1) for mathematical formulation details
- **Developers**: See [System Architecture](#3) for component interactions and [Project Structure](#8.1) for code organization
- **Advanced Users**: Explore [Phase-Dependent Amplitude Model](#7.1) for realistic RIS reflection modeling

**Sources**: [README.md]()

---

