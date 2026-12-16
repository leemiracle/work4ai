<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · page 3 Model Deployment Workflow · fetched 2026-11-22 -->

# Model Deployment Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level, comprehensive overview of the end-to-end process for deploying Large Language Models (LLMs), Vision-Language Models (VLMs), and Action models on NVIDIA edge platforms using TensorRT-Edge-LLM. The workflow bridges HuggingFace checkpoints to optimized execution artifacts on target edge hardware, supporting both the standard ONNX-based pipeline and the experimental ONNX-less direct build path [README.md:28-31]().

For detailed information on specific deployment stages, see the child pages:
- Python-based quantization and export: see [Python Export Pipeline](#3.1)
- TensorRT engine compilation and configuration: see [Engine Building](#3.2)
- Runtime execution and JSON I/O: see [Running Inference](#3.3)

---

## End-to-End Deployment Pipeline

The deployment workflow comprises sequential stages spanning development hosts (Python tools) and edge target hardware (C++ runtimes).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HFSrc["HuggingFace Checkpoint Models"]
        QuantOpt["Quantized Model Artifacts"]
        OnnxRep["ONNX Intermediate Representation"]
        TrtEng["Optimized TensorRT Engines"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        HFSrc -->|"tensorrt-edgellm-quantize-llm"| QuantOpt
        QuantOpt -->|"tensorrt-edgellm-export-llm / llm_loader"| OnnxRep
        OnnxRep -->|"LLMBuilder / VisualBuilder / tensorrt-edgellm-build"| TrtEng
        TrtEng -->|"llm_inference / EngineExecutor"| RunExec["C++ Runtime Execution"]
    end
```

**Diagram 1**: Mapping natural language workflow stages to code entities in `TensorRT-Edge-LLM`.

**Sources**: [README.md:28-31](), [cpp/builder/llmBuilder.cpp:121-179]()

---

## 3.1. Python Export Pipeline

The Python export pipeline handles model quantization and transformation from HuggingFace formats into intermediate structures consumable by the engine builders. It supports legacy scripts under `tensorrt_edgellm` as well as the recommended `llm_loader` AutoModel frontend [README.md:30-31]().

For deep technical details, configuration parameters, and quantization options (FP8, NVFP4, INT4), see [Python Export Pipeline](#3.1).

**Sources**: [README.md:28-44](), [cpp/builder/llmBuilder.cpp:165-183]()

---

## 3.2. Engine Building

TensorRT engine building compiles intermediate representations (or direct checkpoints via the experimental ONNX-less builder path) into high-performance TensorRT engines. Builders orchestrate optimization profiles, dynamic shapes, and specialized hardware kernels.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Builder Architecture Space"]
        Config["Model Configuration & Weights"]
        Builders["Engine Builders (LLM, Visual, Audio, Action)"]
        OutputEngine["Compiled TensorRT Engine (.engine)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Config -->|"parseConfig()"| Builders
        Builders -->|"llmBuilder.cpp / visualBuilder.cpp"| OutputEngine
    end
```

**Diagram 2**: Engine building orchestrations across builder classes.

For complete coverage of `LLMBuilder`, multimodal builders (`VisualBuilder`, `AudioBuilder`, `ActionBuilder`), and the experimental `tensorrt-edgellm-build` CLI, see [Engine Building](#3.2).

**Sources**: [cpp/builder/llmBuilder.cpp:121-163](), [cpp/builder/visualBuilder.cpp:44-99]()

---

## 3.3. Running Inference

Once TensorRT engines and associated weight artifacts are generated, the target edge device executes inference using the high-performance C++ runtime components. The `llm_inference` executable and underlying engine executors manage prompt processing, KV-cache allocation, and token generation loops.

For details on runtime configuration, streaming outputs, and JSON-based input/output specifications, see [Running Inference](#3.3).

**Sources**: [cpp/builder/llmBuilder.cpp:207-213](), [cpp/builder/visualBuilder.cpp:134-148]()

---

## Artifact Flow and File Organization

The deployment workflow generates a structured output directory containing compiled engines, configuration metadata, and modality-specific weight files required at runtime:

-   **Engines**: `model.engine`, `visual.engine`, or `audio.engine` [cpp/builder/llmBuilder.cpp:211](), [cpp/builder/visualBuilder.cpp:135]()
-   **Configuration Metadata**: `config.json` defining architecture parameters and version tags [cpp/builder/llmBuilder.cpp:136-140](), [cpp/builder/visualBuilder.cpp:159-160]()
-   **Modality Weights**: Specialized safetensors like `phi4mm_gn_proj.safetensors` or `nemotron_omni_embedder.safetensors` [cpp/builder/visualBuilder.cpp:124-127]()

**Sources**: [cpp/builder/llmBuilder.cpp:207-213](), [cpp/builder/visualBuilder.cpp:134-148]()

---

