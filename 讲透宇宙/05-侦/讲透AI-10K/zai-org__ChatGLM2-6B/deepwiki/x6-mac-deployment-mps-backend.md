<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page Mac Deployment (MPS Backend) · fetched 2026-11-19 -->

# Mac Deployment (MPS Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the deployment of ChatGLM2-6B on macOS systems using the Metal Performance Shaders (MPS) backend for GPU acceleration on Apple Silicon or AMD GPUs. It covers PyTorch-Nightly installation requirements, local model loading procedures, memory management, and quantization limitations specific to macOS.

For general GPU deployment with CUDA, see [GPU Deployment & Quantization](#3.4.1). For CPU-only deployment, see [CPU Deployment](#3.4.2). For alternative macOS deployment using chatglm.cpp, see [Community Accelerators](#3.4.5).

**Sources**: [README.md:327-340]()

---

## System Architecture

```mermaid
graph TB
    subgraph "macOS Hardware"
        AppleSilicon["Apple Silicon<br/>(M1/M2/M3)"]
        AMDGPU["AMD GPU<br/>(Intel Mac)"]
    end
    
    subgraph "PyTorch Stack"
        PyTorchNightly["PyTorch-Nightly<br/>2.x.x.dev2023xxxx"]
        MPSBackend["MPS Backend<br/>Metal Performance Shaders"]
        
        PyTorchNightly --> MPSBackend
    end
    
    subgraph "Model Loading"
        LocalPath["Local Model Path<br/>Required - No HuggingFace Hub"]
        AutoModel["AutoModel.from_pretrained<br/>trust_remote_code=True"]
        MPSDevice[".to('mps')"]
        
        LocalPath --> AutoModel
        AutoModel --> MPSDevice
    end
    
    subgraph "Precision Options"
        FP16Model["FP16 Model<br/>~13GB Memory"]
        INT4Fallback["INT4 Quantized<br/>CPU-only execution"]
        
        MPSDevice --> FP16Model
        MPSDevice -.->|"Quantization kernels<br/>require CUDA"| INT4Fallback
    end
    
    subgraph "Runtime Execution"
        FP16Model --> MPSExec["MPS GPU Execution<br/>Metal compute"]
        INT4Fallback --> CPUExec["CPU Execution<br/>with OpenMP parallelization"]
    end
    
    AppleSilicon --> MPSBackend
    AMDGPU --> MPSBackend
    
    style MPSBackend fill:#e1f5ff,stroke:#333,stroke-width:2px
    style FP16Model fill:#ffe1cc,stroke:#333,stroke-width:2px
    style INT4Fallback fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Diagram**: Mac deployment architecture showing MPS backend flow for GPU execution and CPU fallback for quantized models.

**Sources**: [README.md:327-340](), [FAQ.md:1-16]()

---

## Prerequisites

### Hardware Requirements

ChatGLM2-6B can run on macOS systems with either:
- **Apple Silicon** (M1, M2, M3 series chips)
- **AMD GPU** (on Intel-based Macs)

| Model Variant | Memory Required | Hardware Target |
|---------------|-----------------|-----------------|
| FP16 (Half Precision) | ~13GB | Macs with sufficient RAM |
| INT4 (Quantized) | ~6GB* | Memory-constrained Macs |

> *INT4 quantization on Mac uses CPU execution only, as GPU quantization kernels require CUDA.

**Sources**: [README.md:336-337]()

### Software Requirements

#### PyTorch-Nightly Installation

MPS backend support requires PyTorch-Nightly, **not** the stable PyTorch release:

```bash
# Follow Apple's official instructions
# https://developer.apple.com/metal/pytorch
```

**Critical Version Check**: The correct version should be **`2.x.x.dev2023xxxx`**, not `2.x.x`. The presence of `.dev2023xxxx` indicates a nightly build with MPS support.

**Sources**: [README.md:329]()

---

## Model Loading Configuration

### Local Model Requirement

macOS deployment currently **only supports loading models from a local path**. Direct loading from Hugging Face Hub is not supported for MPS backend.

```mermaid
flowchart LR
    subgraph "Step 1: Download Model"
        HFHub["Hugging Face Hub<br/>THUDM/chatglm2-6b"]
        GitClone["git clone<br/>with Git LFS"]
        ManualDownload["Manual Download<br/>from Tsinghua Cloud"]
        
        HFHub --> GitClone
        HFHub --> ManualDownload
    end
    
    subgraph "Step 2: Local Storage"
        LocalDir["Local Directory<br/>/path/to/chatglm2-6b"]
        
        GitClone --> LocalDir
        ManualDownload --> LocalDir
    end
    
    subgraph "Step 3: Load with MPS"
        FromPretrained["AutoModel.from_pretrained<br/>local_path"]
        ToMPS[".to('mps')"]
        
        LocalDir --> FromPretrained
        FromPretrained --> ToMPS
    end
    
    subgraph "Step 4: Inference"
        ModelChat["model.chat(tokenizer, prompt)"]
        ToMPS --> ModelChat
    end
    
    style LocalDir fill:#e1f5ff,stroke:#333,stroke-width:2px
    style ToMPS fill:#ffe1cc,stroke:#333,stroke-width:2px
```

**Diagram**: Model loading pipeline for Mac deployment showing required local path workflow.

**Sources**: [README.md:214-230](), [README.md:331-334]()

### Basic FP16 Loading

```python
from transformers import AutoTokenizer, AutoModel

# Load from local path (required for Mac)
tokenizer = AutoTokenizer.from_pretrained(
    "your_local_path/chatglm2-6b",
    trust_remote_code=True
)

model = AutoModel.from_pretrained(
    "your_local_path/chatglm2-6b",
    trust_remote_code=True
).to('mps')  # Enable MPS backend

# Run inference
response, history = model.chat(tokenizer, "你好", history=[])
```

**Code Structure**:
- `AutoModel.from_pretrained()`: Loads model from local directory
- `.to('mps')`: Transfers model to MPS device for Metal GPU acceleration
- `trust_remote_code=True`: Required for loading ChatGLM2-6B's custom model implementation

**Sources**: [README.md:332-334]()

---

## Memory Management

### Memory Footprint Analysis

```mermaid
graph TB
    subgraph "FP16 Execution Path"
        FP16Load["FP16 Model Load<br/>13GB memory required"]
        MemoryCheck{{"Available Memory<br/>Sufficient?"}}
        GPUExec["MPS GPU Execution<br/>Normal speed"]
        VirtualMem["Virtual Memory Swap<br/>Disk I/O bottleneck"]
        
        FP16Load --> MemoryCheck
        MemoryCheck -->|"Yes (>16GB free)"| GPUExec
        MemoryCheck -->|"No (<16GB free)"| VirtualMem
    end
    
    subgraph "INT4 Fallback Path"
        INT4Load["INT4 Model Load<br/>~6GB memory"]
        NoGPUKernel["No CUDA kernels<br/>CPU execution only"]
        OpenMPCheck{{"OpenMP<br/>Installed?"}}
        ParallelCPU["Multi-core CPU<br/>with OpenMP"]
        SingleCore["Single-core CPU<br/>Very slow"]
        
        INT4Load --> NoGPUKernel
        NoGPUKernel --> OpenMPCheck
        OpenMPCheck -->|"Yes"| ParallelCPU
        OpenMPCheck -->|"No"| SingleCore
    end
    
    style VirtualMem fill:#ffcccc,stroke:#333,stroke-width:2px
    style ParallelCPU fill:#e1ffe1,stroke:#333,stroke-width:2px
    style SingleCore fill:#ffcccc,stroke:#333,stroke-width:2px
```

**Diagram**: Memory management decision tree showing execution paths based on available RAM.

**Sources**: [README.md:336-338]()

### Virtual Memory Impact

On memory-constrained Macs (e.g., 16GB MacBook Pro), if available RAM is insufficient, macOS will use **virtual memory** backed by disk storage:

| System State | Behavior | Performance Impact |
|--------------|----------|-------------------|
| Sufficient free RAM (>16GB) | MPS execution in physical RAM | Optimal inference speed |
| Low free RAM (<16GB) | Virtual memory swap to disk | **Severely degraded speed** |

**Mitigation**: Use INT4 quantized model for memory-constrained systems, accepting CPU-only execution tradeoff.

**Sources**: [README.md:336-337]()

---

## Quantization on macOS

### GPU Quantization Limitation

ChatGLM2-6B's quantization kernels (INT8/INT4) are implemented using **CUDA**, which is incompatible with macOS:

```mermaid
flowchart TD
    QuantRequest["Load INT4/INT8 Model"]
    CheckKernel{{"Quantization Kernel<br/>Implementation"}}
    CUDAKernel["CUDA Kernels<br/>cpm_kernels"]
    MPSDevice["MPS Device"]
    
    QuantRequest --> CheckKernel
    CheckKernel --> CUDAKernel
    CUDAKernel -.->|"Incompatible"| MPSDevice
    
    MPSDevice --> FallbackCPU["Automatic Fallback<br/>CPU Execution"]
    FallbackCPU --> FloatModel[".float() conversion<br/>Full precision on CPU"]
    
    style CUDAKernel fill:#ffcccc,stroke:#333,stroke-width:2px
    style FallbackCPU fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Diagram**: Quantization kernel incompatibility forcing CPU execution fallback.

**Sources**: [README.md:337-338]()

### CPU Execution with INT4

For memory-constrained Macs, use INT4 quantization with CPU execution:

```python
from transformers import AutoTokenizer, AutoModel

# Load INT4 quantized model
tokenizer = AutoTokenizer.from_pretrained(
    "your_local_path/chatglm2-6b-int4",
    trust_remote_code=True
)

model = AutoModel.from_pretrained(
    "your_local_path/chatglm2-6b-int4",
    trust_remote_code=True
).float()  # CPU execution, not .to('mps')

# Inference uses CPU with OpenMP parallelization
response, history = model.chat(tokenizer, "你好", history=[])
```

**Key Differences**:
- Use `.float()` instead of `.to('mps')`
- Model executes on CPU cores
- Performance depends on OpenMP availability

**Sources**: [README.md:321-324](), [README.md:337-338]()

---

## OpenMP Installation

### Problem: Missing OpenMP Support

macOS does not include OpenMP (`libomp`) by default. Without it, CPU execution runs on a **single core**, severely limiting performance.

**Error Symptom**:
```
clang: error: unsupported option '-fopenmp'
```

**Sources**: [FAQ.md:1-5]()

### Solution: Manual OpenMP Installation

```mermaid
flowchart LR
    CheckGCC["Identify GCC/Clang<br/>Version"]
    DownloadOMP["Download OpenMP<br/>from R-Project"]
    ExtractLib["Extract to System<br/>/usr/local/"]
    ClearCache["Clear HuggingFace<br/>Cache"]
    Verify["Verify Multi-core<br/>Execution"]
    
    CheckGCC --> DownloadOMP
    DownloadOMP --> ExtractLib
    ExtractLib --> ClearCache
    ClearCache --> Verify
    
    style ClearCache fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Diagram**: OpenMP installation and verification workflow.

**Installation Steps**:

1. **Determine GCC/Clang version**:
   ```bash
   gcc --version
   # Example output: Apple clang version 14.x.x
   ```

2. **Download matching OpenMP library**:
   ```bash
   # For GCC/Clang 14.x (adjust version as needed)
   curl -O https://mac.r-project.org/openmp/openmp-14.0.6-darwin20-Release.tar.gz
   ```

3. **Install system-wide**:
   ```bash
   sudo tar fvxz openmp-14.0.6-darwin20-Release.tar.gz -C /
   ```

4. **Verify installed files**:
   - `/usr/local/lib/libomp.dylib`
   - `/usr/local/include/ompt.h`
   - `/usr/local/include/omp.h`
   - `/usr/local/include/omp-tools.h`

5. **Clear Hugging Face cache** (if previous failures occurred):
   ```bash
   rm -rf ${HOME}/.cache/huggingface/modules/transformers_modules/chatglm2-6b-int4
   ```

**Sources**: [FAQ.md:1-16]()

### Version-Specific Downloads

Refer to the [R-Project OpenMP table](https://mac.r-project.org/openmp/) for version-specific downloads:

| GCC/Clang Version | OpenMP Archive |
|-------------------|----------------|
| 8.x | openmp-8.0.1-darwin17-Release.tar.gz |
| 11.x | openmp-12.0.1-darwin20-Release.tar.gz |
| 14.x | openmp-14.0.6-darwin20-Release.tar.gz |
| 15.x | openmp-15.0.7-darwin21-Release.tar.gz |

**Sources**: [FAQ.md:8-11]()

---

## Performance Characteristics

### Execution Mode Comparison

```mermaid
graph TD
    subgraph "FP16 on MPS GPU"
        FP16MPS["Hardware: Apple Silicon M1/M2/M3"]
        FP16Speed["Speed: GPU-accelerated<br/>Metal compute shaders"]
        FP16Mem["Memory: 13GB required"]
        
        FP16MPS --> FP16Speed
        FP16Speed --> FP16Mem
    end
    
    subgraph "INT4 on CPU"
        INT4CPU["Hardware: CPU cores only"]
        INT4Speed["Speed: Slower than GPU<br/>Parallelized with OpenMP"]
        INT4Mem["Memory: ~6GB required"]
        
        INT4CPU --> INT4Speed
        INT4Speed --> INT4Mem
    end
    
    subgraph "Performance Trade-offs"
        FP16Mem -.->|"High memory systems"| BestChoice["FP16 + MPS<br/>Optimal speed"]
        INT4Mem -.->|"Low memory systems"| AcceptableChoice["INT4 + CPU<br/>Acceptable speed"]
    end
    
    style BestChoice fill:#e1ffe1,stroke:#333,stroke-width:2px
    style AcceptableChoice fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Diagram**: Performance comparison between MPS GPU and CPU execution modes.

**Sources**: [README.md:336-340]()

### Selection Criteria

| Available RAM | Recommended Configuration | Expected Performance |
|---------------|---------------------------|---------------------|
| ≥20GB free | FP16 model + MPS backend | Optimal GPU-accelerated inference |
| 16-20GB free | FP16 model + MPS backend | Risk of virtual memory swapping |
| <16GB free | INT4 model + CPU + OpenMP | Slower but functional |

**Sources**: [README.md:336-338]()

---

## Alternative Deployment: chatglm.cpp

For macOS users seeking optimized CPU performance, the community project **chatglm.cpp** provides llama.cpp-style quantization and acceleration:

```bash
# Install chatglm.cpp (separate project)
# https://github.com/li-plus/chatglm.cpp

# Achieves real-time dialogue on Mac laptops
```

**Advantages**:
- Optimized CPU kernels for macOS
- Lower memory overhead
- Real-time inference on consumer hardware

For details, see [Community Accelerators](#3.4.5).

**Sources**: [README.md:340](), [README.md:59]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `clang: error: unsupported option '-fopenmp'` | Missing OpenMP library | Install OpenMP following [OpenMP Installation](#openmp-installation) |
| Very slow inference on INT4 | Single-core CPU execution | Verify OpenMP installation and clear cache |
| Model fails to load on MPS | Using HuggingFace Hub path | Download model locally and load from local path |
| Out of memory on FP16 | Insufficient RAM | Use INT4 model or close memory-intensive applications |
| `AttributeError` on `.to('mps')` | Wrong PyTorch version | Install PyTorch-Nightly `2.x.x.dev2023xxxx` |

**Sources**: [FAQ.md:1-16](), [README.md:327-340]()

### Verification Steps

1. **Check PyTorch version**:
   ```python
   import torch
   print(torch.__version__)  # Should be 2.x.x.dev2023xxxx
   print(torch.backends.mps.is_available())  # Should be True
   ```

2. **Verify OpenMP (for INT4)**:
   ```bash
   ls -l /usr/local/lib/libomp.dylib
   # Should exist if OpenMP is installed
   ```

3. **Test model loading**:
   ```python
   from transformers import AutoModel
   model = AutoModel.from_pretrained(
       "your_local_path/chatglm2-6b",
       trust_remote_code=True
   ).to('mps')
   print(model.device)  # Should show mps:0
   ```

**Sources**: [README.md:329](), [FAQ.md:1-16]()

---

## Summary

Mac deployment using MPS backend enables GPU-accelerated inference on Apple Silicon and AMD GPUs, but requires:
- PyTorch-Nightly installation (not stable release)
- Local model loading (no Hugging Face Hub support)
- 13GB memory for FP16 models

For memory-constrained systems, INT4 quantization provides a fallback using CPU execution with OpenMP parallelization, though GPU quantization kernels are unavailable on macOS.

**Sources**: [README.md:327-340](), [FAQ.md:1-16]()

---

