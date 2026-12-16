<!-- source: DeepWiki mcp.deepwiki.com · repo pnnbao97/VieNeu-TTS · page 12 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .env.example
- Makefile
- README.md
- docker/Dockerfile.gpu
- docs/CUSTOM_MODEL_USAGE.md
- docs/Deploy.md
- docs/Deploy.vi.md
- docs/makefile_usage.md
- docs/makefile_usage.vi.md

</details>



This page provides technical solutions for common issues encountered when installing, configuring, and running VieNeu-TTS. It covers runtime errors, dependency failures, hardware compatibility problems, and performance bottlenecks across all supported backends (v3 Turbo, Standard, Fast, and XPU).

**Scope**: This guide focuses on identifying and resolving issues within the `Vieneu` factory initialization, backend engines, and deployment environments.

---

## Common Issues Overview

The following diagram maps common error messages to their root causes and the specific code entities responsible for handling or generating them.

### Error-to-Code Mapping
```mermaid
graph TB
    subgraph "Error Categories"
        DependencyErrors["Dependency Errors<br/>Missing tools or libraries"]
        HardwareErrors["Hardware Errors<br/>GPU/CUDA/XPU issues"]
        RuntimeErrors["Runtime Errors<br/>During synthesis"]
        DockerErrors["Containerization Errors<br/>Environment isolation"]
    end
    
    subgraph "Specific Issues"
        EspeakError["eSpeak library not found<br/>PHONEMIZER_ESPEAK_LIBRARY"]
        CudaPathError["CUDA_PATH not found<br/>LMDeploy requirement"]
        OOMError["CUDA Out of Memory<br/>Batch size too large"]
        XPUError["XPU device not available<br/>Intel GPU driver"]
        LoRACacheError["LoRA merge failed<br/>Cache corruption"]
        DockerGPUError["GPU not detected<br/>nvidia-container-toolkit"]
    end
    
    subgraph "Code Entities"
        PhonemizeText["vieneu_utils/phonemize_text.py<br/>phonemize_batch()"]
        FastVieNeuTTS["vieneu/fast.py<br/>FastVieNeuTTS.__init__"]
        V3TurboBatch["_v3_turbo_engine/batch_engine.py<br/>V3TurboBatchEngine"]
        XPUVieNeuTTS["vieneu/core_xpu.py<br/>XPUVieNeuTTS"]
        CustomModelUI["apps/gradio_main.py<br/>load_model() / merged_models_cache"]
        DockerfileGPU["docker/Dockerfile.gpu<br/>ENV PHONEMIZER_ESPEAK_LIBRARY"]
    end
    
    DependencyErrors --> EspeakError
    HardwareErrors --> CudaPathError
    HardwareErrors --> OOMError
    HardwareErrors --> XPUError
    RuntimeErrors --> LoRACacheError
    DockerErrors --> DockerGPUError
    
    EspeakError --> PhonemizeText
    CudaPathError --> FastVieNeuTTS
    OOMError --> V3TurboBatch
    XPUError --> XPUVieNeuTTS
    LoRACacheError --> CustomModelUI
    DockerGPUError --> DockerfileGPU
```
**Sources**: [vieneu/fast.py:1-50](), [vieneu/core_xpu.py:1-40](), [apps/gradio_main.py:101-293](), [docker/Dockerfile.gpu:1-24]()

---

## Troubleshooting Decision Tree

Use this logic flow to diagnose the system state based on observed behavior.

