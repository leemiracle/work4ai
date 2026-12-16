<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 1 ShortGPT Overview · fetched 2026-11-17 -->

# ShortGPT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGES.txt](CHANGES.txt)
- [README.md](README.md)
- [setup.py](setup.py)
- [shortGPT/config/api_db.py](shortGPT/config/api_db.py)
- [shortGPT/editing_framework/editing_steps/show_watermark.json](shortGPT/editing_framework/editing_steps/show_watermark.json)
- [shortGPT/editing_framework/flows/build_reddit_image.json](shortGPT/editing_framework/flows/build_reddit_image.json)

</details>



## Introduction

ShortGPT is an AI-powered automation framework designed to streamline the creation of video and short-form content. This framework provides a comprehensive solution for automating various aspects of content creation, from script generation and footage sourcing to voiceover synthesis and video editing.

This document provides an overview of the ShortGPT system, explaining its core functionality, architecture, and key components. For detailed installation instructions, please refer to [Installation Guide](#1.1), and for getting started, see the [Quick Start Guide](#1.2).

Sources: [README.md:1-33]()

## Key Features

ShortGPT simplifies content creation with the following features:

- **Automated editing framework**: A structured system that streamlines video creation through LLM-oriented video editing language
- **Script generation**: AI-powered content creation for various types of videos
- **Voiceover synthesis**: Multi-language support using ElevenLabs and EdgeTTS
- **Caption generation**: Automatic generation and timing of video captions
- **Asset sourcing**: Integration with external APIs like Pexels and Bing to source images and video footage
- **Persistency**: Long-term storage of content creation variables using TinyDB

The framework supports over 30 languages and is designed to automate popular content formats such as YouTube shorts and TikTok videos.

Sources: [README.md:46-62](), [setup.py:24-41]()

## System Architecture

ShortGPT follows a modular architecture designed for flexibility and extensibility. Below is a high-level overview of the system:

### Core Architecture Overview

```mermaid
graph TD
    User["User Input"] --> GradioUI["Gradio UI"]
    GradioUI --> ContentEngines["Content Engines"]
    
    subgraph "ContentEngines"
        AbstractEngine["AbstractContentEngine"] --> ShortEngine["ContentShortEngine"]
        AbstractEngine --> VideoEngine["ContentVideoEngine"]
        AbstractEngine --> TranslationEngine["ContentTranslationEngine"]
        ShortEngine --> RedditEngine["RedditShortEngine"]
        ShortEngine --> FactsEngine["FactsShortEngine"]
    end
    
    ContentEngines --> Services["Service Layer"]
    
    subgraph "Services"
        GPT["GPT Module"]
        Voice["Voice Modules"]
        AssetDB["AssetDatabase"]
        EditEngine["Editing Engine"]
    end
    
    GPT --> LLMAPI["LLM APIs (OpenAI/Gemini)"]
    Voice --> TTSAPI["TTS Services (ElevenLabs/EdgeTTS)"]
    AssetDB --> MediaAPI["Media Sources (Pexels/Bing)"]
    EditEngine --> CoreEditing["CoreEditingEngine"]
```

Sources: [README.md:89-101](), [shortGPT/config/api_db.py:1-38]()

### Content Creation Pipeline

```mermaid
flowchart LR
    Input["User Input"] --> ContentEngine["Content Engine"]
    ContentEngine --> ScriptGen["Script Generation"]
    ScriptGen --> VoiceGen["Voice Generation"]
    VoiceGen --> Editing["Video Editing"]
    
    AssetSearch["Asset Search"] --> AssetDB["AssetDatabase"]
    AssetDB --> Editing
    
    Editing --> FinalVideo["Final Video"]
    ScriptGen --> MetadataGen["Metadata Generation"]
    MetadataGen --> YTMetadata["Platform Metadata"]
```

Sources: [README.md:46-62](), [README.md:89-101]()

## Core Components

ShortGPT consists of several key components that work together to automate content creation:

### Content Engines

The content engines are the central components of ShortGPT, each designed for different types of content:

1. **ContentShortEngine**: Creates short-form videos (like TikTok, Reels, Shorts)
2. **ContentVideoEngine**: Handles longer-form video content
3. **ContentTranslationEngine**: Translates and dubs videos into different languages

These engines inherit from the `AbstractContentEngine` base class and manage the entire content creation process from script generation to final rendering.

Sources: [README.md:91-96](), [CHANGES.txt:17-19]()

### Editing Framework

The editing framework uses a JSON-based schema to define how videos are assembled. The framework:

1. Breaks down editing into manageable blocks
2. Uses a structured format understandable by LLMs
3. Executes the editing process through the `CoreEditingEngine`

Here's an example of how editing steps are defined in JSON:

```mermaid
graph TD
    EditingSchema["Editing Schema (JSON)"] --> EditingSteps["Editing Steps"]
    EditingSteps --> ShowWatermark["SHOW_WATERMARK"]
    EditingSteps --> AddBackgroundFootage["ADD_BACKGROUND_FOOTAGE"]
    EditingSteps --> AddCaptions["ADD_CAPTIONS"]
    EditingSteps --> AddAudio["ADD_AUDIO"]
    
    EditingSchema --> CoreEditingEngine["CoreEditingEngine"]
    CoreEditingEngine --> FinalVideo["Final Video"]
```

The editing framework supports various editing operations including text overlays, watermarks, and complex scene compositions.

Sources: [README.md:97-98](), [shortGPT/editing_framework/editing_steps/show_watermark.json:1-31](), [shortGPT/editing_framework/flows/build_reddit_image.json:1-98]()

### Asset Management

ShortGPT includes a robust asset management system called `AssetDatabase` that handles:

1. Local and remote asset storage and retrieval
2. Integration with external media APIs (Pexels, Bing)
3. Asset categorization and persistence

Assets can include videos, images, audio files, and templates that are used during the content creation process.

Sources: [README.md:59](), [CHANGES.txt:12-13]()

### Voice and Audio Processing

The framework supports multiple voice synthesis options:

1. **ElevenLabs**: High-quality voice synthesis (requires API key)
2. **EdgeTTS**: Microsoft's free TTS service with broad language support

Voice modules handle text-to-speech conversion and support over 30 languages.

Sources: [README.md:52-55](), [CHANGES.txt:19](), [shortGPT/config/api_db.py:7-10]()

### LLM Integration

ShortGPT integrates with Large Language Models (LLMs) for content generation:

1. **OpenAI GPT**: Used for script generation and content creation
2. **Gemini**: Alternative LLM option

These integrations power the automated content creation process by generating scripts, prompts, and metadata.

Sources: [README.md:51-52](), [shortGPT/config/api_db.py:7-8]()

## API Key Management

ShortGPT uses a centralized API key management system to handle authentication with external services:

1. Keys can be stored in environment variables or in a local database
2. Supported services include OpenAI, Gemini, ElevenLabs, and Pexels
3. Keys are accessed through the `ApiKeyManager` class

```mermaid
graph TD
    User["User"] --> ConfigUI["Configuration UI"]
    ConfigUI --> APIKeyManager["ApiKeyManager"]
    APIKeyManager --> EnvVars["Environment Variables"]
    APIKeyManager --> DatabaseStorage["TinyMongo Database"]
    APIKeyManager --> ExternalServices["External Services"]
```

Sources: [shortGPT/config/api_db.py:1-38]()

## Technology Stack

ShortGPT is built on the following technologies:

| Technology | Purpose |
|------------|---------|
| MoviePy | Video editing and rendering |
| OpenAI / Gemini | Content generation and script creation |
| ElevenLabs | High-quality voice synthesis |
| EdgeTTS | Free alternative voice synthesis |
| Pexels API | Background footage sourcing |
| Bing Image API | Image sourcing |
| TinyDB | Persistence and data storage |
| Gradio | User interface |

Sources: [README.md:106-122](), [setup.py:24-41]()

## Repository Structure

ShortGPT follows a modular design with several key directories:

```mermaid
graph TD
    ShortGPT["ShortGPT Repository"] --> Config["config/ (API management)"]
    ShortGPT --> Database["database/ (Persistence)"]
    ShortGPT --> Editing["editing_framework/ (Video editing)"]
    ShortGPT --> Engine["engine/ (Content engines)"]
    ShortGPT --> Audio["audio/ (Voice modules)"]
    ShortGPT --> Assets["assets/ (Asset handling)"]
    ShortGPT --> UI["UI components"]
```

Sources: [.gitignore:1-31](), [setup.py:1-51]()

## Use Cases

ShortGPT is designed to automate several content creation workflows:

1. **Short-form content**: Creating TikTok/YouTube Shorts videos
2. **Long-form videos**: Generating informational videos with sourced footage
3. **Video translation**: Dubbing existing videos into different languages
4. **Content repurposing**: Converting text content to video format

Sources: [README.md:48-49]()

## Conclusion

ShortGPT provides a comprehensive framework for automating video content creation through AI. By combining content engines, an editing framework, voice synthesis, and asset management, it streamlines the process from script to final video. The modular architecture allows for customization and extension to suit various content creation needs.

For installation instructions, see the [Installation Guide](#1.1), and to begin creating content, refer to the [Quick Start Guide](#1.2).

---

