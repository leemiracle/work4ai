<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 2 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This document provides a comprehensive reference for LibreTranslate's REST API endpoints, parameters, and response formats. For information about installation and deployment options, see [Installation and Deployment](#3), and for details on the architecture, see [Architecture](#6).

## Overview

LibreTranslate provides a RESTful API that allows developers to integrate free and open-source machine translation capabilities into their applications. The API supports text translation, language detection, file translation, and user feedback mechanisms.

```mermaid
graph TD
    Client["Client Application"]
    
    subgraph "LibreTranslate API Endpoints"
        Translate["/translate (POST)"]
        TranslateFile["/translate_file (POST)"]
        DownloadFile["/download_file/:filename (GET)"]
        Detect["/detect (POST)"]
        Languages["/languages (GET)"]
        Suggest["/suggest (POST)"]
        Settings["/frontend/settings (GET)"]
    end
    
    Client --> Translate
    Client --> TranslateFile
    Client --> DownloadFile
    Client --> Detect
    Client --> Languages
    Client --> Suggest
    Client --> Settings
    
    TranslateFile --> DownloadFile

    subgraph "Core Services"
        Translate --> TranslationEngine["Translation Engine"]
        TranslateFile --> FileProcessor["File Processor"]
        Detect --> LanguageDetector["detect_languages()"]
        Languages --> LanguageLoader["load_languages()"]
        Suggest --> SuggestionsDB["SuggestionsDatabase"]
    end
    
    subgraph "Authentication & Limits"
        APIKeys["api_keys_db"]
        RateLimiter["Limiter"]
        Translate --> APIKeys
        Translate --> RateLimiter
        TranslateFile --> APIKeys
        TranslateFile --> RateLimiter
        Detect --> APIKeys
        Detect --> RateLimiter
    end
```

Sources: [libretranslate/app.py:474-505](), [libretranslate/app.py:520-774](), [libretranslate/app.py:776-949](), [libretranslate/app.py:951-1040](), [libretranslate/app.py:1042-1121](), [libretranslate/app.py:1123-1204]()

## Authentication and Rate Limiting

LibreTranslate supports API key authentication and rate limiting to control resource usage.

### API Keys

API keys can be enabled on the server with the `--api-keys` flag. When enabled, keys can provide:

1. Authentication for API access
2. Custom rate limits for different users
3. Custom character limits for different users

API keys can be passed as:
- `api_key` parameter in the request body for JSON POST requests
- `api_key` parameter in the form data for form POST requests
- `api_key` query parameter for GET requests

```mermaid
flowchart TD
    Request["API Request"] --> KeyCheck["get_req_api_key()"]
    KeyCheck --> ValidKey{"API key valid?"}
    
    ValidKey -->|"Yes"| CustomLimits["Apply custom limits\nfrom api_keys_db"]
    
    ValidKey -->|"No"| OriginCheck{"--require-api-key-origin\nenabled?"}
    OriginCheck -->|"Yes"| OriginMatch{"Origin matches\nallowed pattern?"}
    
    OriginMatch -->|"No"| SecretCheck{"--require-api-key-secret\nenabled?"}
    OriginMatch -->|"Yes"| DefaultLimits
    
    SecretCheck -->|"Yes"| SecretMatch{"Secret matches?"}
    SecretCheck -->|"No"| DefaultLimits
    
    SecretMatch -->|"No"| Reject["403: Invalid API key"]
    SecretMatch -->|"Yes"| DefaultLimits["Apply default\nrate limits"]
    
    CustomLimits --> ProcessRequest["Process API request"]
    DefaultLimits --> ProcessRequest
```

Sources: [libretranslate/app.py:71-78](), [libretranslate/app.py:106-132](), [libretranslate/app.py:244-282](), [libretranslate/app.py:320-366]()

### Rate Limiting

Rate limits can be configured at multiple levels:

1. Requests per minute (default limit)
2. Requests per hour (with decay over multiple hours)
3. Requests per day

The server can apply different rate limits to different API keys. When a rate limit is exceeded, the server responds with a 429 HTTP status code.

Sources: [libretranslate/app.py:135-162](), [libretranslate/app.py:269-278](), [libretranslate/app.py:405-408]()

