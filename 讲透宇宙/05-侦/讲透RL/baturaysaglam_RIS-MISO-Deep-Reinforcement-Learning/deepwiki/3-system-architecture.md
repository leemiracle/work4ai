<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 3 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG.py](DDPG.py)
- [README.md](README.md)
- [environment.py](environment.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This document describes the overall software architecture of the RIS-MISO Deep Reinforcement Learning system, explaining how the core modules interact to implement a DDPG-based optimization framework for wireless communication systems. We focus on the structural relationships between components and the flow of control and data through the system.

For detailed implementation specifics of individual components, see [Core Components](#3.1). For usage patterns and configuration options, see [Usage Guide](#4). For the underlying wireless communication model, see [Technical Details](#5).

---

## Architectural Layers

The system follows a three-layer architecture separating concerns between user interaction, learning algorithm, and problem domain simulation.

**Layer 1: Entry Points and Orchestration**

The top layer provides command-line interfaces through two entry points:
- [`main.py`](main.py:1-164)() - Orchestrates complete training runs from initialization through model persistence
- `reproduce.py` - Regenerates published results by loading pre-computed learning curves

**Layer 2: Learning Algorithm**

The core algorithm layer implements the DDPG reinforcement learning algorithm in [`DDPG.py`](DDPG.py:1-180)(). This module contains three neural network classes:
- `Actor` - Policy network that maps states to actions (precoding matrices and phase shifts)
- `Critic` - Value network that estimates Q-values for state-action pairs
- `DDPG` - Algorithm coordinator managing both networks, their targets, and the update procedure

**Layer 3: Problem Domain Environment**

The environment layer simulates the RIS-assisted wireless communication system in [`environment.py`](environment.py:1-133)(). The `RIS_MISO` class models:
- Channel generation using Rayleigh fading
- Signal propagation through the reconfigurable intelligent surface
- Reward computation based on system sum rate
- State representation combining channel matrices, power levels, and current control variables

**Supporting Infrastructure**

[`utils.py`]() provides the `ExperienceReplayBuffer` class for off-policy learning, storing and sampling transitions for batch training.

**Diagram: Three-Layer Architecture**

```mermaid
graph TB
    subgraph "Layer 1: Entry Points"
        main["main.py"]
        reproduce["reproduce.py"]
    end
    
    subgraph "Layer 2: Learning Algorithm (DDPG.py)"
        ddpg_class["DDPG class"]
        actor["Actor(nn.Module)"]
        critic["Critic(nn.Module)"]
        actor_target["actor_target"]
        critic_target["critic_target"]
        
        ddpg_class --> actor
        ddpg_class --> critic
        ddpg_class --> actor_target
        ddpg_class --> critic_target
    end
    
    subgraph "Layer 3: Environment (environment.py)"
        ris_miso["RIS_MISO class"]
        reset_fn["reset()"]
        step_fn["step(action)"]
        compute_reward["_compute_reward()"]
        compute_h2_tilde["_compute_H_2_tilde()"]
        
        ris_miso --> reset_fn
        ris_miso --> step_fn
        ris_miso --> compute_reward
        ris_miso --> compute_h2_tilde
    end
    
    subgraph "Supporting Infrastructure (utils.py)"
        replay_buffer["ExperienceReplayBuffer"]
        add_fn["add()"]
        sample_fn["sample()"]
        
        replay_buffer --> add_fn
        replay_buffer --> sample_fn
    end
    
    main --> ddpg_class
    main --> ris_miso
    main --> replay_buffer
    reproduce -.reads.-> output_files["./Learning Curves/"]
    
    actor --> |"forward(state)"| action["action"]
    critic --> |"forward(state, action)"| q_value["Q-value"]
    
    action --> step_fn
    step_fn --> |"next_state, reward"| replay_buffer
    sample_fn --> |"batch"| ddpg_class
```

**Sources:** [main.py:1-164](), [DDPG.py:1-180](), [environment.py:1-133](), [README.md:1-115]()

---

## Module Relationships and Dependencies

The system exhibits clear dependency relationships with minimal coupling between layers.

### Import Structure

[`main.py`](main.py:7-10)() imports the three core modules:
```python
import DDPG
import utils
import environment
```

Each module has minimal external dependencies:
- **DDPG.py**: Depends on PyTorch (`torch`, `torch.nn`), NumPy, and Python's `copy` module
- **environment.py**: Depends only on NumPy for array operations and complex number support
- **utils.py**: Depends only on NumPy (not shown in provided files but referenced in main.py)

### Instantiation Flow

The orchestration in [`main.py`](main.py:65-101)() follows this initialization sequence:

1. **Environment instantiation** [`main.py:65`](main.py:65)():
   ```python
   env = environment.RIS_MISO(args.num_antennas, args.num_RIS_elements, 
                               args.num_users, AWGN_var=args.awgn_var)
   ```
   This creates the simulation environment and determines `state_dim` and `action_dim`.

2. **Agent instantiation** [`main.py:95`](main.py:95)():
   ```python
   agent = DDPG.DDPG(**kwargs)
   ```
   The DDPG constructor [`DDPG.py:100-117`](DDPG.py:100-117)() creates four neural networks (actor, actor_target, critic, critic_target) and their optimizers.

3. **Replay buffer instantiation** [`main.py:101`](main.py:101)():
   ```python
   replay_buffer = utils.ExperienceReplayBuffer(state_dim, action_dim, 
                                                 max_size=args.buffer_size)
   ```

**Diagram: Component Dependencies**

```mermaid
graph LR
    subgraph "External Libraries"
        torch["torch<br/>(PyTorch 1.10.0)"]
        numpy["numpy<br/>(1.21.4)"]
        scipy["scipy<br/>(1.5.4)"]
        matplotlib["matplotlib<br/>(3.3.4)"]
    end
    
    subgraph "Core Modules"
        main_py["main.py<br/>Orchestrator"]
        ddpg_py["DDPG.py<br/>Actor, Critic, DDPG"]
        env_py["environment.py<br/>RIS_MISO"]
        utils_py["utils.py<br/>ExperienceReplayBuffer"]
    end
    
    subgraph "Configuration"
        argparse["argparse<br/>CLI arguments"]
        kwargs["kwargs dict<br/>state_dim, action_dim<br/>M, N, K, power_t<br/>lr, decay, tau"]
    end
    
    subgraph "Outputs"
        npy_files[".npy files<br/>./Learning Curves/"]
        models_dir["Model checkpoints<br/>./Models/"]
    end
    
    main_py --> argparse
    argparse --> kwargs
    
    main_py --> ddpg_py
    main_py --> env_py
    main_py --> utils_py
    
    ddpg_py --> torch
    ddpg_py --> numpy
    env_py --> numpy
    utils_py --> numpy
    main_py --> numpy
    
    main_py --> npy_files
    ddpg_py --> models_dir
    
    kwargs --> ddpg_py
    kwargs --> env_py
```

**Sources:** [main.py:1-164](), [DDPG.py:1-180](), [environment.py:1-133](), [requirements.txt (referenced in README.md:21-27)]()

---

## Core Interaction Patterns

The system implements two primary interaction patterns: the training loop and the parameter update cycle.

### Training Loop Pattern

The training loop in [`main.py:108-161`](main.py:108-161)() follows an episode-based structure:

| Step | Function Call | Module | Purpose |
|------|--------------|--------|---------|
| 1 | `env.reset()` | environment.py | Generate new channel realizations H_1, H_2 |
| 2 | `whiten(state)` | main.py:13-14 | Normalize state to zero mean, unit variance |
| 3 | `agent.select_action(state)` | DDPG.py:119-125 | Actor network forward pass |
| 4 | `env.step(action)` | environment.py:99-129 | Simulate transmission, compute reward |
| 5 | `replay_buffer.add(...)` | utils.py | Store transition |
| 6 | `agent.update_parameters(...)` | DDPG.py:127-161 | Batch learning from buffer |

### Parameter Update Cycle

The DDPG update procedure [`DDPG.py:127-161`](DDPG.py:127-161)() implements the actor-critic algorithm:

1. **Sample batch** from replay buffer
2. **Compute target Q-values** using target networks:
   ```
   Q_target = reward + γ * Q_target(next_state, actor_target(next_state))
   ```
3. **Update critic** by minimizing MSE between current Q and target Q
4. **Update actor** by maximizing expected Q-value (policy gradient)
5. **Soft update targets** using τ = 0.001:
   ```
   θ_target ← τ * θ + (1 - τ) * θ_target
   ```

**Diagram: Training Loop Execution Flow**

```mermaid
sequenceDiagram
    participant main as main.py
    participant agent as DDPG instance
    participant actor as Actor network
    participant critic as Critic network
    participant env as RIS_MISO instance
    participant buffer as ExperienceReplayBuffer
    
    main->>env: reset()
    env-->>env: Generate H_1, H_2 channels
    env-->>main: state (channels + power)
    
    loop timestep in episode
        main->>main: whiten(state)
        main->>agent: select_action(state)
        agent->>actor: forward(state)
        actor-->>agent: action (G, Φ)
        agent-->>main: action
        
        main->>env: step(action)
        env->>env: Update G, Φ matrices
        env->>env: _compute_H_2_tilde()
        env->>env: _compute_reward(Φ)
        env-->>main: next_state, reward, done
        
        main->>buffer: add(state, action, next_state, reward, done)
        
        main->>agent: update_parameters(buffer, batch_size)
        agent->>buffer: sample(batch_size)
        buffer-->>agent: batch transitions
        agent->>critic: forward(state, action)
        agent->>critic: forward(next_state, actor_target(next_state))
        agent->>critic: optimizer.step()
        agent->>actor: optimizer.step()
        agent->>agent: soft_update_targets(τ)
    end
    
    main->>main: np.save() to ./Learning Curves/
```

**Sources:** [main.py:108-161](), [DDPG.py:127-161](), [environment.py:44-129]()

---

## State and Action Representations

The system uses flattened NumPy arrays for state and action representations to interface between the environment and neural networks.

### State Vector Composition

The state constructed in [`environment.py:71-72`](environment.py:71-72)() and [`environment.py:123`](environment.py:123)() has dimension:

```
state_dim = 2*K + 2*(L*M + L*K) + 2*M*K + 2*L
          = power_size + channel_size + action_dim
```

| Component | Elements | Description |
|-----------|----------|-------------|
| Previous action G (real) | M×K | Real parts of precoding matrix |
| Previous action G (imag) | M×K | Imaginary parts of precoding matrix |
| Previous action Φ (real) | L | Real parts of phase shift diagonal |
| Previous action Φ (imag) | L | Imaginary parts of phase shift diagonal |
| Transmit power | K | Per-user transmit power levels |
| Received power | K | Per-user received power levels |
| H_1 channel (real) | L×M | Real parts of BS→RIS channel |
| H_1 channel (imag) | L×M | Imaginary parts of BS→RIS channel |
| H_2 channel (real) | L×K | Real parts of RIS→Users channel |
| H_2 channel (imag) | L×K | Imaginary parts of RIS→Users channel |

### Action Vector Composition

The action produced by [`Actor.forward()`](DDPG.py:54-74)() has dimension:

```
action_dim = 2*M*K + 2*L
```

| Component | Elements | Description | Normalization |
|-----------|----------|-------------|---------------|
| G (real) | M×K | Real parts of precoding | Power-normalized via `compute_power()` |
| G (imag) | M×K | Imaginary parts of precoding | Power-normalized via `compute_power()` |
| Φ (real) | L | Real parts of phase shifts | Phase-normalized via `compute_phase()` |
| Φ (imag) | L | Imaginary parts of phase shifts | Phase-normalized via `compute_phase()` |

The Actor network applies custom normalization in [`DDPG.py:64-74`](DDPG.py:64-74)() to ensure:
1. Transmit power constraint: `tr(G^H * G) ≤ power_t`
2. Phase constraint: `|Φ_n| = 1` for all RIS elements n

**Sources:** [environment.py:24-29](), [environment.py:71-72](), [DDPG.py:34-74]()

---

## Configuration and Hyperparameters

Configuration flows from command-line arguments through a kwargs dictionary to initialize both the agent and environment with consistent parameters.

### System Parameters

Defined in [`main.py:35-42`](main.py:35-42)() and passed to `RIS_MISO`:

| Parameter | Argument | Default | Description |
|-----------|----------|---------|-------------|
| M | `--num_antennas` | 4 | Base station antennas |
| N | `--num_RIS_elements` | 4 | RIS elements (L in code) |
| K | `--num_users` | 4 | Users (must equal M) |
| power_t | `--power_t` | 30 dB | Transmit power constraint |
| awgn_var | `--awgn_var` | 0.01 | AWGN noise variance |

### Learning Hyperparameters

Defined in [`main.py:44-49`](main.py:44-49)() and passed to `DDPG`:

| Parameter | Argument | Default | Description |
|-----------|----------|---------|-------------|
| lr | `--lr` | 0.001 | Learning rate for Adam optimizer |
| decay | `--decay` | 0.00001 | Weight decay (L2 regularization) |
| τ (tau) | `--tau` | 0.001 | Target network soft update rate |
| γ (discount) | `--discount` | 0.99 | Reward discount factor |

### Training Configuration

Defined in [`main.py:28-31`](main.py:28-31)() and [`main.py:39-40`](main.py:39-40)():

| Parameter | Argument | Default | Description |
|-----------|----------|---------|-------------|
| batch_size | `--batch_size` | 16 | Replay buffer sample size |
| buffer_size | `--buffer_size` | 100000 | Replay buffer capacity |
| num_eps | `--num_eps` | 10 | Training episodes |
| num_time_steps_per_eps | `--num_time_steps_per_eps` | 10000 | Steps per episode |

**Sources:** [main.py:18-50](), [README.md:64-101]()

---

## Output Organization

The system produces two types of persistent outputs organized in separate directories.

### Learning Curves Directory Structure

Results are saved to `./Learning Curves/{experiment_type}/` by [`main.py:59-60`](main.py:59-60)() and [`main.py:160`](main.py:160)():

```
./Learning Curves/
├── custom/
│   └── {M}_{N}_{K}_{power_t}_{lr}_{decay}_episode_{n}.npy
├── power/
│   └── {value}.npy
├── rsi_elements/
│   └── {value}.npy
├── learning_rate/
│   └── {value}.npy
└── decay/
    └── {value}.npy
```

Each `.npy` file contains a list with shape `(num_episodes, num_time_steps_per_episode)` storing instantaneous rewards.

### Model Checkpoints

Model persistence via [`DDPG.save()`](DDPG.py:164-169)() creates four files in `./Models/`:

```
./Models/
├── {filename}_actor           # Actor network parameters
├── {filename}_actor_optimizer # Actor optimizer state (momentum, etc.)
├── {filename}_critic          # Critic network parameters
└── {filename}_critic_optimizer # Critic optimizer state
```

The filename follows the pattern: `{M}_{N}_{K}_{power_t}_{lr}_{decay}` constructed in [`main.py:57`](main.py:57)().

**Sources:** [main.py:57-63](), [main.py:160](), [main.py:162-163](), [DDPG.py:164-169](), [README.md:16-18]()

---

## Design Rationale

Several architectural decisions merit explanation:

**State Whitening:** The `whiten()` function [`main.py:13-14`](main.py:13-14)() normalizes states before feeding them to the actor. This improves neural network training stability by keeping inputs in a consistent range despite varying channel conditions.

**Complex Number Handling:** Since PyTorch doesn't natively support complex-valued gradients, the system represents complex matrices (G, Φ, H_1, H_2) by separating real and imaginary components into separate array elements. The Actor and Critic networks operate on real-valued vectors, with complex reconstructions performed in the environment.

**Constraint Enforcement:** Rather than using constrained optimization, the Actor network enforces power and phase constraints through output normalization [`DDPG.py:64-74`](DDPG.py:64-74)(). This allows unconstrained gradient-based learning while guaranteeing feasible actions.

**Target Networks:** The use of slowly-updated target networks (actor_target, critic_target) is essential for DDPG stability. Without targets, the algorithm suffers from moving target problems where Q-value estimates and policy updates chase each other, causing divergence.

**Off-Policy Learning:** The replay buffer enables off-policy learning, where the agent learns from past experiences collected under different policies. This improves sample efficiency but introduces the "deadly triad" risk mentioned in [README.md:12](README.md:12)().

**Sources:** [main.py:13-14](), [DDPG.py:34-74](), [DDPG.py:100-117](), [README.md:12]()

---

