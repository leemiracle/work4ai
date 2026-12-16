<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 6 Output & File Management · fetched 2026-11-25 -->

# Output & File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [backend/tests/test_backend_bgm_separation.py](backend/tests/test_backend_bgm_separation.py)
- [modules/utils/constants.py](modules/utils/constants.py)
- [modules/utils/files_manager.py](modules/utils/files_manager.py)
- [modules/uvr/music_separator.py](modules/uvr/music_separator.py)
- [modules/whisper/base_transcription_pipeline.py](modules/whisper/base_transcription_pipeline.py)
- [modules/whisper/data_classes.py](modules/whisper/data_classes.py)
- [tests/test_config.py](tests/test_config.py)

</details>



This page documents the output file generation, directory structure, file naming conventions, and storage management in Whisper-WebUI. It covers subtitle file formats, BGM separation outputs, model caching locations, and how the application organizes and stores generated files.

For information about the transcription pipeline that generates these outputs, see [Transcription Pipeline](#3). For translation output specifics, see [Translation System](#5).

---

## Output Directory Structure

The application uses a hierarchical directory structure to organize different types of outputs and cached models. The root output directory is configurable via the `--output_dir` command-line argument, defaulting to `OUTPUT_DIR` constant.

```mermaid
graph TD
    ROOT["output_dir<br/>(Default: ./outputs)"]
    
    ROOT --> SUBTITLES["Subtitle Files<br/>*.srt, *.vtt, *.txt, *.lrc"]
    ROOT --> TRANS_DIR["translations/<br/>Translated Subtitles"]
    ROOT --> UVR_DIR["UVR/<br/>BGM Separation"]
    
    UVR_DIR --> INST["instrumental/<br/>Background Music"]
    UVR_DIR --> VOCALS["vocals/<br/>Voice Only"]
    
    ROOT_MODELS["models/<br/>(Model Storage)"]
    ROOT_MODELS --> WHISPER_DIR["Whisper/<br/>OpenAI Whisper Models"]
    ROOT_MODELS --> FASTER_DIR["faster-whisper/<br/>CTranslate2 Models"]
    ROOT_MODELS --> INSANE_DIR["insanely-fast-whisper/<br/>Optimized Models"]
    ROOT_MODELS --> DIAR_DIR["diarization/<br/>Pyannote Models"]
    ROOT_MODELS --> NLLB_DIR["nllb/<br/>Translation Models"]
    ROOT_MODELS --> UVR_MODELS["uvr/<br/>BGM Separation Models"]
```

**Sources:** [app.py:7-9](), [app.py:39-43](), [modules/uvr/music_separator.py:37-40]()

### Directory Initialization

The application automatically creates necessary directories during initialization:

| Component | Directory Creation | Code Reference |
|-----------|-------------------|----------------|
| Base Output | `os.makedirs(self.output_dir, exist_ok=True)` | [modules/whisper/base_transcription_pipeline.py:41]() |
| Model Storage | `os.makedirs(self.model_dir, exist_ok=True)` | [modules/whisper/base_transcription_pipeline.py:42]() |
| Translation Output | `os.path.join(self.args.output_dir, "translations")` | [app.py:39]() |
| BGM Instrumental | `os.path.join(self.output_dir, "instrumental")` | [modules/uvr/music_separator.py:37-39]() |
| BGM Vocals | `os.path.join(self.output_dir, "vocals")` | [modules/uvr/music_separator.py:38-40]() |

The `open_folder` static method in the `App` class creates directories if they don't exist when users attempt to open them via the folder button in the UI.

**Sources:** [modules/whisper/base_transcription_pipeline.py:38-42](), [app.py:324-330]()

---

## Subtitle File Formats

The application supports four subtitle formats, selectable via the `dd_file_format` dropdown component in the UI.

### Supported Formats

```mermaid
graph LR
    INPUT["Transcribed Segments<br/>List[Segment]"]
    
    INPUT --> GEN_FILE["generate_file()<br/>subtitle_manager"]
    
    GEN_FILE --> SRT["SRT Format<br/>SubRip Subtitle"]
    GEN_FILE --> VTT["WebVTT Format<br/>Web Video Text Tracks"]
    GEN_FILE --> TXT["TXT Format<br/>Plain Text"]
    GEN_FILE --> LRC["LRC Format<br/>Lyrics File"]
    
    SRT --> OPTIONS["writer_options<br/>highlight_words"]
    VTT --> OPTIONS
    TXT --> OPTIONS
    LRC --> OPTIONS
```

**Sources:** [app.py:61](), [modules/whisper/base_transcription_pipeline.py:260-262]()

### Format Selection and Options

The file format is controlled through the UI dropdown and passed to the transcription pipeline:

- **Format Dropdown**: `dd_file_format = gr.Dropdown(choices=["SRT", "WebVTT", "txt", "LRC"], ...)`
- **Default Format**: Loaded from `default_parameters.yaml` under `whisper.file_format`
- **Writer Options**: Configured based on `whisper_params.word_timestamps` setting

```python
writer_options = {
    "highlight_words": True if params.whisper.word_timestamps else False
}
```

**Sources:** [app.py:61](), [modules/whisper/base_transcription_pipeline.py:260-262](), [modules/whisper/base_transcription_pipeline.py:352-354]()

### File Generation Process

```mermaid
sequenceDiagram
    participant Pipeline as BaseTranscriptionPipeline
    participant Run as run()
    participant Transcribe as transcribe_file/mic/youtube()
    participant Manager as subtitle_manager
    participant FS as File System
    
    Pipeline->>Run: Audio + Parameters
    Run->>Run: Process Audio
    Run-->>Transcribe: List[Segment] + elapsed_time
    
    Transcribe->>Manager: generate_file()
    Note over Manager: output_dir<br/>output_file_name<br/>output_format<br/>result<br/>add_timestamp<br/>**writer_options
    
    Manager->>Manager: Format segments
    Manager->>FS: Write file
    FS-->>Manager: file_path
    Manager-->>Transcribe: (subtitle_text, file_path)
    
    Transcribe->>Transcribe: Read file content
    Transcribe-->>Pipeline: (result_str, file_path)
```

The `generate_file` function (from `modules.utils.subtitle_manager`) is called with the following parameters:
- `output_dir`: Target directory for the subtitle file
- `output_file_name`: Base name without extension
- `output_format`: One of ["SRT", "WebVTT", "txt", "LRC"]
- `result`: List of `Segment` objects containing transcription
- `add_timestamp`: Boolean to append timestamp to filename
- `**writer_options`: Additional options like `highlight_words`

**Sources:** [modules/whisper/base_transcription_pipeline.py:285-301](), [modules/whisper/base_transcription_pipeline.py:368-375](), [modules/whisper/base_transcription_pipeline.py:434-441]()

---

## File Naming Conventions

The application uses consistent naming patterns across different input sources and output types.

### Base Name Extraction by Source

```mermaid
graph TD
    SOURCE{Input Source}
    
    SOURCE -->|File Upload| FILE_NAME["Extract from file path<br/>os.path.basename(file)"]
    SOURCE -->|YouTube URL| YT_NAME["Sanitized video title<br/>safe_filename(yt.title)"]
    SOURCE -->|Microphone| MIC_NAME["Fixed name: 'Mic'"]
    SOURCE -->|UVR Separation| UVR_NAME["From audio input<br/>or timestamp-based"]
    
    FILE_NAME --> STRIP["Strip extension<br/>os.path.splitext()"]
    YT_NAME --> STRIP
    MIC_NAME --> ADD_TS
    UVR_NAME --> ADD_TS
    
    STRIP --> ADD_TS{add_timestamp?}
    ADD_TS -->|Yes| TIMESTAMP["Append timestamp<br/>generate_file()"]
    ADD_TS -->|No| FINAL["Final filename"]
    TIMESTAMP --> FINAL
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:282](), [modules/whisper/base_transcription_pipeline.py:367](), [modules/whisper/base_transcription_pipeline.py:433]()

### Timestamp Format

When `add_timestamp` is enabled (via `cb_timestamp` checkbox in UI), the `generate_file` function appends a timestamp to the filename. The timestamp format is determined by the `subtitle_manager` module implementation.

**UI Control**: 
```python
cb_timestamp = gr.Checkbox(
    value=whisper_params["add_timestamp"],
    label=_("Add a timestamp to the end of the filename"),
    interactive=True
)
```

**Sources:** [app.py:66-68](), [modules/whisper/base_transcription_pipeline.py:245]()

### BGM Separation Naming

Background music separation follows a distinct naming pattern:

| Input Type | Base Name Generation | Example Output |
|------------|---------------------|----------------|
| File Path | Extract basename | `song.mp3` → `song-instrumental.wav` |
| NumPy Array | Timestamp-based | `UVR-{timestamp}` → `UVR-0125143022-instrumental.wav` |
| Video File | Extract basename | `video.mp4` → `video-instrumental.wav` |

```python
if isinstance(audio, str):
    output_filename, ext = os.path.basename(audio), ".wav"
    output_filename, orig_ext = os.path.splitext(output_filename)
else:
    timestamp = datetime.now().strftime("%m%d%H%M%S")
    output_filename, ext = f"UVR-{timestamp}", ".wav"
```

Output files are always saved with the `.wav` extension and include suffixes:
- Instrumental: `{output_filename}-instrumental.wav`
- Vocals: `{output_filename}-vocals.wav`

**Sources:** [modules/uvr/music_separator.py:100-113](), [modules/uvr/music_separator.py:140-144]()

### Special Characters and Sanitization

For YouTube videos, the `safe_filename` function from `subtitle_manager` sanitizes the video title to ensure valid filenames across different operating systems.

**Sources:** [modules/whisper/base_transcription_pipeline.py:433]()

---

## Save Location Options

The application provides flexible output location options, particularly useful in Google Colab environments.

### Standard Output Flow

```mermaid
graph LR
    PROCESS["Pipeline Processing"]
    
    PROCESS --> STD_OUT["Standard Output<br/>output_dir/"]
    
    STD_OUT --> SUB_FILE["Subtitle File<br/>{name}.{format}"]
    
    subgraph "Gradio UI Display"
        TB_IND["tb_indicator<br/>Textbox"]
        FILES["files_subtitles<br/>gr.Files()"]
    end
    
    SUB_FILE --> TB_IND
    SUB_FILE --> FILES
    
    BTN_OPEN["btn_openfolder<br/>📂 Button"] -.->|opens| STD_OUT
```

**Sources:** [app.py:136-138](), [app.py:146]()

### Colab Mode: Dual Output

When running in Colab mode (`--colab` argument), the application offers additional options:

```mermaid
graph TD
    COLAB_MODE{Colab Mode Enabled}
    
    COLAB_MODE -->|Yes| INPUT_FOLDER["Input Folder Path<br/>tb_input_folder"]
    INPUT_FOLDER --> INCLUDE_SUB["Include Subdirectories?<br/>cb_include_subdirectory"]
    INPUT_FOLDER --> SAVE_SAME["Save at Same Dir?<br/>cb_save_same_dir"]
    
    SAVE_SAME -->|True| DUAL_SAVE["Dual Save Mode"]
    SAVE_SAME -->|False| STD_SAVE["Standard Save Only"]
    
    DUAL_SAVE --> SAME_DIR["Same as Input<br/>os.path.dirname(file)"]
    DUAL_SAVE --> OUTPUT_DIR["Standard Output<br/>self.output_dir"]
    
    STD_SAVE --> OUTPUT_DIR
    
    COLAB_MODE -->|No| STD_FLOW["Standard Flow Only"]
    STD_FLOW --> OUTPUT_DIR
```

**Implementation**:
```python
if save_same_dir and input_folder_path:
    output_dir = os.path.dirname(file)
    subtitle, file_path = generate_file(
        output_dir=output_dir,
        ...
    )

# Always save to standard output_dir as well
subtitle, file_path = generate_file(
    output_dir=self.output_dir,
    ...
)
```

**Sources:** [app.py:117-130](), [modules/whisper/base_transcription_pipeline.py:283-301]()

| Parameter | Type | Purpose | Visibility |
|-----------|------|---------|------------|
| `tb_input_folder` | gr.Textbox | Specify input folder path | Colab mode only |
| `cb_include_subdirectory` | gr.Checkbox | Process subdirectories | Colab mode only |
| `cb_save_same_dir` | gr.Checkbox | Save in input file location | Colab mode only |

**Sources:** [app.py:117-130](), [modules/whisper/base_transcription_pipeline.py:217-242]()

---

## BGM Separation Output Management

Background music separation generates two audio files per input: instrumental and vocals tracks.

### Output Organization

```mermaid
graph TD
    AUDIO_IN["Input Audio<br/>File or NumPy Array"]
    
    AUDIO_IN --> SEPARATOR["MusicSeparator.separate()"]
    
    SEPARATOR --> INST_ARRAY["Instrumental NumPy Array<br/>result['instrumental'].T"]
    SEPARATOR --> VOCAL_ARRAY["Vocals NumPy Array<br/>result['vocals'].T"]
    
    INST_ARRAY --> SAVE_CHECK{save_file?}
    VOCAL_ARRAY --> SAVE_CHECK
    
    SAVE_CHECK -->|True| WRITE_FILES["Write to Disk<br/>soundfile.write()"]
    SAVE_CHECK -->|False| RETURN_ARRAYS["Return Arrays Only<br/>No Disk I/O"]
    
    WRITE_FILES --> INST_FILE["output_dir/instrumental/<br/>{name}-instrumental.wav"]
    WRITE_FILES --> VOCAL_FILE["output_dir/vocals/<br/>{name}-vocals.wav"]
    
    INST_FILE --> FILE_PATHS["List[file_paths]"]
    VOCAL_FILE --> FILE_PATHS
    
    RETURN_ARRAYS --> EMPTY_LIST["Empty List"]
```

**Sources:** [modules/uvr/music_separator.py:76-146]()

### File Format and Sample Rate

All BGM separation outputs are saved in WAV format with the original sample rate preserved:

```python
if isinstance(audio, str):
    if is_video(audio):
        audio = load_audio(audio)
        sample_rate = 16000
    else:
        self.audio_info = torchaudio.info(audio)
        sample_rate = self.audio_info.sample_rate
else:
    sample_rate = 16000

# Write files
sf.write(instrumental_output_path, instrumental, sample_rate, format="WAV")
sf.write(vocals_output_path, vocals, sample_rate, format="WAV")
```

**Sources:** [modules/uvr/music_separator.py:100-143]()

### UI Integration

The BGM Separation tab in the UI provides controls and output displays:

| Component | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `files_audio` | gr.Files | Upload audio files | [app.py:273]() |
| `dd_uvr_model_size` | gr.Dropdown | Select UVR model | [app.py:276-277]() |
| `dd_uvr_device` | gr.Dropdown | Select device (CPU/CUDA) | [app.py:274-275]() |
| `nb_uvr_segment_size` | gr.Number | Configure segment size | [app.py:278-279]() |
| `ad_instrumental` | gr.Audio | Play instrumental output | [app.py:285]() |
| `ad_vocals` | gr.Audio | Play vocals output | [app.py:288]() |
| `btn_open_instrumental_folder` | gr.Button | Open instrumental folder | [app.py:286]() |
| `btn_open_vocals_folder` | gr.Button | Open vocals folder | [app.py:289]() |

**Sources:** [app.py:272-304]()

### Batch Processing

The `separate_files` method processes multiple files sequentially and returns only the last file paths for display in the Gradio Audio components:

```python
def separate_files(self, files: List, ...) -> List[str]:
    for file_path in files:
        instrumental, vocals, file_paths = self.separate(...)
    return file_paths  # Returns only last processed file's paths
```

All files are saved to disk when `save_file=True`, but only the most recent pair is displayed in the UI audio players.

**Sources:** [modules/uvr/music_separator.py:148-168]()

---

## Model Storage and Caching

Models are downloaded once and cached locally to avoid repeated downloads. Each model type has a dedicated directory.

### Model Directory Structure

```mermaid
graph TB
    MODELS_ROOT["models/<br/>Root Model Directory"]
    
    MODELS_ROOT --> WHISPER["Whisper/<br/>WHISPER_MODELS_DIR"]
    MODELS_ROOT --> FASTER["faster-whisper/<br/>FASTER_WHISPER_MODELS_DIR"]
    MODELS_ROOT --> INSANE["insanely-fast-whisper/<br/>INSANELY_FAST_WHISPER_MODELS_DIR"]
    MODELS_ROOT --> DIARIZATION["diarization/<br/>DIARIZATION_MODELS_DIR"]
    MODELS_ROOT --> NLLB["nllb/<br/>NLLB_MODELS_DIR"]
    MODELS_ROOT --> UVR_M["uvr/<br/>UVR_MODELS_DIR"]
    
    WHISPER --> W_TINY["tiny.pt"]
    WHISPER --> W_BASE["base.pt"]
    WHISPER --> W_LARGE["large-v2.pt"]
    
    FASTER --> F_TINY["tiny/"]
    FASTER --> F_BASE["base/"]
    FASTER --> F_LARGE["large-v2/"]
    
    DIARIZATION --> D_SEG["segmentation/"]
    DIARIZATION --> D_EMB["embedding/"]
    
    NLLB --> N_3B["nllb-200-3.3B/"]
    NLLB --> N_1B["nllb-200-1.3B/"]
    NLLB --> N_600M["nllb-200-distilled-600M/"]
    
    UVR_M --> U_HQ4["UVR-MDX-NET-Inst_HQ_4.onnx"]
    UVR_M --> U_3["UVR-MDX-NET-Inst_3.onnx"]
```

**Sources:** [app.py:7-9](), [app.py:355-368]()

### Model Directory Configuration

Each model directory can be configured via command-line arguments:

| Argument | Default Path | Purpose |
|----------|-------------|---------|
| `--whisper_model_dir` | `WHISPER_MODELS_DIR` | OpenAI Whisper models |
| `--faster_whisper_model_dir` | `FASTER_WHISPER_MODELS_DIR` | CTranslate2 models |
| `--insanely_fast_whisper_model_dir` | `INSANELY_FAST_WHISPER_MODELS_DIR` | Optimized models |
| `--diarization_model_dir` | `DIARIZATION_MODELS_DIR` | Pyannote models |
| `--nllb_model_dir` | `NLLB_MODELS_DIR` | NLLB translation models |
| `--uvr_model_dir` | `UVR_MODELS_DIR` | UVR separation models |

**Sources:** [app.py:355-367]()

### Automatic Directory Creation

The pipeline ensures model directories exist during initialization:

```python
def __init__(self, model_dir: str = WHISPER_MODELS_DIR, ...):
    self.model_dir = model_dir
    self.output_dir = output_dir
    os.makedirs(self.output_dir, exist_ok=True)
    os.makedirs(self.model_dir, exist_ok=True)
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:33-42]()

