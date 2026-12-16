<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page ONNX Export · fetched 2026-11-22 -->

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the ONNX export process, the second stage in the Python Export Pipeline. It covers the `tensorrt-edgellm-export-llm` command-line tool, the underlying `llm_loader` `AutoModel` path, and supported model architectures, converting quantized HuggingFace models into ONNX format suitable for TensorRT engine building. This export step transforms PyTorch computational graphs into a standardized intermediate representation that the C++ builder can consume.

For information about the quantization step that precedes ONNX export, see [Model Quantization](3.1.1). For details on building TensorRT engines from the exported ONNX files, see [Engine Building](3.2).

**Key Responsibilities:**
- Convert quantized PyTorch checkpoints to ONNX format using `tensorrt-edgellm-export-llm`.
- Utilize the `llm_loader` `AutoModel` path for automatic model discovery and loading.
- Apply model-specific graph transformations and fusion.
- Register custom operators (`AttentionPlugin`) as torch custom ops.
- Generate metadata files describing model architecture and precision (`edgellm_config.json`).
- Support both text-only LLMs and vision-language multimodal models (VLMs).
- Handle file management and checkpoint mapping via `file_io` utilities.

**System Requirements:**
- x86-64 Linux host with NVIDIA GPU [.github/ISSUE_TEMPLATE/2_bug_report_export.md:31-33]()
- Python environment with PyTorch, Transformers, ModelOpt, and ONNX libraries [.github/ISSUE_TEMPLATE/2_bug_report_export.md:40-43]()
- Input: Quantized model directory (output from `tensorrt-edgellm-quantize-llm`) [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23]()
- Output: ONNX files and configuration metadata.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-43](), [cpp/common/fileUtils.cpp:29-62]()

---

## Export Pipeline Overview

The ONNX export process sits between model quantization and TensorRT engine building, translating PyTorch model structures into an ONNX representation via the `tensorrt-edgellm-export-llm` frontend and the `llm_loader` backend.

### Pipeline and Code Entity Mapping

"ONNX Export Pipeline Code Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI["tensorrt-edgellm-export-llm CLI"]
        LOADER["AutoModel Checkpoint Loader"]
        EXPORTER["ONNX Graph Exporter"]
    end
    
    subgraph "CodeEntitySpace"
        CLI_SCRIPT["tensorrt_edgellm.commands.export_llm"]
        MODEL_REGISTRY["tensorrt_edgellm.llm_loader.AutoModel"]
        FILE_IO["trt_edgellm::file_io::copyFile<br/>cpp/common/fileUtils.cpp:29-62"]
        SAFE_UTILS["safetensorsUtils<br/>cpp/common/safetensorsUtils.cpp:44-59"]
    end
    
    CLI --> CLI_SCRIPT
    LOADER --> MODEL_REGISTRY
    EXPORTER --> FILE_IO
    EXPORTER --> SAFE_UTILS
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24](), [cpp/common/fileUtils.cpp:29-62]()

---

## Command-Line Interface and `tensorrt-edgellm-export-llm`

The `tensorrt-edgellm-export-llm` command exports quantized models to ONNX format. This tool is installed as a console script when installing the TensorRT-Edge-LLM Python package.

### Basic Usage

```bash
tensorrt-edgellm-export-llm \
    --model_dir ./quantized/qwen3-0.6b \
    --output_dir ./onnx_models/qwen3-0.6b
```

### Common Arguments

| Argument | Type | Description | Required |
|----------|------|-------------|----------|
| `--model_dir` | Path | Directory containing quantized model checkpoint | Yes |
| `--output_dir` | Path | Destination directory for ONNX files | Yes |
| `--max_seq_len` | Integer | Maximum sequence length for model export | No |
| `--batch_size` | Integer | Batch size for ONNX export (static shape) | No |

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:23]()

---

## The `llm_loader` AutoModel Path

The recommended path for loading and exporting models leverages `llm_loader`'s `AutoModel` registry. 

- **Automatic Dispatch:** `AutoModel.from_pretrained()` inspects `config.json` inside `--model_dir` to resolve the architecture class.
- **Weights Mapping:** Safetensors files are scanned via `safetensorsUtils` (`[cpp/common/safetensorsUtils.cpp:44-59]()`) to map weights directly into model layers.
- **Quantization Compatibility:** Works seamlessly with quantized weights produced by `tensorrt-edgellm-quantize-llm`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23](), [cpp/common/safetensorsUtils.cpp:44-59]()

---

## Supported Model Architectures

The export tool supports text-only LLMs and vision-language models (VLMs), mapping each family to specific loader registrations.

### Architecture Code Entity Mapping

