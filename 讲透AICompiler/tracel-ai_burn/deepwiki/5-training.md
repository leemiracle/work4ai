<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 5 Training · fetched 2026-11-17 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-train/src/components.rs](crates/burn-train/src/components.rs)
- [crates/burn-train/src/learner/base.rs](crates/burn-train/src/learner/base.rs)
- [crates/burn-train/src/learner/supervised/paradigm.rs](crates/burn-train/src/learner/supervised/paradigm.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/epoch.rs](crates/burn-train/src/learner/supervised/strategies/ddp/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs](crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/ddp/worker.rs](crates/burn-train/src/learner/supervised/strategies/ddp/worker.rs)
- [crates/burn-train/src/learner/supervised/strategies/multi/epoch.rs](crates/burn-train/src/learner/supervised/strategies/multi/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs](crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs)
- [crates/burn-train/src/learner/supervised/strategies/single/epoch.rs](crates/burn-train/src/learner/supervised/strategies/single/epoch.rs)
- [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs](crates/burn-train/src/learner/supervised/strategies/single/strategy.rs)
- [crates/burn-train/src/metric/processor/async_wrapper.rs](crates/burn-train/src/metric/processor/async_wrapper.rs)
- [examples/custom-learning-strategy/src/training.rs](examples/custom-learning-strategy/src/training.rs)

</details>



This wiki page provides an overview of the training infrastructure in the Burn deep learning framework. The framework offers a high-level supervised training abstraction with automatic epoch management, metrics, and checkpointing, as well as low-level primitives for custom training loops, distributed data parallel training, and reinforcement learning.

