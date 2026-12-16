<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 7 Troubleshooting and FAQ · fetched 2026-11-25 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [buzz/db/db.py](buzz/db/db.py)
- [buzz/transcriber/whisper_cpp.py](buzz/transcriber/whisper_cpp.py)
- [buzz/widgets/preferences_dialog/general_preferences_widget.py](buzz/widgets/preferences_dialog/general_preferences_widget.py)
- [buzz/widgets/transcriber/languages_combo_box.py](buzz/widgets/transcriber/languages_combo_box.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/installation.md](docs/docs/installation.md)
- [docs/docs/preferences.md](docs/docs/preferences.md)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [tests/transcriber/whisper_cpp_test.py](tests/transcriber/whisper_cpp_test.py)

</details>



This page provides technical solutions for common issues encountered when using or developing Buzz. It covers model management, GPU acceleration, audio device problems, and platform-specific quirks.

## General Troubleshooting Workflow

The following diagram outlines the systematic approach to troubleshooting within the Buzz architecture, mapping high-level issues to specific code entities.

```mermaid
flowchart TD
    Start["Issue Encountered"] --> CheckLogs["Check Log Files
    macOS: ~/Library/Logs/Buzz
    Windows: %USERPROFILE%\AppData\Local\Buzz\Buzz\Logs
    Linux: Terminal output"]
    
    CheckLogs --> IdentifyIssue{"Identify Issue Category"}
    
    IdentifyIssue --> ModelIssue["Model/Backend Issue"]
    IdentifyIssue --> AudioIssue["Audio Device Issue"]
    IdentifyIssue --> PerformanceIssue["Performance/GPU Issue"]
    IdentifyIssue --> PlatformIssue["Platform-Specific Issue"]
    
    ModelIssue --> CheckModelCache["Check BUZZ_MODEL_ROOT
    [buzz/model_loader.py:103-108]"]
    AudioIssue --> CheckDevices["Check sounddevice.query_devices()
    [buzz/widgets/audio_devices_combo_box.py]"]
    PerformanceIssue --> CheckEnvVars["Check env variables:
    BUZZ_FORCE_CPU, BUZZ_REDUCE_GPU_MEMORY
    [docs/docs/preferences.md:91-118]"]
    
    CheckModelCache --> ModelSolutions["Solutions:
    - Delete corrupt models via TranscriptionModel.delete_local_file()
    - Verify file size vs WHISPER_MODEL_SIZES
    [buzz/model_loader.py:140-153]"]
    
    CheckDevices --> AudioSolutions["Solutions:
    - Verify permissions for PaErrorCode-9999
    - Check system microphone settings
    [docs/docs/faq.md:52-61]"]
    
    CheckEnvVars --> PerfSolutions["Solutions:
    - Set BUZZ_WHISPERCPP_N_THREADS
    - Check IS_VULKAN_SUPPORTED
    [buzz/transcriber/whisper_cpp.py:13-32]"]
    
    ModelSolutions --> TestFix["Test Fix"]
    AudioSolutions --> TestFix
    PerfSolutions --> TestFix
    
    TestFix --> Resolved{"Issue Resolved?"}
    Resolved -->|"No"| ReportIssue["Report Issue on GitHub
    Include logs, ModelType, and OS details
    [CONTRIBUTING.md:20-38]"]
```

Sources: [buzz/model_loader.py:103-108](), [buzz/model_loader.py:140-153](), [buzz/transcriber/whisper_cpp.py:13-32](), [docs/docs/faq.md:52-61](), [CONTRIBUTING.md:20-38]()

## Model and Backend Issues

### Model Cache and Storage
Models are stored in a platform-specific directory managed by `platformdirs` [buzz/model_loader.py:103-108]().

| Platform | Default Path | Environment Variable |
| :--- | :--- | :--- |
| **Linux** | `~/.cache/Buzz` | `BUZZ_MODEL_ROOT` |
| **macOS** | `~/Library/Caches/Buzz` | `BUZZ_MODEL_ROOT` |
| **Windows** | `%USERPROFILE%\AppData\Local\Buzz\Buzz\Cache` | `BUZZ_MODEL_ROOT` |

### Model Corruption and Validation
Buzz validates Whisper models by comparing the local file size against `WHISPER_MODEL_SIZES` [buzz/model_loader.py:140-153](). If a file is less than 95% of its expected size, it is considered incomplete [buzz/model_loader.py:389-439]().

**Solution**:
1. Open `Help -> Preferences -> Models`.
2. Click `Show file location` [docs/docs/faq.md:6-15]().
3. Delete the problematic model folder and restart the download.

### Whisper.cpp Subprocess Errors
The `WhisperCpp` backend executes a `whisper-cli` subprocess [buzz/transcriber/whisper_cpp.py:35-45](). If it fails:
- **Audio Format**: `whisper-cli` requires 16kHz mono WAV. Buzz attempts to convert using `ffmpeg` [buzz/transcriber/whisper_cpp.py:64-94](). Ensure `ffmpeg` is in your `PATH`.
- **JSON Output**: It generates a temporary `.json` file for results [buzz/transcriber/whisper_cpp.py:175-183](). Permission issues in the source folder can cause failures.

Sources: [buzz/model_loader.py:103-108](), [buzz/model_loader.py:140-153](), [buzz/transcriber/whisper_cpp.py:35-94](), [docs/docs/faq.md:6-15]()

