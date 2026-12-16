<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · page 2 Training Core · fetched 2026-11-13 -->

# Training Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [src/algo.cu](src/algo.cu)
- [src/ini.h](src/ini.h)
- [src/ocean.cu](src/ocean.cu)
- [src/protein.cu](src/protein.cu)
- [src/pufferenv.h](src/pufferenv.h)
- [src/pufferl.cu](src/pufferl.cu)

</details>



The Training Core is PufferLib's high-performance C and CUDA training stack located in `src/`. It manages everything from vectorized environment rollout collection and asynchronous actor-learner pipelining to GPU-accelerated neural network kernels, Bayesian hyperparameter optimization, self-play policy pools, and lightweight CPU inference runtimes. 

This page provides a high-level overview of the training stack components. For detailed technical specifications, algorithms, and implementation deep dives, refer to the respective child pages linked below.

---

## PuffeRL Rollout and Training Loop

The rollout and training loop orchestrates experience collection and gradient updates. Implemented primarily in `src/pufferl.cu`, it manages structures like `RolloutBuf` [src/pufferl.cu:220-232], VecEnv worker threads, asynchronous actor-learner pipelining, CUDA graphs, and the core PPO update sequence. 

Environments step concurrently while GPU kernels evaluate policies, maximizing hardware utilization. Once rollouts fill the horizon, advantages are computed and mini-batch PPO epochs optimize the network parameters.

For details, see [PuffeRL Rollout and Training Loop](#2.1).

### Diagram: Rollout and Training Loop Architecture

```mermaid
graph TB
    subgraph "RolloutCollection [src/pufferl.cu]"
        RolloutBuf["RolloutBuf"]
        VecEnvWorkers["VecEnvWorkerThreads"]
        AsyncPipeline["AsyncActorLearnerPipelining"]
    end
    
    subgraph "OptimizationSequence [src/pufferl.cu]"
        CudaGraphs["CUDAGraphs"]
        AdvantageCompute["AdvantageComputation"]
        PPOEpochs["PPOTrainingEpochs"]
    end
    
    RolloutBuf --> VecEnvWorkers
    VecEnvWorkers --> AsyncPipeline
    AsyncPipeline --> CudaGraphs
    CudaGraphs --> AdvantageCompute
    AdvantageCompute --> PPOEpochs
```
Sources: [src/pufferl.cu:220-252](), [build.sh:5-23]()

---

## Neural Architecture and CUDA Kernels

Neural network primitives, custom encoders, decoders, and loss functions are implemented in `src/algo.cu`. This module provides high-throughput matrix multiplication primitives (`puf_mm`, `puf_mm_tn`, `puf_mm_nn`) [src/algo.cu:118-146], MinGRU prefix-scan forward and backward kernels, fused PPO loss computations [src/algo.cu:67-77], Generalized Advantage Estimation (GAE), and the Muon optimizer.

Custom encoders for complex environments (such as OSRS and NetHack) interface directly with these primitives via standardized function pointer tables (`Encoder`, `Decoder`, `Network`) [src/algo.cu:23-77].

For details, see [Neural Architecture and CUDA Kernels](#2.2).

### Diagram: Neural Architecture and Kernel Subsystems

```mermaid
graph TB
    subgraph "KernelPrimitives [src/algo.cu]"
        PufMM["puf_mm"]
        MinGRU["MinGRU_PrefixScan"]
        FusedLoss["ppo_loss_fwd_bwd"]
        Optimizer["MuonOptimizer"]
    end
    
    subgraph "ModelStructures [src/algo.cu]"
        EncoderStruct["EncoderStruct"]
        DecoderStruct["DecoderStruct"]
        NetworkStruct["NetworkStruct"]
    end
    
    EncoderStruct --> PufMM
    NetworkStruct --> MinGRU
    FusedLoss --> Optimizer
    DecoderStruct --> PufMM
```
Sources: [src/algo.cu:23-146](), [src/ocean.cu:55-84]()

---

## Protein Hyperparameter Sweeps

Automated hyperparameter optimization is handled by `src/protein.cu`, which implements a Gaussian-Process (Matern-3/2 kernel) Bayesian optimizer [src/protein.cu:109-131]. It exposes suggest/observe interfaces, evaluates acquisition functions over search spaces declared in INI configuration files [protein.cu:38-49], and supports robust multi-run management.

For details, see [Protein Hyperparameter Sweeps](#2.3).

Sources: [src/protein.cu:38-131]()

---

## Self-Play, Policy Pools and Bot Ladders

PufferLib supports multi-agent and competitive training via historical policy pools, multi-policy vectorization, opponent resampling, and scripted bot evaluation ladders. These features are configured through `[selfplay]` and `[bot_eval]` sections in the configuration system and executed natively in the training loops.

For details, see [Self-Play, Policy Pools and Bot Ladders](#2.4).

Sources: [src/pufferenv.h:51-57](), [build.sh:23-23]()

---

## PufferCPU Inference Runtime

For lightweight deployment, embedded evaluation, and web execution, `src/puffercpu.c` provides a dependency-free C inference engine. It handles weight loading, linear, convolutional, and embedding layers, MinGRU recurrence, and multidiscrete action sampling without requiring a PyTorch or CUDA runtime.

For details, see [PufferCPU Inference Runtime](#2.5).

Sources: [build.sh:10-17](), [src/pufferenv.h:33-40]()

---

