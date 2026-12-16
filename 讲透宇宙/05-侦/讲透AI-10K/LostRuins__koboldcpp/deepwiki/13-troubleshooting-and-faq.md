<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 13 Troubleshooting and FAQ · fetched 2026-11-19 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [embd_res/kcpp_sdui.embd](embd_res/kcpp_sdui.embd)
- [embd_res/klite.embd](embd_res/klite.embd)
- [expose.cpp](expose.cpp)
- [expose.h](expose.h)
- [gpttype_adapter.cpp](gpttype_adapter.cpp)
- [koboldcpp.py](koboldcpp.py)
- [model_adapter.cpp](model_adapter.cpp)
- [model_adapter.h](model_adapter.h)
- [otherarch/otherarch.h](otherarch/otherarch.h)
- [otherarch/sdcpp/sdtype_adapter.cpp](otherarch/sdcpp/sdtype_adapter.cpp)

</details>





This page provides solutions to common issues encountered when using KoboldCpp, along with answers to frequently asked questions. For information about initial setup and configuration, see **Installation and Setup**. For performance optimization strategies, see **Improving Performance**.

## Purpose and Scope

This document covers:
- **Common error messages** and their solutions.
- **Performance issues** and diagnostic steps.
- **Backend/hardware acceleration** problems.
- **Model loading failures** and format issues.
- **Memory and context management** errors.
- **Compilation and build** issues.
- **Frequently asked questions** about features and behavior.

---

## Common Issues and Solutions

### Model Loading Failures

#### "Failed to open model file"

**Symptom**: Error message when attempting to load a model file.

**Causes and Solutions**:

1.  **File path contains special characters or spaces**
    *   Solution: Use absolute paths without special characters, or wrap the path in quotes.
    *   Relevant code: [koboldcpp.py:32-37]() (path handling in various OS environments).
2.  **Insufficient permissions**
    *   Solution: Ensure read permissions on the model file.
    *   Check file ownership with `ls -l` (Linux/Mac) or file properties (Windows).
3.  **File corruption**
    *   Solution: Re-download the model file.
    *   Verify file size matches the expected size from the download source.

**Diagnostic Flow**:

Title: Model Loading Diagnostic
```mermaid
graph TD
    Start["Model Load Attempt"] --> CheckExists{"File exists?"}
    CheckExists -->|No| PathError["ERROR: File not found"]
    CheckExists -->|Yes| CheckPerms{"Read permission?"}
    CheckPerms -->|No| PermError["ERROR: Permission denied"]
    CheckPerms -->|Yes| CheckFormat{"Valid format?"}
    CheckFormat -->|No| FormatError["ERROR: Bad format"]
    CheckFormat -->|Yes| LoadSuccess["Model loaded successfully"]
    
    PathError --> VerifyPath["Verify file path<br/>Check for typos"]
    PermError --> FixPerms["chmod +x or<br/>run as administrator"]
    FormatError --> CheckFile["Re-download model<br/>Verify file integrity"]
```
Sources: [expose.cpp:32-40](), [model_adapter.h:142]()

---

#### "Bad file format" or "BADFORMAT"

**Symptom**: Model file is rejected during format detection.

**Root Cause**: The file format detection in `check_file_format` inspects magic numbers and file structure. Common causes:

1.  **Incomplete download** - File size doesn't match expected.
2.  **Wrong file type** - Not a GGUF/GGML model.
3.  **Corrupted file** - Damaged during transfer.

**Solution Steps**:

Title: Format Detection Logic
```mermaid
graph LR
    Detect["check_file_format"] --> ReadMagic["Read magic bytes<br/>model_adapter.h:142"]
    ReadMagic --> CheckGGUF{"Magic == GGUF?"}
    CheckGGUF -->|Yes| GGUF["FileFormat::GGUF_GENERIC"]
    CheckGGUF -->|No| CheckGGML{"Magic == 0x67676d6c?"}
    CheckGGML -->|Yes| LegacyCheck["Detect legacy format<br/>GGJT/GGHF/GGML"]
    CheckGGML -->|No| CheckVersion{"Check version<br/>numbers"}
    CheckVersion -->|Valid| OldFormat["Legacy format detected"]
    CheckVersion -->|Invalid| BadFormat["FileFormat::BADFORMAT"]
```
Sources: [model_adapter.h:17-52](), [model_adapter.h:142](), [expose.cpp:39]()

