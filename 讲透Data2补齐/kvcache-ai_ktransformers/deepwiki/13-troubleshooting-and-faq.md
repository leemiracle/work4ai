<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 13 Troubleshooting and FAQ · fetched 2026-11-22 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/README.md](doc/README.md)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/en/DeepseekR1_V3_tutorial.md](doc/en/DeepseekR1_V3_tutorial.md)
- [doc/en/FAQ.md](doc/en/FAQ.md)
- [kt-kernel/python/cli/commands/version.py](kt-kernel/python/cli/commands/version.py)
- [kt-kernel/python/cli/i18n.py](kt-kernel/python/cli/i18n.py)
- [kt-kernel/python/cli/utils/environment.py](kt-kernel/python/cli/utils/environment.py)
- [kt-kernel/python/cli/utils/sglang_checker.py](kt-kernel/python/cli/utils/sglang_checker.py)

</details>



This page provides solutions to common issues encountered when installing, building, and running KTransformers. It covers both `kt-kernel` (inference) and `kt-sft` (fine-tuning) modules, addressing installation failures, runtime errors, performance problems, and model-specific issues.

---

## Installation and Environment Issues

### Unified CLI Diagnostics (`kt doctor`)

The `kt-cli` provides a built-in diagnostic tool to identify environment mismatches, missing dependencies, or hardware incompatibilities.

**Command**:
```bash
kt doctor
```

**Functionality**:
- **Python Check**: Verifies the current Python environment and version [kt-kernel/python/cli/i18n.py:122-122]().
- **Hardware Detection**: Identifies GPUs, VRAM, CPU cores, and NUMA topology [kt-kernel/python/cli/i18n.py:124-127]().
- **ISA Verification**: Specifically checks for `AVX2`, `AVX512`, and `AMX` which are critical for `kt-kernel` performance [kt-kernel/python/cli/i18n.py:138-139]().
- **Package Audit**: Checks versions of `kt-kernel`, `sglang-kt`, `torch`, and `transformers` [kt-kernel/python/cli/i18n.py:38-41]().

**Sources**: [kt-kernel/python/cli/i18n.py:120-142](), [kt-kernel/python/cli/utils/environment.py:63-72]()

---

### SGLang Installation Issues

KTransformers requires a specific fork of SGLang (`sglang-kt`) for optimal integration, particularly for features like the Triton MLA kernel [doc/en/DeepseekR1_V3_tutorial.md:96-97]().

**Problem**: `ImportError: No module named 'sglang'` or version mismatch.

**Diagnosis**:
The `kt-cli` checks for `sglang-kt` specifically to ensure the `kvcache-ai` fork is present [kt-kernel/python/cli/utils/sglang_checker.py:18-42](). It verifies if the package was installed from the fork's repository or as the `sglang-kt` package [kt-kernel/python/cli/utils/sglang_checker.py:51-53]().

**Solutions**:
1. **One-click install**: Run `./install.sh` from the root directory [kt-kernel/python/cli/utils/sglang_checker.py:195-197]().
2. **Pip install**: `pip install sglang-kt` [kt-kernel/python/cli/utils/sglang_checker.py:199-200]().
3. **Source install**: 
   ```bash
   pip install "third_party/sglang/python[all]"
   ```

**Sources**: [kt-kernel/python/cli/utils/sglang_checker.py:18-205](), [kt-kernel/python/cli/commands/version.py:18-50]()

---

### CPU Variant Detection and Overrides

`kt-kernel` uses runtime detection to load the most optimized C++ extension for your CPU.

**Logic Flow (Natural Language to Code Entities)**:

```mermaid
graph TD
    "Start_Import"["import kt_kernel"]
    "Detect_ISA"["environment.py: detect_cpu_info()"]
    "Env_Override"["Check KT_KERNEL_CPU_VARIANT"]
    "Load_Ext"["__init__.py: Load _kt_kernel_ext_{variant}"]
    "Doctor_Tool"["doctor.py: doctor_check_cpu_isa"]
    
    "Start_Import" --> "Detect_ISA"
    "Detect_ISA" --> "Env_Override"
    "Env_Override" --> |"None"| "Auto_Select"["Select based on AMX/AVX512/AVX2"]
    "Env_Override" --> |"Set"| "Manual_Select"["Force specific variant"]
    "Auto_Select" --> "Load_Ext"
    "Manual_Select" --> "Load_Ext"
    "Load_Ext" -.-> "Doctor_Tool"
```

**Common Variant Issues**:
| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `Illegal Instruction` | Binary uses AMX on non-AMX CPU | `export KT_KERNEL_CPU_VARIANT=avx512` |
| `Slow Inference` | Loaded `avx2` on `amx` CPU | Check BIOS for AMX/AVX512 enablement |
| `ModuleNotFound` | `.so` file missing for variant | Use `kt doctor` to check detected features [kt-kernel/python/cli/i18n.py:95-97]() |

**Sources**: [kt-kernel/python/cli/utils/environment.py:40-49](), [kt-kernel/python/cli/i18n.py:94-107](), [README.md:65-68]()

---

## Runtime and Performance Troubleshooting

### CUDA Out of Memory (OOM)

When running large models like DeepSeek-V3/R1 (671B) on limited VRAM (e.g., 24GB), memory pressure is high.

