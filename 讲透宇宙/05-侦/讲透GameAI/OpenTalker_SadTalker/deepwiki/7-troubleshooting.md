<!-- source: DeepWiki mcp.deepwiki.com · repo OpenTalker/SadTalker · page 7 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- scripts/download_models.sh
- scripts/test.sh

</details>



This guide addresses common issues you may encounter when using SadTalker. It provides solutions to installation problems, runtime errors, and quality issues with generated videos. For information about best practices and configuration tips, see [Advanced Configuration](#5).

## Common Issues Overview

The following diagram illustrates the most common issues categorized by the stage in which they occur:

```mermaid
flowchart TD
    subgraph "Common SadTalker Issues"
        A["Installation Issues"] --> A1["Dependency Errors"]
        A --> A2["CUDA Compatibility"]
        A --> A3["Model Download Failures"]
        
        B["Runtime Issues"] --> B1["Face Detection Failures"]
        B --> B2["Out of Memory Errors"]
        B --> B3["Audio Processing Errors"]
        B --> B4["Video Generation Failures"]
        
        C["Output Quality Issues"] --> C1["Poor Lip Sync"]
        C --> C2["Visual Artifacts"]
        C --> C3["Low Resolution"]
        C --> C4["Face Distortion"]
    end
```

Sources: [README.md:1-296]()

## 1. Installation Issues

### 1.1 Dependency Installation Errors

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ModuleNotFoundError: No module named 'X'` | Missing Python package | Run `pip install -r requirements.txt` again |
| CUDA-related errors | Incompatible CUDA version | Use the specific torch version mentioned in installation instructions |
| FFmpeg missing | System doesn't have FFmpeg installed | Install FFmpeg using OS-specific commands as mentioned in README |

**For PyTorch CUDA errors**, make sure to install the correct version:

```bash
pip install torch==1.12.1+cu113 torchvision==0.13.1+cu113 torchaudio==0.12.1 --extra-index-url https://download.pytorch.org/whl/cu113
```

**Common Windows installation issues:**
- Python not in PATH: Make sure to check "Add Python to PATH" during installation
- FFmpeg not installed: Follow the instructions in the README to install FFmpeg

Sources: [README.md:85-126]()

### 1.2 Model Download Issues

If you encounter issues downloading the models:

```mermaid
flowchart TD
    A["Model Download Issue"] --> B{"Error Type?"}
    B -->|"Network Error"| C["Try Alternative Download Sources"]
    B -->|"Disk Space Error"| D["Free up at least 2GB space"]
    B -->|"Incomplete Download"| E["Delete partial files and retry"]
    
    C --> C1["GitHub Releases"]
    C --> C2["Google Drive"]
    C --> C3["Baidu Cloud"]
    
    E --> E1["Manually download & place in checkpoints/"]
```

SadTalker provides multiple download sources:
1. GitHub Releases
2. Google Drive
3. Baidu Cloud (with password: `sadt`)

If the script fails, try downloading the models manually and place them in the correct directories:
- Main models go in `./checkpoints/`
- GFPGAN models go in `./gfpgan/weights/`

Sources: [README.md:132-156](), [scripts/download_models.sh:1-33]()

## 2. Runtime Errors

### 2.1 Face Detection Failures

If SadTalker cannot detect a face in your image:

| Issue | Solution |
|-------|----------|
| No face detected | Use an image with a clearer, frontal view of the face |
| Multiple faces detected | Crop your image to include only the target face |
| Face too small | Use the `--preprocess resize` or `--preprocess full` option |

Try different preprocessing modes:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --preprocess full
```

For full body images, use the appropriate settings:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --preprocess full --still
```

Sources: [README.md:229-241](), [scripts/test.sh:1-22]()

### 2.2 Memory-Related Errors

```mermaid
flowchart TD
    A["Out of Memory Error"] --> B{"Error Location?"}
    B -->|"During Face Processing"| C["Lower Image Resolution"]
    B -->|"During Video Generation"| D["Reduce Batch Size"]
    B -->|"With Enhancer"| E["Disable Enhancer"]
    
    C --> F["Use --size 256 instead of 512"]
    D --> G["Use Shorter Audio Clips"]
    E --> H["Remove --enhancer flag"]
```

Memory errors commonly occur with:
- High-resolution images
- Long audio clips
- Using enhancement options

Solutions:
1. Use `--size 256` instead of `512`
2. Process shorter audio clips
3. Disable enhancers with large images
4. Close other GPU-intensive applications

Sources: [README.md:229-241](), [scripts/test.sh:17-18]()

### 2.3 Audio Processing Errors

If you encounter issues with audio processing:

| Issue | Solution |
|-------|----------|
| Unsupported audio format | Convert your audio to WAV format using tools like FFmpeg |
| Audio too long | Split long audio files into shorter segments |
| Audio file not found | Check file path and ensure audio file exists |

Ensure your audio file:
- Is in a common format (WAV recommended)
- Has a reasonable length (under 1 minute for best results)
- Has clear speech content

Sources: [README.md:221-225]()

## 3. Output Quality Issues

### 3.1 Improving Video Quality

```mermaid
flowchart TD
    A["Poor Output Quality"] --> B{"Quality Issue Type"}
    B -->|"Face Artifacts"| C["Use GFPGAN Enhancer"]
    B -->|"Low Resolution"| D["Use Higher Resolution Models"]
    B -->|"Poor Lip Sync"| E["Check Audio Clarity"]
    B -->|"Unnatural Movement"| F["Try Different Mode"]
    
    C --> C1["Add --enhancer gfpgan"]
    D --> D1["Use --size 512"]
    E --> E1["Use Clear Audio with Distinct Speech"]
    F --> F1["Add --still for Less Movement"]
```

For enhancing output video quality:

1. Add face enhancement:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --enhancer gfpgan
```

2. Use higher resolution:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --size 512
```

3. For more natural full-body videos, use the `--still` flag:
```bash
python inference.py --driven_audio audio.wav --source_image image.jpg --preprocess full --still
```

Sources: [README.md:229-241](), [scripts/test.sh:20-21]()

### 3.2 Lip Synchronization Issues

If the generated video has poor lip synchronization:

1. Check that your audio has clear, well-articulated speech
2. Try using the `--ref_eyeblink` option to use reference video for eye blinks
3. Use shorter audio clips for better synchronization
4. Ensure the face in the source image is clearly visible and frontal

Sources: [README.md:229-241]()

## 4. Platform-Specific Issues

### 4.1 Windows-Specific Issues

| Issue | Solution |
|-------|----------|
| CUDA initialization failed | Update GPU drivers to the latest version |
| DLL load failed | Install Visual C++ Redistributable |
| FFmpeg errors | Ensure FFmpeg is correctly added to PATH |

On Windows, you can run `start.bat` instead of manually invoking Python scripts to automatically handle environment setup.

Sources: [README.md:115-122]()

### 4.2 macOS-Specific Issues

For Apple Silicon Macs:
- Follow the specific installation guide for macOS in the documentation
- Be aware that performance may be limited without CUDA support
- Consider using smaller models and lower resolutions

Sources: [README.md:124-126]()

### 4.3 Docker/WSL Issues

If you're using Docker or WSL:
- Ensure GPU passthrough is properly configured
- Mount volumes correctly to access input/output files
- Refer to the additional installation tutorials in the documentation

Sources: [README.md:128-130]()

## 5. Advanced Debugging

```mermaid
flowchart TD
    A["Persistent Issue"] --> B["Identify Failing Component"]
    B --> C{"Component Type"}
    
    C -->|"Face Detection"| D["Check Face Detection Models"]
    C -->|"Audio Processing"| E["Check Audio2Coeff Models"]
    C -->|"Video Generation"| F["Check Animation Models"]
    C -->|"Enhancement"| G["Check GFPGAN Models"]
    
    D --> D1["Check gfpgan/weights/detection_Resnet50_Final.pth"]
    D --> D2["Check gfpgan/weights/alignment_WFLW_4HG.pth"]
    
    E --> E1["Check mapping_00109-model.pth.tar"]
    E --> E2["Check mapping_00229-model.pth.tar"]
    
    F --> F1["Check SadTalker_V0.0.2_256.safetensors or 512"]
    
    G --> G1["Check gfpgan/weights/GFPGANv1.4.pth"]
    
    D1 --> H["Reinstall Models"]
    D2 --> H
    E1 --> H
    E2 --> H
    F1 --> H
    G1 --> H
```

For advanced troubleshooting:

1. Check if all model files are present in correct locations
2. Verify model checksums if download issues are suspected
3. Check GPU CUDA compatibility with `nvidia-smi` and `torch.cuda.is_available()`
4. Review logs to identify which component is failing

Sources: [scripts/download_models.sh:16-31]()

## 6. Getting Help

If you've tried the solutions in this guide and still encounter issues:

1. Check existing GitHub issues at [OpenTalker/SadTalker](https://github.com/OpenTalker/SadTalker/issues)
2. Join the Discord server linked in the README for community support
3. When reporting issues, include:
   - Complete error message
   - Your environment details (OS, GPU, CUDA version)
   - Steps to reproduce the problem

Sources: [README.md:78-81]()

## 7. Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|-------------|----------|
| `No module named 'facexlib'` | Incomplete installation | `pip install -r requirements.txt` |
| `CUDA out of memory` | Insufficient GPU memory | Use smaller image size or disable enhancer |
| `No face detected` | Face detection failure | Try different image or preprocessing mode |
| `Error: ffmpeg not found` | FFmpeg missing | Install FFmpeg following README instructions |
| `FileNotFoundError: [Errno 2] No such file or directory` | Missing model files | Ensure all models are downloaded |
| `RuntimeError: CUDA error: device-side assert triggered` | CUDA version mismatch | Install correct PyTorch version for your CUDA |

Remember to check if all required models are properly downloaded before running SadTalker. Most runtime errors stem from missing or corrupted model files.

Sources: [README.md:78-81](), [scripts/download_models.sh:16-31]()

---

