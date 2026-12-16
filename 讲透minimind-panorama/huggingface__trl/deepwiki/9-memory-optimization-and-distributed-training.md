<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 9 Memory Optimization and Distributed Training · fetched 2026-11-26 -->

# Memory Optimization and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.md](docs/source/customization.md)
- [docs/source/deepspeed_integration.md](docs/source/deepspeed_integration.md)
- [docs/source/distributing_training.md](docs/source/distributing_training.md)
- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kernels_hub.md](docs/source/kernels_hub.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [examples/accelerate_configs/alst_ulysses_4gpu.yaml](examples/accelerate_configs/alst_ulysses_4gpu.yaml)
- [examples/accelerate_configs/context_parallel_2gpu.yaml](examples/accelerate_configs/context_parallel_2gpu.yaml)

</details>



This page serves as a high-level overview of memory optimization techniques and distributed training infrastructure across TRL. When scaling post-training workflows to large foundation models or long context lengths, balancing VRAM consumption and training throughput is critical. 

**Scope**: This page provides high-level summaries. For comprehensive implementation details, parameter guides, and advanced configurations, refer to the child pages:
- [PEFT and Quantization](#9.1) — Document PEFT integration (`LoraConfig`, DoRA, RSLoRA, QLoRA), quantization (`BitsAndBytesConfig`), adapter management, `use_adapter` context manager, and Unsloth integration.
- [Distributed Training Strategies](#9.2) — Explain DeepSpeed ZeRO integration, FSDP v1/v2, context parallelism, `accelerate` configs, `prepare_deepspeed` / `prepare_fsdp`, and distributed test coverage.
- [Memory Optimization Techniques](#9.3) — Cover gradient checkpointing, activation offloading, padding-free mode, dataset packing (`packing=True`, `packing_strategy="bfd"`), fused LM head, and vLLM sleep mode.
- [Custom Triton Kernels](#9.4) — Document `trl/kernels/` (`chunked_logprob`, `chunked_divergence`, `logprob_entropy` Triton kernels), dispatcher logic, and Kernels-Hub integration.

---

## 9.1 PEFT and Quantization

Parameter-Efficient Fine-Tuning (PEFT) and quantization significantly reduce memory requirements by training only a small subset of adapter parameters or lowering weight precision [docs/source/reducing_memory_usage.md:101-126](). TRL natively supports injecting adapters via `peft_config` across all trainers [docs/source/reducing_memory_usage.md:111-123](). 

Quantization configurations (such as 4-bit or 8-bit loading via `BitsAndBytesConfig`) can be passed directly during model initialization or when instantiating reference models [docs/source/customization.md:43-56](). For full details on adapter management, context managers, and hardware optimizations, see [PEFT and Quantization](#9.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["PEFT & Quantization Concepts"]
        NL_LoRA["Parameter Efficient Fine-Tuning"]
        NL_Quant["4-bit / 8-bit Quantization"]
        NL_Adapter["Adapter Management"]
    end

    subgraph CodeEntitySpace ["TRL Code Entities"]
        LC["peft.LoraConfig<br/>(docs/source/reducing_memory_usage.md)"]
        BBC["transformers.BitsAndBytesConfig<br/>(docs/source/customization.md)"]
        Trainer["trl.SFTTrainer / trl.DPOTrainer<br/>(peft_config parameter)"]
    end

    NL_LoRA --> LC
    NL_Quant --> BBC
    LC --> Trainer
    BBC --> Trainer
```
Sources: [docs/source/reducing_memory_usage.md:101-126](), [docs/source/customization.md:43-56]()

---

## 9.2 Distributed Training Strategies

To scale training beyond a single GPU, TRL relies on 🤗 Accelerate to coordinate distributed data parallelism (DDP), DeepSpeed ZeRO stages, and Fully Sharded Data Parallel (FSDP v1/v2) [docs/source/distributing_training.md:1-39](). Trainers utilize internal utility functions like `prepare_deepspeed` and `prepare_fsdp` to wrap models and optimizers according to the active `accelerate` configuration [examples/accelerate_configs/alst_ulysses_4gpu.yaml:1-45]().

Context parallelism and sequence parallelism (such as Ring Attention and ALST/Ulysses) are supported via `ParallelismConfig` for ultra-long context training [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30](). For setup guides and configuration files, see [Distributed Training Strategies](#9.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Distributed Infrastructure"]
        NL_DS["DeepSpeed ZeRO Optimization"]
        NL_FSDP["Fully Sharded Data Parallel"]
        NL_CP["Context / Sequence Parallelism"]
    end

    subgraph CodeEntitySpace ["Distributed Code Entities"]
        DSC["deepspeed_config.yaml<br/>(examples/accelerate_configs/alst_ulysses_4gpu.yaml)"]
        FSDPC["fsdp_config.yaml<br/>(examples/accelerate_configs/context_parallel_2gpu.yaml)"]
        PConf["ParallelismConfig<br/>(sp_size, cp_size)"]
    end

    NL_DS --> DSC
    NL_FSDP --> FSDPC
    NL_CP --> PConf
```
Sources: [docs/source/distributing_training.md:1-117](), [examples/accelerate_configs/alst_ulysses_4gpu.yaml:1-45](), [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30]()

---

## 9.3 Memory Optimization Techniques

Memory efficiency can be improved via data-level and model-level mechanisms. Truncation and dataset packing (using Best-Fit Decreasing bin packing via `packing=True` and `packing_strategy="bfd"`) minimize padding overhead in `SFTTrainer` [docs/source/reducing_memory_usage.md:11-100](). 

Padding-free batching flattens variable-length sequences, while gradient checkpointing and activation offloading reduce peak VRAM during backward passes [docs/source/reducing_memory_usage.md:1-10](), [docs/source/reducing_memory_usage.md:127-134](). For online methods using vLLM, sleep mode offloads weights during the training step [docs/source/speeding_up_training.md:1-16](). For details, see [Memory Optimization Techniques](#9.3).

Sources: [docs/source/reducing_memory_usage.md:1-134](), [docs/source/speeding_up_training.md:1-16]()

---

## 9.4 Custom Triton Kernels

TRL integrates optimized Triton kernels under `trl/kernels/` to compute specialized operations like `chunked_logprob`, `chunked_divergence`, and `logprob_entropy` efficiently without materializing large intermediate tensors [docs/source/kernels_hub.md:1-45](). 

Additionally, TRL supports pulling pre-compiled attention backends and kernels directly from the Hugging Face Kernels Hub using string specifiers (e.g., `attn_implementation="kernels-community/flash-attn2"`) [docs/source/kernels_hub.md:18-45](). For kernel implementation specifics and dispatch logic, see [Custom Triton Kernels](#9.4).

Sources: [docs/source/kernels_hub.md:1-68]()

---

