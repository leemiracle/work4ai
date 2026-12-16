<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-MCP-JS · page 5 Tools Reference · fetched 2026-12-14 -->

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/mcp-rest-server.ts](src/mcp-rest-server.ts)
- [src/mcp-server.ts](src/mcp-server.ts)

</details>



## Purpose and Scope

This document provides comprehensive documentation of all tools available in the MiniMax MCP JS library. These tools enable MCP clients (like Claude Desktop and Cursor) to interface with MiniMax's media generation capabilities, including text-to-speech, image generation, video generation, and voice cloning.

For information about the API layer that powers these tools, see [API Layer](#4). For integration with MCP clients, see [Integration with MCP Clients](#6).

## Tools Overview

MiniMax MCP JS exposes a set of powerful media generation tools through the Model Context Protocol (MCP). These tools serve as the interface between MCP clients and the MiniMax API services.

```mermaid
flowchart TD
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor"]
        OtherClients["Other MCP Clients"]
    end
    
    Claude -->|"Uses"| MCPTools
    Cursor -->|"Uses"| MCPTools
    OtherClients -->|"Uses"| MCPTools
    
    subgraph "MiniMax MCP JS"
        MCPTools["MCP Tools"]
        MCPTools -->|"Contains"| TextToAudio["text_to_audio"]
        MCPTools -->|"Contains"| ListVoices["list_voices"]
        MCPTools -->|"Contains"| PlayAudio["play_audio"]
        MCPTools -->|"Contains"| TextToImage["text_to_image"]
        MCPTools -->|"Contains"| GenerateVideo["generate_video"]
        MCPTools -->|"Contains"| VoiceClone["voice_clone"]
        MCPTools -->|"Contains"| ImageToVideo["image_to_video"]
    end
    
    TextToAudio -->|"Uses"| TTSAPI["TTSAPI"]
    ListVoices -->|"Uses"| VoiceAPI["VoiceAPI"]
    TextToImage -->|"Uses"| ImageAPI["ImageAPI"]
    GenerateVideo -->|"Uses"| VideoAPI["VideoAPI"]
    VoiceClone -->|"Uses"| VoiceCloneAPI["VoiceCloneAPI"]
    ImageToVideo -->|"Uses"| VideoAPI["VideoAPI"]
    
    subgraph "MiniMax API"
        TTSAPI
        VoiceAPI
        ImageAPI
        VideoAPI
        VoiceCloneAPI
    end
```

Sources: [src/mcp-server.ts:46-85](), [src/mcp-rest-server.ts:196-286](), [README.md:257-316]()

## Tool Registration and Implementation

Tools are registered in the MCP server and exposed through different transport modes (STDIO, REST, SSE). Each tool has a name, description, parameter schema, and implementation function.

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cursor)"
    participant Server as "MCP Server (MCPServer/MCPRestServer)"
    participant API as "API Layer (MiniMaxAPI/TTSAPI/etc.)"
    participant External as "MiniMax External API"
    
    Client->>Server: Call Tool Request
    Note over Server: Extract parameters and validate
    Server->>API: Forward to appropriate API service
    API->>External: Make HTTP request
    External->>API: Return response
    
    alt Resource Mode: URL
        API->>Server: Return URL directly
        Server->>Client: Return URL
    else Resource Mode: Local
        API->>Server: Download and save file locally
        Server->>Client: Return local file path
    end
