<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 5 Compression Workflows · fetched 2026-11-28 -->

# Compression Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/faq/faq.md](docs/faq/faq.md)
- [docs/guides/big_models_and_distributed/DDP_AWQ.png](docs/guides/big_models_and_distributed/DDP_AWQ.png)
- [docs/guides/big_models_and_distributed/DDP_Autoround.png](docs/guides/big_models_and_distributed/DDP_Autoround.png)
- [docs/guides/big_models_and_distributed/DDP_GPTQ.png](docs/guides/big_models_and_distributed/DDP_GPTQ.png)
- [docs/guides/entrypoints/index.md](docs/guides/entrypoints/index.md)
- [docs/guides/entrypoints/oneshot.md](docs/guides/entrypoints/oneshot.md)
- [docs/steps/choosing-algo.md](docs/steps/choosing-algo.md)
- [examples/reap_expert_pruning/README.md](examples/reap_expert_pruning/README.md)
- [examples/reap_expert_pruning/qwen3_example.py](examples/reap_expert_pruning/qwen3_example.py)
- [examples/reap_expert_pruning/qwen3_prune_from_report.py](examples/reap_expert_pruning/qwen3_prune_from_report.py)
- [src/llmcompressor/__init__.py](src/llmcompressor/__init__.py)
- [src/llmcompressor/entrypoints/README.md](src/llmcompressor/entrypoints/README.md)
- [src/llmcompressor/entrypoints/__init__.py](src/llmcompressor/entrypoints/__init__.py)
- [src/llmcompressor/entrypoints/converter/__init__.py](src/llmcompressor/entrypoints/converter/__init__.py)
- [src/llmcompressor/entrypoints/converter/expert_pruner.py](src/llmcompressor/entrypoints/converter/expert_pruner.py)
- [tests/llmcompressor/entrypoints/converter/__init__.py](tests/llmcompressor/entrypoints/converter/__init__.py)
- [tests/llmcompressor/entrypoints/converter/test_expert_pruner.py](tests/llmcompressor/entrypoints/converter/test_expert_pruner.py)

</details>



Compression workflows define how quantization, sparsification, and transform techniques are applied to large language models. `llm-compressor` provides distinct entry points depending on whether calibration data and model definitions (`transformers.PreTrainedModel`) are available, or whether checkpoint-space conversion and multi-stage recipe composition are required [docs/guides/entrypoints/index.md:3-15]().

For comprehensive details on each workflow type, refer to the child pages:
- **[One-shot Compression](#5.1)** — Detailed guide on the `oneshot()` API [src/llmcompressor/entrypoints/oneshot.py:10-10](), dataset preparation [src/llmcompressor/args/dataset_arguments.py:97-160](), recipe specification, and output handling.
- **[Model-Free PTQ & Checkpoint Conversion](#5.2)** — Documenting `model_free_ptq()` [src/llmcompressor/entrypoints/__init__.py:11-11](), `ModelFreePtqConverter`, safetensors weight maps, and format converters (`convert_checkpoint`) [src/llmcompressor/entrypoints/converter/expert_pruner.py:42-47]().
- **[Multi-Stage & Non-Uniform Recipes](#5.3)** — Applying sequential or independent modifiers, heterogeneous quantization schemes (e.g. GPTQ for attention, AWQ for MLP), and recipe composition [docs/steps/choosing-algo.md:93-110]().

## Overview of Workflow Entry Points

The library routes compression tasks through specialized execution entry points [src/llmcompressor/entrypoints/__init__.py:10-12]() that manage session lifecycles and backend processing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A["CalibrationPostTrainingQuantization"]
        B["DataFreeQuantization"]
        C["CheckpointFormatConversion"]
    end

    subgraph "CodeEntitySpace"
        D["oneshot()"]
        E["model_free_ptq()"]
        F["convert_checkpoint()"]
    end

    A --> D
    B --> E
    C --> F

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [src/llmcompressor/entrypoints/__init__.py:10-12](), [src/llmcompressor/entrypoints/oneshot.py:10-10](), [docs/guides/entrypoints/index.md:3-15]()

## 5.1 One-shot Compression

The `oneshot()` function is the primary post-training quantization (PTQ) and sparsification entry point when algorithms require calibration data (such as GPTQ, AWQ, SmoothQuant, or REAP) [docs/guides/entrypoints/oneshot.md:3-9](). It loads models via Hugging Face `transformers`, initializes a global `CompressionSession`, runs calibration forward passes through a selected pipeline, and saves compressed weights [docs/guides/entrypoints/oneshot.md:3-49]().

For parameters, dataset preparation, recipe specification, and when to choose `oneshot` over `model_free_ptq`, see [One-shot Compression](#5.1).

Sources: [docs/guides/entrypoints/oneshot.md:3-49](), [src/llmcompressor/entrypoints/oneshot.py:10-10]()

## 5.2 Model-Free PTQ & Checkpoint Conversion

When models exceed available VRAM or when working with data-free quantization schemes (such as dynamic FP8, block quantization, or NVFP4), `model_free_ptq()` operates directly on `safetensors` weight shards without loading the full model through `transformers` [docs/guides/entrypoints/index.md:22-26](). Additionally, `convert_checkpoint` utilities (including `ExpertPruner`) convert checkpoints between formats like AutoAWQ, ModelOpt NVFP4, and compressed-tensors [docs/guides/entrypoints/index.md:28-32](), [src/llmcompressor/entrypoints/converter/expert_pruner.py:46-65]().

For details on `ModelFreePtqConverter`, microscale/fused-group handling, and safetensors weight maps, see [Model-Free PTQ & Checkpoint Conversion](#5.2).

Sources: [docs/guides/entrypoints/index.md:22-32](), [src/llmcompressor/entrypoints/converter/expert_pruner.py:46-65]()

## 5.3 Multi-Stage & Non-Uniform Recipes

Complex compression requirements often demand sequential application of multiple modifiers or heterogeneous quantization schemes across different model components (e.g., applying GPTQ to attention layers while using AWQ or lower-bit precision for MLPs, or combining NVFP4 with FP8) [docs/steps/choosing-algo.md:93-110](). Recipe composition allows defining multi-stage pipelines that execute these transformations orderly.

For detailed examples on sequential modifier chaining, heterogeneous quantization, and recipe composition, see [Multi-Stage & Non-Uniform Recipes](#5.3).

```mermaid
graph TD
    subgraph "RecipeComposition"
        G["RecipeDefinition"] --> H["QuantizationModifier"]
        G --> I["REAPPruningModifier"]
        H --> J["SequentialPipeline"]
        I --> K["ExpertPruner"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [docs/steps/choosing-algo.md:93-110](), [src/llmcompressor/entrypoints/converter/expert_pruner.py:46-65]()

---

