<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 12 Troubleshooting and Error Handling · fetched 2026-11-17 -->

# Troubleshooting and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OneKeyStart.bat](OneKeyStart.bat)
- [README.md](README.md)
- [core/asr_backend/whisperX_local.py](core/asr_backend/whisperX_local.py)
- [core/utils/decorator.py](core/utils/decorator.py)
- [core/utils/delete_retry_dubbing.py](core/utils/delete_retry_dubbing.py)
- [core/utils/onekeycleanup.py](core/utils/onekeycleanup.py)
- [core/utils/pypi_autochoose.py](core/utils/pypi_autochoose.py)
- [docs/pages/docs/start.en-US.md](docs/pages/docs/start.en-US.md)
- [docs/pages/docs/start.zh-CN.md](docs/pages/docs/start.zh-CN.md)
- [installer.py](installer.py)
- [setup.py](setup.py)
- [setup_env.py](setup_env.py)

</details>



This page provides technical documentation on the error handling mechanisms, common failure modes, and troubleshooting utilities within the VideoLingo codebase. It covers the decorator-based retry logic, idempotency patterns, and specific tools for cleaning and recovering from failed tasks.

## 1. Core Error Handling Mechanisms

VideoLingo utilizes a combination of decorators and file-based checks to ensure system resilience and idempotency.

### 1.1 The `except_handler` Retry Decorator
The primary mechanism for handling transient failures (especially in network-bound tasks like LLM or TTS requests) is the `except_handler` decorator. It implements an exponential backoff strategy.

- **Implementation**: [core/utils/decorator.py:10-27]()
- **Key Parameters**:
    - `retry`: Number of retry attempts.
    - `delay`: Initial delay in seconds.
    - `default_return`: If provided, the function returns this value instead of raising an exception after all retries fail.
- **Behavior**: It wraps the target function in a `try-except` block. On failure, it prints a red error message using `rich` and sleeps for `delay * (2**i)` seconds before the next attempt [core/utils/decorator.py:15-25]().

### 1.2 The `check_file_exists` Idempotency Pattern
To prevent redundant processing and allow the pipeline to resume after a failure, the `check_file_exists` decorator is used.

- **Implementation**: [core/utils/decorator.py:34-43]()
- **Behavior**: Before executing the decorated function, it checks if a specified `file_path` exists. If the file is present, it prints a warning and skips the function execution, returning `None` [core/utils/decorator.py:38-41](). This is crucial for the pipeline where users might restart a task that failed halfway through.

### 1.3 Natural Language to Code Entity Mapping: Error Handling

```mermaid
graph TD
    subgraph "Logic_Layer"
        EH["except_handler_Decorator"]
        CFE["check_file_exists_Decorator"]
    end

    subgraph "Execution_Layer"
        WHX["whisperX_local.py"]
        GPT["ask_gpt.py"]
        TTS["tts_main.py"]
        PP["pypi_autochoose.py"]
    end

    EH -- "Wraps" --> WHX
    EH -- "Wraps" --> GPT
    EH -- "Wraps" --> PP
    CFE -- "Protects" --> WHX
    CFE -- "Protects" --> TTS

    style EH stroke-dasharray: 5 5
    style CFE stroke-dasharray: 5 5
```
Sources: [core/utils/decorator.py:10-43](), [core/asr_backend/whisperX_local.py:54-54](), [core/asr_backend/whisperX_local.py:78-78]()

---

## 2. Common Technical Issues and Troubleshooting

### 2.1 CUDA and Dependency Conflicts
VideoLingo requires specific versions of PyTorch and CUDA to handle `WhisperX` and `Demucs` without conflicts.

- **NVIDIA GPU Detection**: The `installer.py` script uses `nvidia-smi` to detect GPUs and drivers [installer.py:158-166]().
- **CUDA Version Matching**: The system detects the driver's CUDA version via `nvidia-smi` [installer.py:168-176]() and maps it to the best PyTorch wheel index (e.g., `cu129` for Blackwell/RTX 50 series, `cu128`, or `cu126`) [installer.py:179-191]().
- **Dependency Conflicts**: The installer uses a stage-based approach, installing PyTorch first to lock the CUDA version [installer.py:215-225](), and advises against using `conda-forge` for FFmpeg as it often lacks the `libmp3lame` encoder [docs/pages/docs/start.zh-CN.md:141]().

