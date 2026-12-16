<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [docs/source/BestPractices/Decision.md](docs/source/BestPractices/Decision.md)
- [docs/source/GetStarted/SWIFT-installation.md](docs/source/GetStarted/SWIFT-installation.md)
- [docs/source/Instruction/Supported-models-and-datasets.md](docs/source/Instruction/Supported-models-and-datasets.md)
- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/Quick-start.md](docs/source/Megatron-SWIFT/Quick-start.md)
- [docs/source_en/BestPractices/Decision.md](docs/source_en/BestPractices/Decision.md)
- [docs/source_en/GetStarted/SWIFT-installation.md](docs/source_en/GetStarted/SWIFT-installation.md)
- [docs/source_en/Instruction/Supported-models-and-datasets.md](docs/source_en/Instruction/Supported-models-and-datasets.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/Quick-start.md](docs/source_en/Megatron-SWIFT/Quick-start.md)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/install_all.sh](requirements/install_all.sh)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/dataset/preprocessor/__init__.py](swift/dataset/preprocessor/__init__.py)
- [swift/dataset/preprocessor/decision.py](swift/dataset/preprocessor/decision.py)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/model/constant.py](swift/model/constant.py)
- [swift/model/decision_head.py](swift/model/decision_head.py)
- [swift/model/model_arch.py](swift/model/model_arch.py)
- [swift/model/models/decision.py](swift/model/models/decision.py)
- [swift/template/constant.py](swift/template/constant.py)
- [swift/template/templates/decision.py](swift/template/templates/decision.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)
- [tests/test_align/test_template/test_llm.py](tests/test_align/test_template/test_llm.py)
- [tests/test_align/test_template/test_video.py](tests/test_align/test_template/test_video.py)
- [tests/test_align/test_template/test_vision.py](tests/test_align/test_template/test_vision.py)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the **ms-swift** framework. It serves as a technical bridge for onboarding developers, mapping high-level machine learning terminology to their concrete implementations across the `swift` directory structure.

---

## Core Framework Concepts

### SWIFT (Scalable lightWeight Infrastructure for Fine-Tuning)
The core codebase repository and framework name, representing a scalable, lightweight infrastructure designed for pre-training, supervised fine-tuning (SFT), reinforcement learning from human feedback (RLHF), evaluation, quantization, and deployment of large language and multimodal models [README.md:1-54]().
*   **Code Pointer**: Root package initialization in `swift/__init__.py` [swift/megatron/init.py:1-1]()

### Model Type (`model_type`)
A unique string identifier within ms-swift that groups models sharing identical architecture families, weight-loading logic, and tokenizer/template requirements [docs/source_en/Instruction/Supported-models-and-datasets.md:6-10](). This is distinct from the raw HuggingFace `config.json` string.
*   **Code Pointer**: Registered via decorators pointing to `ModelMeta` in `swift/model/model_arch.py` [swift/model/model_arch.py:1-1]()

### Template Engine
The subsystem responsible for formatting raw conversation histories (roles like `system`, `user`, `assistant`) into model-specific token streams (`input_ids` and `labels`), handling masking, truncation, and tool-call markup [docs/source_en/Instruction/Supported-models-and-datasets.md:8-10]().
*   **Code Pointer**: Base class defined in `swift/template/base.py` [swift/megatron/trainers/base.py:39-40]()

Sources: [README.md:1-54](), [docs/source_en/Instruction/Supported-models-and-datasets.md:6-10](), [swift/megatron/trainers/base.py:39-40]()

---

## Training and Optimization Terms

### Padding-Free Training
An optimization technique that removes redundant padding tokens within a batch by concatenating variable-length sequences into a single 1D tensor, utilizing flash-attention metadata to delineate sequence boundaries [README.md:65-66]().
*   **Code Pointer**: Controlled via `--padding_free` in `swift/megatron/arguments/megatron_args.py` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:78-80]()

### Packing
The practice of concatenating multiple distinct short training samples into a single sequence up to the maximum model length (`max_length`) to eliminate padding waste and optimize GPU throughput [README.md:67-68]().
*   **Code Pointer**: Handled during dataset preprocessing and collation in `swift/dataset/packing.py`

### Loss Scale (`loss_scale`)
A token-level or region-specific weighting mechanism applied to compute loss selectively (e.g., masking out prompt tokens so gradients are only calculated on assistant completion responses).
*   **Code Pointer**: Defined in template constants and configuration maps in `swift/template/constant.py` [swift/template/constant.py:1-1]()

