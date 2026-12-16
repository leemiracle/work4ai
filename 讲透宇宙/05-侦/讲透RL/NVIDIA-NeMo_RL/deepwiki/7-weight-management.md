<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/RL · page 7 Weight Management · fetched 2026-11-13 -->

# Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/sft-openmathinstruct2-train-loss.png](docs/assets/sft-openmathinstruct2-train-loss.png)
- [docs/assets/sft-openmathinstruct2-train1M-loss.png](docs/assets/sft-openmathinstruct2-train1M-loss.png)
- [docs/design-docs/checkpointing.md](docs/design-docs/checkpointing.md)
- [docs/guides/sft-openmathinstruct2.md](docs/guides/sft-openmathinstruct2.md)
- [examples/converters/convert_dcp_to_hf.py](examples/converters/convert_dcp_to_hf.py)
- [examples/converters/convert_lora_to_hf.py](examples/converters/convert_lora_to_hf.py)
- [examples/converters/convert_megatron_to_hf.py](examples/converters/convert_megatron_to_hf.py)
- [examples/prompts/math.txt](examples/prompts/math.txt)
- [nemo_rl/models/generation/constants.py](nemo_rl/models/generation/constants.py)
- [nemo_rl/weight_sync/__init__.py](nemo_rl/weight_sync/__init__.py)
- [nemo_rl/weight_sync/collective_weight_synchronizer.py](nemo_rl/weight_sync/collective_weight_synchronizer.py)
- [nemo_rl/weight_sync/factory.py](nemo_rl/weight_sync/factory.py)
- [nemo_rl/weight_sync/http_weight_synchronizer.py](nemo_rl/weight_sync/http_weight_synchronizer.py)
- [nemo_rl/weight_sync/interfaces.py](nemo_rl/weight_sync/interfaces.py)
- [nemo_rl/weight_sync/ipc_weight_synchronizer.py](nemo_rl/weight_sync/ipc_weight_synchronizer.py)
- [tests/functional/test_converter_roundtrip.py](tests/functional/test_converter_roundtrip.py)
- [tests/functional/test_converters.sh](tests/functional/test_converters.sh)
- [tests/unit/weight_sync/__init__.py](tests/unit/weight_sync/__init__.py)
- [tests/unit/weight_sync/test_weight_synchronizer.py](tests/unit/weight_sync/test_weight_synchronizer.py)

</details>



## Purpose and Scope

Weight Management in NeMo RL encompasses all mechanisms for synchronizing model weights between training and generation backends, as well as converting checkpoints between different storage formats. This system is critical for enabling the decoupled training-generation architecture where a policy is trained on one backend (DTensor or Megatron) while generation happens on a separate backend (vLLM, SGLang, or Megatron).

