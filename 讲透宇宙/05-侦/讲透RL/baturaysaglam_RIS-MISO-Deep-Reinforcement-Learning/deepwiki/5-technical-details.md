<!-- source: DeepWiki mcp.deepwiki.com · repo baturaysaglam/RIS-MISO-Deep-Reinforcement-Learning · page 5 Technical Details · fetched 2026-12-07 -->

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG.py](DDPG.py)
- [README.md](README.md)
- [environment.py](environment.py)

</details>



## Purpose and Scope

This page provides in-depth technical documentation of the RIS-MISO Deep Reinforcement Learning system's algorithms, mathematical models, and implementation details. It serves as a reference for understanding the computational and theoretical foundations of the system.

This section covers:
- Mathematical formulation of the wireless communication optimization problem
- State and action space design
- Implementation architecture and key technical decisions
- Computational considerations and recent improvements

For detailed information on specific topics, see:
- Wireless channel modeling and signal processing → [Wireless Communication Model](#5.1)
- Actor and Critic network architectures → [Neural Network Architecture](#5.2)
- DDPG stability mechanisms and the deadly triad → [Off-Policy Learning and Stability](#5.3)
- Computational complexity improvements → [Recent Updates and Improvements](#5.4)

---

## System Formulation

### Optimization Problem

The system solves a joint optimization problem for RIS-assisted MISO wireless communications:

**Objective:** Maximize sum rate across K users subject to transmit power constraints

**Decision Variables:**
- `G` ∈ ℂ^(M×K): Precoding matrix at the base station
- `Φ` ∈ ℂ^(N×N): Diagonal phase shift matrix at the RIS

**Constraints:**
- Total transmit power: Tr(G^H·G) ≤ P_t
- Phase shifts: |φ_n| = 1 for all n (unit modulus constraint)

### State-Action-Reward Formulation

```mermaid
graph TB
    subgraph "State Space (state_dim)"
        prev_action["Previous Action<br/>2×M×K + 2×N dimensions"]
        power_metrics["Power Metrics<br/>2×K dimensions<br/>power_t, power_r"]
        channels["Channel Matrices<br/>2×(L×M + L×K) dimensions<br/>H_1_real, H_1_imag, H_2_real, H_2_imag"]
    end
    
    subgraph "Action Space (action_dim)"
        G_real["G_real<br/>M×K real values"]
        G_imag["G_imag<br/>M×K imaginary values"]
        Phi_real["Phi_real<br/>N real values"]
        Phi_imag["Phi_imag<br/>N imaginary values"]
    end
    
    subgraph "Reward Computation"
        sinr["SINR Calculation<br/>ρ_k = x_k / y_k"]
        sum_rate["Sum Rate<br/>Σ log₂(1 + ρ_k)"]
    end
    
    prev_action --> state_vector["State Vector<br/>shape: (state_dim,)"]
    power_metrics --> state_vector
    channels --> state_vector
    
    G_real --> action_vector["Action Vector<br/>shape: (action_dim,)"]
    G_imag --> action_vector
    Phi_real --> action_vector
    Phi_imag --> action_vector
    
    action_vector --> sinr
    state_vector --> sinr
    sinr --> sum_rate
    sum_rate --> reward["Reward Signal<br/>bits/s/Hz"]
```

**Sources:** [environment.py:23-29](), [environment.py:75-97]()

---

## State Space Design

The state representation encodes complete system information for the agent's decision-making:

| Component | Dimensions | Description | Code Reference |
|-----------|------------|-------------|----------------|
| Previous Action | `2 × M × K + 2 × N` | Last precoding matrix G and phase shifts Φ (real and imaginary parts) | [environment.py:28]() |
| Transmit Power | `K` | Power per user: diag(G^H·G) | [environment.py:63](), [environment.py:114]() |
| Received Power | `K` | Effective channel gain: ‖H₂ᵀΦH₁G‖² per user | [environment.py:66](), [environment.py:118]() |
| Channel H_1 | `2 × L × M` | RIS-to-BS channel (real and imaginary) | [environment.py:47-48]() |
| Channel H_2 | `2 × L × K` | RIS-to-Users channel (real and imaginary) | [environment.py:49-50]() |

**Total State Dimension:**
```
state_dim = 2 × M × K + 2 × N + 2 × K + 2 × (L × M + L × K)
          = action_dim + power_size + channel_size
```

The state vector is constructed by horizontal concatenation in [environment.py:71]() and [environment.py:123]():
```python
self.state = np.hstack((action, power_t, power_r, H_1_real, H_1_imag, H_2_real, H_2_imag))
```

**Sources:** [environment.py:23-29](), [environment.py:63-71]()

---

## Action Space Design

### Representation

Actions are continuous vectors representing complex-valued matrices decomposed into real and imaginary components:

```mermaid
graph LR
    subgraph "Action Vector Structure"
        a["action<br/>[2×M×K + 2×N]"]
        a --> G_real_part["G_real<br/>[0 : M²]"]
        a --> G_imag_part["G_imag<br/>[M² : 2×M²]"]
        a --> Phi_real_part["Phi_real<br/>[-2×N : -N]"]
        a --> Phi_imag_part["Phi_imag<br/>[-N : end]"]
    end
    
    subgraph "Matrix Reconstruction"
        G_real_part --> G_matrix["G = G_real + j×G_imag<br/>shape: (M, K)"]
        G_imag_part --> G_matrix
        
        Phi_real_part --> Phi_matrix["Φ = diag(Phi_real + j×Phi_imag)<br/>shape: (N, N)"]
        Phi_imag_part --> Phi_matrix
    end
    
    subgraph "Normalization in Actor"
        G_matrix --> power_norm["Power Normalization<br/>Tr(G^H·G) = P_t"]
        Phi_matrix --> phase_norm["Phase Normalization<br/>|φ_n| = 1"]
    end
```

**Sources:** [environment.py:102-112](), [DDPG.py:34-52]()

### Normalization Constraints

The Actor network enforces physical constraints through normalization layers:

**Power Constraint ([DDPG.py:34-45]()):**
```python
def compute_power(self, a):
    G = G_real.reshape(..., self.M, self.K) + 1j * G_imag.reshape(..., self.M, self.K)
    GG_H = np.matmul(G, np.transpose(G.conj(), (0, 2, 1)))
    current_power_t = torch.sqrt(torch.from_numpy(np.real(np.trace(GG_H, axis1=1, axis2=2))))
    return current_power_t
```

**Phase Constraint ([DDPG.py:47-52]()):**
```python
def compute_phase(self, a):
    Phi_real = a[:, -2 * self.N:-self.N].detach()
    Phi_imag = a[:, -self.N:].detach()
    return torch.sum(torch.abs(Phi_real), dim=1) * np.sqrt(2), \
           torch.sum(torch.abs(Phi_imag), dim=1) * np.sqrt(2)
```

The final action is normalized in [DDPG.py:64-74]() to satisfy both constraints simultaneously.

**Sources:** [DDPG.py:34-74]()

---

## Reward Computation

### Signal-to-Interference-plus-Noise Ratio (SINR)

For each user k, the SINR is computed as:

**Desired Signal Power (x_k):**
```
x_k = |h₂,kᴴ Φ H₁ g_k|²
```

**Interference plus Noise (y_k):**
```
y_k = Σ_{j≠k} |h₂,kᴴ Φ H₁ g_j|² + (K-1) × σ²_AWGN
```

**SINR:**
```
ρ_k = x_k / y_k
```

### Sum Rate Calculation

The reward signal is the sum rate across all K users:

```
R = Σ_{k=1}^K log₂(1 + ρ_k)  [bits/s/Hz]
```

**Implementation ([environment.py:75-97]()):**

```mermaid
sequenceDiagram
    participant env as "RIS_MISO"
    participant loop as "for k in range(K)"
    
    env->>loop: "Initialize reward = 0"
    loop->>loop: "Extract h_2_k, g_k"
    loop->>loop: "Compute x_k = |h₂,kᴴ Φ H₁ g_k|²"
    loop->>loop: "Remove g_k from G"
    loop->>loop: "Compute interference"
    loop->>loop: "y_k = interference + (K-1)×awgn_var"
    loop->>loop: "ρ_k = x_k / y_k"
    loop->>loop: "reward += log₂(1 + ρ_k)"
    loop->>env: "Return reward"
```

**Key Implementation Details:**
- Each user's interference is computed by removing their beamforming vector from G ([environment.py:87]())
- The noise term is multiplied by (K-1) to account for the number of interfering users ([environment.py:90]())
- Logarithm base conversion: `np.log(1 + rho_k) / np.log(2)` ([environment.py:94]())

**Sources:** [environment.py:75-97]()

---

## Code Entity Mapping

The following table maps system concepts to specific code entities:

| Concept | Code Entity | File | Description |
|---------|-------------|------|-------------|
| **Environment** | `RIS_MISO` class | [environment.py:4-132]() | Simulates wireless system |
| **Agent** | `DDPG` class | [DDPG.py:99-180]() | Implements DDPG algorithm |
| **Policy Network** | `Actor` class | [DDPG.py:13-74]() | Maps states to actions |
| **Value Network** | `Critic` class | [DDPG.py:77-96]() | Estimates Q-values |
| **Channel H₁** | `self.H_1` | [environment.py:31](), [47-48]() | Complex matrix (L×M) |
| **Channel H₂** | `self.H_2` | [environment.py:32](), [49-50]() | Complex matrix (L×K) |
| **Precoding G** | `self.G` | [environment.py:33]() | Complex matrix (M×K) |
| **Phase Shifts Φ** | `self.Phi` | [environment.py:34]() | Diagonal matrix (N×N) |
| **Effective Channel** | `_compute_H_2_tilde()` | [environment.py:41-42]() | H₂ᵀΦH₁G |
| **Sum Rate** | `_compute_reward()` | [environment.py:75-97]() | Reward function |
| **Power Normalization** | `compute_power()` | [DDPG.py:34-45]() | Enforces Tr(G^H·G) ≤ P_t |
| **Phase Normalization** | `compute_phase()` | [DDPG.py:47-52]() | Enforces \|φ_n\| = 1 |
| **Target Networks** | `actor_target`, `critic_target` | [DDPG.py:107](), [112]() | Stabilization mechanism |
| **Soft Update** | τ parameter | [DDPG.py:157-161]() | Target network update rate |

**Sources:** [environment.py:1-132](), [DDPG.py:1-180]()

---

## Computational Architecture

### Data Flow Through Components

```mermaid
graph TB
    subgraph "Initialization (reset)"
        gen_channels["Generate H_1, H_2<br/>Rayleigh fading<br/>environment.py:47-50"]
        init_matrices["Initialize G = I_M<br/>Φ = I_N<br/>environment.py:33-34"]
        compute_init_state["Compute initial state<br/>power_t, power_r, channels<br/>environment.py:63-71"]
    end
    
    subgraph "Action Selection (select_action)"
        state_to_tensor["state → FloatTensor<br/>DDPG.py:122"]
        actor_forward["Actor.forward()<br/>DDPG.py:54-74"]
        normalize["Power & Phase<br/>Normalization<br/>DDPG.py:65-73"]
        tensor_to_numpy["action → numpy array<br/>DDPG.py:123"]
    end
    
    subgraph "Environment Step (step)"
        parse_action["Parse action<br/>G_real, G_imag, Φ_real, Φ_imag<br/>environment.py:104-108"]
        reconstruct["Reconstruct G, Φ<br/>complex matrices<br/>environment.py:110-112"]
        compute_powers["Compute power_t, power_r<br/>environment.py:114-118"]
        compute_reward["Compute SINR, sum rate<br/>environment.py:125"]
        new_state["Construct next state<br/>environment.py:123"]
    end
    
    subgraph "Parameter Update (update_parameters)"
        sample_buffer["Sample batch from buffer<br/>DDPG.py:131"]
        critic_loss["MSE loss: Q vs target_Q<br/>DDPG.py:141"]
        actor_loss["Policy gradient: -Q(s,μ(s))<br/>DDPG.py:149"]
        soft_update["Soft update targets<br/>τ = 0.001<br/>DDPG.py:157-161"]
    end
    
    gen_channels --> init_matrices
    init_matrices --> compute_init_state
    
    compute_init_state --> state_to_tensor
    state_to_tensor --> actor_forward
    actor_forward --> normalize
    normalize --> tensor_to_numpy
    
    tensor_to_numpy --> parse_action
    parse_action --> reconstruct
    reconstruct --> compute_powers
    compute_powers --> compute_reward
    compute_reward --> new_state
    
    new_state --> sample_buffer
    sample_buffer --> critic_loss
    sample_buffer --> actor_loss
    critic_loss --> soft_update
    actor_loss --> soft_update
```

**Sources:** [environment.py:44-129](), [DDPG.py:119-161]()

---

## Key Technical Parameters

### System Parameters

| Parameter | Symbol | Default | Code Reference | Description |
|-----------|--------|---------|----------------|-------------|
| Base Station Antennas | M | Variable | `--num_antennas` | Transmit antenna count |
| RIS Elements | N (L in code) | Variable | `--num_RIS_elements` | Reflecting element count |
| Users | K | Variable | `--num_users` | Single-antenna users |
| Transmit Power | P_t | Variable dB | `--power_t` | Power constraint in dB |
| AWGN Variance | σ² | 0.01 | `--awgn_var` | Noise variance |
| Channel Noise | σ²_ch | 0.01 | `channel_noise_var` | Estimation error variance |

**Constraint:** The implementation enforces M = K ([environment.py:19]())

**Sources:** [environment.py:5-22](), [README.md:84-100]()

### DDPG Hyperparameters

| Parameter | Symbol | Default | Code Reference | Description |
|-----------|--------|---------|----------------|-------------|
| Discount Factor | γ | 0.99 | `--discount` | Future reward discount |
| Soft Update Rate | τ | 0.001 | `--tau` | Target network update rate |
| Learning Rate | α | 0.001 | `--lr` | Optimizer step size |
| Weight Decay | λ | 0.00001 | `--decay` | L2 regularization |
| Batch Size | - | 16 | `--batch_size` | Minibatch size |
| Buffer Size | - | 100,000 | `--buffer_size` | Replay buffer capacity |

**Sources:** [README.md:92-100](), [DDPG.py:100-117]()

---

## Power Computation Correction

The repository was updated to fix a critical error in power computation ([README.md:11]()):

### Issue
Previous implementation incorrectly treated power as a complex value:
```
power_t = diag(G^H·G)  # Complex diagonal (INCORRECT)
```

### Correction
Power is now computed as the squared magnitude of diagonal entries ([environment.py:63](), [114]()):
```python
power_t = np.real(np.diag(self.G.conjugate().T @ self.G)).reshape(1, -1) ** 2
```

This results in:
- **K real-valued scalars** (one per user) instead of K complex values
- **Reduced computational complexity** from fewer state dimensions
- **Improved training stability** due to smaller action space

The received power computation was similarly corrected ([environment.py:66](), [118]()):
```python
power_r = np.linalg.norm(H_2_tilde, axis=0).reshape(1, -1) ** 2
```

**Sources:** [README.md:7-12](), [environment.py:63-66](), [114-118]()

---

## Recent Improvements Summary

The following table summarizes key technical improvements documented in [README.md:7-13]():

| Improvement | Impact | Code Changes |
|-------------|--------|--------------|
| Channel computation optimization | Reduced complexity | Channel matrix operations streamlined |
| Channel estimation error | Realistic modeling | `channel_est_error` flag added |
| Episode-based result storage | Better analysis | Results shape: `(num_episodes, num_timesteps)` |
| Power computation correction | Correct physics, stability | Power entities now real-valued |
| Reduced training duration | Stability recommendation | Recommend ~10,000 timesteps per episode |

**Deadly Triad Warning:** The system combines off-policy learning + function approximation + bootstrapping, which can cause training divergence. See [Off-Policy Learning and Stability](#5.3) for details.

**Sources:** [README.md:7-13]()

---

