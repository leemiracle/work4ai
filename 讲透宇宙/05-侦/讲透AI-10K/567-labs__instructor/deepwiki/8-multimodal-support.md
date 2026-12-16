<!-- source: DeepWiki mcp.deepwiki.com · repo 567-labs/instructor · page 8 Multimodal Support · fetched 2026-11-19 -->

# Multimodal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/error_handling.md](docs/concepts/error_handling.md)
- [docs/concepts/multimodal.md](docs/concepts/multimodal.md)
- [docs/examples/audio_extraction.md](docs/examples/audio_extraction.md)
- [docs/integrations/anthropic.md](docs/integrations/anthropic.md)
- [instructor/core/__init__.py](instructor/core/__init__.py)
- [instructor/core/exceptions.py](instructor/core/exceptions.py)
- [instructor/core/retry.py](instructor/core/retry.py)
- [instructor/exceptions.py](instructor/exceptions.py)
- [instructor/multimodal.py](instructor/multimodal.py)
- [instructor/processing/function_calls.py](instructor/processing/function_calls.py)
- [instructor/processing/multimodal.py](instructor/processing/multimodal.py)
- [instructor/processing/response.py](instructor/processing/response.py)
- [instructor/providers/__init__.py](instructor/providers/__init__.py)
- [instructor/providers/cohere/client.py](instructor/providers/cohere/client.py)
- [instructor/providers/cohere/utils.py](instructor/providers/cohere/utils.py)
- [instructor/providers/fireworks/client.py](instructor/providers/fireworks/client.py)
- [instructor/providers/openai/utils.py](instructor/providers/openai/utils.py)
- [tests/llm/test_anthropic/test_multimodal.py](tests/llm/test_anthropic/test_multimodal.py)
- [tests/llm/test_anthropic/test_system.py](tests/llm/test_anthropic/test_system.py)
- [tests/llm/test_openai/test_multimodal.py](tests/llm/test_openai/test_multimodal.py)
- [tests/test_exception_backwards_compat.py](tests/test_exception_backwards_compat.py)
- [tests/test_json_extraction.py](tests/test_json_extraction.py)
- [tests/test_multimodal.py](tests/test_multimodal.py)
- [tests/test_retry_json_mode.py](tests/test_retry_json_mode.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the multimodal support system in instructor, which provides a unified interface for handling images, audio, and PDF files across multiple LLM providers. The system abstracts provider-specific multimodal APIs into consistent Python classes that can automatically convert content to the appropriate format for each provider.

For general information about provider integration, see [Provider Integration](#4). For details on specific providers' multimodal capabilities, see [OpenAI Integration](#4.2), [Anthropic Integration](#4.3), and [Google and Gemini](#4.4).

## System Architecture

The multimodal system consists of three main components: content representation classes, provider-specific formatters, and a conversion pipeline that handles message transformation.

### Core Multimodal Classes

```mermaid
classDiagram
    class Image {
        +str|Path source
        +str media_type
        +str|None data
        +from_url(url: str) Image
        +from_path(path: Path) Image
        +from_base64(data_uri: str) Image
        +from_gs_url(data_uri: str) Image
        +autodetect(source: str|Path) Image
        +to_openai(mode: Mode) dict
        +to_anthropic() dict
        +to_genai() types.Part
    }
    
    class Audio {
        +str|Path source
        +str|None data
        +str media_type
        +from_url(url: str) Audio
        +from_path(path: Path) Audio
        +to_openai(mode: Mode) dict
        +to_genai() types.Part
    }
    
    class PDF {
        +str|Path source
        +str media_type
        +str|None data
        +from_url(url: str) PDF
        +from_path(path: Path) PDF
        +from_base64(data_uri: str) PDF
        +autodetect(source: str|Path) PDF
        +to_openai(mode: Mode) dict
        +to_anthropic() dict
        +to_genai() types.Part
        +to_mistral() dict
    }
    
    class ImageWithCacheControl {
        +OptionalCacheControlType cache_control
        +from_image_params(params: ImageParams) Image
    }
    
    class PDFWithCacheControl {
        +to_anthropic() dict
    }
    
    class PDFWithGenaiFile {
        +from_new_genai_file(file_path: str) PDFWithGenaiFile
        +from_existing_genai_file(file_name: str) PDFWithGenaiFile
    }
    
    Image <|-- ImageWithCacheControl
    PDF <|-- PDFWithCacheControl
    PDF <|-- PDFWithGenaiFile
```

Sources: [instructor/processing/multimodal.py:59-314](), [instructor/processing/multimodal.py:316-473](), [instructor/processing/multimodal.py:503-790](), [instructor/processing/multimodal.py:476-501](), [instructor/processing/multimodal.py:792-800](), [instructor/processing/multimodal.py:802-863]()

### Provider Integration Matrix

The multimodal system supports different content types and loading methods across providers:

| Content Type | Method | OpenAI | Anthropic | Google GenAI | Mistral |
|--------------|---------|--------|-----------|--------------|---------|
| Image | `from_url()` | ✅ | ✅ | ✅ | ❌ |
| Image | `from_path()` | ✅ | ✅ | ✅ | ❌ |
| Image | `from_base64()` | ✅ | ✅ | ✅ | ❌ |
| Audio | `from_url()` | ✅ | ❌ | ✅ | ❌ |
| Audio | `from_path()` | ✅ | ❌ | ✅ | ❌ |
| PDF | `from_url()` | ✅ | ✅ | ✅ | ✅ |
| PDF | `from_path()` | ✅ | ✅ | ✅ | ❌ |
| PDF | `from_base64()` | ✅ | ✅ | ✅ | ❌ |

Sources: [docs/concepts/multimodal.md:25-31](), [docs/concepts/multimodal.md:205-211](), [docs/concepts/multimodal.md:301-307]()

## Content Conversion Pipeline

The system processes multimodal content through a conversion pipeline that adapts content to each provider's expected format.

### Message Conversion Flow

```mermaid
flowchart TD
    A["User Message with Mixed Content"] --> B["convert_messages()"]
    B --> C["Process Each Message"]
    C --> D["Extract content field"]
    D --> E{"Content Type?"}
    
    E -->|string| F["autodetect_media() if autodetect_images=True"]
    E -->|Image/Audio/PDF| G["convert_contents()"]
    E -->|dict with type=image| H["ImageWithCacheControl.from_image_params()"]
    E -->|list| I["Process Each Item"]
    
    F --> J["autodetect_media()"]
    J --> K{"Starts with data:?"}
    K -->|"data:image/"| L["Image.autodetect_safely()"]
    K -->|"data:audio/"| M["Audio.autodetect_safely()"]
    K -->|"data:application/pdf"| N["PDF.autodetect_safely()"]
    K -->|No| O["Check mimetypes.guess_type()"]
    
    O --> P{"MIME in VALID_*_TYPES?"}
    P -->|Yes| Q["Appropriate Class"]
    P -->|No| R["Return String"]
    
    I --> S{"Item Type?"}
    S -->|string| F
    S -->|Image/Audio/PDF| G
    S -->|dict| H
    
    G --> T{"mode in Mode enum?"}
    T -->|"ANTHROPIC_JSON/TOOLS/REASONING_TOOLS"| U["content.to_anthropic()"]
    T -->|"GEMINI_JSON/TOOLS"| V["Raise NotImplementedError"]
    T -->|"MISTRAL_STRUCTURED_OUTPUTS/TOOLS + PDF"| W["content.to_mistral()"]
    T -->|"Other (OpenAI-like)"| X["content.to_openai(mode)"]
    
    U --> Y["Anthropic Format"]
    X --> Z["OpenAI Format"]
    W --> AA["Mistral Format"]
    
    L --> G
    M --> G
    N --> G
    Q --> G
    R --> AB["Text Content"]
    H --> G
    
    Y --> AC["Formatted Message"]
    Z --> AC
    AA --> AC
    AB --> AC
```

**Key Functions:**

- `convert_messages(messages, mode, autodetect_images=False)` - Main entry point (lines 953-1020)
- `convert_contents(contents, mode)` - Convert list of content items to provider format (lines 865-910)
- `autodetect_media(source)` - Detect Image/Audio/PDF from various source types (lines 913-950)
- `ImageWithCacheControl.from_image_params(image_params)` - Handle Anthropic cache_control (lines 484-493)

Sources: [instructor/processing/multimodal.py:953-1020](), [instructor/processing/multimodal.py:865-910](), [instructor/processing/multimodal.py:913-950](), [instructor/processing/multimodal.py:484-493]()

### Provider-Specific Formatting

Each multimodal class implements provider-specific `to_*()` methods that format content according to each provider's API requirements.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Image as "Image Instance"
    participant to_openai as "Image.to_openai(mode)"
    participant to_anthropic as "Image.to_anthropic()"
    participant to_genai as "Image.to_genai()"
    
    User->>Image: "Image.from_url(url)"
    Image-->>User: "Image(source=url, media_type='image/jpeg', data=None)"
    
    User->>to_openai: "image.to_openai(Mode.TOOLS)"
    to_openai->>to_openai: "Check if mode in RESPONSES_TOOLS"
    to_openai->>to_openai: "image_type = 'input_image' or 'image_url'"
    to_openai->>to_openai: "Check if source is URL or base64"
    to_openai-->>User: "{'type': 'image_url', 'image_url': {'url': url}}"
    
    User->>to_anthropic: "image.to_anthropic()"
    to_anthropic->>to_anthropic: "Check if URL without data"
    to_anthropic->>to_anthropic: "Call url_to_base64(self.source)"
    to_anthropic->>to_anthropic: "self.data = base64 result"
    to_anthropic-->>User: "{'type': 'image', 'source': {'type': 'base64', 'media_type': media_type, 'data': base64}}"
    
    User->>to_genai: "image.to_genai()"
    to_genai->>to_genai: "Import google.genai.types"
    to_genai->>to_genai: "Check source type (gs://, http, base64)"
    to_genai->>to_genai: "types.Part.from_bytes(data, mime_type)"
    to_genai-->>User: "types.Part object"
```

**Format Differences by Provider:**

| Provider | Image Format | URL Handling | Base64 Handling |
|----------|-------------|--------------|-----------------|
| OpenAI | `image_url` dict with nested url | Direct URL pass-through | `data:{type};base64,{data}` |
| OpenAI (RESPONSES_TOOLS) | `input_image` with image_url | Direct URL or data URI | `data:{type};base64,{data}` |
| Anthropic | `image` with nested source | Fetches and converts to base64 | `source.type=base64` |
| Google GenAI | `types.Part` object | Fetches bytes via requests.get() | Decodes and passes bytes |
| Mistral | N/A (images not supported) | N/A | N/A |

Sources: [instructor/processing/multimodal.py:249-277](), [instructor/processing/multimodal.py:232-247](), [instructor/processing/multimodal.py:279-313]()

## Supported Media Types and Formats

### Image Support

The `Image` class supports multiple image formats and loading methods:

```python
# Supported MIME types defined at module level
VALID_MIME_TYPES = ["image/jpeg", "image/png", "image/gif", "image/webp"]
```

**Loading Methods:**
- `Image.from_url(url)` - Load from HTTP/HTTPS URL (lines 186-204)
- `Image.from_path(path)` - Load from local file path (lines 208-221)
- `Image.from_base64(data_uri)` - Load from base64 data URI with format validation (lines 112-124)
- `Image.from_gs_url(gs_url)` - Load from Google Cloud Storage URL, converting gs:// to https:// (lines 127-153)
- `Image.from_raw_base64(data)` - Detect image type from magic bytes (lines 156-182)
- `Image.autodetect(source)` - Automatically detect source type (URL, GCS, path, or base64) (lines 69-91)
- `Image.autodetect_safely(source)` - Safe autodetect that returns original string on failure (lines 93-105)

The `autodetect` method intelligently determines the source type by checking for common patterns:
1. Base64 data URI format (starts with "data:image/")
2. HTTP/HTTPS URLs
3. Google Cloud Storage URLs (gs://)
4. Local file paths (validates with Path.is_file())
5. Raw base64 data (fallback)

Sources: [instructor/processing/multimodal.py:31](), [instructor/processing/multimodal.py:69-221](), [instructor/processing/multimodal.py:156-182]()

### Audio Support

The `Audio` class handles audio files with provider-specific limitations:

```python
# Supported audio MIME types defined at module level
VALID_AUDIO_MIME_TYPES = [
    "audio/aac", "audio/flac", "audio/mp3", "audio/m4a",
    "audio/mpeg", "audio/mpga", "audio/mp4", "audio/opus",
    "audio/pcm", "audio/wav", "audio/webm"
]
```

**Loading Methods:**
- `Audio.from_url(url)` - Load from HTTP/HTTPS URL or GCS URL (lines 381-392)
- `Audio.from_path(path)` - Load from local file path with MIME type detection (lines 395-415)
- `Audio.from_base64(data_uri)` - Load from base64 data URI (lines 369-378)
- `Audio.from_gs_url(gs_url)` - Load from Google Cloud Storage URL (lines 418-444)
- `Audio.autodetect(source)` - Automatically detect source type (lines 326-347)
- `Audio.autodetect_safely(source)` - Safe autodetect returning original string on failure (lines 350-362)

**Provider Conversion Methods:**
- `to_openai(mode)` - Convert to OpenAI format with input_audio type (lines 446-454)
- `to_genai()` - Convert to Google GenAI types.Part format (lines 459-473)
- `to_anthropic()` - Not implemented, raises NotImplementedError (line 457)

**Provider Support:**
- OpenAI: Full support with `gpt-4o-audio-preview` model
- Google GenAI: Full support
- Anthropic: Not supported (raises NotImplementedError)
- Mistral: Not supported

Sources: [instructor/processing/multimodal.py:32-44](), [instructor/processing/multimodal.py:316-473]()

### PDF Support

The `PDF` class provides comprehensive PDF handling across providers:

```python
# Supported PDF MIME types defined at module level
VALID_PDF_MIME_TYPES = ["application/pdf"]
```

**Loading Methods:**
- `PDF.from_url(url)` - Load from HTTP/HTTPS URL or GCS URL (lines 648-663)
- `PDF.from_path(path)` - Load from local file path (lines 587-600)
- `PDF.from_base64(data_uri)` - Load from base64 data URI (lines 574-583)
- `PDF.from_raw_base64(data)` - Load from raw base64 with PDF header validation (lines 603-615)
- `PDF.from_gs_url(gs_url)` - Load from Google Cloud Storage URL (lines 618-644)
- `PDF.autodetect(source)` - Automatically detect source type with comprehensive error handling (lines 511-553)
- `PDF.autodetect_safely(source)` - Safe autodetect returning original string on failure (lines 555-567)

**Provider Conversion Methods:**
- `to_openai(mode)` - Convert to OpenAI format (input_file type for RESPONSES_TOOLS) (lines 677-732)
- `to_anthropic()` - Convert to Anthropic format (URL or base64 source) (lines 734-760)
- `to_genai()` - Convert to Google GenAI types.Part format (lines 762-789)
- `to_mistral()` - Convert to Mistral document_url format (lines 665-675)

**Special Features:**
- `PDFWithCacheControl` - Anthropic prompt caching with ephemeral cache control (lines 792-799)
- `PDFWithGenaiFile` - Google GenAI Files API integration with two class methods:
  - `from_new_genai_file(file_path, retry_delay, max_retries)` - Upload new file and wait for ACTIVE state (lines 804-824)
  - `from_existing_genai_file(file_name)` - Use previously uploaded file by name (lines 827-842)
- Automatic base64 encoding for providers that require it

Sources: [instructor/processing/multimodal.py:45](), [instructor/processing/multimodal.py:503-789](), [instructor/processing/multimodal.py:792-799](), [instructor/processing/multimodal.py:802-863]()

## Advanced Features

### Automatic Media Detection

The system provides two levels of media detection when `autodetect_images=True`:

```mermaid
flowchart TD
    A["String or Path"] --> B["autodetect_media(source)"]
    B --> C{"Already Image/Audio/PDF?"}
    C -->|Yes| D["Return as-is"]
    C -->|No| E["source = str(source)"]
    
    E --> F{"Starts with data: prefix?"}
    F -->|"data:image/"| G["Image.autodetect_safely()"]
    F -->|"data:audio/"| H["Audio.autodetect_safely()"]
    F -->|"data:application/pdf"| I["PDF.autodetect_safely()"]
    F -->|No| J["mimetypes.guess_type(source)"]
    
    J --> K{"media_type in VALID_*_TYPES?"}
    K -->|"VALID_MIME_TYPES"| G
    K -->|"VALID_AUDIO_MIME_TYPES"| H
    K -->|"VALID_PDF_MIME_TYPES"| I
    K -->|No match| L["Try Image/Audio/PDF.autodetect_safely() in order"]
    
    G --> M["Image or str"]
    H --> N["Audio or str"]
    I --> O["PDF or str"]
    L --> P["First successful or return str"]
    
    M --> Q["Return detected type"]
    N --> Q
    O --> Q
    P --> Q
```

**Detection Hierarchy:**

1. **`autodetect_media(source)`** (lines 913-950) - Universal media detector:
   - Returns existing Image/Audio/PDF instances unchanged
   - Checks data URI prefixes for quick type identification
   - Uses mimetypes.guess_type() for URL/path MIME detection
   - Falls back to trying each class's autodetect_safely() sequentially
   - Returns original string if all detection attempts fail

2. **`{Class}.autodetect(source)`** - Type-specific detection:
   - `Image.autodetect()` (lines 69-91): Checks is_base64() → URL patterns → GCS → Path.is_file() → from_raw_base64()
   - `Audio.autodetect()` (lines 326-347): Similar pattern with audio MIME type validation
   - `PDF.autodetect()` (lines 511-553): Similar with PDF header validation and MultimodalError wrapping

3. **`{Class}.autodetect_safely(source)`** - Safe wrapper:
   - Wraps autodetect() in try/except
   - Returns original string on ValueError/exception
   - Used by autodetect_media() to avoid exceptions

**Integration with convert_messages():**

When `autodetect_images=True` is passed to `convert_messages()` (line 968), each string in message content is processed through `autodetect_media()`, allowing seamless mixing of URLs, paths, and text without explicit Image/Audio/PDF class instantiation.

Sources: [instructor/processing/multimodal.py:913-950](), [instructor/processing/multimodal.py:69-91](), [instructor/processing/multimodal.py:93-105](), [instructor/processing/multimodal.py:953-1020]()

### Caching Support

**Anthropic Prompt Caching:**
- `ImageWithCacheControl` - Images with optional cache_control field (lines 476-501)
  - `from_image_params(image_params)` - Create from ImageParams dict with cache_control
  - Overrides `to_anthropic()` to include cache_control in output
- `PDFWithCacheControl` - PDFs with automatic ephemeral caching (lines 792-799)
  - Overrides `to_anthropic()` to always include `{"type": "ephemeral"}` cache control

**Google GenAI Files API:**
- `PDFWithGenaiFile.from_new_genai_file(file_path, retry_delay=10, max_retries=20)` - Upload file using Client.files.upload() and poll until FileState.ACTIVE (lines 804-824)
- `PDFWithGenaiFile.from_existing_genai_file(file_name)` - Retrieve existing file by name using Client.files.get() (lines 827-842)
- Overrides `to_genai()` to use types.Part.from_uri() for uploaded files (lines 844-862)

Sources: [instructor/processing/multimodal.py:476-501](), [instructor/processing/multimodal.py:792-799](), [instructor/processing/multimodal.py:802-863]()

### Error Handling and Validation

The system includes comprehensive error handling for common issues:

**File Validation:**
- Empty file detection (raises ValueError "Image/PDF file is empty")
- MIME type validation against VALID_MIME_TYPES constants
- File existence checks with FileNotFoundError
- URL accessibility validation using requests.head() or requests.get()
- Magic bytes detection for raw base64 (PNG, JPEG, GIF, WebP signatures)

**Error Types:**
The system raises `MultimodalError` (inherits from ValueError and InstructorError) for multimodal-specific errors:
- `MultimodalError(message, content_type="image"|"audio"|"pdf", file_path=path)` - Structured error with content type and file path context

**Common Error Scenarios:**
- Unsupported format: `MultimodalError("Unsupported image format: {media_type}", content_type="image")`
- File not found: Wrapped as `MultimodalError("PDF file not found", content_type="pdf", file_path=str(source))`
- GCS access errors: "Failed to access GCS image/audio/PDF (must be publicly readable)"
- Invalid base64: "Invalid or unsupported base64 image/PDF data"
- File name too long: OSError errno 63 wrapped as MultimodalError

Sources: [instructor/processing/multimodal.py:210-218](), [instructor/processing/multimodal.py:531-548](), [instructor/processing/multimodal.py:337-344](), [instructor/core/exceptions.py:537-601]()

## Usage Patterns

### Basic Multimodal Usage

```python
# Image processing
image = Image.from_url("https://example.com/image.jpg")
response = client.chat.completions.create(
    messages=[{"role": "user", "content": ["Describe this image", image]}],
    response_model=ImageDescription
)

# PDF processing with caching
pdf = PDFWithCacheControl.from_url("https://example.com/document.pdf")
response = client.chat.completions.create(
    messages=[{"role": "user", "content": ["Analyze this document", pdf]}],
    response_model=DocumentAnalysis
)
```

### Provider-Specific Integration

The system seamlessly integrates with different providers through the mode system:

```mermaid
graph TD
    A["Multimodal Content"] --> B["convert_contents()"]
    B --> C{"Mode Detection"}
    
    C -->|ANTHROPIC_TOOLS| D["to_anthropic()"]
    C -->|TOOLS| E["to_openai(Mode.TOOLS)"]
    C -->|GENAI_TOOLS| F["to_genai()"]
    C -->|MISTRAL_TOOLS| G["to_mistral()"]
    
    D --> H["Anthropic API Format"]
    E --> I["OpenAI API Format"]
    F --> J["GenAI API Format"]
    G --> K["Mistral API Format"]
```

Sources: [instructor/processing/multimodal.py:865-910](), [instructor/processing/multimodal.py:953-1020]()

The multimodal system provides a robust, provider-agnostic interface for handling diverse media types while maintaining the flexibility to leverage provider-specific features like caching and file management APIs.

---

