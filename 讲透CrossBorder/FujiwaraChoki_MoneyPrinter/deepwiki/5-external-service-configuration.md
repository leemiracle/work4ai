<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinter · page 5 External Service Configuration · fetched 2026-11-17 -->

# External Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [EnvironmentVariables.md](EnvironmentVariables.md)

</details>



This document explains how to configure and utilize the external services required and optionally used by the MoneyPrinter system. MoneyPrinter relies on several third-party APIs and tools to generate YouTube Shorts, each requiring specific credentials or binary paths to function properly.

## Overview of External Service Dependencies

MoneyPrinter integrates with multiple external services to perform various functions in the video generation pipeline. These services are divided into required and optional categories.

```mermaid
flowchart TD
    subgraph "MoneyPrinter System"
        Core["MoneyPrinter Core"]
    end

    subgraph "Required Services"
        TikTok["TikTok Voice API"]
        Pexels["Pexels API"]
        ImageMagick["ImageMagick Binary"]
    end

    subgraph "Optional Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        AssemblyAI["AssemblyAI API"]
        YouTube["YouTube API"]
    end

    Core -->|"Text-to-Speech"| TikTok
    Core -->|"Stock Video Search"| Pexels
    Core -->|"Image Processing"| ImageMagick
    
    Core -.->|"Script Generation (Optional)"| OpenAI
    Core -.->|"Script Generation (Optional)"| Gemini
    Core -.->|"Subtitle Generation (Optional)"| AssemblyAI
    Core -.->|"Video Upload (Optional)"| YouTube
```

Sources: [.env.example:3-18](), [EnvironmentVariables.md:3-19]()

## Required External Services

### TikTok Voice API

The TikTok Voice API is used to generate text-to-speech audio for video narration. This service requires a valid TikTok session ID.

#### Configuration Steps:

1. Log in to your TikTok account in a web browser
2. Open browser developer tools (F12 or right-click > Inspect)
3. Navigate to the Application/Storage tab
4. Find Cookies for the TikTok domain
5. Copy the value of the `sessionid` cookie
6. Set this value as the `TIKTOK_SESSION_ID` environment variable

Sources: [.env.example:6-8](), [EnvironmentVariables.md:5]()

### ImageMagick

ImageMagick is used for image processing operations during video creation. You need to provide the path to the ImageMagick binary.

#### Configuration Steps:

