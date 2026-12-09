<!-- source: DeepWiki mcp.deepwiki.com · repo rsxdalv/TTS-WebUI · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [server.py](server.py)

</details>



## Purpose and Scope

TTS-WebUI (also known as Harmonica) is a unified web interface platform for various text-to-speech, audio generation, and voice conversion AI models. This system provides a comprehensive framework that integrates multiple AI models through a modular extension system, offering both Gradio-based and React-based user interfaces for different user preferences and use cases.

The platform supports a wide range of AI models including Bark, Tortoise, MusicGen, RVC, and many others through its extensible architecture. For detailed information about specific AI models and their configurations, see [AI Models and Extensions](#5). For installation procedures, see [Getting Started](#2). For development and extension creation, see [Development and Extension](#7).

## System Architecture Overview

TTS-WebUI follows a layered architecture with clear separation between the presentation layer, application logic, extension system, and data management components.

**System Component Architecture**
```mermaid
graph TB
    subgraph "Entry Points"
        A[server.py] --> B["main_ui()"]
        A --> C["server_hypervisor()"]
        A --> D["start_gradio_server()"]
    end
    
    subgraph "User Interface Layer"
        E["Gradio WebUI (localhost:7770)"] 
        F["React UI (localhost:3000)"]
        G["/api/gradio/ proxy"]
    end
    
    subgraph "Core Application"
        H["handle_extension_class()"]
        I["extension_list_tab()"]
        J["all_tabs()"]
        K["config system"]
    end
    
    subgraph "Extension System"
        L["extensions.json"]
        M["interface extensions"]
        N["decorator extensions"]
    end
    
    subgraph "Data Layer"
        O["PostgreSQL (port 7773)"]
        P["data/models/"]
        Q["outputs/, favorites/"]
        R["collections/"]
    end
    
    A --> E
    C --> F
    F --> G
    G --> E
    B --> J
    J --> H
    H --> L
    L --> M
    L --> N
    E --> O
    M --> P
    M --> Q
    N --> R
```

Sources: [server.py:1-301](), [README.md:1-426]()

## Application Startup and Entry Points

The application startup follows a specific sequence managed by the `server_hypervisor()` function, which coordinates multiple services and user interfaces.

**Application Startup Flow**
```mermaid
flowchart TD
    A["python server.py"] --> B["apply_torch_load_patch()"]
    B --> C["setup_or_recover.setup_or_recover()"]
    C --> D["dotenv_init.init()"]
    D --> E["suppress_warnings()"]
    E --> F["load config system"]
    F --> G["server_hypervisor()"]
    
    G --> H{"--no-react flag?"}
    H -->|No| I["npm start --prefix react-ui"]
    H -->|Yes| J["Skip React UI"]
    
    G --> K{"--no-database flag?"}
    K -->|No| L["postgres -D data/postgres -p 7773"]
    K -->|Yes| M["Skip PostgreSQL"]
    
    I --> N["start_gradio_server()"]
    J --> N
    L --> N
    M --> N
    
    N --> O["main_ui()"]
    O --> P["all_tabs()"]
    P --> Q["handle_extension_class()"]
    Q --> R["demo.queue().launch()"]
```

The main application entry point in `server.py` orchestrates the startup of three primary services:
- **Gradio Backend**: Serves the main application logic and API endpoints
- **React Frontend**: Provides the modern web interface (unless `--no-react` flag is used)
- **PostgreSQL Database**: Handles generation metadata and history (unless `--no-database` flag is used)

Sources: [server.py:224-301](), [server.py:182-222]()

## Extension System Architecture

The extension system is the core modularity mechanism that allows TTS-WebUI to support diverse AI models through a unified interface. Extensions are managed through `extensions.json` and loaded dynamically.

**Extension Loading and Management**
```mermaid
graph LR
    subgraph "Extension Registry"
        A["extensions.json"]
        B["extension categories"]
    end
    
    subgraph "Extension Loaders"
        C["handle_extension_class()"]
        D["extension_list_tab()"]
        E["extension_decorator_list_tab()"]
    end
    
    subgraph "Extension Types"
        F["text-to-speech"]
        G["audio-music-generation"] 
        H["audio-conversion"]
        I["outputs"]
        J["tools"]
        K["settings"]
    end
    
    subgraph "Specific Extensions"
        L["extension_bark"]
        M["extension_tortoise"]
        N["extension_demucs"]
        O["extension_mms"]
    end
    
    A --> C
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
    
    F --> L
    F --> M
    H --> N
    F --> O
    
    D --> A
    E --> A
```

The extension system operates through two main mechanisms:
- **Interface Extensions**: Add new tabs and functionality to the UI
- **Decorator Extensions**: Modify existing functionality

Extensions are loaded by category in the `all_tabs()` function, which calls `handle_extension_class()` for each major category.

Sources: [server.py:132-180](), [server.py:27-33](), [requirements.txt:39-45]()

## User Interface Components

TTS-WebUI provides dual user interfaces to accommodate different user preferences and use cases.

**Interface Architecture and Navigation**
```mermaid
graph TB
    subgraph "Gradio Interface (localhost:7770)"
        A["gr.Blocks() main container"]
        B["💬 Text-to-Speech tab"]
        C["🎼 Audio/Music Generation tab"]
        D["🎙️ Audio Conversion tab"]
        E["📁 Outputs tab"]
        F["🔧 Tools tab"]
        G["⚙️ Settings tab"]
    end
    
    subgraph "React Interface (localhost:3000)"
        H["React UI components"]
        I["/api/gradio/ proxy system"]
    end
    
    subgraph "Backend Communication"
        J["gradio_interface_options"]
        K["demo.queue().launch()"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    
    H --> I
    I --> A
    
    J --> K
    K --> A
```

The Gradio interface organizes functionality into six main categories, each populated by the extension system. The React interface communicates with the Gradio backend through an API proxy system.

Sources: [server.py:114-129](), [server.py:132-180](), [server.py:245-257]()

## Data Management and Storage

The system manages various types of data including AI models, generated outputs, user collections, and application metadata.

**Data Storage Architecture**
```mermaid
graph TB
    subgraph "File System Storage"
        A["data/models/ - AI model files"]
        B["outputs/ - generated audio"]
        C["favorites/ - favorited outputs"]
        D["collections/ - user collections"]
        E["voices/ - voice reference files"]
    end
    
    subgraph "Database Storage"
        F["PostgreSQL on port 7773"]
        G["Generation metadata"]
        H["History tracking"]
    end
    
    subgraph "Configuration"
        I["config.json - app configuration"]
        J["extensions.json - extension registry"]
        K[".env - environment variables"]
    end
    
    subgraph "Management Components"
        L["collections_directories_atom"]
        M["history_tab()"]
        N["manage_model_state.py"]
    end
    
    L --> D
    M --> B
    M --> C
    M --> F
    N --> A
    
    F --> G
    F --> H
```

The data management system separates concerns between file-based storage for large assets (models, audio files) and database storage for metadata and relationships.

Sources: [server.py:23-25](), [server.py:140-157](), [server.py:267-270]()

## Deployment Options and Environment

TTS-WebUI supports multiple deployment scenarios from local development to containerized production environments.

| Deployment Type | Entry Point | Key Components | Configuration |
|-----------------|-------------|----------------|---------------|
| **Local Development** | `start_tts_webui.bat/.sh` | Conda environment, automatic setup | Installer scripts |
| **Manual Installation** | `python server.py` | Manual dependency management | Manual configuration |
| **Docker Container** | `ghcr.io/rsxdalv/tts-webui:main` | Containerized environment | Docker Compose |
| **Google Colab** | Jupyter notebook | Cloud GPU environment | Notebook configuration |

**Deployment Configuration Flow**
```mermaid
graph LR
    subgraph "Installation Methods"
        A["start_tts_webui scripts"]
        B["manual python server.py"]
        C["docker compose up"]
        D["google colab notebook"]
    end
    
    subgraph "Configuration Loading"
        E["gradio_interface_options"]
        F["default_config"]
        G["environment detection"]
    end
    
    subgraph "Runtime Flags"
        H["--share for public access"]
        I["--docker for container mode"]
        J["--no-react to disable React UI"]
        K["--no-database to disable PostgreSQL"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    
    G --> H
    G --> I
    G --> J
    G --> K
```

The system automatically detects runtime environment and adjusts configuration accordingly, supporting command-line flags for customization.

Sources: [server.py:47-51](), [server.py:184-221](), [server.py:244-265](), [README.md:278-319]()

---

