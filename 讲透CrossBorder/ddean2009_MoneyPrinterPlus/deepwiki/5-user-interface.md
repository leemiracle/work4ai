<!-- source: DeepWiki mcp.deepwiki.com · repo ddean2009/MoneyPrinterPlus · page 5 User Interface · fetched 2026-11-17 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [const/video_const.py](const/video_const.py)
- [gui.py](gui.py)
- [locales/zh-CN.json](locales/zh-CN.json)
- [pages/common.py](pages/common.py)
- [services/audio/__init__.py](services/audio/__init__.py)
- [services/llm/__init__.py](services/llm/__init__.py)

</details>



## Purpose and Scope

This document details the Streamlit-based user interface of MoneyPrinterPlus, including its navigation structure, configuration panels, and interaction patterns. The UI serves as the primary means for users to interact with the system's core functionalities: AI video generation, video mixing, video merging, and automatic publishing. For information about the underlying architecture, see [System Architecture](#2).

## UI Navigation Structure

The MoneyPrinterPlus interface uses a sidebar navigation pattern to organize its main functional areas, allowing users to easily access different components of the system.

```mermaid
graph LR
    User(["User"]) --> UI["Streamlit UI"]
    
    subgraph "Navigation Structure"
        UI --> BaseConfig["gui.py: Base Config"]
        UI --> GenVideo["pages/01_auto_video.py: Generate Video"]
        UI --> MixVideo["pages/02_mix_video.py: Mix Video"]
        UI --> MergeVideo["pages/02_merge_video.py: Merge Video"]
        UI --> PublishVideo["pages/03_auto_publish.py: Auto Publish"]
    end
```

The sidebar navigation is implemented in the `common_ui()` function, which creates consistent navigation links across all pages.

Sources: [pages/common.py:37-57]()

## Common UI Components

All pages in the MoneyPrinterPlus application share common UI elements to ensure a consistent user experience.

```mermaid
flowchart TD
    subgraph "Common UI Components"
        common_ui["common_ui() function"] --> page_config["st.set_page_config()"]
        common_ui --> sidebar["st.sidebar"]
        
        sidebar --> nav_links["Page Navigation Links"]
        sidebar --> separator["Separator Line"]
        
        nav_links --> base_config["Base Config Link"]
        nav_links --> gen_video["Generate Video Link"]
        nav_links --> mix_video["Mix Video Link"]
        nav_links --> merge_video["Merge Video Link"]
        nav_links --> auto_publish["Auto Publish Link"]
    end
```

Sources: [pages/common.py:37-57]()

## Internationalization Support

The UI supports multiple languages through a translation system that retrieves localized text strings for UI elements.

```mermaid
flowchart TD
    subgraph "Internationalization System"
        ui_elements["UI Text Elements"] --> tr_function["tr() function"]
        tr_function --> locale_files["Locale Files"]
        locale_files --> zh_CN["locales/zh-CN.json"]
        
        language_selector["Language Selector"] --> |updates| ui_language["my_config['ui']['language']"]
        ui_language --> |used by| tr_function
    end
```

The translation system allows the entire interface to be displayed in different languages. Currently, based on the files provided, Simplified Chinese (zh-CN) is implemented.

Sources: [gui.py:44-48](), [locales/zh-CN.json:1-158]()

## Base Configuration Page

The base configuration page (`gui.py`) is the main entry point for setting up the system. It includes sections for language selection, resource providers, audio configuration, and LLM settings.

```mermaid
flowchart TD
    subgraph "Base Configuration UI Structure"
        base_page["Base Config Page"] --> header["Application Title"]
        base_page --> lang_select["Language Selector"]
        base_page --> resource_config["Resource Provider Container"]
        base_page --> audio_config["Audio Provider Container"]
        base_page --> llm_config["LLM Provider Container"]
        
        resource_config --> provider_select["Resource Provider Selector"]
        resource_config --> api_keys["API Key Input Fields"]
        
        audio_config --> local_tts["Local TTS Provider Config"]
        audio_config --> local_recog["Local Recognition Provider Config"]
        audio_config --> remote_audio["Remote Audio Provider Config"]
        
        local_tts --> tts_provider["TTS Provider Selector"]
        local_tts --> server_location["Server Location Input"]
        
        local_recog --> recog_provider["Recognition Provider Selector"]
        local_recog --> recog_models["Model Configuration"]
        
        remote_audio --> provider_select2["Provider Selector"]
        remote_audio --> provider_keys["Provider API Keys"]
        
        llm_config --> llm_provider["LLM Provider Selector"]
        llm_config --> llm_settings["Provider-Specific Settings"]
    end
```

Each configuration section contains UI elements for inputting and saving settings that will be used by the system's various components.

Sources: [gui.py:34-481]()

## Configuration Data Flow

The UI interacts with the configuration system through a series of functions that update and save configuration values.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Streamlit UI Components"
    participant Handlers as "Event Handlers"
    participant Config as "my_config Object"
    participant File as "config.yml"
    
    User->>UI: Changes setting (e.g., language)
    UI->>Handlers: Calls handler function (e.g., set_ui_language)
    Handlers->>Config: Updates config value
    Handlers->>File: Calls save_config()
    File-->>Config: Persists changes
    Config-->>UI: Updated values reflected in UI
