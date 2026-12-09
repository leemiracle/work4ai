<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 5 Client Library · fetched 2026-12-09 -->

# Client Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/__init__.py](client/__init__.py)
- [client/all_voice_lab.py](client/all_voice_lab.py)
- [client/model.py](client/model.py)

</details>



The client library provides a unified Python interface for interacting with AllVoiceLab's cloud APIs. It encapsulates all HTTP communication, authentication, file management, and response parsing, acting as the core abstraction layer between the MCP server tools and the external AllVoiceLab services.

This document covers the `AllVoiceLab` client class and associated data models. For information about how these client methods are exposed as MCP tools, see [Tools Reference](#4). For API configuration and regional endpoints, see [Configuration](#6).

## Core Architecture

The client library is organized around a single main class `AllVoiceLab` that handles all API interactions, with supporting data model classes for structured responses.

```mermaid
classDiagram
    class AllVoiceLab {
        +api_key: str
        +api_domain: str
        +default_output_path: str
        +__init__(api_key, api_domain)
        +get_output_path(output_path_param)
        +_get_headers(content_type, accept)
        +get_all_voices(language_code)
        +get_supported_voice_model()
        +text_to_speech(text, voice_id, model_id, output_dir, speed)
        +speech_to_speech(audio_file_path, voice_id_str, output_dir, similarity, remove_background_noise)
        +add_voice(name, audio_file_path, description)
        +dubbing(video_file_path, target_lang, source_lang, name, watermark, drop_background_audio)
        +subtitle_removal(video_file_path, language_code, name)
        +get_dubbing_info(dubbing_id)
        +get_removal_info(project_id)
        +get_dubbing_audio(dubbing_id, output_dir, ori_file_path)
        +text_translation(file_path, target_lang, source_lang)
        +get_text_translation_result(project_id)
        +subtitle_extraction(video_file_path, language_code, name)
        +get_extraction_info(project_id)
        +audio_isolation(audio_file_path, output_dir)
    }

    class GetAllVoicesResponse {
        +voices: List[Voice]
        +from_dict(data)
    }

    class Voice {
        +voice_id: str
        +name: str
        +description: str
        +labels: Dict
        +from_dict(data)
    }

    class GetSupportedVoiceModelResponse {
        +models: List[VoiceModel]
        +from_dict(data)
    }

    class VoiceModel {
        +model_id: str
        +name: str
        +can_do_text_to_speech: bool
        +can_do_voice_conversion: bool
        +from_dict(data)
    }

    class DubbingInfoResponse {
        +dubbing_id: str
        +status: str
        +target_languages: List[str]
        +from_dict(data)
    }

    class RemovalInfoResponse {
        +project_id: str
        +status: str
        +output_url: str
        +from_dict(data)
    }

    class TextTranslationResultResponse {
        +project_id: str
        +status: str
        +result: str
        +from_dict(data)
    }

    class ExtractionInfoResponse {
        +project_id: str
        +status: str
        +result: str
        +from_dict(data)
    }

    AllVoiceLab --> GetAllVoicesResponse : returns
    AllVoiceLab --> GetSupportedVoiceModelResponse : returns
    AllVoiceLab --> DubbingInfoResponse : returns
    AllVoiceLab --> RemovalInfoResponse : returns
    AllVoiceLab --> TextTranslationResultResponse : returns
    AllVoiceLab --> ExtractionInfoResponse : returns
    GetAllVoicesResponse --> Voice : contains
    GetSupportedVoiceModelResponse --> VoiceModel : contains
```

**Client Library Class Structure**

Sources: [client/all_voice_lab.py:21-850](), [client/model.py:1-176](), [client/__init__.py:1-3]()

## Authentication and Configuration

The `AllVoiceLab` class requires two primary configuration parameters for initialization:

| Parameter | Description | Source |
|-----------|-------------|---------|
| `api_key` | Authentication token for AllVoiceLab APIs | Environment variable `ALLVOICELAB_API_KEY` |
| `api_domain` | Regional API endpoint | Environment variable `ALLVOICELAB_API_DOMAIN` |

The class handles authentication through the `_get_headers()` method, which adds the required authentication headers to all requests:

```mermaid
flowchart TD
    A["AllVoiceLab.__init__(api_key, api_domain)"] --> B["self.api_key = api_key"]
    A --> C["self.api_domain = api_domain.rstrip('/')"]
    A --> D["self.default_output_path = ~/Desktop"]
    
    E["_get_headers(content_type, accept)"] --> F["headers['ai-api-key'] = self.api_key"]
    E --> G["headers['tt-req-source'] = '5'"]
    E --> H["headers['Content-Type'] = content_type"]
    E --> I["headers['Accept'] = accept"]
    
    J["get_output_path(output_path_param)"] --> K["Check ALLVOICELAB_BASE_PATH env var"]
    K --> L["Use env var if set, else default_output_path"]
    L --> M["Override with output_path_param if provided"]
```

**Authentication and Configuration Flow**

Sources: [client/all_voice_lab.py:26-67]()

## API Method Organization

The client methods are organized into functional categories based on the type of processing they perform:

```mermaid
graph TB
    subgraph "Voice Information Methods"
        A1["get_all_voices(language_code)"]
        A2["get_supported_voice_model()"]
    end
    
    subgraph "Synchronous Processing Methods"
        B1["text_to_speech(text, voice_id, model_id, output_dir, speed)"]
        B2["speech_to_speech(audio_file_path, voice_id_str, output_dir, similarity, remove_background_noise)"]
        B3["audio_isolation(audio_file_path, output_dir)"]
        B4["add_voice(name, audio_file_path, description)"]
    end
    
    subgraph "Asynchronous Job Submission Methods"
        C1["dubbing(video_file_path, target_lang, source_lang, name, watermark, drop_background_audio)"]
        C2["subtitle_removal(video_file_path, language_code, name)"]
        C3["text_translation(file_path, target_lang, source_lang)"]
        C4["subtitle_extraction(video_file_path, language_code, name)"]
    end
    
    subgraph "Job Status and Result Methods"
        D1["get_dubbing_info(dubbing_id)"]
        D2["get_removal_info(project_id)"]
        D3["get_text_translation_result(project_id)"]
        D4["get_extraction_info(project_id)"]
        D5["get_dubbing_audio(dubbing_id, output_dir, ori_file_path)"]
    end
    
    A1 -.-> E["GET /v1/voices/get_all_voices"]
    A2 -.-> F["GET /v1/voices/get_supported_model"]
    
    B1 -.-> G["POST /v1/text-to-speech/create"]
    B2 -.-> H["POST /v1/speech-to-speech/create"]
    B3 -.-> I["POST /v1/audio-isolation/create"]
    B4 -.-> J["POST /v1/voices/add"]
    
    C1 -.-> K["POST /v1/videotrans/dubbing"]
    C2 -.-> L["POST /v1/videotrans/removal"]
    C3 -.-> M["POST /v1/text-translation/create"]
    C4 -.-> N["POST /v1/videotrans/extraction"]
    
    D1 -.-> O["GET /v1/videotrans/dubbing"]
    D2 -.-> P["GET /v1/videotrans/removal"]
    D3 -.-> Q["GET /v1/text-translation/result"]
    D4 -.-> R["GET /v1/videotrans/extraction"]
    D5 -.-> S["GET /v1/videotrans/dubbing/audio"]
```

**API Method to Endpoint Mapping**

Sources: [client/all_voice_lab.py:69-850]()

## Request Processing Patterns

The client library implements two distinct processing patterns based on the nature of the API operation:

### Synchronous Processing Pattern

For immediate operations that return results directly:

| Method | Return Type | File Output |
|--------|-------------|-------------|
| `text_to_speech()` | `str` (file path) | Audio file (.mp3) |
| `speech_to_speech()` | `str` (file path) | Audio file (.mp3) |
| `audio_isolation()` | `str` (file path) | Audio file (.mp3) |
| `add_voice()` | `str` (voice_id) | None |

### Asynchronous Processing Pattern

For long-running operations that require job submission and polling:

| Submit Method | Returns | Status Method | Result Method |
|---------------|---------|---------------|---------------|
| `dubbing()` | `str` (dubbing_id) | `get_dubbing_info()` | `get_dubbing_audio()` |
| `subtitle_removal()` | `str` (project_id) | `get_removal_info()` | Download via `output_url` |
| `text_translation()` | `str` (project_id) | `get_text_translation_result()` | Result in response |
| `subtitle_extraction()` | `str` (project_id) | `get_extraction_info()` | Result in response |

Sources: [client/all_voice_lab.py:265-850]()

## File Management

The client library handles file operations for both input processing and output management:

```mermaid
flowchart TD
    A["File Input Processing"] --> B["Path(file_path).exists() validation"]
    B --> C["open(file_path, 'rb') for multipart uploads"]
    
    D["Output Directory Management"] --> E["get_output_path() method"]
    E --> F["Check ALLVOICELAB_BASE_PATH env var"]
    F --> G["Use default_output_path if not set"]
    G --> H["Path(output_dir).mkdir(parents=True, exist_ok=True)"]
    
    I["Response File Saving"] --> J["Extract filename from Content-Disposition header"]
    J --> K["Generate unique filename if header missing"]
    K --> L["timestamp + random_suffix pattern"]
    L --> M["Save with response.iter_content(chunk_size=8192)"]
    
    N["Filename Generation Patterns"] --> O["TTS: tts_{timestamp}_{random_suffix}.mp3"]
    N --> P["S2S: {original}_s2s_{timestamp}_{random_suffix}.mp3"]
    N --> Q["Isolation: {original}_isolation_{timestamp}_{random_suffix}.mp3"]
    N --> R["Dubbing: dubbing_{dubbing_id}.{ext} or {original}_{timestamp}.{ext}"]
```

**File Management Operations**

Sources: [client/all_voice_lab.py:38-47](), [client/all_voice_lab.py:126-189](), [client/all_voice_lab.py:265-330]()

## Data Models

The client library uses structured data classes for API response parsing:

### Voice and Model Information

- **`Voice`**: Represents individual voice profiles with metadata [client/model.py:6-40]()
- **`VoiceModel`**: Represents available speech models and capabilities [client/model.py:65-83]()
- **`VoiceModelLanguage`**: Language support information for models [client/model.py:86-96]()

### Asynchronous Job Responses

- **`DubbingInfoResponse`**: Status and metadata for video dubbing jobs [client/model.py:99-113]()
- **`RemovalInfoResponse`**: Status and results for subtitle removal jobs [client/model.py:116-136]()
- **`ExtractionInfoResponse`**: Status and results for subtitle extraction jobs [client/model.py:139-155]()
- **`TextTranslationResultResponse`**: Status and results for text translation jobs [client/model.py:158-176]()

All data model classes implement a `from_dict()` class method for JSON response parsing and use Python dataclasses with type hints for structure definition.

Sources: [client/model.py:1-176]()

## Error Handling

The client library implements several error handling mechanisms:

### Custom Exceptions

- **`VoiceCloneNoPermissionError`**: Raised when user lacks voice cloning permissions [client/all_voice_lab.py:16-18]()

### HTTP Error Handling

- Standard `requests.HTTPError` via `response.raise_for_status()` for 4xx/5xx responses
- Custom status code checking for specific API requirements
- Timeout configuration (30 seconds for GET requests, 60 seconds for file uploads)

### File Operation Error Handling

- `FileNotFoundError` for missing input files [client/all_voice_lab.py:208-209]()
- Directory creation with `parents=True, exist_ok=True` for output paths
- Safe file handling with context managers (`with open()`)

Sources: [client/all_voice_lab.py:16-18](), [client/all_voice_lab.py:377-391](), [client/all_voice_lab.py:734-752]()

---