This is a **parent page**. For detailed coverage, see the child pages:  
- [Training Pipeline](#5.1) — The complete training workflow: `TrainStep`/`InferenceStep` traits, `SupervisedTraining` orchestrator, `Learner` builder, the training loop, early stopping, checkpointing, evaluator, and DDP multi-GPU strategies [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]().  
- [Optimizers](#5.2) — Optimizer trait, gradient clipping, `OptimizerAdaptor`, and common optimizer implementations in `burn-optim` (SGD, Adam, AdamW, AdaGrad, RMSProp, LBFGS, Adan, Muon, Lamb, Lion, Adafactor) and gradient accumulation.  
- [Learner Strategies and Metrics](#5.3) — Learning rate schedulers, metric tracking (accuracy, loss, precision, recall, AUROC, BLEU, ROUGE, perplexity), vision metrics (SSIM, PSNR, Dice, FID, LPIPS), metric processors/stores, and rendering (CLI/TUI).  
- [Distributed Training](#5.4) — Distributed training support: the `DistributedBackend` trait in `burn-backend` for all-reduce/reduce/broadcast primitives; the DDP learning strategy; `DistributedConfig` and `CollectiveTensor` types; layer/pipeline parallelism in `burn-core`, and integration with supervised training strategies.  
- [Reinforcement Learning](#5.5) — Reinforcement learning support via the `burn-rl` crate and `burn-train` RL learner. Covers `Environment`, `Policy`, and `PolicyLearner` traits; `RLTraining` orchestrator; off-policy strategies; transition buffers; RL metrics; and the DQN agent example.

---

## Overview

Burn provides flexible approaches to training deep learning models, ranging from ready-to-use orchestrators to fully customizable manual loops:

1. **Supervised Training (`burn-train`)**  
   The `SupervisedTraining` builder coordinates training and validation splits along with metrics and checkpointing. It uses the `Learner` struct as the core orchestrator to manage the model, optimizer, and learning rate scheduler [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](). This orchestrator supports single-device, multi-device, and Distributed Data Parallel (DDP) execution strategies. The training pipeline handles epochs, early stopping, and evaluation automatically.

2. **Custom Training Loops**  
   For complex scenarios such as GANs or fine-tuned control flows, Burn exposes core primitives to manually implement training steps, including explicit backward passes and fine-grained gradient updates using training traits. This offers maximum flexibility beyond the packaged orchestrators.

3. **Optimizers and Learning Rate Schedulers**  
   Burn supports modular optimizers conforming to the underlying optimizer traits, gradient clipping, and adapter patterns for customization [crates/burn-train/src/learner/base.rs:19-51](). Learning rate schedulers provide fine control over dynamic learning rate adjustment during training phases.

4. **Reinforcement Learning**  
   Specialized training orchestrators and traits support reinforcement learning paradigms through the `burn-rl` crate, including policy and environment abstractions, off-policy training strategies, transition replay buffers, and RL-specific metrics.

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](), [crates/burn-train/src/learner/base.rs:19-51]()

---

## Core Training Abstractions

### Learner, SupervisedTraining, and Execution Strategies

| Concept                   | Code Entity                 | Role                                                   | Source Location                                         |
|---------------------------|-----------------------------|--------------------------------------------------------|---------------------------------------------------------|
| **Learner**               | `Learner<M>`                | Central orchestrator managing model, optimizer, scheduler | [crates/burn-train/src/learner/base.rs:19-24]()         |
| **SupervisedTraining**    | `SupervisedTraining<M>`     | Configures the training setup; launches training loop    | [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]() |

The `Learner` struct manages training iterations, applying optimizer updates and stepping learning rate schedulers [crates/burn-train/src/learner/base.rs:53-130](). The `SupervisedTraining` builder configures everything needed for orchestrated supervised training: loaders, metrics, progress loggers, early stopping, checkpointing, and execution devices [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]().

Execution strategies abstract hardware configurations supporting training topologies such as single device (`SingleDeviceTrainingStrategy` [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-16]()), multi-device (`MultiDeviceLearningStrategy` [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-13]()), and Distributed Data Parallel training (`DdpTrainingStrategy` [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs:42-47]()).

### Learning Rate Schedulers and Parameter Groups

Learner integrates with learning rate schedulers that adjust the learning rate dynamically during training. Parameter groups enable applying different optimization hyperparameters (e.g., learning rates or weight decays) to subsets of model parameters, supporting fine-grained control essential for transfer learning and complex models [crates/burn-train/src/learner/base.rs:19-51]().

Sources: [crates/burn-train/src/learner/base.rs:19-51](), [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](), [crates/burn-train/src/learner/base.rs:53-130](), [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-16](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-13](), [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs:42-47]()

---

## System Diagrams

Training Entity Mapping Diagram:
```mermaid
graph TD
    ST["SupervisedTraining<M>"]
    L["Learner<M>"]
    SDTS["SingleDeviceTrainingStrategy"]
    MDLS["MultiDeviceLearningStrategy"]
    DDPS["DdpTrainingStrategy"]
    TS["TrainingStrategy<M>"]

    ST -- "launches" --> L
    ST -- "uses" --> TS
    TS -- "enum variant" --> SDTS
    TS -- "enum variant" --> MDLS
    TS -- "enum variant" --> DDPS
    SDTS -- "coordinates" --> L
    MDLS -- "coordinates" --> L
    DDPS -- "coordinates" --> L
```

Sources: [crates/burn-train/src/learner/supervised/paradigm.rs:43-71](), [crates/burn-train/src/learner/base.rs:19-24](), [crates/burn-train/src/learner/supervised/strategies/single/strategy.rs:10-16](), [crates/burn-train/src/learner/supervised/strategies/multi/strategy.rs:10-13](), [crates/burn-train/src/learner/supervised/strategies/ddp/strategy.rs:42-47]()

Learning Rate Step Flow Diagram:
```mermaid
sequenceDiagram
    participant L as "Learner<M>"
    participant MLS as "ModuleLrScheduler"
    participant MO as "ModuleOptimizer"
    participant M as "Module"

    L->>MLS: "lr_step()"
    MLS-->>L: "ModuleLearningRate"
    L->>M: "train_step(item)"
    M-->>L: "TrainOutput<TrainingModelOutput<M>>"
    L->>MO: "optimizer_step(grads)"
    MO-->>M: "optimize(optim, lr, grads)"
    M-->>L: "updated_model"
```

Sources: [crates/burn-train/src/learner/base.rs:69-72](), [crates/burn-train/src/learner/base.rs:94-98](), [crates/burn-train/src/learner/base.rs:87-89](), [crates/burn-train/src/learner/base.rs:99-101]()

---

## Child Pages

- [Training Pipeline](#5.1) — The complete training workflow: `TrainStep`/`InferenceStep` traits, `SupervisedTraining` orchestrator, `Learner` builder, training loop, early stopping, checkpointing, evaluator, and learning strategies.
- [Optimizers](#5.2) — Optimizer trait, gradient clipping, `OptimizerAdaptor`, and implementations in `burn-optim` (SGD, Adam, AdamW, AdaGrad, RMSProp, LBFGS, Adan, Muon, Lamb, Lion, Adafactor) and gradient accumulation.
- [Learner Strategies and Metrics](#5.3) — Learning rate schedulers, metric tracking (accuracy, loss, precision, recall, AUROC, BLEU, ROUGE, perplexity), vision metrics (SSIM, PSNR, Dice, FID, LPIPS), metric processors/stores, and rendering (CLI/TUI).
- [Distributed Training](#5.4) — Distributed training: `DistributedBackend` trait for all-reduce/reduce/broadcast primitives, the DDP learning strategy, `DistributedConfig` and `CollectiveTensor` types, layer/pipeline parallelism in `burn-core`, and integration with supervised training.
- [Reinforcement Learning](#5.5) — RL support via `burn-rl` and the `burn-train` RL learner: `Environment`, `Policy`, `PolicyLearner` traits; `RLTraining` orchestrator; off-policy strategies; transition buffers; RL metrics; and the DQN agent example.

Sources: [crates/burn-train/src/learner/base.rs:19-24](), [crates/burn-train/src/learner/supervised/paradigm.rs:43-71]()

---

