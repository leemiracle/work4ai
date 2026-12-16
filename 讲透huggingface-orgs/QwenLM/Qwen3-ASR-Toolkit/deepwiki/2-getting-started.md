<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR-Toolkit · page 2 Getting Started · fetched 2026-11-18 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide for installing, configuring, and using the Qwen3-ASR-Toolkit CLI tool. It covers the prerequisites, installation methods, basic configuration, and initial usage examples to help you start transcribing audio and video files using the Qwen-ASR API.

For detailed information about the system architecture and internal components, see [System Architecture](#3). For development setup and contributing to the codebase, see [Development](#5).

## Prerequisites

Before installing the toolkit, ensure your system meets the following requirements:

### System Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.8+ | Core runtime environment |
| FFmpeg | Latest stable | Media file processing and format conversion |
| DashScope API Key | - | Authentication for Qwen-ASR API access |

### FFmpeg Installation

The toolkit requires FFmpeg for handling diverse audio and video formats through the fallback mechanism in [audio_tools.py]().

#### Platform-Specific Installation

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from the official FFmpeg website and add to system PATH.

### DashScope API Key Setup

Obtain your API key from the [DashScope Console](https://dashscope.console.aliyun.com/apiKey). For security and convenience, set it as an environment variable:

**Linux/macOS:**
```bash
export DASHSCOPE_API_KEY="your_api_key_here"
# Add to ~/.bashrc, ~/.zshrc, or ~/.profile for persistence
```

**Windows (PowerShell):**
```powershell
$env:DASHSCOPE_API_KEY="your_api_key_here"
```

Sources: [README.md:32-58]()

## Installation Methods

The toolkit can be installed via PyPI or from source, as defined in [setup.py]().

### PyPI Installation Flow

```mermaid
graph TD
    USER["User Terminal"] --> PIP["pip install qwen3-asr-toolkit"]
    PIP --> PYPI["PyPI Package Registry"]
    PYPI --> DEPS["Install Dependencies"]
    DEPS --> REQ["requirements.txt"]
    REQ --> DASH["dashscope"]
    REQ --> LIB["librosa"]
    REQ --> VAD["silero_vad"]
    REQ --> PYDUB["pydub"]
    REQ --> SF["soundfile"]
    REQ --> TQDM["tqdm"]
    DEPS --> ENTRY["Create Console Entry Point"]
    ENTRY --> CLI["qwen3-asr command available"]
    CLI --> READY["Installation Complete"]
```

**Recommended Installation:**
```bash
pip install qwen3-asr-toolkit
```

This method installs the package and creates the `qwen3-asr` console command via the entry point defined in [setup.py:17-21]().

### Source Installation Flow

```mermaid
graph TD
    USER["User Terminal"] --> CLONE["git clone https://github.com/QwenLM/Qwen3-ASR-Toolkit.git"]
    CLONE --> CD["cd Qwen3-ASR-Toolkit"]
    CD --> INSTALL["pip install ."]
    INSTALL --> SETUP["setup.py execution"]
    SETUP --> PKG["qwen3_asr_toolkit package"]
    PKG --> ENTRY_SRC["Entry point: qwen3_asr_toolkit.call_api:main"]
    ENTRY_SRC --> CLI_SRC["qwen3-asr command available"]
    CLI_SRC --> READY_SRC["Installation Complete"]
```

**Development Installation:**
```bash
git clone https://github.com/QwenLM/Qwen3-ASR-Toolkit.git
cd Qwen3-ASR-Toolkit
pip install .
```

Sources: [README.md:60-85](), [setup.py:1-33]()

## CLI Interface and Usage

Once installed, the toolkit is accessible through the `qwen3-asr` command, which maps to [qwen3_asr_toolkit.call_api:main]() as defined in [setup.py:19]().

### Command Structure and Arguments

```mermaid
graph LR
    CMD["qwen3-asr"] --> ARGS["Command Arguments"]
    ARGS --> INPUT["-i/--input<br/>REQUIRED<br/>Audio/Video file path"]
    ARGS --> KEY["-key/--dashscope-api-key<br/>OPTIONAL<br/>API authentication"]
    ARGS --> THREADS["-j/--num-threads<br/>OPTIONAL<br/>Default: 4<br/>Parallel processing"]
    ARGS --> VERBOSE["-v/--verbose<br/>OPTIONAL<br/>Detailed logging"]
    
    INPUT --> MAIN["call_api.py:main()"]
    KEY --> MAIN
    THREADS --> MAIN
    VERBOSE --> MAIN
```

### Argument Reference

| Argument | Short Form | Type | Default | Description |
|----------|------------|------|---------|-------------|
| `--input` | `-i` | Required | - | Path to audio/video file |
| `--dashscope-api-key` | `-key` | Optional | `DASHSCOPE_API_KEY` env var | DashScope API key |
| `--num-threads` | `-j` | Optional | 4 | Concurrent API call threads |
| `--verbose` | `-v` | Optional | False | Enable detailed logging |

### Basic Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "qwen3-asr command"
    participant Main as "call_api.py:main()"
    participant ArgParse as "argparse.ArgumentParser"
    participant Pipeline as "Processing Pipeline"
    
    User->>CLI: "qwen3-asr -i audio.mp4"
    CLI->>Main: "Execute entry point"
    Main->>ArgParse: "Parse command arguments"
    ArgParse->>Main: "Parsed arguments object"
    Main->>Pipeline: "Begin audio processing"
    Pipeline->>User: "Output transcription"
```

Sources: [README.md:87-108](), [setup.py:17-21]()

## Usage Examples

### Basic Transcription

Transcribe a video file using default settings with environment variable API key:

```bash
qwen3-asr -i "/path/to/lecture.mp4"
```

This command:
1. Loads the video via [audio_tools.load_audio()]()
2. Processes through [call_api.py:main()]()
3. Outputs to `lecture.txt` in the same directory

### High-Throughput Processing

Increase parallel processing for faster transcription:

```bash
qwen3-asr -i "/path/to/podcast.wav" -j 8 -key "your_api_key"
```

This utilizes 8 concurrent threads in the `ThreadPoolExecutor` within [call_api.py]().

### Debug Mode

Enable verbose logging for troubleshooting:

```bash
qwen3-asr -i "/path/to/meeting.m4a" -v
```

Verbose mode displays:
- VAD chunking details from [audio_tools.process_vad()]()
- API call progress via `tqdm` progress bars
- Processing pipeline status

Sources: [README.md:112-138]()

## Output and Verification

### Output Locations

The toolkit generates output in two locations:

1. **Terminal Display**: Real-time transcription results
2. **Text File**: Saved alongside input file with `.txt` extension

### Output Flow

```mermaid
graph TD
    API["Parallel API Calls"] --> COLLECT["Result Collection"]
    COLLECT --> SORT["Temporal Sorting"]
    SORT --> AGGREGATE["Text Aggregation"]
    AGGREGATE --> TERMINAL["Terminal Output"]
    AGGREGATE --> FILE["Save .txt File"]
    
    FILE --> SAME_DIR["Same directory as input"]
    SAME_DIR --> BASENAME["Input basename + .txt"]
    
    TERMINAL --> USER["User sees results"]
    FILE --> USER
```

### Verification Steps

1. **Check Installation**:
   ```bash
   qwen3-asr --help
   ```

2. **Verify Dependencies**: Ensure all packages from [requirements.txt]() are installed
   
3. **Test API Connectivity**: Run with a short audio file to verify API key and connectivity

4. **Validate FFmpeg**: Test with various audio formats to ensure FFmpeg integration works

Sources: [README.md:106-108]()

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `qwen3-asr: command not found` | Entry point not created | Reinstall package, check Python PATH |
| FFmpeg errors | Missing FFmpeg installation | Install FFmpeg for your platform |
| API authentication errors | Missing/invalid API key | Set `DASHSCOPE_API_KEY` environment variable |
| Memory issues with large files | Insufficient system resources | Reduce thread count with `-j` parameter |

Sources: [README.md:32-41](), [setup.py:17-21]()

---

