<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 3 Text Generation and Inference · fetched 2026-11-28 -->

# Text Generation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/grpo_demo_llama3_qwen2.py](scripts/grpo_demo_llama3_qwen2.py)
- [tests/generate/beam_search_test.py](tests/generate/beam_search_test.py)
- [tests/generate/sampler_test.py](tests/generate/sampler_test.py)
- [tests/generate/utils_test.py](tests/generate/utils_test.py)
- [tests/generate/vllm_sampler_test.py](tests/generate/vllm_sampler_test.py)
- [tunix/generate/base_sampler.py](tunix/generate/base_sampler.py)
- [tunix/generate/beam_search.py](tunix/generate/beam_search.py)
- [tunix/generate/mappings.py](tunix/generate/mappings.py)
- [tunix/generate/sampler.py](tunix/generate/sampler.py)
- [tunix/generate/utils.py](tunix/generate/utils.py)
- [tunix/generate/vllm_sampler.py](tunix/generate/vllm_sampler.py)
- [tunix/models/gemma/sampler.py](tunix/models/gemma/sampler.py)
- [tunix/models/gemma4/__init__.py](tunix/models/gemma4/__init__.py)
- [tunix/models/gemma4/mapping_vllm_jax.py](tunix/models/gemma4/mapping_vllm_jax.py)
- [tunix/rl/rollout/base_rollout.py](tunix/rl/rollout/base_rollout.py)
- [tunix/rl/rollout/vllm_rollout.py](tunix/rl/rollout/vllm_rollout.py)
- [tunix/tests/test_common.py](tunix/tests/test_common.py)

</details>



## Purpose and Scope

This section documents Tunix's text generation and inference system, which provides two complementary approaches for autoregressive language model generation: a JAX-native sampler with explicit KV cache management and high-performance inference backends like vLLM and SGLang-JAX. The system supports both standalone inference and integration with reinforcement learning training workflows (`RLCluster`) [scripts/grpo_demo_llama3_qwen2.py:52-52]().

