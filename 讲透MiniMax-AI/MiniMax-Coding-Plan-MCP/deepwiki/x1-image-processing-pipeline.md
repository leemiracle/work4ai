<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Coding-Plan-MCP · extra page Image Processing Pipeline · fetched 2026-12-14 -->

# Image Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [minimax_mcp/server.py](minimax_mcp/server.py)
- [minimax_mcp/utils.py](minimax_mcp/utils.py)

</details>



## Purpose and Scope

This document describes the image processing pipeline used by the `understand_image` tool to prepare images for analysis by the Minimax VLM API. The pipeline handles input normalization, format detection, and base64 encoding to ensure that images from various sources (HTTP URLs, local files, or pre-encoded data) are converted to a standardized format.

For information about the overall `understand_image` tool functionality and API call flow, see [understand_image Tool](#4.2) and [understand_image API Call Flow](#4.2.2).

**Sources:** [minimax_mcp/server.py:131-169](), [minimax_mcp/utils.py:9-84]()

---

## Pipeline Overview

The image processing pipeline is implemented primarily in the `process_image_url` function and is invoked by the `understand_image` tool before making VLM API calls. The pipeline performs three main functions:

1. **Input Normalization**: Strips special prefixes and validates input format
2. **Source Detection**: Determines whether the input is a URL, local file, or base64 data URL
3. **Base64 Encoding**: Converts images to standardized `data:image/{format};base64,{data}` format

**Diagram: Image Processing Pipeline Flow**

```mermaid
flowchart TB
    Input["image_source parameter<br/>(from understand_image call)"]
    
    StripPrefix["Strip @ prefix<br/>utils.py:28-29"]
    
    CheckFormat{"Input format?<br/>utils.py:32-36"}
    
    DataURL["data: prefix detected"]
    Passthrough["Return as-is<br/>utils.py:33"]
    
    HttpURL["http:// or https:// detected"]
    DownloadImage["requests.get(image_url)<br/>utils.py:38-39"]
    DetectHTTP["Detect format from<br/>Content-Type header<br/>utils.py:43-52"]
    EncodeHTTP["base64.b64encode<br/>utils.py:55"]
    FormatHTTP["Build data URL<br/>utils.py:56"]
    
    LocalFile["Local file path"]
    CheckExists["os.path.exists check<br/>utils.py:63-64"]
    ReadFile["Read file binary<br/>utils.py:67-68"]
    DetectLocal["Detect format from<br/>file extension<br/>utils.py:70-77"]
    EncodeLocal["base64.b64encode<br/>utils.py:79"]
    FormatLocal["Build data URL<br/>utils.py:80"]
    
    Output["Return base64 data URL<br/>data:image/{format};base64,{data}"]
    
    Input --> StripPrefix
    StripPrefix --> CheckFormat
    
    CheckFormat -->|"startswith('data:')"| DataURL
    DataURL --> Passthrough
    Passthrough --> Output
    
    CheckFormat -->|"startswith('http://', 'https://')"| HttpURL
    HttpURL --> DownloadImage
    DownloadImage --> DetectHTTP
    DetectHTTP --> EncodeHTTP
    EncodeHTTP --> FormatHTTP
    FormatHTTP --> Output
    
    CheckFormat -->|"else"| LocalFile
    LocalFile --> CheckExists
    CheckExists --> ReadFile
    ReadFile --> DetectLocal
    DetectLocal --> EncodeLocal
    EncodeLocal --> FormatLocal
    FormatLocal --> Output
```

**Sources:** [minimax_mcp/utils.py:9-84](), [minimax_mcp/server.py:141-142]()

---

## Input Types and Handling

The pipeline accepts three distinct input types, each requiring different processing strategies:

| Input Type | Format | Example | Processing Method |
|------------|--------|---------|-------------------|
| HTTP/HTTPS URL | `http://` or `https://` prefix | `https://example.com/image.jpg` | Download via `requests.get`, convert to base64 |
| Base64 Data URL | `data:` prefix | `data:image/png;base64,iVBORw0KGgo...` | Pass through without modification |
| Local File Path | No prefix or filesystem path | `/Users/name/photo.png` or `images/pic.jpg` | Read file, convert to base64 |

### Special Prefix Handling

The pipeline automatically strips the `@` prefix if present at the beginning of the input. This prefix is commonly added by certain MCP clients when referencing file paths.

```
Input:  "@/Users/username/image.png"
After:  "/Users/username/image.png"
```

**Implementation:** [minimax_mcp/utils.py:28-29]()

**Sources:** [minimax_mcp/utils.py:27-29](), [minimax_mcp/server.py:121-124]()

---

## Format Detection Mechanisms

The pipeline employs two different strategies for detecting image format, depending on the input source:

**Diagram: Format Detection Strategy**

```mermaid
flowchart LR
    subgraph "HTTP/HTTPS Source"
        HTTPInput["HTTP URL"]
        ContentType["Read Content-Type<br/>response header"]
        ParseCT["Parse MIME type<br/>utils.py:43-49"]
        HTTPFormat["Set image_format<br/>jpeg, png, or webp"]
    end
    
    subgraph "Local File Source"
        LocalInput["Local file path"]
        Extension["Extract file extension"]
        ParseExt["Check extension<br/>utils.py:72-77"]
        LocalFormat["Set image_format<br/>jpeg, png, or webp"]
    end
    
    HTTPInput --> ContentType
    ContentType --> ParseCT
    ParseCT --> HTTPFormat
    
    LocalInput --> Extension
    Extension --> ParseExt
    ParseExt --> LocalFormat
    
    HTTPFormat --> DefaultJPEG["Default to 'jpeg'<br/>if unrecognized"]
    LocalFormat --> DefaultJPEG
```

### HTTP/HTTPS Format Detection

For remote images, the pipeline inspects the `Content-Type` header from the HTTP response:

**Detection Logic:** [minimax_mcp/utils.py:43-52]()

```
Content-Type: image/jpeg  → format = 'jpeg'
Content-Type: image/png   → format = 'png'
Content-Type: image/webp  → format = 'webp'
Content-Type: (other)     → format = 'jpeg' (default)
```

### Local File Format Detection

For local files, the pipeline examines the file extension:

**Detection Logic:** [minimax_mcp/utils.py:71-77]()

```
.png           → format = 'png'
.webp          → format = 'webp'
.jpg or .jpeg  → format = 'jpeg'
(other)        → format = 'jpeg' (default)
```

**Supported Formats:** Only JPEG, PNG, and WebP are officially supported by the Minimax VLM API.

**Sources:** [minimax_mcp/utils.py:43-77](), [minimax_mcp/server.py:111]()

---

## Base64 Encoding Process

All images, regardless of source, are converted to a standardized base64 data URL format before being sent to the VLM API.

**Diagram: Base64 Encoding Components**

```mermaid
flowchart TB
    subgraph "Input: Binary Image Data"
        HTTPData["image_response.content<br/>utils.py:40"]
        FileData["open(image_url, 'rb').read()<br/>utils.py:67-68"]
    end
    
    subgraph "Encoding Process"
        Binary["Raw binary bytes"]
        B64Encode["base64.b64encode(image_data)<br/>utils.py:55, 79"]
        Decode["decode('utf-8')<br/>Convert bytes to string"]
        B64String["Base64 string"]
    end
    
    subgraph "Data URL Construction"
        Format["image_format variable<br/>(jpeg, png, or webp)"]
        Template["f-string template<br/>data:image/{format};base64,{data}"]
        DataURL["Complete data URL<br/>utils.py:56, 80"]
    end
    
    HTTPData --> Binary
    FileData --> Binary
    
    Binary --> B64Encode
    B64Encode --> Decode
    Decode --> B64String
    
    B64String --> Template
    Format --> Template
    Template --> DataURL
```

### Encoding Implementation

The base64 encoding follows a consistent pattern for both HTTP and local file sources:

1. **Read binary data**: Image content as raw bytes
2. **Encode to base64**: `base64.b64encode(image_data)` produces base64-encoded bytes
3. **Decode to string**: `.decode('utf-8')` converts bytes to UTF-8 string
4. **Format as data URL**: Combine with format and prefix

**Example Output Format:**
```
data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==
```

**Sources:** [minimax_mcp/utils.py:55-56](), [minimax_mcp/utils.py:79-80]()

---

## Error Handling

The pipeline implements comprehensive error handling for each input type:

| Error Condition | Exception Type | Trigger Location | Error Message |
|----------------|----------------|------------------|---------------|
| HTTP download failure | `MinimaxRequestError` | [utils.py:58-59]() | `"Failed to download image from URL: {error}"` |
| Local file not found | `MinimaxRequestError` | [utils.py:63-64]() | `"Local image file does not exist: {path}"` |
| File read failure | `MinimaxRequestError` | [utils.py:82-83]() | `"Failed to read local image file: {error}"` |

**Diagram: Error Handling Flow**

```mermaid
flowchart TB
    HTTPDownload["requests.get(image_url)"]
    HTTPCheck{"Success?"}
    HTTPError["raise MinimaxRequestError<br/>utils.py:59"]
    
    FileCheck["os.path.exists(image_url)"]
    ExistsCheck{"File exists?"}
    NotFoundError["raise MinimaxRequestError<br/>utils.py:64"]
    
    FileRead["open(image_url, 'rb')"]
    ReadCheck{"Success?"}
    IOError["raise MinimaxRequestError<br/>utils.py:83"]
    
    Success["Return base64 data URL"]
    
    HTTPDownload --> HTTPCheck
    HTTPCheck -->|"No"| HTTPError
    HTTPCheck -->|"Yes"| Success
    
    FileCheck --> ExistsCheck
    ExistsCheck -->|"No"| NotFoundError
    ExistsCheck -->|"Yes"| FileRead
    
    FileRead --> ReadCheck
    ReadCheck -->|"No"| IOError
    ReadCheck -->|"Yes"| Success
```

### Error Propagation

Errors raised by `process_image_url` are caught by the `understand_image` tool and converted to `TextContent` responses:

**Error Handling:** [minimax_mcp/server.py:165-169]()

```
try:
    processed_image_url = process_image_url(image_source)
    # ... API call ...
except MinimaxAPIError as e:
    return TextContent(type="text", text=f"Failed to perform VLM analysis: {str(e)}")
```

**Sources:** [minimax_mcp/utils.py:58-83](), [minimax_mcp/server.py:165-169]()

---

## Integration with understand_image Tool

The `process_image_url` function is invoked as a preprocessing step within the `understand_image` tool implementation:

**Diagram: Integration Points**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "understand_image tool<br/>server.py:131-169"
    participant Utils as "process_image_url<br/>utils.py:9-84"
    participant API as "MinimaxAPIClient"
    participant VLM as "Minimax VLM API"
    
    Client->>Tool: "Call with prompt + image_source"
    
    Tool->>Tool: "Validate inputs<br/>server.py:136-139"
    
    Tool->>Utils: "process_image_url(image_source)<br/>server.py:142"
    
    Utils->>Utils: "Strip @ prefix"
    Utils->>Utils: "Detect input type"
    
    alt "HTTP/HTTPS URL"
        Utils->>Utils: "Download image"
        Utils->>Utils: "Detect format from Content-Type"
    else "Local file"
        Utils->>Utils: "Read file"
        Utils->>Utils: "Detect format from extension"
    else "Base64 data URL"
        Utils->>Utils: "Pass through"
    end
    
    Utils->>Utils: "Base64 encode (if needed)"
    Utils-->>Tool: "Return data URL"
    
    Tool->>Tool: "Build payload<br/>server.py:145-148"
    Tool->>API: "post('/v1/coding_plan/vlm', json=payload)<br/>server.py:151"
    API->>VLM: "HTTP POST with image_url field"
    VLM-->>API: "Response with content field"
    API-->>Tool: "response_data"
    
    Tool->>Tool: "Extract content<br/>server.py:154"
    Tool-->>Client: "TextContent with analysis"
```

### Payload Construction

The output from `process_image_url` is used directly in the VLM API payload:

**Payload Structure:** [minimax_mcp/server.py:145-148]()

```python
payload = {
    "prompt": prompt,                      # User-provided analysis prompt
    "image_url": processed_image_url       # Base64 data URL from pipeline
}
```

The `image_url` field always contains a base64 data URL in the format `data:image/{format};base64,{data}`, regardless of the original input source.

**Sources:** [minimax_mcp/server.py:141-151](), [minimax_mcp/utils.py:9-84]()

---

## Pipeline Characteristics

### Performance Considerations

| Input Type | Processing Cost | Network Latency | Memory Usage |
|------------|----------------|-----------------|--------------|
| Base64 Data URL | Minimal (pass-through) | None | Low |
| HTTP/HTTPS URL | Moderate (download + encode) | Variable | Moderate |
| Local File | Low (read + encode) | None | Moderate |

### Design Decisions

1. **Standardization**: All images are converted to base64 data URLs to provide a consistent API contract
2. **Format Detection**: Two-strategy approach (header vs extension) handles diverse input sources
3. **Error Isolation**: `MinimaxRequestError` exceptions clearly distinguish client-side processing errors from API errors
4. **Prefix Stripping**: Automatic `@` removal handles quirks from specific MCP client implementations

**Sources:** [minimax_mcp/utils.py:9-84](), [minimax_mcp/server.py:131-169]()

---