---

#### "Retry loading" messages during startup

**Symptom**: Multiple "Retrying as Legacy model" messages appear.

**Explanation**: This is **normal behavior** for legacy format models. The loader in `expose.cpp` tries multiple format versions if the initial attempt fails with `ModelLoadResult::RETRY_LOAD`.

*   **GPT-J**: Attempts formats `GPTJ_1` → `GPTJ_4` → `GPTJ_3` → `GPTJ_2`.
*   **GPT-2**: Attempts `GPT2_1` → `GPT2_3` → `GPT2_2`.
*   **NeoX**: Attempts `NEOX_1` → `NEOX_3` → `NEOX_5`.

This is implemented in `load_model` and is expected when loading older model formats.

Sources: [expose.cpp:58-152](), [model_adapter.h:76-81]()

---

### Performance Issues

#### Slow Generation Speed (< 1 token/second)

**Diagnostic Checklist**:

| Check | Command/Location | Expected Value | Fix |
| :--- | :--- | :--- | :--- |
| GPU layers offloaded | `--gpulayers` | > 0 | Set `--gpulayers 999` for full offload |
| Backend selected | Startup logs | CUDA/Vulkan/Metal | Use `--usecuda` or `--usevulkan` |
| Batch size | `--batchsize` | 512 or higher | Increase if using GPU [expose.h:63]() |
| CPU threads | `--threads` | Physical cores | Set to optimal thread count [expose.h:34]() |
| AVX2 enabled | Library name | Not "noavx2" | Use default library [Makefile:6]() |

**Performance Warning System**:
The system includes a slowness detection mechanism. If enabled via `check_slowness`, it will monitor the generation rate and suggest optimizations.

Title: Slowness Detection Flow
```mermaid
graph TD
    GenStart["gpttype_generate"] --> CheckSpeed{"check_slowness<br/>enabled?"}
    CheckSpeed -->|Yes| Monitor["Monitor token<br/>generation rate"]
    Monitor --> Slow{"Rate < threshold?"}
    Slow -->|Yes| WarnUser["Display suggestion:<br/>'Use --highpriority'"]
    Slow -->|No| Continue["Continue normally"]
    CheckSpeed -->|No| Continue
```
Sources: [gpttype_adapter.cpp:83](), [expose.h:81](), [README.md:37]()

---

### Hardware and Backend Issues

#### GPU Not Being Used (CUDA/Vulkan/Metal)

**Diagnostic Flow**:

Title: Backend Selection Troubleshooting
```mermaid
graph TD
    Start["GPU Not Used"] --> CheckLib{"Correct library<br/>loaded?"}
    CheckLib -->|No| WrongLib["koboldcpp_default<br/>instead of<br/>koboldcpp_cublas"]
    WrongLib --> FixLib["Use --usecuda flag<br/>or --usevulkan"]
    
    CheckLib -->|Yes| CheckLayers{"--gpulayers<br/>set?"}
    CheckLayers -->|No| SetLayers["Set --gpulayers 999"]
    CheckLayers -->|Yes| CheckEnv{"Environment<br/>variables?"}
    
    CheckEnv --> CUDA["CUDA_VISIBLE_DEVICES"]
    CheckEnv --> Vulkan["GGML_VK_VISIBLE_DEVICES"]
```

**Vulkan-Specific Issues**:
KoboldCpp sets the `GGML_VK_VISIBLE_DEVICES` environment variable based on `vulkan_info` inputs to control device visibility.

Sources: [koboldcpp.py:12-15](), [Makefile:103-109]()

---

#### "rocblas_initialize() failed" (AMD GPUs)

**Symptom**: Error when using HIP/ROCm backend.

**Cause**: ROCm libraries not properly initialized.

**Solution**:
1.  Verify ROCm installation: `rocm-smi`.
2.  Initialize `rocblas` at startup as seen in the adapter code.

Sources: [Makefile:151-155]()

---

### Memory Issues

#### Out of Memory Errors