**Memory Optimization Rules**:
- **Expert Offloading**: KTransformers allows running the 671B model using as little as 14GB VRAM by offloading experts to DRAM [doc/en/DeepseekR1_V3_tutorial.md:52-52]().
- **KV Cache Fraction**: Adjust the proportion of VRAM allocated to the KV cache. V0.2.1 supports longer context (8K) in 24GB VRAM by integrating the Triton MLA kernel [doc/en/DeepseekR1_V3_tutorial.md:63-63]().
- **Multi-GPU**: If a single GPU OOMs, distribute the model across multiple GPUs using the multi-GPU configuration [doc/en/DeepseekR1_V3_tutorial.md:69-71]().

**Sources**: [doc/en/DeepseekR1_V3_tutorial.md:52-72](), [README.md:43-46]()

---

### Performance Bottlenecks

**Problem**: Inference speed is significantly lower than benchmarks.

**Diagnosis Tree**:

```mermaid
graph TD
    "Slow_Speed"["Low tokens/s"]
    "Check_CPU"["environment.py: CPUInfo.cores"]
    "Check_NUMA"["environment.py: CPUInfo.numa_nodes"]
    "Check_ISA"["environment.py: CPUInfo.instruction_sets"]
    
    "Slow_Speed" --> "Check_CPU"
    "Slow_Speed" --> "Check_NUMA"
    "Slow_Speed" --> "Check_ISA"
    
    "Check_CPU" --> |"Suboptimal"| "Fix: Align threads with physical cores"
    "Check_NUMA" --> |"Remote Memory Access"| "Fix: Use NUMA-aware allocation"
    "Check_ISA" --> |"AVX2 Fallback"| "Fix: Enable AMX/AVX512 in BIOS"
```

**Key Performance Factors**:
- **CPU Architecture**: AMX-based MoE kernels (V0.3+) provide significant speedups over standard implementations [doc/en/DeepseekR1_V3_tutorial.md:54-54]().
- **NUMA Topology**: On dual-socket systems, performance improves when utilizing both NUMA nodes correctly [doc/en/DeepseekR1_V3_tutorial.md:54-58]().
- **Memory Bandwidth**: Performance is often constrained by CPU memory bandwidth; ensure high-speed DRAM (e.g., DDR5-4800) is used [doc/en/DeepseekR1_V3_tutorial.md:65-78]().

**Sources**: [doc/en/DeepseekR1_V3_tutorial.md:52-78](), [kt-kernel/python/cli/utils/environment.py:40-61]()

---

## Model and Quantization FAQ

### Supported Quantization Methods

KTransformers supports multiple backends depending on hardware capabilities:

| Method | Target Hardware | Precision | Feature |
| :--- | :--- | :--- | :--- |
| **AMX-INT8** | Intel Sapphire Rapids+ | 8-bit | High-speed CPU MoE [README.md:39-39]() |
| **AMX-BF16** | Intel Sapphire Rapids+ | BF16 | Native precision [README.md:39-39]() |
| **IQ1_S/FP8** | Modern GPUs / CPUs | Mixed | Hybrid weights [README.md:43-43]() |
| **GGUF (Q4_K_M)** | General CPU | 4-bit | llama.cpp compatibility [doc/en/DeepseekR1_V3_tutorial.md:52-52]() |

**Sources**: [README.md:39-51](), [doc/en/DeepseekR1_V3_tutorial.md:52-60]()

---

### R1 "No Thinking" Issue

**Problem**: DeepSeek-R1 does not produce the `<think>` block or reasoning steps.

**Solution**:
This is often related to the prompt format or the specific quantization used. Ensure you are using the correct chat template and that the model has not been over-quantized in a way that affects its reasoning capabilities [doc/en/DeepseekR1_V3_tutorial.md:33-35]().

**Sources**: [doc/en/DeepseekR1_V3_tutorial.md:33-35]()

---

## kt-sft (Fine-Tuning) Troubleshooting

### Training Speed and Memory

**FAQ**: Why is KTransformers SFT faster than ZeRO-Offload?
**Answer**: KTransformers uses a heterogeneous training architecture that is 6-12x faster than ZeRO-Offload for large MoE models while using about half the CPU memory [README.md:100-101]().

**Common Issues**:
- **LLaMA-Factory Integration**: Ensure the environment is correctly set up using `kt-sft` mode in the CLI [kt-kernel/python/cli/i18n.py:59-59]().
- **Quantization in Training**: KTransformers supports INT8/INT4 quantization for CPU/GPU hybrid fine-tuning to fit ultra-large models [README.md:98-99]().

**Sources**: [README.md:91-103](), [kt-kernel/python/cli/i18n.py:58-60]()

---

## Common Error Messages and Solutions

| Error Message | Meaning | Solution |
| :--- | :--- | :--- |
| `SGLang is not installed` | Missing serving dependency | Run `pip install sglang-kt` or `install.sh` [kt-kernel/python/cli/utils/sglang_checker.py:191-200](). |
| `CUDA Version: Not found` | NVIDIA drivers or toolkit missing | Check `nvidia-smi` and ensure drivers are installed [kt-kernel/python/cli/utils/environment.py:192-207](). |
| `version_not_installed` | A required package is missing | Use `kt doctor` to identify the missing component [kt-kernel/python/cli/i18n.py:42-42](). |
| `Failed to install system deps` | OS package manager error | Manually install required system libraries (e.g., `libnuma-dev`) [kt-kernel/python/cli/i18n.py:90-93](). |

**Sources**: [kt-kernel/python/cli/utils/sglang_checker.py:155-205](), [kt-kernel/python/cli/i18n.py:32-107](), [kt-kernel/python/cli/utils/environment.py:192-218]()

---

