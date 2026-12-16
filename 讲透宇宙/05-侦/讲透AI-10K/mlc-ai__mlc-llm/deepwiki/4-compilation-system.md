<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 4 Compilation System · fetched 2026-11-19 -->

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compilation/compile_models.rst](docs/compilation/compile_models.rst)
- [docs/compilation/convert_weights.rst](docs/compilation/convert_weights.rst)
- [docs/deploy/cli.rst](docs/deploy/cli.rst)
- [docs/deploy/ios.rst](docs/deploy/ios.rst)
- [docs/deploy/mlc_chat_config.rst](docs/deploy/mlc_chat_config.rst)
- [docs/index.rst](docs/index.rst)
- [python/mlc_llm/compiler_pass/attach_softmax_with_temperature.py](python/mlc_llm/compiler_pass/attach_softmax_with_temperature.py)
- [python/mlc_llm/compiler_pass/fuse_add_norm.py](python/mlc_llm/compiler_pass/fuse_add_norm.py)
- [python/mlc_llm/conversation_template/__init__.py](python/mlc_llm/conversation_template/__init__.py)
- [python/mlc_llm/conversation_template/ministral3.py](python/mlc_llm/conversation_template/ministral3.py)
- [python/mlc_llm/interface/compile.py](python/mlc_llm/interface/compile.py)
- [python/mlc_llm/interface/gen_config.py](python/mlc_llm/interface/gen_config.py)
- [python/mlc_llm/model/ministral3/__init__.py](python/mlc_llm/model/ministral3/__init__.py)
- [python/mlc_llm/model/ministral3/ministral3_loader.py](python/mlc_llm/model/ministral3/ministral3_loader.py)
- [python/mlc_llm/model/ministral3/ministral3_model.py](python/mlc_llm/model/ministral3/ministral3_model.py)
- [python/mlc_llm/model/model.py](python/mlc_llm/model/model.py)
- [python/mlc_llm/model/model_preset.py](python/mlc_llm/model/model_preset.py)
- [python/mlc_llm/model/vision/image_processing.py](python/mlc_llm/model/vision/image_processing.py)
- [python/mlc_llm/nn/rnn_state.py](python/mlc_llm/nn/rnn_state.py)
- [python/mlc_llm/op/batch_spec_verify.py](python/mlc_llm/op/batch_spec_verify.py)
- [python/mlc_llm/op/moe_matmul.py](python/mlc_llm/op/moe_matmul.py)
- [python/mlc_llm/op/moe_misc.py](python/mlc_llm/op/moe_misc.py)
- [python/mlc_llm/op/top_p_pivot.py](python/mlc_llm/op/top_p_pivot.py)
- [python/mlc_llm/quantization/block_scale_quantization.py](python/mlc_llm/quantization/block_scale_quantization.py)
- [python/mlc_llm/quantization/quantization.py](python/mlc_llm/quantization/quantization.py)

</details>



The MLC LLM Compilation System is a high-performance transformation pipeline that converts Large Language Models (LLMs) from standard formats (like Hugging Face PyTorch/Safetensors) into optimized, deployable artifacts. It leverages **TVM Unity** as its core compiler backend to perform graph-level and operator-level optimizations across diverse hardware targets including NVIDIA/AMD GPUs, Apple Metal, Vulkan, and WebGPU.

## 1. High-Level Workflow

The compilation process is structured into a three-step pipeline that bridges the gap between raw model weights and an executable engine.

```mermaid
flowchart LR
    subgraph "Step 1: Weight Conversion"
        HF["Hugging Face Weights"] --> CW["convert_weight"]
        CW --> MLCW["MLC Weights (.safetensors)"]
    end
    
    subgraph "Step 2: Config Generation"
        MC["model_config.json"] --> GC["gen_config"]
        GC --> MCC["mlc-chat-config.json"]
    end
    
    subgraph "Step 3: Model Compilation"
        MCC --> CP["compile"]
        CP --> MLIB["Model Library (.so/.dylib/.wasm)"]
    end

    MLCW & MCC & MLIB --> "MLC Deployment"
```

1.  **`convert_weight`**: Extracts parameters from source formats and applies quantization (e.g., `q4f16_1`).
2.  **`gen_config`**: Generates `mlc-chat-config.json`, which defines the conversation template, sliding window sizes, and hardware-specific settings like `prefill_chunk_size`. [python/mlc_llm/interface/gen_config.py:90-146]()
3.  **`compile`**: The core entry point that invokes the TVM compilation pipeline to produce the binary model library. [python/mlc_llm/interface/compile.py:108-209]()