### Model Download Behavior

Models are automatically downloaded on first use:
- **Whisper Models**: Downloaded from OpenAI when `model.update_model()` is called
- **Diarization Models**: Require HuggingFace token for first download
- **NLLB Models**: Downloaded from HuggingFace Hub
- **UVR Models**: Downloaded when `MDX` class is instantiated

**Sources:** [modules/uvr/music_separator.py:70-74]()

---

## File Management Operations

The application provides several file management utilities for organizing and accessing outputs.

### Folder Opening

The `open_folder` static method provides a cross-platform way to open output directories:

```mermaid
graph LR
    BTN["📂 Button<br/>btn_openfolder"]
    
    BTN --> CHECK{Directory Exists?}
    
    CHECK -->|Yes| OPEN["os.system('start {path}')<br/>Open in File Explorer"]
    CHECK -->|No| CREATE["os.makedirs()<br/>Create Directory"]
    
    CREATE --> LOG["Logger: Directory Created"]
```

**Implementation**:
```python
@staticmethod
def open_folder(folder_path: str):
    if os.path.exists(folder_path):
        os.system(f"start {folder_path}")
    else:
        os.makedirs(folder_path, exist_ok=True)
        logger.info(f"The directory path {folder_path} has newly created.")
```

**Note**: The current implementation uses `start` command which is Windows-specific. Cross-platform support may require platform detection.

