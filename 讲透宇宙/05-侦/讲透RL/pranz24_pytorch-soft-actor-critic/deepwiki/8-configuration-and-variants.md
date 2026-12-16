<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 8 Configuration and Variants · fetched 2026-12-07 -->

# Configuration and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [model.py](model.py)
- [sac.py](sac.py)

</details>



This page documents the configuration system that controls training behavior and algorithm variants in the PyTorch Soft Actor-Critic implementation. The system supports multiple SAC variants through command-line arguments that modify network architectures, update strategies, and entropy tuning mechanisms.

For detailed documentation on individual arguments, see [Command-Line Arguments](#8.1). For the three specific SAC variants and when to use them, see [SAC Variants](#8.2). For automatic entropy tuning configuration, see [Automatic Entropy Tuning](#8.3).

## Configuration System Overview

The configuration system is implemented through Python's `argparse` module in [main.py:11-47](). All configuration parameters are exposed as command-line arguments, parsed into an `args` object, and passed to the SAC agent during initialization. This design allows complete control over algorithm behavior without modifying code.

The configuration parameters control three primary aspects:
1. **Algorithm variant selection** - Policy type, update strategy, entropy tuning
2. **Hyperparameters** - Learning rates, discount factors, network sizes
3. **Training logistics** - Environment selection, random seeds, GPU usage, logging

**Configuration Flow Through System**

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--policy<br/>--tau<br/>--target_update_interval<br/>--automatic_entropy_tuning<br/>etc."]
    
    Parser["argparse.ArgumentParser<br/>main.py:11-47"]
    ArgsObj["args object<br/>Contains all parsed values"]
    
    subgraph "Initialization (main.py:49-66)"
        EnvSetup["Environment Setup<br/>env = gym.make(args.env_name)<br/>line 51"]
        AgentInit["SAC Agent Initialization<br/>agent = SAC(..., args)<br/>line 59"]
        MemoryInit["ReplayMemory Initialization<br/>memory = ReplayMemory(args.replay_size, args.seed)<br/>line 66"]
    end
    
    subgraph "SAC Agent (sac.py:10-42)"
        PolicyChoice{"args.policy"}
        GaussianPath["GaussianPolicy<br/>model.py:64-112"]
        DeterministicPath["DeterministicPolicy<br/>model.py:114-153"]
        CriticSetup["QNetwork (dual critics)<br/>model.py:34-61"]
        EntropySetup["Entropy tuning setup<br/>if args.automatic_entropy_tuning"]
    end
    
    subgraph "Training Loop (main.py:72-141)"
        ActionSelection["Action Selection<br/>Uses args.start_steps<br/>line 79-82"]
        UpdateLogic["Parameter Updates<br/>Uses args.updates_per_step<br/>Uses args.batch_size<br/>line 84-95"]
        TargetUpdate["Target Network Update<br/>Uses args.tau<br/>Uses args.target_update_interval<br/>sac.py:101-102"]
    end
    
    CLI --> Parser
    Parser --> ArgsObj
    ArgsObj --> EnvSetup
    ArgsObj --> AgentInit
    ArgsObj --> MemoryInit
    
    AgentInit --> PolicyChoice
    PolicyChoice -->|"Gaussian"| GaussianPath
    PolicyChoice -->|"Deterministic"| DeterministicPath
    AgentInit --> CriticSetup
    AgentInit --> EntropySetup
    
    ArgsObj --> ActionSelection
    ArgsObj --> UpdateLogic
    UpdateLogic --> TargetUpdate
```

Sources: [main.py:11-47](), [main.py:51](), [main.py:59](), [main.py:66](), [sac.py:10-42](), [sac.py:101-102]()

## SAC Variants Overview

The implementation supports three distinct SAC algorithm variants by combining different policy types and target network update strategies. Each variant trades off exploration, stability, and computational efficiency differently.

| Variant | Policy Type | Target Update | Key Arguments | Use Case |
|---------|-------------|---------------|---------------|----------|
| **Standard SAC** | Gaussian | Soft (continuous) | `--policy Gaussian` (default) | Maximum exploration, entropy regularization |
| **SAC with Hard Updates** | Gaussian | Hard (periodic) | `--tau 1 --target_update_interval 1000` | Stable learning, reduced computation |
| **Deterministic SAC** | Deterministic | Hard (periodic) | `--policy Deterministic --tau 1 --target_update_interval 1000` | Similar to TD3/DDPG, noise-based exploration |

**Variant Selection Decision Tree**

```mermaid
graph TD
    Start["Select SAC Variant"]
    
    Q1{"Need stochastic<br/>exploration with<br/>entropy regularization?"}
    Q2{"Computational<br/>budget allows<br/>per-step updates?"}
    Q3{"Need continuous<br/>blending of<br/>target networks?"}
    
    V1["Standard SAC<br/>--policy Gaussian<br/>Default settings"]
    V2["SAC with Hard Updates<br/>--policy Gaussian<br/>--tau 1<br/>--target_update_interval 1000"]
    V3["Deterministic SAC<br/>--policy Deterministic<br/>--tau 1<br/>--target_update_interval 1000"]
    
    Start --> Q1
    Q1 -->|Yes| Q2
    Q1 -->|No| V3
    
    Q2 -->|Yes| Q3
    Q2 -->|No| V2
    
    Q3 -->|Yes| V1
    Q3 -->|No| V2
```

Sources: [README.md:31-47](), [sac.py:16](), [sac.py:17](), [sac.py:28-42]()

## Key Configuration Parameters

The following parameters have the most significant impact on algorithm behavior:

### Policy Type (`--policy`)

Controls which neural network architecture implements the policy.

```mermaid
graph LR
    PolicyArg["--policy argument<br/>main.py:14-15"]
    
    PolicyType["args.policy<br/>stored in SAC agent<br/>sac.py:16"]
    
    Conditional{"Policy Type Check<br/>sac.py:28"}
    
    Gaussian["GaussianPolicy instantiation<br/>sac.py:35<br/>Outputs: action, log_prob, mean<br/>Stochastic sampling<br/>Reparameterization trick"]
    
    Deterministic["DeterministicPolicy instantiation<br/>sac.py:41<br/>Outputs: action, 0, mean<br/>Deterministic + Gaussian noise<br/>No entropy term (alpha=0)"]
    
    PolicyArg --> PolicyType
    PolicyType --> Conditional
    Conditional -->|"Gaussian"| Gaussian
    Conditional -->|"Deterministic"| Deterministic
```

**Code mapping:**
- `"Gaussian"` → [sac.py:28-36]() → Uses `GaussianPolicy` from [model.py:64-112]()
- `"Deterministic"` → [sac.py:38-42]() → Uses `DeterministicPolicy` from [model.py:114-153]()
- Deterministic mode forces `self.alpha = 0` [sac.py:39]() and disables automatic entropy tuning [sac.py:40]()

Sources: [main.py:14-15](), [sac.py:16](), [sac.py:28-42](), [model.py:64-112](), [model.py:114-153]()

### Target Update Strategy (`--tau` and `--target_update_interval`)

Controls how target networks are synchronized with online networks.

| Parameter | Default | SAC Standard | SAC Hard Update | Effect |
|-----------|---------|--------------|-----------------|--------|
| `--tau` | 0.005 | 0.005 | 1.0 | Blending coefficient: `θ_target = τ*θ + (1-τ)*θ_target` |
| `--target_update_interval` | 1 | 1 | 1000 | Update frequency (every N gradient steps) |

**Update mechanism in code:**

```mermaid
graph TB
    UpdateCall["update_parameters()<br/>called from main.py:88"]
    
    CheckInterval{"updates %<br/>target_update_interval<br/>== 0?<br/>sac.py:101"}
    
    SoftUpdate["soft_update(target, source, tau)<br/>sac.py:102<br/>θ_target = τ*θ + (1-τ)*θ_target"]
    
    NoUpdate["Skip update"]
    
    TauValue{"tau value"}
    
    Continuous["Continuous blending<br/>Small changes each step<br/>tau=0.005, interval=1"]
    
    Periodic["Periodic copy<br/>Large jump every N steps<br/>tau=1.0, interval=1000"]
    
    UpdateCall --> CheckInterval
    CheckInterval -->|Yes| SoftUpdate
    CheckInterval -->|No| NoUpdate
    
    SoftUpdate --> TauValue
    TauValue -->|"tau << 1"| Continuous
    TauValue -->|"tau = 1"| Periodic
```

**Implementation details:**
- The `soft_update` function is defined in [utils.py:1-5]()
- Update check occurs in [sac.py:101-102]()
- When `tau=1.0` and `target_update_interval=1000`, the soft update becomes a hard copy every 1000 steps
- When `tau=0.005` and `target_update_interval=1`, targets are smoothly blended every step

Sources: [main.py:20-21](), [main.py:41-42](), [sac.py:101-102](), [utils.py:1-5](), [README.md:37-47]()

### Entropy Tuning (`--alpha` and `--automatic_entropy_tuning`)

Controls the entropy regularization strength and whether it's learned or fixed.

| Mode | Arguments | Behavior | Code Path |
|------|-----------|----------|-----------|
| **Fixed α** | `--alpha 0.2 --automatic_entropy_tuning False` (default) | α is constant throughout training | [sac.py:14](), no optimizer created |
| **Auto-tuned α** | `--automatic_entropy_tuning True` | α is learned to match target entropy | [sac.py:30-33](), [sac.py:87-94]() |
| **No entropy** | `--policy Deterministic` | α forced to 0 | [sac.py:39]() |

**Automatic entropy tuning implementation:**

```mermaid
graph TB
    Init["SAC Initialization<br/>sac.py:10"]
    
    CheckPolicy{"Policy Type<br/>sac.py:28"}
    
    CheckAuto{"automatic_entropy_tuning<br/>sac.py:30"}
    
    SetupAuto["Setup auto-tuning:<br/>target_entropy = -dim(A)<br/>log_alpha = torch.zeros(1, grad=True)<br/>alpha_optim = Adam([log_alpha])<br/>sac.py:31-33"]
    
    FixedAlpha["Use fixed alpha<br/>from args.alpha<br/>sac.py:14"]
    
    ForceZero["Force alpha = 0<br/>automatic_entropy_tuning = False<br/>sac.py:39-40"]
    
    UpdateLoop["update_parameters()<br/>sac.py:52"]
    
    AutoUpdate["Compute alpha_loss:<br/>-(log_alpha * (log_pi + target_entropy))<br/>Update alpha via gradient<br/>sac.py:87-94"]
    
    NoUpdate["alpha_loss = 0<br/>alpha unchanged<br/>sac.py:97-98"]
    
    Init --> CheckPolicy
    CheckPolicy -->|Gaussian| CheckAuto
    CheckPolicy -->|Deterministic| ForceZero
    
    CheckAuto -->|True| SetupAuto
    CheckAuto -->|False| FixedAlpha
    
    SetupAuto --> UpdateLoop
    FixedAlpha --> UpdateLoop
    ForceZero --> UpdateLoop
    
    UpdateLoop --> AutoUpdate
    UpdateLoop --> NoUpdate
```

Sources: [main.py:24-28](), [sac.py:14](), [sac.py:28-33](), [sac.py:39-40](), [sac.py:87-98]()

## Configuration Example Commands

The following table shows complete command-line invocations for each variant with recommended hyperparameters for different environments:

```mermaid
graph TD
    subgraph "Standard SAC Configuration"
        S1["python main.py --env-name Humanoid-v2 --alpha 0.05"]
        S2["Uses GaussianPolicy (default)<br/>Soft updates: tau=0.005, interval=1<br/>Fixed alpha=0.05<br/>Full entropy regularization"]
    end
    
    subgraph "SAC Hard Update Configuration"
        H1["python main.py --env-name Humanoid-v2 --alpha 0.05 --tau 1 --target_update_interval 1000"]
        H2["Uses GaussianPolicy (default)<br/>Hard updates: tau=1.0, interval=1000<br/>Fixed alpha=0.05<br/>Reduced computational cost"]
    end
    
    subgraph "Deterministic SAC Configuration"
        D1["python main.py --env-name Humanoid-v2 --policy Deterministic --tau 1 --target_update_interval 1000"]
        D2["Uses DeterministicPolicy<br/>Hard updates: tau=1.0, interval=1000<br/>Alpha forced to 0<br/>Noise-based exploration only"]
    end
    
    S1 -.-> S2
    H1 -.-> H2
    D1 -.-> D2
```

**Recommended α values by environment** (from [README.md:82-89]()):

| Environment | Recommended `--alpha` |
|-------------|----------------------|
| HalfCheetah-v2 | 0.2 |
| Hopper-v2 | 0.2 |
| Walker2d-v2 | 0.2 |
| Ant-v2 | 0.2 |
| Humanoid-v2 | 0.05 |

Sources: [README.md:31-47](), [README.md:82-89]()

## Configuration Validation

The implementation performs minimal validation on configuration parameters. Key constraints:

1. **Policy type must be valid:** Only `"Gaussian"` or `"Deterministic"` are accepted [sac.py:28]()
2. **Automatic entropy tuning requires Gaussian policy:** Deterministic policy forces `automatic_entropy_tuning = False` [sac.py:40]()
3. **Tau must be in (0, 1]:** While not explicitly validated, values outside this range will cause incorrect behavior
4. **Target update interval must be ≥ 1:** Checked implicitly via modulo operation [sac.py:101]()

**Configuration interactions:**

```mermaid
graph TD
    Config["Configuration Parameters"]
    
    subgraph "Interactions"
        I1["Policy=Deterministic<br/>→ Forces alpha=0<br/>→ Disables automatic_entropy_tuning"]
        
        I2["tau=1 + large interval<br/>→ Equivalent to hard update<br/>→ More stable but less smooth"]
        
        I3["automatic_entropy_tuning=True<br/>→ Requires Policy=Gaussian<br/>→ Ignores --alpha argument"]
        
        I4["start_steps parameter<br/>→ Affects random exploration<br/>→ Independent of policy type"]
    end
    
    Config --> I1
    Config --> I2
    Config --> I3
    Config --> I4
```

Sources: [sac.py:28-42](), [sac.py:101]()

## Configuration Storage

Configuration is not persisted by default. The implementation does not save configuration parameters in checkpoints [sac.py:107-117](). When loading a checkpoint, users must ensure the same configuration is provided via command-line arguments to recreate the correct network architectures.

**Note:** The [README.md:29]() explicitly states that the `--alpha` argument is not needed when `--automatic_entropy_tuning` is `True`, though the value is still stored internally and ignored during training.

Sources: [sac.py:107-117](), [README.md:29]()

---

