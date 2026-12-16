<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 7 Advanced Topics · fetched 2026-11-24 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ibc/configs/d4rl/mlp_ebm_langevin_best.gin](ibc/configs/d4rl/mlp_ebm_langevin_best.gin)
- [ibc/configs/pushing_states/mlp_ebm.gin](ibc/configs/pushing_states/mlp_ebm.gin)
- [ibc/configs/pushing_states/mlp_ebm_best.gin](ibc/configs/pushing_states/mlp_ebm_best.gin)

</details>



This document covers advanced configuration patterns, optimization techniques, and specialized use cases for the IBC system. It focuses on performance tuning, memory optimization, and domain-specific configurations that extend beyond the basic setup described in the core system documentation.

For basic training and evaluation procedures, see [Training and Evaluation](#5). For foundational configuration concepts, see [Configuration System](#4).

## Advanced MCMC Sampling Strategies

The IBC system supports multiple Monte Carlo Markov Chain (MCMC) sampling strategies that can be configured for different performance and quality trade-offs. The choice between Langevin dynamics and Derivative-Free Optimization (DFO) significantly impacts both training efficiency and final policy performance.

### Langevin vs DFO Configuration

```mermaid
graph TB
    subgraph "MCMC Strategy Selection"
        A[IbcPolicy] --> B{"Sampling Strategy"}
        B --> C["Langevin Dynamics"]
        B --> D["Derivative-Free Optimization"]
        
        C --> E["use_langevin = True"]
        C --> F["use_dfo = False"]
        C --> G["inference_langevin_noise_scale"]
        C --> H["sampler_stepsize_init"]
        
        D --> I["use_langevin = False"]
        D --> J["use_dfo = True"]
        D --> K["num_action_samples"]
        
        E --> L["grad_penalty configuration"]
        F --> L
        G --> M["noise_scale parameter"]
        H --> N["delta_action_clip"]
    end
    
    subgraph "Training Configuration"
        O["ImplicitBCAgent"] --> P["fraction_langevin_samples"]
        O --> Q["run_full_chain_under_gradient"]
        O --> R["add_grad_penalty"]
        
        P --> S["Memory vs Quality Trade-off"]
        Q --> T["Gradient Flow Control"]
        R --> U["Regularization Strength"]
    end
```

**Langevin Configuration Pattern:**
- Enables gradient-based action refinement during inference
- Requires gradient penalty for training stability
- Higher memory usage but better action quality

**DFO Configuration Pattern:**
- Uses sampling-based optimization without gradients
- Lower memory footprint
- Faster inference but potentially lower action quality

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:36-64](), [ibc/configs/pushing_states/mlp_ebm.gin:45-50]()

## Memory Optimization Techniques

The IBC system provides several configuration options to manage memory usage, particularly important for large-scale training and complex environments.

### Gradient Penalty Optimization

```mermaid
graph TB
    subgraph "Memory Management"
        A["grad_penalty.only_apply_final_grad_penalty"] --> B["Selective Penalty Application"]
        B --> C["Reduced Memory Footprint"]
        B --> D["Potential Quality Trade-off"]
        
        E["ImplicitBCAgent.run_full_chain_under_gradient"] --> F["Complete Chain Gradients"]
        F --> G["Higher Memory Usage"]
        F --> H["Better Training Signal"]
        
        I["ImplicitBCAgent.fraction_langevin_samples"] --> J["Sample Fraction Control"]
        J --> K["0.0 = No Langevin"]
        J --> L["1.0 = Full Langevin"]
        
        M["IbcPolicy.num_action_samples"] --> N["Inference Sample Count"]
        N --> O["Memory vs Quality Balance"]
    end
    
    subgraph "Configuration Examples"
        P["D4RL: only_apply_final_grad_penalty = True"] --> Q["OOM Prevention"]
        R["Pushing: fraction_langevin_samples = 0.0"] --> S["DFO-only Training"]
        T["High Performance: num_action_samples = 16384"] --> U["Quality Emphasis"]
    end
```

Key memory optimization patterns:

| Configuration | Memory Impact | Quality Impact | Use Case |
|---------------|---------------|----------------|----------|
| `only_apply_final_grad_penalty = True` | Lower | Slight decrease | Large models/D4RL |
| `fraction_langevin_samples = 0.0` | Lowest | Moderate decrease | Resource-constrained |
| `run_full_chain_under_gradient = False` | Lower | Decrease | Memory-limited training |

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:52-57](), [ibc/configs/pushing_states/mlp_ebm.gin:48]()

## Network Architecture Optimization

Advanced network configurations can significantly impact both training stability and final performance. The system supports sophisticated architecture patterns for different environment types.

### Architecture Configuration Patterns

```mermaid
graph TB
    subgraph "MLPEBM Architecture"
        A["MLPEBM.layers"] --> B["ResNetPreActivation"]
        A --> C["Standard MLP"]
        
        B --> D["ResNetLayer.normalizer"]
        D --> E["None (No Normalization)"]
        D --> F["BatchNorm/LayerNorm"]
        
        G["MLPEBM.width"] --> H["Network Width"]
        I["MLPEBM.depth"] --> J["Network Depth"]
        K["MLPEBM.dense_layer_type"] --> L["spectral_norm"]
        K --> M["standard"]
        
        H --> N["128 (Pushing)"]
        H --> O["512 (D4RL)"]
        J --> P["8-16 (Pushing)"]
        J --> Q["8 (D4RL)"]
    end
    
    subgraph "Environment-Specific Tuning"
        R["Pushing States"] --> S["width=128, depth=8-16"]
        T["D4RL Tasks"] --> U["width=512, depth=8"]
        V["Complex Manipulation"] --> W["spectral_norm layers"]
        
        S --> X["Moderate capacity"]
        U --> Y["High capacity"]
        W --> Z["Training stability"]
    end
```

