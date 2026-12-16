<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/optimizers.qmd](docs/optimizers.qmd)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/common/datasets.py](src/axolotl/common/datasets.py)
- [src/axolotl/core/builders/base.py](src/axolotl/core/builders/base.py)
- [src/axolotl/core/builders/causal.py](src/axolotl/core/builders/causal.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/core/trainers/mixins/optimizer.py](src/axolotl/core/trainers/mixins/optimizer.py)
- [src/axolotl/core/trainers/utils.py](src/axolotl/core/trainers/utils.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/prompt_strategies/pretrain.py](src/axolotl/prompt_strategies/pretrain.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/callbacks/tokens_per_second.py](src/axolotl/utils/callbacks/tokens_per_second.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/data/rl.py](src/axolotl/utils/data/rl.py)
- [src/axolotl/utils/data/sft.py](src/axolotl/utils/data/sft.py)
- [src/axolotl/utils/data/shared.py](src/axolotl/utils/data/shared.py)
- [src/axolotl/utils/data/utils.py](src/axolotl/utils/data/utils.py)
- [src/axolotl/utils/distributed.py](src/axolotl/utils/distributed.py)
- [src/axolotl/utils/optimizers/loraplus.py](src/axolotl/utils/optimizers/loraplus.py)
- [src/axolotl/utils/samplers/__init__.py](src/axolotl/utils/samplers/__init__.py)
- [src/axolotl/utils/samplers/utils.py](src/axolotl/utils/samplers/utils.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/enums.py](src/axolotl/utils/schemas/enums.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/core/test_builders.py](tests/core/test_builders.py)
- [tests/e2e/test_optimizers.py](tests/e2e/test_optimizers.py)
- [tests/fixtures/alpaca/alpaca.json](tests/fixtures/alpaca/alpaca.json)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_datasets.py](tests/test_datasets.py)
- [tests/test_exact_deduplication.py](tests/test_exact_deduplication.py)
- [tests/test_packed_dataset.py](tests/test_packed_dataset.py)
- [tests/utils/callbacks/test_tokens_per_second.py](tests/utils/callbacks/test_tokens_per_second.py)
- [tests/utils/data/test_rl.py](tests/utils/data/test_rl.py)
- [tests/utils/data/test_utils.py](tests/utils/data/test_utils.py)

</details>



This glossary provides definitions for codebase-specific terms, optimization techniques, domain concepts, and architectural components used throughout Axolotl. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the framework.

## Training Methods & RLHF

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning. The standard process of training a model on prompt-response pairs. | [src/axolotl/utils/schemas/datasets.py:26-26]() |
| **DPO** | Direct Preference Optimization. A method to align LLMs with human preferences without a separate reward model. | [src/axolotl/utils/schemas/enums.py:43-43]() |
| **GRPO** | Group Relative Policy Optimization. A reinforcement learning algorithm that uses group-based relative rewards, often used for reasoning models like DeepSeek-R1. Supported via `Async GRPO` for up to 58% faster steps. | [src/axolotl/utils/schemas/enums.py:43-43](), [README.md:58-58]() |
| **ORPO** | Odds Ratio Preference Optimization. Combines SFT and preference alignment into a single objective. | [src/axolotl/utils/schemas/enums.py:43-43]() |
| **EBFT** | Energy-Based Fine-Tuning. A method that uses feature extraction at fractional layer depths to calculate alignment and diversity rewards. Supports `structured` (QA with vLLM) and `strided` (unstructured text) modes. | [src/axolotl/utils/schemas/config.py:83-142]() |
| **ReLoRA** | A technique for high-rank training using low-rank adapters by periodically merging and resetting the optimizer state. | [src/axolotl/utils/schemas/peft.py:66-66]() |
| **EAFT** | Entropy-Aware Focal Training. Weights loss by the entropy of the top-k logit distribution. | [README.md:50-52]() |

