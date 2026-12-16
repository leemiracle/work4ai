<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 8 Examples & Benchmarks · fetched 2026-11-17 -->

# Examples & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/image/bench_ours.cu](benchmarks/image/bench_ours.cu)
- [dependencies/pcg32/LICENSE.txt](dependencies/pcg32/LICENSE.txt)
- [dependencies/pybind11_json/LICENSE](dependencies/pybind11_json/LICENSE)
- [dependencies/pybind11_json/pybind11_json.hpp](dependencies/pybind11_json/pybind11_json.hpp)
- [dependencies/stbi/LICENSE](dependencies/stbi/LICENSE)
- [samples/mlp_learning_an_image.cu](samples/mlp_learning_an_image.cu)
- [samples/mlp_learning_an_image_pytorch.py](samples/mlp_learning_an_image_pytorch.py)

</details>



This page documents the example applications and benchmarking tools available in Tiny-CUDA-NN. It covers how to use the provided examples, understand their implementations, and interpret benchmark results. For information about the library's API and integration methods, see [API & Integration](#6).

## Overview

Tiny-CUDA-NN includes several sample applications that demonstrate how to use the library for practical tasks. The primary example is an image learning application that trains a neural network to learn a 2D function representing an image. This example is implemented both in native CUDA and using the PyTorch bindings. Additionally, the library provides benchmarking tools to evaluate performance across different network architectures and configurations.

## Image Learning Example

The image learning example demonstrates how to use Tiny-CUDA-NN to train a neural network that reproduces an image from (x,y) coordinates. This serves as both a practical demonstration of the library's capabilities and a benchmark for performance evaluation.

```mermaid
graph TD
    subgraph "Image Learning Pipeline"
        LoadImage["1. Load Image (stbi)"] --> CreateTexture["2. Create CUDA Texture"]
        CreateTexture --> SetupNetwork["3. Configure Network & Encoding"]
        SetupNetwork --> TrainingLoop["4. Training Loop"]
        TrainingLoop --> EvaluateNetwork["5. Evaluate Network"]
        EvaluateNetwork --> SaveOutput["6. Save Output Image"]
    end
    
    subgraph "Training Loop"
        GenCoords["Generate Random Coordinates"] --> SampleImage["Sample Image at Coordinates"]
        SampleImage --> Forward["Forward Pass"]
        Forward --> ComputeLoss["Compute Loss"]
        ComputeLoss --> Backward["Backward Pass"]
        Backward --> UpdateParams["Update Parameters"]
        UpdateParams --> GenCoords
    end
```

Sources: [samples/mlp_learning_an_image.cu:101-317](), [samples/mlp_learning_an_image_pytorch.py:97-196]()

### CUDA Implementation

The native CUDA implementation is available in `mlp_learning_an_image.cu`. It demonstrates:

1. Loading an image using the stbi library
2. Creating a CUDA texture for efficient image sampling
3. Setting up a neural network with input encoding
4. Training the network with random (x,y) coordinates
5. Periodically evaluating and visualizing the network's output

Key components of the implementation:

```mermaid
graph TD
    subgraph "CUDA Implementation Components"
        ImageLoader["Image Loader (stbi)"] --> CUDATexture["CUDA Texture"]
        JSONConfig["JSON Configuration"] --> NetworkConfig["Network Configuration"]
        JSONConfig --> EncodingConfig["Encoding Configuration"]
        JSONConfig --> OptimizerConfig["Optimizer Configuration"]
        
        CUDATexture --> TrainingData["Training Data Generator"]
        
        EncodingConfig --> NetworkWithEncoding["NetworkWithInputEncoding"]
        NetworkConfig --> NetworkWithEncoding
        OptimizerConfig --> Trainer["Trainer"]
        
        NetworkWithEncoding --> Trainer
        TrainingData --> Trainer
    end
```

The CUDA example uses the following configuration structure:

```json
{
  "loss": {
    "otype": "RelativeL2"
  },
  "optimizer": {
    "otype": "Adam",
    "learning_rate": 1e-2
  },
  "encoding": {
    "otype": "OneBlob",
    "n_bins": 32
  },
  "network": {
    "otype": "FullyFusedMLP",
    "n_neurons": 64,
    "n_hidden_layers": 4,
    "activation": "ReLU"
  }
}
```

Sources: [samples/mlp_learning_an_image.cu:116-146](), [samples/mlp_learning_an_image.cu:237-242]()

### PyTorch Implementation

The PyTorch implementation in `mlp_learning_an_image_pytorch.py` replicates the same functionality using the PyTorch bindings. It demonstrates:

1. Using the `tinycudann` PyTorch extension
2. Creating and configuring a neural network with input encoding through PyTorch
3. Using PyTorch's optimizer with Tiny-CUDA-NN networks
4. Visualizing results throughout training

```mermaid
graph LR
    subgraph "CUDA vs PyTorch Implementation"
        subgraph "CUDA Native"
            CudaImage["stbi_image"]
            CudaTexture["cudaTextureObject_t"]
            CudaNetwork["NetworkWithInputEncoding<precision_t>"]
            CudaTrainer["Trainer<float, precision_t, precision_t>"]
            CudaOptimizer["Optimizer<precision_t>"]
            
            CudaImage --> CudaTexture
            CudaTexture --> CudaTrainer
            CudaNetwork --> CudaTrainer
            CudaOptimizer --> CudaTrainer
        end
        
        subgraph "PyTorch Binding"
            TorchImage["torch.Tensor (Image)"]
            TorchNetwork["tcnn.NetworkWithInputEncoding"]
            TorchOptimizer["torch.optim.Adam"]
            
            TorchImage --> TorchNetwork
            TorchNetwork --> TorchOptimizer
        end
    end
```

