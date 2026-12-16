<!-- source: DeepWiki mcp.deepwiki.com · repo AUTOMATIC1111/stable-diffusion-webui · page 10 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [launch.py](launch.py)
- [modules/cmd_args.py](modules/cmd_args.py)
- [modules/devices.py](modules/devices.py)
- [requirements.txt](requirements.txt)
- [requirements_versions.txt](requirements_versions.txt)

</details>



This page provides solutions for common issues encountered when running Stable Diffusion Web UI. For information about installation and setup, see [Installation and Setup](#2). For configuration options, see [Launch Options](#2.1).

## General Troubleshooting Approach

When encountering issues with Stable Diffusion Web UI, follow this general troubleshooting flow:

```mermaid
flowchart TD
    start[Issue Detected] --> log[Check Console Output for Errors]
    log --> identify[Identify Error Category]
    identify --> hardware[Hardware/VRAM Issues]
    identify --> model[Model Loading Issues]
    identify --> dependency[Dependency Issues]
    identify --> misc[Miscellaneous Issues]
    hardware --> hardware_sol[Apply Hardware Solutions]
    model --> model_sol[Apply Model Solutions]
    dependency --> dependency_sol[Apply Dependency Solutions]
    misc --> misc_sol[Check Documentation]
    hardware_sol --> resolved{Issue Resolved?}
    model_sol --> resolved
    dependency_sol --> resolved
    misc_sol --> resolved
    resolved -->|Yes| end[Continue Using Web UI]
    resolved -->|No| community[Seek Help in Community]
```

Sources: [launch.py]()

## VRAM-Related Issues

VRAM issues are among the most common problems encountered in Stable Diffusion Web UI.

### Symptoms of VRAM Issues
- "CUDA out of memory" errors
- System crashes during image generation
- Unexpected behaviors when generating large images
- Performance degradation

### VRAM Optimization Options

The following command-line arguments can be used to reduce VRAM usage:

| Argument | Effect | Use When |
|----------|--------|----------|
| `--lowvram` | Moves model parts to CPU when not in use | Very limited VRAM (≤4GB) |
| `--medvram` | Offloads only some model parts | Limited VRAM (4-8GB) |
| `--medvram-sdxl` | Applies medvram only to SDXL models | When using SDXL models |
| `--no-half` | Keeps model in full precision | Encountering precision errors |
| `--no-half-vae` | Keeps VAE in full precision | VAE-specific issues |
| `--precision full` | Use full precision for operations | Precision-related artifacts |

```mermaid
flowchart LR
    VRAM[VRAM Available] --> High["High VRAM (>12GB)"]
    VRAM --> Medium["Medium VRAM (8-12GB)"]
    VRAM --> Low["Low VRAM (4-8GB)"]
    VRAM --> VeryLow["Very Low VRAM (<4GB)"]
    
    High --> Default["Default Settings\nNo special args"]
    Medium --> MedOpt["--medvram or\n--xformers"]
    Low --> LowOpt["--lowvram and\n--xformers"]
    VeryLow --> VeryLowOpt["--lowvram and\n--xformers and\nsmaller models"]
```

Sources: [modules/devices.py:39-43](), [modules/cmd_args.py:30-43]()

### Cross-Attention Optimization Methods

Several optimization methods are available for cross-attention, which can greatly impact VRAM usage and performance:

| Optimization | Argument | Effect |
|--------------|----------|--------|
| xFormers | `--xformers` | Efficient attention mechanism (best option when available) |
| Split Attention | `--opt-split-attention` | Memory-efficient attention |
| Sub-Quadratic | `--opt-sub-quad-attention` | Memory-efficient for very large images |
| SDP Attention | `--opt-sdp-attention` | PyTorch 2.0+ scaled dot product attention |

Sources: [modules/cmd_args.py:59-72]()

## Precision and NaN Issues

### NaN Value Detection

The Web UI checks for NaN (Not a Number) values which often indicate numerical instability. When detected, you'll see errors like:

- "A tensor with NaNs was produced in Unet."
- "A tensor with NaNs was produced in VAE."

```mermaid
flowchart TD
    NaNDetected[NaN Values Detected] --> UNetNaN{In UNet?}
    UNetNaN -->|Yes| UNetSol["Try: --no-half\nor\n--upcast-sampling"]
    UNetNaN -->|No| VAENaN{In VAE?}
    VAENaN -->|Yes| VAESol["Try: --no-half-vae"]
    VAENaN -->|No| OtherNaN["Try: --disable-nan-check\nor\nCheck model integrity"]
```

Sources: [modules/devices.py:238-265]()

### Fixing Precision Issues

| Issue | Solution | Command |
|-------|----------|---------|
| NaNs in UNet | Use full precision | `--no-half` |
| NaNs in VAE | Use full precision for VAE | `--no-half-vae` |
| Performance hit from full precision | Try upcast sampling | `--upcast-sampling` |
| For testing or if issues persist | Disable NaN checking | `--disable-nan-check` |

Sources: [modules/devices.py:242-265](), [modules/cmd_args.py:30-32]()

## Model Loading Issues

### Common Model Problems

- Model fails to load
- VAE issues (blurry or distorted images)
- Model compatibility problems

### Troubleshooting Model Loading

```mermaid
flowchart TD
    ModelIssue[Model Loading Issue] --> CheckExists{File Exists?}
    CheckExists -->|No| FixPath["Check paths in --ckpt-dir\nor --vae-dir"]
    CheckExists -->|Yes| CheckFormat{Correct Format?}
    CheckFormat -->|No| FormatIssue["Ensure file is .ckpt or .safetensors"]
    CheckFormat -->|Yes| MemIssue{Memory Issue?}
    MemIssue -->|Yes| MemSol["Try --lowram or\n--disable-model-loading-ram-optimization"]
    MemIssue -->|No| CorruptionIssue["Possible model corruption\nTry redownloading"]
```

Sources: [modules/cmd_args.py:24-29](), [modules/cmd_args.py:76]()

### Model Loading Solutions

| Issue | Solution |
|-------|----------|
| Checkpoint not found | Verify paths with `--ckpt-dir` or specify model with `--ckpt` |
| VAE issues | Specify VAE with `--vae-path` or `--vae-dir` |
| Model RAM loading issues | Use `--lowram` or `--disable-model-loading-ram-optimization` |
| CLIP loading issues | Use `--do-not-download-clip` if needed |
| Slow model loading | Use `--no-hashing` to skip integrity verification |

Sources: [modules/cmd_args.py:22-29](), [modules/cmd_args.py:118]()

## Installation and Dependency Issues

### Python Environment Problems

Dependency issues often manifest as import errors or version conflicts.

```mermaid
flowchart TD
    DependIssue[Dependency Issue] --> ImportErr{Import Error?}
    ImportErr -->|Yes| MissingDep["Install missing package:\npip install -r requirements.txt"]
    ImportErr -->|No| VersionErr{Version Conflict?}
    VersionErr -->|Yes| VersionFix["Install specific versions:\npip install -r requirements_versions.txt"]
    VersionErr -->|No| EnvIssue["Try recreating virtual environment"]
```

Sources: [requirements.txt](), [requirements_versions.txt]()

### Key Dependencies for Troubleshooting

These dependencies most commonly cause issues:

| Dependency | Required For | Common Issue |
|------------|--------------|--------------|
| `torch` | Core functionality | CUDA/GPU compatibility |
| `xformers` | Memory optimization | Installation failures |
| `safetensors` | Model loading | Version compatibility |
| `gradio` | Web interface | Networking/display issues |
| `transformers` | CLIP/text encoding | Version compatibility |

Sources: [requirements_versions.txt:3-36]()

### Installation Solutions

| Issue | Solution | Command |
|-------|----------|---------|
| Dependency installation failing | Skip environment preparation | `--skip-prepare-environment` |
| Need specific versions | Use versions file | `pip install -r requirements_versions.txt` |
| xFormers issues | Force reinstall | `--reinstall-xformers` |
| Torch CUDA issues | Force reinstall | `--reinstall-torch` |

Sources: [launch.py:17-24](), [modules/cmd_args.py:12-13](), [modules/cmd_args.py:17-18]()

## GPU and Hardware Compatibility Issues

### CUDA/GPU Issues

```mermaid
flowchart TD
    GPUIssue[GPU/CUDA Issue] --> CUDAAvail{CUDA Available?}
    CUDAAvail -->|No| CPUSol["Run with --use-cpu all\nor force CPU device"]
    CUDAAvail -->|Yes| VersionIssue{Version Compatible?}
    VersionIssue -->|No| VersionSol["Update/reinstall drivers\nor try --reinstall-torch"]
    VersionIssue -->|Yes| DeviceIssue{Multiple GPUs?}
    DeviceIssue -->|Yes| SelectGPU["Specify with --device-id"]
    DeviceIssue -->|No| OptIssue["Try optimization flags:\n--xformers, --opt-split-attention"]
```

Sources: [modules/devices.py:15-43](), [modules/cmd_args.py:106]()

### Platform-Specific Issues

| Platform | Common Issues | Solutions |
|----------|---------------|-----------|
| Windows | CUDA initialization, path issues | Check PATH, update drivers |
| Mac (Apple Silicon) | MPS acceleration | Ensure proper MPS setup, use `--use-cpu` if unstable |
| Linux | Library dependencies | Install system libs, check CUDA installation |
| Intel XPU | Compatibility | Use `--use-ipex` flag |

Sources: [modules/devices.py:8-13](), [modules/cmd_args.py:74-75]()

## Generating System Information for Help

If you need to seek help from the community, generate a system information file:

```
python launch.py --dump-sysinfo
```

This creates a JSON file with detailed system information that can help diagnose issues.

Sources: [launch.py:28-33]()

## Common Error Messages and Solutions

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| "CUDA out of memory" | Insufficient VRAM | Use `--lowvram` or `--medvram` |
| "A tensor with NaNs was produced" | Precision issues | Use `--no-half` or `--no-half-vae` |
| "RuntimeError: CUDA error" | GPU/driver issue | Update drivers or use `--use-cpu` |
| "ModuleNotFoundError" | Missing dependency | Install with `pip install -r requirements.txt` |
| "Unable to load checkpoint" | Model path or corruption | Check paths or redownload model |
| "TypeError: ... got an unexpected keyword argument" | Version mismatch | Use `requirements_versions.txt` |

Sources: [modules/devices.py:242-265]()

## Advanced Troubleshooting

For persistent issues that aren't solved by the above solutions:

1. **Check the console output**: Full error traces appear in the terminal window running the server
2. **Test with minimal configuration**: Try running with `--ui-debug-mode` to quickly launch UI without loading models
3. **Safe mode launch**: Use `--disable-all-extensions` to rule out extension-related issues
4. **Check file permissions**: Ensure write access to output directories
5. **Version check**: Use `--skip-version-check` to bypass version compatibility checks

Sources: [modules/cmd_args.py:105](), [modules/cmd_args.py:116](), [modules/cmd_args.py:123]()

## Cleaning Up and Starting Fresh

If all else fails, you may need to start with a clean installation:

1. Back up your models and important outputs
2. Delete or rename the `config.json` and `ui-config.json` files
3. Remove the cache directory
4. Relaunch the Web UI with minimal arguments

The `.gitignore` file shows which directories are safe to delete for a clean start:

- `/cache` and `/cache.json*`
- `/config.json`
- `/ui-config.json`
- `/config_states/`

Sources: [.gitignore:11-37]()

---

