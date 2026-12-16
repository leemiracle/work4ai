# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MoneyPrinterPlus is an AI-powered platform designed to automate the creation, editing, and distribution of short videos. This document provides a high-level overview of the system architecture, key components, and core capabilities.

For detailed installation instructions, see [Installation and Setup](#3). For configuration details, see [Configuration System](#4).

## Purpose and Scope

MoneyPrinterPlus enables users to:
- Generate AI-powered short videos using large language models
- Batch mix and edit videos to create multiple unique outputs
- Merge video clips with audio, subtitles, and transitions
- Automatically publish videos to multiple social media platforms (Douyin, Kuaishou, Xiaohongshu, Bilibili, etc.)

The system integrates multiple AI services, video processing technologies, and automation tools to create a comprehensive video production pipeline with minimal user intervention.

Sources: [README.md:26-38]()

## System Architecture Overview

MoneyPrinterPlus follows a modular architecture with four core subsystems, all accessible through a Streamlit-based user interface.

```mermaid
flowchart TD
    User([User]) -->|"interacts with"| UI["Streamlit UI"]
    
    subgraph "Core Systems"
        AIVideoGen["AI Video Generator"]
        VideoMix["Video Mixer"]
        VideoMerge["Video Merger"]
        VideoPublish["Video Publisher"]
    end
    
    UI -->|"configures"| Config["Configuration System"]
    UI -->|"uses"| AIVideoGen
    UI -->|"uses"| VideoMix
    UI -->|"uses"| VideoMerge
    UI -->|"uses"| VideoPublish
    
    Config --> AIVideoGen
    Config --> VideoMix
    Config --> VideoMerge
    Config --> VideoPublish
    
    subgraph "External Services"
        LLMServices["LLM Services"]
        ResourceAPIs["Resource APIs"]
        AudioServices["Audio Services"]
        SocialPlatforms["Social Media Platforms"]
    end
    
    AIVideoGen -->|"content generation"| LLMServices
    AIVideoGen -->|"media resources"| ResourceAPIs
    AIVideoGen -->|"TTS & recognition"| AudioServices
    VideoMix -->|"TTS & recognition"| AudioServices
    VideoMerge -->|"TTS & recognition"| AudioServices
    VideoPublish -->|"publishes to"| SocialPlatforms
```

**System Architecture Diagram: High-Level Component View**

Sources: [README.md:32-37]()

### Core Components

MoneyPrinterPlus consists of four primary subsystems:

1. **AI Video Generator**: Creates videos from scratch using AI-generated content, sourced media, and text-to-speech audio.
2. **Video Mixer**: Combines multiple video clips with audio to create batch-produced videos with unique variations.
3. **Video Merger**: Joins video scenes with transitions, background music, and other effects.
4. **Video Publisher**: Automates the publishing process to social media platforms.

These components are supported by a unified configuration system and a Streamlit-based user interface.

Sources: [README.md:51-83]()

### Technical Implementation

The system integrates with multiple external services through abstraction layers, allowing for flexibility in choosing service providers:

```mermaid
graph TD
    subgraph "MoneyPrinterPlus Core"
        VideoService["VideoService"]
        Config["Configuration System"]
        UILayer["Streamlit UI Layer"]
    end
    
    subgraph "Service Abstraction Layers"
        LLMService["MyLLMService"]
        ResourceService["ResourceService"]
        TTSService["TTS Services"]
        RecognitionService["Recognition Services"]
        PublisherService["Publisher Service"]
    end
    
    subgraph "LLM Providers"
        LLMService --> OpenAI["OpenAI"]
        LLMService --> Azure["Azure OpenAI"]
        LLMService --> Kimi["Kimi/Moonshot"]
        LLMService --> Baichuan["Baichuan"]
        LLMService --> Qianfan["Baidu Qianfan"]
        LLMService --> Tongyi["Tongyi Qwen"]
        LLMService --> DeepSeek["DeepSeek"]
        LLMService --> Ollama["Ollama"]
    end
    
    subgraph "Resource Providers"
        ResourceService --> Pexels["PexelsService"]
        ResourceService --> Pixabay["PixabayService"]
        ResourceService --> LocalRes["Local Resources"]
        ResourceService --> SD["SDService"]
    end
    
    subgraph "Audio Providers"
        TTSService --> RemoteTTS["Remote TTS"]
        TTSService --> LocalTTS["Local TTS"]
        RecognitionService --> FasterWhisper["FasterWhisper"]
        RecognitionService --> SenseVoice["SenseVoice"]
        
        RemoteTTS --> AzureTTS["Azure TTS"]
        RemoteTTS --> AliTTS["Ali TTS"]
        RemoteTTS --> TencentTTS["Tencent TTS"]
        
        LocalTTS --> ChatTTS["ChatTTS"]
        LocalTTS --> GPTSoVITS["GPT-SoVITS"]
        LocalTTS --> CosyVoice["CosyVoice"]
    end
    
    subgraph "Publishing Platforms"
        PublisherService --> Douyin["Douyin"]
        PublisherService --> Kuaishou["Kuaishou"]
        PublisherService --> Shipinhao["Shipinhao"]
        PublisherService --> Xiaohongshu["Xiaohongshu"]
        PublisherService --> Bilibili["Bilibili"]
    end
    
    Config -->|"configures"| LLMService
    Config -->|"configures"| ResourceService
    Config -->|"configures"| TTSService
    Config -->|"configures"| RecognitionService
    Config -->|"configures"| PublisherService
    
    VideoService -->|"uses"| LLMService
    VideoService -->|"uses"| ResourceService
    VideoService -->|"uses"| TTSService
    VideoService -->|"uses"| RecognitionService
    
    UILayer -->|"controls"| VideoService
    UILayer -->|"controls"| PublisherService
```

**System Architecture Diagram: Service Integration**

Sources: [README.md:362-381]()

## Core Workflow

The following diagram illustrates the typical workflow for generating a video in MoneyPrinterPlus:

```mermaid
flowchart TD
    Start([Start]) --> Topic["User Input: Topic/Keywords"]
    Topic --> LLM["LLM Content Generation"]
    LLM --> Script["Generated Video Script"]
    
    Script --> ParallelProcessing["Parallel Processing"]
    
    ParallelProcessing --> Audio["Audio Processing"]
    ParallelProcessing --> Resources["Resource Fetching"]
    
    Audio --> TTS["Text-to-Speech"]
    Resources --> VideoSelection["Video/Image Selection"]
    
    TTS --> AudioOutput["Audio File"]
    VideoSelection --> MediaFiles["Media Files"]
    
    AudioOutput --> VideoProcessing["Video Processing"]
    MediaFiles --> VideoProcessing
    
    VideoProcessing --> Normalization["Video Normalization"]
    Normalization --> AddAudio["Add Audio Track"]
    AddAudio --> AddBGM["Add Background Music"]
    AddBGM --> AddEffects["Add Transitions/Effects"]
    AddEffects --> GenerateSubtitles["Generate Subtitles"]
    GenerateSubtitles --> FinalVideo["Final Video"]
    
    FinalVideo --> Optional["Optional: Publish"]
    Optional --> End([End])
```

**Core Workflow Diagram: Video Generation Pipeline**

Sources: [README.md:382-446]()

## Key Features

| Feature | Description |
|---------|-------------|
| AI Video Generation | Creates videos using LLM-generated content, remote or local media resources, and TTS audio |
| Video Mixing | Combines multiple video clips with audio to create unique video variations at scale |
| Video Merging | Combines video clips with transitions, effects, and background music |
| Automated Publishing | One-click publishing to multiple social media platforms |
| Multi-LLM Support | Integrates with OpenAI, Azure, Kimi, Qianfan, Baichuan, Tongyi Qwen, DeepSeek, and Ollama |
| Multiple Resource Providers | Fetches media from Pexels, Pixabay, local files, and (planned) Stable Diffusion |
| Advanced Audio Processing | Supports multiple TTS services (Azure, Ali, Tencent) and local models (ChatTTS, GPT-SoVITS, CosyVoice) |
| Text Recognition | Uses FasterWhisper and SenseVoice for speech-to-text and subtitle generation |
| Video Effects | Supports 30+ transition effects, custom subtitle styling, and background music |
| Flexible Output Options | Generates videos in various resolutions, aspect ratios, and frame rates |

Sources: [README.md:192-214]()

## User Interface Overview

MoneyPrinterPlus provides a Streamlit-based user interface with different sections for its core functionalities:

1. **Base Configuration**: Configure LLM providers, resource APIs, audio services, and publishing settings
2. **AI Video Generator**: Create AI-powered videos from topics and keywords
3. **Video Mixer**: Batch mix videos from multiple sources
4. **Video Merger**: Combine video clips with transitions and effects
5. **Auto-Publisher**: Automatically publish videos to social media platforms

```mermaid
graph TD
    User([User]) -->|"interacts with"| UI["Streamlit Application"]
    
    subgraph "UI Navigation"
        UI --> BaseConfig["Base Configuration"]
        UI --> AIVideo["AI Video Generator"]
        UI --> MixVideo["Video Mixer"]
        UI --> MergeVideo["Video Merger"]
        UI --> AutoPublish["Auto Publisher"]
    end
    
    subgraph "Configuration Sections"
        BaseConfig --> ResourceConfig["Resource API Settings"]
        BaseConfig --> AudioConfig["Audio Service Settings"]
        BaseConfig --> LLMConfig["LLM Provider Settings"]
        BaseConfig --> PubConfig["Publisher Settings"]
    end
    
    subgraph "Video Creation Tools"
        AIVideo --> ScriptGen["Script Generation"]
        AIVideo --> TextToSpeech["TTS Processing"]
        AIVideo --> MediaSelect["Media Selection"]
        AIVideo --> VideoProcess["Video Processing"]
        
        MixVideo --> SourceVideos["Source Video Selection"]
        MixVideo --> MixScripts["Script Selection"]
        MixVideo --> BatchProcess["Batch Processing"]
        
        MergeVideo --> VideoClips["Video Clip Selection"]
        MergeVideo --> TransEffect["Transition Effects"]
        MergeVideo --> BGMusic["Background Music"]
    end
    
    subgraph "Publishing Tools"
        AutoPublish --> PlatformSelect["Platform Selection"]
        AutoPublish --> PublishConfig["Publish Settings"]
        AutoPublish --> BatchPublish["Batch Publishing"]
    end
```

**User Interface Diagram: Navigation and Components**

Sources: [README.md:309-315]()

## Technologies Used

MoneyPrinterPlus is built using the following core technologies:

- **Python**: The primary programming language
- **Streamlit**: Web-based user interface framework
- **FFmpeg**: Video and audio processing engine
- **Selenium**: Web automation for video publishing
- **Various AI/ML APIs**: For content generation, speech synthesis, and media selection

Sources: [README.md:242-250]()

## Next Steps

For detailed information about specific components, please refer to:

- [System Architecture](#2) for a deeper dive into system design
- [Core Functions](#6) for detailed explanations of each functionality
- [Service Components](#7) for information about service integration

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.py](config/config.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This document outlines the architectural design of MoneyPrinterPlus, including its core components, their interactions, and technical implementation details. It provides a comprehensive overview of how the various subsystems work together to enable the automatic generation, mixing, merging, and publishing of videos. For installation instructions, see [Installation and Setup](#3), and for details on using specific features, refer to the [Core Functions](#6) section.

## High-Level Architecture

MoneyPrinterPlus follows a modular architecture with clearly defined components that interact through well-defined interfaces. The system is built around a central configuration system that coordinates the various services and subsystems.

```mermaid
graph TD
    User["User"] -->|interacts with| UI["Streamlit UI"]
    UI -->|configures| Config["ConfigSystem"]
    UI -->|uses| CoreSystems
    
    subgraph "CoreSystems"
        AIVideo["AIVideoGenerator"]
        MixVideo["VideoMixer"]
        MergeVideo["VideoMerger"]
        Publisher["VideoPublisher"]
    end
    
    Config -->|provides settings to| CoreSystems
    Config -->|provides settings to| ServiceComponents
    
    subgraph "ServiceComponents"
        LLMServices["LLMServices"]
        AudioServices["AudioServices"]
        ResourceServices["ResourceServices"]
        CaptioningServices["CaptioningServices"]
    end
    
    AIVideo -->|uses| LLMServices
    AIVideo -->|uses| AudioServices
    AIVideo -->|uses| ResourceServices
    AIVideo -->|uses| CaptioningServices
    
    MixVideo -->|uses| AudioServices
    MixVideo -->|uses| CaptioningServices
    
    MergeVideo -->|uses| AudioServices
    
    Publisher -->|publishes to| ExternalPlatforms["SocialMediaPlatforms"]
    
    CoreSystems -->|outputs| FinalVideos["FinalVideos"]
    FinalVideos -->|uploaded by| Publisher
```

Sources: [main.py:28-53](), [README.md:30-39]()

## Core Components

The MoneyPrinterPlus system consists of four primary core components that handle different aspects of video generation and distribution:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| AI Video Generator | Creates videos using AI-generated content | `VideoService` |
| Video Mixer | Combines multiple video clips with audio | `VideoMixService` |
| Video Merger | Joins video scenes together | `VideoMergeService` |
| Video Publisher | Uploads videos to social media platforms | Various publisher services |

### AI Video Generator

The AI Video Generator is responsible for creating videos from scratch using AI-generated content. It leverages LLM services to generate scripts, audio services for voice-overs, and resource services to obtain relevant video or image content.

```mermaid
sequenceDiagram
    participant User
    participant AIVideoGenerator
    participant LLMService
    participant AudioService
    participant ResourceService
    participant VideoService
    
    User->>AIVideoGenerator: Input topic
    AIVideoGenerator->>LLMService: Generate content
    LLMService-->>AIVideoGenerator: Return script and keywords
    AIVideoGenerator->>AudioService: Generate audio from script
    AudioService-->>AIVideoGenerator: Return audio file
    AIVideoGenerator->>ResourceService: Fetch video resources based on keywords
    ResourceService-->>AIVideoGenerator: Return video clips
    AIVideoGenerator->>VideoService: Process videos with audio
    VideoService-->>AIVideoGenerator: Return final video
    AIVideoGenerator-->>User: Present completed video
```

Sources: [main.py:98-117](), [main.py:292-340]()

### Video Mixer

The Video Mixer enables batch mixing of multiple video clips with corresponding audio tracks. It's designed for creating multiple non-repetitive short videos in bulk.

```mermaid
flowchart TD
    A["Input: Video Segments and Text Files"] --> B["Load Video Files & Generate Audio"]
    B --> C["Match Videos with Audio"]
    C --> D["Normalize Video Files"]
    D --> E["Add Background Music"]
    E --> F["Add Transitions & Effects"]
    F --> G["Generate Subtitles"]
    G --> H["Output: Multiple Unique Videos"]
```

Sources: [main.py:186-206](), [main.py:343-404]()

### Video Merger

The Video Merger component focuses on joining multiple video scenes together, primarily for creating longer-form content from individual scenes.

```mermaid
flowchart LR
    A["Input: Scene Videos"] --> B["Normalize Videos"]
    B --> C["Optional: Add Subtitles"]
    C --> D["Add Background Music"]
    D --> E["Merge into Single Video"]
    E --> F["Output: Cohesive Video"]
```

Sources: [main.py:420-437](), [services/video/merge_service.py]()

### Video Publisher

The Video Publisher component handles automated publishing of videos to various social media platforms using browser automation.

```mermaid
graph TD
    A["Input: Videos & Metadata"] --> B["Select Platforms"]
    B --> C["Configure Browser"]
    C --> D["Automate Upload Process"]
    D --> E["Handle Platform-Specific Forms"]
    E --> F["Submit and Verify"]
    F --> G["Output: Published Videos"]
```

Sources: [README.md:702-756](), [config/config.py:271-279]()

## Service Components

The core components rely on several specialized service components that provide specific functionality.

### Configuration System

The configuration system manages global settings and service provider credentials. It uses YAML files for persistent storage and provides centralized access to configuration values.

```mermaid
graph TD
    A["config.yml"] --> B["ConfigurationLoader"]
    C["config.example.yml"] --> B
    B --> D["my_config"]
    D --> E["Service-Specific Configs"]
    
    subgraph "Service-Specific Configs"
        LLM["LLM Config"]
        Audio["Audio Config"]
        Resource["Resource Config"]
        Video["Video Config"]
        Publishing["Publishing Config"]
    end
    
    F["session.yml"] --> G["SessionStateManager"]
    G --> H["StreamlitSessionState"]
    
    B --> I["ConfigurationValidator"]
```

Sources: [config/config.py:298-375]()

### LLM Services

The LLM Services component provides an abstraction layer for interacting with various LLM providers. It handles content generation for video scripts and keywords.

```mermaid
graph TD
    LLMProvider["get_llm_provider()"] --> LLMService["LLMService"]
    
    subgraph "LLM Implementations"
        OpenAI["MyOpenAIService"]
        Azure["MyAzureService"]
        Kimi["MyKimiService"]
        Baichuan["MyBaichuanService"]
        Qianfan["BaiduQianfanService"]
        Tongyi["MyTongyiService"]
        DeepSeek["MyDeepSeekService"]
        Ollama["OllamaService"]
    end
    
    LLMService --> OpenAI
    LLMService --> Azure
    LLMService --> Kimi
    LLMService --> Baichuan
    LLMService --> Qianfan
    LLMService --> Tongyi
    LLMService --> DeepSeek
    LLMService --> Ollama
    
    LLMService --> ContentGeneration["generate_content()"]
    ContentGeneration --> ScriptGeneration["Topic to Script"]
    ContentGeneration --> KeywordGeneration["Script to Keywords"]
```

Sources: [main.py:42-45](), [services/llm/llm_provider.py]()

### Audio Services

The Audio Services component handles both text-to-speech (TTS) and speech recognition functionality. It supports both cloud providers and local models.

```mermaid
graph TD
    subgraph "Audio Services"
        GetAudioService["get_audio_service()"]
        
        subgraph "Remote TTS Services"
            AzureAudio["AzureAudioService"]
            AliAudio["AliAudioService"]
            TencentAudio["TencentAudioService"]
        end
        
        subgraph "Local TTS Models"
            ChatTTS["ChatTTSAudioService"]
            GPTSoVITS["GPTSoVITSAudioService"]
            CosyVoice["CosyVoiceAudioService"]
        end
        
        subgraph "Speech Recognition"
            FasterWhisper["FasterWhisper"]
            SenseVoice["SenseVoice"]
        end
    end
    
    GetAudioService --> AzureAudio
    GetAudioService --> AliAudio
    GetAudioService --> TencentAudio
    
    AudioType["audio_type"] --> LocalOrRemote["Local or Remote?"]
    LocalOrRemote -->|"Remote"| GetAudioService
    LocalOrRemote -->|"Local"| LocalTTSProvider["local_tts.provider"]
    
    LocalTTSProvider -->|"chatTTS"| ChatTTS
    LocalTTSProvider -->|"GPTSoVITS"| GPTSoVITS
    LocalTTSProvider -->|"CosyVoice"| CosyVoice
```

Sources: [main.py:32-34](), [main.py:88-95](), [main.py:131-146](), [config/config.py:34-58]()

### Resource Services

The Resource Services component retrieves video and image resources for use in generated videos. It supports multiple external APIs and local resources.

```mermaid
graph TD
    ResourceProvider["get_resource_provider()"] --> ResourceType["resource.provider"]
    
    ResourceType -->|"pexels"| Pexels["PexelsService"]
    ResourceType -->|"pixabay"| Pixabay["PixabayService"]
    ResourceType -->|"stableDiffusion"| SD["SDService"]
    
    ResourceProvider --> HandleResource["handle_video_resource()"]
    HandleResource --> Videos["return_videos"]
    
    subgraph "Resource APIs"
        PexelsAPI["Pexels API"]
        PixabayAPI["Pixabay API"]
        LocalDir["Local Directories"]
        SDAPI["Stable Diffusion API"]
    end
    
    Pexels --> PexelsAPI
    Pixabay --> PixabayAPI
    SD --> SDAPI
```

Sources: [main.py:46-48](), [main.py:76-84](), [main.py:264-277]()

### Video Processing

The video processing subsystem handles all operations related to manipulating and combining video content. It relies heavily on FFmpeg for video operations.

```mermaid
graph TD
    subgraph "Video Processing Classes"
        VideoService["VideoService"]
        VideoMixService["VideoMixService"]
        VideoMergeService["VideoMergeService"]
    end
    
    VideoService --> NormalizeVideo["normalize_video()"]
    VideoService --> GenerateVideo["generate_video_with_audio()"]
    
    VideoMixService --> MatchVideos["match_videos_from_dir()"]
    VideoMixService --> VideoService
    
    VideoMergeService --> MergeNormalize["normalize_video()"]
    VideoMergeService --> AddBGM["generate_video_with_bg_music()"]
    
    NormalizeVideo --> FFmpeg["FFmpeg Operations"]
    GenerateVideo --> FFmpeg
    MatchVideos --> FFmpeg
    MergeNormalize --> FFmpeg
    AddBGM --> FFmpeg
    
    FFmpeg --> VideoFormat["Format Conversion"]
    FFmpeg --> TransitionEffects["Add Transition Effects"]
    FFmpeg --> AudioMixing["Audio Mixing"]
    FFmpeg --> Resizing["Video Resizing"]
```

Sources: [main.py:49-50](), [services/video/video_service.py](), [services/video/merge_service.py]()

## Data Flow Pipelines

### AI Video Generation Pipeline

The complete flow for generating a video using AI:

```mermaid
flowchart TD
    A["User Input: Topic"] --> B["LLM Content Generation"]
    B -->|"Generated Script"| C["Text-to-Speech"]
    B -->|"Keywords"| D["Resource Fetching"]
    
    C -->|"Audio File"| E["Audio Processing"]
    D -->|"Video Clips"| F["Video Processing"]
    
    E --> G["Normalize Audio"]
    F --> H["Normalize Videos"]
    
    G --> I["Merge Audio & Video"]
    H --> I
    
    I --> J["Add Background Music"]
    J --> K["Add Transitions"]
    
    subgraph "Optional Subtitle Generation"
        L["Voice Recognition"]
        M["Generate SRT File"]
        N["Burn Subtitles to Video"]
    end
    
    K --> L
    L --> M
    M --> N
    N --> O["Final Video"]
    
    O --> P["Optional: Publish"]
```

Sources: [main.py:292-340]()

### Video Mixing Pipeline

The flow for mixing multiple video clips:

```mermaid
flowchart TD
    A["Input: Scene Directories & Text Files"] --> B["Text-to-Speech for Each Scene"]
    B --> C["Match Video Files with Audio"]
    C --> D["Normalize All Videos"]
    D --> E["Concat Audio Files"]
    E --> F["Process Videos with Transitions"]
    F --> G["Add Background Music"]
    
    subgraph "Optional Subtitle Generation"
        H["Voice Recognition"]
        I["Generate SRT File"]
        J["Burn Subtitles to Video"]
    end
    
    G --> H
    H --> I
    I --> J
    J --> K["Final Mixed Video"]
```

Sources: [main.py:343-404]()

## Interface Between Components

Components in MoneyPrinterPlus interact through well-defined interfaces using file system for data exchange and direct method calls for control flow.

```mermaid
graph TB
    subgraph "User Interface Layer"
        StreamlitUI["Streamlit UI (gui.py)"]
    end
    
    subgraph "Service Management Layer"
        ConfigManager["Configuration Manager"]
        SessionManager["Session State Manager"]
    end
    
    subgraph "Core Service Layer"
        LLMProvider["LLM Provider"]
        AudioProvider["Audio Provider"]
        ResourceProvider["Resource Provider"]
        VideoProcessor["Video Processor"]
    end
    
    subgraph "External Integration Layer"
        ExternalLLM["External LLM APIs"]
        ExternalTTS["External TTS Services"]
        ExternalResources["External Resource APIs"]
        PublishingPlatforms["Publishing Platforms"]
    end
    
    StreamlitUI -->|"configure"| ConfigManager
    StreamlitUI -->|"store state"| SessionManager
    StreamlitUI -->|"call functions"| CoreServiceLayer
    
    ConfigManager -->|"provides configuration"| CoreServiceLayer
    SessionManager -->|"provides state"| CoreServiceLayer
    
    LLMProvider -->|"API calls"| ExternalLLM
    AudioProvider -->|"API calls"| ExternalTTS
    ResourceProvider -->|"API calls"| ExternalResources
    VideoProcessor -->|"file output"| FinalVideos["Final Videos"]
    
    FinalVideos -->|"input for"| PublisherService["Publisher Service"]
    PublisherService -->|"browser automation"| PublishingPlatforms
```

Sources: [main.py:24-53](), [config/config.py:298-356]()

## Technical Implementation 

### Code Organization

The MoneyPrinterPlus codebase is organized into the following key directories:

| Directory | Purpose |
|-----------|---------|
| `config/` | Configuration system and settings |
| `services/` | Core functionality implementations |
| `services/llm/` | Large language model integrations |
| `services/audio/` | TTS and speech recognition services |
| `services/resource/` | Video and image resource services |
| `services/video/` | Video processing and manipulation |
| `services/hunjian/` | Video mixing functionality |
| `services/captioning/` | Subtitle generation and handling |
| `tools/` | Utility functions and helpers |
| `pages/` | Streamlit UI page implementations |

### Configuration System

The configuration system uses a hierarchical structure stored in YAML files:

1. `config.example.yml` - Template configuration file
2. `config.yml` - User-specific configuration file
3. `session.yml` - Persistent session state storage

When the application starts, it loads `config.yml` (copying from `config.example.yml` if it doesn't exist), which contains settings for all service providers and components.

```mermaid
sequenceDiagram
    participant App as Application
    participant Config as ConfigSystem
    participant YAMLFile as YAML Files
    
    App->>Config: load_config()
    Config->>YAMLFile: Check if config.yml exists
    alt config.yml doesn't exist
        Config->>YAMLFile: Copy from config.example.yml
    end
    Config->>YAMLFile: Read config.yml
    YAMLFile-->>Config: Return config data
    Config-->>App: Return my_config dictionary
    
    App->>Config: load_session_state_from_yaml()
    Config->>YAMLFile: Read session.yml
    YAMLFile-->>Config: Return session data
    Config-->>App: Update session_state
```

Sources: [config/config.py:335-356](), [config/config.py:298-333]()

## Extensibility and Integration Points

MoneyPrinterPlus is designed to be extensible through well-defined integration points:

1. **LLM Providers**: New LLM providers can be added by implementing the LLMService interface
2. **Audio Services**: Additional TTS providers can be integrated by implementing the AudioService interface
3. **Resource Services**: New video/image sources can be added by implementing the ResourceService interface
4. **Publishing Platforms**: Additional publishing platforms can be supported by implementing platform-specific browser automation

This architecture allows the system to adapt to new APIs and services as they become available.

Sources: [main.py:42-50](), [config/config.py:34-279]()

## Summary

MoneyPrinterPlus uses a modular architecture with clearly defined components to enable automated video generation, mixing, and publishing. The system leverages multiple external services for content generation, text-to-speech, and resource acquisition, integrating them through a unified interface. The architecture is designed for extensibility, allowing new providers and services to be added with minimal changes to the core codebase.

Sources: [README.md:30-39](), [main.py:24-53]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [services/captioning/caption_helper.py](services/captioning/caption_helper.py)
- [services/captioning/captioning_service.py](services/captioning/captioning_service.py)

</details>



This document provides detailed instructions for installing and configuring the MoneyPrinterPlus system. It covers both automated and manual installation methods, environment configuration, and initial setup steps. For information about configuring specific services after installation, see [Configuration System](#4).

## Overview

MoneyPrinterPlus requires several components to function properly, including Python, FFmpeg, and various external service configurations. The installation process involves setting up these requirements, installing dependencies, and preparing the system to run.

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckReq["Check Requirements"]
    CheckReq --> InstallMethod["Choose Installation Method"]
    
    InstallMethod -->|"Automated"| AutoInstall["Run Setup Script"]
    InstallMethod -->|"Manual"| ManualInstall["Manual Installation"]
    
    AutoInstall --> Windows["Windows:\nsetup.bat"]
    AutoInstall --> MacLinux["Mac/Linux:\nbash setup.sh"]
    
    ManualInstall --> InstallDep["Install Dependencies\npip install -r requirements.txt"]
    
    Windows --> ConfigSystem["Configure System"]
    MacLinux --> ConfigSystem
    InstallDep --> ConfigSystem
    
    ConfigSystem --> ConfigResources["Configure Resource APIs"]
    ConfigSystem --> ConfigAudio["Configure Audio Services"]
    ConfigSystem --> ConfigLLM["Configure LLM Services"]
    
    ConfigResources --> RunApp["Run Application"]
    ConfigAudio --> RunApp
    ConfigLLM --> RunApp
    
    RunApp --> Windows2["Windows:\nstart.bat"]
    RunApp --> MacLinux2["Mac/Linux:\nbash start.sh"]
    RunApp --> Manual2["Manual:\nstreamlit run gui.py"]
    
    Windows2 --> End["Installation Complete"]
    MacLinux2 --> End
    Manual2 --> End
```

Sources: [README.md:242-252](), [README.md:255-283]()

## System Requirements

Before installing MoneyPrinterPlus, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Python      | Version 3.10 or 3.11 |
| FFmpeg      | Version 6.1.1+ |
| Windows     | VC Redistributable |
| Storage     | Minimum 2GB free space |
| Internet    | Required for resource fetching and API access |
| APIs        | Various service API keys (detailed below) |

### External Dependencies

The system requires these external binaries to be installed:

1. **Python 3.10/3.11**: Download from https://www.python.org/
2. **FFmpeg 6.1.1+**: Download from https://ffmpeg.org/ or a distribution package
3. **Windows Only**: Visual C++ Redistributable

Sources: [README.md:242-252]()

## Installation Methods

MoneyPrinterPlus provides both automated and manual installation options to accommodate different user preferences and system environments.

### Automated Installation

The automated installation method uses scripts to simplify the setup process by handling dependency installation and environment configuration.

#### Windows

1. Download and extract the MoneyPrinterPlus package
2. Install the Visual C++ Redistributable if not already installed
3. Double-click `setup.bat` to install dependencies
4. Double-click `start.bat` to launch the application

```mermaid
flowchart TD
    WindowsStart["Windows Installation"] --> Extract["Extract Package"]
    Extract --> InstallVC["Install VC++ Redistributable"]
    InstallVC --> RunSetup["Double-click setup.bat"]
    RunSetup --> RunStart["Double-click start.bat"]
    RunStart --> OpenBrowser["Open Browser\nat localhost URL"]
```

#### macOS/Linux

1. Download and extract the MoneyPrinterPlus package
2. Open a terminal in the extracted directory
3. Run the setup script: `bash setup.sh`
4. Run the start script: `bash start.sh`

```mermaid
flowchart TD
    LinuxStart["macOS/Linux Installation"] --> Extract["Extract Package"]
    Extract --> OpenTerminal["Open Terminal"]
    OpenTerminal --> RunSetup["Run: bash setup.sh"]
    RunSetup --> RunStart["Run: bash start.sh"]
    RunStart --> OpenBrowser["Open Browser\nat localhost URL"]
```

Sources: [README.md:271-283](), [README.md:292-303]()

### Manual Installation

For users who prefer more control over the installation process or need to troubleshoot specific issues, manual installation is available.

1. Ensure Python 3.10/3.11 is installed and added to PATH
2. Ensure FFmpeg 6.1.1+ is installed and added to PATH
3. Clone or download the MoneyPrinterPlus repository
4. Open a terminal or command prompt in the project directory
5. Install required dependencies:
   ```
   pip install -r requirements.txt
   ```
6. Run the application:
   ```
   streamlit run gui.py
   ```

Sources: [README.md:255-269](), [README.md:287-290]()

## System Components and Dependencies

The following diagram shows the core components of MoneyPrinterPlus and their dependencies. This helps visualize what services need to be configured during setup.

```mermaid
flowchart TD
    StreamlitApp["gui.py: Streamlit App"] --> Config["config.yml"]
    
    StreamlitApp --> AIVideoPage["pages/01_auto_video.py"]
    StreamlitApp --> MixVideoPage["pages/02_mix_video.py"]
    StreamlitApp --> MergeVideoPage["pages/02_merge_video.py"]
    StreamlitApp --> PublishPage["pages/03_auto_publish.py"]
    
    AIVideoPage --> LLMService["LLM Services"]
    AIVideoPage --> ResourceService["Resource Services"]
    AIVideoPage --> TTS["Text-to-Speech Services"]
    AIVideoPage --> VideoService["Video Processing"]
    
    MixVideoPage --> VideoMixService["Video Mix Service"]
    MixVideoPage --> TTS
    
    MergeVideoPage --> VideoMergeService["Video Merge Service"]
    
    PublishPage --> PublisherService["Publisher Service"]
    
    LLMService --> Config
    ResourceService --> Config
    TTS --> Config
    PublisherService --> Config
    
    %% External dependencies
    LLMService -->|"requires"| ExternalLLM["External LLM APIs or Local Models"]
    ResourceService -->|"requires"| ExternalResources["Resource APIs (Pexels, Pixabay)"]
    TTS -->|"requires"| ExternalTTS["TTS Services (Azure, Ali, Tencent)"]
    VideoService -->|"requires"| FFmpeg["FFmpeg"]
    PublisherService -->|"requires"| WebBrowser["Web Browser"]
```

Sources: [README.md:316-379]()

## Configuration Setup

After installation, you need to configure various components of the system to work with external services.

### Resource APIs

MoneyPrinterPlus uses video and image resources from external providers. Configure these in the Basic Configuration section.

Currently supported resource providers:
- **Pexels**: Requires an API key from [www.pexels.com](https://www.pexels.com/)
- **Pixabay**: Requires an API key from [pixabay.com](https://pixabay.com/)

Sources: [README.md:320-331]()

### Audio Services

Text-to-speech and speech recognition features require configuration of cloud services.

Supported providers:
1. **Azure Cognitive Services**:
   - Register for a key at https://speech.microsoft.com/portal
   - New users receive 1 year free service

2. **Aliyun (Alibaba Cloud)**:
   - Activate service at https://nls-portal.console.aliyun.com/overview
   - Enable both speech synthesis and file recognition (rapid version)

3. **Tencent Cloud**:
   - Activate service at https://console.cloud.tencent.com/asr
   - Enable both speech recognition and speech synthesis

Local audio services:
- FasterWhisper
- SenseVoice
- ChatTTS
- GPT-SoVITS

Sources: [README.md:333-356](), [services/captioning/captioning_service.py:24-107]()

### LLM Configuration

The system supports multiple large language models for content generation. Configure these in the LLM section.

Supported providers:
- **Moonshot**: https://platform.moonshot.cn/
- **OpenAI**: https://platform.openai.com/
- **Azure OpenAI**: https://azure.microsoft.com/products/ai-services/openai-service
- **Baidu Qianfan**: https://cloud.baidu.com/doc/WENXINWORKSHOP/s/yloieb01t
- **Baichuan**: https://platform.baichuan-ai.com/
- **Tongyi Qwen**: https://help.aliyun.com/document_detail/611472.html
- **DeepSeek**: https://www.deepseek.com/
- **Local Ollama**: For local model deployment

Sources: [README.md:361-380]()

## First Run

After completing the installation and configuration process, you can start the application:

### Windows

Double-click `start.bat` to launch the application.

### macOS/Linux

Run the following command in the terminal:
```bash
bash start.sh
```

### Manual Start

Run the following command in the terminal:
```bash
streamlit run gui.py
```

The application will open in your default web browser at a local address (typically http://localhost:8501).

You should see the basic configuration interface first, where you'll need to configure your API keys and service settings.

```mermaid
flowchart LR
    Start[("Launch App")] --> FirstConfig["First-Time Configuration"]
    
    FirstConfig --> ConfigResource["Configure Resource APIs"]
    ConfigResource --> ConfigAudio["Configure Audio Services"]
    ConfigAudio --> ConfigLLM["Configure LLM Services"]
    
    ConfigLLM --> SaveConfig["Save Configuration"]
    SaveConfig --> Ready["System Ready"]
    
    Ready --> AIVideo["Use AI Video Generator"]
    Ready --> VideoMix["Use Video Mixer"]
    Ready --> VideoMerge["Use Video Merger"]  
    Ready --> VideoPublish["Use Video Publisher"]
```

Sources: [README.md:306-315]()

## Directory Structure

Understanding the key directories in the MoneyPrinterPlus system helps with using and maintaining your installation:

| Directory      | Purpose                                      |
|----------------|----------------------------------------------|
| `/config`      | Contains configuration files                 |
| `/fonts`       | Font files for subtitles                     |
| `/bgmusic`     | Background music files                       |
| `/temp`        | Temporary files created during processing    |
| `/final`       | Final output videos                          |
| `/services`    | Core service implementation code             |
| `/pages`       | UI pages for different functions             |
| `/tools`       | Utility functions and helper tools           |

Sources: [README.md:584-586](), [.gitignore:1-24]()

## Browser Integration for Video Publishing

To use the video publishing features, you'll need to configure browser integration:

### Chrome Setup

1. Download and install Chrome browser
2. Download ChromeDriver matching your Chrome version from the [official site](https://googlechromelabs.github.io/chrome-for-testing/)
3. Start Chrome in debug mode:
   - **Windows**: Add `--remote-debugging-port=9222` to your Chrome shortcut target
   - **macOS**: Run `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9222`

### Firefox Setup

1. Download and install Firefox browser
2. Download geckodriver matching your Firefox version from [GitHub](https://github.com/mozilla/geckodriver/releases)
3. Start Firefox in debug mode:
   - Add `-marionette -start-debugger-server 2828` to the Firefox launch command

Sources: [README.md:603-673]()

## Troubleshooting Common Installation Issues

### FFmpeg Not Found

Make sure FFmpeg is installed and added to your system PATH.

**Windows Fix:** 
1. Download FFmpeg from the official website
2. Extract to a directory (e.g., C:\ffmpeg)
3. Add to PATH: System Properties → Environment Variables → Path → Edit → Add C:\ffmpeg\bin

**Linux/macOS Fix:**
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS with Homebrew
brew install ffmpeg
```

### Python Dependencies Installation Errors

If you encounter errors during pip installation:

1. Ensure you're using Python 3.10 or 3.11
2. Try installing dependencies one by one:
   ```bash
   pip install streamlit==1.34.0
   pip install langchain==0.1.20
   # Continue with other packages
   ```
3. For Windows: Ensure Visual C++ Redistributable is installed

### Configuration File Issues

If you experience configuration errors:
1. Check if `config.yml` exists in the config directory
2. If not, run the application to create default configuration
3. Verify file permissions allow read/write access

Sources: [README.md:779-784]()

## Next Steps

Once you've completed the installation and setup process, you're ready to use the MoneyPrinterPlus system. For information on how to configure and customize the system, see [Configuration System](#4). To learn about using the Streamlit-based user interface, see [User Interface](#5).

For specific functionality, refer to these sections:
- [AI Video Generation](#6.1)
- [Video Mixing](#6.2)
- [Video Merging](#6.3)
- [Automatic Video Publishing](#6.4)

---

# Page: Configuration System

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

# Page: User Interface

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

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



MoneyPrinterPlus provides a comprehensive set of core functionalities for generating, processing, and publishing videos using AI-driven technologies. This document outlines the primary capabilities of the system and the underlying technical implementation of each core function.

For installation instructions, see [Installation and Setup](#3). For configuration details, see [Configuration System](#4).

## Overview of Core Functions

MoneyPrinterPlus includes four core functional areas:

1. **AI Video Generation** - Creates videos using AI-generated content, resources from APIs, and audio narration
2. **Video Mixing** - Combines multiple video clips with audio to create diverse content
3. **Video Merging** - Joins video scenes together into a unified presentation
4. **Automatic Video Publishing** - Uploads completed videos to social media platforms

These core functions operate within a unified workflow that transforms user prompts into publishable video content.

```mermaid
flowchart TD
    User(["User"]) -->|"Provides input"| Input["Topic/Keywords"]
    
    subgraph "Core Functions"
        Input --> AIVG["AI Video Generation"]
        Input --> VideoMix["Video Mixing"]
        Input --> VideoMerge["Video Merging"]
        
        AIVG --> Publish["Video Publishing"]
        VideoMix --> Publish
        VideoMerge --> Publish
    end
    
    Publish --> Platforms["Social Media Platforms"]
```

Sources: [main.py:91-437](), [README.md:32-36]()

## AI Video Generation

The AI Video Generation function transforms textual topics into complete videos by orchestrating multiple services:

1. Content generation using Large Language Models (LLMs)
2. Video resource acquisition from providers like Pexels and Pixabay
3. Audio narration using text-to-speech services
4. Video processing including normalization and effects
5. Subtitle generation and overlay

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant LLMService as "LLM Service"
    participant AudioService as "Audio Service"
    participant ResourceService as "Resource Service"
    participant VideoService as "Video Service"
    participant CaptioningService as "Captioning Service"

    User->>LLMService: Generate content with topic
    LLMService->>LLMService: Generate video keyword
    LLMService-->>User: Return video script and keywords
    
    User->>AudioService: Generate audio from script
    AudioService-->>User: Return audio file
    
    User->>ResourceService: Fetch resources using keywords
    ResourceService-->>User: Return videos/images
    
    User->>CaptioningService: Generate subtitles
    CaptioningService-->>User: Return SRT file
    
    User->>VideoService: Process and combine elements
    VideoService->>VideoService: Normalize videos
    VideoService->>VideoService: Generate video with audio
    VideoService->>VideoService: Add subtitles (if enabled)
    VideoService-->>User: Return final video
```

The core implementation is found in the `main_generate_ai_video()` function which orchestrates the entire pipeline.

Sources: [main.py:292-341](), [README.md:142-152]()

## Video Mixing Functionality

The Video Mixing function enables batch creation of videos by combining multiple video segments with corresponding audio narrations. This is particularly useful for creating variations on a theme or producing a large number of similar videos with different content.

### Implementation Flow

```mermaid
flowchart TD
    subgraph "Video Mixing Process"
        Init["Initialize Mix Service"]
        DirConfig["Configure Video Segment Directories"]
        ScriptConfig["Configure Script Text Files"]
        AudioGen["Generate Audio for Each Segment"]
        
        Init --> DirConfig
        DirConfig --> ScriptConfig
        ScriptConfig --> AudioGen
        
        AudioGen --> MatchVideos["Match Videos to Audio Duration"]
        MatchVideos --> ConcatAudio["Concatenate Audio Files"]
        ConcatAudio --> GenSubtitles["Generate Subtitles"]
        GenSubtitles --> NormalizeVid["Normalize Videos"]
        NormalizeVid --> MergeElements["Merge All Elements"]
        MergeElements --> FinalVideo["Produce Final Video"]
    end
```

The video mixing process combines videos from different directories with audio generated from text scripts, allowing for mass production of unique videos.

Sources: [main.py:343-405](), [README.md:139-145]()

## Video Merging Capability

The Video Merging function focuses on joining separate video scenes together to create a continuous video. Unlike Video Mixing, which combines segment-by-segment with corresponding audio, merging primarily deals with connecting pre-made video scenes.

### Implementation Flow

```mermaid
flowchart TD
    subgraph "Video Merging Process"
        VideoList["Get Video Scene List"]
        Normalize["Normalize Video Scenes"]
        GenerateSubtitles["Generate Subtitles"]
        MergeWithBGM["Merge with Background Music"]
        FinalVideo["Final Video Output"]
        
        VideoList --> Normalize
        Normalize --> GenerateSubtitles
        GenerateSubtitles --> MergeWithBGM
        MergeWithBGM --> FinalVideo
    end
```

The key components involved in video merging are:
- `VideoMergeService` - Handles the merging process
- `merge_get_video_list()` - Retrieves the list of videos to merge
- `merge_generate_subtitle()` - Creates subtitles for merged videos
- `generate_video_with_bg_music()` - Combines videos with background music

Sources: [main.py:420-437](), [README.md:174]()

## Automatic Video Publishing

The Automatic Video Publishing function enables seamless distribution of created videos to various social media platforms, including Douyin (TikTok), Kuaishou, Xiaohongshu, and Bilibili.

While the provided code snippets don't show the complete implementation of the publishing system, the README indicates that this functionality allows users to automatically upload videos to different platforms.

```mermaid
flowchart TD
    subgraph "Video Publishing Process"
        VideoInput["Video Input"]
        ConfigPlatforms["Configure Target Platforms"]
        UploadVideo["Upload to Platforms"]
        
        VideoInput --> ConfigPlatforms
        ConfigPlatforms --> UploadVideo
        
        UploadVideo --> Douyin["Douyin/TikTok"]
        UploadVideo --> Kuaishou["Kuaishou"]
        UploadVideo --> Xiaohongshu["Xiaohongshu"]
        UploadVideo --> Shipinhao["Shipinhao"]
        UploadVideo --> Bilibili["Bilibili"]
    end
```

Publishing functionality uses Selenium-based automation to handle the video upload process to various platforms.

Sources: [README.md:153-159](), [README.md:590-755]()

## Service Components

The core functions of MoneyPrinterPlus are powered by several key service components that handle specific aspects of the video creation and publishing process.

```mermaid
classDiagram
    class LLMServices {
        +generate_content()
    }
    
    class AudioServices {
        +read_with_ssml()
        +save_with_ssml()
        +chat_with_content()
    }
    
    class ResourceServices {
        +handle_video_resource()
    }
    
    class VideoServices {
        +normalize_video()
        +generate_video_with_audio()
    }
    
    class VideoMixServices {
        +match_videos_from_dir()
    }
    
    class VideoMergeServices {
        +normalize_video()
        +generate_video_with_bg_music()
    }
    
    class CaptioningServices {
        +generate_caption()
        +add_subtitles()
    }
    
    LLMServices --> MyOpenAIService
    LLMServices --> MyAzureService
    LLMServices --> MyKimiService
    LLMServices --> BaiduQianfanService
    LLMServices --> MyBaichuanService
    LLMServices --> MyTongyiService
    LLMServices --> MyDeepSeekService
    LLMServices --> OllamaService
    
    AudioServices --> AzureAudioService
    AudioServices --> AliAudioService
    AudioServices --> TencentAudioService
    AudioServices --> ChatTTSAudioService
    AudioServices --> GPTSoVITSAudioService
    AudioServices --> CosyVoiceAudioService
    
    ResourceServices --> PexelsService
    ResourceServices --> PixabayService
    ResourceServices --> SDService
```

These service components are modular and pluggable, allowing for easy extension and replacement of individual functionalities.

Sources: [main.py:28-50](), [README.md:192-212]()

## Technical Implementation

### Content Generation Flow

The core AI video generation process starts with content creation through LLMs:

```mermaid
flowchart TD
    Topic["User Topic Input"] --> LLMProvider["LLM Provider"]
    LLMProvider --> ContentGeneration["Generate Video Content"]
    ContentGeneration --> KeywordGeneration["Generate Keywords"]
    KeywordGeneration --> FinalContent["Final Script and Keywords"]
```

The content generation is implemented in `main_generate_video_content()` which uses the configured LLM provider to generate both the video script and relevant keywords.

Sources: [main.py:98-117]()

### Audio Generation

Audio generation supports both cloud-based and local TTS services:

```mermaid
flowchart TD
    Script["Video Script"] --> CheckAudioType{"Remote or Local?"}
    
    CheckAudioType -->|Remote| RemoteAudio["Cloud TTS Services"]
    CheckAudioType -->|Local| LocalAudio["Local TTS Models"]
    
    RemoteAudio --> Azure["Azure TTS"]
    RemoteAudio --> Ali["Ali Cloud TTS"]
    RemoteAudio --> Tencent["Tencent TTS"]
    
    LocalAudio --> ChatTTS["Chat TTS"]
    LocalAudio --> GPTSoVITS["GPT-SoVITS"]
    LocalAudio --> CosyVoice["Cosy Voice"]
    
    Azure --> AudioFile["Audio WAV File"]
    Ali --> AudioFile
    Tencent --> AudioFile
    ChatTTS --> AudioFile
    GPTSoVITS --> AudioFile
    CosyVoice --> AudioFile
    
    AudioFile --> ExtendAudio["Extend Audio (2 seconds)"]
```

The audio generation is implemented in `main_generate_video_dubbing()` and supports multiple TTS engines based on the configuration.

Sources: [main.py:149-183](), [main.py:209-261]()

### Video Resource Acquisition

Video resources are fetched from external providers:

```mermaid
flowchart TD
    Keywords["Video Keywords"] --> ResourceProvider["Resource Provider"]
    
    ResourceProvider --> Pexels["Pexels Service"]
    ResourceProvider --> Pixabay["Pixabay Service"]
    ResourceProvider --> StableDiffusion["Stable Diffusion Service"]
    
    Pexels --> VideoResources["Video Resources"]
    Pixabay --> VideoResources
    StableDiffusion --> VideoResources
    
    AudioFile["Audio File"] --> GetDuration["Get Audio Duration"]
    GetDuration --> ResourceQuery["Resource Query with Duration"]
    ResourceQuery --> VideoResources
```

Resource acquisition is implemented in `main_get_video_resource()` which uses the configured resource provider to fetch videos based on keywords and required duration.

Sources: [main.py:264-278](), [main.py:75-85]()

### Video Processing

Video processing involves normalization, audio addition, and subtitle overlay:

```mermaid
flowchart TD
    VideoResources["Video Resources"] --> VideoService["Video Service"]
    AudioFile["Audio File"] --> VideoService
    
    VideoService --> NormalizeVideo["Normalize Videos"]
    NormalizeVideo --> GenerateWithAudio["Generate Video with Audio"]
    
    EnableSubtitles{"Subtitles Enabled?"} -->|Yes| AddSubtitles["Add Subtitles"]
    EnableSubtitles -->|No| FinalVideo["Final Video"]
    
    GenerateWithAudio --> EnableSubtitles
    AddSubtitles --> FinalVideo
```

The video processing pipeline is implemented across multiple functions that handle normalization, adding audio, and optionally adding subtitles.

Sources: [main.py:292-341](), [main.py:50]()

## Integration with External Services

MoneyPrinterPlus integrates with numerous external services to provide its functionality:

| Service Type | Providers | Purpose |
|--------------|-----------|---------|
| LLM Services | OpenAI, Azure, Kimi, Baidu Qianfan, Baichuan, Tongyi Qwen, DeepSeek, Ollama | Content generation |
| TTS Services | Azure, Ali Cloud, Tencent, ChatTTS, GPT-SoVITS, CosyVoice | Audio narration |
| Resource Services | Pexels, Pixabay, Stable Diffusion | Video and image acquisition |
| Publishing Platforms | Douyin, Kuaishou, Xiaohongshu, Shipinhao, Bilibili | Video distribution |

The system uses abstraction layers to make these services pluggable, allowing for easy addition of new providers or platforms.

Sources: [main.py:28-50](), [README.md:192-212]()

## Summary

The core functions of MoneyPrinterPlus provide a comprehensive pipeline for generating, processing, and publishing videos. By leveraging AI technologies, resource providers, and publishing platforms, the system enables users to create and distribute video content at scale with minimal manual intervention.

Each core function - AI video generation, video mixing, video merging, and automatic publishing - addresses a different aspect of the video creation and distribution process, while working together to form a complete end-to-end solution.

For detailed information about each specific core function, please refer to:
- [AI Video Generation](#6.1)
- [Video Mixing](#6.2)
- [Video Merging](#6.3)
- [Automatic Video Publishing](#6.4)

---

# Page: AI Video Generation

# AI Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [pages/01_auto_video.py](pages/01_auto_video.py)
- [services/llm/llm_provider.py](services/llm/llm_provider.py)
- [services/llm/llm_service.py](services/llm/llm_service.py)
- [services/resource/pexels_service.py](services/resource/pexels_service.py)
- [services/resource/pixabay_service.py](services/resource/pixabay_service.py)
- [services/sd/sd_service.py](services/sd/sd_service.py)
- [services/video/video_service.py](services/video/video_service.py)

</details>



## Purpose and Scope

This document covers the AI Video Generation component of MoneyPrinterPlus, which automatically produces complete videos using AI-powered content creation, resource selection, and video processing. This system enables users to generate short-form videos by simply providing a topic or keyword.

The AI Video Generation system is distinct from other video generation components in MoneyPrinterPlus:
- For combining multiple separately narrated clips, see [Video Mixing](#6.2)
- For joining predefined video scenes together, see [Video Merging](#6.3)
- For uploading videos to platforms, see [Automatic Video Publishing](#6.4)

## System Overview

The AI Video Generation system creates videos through a multi-stage pipeline that transforms a user-provided topic into a complete video with synchronized audio and visual elements.

```mermaid
flowchart TD
    subgraph "User Input"
        Topic["User Topic Input"]
    end

    subgraph "Content Generation"
        LLM["LLM Content Generation"]
        Keywords["Keyword Extraction"]
    end

    subgraph "Audio Pipeline"
        TTS["Text-to-Speech"]
        AudioProcessing["Audio Processing"]
    end

    subgraph "Resource Pipeline"
        ResourceProvider["Resource Provider"]
        ResourceFetching["Video/Image Fetching"]
    end

    subgraph "Video Assembly"
        VideoNormalization["Video Normalization"]
        VideoGeneration["Video Generation with Audio"]
        SubtitleGeneration["Optional: Subtitle Generation"]
    end

    Topic --> LLM
    LLM --> Keywords
    LLM --> TTS
    Keywords --> ResourceProvider
    ResourceProvider --> ResourceFetching
    TTS --> AudioProcessing
    ResourceFetching --> VideoNormalization
    AudioProcessing --> VideoGeneration
    VideoNormalization --> VideoGeneration
    VideoGeneration --> SubtitleGeneration
    SubtitleGeneration --> FinalVideo["Final Video"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [main.py:98-116](), [main.py:292-340](), [pages/01_auto_video.py:105-125]()

## Key Components and Workflows

### 1. User Input and Configuration

Users interact with the system through a Streamlit UI, where they can specify:
- Video topic or subject
- Content language
- Video length
- Audio settings
- Resource provider
- Video layout and dimensions
- Subtitles and other visual options

```mermaid
classDiagram
    class UserConfigOptions {
        +String video_subject
        +String video_language
        +String video_length
        +String audio_type
        +String audio_voice
        +String audio_speed
        +String resource_provider
        +String video_layout
        +int video_fps
        +String video_size
        +bool enable_subtitles
    }

    class ResourceProvider {
        <<interface>>
        +handle_video_resource(query, audio_length, per_page, exact_match)
    }

    class PexelsService {
        +API_KEY
        +search_videos(query, orientation, per_page)
        +match_videos(video_data, audio_length, exact_match)
    }

    class PixabayService {
        +API_KEY
        +search_videos(query, width, height, per_page)
        +match_videos(video_data, audio_length, exact_match)
    }

    class SDService {
        +base_url
        +text_2_img(prompt, negative_prompt, width, height, steps, sampler_name, scheduler, cfg_scale, seed)
    }

    ResourceProvider <|-- PexelsService
    ResourceProvider <|-- PixabayService
    ResourceProvider <|-- SDService
```

Sources: [pages/01_auto_video.py:104-125](), [services/resource/pexels_service.py](), [services/resource/pixabay_service.py](), [services/sd/sd_service.py]()

### 2. Content Generation Process

The system uses LLM services to generate video content and extract relevant keywords:

```mermaid
sequenceDiagram
    participant UI as "Streamlit UI"
    participant LLMProvider as "LLM Provider"
    participant LLMService as "MyLLMService"
    
    UI->>LLMProvider: get_llm_provider(provider_name)
    LLMProvider-->>UI: provider_instance
    
    UI->>LLMService: generate_content(topic, topic_prompt_template, language, length)
    LLMService-->>UI: video_content
    
    UI->>LLMService: generate_content(video_content, keyword_prompt_template)
    LLMService-->>UI: keywords
    
    Note over UI,LLMService: Keywords used for resource search
```

Sources: [main.py:98-116](), [services/llm/llm_service.py](), [services/llm/llm_provider.py]()

### 3. Audio Generation

The system converts the generated content into audio using either remote or local text-to-speech services:

#### Remote TTS Options:
- Azure TTS
- Ali TTS
- Tencent TTS

#### Local TTS Options:
- ChatTTS
- GPTSoVITS
- CosyVoice

```mermaid
flowchart TD
    subgraph "Audio Generation"
        Content["Generated Content"]
        
        subgraph "TTS Selection"
            AudioType{"Audio Type?"}
            AudioType -->|"Remote"| RemoteTTS["Remote TTS Services"]
            AudioType -->|"Local"| LocalTTS["Local TTS Services"]
            
            RemoteTTS -->|"Azure"| AzureTTS["AzureAudioService"]
            RemoteTTS -->|"Ali"| AliTTS["AliAudioService"]
            RemoteTTS -->|"Tencent"| TencentTTS["TencentAudioService"]
            
            LocalTTS -->|"ChatTTS"| ChatTTS["ChatTTSAudioService"]
            LocalTTS -->|"GPTSoVITS"| GPTSoVITS["GPTSoVITSAudioService"]
            LocalTTS -->|"CosyVoice"| CosyVoice["CosyVoiceAudioService"]
        end
        
        AudioOutput["Audio File Output"]
    end
    
    Content --> AudioType
    AzureTTS --> AudioOutput
    AliTTS --> AudioOutput
    TencentTTS --> AudioOutput
    ChatTTS --> AudioOutput
    GPTSoVITS --> AudioOutput
    CosyVoice --> AudioOutput
```

Sources: [main.py:149-183](), [pages/01_auto_video.py:158-299]()

### 4. Resource Acquisition

The system fetches video or image resources based on the extracted keywords:

```mermaid
flowchart TD
    subgraph "Resource Acquisition"
        Keywords["Video Keywords"]
        Provider{"Resource Provider"}
        
        Provider -->|"pexels"| Pexels["PexelsService"]
        Provider -->|"pixabay"| Pixabay["PixabayService"]
        Provider -->|"stableDiffusion"| SD["SDService"]
        
        Pexels --> Search1["Search API"]
        Pixabay --> Search2["Search API"]
        SD --> Prompt["Generate SD Prompt"]
        Prompt --> Text2Img["Generate Images"]
        
        Search1 --> Match1["Match Videos"]
        Search2 --> Match2["Match Videos"]
        Text2Img --> Images["Generated Images"]
        
        Match1 --> Download1["Download Videos"]
        Match2 --> Download2["Download Videos"]
        
        Download1 --> Resources["Resource List"]
        Download2 --> Resources
        Images --> Resources
    end
    
    Keywords --> Provider
```

Sources: [main.py:264-277](), [services/resource/pexels_service.py](), [services/resource/pixabay_service.py](), [services/sd/sd_service.py]()

### 5. Video Processing and Generation

The system processes and combines the acquired resources with the generated audio:

```mermaid
flowchart TD
    subgraph "Video Processing"
        VideoList["Video Resources List"]
        AudioFile["Audio File"]
        
        VideoService["VideoService"]
        
        Normalize["normalize_video()"]
        Generate["generate_video_with_audio()"]
        
        subgraph "Normalization"
            ImageToVideo["Convert Images to Video"]
            ResizeVideo["Resize Videos"]
            CropVideo["Crop Videos"]
            AdjustDuration["Adjust Duration"]
        end
        
        subgraph "Generation"
            Concat["Concatenate Videos"]
            AddTransitions["Add Transition Effects"]
            AddAudio["Add Audio Track"]
            AddBackground["Add Background Music"]
        end
        
        Subtitles{"Enable Subtitles?"}
        AddSubtitles["Add Subtitles"]
        
        FinalVideo["Final Video"]
    end
    
    VideoList --> VideoService
    AudioFile --> VideoService
    
    VideoService --> Normalize
    Normalize --> ImageToVideo
    Normalize --> ResizeVideo
    Normalize --> CropVideo
    Normalize --> AdjustDuration
    
    ImageToVideo --> Generate
    ResizeVideo --> Generate
    CropVideo --> Generate
    AdjustDuration --> Generate
    
    Generate --> Concat
    Generate --> AddTransitions
    Generate --> AddAudio
    Generate --> AddBackground
    
    AddBackground --> Subtitles
    Subtitles -->|"Yes"| AddSubtitles
    Subtitles -->|"No"| FinalVideo
    AddSubtitles --> FinalVideo
```

Sources: [main.py:292-340](), [services/video/video_service.py:311-544]()

## Detailed Implementation

### Content Generation

The content generation process uses LLM services to create video content from a user-provided topic:

1. The user inputs a topic and configures language and length settings
2. The system calls the appropriate LLM provider based on configuration
3. The LLM generates detailed content based on the topic
4. Keywords are extracted from the content for resource searching

The system supports multiple LLM providers through a common interface:

| LLM Provider | Implementation Class | Description |
|--------------|----------------------|-------------|
| OpenAI       | MyOpenAIService      | Standard OpenAI API integration |
| Azure OpenAI | MyAzureService       | Azure-hosted OpenAI models |
| Moonshot/Kimi| MyKimiService        | Moonshot AI's models |
| Baidu Qianfan| BaiduQianfanService  | Baidu's AI platform |
| Baichuan     | MyBaichuanService    | Baichuan AI models |
| Tongyi Qwen  | MyTongyiService      | Alibaba's Tongyi models |
| DeepSeek     | MyDeepSeekService    | DeepSeek's AI models |
| Ollama       | OllamaService        | Local Ollama models |

Sources: [main.py:98-116](), [services/llm/llm_service.py](), [services/llm/llm_provider.py]()

### Audio Generation

The system converts the generated content into speech using configurable TTS services:

1. The user selects audio type (remote or local) and voice parameters
2. For remote TTS, the system uses cloud services with various voice options
3. For local TTS, the system uses locally-hosted TTS engines
4. The generated audio is saved as a file for later video assembly

Audio speed can be configured with various presets:

| Speed Setting | Description              | Azure Value | Ali Value | Tencent Value |
|---------------|--------------------------|-------------|-----------|---------------|
| normal        | Normal speaking pace     | 0.00        | 0         | 0             |
| fast          | Slightly faster pace     | 10.00       | 150       | 1             |
| faster        | Much faster pace         | 20.00       | 250       | 1.5           |
| fastest       | Extremely fast pace      | 30.00       | 400       | 2             |
| slow          | Slightly slower pace     | -10.00      | -150      | -1            |
| slower        | Much slower pace         | -20.00      | -250      | -1.5          |
| slowest       | Extremely slow pace      | -30.00      | -400      | -2            |

Sources: [main.py:149-183](), [main.py:209-261](), [pages/01_auto_video.py:158-299]()

### Resource Acquisition

The system fetches video or image resources based on extracted keywords:

1. Based on the configured resource provider, the system makes API calls
2. Resources are selected to match the required duration and dimensions
3. Selected resources are downloaded to a local directory
4. For Stable Diffusion, images are generated based on AI-transformed prompts

The resource providers implement a common interface but have different search and selection mechanics:

```mermaid
classDiagram
    class ResourceService {
        <<abstract>>
        +video_segment_min_length
        +video_segment_max_length
        +width
        +height
        +orientation
        +handle_video_resource(query, audio_length, per_page, exact_match)
    }
    
    class PexelsService {
        +API_KEY
        +search_videos(query, orientation, per_page)
        +match_videos(video_data, audio_length, exact_match)
    }
    
    class PixabayService {
        +API_KEY
        +search_videos(query, width, height, per_page)
        +match_videos(video_data, audio_length, exact_match)
    }
    
    class SDService {
        +base_url
        +sd_get_video_list(video_content)
        +text_2_img(prompt, negative_prompt, width, height, steps, sampler_name, scheduler, cfg_scale, seed)
    }
    
    ResourceService <|-- PexelsService
    ResourceService <|-- PixabayService
    ResourceService <|-- SDService
```

Sources: [main.py:264-277](), [services/resource/pexels_service.py](), [services/resource/pixabay_service.py](), [services/sd/sd_service.py]()

### Video Processing

The video processing stage normalizes and combines resources with audio:

1. The `VideoService` handles normalization of videos and images
2. Images are converted to video segments with configurable duration
3. Videos are resized, cropped, and adjusted to match required dimensions and duration
4. Normalized videos are concatenated with optional transition effects
5. Audio is added to the video
6. Background music can be added with configurable volume

```mermaid
flowchart TD
    subgraph "VideoService"
        Initialize["Initialize with video_list, audio_file"]
        NormalizeVideo["normalize_video()"]
        GenerateVideo["generate_video_with_audio()"]
        
        subgraph "Process Each Resource"
            ProcessImage["Process Images"]
            ProcessVideo["Process Videos"]
            
            ProcessImage --> ConvertToVideo["Convert to video with ffmpeg"]
            
            ProcessVideo --> CheckDuration{"Check Duration"}
            CheckDuration -->|"Too Short"| StretchVideo["Stretch Video"]
            CheckDuration -->|"Too Long"| TrimVideo["Trim Video"]
            CheckDuration -->|"Acceptable"| ResizeVideo["Resize Video"]
        end
        
        subgraph "Final Assembly"
            CreateFileList["Create video file list"]
            ConcatVideos["Concatenate videos with ffmpeg"]
            HandleTransitions["Apply transition effects"]
            AddAudioTrack["Add audio track"]
            AddBackgroundMusic["Add background music"]
        end
    end
    
    Initialize --> NormalizeVideo
    NormalizeVideo --> ProcessImage
    NormalizeVideo --> ProcessVideo
    ConvertToVideo --> ReturnList["Return normalized video list"]
    StretchVideo --> ReturnList
    TrimVideo --> ReturnList
    ResizeVideo --> ReturnList
    
    ReturnList --> GenerateVideo
    GenerateVideo --> CreateFileList
    CreateFileList --> ConcatVideos
    
    ConcatVideos --> TransitionCheck{"Enable transitions?"}
    TransitionCheck -->|"Yes"| HandleTransitions
    TransitionCheck -->|"No"| AddAudioTrack
    HandleTransitions --> AddAudioTrack
    
    AddAudioTrack --> BGMCheck{"Enable background music?"}
    BGMCheck -->|"Yes"| AddBackgroundMusic
    BGMCheck -->|"No"| FinalVideo["Return final video"]
    AddBackgroundMusic --> FinalVideo
```

Sources: [services/video/video_service.py:311-544](), [main.py:292-340]()

### Subtitle Generation

The system can optionally generate and add subtitles to the video:

1. If enabled, the system generates subtitle file in SRT format
2. The subtitle file is created based on the audio content
3. Subtitles are added to the video with configurable font, size, color, and position

Sources: [main.py:280-290](), [main.py:318-339]()

## Configuration Options

The AI Video Generation system offers extensive configuration options through the Streamlit UI:

### Video Content Options
- Video subject/topic input
- Content language selection
- Video length selection (60, 120, 300, or 600 characters)

### Audio Configuration
- Audio provider selection (remote or local)
- Voice selection based on provider
- Speech rate adjustment
- For local TTS, additional options like text refinement, temperature, and seed

### Resource Provider Options
- Pexels, Pixabay, or Stable Diffusion
- For Stable Diffusion, additional parameters like checkpoint, dimensions, seed, etc.

### Video Layout and Properties
- Layout orientation (portrait, landscape, square)
- Frame rate (fps)
- Resolution (e.g., 1080p, 720p, 480p)
- Segment length constraints
- Transition effects and duration

### Subtitle Options
- Enable/disable subtitles
- Font selection and size
- Text color and border
- Position on screen
- Number of lines

Sources: [pages/01_auto_video.py:105-428]()

## Usage Example

The typical workflow for using the AI Video Generation system:

1. Enter a video topic in the "Video Subject" field
2. Select the desired language and length
3. Click "Generate Video Content" to create the script
4. Review and optionally edit the generated content
5. Configure audio settings (provider, voice, speed)
6. Configure video settings (layout, resolution, transitions)
7. Optionally enable and configure subtitles
8. Click "Generate Video Button" to create the video
9. The final video will be displayed in the UI and can be downloaded

Sources: [pages/01_auto_video.py:430-437](), [main.py:292-340]()

## Implementation Details

The AI Video Generation process is implemented in the following key functions:

1. `main_generate_video_content()` - Creates content using LLM
2. `main_generate_video_dubbing()` - Converts content to audio
3. `main_get_video_resource()` - Acquires video resources
4. `main_generate_subtitle()` - Creates subtitle file
5. `main_generate_ai_video()` - Orchestrates the entire process
6. `VideoService.normalize_video()` - Processes video resources
7. `VideoService.generate_video_with_audio()` - Assembles the final video

The system extensively uses FFmpeg for video and audio processing, with various filters and parameters to ensure high-quality output.

Sources: [main.py:98-340](), [services/video/video_service.py:311-544]()

---

# Page: Video Mixing

# Video Mixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/02_mix_video.py](pages/02_mix_video.py)
- [services/hunjian/hunjian_service.py](services/hunjian/hunjian_service.py)
- [services/video/merge_service.py](services/video/merge_service.py)

</details>



## Purpose and Scope

The Video Mixing system in MoneyPrinterPlus enables users to combine multiple video clips and scenes with synchronized audio narration. Unlike the AI Video Generation feature (see [AI Video Generation](#6.1)), which creates videos from AI-generated content, the Video Mixing functionality focuses on combining existing video assets with user-provided narration text. This system is also distinct from Video Merging (see [Video Merging](#6.3)), which is used primarily for joining completed video scenes together.

This document covers the architecture, components, workflow, and configuration options of the Video Mixing system.

Sources: [pages/02_mix_video.py:100-104]()

## System Architecture

The Video Mixing system consists of several interconnected components that work together to produce complete videos from multiple source clips and narration text.

```mermaid
flowchart TD
    User([User]) -->|interacts with| UI["Mix Video UI"]
    
    subgraph "User Interface Components"
        UI --> SceneConfig["Scene Configuration"]
        UI --> AudioConfig["Audio Configuration"]
        UI --> SubtitleConfig["Subtitle Configuration"]
        UI --> VideoConfig["Video Format Configuration"]
        UI --> BGMusicConfig["Background Music Settings"]
    end
    
    subgraph "Core Processing Services"
        HunjianService["HunjianService"]
        VideoMixService["VideoMixService"]
        VideoMergeService["VideoMergeService"]
        AudioService["Audio Services (TTS)"]
    end
    
    SceneConfig -->|scene folders & text| HunjianService
    AudioConfig -->|audio settings| AudioService
    SubtitleConfig -->|subtitle parameters| VideoMergeService
    VideoConfig -->|format & transitions| VideoMergeService
    BGMusicConfig -->|music settings| VideoMergeService
    
    HunjianService -->|video scene list| VideoMixService
    HunjianService -->|scene text| AudioService
    AudioService -->|generated audio| VideoMixService
    VideoMixService -->|processed clips| VideoMergeService
    
    VideoMergeService -->|applies transitions| VideoMergeService
    VideoMergeService -->|adds subtitles| VideoMergeService
    VideoMergeService -->|adds background music| VideoMergeService
    
    VideoMergeService --> FinalVideo[Final Mixed Video]
```

Sources: [pages/02_mix_video.py:104-117](), [services/hunjian/hunjian_service.py:44-67](), [services/video/merge_service.py:151-167]()

## Key Components

### Scene Management

The Video Mixing system allows users to define multiple video scenes, each consisting of:
1. A folder containing video resources
2. A text file containing narration text for the scene

```mermaid
classDiagram
    class "Scene Configuration" {
        +video_scene_folder : String
        +video_scene_text : String
        +scene_number : Integer
    }
    
    class "HunjianService" {
        +get_session_video_scene_text()
        +get_video_scene_text_list()
        +get_audio_and_video_list()
    }
    
    class "VideoMergeService" {
        +normalize_video()
        +generate_video_with_bg_music()
    }
    
    "Scene Configuration" --> "HunjianService" : provides input for
    "HunjianService" --> "VideoMergeService" : provides processed videos for
```

The system supports up to 5 different scenes that can be combined into a single output video. Each scene can have its own video source folder and corresponding narration text file.

Sources: [pages/02_mix_video.py:58-74](), [services/hunjian/hunjian_service.py:44-70]()

### Video Scene Processing

When processing video scenes, the system:
1. Reads the configured scene folders and text files
2. Selects random videos or images from each folder
3. Normalizes all media to the target resolution and frame rate
4. Processes the narration text to generate audio for each scene

```mermaid
sequenceDiagram
    participant U as "User"
    participant UI as "Mix Video UI"
    participant HS as "HunjianService"
    participant VS as "VideoMergeService"
    
    U->>UI: Configure scenes & settings
    UI->>HS: get_session_video_scene_text()
    HS->>HS: get_video_scene_text_list()
    HS->>VS: get_video_scene_video_list()
    VS->>VS: random_video_from_dir()
    VS->>VS: normalize_video()
```

Sources: [services/hunjian/hunjian_service.py:44-66](), [services/video/merge_service.py:114-149]()

### Audio Processing

The Video Mixing system supports multiple audio generation methods:

1. **Remote TTS Services**: Azure, Ali, Tencent
2. **Local TTS Systems**: ChatTTS, GPT-SoVITS, CosyVoice

The audio generation process includes:
- Converting scene text to speech
- Processing audio with specified parameters (voice, speed, etc.)
- Concatenating audio files for multiple scenes

```mermaid
flowchart TD
    SceneText["Scene Text"]-->AudioType{"Audio Type Selection"}
    AudioType-->|"remote"| RemoteTTS["Remote TTS Services"]
    AudioType-->|"local"| LocalTTS["Local TTS Services"]
    
    RemoteTTS-->|"processed audio"| AudioOutput["Audio Output Files"]
    LocalTTS-->|"processed audio"| AudioOutput
    
    subgraph "Remote Services"
        RemoteTTS-->AzureTTS["Azure TTS"]
        RemoteTTS-->AliTTS["Ali TTS"]
        RemoteTTS-->TencentTTS["Tencent TTS"]
    end
    
    subgraph "Local Services"
        LocalTTS-->ChatTTS["ChatTTS"]
        LocalTTS-->GPTSoVITS["GPT-SoVITS"]
        LocalTTS-->CosyVoice["CosyVoice"]
    end
    
    AudioOutput-->AudioConcat["Concatenate Audio Files"]
    AudioConcat-->FinalAudio["Final Audio Track"]
```

Sources: [pages/02_mix_video.py:126-266](), [services/hunjian/hunjian_service.py:72-137]()

### Video Processing and Merging

Once the audio is generated and the video clips are selected, the system processes them through these steps:

1. **Normalization**: Converting all videos to consistent resolution and frame rate
2. **Transition Effects**: Adding visual transitions between video segments
3. **Subtitle Addition**: Adding subtitles based on narration text
4. **Background Music**: Adding and mixing background music with narration audio
5. **Final Output**: Generating the final mixed video file

The `VideoMergeService` handles most of these operations:

```mermaid
classDiagram
    class "VideoMergeService" {
        -video_list : List
        -fps : Integer
        -target_width : Integer
        -target_height : Integer
        -enable_background_music : Boolean
        -background_music : String
        -background_music_volume : Float
        -enable_video_transition_effect : Boolean
        -video_transition_effect_duration : String
        -video_transition_effect_type : String
        -video_transition_effect_value : String
        +normalize_video()
        +generate_video_with_bg_music()
    }
    
    class "Video Processing Flow" {
        +merge_get_video_list()
        +get_video_scene_video_list()
        +random_video_from_dir()
        +merge_generate_subtitle()
    }
    
    "Video Processing Flow" --> "VideoMergeService" : provides input for
```

Sources: [services/video/merge_service.py:151-289]()

## Workflow

The complete Video Mixing workflow follows these steps:

```mermaid
flowchart TD
    Start([Start])-->UserConfig["User Configures Scenes"]
    UserConfig-->SetVisual["Configure Visual Settings<br>(resolution, fps, transitions)"]
    SetVisual-->SetAudio["Configure Audio Settings<br>(TTS provider, voice, speed)"]
    SetAudio-->SetSubtitles["Configure Subtitle Settings<br>(font, size, position)"]
    SetSubtitles-->SetBGM["Configure Background Music"]
    SetBGM-->GenerateVideo["Click 'Generate Video'"]
    
    GenerateVideo-->GetScenes["get_session_video_scene_text()"]
    GetScenes-->ProcessText["get_video_scene_text_list()"]
    ProcessText-->GenerateAudio["get_audio_and_video_list()"]
    GenerateAudio-->SelectVideos["get_video_scene_video_list()"]
    SelectVideos-->NormalizeVideos["normalize_video()"]
    NormalizeVideos-->AddSubtitles["merge_generate_subtitle()"]
    AddSubtitles-->MergeWithTransitions["generate_video_with_bg_music()"]
    MergeWithTransitions-->AddBackgroundMusic["add_background_music()"]
    AddBackgroundMusic-->OutputVideo["Final Mixed Video"]
    OutputVideo-->End([End])
```

Sources: [pages/02_mix_video.py:89-96](), [services/hunjian/hunjian_service.py:44-137](), [services/video/merge_service.py:114-289]()

## Configuration Options

The Video Mixing system provides a comprehensive set of configuration options through its UI:

### Scene Configuration

| Setting | Description | Code Reference |
|---------|-------------|----------------|
| Video Scene Resource | Folder path containing video or image files for each scene | [pages/02_mix_video.py:110-112]() |
| Video Scene Text | Text file containing narration for each scene | [pages/02_mix_video.py:113-115]() |
| Scene Number | Number of scenes to include (up to 5) | [pages/02_mix_video.py:65-74]() |

Sources: [pages/02_mix_video.py:104-123]()

### Audio Configuration

| Setting | Description | Default Value |
|---------|-------------|---------------|
| Audio Type | Remote (cloud) or Local TTS | Based on session state |
| Audio Language | Language for narration | Based on selected provider |
| Audio Voice | Voice model to use | Depends on language selection |
| Audio Speed | Speed of narration | "normal" |
| Advanced TTS Settings | Temperature, top_P, top_K for local models | Provider-specific |

For local TTS providers like ChatTTS, GPT-SoVITS, and CosyVoice, additional configuration options are available:
- Text refinement options
- Voice seed values
- Reference audio capabilities

Sources: [pages/02_mix_video.py:126-266]()

### Video Configuration

| Setting | Description | Options |
|---------|-------------|---------|
| Video Layout | Aspect ratio of output video | Portrait, Landscape, Square |
| Video FPS | Frames per second | 20, 25, 30 |
| Video Size | Resolution of output video | Based on layout (e.g., 1080p, 720p) |
| Segment Length | Min/max length of video segments | 5-30 seconds |
| Transition Effects | Visual transitions between scenes | Fade, Wipe, etc. |

Sources: [pages/02_mix_video.py:300-339]()

### Subtitle Configuration

| Setting | Description | Options |
|---------|-------------|---------|
| Enable Subtitles | Toggle subtitles on/off | Boolean |
| Subtitle Font | Font family for subtitles | Multiple options |
| Subtitle Size | Font size | 4-24 points |
| Subtitle Position | Placement on screen | 9 positions (top/center/bottom, left/center/right) |
| Subtitle Color | Text color | Color picker |
| Subtitle Border | Border color and width | Color picker, 0-4 width |

Sources: [pages/02_mix_video.py:342-387]()

### Background Music Configuration

| Setting | Description | Options |
|---------|-------------|---------|
| Background Music Dir | Directory containing music files | File path |
| Enable Background Music | Toggle background music on/off | Boolean |
| Background Music | Specific music file to use | File selector |
| Background Music Volume | Volume level | 0.0-1.0 |

Sources: [pages/02_mix_video.py:277-298]()

## Usage Example

To generate mixed videos:

1. Configure at least one video scene with a folder path and text file
2. Set up audio configuration (TTS provider, voice, etc.)
3. Configure video settings (resolution, FPS, transitions)
4. Adjust subtitle and background music settings as needed
5. Set the number of videos to generate in the "how many videos do you want" slider
6. Click the "Generate Video" button

The system will process each scene, generate audio narration, normalize videos, add transitions and subtitles, and output the final mixed video.

Sources: [pages/02_mix_video.py:389-395]()

---

# Page: Video Merging

# Video Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/02_merge_video.py](pages/02_merge_video.py)
- [services/hunjian/hunjian_service.py](services/hunjian/hunjian_service.py)
- [services/video/merge_service.py](services/video/merge_service.py)

</details>



## Purpose and Scope

The Video Merging system in MoneyPrinterPlus enables users to combine multiple video scenes into a single cohesive video with smooth transitions, background music, and customizable subtitles. Unlike the Video Mixing functionality (which focuses on mixing multiple video clips with audio, see [Video Mixing](#6.2)), the Video Merging system is designed specifically to join distinct video scenes together, each potentially having its own text/subtitles, to create longer-form narrative content.

## System Architecture Overview

```mermaid
flowchart TD
    User("User") -->|"Configures"| UI["Streamlit UI (02_merge_video.py)"]
    UI -->|"Provides configuration"| MergeService["VideoMergeService"]
    UI -->|"Gets video/text"| HunjianService["hunjian_service"]
    
    subgraph "Video Processing"
        MergeService -->|"Normalizes videos"| Normalize["normalize_video()"]
        MergeService -->|"Merges with transitions"| MergeVideos["generate_video_with_bg_music()"]
        Normalize --> MergeVideos
    end
    
    subgraph "Scene Management"
        HunjianService -->|"Gets scene info"| SceneInfo["get_session_video_scene_text()"]
        HunjianService -->|"Gets scene text"| TextInfo["get_video_scene_text_list()"]
        SceneInfo --> TextInfo
    end
    
    subgraph "External Services"
        MergeVideos -->|"Uses"| FFmpeg["FFmpeg"]
        MergeVideos -->|"Optional"| BGMusic["Background Music"]
        MergeVideos -->|"Optional"| Subtitles["Subtitle Generation"]
    end
    
    SceneInfo -->|"Provides to"| MergeService
    TextInfo -->|"Provides to"| Subtitles
```

Sources: [pages/02_merge_video.py:24-246](), [services/video/merge_service.py:151-289](), [services/hunjian/hunjian_service.py:44-54]()

## User Interface

The Video Merging interface allows users to configure multiple aspects of the merging process:

1. **Scene Configuration**: Define multiple video scenes, each with a source folder and associated text
2. **Background Music**: Enable and configure background music for the merged video
3. **Video Settings**: Configure layout, frame rate, and resolution
4. **Transition Effects**: Add smooth transitions between scenes
5. **Subtitle Options**: Customize font, size, position, and appearance of subtitles

```mermaid
flowchart TD
    UI["Merge Video UI"]
    
    UI --> SceneConfig["Scene Configuration"]
    UI --> BGMusic["Background Music Settings"]
    UI --> VideoConfig["Video Configuration"]
    UI --> TransitionConfig["Transition Effects"]
    UI --> SubtitleConfig["Subtitle Settings"]
    UI --> Generation["Video Generation Controls"]
    
    subgraph "Scene Configuration Components"
        SceneConfig --> Scene1["Scene 1 (Required)"]
        SceneConfig --> Scene2["Scene 2+ (Optional)"]
        Scene1 --> SceneFolder1["Video Scene Resource Folder"]
        Scene1 --> SceneText1["Video Scene Text File"]
        Scene2 --> SceneFolder2["Video Scene Resource Folder"]
        Scene2 --> SceneText2["Video Scene Text File"]
    end
    
    subgraph "Video Configuration Components"
        VideoConfig --> Layout["Layout (Portrait/Landscape/Square)"]
        VideoConfig --> FPS["Frame Rate (20/25/30 fps)"]
        VideoConfig --> Resolution["Resolution (e.g., 1080p, 720p)"]
    end
    
    subgraph "Transition Configuration"
        TransitionConfig --> EffectType["Effect Type (fade, wipe, etc.)"]
        TransitionConfig --> EffectValue["Effect Value (in/out/etc.)"]
        TransitionConfig --> Duration["Effect Duration (seconds)"]
    end
    
    subgraph "Subtitle Configuration"
        SubtitleConfig --> Font["Font Family"]
        SubtitleConfig --> FontSize["Font Size"]
        SubtitleConfig --> Position["Screen Position"]
        SubtitleConfig --> Colors["Text & Border Colors"]
        SubtitleConfig --> BorderWidth["Border Width"]
    end
```

Sources: [pages/02_merge_video.py:97-242]()

## Workflow

The Video Merging process follows a defined workflow:

```mermaid
flowchart TD
    Start(["Start"]) --> ConfigScenes["Configure Video Scenes"]
    ConfigScenes --> ConfigSettings["Configure Video Settings"]
    ConfigSettings --> ConfigSubtitles["Configure Subtitle Options"]
    ConfigSubtitles --> GenerateVideos["Generate Video(s)"]
    
    GenerateVideos --> GetScenes["Get Video Scenes & Text"]
    GetScenes --> NormalizeVideos["Normalize Videos"]
    NormalizeVideos --> AddTransitions["Add Transition Effects"]
    AddTransitions --> MergeVideos["Merge Video Scenes"]
    MergeVideos --> AddSubtitles["Add Subtitles"]
    AddSubtitles --> AddBGMusic["Add Background Music"]
    AddBGMusic --> FinalVideo["Output Final Video"]
    FinalVideo --> End(["End"])
```

Sources: [pages/02_merge_video.py:237-242](), [services/video/merge_service.py:151-289]()

## Key Components

### 1. Scene Management

The system allows users to configure multiple scenes, each with a video resource folder and associated text content. The text can be used to generate subtitles for each scene.

```
Scene 1: Video Resource Folder + Text Content
Scene 2: Video Resource Folder + Text Content
...
Scene N: Video Resource Folder + Text Content
```

The `get_session_video_scene_text()` function in `hunjian_service.py` retrieves the configured scene information from the session state, and the `get_video_scene_text_list()` function processes the text files to extract content for each scene.

Sources: [services/hunjian/hunjian_service.py:44-65]()

### 2. Video Normalization

Before merging, all videos must be normalized to ensure consistent resolution and frame rate. The `normalize_video()` method in `VideoMergeService` handles this process:

- For images, converts them to video clips with the specified duration
- For videos, adjusts resolution, frame rate, and aspect ratio
- Ensures all clips have the same dimensions and technical specifications

The normalization process uses FFmpeg commands to perform these operations efficiently.

Sources: [services/video/merge_service.py:169-239]()

### 3. Video Merging and Transitions

The merging process is handled by the `generate_video_with_bg_music()` method, which:

1. Creates a temporary file listing all normalized video clips
2. Concatenates the clips using FFmpeg
3. Optionally adds transition effects between scenes
4. Adds background music to the final video

Transition effects include fades, wipes, and other visual transitions to create a smooth flow between scenes.

Sources: [services/video/merge_service.py:241-289]()

### 4. Subtitle Generation

For each scene, subtitles can be generated based on the associated text:

1. The system determines the duration of each video clip
2. Creates a subtitle file (SRT format) with the text content
3. Renders the subtitles onto the video with customized appearance settings

The `generate_subtitles()` and `gen_subtitle_file()` functions handle this process.

Sources: [services/video/merge_service.py:55-111]()

## Technical Implementation

### VideoMergeService

The core of the video merging functionality is the `VideoMergeService` class in `merge_service.py`, which provides:

1. **Initialization**: Sets up parameters based on user configuration
   ```python
   def __init__(self, video_list):
       self.video_list = video_list
       self.fps = st.session_state["video_fps"]
       # ...other parameters...
   ```

2. **Video Normalization**: Ensures consistent video properties
   ```python
   def normalize_video(self):
       # Process each media file (image or video)
       # ...
   ```

3. **Video Merging**: Combines normalized clips into a single video
   ```python
   def generate_video_with_bg_music(self):
       # Merge video clips with transitions
       # Add background music
       # ...
   ```

Sources: [services/video/merge_service.py:151-289]()

### Scene and Text Management

The `hunjian_service.py` module handles the organization of video scenes and their associated text:

1. `get_session_video_scene_text()`: Retrieves scene configuration from session state
2. `get_video_scene_text_list()`: Processes text files to extract content
3. `random_video_from_dir()`: Selects a random video from a specified directory

Sources: [services/hunjian/hunjian_service.py:44-115](), [services/video/merge_service.py:124-148]()

## Configuration Options

The Video Merging system offers extensive configuration options:

| Category | Option | Description |
|----------|--------|-------------|
| Scene | Video Scene Resource | Folder containing videos/images for the scene |
| Scene | Video Scene Text | Text file containing descriptions for the scene |
| Background Music | Enable | Toggle to enable/disable background music |
| Background Music | Selection | Choose from available music files |
| Background Music | Volume | Set volume level (0.0-1.0) |
| Video | Layout | Portrait, Landscape, or Square |
| Video | FPS | Frame rate (20, 25, or 30 fps) |
| Video | Size | Resolution (e.g., 1080p, 720p) |
| Transition | Enable | Toggle to enable/disable transitions |
| Transition | Effect Type | Fade, wipe, etc. |
| Transition | Effect Value | In, out, etc. |
| Transition | Duration | Length of transition effect |
| Subtitle | Enable | Toggle to enable/disable subtitles |
| Subtitle | Font | Font family |
| Subtitle | Font Size | Text size |
| Subtitle | Position | Screen position (9 options) |
| Subtitle | Colors | Text and border colors |
| Subtitle | Border Width | Width of text outline |

Sources: [pages/02_merge_video.py:97-234]()

## Usage Examples

### Basic Video Merging

1. Configure at least one video scene with a folder path and text file
2. Set video parameters (layout, fps, resolution)
3. Click "Generate Video" to create a merged video

### Advanced Video Merging

1. Configure multiple scenes (up to 5)
2. Enable transition effects between scenes
3. Add background music
4. Configure custom subtitles
5. Generate the video with all effects

## Integration with Other Components

The Video Merging system integrates with other MoneyPrinterPlus components:

- Uses the Configuration System for storing settings
- Leverages the UI framework for the user interface
- Can use videos generated by the AI Video Generation system
- Can be published using the Auto Publishing system

Sources: [pages/02_merge_video.py:28-31]()

---

# Page: Automatic Video Publishing

# Automatic Video Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pages/03_auto_publish.py](pages/03_auto_publish.py)
- [services/publisher/douyin_publisher.py](services/publisher/douyin_publisher.py)
- [services/publisher/kuaishou_publisher.py](services/publisher/kuaishou_publisher.py)

</details>



## Purpose and Scope

The Automatic Video Publishing feature of MoneyPrinterPlus enables automated distribution of videos to multiple Chinese social media platforms. This module handles the configuration, authentication, and publication process using browser automation. The system supports multiple platforms and provides a unified interface for managing video distribution while handling platform-specific requirements.

This document covers the configuration, operation, and technical architecture of the video publishing system. For information about video generation, see [AI Video Generation](#6.1), and for video editing features, see [Video Mixing](#6.2) and [Video Merging](#6.3).

## System Architecture

### Publishing System Overview

```mermaid
graph TD
    subgraph "Automatic Video Publishing"
        UI["Streamlit UI<br/>(03_auto_publish.py)"]
        Config["Publishing Configuration"]
        PublishManager["publish_video.py"]
        
        UI -->|configures| Config
        UI -->|invokes| PublishManager
        Config -->|used by| PublishManager
        
        PublishManager -->|manages| Publishers
    end
    
    subgraph "Publishers"
        Publishers["Platform Publishers"]
        Douyin["douyin_publisher.py"]
        Kuaishou["kuaishou_publisher.py"]
        Shipinhao["shipinhao_publisher.py"]
        Xiaohongshu["xiaohongshu_publisher.py"]
        Bilibili["bilibili_publisher.py"]
        
        Publishers --> Douyin
        Publishers --> Kuaishou
        Publishers --> Shipinhao
        Publishers --> Xiaohongshu
        Publishers --> Bilibili
    end
    
    subgraph "External Dependencies"
        WebDrivers["Browser WebDrivers<br/>(Chrome/Firefox)"]
        SocialPlatforms["Social Media Platforms"]
    end
    
    Publishers -->|automates| WebDrivers
    WebDrivers -->|interacts with| SocialPlatforms
    
    VideoFiles[("Video Files")] -->|input| PublishManager
    MetadataFiles[("Metadata Files (.txt)")] -->|input| PublishManager
```

Sources: [pages/03_auto_publish.py](), [services/publisher/douyin_publisher.py](), [services/publisher/kuaishou_publisher.py]()

### Publishing Process Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Streamlit UI"
    participant PublishManager as "publish_video.py"
    participant Publishers as "Platform Publishers"
    participant WebDrivers as "WebDrivers"
    participant Platforms as "Social Media Platforms"
    
    User->>UI: Configure publishing settings
    User->>UI: Select video and metadata files
    User->>UI: Click "Test Publish" or "Start Publish"
    
    UI->>PublishManager: start_publish_video() or test_publish_video()
    
    alt Test Mode
        PublishManager->>WebDrivers: Initialize browser
        PublishManager->>WebDrivers: Open platform pages
    else Publish Mode
        PublishManager->>Publishers: publish_file()
        
        loop For each enabled platform
            Publishers->>WebDrivers: Initialize browser
            Publishers->>WebDrivers: Navigate to platform
            Publishers->>WebDrivers: Upload video
            Publishers->>WebDrivers: Set title, content, tags
            Publishers->>WebDrivers: Configure platform-specific settings
            
            alt Auto Publish enabled
                Publishers->>WebDrivers: Click publish button
                WebDrivers->>Platforms: Publish content
            else Manual Review
                WebDrivers->>Platforms: Content ready for manual publishing
            end
        end
    end
```

Sources: [pages/03_auto_publish.py:441-444](), [services/publisher/douyin_publisher.py:134-140](), [services/publisher/kuaishou_publisher.py:151-156]()

## Configuration System

The publishing feature uses a hierarchical configuration system to manage both common settings and platform-specific parameters.

### Driver Configuration

The system supports two browser drivers for automation:

| Driver Type | Description | Configuration |
|-------------|-------------|--------------|
| Chrome | Google Chrome browser | Requires Chrome WebDriver location and debugger address (default: 127.0.0.1:9222) |
| Firefox | Mozilla Firefox browser | Requires GeckoDriver location and debugger address (default: 127.0.0.1:2828) |

Sources: [pages/03_auto_publish.py:276-289]()

### Content Configuration

Users can configure the video and metadata sources:

| Setting | Description |
|---------|-------------|
| Video Content Dir | Directory containing video files and their corresponding metadata |
| Video File | Specific video file to publish |
| Text File | Corresponding metadata file containing title and description |

Sources: [pages/03_auto_publish.py:290-297]()

### Platform Configuration

#### Common Settings

Settings that can be applied across all platforms:

| Setting | Description |
|---------|-------------|
| Auto Publish | Toggle automatic submission vs. preparation for manual submission |
| Title Prefix | Text to prepend to video titles across platforms |
| Collection Name | Collection/playlist to add videos to |
| Tags | Space-separated list of tags to apply to videos |

Sources: [pages/03_auto_publish.py:302-320]()

#### Platform-specific Settings

Each platform has individual configurations:

1. **Douyin**: Title prefix, collection name, tags, enable/disable
2. **Kuaishou**: Title prefix, collection name, tags, domain categories
3. **ShiPinHao**: Title prefix, collection name, tags, original content toggle
4. **Xiaohongshu**: Title prefix, collection name, tags
5. **Bilibili**: Title prefix, collection name, tags, section categories

Sources: [pages/03_auto_publish.py:321-439]()

## Implementation Details

### Platform Publishers

Each social media platform has a dedicated publisher module that handles the specific requirements and UI interactions for that platform.

#### Publisher Common Pattern

```mermaid
classDiagram
    class PublisherBase {
        +publisher(driver, video_file, text_file)
    }
    
    class DouyinPublisher {
        +douyin_publisher(driver, video_file, text_file)
    }
    
    class KuaishouPublisher {
        +kuaishou_publisher(driver, video_file, text_file)
    }
    
    class ShipinhaoPublisher {
        +shipinhao_publisher(driver, video_file, text_file)
    }
    
    class XiaohongshuPublisher {
        +xiaohongshu_publisher(driver, video_file, text_file)
    }
    
    class BilibiliPublisher {
        +bilibili_publisher(driver, video_file, text_file)
    }
    
    PublisherBase <|-- DouyinPublisher
    PublisherBase <|-- KuaishouPublisher
    PublisherBase <|-- ShipinhaoPublisher
    PublisherBase <|-- XiaohongshuPublisher
    PublisherBase <|-- BilibiliPublisher
```

Sources: [services/publisher/douyin_publisher.py:39-146](), [services/publisher/kuaishou_publisher.py:40-157]()

### Publishing Process Implementation

The publishing process follows these general steps for each platform:

1. **Initialize Browser**: Open a new browser tab for the target platform
2. **Upload Video**: Locate the file upload element and submit the video
3. **Set Metadata**:
   - Add title (with optional prefix)
   - Add description/content from text file
   - Add tags according to configuration
   - Select collection if configured
4. **Configure Platform-specific Settings**:
   - Domains/categories (Kuaishou, Bilibili)
   - Privacy settings
   - Original content flag (ShiPinHao)
5. **Publish or Prepare**:
   - If auto-publish is enabled, click the publish button
   - Otherwise, leave the form ready for manual review and submission

Sources: [services/publisher/douyin_publisher.py:39-146](), [services/publisher/kuaishou_publisher.py:40-157]()

## Platform-specific Features

### Douyin

- Character limit: Title is limited to 30 characters
- Supports tags and collections
- Privacy setting: Option to disable saving by other users

Sources: [services/publisher/douyin_publisher.py:71-74](), [services/publisher/douyin_publisher.py:130-133]()

### Kuaishou

- Character limit: Content is truncated to 450 characters
- Tag limit: Maximum of 3 tags allowed
- Domain categorization: Two-level category selection
- Privacy setting: Option to allow saving by other users

Sources: [services/publisher/kuaishou_publisher.py:74-76](), [services/publisher/kuaishou_publisher.py:87-100](), [services/publisher/kuaishou_publisher.py:118-144]()

### ShiPinHao

- Supports original content flag
- Similar metadata configuration to other platforms

Sources: [pages/03_auto_publish.py:372-374]()

### Bilibili

- Section categorization: Two-level section selection
- Similar metadata configuration to other platforms

Sources: [pages/03_auto_publish.py:428-439]()

## Usage

### Testing the Configuration

Before actual publishing, users can test their configuration:

1. Configure all settings in the UI
2. Click "Test Publish" button
3. The system will open browser tabs for all enabled platforms without actually publishing

This allows verification of authentication status and configuration validity.

Sources: [pages/03_auto_publish.py:441-442]()

### Publishing Videos

To publish videos to configured platforms:

1. Ensure all settings are properly configured
2. Verify that video and metadata files are selected
3. Click "Start Publish" button
4. The system will:
   - Process each enabled platform
   - Upload the video
   - Set metadata according to configuration
   - Publish automatically if auto-publish is enabled

Sources: [pages/03_auto_publish.py:443-444]()

## Integration with MoneyPrinterPlus

The Automatic Video Publishing module integrates with the overall MoneyPrinterPlus system as the final step in the content creation and distribution pipeline:

```mermaid
graph LR
    subgraph "Content Creation"
        AVG["AI Video Generator"]
        VMix["Video Mixer"]
        VMerge["Video Merger"]
    end
    
    subgraph "Distribution"
        VP["Video Publisher"]
    end
    
    AVG -->|generated videos| VP
    VMix -->|mixed videos| VP
    VMerge -->|merged videos| VP
    
    VP -->|publishes to| SocialPlatforms["Social Media Platforms"]
```

Sources: [pages/03_auto_publish.py]()

This module completes the content pipeline by automating the distribution of content created through the other components of MoneyPrinterPlus, enabling efficient multi-platform publishing with minimal manual intervention.

---

# Page: Service Components

# Service Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [services/resource/pexels_service.py](services/resource/pexels_service.py)
- [services/resource/pixabay_service.py](services/resource/pixabay_service.py)
- [services/video/video_service.py](services/video/video_service.py)

</details>



This page provides a technical overview of the service components that power the MoneyPrinterPlus platform. These components form the backbone of the system's functionality, enabling content generation, media processing, and publishing capabilities.

This document focuses on the core service architecture and implementations. For information about how these services are used in specific features, refer to the [Core Functions](#6) page.

## Service Architecture Overview

MoneyPrinterPlus is built on a modular service architecture that enables flexible configuration and extensibility. Each service category implements a common interface pattern, allowing for multiple provider implementations while maintaining consistent usage throughout the application.

```mermaid
graph TD
    subgraph "Service Layer"
        LLMServices["LLM Services"]
        ResourceServices["Resource Services"]
        AudioServices["Audio Services"]
        VideoServices["Video Services"]
        PublishingServices["Publishing Services"]
    end
    
    subgraph "Provider Implementations"
        LLMServices --> MyOpenAIService["MyOpenAIService"]
        LLMServices --> MyAzureService["MyAzureService"]
        LLMServices --> MyKimiService["MyKimiService"]
        LLMServices --> MyBaichuanService["MyBaichuanService"]
        LLMServices --> BaiduQianfanService["BaiduQianfanService"]
        LLMServices --> MyTongyiService["MyTongyiService"]
        LLMServices --> MyDeepSeekService["MyDeepSeekService"]
        LLMServices --> OllamaService["OllamaService"]
        
        ResourceServices --> PexelsService["PexelsService"]
        ResourceServices --> PixabayService["PixabayService"]
        ResourceServices --> SDService["SDService"]
        
        AudioServices --> RemoteTTS["Remote TTS"]
        AudioServices --> LocalTTS["Local TTS"]
        
        RemoteTTS --> AzureAudioService["AzureAudioService"]
        RemoteTTS --> AliAudioService["AliAudioService"]
        RemoteTTS --> TencentAudioService["TencentAudioService"]
        
        LocalTTS --> ChatTTSAudioService["ChatTTSAudioService"]
        LocalTTS --> GPTSoVITSAudioService["GPTSoVITSAudioService"]
        LocalTTS --> CosyVoiceAudioService["CosyVoiceAudioService"]
        
        VideoServices --> VideoService["VideoService"]
        VideoServices --> VideoMixService["VideoMixService"]
        VideoServices --> VideoMergeService["VideoMergeService"]
        
        PublishingServices --> DouyinPublisher["DouyinPublisher"]
        PublishingServices --> KuaishouPublisher["KuaishouPublisher"]
        PublishingServices --> ShipinhaoPublisher["ShipinhaoPublisher"]
        PublishingServices --> XiaohongshuPublisher["XiaohongshuPublisher"]
        PublishingServices --> BilibiliPublisher["BilibiliPublisher"]
    end
    
    subgraph "Application Features"
        AIVideoGen["AI Video Generation"] --> LLMServices
        AIVideoGen --> ResourceServices
        AIVideoGen --> AudioServices
        AIVideoGen --> VideoServices
        
        VideoMix["Video Mixing"] --> VideoServices
        VideoMix --> AudioServices
        
        VideoMerge["Video Merging"] --> VideoServices
        VideoMerge --> AudioServices
        
        AutoPublish["Auto Publishing"] --> PublishingServices
    end
```

Sources: [main.py:28-51]()

## Provider Selection Mechanism

The system uses a factory pattern to instantiate the appropriate service implementation based on configuration settings. This approach allows for easy switching between different service providers without modifying application code.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "Configuration System"
    participant Factory as "Service Factory Methods"
    participant Service as "Service Implementation"
    
    App->>Config: Read configured provider
    Config-->>App: Return provider name
    App->>Factory: get_[service]_provider(provider_name)
    Factory->>Service: Instantiate appropriate service
    Service-->>Factory: Return service instance
    Factory-->>App: Return service instance
    App->>Service: Use service through common interface
```

Sources: [main.py:76-84](), [main.py:88-95](), [main.py:106-108]()

## LLM Services

LLM (Large Language Model) services provide text generation capabilities for creating video scripts and extracting keywords.

### Implementation

The system supports multiple LLM providers through a common interface. The factory function `get_llm_provider()` instantiates the appropriate implementation based on configuration.

```mermaid
classDiagram
    class LLMProvider {
        <<interface>>
        +generate_content(topic, prompt_template, language, length)
        +topic_prompt_template
        +keyword_prompt_template
    }
    
    LLMProvider <|-- MyOpenAIService
    LLMProvider <|-- MyAzureService
    LLMProvider <|-- MyKimiService
    LLMProvider <|-- MyBaichuanService
    LLMProvider <|-- BaiduQianfanService
    LLMProvider <|-- MyTongyiService
    LLMProvider <|-- MyDeepSeekService
    LLMProvider <|-- OllamaService
    
    class MyOpenAIService {
        +generate_content()
    }
    
    class MyAzureService {
        +generate_content()
    }
```

Sources: [main.py:37-45](), [main.py:106-114]()

### Usage

The LLM services are primarily used for two tasks:
1. Generating video script content based on a topic
2. Extracting relevant keywords from the generated content for resource searching

```
llm_service = get_llm_provider(llm_provider)
video_content = llm_service.generate_content(topic, 
                                           llm_service.topic_prompt_template,
                                           video_language,
                                           video_length)
video_keyword = llm_service.generate_content(video_content,
                                           prompt_template=llm_service.keyword_prompt_template)
```

Sources: [main.py:106-114]()

## Resource Services

Resource services handle the acquisition of visual media (videos and images) used in content creation.

### Implementation

The system implements a common `ResourceService` interface with provider-specific implementations for Pexels, Pixabay, and Stable Diffusion.

```mermaid
classDiagram
    class ResourceService {
        <<interface>>
        +handle_video_resource(query, audio_length, per_page, exact_match)
        #match_videos(video_data, audio_length, exact_match)
        #search_videos(query, ...)
    }
    
    ResourceService <|-- PexelsService
    ResourceService <|-- PixabayService
    ResourceService <|-- SDService
    
    class PexelsService {
        -API_KEY
        +handle_video_resource()
        #match_videos()
        #search_videos()
    }
    
    class PixabayService {
        -API_KEY
        +handle_video_resource()
        #match_videos()
        #search_videos()
    }
    
    class SDService {
        +handle_video_resource()
        +sd_get_video_list()
    }
```

Sources: [services/resource/pexels_service.py:62-154](), [services/resource/pixabay_service.py:58-153](), [main.py:76-84]()

### Media Selection Process

The resource services follow a common workflow for selecting appropriate media:

1. Search for media using keywords derived from the video content
2. Filter results based on resolution, orientation, and duration requirements
3. Download selected media to local storage
4. Return a list of local file paths and total duration

```mermaid
flowchart TD
    Start["Start Resource Selection"] --> GetKeywords["Get Keywords from LLM"]
    GetKeywords --> SearchAPI["Search API with Keywords"]
    SearchAPI --> FilterResults["Filter by Resolution & Duration"]
    FilterResults --> CheckLength{"Enough Media?"}
    CheckLength -- No --> SearchMore["Search with Alternative Keywords"]
    SearchMore --> SearchAPI
    CheckLength -- Yes --> DownloadMedia["Download Media Files"]
    DownloadMedia --> ReturnPaths["Return Local File Paths"]
```

Sources: [services/resource/pexels_service.py:138-154](), [services/resource/pixabay_service.py:133-153](), [main.py:264-277]()

## Audio Services

Audio services provide text-to-speech capabilities for generating voiceovers.

### Implementation

The system supports both remote cloud-based TTS services and local TTS engines through a common interface pattern.

```mermaid
classDiagram
    class AudioService {
        <<interface>>
        +read_with_content(content)
        +read_with_ssml(content, voice, rate)
        +save_with_ssml(content, output_file, voice, rate)
        +chat_with_content(content, output_file)
    }
    
    AudioService <|-- RemoteTTSService
    AudioService <|-- LocalTTSService
    
    RemoteTTSService <|-- AzureAudioService
    RemoteTTSService <|-- AliAudioService
    RemoteTTSService <|-- TencentAudioService
    
    LocalTTSService <|-- ChatTTSAudioService
    LocalTTSService <|-- GPTSoVITSAudioService
    LocalTTSService <|-- CosyVoiceAudioService
```

Sources: [main.py:29-34](), [main.py:88-95](), [main.py:172-179]()

### Speech Generation

The audio services are used in two main ways:

1. **Remote TTS**: Cloud-based TTS services with various voices and languages
   ```
   audio_service = get_audio_service()
   audio_voice = get_must_session_option("audio_voice", "请先设置配音语音")
   audio_rate = get_audio_rate()
   audio_service.save_with_ssml(video_content, audio_output_file, audio_voice, audio_rate)
   ```

2. **Local TTS**: Locally-hosted TTS engines
   ```
   audio_service = ChatTTSAudioService() # or other local TTS
   audio_service.chat_with_content(video_content, audio_output_file)
   ```

Sources: [main.py:149-180]()

## Video Processing Services

Video processing services handle the transformation, combination, and enhancement of video content.

### Implementation

The system provides three main video service classes:

1. `VideoService`: Core video processing operations
2. `VideoMixService`: Combining multiple videos with audio
3. `VideoMergeService`: Joining multiple video scenes together

```mermaid
classDiagram
    class VideoService {
        -video_list
        -audio_file
        -fps
        -target_width
        -target_height
        +normalize_video()
        +generate_video_with_audio()
    }
    
    class VideoMixService {
        -fps
        -segment_min_length
        -segment_max_length
        -target_width
        -target_height
        +match_videos_from_dir(video_dir, audio_file, is_head)
    }
    
    class VideoMergeService {
        +normalize_video()
        +generate_video_with_bg_music()
    }
```

Sources: [services/video/video_service.py:229-308](), [services/video/video_service.py:311-543](), [main.py:49-50]()

### Key Video Processing Operations

The video services provide several critical operations:

1. **Video Normalization**: Standardizing resolution, framerate, and duration
   ```
   video_service = VideoService(video_list, audio_file)
   video_service.normalize_video()
   ```

2. **Video Generation with Audio**: Combining video with voiceover audio
   ```
   video_file = video_service.generate_video_with_audio()
   ```

3. **Video Mixing**: Matching videos from a directory to fit audio duration
   ```
   video_mix_service = VideoMixService()
   matching_videos, total_length = video_mix_service.match_videos_from_dir(video_dir, audio_file, is_head)
   ```

4. **Adding Effects**: Adding background music and transition effects
   ```
   if enable_background_music:
       add_background_music(merge_video, background_music, background_music_volume)
   ```

Sources: [services/video/video_service.py:334-490](), [services/video/video_service.py:492-543](), [main.py:291-339]()

## Service Integration and Workflow

The service components work together in a sequential workflow to generate complete videos.

```mermaid
flowchart TD
    subgraph "Content Generation"
        LLM["LLM Service"] --> GenerateScript["Generate Video Script"]
        GenerateScript --> ExtractKeywords["Extract Search Keywords"]
    end
    
    subgraph "Media Acquisition"
        ExtractKeywords --> ResourceSearch["Resource Service Search"]
        ResourceSearch --> DownloadMedia["Download Media Files"]
    end
    
    subgraph "Audio Creation"
        GenerateScript --> TTSService["TTS Service"]
        TTSService --> GenerateAudio["Generate Audio File"]
    end
    
    subgraph "Video Processing"
        DownloadMedia --> VideoNormalization["Video Normalization"]
        GenerateAudio --> VideoWithAudio["Generate Video with Audio"]
        VideoWithAudio --> AddEffects["Add Effects & Music"]
        AddEffects --> GenerateSubtitles["Generate Subtitles"]
    end
    
    GenerateSubtitles --> FinalVideo["Final Video"]
```

Sources: [main.py:292-340](), [main.py:343-404](), [main.py:420-437]()

## Service Component Connections

The following diagram illustrates how the different service components connect and interact with each other in the complete system workflow:

```mermaid
graph TD
    subgraph "User Interface"
        StreamlitUI["Streamlit UI"] --> Configurator["Configuration Interface"]
        StreamlitUI --> AIVideoPage["Auto Video Page"]
        StreamlitUI --> VideoMixPage["Video Mix Page"]
        StreamlitUI --> VideoMergePage["Video Merge Page"]
        StreamlitUI --> PublishPage["Auto Publish Page"]
    end
    
    subgraph "Service Components"
        LLMServices["LLM Services"]
        ResourceServices["Resource Services"]
        AudioServices["Audio Services"]
        VideoServices["Video Services"]
        PublishingServices["Publishing Services"]
    end
    
    AIVideoPage --> LLMServices
    LLMServices --> ResourceServices
    ResourceServices --> VideoServices
    
    AIVideoPage --> AudioServices
    AudioServices --> VideoServices
    
    VideoMixPage --> AudioServices
    VideoMixPage --> VideoServices
    
    VideoMergePage --> VideoServices
    
    VideoServices --> CaptioningServices["Captioning Services"]
    
    VideoServices --> PublishingServices
    PublishPage --> PublishingServices
    
    Configurator --> LLMServices
    Configurator --> ResourceServices
    Configurator --> AudioServices
    Configurator --> VideoServices
    Configurator --> PublishingServices
```

Sources: [main.py:98-116](), [main.py:149-180](), [main.py:264-277](), [main.py:291-340]()

## Configuration and Initialization

Each service component is initialized based on configuration settings from the `my_config` object. Service selection and initialization follow a factory pattern implemented through functions like:

- `get_llm_provider()`: Selects and instantiates the LLM service
- `get_resource_provider()`: Selects and instantiates the resource service
- `get_audio_service()`: Selects and instantiates the audio service

This design allows for easy swapping of service implementations without modifying the core application logic.

Sources: [main.py:76-84](), [main.py:88-95](), [main.py:106-108]()

## Summary

The service components of MoneyPrinterPlus provide a flexible, modular architecture that enables AI-powered video generation, mixing, merging, and publishing. By implementing common interfaces for each service category and using a factory pattern for instantiation, the system can easily adapt to different provider implementations and configuration settings.

Each service component focuses on a specific aspect of the video creation process, from content generation with LLMs to resource acquisition, audio synthesis, video processing, and publishing. Together, these components form a comprehensive platform for automated video content creation.

---

# Page: LLM Services

# LLM Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/llm/kimi_service.py](services/llm/kimi_service.py)
- [services/llm/llm_provider.py](services/llm/llm_provider.py)
- [services/llm/llm_service.py](services/llm/llm_service.py)
- [services/sd/sd_service.py](services/sd/sd_service.py)

</details>



## Purpose and Scope

This document details the LLM (Large Language Model) Services component of MoneyPrinterPlus. The LLM Services provide content generation capabilities used throughout the system, particularly for creating video scripts, generating keywords, and producing image prompts. For information about resource acquisition and management, see [Resource Services](#7.3). For audio processing capabilities, see [Audio Processing](#7.2).

## Overview

MoneyPrinterPlus integrates with multiple LLM providers through a unified abstraction layer, allowing the system to leverage various language models while maintaining a consistent interface. This design enables users to easily switch between different LLM providers based on their preferences, availability, or specific use cases.

```mermaid
graph TD
    Client["Client Code"] -->|uses| Factory["get_llm_provider()"]
    Factory -->|creates| Service["MyLLMService (Abstract)"]
    
    Service -->|implements| OpenAI["MyOpenAIService"]
    Service -->|implements| Azure["MyAzureService"]
    Service -->|implements| Kimi["MyKimiService"]
    Service -->|implements| Baichuan["MyBaichuanService"]
    Service -->|implements| Qianfan["BaiduQianfanService"]
    Service -->|implements| Tongyi["MyTongyiService"]
    Service -->|implements| DeepSeek["MyDeepSeekService"]
    Service -->|implements| Ollama["OllamaService"]
    
    OpenAI -->|uses| OpenAIAPI["OpenAI API"]
    Azure -->|uses| AzureAPI["Azure OpenAI API"]
    Kimi -->|uses| KimiAPI["Moonshot API"]
    Baichuan -->|uses| BaichuanAPI["Baichuan API"]
    Qianfan -->|uses| QianfanAPI["Baidu Qianfan API"]
    Tongyi -->|uses| TongyiAPI["Tongyi API"]
    DeepSeek -->|uses| DeepSeekAPI["DeepSeek API"]
    Ollama -->|uses| OllamaAPI["Ollama Local API"]
```

Sources: [services/llm/llm_provider.py:1-50](), [services/llm/llm_service.py:1-80]()

## Architecture

The LLM Services architecture consists of:

1. **Abstract Base Class** (`MyLLMService`): Defines the interface and common functionality for all LLM service implementations
2. **Provider Factory** (`get_llm_provider`): Creates the appropriate LLM service implementation based on configuration
3. **Service Implementations**: Concrete implementations for different LLM providers
4. **Prompt Templates**: Predefined prompts for different content generation tasks

```mermaid
flowchart TD
    subgraph "Client Components"
        AIVideo["AI Video Generator"]
        SDService["Stable Diffusion Service"]
    end
    
    subgraph "LLM Services"
        Factory["get_llm_provider()"]
        BaseService["MyLLMService (Abstract Base Class)"]
        Templates["Prompt Templates"]
        
        Factory -->|creates instance of| BaseService
        BaseService -->|uses| Templates
        
        subgraph "Concrete Implementations"
            OpenAI["MyOpenAIService"]
            Azure["MyAzureService"]
            Kimi["MyKimiService"]
            OtherProviders["Other Provider Services"]
        end
        
        BaseService -->|extended by| OpenAI
        BaseService -->|extended by| Azure
        BaseService -->|extended by| Kimi
        BaseService -->|extended by| OtherProviders
    end
    
    subgraph "External APIs"
        OpenAIAPI["OpenAI API"]
        AzureAPI["Azure OpenAI API"]
        OtherAPIs["Other LLM APIs"]
    end
    
    OpenAI -->|calls| OpenAIAPI
    Azure -->|calls| AzureAPI
    OtherProviders -->|calls| OtherAPIs
    
    AIVideo -->|uses| Factory
    SDService -->|uses| Factory
    
    Config["Configuration (config.yml)"] -->|read by| Factory
```

Sources: [services/llm/llm_service.py:29-80](), [services/llm/llm_provider.py:34-50]()

## Base Service Interface

The `MyLLMService` abstract base class defines the interface that all LLM provider implementations must follow:

### Core Method

The key method that all implementations must override is `generate_content`:

```python
@abstractmethod
def generate_content(self, topic: str, language: str, length: str, prompt_template: PromptTemplate) -> str:
    """
    Generate a video description for the given topic.
    :param length:
    :param language:
    :param prompt_template:
    :param topic: The topic for which to generate a video description.
    :return: A string containing the video description.
    """
    raise NotImplementedError
```

This method takes a topic, language, length parameters, and a prompt template to generate appropriate content based on the context.

Sources: [services/llm/llm_service.py:70-80]()

### Prompt Templates

The base class also defines several standard prompt templates used throughout the system:

1. **Topic Expansion Template**: Used to generate detailed video scripts from a given topic
2. **Keyword Extraction Template**: Used to extract relevant keywords from content
3. **Stable Diffusion Template**: Used to convert natural language descriptions into effective Stable Diffusion prompts

These templates are formatted strings with placeholders for variables like `{topic}`, `{language}`, and `{length}`.

Sources: [services/llm/llm_service.py:31-68]()

## Provider Factory

The `get_llm_provider` function serves as a factory that instantiates the appropriate LLM service based on the provider specified in the configuration:

```python
def get_llm_provider(llm_provider):
    if llm_provider == "Azure":
        return MyAzureService()
    if llm_provider == "OpenAI":
        return MyOpenAIService()
    if llm_provider == "Moonshot":
        return MyKimiService()
    # Additional providers...
```

This design pattern allows the system to easily switch between different LLM providers without changing the client code.

Sources: [services/llm/llm_provider.py:34-50]()

## Supported Providers

MoneyPrinterPlus supports the following LLM providers:

| Provider | Implementation Class | Description |
|----------|---------------------|-------------|
| OpenAI | `MyOpenAIService` | Integration with OpenAI's API (e.g., GPT models) |
| Azure | `MyAzureService` | Integration with Azure OpenAI services |
| Moonshot (Kimi) | `MyKimiService` | Integration with Moonshot/Kimi's API |
| Baidu Qianfan | `BaiduQianfanService` | Integration with Baidu's Qianfan AI platform |
| Baichuan | `MyBaichuanService` | Integration with Baichuan models |
| Tongyi | `MyTongyiService` | Integration with Alibaba's Tongyi Qwen models |
| DeepSeek | `MyDeepSeekService` | Integration with DeepSeek AI's models |
| Ollama | `OllamaService` | Integration with locally-run Ollama models |

Sources: [services/llm/llm_provider.py:24-50]()

## Provider Implementation Example

Below is an example of how a specific provider (Kimi/Moonshot) is implemented:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "get_llm_provider()"
    participant KimiService as "MyKimiService"
    participant MoonshotAPI as "Moonshot API"
    
    Client->>Factory: get_llm_provider("Moonshot")
    Factory->>KimiService: new MyKimiService()
    KimiService->>KimiService: Initialize from config
    Factory-->>Client: return KimiService instance
    
    Client->>KimiService: generate_content(topic, template)
    KimiService->>MoonshotAPI: llm.invoke(formatted_prompt)
    MoonshotAPI-->>KimiService: response
    KimiService-->>Client: processed response
```

The implementation:
1. Retrieves API keys and model information from configuration
2. Sets up the connection to the provider's API
3. Implements the `generate_content` method to format prompts and process responses

Sources: [services/llm/kimi_service.py:34-56]()

## Integration with Other Components

The LLM Services integrate with other system components, particularly:

### AI Video Generation

The AI Video Generator uses LLM Services to:
- Generate detailed video scripts from user-provided topics
- Extract keywords for video tagging and resource searching

### Stable Diffusion Service

The `SDService` uses LLM Services to generate effective image prompts:

```python
def sd_get_video_list(self, video_content):
    # ...
    llm_provider = my_config['llm']['provider']
    # ...
    llm_service = get_llm_provider(llm_provider)
    for topic in text_list:
        sd_prompt = llm_service.generate_content(topic, llm_service.sd_prompt_template)
        # Use the generated prompt for Stable Diffusion
        # ...
```

Sources: [services/sd/sd_service.py:45-62]()

## Configuration

LLM Services are configured through the global configuration system. Typical configuration parameters include:

1. **Provider Selection**: Which LLM provider to use
2. **API Keys**: Authentication credentials for each provider
3. **Model Selection**: Which specific model to use for each provider
4. **Additional Parameters**: Provider-specific settings like endpoint URLs

Example configuration structure:
```yaml
llm:
  provider: "OpenAI"  # Default provider
  OpenAI:
    api_key: "sk-..."
    model_name: "gpt-4"
  Azure:
    api_key: "..."
    api_base: "https://..."
    deployment_name: "gpt-4"
  # Other providers...
```

## Usage Flow

The typical flow for using LLM Services:

```mermaid
flowchart LR
    Input["User Input"] --> Config["Select LLM Provider"]
    Config --> Factory["get_llm_provider()"]
    Factory --> Service["LLM Service Instance"]
    
    Service -->|topic_prompt_template| Script["Generate Video Script"]
    Service -->|keyword_prompt_template| Keywords["Extract Keywords"]
    Service -->|sd_prompt_template| SDPrompt["Generate SD Prompt"]
    
    Script --> AIVideo["AI Video Generator"]
    Keywords --> ResourceSearch["Resource Search"]
    SDPrompt --> ImageGen["Image Generation"]
```

Sources: [services/llm/llm_service.py:29-80](), [services/sd/sd_service.py:45-62]()

## Summary

The LLM Services component provides a flexible and extensible way to integrate various LLM providers into MoneyPrinterPlus. Through a common interface and factory pattern, it enables seamless switching between providers while maintaining consistent functionality across the system. The component is primarily used for content generation, including video scripts, keywords, and image prompts.

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [sensevoice/README.md](sensevoice/README.md)
- [services/audio/cosyvoice_service.py](services/audio/cosyvoice_service.py)
- [services/audio/generate-subtitles.py](services/audio/generate-subtitles.py)
- [services/audio/sensevoice_whisper_recognition_service.py](services/audio/sensevoice_whisper_recognition_service.py)
- [services/captioning/caption_helper.py](services/captioning/caption_helper.py)
- [services/captioning/captioning_service.py](services/captioning/captioning_service.py)

</details>



## Purpose and Scope

This document describes the audio processing subsystem within MoneyPrinterPlus. The audio processing components handle text-to-speech (TTS) conversion and speech recognition, serving as essential building blocks for video generation, subtitling, and captioning tasks. This page focuses specifically on the audio generation and recognition services; for information about subtitle generation and integration with videos, see [Subtitle Generation](#7.4).

## Overview of Audio Processing System

The audio processing system consists of two main components:
1. **Text-to-Speech (TTS) Services** - Convert text into spoken audio for video narration
2. **Speech Recognition Services** - Convert audio back into text for subtitling and captioning

```mermaid
flowchart TD
    subgraph "Audio Processing System"
        direction TB
        API["Audio Processing API"]
        
        subgraph "TTS Services"
            direction TB
            RemoteTTS["Remote TTS Services"]
            LocalTTS["Local TTS Services"]
            
            RemoteTTS --> AzureTTS["Azure TTS"]
            RemoteTTS --> AliTTS["Ali TTS"]
            RemoteTTS --> TencentTTS["Tencent TTS"]
            
            LocalTTS --> CosyVoice["CosyVoiceAudioService"]
            LocalTTS --> ChatTTS["ChatTTS"]
            LocalTTS --> GPTSoVITS["GPT-SoVITS"]
        end
        
        subgraph "Recognition Services"
            direction TB
            RemoteRecognition["Remote Recognition"]
            LocalRecognition["Local Recognition"]
            
            RemoteRecognition --> AzureRecognition["Azure Recognition"]
            RemoteRecognition --> AliRecognition["AliRecognitionService"]
            RemoteRecognition --> TencentRecognition["TencentRecognitionService"]
            
            LocalRecognition --> FasterWhisper["FasterWhisperRecognitionService"]
            LocalRecognition --> SenseVoice["SenseVoiceRecognitionService"]
        end
        
        API --> TTS["Text-to-Speech (TTS)"]
        API --> Recognition["Speech Recognition"]
        
        TTS --> RemoteTTS
        TTS --> LocalTTS
        
        Recognition --> RemoteRecognition
        Recognition --> LocalRecognition
    end
    
    User(["User"]) --> |"Configure in UI"| Config["Configuration System"]
    Config --> API
    
    API --> |"Provides audio for"| VideoGeneration["Video Generation"]
    API --> |"Provides transcription for"| Captioning["Captioning System"]
```

Sources:
- [services/audio/cosyvoice_service.py:1-131]()
- [services/audio/sensevoice_whisper_recognition_service.py:1-67]()
- [services/captioning/captioning_service.py:1-148]()

## Text-to-Speech Services

The TTS services convert text input into speech audio files that can be incorporated into videos. MoneyPrinterPlus supports both cloud-based remote services and locally hosted TTS engines.

### TTS Service Architecture

```mermaid
classDiagram
    class CosyVoiceAudioService {
        +service_location: string
        +audio_seed: int
        +audio_speed: float
        +refer_wav_path: string
        +prompt_text: string
        +reference_audio_language: string
        +read_with_content(content)
        +chat_with_content(content, audio_output_file)
    }
    
    User --> "TTS Service Selection"
    "TTS Service Selection" --> "Local TTS"
    "TTS Service Selection" --> "Remote TTS"
    "Local TTS" --> CosyVoiceAudioService
    "Local TTS" --> "ChatTTS"
    "Local TTS" --> "GPT-SoVITS"
    "Remote TTS" --> "Azure TTS"
    "Remote TTS" --> "Ali TTS"
    "Remote TTS" --> "Tencent TTS"
```

Sources:
- [services/audio/cosyvoice_service.py:48-131]()

### Available TTS Services

MoneyPrinterPlus supports the following text-to-speech services:

| Type | Provider | Description | Configuration Key |
|------|----------|-------------|------------------|
| Remote | Azure | Microsoft Azure Cognitive Services Speech | `audio.provider = 'Azure'` |
| Remote | Ali | Alibaba Cloud Text-to-Speech | `audio.provider = 'Ali'` |
| Remote | Tencent | Tencent Cloud TTS | `audio.provider = 'Tencent'` |
| Local | CosyVoice | Local TTS service with voice cloning capabilities | `audio.local_tts.CosyVoice` |
| Local | ChatTTS | Local ChatTTS engine | `audio.local_tts.ChatTTS` |
| Local | GPT-SoVITS | Local GPT-SoVITS voice generation | `audio.local_tts.GPTSoVITS` |

Sources:
- [services/audio/cosyvoice_service.py:1-131]()
- [requirements.txt:6-7]()
- [requirements.txt:11-13]()

### CosyVoice Service Example

CosyVoice is a local TTS service that offers voice cloning capabilities. It can generate speech in various languages and supports reference audio for voice matching.

Key features:
- Voice cloning from reference audio
- Adjustable speech speed
- Multiple language support
- Random seed control for reproducible results

The service communicates with a local server to generate audio from text:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CV as "CosyVoiceAudioService"
    participant Server as "CosyVoice Server"
    participant File as "Audio File System"
    
    App->>CV: chat_with_content(text, output_file)
    Note over CV: Prepare request parameters
    
    alt Has reference audio
        CV->>Server: POST /text-tts with zero_shot mode
    else No reference audio
        CV->>Server: POST /text-tts with sft mode
    end
    
    Server->>CV: Audio data
    CV->>File: Save audio to output_file
    CV->>App: Return file path
```

Sources:
- [services/audio/cosyvoice_service.py:48-131]()

## Speech Recognition Services

The speech recognition services convert audio into text, primarily used for generating subtitles and captions. MoneyPrinterPlus supports both cloud-based and local recognition engines.

### Recognition Service Architecture

```mermaid
classDiagram
    class SenseVoiceRecognitionService {
        +model_path: string
        +tokens_path: string
        +process(audioFile, language): List[SenseVoiceRecognitionResult]
    }
    
    class SenseVoiceRecognitionResult {
        +text: string
        +begin_time: float
        +end_time: float
    }
    
    SenseVoiceRecognitionService ..> SenseVoiceRecognitionResult: creates
    
    User --> "Recognition Service Selection"
    "Recognition Service Selection" --> "Local Recognition"
    "Recognition Service Selection" --> "Remote Recognition"
    "Local Recognition" --> SenseVoiceRecognitionService
    "Local Recognition" --> "FasterWhisperRecognitionService"
    "Remote Recognition" --> "AzureRecognitionService"
    "Remote Recognition" --> "AliRecognitionService"
    "Remote Recognition" --> "TencentRecognitionService"
```

Sources:
- [services/audio/sensevoice_whisper_recognition_service.py:1-67]()

### Available Recognition Services

MoneyPrinterPlus supports the following speech recognition services:

| Type | Provider | Description | Configuration Key |
|------|----------|-------------|------------------|
| Remote | Azure | Microsoft Azure Cognitive Services Speech | `audio.provider = 'Azure'` |
| Remote | Ali | Alibaba Cloud Speech Recognition | `audio.provider = 'Ali'` |
| Remote | Tencent | Tencent Cloud Speech Recognition | `audio.provider = 'Tencent'` |
| Local | FasterWhisper | Local Whisper model optimized for performance | `audio.local_recognition.provider = 'fasterwhisper'` |
| Local | SenseVoice | Multi-language recognition model | `audio.local_recognition.provider = 'sensevoice'` |

Sources:
- [services/captioning/captioning_service.py:65-107]()
- [requirements.txt:6-7]()
- [requirements.txt:11-13]()
- [requirements.txt:22]()
- [requirements.txt:25]()

### SenseVoice Recognition Service

The SenseVoice recognition service is a local speech recognition engine that supports multiple languages including Chinese, English, Japanese, Korean, and Cantonese.

Key features:
- Multi-language support
- Uses optimized ONNX models for efficient processing
- Returns recognized text with timestamp information

The service processes audio files in the following steps:

```mermaid
flowchart TD
    A["Input: Audio File"] --> B["Convert to 16kHz, 16-bit mono"]
    B --> C["Load SenseVoice Model"]
    C --> D["Create Recognition Stream"]
    D --> E["Process Audio Data"]
    E --> F["Retrieve Recognition Results"]
    F --> G["Return Results with Timestamps"]
```

Sources:
- [services/audio/sensevoice_whisper_recognition_service.py:18-67]()
- [sensevoice/README.md:1-10]()

## Integration with Captioning System

The audio processing system integrates with the captioning system to provide subtitles for videos. This integration follows this workflow:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant CS as "Captioning Service"
    participant RS as "Recognition Service"
    participant CH as "Caption Helper"
    participant Video as "Video File"
    
    UI->>CS: generate_caption()
    
    alt Remote Recognition
        CS->>RS: process(audio_file)
        RS->>CS: result_list
    else Local Recognition
        CS->>RS: process(audio_file, language)
        RS->>CS: result_list
    end
    
    CS->>CH: Process recognition results
    CH->>CS: Formatted captions
    CS->>Video: add_subtitles(video_file, subtitle_file)
```

Sources:
- [services/captioning/captioning_service.py:59-110]()
- [services/captioning/captioning_service.py:112-147]()
- [services/captioning/caption_helper.py:18-183]()

## Configuration Options

Audio processing configuration is managed through the configuration system. Key configuration options include:

| Config Path | Description | Example Values |
|-------------|-------------|----------------|
| `audio.provider` | Select the remote TTS/recognition provider | `'Azure'`, `'Ali'`, `'Tencent'` |
| `audio.local_tts.provider` | Select the local TTS provider | `'CosyVoice'`, `'ChatTTS'`, `'GPTSoVITS'` |
| `audio.local_recognition.provider` | Select the local recognition provider | `'fasterwhisper'`, `'sensevoice'` |
| `audio.local_tts.CosyVoice.server_location` | CosyVoice server endpoint | `'http://localhost:8000'` |

Additional options can be set via the Streamlit UI:
- Audio speed (normal, fast, slow, etc.)
- Reference audio for voice cloning
- Audio language
- Random seed for TTS

Sources:
- [services/audio/cosyvoice_service.py:49-81]()
- [services/captioning/captioning_service.py:65-107]()

## Dependencies

The audio processing system relies on the following key dependencies:

| Dependency | Purpose | Reference |
|------------|---------|-----------|
| `azure-cognitiveservices-speech` | Azure Speech SDK | [requirements.txt:6]() |
| `aliyun-python-sdk-core` | Aliyun SDK Core | [requirements.txt:12]() |
| `tencentcloud-sdk-python-tts` | Tencent Cloud TTS SDK | [requirements.txt:13]() |
| `pydub` | Audio file processing | [requirements.txt:14]() |
| `pyaudio` | Audio playback | [requirements.txt:18]() |
| `faster-whisper` | Local speech recognition | [requirements.txt:22]() |
| `sherpa-onnx` | SenseVoice integration | [requirements.txt:25]() |
| `ffmpeg` | Audio/video conversion | External dependency |

Sources:
- [requirements.txt:6-25]()
- [services/audio/generate-subtitles.py:1-582]()

---

# Page: Resource Services

# Resource Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/llm/llm_provider.py](services/llm/llm_provider.py)
- [services/llm/llm_service.py](services/llm/llm_service.py)
- [services/resource/pexels_service.py](services/resource/pexels_service.py)
- [services/resource/pixabay_service.py](services/resource/pixabay_service.py)
- [services/sd/sd_service.py](services/sd/sd_service.py)
- [services/video/video_service.py](services/video/video_service.py)

</details>



Resource Services in MoneyPrinterPlus are responsible for acquiring and managing video and image resources used in the automated video generation process. These services provide a unified interface for fetching media content from various external APIs and local sources, ensuring that appropriate visual content is available for the AI video generation pipeline.

For information on how these resources are processed into final videos, see [AI Video Generation](#6.1).

## 1. Resource Service Architecture

Resource Services follow a common architecture pattern with a base abstract service and several concrete implementations for different resource providers. Each service handles authentication, searching, downloading, and managing media content.

```mermaid
classDiagram
    class ResourceService {
        <<abstract>>
        +orientation
        +video_segment_min_length
        +video_segment_max_length
        +width
        +height
        +fps
        +handle_video_resource(query, audio_length, per_page, exact_match)
    }
    
    ResourceService <|-- PexelsService
    ResourceService <|-- PixabayService
    
    class PexelsService {
        -API_KEY
        +search_videos(query, orientation, per_page)
        +match_videos(video_data, audio_length, exact_match)
        +handle_video_resource(query, audio_length, per_page, exact_match)
    }
    
    class PixabayService {
        -API_KEY
        +search_videos(query, width, height, per_page)
        +match_videos(video_data, audio_length, exact_match)
        +handle_video_resource(query, audio_length, per_page, exact_match)
    }
    
    class SDService {
        -base_url
        -user_name
        -password
        -api
        +sd_get_video_list(video_content)
        +set_checkpoint(checkpoint_name)
        +get_checkpoints()
        +get_samples()
        +get_schedulers()
        +text_2_img(prompt, negative_prompt, width, height, steps, sampler_name, scheduler, cfg_scale, seed)
    }
```

Sources: [services/resource/pexels_service.py:62-164](), [services/resource/pixabay_service.py:58-153](), [services/sd/sd_service.py:34-107]()

## 2. Integration with Video Generation Pipeline

Resource Services are an essential part of the video generation pipeline, providing the visual content that gets combined with AI-generated scripts and audio.

```mermaid
flowchart TD
    subgraph "MoneyPrinterPlus"
        Script["Script Generation (LLM)"]
        ResourceFetch["Resource Fetching"]
        VideoProc["Video Processing"]
        AudioProc["Audio Processing"]
        FinalVideo["Final Video"]
    end
    
    subgraph "Resource Services"
        ResourceFetch --> PexelsService["PexelsService"]
        ResourceFetch --> PixabayService["PixabayService"]
        ResourceFetch --> SDService["SDService"]
        
        PexelsService --> PexelsAPI["Pexels API"]
        PixabayService --> PixabayAPI["Pixabay API"]
        SDService --> StableDiffusion["Stable Diffusion Server"]
    end
    
    Script --> ResourceFetch
    ResourceFetch --> VideoProc
    AudioProc --> VideoProc
    VideoProc --> FinalVideo
    
    PexelsAPI --> MediaDownload["Media Download"]
    PixabayAPI --> MediaDownload
    StableDiffusion --> ImageGeneration["Image Generation"]
    
    MediaDownload --> LocalStorage["Local Storage"]
    ImageGeneration --> LocalStorage
    
    LocalStorage --> VideoProc
```

Sources: [services/resource/pexels_service.py:42-45](), [services/resource/pixabay_service.py:42-45](), [services/video/video_service.py:310-491]()

## 3. Available Resource Services

### 3.1 Pexels Service

PexelsService connects to the Pexels API to fetch high-quality stock videos based on search queries. It handles authentication, searching, matching videos to audio duration requirements, and downloading.

#### Key Features:
- Searches videos by keyword and orientation
- Matches videos based on duration and resolution
- Downloads and stores videos locally
- Supports transition effects between video clips

#### Configuration Requirements:
- Pexels API key in configuration file

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PS as "PexelsService"
    participant API as "Pexels API"
    participant FS as "File System"
    
    App->>PS: handle_video_resource(query, audio_length)
    PS->>API: search_videos(query, orientation, per_page)
    API-->>PS: video_data (JSON response)
    PS->>PS: match_videos(video_data, audio_length)
    
    loop For each matching video
        PS->>API: GET video_url
        API-->>PS: video content
        PS->>FS: save video to local storage
    end
    
    PS-->>App: return video_paths, total_length
```

Sources: [services/resource/pexels_service.py:62-164]()

### 3.2 Pixabay Service

PixabayService connects to the Pixabay API to fetch royalty-free videos based on search queries. Similar to PexelsService, it handles authentication, searching, matching, and downloading.

#### Key Features:
- Searches videos by keyword and minimum resolution
- Matches videos based on duration and resolution
- Downloads and stores videos locally
- Supports transition effects between video clips

#### Configuration Requirements:
- Pixabay API key in configuration file

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PS as "PixabayService"
    participant API as "Pixabay API"
    participant FS as "File System"
    
    App->>PS: handle_video_resource(query, audio_length)
    PS->>PS: quote_plus(query)
    PS->>API: search_videos(query, width, height, per_page)
    API-->>PS: video_data (JSON response)
    PS->>PS: match_videos(video_data, audio_length)
    
    loop For each matching video
        PS->>API: GET video_url
        API-->>PS: video content
        PS->>FS: save video to local storage
    end
    
    PS-->>App: return video_paths, total_length
```

Sources: [services/resource/pixabay_service.py:58-153]()

### 3.3 Stable Diffusion Service

SDService connects to a Stable Diffusion server to generate images based on text prompts. This service is used to create custom visuals when stock videos don't meet the requirements.

#### Key Features:
- Connects to a Stable Diffusion server
- Converts text descriptions to image generation prompts
- Generates images with configurable parameters
- Supports various checkpoints, samplers, and schedulers

#### Configuration Requirements:
- Stable Diffusion server address
- Optional: username and password for authentication

```mermaid
sequenceDiagram
    participant App as "Application"
    participant LLM as "LLM Service"
    participant SDS as "SDService"
    participant SD as "Stable Diffusion Server"
    
    App->>SDS: sd_get_video_list(video_content)
    SDS->>App: Get session parameters (width, height, etc.)
    
    loop For each text segment
        SDS->>LLM: generate_content(topic, sd_prompt_template)
        LLM-->>SDS: sd_prompt
        SDS->>SD: text_2_img(sd_prompt, params...)
        SD-->>SDS: image result
    end
```

Sources: [services/sd/sd_service.py:34-107]()

## 4. Resource Selection and Processing Flow

### 4.1 Resource Selection Process

The resource selection process involves several steps to ensure that appropriate visual content is matched with the generated script:

1. The system extracts keywords from the script using LLM services
2. These keywords are used to search for relevant media through resource services
3. Retrieved media is filtered based on duration, resolution, and other criteria
4. Selected media is downloaded and stored locally for processing

### 4.2 Video Processing Pipeline

After resources are acquired, they undergo a normalization process in the VideoService:

| Process | Description |
|---------|-------------|
| Format Conversion | Images are converted to video clips with specified duration |
| Resolution Adjustment | Videos are resized to match target resolution |
| Duration Adjustment | Videos can be stretched or trimmed to match required duration |
| Frame Rate Standardization | Videos are converted to a standard frame rate |
| Aspect Ratio Handling | Videos are cropped or padded to maintain consistent aspect ratio |

```mermaid
flowchart TD
    subgraph "Resource Acquisition"
        Keywords["Keywords Extract"] --> ResourceSearch["Resource Search"]
        ResourceSearch --> ResourceMatchingAndFiltering["Resource Matching & Filtering"]
        ResourceMatchingAndFiltering --> ResourceDownload["Resource Download"]
    end
    
    subgraph "Resource Processing"
        ResourceDownload --> VideoNormalization["normalize_video()"]
        VideoNormalization --> ImageToVideo["Images → Video Clips"]
        VideoNormalization --> ResolutionAdjust["Resolution Adjustment"]
        VideoNormalization --> DurationAdjust["Duration Adjustment"]
        VideoNormalization --> AspectRatioFix["Aspect Ratio Handling"]
        
        ImageToVideo --> FinalProcessing["Final Processing"]
        ResolutionAdjust --> FinalProcessing
        DurationAdjust --> FinalProcessing
        AspectRatioFix --> FinalProcessing
        
        FinalProcessing --> GenerateVideoWithAudio["generate_video_with_audio()"]
    end
```

Sources: [services/video/video_service.py:334-490](), [services/video/video_service.py:492-543]()

## 5. Configuration

Resource Services are configured through the central configuration system. Here are the key configuration parameters:

### 5.1 API Keys and Endpoints

```yaml
resource:
  pexels:
    api_key: "your_pexels_api_key"
  pixabay:
    api_key: "your_pixabay_api_key"
  stableDiffusion:
    server_address: "http://localhost:7860"
    user_name: "username"  # Optional
    password: "password"   # Optional
```

### 5.2 Video Parameters

The following session state parameters control resource selection and processing:

| Parameter | Description |
|-----------|-------------|
| video_fps | Target frame rate for videos |
| video_segment_min_length | Minimum duration for video segments |
| video_segment_max_length | Maximum duration for video segments |
| video_size | Target resolution (width x height) |
| enable_video_transition_effect | Whether to use transition effects |
| video_transition_effect_duration | Duration of transition effects |
| video_transition_effect_type | Type of transition effect |
| video_transition_effect_value | Additional parameters for transitions |

Sources: [services/resource/pexels_service.py:62-67](), [services/resource/pixabay_service.py:59-62](), [services/sd/sd_service.py:35-43](), [services/video/video_service.py:230-248]()

## 6. Integration with LLM Services

Resource Services integrate with LLM Services to generate appropriate search terms and image prompts:

1. For Pexels and Pixabay: LLM generates keywords for searching relevant videos
2. For Stable Diffusion: LLM converts script segments into detailed image generation prompts

```mermaid
flowchart TD
    Script["Script Text"] --> LLMService["LLM Service"]
    LLMService --> Keywords["Keywords for Video Search"]
    LLMService --> SDPrompts["Stable Diffusion Prompts"]
    
    Keywords --> PexelsService["PexelsService.search_videos()"]
    Keywords --> PixabayService["PixabayService.search_videos()"]
    SDPrompts --> SDService["SDService.text_2_img()"]
    
    PexelsService --> MediaResources["Media Resources"]
    PixabayService --> MediaResources
    SDService --> MediaResources
```

Sources: [services/sd/sd_service.py:60-69](), [services/llm/llm_service.py:44-68]()

## 7. Future Extensions

The Resource Services architecture is designed to be extensible, allowing for additional resource providers to be added by implementing the ResourceService interface. Potential extensions include:

- Support for additional stock media providers
- Integration with image generation models like DALL-E
- Local media library integration
- Video filtering and enhancement capabilities

---

# Page: Subtitle Generation

# Subtitle Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [services/audio/generate-subtitles.py](services/audio/generate-subtitles.py)
- [services/captioning/caption_helper.py](services/captioning/caption_helper.py)
- [services/captioning/captioning_service.py](services/captioning/captioning_service.py)

</details>



## Purpose and Scope

This document details the subtitle generation functionality in MoneyPrinterPlus. The subtitle generation subsystem is responsible for creating captions for videos by recognizing speech in audio tracks and embedding these captions directly into the video files. This system supports multiple speech recognition services, both cloud-based and local, and provides customization options for subtitle appearance.

For information about general audio processing features, see [Audio Processing](#7.2).

## Overview of Subtitle Generation Process

The subtitle generation in MoneyPrinterPlus follows a specific workflow that involves audio recognition and subtitle rendering:

```mermaid
flowchart TD
    VideoFile["Video with Audio"] --> AudioExtraction["Audio Extraction"]
    AudioExtraction --> SpeechRecognition["Speech Recognition"]
    SpeechRecognition --> TimestampedText["Timestamped Text"]
    TimestampedText --> SubtitleFormatting["Subtitle Formatting"]
    SubtitleFormatting --> EmbeddingSubtitles["Embedding Subtitles into Video"]
    EmbeddingSubtitles --> FinalVideo["Final Video with Subtitles"]
    
    subgraph "Recognition Services"
        RemoteServices["Remote Services"]
        LocalServices["Local Services"]
    end
    
    RemoteServices -->|Azure, Ali, Tencent| SpeechRecognition
    LocalServices -->|FasterWhisper, SenseVoice| SpeechRecognition
```

Sources: [services/captioning/captioning_service.py:60-109](), [services/captioning/caption_helper.py:18-33]()

## Recognition Services

MoneyPrinterPlus supports multiple speech recognition services to convert audio to text with accurate timestamps. These are divided into two categories:

### Remote (Cloud-Based) Services

```mermaid
flowchart LR
    AudioFile["Audio File"] --> RemoteServices["Remote Recognition\nServices"]
    RemoteServices --> AzureService["Azure Speech\nService"]
    RemoteServices --> AliService["Ali Speech\nRecognition"]
    RemoteServices --> TencentService["Tencent Speech\nRecognition"]
    
    AzureService --> CaptioningProcessor["Captioning\nProcessor"]
    AliService --> CaptioningProcessor
    TencentService --> CaptioningProcessor
    
    CaptioningProcessor --> SubtitleFile["Subtitle File"]
```

Sources: [services/captioning/captioning_service.py:65-86]()

### Local Services

```mermaid
flowchart LR
    AudioFile["Audio File"] --> LocalServices["Local Recognition\nServices"]
    LocalServices --> FasterWhisper["FasterWhisper\nRecognition"]
    LocalServices --> SenseVoice["SenseVoice\nRecognition"]
    
    FasterWhisper --> CaptioningProcessor["Captioning\nProcessor"]
    SenseVoice --> CaptioningProcessor
    
    CaptioningProcessor --> SubtitleFile["Subtitle File"]
```

Sources: [services/captioning/captioning_service.py:87-107]()

## Recognition Service Selection and Configuration

The system determines which recognition service to use based on configuration settings stored in the system's configuration manager and session state:

```mermaid
flowchart TD
    SessionState["Session State"] -->|"recognition_audio_type"| TypeSelector["Recognition Type\nSelector"]
    TypeSelector -->|"remote"| RemoteProvider["Remote Provider\nSelection"]
    TypeSelector -->|"local"| LocalProvider["Local Provider\nSelection"]
    
    Configuration["Configuration\n(my_config)"] -->|"audio.provider"| RemoteProvider
    Configuration -->|"audio.local_recognition.provider"| LocalProvider
    
    RemoteProvider -->|"Azure"| AzureService["Azure Speech Service"]
    RemoteProvider -->|"Ali"| AliService["Ali Recognition Service"]
    RemoteProvider -->|"Tencent"| TencentService["Tencent Recognition Service"]
    
    LocalProvider -->|"fasterwhisper"| FasterWhisperService["FasterWhisper Service"]
    LocalProvider -->|"sensevoice"| SenseVoiceService["SenseVoice Service"]
```

Sources: [services/captioning/captioning_service.py:60-109]()

## Captioning Process Internals

The captioning system processes speech recognition results to create properly formatted subtitles. The system handles timing, text segmentation, and language-specific formatting:

```mermaid
flowchart TD
    RecognitionResults["Recognition Results"] --> CaptionHelper["CaptionHelper"]
    
    subgraph "Caption Processing"
        CaptionHelper -->|"Creates"| CaptionObjects["Caption Objects"]
        CaptionHelper -->|"Determines"| TextSegmentation["Text Segmentation"]
        CaptionHelper -->|"Calculates"| TimingInfo["Timing Information"]
        
        TextSegmentation --> LineWidth["Line Width\nCalculation"]
        TextSegmentation --> TerminatorHandling["Terminator Handling"]
        
        CaptionObjects --> CaptionList["Caption List"]
    end
    
    LanguageSettings["Language Settings"] -->|"Affects"| TerminatorHandling
    MaxWidthSettings["Max Width/Height\nSettings"] -->|"Configures"| LineWidth
    
    CaptionList --> SubtitleFile["Subtitle File"]
```

Sources: [services/captioning/caption_helper.py:32-167]()

## Subtitle File Generation

Once speech is recognized, the system generates properly formatted subtitles with timing information:

### Caption Class Structure

| Property | Type | Description |
|----------|------|-------------|
| language | string | Language code for the caption |
| sequence | integer | Sequence number of the caption |
| begin | time | Start timestamp |
| end | time | End timestamp |
| text | string | Caption text content |

Sources: [services/captioning/caption_helper.py:18-24]()

### Text Segmentation Logic

The system intelligently segments text into caption lines:

1. Primary segmentation uses punctuation (?, !, ,, ;)
2. Secondary segmentation uses spaces and periods
3. Language-specific handling (e.g., Chinese characters)
4. Maximum width and height constraints are applied

Sources: [services/captioning/caption_helper.py:111-132]()

## Subtitle Embedding Process

After generating the subtitle file, the system embeds the subtitles directly into the video using FFmpeg:

```mermaid
flowchart LR
    VideoFile["Input Video File"] --> FFmpegCommand["FFmpeg Command"]
    SubtitleFile["Subtitle File"] --> FFmpegCommand
    FontSettings["Font Settings"] --> FFmpegCommand
    
    FFmpegCommand -->|"vf subtitles filter"| ProcessedVideo["Video with\nEmbedded Subtitles"]
    
    subgraph "Customization Options"
        FontName["Font Name"]
        FontSize["Font Size"]
        TextColor["Text Color"]
        OutlineColor["Outline Color"]
        Alignment["Alignment"]
        Margins["Margins (V,L,R)"]
        BorderStyle["Border Style"]
        Outline["Outline"]
        Shadow["Shadow"]
        Spacing["Spacing"]
    end
    
    Customization["Subtitle\nCustomization"] --- FontName & FontSize & TextColor & OutlineColor & Alignment & Margins & BorderStyle & Outline & Shadow & Spacing
    
    Customization -->|"Configures"| FFmpegCommand
```

Sources: [services/captioning/captioning_service.py:113-147]()

### Subtitle Customization Options

The system provides various options to customize subtitle appearance:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| font_name | 'Songti TC Bold' | Font to use for subtitles |
| font_size | 12 | Size of subtitle text |
| primary_colour | '#FFFFFF' | Main text color in hex format |
| outline_colour | '#FFFFFF' | Outline color in hex format |
| margin_v | 16 | Vertical margin |
| margin_l | 4 | Left margin |
| margin_r | 4 | Right margin |
| border_style | 1 | Border style (0-4) |
| outline | 0 | Outline width |
| alignment | 2 | Text alignment |
| shadow | 0 | Shadow depth |
| spacing | 2 | Character spacing |

Sources: [services/captioning/captioning_service.py:113-125]()

## FFmpeg Integration

The system uses FFmpeg to embed subtitles into videos. The command structure is:

```
ffmpeg -i [input_video] -vf "subtitles=[subtitle_file]:fontsdir=[font_directory]:force_style='[style_options]'" -y [output_file]
```

The style options string is constructed dynamically based on the customization parameters passed to the `add_subtitles` function.

Sources: [services/captioning/captioning_service.py:126-147]()

## Integration with Video Processing Pipeline

Subtitle generation is typically performed after other video processing steps in the MoneyPrinterPlus workflow:

```mermaid
flowchart TD
    VideoProcessing["Video Processing"] --> Normalization["Video Normalization"]
    Normalization --> AddAudio["Add Audio Track"]
    AddAudio --> AddBGM["Add Background Music"]
    AddBGM --> AddEffects["Add Transitions/Effects"]
    AddEffects --> GenerateSubtitles["Generate Subtitles"]
    GenerateSubtitles --> FinalVideo["Final Video"]
    
    subgraph "Subtitle Generation Process"
        AudioRecognition["Audio Recognition"]
        SubtitleFormatting["Subtitle Formatting"]
        SubtitleEmbedding["Subtitle Embedding"]
        
        AudioRecognition --> SubtitleFormatting
        SubtitleFormatting --> SubtitleEmbedding
    end
    
    GenerateSubtitles --> AudioRecognition
    SubtitleEmbedding --> FinalVideo
```

Sources: [services/captioning/captioning_service.py:60-147]()

## Main Functions Reference

### Generate Caption Function

The `generate_caption()` function is the main entry point for speech recognition. It:

1. Creates a `Captioning` instance
2. Determines which recognition service to use based on configuration
3. Processes the audio file using the selected service
4. Stores recognition results for later subtitle generation

Sources: [services/captioning/captioning_service.py:60-109]()

### Add Subtitles Function

The `add_subtitles()` function takes a video file and subtitle file and combines them:

1. Generates a temporary output filename
2. Formats subtitle styling options
3. Constructs and executes an FFmpeg command
4. Replaces the original video file with the new subtitled version

Sources: [services/captioning/captioning_service.py:113-147]()

## Alternative Subtitle Generation

The system also includes a standalone script for generating subtitles using the sherpa-onnx library, which supports various speech recognition models:

```mermaid
flowchart TD
    InputAudio["Input Audio/Video"] --> FFmpegExtraction["FFmpeg\nAudio Extraction"]
    FFmpegExtraction --> SamplesBuffer["Audio Samples\nBuffer"]
    SamplesBuffer --> VAD["Voice Activity\nDetector"]
    VAD --> SpeechSegments["Speech Segments"]
    SpeechSegments --> ASRModel["ASR Model\n(Multiple Options)"]
    ASRModel --> TranscribedSegments["Transcribed\nSegments"]
    TranscribedSegments --> SRTFile["SRT Subtitle File"]
    
    subgraph "Supported ASR Models"
        Whisper["Whisper"]
        Paraformer["Paraformer"]
        Transducer["Transducer"]
        Moonshine["Moonshine"]
        SenseVoice["SenseVoice"]
        WenetCTC["Wenet CTC"]
    end
    
    ASRModel --- Whisper & Paraformer & Transducer & Moonshine & SenseVoice & WenetCTC
```

Sources: [services/audio/generate-subtitles.py:5-581]()

This script is not directly integrated with the main captioning service but provides an alternative approach for generating SRT subtitle files, which can then be used with the `add_subtitles()` function.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.example.yml](config/config.example.yml)
- [tools/file_utils.py](tools/file_utils.py)
- [tools/utils.py](tools/utils.py)

</details>



## Overview

The MoneyPrinterPlus system contains a comprehensive collection of utility functions that provide common functionality used throughout the codebase. These utilities simplify operations related to file handling, text processing, directory management, session state control, and media processing. The utility functions serve as building blocks that support the core functionality of the system while reducing code duplication and improving maintainability.

This page documents the utility functions available in the MoneyPrinterPlus system, organized by category and purpose.

Sources: [tools/file_utils.py:24-267](), [tools/utils.py:24-167]()

## Utility Function Organization

The utility functions in MoneyPrinterPlus are organized into two main modules:

```mermaid
graph TD
    subgraph "Utility Modules"
        UtilityFunctions["Utility Functions"]
        UtilityFunctions --> FileUtils["file_utils.py<br>File & Text Operations"]
        UtilityFunctions --> GeneralUtils["utils.py<br>General Utilities"]
    end

    subgraph "File Utilities"
        FileUtils --> FileIO["File I/O<br>read_yaml, save_yaml,<br>read_file, write_to_file"]
        FileUtils --> FileManagement["File Management<br>generate_temp_filename,<br>download_file_from_url"]
        FileUtils --> TextProcessing["Text Processing<br>is_chinese, split_text,<br>insert_newline"]
        FileUtils --> FileListing["File Listing<br>list_files,<br>list_all_files"]
    end

    subgraph "General Utilities"
        GeneralUtils --> RandomTime["Random & Time<br>random_with_system_time,<br>generate_operator"]
        GeneralUtils --> DirectoryOps["Directory Operations<br>get_images_with_prefix,<br>get_file_from_dir"]
        GeneralUtils --> StreamlitUtils["Streamlit Session<br>get_session_option,<br>must_have_value"]
        GeneralUtils --> FFmpegUtils["FFmpeg Utilities<br>run_ffmpeg_command,<br>extent_audio"]
    end

    FileUtils -.-> CoreSystems["Core Systems"]
    GeneralUtils -.-> CoreSystems
    
    CoreSystems --> VideoGen["AI Video Generator"]
    CoreSystems --> VideoMix["Video Mixer"]
    CoreSystems --> VideoMerge["Video Merger"]
    CoreSystems --> Publisher["Video Publisher"]
```

Sources: [tools/file_utils.py:24-267](), [tools/utils.py:24-167]()

## File I/O Utilities

MoneyPrinterPlus includes several utility functions for reading from and writing to files, with special support for common file formats and operations.

### YAML File Operations

```mermaid
sequenceDiagram
    participant Application as "Application"
    participant YAMLUtils as "YAML Utils"
    participant FileSystem as "File System"
    
    Application->>YAMLUtils: read_yaml("config.yml")
    YAMLUtils->>FileSystem: Open file (UTF-8)
    FileSystem-->>YAMLUtils: File content
    YAMLUtils->>YAMLUtils: yaml.safe_load()
    YAMLUtils-->>Application: Parsed YAML data
    
    Application->>YAMLUtils: save_yaml("config.yml", data)
    YAMLUtils->>YAMLUtils: yaml.dump()
    YAMLUtils->>FileSystem: Write to file (UTF-8)
    FileSystem-->>YAMLUtils: File written
    YAMLUtils-->>Application: Operation complete
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `read_yaml` | Reads and parses a YAML file | `file_name`: Path to the YAML file | Parsed YAML data as Python object |
| `save_yaml` | Saves Python data to a YAML file | `file_name`: Path to the YAML file<br>`data`: Python data to save | None |

These functions are critical for working with configuration files like `config.yml`.

Sources: [tools/file_utils.py:39-48]()

### Text File Operations

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `read_file` | Reads the entire content of a text file | `file`: Path to the text file | String containing file content |
| `write_to_file` | Writes content to a text file | `content`: Content to write<br>`file_name`: Path to the file | None |
| `read_head` | Reads only the first line of a file | `file`: Path to the text file | String containing the first line |
| `read_file_with_extra_enter` | Reads file content and adds a newline after the first line | `file`: Path to the text file | Modified file content |
| `read_file_start_with_secondline` | Reads file content starting from the second line | `file`: Path to the text file | Content from second line onward |
| `random_line` | Gets a random line from a file | `afile`: File object | Random line from the file |
| `random_line_from_text_file` | Gets a random line from a text file | `text_file`: Path to the text file | Random line with whitespace trimmed |

Sources: [tools/file_utils.py:34-194]()

## Text Processing Utilities

MoneyPrinterPlus includes several utilities for processing and manipulating text, particularly focused on Chinese text handling and text segmentation.

### Chinese Text Processing

```mermaid
flowchart LR
    Input["Input Text"] --> ChineseCheck["is_chinese()"]
    ChineseCheck --> |"true/false"| Result["Result"]
    
    Input --> SplitFirst["split_at_first_chinese_char()"]
    SplitFirst --> |"prefix, remainder"| SplitResult["Split Result"]
    
    Input --> AddNewline["add_next_line_at_first_chinese_char()"]
    AddNewline --> |"modified text, max length"| NewlineResult["Newline Result"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `is_chinese` | Checks if a character is Chinese | `char`: Character to check | Boolean (True if Chinese) |
| `split_at_first_chinese_char` | Splits a string at the first Chinese character | `s`: String to split | Tuple of (prefix, remainder) |
| `add_next_line_at_first_chinese_char` | Adds a newline before the first Chinese character | `s`: String to modify | Tuple of (modified string, max length) |

Sources: [tools/file_utils.py:50-70]()

### Text Segmentation and Formatting

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `insert_newline` | Inserts newlines into text at appropriate positions | `text`: Text to modify | Modified text with newlines |
| `split_text` | Splits text into segments with a minimum length | `text`: Text to split<br>`min_length`: Minimum segment length | List of text segments |

Sources: [tools/file_utils.py:73-267]()

## File and Directory Management

### File Operations

```mermaid
flowchart TD
    subgraph "File Operations"
        GenTemp["generate_temp_filename()<br>Creates temporary file names"]
        DownFile["download_file_from_url()<br>Downloads files from URLs"]
        SaveUp["save_uploaded_file()<br>Saves uploaded files"]
        ConvMP3["convert_mp3_to_wav()<br>Converts MP3 to WAV"]
        GetExt["get_file_extension()<br>Gets file extension"]
    end

    Input["Original File Path"] --> GenTemp
    GenTemp --> |"temp file path"| TempFile["Temporary File Path"]
    
    URL["File URL"] --> DownFile
    OutputPath["Output Path"] --> DownFile
    DownFile --> SavedFile["Downloaded File"]
    
    UploadedFile["Uploaded File"] --> SaveUp
    SavePath["Save Path"] --> SaveUp
    SaveUp --> SavedUpload["Saved Upload"]
    
    MP3File["MP3 File"] --> ConvMP3
    OutputWAV["Output WAV Path"] --> ConvMP3
    ConvMP3 --> WAVFile["WAV File"]
    
    Filename["Filename"] --> GetExt
    GetExt --> |"extension"| Extension["File Extension"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `generate_temp_filename` | Generates a temporary filename | `original_filepath`: Original file path<br>`new_ext`: Optional new extension<br>`new_directory`: Optional new directory | Temporary file path |
| `get_file_extension` | Gets the extension of a file | `filename`: Filename to process | File extension (with dot) |
| `download_file_from_url` | Downloads a file from a URL | `url`: URL to download from<br>`output_path`: Path to save the file | None |
| `save_uploaded_file` | Saves an uploaded file | `uploaded_file`: Uploaded file object<br>`save_path`: Path to save the file | None |
| `convert_mp3_to_wav` | Converts MP3 audio to WAV format | `input`: Path to MP3 file<br>`output`: Path to save WAV file | None |

Sources: [tools/file_utils.py:82-228]()

### Directory and File Listing

```mermaid
flowchart TD
    subgraph "Directory Operations"
        ListFiles["list_files()<br>Lists files in a directory"]
        ListAllFiles["list_all_files()<br>Lists files recursively"]
        GetImgPrefix["get_images_with_prefix()<br>Gets images with prefix"]
        GetFileDir["get_file_from_dir()<br>Gets files with extension"]
        GetFileMap["get_file_map_from_dir()<br>Maps file paths to names"]
        GetText["get_text_from_dir()<br>Gets text files"]
        GetMP4["get_mp4_from_dir()<br>Gets MP4 files"]
    end

    Directory["Directory Path"] --> ListFiles
    Extension["File Extension"] --> ListFiles
    ListFiles --> |"sorted file list"| FileList["File List"]
    
    Directory --> ListAllFiles
    Extension --> ListAllFiles
    ListAllFiles --> |"sorted file list"| RecursiveFileList["Recursive File List"]
    
    ImgDir["Image Directory"] --> GetImgPrefix
    Prefix["File Prefix"] --> GetImgPrefix
    GetImgPrefix --> |"matching images"| ImageList["Image List"]
    
    FileDir["File Directory"] --> GetFileDir
    FileExt["File Extensions"] --> GetFileDir
    GetFileDir --> |"matching files"| MatchingFiles["Matching Files"]
    
    FileDir --> GetFileMap
    FileExt --> GetFileMap
    GetFileMap --> |"path to name map"| FileMap["File Map"]
    
    TextDir["Text Directory"] --> GetText
    GetText --> |"text files"| TextFiles["Text Files"]
    
    VideoDir["Video Directory"] --> GetMP4
    GetMP4 --> |"MP4 files"| MP4Files["MP4 Files"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `list_all_files` | Lists all files in a directory recursively | `video_dir`: Directory to search<br>`extension`: File extension to filter | Sorted list of file paths |
| `list_files` | Lists files in a directory (non-recursive) | `video_dir`: Directory to search<br>`extension`: File extension to filter | Sorted list of file paths |
| `get_images_with_prefix` | Gets image files with a specific prefix | `img_dir`: Directory to search<br>`img_file_prefix`: Prefix to match | List of matching image paths |
| `get_file_from_dir` | Gets files with specific extensions | `file_dir`: Directory to search<br>`extension`: Extensions to match (comma-separated) | List of matching file paths |
| `get_file_map_from_dir` | Gets files as a map of path to filename | `file_dir`: Directory to search<br>`extension`: Extensions to match (comma-separated) | Dictionary mapping paths to filenames |
| `get_text_from_dir` | Gets all .txt files in a directory | `text_dir`: Directory to search | List of text file paths |
| `get_mp4_from_dir` | Gets all .mp4 files in a directory | `video_dir`: Directory to search | List of MP4 file paths |

Sources: [tools/file_utils.py:201-216](), [tools/utils.py:45-119]()

## Streamlit Session Utilities

```mermaid
flowchart LR
    subgraph "Streamlit Session Utilities"
        GetOption["get_session_option()<br>Gets optional value"]
        GetMustOption["get_must_session_option()<br>Gets required value"]
        MustHaveValue["must_have_value()<br>Validates value exists"]
    end
    
    Option["Option Name"] --> GetOption
    GetOption --> |"option value or None"| OptValue["Option Value"]
    
    Option --> GetMustOption
    ErrorMsg["Error Message"] --> GetMustOption
    GetMustOption --> |"option value or stop"| MustOptValue["Required Value"]
    
    Value["Value to Check"] --> MustHaveValue
    ErrorMsg --> MustHaveValue
    MustHaveValue --> |"value or stop"| ValidValue["Validated Value"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `get_session_option` | Gets an option from Streamlit session state | `option`: Option name | Option value or None |
| `get_must_session_option` | Gets a required option from session state | `option`: Option name<br>`msg`: Error message if missing | Option value (stops execution if missing) |
| `must_have_value` | Validates that a value exists | `option`: Value to check<br>`msg`: Error message if missing | The value (stops execution if empty) |

These functions are critical for form validation and state management in the Streamlit UI.

Sources: [tools/utils.py:122-138]()

## FFmpeg Utilities

```mermaid
flowchart TD
    subgraph "FFmpeg Utilities"
        RunFFmpeg["run_ffmpeg_command()<br>Runs FFmpeg command"]
        ExtendAudio["extent_audio()<br>Extends audio with padding"]
    end
    
    Command["FFmpeg Command"] --> RunFFmpeg
    RunFFmpeg --> |"execution result"| Result["Command Result"]
    
    AudioFile["Audio File"] --> ExtendAudio
    PadDuration["Padding Duration"] --> ExtendAudio
    ExtendAudio --> |"modified file"| PaddedAudio["Padded Audio"]
```

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `run_ffmpeg_command` | Runs an FFmpeg command | `command`: FFmpeg command array | None (prints result) |
| `extent_audio` | Extends an audio file with padding | `audio_file`: Audio file path<br>`pad_dur`: Padding duration in seconds | None (modifies file in place) |

These utilities support video and audio processing operations by providing a clean interface to FFmpeg functionality.

Sources: [tools/utils.py:141-167]()

## Random and Time Utilities

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `generate_operator` | Generates a random operator (+/-) | None | String containing + or - |
| `random_with_system_time` | Generates a random number based on system time | None | Random integer |

These functions provide pseudorandom number generation capabilities used in various parts of the application.

Sources: [tools/utils.py:34-42]()

## Integration with Core Systems

The utility functions serve as foundational building blocks that support the core functionality of MoneyPrinterPlus. The diagram below illustrates how utility functions integrate with and support the main systems:

```mermaid
flowchart TB
    subgraph "Utility Functions"
        FileUtils["File Utilities<br>file_utils.py"]
        GeneralUtils["General Utilities<br>utils.py"]
    end
    
    subgraph "Core Systems"
        AIVideoGen["AI Video Generator"]
        VideoMixer["Video Mixer"]
        VideoMerger["Video Merger"]
        VideoPublisher["Video Publisher"]
    end
    
    FileUtils --> |"File reading/writing<br>Text processing"| AIVideoGen
    FileUtils --> |"File listing<br>Directory operations"| VideoMixer
    FileUtils --> |"File operations<br>Media conversion"| VideoMerger
    FileUtils --> |"YAML configuration<br>File management"| VideoPublisher
    
    GeneralUtils --> |"Directory operations<br>Random generation"| AIVideoGen
    GeneralUtils --> |"Session management<br>FFmpeg operations"| VideoMixer
    GeneralUtils --> |"Media processing<br>Audio extension"| VideoMerger
    GeneralUtils --> |"Value validation<br>Session management"| VideoPublisher
    
    subgraph "Configuration"
        ConfigSystem["Configuration System"]
    end
    
    FileUtils --> |"YAML operations"| ConfigSystem
    GeneralUtils --> |"Session state"| ConfigSystem
    
    subgraph "User Interface"
        StreamlitUI["Streamlit UI"]
    end
    
    GeneralUtils --> |"Session utilities<br>Validation"| StreamlitUI
    FileUtils --> |"File operations"| StreamlitUI
```

Sources: [tools/file_utils.py:24-267](), [tools/utils.py:24-167]()

## Usage Examples

### Configuration File Handling

The YAML utility functions are heavily used for configuration management:

```python
# Load configuration
config = read_yaml('config/config.yml')
llm_provider = config['llm']['provider']

# Save updated configuration
config['llm']['provider'] = 'OpenAI'
save_yaml('config/config.yml', config)
```

### File Processing for Video Generation

The file and directory utilities are used extensively in video processing:

```python
# Find all MP4 files in a directory
video_files = get_mp4_from_dir('videos/')

# Process each video file
for video_file in video_files:
    # Generate temporary filename for processing
    temp_file = generate_temp_filename(video_file)
    
    # Convert audio if needed
    audio_file = video_file.replace('.mp4', '.mp3')
    convert_mp3_to_wav(audio_file, audio_file.replace('.mp3', '.wav'))
    
    # Extend audio with padding
    extent_audio(audio_file, pad_dur=2)
```

### Streamlit Form Validation

The Streamlit session utilities ensure that required values are provided:

```python
# Get required input from session state
topic = get_must_session_option('topic', 'Please enter a topic')

# Validate user input
video_path = must_have_value(st.text_input('Video Path'), 'Video path is required')
```

These examples demonstrate how utility functions simplify common operations throughout the codebase, promoting code reuse and maintainability.

Sources: [tools/file_utils.py:39-48](), [tools/utils.py:114-138]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [const/video_const.py](const/video_const.py)
- [locales/zh-CN.json](locales/zh-CN.json)
- [pages/common.py](pages/common.py)
- [services/audio/__init__.py](services/audio/__init__.py)
- [services/llm/__init__.py](services/llm/__init__.py)

</details>



This document explains how MoneyPrinterPlus supports multiple languages through its internationalization (i18n) system. The system allows users to switch between different languages in the user interface, making the application accessible to a global audience.

Sources: [locales/zh-CN.json:1-158](), [pages/common.py:34-52]()

## System Architecture

The internationalization system in MoneyPrinterPlus follows a key-value translation approach where UI strings are stored in locale-specific JSON files and accessed through a translation utility function.

### Translation Flow

```mermaid
flowchart LR
    subgraph "Code"
        A["UI Components"] -->|"tr('key')"| B["tr() Function"]
    end
    subgraph "Translation System"
        B -->|"Look up key"| C["Locale Files"]
        C -->|"Return translation"| B
    end
    B -->|"Return translated string"| A
    D["User Settings"] -->|"Set locale"| B
```

Sources: [pages/common.py:34](), [pages/common.py:48-52]()

### System Components

The internationalization system consists of three main components:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Translation Utility | The central function that handles translation lookups | `tr()` function in `tools.tr_utils` module |
| Locale Files | JSON files containing translations for different languages | Files in the `locales/` directory (e.g., `zh-CN.json`) |
| UI Integration | UI components that use the translation function | All Streamlit UI elements that display text |

Sources: [locales/zh-CN.json:1-158](), [pages/common.py:34]()

## Translation Storage

Translations are stored in JSON files in the `locales/` directory, with each file named according to the language/locale code it represents. For example:

- `zh-CN.json` - Simplified Chinese translations

Each locale file contains key-value pairs where:
- Keys are English strings used as identifiers
- Values are the translated strings in the target language

Here's a sample from the Chinese locale file:

```json
{
  "Base Config": "基本配置",
  "Generate Video": "AI视频",
  "Mix Video": "混剪视频",
  "Language": "界面语言",
  "Resource Provider": "资源库"
}
```

The locale files provide translations for all UI elements including:
- Navigation items
- Form labels and buttons
- Error messages and notifications
- Configuration options and descriptions

Sources: [locales/zh-CN.json:1-158]()

## Integration with UI Components

```mermaid
flowchart TD
    subgraph "UI Layer"
        A["Streamlit UI"] -->|"Renders"| B["UI Components"]
        B -->|"Uses"| C["tr() Function"]
    end
    
    subgraph "Translation Layer"
        C -->|"Loads from"| D["Locale Files"]
        D -->|"Contains"| E["zh-CN.json"]
        D -->|"May contain"| F["Other locale files"]
    end
    
    G["User Settings"] -->|"Configures"| H["Selected Locale"]
    H -->|"Determines"| C
```

In the codebase, the `tr()` function is used to translate UI text throughout the application. The function is particularly visible in the sidebar navigation setup:

```python
# Example from pages/common.py
st.sidebar.page_link("gui.py", label=tr("Base Config"))
st.sidebar.page_link("pages/01_auto_video.py", label=tr("Generate Video"))
st.sidebar.page_link("pages/02_mix_video.py", label=tr("Mix Video"))
st.sidebar.page_link("pages/02_merge_video.py", label=tr("Merge Video"))
st.sidebar.page_link("pages/03_auto_publish.py", label=tr("Video Auto Publish"))
```

Sources: [pages/common.py:48-52]()

## Language Configuration

Users can change the interface language through the application's configuration settings:

```mermaid
flowchart LR
    A["User"] -->|"Accesses"| B["Base Config Page"]
    B -->|"Contains"| C["Language Dropdown"]
    C -->|"Sets"| D["Current Locale"]
    D -->|"Affects"| E["All UI Text"]
```

Based on the translation file, the language selection option appears as:

```
"Language": "界面语言"
```

This indicates that there is a language selection option in the configuration UI that allows users to switch between available languages.

Sources: [locales/zh-CN.json:6]()

## Translation Coverage

The internationalization system in MoneyPrinterPlus provides translations for a wide range of UI elements:

| Category | Examples | File Reference |
|----------|----------|----------------|
| Navigation | Base Config, Generate Video, Mix Video | [locales/zh-CN.json:2-4]() |
| Configuration | Language, Resource Provider, API Keys | [locales/zh-CN.json:6-16]() |
| Audio Settings | Remote/Local Audio Provider, TTS Settings | [locales/zh-CN.json:18-37]() |
| Video Generation | Subject, Content, Keywords | [locales/zh-CN.json:38-47]() |
| Video Sources | Resource selection | [locales/zh-CN.json:48-49]() |
| Video Captioning | Audio language, voice, speed | [locales/zh-CN.json:51-71]() |
| Subtitles | Font, size, position, color | [locales/zh-CN.json:72-80]() |
| Video Configuration | Layout, FPS, size, effects | [locales/zh-CN.json:82-93]() |
| Process Messages | Generation progress notifications | [locales/zh-CN.json:95-103]() |
| Publishing | Site configuration, upload settings | [locales/zh-CN.json:121-157]() |

Sources: [locales/zh-CN.json:1-158]()

## Adding New Translations

Developers can add support for new languages by following this workflow:

```mermaid
flowchart TD
    A["Create new locale file"] -->|"e.g., fr-FR.json"| B["Place in locales/ directory"]
    C["Copy structure from existing locale"] -->|"e.g., zh-CN.json"| A
    A -->|"Translate all values"| D["Complete translation file"]
    D -->|"Update"| E["Language selection UI"]
    E -->|"Makes available"| F["New language option"]
```

Steps for adding a new language:

1. Create a new JSON file in the `locales/` directory named according to the language code (e.g., `en-US.json`, `fr-FR.json`)
2. Copy the structure from the existing `zh-CN.json` file
3. Translate all values to the target language
4. Ensure the language selection UI includes the new language option

Sources: [locales/zh-CN.json:1-158]()

## Best Practices for Developers

When developing new features for MoneyPrinterPlus, follow these internationalization best practices:

1. **Always use the translation function**: Wrap all user-facing strings with the `tr()` function
   ```python
   # Correct
   st.button(tr("Generate Video"))
   
   # Incorrect
   st.button("Generate Video")
   ```

2. **Add new strings to all locale files**: When adding new UI text, update all language files with the appropriate translations

3. **Use meaningful keys**: Choose clear, descriptive keys that indicate the purpose of the text

4. **Maintain consistent formatting**: Preserve any formatting placeholders in translations

5. **Test with different languages**: Verify that UI layouts work well with different language text lengths

Sources: [pages/common.py:48-52]()

## Related Systems

For information about the user interface that incorporates these translations, see [User Interface](#5).

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.md](docs/en/README.md)
- [docs/jp/README.md](docs/jp/README.md)

</details>



## Purpose and Scope

This document provides advanced techniques and customization options for power users of the MoneyPrinterPlus system. It covers local model integration, advanced video processing workflows, custom configuration, and automated publishing features that extend beyond the basic functionality. For introductory information, see [Overview](#1), and for basic setup instructions, see [Installation and Setup](#3).

## Advanced Configuration Options

MoneyPrinterPlus offers several advanced configuration options beyond the basic settings covered in the [Configuration System](#4) documentation.

### Custom Configuration Files

You can create specialized configuration files for different use cases. The system loads configuration from `config.yml` but also persists session state in `session.yml`.

```yaml
# Example of advanced config.yml settings
llm:
  provider: "ollama"
  api_key: ""
  ollama_model: "llama3"
  ollama_host: "http://localhost:11434"
  
audio:
  provider: "local"
  tts_engine: "chatTTS"
  tts_model_path: "./models/chatTTS/"
  
resource:
  local_resource_path: "./custom_resources/"
  
video:
  custom_transitions_path: "./transitions/"
  codec: "h264"
  preset: "medium"
  advanced_filters: true
```

You can modify these values programmatically or use the UI to persist them to the configuration file.

Sources: [README.md:76-76]()

### Environment Variables

For sensitive data or deployment-specific configurations, you can use environment variables that override the `config.yml` values:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `MPP_RESOURCE_API_KEY` | Override resource provider API key | From config.yml |
| `MPP_LLM_API_KEY` | Override LLM provider API key | From config.yml |
| `MPP_AUDIO_API_KEY` | Override audio service API key | From config.yml |
| `MPP_OUTPUT_DIR` | Custom output directory | ./final |
| `MPP_TEMP_DIR` | Custom temp directory | ./temp |
| `MPP_LOG_LEVEL` | Logging level (INFO, DEBUG, WARNING) | INFO |

Sources: [README.md:323-355]()

## Working with Local Models

One of the most powerful advanced features is the ability to use local models instead of cloud services.

### Local LLM Integration with Ollama

MoneyPrinterPlus can use Ollama to run large language models locally without relying on external APIs.

```mermaid
flowchart TD
    subgraph "Local LLM Processing"
        MPP["MoneyPrinterPlus System"]
        Ollama["Ollama Service"]
        Models["Local Models"]
        
        MPP -->|"1. Request content generation"| Ollama
        Ollama -->|"2. Load model"| Models
        Models -->|"3. Generate content"| Ollama
        Ollama -->|"4. Return generated script"| MPP
    end
    
    subgraph "Configuration Steps"
        Config["config.yml"]
        Config -->|"Set provider: ollama"| MPP
        Config -->|"Set host URL"| MPP
        Config -->|"Set model name"| MPP
    end
```

**Configuration steps:**
1. Install Ollama from https://ollama.ai/
2. Start the Ollama service locally
3. Pull your desired model (e.g., `ollama pull llama3`)
4. Configure MoneyPrinterPlus to use Ollama:
   - Set provider to "ollama"
   - Set the host URL (typically `http://localhost:11434`)
   - Specify the model name

Sources: [README.md:129-129](), [README.md:710-710]()

### Local TTS with ChatTTS and GPT-SoVITS

MoneyPrinterPlus supports local Text-to-Speech models for offline voice generation:

```mermaid
flowchart TD
    subgraph "Text-to-Speech Options"
        direction LR
        MPP["MoneyPrinterPlus"]
        
        subgraph "Local TTS"
            ChatTTS["ChatTTS"]
            GPTSOVITS["GPT-SoVITS"]
            CosyVoice["CosyVoice"]
        end
        
        subgraph "Remote TTS"
            Azure["Azure TTS"]
            Ali["Ali Cloud TTS"]
            Tencent["Tencent TTS"]
        end
        
        MPP -->|"Configure in UI"| LocalTTS["Local TTS"]
        MPP -->|"Configure in UI"| RemoteTTS["Remote TTS"]
        
        LocalTTS --> ChatTTS
        LocalTTS --> GPTSOVITS
        LocalTTS --> CosyVoice
        
        RemoteTTS --> Azure
        RemoteTTS --> Ali
        RemoteTTS --> Tencent
    end
```

**Setup for ChatTTS:**
1. Install ChatTTS dependencies
2. Download ChatTTS model files to the specified directory
3. Set audio provider to "local" and TTS engine to "chatTTS" in your configuration

**Setup for GPT-SoVITS:**
1. Install GPT-SoVITS and its dependencies
2. Download model files
3. Configure to use the GPT-SoVITS engine

Sources: [README.md:106-106](), [README.md:166-166](), [README.md:167-167](), [README.md:168-168](), [README.md:193-193]()

### Local Speech Recognition with FasterWhisper

For transcription and subtitle generation, you can use FasterWhisper locally:

```mermaid
flowchart LR
    Video["Input Video/Audio"]
    FasterWhisper["FasterWhisper Engine"]
    SenseVoice["SenseVoice"]
    Subtitles["Generated Subtitles"]
    
    Video -->|"Audio extraction"| FasterWhisper
    Video -->|"Alternative engine"| SenseVoice
    FasterWhisper -->|"Transcription"| Subtitles
    SenseVoice -->|"Transcription"| Subtitles
```

To use FasterWhisper:
1. Install FasterWhisper dependencies
2. Download the model of your choice (tiny, base, small, medium, large)
3. Configure the system to use FasterWhisper for speech recognition

Sources: [README.md:132-132](), [README.md:167-167](), [README.md:194-194]()

## Advanced Video Processing

### Custom Video Transitions

MoneyPrinterPlus supports 30+ video transitions and effects that can be enabled and customized:

| Transition Type | Description | When to Use |
|-----------------|-------------|------------|
| Fade | Smooth fade between clips | General purpose, professional look |
| Wipe | One scene wipes away to reveal another | Dynamic transitions |
| Dissolve | Gradual blending of two scenes | Soft transitions between related content |
| Zoom | Zooms in/out between scenes | Emphasis or de-emphasis |
| Slide | Scenes slide in/out of frame | Fast-paced content transitions |
| Pixelate | Pixelates one scene into another | Tech-themed content |
| Glitch | Digital glitch effect between scenes | Modern, tech, or edgy content |

You can specify these transitions in the UI or in your configuration files.

Sources: [README.md:206-206]()

### Batch Video Processing Workflows

For advanced batch processing, you can configure multiple video segments with their own resources and texts:

```mermaid
flowchart TD
    subgraph "Batch Processing Workflow"
        Config["Configuration"]
        Resources["Resource Directories"]
        TextFiles["Text Files"]
        
        Config --> VideoMixer["VideoMixService"]
        Resources -->|"Resource paths"| VideoMixer
        TextFiles -->|"Script content"| VideoMixer
        
        VideoMixer -->|"Process videos"| GenerateVideos["Generate multiple videos"]
        GenerateVideos --> FinalVideos["Final Videos (up to 100)"]
    end
```

The system can generate up to 100 videos in a single batch with different combinations of:
- Video segments from different source directories
- Random text selections from text files for each segment
- Different transitions between segments
- Various voice options

Sources: [README.md:139-147](), [README.md:452-457](), [README.md:478-494](), [README.md:491-493]()

## Using Local Resources

### Local Video and Image Resources

Instead of using online resources, you can use your local media files:

```mermaid
flowchart TD
    subgraph "Resource Selection Flow"
        direction LR
        ResourceSrc["Resource Source"]
        
        ResourceSrc -->|"Online API"| OnlineAPI["Pexels/Pixabay API"]
        ResourceSrc -->|"Local files"| LocalFiles["Local Media Files"]
        
        OnlineAPI --> VideoProcessing["Video Processing"]
        LocalFiles --> VideoProcessing
        
        LocalFiles -->|"MP4 files"| VideoFiles["Video Files"]
        LocalFiles -->|"JPG/PNG files"| ImageFiles["Image Files"]
        
        VideoFiles --> VideoProcessing
        ImageFiles --> VideoProcessing
    end
```

To use local resources:
1. Organize your media files in directories (one directory per video segment)
2. Configure the system to use local resources instead of online APIs
3. Point each segment to its corresponding resource directory

The system supports various media formats:
- Video: MP4, MOV, AVI
- Images: JPG, PNG (will be converted to video segments)

Sources: [README.md:198-198](), [README.md:419-421](), [README.md:452-457]()

## Automated Publishing

MoneyPrinterPlus can automatically publish videos to various platforms:

```mermaid
flowchart TD
    subgraph "Automated Publishing System"
        Videos["Generated Videos"]
        TextFiles["Video Metadata"]
        
        Videos --> Publisher["PublisherService"]
        TextFiles --> Publisher
        
        subgraph "Browser Automation"
            Selenium["Selenium"]
            ChromeDriver["ChromeDriver"]
            GeckoDriver["GeckoDriver"]
            
            Selenium --> ChromeDriver
            Selenium --> GeckoDriver
        end
        
        Publisher --> Selenium
        
        subgraph "Publishing Platforms"
            Douyin["Douyin"]
            Kuaishou["Kuaishou"]
            Xiaohongshu["Xiaohongshu"]
            VideoNumber["Video Number"]
            Bilibili["Bilibili"]
        end
        
        Selenium --> Douyin
        Selenium --> Kuaishou
        Selenium --> Xiaohongshu
        Selenium --> VideoNumber
        Selenium --> Bilibili
    end
```

### Setting Up Browser Automation

To use the automatic publishing feature:

1. **Chrome Configuration**:
   - Install Chrome browser
   - Download appropriate ChromeDriver version
   - Start Chrome in debug mode with `--remote-debugging-port=9222`

2. **Firefox Configuration**:
   - Install Firefox browser
   - Download appropriate geckodriver version
   - Start Firefox with `-marionette -start-debugger-server 2828`

3. **Prepare Video Content**:
   - Each video should have a corresponding text file with title and description
   - The first line of the text file is used as the video title

Sources: [README.md:598-612](), [README.md:655-666](), [README.md:704-721]()

### Advanced Publishing Options

| Platform | Features | Advanced Options |
|----------|----------|------------------|
| Douyin | Video upload, metadata, tags | Collection selection, scheduled posting |
| Kuaishou | Video upload, domain selection | Custom categories, audience targeting |
| Xiaohongshu | Video upload, topic selection | Custom locations, product links |
| Video Number | Video upload, visibility options | Advanced privacy controls |
| Bilibili | Video upload, category selection | Custom partitions, timed release |

Sources: [README.md:709-715](), [README.md:725-735]()

## Advanced Audio Processing

### Voice Cloning with GPT-SoVITS

For advanced voice customization, MoneyPrinterPlus integrates with GPT-SoVITS for voice cloning:

```mermaid
flowchart LR
    subgraph "Voice Cloning Process"
        direction TB
        RefAudio["Reference Audio"]
        TextInput["Text Input"]
        
        RefAudio --> GPTSOVITS["GPT-SoVITS Engine"]
        TextInput --> GPTSOVITS
        
        GPTSOVITS --> VoiceModel["Voice Model"]
        VoiceModel --> TTS["Text-to-Speech"]
        
        TTS --> GeneratedAudio["Generated Audio"]
    end
```

To use GPT-SoVITS for voice cloning:
1. Set up GPT-SoVITS with reference audio samples
2. Train a voice model based on your samples
3. Configure MoneyPrinterPlus to use your custom voice model
4. Apply the voice to your video generation workflow

Sources: [README.md:108-108](), [README.md:168-168]()

### Multi-language Support

MoneyPrinterPlus supports 100+ different voices across multiple languages:

| Language | Available Voices | Support Level |
|----------|------------------|--------------|
| English | 30+ | Full Support |
| Chinese | 40+ | Full Support |
| Japanese | 10+ | Full Support |
| Korean | 10+ | Full Support |
| French | 5+ | Full Support |
| German | 5+ | Full Support |
| Spanish | 5+ | Full Support |
| Other | 20+ | Varies |

To use different languages:
1. Select the appropriate language in the UI
2. Choose from available voices for that language
3. Adjust speaking rate and style as needed

Sources: [README.md:204-204](), [README.md:529-530]()

## Advanced Integration with External Systems

### Custom LLM Providers

The system supports various LLM providers beyond the default options:

```mermaid
flowchart TD
    subgraph "LLM Provider Integration"
        direction LR
        MPP["MoneyPrinterPlus"]
        
        MPP --> LLMSelect["LLM Provider Selection"]
        
        LLMSelect --> OpenAI["OpenAI"]
        LLMSelect --> Azure["Azure OpenAI"]
        LLMSelect --> Kimi["Kimi/Moonshot"]
        LLMSelect --> Baichuan["Baichuan"]
        LLMSelect --> Qianfan["Baidu Qianfan"]
        LLMSelect --> Tongyi["Tongyi Qwen"]
        LLMSelect --> DeepSeek["DeepSeek"]
        LLMSelect --> Ollama["Ollama (Local)"]
        LLMSelect --> Custom["Custom Provider"]
    end
```

To integrate a custom LLM provider:
1. Implement the provider interface
2. Add configuration options in the UI
3. Update the `config.yml` file with your provider details

Sources: [README.md:199-199](), [README.md:368-380]()

## Performance Optimization

### Resource Usage Management

For systems with limited resources or for batch processing large volumes:

| Setting | Description | Default | Advanced Usage |
|---------|-------------|---------|---------------|
| Concurrency | Number of concurrent video processes | 1 | Increase on powerful systems |
| Resolution | Video output resolution | 1080p | Reduce for faster processing |
| Frame Rate | Video frame rate | 30fps | Lower for less resource usage |
| Codec | Video codec | h264 | Use hardware acceleration |
| Temp Storage | Temporary file storage | ./temp | Use RAM disk for speed |

Sources: [README.md:397-408]()

### Batch Processing Optimization

For large batch processing jobs:
- Split batches into smaller groups of 10-20 videos
- Process batches sequentially to avoid memory issues
- Use lower resolution for draft versions
- Enable hardware acceleration when available

Sources: [README.md:491-493]()

## Conclusion

The advanced features in MoneyPrinterPlus offer significant customization and automation capabilities for power users. By leveraging local models, custom resources, and automated publishing, you can create sophisticated video generation workflows tailored to your specific needs.

For specific technical issues or questions, refer to the [Common Issues and Solutions](#FAQ) documentation.