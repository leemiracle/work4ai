<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · extra page CPU Deployment · fetched 2026-11-19 -->

# CPU Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents CPU-based deployment of ChatGLM2-6B for environments without GPU hardware. CPU deployment enables inference on standard servers, workstations, and development machines at the cost of reduced inference speed. For GPU-based deployment with quantization, see [GPU Deployment & Quantization](#3.4.1). For Mac-specific deployment using the MPS backend, see [Mac Deployment (MPS Backend)](#3.4.3).

**Sources:** [README.md:315-326]()

---

## Memory Requirements and Precision Levels

CPU deployment supports two precision configurations with different memory footprints:

| Precision Level | Memory Required | Use Case | Code Reference |
|----------------|-----------------|----------|----------------|
| FP16/BF16 (Float) | ~32 GB RAM | Servers with ample memory | [README.md:319]() |
| INT4 (Quantized) | ~16 GB RAM | Memory-constrained systems | [README.md:323]() |

The quantized INT4 model provides significant memory savings while maintaining acceptable generation quality, making it suitable for deployment on consumer-grade hardware.

**Sources:** [README.md:315-326]()

---

## CPU Deployment Architecture

```mermaid
graph TB
    subgraph "Model Loading Path"
        HFRepo["Hugging Face Repository<br/>THUDM/chatglm2-6b or<br/>THUDM/chatglm2-6b-int4"]
        AutoModel["AutoModel.from_pretrained()"]
        HFRepo --> AutoModel
    end
    
    subgraph "Precision Configuration"
        AutoModel --> FloatConv["float() method<br/>FP16 → FP32 conversion"]
        FloatConv --> FP32Model["Full Precision Model<br/>~32GB RAM"]
        AutoModel --> INT4Model["INT4 Quantized Model<br/>~16GB RAM"]
    end
    
    subgraph "CPU Execution Dependencies"
        INT4Model --> GCC["gcc compiler<br/>C++ kernel compilation"]
        INT4Model --> OpenMP["openmp library<br/>CPU parallelization"]
        GCC --> CPUKernels["Compiled Quantization Kernels<br/>cpm_kernels"]
        OpenMP --> CPUKernels
    end
    
    subgraph "Inference Execution"
        FP32Model --> CPUInference["CPU Inference Thread Pool"]
        CPUKernels --> CPUInference
        CPUInference --> TokenGen["Token Generation<br/>model.chat() / model.stream_chat()"]
    end
    
    subgraph "Performance Characteristics"
        TokenGen --> SlowerSpeed["Reduced Speed<br/>vs GPU deployment"]
        TokenGen --> NoGPU["No GPU Required<br/>Broader hardware support"]
    end
```

**Diagram: CPU Deployment Data Flow and Dependencies**

This diagram illustrates the complete CPU deployment pathway from model loading through inference execution. The `AutoModel.from_pretrained()` method loads either the full-precision or INT4-quantized variant. Full-precision models require the `.float()` conversion for CPU compatibility. INT4 models depend on `gcc` and `openmp` for compiling and parallelizing CPU-optimized quantization kernels from the `cpm_kernels` module.

**Sources:** [README.md:315-326]()

---

## Loading Models for CPU Inference

### Full Precision (FP16/BF16) Loading

For systems with sufficient memory (~32GB), load the full-precision model and convert to float32:

```python
from transformers import AutoTokenizer, AutoModel

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b", trust_remote_code=True).float()
```

The `.float()` method converts the FP16/BF16 model weights to FP32, which is the standard precision for CPU inference in PyTorch. This conversion is necessary because CPU tensor operations in PyTorch default to FP32.

**Sources:** [README.md:319-320]()

### INT4 Quantized Loading

For memory-constrained systems, use the INT4-quantized model variant:

```python
from transformers import AutoTokenizer, AutoModel

tokenizer = AutoTokenizer.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True)
model = AutoModel.from_pretrained("THUDM/chatglm2-6b-int4", trust_remote_code=True).float()
```

The INT4 quantized model (`chatglm2-6b-int4`) reduces memory requirements to approximately 16GB while maintaining generation quality suitable for most conversational tasks. The `.float()` call ensures compatibility with CPU-based execution.