**Sources:** [app.py:324-330]()

### Folder Open Buttons by Tab

Each tab provides dedicated folder open buttons for relevant outputs:

| Tab | Button Action | Target Directory |
|-----|--------------|------------------|
| File | `btn_openfolder` | `outputs/` |
| Youtube | `btn_openfolder` | `outputs/` |
| Mic | `btn_openfolder` | `outputs/` |
| T2T Translation (DeepL) | `btn_openfolder` | `outputs/translations/` |
| T2T Translation (NLLB) | `btn_openfolder` | `outputs/translations/` |
| BGM Separation (Instrumental) | `btn_open_instrumental_folder` | `outputs/UVR/instrumental/` |
| BGM Separation (Vocals) | `btn_open_vocals_folder` | `outputs/UVR/vocals/` |

**Sources:** [app.py:146](), [app.py:174](), [app.py:195](), [app.py:231-234](), [app.py:267-270](), [app.py:295-304]()

### File Reading for Display

After generating subtitle files, the application reads the content for display in the UI:

```python
files_info[file_name] = {
    "subtitle": read_file(file_path), 
    "time_for_task": time_for_task, 
    "path": file_path
}
```

The `read_file` utility function from `files_manager` reads UTF-8 encoded text files:

```python
def read_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        subtitle_content = f.read()
    return subtitle_content
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:302](), [modules/utils/files_manager.py:100-103]()

### Temporary File Cleanup

Gradio automatically manages temporary file cleanup based on the cache configuration:

```python
self.app = gr.Blocks(
    css=CSS, 
    theme=self.args.theme, 
    delete_cache=(3600, 86400)  # Check every 1 hour, delete if older than 1 day
)
```

This configuration:
- Checks for cached files every 3600 seconds (1 hour)
- Deletes files older than 86400 seconds (1 day)

**Sources:** [app.py:28]()

### Media File Discovery

The `get_media_files` function from `files_manager` recursively discovers audio/video files:

```python
def get_media_files(folder_path, include_sub_directory=False):
    media_extensions = ['*' + extension for extension in MEDIA_EXTENSION]
    
    if include_sub_directory:
        for root, _, files in os.walk(folder_path):
            for extension in media_extensions:
                media_files.extend(...)
    else:
        for extension in media_extensions:
            media_files.extend(...)
