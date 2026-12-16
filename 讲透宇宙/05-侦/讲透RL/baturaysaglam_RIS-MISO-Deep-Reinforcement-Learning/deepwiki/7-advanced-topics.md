<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 7 Advanced Topics · fetched 2026-12-07 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers advanced usage patterns, model extensions, and deployment considerations for the RIS-MISO Deep Reinforcement Learning system. These topics are intended for users who have completed basic training experiments (see [Getting Started](#2)) and understand the core architecture (see [System Architecture](#3)).

For fundamental configuration and training procedures, refer to [Usage Guide](#4). For understanding the underlying algorithms and stability concerns, see [Technical Details](#5).

---

## Overview

The system supports several advanced features beyond basic DDPG training:

| Feature | Purpose | Complexity Level |
|---------|---------|------------------|
| Phase-Dependent Amplitude (PDA) Model | Realistic RIS reflection modeling | Advanced |
| Model Persistence | Save/load trained agents | Intermediate |
| Channel Estimation Error | Simulate imperfect CSI | Intermediate |
| Custom Experiment Design | Fine-grained parameter sweeps | Intermediate |

**Sources**: [README.md:1-115]()

---

## Phase-Dependent Amplitude (PDA) Model

### Motivation and Limitations of Ideal Reflection

The current implementation assumes **ideal reflections** at the RIS, where each reflecting element applies only a phase shift without amplitude attenuation. Mathematically, each diagonal element of the phase shift matrix Φ has the form:

```
Φ[n,n] = e^(jθ_n)  where |Φ[n,n]| = 1
```

This assumption simplifies the optimization problem but does not reflect physical reality. Real RIS elements exhibit **phase-dependent amplitude (PDA)** behavior, where the reflection amplitude depends on the chosen phase shift:

```
Φ[n,n] = α(θ_n) · e^(jθ_n)  where 0 ≤ α(θ_n) ≤ 1
```

The amplitude scaling factor α(θ_n) varies between 0 and 1 based on the phase configuration, introducing a fundamental trade-off between phase control and signal strength.

### PDA Model Extension

An extended implementation addressing this limitation is available in a separate repository:

- **Paper**: [Reconfigurable Intelligent Surface Assisted Multiuser MISO Systems with Phase-Dependent Amplitude Reflection Model](https://arxiv.org/abs/2211.09702)
- **Repository**: [RIS-MISO-PDA-Deep-Reinforcement-Learning](https://github.com/baturaysaglam/RIS-MISO-PDA-Deep-Reinforcement-Learning)
- **Novel Contribution**: Custom DRL algorithm designed for coupled phase-amplitude optimization

```mermaid
graph TB
    subgraph "Ideal Model (Current Repository)"
        ideal_ris["RIS Element n"]
        ideal_phase["Phase Shift: θ_n"]
        ideal_amp["Amplitude: |Φ[n,n]| = 1"]
        
        ideal_ris --> ideal_phase
        ideal_ris --> ideal_amp
    end
    
    subgraph "PDA Model (Extended Repository)"
        pda_ris["RIS Element n"]
        pda_phase["Phase Shift: θ_n"]
        pda_amp["Amplitude: α(θ_n) ∈ [0,1]"]
        pda_coupling["Coupling Function α(θ)"]
        
        pda_ris --> pda_phase
        pda_ris --> pda_amp
        pda_phase --> pda_coupling
        pda_coupling --> pda_amp
    end
    
    subgraph "Optimization Challenge"
        challenge["Trade-off: Desired Phase vs Signal Strength"]
        solution["Novel DRL Algorithm Handles Coupled Optimization"]
    end
    
    ideal_amp -.unrealistic.-> challenge
    pda_amp -.realistic.-> challenge
    challenge --> solution
```

**Diagram: Comparison of Ideal vs PDA Reflection Models**

### When to Use PDA Model

| Use Case | Recommended Model |
|----------|-------------------|
| Academic benchmarking against existing papers | Ideal (current repo) |
| Proof-of-concept algorithm development | Ideal (current repo) |
| Realistic system simulation for deployment | PDA (extended repo) |
| Hardware validation and prototyping | PDA (extended repo) |
| Publication requiring physical accuracy | PDA (extended repo) |

The PDA model requires significantly more sophisticated neural network architectures and training procedures due to the coupled optimization problem. Refer to the extended repository for implementation details.

**Sources**: [README.md:13-13]()

---

## Model Persistence and Deployment

The system provides functionality to save trained models and reload them for inference or continued training. This enables deployment scenarios and iterative training workflows.

### Saving Models

To save model checkpoints during training, use the `--save_model` flag:

```bash
python main.py \
    --experiment_type custom \
    --num_antennas 4 \
    --num_RIS_elements 16 \
    --num_users 3 \
    --save_model
```

This creates four files in the `./Models/` directory with the naming pattern `{filename}_{component}`:

```mermaid
graph LR
    subgraph "Model Checkpoint Components"
        base["Base Filename: M_N_K_power_lr_decay"]
        
        actor["filename_actor<br/>Actor network weights"]
        critic["filename_critic<br/>Critic network weights"]
        actor_opt["filename_actor_optimizer<br/>Adam optimizer state (m, v)"]
        critic_opt["filename_critic_optimizer<br/>Adam optimizer state (m, v)"]
    end
    
    base --> actor
    base --> critic
    base --> actor_opt
    base --> critic_opt
    
    subgraph "Persistence Details"
        state_dict["PyTorch state_dict format"]
        includes["Includes: weights, biases, batch norm params"]
        momentum["Optimizer: momentum buffers, learning rates"]
    end
    
    actor --> state_dict
    critic --> state_dict
    actor_opt --> momentum
    critic_opt --> momentum
    state_dict --> includes
```

**Diagram: Model Checkpoint File Structure**

### Loading Models

To resume training or perform inference with a saved model:

```bash
python main.py \
    --experiment_type custom \
    --num_antennas 4 \
    --num_RIS_elements 16 \
    --num_users 3 \
    --load_model "4_16_3_20_0.001_1e-05"
```

The `--load_model` argument expects the base filename (without component suffixes). The system automatically loads all four components.

### Model Loading Sequence

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant ddpg as "DDPG Agent"
    participant fs as "File System"
    participant torch as "PyTorch"
    
    main->>ddpg: Initialize agent (state_dim, action_dim)
    ddpg->>ddpg: Create Actor & Critic networks
    ddpg->>ddpg: Create optimizers
    
    main->>ddpg: load(filename)
    
    ddpg->>fs: Open {filename}_actor
    fs-->>ddpg: Actor state_dict
    ddpg->>torch: actor.load_state_dict()
    
    ddpg->>fs: Open {filename}_critic
    fs-->>ddpg: Critic state_dict
    ddpg->>torch: critic.load_state_dict()
    
    ddpg->>fs: Open {filename}_actor_optimizer
    fs-->>ddpg: Optimizer state_dict
    ddpg->>torch: actor_optimizer.load_state_dict()
    
    ddpg->>fs: Open {filename}_critic_optimizer
    fs-->>ddpg: Optimizer state_dict
    ddpg->>torch: critic_optimizer.load_state_dict()
    
    ddpg-->>main: Model loaded, ready for training/inference
```

**Diagram: Model Loading Workflow**

### Deployment Considerations

When deploying trained models for inference:

1. **Network Architecture Consistency**: Ensure the deployment environment uses identical network architectures defined in `DDPG.py`. The state and action dimensions must match the training configuration.

2. **Normalization Parameters**: If state whitening was used during training (see [environment.py:whitening_function]()), the same normalization statistics must be applied at inference time.

3. **Action Denormalization**: The Actor network outputs normalized actions in range [-1, 1]. These must be converted to physical quantities:
   - Precoding matrix G: Scale to satisfy power constraint
   - Phase shifts Φ: Map to [0, 2π] range

4. **Target Networks**: For inference-only scenarios, only the Actor network is required. The Critic and target networks are used exclusively during training.

### Example: Inference-Only Setup

To use a trained model for generating optimal precoding and phase shifts without further training:

```python
# Pseudo-code for inference usage
from DDPG import DDPG

# Initialize agent with trained model
agent = DDPG(state_dim, action_dim, M, N, K, lr=0, decay=0, tau=0)
agent.load("path/to/model/4_16_3_20_0.001_1e-05")

# Set to evaluation mode
agent.actor.eval()

# Given current channel state
state = environment.get_current_state()
state_normalized = whitening_function(state)

# Generate action (no exploration noise)
with torch.no_grad():
    action = agent.select_action(state_normalized)
    
# Extract G and Φ from action
G_optimal, Phi_optimal = extract_precoding_and_phase(action)
```

**Sources**: [README.md:81-83](), [main.py:save_model_flag](), [DDPG.py:save_and_load_methods]()

---

## Channel Estimation Error

Real wireless systems do not have perfect Channel State Information (CSI). The system supports simulating imperfect channel estimates through the `channel_est_error` parameter.

### Enabling Noisy Channel Estimates

Channel noise can be enabled by modifying the environment initialization in [main.py]():

```python
# In main.py, when creating the environment
env = RIS_MISO(
    num_antennas=args.num_antennas,
    num_RIS_elements=args.num_RIS_elements,
    num_users=args.num_users,
    awgn_var=args.awgn_var,
    channel_est_error=True  # Enable channel estimation error
)
```

### Channel Noise Model

When enabled, additive Gaussian noise is applied to the channel matrices H₁ and H₂:

```
H₁_estimated = H₁_true + η₁
H₂_estimated = H₂_true + η₂

where η₁, η₂ ~ CN(0, σ²_est)
```

The estimation error variance σ²_est is controlled by the `awgn_var` parameter, modeling the quality of channel estimation algorithms.

### Impact on Performance

```mermaid
graph TB
    subgraph "Perfect CSI Scenario"
        perfect_h["True Channels: H₁, H₂"]
        perfect_agent["DDPG Agent"]
        perfect_action["Optimal Action: G, Φ"]
        perfect_reward["High Sum Rate"]
        
        perfect_h --> perfect_agent
        perfect_agent --> perfect_action
        perfect_action --> perfect_reward
    end
    
    subgraph "Imperfect CSI Scenario"
        noisy_h["Estimated Channels: Ĥ₁, Ĥ₂"]
        error["Estimation Error: η₁, η₂"]
        noisy_agent["DDPG Agent"]
        noisy_action["Suboptimal Action: Ĝ, Φ̂"]
        noisy_reward["Lower Sum Rate"]
        
        noisy_h --> noisy_agent
        error --> noisy_h
        noisy_agent --> noisy_action
        noisy_action --> noisy_reward
    end
    
    subgraph "Training Considerations"
        robust["Agent must learn robust policies"]
        generalization["Better generalization to real systems"]
    end
    
    noisy_reward --> robust
    robust --> generalization
```

**Diagram: Impact of Channel Estimation Error**

Enabling channel estimation error:
- **Decreases**: Achievable sum rate due to suboptimal beamforming
- **Increases**: Training difficulty and required episodes
- **Improves**: Robustness and real-world applicability

**Sources**: [README.md:9-9](), [environment.py:channel_estimation]()

---

## Advanced Training Considerations

### The Deadly Triad and Training Duration

As documented in [README.md:12](), the DDPG algorithm combines three elements that can lead to training instability:

1. **Off-policy learning**: Using experience replay buffer (see [Technical Details](#5.3))
2. **Function approximation**: Deep neural networks for Actor and Critic
3. **Bootstrapping**: TD learning with target networks

This combination, known as the **deadly triad**, can cause sudden divergence even after apparently stable training.

```mermaid
graph TB
    subgraph "Deadly Triad Components"
        offpolicy["Off-Policy Learning<br/>Experience Replay Buffer"]
        function["Function Approximation<br/>Deep Neural Networks"]
        bootstrap["Bootstrapping<br/>TD Target Networks"]
        
        offpolicy --> deadly
        function --> deadly
        bootstrap --> deadly
        
        deadly["Deadly Triad<br/>Instability Risk"]
    end
    
    subgraph "Manifestation in Training"
        stable["Stable Training<br/>Episodes 0-8000"]
        sudden["Sudden Divergence<br/>Episode 8500"]
        infeasible["Infeasible Values<br/>Unbounded Q-values"]
        
        stable --> sudden
        sudden --> infeasible
    end
    
    subgraph "Mitigation Strategies"
        shorter["Shorter Training Duration<br/>~10,000 timesteps/episode"]
        early_stop["Early Stopping<br/>Monitor for divergence"]
        checkpoint["Frequent Checkpointing<br/>Rollback if divergence"]
        
        deadly -.causes.-> sudden
    end
    
    shorter --> mitigation["Reduced Divergence Risk"]
    early_stop --> mitigation
    checkpoint --> mitigation
```

**Diagram: Deadly Triad and Mitigation Strategies**

### Recommended Training Parameters

Based on the updated computational complexity improvements:

| Parameter | Previous Recommendation | Current Recommendation | Reason |
|-----------|------------------------|----------------------|--------|
| `num_time_steps_per_eps` | 20,000 | ~10,000 | Reduced complexity enables faster convergence |
| `num_eps` | 5,000 | 3,000-5,000 | Sufficient for convergence with new implementation |
| Training duration | ~8-12 hours | ~4-6 hours | Computational improvements |

**Warning**: Increasing training duration beyond 10,000 timesteps per episode significantly increases the risk of catastrophic divergence. Monitor learning curves closely for sudden spikes in reward magnitude.

**Sources**: [README.md:7-12]()

---

## Custom Experiment Configuration

For advanced users designing custom parameter sweeps beyond the five predefined experiment types (see [Experiments and Results](#6)).

### Creating Custom Experiments

The `--experiment_type custom` mode allows arbitrary parameter combinations:

```bash
python main.py \
    --experiment_type custom \
    --num_antennas 8 \
    --num_RIS_elements 64 \
    --num_users 5 \
    --power_t 25 \
    --lr 0.0005 \
    --decay 0.00005 \
    --tau 0.005 \
    --num_time_steps_per_eps 10000 \
    --num_eps 3000 \
    --batch_size 32 \
    --save_model
```

### Output File Naming

Custom experiments generate output files with names encoding all hyperparameters:

```
{M}_{N}_{K}_{power_t}_{lr}_{decay}.npy
```

Example: `8_64_5_25_0.0005_5e-05.npy`

### Parameter Sweep Automation

For systematic parameter sweeps:

```bash
#!/bin/bash
# Example: Sweep over number of RIS elements

for N in 16 32 64 128; do
    python main.py \
        --experiment_type custom \
        --num_antennas 4 \
        --num_RIS_elements $N \
        --num_users 3 \
        --power_t 20 \
        --save_model
done
```

Results are saved in `./Learning Curves/custom/` with unique filenames for each configuration.

### Analysis of Custom Results

Custom experiment results can be loaded and analyzed:

```python
import numpy as np
import matplotlib.pyplot as plt

# Load results
results = np.load('./Learning Curves/custom/8_64_5_25_0.0005_5e-05.npy')
# Shape: (num_episodes, num_timesteps_per_episode)

# Extract specific episode
episode_50_rewards = results[50, :]

# Compute moving average
window = 100
moving_avg = np.convolve(episode_50_rewards, 
                         np.ones(window)/window, 
                         mode='valid')

# Plot learning curve
plt.plot(moving_avg)
plt.xlabel('Timestep')
plt.ylabel('Average Reward')
plt.title('Episode 50 Learning Curve')
plt.show()
```

**Sources**: [README.md:52-101](), [main.py:argument_parsing]()

---

## Summary

This page covered four advanced topics:

1. **PDA Model**: A more realistic RIS reflection model available in an extended repository, necessary for physically accurate simulations
2. **Model Persistence**: Saving and loading trained models for deployment and iterative training
3. **Channel Estimation Error**: Simulating imperfect CSI for robust policy learning
4. **Advanced Training**: Understanding the deadly triad instability and recommended mitigation strategies

For deployment scenarios, refer to [Model Persistence and Deployment](#7.2). For understanding the underlying stability concerns, see [Off-Policy Learning and Stability](#5.3).

**Sources**: [README.md:1-115]()

---