**Sources:** [src/axolotl/utils/schemas/config.py:83-142](), [src/axolotl/utils/schemas/enums.py:43-43](), [src/axolotl/utils/schemas/peft.py:66-66](), [README.md:50-58]()

## Optimization Techniques

### Sample Packing (Multipacking)
A technique to improve training throughput by concatenating multiple short sequences into a single window of `max_seq_length`. This minimizes padding tokens. Axolotl uses a `MultipackBatchSampler` to calculate efficient bin packing.

*   **Implementation**: The `MultipackBatchSampler` manages the indices of the dataset to create batches where the sum of sequence lengths is maximized relative to the `batch_max_len` [src/axolotl/core/trainers/base.py:192-201]().
*   **Decontamination**: When packing, Axolotl uses specialized attention masking (e.g., via Flash Attention) to ensure that tokens in one sequence do not attend to tokens in another sequence within the same pack.
*   **Multipack Patching**: Axolotl applies monkey patches to model classes (e.g., Llama, Mistral, Qwen) to handle the `position_ids` and attention masks correctly for packed sequences via `patch_for_multipack` [src/axolotl/loaders/patch_manager.py:33-36]().

### Cut Cross Entropy (CCE)
An optimization that reduces VRAM usage by computing the cross-entropy loss in chunks, avoiding the materialization of the full logits tensor for the entire vocabulary at once.

*   **Plugin**: `CutCrossEntropyPlugin` [README.md:38-40]().
*   **Requirement**: Requires the `ml-cross-entropy` library, typically installed via the `cut-cross-entropy[transformers]` extra.

### Liger Kernels
Fused Triton kernels designed for LLM training (e.g., fused linear cross-entropy, RMSNorm) that reduce memory overhead and increase speed. Axolotl supports these via the `LigerPlugin`.

### Selective Activation Checkpointing (SAC)
Allows configuration rules to save specific projections or large matrix multiplications during activation checkpointing, balancing the memory/recomputation tradeoff with optional CPU offload [README.md:43-43]().

**Sources:** [src/axolotl/core/trainers/base.py:192-201](), [src/axolotl/loaders/patch_manager.py:33-36](), [README.md:38-43]()

## Axolotl Internals

### Configuration & Loading
The system uses Pydantic for strict validation of YAML inputs.

*   **AxolotlInputConfig**: The primary schema that inherits from multiple sub-configs (Lora, Hyperparameters, etc.) [src/axolotl/utils/schemas/config.py:196-217]().
*   **ModelLoader**: Responsible for instantiating the model, applying initial patches, and loading adapters [src/axolotl/train.py:83-84]().
*   **PatchManager**: A central utility to apply monkey patches (e.g., for attention mechanisms or multipack support) before and after the model is loaded [src/axolotl/loaders/patch_manager.py:46-64]().
*   **normalize_config**: Function that resolves hardware-specific settings like `torch_dtype` and calculates effective `batch_size` based on world size [src/axolotl/utils/config/__init__.py:128-160]().

### Prompt Processing
Axolotl abstracts prompt construction into "Strategies" and "Prompters".

*   **ChatTemplatePrompter**: Handles formatting using HuggingFace Jinja2 templates, supporting tools, system messages, and reasoning content.
*   **IGNORE_TOKEN_ID**: A constant (usually `-100`) used in labels to tell the loss function to ignore specific tokens, typically used for masking out user prompts.

### Data Flow: Config to Trainer
The following diagram maps the transition from natural language configuration to code entities.