```

Supported extensions include:
- **Audio**: `.mp3`, `.wav`, `.wma`, `.aac`, `.flac`, `.ogg`, `.m4a`, `.aiff`, `.alac`, `.opus`, `.webm`, `.ac3`, `.amr`, `.au`, `.mid`, `.midi`, `.mka`
- **Video**: `.mp4`, `.mkv`, `.flv`, `.avi`, `.mov`, `.wmv`, `.webm`, `.m4v`, `.mpeg`, `.mpg`, `.3gp`, `.f4v`, `.ogv`, `.vob`, `.mts`, `.m2ts`, `.divx`, `.mxf`, `.rm`, `.rmvb`, `.ts`

**Sources:** [modules/utils/files_manager.py:8-14](), [modules/utils/files_manager.py:63-82]()

---

## Output Format Specifications

### Segment Data Structure

All transcription outputs are based on the `Segment` data class:

```mermaid
classDiagram
    class Segment {
        +Optional[int] id
        +Optional[int] seek
        +Optional[str] text
        +Optional[float] start
        +Optional[float] end
        +Optional[List[int]] tokens
        +Optional[float] temperature
        +Optional[float] avg_logprob
        +Optional[float] compression_ratio
        +Optional[float] no_speech_prob
        +Optional[List[Word]] words
        +from_faster_whisper() Segment
    }
    
    class Word {
        +Optional[float] start
        +Optional[float] end
        +Optional[str] word
        +Optional[float] probability
    }
    
    Segment "1" *-- "0..*" Word : contains
