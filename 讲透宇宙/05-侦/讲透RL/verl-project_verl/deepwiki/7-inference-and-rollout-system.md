<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 7 Inference and Rollout System · fetched 2026-11-13 -->

# Inference and Rollout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/workers/rollout/replica.py](verl/workers/rollout/replica.py)
- [verl/workers/rollout/sglang_rollout/async_sglang_server.py](verl/workers/rollout/sglang_rollout/async_sglang_server.py)
- [verl/workers/rollout/sglang_rollout/sglang_rollout.py](verl/workers/rollout/sglang_rollout/sglang_rollout.py)
- [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py](verl/workers/rollout/trtllm_rollout/trtllm_async_server.py)
- [verl/workers/rollout/vllm_rollout/vllm_async_server.py](verl/workers/rollout/vllm_rollout/vllm_async_server.py)

</details>



The inference and rollout system provides high-throughput sequence generation for RL training by managing specialized LLM serving backends (`vLLM`, `SGLang`, `TensorRT-LLM`) as HTTP servers [verl/workers/rollout/replica.py:70-130](). This system handles the rollout generation phase in the PPO training pipeline, turning prompts into trajectories using current policy weights.

---

## Architecture Overview

The inference system follows a replica-based architecture where each `RolloutReplica` manages one or more inference server instances. The architecture cleanly separates replica orchestration, HTTP serving, and worker-level adapter logic [verl/workers/rollout/replica.py:70-130]().

### Diagram: Rollout System Three-Layer Architecture
```mermaid
graph TB
    subgraph Layer1["ReplicaManagementLayer"]
        RolloutReplica["verl/workers/rollout/replica.py:RolloutReplica"]
        vLLMReplica["vLLMReplica"]
        SGLangReplica["SGLangReplica"]
        TRTLLMReplica["TRTLLMReplica"]
        
        RolloutReplica --> vLLMReplica
        RolloutReplica --> SGLangReplica
        RolloutReplica --> TRTLLMReplica
    end
    
    subgraph Layer2["HTTPServerLayer"]
        vLLMHttpServer["verl/workers/rollout/vllm_rollout/vllm_async_server.py:vLLMHttpServer"]
        SGLangHttpServer["verl/workers/rollout/sglang_rollout/async_sglang_server.py:SGLangHttpServer"]
        TRTLLMHttpServer["verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:TRTLLMHttpServer"]
        
        vLLMReplica -->|"launch_servers()"| vLLMHttpServer
        SGLangReplica -->|"launch_servers()"| SGLangHttpServer
        TRTLLMReplica -->|"launch_servers()"| TRTLLMHttpServer
    end
    
    subgraph Layer3["WorkerAdapterLayer"]
        ServerAdapter["verl/workers/rollout/sglang_rollout/sglang_rollout.py:ServerAdapter"]
        
        vLLMReplica -.->|"HYBRID mode"| ServerAdapter
        SGLangReplica -.->|"HYBRID mode"| ServerAdapter
        TRTLLMReplica -.->|"HYBRID mode"| ServerAdapter
    end
    
    subgraph DataStructures["DataStructures"]
        TokenOutput["verl/workers/rollout/replica.py:TokenOutput"]
        RolloutConfig["RolloutConfig"]
        RolloutMode["verl/workers/rollout/replica.py:RolloutMode"]
    end
    
    vLLMHttpServer -->|"returns"| TokenOutput
    SGLangHttpServer -->|"returns"| TokenOutput
    TRTLLMHttpServer -->|"returns"| TokenOutput
```
Sources: [verl/workers/rollout/replica.py:70-130](), [verl/workers/rollout/vllm_rollout/vllm_async_server.py:103-108](), [verl/workers/rollout/sglang_rollout/async_sglang_server.py:130-135](), [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:84-85]()

---

## Rollout Replica Architecture and Deployment Modes

The system supports three distinct deployment modes via the `RolloutMode` enum: `HYBRID` (time-shared GPU between training and inference), `COLOCATED` (separate processes on shared placement group), and `STANDALONE` (completely disaggregated resources) [verl/workers/rollout/replica.py:54-68](). Each `RolloutReplica` is an individual server instance that can be deployed across single or multiple nodes [verl/workers/rollout/replica.py:65-85]().

