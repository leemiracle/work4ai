<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/BestPractices/Qwen3_8-Best-Practice.md](docs/source/BestPractices/Qwen3_8-Best-Practice.md)
- [docs/source/BestPractices/deepseek-v4.md](docs/source/BestPractices/deepseek-v4.md)
- [docs/source/Instruction/Frequently-asked-questions.md](docs/source/Instruction/Frequently-asked-questions.md)
- [docs/source/Instruction/GRPO/AdvancedResearch/router_replay.md](docs/source/Instruction/GRPO/AdvancedResearch/router_replay.md)
- [docs/source_en/BestPractices/Qwen3_8-Best-Practice.md](docs/source_en/BestPractices/Qwen3_8-Best-Practice.md)
- [docs/source_en/BestPractices/deepseek-v4.md](docs/source_en/BestPractices/deepseek-v4.md)
- [docs/source_en/Instruction/Frequently-asked-questions.md](docs/source_en/Instruction/Frequently-asked-questions.md)
- [docs/source_en/Instruction/GRPO/AdvancedResearch/router_replay.md](docs/source_en/Instruction/GRPO/AdvancedResearch/router_replay.md)

</details>



This section covers advanced configuration, optimization, extension, and hardware-specific topics that go beyond standard training and inference workflows. As a parent page, it provides a high-level architectural overview of the framework's extension mechanisms, memory management strategies, tuner internals, platform-specific support, and best practices, pointing to dedicated child pages for deep technical details.

## Overview of Advanced Subsystems

The advanced subsystems in `ms-swift` interact through well-defined extension points, plugin loaders, argument classes, and platform patches.

```mermaid
graph TD
    [AdvancedTopics] --> [MemOpt["MemoryOptimizationTechniques (10.1)"]]
    [AdvancedTopics] --> [CustomExt["CustomizationAndExtensionGuide (10.2)"]]
    [AdvancedTopics] --> [TunerInt["TunerFrameworkInternals (10.3)"]]
    [AdvancedTopics] --> [HwSupp["HardwareSpecificSupport (10.4)"]]
    [AdvancedTopics] --> [BestPrac["BestPracticesAndFAQ (10.5)"]]

    subgraph "Core Integration Layers"
    [MemOpt] --> [SwiftMixin["swift/trainers/mixin.py"]]
    [CustomExt] --> [Registries["DATASET_MAPPING / MODEL_MAPPING"]]
    [TunerInt] --> [SwiftModel["swift/tuners/"]]
    [HwSupp] --> [NpuPatch["swift/model/npu_patch/"]]
    end
```
Sources: [swift/trainers/mixin.py:68-152](), [swift/trainers/arguments.py:18-57]()

---

## 10.1. Memory Optimization Techniques

Memory optimization is critical when scaling large language models and multimodal networks to limited hardware. `ms-swift` provides a unified suite of flags and integrated libraries to drastically reduce activation and parameter memory overhead during training and inference.

Techniques covered include gradient checkpointing, `flash_attn`, `liger_kernel`, quantization-aware training (QAT), padding-free training, sequence packing, NEFTune, activation CPU offload, and adapter offloading. These options can be enabled directly via CLI arguments or Python API dataclasses.

For details, see [Memory Optimization Techniques](#10.1).

Sources: [swift/trainers/arguments.py:18-57](), [swift/trainers/mixin.py:68-152]()

---

## 10.2. Customization and Extension Guide

Extending `ms-swift` with custom models, templates, datasets, loss scaling configurations, and custom reward functions is streamlined via registration decorators and plugin hooks. The `--external_plugins` argument dynamically imports custom python modules at startup.

Plugin metadata classes like `ModelMeta`, `TemplateMeta`, and `DatasetMeta` map custom implementations directly into the framework's core registries. Additionally, users can define custom reward functions for reinforcement learning or multi-turn schedulers for complex agent tasks.

For details, see [Customization and Extension Guide](#10.2).

Sources: [swift/trainers/mixin.py:44-55](), [docs/source_en/Instruction/Command-line-parameters.md:19-25]()

---

## 10.3. Tuner Framework Internals

Parameter-Efficient Fine-Tuning (PEFT) in `ms-swift` is managed through the static `Swift` class and the `SwiftModel` wrapper architecture. These modules handle the adapter lifecycle, forward pass hooks, activation mixing, and offloading helpers.

Internally, `SwiftOutput` handles callback integration during adapter updates, while `OffloadHelper` manages memory tiering for large tuners. The framework also supports advanced features like PEFT compatibility layers and `add_weighted_adapter` for combining multiple fine-tuned modules.

For details, see [Tuner Framework Internals](#10.3).

Sources: [swift/trainers/mixin.py:88-124]()

---

## 10.4. Hardware-Specific Support

While `ms-swift` is optimized for NVIDIA CUDA architectures, it provides robust first-class support for alternative hardware accelerators. This includes Huawei Ascend NPUs (via CANN, MindSpeed, vLLM-Ascend, and specialized `npu_patch` modules), AMD ROCm, Moore Threads MUSA, and Metax GPUs.

Specialized modules handle platform-specific quirks, such as FSDP tensor casting constraints and environment bootstrapping for HCCL timeouts on Ascend NPUs. Setup guidelines, hardware limitations, and recommended configuration strategies are documented for each accelerator.

For details, see [Hardware-Specific Support](#10.4).

Sources: [swift/model/npu_patch/env.py:62-70](), [swift/model/npu_patch/fsdp.py:49-55]()

---

## 10.5. Best Practices and FAQ

The best practices and troubleshooting segment synthesizes expert deployment and tuning knowledge from across the codebase. It includes model-specific guides (such as Qwen3, Qwen3-VL, DeepSeek-V4, and Qwen3.5), elastic training configurations, and a comprehensive frequently-asked-questions (FAQ) troubleshooting list addressing common dataset errors, training anomalies, and distributed synchronization issues.

For details, see [Best Practices and FAQ](#10.5).

Sources: [docs/source_en/Instruction/Frequently-asked-questions.md:1-45](), [docs/source_en/BestPractices/deepseek-v4.md:1-20]()

---