"Supported Architectures Code Entity Mapping"
```mermaid
graph TD
    subgraph "ModelFamily"
        LLAMA["Llama Models"]
        QWEN["Qwen Models"]
        VLM["Vision-Language Models"]
    end
    
    subgraph "CodeEntities"
        LLAMA_REG["AutoModel.register_model<br/>LlamaForCausalLM"]
        QWEN_REG["AutoModel.register_model<br/>Qwen2ForCausalLM"]
        VLM_REG["AutoModel.register_model<br/>Qwen2VLForConditionalGeneration"]
        BUILD_UTILS["builderUtils<br/>cpp/builder/builderUtils.cpp:52-131"]
    end
    
    LLAMA --> LLAMA_REG
    QWEN --> QWEN_REG
    VLM --> VLM_REG
    LLAMA_REG --> BUILD_UTILS
    QWEN_REG --> BUILD_UTILS
    VLM_REG --> BUILD_UTILS
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23](), [cpp/builder/builderUtils.cpp:52-131]()

---

## Torch Custom Operators for TensorRT Plugins

A key architectural feature of the export pipeline is the use of torch custom operators to bridge PyTorch models and TensorRT custom layers.

### AttentionPlugin Custom Operator

The export process registers the `AttentionPlugin` as a torch custom operator, allowing it to be embedded directly in the ONNX graph during `torch.onnx.export()`.

### Code to Graph Mapping
"Torch Custom Op to ONNX Node Mapping"
```mermaid
graph TB
    subgraph "PyTorch Model"
        ATTN_LAYER["Attention Layer<br/>(torch.nn.Module)"]
    end
    
    subgraph "Export Process"
        CUSTOM_OP["Register Torch Custom Op<br/>(@torch.library.custom_op)"]
        ONNX_EXPORT["torch.onnx.export()"]
    end
    
    subgraph "ONNX Graph"
        CUSTOM_NODE["Custom Node<br/>(domain: trt.plugins)"]
        PLUGIN_ATTRS["Plugin Attributes<br/>(num_heads, head_size, etc.)"]
    end
    
    subgraph "TensorRT Engine Building"
        PLUGIN_REGISTRY["Plugin Registry<br/>(NvInfer_edgellm_plugin)"]
        ATTN_PLUGIN["AttentionPlugin<br/>(C++ implementation)"]
    end
    
    ATTN_LAYER --> CUSTOM_OP
    CUSTOM_OP --> ONNX_EXPORT
    ONNX_EXPORT --> CUSTOM_NODE
    CUSTOM_NODE --> PLUGIN_ATTRS
    PLUGIN_ATTRS --> PLUGIN_REGISTRY
    PLUGIN_REGISTRY --> ATTN_PLUGIN
```

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

---

## Technical Implementation Details

### Precision and Data Types
The export pipeline supports various data types for model weights and activations. These are mapped between safetensors strings and TensorRT `nvinfer1::DataType` during the export and loading process.

| Safetensors String | TensorRT DataType | File Mapping |
|--------------------|-------------------|--------------|
| `F32` | `kFLOAT` | [cpp/common/safetensorsUtils.cpp:48]() |
| `F16` | `kHALF` | [cpp/common/safetensorsUtils.cpp:49]() |
| `BF16` | `kBF16` | [cpp/common/safetensorsUtils.cpp:50]() |
| `F8_E4M3` | `kFP8` | [cpp/common/safetensorsUtils.cpp:56]() |
| `I32` | `kINT32` | [cpp/common/safetensorsUtils.cpp:54]() |

### Optimization Profile Configuration
During the export and subsequent build, optimization profiles are validated to ensure that `min <= opt <= max` for all dimensions. This is enforced by `checkOptimizationProfileDims` [cpp/builder/builderUtils.cpp:112-131]().

### Compile Workarounds
The builder utility `applyCompileWorkarounds` [cpp/builder/builderUtils.cpp:52-86]() applies specific environment flags to the TensorRT compiler to avoid miscompilations in specific compiler versions (e.g., TRT 10.13/10.14 dual-GEMM fusion) [cpp/builder/builderUtils.cpp:60-62]().

Sources: [cpp/common/safetensorsUtils.cpp:44-59](), [cpp/builder/builderUtils.cpp:52-131]()

---

## File Handling and Artifact Management

During export, specific artifacts (tokenizer files, config files) must be moved from the source directory to the export directory. This is handled by the `trt_edgellm::file_io` namespace.

### File Copy Implementation
The utility function `copyFile` [cpp/common/fileUtils.cpp:29-62]() ensures that artifacts are correctly placed for the subsequent C++ builder. It includes checks for path equivalence [cpp/common/fileUtils.cpp:40-43]() and uses `std::filesystem::copy_options::overwrite_existing` [cpp/common/fileUtils.cpp:46-47]() to handle updates.

Sources: [cpp/common/fileUtils.cpp:29-62](), [cpp/common/fileUtils.h:22-38]()

---

## Troubleshooting Export Issues

Common issues during ONNX export and their resolutions:

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Unsupported model architecture | Export fails with "model type not supported" | Verify model is in supported list |
| Missing quantization metadata | Export fails to detect quantization type | Ensure input directory contains output from `tensorrt-edgellm-quantize-llm` |
| ONNX version mismatch | Export succeeds but builder fails | Verify ONNX library version matches requirements |
| Out-of-memory during export | Process killed during large model export | Export on host with sufficient GPU memory |
| File IO Errors | "Error copying... - filesystem error" | Check disk space and permissions using `copyFile` logs [cpp/common/fileUtils.cpp:52-56]() |

### Debugging with Bug Report Template

When filing export-related issues, use the **Python Export Pipeline bug report template** [.github/ISSUE_TEMPLATE/2_bug_report_export.md:1-139](), which captures critical system information including:
- OS and CPU architecture [.github/ISSUE_TEMPLATE/2_bug_report_export.md:31-32]()
- GPU name and memory size [.github/ISSUE_TEMPLATE/2_bug_report_export.md:33-34]()
- Library versions (PyTorch, Transformers, ModelOpt, ONNX) [.github/ISSUE_TEMPLATE/2_bug_report_export.md:40-43]()
- Exact export command used [.github/ISSUE_TEMPLATE/2_bug_report_export.md:19-24]()

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:1-139](), [cpp/common/fileUtils.cpp:18-65](), [cpp/builder/builderUtils.cpp:52-86]()

---

