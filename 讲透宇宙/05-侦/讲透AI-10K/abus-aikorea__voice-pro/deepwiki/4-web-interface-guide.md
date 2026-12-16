<!-- source: DeepWiki mcp.deepwiki.com · repo abus-aikorea/voice-pro · page 4 Web Interface Guide · fetched 2026-11-19 -->

# Web Interface Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.eng.md](docs/README.eng.md)
- [docs/README.kor.md](docs/README.kor.md)

</details>



## Purpose and Scope

This document provides an overview of Voice-Pro's web-based user interface, built on Gradio 5.14.0. It describes how to access the interface, the overall UI architecture, and introduces the four primary functional tabs. For detailed operational instructions for each tab, see:
- [Dubbing Studio Tab](#4.1) - comprehensive multimedia processing
- [Whisper Caption Tab](#4.2) - subtitle generation and captioning
- [Translation Tab](#4.3) - language translation services
- [Speech Generation Tab](#4.4) - text-to-speech and voice cloning

For system installation and launch procedures, see [Installation and Setup](#2).

## Accessing the Web Interface

Voice-Pro launches a Gradio web server on port 7870 after executing `start.bat` (Windows) or `start.sh` (Linux/Mac). The server binds to localhost and automatically opens the default browser.

**Server Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Host | `127.0.0.1` | Localhost only binding |
| Port | `7870` | Fixed port assignment |
| Protocol | HTTP | No TLS/HTTPS configured |
| Auto-launch | `True` | Browser opens automatically |
| Share | `False` | No public URL generation |
| Multi-user | `False` | Single-user session model |

**Access URL:**
```
http://127.0.0.1:7870
```

**Session Management:**
- The Gradio server creates a single session per browser connection
- State is maintained in memory during the browser session lifetime
- Closing the command window terminates the server and all active sessions
- Page refresh resets component state but preserves loaded models in memory
- WebSocket connections maintain real-time updates for progress indicators

**Startup Sequence:**
1. `start.bat` executes Python virtual environment activation
2. Python runtime initializes and imports dependencies (PyTorch, Gradio, etc.)
3. AI models load into GPU/CPU memory (CosyVoice 9GB on first run)
4. Gradio server binds to 127.0.0.1:7870
5. `webbrowser.open()` triggers default browser launch
6. Browser establishes WebSocket connection for UI updates

**Browser Compatibility:**
- Tested: Chrome, Edge, Firefox on Windows 10/11
- Required: JavaScript enabled, WebSocket support
- Not verified: Safari on Mac, mobile browsers

Sources: [README.md:450-452](), [README.md:427-446]()

## Interface Architecture

Voice-Pro implements a Gradio 5.14.0 Blocks-based web application served on port 7870. The application uses `gr.Blocks()` as the root container with `gr.Tab()` components for each functional section. The interface follows a shared-state architecture where all tabs access common model instances and processing pipelines initialized at application startup.

**Gradio Component Hierarchy:**

```mermaid
graph TB
    Blocks["gr.Blocks()<br/>Root Container<br/>Port 7870"]
    
    Tab1["gr.Tab('Dubbing Studio')<br/>YouTube download<br/>Audio separation<br/>STT + Translation + TTS"]
    Tab2["gr.Tab('Whisper Caption')<br/>Video upload<br/>STT with timestamps<br/>Subtitle export"]
    Tab3["gr.Tab('Translate')<br/>Live audio input<br/>Subtitle file upload<br/>Translation service"]
    Tab4["gr.Tab('Speech Generation')<br/>Text input<br/>Voice selection<br/>TTS synthesis"]
    
    Components1["gr.Video(), gr.Textbox()<br/>gr.Dropdown(), gr.Slider()<br/>gr.Button(), gr.Audio()"]
    Components2["gr.Video(), gr.File()<br/>gr.CheckboxGroup()<br/>gr.Radio(), gr.Button()"]
    Components3["gr.Audio(), gr.File()<br/>gr.Dropdown()<br/>gr.Textbox(), gr.Button()"]
    Components4["gr.Textbox(), gr.Audio()<br/>gr.Dropdown(), gr.Slider()<br/>gr.Button()"]
    
    Blocks --> Tab1
    Blocks --> Tab2
    Blocks --> Tab3
    Blocks --> Tab4
    
    Tab1 --> Components1
    Tab2 --> Components2
    Tab3 --> Components3
    Tab4 --> Components4
```

**Gradio Blocks Component Structure**

This diagram maps the Gradio framework's component hierarchy used in Voice-Pro. Each `gr.Tab()` contains specific `gr.Component()` instances for input/output handling. The `gr.Blocks()` container manages state sharing and event routing between components.

**Backend Integration Pattern:**

```mermaid
graph LR
    GradioUI["Gradio UI Layer<br/>gr.Blocks() + gr.Tab()"]
    
    EventHandlers["Event Handlers<br/>button.click(fn)<br/>upload.change(fn)"]
    
    ProcessingFns["Processing Functions<br/>whisper_transcribe()<br/>translate_text()<br/>tts_synthesize()<br/>download_youtube()"]
    
    ModelManagers["Model Managers<br/>WhisperModel instances<br/>TTS engine instances<br/>Translation services"]
    
    FileSystem["File System I/O<br/>Temp directory<br/>Output directory<br/>Model cache"]
    
    GradioUI --> EventHandlers
    EventHandlers --> ProcessingFns
    ProcessingFns --> ModelManagers
    ProcessingFns --> FileSystem
```

**Gradio Event Binding and Processing Flow**

The architecture uses Gradio's functional binding pattern where UI component events (`.click()`, `.change()`) trigger Python functions that orchestrate model inference and file operations. Processing functions receive inputs from Gradio components and return outputs that automatically update connected UI elements.

Sources: [README.md:54-94](), [README.md:244-280]()

## Tab Functionality Matrix

The following table summarizes the capabilities and backend engine dependencies of each tab:

| Tab | Primary Function | STT Engine | Translation | TTS Engine | Audio Processing | Media Input Types |
|-----|-----------------|------------|-------------|------------|------------------|-------------------|
| **Dubbing Studio** | End-to-end dubbing pipeline | ✓ (4 variants) | ✓ (100+ langs) | ✓ (6 engines) | ✓ (download, separate) | YouTube URLs, local media |
| **Whisper Caption** | Subtitle generation | ✓ (4 variants) | ✗ | ✗ | ✓ (download only) | YouTube URLs, local media |
| **Translation** | Text/subtitle translation | ✓ (real-time) | ✓ (100+ langs) | ✗ | ✗ | Live audio, subtitle files |
| **Speech Generation** | Voice synthesis | ✗ | ✗ | ✓ (6 engines) | ✗ | Text input, reference audio |

**Engine Variants:**
- **STT (4 variants):** Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX
- **TTS (6 engines):** Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro, Azure TTS (subscription)

Sources: [README.md:225-276]()

## Tab Functional Specifications

Voice-Pro implements four specialized tabs, each encapsulating distinct processing workflows. The following sections provide technical specifications for each tab's functionality and implementation.

### Dubbing Studio Tab

**Purpose:** End-to-end multimedia dubbing pipeline from source media to localized output.

**Processing Pipeline Stages:**

```mermaid
graph LR
    Input["Input Source<br/>YouTube URL or<br/>local media file"]
    
    Download["yt-dlp download<br/>Video + audio extraction<br/>FFmpeg processing"]
    
    Denoise["Audio preprocessing<br/>Level 0: None<br/>Level 1: Basic<br/>Level 2: Demucs separation"]
    
    STT["Speech-to-Text<br/>Whisper/Faster-Whisper/<br/>Whisper-Timestamped/WhisperX"]
    
    Translate["Translation<br/>Deep-Translator (100+ langs)<br/>Azure Translator (subscription)"]
    
    TTS["Text-to-Speech<br/>Edge-TTS/F5-TTS/E2-TTS/<br/>CosyVoice/kokoro"]
    
    Merge["Audio/video merge<br/>FFmpeg muxing<br/>Subtitle embedding"]
    
    Output["Output formats<br/>WAV/FLAC/MP3 audio<br/>MP4 video with subs"]
    
    Input --> Download
    Download --> Denoise
    Denoise --> STT
    STT --> Translate
    Translate --> TTS
    TTS --> Merge
    Merge --> Output
```

**Dubbing Studio Processing Flow**

**Component Configuration:**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Media source | `gr.Textbox()` / `gr.Video()` | YouTube URL or file upload | URL string or local file path |
| Whisper model | `gr.Dropdown()` | STT model selection | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX |
| Model size | `gr.Dropdown()` | Accuracy vs. speed tradeoff | tiny, base, small, medium, large |
| Compute type | `gr.Radio()` | Precision vs. memory tradeoff | float16, float32, int8 |
| Denoise level | `gr.Slider()` | Background removal strength | 0 (none), 1 (basic), 2 (Demucs) |
| Source language | `gr.Dropdown()` | Input audio language | 100+ languages |
| Target language | `gr.Dropdown()` | Output translation language | 100+ languages |
| TTS engine | `gr.Dropdown()` | Voice synthesis engine | Edge-TTS, F5-TTS, E2-TTS, CosyVoice, kokoro |
| Voice selection | `gr.Dropdown()` | TTS voice/speaker | Engine-specific voice list |
| TTS speed | `gr.Slider()` | Speech rate adjustment | 0.5x - 2.0x |
| TTS volume | `gr.Slider()` | Audio amplitude | 0.0 - 2.0 |
| TTS pitch | `gr.Slider()` | Frequency shift | -12 to +12 semitones |
| Output format | `gr.Radio()` | Final file format | WAV, FLAC, MP3 |

**VRAM Requirements by Configuration:**

| Configuration | VRAM Required | Notes |
|---------------|---------------|-------|
| Denoise Level 0 + tiny/base | 2-4 GB | Minimum viable |
| Denoise Level 1 + small | 4-6 GB | Recommended baseline |
| Denoise Level 2 + medium | 8-10 GB | High quality |
| Denoise Level 2 + large | 10+ GB | Maximum quality |

Sources: [README.md:225-256](), [README.md:247-252]()

### Whisper Caption Tab

**Purpose:** Subtitle generation with video-integrated preview and word-level timing.

**Component Configuration:**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Video source | `gr.Video()` | Video file upload or URL | MP4, AVI, MKV, MOV (FFmpeg-supported) |
| Whisper variant | `gr.Dropdown()` | STT implementation | Whisper, Faster-Whisper, Whisper-Timestamped, WhisperX |
| Model size | `gr.Dropdown()` | Model capacity | tiny, base, small, medium, large |
| Language | `gr.Dropdown()` | Audio language | 90+ languages |
| Word-level timing | `gr.Checkbox()` | Enable word timestamps | On/Off (Whisper-Timestamped/WhisperX only) |
| Subtitle format | `gr.Dropdown()` | Output format | SRT, ASS, SSA, VTT |

**Word-Level Highlighting Feature:**

When enabled (requires Whisper-Timestamped or WhisperX), the tab generates subtitles with per-word timing information. This enables:
- Karaoke-style word highlighting in video players
- Precise synchronization for subtitle editing
- Enhanced accessibility for hearing-impaired viewers

**Output Files:**
- Subtitle file in selected format (`.srt`, `.ass`, `.ssa`, `.vtt`)
- Optional video file with embedded subtitles
- Word timing JSON (when word-level timing enabled)

Sources: [README.md:259-262]()

### Translation Tab

**Purpose:** Real-time speech translation and subtitle file localization.

**Operating Modes:**

1. **Live Audio Translation:** Real-time capture from system audio or microphone
2. **Subtitle File Translation:** Batch translation of existing subtitle files

**Component Configuration (Live Mode):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Audio source | `gr.Radio()` | Input device selection | System audio, microphone |
| Source language | `gr.Dropdown()` | Detection or manual | Auto-detect or 100+ languages |
| Target language | `gr.Dropdown()` | Translation target | 100+ languages |
| Translation service | `gr.Radio()` | Engine selection | Google Translate, Azure (subscription) |
| Whisper model | `gr.Dropdown()` | STT backend | Faster-Whisper recommended for real-time |

**Component Configuration (File Mode):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Subtitle file | `gr.File()` | File upload | SRT, ASS, SSA formats |
| Source language | `gr.Dropdown()` | Source text language | 100+ languages |
| Target language | `gr.Dropdown()` | Target text language | 100+ languages |
| Translation service | `gr.Radio()` | Engine selection | Google Translate, Azure (subscription) |
| Preserve formatting | `gr.Checkbox()` | Keep style/timing | On/Off |

**Real-Time Processing Latency:**

| Component | Latency Contribution |
|-----------|---------------------|
| Audio buffering | 1-2 seconds |
| Whisper inference | 2-5 seconds (model-dependent) |
| Translation API | 0.5-1 second |
| UI update | <0.1 second |
| **Total latency** | **3.6-8.1 seconds** |

Sources: [README.md:264-267]()

### Speech Generation Tab

**Purpose:** Text-to-speech synthesis with standard and voice-cloning engines.

**TTS Engine Selection Matrix:**

| Engine | Languages | Voices | Cloning | Quality | Speed |
|--------|-----------|--------|---------|---------|-------|
| Edge-TTS | 100+ | 400+ | No | Good | Fast |
| F5-TTS | 8+ (fine-tuned) | User-provided | Yes (zero-shot) | Excellent | Medium |
| E2-TTS | Universal | User-provided | Yes (zero-shot) | Excellent | Medium |
| CosyVoice | Universal | User-provided | Yes (zero-shot) | Excellent | Slow |
| kokoro | English | 1 | No | Excellent (HF #2) | Fast |
| Azure TTS | 100+ | 400+ | No | Excellent | Fast |

**Component Configuration (Standard TTS):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Input text | `gr.Textbox()` | Text to synthesize | Multi-line text input |
| TTS engine | `gr.Dropdown()` | Synthesis engine | Edge-TTS, kokoro, Azure TTS |
| Voice | `gr.Dropdown()` | Speaker selection | Engine-specific voice list |
| Language | `gr.Dropdown()` | Output language | Engine-dependent |
| Speed | `gr.Slider()` | Speech rate | 0.5x - 2.0x |
| Pitch | `gr.Slider()` | Frequency shift | -12 to +12 semitones |

**Component Configuration (Voice Cloning):**

| Component | Type | Purpose | Options |
|-----------|------|---------|---------|
| Input text | `gr.Textbox()` | Text to synthesize | Multi-line text input |
| TTS engine | `gr.Dropdown()` | Cloning engine | F5-TTS, E2-TTS, CosyVoice |
| Reference audio | `gr.Audio()` | Voice sample upload | WAV, FLAC, MP3 (5-30 seconds) |
| Reference text | `gr.Textbox()` | Transcription of reference | Exact text spoken in reference |
| Celebrity voice | `gr.Dropdown()` | Pre-configured sample | English (39+), Chinese (6), Korean (6), Japanese (1) |
| Language model | `gr.Dropdown()` | Fine-tuned variant | English, Finnish, French, Hindi, Italian, Japanese, Russian, Spanish |

**Celebrity Voice Library Integration:**

Voice-Pro includes pre-configured reference audio samples in `celebrities30s/` directory:

- **English:** 39+ voices (Joe Rogan, Elon Musk, Tucker Carlson, etc.)
- **Chinese:** 6 voices (迪丽热巴, 杨幂, etc.)
- **Korean:** 6 voices (BTS Jin, IU, 유재석, etc.)
- **Japanese:** 1 voice (綾瀬はるか)

These samples are pre-loaded in the dropdown menu with corresponding reference text transcriptions, enabling one-click voice cloning without manual audio upload.

**F5-TTS Fine-Tuned Models:**

Voice-Pro supports language-specific F5-TTS fine-tuned models from HuggingFace:

| Language | Model Repository | Model Size |
|----------|-----------------|------------|
| English | SWivid/F5-TTS | 1.2 GB |
| Finnish | AsmoKoskinen/F5-TTS_Finnish_Model | 1.2 GB |
| French | RASPIAUDIO/F5-French-MixedSpeakers-reduced | 800 MB |
| Hindi | SPRINGLab/F5-Hindi-24KHz | 1.2 GB |
| Italian | alien79/F5-TTS-italian | 1.2 GB |
| Japanese | Jmica/F5TTS/JA_21999120 | 1.2 GB |
| Russian | hotstone228/F5-TTS-Russian | 1.2 GB |
| Spanish | jpgallegoar/F5-Spanish | 1.2 GB |

Models are downloaded on first use and cached in `model/` directory.

Sources: [README.md:273-279](), [README.md:88-89](), [README.md:109-131](), [README.md:290-412]()

## User Interface Flow

```mermaid
flowchart TD
    Start["User launches start.bat"]
    Browser["Browser opens to<br/>http://127.0.0.1:7870"]
    SelectTab{"User selects tab"}
    
    DS["Dubbing Studio<br/>Configure media source,<br/>processing options,<br/>output settings"]
    WC["Whisper Caption<br/>Configure media source,<br/>subtitle options,<br/>display settings"]
    TR["Translation<br/>Configure source type,<br/>language pair,<br/>translation service"]
    SG["Speech Generation<br/>Configure TTS engine,<br/>voice selection,<br/>reference audio"]
    
    Process["Processing Engine<br/>executes selected<br/>AI operations"]
    
    Output["Output Generation<br/>Video, Audio, Subtitles"]
    
    Start --> Browser
    Browser --> SelectTab
    
    SelectTab -->|Tab 1| DS
    SelectTab -->|Tab 2| WC
    SelectTab -->|Tab 3| TR
    SelectTab -->|Tab 4| SG
    
    DS --> Process
    WC --> Process
    TR --> Process
    SG --> Process
    
    Process --> Output
```

**Diagram: User Interaction Flow**

This flowchart illustrates the typical user interaction pattern from application launch through tab selection to output generation. Each tab presents a specialized interface with configuration options tailored to its specific processing requirements.

Sources: [README.md:420-446]()

## Common UI Patterns

All tabs implement consistent Gradio component patterns for user interaction:

### Input Components

**File Upload Pattern:**

```mermaid
graph LR
    User["User action"]
    UploadBtn["gr.File() or gr.Audio()<br/>or gr.Video()"]
    Validate["Validation function<br/>Check format/size"]
    TempStorage["Write to temp/<br/>Generate temp filename"]
    ProcessFn["Processing function<br/>receives file path"]
    
    User --> UploadBtn
    UploadBtn --> Validate
    Validate --> TempStorage
    TempStorage --> ProcessFn
```

**File Upload Processing Flow**

Files uploaded via `gr.File()`, `gr.Audio()`, or `gr.Video()` are automatically saved to a temporary location. The processing function receives the file path as a string parameter.

**Parameter Control Pattern:**

| Component | Data Type | Usage Pattern |
|-----------|-----------|---------------|
| `gr.Dropdown()` | String | Model selection, language codes, voice IDs |
| `gr.Slider()` | Float | Continuous parameters (0.0-1.0, 0.5-2.0, etc.) |
| `gr.Radio()` | String | Mutually exclusive options (compute type, format) |
| `gr.Checkbox()` | Boolean | Feature toggles (word-level timing, formatting) |
| `gr.Textbox()` | String | Free-form input (URLs, text, transcriptions) |

### Processing Controls

**Button Event Binding:**

All tabs use a consistent button.click() pattern:

```python
process_button.click(
    fn=processing_function,
    inputs=[input1, input2, ...],
    outputs=[output1, output2, ...],
    show_progress=True
)
```

**Progress Indication:**

Long-running operations use Gradio's progress tracking:

```python
def processing_function(input_data, progress=gr.Progress()):
    progress(0.0, desc="Starting...")
    # Stage 1
    progress(0.2, desc="Downloading video...")
    # Stage 2
    progress(0.5, desc="Processing audio...")
    # Stage 3
    progress(0.8, desc="Generating output...")
    progress(1.0, desc="Complete")
    return output_data
```

Progress updates appear as a progress bar in the browser with descriptive text.

### Output Components

**Output Display Pattern:**

| Component | Output Type | Usage |
|-----------|-------------|-------|
| `gr.Video()` | Video file path | Preview generated video |
| `gr.Audio()` | Audio file path | Preview synthesized audio |
| `gr.File()` | File path | Download subtitle/text files |
| `gr.Textbox()` | String | Display logs, transcriptions, translations |
| `gr.HTML()` | HTML string | Formatted results, timing tables |

**Download Behavior:**

Gradio automatically provides download buttons for file-type outputs (`gr.Video()`, `gr.Audio()`, `gr.File()`). Files remain in the output directory after download, requiring manual cleanup.

### Error Handling

**Error Display Pattern:**

Processing functions return error messages via designated output components:

```python
try:
    result = process_media(input_file)
    return result, "Success"
except Exception as e:
    return None, f"Error: {str(e)}"
```

Error messages appear in a `gr.Textbox()` or `gr.HTML()` component designated for status messages.

**Common Error Messages:**

| Error Type | Message Pattern | Resolution |
|------------|----------------|------------|
| CUDA OOM | "CUDA out of memory" | Reduce denoise level, use int8 compute type, select smaller model |
| File not found | "File does not exist" | Check file path, ensure upload completed |
| Model not loaded | "Model failed to load" | Check VRAM availability, verify model files in `model/` directory |
| Network error | "Download failed" | Check internet connection, verify YouTube URL validity |
| Format error | "Unsupported format" | Convert media to supported format (FFmpeg-compatible) |

Sources: [README.md:244-280]()

## Version-Specific Features

Certain interface elements and capabilities vary based on the installed version tier:

| Feature | Trial Version | Contributor Version | Subscription Version |
|---------|--------------|---------------------|---------------------|
| Media Length Limit | 60 seconds | Unlimited | Unlimited |
| Translation Service UI | Google Translate only | Google Translate only | Azure Translator option |
| TTS Service UI | Edge-TTS only | Edge-TTS only | Azure TTS option |
| Processing Duration | ≤60 seconds | Unlimited | Unlimited |

**Version Detection:**
The interface automatically adapts based on the activated license key, showing or hiding premium service options accordingly. Version verification occurs at application startup via the compiled extension module `abus_app_voice.pyd`.

Sources: [README.md:472-497]()

## Technical Implementation

### Gradio Framework Integration

Voice-Pro uses Gradio 5.14.0's `Blocks` API for UI construction. The application creates a single `gr.Blocks()` instance containing four `gr.Tab()` components, each with specialized Gradio input/output components.

**Core Gradio Components Used:**

| Component Type | Usage | Tabs |
|----------------|-------|------|
| `gr.Video()` | Video upload/preview | Dubbing Studio, Whisper Caption |
| `gr.Audio()` | Audio upload/playback | All tabs |
| `gr.Textbox()` | URL input, text entry | All tabs |
| `gr.Dropdown()` | Model/voice selection | All tabs |
| `gr.Slider()` | Numeric parameters | Dubbing Studio, Speech Generation |
| `gr.File()` | Subtitle file upload | Whisper Caption, Translation |
| `gr.Button()` | Action triggers | All tabs |
| `gr.Checkbox()` / `gr.Radio()` | Boolean/enum options | Multiple tabs |

**Event Binding Pattern:**

Gradio components use functional event binding to connect UI interactions to processing logic:

```python
# Example pattern used in Voice-Pro
button.click(
    fn=processing_function,
    inputs=[input_component1, input_component2],
    outputs=[output_component1, output_component2]
)
```

When a user clicks a button, Gradio:
1. Collects values from `inputs` components
2. Invokes `fn` with collected values as arguments
3. Receives return values from `fn`
4. Updates `outputs` components with return values
5. Pushes updates to browser via WebSocket

### Processing Model Architecture

Voice-Pro uses a synchronous processing model where UI interactions block until completion:

```mermaid
graph TD
    UserAction["User clicks button<br/>Gradio event triggers"]
    
    CollectInputs["Gradio collects input values<br/>from UI components"]
    
    InvokeFn["Call processing function<br/>fn(*inputs)"]
    
    ModelInference["Model inference<br/>Whisper/TTS/Translation<br/>Blocks UI thread"]
    
    FileIO["File I/O operations<br/>Read/write temp files<br/>Download YouTube media"]
    
    ReturnOutputs["Return output values<br/>to Gradio"]
    
    UpdateUI["Gradio updates output<br/>components in browser"]
    
    UserAction --> CollectInputs
    CollectInputs --> InvokeFn
    InvokeFn --> ModelInference
    InvokeFn --> FileIO
    ModelInference --> ReturnOutputs
    FileIO --> ReturnOutputs
    ReturnOutputs --> UpdateUI
```

**Synchronous Processing Flow**

The application does not use background workers or async processing. All model inference executes on the main thread, blocking the UI until completion. This design simplifies state management but limits responsiveness for long-running operations.

### File System Operations

Voice-Pro uses temporary and output directories for intermediate and final file storage:

**Directory Structure:**

| Directory | Purpose | Cleanup |
|-----------|---------|---------|
| `temp/` | Intermediate processing files | Manual/periodic |
| `output/` | Final generated media | User-managed |
| `model/` | Downloaded AI model weights | Persistent |
| `celebrities30s/` | Reference voice samples | Persistent |
| `installer_files/` | Python environment/dependencies | Delete for reinstall |

**File Naming Convention:**

Generated files use timestamp-based naming to prevent collisions:
- Pattern: `{operation}_{timestamp}_{index}.{ext}`
- Example: `dubbed_20250201_143022_001.mp4`

### State Management

Gradio maintains two levels of state:

1. **Component State:** Values of input/output components, persisted during browser session
2. **Model State:** Loaded AI models in GPU/CPU memory, persisted across multiple processing runs until server restart

**State Lifecycle:**

- **Browser session start:** Components initialize with default values, models load on first use
- **Processing run:** Component values passed to processing function, model state reused if already loaded
- **Page refresh:** Component values reset to defaults, model state remains in memory
- **Server restart:** All state cleared, models reload on next use

### WebSocket Communication

Gradio 5.14.0 uses WebSocket for bi-directional communication:

- **Client → Server:** User interactions, file uploads
- **Server → Client:** Progress updates, output updates, log messages

The WebSocket connection enables real-time progress indicators during long-running operations (e.g., YouTube downloads, model inference). Progress updates use Gradio's `gr.Progress()` API to push percentage completion to the browser.

Sources: [README.md:133](), [README.md:146]()

## Performance Considerations

Interface responsiveness is affected by:

1. **GPU Memory Availability:** CUDA out-of-memory errors surface in the UI log output
2. **Model Loading Time:** First inference per session includes model loading delay
3. **Network Speed:** YouTube downloads and model downloads impact processing duration
4. **Input Media Length:** Processing time scales linearly with media duration

**Optimization Recommendations:**
- Close unused browser tabs to free system memory
- Select smaller Whisper models (base, small) for faster processing
- Use int8 compute types to reduce GPU memory requirements
- Enable lower denoise levels (0-1) to minimize preprocessing overhead

Sources: [README.md:454-463]()

---