**Sources:** [README.md:322-324]()

---

## System Dependencies

### GCC Compiler Requirement

INT4 quantized models on CPU require a C++ compiler to build the quantization kernels at runtime. The model uses custom C++ implementations in the `cpm_kernels` module for efficient 4-bit integer operations.

**Required Component:** `gcc` (GNU Compiler Collection)

The compilation occurs automatically during model initialization when the INT4 variant is loaded. Without a compatible compiler, the model will fail to initialize with compilation errors.

**Sources:** [README.md:325]()

### OpenMP Parallelization Library

OpenMP enables multi-threaded CPU execution of the quantization kernels, providing significant performance improvements over single-threaded execution.

**Required Component:** `openmp` (Open Multi-Processing)

OpenMP allows the model to parallelize matrix operations across multiple CPU cores, which is critical for achieving acceptable inference speeds on CPU-only hardware.

**Sources:** [README.md:325](), [FAQ.md:5]()

---

## Platform-Specific Dependency Setup

```mermaid
graph LR
    subgraph "Linux Deployment"
        LinuxDist["Linux Distribution<br/>Ubuntu, CentOS, Debian"]
        LinuxDist --> LinuxCheck["Check: gcc --version"]
        LinuxCheck --> LinuxGCC["gcc 11.3.0+<br/>Pre-installed on most distros"]
        LinuxCheck --> LinuxOMP["openmp<br/>Pre-installed on most distros"]
        LinuxGCC --> LinuxReady["Ready for CPU Inference"]
        LinuxOMP --> LinuxReady
    end
    
    subgraph "Windows Deployment"
        WinSystem["Windows OS"]
        WinSystem --> TDMDownload["Download TDM-GCC<br/>jmeubank.github.io/tdm-gcc/"]
        TDMDownload --> TDMInstall["Install with openmp<br/>checkbox enabled"]
        TDMInstall --> WinGCC["gcc TDM-GCC 10.3.0+"]
        WinGCC --> WinReady["Ready for CPU Inference"]
    end
    
    subgraph "macOS Deployment"
        MacSystem["macOS<br/>Apple Silicon or Intel"]
        MacSystem --> MacIssue["Missing openmp<br/>Single-core execution"]
        MacIssue --> MacFix["Install openmp manually<br/>See FAQ Q1"]
        MacFix --> MacDownload["curl -O openmp-14.0.6<br/>from mac.r-project.org"]
        MacDownload --> MacExtract["sudo tar fvxz to /usr/local"]
        MacExtract --> MacFiles["libomp.dylib, omp.h<br/>ompt.h, omp-tools.h"]
        MacFiles --> MacCache["Clear HF cache if needed<br/>rm ~/.cache/huggingface/"]
        MacCache --> MacReady["Ready for CPU Inference"]
    end
```

**Diagram: Platform-Specific CPU Deployment Dependency Installation**

This diagram maps the dependency installation workflow for each supported platform. Linux distributions typically include both `gcc` and `openmp` by default. Windows requires TDM-GCC installation with the `openmp` option enabled during setup. macOS requires manual `openmp` installation due to the lack of native support in the system's clang compiler.

**Sources:** [README.md:325-326](), [FAQ.md:1-16]()

### Linux Configuration

Most Linux distributions include `gcc` and `openmp` by default. Verify installation:

```bash
gcc --version
# Expected: gcc (GCC) 11.3.0 or later
```

Tested environment: `gcc 11.3.0` on standard Linux distributions (Ubuntu, CentOS, Debian).

**Sources:** [README.md:325-326]()

### Windows Configuration

Windows requires TDM-GCC (a Windows port of GCC) with OpenMP support:

