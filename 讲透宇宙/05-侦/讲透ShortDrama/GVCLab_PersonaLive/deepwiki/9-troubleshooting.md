<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 9 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/demo_1.gif
- assets/demo_2.gif
- torch2trt.py

</details>



This page provides solutions to common issues encountered when setting up and running PersonaLive. It covers installation problems, runtime errors, performance issues, and hardware-specific compatibility concerns. For general setup instructions, see [Getting Started](#2). For configuration options that may affect behavior, see [Configuration](#7).

---

## Common Issue Categories

The following diagram maps common symptoms to their likely root causes and resolution paths:

```mermaid
graph TD
    Start["Issue Encountered"]
    
    Start --> InstallPhase{"During Installation?"}
    Start --> WeightPhase{"During Weight Download?"}
    Start --> ConversionPhase{"During TensorRT Conversion?"}
    Start --> RuntimePhase{"During Inference?"}
    Start --> PerfPhase{"Performance/Quality Issue?"}
    
    InstallPhase --> DepsIssue["Dependency Conflicts"]
    InstallPhase --> PyCUDAIssue["PyCUDA Build Failure"]
    InstallPhase --> NodeIssue["Node.js/Frontend Build"]
    
    WeightPhase --> HFTimeout["HuggingFace Timeout"]
    WeightPhase --> MissingWeights["Missing Files"]
    
    ConversionPhase --> OOMConversion["Out of Memory"]
    ConversionPhase --> TRTVersion["TensorRT Version"]
    ConversionPhase --> DeviceSpecific["Device-Specific Build"]
    
    RuntimePhase --> OOMRuntime["CUDA Out of Memory"]
    RuntimePhase --> XFormersError["xformers Crash"]
    RuntimePhase --> ModelLoadError["Model Load Error"]
    RuntimePhase --> WebSocketError["WebSocket Connection"]
    
    PerfPhase --> HighLatency["High Latency"]
    PerfPhase --> PoorQuality["Poor Output Quality"]
    PerfPhase --> GPUUtil["Low GPU Utilization"]
```

**Sources:** [README.md:109-147](), [README.md:160-163]()

---

## Installation Issues

### Dependency Conflicts

**Symptom:** Package version conflicts during `pip install -r requirements_base.txt` or `requirements_trt.txt`.

**Common Causes:**
- Existing conda environment with incompatible packages
- Python version mismatch (PersonaLive requires Python 3.10)
- Conflicting PyTorch/CUDA versions

**Solutions:**

1. **Create fresh conda environment:**
   ```bash
   conda create -n personalive python=3.10 -y
   conda activate personalive
   ```

2. **Install base dependencies first:**
   ```bash
   pip install -r requirements_base.txt
   ```

3. **For TensorRT, install PyCUDA separately if needed** (see next section).

**Sources:** [README.md:42-53]()

---

### PyCUDA Build Failure

**Symptom:** Error message "Failed to build wheel for pycuda" during TensorRT dependency installation.

**Root Cause:** PyCUDA requires compilation, which may fail on systems without proper build tools.

**Solution:**

Install PyCUDA via conda instead of pip:

```bash
# Install PyCUDA from conda-forge
conda install -c conda-forge pycuda "numpy<2.0"

# Edit requirements_trt.txt and comment out or remove the line:
# pycuda==2024.1.2

# Then install remaining TensorRT dependencies
pip install -r requirements_trt.txt
```

**Verification:**
```bash
python -c "import pycuda; print('PyCUDA installed successfully')"
```

**Sources:** [README.md:134-146]()

---

### Node.js and Frontend Build Issues

**Symptom:** Frontend fails to build when running `web_start.sh`.

**Common Causes:**
- Node.js version < 18
- npm cache corruption
- Missing frontend dependencies

**Solutions:**

1. **Verify Node.js version:**
   ```bash
   node --version  # Should be 18.x or higher
   ```

2. **Install Node.js 18+ if needed:**
   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
   nvm install 18
   nvm use 18
   ```

3. **Clean and rebuild frontend:**
   ```bash
   cd webcam/frontend
   rm -rf node_modules package-lock.json
   npm install
   npm run build
   ```

**Sources:** [README.md:116-123]()

---

## Weight Download Issues

### HuggingFace Connection Timeout

**Symptom:** `download_weights.py` hangs or times out when downloading from HuggingFace Hub.

**Solutions:**

1. **Use alternative download source:**
   - Google Drive: [README.md:64]()
   - Baidu Netdisk: [README.md:64]()
   - ModelScope: [README.md:64]()

2. **Manual download and placement:**
   - Download weights from alternative source
   - Extract to `pretrained_weights/` directory
   - Verify structure matches [README.md:66-94]()

3. **Configure HuggingFace cache (for automated download):**
   ```bash
   export HF_HOME=/path/to/large/storage
   export HF_HUB_ENABLE_HF_TRANSFER=1
   python tools/download_weights.py
   ```

**Sources:** [README.md:55-65]()

---

### Missing or Corrupted Weight Files

**Symptom:** Model load errors referencing missing `.pth`, `.bin`, or `.json` files.

The following diagram shows the expected directory structure and key files that must be present:

```mermaid
graph TB
    Root["pretrained_weights/"]
    
    Root --> SD["sd-image-variations-diffusers/"]
    Root --> VAE["sd-vae-ft-mse/"]
    Root --> PL["personalive/"]
    Root --> ONNX["onnx/"]
    Root --> TRT["tensorrt/"]
    
    SD --> SD_UNet["unet/<br/>diffusion_pytorch_model.bin<br/>config.json"]
    SD --> SD_ImgEnc["image_encoder/<br/>pytorch_model.bin<br/>config.json"]
    SD --> SD_Index["model_index.json"]
    
    VAE --> VAE_Model["diffusion_pytorch_model.bin"]
    VAE --> VAE_Config["config.json"]
    
    PL --> PL_DenUNet["denoising_unet.pth"]
    PL --> PL_MotEnc["motion_encoder.pth"]
    PL --> PL_MotExt["motion_extractor.pth"]
    PL --> PL_PoseG["pose_guider.pth"]
    PL --> PL_RefUNet["reference_unet.pth"]
    PL --> PL_TempMod["temporal_module.pth"]
    
    ONNX --> ONNX_Opt["unet_opt/<br/>unet_opt.onnx<br/>unet_opt.onnx.data"]
    
    TRT --> TRT_Engine["unet_work.engine"]
```

**Verification Script:**
```bash
python -c "
import os
required_files = [
    'pretrained_weights/personalive/denoising_unet.pth',
    'pretrained_weights/personalive/motion_encoder.pth',
    'pretrained_weights/personalive/motion_extractor.pth',
    'pretrained_weights/personalive/pose_guider.pth',
    'pretrained_weights/personalive/reference_unet.pth',
    'pretrained_weights/personalive/temporal_module.pth',
    'pretrained_weights/sd-vae-ft-mse/diffusion_pytorch_model.bin',
    'pretrained_weights/sd-image-variations-diffusers/unet/diffusion_pytorch_model.bin',
]
for f in required_files:
    if not os.path.exists(f):
        print(f'MISSING: {f}')
    else:
        print(f'OK: {f}')
"
```

**Sources:** [README.md:66-94]()

---

## TensorRT Conversion Issues

### Out of Memory During Conversion

**Symptom:** `torch2trt.py` crashes with CUDA out of memory error.

**Root Cause:** TensorRT engine building requires significant temporary GPU memory (typically 8-12GB).

**Solutions:**

1. **Close all other GPU processes:**
   ```bash
   nvidia-smi  # Check for other processes
   # Kill unnecessary processes using GPU
   ```

2. **Reduce batch size in conversion script:**
   - Edit [torch2trt.py:23]() to use smaller batch size (already set to 1)
   - Reduce `height` and `width` at [torch2trt.py:24-25]() if needed

3. **Use streaming strategy for inference instead:**
   - Skip TensorRT conversion
   - Use `--acceleration xformers` instead of `tensorrt`

**Sources:** [torch2trt.py:1-131](), [README.md:126-133]()

---

### TensorRT Version Compatibility

**Symptom:** Engine build fails with version mismatch errors or runtime crashes with "Incompatible engine" messages.

**Root Cause:** TensorRT engines are device-specific and version-specific. The provided pre-built engine may not work on your system.

**Critical Note:** PersonaLive strongly recommends ALL users rebuild TensorRT engines locally, even if a pre-built engine is provided.

**Solution:**

```bash
# Ensure TensorRT dependencies are installed
pip install -r requirements_trt.txt

# Rebuild engine (takes ~20 minutes)
python torch2trt.py
```

The script will:
1. Load PyTorch models
2. Export to ONNX format at `pretrained_weights/onnx/unet_opt/`
3. Optimize ONNX model
4. Build TensorRT engine at `pretrained_weights/tensorrt/unet_work.engine`

**Verification:**
```bash
# Check engine was created
ls -lh pretrained_weights/tensorrt/unet_work.engine
```

**Sources:** [README.md:147](), [torch2trt.py:1-131]()

---

### Windows-Specific TensorRT Issues

**Symptom:** TensorRT conversion fails on Windows with various errors.

**Community Resources:**

The PersonaLive community has documented Windows-specific TensorRT setup in [this GitHub discussion](https://github.com/GVCLab/PersonaLive/issues/8).

**Known Workarounds:**
- Some Windows users report better success with WSL2 (Windows Subsystem for Linux)
- Others have successfully built engines natively on Windows with appropriate Visual Studio build tools

**Sources:** [README.md:171]()

---

## Runtime Issues - Offline Inference

### CUDA Out of Memory (Offline)

**Symptom:** `inference_offline.py` crashes with "CUDA out of memory" error.

**Memory Requirements:**
- Standard pipeline: ~14-16GB VRAM
- Streaming pipeline: ~12GB VRAM

The following diagram shows how memory usage differs between pipelines:

```mermaid
graph LR
    subgraph "Standard Pipeline"
        Std_Full["Full Video Buffer<br/>~14-16GB VRAM"]
    end
    
    subgraph "Streaming Pipeline"
        Str_Window["Sliding Window<br/>~12GB VRAM"]
    end
    
    Config["personalive_offline.yaml"]
    
    Config -->|"stream_gen: False"| Std_Full
    Config -->|"stream_gen: True"| Str_Window
```

**Solutions:**

1. **Enable streaming generation strategy:**
   ```bash
   python inference_offline.py --stream_gen True
   ```
   This enables the streaming strategy which processes video in chunks rather than loading the entire sequence into memory.

2. **Enable xformers memory-efficient attention:**
   ```bash
   python inference_offline.py --use_xformers True --stream_gen True
   ```

3. **Reduce video length:**
   ```bash
   python inference_offline.py -L 50  # Generate only 50 frames instead of 100
   ```

4. **Close other GPU processes:**
   ```bash
   nvidia-smi
   # Kill unnecessary processes
   ```

**Sources:** [README.md:96-108](), [README.md:21]()

---

### xformers Crash (RTX 50-Series)

**Symptom:** Immediate crash or CUDA error when running offline inference with xformers enabled.

**Root Cause:** xformers is not yet fully compatible with RTX 50-Series (Blackwell architecture) GPUs.

**Solution:**

Disable xformers:
```bash
python inference_offline.py --use_xformers False
```

**Note:** Disabling xformers may increase memory usage slightly but should work on Blackwell GPUs.

**Future:** This is expected to be resolved in future xformers updates.

**Sources:** [README.md:109-113]()

---

### Model Load Errors (Offline)

**Symptom:** Errors loading model state dicts, missing keys, or size mismatches.

**Diagnostic Steps:**

1. **Verify all weights are present** (see Weight Download Issues section above)

2. **Check configuration file paths:**
   - Open `configs/prompts/personalive_offline.yaml`
   - Verify all paths point to existing files
   - Common paths to check:
     - `pretrained_base_model_path`
     - `vae_model_path`
     - `denoising_unet_path`
     - `motion_encoder_path`
     - `pose_guider_path`
     - `reference_unet_path`
     - `temporal_module_path`

3. **Test with default reference image/video:**
   ```bash
   python inference_offline.py
   # Should use default samples from configs
   ```

**Sources:** Configuration files in `configs/prompts/`

---

## Runtime Issues - Online Inference

### WebSocket Connection Failures

**Symptom:** Frontend cannot connect to backend, or connection drops immediately.

**Common Causes:**
- Backend server not running
- Port conflict (default: 7860)
- Firewall blocking connections
- Browser CORS issues

**Diagnostic Procedure:**

```mermaid
graph TD
    Start["WebSocket Connection Failed"]
    
    Start --> CheckServer{"Is inference_online.py<br/>running?"}
    CheckServer -->|No| StartServer["Start server:<br/>python inference_online.py"]
    CheckServer -->|Yes| CheckPort
    
    CheckPort{"Port 7860<br/>accessible?"}
    CheckPort -->|No| ChangePort["Use --port flag<br/>or kill conflicting process"]
    CheckPort -->|Yes| CheckBrowser
    
    CheckBrowser{"Try different URL"}
    CheckBrowser --> TryLocalhost["Try http://localhost:7860<br/>instead of 0.0.0.0"]
    CheckBrowser --> TryIP["Try http://127.0.0.1:7860"]
    
    TryLocalhost --> CheckLogs
    TryIP --> CheckLogs
    
    CheckLogs["Check server logs<br/>for error messages"]
```

**Solutions:**

1. **Verify server is running:**
   ```bash
   python inference_online.py --acceleration xformers
   # Look for message: "Application startup complete"
   # Should see: "Uvicorn running on http://0.0.0.0:7860"
   ```

2. **Check port availability:**
   ```bash
   netstat -an | grep 7860  # Linux/Mac
   # Or
   netstat -ano | findstr 7860  # Windows
   ```

3. **Try alternative URLs:**
   - `http://localhost:7860`
   - `http://127.0.0.1:7860`
   - `http://0.0.0.0:7860`

4. **Change port if needed:**
   ```bash
   python inference_online.py --port 8080
   ```

**Sources:** [README.md:149-159]()

---

### Reference Image Fusion Required

**Symptom:** Animation doesn't start or shows error: "No reference image set".

**Root Cause:** WebUI requires reference image to be uploaded and fused before animation can begin.

**Required Workflow:**

```mermaid
graph LR
    Upload["1. Upload Image"] --> Fuse["2. Fuse Reference"]
    Fuse --> Start["3. Start Animation"]
    Start --> Enjoy["4. Enjoy! 🎉"]
    
    style Upload fill:#fff
    style Fuse fill:#fff
    style Start fill:#fff
    style Enjoy fill:#fff
```

**Solution:**

Follow the exact workflow shown in the WebUI:
1. Click "Upload Image" and select a portrait image
2. Click "Fuse Reference" button and wait for completion
3. Click "Start Animation" to begin webcam streaming

**Note:** You must repeat step 2 (Fuse Reference) each time you upload a new reference image.

**Sources:** [README.md:155-159]()

---

### High Latency in WebUI

**Symptom:** Significant delay between webcam input and animated output.

**Root Cause:** Inference speed slower than input frame rate.

**Performance Factors:**

| Factor | Impact | Solution |
|--------|--------|----------|
| GPU Compute Power | High | Upgrade GPU or reduce resolution |
| Acceleration Mode | High | Use TensorRT (~2x speedup) |
| Driving FPS | Medium | Lower FPS in WebUI settings |
| Queue Multiplier | Low | Adjust in `webcam/util.py` |

**Solutions (in order of effectiveness):**

1. **Use TensorRT acceleration:**
   ```bash
   python torch2trt.py  # Build engine first
   python inference_online.py --acceleration tensorrt
   ```
   Expected speedup: ~2x faster inference

2. **Lower driving FPS in WebUI:**
   - Adjust "Driving FPS" slider in web interface
   - Recommended: 15-20 FPS for most systems
   - Lower FPS = less compute load

3. **Adjust queue multiplier:**
   - Edit [webcam/util.py:73]()
   - Increase multiplier: `num_frames_needed * 4` or higher
   - Higher multiplier = more buffering = smoother output at cost of increased latency

4. **Use xformers if not on RTX 50-series:**
   ```bash
   python inference_online.py --acceleration xformers
   ```

**Diagnostic Commands:**
```bash
# Monitor GPU utilization
nvidia-smi -l 1

# Check for GPU bottleneck
# If GPU utilization < 90%, issue is likely elsewhere
# If GPU utilization ~100%, GPU is bottleneck
```

**Sources:** [README.md:160-163]()

---

## Hardware-Specific Issues

### RTX 50-Series (Blackwell) Compatibility

**Known Issues:**
1. xformers incompatibility (causes crashes)
2. Some CUDA operations may behave differently

**Workarounds:**

| Mode | Command |
|------|---------|
| Offline Inference | `python inference_offline.py --use_xformers False` |
| Online Inference | `python inference_online.py --acceleration none` |

**Community Resources:**

A detailed Windows + RTX 50-Series setup guide is available in [GitHub Issue #10](https://github.com/GVCLab/PersonaLive/issues/10#issuecomment-3662785532) (thanks to @dknos).

**Expected Timeline:** xformers compatibility should improve as the library is updated for Blackwell architecture.

**Sources:** [README.md:109-113](), [README.md:169]()

---

### Insufficient VRAM

**Symptom:** System crashes, freezes, or displays "CUDA out of memory" errors.

**Minimum Requirements:**
- Offline inference: 12GB VRAM (with streaming)
- Online inference: 12GB VRAM
- TensorRT conversion: 8-12GB VRAM temporary memory

**Memory Optimization Strategy:**

```mermaid
graph TD
    Start["VRAM Issues"]
    
    Start --> Mode{"Which mode?"}
    
    Mode -->|Offline| Offline_Stream["Enable --stream_gen True"]
    Mode -->|Online| Online_Accel["Use --acceleration xformers"]
    Mode -->|Conversion| Conv_Close["Close other GPU processes"]
    
    Offline_Stream --> Offline_XF["Also use --use_xformers True"]
    Offline_XF --> Offline_Short["Reduce -L parameter"]
    
    Online_Accel --> Online_FPS["Lower Driving FPS in UI"]
    
    Conv_Close --> Conv_Monitor["Monitor with nvidia-smi"]
```

**If still insufficient:**
- Consider using a GPU with more VRAM
- Run inference on cloud GPU instance (Google Colab, RunPod, etc.)
- Skip TensorRT conversion and use standard PyTorch inference

**Sources:** System architecture diagrams

---

## Platform-Specific Issues

### Windows Setup

**Common Issues:**
- Path separators (use forward slashes `/` in configs)
- Line endings in shell scripts
- TensorRT build tool requirements

**Community Resources:**

Windows users have documented their setup experience extensively:
- TensorRT on Windows: [GitHub Issue #8](https://github.com/GVCLab/PersonaLive/issues/8)
- Windows + RTX 50-Series: [GitHub Issue #10](https://github.com/GVCLab/PersonaLive/issues/10#issuecomment-3662785532)

**General Windows Tips:**
1. Use Anaconda Prompt or PowerShell (not CMD)
2. Ensure Visual Studio Build Tools are installed for compilation
3. Some users report better success with WSL2

**Sources:** [README.md:169-171]()

---

## Output Quality Issues

### Poor Animation Quality

**Symptom:** Output looks blurry, has artifacts, or doesn't match reference image well.

**Diagnostic Checklist:**

1. **Verify reference image quality:**
   - Use high-resolution portrait images
   - Ensure face is clearly visible and well-lit
   - Avoid extreme angles or occlusions

2. **Check driving video quality:**
   - For offline: Use good quality driving video
   - For online: Ensure good webcam lighting
   - Face should be clearly visible and centered

3. **TensorRT quality trade-off:**
   - TensorRT optimization may cause slight quality degradation
   - If quality is critical, use standard PyTorch inference:
     ```bash
     python inference_online.py --acceleration none
     # or
     python inference_online.py --acceleration xformers
     ```

**Sources:** [README.md:126]()

---

## Debugging Tools and Logs

### Enabling Verbose Logging

Add debug output to track down issues:

```bash
# Set Python logging to DEBUG level
export PYTHONUNBUFFERED=1

# Run with verbose output
python inference_offline.py 2>&1 | tee inference.log
```

### GPU Monitoring

Monitor GPU usage during inference:

```bash
# Real-time monitoring
nvidia-smi -l 1

# Log to file
nvidia-smi --query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used,memory.total --format=csv -l 1 > gpu_log.csv
```

### Common Error Messages

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| `CUDA out of memory` | Insufficient VRAM | Enable streaming, reduce batch size, close other processes |
| `Failed to build wheel for pycuda` | Missing build tools | Install via conda (see PyCUDA section) |
| `cannot import name 'xformers'` | xformers not installed | Install: `pip install xformers` |
| `Incompatible engine` | TensorRT version mismatch | Rebuild engine: `python torch2trt.py` |
| `No such file or directory: pretrained_weights/...` | Missing weights | Download weights (see Weight Download section) |
| `WebSocket connection failed` | Server not running or port blocked | Check server status, try different URL |

**Sources:** [README.md:1-255](), [torch2trt.py:1-131]()

---

## Getting Help

If you encounter an issue not covered here:

1. **Check existing GitHub Issues:** https://github.com/GVCLab/PersonaLive/issues
2. **Review Community Contributions:** [README.md:165-175]()
3. **Open a new issue** with:
   - Complete error message and stack trace
   - Output of `nvidia-smi`
   - Python version: `python --version`
   - PyTorch version: `python -c "import torch; print(torch.__version__)"`
   - Command used and full log output
   - System information (OS, GPU model, driver version)

**Community Contributors:**
- @dknos: Windows + RTX 50-Series guide
- @MaraScott, @Jeremy8776: TensorRT on Windows
- @okdalto: ComfyUI support
- @suruoxi: Weight download script
- @andchir: Audio merging functionality

**Sources:** [README.md:165-175]()

---

