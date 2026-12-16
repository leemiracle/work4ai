<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/BitNet · page 3 Running Inference · fetched 2026-11-19 -->

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_inference.py](run_inference.py)

</details>



This page provides a high-level map of BitNet.cpp inference workflows and deployment options. The `run_inference.py` entry point launches the built `llama-cli` binary for prompt-based generation, while the project also describes CPU and GPU inference paths. For model preparation and quantization, see [Model Preparation](#2.2). [run_inference.py:16-36](), [README.md:50-54]()

## Prerequisites

Inference through `run_inference.py` expects a built `llama-cli` binary and a model file supplied with `-m`; the script’s default model path is a GGUF file. For build and model-preparation steps, see [Installation and Build](#2.1) and [Model Preparation](#2.2). [run_inference.py:16-33](), [run_inference.py:45-53]()

Sources: [run_inference.py:16-33](), [run_inference.py:45-53]()

## Inference Execution Architecture

The following diagram connects the user-facing inference workflow to the concrete script and binary names used by the codebase. The CLI path is shown directly; other modes are linked to their dedicated child pages.

**Diagram: Inference entry points and code entities**

```mermaid
flowchart LR
    User["User prompt and options"] --> Run["run_inference.py"]
    Run -->|"subprocess.run"| CLI["build/bin/llama-cli"]
    CLI --> Model["GGUF model file"]
    CLI --> Output["Generated text"]
    Server["Server deployment details"] --> ServerPage["Server Deployment child page"]
    Bench["Benchmarking details"] --> BenchPage["Benchmarking Performance child page"]
    GPU["GPU inference details"] --> GPUPage["GPU Inference (Experimental) child page"]
```

`run_inference.py` builds a command for `llama-cli` using the selected model, prompt, token count, thread count, context size, and temperature; it adds conversation mode when requested. [run_inference.py:16-36]()

Sources: [run_inference.py:16-36]()

## Inference Workflow

At a high level, the CLI workflow takes a model path and prompt, passes generation settings to `llama-cli`, and returns generated text. The Python wrapper selects a platform-specific path for the executable and invokes it using `subprocess.run`. [run_inference.py:8-14](), [run_inference.py:16-36]()

**Diagram: CLI request mapped to script arguments**

```mermaid
flowchart LR
    Prompt["User prompt"] --> ArgPrompt["-p / --prompt"]
    ModelFile["GGUF model file"] --> ArgModel["-m / --model"]
    Generation["Generation settings"] --> ArgSettings["-n -t -c --temp"]
    ArgPrompt --> Wrapper["run_inference()"]
    ArgModel --> Wrapper
    ArgSettings --> Wrapper
    Wrapper --> Binary["build/bin/llama-cli"]
    Binary --> Result["Generated text"]
```

Sources: [run_inference.py:16-36](), [run_inference.py:45-53]()

## Inference Modes

BitNet.cpp documents CPU and GPU inference as deployment paths. This page also links to child pages for CLI interaction, server deployment, benchmarking, and embedding-model inference; those pages provide the mode-specific details. [README.md:50-54]()

| Mode | Entry point or focus | Details |
|---|---|---|
| Interactive CLI | `run_inference.py` → `llama-cli` | See [Interactive CLI Inference](#3.1). [run_inference.py:16-36]() |
| Server deployment | HTTP API deployment | See [Server Deployment](#3.2). |
| Benchmarking | Performance, quality, and energy measurement | See [Benchmarking Performance](#3.3). |
| GPU inference | Experimental GPU inference | See [GPU Inference (Experimental)](#3.4). [README.md:50-54]() |
| Embedding inference | BitNet embedding models and I2_S conversion | See [Embedding Model Inference](#3.5). [README.md:20-26]() |

Sources: [run_inference.py:16-36](), [README.md:20-26](), [README.md:50-54]()

### Interactive CLI Inference

`run_inference.py` invokes `llama-cli` with the model path, prompt, requested token count, thread count, context size, and temperature. The optional conversation flag enables chat mode. For argument semantics and interactive usage, see [Interactive CLI Inference](#3.1). [run_inference.py:24-36](), [run_inference.py:45-53]()

Sources: [run_inference.py:24-36](), [run_inference.py:45-53]()

### Server Deployment

Server deployment is documented separately as the HTTP API path. For the server launcher, configuration, and client integration, see [Server Deployment](#3.2).

Sources: [README.md:50-54]()

### Benchmarking Performance

Benchmarking is covered separately from interactive generation so that throughput, quality, and energy-measurement workflows can be described in detail. For the available tools and how to interpret measurements, see [Benchmarking Performance](#3.3).

Sources: [README.md:50-54]()

### GPU Inference (Experimental)

BitNet.cpp describes inference on both CPU and GPU, with the GPU path identified as an available capability. For CUDA setup, checkpoint conversion, generation, and performance details, see [GPU Inference (Experimental)](#3.4). [README.md:50-54]()

Sources: [README.md:50-54]()

### Embedding Model Inference

BitNet embedding models include `BitNet-embedding-0.6B` and `BitNet-embedding-270M`. The project announcement describes I2_S conversion support and CPU prefill performance; the conversion and inference workflow is covered in [Embedding Model Inference](#3.5). [README.md:20-26]()

Sources: [README.md:20-26]()

## Common CLI Parameters

The wrapper exposes the following primary arguments. For complete CLI guidance and usage considerations, see [Interactive CLI Inference](#3.1). [run_inference.py:45-53]()

| Argument | Default | Purpose |
|---|---:|---|
| `-m`, `--model` | `models/bitnet_b1_58-3B/ggml-model-i2_s.gguf` | Model file path |
| `-p`, `--prompt` | Required | Prompt text |
| `-n`, `--n-predict` | `128` | Number of tokens to generate |
| `-t`, `--threads` | `2` | Thread count |
| `-c`, `--ctx-size` | `2048` | Prompt context size |
| `-temp`, `--temperature` | `0.8` | Sampling temperature |
| `-cnv`, `--conversation` | Disabled | Enable conversation mode |

Sources: [run_inference.py:45-53]()

## Platform-Specific Considerations

`run_inference.py` selects `build/bin/llama-cli` on non-Windows systems. On Windows, it first checks `build/bin/Release/llama-cli.exe` and falls back to `build/bin/llama-cli`. [run_inference.py:16-23]()

Sources: [run_inference.py:16-23]()

## Error Handling

The wrapper runs the command with `subprocess.run(..., check=True)`. If the process exits unsuccessfully, `run_command()` prints an error message and exits with status 1. [run_inference.py:8-14]()

Sources: [run_inference.py:8-14]()

## Signal Handling

The CLI wrapper registers a handler for `SIGINT`; on Ctrl+C, it prints a message and exits. [run_inference.py:38-44]()

Sources: [run_inference.py:38-44]()

---

