<!-- source: DeepWiki mcp.deepwiki.com · repo exo-explore/exo · extra page Model Family Registry · fetched 2026-11-19 -->

# Model Family Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.typings/mlx_lm/kernels/__init__.pyi](.typings/mlx_lm/kernels/__init__.pyi)
- [.typings/mlx_lm/models/activations.pyi](.typings/mlx_lm/models/activations.pyi)
- [.typings/mlx_lm/models/base.pyi](.typings/mlx_lm/models/base.pyi)
- [.typings/mlx_lm/models/laguna.pyi](.typings/mlx_lm/models/laguna.pyi)
- [.typings/mlx_lm/models/muse_spark.pyi](.typings/mlx_lm/models/muse_spark.pyi)
- [resources/inference_model_cards/hy_v3/XavierLocalAI--Hy3-4bit.toml](resources/inference_model_cards/hy_v3/XavierLocalAI--Hy3-4bit.toml)
- [resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ4e.toml](resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ4e.toml)
- [resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ6e.toml](resources/inference_model_cards/laguna/mlx-community--Laguna-S-2.1-oQ6e.toml)
- [resources/inference_model_cards/laguna/poolside--Laguna-S-2.1.toml](resources/inference_model_cards/laguna/poolside--Laguna-S-2.1.toml)
- [resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1-NVFP4-mlx.toml](resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1-NVFP4-mlx.toml)
- [resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1.toml](resources/inference_model_cards/laguna/poolside--Laguna-XS-2.1.toml)
- [resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-3bit.toml](resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-3bit.toml)
- [resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-4bit.toml](resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-4bit.toml)
- [resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-Flash-Next-4bit.toml](resources/inference_model_cards/qwen3/mlx-community--Qwen3.8-Flash-Next-4bit.toml)
- [src/exo/worker/engines/mlx/models/family.py](src/exo/worker/engines/mlx/models/family.py)
- [src/exo/worker/engines/mlx/models/hy_v3/__init__.py](src/exo/worker/engines/mlx/models/hy_v3/__init__.py)
- [src/exo/worker/engines/mlx/models/hy_v3/family.py](src/exo/worker/engines/mlx/models/hy_v3/family.py)
- [src/exo/worker/engines/mlx/models/hy_v3/model.py](src/exo/worker/engines/mlx/models/hy_v3/model.py)
- [src/exo/worker/engines/mlx/models/hy_v3/model_ids.py](src/exo/worker/engines/mlx/models/hy_v3/model_ids.py)
- [src/exo/worker/engines/mlx/models/hy_v3/sharding.py](src/exo/worker/engines/mlx/models/hy_v3/sharding.py)
- [src/exo/worker/engines/mlx/models/hy_v3/spec.py](src/exo/worker/engines/mlx/models/hy_v3/spec.py)
- [src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_format.py](src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_format.py)
- [src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_model.py](src/exo/worker/engines/mlx/models/hy_v3/tests/test_hy_v3_model.py)
- [src/exo/worker/engines/mlx/models/laguna/__init__.py](src/exo/worker/engines/mlx/models/laguna/__init__.py)
- [src/exo/worker/engines/mlx/models/laguna/family.py](src/exo/worker/engines/mlx/models/laguna/family.py)
- [src/exo/worker/engines/mlx/models/laguna/sharding.py](src/exo/worker/engines/mlx/models/laguna/sharding.py)
- [src/exo/worker/engines/mlx/models/laguna/spec.py](src/exo/worker/engines/mlx/models/laguna/spec.py)
- [src/exo/worker/engines/mlx/models/llama/family.py](src/exo/worker/engines/mlx/models/llama/family.py)
- [src/exo/worker/engines/mlx/models/llama/parser.py](src/exo/worker/engines/mlx/models/llama/parser.py)
- [src/exo/worker/engines/mlx/models/llama/prompt.py](src/exo/worker/engines/mlx/models/llama/prompt.py)
- [src/exo/worker/engines/mlx/models/llama/spec.py](src/exo/worker/engines/mlx/models/llama/spec.py)
- [src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_1_chat_template.jinja](src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_1_chat_template.jinja)
- [src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_2_chat_template.jinja](src/exo/worker/engines/mlx/models/llama/tests/fixtures/llama3_2_chat_template.jinja)
- [src/exo/worker/engines/mlx/models/llama/tests/test_llama3_tool_calls.py](src/exo/worker/engines/mlx/models/llama/tests/test_llama3_tool_calls.py)
- [src/exo/worker/engines/mlx/models/muse_spark/__init__.py](src/exo/worker/engines/mlx/models/muse_spark/__init__.py)
- [src/exo/worker/engines/mlx/models/muse_spark/family.py](src/exo/worker/engines/mlx/models/muse_spark/family.py)
- [src/exo/worker/engines/mlx/models/muse_spark/parser.py](src/exo/worker/engines/mlx/models/muse_spark/parser.py)
- [src/exo/worker/engines/mlx/models/muse_spark/reasoning.py](src/exo/worker/engines/mlx/models/muse_spark/reasoning.py)
- [src/exo/worker/engines/mlx/models/muse_spark/sharding.py](src/exo/worker/engines/mlx/models/muse_spark/sharding.py)
- [src/exo/worker/engines/mlx/models/muse_spark/spec.py](src/exo/worker/engines/mlx/models/muse_spark/spec.py)
- [src/exo/worker/engines/mlx/models/muse_spark/tests/test_muse_spark_format.py](src/exo/worker/engines/mlx/models/muse_spark/tests/test_muse_spark_format.py)
- [src/exo/worker/engines/mlx/models/qwen3/__init__.py](src/exo/worker/engines/mlx/models/qwen3/__init__.py)
- [src/exo/worker/engines/mlx/models/qwen3/family.py](src/exo/worker/engines/mlx/models/qwen3/family.py)
- [src/exo/worker/engines/mlx/models/qwen3/qwen4_exp.py](src/exo/worker/engines/mlx/models/qwen3/qwen4_exp.py)
- [src/exo/worker/engines/mlx/models/qwen3/reasoning.py](src/exo/worker/engines/mlx/models/qwen3/reasoning.py)
- [src/exo/worker/engines/mlx/models/qwen3/sharding.py](src/exo/worker/engines/mlx/models/qwen3/sharding.py)
- [src/exo/worker/engines/mlx/models/qwen3/spec.py](src/exo/worker/engines/mlx/models/qwen3/spec.py)
- [src/exo/worker/engines/mlx/models/qwen3/tests/fixtures/qwen3_8_chat_template.jinja](src/exo/worker/engines/mlx/models/qwen3/tests/fixtures/qwen3_8_chat_template.jinja)
- [src/exo/worker/engines/mlx/models/qwen3/tests/test_qwen3_8_reasoning_effort.py](src/exo/worker/engines/mlx/models/qwen3/tests/test_qwen3_8_reasoning_effort.py)
- [src/exo/worker/engines/mlx/models/registry.py](src/exo/worker/engines/mlx/models/registry.py)
- [src/exo/worker/engines/mlx/models/spec.py](src/exo/worker/engines/mlx/models/spec.py)
- [src/exo/worker/engines/mlx/models/spec_registry.py](src/exo/worker/engines/mlx/models/spec_registry.py)
- [src/exo/worker/engines/mlx/models/tests/test_registry.py](src/exo/worker/engines/mlx/models/tests/test_registry.py)
- [src/exo/worker/engines/mlx/models/tests/test_spec_registry.py](src/exo/worker/engines/mlx/models/tests/test_spec_registry.py)

