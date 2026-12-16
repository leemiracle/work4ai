<!-- source: DeepWiki mcp.deepwiki.com · repo devnen/Chatterbox-TTS-Server · page 5 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server.py
- ui/index.html
- ui/script.js

</details>



This document covers the user interface systems in the Chatterbox TTS Server, including both the web-based graphical interface and the REST API interface. It details the client-server interaction patterns, UI state management, and the various interface components that allow users to generate speech, manage voice assets, and configure the system.

For information about the core TTS generation logic, see [TTS Engine](#4.2). For details about voice asset management, see [Voice Management](#6).

## Web Interface Architecture

The Chatterbox TTS Server provides a comprehensive web-based interface built with HTML, CSS (Tailwind), and JavaScript. The interface is served by the FastAPI server and communicates with the backend through REST API calls.

```mermaid
graph TB
    subgraph "Client Browser"
        HTML["index.html<br/>Main Template"]
        JS["script.js<br/>Client Logic"]
        CSS["Tailwind CSS<br/>Styling"]
    end
    
    subgraph "FastAPI Server"
        MainRoute["GET /<br/>get_web_ui()"]
        InitialData["GET /api/ui/initial-data<br/>get_ui_initial_data()"]
        TTSEndpoint["POST /tts<br/>custom_tts_endpoint()"]
        ConfigAPI["POST /save_settings<br/>save_settings_endpoint()"]
    end
    
    subgraph "Static Assets"
        UIDir["ui/<br/>Static Files"]
        Templates["Jinja2Templates"]
    end
    
    HTML --> MainRoute
    JS --> InitialData
    JS --> TTSEndpoint
    JS --> ConfigAPI
    MainRoute --> Templates
    Templates --> UIDir
    
    InitialData --> |"config, presets,<br/>voices, files"| JS
    TTSEndpoint --> |"StreamingResponse<br/>audio data"| JS
```

**Web Interface Data Flow**

Sources: [server.py:225-237](), [server.py:241-288](), [ui/index.html:1-628](), [ui/script.js:1-884]()

The web interface follows a single-page application pattern where the main HTML template is served once, and all subsequent interactions happen through API calls managed by the client-side JavaScript.

## Core UI Components

The web interface consists of several major functional areas implemented across the HTML template and JavaScript modules:

### Form Controls and Input Management

```mermaid
graph LR
    subgraph "Text Input"
        TextArea["#text<br/>textarea"]
        CharCount["#char-count<br/>Character Counter"]
        ChunkToggle["#split-text-toggle<br/>Text Chunking"]
    end
    
    subgraph "Voice Selection"
        VoiceMode["input[name='voice_mode']<br/>Radio Buttons"]
        PredefinedSelect["#predefined-voice-select<br/>Voice Dropdown"]
        CloneSelect["#clone-reference-select<br/>Reference File Dropdown"]
    end
    
    subgraph "Generation Parameters"
        TempSlider["#temperature<br/>Slider Control"]
        ExagSlider["#exaggeration<br/>Slider Control"]
        CFGSlider["#cfg-weight<br/>Slider Control"]
        SpeedSlider["#speed-factor<br/>Slider Control"]
        SeedInput["#seed<br/>Number Input"]
    end
    
    TextArea --> |"debouncedSaveState()"| SaveState["State Persistence"]
    VoiceMode --> |"toggleVoiceOptionsDisplay()"| UI["UI Updates"]
    TempSlider --> |"slider event handlers"| ValueDisplay["Real-time Updates"]
```

**UI Component Organization**

Sources: [ui/index.html:200-415](), [ui/script.js:284-307](), [ui/script.js:408-425]()

### Audio Player Integration

The interface includes an integrated audio player using WaveSurfer.js for waveform visualization and playback controls:

```mermaid
graph TB
    subgraph "Audio Player System"
        WaveSurfer["wavesurfer<br/>WaveSurfer.create()"]
        PlayerContainer["#audio-player-container<br/>Dynamic Container"]
        WaveformDiv["#waveform<br/>Visualization"]
        PlayButton["#play-btn<br/>Play/Pause Control"]
        DownloadLink["#download-link<br/>File Download"]
    end
    
    subgraph "Audio Generation Flow"
        TTSResponse["TTS Generation Response"]
        AudioBlob["Response Blob"]
        BlobURL["URL.createObjectURL()"]
    end
    
    TTSResponse --> AudioBlob
    AudioBlob --> BlobURL
    BlobURL --> |"initializeWaveSurfer()"| WaveSurfer
    WaveSurfer --> WaveformDiv
    WaveSurfer --> |"event handlers"| PlayButton
    BlobURL --> DownloadLink
```

**Audio Player Architecture**

Sources: [ui/script.js:427-527](), [ui/script.js:496-526](), [ui/index.html:39-40]()

## API Interface Structure

The server exposes a comprehensive REST API that handles TTS generation, file management, and configuration updates:

### Primary API Endpoints

| Endpoint | Method | Handler Function | Purpose |
|----------|--------|------------------|---------|
| `/` | GET | `get_web_ui()` | Serves main web interface |
| `/api/ui/initial-data` | GET | `get_ui_initial_data()` | Provides initial UI configuration |
| `/tts` | POST | `custom_tts_endpoint()` | Primary TTS generation |
| `/v1/audio/speech` | POST | `openai_speech_endpoint()` | OpenAI-compatible TTS API |
| `/upload_reference` | POST | `upload_reference_audio_endpoint()` | Reference audio upload |
| `/upload_predefined_voice` | POST | `upload_predefined_voice_endpoint()` | Predefined voice upload |
| `/save_settings` | POST | `save_settings_endpoint()` | Configuration updates |
| `/reset_settings` | POST | `reset_settings_endpoint()` | Reset to defaults |

Sources: [server.py:224-237](), [server.py:241-288](), [server.py:576-871](), [server.py:874-949]()

### TTS Generation Request Flow

```mermaid
sequenceDiagram
    participant JS as "script.js"
    participant Form as "getTTSFormData()"
    participant API as "POST /tts"
    participant Engine as "engine.synthesize()"
    participant Response as "StreamingResponse"
    
    JS->>Form: "Collect form parameters"
    Form->>API: "JSON request body"
    
    alt Voice Mode: Predefined
        API->>API: "Load from predefined_voices_path"
    else Voice Mode: Clone
        API->>API: "Load from reference_audio_path"
    end
    
    API->>Engine: "synthesize(text, audio_prompt_path, params)"
    Engine->>API: "audio_tensor, sample_rate"
    API->>API: "utils.encode_audio()"
    API->>Response: "StreamingResponse with audio bytes"
    Response->>JS: "Audio blob + metadata headers"
    JS->>JS: "initializeWaveSurfer(blob_url)"
```

**TTS Generation API Flow**

Sources: [ui/script.js:531-586](), [server.py:603-871](), [ui/script.js:553-586]()

## State Management and Persistence

The interface implements comprehensive state persistence to maintain user preferences and form data across sessions:

### UI State Persistence System

```mermaid
graph LR
    subgraph "Client State"
        FormInputs["Form Input Values"]
        UISettings["UI Preferences"]
        ThemeState["Theme Selection"]
        WarningFlags["Modal Warning Flags"]
    end
    
    subgraph "Persistence Layer"
        LocalStorage["localStorage<br/>Theme Only"]
        DebounceFunc["debouncedSaveState()<br/>750ms delay"]
        SaveAPI["POST /save_settings<br/>ui_state object"]
    end
    
    subgraph "Server Storage"
        ConfigFile["config.yaml<br/>ui_state section"]
        ConfigManager["YamlConfigManager<br/>update_and_save()"]
    end
    
    FormInputs --> DebounceFunc
    UISettings --> DebounceFunc
    ThemeState --> LocalStorage
    WarningFlags --> DebounceFunc
    
    DebounceFunc --> SaveAPI
    SaveAPI --> ConfigManager
    ConfigManager --> ConfigFile
```

**State Persistence Architecture**

Sources: [ui/script.js:148-180](), [ui/script.js:176-180](), [server.py:292-330]()

### Configuration Management

The system provides both UI-based and programmatic configuration management:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultConfig["DEFAULT_CONFIG<br/>Hard-coded defaults"]
        ConfigYAML["config.yaml<br/>Persistent settings"]
        UIUpdates["UI Form Changes"]
    end
    
    subgraph "Server Configuration Handlers"
        SaveSettings["save_settings_endpoint()"]
        ResetSettings["reset_settings_endpoint()"]
        ConfigManager["config_manager<br/>YamlConfigManager"]
    end
    
    subgraph "UI Configuration Interface"
        ServerConfigForm["#server-config-form"]
        SaveConfigBtn["#save-config-btn"]
        ResetBtn["#reset-settings-btn"]
        GenDefaultsBtn["#save-gen-defaults-btn"]
    end
    
    UIUpdates --> SaveConfigBtn
    SaveConfigBtn --> |"displayServerConfiguration()"| SaveSettings
    ResetBtn --> ResetSettings
    GenDefaultsBtn --> |"generation_defaults object"| SaveSettings
    
    SaveSettings --> ConfigManager
    ResetSettings --> ConfigManager
    ConfigManager --> ConfigYAML
```

**Configuration Management System**

Sources: [ui/script.js:649-770](), [server.py:292-371](), [ui/index.html:433-501]()

## File Upload and Management

The interface provides comprehensive file management capabilities for voice assets:

### File Upload System Architecture

```mermaid
graph LR
    subgraph "File Upload UI"
        CloneImport["#clone-import-button"]
        PredefinedImport["#predefined-voice-import-button"]
        FileInputs["Hidden file inputs"]
        RefreshButtons["Refresh list buttons"]
    end
    
    subgraph "Upload Processing"
        HandleUpload["handleFileUpload()"]
        FormData["FormData with files"]
        UploadEndpoints["Upload API endpoints"]
    end
    
    subgraph "Server Processing"
        UploadReference["upload_reference_audio_endpoint()"]
        UploadPredefined["upload_predefined_voice_endpoint()"]
        FileValidation["utils.validate_reference_audio()"]
        FileSanitization["utils.sanitize_filename()"]
    end
    
    CloneImport --> FileInputs
    PredefinedImport --> FileInputs
    FileInputs --> HandleUpload
    HandleUpload --> FormData
    FormData --> UploadEndpoints
    
    UploadEndpoints --> UploadReference
    UploadEndpoints --> UploadPredefined
    UploadReference --> FileValidation
    UploadPredefined --> FileSanitization
```

**File Upload Processing Flow**

Sources: [ui/script.js:772-881](), [server.py:404-485](), [server.py:488-570]()

## Modal and Notification Systems

The interface includes sophisticated user feedback systems with modals and notifications:

### Notification and Modal Management

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `showNotification()` | Toast-style messages | Dynamic DOM creation with auto-dismiss |
| `chunkWarningModal` | Voice consistency warnings | Modal overlay with checkbox persistence |
| `generationWarningModal` | Quality disclaimers | Acknowledgment modal |
| `loadingOverlay` | Generation progress feedback | Spinner with cancel option |

Sources: [ui/script.js:84-112](), [ui/script.js:616-647](), [ui/index.html:574-623]()

### Theme Management

The interface supports light/dark theme switching with persistence:

```mermaid
graph LR
    subgraph "Theme System"
        ThemeToggle["#theme-toggle-btn"]
        ApplyTheme["applyTheme()"]
        LocalStorageTheme["localStorage.uiTheme"]
        CSSClasses["document.documentElement.classList"]
    end
    
    subgraph "Dynamic Updates"
        WaveSurferTheme["WaveSurfer color updates"]
        TailwindClasses["Dark mode CSS classes"]
    end
    
    ThemeToggle --> ApplyTheme
    ApplyTheme --> LocalStorageTheme
    ApplyTheme --> CSSClasses
    ApplyTheme --> WaveSurferTheme
    CSSClasses --> TailwindClasses
```

**Theme Management System**

Sources: [ui/script.js:120-145](), [ui/index.html:103-142](), [ui/index.html:17-37]()

## Preset System Integration

The interface includes a preset system for quick configuration loading:

The preset system loads configurations from `/ui/presets.yaml` and populates preset buttons dynamically. Each preset can contain text content, generation parameters, and voice selection settings.

Sources: [ui/script.js:353-406](), [server.py:252-266](), [ui/index.html:335-341]()

---

