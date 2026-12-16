<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 10 Media & File Processing · fetched 2026-11-19 -->

# Media & File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/Provider/OperaAria.py](g4f/Provider/OperaAria.py)
- [g4f/Provider/needs_auth/Grok.py](g4f/Provider/needs_auth/Grok.py)
- [g4f/Provider/needs_auth/Video.py](g4f/Provider/needs_auth/Video.py)
- [g4f/image/__init__.py](g4f/image/__init__.py)
- [g4f/image/copy_images.py](g4f/image/copy_images.py)
- [g4f/providers/helper.py](g4f/providers/helper.py)
- [g4f/providers/response.py](g4f/providers/response.py)
- [g4f/tools/files.py](g4f/tools/files.py)
- [g4f/tools/media.py](g4f/tools/media.py)
- [g4f/tools/web_search.py](g4f/tools/web_search.py)

</details>



This document covers the media and file processing subsystem in g4f, which handles detection, validation, conversion, storage, and serving of various media types (images, audio, video) and document formats (PDF, DOCX, XLSX, etc.). This includes the response type hierarchy for media, the image processing pipeline, document text extraction, the bucket system for file context, and provider-specific upload/download protocols.

For information about using the client library to generate images, see [Image Generation](#4.3). For details on web GUI file management, see [File Management & Buckets](#6.2). For media serving endpoints in the HTTP API, see [API Endpoints](#5.2).

---

## Media Type System

The media type system provides format detection, validation, and type classification for images, audio, and video files. It supports both file-based and data URI-based media inputs.

### Supported Formats

The system maintains mappings between file extensions and MIME types:

| **Category** | **Extensions** | **MIME Types** |
|-------------|---------------|----------------|
| Images | `jpeg`, `jpg`, `png`, `gif`, `webp` | `image/jpeg`, `image/png`, `image/gif`, `image/webp` |
| Audio | `wav`, `mp3`, `flac`, `opus`, `ogg`, `m4a` | `audio/wav`, `audio/mpeg`, `audio/flac`, `audio/opus`, `audio/ogg`, `audio/m4a` |
| Video | `mkv`, `webm`, `mp4`, `mov`, `avi`, `ogv`, `mpg`, `mpeg` | `video/x-matroska`, `video/webm`, `video/mp4`, `video/quicktime`, `video/x-msvideo`, `video/ogg`, `video/mpeg` |

The bidirectional mapping is defined in `EXTENSIONS_MAP` and `MEDIA_TYPE_MAP` [g4f/image/__init__.py:34-61]().

### Format Detection

```mermaid
graph TB
    Input["Media Input<br/>(file, URL, data URI, bytes)"]
    
    ExtCheck["get_extension()<br/>Extract file extension"]
    MagicCheck["is_accepted_format()<br/>Magic number detection"]
    DataURICheck["is_data_uri_an_image()<br/>Parse data URI"]
    
    ValidateImage["is_valid_media()"]
    ValidateAudio["is_data_an_audio()"]
    
    Result["Media Type<br/>(MIME type string)"]
    
    Input --> ExtCheck
    Input --> DataURICheck
    Input --> MagicCheck
    
    ExtCheck --> ValidateImage
    DataURICheck --> ValidateImage
    MagicCheck --> ValidateImage
    
    ExtCheck --> ValidateAudio
    DataURICheck --> ValidateAudio
    
    ValidateImage --> Result
    ValidateAudio --> Result
```

**Format Detection Flow**

Sources: [g4f/image/__init__.py:102-106](), [g4f/image/__init__.py:171-200](), [g4f/image/__init__.py:224-240]()

The system detects media types through multiple strategies:

1. **Extension-based**: `get_extension()` extracts the file extension and looks it up in `EXTENSIONS_MAP` [g4f/image/__init__.py:102-106]().
2. **Magic number**: `is_accepted_format()` reads file headers to identify format [g4f/image/__init__.py:175-176]().
3. **Data URI parsing**: `is_data_uri_an_image()` validates and extracts MIME type from data URIs [g4f/image/__init__.py:224-240]().
4. **Safety checks**: `is_safe_url()` ensures URLs do not point to private or reserved addresses [g4f/image/__init__.py:125-168]().

For details, see [Media Type System](#10.1).

---

## Response Type Hierarchy

The response type system provides structured representations of media outputs from providers, with specialized classes for different media types.

### Response Type Architecture

```mermaid
classDiagram
    class ResponseType {
        <<abstract>>
    }
    
    class MediaResponse {
        +urls: str | list
        +alt: str
        +options: dict
    }
    
    class ImageResponse {
        +to_string() str
    }
    
    class VideoResponse {
        +urls: list
    }
    
    class AudioResponse {
        +data: str
        +transcript: str
        +to_uri() str
    }
    
    ResponseType <|-- MediaResponse
    MediaResponse <|-- ImageResponse
    MediaResponse <|-- VideoResponse
    ResponseType <|-- AudioResponse
```

**Response Type Class Hierarchy**

Sources: [g4f/providers/response.py:349-370](), [g4f/providers/response.py:399-419]()

### MediaResponse Base Class

`MediaResponse` is the base class for image and video responses [g4f/providers/response.py:399-419](). It normalizes URLs and manages metadata options like cookies and headers.

### AudioResponse

`AudioResponse` represents audio content with optional transcription [g4f/providers/response.py:349-370](). It can hold base64 data or local `/media/` paths.

For details, see [Response Type Hierarchy](#10.2).

---

## Image Processing Pipeline

The image processing pipeline handles image conversion, orientation correction, and format validation.

### Image Processing Flow

```mermaid
graph TB
    Input["Image Input<br/>(any ImageType)"]
    
    LoadImage["to_image()<br/>Load as PIL Image"]
    SVGCheck["SVG support<br/>via cairosvg"]
    
    Process["process_image()<br/>Resize & Strip EXIF"]
    
    SaveTarget["Save to target<br/>with compression"]
    
    Input --> LoadImage
    LoadImage --> SVGCheck
    SVGCheck --> Process
    Process --> SaveTarget
```

**Image Processing Pipeline**

Sources: [g4f/image/__init__.py:63-99](), [g4f/image/__init__.py:334-363]()

### to_image() Function

The `to_image()` function converts any input (bytes, data URI, string) to a PIL Image object [g4f/image/__init__.py:63-99](). It includes specialized support for SVG images using the `cairosvg` package [g4f/image/__init__.py:80-89]().

### Thumbnail Generation

During file upload, the system generates thumbnails to optimize client-side rendering. This is managed via `copy_media()` when the `thumbnail` flag is set [g4f/image/copy_images.py:158-160]().

For details, see [Image Processing Pipeline](#10.3).

---

## File Processing & Document Handling

The file processing subsystem extracts text content from various document formats for use as context in conversations.

### Supported File Types

The system supports a wide range of document formats including PDF, DOCX, ODT, EPUB, XLSX, and HTML [g4f/tools/files.py:118-157]().

### stream_read_files() Function

The `stream_read_files()` function provides format-specific extraction [g4f/tools/files.py:189-241]():
- **PDF**: Uses `PyPDF2`, `pdfplumber`, or `pdfminer` [g4f/tools/files.py:221-234]().
- **DOCX**: Uses `python-docx` or `docx2txt` [g4f/tools/files.py:235-240]().
- **ZIP**: Recursively extracts and processes supported files [g4f/tools/files.py:199-219]().

For details, see [File Processing & Document Handling](#10.4).

---

## Media Storage

The media storage subsystem manages persistent storage of generated and uploaded media files.

### Storage Locations

The system uses multiple storage directories [g4f/image/copy_images.py:23-31]():
- **`generated_images/`** or **`generated_media/`**: Primary storage for generated content.
- **`.buckets/`**: Storage for user-uploaded files associated with a session, managed via `get_bucket_dir()` [g4f/tools/files.py:88]().

### copy_media() Function

The `copy_media()` function downloads and stores images locally with secure filenames [g4f/image/copy_images.py:138-155](). It handles parallel downloads using an `aiohttp` session and ensures the target directory exists [g4f/image/copy_images.py:164-169]().

For details, see [Media Storage](#10.5).

---

## Media Upload Flows

The system supports multiple media upload patterns, including bucket-based uploads and provider-specific protocols.

### Bucket Upload Flow

```mermaid
sequenceDiagram
    participant Client
    participant UploadAPI as "POST /backend-api/v2/files"
    participant Bucket as "get_bucket_dir()"
    participant Files as "g4f.tools.files"
    
    Client->>UploadAPI: Upload files (multipart)
    UploadAPI->>Bucket: Save original media
    UploadAPI->>Files: stream_read_files()
    Files-->>UploadAPI: Extracted Text
    UploadAPI-->>Client: {bucket_id, files, media}
```

**Bucket File Upload Sequence**

Sources: [g4f/tools/files.py:189-207](), [g4f/image/copy_images.py:138-155]()

### save_response_media() Function

The `save_response_media()` function handles the storage of media returned by providers, creating `AudioResponse`, `VideoResponse`, or `ImageResponse` objects with local `/media/` paths [g4f/image/copy_images.py:68-121]().

### Provider-Specific Flows
Providers like `OperaAria` implement custom `_upload_file` methods to handle binary data transmission to their specific API endpoints [g4f/Provider/OperaAria.py:193-210](). Other providers like `Video` utilize `RequestConfig.search_flim` to retrieve media URLs based on prompts [g4f/Provider/needs_auth/Video.py:60-123]().

For details, see [Media Upload Flows](#10.6).

---

## Summary

The media and file processing subsystem provides comprehensive handling of images, audio, video, and documents throughout the g4f platform:

- **Media Type System**: Detects and validates file formats using extensions and magic numbers.
- **Response Types**: Structured classes for different media outputs.
- **Image Processing**: Pipeline for orientation correction and format conversion.
- **Document Processing**: Extracts text from PDFs, Office docs, and archives.
- **Storage**: Managed directory structure for generated and uploaded content.
- **Upload Flows**: Supports bucket-based context and provider-specific media inputs.

---

