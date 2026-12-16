<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Megatron Model Architecture and GPTBridge · fetched 2026-11-19 -->

# Megatron Model Architecture and GPTBridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/model/utils.py](swift/megatron/model/utils.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)
- [tests/megatron/test_megatron_model_utils.py](tests/megatron/test_megatron_model_utils.py)

</details>



This page covers the weight-mapping infrastructure that connects HuggingFace (HF) model checkpoints to Megatron-Core (mcore) model instances. It documents the `GPTBridge` class, the Megatron model registries, supported model families, `swift/megatron/model` utilities, and the mcore-bridge execution path.

For the general Megatron-SWIFT overview and prerequisites, see [4.5](). For parallelism strategy details (TP, PP, SP, EP, etc.), see [4.5.1](). For the training loop, checkpointing, and LoRA in Megatron, see [4.5.3]().

---

## Model Type Registries and Supported Families

All Megatron-capable model variants are identified by string constants managed via `mcore_bridge`. The registries distinguish between pure language models (LLM) and multimodal variants (MLLM).

| Registry Class / Function | Role | Code Reference |
|---|---|---|
| `get_mcore_model_type` | Resolves model type strings to core model classifications. | [swift/megatron/arguments/megatron_args.py:7-7]() |
| `get_model_meta` | Retrieves metadata descriptors for model families. | [swift/megatron/arguments/megatron_args.py:7-7]() |
| `MEGATRON_MODEL_META` | Dictionary mapping mcore model types to `MegatronModelMeta`. | [swift/megatron/model/utils.py:39-40]() |

Models that follow standard GPT architecture (e.g., Qwen2, LLaMA, DeepSeek dense) use the `gpt` type. Structural deviations, such as GatedDeltaNet or specialized routing, use dedicated model types to trigger custom instantiation paths in `get_mcore_model` [swift/megatron/trainers/base.py:31-31]().

**Diagram: Registry Lookup Path (Natural Language Space to Code Entity Space)**

```mermaid
flowchart TD
  subgraph NLSpace["Natural Language & CLI Input"]
    A["Model Family Name / CLI Flag"] --> B["Model Type String Identifier"]
  end
  subgraph CodeSpace["Code Entity Space"]
    B --> C["get_mcore_model_type(model_type)\nswift/megatron/arguments/megatron_args.py:7-7()"]
    C --> D["MEGATRON_MODEL_META\nswift/megatron/model/utils.py"]
    D --> E["MegatronModelMeta\nswift/megatron/arguments/megatron_args.py:7-7()"]
    E --> F["bridge_cls (GPTBridge)\nmcore_bridge.model"]
  end
```

Sources: [swift/megatron/arguments/megatron_args.py:7-9](), [swift/megatron/model/utils.py:39-40]()

---

## GPTBridge and the mcore-bridge Path

`GPTBridge` is the central class responsible for bidirectional translation of model weights between HF safetensor format and mcore distributed tensor format. It handles structural re-mapping without requiring an explicit intermediate disk save when using the **mcore-bridge** path.

- **HF → mcore**: Executed during `convert_hf2mcore` and at training initialization when loading pretrained weights into distributed mcore models [swift/megatron/convert.py:33-56]().
- **mcore → HF**: Executed during `convert_mcore2hf` to export distributed mcore checkpoints back to HuggingFace format [swift/megatron/convert.py:72-106]().

**Diagram: Conversion Flows and Execution Entities**

```mermaid
flowchart TD
  subgraph Workflows["Workflow / CLI Space"]
    HFIn["HF Safetensors Directory"]
    McoreIn["In-Memory Megatron Model"]
    DiskCp["Distributed mcore Checkpoint"]
    HFOut["Exported HF Directory"]
  end

  subgraph CodeEntities["Code Functions and Methods"]
    HFIn -->|"convert_hf2mcore()\nswift/megatron/convert.py:33-70()"| C1["get_mcore_model()\nswift/megatron/convert.py:53-53()"]
    C1 --> C2["GPTBridge.load_weights()\nswift/megatron/convert.py:55-56()"]
    C2 --> McoreIn
    McoreIn -->|"save_mcore_checkpoint()\nswift/megatron/convert.py:66-66()"| DiskCp
    DiskCp -->|"load_mcore_checkpoint()\nswift/megatron/convert.py:96-96()"| McoreIn
    McoreIn -->|"GPTBridge.save_weights()\nswift/megatron/convert.py:104-106()"| HFOut
  end
```

Sources: [swift/megatron/convert.py:33-125](), [swift/megatron/init.py:148-172](), [swift/megatron/utils/megatron_lm_utils.py:138-156]()

---

## Weight Mapping and Transformations

The `GPTBridge` manages structural layout differences between HF and mcore representations:

1. **Attention Projections**: HF models maintain separate `q_proj`, `k_proj`, and `v_proj` weights, whereas Megatron-Core expects a concatenated `linear_qkv` weight matrix. The bridge interleaves and concatenates these tensors during loading.
2. **MLP Projections**: HF gate and up projections (`gate_proj`, `up_proj`) are merged into the mcore `linear_fc1` layer.
3. **Tensor Parallelism (TP) Sharding**: Weights are sliced along specific dimensions depending on parallelism requirements:
   - **ColumnParallel (dim=0)**: QKV projections, MLP gate/up projections, and `VocabParallelEmbedding` [swift/megatron/utils/convert_utils.py:11-13]().
   - **RowParallel (dim=1)**: Attention output projections (`linear_proj`) and MLP down projections (`linear_fc2`).
4. **Mixture-of-Experts (MoE)**: Expert weights are partitioned across the Expert Parallel (EP) tensor axes.

Sources: [swift/megatron/trainers/utils.py:100-108](), [swift/megatron/utils/convert_utils.py:11-13]()

---

## `swift/megatron/model` Utilities and Configuration

The `swift/megatron/model` submodule and associated utilities provide helpers for building, wrapping, and inspecting mcore models.

- **`get_mcore_model`**: Instantiates model chunks according to parallel ranks and configurations [swift/megatron/convert.py:53-53]().
- **`prepare_mcore_model`**: Wraps models for PEFT/LoRA training or merges adapters [swift/megatron/convert.py:98-101]().
- **`find_all_linears` / `find_embedding` / `find_router`**: Utility functions in `swift/megatron/utils/utils.py` that locate specific module instances within mcore hierarchies for LoRA target matching [swift/megatron/utils/utils.py:30-46]().
- **`get_target_modules`**: Resolves regular expressions for target layers when applying parameter-efficient fine-tuning [swift/megatron/utils/utils.py:107-141]().

Sources: [swift/megatron/convert.py:53-101](), [swift/megatron/utils/utils.py:30-141]()

---

