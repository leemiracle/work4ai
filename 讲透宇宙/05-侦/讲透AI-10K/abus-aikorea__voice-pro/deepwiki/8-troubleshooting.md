<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 8 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



This document provides a systematic approach to diagnosing and resolving Voice-Pro issues. It covers general troubleshooting strategies, common error patterns, and recovery procedures. For CUDA-specific issues, see page [9.1](). For model loading problems, see page [9.2](). For community support resources, see page [9.3]().

## Troubleshooting Philosophy

Voice-Pro uses a portable installation model where all dependencies reside in the `installer_files` directory. Most issues can be resolved by deleting this directory and re-running the installation scripts. This "nuclear option" is explicitly documented in the README and is the primary recovery mechanism.

**Sources:** [README.md:100-101]()

## General Troubleshooting Workflow

### Diagnostic Flowchart

```mermaid
flowchart TD
    ISSUE["Issue Detected"] --> IDENTIFY{"Issue Category"}
    
    IDENTIFY -->|"Won't Start"| CHECK_SCRIPTS["Check Script Execution"]
    IDENTIFY -->|"Runtime Error"| CHECK_LOGS["Check Console Output"]
    IDENTIFY -->|"Performance"| CHECK_RESOURCES["Check System Resources"]
    IDENTIFY -->|"Output Quality"| CHECK_CONFIG["Check Configuration"]
    
    CHECK_SCRIPTS --> SCRIPT_FAILS{"start.bat fails?"}
    SCRIPT_FAILS -->|"Yes"| DELETE_INSTALLER["Delete installer_files/"]
    SCRIPT_FAILS -->|"No"| CHECK_BROWSER["Check Browser Launch"]
    
    CHECK_LOGS --> ERROR_TYPE{"Error Type"}
    ERROR_TYPE -->|"CUDA OOM"| GPU_PAGE["See Page 9.1"]
    ERROR_TYPE -->|"Model Load"| MODEL_PAGE["See Page 9.2"]
    ERROR_TYPE -->|"Network"| NETWORK_FIX["Check Internet Connection"]
    
    CHECK_RESOURCES --> GPU_MEMORY["Windows Task Manager<br/>Performance Tab"]
    GPU_MEMORY --> OPTIMIZE["Adjust Settings"]
    
    CHECK_CONFIG --> MODEL_SIZE["Adjust Model Size"]
    CHECK_CONFIG --> COMPUTE_TYPE["Change Compute Type"]
    
    DELETE_INSTALLER --> RUN_CONFIGURE["Run configure.bat"]
    RUN_CONFIGURE --> RUN_START["Run start.bat"]
    
    CHECK_BROWSER --> MANUAL_BROWSER["Open http://127.0.0.1:7870"]
    
    OPTIMIZE --> RETRY["Retry Operation"]
    MODEL_SIZE --> RETRY
    COMPUTE_TYPE --> RETRY
    NETWORK_FIX --> RETRY
    RUN_START --> RETRY
    MANUAL_BROWSER --> RETRY
```

**Sources:** [README.md:100-101](), [README.md:444-462]()

### Primary Recovery Procedure

The most reliable troubleshooting approach:

1. Close all running instances of Voice-Pro
2. Delete the `installer_files` directory completely
3. Execute `configure.bat` (installs system dependencies)
4. Execute `start.bat` (creates Python environment and launches WebUI)

This procedure is explicitly recommended in the official documentation as the solution for "most cases."

**Sources:** [README.md:100-101]()

## Batch Script Execution Flow

### start.bat Process Architecture