The PyTorch implementation is approximately 2x slower than the native CUDA implementation but offers the convenience of PyTorch integration, including automatic differentiation and PyTorch's extensive ecosystem.

Sources: [samples/mlp_learning_an_image_pytorch.py:25-29](), [samples/mlp_learning_an_image_pytorch.py:114-125]()

### Running the Image Learning Example

#### CUDA Version

To run the CUDA example:

```
./mlp_learning_an_image path/to/image.jpg [path/to/optional-config.json] [training_steps] [output_filename]
```

#### PyTorch Version

To run the PyTorch example:

```
python mlp_learning_an_image_pytorch.py path/to/image.jpg [path/to/config.json] [n_steps] [result_filename]
```

Sources: [samples/mlp_learning_an_image.cu:110-114](), [samples/mlp_learning_an_image_pytorch.py:86-95]()

## Benchmarking

Tiny-CUDA-NN includes benchmarking tools that evaluate performance across different network architectures, batch sizes, and operations (training vs. inference).

### Benchmarking Methodology

The main benchmarking tool (`bench_ours.cu`) measures:

1. Training throughput (samples/second)
2. Inference throughput (samples/second)
3. Performance scaling with batch size
4. Relative performance of different network implementations

```mermaid
graph TD
    ConfigureNetwork["Configure Network"] --> SelectImplementation["Select Implementation"]
    SelectImplementation -->|"otype: FullyFusedMLP"| FullyFused["Fully Fused MLP"]
    SelectImplementation -->|"otype: MLP"| Cutlass["CUTLASS MLP"]
    
    FullyFused --> BatchSizeLoop["Loop through Batch Sizes"]
    Cutlass --> BatchSizeLoop
    
    BatchSizeLoop --> WarmupPhase["Warmup Phase"]
    WarmupPhase --> MeasureTraining["Measure Training Throughput"]
    MeasureTraining --> CoolDown["Cool Down GPU"]
    CoolDown --> MeasureInference["Measure Inference Throughput"]
    MeasureInference --> SaveResults["Save JSON Results"]
```

The benchmark evaluates two main network implementations:
1. **Fully Fused MLP** - A highly optimized implementation with fused operations
2. **CUTLASS MLP** - An implementation based on the CUTLASS linear algebra library

It tests a range of batch sizes (2^14 to 2^21) to evaluate how each implementation scales.

Sources: [benchmarks/image/bench_ours.cu:117-344](), [benchmarks/image/bench_ours.cu:188-190]()

### Running Benchmarks

To run the benchmarking tool:

```
./bench_ours path/to/image.jpg path/to/config.json
```

The benchmark produces a JSON file (`bench_result_ours.json`) containing the results.

Sources: [benchmarks/image/bench_ours.cu:126-129](), [benchmarks/image/bench_ours.cu:334-336]()

### Interpreting Benchmark Results

The benchmark results include the following metrics for each implementation and batch size:

| Field | Description |
|-------|-------------|
| `batch_size` | The number of samples processed in a single batch |
| `training_throughput` | Training samples processed per second |
| `inference_throughput` | Inference samples processed per second |

Example benchmark result structure:

```json
{
  "fully_fused": [
    {
      "batch_size": 2097152,
      "training_throughput": 1234567.8,
      "inference_throughput": 7654321.0
    },
    ...
  ],
  "cutlass": [
    {
      "batch_size": 2097152,
      "training_throughput": 876543.2,
      "inference_throughput": 5432109.8
    },
    ...
  ]
}
```

When interpreting these results, consider:

1. **Training vs. Inference Performance** - Inference is typically faster than training due to the absence of gradient computation and parameter updates.
2. **Batch Size Scaling** - Performance often improves with larger batch sizes up to a certain point, after which returns diminish due to GPU memory and compute limitations.
3. **Implementation Differences** - The fully fused implementation typically outperforms the CUTLASS implementation for smaller network sizes but may be less flexible for certain configurations.
4. **Hardware Considerations** - Performance varies across different GPU architectures. The library is optimized for modern NVIDIA GPUs (compute capability >= 7.0).

Sources: [benchmarks/image/bench_ours.cu:264-286](), [benchmarks/image/bench_ours.cu:309-324]()

## Performance Optimization

To achieve optimal performance with Tiny-CUDA-NN:

1. **Select the Appropriate Network Implementation** - For standard MLP architectures, `FullyFusedMLP` typically provides the best performance. For specialized needs, other implementations like `CutlassMLP` may be more appropriate.

2. **Choose Optimal Batch Sizes** - Larger batch sizes generally improve throughput but consume more memory. Find the sweet spot for your specific hardware.

3. **Input Encoding Selection** - Different input encodings have varying performance characteristics. Hash grid encodings (`GridEncoding`) tend to be memory-bound, while frequency encodings are more compute-bound.

4. **Mixed Precision** - The library uses mixed precision by default (FP16 for most operations with FP32 for accumulation) to maximize performance while maintaining numerical stability.

5. **Memory Management** - The library's memory management system reduces allocation overhead during training. For prolonged training sessions, consider calling `tcnn.free_temporary_memory()` or `free_all_gpu_memory_arenas()` periodically to release unused memory.

Sources: [samples/mlp_learning_an_image.cu:308-311](), [samples/mlp_learning_an_image_pytorch.py:196]()

---