```

Sources: [src/mcp-server.ts:97-108](), [src/mcp-rest-server.ts:196-286]()

## Available Tools

The following tools are available for use:

### text_to_audio

Converts text to speech audio using MiniMax's TTS service.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| text | string | Yes | - | Text to convert to audio |
| model | string | No | speech-02-hd | Model version to use |
| voiceId | string | No | male-qn-qingse | Voice ID to use |
| speed | number | No | 1.0 | Speech speed (0.5-2.0) |
| vol | number | No | 1.0 | Volume (0.1-10.0) |
| pitch | number | No | 0 | Pitch (-12 to 12) |
| emotion | string | No | happy | Emotion (happy, sad, angry, fearful, disgusted, surprised, neutral) |
| format | string | No | mp3 | Audio format (mp3, pcm, flac, wav) |
| sampleRate | number | No | 32000 | Sample rate in Hz (8000, 16000, 22050, 24000, 32000, 44100) |
| bitrate | number | No | 128000 | Bitrate in bps (64000-320000) |
| channel | number | No | 1 | Audio channels (1 or 2) |
| languageBoost | string | No | auto | Language boost setting |
| latexRead | boolean | No | false | Enable LaTeX formula reading |
| pronunciationDict | object | No | - | Pronunciation dictionary |
| stream | boolean | No | false | Enable streaming output |
| subtitleEnable | boolean | No | false | Enable subtitle generation |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns a URL to the generated audio file
- In Local mode: Returns a local file path where the audio is saved

Sources: [src/mcp-server.ts:114-237](), [src/mcp-rest-server.ts:205-220](), [README.md:260-283]()

### list_voices

Lists all available voices for text-to-speech.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| voiceType | string | No | all | Type of voices to list. Options: all, system, voice_cloning |

#### Response

Returns a list of available voices separated into system voices and cloned voices.

Sources: [src/mcp-server.ts:242-278](), [src/mcp-rest-server.ts:223-228]()

### play_audio

Plays an audio file. This is primarily used in local environments.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| inputFilePath | string | Yes | - | Path to the audio file to play |
| isUrl | boolean | No | false | Whether the audio file is a URL |

#### Response

Returns a message indicating the audio is playing.

Sources: [src/mcp-server.ts:283-316](), [src/mcp-rest-server.ts:230-235]()

### text_to_image

Generates images based on text prompts.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| prompt | string | Yes | - | Text prompt for image generation |
| model | string | No | image-01 | Model to use |
| aspectRatio | string | No | 1:1 | Aspect ratio (1:1, 16:9, 4:3, 3:2, 2:3, 3:4, 9:16, 21:9) |
| n | number | No | 1 | Number of images to generate (1-9) |
| promptOptimizer | boolean | No | true | Whether to optimize the prompt |
| subjectReference | string | No | - | Path to local image file or URL for character reference |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns URLs to the generated images
- In Local mode: Returns local file paths where the images are saved

Sources: [src/mcp-server.ts:322-385](), [src/mcp-rest-server.ts:238-248](), [README.md:285-300]()

### generate_video

Generates videos based on text prompts.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| prompt | string | Yes | - | Text prompt for video generation |
| model | string | No | T2V-01 | Model to use (T2V-01, T2V-01-Director, I2V-01, I2V-01-Director, I2V-01-live, S2V-01) |
| firstFrameImage | string | No | - | Path to first frame image (required for I2V models) |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns a URL to the generated video
- In Local mode: Returns a local file path where the video is saved

Sources: [src/mcp-server.ts:390-577](), [src/mcp-rest-server.ts:251-281](), [README.md:302-313]()

### voice_clone

Clones a voice from an audio file.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| audioFile | string | Yes | - | Path to audio file or URL |
| voiceId | string | Yes | - | Voice ID to use for cloning |
| text | string | No | - | Text for demo audio |
| outputDirectory | string | No | - | Directory to save the output file |
| isUrl | boolean | No | false | Whether the audio file is a URL |

#### Response

Returns information about the voice cloning process and any demo audio generated.

**Note:** Voice cloning requires real-name verification on the MiniMax platform for security and compliance purposes.

Sources: [src/mcp-server.ts:457-512](), [src/mcp-rest-server.ts:262-270](), [README.md:315-325]()

### image_to_video

Generates videos based on an initial image.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| prompt | string | Yes | - | Text prompt for video generation |
| firstFrameImage | string | Yes | - | Path to first frame image or URL |
| model | string | No | I2V-01 | Model to use (I2V-01, I2V-01-Director, I2V-01-live) |
| outputDirectory | string | No | - | Directory to save the output file |
| outputFile | string | No | - | Path to save the output file (auto-generated if not provided) |

#### Response

Based on the resource mode configuration:
- In URL mode: Returns a URL to the generated video
- In Local mode: Returns a local file path where the video is saved

Sources: [src/mcp-server.ts:517-577](), [src/mcp-rest-server.ts:273-281]()

## Tool Implementation Architecture

The following diagram shows how tools are implemented in the codebase:

```mermaid
classDiagram
    class MCPServer {
        -server: McpServer
        -config: Config
        -api: MiniMaxAPI
        -ttsApi: TTSAPI
        -imageApi: ImageAPI
        -videoApi: VideoAPI
        -voiceCloneApi: VoiceCloneAPI
        -voiceApi: VoiceAPI
        +registerTextToAudioTool()
        +registerListVoicesTool()
        +registerPlayAudioTool()
        +registerTextToImageTool()
        +registerGenerateVideoTool()
        +registerVoiceCloneTool()
        +registerImageToVideoTool()
    }
    
    class MCPRestServer {
        -server: Server
        -mcpServer: McpServer
        -config: Config
        -api: MiniMaxAPI
        -mediaService: MediaService
        +handleTextToAudio()
        +handleListVoices()
        +handlePlayAudio()
        +handleTextToImage()
        +handleGenerateVideo()
        +handleVoiceClone()
        +handleImageToVideo()
    }
    
    class MediaService {
        -api: MiniMaxAPI
        +generateSpeech()
        +listVoices()
        +generateImage()
        +generateVideo()
        +cloneVoice()
    }
    
    class MiniMaxAPI {
        -config: Config
        +makeRequest()
    }
    
    class TTSAPI {
        -api: MiniMaxAPI
        +generateSpeech()
    }
    
    class ImageAPI {
        -api: MiniMaxAPI
        +generateImage()
    }
    
    class VideoAPI {
        -api: MiniMaxAPI
        +generateVideo()
    }
    
    class VoiceCloneAPI {
        -api: MiniMaxAPI
        +cloneVoice()
    }
    
    class VoiceAPI {
        -api: MiniMaxAPI
        +listVoices()
    }
    
    MCPServer --> MiniMaxAPI
    MCPServer --> TTSAPI
    MCPServer --> ImageAPI
    MCPServer --> VideoAPI
    MCPServer --> VoiceCloneAPI
    MCPServer --> VoiceAPI
    
    MCPRestServer --> MiniMaxAPI
    MCPRestServer --> MediaService
    
    MediaService --> TTSAPI
    MediaService --> ImageAPI
    MediaService --> VideoAPI
    MediaService --> VoiceCloneAPI
    MediaService --> VoiceAPI
    
    TTSAPI --> MiniMaxAPI
    ImageAPI --> MiniMaxAPI
    VideoAPI --> MiniMaxAPI
    VoiceCloneAPI --> MiniMaxAPI
    VoiceAPI --> MiniMaxAPI