Sources: [docs/compilation/compile_models.rst:6-30](), [python/mlc_llm/interface/compile.py:1-244]()

## 2. The `compile` Entrypoint

The `compile` command orchestrates the transformation of a model defined in `nn.Module` (via `mlc_llm.model`) into an optimized `IRModule`. It uses the `CompileArgs` dataclass to manage inputs such as target device, optimization flags, and model overrides.

```mermaid
flowchart TD
    subgraph "Code Entities: mlc_llm.interface.compile"
        CA["CompileArgs (dataclass)"]
        C["_compile() function"]
        M["Model (from MODELS registry)"]
        Q["Quantization (from QUANTIZATION registry)"]
    end

    CA -->|_compile| C
    M -->|quantize| C
    Q -->|apply| C
    C -->|export_tvm| IR["TVM IRModule"]
    IR -->|mlc_llm_pipeline| OPT["Optimized Artifacts"]
end
```

Key components of the compilation call:
*   **Model Registry**: Models must be registered in the `MODELS` dictionary, mapping names to their `nn.Module` implementations (e.g., `LlamaForCausalLM`). [python/mlc_llm/model/model.py:133-187]()
*   **Quantization Registry**: Defines the bit-depth and algorithm (e.g., `GroupQuantize`, `BlockScaleQuantize`). [python/mlc_llm/quantization/quantization.py:31-201]()
*   **Target Detection**: Automatically detects the local GPU (CUDA, ROCm, Metal) if not explicitly provided.

Sources: [python/mlc_llm/interface/compile.py:27-60](), [python/mlc_llm/model/model.py:87-123]()

## 3. TVM Unity Pipeline

The heart of the system is the `_mlc_llm_pipeline`, a multi-phase optimization sequence registered in TVM. It handles everything from high-level graph fusion to low-level kernel dispatch.

| Phase | Description | Key Passes |
| :--- | :--- | :--- |
| **Phase 0** | Preparation | `AttachSoftmaxWithTemperature`, `AttachGPUSamplingFunc`, `DispatchKVCacheCreation`. |
| **Phase 1** | Graph Optimizations | `FuseDequantizeTranspose`, `BLASDispatch`, `FuseAddRMSNorm`. |
| **Phase 2** | TIR Lowering | `LegalizeOps`, `FuseOps`, `AnnotateTIROpPattern`. |
| **Phase 3** | TIR Optimizations | `FuseDequantizeMatmulEwise`, `DeadCodeElimination`. |
| **Phase 4** | Hardware Tuning | `ApplyDefaultSchedule` (DLight), `LowBatchGemvSpecialize`. |
| **Phase 5** | Runtime Finalization | `StaticPlanBlockMemory`, `RewriteCUDAGraph`, `VMShapeLower`. |

For details on specific passes, see [Compiler Pass Pipeline](#4.2).

Sources: [python/mlc_llm/compiler_pass/pipeline.py:101-207](), [python/mlc_llm/interface/compile.py:168-202]()

## 4. Deployment Artifacts

A successful compilation produces a structured directory (often under `dist/`) containing:

1.  **Model Library**: A shared library (`.so`, `.dll`, `.dylib`) or `.wasm` file containing the compiled executable code for the model's `prefill`, `decode`, and `verify` functions. [docs/compilation/compile_models.rst:119-121]()
2.  **Weights**: Quantized parameters, typically stored as `.safetensors` files. [docs/compilation/compile_models.rst:88-90]()
3.  **Configuration**: `mlc-chat-config.json` which the runtime uses to initialize the engine, KV cache, and tokenizer. [python/mlc_llm/interface/gen_config.py:128-146]()

For details on how these are bundled for mobile or web, see [Packaging and Distribution](#4.5).

Sources: [docs/compilation/compile_models.rst:6-14](), [python/mlc_llm/interface/gen_config.py:1-20]()

## Child Pages

- [Model Configuration and Quantization](#4.1) — Details on the `MODELS` and `QUANTIZATION` registries and `gen_config`.
- [Compiler Pass Pipeline](#4.2) — Deep dive into the `_mlc_llm_pipeline` and individual optimization passes.
- [KV Cache and Neural Network Operators](#4.3) — Technical details on `PagedKVCache` and specialized TIR operators.
- [Model Architectures](#4.4) — How to define new model architectures using the `nn.Module` frontend.
- [Packaging and Distribution](#4.5) — Platform-specific bundling for iOS, Android, and JIT compilation policies.

---

