<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · extra page Benchmarking · fetched 2026-11-22 -->

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to benchmark the HART system's performance, particularly focusing on latency and throughput measurements. For information about using HART for image generation through the Gradio interface, see [Gradio Demo](#2.2.1). For command line usage, see [Command Line Usage](#2.2.2).

## Purpose

Benchmarking is crucial for understanding the performance characteristics of HART compared to other image generation models. As highlighted in HART's architecture, one of its key advantages is efficiency - claiming **4.5-7.7x** higher throughput and **6.9-13.4x** lower MACs compared to state-of-the-art diffusion models. The benchmarking tools provided in this repository allow you to verify these performance claims and evaluate HART's performance on your own hardware.

Sources: [README.md:1-13]()

## Running Benchmarks

HART provides a dedicated script for latency benchmarking. This script measures the time taken for various stages of the generation process, helping you understand where time is spent during image generation.

### Basic Usage

To run a benchmark, use the `latency_profile.py` script with the required parameters:

```bash
python latency_profile.py --model_path /path/to/model \
   --text_model_path /path/to/Qwen2
```

Where:
- `--model_path` should point to the `llm` folder under the pretrained checkpoint (e.g., `checkpoints/hart-0.7b-1024px/llm`)
- `--text_model_path` should point to the Qwen2-VL-1.5B-Instruct model directory

Sources: [README.md:86-93]()

## Benchmark Process

The benchmark process measures key performance metrics across the HART pipeline. Below is a visual representation of what components are being measured:

```mermaid
flowchart TD
    Start["Benchmark Start"] --> TextEnc["Text Encoding\n(Qwen2-VL-1.5B-Instruct)"]
    TextEnc --> ARModel["Autoregressive Model\n(Discrete Token Generation)"]
    ARModel --> DiffModule["Residual Diffusion Module\n(Continuous Token Refinement)"]
    DiffModule --> ImgDec["Image Decoder\n(Final Image Generation)"]
    ImgDec --> End["Benchmark End"]
    
    subgraph "Timing Metrics Collected"
        TextEncTime["Text Encoding Time"]
        ARGenTime["Autoregressive Generation Time"]
        DiffTime["Diffusion Refinement Time"]
        DecTime["Decoding Time"]
        TotalTime["Total Generation Time"]
    end
    
    TextEnc -.-> TextEncTime
    ARModel -.-> ARGenTime
    DiffModule -.-> DiffTime
    ImgDec -.-> DecTime
    Start -- "Measures" --> TotalTime
    End -- "Measures" --> TotalTime
```

Sources: [README.md:86-93]()

## Interpreting Results

When you run the benchmark, you'll receive performance metrics for each component in the HART generation pipeline. These metrics help you understand:

1. **Text Encoding Latency**: Time spent encoding the text prompt using Qwen2-VL-1.5B-Instruct
2. **Autoregressive Generation Latency**: Time spent generating discrete tokens with the AR model
3. **Diffusion Refinement Latency**: Time spent refining continuous tokens with the residual diffusion module
4. **Decoding Latency**: Time spent converting tokens to the final image
5. **Total Generation Time**: End-to-end latency for the complete generation process
6. **Throughput**: Images generated per second (derived from total generation time)

The benchmark results also help you compare HART's performance to other image generation approaches, particularly diffusion models which typically have significantly higher computational requirements.

## Hardware Considerations

Benchmark results will vary significantly based on your hardware configuration. For optimal performance, HART should be run on a CUDA-capable GPU. The custom CUDA kernels in HART (including optimized layer normalization and rotary position embeddings) are designed to maximize performance on NVIDIA GPUs.

```mermaid
graph TD
    subgraph "Hardware Requirements"
        GPU["CUDA-capable GPU"]
        VRAM["Sufficient VRAM"]
        CPU["CPU (for text encoding)"]
        RAM["System RAM"]
    end
    
    subgraph "Performance Factors"
        GPUCompute["GPU Compute Capability"]
        MemBandwidth["Memory Bandwidth"]
        CPUSpeed["CPU Speed (affects text encoding)"]
        PCIe["PCIe Bandwidth"]
    end
    
    GPU --> GPUCompute
    GPU --> MemBandwidth
    CPU --> CPUSpeed
    GPU -- "Data transfer" --> PCIe
    CPU -- "Data transfer" --> PCIe
    
    GPUCompute --> BenchResults["Benchmark Results"]
    MemBandwidth --> BenchResults
    CPUSpeed --> BenchResults
    PCIe --> BenchResults
```

Sources: [README.md:15-27]()

## Comparing with Diffusion Models

A primary benefit of HART is its efficiency compared to diffusion models for high-resolution (1024x1024) image generation. The benchmark results can be used to verify the claims that HART provides:

- **4.5-7.7x** higher throughput
- **6.9-13.4x** lower MACs (Multiply-Accumulate Operations)
- Comparable or better FID (Fréchet Inception Distance) and CLIP scores

When interpreting your benchmark results, consider these factors to evaluate whether HART is delivering the expected performance improvements on your hardware.

Sources: [README.md:11-13]()

## Best Practices for Accurate Benchmarking

To ensure accurate benchmarking results:

1. **Run multiple trials**: Performance can vary between runs, so average across multiple benchmark runs.
2. **Consider warm-up runs**: The first run may include initialization time that subsequent runs don't require.
3. **Monitor GPU utilization**: Ensure other processes aren't competing for GPU resources.
4. **Control for thermal throttling**: Extended benchmarking may cause thermal throttling on some hardware.
5. **Test with representative prompts**: Performance may vary slightly based on prompt complexity.
6. **Run without safety filtering**: For pure performance benchmarking, the latency_profile.py script doesn't include the safety checking step to better isolate the core model performance.

Sources: [README.md:86-93]()

## Troubleshooting

If you encounter issues when benchmarking:

1. **CUDA errors**: Ensure you have installed the CUDA toolkit and properly built the custom CUDA kernels.
2. **Out of memory errors**: HART requires substantial GPU memory; try reducing batch size or using a GPU with more VRAM.
3. **Unexpected latency spikes**: Check for background processes or thermal throttling affecting performance.
4. **Initialization issues**: Verify paths to the model and text encoder are correctly specified.

Sources: [README.md:15-27]()

---

