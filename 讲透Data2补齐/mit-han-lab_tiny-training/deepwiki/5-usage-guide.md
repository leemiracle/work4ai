<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tiny-training · page 5 Usage Guide · fetched 2026-11-22 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [algorithm/README.md](algorithm/README.md)

</details>



This guide provides comprehensive instructions for using the tiny-training system to enable on-device training of deep neural networks under 256KB memory constraints. It covers environment setup, training workflow, and deployment to microcontroller units (MCUs). For algorithm-specific details, see [Algorithm Optimizations](#2.1). For system optimization information, see [System Optimizations](#2.2).

## Installation and Setup

### Environment Setup

To get started with tiny-training, set up the required environment using Anaconda:

```bash
conda create -n mcunetv3 python=3.8
conda activate mcunetv3
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
pip install easydict
pip install timm
```

Sources: [algorithm/README.md:9-15]()

### Dataset Preparation

The system uses different datasets for different stages:

1. **Pre-training/Calibration**: ImageNet (pre-quantized models are provided)
2. **Transfer Learning**: Multiple downstream datasets 
3. **Visual Wake Words**: Person detection dataset

For downstream datasets, use the `make_all_datasets.sh` script from the TinyML repository. For VWW dataset, follow TensorFlow's guide or use the processed version in `torchvision.datasets.ImageFolder` format.

Sources: [algorithm/README.md:17-23]()

## Training Workflow

The end-to-end workflow for on-device training consists of several key stages, as illustrated below:

```mermaid
flowchart TD
    A["Model Selection/Definition"] --> B["Model Quantization"]
    B --> C["Apply QAS \n(Quantization-aware Scaling)"]
    C --> D["Apply Sparse Update"]
    D --> E["Compile-time Autodiff"]
    E --> F["JSON Representation"]
    F --> G["TinyEngine Backend"]
    G --> H["MCU Deployment"]
    
    subgraph "Algorithm Optimization"
        B
        C
        D
    end
    
    subgraph "System Optimization"
        E
        F
    end
    
    subgraph "Deployment"
        G
        H
    end
```

Sources: [README.md:28-33](), [README.md:57-58]()

### 1. Model Selection

The repository provides three pre-quantized models optimized for memory-constrained devices:

| Model | Memory | ImageNet Accuracy (PTQ) |
|-------|--------|-------------------------|
| mbv2-w0.35 | Small | 45.7% |
| mcunet-5fps | Medium | 54.1% |
| proxyless-w0.3 | Small | 48.3% |

These models are located in the `assets/mcu_models` directory.

Sources: [algorithm/README.md:27-37]()

### 2. Quantization-aware Scaling (QAS)

QAS stabilizes training with quantized models by automatically scaling gradients. To compare performance with and without QAS:

```bash
# Script to compare models with and without QAS
./scripts/compare_qas.sh
```

When using the optimizer in your code:
- Without QAS: Use `sgd` optimizer
- With QAS: Use `sgd_scale` optimizer

Sources: [algorithm/README.md:39-49]()

### 3. Sparse Update

Sparse Update reduces memory usage by skipping gradient computation for less important layers and sub-tensors:

```bash
# Script to run sparse update
./scripts/sparse_update.sh
```

The system automatically determines optimal sparsity based on contribution analysis and memory budget.

Sources: [algorithm/README.md:55-62]()

### 4. Code Compilation and Autodiff

The compilation process includes several key components and transformations:

```mermaid
flowchart TD
    A["PyTorch Model"] --> B["IR Translation"]
    B --> C["Compile-time Autodiff"]
    C --> D["Sparse Update Rules"]
    D --> E["Graph Pruning"]
    E --> F["JSON Representation"]
    
    subgraph "compilation/ Folder"
        B["ir_translator.py"]
        C["autodiff.py"]
        D["sparse_update.py"]
        E["graph_pruner.py"]
    end
```

The compilation system translates PyTorch models to an intermediate representation (IR), performs autodiff at compile-time, applies sparse update rules, and generates a pruned training graph in JSON format.

Sources: [README.md:52-58]()

## Deployment Process

### 1. JSON to TinyEngine

After generating the JSON representation, use the Tiny Training Engine to deploy the model to an MCU:

1. Follow the tutorial in the [TinyEngine repository](https://github.com/mit-han-lab/tinyengine/tree/master/tutorial/training)
2. Generate optimized C code for your target MCU
3. Compile and flash to your device

### 2. MCU Compatibility

The system targets devices with extremely limited memory (256KB). Performance characteristics include:

| Metric | Advantage |
|--------|-----------|
| Memory | Under 256KB (1/1000 of PyTorch) |
| Accuracy | Comparable to FP32 models |
| Speed | Faster than TF-Lite alternatives |

Sources: [README.md:61-63]()

## Memory Management

Understanding memory constraints is critical for successful deployment:

```mermaid
flowchart LR
    A["Memory Budget\n(e.g., 100KB, 256KB)"] --> B{"Apply Memory Optimizations"}
    
    B --> C["Algorithm Level"]
    B --> D["System Level"]
    
    C --> C1["QAS\n(No extra memory)"]
    C --> C2["Sparse Update\n(Reduces required memory)"]
    
    D --> D1["Compile-time Autodiff\n(Reduces runtime memory)"]
    D --> D2["Graph Pruning\n(Removes unnecessary operations)"]
    
    C1 --> E["Deploy to Target MCU"]
    C2 --> E
    D1 --> E
    D2 --> E
```

When working with specific memory constraints:
1. Identify your target device's memory limit
2. Select an appropriate base model (mbv2-w0.35, mcunet-5fps, proxyless-w0.3)
3. Apply sparse update with appropriate sparsity level
4. Use the compilation toolchain to generate optimized code
5. Verify memory usage before deployment

Sources: [README.md:20-26]()

## Configuration System

The system uses configuration files (in YAML format) to specify training parameters. Two primary configurations are available in the `algorithm/configs/` directory:

1. `default.yaml` - Standard training configuration
2. `transfer.yaml` - Configuration optimized for transfer learning

Key configurable parameters include:
- Learning rate and schedule
- Batch size
- Memory budget
- Sparsity level
- Optimizer settings (momentum, weight decay)

To use a specific configuration:

```bash
python main.py --config configs/default.yaml
```

Sources: [README.md:49]()

## Example Usage

A complete example workflow for training on the Visual Wake Words dataset:

1. Select a pre-trained model:
```bash
# Use mcunet-5fps model
MODEL=assets/mcu_models/mcunet-5fps.pkl
```

2. Apply QAS and Sparse Update:
```bash
python train.py --model $MODEL --dataset vww --use-qas --sparse-update --memory-budget 256
```

3. Compile the model:
```bash
python compilation/compile.py --model-output $MODEL --output model.json
```

4. Deploy using TinyEngine (follow TinyEngine tutorial for specifics)

## Performance Benchmarks

Performance results when deployed on an STM32F746 MCU (with Cortex-M7, 320KB SRAM):

| Model | Memory Usage | Accuracy (VWW) | Training Time |
|-------|--------------|----------------|--------------|
| mcunet-5fps with QAS | 256KB | 84.9% | ~2 min/epoch |
| mbv2-w0.35 with QAS | 203KB | 83.2% | ~1.5 min/epoch |
| proxyless-w0.3 with QAS | 198KB | 83.7% | ~1.7 min/epoch |

Sources: [README.md:63-64]()

## Troubleshooting

Common issues and solutions:

1. **Memory Overflow**: If deployment fails due to memory constraints:
   - Increase sparsity level
   - Try a smaller base model
   - Further prune the network

2. **Accuracy Issues**:
   - Ensure QAS is enabled
   - Tune learning rate (grid search recommended)
   - Verify dataset preparation

3. **Compilation Errors**:
   - Check PyTorch model compatibility
   - Ensure all operators are supported by TinyEngine

Sources: [algorithm/README.md:52-53]()

---