1. Download TDM-GCC from [https://jmeubank.github.io/tdm-gcc/](https://jmeubank.github.io/tdm-gcc/)
2. During installation, ensure the `openmp` checkbox is selected
3. Verify installation: `gcc --version` should report TDM-GCC 10.3.0 or later

Tested environment: `gcc TDM-GCC 10.3.0` on Windows 10/11.

**Sources:** [README.md:325-326]()

### macOS Configuration

macOS requires manual `openmp` installation due to the system's clang compiler lacking native OpenMP support. Without this library, the model will run but only utilize a single CPU core, severely degrading performance.

**Installation Steps:**

```bash
# Assumes gcc/clang version 14.x
# For other versions, consult https://mac.r-project.org/openmp/

curl -O https://mac.r-project.org/openmp/openmp-14.0.6-darwin20-Release.tar.gz
sudo tar fvxz openmp-14.0.6-darwin20-Release.tar.gz -C /
```

This installs the following files:
- `/usr/local/lib/libomp.dylib` (dynamic library)
- `/usr/local/include/omp.h` (header)
- `/usr/local/include/ompt.h` (header)
- `/usr/local/include/omp-tools.h` (header)

**Cache Clearing (if previous attempts failed):**

If you previously attempted to run ChatGLM2-6B on macOS without proper OpenMP installation, clear the Hugging Face transformers cache:

```bash
rm -rf ${HOME}/.cache/huggingface/modules/transformers_modules/chatglm2-6b-int4
```

**Warning:** Exercise caution with the `rm` command. Ensure you understand what is being deleted.

**Sources:** [FAQ.md:1-16](), [README.md:325-326]()

---

## Inference Execution

### Basic Chat Interface

After loading the model on CPU, use the standard `model.chat()` interface:

```python
response, history = model.chat(tokenizer, "你好", history=[])
print(response)
# Output: Model response text

# Continue conversation with history
response, history = model.chat(tokenizer, "follow-up question", history=history)
```

The inference execution on CPU follows the same API as GPU deployment, ensuring code portability across hardware configurations.

**Sources:** [README.md:197-212]()

### Streaming Generation

For real-time streaming responses on CPU:

```python
for response, history in model.stream_chat(tokenizer, "你好", history=[]):
    print(response, end="", flush=True)
```

The `model.stream_chat()` method yields partial responses as they are generated, enabling progressive UI updates in web interfaces and CLI applications.

**Sources:** [README.md:197-212]()

---

## Performance Characteristics and Expectations

### Speed Comparison

CPU inference operates significantly slower than GPU inference due to:
- Lack of parallel matrix multiplication hardware (CUDA cores/Tensor cores)
- Higher memory latency compared to GPU VRAM
- Limited memory bandwidth on standard DDR4/DDR5 RAM

Expected performance degradation: **10-50x slower** than GPU inference, depending on CPU specifications and memory configuration.

### Optimal Use Cases

CPU deployment is recommended for:
- Development and testing environments without GPU access
- Low-throughput production scenarios (< 1 request/minute)
- Batch processing workloads where latency is not critical
- Edge deployment on server-class hardware with sufficient RAM

### Optimization Considerations

To maximize CPU inference performance:
- **Use INT4 quantization** to reduce memory bandwidth requirements
- **Ensure OpenMP is properly installed** for multi-core parallelization
- **Allocate sufficient RAM** to avoid swap usage (32GB for FP32, 16GB for INT4)
- **Use batch_size=1** as CPU inference does not benefit significantly from batching

**Sources:** [README.md:315-326]()

---

## Memory Management

```mermaid
graph TB
    subgraph "Full Precision FP32"
        FP32Req["Memory Requirement:<br/>~32 GB RAM"]
        FP32Req --> FP32Load["Model weights in FP32"]
        FP32Load --> FP32KV["KV Cache allocation<br/>dialogue context"]
        FP32KV --> FP32Total["Total: 32GB+<br/>depending on context length"]
    end
    
    subgraph "INT4 Quantized"
        INT4Req["Memory Requirement:<br/>~16 GB RAM"]
        INT4Req --> INT4Weights["Compressed 4-bit weights"]
        INT4Weights --> INT4Decomp["Runtime decompression<br/>via cpm_kernels"]
        INT4Decomp --> INT4KV["KV Cache allocation<br/>reduced size"]
        INT4KV --> INT4Total["Total: 16GB+<br/>depending on context length"]
    end
    
    subgraph "System Memory Interaction"
        FP32Total --> RAMAlloc["System RAM Allocation"]
        INT4Total --> RAMAlloc
        RAMAlloc --> SwapCheck{"Sufficient<br/>RAM?"}
        SwapCheck -->|"Yes"| FastExec["Fast Execution<br/>No swapping"]
        SwapCheck -->|"No"| SlowExec["Severely Degraded<br/>Disk swap thrashing"]
    end
```

**Diagram: CPU Memory Management and Allocation**

This diagram illustrates memory allocation patterns for CPU deployment. Full-precision FP32 models require approximately 32GB for weights and KV Cache, while INT4 quantization reduces this to approximately 16GB. The system must have sufficient physical RAM to avoid disk swapping, which would severely degrade inference performance to unusable levels.

**Sources:** [README.md:315-326]()

---

## Troubleshooting

### Issue: "clang: error: unsupported option '-fopenmp'" on macOS

**Symptom:** Model initialization fails with OpenMP compilation error on macOS.

**Root Cause:** macOS clang compiler lacks native OpenMP support. The model attempts to compile multi-threaded kernels but fails due to missing `-fopenmp` compiler flag support.

**Solution:** Install OpenMP manually as documented in [macOS Configuration](#macos-configuration) section above.

**Sources:** [FAQ.md:1-16]()

### Issue: Single-Core Execution on macOS

**Symptom:** Model runs but CPU utilization shows only one core active, resulting in very slow inference.

**Root Cause:** OpenMP library not installed or not detected during kernel compilation.

**Solution:** 
1. Install OpenMP using the procedure in [macOS Configuration](#macos-configuration)
2. Clear Hugging Face cache: `rm -rf ~/.cache/huggingface/modules/transformers_modules/chatglm2-6b-int4`
3. Reload the model

**Sources:** [FAQ.md:5-16]()

### Issue: Slow Inference Performance

**Symptom:** Token generation takes multiple seconds per token.

**Possible Causes:**
1. System memory swapping to disk (insufficient RAM)
2. OpenMP not installed (single-core execution)
3. Using FP32 precision instead of INT4 quantization

**Solutions:**
- Verify sufficient free RAM: `free -h` (Linux) or Activity Monitor (macOS)
- Switch to INT4 quantized model if using FP32
- Verify OpenMP installation and multi-core utilization
- Close memory-intensive applications

**Sources:** [README.md:315-326]()

### Issue: Model Compilation Errors

**Symptom:** C++ compilation errors during model initialization.

**Root Cause:** Missing or incompatible `gcc` compiler.

**Solution:**
- **Linux:** Install gcc: `sudo apt-get install gcc g++` (Ubuntu/Debian) or `sudo yum install gcc gcc-c++` (RHEL/CentOS)
- **Windows:** Install TDM-GCC with OpenMP option enabled
- **macOS:** Install Xcode Command Line Tools: `xcode-select --install`, then install OpenMP separately

**Sources:** [README.md:325-326]()

---

## Integration with Demo Applications

CPU deployment integrates seamlessly with all demo applications in the repository:

| Demo Type | Launch Command | CPU Compatibility |
|-----------|----------------|-------------------|
| Gradio Web | `python web_demo.py` | Full support |
| Streamlit Web | `streamlit run web_demo2.py` | Full support |
| CLI | `python cli_demo.py` | Full support |
| FastAPI | `python api.py` | Full support |
| OpenAI API | `python openai_api.py` | Full support |

Modify the model loading code in each demo file to use `.float()` for CPU deployment. No other changes are required.

**Sources:** [README.md:233-300]()

---

## Performance Benchmarks

Based on the quantization impact analysis from [README.md:143-149](), INT4 quantization on CPU maintains acceptable quality:

| Metric | FP16/BF16 (GPU) | INT4 (CPU) | Delta |
|--------|-----------------|------------|-------|
| MMLU Accuracy | 45.47% | 43.13% | -2.34% |
| C-Eval Dev Accuracy | 53.57% | 50.30% | -3.27% |

The quality degradation from INT4 quantization is modest (~2-3% on major benchmarks), making it viable for most CPU deployment scenarios where GPU access is unavailable.

**Sources:** [README.md:143-149]()

---