### 2.2 WhisperX and HuggingFace Mirrors
Local transcription often fails due to network issues reaching HuggingFace or model alignment limitations.
- **Mirror Detection**: `check_hf_mirror()` in `whisperX_local.py` pings `huggingface.co` and `hf-mirror.com` to select the fastest endpoint, setting the `HF_ENDPOINT` environment variable [core/asr_backend/whisperX_local.py:54-80]().
- **PyTorch 2.6+ Compatibility**: VideoLingo monkey-patches `torch.load` to set `weights_only=False` because `pyannote` checkpoints contain `omegaconf` objects that fail the default safety checks in newer PyTorch versions [core/asr_backend/whisperX_local.py:14-27]().
- **Numeric Character Limitation**: `wav2vac` (used for alignment) cannot map numeric characters (e.g., "1") to spoken forms ("one"), which may cause early truncation of subtitles ending in numbers [README.md:173]().

### 2.3 LLM Response Debugging
When the LLM fails to return valid JSON or consistent array lengths:
- **gpt_log**: All LLM interactions are cached in `output/gpt_log/`.
- **Cache Invalidation**: If a parsing error occurs, users are advised to delete the `output` folder and retry with a different LLM to avoid reading previous erroneous responses from the cache [README.md:175]().

---

## 3. Cleanup and Recovery Utilities

### 3.1 `onekeycleanup.py`
This utility manages the `output/` folder by archiving current task artifacts into a `history/` directory.
- **Logic**: It finds the current video name [core/utils/onekeycleanup.py:8-11](), creates a directory structure in `history/` (including `log` and `gpt_log` subfolders), and moves all files from `output/` to the archive [core/utils/onekeycleanup.py:12-32]().
- **Sanitization**: It includes a `sanitize_filename` function to remove disallowed characters (e.g., `< > : " / \ | ? *`) to ensure compatibility across filesystems [core/utils/onekeycleanup.py:71-76]().

### 3.2 `delete_retry_dubbing.py`
When a dubbing task fails or requires a redo with different settings, this script clears specific audio artifacts without affecting transcription or translation.
- **Target Files**: Deletes `output/dub.wav`, `output/output_dub.mp4`, and the entire `output/audio/segs` folder [core/utils/delete_retry_dubbing.py:4-28]().

### 3.3 Task Recovery Flow

```mermaid
sequenceDiagram
    participant U as User
    participant SR as st.py_Streamlit
    participant CL as onekeycleanup.py
    participant DRD as delete_retry_dubbing.py

    U->>SR: Click "Archive to history"
    SR->>CL: cleanup()
    CL->>CL: find_media_file()
    CL->>CL: Move output/* to history/video_name/
    CL->>SR: Complete
    
    U->>SR: Dubbing failed, click "Retry Dubbing"
    SR->>DRD: delete_dubbing_files()
    DRD->>DRD: remove output/dub.wav
    DRD->>DRD: rmtree output/audio/segs
    DRD->>SR: Ready to retry dubbing stage
```
Sources: [core/utils/onekeycleanup.py:6-38](), [core/utils/delete_retry_dubbing.py:4-28]()

---

## 4. Troubleshooting Table: Quick Reference

| Symptom | Code Location / Tool | Resolution |
| :--- | :--- | :--- |
| `cublas64_12.dll` not found | `installer.py` | Do not manually install PyTorch cu130/131; use the automated script to match `cu126/128/129` [docs/pages/docs/start.zh-CN.md:134]() |
| LLM JSON parsing error | `output/gpt_log/` | Delete `output` folder and retry with a model >30B (e.g., Claude 3.5 Sonnet) [README.md:175](), [docs/pages/docs/start.en-US.md:24]() |
| Dubbing sync/intonation issues | `delete_retry_dubbing.py` | Run script to clear `segs/` and retry; adjust TTS speed rate settings [README.md:177](), [core/utils/delete_retry_dubbing.py:20-28]() |
| FFmpeg missing encoders | `installer.py` | Install via `choco install ffmpeg` or `brew install ffmpeg`; avoid `conda-forge` version [docs/pages/docs/start.zh-CN.md:136-141]() |
| `pyannote` checkpoint load error | `whisperX_local.py` | Ensure the `torch.load` monkey-patch is active [core/asr_backend/whisperX_local.py:14-27]() |
| Subtitle truncation on numbers | `whisperX_local.py` | Known `wav2vac` limitation; manually edit SRT or enable Voice Separation [README.md:173]() |

Sources: [installer.py:179-191](), [core/asr_backend/whisperX_local.py:14-27](), [core/utils/delete_retry_dubbing.py:4-28](), [docs/pages/docs/start.zh-CN.md:134-141](), [README.md:171-180]()

---