</details>



## Purpose and Scope
This page details the Model Family Registry subsystem (`src/exo/worker/engines/mlx/models/`) [src/exo/worker/engines/mlx/models/tests/test_registry.py](). It explains how model architectures, sharding strategies, EOS rules, prompt encoders, and output parsers are registered, retrieved, and specialized across different model families (including `llama`, `qwen3`, `glm`, `hy_v3`, `laguna`, `inkling`, and `muse_spark`), supporting both text generation and vision models.

---

## 1. Dual-Registry Architecture (`spec_registry.py` vs `registry.py`)

The codebase splits model family registration into two distinct layers to allow the master node and API server to inspect model capabilities without importing heavy machine learning frameworks like `mlx` or `mlx-lm` (enabling the `mlx-none` extra environment):

1. **Master & API Spec Registry (`spec_registry.py`)**: Pure Python registry containing `FamilySpec`, placement rules, EOS rules, and tensor-parallel architecture whitelists [src/exo/worker/engines/mlx/models/spec_registry.py:1-6]().
2. **Worker Registry (`registry.py`)**: Worker-side registry importing `mlx.nn`, providing concrete model classes, sharding strategies, prompt encoders, tokenizers, and custom output parsers [src/exo/worker/engines/mlx/models/registry.py:1-6]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    MasterAPI["spec_registry.py"] --> FamilySpecs["FAMILY_SPECS (FamilySpec)"]
    Worker["registry.py"] --> Families["FAMILIES (ModelFamily)"]
    Worker --> ArchMap["_ARCHITECTURES_BY_CLASS"]
    Worker --> TypeMap["_MODEL_CLASSES_BY_MODEL_TYPE"]
    
    FamilySpecs -.->|"Aligned order"| Families

    subgraph NaturalLanguageSpace
        MasterAPI_NL["Master / API Node (mlx-none compatible)"]
        Worker_NL["Worker Node (MLX Execution Engine)"]
    end

    MasterAPI_NL --> MasterAPI
    Worker_NL --> Worker
