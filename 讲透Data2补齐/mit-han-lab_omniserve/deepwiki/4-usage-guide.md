<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/omniserve · page 4 Usage Guide · fetched 2026-11-22 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides comprehensive instructions for setting up and using OmniServe, a unified and efficient inference engine for large language models. OmniServe integrates QServe (efficient quantization) and LServe (unified sparse attention) to deliver optimal performance for both regular and long-context LLM serving. For details about the technical architecture, see [Architecture](#2).

## Installation

OmniServe requires proper environment setup with specific dependencies to achieve optimal performance. Follow these steps to install OmniServe:

### Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D1["Install FlashAttention-2"]
    C --> D2["Install Block-Sparse-Attention"]
    D1 --> E["Compile CUDA Kernels"]
    D2 --> E
    E --> F["Installation Complete"]
```

1. Clone the repository and navigate to the folder:
   ```bash
   git clone https://github.com/mit-han-lab/OmniServe
   cd OmniServe
   ```

2. Create and activate a conda environment:
   ```bash
   conda create -n OmniServe python=3.10 -y
   conda activate OmniServe
   pip install --upgrade pip  # enable PEP 660 support
   
   # Optional: install CUDA toolkit if not using built-in nvcc
   conda install -c nvidia cuda-toolkit -y
   
   # Install OmniServe package
   pip install -e .
   ```

3. Install FlashAttention-2:
   ```bash
   pip install flash-attn --no-build-isolation
   ```
   
   Verify installation by running `import flash_attn` in Python. If installation fails, download pre-built wheels from [the FlashAttention-2 releases page](https://github.com/Dao-AILab/flash-attention/releases/tag/v2.5.8).

4. Install Block-Sparse-Attention:
   
   Use pre-built wheels from [the Block-Sparse-Attention releases page](https://github.com/mit-han-lab/Block-Sparse-Attention/releases) or build from source:
   ```bash
   git clone https://github.com/mit-han-lab/Block-Sparse-Attention.git --recursive
   cd Block-Sparse-Attention
   pip install packaging ninja
   python setup.py install
   ```
   
   Verify installation by running `import block_sparse_attn` in Python.

5. Compile CUDA kernels for OmniServe:
   ```bash
   cd OmniServe  # Return to OmniServe directory
   pip install ninja  # If not already installed
   cd kernels
   python setup.py install
   ```

Sources: [README.md:43-111]()

## Model Zoo

OmniServe provides pre-quantized models ready for efficient inference. These models are optimized with QServe's W4A8KV4 quantization technique.

### Downloading Pre-quantized Models

To use OmniServe's model zoo, ensure you have `git-lfs` installed, then download your desired model. For example:

```bash
mkdir -p qserve_checkpoints && cd qserve_checkpoints
git clone https://huggingface.co/mit-han-lab/Llama-3-8B-Instruct-QServe
```

### Supported Models

The following models are available in the OmniServe model zoo:

| Models | W4A8-per-channel | W4A8-g128 |
|--------|------------------|-----------|
| Llama3 | ✅ 8B/70B | ✅ 8B/70B |
| Llama3-Instruct | ✅ 8B/70B | ✅ 8B/70B |
| Llama2 | ✅ 7B/13B/70B | ✅ 7B/13B/70B |
| Vicuna | ✅ 7B/13B/30B | ✅ 7B/13B/30B |
| Mistral | ✅ 7B | ✅ 7B |
| Yi | ✅ 34B | ✅ 34B |
| Qwen | ✅ 72B | ✅ 72B |

For high-end GPUs like A100, use W4A8-per-channel models. For inference-optimized GPUs like L40S, use W4A8-g128 models.

### Creating Custom Quantized Models

If you want to create your own quantized model:

1. Use [DeepCompressor Library](https://github.com/mit-han-lab/deepcompressor/tree/lmquant-v0.0.0-deprecated) to run QoQ quantization and generate fake-quantized models
2. Convert the fake-quantized model to OmniServe format:
   ```bash
   python checkpoint_converter.py --model-path <hf-model-path> --quant-path <fake-quant-model-path> --group-size -1 --device cpu
   ```

Sources: [README.md:113-144]()

## Running Inference

OmniServe supports multiple inference modes including offline benchmarking and online batched generation. The system architecture for inference is shown below:

```mermaid
flowchart LR
    A["Input Sequences"] --> B["OmniServe Engine"]
    
    subgraph OmniServe["OmniServe Engine"]
        direction TB
        C1["QServe Component\n(W4A8KV4 Quantization)"] --- D["Inference Core"]
        C2["LServe Component\n(Unified Sparse Attention)"] --- D
    end
    
    B --> E1["Offline Batch Inference"]
    B --> E2["Online Batched Generation\n(In-Flight Batching)"]
    B --> E3["Long-Context Processing"]
```

### Common Parameters

OmniServe provides a unified interface with configurable parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model` | Path to model configs | - |
| `--quant-path` | Path to quantized checkpoints | - |
| `--precision` | Precision for GEMM operations | `w4a8kv4` |
| `--group-size` | Group size for weight quantization (-1 for per-channel) | `-1` |
| `--max-num-batched-tokens` | Maximum tokens per iteration | `262144` |
| `--max-num-seqs` | Maximum sequences per iteration | `256` |
| `--ifb-mode` | Enable in-flight batching | `False` |
| `--benchmarking` | Enable speed profiling | `False` |

Environment variables:
- `GLOBAL_BATCH_SIZE`: Batch size for offline benchmarking
- `NUM_GPU_PAGE_BLOCKS`: Number of GPU page blocks to allocate

### QServe Inference

#### Offline Benchmarking

For speed benchmarking with fixed context length (1024) and generation length (512):

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe

GLOBAL_BATCH_SIZE=128 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

For larger batch sizes:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-QServe

GLOBAL_BATCH_SIZE=256 \
NUM_GPU_PAGE_BLOCKS=6400 \
python qserve_benchmark.py \
  --model $MODEL_PATH \
  --benchmarking \
  --precision w4a8kv4 \
  --group-size -1
```

#### Online Batched Generation

For in-flight batching with paged attention:

```bash
export MODEL_PATH=./qserve_checkpoints/Llama-3-8B-Instruct-QServe

python qserve_e2e_generation.py \
  --model $MODEL_PATH \
  --ifb-mode \
  --precision w4a8kv4 \
  --quant-path $MODEL_PATH \
  --group-size -1
```

This demonstration samples conversations from the WildChat dataset and processes them efficiently through in-flight batching.

Sources: [README.md:172-202]()

### LServe Inference

LServe accelerates long-context processing using unified sparse attention techniques.

#### End-to-End Generation

For a demonstration of LServe's capabilities:

```bash
bash scripts/lserve_e2e.sh
```

This script simulates a Needle-in-a-Haystack task with the expected output being "eating a sandwich and sitting in Dolores Park on a sunny day."

```mermaid
flowchart TD
    A["Input Document"] --> B["LServe Sparse Processing"]
    
    subgraph LServe["LServe Processing Pipeline"]
        direction LR
        C1["Static Sparsity\n(Prefill Stage)"] --> D["Unified Sparse Attention"]
        C2["Dynamic Sparsity\n(Decode Stage)"] --> D
        D --> E1["Streaming Attention Heads\n(50% of heads)"]
        D --> E2["Hierarchical KV Cache"]
        E2 --> E3["Dynamic KV Page Pruning"]
    end
    
    B --> F["Generated Output"]
```

#### Performance Benchmarking

For performance evaluation with default settings:

```bash
bash scripts/lserve_benchmark/launch.sh
```

For custom benchmark configurations:

```bash
bash scripts/lserve_benchmark/benchmark.sh \
    $model_path $attn_path \
    $batch_size $prefill_len $decode_len \
    $precision $kv_quant_granularity \
    $static_sparsity $sparse_prefill_mode \
    $sparse_decode_mode $dynamic_attn_budget $dynamic_select_interval $sub_chunk_per_block \
    $gpu_id
```

Sources: [README.md:318-346]()

## Benchmarking

OmniServe provides comprehensive benchmarking tools to evaluate both performance and accuracy of your models.

### Performance Benchmarking

For QServe performance benchmarking, use:

```bash
./scripts/qserve_benchmark/benchmark_a100.sh  # For A100 GPUs
./scripts/qserve_benchmark/benchmark_l40s.sh  # For L40S GPUs
```

For LServe performance benchmarking, use:

```bash
bash scripts/lserve_benchmark/launch.sh
```

### Accuracy Evaluation

To evaluate LServe's accuracy on long-context tasks:

1. Needle-in-a-Haystack evaluation:
   ```bash
   bash eval/scripts/needle/submit_niah.sh
   ```
   Results will be updated in `eval/needle/img`.

2. LongBench evaluation:
   ```bash
   bash eval/scripts/LongBench/submit_longbench.sh
   ```
   Results can be found in `eval/LongBench/pred`.

For parallel evaluation across multiple GPUs/nodes, use the slurm scripts in `eval/scripts`.

Sources: [README.md:347-364]()

## Troubleshooting

### Common Installation Issues

1. **FlashAttention-2 Installation Failures:**
   - Make sure your PyTorch version exactly matches the one in the wheel filename
   - Try both `cxx11abiTRUE` and `cxx11abiFALSE` wheels if one doesn't work
   - Minor CUDA version mismatches (e.g., 12.1 vs 12.2) usually don't cause issues

2. **Block-Sparse-Attention Installation Failures:**
   - Follow the same version matching guidelines as with FlashAttention-2
   - Check that recursive cloning included all necessary submodules

3. **Memory Issues During Inference:**
   - Adjust `NUM_GPU_PAGE_BLOCKS` to a larger value if you observe low GPU memory utilization
   - Reduce batch size if you encounter out-of-memory errors

Sources: [README.md:66-92]()

---

