<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 12 API and Usage Examples · fetched 2026-11-22 -->

# API and Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [doc/en/balance-serve.md](doc/en/balance-serve.md)
- [doc/en/fp8_kernel.md](doc/en/fp8_kernel.md)
- [doc/en/install.md](doc/en/install.md)
- [doc/en/llama4.md](doc/en/llama4.md)
- [doc/zh/DeepseekR1_V3_tutorial_zh.md](doc/zh/DeepseekR1_V3_tutorial_zh.md)
- [kt-kernel/CMakeLists.txt](kt-kernel/CMakeLists.txt)
- [kt-kernel/README.md](kt-kernel/README.md)
- [kt-kernel/README_zh.md](kt-kernel/README_zh.md)
- [kt-kernel/install.sh](kt-kernel/install.sh)
- [kt-kernel/setup.py](kt-kernel/setup.py)

</details>



This page provides practical examples demonstrating common use cases for KTransformers. It covers both basic testing scenarios and production deployment patterns, with concrete command-line examples and configuration guidance.

For detailed step-by-step tutorials on specific deployment scenarios, see:
- Running production inference servers: [Running Inference Server](#12.1)
- Fine-Tuning Models: [Fine-Tuning Models](#12.2)
- Python API usage: [Python API Usage](#12.3)
- OpenAI API Integration: [OpenAI API Integration](#12.4)

For installation instructions, see [Installation](#2.1). For model-specific deployment guides, see [Model Deployment Guides](#9).

---

## Quick Start Examples

### Basic Local Chat

The simplest way to test KTransformers is using the `local_chat.py` script for single-turn inference:

```bash
# Download model weights (example with DeepSeek-V2-Lite)
mkdir DeepSeek-V2-Lite-Chat-GGUF
cd DeepSeek-V2-Lite-Chat-GGUF
wget https://huggingface.co/mradermacher/DeepSeek-V2-Lite-GGUF/resolve/main/DeepSeek-V2-Lite.Q4_K_M.gguf
cd ..

# Run local chat
python -m ktransformers.local_chat \
  --model_path deepseek-ai/DeepSeek-V2-Lite-Chat \
  --gguf_path ./DeepSeek-V2-Lite-Chat-GGUF \
  --cpu_infer 10 \
  --max_new_tokens 1000
```

**Key Parameters:**
- `--model_path`: Hugging Face model name or local path (only config files needed, not `.safetensors`) [doc/en/install.md:164-165]()
- `--gguf_path`: Directory containing quantized GGUF weight files [doc/en/install.md:168-170]()
- `--cpu_infer`: Number of CPU workers for expert inference (typically total cores - 2) [doc/en/install.md:172-172]()
- `--max_new_tokens`: Maximum tokens to generate per request [doc/en/install.md:171-171]()

**Sources:** [doc/en/install.md:134-172]()

---

### Production Server Deployment

For production workloads with OpenAI-compatible API using the `balance_serve` backend:

```bash
python ktransformers/server/main.py \
  --model_path /path/to/DeepSeek-V3 \
  --gguf_path /path/to/DeepSeek-V3-GGUF \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-serve.yaml \
  --port 10002 \
  --cpu_infer 62 \
  --chunk_size 256 \
  --max_new_tokens 1024 \
  --max_batch_size 4 \
  --cache_lens 32768 \
  --backend_type balance_serve \
  --force_think
```

**Key Parameters:**
- `--optimize_config_path`: YAML rules defining layer placement and operator injection [doc/en/balance-serve.md:118-118]()
- `--chunk_size`: Maximum tokens processed per engine iteration (for chunked prefill) [doc/en/balance-serve.md:132-132]()
- `--cache_lens`: Total KV cache pool size shared across all concurrent requests [doc/en/balance-serve.md:130-130]()
- `--max_batch_size`: Maximum concurrent requests processed simultaneously [doc/en/balance-serve.md:131-131]()
- `--backend_type`: Use `balance_serve` for multi-concurrency (v0.2.4+) or `ktransformers` for single-request [doc/en/balance-serve.md:134-134]()
- `--force_think`: Force responding with the reasoning tag for DeepSeek-R1 [doc/en/balance-serve.md:137-137]()

**Sources:** [doc/en/balance-serve.md:113-138](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:133-152]()

---

### Code-Level Entry Point Diagram

**Title: From Command Line to Kernel Execution**

```mermaid
graph LR
    subgraph "CLI_Layer"
        cmd1["python -m ktransformers.local_chat"]
        cmd2["python ktransformers/server/main.py"]
        cmd3["kt chat / kt bench / kt quant"]
    end
    
    subgraph "Python_Entry_Functions"
        lc_main["local_chat.py:main()<br/>ArgumentParser"]
        srv_main["server/main.py:main()<br/>uvicorn.run()"]
        cli_main["kt_cli/cli.py<br/>click commands"]
    end
    
    subgraph "Core_Classes"
        ktmoe["KTMoEWrapper<br/>operators/experts.py"]
        cpuinfer["CPUInfer<br/>Python binding to C++"]
        optimize["OptimizeContext<br/>optimize/optimize.py"]
    end
    
    subgraph "C++_Kernel_Layer"
        ext_cpp["kt_kernel_ext.cpython*.so<br/>pybind11 module"]
        moe_impl["AMX_*_MOE_TP<br/>csrc/moe/*.cpp"]
        worker["WorkerPool<br/>csrc/cpu_backend/worker_pool.cpp"]
    end
    
    cmd1 --> lc_main
    cmd2 --> srv_main
    cmd3 --> cli_main
    
    lc_main --> ktmoe
    srv_main --> optimize
    cli_main --> ktmoe
    
    ktmoe --> cpuinfer
    optimize --> ktmoe
    
    cpuinfer --> ext_cpp
    ext_cpp --> moe_impl
    ext_cpp --> worker
```

**Sources:** [doc/en/install.md:134-294](), [doc/en/balance-serve.md:113-157](), [kt-kernel/README.md:35-37]()

---

## Model-Specific Examples

### DeepSeek-R1 / V3 (671B Parameters)

**Single-Socket Configuration (382GB RAM, 14GB VRAM):**
Requires `USE_BALANCE_SERVE=1` during installation [doc/en/install.md:119-119](). Use `--cpu_infer 33` and `numactl -N 1 -m 1` to avoid cross-NUMA data transfer [doc/zh/DeepseekR1_V3_tutorial_zh.md:151-165]().

**Dual-Socket Configuration (1TB RAM, 14GB VRAM):**
Requires `USE_NUMA=1` and `USE_BALANCE_SERVE=1` during installation [doc/en/install.md:124-124](). Use `--cpu_infer 65` [doc/zh/DeepseekR1_V3_tutorial_zh.md:181-185]().

**Sources:** [doc/en/balance-serve.md:107-138](), [doc/zh/DeepseekR1_V3_tutorial_zh.md:156-183]()

---

### LLaMA 4 (Experimental - support-llama4 branch)

LLaMA 4 support targets the Meta LLaMA 4 Scout (17B-16E) and Maverick (17B-128E) models [doc/en/llama4.md:5-15]().

```bash
# Clone support branch and install
git checkout support-llama4
USE_BALANCE_SERVE=1 bash ./install.sh

# Use custom config (required)
cp doc/en/scout_config.json <model_path>/config.json

# Launch server
python ktransformers/server/main.py \
  --model_path ./Llama-4-Scout-17B-16E-Instruct \
  --gguf_path ./Llama-4-Scout-17B-16E-GGUF \
  --optimize_config_path ktransformers/optimize/optimize_rules/Llama4-serve.yaml \
  --backend_type balance_serve
```

**Resources:**
- Scout (16 Experts): ~65GB RAM, 10GB VRAM [doc/en/llama4.md:30-30]().
- Maverick (128 Experts): ~270GB RAM, 12GB VRAM [doc/en/llama4.md:30-30]().

**Sources:** [doc/en/llama4.md:34-118]()

---

## Deployment Workflow Diagram

**Title: Complete Deployment Pipeline from Setup to Inference**

```mermaid
graph TB
    subgraph "Preparation_Phase"
        download_config["Download/Clone Model Config<br/>GIT_LFS_SKIP_SMUDGE=1 git clone"]
        download_gguf["Download GGUF Weights<br/>Hugging Face GGUF repos"]
        convert_weights["Optional: Convert Weights<br/>convert_cpu_weights.py<br/>merge_safetensor_gguf.py"]
        select_yaml["Select Optimization Rules<br/>optimize_rules/*.yaml"]
    end
    
    subgraph "Installation_Phase"
        check_deps["Check Dependencies<br/>CUDA 12.1+, gcc 11+<br/>cmake 3.25+"]
        install_kt["Build KTransformers<br/>install.sh or<br/>USE_BALANCE_SERVE=1 install.sh"]
        verify_build["Verify Installation<br/>kt version<br/>kt doctor"]
    end
    
    subgraph "Launch_Phase"
        choose_mode{"Choose Mode"}
        test_mode["Testing Mode<br/>ktransformers/local_chat.py<br/>Single-turn inference"]
        serve_mode["Production Mode<br/>ktransformers/server/main.py<br/>OpenAI API server"]
    end
    
    subgraph "Execution_Phase"
        interactive["Interactive CLI<br/>Input prompts directly"]
        http_server["HTTP Server<br/>POST /v1/chat/completions<br/>curl or OpenAI client"]
    end
    
    subgraph "Monitoring_Phase"
        check_perf["Monitor Performance<br/>nvidia-smi, htop<br/>API latency metrics"]
        tune_params["Tune Parameters<br/>--cpu_infer, --chunk_size<br/>--max_batch_size"]
    end
    
    download_config --> install_kt
    download_gguf --> install_kt
    convert_weights --> download_gguf
    select_yaml --> install_kt
    
    check_deps --> install_kt
    install_kt --> verify_build
    
    verify_build --> choose_mode
    choose_mode -->|"Quick Test"| test_mode
    choose_mode -->|"Production"| serve_mode
    
    test_mode --> interactive
    serve_mode --> http_server
    
    interactive --> check_perf
    http_server --> check_perf
    
    check_perf --> tune_params
    tune_params -.->|"Re-launch"| choose_mode
```

**Sources:** [doc/en/install.md:12-294](), [doc/en/balance-serve.md:44-157]()

---

## Advanced Examples

### FP8 Hybrid Quantization (DeepSeek-V3/R1)

Use FP8 precision for Attention/Shared-Experts and GGML for Experts to balance performance and memory (~19GB VRAM) [doc/en/fp8_kernel.md:4-15]().

```bash
# Merge local weights
python merge_tensors/merge_safetensor_gguf.py \
  --safetensor_path <fp8_safetensor_path> \
  --gguf_path <gguf_folder_path> \
  --output_path <merged_output_path>

# Launch local_chat with hybrid rules
python ktransformers/local_chat.py \
  --model_path deepseek-ai/DeepSeek-V3 \
  --gguf_path <merged_weights_folder> \
  --optimize_config_path ktransformers/optimize/optimize_rules/DeepSeek-V3-Chat-fp8-linear-ggml-experts.yaml
```

**Sources:** [doc/en/fp8_kernel.md:1-76]()

---

### SGLang Integration with kt-kernel

KT-Kernel can be integrated into SGLang for high-performance production serving using specific `--kt-*` parameters [kt-kernel/README.md:12-15]().

```bash
python -m sglang.launch_server \
  --model /path/to/model \
  --kt-method AMXINT8 \
  --kt-weight-path /path/to/cpu-weights \
  --kt-cpuinfer 64 \
  --kt-threadpool-count 2 \
  --kt-num-gpu-experts 32 \
  --kt-max-deferred-experts-per-token 2
```

**Key Integration Parameters:**
- `--kt-method`: Backend type (`AMXINT4`, `AMXINT8`, or `LLAMAFILE`) [kt-kernel/README_zh.md:172-172]().
- `--kt-weight-path`: Path to converted CPU experts [kt-kernel/README_zh.md:173-173]().
- `--kt-cpuinfer`: Number of CPU inference threads [kt-kernel/README_zh.md:174-174]().
- `--kt-num-gpu-experts`: Number of experts kept on GPU [kt-kernel/README_zh.md:176-176]().

**Sources:** [kt-kernel/README.md:12-18](), [kt-kernel/README_zh.md:110-191]()

---

## Troubleshooting Common Issues

- **DeepSeek-R1 No Thinking**: Use `--force_think` to prevent the model from skipping reasoning steps [doc/zh/DeepseekR1_V3_tutorial_zh.md:152-152]().
- **CUDA OOM on Long Context**: Adjust `--cache_lens` and `--chunk_size`. Chunked prefill helps manage memory overhead [doc/en/balance-serve.md:120-133]().
- **CPU Variant Selection**: Use `KT_KERNEL_CPU_VARIANT` to override automatic detection (e.g., `export KT_KERNEL_CPU_VARIANT=avx2`) [kt-kernel/README.md:141-143]().
- **Build Failures**: Ensure `libhwloc-dev` and `pkg-config` are installed [kt-kernel/README.md:23-23]().

**Sources:** [doc/en/balance-serve.md:113-138](), [kt-kernel/README.md:21-24](), [kt-kernel/README.md:140-149]()

---

