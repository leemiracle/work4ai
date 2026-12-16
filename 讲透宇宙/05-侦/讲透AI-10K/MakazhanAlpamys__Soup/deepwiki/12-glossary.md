<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/training.md](docs/training.md)
- [examples/reward_hacking/rewards.py](examples/reward_hacking/rewards.py)
- [pyproject.toml](pyproject.toml)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/cli.py](src/soup_cli/cli.py)
- [src/soup_cli/commands/adapters.py](src/soup_cli/commands/adapters.py)
- [src/soup_cli/commands/bom.py](src/soup_cli/commands/bom.py)
- [src/soup_cli/commands/data.py](src/soup_cli/commands/data.py)
- [src/soup_cli/commands/data_canary.py](src/soup_cli/commands/data_canary.py)
- [src/soup_cli/commands/data_topics.py](src/soup_cli/commands/data_topics.py)
- [src/soup_cli/commands/draft.py](src/soup_cli/commands/draft.py)
- [src/soup_cli/commands/export.py](src/soup_cli/commands/export.py)
- [src/soup_cli/commands/mcp.py](src/soup_cli/commands/mcp.py)
- [src/soup_cli/commands/serve.py](src/soup_cli/commands/serve.py)
- [src/soup_cli/commands/shrink.py](src/soup_cli/commands/shrink.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/data/loader.py](src/soup_cli/data/loader.py)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/eval/judge.py](src/soup_cli/eval/judge.py)
- [src/soup_cli/mcp_server/__init__.py](src/soup_cli/mcp_server/__init__.py)
- [src/soup_cli/mcp_server/registry.py](src/soup_cli/mcp_server/registry.py)
- [src/soup_cli/mcp_server/server.py](src/soup_cli/mcp_server/server.py)
- [src/soup_cli/monitoring/trace_logger.py](src/soup_cli/monitoring/trace_logger.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/registry/store.py](src/soup_cli/registry/store.py)
- [src/soup_cli/trainer/online_dpo.py](src/soup_cli/trainer/online_dpo.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/adapter_arithmetic.py](src/soup_cli/utils/adapter_arithmetic.py)
- [src/soup_cli/utils/adapter_fuse.py](src/soup_cli/utils/adapter_fuse.py)
- [src/soup_cli/utils/adapter_merge.py](src/soup_cli/utils/adapter_merge.py)
- [src/soup_cli/utils/best_of_n.py](src/soup_cli/utils/best_of_n.py)
- [src/soup_cli/utils/bom.py](src/soup_cli/utils/bom.py)
- [src/soup_cli/utils/canary.py](src/soup_cli/utils/canary.py)
- [src/soup_cli/utils/deepspeed.py](src/soup_cli/utils/deepspeed.py)
- [src/soup_cli/utils/draft.py](src/soup_cli/utils/draft.py)
- [src/soup_cli/utils/embed.py](src/soup_cli/utils/embed.py)
- [src/soup_cli/utils/evolve.py](src/soup_cli/utils/evolve.py)
- [src/soup_cli/utils/layer_shard.py](src/soup_cli/utils/layer_shard.py)
- [src/soup_cli/utils/layer_stream.py](src/soup_cli/utils/layer_stream.py)
- [src/soup_cli/utils/layer_stream_runtime.py](src/soup_cli/utils/layer_stream_runtime.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [src/soup_cli/utils/lisa.py](src/soup_cli/utils/lisa.py)
- [src/soup_cli/utils/live_eval.py](src/soup_cli/utils/live_eval.py)
- [src/soup_cli/utils/mod.py](src/soup_cli/utils/mod.py)
- [src/soup_cli/utils/paths.py](src/soup_cli/utils/paths.py)
- [src/soup_cli/utils/peft_wiring.py](src/soup_cli/utils/peft_wiring.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [src/soup_cli/utils/rehearsal.py](src/soup_cli/utils/rehearsal.py)
- [src/soup_cli/utils/reward_hack_control.py](src/soup_cli/utils/reward_hack_control.py)
- [src/soup_cli/utils/reward_hacking.py](src/soup_cli/utils/reward_hacking.py)
- [src/soup_cli/utils/rl_checkpoint.py](src/soup_cli/utils/rl_checkpoint.py)
- [src/soup_cli/utils/semdedup.py](src/soup_cli/utils/semdedup.py)
- [src/soup_cli/utils/shrink.py](src/soup_cli/utils/shrink.py)
- [src/soup_cli/utils/spec_pairing.py](src/soup_cli/utils/spec_pairing.py)
- [src/soup_cli/utils/strict_safetensors.py](src/soup_cli/utils/strict_safetensors.py)
- [src/soup_cli/utils/vllm.py](src/soup_cli/utils/vllm.py)
- [tests/test_code_review_deferred.py](tests/test_code_review_deferred.py)
- [tests/test_deepspeed.py](tests/test_deepspeed.py)
- [tests/test_issue144_gguf_export.py](tests/test_issue144_gguf_export.py)
- [tests/test_issue300_online_dpo_kwargs.py](tests/test_issue300_online_dpo_kwargs.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_issue305_mixed_rank_arithmetic.py](tests/test_issue305_mixed_rank_arithmetic.py)
- [tests/test_issue332_vllm_prompt.py](tests/test_issue332_vllm_prompt.py)
- [tests/test_issue336_deepspeed_lora.py](tests/test_issue336_deepspeed_lora.py)
- [tests/test_multi_gpu.py](tests/test_multi_gpu.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_v0560.py](tests/test_v0560.py)
- [tests/test_v0590.py](tests/test_v0590.py)
- [tests/test_v0600_part_b.py](tests/test_v0600_part_b.py)
- [tests/test_v0600_part_e.py](tests/test_v0600_part_e.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07126.py](tests/test_v07126.py)
- [tests/test_v07128.py](tests/test_v07128.py)
- [tests/test_v07129.py](tests/test_v07129.py)
- [tests/test_v07130.py](tests/test_v07130.py)
- [tests/test_v07131.py](tests/test_v07131.py)
- [tests/test_v07133.py](tests/test_v07133.py)
- [tests/test_v07134.py](tests/test_v07134.py)
- [tests/test_v07135.py](tests/test_v07135.py)
- [tests/test_v07136.py](tests/test_v07136.py)
- [tests/test_v07200.py](tests/test_v07200.py)
- [tests/test_v07202.py](tests/test_v07202.py)
- [tests/test_vllm_serve.py](tests/test_vllm_serve.py)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the Soup codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code entities and implementation strategies.

## Core Concepts & Implementation

### Layer Streaming
A memory-efficiency technique that allows fine-tuning large models (e.g., 8B or 72B) on hardware with limited VRAM (e.g., 4 GB) by keeping the frozen base model in RAM or on disk and streaming individual layers to the GPU only when needed for the forward and backward passes.

*   **Implementation:** Managed via `StreamingSetupMixin` and orchestrated by `LayerBufferPool`.
*   **Data Flow:** Base weights are loaded into a `stream_source` (RAM or NVMe). During the training step, `LayerBufferPool` handles the host-to-device transfer of weights into a pre-allocated VRAM buffer.
*   **Correctness:** Verified through "Bit-Exactness" tests, ensuring logits and gradients match resident (non-streamed) training.

**Natural Language to Code Mapping: Layer Streaming**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Stream from Disk'"]
        B["'Memory Efficiency'"]
        C["'Exact Gradients'"]
    end

    subgraph "Code Entity Space"
        A --> LS["src/soup_cli/utils/layer_stream.py"]
        B --> LSR["src/soup_cli/utils/layer_stream_runtime.py"]
        LS --> LBP["LayerBufferPool"]
        C --> SSM["StreamingSetupMixin"]
        SSM --> SFT["SFTTrainerWrapper"]
    end

    style LS stroke-dasharray: 5 5
    style LSR stroke-dasharray: 5 5
```
**Sources:** [src/soup_cli/trainer/sft.py:165-183](), [src/soup_cli/utils/layer_stream.py:10-20](), [benchmarks/gate-h100-validation.md:37-52]()

### Hardware-Fit Preflight
A predictive gate that estimates peak VRAM usage before training starts. It analyzes model size, batch size, sequence length, and optimizer state to prevent `CUDA Out of Memory` (OOM) errors.

*   **Logic:** Uses `decide_hardware_fit` to compare predicted requirements against `memory_total_bytes` detected on the device.
*   **Bypass:** Can be overridden using the `--allow-oom-attempt` flag.

**Sources:** [src/soup_cli/commands/train.py:90-146](), [src/soup_cli/utils/gpu.py:20-20]()

---

## Domain Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **.can Artifact** | A shareable, packaged format for Soup training runs, including weights and config. | [src/soup_cli/CONTRIBUTING.md:118-118]() |
| **Multipack FFD** | A sampler that uses First-Fit Decreasing bin packing to pack multiple variable-length sequences into a single fixed-length training sample to maximize throughput. | [src/soup_cli/trainer/sft.py:29-33]() |
| **NF4** | NormalFloat 4-bit, a quantization data type used in QLoRA to reduce the VRAM footprint of base model weights. | [src/soup_cli/config/schema.py:57-62]() |
| **ReDoS Guard** | A regex-based validator (`_UNFROZEN_REDOS_RE`) that prevents catastrophic backtracking in user-supplied parameter patterns. | [src/soup_cli/config/schema.py:26-33]() |
| **Ship Verdict** | A gate in the `soup ship` command that evaluates model quality across a suite of benchmarks before allowing deployment. | [src/soup_cli/CONTRIBUTING.md:121-121]() |
| **Spectrum** | A targeted fine-tuning method that only unfreezes specific parameters based on calculated importance or patterns. | [src/soup_cli/config/schema.py:26-27]() |

**Sources:** [src/soup_cli/config/schema.py:26-62](), [src/soup_cli/trainer/sft.py:29-33](), [src/soup_cli/CONTRIBUTING.md:118-121]()

---

## System Architecture

The following diagram illustrates the relationship between CLI commands, the configuration schema, and the underlying training wrappers.

**Natural Language to Code Mapping: System Entry Points**
```mermaid
graph LR
    subgraph "CLI Commands"
        T["'soup train'"]
        D["'soup data'"]
        A["'soup adapters'"]
    end

    subgraph "Core Logic"
        T --> LC["load_config()"]
        LC --> SC["SoupConfig (Pydantic)"]
        SC --> SFTW["SFTTrainerWrapper"]
        SC --> DPOW["DPOTrainerWrapper"]
    end

    subgraph "Data Handling"
        D --> LD["load_dataset()"]
        LD --> DP["data_pipeline.py"]
    end

    subgraph "Utilities"
        A --> AA["adapter_arithmetic.py"]
        SFTW --> LS["layer_stream.py"]
    end
```
**Sources:** [src/soup_cli/cli.py:1-105](), [src/soup_cli/config/schema.py:36-130](), [src/soup_cli/commands/train.py:16-20](), [src/soup_cli/data/loader.py:17-17]()

---

## Abbreviations

*   **BCO:** Binary Classifier Optimization. [pyproject.toml:50-53]()
*   **DPO:** Direct Preference Optimization. [src/soup_cli/CONTRIBUTING.md:110-110]()
*   **GRPO:** Group Relative Policy Optimization. [pyproject.toml:98-100]()
*   **KTO:** Kahneman-Tversky Optimization. [pyproject.toml:50-53]()
*   **LoRA:** Low-Rank Adaptation. [src/soup_cli/config/schema.py:36-55]()
*   **ORPO:** Odds Ratio Preference Optimization. [pyproject.toml:50-53]()
*   **PEFT:** Parameter-Efficient Fine-Tuning. [src/soup_cli/config/schema.py:131-145]()
*   **PRM:** Process Reward Model. [src/soup_cli/CONTRIBUTING.md:110-110]()
*   **SFT:** Supervised Fine-Tuning. [src/soup_cli/trainer/sft.py:1-12]()

**Sources:** [src/soup_cli/config/schema.py:36-145](), [src/soup_cli/trainer/sft.py:1-12](), [pyproject.toml:50-100]()