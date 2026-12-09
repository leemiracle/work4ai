<!-- source: DeepWiki mcp.deepwiki.com · repo rsxdalv/TTS-WebUI · page 4 User Interfaces · fetched 2026-12-09 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [react-ui/package-lock.json](react-ui/package-lock.json)
- [react-ui/package.json](react-ui/package.json)
- [react-ui/src/components/AudioComponents.tsx](react-ui/src/components/AudioComponents.tsx)
- [react-ui/src/components/Header.tsx](react-ui/src/components/Header.tsx)
- [react-ui/src/pages/api/gradio/[name].tsx](react-ui/src/pages/api/gradio/[name].tsx)
- [requirements.txt](requirements.txt)
- [server.py](server.py)
- [tts_webui/utils/list_dir_models.py](tts_webui/utils/list_dir_models.py)

</details>



This document describes the user interface components of TTS-WebUI, including the dual interface architecture, navigation structure, and communication mechanisms between frontend and backend systems. For information about the extension system that powers the interface tabs, see [Extension System](#3.2). For details about the AI models accessed through these interfaces, see [AI Models and Extensions](#5).

## Dual Interface Architecture

TTS-WebUI provides two distinct user interfaces that operate simultaneously, each serving different user preferences and use cases. The system runs a Gradio-based backend interface on port 7770 and a React-based frontend interface on port 3000, both communicating with the same core server functionality.

```mermaid
graph TB
    subgraph "User Interface Layer"
        A["Gradio WebUI<br/>localhost:7770"]
        B["React UI<br/>localhost:3000"]
        C["API Proxy<br/>/api/gradio/[name].tsx"]
    end
    
    subgraph "Core Server Layer"
        D["Main Server<br/>server.py"]
        E["Extension Handler<br/>handle_extension_class"]
        F["Tab Loader<br/>load_tabs()"]
    end
    
    subgraph "Extension System"
        G["Interface Extensions<br/>text-to-speech, audio-music-generation"]
        H["Output Handlers<br/>outputs, tools, settings"]
    end
    
    A --> D
    B --> C
    C --> A
    D --> E
    D --> F
    E --> G
    F --> H
```

**Dual Interface Communication Flow**

Sources: [server.py:244-300](), [react-ui/src/pages/api/gradio/[name].tsx:26-43]()

## Gradio Web Interface

The primary interface is built using Gradio and provides a comprehensive tabbed interface for all TTS-WebUI functionality. The interface is constructed dynamically based on the extension system and loads different categories of functionality into organized tabs.

### Interface Construction and Tab System

The Gradio interface is constructed in `main_ui()` function and organizes functionality into major categories:

```mermaid
graph TB
    subgraph "Gradio Interface Structure"
        A["main_ui()<br/>server.py:78"]
        B["all_tabs()<br/>server.py:132"]
        C["Extension Handler<br/>handle_extension_class"]
    end
    
    subgraph "Tab Categories"
        D["💬 Text-to-Speech<br/>text-to-speech"]
        E["🎼 Audio/Music Generation<br/>audio-music-generation"]
        F["🎙️ Audio Conversion<br/>audio-conversion"]
        G["📁 Outputs<br/>outputs"]
        H["🔧 Tools<br/>tools"]
        I["⚙️ Settings<br/>settings"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

**Gradio Tab Organization**

The tab structure is defined in `all_tabs()` where each major category calls `handle_extension_class()` to load relevant extensions:

- **Text-to-Speech**: `handle_extension_class("text-to-speech", config)` [server.py:134]()
- **Audio/Music Generation**: `handle_extension_class("audio-music-generation", config)` [server.py:136]()
- **Audio Conversion**: `handle_extension_class("audio-conversion", config)` [server.py:138]()
- **Outputs**: History, favorites, and file management [server.py:139-157]()
- **Tools**: GPU info, model management utilities [server.py:158-159]()
- **Settings**: Configuration, extensions, system settings [server.py:160-180]()

Sources: [server.py:78-130](), [server.py:132-180]()

### Theme and Styling Configuration

The Gradio interface supports multiple themes with customized styling:

```python
themes = {
    "Base": gr.themes.Base,
    "Default": gr.themes.Default, 
    "Monochrome": gr.themes.Monochrome,
}
```

The theme configuration includes custom radius settings, color schemes, and font specifications using Inter from Google Fonts. [server.py:79-112]()

Sources: [server.py:78-112]()

## React UI

The React-based interface provides a modern, responsive alternative to the Gradio interface with enhanced user experience features. Built with Next.js, it communicates with the Gradio backend through an API proxy system.

### Navigation Structure and Routing

The React UI implements a hierarchical navigation system organized into main categories with subcategories:

```mermaid
graph TB
    subgraph "Main Navigation Routes"
        A["Home<br/>/"]
        B["Pipeline<br/>/pipeline"]
        C["Text-to-Speech<br/>/text-to-speech"]
        D["Audio/Music Generation<br/>/audio-music-generation"]
        E["Audio Conversion<br/>/audio-conversion"]
        F["Outputs<br/>/outputs"]
        G["Tools<br/>/tools"]
    end
    
    subgraph "Text-to-Speech Subroutes"
        H["Bark<br/>/text-to-speech/bark"]
        I["Tortoise<br/>/text-to-speech/tortoise"]
        J["Maha TTS<br/>/text-to-speech/maha-tts"]
        K["MMS<br/>/text-to-speech/mms"]
        L["Vall-E-X<br/>/text-to-speech/vallex"]
    end
    
    subgraph "Bark Sub-features"
        M["Generation<br/>/text-to-speech/bark"]
        N["Voice Generation<br/>/text-to-speech/bark/bark_voice_generation"]
        O["Voices<br/>/text-to-speech/bark/voices"]
        P["Settings<br/>/text-to-speech/bark/bark_settings"]
    end
    
    C --> H
    C --> I
    C --> J
    C --> K
    C --> L
    H --> M
    H --> N
    H --> O
    H --> P
```

**React UI Route Structure**

The navigation structure is defined in `routes` array with nested subroutes for complex features like Bark TTS. [react-ui/src/components/Header.tsx:15-166]()

### Component Architecture

The React UI includes specialized components for audio handling and file management:

**Audio Components**:
- `AudioInput`: File upload and audio input handling [react-ui/src/components/AudioComponents.tsx:16-55]()
- `AudioOutput`: Audio playback and output management [react-ui/src/components/AudioComponents.tsx:57-98]()
- `AudioPlayerWithConfig`: Configured WaveSurfer player [react-ui/src/components/AudioComponents.tsx:110-124]()

**File Operations**:
- `SingleFileUpload`: Drag-and-drop file upload interface
- `DownloadButton`: Audio file download functionality [react-ui/src/components/AudioComponents.tsx:166-202]()

Sources: [react-ui/src/components/Header.tsx:15-166](), [react-ui/src/components/AudioComponents.tsx:1-222]()

## API Endpoints and File Handling

The React UI communicates with the Gradio backend through a comprehensive API proxy system that handles both data transfer and file operations.

### API Proxy Architecture

The API proxy is implemented as a dynamic Next.js API route that translates React requests to Gradio function calls:

```mermaid
graph LR
    subgraph "React Frontend"
        A["React Components<br/>User Interactions"]
        B["API Calls<br/>fetch('/api/gradio/[name]')"]
    end
    
    subgraph "API Proxy Layer"
        C["Dynamic Route Handler<br/>[name].tsx"]
        D["Gradio Client<br/>@gradio/client"]
        E["File Resolution<br/>resolveFileParams()"]
    end
    
    subgraph "Gradio Backend"
        F["Gradio Functions<br/>predict(), submit()"]
        G["Extension Endpoints<br/>/bark, /musicgen, /rvc"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
```

**API Proxy Communication Flow**

### Endpoint Mapping

The proxy maps React function calls to specific Gradio endpoints through the `endpoints` object:

**Text-to-Speech Endpoints**:
- `bark`: `/bark` - Bark TTS generation [react-ui/src/pages/api/gradio/[name].tsx:473]()
- `tortoise`: `/generate_tortoise_*` - Tortoise TTS with candidate handling [react-ui/src/pages/api/gradio/[name].tsx:481]()
- `maha`: `/maha_tts` - Maha TTS generation [react-ui/src/pages/api/gradio/[name].tsx:449]()

**Audio Processing Endpoints**:
- `musicgen`: `/musicgen` - Music generation with melody input [react-ui/src/pages/api/gradio/[name].tsx:455]()
- `rvc`: `/rvc` - Voice conversion processing [react-ui/src/pages/api/gradio/[name].tsx:494]()
- `demucs`: `/demucs` - Audio separation [react-ui/src/pages/api/gradio/[name].tsx:454]()

**Utility Endpoints**:
- `stable_audio_generate`: `/stable_audio_generate` - Audio generation [react-ui/src/pages/api/gradio/[name].tsx:546]()
- `vocos_wav`: `/vocos_wav` - Audio enhancement [react-ui/src/pages/api/gradio/[name].tsx:465]()

Sources: [react-ui/src/pages/api/gradio/[name].tsx:448-558]()

### File Handling and Resolution

The API proxy includes sophisticated file handling for audio uploads and downloads:

**File Upload Processing**:
```typescript
const resolveFileParams = async (params: Record<string, any>) =>
  Object.fromEntries(
    await Promise.all(
      Object.entries(params).map(async ([key, value]) => [
        key,
        await resolveParam(key, value),
      ])
    )
  );
```

**Local Cache File Handling**:
```typescript
type LocalCacheFile = {
  __type: "local_cache_file";
  path: string;
};
```

The system supports both direct file uploads and local cache file references, automatically resolving file parameters before sending to Gradio endpoints. [react-ui/src/pages/api/gradio/[name].tsx:420-439]()

Sources: [react-ui/src/pages/api/gradio/[name].tsx:420-446](), [react-ui/src/pages/api/gradio/[name].tsx:3-12]()

## Interface Integration and Server Management

The dual interface system is managed by the server hypervisor which coordinates the startup and lifecycle of both interfaces.

### Server Startup and Process Management

The `server_hypervisor()` function manages the coordination of multiple services:

```mermaid
graph TB
    subgraph "Server Hypervisor Process"
        A["server_hypervisor()<br/>server.py:224"]
        B["React UI Startup<br/>npm start --prefix react-ui"]
        C["PostgreSQL Startup<br/>postgres -D data/postgres"]
        D["Gradio Server<br/>start_gradio_server()"]
    end
    
    subgraph "Service Configuration"
        E["--no-react Flag<br/>Skip React UI"]
        F["--no-database Flag<br/>Skip PostgreSQL"]
        G["--docker Flag<br/>Container Mode"]
        H["GRADIO_BACKEND_AUTOMATIC<br/>Environment Variable"]
    end
    
    subgraph "Port Configuration"
        I["Gradio Backend<br/>Port 7770"]
        J["React Frontend<br/>Port 3000"]
        K["PostgreSQL DB<br/>Port 7773"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> H
    E --> A
    F --> A
    G --> A
    D --> I
    B --> J
    C --> K
```

**Server Process Management**

### Environment Variable Configuration

The React UI automatically discovers the Gradio backend through environment variables:

- `GRADIO_BACKEND_AUTOMATIC`: Set to Gradio server URL [server.py:251]()
- `GRADIO_AUTH`: Authentication credentials when enabled [server.py:252]()

### Command Line Interface Options

The server supports several command-line flags for deployment flexibility:

- `--share`: Enable Gradio share mode for public access [server.py:185-187]()
- `--docker`: Configure for containerized deployment [server.py:189-191]()
- `--no-react`: Skip React UI startup [server.py:244-257]()
- `--no-database`: Skip PostgreSQL database [server.py:259-265]()

Sources: [server.py:224-292](), [server.py:184-222]()

---

