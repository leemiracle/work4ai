<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 8 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom_integrations.qmd](docs/custom_integrations.qmd)
- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/plugins.py](src/axolotl/cli/plugins.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [tests/cli/test_cli_plugins.py](tests/cli/test_cli_plugins.py)
- [tests/cli/test_cloud_providers.py](tests/cli/test_cloud_providers.py)

</details>



The plugin system provides a flexible architecture for extending Axolotl's functionality without modifying core code. Plugins can inject custom configuration fields, extend training arguments, apply model patches, register custom model architectures, and hook into various stages of the model loading and training lifecycle.

For detailed information on specific areas, see:
- [Plugin Architecture](#8.1) — Details on `PluginManager`, lifecycle hooks, configuration merging via `merge_input_args` / `merge_training_args`, and cloud provider entry points.
- [Built-in Plugins](#8.2) — Documentation for bundled plugins including `CutCrossEntropy`, `Liger`, `Spectrum`, `KnowledgeDistillation`, `Diffusion`, `LLMCompressor`, `SwanLab`, `LMEval`, `NemoGym`, and `MixLoRA`.
- [Custom Kernels & ScatterMoE](#8.3) — Documentation for Triton kernels (LoRA, DoRA, RMS norm, SwiGLU, Gemma4 fused rope), ScatterMoE, SonicMoE routing, and autotuning.
- [Model Support Registry & New Architectures](#8.4) — How new model architectures are registered and patched via `model_support/` registries and `monkeypatch/models/`.

---

## Purpose and Architecture Overview

The Axolotl plugin architecture is built around a singleton coordinator—`PluginManager`—and a foundational interface class—`BasePlugin` [src/axolotl/integrations/base.py:99-130](). Plugins can be declared directly in YAML configuration files under the `plugins` key or discovered automatically through Python package entry points registered under the `axolotl.plugins` group [docs/custom_integrations.qmd:123-141]().

**Plugin System and Pipeline Integration**
```mermaid
graph TB
    subgraph "Configuration Stage"
        YAML["YAML Config File"]
        CLI["CLI Overrides"]
        CFG_LOAD["axolotl.cli.config.load_cfg"]
        PREP_PLUGINS["axolotl.cli.config.prepare_plugins"]
    end
    
    subgraph "PluginManager (Singleton Entity)"
        INSTANCE["PluginManager.get_instance()"]
        PLUGINS["Registered BasePlugin Instances"]
    end
    
    subgraph "Execution Lifecycle Hooks (Code Entities)"
        PRE_MODEL["pre_model_load(cfg)"]
        POST_BUILD["post_model_build(cfg, model)"]
        PRE_LORA["pre_lora_load(cfg, model)"]
        POST_LORA["post_lora_load(cfg, model)"]
        POST_MODEL["post_model_load(cfg, model)"]
        POST_TRAINER["post_trainer_create(cfg, trainer)"]
        POST_TRAIN["post_train_unload(cfg)"]
    end
    
    YAML --> CFG_LOAD
    CLI --> CFG_LOAD
    CFG_LOAD -- "calls" --> PREP_PLUGINS
    PREP_PLUGINS -- "initializes" --> INSTANCE
    INSTANCE --> PLUGINS
    PLUGINS --> PRE_MODEL
    PLUGINS --> POST_BUILD
    PLUGINS --> PRE_LORA
    PLUGINS --> POST_LORA
    PLUGINS --> POST_MODEL
    PLUGINS --> POST_TRAINER
    PLUGINS --> POST_TRAIN
```

Sources: [src/axolotl/integrations/base.py:67-83](), [src/axolotl/integrations/base.py:99-130](), [docs/custom_integrations.qmd:123-141]()

For deep architectural details, hook execution order, and schema merging rules, see [Plugin Architecture](#8.1).

---

## Plugin Lifecycle and Execution Flow

During training execution (`axolotl.cli.train.do_train`), the `PluginManager` coordinates loading datasets, modifying configuration schemas, and intercepting model lifecycle events.

**Model Patching and Loading Sequence**
```mermaid
sequenceDiagram
    participant CLI as axolotl.cli.train.do_train
    participant PM as PluginManager
    participant TRAIN as axolotl.train.train
    participant Plugin as BasePluginSubclass
    
    CLI->>PM: PluginManager.get_instance()
    CLI->>PM: load_datasets(cfg, preprocess=False)
    TRAIN->>PM: pre_model_load(cfg)
    PM->>Plugin: pre_model_load(cfg)
    Note over Plugin: Apply Monkey Patches & Custom Kernels
    TRAIN->>TRAIN: load_model_and_tokenizer()
    TRAIN->>PM: post_model_load(cfg, model)
    PM->>Plugin: post_model_load(cfg, model)
    TRAIN->>PM: post_trainer_create(cfg, trainer)
    PM->>Plugin: post_trainer_create(cfg, trainer)
    CLI->>PM: post_train_unload(cfg)
```

Sources: [src/axolotl/cli/train.py:37-86](), [src/axolotl/integrations/base.py:110-129]()

---

## Built-In Plugins and Integrations

Axolotl includes several first-party integrations located in `src/axolotl/integrations/` that extend optimization, logging, and evaluation capabilities:
- **Memory & Loss Optimizations**: `CutCrossEntropyPlugin` [docs/custom_integrations.qmd:48]() and `LigerPlugin` [docs/custom_integrations.qmd:51]() for reduced VRAM overhead.
- **Training Methods & Regularization**: `SpectrumPlugin` [docs/custom_integrations.qmd:53](), `KnowledgeDistillationPlugin` [docs/custom_integrations.qmd:50](), `DiffusionPlugin`, and `MixLoRA`.
- **Tracking & Evaluation**: `SwanLab`, `LMEvalPlugin` (`axolotl.integrations.lm_eval.cli:lm_eval`) [src/axolotl/cli/plugins.py:27-31](), and `NemoGym` for reinforcement learning environments.
- **Quantization & Compression**: `LLMCompressor` [docs/custom_integrations.qmd:54]().

For configuration guidelines and implementation details for each built-in plugin, see [Built-in Plugins](#8.2).

Sources: [docs/custom_integrations.qmd:47-55](), [src/axolotl/cli/plugins.py:26-31]()

---

## Custom Kernels and Mixture-of-Experts (MoE)

The extensibility system also powers low-level hardware optimizations and custom routing layers:
- **Triton Kernels**: Optimized kernels for LoRA, DoRA, RMS norm, SwiGLU, and Gemma4 fused rotary position embeddings.
- **ScatterMoE & SonicMoE**: Efficient Mixture-of-Experts routing and ScatterMoE integration for sparse models.

For tuning parameters, kernel implementations, and hardware requirements, see [Custom Kernels & ScatterMoE](#8.3).

Sources: [docs/custom_integrations.qmd:79-96]()

---

## Model Support Registry

External packages and internal integrations can register new model architectures or override existing `model_type` descriptors using the `axolotl.model_support` entry point group. This decouples model-specific monkeypatches from the core framework.

For instructions on adding new architectures via the model support registry and agent documentation workflow, see [Model Support Registry & New Architectures](#8.4).

Sources: [docs/custom_integrations.qmd:142-164]()

---