### Diagnostic Flow
```mermaid
graph TD
    Start["Issue Type?"]
    Start --> Install["Installation/Setup"]
    Start --> Running["Application Start/Load"]
    Start --> Performance["Speed/Latency"]
    
    Install --> CheckPython["Python >= 3.12?"]
    CheckPython -->|No| FixPython["Install Python 3.12<br/>(Makefile:151-157)"]
    CheckPython -->|Yes| CheckEspeak["eSpeak NG installed?"]
    CheckEspeak -->|No| FixEspeak["Run: make espeak<br/>(Makefile:87-106)"]
    
    Running --> Backend["Backend Type?"]
    Backend --> V3Turbo["v3 Turbo"]
    Backend --> Fast["Fast (LMDeploy)"]
    Backend --> XPU["XPU (Intel)"]
    
    V3Turbo -->|ONNX Fail| CheckONNX["Check onnxruntime-gpu<br/>vs onnxruntime"]
    Fast -->|Init Fail| CheckCUDA["Check CUDA_PATH<br/>(FastVieNeuTTS fallback)"]
    XPU -->|Not Found| CheckIntel["Check torch.xpu<br/>(core_xpu.py)"]
    
    Performance -->|Slow| CheckBatch["Using Batching?"]
    CheckBatch -->|No| EnableBatch["Use infer_batch<br/>(V3TurboBatchEngine)"]
    CheckBatch -->|Yes| CheckQuant["Check Quantization<br/>(GGUF Q4 vs Q8)"]
```
**Sources**: [Makefile:1-157](), [vieneu/core_xpu.py:1-30](), [vieneu/fast.py:60-90]()

---

## eSpeak NG Library Not Found

### Symptom
`RuntimeError: espeak-ng not found` or `OSError: cannot load library 'libespeak-ng.so'`.

### Implementation Detail
The `phonemizer` library, utilized in `vieneu_utils/phonemize_text.py`, requires the `eSpeak NG` system binary. The project looks for the library path in the `PHONEMIZER_ESPEAK_LIBRARY` environment variable.

### Solutions
1. **Automated Setup**: Run `make espeak` [Makefile:87-106](). This detects the OS (Msys, Darwin, Apt, Pacman) and installs the appropriate version.
2. **Docker Environment**: The `Dockerfile.gpu` explicitly sets `ENV PHONEMIZER_ESPEAK_LIBRARY=/usr/lib/x86_64-linux-gnu/libespeak-ng.so.1` [docker/Dockerfile.gpu:7-7](). Ensure your local `.env` matches your system path if not using Docker.
3. **Manual Config**: Update your `.env` file based on the example [.env.example:22-22]().

**Sources**: [Makefile:87-106](), [docker/Dockerfile.gpu:7-7](), [.env.example:22-22]()

---

## CUDA Path and LMDeploy Fallback

### Symptom
`FastVieNeuTTS` fails to initialize, or the system logs show a fallback to the standard backend.

### Implementation Detail
`FastVieNeuTTS` relies on `lmdeploy`'s `TurbomindEngine`. If `lmdeploy` cannot find the CUDA toolkit or if there is a version mismatch, the `Vieneu` factory may fall back to `VieNeuTTS` (Standard Engine).

### Solutions
1. **Environment Variable**: Ensure `CUDA_PATH` is set and points to a valid NVIDIA Toolkit installation (v12.8 recommended for `Dockerfile.gpu` compatibility [docker/Dockerfile.gpu:1-1]()).
2. **LMDeploy Initialization**: Verify the `TurbomindEngine` configuration in `FastVieNeuTTS`. If using custom models, ensure the `model_path` contains the required `config.json` and `tokenizer.model` files.
3. **Manual Fallback Check**: If `vieneu-web` starts but performance is slow, check if the UI is using the "Standard" backbone instead of "Fast (LMDeploy)".

**Sources**: [vieneu/fast.py:1-60](), [docker/Dockerfile.gpu:1-1](), [apps/gradio_main.py:101-160]()

---

## OOM Errors during Batch Processing

### Symptom
`torch.cuda.OutOfMemoryError` during long text synthesis or multi-speaker conversation.

### Implementation Detail
`V3TurboBatchEngine` and `FastVieNeuTTS` utilize batch processing to increase throughput. Memory consumption scales with `batch_size` and the `cache_max_entry_count` (in LMDeploy).

### Solutions
1. **Reduce Batch Size**: In `apps/gradio_main.py`, the `synthesize_speech` and `synthesize_conversation` functions allow adjusting the batching strategy. For v3 Turbo, the maximum recommended batch is 32 [README.md:21-21]().
2. **LMDeploy Memory Policy**: Adjust `quant_policy` (e.g., to `4` or `8` for KV cache quantization) and `cache_max_entry_count` in the `FastVieNeuTTS` constructor.
3. **Text Chunking**: The system uses `normalize_to_chunks` to split long text. If a single chunk is too large, it may cause OOM. Check the chunking logic in `vieneu_utils/phonemize_text.py`.

