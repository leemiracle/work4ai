<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 7 Applications and Examples · fetched 2026-11-17 -->

# Applications and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/05_stable_diffusion/scripts/compile.py](examples/05_stable_diffusion/scripts/compile.py)
- [examples/05_stable_diffusion/scripts/demo.py](examples/05_stable_diffusion/scripts/demo.py)
- [examples/05_stable_diffusion/scripts/demo_img2img.py](examples/05_stable_diffusion/scripts/demo_img2img.py)
- [examples/05_stable_diffusion/scripts/download_pipeline.py](examples/05_stable_diffusion/scripts/download_pipeline.py)
- [examples/05_stable_diffusion/src/benchmark.py](examples/05_stable_diffusion/src/benchmark.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_clip.py](examples/05_stable_diffusion/src/compile_lib/compile_clip.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_unet.py](examples/05_stable_diffusion/src/compile_lib/compile_unet.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_vae.py](examples/05_stable_diffusion/src/compile_lib/compile_vae.py)
- [examples/05_stable_diffusion/src/compile_lib/util.py](examples/05_stable_diffusion/src/compile_lib/util.py)
- [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py](examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py)
- [examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py](examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py)
- [python/aitemplate/testing/test_utils.py](python/aitemplate/testing/test_utils.py)
- [tests/unittest/ops/test_conv3d_profiler_cache.py](tests/unittest/ops/test_conv3d_profiler_cache.py)
- [tests/unittest/ops/test_conv_profiler_cache.py](tests/unittest/ops/test_conv_profiler_cache.py)
- [tests/unittest/ops/test_gemm_profiler_cache.py](tests/unittest/ops/test_gemm_profiler_cache.py)

</details>



