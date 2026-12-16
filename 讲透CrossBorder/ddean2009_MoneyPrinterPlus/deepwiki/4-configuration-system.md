<!-- source: DeepWiki mcp.deepwiki.com · repo ddean2009/MoneyPrinterPlus · page 4 Configuration System · fetched 2026-11-17 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.example.yml](config/config.example.yml)
- [config/config.py](config/config.py)
- [tools/utils.py](tools/utils.py)

</details>



The Configuration System in MoneyPrinterPlus provides a centralized mechanism for managing application settings, user preferences, and integration with external services. This page documents the structure, functionality, and usage of the configuration system that powers all other components of the platform.

For information about the user interface that interacts with this configuration, see [User Interface](#5).

## 1. Configuration System Overview

The Configuration System consists of three primary components:

1. **Configuration Files**: YAML-based files that store persistent settings
2. **Session State Management**: Mechanisms for storing user session data between runs
3. **Configuration Utilities**: Functions for loading, validating and saving configuration

```mermaid
flowchart TD
    subgraph "Configuration System"
        direction TB
        ConfigFiles["Configuration Files"]
        SessionState["Session State"]
        ConfigUtil["Configuration Utilities"]
        
        ConfigFiles -->|"loaded by"| ConfigUtil
        SessionState -->|"managed by"| ConfigUtil
        ConfigUtil -->|"updates"| ConfigFiles
        ConfigUtil -->|"updates"| SessionState
    end

    subgraph "Other System Components"
        direction TB
        LLMServices["LLM Services"]
        AudioServices["Audio Services"]
        ResourceServices["Resource Services"]
        VideoProcessing["Video Processing"]
        Publishing["Publishing"]
        UI["Streamlit UI"]
    end

    ConfigUtil -->|"configures"| LLMServices
    ConfigUtil -->|"configures"| AudioServices
    ConfigUtil -->|"configures"| ResourceServices
    ConfigUtil -->|"configures"| VideoProcessing
    ConfigUtil -->|"configures"| Publishing
    UI -->|"interacts with"| ConfigUtil
```

Sources: [config/config.py:335-378](), [config/config.py:24-31]()

## 2. Configuration Files

MoneyPrinterPlus utilizes three key configuration files:

| File | Purpose | Location |
|------|---------|----------|
| `config.example.yml` | Template configuration with default values | `config/` directory |
| `config.yml` | User-specific configuration | `config/` directory |
| `session.yml` | Stores user session state | `config/` directory |

### 2.1 Configuration File Paths

The system automatically determines the location of these files based on the location of the `config.py` script:

```mermaid
graph TD
    ScriptPath["script_path = os.path.abspath(__file__)"]
    ScriptDir["script_dir = os.path.dirname(script_path)"]
    ConfigExample["config_example_file = os.path.join(script_dir, config_example_file_name)"]
    ConfigFile["config_file = os.path.join(script_dir, config_file_name)"]
    SessionFile["session_file = os.path.join(script_dir, session_file_name)"]
    
    ScriptPath --> ScriptDir
    ScriptDir --> ConfigExample
    ScriptDir --> ConfigFile
    ScriptDir --> SessionFile
```

Sources: [config/config.py:282-296]()

### 2.2 Default Configuration Structure

The default configuration (`config.example.yml`) defines settings for all components of the system:

```mermaid
graph TD
    Config["config.yml"]
    Audio["audio"]
    LLM["llm"]
    Resource["resource"]
    UI["ui"]
    Video["video"]
    TestMode["test_mode"]
    Publisher["publisher"]
    
    Config --> Audio
    Config --> LLM
    Config --> Resource
    Config --> UI
    Config --> Video
    Config --> TestMode
    Config --> Publisher
    
    Audio --> AudioProviders["Providers: Azure, Ali, Tencent"]
    Audio --> LocalTTS["local_tts settings"]
    Audio --> LocalRecognition["local_recognition settings"]
    
    LLM --> LLMProviders["Providers: Ollama, DeepSeek, Baichuan,\nMoonshot, Tongyi, OpenAI, Azure, Qianfan"]
    
    Resource --> ResourceProviders["Providers: pexels, pixabay"]
    
    Publisher --> DriverConfig["driver_type, locations"]
    Publisher --> CommonPublish["common publishing settings"]
    Publisher --> PlatformConfig["platform-specific settings:\ndouyin, kuaishou, xiaohongshu, shipinhao"]
```

Sources: [config/config.example.yml:1-104]()

## 3. Configuration Loading and Management

### 3.1 Configuration Loading Process

The configuration loading process follows these steps:

```mermaid
flowchart TD
    Start["Start Application"] --> CheckConfig{"Does config.yml\nexist?"}
    CheckConfig -->|"No"| CopyExample["Copy config.example.yml\nto config.yml"]
    CheckConfig -->|"Yes"| LoadConfig["Load config.yml"]
    CopyExample --> LoadConfig
    LoadConfig --> StoreInMemory["Store in my_config\nvariable"]
    StoreInMemory --> UseConfig["Use throughout\napplication"]
    
    subgraph "load_config() function"
        CheckConfig
        CopyExample
        LoadConfig
    end
```

Sources: [config/config.py:335-342]()

### 3.2 Session State Management

The system maintains user session state across application runs through the session state management functions:

```mermaid
flowchart TD
    SaveFunc["save_session_state_to_yaml()"]
    LoadFunc["load_session_state_from_yaml(first_visit)"]
    DeleteFunc["delete_first_visit_session_state(first_visit)"]
    
    StreamlitState["Streamlit session_state"] -->|"save"| SaveFunc
    SaveFunc -->|"writes to"| SessionYAML["session.yml"]
    
    SessionYAML -->|"load"| LoadFunc
    LoadFunc -->|"updates"| StreamlitState
    
    LoadFunc -->|"calls"| DeleteFunc
    DeleteFunc -->|"removes other page\nvisit flags"| StreamlitState
```

Session state management includes:

- **Saving session state**: Filters out excluded keys (like `first_visit` flags) and saves to YAML
- **Loading session state**: Loads data from YAML file on first visit to a page
- **First visit management**: Tracks whether a page is being visited for the first time

Sources: [config/config.py:298-333]()

## 4. Configuration Structure

### 4.1 Audio Configuration

The audio configuration section manages text-to-speech and audio recognition providers and settings:

| Configuration Area | Providers/Settings |
|-------------------|-------------------|
| Cloud TTS Providers | Azure, Ali, Tencent |
| Local TTS Providers | chatTTS, GPTSoVITS, CosyVoice |
| Local Recognition Providers | fasterwhisper, sensevoice |
| Voice Options | Extensive voice options for each provider |

The system dynamically fetches available voice options for some providers (like CosyVoice) via API calls:

```python
CosyVoice_voice = fetch_CosyVoice_voice() or CosyVoice_voice
```

Sources: [config/config.py:34-263](), [config/config.py:357-377]()

### 4.2 LLM Configuration

The LLM configuration section manages language model providers and settings:

```mermaid
graph TD
    LLMConfig["llm configuration"]
    
    LLMConfig --> Ollama["Ollama:
                        - api_key
                        - base_url
                        - model_name"]
    
    LLMConfig --> DeepSeek["DeepSeek:
                        - api_key
                        - base_url
                        - model_name"]
    
    LLMConfig --> Baichuan["Baichuan:
                        - api_key
                        - model_name"]
    
    LLMConfig --> Moonshot["Moonshot: 
                        - api_key
                        - model_name"]
    
    LLMConfig --> OtherLLMs["Other LLMs:
                        Tongyi, OpenAI, Azure, Qianfan"]
    
    LLMConfig --> Provider["provider: selected LLM"]
```

Sources: [config/config.example.yml:31-60]()

### 4.3 Publisher Configuration

The publisher configuration manages settings for automatic video publishing to various platforms:

| Configuration Area | Settings |
|-------------------|----------|
| Driver Configuration | `driver_type` (chrome/firefox), driver location |
| Auto-publish | Enable/disable automatic publishing |
| Common Settings | Title prefix, collection name |
| Platform-specific Settings | Douyin, Kuaishou, Xiaohongshu, Shipinhao-specific settings |

The system defines platform URLs as constants for use by the publishing system:

```python
douyin_site = "https://creator.douyin.com/creator-micro/content/upload"
shipinhao_site = "https://channels.weixin.qq.com/platform/post/create"
kuaishou_site = "https://cp.kuaishou.com/article/publish/video"
xiaohongshu_site = "https://creator.xiaohongshu.com/publish/publish?source=official"
bilibili_site = "https://member.bilibili.com/platform/upload/video/frame"
```

Sources: [config/config.py:271-279](), [config/config.example.yml:73-103]()

## 5. Configuration Utilities

### 5.1 Configuration Testing and Validation

The system includes a `test_config()` function that validates configuration structure and creates missing sections:

```python
def test_config(todo_config, *args):
    temp_config = todo_config
    for arg in args:
        if arg not in temp_config:
            temp_config[arg] = {}
        temp_config = temp_config[arg]
```

This function ensures that all required configuration paths exist before they are accessed, preventing errors.

Sources: [config/config.py:344-349]()

### 5.2 Configuration Constants

The configuration system defines numerous constants used throughout the application:

- Voice options for different TTS providers
- Language codes and mappings
- Transition effects for video processing
- Driver types for browser automation

For example, transition effects for video processing:

```python
transition_types = ['xfade']
fade_list = ['fade', 'smoothleft', 'smoothright', 'smoothup', 'smoothdown', 
             'circlecrop', 'rectcrop', 'circleclose', ...]
```

Sources: [config/config.py:34-273]()

## 6. Integration with Other Components

The configuration system integrates with other MoneyPrinterPlus components through the following mechanisms:

```mermaid
flowchart TD
    ConfigSystem["Configuration System"]
    
    ConfigSystem -->|"provides LLM API keys\nand model selection"| LLMGen["AI Video Generator\n(LLM content generation)"]
    
    ConfigSystem -->|"provides API keys\nfor video/image services"| ResourceFetch["Resource Services\n(video/image fetching)"]
    
    ConfigSystem -->|"provides TTS settings\nand voice options"| AudioProcess["Audio Processing\n(speech synthesis)"]
    
    ConfigSystem -->|"provides platform credentials\nand publishing options"| Publisher["Video Publisher\n(automated uploading)"]
    
    ConfigSystem -->|"loads/saves UI state"| StreamlitUI["Streamlit UI\n(user interface)"]
```

The configuration system serves as a central hub that connects all components of MoneyPrinterPlus, enabling them to work together seamlessly.

Sources: [config/config.py:335-378](), [tools/utils.py:122-138]()

## 7. Session State Utility Functions

The system provides utility functions in `tools/utils.py` for safely accessing session state options:

```python
def get_session_option(option: str) -> Optional[str]:
    return st.session_state.get(option)

def get_must_session_option(option: str, msg: str) -> Optional[str]:
    result = st.session_state.get(option)
    if not result:
        st.toast(msg, icon="⚠️")
        st.stop()
    return result
```

These functions are used throughout the application to safely retrieve configuration values from the session state, with appropriate error handling.

Sources: [tools/utils.py:122-138]()

---