### EntroPack
A flexible-rate quantization and compression format integrated into ms-swift to fine-tune and run inference on models with fine-grained bit-width allocations tailored to memory budgets [README_CN.md:77-77]().
*   **Code Pointer**: Configured via quantization scripts in `examples/train/qlora/entropack.sh` [README_CN.md:77-77]()

Sources: [README.md:65-68](), [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:78-80](), [README_CN.md:77-77]()

---

## RLHF and Alignment Concepts

### GRPO (Group Relative Policy Optimization)
An efficient reinforcement learning alignment algorithm that evaluates a group of generations sampled from the policy for a single prompt, normalizing their rewards relative to the group mean to derive policy gradients without a separate critic model [README.md:71-72]().
*   **Code Pointer**: Arguments and parameters defined in `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:73-79]()

### DAPO (Dynamic Advantage Policy Optimization)
An advanced variant of GRPO incorporating dynamic sampling, overlong filtering, and adaptive reward scaling to stabilize long-context reasoning training [swift/megatron/arguments/megatron_args.py:143-146]().
*   **Code Pointer**: `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:143-146]()

### GKD (Generalized Knowledge Distillation)
An offline/online alignment strategy combining Jensen-Shannon Divergence (JSD) loss between student and teacher model output distributions alongside standard cross-entropy or SFT objectives [swift/megatron/arguments/megatron_args.py:43-63]().
*   **Code Pointer**: `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:43-63]()

### OPSD / OPD-RL
On-Policy Distillation as RL, where a teacher model generates KL-divergence penalties injected directly into the advantage calculations of a GRPO rollout loop [swift/megatron/arguments/megatron_args.py:64-67]().
*   **Code Pointer**: `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:64-67]()

### ORM (Outcome Reward Model)
A reward plugin or scoring component that evaluates final generated answers or intermediate reasoning paths against ground-truth conditions [README.md:71-72]().
*   **Code Pointer**: Reward plugin infrastructure implemented under `swift/rewards/orm.py` [swift/megatron/arguments/megatron_args.py:130-130]()

Sources: [README.md:71-72](), [swift/megatron/arguments/megatron_args.py:43-146]()

---

## Megatron-SWIFT & Distributed Execution

### Mcore-Bridge
A bridging framework that allows users to leverage NVIDIA Megatron-Core training architectures while interacting with configuration patterns and interfaces mirroring HuggingFace [README_CN.md:94-94]().
*   **Code Pointer**: `mcore_bridge` package integration in `swift/megatron/arguments/megatron_args.py` [swift/megatron/arguments/megatron_args.py:7-7]()

### GPTBridge
The weight conversion and alignment mechanism that maps standard HuggingFace state dictionaries directly to Megatron-Core (mcore) tensor structures and vice-versa [swift/megatron/trainers/base.py:30-31]().
*   **Code Pointer**: `swift/megatron/model/gpt_bridge.py` [swift/megatron/arguments/megatron_args.py:7-7]()

### Parallelism Axes (TP / PP / CP / EP / VPP)
The multi-dimensional distributed training strategies supported in Megatron-SWIFT [README.md:70-70]():
*   **TP (Tensor Parallelism)**: Splits individual linear layers across GPUs [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9]().
*   **PP (Pipeline Parallelism)**: Splits sequential model layers across distinct GPU stages [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9]().
*   **CP (Context Parallelism)**: Splits long sequence length dimensions for attention computation [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9]().
*   **EP (Expert Parallelism)**: Distributes Mixture-of-Experts (MoE) router layers across ranks.
*   **VPP (Virtual Pipeline Parallelism)**: Interleaves multiple smaller virtual pipeline chunks per GPU to reduce pipeline bubbles.

### EvalScope
The evaluation backend integrated into ms-swift supporting standardized evaluation across over 100 benchmarks for text and multimodal models [README.md:75-76]().
*   **Code Pointer**: CLI evaluation module dispatcher in `swift/cli/eval.py`

Sources: [README_CN.md:94-94](), [swift/megatron/trainers/base.py:30-31](), [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9-9](), [README.md:70-76]()

---

## Multimodal and Architecture Concepts

### Vision Tower
The sub-network (e.g., CLIP, ViT) responsible for processing raw visual inputs (images or video frames) into continuous embedding representations [README.md:67-68]().
*   **Code Pointer**: Model processing utilities in `swift/model/`

### Aligner
The projection layer or MLP connector that maps Vision Tower output features into the input token embedding space of the primary Large Language Model [README.md:67-68]().
*   **Code Pointer**: Multimodal components registered in `swift/model/model_arch.py` [swift/model/model_arch.py:1-1]()

