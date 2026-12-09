<!-- source: DeepWiki mcp.deepwiki.com · repo rsxdalv/TTS-WebUI · page 6 Data Management · fetched 2026-12-09 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [react-ui/public/file-input-cache/.gitkeep](react-ui/public/file-input-cache/.gitkeep)
- [react-ui/src/backend-utils/getFile.tsx](react-ui/src/backend-utils/getFile.tsx)
- [tts_webui/history_tab/main.py](tts_webui/history_tab/main.py)

</details>



The Data Management system in TTS-WebUI handles the organization, storage, and lifecycle of all user-generated content, model data, and metadata. This includes audio files, voice references, generated content, and associated metadata that enables tracking, organization, and reuse of AI-generated assets.

For information about specific AI models and their data requirements, see [AI Models and Extensions](#5). For details about the user interfaces that interact with this data, see [User Interfaces](#4).

## Data Architecture Overview

TTS-WebUI employs a multi-layered data management approach that separates different types of content while maintaining relationships through metadata and file system organization.

### Core Data Storage Components

```mermaid
graph TD
    subgraph "File System Storage"
        A["outputs/"] --> B["Generated audio files (.wav)"]
        A --> C["Metadata files (.json)"]
        A --> D["Visual spectrograms (.png)"]
        A --> E["Voice reference files (.npz)"]
        
        F["favorites/"] --> G["Saved favorite generations"]
        
        H["collections/"] --> I["User-organized collections"]
        I --> J["Custom collection directories"]
        
        K["voices/"] --> L["Voice reference library"]
        
        M["data/models/"] --> N["Downloaded AI models"]
    end
    
    subgraph "Database Layer"
        O["PostgreSQL Database"] --> P["Generation metadata"]
        O --> Q["User preferences"]
        O --> R["Extension configurations"]
    end
    
    subgraph "Management Functions"
        S["get_wav_files()"] --> A
        T["save_to_collection()"] --> H
        U["save_to_favorites()"] --> F
        V["delete_generation()"] --> A
        W["collections_directories_atom"] --> H
    end
    
    B --> O
    C --> O
    G --> O
    J --> O
```

**File System Organization**
The system uses a hierarchical directory structure where each type of content has dedicated storage locations with consistent naming conventions and metadata associations.

Sources: [tts_webui/history_tab/main.py:1-294]()

### Content Lifecycle Management

```mermaid
flowchart LR
    subgraph "Generation Phase"
        A["AI Model Processing"] --> B["Audio Generation (.wav)"]
        B --> C["Metadata Creation (.json)"]
        C --> D["Spectrogram Generation (.png)"]
        D --> E["Voice Reference Extraction (.npz)"]
    end
    
    subgraph "Storage Phase"
        E --> F["outputs/ Directory"]
        F --> G["File Registration"]
        G --> H["Database Logging"]
    end
    
    subgraph "Organization Phase"
        H --> I["history_list Dataframe"]
        I --> J["save_to_favorites()"]
        I --> K["save_to_collection()"]
        I --> L["save_to_voices_cb()"]
    end
    
    subgraph "Management Phase"
        J --> M["favorites/ Directory"]
        K --> N["collections/{name}/ Directory"]
        L --> O["voices/ Directory"]
        I --> P["delete_generation()"]
    end
```

**Content Flow**
Generated content moves through distinct phases from creation to organization, with each phase adding metadata and enabling different user interactions for content management.

Sources: [tts_webui/history_tab/main.py:52-54](), [tts_webui/history_tab/main.py:137-148](), [tts_webui/history_tab/main.py:206-224]()

## File Organization and Metadata

### Metadata Structure

Each generated audio file maintains associated metadata that enables rich browsing and organization capabilities:

| File Type | Purpose | Location | Content |
|-----------|---------|----------|---------|
| `.wav` | Audio output | `outputs/`, `favorites/`, `collections/` | Generated audio content |
| `.json` | Generation metadata | Same as `.wav` | Model parameters, settings, timestamps |
| `.png` | Visual representation | Same as `.wav` | Audio spectrogram visualization |
| `.npz` | Voice reference | Same as `.wav`, copied to `voices/` | Voice encoding for reuse |

The `get_json_text()` function handles metadata retrieval, providing fallback handling for corrupted or missing files:

```python
def get_json_text(filename):
    try:
        with open(filename) as f:
            return json.load(f)
    except:
        return None
```

Sources: [tts_webui/history_tab/main.py:29-34]()

### Directory Management System

```mermaid
graph LR
    subgraph "Collections System"
        A["collections_directories_atom"] --> B["get_collections()"]
        B --> C["Directory Dropdown"]
        C --> D["User Selection"]
        
        E["create_collection()"] --> F["os.makedirs()"]
        F --> G["collections/{name}/"]
        G --> B
    end
    
    subgraph "History Interface"
        H["history_list Dataframe"] --> I["get_wav_files()"]
        I --> J["File Discovery"]
        J --> K["Metadata Loading"]
        K --> L["Table Population"]
    end
    
    subgraph "File Operations"
        M["save_to_collection()"] --> N["shutil Operations"]
        O["save_to_favorites()"] --> N
        P["delete_generation()"] --> Q["File Removal"]
        R["save_to_voices_cb()"] --> S["shutil.copy()"]
    end
```

**Collections Management**
The system uses reactive state management through `collections_directories_atom` to track available collections and update UI components when collections are created or modified.

Sources: [tts_webui/history_tab/main.py:7-10](), [tts_webui/history_tab/main.py:65-76](), [tts_webui/history_tab/main.py:276-293]()

## History and User Interface Integration

### History Tab Components

The history system provides a comprehensive interface for browsing and managing generated content through several coordinated components:

```mermaid
graph TD
    subgraph "History Tab Interface"
        A["history_tab()"] --> B["history_content()"]
        B --> C["directory_dropdown"]
        B --> D["history_list Dataframe"]
        B --> E["history_audio Player"]
        B --> F["history_json Viewer"]
        
        G["Action Buttons"] --> H["delete_from_history"]
        G --> I["save_to_favorites_history"]
        G --> J["save_to_voices"]
        G --> K["open_folder_button"]
    end
    
    subgraph "Event Handling"
        L["_select_audio()"] --> M["_get_row_index()"]
        M --> N["_get_filename()"]
        N --> O["File Path Resolution"]
        
        P["select_audio_history()"] --> Q["_select_audio_history()"]
        Q --> R["UI State Updates"]
    end
    
    subgraph "Data Operations"
        S["update_history_tab()"] --> T["get_wav_files()"]
        T --> U["Dataframe Refresh"]
        
        V["delete_generation_cb()"] --> W["clear_audio()"]
        W --> X["UI Reset"]
    end
```

**Interactive History Management**
The history interface uses event-driven updates to maintain consistency between file operations and UI state, ensuring users see real-time changes to their content library.

Sources: [tts_webui/history_tab/main.py:57-62](), [tts_webui/history_tab/main.py:177-182](), [tts_webui/history_tab/main.py:203-237]()

### File Selection and Preview System

The system implements a sophisticated preview mechanism that loads multiple related files when a user selects an audio file:

| Component | Function | Data Source |
|-----------|----------|-------------|
| Audio Player | `history_audio` | Selected `.wav` file |
| Metadata Viewer | `history_json` | Corresponding `.json` file |
| Spectrogram | `history_image` | Associated `.png` file |
| Voice Reference | `history_npz` | Related `.npz` file |

The `_select_audio_history()` function coordinates these updates:

```python
def _select_audio_history(filename: str, json_text):
    return {
        history_audio: gr.Audio(value=filename, label=filename),
        history_image: (
            gr.Image(value=filename.replace(".wav", ".png"))
            if os.path.exists(filename.replace(".wav", ".png"))
            else gr.Image(value=None)
        ),
        history_json: gr.JSON(value=json_text),
        # ... additional component updates
    }
```

Sources: [tts_webui/history_tab/main.py:157-176]()

## File Handling and API Integration

### React UI File Management

The React UI implements its own file handling system that complements the Python backend:

```mermaid
graph LR
    subgraph "React File System"
        A["getFile()"] --> B["URL Detection"]
        B --> C["readFromURL()"]
        B --> D["readFromDisk()"]
        
        E["file-input-cache/"] --> F["Temporary Storage"]
        F --> G["File Processing"]
    end
    
    subgraph "Backend Integration"
        H["Python File Operations"] --> I["Gradio API"]
        I --> J["React API Proxy"]
        J --> K["Frontend Components"]
    end
    
    subgraph "File Types"
        L["Audio Files"] --> M["Streaming Playback"]
        N["Images"] --> O["Direct Display"]
        P["JSON Metadata"] --> Q["Structured Display"]
    end
```

**Dual File Handling**
The system supports both server-side file operations through Python and client-side file handling through React, enabling flexible deployment scenarios and performance optimization.

Sources: [react-ui/src/backend-utils/getFile.tsx:1-20](), [react-ui/public/file-input-cache/.gitkeep:1]()

### API Endpoints for Data Operations

The history system exposes several API endpoints for programmatic access to data management functions:

| Endpoint | Function | Purpose |
|----------|----------|---------|
| `open_folder` | `open_folder()` | File system navigation |
| `save_to_voices` | `save_to_voices_cb()` | Voice library management |
| `delete_generation` | `delete_generation()` | Content removal |
| `collections_refresh_history` | Refresh function | Data synchronization |

These endpoints enable external tools and the React UI to perform data management operations without direct file system access.

Sources: [tts_webui/history_tab/main.py:95](), [tts_webui/history_tab/main.py:147](), [tts_webui/history_tab/main.py:223](), [tts_webui/history_tab/main.py:243]()

---