For full details on replica management and deployment topologies, see [Rollout Replica Architecture](#7.1).

Sources: [verl/workers/rollout/replica.py:54-68](), [verl/workers/rollout/replica.py:65-85]()

---

## vLLM Integration

The vLLM backend integration utilizes `vLLMHttpServer` and asynchronous engine execution to serve requests with high throughput [verl/workers/rollout/vllm_rollout/vllm_async_server.py:103-108](). It includes native prompt logprob extraction, quantization patching, and Multi-Token Prediction (MTP) speculative decoding support [verl/workers/rollout/vllm_rollout/vllm_async_server.py:68-76]().

For details on vLLM-specific optimizations and asynchronous generation, see [vLLM Integration](#7.2).

Sources: [verl/workers/rollout/vllm_rollout/vllm_async_server.py:103-108](), [verl/workers/rollout/vllm_rollout/vllm_async_server.py:68-76]()

---

## SGLang Integration

The SGLang backend integration manages `SGLangHttpServer` and the underlying SGLang Runtime (SRT) [verl/workers/rollout/sglang_rollout/async_sglang_server.py:130-135](). It leverages RadixAttention for efficient prefix caching across multi-turn dialogues and custom logprob adapters to match upstream generation contracts [verl/workers/rollout/sglang_rollout/async_sglang_server.py:80-128]().

For details on SGLang setup and execution, see [SGLang Integration](#7.3).

Sources: [verl/workers/rollout/sglang_rollout/async_sglang_server.py:130-135](), [verl/workers/rollout/sglang_rollout/async_sglang_server.py:80-128]()

---

## Agent Loop System

The agent loop system handles interactive, multi-turn tool-calling workflows during rollout generation. It coordinates workers through `AgentLoopWorker` and `AsyncLLMServerManager` to execute parse-act-observe loops. The `TokenOutput` data model supports capturing `routed_experts` for advanced agent behaviors [verl/workers/rollout/replica.py:39-51]().

For details on the state machine and load balancing, see [Agent Loop System](#7.4).

Sources: [verl/workers/rollout/replica.py:39-51]()

---

## Multi-Modal Support

Multi-modal rollouts process vision-language inputs such as images and video frames [verl/workers/rollout/vllm_rollout/vllm_async_server.py:61-62](). Models like Qwen2.5-VL are supported via placeholder token management and image token de-duplication routines [verl/workers/rollout/vllm_rollout/vllm_async_server.py:63-64]().

For details on vision processing, see [Multi-modal Support](#7.5).

Sources: [verl/workers/rollout/vllm_rollout/vllm_async_server.py:61-62](), [verl/workers/rollout/vllm_rollout/vllm_async_server.py:63-64]()

---

## Weight Synchronization

Weight synchronization bridges the training engines (e.g., FSDP, Megatron) and rollout servers in `HYBRID` deployment modes. Components such as `BucketedWeightSender` and `ServerAdapter` handle tensor packing, CUDA IPC transfers, and naming normalizations [verl/workers/rollout/sglang_rollout/sglang_rollout.py:34-35]().

### Diagram: Weight Synchronization Code Mapping
```mermaid
graph LR
    subgraph TrainingEngine["TrainingEngineModule"]
        FSDPEngine["verl/workers/engine/fsdp.py:FSDPEngine"]
        MegatronEngine["verl/workers/engine/megatron.py:MegatronEngine"]
    end
    
    subgraph TransferLayer["WeightTransferLayer"]
        BucketedWeightSender["verl/workers/rollout/vllm_rollout/bucketed_weight_transfer.py:BucketedWeightSender"]
        ServerAdapter["verl/workers/rollout/sglang_rollout/sglang_rollout.py:ServerAdapter"]
    end
    
    subgraph InferenceBackend["InferenceBackendModule"]
        vLLMHttpServer["verl/workers/rollout/vllm_rollout/vllm_async_server.py:vLLMHttpServer"]
        SGLangHttpServer["verl/workers/rollout/sglang_rollout/async_sglang_server.py:SGLangHttpServer"]
        TRTLLMHttpServer["verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:TRTLLMHttpServer"]
    end
    
    FSDPEngine --> BucketedWeightSender
    MegatronEngine --> BucketedWeightSender
    BucketedWeightSender --> ServerAdapter
    ServerAdapter --> vLLMHttpServer
    ServerAdapter --> SGLangHttpServer
    ServerAdapter --> TRTLLMHttpServer
```
Sources: [verl/workers/rollout/sglang_rollout/sglang_rollout.py:34-35]()

For details on delta weight updates and transfer protocols, see [Weight Synchronization](#7.6).

Sources: [verl/workers/rollout/sglang_rollout/sglang_rollout.py:34-35]()

---

## TensorRT-LLM Integration

The TensorRT-LLM backend integrates NVIDIA's highly optimized runtime engines into the rollout system to maximize sequence generation performance on supported hardware. The `TRTLLMHttpServer` manages the inference process, including resolving chat stop tokens for accurate generation [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:84-85](), [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:44-81]().

For details on configuration and execution, see [TensorRT-LLM Integration](#7.7).

Sources: [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:84-85](), [verl/workers/rollout/trtllm_rollout/trtllm_async_server.py:44-81]()

---