```mermaid
flowchart TD
    START["start.bat Execution"] --> CHECK_ARCH["Check Architecture<br/>Lines 6-21"]
    CHECK_ARCH --> X86_CHECK{"Running in 32-bit?"}
    X86_CHECK -->|"Yes"| RELAUNCH["Relaunch in 64-bit<br/>Sysnative\cmd.exe"]
    X86_CHECK -->|"No"| SET_ENV["Set Environment Variables"]
    
    SET_ENV --> SET_PATH["PATH=%PATH%;%SystemRoot%\system32"]
    SET_PATH --> SET_TMP["TMP=%cd%\installer_files<br/>TEMP=%cd%\installer_files"]
    SET_TMP --> CHECK_SPACES["Check for Spaces in Path<br/>Line 43"]
    
    CHECK_SPACES --> SPACE_FOUND{"Spaces Detected?"}
    SPACE_FOUND -->|"Yes"| ERROR_EXIT["Error: Path with spaces"]
    SPACE_FOUND -->|"No"| DEACTIVATE["Deactivate Existing Conda<br/>Line 59"]
    
    DEACTIVATE --> CHECK_CONDA{"Conda Exists?<br/>Line 80-81"}
    CHECK_CONDA -->|"No"| DOWNLOAD_CONDA["Download Miniconda<br/>Line 87-90"]
    CHECK_CONDA -->|"Yes"| CHECK_ENV{"Python Env Exists?<br/>INSTALL_ENV_DIR"}
    
    DOWNLOAD_CONDA --> VERIFY_CHECKSUM["Verify SHA256 Checksum<br/>Lines 92-102"]
    VERIFY_CHECKSUM --> CHECKSUM_OK{"Checksum Valid?"}
    CHECKSUM_OK -->|"No"| DELETE_INSTALLER_FILE["Delete Installer"]
    CHECKSUM_OK -->|"Yes"| INSTALL_CONDA["Install Miniconda<br/>Line 105"]
    
    INSTALL_CONDA --> CHECK_ENV
    CHECK_ENV -->|"No"| CREATE_ENV["Create Python 3.10 Env<br/>Lines 124-129"]
    CHECK_ENV -->|"Yes"| ACTIVATE_ENV["Activate Environment<br/>Line 145"]
    
    CREATE_ENV --> INSTALL_DEPS["Install Dependencies"]
    INSTALL_DEPS --> ACTIVATE_ENV
    
    ACTIVATE_ENV --> LAUNCH_APP["python start-abus.py voice<br/>Line 156"]
    
    ERROR_EXIT --> END["Exit"]
    DELETE_INSTALLER_FILE --> END
    LAUNCH_APP --> END
```

**Sources:** [start.bat:1-171]()

### Installation Script Dependencies

| Script | Primary Function | Key Variables | Common Failure Points |
|--------|------------------|---------------|----------------------|
| `start.bat` | Environment setup and launch | `INSTALL_DIR`, `CONDA_ROOT_PREFIX`, `INSTALL_ENV_DIR` | Miniconda download, checksum verification |
| `configure.bat` | System prerequisites | Git, FFmpeg, CUDA packages | Administrator privileges required |
| `update.bat` | Package refresh | Python environment path | Network connectivity |
| `uninstall.bat` | Cleanup | `installer_files` directory | Running Python processes |

**Sources:** [start.bat:55-66](), [uninstall.bat:47-54]()

## Common Error Patterns

### Environment Variable Configuration

The batch scripts configure specific environment variables to isolate the installation:

```
TMP=%cd%\installer_files
TEMP=%cd%\installer_files
PYTHONNOUSERSITE=1
PYTHONPATH=
PYTHONHOME=
CUDA_PATH=%INSTALL_ENV_DIR%
CUDA_HOME=%CUDA_PATH%
```

Issues with these variables can cause dependency conflicts or import errors.

**Sources:** [start.bat:55-56](), [start.bat:138-142]()

### Path Validation Errors

The `start.bat` script explicitly checks for problematic characters in the installation path:

- **Spaces in Path**: Line 43 checks for spaces and aborts installation
- **Special Characters**: Lines 47-50 warn about special characters: `!#$%&()*+,;<=>?@[]^`{|}~`

These checks prevent issues with Miniconda's silent installation process.

**Sources:** [start.bat:43-51]()

### Miniconda Checksum Verification

```mermaid
flowchart LR
    DOWNLOAD["Download Miniconda<br/>miniconda_installer.exe"] --> CALCULATE["Calculate SHA256<br/>CertUtil -hashfile"]
    CALCULATE --> COMPARE{"Matches Expected?"}
    COMPARE -->|"Yes"| INSTALL["Install to CONDA_ROOT_PREFIX"]
    COMPARE -->|"No"| DELETE["Delete Installer<br/>Abort Installation"]
    
    INSTALL --> TEST["Test Conda Binary<br/>_conda.exe --version"]
    TEST --> CLEANUP["Delete Installer"]
