<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 9 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verl-tinker-tests.yml](.github/workflows/verl-tinker-tests.yml)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/REQUIRED_VERL.txt](verl_tinker/REQUIRED_VERL.txt)
- [verl_tinker/client_examples/pyproject.toml](verl_tinker/client_examples/pyproject.toml)
- [verl_tinker/pyproject.toml](verl_tinker/pyproject.toml)
- [verl_tinker/src/verl_tinker/backends/_loss.py](verl_tinker/src/verl_tinker/backends/_loss.py)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_config_utils.py](verl_tinker/tests/test_config_utils.py)
- [verl_tinker/tests/test_tinker_ops_sample.py](verl_tinker/tests/test_tinker_ops_sample.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)
- [verl_tinker/uv.lock](verl_tinker/uv.lock)

</details>



This page covers advanced features for extending and customizing verl-recipe training pipelines. Topics include implementing custom reward functions, training vision-language models, configuring LoRA adapters, and debugging techniques.

For training infrastructure details, see [Training Infrastructure](#4). For specific algorithm implementations, see [Training Algorithms](#5).

---

## 9.1 Custom Reward Functions

Custom reward functions allow task-specific evaluation of model responses during RL training. The reward function interface is standardized across all training algorithms (PPO, PRIME, DAPO).

### 9.1.1 Reward Function Interface

The reward function must accept a `DataProto` batch and return token-level scores with optional metadata.

**Reward Function Signature**

```python
def compute_score(batch: DataProto) -> tuple[torch.Tensor, dict]:
    """
    Args:
        batch: DataProto containing:
            - batch['input_ids']: (batch_size, seq_len) full sequences
            - batch['responses']: (batch_size, response_len) generated tokens
            - batch['attention_mask']: (batch_size, seq_len) padding mask
            - non_tensor_batch['raw_prompt']: List of original prompt strings
            - non_tensor_batch['ground_truth']: Optional list of correct answers
    
    Returns:
        scores: (batch_size,) or (batch_size, response_len) token-level rewards
        info: Dict with metrics like {'accuracy': float, 'success_rate': float}
    """
    pass
```

### 9.1.2 Integration via GenRM and Remote APIs

In addition to local Python functions, verl-recipe supports remote Generative Reward Models (GenRM) via HTTP APIs. This is particularly useful for using larger models as judges or offloading reward computation to dedicated inference servers like vLLM or SGLang.

For details, see [Custom Reward Functions](#9.1).

**Sources:** [verl_tinker/src/verl_tinker/backends/colocated.py:114-115](), [verl_tinker/src/verl_tinker/backends/_loss.py:159-160]()

---

## 9.2 Multi-modal Training

verl-recipe supports training vision-language models (VLMs) with specialized LoRA configurations that allow selective freezing of vision and language components.

### 9.2.1 VLM Component Structure

VLMs consist of three main components:

```mermaid
graph TB
    subgraph "Vision Encoder"
        VISION_MODEL["Vision Model<br/>freeze_vision_model"]
        VISION_PROJ["Vision Projection<br/>freeze_vision_projection"]
    end
    
    subgraph "Language Decoder"
        LANGUAGE_MODEL["Language Model<br/>freeze_language_model"]
        LM_HEAD["LM Head<br/>Output projection"]
    end
    
    subgraph "Training Configuration"
        VLM_LORA["lora.type: vlm_lora"]
        FREEZE_CONFIG["Selective freezing flags"]
    end
    
    VISION_MODEL --> VISION_PROJ
    VISION_PROJ --> LANGUAGE_MODEL
    LANGUAGE_MODEL --> LM_HEAD
    
    VLM_LORA --> FREEZE_CONFIG
    FREEZE_CONFIG --> VISION_MODEL
    FREEZE_CONFIG --> VISION_PROJ
    FREEZE_CONFIG --> LANGUAGE_MODEL
```

For details, see [Multi-modal Training](#9.2).

---

## 9.3 LoRA Integration

Low-Rank Adaptation (LoRA) enables parameter-efficient fine-tuning by inserting trainable low-rank matrices into model layers. verl-recipe supports multiple LoRA variants, including `vlm_lora` for multi-modal tasks.

### 9.3.1 LoRA Type Comparison

```mermaid
graph TB
    subgraph "Standard LoRA"
        FUSED["lora (Fused QKV)<br/>Megatron-style"]
        FUSED_DESC["Single LoRA for fused linear_qkv<br/>Memory efficient"]
    end
    
    subgraph "Canonical LoRA"
        CANONICAL["canonical_lora<br/>Separate Q/K/V"]
        CANONICAL_DESC["Individual LoRA per Q, K, V<br/>More flexible"]
    end
    
    subgraph "VLM LoRA"
        VLM["vlm_lora<br/>Vision-Language Models"]
        VLM_DESC["Selective component freezing<br/>Vision + Language"]
    end
    
    subgraph "DoRA"
        DORA["dora<br/>Weight Decomposition"]
        DORA_DESC["LoRA + magnitude vector<br/>Better convergence"]
    end
    
    FUSED --> FUSED_DESC
    CANONICAL --> CANONICAL_DESC
    VLM --> VLM_DESC
    DORA --> DORA_DESC
```

### 9.3.2 FSDP LoRA Weight Synchronization

When using FSDP1 with LoRA, verl-recipe provides specialized handling to synchronize LoRA weights between the actor and the rollout replicas. The `prepare_actor_for_weight_sync` method in `TinkerServerActorRolloutRefWorker` ensures that training-only memory is released before waking rollout weights.

For details, see [LoRA Integration](#9.3).

**Sources:** [verl_tinker/src/verl_tinker/backends/colocated.py:70-82](), [verl_tinker/tests/test_colocated_backend.py:102-130]()

---

## 9.4 Debugging and Troubleshooting

Training distributed RL models involves complex interactions between Ray actors, vLLM engines, and FSDP/Megatron backends. verl-recipe provides several tools for diagnostics.

### 9.4.1 Tinker Server Diagnostics

The `TinkerServer` tracks the status of all asynchronous requests and provides health endpoints.

| Endpoint | Purpose |
|----------|---------|
| `/healthz` | Returns current `ServerStatus` (INITIALIZING, INITIALIZED, ERROR, SHUTDOWN_COMPLETE) |
| `/api/v1/get_info` | Returns model names, supported features, and server version |
| `/api/v1/list_sessions` | Lists active training sessions |

### 9.4.2 Concurrency Control

The `FifoReadWriteGate` manages concurrent operations to prevent race conditions on GPU resources. It allows multiple `SAMPLE` operations to run concurrently but treats `EXCLUSIVE` operations (like `forward_backward` or `optim_step`) as barriers.

```mermaid
graph LR
    subgraph "FifoReadWriteGate Logic"
        OP_QUEUE["Request Queue<br/>(FIFO)"]
        SAMPLE_CONC["SAMPLE prefix<br/>(Concurrent)"]
        BARRIER["EXCLUSIVE Op<br/>(Barrier)"]
    end

    OP_QUEUE --> SAMPLE_CONC
    SAMPLE_CONC --> BARRIER
    BARRIER --> OP_QUEUE
```

For details, see [Debugging and Troubleshooting](#9.4).

**Sources:** [verl_tinker/src/verl_tinker/tinker_router.py:88-105](), [verl_tinker/src/verl_tinker/tinker_router.py:107-164](), [verl_tinker/tests/test_tinker_router.py:92-121]()

---

## 9.5 Representation and Exploration Recipes

Research-oriented recipes like `rep_exp` explore advanced RL techniques such as representation-based exploration with elliptical projections. These recipes often modify the advantage estimation or reward normalization logic to encourage the model to visit novel states in the action space.

For details, see [Training Algorithms](#5).

**Sources:** [verl_tinker/src/verl_tinker/backends/_loss.py:100-142]()

---

