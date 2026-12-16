<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 6 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the high-level architecture of LibreTranslate, detailing the core components and their interactions within the system. It provides a technical overview of how the translation service is structured, from handling API requests to executing translations.

For installation options and deployment details, see [Installation and Deployment](#3). For API endpoints documentation, see [API Reference](#2).

## Core Architecture

LibreTranslate follows a client-server architecture that centers around a Flask-based API server. The system is designed to be modular, with clear separation of concerns between API handling, translation logic, and frontend presentation.

```mermaid
graph TD
    Client["Client (Web/API)"] -->|"HTTP Requests"| APIServer

    subgraph "LibreTranslate Core"
        APIServer["Flask API Server"] --> Init["Initialization System"]
        Init -->|"Loads"| Models[("Language Models")]
        
        APIServer --> RateLimit["Rate Limiter"]
        APIServer --> Auth["API Key Authentication"]
        APIServer --> LangDetect["Language Detection"]
        APIServer --> TransEngine["Translation Engine"]
        APIServer --> FileProc["File Processing"]
        
        RateLimit -->|"Uses"| Storage["Shared Storage"]
        Auth -->|"Uses"| ApiKeysDB[("API Keys Database")]
        
        TransEngine -->|"Uses"| Models
        LangDetect -->|"Uses"| DetectorLib["Detector Libraries"]
    end

    subgraph "Frontend"
        APIServer --> WebUI["Vue.js Web UI"]
    end

    subgraph "Optional Components"
        APIServer -.->|"Optional"| Metrics["Prometheus Metrics"]
        APIServer -.->|"Optional"| Suggestions["Suggestions System"]
    end
```

Sources: [libretranslate/app.py:182-286](), [README.md:1-130]()

### Request Processing Flow

When a request comes to the LibreTranslate server, it follows a well-defined path from reception to response.

```mermaid
sequenceDiagram
    participant Client
    participant Flask as "Flask Application"
    participant AccessCheck as "Access Check"
    participant RateLimiter as "Rate Limiter"
    participant APIKeyValidator
    participant LangDetector as "Language Detector"
    participant Translator as "Translation Engine"
    participant Formatter as "Formatter"

    Client->>Flask: HTTP Request
    
    Note over Flask,AccessCheck: Pre-request processing
    Flask->>AccessCheck: apply @access_check decorator
    AccessCheck->>RateLimiter: Check for ban
    AccessCheck->>APIKeyValidator: Validate API key (if enabled)
    AccessCheck-->>Flask: Continue if allowed
    
    Note over Flask,Translator: Request handling
    Flask->>Flask: Parse request parameters
    alt If source language is "auto"
        Flask->>LangDetector: detect_languages()
        LangDetector-->>Flask: Return detected language
    end
    
    Flask->>Translator: Get translation model & translate
    
    alt If format is "html"
        Translator->>Formatter: Format HTML response
    else If format is "text"
        Translator->>Formatter: improve_translation_formatting()
    end
    
    Formatter-->>Flask: Return formatted translation
    
    Flask-->>Client: JSON Response
```

Sources: [libretranslate/app.py:320-396](), [libretranslate/app.py:520-774]()

## Key Components

### 1. Flask Application Server

The core of LibreTranslate is a Flask application that handles HTTP requests, dispatches them to the appropriate handlers, and returns responses. The application is created in `create_app()` and sets up all the routes and middleware.

Key features:
- Route handlers for translation endpoints
- API key validation and rate limiting
- Error handling and response formatting
- CORS support for cross-origin requests

Sources: [libretranslate/app.py:182-197](), [libretranslate/app.py:397-518]()

### 2. Translation Engine

The translation engine uses Argos Translate to perform translation between language pairs. Languages are loaded at application startup and accessible through the API.

```mermaid
graph TD
    subgraph "Translation Engine"
        LoadLang["load_languages()"]
        TranslateText["translate()"]
        ImproveFmt["improve_translation_formatting()"]
        
        LoadLang -->|"Returns"| Languages["Available Language Objects"]
        Languages -->|"Used by"| TranslateText
        TranslateText -->|"Post-process"| ImproveFmt
    end
    
    subgraph "Language Models"
        Languages -->|"Contains"| Models["Argos Translation Models"]
        Models -->|"Perform"| Translation["Translation"]
    end
    
    subgraph "Language Detection"
        DetectLang["detect_languages()"]
        DetectorClass["Detector class"]
        
        DetectLang -->|"Uses"| DetectorClass
        DetectorClass -->|"Uses"| LangDetect["langdetect library"]
        DetectorClass -->|"Uses"| LexiLang["lexilang library"]
    end
```

Sources: [libretranslate/language.py:1-49](), [libretranslate/language.py:50-106](), [libretranslate/detect.py:1-54]()

### 3. Authentication and Rate Limiting

LibreTranslate implements rate limiting and API key authentication to control resource usage.

- Rate limiting is applied based on IP address or API key
- API keys can be stored in a local database or fetched from a remote endpoint
- Different request limits can be set for authenticated vs. unauthenticated users

```mermaid
flowchart TD
    Request["Incoming Request"] --> RateCheck["Check Rate Limits"]
    
    RateCheck --> APIKeyCheck{"API Keys Enabled?"}
    
    APIKeyCheck -- "Yes" --> KeyPresent{"API Key Present?"}
    APIKeyCheck -- "No" --> IPLimit["Apply IP-based Limits"]
    
    KeyPresent -- "Yes" --> ValidKey{"Valid Key?"}
    KeyPresent -- "No" --> CheckOrigin{"Origin Restriction?"}
    
    ValidKey -- "Yes" --> KeyLimits["Apply Key-based Limits"]
    ValidKey -- "No" --> Reject["Reject Request"]
    
    CheckOrigin -- "Yes" --> CheckSecret{"Secret Match?"}
    CheckOrigin -- "No" --> IPLimit
    
    CheckSecret -- "Yes" --> IPLimit
    CheckSecret -- "No" --> Reject
    
    KeyLimits --> Process["Process Request"]
    IPLimit --> Process
```

Sources: [libretranslate/app.py:90-133](), [libretranslate/app.py:246-282](), [libretranslate/app.py:320-396]()

### 4. Language Detection

LibreTranslate uses a sophisticated system to detect the source language when "auto" is specified. It combines two libraries for better accuracy:

- For short texts (<20 chars), it primarily uses `lexilang`
- For longer texts, it uses `langdetect`
- Results are ranked by confidence scores

Sources: [libretranslate/detect.py:10-54](), [libretranslate/language.py:50-106]()

### 5. File Translation

LibreTranslate supports translating various file formats using the `argostranslatefiles` library. The process includes:

1. File upload handling
2. Format validation
3. File translation
4. Secure download link generation

Sources: [libretranslate/app.py:776-949]()

### 6. Frontend Web UI

The web UI is built with Vue.js and communicates with the backend API. It provides an intuitive interface for translation services.

```mermaid
graph TD
    subgraph "Frontend Components"
        App["Vue App Instance"]
        App --> TextInput["Text Input Area"]
        App --> LangSelector["Language Selector"]
        App --> TextOutput["Text Output Area"]
        App --> FileUpload["File Upload Component"]
        App --> APIClient["API Client"]
    end
    
    subgraph "API Endpoints"
        APIClient -->|"POST"| TranslateEndpoint["/translate"]
        APIClient -->|"POST"| FileEndpoint["/translate_file"]
        APIClient -->|"GET"| LanguagesEndpoint["/languages"]
        APIClient -->|"POST"| DetectEndpoint["/detect"]
        APIClient -->|"GET"| SettingsEndpoint["/frontend/settings"]
    end
    
    subgraph "Server Response"
        TranslateEndpoint --> TransResult["Translation Result"]
        FileEndpoint --> FileURL["File Download URL"]
        LanguagesEndpoint --> LangList["Languages List"]
        DetectEndpoint --> DetectedLang["Detected Language"]
        SettingsEndpoint --> UISettings["UI Settings"]
    end
```

Sources: [libretranslate/app.py:414-471](), [libretranslate/app.py:1042-1110]()

## Configuration and Extensibility

LibreTranslate offers numerous configuration options to adapt to different deployment scenarios.

### Command Line Arguments and Environment Variables

The application can be configured through command-line arguments or environment variables. These control aspects like:

- Host and port binding
- Rate limits and character limits
- API key requirements
- Feature toggles (metrics, file translation, web UI)

| Category | Example Parameters | Description |
|----------|-------------------|-------------|
| Network | `--host`, `--port` | Control server binding |
| Limits | `--req-limit`, `--char-limit`, `--batch-limit` | Control usage limitations |
| Authentication | `--api-keys`, `--require-api-key-origin` | Control API key requirements |
| Features | `--disable-files-translation`, `--metrics` | Toggle features on/off |
| Frontend | `--frontend-language-source`, `--frontend-timeout` | Control UI behavior |

Sources: [README.md:185-231]()

### Storage and State Management

LibreTranslate uses different storage mechanisms for different types of data:

- Language models are stored on disk in the user's home directory
- API keys can be stored in a SQLite database or retrieved from a remote server
- Rate limiting data can be stored in memory or using Redis
- Temporary files for translation are stored in the system temp directory

Sources: [libretranslate/app.py:62-68](), [libretranslate/app.py:244-249](), [README.md:244-255]()

## Deployment Architecture

LibreTranslate supports multiple deployment configurations to accommodate different use cases.

```mermaid
flowchart TD
    Source["LibreTranslate Source Code"]
    
    Source --> PipInstall["pip install libretranslate"]
    Source --> DockerBuild["Docker Build"]
    
    PipInstall --> DirectRun["Direct Run\nlibretranslate [args]"]
    PipInstall --> WSGIDeploy["WSGI Deployment\nwith Gunicorn"]
    
    DockerBuild --> StandardDocker["Standard x86 Container"]
    DockerBuild --> ARMDocker["ARM Container"]
    DockerBuild --> CUDADocker["CUDA-enabled Container"]
    
    StandardDocker --> DockerRun["Docker Run"]
    ARMDocker --> DockerRun
    CUDADocker --> DockerRun
    
    DockerRun --> K8sDeploy["Kubernetes Deployment"]
    
    K8sDeploy --> HelmChart["Helm Chart Deployment"]
    
    subgraph "Deployment Options"
        DirectRun
        WSGIDeploy
        DockerRun
        K8sDeploy
        HelmChart
    end
```

Sources: [README.md:132-184](), [README.md:259-290]()

### Multi-node and Scaling Considerations

LibreTranslate can be deployed in multi-node configurations with considerations for:

- Shared storage for rate limiting data
- Primary/secondary node designation
- Stateless design for horizontal scaling

Sources: [README.md:225-229]()

## Internationalization System

LibreTranslate supports internationalization (i18n) for its web UI, allowing the interface to be presented in multiple languages.

```mermaid
graph TD
    subgraph "i18n Components"
        FlaskBabel["Flask-Babel"]
        Gettext["gettext Functions"]
        Locales["locale Files"]
        Templates["Jinja Templates"]
    end
    
    subgraph "Localization Flow"
        LocaleCodes["get_available_locale_codes()"]
        LocaleCodes --> CurrentLocale["get_locale()"]
        CurrentLocale --> RenderTemp["render_template()"]
        RenderTemp -->|"Uses"| Gettext
        Gettext -->|"Loads from"| Locales
    end
    
    subgraph "Template Rendering"
        Templates -->|"Contains"| TranslateTags["{{ _('text') }}"]
        TranslateTags -->|"Replaced with"| TranslatedText["Localized Text"]
    end
```

Sources: [libretranslate/app.py:24-35](), [README.md:448-501]()

## Metrics and Monitoring

When enabled with the `--metrics` flag, LibreTranslate exposes Prometheus-compatible metrics for monitoring system performance.

Key metrics include:
- Request counts and durations
- Requests in flight
- Status codes

Sources: [libretranslate/app.py:291-319](), [README.md:330-369]()

## Extension Points

LibreTranslate can be extended in several ways:

1. **Language Models**: New translation models can be added using tools like Locomotive or Argos Train
2. **API Bindings**: Language-specific clients can be created to interact with the API
3. **Custom Deployments**: Various deployment configurations can be set up for specific needs

Sources: [README.md:439-447](), [README.md:372-388]()

## Security Considerations

LibreTranslate includes several security features:

- API key validation to control access
- Rate limiting to prevent abuse
- Path traversal checks for file operations
- Options for securing metrics endpoints

Sources: [libretranslate/app.py:320-366](), [libretranslate/app.py:934-938]()

---