```

Expected checksum for Miniconda3-py310_24.5.0-0:
```
978114c55284286957be2341ad0090eb5287222183e895bab437c4d1041a0284
```

**Sources:** [start.bat:86-112](), [start.bat:74-75]()

## Installation Issues

### First-Time Installation Failures

| Symptom | Cause | Resolution |
|---------|-------|------------|
| Miniconda download fails | Network interruption, firewall | Check internet connection, retry |
| Checksum verification fails | Corrupted download, wrong file | Delete `installer_files/miniconda_installer.exe`, restart |
| Conda environment empty | Installation interrupted | Delete `INSTALL_ENV_DIR`, restart `start.bat` |
| Python.exe not found | Environment creation failed | Check disk space, delete `installer_files` |

**Sources:** [start.bat:87-134]()

### Version Upgrade Procedures

```mermaid
graph TB
    VERSION_CHECK["Current Version"] --> V2X{"v2.x?"}
    VERSION_CHECK --> V3X{"v3.x?"}
    
    V2X -->|"Yes"| NO_UPGRADE["Direct Upgrade Not Supported"]
    NO_UPGRADE --> DELETE_FULL["Delete installer_files/"]
    DELETE_FULL --> FRESH_INSTALL["Run start.bat<br/>Fresh Installation"]
    
    V3X -->|"Yes"| DOWNLOAD_NEW["Download Latest Code"]
    DOWNLOAD_NEW --> RUN_UPDATE["Run update.bat"]
    RUN_UPDATE --> SUCCESS["Upgrade Complete"]
    
    FRESH_INSTALL --> SUCCESS
```

**Sources:** [README.md:97-99]()

### Browser Auto-Launch Issues

When the Gradio WebUI doesn't open automatically:

1. **Manual Navigation**: Open browser and navigate to `http://127.0.0.1:7870`
2. **Restart Procedure**: Close Windows Command window, re-run `start.bat`
3. **Port Conflict**: Check if another application is using port 7870

The Gradio server binds to `127.0.0.1:7870` by default. The address is displayed in the console output.

**Sources:** [README.md:450-452]()

### Dependency Installation Timeline

First-time execution of `start.bat` triggers a lengthy installation process:

```mermaid
gantt
    title First Installation Timeline
    dateFormat HH:mm
    axisFormat %H:%M
    
    section System Setup
    Download Miniconda       :a1, 00:00, 10m
    Install Miniconda        :a2, after a1, 5m
    Create Python 3.10 Env   :a3, after a2, 15m
    
    section Python Packages
    Install PyTorch 2.5.1+cu124  :b1, after a3, 30m
    Install Gradio 5.14.0        :b2, after b1, 10m
    Install Other Dependencies   :b3, after b2, 20m
    
    section AI Models
    Download CosyVoice (9GB)     :c1, after b3, 60m
    Download Other Models        :c2, after c1, 30m
    
    section Launch
    Initialize WebUI             :d1, after c2, 5m
```

The `abus_genuine_installed` flag (line 124) tracks whether this initialization is complete.

**Sources:** [start.bat:124-153](), [README.md:137]()

### HuggingFace Hub Installation

During first run, the system installs `huggingface-hub==0.27.1` to enable model downloads:

```python
# Executed by start.bat line 152
python -m pip install huggingface-hub==0.27.1
```

This library is required for downloading models like CosyVoice2-0.5B (9GB) from HuggingFace repositories. Network issues during this phase will cause download failures. See page [9.2]() for model-specific troubleshooting.

**Sources:** [start.bat:151-153]()

## Runtime Issues

### Application Launch Sequence

