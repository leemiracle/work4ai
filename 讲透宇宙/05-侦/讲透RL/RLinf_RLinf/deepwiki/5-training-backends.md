<!-- source: DeepWiki mcp.deepwiki.com · repo RLinf/RLinf · page 5 Training Backends · fetched 2026-11-13 -->

# Training Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py](rlinf/hybrid_engines/fsdp/fsdp_model_manager.py)
- [rlinf/hybrid_engines/fsdp/utils.py](rlinf/hybrid_engines/fsdp/utils.py)
- [rlinf/models/embodiment/openpi/pi0.py](rlinf/models/embodiment/openpi/pi0.py)
- [tests/unit_tests/test_fsdp.py](tests/unit_tests/test_fsdp.py)

</details>



This page provides a high-level overview of the training backends supported in RLinf—**FSDP** and **Megatron**—along with their integration with high-throughput inference engines. RLinf abstracts distributed training operations behind unified model managers to support diverse model scales and architectures, ranging from embodied Vision-Language-Action (VLA) policies to large-scale agentic reasoning models.

For deep technical details, configuration options, and advanced strategies, refer to the respective child pages:
- [FSDP Backend](#5.1) — Documenting `FSDPModelManager`, FSDP/FSDP2 sharding strategies, mixed precision, CPU offloading, and HuggingFace/VLA integrations [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]().
- [Megatron Backend](#5.2) — Explaining `MegatronModelManager`, model parallelism dimensions (TP/PP/EP/CP/DP), weight resharding, checkpoint conversion, and FUSCO MoE optimizations.
- [Inference Engine Integration](#5.3) — Documenting integration with SGLang, vLLM, and HuggingFace for high-throughput rollout generation.

---

## Backend Architecture Overview

RLinf abstracts distributed training operations behind unified model manager classes that wrap PyTorch models with distributed execution capabilities. The choice of backend dictates how parameters are sharded across accelerators and how gradients are synchronized during backward passes.

Diagram: FSDP and Megatron Model Manager Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Manager["ModelManagers"]
    end
    subgraph "CodeEntitySpace"
        FSDPMgr["FSDPModelManager"]
        MegatronMgr["MegatronModelManager"]
        FSDPStrat["FSDPStrategyBase"]
        FSDPv["create_device_mesh"]
    end
    Manager --> FSDPMgr
    Manager --> MegatronMgr
    FSDPMgr --> FSDPStrat
    FSDPMgr --> FSDPv
```
Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71](), [rlinf/hybrid_engines/fsdp/utils.py:67-97]()

---

## FSDP Backend Overview

The FSDP backend leverages PyTorch's Fully Sharded Data Parallel (`FSDP` and `FSDP2`) infrastructure to shard model parameters, gradients, and optimizer states across data-parallel ranks. It natively supports HuggingFace transformer models and Vision-Language-Action (`VLA`) architectures, making it the primary choice for embodied AI tasks and rapid prototyping. The `FSDPModelManager` handles the initialization and management of FSDP-wrapped models, including automatic mixed precision (AMP) context creation and device mesh setup [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-116](), [rlinf/hybrid_engines/fsdp/utils.py:67-97](). 

For comprehensive documentation on `FSDPModelManager`, sharding strategies, mixed precision policies, CPU offloading, and distributed checkpointing (DCP), see [FSDP Backend](#5.1).

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-116](), [rlinf/hybrid_engines/fsdp/utils.py:67-97]()

---

## Megatron Backend Overview

The Megatron backend integrates Megatron-Core to provide advanced multidimensional parallelism—including Tensor Parallelism (`TP`), Pipeline Parallelism (`PP`), Expert Parallelism (`EP`), Context Parallelism (`CP`), and Data Parallelism (`DP`). It is designed for massive agentic reasoning tasks and large language models requiring specialized MoE routing and weight resharding. The `MegatronModelManager` initializes Megatron's distributed environment and builds the transformer configuration. 

For detailed coverage of `MegatronModelManager`, parallelism dimensions, checkpoint conversion utilities, and FUSCO MoE optimizations, see [Megatron Backend](#5.2).

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]()

---

## Inference Engine Integration Overview

To generate trajectories and rollouts efficiently, training actors synchronize their weights with high-throughput inference engines such as SGLang, vLLM, or native HuggingFace implementations. This integration is crucial for tasks like agentic reasoning, where efficient rollout generation directly impacts training throughput. Workers like `FSDPInference` manage weight synchronization and inference execution by receiving needed shards from actor ranks [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]().

Diagram: Inference Engine and Rollout Integration
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Rollout["RolloutAndInference"]
    end
    subgraph "CodeEntitySpace"
        FSDPInf["FSDPInference"]
        Actor["FSDPActorWorker"]
        SGLang["SGLangEngine"]
        vLLM["vLLMEngine"]
    end
    Rollout --> FSDPInf
    Rollout --> Actor
    FSDPInf --> SGLang
    FSDPInf --> vLLM
```
Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]()

For complete details on SGLang (in-process and server modes), vLLM, HTTP routers, and weight reloading protocols, see [Inference Engine Integration](#5.3).

Sources: [rlinf/hybrid_engines/fsdp/fsdp_model_manager.py:68-71]()

---

