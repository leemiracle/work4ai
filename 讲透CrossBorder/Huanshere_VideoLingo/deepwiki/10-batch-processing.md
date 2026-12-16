<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 10 Batch Processing · fetched 2026-11-17 -->

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch/OneKeyBatch.bat](batch/OneKeyBatch.bat)
- [batch/OneKeyBatch_uv.bat](batch/OneKeyBatch_uv.bat)
- [batch/README.md](batch/README.md)
- [batch/README.zh.md](batch/README.zh.md)
- [batch/tasks_setting.xlsx](batch/tasks_setting.xlsx)
- [batch/utils/batch_processor.py](batch/utils/batch_processor.py)
- [batch/utils/settings_check.py](batch/utils/settings_check.py)
- [batch/utils/video_processor.py](batch/utils/video_processor.py)

</details>



This document describes the batch processing system in VideoLingo, which allows users to process multiple videos sequentially without manual intervention. Batch processing is particularly useful for translating and dubbing large collections of videos using the same or different configuration settings.

## 1. Overview

VideoLingo's batch processing system provides an automated way to process multiple videos defined in a configuration spreadsheet. Each video can have its own source and target language settings and dubbing options. The system handles errors gracefully, allowing for retries of failed tasks, and saves all outputs in an organized directory structure.

### System Components Diagram

```mermaid
flowchart TD
    subgraph "Batch Control Space"
        TasksFile["tasks_setting.xlsx"]
        BatchProcessor["batch/utils/batch_processor.py"]
        SettingsCheck["batch/utils/settings_check.py"]
    end
    
    subgraph "Execution Space"
        VideoProcessor["batch/utils/video_processor.py"]
        Pipeline["core/ Pipeline Modules"]
        OneKeyBatch["batch/OneKeyBatch.bat"]
    end
    
    subgraph "Data Space"
        InputFiles["batch/input/"]
        BatchOutput["batch/output/"]
        ErrorOutput["batch/output/ERROR/"]
        MainOutput["output/"]
    end

    OneKeyBatch -->|calls| BatchProcessor
    BatchProcessor -->|invokes| SettingsCheck
    BatchProcessor -->|iterates tasks| VideoProcessor
    VideoProcessor -->|orchestrates| Pipeline
    SettingsCheck -->|validates| InputFiles
    SettingsCheck -->|validates| TasksFile
    VideoProcessor -->|reads| InputFiles
    VideoProcessor -->|writes temporary| MainOutput
    VideoProcessor -->|moves final| BatchOutput
    VideoProcessor -->|moves failure| ErrorOutput
```

Sources: [batch/utils/batch_processor.py:1-12](), [batch/utils/video_processor.py:1-18](), [batch/utils/settings_check.py:1-12](), [batch/OneKeyBatch.bat:1-12]()

## 2. Batch Configuration

The batch process is configured using an Excel spreadsheet named `tasks_setting.xlsx` located in the `batch` directory. This file defines which videos to process and their specific settings.

### 2.1 Configuration Spreadsheet Schema

The spreadsheet must contain the following columns:

| Column Name | Description | Required | Acceptable Values |
|-------------|-------------|----------|-------------------|
| `Video File` | Local filename or YouTube URL | Yes | `video.mp4`, `https://...` |
| `Source Language` | Source language code | No | `en`, `zh`, `ja`, etc. |
| `Target Language` | Target language description | No | Natural language (e.g., "German") |
| `Dubbing` | Enable audio dubbing | No | `0` (No), `1` (Yes) |
| `Status` | Processing status | No | Managed by system |

If language fields are left empty, the system defaults to the settings currently stored in `config.yaml` via `load_key` [batch/utils/batch_processor.py:15-16]().

Sources: [batch/utils/batch_processor.py:29-33](), [batch/utils/settings_check.py:32-49](), [batch/README.md:18-31]()

## 3. Processing Workflow

The `process_batch` function in `batch_processor.py` orchestrates the entire loop.

### 3.1 Step-by-Step Logic
1. **Settings Validation**: Calls `check_settings()` to ensure all files listed in the Excel exist in `batch/input` and dubbing values are valid [batch/utils/batch_processor.py:26-27]().
2. **Task Iteration**: Iterates through rows in `tasks_setting.xlsx`. It skips tasks where `Status` is already "Done" [batch/utils/batch_processor.py:30-31]().
3. **Configuration Injection**: For each task, it calls `record_and_update_config()` to temporarily update `whisper.language` and `target_language` in the system configuration [batch/utils/batch_processor.py:70]().
4. **Execution**: Calls `process_video()` from `video_processor.py` [batch/utils/batch_processor.py:75]().
5. **Cleanup**: After each video, it restores the original configuration and triggers Python garbage collection `gc.collect()` [batch/utils/batch_processor.py:81-87]().

Sources: [batch/utils/batch_processor.py:25-95](), [batch/utils/settings_check.py:13-53]()

## 4. Error Handling and Restoration

VideoLingo implements a specialized "ERROR restoration" logic to handle interruptions and resume failed tasks.