### Template Backend
The architectural parser mapping dataset conversation roles and multi-turn layouts into structured model prompts across vendors (e.g., Qwen, InternVL, DeepSeek) [README.md:68-68]().
*   **Code Pointer**: Registered via `register_template` in `swift/template/base.py` [swift/megatron/trainers/base.py:39-40]()

### ScoringHead (`ScoringHead`)
A specialized linear head and preprocessor designed for sequence classification and typed-decision scoring tasks (System-1 calibration scoring) [README_CN.md:80-80]().
*   **Code Pointer**: `swift/model/decision_head.py` [swift/model/decision_head.py:1-1]()

Sources: [README.md:67-68](), [swift/model/model_arch.py:1-1](), [swift/megatron/trainers/base.py:39-40](), [README_CN.md:80-80](), [swift/model/decision_head.py:1-1]()

---

## System Architecture Diagrams

### Natural Language Space to Code Entity Space: System Component Mapping
This diagram maps abstract domain concepts and user-facing CLI inputs to their concrete Python execution entities within the codebase.

```mermaid
graph TD
    NL_Model[""Model Type (model_type)""] --> Code_Model[""swift/model/model_arch.py: ModelMeta""]
    NL_Template[""Template Engine""] --> Code_Template[""swift/template/base.py: Template""]
    NL_Bridge[""mcore-bridge""] --> Code_Bridge[""swift/megatron/model/gpt_bridge.py: GPTBridge""]
    NL_Scoring[""ScoringHead""] --> Code_Scoring[""swift/model/decision_head.py: ScoringHead""]
    
    Code_Model --> Engine[""swift/model/utils.py: get_model_processor""]
    Code_Template --> Engine
    Code_Bridge --> MegatronTrainer[""swift/megatron/trainers/base.py: BaseMegatronTrainer""]
```
Sources: [swift/model/model_arch.py:1-1](), [swift/template/base.py:1-1](), [swift/megatron/model/gpt_bridge.py:1-1](), [swift/model/decision_head.py:1-1](), [swift/megatron/trainers/base.py:30-50]()

### Execution Flow: Distributed RLHF & GRPO Training
This diagram traces how high-level RLHF arguments flow into Megatron and standard trainer instances.

```mermaid
graph LR
    Args[""swift/megatron/arguments/megatron_args.py: RLHFMegatronArgumentsMixin""] --> Init[""swift/megatron/init.py: initialize_megatron""]
    Init --> ModelBuild[""swift/megatron/model/get_mcore_model""]
    ModelBuild --> Trainer[""swift/megatron/trainers/base.py: BaseMegatronTrainer""]
    Trainer --> Rollout[""vLLM Engine / SwiftRolloutDeploy""]
    Rollout --> Rewards[""swift/rewards/orm.py: compute_rewards""]
    Rewards --> Loss[""Group Relative Policy Optimization Loss""]
```
Sources: [swift/megatron/arguments/megatron_args.py:23-28](), [swift/megatron/init.py:1-17](), [swift/megatron/trainers/base.py:50-68](), [swift/rewards/orm.py:1-1]()

---

## Summary Table of Key Classes and Terms

| Term / Jargon | Code Symbol / Entity | Primary Role |
| :--- | :--- | :--- |
| **Model Type** | `swift/model/model_arch.py: ModelMeta` | Associates architecture identifiers with model loaders [swift/model/model_arch.py:1-1]() |
| **Template** | `swift/template/base.py: Template` | Converts conversations to token IDs and masks [swift/megatron/trainers/base.py:39-40]() |
| **GPTBridge** | `swift/megatron/model/gpt_bridge.py: GPTBridge` | Maps HuggingFace weights to Megatron-Core layouts [swift/megatron/arguments/megatron_args.py:7-7]() |
| **ScoringHead** | `swift/model/decision_head.py: ScoringHead` | Typed-decision scoring and calibration [swift/model/decision_head.py:1-1]() |
| **BaseMegatronTrainer** | `swift/megatron/trainers/base.py: BaseMegatronTrainer` | Core distributed training loop for Megatron-SWIFT [swift/megatron/trainers/base.py:50-55]() |
| **RLHF Mixin** | `swift/megatron/trainers/rlhf_mixin.py` | Shared utilities for alignment algorithms (GRPO, DPO, etc.) [swift/megatron/arguments/megatron_args.py:23-28]() |

Sources: [swift/model/model_arch.py:1-1](), [swift/megatron/trainers/base.py:39-55](), [swift/megatron/arguments/megatron_args.py:7-28](), [swift/model/decision_head.py:1-1]()