**Related Pages:**
- For details on updating generation backend weights from the training policy, see [Weight Synchronization (Refit)](#7.1).
- For documentation on conversion between HuggingFace, Megatron, and DCP checkpoint formats, see [Model Checkpoint Conversion](#7.2).
- For details on IPC via ZMQ and NCCL collective communication patterns, see [IPC and Collective Communication](#7.3).

**Key Responsibilities:**
1. **Weight Synchronization (Refit)**: Transferring updated weights from training policy to generation backend using specialized synchronizers [nemo_rl/weight_sync/factory.py:15-20]().
2. **Checkpoint Format Conversion**: Converting between HuggingFace, Megatron, and DCP formats using dedicated converter scripts [docs/design-docs/checkpointing.md:1-11]().
3. **Communication Protocol Management**: Handling IPC via ZMQ for colocated workers, HTTP streaming for SGLang, and NCCL for non-colocated distributed setups [nemo_rl/weight_sync/factory.py:32-40]().

---

## Weight Synchronization Architecture

Weight synchronization, also called "refit," is the process of updating the generation backend's model weights to match the training policy's current state. The `WeightSynchronizer` abstraction [nemo_rl/weight_sync/interfaces.py:29-33]() defines the lifecycle for these updates.

### System Overview Diagram

```mermaid
graph TB
    subgraph "Training Policy Side"
        TP["Policy Training Workers<br/>(DTensor/Megatron)"]
        TPW["Training Weights<br/>(BF16/FP16)"]
        PRI["prepare_refit_info()<br/>Returns state_dict metadata"]
    end
    
    subgraph "Generation Backend Side"
        GW["Generation Workers<br/>(vLLM/SGLang/Megatron)"]
        GWW["Generation Weights<br/>(May be FP8 quantized)"]
        GPRI["prepare_refit_info()<br/>Receives metadata"]
    end
    
    subgraph "WeightSynchronizer Implementations"
        IPC["IPCWeightSynchronizer<br/>ZMQ/CUDA IPC handles"]
        COLL["CollectiveWeightSynchronizer<br/>NCCL communicator"]
        HTTP["HTTPWeightSynchronizer<br/>SGLang HTTP API"]
    end
    
    subgraph "Deployment Modes"
        COLOC["Colocated Mode<br/>Training & Gen share GPUs"]
        NONCOLOC["Non-Colocated Mode<br/>Dedicated inference GPUs"]
    end
    
    TP --> TPW
    TPW --> PRI
    PRI -->|"state_dict info"| GPRI
    
    COLOC -->|"Uses"| IPC
    COLOC -->|"Uses"| HTTP
    NONCOLOC -->|"Uses"| COLL
    
    IPC -->|"stream_weights_via_ipc_zmq()"| GWW
    COLL -->|"broadcast_weights_for_collective()"| GWW
    HTTP -->|"stream_weights_via_http()"| GWW
    
    TPW -.->|"Synchronous: refit before generation"| GWW
    
    GWW --> GW
```

Sources: [nemo_rl/weight_sync/factory.py:32-58](), [nemo_rl/weight_sync/http_weight_synchronizer.py:21-27](), [tests/functional/test_converters.sh]()

### Deployment and Synchronizers

The `create_weight_synchronizer` factory selects the implementation based on backend and topology [nemo_rl/weight_sync/factory.py:32-40]():

| Mode | Generation Backend | Synchronizer Class | Protocol |
|------|-------------------|--------------------|----------|
| **Colocated** | vLLM / Megatron | `IPCWeightSynchronizer` | ZMQ + CUDA IPC [nemo_rl/weight_sync/factory.py:102-110]() |
| **Colocated** | SGLang | `HTTPWeightSynchronizer` | HTTP Streaming [nemo_rl/weight_sync/http_weight_synchronizer.py:39-44]() |
| **Non-Colocated** | vLLM / Megatron | `CollectiveWeightSynchronizer` | NCCL Collective [nemo_rl/weight_sync/factory.py:80-89]() |

The `refit_verifier.py` tool is provided to validate that weights have been correctly synchronized by comparing logprobs between training and generation backends.

---

## Checkpoint Format Conversion

NeMo RL supports three primary checkpoint formats and provides utilities for converting between them to ensure interoperability.

### Supported Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| **HuggingFace** | Standard state dict with `safetensors` or `bin` [docs/design-docs/checkpointing.md:1-3]() | Interoperability and `AutoModel` compatibility |
| **Megatron** | Native Megatron-Core checkpoint with 6D parallelism [docs/design-docs/checkpointing.md:23-27]() | Large-scale training on Megatron backend |
| **DCP** | PyTorch Distributed Checkpoint (sharded) [docs/design-docs/checkpointing.md:5-7]() | Efficient sharded saving for FSDP2/DTensor training |

### Conversion Utilities

The codebase provides several standalone scripts for format translation:

*   **DCP to HF**: `convert_dcp_to_hf.py` converts sharded DCP weights to standard HuggingFace format [examples/converters/convert_dcp_to_hf.py:69-75]().
*   **Megatron to HF**: `convert_megatron_to_hf.py` exports Megatron-Core checkpoints to HuggingFace, supporting overrides for precision and model names [examples/converters/convert_megatron_to_hf.py:85-92]().
*   **LoRA Merging**: `convert_lora_to_hf.py` supports both merging adapters into a base model or exporting standalone PEFT-compatible adapters [docs/design-docs/checkpointing.md:40-48]().

For detailed usage and roundtrip validation procedures, see [Model Checkpoint Conversion](#7.2).

Sources: [docs/design-docs/checkpointing.md:1-88](), [tests/functional/test_converter_roundtrip.py:19-25]()

---

## LoRA Weight Management

When using Low-Rank Adaptation (LoRA), the system manages both base model weights and adapter weights.

### Conversion Flow for LoRA

```mermaid
graph LR
    subgraph "Megatron Storage"
        MC_BASE["Base Model Checkpoint<br/>(iter_N)"]
        MC_LORA["LoRA Adapter Checkpoint<br/>(run_config.yaml + weights)"]
    end

    subgraph "Converter: convert_lora_to_hf.py"
        BUILD["_build_megatron_model_with_lora()"]
        MERGE{"Merge?"}
        SAVE_M["Save Merged HF Model"]
        SAVE_A["Save PEFT Adapter"]
    end

    MC_BASE --> BUILD
    MC_LORA --> BUILD
    BUILD --> MERGE
    MERGE -- Yes --> SAVE_M
    MERGE -- No --> SAVE_A
```

Sources: [examples/converters/convert_lora_to_hf.py:18-22](), [examples/converters/convert_lora_to_hf.py:94-112]()

*   **Merged Mode**: Folds LoRA weights into base weights for a standalone HF model [docs/design-docs/checkpointing.md:49-52]().
*   **Adapter-only Mode**: Exports weights in HuggingFace PEFT format, useful for serving with vLLM's multi-LoRA support [docs/design-docs/checkpointing.md:63-68]().

---

## Communication Protocols

For efficient weight transfer, NeMo RL implements custom protocols for both local and distributed environments.

### IPC and Shared Memory
`IPCWeightSynchronizer` manages weight staging via a buffer whose size can be fixed via `refit_buffer_size_gb` or computed dynamically based on free GPU memory [nemo_rl/weight_sync/ipc_weight_synchronizer.py:135-144](). It uses `NRL_REFIT_BUFFER_MEMORY_RATIO` (default 0.3) to determine buffer allocation [nemo_rl/weight_sync/http_weight_synchronizer.py:113-123]().

### HTTP Streaming
For SGLang, `HTTPWeightSynchronizer` streams weights directly to the rollout engine URLs using SGLang's internal weight-update API [nemo_rl/weight_sync/http_weight_synchronizer.py:15-19]().

For details on low-level communication patterns, see [IPC and Collective Communication](#7.3).

Sources: [nemo_rl/weight_sync/ipc_weight_synchronizer.py:102-120](), [nemo_rl/weight_sync/http_weight_synchronizer.py:63-89]()

---