**Memory Components Diagram**:

Title: Memory Allocation Overview
```mermaid
graph TB
    TotalMem["Total System Memory"] --> GPUMem["GPU Memory<br/>VRAM"]
    TotalMem --> CPUMem["CPU Memory<br/>RAM"]
    
    GPUMem --> ModelLayers["Model Layers<br/>gpulayers"]
    GPUMem --> KVCache["KV Cache<br/>max_context_length"]
    GPUMem --> ComputeGraph["Computation Graph"]
    
    CPUMem --> ModelWeights["Model Weights<br/>on CPU"]
    CPUMem --> ContextBuffer["Context Buffer"]
```

**Solutions**:

| Issue | Parameter | Action |
| :--- | :--- | :--- |
| Model too large | `--gpulayers` | Reduce layers offloaded to VRAM |
| Context too large | `--max_context_length` | Reduce context window [expose.h:36]() |
| Low VRAM mode | `--low_vram` | Enable memory optimizations [expose.h:38]() |

Sources: [expose.h:34-94](), [gpttype_adapter.cpp:143]()

---

### Multi-Modal Issues

#### Vision Models Not Loading MMProj

**Symptom**: Image recognition doesn't work; `vision_multimodal_supported` remains false.

**Diagnostic Steps**:

Title: Vision Initialization
```mermaid
graph TD
    Start["Load Vision Model"] --> CheckMMProj{"mmproj_filename<br/>specified?"}
    CheckMMProj -->|No| Error1["vision_multimodal_supported<br/>= false"]
    CheckMMProj -->|Yes| LoadClip["Initialize clip_ctx<br/>clp_ctx_v"]
    
    LoadClip --> CheckFile{"MMProj file<br/>exists?"}
    CheckFile -->|No| Error2["Failed to load<br/>MMProj"]
    CheckFile -->|Yes| CheckArch{"Architecture<br/>matches model?"}
    
    CheckArch -->|No| Error3["MMProj mismatch"]
    CheckArch -->|Yes| Success["vision_multimodal_supported<br/>= true"]
```
Sources: [gpttype_adapter.cpp:77](), [gpttype_adapter.cpp:151](), [koboldcpp.py:151]()

---

## Frequently Asked Questions

**Q: What model formats are supported?**
A: KoboldCpp supports GGUF (recommended), and legacy GGML, GGJT, GPTJ, GPT-2, NeoX, MPT, and RWKV formats. Detection is handled by `check_file_format`.
Sources: [model_adapter.h:17-52](), [model_adapter.h:142]()

**Q: How do I enable image generation?**
A: Provide a Stable Diffusion model path via the command line or UI. The `sdtype_adapter` handles the loading and generation.
Sources: [model_adapter.h:113-116](), [expose.h:189-207]()

**Q: Can I use LoRA adapters?**
A: Yes, use the `--lora` flag. The system supports applying LoRA multipliers at runtime.
Sources: [expose.h:42](), [expose.h:87]()

**Q: What are the possible stop reasons for generation?**
A: Stop reasons are defined in the `stop_reason` enum:
*   `OUT_OF_TOKENS` (0)
*   `EOS_TOKEN_HIT` (1)
*   `CUSTOM_STOPPER` (2)
*   `ERROR_ENCOUNTERED` (-2)
Sources: [expose.h:20-27]()

**Q: How do I use Speculative Decoding?**
A: Provide a smaller `draftmodel_filename`. The system uses the draft model to predict tokens which are then verified by the main model.
Sources: [expose.h:43](), [gpttype_adapter.cpp:78]()

---

## Error Code Reference

### Stop Reasons (`stop_reason`)

| Code | Name | Meaning |
| :--- | :--- | :--- |
| -2 | `ERROR_ENCOUNTERED` | A fatal error occurred during inference. |
| -1 | `INVALID` | The stop reason has not been set. |
| 0 | `OUT_OF_TOKENS` | Generation reached the `max_length` limit. |
| 1 | `EOS_TOKEN_HIT` | The model generated an End-Of-Sentence token. |
| 2 | `CUSTOM_STOPPER` | A user-defined stop sequence was matched. |

Sources: [expose.h:20-27]()

---