```
*Diagram 1: Dual-Registry Bridge connecting master/API metadata inspection with worker-side execution engines.*

Sources: `src/exo/worker/engines/mlx/models/spec_registry.py:1-120` [src/exo/worker/engines/mlx/models/spec_registry.py:1-119](), `src/exo/worker/engines/mlx/models/registry.py:1-67` [src/exo/worker/engines/mlx/models/registry.py:1-67]().

---

## 2. Core Data Structures (`family.py` and `spec.py`)

Model capabilities are declared using structured frozen dataclasses. `FamilySpec` governs master-side placement and token identification, while `ModelFamily` configures worker execution.

### FamilySpec and Placement Rules
`FamilySpec` defines what model types belong to a family, whether fast synchronization is permitted, and which Hugging Face architectures support tensor parallelism [src/exo/worker/engines/mlx/models/spec.py:54-71](). `PlacementRules` configures constraints such as whether tensor parallelism splits key-value heads and if multi-node pipeline parallelism is restricted [src/exo/worker/engines/mlx/models/spec.py:36-50]().

### ModelFamily and Architecture
Worker-side families aggregate `Architecture` definitions, custom `PromptEncoder` logic, `OutputParser` definitions, and tokenization hooks [src/exo/worker/engines/mlx/models/family.py:1-155]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    ModelFamily["ModelFamily"] --> Spec["FamilySpec (spec.py)"]
    ModelFamily --> Arch["Architectures (Architecture[])"]
    ModelFamily --> Encoder["PromptEncoder"]
    ModelFamily --> Parser["OutputParser"]
    
    Arch --> ModelClass["model_class (nn.Module)"]
    Arch --> TensorStrat["tensor_parallel (TensorParallelShardingStrategy)"]
    Arch --> Fixup["fix_pipeline_shard (PipelineShardFixup)"]

    subgraph NaturalLanguageSpace
        ModelFamily_NL["Model Family Definition Package"]
    end

    ModelFamily_NL --> ModelFamily
```
*Diagram 2: Internal composition of a `ModelFamily` entity mapping architectural handlers to execution classes.*

Sources: `src/exo/worker/engines/mlx/models/spec.py:1-72` [src/exo/worker/engines/mlx/models/spec.py:1-71](), `src/exo/worker/engines/mlx/models/family.py:33-155` [src/exo/worker/engines/mlx/models/family.py:33-155]().