```

Each UI input element is connected to a specific handler function that updates the corresponding section of the `my_config` object and then saves the changes to the configuration file.

Sources: [gui.py:44-202]()

## UI Components by Function

### Resource Provider Configuration

The resource provider configuration section allows users to select and configure different video and image resource providers:

| Provider | Configuration Fields |
|----------|---------------------|
| Pexels | API Key |
| Pixabay | API Key |
| Stable Diffusion | User Name, Password, Server Address |
| ComfyUI | (Not detailed in provided files) |

Sources: [gui.py:216-255]()

### Audio Provider Configuration

The audio configuration is divided into three main sections:

1. **Local TTS Providers**:
   - ChatTTS: HTTP server location
   - GPT-SoVITS: HTTP server location
   - CosyVoice: HTTP server location

2. **Local Recognition Providers**:
   - Fasterwhisper: Model name, device type, compute type
   - SenseVoice: Model configuration

3. **Remote Audio Providers**:
   - Azure: Speech Key, Service Region
   - Ali: Access Key ID, Access Key Secret, App Key
   - Tencent: Access Key ID, Access Key Secret, App ID

Sources: [gui.py:258-436]()

### LLM Provider Configuration

The LLM configuration allows users to select and configure various language model providers:

```mermaid
flowchart TD
    subgraph "LLM Provider Configuration"
        llm_container["LLM Container"] --> llm_selector["LLM Provider Selector"]
        llm_container --> llm_expander["LLM Provider Expander"]
        
        llm_selector --> |options| providers["OpenAI, Moonshot, Azure, Qianfan, Baichuan, Tongyi, DeepSeek, Ollama"]
        
        llm_expander --> api_key["API Key Input"]
        llm_expander --> base_url["Base URL Input (for some providers)"]
        llm_expander --> secret_key["Secret Key (for Qianfan)"]
        llm_expander --> model_name["Model Name Input"]
    end
```

The interface dynamically adapts to show relevant configuration fields based on the selected provider.

Sources: [gui.py:438-481]()

## Functional Pages

### AI Video Generation

The AI Video Generation page (`pages/01_auto_video.py`) provides controls for creating AI-powered videos with the following features:

- LLM video content generation
- Video resource selection 
- Audio and TTS options
- Subtitle configuration
- Video layout and effects settings

### Video Mixing

The Video Mixing page (`pages/02_mix_video.py`) allows users to combine multiple video clips with audio, including:

- Video scene configuration
- Source file selection
- Text input for each scene
- Generation quantity settings

### Video Merging

The Video Merging page (`pages/02_merge_video.py`) provides functionality for joining video scenes together.

### Auto Publishing

The Auto Publishing page (`pages/03_auto_publish.py`) enables automated publishing to various social media platforms:

- Platform selection (Douyin, Kuaishou, Shipinhao, Xiaohongshu, Bilibili)
- Browser driver configuration
- Publishing parameters (titles, tags, collections)
- Test publishing capability

Sources: [locales/zh-CN.json:38-157]()

## UI Session Management

The UI maintains session state to persist user selections during a session. This is implemented through Streamlit's `st.session_state` mechanism.

```mermaid
flowchart TD
    subgraph "Session State Management"
        page_load["Page Load"] --> check_state["Check Session State"]
        check_state --> |exists| use_state["Use Existing State"]
        check_state --> |doesn't exist| init_state["Initialize Default State"]
        
        ui_interaction["UI Interaction"] --> update_state["Update Session State"]
        update_state --> update_config["Update Configuration"]
        update_config --> save_config["Save Configuration"]
    end
```

The system uses functions like `delete_first_visit_session_state()` to manage session initialization.

Sources: [gui.py:32-41]()

## UI-Backend Integration

The UI connects to the backend services through configuration settings. The settings configured in the UI are saved to the configuration file, which is then used by the backend services.

```mermaid
flowchart TD
    subgraph "UI-Backend Integration"
        ui_components["UI Components"] --> event_handlers["Event Handlers"]
        event_handlers --> my_config["my_config Object"]
        my_config --> config_file["config.yml"]
        
        config_file --> |used by| llm_services["LLM Services"]
        config_file --> |used by| resource_services["Resource Services"]
        config_file --> |used by| audio_services["Audio Services"]
        config_file --> |used by| video_services["Video Services"]
        config_file --> |used by| publishing_services["Publishing Services"]
    end
```

This architecture ensures that user interface choices are properly propagated to the backend systems that perform the actual work.

Sources: [gui.py:44-202]()

## Video Layout Options

The system supports different video layouts and orientations:

```mermaid
flowchart TD
    subgraph "Video Layout Options"
        video_config["Video Config"] --> orientation["Video Orientation"]
        orientation --> portrait["Orientation.PORTRAIT"]
        orientation --> landscape["Orientation.LANDSCAPE"]
        orientation --> square["Orientation.SQUARE"]
        
        video_config --> fps["Video FPS"]
        video_config --> size["Video Size"]
        video_config --> segment_length["Segment Length"]
        video_config --> transitions["Transition Effects"]
    end
```

These options affect how the generated videos are formatted and displayed.

Sources: [const/video_const.py:24-38](), [locales/zh-CN.json:82-93]()

## Conclusion

The MoneyPrinterPlus user interface provides a comprehensive, streamlined way to access the system's video generation, mixing, merging, and publishing capabilities. The Streamlit-based UI offers intuitive controls organized into logical sections, with consistent navigation and internationalization support. By configuring the various service providers and settings through this interface, users can leverage the full power of the underlying AI and video processing systems without needing to interact with the code directly.

---