## Endpoints

### Translation Endpoints

#### `/translate` (POST)

Translates text from one language to another.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| q | string or array | Yes | Text(s) to translate |
| source | string | Yes | Source language code (or "auto" for automatic detection) |
| target | string | Yes | Target language code |
| format | string | No | Format of source text: "text" (default) or "html" |
| api_key | string | No* | API key (if required by server) |
| alternatives | integer | No | Number of alternative translations to return (default: 0) |

*Required if the server is configured to require API keys.

**Response Format:**

For a single text:
```json
{
  "translatedText": "¡Hola!",
  "detectedLanguage": {  // Only present if source="auto"
    "confidence": 83,
    "language": "it"
  },
  "alternatives": [  // Only present if alternatives > 0
    "Salve",
    "Pronto"
  ]
}
```

For batch translation (array input):
```json
{
  "translatedText": [
    "Hola",
    "mundo"
  ],
  "detectedLanguage": [  // Only present if source="auto"
    {
      "confidence": 83,
      "language": "en"
    },
    {
      "confidence": 83,
      "language": "en"
    }
  ],
  "alternatives": [  // Only present if alternatives > 0
    ["Alternative1", "Alternative2"],
    ["Alternative1", "Alternative2"]
  ]
}
```

**Error Responses:**
- 400: Invalid request (missing parameters, unsupported language, etc.)
- 403: Invalid API key or access denied
- 429: Rate limit exceeded
- 500: Internal server error

Sources: [libretranslate/app.py:520-774]()

#### `/translate_file` (POST)

Translates a file from one language to another.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| file | file | Yes | File to translate |
| source | string | Yes | Source language code (or "auto" for automatic detection) |
| target | string | Yes | Target language code |
| api_key | string | No* | API key (if required by server) |

*Required if the server is configured to require API keys.

**Response Format:**
```json
{
  "translatedFileUrl": "https://server/download_file/filename"
}
```

**Error Responses:**
- 400: Invalid request (missing file, unsupported language or format, etc.)
- 403: Invalid API key, access denied, or file translation disabled
- 429: Rate limit exceeded
- 500: Internal server error

Sources: [libretranslate/app.py:776-922]()

#### `/download_file/<filename>` (GET)

Downloads a translated file.

**Parameters:**
- `filename`: Path parameter identifying the translated file

**Response:**
- The translated file as an attachment

**Error Responses:**
- 400: Invalid filename
- 404: File not found
- 403: File translation disabled

Sources: [libretranslate/app.py:924-949]()

### Language Management

#### `/languages` (GET)

Retrieves the list of supported languages and their translation targets.

**Parameters:** None

**Response Format:**
```json
[
  {
    "code": "en",
    "name": "English",
    "targets": ["es", "fr", "de", ...]
  },
  {
    "code": "es",
    "name": "Spanish",
    "targets": ["en", "fr", "de", ...]
  },
  ...
]
```

Sources: [libretranslate/app.py:474-505]()

#### `/detect` (POST)

Detects the language of a text.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| q | string | Yes | Text to detect |
| api_key | string | No* | API key (if required by server) |

*Required if the server is configured to require API keys.

**Response Format:**
```json
[
  {
    "confidence": 92,
    "language": "en"
  },
  {
    "confidence": 7,
    "language": "fr"
  },
  ...
]
```

**Error Responses:**
- 400: Invalid request (missing parameters)
- 403: Invalid API key or access denied
- 429: Rate limit exceeded
- 500: Internal server error

Sources: [libretranslate/app.py:951-1040]()

### Frontend Settings and Feedback

#### `/frontend/settings` (GET)

Retrieves frontend-specific settings.

**Parameters:** None

**Response Format:**
```json
{
  "charLimit": 5000,
  "frontendTimeout": 500,
  "apiKeys": true,
  "keyRequired": true,
  "suggestions": true,
  "filesTranslation": true,
  "supportedFilesFormat": [".txt", ".docx", ".pptx", ...],
  "language": {
    "source": {
      "code": "auto",
      "name": "Auto Detect"
    },
    "target": {
      "code": "en",
      "name": "English"
    }
  }
}
```