**Configuration to Model Loading Flow**
```mermaid
graph TD
    YAML["YAML Config File"] -->|"load_cfg()"| DictDefault["DictDefault (axolotl.utils.dict)"]
    DictDefault -->|"AxolotlInputConfig"| Pydantic["Pydantic Validation (axolotl.utils.schemas.config)"]
    Pydantic -->|"normalize_config()"| ResolvedCfg["Resolved Config (axolotl.utils.config)"]
    ResolvedCfg -->|"ModelLoader.load()"| HFModel["PreTrainedModel (Transformers)"]
    HFModel -->|"PatchManager.apply_pre_model_load_patches()"| PatchedModel["Patched Model (axolotl.loaders.patch_manager)"]
    PatchedModel -->|"setup_trainer()"| AxolotlTrainer["AxolotlTrainer (axolotl.core.trainers.base)"]
```
**Sources:** [src/axolotl/utils/schemas/config.py:196-217](), [src/axolotl/train.py:54-124](), [src/axolotl/loaders/patch_manager.py:46-64](), [src/axolotl/core/trainers/base.py:101-112](), [src/axolotl/utils/config/__init__.py:128-160]()

## Distributed Strategies

| Strategy | Description | Implementation |
| :--- | :--- | :--- |
| **FSDP** | Fully Sharded Data Parallel. Shards model parameters, gradients, and optimizer states across GPUs. Supports FSDP2 and QLoRA loading [README.md:37-37](). | [src/axolotl/utils/schemas/fsdp.py:48-48]() |
| **DeepSpeed** | Suite of optimizations (ZeRO-1/2/3) for distributed training, including Ulysses context parallel support [README.md:34-34](). | [src/axolotl/train.py:25-25]() |
| **Context Parallelism** | Parallelizes training across the sequence dimension (Ringmaster, Ulysses, and combined USP), enabling very long context lengths [README.md:41-41](). | [src/axolotl/train.py:36-36]() |
| **Expert Parallelism (EP)** | Torch all-to-all and DeepEP integrations for distributed MoE training over NVLink or PCIe [README.md:42-50](). | [README.md:42-50]() |
| **ND Parallelism** | Composition of TP (Tensor Parallel), CP (Context Parallel), EP (Expert Parallel), and DP (Data Parallel) [README.md:42-42](). | [README.md:42-42]() |

**Sources:** [src/axolotl/utils/schemas/fsdp.py:48-48](), [src/axolotl/train.py:25-36](), [README.md:34-50]()

## Domain Specific Jargon

*   **PoSE (Positional Skip-wise Training)**: A technique to extend context length by randomly skipping positions in the context during training [src/axolotl/utils/trainer.py:134-154]().
*   **Weighted Cross Entropy**: A custom loss implementation `weighted_cross_entropy` that applies weights to the cross-entropy loss based on a generated mask [src/axolotl/utils/trainer.py:33-47]().
*   **SonicMoE**: Fused LoRA support for Mixture of Experts models using custom Triton kernels [README.md:59-59]().
*   **ScatterMoE**: Custom Triton kernels for LoRA fine-tuning directly on MoE expert weights, including NVFP4 support [README.md:48-48]().
*   **TiledMLP**: Support for single-GPU to multi-GPU training with DDP/DeepSpeed/FSDP to support Arctic Long Sequence Training [src/axolotl/loaders/patch_manager.py:157-157]().
*   **Muon**: A high-performance optimizer; Axolotl supports a distributed version for FSDP2 pretraining [README.md:50-55]().

### Prompt Tokenization Logic
This diagram illustrates how a raw prompt is transformed into model-ready tensors.

**Tokenization and Masking Pipeline**
```mermaid
graph LR
    RawData["Dataset Row"] --> Prompter["ChatTemplatePrompter.build_prompt()"]
    Prompter --> FormattedStr["Formatted String (Jinja2)"]
    FormattedStr --> Tokenizer["Tokenizer.apply_chat_template()"]
    Tokenizer --> InputIDs["input_ids"]
    Tokenizer --> Labels["labels (IGNORE_TOKEN_ID masking)"]
    InputIDs --> Sampler["MultipackBatchSampler (axolotl.utils.samplers)"]
    Labels --> Sampler
    Sampler --> Batch["AxolotlTrainer Batch"]
```
**Sources:** [src/axolotl/core/trainers/base.py:192-201](), [src/axolotl/utils/trainer.py:33-47]()