### 4.1 Error Preservation
If a step in `process_video` fails after 3 attempts, the `cleanup(ERROR_OUTPUT_DIR)` function is called to move the current `output/` folder contents to `batch/output/ERROR/[video_name]` [batch/utils/video_processor.py:63-64]().

### 4.2 Restoration Logic
When `process_batch` encounters a row where `Status` contains "Error" [batch/utils/batch_processor.py:35-37]():
1. It locates the corresponding folder in `batch/output/ERROR/` [batch/utils/batch_processor.py:40]().
2. It copies all preserved files (subtitles, logs, etc.) back into the root `output/` folder, ensuring the directory structure is maintained [batch/utils/batch_processor.py:47-59]().
3. It sets `is_retry=True` when calling `process_video`, which prevents the system from wiping the `output/` folder at the start of the run [batch/utils/video_processor.py:19-21]().

### 4.3 Step-Level Retries
Inside `process_video`, each pipeline step is wrapped in a retry loop (up to 3 attempts) using a `try-except` block. If an attempt fails, it prints a retry message and proceeds to the next attempt [batch/utils/video_processor.py:43-68]().

Sources: [batch/utils/batch_processor.py:35-62](), [batch/utils/video_processor.py:45-68]()

## 5. Implementation Detail: Video Processor

The `video_processor.py` defines the sequence of operations for a single video.

### Function Association Diagram

```mermaid
flowchart TD
    subgraph "video_processor.py Entities"
        PV["process_video()"]
        PIF["process_input_file()"]
        SS["split_sentences()"]
        ST["summarize_and_translate()"]
        PAS["process_and_align_subtitles()"]
        GAT["gen_audio_tasks()"]
    end

    subgraph "Core Pipeline Entities"
        ASR["_2_asr.transcribe"]
        NLP["_3_1_split_nlp.split_by_spacy"]
        TRANS["_4_2_translate.translate_all"]
        SUB["_7_sub_into_vid.merge_subtitles_to_video"]
        DUB["_12_dub_to_vid.merge_video_audio"]
    end

    PV --> PIF
    PV --> ASR
    PV --> SS
    SS --> NLP
    PV --> ST
    ST --> TRANS
    PV --> PAS
    PV --> SUB
    PV -.->|if dubbing| GAT
    PV -.->|if dubbing| DUB
```

### Step Sequence
The processing sequence is defined as a list of tuples containing a display name and a function reference (often using `partial` for arguments) [batch/utils/video_processor.py:23-40]():
1. **Input Processing**: `process_input_file` (Handles YouTube download via `_1_ytdlp` or local copy) [batch/utils/video_processor.py:79-88]().
2. **ASR**: `_2_asr.transcribe`.
3. **NLP**: `split_sentences` (Combines SpaCy and Meaning-based splitting) [batch/utils/video_processor.py:90-93]().
4. **Translation**: `summarize_and_translate` (Summary extraction and LLM translation) [batch/utils/video_processor.py:94-97]().
5. **Subtitles**: `process_and_align_subtitles` and `merge_subtitles_to_video` [batch/utils/video_processor.py:98-101]().
6. **Dubbing (Optional)**: Audio task generation via `gen_audio_tasks` [batch/utils/video_processor.py:102-105](), reference extraction, TTS, and final muxing [batch/utils/video_processor.py:32-40]().

Sources: [batch/utils/video_processor.py:19-72](), [batch/utils/video_processor.py:79-105]()

## 6. Directory Flow

The system manages data across four primary locations:

1. **`batch/input/`**: Source local video files [batch/utils/video_processor.py:13]().
2. **`output/`**: The "working" directory where intermediate artifacts (logs, temporary WAVs) are stored during processing [batch/utils/video_processor.py:14]().
3. **`batch/output/`**: The final destination for successfully processed tasks. The `cleanup(SAVE_DIR)` call moves the entire `output/` content here upon success [batch/utils/video_processor.py:71]().
4. **`batch/output/ERROR/`**: The destination for failed tasks, allowing for later restoration [batch/utils/video_processor.py:16]().

Sources: [batch/utils/video_processor.py:13-16](), [batch/utils/video_processor.py:71](), [batch/utils/batch_processor.py:40]()

## 7. Execution

### One-Key Execution
Windows users can use `OneKeyBatch.bat` (Conda) [batch/OneKeyBatch.bat:5-8]() or `OneKeyBatch_uv.bat` (UV) [batch/OneKeyBatch_uv.bat:5-6](), which activate the respective environment and execute the processor.

### Manual Execution
```bash
python batch/utils/batch_processor.py
```

### Safety Note
The `tasks_setting.xlsx` file must be closed during execution, as the `pandas.to_excel` function will fail if the file is locked by another application (like Excel) [batch/utils/batch_processor.py:85](), [batch/README.md:38]().

Sources: [batch/OneKeyBatch.bat](), [batch/OneKeyBatch_uv.bat](), [batch/utils/batch_processor.py:96-97](), [batch/README.md:32-38]()

---

