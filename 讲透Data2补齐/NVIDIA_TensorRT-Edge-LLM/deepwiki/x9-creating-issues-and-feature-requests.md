<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Creating Issues and Feature Requests · fetched 2026-11-22 -->

# Creating Issues and Feature Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md](.github/ISSUE_TEMPLATE/1_bug_report_runtime.md)
- [.github/ISSUE_TEMPLATE/2_bug_report_export.md](.github/ISSUE_TEMPLATE/2_bug_report_export.md)
- [.github/ISSUE_TEMPLATE/3_feature_request.md](.github/ISSUE_TEMPLATE/3_feature_request.md)

</details>



## Purpose and Scope

This page documents the structured process of creating issues and feature requests in the TensorRT-Edge-LLM project. The repository uses specialized GitHub issue templates to ensure that bug reports and feature requests capture precise technical metadata, environment parameters, and minimal reproduction steps required for maintainers to diagnose, triage, and resolve problems effectively.

TensorRT-Edge-LLM provides three distinct issue templates tailored to specific runtime and build environments. For details on how issues transition into code changes, see [Pull Request Process]().

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:1-147](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:1-139](), [.github/ISSUE_TEMPLATE/3_feature_request.md:1-18]()

---

## Issue Template Overview

The repository provides three specialized issue templates mapped to different functional layers and execution hosts:

```mermaid
graph TB
    subgraph "Issue_Types"
        RUNTIME["Bug Report: C++ Runtime<br/>Label: bug, runtime"]
        EXPORT["Bug Report: Python Export Pipeline<br/>Label: bug, export"]
        FEATURE["Feature Request<br/>Label: feature request"]
    end
    
    subgraph "Target_Codebase_Entities"
        CPP_LIBS["edgellmCore / edgellmBuilder / edgellmKernels"]
        PLUGIN["AttentionPlugin / NvInfer_edgellm_plugin"]
        EXECUTABLES["llm_build / llm_inference"]
        PYTHON_TOOLS["tensorrt-edgellm-quantize-llm / tensorrt-edgellm-export-llm"]
    end
    
    subgraph "Execution_Environments"
        EDGE["Edge Hardware<br/>Jetson Thor / DRIVE Thor<br/>aarch64 + GPU"]
        HOST["x86-64 Host<br/>PyTorch / ModelOpt / ONNX"]
    end
    
    RUNTIME --> CPP_LIBS
    RUNTIME --> PLUGIN
    RUNTIME --> EXECUTABLES
    RUNTIME --> EDGE
    
    EXPORT --> PYTHON_TOOLS
    EXPORT --> HOST
    
    FEATURE --> CPP_LIBS
    FEATURE --> PYTHON_TOOLS
```

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:2-7](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:2-7](), [.github/ISSUE_TEMPLATE/3_feature_request.md:2-7]()

---

## Bug Report: C++ Runtime

The C++ Runtime template (`.github/ISSUE_TEMPLATE/1_bug_report_runtime.md`) addresses issues occurring during engine building (`llm_build`) and inference execution (`llm_inference`) on target edge platforms.

### Required Fields and Data Flow

| Template Section | Target Information | Purpose |
|------------------|-------------------|---------|
| **Describe the bug** | Impact level, error description, stack traces | Triage and severity assignment |
| **Steps/Code to reproduce** | Minimal shell commands or code snippets | Local replication |
| **Build configuration** | Exact `cmake` invocation flags | Identifies compilation settings |
| **Runtime command** | Invocation of `llm_build` or `llm_inference` | Reproduces execution behavior |
| **Expected behavior** | Target outcome vs actual outcome | Defines defect boundaries |
| **System information** | Platform, JetPack/DRIVE OS release, compute capability | Environment scoping |

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:9-48]()

### Automated System Information Collection Script

The runtime template embeds a diagnostic Python snippet that inspects the host environment using subprocess queries:

```mermaid
graph TD
    subgraph "Runtime_Diagnostic_Script"
        SCRIPT["System Info Collector<br/>.github/ISSUE_TEMPLATE/1_bug_report_runtime.md"]
    end
    
    subgraph "Inspection_Functions"
        CUDA_FN["get_cuda_version()<br/>nvcc --version"]
        TRT_FN["get_tensorrt_version()<br/>dpkg -l | grep tensorrt"]
        GCC_FN["get_gcc_version()<br/>gcc --version"]
        GPU_FN["get_gpu_compute_capability()<br/>nvidia-smi"]
        MEM_FN["get_total_memory()<br/>free -h"]
    end
    
    SCRIPT --> CUDA_FN
    SCRIPT --> TRT_FN
    SCRIPT --> GCC_FN
    SCRIPT --> GPU_FN
    SCRIPT --> MEM_FN
```