```mermaid
flowchart TD
    START_BAT["start.bat"] --> ACTIVATE["Activate Conda Env<br/>INSTALL_ENV_DIR"]
    ACTIVATE --> SET_LOG["Set LOG_LEVEL=DEBUG<br/>Line 155"]
    SET_LOG --> LAUNCH_PYTHON["python start-abus.py voice<br/>Line 156"]
    
    LAUNCH_PYTHON --> GRADIO_INIT["Initialize Gradio Server"]
    GRADIO_INIT --> BIND_PORT["Bind to 127.0.0.1:7870"]
    BIND_PORT --> OPEN_BROWSER["Auto-Open Browser"]
    
    BIND_PORT -->|"Port Conflict"| ERROR_PORT["Port 7870 Unavailable"]
    OPEN_BROWSER -->|"Browser Launch Fails"| MANUAL_OPEN["Manual Navigation Required"]
    
    ERROR_PORT --> CHECK_PROCESSES["Check Running Processes"]
    MANUAL_OPEN --> BROWSER_ADDR["http://127.0.0.1:7870"]
```

**Sources:** [start.bat:155-156](), [README.md:450-452]()

### Process Management

The `uninstall.bat` script demonstrates the process termination strategy:

```batch
taskkill /f /im python.exe /t
```

This command forcefully terminates all `python.exe` processes with their child processes. Use this when the application hangs or fails to respond.

**Sources:** [uninstall.bat:54]()

## Performance Optimization

### GPU Memory Management Strategy

For CUDA Out-Of-Memory errors, adjust these WebUI parameters:

| Parameter | Setting | VRAM Impact | Quality Impact |
|-----------|---------|-------------|----------------|
| Denoise Level | 0-1 instead of 2 | -4GB VRAM | Minimal |
| Compute Type | `int8` instead of `float32` | -2GB VRAM | Slight reduction |
| Whisper Model | `base` instead of `large` | -2GB VRAM | Noticeable reduction |
| Batch Processing | Smaller chunks | -Varies | None |

Monitor GPU usage via Windows Task Manager → Performance tab → GPU memory.

**Sources:** [README.md:454-457]()

### Model Memory Requirements

| Model | Size | VRAM Required | Notes |
|-------|------|---------------|-------|
| `Whisper-tiny` | 39M parameters | 1GB | Fastest, lowest quality |
| `Whisper-base` | 74M parameters | 1GB | Balanced |
| `Whisper-small` | 244M parameters | 2GB | Good quality |
| `Whisper-medium` | 769M parameters | 5GB | High quality |
| `Whisper-large` | 1550M parameters | 10GB | Best quality |
| `CosyVoice2-0.5B` | 0.5B parameters | 4GB | Zero-shot TTS |
| `Demucs` (level 2) | N/A | 8GB | Voice separation |

**Sources:** [README.md:137](), [README.md:454-456]()

## Configuration Issues

### Subtitle Quality Parameters

The quality of speech recognition output depends on three factors:

1. **Model Size Selection**
   - Hierarchy: `large` > `medium` > `small` > `base` > `tiny`
   - Larger models don't always guarantee better results
   - Context-dependent performance

2. **Compute Type Selection**
   - `float16/float32`: Better quality, higher VRAM usage
   - `int8`: Quantized model, faster inference, reduced quality
   - Quantization reduces precision through model compression

3. **Denoise Level Configuration**
   - Higher levels remove more background noise
   - Only the remaining voice is used for recognition
   - Does not always guarantee better results

**Sources:** [README.md:459-462]()

### Audio Processing Settings

| Setting | Options | Recommendation |
|---------|---------|----------------|
| Denoise Level | 0, 1, 2 | Use 1 for general content; 2 for noisy audio with 8GB+ VRAM |
| Voice Separation | Enabled/Disabled | Enable for multi-speaker content |
| Output Format | WAV, FLAC, MP3 | WAV for quality, MP3 for size |
| Sample Rate | Auto/Custom | Auto-detect from source |

**Sources:** [README.md:456-457]()

## Version Tier Limitations

Voice-Pro implements three service tiers with different processing capabilities:

| Feature | Trial | Contributor | Subscription |
|---------|-------|-------------|--------------|
| Media Length | 60 seconds | Unlimited | Unlimited |
| Translation | Google Translate (open-source) | Google Translate (open-source) | Azure Translator |
| TTS Service | Edge-TTS (open-source) | Edge-TTS (open-source) | Azure TTS |
| Local Processing | Full access | Full access | Full access |