Sources: [libretranslate/app.py:1042-1121]()

#### `/suggest` (POST)

Submits a suggestion to improve a translation.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| q | string | Yes | Original text |
| s | string | Yes | Suggested translation |
| source | string | Yes | Source language code |
| target | string | Yes | Target language code |

**Response Format:**
```json
{
  "success": true
}
```

**Error Responses:**
- 400: Invalid request (missing parameters)
- 403: Suggestions are disabled
- 500: Internal server error

Sources: [libretranslate/app.py:1123-1204]()

## Request Flow

The following diagram illustrates how a translation request is processed through the LibreTranslate API:

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Server"
    participant RateLimiter as "Rate Limiter"
    participant Auth as "API Key Validator"
    participant Detector as "Language Detector"
    participant Engine as "Translation Engine"
    
    Client->>API: POST /translate with params
    
    API->>RateLimiter: Check rate limits
    alt If rate limit exceeded
        RateLimiter-->>API: 429 Too Many Requests
        API-->>Client: Error Response
    else Continue
        API->>Auth: Validate API key (if required)
        alt If invalid key
            Auth-->>API: 403 Forbidden
            API-->>Client: Error Response
        else Continue
            alt If source="auto"
                API->>Detector: detect_languages()
                Detector-->>API: Return detected language
            end
            
            API->>Engine: Request translation
            Engine-->>API: Return translated text
            
            alt If format="html"
                API->>API: Preserve HTML structure with translate_html()
            end
            
            API-->>Client: JSON with translatedText
        end
    end
```

Sources: [libretranslate/app.py:520-774](), [libretranslate/app.py:320-366]()

## API Usage Examples

### Basic Translation

```javascript
const res = await fetch("https://libretranslate.com/translate", {
  method: "POST",
  body: JSON.stringify({
    q: "Hello!",
    source: "en",
    target: "es",
  }),
  headers: { "Content-Type": "application/json" },
});

console.log(await res.json());
// {
//     "translatedText": "¡Hola!"
// }
```

### Auto Language Detection

```javascript
const res = await fetch("https://libretranslate.com/translate", {
  method: "POST",
  body: JSON.stringify({
    q: "Ciao!",
    source: "auto",
    target: "en",
  }),
  headers: { "Content-Type": "application/json" },
});

console.log(await res.json());
// {
//     "detectedLanguage": {
//         "confidence": 83,
//         "language": "it"
//     },
//     "translatedText": "Bye!"
// }
```

### HTML Translation

```javascript
const res = await fetch("https://libretranslate.com/translate", {
  method: "POST",
  body: JSON.stringify({
    q: '<p class="green">Hello!</p>',
    source: "en",
    target: "es",
    format: "html",
  }),
  headers: { "Content-Type": "application/json" },
});

console.log(await res.json());
// {
//     "translatedText": "<p class=\"green\">¡Hola!</p>"
// }
```

### Batch Translation

```javascript
const res = await fetch("https://libretranslate.com/translate", {
  method: "POST",
  body: JSON.stringify({
    q: ["Hello", "world"],
    source: "en",
    target: "es",
  }),
  headers: { "Content-Type": "application/json" },
});

console.log(await res.json());
// {
//     "translatedText": [
//         "Hola",
//         "mundo"
//     ]
// }
```

### Alternative Translations

```javascript
const res = await fetch("https://libretranslate.com/translate", {
  method: "POST",
  body: JSON.stringify({
    q: "Hello",
    source: "en",
    target: "it",
    alternatives: 3,
  }),
  headers: { "Content-Type": "application/json" },
});

console.log(await res.json());
// {
//     "alternatives": [
//         "Salve",
//         "Pronto"
//     ],
//     "translatedText": "Ciao"
// }
```

Sources: [README.md:13-130]()

## API Specification

The LibreTranslate API specification is available in Swagger/OpenAPI format, which provides a detailed, interactive documentation of all endpoints.

To access the Swagger UI:
1. Navigate to `/docs` on your LibreTranslate instance
2. The raw API specification is available at `/spec`

Sources: [libretranslate/app.py:1222-1248]()

---

