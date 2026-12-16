<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 3 FastRL Core Concepts · fetched 2026-11-22 -->

# FastRL Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page introduces the three core features of FastRL's TLT (Taming the Long Tail) approach: **Lossless On-Policy RL Training**, **Adaptive Rollout Engine**, and **Adaptive Drafter Training**. These features work together to eliminate the long-tail rollout bottleneck in reasoning LLM training while maintaining mathematical correctness of RL algorithms.

For detailed implementation of each feature, see:
- [Lossless On-Policy RL Training](#3.1)
- [Adaptive Rollout Engine](#3.2)
- [Adaptive Drafter Training](#3.3)

For installation and setup, see [Getting Started](#2). For Eagle drafter model training, see [Eagle Model Training System](#4).

**Sources**: [README.md:1-131]()

---

## The TLT Approach

TLT (Taming the Long Tail) addresses a fundamental bottleneck in reinforcement learning for large language models: **long-tail rollouts**. During RL training, the model must generate rollout sequences to collect training data. As reasoning models improve through training, they produce increasingly long reasoning chains, creating a long-tail distribution of rollout lengths. This long tail dominates training time, making traditional RL approaches prohibitively expensive.

FastRL solves this problem through **adaptive speculative decoding**, but with a critical constraint: the speculative decoding must be **lossless** - it cannot alter the distribution of generated rollouts, or it would violate the mathematical properties of the underlying RL algorithm. The TLT approach achieves this by integrating three complementary features:

| Feature | Problem Addressed | Solution |
|---------|------------------|----------|
| Lossless On-Policy RL Training | Maintaining exact RL algorithm behavior | Mathematically correct speculative decoding that preserves rollout distributions |
| Adaptive Rollout Engine | When to use speculative decoding | Dynamic enable/disable based on rollout length predictions and runtime conditions |
| Adaptive Drafter Training | Drafter-target model divergence | Continuous alignment using spare GPU resources during RL training |

**Sources**: [README.md:20-40]()

---

## System Architecture Overview

The following diagram shows how the three core TLT features integrate with the FastRL training pipeline:

```mermaid
graph TB
    subgraph "Training Loop Orchestration"
        verl["verl/<br/>Core RL Framework"]
        examples["examples/grpo_7B.sh<br/>examples/grpo_32B_multi_nodes.sh"]
    end
    
    subgraph "Feature 1: Lossless On-Policy RL"
        lossless["Lossless Guarantee<br/>Exact rollout distribution<br/>preservation"]
        verl_core["verl/ components<br/>RL algorithm implementation"]
        sglang_verify["SGLang verification<br/>Accept/reject mechanism"]
        
        lossless --> verl_core
        lossless --> sglang_verify
    end
    
    subgraph "Feature 2: Adaptive Rollout Engine"
        adaptive_sd["Adaptive SD Pipeline<br/>Dynamic strategy selection"]
        sglang_engine["third-party/sglang/<br/>SGLang with adaptive SD"]
        rollout_predictor["Rollout length prediction<br/>Enable/disable decisions"]
        
        adaptive_sd --> sglang_engine
        adaptive_sd --> rollout_predictor
    end
    
    subgraph "Feature 3: Adaptive Drafter Training"
        drafter_train["Opportunistic drafter updates<br/>Continuous alignment"]
        eagle_model["Eagle single-layer drafter<br/>Lightweight architecture"]
        spare_gpu["Spare GPU resource<br/>harvesting"]
        
        drafter_train --> eagle_model
        drafter_train --> spare_gpu
    end
    
    examples --> verl
    verl --> verl_core
    verl --> sglang_engine
    verl --> drafter_train
    
    sglang_engine --> eagle_model
    eagle_model --> sglang_verify
    
    verl_core -.mathematically lossless.-> sglang_verify
    rollout_predictor -.runtime decisions.-> sglang_engine
    spare_gpu -.alignment updates.-> eagle_model
```

**TLT Architecture**: This diagram illustrates how the three core features integrate into the training pipeline. The `verl/` framework orchestrates RL training, `sglang/` handles adaptive speculative decoding during rollouts, and Eagle drafter models are continuously updated. The lossless guarantee ensures RL correctness, the adaptive engine optimizes performance, and adaptive training maintains drafter quality.

**Sources**: [README.md:28-40](), [README.md:105-115]()

---

## Training Pipeline Flow

The following sequence diagram shows how the three features interact during a single RL training iteration:

```mermaid
sequenceDiagram
    participant Script as examples/grpo_7B.sh
    participant VeRL as verl/
    participant Rollout as Adaptive Rollout Engine
    participant SGLang as third-party/sglang/
    participant Eagle as Eagle Drafter
    participant Drafter as Adaptive Drafter Training
    
    Script->>VeRL: Initialize RL training
    VeRL->>Eagle: Load Eagle model from HF
    
    loop RL Training Step
        VeRL->>Rollout: Request rollout generation
        Rollout->>Rollout: Predict rollout length
        
        alt Long rollout predicted
            Rollout->>SGLang: Enable speculative decoding
            SGLang->>Eagle: Request draft tokens
            Eagle->>SGLang: Generate k draft tokens
            SGLang->>SGLang: Target verifies drafts
            Note over SGLang: Lossless accept/reject
            SGLang->>Rollout: Return rollout
        else Short rollout predicted
            Rollout->>SGLang: Standard inference
            SGLang->>Rollout: Return rollout
        end
        
        Rollout->>VeRL: Rollout data
        VeRL->>VeRL: Compute RL gradients
        VeRL->>VeRL: Update target model
        
        alt Spare GPU available
            VeRL->>Drafter: Opportunistic update signal
            Drafter->>Eagle: Update drafter weights
            Note over Drafter: Align with evolved target
        end
    end
```

**RL Training Flow**: This sequence shows how a typical training iteration progresses. The adaptive rollout engine predicts whether to enable speculative decoding, SGLang executes lossless verification, and the drafter is opportunistically updated when resources are available. This design ensures mathematical correctness while maximizing efficiency.

**Sources**: [README.md:42-103]()

---

## Feature 1: Lossless On-Policy RL Training

Lossless on-policy RL training ensures that speculative decoding **never alters the probability distribution** of generated rollouts. This is critical because RL algorithms like PPO, GRPO, and other policy gradient methods rely on accurate on-policy data - any deviation in the rollout distribution would invalidate convergence guarantees.

### Key Properties

The lossless guarantee is maintained through:

1. **Exact Verification**: The target model verifies every draft token. Accepted tokens are mathematically identical to tokens the target would have generated independently.

2. **Statistical Equivalence**: The probability of accepting a sequence of draft tokens equals the probability the target would have generated that exact sequence.

3. **No Distributional Shift**: Speculative decoding acts as a computational optimization only - it never biases the training data.

### Implementation Overview

```mermaid
graph LR
    RL["verl/<br/>RL Algorithm"]
    Request["Rollout Request"]
    SD["SGLang<br/>Speculative Decoding"]
    Verify["Verification Layer<br/>Accept/Reject Logic"]
    Rollout["Generated Rollout"]
    
    RL --> Request
    Request --> SD
    SD --> Verify
    Verify --> Rollout
    Rollout --> RL
    
    Note1["Mathematically equivalent<br/>to standard sampling"]
    Verify -.-> Note1
```

**Lossless Guarantee Flow**: The verification layer in SGLang ensures that every generated token is statistically equivalent to what the target model would produce independently. This preserves the exact behavior of the RL algorithm in `verl/`.

For detailed implementation, see [Lossless On-Policy RL Training](#3.1).

**Sources**: [README.md:30-32]()

---

## Feature 2: Adaptive Rollout Engine

The adaptive rollout engine dynamically decides **when** and **how** to apply speculative decoding based on runtime conditions. Not all rollouts benefit equally from speculative decoding - short rollouts may have negligible overhead, while long-tail rollouts see significant speedup.

### Dynamic Strategy Selection

The engine operates in multiple modes:

| Mode | Condition | Behavior |
|------|-----------|----------|
| **Speculative Decoding Enabled** | Long rollout predicted, drafter quality high | Full speculative decoding with Eagle drafter |
| **Standard Inference** | Short rollout predicted, or drafter quality low | Direct target model generation |
| **Adaptive Selection** | Runtime evaluation | Switch between modes dynamically per request |

### Code Integration Points

```mermaid
graph TB
    VeRL["verl/<br/>RL training loop"]
    Request["Rollout request<br/>with context"]
    
    Predictor["Rollout Length<br/>Prediction"]
    Decision["Strategy Decision<br/>Logic"]
    
    SGLang["third-party/sglang/<br/>Inference engine"]
    SD["Speculative<br/>Decoding Path"]
    Standard["Standard<br/>Inference Path"]
    
    Result["Rollout result"]
    
    VeRL --> Request
    Request --> Predictor
    Predictor --> Decision
    
    Decision -->|"Enable SD"| SGLang
    Decision -->|"Disable SD"| SGLang
    
    SGLang --> SD
    SGLang --> Standard
    
    SD --> Result
    Standard --> Result
    Result --> VeRL
```

**Adaptive Engine Architecture**: The engine predicts rollout characteristics and makes runtime decisions about speculative decoding. This is implemented in the SGLang integration within `third-party/sglang/`, which receives strategy hints from the `verl/` training loop.

For detailed implementation, see [Adaptive Rollout Engine](#3.2).

**Sources**: [README.md:34-36]()

---

## Feature 3: Adaptive Drafter Training

Adaptive drafter training continuously aligns the Eagle drafter with the evolving target model. During RL training, the target model's distribution shifts as it learns, causing the drafter to become stale. Traditional approaches would require stopping training to retrain the drafter, but FastRL performs **opportunistic updates** using spare GPU resources.

### Opportunistic Update Strategy

The key insight is that RL training does not fully utilize all GPUs at all times. The adaptive drafter training harvests these spare cycles:

```mermaid
graph TB
    subgraph "GPU Resource Timeline"
        T1["Time: RL gradient<br/>computation"]
        T2["Time: Idle or<br/>low utilization"]
        T3["Time: Rollout<br/>generation"]
        T4["Time: Idle or<br/>low utilization"]
        
        T1 --> T2
        T2 --> T3
        T3 --> T4
    end
    
    subgraph "Drafter Update Logic"
        Monitor["Resource<br/>Monitor"]
        Check["Spare GPU<br/>Available?"]
        Update["Update drafter<br/>weights"]
        Skip["Skip update<br/>this step"]
        
        Monitor --> Check
        Check -->|"Yes"| Update
        Check -->|"No"| Skip
    end
    
    T2 -.trigger.-> Monitor
    T4 -.trigger.-> Monitor
    
    Update --> Eagle["Eagle drafter<br/>single-layer model"]
    
    Note1["Continuous alignment<br/>without contention"]
    Update -.-> Note1
```

**Opportunistic Training**: The system monitors GPU utilization and performs drafter updates only when spare resources are available. This avoids contention with the main RL training loop while keeping the drafter aligned with the target model.

### Lightweight Architecture

Eagle drafters use a **single hidden layer** architecture, making updates computationally cheap:

- **Model Size**: ~1-2% of target model parameters
- **Update Time**: Milliseconds per update on spare GPUs
- **Update Frequency**: Opportunistic, not every step (see note in [README.md:102]())

The Eagle model configurations are defined in `eagle-train/configs/` and loaded from HuggingFace (e.g., `mit-han-lab/Qwen2.5-7B-Eagle-RL`).

For detailed implementation, see [Adaptive Drafter Training](#3.3).

**Sources**: [README.md:38-40](), [README.md:68-72](), [README.md:102-103]()

---

## Integration: How the Features Work Together

The three features form a cohesive system where each component enables the others:

```mermaid
graph TB
    subgraph "Lossless Guarantee"
        L1["Exact verification<br/>in SGLang"]
        L2["No distributional<br/>shift"]
        L3["RL correctness<br/>preserved"]
    end
    
    subgraph "Adaptive Engine"
        A1["Predict rollout<br/>length"]
        A2["Dynamic SD<br/>enable/disable"]
        A3["Strategy<br/>selection"]
    end
    
    subgraph "Adaptive Drafter"
        D1["Monitor GPU<br/>utilization"]
        D2["Opportunistic<br/>updates"]
        D3["Maintain acceptance<br/>rate"]
    end
    
    subgraph "Outcomes"
        O1["Up to 3.5x speedup"]
        O2["Zero accuracy<br/>degradation"]
        O3["Efficient resource<br/>utilization"]
    end
    
    L1 --> L3
    L2 --> L3
    L3 --> O2
    
    A1 --> A2
    A2 --> A3
    A3 --> O1
    
    D1 --> D2
    D2 --> D3
    D3 --> O1
    
    L3 -.enables.-> A2
    A3 -.requires.-> D3
    D3 -.maintains.-> L1
    
    O1 --> O3
    O2 --> O3
```

**Feature Integration**: The lossless guarantee enables safe use of speculative decoding, the adaptive engine maximizes its benefit, and adaptive training maintains drafter quality. Together, they achieve significant speedup without compromising RL algorithm correctness.

**Sources**: [README.md:20-40]()

---

## Practical Considerations

### Training Scripts

FastRL provides example training scripts that demonstrate the integrated TLT approach:

- **Single-node training**: [examples/grpo_7B.sh]() - 7B model with GRPO algorithm
- **Multi-node training**: [examples/grpo_32B_multi_nodes.sh]() - 32B model with Slurm orchestration
- **Benchmarking**: [examples/bench_sd.sh]() - Evaluate speculative decoding speedup

These scripts configure all three TLT features and demonstrate best practices for integration.

### Drafter Update Frequency

The README notes ([README.md:102-103]()):
> We observe that well-trained drafter maintains high acceptance lengths over many RL steps. We do not recommend updating it every step, as this may introduce occasional contention.

This reflects the adaptive drafter training philosophy: updates should be **opportunistic** rather than **mandatory**. The system monitors resource availability and only updates when it won't interfere with the main training loop.

### Model Preparation

For maximum effectiveness, FastRL recommends starting with Eagle-trained drafter models:

- [🤗 Qwen2.5-7B-Eagle-RL](https://huggingface.co/mit-han-lab/Qwen2.5-7B-Eagle-RL)
- [🤗 Qwen2.5-32B-Eagle-RL](https://huggingface.co/mit-han-lab/Qwen2.5-32B-Eagle-RL)

These models are pre-trained using the [Eagle Model Training System](#4) and optimized for speculative decoding in RL contexts.

**Sources**: [README.md:64-103]()

---

## Summary

FastRL's TLT approach achieves efficient RL training through three integrated features:

1. **Lossless On-Policy RL Training** ([#3.1](#3.1)) - Maintains mathematical correctness by preserving exact rollout distributions
2. **Adaptive Rollout Engine** ([#3.2](#3.2)) - Dynamically enables speculative decoding when beneficial
3. **Adaptive Drafter Training** ([#3.3](#3.3)) - Continuously aligns lightweight drafters with evolving target models

These features are implemented across the `verl/` RL framework, `third-party/sglang/` inference engine, and Eagle drafter models, orchestrated by training scripts in `examples/`. The result is **up to 3.5x speedup** in RL training with **zero accuracy degradation**.

For implementation details of each feature, see the respective sub-pages. For Eagle drafter training, see [Eagle Model Training System](#4).

**Sources**: [README.md:1-131]()

---

