<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 6 CLI Tools · fetched 2026-11-18 -->

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [qwen_asr/__main__.py](qwen_asr/__main__.py)

</details>



## Purpose and Scope

This document provides an overview of the three command-line interface (CLI) tools provided by the `qwen-asr` package for interacting with Qwen3-ASR models. These tools serve different use cases: interactive web-based testing, real-time streaming transcription, and production API serving. 

For detailed usage instructions and configuration options for each tool, see:
- [Web Demo (qwen-asr-demo)](#6.1) - Interactive Gradio-based web interface
- [Streaming Demo (qwen-asr-demo-streaming)](#6.2) - Real-time Flask-based streaming demo
- [API Server (qwen-asr-serve)](#6.3) - Production vLLM server with OpenAI-compatible endpoints

For information about the underlying models and inference APIs, see [Core API](#4). For backend implementation details, see [Inference Backends](#5).

## Overview of CLI Tools

The `qwen-asr` package provides three CLI entry points, registered in [pyproject.toml:45-48]() under `[project.scripts]`:

| CLI Command | Module | Backend Support | Primary Use Case |
|-------------|--------|-----------------|------------------|
| `qwen-asr-demo` | `qwen_asr.cli.demo:main` | transformers, vLLM | Interactive testing and visualization |
| `qwen-asr-demo-streaming` | `qwen_asr.cli.demo_streaming:main` | vLLM only | Real-time streaming transcription demo |
| `qwen-asr-serve` | `qwen_asr.cli.serve:main` | vLLM only | Production API server deployment |

Each tool is implemented as a standalone Python module in the `qwen_asr/cli/` directory and provides a `main()` function that serves as the entry point. When the `qwen-asr` package is installed, these entry points are automatically registered as executable commands.

**Sources:** [pyproject.toml:45-48](), [qwen_asr/__main__.py:16-23](), [README.md:326-535]()

## CLI Tool Architecture

The following diagram illustrates how the three CLI tools relate to the underlying models and backends:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        DEMO["qwen-asr-demo<br/>(qwen_asr.cli.demo:main)"]
        STREAM["qwen-asr-demo-streaming<br/>(qwen_asr.cli.demo_streaming:main)"]
        SERVE["qwen-asr-serve<br/>(qwen_asr.cli.serve:main)"]
    end
    
    subgraph "UI Frameworks"
        GRADIO["Gradio<br/>Interactive Web UI"]
        FLASK["Flask<br/>HTTP Streaming Server"]
        VLLM_SERVE["vllm serve<br/>OpenAI API Server"]
    end
    
    subgraph "Model Initialization"
        TF_INIT["Qwen3ASRModel.from_pretrained()"]
        VLLM_INIT["Qwen3ASRModel.LLM()"]
        VLLM_CMD["vllm serve command"]
    end
    
    subgraph "Core Models"
        ASR["Qwen3ASRModel<br/>ASR Inference"]
        FA["Qwen3ForcedAligner<br/>Timestamp Generation"]
    end
    
    DEMO -->|"--backend transformers"| GRADIO
    DEMO -->|"--backend vllm"| GRADIO
    STREAM --> FLASK
    SERVE --> VLLM_SERVE
    
    GRADIO -->|transformers backend| TF_INIT
    GRADIO -->|vllm backend| VLLM_INIT
    FLASK --> VLLM_INIT
    VLLM_SERVE --> VLLM_CMD
    
    TF_INIT --> ASR
    VLLM_INIT --> ASR
    VLLM_CMD --> ASR
    
    ASR -->|optional| FA
    
    TF_INIT -.->|optional| FA
    VLLM_INIT -.->|optional| FA
```

**Sources:** [pyproject.toml:45-48](), [README.md:326-535]()

## Entry Point Registration

The CLI tools are registered as console script entry points during package installation. The registration mechanism is defined in [pyproject.toml:45-48]():

```
[project.scripts]
qwen-asr-demo = "qwen_asr.cli.demo:main"
qwen-asr-demo-streaming = "qwen_asr.cli.demo_streaming:main"
qwen-asr-serve = "qwen_asr.cli.serve:main"
```

When the package is installed via `pip install qwen-asr`, these entry points become executable commands in the Python environment's `bin/` directory. Users can then invoke the tools directly from the command line:

```bash
qwen-asr-demo --help
qwen-asr-demo-streaming --help
qwen-asr-serve --help
```

The package also provides a [qwen_asr/__main__.py]() module that can be executed with `python -m qwen_asr`, which prints usage information about the available CLI commands but does not launch any specific tool.

**Sources:** [pyproject.toml:45-48](), [qwen_asr/__main__.py:16-23]()

## Common Configuration Patterns

All three CLI tools share common configuration patterns for model loading and GPU management:

### Model Checkpoint Selection

All tools accept model checkpoint paths as command-line arguments:
- `--asr-checkpoint` or `--asr-model-path`: Path or Hugging Face model ID for the ASR model
- `--aligner-checkpoint`: Optional path for the ForcedAligner model (enables timestamp generation)

The tools support both Hugging Face model IDs (e.g., `Qwen/Qwen3-ASR-1.7B`) and local paths. Models are downloaded automatically from Hugging Face or ModelScope if not already cached locally.

### GPU Device Selection

GPU device selection differs between backends:

| Backend | Device Selection Method | Example |
|---------|-------------------------|---------|
| transformers | `device_map` parameter | `--backend-kwargs '{"device_map":"cuda:0"}'` |
| vLLM | `CUDA_VISIBLE_DEVICES` environment variable | `--cuda-visible-devices 0` |

The `qwen-asr-demo` and `qwen-asr-demo-streaming` tools provide a `--cuda-visible-devices` argument that sets the `CUDA_VISIBLE_DEVICES` environment variable before initializing the model. This ensures consistent GPU selection across both backends.

### Backend-Specific Parameters

Backend initialization parameters are passed via JSON-formatted strings:
- `--backend-kwargs`: JSON dict for ASR model initialization
- `--aligner-kwargs`: JSON dict for ForcedAligner initialization

For example:
```bash
--backend-kwargs '{"dtype":"bfloat16","max_inference_batch_size":8}'
--aligner-kwargs '{"device_map":"cuda:0","dtype":"bfloat16"}'
```

**Sources:** [README.md:326-432]()

## Tool Selection Guide

The following decision tree helps select the appropriate CLI tool for different scenarios:

```mermaid
graph TD
    START["Choose CLI Tool"]
    
    Q1{"Need production<br/>API server?"}
    Q2{"Need real-time<br/>streaming?"}
    Q3{"Need interactive<br/>UI with features?"}
    Q4{"Need timestamp<br/>visualization?"}
    
    SERVE["qwen-asr-serve<br/>OpenAI-compatible API<br/>High throughput"]
    STREAM["qwen-asr-demo-streaming<br/>Real-time transcription<br/>Adjustable chunk sizes"]
    DEMO_FULL["qwen-asr-demo<br/>Full-featured web UI<br/>Batch processing<br/>Timestamp visualization"]
    DEMO_SIMPLE["qwen-asr-demo<br/>Simple web UI<br/>Quick testing"]
    
    START --> Q1
    Q1 -->|Yes| SERVE
    Q1 -->|No| Q2
    Q2 -->|Yes| STREAM
    Q2 -->|No| Q3
    Q3 -->|Yes| Q4
    Q3 -->|No| DEMO_SIMPLE
    Q4 -->|Yes| DEMO_FULL
    Q4 -->|No| DEMO_SIMPLE
```

**Use Case Comparison:**

| Feature | qwen-asr-demo | qwen-asr-demo-streaming | qwen-asr-serve |
|---------|---------------|-------------------------|----------------|
| **UI Type** | Gradio Web Interface | Flask HTML5 Interface | REST API (No UI) |
| **Backend Support** | transformers, vLLM | vLLM only | vLLM only |
| **Batch Processing** | ✓ | ✗ | ✓ (via API) |
| **Real-time Streaming** | ✗ | ✓ | ✗ |
| **Timestamp Visualization** | ✓ | ✗ | ✗ |
| **Language Selection** | ✓ | Auto-detect only | ✓ (via API) |
| **Microphone Input** | ✓ | ✓ | ✗ (client-side) |
| **File Upload** | ✓ | ✗ | ✗ (send via API) |
| **OpenAI Compatibility** | ✗ | ✗ | ✓ |
| **Production Ready** | Development/Demo | Development/Demo | Production |

**Sources:** [README.md:326-535]()

## Installation and Verification

After installing the `qwen-asr` package, verify that the CLI tools are available:

```bash
# Check if commands are registered
which qwen-asr-demo
which qwen-asr-demo-streaming
which qwen-asr-serve

# Display help for each tool
qwen-asr-demo --help
qwen-asr-demo-streaming --help
qwen-asr-serve --help
```

The `qwen-asr-demo` tool requires only the base `qwen-asr` package installation. The `qwen-asr-demo-streaming` and `qwen-asr-serve` tools require vLLM support, which must be installed via:

```bash
pip install -U qwen-asr[vllm]
```

**Sources:** [README.md:97-142](), [pyproject.toml:36-39]()

## Package Entry Point

When the `qwen-asr` package is executed as a module (`python -m qwen_asr`), it prints a simple help message listing the available CLI commands. This is implemented in [qwen_asr/__main__.py:16-23]():

```python
def main():
    print(
        "qwen_asr package.\n"
        "Use CLI entrypoints:\n"
        "  - qwen-asr-demo\n"
        "  - qwen-asr-demo-streaming\n"
        "  - qwen-asr-serve\n"
    )
```

This provides a quick reference for users who may have forgotten the exact command names after installation.

**Sources:** [qwen_asr/__main__.py:16-23]()

## Next Steps

For detailed documentation on each CLI tool, including command-line arguments, configuration examples, and usage patterns, refer to the following pages:

- [Web Demo (qwen-asr-demo)](#6.1) - Comprehensive guide to the Gradio-based interactive demo
- [Streaming Demo (qwen-asr-demo-streaming)](#6.2) - Real-time streaming transcription setup and configuration
- [API Server (qwen-asr-serve)](#6.3) - Production API server deployment and OpenAI-compatible endpoints

---

