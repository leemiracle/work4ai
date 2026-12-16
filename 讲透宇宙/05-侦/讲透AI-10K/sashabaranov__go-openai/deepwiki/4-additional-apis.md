<!-- source: DeepWiki mcp.deepwiki.com · repo sashabaranov/go-openai · page 4 Additional APIs · fetched 2026-11-19 -->

# Additional APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [embeddings.go](embeddings.go)
- [embeddings_test.go](embeddings_test.go)
- [image.go](image.go)
- [moderation.go](moderation.go)
- [moderation_test.go](moderation_test.go)

</details>



This document covers the specialized APIs provided by the go-openai library beyond the core text generation capabilities. These APIs enable vector embeddings, image generation and manipulation, audio processing, and content moderation.

For information about text generation APIs, see [Core Text Generation APIs](#3). For advanced features like function calling and assistants, see [Advanced Features](#5).

## Overview

The go-openai library provides four main categories of additional APIs that extend beyond text generation:

```mermaid
graph TB
    subgraph "Additional APIs"
        Embed["CreateEmbeddings()<br/>EmbeddingRequest"]
        Image["CreateImage()<br/>CreateEditImage()<br/>CreateVariImage()"]
        Audio["CreateTranscription()<br/>CreateTranslation()"]
        Mod["Moderations()<br/>ModerationRequest"]
    end
    
    subgraph "Core Client"
        Client["openai.Client"]
    end
    
    subgraph "Data Structures"
        EmbedReq["EmbeddingRequest<br/>EmbeddingRequestStrings<br/>EmbeddingRequestTokens"]
        EmbedResp["EmbeddingResponse<br/>Embedding[]"]
        
        ImgReq["ImageRequest<br/>ImageEditRequest<br/>ImageVariRequest"]
        ImgResp["ImageResponse<br/>ImageResponseDataInner[]"]
        
        AudioReq["AudioRequest<br/>FilePath/Reader"]
        AudioResp["AudioResponse<br/>Segments/Words"]
        
        ModReq["ModerationRequest<br/>Input/Model"]
        ModResp["ModerationResponse<br/>ResultCategories"]
    end
    
    Client --> Embed
    Client --> Image
    Client --> Audio
    Client --> Mod
    
    Embed --> EmbedReq
    Embed --> EmbedResp
    Image --> ImgReq
    Image --> ImgResp
    Audio --> AudioReq
    Audio --> AudioResp
    Mod --> ModReq
    Mod --> ModResp
```

**Sources:** [embeddings.go:1-267](), [image.go:1-289](), [audio.go:1-234](), [moderation.go:1-107]()

## API Request Flow

All additional APIs follow a consistent pattern through the `openai.Client`:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "openai.Client"
    participant HTTP as "HTTP Layer"
    participant API as "OpenAI API"
    
    App->>Client: "CreateEmbeddings(ctx, EmbeddingRequest)"
    Client->>Client: "conv.Convert()"
    Client->>HTTP: "newRequest(POST, /embeddings)"
    HTTP->>API: "POST with JSON/multipart body"
    API->>HTTP: "Response JSON"
    HTTP->>Client: "Parse response struct"
    Client->>App: "Return typed response"
    
    Note over Client,API: "Similar flow for:<br/>- CreateImage()<br/>- CreateTranscription()<br/>- Moderations()"
```

**Sources:** [embeddings.go:239-267](), [image.go:119-133](), [audio.go:96-147](), [moderation.go:90-107]()

## Embeddings API

The embeddings API converts text into high-dimensional vector representations for semantic similarity tasks.

### Key Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `EmbeddingRequest` | Generic request structure | [embeddings.go:155-163]() |
| `EmbeddingRequestStrings` | String input variant | [embeddings.go:169-190]() |
| `EmbeddingRequestTokens` | Token input variant | [embeddings.go:202-222]() |
| `CreateEmbeddings()` | Main API method | [embeddings.go:239-267]() |

### Supported Models

The library defines embedding models as constants:

```go
// Current models
AdaEmbeddingV2  = "text-embedding-ada-002"
SmallEmbedding3 = "text-embedding-3-small"  
LargeEmbedding3 = "text-embedding-3-large"
```

**Sources:** [embeddings.go:37-40]()

### Request Types

The API supports multiple input formats through the `EmbeddingRequestConverter` interface:

- **String inputs**: `EmbeddingRequestStrings` for text arrays
- **Token inputs**: `EmbeddingRequestTokens` for pre-tokenized input  
- **Base64 encoding**: `EmbeddingEncodingFormatBase64` for compact responses

**Sources:** [embeddings.go:140-143](), [embeddings.go:169-222]()

## Image Generation API

The image API supports three operations: generation, editing, and variations using DALL-E and GPT-Image models.

### API Methods

```mermaid
graph LR
    subgraph "Image API Methods"
        Create["CreateImage()<br/>ImageRequest"]
        Edit["CreateEditImage()<br/>ImageEditRequest"]  
        Vary["CreateVariImage()<br/>ImageVariRequest"]
    end
    
    subgraph "Models"
        DallE2["dall-e-2"]
        DallE3["dall-e-3"] 
        GPTImg["gpt-image-1"]
    end
    
    subgraph "Parameters"  
        Size["Size: 256x256 to 1792x1024"]
        Quality["Quality: standard/hd/high/medium/low"]
        Style["Style: vivid/natural"]
        Format["ResponseFormat: url/b64_json"]
    end
    
    Create --> DallE2
    Create --> DallE3
    Create --> GPTImg
    Edit --> DallE2
    Vary --> DallE2
    
    Create --> Size
    Create --> Quality  
    Create --> Style
    Create --> Format
```

**Sources:** [image.go:32-70](), [image.go:119-133](), [image.go:174-231](), [image.go:246-289]()

### File Handling

Image editing and variation operations use multipart form uploads:

- `WrapReader()` utility for `io.Reader` with metadata
- Automatic form building via `createFormBuilder()`
- Support for mask images in editing operations

**Sources:** [image.go:135-158](), [image.go:175-231]()

## Audio Processing API

The audio API provides transcription and translation capabilities using the Whisper model.

### Core Methods

| Method | Purpose | Endpoint |
|--------|---------|----------|
| `CreateTranscription()` | Convert audio to text | `/audio/transcriptions` |
| `CreateTranslation()` | Translate audio to English | `/audio/translations` |

**Sources:** [audio.go:96-109]()

### Request Configuration

```go
type AudioRequest struct {
    Model    string                              // "whisper-1"
    FilePath string                              // File system path
    Reader   io.Reader                           // Alternative to FilePath
    Format   AudioResponseFormat                 // json/text/srt/vtt
    TimestampGranularities []TranscriptionTimestampGranularity
}
```

### Response Formats

The API supports multiple output formats controlled by `AudioResponseFormat`:
- `AudioResponseFormatJSON`: Structured response with metadata
- `AudioResponseFormatText`: Plain text output
- `AudioResponseFormatSRT`: Subtitle format
- `AudioResponseFormatVTT`: WebVTT format

**Sources:** [audio.go:20-28](), [audio.go:37-52](), [audio.go:150-152]()

## Content Moderation API

The moderation API analyzes text for policy violations across multiple categories.

### Moderation Models

```go
const (
    ModerationOmniLatest   = "omni-moderation-latest"
    ModerationOmni20240926 = "omni-moderation-2024-09-26"  
    ModerationTextStable   = "text-moderation-stable"
    ModerationTextLatest   = "text-moderation-latest"
)
```

**Sources:** [moderation.go:17-23]()

### Response Structure

```mermaid
graph TB
    subgraph "ModerationResponse"
        ID["ID: string"]
        Model["Model: string"] 
        Results["Results: []Result"]
    end
    
    subgraph "Result"
        Categories["Categories: ResultCategories"]
        CategoryScores["CategoryScores: ResultCategoryScores"]
        Flagged["Flagged: bool"]
    end
    
    subgraph "Categories/Scores"
        Hate["Hate/HateThreatening"]
        Harassment["Harassment/HarassmentThreatening"]
        SelfHarm["SelfHarm/SelfHarmIntent/SelfHarmInstructions"]
        Sexual["Sexual/SexualMinors"]
        Violence["Violence/ViolenceGraphic"]
    end
    
    Results --> Categories
    Results --> CategoryScores
    Results --> Flagged
    
    Categories --> Hate
    Categories --> Harassment  
    Categories --> SelfHarm
    Categories --> Sexual
    Categories --> Violence
```

**Sources:** [moderation.go:42-77](), [moderation.go:79-86]()

## Common Integration Patterns

### Error Handling

All additional APIs integrate with the library's standard error handling:

```go
response, err := client.CreateEmbeddings(ctx, request)
if err != nil {
    // Handle APIError, RequestError types
}
```

### Context Support

All methods accept `context.Context` for cancellation and timeouts:

```go
ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
defer cancel()
response, err := client.CreateImage(ctx, imageRequest)
```

### Provider Compatibility

These APIs work with configured providers through `ClientConfig`:
- **OpenAI**: Full feature support
- **Azure**: Model mapping and endpoint adaptation  
- **Anthropic**: Limited compatibility

**Sources:** [embeddings.go:244-267](), [image.go:119-133](), [audio.go:112-147](), [moderation.go:90-107]()

---