```

The `Segment` class inherits from Pydantic's `BaseModel` and includes:
- **Timing Information**: `start` and `end` timestamps in seconds
- **Transcription**: `text` field containing the transcribed content
- **Metadata**: Log probabilities, temperature, compression ratio
- **Word-Level Data**: Optional list of `Word` objects when word timestamps are enabled

**Sources:** [modules/whisper/data_classes.py:21-62](), [modules/whisper/data_classes.py:64-68]()

### Format Conversion Flow

```mermaid
graph TD
    SEGMENTS["List[Segment]<br/>Pipeline Output"]
    
    SEGMENTS --> GEN["generate_file()<br/>subtitle_manager"]
    
    GEN --> FORMAT_CHECK{output_format}
    
    FORMAT_CHECK -->|"SRT"| SRT_CONV["SRT Converter<br/>Sequential numbering<br/>HH:MM:SS,mmm format"]
    FORMAT_CHECK -->|"WebVTT"| VTT_CONV["WebVTT Converter<br/>WEBVTT header<br/>HH:MM:SS.mmm format"]
    FORMAT_CHECK -->|"txt"| TXT_CONV["Text Converter<br/>Plain text only<br/>Timestamps optional"]
    FORMAT_CHECK -->|"LRC"| LRC_CONV["LRC Converter<br/>Lyrics format<br/>[mm:ss.xx] notation"]
    
    SRT_CONV --> FILE_WRITE["Write to Disk<br/>{name}.srt"]
    VTT_CONV --> FILE_WRITE_VTT["Write to Disk<br/>{name}.vtt"]
    TXT_CONV --> FILE_WRITE_TXT["Write to Disk<br/>{name}.txt"]
    LRC_CONV --> FILE_WRITE_LRC["Write to Disk<br/>{name}.lrc"]
    
    FILE_WRITE --> RETURN["Return file_path"]
    FILE_WRITE_VTT --> RETURN
    FILE_WRITE_TXT --> RETURN
    FILE_WRITE_LRC --> RETURN
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:285-301]()

