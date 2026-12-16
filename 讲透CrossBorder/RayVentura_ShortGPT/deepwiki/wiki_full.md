# Page: ShortGPT Overview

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README-Docker.md](README-Docker.md)
- [gui/gui_gradio.py](gui/gui_gradio.py)
- [installation-notes.md](installation-notes.md)
- [requirements.txt](requirements.txt)
- [shortGPT/gpt/gpt_utils.py](shortGPT/gpt/gpt_utils.py)

</details>



This document provides comprehensive instructions for installing and configuring ShortGPT, an AI-powered framework for automating video and short content creation. For information about using ShortGPT after installation, see the [Quick Start Guide](#1.2).

## Overview

ShortGPT can be installed through three primary methods:

1. **Docker installation** (recommended)
2. **Google Colab** (for users who cannot run Docker)
3. **Manual installation** from source (for advanced users)

The following diagram shows the installation options and basic system architecture:

```mermaid
flowchart TD
    subgraph "Installation Options"
        Docker["Docker Container"]
        Colab["Google Colab"]
        Manual["Manual Installation"]
    end

    subgraph "ShortGPT System"
        UI["Gradio UI\nPort: 31415"]
        Engines["Content Engines"]
        LLM["LLM Integration\n(OpenAI/Gemini)"]
        TTS["Voice Modules\n(ElevenLabs/EdgeTTS)"]
        Assets["Asset Management"]
        Editor["Editing Framework"]
    end

    Docker --> UI
    Colab --> UI
    Manual --> UI
    
    UI --> Engines
    Engines --> LLM
    Engines --> TTS
    Engines --> Assets
    Engines --> Editor
```

Sources: [Dockerfile](). [gui/gui_gradio.py:32-37]()

## System Requirements

Before installing ShortGPT, ensure your system meets these requirements:

| Component | Requirement |
|-----------|-------------|
| Python    | Version 3.10 |
| FFmpeg    | Version 4.2.3 recommended |
| Storage   | Sufficient for video assets and output files |
| API Keys  | OpenAI/Gemini and optionally ElevenLabs, Pexels |

Sources: [Dockerfile:2-3](). [requirements.txt]()

## Installation Methods

### 1. Docker Installation (Recommended)

Docker provides the simplest and most consistent way to install and run ShortGPT.

#### Step 1: Install Docker

Follow the [official Docker installation guide](https://docs.docker.com/get-docker/) for your operating system if you don't already have Docker installed.

#### Step 2: Create Environment File

Create a `.env` file in your project directory with your API keys:

```
GEMINI_API_KEY=put_your_gemini_api_key_here
OPENAI_API_KEY=sk-_put_your_openai_api_key_here
ELEVENLABS_API_KEY=put_your_eleven_labs_api_key_here
PEXELS_API_KEY=put_your_pexels_api_key_here
```

#### Step 3: Build and Run Docker Container

```bash
docker build -t short_gpt_docker:latest .
docker run -p 31415:31415 --env-file .env short_gpt_docker:latest
```

Once running, access the ShortGPT UI at: http://localhost:31415

Sources: [README-Docker.md:1-22](). [Dockerfile]()

### 2. Google Colab Option

If you cannot run Docker, you can use ShortGPT through Google Colab. The ShortGPT repository includes Colab notebooks for this purpose.

**Note:** Specific instructions for Colab setup are available in the repository's Colab notebooks. For more details on deployment options including Colab, see [Deployment Options](#10.2).

Sources: [installation-notes.md:4](). [gui/gui_gradio.py:30-37]()

### 3. Manual Installation (Debian 11 x64)

For users who need to install ShortGPT from scratch, here are the steps for installation on Debian 11 x64.

#### Step 1: Install System Dependencies

```bash
sudo apt update && sudo apt upgrade 
sudo apt install wget git libltdl-dev libjpeg-dev libpng-dev libtiff-dev libgif-dev libfreetype6-dev liblcms2-dev libxml2-dev wget build-essential libncursesw5-dev libssl-dev libsqlite3-dev tk-dev libgdbm-dev libc6-dev libbz2-dev libffi-dev zlib1g-dev
```

#### Step 2: Install Python 3.10

```bash
wget https://www.python.org/ftp/python/3.10.3/Python-3.10.3.tgz 
tar xzf Python-3.10.3.tgz 
cd Python-3.10.3 
./configure --enable-optimizations
make install
```

Verify the installation:
```bash
python3.10 -V
```

#### Step 3: Install FFmpeg 4.2.3

ShortGPT requires this specific version of FFmpeg:

```bash
sudo apt update
sudo apt build-dep ffmpeg
git clone https://git.ffmpeg.org/ffmpeg.git
cd ffmpeg
git checkout n4.2.3
./configure --enable-gpl --enable-version3 --enable-sdl2 --enable-fontconfig --enable-gnutls --enable-iconv --enable-libass --enable-libdav1d --enable-libbluray --enable-libfreetype --enable-libmp3lame --enable-libopencore-amrnb --enable-libopencore-amrwb --enable-libopenjpeg --enable-libopus --enable-libshine --enable-libsnappy --enable-libsoxr --enable-libtheora --enable-libtwolame --enable-libvpx --enable-libwavpack --enable-libwebp --enable-libx264 --enable-libx265 --enable-libxml2 --enable-lzma --enable-zlib --enable-gmp --enable-libvidstab --enable-libvorbis --enable-libvo-amrwbenc --enable-libmysofa --enable-libspeex --enable-libxvid --enable-libaom --enable-libmfx --enable-avisynth --enable-libopenmpt --enable-shared --disable-static
make -j$(nproc)
sudo make install
```

Verify FFmpeg installation:
```bash
ffmpeg -version
```

If you encounter "libavdevice.so.58" errors:
```bash
echo 'export LD_LIBRARY_PATH=/usr/local/lib:/usr/local/lib64/:/usr/local/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH' >> ~/.bashrc
source ~/.bashrc
```

#### Step 4: Clone and Install ShortGPT

```bash
git clone https://github.com/RayVentura/ShortGPT.git
cd ShortGPT
pip3.10 install -r requirements.txt
pip3.10 install -U openai-whisper
```

Sources: [installation-notes.md:31-130](). [requirements.txt]()

## API Key Configuration

ShortGPT requires at least one of the following LLM API keys to function:
- OpenAI API key
- Gemini API key

Additionally, these optional API keys improve functionality:
- ElevenLabs API key (for premium voice generation)
- Pexels API key (for stock video/image assets)

The following diagram shows how API keys are managed and used within the system:

```mermaid
flowchart TD
    subgraph "API Key Configuration"
        dotenv[".env File"]
        ConfigUI["Configuration UI Tab"]
    end

    subgraph "API Key Management"
        ApiKeyManager["ApiKeyManager\nClass"]
    end

    subgraph "Content Generation Components"
        LLM_Module["LLM Integration\nllm_completion()"]
        VoiceModule["Voice Modules"]
        AssetModule["Asset Management"]
    end

    dotenv --> ApiKeyManager
    ConfigUI --> ApiKeyManager
    ApiKeyManager --> LLM_Module
    ApiKeyManager --> VoiceModule
    ApiKeyManager --> AssetModule
```

Sources: [shortGPT/gpt/gpt_utils.py:72-85](). [installation-notes.md:8-15]()

### Setting API Keys

You can set API keys through the following methods:

1. **Environment Variables**: Set the keys in your `.env` file or as system environment variables
2. **Configuration UI**: After installation, configure the keys through the Configuration UI tab

Sources: [README-Docker.md:3-11](). [shortGPT/gpt/gpt_utils.py:73-74]()

## Verifying Installation

After installing ShortGPT, verify your installation:

1. Ensure the Gradio UI is accessible at http://localhost:31415
2. Navigate to the Configuration tab to verify API key configuration
3. Check that you can access the Content Automation and Asset Library tabs

If you're using Docker, you should see log output confirming that the server is running:

```
********************* STARTING SHORTGPT **********************

ShortGPT is running here 👉 http://localhost:31415

********************* STARTING SHORTGPT **********************
```

Sources: [gui/gui_gradio.py:33-36]()

## Troubleshooting

Common installation issues:

| Issue | Solution |
|-------|----------|
| FFmpeg version problems | Ensure you're using version 4.2.3 or compatible |
| Missing API keys | Configure either OpenAI or Gemini API key |
| Port 31415 unavailable | Change the port in Docker run command or in the code |
| LLM API errors | Verify API key validity and network connectivity |

For more complex issues, check the ShortGPT GitHub repository's Issues section.

## Next Steps

After successfully installing ShortGPT, proceed to the [Quick Start Guide](#1.2) to learn how to create your first automated content.

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs/api-key-manager.mdx](docs/docs/api-key-manager.mdx)
- [docs/docs/getting-started.mdx](docs/docs/getting-started.mdx)
- [docs/src/components/Home.js](docs/src/components/Home.js)
- [fonts/LuckiestGuy-Regular.ttf](fonts/LuckiestGuy-Regular.ttf)
- [fonts/ObelixProB-cyr.ttf](fonts/ObelixProB-cyr.ttf)
- [fonts/Roboto-Bold.ttf](fonts/Roboto-Bold.ttf)
- [shortGPT/editing_framework/editing_steps/show_watermark.json](shortGPT/editing_framework/editing_steps/show_watermark.json)
- [shortGPT/editing_framework/flows/build_reddit_image.json](shortGPT/editing_framework/flows/build_reddit_image.json)

</details>



This guide provides step-by-step instructions for creating your first piece of automated content with ShortGPT. It assumes that you have already installed ShortGPT and its dependencies. If you haven't done so yet, please refer to the [Installation Guide](#1.1).

## Overview of ShortGPT Content Creation Process

ShortGPT automates the entire content creation pipeline from script generation to final video rendering. The basic workflow involves:

```mermaid
flowchart LR
    Config["1. Configure APIs"] --> Assets["2. Add Media Assets"]
    Assets --> Voice["3. Setup Voice Module"]
    Voice --> Engine["4. Initialize Content Engine"]
    Engine --> Generate["5. Generate Content"]
    Generate --> Output["6. Get Final Video"]
```

Sources:
- [README.md:46-62]()
- System Architecture Diagrams

## Setting Up API Keys

Before using ShortGPT, you need to set up API keys for the external services it relies on.

```mermaid
flowchart TD
    subgraph "ApiKeyManager Setup"
        SetOpenAI["ApiKeyManager.set_api_key(ApiProvider.OPENAI)"]
        SetElevenLabs["ApiKeyManager.set_api_key(ApiProvider.ELEVEN_LABS)"]
        SetPexels["ApiKeyManager.set_api_key(ApiProvider.PEXELS)"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        ElevenLabs["ElevenLabs API"]
        Pexels["Pexels API"]
    end
    
    SetOpenAI --> OpenAI
    SetElevenLabs --> ElevenLabs
    SetPexels --> Pexels
```

Here's how to set up your API keys:

```python
from shortGPT.config.api_db import ApiKeyManager, ApiProvider

# Required: Set your OpenAI API key (for script generation)
ApiKeyManager.set_api_key(ApiProvider.OPENAI, "your_openai_key")

# Optional but recommended: Set ElevenLabs API key (for better voice quality)
ApiKeyManager.set_api_key(ApiProvider.ELEVEN_LABS, "your_eleven_labs_key")

# Optional: Set Pexels API key (for sourcing images and videos)
ApiKeyManager.set_api_key(ApiProvider.PEXELS, "your_pexels_key")
```

Sources:
- [docs/docs/api-key-manager.mdx:10-51]()
- [README.md:109-117]()

## Adding Assets to the AssetDatabase

ShortGPT needs media assets for creating videos. You can add both local and remote assets to the AssetDatabase.

```mermaid
flowchart TD
    subgraph "AssetDatabase Methods"
        AddRemote["AssetDatabase.add_remote_asset()"]
        AddLocal["AssetDatabase.add_local_asset()"]
    end
    
    subgraph "Asset Types" 
        BgVideo["AssetType.BACKGROUND_VIDEO"]
        BgMusic["AssetType.BACKGROUND_MUSIC"] 
        Audio["AssetType.AUDIO"]
        Image["AssetType.IMAGE"]
    end
    
    AddRemote --> BgVideo
    AddRemote --> BgMusic
    AddLocal --> Audio
    AddLocal --> Image
```

Here's how to add assets:

```python
from shortGPT.config.asset_db import AssetDatabase, AssetType

# Add a remote background video (from YouTube)
AssetDatabase.add_remote_asset("minecraft background", AssetType.BACKGROUND_VIDEO, 
                              "https://www.youtube.com/watch?v=Pt5_GSKIWQM")

# Add a remote background music track
AssetDatabase.add_remote_asset('chill music', AssetType.BACKGROUND_MUSIC, 
                              "https://www.youtube.com/watch?v=uUu1NcSHg2E")

# Add a local audio file
AssetDatabase.add_local_asset('my_voiceover', AssetType.AUDIO, "./voiceover.mp3")

# Add a local image
AssetDatabase.add_local_asset('logo', AssetType.IMAGE, "./my_logo.png")
```

Sources:
- [docs/docs/getting-started.mdx:28-30]()
- [README.md:59-62]()

## Configuring a Voice Module

ShortGPT supports two voice synthesis options:

1. **ElevenLabs** (premium option with higher quality)
2. **EdgeTTS** (free option with good quality)

```mermaid
classDiagram
    class VoiceModule {
        +generate_voice()
    }
    
    class ElevenLabsVoiceModule {
        +api_key: string
        +voiceName: string
        +generate_voice(text, output_path)
    }
    
    class EdgeTTSVoiceModule {
        +voice_name: string
        +generate_voice(text, output_path)
    }
    
    VoiceModule <|-- ElevenLabsVoiceModule
    VoiceModule <|-- EdgeTTSVoiceModule
```

Setting up a voice module:

```python
from shortGPT.audio.eleven_voice_module import ElevenLabsVoiceModule
from shortGPT.audio.edge_voice_module import EdgeTTSVoiceModule, EDGE_TTS_VOICENAME_MAPPING
from shortGPT.config.languages import Language

# Option 1: ElevenLabs (premium quality)
eleven_labs_key = ApiKeyManager.get_api_key(ApiProvider.ELEVEN_LABS)
voice_module = ElevenLabsVoiceModule(api_key=eleven_labs_key, voiceName="Chris")

# Option 2: EdgeTTS (free)
voice_name = EDGE_TTS_VOICENAME_MAPPING[Language.ENGLISH]['male']
voice_module = EdgeTTSVoiceModule(voice_name)
```

Sources:
- [docs/docs/getting-started.mdx:32-40]()
- [README.md:113-117]()

## Creating Your First Content

Now you're ready to create your first piece of content. ShortGPT offers several content engines, each designed for specific types of content:

| Engine | Purpose | Best For |
|--------|---------|----------|
| FactsShortEngine | Creates shorts about interesting facts | Educational content, trivia |
| RedditShortEngine | Creates shorts from Reddit content | Reddit stories, AITA |
| ContentVideoEngine | Creates longer-form videos | Tutorials, explanations |
| ContentTranslationEngine | Translates and dubs videos | Multi-language content |

In this guide, we'll use the `FactsShortEngine` to create a short video about scientific facts:

```python
from shortGPT.engine.facts_short_engine import FactsShortEngine
from shortGPT.config.languages import Language

# Configure the Content Engine
facts_engine = FactsShortEngine(
    voiceModule=voice_module,                     # Voice module from previous step
    facts_type="Interesting scientific facts",    # Topic for the video
    background_video_name="minecraft background", # Name in AssetDatabase
    background_music_name='chill music',          # Name in AssetDatabase
    num_images=5,                                 # Number of images to include
    language=Language.ENGLISH                     # Content language
)

# Generate Content (this will take some time)
for step_num, step_logs in facts_engine.makeContent():
    print(f"Step {step_num}: {step_logs}")

# Get the path to the final video
output_path = facts_engine.get_video_output_path()
print(f"Video created at: {output_path}")
```

Sources:
- [docs/docs/getting-started.mdx:42-56]()
- [README.md:91-95]()

## Understanding the Content Creation Process

When you run `makeContent()`, ShortGPT performs a series of automated steps:

```mermaid
sequenceDiagram
    participant User
    participant Engine as FactsShortEngine
    participant LLM as OpenAI/GPT
    participant Voice as VoiceModule
    participant Assets as AssetDatabase
    participant Editor as CoreEditingEngine

    User->>Engine: Initialize with parameters
    User->>Engine: makeContent()
    
    Engine->>LLM: Generate facts script
    LLM-->>Engine: Return script
    
    Engine->>Voice: Convert script to speech
    Voice-->>Engine: Return audio file
    
    Engine->>LLM: Generate image prompts
    LLM-->>Engine: Return prompts
    
    Engine->>Assets: Fetch background video
    Assets-->>Engine: Return video
    
    Engine->>Assets: Fetch background music
    Assets-->>Engine: Return music
    
    Engine->>Editor: Create editing instructions
    Editor->>Editor: Apply captions
    Editor->>Editor: Add background
    Editor->>Editor: Synchronize audio
    
    Editor-->>Engine: Return edited video
    Engine-->>User: Content creation complete
```

Sources:
- System Architecture Diagrams
- [README.md:91-102]()

## Code to Content Mapping

This diagram illustrates how natural language requests map to ShortGPT code entities:

```mermaid
flowchart TD
    subgraph "User Requests (Natural Language)"
        Topic["Content topic: 'Interesting facts about space'"]
        Voice["Voice: 'Male English voice'"]
        Background["Background: 'Space video'"]
        Music["Music: 'Ambient music'"]
    end

    subgraph "ShortGPT Code Implementation"
        FactsEngine["FactsShortEngine(facts_type='Interesting facts about space')"]
        VoiceModule["EdgeTTSVoiceModule(EDGE_TTS_VOICENAME_MAPPING[Language.ENGLISH]['male'])"]
        AssetDB1["AssetDatabase.add_remote_asset('space video', AssetType.BACKGROUND_VIDEO, url)"]
        AssetDB2["AssetDatabase.add_remote_asset('ambient music', AssetType.BACKGROUND_MUSIC, url)"]
    end
    
    Topic --> FactsEngine
    Voice --> VoiceModule
    Background --> AssetDB1
    Music --> AssetDB2
```

Sources:
- [docs/docs/getting-started.mdx:15-56]()
- System Architecture Diagrams

## Using Other Content Engines

### RedditShortEngine

To create a short video from a Reddit post:

```python
from shortGPT.engine.reddit_short_engine import RedditShortEngine

reddit_engine = RedditShortEngine(
    voiceModule=voice_module,
    reddit_url="https://www.reddit.com/r/AmItheAsshole/comments/example_post",
    background_video_name="minecraft background",
    background_music_name='chill music',
    language=Language.ENGLISH
)

# Generate content
for step_num, step_logs in reddit_engine.makeContent():
    print(f"Step {step_num}: {step_logs}")

output_path = reddit_engine.get_video_output_path()
```

### ContentVideoEngine

For longer-form videos:

```python
from shortGPT.engine.content_video_engine import ContentVideoEngine

video_engine = ContentVideoEngine(
    voiceModule=voice_module,
    topic="The history of artificial intelligence",
    background_video_name="minecraft background",
    background_music_name='chill music',
    language=Language.ENGLISH
)

# Same pattern for generating content
```

### ContentTranslationEngine

To translate and dub a video:

```python
from shortGPT.engine.content_translation_engine import ContentTranslationEngine

translation_engine = ContentTranslationEngine(
    source_url="https://www.youtube.com/watch?v=example_video",
    voiceModule=voice_module,
    target_language=Language.FRENCH
)

# Same pattern for generating content
```

Sources:
- [README.md:91-96]()
- System Architecture Diagrams

## Customizing Content

ShortGPT offers various customization options:

1. **Watermark**: Add your branding to videos
   ```python
   # Add a watermark to your video
   facts_engine = FactsShortEngine(
       # ... other parameters
       watermark="My Channel"
   )
   ```

2. **Language**: ShortGPT supports over 30 languages
   ```python
   # Create content in German
   facts_engine = FactsShortEngine(
       # ... other parameters
       language=Language.GERMAN
   )
   ```

3. **Voice Selection**: Choose different voices for your content
   ```python
   # For ElevenLabs
   voice_module = ElevenLabsVoiceModule(api_key=eleven_labs_key, voiceName="Rachel")
   
   # For EdgeTTS
   voice_name = EDGE_TTS_VOICENAME_MAPPING[Language.SPANISH]['female']
   voice_module = EdgeTTSVoiceModule(voice_name)
   ```

Sources:
- [README.md:97-101]()
- [shortGPT/editing_framework/editing_steps/show_watermark.json:1-31]()

## Content Engine Architecture

The following diagram shows the relationship between the different content engine classes:

```mermaid
classDiagram
    class AbstractContentEngine {
        +voiceModule
        +language
        +makeContent()
        +get_video_output_path()
    }
    
    class ContentShortEngine {
        +background_video_name
        +background_music_name
        +watermark
    }
    
    class ContentVideoEngine {
        +topic
        +background_video_name
        +duration
    }
    
    class ContentTranslationEngine {
        +source_url
        +target_language
    }
    
    class FactsShortEngine {
        +facts_type
        +num_images
    }
    
    class RedditShortEngine {
        +reddit_url
    }
    
    AbstractContentEngine <|-- ContentShortEngine
    AbstractContentEngine <|-- ContentVideoEngine
    AbstractContentEngine <|-- ContentTranslationEngine
    ContentShortEngine <|-- FactsShortEngine
    ContentShortEngine <|-- RedditShortEngine
```

Sources:
- System Architecture Diagrams
- [README.md:89-102]()

## Running on Google Colab

If you prefer not to install prerequisites on your local system, you can use the Google Colab notebook:

1. Open the ShortGPT Colab notebook: [https://colab.research.google.com/drive/1_2UKdpF6lqxCqWaAcZb3rwMVQqtbisdE](https://colab.research.google.com/drive/1_2UKdpF6lqxCqWaAcZb3rwMVQqtbisdE)

2. Run the cells in order from top to bottom

3. Follow the interface prompts to create your content

Sources:
- [README.md:63-69]()

## Troubleshooting

Common issues you might encounter:

1. **API Key Errors**: Ensure your API keys are set correctly
2. **Asset Not Found**: Verify that asset names match exactly what you added to the AssetDatabase
3. **Long Processing Time**: Content generation can take several minutes depending on the complexity

## Next Steps

After creating your first content, you can explore more advanced features:

- [Content Engine System](#2) to learn about different content engines
- [Editing Framework](#3) to understand how videos are assembled
- [Asset Management](#4) for advanced asset handling
- [Voice and Audio Processing](#5) for customizing voices and audio

Sources:
- [README.md:103-131]()
- System Architecture Diagrams

---

# Page: Content Engine System

# Content Engine System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/how-to-install.mdx](docs/docs/how-to-install.mdx)
- [shortGPT/config/README.md](shortGPT/config/README.md)
- [shortGPT/editing_framework/editing_steps/subscribe_animation.json](shortGPT/editing_framework/editing_steps/subscribe_animation.json)
- [shortGPT/engine/README.md](shortGPT/engine/README.md)
- [shortGPT/engine/abstract_content_engine.py](shortGPT/engine/abstract_content_engine.py)
- [shortGPT/engine/content_short_engine.py](shortGPT/engine/content_short_engine.py)
- [shortGPT/engine/content_video_engine.py](shortGPT/engine/content_video_engine.py)
- [shortGPT/engine/facts_short_engine.py](shortGPT/engine/facts_short_engine.py)
- [shortGPT/engine/reddit_short_engine.py](shortGPT/engine/reddit_short_engine.py)

</details>



The Content Engine System is the central component of ShortGPT responsible for generating different types of video content. It provides a modular, extensible framework that handles the entire content creation pipeline from script generation to final video rendering. This document explains the architecture, components, and workflow of the Content Engine System. For information about the rendering process itself, see the [Editing Framework](#3).

## 1. Architecture Overview

The Content Engine System follows an object-oriented architecture with an abstract base class and several specialized implementations. This design allows for code reuse while accommodating different content types.

```mermaid
classDiagram
    class AbstractContentEngine {
        +dataManager
        +id
        +voiceModule
        +stepDict
        +__init__(short_id, content_type, language, voiceModule)
        +prepareEditingPaths()
        +verifyParameters()
        +isShortDone()
        +makeContent()
        +get_video_output_path()
        +get_total_steps()
    }
    
    class ContentShortEngine {
        +__init__(short_type, background_video_name, background_music_name, ...)
        +_generateScript()
        +_generateTempAudio()
        +_speedUpAudio()
        +_timeCaptions()
        +_generateImageSearchTerms()
        +_generateImageUrls()
        +_chooseBackgroundMusic()
        +_prepareBackgroundAssets()
        +_editAndRenderShort()
    }
    
    class ContentVideoEngine {
        +__init__(voiceModule, script, background_music_name, ...)
        +_generateTempAudio()
        +_timeCaptions()
        +_generateVideoSearchTerms()
        +_generateVideoUrls()
        +_prepareBackgroundAssets()
        +_editAndRenderShort()
    }
    
    class RedditShortEngine {
        +__init__(...)
        +_generateScript()
        +_prepareCustomAssets()
    }
    
    class FactsShortEngine {
        +__init__(...)
        +_generateScript()
    }
    
    AbstractContentEngine <|-- ContentShortEngine
    AbstractContentEngine <|-- ContentVideoEngine
    ContentShortEngine <|-- RedditShortEngine
    ContentShortEngine <|-- FactsShortEngine
```

Sources:
- [shortGPT/engine/abstract_content_engine.py:12-92]()
- [shortGPT/engine/content_short_engine.py:20-47]()
- [shortGPT/engine/content_video_engine.py:19-43]()
- [shortGPT/engine/reddit_short_engine.py:10-15]()
- [shortGPT/engine/facts_short_engine.py:7-14]()

## 2. Core Components

### 2.1 AbstractContentEngine

The `AbstractContentEngine` is the abstract base class that all content engines inherit from. It provides:

- Database integration through the `ContentDatabase`
- Step-by-step execution framework via the `stepDict` and `makeContent()` method
- Parameter validation and logging capabilities
- Asset directory management
- Voice module integration

Key features include:

- **Database-backed attributes**: Uses `__getattr__` and `__setattr__` to automatically store attributes prefixed with `_db_` in the database
- **Step management**: Executes steps sequentially via the `makeContent()` generator, which yields progress information
- **FFmpeg initialization**: Ensures the required external programs are available

Sources:
- [shortGPT/engine/abstract_content_engine.py:12-92]()

### 2.2 Content Engine Types

#### 2.2.1 ContentShortEngine

`ContentShortEngine` specializes in creating short-form videos (usually under 60 seconds). Its key features include:

- 12-step content creation pipeline
- Audio speed adjustment for short-form content
- Image search and integration capabilities
- Automatic caption generation and timing
- YouTube metadata generation

Sources:
- [shortGPT/engine/content_short_engine.py:20-171]()

#### 2.2.2 ContentVideoEngine

`ContentVideoEngine` is designed for longer-form video content. Key differences from `ContentShortEngine` include:

- Uses video clips instead of images
- Does not speed up audio (suitable for normal-paced content)
- Supports both vertical and landscape formats
- Has a 10-step creation pipeline

Sources:
- [shortGPT/engine/content_video_engine.py:19-159]()

#### 2.2.3 Specialized Engines

Two specialized engines extend the `ContentShortEngine`:

1. **RedditShortEngine**: Creates videos based on Reddit content
   - Generates Reddit questions and stories
   - Creates a custom Reddit thread image
   - Uses GPT to evaluate story "realisticness"

2. **FactsShortEngine**: Creates fact-based short videos
   - Takes a `facts_type` parameter to specify the topic
   - Uses GPT to generate fact-based scripts

Sources:
- [shortGPT/engine/reddit_short_engine.py:10-105]()
- [shortGPT/engine/facts_short_engine.py:7-21]()

## 3. Content Generation Pipeline

The Content Engine System implements a step-by-step pipeline for content generation. While each engine type has a slightly different pipeline, the overall flow follows this pattern:

```mermaid
flowchart TD
    Start["Input Parameters"] --> Script["1. Script Generation"]
    Script --> TempAudio["2. Temporary Audio Generation"]
    TempAudio --> ProcessAudio["3. Audio Processing"]
    ProcessAudio --> Captions["4. Caption Generation & Timing"]
    Captions --> Assets["5-6. Asset Search & Selection"]
    Assets --> BGSelect["7-8. Background Selection"]
    BGSelect --> Prepare["9-10. Asset Preparation"]
    Prepare --> Render["11. Video Editing & Rendering"]
    Render --> Metadata["12. Metadata Generation"]
    Metadata --> Final["Final Video Output"]
```

### 3.1 Pipeline Steps Breakdown

| Step | ContentShortEngine | ContentVideoEngine | Description |
|------|-------------------|-------------------|-------------|
| 1 | _generateScript | (Script passed in constructor) | Creates or receives the content script |
| 2 | _generateTempAudio | _generateTempAudio | Converts script to speech using voice module |
| 3 | _speedUpAudio | _speedUpAudio (no-op) | Processes audio (speeds up for shorts) |
| 4 | _timeCaptions | _timeCaptions | Analyzes audio to generate timed captions |
| 5 | _generateImageSearchTerms | _generateVideoSearchTerms | Creates search terms for visual assets |
| 6 | _generateImageUrls | _generateVideoUrls | Fetches assets based on search terms |
| 7 | _chooseBackgroundMusic | _chooseBackgroundMusic | Selects background music |
| 8 | _chooseBackgroundVideo | (Uses video clips from step 6) | Selects background video |
| 9-10 | _prepareBackgroundAssets, _prepareCustomAssets | _prepareBackgroundAssets, _prepareCustomAssets | Prepares all assets for editing |
| 11 | _editAndRenderShort | _editAndRenderShort | Renders final video using Editing Framework |
| 12 | _addYoutubeMetadata | _addMetadata | Generates title, description, etc. |

Sources:
- [shortGPT/engine/content_short_engine.py:33-46]()
- [shortGPT/engine/content_video_engine.py:32-42]()

## 4. Data Flow and External Integrations

The Content Engine System integrates with several other components of ShortGPT:

```mermaid
flowchart LR
    subgraph "Content Engine System"
        AbstractEngine["AbstractContentEngine"]
        ShortEngine["ContentShortEngine"]
        VideoEngine["ContentVideoEngine"]
        SpecializedEngines["RedditShortEngine\nFactsShortEngine"]
    end
    
    subgraph "External Components"
        ContentDB["ContentDatabase"]
        VoiceModule["VoiceModule"]
        AssetDB["AssetDatabase"]
        GPTSystem["GPT Services"]
        EditingEngine["EditingEngine"]
    end
    
    AbstractEngine <--> ContentDB
    AbstractEngine --> VoiceModule
    ShortEngine --> AssetDB
    ShortEngine --> GPTSystem
    ShortEngine --> EditingEngine
    VideoEngine --> AssetDB
    VideoEngine --> GPTSystem
    VideoEngine --> EditingEngine
    SpecializedEngines --> GPTSystem
```

### 4.1 Database Integration

All content engines use the `ContentDatabase` to persistently store state:

- Each engine instance is associated with a unique ID
- Attributes prefixed with `_db_` are automatically stored and retrieved
- Allows for resuming content generation after interruptions

### 4.2 Voice Module Integration

Content engines integrate with the voice module system (see [Voice and Audio Processing](#5)) for script-to-speech conversion:

- Takes a `VoiceModule` instance in the constructor
- Uses it to generate audio from text in the `_generateTempAudio` step
- Handles language translation if needed

### 4.3 Asset System Integration

Content engines use the `AssetDatabase` to access media assets:

- Background videos
- Background music
- Standard elements like subscribe animations

Sources:
- [shortGPT/engine/abstract_content_engine.py:13-24]()
- [shortGPT/engine/content_short_engine.py:90-96]()
- [shortGPT/engine/content_video_engine.py:98-99]()

## 5. Execution Flow

The content generation process is executed through the `makeContent()` method, which is a generator that:

1. Checks the current step number from the database
2. Executes the next step from the `stepDict`
3. Updates the database with the new step number
4. Yields progress information

This design allows for:
- Progress tracking and reporting to the UI
- Fault tolerance (can resume from the last completed step)
- Clean separation of concerns (each step has a specific responsibility)

Sources:
- [shortGPT/engine/abstract_content_engine.py:63-75]()

## 6. Usage Examples

### Basic Usage Pattern

```python
# Create an engine instance
engine = ContentShortEngine(
    short_type="facts_shorts",
    background_video_name="nature_background",
    background_music_name="calm_music",
    voiceModule=voice_module,
    num_images=5,
    watermark="Channel Name"
)

# Execute the content creation process
for step, message in engine.makeContent():
    print(f"Step {step}: {message}")

# Get the output video path
video_path = engine.get_video_output_path()
```

### Custom Progress Tracking

```python
# Set a custom logger
def my_logger(message):
    # Custom logging or UI updates
    print(f"Progress: {message}")

engine.set_logger(my_logger)

# Execute with custom logging
for step, message in engine.makeContent():
    # Additional processing if needed
    pass
```

## 7. Customization and Extension

The Content Engine System is designed to be extensible. To create a new content engine type:

1. Inherit from `AbstractContentEngine` or one of the concrete engines
2. Define a `stepDict` mapping step numbers to methods
3. Implement the required methods (especially `_generateScript` if inheriting from `ContentShortEngine`)
4. Override any methods that need custom behavior

The `RedditShortEngine` and `FactsShortEngine` serve as examples of this extension pattern.

Sources:
- [shortGPT/engine/reddit_short_engine.py:10-105]()
- [shortGPT/engine/facts_short_engine.py:7-21]()

## Summary

The Content Engine System provides a comprehensive framework for automated content creation in ShortGPT. Through its modular architecture and step-based pipeline, it handles the entire process from script generation to final video rendering while remaining extensible for different content types.

For more information about specific components used by the Content Engine System, see the following pages:
- [Short Form Content Engines](#2.1)
- [Video Content Engine](#2.2)
- [Translation Engines](#2.3)
- [Editing Framework](#3)
- [Asset Management](#4)
- [Voice and Audio Processing](#5)
- [LLM Integration](#6)

---

# Page: Short Form Content Engines

# Short Form Content Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/api-key-manager.mdx](docs/docs/api-key-manager.mdx)
- [docs/docs/getting-started.mdx](docs/docs/getting-started.mdx)
- [fonts/LuckiestGuy-Regular.ttf](fonts/LuckiestGuy-Regular.ttf)
- [fonts/ObelixProB-cyr.ttf](fonts/ObelixProB-cyr.ttf)
- [fonts/Roboto-Bold.ttf](fonts/Roboto-Bold.ttf)
- [shortGPT/editing_framework/editing_steps/subscribe_animation.json](shortGPT/editing_framework/editing_steps/subscribe_animation.json)
- [shortGPT/engine/content_short_engine.py](shortGPT/engine/content_short_engine.py)
- [shortGPT/engine/content_video_engine.py](shortGPT/engine/content_video_engine.py)
- [shortGPT/engine/facts_short_engine.py](shortGPT/engine/facts_short_engine.py)
- [shortGPT/engine/reddit_short_engine.py](shortGPT/engine/reddit_short_engine.py)

</details>



This document provides detailed information about the Short Form Content Engines in ShortGPT, which are specialized components designed to automate the creation of short-form videos (typically under 60 seconds). These engines handle the entire content generation pipeline, from script creation to final video rendering. 

For information about longer-form video content, see the [Video Content Engine](#2.2) page. For translation capabilities, see [Translation Engines](#2.3).

## Engine Architecture

Short Form Content Engines are built on a modular inheritance structure, allowing for specialized behavior while sharing common functionality.

### Class Hierarchy Diagram

```mermaid
classDiagram
    AbstractContentEngine <|-- ContentShortEngine
    ContentShortEngine <|-- RedditShortEngine
    ContentShortEngine <|-- FactsShortEngine
    
    class AbstractContentEngine {
        +makeContent()
        +abstract _generateScript()
        +get_video_output_path()
    }
    
    class ContentShortEngine {
        +_db_background_video_name
        +_db_background_music_name
        +_db_num_images
        +_db_watermark
        +_generateTempAudio()
        +_speedUpAudio()
        +_timeCaptions()
        +_generateImageSearchTerms()
        +_generateImageUrls()
        +_chooseBackgroundMusic()
        +_chooseBackgroundVideo()
        +_prepareBackgroundAssets()
        +_prepareCustomAssets()
        +_editAndRenderShort()
        +_addYoutubeMetadata()
    }
    
    class RedditShortEngine {
        -__generateRandomStory()
        -__getRealisticStory()
        +_generateScript()
        +_prepareCustomAssets()
        +_editAndRenderShort()
    }
    
    class FactsShortEngine {
        +_db_facts_type
        +_generateScript()
    }
```

Sources: [shortGPT/engine/content_short_engine.py:20-21](), [shortGPT/engine/reddit_short_engine.py:10-11](), [shortGPT/engine/facts_short_engine.py:7-8]()

## ContentShortEngine

The `ContentShortEngine` is the base class for all short-form content engines. It implements a complete pipeline for generating short videos, with an abstract `_generateScript()` method that must be implemented by subclasses to determine the video's content.

### Processing Pipeline Diagram

```mermaid
flowchart TD
    Start([Start]) --> GenerateScript["1. _generateScript()"]
    GenerateScript --> GenerateTempAudio["2. _generateTempAudio()"]
    GenerateTempAudio --> SpeedUpAudio["3. _speedUpAudio()"]
    SpeedUpAudio --> TimeCaptions["4. _timeCaptions()"]
    TimeCaptions --> GenerateImageSearchTerms["5. _generateImageSearchTerms()"]
    GenerateImageSearchTerms --> GenerateImageUrls["6. _generateImageUrls()"]
    GenerateImageUrls --> ChooseBackgroundMusic["7. _chooseBackgroundMusic()"]
    ChooseBackgroundMusic --> ChooseBackgroundVideo["8. _chooseBackgroundVideo()"]
    ChooseBackgroundVideo --> PrepareBackgroundAssets["9. _prepareBackgroundAssets()"]
    PrepareBackgroundAssets --> PrepareCustomAssets["10. _prepareCustomAssets()"]
    PrepareCustomAssets --> EditAndRenderShort["11. _editAndRenderShort()"]
    EditAndRenderShort --> AddYoutubeMetadata["12. _addYoutubeMetadata()"]
    AddYoutubeMetadata --> End([End])
```

Sources: [shortGPT/engine/content_short_engine.py:33-46]()

### Pipeline Steps

The `ContentShortEngine` processes content in the following steps:

1. **Script Generation** (`_generateScript`): Abstract method that must be implemented by subclasses to create the script content.

2. **Temporary Audio Generation** (`_generateTempAudio`): Converts the script to speech using the provided voice module. If the language is not English, translates the script first.

3. **Audio Processing** (`_speedUpAudio`): Speeds up the audio for better engagement in short formats.

4. **Caption Timing** (`_timeCaptions`): Uses Whisper speech analysis to create timed captions.

5. **Image Search Term Generation** (`_generateImageSearchTerms`): If images are enabled, uses GPT to generate relevant image search queries based on captions.

6. **Image URL Generation** (`_generateImageUrls`): Retrieves image URLs based on the search terms.

7. **Background Music Selection** (`_chooseBackgroundMusic`): Retrieves the URL for the specified background music.

8. **Background Video Selection** (`_chooseBackgroundVideo`): Retrieves the URL and duration for the specified background video.

9. **Background Asset Preparation** (`_prepareBackgroundAssets`): Prepares the audio and video assets, including trimming the background video to match the audio duration.

10. **Custom Asset Preparation** (`_prepareCustomAssets`): A hook method for subclasses to add their own custom assets.

11. **Video Editing and Rendering** (`_editAndRenderShort`): Configures an `EditingEngine` with all necessary editing steps and renders the final video.

12. **YouTube Metadata Creation** (`_addYoutubeMetadata`): Generates title and description for YouTube upload.

Sources: [shortGPT/engine/content_short_engine.py:48-171]()

### Initialization Parameters

The `ContentShortEngine` constructor takes the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `short_type` | str | The type of short content (e.g., "reddit_shorts", "facts_shorts") |
| `background_video_name` | str | Name of the background video in the AssetDatabase |
| `background_music_name` | str | Name of the background music in the AssetDatabase |
| `voiceModule` | VoiceModule | Module used for text-to-speech conversion |
| `short_id` | str | Optional identifier for the short (defaults to empty string) |
| `num_images` | int | Number of images to include (optional) |
| `watermark` | str | Text watermark to add to the video (optional) |
| `language` | Language | Content language (defaults to English) |

Sources: [shortGPT/engine/content_short_engine.py:22-31]()

### Editing Steps

During the rendering step, the ContentShortEngine configures an `EditingEngine` with several editing steps:

```mermaid
flowchart LR
    subgraph "Inputs"
        Audio["Voiceover Audio"]
        BGMusic["Background Music"]
        BGVideo["Background Video"]
        Captions["Timed Captions"]
        Images["Image URLs (optional)"]
    end
    
    subgraph "EditingEngine"
        Step1["ADD_VOICEOVER_AUDIO"]
        Step2["ADD_BACKGROUND_MUSIC"]
        Step3["CROP_1920x1080"]
        Step4["ADD_SUBSCRIBE_ANIMATION"]
        Step5["ADD_WATERMARK (optional)"]
        Step6["ADD_CAPTION_SHORT"]
        Step7["SHOW_IMAGE (optional)"]
    end
    
    subgraph "Output"
        Video["Rendered Video"]
        Metadata["YouTube Metadata"]
    end
    
    Audio --> Step1
    BGMusic --> Step2
    BGVideo --> Step3
    Captions --> Step6
    Images --> Step7
    
    Step1 --> Video
    Step2 --> Video
    Step3 --> Video
    Step4 --> Video
    Step5 --> Video
    Step6 --> Video
    Step7 --> Video
    
    Video --> Metadata
```

Sources: [shortGPT/engine/content_short_engine.py:116-152]()

## Specialized Content Short Engines

ShortGPT includes specialized engines that extend ContentShortEngine for specific types of content.

### RedditShortEngine

The `RedditShortEngine` creates short videos based on Reddit stories. It extends the base engine by:

1. Implementing `_generateScript()` to create engaging Reddit-based stories
2. Adding custom Reddit post visuals in `_prepareCustomAssets()`
3. Customizing the rendering process in `_editAndRenderShort()`

```mermaid
flowchart TD
    subgraph "RedditShortEngine Specific Features"
        GetRedditQuestion["Get Interesting Reddit Question"]
        CreateRedditScript["Create Reddit Script"]
        GeneratePostMetadata["Generate Reddit Post Metadata"]
        CreateRedditImage["Create Reddit Post Image"]
        AddRedditImage["Add Reddit Image to Video"]
    end
    
    GetRedditQuestion --> CreateRedditScript
    CreateRedditScript --> Script[/"Generated Script"/]
    Script --> GeneratePostMetadata
    GeneratePostMetadata --> CreateRedditImage
    CreateRedditImage --> AddRedditImage
    
    subgraph "ContentShortEngine Pipeline"
        Script --> StandardPipeline["Standard Pipeline Steps"]
    end
    
    StandardPipeline --> AddRedditImage
    AddRedditImage --> FinalVideo["Final Rendered Video"]
```

#### Reddit Script Generation

The `RedditShortEngine` generates a script by:
1. Getting an interesting Reddit question using `reddit_gpt.getInterestingRedditQuestion()`
2. Creating a Reddit script based on that question using `reddit_gpt.createRedditScript()`
3. Evaluating the "realisticness" of the story with `reddit_gpt.getRealisticness()`

#### Custom Assets

The engine creates a Reddit post image with:
- Title and header text
- Number of comments and upvotes
- Using a specialized `WHITE_REDDIT_IMAGE_FLOW` editing flow

#### Rendering Customization

The engine adds the Reddit image to the video using the `ADD_REDDIT_IMAGE` editing step.

Sources: [shortGPT/engine/reddit_short_engine.py:10-105](), [shortGPT/editing_framework/editing_steps/subscribe_animation.json:1-44]()

### FactsShortEngine

The `FactsShortEngine` creates short videos about interesting facts on a specified topic. It is the simplest extension of ContentShortEngine, only implementing the script generation step.

#### Script Generation

The engine generates a facts script by calling `facts_gpt.generateFacts()` with the specified `facts_type`, which can be any topic such as "Interesting scientific facts from the 19th century" or "Amazing facts about space exploration."

Sources: [shortGPT/engine/facts_short_engine.py:7-21]()

## Usage Example

The following example demonstrates how to use the `FactsShortEngine` to create a short video about scientific facts:

```python
from shortGPT.config.api_db import ApiKeyManager, ApiProvider
from shortGPT.config.asset_db import AssetDatabase, AssetType
from shortGPT.engine.facts_short_engine import FactsShortEngine
from shortGPT.audio.edge_voice_module import EdgeTTSVoiceModule, EDGE_TTS_VOICENAME_MAPPING
from shortGPT.config.languages import Language

# Set API Keys
ApiKeyManager.set_api_key(ApiProvider.OPENAI, "your_openai_key")

# Add Assets to the AssetDatabase
AssetDatabase.add_remote_asset("minecraft background cube", AssetType.BACKGROUND_VIDEO, 
                               "https://www.youtube.com/watch?v=Pt5_GSKIWQM")
AssetDatabase.add_remote_asset('chill music', AssetType.BACKGROUND_MUSIC, 
                               "https://www.youtube.com/watch?v=uUu1NcSHg2E")

# Configure Voice Module (using EdgeTTS for free voice synthesis)
voice_name = EDGE_TTS_VOICENAME_MAPPING[Language.GERMAN]['male']
voice_module = EdgeTTSVoiceModule(voice_name)

# Configure the Facts Engine
facts_video_topic = "Interesting scientific facts from the 19th century"
content_engine = FactsShortEngine(
    voiceModule=voice_module,
    facts_type=facts_video_topic,
    background_video_name="minecraft background cube",
    background_music_name='chill music',
    num_images=5,  # If you don't want images in your video, set to 0 or None
    language=Language.GERMAN
)

# Generate Content
for step_num, step_logs in content_engine.makeContent():
    print(f" {step_logs}")

# Get Video Output Path
print(content_engine.get_video_output_path())
```

Sources: [docs/docs/getting-started.mdx:14-57]()

## Integration with ShortGPT Architecture

The Short Form Content Engines integrate with several core components of the ShortGPT framework:

```mermaid
flowchart TD
    subgraph "Content Engines"
        ContentShortEngine["ContentShortEngine"]
        RedditShortEngine["RedditShortEngine"]
        FactsShortEngine["FactsShortEngine"]
    end
    
    subgraph "Core Components"
        EditingEngine["EditingEngine"]
        AssetDatabase["AssetDatabase"]
        VoiceModule["VoiceModule"]
        GPT["GPT Services"]
    end
    
    ContentShortEngine --> EditingEngine
    ContentShortEngine --> AssetDatabase
    ContentShortEngine --> VoiceModule
    ContentShortEngine --> GPT
    
    RedditShortEngine --> ContentShortEngine
    FactsShortEngine --> ContentShortEngine
    
    EditingEngine --> |"Renders"| Video["Final Video"]
    GPT --> |"Creates"| Script["Content Script"]
    AssetDatabase --> |"Provides"| Media["Background Media"]
    VoiceModule --> |"Generates"| Audio["Voiceover Audio"]
```

Sources: [shortGPT/engine/content_short_engine.py:7-17](), [shortGPT/engine/reddit_short_engine.py:1-6](), [shortGPT/engine/facts_short_engine.py:1-5]()

---

# Page: Video Content Engine

# Video Content Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/how-to-install.mdx](docs/docs/how-to-install.mdx)
- [shortGPT/config/README.md](shortGPT/config/README.md)
- [shortGPT/editing_framework/editing_steps/subscribe_animation.json](shortGPT/editing_framework/editing_steps/subscribe_animation.json)
- [shortGPT/engine/README.md](shortGPT/engine/README.md)
- [shortGPT/engine/content_short_engine.py](shortGPT/engine/content_short_engine.py)
- [shortGPT/engine/content_video_engine.py](shortGPT/engine/content_video_engine.py)
- [shortGPT/engine/facts_short_engine.py](shortGPT/engine/facts_short_engine.py)
- [shortGPT/engine/reddit_short_engine.py](shortGPT/engine/reddit_short_engine.py)

</details>



The Video Content Engine is a specialized component in the ShortGPT framework designed for creating longer-form video content. Unlike the [Short Form Content Engines](#2.1) which focus on creating videos under 60 seconds, this engine generates extended informational videos with synchronized background visuals, narration, and captions.

## Core Architecture

The `ContentVideoEngine` extends the `AbstractContentEngine` base class and implements a step-based pipeline for transforming a text script into a complete video.

```mermaid
flowchart TD
    subgraph "ContentVideoEngine Pipeline"
        Init["1. Generate Audio from Script"] --> ProcessAudio["2. Process Audio"]
        ProcessAudio --> Captions["3. Generate Timed Captions"]
        Captions --> SearchTerms["4. Generate Video Search Terms"]
        SearchTerms --> VideoURLs["5. Find Relevant Video Clips"]
        VideoURLs --> BGMusic["6. Configure Background Music"]
        BGMusic --> PrepAssets["7. Prepare Background Assets"]
        PrepAssets --> CustomAssets["8. Prepare Custom Assets"]
        CustomAssets --> Render["9. Edit and Render Video"]
        Render --> Metadata["10. Generate YouTube Metadata"]
    end
```

Sources: [shortGPT/engine/content_video_engine.py:19-43]()

## Class Structure and Inheritance

```mermaid
classDiagram
    AbstractContentEngine <|-- ContentVideoEngine
    ContentVideoEngine ..> VoiceModule: uses for TTS
    ContentVideoEngine ..> EditingEngine: uses for rendering
    ContentVideoEngine ..> AssetDatabase: retrieves assets
    ContentVideoEngine ..> PexelsAPI: sources videos
    
    class AbstractContentEngine {
        +makeContent()
        +verifyParameters()
        +get_video_output_path()
    }
    
    class ContentVideoEngine {
        -_db_script: str
        -_db_temp_audio_path: str
        -_db_audio_path: str
        -_db_timed_captions: list
        -_db_timed_video_searches: list
        -_db_timed_video_urls: list
        -_db_background_music_name: str
        -_db_format_vertical: bool
        +__init__(voiceModule, script, background_music_name, id, watermark, isVerticalFormat, language)
        +_generateTempAudio()
        +_speedUpAudio()
        +_timeCaptions()
        +_generateVideoSearchTerms()
        +_generateVideoUrls()
        +_chooseBackgroundMusic()
        +_prepareBackgroundAssets()
        +_prepareCustomAssets()
        +_editAndRenderShort()
        +_addMetadata()
    }
```

Sources: [shortGPT/engine/content_video_engine.py:19-43](), [shortGPT/engine/README.md:75-98]()

## Initialization and Configuration

The `ContentVideoEngine` is initialized with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| voiceModule | VoiceModule | Text-to-speech module for narration |
| script | string | Text content to convert to video |
| background_music_name | string | Optional asset name for background music |
| id | string | Optional identifier for the content |
| watermark | string | Optional text watermark to display on video |
| isVerticalFormat | boolean | Whether to use vertical (9:16) or landscape (16:9) format |
| language | Language | Content language (default: English) |

Sources: [shortGPT/engine/content_video_engine.py:21-31]()

## Pipeline Process Details

### 1. Audio Generation

The engine converts the script to speech using the specified `VoiceModule`:

```python
self._db_temp_audio_path = self.voiceModule.generate_voice(
    script, self.dynamicAssetDir + "temp_audio_path.wav")
```

For non-English content, the script is translated before voice generation.

Sources: [shortGPT/engine/content_video_engine.py:45-56]()

### 2. Audio Processing

Unlike the Short Form Content Engine, the `ContentVideoEngine` doesn't speed up the audio since the content is meant to be longer-form:

```python
# Since the video is not supposed to be a short (less than 60sec), there is no reason to speed it up
self._db_audio_path = self._db_temp_audio_path
```

Sources: [shortGPT/engine/content_video_engine.py:58-66]()

### 3. Caption Generation

The engine uses whisper to analyze the audio and generate timed captions:

```python
whisper_analysis = audio_utils.audioToText(self._db_audio_path)
max_len = 15
if not self._db_format_vertical:
    max_len = 30
self._db_timed_captions = captions.getCaptionsWithTime(
    whisper_analysis, maxCaptionSize=max_len)
```

Note that caption length is configured based on video format (15 characters for vertical, 30 for landscape).

Sources: [shortGPT/engine/content_video_engine.py:68-75]()

### 4. Video Search Term Generation

For each caption segment, the engine generates relevant video search terms using GPT:

```python
self._db_timed_video_searches = gpt_editing.getVideoSearchQueriesTimed(self._db_timed_captions)
```

The result is a list of timing pairs with search queries: `[[t1,t2], [search_query_1, search_query_2, search_query_3]]`.

Sources: [shortGPT/engine/content_video_engine.py:77-80]()

### 5. Video URL Retrieval

The engine uses the Pexels API to find relevant video clips for each search term:

```mermaid
flowchart TD
    Start["Process Caption Segments"] --> Loop["For each segment"]
    Loop --> SearchTerms["Try each search term"]
    SearchTerms --> Found{"Found video?"}
    Found -->|Yes| AddToList["Add URL to list"]
    Found -->|No| TryNext["Try next search term"]
    TryNext --> Found
    AddToList --> NextSegment["Process next segment"]
    NextSegment --> Loop
```

The system implements a fallback mechanism, trying multiple search terms until it finds a suitable video.

Sources: [shortGPT/engine/content_video_engine.py:82-95]()

### 6-8. Asset Preparation

The engine prepares background music and other assets required for the final video:

```python
if self._db_background_music_name:
    self._db_background_music_url = AssetDatabase.get_asset_link(self._db_background_music_name)
```

Sources: [shortGPT/engine/content_video_engine.py:97-109]()

### 9. Video Rendering

The rendering process uses the `EditingEngine` to assemble all components:

```python
videoEditor = EditingEngine()
videoEditor.addEditingStep(EditingStep.ADD_VOICEOVER_AUDIO, {
                          'url': self._db_audio_path})
if (self._db_background_music_url):
    videoEditor.addEditingStep(EditingStep.ADD_BACKGROUND_MUSIC, {'url': self._db_background_music_url,
                                                                 'loop_background_music': self._db_voiceover_duration,
                                                                 "volume_percentage": 0.08})
for (t1, t2), video_url in self._db_timed_video_urls:
    videoEditor.addEditingStep(EditingStep.ADD_BACKGROUND_VIDEO, {'url': video_url,
                                                                 'set_time_start': t1,
                                                                 'set_time_end': t2})
```

The engine selects the appropriate caption type based on format and language:

```python
if (self._db_format_vertical):
    caption_type = EditingStep.ADD_CAPTION_SHORT_ARABIC if self._db_language == Language.ARABIC.value else EditingStep.ADD_CAPTION_SHORT
else:
    caption_type = EditingStep.ADD_CAPTION_LANDSCAPE_ARABIC if self._db_language == Language.ARABIC.value else EditingStep.ADD_CAPTION_LANDSCAPE
```

Sources: [shortGPT/engine/content_video_engine.py:112-140]()

### 10. Metadata Generation

The engine uses GPT to generate a YouTube-optimized title and description:

```python
self._db_yt_title, self._db_yt_description = gpt_yt.generate_title_description_dict(self._db_script)
```

The final video and metadata are saved with a datetime-prefixed filename.

Sources: [shortGPT/engine/content_video_engine.py:144-159]()

## Format Considerations

The `ContentVideoEngine` supports two video formats:

1. **Vertical Format (9:16)**: Optimized for mobile platforms (TikTok, Instagram)
   - Uses shorter captions (max 15 characters)
   - Applies `ADD_CAPTION_SHORT` or `ADD_CAPTION_SHORT_ARABIC` caption style

2. **Landscape Format (16:9)**: Standard format for YouTube and desktop viewing
   - Uses longer captions (max 30 characters)
   - Applies `ADD_CAPTION_LANDSCAPE` or `ADD_CAPTION_LANDSCAPE_ARABIC` caption style

Video clips are retrieved with the appropriate orientation using the `orientation_landscape` parameter in the Pexels API call.

Sources: [shortGPT/engine/content_video_engine.py:68-75](), [shortGPT/engine/content_video_engine.py:90](), [shortGPT/engine/content_video_engine.py:130-133]()

## Differences from Short Form Content Engine

| Feature | ContentVideoEngine | ContentShortEngine |
|---------|-------------------|-------------------|
| Duration | Longer-form content | Under 60 seconds |
| Audio Processing | No speed adjustment | Audio is sped up |
| Caption Length | 15-30 characters | Variable |
| Visual Content | Relevant video clips | Background video with overlay images |
| Structure | Segmented videos matched to captions | Single background with timed overlays |
| Editing Flow | Multiple background videos | Single background with multiple elements |

Sources: [shortGPT/engine/content_video_engine.py](), [shortGPT/engine/content_short_engine.py]()

## Integration with External Systems

```mermaid
flowchart LR
    subgraph "ShortGPT Framework"
        CVE["ContentVideoEngine"]
        AE["AbstractContentEngine"]
        EE["EditingEngine"]
        AD["AssetDatabase"]
    end
    
    subgraph "External Services"
        PA["Pexels API"]
        LLM["GPT/LLM Services"]
        TTS["Text-to-Speech Services"]
    end
    
    CVE -->|extends| AE
    CVE -->|uses| EE
    CVE -->|retrieves assets| AD
    CVE -->|sources videos| PA
    CVE -->|generates search terms| LLM
    CVE -->|creates narration| TTS
```

Sources: [shortGPT/engine/content_video_engine.py](), [shortGPT/engine/README.md]()

The ContentVideoEngine integrates multiple components from the ShortGPT framework and external services to produce complete video content from text input. Its processing pipeline handles all aspects of video creation from script to final rendered output with YouTube-ready metadata.

---

# Page: Translation Engines

# Translation Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/ui_abstract_base.py](gui/ui_abstract_base.py)
- [gui/ui_components_html.py](gui/ui_components_html.py)
- [gui/ui_tab_video_translation.py](gui/ui_tab_video_translation.py)
- [shortGPT/audio/audio_utils.py](shortGPT/audio/audio_utils.py)
- [shortGPT/engine/content_translation_engine.py](shortGPT/engine/content_translation_engine.py)
- [shortGPT/engine/multi_language_translation_engine.py](shortGPT/engine/multi_language_translation_engine.py)

</details>



## Purpose and Scope

This document details the translation engine components in ShortGPT, which are responsible for transforming videos from one language to another through automated transcription, translation, and voice synthesis. The translation engines enable users to create dubbed versions of videos in multiple target languages while preserving the original visual content.

For information about other content engines like short-form content creation, see [Short Form Content Engines](#2.1), and for long-form video content creation, see [Video Content Engine](#2.2).

## Translation Engine Architecture

The translation functionality in ShortGPT is implemented through two primary classes:

1. `ContentTranslationEngine` - Translates a video to a single target language
2. `MultiLanguageTranslationEngine` - Extends translation capabilities to support multiple languages

Both engines extend the `AbstractContentEngine` class, inheriting the base content generation workflow while specializing in translation-specific operations.

```mermaid
classDiagram
    class "AbstractContentEngine" {
        +makeContent()
        +get_total_steps()
        +set_logger()
    }
    
    class "ContentTranslationEngine" {
        +_db_src_url
        +_db_target_language
        +_db_use_captions
        +_transcribe_audio()
        +_translate_content()
        +_generate_translated_audio()
        +_edit_and_render_video()
        +_add_metadata()
    }
    
    class "MultiLanguageTranslationEngine" {
        +_db_src_url
        +_db_target_language
        +_db_use_captions
        +_db_original_language
        +_transcribe_audio()
        +_translate_content()
        +_generate_translated_audio()
        +_edit_and_render_video()
        +_add_metadata()
    }
    
    AbstractContentEngine <|-- ContentTranslationEngine
    AbstractContentEngine <|-- MultiLanguageTranslationEngine
```

Sources: [shortGPT/engine/content_translation_engine.py:23-131](), [shortGPT/engine/multi_language_translation_engine.py:22-139]()

## Translation Workflow

The translation process consists of five main steps executed sequentially:

```mermaid
flowchart TD
    subgraph "Translation Engine Pipeline"
        A["1. Transcribe Audio"] --> B["2. Translate Content"]
        B --> C["3. Generate Translated Audio"]
        C --> D["4. Edit and Render Video"]
        D --> E["5. Add Metadata"]
    end
    
    subgraph "Input/Output"
        Input["Source Video (YouTube/File)"] --> A
        E --> Output["Translated Video File"]
    end
    
    subgraph "External Services"
        A --> Whisper["Whisper ASR Model"]
        B --> Translator["GPT Translation Module"]
        C --> Voice["Voice Synthesis Module\n(ElevenLabs/EdgeTTS)"]
    end
```

Sources: [shortGPT/engine/content_translation_engine.py:34-40](), [shortGPT/engine/multi_language_translation_engine.py:33-39]()

### 1. Audio Transcription

The engine first extracts and transcribes the audio from the source video:

1. Extracts audio track from the video
2. Uses Whisper ASR (Automatic Speech Recognition) to transcribe audio to text
3. Identifies speech blocks with timestamps
4. Determines the original language of the content

If the source language is the same as the target language, translation is skipped.

```python
# Key transcription code (simplified)
video_audio, _ = get_asset_duration(self._db_src_url, isVideo=False)
whispered = audioToText(video_audio, model_size='base')
self._db_speech_blocks = getSpeechBlocks(whispered, silence_time=0.8)
```

Sources: [shortGPT/engine/content_translation_engine.py:42-57](), [shortGPT/engine/multi_language_translation_engine.py:41-63]()

### 2. Content Translation

The transcribed text is translated to the target language:

1. Processes each speech block individually
2. Translates text while preserving timestamps
3. Uses GPT-based translation capabilities

```python
# Key translation code (simplified)
for i, ((t1, t2), text) in enumerate(self._db_speech_blocks):
    translated_text = translateContent(text, self._db_target_language)
    translated_timed_sentences.append([[t1, t2], translated_text])
```

Sources: [shortGPT/engine/content_translation_engine.py:58-68](), [shortGPT/engine/multi_language_translation_engine.py:65-74]()

### 3. Translated Audio Generation

The engine generates audio for the translated text:

1. Uses the specified voice module (ElevenLabs or EdgeTTS)
2. Generates audio for each translated speech block
3. Adjusts audio speed to match original timing
4. Preserves the original pacing of the video

```python
# Key audio generation code (simplified)
for i, ((t1, t2), translated_text) in enumerate(self._db_translated_timed_sentences):
    translated_voice = self.voiceModule.generate_voice(translated_text, filepath)
    final_audio_path = speedUpAudio(translated_voice, spedup_filepath, expected_duration=t2-t1 - 0.05)
    translated_audio_blocks.append([[t1, t1+translated_duration], final_audio_path])
```

Sources: [shortGPT/engine/content_translation_engine.py:69-81](), [shortGPT/engine/multi_language_translation_engine.py:76-88]()

### 4. Video Editing and Rendering

The engine assembles the translated video:

1. Uses the original video as background
2. Inserts translated audio at appropriate timestamps
3. Preserves original audio for non-speech segments
4. Optionally adds captions in the target language
5. Renders the final video with all components

```python
# Key video editing code (simplified)
editing_engine = EditingEngine()
editing_engine.addEditingStep(EditingStep.ADD_BACKGROUND_VIDEO, {'url': input_video, "set_time_start": 0, "set_time_end": video_length})
for (t1, t2), audio_path in self._db_audio_bits:
    editing_engine.addEditingStep(EditingStep.INSERT_AUDIO, {'url': audio_path, 'set_time_start': t1, 'set_time_end': t2})
```

Sources: [shortGPT/engine/content_translation_engine.py:83-120](), [shortGPT/engine/multi_language_translation_engine.py:90-127]()

### 5. Metadata Addition

The final step adds metadata and saves the translated video:

1. Creates a filename with date and target language
2. Moves the rendered video to the videos directory
3. Marks the content as ready for upload

Sources: [shortGPT/engine/content_translation_engine.py:121-130](), [shortGPT/engine/multi_language_translation_engine.py:129-138]()

## ContentTranslationEngine vs MultiLanguageTranslationEngine

While both engines share the same core translation workflow, they have some key differences:

| Feature | ContentTranslationEngine | MultiLanguageTranslationEngine |
|---------|--------------------------|--------------------------------|
| Caching | Basic | Enhanced with content collection lookup |
| Language tracking | Simple | Stores original language information |
| Primary use | Single language translation | Multi-language translation batches |
| UI Integration | Limited | Fully integrated with translation UI |

The `MultiLanguageTranslationEngine` adds caching optimization by checking if the same source video has been translated before:

```python
# MultiLanguageTranslationEngine caching (not in ContentTranslationEngine)
cached_translation = CONTENT_DB.content_collection.find_one({
    "content_type": 'content_translation',
    'src_url': self._db_src_url,
    'ready_to_upload': True
})
```

Sources: [shortGPT/engine/multi_language_translation_engine.py:42-47]()

## Translation Engine Integration

The translation engines integrate with several other components of the ShortGPT system:

```mermaid
flowchart LR
    subgraph "User Interface"
        UI["VideoTranslationUI"]
    end
    
    subgraph "Translation Engines"
        MTE["MultiLanguageTranslationEngine"]
        CTE["ContentTranslationEngine"]
    end
    
    subgraph "Voice Modules"
        EL["ElevenLabsVoiceModule"]
        ET["EdgeTTSVoiceModule"]
    end
    
    subgraph "Editing System"
        EE["EditingEngine"]
        ES["EditingStep"]
    end
    
    subgraph "Audio Processing"
        AT["audioToText()"]
        GD["get_asset_duration()"]
        SA["speedUpAudio()"]
    end
    
    UI --> MTE
    MTE --> AT
    MTE --> EE
    MTE --> EL
    MTE --> ET
    CTE --> AT
    CTE --> EE
    CTE --> EL
    CTE --> ET
    EE --> ES
    MTE --> GD
    MTE --> SA
    CTE --> GD
    CTE --> SA
```

Sources: [gui/ui_tab_video_translation.py:71](), [shortGPT/engine/content_translation_engine.py:9-20](), [shortGPT/engine/multi_language_translation_engine.py:8-19]()

## User Interface for Translation

The `VideoTranslationUI` class provides a user-friendly interface for translating videos:

```mermaid
flowchart TD
    subgraph "Video Translation UI Components"
        VT["VideoTranslationUI"]
        VT --> InputType["Input Type Selection\n(YouTube/File)"]
        VT --> TTSEngine["TTS Engine Selection\n(ElevenLabs/EdgeTTS)"]
        VT --> LanguageSelect["Language Selection"]
        VT --> CaptionOption["Caption Option"]
        VT --> TranslateButton["Translate Button"]
        VT --> OutputDisplay["Output Display"]
    end
    
    subgraph "User Flow"
        Input["User Input"] --> VT
        TranslateButton --> Validation["Input Validation"]
        Validation --> Engine["MultiLanguageTranslationEngine"]
        Engine --> Progress["Progress Display"]
        Progress --> OutputDisplay
    end
```

Key features of the Video Translation UI:

1. Support for both YouTube links and local video files
2. Choice between ElevenLabs and EdgeTTS for voice synthesis
3. Multi-language selection for batch translation
4. Optional caption generation
5. Real-time progress tracking
6. Preview and download options for translated videos

Sources: [gui/ui_tab_video_translation.py:20-127]()

## Language Support

The translation engines support a wide range of languages through:

1. `LANGUAGE_ACRONYM_MAPPING` - Maps language codes to Language enum values
2. `EDGE_TTS_VOICENAME_MAPPING` - Maps languages to EdgeTTS voice options
3. `ELEVEN_SUPPORTED_LANGUAGES` - List of languages supported by ElevenLabs

The language selection in the UI is dynamically generated based on the TTS engine selected:

```python
language_eleven = gr.CheckboxGroup(self.eleven_language_choices, label="Language", value="ENGLISH", interactive=True)
language_edge = gr.CheckboxGroup([lang.value.upper() for lang in Language], label="Language", value="ENGLISH", interactive=True)
```

Sources: [gui/ui_tab_video_translation.py:37-40](), [shortGPT/config/languages.py]() (referenced)

## Conclusion

The Translation Engines in ShortGPT provide a powerful and flexible system for video translation and dubbing. By combining automatic speech recognition, text translation, voice synthesis, and video editing, these engines enable the creation of high-quality translated video content with minimal user input.

The modular architecture allows for easy extension and customization of the translation process, while the integration with various TTS engines provides flexibility in voice selection and language support.

---

# Page: Editing Framework

# Editing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/config/path_utils.py](shortGPT/config/path_utils.py)
- [shortGPT/editing_framework/core_editing_engine.py](shortGPT/editing_framework/core_editing_engine.py)
- [shortGPT/editing_framework/editing_engine.py](shortGPT/editing_framework/editing_engine.py)
- [shortGPT/prompt_templates/chat_video_edit_script.yaml](shortGPT/prompt_templates/chat_video_edit_script.yaml)
- [shortGPT/prompt_templates/chat_video_script.yaml](shortGPT/prompt_templates/chat_video_script.yaml)

</details>



The Editing Framework is a core component of ShortGPT that handles the creation and manipulation of video, audio, and image content. It provides a schema-based approach to media editing, allowing declarative definitions of how assets should be assembled and processed. This framework is used by the Content Engines to generate the final media outputs.

For information about how Content Engines utilize this framework, see [Content Engine System](#2).

## Architecture Overview

The Editing Framework consists of two main components working together to process media:

```mermaid
graph TD
    subgraph "Editing Framework"
        EE["EditingEngine"]
        CEE["CoreEditingEngine"]
        ES["Editing Steps (.json)"]
        FL["Flows (.json)"]
    end
    
    EE -->|"loads"| ES
    EE -->|"loads"| FL
    EE -->|"uses"| CEE
    CEE -->|"generates"| Output["Video/Image/Audio Output"]
    
    subgraph "External Components"
        CE["Content Engines"] -->|"uses"| EE
        AM["Asset Management"] -->|"provides assets to"| CEE
    end
```

The framework uses a hierarchical structure where the `EditingEngine` serves as a high-level interface, while the `CoreEditingEngine` handles the actual media processing.

Sources: [shortGPT/editing_framework/editing_engine.py](), [shortGPT/editing_framework/core_editing_engine.py]()

## Schema-Based Editing

The fundamental concept of the Editing Framework is its schema-based approach. Instead of procedural code, the framework uses a JSON schema to describe:

1. Media assets included in the output (videos, images, text, audio)
2. Configuration parameters for each asset
3. Actions to be applied to each asset

```mermaid
graph TD
    subgraph "Editing Schema"
        VA["visual_assets"]
        AA["audio_assets"]
    end
    
    VA -->|"contains"| VA1["asset_name_1: {...}"]
    VA -->|"contains"| VA2["asset_name_2: {...}"]
    AA -->|"contains"| AA1["asset_name_1: {...}"]
    
    subgraph "Asset Structure"
        AS["Asset"]
        AST["type: video|image|text|audio"]
        ASZ["z: layer ordering"]
        ASP["parameters: {...}"]
        ASA["actions: [...]"]
    end
    
    VA1 -->|"follows"| AS
    AA1 -->|"follows"| AS
    
    AS --> AST
    AS --> ASZ
    AS --> ASP
    AS --> ASA
```

The schema is built programmatically through the `EditingEngine` API rather than being edited directly.

Sources: [shortGPT/editing_framework/core_editing_engine.py:19-108](), [shortGPT/editing_framework/editing_engine.py:46-94]()

## Key Components

### EditingEngine

The `EditingEngine` class is the main interface for the Editing Framework. It manages the editing schema and provides methods to:

1. Add predefined editing steps to the schema
2. Ingest predefined editing flows
3. Render the final output as video, image, or audio

```python
# Example usage
from shortGPT.editing_framework.editing_engine import EditingEngine, EditingStep

engine = EditingEngine()
engine.addEditingStep(EditingStep.ADD_CAPTION_SHORT, {"text": "Hello, world!"})
engine.renderVideo("output.mp4")
```

### CoreEditingEngine

The `CoreEditingEngine` class handles the actual processing of the editing schema and generates the output files. It provides methods to:

1. Generate videos (`generate_video`)
2. Generate images (`generate_image`)
3. Generate audio (`generate_audio`)

It processes individual assets and applies specified actions to them through specialized methods:

```mermaid
flowchart TD
    subgraph "CoreEditingEngine"
        GV["generate_video()"]
        GI["generate_image()"]
        GA["generate_audio()"]
        
        PVA["process_video_asset()"]
        PIA["process_image_asset()"]
        PTA["process_text_asset()"]
        PAA["process_audio_asset()"]
        
        PCVA["process_common_visual_actions()"]
        PCA["process_common_actions()"]
        PAC["process_audio_actions()"]
    end
    
    GV --> PVA & PIA & PTA & PAA
    GI --> PIA & PTA
    GA --> PAA
    
    PVA --> PCVA --> PCA
    PIA --> PCVA --> PCA
    PTA --> PCVA --> PCA
    PAA --> PAC --> PCA
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:17-259]()

### Editing Steps and Flows

The framework uses two types of predefined operations:

1. **Editing Steps**: Individual editing operations stored as JSON files
2. **Flows**: Predefined sequences of editing steps that accomplish specific tasks

These are defined as enums in the `editing_engine.py` file:

```mermaid
graph LR
    subgraph "Enums in Code"
        ES["EditingStep Enum"]
        FL["Flow Enum"]
    end
    
    subgraph "JSON Files"
        ESJ["editing_steps/*.json files"]
        FLJ["flows/*.json files"]
    end
    
    ES -->|"references"| ESJ
    FL -->|"references"| FLJ
    
    ESJ --> S1["crop_1920x1080_to_short.json"]
    ESJ --> S2["make_caption.json"]
    ESJ --> S3["add_voiceover.json"]
    FLJ --> F1["build_reddit_image.json"]
```

Sources: [shortGPT/editing_framework/editing_engine.py:17-33](), [shortGPT/editing_framework/editing_engine.py:34-36]()

## Asset Types and Actions

The Editing Framework processes four main types of assets:

| Asset Type | Description | Processing Method |
|------------|-------------|-------------------|
| Video | Video files from local path or URL | `process_video_asset()` |
| Image | Image files from local path or URL | `process_image_asset()` |
| Text | Text rendered as captions or titles | `process_text_asset()` |
| Audio | Audio files for music, voiceovers, etc. | `process_audio_asset()` |

Assets can have various actions applied to them:

### Common Actions
- `set_time_start`: Sets when the asset appears
- `set_time_end`: Sets when the asset disappears
- `subclip`: Extracts a portion of the asset

### Visual Actions
- `resize`: Changes dimensions
- `crop`: Cuts portions of the visual asset
- `screen_position`: Positions the asset on screen
- `green_screen`: Removes a specific color (like a green screen)
- `normalize_image`: Standardizes image coloring
- `auto_resize_image`: Automatically fits image to dimensions

### Audio Actions
- `normalize_music`: Equalizes volume
- `loop_background_music`: Repeats audio to fill duration
- `volume_percentage`: Adjusts volume level

Sources: [shortGPT/editing_framework/core_editing_engine.py:110-191]()

## Editing Process Flow

The editing process follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant EE as "EditingEngine"
    participant CEE as "CoreEditingEngine"
    
    Client->>EE: Create EditingEngine()
    
    loop Build Schema
        Client->>EE: addEditingStep(EditingStep, args)
        EE->>EE: Update internal schema
    end
    
    alt Render Video
        Client->>EE: renderVideo(outputPath)
        EE->>CEE: generate_video(schema, outputPath)
        CEE->>CEE: Process visual assets
        CEE->>CEE: Process audio assets
        CEE->>CEE: Composite assets
        CEE-->>EE: Return output path
    else Render Image
        Client->>EE: renderImage(outputPath)
        EE->>CEE: generate_image(schema, outputPath)
        CEE->>CEE: Process visual assets
        CEE->>CEE: Composite assets
        CEE-->>EE: Return output path
    else Generate Audio
        Client->>EE: generateAudio(outputPath)
        EE->>CEE: generate_audio(schema, outputPath)
        CEE->>CEE: Process audio assets
        CEE->>CEE: Composite assets
        CEE-->>EE: Return output path
    end
    
    EE-->>Client: Return output path
```

Sources: [shortGPT/editing_framework/editing_engine.py:95-103](), [shortGPT/editing_framework/core_editing_engine.py:39-108]()

## Available Editing Steps

The framework provides a variety of predefined editing steps:

| Editing Step | Description |
|--------------|-------------|
| `CROP_1920x1080` | Crop video from landscape to vertical format |
| `ADD_CAPTION_SHORT` | Add text captions to short-form videos |
| `ADD_CAPTION_LANDSCAPE` | Add text captions to landscape videos |
| `ADD_WATERMARK` | Apply watermark to videos |
| `ADD_SUBSCRIBE_ANIMATION` | Add a subscription animation |
| `SHOW_IMAGE` | Display an image in the video |
| `ADD_VOICEOVER_AUDIO` | Add narration audio |
| `ADD_BACKGROUND_MUSIC` | Add background music |
| `ADD_REDDIT_IMAGE` | Display a Reddit post image |
| `ADD_BACKGROUND_VIDEO` | Add a background video |
| `INSERT_AUDIO` | Insert an audio file |
| `EXTRACT_AUDIO` | Extract audio from a video |

Sources: [shortGPT/editing_framework/editing_engine.py:17-33]()

## Integration with Other ShortGPT Components

The Editing Framework interfaces with several other ShortGPT components:

```mermaid
graph TD
    subgraph "Content Creation Pipeline"
        CE["Content Engines"] -->|"provides content definitions"| EF["Editing Framework"]
        EF -->|"requests media"| AM["Asset Management"]
        AM -->|"provides files"| EF
        VM["Voice Modules"] -->|"provides audio files"| EF
        EF -->|"returns final media"| CE
    end
    
    subgraph "Editing Framework Internals"
        EF -->|"contains"| EE["EditingEngine"]
        EE -->|"uses"| CEE["CoreEditingEngine"]
        EE -->|"loads"| ES["Editing Steps"]
        EE -->|"loads"| FL["Flows"]
    end
```

The framework uses path utilities from the config module to handle file paths correctly across different platforms and environments:

Sources: [shortGPT/editing_framework/core_editing_engine.py:1-14](), [shortGPT/config/path_utils.py:1-30]()

## Example: Creating a Short Video

Here's a complete example of using the Editing Framework to create a short video:

```python
from shortGPT.editing_framework.editing_engine import EditingEngine, EditingStep

# Create editing engine
engine = EditingEngine()

# Add background video
engine.addEditingStep(EditingStep.ADD_BACKGROUND_VIDEO, {
    "url": "path/to/background.mp4"
})

# Add voiceover
engine.addEditingStep(EditingStep.ADD_VOICEOVER_AUDIO, {
    "url": "path/to/voiceover.mp3"
})

# Add caption
engine.addEditingStep(EditingStep.ADD_CAPTION_SHORT, {
    "text": "This is a sample caption",
    "color": "white",
    "font_size": 24,
    "screen_position": {"pos": ["center", "center"]}
})

# Add background music at reduced volume
engine.addEditingStep(EditingStep.ADD_BACKGROUND_MUSIC, {
    "url": "path/to/music.mp3",
    "volume_percentage": 0.3
})

# Render the final video
engine.renderVideo("output.mp4")
```

## Technical Implementation Details

The `CoreEditingEngine` uses the MoviePy library to handle video, image, and audio processing. Key implementation details:

1. Assets are processed based on their type (video, image, text, audio)
2. Visual assets are sorted by their z-index value to determine layering
3. Audio assets are composed into a single audio track
4. For videos, visual and audio are combined into the final output

The editing engine uses moviepy's core classes:
- `VideoFileClip`: For video assets
- `ImageClip`: For image assets 
- `TextClip`: For text assets
- `AudioFileClip`: For audio assets
- `CompositeVideoClip`: For combining visual assets
- `CompositeAudioClip`: For combining audio assets

Sources: [shortGPT/editing_framework/core_editing_engine.py:39-108](), [shortGPT/editing_framework/core_editing_engine.py:193-229]()

## Conclusion

The Editing Framework provides a powerful and flexible system for automated media creation in ShortGPT. Its schema-based approach allows for declarative definitions of media composition, which is particularly suitable for AI-driven content creation. By separating the editing logic from the content generation, it enables a clean architecture that can be extended with new editing capabilities.

---

# Page: Editing Steps and Flows

# Editing Steps and Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [shortGPT/api_utils/pexels_api.py](shortGPT/api_utils/pexels_api.py)
- [shortGPT/editing_framework/editing_engine.py](shortGPT/editing_framework/editing_engine.py)
- [shortGPT/editing_framework/editing_steps/make_caption.json](shortGPT/editing_framework/editing_steps/make_caption.json)
- [shortGPT/editing_framework/editing_steps/make_caption_arabic.json](shortGPT/editing_framework/editing_steps/make_caption_arabic.json)
- [shortGPT/editing_framework/editing_steps/make_caption_arabic_landscape.json](shortGPT/editing_framework/editing_steps/make_caption_arabic_landscape.json)
- [shortGPT/editing_framework/editing_steps/make_caption_landscape.json](shortGPT/editing_framework/editing_steps/make_caption_landscape.json)
- [shortGPT/editing_framework/editing_steps/show_watermark.json](shortGPT/editing_framework/editing_steps/show_watermark.json)
- [shortGPT/editing_framework/flows/build_reddit_image.json](shortGPT/editing_framework/flows/build_reddit_image.json)
- [shortGPT/prompt_templates/chat_video_edit_script.yaml](shortGPT/prompt_templates/chat_video_edit_script.yaml)
- [shortGPT/prompt_templates/chat_video_script.yaml](shortGPT/prompt_templates/chat_video_script.yaml)

</details>



## Purpose and Scope

This document details the JSON-based editing steps and flows used in ShortGPT's editing framework. These components define how videos are assembled in a declarative manner, providing a structured approach to video editing that can be easily manipulated by AI systems. For information about the `CoreEditingEngine` that processes these steps, see [CoreEditingEngine](#3.2).

## Overview of the Editing Framework Structure

The editing framework in ShortGPT uses a schema-based approach where editing operations are represented as JSON structures. These structures are processed by the `CoreEditingEngine` to generate the final media outputs.

```mermaid
flowchart TD
    subgraph "Editing Framework Components"
        ES["EditingStep Enum"]
        F["Flow Enum"]
        EE["EditingEngine Class"]
        JSON["JSON Step Definitions"]
        FLOWS["JSON Flow Definitions"]
    end
    
    subgraph "Process Flow"
        Content["Content Engine"] --> EE
        EE --> ES
        EE --> F
        ES --> JSON
        F --> FLOWS
        JSON --> CEE["CoreEditingEngine"]
        FLOWS --> CEE
        CEE --> Output["Media Output\n(Video/Image/Audio)"]
    end
```

Sources: [shortGPT/editing_framework/editing_engine.py:43-104]()

## Editing Steps Structure

Each editing step is defined as a JSON structure with specific properties that determine how visual or audio assets are processed in the video.

```mermaid
classDiagram
    class "EditingStepSchema" {
        +string type
        +number z
        +object inputs
        +object parameters
        +array actions
    }
    
    class "InputsDefinition" {
        +array parameters
        +array actions
    }
    
    class "ParametersDefinition" {
        +string text
        +number font_size
        +string font
        +string color
        +number stroke_width
        +string stroke_color
        +string method
        +array size
    }
    
    class "ActionDefinition" {
        +string type
        +object param
    }
    
    "EditingStepSchema" --> "InputsDefinition" : contains
    "EditingStepSchema" --> "ParametersDefinition" : contains
    "EditingStepSchema" --> "ActionDefinition" : contains multiple
```

Sources: [shortGPT/editing_framework/editing_steps/make_caption.json:1-36](), [shortGPT/editing_framework/editing_steps/make_caption_landscape.json:1-35]()

### Example Editing Step Structure

Here's an example of a caption editing step that demonstrates the structure:

```
{
    "caption": {
        "type": "text",
        "z": 4,
        "inputs": {
            "parameters": ["text"],
            "actions": ["set_time_start", "set_time_end"]
        },
        "parameters": {
            "text": null,
            "font_size": 100,
            "font": "fonts/LuckiestGuy-Regular.ttf",
            "color": "white",
            "stroke_width": 3,
            "stroke_color": "black",
            "method": "caption",
            "size": [900, 450]
        },
        "actions": [
            {
                "type": "set_time_start",
                "param": null
            },
            {
                "type": "set_time_end",
                "param": null
            },
            {
                "type": "screen_position",
                "param": {
                    "pos": "center"
                }
            }
        ]
    }
}
```

Sources: [shortGPT/editing_framework/editing_steps/make_caption.json:1-36]()

## Available Editing Steps

ShortGPT provides a collection of predefined editing steps through the `EditingStep` enum in the `editing_engine.py` file.

| Editing Step | Description | File |
|--------------|-------------|------|
| `CROP_1920x1080` | Crops a 1920x1080 video to short format | crop_1920x1080_to_short.json |
| `ADD_CAPTION_SHORT` | Adds captions for short-form videos | make_caption.json |
| `ADD_CAPTION_SHORT_ARABIC` | Adds Arabic captions for short-form videos | make_caption_arabic.json |
| `ADD_CAPTION_LANDSCAPE` | Adds captions for landscape videos | make_caption_landscape.json |
| `ADD_CAPTION_LANDSCAPE_ARABIC` | Adds Arabic captions for landscape videos | make_caption_arabic_landscape.json |
| `ADD_WATERMARK` | Adds a watermark to the video | show_watermark.json |
| `ADD_SUBSCRIBE_ANIMATION` | Adds a subscribe button animation | subscribe_animation.json |
| `SHOW_IMAGE` | Shows an image at the top of the video | show_top_image.json |
| `ADD_VOICEOVER_AUDIO` | Adds voiceover audio to the video | add_voiceover.json |
| `ADD_BACKGROUND_MUSIC` | Adds background music to the video | background_music.json |
| `ADD_REDDIT_IMAGE` | Shows a Reddit image in the video | show_reddit_image.json |
| `ADD_BACKGROUND_VIDEO` | Adds a background video | add_background_video.json |
| `INSERT_AUDIO` | Inserts audio into the video | insert_audio.json |
| `EXTRACT_AUDIO` | Extracts audio from a video | extract_audio.json |
| `ADD_BACKGROUND_VOICEOVER` | Adds background voiceover | add_background_voiceover.json |

Sources: [shortGPT/editing_framework/editing_engine.py:17-33]()

## Flows

Flows are more complex predefined editing operations that combine multiple steps into a single cohesive unit. They are defined in JSON files in the `flows/` directory.

```mermaid
flowchart LR
    subgraph "Flow Execution"
        Direction LR
        Input["Input Parameters"] --> Flow["Flow JSON Definition"]
        Flow --> UpdateFlow["Update Flow with Parameters"]
        UpdateFlow --> Schema["Complete Editing Schema"]
        Schema --> Render["Render with CoreEditingEngine"]
    end
```

Sources: [shortGPT/editing_framework/editing_engine.py:34-35](), [shortGPT/editing_framework/editing_engine.py:80-90]()

### Available Flows

Currently, ShortGPT provides the following flow:

| Flow | Description | File |
|------|-------------|------|
| `WHITE_REDDIT_IMAGE_FLOW` | Creates a Reddit post image with username, comments, upvotes, and question text | build_reddit_image.json |

Sources: [shortGPT/editing_framework/flows/build_reddit_image.json:1-98](), [shortGPT/editing_framework/editing_engine.py:34-35]()

### Example Flow Structure

Here's a simplified view of the Reddit image flow structure:

```
{
    "inputs": {
        "username_text": "visual_assets/username_txt/parameters/text",
        "ncomments_text": "visual_assets/ncomments_txt/parameters/text",
        "nupvote_text": "visual_assets/nupvote_txt/parameters/text",
        "question_text": "visual_assets/question_txt/parameters/text"
    },
    "visual_assets": {
        "white_reddit_template_image": {
            "type": "image",
            "z": 0,
            "parameters": {
                "url": "public/white_reddit_template.png"
            },
            "actions": []
        },
        "username_txt": {
            "type": "text",
            "z": 1,
            "parameters": {
                "text": null,
                "font_size": 32,
                "font": "fonts/Roboto-Bold.ttf",
                "color": "rgb(129, 131, 132)"
            },
            "actions": [
                {
                    "type": "screen_position",
                    "param": {
                        "pos": [350, 43],
                        "relative": false
                    }
                }
            ]
        },
        // Additional text elements omitted for brevity
    }
}
```

Sources: [shortGPT/editing_framework/flows/build_reddit_image.json:1-98]()

## Using the EditingEngine

The `EditingEngine` class is the main interface for manipulating editing steps and flows. It provides methods to add editing steps, ingest flows, and render the final media output.

```mermaid
sequenceDiagram
    participant ContentEngine
    participant EditingEngine
    participant CoreEditingEngine
    participant FileSystem

    ContentEngine->>EditingEngine: create()
    Note over EditingEngine: Initialize empty schema
    
    ContentEngine->>EditingEngine: addEditingStep(EditingStep.ADD_CAPTION, params)
    EditingEngine->>FileSystem: load step JSON definition
    EditingEngine->>EditingEngine: update schema with step
    
    ContentEngine->>EditingEngine: renderVideo(outputPath)
    EditingEngine->>CoreEditingEngine: generate_video(schema, outputPath)
    CoreEditingEngine->>FileSystem: write output video file
    CoreEditingEngine-->>EditingEngine: return
    EditingEngine-->>ContentEngine: return
```

Sources: [shortGPT/editing_framework/editing_engine.py:43-104]()

### Main Methods of EditingEngine

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__()` | Initializes the editing engine with an empty schema | None |
| `addEditingStep()` | Adds an editing step to the schema | `editingStep`: EditingStep enum value, `args`: Dictionary of parameters |
| `ingestFlow()` | Ingests a predefined flow into the schema | `flow`: Flow enum value, `args`: Dictionary of parameters |
| `dumpEditingSchema()` | Returns the current editing schema | None |
| `renderVideo()` | Renders the schema as a video | `outputPath`: Path to save the video, `logger`: Optional logger |
| `renderImage()` | Renders the schema as an image | `outputPath`: Path to save the image, `logger`: Optional logger |
| `generateAudio()` | Generates audio from the schema | `outputPath`: Path to save the audio, `logger`: Optional logger |

Sources: [shortGPT/editing_framework/editing_engine.py:43-104]()

## Integration with Content Engines

The editing framework integrates with the Content Engine system to create automated videos. The Content Engines use the EditingEngine to build the video by adding steps for script-based captions, voiceover, background video/music, and other elements.

```mermaid
flowchart TD
    subgraph "Content Generation Pipeline"
        Direction TD
        Script["Script Generation via GPT"] --> Voice["Voice Generation"]
        Voice --> Captions["Caption Generation"]
        Captions --> Editing["Video Editing"]
        
        Assets["Asset Collection"] --> Editing
        
        subgraph "Editing Framework Implementation"
            Direction LR
            EE["EditingEngine"] --> AddCaptions["Add Caption Steps"]
            EE --> AddVoice["Add Voice Steps"]
            EE --> AddAssets["Add Asset Steps"]
            EE --> Render["Render Final Output"]
        end
    end
    
    Script -.-> AddCaptions
    Voice -.-> AddVoice
    Assets -.-> AddAssets
    Editing -.-> EE
```

Sources: [shortGPT/editing_framework/editing_engine.py:43-104]()

## Asset Management Integration

The editing framework integrates with the Asset Management system to handle videos, images, and audio files. When adding an editing step that requires media assets, the system can reference assets from the AssetDatabase.

```mermaid
flowchart LR
    subgraph "Asset Sources"
        Direction LR
        Pexels["Pexels API"] --> AssetDB["AssetDatabase"]
        Bing["Bing Images"] --> AssetDB
        Local["Local Files"] --> AssetDB
    end
    
    subgraph "Editing Framework"
        Direction LR
        EE["EditingEngine"] --> Schema["Editing Schema"]
        Schema --> CEE["CoreEditingEngine"]
    end
    
    AssetDB --> EE
    CEE --> Output["Media Output"]
```

Sources: [shortGPT/api_utils/pexels_api.py:1-51]()

## Example Usage Flow

Below is an example of how to use the EditingEngine to create a video with captions and background:

1. Create an editing engine instance
2. Add a background video step
3. Add a caption step with text and timing
4. Add a voiceover audio step
5. Render the final video

```python
# Create an editing engine
engine = EditingEngine()

# Add background video
engine.addEditingStep(EditingStep.ADD_BACKGROUND_VIDEO, {
    "video_path": "path/to/background.mp4"
})

# Add caption
engine.addEditingStep(EditingStep.ADD_CAPTION_SHORT, {
    "text": "This is an example caption",
    "set_time_start": 0,
    "set_time_end": 5
})

# Add voiceover
engine.addEditingStep(EditingStep.ADD_VOICEOVER_AUDIO, {
    "audio_path": "path/to/voiceover.mp3"
})

# Render the video
engine.renderVideo("output.mp4")
```

Sources: [shortGPT/editing_framework/editing_engine.py:43-104]()

## Conclusion

The Editing Steps and Flows component of ShortGPT provides a flexible, declarative approach to video editing. By representing editing operations as JSON structures, it enables both programmatic and AI-driven video creation. The separation of editing logic into individual steps and composite flows allows for reuse and standardization across different content generation processes.

---

# Page: CoreEditingEngine

# CoreEditingEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/config/path_utils.py](shortGPT/config/path_utils.py)
- [shortGPT/editing_framework/core_editing_engine.py](shortGPT/editing_framework/core_editing_engine.py)

</details>



The CoreEditingEngine is the central component of ShortGPT's editing framework responsible for generating media outputs based on schema definitions. It processes structured JSON schemas to create images, videos, and audio files by managing various media assets and applying transformations to them. This component serves as the execution engine that takes abstract editing instructions and converts them into concrete media files.

For information about the overall editing framework and schema structure, see [Editing Framework](#3) and [Editing Steps and Flows](#3.1).

## Key Responsibilities

The CoreEditingEngine handles three primary types of media generation:

1. **Image Generation** - Creates static images from visual assets
2. **Video Generation** - Produces videos by combining visual and audio elements
3. **Audio Generation** - Creates audio files from audio assets

Each generation type follows a similar pattern: parsing a schema, processing the relevant assets, applying transformations, and compositing the elements into a final output.

Sources: [shortGPT/editing_framework/core_editing_engine.py:17-108]()

## Architecture and Class Structure

The CoreEditingEngine operates as a standalone class that leverages the MoviePy library to handle media manipulation. It doesn't inherit from other classes but serves as a foundation for the editing framework.

```mermaid
classDiagram
    class CoreEditingEngine {
        +generate_image(schema, output_file, logger)
        +generate_video(schema, output_file, logger, force_duration, threads)
        +generate_audio(schema, output_file, logger)
        +process_common_actions(clip, actions)
        +process_common_visual_actions(clip, actions)
        +process_audio_actions(clip, actions)
        +process_video_asset(asset)
        +process_image_asset(asset)
        +process_text_asset(asset)
        +process_audio_asset(asset)
        -__normalize_frame(frame)
        -__normalize_image(clip)
    }
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:17-261]()

## Position in ShortGPT System

The CoreEditingEngine sits at a crucial position within the ShortGPT architecture, serving as the bridge between high-level content engines and the actual media generation process.

```mermaid
flowchart TD
    subgraph "ShortGPT Architecture"
        ContentEngines["Content Engines"]
        EditingFramework["Editing Framework"]
        CoreEditing["CoreEditingEngine"]
        Movies["MoviePy Library"]
        
        ContentEngines -->|"Creates schemas"| EditingFramework
        EditingFramework -->|"Executes via"| CoreEditing
        CoreEditing -->|"Uses"| Movies
        CoreEditing -->|"Outputs"| Media["Media Files (video/image/audio)"]
    end
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:17-261]()

## Schema Processing Flow

The CoreEditingEngine processes schema definitions that contain structured information about media assets and how they should be manipulated. The schema typically includes:

- Visual assets (videos, images, text)
- Audio assets
- Actions to apply to each asset
- Z-index ordering for assets

```mermaid
flowchart LR
    Schema["JSON Schema"] --> Parse["Parse Schema"]
    Parse --> SortAssets["Sort Assets by Z-index"]
    SortAssets --> ProcessAssets["Process Assets"]
    
    subgraph "Asset Processing"
        ProcessAssets --> Visual["Process Visual Assets"]
        ProcessAssets --> Audio["Process Audio Assets"]
        
        Visual --> Video["Video Assets"]
        Visual --> Image["Image Assets"]
        Visual --> Text["Text Assets"]
        
        Video --> Actions["Apply Actions"]
        Image --> Actions
        Text --> Actions
        Audio --> AudioActions["Apply Audio Actions"]
    end
    
    Actions --> CompositeVideo["Composite Video"]
    AudioActions --> CompositeAudio["Composite Audio"]
    
    CompositeVideo --> CombineMedia["Combine Media"]
    CompositeAudio --> CombineMedia
    
    CombineMedia --> OutputFile["Output File"]
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:14-38](), [shortGPT/editing_framework/core_editing_engine.py:39-86](), [shortGPT/editing_framework/core_editing_engine.py:88-108]()

## Media Generation Methods

### Image Generation

The `generate_image` method processes a schema containing visual assets and composites them into a static image:

```python
def generate_image(self, schema: Dict[str, Any], output_file, logger=None)
```

Key steps:
1. Sort visual assets by z-index
2. Process each asset (image or text) into a clip
3. Composite the clips
4. Save the frame to the output file

Sources: [shortGPT/editing_framework/core_editing_engine.py:19-37]()

### Video Generation

The `generate_video` method processes a schema containing both visual and audio assets to create a video:

```python
def generate_video(self, schema: Dict[str, Any], output_file, logger=None, force_duration=None, threads=None)
```

Key steps:
1. Sort visual and audio assets by z-index
2. Process each visual asset (video, image, text) into clips
3. Process each audio asset into clips
4. Composite visual clips
5. Composite audio clips (if any)
6. Combine audio and video
7. Set video duration (based on audio or force_duration)
8. Write the final video to the output file

Sources: [shortGPT/editing_framework/core_editing_engine.py:39-86]()

### Audio Generation

The `generate_audio` method processes a schema containing audio assets to create an audio file:

```python
def generate_audio(self, schema: Dict[str, Any], output_file, logger=None)
```

Key steps:
1. Sort audio assets by z-index
2. Process each audio asset into clips
3. Composite the audio clips
4. Write the audio to the output file

Sources: [shortGPT/editing_framework/core_editing_engine.py:88-108]()

## Asset Processing

The CoreEditingEngine handles four types of assets, each with its own processing method:

| Asset Type | Processing Method | Description |
|------------|-------------------|-------------|
| Video | `process_video_asset` | Loads video files and applies visual transformations |
| Image | `process_image_asset` | Loads image files and applies visual transformations |
| Text | `process_text_asset` | Creates text clips with specified styling and applies visual transformations |
| Audio | `process_audio_asset` | Loads audio files and applies audio-specific transformations |

```mermaid
flowchart TD
    Asset["Asset in Schema"] --> Processor["Asset Type Processor"]
    
    Processor --> Video["process_video_asset"]
    Processor --> Image["process_image_asset"]
    Processor --> Text["process_text_asset"]
    Processor --> Audio["process_audio_asset"]
    
    Video --> CommonVisual["process_common_visual_actions"]
    Image --> CommonVisual
    Text --> CommonVisual
    
    Audio --> AudioActions["process_audio_actions"]
    
    CommonVisual --> Common["process_common_actions"]
    AudioActions --> Common
    
    Common --> ProcessedClip["Processed Clip"]
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:193-229]()

### Video Asset Processing

The `process_video_asset` method loads a video file and applies visual transformations:

```python
def process_video_asset(self, asset: Dict[str, Any]) -> VideoFileClip
```

This method:
1. Loads the video from the specified URL
2. Sets audio parameter if provided
3. Applies common visual actions

If the URL is a web URL, it uses the `handle_path` utility to process it, which might download the video for processing.

Sources: [shortGPT/editing_framework/core_editing_engine.py:193-200](), [shortGPT/config/path_utils.py:21-30]()

### Image Asset Processing

The `process_image_asset` method loads an image file and applies visual transformations:

```python
def process_image_asset(self, asset: Dict[str, Any]) -> ImageClip
```

This method:
1. Loads the image from the specified URL
2. Applies common visual actions

Sources: [shortGPT/editing_framework/core_editing_engine.py:202-204]()

### Text Asset Processing

The `process_text_asset` method creates a text clip with specified styling and applies visual transformations:

```python
def process_text_asset(self, asset: Dict[str, Any]) -> TextClip
```

This method:
1. Extracts text parameters (text, font, size, color, etc.)
2. Creates a TextClip with the specified parameters
3. Applies common visual actions

Text clips can be created using different methods, with 'label' being the default.

Sources: [shortGPT/editing_framework/core_editing_engine.py:206-225]()

### Audio Asset Processing

The `process_audio_asset` method loads an audio file and applies audio-specific transformations:

```python
def process_audio_asset(self, asset: Dict[str, Any]) -> AudioFileClip
```

This method:
1. Loads the audio from the specified URL
2. Applies audio-specific actions

Sources: [shortGPT/editing_framework/core_editing_engine.py:227-229]()

## Action Processing

Actions are transformations applied to clips. The CoreEditingEngine organizes actions into three categories:

1. **Common Actions** - Applied to all clip types (timing adjustments)
2. **Visual Actions** - Applied only to visual clips (positioning, resizing)
3. **Audio Actions** - Applied only to audio clips (volume adjustment, looping)

### Common Actions

The `process_common_actions` method applies timing-related actions to any clip type:

```python
def process_common_actions(self, clip: Union[VideoFileClip, ImageClip, TextClip, AudioFileClip], actions: List[Dict[str, Any]])
```

Supported actions:
- `set_time_start` - Sets the start time of the clip
- `set_time_end` - Sets the end time of the clip
- `subclip` - Creates a subclip within the specified time range

Sources: [shortGPT/editing_framework/core_editing_engine.py:110-126]()

### Visual Actions

The `process_common_visual_actions` method applies visual transformations to video, image, and text clips:

```python
def process_common_visual_actions(self, clip: Clip, actions: List[Dict[str, Any]])
```

Supported actions:
- `resize` - Resizes the clip
- `crop` - Crops the clip
- `screen_position` - Positions the clip on the screen
- `green_screen` - Applies chroma key effect
- `normalize_image` - Normalizes the image
- `auto_resize_image` - Automatically resizes the image to fit within constraints

Sources: [shortGPT/editing_framework/core_editing_engine.py:129-169]()

### Audio Actions

The `process_audio_actions` method applies audio-specific transformations:

```python
def process_audio_actions(self, clip: AudioClip, actions: List[Dict[str, Any]])
```

Supported actions:
- `normalize_music` - Normalizes the audio volume
- `loop_background_music` - Loops the audio to reach a target duration
- `volume_percentage` - Adjusts the volume by a percentage

Sources: [shortGPT/editing_framework/core_editing_engine.py:172-191]()

## Integration with Progress Logging

The CoreEditingEngine supports progress tracking during media generation through an optional logger parameter. When provided, it creates a `MoviepyProgressLogger` instance to report progress.

```python
# Example with logger
if logger:
    my_logger = MoviepyProgressLogger(callBackFunction=logger)
    video.write_videofile(output_file, threads=threads, codec='libx264', audio_codec='aac', fps=25, preset='veryfast', logger=my_logger)
else:
    video.write_videofile(output_file, threads=threads, codec='libx264', audio_codec='aac', fps=25, preset='veryfast')
```

This allows for progress updates to be displayed in the UI while videos are being generated.

Sources: [shortGPT/editing_framework/core_editing_engine.py:81-85]()

## Example Schema Structure

The CoreEditingEngine expects a schema with a specific structure. A simplified example:

```json
{
  "visual_assets": {
    "background": {
      "type": "image",
      "z": 0,
      "parameters": {
        "url": "path/to/background.jpg"
      },
      "actions": [
        {"type": "auto_resize_image", "param": {"maxWidth": 1920, "maxHeight": 1080}}
      ]
    },
    "title": {
      "type": "text",
      "z": 1,
      "parameters": {
        "text": "Hello World",
        "font_size": 60,
        "color": "white"
      },
      "actions": [
        {"type": "screen_position", "param": {"pos": "center"}}
      ]
    }
  },
  "audio_assets": {
    "narration": {
      "type": "audio",
      "z": 0,
      "parameters": {
        "url": "path/to/narration.mp3"
      },
      "actions": [
        {"type": "volume_percentage", "param": 1.0}
      ]
    }
  }
}
```

Sources: [shortGPT/editing_framework/core_editing_engine.py:14-15](), [shortGPT/editing_framework/core_editing_engine.py:39-41]()

## Utility Methods

The CoreEditingEngine includes utility methods for image processing:

- `__normalize_frame` - Normalizes a single frame
- `__normalize_image` - Applies normalization to an entire clip

These methods handle grayscale to RGB conversion and are used by the `normalize_image` action.

Sources: [shortGPT/editing_framework/core_editing_engine.py:231-258]()

## Usage within ShortGPT

In the ShortGPT ecosystem, the CoreEditingEngine is typically not used directly by end users. Instead, it's instantiated and used by higher-level components like the various Content Engines, which create schemas based on user inputs and content requirements.

The typical workflow is:

1. A Content Engine (e.g., ContentVideoEngine) creates a schema based on user inputs
2. The Content Engine instantiates a CoreEditingEngine
3. The Content Engine calls the appropriate generation method (generate_video, generate_image, etc.)
4. The CoreEditingEngine processes the schema and produces the output file

This layered architecture allows ShortGPT to provide user-friendly interfaces while leveraging the powerful media processing capabilities of the CoreEditingEngine.

Sources: [shortGPT/editing_framework/core_editing_engine.py:17-261]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/ui_tab_asset_library.py](gui/ui_tab_asset_library.py)
- [shortGPT/config/asset_db.py](shortGPT/config/asset_db.py)

</details>



## Purpose and Scope

The Asset Management system in ShortGPT is responsible for handling media resources used in automated content creation. It provides a unified interface for managing, retrieving, and using various media assets including videos, images, audio files, and background music. This system allows users to maintain a library of assets that can be reused across multiple content generation projects.

For information about using assets within the content generation process, see [Content Engine System](#2).

Sources: [shortGPT/config/asset_db.py:27-41]()

## Asset Management Architecture

The Asset Management system consists of two main components:

1. **AssetDatabase** - Core class that manages asset metadata and provides access methods
2. **Asset Library UI** - User interface for interacting with the asset database

```mermaid
graph TD
    subgraph "Asset Management System"
        AssetLibraryUI["Asset Library UI"] --> AssetDatabase["AssetDatabase"]
        AssetDatabase --> LocalAssets["Local Assets Collection"]
        AssetDatabase --> RemoteAssets["Remote Assets Collection"]
        
        LocalAssets --> FileSystem["File System (public/ directory)"]
        RemoteAssets --> ExternalSources["External Sources (YouTube)"]
    end
    
    ContentEngines["Content Engines"] --> AssetDatabase
    EditingFramework["Editing Framework"] --> AssetDatabase
```

Sources: [shortGPT/config/asset_db.py:27-41](), [gui/ui_tab_asset_library.py:12-20]()

## Asset Types and Classification

Assets in ShortGPT are categorized using the `AssetType` enum, which provides a standardized way to classify media resources:

```mermaid
classDiagram
    class AssetType {
        VIDEO
        AUDIO
        IMAGE
        BACKGROUND_MUSIC
        BACKGROUND_VIDEO
        OTHER
    }
```

The system automatically classifies assets based on their file extensions:

| Asset Type | File Extensions |
|------------|----------------|
| Video | .mp4, .mkv, .flv, .avi, .mov, .wmv, .webm, .m4v |
| Audio | .mp3, .m4a, .wav, .flac, .aac, .ogg, .wma, .opus |
| Image | .jpg, .jpeg, .png, .gif, .bmp, .svg, .webp |
| Background Music | Same as Audio |
| Background Video | Same as Video |
| Other | Any other extension |

Sources: [shortGPT/config/asset_db.py:13-25](), [shortGPT/config/asset_db.py:171-195]()

## Asset Storage System

The AssetDatabase maintains two separate collections for assets:

1. **Local Assets** - Media files stored on the local file system
2. **Remote Assets** - References to external media (primarily YouTube videos)

```mermaid
graph TD
    subgraph "AssetDatabase"
        addLocal["add_local_asset()"] --> localDB["local_assets (TinyMongoDocument)"]
        addRemote["add_remote_asset()"] --> remoteDB["remote_assets (TinyMongoDocument)"]
        getAsset["get_asset_link()"] --> assetResolution["Asset Resolution Logic"]
        
        assetResolution -- "Local asset" --> localPath["Return local file path"]
        assetResolution -- "Remote asset" --> remoteURL["Process and return URL"]
        assetResolution -- "YouTube audio" --> downloadAudio["Download audio and return path"]
    end
    
    localDB --> localFS["File System (public/ directory)"]
    remoteDB --> youtube["YouTube URLs"]
```

Sources: [shortGPT/config/asset_db.py:33-46](), [shortGPT/config/asset_db.py:52-70]()

## Asset Database Operations

The `AssetDatabase` class provides several key operations for managing assets:

### Adding Assets

Assets can be added to the database in two ways:

1. **Local assets** - Files stored in the filesystem, typically in the `public/` directory
2. **Remote assets** - URLs to external resources, primarily YouTube videos

```mermaid
sequenceDiagram
    participant Client
    participant AssetDB as "AssetDatabase"
    participant FileSystem
    
    Client->>AssetDB: add_local_asset(name, asset_type, path)
    AssetDB->>AssetDB: local_assets._save({name: metadata})
    
    Client->>AssetDB: add_remote_asset(name, asset_type, url)
    AssetDB->>AssetDB: remote_assets._save({name: metadata})
    
    Client->>AssetDB: sync_local_assets()
    AssetDB->>FileSystem: Scan public/ directory
    FileSystem-->>AssetDB: File list
    AssetDB->>AssetDB: Add missing assets to database
```

Sources: [shortGPT/config/asset_db.py:52-70](), [shortGPT/config/asset_db.py:108-119]()

### Retrieving Assets

When an asset is requested by name, the database determines its location and returns the appropriate link:

```mermaid
flowchart TD
    Start["get_asset_link(key)"] --> CheckLocal["Check if asset exists in local_assets"]
    
    CheckLocal -- "Yes" --> UpdateLocalTS["Update timestamp"]
    UpdateLocalTS --> ReturnLocalPath["Return local file path"]
    
    CheckLocal -- "No" --> CheckRemote["Check if asset exists in remote_assets"]
    CheckRemote -- "Yes" --> UpdateRemoteTS["Update timestamp"]
    UpdateRemoteTS --> CheckYouTube["Check if asset is from YouTube"]
    
    CheckYouTube -- "Yes" --> CheckAudio["Check if asset is audio"]
    CheckAudio -- "Yes" --> DownloadAudio["Download YouTube audio"]
    DownloadAudio --> ReturnAudioPath["Return audio file path"]
    
    CheckAudio -- "No" --> CheckExpired["Check if URL is expired"]
    CheckExpired -- "Not expired" --> ReturnCachedURL["Return cached URL"]
    CheckExpired -- "Expired" --> UpdateURL["Update YouTube URL"]
    UpdateURL --> ReturnNewURL["Return new URL"]
    
    CheckYouTube -- "No" --> ReturnDirectURL["Return direct URL"]
    
    CheckRemote -- "No" --> RaiseError["Raise ValueError"]
```

Sources: [shortGPT/config/asset_db.py:121-137](), [shortGPT/config/asset_db.py:197-341]()

### Removing Assets

Assets can be removed from the database, and for local assets, the associated file is also deleted:

```mermaid
flowchart TD
    Start["remove_asset(name)"] --> CheckLocal["Check if asset exists in local_assets"]
    
    CheckLocal -- "Yes" --> CheckRequired["Check if asset is required"]
    CheckRequired -- "Not required" --> DeleteFile["Delete file from filesystem"]
    DeleteFile --> RemoveFromLocal["Remove from local_assets"]
    
    CheckRequired -- "Required" --> Skip["Skip deletion"]
    
    CheckLocal -- "No" --> CheckRemote["Check if asset exists in remote_assets"]
    CheckRemote -- "Yes" --> RemoveFromRemote["Remove from remote_assets"]
    
    CheckRemote -- "No" --> RaiseError["Raise ValueError"]
```

Sources: [shortGPT/config/asset_db.py:72-79](), [shortGPT/config/asset_db.py:157-170]()

## Asset Library User Interface

The Asset Library UI provides a user-friendly interface for managing assets:

```mermaid
graph TD
    subgraph "Asset Library UI"
        AddSection["Asset Addition Section"] --> RemoteFlow["Add YouTube Assets"]
        AddSection --> LocalFlow["Add Local Assets"]
        
        BrowseSection["Asset Browsing Section"] --> AssetList["Asset Dataframe"]
        AssetList --> PreviewPanel["Asset Preview"]
        
        DeleteButton["Delete Button"] --> RemoveAsset["Asset Removal"]
    end
    
    RemoteFlow --> AssetDatabase["AssetDatabase.add_remote_asset()"]
    LocalFlow --> FileUpload["File Upload"]
    FileUpload --> AssetDatabase["AssetDatabase.add_local_asset()"]
    
    AssetList --> GetAssets["AssetDatabase.get_df()"]
    RemoveAsset --> RemoveAssetDB["AssetDatabase.remove_asset()"]
```

The UI is divided into two main sections:

1. **Asset Addition** - Allows users to add new assets from YouTube or local files
2. **Asset Browsing** - Displays existing assets with preview capabilities

Sources: [gui/ui_tab_asset_library.py:16-59]()

## YouTube Asset Handling

The Asset Management system provides special handling for YouTube assets:

1. For audio assets (like background music), the system downloads the audio from YouTube and stores it locally
2. For video assets, the system caches the YouTube URL and refreshes it when it expires
3. The system tracks asset duration for both local and remote assets

```mermaid
flowchart TD
    GetYouTubeAsset["_get_youtube_asset_link(key, asset)"] --> CheckType["Check asset type"]
    
    CheckType -- "Audio/Music" --> DownloadAudio["Download YouTube audio"]
    DownloadAudio --> SaveLocal["Save to local_assets"]
    SaveLocal --> ReturnLocalPath["Return local file path"]
    
    CheckType -- "Video" --> CheckURL["Check for cached URL"]
    CheckURL -- "Has valid URL" --> ReturnCachedURL["Return cached URL"]
    
    CheckURL -- "No valid URL" --> UpdateDuration["Update YouTube asset duration"]
    UpdateDuration --> ReturnNewURL["Return new URL"]
```

Sources: [shortGPT/config/asset_db.py:312-341](), [shortGPT/config/asset_db.py:290-309]()

## Integration with Content Pipeline

The Asset Management system integrates with the content creation pipeline by providing assets to Content Engines and the Editing Framework:

```mermaid
flowchart LR
    subgraph "Content Creation Pipeline"
        ContentEngine["Content Engine"] --> ScriptGen["Script Generation"]
        ContentEngine --> AssetCollection["Asset Collection"]
        ContentEngine --> EditingStep["Editing Process"]
        
        AssetCollection --> GetAssets["Request Assets by Name"]
    end
    
    GetAssets --> AssetDatabase["AssetDatabase.get_asset_link()"]
    
    AssetDatabase --> ResolveAsset["Resolve Asset Location"]
    ResolveAsset --> ReturnLink["Return Asset Link"]
    
    ReturnLink --> EditingStep
```

This integration allows content engines to reference assets by name without needing to know their storage details or handle YouTube URL management.

Sources: [shortGPT/config/asset_db.py:121-136]()

## Data Structure

Asset metadata is stored in a JSON-based database using the `TinyMongoDocument` class. Each asset entry contains the following information:

| Field | Description |
|-------|-------------|
| type | Asset type (video, audio, image, etc.) |
| path/url | File path (local) or URL (remote) |
| ts | Timestamp of last access |
| duration | For audio/video assets, the duration in seconds (if available) |
| remote_url | For YouTube assets, the cached direct URL (base64 encoded) |

Sources: [shortGPT/config/asset_db.py:37-46](), [shortGPT/config/asset_db.py:53-69]()

## Key Components and Files

The Asset Management system is primarily implemented in these files:

1. `shortGPT/config/asset_db.py` - Contains the `AssetDatabase` class and `AssetType` enum
2. `gui/ui_tab_asset_library.py` - Implements the Asset Library UI

Together, these components provide a robust system for managing media assets used in automated content creation.

Sources: [shortGPT/config/asset_db.py](), [gui/ui_tab_asset_library.py]()

---

# Page: AssetDatabase

# AssetDatabase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/asset_components.py](gui/asset_components.py)
- [gui/ui_tab_asset_library.py](gui/ui_tab_asset_library.py)
- [shortGPT/config/asset_db.py](shortGPT/config/asset_db.py)

</details>



The AssetDatabase is a core component of ShortGPT's asset management system, responsible for tracking, organizing, and retrieving media assets used in content generation. This class provides a unified interface for managing both local and remote assets (such as YouTube videos, images, and audio files) that are used by content engines during video creation.

For information about media API integration with external services like Pexels and Bing, see [Media API Integration](#4.2).

## 1. Overview and Purpose

The AssetDatabase serves as the central registry for all media assets within ShortGPT, providing:

- Storage and retrieval of asset metadata
- Classification of assets by type (video, audio, image, etc.)
- Access to both local files and remote resources
- Duration information for time-based assets
- Synchronization of file system with database records

```mermaid
flowchart TB
    subgraph "ShortGPT System"
        CE["Content Engines"]
        EF["Editing Framework"]
        UI["User Interface"]
        
        subgraph "Asset Management"
            AD["AssetDatabase"]
            MAI["Media API Integration"]
        end
        
        CE -->|"Uses assets for\ncontent generation"| AD
        EF -->|"Retrieves assets\nfor rendering"| AD
        UI -->|"Manages through\nAsset Library"| AD
        AD -->|"Gets remote\nassets from"| MAI
    end
```

Sources: [shortGPT/config/asset_db.py:27-31]()

## 2. Asset Types and Classification

The AssetDatabase classifies assets into six distinct types using the `AssetType` enum:

| Asset Type | Description | Common Use Case |
|------------|-------------|-----------------|
| VIDEO | General video files | Main content or clips |
| AUDIO | Audio files | Speech, sound effects |
| IMAGE | Static images | Visual elements |
| BACKGROUND_MUSIC | Music tracks | Video soundtracks |
| BACKGROUND_VIDEO | Background footage | Video backdrops |
| OTHER | Miscellaneous files | Any other asset type |

The system automatically categorizes files based on their extension:

- **Audio Extensions**: .mp3, .m4a, .wav, .flac, .aac, .ogg, .wma, .opus
- **Image Extensions**: .jpg, .jpeg, .png, .gif, .bmp, .svg, .webp  
- **Video Extensions**: .mp4, .mkv, .flv, .avi, .mov, .wmv, .webm, .m4v

```mermaid
classDiagram
    class AssetType {
        <<enum>>
        VIDEO
        AUDIO
        IMAGE
        BACKGROUND_MUSIC
        BACKGROUND_VIDEO
        OTHER
    }
    
    class FileExtensions {
        AUDIO_EXTENSIONS
        IMAGE_EXTENSIONS
        VIDEO_EXTENSIONS
    }
    
    class AssetDatabase {
        local_assets
        remote_assets
        +add_local_asset()
        +add_remote_asset()
        +_add_local_asset_from_path()
    }
    
    AssetType <-- AssetDatabase : uses
    FileExtensions <-- AssetDatabase : determines type from
```

Sources: [shortGPT/config/asset_db.py:13-25](), [shortGPT/config/asset_db.py:171-188]()

## 3. Database Structure

The AssetDatabase uses a document-oriented storage model built on TinyMongo (a lightweight MongoDB-like database):

```mermaid
flowchart TB
    subgraph "AssetDatabase"
        direction TB
        LA["local_assets\nTinyMongoDocument"]
        RA["remote_assets\nTinyMongoDocument"]
    end
    
    subgraph "Storage Format"
        direction TB
        LF["Local Asset Format\n{\n  name: {\n    type: string,\n    path: string,\n    ts: timestamp,\n    duration?: string\n  }\n}"]
        RF["Remote Asset Format\n{\n  name: {\n    type: string,\n    url: string,\n    ts: timestamp,\n    remote_url?: string,\n    duration?: string\n  }\n}"]
    end
    
    LA --- LF
    RA --- RF
```

Sources: [shortGPT/config/asset_db.py:37-46]()

### 3.1 Local Assets

Local assets are stored directly in the ShortGPT file system (typically under the `public/` directory) and referenced in the database with their file paths. Each local asset entry contains:

- **type**: The asset type (from AssetType enum)
- **path**: Local file path
- **ts**: Timestamp of last access/update
- **duration**: For audio and video assets, the duration in seconds (optional)

### 3.2 Remote Assets

Remote assets are external resources (primarily YouTube videos) referenced by URL. Each remote asset entry contains:

- **type**: The asset type (from AssetType enum) 
- **url**: Original URL (e.g., YouTube link)
- **ts**: Timestamp of last access/update
- **remote_url**: Encoded direct download URL (for YouTube assets)
- **duration**: For audio and video assets, the duration in seconds (optional)

Sources: [shortGPT/config/asset_db.py:53-70](), [shortGPT/config/asset_db.py:290-341]()

## 4. Core Functionality

The AssetDatabase provides several key methods for managing and accessing assets:

### 4.1 Asset Retrieval

```mermaid
sequenceDiagram
    participant CE as "Content Engine"
    participant AD as "AssetDatabase"
    participant FS as "File System"
    participant YT as "YouTube"
    
    CE->>AD: get_asset_link("asset_name")
    alt Asset is local
        AD->>FS: Check local path
        FS-->>AD: Return file path
        AD-->>CE: Return local file path
    else Asset is remote (YouTube)
        AD->>AD: Check if valid cached link exists
        alt Valid cached link exists
            AD-->>CE: Return cached remote URL
        else Need to fetch new link
            AD->>YT: Fetch video information
            YT-->>AD: Return video URL and duration
            AD->>AD: Update asset info with new URL
            AD-->>CE: Return remote URL
        end
    end
```

The most common method for accessing assets is `get_asset_link(key)`, which:
- Updates the asset's timestamp
- For local assets, returns the file path
- For YouTube assets, either returns a cached link if valid or fetches a new direct link

For audio/video assets, `get_asset_duration(key)` provides the media duration.

Sources: [shortGPT/config/asset_db.py:121-136](), [shortGPT/config/asset_db.py:139-154]()

### 4.2 Asset Addition

Assets can be added to the database in two ways:

1. **Local assets** via `add_local_asset(name, asset_type, path)`: Registers a file from the local file system
2. **Remote assets** via `add_remote_asset(name, asset_type, url)`: Registers a remote resource by URL

The system also automatically synchronizes local assets through `sync_local_assets()`, which scans the `public/` directory for new files and adds them to the database.

Sources: [shortGPT/config/asset_db.py:53-70](), [shortGPT/config/asset_db.py:108-118]()

### 4.3 Asset Removal

The `remove_asset(name)` method:
- Deletes the asset entry from the database
- For local assets, also removes the file from the file system (unless marked as "required")

Sources: [shortGPT/config/asset_db.py:72-79](), [shortGPT/config/asset_db.py:157-170]()

### 4.4 Data Retrieval

The `get_df(source=None)` method returns asset information as a pandas DataFrame, which is primarily used by the UI to display asset information. It can filter by source ('local' or 'youtube').

Sources: [shortGPT/config/asset_db.py:81-106]()

## 5. Special Handling for YouTube Assets

YouTube assets receive special treatment in the AssetDatabase:

```mermaid
flowchart TD
    YA["YouTube Asset Request"] -->|"get_asset_link()"| CL{"Cached link\nvalid?"}
    CL -->|"Yes"| RE["Return cached link"]
    CL -->|"No"| FN["Fetch new link"]
    FN -->|"_update_youtube_asset_duration()"| UL["Update asset with\nnew link & duration"]
    UL --> RE
    
    YAU["YouTube Audio\nRequest"] -->|"_get_youtube_asset_link()"| DA{"is audio\nor music?"}
    DA -->|"Yes"| DL["Download as local file\nvia downloadYoutubeAudio()"]
    DA -->|"No"| CL
    DL --> SL["Save as local asset"]
    SL --> RL["Return local path"]
```

For YouTube assets:
1. When retrieving a YouTube video, the system checks if the cached direct URL is still valid
2. If invalid, it fetches a new direct URL using `_update_youtube_asset_duration()`
3. For YouTube audio assets, the file is actually downloaded to the local file system using `downloadYoutubeAudio()` and then registered as a local asset

Sources: [shortGPT/config/asset_db.py:212-341]()

## 6. Integration with User Interface

The AssetDatabase is primarily accessed through the Asset Library UI, which provides functionality for:

- Adding local and YouTube assets
- Browsing existing assets
- Previewing assets
- Deleting assets

```mermaid
flowchart TB
    subgraph "Asset Library UI"
        direction TB
        AU["Asset Upload"]
        AB["Asset Browser"]
        AP["Asset Preview"]
    end
    
    subgraph "Asset Components"
        direction TB
        BVC["Background Video Checkbox"]
        BMC["Background Music Checkbox"]
    end
    
    AU -->|"add_local_asset()\nadd_remote_asset()"| AD["AssetDatabase"]
    AB -->|"get_df()"| AD
    AP -->|"get_asset_link()"| AD
    AB -->|"remove_asset()"| AD
    
    AD -->|"getBackgroundVideoChoices()"| BVC
    AD -->|"getBackgroundMusicChoices()"| BMC
```

The `AssetComponentsUtils` class provides UI components that display and select assets from the AssetDatabase, including background video and music checkboxes used in content creation UIs.

Sources: [gui/ui_tab_asset_library.py:11-197](), [gui/asset_components.py:12-100]()

## 7. Usage in Content Engines

Content engines utilize the AssetDatabase to:

1. Retrieve background videos and music
2. Access asset information (like duration) for timeline planning
3. Create references to assets in editing schemas

When a content engine needs an asset, it typically:
1. Gets the asset name from user input or configuration
2. Calls `AssetDatabase.get_asset_link(asset_name)` to get the file path or URL
3. Uses `AssetDatabase.get_asset_duration(asset_name)` to get the duration if needed
4. Incorporates the asset into the editing schema for the video

Sources: [shortGPT/config/asset_db.py:27-46]()

## 8. Implementation Details

### 8.1 Database Files

The AssetDatabase uses two JSON files for persistence:
- Template database: `.database/template_asset_db.json`
- Active database: `.database/asset_db.json`

When the system is first initialized, if the active database doesn't exist, it's created from the template.

### 8.2 Default Assets

The system includes a default "subscribe animation" remote asset that's added to new databases:

```python
if not remote_assets._get('subscribe animation'):
    remote_assets._save({
        'subscribe animation':{
            "type": AssetType.VIDEO.value,
            "url": "https://www.youtube.com/watch?v=72WhUT0OM98",
            "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    })
```

Sources: [shortGPT/config/asset_db.py:33-46]()

### 8.3 Asset Duration Handling

For audio and video assets, the system stores and retrieves duration information:
- For local assets, duration is extracted on first access using `get_asset_duration()`
- For YouTube assets, duration is fetched along with the URL and cached in the database

Sources: [shortGPT/config/asset_db.py:232-308]()

## 9. Summary

The AssetDatabase is a central component in ShortGPT's asset management system that:
- Maintains a registry of all local and remote media assets
- Provides a unified interface for accessing assets regardless of their storage location
- Handles the complexities of YouTube asset retrieval and caching
- Automatically categorizes assets by type based on file extensions
- Integrates with the UI to allow users to manage their asset library
- Supplies assets to the content engines for video generation

This system allows ShortGPT to seamlessly work with a mix of local files and remote resources when generating content.

---

# Page: Media API Integration

# Media API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/api_utils/image_api.py](shortGPT/api_utils/image_api.py)
- [shortGPT/audio/__init__.py](shortGPT/audio/__init__.py)
- [shortGPT/config/languages.py](shortGPT/config/languages.py)

</details>



## Purpose and Scope

This document details ShortGPT's integration with external media APIs for retrieving images and videos for content creation. The Media API Integration is a critical component of the asset management system, allowing content engines to source visual materials from external providers like Bing Images and potentially other services. For information about the overall asset management system, see [AssetDatabase](#4.1).

## Overview of Media API Integration

ShortGPT's content creation requires a diverse set of visual assets. The Media API Integration provides a standardized way to search for and retrieve media assets from external sources, which are then used by the content engines to create engaging video content.

```mermaid
flowchart TD
    subgraph "Content Engines"
        CE["AbstractContentEngine"]
        SCE["ContentShortEngine"]
        VCE["ContentVideoEngine"]
    end
    
    subgraph "Asset Management System"
        AMD["AssetDatabase"]
        
        subgraph "Media API Integration"
            BingAPI["Bing Images API"]
            OtherAPIs["Other Media APIs"]
        end
    end
    
    CE --> AMD
    SCE --> AMD
    VCE --> AMD
    
    AMD --> BingAPI
    AMD --> OtherAPIs
```

Sources: [shortGPT/api_utils/image_api.py:38-77]()

## Supported Media APIs

Currently, the implementation focuses on Bing Images API integration, with potential support for other services as suggested in the architecture diagrams.

### Bing Images API

The Bing Images API integration allows ShortGPT to search for and retrieve images based on query terms. This is particularly useful for creating visually rich content without requiring manual asset collection.

```mermaid
sequenceDiagram
    participant "Content Engine" as CE
    participant "getBingImages" as BingFn
    participant "Bing Image Search" as BingAPI

    CE->>BingFn: query search term
    BingFn->>BingFn: Format query with URL encoding
    BingFn->>BingFn: Configure retry strategy
    BingFn->>BingAPI: Send HTTP GET request
    BingAPI->>BingFn: Return HTML response
    BingFn->>BingFn: Extract image URLs with _extractBingImages()
    BingFn->>CE: Return list of image metadata
```

Sources: [shortGPT/api_utils/image_api.py:38-77]()

## Implementation Details

### Bing Images Integration

The Bing Images integration is implemented in the `getBingImages` function, which takes a search query and an optional number of retries:

1. The query is URL-encoded for use in the search URL
2. A requests session is created with a retry strategy to handle potential server errors
3. The function sends a GET request to Bing's image search endpoint
4. The HTML response is parsed using the `_extractBingImages` helper function
5. The function returns a list of image metadata, including URLs, widths, and heights

The extraction function uses regular expressions to find image URLs and their dimensions in the HTML response:

```mermaid
classDiagram
    class "getBingImages" {
        +String query
        +Int retries
        +List~Dict~ images
        +send_request()
        +extract_images()
    }
    
    class "_extractBingImages" {
        +String html
        +List~Dict~ result
        +extract_with_regex()
    }
    
    class "ImageMetadata" {
        +String url
        +Int width
        +Int height
    }
    
    "getBingImages" --> "_extractBingImages" : calls
    "_extractBingImages" --> "ImageMetadata" : creates
```

Sources: [shortGPT/api_utils/image_api.py:8-18](), [shortGPT/api_utils/image_api.py:38-77]()

### Error Handling and Resilience

The Bing Images integration includes robust error handling:

1. Configurable retry mechanism for transient errors
2. SSL error handling with exponential backoff
3. Status code validation to ensure successful responses
4. Proper exception propagation with descriptive error messages

This resilience is critical for automated content generation pipelines where reliability is important.

Sources: [shortGPT/api_utils/image_api.py:43-74]()

## Integration with Asset Management

The Media API Integration serves as a data source for the Asset Management system. When content engines require visual assets, they can request them through the Asset Management layer, which may source them from the Media APIs.

```mermaid
flowchart TD
    subgraph "Content Creation Pipeline"
        ScriptGen["Script Generation"]
        AssetCollection["Asset Collection"]
        Editing["Video Editing"]
    end
    
    subgraph "Asset Management"
        AssetDB["AssetDatabase"]
        LocalAssets["Local Assets"]
        RemoteAssets["Remote Assets"]
    end
    
    subgraph "Media API Integration"
        ImageAPI["image_api.py"]
        BingImage["getBingImages()"]
        Extraction["_extractBingImages()"]
    end
    
    ScriptGen --> AssetCollection
    AssetCollection --> AssetDB
    AssetDB --> Editing
    
    AssetDB --> LocalAssets
    AssetDB --> RemoteAssets
    RemoteAssets --> ImageAPI
    ImageAPI --> BingImage
    BingImage --> Extraction
```

Sources: [shortGPT/api_utils/image_api.py]()

## Usage Example

When a content engine needs images related to a specific topic, it would typically:

1. Generate appropriate search terms based on the content script
2. Call `getBingImages` with these search terms
3. Process the returned image metadata to select appropriate images
4. Download or reference the selected images for inclusion in the content

| Parameter | Type | Description |
|-----------|------|-------------|
| query | String | The search term for finding relevant images |
| retries | Integer (optional) | Number of retry attempts in case of failure (default: 5) |

Return value: A list of dictionaries, each containing `url`, `width`, and `height` for an image.

Sources: [shortGPT/api_utils/image_api.py:38-77]()

## Other Media API Considerations

While the current implementation focuses on Bing Images, the architecture suggests potential integration with other media sources:

1. Google Images (partially implemented with `_extractGoogleImages`)
2. Pexels (mentioned in system architecture diagrams)
3. YouTube (mentioned in system architecture diagrams)

These additional integrations would follow similar patterns, providing standardized interfaces for searching and retrieving media assets from different sources.

Sources: [shortGPT/api_utils/image_api.py:21-33]()

## Language Support

The Media API integration supports multilingual queries, which is particularly important for generating content in different languages. The system leverages ShortGPT's language utilities to ensure proper query formatting for different target languages.

This functionality complements the extensive language support in ShortGPT, as defined in the `languages.py` configuration.

Sources: [shortGPT/config/languages.py]()

## Security Considerations

The current implementation includes some security considerations:

1. Configurable SSL verification (currently disabled with `verify=False`)
2. Custom User-Agent to prevent API rejections
3. Proper error handling to prevent service disruptions

Note that disabling SSL verification is generally not recommended for production environments and should be reconsidered for security-sensitive deployments.

Sources: [shortGPT/api_utils/image_api.py:56-61]()

---

# Page: Voice and Audio Processing

# Voice and Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/api_utils/image_api.py](shortGPT/api_utils/image_api.py)
- [shortGPT/audio/__init__.py](shortGPT/audio/__init__.py)
- [shortGPT/audio/audio_utils.py](shortGPT/audio/audio_utils.py)
- [shortGPT/config/languages.py](shortGPT/config/languages.py)
- [shortGPT/engine/content_translation_engine.py](shortGPT/engine/content_translation_engine.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of ShortGPT's voice and audio processing capabilities. It covers the text-to-speech (TTS) voice generation system, audio manipulation utilities, and language support functionality used throughout the content creation pipelines. For information about how these components integrate with the content generation process, see [Content Engine System](#2).

## Overview

ShortGPT's voice and audio processing system enables automated voiceover generation and audio manipulation for content creation. The system provides a consistent interface for different TTS providers, supports multiple languages, and includes utilities for audio manipulation such as speed adjustment, transcription, and speech block detection.

```mermaid
flowchart TD
    subgraph "Voice and Audio System"
        direction TB
        VM["VoiceModule
        (Abstract Interface)"]
        ELTTS["ElevenLabsVoiceModule"]
        ETSS["EdgeTTSVoiceModule"]
        AU["Audio Utilities"]
        LS["Language Support"]
    end
    
    VM --> ELTTS
    VM --> ETSS
    
    subgraph "External Services"
        ELAPI["ElevenLabs API"]
        ETAPI["Edge TTS API"]
    end
    
    ELTTS --> ELAPI
    ETSS --> ETAPI
    
    subgraph "Content Engines"
        CE["Content Engines"]
    end
    
    CE -- "Uses" --> VM
    CE -- "Uses" --> AU
    CE -- "Configures" --> LS
    
    subgraph "Audio Utilities"
        AD["Audio Duration"]
        WH["Whisper Transcription"]
        AS["Audio Speed Adjustment"]
        SB["Speech Block Detection"]
    end
    
    AU --> AD
    AU --> WH
    AU --> AS
    AU --> SB
```

Sources: [shortGPT/audio/__init__.py](), [shortGPT/audio/audio_utils.py]()

## Voice Module System

The Voice Module system provides a unified interface for different text-to-speech (TTS) providers. This abstraction allows the content engines to generate voiceovers without being tightly coupled to specific TTS services.

```mermaid
classDiagram
    class VoiceModule {
        <<Abstract>>
        +generate_voice(text, outputFile)
        +get_remaining_characters()
        +set_voice_settings(settings)
    }
    
    class ElevenLabsVoiceModule {
        -apiKey: string
        -voiceID: string
        -stability: float
        -similarity: float
        +generate_voice(text, outputFile)
        +get_remaining_characters()
        +set_voice_settings(settings)
    }
    
    class EdgeTTSVoiceModule {
        -voiceName: string
        -language: Language
        -gender: string
        +generate_voice(text, outputFile)
        +get_remaining_characters()
        +set_voice_settings(settings)
    }
    
    VoiceModule <|-- ElevenLabsVoiceModule
    VoiceModule <|-- EdgeTTSVoiceModule
```

The VoiceModule interface defines these key operations:

1. `generate_voice(text, outputFile)`: Converts text to spoken audio and saves it to the specified output file
2. `get_remaining_characters()`: Returns the number of characters that can still be processed (relevant for services with usage limits)
3. `set_voice_settings(settings)`: Configures voice parameters like voice ID, stability, and similarity

Voice modules are used by content engines, which pass text content to be converted to speech:

```mermaid
sequenceDiagram
    participant CE as ContentEngine
    participant VM as VoiceModule
    participant TTS as TTS Service
    
    CE->>VM: generate_voice(text, outputFile)
    VM->>TTS: API request with text
    TTS-->>VM: Audio data
    VM->>VM: Save to outputFile
    VM-->>CE: Return outputFile path
    
    CE->>VM: get_remaining_characters()
    VM->>TTS: Check quota/usage
    TTS-->>VM: Characters remaining
    VM-->>CE: Return character count
```

Sources: [shortGPT/engine/content_translation_engine.py:12-13](), [shortGPT/engine/content_translation_engine.py:25-33]()

## Audio Utility Functions

ShortGPT includes several utility functions for audio processing:

### Audio Transcription

The system uses Whisper for audio transcription, which enables:
- Converting speech to text for content analysis
- Generating captions for videos
- Identifying speech segments for translation

```python
# Function to transcribe audio files
def audioToText(filename, model_size="base"):
    from whisper_timestamped import load_model, transcribe_timestamped
    global WHISPER_MODEL
    if (WHISPER_MODEL == None):
        WHISPER_MODEL = load_model(model_size)
    gen = transcribe_timestamped(WHISPER_MODEL, filename, verbose=False, fp16=False)
    return gen
```

Sources: [shortGPT/audio/audio_utils.py:72-78]()

### Audio Speed Adjustment

The system can adjust audio playback speed to match desired durations:

```python
# Function to speed up audio to match expected duration
def speedUpAudio(tempAudioPath, outputFile, expected_duration=None):
    tempAudioPath, duration = get_asset_duration(tempAudioPath, False)
    if not expected_duration:
        if (duration > 57):
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tempAudioPath, '-af', f'atempo={(duration/57):.5f}', outputFile])
        else:
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tempAudioPath, outputFile])
    else:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', tempAudioPath, '-af', f'atempo={(duration/expected_duration):.5f}', outputFile])
    if (os.path.exists(outputFile)):
        return outputFile
```

This function is particularly important in the content translation process, where translated audio segments need to match the timing of the original content.

Sources: [shortGPT/audio/audio_utils.py:45-56]()

### Audio Download and Processing

For content that uses external audio sources, the system provides utilities to download and process them:

```python
# Function to download audio from YouTube
def downloadYoutubeAudio(url, outputFile):
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "no_color": True,
        "no_call_home": True,
        "no_check_certificate": True,
        "format": "bestaudio/best", 
        "outtmpl": outputFile
    }
    # ... implementation details ...
```

Sources: [shortGPT/audio/audio_utils.py:15-43]()

### Background Audio Separation

For videos with mixed audio, the system can separate speech from background music:

```python
def run_background_audio_split(sound_file_path):
    # Uses spleeter to separate vocals from background music
    # ... implementation details ...
```

Sources: [shortGPT/audio/audio_utils.py:90-106]()

## Language Support

ShortGPT provides extensive multi-language support for voice generation and content translation. The system defines:

1. A comprehensive `Language` enum with 79 supported languages
2. Mappings between languages and their ISO code acronyms
3. Voice name mappings for different TTS services

### Language Enumeration

The `Language` enum in `languages.py` defines all supported languages:

```python
class Language(Enum):
    ENGLISH = "English"
    SPANISH = "Spanish"
    FRENCH = "French"
    # ... and many more languages
```

Sources: [shortGPT/config/languages.py:4-79]()

### Language Mappings

The system provides bidirectional mappings between language names and ISO code acronyms:

```python
LANGUAGE_ACRONYM_MAPPING = {
    Language.ENGLISH: "en",
    Language.SPANISH: "es",
    # ... more mappings
}

ACRONYM_LANGUAGE_MAPPING = {v: k for k, v in LANGUAGE_ACRONYM_MAPPING.items()}
```

These mappings are used to:
- Convert between full language names and acronyms
- Identify languages from transcription results
- Configure TTS services with the correct language codes

Sources: [shortGPT/config/languages.py:90-167]()

### Voice Configurations

For each language, the system defines appropriate voice configurations for different TTS providers:

```python
EDGE_TTS_VOICENAME_MAPPING = {
    Language.ENGLISH: {'male': 'en-AU-WilliamNeural', 'female': 'en-AU-NatashaNeural'},
    Language.SPANISH: {'male': 'es-AR-TomasNeural', 'female': 'es-AR-ElenaNeural'},
    # ... more voice mappings
}

ELEVEN_SUPPORTED_LANGUAGES = [
    Language.ENGLISH,
    Language.SPANISH,
    # ... other supported languages
]
```

These mappings ensure that when a language is selected, the system can automatically choose an appropriate voice for that language.

Sources: [shortGPT/config/languages.py:81-88](), [shortGPT/config/languages.py:169-245]()

## Integration with Content Engines

Voice and audio processing is a critical part of the content creation workflow. The primary integration point is through the `ContentTranslationEngine`, which uses voice modules to generate translated audio for videos.

```mermaid
sequenceDiagram
    participant CE as ContentTranslationEngine
    participant VM as VoiceModule
    participant AU as AudioUtils
    participant EE as EditingEngine
    
    Note over CE,VM: Translation Pipeline
    
    CE->>AU: audioToText(video_audio)
    AU-->>CE: Return transcription
    
    CE->>CE: Extract speech blocks
    
    loop For each speech block
        CE->>CE: Translate text
        CE->>VM: generate_voice(translated_text, output_path)
        VM-->>CE: Return voice file path
        CE->>AU: speedUpAudio(voice_file, expected_duration)
        AU-->>CE: Return adjusted audio
    end
    
    CE->>EE: Add audio to editing steps
    CE->>EE: renderVideo(output_path)
```

The `ContentTranslationEngine` performs these key steps:

1. **Transcribe Audio**: Convert the original audio to text using Whisper
2. **Translate Content**: Translate the text to the target language
3. **Generate Translated Audio**: Use the voice module to create audio for each translated segment
4. **Speed Adjustment**: Adjust each audio segment to match the timing of the original content
5. **Editing and Rendering**: Combine all audio segments with the original video

Sources: [shortGPT/engine/content_translation_engine.py:23-131]()

## Performance Considerations

When working with voice and audio processing, several factors can affect performance:

| Consideration | Description | Impact |
|---------------|-------------|--------|
| Audio Quality | Higher quality voice generation requires more processing time | Affects production speed |
| Character Limits | TTS services often have character limits | May require API key rotation or paid plans for large projects |
| Language Support | Different TTS services support different languages | May need to use different voice modules for certain languages |
| Processing Time | Transcription and voice generation can be time-intensive | May become bottlenecks in the content creation pipeline |
| Timing Accuracy | Translated segments need to match original timing | Requires audio speed adjustment and careful synchronization |

The system handles these considerations by:
- Checking remaining character quotas before starting translation
- Adjusting audio speed to match timing constraints
- Providing multiple voice module options for different use cases

Sources: [shortGPT/engine/content_translation_engine.py:52-56](), [shortGPT/audio/audio_utils.py:45-56]()

## Conclusion

ShortGPT's voice and audio processing system provides a robust foundation for automated content creation. By abstracting TTS services behind a common interface, supporting multiple languages, and providing utilities for audio manipulation, the system enables complex workflows like video translation and voiceover generation.

The modular design allows for easy extension with new voice providers or audio processing capabilities while maintaining compatibility with the existing content engines.

---

# Page: Voice Modules

# Voice Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/api_utils/eleven_api.py](shortGPT/api_utils/eleven_api.py)
- [shortGPT/api_utils/image_api.py](shortGPT/api_utils/image_api.py)
- [shortGPT/audio/__init__.py](shortGPT/audio/__init__.py)
- [shortGPT/audio/edge_voice_module.py](shortGPT/audio/edge_voice_module.py)
- [shortGPT/config/languages.py](shortGPT/config/languages.py)
- [shortGPT/database/db_document.py](shortGPT/database/db_document.py)
- [shortGPT/utils/cli.py](shortGPT/utils/cli.py)
- [shortGPT/utils/requirements.py](shortGPT/utils/requirements.py)

</details>



## Purpose and Overview

The Voice Modules system in ShortGPT provides text-to-speech (TTS) capabilities for automated content creation. This component converts written scripts into spoken audio, supporting multiple languages and voice options. Voice Modules act as a critical bridge between text content generation and final audio output in the content creation pipeline.

This documentation focuses on the technical implementation of voice modules in ShortGPT, including the available providers, architecture, language support, and integration points.

For information about the broader audio processing system, see [Voice and Audio Processing](#5).
For language-specific implementation details, see [Language Support](#5.2).

Sources: [shortGPT/audio/edge_voice_module.py:1-52](), [shortGPT/api_utils/eleven_api.py:1-52]()

## Architecture

Voice Modules in ShortGPT follow a common interface pattern through an abstract base class, allowing different text-to-speech services to be used interchangeably.

### Voice Module Architecture

```mermaid
classDiagram
    class "VoiceModule" {
        <<abstract>>
        +update_usage()
        +get_remaining_characters()
        +generate_voice(text, outputfile)
    }
    
    class "EdgeTTSVoiceModule" {
        -voiceName: string
        +update_usage()
        +get_remaining_characters()
        +generate_voice(text, outputfile)
        -async_generate_voice(text, outputfile)
    }
    
    class "ElevenLabsVoiceModule" {
        -api: ElevenLabsAPI
        -voice: string
        -stability: float
        -clarity: float
        +update_usage()
        +get_remaining_characters()
        +generate_voice(text, outputfile)
    }
    
    class "ElevenLabsAPI" {
        -api_key: string
        -url_base: string
        -voices: dict
        +get_voices()
        +get_remaining_characters()
        +generate_voice(text, character, filename, stability, clarity)
    }
    
    "VoiceModule" <|-- "EdgeTTSVoiceModule"
    "VoiceModule" <|-- "ElevenLabsVoiceModule"
    "ElevenLabsVoiceModule" --> "ElevenLabsAPI"
```

Sources: [shortGPT/audio/edge_voice_module.py:16-52](), [shortGPT/api_utils/eleven_api.py:6-52]()

### Integration with Content Engines

```mermaid
flowchart TD
    subgraph "Content Engines"
        CE["AbstractContentEngine"]
        SCE["ContentShortEngine"]
        VCE["ContentVideoEngine"]
        TCE["ContentTranslationEngine"]
    end
    
    subgraph "Voice Modules System"
        VM["VoiceModule\n(Abstract Base)"]
        ETTM["EdgeTTSVoiceModule"]
        ELVM["ElevenLabsVoiceModule"]
    end
    
    subgraph "External Services"
        ETTS["Microsoft Edge TTS"]
        ELAPI["ElevenLabs API"]
    end
    
    CE --> VM
    SCE --> VM
    VCE --> VM
    TCE --> VM
    
    VM <|-- ETTM
    VM <|-- ELVM
    
    ETTM --> ETTS
    ELVM --> ELAPI
```

Sources: [shortGPT/audio/edge_voice_module.py:16-52](), [shortGPT/api_utils/eleven_api.py:6-52]()

## Voice Module Implementations

ShortGPT provides two primary voice module implementations, each connecting to a different text-to-speech service.

### EdgeTTSVoiceModule

The `EdgeTTSVoiceModule` leverages Microsoft's Edge TTS service for generating speech output. This module offers:

- Free text-to-speech capabilities with no usage limits
- Support for a wide range of languages and voices
- High-quality neural voices
- Asynchronous voice generation

The implementation uses the `edge_tts` Python package to interact with Microsoft's service.

Key method implementations:

- `get_remaining_characters()`: Always returns a large number since Edge TTS has no character limits
- `generate_voice(text, outputfile)`: Converts text to speech and saves it to the specified output file
- `async_generate_voice(text, outputfile)`: Asynchronous implementation of the voice generation process

Sources: [shortGPT/audio/edge_voice_module.py:16-52]()

### ElevenLabsVoiceModule

The `ElevenLabsVoiceModule` integrates with ElevenLabs' premium text-to-speech API for high-quality, realistic voice synthesis. Features include:

- Premium-quality neural voices
- Character limit tracking based on ElevenLabs subscription
- Voice customization with stability and clarity parameters
- Multi-language support (more limited than EdgeTTS)

This module works by interfacing with the `ElevenLabsAPI` class, which handles the direct API communication.

Sources: [shortGPT/api_utils/eleven_api.py:6-52]()

## Language Support

ShortGPT supports a wide range of languages for voice generation, with different levels of support depending on the voice provider.

### Supported Languages

The system defines 76 languages in the `Language` enum, ranging from common languages like English, Spanish, and French to less common ones like Khmer, Zulu, and Javanese.

```
Supported Languages:
- English, Spanish, French, Arabic, German, Polish, Italian, Portuguese (supported by both Edge TTS and ElevenLabs)
- 68 additional languages (supported by Edge TTS only)
```

Sources: [shortGPT/config/languages.py:4-79](), [shortGPT/config/languages.py:81-88]()

### Voice Mappings

Each language has designated male and female voice options in the Edge TTS system. These mappings are defined in the `EDGE_TTS_VOICENAME_MAPPING` dictionary:

| Language | Male Voice | Female Voice |
|----------|------------|--------------|
| English | en-AU-WilliamNeural | en-AU-NatashaNeural |
| Spanish | es-AR-TomasNeural | es-AR-ElenaNeural |
| French | fr-CA-AntoineNeural | fr-CA-SylvieNeural |
| German | de-DE-ConradNeural | de-DE-KatjaNeural |
| ... | ... | ... |

Sources: [shortGPT/config/languages.py:169-245]()

### Language Acronym Mapping

The system maintains mappings between language enums and their standard language codes (acronyms) in the `LANGUAGE_ACRONYM_MAPPING` dictionary:

```
English -> "en"
Spanish -> "es"
French -> "fr"
...
```

This mapping is used for integration with external APIs and services that require standard language codes.

Sources: [shortGPT/config/languages.py:90-166]()

## Voice Generation Process

### Text-to-Speech Flow

```mermaid
sequenceDiagram
    participant CE as "Content Engine"
    participant VM as "Voice Module"
    participant EP as "External Provider (Edge TTS/ElevenLabs)"
    participant FS as "File System"
    
    CE->>VM: generate_voice(script_text, output_path)
    alt EdgeTTSVoiceModule
        VM->>VM: Create asyncio event loop
        VM->>EP: Communicate with Edge TTS service
        EP-->>VM: Stream audio chunks
        VM->>FS: Write audio data to output file
    else ElevenLabsVoiceModule
        VM->>EP: Request voice generation with API call
        EP-->>VM: Return complete audio data
        VM->>FS: Write audio data to output file
    end
    VM-->>CE: Return path to generated audio file
```

Sources: [shortGPT/audio/edge_voice_module.py:27-52](), [shortGPT/api_utils/eleven_api.py:35-52]()

## Usage Examples

### Creating a Voice Module Instance

```python
# For Edge TTS
from shortGPT.audio.edge_voice_module import EdgeTTSVoiceModule
from shortGPT.config.languages import Language, EDGE_TTS_VOICENAME_MAPPING

# Get voice name for English male voice
voice_name = EDGE_TTS_VOICENAME_MAPPING[Language.ENGLISH]['male']

# Create voice module
voice_module = EdgeTTSVoiceModule(voice_name)
```

### Generating Voice Output

```python
# Convert text to speech
text = "Hello, this is a test of the ShortGPT voice module system."
output_file = "path/to/output/audio.mp3"

# Generate the voice file
result_file = voice_module.generate_voice(text, output_file)
```

## Best Practices

1. **Voice Provider Selection**:
   - Use EdgeTTSVoiceModule for free unlimited usage with good quality
   - Use ElevenLabsVoiceModule when premium voice quality is required

2. **Error Handling**:
   - Always implement proper error handling when using voice modules, as network issues or service interruptions can occur
   - Edge TTS implementation includes specific error handling for failed voice generation

3. **Performance Optimization**:
   - For batch processing, implement your own queuing mechanism to avoid overwhelming the services
   - Consider caching common phrases or sections to reduce API calls

4. **Language Compatibility**:
   - Verify language support before attempting to generate speech in a specific language
   - Remember that ElevenLabs has more limited language support compared to Edge TTS

Sources: [shortGPT/audio/edge_voice_module.py:16-52](), [shortGPT/api_utils/eleven_api.py:6-52](), [shortGPT/config/languages.py:81-88]()

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/api_utils/image_api.py](shortGPT/api_utils/image_api.py)
- [shortGPT/audio/__init__.py](shortGPT/audio/__init__.py)
- [shortGPT/audio/audio_utils.py](shortGPT/audio/audio_utils.py)
- [shortGPT/config/languages.py](shortGPT/config/languages.py)
- [shortGPT/engine/content_translation_engine.py](shortGPT/engine/content_translation_engine.py)

</details>



This document details the language support functionality within ShortGPT, including supported languages, translation capabilities, and voice generation across multiple languages. This page focuses specifically on how languages are represented, processed, and utilized throughout the system. For information about voice modules and audio processing, see [Voice Modules](#5.1).

## 1. Supported Languages

ShortGPT supports a comprehensive range of languages through its `Language` enum class. The system currently supports 79 languages, from widely spoken languages like English, Spanish, and Chinese to less common languages like Zulu, Khmer, and Maltese.

```mermaid
graph TD
    subgraph "Language Support System"
        LanguageEnum["Language Enum\n(79 languages)"]
        LangAcronym["Language-Acronym Mapping"]
        AcronymLang["Acronym-Language Mapping"]
    end
    
    subgraph "Voice Support"
        ElevenLabs["ElevenLabs Support\n(8 languages)"]
        EdgeTTS["EdgeTTS Support\n(79 languages)"]
        VoiceMap["Voice Name Mapping\n(male/female voices)"]
    end
    
    subgraph "Integration Points"
        TransEngine["ContentTranslationEngine"]
        VoiceModules["Voice Modules"]
        GPTTranslate["GPT Translation"]
    end
    
    LanguageEnum --> LangAcronym
    LangAcronym --> AcronymLang
    LanguageEnum --> ElevenLabs
    LanguageEnum --> EdgeTTS
    EdgeTTS --> VoiceMap
    
    LanguageEnum --> TransEngine
    LangAcronym --> TransEngine
    AcronymLang --> TransEngine
    VoiceMap --> VoiceModules
    TransEngine --> GPTTranslate
```

Sources: [shortGPT/config/languages.py:4-79](), [shortGPT/config/languages.py:81-88]()

### 1.1 ElevenLabs Supported Languages

ElevenLabs voice synthesis supports a subset of 8 languages:

| Language   | Support in ElevenLabs |
|------------|------------------------|
| English    | ✓                      |
| Spanish    | ✓                      |
| French     | ✓                      |
| Arabic     | ✓                      |
| German     | ✓                      |
| Polish     | ✓                      |
| Italian    | ✓                      |
| Portuguese | ✓                      |

Sources: [shortGPT/config/languages.py:81-88]()

### 1.2 Language Mappings

ShortGPT uses two primary mappings for language processing:

1. **Language-to-Acronym**: Maps Language enum values to ISO language codes
2. **Acronym-to-Language**: Maps ISO language codes back to Language enum values

These mappings facilitate interactions with external APIs and services that use standard language codes.

Sources: [shortGPT/config/languages.py:90-166](), [shortGPT/config/languages.py:167]()

## 2. Voice Generation across Languages

ShortGPT supports voice generation in multiple languages through EdgeTTS, which provides both male and female voice options for all supported languages. The system uses a comprehensive mapping of voice names for each language and gender.

```mermaid
graph LR
    subgraph "Voice Selection Process"
        Language["Language Selection"] --> Gender["Gender Selection"]
        Gender --> VoiceMapping["Voice Name Mapping"]
        VoiceMapping --> VoiceGeneration["Voice Generation"]
    end
    
    subgraph "Voice Integration"
        VoiceModule["VoiceModule Interface"]
        EdgeTTSModule["EdgeTTSVoiceModule"]
        ElevenLabsModule["ElevenLabsVoiceModule"]
    end
    
    Language --> VoiceModule
    VoiceModule --> EdgeTTSModule
    VoiceModule --> ElevenLabsModule
    EdgeTTSModule --> EDGE_TTS_VOICENAME_MAPPING["EDGE_TTS_VOICENAME_MAPPING"]
```

The voice name mapping provides specific neural voice model identifiers for each language and gender combination. For example:

- English (male): `en-AU-WilliamNeural`
- English (female): `en-AU-NatashaNeural`
- Arabic (male): `ar-AE-HamdanNeural`
- Arabic (female): `ar-AE-FatimaNeural`

Sources: [shortGPT/config/languages.py:169-246]()

## 3. Content Translation Engine

The `ContentTranslationEngine` is a central component that enables multilingual content creation. It handles the process of translating content from one language to another.

```mermaid
flowchart TD
    subgraph "ContentTranslationEngine Process"
        step1["1. Transcribe Audio"]
        step2["2. Translate Content"]
        step3["3. Generate Translated Audio"]
        step4["4. Edit and Render Video"]
        step5["5. Add Metadata"]
    end
    
    subgraph "Language Detection"
        whisper["Whisper Model"] --> langDetect["Language Detection"]
        langDetect --> ACRONYM_LANGUAGE_MAPPING
        ACRONYM_LANGUAGE_MAPPING --> targetCheck["Check Against Target"]
    end
    
    subgraph "Translation Components"
        gptTranslate["translateContent Function"]
        voiceGeneration["Voice Generation"]
        captionsGen["Captions Generation"]
    end
    
    step1 --> whisper
    targetCheck --"Different language"--> step2
    targetCheck --"Same language"--> skipTranslation["Skip Translation"]
    step2 --> gptTranslate
    step3 --> voiceGeneration
    step4 --> captionsGen
    step4 --> final["Final Video with Translation"]
    step5 --> metadata["Translated Video with Metadata"]
    
    skipTranslation --> step3
```

Sources: [shortGPT/engine/content_translation_engine.py:23-131]()

### 3.1 Translation Process

The translation process follows these steps:

1. **Transcription**: Audio from the source content is transcribed using the Whisper model
2. **Language Detection and Translation**: The system detects the source language and translates the content to the target language
3. **Audio Generation**: Voice modules generate audio for the translated text
4. **Video Editing**: The original video is edited to include the translated audio
5. **Caption Generation (Optional)**: Captions in the target language can be added

Sources: [shortGPT/engine/content_translation_engine.py:42-130](), [shortGPT/audio/audio_utils.py:72-78]()

### 3.2 Special Language Handling

Some languages receive special handling in the system:

- **Arabic**: Captions for Arabic content use a special caption format (`ADD_CAPTION_LANDSCAPE_ARABIC` or equivalent)
- **Right-to-Left Languages**: Languages like Arabic and Hebrew that are written right-to-left have special handling for proper display

Sources: [shortGPT/engine/content_translation_engine.py:113-116]()

## 4. Technical Implementation

### 4.1 Language Enum Class

The `Language` enum in `languages.py` defines all supported languages as enum values:

```python
class Language(Enum):
    ENGLISH = "English"
    SPANISH = "Spanish"
    # ... 77 more languages
```

This provides a standardized way to refer to languages throughout the system.

Sources: [shortGPT/config/languages.py:4-79]()

### 4.2 Language Detection

Language detection is performed during transcription using the Whisper model:

```python
whispered = audioToText(video_audio, model_size='base')
# Check if source language is already the target language
if (ACRONYM_LANGUAGE_MAPPING.get(whispered['language']) == Language(self._db_target_language)):
    self._db_translated_timed_sentences = self._db_speech_blocks
    self._db_should_translate = False
```

This allows the system to identify the source language and decide whether translation is necessary.

Sources: [shortGPT/engine/content_translation_engine.py:46-50](), [shortGPT/audio/audio_utils.py:72-78]()

## 5. Limitations and Considerations

### 5.1 Character Limits

The translation engine checks the available character limit in the voice module before beginning translation:

```python
expected_chars = len("".join([text for _, text in self._db_speech_blocks]))
chars_remaining = self.voiceModule.get_remaining_characters()
if chars_remaining < expected_chars:
    raise Exception(
        f"Your VoiceModule's key doesn't have enough characters to totally translate this video | Remaining: {chars_remaining} | Number of characters to translate: {expected_chars}")
```

This prevents starting a translation that cannot be completed due to voice service limitations.

Sources: [shortGPT/engine/content_translation_engine.py:52-56]()

### 5.2 Quality Considerations

Translation quality may vary by language pair. The system relies on external translation services through the `translateContent` function. For languages with more limited resources or complex structures, translation quality may be reduced.

### 5.3 Voice Availability

While EdgeTTS supports all 79 languages with both male and female voices, ElevenLabs (which generally provides higher quality voices) only supports 8 languages. This creates a quality disparity between well-supported languages and others.

Sources: [shortGPT/config/languages.py:81-88](), [shortGPT/config/languages.py:169-246]()

## 6. Integration with Other Systems

Language support integrates with several other components in the ShortGPT system:

```mermaid
graph TD
    subgraph "Language Support Components"
        LanguageEnum["Language Enum"]
        LangMappings["Language Mappings"]
        VoiceMappings["Voice Name Mappings"]
    end
    
    subgraph "Content Engines"
        TransEngine["ContentTranslationEngine"]
        MultiLangEngine["MultiLanguageTranslationEngine"]
    end
    
    subgraph "Voice System"
        VoiceModule["VoiceModule Interface"]
        EdgeTTS["EdgeTTSVoiceModule"]
        ElevenLabs["ElevenLabsVoiceModule"]
    end
    
    subgraph "Editing System"
        EditingEngine["EditingEngine"]
        CaptionSystem["Caption Generation"]
    end
    
    LanguageEnum --> TransEngine
    LangMappings --> TransEngine
    TransEngine --> VoiceModule
    TransEngine --> EditingEngine
    VoiceMappings --> VoiceModule
    VoiceModule --> EdgeTTS
    VoiceModule --> ElevenLabs
    TransEngine --> CaptionSystem
    MultiLangEngine --> TransEngine
```

The language support system is central to ShortGPT's multilingual capabilities, enabling content translation, voice generation in different languages, and proper caption rendering.

Sources: [shortGPT/engine/content_translation_engine.py:23-131](), [shortGPT/config/languages.py:4-246]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [shortGPT/audio/README.md](shortGPT/audio/README.md)
- [shortGPT/gpt/README.md](shortGPT/gpt/README.md)
- [shortGPT/gpt/facts_gpt.py](shortGPT/gpt/facts_gpt.py)
- [shortGPT/gpt/gpt_chat_video.py](shortGPT/gpt/gpt_chat_video.py)
- [shortGPT/gpt/gpt_editing.py](shortGPT/gpt/gpt_editing.py)
- [shortGPT/gpt/gpt_translate.py](shortGPT/gpt/gpt_translate.py)
- [shortGPT/gpt/gpt_utils.py](shortGPT/gpt/gpt_utils.py)
- [shortGPT/gpt/gpt_voice.py](shortGPT/gpt/gpt_voice.py)
- [shortGPT/gpt/gpt_yt.py](shortGPT/gpt/gpt_yt.py)
- [shortGPT/gpt/reddit_gpt.py](shortGPT/gpt/reddit_gpt.py)
- [shortGPT/prompt_templates/yt_title_description.yaml](shortGPT/prompt_templates/yt_title_description.yaml)
- [shortGPT/tracking/README.md](shortGPT/tracking/README.md)

</details>



This document explains how ShortGPT integrates with Large Language Models (LLMs) to generate content for automated video creation. The LLM Integration system serves as the creative core of ShortGPT, enabling the generation of scripts, titles, descriptions, and other textual content needed throughout the content creation pipeline.

For information about specific content generation modules that use this integration, see [Content Generation Modules](#6.2).

## Core LLM Architecture

ShortGPT's LLM integration is designed to provide a unified interface for interacting with language models while supporting multiple providers.

```mermaid
graph TD
    subgraph "LLM Integration Architecture"
        ContentEngine["Content Engine"]
        SpecializedModule["Specialized LLM Module"]
        PromptTemplate["Prompt Template"]
        llm_completion["llm_completion function"]
        ApiKeyManager["ApiKeyManager"]
        LLMService["LLM API Service"]
    
        ContentEngine -->|"Requests content"| SpecializedModule
        SpecializedModule -->|"Loads template"| PromptTemplate
        SpecializedModule -->|"Calls with prompt"| llm_completion
        llm_completion -->|"Retrieves key"| ApiKeyManager
        ApiKeyManager -->|"Returns key"| llm_completion
        llm_completion -->|"Makes request"| LLMService
        LLMService -->|"Returns response"| llm_completion
        llm_completion -->|"Processed content"| SpecializedModule
        SpecializedModule -->|"Finished content"| ContentEngine
    end
```

Sources: [shortGPT/gpt/gpt_utils.py:72-119]()

### The `llm_completion` Function

The core of the LLM integration is the `llm_completion` function in `gpt_utils.py`. This function serves as the central interface for making requests to language models:

```mermaid
flowchart TD
    Start["llm_completion call"] --> CheckKeys["Check for API keys"]
    CheckKeys --> ModelSelect["Select model based on available keys"]
    ModelSelect --> PrepareMessage["Prepare message structure"]
    PrepareMessage --> AttemptCall["Attempt API call"]
    AttemptCall --> CheckError{"Error?"}
    CheckError -->|"Yes"| RetryCheck{"Max retries\nreached?"}
    RetryCheck -->|"No"| Wait["Wait and retry"]
    Wait --> AttemptCall
    RetryCheck -->|"Yes"| ThrowError["Throw exception"]
    CheckError -->|"No"| ProcessResponse["Process response"]
    ProcessResponse --> LogResponse["Log request and response"]
    LogResponse --> ReturnResult["Return result"]
```

Key features of the `llm_completion` function:

- **API Selection**: Automatically selects between OpenAI and Google Gemini models based on available API keys
- **Retry Logic**: Implements automatic retries for transient errors
- **Response Formatting**: Optionally removes newlines and formats the response
- **Response Logging**: Logs all requests and responses for debugging

Sources: [shortGPT/gpt/gpt_utils.py:72-119]()

### Model Selection Logic

ShortGPT can use either OpenAI or Google's Gemini models, with the following logic:

1. First, check for a Gemini API key and use it if available
2. If no Gemini key, check for an OpenAI key
3. If neither key is available, raise an exception

```python
openai_key = ApiKeyManager.get_api_key("OPENAI_API_KEY")
gemini_key = ApiKeyManager.get_api_key("GEMINI_API_KEY")
if gemini_key:
    client = OpenAI( 
        api_key=gemini_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    model = "gemini-2.0-flash-lite-preview-02-05"
elif openai_key:
    client = OpenAI(api_key=openai_key)
    model = "gpt-4o-mini"
else:
    raise Exception("No OpenAI or Gemini API Key found for LLM request")
```

Sources: [shortGPT/gpt/gpt_utils.py:73-85]()

## Prompt Template System

ShortGPT uses a YAML-based template system to manage prompts for different tasks. Templates are stored in the `prompt_templates` directory and loaded as needed.

```mermaid
graph LR
    subgraph "Prompt Template System"
        Module["LLM Module"] -->|"Loads template"| LoadFunc["load_local_yaml_prompt()"]
        LoadFunc -->|"Reads"| YAMLFile["YAML Template File"]
        YAMLFile -->|"Contains"| ChatPrompt["Chat Prompt"]
        YAMLFile -->|"Contains"| SystemPrompt["System Prompt"]
        LoadFunc -->|"Returns"| PromptPair["chat_prompt, system_prompt"]
        Module -->|"Substitutes variables"| FinalPrompt["Final Prompt"]
        FinalPrompt -->|"Sent to"| llm_completion["llm_completion()"]
    end
```

A typical prompt template follows this structure:

```yaml
system_prompt: >
  You are a youtube shorts title and description expert writer.
  The user will give you the transcript of a youtube short, and you will create a title, and a description...

chat_prompt: >
  <<CONTENT>>
```

The templates support variable substitution using placeholders like `<<CONTENT>>` which are replaced at runtime.

Sources: [shortGPT/gpt/gpt_utils.py:60-64](), [shortGPT/prompt_templates/yt_title_description.yaml:1-12]()

## Specialized LLM Modules

ShortGPT includes several specialized modules that use LLM capabilities for specific tasks in the content creation pipeline.

```mermaid
graph TD
    subgraph "LLM Integration"
        CoreFunc["llm_completion()"]
    end
    
    subgraph "Specialized LLM Modules"
        ScriptGen["Script Generation\ngpt_chat_video.py"]
        MetadataGen["Metadata Generation\ngpt_yt.py"]
        VisualPlanning["Visual Planning\ngpt_editing.py"]
        Translation["Translation\ngpt_translate.py"]
        RedditContent["Reddit Content\nreddit_gpt.py"]
        FactsContent["Facts Content\nfacts_gpt.py"]
        VoiceHelper["Voice Gender Detection\ngpt_voice.py"]
    end
    
    ScriptGen -->|"Uses"| CoreFunc
    MetadataGen -->|"Uses"| CoreFunc
    VisualPlanning -->|"Uses"| CoreFunc
    Translation -->|"Uses"| CoreFunc
    RedditContent -->|"Uses"| CoreFunc
    FactsContent -->|"Uses"| CoreFunc
    VoiceHelper -->|"Uses"| CoreFunc
    
    subgraph "Content Engines"
        VideoEngine["ContentVideoEngine"]
        ShortEngine["ContentShortEngine"]
        TranslationEngine["ContentTranslationEngine"]
        RedditEngine["RedditShortEngine"]
        FactsEngine["FactsShortEngine"]
    end
    
    VideoEngine -->|"Uses"| ScriptGen
    VideoEngine -->|"Uses"| MetadataGen
    VideoEngine -->|"Uses"| VisualPlanning
    ShortEngine -->|"Uses"| ScriptGen
    ShortEngine -->|"Uses"| MetadataGen
    ShortEngine -->|"Uses"| VisualPlanning
    TranslationEngine -->|"Uses"| Translation
    RedditEngine -->|"Uses"| RedditContent
    FactsEngine -->|"Uses"| FactsContent
```

Sources: [shortGPT/gpt/gpt_chat_video.py:3-26](), [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/gpt/gpt_editing.py:12-96](), [shortGPT/gpt/gpt_translate.py:3-10](), [shortGPT/gpt/reddit_gpt.py:4-54](), [shortGPT/gpt/facts_gpt.py:3-26](), [shortGPT/gpt/gpt_voice.py:3-9]()

### Script Generation

The `gpt_chat_video.py` module handles script generation and editing:

| Function | Purpose |
|----------|---------|
| `generateScript()` | Creates a new script based on a description and language |
| `correctScript()` | Edits an existing script based on correction instructions |

Example usage:
```python
script = generateScript("A video about the solar system", "English")
```

Sources: [shortGPT/gpt/gpt_chat_video.py:3-26]()

### YouTube Metadata Generation

The `gpt_yt.py` module generates titles and descriptions optimized for YouTube:

| Function | Purpose |
|----------|---------|
| `generate_title_description_dict()` | Creates an engaging title and description based on content |

The module ensures that YouTube metadata follows platform-specific best practices:
- Titles are limited to 80 characters
- Descriptions are limited to 240 characters
- Strategic use of emojis and hashtags

Sources: [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/prompt_templates/yt_title_description.yaml:1-12]()

### Visual Content Planning

The `gpt_editing.py` module handles planning for visual elements:

| Function | Purpose |
|----------|---------|
| `getImageQueryPairs()` | Generates image search queries with timing information |
| `getVideoSearchQueriesTimed()` | Generates video search queries with timing information |

These functions analyze captions and generate search queries for images and videos that match the content at specific timestamps, creating a synchronized visual experience.

Sources: [shortGPT/gpt/gpt_editing.py:12-96]()

### Translation

The `gpt_translate.py` module handles content translation:

| Function | Purpose |
|----------|---------|
| `translateContent()` | Translates content to the specified language |

This function supports the `ContentTranslationEngine` for creating multi-language videos.

Sources: [shortGPT/gpt/gpt_translate.py:3-10]()

### Other Specialized Modules

- **Reddit Content**: The `reddit_gpt.py` module generates Reddit-style content for shorts
- **Factual Content**: The `facts_gpt.py` module generates educational factual content
- **Voice Gender Detection**: The `gpt_voice.py` module analyzes text to determine appropriate voice gender

Sources: [shortGPT/gpt/reddit_gpt.py:4-54](), [shortGPT/gpt/facts_gpt.py:3-26](), [shortGPT/gpt/gpt_voice.py:3-9]()

## Utility Functions

The LLM integration includes several utility functions to support operations:

| Function | Purpose |
|----------|---------|
| `num_tokens_from_messages()` | Counts tokens in text for rate limiting |
| `extract_biggest_json()` | Extracts JSON from LLM responses |
| `load_yaml_file()` | Loads YAML files for prompt templates |
| `load_json_file()` | Loads JSON files |
| `load_local_yaml_prompt()` | Loads prompt templates from YAML files |

Sources: [shortGPT/gpt/gpt_utils.py:13-64]()

## Error Handling and Logging

The LLM integration implements robust error handling with:

1. **Retry Logic**: Attempts up to 5 retries for failed requests
2. **Request Logging**: All requests and responses are logged to `.logs/gpt_logs/`
3. **Response Validation**: Specialized modules validate responses before using them

```python
max_retry = 5
retry = 0
error = ""
for i in range(max_retry):
    try:
        # API call code
        return text
    except Exception as oops:
        retry += 1
        print('Error communicating with OpenAI:', oops)
        error = str(oops)
        sleep(1)
raise Exception(f"Error communicating with LLM Endpoint Completion errored more than error: {error}")
```

Sources: [shortGPT/gpt/gpt_utils.py:86-119]()

## Integration with Content Engines

The LLM integration is a core component of the content creation pipeline, providing the following functionalities to content engines:

1. **Script Generation**: Creating the verbal content for videos
2. **Metadata Creation**: Generating titles, descriptions, and tags
3. **Visual Planning**: Determining what images and videos to use and when
4. **Translation**: Converting content to other languages

For more information on how content engines use these LLM capabilities, see [Content Engine System](#2).

Sources: [shortGPT/gpt/gpt_utils.py:72-119](), [shortGPT/gpt/gpt_chat_video.py:3-26](), [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/gpt/gpt_editing.py:12-96](), [shortGPT/gpt/gpt_translate.py:3-10]()

---

# Page: GPT Utilities

# GPT Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [shortGPT/audio/README.md](shortGPT/audio/README.md)
- [shortGPT/gpt/README.md](shortGPT/gpt/README.md)
- [shortGPT/gpt/gpt_utils.py](shortGPT/gpt/gpt_utils.py)
- [shortGPT/tracking/README.md](shortGPT/tracking/README.md)

</details>



The GPT Utilities module provides essential functionality for interacting with Large Language Models (LLMs) within the ShortGPT framework. This module serves as the bridge between natural language input and automated content generation, handling API communications with models like OpenAI's GPT and Google's Gemini. For information about specialized content generation modules that build on these utilities, see [Content Generation Modules](#6.2).

## Overview

The GPT Utilities module contains functions for:
- Making LLM API requests with appropriate error handling and retries
- Managing token usage and text processing
- Handling structured data formats (JSON, YAML)
- Loading prompt templates and system instructions

These utilities form the foundation of ShortGPT's ability to generate scripts, captions, metadata, and other content through AI language models.

Sources: [shortGPT/gpt/gpt_utils.py:1-12]()

## Core LLM Integration

The centerpiece of GPT Utilities is the `llm_completion` function, which provides a unified interface for communicating with different LLM providers.

### The llm_completion Function

This function handles:
1. API key retrieval
2. Provider selection (OpenAI or Google Gemini)
3. Request formatting
4. Response parsing
5. Error handling with retries
6. Logging of requests and responses

```python
def llm_completion(chat_prompt="", system="", temp=0.7, max_tokens=2000, remove_nl=True, conversation=None):
    # Retrieves API keys and selects provider
    # Formats request and handles response
    # Provides error handling and logging
```

The function supports both simple prompts and multi-turn conversations, allowing for complex interactions with the language model.

Sources: [shortGPT/gpt/gpt_utils.py:72-119]()

### LLM Provider Flow

Below is a diagram showing how `llm_completion` interacts with different LLM providers:

```mermaid
flowchart TD
    subgraph "ShortGPT Application"
        ContentEngine["ContentEngine Classes"]
        llm_completion["llm_completion()"]
        APIKeyManager["ApiKeyManager.get_api_key()"]
    end
    
    subgraph "External LLM Services"
        OpenAI["OpenAI API\n(gpt-4o-mini)"]
        Gemini["Google Gemini API\n(gemini-2.0-flash-lite)"]
    end
    
    ContentEngine -->|"Calls with\nprompt + system"| llm_completion
    llm_completion -->|"Checks for\nAPI keys"| APIKeyManager
    
    llm_completion -->|"If Gemini key\navailable"| Gemini
    llm_completion -->|"If OpenAI key\navailable"| OpenAI
    
    Gemini -->|"JSON response"| llm_completion
    OpenAI -->|"JSON response"| llm_completion
    
    llm_completion -->|"Processed text"| ContentEngine
```

Sources: [shortGPT/gpt/gpt_utils.py:72-119](), [shortGPT/config/api_db.py:10]()

## Token Management

ShortGPT includes token counting functionality to estimate the size of text inputs for LLM requests.

### Token Counting

The `num_tokens_from_messages` function calculates the number of tokens in text inputs:

```python
def num_tokens_from_messages(texts, model="gpt-4o-mini"):
    # Determines appropriate tokenizer
    # Counts tokens based on model encoding
```

This helps prevent reaching token limits and manage API costs.

Sources: [shortGPT/gpt/gpt_utils.py:13-28]()

## Data Handling Utilities

Several utilities are provided for working with structured data:

| Function | Purpose |
|----------|---------|
| `extract_biggest_json` | Extracts the largest JSON object from a string |
| `load_yaml_file` | Loads and parses YAML files to dictionaries |
| `load_json_file` | Loads and parses JSON files to Python objects |
| `load_local_yaml_prompt` | Loads prompt templates from YAML files |
| `open_file` | Reads file contents into a string |

These functions facilitate working with prompt templates, configuration files, and structured outputs from language models.

Sources: [shortGPT/gpt/gpt_utils.py:31-69]()

## Integration Architecture

The following diagram illustrates how GPT Utilities integrate with the broader ShortGPT system:

```mermaid
graph TD
    subgraph "Content Creation Process"
        ContentEngines["AbstractContentEngine and\nSpecialized Engines"]
        RedditGPT["reddit_gpt.py"]
        FactsGPT["facts_gpt.py"]
        GPTTranslate["gpt_translate.py"]
        GPTVoice["gpt_voice.py"]
        GPTEditing["gpt_editing.py"]
    end
    
    subgraph "GPT Utilities"
        llm_completion["llm_completion()"]
        APITracking["APITracker\n(tracking module)"]
        TokenCounting["num_tokens_from_messages()"]
        DataHandlers["JSON/YAML Utilities"]
        LogFunctions["Logging Functions"]
    end
    
    ContentEngines -->|"Uses for script\ngeneration"| llm_completion
    RedditGPT -->|"Reddit content\ngeneration"| llm_completion
    FactsGPT -->|"Facts generation"| llm_completion
    GPTTranslate -->|"Translation\nrequests"| llm_completion
    GPTVoice -->|"Voice gender\ndetection"| llm_completion
    GPTEditing -->|"Caption-based\nqueries"| llm_completion
    
    APITracking -->|"Wraps to track\nusage and costs"| llm_completion
    llm_completion -->|"Estimates token\ncount"| TokenCounting
    llm_completion -->|"Uses for prompt\nloading"| DataHandlers
    llm_completion -->|"Records request\ndetails"| LogFunctions
    
    LLMProviders["External LLM APIs"]
    llm_completion -->|"Makes API\nrequests"| LLMProviders
```

Sources: [shortGPT/gpt/gpt_utils.py](), [shortGPT/tracking/README.md:1-54](), [shortGPT/gpt/README.md:1-127]()

## Implementation Details

### LLM Provider Selection Logic

The `llm_completion` function first checks for a Gemini API key, then falls back to an OpenAI key if needed:

```python
if gemini_key:
    client = OpenAI( 
        api_key=gemini_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    model="gemini-2.0-flash-lite-preview-02-05"
elif openai_key:
    client = OpenAI( api_key=openai_key)
    model="gpt-4o-mini"
else:
    raise Exception("No OpenAI or Gemini API Key found for LLM request")
```

This allows for flexibility in which language model provider is used.

Sources: [shortGPT/gpt/gpt_utils.py:73-85]()

### Error Handling and Retries

The function includes robust error handling with automatic retries:

```python
max_retry = 5
retry = 0
error = ""
for i in range(max_retry):
    try:
        # API request code
        return text
    except Exception as oops:
        retry += 1
        print('Error communicating with OpenAI:', oops)
        error = str(oops)
        sleep(1)
raise Exception(f"Error communicating with LLM Endpoint Completion errored more than error: {error}")
```

This ensures resilience against temporary API failures or network issues.

Sources: [shortGPT/gpt/gpt_utils.py:86-119]()

### Logging System

The `llm_completion` function automatically logs all requests and responses to files in the `.logs/gpt_logs` directory:

```python
filename = '%s_llm_completion.txt' % time()
if not os.path.exists('.logs/gpt_logs'):
    os.makedirs('.logs/gpt_logs')
with open('.logs/gpt_logs/%s' % filename, 'w', encoding='utf-8') as outfile:
    outfile.write(f"System prompt: ===\n{system}\n===\n"+f"Chat prompt: ===\n{chat_prompt}\n===\n" + f'RESPONSE:\n====\n{text}\n===\n')
```

This logging enables debugging, audit trails, and potentially future improvements through prompt engineering analysis.

Sources: [shortGPT/gpt/gpt_utils.py:108-112]()

## API Tracking and Cost Analytics

The GPT Utilities are integrated with ShortGPT's tracking system to monitor API usage and costs:

1. The `APITracker` class in the tracking module wraps `llm_completion` to collect usage data
2. This data is used by the `calculateCostAnalytics` function to estimate API costs

This integration helps users monitor their spending on external API services.

Sources: [shortGPT/tracking/README.md:9-41]()

## Dependencies

The GPT Utilities module has the following key dependencies:

| Dependency | Purpose |
|------------|---------|
| `openai` | Client library for OpenAI API |
| `tiktoken` | Token counting for OpenAI models |
| `yaml` | YAML file parsing |
| `json` | JSON handling |
| `python-dotenv` | Environment variable loading |

Sources: [requirements.txt:1-21]()

---

# Page: Content Generation Modules

# Content Generation Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shortGPT/audio/README.md](shortGPT/audio/README.md)
- [shortGPT/gpt/README.md](shortGPT/gpt/README.md)
- [shortGPT/gpt/facts_gpt.py](shortGPT/gpt/facts_gpt.py)
- [shortGPT/gpt/gpt_chat_video.py](shortGPT/gpt/gpt_chat_video.py)
- [shortGPT/gpt/gpt_editing.py](shortGPT/gpt/gpt_editing.py)
- [shortGPT/gpt/gpt_translate.py](shortGPT/gpt/gpt_translate.py)
- [shortGPT/gpt/gpt_voice.py](shortGPT/gpt/gpt_voice.py)
- [shortGPT/gpt/gpt_yt.py](shortGPT/gpt/gpt_yt.py)
- [shortGPT/gpt/reddit_gpt.py](shortGPT/gpt/reddit_gpt.py)
- [shortGPT/prompt_templates/yt_title_description.yaml](shortGPT/prompt_templates/yt_title_description.yaml)
- [shortGPT/tracking/README.md](shortGPT/tracking/README.md)

</details>



## Purpose and Scope

This document details the specialized GPT modules used for different content generation tasks within ShortGPT. These modules serve as the bridge between high-level content engines (described in [Content Engine System](#2)) and the underlying LLM integration infrastructure (covered in [GPT Utilities](#6.1)), providing task-specific prompt engineering and response handling for creating various content types.

## Architecture Overview

The Content Generation Modules in ShortGPT follow a consistent design pattern that enables modular, specialized content generation:

```mermaid
graph TD
    subgraph "Content Engines"
        ShortEngine["ContentShortEngine"]
        VideoEngine["ContentVideoEngine"]
        TranslationEngine["ContentTranslationEngine"]
    end
    
    subgraph "Content Generation Modules"
        YTModule["YouTube Title/Description\ngpt_yt.py"]
        ScriptModule["Script Generation\ngpt_chat_video.py"]
        RedditModule["Reddit Content\nreddit_gpt.py"]
        FactsModule["Facts Generation\nfacts_gpt.py"]
        EditingModule["Visual Content\ngpt_editing.py"]
        TranslateModule["Translation\ngpt_translate.py"]
        VoiceModule["Voice Selection\ngpt_voice.py"]
    end
    
    ShortEngine --> RedditModule
    ShortEngine --> FactsModule
    ShortEngine --> EditingModule
    VideoEngine --> ScriptModule
    VideoEngine --> YTModule
    VideoEngine --> EditingModule
    TranslationEngine --> TranslateModule
    
    subgraph "GPT Integration"
        GPTUtils["gpt_utils.py"]
        PromptTemplates["YAML Prompt Templates"]
    end
    
    YTModule --> GPTUtils
    ScriptModule --> GPTUtils
    RedditModule --> GPTUtils
    FactsModule --> GPTUtils
    EditingModule --> GPTUtils
    TranslateModule --> GPTUtils
    VoiceModule --> GPTUtils
    
    GPTUtils --> PromptTemplates
```

Sources: [shortGPT/gpt/README.md]()

## Common Implementation Pattern

All content generation modules in ShortGPT share a common workflow pattern:

```mermaid
sequenceDiagram
    participant ContentEngine as "Content Engine"
    participant GenModule as "Content Generation Module"
    participant GPTUtils as "gpt_utils"
    participant YAML as "YAML Template"
    participant LLM as "LLM API"
    
    ContentEngine->>GenModule: Call function with data
    GenModule->>GPTUtils: load_local_yaml_prompt()
    GPTUtils->>YAML: Load template file
    YAML-->>GPTUtils: Return template
    GPTUtils-->>GenModule: Return chat & system prompts
    GenModule->>GenModule: Format prompt with input data
    GenModule->>GPTUtils: llm_completion()
    GPTUtils->>LLM: API call with formatted prompt
    LLM-->>GPTUtils: Raw LLM response
    GPTUtils-->>GenModule: Return text response
    GenModule->>GenModule: Parse response (often JSON)
    GenModule-->>ContentEngine: Return structured data
```

Sources: [shortGPT/gpt/gpt_utils.py](), [shortGPT/gpt/README.md:37-39]()

## Module: YouTube Content Generation (gpt_yt.py)

The YouTube Content Generation module specializes in creating optimized titles and descriptions for YouTube videos.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `generate_title_description_dict(content)` | Generates a title and description for a YouTube video | Tuple: `(title, description)` |

### Implementation Details

This module uses a specialized prompt template to instruct the LLM to generate titles (max 80 characters, limited emojis) and descriptions (max 240 characters, with hashtags) in JSON format.

```python
# Example flow:
content = "This video explains how AI can automate content creation..."
title, description = generate_title_description_dict(content)
# Returns: ("🚀 AI Content Creation Secrets Revealed", "Learn how AI is revolutionizing content creation for creators. Save hours with automation. #AIContent #ContentCreation #Automation")
```

Sources: [shortGPT/gpt/gpt_yt.py:4-20](), [shortGPT/prompt_templates/yt_title_description.yaml:1-12]()

## Module: Script Generation (gpt_chat_video.py)

This module handles the creation and modification of video scripts.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `generateScript(script_description, language)` | Creates a new script | String (script text) |
| `correctScript(script, correction)` | Modifies an existing script based on feedback | String (updated script) |

### Implementation Details

The module uses JSON parsing to handle script generation, with error handling to ensure valid scripts are returned. The language parameter allows for multilingual script creation.

Sources: [shortGPT/gpt/gpt_chat_video.py:3-26]()

## Module: Reddit Content Generation (reddit_gpt.py)

Specializes in creating Reddit-style content including posts, questions, and usernames.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `getInterestingRedditQuestion()` | Generates a Reddit question | String (question text) |
| `createRedditScript(question)` | Creates a script based on a question | String (script text) |
| `generateUsername()` | Creates a Reddit-style username | String (username) |
| `generateRedditPostMetadata(title)` | Generates post metadata | Tuple: `(title, header, comments, upvotes)` |
| `getRealisticness(text)` | Rates how realistic content is | Integer (score) |
| `getQuestionFromThread(text)` | Extracts a question from a thread | String (question) |

### Implementation Details

This module includes randomization elements (for usernames, timestamps, upvotes) to make the content feel authentic. It uses specialized prompts for each content type to ensure they match Reddit's style and format.

Sources: [shortGPT/gpt/reddit_gpt.py:4-52]()

## Module: Facts Generation (facts_gpt.py)

Creates educational fact-based content for informational videos.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `generateFacts(facts_type)` | Generates facts about a specific topic | String (facts text) |
| `generateFactSubjects(n)` | Generates n potential fact topics | List of strings (subjects) |

### Implementation Details

The module includes retry logic for `generateFactSubjects()` to ensure it returns exactly the requested number of subjects. It uses specialized prompts with higher temperature settings (1.3-1.69) to encourage creative and diverse outputs.

Sources: [shortGPT/gpt/facts_gpt.py:3-26]()

## Module: Visual Content Generation (gpt_editing.py)

Generates search queries for images and videos that pair with specific parts of a script.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `getImageQueryPairs(captions, n=15, maxTime=2)` | Generates time-coordinated image search queries | List of `((start_time, end_time), query)` pairs |
| `getVideoSearchQueriesTimed(captions_timed)` | Generates timed video search queries | List of `[time_range, [queries]]` |

### Implementation Details

This module processes caption timing data to generate search queries that align visually with the spoken content. Both functions have robust error handling and validation logic to ensure the returned queries cover the full duration of the content.

```python
# Example output format for getVideoSearchQueriesTimed:
[
    [[0, 15], ["nature landscape", "mountain vista", "serene forest"]],
    [[15, 30], ["urban cityscape", "busy street", "modern architecture"]]
]
```

Sources: [shortGPT/gpt/gpt_editing.py:12-51](), [shortGPT/gpt/gpt_editing.py:53-98]()

## Module: Translation (gpt_translate.py)

Handles content translation to different languages.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `translateContent(content, language)` | Translates content to the specified language | String (translated text) |

### Implementation Details

This module includes special handling for Arabic language translation, which is configured to produce more concise output (two-thirds of the original length). It uses templated prompts that get customized with the target language.

Sources: [shortGPT/gpt/gpt_translate.py:3-10]()

## Module: Voice Selection (gpt_voice.py)

Assists with voice selection by identifying the gender context from text.

### Key Functions

| Function | Purpose | Return Format |
|----------|---------|---------------|
| `getGenderFromText(text)` | Identifies if text should be read by a male or female voice | String ("male" or "female") |

### Implementation Details

This module uses a targeted prompt to analyze text content and determine whether a male or female voice would be more appropriate, which helps with automatic voice assignment during content generation.

Sources: [shortGPT/gpt/gpt_voice.py:3-9]()

## Integration with Content Engines

```mermaid
flowchart TD
    subgraph "Content Generation Pipeline"
        direction LR
        Input["User Input\n(topic, style)"]
        Script["Script Generation\ngpt_chat_video.py"]
        YTMeta["YouTube Metadata\ngpt_yt.py"]
        VisualQueries["Visual Search Queries\ngpt_editing.py"]
        VoiceGender["Voice Gender Selection\ngpt_voice.py"]
        
        Input --> Script
        Script --> YTMeta
        Script --> VisualQueries
        Script --> VoiceGender
    end
    
    subgraph "Content Engines"
        VideoEngine["ContentVideoEngine"]
        ShortEngine["ContentShortEngine"]
        RedditEngine["RedditShortEngine"]
        FactsEngine["FactsShortEngine"]
    end
    
    VideoEngine --> Script
    VideoEngine --> YTMeta
    VideoEngine --> VisualQueries
    VideoEngine --> VoiceGender
    
    subgraph "Specialized Content"
        RedditContent["Reddit Content\nreddit_gpt.py"]
        FactsContent["Facts Content\nfacts_gpt.py"]
    end
    
    RedditEngine --> RedditContent
    FactsEngine --> FactsContent
    
    ShortEngine --> VisualQueries
```

Sources: [shortGPT/gpt/README.md]()

## API Usage Tracking

The content generation modules' API calls are tracked by the `APITracker` class to monitor usage and costs. This tracking wraps the `llm_completion` function to capture metrics on API calls made by these modules.

Sources: [shortGPT/tracking/README.md:19-22]()

## Summary

The Content Generation Modules provide a modular, extensible framework for specialized content creation within ShortGPT. Each module follows a consistent pattern while providing task-specific logic tailored to different content types. This separation of concerns allows the higher-level Content Engines to focus on orchestration while delegating specific content generation tasks to these specialized modules.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [gui/content_automation_ui.py](gui/content_automation_ui.py)
- [gui/gui_gradio.py](gui/gui_gradio.py)
- [runShortGPT.py](runShortGPT.py)
- [shortGPT/database/content_database.py](shortGPT/database/content_database.py)

</details>



This document provides a technical overview of the ShortGPT user interface system, which serves as the primary interface for users to interact with the ShortGPT content generation framework. The UI allows users to create automated short-form videos, longer-form videos, and translate videos into multiple languages through a web-based interface built with Gradio.

For information about specific Content Engines that power the functionality behind the UI, see [Content Engine System](#2). For details on Asset Management that supports the UI, see [Asset Management](#4).

## UI Architecture Overview

ShortGPT implements a web-based user interface using the Gradio framework. The UI is organized into a tab-based structure with primary tabs for Content Automation, Asset Library, and Configuration.

```mermaid
graph TD
    ShortGptUI["ShortGptUI (Main Interface)"] --> ContentTab["Content Automation Tab"]
    ShortGptUI --> AssetTab["Asset Library Tab"]
    ShortGptUI --> ConfigTab["Configuration Tab"]
    
    ContentTab --> ShortUI["Short Automation UI"]
    ContentTab --> VideoUI["Video Automation UI"]
    ContentTab --> TranslationUI["Video Translation UI"]
    
    ShortUI --> RedditShort["Reddit Short Automation"]
    ShortUI --> FactsShort["Facts Short Automation"]
    
    AssetTab --> AssetUpload["Asset Upload"]
    AssetTab --> AssetBrowser["Asset Browser"]
    
    ConfigTab --> APIKeys["API Key Configuration"]
```

Sources: [gui/gui_gradio.py:19-28](), [gui/content_automation_ui.py:14-29]()

## Main UI Components

### ShortGptUI Class

The `ShortGptUI` class is the central component that initializes and manages the entire user interface. It inherits from `AbstractBaseUI` and is responsible for:

1. Creating the Gradio interface with all tabs
2. Launching the web server
3. Handling server configuration (local vs. Colab)

The interface is served on port 31415 by default and can be configured to run locally or be shared via Colab.

```mermaid
classDiagram
    class AbstractBaseUI {
        +ui_name: string
    }
    
    class ShortGptUI {
        -colab: boolean
        +create_interface()
        +launch()
    }
    
    AbstractBaseUI <|-- ShortGptUI
```

Sources: [gui/gui_gradio.py:11-37](), [runShortGPT.py:1-4]()

### Content Automation UI

The Content Automation tab provides access to three main automation options:

1. **Short Automation**: Create short-form videos (like TikTok, Instagram Reels, YouTube Shorts)
2. **Video Automation**: Create longer-form videos with stock assets
3. **Video Translation**: Translate and dub existing videos into multiple languages

The `GradioContentAutomationUI` class manages this tab and dynamically shows/hides the appropriate UI based on user selection.

Sources: [gui/content_automation_ui.py:9-29]()

## UI-to-Engine Interaction

The user interface communicates with the underlying Content Engines to execute automation tasks. Each specialized UI component connects to its corresponding Content Engine.

```mermaid
graph TD
    ShortUI["Short Automation UI"] --> ShortEngine["ContentShortEngine"]
    ShortUI --> RedditEngine["RedditShortEngine"]
    ShortUI --> FactsEngine["FactsShortEngine"]
    
    VideoUI["Video Automation UI"] --> VideoEngine["ContentVideoEngine"]
    
    TranslationUI["Video Translation UI"] --> TranslationEngine["ContentTranslationEngine"]
    TranslationUI --> MultiLanguageEngine["MultiLanguageTranslationEngine"]
    
    subgraph "UI Layer"
        ShortUI
        VideoUI
        TranslationUI
    end
    
    subgraph "Engine Layer"
        ShortEngine
        RedditEngine
        FactsEngine
        VideoEngine
        TranslationEngine
        MultiLanguageEngine
    end
```

Sources: [gui/content_automation_ui.py:14-29]()

## UI Launch and Initialization Process

When ShortGPT starts, the following sequence occurs to initialize and launch the UI:

1. The `runShortGPT.py` script creates an instance of `ShortGptUI`
2. The `launch()` method creates the interface and starts the server
3. The server begins listening on port 31415
4. Signal handlers are set up to handle graceful shutdown

```mermaid
sequenceDiagram
    participant runShortGPT
    participant ShortGptUI
    participant Gradio
    
    runShortGPT->>ShortGptUI: ShortGptUI(colab=False)
    runShortGPT->>ShortGptUI: launch()
    ShortGptUI->>ShortGptUI: create_interface()
    ShortGptUI->>+Gradio: queue().launch(port=31415)
    Gradio-->>-ShortGptUI: server running
```

Sources: [runShortGPT.py:1-4](), [gui/gui_gradio.py:30-37]()

## Detailed Tab Structure

### Content Automation Tab

The Content Automation tab is the primary interface for creating content. It provides three main options that users can select via radio buttons:

- **Short Automation**: For creating viral-style short-form videos
- **Video Automation**: For creating longer educational or informational videos
- **Video Translation**: For translating existing videos to other languages

Each option displays a different UI when selected, using Gradio's dynamic visibility features.

Sources: [gui/content_automation_ui.py:14-29]()

### Asset Library Tab

The Asset Library tab allows users to:

1. Upload custom assets (images, videos, audio)
2. Browse existing assets in the database
3. Preview assets before using them in content

The Asset Library UI is created by the `AssetLibrary` class and connects to the `AssetDatabase` backend for persistence.

Sources: [gui/gui_gradio.py:26](), [shortGPT/database/content_database.py:5-27]()

### Configuration Tab

The Configuration tab provides interfaces for:

1. Setting up API keys for various services (OpenAI, ElevenLabs, etc.)
2. Configuring global settings
3. Managing voice and language preferences

The Configuration UI is created by the `ConfigUI` class.

Sources: [gui/gui_gradio.py:27]()

## Docker Deployment

ShortGPT's UI can be deployed using Docker, which encapsulates the application and its dependencies. The Dockerfile:

1. Uses Python 3.10 as the base image
2. Installs FFmpeg for video processing
3. Installs Python dependencies
4. Exposes port 31415 for web access
5. Runs `runShortGPT.py` to start the UI

```mermaid
graph TD
    DockerBuild["Docker Build"] --> DockerImage["ShortGPT Docker Image"]
    DockerImage --> DockerRun["Docker Run Container"]
    DockerRun --> UIAccess["Access UI at http://localhost:31415"]
```

Sources: [Dockerfile:1-27]()

## User Interaction Flow

The typical user flow through the ShortGPT UI follows this pattern:

```mermaid
graph TD
    Start["Start ShortGPT"] --> ConfigSetup["Configure API Keys"]
    ConfigSetup --> SelectTask["Select Content Task"]
    SelectTask --> InputPrompt["Input Content Prompt/Description"]
    InputPrompt --> ConfigOptions["Configure Options"]
    ConfigOptions --> GenerateContent["Generate Content"]
    GenerateContent --> ReviewOutput["Review Output"]
    ReviewOutput --> Download["Download Content"]
    
    SelectTask --> UploadAssets["Upload Custom Assets (Optional)"]
    UploadAssets --> InputPrompt
```

Sources: [gui/content_automation_ui.py:14-29](), [gui/gui_gradio.py:19-28]()

## Technical Implementation

ShortGPT's UI is built using Gradio 3.x, which provides a Python-based framework for creating web interfaces. The main technical aspects include:

1. **Component Organization**: UI components are organized into classes that represent tabs and sections
2. **Event Handling**: Gradio's event system is used to handle user interactions
3. **Dynamic Visibility**: Components are shown/hidden based on user selections
4. **Server Configuration**: The Gradio server is configured for various deployment scenarios

The UI runs as a web server that can be accessed via a browser, making it compatible with both local development and cloud environments like Google Colab.

Sources: [gui/gui_gradio.py:11-37](), [gui/content_automation_ui.py:9-29]()

---

# Page: Content Automation UI

# Content Automation UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/content_automation_ui.py](gui/content_automation_ui.py)
- [gui/ui_tab_config.py](gui/ui_tab_config.py)
- [gui/ui_tab_short_automation.py](gui/ui_tab_short_automation.py)
- [gui/ui_tab_video_automation.py](gui/ui_tab_video_automation.py)

</details>



The Content Automation UI is ShortGPT's primary user interface component for automating the creation of various video content types. It provides a unified Gradio-based interface that allows users to create short-form videos, longer-form content, and perform video translations.

This document focuses on the architecture and functionality of the Content Automation UI system. For information about video translation specifically, see [Video Translation UI](#7.2). For asset management interfaces, see [Asset Library UI](#7.3).

## 1. Architecture Overview

The Content Automation UI consists of a main selection interface with three specialized UI components for different automation tasks.

```mermaid
graph TD
    CAU["GradioContentAutomationUI"] --> SAU["ShortAutomationUI"]
    CAU --> VAU["VideoAutomationUI"]
    CAU --> VTU["VideoTranslationUI"]
    
    SAU --> RSE["Reddit Story Shorts"]
    SAU --> HSFS["Historical Facts Shorts"]
    SAU --> SCFS["Scientific Facts Shorts"]
    SAU --> CFS["Custom Facts Shorts"]
    
    VAU --> CONV["Conversational Interface"]
    CONV --> SM["State Machine\n(Chatstate Enum)"]
```

**Content Automation UI Component Structure**

Sources:
- [gui/content_automation_ui.py:9-29]()
- [gui/ui_tab_short_automation.py:19-21]()
- [gui/ui_tab_video_automation.py:32-35]()

## 2. Main Interface

The `GradioContentAutomationUI` class implements the main interface tab that serves as an entry point for users. It creates a radio button group with three options:

1. 🎬 Automate the creation of shorts
2. 🎞️ Automate a video with stock assets
3. 🌐 Automate multilingual video dubbing

When a user selects an option, the corresponding UI component is displayed while the others are hidden.

```python
def onChange(x):
    showShorts = x == choice.choices[0][0]
    showVideo = x == choice.choices[1][0]
    showTranslation = x == choice.choices[2][0]
    return gr.update(visible=showShorts), gr.update(visible=showVideo), gr.update(visible=showTranslation)
```

Sources:
- [gui/content_automation_ui.py:14-29]()

## 3. Short Automation UI

The `ShortAutomationUI` component enables users to create short-form videos with various configuration options.

### 3.1. Configuration Options

| Parameter | Description | Default | Source Line |
|-----------|-------------|---------|------------|
| Number of shorts | Quantity to generate | 1 | [29] |
| Type of shorts | Content category | Reddit Story shorts | [30] |
| TTS engine | Text-to-speech provider | EdgeTTS | [33-34] |
| Language | Content language | Based on TTS selected | [36-39] |
| Use images | Whether to include images | True | [45] |
| Number of images | Images per short | 10 | [46] |
| Watermark | Channel branding | Optional | [49-51] |
| Background video | Video backdrop | Selection required | [53] |
| Background music | Audio backdrop | Selection required | [54] |

Sources:
- [gui/ui_tab_short_automation.py:27-56]()

### 3.2. Workflow Process

```mermaid
flowchart TD
    Config["User Configuration Input"] --> Validate["inspect_create_inputs()"]
    Validate --> CreateEngine["create_short_engine()"]
    CreateEngine --> Generate["makeContent() Process"]
    Generate --> Display["Display Video Results"]
    
    subgraph "Engine Selection"
        CreateEngine --> RSE["RedditShortEngine"]
        CreateEngine --> FSE["FactsShortEngine"]
    end
    
    subgraph "Progress Tracking"
        Generate --> Steps["get_total_steps()"]
        Generate --> Logger["set_logger()"]
        Generate --> Progress["Progress Updates"]
    end
```

**Short Automation Workflow**

Sources:
- [gui/ui_tab_short_automation.py:79-127]()

### 3.3. Engine Creation

The `create_short_engine` method instantiates the appropriate engine based on the short type:

```python
def create_short_engine(self, short_type, voice_module, language, numImages, watermark, background_video, background_music, facts_subject):
    if short_type == "Reddit Story shorts":
        return RedditShortEngine(voice_module, background_video_name=background_video, 
                                 background_music_name=background_music, num_images=numImages, 
                                 watermark=watermark, language=language)
    if "fact" in short_type.lower():
        if "custom" in short_type.lower():
            facts_subject = facts_subject
        else:
            facts_subject = short_type
        return FactsShortEngine(voice_module, facts_type=facts_subject, background_video_name=background_video, 
                                background_music_name=background_music, num_images=numImages, 
                                watermark=watermark, language=language)
```

Sources:
- [gui/ui_tab_short_automation.py:155-164]()

## 4. Video Automation UI

The `VideoAutomationUI` component implements a conversational interface for generating longer-form videos.

### 4.1. State Machine Design

The conversational interface is driven by a state machine implemented as the `Chatstate` enum:

```mermaid
stateDiagram-v2
    [*] --> ASK_ORIENTATION
    ASK_ORIENTATION --> ASK_VOICE_MODULE: User selects orientation
    ASK_VOICE_MODULE --> ASK_LANGUAGE: User selects voice module
    ASK_LANGUAGE --> ASK_DESCRIPTION: User selects language
    ASK_DESCRIPTION --> GENERATE_SCRIPT: User provides description
    GENERATE_SCRIPT --> ASK_SATISFACTION: Script generated
    ASK_SATISFACTION --> MAKE_VIDEO: User satisfied (YES)
    ASK_SATISFACTION --> ASK_CORRECTION: User wants changes (NO)
    ASK_CORRECTION --> ASK_SATISFACTION: Script corrected
    MAKE_VIDEO --> [*]: Video created
```

**Video Automation State Machine**

Sources:
- [gui/ui_tab_video_automation.py:21-29]()
- [gui/ui_tab_video_automation.py:91-167]()

### 4.2. State-Specific Actions

Each state in the `Chatstate` enum triggers specific actions in the `respond` method:

| State | Action | Transition Condition |
|-------|--------|----------------------|
| ASK_ORIENTATION | Ask user for vertical/landscape format | User provides selection |
| ASK_VOICE_MODULE | Ask user to choose TTS provider | User selects voice module |
| ASK_LANGUAGE | Ask user to select language | User selects language |
| ASK_DESCRIPTION | Ask for detailed video description | User provides description |
| GENERATE_SCRIPT | Generate script using GPT | Script generation completion |
| ASK_SATISFACTION | Present script for approval | User answers YES/NO |
| ASK_CORRECTION | Request correction details | User provides feedback |
| MAKE_VIDEO | Create video using ContentVideoEngine | Video creation completion |

Sources:
- [gui/ui_tab_video_automation.py:84-167]()

### 4.3. Video Creation Process

The `make_video` method creates videos by:

1. Instantiating a `ContentVideoEngine` with the appropriate parameters
2. Setting up progress tracking
3. Iterating through the video creation steps
4. Returning the video output path for display

```python
def make_video(self, script, voice_module, isVertical, progress):
    videoEngine = ContentVideoEngine(voiceModule=voice_module, script=script, isVerticalFormat=isVertical)
    num_steps = videoEngine.get_total_steps()
    progress_counter = 0

    def logger(prog_str):
        progress(progress_counter / (num_steps), f"Creating video - {progress_counter} - {prog_str}")
    videoEngine.set_logger(logger)
    for step_num, step_info in videoEngine.makeContent():
        progress(progress_counter / (num_steps), f"Creating video - {step_info}")
        progress_counter += 1

    video_path = videoEngine.get_video_output_path()
    return video_path
```

Sources:
- [gui/ui_tab_video_automation.py:66-79]()

## 5. Integration with Content Engines

The Content Automation UI integrates with ShortGPT's content engine system to perform the actual content generation:

```mermaid
graph TD
    UI["Content Automation UI"] --> SAU["ShortAutomationUI"]
    UI --> VAU["VideoAutomationUI"]
    
    SAU --> CSCE["create_short_engine()"]
    VAU --> MV["make_video()"]
    
    CSCE --> RSE["RedditShortEngine"]
    CSCE --> FSE["FactsShortEngine"]
    MV --> CVE["ContentVideoEngine"]
    
    RSE --> ACE["AbstractContentEngine"]
    FSE --> ACE
    CVE --> ACE
    
    ACE --> GTS["get_total_steps()"]
    ACE --> SL["set_logger()"]
    ACE --> MC["makeContent()"]
    ACE --> GVOP["get_video_output_path()"]
```

**Integration with Content Engine System**

Sources:
- [gui/ui_tab_short_automation.py:92-107]()
- [gui/ui_tab_video_automation.py:66-78]()

## 6. Error Handling and Validation

Both UI components implement comprehensive error handling:

### 6.1. Input Validation

The `ShortAutomationUI` validates inputs before processing:

- Facts subject validation for custom facts
- Background video and music presence check
- Watermark format validation (alphanumeric, length limits)
- API key availability verification

```python
def inspect_create_inputs(self, background_video_list, background_music_list, watermark, short_type, facts_subject, progress=gr.Progress()):
    if short_type == "Custom Facts shorts":
        if not facts_subject:
            raise gr.Error("Please write down your facts short's subject")
    if not background_video_list:
        raise gr.Error("Please select at least one background video.")
    # Additional validation...
```

Sources:
- [gui/ui_tab_short_automation.py:128-153]()

### 6.2. Exception Handling

Both components catch and display exceptions with detailed error information:

```python
try:
    # Processing code...
except Exception as e:
    traceback_str = ''.join(traceback.format_tb(e.__traceback__))
    error_name = type(e).__name__.capitalize() + " : " + f"{e.args[0]}"
    error_html = GradioComponentsHTML.get_html_error_template().format(error_message=error_name, stack_trace=traceback_str)
    # Display error to user...
```

Sources:
- [gui/ui_tab_short_automation.py:122-127]()
- [gui/ui_tab_video_automation.py:151-158]()

## 7. Video Result Display

Both UI components render completed videos directly in the interface:

### 7.1. HTML Video Embedding

Videos are displayed using HTML with download options:

```python
video_html = f'''
    <div style="display: flex; flex-direction: column; align-items: center;">
        <video width="{width}" height="{height}" style="max-height: 100%;" controls>
            <source src="{file_url_path}" type="video/mp4">
            Your browser does not support the video tag.
        </video>
        <a href="{file_url_path}" download="{file_name}" style="margin-top: 10px;">
            <button style="font-size: 1em; padding: 10px; border: none; cursor: pointer; color: white; background: #007bff;">Download Video</button>
        </a>
    </div>'''
```

Sources:
- [gui/ui_tab_short_automation.py:111-121]()
- [gui/ui_tab_video_automation.py:138-147]()

### 7.2. File System Access

A folder button allows users to open the video directory directly:

```python
video_folder = gr.Button("📁", visible=False)
video_folder.click(lambda _: AssetComponentsUtils.start_file(os.path.abspath("videos/")))
```

Sources:
- [gui/ui_tab_short_automation.py:58-61]()
- [gui/ui_tab_video_automation.py:196-197]()

## 8. Component Hierarchy and Class Structure

The Content Automation UI components follow an object-oriented design pattern:

```mermaid
classDiagram
    class AbstractComponentUI {
        +create_ui()
    }
    
    class GradioContentAutomationUI {
        -shortGPTUI
        -content_automation_ui
        +create_ui()
    }
    
    class ShortAutomationUI {
        -shortGptUI
        -embedHTML
        -progress_counter
        -short_automation
        +create_ui()
        +create_short()
        +inspect_create_inputs()
        +create_short_engine()
    }
    
    class VideoAutomationUI {
        -shortGptUI
        -state: Chatstate
        -isVertical
        -voice_module
        -language
        -script
        -video_html
        -videoVisible
        +create_ui()
        +is_key_missing()
        +generate_script()
        +correct_script()
        +make_video()
        +chatbot_conversation()
    }
    
    AbstractComponentUI <|-- ShortAutomationUI
    AbstractComponentUI <|-- VideoAutomationUI
    
    GradioContentAutomationUI o-- ShortAutomationUI
    GradioContentAutomationUI o-- VideoAutomationUI
```

**UI Component Class Hierarchy**

Sources:
- [gui/ui_abstract_component.py]() (inferred)
- [gui/content_automation_ui.py:9-29]()
- [gui/ui_tab_short_automation.py:19-164]()
- [gui/ui_tab_video_automation.py:32-205]()

## 9. Voice Module Selection and Configuration

Both UI components allow users to choose between different text-to-speech providers:

### 9.1. Voice Module Implementation

Depending on the selected TTS engine, the UI instantiates the appropriate voice module:

```python
if tts_engine == AssetComponentsUtils.ELEVEN_TTS:
    language = Language(language_eleven.lower().capitalize())
    voice_module = ElevenLabsVoiceModule(ApiKeyManager.get_api_key('ELEVENLABS_API_KEY'), 
                                         voice_eleven, checkElevenCredits=True)
elif tts_engine == AssetComponentsUtils.EDGE_TTS:
    language = Language(language_edge.lower().capitalize())
    voice_module = EdgeTTSVoiceModule(EDGE_TTS_VOICENAME_MAPPING[language]['male'])
```

Sources:
- [gui/ui_tab_short_automation.py:87-92]()
- [gui/ui_tab_video_automation.py:118-121]()

## 10. Conclusion

The Content Automation UI provides a flexible and intuitive interface for ShortGPT's content generation capabilities. Through its three main components (Short Automation, Video Automation, and Video Translation), it allows users to configure and initiate various content generation workflows without needing to understand the underlying implementation details.

The UI follows a component-based architecture with clear separation of concerns between the interface components and the content generation engines. It handles user input validation, progress tracking, error management, and result presentation in a unified and consistent manner.

Sources:
- [gui/content_automation_ui.py:9-29]()
- [gui/ui_tab_short_automation.py:19-164]()
- [gui/ui_tab_video_automation.py:32-205]()

---

# Page: Video Translation UI

# Video Translation UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/ui_abstract_base.py](gui/ui_abstract_base.py)
- [gui/ui_components_html.py](gui/ui_components_html.py)
- [gui/ui_tab_config.py](gui/ui_tab_config.py)
- [gui/ui_tab_short_automation.py](gui/ui_tab_short_automation.py)
- [gui/ui_tab_video_automation.py](gui/ui_tab_video_automation.py)
- [gui/ui_tab_video_translation.py](gui/ui_tab_video_translation.py)
- [shortGPT/engine/multi_language_translation_engine.py](shortGPT/engine/multi_language_translation_engine.py)

</details>



The Video Translation UI is a component of ShortGPT that provides a user-friendly interface for translating videos from one language to multiple target languages. This UI allows users to input videos (either via YouTube links or direct file uploads), select text-to-speech engines, choose target languages, and generate professionally dubbed videos with optional captions.

For information about creating new videos from scratch, see [Video Automation UI](#7.1). For general UI architecture, see [User Interface](#7).

## 1. Overview

The Video Translation UI serves as a bridge between users and ShortGPT's powerful multi-language translation engine. It simplifies the complex process of video translation by providing an intuitive interface that handles the technical aspects of audio transcription, translation, voice generation, and video editing.

```mermaid
flowchart TD
    subgraph "User Interface"
        VTI["VideoTranslationUI"]
        VC["Video Input Controls"]
        TC["TTS Engine Controls"]
        LC["Language Selection"]
        CC["Caption Controls"]
        TB["Translate Button"]
        OD["Output Display"]
    end
    
    subgraph "Backend Processing"
        MTE["MultiLanguageTranslationEngine"]
        VM["Voice Modules"]
        EE["Editing Engine"]
    end
    
    VTI --> VC
    VTI --> TC
    VTI --> LC
    VTI --> CC
    VTI --> TB
    VTI --> OD
    
    TB --> MTE
    MTE --> VM
    MTE --> EE
    MTE --> OD
```

Sources: [gui/ui_tab_video_translation.py:20-57](), [shortGPT/engine/multi_language_translation_engine.py:22-40]()

## 2. User Interface Components

The Video Translation UI consists of several key components organized within the Gradio interface:

### 2.1 Video Input Section

Users can provide video input through one of two methods:
- YouTube link: Enter a valid YouTube URL
- Video file: Upload a video file directly (supports .mp4, .avi, .mov formats)

### 2.2 Text-to-Speech Engine Selection

Two TTS engines are available:
- **Edge TTS**: Free medium-quality voice synthesis (default)
- **ElevenLabs**: High-quality premium voice synthesis (requires API key)

### 2.3 Language Selection

Users can select one or more target languages for translation from a comprehensive list of supported languages. The available languages depend on the selected TTS engine:
- For Edge TTS: All languages from the `Language` enum
- For ElevenLabs: Languages specified in `ELEVEN_SUPPORTED_LANGUAGES`

### 2.4 Additional Options

- **Caption video**: Option to add captions to the translated video
- **Voice selection**: For ElevenLabs, users can select specific voices

### 2.5 Control Buttons

- **Translate Video**: Initiates the translation process
- **Folder Button**: Opens the output video folder

Sources: [gui/ui_tab_video_translation.py:28-56]()

## 3. Translation Process Flow

When a user initiates the translation process, the UI follows a structured workflow:

```mermaid
sequenceDiagram
    participant User
    participant UI as "VideoTranslationUI"
    participant Engine as "MultiLanguageTranslationEngine"
    participant Voice as "Voice Module"
    participant Edit as "Editing Engine"
    
    User->>UI: Input video source (YouTube/File)
    User->>UI: Select TTS engine
    User->>UI: Select target language(s)
    User->>UI: Toggle captions option
    User->>UI: Click "Translate Video"
    
    UI->>UI: Validate inputs
    
    loop For each target language
        UI->>Voice: Initialize voice module
        UI->>Engine: Create translation engine
        
        Engine->>Engine: Transcribe original audio
        Engine->>Engine: Translate content
        Engine->>Voice: Generate translated audio
        Engine->>Edit: Edit and render video
        Engine->>Engine: Add metadata
        
        Engine-->>UI: Return completed video path
        UI-->>User: Display translated video with download button
    end
```

Sources: [gui/ui_tab_video_translation.py:59-102](), [shortGPT/engine/multi_language_translation_engine.py:33-39]()

## 4. Integration with Translation Engine

The UI creates an instance of the `MultiLanguageTranslationEngine` for each target language selected by the user. This engine handles the following steps:

1. **Transcribe Audio**: Extracts and transcribes speech from the original video
2. **Translate Content**: Translates the transcribed text to the target language
3. **Generate Translated Audio**: Creates audio files for the translated text
4. **Edit and Render Video**: Combines the original video with translated audio
5. **Add Metadata**: Finalizes the video and prepares it for delivery

The progress of each step is reported back to the UI through a logging mechanism, allowing users to track the translation process in real-time.

Sources: [gui/ui_tab_video_translation.py:71-79](), [shortGPT/engine/multi_language_translation_engine.py:33-139]()

## 5. Voice Module Integration

The Video Translation UI supports two voice synthesis options:

### 5.1 Edge TTS (Microsoft Edge Text-to-Speech)

- Free, medium-quality voice synthesis
- Wide language support
- Default voice module
- Automatically selects appropriate voices based on the target language

```python
# Example initialization of Edge TTS voice module
voice_module = EdgeTTSVoiceModule(EDGE_TTS_VOICENAME_MAPPING[language]['male'])
```

### 5.2 ElevenLabs TTS

- Premium high-quality voice synthesis
- Requires an API key
- Supports a more limited set of languages
- Allows for voice selection
- Validates available character credits before processing

```python
# Example initialization of ElevenLabs voice module
voice_module = ElevenLabsVoiceModule(ApiKeyManager.get_api_key('ELEVENLABS_API_KEY'), 
                                     voice_eleven, 
                                     checkElevenCredits=True)
```

Sources: [gui/ui_tab_video_translation.py:67-70]()

## 6. Error Handling and Validation

The Video Translation UI implements comprehensive input validation and error handling:

### 6.1 Input Validation

Before initiating the translation process, the UI validates:
- For YouTube links: Checks that the URL is valid
- For video files: Ensures the file exists and has a supported format
- TTS engine: Validates that at least one target language is selected

### 6.2 Process Error Handling

During the translation process, the UI catches and displays any errors that occur:
- Shows error name and description
- Displays traceback information for debugging
- Provides links to get help on Discord

Sources: [gui/ui_tab_video_translation.py:104-123](), [gui/ui_tab_video_translation.py:97-102]()

## 7. Output and Results Display

After successful translation, the UI displays:
- The translated video with playback controls
- A download button for each translated video
- All videos are displayed in a horizontal scrollable container

```mermaid
flowchart LR
    subgraph "Translation Output"
        VD["Video Display"]
        DB["Download Button"]
    end
    
    subgraph "File System"
        VF["videos/ Directory"]
    end
    
    subgraph "MultiLanguageTranslationEngine"
        RP["Rendering Process"]
        FS["File Saving"]
    end
    
    RP --> FS
    FS --> VF
    VF --> VD
    VD --> DB
```

When multiple languages are selected, the UI processes them sequentially and displays all translated videos in a row, allowing for easy comparison and download.

Sources: [gui/ui_tab_video_translation.py:82-95]()

## 8. Technical Implementation Details

### 8.1 UI Class Structure

The `VideoTranslationUI` class inherits from the `AbstractComponentUI` class, ensuring consistent interface integration with the rest of the ShortGPT system. The class maintains its own state and creates UI components dynamically.

```mermaid
classDiagram
    AbstractComponentUI <|-- VideoTranslationUI
    VideoTranslationUI -- MultiLanguageTranslationEngine : uses
    VideoTranslationUI -- EdgeTTSVoiceModule : creates
    VideoTranslationUI -- ElevenLabsVoiceModule : creates
    
    class AbstractComponentUI {
        +create_ui()
    }
    
    class VideoTranslationUI {
        -progress_counter: int
        -embedHTML: str
        -video_translation_ui: gr.Blocks
        +__init__(shortGptUI)
        +create_ui()
        +translate_video()
        +inspect_create_inputs()
    }
    
    class MultiLanguageTranslationEngine {
        +__init__(voiceModule, src_url, target_language, use_captions)
        +makeContent()
        +get_video_output_path()
    }
```

Sources: [gui/ui_tab_video_translation.py:20-27](), [gui/ui_abstract_component.py:1-10]()

### 8.2 Progress Tracking

The UI implements a progress tracking system that:
1. Calculates the total number of steps for the translation process
2. Updates a progress bar as each step is completed
3. Displays the current operation and language being processed

This provides users with real-time feedback during the potentially lengthy translation process.

Sources: [gui/ui_tab_video_translation.py:73-79]()

## 9. Integration with ShortGPT UI System

The Video Translation UI is integrated into the main ShortGPT interface as a tab component. It follows the component-based architecture of the system, where tabs are dynamically created and managed.

```mermaid
flowchart TD
    subgraph "ShortGPT UI System"
        MT["Main Tabs"]
        CA["Content Automation Tab"]
        AL["Asset Library Tab"]
        CT["Configuration Tab"]
    end
    
    subgraph "Content Automation Tab"
        SA["Short Automation UI"]
        VA["Video Automation UI"]
        VT["Video Translation UI"]
    end
    
    MT --> CA
    MT --> AL
    MT --> CT
    CA --> SA
    CA --> VA
    CA --> VT
```

The Video Translation UI is initialized with a reference to the main ShortGPT UI, allowing it to access shared resources and interface elements.

Sources: [gui/ui_tab_video_translation.py:20-27]()

## 10. API Dependencies

The Video Translation UI depends on several external APIs and services:

| API/Service | Purpose | Configuration |
|-------------|---------|---------------|
| ElevenLabs API | High-quality voice synthesis | Configured in Config tab |
| Edge TTS | Free voice synthesis | Built-in, no configuration needed |
| YouTube | Video source | No API key required for processing |

Sources: [gui/ui_tab_video_translation.py:12-16](), [gui/ui_tab_config.py:5-15]()

## 11. Usage Guidelines

To effectively use the Video Translation UI:

1. Ensure necessary API keys are configured in the Config tab
2. Select the appropriate TTS engine based on quality needs and API key availability
3. Choose target languages carefully - each language increases processing time
4. Consider video length - longer videos require more processing time and resources
5. For ElevenLabs, verify you have sufficient character credits before processing

Sources: [gui/ui_tab_video_translation.py:104-123](), [shortGPT/engine/multi_language_translation_engine.py:58-63]()

---

# Page: Asset Library UI

# Asset Library UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/asset_components.py](gui/asset_components.py)
- [gui/ui_tab_asset_library.py](gui/ui_tab_asset_library.py)
- [shortGPT/config/asset_db.py](shortGPT/config/asset_db.py)

</details>



## Purpose and Scope

The Asset Library UI is a component of the ShortGPT system that provides functionality for managing media assets used in content creation. It allows users to upload, view, organize, delete, and preview different types of assets, including background videos, background music, and images. This UI component is integral to the asset management system, which provides media resources that content engines use when generating videos.

For information about how these assets are used in content creation, see [Content Engine System](#2).

## Component Architecture

The Asset Library UI integrates with the underlying asset database system to provide a user-friendly interface for asset management.

```mermaid
graph TD
    subgraph "Asset Library UI Components"
        ALU["AssetLibrary<br>UI Component"] --> UF["Upload<br>Functionality"]
        ALU --> DF["Asset Display<br>Dataframe"]
        ALU --> PV["Asset<br>Preview"]
        ALU --> DL["Delete<br>Functionality"]
        
        UF --> YT["YouTube Asset<br>Upload"]
        UF --> LF["Local File<br>Upload"]
    end
    
    subgraph "Asset Management Backend"
        DB["AssetDatabase<br>Class"] --> LA["Local Assets<br>Document"]
        DB --> RA["Remote Assets<br>Document"]
        DB["AssetDatabase<br>Class"] --> AT["AssetType<br>Enum"]
    end
    
    subgraph "External Components"
        ACU["AssetComponentsUtils<br>Class"] 
    end
    
    ALU --> DB
    ALU --> ACU
    ACU --> DB
    
    LA --> FS["File System<br>(public/ directory)"]
    RA --> YTS["YouTube<br>Services"]
```

Sources: [gui/ui_tab_asset_library.py:1-198](), [shortGPT/config/asset_db.py:1-342](), [gui/asset_components.py:1-101]()

## Asset Types and Categories

The Asset Library handles several types of assets, categorized by their purpose and media type:

```mermaid
classDiagram
    class AssetType {
        VIDEO
        AUDIO
        IMAGE
        BACKGROUND_MUSIC
        BACKGROUND_VIDEO
        OTHER
    }
    
    class Asset {
        name: String
        type: AssetType
        source: String
        link: String
        timestamp: DateTime
        duration: String
    }
    
    Asset "1" --> "1" AssetType: has type
    
    class LocalAsset {
        path: String
    }
    
    class RemoteAsset {
        url: String
        remote_url: String
    }
    
    Asset <|-- LocalAsset
    Asset <|-- RemoteAsset
```

Sources: [shortGPT/config/asset_db.py:19-25]()

## User Interface Layout

The Asset Library UI is structured into several key sections:

1. **Add Assets Accordion** - An expandable section for adding new assets
2. **Assets Display Table** - A dataframe showing all assets with filtering options
3. **Asset Preview Area** - A section to preview the selected asset
4. **Asset Management Controls** - Controls for operations like deletion

```mermaid
flowchart TD
    subgraph "Asset Library Tab"
        ADD["Add Assets Accordion"]
        AST["Asset Display Table"]
        PRV["Asset Preview"]
        CTL["Management Controls"]
    end
    
    subgraph "Add Assets Flow"
        ADD --> RT["Remote Asset<br>YouTube Input"]
        ADD --> LT["Local Asset<br>File Upload"]
        
        RT --> YTN["Name Input"]
        RT --> YTT["Type Selection"]
        RT --> YTU["URL Input"]
        RT --> YTA["Add Button"]
        
        LT --> LFN["Name Input"]
        LT --> LFT["Type Selection"]
        LT --> LFU["File Upload"]
        LT --> LFA["Add Button"]
    end
    
    AST --> PRV
    AST --> CTL
```

Sources: [gui/ui_tab_asset_library.py:16-59]()

## Adding Assets

The Asset Library UI provides two methods for adding assets:

1. **YouTube Assets**: Users can add videos or audio from YouTube by providing a name, selecting the asset type, and entering a YouTube URL.
2. **Local Assets**: Users can upload files from their local system, including videos, audio files, and images.

### YouTube Asset Addition Process

```mermaid
sequenceDiagram
    actor User
    participant UI as Asset Library UI
    participant Validator as Input Validator
    participant DB as AssetDatabase
    
    User->>UI: Enter asset name
    User->>UI: Select asset type
    User->>UI: Enter YouTube URL
    User->>UI: Click "ADD" button
    UI->>Validator: Verify inputs
    alt Invalid inputs
        Validator-->>UI: Display error
        UI-->>User: Show error message
    else Valid inputs
        Validator-->>DB: Add remote asset
        DB-->>UI: Update asset list
        UI-->>User: Show updated asset list
        UI-->>User: Preview new asset
    end
```

Sources: [gui/ui_tab_asset_library.py:53-55](), [gui/ui_tab_asset_library.py:65-72](), [gui/ui_tab_asset_library.py:91-99]()

### Local Asset Addition Process

```mermaid
sequenceDiagram
    actor User
    participant UI as Asset Library UI
    participant Validator as Input Validator
    participant FS as File System
    participant DB as AssetDatabase
    
    User->>UI: Enter asset name
    User->>UI: Select asset type
    User->>UI: Upload file
    User->>UI: Click "ADD" button
    UI->>Validator: Verify inputs and file
    alt Invalid inputs or file
        Validator-->>UI: Display error
        UI-->>User: Show error message
    else Valid inputs and file
        UI->>FS: Move file to public directory
        UI->>DB: Add local asset
        DB-->>UI: Update asset list
        UI-->>User: Show updated asset list
        UI-->>User: Preview new asset
    end
```

Sources: [gui/ui_tab_asset_library.py:56-57](), [gui/ui_tab_asset_library.py:166-178](), [gui/ui_tab_asset_library.py:180-197]()

## Asset Display and Preview

The Asset Library displays all assets in a dataframe that shows:
- Asset name
- Asset type
- Source (local or remote)
- Link (file path or URL)

When a user selects an asset from the dataframe, a preview is generated based on the asset type:
- Videos: Embedded video player
- Audio: Audio player
- Images: Image display

For YouTube assets, an embedded YouTube player is shown.

Sources: [gui/ui_tab_asset_library.py:122-159]()

## Asset Database Implementation

The asset management is backed by a database system that tracks both local and remote assets:

```mermaid
classDiagram
    class AssetDatabase {
        +local_assets: TinyMongoDocument
        +remote_assets: TinyMongoDocument
        +asset_exists(name)
        +add_local_asset(name, type, path)
        +add_remote_asset(name, type, url)
        +remove_asset(name)
        +get_df(source)
        +sync_local_assets()
        +get_asset_link(key)
        +get_asset_duration(key)
    }
    
    class TinyMongoDocument {
        +_get()
        +_save()
        +_delete()
    }
    
    AssetDatabase --> TinyMongoDocument: uses
```

The AssetDatabase class maintains two TinyMongoDocument collections:
1. `local_assets` - For assets stored in the local file system
2. `remote_assets` - For assets referenced by URLs (e.g., YouTube videos)

Sources: [shortGPT/config/asset_db.py:27-38](), [shortGPT/config/asset_db.py:48-106]()

## Asset Deletion Process

Users can delete assets through the Asset Library UI:

```mermaid
sequenceDiagram
    actor User
    participant UI as Asset Library UI
    participant DB as AssetDatabase
    participant FS as File System
    
    User->>UI: Select asset
    UI-->>User: Display asset preview and delete button
    User->>UI: Click delete button
    UI->>DB: Call remove_asset(name)
    alt Local asset
        DB->>FS: Delete file from file system
    end
    DB-->>UI: Update asset list
    UI-->>User: Show updated asset list
    UI-->>User: Update preview and controls
```

Sources: [gui/ui_tab_asset_library.py:105-120](), [shortGPT/config/asset_db.py:72-79](), [shortGPT/config/asset_db.py:156-170]()

## Integration with Content Creation

The Asset Library UI integrates with other parts of the ShortGPT system through the AssetComponentsUtils class, which provides access to background videos and music for content creation:

```mermaid
graph TD
    subgraph "Content Creation Components"
        CE["Content Engines"]
        CA["Content Automation UI"]
    end
    
    subgraph "Asset Management"
        ALU["Asset Library UI"]
        ACU["AssetComponentsUtils"]
        ADB["AssetDatabase"]
    end
    
    ALU -- "Updates available assets" --> ADB
    ACU -- "Retrieves asset options" --> ADB
    CA -- "Uses" --> ACU
    CE -- "Accesses assets via" --> ADB
```

Sources: [gui/asset_components.py:23-72]()

## Technical Implementation Details

### Asset Type Definition

The asset types are defined as an enumeration in the `AssetType` class:

```python
class AssetType(enum.Enum):
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "image"
    BACKGROUND_MUSIC = "background music"
    BACKGROUND_VIDEO = "background video"
    OTHER = "other"
```

Sources: [shortGPT/config/asset_db.py:19-25]()

### Asset Storage Structure

Assets are stored in a JSON-based database with the following structure:

| Asset Collection | Key | Value Structure |
|------------------|-----|-----------------|
| local_assets | Asset Name | `{"type": asset_type, "path": file_path, "ts": timestamp, "duration": duration}` |
| remote_assets | Asset Name | `{"type": asset_type, "url": youtube_url, "ts": timestamp, "remote_url": encoded_url, "duration": duration}` |

Sources: [shortGPT/config/asset_db.py:53-70]()

### UI Component Creation

The Asset Library UI is created using the Gradio framework, with a tab-based interface:

```python
# Main tab creation
with gr.Tab("Asset library") as asset_library_ui:
    # UI components for asset management
```

Sources: [gui/ui_tab_asset_library.py:16-59]()

### Asset Preview Generation

The UI generates HTML-based previews for different asset types:

```python
def __get_asset_embed(self, data, row):
    # Logic to generate HTML embed code based on asset type
```

Sources: [gui/ui_tab_asset_library.py:127-159]()

## Conclusion

The Asset Library UI provides a comprehensive interface for managing assets used in content creation with ShortGPT. It allows users to add, preview, and delete assets of various types, and integrates with the content creation process through the AssetDatabase and AssetComponentsUtils classes.

---

# Page: Configuration UI

# Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/ui_tab_config.py](gui/ui_tab_config.py)
- [gui/ui_tab_short_automation.py](gui/ui_tab_short_automation.py)
- [gui/ui_tab_video_automation.py](gui/ui_tab_video_automation.py)

</details>



The Configuration UI is a critical component of the ShortGPT framework that allows users to manage API keys required for core functionality. This interface handles API keys for OpenAI, Gemini, ElevenLabs, and Pexels, which are essential for content generation, voice synthesis, and media asset retrieval throughout the system.

## UI Structure and Components

The Configuration UI appears as a tab in the main ShortGPT interface. It provides a user-friendly way to enter, view, hide, and save API keys required by various content engines.

```mermaid
graph TD
    ConfigTab["Config Tab"] --> APIKeysSection["API Keys Section"]
    
    APIKeysSection --> OpenAIRow["OpenAI API Key Row"]
    OpenAIRow --> OpenAITextbox["openai_textbox: Textbox"]
    OpenAIRow --> ShowOpenAIButton["show_openai_key: Button"]
    
    APIKeysSection --> ElevenLabsRow["ElevenLabs API Key Row"]
    ElevenLabsRow --> ElevenLabsTextbox["eleven_labs_textbox: Textbox"]
    ElevenLabsRow --> ElevenCharsRemaining["eleven_characters_remaining: Textbox"]
    ElevenLabsRow --> ShowElevenButton["show_eleven_key: Button"]
    
    APIKeysSection --> PexelsRow["Pexels API Key Row"]
    PexelsRow --> PexelsTextbox["pexels_textbox: Textbox"]
    PexelsRow --> ShowPexelsButton["show_pexels_key: Button"]
    
    APIKeysSection --> GeminiRow["Gemini API Key Row"]
    GeminiRow --> GeminiTextbox["gemini_textbox: Textbox"]
    GeminiRow --> ShowGeminiButton["show_gemini_key: Button"]
    
    APIKeysSection --> SaveButton["save_button: Button"]
```

Sources: [gui/ui_tab_config.py:73-101]()

## Implementation Details

The Configuration UI is implemented via the `ConfigUI` class which extends `AbstractComponentUI`:

```mermaid
classDiagram
    AbstractComponentUI <|-- ConfigUI
    ConfigUI --> ApiKeyManager
    ConfigUI --> ElevenLabsAPI
    
    class AbstractComponentUI {
        +create_ui()
    }
    
    class ConfigUI {
        -api_key_manager: ApiKeyManager
        -eleven_labs_api: ElevenLabsAPI
        +__init__()
        +on_show(button_text, textbox, button)
        +verify_eleven_key(eleven_key, remaining_chars)
        +save_keys(openai_key, eleven_key, pexels_key, gemini_key)
        +get_eleven_remaining()
        +back_to_normal()
        +create_ui()
    }
    
    class ApiKeyManager {
        +get_api_key(key_name)
        +set_api_key(key_name, key_value)
    }
    
    class ElevenLabsAPI {
        +get_remaining_characters()
    }
```

Sources: [gui/ui_tab_config.py:11-101]()

### Key Methods

The `ConfigUI` class provides several methods to handle API key management:

1. **`__init__`** - Initializes the API key manager and ElevenLabs API client if an API key exists
    ```python
    def __init__(self):
        self.api_key_manager = ApiKeyManager()
        eleven_key = self.api_key_manager.get_api_key('ELEVENLABS_API_KEY')
        self.eleven_labs_api = ElevenLabsAPI(eleven_key) if eleven_key else None
    ```

2. **`on_show`** - Toggles visibility of API keys for security purposes
    ```python
    def on_show(self, button_text, textbox, button):
        if button_text == "Show":
            return gr.update(type="text"), gr.update(value="Hide")
        return gr.update(type="password"), gr.update(value="Show")
    ```

3. **`verify_eleven_key`** - Validates ElevenLabs API key by checking characters remaining
    ```python
    def verify_eleven_key(self, eleven_key, remaining_chars):
        if (eleven_key and self.api_key_manager.get_api_key('ELEVENLABS_API_KEY') != eleven_key):
            try:
                self.eleven_labs_api = ElevenLabsAPI(eleven_key)
                return self.eleven_labs_api.get_remaining_characters()
            except Exception as e:
                raise gr.Error(e.args[0])
        return remaining_chars
    ```

4. **`save_keys`** - Saves API keys to the database and updates voice choices
    ```python
    def save_keys(self, openai_key, eleven_key, pexels_key, gemini_key):
        # Saves keys and updates components as needed
    ```

5. **`create_ui`** - Creates the Gradio UI components for the configuration tab

Sources: [gui/ui_tab_config.py:11-101]()

## UI Creation Process

The `create_ui` method builds the Gradio components that make up the Configuration UI:

```mermaid
sequenceDiagram
    participant ConfigUI_create_ui as "ConfigUI.create_ui()"
    participant Gradio as "Gradio Components"
    
    ConfigUI_create_ui->>Gradio: gr.Tab("Config")
    ConfigUI_create_ui->>Gradio: gr.Row()
    ConfigUI_create_ui->>Gradio: gr.Column()
    
    ConfigUI_create_ui->>Gradio: gr.Row() for OpenAI API
    ConfigUI_create_ui->>Gradio: gr.Textbox(value=api_key_manager.get_api_key("OPENAI_API_KEY"))
    ConfigUI_create_ui->>Gradio: gr.Button("Show")
    
    ConfigUI_create_ui->>Gradio: gr.Row() for ElevenLabs API
    ConfigUI_create_ui->>Gradio: gr.Textbox(value=api_key_manager.get_api_key("ELEVENLABS_API_KEY"))
    ConfigUI_create_ui->>Gradio: gr.Textbox(value=get_eleven_remaining())
    ConfigUI_create_ui->>Gradio: gr.Button("Show")
    
    ConfigUI_create_ui->>Gradio: gr.Row() for Pexels API
    ConfigUI_create_ui->>Gradio: gr.Textbox(value=api_key_manager.get_api_key("PEXELS_API_KEY"))
    ConfigUI_create_ui->>Gradio: gr.Button("Show")
    
    ConfigUI_create_ui->>Gradio: gr.Row() for Gemini API
    ConfigUI_create_ui->>Gradio: gr.Textbox(value=api_key_manager.get_api_key("GEMINI_API_KEY"))
    ConfigUI_create_ui->>Gradio: gr.Button("Show")
    
    ConfigUI_create_ui->>Gradio: gr.Button("save")
    ConfigUI_create_ui->>Gradio: Connect event handlers
```

Sources: [gui/ui_tab_config.py:73-101]()

## Key Saving Flow

When the user clicks the save button, the system follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant SaveButton as "save_button"
    participant ConfigUI
    participant ApiKeyManager as "api_key_manager"
    participant ElevenLabsAPI as "eleven_labs_api"
    participant AssetComponentsUtils
    
    User->>SaveButton: Click
    SaveButton->>ConfigUI: verify_eleven_key(eleven_key, remaining_chars)
    ConfigUI->>ElevenLabsAPI: ElevenLabsAPI(eleven_key)
    ElevenLabsAPI-->>ConfigUI: get_remaining_characters()
    
    ConfigUI->>ApiKeyManager: set_api_key("OPENAI_API_KEY", openai_key)
    ConfigUI->>ApiKeyManager: set_api_key("PEXELS_API_KEY", pexels_key)
    ConfigUI->>ApiKeyManager: set_api_key("ELEVENLABS_API_KEY", eleven_key)
    ConfigUI->>ApiKeyManager: set_api_key("GEMINI_API_KEY", gemini_key)
    
    ConfigUI->>AssetComponentsUtils: getElevenlabsVoices()
    ConfigUI->>SaveButton: update(value="Keys Saved !")
    ConfigUI->>ConfigUI: back_to_normal()
    Note over ConfigUI,SaveButton: After 3 seconds
    ConfigUI->>SaveButton: update(value="save")
```

Sources: [gui/ui_tab_config.py:34-57](), [gui/ui_tab_config.py:97-100]()

## Integration with Content Generation Workflows

The API keys configured through this UI are critical for content generation throughout ShortGPT. Various components check for the presence of these keys before executing their functions.

### API Key Verification in Short Automation

Before creating shorts, the system verifies required API keys:

```python
def inspect_create_inputs(self, background_video_list, background_music_list, watermark, short_type, facts_subject, progress=gr.Progress()):
    # Other validation checks...
    
    openai_key = ApiKeyManager.get_api_key("OPENAI_API_KEY")
    gemini_key = ApiKeyManager.get_api_key("GEMINI_API_KEY")
    if not openai_key and not gemini_key:
        raise gr.Error("GEMINI OR OPENAI API key is missing. Please go to the config tab and enter the API key.")
    
    eleven_labs_key = ApiKeyManager.get_api_key("ELEVENLABS_API_KEY")
    if self.tts_engine == AssetComponentsUtils.ELEVEN_TTS and not eleven_labs_key:
        raise gr.Error("ELEVENLABS_API_KEY API key is missing. Please go to the config tab and enter the API key.")
```

Sources: [gui/ui_tab_short_automation.py:128-152]()

### API Key Verification in Video Automation

The `VideoAutomationUI` class similarly checks for required API keys:

```python
def is_key_missing(self):
    openai_key = ApiKeyManager.get_api_key("OPENAI_API_KEY")
    gemini_key = ApiKeyManager.get_api_key("GEMINI_API_KEY")
    if not openai_key and not gemini_key:
        return "Your Genmini or OpenAI key is missing. Please go to the config tab and enter the API key."

    pexels_api_key = ApiKeyManager.get_api_key("PEXELS_API_KEY")
    if not pexels_api_key:
        return "Your Pexels API key is missing. Please go to the config tab and enter the API key."
```

Sources: [gui/ui_tab_video_automation.py:50-58]()

## Error Handling and Validation

The Configuration UI implements several validation mechanisms:

### ElevenLabs API Key Validation

When saving an ElevenLabs API key, the system validates it by attempting to retrieve the remaining character count:

```python
def verify_eleven_key(self, eleven_key, remaining_chars):
    if (eleven_key and self.api_key_manager.get_api_key('ELEVENLABS_API_KEY') != eleven_key):
        try:
            self.eleven_labs_api = ElevenLabsAPI(eleven_key)
            return self.eleven_labs_api.get_remaining_characters()
        except Exception as e:
            raise gr.Error(e.args[0])
    return remaining_chars
```

This serves both to verify the key's validity and to display the user's available character quota.

Sources: [gui/ui_tab_config.py:23-32]()

### User Feedback

When API keys are successfully saved, the system provides feedback to the user:

```python
save_button.click(lambda _: gr.update(value="Keys Saved !"), [], [save_button])
save_button.click(self.back_to_normal, [], [save_button])
```

The `back_to_normal` method waits 3 seconds before resetting the button text:

```python
def back_to_normal(self):
    time.sleep(3)
    return gr.update(value="save")
```

Sources: [gui/ui_tab_config.py:68-71](), [gui/ui_tab_config.py:99-100]()

## Summary

The Configuration UI is a central component for ShortGPT's functionality since it manages the API keys required for:

1. **Content Generation** - OpenAI/Gemini API keys for script generation
2. **Voice Synthesis** - ElevenLabs API key for high-quality voice generation
3. **Media Assets** - Pexels API key for retrieving images and videos

Without properly configured API keys in this interface, most of ShortGPT's automation features cannot function. The UI provides secure storage of these keys and validates them when possible to ensure the system operates correctly.

Sources: [gui/ui_tab_config.py](), [gui/ui_tab_short_automation.py:128-152](), [gui/ui_tab_video_automation.py:50-58]()

---

# Page: API Key Management

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [setup.py](setup.py)
- [shortGPT/config/api_db.py](shortGPT/config/api_db.py)

</details>



This document describes the API Key Management system in ShortGPT, which handles the storage, retrieval, and configuration of API keys for various external services used throughout the application. The API Key Management system is a critical component that enables ShortGPT to interact with third-party services for content generation, voice synthesis, and media asset acquisition.

## System Overview

The API Key Management system in ShortGPT provides a centralized mechanism for managing API keys that are required for various content generation functionalities. The system supports multiple API providers and offers a flexible storage mechanism that can retrieve keys from either a database or environment variables.

```mermaid
flowchart TD
    subgraph "ShortGPT System"
        UI["UI Components"]
        Engines["Content Engines"]
        GPT["GPT Integration"]
        Voice["Voice Modules"]
        Assets["Asset Management"]
        
        subgraph "API Key Management"
            AKM["ApiKeyManager"]
            APE["ApiProvider Enum"]
            DB["TinyMongo Document Store"]
            ENV["Environment Variables"]
        end
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        ElevenLabs["ElevenLabs API"]
        Pexels["Pexels API"]
    end
    
    UI -->|"Configure keys"| AKM
    Engines -->|"Request keys"| AKM
    GPT -->|"Request keys"| AKM
    Voice -->|"Request keys"| AKM
    Assets -->|"Request keys"| AKM
    
    AKM -->|"Define providers"| APE
    AKM -->|"Store keys"| DB
    AKM -->|"Fallback lookup"| ENV
    
    AKM -->|"Authenticate"| OpenAI
    AKM -->|"Authenticate"| Gemini
    AKM -->|"Authenticate"| ElevenLabs
    AKM -->|"Authenticate"| Pexels
```

Sources: [shortGPT/config/api_db.py:6-35]()

## Supported API Providers

ShortGPT supports multiple external API providers, each serving a specific purpose in the content generation pipeline. The supported providers are enumerated in the `ApiProvider` enum class.

| API Provider | Purpose | Environment Variable |
|--------------|---------|----------------------|
| OpenAI       | Language model for content generation | OPENAI_API_KEY |
| Gemini       | Alternative language model | GEMINI_API_KEY |
| ElevenLabs   | High-quality voice synthesis | ELEVENLABS_API_KEY |
| Pexels       | Stock photo and video search | PEXELS_API_KEY |

```mermaid
classDiagram
    class ApiProvider {
        <<enum>>
        OPENAI: "OPENAI_API_KEY"
        GEMINI: "GEMINI_API_KEY"
        ELEVEN_LABS: "ELEVENLABS_API_KEY"
        PEXELS: "PEXELS_API_KEY"
    }
    
    class ContentEngines {
        ShortEngine
        VideoEngine
        TranslationEngine
    }
    
    ContentEngines --> ApiProvider: Uses
    
    class VoiceModules {
        ElevenLabsVoiceModule
        EdgeTTSVoiceModule
    }
    
    VoiceModules --> ApiProvider: Uses ElevenLabs
    
    class AssetManagement {
        AssetDatabase
        MediaAPIs
    }
    
    AssetManagement --> ApiProvider: Uses Pexels
    
    class GPTIntegration {
        llm_completion
        ContentGenerationModules
    }
    
    GPTIntegration --> ApiProvider: Uses OpenAI/Gemini
```

Sources: [shortGPT/config/api_db.py:6-11]()

## API Key Storage and Retrieval

The `ApiKeyManager` class manages API key storage and retrieval through the following process:

```mermaid
flowchart TD
    Start["API Key Request"] --> Check["Check if key exists\nin database"]
    Check -->|"Found"| ReturnDB["Return key from database"]
    Check -->|"Not found"| CheckEnv["Check environment variables"]
    CheckEnv -->|"Found"| ReturnEnv["Return key from environment"]
    CheckEnv -->|"Not found"| ReturnEmpty["Return empty string"]
    
    SetStart["Set API Key"] --> Save["Save key to database"]
    
    subgraph "get_api_key method"
        Start
        Check
        ReturnDB
        CheckEnv
        ReturnEnv
        ReturnEmpty
    end
    
    subgraph "set_api_key method"
        SetStart
        Save
    end
```

When retrieving an API key, the system follows this hierarchy:
1. First, check if the key exists in the TinyMongo database
2. If not found, check for the key in the environment variables
3. If still not found, return an empty string

This dual-storage approach allows for flexibility in deployment scenarios, supporting both interactive user configurations and environment-based setups.

Sources: [shortGPT/config/api_db.py:13-35]()

## Implementation Details

The API Key Management system is implemented in the `api_db.py` file and consists of two main classes:

### ApiProvider Enum

The `ApiProvider` enum defines constants for the supported API providers, mapping each provider to its corresponding environment variable name.

```python
class ApiProvider(enum.Enum):
    OPENAI = "OPENAI_API_KEY"
    GEMINI = "GEMINI_API_KEY"
    ELEVEN_LABS = "ELEVENLABS_API_KEY"
    PEXELS = "PEXELS_API_KEY"
```

This enum allows for type-safe references to API providers throughout the codebase.

### ApiKeyManager Class

The `ApiKeyManager` class handles the storage and retrieval of API keys:

```mermaid
classDiagram
    class ApiKeyManager {
        +api_key_doc_manager: TinyMongoDocument
        +get_api_key(key: str|ApiProvider): str
        +set_api_key(key: str|ApiProvider, value: str)
    }
    
    class TinyMongoDocument {
        +_get(key): value
        +_save(document): bool
    }
    
    ApiKeyManager --> TinyMongoDocument: Uses
```

The class provides two main methods:

- `get_api_key(key)`: Retrieves an API key for the specified provider
- `set_api_key(key, value)`: Stores an API key for the specified provider

Both methods accept either a string or an `ApiProvider` enum value as the key parameter, providing flexibility in how the API is used.

Sources: [shortGPT/config/api_db.py:13-35]()

## Database Integration

The API Key Manager uses TinyMongo for persistent storage of API keys. TinyMongo is a MongoDB-like interface to TinyDB, a lightweight document-oriented database.

```python
api_key_doc_manager = TinyMongoDocument("api_db", "api_keys", "key_doc", create=True)
```

The `TinyMongoDocument` class is initialized with:
- Database name: "api_db"
- Collection name: "api_keys"
- Document ID: "key_doc"
- Create flag: True (creates the document if it doesn't exist)

This ensures that API keys persist across application restarts and can be managed through the application's user interface.

Sources: [shortGPT/config/api_db.py:14]()

## Environment Variable Integration

In addition to database storage, the API Key Manager also supports retrieving keys from environment variables. This is particularly useful for:

- Deployment in containerized environments like Docker
- CI/CD pipelines where secrets are injected as environment variables
- Development and testing scenarios

The system loads environment variables from a `.env` file using the `python-dotenv` library:

```python
from dotenv import load_dotenv
load_dotenv('./.env')
```

This allows users to configure API keys through either the application's UI or by setting environment variables, providing flexibility for different deployment scenarios.

Sources: [shortGPT/config/api_db.py:4-5]()

## Usage in ShortGPT Components

Various components throughout ShortGPT use the API Key Manager to retrieve API keys when interacting with external services. For example:

- Content engines use OpenAI or Gemini API keys for generating scripts and content
- Voice modules use ElevenLabs API keys for high-quality voice synthesis
- Asset management components use Pexels API keys for sourcing stock media

To retrieve an API key in code, components call the `get_api_key` method with the appropriate API provider:

```python
from shortGPT.config.api_db import ApiKeyManager, ApiProvider

# Get OpenAI API key
openai_key = ApiKeyManager.get_api_key(ApiProvider.OPENAI)

# Get ElevenLabs API key
elevenlabs_key = ApiKeyManager.get_api_key(ApiProvider.ELEVEN_LABS)
```

Sources: [shortGPT/config/api_db.py:13-32]()

## Security Considerations

API keys are sensitive credentials that provide access to paid services. The ShortGPT API Key Management system takes several approaches to secure these credentials:

1. Database storage is used to avoid hardcoding keys in source code
2. Environment variables provide an alternative secure storage mechanism
3. Keys are accessed through a consistent interface, allowing for future security enhancements

Nevertheless, users should be aware that API keys stored in the local database are not encrypted. For production deployments, consider using:

- Environment variables with appropriate access controls
- Secret management services if available in your deployment environment
- Regular rotation of API keys

## Conclusion

The API Key Management system in ShortGPT provides a flexible and consistent way to handle credentials for external services. By supporting both database storage and environment variables, it accommodates various deployment scenarios while maintaining a clean interface for the rest of the application.

For related information on configuration, see [Configuration UI](#7.4).

---

# Page: Database and Persistence

# Database and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [runShortGPT.py](runShortGPT.py)
- [setup.py](setup.py)
- [shortGPT/api_utils/eleven_api.py](shortGPT/api_utils/eleven_api.py)
- [shortGPT/audio/edge_voice_module.py](shortGPT/audio/edge_voice_module.py)
- [shortGPT/config/api_db.py](shortGPT/config/api_db.py)
- [shortGPT/database/content_database.py](shortGPT/database/content_database.py)
- [shortGPT/database/db_document.py](shortGPT/database/db_document.py)
- [shortGPT/utils/cli.py](shortGPT/utils/cli.py)
- [shortGPT/utils/requirements.py](shortGPT/utils/requirements.py)

</details>



This document explains the database and persistence layer in ShortGPT, which handles storing and retrieving various types of data including content metadata, API keys, and configuration settings. The system uses lightweight document-oriented databases to ensure data persistence across application runs.

## Overview

ShortGPT employs a document-based storage approach built on TinyDB and TinyMongo, providing a simple yet effective persistence mechanism without requiring external database servers. The database system manages three primary types of data:

1. Content information (scripts, metadata, generation status)
2. API keys for external services
3. Asset metadata and references

```mermaid
graph TD
    User["User Application"] --> DB["ShortGPT Database System"]
    
    subgraph "Database Components"
        DBDoc["TinyMongoDocument"] --> ContentDB["ContentDatabase"]
        DBDoc --> ApiKeyDB["ApiKeyManager"]
        DBDoc --> AssetDB["AssetDatabase"]
    end
    
    DB --> DBDoc
    
    subgraph "Storage"
        Files[".database Directory"] 
    end
    
    DBDoc --> Files
```

Sources: [shortGPT/database/db_document.py:1-120](), [shortGPT/database/content_database.py:1-28](), [shortGPT/config/api_db.py:1-38]()

## Core Database Technologies

ShortGPT relies on two key database technologies:

| Technology | Purpose | Implementation |
|------------|---------|----------------|
| TinyDB | Lightweight JSON document database | Provides base storage functionality |
| TinyMongo | MongoDB-like interface to TinyDB | Offers familiar document database operations |

These libraries are specified as dependencies in the project's setup file:

```python
install_requires=[
    # Other dependencies...
    'tinydb',
    'tinymongo',
    # Other dependencies...
]
```

Sources: [setup.py:25-31]()

## Database Document System

The foundation of the persistence layer is the `TinyMongoDocument` class, which implements the `AbstractDatabaseDocument` interface.

### Document Abstraction

The `AbstractDatabaseDocument` interface defines the core operations for database documents:

```mermaid
classDiagram
    class AbstractDatabaseDocument {
        <<abstract>>
        +_save(data)*
        +_get(key)*
        +_getId()*
        +_delete()*
        +__str__()*
    }
    
    class TinyMongoDocument {
        -_lock: threading.Lock
        -collection
        -collection_name: str
        -document_id: str
        +exists()
        +_save(data)
        +_get(key)
        +_delete(key)
        +_getId()
        +__str__()
    }
    
    AbstractDatabaseDocument <|-- TinyMongoDocument
```

Sources: [shortGPT/database/db_document.py:8-33]()

### TinyMongoDocument Implementation

The `TinyMongoDocument` class provides a thread-safe implementation of the document interface using TinyMongo:

- Implements a global connection to the database with `TINY_MONGO_DATABASE = TinyMongoClient("./.database")`
- Uses thread locks to ensure atomic operations: `_lock = threading.Lock()`
- Supports hierarchical key access with dot notation (e.g., `parent.child`)
- Handles document existence verification and creation

Key operations:
- `_save(data)`: Stores data in the document, supporting nested paths
- `_get(key)`: Retrieves data by key, supporting nested paths
- `_delete(key)`: Removes a key from the document
- `exists()`: Checks if the document exists in the collection

Sources: [shortGPT/database/db_document.py:45-120]()

## Content Database System

The content database manages documents related to content generation tasks.

```mermaid
classDiagram
    class ContentDatabase {
        -content_collection
        +instanciateContentDataManager(id, content_type, new)
        +getContentDataManager(id, content_type)
        +createContentDataManager(content_type)
    }
    
    class ContentDataManager {
        +contains data manipulation methods
    }
    
    class TinyMongoDocument {
        +document operations
    }
    
    ContentDatabase ..> ContentDataManager: creates
    ContentDataManager --> TinyMongoDocument: uses
```

The `ContentDatabase` class provides methods to:
- Create new content documents with unique UUIDs
- Retrieve existing content documents
- Instantiate content data managers associated with specific documents

Each content document is managed by a `ContentDataManager` instance, which interfaces with the underlying `TinyMongoDocument`.

Sources: [shortGPT/database/content_database.py:1-28]()

## API Key Management

The `ApiKeyManager` class provides a centralized system for storing and retrieving API keys for external services.

```mermaid
classDiagram
    class ApiProvider {
        <<enumeration>>
        OPENAI
        GEMINI
        ELEVEN_LABS
        PEXELS
    }
    
    class ApiKeyManager {
        +api_key_doc_manager: TinyMongoDocument
        +get_api_key(key)
        +set_api_key(key, value)
    }
    
    ApiKeyManager --> ApiProvider: uses
    ApiKeyManager --> TinyMongoDocument: stores keys in
```

Key features:
- Defines an enum `ApiProvider` for supported external services
- Uses a `TinyMongoDocument` to persist API keys
- Falls back to environment variables if keys aren't found in the database
- Provides static methods for getting and setting API keys

Sources: [shortGPT/config/api_db.py:1-38]()

## Database File Structure

The database files are stored in a `.database` directory in the project root. This directory contains collections and documents stored as JSON files with the following structure:

```
.database/
├── api_db/
│   └── api_keys/
│       └── key_doc.json
├── content_db/
│   └── content_documents/
│       └── [document_id].json
└── other_collections/
```

The ShortGPT system initializes and connects to this database automatically upon startup.

Sources: [shortGPT/database/db_document.py:42]()

## Data Flow and Operations

The following diagram shows the typical data flow when saving and retrieving information from the database:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Document as "TinyMongoDocument"
    participant Storage as "TinyDB Storage"
    
    Client->>Document: _save(data)
    activate Document
    Document->>Document: Acquire Lock
    Document->>Storage: Update JSON document
    Storage-->>Document: Confirm save
    Document->>Document: Release Lock
    Document-->>Client: Operation result
    deactivate Document
    
    Client->>Document: _get(key)
    activate Document
    Document->>Document: Acquire Lock
    Document->>Storage: Retrieve document
    Storage-->>Document: Return document
    Document->>Document: Extract requested data
    Document->>Document: Release Lock
    Document-->>Client: Requested data
    deactivate Document
```

Each database operation is made thread-safe through the use of a threading lock, ensuring data integrity when multiple operations occur concurrently.

Sources: [shortGPT/database/db_document.py:46-99]()

## Integration With Other Systems

The database system integrates with several other components of ShortGPT:

```mermaid
graph TD
    subgraph "ShortGPT Components"
        ContentEngines["Content Engines"]
        AssetManagement["Asset Management"]
        UIComponents["UI Components"]
    end
    
    subgraph "Database System"
        ContentDB["ContentDatabase"]
        ApiKeyDB["ApiKeyManager"]
        AssetDB["AssetDatabase"]
    end
    
    ContentEngines --> ContentDB: "store/retrieve content data"
    AssetManagement --> AssetDB: "manage asset metadata"
    UIComponents --> ApiKeyDB: "configure API keys"
    UIComponents --> ContentDB: "save/load content"
    
    subgraph "External Services"
        OpenAI["OpenAI/GPT"]
        ElevenLabs["ElevenLabs"]
        Pexels["Pexels API"]
        Gemini["Gemini API"]
    end
    
    ApiKeyDB -.-> OpenAI: "provides authentication"
    ApiKeyDB -.-> ElevenLabs: "provides authentication"
    ApiKeyDB -.-> Pexels: "provides authentication"
    ApiKeyDB -.-> Gemini: "provides authentication"
```

Sources: [shortGPT/config/api_db.py:6-11](), [setup.py:25-42]()

## Best Practices

When working with the database system in ShortGPT, follow these guidelines:

1. **Use existing interfaces**: Interact with the database through the provided classes (`TinyMongoDocument`, `ContentDatabase`, `ApiKeyManager`) rather than direct database access.

2. **Thread safety**: The database operations are designed to be thread-safe. Avoid implementing your own database access without proper synchronization.

3. **Document ID management**: Content documents use UUID-based IDs. Don't create custom IDs for content documents.

4. **API key handling**: Use the `ApiKeyManager` class for all API key operations to benefit from both database and environment variable fallback.

5. **Error handling**: Check for document existence before performing operations, and handle exceptions that might arise from database operations.

Sources: [shortGPT/database/db_document.py:46-60](), [shortGPT/database/content_database.py:9-25](), [shortGPT/config/api_db.py:13-37]()

## Environment Variables Integration

The database system integrates with environment variables through the dotenv package:

```python
from dotenv import load_dotenv
load_dotenv('./.env')
```

This allows API keys to be stored in a `.env` file as an alternative to the database, providing flexibility in deployment scenarios.

Sources: [shortGPT/config/api_db.py:3-5]()

## Related Systems

For information about asset management, which also uses the database system, see [Asset Management](#4).

For details on API key configuration, which interfaces with the API key database, see [API Key Management](#8).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sidebars.js](docs/sidebars.js)
- [runShortGPTColab.py](runShortGPTColab.py)
- [shortGPT/editing_framework/editing_steps/show_watermark.json](shortGPT/editing_framework/editing_steps/show_watermark.json)
- [shortGPT/editing_framework/flows/build_reddit_image.json](shortGPT/editing_framework/flows/build_reddit_image.json)

</details>



This guide is designed for developers who want to extend or modify the ShortGPT framework. It covers the system architecture, development environment setup, component explanations, and contribution workflows. For installation instructions, see [Installation Guide](#1.1), and for basic usage, refer to the [Quick Start Guide](#1.2).

## System Architecture Overview

ShortGPT is built around a modular, extensible architecture that separates concerns into distinct components. The following diagram illustrates the high-level architecture and key code entities:

```mermaid
graph TD
    subgraph "User Interface Layer"
        gradioUI["ShortGptUI"]
    end
    
    subgraph "Engine Layer"
        abstractEngine["AbstractContentEngine"]
        shortEngine["ContentShortEngine"]
        videoEngine["ContentVideoEngine"]
        translationEngine["ContentTranslationEngine"]
        redditEngine["RedditShortEngine"]
        factsEngine["FactsShortEngine"]
        
        abstractEngine --> shortEngine
        abstractEngine --> videoEngine
        abstractEngine --> translationEngine
        shortEngine --> redditEngine
        shortEngine --> factsEngine
    end
    
    subgraph "Service Layer"
        editingFramework["CoreEditingEngine"]
        assetDB["AssetDatabase"]
        voiceModules["AbstractVoiceModule"]
        gptSystem["LLM Integration"]
    end
    
    gradioUI --> abstractEngine
    shortEngine --> editingFramework
    shortEngine --> assetDB
    shortEngine --> voiceModules
    shortEngine --> gptSystem
    videoEngine --> editingFramework
    videoEngine --> assetDB
    videoEngine --> voiceModules
    videoEngine --> gptSystem
    translationEngine --> editingFramework
    translationEngine --> voiceModules
```

Sources: [README.md:46-47]()

## Development Environment Setup

### Local Development

To set up a local development environment for ShortGPT:

1. Clone the repository:
```bash
git clone https://github.com/RayVentura/ShortGPT.git
cd ShortGPT
```

2. Install the dependencies:
```bash
pip install -r requirements.txt
```

3. Configure API keys by creating a `.env` file in the root directory

4. Run the application:
```bash
python runShortGPT.py
```

### Docker Development Environment

For a containerized development environment:

```bash
docker build -t short_gpt_docker:latest .
docker run -p 31415:31415 --env-file .env short_gpt_docker:latest
```

Sources: [README.md:71-83]()

## Core Component Architecture

The ShortGPT framework consists of several interconnected components. Understanding these components is essential for extending the system.

### Content Engine Hierarchy

The content engines form the backbone of ShortGPT, orchestrating the entire content creation process:

```mermaid
classDiagram
    class AbstractContentEngine {
        +create_content()
        +generate_script()
        +generate_voice()
        +collect_assets()
        +edit_content()
    }
    
    class ContentShortEngine {
        +create_short()
        +export_assets()
    }
    
    class ContentVideoEngine {
        +create_video()
        +export_assets()
    }
    
    class ContentTranslationEngine {
        +translate_video()
        +dub_video()
    }
    
    class RedditShortEngine {
        +generate_reddit_script()
    }
    
    class FactsShortEngine {
        +generate_facts_script()
    }
    
    AbstractContentEngine <|-- ContentShortEngine
    AbstractContentEngine <|-- ContentVideoEngine
    AbstractContentEngine <|-- ContentTranslationEngine
    ContentShortEngine <|-- RedditShortEngine
    ContentShortEngine <|-- FactsShortEngine
```

Sources: [README.md:89-101]()

Each content engine extends the base `AbstractContentEngine` class and implements specialized functionality for different types of content:

- `ContentShortEngine`: Creates short-form content (TikTok/YouTube Shorts/Instagram Reels)
- `ContentVideoEngine`: Creates longer-form video content
- `ContentTranslationEngine`: Handles video translation and dubbing
- `RedditShortEngine`: Specifically for Reddit content shorts
- `FactsShortEngine`: Creates facts-based short videos

### Editing Framework

The editing framework provides a declarative, JSON-based approach to defining video editing operations:

```mermaid
graph TD
    subgraph "Editing Framework Structure"
        coreEngine["CoreEditingEngine"]
        editingSteps["Editing Steps (JSON)"]
        editingFlows["Editing Flows (JSON)"]
        
        coreEngine --> editingSteps
        coreEngine --> editingFlows
        
        editingSteps --> textStep["Text Steps"]
        editingSteps --> imageStep["Image Steps"]
        editingSteps --> videoStep["Video Steps"]
        editingSteps --> audioStep["Audio Steps"]
        
        editingFlows --> redditFlow["build_reddit_image.json"]
        editingFlows --> watermarkFlow["show_watermark.json"]
    end
```

Sources: [shortGPT/editing_framework/editing_steps/show_watermark.json:1-31](), [shortGPT/editing_framework/flows/build_reddit_image.json:1-98]()

The editing framework consists of:

1. **CoreEditingEngine**: The main class that interprets and executes editing instructions
2. **Editing Steps**: Individual operations like adding text, images, or videos
3. **Editing Flows**: Complete workflows that combine multiple steps

Example editing step (watermark):
```json
{
  "short_watermark": {
    "inputs": {
      "parameters": ["text"]
    },
    "type": "text",
    "z": 3,
    "parameters": {
      "text": null,
      "font_size": 100,
      "font": "fonts/LuckiestGuy-Regular.ttf",
      "color": "white",
      "stroke_width": 1,
      "stroke_color": "black",
      "method": "caption",
      "size": [900, 450]
    },
    "actions": [
      {
        "type": "screen_position",
        "param": {
          "pos": ["center", 0.7],
          "relative": true
        }
      }
    ]
  }
}
```

## Content Generation Pipeline

The following diagram illustrates the content generation pipeline in ShortGPT:

```mermaid
flowchart LR
    subgraph "Input"
        userPrompt["User Prompt/Description"]
        selectedAssets["Selected Assets"]
        voiceConfig["Voice Configuration"]
    end
    
    subgraph "Processing Pipeline"
        scriptGen["generate_script()"]
        voiceGen["generate_voice()"]
        assetCollection["collect_assets()"]
        editing["edit_content()"]
    end
    
    subgraph "Output"
        finalVideo["Final Video"]
        metadata["Content Metadata"]
    end
    
    userPrompt --> scriptGen
    scriptGen --> voiceGen
    voiceGen --> editing
    selectedAssets --> assetCollection
    assetCollection --> editing
    voiceConfig --> voiceGen
    editing --> finalVideo
    scriptGen --> metadata
```

Sources: [README.md:46-102]()

## Extending ShortGPT

### Creating a New Content Engine

To create a new content engine:

1. Create a new class that extends `AbstractContentEngine` or one of its subclasses
2. Implement the required methods:
   - `generate_script()`: Creates the content script
   - `generate_voice()`: Produces the audio narration
   - `collect_assets()`: Gathers necessary media
   - `edit_content()`: Assembles the final content
3. Register the new engine in the UI

### Adding Custom Editing Steps

To create custom editing steps:

1. Create a new JSON file in the editing steps directory
2. Define the step according to the schema format:
   - `type`: The type of element (text, image, video, audio)
   - `parameters`: Configuration for the element
   - `actions`: Operations to perform on the element
3. Reference the step in your editing flows

Example structure for a custom editing step:

```json
{
  "step_name": {
    "inputs": {
      "parameters": ["param1", "param2"]
    },
    "type": "element_type",
    "z": depth_level,
    "parameters": {
      "param1": value1,
      "param2": value2
    },
    "actions": [
      {
        "type": "action_type",
        "param": {
          "action_param": value
        }
      }
    ]
  }
}
```

### Adding a New Voice Module

To add a new voice module:

1. Create a class that extends `AbstractVoiceModule`
2. Implement the `generate_voice()` method to integrate with your TTS service
3. Register the module in the voice system

## Deployment Options

ShortGPT can be deployed in several ways:

### Local Deployment

Run the application locally:
```bash
python runShortGPT.py
```

### Docker Deployment

Deploy using Docker:
```bash
docker build -t short_gpt_docker:latest .
docker run -p 31415:31415 --env-file .env short_gpt_docker:latest
```

Sources: [README.md:79-83]()

### Google Colab Deployment

To run on Google Colab:
```python
from gui.gui_gradio import ShortGptUI

app = ShortGptUI(colab=True)
app.launch()
```

Sources: [runShortGPTColab.py:1-4]()

## Testing Your Extensions

When extending ShortGPT, test your changes thoroughly:

1. Unit test individual components
2. Integration test your changes with the overall system
3. Generate test content to verify end-to-end functionality

## Contribution Workflow

To contribute to ShortGPT:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
6. Respond to code review feedback

Sources: [README.md:124-131]()

## API Integration Architecture

The following diagram illustrates how ShortGPT integrates with external services:

```mermaid
graph TD
    subgraph "ShortGPT Core"
        contentEngines["Content Engines"]
        assetDB["AssetDatabase"]
        voiceModules["Voice Modules"]
        llmIntegration["LLM Integration"]
    end
    
    subgraph "External APIs"
        openaiAPI["OpenAI API"]
        elevenLabsAPI["ElevenLabs API"]
        edgeTTSAPI["EdgeTTS"]
        pexelsAPI["Pexels API"]
        bingAPI["Bing Image API"]
        youtubeAPI["YouTube API"]
    end
    
    llmIntegration --> openaiAPI
    voiceModules --> elevenLabsAPI
    voiceModules --> edgeTTSAPI
    assetDB --> pexelsAPI
    assetDB --> bingAPI
    assetDB --> youtubeAPI
```

Sources: [README.md:106-121]()

ShortGPT integrates with multiple external services:

| Service | Purpose | Key Required |
|---------|---------|--------------|
| OpenAI API | Script generation, LLM services | Yes |
| ElevenLabs | Premium voice synthesis | Yes |
| EdgeTTS | Free voice synthesis | No |
| Pexels API | Video footage sourcing | Yes |
| Bing Image | Image sourcing | Yes |
| YouTube API | Video source/upload | Optional |

## Conclusion

This development guide provides the technical foundation for extending and modifying ShortGPT. By understanding the architecture and components, you can create custom content engines, editing steps, and voice modules to enhance the system's capabilities.

For architecture-specific details, see [Architecture Overview](#10.1), and for deployment information, see [Deployment Options](#10.2).

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/sidebars.js](docs/sidebars.js)
- [shortGPT/editing_framework/editing_steps/show_watermark.json](shortGPT/editing_framework/editing_steps/show_watermark.json)
- [shortGPT/editing_framework/flows/build_reddit_image.json](shortGPT/editing_framework/flows/build_reddit_image.json)

</details>



This document provides a comprehensive technical overview of ShortGPT's system architecture, intended for developers who want to understand the codebase structure, component relationships, and key design patterns. For installation instructions, see [Installation Guide](#1.1), and for deployment options, see [Deployment Options](#10.2).

## 1. System Architecture Overview

ShortGPT is designed as a modular AI framework for automating video content creation with a focus on separation of concerns. The system follows a layered architecture that separates UI, business logic, and external service integration.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        UI["Gradio UI"]
    end

    subgraph "Content Engine Layer"
        ACE["AbstractContentEngine"]
        SCE["ContentShortEngine"]
        VCE["ContentVideoEngine"]
        CTE["ContentTranslationEngine"]
        RSE["RedditShortEngine"]
        FSE["FactsShortEngine"]

        ACE --> SCE
        ACE --> VCE
        ACE --> CTE
        SCE --> RSE
        SCE --> FSE
    end

    subgraph "Service Layer"
        EF["Editing Framework"]
        AM["Asset Management"]
        VM["Voice Modules"]
        LLMI["LLM Integration"]
    end

    subgraph "External Services"
        OAIG["OpenAI/Gemini API"]
        TTS["ElevenLabs/EdgeTTS"]
        MA["Media APIs (Pexels/Bing)"]
    end

    UI --> ACE
    ACE --> EF
    ACE --> AM
    ACE --> VM
    ACE --> LLMI
    LLMI --> OAIG
    VM --> TTS
    AM --> MA

    style ACE stroke-width:2px
    style EF stroke-width:2px
    style AM stroke-width:2px
    style LLMI stroke-width:2px
```

Sources: [README.md:87-102]()

## 2. Content Engine Architecture

At the core of ShortGPT is the engine-based architecture that orchestrates the content creation process. All content engines inherit from `AbstractContentEngine`, which defines the common interface and functionality.

```mermaid
classDiagram
    class AbstractContentEngine {
        +initialize()
        +generate_script()
        +voiceover_script()
        +prepare_background_assets()
        +edit_content()
        +render()
    }
    class ContentShortEngine {
        +scripts
        +background_music
        +generate_content()
    }
    class ContentVideoEngine {
        +content_type
        +source_background_videos
        +generate_content()
    }
    class ContentTranslationEngine {
        +source_language
        +target_language
        +translate_video()
    }
    class RedditShortEngine {
        +subreddit
        +reddit_metadata
    }
    class FactsShortEngine {
        +topic
        +facts_count
    }
    
    AbstractContentEngine <|-- ContentShortEngine
    AbstractContentEngine <|-- ContentVideoEngine
    AbstractContentEngine <|-- ContentTranslationEngine
    ContentShortEngine <|-- RedditShortEngine
    ContentShortEngine <|-- FactsShortEngine
```

Sources: [README.md:90-96]()

## 3. Content Generation Pipeline

The content generation pipeline follows a sequential flow of operations handled by different components:

```mermaid
flowchart LR
    UI["User Input"] --> SCG["Script Generation\n(LLM Integration)"]
    SCG --> VOS["Voice Generation\n(Voice Modules)"]
    VOS --> ASS["Asset Collection\n(Asset Management)"]
    ASS --> EDT["Video Editing\n(Editing Framework)"]
    EDT --> RND["Rendering\n(CoreEditingEngine)"]
    RND --> OUT["Final Output"]
    SCG --> META["Metadata Creation\n(LLM Integration)"]
    META --> OUT
```

Sources: [README.md:90-96](), [README.md:51-62]()

## 4. Editing Framework

The Editing Framework uses a declarative, JSON-based schema to define how videos should be assembled. This makes it easier for AI to understand and manipulate video editing operations.

```mermaid
flowchart TD
    subgraph "Editing Framework"
        EF["EditingFramework"]
        CEE["CoreEditingEngine"]
        EF --> CEE
        CEE --> JS["JSON Schema Processor"]
        JS --> ES["Editing Steps"]
        JS --> EF["Editing Flows"]
    end
    
    subgraph "Editing Schemas"
        ES --> VS["Visual Assets"]
        ES --> TS["Text Assets"]
        ES --> AS["Audio Assets"]
        EF --> CP["Composition Rules"]
    end
    
    CEE --> MP["MoviePy Integration"]
    MP --> VO["Final Video Output"]
```

Example of JSON editing schema structure:

```json
{
    "inputs": { "parameters": ["text"] },
    "type": "text",
    "parameters": {
        "text": null,
        "font_size": 100,
        "font": "fonts/LuckiestGuy-Regular.ttf"
    },
    "actions": [
        {
            "type": "screen_position",
            "param": { "pos": ["center", 0.7], "relative": true }
        }
    ]
}
```

Sources: [shortGPT/editing_framework/editing_steps/show_watermark.json:1-31](), [shortGPT/editing_framework/flows/build_reddit_image.json:1-98](), [README.md:97-101]()

## 5. External Service Integration

ShortGPT integrates with multiple external services to provide functionality:

```mermaid
flowchart LR
    subgraph "ShortGPT Core"
        LLMI["LLM Integration"]
        VM["Voice Modules"]
        AM["Asset Management"]
    end
    
    subgraph "External Services"
        LLMI --> OAI["OpenAI API"]
        LLMI --> GEM["Gemini API"]
        VM --> EL["ElevenLabs API"]
        VM --> ETTS["EdgeTTS API"]
        AM --> PEX["Pexels API"]
        AM --> BING["Bing Image API"]
        AM --> YT["YouTube API"]
    end
    
    AKM["API Key Manager"] --> OAI
    AKM --> EL
    AKM --> PEX
    AKM --> BING
```

Sources: [README.md:106-122]()

## 6. Asset Management System

The Asset Management system handles the storage, retrieval, and processing of media assets used in content creation:

```mermaid
flowchart TD
    subgraph "Asset Management"
        ADB["AssetDatabase"]
        ADB --> LAM["Local Asset Manager"]
        ADB --> RAM["Remote Asset Manager"]
    end
    
    subgraph "Asset Types"
        LAM --> IMG["Image Assets"]
        LAM --> VID["Video Assets"]
        LAM --> AUD["Audio Assets"]
        RAM --> PXVID["Pexels Videos"]
        RAM --> BIMG["Bing Images"]
        RAM --> YTASD["YouTube Assets"]
    end
    
    CE["Content Engines"] --> ADB
    EF["Editing Framework"] --> ADB
```

Sources: [README.md:59](), [README.md:118-120]()

## 7. Voice and Audio Processing

ShortGPT supports multiple voice synthesis options for generating voiceovers:

```mermaid
flowchart TD
    subgraph "Voice System"
        VM["Voice Module Interface"]
        VM --> ELVM["ElevenLabsVoiceModule"]
        VM --> ETVM["EdgeTTSVoiceModule"]
    end
    
    subgraph "Voice Capabilities"
        ELVM --> ELLS["Premium Voices"]
        ETVM --> ETTS["Free Voices"]
        ELLS --> ELLM["Limited Languages"]
        ETTS --> ETLM["Many Languages (30+)"]
    end
    
    CE["Content Engines"] --> VM
```

Sources: [README.md:55](), [README.md:114-116]()

## 8. User Interface Architecture

The UI is built using Gradio and organized into multiple tabs for different functionalities:

```mermaid
flowchart TD
    subgraph "ShortGPT UI"
        UI["Gradio Web Interface"]
        UI --> CAT["Content Automation Tab"]
        UI --> ALT["Asset Library Tab"]
        UI --> CFT["Configuration Tab"]
    end
    
    subgraph "Content Automation"
        CAT --> SHT["Short Automation"]
        CAT --> VID["Video Automation"]
        CAT --> TRN["Translation Automation"]
        SHT --> RED["Reddit Short"]
        SHT --> FCT["Facts Short"]
    end
    
    subgraph "Configuration"
        CFT --> AKC["API Key Configuration"]
        CFT --> PRC["Processing Settings"]
    end
```

Sources: [README.md:84-86](), [docs/sidebars.js:12-33]()

## 9. Data Flow Architecture

The following diagram illustrates how data flows through the system during content creation:

```mermaid
sequenceDiagram
    participant User
    participant UI as Gradio UI
    participant CE as Content Engine
    participant LLM as LLM Integration
    participant VM as Voice Module
    participant AM as Asset Management
    participant EF as Editing Framework
    
    User->>UI: Input content parameters
    UI->>CE: Create content request
    CE->>LLM: Generate script
    LLM-->>CE: Return script
    CE->>VM: Generate voiceover
    VM-->>CE: Return audio file
    CE->>AM: Request assets
    AM-->>CE: Return asset references
    CE->>EF: Compile editing schema
    EF->>EF: Process editing steps
    EF-->>CE: Return rendered video
    CE-->>UI: Return completed content
    UI-->>User: Display result
```

Sources: [README.md:46-47]()

## 10. Extensibility Architecture

ShortGPT is designed to be extensible through several mechanisms:

```mermaid
flowchart TD
    subgraph "Extension Points"
        ACE["AbstractContentEngine"]
        ACE --> NCE["New Custom Engines"]
        
        VM["Voice Module Interface"]
        VM --> NVM["New Voice Modules"]
        
        AM["Asset Manager"]
        AM --> NAM["New Asset Sources"]
        
        EF["Editing Framework"]
        EF --> NES["Custom Editing Steps"]
        EF --> NEF["Custom Editing Flows"]
    end
```

Sources: [README.md:124-126]()

## 11. Key Technical Components

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Content Engines | Orchestrate the content generation process | AbstractContentEngine, ContentShortEngine, ContentVideoEngine, ContentTranslationEngine |
| Editing Framework | Handles video assembly and rendering | CoreEditingEngine, editing_steps/*.json, flows/*.json |
| Asset Management | Manages media resources | AssetDatabase |
| Voice Modules | Text-to-speech integration | EdgeTTSVoiceModule, ElevenLabsVoiceModule |
| LLM Integration | AI content generation | llm_completion functions |
| User Interface | Web-based UI for the system | runShortGPT.py, ui_components/* |
| API Key Management | Manages external service credentials | api_key_manager.py |

Sources: [README.md:46-62](), [README.md:106-122]()

## 12. Development Considerations

When developing for ShortGPT, consider these architectural guidelines:

1. **Content Engines follow inheritance patterns** - New engines should extend existing base classes
2. **Editing is schema-based** - Editing logic is defined declaratively in JSON
3. **External services are abstracted** - Service integrations should be implemented behind interfaces
4. **Asset management is centralized** - All media should flow through the AssetDatabase
5. **Configuration is separated from logic** - API keys and settings are managed independently

Sources: [README.md:124-126]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README-Docker.md](README-Docker.md)
- [gui/gui_gradio.py](gui/gui_gradio.py)
- [installation-notes.md](installation-notes.md)
- [runShortGPTColab.py](runShortGPTColab.py)

</details>



This document details the technical deployment options available for ShortGPT. It covers Docker deployment (recommended approach), Google Colab deployment (for users without Docker access), and manual installation procedures. For information about the system architecture, see [Architecture Overview](#10.1).

## Deployment Methods Overview

ShortGPT supports three distinct deployment methods, each with specific technical requirements and trade-offs:

```mermaid
flowchart TD
    subgraph "DeploymentOptions"
        DockerDeploy["Docker Deployment"]
        ColabDeploy["Colab Deployment"]
        ManualDeploy["Manual Installation"]
    end
    
    subgraph "Requirements"
        DockerReq["Docker Requirements:
        - Docker installed
        - .env with API keys
        - Port 31415 available"]
        
        ColabReq["Colab Requirements:
        - Google account
        - runShortGPTColab.py
        - API keys configured"]
        
        ManualReq["Manual Requirements:
        - Python 3.10.3
        - FFmpeg 4.2.3
        - Linux/Debian environment
        - API dependencies"]
    end
    
    DockerDeploy --> DockerReq
    ColabDeploy --> ColabReq
    ManualDeploy --> ManualReq
```

Sources: [installation-notes.md:1-5](), [README-Docker.md:1-2](), [runShortGPTColab.py:1-4]()

## Docker Deployment

### Docker Configuration

The ShortGPT Docker configuration is defined in the `Dockerfile` with the following specifications:

- Base image: `python:3.10-slim-bullseye`
- System dependencies: FFmpeg via apt-get
- Python dependencies: Installed from requirements.txt
- Working directory: `/app`
- Exposed port: `31415`
- Entry point: `python -u ./runShortGPT.py`

### Deployment Process

1. Create an environment file (`.env`) with required API keys:

```bash
GEMINI_API_KEY=put_your_gemini_api_key_here
OPENAI_API_KEY=sk-_put_your_openai_api_key_here
ELEVENLABS_API_KEY=put_your_eleven_labs_api_key_here
PEXELS_API_KEY=put_your_pexels_api_key_here
```

2. Build the Docker image:

```bash
docker build -t short_gpt_docker:latest .
```

3. Run the container with environment variables:

```bash
docker run -p 31415:31415 --env-file .env short_gpt_docker:latest
```

4. Access the ShortGPT UI at `http://localhost:31415`

You can also export the Docker image for distribution:

```bash
docker save short_gpt_docker > short_gpt_docker.tar
```

```mermaid
flowchart TD
    DockerBuild["docker build\nDockerfile"]-->|"creates"| DockerImage["Docker Image:\nshort_gpt_docker:latest"]
    DockerImage-->|"docker run"| RunningContainer["Container:\nShortGPT Runtime"]
    EnvFile[".env file\nAPI Keys"]-->|"--env-file"| RunningContainer
    RunningContainer-->|"executes"| EntryPoint["Entry Point:\nrunShortGPT.py"]
    EntryPoint-->|"initializes"| ShortGptUI["ShortGptUI\n(gui_gradio.py)"]
    ShortGptUI-->|"creates"| GradioInterface["Gradio Interface\nserver_port=31415"]
    GradioInterface-->|"exposes"| WebUI["Web UI:\nhttp://localhost:31415"]
```

Sources: [Dockerfile:1-27](), [README-Docker.md:3-18](), [installation-notes.md:8-22]()

## Google Colab Deployment

ShortGPT can be deployed in Google Colab for users who cannot use Docker. This method leverages a specialized launch script and Colab-specific UI configuration.

### Implementation Details

The Colab deployment uses:

- `runShortGPTColab.py`: Special launcher script that enables Colab mode
- `ShortGptUI(colab=True)`: Constructor flag that modifies UI behavior
- Gradio's sharing feature: Enabled by `share=True` parameter in `launch()`

The key code that enables Colab integration:

1. In `runShortGPTColab.py`:
```python
from gui.gui_gradio import ShortGptUI
app = ShortGptUI(colab=True)
app.launch()
```

2. In `gui/gui_gradio.py`, the `launch()` method uses the `colab` flag:
```python
shortGptUI.queue().launch(server_port=31415, height=1000, 
                          allowed_paths=["public/","videos/","fonts/"], 
                          share=self.colab, server_name="0.0.0.0")
```

```mermaid
flowchart TD
    ColabNotebook["Google Colab\nNotebook"]-->|"executes"| RunScript["runShortGPTColab.py"]
    RunScript-->|"creates"| ShortGptUIColab["ShortGptUI(colab=True)"]
    ShortGptUIColab-->|"initializes UI"| GradioBlocks["Gradio Blocks Interface"]
    ShortGptUIColab-->|"launch(share=True)"| SharedURL["Public Shared URL"]
    SharedURL-->|"accessible via"| Browser["Browser"]
    
    GradioBlocks-->|"consists of"| UiComponents["UI Components:\n- ContentAutomationUI\n- AssetLibrary\n- ConfigUI"]
```

Sources: [runShortGPTColab.py:1-4](), [gui/gui_gradio.py:14-16](), [gui/gui_gradio.py:31-37]()

## Manual Installation

For users requiring direct system installation, ShortGPT provides a manual installation path. This method is more complex but offers full control over the environment.

### System Requirements

- **Operating System**: Linux (Debian 11 x64 recommended)
- **Python**: Version 3.10.3 specifically
- **FFmpeg**: Version 4.2.3 specifically
- **Python Packages**: All dependencies in requirements.txt
- **Library Dependencies**: Various system libraries for media processing

### Installation Process Overview

The manual installation involves multiple technical steps:

1. **OS Dependencies**: Installing system libraries and build tools
   ```bash
   sudo apt update && sudo apt upgrade
   sudo apt install wget git libltdl-dev libjpeg-dev libpng-dev libtiff-dev libgif-dev libfreetype6-dev liblcms2-dev libxml2-dev wget build-essential libncursesw5-dev libssl-dev libsqlite3-dev tk-dev libgdbm-dev libc6-dev libbz2-dev libffi-dev zlib1g-dev
   ```

2. **Python 3.10.3 Installation**: Building from source
   ```bash
   wget https://www.python.org/ftp/python/3.10.3/Python-3.10.3.tgz
   tar xzf Python-3.10.3.tgz
   cd Python-3.10.3
   ./configure --enable-optimizations
   make install
   ```

3. **FFmpeg 4.2.3 Installation**: Building with specific features

4. **Python Dependencies**: Installing required packages
   ```bash
   pip3.10 install -r requirements.txt
   pip3.10 install -U openai-whisper
   ```

5. **Launching the Application**:
   ```bash
   python3.10 ./runShortGPT.py
   ```

```mermaid
flowchart TD
    OSPrep["OS Preparation\nDebian 11 x64"]-->|"apt install"| SystemDeps["System Dependencies"]
    SystemDeps-->|"build from source"| PythonInstall["Python 3.10.3\nInstallation"]
    SystemDeps-->|"build from source"| FFmpegInstall["FFmpeg 4.2.3\nInstallation"]
    PythonInstall-->|"pip3.10 install"| PythonDeps["Python Dependencies\nfrom requirements.txt"]
    FFmpegInstall-->LibraryPath["Set Library Path\nLD_LIBRARY_PATH"]
    PythonDeps-->APIKeys["Configure API Keys"]
    LibraryPath-->RunApp["Run Application\npython3.10 ./runShortGPT.py"]
    APIKeys-->RunApp
```

Sources: [installation-notes.md:31-130]()

## Technical Comparison of Deployment Methods

| Aspect | Docker Deployment | Google Colab | Manual Installation |
|--------|-------------------|--------------|---------------------|
| **Implementation File** | `Dockerfile` | `runShortGPTColab.py` | `installation-notes.md` |
| **Python Version** | 3.10 (Debian) | Google-provided | 3.10.3 (custom) |
| **FFmpeg Version** | Debian repo version | Google-provided | 4.2.3 (custom build) |
| **UI Server** | Local port 31415 | Shared Gradio URL | Local port 31415 |
| **Environment** | Containerized | Cloud-based | Native system |
| **API Configuration** | Environment variables | Set in notebook | System/script variables |
| **Persistence** | Container lifetime | Colab session | System installation |
| **Resource Constraints** | Container limits | Colab VM limits | System hardware |
| **Setup Complexity** | Low (Docker required) | Very Low | High |

Sources: [Dockerfile:1-27](), [README-Docker.md:1-22](), [installation-notes.md:4-130](), [runShortGPTColab.py:1-4](), [gui/gui_gradio.py:10-37]()

## Deployment and Runtime Architecture

The following diagram illustrates how the different deployment methods interface with the ShortGPT component architecture:

```mermaid
flowchart TD
    subgraph "DeploymentMethods"
        Docker["Docker Container\nrunShortGPT.py"]
        Colab["Colab Environment\nrunShortGPTColab.py"]
        Manual["Manual Installation\nrunShortGPT.py"]
    end
    
    subgraph "CoreShortGPTComponents"
        ShortGptUI["ShortGptUI\n(gui_gradio.py)"]
        ContentAutomationUI["GradioContentAutomationUI"]
        AssetLibraryUI["AssetLibrary"]
        ConfigUI["ConfigUI"]
        ContentEngines["Content Engines\n(AbstractContentEngine)"]
        EditingFramework["Editing Framework\n(CoreEditingEngine)"]
        AssetSystem["Asset Management\n(AssetDatabase)"]
        VoiceSystem["Voice Modules\n(ElevenLabs/EdgeTTS)"]
    end
    
    subgraph "ExternalServices"
        LLMAPI["LLM API\n(OpenAI/Gemini)"]
        VoiceAPI["Voice APIs"]
        MediaAPI["Media APIs\n(Pexels)"]
    end
    
    Docker --> ShortGptUI
    Colab --> ShortGptUI
    Manual --> ShortGptUI
    
    ShortGptUI --> ContentAutomationUI
    ShortGptUI --> AssetLibraryUI
    ShortGptUI --> ConfigUI
    
    ContentAutomationUI --> ContentEngines
    ContentEngines --> EditingFramework
    ContentEngines --> AssetSystem
    ContentEngines --> VoiceSystem
    
    AssetSystem --> MediaAPI
    VoiceSystem --> VoiceAPI
    ContentEngines --> LLMAPI
```

Sources: [Dockerfile:1-27](), [gui/gui_gradio.py:10-37](), [runShortGPTColab.py:1-4]()