1. Download ImageMagick from the [official website](https://imagemagick.org/script/download.php)
2. Install ImageMagick on your system
3. Locate the ImageMagick binary file path (e.g., `C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe`)
4. Set this path as the `IMAGEMAGICK_BINARY` environment variable

Sources: [.env.example:10-12](), [EnvironmentVariables.md:7]()

### Pexels API

The Pexels API is used to search for and download stock videos that match the generated script keywords.

#### Configuration Steps:

1. Visit [Pexels API](https://www.pexels.com/api/) and register for an account
2. Apply for an API key
3. Once approved, copy your API key
4. Set this key as the `PEXELS_API_KEY` environment variable

Sources: [.env.example:14-16](), [EnvironmentVariables.md:9]()

## Optional External Services

### OpenAI API

The OpenAI API can be used for script generation using models like GPT-4. Without this API key, the system will fall back to using the G4F library or other available models.

#### Configuration Steps:

1. Visit [OpenAI API](https://platform.openai.com/api-keys) and create an account
2. Generate a new API key
3. Set this key as the `OPENAI_API_KEY` environment variable

Sources: [.env.example:21-23](), [EnvironmentVariables.md:13]()

### Google Gemini API

The Google Gemini API provides an alternative AI model for script generation.

#### Configuration Steps:

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Generate a new API key
3. Set this key as the `GOOGLE_API_KEY` environment variable

Sources: [.env.example:29-31](), [EnvironmentVariables.md:15]()

### AssemblyAI API

AssemblyAI can be used for more accurate subtitle generation. Without this API key, the system will generate subtitles based on the script text.

#### Configuration Steps:

1. Sign up at [AssemblyAI](https://www.assemblyai.com/)
2. Obtain your API key from the dashboard
3. Set this key as the `ASSEMBLY_AI_API_KEY` environment variable

Sources: [.env.example:25-27](), [EnvironmentVariables.md:17]()

## Environment Variables Setup

MoneyPrinter uses environment variables to securely store API keys and configuration values. These can be set in a `.env` file in the root directory of the project.

```mermaid
graph TD
    subgraph "Configuration Flow"
        Start["Start Setup"] --> EnvFile[".env File Creation"]
        EnvFile --> RequiredKeys["Add Required API Keys<br>TIKTOK_SESSION_ID<br>IMAGEMAGICK_BINARY<br>PEXELS_API_KEY"]
        RequiredKeys --> OptionalKeys["Add Optional API Keys<br>OPENAI_API_KEY<br>GOOGLE_API_KEY<br>ASSEMBLY_AI_API_KEY"]
        OptionalKeys --> Verify["Verify Configuration"]
        Verify --> Done["Setup Complete"]
    end
```

### Example .env File

Create a `.env` file in the root directory with the following structure:

```
TIKTOK_SESSION_ID="your_tiktok_session_id"
IMAGEMAGICK_BINARY="path/to/imagemagick/binary"
PEXELS_API_KEY="your_pexels_api_key"

# Optional keys
OPENAI_API_KEY="your_openai_api_key"
ASSEMBLY_AI_API_KEY="your_assemblyai_api_key"
GOOGLE_API_KEY="your_google_api_key"
```

Sources: [.env.example:1-33]()

## Service Integration Within MoneyPrinter

The following diagram illustrates how each external service integrates with specific components of the MoneyPrinter system:

```mermaid
flowchart TD
    subgraph "MoneyPrinter Components"
        ScriptGen["gpt.py<br>(Script Generation)"]
        VideoSearch["search.py<br>(Stock Video Search)"]
        TTS["tiktokvoice.py<br>(Text-to-Speech)"]
        VideoProcss["video.py<br>(Video Processing)"]
        SubGen["Subtitle Generation"]
    end

    subgraph "External Services"
        OpenAI["OpenAI API"]
        Gemini["Google Gemini API"]
        G4F["G4F Library"]
        Pexels["Pexels API"]
        TikTokAPI["TikTok Voice API"]
        IMagick["ImageMagick"]
        AssemblyAI["AssemblyAI API"]
    end

    ScriptGen -->|"Uses with OPENAI_API_KEY"| OpenAI
    ScriptGen -->|"Uses with GOOGLE_API_KEY"| Gemini
    ScriptGen -->|"Fallback without API keys"| G4F
    
    VideoSearch -->|"Uses with PEXELS_API_KEY"| Pexels
    
    TTS -->|"Uses with TIKTOK_SESSION_ID"| TikTokAPI
    
    VideoProcss -->|"Uses with IMAGEMAGICK_BINARY"| IMagick
    
    SubGen -->|"Uses with ASSEMBLY_AI_API_KEY"| AssemblyAI
    SubGen -->|"Fallback without API key"| ScriptGen
```

Sources: [.env.example:3-31](), [EnvironmentVariables.md:3-17]()

## Service Authentication Methods

The following table summarizes how MoneyPrinter authenticates with each external service:

| Service | Authentication Method | Environment Variable | Required? |
|---------|------------------------|---------------------|-----------|
| TikTok Voice API | Session Cookie | `TIKTOK_SESSION_ID` | Yes |
| Pexels API | API Key | `PEXELS_API_KEY` | Yes |
| ImageMagick | Binary Path | `IMAGEMAGICK_BINARY` | Yes |
| OpenAI API | API Key | `OPENAI_API_KEY` | No |
| Google Gemini API | API Key | `GOOGLE_API_KEY` | No |
| AssemblyAI API | API Key | `ASSEMBLY_AI_API_KEY` | No |

Sources: [.env.example:3-31](), [EnvironmentVariables.md:3-17]()

## Troubleshooting Service Connections

If you encounter issues with external services, try these troubleshooting steps:

1. **Verify API key validity**: Ensure all provided API keys are current and properly formatted
2. **Check TikTok session ID**: TikTok session IDs expire periodically, requiring you to obtain a new one
3. **Verify ImageMagick path**: Ensure the binary path is correctly specified and the software is properly installed
4. **API quotas and limits**: Check if you've exceeded the rate limits or quotas for any of the APIs
5. **Network connectivity**: Ensure your system can connect to external APIs without firewall or proxy restrictions

If an optional service fails, MoneyPrinter will typically fall back to alternative methods or skip the optional feature.

---