## GPU Acceleration and Performance

### Vulkan Support (Whisper.cpp)
Whisper.cpp uses Vulkan for acceleration on non-NVIDIA GPUs [docs/docs/faq.md:41](). Buzz detects support by attempting to create a Vulkan instance [buzz/transcriber/whisper_cpp.py:13-32]().

**Requirements**:
- **Windows/Linux**: Vulkan 1.2 or higher [buzz/transcriber/whisper_cpp.py:26-27]().
- **macOS**: Intel Macs use Vulkan; Apple Silicon uses CoreML [buzz/transcriber/whisper_cpp.py:25-26]().

### NVIDIA GPU Support (Faster Whisper)
Faster Whisper requires CUDA 12, cuBLAS, and cuDNN [CONTRIBUTING.md:59-63]().

**Common Linux Error**: `Could not load library libcudnn_ops_infer.so.8`
**Solution**: Add the library path to `LD_LIBRARY_PATH` [CONTRIBUTING.md:64-71]():
```bash
export LD_LIBRARY_PATH=/path/to/buzz/.venv/lib/python3.12/site-packages/nvidia/cudnn/lib/:$LD_LIBRARY_PATH
```

### Performance Optimization Environment Variables
Advanced users can tune performance via environment variables [docs/docs/preferences.md:91-118]():

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `BUZZ_WHISPERCPP_N_THREADS` | `CPU_CORES / 2` | Number of threads for Whisper.cpp [buzz/transcriber/whisper_cpp.py:108](). |
| `BUZZ_FORCE_CPU` | `false` | Disables GPU acceleration [buzz/transcriber/whisper_cpp.py:122-124](). |
| `BUZZ_REDUCE_GPU_MEMORY` | `false` | Uses 8-bit quantization for Faster Whisper/HuggingFace [docs/docs/preferences.md:112](). |

Sources: [buzz/transcriber/whisper_cpp.py:13-32](), [CONTRIBUTING.md:59-71](), [docs/docs/preferences.md:91-118](), [docs/docs/faq.md:41]()

## Audio Device Issues

### PaErrorCode-9999 (Unanticipated Host Error)
This error usually indicates that the OS is blocking microphone access [docs/docs/faq.md:52-61]().

**Fixes**:
- **Windows**: Check `Settings -> Privacy -> Microphone`. Ensure "Allow apps to access your microphone" is ON.
- **Antivirus**: Some antivirus software blocks microphone access for unsigned apps.

### System Audio Capture
Buzz cannot capture system audio directly; it requires a virtual loopback device [docs/docs/faq.md:22-31]().

| OS | Recommended Tool |
| :--- | :--- |
| **macOS** | [BlackHole](https://github.com/ExistentialAudio/BlackHole) |
| **Windows** | [VB CABLE](https://vb-audio.com/Cable/) |
| **Linux** | PulseAudio Volume Control (`pavucontrol`) |

Sources: [docs/docs/faq.md:22-31](), [docs/docs/faq.md:52-61]()

## Installation and Platform Quirks

### Windows Symlink Issues
During installation or model loading, Windows users may see "A required privilege is not held by the user".
**Solution**: Run Buzz as Administrator or enable "Developer Mode" in Windows Settings to allow symlink creation.

### Linux Snap Permissions
Snap installations are strictly confined [snap/snapcraft.yaml:19](). To allow Buzz to save API keys in the system keyring:
```bash
sudo snap connect buzz:password-manager-service
```

### Flatpak Theme Issues
If Buzz does not follow the system theme on Linux (Flatpak):
```bash
gsettings set org.gnome.desktop.interface gtk-theme Adwaita-dark
gsettings set org.gnome.desktop.interface color-scheme prefer-dark
```

Sources: [docs/docs/installation.md:34](), [docs/docs/faq.md:89-98](), [snap/snapcraft.yaml:19]()

## Troubleshooting System Architecture

The following diagram maps common failure points to the underlying code components responsible for handling them.

```mermaid
graph TD
    subgraph "External Dependencies"
        FFMPEG["ffmpeg.exe / ffmpeg"]
        VULKAN_SDK["Vulkan SDK / libvulkan.so"]
        CUDA["CUDA 12 / cuDNN"]
    end

    subgraph "Buzz Core Entities"
        MW["MainWindow [buzz/widgets/main_window.py]"]
        TL["TranscriptionModel [buzz/model_loader.py]"]
        WCPP["WhisperCpp [buzz/transcriber/whisper_cpp.py]"]
        FW["FasterWhisperTranscriber"]
        MD["ModelDownloader [buzz/model_loader.py]"]
    end

    MW -- "Failed to load" --> TL
    TL -- "Missing File" --> MD
    WCPP -- "Missing/Old" --> FFMPEG
    WCPP -- "No GPU" --> VULKAN_SDK
    FW -- "Library Error" --> CUDA

    subgraph "Troubleshooting Actions"
        A1["Check BUZZ_MODEL_ROOT"]
        A2["Verify ffmpeg in PATH"]
        A3["Check LD_LIBRARY_PATH"]
    end

    MD -.-> A1
    WCPP -.-> A2
    CUDA -.-> A3
```

Sources: [buzz/model_loader.py:103-108](), [buzz/transcriber/whisper_cpp.py:64-94](), [CONTRIBUTING.md:64-71]()

---

