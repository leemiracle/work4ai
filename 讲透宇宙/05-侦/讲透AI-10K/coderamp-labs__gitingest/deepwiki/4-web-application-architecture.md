<!-- source: DeepWiki mcp.deepwiki.com · repo coderamp-labs/gitingest · page 4 Web Application Architecture · fetched 2026-11-19 -->

# Web Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/main.py](src/server/main.py)
- [src/server/models.py](src/server/models.py)
- [src/server/query_processor.py](src/server/query_processor.py)
- [src/server/server_config.py](src/server/server_config.py)
- [src/server/server_utils.py](src/server/server_utils.py)

</details>



This document covers the architecture and components of the FastAPI-based web application that provides the browser-accessible interface for gitingest. The web application serves as one of the four main user interfaces in the gitingest system, offering form-based repository ingestion and results display.

For information about the core processing pipeline that the web application uses, see [Core Processing Pipeline](#3). For details about the CLI interface, see [Command Line Interface](#2.1). For browser extension integration, see [Browser Extensions](#2.3).

## System Overview

The web application follows a modern client-server architecture with a FastAPI backend serving both API endpoints and rendered HTML templates. The system processes user input through a multi-stage pipeline and returns formatted results optimized for LLM consumption.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client_Layer" ["Client Layer"]
        Browser["Browser"]
        Templates["Jinja2_Templates"]
        JavaScript["JavaScript_Utils"]
        CSS["Static_Assets"]
    end
    
    subgraph "Server_Layer" ["Server Layer"]
        FastAPI["FastAPI_App"]
        Routers["API_Routers"]
        Middleware["Middleware_Stack"]
        StaticFiles["StaticFiles_Mount"]
    end
    
    subgraph "Processing_Layer" ["Processing Layer"]
        QueryProcessor["query_processor.py"]
        EntryPoint["entrypoint.py"]
        CoreEngine["Core_Processing_Engine"]
    end
    
    subgraph "External_Services" ["External Services"]
        GitHub["GitHub_API"]
        GitRepos["Git_Repositories"]
    end
    
    Browser --> Templates
    Templates --> JavaScript
    JavaScript --> FastAPI
    FastAPI --> Routers
    Routers --> QueryProcessor
    QueryProcessor --> EntryPoint
    EntryPoint --> CoreEngine
    CoreEngine --> GitHub
    CoreEngine --> GitRepos
    FastAPI --> Middleware
    FastAPI --> StaticFiles
    StaticFiles --> CSS
    
    Templates --> Browser
    JavaScript --> Browser
    Routers --> Templates
```

**Sources:** [src/server/main.py:1-165](), [src/server/query_processor.py:1-205](), [src/static/js/utils.js:1-382]()

## Backend Server Architecture

The FastAPI application serves as the core web server, handling both API requests and template rendering. The server is configured with middleware for security, rate limiting, and static file serving.

### FastAPI Application Structure

```mermaid
graph TB
    subgraph "Application_Setup" ["Application Setup"]
        app["FastAPI(lifespan=lifespan)"]
        limiter["limiter_state"]
        middleware["TrustedHostMiddleware"]
        exception_handler["RateLimitExceeded_handler"]
    end
    
    subgraph "Router_System" ["Router System"]
        index_router["index_router"]
        ingest_router["ingest_router"] 
        dynamic_router["dynamic_router"]
    end
    
    subgraph "Static_System" ["Static System"]
        static_mount["StaticFiles(/static)"]
        static_dir["src/static/"]
        robots_txt["/robots.txt"]
        llms_txt["/llms.txt"]
    end
    
    subgraph "Health_System" ["Health System"]
        health_check["/health"]
        head_root["/"]
        openapi["/api"]
        swagger_ui["/docs"]
    end
    
    app --> limiter
    app --> middleware
    app --> exception_handler
    app --> index_router
    app --> ingest_router
    app --> dynamic_router
    app --> static_mount
    static_mount --> static_dir
    app --> robots_txt
    app --> llms_txt
    app --> health_check
    app --> head_root
    app --> openapi
    app --> swagger_ui
```

**Sources:** [src/server/main.py:22-46](), [src/server/main.py:162-164]()

### Core Endpoints

| Endpoint | Method | Purpose | Handler |
|----------|---------|---------|---------|
| `/` | GET | Main form page | `index_router` |
| `/api/ingest` | POST | Process repository requests | `ingest_router` |
| `/api/download/file/{ingest_id}` | GET | Download full digest | `dynamic_router` |
| `/health` | GET | Health check | `health_check()` |
| `/docs` | GET | API documentation | `custom_swagger_ui()` |
| `/api` | GET | OpenAPI schema | `openapi_json_get()` |

**Sources:** [src/server/main.py:48-158]()

## Frontend Components

The frontend consists of Jinja2 templates, JavaScript utilities, and static assets that provide an interactive user interface for repository ingestion.

### Template Architecture

```mermaid
graph TB
    subgraph "Template_Hierarchy" ["Template Hierarchy"]
        base_jinja["base.jinja"]
        navbar["navbar.jinja"]
        footer["footer.jinja"]
        git_form["git_form.jinja"]
        result["result.jinja"]
        components["tailwind_components.html"]
    end
    
    subgraph "JavaScript_Layer" ["JavaScript Layer"]
        utils_js["utils.js"]
        index_js["index.js"]
        posthog_js["posthog.js"]
    end
    
    subgraph "Static_Assets" ["Static Assets"]
        favicons["favicons/"]
        og_image["og-image.png"]
        robots["robots.txt"]
        llms["llms.txt"]
    end
    
    base_jinja --> navbar
    base_jinja --> footer
    base_jinja --> components
    base_jinja --> utils_js
    base_jinja --> index_js
    base_jinja --> posthog_js
    git_form --> base_jinja
    result --> base_jinja
    base_jinja --> favicons
    base_jinja --> og_image
```

**Sources:** [src/server/templates/base.jinja:1-71]()

### JavaScript Functionality

The client-side JavaScript provides interactive features for form submission, result display, and file selection.

```mermaid
graph TB
    subgraph "Form_Handling" ["Form Handling"]
        handleSubmit["handleSubmit()"]
        collectFormData["collectFormData()"]
        setButtonLoadingState["setButtonLoadingState()"]
    end
    
    subgraph "Result_Management" ["Result Management"]
        showLoading["showLoading()"]
        showResults["showResults()"]
        showError["showError()"]
        handleSuccessfulResponse["handleSuccessfulResponse()"]
    end
    
    subgraph "File_Operations" ["File Operations"]
        toggleFile["toggleFile()"]
        getFileName["getFileName()"]
        copyText["copyText()"]
        copyFullDigest["copyFullDigest()"]
        downloadFullDigest["downloadFullDigest()"]
    end
    
    subgraph "UI_Components" ["UI Components"]
        initializeSlider["initializeSlider()"]
        logSliderToSize["logSliderToSize()"]
        formatSize["formatSize()"]
        setupGlobalEnterHandler["setupGlobalEnterHandler()"]
    end
    
    handleSubmit --> collectFormData
    handleSubmit --> setButtonLoadingState
    handleSubmit --> showLoading
    handleSubmit --> handleSuccessfulResponse
    handleSuccessfulResponse --> showResults
    toggleFile --> getFileName
    copyText --> copyFullDigest
    downloadFullDigest --> copyFullDigest
    initializeSlider --> logSliderToSize
    initializeSlider --> formatSize
```

**Sources:** [src/static/js/utils.js:124-382]()

## Request Processing Flow

The web application processes repository ingestion requests through a structured pipeline that validates input, processes the repository, and returns formatted results.

### API Request Flow

```mermaid
sequenceDiagram
    participant Browser
    participant FastAPI
    participant QueryProcessor
    participant ParseQuery
    participant CloneRepo
    participant IngestQuery
    participant Response
    
    Browser->>FastAPI: POST /api/ingest
    FastAPI->>QueryProcessor: process_query()
    QueryProcessor->>ParseQuery: parse_query()
    ParseQuery->>QueryProcessor: IngestionQuery
    QueryProcessor->>CloneRepo: clone_repo()
    CloneRepo->>QueryProcessor: local_path
    QueryProcessor->>IngestQuery: ingest_query()
    IngestQuery->>QueryProcessor: summary, tree, content
    QueryProcessor->>Response: IngestSuccessResponse
    Response->>FastAPI: JSON response
    FastAPI->>Browser: JSON with results
```

**Sources:** [src/server/query_processor.py:17-132]()

### Query Processing Parameters

The `process_query()` function accepts several parameters that control repository processing:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `input_text` | `str` | Repository URL or path | Required |
| `slider_position` | `int` | Max file size slider position | Required |
| `pattern_type` | `str` | Include or exclude patterns | `"exclude"` |
| `pattern` | `str` | Pattern string | `""` |
| `token` | `str \| None` | GitHub PAT for private repos | `None` |

**Sources:** [src/server/query_processor.py:17-52]()

## Response Models

The web application uses structured response models to ensure consistent API responses and proper error handling.

### Response Structure

```mermaid
graph TB
    subgraph "Response_Types" ["Response Types"]
        IngestResponse["IngestResponse"]
        IngestSuccessResponse["IngestSuccessResponse"]
        IngestErrorResponse["IngestErrorResponse"]
    end
    
    subgraph "Success_Fields" ["Success Response Fields"]
        repo_url["repo_url"]
        short_repo_url["short_repo_url"]
        summary["summary"]
        ingest_id["ingest_id"]
        tree["tree"]
        content["content"]
        default_max_file_size["default_max_file_size"]
        pattern_type_field["pattern_type"]
        pattern_field["pattern"]
    end
    
    subgraph "Error_Fields" ["Error Response Fields"]
        error["error"]
    end
    
    IngestResponse --> IngestSuccessResponse
    IngestResponse --> IngestErrorResponse
    IngestSuccessResponse --> repo_url
    IngestSuccessResponse --> short_repo_url
    IngestSuccessResponse --> summary
    IngestSuccessResponse --> ingest_id
    IngestSuccessResponse --> tree
    IngestSuccessResponse --> content
    IngestSuccessResponse --> default_max_file_size
    IngestSuccessResponse --> pattern_type_field
    IngestSuccessResponse --> pattern_field
    IngestErrorResponse --> error
```

**Sources:** [src/server/models.py](), [src/server/query_processor.py:121-131]()

## Static File Management

The web application serves static assets including CSS, JavaScript, images, and configuration files through FastAPI's static file mounting system.

### Static File Structure

```mermaid
graph TB
    subgraph "Static_Mount" ["Static File Mount"]
        static_files["StaticFiles(/static)"]
        static_dir["src/static/"]
    end
    
    subgraph "Asset_Categories" ["Asset Categories"]
        js_files["js/utils.js, index.js"]
        favicons["favicons/favicon.ico"]
        images["og-image.png"]
        config_files["robots.txt, llms.txt"]
    end
    
    subgraph "Content_Types" ["Content Types"]
        javascript["application/javascript"]
        png_images["image/png"]
        text_plain["text/plain"]
    end
    
    static_files --> static_dir
    static_dir --> js_files
    static_dir --> favicons
    static_dir --> images
    static_dir --> config_files
    js_files --> javascript
    favicons --> png_images
    images --> png_images
    config_files --> text_plain
```

**Sources:** [src/server/main.py:31-32](), [src/server/main.py:76-105]()

## Error Handling and Logging

The web application implements comprehensive error handling with structured logging and user-friendly error messages.

### Error Processing Flow

```mermaid
graph TB
    subgraph "Error_Detection" ["Error Detection"]
        parse_error["Parse Error"]
        clone_error["Clone Error"]
        ingest_error["Ingest Error"]
        validation_error["Validation Error"]
    end
    
    subgraph "Error_Handling" ["Error Handling"]
        catch_exception["catch Exception"]
        print_error["_print_error()"]
        return_error["IngestErrorResponse"]
    end
    
    subgraph "Logging_System" ["Logging System"]
        colored_output["Colors.RED, Colors.BROWN"]
        query_details["_print_query()"]
        error_message["str(exc)"]
    end
    
    parse_error --> catch_exception
    clone_error --> catch_exception
    ingest_error --> catch_exception
    validation_error --> catch_exception
    catch_exception --> print_error
    print_error --> colored_output
    print_error --> query_details
    catch_exception --> return_error
    return_error --> error_message
```

**Sources:** [src/server/query_processor.py:95-102](), [src/server/query_processor.py:162-182]()

## Security and Rate Limiting

The web application implements several security measures including trusted host middleware, rate limiting, and input validation.

### Security Architecture

```mermaid
graph TB
    subgraph "Security_Layers" ["Security Layers"]
        TrustedHostMiddleware["TrustedHostMiddleware"]
        RateLimiter["slowapi.limiter"]
        InputValidation["validate_github_token()"]
        CORS["Cross-Origin Handling"]
    end
    
    subgraph "Configuration" ["Configuration"]
        allowed_hosts["ALLOWED_HOSTS env var"]
        default_hosts["gitingest.com, localhost"]
        rate_limits["Request Rate Limits"]
        token_validation["GitHub PAT Validation"]
    end
    
    subgraph "Request_Processing" ["Request Processing"]
        host_check["Host Header Check"]
        rate_check["Rate Limit Check"]
        token_check["Token Validation"]
        input_sanitization["Input Sanitization"]
    end
    
    TrustedHostMiddleware --> allowed_hosts
    TrustedHostMiddleware --> default_hosts
    RateLimiter --> rate_limits
    InputValidation --> token_validation
    allowed_hosts --> host_check
    rate_limits --> rate_check
    token_validation --> token_check
    host_check --> input_sanitization
    rate_check --> input_sanitization
    token_check --> input_sanitization
```

**Sources:** [src/server/main.py:35-45](), [src/server/main.py:24-27](), [src/server/query_processor.py:63-64]()

---