```

Sources: [src/mcp-server.ts:46-78](), [src/mcp-rest-server.ts:34-653]()

## Common Output Formats

All tools support two resource modes that affect how the output is returned:

### URL Mode

In URL mode (`RESOURCE_MODE_URL`), tools return URLs pointing to the generated resources on MiniMax's servers.

### Local Mode

In Local mode (`RESOURCE_MODE_LOCAL`), tools download the resources to the local file system and return file paths.

```mermaid
flowchart TD
    subgraph "Response Handling"
        ToolCall["Tool Call<br>e.g., text_to_audio"]
        ToolCall --> APIResponse["API Response<br>(contains URLs)"]
        APIResponse --> ResourceMode{"Resource Mode?"}
        
        ResourceMode -->|"URL"| ReturnURLs["Return URLs directly"]
        ResourceMode -->|"Local"| DownloadFiles["Download Files"]
        
        DownloadFiles --> SaveToFileSystem["Save to File System"]
        SaveToFileSystem --> ReturnFilePaths["Return File Paths"]
    end
```

Sources: [src/mcp-server.ts:201-225](), [src/mcp-server.ts:351-373](), [src/mcp-server.ts:420-439](), [src/mcp-server.ts:546-565]()

## Usage Examples

### Text-to-Speech Example

```
Tool: text_to_audio
Parameters:
- text: "Welcome to MiniMax text-to-speech service."
- voiceId: "female-shaonv"
- model: "speech-02-hd"
- speed: 1.2
- emotion: "happy"
```

### Image Generation Example

```
Tool: text_to_image
Parameters:
- prompt: "A scenic mountain landscape with a lake and sunset"
- aspectRatio: "16:9"
- n: 2
```

### Video Generation Example

```
Tool: generate_video
Parameters:
- prompt: "A camera zooms out to reveal a futuristic cityscape with flying cars"
- model: "T2V-01-Director"
```

### Voice Cloning Example

```
Tool: voice_clone
Parameters:
- voiceId: "my-custom-voice"
- audioFile: "/path/to/voice-sample.mp3"
- text: "This is my cloned voice speaking."
```

Sources: [README.md:260-325]()

## Common Parameters

Several parameters appear across multiple tools:

- **outputDirectory**: Directory to save output files when in local mode
- **outputFile**: Custom filename for the output file
- **model**: Which model version to use for the generation

When not specified, output filenames are automatically generated based on the input parameters and current timestamp.

Sources: [src/mcp-server.ts:148-200](), [src/mcp-server.ts:345-348](), [src/mcp-server.ts:413-416](), [src/mcp-server.ts:537-541]()

---