As a parent page, this section provides a high-level overview of the generation stack. For detailed technical mechanics, implementation of autoregressive loops, specialized backends, rollout wrappers, and state synchronization, refer to the child sections:
- [JAX-Native Sampler](#3.1)
- [vLLM Integration for High-Performance Rollout](#3.2)
  - [SGLang-JAX Sampler Backend](#3.2.1)
- [Rollout Workers and Backend Abstraction](#3.3)
- [State Transfer and Weight Synchronization](#3.4)

For information on core transformer model architectures, see [Model Architectures](#2). For how generation integrates into reinforcement learning algorithms, see [Reinforcement Learning (RL)](#4.2).

## System Architecture

Tunix unifies different generation backends under the `BaseSampler` [tunix/generate/base_sampler.py:56-56]() and `BaseRollout` [tunix/rl/rollout/base_rollout.py:67-67]() abstractions, bridging user prompts to distributed generation workers and output buffers.

```mermaid
graph TB
    subgraph "Input Layer"
        Prompts["Input Prompts<br/>List[str]"]
        GenConfig["RolloutConfig<br/>tunix.common.configs"]
    end
    
    subgraph "Generation Backends"
        VanillaSampler["Sampler<br/>tunix.generate.sampler.Sampler"]
        VllmSampler["VllmSampler<br/>tunix.generate.vllm_sampler.VllmSampler"]
    end
    
    subgraph "Core Processing - Vanilla Path"
        JAXModel["nnx.Module<br/>Transformer forward pass"]
        KVCache["_init_cache<br/>Incremental cache updates"]
        AutoregressiveLoop["jax.lax.fori_loop<br/>Token-by-token generation"]
    end
    
    subgraph "Core Processing - vLLM Path"
        VLLMEngine["vLLM LLM<br/>TPU-optimized inference"]
        VLLMDriver["VLLMInProcessDriver<br/>tunix.generate.vllm_async_driver"]
    end
    
    subgraph "Shared Components"
        TokenizerAdapter["TokenizerAdapter<br/>tunix.generate.tokenizer_adapter"]
        AttentionMasks["compute_attention_masks<br/>tunix.generate.utils"]
        OutputProcessing["padded_fill_tokens_and_logits<br/>tunix.generate.utils"]
    end
    
    subgraph "Rollout Workers"
        VanillaRollout["VanillaRollout<br/>tunix.rl.rollout.vanilla_rollout"]
        VllmRollout["VllmRollout<br/>tunix.rl.rollout.vllm_rollout"]
        RolloutOutput["RolloutOutput<br/>tunix.rl.rollout.base_rollout"]
    end
    
    Prompts --> VanillaSampler
    Prompts --> VllmSampler
    GenConfig --> VanillaSampler
    GenConfig --> VllmSampler
    
    VanillaSampler --> JAXModel
    JAXModel --> KVCache
    KVCache --> AutoregressiveLoop
    
    VllmSampler --> VLLMEngine
    VLLMEngine --> VLLMDriver
    
    VanillaSampler --> TokenizerAdapter
    VllmSampler --> TokenizerAdapter
    TokenizerAdapter --> AttentionMasks
    AttentionMasks --> OutputProcessing
    
    AutoregressiveLoop --> OutputProcessing
    VLLMDriver --> OutputProcessing
    
    OutputProcessing --> RolloutOutput
    
    VanillaSampler -.-> VanillaRollout
    VllmSampler -.-> VllmRollout
    VanillaRollout --> RolloutOutput
    VllmRollout --> RolloutOutput
```

**Sources:** [tunix/generate/vllm_sampler.py:116-165](), [tunix/generate/sampler.py:202-208](), [tunix/rl/rollout/vllm_rollout.py:27-122](), [tunix/rl/rollout/base_rollout.py:36-65]()

---

## Sub-Topics and Child Pages

### 3.1 JAX-Native Sampler

The JAX-native path implements full autoregressive generation directly using `nnx.Module` definitions. It provides explicit control over KV cache tensors, attention mask construction via `compute_attention_masks` [tunix/generate/utils.py:34-58](), and sampling strategies such as greedy decoding (`sample_best`), nucleus sampling (`sample_top_p`), and beam search (`beam_search.py`).

For details on configuration dataclasses, caching mechanisms, tokenization adapters, and compilation pipelines, see the child page [JAX-Native Sampler](#3.1).

**Sources:** [tunix/generate/sampler.py:109-208](), [tunix/generate/utils.py:34-84]()

---

### 3.2 vLLM Integration for High-Performance Rollout

To maximize generation throughput during reinforcement learning training, Tunix integrates with vLLM via `VllmSampler` [tunix/generate/vllm_sampler.py:116-185]() and `VllmConfig` [tunix/generate/vllm_sampler.py:46-114](). It manages TPU HBM memory utilization, prefix caching, batch/server operational modes, and asynchronous request scheduling.

For details on engine arguments, asynchronous drivers (`VLLMInProcessDriver`), and TPU-optimized batching, see [vLLM Integration for High-Performance Rollout](#3.2).

**Sources:** [tunix/generate/vllm_sampler.py:46-185](), [tests/generate/vllm_sampler_test.py:157-190]()

#### 3.2.1 SGLang-JAX Sampler Backend

In addition to vLLM, Tunix supports alternative high-performance inference backends like SGLang (`sglang_jax`) for rollout acceleration, featuring custom model key mappings and low-overhead tensor manipulation.

For details, see [SGLang-JAX Sampler Backend](#3.2.1) under [vLLM Integration for High-Performance Rollout](#3.2).

**Sources:** [scripts/grpo_demo_llama3_qwen2.py:161-167]()

---

### 3.3 Rollout Workers and Backend Abstraction

Reinforcement learning pipelines abstract generation workers behind the `BaseRollout` interface [tunix/rl/rollout/base_rollout.py:67-109](). Concrete implementations like `VanillaRollout` and `VllmRollout` [tunix/rl/rollout/vllm_rollout.py:27-28]() handle tokenization, generation parameters via `RolloutConfig`, per-token log-probability extraction (`get_per_token_logps`), and parameter updates (`update_params`) from trainer meshes.

For implementation details of rollout workers, evaluation queues, and RL pipeline integration, see [Rollout Workers and Backend Abstraction](#3.3).

**Sources:** [tunix/rl/rollout/base_rollout.py:36-109](), [tunix/rl/rollout/vllm_rollout.py:27-148]()

---

### 3.4 State Transfer and Weight Synchronization

As training loops update actor parameters, inference backends and rollout samplers must periodically synchronize their weights. Tunix provides mapping utilities (`MappingConfig`) and resharding mechanisms to translate between JAX trainer representations and HuggingFace/vLLM/SGLang parameter formats, handling transposition and shard layouts.

For details on parameter transfer utilities, resharding chunk sizes, and buffer management, see [State Transfer and Weight Synchronization](#3.4).

**Sources:** [tunix/generate/mappings.py](), [tunix/generate/vllm_sampler.py:75-77](), [tunix/rl/reshard.py]()

---

