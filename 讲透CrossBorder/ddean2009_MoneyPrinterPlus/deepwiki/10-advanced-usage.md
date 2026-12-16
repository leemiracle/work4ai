<!-- source: DeepWiki mcp.deepwiki.com · repo ddean2009/MoneyPrinterPlus · page 10 Advanced Usage · fetched 2026-11-17 -->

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