**Sources**: [README.md:21-21](), [vieneu/fast.py:30-50](), [apps/gradio_main.py:330-400]()

---

## Docker GPU Not Detected

### Symptom
`docker compose --profile gpu up` starts the container, but the application reports "CPU mode" or fails to find `cuda`.

### Implementation Detail
The `docker-compose.yml` uses the `nvidia` driver capability. This requires the `nvidia-container-toolkit` to be installed on the host.

### Solutions
1. **Verify Toolkit**: Run `docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi` as described in the deployment guide [docs/Deploy.md:163-169]().
2. **Compose Profile**: Ensure you are using the `--profile gpu` flag [Makefile:130-130]().
3. **Runtime Configuration**: The `Dockerfile.gpu` uses `nvidia/cuda:12.8.0-runtime-ubuntu24.04` as a base [docker/Dockerfile.gpu:1-1](). Ensure your host drivers support CUDA 12.8.

**Sources**: [docs/Deploy.md:163-169](), [Makefile:130-130](), [docker/Dockerfile.gpu:1-1]()

---

## LoRA Merge and Cache Issues

### Symptom
Custom LoRA models fail to load, or the synthesized voice does not match the reference.

### Implementation Detail
The Gradio UI provides a mechanism to merge LoRA adapters with base models, storing the result in `merged_models_cache/` [docs/CUSTOM_MODEL_USAGE.md:41-41]().

### Solutions
1. **Clear Cache**: If a merge was interrupted, the files in `merged_models_cache/` might be corrupted. Delete the specific model folder and retry [docs/CUSTOM_MODEL_USAGE.md:68-73]().
2. **Base Model Mismatch**: Ensure the `Base Model` selected in the UI matches the architecture the LoRA was trained on (e.g., 0.3B LoRA cannot be merged with 0.5B base) [docs/CUSTOM_MODEL_USAGE.md:76-77]().
3. **Private Repos**: If using a private HuggingFace repo, ensure the `HF_TOKEN` is correctly provided in the UI or environment [docs/CUSTOM_MODEL_USAGE.md:78-80]().

**Sources**: [docs/CUSTOM_MODEL_USAGE.md:41-80]()

---

## XPU Device Not Available

### Symptom
`XPUVieNeuTTS` fails to initialize on Intel Arc GPUs.

### Implementation Detail
`XPUVieNeuTTS` in `vieneu/core_xpu.py` explicitly checks for `torch.xpu.is_available()`.

### Solutions
1. **Environment Check**: Run `make check` to see if the Intel GPU is detected [Makefile:140-150]().
2. **Drivers/Extensions**: Ensure `intel-extension-for-pytorch` is installed. Use the provided `setup_xpu_uv.bat` for Windows environments.
3. **Device Validation**: The engine forces `self.device = "xpu"` [vieneu/core_xpu.py:20-25](). If this fails, the system will not fall back to CPU automatically to prevent silent performance degradation.

**Sources**: [vieneu/core_xpu.py:1-30](), [Makefile:140-150]()

---

## Model Download Failures

### Symptom
`huggingface_hub.utils._errors.RepositoryNotFoundError` or slow downloads.

### Solutions
1. **Cache Path**: The system uses `HF_HOME` for caching. Ensure the directory is writable. In Docker, this is mapped to `/root/.cache/huggingface` [docker/Dockerfile.gpu:6-6]().
2. **Connectivity**: If the HuggingFace Hub is unreachable, you can manually download models and point the `backbone_repo` or `Custom Model ID` to the local folder path [docs/CUSTOM_MODEL_USAGE.md:29-30]().
3. **Incomplete Downloads**: If a download is interrupted, `uv` or `huggingface-cli` might leave partial files. Clear the specific blob in the HF cache.

**Sources**: [docker/Dockerfile.gpu:6-6](), [docs/CUSTOM_MODEL_USAGE.md:29-30]()

---

