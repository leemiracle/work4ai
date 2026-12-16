<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides an overview of the initial setup process for PersonaLive. It covers the prerequisites, setup workflow, and verification steps needed to run portrait animation inference. The setup process involves three main stages: environment installation, model weight acquisition, and optional optimization setup.

For detailed step-by-step installation instructions, see [Installation](#2.1). For weight download procedures, see [Model Weights Setup](#2.2). For your first animation generation, see [Quick Start Guide](#2.3).

## Prerequisites and System Requirements

PersonaLive requires specific hardware and software prerequisites before beginning the setup process.

### Hardware Requirements

| Component | Minimum Requirement | Notes |
|-----------|-------------------|-------|
| GPU | NVIDIA GPU with ~12GB VRAM | RTX 3090, RTX 4090, A100, H100, or equivalent |
| RAM | 16GB+ | System memory for data loading |
| Disk Space | ~30GB | For weights, dependencies, and ONNX/TensorRT models |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10 | Core runtime environment |
| CUDA | 11.8+ or 12.1+ | GPU acceleration |
| conda/miniconda | Latest | Environment management |
| Node.js | 18+ | Frontend build (online mode only) |
| npm | Latest | Frontend dependencies (online mode only) |

**Sources:** [README.md:40-53](), [README.md:109-113](), [README.md:117-123]()

## Setup Overview

The PersonaLive setup process follows a staged approach with optional optimization paths. Each stage builds upon the previous one, enabling users to start quickly and optimize later.

```mermaid
graph TB
    subgraph "Stage 1: Base Environment"
        Clone["git clone<br/>GVCLab/PersonaLive"]
        CondaEnv["conda create -n personalive<br/>python=3.10"]
        BaseReq["pip install -r<br/>requirements_base.txt"]
    end
    
    subgraph "Stage 2: Model Weights"
        WeightChoice{"Weight Download<br/>Method"}
        AutoDL["python tools/download_weights.py<br/>(Automatic)"]
        ManualDL["Manual Download<br/>(Google Drive/Baidu/ModelScope)"]
        WeightOrg["Organize in<br/>pretrained_weights/"]
    end
    
    subgraph "Stage 3: Inference Mode Setup"
        ModeChoice{"Inference Mode"}
        OfflineReady["Offline Ready<br/>inference_offline.py"]
        WebSetup["Frontend Build<br/>source web_start.sh"]
        OnlineReady["Online Ready<br/>inference_online.py"]
    end
    
    subgraph "Stage 4: Optimization (Optional)"
        OptChoice{"Optimization Level"}
        XFormers["xformers<br/>(Memory Efficient)"]
        TRTSetup["requirements_trt.txt<br/>torch2trt.py"]
        TRTReady["TensorRT Engines<br/>~2x Speed"]
    end
    
    Clone --> CondaEnv
    CondaEnv --> BaseReq
    
    BaseReq --> WeightChoice
    WeightChoice --> AutoDL
    WeightChoice --> ManualDL
    AutoDL --> WeightOrg
    ManualDL --> WeightOrg
    
    WeightOrg --> ModeChoice
    ModeChoice --> OfflineReady
    ModeChoice --> WebSetup
    WebSetup --> OnlineReady
    
    OfflineReady --> OptChoice
    OnlineReady --> OptChoice
    OptChoice --> XFormers
    OptChoice --> TRTSetup
    TRTSetup --> TRTReady
    
    XFormers -.enables.-> OfflineReady
    XFormers -.enables.-> OnlineReady
    TRTReady -.enables.-> OfflineReady
    TRTReady -.enables.-> OnlineReady
```

**Diagram: PersonaLive Setup Workflow**

**Sources:** [README.md:40-60](), [README.md:96-147]()

## Setup Stages and File Mapping

The following table maps each setup stage to the specific files, commands, and outputs involved:

| Stage | Files/Scripts | Commands | Outputs | Duration |
|-------|--------------|----------|---------|----------|
| **Environment** | `requirements_base.txt` | `conda create`, `pip install` | Conda environment `personalive` | ~5 min |
| **Weights (Auto)** | `tools/download_weights.py` | `python tools/download_weights.py` | `pretrained_weights/*` | ~20 min |
| **Weights (Manual)** | N/A | Download & extract archives | `pretrained_weights/*` | ~10 min |
| **Web Frontend** | `web_start.sh`, `webcam/frontend/*` | `source web_start.sh` | `webcam/frontend/build/*` | ~3 min |
| **TensorRT** | `requirements_trt.txt`, `torch2trt.py` | `pip install`, `python torch2trt.py` | `pretrained_weights/tensorrt/*.engine` | ~25 min |

**Sources:** [README.md:40-148]()

## Inference Mode Selection

After completing the base setup (Stages 1-2), you can choose between two inference modes depending on your use case:

```mermaid
graph LR
    subgraph "Setup Complete"
        BaseEnv["Base Environment<br/>+ Model Weights"]
    end
    
    subgraph "Offline Mode"
        OfflineScript["inference_offline.py"]
        OfflineConfig["configs/personalive_offline.yaml"]
        
        OfflineOpts["Options:<br/>--L (max frames)<br/>--use_xformers<br/>--stream_gen<br/>--reference_image<br/>--driving_video"]
        
        OfflineOut["Output:<br/>Fixed-length video file<br/>in output/"]
    end
    
    subgraph "Online Mode"
        WebBuild["source web_start.sh<br/>(first time only)"]
        OnlineScript["inference_online.py"]
        OnlineConfig["configs/personalive_online.yaml"]
        
        OnlineOpts["Options:<br/>--acceleration<br/>(none/xformers/tensorrt)<br/>--port 7860"]
        
        OnlineOut["Output:<br/>WebSocket stream<br/>at http://0.0.0.0:7860"]
    end
    
    BaseEnv --> OfflineScript
    BaseEnv --> WebBuild
    
    OfflineScript --> OfflineConfig
    OfflineConfig --> OfflineOpts
    OfflineOpts --> OfflineOut
    
    WebBuild --> OnlineScript
    OnlineScript --> OnlineConfig
    OnlineConfig --> OnlineOpts
    OnlineOpts --> OnlineOut
```

**Diagram: Inference Mode Entry Points**

### Offline Mode Characteristics

- **Entry point:** `inference_offline.py`
- **Use case:** Batch video generation, fixed-length output
- **Configuration:** `configs/personalive_offline.yaml`
- **Memory:** Supports streaming strategy (`--stream_gen`) for 12GB VRAM
- **Output:** Video file saved to `output/` directory
- **Acceleration:** xformers (default) or TensorRT (if built)

### Online Mode Characteristics

- **Entry point:** `inference_online.py`
- **Use case:** Real-time webcam streaming, interactive animation
- **Configuration:** `configs/personalive_online.yaml`
- **Requirements:** Web frontend built via `web_start.sh`
- **Output:** Live stream via WebSocket, browser UI at port 7860
- **Acceleration:** none (RTX 50-series), xformers, or TensorRT

**Sources:** [README.md:96-113](), [README.md:115-163]()

## Weight Directory Structure

After completing Stage 2 (Model Weights Setup), the `pretrained_weights/` directory must contain the following structure:

```mermaid
graph TB
    Root["pretrained_weights/"]
    
    subgraph "PersonaLive Components"
        PL["personalive/"]
        DenUNet["denoising_unet.pth"]
        MotEnc["motion_encoder.pth"]
        MotExt["motion_extractor.pth"]
        PoseG["pose_guider.pth"]
        RefUNet["reference_unet.pth"]
        TempMod["temporal_module.pth"]
    end
    
    subgraph "Base Models"
        VAEDir["sd-vae-ft-mse/"]
        VAEBin["diffusion_pytorch_model.bin"]
        VAECfg["config.json"]
        
        SDDir["sd-image-variations-diffusers/"]
        ImgEnc["image_encoder/"]
        UNetDir["unet/"]
        ModelIdx["model_index.json"]
    end
    
    subgraph "Optional Optimized Models"
        ONNXDir["onnx/"]
        ONNXUNet["unet_opt/unet_opt.onnx"]
        
        TRTDir["tensorrt/"]
        TRTEngine["unet_work.engine"]
    end
    
    Root --> PL
    Root --> VAEDir
    Root --> SDDir
    Root --> ONNXDir
    Root --> TRTDir
    
    PL --> DenUNet
    PL --> MotEnc
    PL --> MotExt
    PL --> PoseG
    PL --> RefUNet
    PL --> TempMod
    
    VAEDir --> VAEBin
    VAEDir --> VAECfg
    
    SDDir --> ImgEnc
    SDDir --> UNetDir
    SDDir --> ModelIdx
    
    ONNXDir --> ONNXUNet
    TRTDir --> TRTEngine
```

**Diagram: pretrained_weights Directory Structure**

The automatic download script (`tools/download_weights.py`) creates this structure by fetching from three Hugging Face repositories:
- `lambdalabs/sd-image-variations-diffusers` → `sd-image-variations-diffusers/`
- `stabilityai/sd-vae-ft-mse` → `sd-vae-ft-mse/`
- `huaichang/PersonaLive` → `personalive/`

The `onnx/` and `tensorrt/` directories are populated by `torch2trt.py` during optional TensorRT optimization.

**Sources:** [README.md:56-94](), [README.md:125-147]()

## Acceleration Options and Requirements

PersonaLive provides three acceleration levels with different setup requirements and performance characteristics:

| Acceleration | Setup Requirements | Performance | Compatibility | Use When |
|--------------|-------------------|-------------|---------------|----------|
| **none** | Base environment only | Baseline | RTX 50-series (Blackwell) | Testing or newest GPUs |
| **xformers** | Base environment (included) | Memory efficient | Most GPUs (except RTX 50) | Standard operation, 12GB VRAM |
| **tensorrt** | `requirements_trt.txt`<br/>`torch2trt.py` | ~2x speed improvement | Requires local build | Maximum performance |

### Acceleration Implementation Mapping

```mermaid
graph TB
    subgraph "Acceleration Selection"
        CLIArg["--acceleration flag<br/>(inference_online.py)"]
        CLIXF["--use_xformers flag<br/>(inference_offline.py)"]
    end
    
    subgraph "Configuration Files"
        OnlineCfg["personalive_online.yaml:<br/>acceleration: none/xformers/tensorrt"]
        OfflineCfg["personalive_offline.yaml:<br/>use_xformers: true/false"]
    end
    
    subgraph "Wrapper Selection"
        WrapperPy["src/wrapper.py:<br/>PersonaLive class"]
        WrapperTRT["src/wrapper_trt.py:<br/>PersonaLiveTRT class"]
    end
    
    subgraph "Model Loading"
        PyTorchModels["PyTorch .pth files<br/>pretrained_weights/personalive/"]
        TRTEngines["TensorRT .engine<br/>pretrained_weights/tensorrt/"]
    end
    
    CLIArg --> OnlineCfg
    CLIXF --> OfflineCfg
    
    OnlineCfg -->|none or xformers| WrapperPy
    OnlineCfg -->|tensorrt| WrapperTRT
    OfflineCfg --> WrapperPy
    
    WrapperPy --> PyTorchModels
    WrapperTRT --> TRTEngines
    WrapperTRT --> PyTorchModels
```

**Diagram: Acceleration Option Implementation**

**Notes:**
- xformers acceleration is enabled by default in offline mode (`--use_xformers True`)
- RTX 50-series (Blackwell architecture) users must disable xformers: `--use_xformers False`
- TensorRT engines are device-specific and must be rebuilt locally via `torch2trt.py`
- TensorRT conversion takes ~20 minutes and produces models in `pretrained_weights/tensorrt/`

**Sources:** [README.md:104-113](), [README.md:125-147](), [README.md:149-152]()

## Verification Steps

After completing the setup stages, verify your installation with these quick checks:

### 1. Environment Verification

```bash
conda activate personalive
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA Available: {torch.cuda.is_available()}')"
```

Expected output:
- PyTorch version 2.x
- CUDA Available: True

### 2. Weight Verification

```bash
ls pretrained_weights/personalive/
ls pretrained_weights/sd-vae-ft-mse/
ls pretrained_weights/sd-image-variations-diffusers/
```

Expected: All directories exist with `.pth` and `.bin` files

### 3. Offline Mode Verification

```bash
python inference_offline.py -L 10
```

Expected: Generates 10-frame video in `output/` directory without errors

### 4. Online Mode Verification (if web frontend built)

```bash
python inference_online.py --acceleration none
# Open http://localhost:7860 in browser
```

Expected: Web interface loads with upload and animation controls

**Sources:** [README.md:96-163]()

## Common Setup Scenarios

The following table shows typical setup paths for different use cases:

| Use Case | Required Stages | Commands | Total Time |
|----------|----------------|----------|------------|
| **Quick Test** | 1, 2, Offline | Base install + weight download | ~25 min |
| **Web Demo** | 1, 2, Web Frontend, Online | Add `web_start.sh` | ~30 min |
| **Production (Optimized)** | All stages + TensorRT | Full installation | ~50 min |
| **Development** | 1, 2, Offline (no TensorRT) | Minimal setup | ~25 min |

## Platform-Specific Notes

### RTX 50-Series (Blackwell Architecture)

Due to xformers incompatibility, always use:
```bash
python inference_offline.py --use_xformers False
python inference_online.py --acceleration none
```

For detailed guidance, see community contribution in [README.md:169]().

### Windows Users

- TensorRT conversion on Windows may require additional steps
- See community discussions linked in [README.md:171]()
- Consider using WSL2 for easier setup

### H100 Users

The included TensorRT engine (`pretrained_weights/tensorrt/unet_work.engine`) was built on H100 but should still be rebuilt locally:
```bash
python torch2trt.py
```

This ensures optimal performance and compatibility.

**Sources:** [README.md:109-113](), [README.md:147](), [README.md:165-176]()

## Next Steps

After completing the setup verification:

1. **For detailed installation:** See [Installation](#2.1) for step-by-step commands and troubleshooting
2. **For weight management:** See [Model Weights Setup](#2.2) for download options and organization
3. **For first animation:** See [Quick Start Guide](#2.3) for example workflows
4. **For offline processing:** See [Offline Inference](#4.1) for command-line parameters
5. **For real-time streaming:** See [Online Inference](#4.2) for WebUI usage
6. **For optimization:** See [Acceleration and Optimization](#4.3) for TensorRT details

**Sources:** [README.md:40-163]()

---

