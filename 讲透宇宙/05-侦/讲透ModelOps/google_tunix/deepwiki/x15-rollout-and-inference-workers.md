<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Rollout and Inference Workers · fetched 2026-11-28 -->

# Rollout and Inference Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tests/rl/common_test.py](tests/rl/common_test.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/common.py](tunix/rl/common.py)
- [tunix/rl/inference/inference_worker.py](tunix/rl/inference/inference_worker.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/vanilla_rollout.py](tunix/rl/rollout/vanilla_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)

</details>



## Purpose and Scope

This document describes how rollout generation and inference workers integrate with `RLCluster` (`tunix/rl/rl_cluster.py`) for trajectory collection and model evaluation during reinforcement learning training. Rollout workers handle text generation from the current policy, while inference workers compute log probabilities from reference, reward, and critic models via `InferenceWorker` (`tunix/rl/inference/inference_worker.py`).

For information about the broader RL training architecture, see [RLCluster Architecture and Model Management](#4.2.1). For details on the training orchestration that consumes rollout outputs, see [RLLearner Base and Training Orchestration](#4.2.4).

---

## Rollout Worker Architecture

### BaseRollout Interface

The `BaseRollout` abstract class (`tunix/rl/rollout/base_rollout.py`) defines the contract that all rollout implementations must satisfy. It provides a unified interface for text generation regardless of the underlying inference engine.

**Core Interface Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
`generate()` | Generate text completions from prompts | `RolloutOutput` |
`get_per_token_logps()` | Compute log probabilities for given tokens | `jax.Array` |
`update_params()` | Synchronize model parameters from trainer | `None` |
`pad_id()` | Return tokenizer pad token ID | `int` |
`eos_id()` | Return tokenizer end-of-sequence token ID | `int` |
`model()` | Access underlying model instance | `nnx.Module` or `None` |

**RolloutConfig Dataclass:**

The `RolloutConfig` dataclass (`tunix/rl/rollout/base_rollout.py:28`) encapsulates all generation parameters:

```python
@dataclasses.dataclass
class RolloutConfig:
  max_tokens_to_generate: int = 64
  temperature: float = 0.9
  top_p: float | None = 1.0
  top_k: int | None = None
  seed: jax.Array | None = None
  max_prompt_length: int = 64
  kv_cache_size: int = 1024
  data_type: jnp.dtype | None = None
  eos_tokens: list[int] | None = None
  
  # vLLM-specific configurations
  rollout_vllm_server_mode: bool = False
  rollout_vllm_model_version: str = ""
  rollout_vllm_hbm_utilization: float = 0.2
```

**RolloutOutput Dataclass:**

The `RolloutOutput` (`tunix/rl/rollout/base_rollout.py:36-65`) encapsulates generation results:

| Field | Type | Description |
|-------|------|-------------|
| `text` | `list[str]` | Generated text completions |
| `logits` | `list[jax.Array] \| None` | Per-step logits during sampling |
| `tokens` | `list[np.ndarray]` | Token IDs for generated text |
| `left_padded_prompt_tokens` | `np.ndarray` | Left-padded input prompt tokens |
| `logprobs` | `list[np.ndarray] \| None` | Log probabilities from generation |
| `routed_experts` | `list[np.ndarray \| None] \| None` | Per-generation MoE routing decisions |

Sources: `[tunix/rl/rollout/base_rollout.py:1-109]()`

### Rollout Implementation Hierarchy

This diagram bridges natural language descriptions to code entities within the rollout subsystem (`tunix/rl/rollout/` and `tunix/generate/`).

```mermaid
graph TB
    subgraph "Code_Entity_Space_Rollout_Interface"
        BaseRollout["BaseRollout<br/>tunix/rl/rollout/base_rollout.py"]
    end
    
    subgraph "Code_Entity_Space_Implementations"
        VanillaRollout["VanillaRollout<br/>tunix/rl/rollout/vanilla_rollout.py"]
        VllmRollout["VllmRollout<br/>tunix/rl/rollout/vllm_rollout.py"]
        SglangRollout["SglangJaxRollout<br/>tunix/rl/rollout/sglang_jax_rollout.py"]
    end
    
    subgraph "Code_Entity_Space_Sampling_Backends"
        Sampler["sampler.Sampler<br/>tunix/generate/sampler.py"]
        VllmSampler["vllm_sampler.VllmSampler<br/>tunix/generate/vllm_sampler.py"]
        SglangSampler["SglangJAXSampler<br/>tunix/generate/sglang_jax.py"]
    end
    
    BaseRollout --> VanillaRollout
    BaseRollout --> VllmRollout
    BaseRollout --> SglangRollout
    
    VanillaRollout --> Sampler
    VllmRollout --> VllmSampler
    SglangRollout --> SglangSampler
    
    VllmSampler --> VllmEngine["vLLM LLM Engine<br/>vllm.LLM"]

    classDef interface fill:#f9f9f9,stroke:#333,stroke-width:2px;
    classDef impl fill:#e1f5ff,stroke:#333,stroke-width:2px;
    classDef backend fill:#ffe1e1,stroke:#333,stroke-width:2px;
    
    class BaseRollout interface;
    class VanillaRollout,VllmRollout,SglangRollout impl;
    class Sampler,VllmSampler,SglangSampler,VllmEngine backend;
```

Sources: `[tunix/rl/rollout/base_rollout.py:109]()`, `[tunix/rl/rollout/vllm_rollout.py:1-125](), [tunix/rl/rollout/vanilla_rollout.py:28-102]()`

---

## VllmRollout: High-Performance Text Generation

### Architecture and Integration

`VllmRollout` provides a high-throughput rollout implementation using the vLLM inference engine optimized for TPU/GPU. It wraps `VllmSampler` to provide the `BaseRollout` interface.

**Initialization Flow:**

```mermaid
graph LR
    subgraph "RLCluster_Initialization"
        Actor["Actor Model<br/>nnx.Module"]
        Config["RolloutConfig<br/>vLLM settings"]
    end
    
    subgraph "VllmRollout_Creation"
        VllmRollout["VllmRollout.__init__<br/>tunix/rl/rollout/vllm_rollout.py"]
        MappingConfig["MappingConfig.build()<br/>tunix/generate/mappings.py"]
        VllmConfig["VllmConfig<br/>tunix/generate/vllm_sampler.py"]
    end
    
    subgraph "VllmSampler_Setup"
        VllmSampler["VllmSampler.__init__"]
        VllmEngine["vLLM LLM Engine"]
        LoadCheckpoint["load_checkpoint()"]
    end
    
    Actor --> VllmRollout
    Config --> VllmRollout
    VllmRollout --> MappingConfig
    MappingConfig --> VllmConfig
    VllmConfig --> VllmSampler
    VllmSampler --> VllmEngine
    Actor --> LoadCheckpoint
    VllmEngine --> LoadCheckpoint
```

**Key Implementation Details:**

The `VllmRollout` constructor (`[tunix/rl/rollout/vllm_rollout.py:30-67]()`) performs:
1. **Weight Mapping Configuration**: Builds `MappingConfig` (`[tunix/generate/mappings.py]()`) to translate between Tunix and vLLM weight structures.
2. **vLLM Configuration**: Constructs `VllmConfig` (`[tunix/generate/vllm_sampler.py:46-115]()`) with mesh, HBM utilization, and parallelism settings.
3. **Sampler Initialization**: Creates `VllmSampler` (`[tunix/generate/vllm_sampler.py:116-175]()`).
4. **Initial Weight Sync**: Loads model state into the vLLM engine via `load_checkpoint()` (`[tunix/generate/vllm_sampler.py:180-185]()`).

Sources: `[tunix/rl/rollout/vllm_rollout.py:27-68]`, `[tunix/generate/vllm_sampler.py:76-132]()`

### VllmSampler Configuration

The `VllmConfig` dataclass (`[tunix/generate/vllm_sampler.py:46-115]`) controls vLLM behavior parameters such as `hbm_utilization`, `tpu_backend_type`, `tensor_parallel_size`, `data_parallel_size`, and `server_mode`.

- **Batch Mode**: Synchronous generation via `LLM.generate()` (`[tunix/generate/vllm_sampler.py:164]()`).
- **Server Mode**: Asynchronous request handling via `VLLMInProcessDriver` (`[tunix/generate/vllm_sampler.py:33-33]()`).

Sources: `[tunix/generate/vllm_sampler.py:45-127]()`

### Weight Synchronization Mechanism

Weight synchronization between the trainer model and vLLM rollout model occurs via `update_params()` (`[tunix/generate/vllm_sampler.py:145-184]()`), which leverages `utils.transfer_state_with_mappings` along with `reshard.reshard_pytree` (`[tunix/rl/reshard.py]()`) when key mappings are defined.

Sources: `[tunix/generate/vllm_sampler.py:145-184]`, `[tunix/rl/rollout/vllm_rollout.py:134-139]()`

### Generation Workflow

The `generate()` method in `VllmRollout` (`[tunix/rl/rollout/vllm_rollout.py:95-122]()`) delegates to `VllmSampler.__call__()` to execute token generation, detokenize outputs, and return a `RolloutOutput` containing text, tokens, logprobs, and routed experts.

Sources: `[tunix/rl/rollout/vllm_rollout.py:73-98]`, `[tunix/generate/vllm_sampler.py:370-476]()`

---

## Inference Worker

### Purpose and Architecture

The `InferenceWorker` (`[tunix/rl/inference/inference_worker.py:22-100]()`) manages inference for auxiliary models that do not undergo training optimization steps: reference models (for KL divergence calculation), reward models (for completion scoring), and critic models (for value estimation in PPO).

**Core Methods:**
- `get_rewards()` (`[tunix/rl/inference/inference_worker.py:38-50]()`): Computes scores using the reward model via `common.compute_score()`.
- `get_ref_per_token_logps()` (`[tunix/rl/inference/inference_worker.py:52-76]()`): Computes reference policy log probabilities via `common.compute_per_token_logps()`.
- `get_values()` (`[tunix/rl/inference/inference_worker.py:78-95]()`): Computes value estimates using the critic model.

Sources: `[tunix/rl/inference/inference_worker.py:1-100]()`

---

## Integration with RLCluster

### Initialization and Configuration

`RLCluster` (`[tunix/rl/rl_cluster.py:187-254]()`) orchestrates rollout and inference workers across distributed device meshes (`ClusterConfig`).

**Initialization Sequence (`_init_cluster`)**:
1. Initializes rollout workers (`VanillaRollout`, `VllmRollout`, or `SglangJaxRollout`) based on `cluster_config.rollout_engine` (`[tunix/rl/rl_cluster.py:353-466]()`).
2. Instantiates `InferenceWorker` housing critic, reference, and reward models (`[tunix/rl/rl_cluster.py:478-488]()`).

Sources: `[tunix/rl/rl_cluster.py:187-254]`, `[tunix/rl/rl_cluster.py:353-488]()`

### Weight Synchronization Strategy

The `sync_weights()` method (`[tunix/rl/rl_cluster.py:974-994]()`) extracts filtered states (`nnx.LoRAParam` or `nnx.Param`) from `actor_trainer.model` and calls `self.rollout.update_params()`.

Sources: `[tunix/rl/rl_cluster.py:974-994]()`

### CPU Offloading for Memory Management

`RLCluster` supports offloading inactive models between device HBM and host CPU memory (`"pinned_host"`) using `_maybe_load_model_from_cpu()` and `_maybe_offload_model_to_cpu()` (`[tunix/rl/rl_cluster.py:585-597]()`). Parameter placement is managed by `_put_model_on_memory_kind()` (`[tunix/rl/rl_cluster.py:544-552]()`).

Sources: `[tunix/rl/rl_cluster.py:544-552]`, `[tunix/rl/rl_cluster.py:585-597]()`

---

## Usage Patterns

### Text Generation During Training

During RL training, `RLCluster.generate()` (`[tunix/rl/rl_cluster.py:791-878]()`) handles micro-batching across prompts, applies chat templates if enabled, manages mesh context switches, and coordinates device-to-host transfers.

Sources: `[tunix/rl/rl_cluster.py:791-878]()`

### Example: GRPO Training with VllmRollout

The GRPO demo script (`[scripts/grpo_demo_llama3_qwen2.py:717-750]()`) sets up a distributed rollout mesh with `vllm` rollout configuration and passes it into `rl_cluster_lib.ClusterConfig` and `grpo_learner.GRPOLearner`.

Sources: `[scripts/grpo_demo_llama3_qwen2.py:717-750]`, `[scripts/grpo_demo_llama3_qwen2.py:899-1020]()`

---

## Summary

Rollout and inference workers provide core generation and auxiliary evaluation capabilities in Tunix:
- `BaseRollout` provides a uniform abstraction implemented by `VanillaRollout`, `VllmRollout`, and `SglangJaxRollout`.
- `VllmRollout` integrates high-throughput TPU vLLM execution via `VllmSampler`.
- `InferenceWorker` manages evaluation and reference policy log-prob calculations.
- `RLCluster` orchestrates workers with sharding, weight synchronization, and memory offloading.

Sources: `[tunix/rl/rollout/base_rollout.py:1-259]`, `[tunix/rl/rollout/vllm_rollout.py:1-125]`, `[tunix/rl/inference/inference_worker.py:1-101]`, `[tunix/rl/rl_cluster.py:1-1000]()`

---