This page documents the practical applications of AITemplate and provides examples of how to use the framework effectively. It covers ready-to-use examples, benchmarking tools, and testing utilities. For information about the core architecture and components of AITemplate, see [Core Architecture](#2).

## Stable Diffusion Optimization

AITemplate provides a comprehensive example of optimizing Stable Diffusion for inference. This serves as both a practical application and a demonstration of AITemplate's capabilities with complex AI models.

### Overview

The Stable Diffusion example demonstrates how to convert and optimize a complete diffusion model pipeline from PyTorch to AITemplate for significantly faster inference.

```mermaid
flowchart TD
    subgraph "AITemplate Stable Diffusion Pipeline"
        SD_PyTorch["PyTorch Stable Diffusion"] --> Download["Download Pipeline"]
        Download --> Compile["Compile Components"]
        
        subgraph "Component Compilation"
            Compile --> CompileClip["Compile CLIP Text Encoder"]
            Compile --> CompileUNet["Compile UNet"]
            Compile --> CompileVAE["Compile VAE"]
        end
        
        CompileClip --> Runtime["Optimized Runtime"]
        CompileUNet --> Runtime
        CompileVAE --> Runtime
        
        Runtime --> InferenceAPIs["Inference APIs"]
        InferenceAPIs --> TextToImage["Text-to-Image"]
        InferenceAPIs --> ImageToImage["Image-to-Image"]
    end
    
    subgraph "Performance Benchmarking"
        Runtime --> Benchmark["Benchmark Utilities"]
        Benchmark --> ComponentBenchmark["Component-wise Benchmarking"]
        Benchmark --> E2EBenchmark["End-to-End Benchmarking"]
    end
```

Sources: [examples/05_stable_diffusion/scripts/download_pipeline.py](), [examples/05_stable_diffusion/scripts/compile.py](), [examples/05_stable_diffusion/src/benchmark.py]()

### Implementation Components

The Stable Diffusion example consists of three main components, each compiled separately and then integrated into a unified pipeline:

1. **CLIP Text Encoder**: Processes text prompts into embeddings that guide image generation
2. **UNet Denoiser**: The core component that performs the iterative denoising process
3. **VAE (Variational Autoencoder)**: Decodes latent representations into final images

These components are compiled from PyTorch models into optimized AITemplate runtime modules.

```mermaid
classDiagram
    class StableDiffusionAITPipeline {
        +vae
        +text_encoder
        +tokenizer
        +unet
        +scheduler
        +clip_ait_exe
        +unet_ait_exe
        +vae_ait_exe
        +init_ait_module()
        +unet_inference()
        +clip_inference()
        +vae_inference()
        +__call__()
    }
    
    class Compilation {
        +compile_clip()
        +compile_unet()
        +compile_vae()
    }
    
    class ModelImplementation {
        +CLIPTextTransformer
        +UNet2DConditionModel
        +AutoencoderKL
    }
    
    StableDiffusionAITPipeline --> Compilation : uses
    Compilation --> ModelImplementation : compiles
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_clip.py](), [examples/05_stable_diffusion/src/compile_lib/compile_unet.py](), [examples/05_stable_diffusion/src/compile_lib/compile_vae.py]()

### Compilation Process

The compilation process converts each component from PyTorch to AITemplate:

1. **Download the model weights**:
   ```
   python scripts/download_pipeline.py --model-name "stabilityai/stable-diffusion-2-1-base"
   ```

2. **Compile the components**:
   ```
   python scripts/compile.py --local-dir "./tmp/diffusers-pipeline/stabilityai/stable-diffusion-v2"
   ```

This compilation transforms the PyTorch operators into optimized CUDA/ROCm kernels based on the target hardware.

The compilation flow for each component follows a similar pattern:
1. Mapping PyTorch model parameters to AITemplate
2. Creating AITemplate tensor representations
3. Constructing the computation graph
4. Compiling with optimizations for the target hardware

Sources: [examples/05_stable_diffusion/scripts/compile.py:30-96]()

### Inference Pipeline

AITemplate provides two versions of the Stable Diffusion pipeline:

1. **Text-to-Image Pipeline**: Generates images from text prompts
   ```
   python scripts/demo.py --prompt "A vision of paradise, Unreal Engine" --width 512 --height 512
   ```

2. **Image-to-Image Pipeline**: Transforms existing images based on a text prompt
   ```
   python scripts/demo_img2img.py --prompt "A fantasy landscape, trending on artstation"
   ```

The workflow for inference is:
1. Encode text prompt with compiled CLIP module
2. Initialize random latents or encode input image to latent space
3. Iteratively denoise using compiled UNet module
4. Decode final latents to image using compiled VAE module

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:71-423](), [examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py:52-408]()

### Implementation Details

The pipeline implementation pattern shows how AITemplate modules integrate with PyTorch:

```python
# Initialize AITemplate modules
self.clip_ait_exe = self.init_ait_module(model_name="CLIPTextModel", workdir=workdir)
self.unet_ait_exe = self.init_ait_module(model_name="UNet2DConditionModel", workdir=workdir)
self.vae_ait_exe = self.init_ait_module(model_name="AutoencoderKL", workdir=workdir)
```

Each module is run using a similar pattern:
1. Convert PyTorch tensors to AITemplate expected format (typically with permuted dimensions)
2. Execute the AITemplate module
3. Convert results back to the PyTorch expected format

This approach allows the AITemplate-optimized components to seamlessly integrate with the PyTorch ecosystem.

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:101-170]()

## Testing and Benchmarking Utilities

AITemplate provides comprehensive utilities for testing and benchmarking models, enabling quick verification and performance assessment.

### Benchmarking Tools

AITemplate includes utilities for benchmarking both individual components and complete pipelines.

```mermaid
flowchart LR
    subgraph "Benchmarking System"
        PT[/"PyTorch Model"/] --> PTProfiler["benchmark_torch_function()"]
        AIT[/"AITemplate Model"/] --> AITProfiler["benchmark_with_tensors()"]
        
        PTProfiler --> Compare["Performance Comparison"]
        AITProfiler --> Compare
        
        subgraph "Components Benchmarking"
            CompBench["Component Benchmarks"]
            CompBench --> BenchUNet["benchmark_unet()"]
            CompBench --> BenchClip["benchmark_clip()"]
            CompBench --> BenchVAE["benchmark_vae()"]
        end
        
        subgraph "E2E Benchmarking"
            E2EBench["Pipeline Benchmarks"]
        end
    end
```

Sources: [examples/05_stable_diffusion/src/benchmark.py](), [python/aitemplate/testing/test_utils.py:308-364]()

The benchmarking utilities support:

1. **Component-wise benchmarking**: Measure performance of individual AITemplate modules
   ```python
   # Benchmark CLIP example
   benchmark_clip(pipe.text_encoder, batch_size=batch_size, benchmark_pt=True)
   ```

2. **End-to-end benchmarking**: Measure complete pipeline performance
   ```python
   # E2E benchmarking of Stable Diffusion
   t = benchmark_torch_function(10, pipe, prompt, height=height, width=width)
   ```

3. **Comparative benchmarking**: Compare AITemplate vs. PyTorch performance

Sources: [examples/05_stable_diffusion/src/benchmark.py:48-261](), [examples/05_stable_diffusion/scripts/demo.py:38-60]()

### Profiler Caching System

AITemplate implements a profiler caching system to accelerate compilation by reusing profiling results from previous runs.

```mermaid
flowchart TB
    subgraph "Profiler Caching System"
        CompileStart["Start Compilation"] --> CacheCheck{"Check Cache"}
        CacheCheck -->|"Cache Miss"| RunProfiler["Run Profilers"]
        CacheCheck -->|"Cache Hit"| LoadCache["Load from Cache"]
        
        RunProfiler --> StoreCache["Store in Cache"]
        StoreCache --> Continue["Continue Compilation"]
        LoadCache --> Continue
        
        subgraph "Cache Types"
            CacheTypes["Operation-specific Caches"]
            CacheTypes --> GemmCache["GEMM Cache"]
            CacheTypes --> ConvCache["Conv2D Cache"]
            CacheTypes --> Conv3DCache["Conv3D Cache"]
        end
    end
```

Sources: [tests/unittest/ops/test_gemm_profiler_cache.py](), [tests/unittest/ops/test_conv_profiler_cache.py](), [tests/unittest/ops/test_conv3d_profiler_cache.py]()

The profiler cache accelerates compilation by:
1. Storing profiling results in a database
2. Checking if identical operations were profiled previously
3. Reusing profiling results when possible
4. Supporting versioning to handle cache invalidation

This system significantly reduces compilation time for repeated operations and models.

Sources: [tests/unittest/ops/test_gemm_profiler_cache.py:89-111](), [tests/unittest/ops/test_conv_profiler_cache.py:89-111]()

### Testing Utilities

AITemplate provides utilities for creating test tensors, verifying model results, and benchmarking transformed models.

```mermaid
flowchart LR
    subgraph "Testing Utilities"
        TensorUtils["Tensor Generation"]
        TensorUtils --> RandomTensor["get_random_torch_tensor()"]
        TensorUtils --> EmptyTensor["get_torch_empty_tensor()"]
        TensorUtils --> ZerosTensor["get_torch_zeros_tensor()"]
        
        VerifyUtils["Verification Utilities"]
        VerifyUtils --> HasOp["has_op()"]
        VerifyUtils --> GraphHasOp["graph_has_op()"]
        VerifyUtils --> CountOps["count_ops()"]
        
        BenchUtils["Benchmark Utilities"]
        BenchUtils --> BenchmarkModule["benchmark_module()"]
    end
```

Sources: [python/aitemplate/testing/test_utils.py:184-247](), [python/aitemplate/testing/test_utils.py:308-364]()

Key utilities include:

1. **Tensor generation**: Functions to create tensors with various patterns
   ```python
   input_tensor = get_random_torch_tensor(shape=[1, 3, 224, 224], dtype="float16")
   ```

2. **Graph verification**: Utilities to inspect compiled graphs
   ```python
   has_fused_ops = graph_has_op(graph, "fused_elementwise")
   ```

3. **Benchmarking helpers**: Functions to benchmark and compare models
   ```python
   benchmark_module("resnet50", inputs, outputs, pt_model, ait_model, iters=100)
   ```

These utilities streamline testing and benchmarking during AITemplate development and usage.

Sources: [python/aitemplate/testing/test_utils.py:184-247](), [python/aitemplate/testing/test_utils.py:207-216]()

## Example Applications

Beyond Stable Diffusion, AITemplate can optimize a variety of deep learning models:

| Model Type | Description | Key Features |
|------------|-------------|--------------|
| Vision Models | CNN architectures like ResNet, EfficientNet | Optimized convolutions, fusion patterns |
| Transformers | Attention-based models like BERT, ViT | Optimized attention kernels, fused operations |
| Generative Models | Diffusion models, VAEs, GANs | Complex pipeline optimization |
| Custom Models | Domain-specific architectures | Support for specialized operations |

### Integration Patterns

AITemplate supports several integration patterns:

1. **Complete model replacement**: Replace PyTorch model entirely with AITemplate
2. **Hybrid execution**: Run performance-critical parts in AITemplate, rest in PyTorch
3. **Component optimization**: Optimize specific components like attention blocks

These patterns allow flexible integration based on application requirements and bottlenecks.

## Getting Started with Examples

To start using AITemplate with the provided examples:

1. **Clone the repository**:
   ```
   git clone https://github.com/facebookincubator/AITemplate.git
   cd AITemplate
   ```

2. **Install dependencies**:
   ```
   pip install -e .
   ```

3. **Run the Stable Diffusion example**:
   ```
   cd examples/05_stable_diffusion
   python scripts/download_pipeline.py
   python scripts/compile.py
   python scripts/demo.py --prompt "Your prompt here"
   ```

By exploring these examples, you can learn how to apply AITemplate to your own models and workloads for significant performance improvements.

---