---

## 3. Per-Family Specialization and Packages

Each model family resides in its own package under `src/exo/worker/engines/mlx/models/` (e.g., `llama`, `qwen3`, `glm`, `hy_v3`, `laguna`, `inkling`, `muse_spark`) [src/exo/worker/engines/mlx/models/registry.py:17-44](). These packages encapsulate architectural differences, custom metal kernels, and specialized parsers:

- **`llama`**: Standard causal language modeling with custom tool-call parsing (`parse_llama3`) and chat template formatting [src/exo/worker/engines/mlx/models/tests/test_registry.py:78-78]() [src/exo/worker/engines/mlx/models/spec.py:1-71]().
- **`qwen3`**: Advanced mixture-of-experts (MoE) and dense variants, requiring specialized sharding strategies and reasoning/thinking tag extraction [src/exo/worker/engines/mlx/models/tests/test_registry.py:39-44]() [src/exo/worker/engines/mlx/models/qwen3/sharding.py:1-50]().
- **`glm`**: Supports GLM-4 and GLM-5 architectures, custom EOS handling (`eos_token_ids_for_model_id`), and specialized tensor parallel split behaviors [src/exo/worker/engines/mlx/models/tests/test_spec_registry.py:73-78]().
- **`hy_v3`**: Exo's own port (`HYV3ForCausalLM`), incorporating custom sharding strategies (`HyV3ShardingStrategy`) and specialized model definitions [src/exo/worker/engines/mlx/models/tests/test_registry.py:72-136]() [src/exo/worker/engines/mlx/models/hy_v3/model.py:1-50]().
- **`laguna`**: Poolside/Laguna model integration featuring custom pipeline sharding fixups (`laguna_fixup`) and quantization strategies [src/exo/worker/engines/mlx/models/tests/test_registry.py:30-31]().
- **`inkling`**: Custom conditional generation architectures with specialized output parsers (`parse_inkling`) [src/exo/worker/engines/mlx/models/tests/test_registry.py:73-74]().
- **`muse_spark`**: High-parameter models running custom Metal kernels [resources/inference_model_cards/muse_spark/mlx-community--Muse-Spark-Open-816B-A42B-4bit.toml:1-20](). Includes `MuseSparkShardingStrategy`, custom pre-norm pipeline insertion (`_PreNormedInput`), and ATEM tool-call parsing [src/exo/worker/engines/mlx/models/muse_spark/sharding.py:22-123]() [src/exo/worker/engines/mlx/models/muse_spark/parser.py:1-50]().

Sources: `src/exo/worker/engines/mlx/models/registry.py:17-66` [src/exo/worker/engines/mlx/models/registry.py:17-66](), `src/exo/worker/engines/mlx/models/muse_spark/sharding.py:22-124` [src/exo/worker/engines/mlx/models/muse_spark/sharding.py:22-123]().

---

## 4. Vision Support & Aliases

Vision-language models (VLMs) and multi-modal checkpoints are integrated through `mlx-vlm` model type aliases defined within `FamilySpec` [src/exo/worker/engines/mlx/models/spec.py:65-67]().

```
FamilySpec.mlx_vlm_model_type_aliases
│
├── "kimi_k25"  ──► "kimi_vl"
├── "kimi_k26"  ──► "kimi_vl"
└── [Custom VLM] ──► [Target mlx-vlm Module]
```

These aliases map proprietary or variant model configuration types (e.g., `kimi_k25`, `kimi_k26`) to the correct underlying `mlx-vlm` feature modules during model loading and tokenization [src/exo/worker/engines/mlx/models/tests/test_spec_registry.py:59-62]() [src/exo/worker/engines/mlx/models/spec_registry.py:114-119]().

Sources: `src/exo/worker/engines/mlx/models/spec.py:65-67` [src/exo/worker/engines/mlx/models/spec.py:65-67](), `src/exo/worker/engines/mlx/models/spec_registry.py:114-120` [src/exo/worker/engines/mlx/models/spec_registry.py:114-119]().

---