**Key Architecture Decisions:**

1. **ResNet vs Standard MLP**: ResNet layers with pre-activation improve gradient flow for deeper networks
2. **Spectral Normalization**: Essential for EBM training stability, particularly in D4RL environments
3. **No Normalization**: Often works better than batch/layer norm for EBMs
4. **Width/Depth Trade-offs**: Pushing tasks benefit from deeper networks, D4RL from wider networks

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:42-49](), [ibc/configs/pushing_states/mlp_ebm_best.gin:37-41]()

## Environment-Specific Optimization Patterns

Different environments require specialized configuration patterns to achieve optimal performance.

### Domain-Specific Configuration Matrix

```mermaid
graph TB
    subgraph "Pushing Tasks Configuration"
        A["nested_obs = True"] --> B["Structured Observations"]
        C["sequence_length = 2"] --> D["Temporal Context"]
        E["num_counter_examples = 256"] --> F["Moderate Negative Sampling"]
        G["goal_tolerance = 0.02"] --> H["Precise Success Criteria"]
        
        I["use_dfo = True"] --> J["Gradient-free Inference"]
        K["num_action_samples = 16384"] --> L["High Sample Count"]
    end
    
    subgraph "D4RL Configuration"
        M["nested_obs = False"] --> N["Flat Observations"]
        O["sequence_length = 1"] --> P["Single-step Context"]
        Q["num_counter_examples = 8"] --> R["Efficient Negative Sampling"]
        S["use_sqrt_std = True"] --> T["Stabilized Normalization"]
        
        U["use_langevin = True"] --> V["Gradient-based Inference"]
        W["optimize_again = True"] --> X["Multi-stage Optimization"]
    end
    
    subgraph "Performance Characteristics"
        B --> Y["Handles Complex State"]
        D --> Z["Motion Planning"]
        J --> AA["Stable Training"]
        
        N --> BB["Standard RL Format"]
        P --> CC["Single Decision"]
        V --> DD["High-quality Actions"]
    end
```

### Configuration Parameter Relationships

| Environment | Key Parameters | Rationale |
|-------------|----------------|-----------|
| **Pushing States** | `nested_obs=True`, `use_dfo=True` | Complex observations, stable inference |
| **D4RL** | `use_langevin=True`, `optimize_again=True` | High-dimensional actions, quality priority |
| **Particle** | Lower `num_counter_examples` | Simple dynamics, efficient training |

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:32-38](), [ibc/configs/pushing_states/mlp_ebm_best.gin:33-49]()

## Advanced Training Hyperparameter Tuning

Fine-tuning training hyperparameters requires understanding the interaction between different configuration options and their impact on training dynamics.

### Learning Rate and Batch Size Relationships

```mermaid
graph TB
    subgraph "Training Scale Configuration"
        A["train_eval.batch_size"] --> B["512 (Standard)"]
        A --> C["1024+ (Large Scale)"]
        
        D["train_eval.learning_rate"] --> E["1e-3 (Pushing)"]
        D --> F["5e-4 (D4RL)"]
        
        G["train_eval.num_iterations"] --> H["50k-100k (Standard)"]
        G --> I["200k+ (Complex Tasks)"]
        
        B --> J["Memory Efficient"]
        C --> K["Faster Convergence"]
        E --> L["Stable for Simple Tasks"]
        F --> M["Conservative for Complex"]
    end
    
    subgraph "Evaluation Configuration"
        N["train_eval.eval_interval"] --> O["5000 (Standard)"]
        P["train_eval.eval_episodes"] --> Q["20-100 (Task Dependent)"]
        R["train_eval.replay_capacity"] --> S["10000 (Standard)"]
        
        O --> T["Regular Monitoring"]
        Q --> U["Statistical Significance"]
        S --> V["Data Efficiency"]
    end
```

**Advanced Tuning Guidelines:**

1. **Batch Size Scaling**: Larger batches enable higher learning rates but require more memory
2. **Iteration Scheduling**: Complex manipulation tasks often need 100k+ iterations
3. **Evaluation Frequency**: Balance monitoring cost with training speed
4. **Replay Capacity**: Generally 10k samples sufficient for most tasks

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:19-28](), [ibc/configs/pushing_states/mlp_ebm_best.gin:19-27]()

## Troubleshooting Common Configuration Issues

Advanced users often encounter specific configuration challenges that require systematic debugging approaches.

### Memory and Performance Debugging

Common issues and their configuration-based solutions:

| Issue | Symptom | Configuration Fix |
|-------|---------|-------------------|
| **OOM during training** | CUDA out of memory | `only_apply_final_grad_penalty = True` |
| **Slow inference** | High action sampling time | Reduce `num_action_samples` |
| **Poor action quality** | Low success rates | Enable Langevin with `use_langevin = True` |
| **Training instability** | Loss divergence | Add `spectral_norm` layers |
| **Convergence issues** | Plateau in performance | Increase network `depth` or `width` |

### Configuration Validation Patterns

Critical configuration combinations to validate:

- If `use_langevin = True`, ensure `add_grad_penalty = True` for stability
- If `only_apply_final_grad_penalty = True`, monitor for quality degradation
- For high-dimensional action spaces, prefer `use_langevin = True`
- For resource-constrained environments, use `fraction_langevin_samples = 0.0`

Sources: [ibc/configs/d4rl/mlp_ebm_langevin_best.gin:53-56](), [ibc/configs/pushing_states/mlp_ebm.gin:45-50]()

---

