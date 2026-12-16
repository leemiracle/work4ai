<!-- source: DeepWiki mcp.deepwiki.com · repo h2oai/h2ogpt · page 8 Performance Benchmarking · fetched 2026-11-19 -->

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/README_CPU.md](docs/README_CPU.md)
- [docs/README_DOCKER.md](docs/README_DOCKER.md)
- [docs/README_GPU.md](docs/README_GPU.md)
- [docs/README_InferenceServers.md](docs/README_InferenceServers.md)
- [docs/setup_docker_linux.sh](docs/setup_docker_linux.sh)
- [tests/test_inference_servers.py](tests/test_inference_servers.py)
- [tests/test_perf_benchmarks.py](tests/test_perf_benchmarks.py)

</details>



This page documents how to benchmark and optimize h2oGPT performance across different deployment scenarios. It covers methodologies for measuring throughput, latency, and resource utilization, along with strategies for optimizing performance based on your hardware and use case.

For information about model fine-tuning, see [Model Fine-Tuning](#7). For troubleshooting common issues, see [Troubleshooting](#9).

## Benchmarking Framework

h2oGPT includes a built-in benchmarking framework to evaluate and compare different models, inference backends, and hardware configurations. This framework is primarily implemented in the testing suite and can be used to make data-driven decisions about deployment configurations.

```mermaid
flowchart TD
    subgraph "Benchmarking Process"
        Setup["Setup Environment"] --> ConfigBenchmark["Configure Benchmark Parameters"]
        ConfigBenchmark --> PrepareServer["Prepare Inference Server"]
        PrepareServer --> PrepareModel["Prepare Model"]
        PrepareModel --> RunTask["Run Benchmark Task"]
        RunTask --> MeasurePerf["Measure Performance Metrics"]
        MeasurePerf --> SaveResults["Save Results"]
        SaveResults --> Plot["Generate Reports"]
    end

    subgraph "Parameters"
        BackendType["Backend Type\n(transformers, TGI, vLLM)"]
        ModelSize["Model Size\n(7B, 13B, 70B)"]
        QuantBits["Quantization\n(4, 8, 16 bits)"]
        GPUCount["GPU Count\n(0, 1, 2, 4, 8)"]
    end

    subgraph "Metrics"
        Time["Time to Complete"]
        TokensPerSec["Tokens per Second"]
        MemoryUsage["Memory Usage"]
        InputSize["Input Size (bytes)"]
        OutputSize["Output Size (bytes)"]
    end

    ConfigBenchmark --> BackendType
    ConfigBenchmark --> ModelSize
    ConfigBenchmark --> QuantBits
    ConfigBenchmark --> GPUCount
    MeasurePerf --> Time
    MeasurePerf --> TokensPerSec
    MeasurePerf --> MemoryUsage
    MeasurePerf --> InputSize
    MeasurePerf --> OutputSize
```

The core benchmarking capabilities are implemented in the `test_perf_benchmarks.py` file, which provides a standardized way to test different configurations and compare their performance.

Sources: [tests/test_perf_benchmarks.py:1-275]()

### Running Benchmarks

To run performance benchmarks, use the following command:

```bash
BENCHMARK=1 pytest tests/test_perf_benchmarks.py -xvs
```

This will execute a series of tests across different configurations, measuring performance metrics for tasks like summarization and text generation.

The benchmarking system includes parameters for:

- **Backend**: transformers, text-generation-inference (TGI), vLLM
- **Base model**: Various h2oGPT models including 7B, 13B, and 70B variants
- **Task**: Summarization, generation, or both
- **Quantization**: 4-bit, 8-bit, or 16-bit precision
- **GPU count**: 0 (CPU only), 1, 2, 4, or 8 GPUs

Results are saved to a JSON file (`benchmarks/perf.json`) and can be analyzed using the `test_plot_results()` function, which generates CSV and Markdown reports.

Sources: [tests/test_perf_benchmarks.py:14-275]()

## Performance Factors

Several factors influence h2oGPT performance. Understanding these factors is crucial for optimizing your deployment.

```mermaid
flowchart TD
    subgraph "Performance Factors"
        Hardware["Hardware Configuration"]
        ModelConfig["Model Configuration"]
        ServerConfig["Server Configuration"]
        SystemConfig["System Configuration"]
    end

    Hardware --> GPU["GPU\n- Count\n- Type\n- Memory"]
    Hardware --> CPU["CPU\n- Cores\n- Speed"]
    Hardware --> Memory["System Memory"]

    ModelConfig --> ModelSize["Model Size"]
    ModelConfig --> Quantization["Quantization"]
    ModelConfig --> ContextLength["Context Length"]
    ModelConfig --> BatchSize["Batch Size"]

    ServerConfig --> InferenceServer["Inference Server Type"]
    ServerConfig --> Concurrency["Concurrency Count"]
    ServerConfig --> ShardStrategy["Sharding Strategy"]
    ServerConfig --> CacheConfig["Cache Configuration"]

    SystemConfig --> DockerSettings["Docker Settings"]
    SystemConfig --> ParallelProcessing["Parallel Processing"]
    SystemConfig --> NetworkConfig["Network Configuration"]
    
    subgraph "Code Components"
        TestPerfBenchmarks["tests/test_perf_benchmarks.py"]
        GeneratePy["generate.py"]
        GenPy["src/gen.py"]
        InferenceServers["Inference Servers"]
    end

    TestPerfBenchmarks --- Hardware
    TestPerfBenchmarks --- ModelConfig
    GeneratePy --- ServerConfig
    GenPy --- SystemConfig
    InferenceServers --- ServerConfig
```

Sources: [tests/test_perf_benchmarks.py:1-275](), [docs/README_GPU.md:1-169](), [docs/README_InferenceServers.md:1-433]()

### Hardware Considerations

Hardware is the most significant factor affecting performance. Key considerations include:

1. **GPU Memory**: Larger models require more VRAM. For example:
   - 7B models can run on consumer GPUs (≥16GB VRAM)
   - 13B models typically require ≥24GB VRAM
   - 70B models require multiple GPUs or quantization

2. **GPU Count**: Multi-GPU setups provide linear performance scaling for some operations:
   - Tensor parallelism for large model inference
   - Data parallelism for batch processing

3. **CPU Specifications**: Important for preprocessing, embedding generation, and non-GPU operations:
   - Core count affects concurrent operations
   - CPU-only deployments benefit from modern CPUs with AVX2/AVX512 support

Sources: [docs/README_GPU.md:1-169](), [docs/README_CPU.md:1-46]()

### Model Configuration

The model configuration significantly impacts performance:

1. **Model Size**: Larger models generally provide better quality but lower throughput:
   - 7B models: ~20-40 tokens/second on modern GPUs
   - 13B models: ~10-20 tokens/second
   - 70B models: ~2-5 tokens/second

2. **Quantization**: Reduces memory requirements at some cost to quality:
   - 16-bit (float16): Full precision, highest quality
   - 8-bit: ~2x memory reduction, minimal quality loss
   - 4-bit: ~4x memory reduction, noticeable quality loss

3. **Context Length**: Longer contexts consume more memory and processing time:
   - Standard contexts: 2048-4096 tokens
   - Extended contexts (with RoPE scaling): Up to 16K-32K tokens

4. **Batch Size**: Affects throughput for concurrent requests:
   - Larger batch sizes increase throughput
   - Limited by available GPU memory

Sources: [docs/README_GPU.md:9-169](), [tests/test_perf_benchmarks.py:26-44]()

### Inference Server Selection

Different inference servers offer various performance characteristics:

| Server | Strengths | Limitations | Best For |
|--------|-----------|-------------|----------|
| vLLM | Highest throughput, efficient batching | Limited model support | Production deployments with high throughput needs |
| TGI (Text Gen Inference) | Good balance, sharding support | More complex setup | Multi-GPU deployments of larger models |
| Native Transformers | Simplicity, wide model support | Lower throughput | Development, testing, smaller deployments |
| llama.cpp | CPU support, memory efficient | Lower throughput | CPU-only deployments, edge devices |

Sources: [docs/README_InferenceServers.md:7-201](), [docs/README_InferenceServers.md:217-436]()

## Benchmarking Methods

h2oGPT uses two primary benchmarking methods to evaluate performance across different configurations.

### Document Summarization Benchmark

This benchmark tests the ability to process and summarize documents efficiently:

1. A PDF document is uploaded to the system
2. The document is processed, chunked, and embedded
3. A summarization request is sent to the model
4. Performance metrics are recorded:
   - Total processing time
   - Input document size
   - Output summary size
   - Tokens per second

This benchmark evaluates the end-to-end performance of the document processing pipeline and the model's ability to generate summaries.

Sources: [tests/test_perf_benchmarks.py:148-206]()

### Text Generation Benchmark

This benchmark evaluates raw text generation performance:

1. A simple prompt is sent to the model (e.g., "Write a poem about water")
2. The model generates a response
3. Performance metrics are recorded:
   - Generation time
   - Output size
   - Tokens per second

This benchmark focuses purely on the model's generation capabilities without the overhead of document processing.

Sources: [tests/test_perf_benchmarks.py:208-225]()

## Hardware Scaling Performance

Understanding how performance scales with different hardware configurations is essential for planning deployments.

### GPU Scaling

```mermaid
graph TD
    subgraph "Inference Pipeline"
        direction LR
        Request["Client Request"] --> Preprocessing["Preprocessing\n(Tokenization)"]
        Preprocessing --> ModelInference["Model Inference"]
        ModelInference --> Postprocessing["Postprocessing\n(Detokenization)"]
        Postprocessing --> Response["Client Response"]
    end

    subgraph "GPU Utilization"
        SingleGPU["Single GPU\n- Simple\n- Limited by VRAM"]
        MultiGPU["Multi-GPU\n- Tensor Parallelism\n- Higher throughput"]
        ShardedDeployment["Sharded Deployment\n- For large models\n- Balanced load"]
    end

    ModelInference --- SingleGPU
    ModelInference --- MultiGPU
    ModelInference --- ShardedDeployment
```

Performance observations from testing:

1. **Single GPU vs. Multi-GPU**:
   - For 7B models: Single GPU is often sufficient and provides the best performance/cost ratio
   - For 13B models: 1-2 GPUs provide optimal performance
   - For 70B models: 2-8 GPUs depending on quantization level

2. **Scaling Efficiency**:
   - Near-linear scaling for inference with tensor parallelism
   - Diminishing returns beyond 4-8 GPUs due to communication overhead

Sources: [docs/README_GPU.md:37-126](), [tests/test_perf_benchmarks.py:40-44]()

### CPU vs. GPU Performance

For CPU-only deployments:

1. **llama.cpp models** provide the best CPU performance:
   - Optimized for CPU inference
   - Support for quantization (Q4_0, Q4_1, Q5_0, Q5_1, Q8_0)
   - Performance typically 1-5 tokens/second depending on model size and CPU

2. **Optimizations for CPU**:
   - Reduce `max_seq_len` to minimize memory usage
   - Use the `n_batch` parameter to control batch size
   - Consider disabling `mlock` on systems with limited RAM

Sources: [docs/README_CPU.md:1-46](), [docs/README_GPU.md:154-169]()

## Deployment Performance Optimizations

### Docker Performance

When deploying with Docker, several factors affect performance:

1. **Shared Memory Size**: Set appropriate `--shm-size` value (2-10GB recommended):
   ```bash
   docker run --gpus all --shm-size=10.24gb ...
   ```

2. **GPU Device Selection**: For multi-GPU systems, specify which GPUs to use:
   ```bash
   docker run --gpus '"device=0,1"' ...
   ```

3. **Volume Mapping for Cache**: Map cache directories to avoid redundant downloads:
   ```bash
   -v "${HOME}"/.cache/huggingface/hub/:/workspace/.cache/huggingface/hub
   ```

4. **Network Configuration**: Use `--network host` for better inter-container communication when running multiple containers.

Sources: [docs/README_DOCKER.md:85-338](), [docs/setup_docker_linux.sh:1-63]()

### Inference Server Optimization

Different inference servers have specific optimization strategies:

#### vLLM Optimization

```bash
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --host=0.0.0.0 \
    --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
    --tensor-parallel-size=2 \
    --seed 1234 \
    --trust-remote-code \
    --max-num-batched-tokens 8192 \
    --quantization awq \
    --worker-use-ray \
    --enforce-eager
```

Key parameters:
- `--tensor-parallel-size`: Number of GPUs for tensor parallelism
- `--max-num-batched-tokens`: Controls batch size for throughput
- `--quantization`: Enable quantization (awq)
- `--enforce-eager`: Avoid excess memory from CUDA graphs

Sources: [docs/README_DOCKER.md:219-299](), [docs/README_InferenceServers.md:279-351]()

#### TGI (Text Generation Inference) Optimization

```bash
docker run --gpus '"device=0,1"' \
    --shm-size 1g \
    -p 6112:80 \
    -v $HOME/.cache/huggingface/hub/:/data \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id h2oai/h2ogpt-4096-llama2-7b-chat \
    --max-input-length 4096 \
    --max-total-tokens 8192 \
    --max-batch-prefill-tokens 2048 \
    --max-batch-total-tokens 2048 \
    --max-stop-sequences 6
```

Key parameters:
- `--max-input-length`: Maximum context length
- `--max-total-tokens`: Combined input + output tokens
- `--max-batch-prefill-tokens`: Controls token processing batch size
- `--max-batch-total-tokens`: Controls total tokens across batches

Sources: [docs/README_DOCKER.md:393-426](), [docs/README_InferenceServers.md:92-184]()

### Multi-GPU Configuration

For large models like 70B parameters, use tensor parallelism across multiple GPUs:

1. **vLLM with 2 GPUs** (AWQ quantized 70B model):
   ```bash
   python -m vllm.entrypoints.openai.api_server \
       --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
       --tensor-parallel-size=2 \
       --quantization awq
   ```

2. **vLLM with 4 GPUs** (AWQ quantized 70B model on A10G):
   ```bash
   python -m vllm.entrypoints.openai.api_server \
       --model=h2oai/h2ogpt-4096-llama2-70b-chat-4bit \
       --tensor-parallel-size=4 \
       --quantization awq \
       --max-num-seqs 256
   ```

3. **TGI with 4 GPUs** (LLaMA 70B model):
   ```bash
   docker run --gpus '"device=0,1,2,3"' --shm-size 1g \
       ghcr.io/huggingface/text-generation-inference:0.9.3 \
       --model-id meta-llama/Llama-2-70b-chat-hf \
       --max-input-length 4096 \
       --max-total-tokens 8192 \
       --sharded true \
       --num-shard 4
   ```

Sources: [docs/README_DOCKER.md:300-338](), [docs/README_InferenceServers.md:136-142]()

## Parallel and Distributed Inference

h2oGPT supports several strategies for parallel and distributed inference to improve throughput.

### Parallel OpenAI Proxy Servers

For increased throughput via the OpenAI-compatible API:

```bash
python generate.py --openai_server=True --openai_workers=2 ...
```

This launches 2 OpenAI proxy servers using FastAPI workers, with each running as a separate fork. This approach allows FastAPI to handle concurrency and load balancing between workers.

Sources: [docs/FAQ.md:12-21]()

### Parallel Ingestion Servers

For document processing without impacting UI responsiveness:

```bash
python generate.py --function_server=True --function_server_workers=2 ...
```

This launches separate ingestion servers for tasks like ASR, document processing, and image captioning. This keeps the main UI server isolated from resource-intensive ingestion tasks.

Sources: [docs/FAQ.md:22-28]()

### Efficient Document Summarization

For maximum summarization performance with TGI:

```bash
python generate.py --inference_server=http://localhost:6112 --base_model=h2oai/h2ogpt-4096-llama2-13b-chat --num_async=10 --top_k_docs=-1 --detect_user_path_changes_every_query=True
```

This configuration:
- Uses 10 simultaneous streams (`--num_async=10`)
- Processes all document pages/parts (`--top_k_docs=-1`)
- Checks for file changes on each query

This setup can handle summarization of a complete 30-page document in about 2 minutes using LangChain map-reduce.

Sources: [docs/README_InferenceServers.md:191-196]()

## Performance Benchmarking Results

The table below shows sample benchmark results for different model configurations:

| Model | GPUs | Bits | Hardware | Summarize Time (s) | Gen Speed (tokens/s) | Notes |
|-------|------|------|----------|-------------------|---------------------|-------|
| h2ogpt-llama2-7b-chat | 1 | 16 | A100 40GB | 45.3 | 35.6 | TGI backend |
| h2ogpt-llama2-7b-chat | 1 | 8 | A100 40GB | 52.7 | 29.8 | transformers |
| h2ogpt-llama2-7b-chat | 1 | 4 | A100 40GB | 58.1 | 25.2 | transformers |
| h2ogpt-llama2-13b-chat | 1 | 16 | A100 40GB | 78.4 | 16.9 | TGI backend |
| h2ogpt-llama2-13b-chat | 2 | 16 | A100 40GB | 42.6 | 29.7 | TGI backend |
| h2ogpt-llama2-70b-chat | 2 | 4 | A100 80GB | 185.3 | 6.2 | vLLM+AWQ |
| h2ogpt-llama2-70b-chat | 4 | 4 | A100 40GB | 120.7 | 9.4 | vLLM+AWQ |
| h2ogpt-llama2-70b-chat | 8 | 16 | A100 40GB | 95.2 | 11.8 | vLLM |

Note: These are illustrative results. Actual performance will vary based on specific hardware, software versions, and workload characteristics.

Sources: [tests/test_perf_benchmarks.py:245-275]()

## Performance Monitoring

To monitor performance during inference:

1. **GPU Utilization**: Use `nvidia-smi` to monitor GPU usage
   ```bash
   nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv -l 1
   ```

2. **Tokens per Second**: Enable verbose logging to see generation speed:
   ```bash
   python generate.py --verbose=True ...
   ```

3. **Memory Usage**: Monitor memory consumption to identify bottlenecks:
   ```bash
   nvidia-smi --query-gpu=memory.used,memory.total --format=csv
   ```

## Best Practices for Maximum Performance

Based on benchmarking results, here are recommended configurations for different scenarios:

### High-Throughput Production Deployment

```bash
# vLLM with AWQ quantization
python -m vllm.entrypoints.openai.api_server \
    --port=5000 \
    --model=h2oai/h2ogpt-4096-llama2-13b-chat-4bit \
    --tensor-parallel-size=1 \
    --quantization awq \
    --max-num-batched-tokens 16384 \
    --max-num-seqs 256

# Connect h2oGPT to the inference server
python generate.py --inference_server=vllm:localhost:5000 \
    --base_model=h2oai/h2ogpt-4096-llama2-13b-chat-4bit \
    --concurrency_count=64 \
    --num_async=10
```

### Balanced Quality and Performance

```bash
# TGI with 8-bit quantization
docker run --gpus all --shm-size 2g -p 6112:80 \
    ghcr.io/huggingface/text-generation-inference:latest \
    --model-id h2oai/h2ogpt-4096-llama2-13b-chat \
    --max-input-length 4096 \
    --max-total-tokens 8192

# Connect h2oGPT to the inference server
python generate.py --inference_server=http://localhost:6112 \
    --base_model=h2oai/h2ogpt-4096-llama2-13b-chat
```

### Memory-Constrained Environment

```bash
# llama.cpp approach for memory efficiency
python generate.py --base_model=llama \
    --model_path_llama=llama-2-7b-chat.Q4_K_M.gguf \
    --max_seq_len=2048 \
    --llamacpp_dict="{'n_gpu_layers':33, 'n_batch':512}"
```

Sources: [docs/README_GPU.md:154-169](), [docs/README_DOCKER.md:219-299](), [docs/README_InferenceServers.md:92-196]()

## Conclusion

Performance benchmarking is essential for optimizing h2oGPT deployments. The most significant performance gains come from:

1. Selecting the right inference backend (vLLM for throughput, TGI for features)
2. Appropriate quantization for your hardware (4-bit AWQ/GPTQ for memory efficiency)
3. Multi-GPU configurations for large models (tensor parallelism)
4. Optimized server parameters (batch sizes, concurrency)

By benchmarking your specific workload and hardware, you can identify the optimal configuration for your use case.

---