The 60-second limitation in Trial version is enforced at the application level. All local AI processing capabilities (Whisper, F5-TTS, CosyVoice) are identical across tiers.

**Sources:** [README.md:467-497]()

## System Recovery

### Complete Uninstallation Procedure

The `uninstall.bat` script provides two modes:

```mermaid
flowchart TD
    START_UNINSTALL["uninstall.bat"] --> RUN_ADMIN["Check Administrator<br/>Line 26"]
    RUN_ADMIN --> ADMIN_CHECK{"Has Admin Rights?"}
    ADMIN_CHECK -->|"No"| ELEVATE["Elevate to Admin<br/>powershell start -verb runas"]
    ADMIN_CHECK -->|"Yes"| KILL_PYTHON["taskkill /f /im python.exe /t<br/>Line 54"]
    
    ELEVATE --> KILL_PYTHON
    KILL_PYTHON --> CHOICE_SYSTEM["Remove System Packages?<br/>Lines 59-72"]
    
    CHOICE_SYSTEM --> KEEP_SYSTEM["No: Keep git/ffmpeg/cuda"]
    CHOICE_SYSTEM --> REMOVE_SYSTEM["Yes: Uninstall All"]
    
    REMOVE_SYSTEM --> CHOCO_GIT["choco uninstall git.install"]
    CHOCO_GIT --> CHOCO_FFMPEG["choco uninstall ffmpeg"]
    CHOCO_FFMPEG --> CHOCO_CUDA["choco uninstall cuda"]
    
    KEEP_SYSTEM --> DELETE_INSTALLER["rmdir /s /q installer_files<br/>Lines 76-81"]
    CHOCO_CUDA --> DELETE_INSTALLER
    
    DELETE_INSTALLER --> REBOOT["System Reboot<br/>Lines 86-93"]
```

The script defaults to keeping system packages (git, ffmpeg, CUDA) unless explicitly requested.

**Sources:** [uninstall.bat:26-93]()

### Manual Recovery Procedures

If automated uninstallation fails:

1. **Force Kill Processes**:
   ```batch
   taskkill /f /im python.exe /t
   ```

2. **Manual Directory Deletion**:
   - Delete `%UserProfile%\voice-pro\installer_files\`
   - Retain source code if needed

3. **System Package Cleanup** (optional):
   - Uninstall via Control Panel → Programs
   - Or use `choco uninstall` commands

4. **Registry Cleanup** (if needed):
   - Not required for portable installation
   - No registry keys are created

**Sources:** [uninstall.bat:54](), [uninstall.bat:76-81]()

### Temporary File Management

The batch scripts explicitly set temporary directories to avoid system-wide pollution:

```batch
set TMP=%cd%\installer_files
set TEMP=%cd%\installer_files
```

All temporary files are contained within the installation directory, enabling clean removal.

**Sources:** [start.bat:55-56]()

## Frequently Asked Questions

### Q: Why does the first installation take over an hour?

**A:** The initial setup downloads large AI models, particularly CosyVoice (9GB), and installs Python dependencies. Network speed and system performance affect installation time.

### Q: Can I run Voice-Pro on Mac or Linux?

**A:** No, Voice-Pro currently supports only Windows 10/11 (64-bit). Linux and Mac are explicitly unsupported.

### Q: What's the minimum GPU requirement?

**A:** NVIDIA GPU with CUDA 12.4 support, 4GB+ VRAM (8GB+ recommended). CPU-only processing is not supported for optimal performance.

### Q: How do I get unlimited usage?

**A:** Request a free activation key through [Google Forms](https://forms.gle/anMSmsR5dH9wxE6N6) for Contributor Version, or purchase a Subscription Version for Azure services.

### Q: Why is my subtitle quality poor?

**A:** Try using larger Whisper models (`large` > `medium`), `float` compute type for better quality, and adjust denoise levels based on audio quality.

### Q: Can I process videos longer than 60 seconds in trial version?

**A:** No, trial version is limited to 60 seconds. Upgrade to Contributor or Subscription version for unlimited processing.

**Sources:** [README.md:408-414](), [README.md:467-469](), [README.md:459-462]()

---