### Writer Options

The `writer_options` dictionary controls format-specific features:

```python
writer_options = {
    "highlight_words": True if params.whisper.word_timestamps else False
}
```

The `highlight_words` option enables:
- **SRT/WebVTT**: Word-level timing in `<word>` tags
- **LRC**: Enhanced syllable-level timing
- **TXT**: No effect (plain text format)

This option is only effective when `word_timestamps=True` in the Whisper parameters.

**Sources:** [modules/whisper/base_transcription_pipeline.py:260-262](), [modules/whisper/base_transcription_pipeline.py:352-354](), [modules/whisper/base_transcription_pipeline.py:414-415]()

---

## Parameter Caching

The application caches user-selected parameters to persist settings across sessions.

### Cache Storage

Parameters are saved to `default_parameters.yaml` using the `cache_parameters` method:

```mermaid
graph LR
    PARAMS["TranscriptionPipelineParams<br/>Current Settings"]
    
    PARAMS --> CACHE_METHOD["cache_parameters()<br/>Static Method"]
    
    CACHE_METHOD --> LOAD["load_yaml()<br/>Read Existing Config"]
    LOAD --> MERGE["Merge Parameters<br/>Update Changed Values"]
    MERGE --> VALIDATE["Validate & Transform<br/>Special Value Handling"]
    
    VALIDATE --> SAVE["save_yaml()<br/>Write to Disk"]
    SAVE --> YAML_FILE["default_parameters.yaml"]
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:579-607]()

### Cached Parameter Categories

| Category | Parameters Cached | Purpose |
|----------|------------------|---------|
| Whisper | Model size, language, beam size, etc. | Core transcription settings |
| VAD | Threshold, min speech duration, etc. | Voice activity detection |
| Diarization | Device, HF token, offload settings | Speaker identification |
| BGM Separation | Model size, segment size, device | Background music removal |
| File Format | `file_format`, `add_timestamp` | Output format preferences |
| Translation | Source/target languages, API keys | Translation settings |

**Sources:** [modules/whisper/base_transcription_pipeline.py:580-607]()

### Special Value Handling

The caching system handles Gradio-specific values and special cases:

```python
# Convert automatic detection
if cached_yaml["whisper"].get("lang", None) is None:
    cached_yaml["whisper"]["lang"] = AUTOMATIC_DETECTION.unwrap()
else:
    language_dict = whisper.tokenizer.LANGUAGES
    cached_yaml["whisper"]["lang"] = language_dict[cached_yaml["whisper"]["lang"]]

# Handle infinite max_speech_duration
if cached_yaml["vad"].get("max_speech_duration_s", float('inf')) == float('inf'):
    cached_yaml["vad"]["max_speech_duration_s"] = GRADIO_NONE_NUMBER_MAX

# Convert suppress_tokens list to string
supress_token = cached_yaml["whisper"].get("suppress_tokens", None)
if supress_token and isinstance(supress_token, list):
    cached_yaml["whisper"]["suppress_tokens"] = str(supress_token)
```

**Sources:** [modules/whisper/base_transcription_pipeline.py:593-604]()

### Cache Trigger Points

Parameters are cached after every successful transcription:

```python
def run(self, ...):
    # ... processing ...
    
    self.cache_parameters(
        params=params,
        file_format=file_format,
        add_timestamp=add_timestamp
    )
```

This ensures user preferences are preserved even if the application crashes during subsequent operations.

**Sources:** [modules/whisper/base_transcription_pipeline.py:202-206]()

---