- `get_cuda_version()`: Executes `nvcc --version` and extracts release strings via regex `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:59-66]()`.
- `get_tensorrt_version()`: Queries package lists via `dpkg -l | grep tensorrt` `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:69-76]()`.
- `get_gcc_version()`: Invokes `gcc --version` `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:79-86]()`.
- `get_gpu_compute_capability()`: Queries `nvidia-smi --query-gpu=compute_cap` to determine SM architectures (e.g., SM110 for Jetson Thor) `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:89-101]()`.

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:50-147]()

---

## Bug Report: Python Export Pipeline

The Python Export Pipeline template (`.github/ISSUE_TEMPLATE/2_bug_report_export.md`) handles issues related to model quantization (`tensorrt-edgellm-quantize-llm`) and ONNX translation (`tensorrt-edgellm-export-llm`) running on x86-64 host machines with discrete GPUs.

### Export Environment Collection Architecture

```mermaid
graph TD
    subgraph "Export_Template_Script"
        EXP_SCRIPT["System Info Collector<br/>.github/ISSUE_TEMPLATE/2_bug_report_export.md"]
    end
    
    subgraph "Host_Inspection"
        GPU_INFO["get_nvidia_gpu_info()<br/>nvidia-smi query"]
        PKG_VER["get_package_version()<br/>torch, transformers, modelopt, onnx"]
        TRT_EDGE_VER["get_tensorrt_edgellm_version()<br/>tensorrt_edgellm.__version__"]
        OS_REL["cat /etc/os-release"]
    end
    
    EXP_SCRIPT --> GPU_INFO
    EXP_SCRIPT --> PKG_VER
    EXP_SCRIPT --> TRT_EDGE_VER
    EXP_SCRIPT --> OS_REL
```

- `get_nvidia_gpu_info()`: Queries `nvidia-smi` for GPU names, total VRAM, and device counts `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:55-72]()`.
- `get_package_version(package)`: Dynamically inspects Python module version attributes `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:85-89]()`.
- `get_tensorrt_edgellm_version()`: Imports `tensorrt_edgellm` to record version metadata `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:92-97]()`.

Sources: [.github/ISSUE_TEMPLATE/2_bug_report_export.md:46-139]()

---

## Feature Requests

The feature request template (`.github/ISSUE_TEMPLATE/3_feature_request.md`) captures structured specifications for architectural extensions, custom kernels, new model families, or quantization schemes.

### Feature Structuring and Fields

```mermaid
graph LR
    subgraph "Feature_Request"
        DESC["Detailed Description<br/>Target capability & workflow"]
        TIME["Timeline & Priority<br/>Blocker / Should have / Nice to have"]
        ALTS["Alternatives Considered<br/>Workarounds or existing APIs"]
        TARGET["Target Hardware / Use Case<br/>Edge platform / modal constraints"]
    end
    
    DESC --> TIME
    TIME --> ALTS
    ALTS --> TARGET
```

Sources: [.github/ISSUE_TEMPLATE/3_feature_request.md:1-18]()

---

## Best Practices for Issue Creation

1. **Minimal Reproductions**: Isolate failures using minimal model configurations (e.g., small models such as Qwen3-0.6B) and provide exact CLI arguments (`tensorrt-edgellm-quantize-llm --model_dir Qwen/Qwen3-0.6B --quantization fp8`) `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:22-23]()`.
2. **Complete Logs**: Include full stack traces and error messages rather than truncated outputs `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:10]()`, `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:10]()`.
3. **Automatic Label Routing**: Issues opened via the templates automatically receive the appropriate GitHub labels for triage:
   - C++ Runtime bugs: `bug`, `runtime` `[.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:5]()`
   - Python Export bugs: `bug`, `export` `[.github/ISSUE_TEMPLATE/2_bug_report_export.md:5]()`
   - Feature requests: `feature request` `[.github/ISSUE_TEMPLATE/3_feature_request.md:5]()`

Sources: [.github/ISSUE_TEMPLATE/1_bug_report_runtime.md:5-14](), [.github/ISSUE_TEMPLATE/2_bug_report_export.md:5-24](), [.github/ISSUE_TEMPLATE/3_feature_request.md:5-18]()

---

