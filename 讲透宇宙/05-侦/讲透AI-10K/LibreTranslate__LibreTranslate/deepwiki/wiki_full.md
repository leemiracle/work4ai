# Page: Overview

# Overview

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



LibreTranslate is a self-hosted machine translation API implemented as a Flask web application. It provides REST endpoints for translating text and files between languages without dependencies on proprietary cloud services. The translation engine is provided by the `argos-translate-lt` library (v1.12.1), which uses neural machine translation models.

The system is distributed as both a Python package (installable via pip) and Docker images. The core application is defined in [libretranslate/app.py]() using a Flask application factory pattern. The main entry point is [libretranslate/main.py](), which provides the `libretranslate` command-line interface.

This document provides a technical overview of the system architecture, component relationships, and request processing flow. For API endpoint specifications, see [API Reference](#2). For deployment procedures, see [Installation and Deployment](#3).

Sources: [README.md:7](), [pyproject.toml:7-8](), [pyproject.toml:38-51]()

## System Architecture

LibreTranslate is structured as a Flask application with modular subsystems. The `create_app()` factory function in [libretranslate/app.py:194]() initializes all components and returns a Flask application instance. Configuration is managed through [libretranslate/default_values.py](), which reads environment variables prefixed with `LT_` and merges them with command-line arguments parsed in [libretranslate/main.py:254-259]().

### Application Initialization Flow

```mermaid
graph TB
    main["main()<br/>libretranslate/main.py:262"]
    get_args["get_args()<br/>main.py:254"]
    create_app["create_app(args)<br/>app.py:194"]
    boot["boot()<br/>libretranslate/init.py"]
    load_languages["load_languages()<br/>libretranslate/language.py"]
    setup_storage["storage.setup()<br/>app.py:206"]
    setup_cache["cache.setup()<br/>app.py:207"]
    setup_limiter["Limiter initialization<br/>app.py:264-295"]
    setup_scheduler["scheduler.setup()<br/>app.py:299"]
    setup_flood["flood.setup()<br/>app.py:301"]
    setup_secret["secret.setup()<br/>app.py:302"]
    
    main --> get_args
    get_args --> create_app
    create_app --> boot
    boot --> load_languages
    create_app --> setup_storage
    create_app --> setup_cache
    create_app --> setup_limiter
    create_app --> setup_scheduler
    create_app --> setup_flood
    create_app --> setup_secret
    
    load_languages -->|"Returns"| languages["languages: List[Language]"]
    setup_cache -->|"Returns"| trans_cache["trans_cache"]
    setup_limiter -->|"Returns"| limiter["limiter: Limiter"]
```

Sources: [libretranslate/main.py:262-297](), [libretranslate/app.py:194-302]()

### Core Dependencies

The application relies on the following key external libraries:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `argos-translate-lt` | 1.12.1 | Neural machine translation engine |
| `argos-translate-files` | 1.4.4 | File format translation support |
| `Flask` | 2.2.5 | Web application framework |
| `Flask-Limiter` | 2.6.3 | Rate limiting implementation |
| `Flask-Babel` | 3.1.0 | Internationalization support |
| `langdetect` | 1.0.9 | Language detection library |
| `lexilang` | 1.0.7 | Additional language detection |
| `APScheduler` | 3.11.2 | Background task scheduling |

Sources: [pyproject.toml:38-60]()

### Request Processing Pipeline

Translation requests are processed through a series of decorators and function calls. The `@access_check` decorator defined at [libretranslate/app.py:333-420]() intercepts all requests to validate authentication, check flood protection, and measure request duration.

```mermaid
sequenceDiagram
    participant Client
    participant Flask
    participant access_check["@access_check<br/>app.py:333"]
    participant limiter["limiter<br/>Flask-Limiter"]
    participant flood["flood.is_banned()<br/>app.py:338"]
    participant api_keys_db["api_keys_db<br/>Database/RemoteDatabase"]
    participant translate["translate()<br/>app.py:577"]
    participant detect_languages["detect_languages()<br/>language.py"]
    participant translator["src_lang.get_translation()"]
    participant trans_cache["trans_cache<br/>cache.py"]
    
    Client->>Flask: "POST /translate"
    Flask->>access_check: "Route handler"
    access_check->>flood: "is_banned(ip)"
    
    alt IP is banned
        flood-->>access_check: "True"
        access_check-->>Client: "403 Forbidden"
    else Not banned
        flood-->>access_check: "False"
        access_check->>api_keys_db: "lookup(api_key)"
        
        alt API key required and invalid
            api_keys_db-->>access_check: "None"
            access_check-->>Client: "400/403 Error"
        else Authorized
            access_check->>limiter: "Check rate limits"
            
            alt Rate limit exceeded
                limiter-->>Client: "429 Too Many Requests"
            else Within limits
                limiter->>translate: "Execute handler"
                
                translate->>trans_cache: "hit(src_texts, langs, format)"
                alt Cache hit
                    trans_cache-->>Client: "Cached response"
                else Cache miss
                    
                    alt source == "auto"
                        translate->>detect_languages: "detect_languages(src_texts)"
                        detect_languages-->>translate: "detected_lang"
                    end
                    
                    translate->>translator: "hypotheses(text, num_alternatives)"
                    translator-->>translate: "translation results"
                    translate->>trans_cache: "cache(key, result)"
                    translate-->>Client: "JSON response"
                end
            end
        end
    end
```

Sources: [libretranslate/app.py:333-420](), [libretranslate/app.py:575-879]()

## Core Components

### Flask Application Factory

The `create_app()` function at [libretranslate/app.py:194]() implements the application factory pattern. It accepts an `args` object containing configuration and returns a configured Flask Blueprint registered to a Flask app. Key initialization steps:

1. Call `boot()` to initialize Argos Translate models
2. Call `load_languages()` to enumerate available translation pairs
3. Setup subsystems: storage, cache, scheduler, flood protection, metrics
4. Initialize Flask-Limiter for rate limiting
5. Register route handlers with decorators

### Translation Engine Integration

Translation is performed using the `argostranslate` library. The `load_languages()` function loads available language packages and their translation capabilities. Each language object has a `get_translation(target_lang)` method that returns a translator instance.

Translation calls occur at [libretranslate/app.py:824-835]() for batch requests and [libretranslate/app.py:850-861]() for single requests. The translator's `hypotheses()` method generates translation alternatives.

For HTML content, the `translate_html()` function from `argostranslatefiles` preserves markup structure at [libretranslate/app.py:830]() and [libretranslate/app.py:856]().

### Language Detection

When `source` parameter is set to `"auto"`, the system uses the `detect_languages()` function defined in [libretranslate/language.py](). This function combines results from two libraries:
- `langdetect` (Google's language detection library)
- `lexilang` (additional language detection)

The detection occurs at [libretranslate/app.py:795-797]() for text translation and [libretranslate/app.py:1010-1016]() for file translation.

### API Key Management

API keys are managed through two database implementations:

| Class | Location | Purpose |
|-------|----------|---------|
| `Database` | [libretranslate/api_keys.py]() | Local SQLite database |
| `RemoteDatabase` | [libretranslate/api_keys.py]() | Remote HTTP endpoint |

The database is instantiated at [libretranslate/app.py:262]() if `--api-keys` is enabled. The `lookup(api_key)` method returns a tuple of `(req_limit, char_limit)` or `None` if the key is invalid.

### Rate Limiting

Rate limiting is implemented via `Flask-Limiter` initialized at [libretranslate/app.py:264-295](). The system supports:

- Per-minute limits via `--req-limit`
- Hourly limits via `--hourly-req-limit`
- Daily limits via `--daily-req-limit`
- Time-based cost calculation via `--req-time-cost`

The `get_routes_limits()` function at [libretranslate/app.py:147-174]() generates limit specifications. The actual cost calculation occurs in the `limits_cost()` closure at [libretranslate/app.py:266-271](), which considers both request count and execution duration.

### Flood Protection

The flood protection system tracks rate limit violations and bans repeat offenders. It is initialized via `flood.setup(args)` at [libretranslate/app.py:301]().

Key functions:
- `flood.is_banned(ip)` - Check if IP is banned [libretranslate/app.py:338]()
- `flood.report(ip)` - Report rate limit violation [libretranslate/app.py:432]()
- `flood.fingerprint_mismatch()` - Track browser fingerprints [libretranslate/app.py:374]()

### Translation Caching

Translation results can be cached to improve performance for repeated requests. The cache is initialized at [libretranslate/app.py:207]() and supports:

- Per-API-key caching
- Global caching (when configured with `--translation-cache all`)
- Cache key generation based on source text, languages, format, and alternatives

Cache lookups occur at [libretranslate/app.py:776-779]() and cache storage at [libretranslate/app.py:873-874]().

Sources: [libretranslate/app.py:194-302](), [libretranslate/app.py:575-879]()

## REST API Endpoints

All API routes are defined as Flask route handlers in [libretranslate/app.py](). The Blueprint is registered with the URL prefix specified by `--url-prefix` configuration.

### Primary Endpoints

| Route | Method | Handler Function | Line Reference |
|-------|--------|------------------|----------------|
| `/translate` | POST | `translate()` | [app.py:575-879]() |
| `/translate_file` | POST | `translate_file()` | [app.py:881-1024]() |
| `/detect` | POST | `detect()` | [app.py:1026-1097]() |
| `/languages` | GET | `langs()` | [app.py:505-538]() |
| `/` | GET | `index()` | [app.py:439-472]() |
| `/js/app.js` | GET | `appjs()` | [app.py:474-503]() |
| `/health` | GET | `health()` | [app.py:540-560]() |

### Protected Routes

Most routes are protected by the `@access_check` decorator at [libretranslate/app.py:333-420](), which enforces:
- IP ban checking via `flood.is_banned()`
- API key validation via `api_keys_db.lookup()`
- Secret matching for `--require-api-key-secret` mode
- Fingerprint tracking for `--require-api-key-fingerprint` mode
- Under-attack mode enforcement

Exempt routes (decorated with `@limiter.exempt`):
- `/languages` - [app.py:506]()
- `/health` - [app.py:541]()
- `/` (index) - [app.py:440]()
- `/js/app.js` - [app.py:475]()
- `/metrics` - [app.py:316]()

For detailed endpoint specifications, see [API Reference](#2).

Sources: [libretranslate/app.py:333-560](), [libretranslate/app.py:575-1097]()

### Access Control Architecture

```mermaid
graph TB
    request["HTTP Request"]
    access_check["@access_check decorator<br/>app.py:333"]
    
    subgraph "Flood Protection"
        is_banned["flood.is_banned(ip)<br/>app.py:338"]
        report["flood.report(ip)<br/>app.py:432"]
    end
    
    subgraph "API Key Validation"
        get_req_api_key["get_req_api_key()<br/>app.py:80"]
        api_keys_db["Database.lookup()<br/>or RemoteDatabase.lookup()"]
        
        subgraph "Fallback Auth Checks"
            origin_check["require_api_key_origin<br/>app.py:352-356"]
            secret_check["secret.secret_match()<br/>app.py:359-370"]
            fingerprint_check["flood.fingerprint_mismatch()<br/>app.py:372-375"]
            under_attack["under_attack mode<br/>app.py:377-378"]
        end
    end
    
    subgraph "Rate Limiting"
        limiter["Flask-Limiter<br/>app.py:282-291"]
        get_routes_limits["get_routes_limits()<br/>app.py:147"]
        limits_cost["limits_cost()<br/>app.py:266-271"]
    end
    
    handler["Route Handler Function"]
    
    request --> access_check
    access_check --> is_banned
    is_banned -->|"Banned"| abort403["abort(403)"]
    is_banned -->|"Not banned"| get_req_api_key
    
    get_req_api_key --> api_keys_db
    api_keys_db -->|"Valid key"| limiter
    api_keys_db -->|"Invalid/No key"| origin_check
    
    origin_check -->|"Fails"| secret_check
    secret_check -->|"Fails"| fingerprint_check
    fingerprint_check -->|"Fails"| under_attack
    under_attack -->|"Enabled"| abort400["abort(400)"]
    
    origin_check -->|"Passes"| limiter
    secret_check -->|"Passes"| limiter
    fingerprint_check -->|"Passes"| limiter
    under_attack -->|"Disabled"| limiter
    
    limiter --> get_routes_limits
    limiter --> limits_cost
    limiter -->|"Exceeds limit"| slow_down["slow_down_error()<br/>app.py:430-433"]
    slow_down --> report
    report --> abort429["abort(429)"]
    
    limiter -->|"Within limit"| handler
```

API keys are managed via the `ltmanage` command-line tool defined at [pyproject.toml:65](), which provides subcommands for key creation, listing, and deletion.

Sources: [libretranslate/app.py:80-145](), [libretranslate/app.py:333-437](), [pyproject.toml:65]()

## Deployment and Entry Points

LibreTranslate provides multiple entry points for different deployment scenarios.

### Command-Line Executables

The package defines two console scripts in [pyproject.toml:63-65]():

| Command | Module | Function | Purpose |
|---------|--------|----------|---------|
| `libretranslate` | `libretranslate.main` | `main()` | Primary server entry point |
| `ltmanage` | `libretranslate.manage` | `manage()` | Management CLI for API keys |

The `main()` function at [libretranslate/main.py:262-297]() performs the following:

1. Parse arguments via `get_args()` at [main.py:254]()
2. Create Flask app via `create_app(args)` at [main.py:271]()
3. Wrap app in `DispatcherMiddleware` for URL prefix support at [main.py:270-274]()
4. Serve via Waitress (production) or Werkzeug (debug) at [main.py:284-297]()

### WSGI Deployment

For production deployments with Gunicorn or other WSGI servers, the application factory is accessible via:
- Module import: `from libretranslate.app import create_app`
- WSGI entry: passing `--wsgi` flag returns the app object at [main.py:276-277]()

### Docker Images

Docker deployments use the main entry point but install models during image build. Multiple image variants are built via GitHub Actions:
- `libretranslate:latest` - Standard CPU-based image
- `libretranslate:latest-cuda` - CUDA-enabled for GPU acceleration
- Multi-architecture builds for `amd64` and `arm64`

### Configuration Sources

Configuration values are loaded in this precedence order:

1. Environment variables prefixed with `LT_` (e.g., `LT_HOST`, `LT_PORT`)
2. Command-line arguments parsed by argparse
3. Default values from [libretranslate/default_values.py:38-244]()

The `DEFAULT_ARGUMENTS` dictionary at [default_values.py:247]() merges environment variables with defaults using the `_get_value()` helper function.

For detailed configuration options, see [Configuration Options](#3.4).

Sources: [pyproject.toml:63-65](), [libretranslate/main.py:262-297](), [libretranslate/default_values.py:27-247]()

## Web User Interface

The web UI is served via two route handlers:

1. `index()` at [libretranslate/app.py:439-472]() - Renders `index.html` template
2. `appjs()` at [libretranslate/app.py:474-503]() - Generates `app.js` JavaScript dynamically

The frontend is implemented using Vue.js and communicates with the backend via the same REST API endpoints used by programmatic clients. The application JavaScript is rendered from a template at runtime to inject configuration values like API secrets and URL prefixes.

UI localization is handled through Flask-Babel, with translations loaded from `.po` files in the `locales/` directory. The `get_locale()` function determines the user's preferred language from browser headers or cookies.

For detailed frontend documentation, see [Web UI](#4).

Sources: [libretranslate/app.py:439-503]()

## Extension and Integration

LibreTranslate exposes a standard REST API over HTTP, making it language-agnostic for client integration. Clients interact with the API by sending JSON or form-encoded requests to endpoints like `/translate` and `/detect`.

Third-party client libraries are available for multiple programming languages. The API is also compatible with browser-based clients via CORS headers added in the `after_request` hook at [libretranslate/app.py:563-573]().

For programmatic integration details, see [API Reference](#2).

Sources: [libretranslate/app.py:563-573]()

## Configuration System

Configuration is managed through a three-tier system:

1. **Default values** - Defined in [libretranslate/default_values.py:38-244]()
2. **Environment variables** - Read via `_get_value()` function with `LT_` prefix
3. **Command-line arguments** - Parsed by argparse in [libretranslate/main.py:11-252]()

### Configuration Loading

The `_get_value()` function at [libretranslate/default_values.py:27-35]() checks for environment variables and falls back to defaults. The `DEFAULT_ARGUMENTS` dictionary at [line 247]() provides the merged configuration object passed to `create_app()`.

### Key Configuration Categories

| Category | Example Parameters | Reference |
|----------|-------------------|-----------|
| Server binding | `HOST`, `PORT`, `URL_PREFIX` | [default_values.py:40-48]() |
| Rate limiting | `REQ_LIMIT`, `HOURLY_REQ_LIMIT`, `DAILY_REQ_LIMIT` | [default_values.py:55-78]() |
| API keys | `API_KEYS`, `API_KEYS_DB_PATH`, `API_KEYS_REMOTE` | [default_values.py:130-143]() |
| Frontend | `FRONTEND_LANGUAGE_SOURCE`, `FRONTEND_LANGUAGE_TARGET` | [default_values.py:105-128]() |
| Features | `DISABLE_WEB_UI`, `DISABLE_FILES_TRANSLATION`, `SUGGESTIONS` | [default_values.py:200-216]() |
| Models | `LOAD_ONLY`, `UPDATE_MODELS`, `FORCE_UPDATE_MODELS` | [default_values.py:185-223]() |
| Monitoring | `METRICS`, `METRICS_AUTH_TOKEN` | [default_values.py:225-233]() |

For complete configuration documentation, see [Configuration Options](#3.4).

Sources: [libretranslate/default_values.py:27-247](), [libretranslate/main.py:11-252]()

## Internationalization System

LibreTranslate uses Flask-Babel for i18n support. Translation strings are marked with `_()` function calls and extracted to `.po` files in the `locales/` directory.

### Translation Functions

Multiple gettext variants are used for different contexts:

| Function | Location | Purpose |
|----------|----------|---------|
| `_()` | [libretranslate/locales.py]() | Standard translation |
| `_lazy()` | [libretranslate/locales.py]() | Lazy evaluation for templates |
| `gettext_html()` | [libretranslate/locales.py]() | HTML-safe output |
| `gettext_escaped()` | [libretranslate/locales.py]() | JSON-safe output |

These functions are imported at [libretranslate/app.py:27-36]() and used throughout the application for error messages, UI strings, and API documentation.

### Locale Detection

The user's locale is determined by:
1. Query parameter: `?lang=xx`
2. Cookie: `preferred_lang`
3. Browser `Accept-Language` header

Locale selection occurs in the `index()` route handler at [libretranslate/app.py:445-470]().

For complete i18n system details, see [Internationalization](#5).

Sources: [libretranslate/app.py:27-36](), [libretranslate/app.py:445-470]()

## Performance and Monitoring

For production deployments, LibreTranslate provides Prometheus metrics integration to monitor:

- Request duration
- Requests in flight
- API key usage
- Translation volume

This functionality is enabled with the `--metrics` flag and exposes metrics at the `/metrics` endpoint.

Sources: [README.md:331-369]()

---

# Page: API Reference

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

# Page: Translation Endpoints

# Translation Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/detect.py](libretranslate/detect.py)
- [libretranslate/language.py](libretranslate/language.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This page documents the primary translation API endpoints in LibreTranslate: `/translate` and `/translate_file`. These endpoints handle text and file translation operations, providing the core functionality of the LibreTranslate service. For information about API key management and rate limiting related to these endpoints, see [API Keys and Rate Limiting](#2.3).

## Overview

LibreTranslate provides two main translation endpoints:

1. `/translate` - Translates text (plain or HTML) between supported languages
2. `/translate_file` - Translates entire files between supported languages

Both endpoints follow RESTful principles, accept parameters via JSON or form data, and return JSON responses.

Sources: [libretranslate/app.py:520-774](), [libretranslate/app.py:776-922]()

## The `/translate` Endpoint

The `/translate` endpoint handles text translation between supported language pairs. It supports both single text translations and batch operations, with options for HTML format preservation and alternative translations.

### Request Format

```
POST /translate
```

#### Parameters

| Parameter    | Type                  | Required | Default | Description                           |
|--------------|------------------------|----------|---------|---------------------------------------|
| q            | string or string[]    | Yes      | -       | Text(s) to translate                  |
| source       | string                | Yes      | -       | Source language code (or "auto")      |
| target       | string                | Yes      | -       | Target language code                  |
| format       | string                | No       | "text"  | Format: "text" or "html"              |
| alternatives | integer               | No       | 0       | Number of alternative translations    |
| api_key      | string                | No       | -       | API key (if required)                 |

The endpoint can be called with either JSON or form data. Example JSON request:

```json
{
  "q": "Hello world!",
  "source": "en",
  "target": "es",
  "format": "text",
  "alternatives": 0
}
```

### Response Format

For single text translation:

```json
{
  "translatedText": "¡Hola mundo!",
  "detectedLanguage": {
    "confidence": 92,
    "language": "en"
  },
  "alternatives": [
    "¡Saludos mundo!"
  ]
}
```

For batch translation:

```json
{
  "translatedText": ["¡Hola mundo!", "¿Cómo estás?"],
  "detectedLanguage": [
    {
      "confidence": 92,
      "language": "en"
    },
    {
      "confidence": 87,
      "language": "en"
    }
  ],
  "alternatives": [
    ["¡Saludos mundo!"],
    ["¿Cómo te va?"]
  ]
}
```

Notes:
- `detectedLanguage` is only included when `source` is "auto"
- `alternatives` is only included when `alternatives` parameter is > 0

Sources: [libretranslate/app.py:520-774]()

## The `/translate_file` Endpoint

The `/translate_file` endpoint handles translation of entire files, preserving file format and structure.

### Request Format

```
POST /translate_file
```

This endpoint requires a multipart/form-data request.

#### Parameters

| Parameter | Type   | Required | Description                      |
|-----------|--------|----------|----------------------------------|
| file      | file   | Yes      | File to translate                |
| source    | string | Yes      | Source language code (or "auto") |
| target    | string | Yes      | Target language code             |
| api_key   | string | No       | API key (if required)            |

### Response Format

```json
{
  "translatedFileUrl": "https://libretranslate.com/download_file/abc123.docx"
}
```

The translated file can be downloaded from the URL provided in the response.

Sources: [libretranslate/app.py:776-922](), [libretranslate/app.py:924-949]()

## Translation Process Flow

### `/translate` Endpoint Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/translate Endpoint"
    participant AccessCheck as "access_check Decorator"
    participant Translator as "Translation Engine"
    participant LangDetector as "Language Detector"
    
    Client->>API: POST /translate with parameters
    API->>AccessCheck: Check API key & rate limits
    
    alt Invalid API key or rate limited
        AccessCheck-->>Client: 403 Forbidden or 429 Too Many Requests
    else Continue
        API->>API: Validate parameters (q, source, target)
        
        alt Character limit exceeded
            API-->>Client: 400 Bad Request
        else Continue
            alt source="auto"
                API->>LangDetector: Call detect_languages()
                LangDetector-->>API: Return detected language
            end
            
            API->>Translator: Get translation from source to target
            
            alt format="html"
                Translator->>Translator: translate_html()
            else format="text"
                Translator->>Translator: translate text
            end
            
            Translator-->>API: Return translated text
            
            alt alternatives > 0
                Translator->>Translator: Generate alternatives
                Translator-->>API: Return alternatives
            end
            
            API-->>Client: JSON response with translatedText
        end
    end
```

Sources: [libretranslate/app.py:520-774](), [libretranslate/app.py:106-133](), [libretranslate/app.py:170-179]()

### `/translate_file` Endpoint Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/translate_file Endpoint"
    participant Filesystem as "File System"
    participant ArgosFiles as "argostranslatefiles"
    participant Translator as "Translation Engine"
    
    Client->>API: POST /translate_file with file & parameters
    API->>API: Validate parameters & file format
    
    alt File format not supported
        API-->>Client: 400 Bad Request
    else Continue
        API->>Filesystem: Save file with UUID filename
        
        alt source="auto"
            API->>ArgosFiles: get_texts() from file
            API->>API: detect_languages()
        end
        
        API->>Translator: Get translation from source to target
        API->>ArgosFiles: translate_file()
        ArgosFiles->>Filesystem: Write translated file
        ArgosFiles-->>API: Return translated file path
        
        API-->>Client: JSON with translatedFileUrl
    end
```

Sources: [libretranslate/app.py:776-922](), [libretranslate/app.py:62-68]()

## Code Structure and Components

```mermaid
graph TD
    Client["Client Request"]
    
    subgraph "API Endpoints"
        TranslateEndpoint["/translate Endpoint"]
        TranslateFileEndpoint["/translate_file Endpoint"]
        DownloadEndpoint["/download_file Endpoint"]
    end
    
    subgraph "Request Processing"
        AccessCheck["access_check Decorator"]
        CharLimit["get_char_limit()"]
        ReqLimits["get_req_limits()"]
        JsonDict["get_json_dict()"]
    end
    
    subgraph "Translation Logic"
        Detector["detect_languages()"]
        Translatable["detect_translatable()"]
        TranslateHTML["translate_html()"]
        FormatImprover["improve_translation_formatting()"]
        ArgosTranslate["Argos Translate Models"]
        ArgosFiles["argostranslatefiles"]
    end
    
    subgraph "Storage"
        UploadDir["get_upload_dir()"]
        FileSystem["File System"]
    end
    
    Client -->|Request| TranslateEndpoint
    Client -->|Request with file| TranslateFileEndpoint
    Client -->|Download request| DownloadEndpoint
    
    TranslateEndpoint -->|Check access| AccessCheck
    TranslateFileEndpoint -->|Check access| AccessCheck
    
    TranslateEndpoint -->|Parse JSON| JsonDict
    TranslateEndpoint -->|Check limits| CharLimit
    TranslateFileEndpoint -->|Check limits| CharLimit
    
    TranslateEndpoint -->|Check translatable| Translatable
    TranslateEndpoint -->|Auto-detect| Detector
    TranslateFileEndpoint -->|Auto-detect| Detector
    
    TranslateEndpoint -->|Format=HTML| TranslateHTML
    TranslateEndpoint -->|Format=text| ArgosTranslate
    TranslateEndpoint -->|Improve output| FormatImprover
    
    TranslateFileEndpoint -->|Save file| UploadDir
    TranslateFileEndpoint -->|Translate file| ArgosFiles
    
    ArgosFiles -->|Write output| FileSystem
    UploadDir -->|Directory| FileSystem
    
    DownloadEndpoint -->|Read file| FileSystem
```

Sources: [libretranslate/app.py:520-774](), [libretranslate/app.py:776-922](), [libretranslate/app.py:924-949](), [libretranslate/app.py:62-68](), [libretranslate/app.py:170-179]()

## Special Features

### Auto Language Detection

When "auto" is specified as the source language, LibreTranslate will:

1. Detect the most likely language using the `detect_languages()` function
2. Include a `detectedLanguage` field in the response with:
   - `language`: The detected language code
   - `confidence`: A confidence score (0-100)

Example request:
```json
{
  "q": "Bonjour le monde",
  "source": "auto",
  "target": "en"
}
```

Example response:
```json
{
  "translatedText": "Hello world",
  "detectedLanguage": {
    "confidence": 87,
    "language": "fr"
  }
}
```

Sources: [libretranslate/app.py:691-696](), [libretranslate/app.py:766-767]()

### HTML Format Preservation

When `format` is set to "html", the endpoint uses `translate_html()` to preserve HTML structure while translating only the text content.

Example request:
```json
{
  "q": "<p>Hello <strong>world</strong>!</p>",
  "source": "en",
  "target": "es",
  "format": "html"
}
```

Example response:
```json
{
  "translatedText": "<p>¡Hola <strong>mundo</strong>!</p>"
}
```

Note: HTML translation does not support alternative translations.

Sources: [libretranslate/app.py:753-755]()

### Batch Translation

The `/translate` endpoint can translate multiple texts in a single request by passing an array to the `q` parameter:

Example request:
```json
{
  "q": ["Hello", "How are you?"],
  "source": "en",
  "target": "es"
}
```

Example response:
```json
{
  "translatedText": ["Hola", "¿Cómo estás?"]
}
```

When batch translation is used:
- Request costs are calculated based on the number of texts (`req_cost = max(1, len(q))`)
- Batch size is limited by the `--batch-limit` server configuration
- Each individual text is still subject to the character limit

Sources: [libretranslate/app.py:666-674](), [libretranslate/app.py:686-687](), [libretranslate/app.py:716-746]()

### Alternative Translations

When the `alternatives` parameter is set to a value greater than 0, the endpoint will return multiple translation options for the input text:

Example request:
```json
{
  "q": "Hello",
  "source": "en",
  "target": "fr",
  "alternatives": 2
}
```

Example response:
```json
{
  "translatedText": "Bonjour",
  "alternatives": [
    "Salut",
    "Allô"
  ]
}
```

The `alternatives` parameter is limited by the server's `--alternatives-limit` configuration.

Sources: [libretranslate/app.py:655-656](), [libretranslate/app.py:729-731](), [libretranslate/app.py:767-769]()

## Error Handling

The translation endpoints handle various error conditions:

| HTTP Status | Error Condition                                  | Error Message Example                                |
|-------------|--------------------------------------------------|------------------------------------------------------|
| 400         | Missing parameters                               | "Invalid request: missing q parameter"                |
| 400         | Character limit exceeded                         | "Invalid request: request (1000) exceeds text limit (500)" |
| 400         | Batch limit exceeded                             | "Invalid request: request (50) exceeds text limit (20)" |
| 400         | Unsupported language pair                        | "Spanish (es) is not available as a target language from English (en)" |
| 400         | Unsupported format                               | "html format is not supported"                        |
| 403         | Files translation disabled                       | "Files translation are disabled on this server."      |
| 403         | Invalid API key                                  | "Invalid API key"                                     |
| 429         | Rate limit exceeded                              | "Slowdown: Rate limit exceeded"                       |
| 500         | Translation failure                              | "Cannot translate text: [specific error]"             |

Sources: [libretranslate/app.py:397-412](), [libretranslate/app.py:643-773](), [libretranslate/app.py:861-922]()

## Implementation Details

The translation endpoints are implemented as Flask routes using the POST HTTP method. Key implementation details include:

1. The `@access_check` decorator verifies API keys and enforces rate limits
2. Character limits are applied based on the server configuration and API key settings
3. Rate limits are calculated differently for batch requests and file translations based on their resource usage
4. For file translations, a UUID is prepended to the filename to prevent collisions
5. Translated files are stored temporarily and can be accessed via the `/download_file/<filename>` endpoint
6. Both endpoints use the Argos Translate library for the actual translation processing

Sources: [libretranslate/app.py:320-395](), [libretranslate/app.py:106-133](), [libretranslate/app.py:892-920]()

---

# Page: Language Detection

# Language Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/detect.py](libretranslate/detect.py)
- [libretranslate/language.py](libretranslate/language.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This document describes the language detection system in LibreTranslate, which automatically identifies the source language of text submitted for translation. Language detection is used both as a standalone feature through the `/detect` API endpoint and within the translation process when `source="auto"` is specified.

For information on the translation process itself, see [Translation Endpoints](#2.1).

## Overview

The language detection system combines multiple detection methods to accurately identify languages across different text lengths. It prioritizes accuracy while maintaining performance, with special handling for short texts, batch processing, and non-translatable content.

```mermaid
flowchart TD
    Client["Client Application"]
    DetectEndpoint["/detect Endpoint"]
    TranslateEndpoint["/translate Endpoint"]
    DetectFunc["detect_languages()"]
    DetectorClass["Detector Class"]
    LangDetect["langdetect Library"]
    LexiLang["lexilang Library"]
    
    Client -->|"POST /detect\nq=text"| DetectEndpoint
    Client -->|"POST /translate\nsource=auto"| TranslateEndpoint
    
    DetectEndpoint -->|"Calls"| DetectFunc
    TranslateEndpoint -->|"When source='auto'"| DetectFunc
    
    DetectFunc -->|"Creates"| DetectorClass
    DetectorClass -->|"Short text (<20 chars)"| LexiLang
    DetectorClass -->|"Longer text"| LangDetect
```

Sources: [libretranslate/app.py:950-1040](), [libretranslate/language.py:50-105](), [libretranslate/detect.py:31-53]()

## Detection Process

The language detection workflow consists of several key steps:

1. The system receives text for language detection
2. It checks if the text is translatable (contains more than just emojis)
3. For translatable text:
   - Short text (<20 characters) is processed using lexilang
   - Longer text is processed using langdetect
4. Results are returned with language codes and confidence scores

```mermaid
sequenceDiagram
    participant Client
    participant API as "API Server"
    participant DetectLangs as "detect_languages()"
    participant Detector as "Detector class"
    participant LexiLang as "lexilang.detector"
    participant LangDetect as "langdetect"
    
    Client->>API: POST /detect with text
    Note over API: Or /translate with source="auto"
    
    API->>DetectLangs: Call detect_languages(text)
    DetectLangs->>Detector: Create Detector(langcodes)
    DetectLangs->>Detector: detector.detect(text)
    
    alt Text length < 20 characters
        Detector->>LexiLang: lldetect(text, langcodes)
        LexiLang-->>Detector: Return code, confidence
    else Text length >= 20 characters
        Detector->>LangDetect: detect_langs(text)
        LangDetect-->>Detector: Return language probabilities
        Note over Detector: Filter by supported languages
        Note over Detector: Take top 3 choices
    end
    
    Detector-->>DetectLangs: Return Language objects
    Note over DetectLangs: Calculate weighted confidence
    Note over DetectLangs: Sort by confidence
    
    DetectLangs-->>API: Return detection results
    API-->>Client: Return JSON response
```

Sources: [libretranslate/language.py:50-105](), [libretranslate/detect.py:31-53]()

## API Integration

Language detection is exposed through two main API interfaces:

### The `/detect` Endpoint

This endpoint specifically provides language detection functionality:

```
POST /detect
```

Parameters:
- `q`: Text to detect (required)
- `api_key`: API key (optional, depending on server configuration)

Example response:
```json
[
  {
    "confidence": 97.0,
    "language": "en"
  },
  {
    "confidence": 2.0,
    "language": "fr"
  },
  {
    "confidence": 1.0,
    "language": "de"
  }
]
```

The response is an array of detected languages, ordered by confidence (highest first). Each item includes:
- `confidence`: A score from 0-100 indicating detection confidence
- `language`: The ISO language code

Sources: [libretranslate/app.py:951-1040]()

### Auto-Detection in Translation

When using the `/translate` endpoint with `source="auto"`, the system automatically detects the source language:

```
POST /translate
```

Parameters:
- `q`: Text to translate
- `source`: Set to "auto" to use language detection
- `target`: Target language code
- Other translation parameters

The translation response includes the detected language information:

```json
{
  "translatedText": "Hello world",
  "detectedLanguage": {
    "confidence": 97.0,
    "language": "en"
  }
}
```

Sources: [libretranslate/app.py:520-774]()

## Implementation Components

The language detection system consists of three main components:

```mermaid
classDiagram
    class Detector {
        +langcodes
        +detect(text) Language[]
    }
    
    class Language {
        +code: string
        +confidence: float
    }
    
    class LanguageModule {
        +detect_languages(text)
        +iso2model(lang)
        +model2iso(lang)
    }
    
    class AppModule {
        +/detect endpoint
        +detect_translatable(text)
    }
    
    AppModule --> LanguageModule: uses
    LanguageModule --> Detector: creates
    Detector --> Language: returns
```

Sources: [libretranslate/language.py:1-162](), [libretranslate/detect.py:1-54](), [libretranslate/app.py:950-1040]()

### Key Functions and Classes

| Component | Description |
|-----------|-------------|
| `Detector` class | Core detection class that uses multiple detection strategies |
| `detect_languages()` | Primary function that processes text and returns structured results |
| `detect_translatable()` | Checks if text contains actual translatable content |
| `iso2model()` / `model2iso()` | Convert between ISO language codes and internal model codes |

Sources: [libretranslate/language.py:50-105](), [libretranslate/detect.py:31-53](), [libretranslate/app.py:170-179]()

## Advanced Features

### Batch Detection

The system supports batch detection when provided with an array of texts:

1. Each text is processed individually
2. Confidence scores are weighted by text length
3. Results for identical languages are averaged
4. Final results are sorted by weighted confidence

This allows efficient processing of multiple text segments in a single request.

Sources: [libretranslate/language.py:52-98]()

### Language Code Handling

LibreTranslate handles various language code formats and provides mapping between them:

```mermaid
flowchart LR
    ExternalReq["External Request\n(ISO Codes)"] --> Iso2model["iso2model()"]
    Iso2model --> InternalProcess["Internal Processing\n(Model Codes)"]
    InternalProcess --> Model2iso["model2iso()"]
    Model2iso --> ExternalRes["External Response\n(ISO Codes)"]
    
    subgraph Aliases
        direction TB
        Mappings["Special Mappings:
        'pb' ↔ 'pt-BR'
        'zh' ↔ 'zh-Hans'
        'zt' ↔ 'zh-Hant'"]
    end
```

Special handling is provided for variants of Chinese and other languages with multiple regional forms.

Sources: [libretranslate/language.py:9-35](), [libretranslate/detect.py:19-29]()

### Fallback Mechanisms

The detection system includes multiple fallback mechanisms to handle edge cases:

1. If no language can be detected, it defaults to English with zero confidence
2. For non-translatable content (only emojis/special characters), it returns the original text
3. For very short texts, it uses a specialized detection algorithm
4. Text format (HTML/plain text) is preserved during the detection and translation process

Sources: [libretranslate/detect.py:43-49](), [libretranslate/app.py:689-697]()

## Performance Considerations

Language detection is computationally efficient, but several optimizations are in place:

1. Different detection methods are used for short vs. long text
2. Caching of language codes with `@lru_cache` decorator
3. Special handling to prevent unnecessary processing of non-translatable content
4. Rate limiting can be applied to the detection endpoint

Sources: [libretranslate/language.py:45-48](), [libretranslate/detect.py:35-39](), [libretranslate/app.py:170-179]()

---

# Page: Language Management

# Language Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/detect.py](libretranslate/detect.py)
- [libretranslate/language.py](libretranslate/language.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This page documents LibreTranslate's language management system, including the `/languages` endpoint, language code mappings, aliases, and the variant fallback mechanism. For information about language detection, see [Language Detection](#2.2). For details on loading and managing language models, see [Language Model Management](#6.3).

## Overview

LibreTranslate's language management system handles:
- Exposing available languages and their translation pairs via the `/languages` API endpoint
- Converting between ISO language codes (used externally) and model codes (used internally by Argos Translate)
- Managing language code aliases for common variants
- Providing fallback mechanisms for language variants that don't have direct model support

---

## The /languages Endpoint

The `/languages` endpoint returns a list of all supported languages and their available translation targets.

**Endpoint:** `GET /languages`

**Response Structure:**

```json
[
  {
    "code": "en",
    "name": "English",
    "targets": ["es", "fr", "de", "zh", ...]
  },
  {
    "code": "es", 
    "name": "Spanish",
    "targets": ["en", "fr", "de", ...]
  }
]
```

The endpoint implementation retrieves language data from the loaded Argos Translate models and converts internal model codes to ISO codes for external use:

[libretranslate/app.py:505-538]()

```mermaid
sequenceDiagram
    participant Client
    participant "/languages endpoint"
    participant languages_list
    participant language_pairs_dict
    participant model2iso
    participant _lazy
    
    Client->>"/languages endpoint": "GET /languages"
    "/languages endpoint"->>languages_list: "Iterate loaded languages"
    "/languages endpoint"->>language_pairs_dict: "Get l.code targets"
    "/languages endpoint"->>model2iso: "Convert code to ISO"
    "/languages endpoint"->>model2iso: "Convert targets to ISO"
    "/languages endpoint"->>_lazy: "Translate name"
    "/languages endpoint"->>Client: "JSON response"
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `code` | string | ISO language code (e.g., `en`, `zh`, `pt-BR`) |
| `name` | string | Human-readable language name in English (or localized if using Flask-Babel) |
| `targets` | array | Array of ISO language codes that can be translated to from this source language |

The endpoint is exempt from rate limiting via the `@limiter.exempt` decorator.

Sources: [libretranslate/app.py:505-538]()

---

## Language Code System

LibreTranslate uses a dual code system to manage the discrepancy between standard ISO language codes and the codes used by Argos Translate models.

### ISO Codes vs Model Codes

**Model Codes** are the codes used internally by Argos Translate language models:
- `pt` - Portuguese
- `pb` - Portuguese (Brazil) 
- `zh` - Simplified Chinese
- `zt` - Traditional Chinese

**ISO Codes** are standard codes exposed via the API:
- `pt` - Portuguese
- `pt-BR` - Portuguese (Brazil)
- `zh` or `zh-Hans` - Simplified Chinese  
- `zh-Hant` - Traditional Chinese

### Conversion Functions

Two functions handle bidirectional conversion between these code systems:

```mermaid
graph LR
    subgraph "External API"
        ISO["ISO Codes<br/>pt-BR, zh-Hans, zh-Hant"]
    end
    
    subgraph "Conversion Layer"
        iso2model["iso2model()"]
        model2iso["model2iso()"]
    end
    
    subgraph "Internal Processing"
        Model["Model Codes<br/>pb, zh, zt"]
    end
    
    subgraph "Argos Translate"
        ArgosModels["Language Models"]
    end
    
    ISO-->iso2model
    iso2model-->Model
    Model-->model2iso
    model2iso-->ISO
    Model-->ArgosModels
```

#### iso2model()

Converts ISO codes to model codes for internal processing:

[libretranslate/language.py:16-24]()

- Handles both single strings and lists
- Converts to lowercase
- Maps ISO codes to model codes using `rev_aliases` dictionary
- Returns model code or original if no mapping exists

**Example conversions:**
- `pt-BR` → `pb`
- `zh-Hans` → `zh`
- `zh-Hant` → `zt`
- `en` → `en` (no change)

#### model2iso()

Converts model codes back to ISO codes for API responses:

[libretranslate/language.py:26-35]()

- Handles strings, lists, and dictionaries (for detection results)
- Converts to lowercase
- Maps model codes to ISO codes using `aliases` dictionary
- Returns ISO code or original if no mapping exists

**Example conversions:**
- `pb` → `pt-BR`
- `zh` → `zh-Hans`
- `zt` → `zh-Hant`
- `en` → `en` (no change)

Sources: [libretranslate/language.py:9-35]()

---

## Language Aliases

The alias system is defined by two dictionaries in the language module:

[libretranslate/language.py:9-14]()

### Aliases Mapping

```python
aliases = {
    'pb': 'pt-BR',
    'zh': 'zh-Hans',
    'zt': 'zh-Hant',
}
```

| Model Code | ISO Code | Language |
|------------|----------|----------|
| `pb` | `pt-BR` | Portuguese (Brazil) |
| `zh` | `zh-Hans` | Simplified Chinese |
| `zt` | `zh-Hant` | Traditional Chinese |

### Reverse Aliases

The `rev_aliases` dictionary is automatically generated by reversing the `aliases` mapping:

```python
rev_aliases = {v.lower(): k for k, v in aliases.items()}
```

This creates:

| ISO Code | Model Code |
|----------|------------|
| `pt-br` | `pb` |
| `zh-hans` | `zh` |
| `zh-hant` | `zt` |

All lookups are case-insensitive due to lowercase conversion in the conversion functions.

```mermaid
graph TB
    subgraph "API Request"
        RequestISO["source: 'pt-BR'<br/>target: 'zh-Hans'"]
    end
    
    subgraph "iso2model Conversion"
        RevAliases["rev_aliases lookup"]
        ModelCodes["source: 'pb'<br/>target: 'zh'"]
    end
    
    subgraph "Translation Processing"
        LanguageLookup["Find language in<br/>languages list"]
        GetTranslation["src_lang.get_translation(tgt_lang)"]
    end
    
    subgraph "Response Conversion"
        Aliases["aliases lookup"]
        ResponseISO["language: 'pt-BR'"]
    end
    
    RequestISO-->RevAliases
    RevAliases-->ModelCodes
    ModelCodes-->LanguageLookup
    LanguageLookup-->GetTranslation
    GetTranslation-->Aliases
    Aliases-->ResponseISO
```

Sources: [libretranslate/language.py:9-14]()

---

## Language Variant Fallback System

LibreTranslate includes a fallback mechanism to handle cases where a requested language variant doesn't have a corresponding model installed, but a related variant does.

### Fallback Function

The `get_language_with_fallback()` function implements this logic:

[libretranslate/language.py:50-68]()

### Fallback Mappings

```mermaid
graph LR
    subgraph "Portuguese Variants"
        pt["pt<br/>(Portuguese)"]
        pb["pb<br/>(Brazilian Portuguese)"]
        pt<-->pb
    end
    
    subgraph "Chinese Variants"
        zh["zh<br/>(Simplified Chinese)"]
        zt["zt<br/>(Traditional Chinese)"]
        zh<-->zt
    end
```

The fallback system uses this mapping:

| Primary Code | Fallback Codes |
|--------------|----------------|
| `pt` | `['pb']` |
| `pb` | `['pt']` |
| `zh` | `['zt']` |
| `zt` | `['zh']` |

### Fallback Process

1. **Direct lookup**: Attempt to find language with exact code match
2. **Fallback lookup**: If not found, check defined fallbacks in order
3. **None returned**: If no match or fallback found, return `None`

This function is used during language detection when `source` is `"auto"`:

[libretranslate/app.py:794-797]()

**Example scenario:**
- User requests detection and gets `pt` (generic Portuguese)
- If `pt` model not installed but `pb` (Brazilian Portuguese) is installed
- System automatically uses `pb` as fallback
- Translation proceeds without error

Sources: [libretranslate/language.py:50-68](), [libretranslate/app.py:794-797]()

---

## Language Loading and Initialization

Languages are loaded during application startup through a multi-step initialization process.

### Load Sequence

```mermaid
graph TB
    subgraph "Application Startup"
        create_app["create_app(args)"]
        boot["boot()<br/>libretranslate/init.py"]
    end
    
    subgraph "Language Loading"
        load_languages["load_languages()"]
        get_installed["argostranslate.translate<br/>.get_installed_languages()"]
        global_languages["__languages<br/>global variable"]
    end
    
    subgraph "Data Structures"
        languages_list["languages<br/>(list of Language objects)"]
        language_pairs_dict["language_pairs<br/>(dict: code -> [target_codes])"]
    end
    
    subgraph "Caching"
        load_lang_codes["load_lang_codes()<br/>@lru_cache"]
        lang_codes_tuple["tuple of language codes"]
    end
    
    create_app-->boot
    boot-->load_languages
    load_languages-->get_installed
    get_installed-->global_languages
    global_languages-->languages_list
    languages_list-->language_pairs_dict
    load_lang_codes-->global_languages
    load_lang_codes-->lang_codes_tuple
```

### load_languages()

The primary function for loading installed Argos Translate language models:

[libretranslate/language.py:37-43]()

- Uses global `__languages` variable for caching
- Calls `argostranslate.translate.get_installed_languages()`
- Returns list of language objects with `.code` and `.name` attributes
- Each language object has `.translations_from` containing available translation pairs

### Language Pairs Construction

After loading languages, the application constructs a mapping of source languages to their available targets:

[libretranslate/app.py:211-214]()

```python
language_pairs = {}
for lang in languages:
    language_pairs[lang.code] = sorted([l.to_lang.code for l in lang.translations_from])
```

This creates a dictionary structure like:
```python
{
    'en': ['ar', 'de', 'es', 'fr', 'it', ...],
    'es': ['en', 'fr', 'de', ...],
    'fr': ['en', 'es', 'de', ...],
    ...
}
```

### Cached Language Codes

For efficient language detection, language codes are cached using `@lru_cache`:

[libretranslate/language.py:45-48]()

This function:
- Returns a tuple of all available language codes
- Cached indefinitely (`maxsize=None`)
- Used by `Detector` class in language detection

Sources: [libretranslate/language.py:37-48](), [libretranslate/app.py:211-214]()

---

## Language Filtering

LibreTranslate supports limiting which languages are loaded through the `--load-only` configuration option.

### Configuration

The `--load-only` argument accepts a comma-separated list of language codes:

[libretranslate/main.py:191-196]()

**Example:**
```bash
libretranslate --load-only en,es,fr,de
```

Or via environment variable:
```bash
LT_LOAD_ONLY=en,es,fr,de
```

This filtering is applied during the `boot()` initialization phase before languages are loaded, restricting which Argos Translate models are made available to the application.

Sources: [libretranslate/main.py:191-196](), [libretranslate/default_values.py:185-188]()

---

## Integration with Translation Flow

Language management integrates with the translation endpoints through several key touchpoints:

```mermaid
graph TB
    subgraph "Request Processing"
        translate_endpoint["/translate endpoint"]
        iso2model_call["iso2model(request params)"]
    end
    
    subgraph "Language Validation"
        find_src["Find src_lang in languages list"]
        find_tgt["Find tgt_lang in languages list"]
        check_pair["src_lang.get_translation(tgt_lang)"]
    end
    
    subgraph "Auto Detection Path"
        detect_langs["detect_languages(text)"]
        fallback["get_language_with_fallback()"]
    end
    
    subgraph "Response"
        model2iso_call["model2iso(detected_lang)"]
        json_response["JSON response with ISO codes"]
    end
    
    translate_endpoint-->iso2model_call
    iso2model_call-->find_src
    iso2model_call-->find_tgt
    find_src-->check_pair
    find_tgt-->check_pair
    
    translate_endpoint-->detect_langs
    detect_langs-->fallback
    fallback-->find_src
    
    check_pair-->model2iso_call
    model2iso_call-->json_response
```

### Key Integration Points

1. **Parameter Conversion**: All incoming language codes converted via `iso2model()` 
   - [libretranslate/app.py:728-729]() for `/translate`
   - [libretranslate/app.py:968-969]() for `/translate_file`

2. **Language Lookup**: Converted codes used to find language objects in `languages` list
   - [libretranslate/app.py:800]() for source language
   - [libretranslate/app.py:808]() for target language

3. **Translation Pair Validation**: Check if translation direction is supported
   - [libretranslate/app.py:824-826]() (batch mode)
   - [libretranslate/app.py:850-852]() (single mode)

4. **Response Conversion**: Detection results converted back via `model2iso()`
   - [libretranslate/app.py:846]() (batch detection)
   - [libretranslate/app.py:869]() (single detection)

5. **Frontend Configuration**: Default source/target languages resolved from configuration
   - [libretranslate/app.py:217-249]()

Sources: [libretranslate/app.py:728-729](), [libretranslate/app.py:800-852](), [libretranslate/app.py:968-969]()

---

## Error Handling

The language management system provides specific error messages for invalid language codes:

### Unsupported Language Error

When a requested language code doesn't match any loaded model (after alias conversion and fallback attempts):

[libretranslate/app.py:806]()
[libretranslate/app.py:811]()

Error response:
```json
{
  "error": "es is not supported"
}
```

### Unavailable Translation Pair Error

When source and target languages are both valid but no translation model exists between them:

[libretranslate/app.py:826]()

Error response:
```json
{
  "error": "Spanish (es) is not available as a target language from English (en)"
}
```

This error includes localized language names using the `_lazy()` function for internationalization.

Sources: [libretranslate/app.py:806-811](), [libretranslate/app.py:826]()

---

# Page: API Keys and Rate Limiting

# API Keys and Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This page documents LibreTranslate's API key authentication system and rate limiting implementation. These features allow server administrators to control API usage, implement access controls, and prevent abuse of translation resources. For information about deployment configurations related to these features, see [Configuration Options](#3.3).

## Overview

LibreTranslate provides a configurable system for managing API access through API keys and rate limits. When enabled, these systems allow:

1. Authentication of API clients using unique API keys
2. Different rate limits for different API keys
3. Character limits per request 
4. Abuse prevention through request throttling
5. IP-based flood protection

The following diagram shows how API keys and rate limiting fit into the request flow:

```mermaid
sequenceDiagram
    participant Client
    participant AccessCheck as "access_check() Decorator"
    participant RateLimiter as "Flask Limiter"
    participant ApiKeysDb as "api_keys_db (Database/RemoteDatabase)"
    participant Endpoint as "API Endpoint Function"
    participant Storage as "Storage (Memory/Redis)"
    
    Client->>AccessCheck: API Request with/without api_key
    
    alt Check for banned IPs
        AccessCheck->>Storage: flood.is_banned(ip)
        Storage-->>AccessCheck: Returns banned status
        alt If banned
            AccessCheck-->>Client: 403 Forbidden (Too many violations)
        end
    end
    
    alt If API keys enabled
        AccessCheck->>ApiKeysDb: lookup(api_key)
        ApiKeysDb-->>AccessCheck: API key limits or None
        alt If invalid key
            AccessCheck-->>Client: 403 Forbidden (Invalid API key)
        else If key required but missing
            AccessCheck-->>Client: 400 Bad Request (API key required)
        end
    end
    
    AccessCheck->>RateLimiter: Check rate limits
    RateLimiter->>Storage: Check request count
    Storage-->>RateLimiter: Current request count
    
    alt If rate limit exceeded
        RateLimiter->>Storage: flood.report(ip)
        RateLimiter-->>Client: 429 Too Many Requests
    else Continue
        RateLimiter->>Endpoint: Execute API endpoint function
        Endpoint-->>Client: Response
        RateLimiter->>Storage: Record request cost
    end
```

Sources: [libretranslate/app.py:246-282](), [libretranslate/app.py:320-395]()

## API Keys System

### Key Storage and Validation

LibreTranslate supports two methods for API key storage and validation:

1. **Local Database**: Stores API keys in a SQLite database file
2. **Remote Database**: Validates keys against a remote endpoint

The API key system is enabled by passing the `--api-keys` flag when starting the server. When a request includes an API key, the system validates it and retrieves the associated rate limits.

```mermaid
classDiagram
    class Database {
        +lookup(api_key): tuple or None
        +add_key(key, req_limit, char_limit): None
        +remove_key(key): None
        +get_keys(): list
    }
    
    class RemoteDatabase {
        +lookup(api_key): tuple or None
    }
    
    class get_req_api_key {
        +request: Flask Request
        +returns: string or None
    }
    
    class get_req_limits {
        +default_limit: int
        +api_keys_db: Database
        +db_multiplier: int
        +multiplier: int
        +returns: int
    }
    
    class get_char_limit {
        +default_limit: int
        +api_keys_db: Database
        +returns: int
    }
    
    Database <|-- RemoteDatabase
    get_req_api_key --> Database: provides key for
    Database --> get_req_limits: provides limits for
    Database --> get_char_limit: provides char_limit for
```

Sources: [libretranslate/app.py:71-78](), [libretranslate/app.py:106-117](), [libretranslate/app.py:120-132](), [libretranslate/app.py:244-249]()

### Managing API Keys

API keys can be managed using the `ltmanage keys` command-line tool. Each API key can have custom request and character limits.

| Command | Description | Example |
|---------|-------------|---------|
| `ltmanage keys` | List all API keys | `ltmanage keys` |
| `ltmanage keys add LIMIT` | Add a new key with request limit | `ltmanage keys add 120` |
| `ltmanage keys add LIMIT --char-limit CHARS` | Add key with request and character limits | `ltmanage keys add 120 --char-limit 5000` |
| `ltmanage keys remove KEY` | Remove an API key | `ltmanage keys remove abcd-1234` |

When using a custom API keys database path, specify it with `--api-keys-db-path`:

```
ltmanage keys --api-keys-db-path custom/path/api_keys.db add 120
```

Sources: [README.md:292-328]()

## Rate Limiting Architecture

### Rate Limiting Strategies

LibreTranslate uses [Flask-Limiter](https://flask-limiter.readthedocs.io/) to implement rate limits at different time scales:

1. **Per-minute limits**: Basic rate limiting using the `--req-limit` parameter
2. **Hourly limits**: More granular control with decay using `--hourly-req-limit`
3. **Daily limits**: Long-term usage control using `--daily-req-limit`

The rate limits can be defined globally and overridden per API key. If no limits are set, all requests are allowed.

```mermaid
flowchart TD
    Start["Rate Limit Request"]
    GetKey["get_req_api_key()"]
    LookupKey["api_keys_db.lookup(api_key)"]
    CalcLimit["get_req_limits(default_limit, api_keys_db)"]
    CheckLimit["Check against storage"]
    ApplyCost["Apply request cost"]
    Allow["Allow request"]
    Block["429 Too Many Requests"]
    
    Start --> GetKey
    GetKey --> LookupKey
    LookupKey --> CalcLimit
    CalcLimit --> CheckLimit
    
    CheckLimit -->|Under limit| Allow --> ApplyCost
    CheckLimit -->|Over limit| Block
    
    subgraph "rate_limit_calculation"
        GetCost["Calculate request cost"]
        TimeCost["Add time-based cost if --req-time-cost > 0"]
        BatchCost["Add batch cost for multiple translations"]
        FileCost["Add file size cost for file translations"]
        
        GetCost --> TimeCost
        GetCost --> BatchCost
        GetCost --> FileCost
    end
    
    ApplyCost --> GetCost
```

Sources: [libretranslate/app.py:135-162](), [libretranslate/app.py:252-282]()

### Request Cost Calculation

Different types of requests have different "costs" against the rate limit:

1. **Basic translation**: Cost of 1
2. **Batch translation**: Cost equal to the number of texts in the batch
3. **File translation**: Cost proportional to file size divided by character limit
4. **Time-based cost**: Option to adjust cost based on request processing time

The system calculates these costs and deducts them from the available request quota.

Sources: [libretranslate/app.py:252-258](), [libretranslate/app.py:686-687](), [libretranslate/app.py:902-903]()

## Authentication Workflows

### Standard API Key Authentication

By default, API keys are optional but provide higher rate limits. To make API keys mandatory, set `--req-limit` to 0 and add the `--api-keys` flag.

### Origin-Based Authentication

Using the `--require-api-key-origin` option, you can require API keys only for requests that don't match a specific origin domain. This allows your website to use the API without a key while requiring keys for external applications.

### Secret-Based Authentication

The `--require-api-key-secret` option implements an additional security layer requiring a shared secret for requests without an API key. This option includes anti-scraping measures to prevent unauthorized API usage.

```mermaid
flowchart TD
    Request["API Request"]
    CheckIP["Check IP in flood.is_banned()"]
    CheckKey["Check API Key"]
    CheckKeyExists["api_keys_db.lookup(key)"]
    CheckOrigin["Check request origin vs --require-api-key-origin"]
    CheckSecret["Check secret vs secret.secret_match()"]
    AllowAccess["Allow Access"]
    DenyAccess["Deny Access (403/400)"]
    
    Request --> CheckIP
    CheckIP -->|Not banned| CheckKey
    CheckIP -->|Banned| DenyAccess
    
    CheckKey -->|Has key| CheckKeyExists
    CheckKeyExists -->|Valid key| AllowAccess
    CheckKeyExists -->|Invalid key| DenyAccess
    
    CheckKey -->|No key| CheckOrigin
    CheckOrigin -->|Origin matches| AllowAccess
    CheckOrigin -->|Origin doesn't match| CheckSecret
    
    CheckSecret -->|Secret matches| AllowAccess
    CheckSecret -->|Secret doesn't match| DenyAccess
```

Sources: [libretranslate/app.py:320-366](), [libretranslate/secret.py:69-121]()

## Flood Protection and Banning

LibreTranslate implements a flood protection system that can temporarily ban IP addresses that repeatedly violate rate limits.

### Ban Mechanism

When a client receives a 429 (Too Many Requests) response, their IP address is reported to the flood protection system. After a configurable number of violations (`--req-flood-threshold`), the IP is banned, receiving 403 Forbidden responses to all requests.

### Forgiveness System

The system includes a forgiveness mechanism that gradually reduces violation counts over time, allowing banned users to eventually regain access.

```mermaid
flowchart TD
    RateExceed["Rate limit exceeded (429)"]
    ReportIP["flood.report(ip)"]
    IncViolation["Increment violation count"]
    CheckThreshold["Is count >= threshold?"]
    BanIP["Ban IP (403 responses)"]
    ForgiveTask["Scheduled forgive_banned() task"]
    DecreaseCount["Decrease violation count"]
    RemoveBan["Remove ban when count reaches 0"]
    
    RateExceed --> ReportIP
    ReportIP --> IncViolation
    IncViolation --> CheckThreshold
    CheckThreshold -->|Yes| BanIP
    
    ForgiveTask --> DecreaseCount
    DecreaseCount --> RemoveBan
```

Sources: [libretranslate/flood.py:1-47](), [libretranslate/app.py:407-408]()

## Character Limits

LibreTranslate allows setting character limits for translation requests to prevent resource abuse:

1. **Global limit**: Set with the `--char-limit` parameter when starting the server
2. **Per-key limit**: Set when creating an API key with `--char-limit`

When a request comes in, the system checks:
1. If the client has an API key with a custom character limit
2. Otherwise, it uses the global limit

The limit is enforced on a per-text basis (not per request). For batch translations, each text must be within the limit.

Sources: [libretranslate/app.py:120-132](), [libretranslate/app.py:664-684]()

## Storage Backend

The rate limiting and API key systems rely on a storage backend to persist data. LibreTranslate supports two storage options:

1. **Memory storage**: Simple in-memory storage suitable for single-instance deployments
2. **Redis storage**: Distributed storage for multi-instance deployments

The storage backend is selected using the `--shared-storage` parameter, with the default being memory storage.

```mermaid
classDiagram
    class Storage {
        <<abstract>>
        +exists(key): bool
        +set_bool(key, value): None
        +get_bool(key): bool
        +set_int(key, value): None
        +get_int(key): int
        +set_str(key, value): None
        +get_str(key): str
        +set_hash_int(ns, key, value): None
        +get_hash_int(ns, key): int
        +inc_hash_int(ns, key): None
        +dec_hash_int(ns, key): None
        +get_hash_keys(ns): list
        +del_hash(ns, key): None
    }
    
    class MemoryStorage {
        -store: dict
        +exists(key): bool
        +set_bool(key, value): None
        +get_bool(key): bool
        +set_int(key, value): None
        +get_int(key): int
        +set_str(key, value): None
        +get_str(key): str
        +set_hash_int(ns, key, value): None
        +get_hash_int(ns, key): int
        +inc_hash_int(ns, key): None
        +dec_hash_int(ns, key): None
        +get_hash_keys(ns): list
        +del_hash(ns, key): None
    }
    
    class RedisStorage {
        -conn: Redis
        +exists(key): bool
        +set_bool(key, value): None
        +get_bool(key): bool
        +set_int(key, value): None
        +get_int(key): int
        +set_str(key, value): None
        +get_str(key): str
        +set_hash_int(ns, key, value): None
        +get_hash_int(ns, key): int
        +inc_hash_int(ns, key): None
        +dec_hash_int(ns, key): None
        +get_hash_keys(ns): list
        +del_hash(ns, key): None
    }
    
    Storage <|-- MemoryStorage
    Storage <|-- RedisStorage
```

Sources: [libretranslate/storage.py:1-166]()

## Command-Line Configuration Options

The following command-line options control API keys and rate limiting behavior:

| Option | Description | Default | Environment Variable |
|--------|-------------|---------|---------------------|
| `--api-keys` | Enable API keys database | Disabled | `LT_API_KEYS` |
| `--require-api-key-origin` | Require API key unless request origin matches domain | No restrictions | `LT_REQUIRE_API_KEY_ORIGIN` |
| `--require-api-key-secret` | Require API key unless client sends matching secret | No secrets required | `LT_REQUIRE_API_KEY_SECRET` |
| `--req-limit` | Maximum requests per minute per client | No limit | `LT_REQ_LIMIT` |
| `--req-limit-storage` | Storage URI for request limit data | `memory://` | `LT_REQ_LIMIT_STORAGE` |
| `--req-time-cost` | Consider time cost for request limiting | No time cost | `LT_REQ_TIME_COST` |
| `--hourly-req-limit` | Hourly request limit | No limit | `LT_HOURLY_REQ_LIMIT` |
| `--daily-req-limit` | Daily request limit | No limit | `LT_DAILY_REQ_LIMIT` |
| `--char-limit` | Character limit per text | No limit | `LT_CHAR_LIMIT` |
| `--batch-limit` | Maximum texts per batch request | No limit | `LT_BATCH_LIMIT` |
| `--api-keys-db-path` | Path for API keys database | `db/api_keys.db` | `LT_API_KEYS_DB_PATH` |
| `--api-keys-remote` | Remote endpoint for API key validation | Use local DB | `LT_API_KEYS_REMOTE` |
| `--get-api-key-link` | Link shown in UI to get API key | No link shown | `LT_GET_API_KEY_LINK` |
| `--req-flood-threshold` | Violations before IP ban | Not enabled | `LT_REQ_FLOOD_THRESHOLD` |
| `--shared-storage` | Storage URI for multi-process data sharing | `memory://` | `LT_SHARED_STORAGE` |

Sources: [README.md:195-231]()

## Example Usage Patterns

### Enforcing API Keys for All Clients

To require all clients to use an API key:

```bash
libretranslate --api-keys --req-limit 0
```

### Different Rate Limits for Anonymous vs. Authenticated Users

To allow anonymous users limited access but give higher limits to API key holders:

```bash
libretranslate --api-keys --req-limit 10
```
Then create API keys with higher limits:
```bash
ltmanage keys add 100
```

### Website-Only Access

To allow only your website to use the API without a key:

```bash
libretranslate --api-keys --req-limit 0 --require-api-key-origin "^https://mywebsite\.com$"
```

Sources: [README.md:292-328](), [libretranslate/app.py:320-366]()

---

# Page: Suggestions System

# Suggestions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



The Suggestions System provides a mechanism for users to submit improved translations to help enhance translation quality. When enabled, users can propose better alternative translations for specific source-target language pairs, which are stored in a database for potential future use in training or evaluating translation models.

For information about the main translation functionality, see [Translation Endpoints](#2.1). For details on how API keys control access to various endpoints including suggestions, see [API Keys and Rate Limiting](#2.4).

## Purpose and Scope

The Suggestions System allows end users to contribute translation improvements by submitting their own translations for specific text snippets. This feedback mechanism can be used by server operators to:

- Collect user-submitted translation improvements
- Build datasets for model fine-tuning or evaluation
- Identify common translation issues or language pairs that need improvement

The system is optional and disabled by default. When enabled, it exposes the `/suggest` endpoint without requiring authentication, though server operators can implement additional access controls if needed.

**Sources:** [libretranslate/app.py:1228-1309]()

## Configuration

The Suggestions System is controlled by a single boolean configuration option that determines whether the feature is enabled or disabled.

### Configuration Options

| Option | CLI Flag | Environment Variable | Default | Description |
|--------|----------|---------------------|---------|-------------|
| Suggestions | `--suggestions` | `LT_SUGGESTIONS` | `False` | Enable or disable user suggestions |

**Sources:** [libretranslate/main.py:211-213](), [libretranslate/default_values.py:199-203]()

### Enabling Suggestions

Via command line:
```bash
libretranslate --suggestions
```

Via environment variable:
```bash
LT_SUGGESTIONS=true libretranslate
```

Via Docker:
```bash
docker run -e LT_SUGGESTIONS=true libretranslate/libretranslate
```

**Sources:** [libretranslate/main.py:211-213](), [libretranslate/default_values.py:199-203]()

## API Endpoint

The suggestions functionality is exposed through a single POST endpoint at `/suggest`.

### Endpoint: POST /suggest

Submit a translation improvement suggestion.

#### Request Parameters

The endpoint accepts the following parameters via form data or JSON:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `q` | string | Yes | Original source text |
| `s` | string | Yes | Suggested translation |
| `source` | string | Yes | Source language code (e.g., "en") |
| `target` | string | Yes | Target language code (e.g., "es") |

**Sources:** [libretranslate/app.py:1236-1263]()

#### Request Examples

Form data request:
```http
POST /suggest HTTP/1.1
Content-Type: application/x-www-form-urlencoded

q=Hello+world&s=Hola+mundo&source=en&target=es
```

JSON request:
```http
POST /suggest HTTP/1.1
Content-Type: application/json

{
  "q": "Hello world",
  "s": "Hola mundo",
  "source": "en",
  "target": "es"
}
```

**Sources:** [libretranslate/app.py:1287-1297]()

#### Response Format

On success, the endpoint returns:

```json
{
  "success": true
}
```

**HTTP Status Codes:**

| Code | Description |
|------|-------------|
| 200 | Suggestion successfully submitted |
| 400 | Invalid request (missing required parameters) |
| 403 | Suggestions are disabled on the server |

**Sources:** [libretranslate/app.py:1308-1309](), [libretranslate/app.py:1284-1285]()

#### Error Responses

If suggestions are disabled:
```json
{
  "error": "Suggestions are disabled on this server."
}
```

If a required parameter is missing:
```json
{
  "error": "Invalid request: missing q parameter"
}
```

**Sources:** [libretranslate/app.py:1284-1285](), [libretranslate/app.py:1299-1306]()

## Request Processing Flow

### Suggestion Submission Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Flask as "Flask App"
    participant Validator as "Parameter Validation"
    participant ISO as "iso2model()"
    participant SugDB as "SuggestionsDatabase"
    
    Client->>Flask: POST /suggest
    Note over Client,Flask: q, s, source, target
    
    Flask->>Flask: Check args.suggestions
    
    alt Suggestions Disabled
        Flask-->>Client: 403 Forbidden
        Note over Client,Flask: "Suggestions are disabled"
    else Suggestions Enabled
        Flask->>Validator: Extract parameters
        
        alt JSON Request
            Validator->>Validator: get_json_dict()
            Validator->>Validator: Extract from JSON
        else Form Data
            Validator->>Validator: request.values.get()
        end
        
        Validator->>Validator: Validate required params
        
        alt Missing Parameter
            Validator-->>Client: 400 Bad Request
            Note over Client,Validator: "Invalid request: missing X parameter"
        else All Parameters Present
            Validator->>ISO: iso2model(source)
            ISO-->>Validator: source_lang code
            Validator->>ISO: iso2model(target)
            ISO-->>Validator: target_lang code
            
            Validator->>SugDB: add(q, s, source_lang, target_lang)
            SugDB->>SugDB: Store suggestion
            
            SugDB-->>Flask: Success
            Flask-->>Client: 200 OK {"success": true}
        end
    end
```

**Sources:** [libretranslate/app.py:1228-1309]()

### Parameter Processing

The endpoint processes parameters through several stages:

1. **Request Type Detection** - Determines if the request is JSON or form data
2. **Parameter Extraction** - Extracts `q`, `s`, `source`, and `target` parameters
3. **Language Code Conversion** - Converts ISO language codes to internal model codes using `iso2model()`
4. **Validation** - Ensures all required parameters are present
5. **Storage** - Persists the suggestion to the database

**Sources:** [libretranslate/app.py:1287-1308]()

## Database Storage

### SuggestionsDatabase Class

Suggestions are stored using the `SuggestionsDatabase` class, which is imported from the `libretranslate.suggestions` module.

```mermaid
graph TB
    subgraph "Suggestions Module"
        SugDB["SuggestionsDatabase"]
        AddMethod["add(q, s, source_lang, target_lang)"]
    end
    
    subgraph "Storage"
        DBFile[("Suggestions Database<br/>SQLite or similar")]
    end
    
    subgraph "Endpoint Handler"
        SuggestRoute["/suggest route handler"]
    end
    
    SuggestRoute -->|"Instantiate"| SugDB
    SugDB -->|"Call"| AddMethod
    AddMethod -->|"Write"| DBFile
    
    Note1["Each suggestion stores:<br/>- Original text (q)<br/>- Suggested translation (s)<br/>- Source language<br/>- Target language"]
    
    AddMethod -.->|"Stores"| Note1
```

**Sources:** [libretranslate/app.py:39](), [libretranslate/app.py:1308]()

### Database Schema

While the exact schema is defined in the `libretranslate.suggestions` module (not shown in provided files), the `add()` method signature indicates the stored data includes:

| Field | Description |
|-------|-------------|
| Original Text (`q`) | The source text that was translated |
| Suggestion (`s`) | The user's proposed translation |
| Source Language | Language code of the original text |
| Target Language | Language code of the suggested translation |

**Sources:** [libretranslate/app.py:1308]()

## Frontend Integration

### Feature Discovery

The frontend can determine whether suggestions are enabled by querying the `/frontend/settings` endpoint.

#### Endpoint: GET /frontend/settings

Returns frontend configuration including the suggestions status:

```json
{
  "charLimit": -1,
  "frontendTimeout": 500,
  "apiKeys": false,
  "keyRequired": false,
  "suggestions": true,
  "filesTranslation": true,
  "supportedFilesFormat": [".txt", ".odt", ".docx", ...],
  "language": {
    "source": {"code": "auto", "name": "Auto Detect"},
    "target": {"code": "es", "name": "Spanish"}
  }
}
```

The `suggestions` field is a boolean indicating whether the feature is enabled.

**Sources:** [libretranslate/app.py:1147-1226](), [libretranslate/app.py:1212]()

### Frontend Settings Flow

```mermaid
graph LR
    subgraph "Frontend Application"
        UI["User Interface"]
        Settings["Settings Manager"]
    end
    
    subgraph "Backend"
        SettingsEP["/frontend/settings endpoint"]
        ArgsConfig["args.suggestions"]
    end
    
    UI -->|"GET /frontend/settings"| SettingsEP
    SettingsEP -->|"Read"| ArgsConfig
    ArgsConfig -->|"suggestions: bool"| SettingsEP
    SettingsEP -->|"JSON response"| Settings
    Settings -->|"Show/hide suggestion UI"| UI
```

**Sources:** [libretranslate/app.py:1147-1226](), [libretranslate/app.py:1212]()

## System Architecture

### Component Integration Diagram

```mermaid
graph TB
    subgraph "Configuration Layer"
        CLI["CLI Argument<br/>--suggestions"]
        ENV["Environment Variable<br/>LT_SUGGESTIONS"]
        DefVal["default_values.py<br/>SUGGESTIONS"]
    end
    
    subgraph "Application Layer - app.py"
        CreateApp["create_app(args)"]
        SuggestHandler["/suggest route handler<br/>lines 1228-1309"]
        SettingsHandler["/frontend/settings handler<br/>lines 1147-1226"]
    end
    
    subgraph "Data Layer"
        SugDBClass["SuggestionsDatabase class<br/>from .suggestions"]
        SugDBInstance["SuggestionsDatabase()<br/>instantiated per request"]
        AddMethod["add(q, s, source_lang, target_lang)"]
    end
    
    subgraph "External Access"
        WebUI["Web UI"]
        APIClient["API Clients"]
    end
    
    CLI -->|"Parsed by"| DefVal
    ENV -->|"Read by"| DefVal
    DefVal -->|"args.suggestions"| CreateApp
    
    CreateApp -->|"Registers"| SuggestHandler
    CreateApp -->|"Registers"| SettingsHandler
    
    WebUI -->|"GET"| SettingsHandler
    SettingsHandler -->|"Returns suggestions status"| WebUI
    
    APIClient -->|"POST"| SuggestHandler
    WebUI -->|"POST"| SuggestHandler
    
    SuggestHandler -->|"Checks args.suggestions"| CreateApp
    SuggestHandler -->|"Instantiates"| SugDBInstance
    SugDBInstance -.->|"Instance of"| SugDBClass
    SugDBInstance -->|"Calls"| AddMethod
```

**Sources:** [libretranslate/app.py:39](), [libretranslate/app.py:1228-1309](), [libretranslate/app.py:1212](), [libretranslate/default_values.py:199-203]()

## Implementation Details

### Route Handler Structure

The `/suggest` endpoint handler in `app.py` follows this structure:

1. **Feature Check** - Returns 403 if `args.suggestions` is False
2. **Request Parsing** - Handles both JSON and form data requests
3. **Parameter Extraction** - Retrieves `q`, `s`, `source`, and `target`
4. **Validation** - Ensures all required parameters are present (returns 400 if missing)
5. **Language Code Conversion** - Converts ISO codes to internal model codes
6. **Storage** - Calls `SuggestionsDatabase().add()` to persist the suggestion
7. **Response** - Returns `{"success": True}` on successful storage

**Sources:** [libretranslate/app.py:1228-1309]()

### No Authentication Required

Unlike other endpoints that may require API keys, the `/suggest` endpoint does not use the `@access_check` decorator. This means:

- Suggestions can be submitted without an API key
- No rate limiting is applied by default (unless server-wide limits are configured)
- No flood protection specific to suggestions

Server operators who want to restrict suggestion submissions should implement additional middleware or modify the endpoint handler.

**Sources:** [libretranslate/app.py:1228](), [libretranslate/app.py:333-421]()

### Language Code Handling

The endpoint uses `iso2model()` to convert user-provided ISO language codes to internal model codes before storage:

```
User Input (ISO) → iso2model() → Internal Code → Database
    "en"         →               →     "en"      → Storage
    "zh"         →               →     "zh"      → Storage
```

This ensures consistency with the rest of the system's language handling.

**Sources:** [libretranslate/app.py:1291-1292](), [libretranslate/app.py:1296-1297]()

## Usage Examples

### Submitting a Suggestion via cURL

```bash
# Form data submission
curl -X POST http://localhost:5000/suggest \
  -d "q=Hello world" \
  -d "s=Hola mundo" \
  -d "source=en" \
  -d "target=es"

# JSON submission
curl -X POST http://localhost:5000/suggest \
  -H "Content-Type: application/json" \
  -d '{
    "q": "Hello world",
    "s": "Hola mundo",
    "source": "en",
    "target": "es"
  }'
```

### Checking if Suggestions are Enabled

```bash
curl http://localhost:5000/frontend/settings | jq '.suggestions'
# Returns: true or false
```

**Sources:** [libretranslate/app.py:1228-1309](), [libretranslate/app.py:1147-1226]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [VERSION](VERSION)
- [docker-compose.cuda.yml](docker-compose.cuda.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/arm.Dockerfile](docker/arm.Dockerfile)
- [docker/cuda.Dockerfile](docker/cuda.Dockerfile)
- [docker/root-with-sshd.Dockerfile](docker/root-with-sshd.Dockerfile)
- [docker/user-with-api-key.Dockerfile](docker/user-with-api-key.Dockerfile)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the available deployment options for LibreTranslate, including Python/pip installation, Docker containers, and orchestration platforms. It describes the deployment architecture, build artifacts, and guidance for choosing the appropriate deployment method.

For detailed step-by-step instructions on specific deployment methods, see:
- Python installation and development setup: [Python Installation](#3.1)
- Docker and Docker Compose deployment: [Docker Deployment](#3.2)
- Kubernetes cluster deployment: [Kubernetes Deployment](#3.3)
- Complete configuration reference: [Configuration Options](#3.4)

## Deployment Options Overview

LibreTranslate supports multiple deployment approaches to accommodate different environments and requirements:

| Deployment Method | Best For | Build Artifact | Entry Point |
|------------------|----------|----------------|-------------|
| **pip install** | Development, simple production, API integration | Python wheel package | `libretranslate` command or `python -m libretranslate.main` |
| **hatch development** | Active development, testing, contributions | Source code with virtual environment | `hatch run dev` script |
| **Docker (standard)** | Production deployments, multi-architecture support (amd64, arm64) | Container image `libretranslate/libretranslate:latest` | `./scripts/entrypoint.sh` |
| **Docker (CUDA)** | GPU-accelerated translation on NVIDIA hardware | Container image `libretranslate/libretranslate:latest-cuda` | `libretranslate --host "*"` directly |
| **Docker Compose** | Production with volume persistence, easy configuration | `docker-compose.yml` configuration | Managed by Docker Compose |
| **Kubernetes** | Large-scale production, high availability, auto-scaling | Helm charts or manifest files | Kubernetes pod specification |

Sources: [pyproject.toml:5-36](), [docker/Dockerfile:1-48](), [docker/cuda.Dockerfile:1-60](), [docker-compose.yml:1-34]()

## Deployment Architecture

The following diagram illustrates how LibreTranslate progresses from source code to running instances across different deployment paths:

```mermaid
graph TB
    subgraph "Source Repository"
        Git["GitHub Repository<br/>LibreTranslate/LibreTranslate"]
        PyProject["pyproject.toml<br/>Python package definition"]
        Dockerfiles["Dockerfiles<br/>docker/Dockerfile<br/>docker/cuda.Dockerfile<br/>docker/arm.Dockerfile"]
        VERSION["VERSION<br/>1.9.5"]
    end
    
    subgraph "Build Stage"
        PythonBuild["Python Package Build<br/>hatchling backend"]
        DockerBuild["Docker Image Build<br/>Multi-stage compilation"]
        CompileLocales["scripts/compile_locales.py<br/>Babel .po → .mo"]
        InstallModels["scripts/install_models.py<br/>Optional model pre-installation"]
    end
    
    subgraph "Build Artifacts"
        WheelPkg["Python Wheel<br/>libretranslate-1.9.5-py3-none-any.whl"]
        DockerStd["libretranslate/libretranslate:latest<br/>amd64, arm64"]
        DockerCUDA["libretranslate/libretranslate:latest-cuda<br/>amd64 with GPU support"]
    end
    
    subgraph "Deployment Targets"
        LocalPython["Local Python Environment<br/>pip install libretranslate"]
        DevEnv["Development Environment<br/>hatch run dev"]
        DockerRuntime["Docker Runtime<br/>docker run"]
        Compose["Docker Compose<br/>docker-compose.yml"]
        K8s["Kubernetes Cluster<br/>Pods and Services"]
    end
    
    subgraph "Running Instance"
        FlaskApp["Flask Application<br/>libretranslate.app:create_app"]
        Gunicorn["gunicorn<br/>(Docker standard/ARM)"]
        Waitress["waitress<br/>(Direct Python)"]
        EntryPoint["Entry Points:<br/>libretranslate command<br/>ltmanage command"]
    end
    
    Git --> PyProject
    Git --> Dockerfiles
    Git --> VERSION
    
    PyProject --> PythonBuild
    Dockerfiles --> DockerBuild
    
    DockerBuild --> CompileLocales
    DockerBuild --> InstallModels
    
    PythonBuild --> WheelPkg
    DockerBuild --> DockerStd
    DockerBuild --> DockerCUDA
    
    WheelPkg --> LocalPython
    WheelPkg --> DevEnv
    DockerStd --> DockerRuntime
    DockerStd --> Compose
    DockerStd --> K8s
    DockerCUDA --> Compose
    DockerCUDA --> K8s
    
    LocalPython --> Waitress
    DevEnv --> Waitress
    DockerRuntime --> Gunicorn
    Compose --> Gunicorn
    K8s --> Gunicorn
    
    Waitress --> FlaskApp
    Gunicorn --> FlaskApp
    
    EntryPoint --> FlaskApp
```

**Deployment Architecture Overview**

This diagram shows how source code from the Git repository flows through the build pipeline to create deployment artifacts (Python wheels and Docker images), which are then deployed to various runtime environments. The build stage compiles internationalization files and optionally pre-installs language models. Different deployment targets use different WSGI servers: `waitress` for direct Python installations and `gunicorn` for Docker deployments.

Sources: [pyproject.toml:1-144](), [docker/Dockerfile:1-48](), [VERSION:1-2]()

## Docker Image Variants

LibreTranslate provides specialized Docker images for different use cases. The following diagram maps the Dockerfile variants to their intended deployment scenarios:

```mermaid
graph LR
    subgraph "Dockerfile Sources"
        Standard["docker/Dockerfile<br/>Base: python:3.11.14-slim-bookworm<br/>User: libretranslate (1032:1032)"]
        CUDA["docker/cuda.Dockerfile<br/>Base: nvidia/cuda:12.4.1-runtime<br/>GPU: onnxruntime-gpu<br/>ENV: ARGOS_DEVICE_TYPE=auto"]
        ARM["docker/arm.Dockerfile<br/>Base: arm64v8/python:3.11.14-slim<br/>Architecture: ARM64"]
        UserAPIKey["docker/user-with-api-key.Dockerfile<br/>Pre-configured API key<br/>ARG: api_key"]
        RootSSH["docker/root-with-sshd.Dockerfile<br/>SSH server enabled<br/>User: root<br/>ARG: root_password"]
    end
    
    subgraph "Build Arguments"
        WithModels["with_models=true/false<br/>Pre-install language models"]
        Models["models=en,fr,es<br/>Specific language pairs"]
        APIKeyArg["api_key=string<br/>Initial API key"]
    end
    
    subgraph "Use Cases"
        Production["Standard Production<br/>CPU-based translation<br/>Non-root user"]
        GPUProd["GPU Production<br/>NVIDIA hardware acceleration<br/>High-throughput workloads"]
        EdgeDevice["Edge/IoT Devices<br/>Raspberry Pi, ARM servers<br/>Resource-constrained environments"]
        Preconfig["Pre-configured Deployment<br/>Automated provisioning<br/>API key management"]
        Debug["Development/Debug<br/>SSH access for troubleshooting<br/>Root privileges"]
    end
    
    Standard --> Production
    CUDA --> GPUProd
    ARM --> EdgeDevice
    UserAPIKey --> Preconfig
    RootSSH --> Debug
    
    WithModels -.-> Standard
    WithModels -.-> CUDA
    WithModels -.-> ARM
    Models -.-> Standard
    Models -.-> CUDA
    APIKeyArg -.-> UserAPIKey
    APIKeyArg -.-> RootSSH
```

**Docker Image Variants and Use Cases**

The standard Dockerfile creates a minimal, secure image running as a non-root user suitable for most production deployments. The CUDA variant includes GPU runtime libraries and `onnxruntime-gpu` for hardware acceleration. The ARM variant targets 64-bit ARM processors. Specialized variants include pre-configured API keys for automated deployments and SSH server support for debugging scenarios.

Sources: [docker/Dockerfile:1-48](), [docker/cuda.Dockerfile:1-60](), [docker/arm.Dockerfile:1-46](), [docker/user-with-api-key.Dockerfile:1-79](), [docker/root-with-sshd.Dockerfile:1-106]()

## Build Arguments and Model Installation

Docker images support build-time arguments to customize the final image:

```mermaid
graph TB
    subgraph "Build-Time Configuration"
        WithModelsArg["ARG with_models=false<br/>Control model installation"]
        ModelsArg["ARG models=''<br/>Comma-separated language codes"]
        APIKeyArg["ARG api_key=''<br/>(User/Root variants only)"]
    end
    
    subgraph "Build Process"
        CheckModels{"with_models == true?"}
        CheckSpecific{"models specified?"}
        InstallAll["scripts/install_models.py<br/>Install all language models"]
        InstallSpecific["scripts/install_models.py<br/>--load_only_lang_codes"]
        SkipModels["Skip model installation<br/>Download on first use"]
    end
    
    subgraph "Runtime Behavior"
        PreInstalled["Models in image<br/>~/.local directory<br/>Faster startup"]
        LazyLoad["Models downloaded<br/>on first translation request<br/>Smaller image size"]
    end
    
    WithModelsArg --> CheckModels
    ModelsArg --> CheckSpecific
    
    CheckModels -->|Yes| CheckSpecific
    CheckModels -->|No| SkipModels
    
    CheckSpecific -->|Yes| InstallSpecific
    CheckSpecific -->|No| InstallAll
    
    InstallAll --> PreInstalled
    InstallSpecific --> PreInstalled
    SkipModels --> LazyLoad
```

**Build Argument Flow for Model Installation**

Build arguments control whether language models are embedded in the Docker image. Setting `with_models=true` installs models during the build, increasing image size but reducing startup time. The `models` argument limits installation to specific language pairs (e.g., `models=en,fr,es`). Without these arguments, models are downloaded on-demand at runtime.

Sources: [docker/Dockerfile:25-44](), [docker/cuda.Dockerfile:26-52](), [docker/arm.Dockerfile:25-42]()

## Package Distribution

LibreTranslate is distributed through multiple channels:

| Distribution Channel | Package Name | Install Command | Version Source |
|---------------------|--------------|-----------------|----------------|
| **PyPI** | `libretranslate` | `pip install libretranslate` | [VERSION:1]() file |
| **Docker Hub** | `libretranslate/libretranslate` | `docker pull libretranslate/libretranslate:latest` | Git tags |
| **Source** | Git repository | `pip install -e .` or `hatch run dev` | Local [VERSION:1]() |

The package version is managed in a single `VERSION` file ([VERSION:1-2]()) and referenced by both the Python build system ([pyproject.toml:124-125]()) and CI/CD pipelines.

Sources: [pyproject.toml:5-10](), [VERSION:1-2]()

## Quick Start Examples

### Python Package Installation

```bash
# Install from PyPI
pip install libretranslate

# Run with default settings
libretranslate

# Run with custom configuration
libretranslate --host 0.0.0.0 --port 5000 --req-limit 100
```

Entry point: [pyproject.toml:63-65]()

### Docker Standard Deployment

```bash
# Run with ephemeral storage
docker run -p 5000:5000 libretranslate/libretranslate:latest

# Run with persistent volumes
docker run -p 5000:5000 \
  -v libretranslate_models:/home/libretranslate/.local:rw \
  -v libretranslate_db:/app/db \
  -e LT_API_KEYS=true \
  libretranslate/libretranslate:latest
```

### Docker Compose Deployment

```bash
# Standard deployment
docker-compose up -d

# CUDA-enabled deployment
docker-compose -f docker-compose.cuda.yml up -d
```

Configuration files: [docker-compose.yml:1-34](), [docker-compose.cuda.yml:1-35]()

### Development Environment

```bash
# Clone repository
git clone https://github.com/LibreTranslate/LibreTranslate.git
cd LibreTranslate

# Run development server with hatch
hatch run dev

# Run with arguments
hatch run dev --debug --req-limit 10
```

Development script: [pyproject.toml:102]()

Sources: [pyproject.toml:63-65](), [pyproject.toml:102](), [docker-compose.yml:1-34]()

## Configuration Persistence

Different deployment methods handle persistent data storage differently:

```mermaid
graph TB
    subgraph "Data Types"
        APIKeys["API Keys Database<br/>db/api_keys.db<br/>SQLite file"]
        Models["Language Models<br/>~/.local/share/argos-translate<br/>Package files"]
        TempFiles["Temporary Upload Files<br/>upload_dir/<br/>Cleaned by APScheduler"]
    end
    
    subgraph "Python Installation"
        PyAPIKeys["API Keys<br/>Local filesystem<br/>--api-keys-db-path"]
        PyModels["Models<br/>~/.local in user home<br/>Persisted automatically"]
        PyTemp["Temp Files<br/>--upload-dir path<br/>Default: /tmp"]
    end
    
    subgraph "Docker Standard"
        DockerAPIKeys["API Keys<br/>Volume: /app/db<br/>Mount for persistence"]
        DockerModels["Models<br/>Volume: /home/libretranslate/.local<br/>Mount to avoid re-download"]
        DockerTemp["Temp Files<br/>Container ephemeral<br/>Cleaned automatically"]
    end
    
    subgraph "Docker CUDA"
        CUDAAPIKeys["API Keys<br/>Volume: /app/db<br/>Defined in compose"]
        CUDAModels["Models<br/>Volume: /root/.local<br/>Note: root user in CUDA"]
        CUDATemp["Temp Files<br/>Container ephemeral"]
    end
    
    APIKeys --> PyAPIKeys
    APIKeys --> DockerAPIKeys
    APIKeys --> CUDAAPIKeys
    
    Models --> PyModels
    Models --> DockerModels
    Models --> CUDAModels
    
    TempFiles --> PyTemp
    TempFiles --> DockerTemp
    TempFiles --> CUDATemp
```

**Data Persistence Across Deployment Methods**

API keys and language models require persistent storage to avoid re-initialization on restart. Python installations use the local filesystem naturally. Docker deployments require explicit volume mounts: [docker-compose.yml:26-29]() shows commented configuration for `libretranslate_api_keys` and `libretranslate_models` volumes. The CUDA variant uses `/root/.local` instead of `/home/libretranslate/.local` due to running as root user ([docker-compose.cuda.yml:18]()).

Sources: [docker-compose.yml:19-29](), [docker-compose.cuda.yml:16-18]()

## WSGI Server Selection

LibreTranslate uses different WSGI servers depending on the deployment method:

| Deployment | WSGI Server | Configuration | Reason |
|-----------|-------------|---------------|---------|
| **Python direct** | `waitress` ([pyproject.toml:45]()) | Default, automatic | Cross-platform, simple, production-ready |
| **hatch development** | `waitress` | Via `main.py` entry point | Consistent with production behavior |
| **Docker standard** | `gunicorn` ([docker/Dockerfile:19]()) | Via `./scripts/entrypoint.sh` | Better performance, Unix-only |
| **Docker CUDA** | Direct (`libretranslate`) | Skips wrapper script | Simplified for GPU environments |

The standard Dockerfile installs gunicorn ([docker/Dockerfile:19]()) and uses an entrypoint script ([docker/Dockerfile:47]()), while the CUDA Dockerfile runs the `libretranslate` command directly ([docker/cuda.Dockerfile:59]()).

Sources: [pyproject.toml:45](), [docker/Dockerfile:19](), [docker/Dockerfile:47](), [docker/cuda.Dockerfile:59]()

## Environment Variables and Configuration

Runtime configuration is managed through environment variables prefixed with `LT_`:

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>LT_* prefix"]
        CLIArgs["CLI Arguments<br/>--argument format"]
        DefaultValues["libretranslate/default_values.py<br/>DEFAULT_ARGUMENTS dict"]
    end
    
    subgraph "Common Variables"
        Port["LT_PORT<br/>Default: 5000"]
        Host["LT_HOST<br/>Default: 127.0.0.1"]
        APIKeys["LT_API_KEYS<br/>Enable API key system"]
        DBPath["LT_API_KEYS_DB_PATH<br/>Database location"]
        ReqLimit["LT_REQ_LIMIT<br/>Rate limit value"]
        LoadOnly["LT_LOAD_ONLY<br/>Language pairs to load"]
        UpdateModels["LT_UPDATE_MODELS<br/>Check for model updates"]
    end
    
    subgraph "Docker Compose Examples"
        ComposeEnv["docker-compose.yml environment:<br/>LT_API_KEYS=true<br/>LT_API_KEYS_DB_PATH=/app/db/api_keys.db"]
        ComposeCUDA["docker-compose.cuda.yml environment:<br/>LT_REQ_LIMIT=120<br/>LT_UPDATE_MODELS=True<br/>LT_DEBUG=True"]
    end
    
    EnvVars --> Port
    EnvVars --> Host
    EnvVars --> APIKeys
    EnvVars --> DBPath
    EnvVars --> ReqLimit
    EnvVars --> LoadOnly
    EnvVars --> UpdateModels
    
    CLIArgs -.overrides.-> EnvVars
    EnvVars -.overrides.-> DefaultValues
    
    Port --> ComposeEnv
    APIKeys --> ComposeEnv
    DBPath --> ComposeEnv
    
    ReqLimit --> ComposeCUDA
    UpdateModels --> ComposeCUDA
```

**Configuration Hierarchy**

Configuration follows a precedence order: CLI arguments override environment variables, which override default values defined in `libretranslate/default_values.py`. The `LT_` prefix convention prevents namespace collisions. Docker Compose files ([docker-compose.yml:20-25](), [docker-compose.cuda.yml:9-14]()) demonstrate common environment variable usage.

For complete documentation of all configuration options, see [Configuration Options](#3.4).

Sources: [docker-compose.yml:20-25](), [docker-compose.cuda.yml:9-14]()

## Healthcheck Configuration

Docker deployments include healthcheck support for container orchestration:

```mermaid
graph TB
    HealthScript["scripts/healthcheck.py<br/>HTTP health probe"]
    
    subgraph "Docker Compose Configuration"
        Standard["docker-compose.yml<br/>test: ./venv/bin/python scripts/healthcheck.py<br/>interval: 10s<br/>timeout: 4s<br/>retries: 4"]
        CUDA["docker-compose.cuda.yml<br/>Healthcheck commented out<br/>venv path not available"]
    end
    
    subgraph "Orchestrator Integration"
        DockerEngine["Docker Engine<br/>Container restart policy"]
        K8sProbes["Kubernetes<br/>Liveness/Readiness probes"]
    end
    
    HealthScript --> Standard
    Standard --> DockerEngine
    Standard --> K8sProbes
```

**Container Health Monitoring**

The standard Docker Compose configuration ([docker-compose.yml:8-13]()) includes a healthcheck that runs every 10 seconds using the `scripts/healthcheck.py` script. The CUDA variant has this commented out ([docker-compose.cuda.yml:28-34]()) because the virtual environment path differs. Kubernetes deployments should configure liveness and readiness probes using similar HTTP health checks.

Sources: [docker-compose.yml:8-13](), [docker-compose.cuda.yml:28-34]()

## Choosing a Deployment Method

Select your deployment approach based on these criteria:

**Use Python/pip installation when:**
- Developing or testing locally
- Integrating LibreTranslate as a library in another Python application
- Running on a system where Docker is not available
- Need maximum flexibility for debugging

**Use Docker standard image when:**
- Deploying to production on standard CPU hardware (amd64 or arm64)
- Want isolated, reproducible deployments
- Need easy configuration via environment variables
- Running on a platform with Docker support

**Use Docker CUDA image when:**
- Have NVIDIA GPU hardware available
- Need high-throughput translation workloads
- Can benefit from hardware acceleration (10-50x speedup depending on workload)
- Have configured `nvidia-docker` runtime

**Use Docker Compose when:**
- Need persistent storage for API keys and models
- Want declarative configuration management
- Deploying alongside other services in a compose stack
- Require volume management for data persistence

**Use Kubernetes when:**
- Deploying at scale with high availability requirements
- Need automatic scaling based on load
- Managing multiple microservices in a cluster
- Require advanced orchestration features (rolling updates, service discovery)

For production deployments, Docker or Kubernetes approaches are recommended due to better isolation, resource management, and operational tooling.

## Multi-Architecture Support

LibreTranslate Docker images support multiple processor architectures:

| Architecture | Dockerfile | Base Image | Primary Use Case |
|--------------|-----------|------------|------------------|
| **amd64** | [docker/Dockerfile]() | `python:3.11.14-slim-bookworm` | Standard x86_64 servers, cloud instances |
| **arm64** | [docker/arm.Dockerfile]() | `arm64v8/python:3.11.14-slim-bookworm` | Raspberry Pi 4+, ARM servers, Apple Silicon |
| **amd64 (CUDA)** | [docker/cuda.Dockerfile]() | `nvidia/cuda:12.4.1-runtime-ubuntu22.04` | NVIDIA GPU-accelerated translation |

The standard Dockerfile builds for both amd64 and arm64 architectures using Docker's multi-platform build capabilities. The CUDA variant is amd64-only due to NVIDIA GPU driver requirements.

Sources: [docker/Dockerfile:1](), [docker/arm.Dockerfile:1](), [docker/cuda.Dockerfile:1]()

## Build System Overview

LibreTranslate uses `hatchling` as its build backend:

```mermaid
graph LR
    subgraph "Build Configuration"
        PyProject["pyproject.toml<br/>[build-system]<br/>requires: hatchling"]
        VERSION["VERSION file<br/>1.9.5"]
    end
    
    subgraph "Build Process"
        Hatchling["hatchling.build<br/>Build backend"]
        CompileLocales["Babel compile<br/>scripts/compile_locales.py"]
        BuildWheel["Create wheel<br/>libretranslate-1.9.5-py3-none-any.whl"]
    end
    
    subgraph "Artifacts"
        MOFiles["*.mo binary message catalogs<br/>Included via tool.hatch.build.artifacts"]
        Scripts["Entry point scripts<br/>libretranslate<br/>ltmanage"]
    end
    
    PyProject --> Hatchling
    VERSION --> Hatchling
    PyProject --> CompileLocales
    
    Hatchling --> BuildWheel
    CompileLocales --> MOFiles
    
    MOFiles --> BuildWheel
    Scripts --> BuildWheel
```

**Python Package Build System**

The build system uses `hatchling` ([pyproject.toml:1-3]()) as the PEP 517 backend. Version information comes from the `VERSION` file ([pyproject.toml:124-125]()). The build process compiles internationalization files (`.po` → `.mo`) and includes them via `artifacts` configuration ([pyproject.toml:86]()), ensuring translated strings are available in the distributed package. Two command-line entry points are defined: `libretranslate` and `ltmanage` ([pyproject.toml:63-65]()).

Sources: [pyproject.toml:1-3](), [pyproject.toml:63-65](), [pyproject.toml:85-86](), [pyproject.toml:123-125]()

## Next Steps

For detailed instructions on your chosen deployment method:

- **Python installation guide**: [Python Installation](#3.1) - covers pip installation, hatch development environment, and WSGI server configuration
- **Docker deployment guide**: [Docker Deployment](#3.2) - includes Dockerfile analysis, volume management, and multi-architecture builds  
- **Kubernetes deployment guide**: [Kubernetes Deployment](#3.3) - provides manifests, resource allocation, and scaling strategies
- **Configuration reference**: [Configuration Options](#3.4) - complete documentation of all environment variables and CLI arguments

---

# Page: Python Installation

# Python Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARK.md](TRADEMARK.md)
- [VERSION](VERSION)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents how to install and run LibreTranslate as a Python package using pip or from source. This installation method is suitable for direct deployment on servers or local development environments.

For containerized deployment, see [Docker Deployment](#3.2). For configuration options applicable to all installation methods, see [Configuration Options](#3.4). For development workflows and testing, see [Development Setup](#7.1).

---

## System Requirements

LibreTranslate requires Python 3.8 or higher and has specific build dependencies for certain components.

### Python Version Support

| Python Version | Support Status |
|----------------|----------------|
| 3.8            | Supported      |
| 3.9            | Supported      |
| 3.10           | Supported      |
| 3.11           | Supported      |
| 3.12           | Supported      |
| 3.13           | Supported      |

**Sources:** [pyproject.toml:6](), [pyproject.toml:28-34]()

### Build Dependencies

LibreTranslate requires `cmake` to build certain native dependencies, particularly for the Argos Translate engine components.

**Debian/Ubuntu:**
```bash
sudo apt-get install cmake
```

**Fedora/RHEL:**
```bash
sudo dnf install cmake
```

**Sources:** [CONTRIBUTING.md:5-19]()

### Virtual Environment Considerations

On some Linux distributions (e.g., Debian 12+, Ubuntu 23.04+), Python is externally managed by the operating system. In these cases, you must use a virtual environment to install packages. The system will display an error message if you attempt to install packages system-wide.

**Solutions:**
- Use `venv` to create isolated virtual environments
- Use `hatch` (recommended for development)
- Use `pipx` for installing standalone tools

**Sources:** [CONTRIBUTING.md:116-137]()

---

## Installation via pip

The simplest method to install LibreTranslate is using pip from the Python Package Index (PyPI).

### Standard Installation

```bash
pip install libretranslate
```

This command installs:
- The `libretranslate` Python package
- All required dependencies listed in [pyproject.toml:38-61]()
- Two command-line entry points: `libretranslate` and `ltmanage`

### What Gets Installed

#### Core Dependencies

```mermaid
graph TB
    LT["libretranslate package"]
    
    subgraph "Translation Engine"
        ArgosCore["argos-translate-lt<br/>v1.12.1"]
        ArgosFiles["argos-translate-files<br/>v1.4.4"]
    end
    
    subgraph "Web Framework"
        Flask["Flask<br/>v2.2.5"]
        Waitress["waitress<br/>v2.1.2"]
        Werkzeug["Werkzeug<br/>v2.3.8"]
    end
    
    subgraph "API & Documentation"
        FlaskSwagger["flask-swagger<br/>v0.2.14"]
        FlaskSwaggerUI["flask-swagger-ui<br/>v4.11.1"]
    end
    
    subgraph "Rate Limiting & Auth"
        FlaskLimiter["Flask-Limiter<br/>v2.6.3"]
        ItsDangerous["itsdangerous<br/>v2.1.2"]
    end
    
    subgraph "Internationalization"
        FlaskBabel["Flask-Babel<br/>v3.1.0"]
    end
    
    subgraph "Language Detection"
        LangDetect["langdetect<br/>v1.0.9"]
        LexiLang["lexilang<br/>v1.0.7"]
        MiniSBD["minisbd<br/>v0.9.5"]
    end
    
    subgraph "Caching & Storage"
        ExpiringDict["expiringdict<br/>v1.2.2"]
        Redis["redis<br/>v4.4.4"]
    end
    
    subgraph "Background Tasks"
        APScheduler["APScheduler<br/>v3.11.2"]
    end
    
    subgraph "Utilities"
        Requests["requests<br/>v2.31.0"]
        Numpy["numpy"]
        Prometheus["prometheus-client<br/>v0.15.0"]
        Polib["polib<br/>v1.1.1"]
        Packaging["packaging<br/>v23.1"]
    end
    
    LT --> ArgosCore
    LT --> ArgosFiles
    LT --> Flask
    LT --> Waitress
    LT --> Werkzeug
    LT --> FlaskSwagger
    LT --> FlaskSwaggerUI
    LT --> FlaskLimiter
    LT --> ItsDangerous
    LT --> FlaskBabel
    LT --> LangDetect
    LT --> LexiLang
    LT --> MiniSBD
    LT --> ExpiringDict
    LT --> Redis
    LT --> APScheduler
    LT --> Requests
    LT --> Numpy
    LT --> Prometheus
    LT --> Polib
    LT --> Packaging
```

**Sources:** [pyproject.toml:38-61]()

#### Entry Points

The package provides two command-line scripts:

| Command          | Entry Point Module            | Purpose                          |
|------------------|-------------------------------|----------------------------------|
| `libretranslate` | `libretranslate.main:main`    | Main server entry point          |
| `ltmanage`       | `libretranslate.manage:manage`| Administrative management tool   |

**Sources:** [pyproject.toml:63-65]()

---

## Installation from Source

For development or to run the latest code from the repository, install LibreTranslate from source.

### Clone the Repository

```bash
git clone https://github.com/LibreTranslate/LibreTranslate.git
cd LibreTranslate
```

**Sources:** [CONTRIBUTING.md:29-33]()

### Install with pip

```bash
pip install -e ".[test]"
```

The `-e` flag installs in "editable" mode, allowing code changes to take effect without reinstallation. The `[test]` extra installs additional development dependencies:

- `pytest` (≥7.2.0) - Test framework
- `pytest-cov` - Coverage reporting
- `pre-commit` (≥3.0.0) - Git hook framework
- `types-requests` - Type stubs for requests
- `pip-audit` - Security vulnerability scanner

**Sources:** [pyproject.toml:68-75](), [CONTRIBUTING.md:55]()

---

## Running LibreTranslate

### Command-Line Invocation

After installation, LibreTranslate can be started using the `libretranslate` command:

```bash
libretranslate
```

This starts the server on the default port (5000) using the Waitress WSGI server.

#### Command Flow Diagram

```mermaid
graph LR
    CLI["$ libretranslate"]
    ScriptEntry["pyproject.toml<br/>project.scripts"]
    MainFunc["libretranslate.main:main"]
    CreateApp["app.create_app()"]
    WaitressServe["waitress.serve()"]
    
    CLI --> ScriptEntry
    ScriptEntry --> MainFunc
    MainFunc --> CreateApp
    MainFunc --> WaitressServe
    WaitressServe --> CreateApp
```

**Sources:** [pyproject.toml:64](), [main.py:1-4]()

### Passing Arguments

The `libretranslate` command accepts various arguments for configuration. Common examples:

```bash
# Run on a different host and port
libretranslate --host 0.0.0.0 --port 8080

# Enable debug mode
libretranslate --debug

# Specify custom upload directory
libretranslate --upload-dir /var/lib/libretranslate/uploads

# Disable web UI
libretranslate --disable-web-ui
```

For a complete list of arguments, see [Configuration Options](#3.4).

### Alternative: Direct Python Invocation

You can also run the server by executing the `main.py` file directly:

```bash
python main.py [args]
```

This is functionally equivalent to the `libretranslate` command.

**Sources:** [main.py:1-4](), [CONTRIBUTING.md:52]()

---

## Production Deployment

For production environments, LibreTranslate bundles Waitress as its default WSGI server, but alternative servers can be used.

### Using Waitress (Default)

Waitress is included as a dependency and is the default server used by the `libretranslate` command. It is production-ready and requires no additional configuration.

```bash
libretranslate --host 0.0.0.0 --port 5000
```

**Sources:** [pyproject.toml:45]()

### Using Gunicorn

For environments where Gunicorn is preferred:

```bash
# Install Gunicorn
pip install gunicorn

# Run with Gunicorn
gunicorn -b 0.0.0.0:5000 'libretranslate.app:create_app()'
```

Gunicorn configuration can be customized:

```bash
# Multiple workers for better concurrency
gunicorn -w 4 -b 0.0.0.0:5000 'libretranslate.app:create_app()'

# With threading
gunicorn -w 2 --threads 4 -b 0.0.0.0:5000 'libretranslate.app:create_app()'
```

### WSGI Application Object

The WSGI application object can be accessed at `libretranslate.app:create_app()` for integration with any WSGI server.

**Sources:** Architecture diagram showing `wsgi:app` entry point

---

## Development Setup with Hatch

Hatch is the recommended tool for LibreTranslate development. It manages virtual environments, dependencies, and development tasks.

### Installing Hatch

```bash
pipx install hatch
```

Using `pipx` ensures `hatch` is installed in an isolated environment.

**Sources:** [CONTRIBUTING.md:23-26]()

### Development Environment

Hatch automatically manages a virtual environment with all dependencies. After cloning the repository:

```bash
cd LibreTranslate
hatch run dev --debug
```

This command:
1. Creates a virtual environment (if needed)
2. Installs all dependencies including test extras
3. Installs pre-commit hooks
4. Runs the development server

**Sources:** [CONTRIBUTING.md:36-44](), [pyproject.toml:101-102]()

### Hatch Development Scripts

The following scripts are available via `hatch run`:

| Script    | Command                | Purpose                                      |
|-----------|------------------------|----------------------------------------------|
| `dev`     | `python main.py {args}`| Run development server with arguments        |
| `locales` | `python scripts/compile_locales.py` | Compile translation files     |
| `fmt`     | `pre-commit run --all --all-files` | Run code formatters          |
| `test`    | `pytest {args}`        | Run test suite                               |
| `cov`     | `pytest --cov-report html` | Generate coverage report and serve |

**Sources:** [pyproject.toml:101-115]()

### Hatch Shell

To start a shell in the virtual environment:

```bash
hatch shell
libretranslate [args]
# Or
python main.py [args]
```

**Sources:** [CONTRIBUTING.md:46-53]()

### Pre-commit Hooks

Hatch automatically installs pre-commit hooks that run formatting checks before each commit. These hooks enforce code style and quality standards.

To bypass pre-commit checks (not recommended):
```bash
git commit --no-verify -m "Fix"
```

**Sources:** [CONTRIBUTING.md:36](), [pyproject.toml:96-98]()

### Environment Management

Clean the virtual environment:
```bash
hatch env prune
```

Run tests across multiple Python versions:
```bash
hatch run all:test
```

**Sources:** [CONTRIBUTING.md:72-81](), [pyproject.toml:118-119]()

---

## Entry Point Architecture

The following diagram shows how the various entry points connect to the core application:

```mermaid
graph TB
    subgraph "Command Line Interface"
        LibreTranslateCLI["$ libretranslate"]
        LtManageCLI["$ ltmanage"]
        PythonMain["$ python main.py"]
    end
    
    subgraph "Script Entry Points<br/>[pyproject.toml:63-65]"
        LibreTranslateEntry["libretranslate.main:main"]
        LtManageEntry["libretranslate.manage:manage"]
    end
    
    subgraph "Module Files"
        MainPy["main.py:1-4"]
        LibreTranslateMain["libretranslate/main.py<br/>main() function"]
        LibreTranslateManage["libretranslate/manage.py<br/>manage() function"]
    end
    
    subgraph "Application Core"
        CreateAppFunc["libretranslate.app<br/>create_app()"]
        FlaskApp["Flask application<br/>instance"]
    end
    
    subgraph "WSGI Server"
        WaitressServe["waitress.serve()<br/>[pyproject.toml:45]"]
    end
    
    LibreTranslateCLI --> LibreTranslateEntry
    LtManageCLI --> LtManageEntry
    PythonMain --> MainPy
    
    MainPy --> LibreTranslateMain
    LibreTranslateEntry --> LibreTranslateMain
    LtManageEntry --> LibreTranslateManage
    
    LibreTranslateMain --> CreateAppFunc
    LibreTranslateManage --> CreateAppFunc
    
    CreateAppFunc --> FlaskApp
    LibreTranslateMain --> WaitressServe
    WaitressServe --> FlaskApp
```

**Sources:** [pyproject.toml:63-65](), [main.py:1-4]()

---

## Package Metadata and Build Configuration

LibreTranslate uses modern Python packaging standards defined in `pyproject.toml`.

### Build System

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

The package uses Hatchling as its build backend. Build artifacts include compiled `.mo` files from internationalization:

```toml
[tool.hatch.build]
artifacts = ["*.mo"]
```

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:85-86]()

### Version Management

The package version is read from the `VERSION` file:

```toml
[tool.hatch.version]
path = "VERSION"
pattern = "^(?P<version>[0-9]*.[0-9]*.[0-9]*)$"
```

Current version: `1.9.5`

**Sources:** [pyproject.toml:123-125](), [VERSION:1]()

### Project URLs

| Resource       | URL                                              |
|----------------|--------------------------------------------------|
| Homepage       | https://libretranslate.com                       |
| Source         | https://github.com/LibreTranslate/LibreTranslate |
| Documentation  | https://github.com/LibreTranslate/LibreTranslate |
| Issue Tracker  | https://github.com/LibreTranslate/LibreTranslate/issues |
| Release History| https://github.com/LibreTranslate/LibreTranslate/releases |

**Sources:** [pyproject.toml:78-83]()

---

## Testing Configuration

The package includes pytest configuration in `pyproject.toml`:

### Pytest Options

```toml
[tool.pytest.ini_options]
addopts = [
    "-v",
    "--cov=libretranslate",
    "--color=yes",
    "--cov-report=term-missing",
]
```

Run tests:
```bash
pytest
# Or with hatch:
hatch run test
```

Display print statements while debugging:
```bash
hatch run test -s
```

**Sources:** [pyproject.toml:128-143](), [CONTRIBUTING.md:57-75]()

---

## Next Steps

After installing LibreTranslate via Python:

1. **Configure the application** - See [Configuration Options](#3.4) for environment variables and CLI arguments
2. **Download language models** - LibreTranslate will automatically download Argos Translate models on first run, or use `--load-only` flags to pre-download specific languages
3. **Set up API keys** (optional) - Use `ltmanage` to create API keys for authentication. See [API Keys and Rate Limiting](#2.4)
4. **Enable caching** (optional) - Configure Redis for production caching. See [Caching and Performance](#6.4)
5. **Deploy behind a reverse proxy** - Use nginx or similar for HTTPS termination and load balancing

For containerized deployment with easier configuration management, see [Docker Deployment](#3.2).

**Sources:** Overall architecture understanding from diagrams

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker-compose.cuda.yml](docker-compose.cuda.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/arm.Dockerfile](docker/arm.Dockerfile)
- [docker/cuda.Dockerfile](docker/cuda.Dockerfile)
- [docker/root-with-sshd.Dockerfile](docker/root-with-sshd.Dockerfile)
- [docker/user-with-api-key.Dockerfile](docker/user-with-api-key.Dockerfile)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [scripts/healthcheck.py](scripts/healthcheck.py)
- [scripts/print_args_env.py](scripts/print_args_env.py)

</details>



This page explains how to deploy LibreTranslate using Docker containers. Docker provides an easy way to run LibreTranslate in a consistent, isolated environment across different platforms. The documentation covers all available container variants including standard x86, ARM architecture, and CUDA-enabled GPU acceleration.

For Kubernetes-based deployment, see [Kubernetes Deployment](#3.2). For detailed information about configuration parameters, see [Configuration Options](#3.3).

## Overview of Docker Deployment Options

LibreTranslate offers multiple Docker deployment options to accommodate different hardware configurations and performance requirements:

* **Standard Docker** - Default x86 image for most systems
* **ARM Docker** - Optimized for ARM-based systems (e.g., Raspberry Pi)
* **CUDA Docker** - GPU-accelerated version for systems with NVIDIA GPUs

### Docker Variants Architecture

```mermaid
flowchart TD
    subgraph "LibreTranslate Docker Images"
        StandardImage["Standard Image (x86)"]
        ARMImage["ARM Image"]
        CUDAImage["CUDA-enabled Image"]
    end
    
    StandardImage -->|"Uses"| PythonBase["python:3.11-slim-bullseye"]
    ARMImage -->|"Uses"| ARMBase["arm64v8/python:3.11-slim-bullseye"]
    CUDAImage -->|"Uses"| CUDABase["nvidia/cuda:12.4.1-devel-ubuntu20.04"]
    
    subgraph "Docker Deployment Methods"
        DockerRun["docker run"]
        DockerCompose["docker-compose.yml"]
        DockerComposeCuda["docker-compose.cuda.yml"]
    end
    
    DockerRun -->|"Can use any"| StandardImage
    DockerRun -->|"Can use any"| ARMImage
    DockerRun -->|"Can use any"| CUDAImage
    DockerCompose -->|"Default uses"| StandardImage
    DockerComposeCuda -->|"Used with"| CUDAImage
    
    subgraph "Volume Management"
        ApiKeysVolume["API Keys Volume"]
        ModelsVolume["Models Volume"]
    end
    
    DockerCompose -.->|"Optional mounts"| ApiKeysVolume
    DockerCompose -.->|"Optional mounts"| ModelsVolume
    DockerComposeCuda -.->|"Can mount"| ApiKeysVolume
    DockerComposeCuda -.->|"Can mount"| ModelsVolume
```

Sources: [docker/Dockerfile](), [docker/arm.Dockerfile](), [docker/cuda.Dockerfile](), [docker-compose.yml](), [docker-compose.cuda.yml]()

## Standard Docker Deployment

### Quick Start

The simplest way to deploy LibreTranslate with Docker is using the provided `run.sh` script:

```bash
# Linux/macOS
./run.sh [args]

# Windows
run.bat [args]
```

Alternatively, you can use the Docker image directly:

```bash
docker run -it -p 5000:5000 libretranslate/libretranslate
```

After starting the container, LibreTranslate will be available at http://localhost:5000.

Sources: [README.md:155-169]()

### Docker Compose Deployment

For a more configurable setup, you can use Docker Compose:

1. Create or modify the provided `docker-compose.yml` file
2. Run the container with:

```bash
docker compose up -d
```

The default `docker-compose.yml` configuration looks like this:

```yaml
services:
  libretranslate:
    container_name: libretranslate
    build:
      context: .
      dockerfile: ./docker/Dockerfile
    restart: unless-stopped
    ports:
      - "5000:5000"
    healthcheck:
      test: ['CMD-SHELL', './venv/bin/python scripts/healthcheck.py']
```

Sources: [docker-compose.yml:1-14](), [scripts/healthcheck.py:1-14]()

## Container Architecture

The standard Docker container uses a multi-stage build process to minimize image size:

```mermaid
flowchart TD
    subgraph "Multi-stage Docker Build"
        Builder["Builder Stage"]
        Final["Final Stage"]
    end
    
    Builder -->|"Copies from"| Final
    
    subgraph "Builder Stage Components"
        BuilderBase["python:3.11-slim-bullseye"]
        PackageDeps["Build Dependencies"]
        CompiledCode["Compiled Code & Extensions"]
    end
    
    Builder -->|"Based on"| BuilderBase
    BuilderBase -->|"Installs"| PackageDeps
    PackageDeps -->|"Compiles"| CompiledCode
    
    subgraph "Final Stage Components"
        FinalBase["python:3.11-slim-bullseye"]
        LibreUser["libretranslate User (1032:1032)"]
        VenvLibretranslate["./venv/bin/libretranslate"]
    end
    
    Final -->|"Based on"| FinalBase
    FinalBase -->|"Creates"| LibreUser
    Final -->|"Entrypoint"| VenvLibretranslate
    
    subgraph "Runtime Options"
        WithModels["with_models=true/false"]
        ModelsArg["models=comma,separated,list"]
    end
    
    WithModels -->|"Controls"| ModelInstall["Install Models During Build"]
    ModelsArg -->|"Specifies"| ModelSelection["Which Models to Install"]
    
    ModelInstall -.->|"When enabled"| Final
    ModelSelection -.->|"When specified"| ModelInstall
```

Sources: [docker/Dockerfile:1-47]()

## Specialized Docker Deployments

### ARM Docker Deployment

For ARM-based systems like Raspberry Pi, use the ARM-specific Dockerfile:

```bash
docker build -f docker/arm.Dockerfile -t libretranslate-arm .
docker run -it -p 5000:5000 libretranslate-arm
```

The ARM container uses `arm64v8/python:3.11-slim-bullseye` as its base image but otherwise functions similarly to the standard container.

Sources: [docker/arm.Dockerfile:1-45]()

### CUDA-enabled Docker Deployment

For systems with NVIDIA GPUs, you can use the CUDA-enabled container for better translation performance:

1. Ensure you have [nvidia-docker](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html) installed
2. Run the container using the provided docker-compose file:

```bash
docker compose -f docker-compose.cuda.yml up -d --build
```

This will build and start a container with GPU acceleration enabled.

```mermaid
flowchart TD
    Host["Host System"]
    CUDAContainer["LibreTranslate CUDA Container"]
    NvidiaDrivers["NVIDIA Drivers"]
    ArgosTranslate["Argos Translate"]
    NvidiaGPU["NVIDIA GPU"]
    
    Host -->|"Runs"| CUDAContainer
    Host -->|"Has"| NvidiaDrivers
    Host -->|"Contains"| NvidiaGPU
    
    CUDAContainer -->|"Uses"| ArgosTranslate
    ArgosTranslate -->|"Utilizes"| PyTorch["PyTorch with CUDA"]
    PyTorch -->|"Accesses via nvidia-docker"| NvidiaGPU
    NvidiaDrivers -->|"Required by"| PyTorch
    
    subgraph "Docker Compose CUDA Configuration"
        ComposeFile["docker-compose.cuda.yml"]
        NvidiaRuntime["nvidia GPU Runtime"]
        GPUReservation["GPU Resource Reservation"]
    end
    
    ComposeFile -->|"Configures"| NvidiaRuntime
    ComposeFile -->|"Defines"| GPUReservation
    NvidiaRuntime -->|"Enables"| CUDAContainer
    GPUReservation -->|"Allocates"| NvidiaGPU
```

Sources: [docker/cuda.Dockerfile:1-47](), [docker-compose.cuda.yml:1-19](), [README.md:175-183]()

## Configuration Options

### Environment Variables

LibreTranslate Docker containers can be configured using environment variables. These can be set in your docker-compose file or through the `-e` flag with `docker run`.

| Environment Variable | Description | Default Value |
|---------------------|-------------|---------------|
| LT_API_KEYS | Enable API keys database | false |
| LT_API_KEYS_DB_PATH | Path for API keys database | db/api_keys.db |
| LT_UPDATE_MODELS | Update language models at startup | false |
| LT_LOAD_ONLY | Comma-separated list of language codes to load | (all languages) |
| LT_HOST | Host to bind the server to | * (inside container) |
| LT_PORT | Port to bind the server to | 5000 |
| LT_CHAR_LIMIT | Character limit for translation | No limit |
| LT_REQ_LIMIT | Maximum requests per minute per client | No limit |

Example docker-compose.yml with environment variables:

```yaml
services:
  libretranslate:
    image: libretranslate/libretranslate
    environment:
      - LT_API_KEYS=true
      - LT_API_KEYS_DB_PATH=/app/db/api_keys.db
      - LT_UPDATE_MODELS=true
      - LT_LOAD_ONLY=en,fr,es
```

Sources: [docker-compose.yml:16-26](), [README.md:186-231]()

### Volume Management

For persistent data storage, you can mount volumes to preserve API keys and language models between container restarts:

```yaml
services:
  libretranslate:
    image: libretranslate/libretranslate
    volumes:
      - libretranslate_api_keys:/app/db
      - libretranslate_models:/home/libretranslate/.local:rw

volumes:
  libretranslate_api_keys:
  libretranslate_models:
```

The models are stored in `/home/libretranslate/.local/share/argos-translate/packages` inside the container.

Sources: [docker-compose.yml:23-30](), [README.md:522-525]()

### Container Health Checks

The docker-compose configuration includes a health check that verifies the API is functioning correctly:

```yaml
healthcheck:
  test: ['CMD-SHELL', './venv/bin/python scripts/healthcheck.py']
```

This script performs a simple translation request to ensure the service is operational.

Sources: [docker-compose.yml:12-13](), [scripts/healthcheck.py:1-14]()

## Advanced Usage

### Pre-loading Models During Build

You can build a Docker image that comes with language models pre-installed:

```bash
docker build -t libretranslate-with-models \
  --build-arg with_models=true \
  -f docker/Dockerfile .
```

To load only specific language models:

```bash
docker build -t libretranslate-with-models \
  --build-arg with_models=true \
  --build-arg models="en,es,fr" \
  -f docker/Dockerfile .
```

Sources: [docker/Dockerfile:25-43](), [docker/arm.Dockerfile:25-41](), [docker/cuda.Dockerfile:24-33]()

### Managing API Keys with Docker

When running with API keys enabled, you can use the `ltmanage` tool inside the container:

```bash
# Create a new API key with a limit of 100 requests per minute
docker exec -it libretranslate ltmanage keys add 100

# List all API keys
docker exec -it libretranslate ltmanage keys

# Remove an API key
docker exec -it libretranslate ltmanage keys remove <api-key>
```

Make sure to mount a volume for `/app/db` to persist API keys between container restarts.

Sources: [README.md:292-328](), [docker/Dockerfile:34]()

### Security Considerations

The Docker containers run as a non-root user `libretranslate` (UID 1032) to enhance security. This is automatically configured in the Dockerfile.

```
RUN addgroup --system --gid 1032 libretranslate && adduser --system --uid 1032 libretranslate && mkdir -p /home/libretranslate/.local && chown -R libretranslate:libretranslate /home/libretranslate/.local
USER libretranslate
```

Sources: [docker/Dockerfile:28-29](), [docker/arm.Dockerfile:28-29]()

## Troubleshooting Docker Deployments

### Common Issues and Solutions

1. **Container fails to start**
   - Check if you're using the correct Docker image for your architecture
   - Ensure ports are not already in use
   - View logs with `docker logs libretranslate`

2. **Translation not working**
   - Verify that language models are installed
   - Check container logs for errors
   - Try running the health check script manually

3. **CUDA container not using GPU**
   - Ensure nvidia-docker is properly installed
   - Verify GPU drivers are compatible
   - Check that your GPU is supported

4. **Performance issues**
   - For better performance, consider mounting a volume for models
   - Use the `--load-only` argument to load only needed language models
   - For high-traffic deployments, consider the CUDA version on supported hardware

Sources: [README.md:175-183](), [docker-compose.cuda.yml:12-18]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [docker-compose.cuda.yml](docker-compose.cuda.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/arm.Dockerfile](docker/arm.Dockerfile)
- [docker/cuda.Dockerfile](docker/cuda.Dockerfile)
- [docker/root-with-sshd.Dockerfile](docker/root-with-sshd.Dockerfile)
- [docker/user-with-api-key.Dockerfile](docker/user-with-api-key.Dockerfile)

</details>



This page provides guidance for deploying LibreTranslate on Kubernetes clusters. It covers the creation of Kubernetes manifests (Deployments, Services, ConfigMaps, PersistentVolumeClaims), resource allocation, volume management for language models and API keys, scaling strategies, and GPU support for the CUDA variant.

For Docker-based deployments without orchestration, see [Docker Deployment](#3.2). For configuration options applicable to both Docker and Kubernetes deployments, see [Configuration Options](#3.4).

## Overview

LibreTranslate can be deployed on Kubernetes using the pre-built container images published to Docker Hub. The deployment requires careful consideration of persistent storage for language models and API keys databases, resource allocation for translation workloads, and optional GPU support for accelerated inference.

The system uses the same Docker images in Kubernetes that are used for standalone Docker deployments, with three primary variants available:
- **Standard**: `libretranslate/libretranslate:latest` for x86_64 architectures
- **CUDA**: `libretranslate/libretranslate:latest-cuda` for GPU-accelerated translation
- **ARM**: `libretranslate/libretranslate:latest-arm` for ARM64 architectures

Sources: [docker/Dockerfile:1-48](), [docker/cuda.Dockerfile:1-60](), [docker/arm.Dockerfile:1-46]()

## Kubernetes Resource Architecture

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "Ingress Layer"
            Ingress["Ingress<br/>TLS termination<br/>Path routing"]
        end
        
        subgraph "Service Layer"
            Service["Service<br/>libretranslate-svc<br/>Port 5000"]
        end
        
        subgraph "Workload Layer"
            Deployment["Deployment<br/>libretranslate"]
            Pod1["Pod 1<br/>Container: libretranslate<br/>Port 5000"]
            Pod2["Pod 2<br/>Container: libretranslate<br/>Port 5000"]
            PodN["Pod N<br/>Container: libretranslate<br/>Port 5000"]
        end
        
        subgraph "Configuration"
            ConfigMap["ConfigMap<br/>libretranslate-config<br/>LT_* environment variables"]
            Secret["Secret<br/>libretranslate-secret<br/>LT_API_KEYS_REMOTE"]
        end
        
        subgraph "Storage Layer"
            PVC_Models["PersistentVolumeClaim<br/>libretranslate-models<br/>/home/libretranslate/.local"]
            PVC_DB["PersistentVolumeClaim<br/>libretranslate-db<br/>/app/db"]
            PV_Models["PersistentVolume<br/>Language models storage"]
            PV_DB["PersistentVolume<br/>API keys database"]
        end
    end
    
    Ingress --> Service
    Service --> Pod1
    Service --> Pod2
    Service --> PodN
    
    Deployment --> Pod1
    Deployment --> Pod2
    Deployment --> PodN
    
    ConfigMap -.environment.-> Pod1
    ConfigMap -.environment.-> Pod2
    ConfigMap -.environment.-> PodN
    
    Secret -.environment.-> Pod1
    Secret -.environment.-> Pod2
    Secret -.environment.-> PodN
    
    PVC_Models --> PV_Models
    PVC_DB --> PV_DB
    
    PV_Models -.mounted at.-> Pod1
    PV_Models -.mounted at.-> Pod2
    PV_Models -.mounted at.-> PodN
    
    PV_DB -.mounted at.-> Pod1
    PV_DB -.mounted at.-> Pod2
    PV_DB -.mounted at.-> PodN
```

This diagram shows the complete Kubernetes resource topology for a LibreTranslate deployment. The Deployment manages multiple Pod replicas, each running the `libretranslate` container. Configuration is injected via ConfigMap (for non-sensitive settings) and Secret (for credentials). Persistent storage is provided through PersistentVolumeClaims for both language models and the API keys database. An Ingress provides external access with TLS termination.

Sources: [docker/Dockerfile:46-47](), [docker-compose.yml:5-6](), [docker-compose.yml:26-29]()

## Container Image Selection

The container images are published to Docker Hub under `libretranslate/libretranslate` with different tags for architecture and feature variants:

| Image Tag | Base Image | Architecture | GPU Support | Use Case |
|-----------|------------|--------------|-------------|----------|
| `latest` | python:3.11.14-slim-bookworm | x86_64 | No | Standard CPU-based deployments |
| `latest-cuda` | nvidia/cuda:12.4.1-runtime-ubuntu22.04 | x86_64 | Yes (CUDA 12.4) | GPU-accelerated translation |
| `latest-arm` | arm64v8/python:3.11.14-slim-bookworm | ARM64 | No | ARM-based clusters (Raspberry Pi, AWS Graviton) |

All images expose port 5000 for HTTP traffic and run as non-root user `libretranslate` (UID 1032, GID 1032), except the CUDA variant which uses the default container user.

Sources: [docker/Dockerfile:1](), [docker/Dockerfile:23](), [docker/Dockerfile:29](), [docker/Dockerfile:46](), [docker/cuda.Dockerfile:1](), [docker/cuda.Dockerfile:23](), [docker/cuda.Dockerfile:58](), [docker/arm.Dockerfile:1](), [docker/arm.Dockerfile:23]()

## Basic Deployment Manifest

A minimal Kubernetes Deployment for LibreTranslate requires specifying the container image, port exposure, and volume mounts for persistent data:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: libretranslate
  labels:
    app: libretranslate
spec:
  replicas: 2
  selector:
    matchLabels:
      app: libretranslate
  template:
    metadata:
      labels:
        app: libretranslate
    spec:
      securityContext:
        runAsUser: 1032
        runAsGroup: 1032
        fsGroup: 1032
      containers:
      - name: libretranslate
        image: libretranslate/libretranslate:latest
        ports:
        - containerPort: 5000
          name: http
        envFrom:
        - configMapRef:
            name: libretranslate-config
        - secretRef:
            name: libretranslate-secret
            optional: true
        volumeMounts:
        - name: models
          mountPath: /home/libretranslate/.local
        - name: db
          mountPath: /app/db
        livenessProbe:
          exec:
            command:
            - /app/venv/bin/python
            - scripts/healthcheck.py
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 4
          failureThreshold: 4
        readinessProbe:
          exec:
            command:
            - /app/venv/bin/python
            - scripts/healthcheck.py
          initialDelaySeconds: 5
          periodSeconds: 10
          timeoutSeconds: 4
          failureThreshold: 4
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
      volumes:
      - name: models
        persistentVolumeClaim:
          claimName: libretranslate-models
      - name: db
        persistentVolumeClaim:
          claimName: libretranslate-db
```

Key configuration details:
- **Security Context**: Matches the non-root user created in the Dockerfile (UID/GID 1032)
- **Volume Mounts**: `/home/libretranslate/.local` for language models, `/app/db` for API keys database
- **Health Checks**: Use `scripts/healthcheck.py` for both liveness and readiness probes
- **Resource Requests**: Baseline 512Mi memory and 500m CPU for translation workloads

Sources: [docker/Dockerfile:29-30](), [docker-compose.yml:8-13](), [docker-compose.yml:26-29]()

## Volume Management

```mermaid
graph TB
    subgraph "Container Filesystem"
        App["/app<br/>Application code"]
        Venv["/app/venv<br/>Python virtual environment"]
        Scripts["/app/scripts<br/>healthcheck.py<br/>install_models.py"]
        DB_Mount["/app/db<br/>Volume mount<br/>api_keys.db"]
        Models_Mount["/home/libretranslate/.local<br/>Volume mount<br/>Language model packages"]
    end
    
    subgraph "Persistent Storage"
        PVC_DB["PersistentVolumeClaim<br/>libretranslate-db<br/>AccessMode: ReadWriteMany<br/>Size: 1Gi"]
        PVC_Models["PersistentVolumeClaim<br/>libretranslate-models<br/>AccessMode: ReadWriteMany<br/>Size: 10Gi"]
    end
    
    subgraph "Storage Backend"
        PV_DB["PersistentVolume<br/>NFS / Cloud storage<br/>Contains: api_keys.db"]
        PV_Models["PersistentVolume<br/>NFS / Cloud storage<br/>Contains: .argosmodel files"]
    end
    
    DB_Mount -.mounted from.-> PVC_DB
    Models_Mount -.mounted from.-> PVC_Models
    
    PVC_DB --> PV_DB
    PVC_Models --> PV_Models
```

This diagram illustrates the volume mount structure for LibreTranslate pods. Two persistent volumes are required: one for the API keys database at `/app/db` and one for language models at `/home/libretranslate/.local`. Both should use `ReadWriteMany` access mode to support multiple pod replicas accessing the same data.

### PersistentVolumeClaim for Language Models

Language models are stored in `/home/libretranslate/.local` and can occupy 2-10GB depending on the number of language pairs loaded. This volume must be `ReadWriteMany` to allow multiple pods to share the same models:

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: libretranslate-models
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 10Gi
  storageClassName: nfs-storage  # Use appropriate storage class
```

The models can be pre-populated during image build using the `with_models` and `models` build arguments, or downloaded at runtime using the `LT_UPDATE_MODELS` and `LT_LOAD_ONLY` environment variables.

Sources: [docker/Dockerfile:25-26](), [docker/Dockerfile:37-44](), [docker-compose.yml:23-25](), [docker-compose.yml:29]()

### PersistentVolumeClaim for API Keys Database

The API keys database (`api_keys.db`) is an SQLite database stored in `/app/db`. This volume requires `ReadWriteMany` access if using multiple replicas with local database mode:

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: libretranslate-db
spec:
  accessModes:
  - ReadWriteMany
  resources:
    requests:
      storage: 1Gi
  storageClassName: nfs-storage  # Use appropriate storage class
```

For production deployments with multiple replicas, consider using `LT_API_KEYS_REMOTE` to point all pods to a centralized database instead of sharing an SQLite file.

Sources: [docker-compose.yml:20-22](), [docker-compose.yml:26-27]()

## Configuration Management

Configuration is applied through environment variables with the `LT_` prefix. Use ConfigMaps for non-sensitive configuration and Secrets for credentials:

### ConfigMap for Environment Variables

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: libretranslate-config
data:
  LT_API_KEYS: "true"
  LT_API_KEYS_DB_PATH: "/app/db/api_keys.db"
  LT_UPDATE_MODELS: "true"
  LT_LOAD_ONLY: "en,fr,de,es"
  LT_REQ_LIMIT: "100"
  LT_CHAR_LIMIT: "5000"
  LT_FRONTEND_TIMEOUT: "7200"
```

### Secret for Sensitive Configuration

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: libretranslate-secret
type: Opaque
stringData:
  LT_API_KEYS_REMOTE: "mysql://user:password@mysql-host:3306/libretranslate"
  LT_SECRET: "your-secret-key-for-session-encryption"
```

The complete list of configuration options is documented in [Configuration Options](#3.4).

Sources: [docker-compose.yml:20-25](), [docker-compose.cuda.yml:9-15]()

## Service and Ingress

A Service exposes the LibreTranslate pods within the cluster, while an Ingress provides external access with TLS termination:

### Service Manifest

```yaml
apiVersion: v1
kind: Service
metadata:
  name: libretranslate-svc
  labels:
    app: libretranslate
spec:
  type: ClusterIP
  ports:
  - port: 5000
    targetPort: 5000
    protocol: TCP
    name: http
  selector:
    app: libretranslate
```

### Ingress Manifest

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: libretranslate-ingress
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/proxy-body-size: "50m"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - translate.example.com
    secretName: libretranslate-tls
  rules:
  - host: translate.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: libretranslate-svc
            port:
              number: 5000
```

The `nginx.ingress.kubernetes.io/proxy-body-size` annotation is important for file translation endpoints to accept large file uploads.

Sources: [docker/Dockerfile:46](), [docker-compose.yml:5-6]()

## GPU Support for CUDA Variant

The CUDA variant enables GPU-accelerated translation using NVIDIA GPUs. This requires a Kubernetes cluster with the NVIDIA device plugin installed.

```mermaid
graph TB
    subgraph "CUDA Pod Configuration"
        Pod["Pod<br/>libretranslate-cuda"]
        Container["Container<br/>Image: libretranslate:latest-cuda<br/>ARGOS_DEVICE_TYPE=auto"]
        
        subgraph "Resource Limits"
            GPU["nvidia.com/gpu: 1<br/>GPU allocation"]
            Memory["memory: 4Gi<br/>Increased for GPU workloads"]
            CPU["cpu: 2000m"]
        end
        
        subgraph "Volume Mounts"
            Models["/home/libretranslate/.local<br/>Not /root/.local"]
            DB["/app/db"]
        end
    end
    
    subgraph "Node Requirements"
        GPUNode["Node with GPU<br/>nvidia.com/gpu label<br/>NVIDIA device plugin"]
    end
    
    Pod --> Container
    Container --> GPU
    Container --> Memory
    Container --> CPU
    Container --> Models
    Container --> DB
    Pod -.scheduled on.-> GPUNode
```

This diagram shows the specific configuration required for GPU-accelerated pods. Note the CUDA variant uses `nvidia.com/gpu` resource limits and the `ARGOS_DEVICE_TYPE` environment variable to enable GPU inference.

### CUDA Deployment Configuration

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: libretranslate-cuda
spec:
  replicas: 1  # Typically 1 per GPU
  selector:
    matchLabels:
      app: libretranslate-cuda
  template:
    metadata:
      labels:
        app: libretranslate-cuda
    spec:
      containers:
      - name: libretranslate
        image: libretranslate/libretranslate:latest-cuda
        env:
        - name: ARGOS_DEVICE_TYPE
          value: "auto"
        ports:
        - containerPort: 5000
        volumeMounts:
        - name: models
          mountPath: /root/.local  # Note: CUDA variant uses /root
        - name: db
          mountPath: /app/db
        resources:
          limits:
            nvidia.com/gpu: 1
            memory: "4Gi"
            cpu: "2000m"
          requests:
            nvidia.com/gpu: 1
            memory: "2Gi"
            cpu: "1000m"
      volumes:
      - name: models
        persistentVolumeClaim:
          claimName: libretranslate-models
      - name: db
        persistentVolumeClaim:
          claimName: libretranslate-db
```

Key differences from standard deployment:
- **Image**: Uses `libretranslate:latest-cuda` built on NVIDIA CUDA base
- **GPU Resources**: Requires `nvidia.com/gpu: 1` in both limits and requests
- **Memory**: Increased to 4Gi to accommodate GPU memory overhead
- **ARGOS_DEVICE_TYPE**: Set to `auto` to enable GPU detection
- **Volume Mount**: The CUDA variant uses `/root/.local` instead of `/home/libretranslate/.local`

The CUDA image runs as root and does not use the non-root `libretranslate` user.

Sources: [docker/cuda.Dockerfile:1](), [docker/cuda.Dockerfile:23](), [docker/cuda.Dockerfile:25](), [docker-compose.cuda.yml:4](), [docker-compose.cuda.yml:19-25](), [docker-compose.cuda.yml:10](), [docker-compose.cuda.yml:15]()

## Resource Allocation Guidelines

Resource requirements vary significantly based on workload characteristics, number of language pairs loaded, and whether GPU acceleration is used:

| Deployment Type | CPU Request | CPU Limit | Memory Request | Memory Limit | Notes |
|----------------|-------------|-----------|----------------|--------------|-------|
| Minimal (2-3 languages) | 250m | 1000m | 256Mi | 1Gi | Development/testing |
| Standard (10-15 languages) | 500m | 2000m | 512Mi | 2Gi | Typical production |
| Large (30+ languages) | 1000m | 4000m | 1Gi | 4Gi | All language pairs |
| CUDA-enabled | 1000m | 2000m | 2Gi | 4Gi | Plus 1 GPU required |

### Resource Request Flow

```mermaid
flowchart TB
    Request["Translation Request"]
    
    LoadModel["Load Language Model<br/>First request for language pair<br/>~100-200MB memory"]
    Translate["Translation Processing<br/>CPU-bound or GPU-bound<br/>~50-500ms per request"]
    Cache["Cache Result<br/>expiringdict or redis<br/>Reduces future load"]
    
    Request --> LoadModel
    LoadModel --> Translate
    Translate --> Cache
    
    subgraph "Resource Consumption"
        CPU_Load["CPU Spike<br/>Model loading<br/>I/O operations"]
        Memory_Load["Memory Increase<br/>Model in memory<br/>~200MB per pair"]
        GPU_Load["GPU Utilization<br/>ONNX inference<br/>If CUDA enabled"]
    end
    
    LoadModel --> CPU_Load
    LoadModel --> Memory_Load
    Translate --> GPU_Load
```

This diagram illustrates the resource consumption pattern for translation requests. The first request for a language pair triggers model loading (memory intensive), followed by translation processing (CPU or GPU intensive). Subsequent requests for the same language pair benefit from cached models and potentially cached translations.

Sources: [docker/Dockerfile:37-44](), [docker-compose.yml:23-25]()

## Scaling Strategies

LibreTranslate supports horizontal scaling with multiple pod replicas, but requires careful consideration of shared state:

### Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: libretranslate-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: libretranslate
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
      - type: Percent
        value: 50
        periodSeconds: 60
```

### Scaling Considerations

| Aspect | Recommendation | Reason |
|--------|---------------|---------|
| **Models Storage** | Use `ReadWriteMany` PVC | All pods must access same language models |
| **API Keys DB** | Use remote database (`LT_API_KEYS_REMOTE`) | SQLite on shared volume has locking issues |
| **Translation Cache** | Use Redis (`LT_REDIS_URL`) | Shared cache across all pod replicas |
| **Session State** | Use `LT_SECRET` environment variable | Consistent session encryption across pods |
| **File Uploads** | Use shared storage or S3 | Temporary files must be accessible to all pods |

### Multi-Pod Architecture

```mermaid
graph TB
    subgraph "Load Balancer"
        Service["Service<br/>libretranslate-svc<br/>Load balances across pods"]
    end
    
    subgraph "Pod Replicas"
        Pod1["Pod 1<br/>Replica 1"]
        Pod2["Pod 2<br/>Replica 2"]
        Pod3["Pod 3<br/>Replica 3"]
    end
    
    subgraph "Shared State"
        Redis["Redis<br/>LT_REDIS_URL<br/>Translation cache"]
        RemoteDB["Remote Database<br/>LT_API_KEYS_REMOTE<br/>API key storage"]
        SharedModels["ReadWriteMany PVC<br/>/home/libretranslate/.local<br/>Language models"]
    end
    
    Service --> Pod1
    Service --> Pod2
    Service --> Pod3
    
    Pod1 --> Redis
    Pod2 --> Redis
    Pod3 --> Redis
    
    Pod1 --> RemoteDB
    Pod2 --> RemoteDB
    Pod3 --> RemoteDB
    
    Pod1 -.reads models.-> SharedModels
    Pod2 -.reads models.-> SharedModels
    Pod3 -.reads models.-> SharedModels
```

This diagram shows the recommended architecture for multi-pod deployments. All pods share read-only access to language models via a ReadWriteMany volume, while API keys and translation cache are managed by external services (remote database and Redis) to avoid contention.

Sources: [docker-compose.yml:26-29]()

## Health Checks and Monitoring

The container includes a health check script at `scripts/healthcheck.py` that verifies the Flask application is responding correctly:

### Liveness and Readiness Probes

```yaml
livenessProbe:
  exec:
    command:
    - /app/venv/bin/python
    - scripts/healthcheck.py
  initialDelaySeconds: 30
  periodSeconds: 10
  timeoutSeconds: 4
  failureThreshold: 4
  
readinessProbe:
  exec:
    command:
    - /app/venv/bin/python
    - scripts/healthcheck.py
  initialDelaySeconds: 5
  periodSeconds: 10
  timeoutSeconds: 4
  failureThreshold: 4
```

The health check script performs an internal HTTP request to verify the application is accepting requests. The timing parameters match the Docker Compose health check configuration.

### Prometheus Metrics

LibreTranslate exposes Prometheus metrics for monitoring translation workload:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: libretranslate-metrics
  labels:
    app: libretranslate
spec:
  type: ClusterIP
  ports:
  - port: 5000
    targetPort: 5000
    protocol: TCP
    name: metrics
  selector:
    app: libretranslate
---
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: libretranslate
spec:
  selector:
    matchLabels:
      app: libretranslate
  endpoints:
  - port: metrics
    path: /metrics
    interval: 30s
```

The `/metrics` endpoint exposes request counts, latencies, and other operational metrics compatible with Prometheus scraping.

Sources: [docker-compose.yml:8-13]()

## Advanced Configurations

### Init Container for Model Pre-loading

To avoid model download delays during pod startup, use an init container to pre-populate the models PVC:

```yaml
initContainers:
- name: download-models
  image: libretranslate/libretranslate:latest
  command:
  - /app/venv/bin/python
  - scripts/install_models.py
  - --load_only_lang_codes
  - "en,fr,de,es,it"
  volumeMounts:
  - name: models
    mountPath: /home/libretranslate/.local
```

This init container runs `scripts/install_models.py` before the main container starts, ensuring models are available immediately.

### StatefulSet for CUDA Pods

For GPU-accelerated deployments where each pod should have affinity to a specific GPU, use a StatefulSet instead of Deployment:

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: libretranslate-cuda
spec:
  serviceName: libretranslate-cuda
  replicas: 2  # One per GPU
  selector:
    matchLabels:
      app: libretranslate-cuda
  template:
    metadata:
      labels:
        app: libretranslate-cuda
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - libretranslate-cuda
            topologyKey: kubernetes.io/hostname
      containers:
      - name: libretranslate
        image: libretranslate/libretranslate:latest-cuda
        resources:
          limits:
            nvidia.com/gpu: 1
```

The `podAntiAffinity` ensures each pod is scheduled on a different node, distributing GPU resources.

### ConfigMap for Arguments

Instead of environment variables, command-line arguments can be passed via ConfigMap:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: libretranslate-args
data:
  args.conf: |
    --host
    *
    --req-limit
    100
    --char-limit
    5000
    --frontend-timeout
    7200
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: libretranslate
spec:
  template:
    spec:
      containers:
      - name: libretranslate
        image: libretranslate/libretranslate:latest
        command:
        - /bin/sh
        - -c
        - |
          exec /app/venv/bin/libretranslate $(cat /config/args.conf)
        volumeMounts:
        - name: args
          mountPath: /config
      volumes:
      - name: args
        configMap:
          name: libretranslate-args
```

This approach allows managing arguments separately from environment variables, useful when arguments need complex quoting or special characters.

Sources: [docker/Dockerfile:47](), [docker-compose.yml:16-18](), [docker/cuda.Dockerfile:59]()

## Summary

Deploying LibreTranslate on Kubernetes requires:
1. Selecting appropriate container image (standard, CUDA, or ARM)
2. Configuring persistent volumes for language models and API keys database
3. Using `ReadWriteMany` access mode for shared volumes in multi-pod deployments
4. Setting resource limits based on workload (CPU/memory/GPU)
5. Implementing health checks using `scripts/healthcheck.py`
6. For production scaling: external Redis cache and remote database
7. For GPU acceleration: CUDA image with `nvidia.com/gpu` resource limits

The configuration parameters documented in [Configuration Options](#3.4) apply to Kubernetes deployments via environment variables in ConfigMaps and Secrets.

Sources: [docker/Dockerfile:1-48](), [docker/cuda.Dockerfile:1-60](), [docker-compose.yml:1-34](), [docker-compose.cuda.yml:1-35]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)
- [pyproject.toml](pyproject.toml)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [scripts/healthcheck.py](scripts/healthcheck.py)
- [scripts/print_args_env.py](scripts/print_args_env.py)

</details>



This page documents all the configuration options available in LibreTranslate, including command-line arguments, environment variables, and their default values. These options allow you to customize the behavior of the server, set limits, enable features, and configure deployment specifics.

For information about how to deploy LibreTranslate in Docker containers, see [Docker Deployment](#3.1). For Kubernetes deployment options, see [Kubernetes Deployment](#3.2).

## Configuration System Overview

LibreTranslate's configuration system has three layers of precedence:

1. **Default Values** - Hardcoded defaults for all options
2. **Environment Variables** - Override defaults with `LT_` prefixed variables  
3. **Command-line Arguments** - Override both defaults and environment variables

### Configuration Hierarchy Diagram

```mermaid
flowchart TD
    A["Command-line Arguments"] -->|"Highest Priority"| D[Final Configuration]
    B["Environment Variables\n(LT_* prefix)"] -->|"Medium Priority"| D
    C["Default Values\n(default_values.py)"] -->|"Lowest Priority"| D
    D -->|"Used by"| E["LibreTranslate Application"]
```

Sources: [libretranslate/default_values.py:1-222](), [libretranslate/main.py:1-253]()

## Configuration Categories

LibreTranslate's configuration options are divided into two main categories:

1. **Settings/Flags** - Toggle options that enable or disable features
2. **Configuration Parameters** - Options that require specific values

### Configuration Categories Diagram

```mermaid
flowchart LR
    A["LibreTranslate Configuration"] --> B["Settings/Flags"]
    A --> C["Configuration Parameters"]
    
    B --> B1["Debug & Metrics"]
    B --> B2["Security Features"]
    B --> B3["API Functionality"]
    B --> B4["UI Features"]
    
    C --> C1["Network Settings"]
    C --> C2["Limits & Quotas"]
    C --> C3["Storage Paths"]
    C --> C4["Language Options"]
```

Sources: [README.md:184-232]()

## Settings and Flags

These options act as toggles when added or removed, enabling or disabling specific functionality.

| Argument | Description | Default | Environment Variable |
|----------|-------------|---------|---------------------|
| `--debug` | Enable debug environment | `False` | `LT_DEBUG` |
| `--ssl` | Enable SSL for the server | `False` | `LT_SSL` |
| `--api-keys` | Enable API keys database for per-client rate limits | `False` | `LT_API_KEYS` |
| `--require-api-key-secret` | Require API key for programmatic access unless client sends a secret match | `False` | `LT_REQUIRE_API_KEY_SECRET` |
| `--suggestions` | Allow user suggestions | `False` | `LT_SUGGESTIONS` |
| `--disable-files-translation` | Disable file translation functionality | `False` | `LT_DISABLE_FILES_TRANSLATION` |
| `--disable-web-ui` | Disable the web user interface | `False` | `LT_DISABLE_WEB_UI` |
| `--update-models` | Update language models at startup | `False` | `LT_UPDATE_MODELS` |
| `--force-update-models` | Install/Reinstall language models at startup | `False` | `LT_FORCE_UPDATE_MODELS` |
| `--metrics` | Enable the `/metrics` endpoint for Prometheus usage metrics | `False` | `LT_METRICS` |
| `--secondary` | Mark instance as secondary (for multi-node setups) | `False` | `LT_SECONDARY` |

Sources: [README.md:195-206](), [libretranslate/default_values.py:100-218]()

## Configuration Parameters

These options require specific values to configure various aspects of LibreTranslate.

### Network and Server Settings

| Argument | Description | Default | Environment Variable |
|----------|-------------|---------|---------------------|
| `--host` | Hostname to bind the server to | `127.0.0.1` | `LT_HOST` |
| `--port` | Port to bind the server to | `5000` | `LT_PORT` |
| `--url-prefix` | Add prefix to URL (e.g., example.com:5000/prefix/) | Empty | `LT_URL_PREFIX` |
| `--threads` | Number of server threads | `4` | `LT_THREADS` |

Sources: [libretranslate/default_values.py:39-48](), [libretranslate/default_values.py:175-217]()

### Limits and Quotas

| Argument | Description | Default | Environment Variable |
|----------|-------------|---------|---------------------|
| `--char-limit` | Character limit per translation request | `-1` (no limit) | `LT_CHAR_LIMIT` |
| `--req-limit` | Maximum requests per minute per client | `-1` (no limit) | `LT_REQ_LIMIT` |
| `--hourly-req-limit` | Maximum requests per hour per client | `-1` (no limit) | `LT_HOURLY_REQ_LIMIT` |
| `--daily-req-limit` | Maximum requests per day per client | `-1` (no limit) | `LT_DAILY_REQ_LIMIT` |
| `--req-flood-threshold` | Maximum request limit offenses before ban | `-1` (no limit) | `LT_REQ_FLOOD_THRESHOLD` |
| `--req-time-cost` | Time cost (in seconds) for request limiting | `-1` (no time cost) | `LT_REQ_TIME_COST` |
| `--batch-limit` | Maximum number of texts in a batch request | `-1` (no limit) | `LT_BATCH_LIMIT` |
| `--alternatives-limit` | Maximum alternative translations | `-1` (no limit) | `LT_ALTERNATIVES_LIMIT` |

Sources: [libretranslate/default_values.py:50-92](), [README.md:210-229]()

### Storage and API Keys

| Argument | Description | Default | Environment Variable |
|----------|-------------|---------|---------------------|
| `--req-limit-storage` | Storage URI for request limit data | `memory://` | `LT_REQ_LIMIT_STORAGE` |
| `--shared-storage` | Shared storage URI for multi-process data sharing | `memory://` | `LT_SHARED_STORAGE` |
| `--api-keys-db-path` | Path for the API keys database | `db/api_keys.db` | `LT_API_KEYS_DB_PATH` |
| `--api-keys-remote` | Remote endpoint for API key validation | Empty | `LT_API_KEYS_REMOTE` |
| `--metrics-auth-token` | Authorization token for the `/metrics` endpoint | Empty | `LT_METRICS_AUTH_TOKEN` |

Sources: [libretranslate/default_values.py:60-138](), [README.md:216-230]()

### Frontend and UI Settings

| Argument | Description | Default | Environment Variable |
|----------|-------------|---------|---------------------|
| `--frontend-language-source` | Default source language for frontend | `auto` | `LT_FRONTEND_LANGUAGE_SOURCE` |
| `--frontend-language-target` | Default target language for frontend | `locale` | `LT_FRONTEND_LANGUAGE_TARGET` |
| `--frontend-timeout` | Translation timeout in milliseconds | `500` | `LT_FRONTEND_TIMEOUT` |
| `--ga-id` | Google Analytics ID for the API client page | Empty | `LT_GA_ID` |
| `--get-api-key-link` | Link where users can obtain an API key | Empty | `LT_GET_API_KEY_LINK` |
| `--require-api-key-origin` | Require API key unless request origin matches this domain | Empty | `LT_REQUIRE_API_KEY_ORIGIN` |

Sources: [libretranslate/default_values.py:95-153](), [README.md:220-226]()

### Language Models

| Argument | Description | Default | Environment Variable |
|----------|-------------|---------|---------------------|
| `--load-only` | Limit available languages (comma-separated language codes) | All available languages | `LT_LOAD_ONLY` |

Sources: [libretranslate/default_values.py:165-168](), [README.md:228]()

## Using Configuration Options

### Component Relationships to Configuration Options

```mermaid
graph TD
    subgraph "Configuration Options"
        Host["--host / LT_HOST"]
        Port["--port / LT_PORT"]
        CharLimit["--char-limit / LT_CHAR_LIMIT"]
        ReqLimit["--req-limit / LT_REQ_LIMIT"]
        ApiKeys["--api-keys / LT_API_KEYS"]
        DbPath["--api-keys-db-path / LT_API_KEYS_DB_PATH"]
        LoadOnly["--load-only / LT_LOAD_ONLY"]
        Threads["--threads / LT_THREADS"]
    end
    
    subgraph "Application Components"
        Server["Server (waitress/Flask)"]
        RateLimiter["Rate Limiter"]
        Auth["API Key Authentication"]
        KeysDb["API Keys Database"]
        TranslationEngine["Translation Engine"]
        LangModels["Language Models"]
    end
    
    Host --> Server
    Port --> Server
    Threads --> Server
    
    CharLimit --> RateLimiter
    ReqLimit --> RateLimiter
    
    ApiKeys --> Auth
    DbPath --> KeysDb
    Auth --> KeysDb
    
    LoadOnly --> TranslationEngine
    TranslationEngine --> LangModels
```

Sources: [libretranslate/main.py:223-249]()

### Usage Examples

#### Basic Server Configuration with Character Limit

```bash
libretranslate --host 0.0.0.0 --port 8080 --char-limit 5000
```

Or using environment variables:

```bash
export LT_HOST=0.0.0.0
export LT_PORT=8080
export LT_CHAR_LIMIT=5000
libretranslate
```

#### Enabling API Keys with Rate Limiting

```bash
libretranslate --api-keys --api-keys-db-path /path/to/keys.db --req-limit 60 --hourly-req-limit 1000
```

#### Running in Production with WSGI and Gunicorn

```bash
# Set environment variables first
export LT_HOST=0.0.0.0
export LT_PORT=5000
export LT_API_KEYS=true
export LT_REQ_LIMIT=120

# Run with Gunicorn
gunicorn --bind 0.0.0.0:5000 'wsgi:app'
```

For multiprocess Gunicorn deployment with Prometheus metrics:

```bash
mkdir -p /tmp/prometheus_data
rm /tmp/prometheus_data/*
export PROMETHEUS_MULTIPROC_DIR=/tmp/prometheus_data
export LT_METRICS=true
export LT_SHARED_STORAGE=redis://redis:6379
gunicorn -c scripts/gunicorn_conf.py --bind 0.0.0.0:5000 'wsgi:app'
```

## Configuration Flow Process

```mermaid
flowchart TD
    A["Start"] --> B["Load Default Values\nfrom default_values.py"]
    B --> C["Override with Environment Variables\n(LT_* prefix)"]
    C --> D["Parse Command Line Arguments"]
    D --> E["Create Flask Application\nwith Final Configuration"]
    
    E --> F{"--debug\nenabled?"}
    F -- Yes --> G["Run with Flask Development Server"]
    F -- No --> H["Run with Waitress Production Server"]
    
    subgraph "App Configuration Process"
        I["Initialize Language Models"] --> J["Setup Rate Limiting"]
        J --> K["Configure API Key Authentication"]
        K --> L["Setup Metrics (if enabled)"]
        L --> M["Mount API Endpoints"]
        M --> N["Enable Web UI (if not disabled)"]
    end
    
    E --> I
```

Sources: [libretranslate/main.py:223-249](), [README.md:231-237]()

## Managing Configuration in Different Deployment Scenarios

### Relative Priority of Configuration Methods

| Method | Priority | Use Case |
|--------|----------|----------|
| Command-line Arguments | Highest | Local development, direct server runs |
| Environment Variables | Medium | Container deployments, systemd services |
| Default Values | Lowest | Fallback when no overrides are specified |

### Docker Environment Variables

When running LibreTranslate with Docker, environment variables are the preferred configuration method:

```bash
docker run -d --name libretranslate \
  -p 5000:5000 \
  -e LT_HOST=0.0.0.0 \
  -e LT_CHAR_LIMIT=10000 \
  -e LT_REQ_LIMIT=100 \
  -e LT_API_KEYS=true \
  libretranslate/libretranslate
```

### Default Values for All Configuration Options

The default values for all configuration options are defined in [libretranslate/default_values.py]() and can be overridden using either environment variables with the `LT_` prefix or command-line arguments.

Sources: [libretranslate/default_values.py:38-222]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/static/css/main.css](libretranslate/static/css/main.css)
- [libretranslate/templates/app.js.template](libretranslate/templates/app.js.template)
- [libretranslate/templates/index.html](libretranslate/templates/index.html)

</details>



The LibreTranslate Web UI is a browser-based interface for the translation API, implemented as a single-page application using Vue.js 2.x. It is served from [libretranslate/templates/index.html]() and controlled by the JavaScript application in [libretranslate/templates/app.js.template]().

## Overview

The Web UI provides both text and file translation through a Vue.js application that communicates with the backend REST API. The interface supports theme switching, internationalization, and responsive design.

**Component Architecture**

```mermaid
flowchart TB
    subgraph "index.html"
        HTMLTemplate["HTML Template<br/>(Jinja2)"]
        Nav["nav element<br/>lines 49-120"]
        Main["main#app<br/>lines 122-341"]
        Footer["footer.page-footer<br/>lines 343-358"]
    end
    
    subgraph "app.js.template"
        VueApp["Vue instance<br/>lines 9-466"]
        VueData["data properties<br/>lines 12-45"]
        VueMethods["methods object<br/>lines 191-465"]
        VueComputed["computed properties<br/>lines 132-181"]
    end
    
    subgraph "Backend Endpoints"
        FrontendSettings["/frontend/settings"]
        Languages["/languages"]
        Translate["/translate"]
        TranslateFile["/translate_file"]
        Suggest["/suggest"]
    end
    
    subgraph "Static Assets"
        MainCSS["main.css"]
        MaterializeCSS["materialize.min.css"]
        VueJS["vue@2.js"]
        PrismJS["prism.min.js"]
    end
    
    HTMLTemplate -->|"includes"| Nav
    HTMLTemplate -->|"includes"| Main
    HTMLTemplate -->|"includes"| Footer
    HTMLTemplate -->|"loads"| VueJS
    HTMLTemplate -->|"loads"| MainCSS
    
    VueApp -->|"mounts to"| Main
    VueApp -->|"contains"| VueData
    VueApp -->|"contains"| VueMethods
    VueApp -->|"contains"| VueComputed
    
    VueMethods -->|"XHR to"| FrontendSettings
    VueMethods -->|"XHR to"| Languages
    VueMethods -->|"XHR to"| Translate
    VueMethods -->|"XHR to"| TranslateFile
    VueMethods -->|"XHR to"| Suggest
```

Sources: [libretranslate/templates/index.html:1-370](), [libretranslate/templates/app.js.template:9-466]()

## Technical Architecture

The Web UI consists of three layers:

1. **[index.html]()** - Jinja2 template rendered by Flask, provides static structure and server-side variables
2. **[app.js.template]()** - Vue.js application template compiled at runtime, handles client-side logic
3. **[main.css]()** - CSS with CSS variables for theming support

**Translation Request Flow**

```mermaid
sequenceDiagram
    participant User
    participant textarea1["textarea#textarea1<br/>(input)"]
    participant VueApp["Vue app instance"]
    participant handleInput["handleInput()<br/>lines 227-302"]
    participant XMLHttpRequest["XMLHttpRequest<br/>line 254"]
    participant TranslateAPI["/translate endpoint"]
    participant textarea2["textarea#textarea2<br/>(output)"]
    
    User->>textarea1: "Types text"
    textarea1->>VueApp: "@input event"
    VueApp->>handleInput: "Trigger with 500ms debounce"
    handleInput->>VueApp: "Set loadingTranslation = true"
    handleInput->>XMLHttpRequest: "Create new request"
    XMLHttpRequest->>XMLHttpRequest: "Append FormData:<br/>q, source, target, format, api_key"
    XMLHttpRequest->>TranslateAPI: "POST request"
    TranslateAPI-->>XMLHttpRequest: "JSON response:<br/>{translatedText, detectedLanguage}"
    XMLHttpRequest->>VueApp: "Update translatedText property"
    VueApp->>textarea2: "Reactive update"
    textarea2->>User: "Display translation"
```

Sources: [libretranslate/templates/app.js.template:227-302](), [libretranslate/templates/index.html:222-234]()

## User Interface Components

### Navigation Bar

The navigation element (`<nav>` at [index.html:49-120]()) contains:

| Element | Purpose | Implementation |
|---------|---------|----------------|
| `.sidenav-trigger` | Mobile menu button | Materializes sidenav, line 51 |
| `#logo-container` | Branding link | Contains icon.svg and "LibreTranslate" text, line 52-55 |
| `#nav` | Desktop menu | Right-aligned links, line 56 |
| `#nav-mobile` | Mobile menu | Sidenav instance, line 81 |
| `.change-language` | Locale dropdown toggle | JavaScript click handler, lines 96-106 |
| `.locale-panel` | Locale selector | `<select id="locales">`, lines 70-75 |
| `.change-theme` | Theme toggle button | Calls `toggleColorScheme()`, line 76 |

The navigation uses Materialize CSS framework with custom styling from [main.css:57-190]().

Sources: [libretranslate/templates/index.html:49-120](), [libretranslate/static/css/main.css:57-190]()

### Translation Interface

The main interface is contained in `<main id="app">` at [index.html:122-341](). It has two modes controlled by `translationType` Vue data property:

#### Text Translation Mode (`translationType === 'text'`)

**HTML Structure:**

```mermaid
graph TB
    TranslationForm["form#translation-form<br/>line 192"]
    SourceLangRow["div.row language-select<br/>lines 193-202"]
    TargetLangRow["div.row language-select<br/>lines 204-214"]
    TextareaRow["div.row<br/>lines 217-255"]
    
    TranslationForm --> SourceLangRow
    TranslationForm --> TargetLangRow
    TranslationForm --> TextareaRow
    
    SourceLangRow --> SourceSelect["select v-model='sourceLang'<br/>ref='sourceLangDropdown'"]
    TargetLangRow --> SwapBtn["a.btn-switch-language<br/>@click='swapLangs'"]
    TargetLangRow --> TargetSelect["select v-model='targetLang'<br/>ref='targetLangDropdown'"]
    
    TextareaRow --> InputContainer["div.textarea-container<br/>lines 218-229"]
    TextareaRow --> OutputContainer["div.textarea-container<br/>lines 230-254"]
    
    InputContainer --> InputTextarea["textarea#textarea1<br/>v-model='inputText'<br/>@input='handleInput'"]
    InputContainer --> DeleteBtn["button.btn-delete-text<br/>@click='deleteText'"]
    InputContainer --> CharLimit["div.characters-limit-container"]
    
    OutputContainer --> OutputTextarea["textarea#textarea2<br/>v-model='translatedText'"]
    OutputContainer --> ActionsDiv["div.actions<br/>lines 235-248"]
    
    ActionsDiv --> SuggestBtn["button @click='suggestTranslation'<br/>v-if='suggestions'"]
    ActionsDiv --> CopyBtn["button.btn-copy-translated<br/>@click='copyText'"]
```

**Vue Data Bindings:**

- `sourceLang`: Bound to source language dropdown (computed property `sourceLangs`)
- `targetLang`: Bound to target language dropdown (computed property `targetLangs`)
- `inputText`: Bound to input textarea, triggers `handleInput()` on change
- `translatedText`: Bound to output textarea, updated by API response
- `detectedLangText`: Displays detected language info when `sourceLang === 'auto'`

#### File Translation Mode (`translationType === 'files'`)

Located at [index.html:256-292](). Key elements:

- `<input type="file">` at line 264, triggers `handleInputFile()` method
- `inputFile` Vue data property stores File object
- `translateFile()` method at [app.js.template:398-464]() handles upload
- `translatedFileUrl` property stores download link after translation

Sources: [libretranslate/templates/index.html:192-292](), [libretranslate/templates/app.js.template:227-302, 380-464]()

### API Visualization

The API code demonstration section at [index.html:298-321]() displays live request/response examples:

**Request Code Display:**
- Computed property `requestCode` at [app.js.template:133-148]() generates JavaScript fetch example
- Uses current `inputText`, `sourceLang`, `targetLang` values
- Rendered with Prism.js syntax highlighting via `highlight` filter (line 188)
- Displayed in `<code class="language-javascript">` block at line 307

**Response Display:**
- `output` Vue data property stores JSON.stringify'd API response
- Updated in `handleInput()` method at line 281
- Also syntax-highlighted with Prism.js at line 312

The visualization updates reactively as the user types and receives translations.

Sources: [libretranslate/templates/index.html:298-321](), [libretranslate/templates/app.js.template:133-148, 281]()

## Vue.js Data Model

The Vue instance at [app.js.template:9-466]() manages application state through data properties defined at lines 12-45:

**Core Translation State:**

| Property | Type | Purpose | Updated By |
|----------|------|---------|------------|
| `sourceLang` | String | Source language code | User selection, URL params |
| `targetLang` | String | Target language code | User selection, URL params |
| `inputText` | String | Text to translate | User input, `swapLangs()` |
| `translatedText` | String | Translation result | API response at line 279 |
| `detectedLangText` | String | Language detection info | Computed from API at lines 282-285 |

**UI State:**

| Property | Type | Purpose | Updated By |
|----------|------|---------|------------|
| `loading` | Boolean | Initial load indicator | `mounted()`, lines 478-512 |
| `loadingTranslation` | Boolean | Text translation in progress | `handleInput()` at lines 244, 250, 280 |
| `loadingFileTranslation` | Boolean | File translation in progress | `translateFile()` at lines 414, 424 |
| `error` | String | Error message | API error handlers, `dismissError()` |
| `isSuggesting` | Boolean | Suggestion mode active | `suggestTranslation()`, `closeSuggestTranslation()` |

**File Translation State:**

| Property | Type | Purpose | Updated By |
|----------|------|---------|------------|
| `translationType` | String | "text" or "files" | `switchType()` at line 377-379 |
| `inputFile` | File/Boolean | Selected file object | `handleInputFile()` at line 380-382 |
| `translatedFileUrl` | String/Boolean | Download URL | API response at line 428 |
| `supportedFilesFormat` | Array | Allowed file extensions | `/frontend/settings` response |

**Configuration:**

| Property | Type | Source |
|----------|------|--------|
| `langs` | Array | `/languages` endpoint at line 475 |
| `settings` | Object | `/frontend/settings` endpoint at line 60 |
| `charactersLimit` | Number | `settings.charLimit` at line 63 |
| `apiKey` | String | `localStorage.getItem("api_key")` at line 20 |
| `frontendTimeout` | Number | Debounce delay, default 500ms at line 67 |

**Data Flow for Text Translation:**

```mermaid
sequenceDiagram
    participant User
    participant inputText["inputText property"]
    participant handleInput["handleInput() method"]
    participant timeout["setTimeout(500ms)"]
    participant FormData["FormData object"]
    participant XHR["XMLHttpRequest"]
    participant API["/translate"]
    participant translatedText["translatedText property"]
    
    User->>inputText: "Types in textarea"
    inputText->>handleInput: "@input event"
    handleInput->>timeout: "Clear previous, set new"
    Note over handleInput,timeout: "Debounce at line 235-236"
    handleInput->>handleInput: "Set loadingTranslation = true"
    timeout->>FormData: "After 500ms, create FormData"
    FormData->>FormData: "append('q', inputText)<br/>append('source', sourceLang)<br/>append('target', targetLang)"
    FormData->>XHR: "Pass to request.send()"
    XHR->>API: "POST /translate"
    API-->>XHR: "JSON: {translatedText: '...'}"
    XHR->>translatedText: "Set value (line 279)"
    translatedText->>User: "Vue reactivity updates textarea#textarea2"
```

Sources: [libretranslate/templates/app.js.template:12-45, 227-302]()

## Key Features

### Language Management

Languages are loaded in the `mounted()` lifecycle hook at [app.js.template:55-98]():

**Initialization Process:**

1. XHR to `/languages` endpoint (line 56)
2. Response handled by `handleLangsResponse()` function at lines 473-513
3. Language names capitalized at lines 484-487
4. "Auto Detect" option added at line 489 with targets = all language codes
5. Results stored in `langs` data property

**Computed Properties for Dropdowns:**

- `sourceLangs` (lines 158-166): Sorts languages alphabetically with "auto" first
- `targetLangs` (lines 167-178): Filters based on selected source language's `targets` array

**Auto-Detection Display:**

When `sourceLang === "auto"` and API returns detection:
```javascript
// lines 282-285
if(self.sourceLang == "auto" && res.detectedLanguage !== undefined){
    let lang = self.langs.find(l => l.code === res.detectedLanguage.language)
    self.detectedLangText = ": " + (lang !== undefined ? lang.name : res.detectedLanguage.language) + " (" + res.detectedLanguage.confidence + "%)";
}
```

The `detectedLangText` is displayed in the UI at [index.html:196]().

Sources: [libretranslate/templates/app.js.template:55-98, 158-178, 282-285, 473-513](), [libretranslate/templates/index.html:196]()

### Translation Methods

#### Text Translation via `handleInput()`

The `handleInput()` method at [app.js.template:227-302]() implements debounced translation:

**Key Steps:**

1. Check `disableInput` computed property (line 228) - prevents action if under attack mode and no API key
2. Update URL query params with `updateQueryParam()` (lines 231-233)
3. Clear previous timeout and reset detection text (lines 235-238)
4. If input is empty, clear output and abort request (lines 240-246)
5. Set 500ms timeout via `self.frontendTimeout` (line 251)
6. Build FormData with parameters:
   - `q`: `self.inputText`
   - `source`: `self.sourceLang`
   - `target`: `self.targetLang`
   - `format`: Determined by `isHtml` computed property (line 152-154)
   - `alternatives`: 3
   - `api_key`: `self.apiKey`
7. POST to `BaseUrl + '/translate'` (line 266)
8. Parse JSON response and update `translatedText` (line 279)
9. Update `output` for API visualization (line 281)

**HTML Detection:**

The `isHtml` computed property at lines 152-154 uses regex:
```javascript
var htmlRegex = /<(.*)>.*?|<(.*)\/>/;  // line 4
// ...
isHtml: function(){
    return htmlRegex.test(this.inputText);
}
```

#### File Translation via `translateFile()`

The `translateFile()` method at [app.js.template:398-464]() handles file uploads:

**Implementation:**

1. Create new `XMLHttpRequest` (line 403)
2. Open POST to `BaseUrl + "/translate_file"` (line 405)
3. Build FormData with:
   - `file`: `this.inputFile` (File object)
   - `source`: `this.sourceLang`
   - `target`: `this.targetLang`
   - `api_key`: `this.apiKey`
4. Set `loadingFileTranslation = true` (line 414)
5. On success, parse response for `translatedFileUrl` (line 427)
6. Auto-download via temporary `<a>` element (lines 430-433)
7. Call `handleNotification()` function (lines 519-524) for browser notification

Sources: [libretranslate/templates/app.js.template:4, 152-154, 227-302, 398-464, 519-524]()

### Theming System

The theming system uses CSS custom properties with media queries, controlled by JavaScript functions at [app.js.template:562-639]().

**CSS Variables:**

Defined at [main.css:3-20]() with `@media (prefers-color-scheme: dark)` override at lines 13-45:

| Variable | Light Value | Dark Value |
|----------|-------------|------------|
| `--pri-bg-color` | #fff | #111 |
| `--sec-bg-color` | #f3f3f3 | #222 |
| `--code-bg-color` | #fbfbfb | #222 |
| `--border-color` | #ccc | #444 |
| `--fg-color` | #000 | #fff |
| `--accent-color` | #1565c0 | (same) |

**Theme Control Functions:**

```mermaid
graph TB
    getPreferredColorScheme["getPreferredColorScheme()<br/>lines 562-578"]
    savePreferredColorScheme["savePreferredColorScheme()<br/>lines 582-595"]
    toggleColorScheme["toggleColorScheme()<br/>lines 598-606"]
    applyPreferredColorScheme["applyPreferredColorScheme()<br/>lines 609-636"]
    
    getPreferredColorScheme -->|"checks"| matchMedia["window.matchMedia<br/>'prefers-color-scheme: dark'"]
    getPreferredColorScheme -->|"reads"| localStorage1["localStorage.getItem('scheme')"]
    
    toggleColorScheme -->|"calls"| getPreferredColorScheme
    toggleColorScheme -->|"determines opposite"| newScheme["'light' or 'dark'"]
    toggleColorScheme -->|"calls"| applyPreferredColorScheme
    
    applyPreferredColorScheme -->|"modifies"| cssRules["document.styleSheets[].cssRules[]"]
    applyPreferredColorScheme -->|"manipulates"| mediaText["rule.media.mediaText"]
    applyPreferredColorScheme -->|"calls"| savePreferredColorScheme
    
    savePreferredColorScheme -->|"writes"| localStorage2["localStorage.setItem('scheme', ...)"]
```

**Theme Application Logic (lines 609-636):**

The `applyPreferredColorScheme()` function iterates through all stylesheet rules and manipulates media queries:
- For "light" scheme: Removes `prefers-color-scheme` media queries
- For "dark" scheme: Adds `prefers-color-scheme: dark` and `prefers-color-scheme: light` media
- Called on page load at line 638

Sources: [libretranslate/templates/app.js.template:562-639](), [libretranslate/static/css/main.css:3-45]()

### API Key Management

The `setApiKey()` function at [app.js.template:549-559]() manages API key storage:

**Implementation:**

```javascript
function setApiKey(){
    var prevKey = localStorage.getItem("api_key") || "";
    var newKey = "";
    newKey = window.prompt({{ _e("Type in your API Key...") }}, prevKey);
    if (newKey === null) newKey = "";
    
    localStorage.setItem("api_key", newKey);
    if (window._vueApp){
        window._vueApp.apiKey = newKey;
    }
}
```

**Usage:**

- Triggered by key icon in navigation at [index.html:66](): `<a href="javascript:setApiKey()">`
- Vue instance stores reference in `window._vueApp` at line 49
- `apiKey` data property initialized from localStorage at line 20
- Included in all API requests via FormData: `data.append("api_key", self.apiKey)`

**Under Attack Mode:**

The `disableInput` computed property at [app.js.template:179-181]() prevents translation when:
```javascript
disableInput: function(){
    return {% if under_attack %}true{% else %}false{% endif %} && this.apiKey === "";
}
```

When active, shows warning at [index.html:166-174]().

Sources: [libretranslate/templates/app.js.template:20, 49, 179-181, 549-559](), [libretranslate/templates/index.html:66, 166-174]()

### Translation Suggestions

The suggestion workflow is controlled by three methods and conditional rendering in the template:

**Methods:**

1. `suggestTranslation()` at [app.js.template:317-325]():
   - Saves current translation to `savedTanslatedText`
   - Sets `isSuggesting = true`
   - Focuses the output textarea

2. `closeSuggestTranslation()` at [app.js.template:326-333]():
   - Sets `isSuggesting = false`
   - Called by various input handlers to exit suggestion mode

3. `sendSuggestion()` at [app.js.template:334-371]():
   - Creates FormData with `q`, `s` (suggestion), `source`, `target`, `api_key`
   - POSTs to `BaseUrl + '/suggest'`
   - Shows toast notification on success at line 354
   - Closes suggestion mode

**UI Conditional Rendering:**

At [index.html:236-244](), buttons appear based on Vue conditions:

```html
<button v-if="suggestions && !loadingTranslation && inputText.length && !isSuggesting" 
        @click="suggestTranslation">
    <i class="material-icons">edit</i>
</button>
<button v-if="suggestions && !loadingTranslation && inputText.length && isSuggesting" 
        @click="closeSuggestTranslation">
    <span>{{ _h("Cancel") }}</span>
</button>
<button v-if="suggestions && !loadingTranslation && inputText.length && isSuggesting" 
        :disabled="!canSendSuggestion" 
        @click="sendSuggestion">
    <span>{{ _h("Send") }}</span>
</button>
```

**Computed Property:**

`canSendSuggestion` at lines 155-157 validates that text has changed:
```javascript
canSendSuggestion: function(){
    return this.translatedText.trim() !== "" && this.translatedText !== this.savedTanslatedText;
}
```

Sources: [libretranslate/templates/app.js.template:155-157, 317-371](), [libretranslate/templates/index.html:236-244]()

## Technical Implementation Details

### Vue.js Application Structure

The Vue instance at [app.js.template:9-466]() uses this structure:

**Instance Configuration:**

| Property | Lines | Purpose |
|----------|-------|---------|
| `el` | 10 | Mounts to `#app` element |
| `delimiters` | 11 | Uses `[[ ]]` instead of `{{ }}` to avoid Jinja2 conflicts |
| `data` | 12-45 | Application state properties |
| `mounted` | 47-101 | Lifecycle hook: loads `/frontend/settings` and `/languages` |
| `updated` | 102-131 | Lifecycle hook: updates Materialize selects, textarea heights |
| `computed` | 132-181 | Derived properties: `requestCode`, `sourceLangs`, `targetLangs`, etc. |
| `filters` | 183-190 | `escape()` for JSON.stringify, `highlight()` for Prism.js |
| `methods` | 191-465 | Event handlers and API communication methods |

**Delimiters:**

Vue uses `[[ ]]` delimiters (line 11) because the template is processed by Jinja2 first. This allows:
- Jinja2 to use `{{ }}` for server-side rendering
- Vue to use `[[ ]]` for client-side binding
- Example at [index.html:149](): `<p> [[ error ]]</p>`

Sources: [libretranslate/templates/app.js.template:9-190](), [libretranslate/templates/index.html:149]()

### Initialization Process

The `mounted()` hook at [app.js.template:47-101]() executes this sequence:

**Setup:**

```mermaid
sequenceDiagram
    participant Vue["Vue instance"]
    participant settingsXHR["settingsRequest<br/>XMLHttpRequest"]
    participant langsXHR["langsRequest<br/>XMLHttpRequest"]
    participant SettingsAPI["/frontend/settings"]
    participant LangsAPI["/languages"]
    participant Handler["handleLangsResponse()"]
    
    Note over Vue: "mounted() hook called"
    Vue->>Vue: "Set window._vueApp = self"
    Vue->>settingsXHR: "Create request to /frontend/settings"
    Vue->>langsXHR: "Create request to /languages"
    Vue->>settingsXHR: "send()"
    Vue->>langsXHR: "send()"
    
    SettingsAPI-->>settingsXHR: "Response"
    settingsXHR->>Vue: "Parse JSON (line 60)"
    Vue->>Vue: "Set settings properties:<br/>sourceLang, targetLang,<br/>charactersLimit, etc."
    
    Note over settingsXHR,Handler: "Check if langsRequest<br/>already loaded"
    
    LangsAPI-->>langsXHR: "Response"
    langsXHR->>Handler: "Call handleLangsResponse()"
    Handler->>Vue: "Parse languages array"
    Handler->>Vue: "Capitalize language names"
    Handler->>Vue: "Add 'Auto Detect' option"
    Handler->>Vue: "Check URL params (source, target, q)"
    Handler->>Vue: "Trigger handleInput if q param exists"
    Handler->>Vue: "Set loading = false"
```

**Key Variables Set:**

From `/frontend/settings` response at lines 60-67:
- `self.settings = JSON.parse(this.response)`
- `self.sourceLang = self.settings.language.source.code`
- `self.targetLang = self.settings.language.target.code`
- `self.charactersLimit = self.settings.charLimit`
- `self.suggestions = self.settings.suggestions`
- `self.supportedFilesFormat = self.settings.supportedFilesFormat`
- `self.filesTranslation = self.settings.filesTranslation`

**URL Parameter Processing:**

The `handleLangsResponse()` function at lines 491-506 checks query params:
```javascript
const sourceLanguage = self.langs.find(l => l.code === self.getQueryParam("source"))
const targetLanguage = self.langs.find(l => l.code === self.getQueryParam("target"))
if (sourceLanguage) self.sourceLang = sourceLanguage.code
if (targetLanguage) self.targetLang = targetLanguage.code

const defaultText = self.getQueryParam("q")
if (defaultText) {
    self.inputText = defaultText
    self.handleInput(new Event('none'))
}
```

Sources: [libretranslate/templates/app.js.template:47-101, 473-513]()

### Responsive Design

Responsive behavior is implemented through media queries in [main.css]():

**Breakpoints:**

| Media Query | Lines | Changes |
|-------------|-------|---------|
| `(min-width: 280px)` | 464-468 | Display `.btn-text` inline (was hidden) |
| `(max-width: 760px)` | 470-482 | Center language selects, hide labels, remove dropdown arrows |
| `(min-width: 993px)` | 484-488 | Hide `.sidenav-trigger` button |

**Mobile Navigation:**

- Desktop: `<ul id="nav">` at [index.html:56]()
- Mobile: `<ul id="nav-mobile" class="sidenav">` at line 81
- Initialized by Materialize at [app.js.template:6-7]():
  ```javascript
  var sidenavElems = document.querySelectorAll('.sidenav');
  var sidenavInstances = M.Sidenav.init(sidenavElems);
  ```

**Flexible Layouts:**

- Translation type buttons use flexbox: `display: flex; flex-wrap: wrap` at [main.css:337-340]()
- Code visualization uses flex columns at lines 386-406
- Locale panel positioned absolutely on desktop, inline on mobile at lines 105-178

Sources: [libretranslate/templates/app.js.template:5-7](), [libretranslate/static/css/main.css:105-178, 337-406, 464-488](), [libretranslate/templates/index.html:56, 81]()

### Internationalization

The Web UI is internationalized using Flask-Babel. The template receives translated strings from the backend.

**Jinja2 Translation Functions:**

| Function | Usage | Example |
|----------|-------|---------|
| `_h()` | HTML-safe translation | `{{ _h("Free and Open Source...") }}` at line 9 |
| `_e()` | JSON-escaped translation | `{{ _e("Copy text") }}` in app.js line 32 |

**HTML `lang` Attribute:**

Set dynamically at [index.html:2]():
```html
<html lang="{{ current_locale }}">
```

**Locale Switcher:**

Implemented at [index.html:71-94](). The `<select id="locales">` dropdown:
- Populated with `available_locales` Jinja2 variable (line 72)
- On change, calls `changeLocale(this)` JavaScript function (line 71)
- Function checks `localeLinks` object for alternate URLs (lines 85-94)
- Falls back to `?lang=` query parameter

**Alternate Locale Links:**

For SEO, alternate locales are declared in `<head>` at lines 6-7:
```html
{% for al in alternate_locales %}<link rel="alternate" hreflang="{{ al.lang }}" href="{{ al.link }}" />
{% endfor %}
```

Sources: [libretranslate/templates/index.html:2, 6-7, 9, 71-94](), [libretranslate/templates/app.js.template:32]()

## Error Handling

Errors are stored in the `error` Vue data property and displayed in a dismissible card at [index.html:141-160]().

**Error Sources:**

| Error Type | Set In | Lines |
|------------|--------|-------|
| Settings load failure | `settingsRequest.onload` | 82 |
| Settings network error | `settingsRequest.onerror` | 88 |
| Languages load failure | `langsRequest.onerror` | 93 |
| No languages available | `handleLangsResponse()` | 479 |
| Translation API error | `handleInput()` request.onload | 287-292 |
| Translation network error | `handleInput()` request.onerror | 296 |
| File translation error | `translateFile()` | 440, 447 |
| Suggestion API error | `sendSuggestion()` | 360 |

**Error Display:**

Conditional rendering at [index.html:141-160]():
```html
<div v-else-if="error" class="component">
    <div class="section no-pad-bot">
        <div class="container">
            <div class="row">
                <div class="col s12 m12">
                    <div class="card horizontal">
                        <div class="card-stacked">
                            <div class="card-content">
                                <i class="material-icons">warning</i><p> [[ error ]]</p>
                            </div>
                            <div class="card-action">
                                <a href="#" @click="dismissError">{{ _h("Dismiss") }}</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>
```

**Dismiss Method:**

`dismissError()` at [app.js.template:214-216]():
```javascript
dismissError: function(){
    this.error = '';
}
```

Sources: [libretranslate/templates/app.js.template:82, 88, 93, 214-216, 287-292, 296, 360, 440, 447, 479](), [libretranslate/templates/index.html:141-160]()

## Performance Optimizations

**Request Debouncing:**

The `handleInput()` method debounces translation requests using `setTimeout()` at [app.js.template:235-251]():
```javascript
if (this.timeout) clearTimeout(this.timeout);
this.timeout = null;
// ...
var self = this;
self.loadingTranslation = true;
this.timeout = setTimeout(function(){
    // ... make API request
}, self.frontendTimeout);  // default 500ms
```

This prevents excessive API calls while typing.

**Textarea Auto-Resize:**

The `updated()` lifecycle hook at lines 108-119 dynamically adjusts textarea heights:
```javascript
if (this.$refs.inputTextarea){
    this.$refs.inputTextarea.focus()
    
    if (this.inputText === ""){
        this.$refs.inputTextarea.style.height = this.inputTextareaHeight + "px";
        this.$refs.translatedTextarea.style.height = this.inputTextareaHeight + "px";
    } else{
        this.$refs.inputTextarea.style.height = this.$refs.translatedTextarea.style.height = "1px";
        this.$refs.inputTextarea.style.height = Math.max(this.inputTextareaHeight, this.$refs.inputTextarea.scrollHeight + 32) + "px";
        this.$refs.translatedTextarea.style.height = Math.max(this.inputTextareaHeight, this.$refs.translatedTextarea.scrollHeight + 32) + "px";
    }
}
```

**Resource Preloading:**

HTML `<link rel="preload">` tags at [index.html:18-27]() prioritize critical resources:
```html
<link rel="preload" href="{{ url_for('static', filename='icon.svg') }}" as="image" />
<link rel="preload" href="{{ url_for('static', filename='js/vue@2.js') }}" as="script">
<link rel="preload" href="{{ url_for('static', filename='js/materialize.min.js') }}" as="script">
<link rel="preload" href="{{ url_for('static', filename='js/prism.min.js') }}" as="script">
<link rel="preload" href="js/app.js?v={{ version }}" as="script">
```

**Previous Request Abortion:**

The `abortPreviousTransRequest()` method at lines 192-197 cancels in-flight requests:
```javascript
abortPreviousTransRequest: function(){
    if (this.transRequest){
        this.transRequest.abort();
        this.transRequest = null;
    }
}
```

Called before starting new translation at line 252.

Sources: [libretranslate/templates/app.js.template:108-119, 192-197, 235-252](), [libretranslate/templates/index.html:18-27]()

## Security Considerations

**API Key Storage:**

API keys are stored in `localStorage` (not cookies) at [app.js.template:20, 555]():
```javascript
apiKey: localStorage.getItem("api_key") || "",
// ...
localStorage.setItem("api_key", newKey);
```

This prevents transmission in every HTTP request header.

**XSS Protection:**

Vue.js automatically escapes text interpolations. For raw HTML rendering:
- `v-html` directive used only for Prism.js syntax highlighting at [index.html:307, 312]()
- Input is user's own code in `requestCode` computed property, not external data

**Input Validation:**

- Character limit enforced at [index.html:222](): `:maxLength="charactersLimit"`
- File type restrictions at line 264: `:accept="supportedFilesFormatFormatted"`
- HTML detection uses safe regex at [app.js.template:4](): `var htmlRegex = /<(.*)>.*?|<(.*)\/>/;`

**Under Attack Mode:**

When enabled, the `disableInput` computed property (line 179-181) blocks all translation unless valid API key is present. Warning displayed at [index.html:166-174]().

Sources: [libretranslate/templates/app.js.template:4, 20, 179-181, 555](), [libretranslate/templates/index.html:166-174, 222, 264, 307, 312]()

## Related Documentation

For more information about the API that powers the Web UI, see [API Reference](#2). To understand how the Web UI can be deployed along with the backend, refer to [Installation and Deployment](#3).

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/static/css/main.css](libretranslate/static/css/main.css)
- [libretranslate/templates/app.js.template](libretranslate/templates/app.js.template)
- [libretranslate/templates/index.html](libretranslate/templates/index.html)

</details>



This page documents the user-facing UI components rendered in LibreTranslate's web interface. It covers the HTML structure, Vue.js components, styling, and interactive elements that users interact with directly.

For information about the underlying Vue.js architecture and state management, see [Frontend Architecture](#4.2). For internationalization of UI text, see [Internationalization](#5).

## Overview

The LibreTranslate web interface is built using Vue.js 2 with Materialize CSS framework for styling. The entire UI is defined in a single HTML template at [libretranslate/templates/index.html:1-370]() with JavaScript logic in [libretranslate/templates/app.js.template:1-641](). The interface supports both text and file translation modes, with dynamic language selection and real-time translation feedback.

## Component Hierarchy

The following diagram shows the DOM structure and Vue.js component organization:

```mermaid
graph TB
    HTML["index.html<br/>Root Template"]
    
    subgraph "Header Section"
        NAV["nav<br/>Navigation Bar"]
        BRAND["#logo-container<br/>Brand Logo"]
        NAVLINKS["#nav<br/>Top Navigation Menu"]
        MOBILE["#nav-mobile<br/>Mobile Sidenav"]
        LOCALE_PANEL[".locale-panel<br/>Language Selector Panel"]
        THEME_BTN[".change-theme<br/>Theme Toggle Button"]
        API_KEY_BTN["API Key Link<br/>vpn_key icon"]
    end
    
    subgraph "Main Vue App"
        APP["#app<br/>Vue Instance Root"]
        
        subgraph "Loading States"
            LOADING["v-if=loading<br/>Spinner Component"]
            ERROR["v-else-if=error<br/>Error Card"]
        end
        
        subgraph "Translation Interface"
            MAIN_CONTENT["v-else<br/>Main Translation Component"]
            
            TYPE_BTNS["#translation-type-btns<br/>Text/Files Toggle"]
            
            FORM["#translation-form<br/>Translation Form"]
            
            subgraph "Language Selection Row"
                SRC_LANG["sourceLangDropdown<br/>ref Source Language Select"]
                SWAP_BTN[".btn-switch-language<br/>Swap Languages Button"]
                TGT_LANG["targetLangDropdown<br/>ref Target Language Select"]
            end
            
            subgraph "Text Translation v-if=text"
                INPUT_AREA["#textarea1<br/>inputTextarea ref<br/>v-model=inputText"]
                DELETE_BTN[".btn-delete-text<br/>Clear Input Button"]
                CHAR_LIMIT[".characters-limit-container<br/>Character Counter"]
                OUTPUT_AREA["#textarea2<br/>translatedTextarea ref<br/>v-model=translatedText"]
                ACTIONS[".actions<br/>Action Buttons Container"]
                SUGGEST_BTN["btn-action<br/>Suggest Translation"]
                COPY_BTN[".btn-copy-translated<br/>Copy Text Button"]
                PROGRESS[".progress.translate<br/>Translation Loading Bar"]
            end
            
            subgraph "File Translation v-if=files"
                DROPZONE[".file-dropzone<br/>File Upload Area"]
                FILE_INPUT["fileInputRef<br/>ref File Input"]
                FILE_CARD[".card<br/>Selected File Display"]
                TRANSLATE_FILE_BTN["translateFile()<br/>Translate Button"]
                DOWNLOAD_BTN["Download Link<br/>translatedFileUrl"]
            end
            
            subgraph "API Example Display"
                CODE_SECTION[".code-row-wrapper<br/>Request/Response Examples"]
                REQUEST_CODE["requestCode<br/>computed Generated Request"]
                RESPONSE_CODE["output<br/>data Translation Response"]
            end
        end
    end
    
    subgraph "Footer"
        FOOTER[".page-footer<br/>Footer Section"]
        VERSION["Version Display<br/>v{{ version }}"]
    end
    
    HTML --> NAV
    HTML --> APP
    HTML --> FOOTER
    
    NAV --> BRAND
    NAV --> NAVLINKS
    NAV --> MOBILE
    NAVLINKS --> LOCALE_PANEL
    NAVLINKS --> THEME_BTN
    NAVLINKS --> API_KEY_BTN
    
    APP --> LOADING
    APP --> ERROR
    APP --> MAIN_CONTENT
    
    MAIN_CONTENT --> TYPE_BTNS
    MAIN_CONTENT --> FORM
    MAIN_CONTENT --> CODE_SECTION
    
    FORM --> SRC_LANG
    FORM --> SWAP_BTN
    FORM --> TGT_LANG
    FORM --> INPUT_AREA
    FORM --> OUTPUT_AREA
    FORM --> DROPZONE
    
    INPUT_AREA --> DELETE_BTN
    INPUT_AREA --> CHAR_LIMIT
    OUTPUT_AREA --> ACTIONS
    ACTIONS --> SUGGEST_BTN
    ACTIONS --> COPY_BTN
    OUTPUT_AREA --> PROGRESS
    
    DROPZONE --> FILE_INPUT
    DROPZONE --> FILE_CARD
    DROPZONE --> TRANSLATE_FILE_BTN
    DROPZONE --> DOWNLOAD_BTN
    
    CODE_SECTION --> REQUEST_CODE
    CODE_SECTION --> RESPONSE_CODE
```

**Sources:** [libretranslate/templates/index.html:48-341](), [libretranslate/templates/app.js.template:9-46]()

## Navigation Bar

The navigation bar is implemented in [libretranslate/templates/index.html:48-120]() and provides global navigation and settings access.

### Navigation Components

| Component | Element | Purpose | Vue Binding |
|-----------|---------|---------|-------------|
| Logo | `#logo-container` | Brand identity and home link | Static template |
| API Docs Link | `#nav li:nth-child(1)` | Link to Swagger documentation | Conditional `{% if not hide_api %}` |
| Get API Key Link | `#nav li:nth-child(2)` | External API key acquisition | Conditional `{% if get_api_key_link %}` |
| GitHub Link | `#nav li:nth-child(3)` | Repository link | Static |
| API Key Icon | `.material-icons vpn_key` | Trigger `setApiKey()` function | Conditional `{% if api_keys %}` |
| Language Selector | `.change-language` | Toggle locale panel visibility | JavaScript event handler |
| Locale Panel | `.locale-panel` | Language dropdown and edit link | `#locales` select element |
| Theme Toggle | `.change-theme` | Switch dark/light mode | Calls `toggleColorScheme()` |
| Mobile Menu | `#nav-mobile.sidenav` | Responsive navigation | Materialize Sidenav component |

The locale panel uses a custom dropdown implementation at [libretranslate/templates/index.html:70-116]() with JavaScript handlers for showing/hiding the panel and changing the interface language.

**Sources:** [libretranslate/templates/index.html:48-120](), [libretranslate/templates/app.js.template:549-559]()

## Translation Type Selector

The translation type selector allows users to switch between text and file translation modes. It is implemented at [libretranslate/templates/index.html:182-191]().

```mermaid
graph LR
    BTN_CONTAINER["#translation-type-btns<br/>v-if=filesTranslation"]
    TEXT_BTN["btn-switch-type<br/>@click=switchType('text')<br/>:class={active: translationType==='text'}"]
    FILE_BTN["btn-switch-type<br/>@click=switchType('files')<br/>:class={active: translationType==='files'}"]
    
    STATE["Vue data.translationType<br/>'text' or 'files'"]
    
    BTN_CONTAINER --> TEXT_BTN
    BTN_CONTAINER --> FILE_BTN
    
    TEXT_BTN -.updates.-> STATE
    FILE_BTN -.updates.-> STATE
    
    STATE -.controls visibility.-> TEXT_FORM["Text Translation UI<br/>v-if=translationType==='text'"]
    STATE -.controls visibility.-> FILE_FORM["File Translation UI<br/>v-if=translationType==='files'"]
```

The `switchType()` method at [libretranslate/templates/app.js.template:377-379]() updates `data.translationType`, which controls conditional rendering via `v-if` directives.

**Sources:** [libretranslate/templates/index.html:182-191](), [libretranslate/templates/app.js.template:377-379]()

## Language Selection Components

Language selectors allow users to choose source and target languages. The implementation is at [libretranslate/templates/index.html:193-215]().

### Language Dropdown Structure

```mermaid
graph TB
    LANG_ROW["div.row.mb-0<br/>Language Selection Row"]
    
    subgraph "Source Language"
        SRC_COL["div.col.s6.language-select"]
        SRC_LABEL["#sourceLangLabel<br/>Translate from"]
        DETECTED["v-if=detectedLangText<br/>Display detected language"]
        SRC_SELECT["select<br/>v-model=sourceLang<br/>ref=sourceLangDropdown<br/>@change=handleInput"]
        SRC_OPTIONS["v-for option in sourceLangs<br/>Includes 'auto' option"]
    end
    
    SWAP["a.btn-switch-language<br/>@click=swapLangs<br/>swap_horiz icon"]
    
    subgraph "Target Language"
        TGT_COL["div.col.s6.language-select"]
        TGT_LABEL["#targetLangLabel<br/>Translate into"]
        TGT_SELECT["select<br/>v-model=targetLang<br/>ref=targetLangDropdown<br/>@change=handleInput"]
        TGT_OPTIONS["v-for option in targetLangs<br/>Excludes 'auto' option"]
    end
    
    LANG_ROW --> SRC_COL
    LANG_ROW --> TGT_COL
    
    SRC_COL --> SRC_LABEL
    SRC_COL --> DETECTED
    SRC_COL --> SRC_SELECT
    SRC_SELECT --> SRC_OPTIONS
    
    SRC_COL --> SWAP
    
    TGT_COL --> TGT_LABEL
    TGT_COL --> TGT_SELECT
    TGT_SELECT --> TGT_OPTIONS
```

### Language Data Flow

The language lists are computed properties that filter and sort available languages:

- `sourceLangs` [libretranslate/templates/app.js.template:158-166]() - Sorts all languages with "auto" first
- `targetLangs` [libretranslate/templates/app.js.template:167-178]() - Filters languages based on selected source language's targets

The `swapLangs()` method at [libretranslate/templates/app.js.template:198-213]() validates that the target language supports translation back to the source before swapping.

**Sources:** [libretranslate/templates/index.html:193-215](), [libretranslate/templates/app.js.template:158-178](), [libretranslate/templates/app.js.template:198-213]()

## Text Translation Components

The text translation interface consists of input and output textareas with associated controls. Implementation at [libretranslate/templates/index.html:217-255]().

### Input Textarea Component

| Element | ID/Class | Vue Binding | Purpose |
|---------|----------|-------------|---------|
| Container | `div.input-field.textarea-container` | Static | Wrapper for input controls |
| Label | `label[for=textarea1].sr-only` | Static | Accessibility label |
| Textarea | `#textarea1` | `v-model="inputText"`<br/>`ref="inputTextarea"`<br/>`:maxLength="charactersLimit"`<br/>`@input="handleInput"`<br/>`dir="auto"` | User input field |
| Delete Button | `button.btn-delete-text` | `@click="deleteText"` | Clear input text |
| Character Counter | `div.characters-limit-container` | `v-if="charactersLimit !== -1"` | Display `[[ inputText.length ]] / [[ charactersLimit ]]` |

The textarea height is dynamically adjusted in the `updated()` lifecycle hook at [libretranslate/templates/app.js.template:108-119]() based on content using `scrollHeight`.

### Output Textarea Component

| Element | ID/Class | Vue Binding | Purpose |
|---------|----------|-------------|---------|
| Container | `div.input-field.textarea-container` | Static | Wrapper for output controls |
| Label | `label[for=textarea2].sr-only` | Static | Accessibility label |
| Textarea | `#textarea2` | `v-model="translatedText"`<br/>`ref="translatedTextarea"`<br/>`dir="auto"`<br/>`:readonly="suggestions && !isSuggesting"` | Translation output field |
| Actions Container | `div.actions` | Static | Container for action buttons |
| Edit Suggestion | `button.btn-action` | `v-if="suggestions && !loadingTranslation && inputText.length && !isSuggesting"`<br/>`@click="suggestTranslation"` | Enable suggestion mode |
| Cancel Suggestion | `button.btn-action.btn-blue` | `v-if="isSuggesting"`<br/>`@click="closeSuggestTranslation"` | Cancel suggestion mode |
| Send Suggestion | `button.btn-action.btn-blue` | `v-if="isSuggesting"`<br/>`:disabled="!canSendSuggestion"`<br/>`@click="sendSuggestion"` | Submit suggestion to backend |
| Copy Button | `button.btn-copy-translated` | `v-if="!isSuggesting"`<br/>`@click="copyText"` | Copy translated text to clipboard |
| Progress Bar | `div.progress.translate` | `v-if="loadingTranslation"` | Shows translation in progress |

**Sources:** [libretranslate/templates/index.html:217-255](), [libretranslate/templates/app.js.template:102-119]()

## File Translation Components

The file translation interface provides a dropzone for file uploads. Implementation at [libretranslate/templates/index.html:256-292]().

### File Upload Flow

```mermaid
sequenceDiagram
    participant User
    participant FileInput["input[type=file]<br/>ref=fileInputRef"]
    participant Handler["handleInputFile()<br/>@change handler"]
    participant State["data.inputFile"]
    participant UI["Dropzone UI"]
    participant TranslateBtn["translateFile()<br/>@click handler"]
    participant API["POST /translate_file"]
    participant Download["Download Link"]
    
    User->>FileInput: Select file
    FileInput->>Handler: @change event
    Handler->>State: this.inputFile = e.target.files[0]
    State->>UI: v-if="inputFile !== false"
    UI->>UI: Show file card with name
    UI->>TranslateBtn: Display Translate button
    
    User->>TranslateBtn: Click Translate
    TranslateBtn->>API: FormData with file, source, target
    API-->>TranslateBtn: {translatedFileUrl}
    TranslateBtn->>State: this.translatedFileUrl = url
    State->>Download: Display download link
    Download->>Download: Auto-click to download
```

### File Dropzone Elements

| Element | Vue Binding | Purpose |
|---------|-------------|---------|
| `div.file-dropzone` | Static container | Dropzone area |
| `div.dropzone-content` (empty) | `v-if="inputFile === false"` | Shows file input and supported formats |
| Supported formats text | `[[ supportedFilesFormatFormatted ]]` | Computed from `data.supportedFilesFormat.join(', ')` |
| File input | `ref="fileInputRef"`<br/>`@change="handleInputFile"`<br/>`:accept="supportedFilesFormatFormatted"` | Hidden file input |
| `div.dropzone-content` (with file) | `v-if="inputFile !== false"` | Shows selected file card |
| File card | `div.card` | Displays `[[ inputFile.name ]]` |
| Remove button | `@click="removeFile"`<br/>`v-if="loadingFileTranslation !== true"` | Clear selected file |
| Translate button | `@click="translateFile"`<br/>`v-if="translatedFileUrl === false && !loadingFileTranslation"` | Trigger translation |
| Download link | `v-if="translatedFileUrl !== false"`<br/>`:href="translatedFileUrl"` | Download translated file |
| Progress bar | `v-if="loadingFileTranslation"` | Shows file translation in progress |

The `translateFile()` method at [libretranslate/templates/app.js.template:398-464]() sends a `FormData` POST request to the `/translate_file` endpoint and automatically triggers download when complete.

**Sources:** [libretranslate/templates/index.html:256-292](), [libretranslate/templates/app.js.template:380-464]()

## Action Buttons and Interactive Controls

### Text Translation Actions

```mermaid
graph TB
    subgraph "Input Controls"
        DELETE["btn-delete-text<br/>@click=deleteText()<br/>Clears inputText"]
    end
    
    subgraph "Output Controls - Normal Mode"
        COPY["btn-copy-translated<br/>@click=copyText()<br/>Copies translatedText"]
        SUGGEST_ENTER["btn-action edit icon<br/>@click=suggestTranslation()<br/>Enters suggestion mode"]
    end
    
    subgraph "Output Controls - Suggestion Mode"
        CANCEL["btn-action btn-blue Cancel<br/>@click=closeSuggestTranslation()<br/>Exits suggestion mode"]
        SEND["btn-action btn-blue Send<br/>@click=sendSuggestion()<br/>:disabled=!canSendSuggestion<br/>Submits to /suggest"]
    end
    
    subgraph "State Changes"
        IS_SUGGESTING["data.isSuggesting<br/>boolean flag"]
        READONLY["textarea :readonly=<br/>suggestions && !isSuggesting"]
    end
    
    SUGGEST_ENTER -.sets true.-> IS_SUGGESTING
    CANCEL -.sets false.-> IS_SUGGESTING
    SEND -.sets false.-> IS_SUGGESTING
    
    IS_SUGGESTING -.controls.-> READONLY
    IS_SUGGESTING -.controls visibility.-> SUGGEST_ENTER
    IS_SUGGESTING -.controls visibility.-> CANCEL
    IS_SUGGESTING -.controls visibility.-> SEND
```

### Button Implementation Details

| Button | Method | Implementation | Side Effects |
|--------|--------|----------------|--------------|
| Delete Text | `deleteText()` | [libretranslate/templates/app.js.template:372-376]() | Clears `inputText`, `translatedText`, `output`; focuses input |
| Copy Text | `copyText()` | [libretranslate/templates/app.js.template:303-316]() | Selects textarea content, executes `document.execCommand("copy")`, temporarily changes button label |
| Suggest Translation | `suggestTranslation()` | [libretranslate/templates/app.js.template:317-325]() | Sets `isSuggesting = true`, saves current translation, focuses textarea |
| Close Suggestion | `closeSuggestTranslation()` | [libretranslate/templates/app.js.template:326-333]() | Sets `isSuggesting = false` |
| Send Suggestion | `sendSuggestion()` | [libretranslate/templates/app.js.template:334-371]() | POSTs to `/suggest` endpoint with `q`, `s`, `source`, `target` parameters |
| Swap Languages | `swapLangs()` | [libretranslate/templates/app.js.template:198-213]() | Validates target supports source, swaps languages, moves translatedText to inputText |

**Sources:** [libretranslate/templates/app.js.template:198-213](), [libretranslate/templates/app.js.template:303-376]()

## API Example Display

The code example section at [libretranslate/templates/index.html:298-320]() displays dynamically generated request/response examples.

### Code Display Components

```mermaid
graph LR
    WRAPPER[".code-row-wrapper<br/>v-if=translationType !== 'files'"]
    
    subgraph "Request Box"
        REQ_BOX[".code-box left"]
        REQ_LABEL["Request label"]
        REQ_CODE["pre.code > code.language-javascript<br/>v-html=$options.filters.highlight(requestCode)"]
    end
    
    subgraph "Response Box"
        RES_BOX[".code-box right"]
        RES_LABEL["Response label"]
        RES_CODE["pre.code > code.language-javascript<br/>v-html=$options.filters.highlight(output)"]
    end
    
    WRAPPER --> REQ_BOX
    WRAPPER --> RES_BOX
    
    REQ_BOX --> REQ_LABEL
    REQ_BOX --> REQ_CODE
    
    RES_BOX --> RES_LABEL
    RES_BOX --> RES_CODE
```

The `requestCode` computed property at [libretranslate/templates/app.js.template:133-148]() generates a JavaScript fetch example using current form values:

```javascript
const res = await fetch("/translate", {
    method: "POST",
    body: JSON.stringify({
        q: "<inputText>",
        source: "<sourceLang>",
        target: "<targetLang>",
        format: "text" | "html",
        alternatives: 3,
        api_key: "<apiKey>"
    }),
    headers: { "Content-Type": "application/json" }
});
```

The `output` data property is populated from the actual API response at [libretranslate/templates/app.js.template:281]() and formatted as JSON with 4-space indentation.

Both code blocks are syntax-highlighted using Prism.js via the `highlight` filter at [libretranslate/templates/app.js.template:187-189]().

**Sources:** [libretranslate/templates/index.html:298-320](), [libretranslate/templates/app.js.template:133-148](), [libretranslate/templates/app.js.template:183-189]()

## Theme Toggle System

The theme system provides light/dark mode switching via CSS custom properties and local storage persistence.

### Theme Implementation

```mermaid
graph TB
    USER["User clicks<br/>.change-theme button"]
    TOGGLE["toggleColorScheme()"]
    GET["getPreferredColorScheme()"]
    STORAGE["localStorage.getItem('scheme')"]
    SYSTEM["window.matchMedia<br/>'prefers-color-scheme: dark'"]
    APPLY["applyPreferredColorScheme(scheme)"]
    CSS["Manipulate CSS Rules<br/>rule.media.mediaText"]
    SAVE["savePreferredColorScheme(scheme)"]
    
    USER --> TOGGLE
    TOGGLE --> GET
    GET --> STORAGE
    GET --> SYSTEM
    STORAGE -.overrides.-> SYSTEM
    GET --> APPLY
    APPLY --> CSS
    CSS --> SAVE
    SAVE --> STORAGE
```

### Theme Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `getPreferredColorScheme()` | [libretranslate/templates/app.js.template:562-578]() | Reads `localStorage.getItem("scheme")` or system preference |
| `savePreferredColorScheme(scheme)` | [libretranslate/templates/app.js.template:582-595]() | Writes scheme to localStorage, removing if matches system |
| `toggleColorScheme()` | [libretranslate/templates/app.js.template:598-606]() | Toggles between "light" and "dark", calls apply |
| `applyPreferredColorScheme(scheme)` | [libretranslate/templates/app.js.template:609-636]() | Modifies CSS `@media (prefers-color-scheme)` rules by adding/removing media queries |

### CSS Custom Properties

The theme system uses CSS custom properties defined in [libretranslate/static/css/main.css:3-20]():

```css
:root {
  --pri-bg-color: #fff;
  --sec-bg-color: #f3f3f3;
  --code-bg-color: #fbfbfb;
  --border-color: #ccc;
  --fg-color: #000;
  --nav-fg-color: #fff;
  --accent-color: #1565c0;
}

@media (prefers-color-scheme: dark) {
  :root {
    --pri-bg-color: #111;
    --sec-bg-color: #222;
    --code-bg-color: #222;
    --border-color: #444;
    --fg-color: #fff;
  }
}
```

These variables are referenced throughout the stylesheet (e.g., `background-color: var(--pri-bg-color)`) to enable consistent theming.

**Sources:** [libretranslate/templates/app.js.template:562-639](), [libretranslate/static/css/main.css:3-45]()

## Loading and Error States

The Vue app manages three mutually exclusive states controlled by conditional rendering.

### State Rendering Logic

```mermaid
graph TB
    APP_ROOT["#app Vue instance"]
    
    LOADING_STATE["v-if='loading'<br/>data.loading = true"]
    SPINNER[".preloader-wrapper.active<br/>Materialize spinner"]
    
    ERROR_STATE["v-else-if='error'<br/>data.error = 'message'"]
    ERROR_CARD[".card.horizontal<br/>Warning icon + error message"]
    DISMISS["@click=dismissError()<br/>Sets error = ''"]
    
    MAIN_STATE["v-else<br/>Normal state"]
    ATTACK_BANNER["v-if=under_attack<br/>API key required notice"]
    TRANSLATION_UI["Translation interface"]
    
    APP_ROOT --> LOADING_STATE
    APP_ROOT --> ERROR_STATE
    APP_ROOT --> MAIN_STATE
    
    LOADING_STATE --> SPINNER
    ERROR_STATE --> ERROR_CARD
    ERROR_CARD --> DISMISS
    MAIN_STATE --> ATTACK_BANNER
    MAIN_STATE --> TRANSLATION_UI
```

### State Transitions

| Transition | Trigger | Location |
|------------|---------|----------|
| Loading → Error | API request failure | [libretranslate/templates/app.js.template:82-84](), [libretranslate/templates/app.js.template:87-95]() |
| Loading → Main | Successful language load | [libretranslate/templates/app.js.template:512]() |
| Main → Error | Translation failure | [libretranslate/templates/app.js.template:289-292](), [libretranslate/templates/app.js.template:360-362]() |
| Error → Main | User clicks dismiss | [libretranslate/templates/app.js.template:214-216]() |

The `dismissError()` method simply clears the error message, returning to the main state.

**Sources:** [libretranslate/templates/index.html:123-160](), [libretranslate/templates/app.js.template:214-216]()

## Input Validation and Character Limits

### Character Limit Display

The character limit is enforced via the `maxLength` attribute and displayed in a counter at [libretranslate/templates/index.html:226-228]():

```html
<div class="characters-limit-container" v-if="charactersLimit !== -1">
    <label>[[ inputText.length ]] / [[ charactersLimit ]]</label>
</div>
```

The `charactersLimit` value comes from the `/frontend/settings` endpoint and is stored in `data.charactersLimit` at [libretranslate/templates/app.js.template:63]().

### Auto-detect HTML Format

The `isHtml` computed property at [libretranslate/templates/app.js.template:152-154]() detects HTML content using the regex defined at [libretranslate/templates/app.js.template:4]():

```javascript
var htmlRegex = /<(.*)>.*?|<(.*)\/>/;
```

This determines whether to send `format: "html"` or `format: "text"` in translation requests at [libretranslate/templates/app.js.template:261]().

**Sources:** [libretranslate/templates/index.html:222-228](), [libretranslate/templates/app.js.template:4](), [libretranslate/templates/app.js.template:28](), [libretranslate/templates/app.js.template:63](), [libretranslate/templates/app.js.template:152-154]()

## Accessibility Features

The UI implements several accessibility features:

| Feature | Implementation | Location |
|---------|----------------|----------|
| Screen reader labels | `<label class="sr-only">` with `.sr-only` CSS | [libretranslate/templates/index.html:219-221](), [libretranslate/static/css/main.css:374-383]() |
| ARIA labels | `aria-label` on icon-only buttons | [libretranslate/templates/index.html:66](), [libretranslate/templates/index.html:205](), [libretranslate/templates/index.html:223]() |
| Semantic HTML | `<main>`, `<header>`, `<footer>`, `<nav>` | [libretranslate/templates/index.html:48-358]() |
| Language attribute | `<html lang="{{ current_locale }}">` | [libretranslate/templates/index.html:2]() |
| Keyboard navigation | Native `<button>` and `<a>` elements | Throughout template |
| Auto-direction | `dir="auto"` on textareas | [libretranslate/templates/index.html:222](), [libretranslate/templates/index.html:234]() |
| Focus management | `this.$refs.inputTextarea.focus()` | [libretranslate/templates/app.js.template:109](), [libretranslate/templates/app.js.template:323](), [libretranslate/templates/app.js.template:375]() |

The `.sr-only` class at [libretranslate/static/css/main.css:374-383]() positions elements off-screen while keeping them accessible to screen readers:

```css
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}
```

**Sources:** [libretranslate/templates/index.html:2](), [libretranslate/templates/index.html:219-234](), [libretranslate/static/css/main.css:374-383](), [libretranslate/templates/app.js.template:109](), [libretranslate/templates/app.js.template:323](), [libretranslate/templates/app.js.template:375]()

## Responsive Design

The UI adapts to different screen sizes using Materialize grid classes and custom media queries.

### Responsive Breakpoints

| Breakpoint | CSS Media Query | Affected Elements |
|------------|----------------|-------------------|
| Extra small | `(min-width: 280px)` | Shows `.btn-text` labels | 
| Small | `(max-width: 760px)` | Hides language labels, centers selects |
| Large | `(min-width: 993px)` | Hides mobile hamburger menu |

At [libretranslate/static/css/main.css:464-488]():

```css
@media (min-width: 280px) {
  .btn-text {
    display: inline;  /* Show button text labels */
  }
}

@media (max-width: 760px) {
  .language-select select {
    text-align: center;
    margin: auto;
  }
  .language-select:after {
    content: none;  /* Hide dropdown arrow */
  }
  .language-select span {
    display: none;  /* Hide "Translate from/into" labels */
  }
}

@media (min-width: 993px) {
  nav button.sidenav-trigger {
    display: none;  /* Hide mobile menu button */
  }
}
```

### Grid Layout

The Materialize grid system is used throughout with responsive column classes:

- Language selectors: `col s6` (50% width on small screens) at [libretranslate/templates/index.html:194](), [libretranslate/templates/index.html:204]()
- Translation areas: `col s12 m6` (100% on small, 50% on medium+) at [libretranslate/templates/index.html:218](), [libretranslate/templates/index.html:230]()
- Code examples: `col s12 m12 l6` (100% on small/medium, 50% on large) at [libretranslate/templates/index.html:305](), [libretranslate/templates/index.html:310]()

**Sources:** [libretranslate/templates/index.html:194-255](), [libretranslate/templates/index.html:305-314](), [libretranslate/static/css/main.css:464-488]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/static/css/main.css](libretranslate/static/css/main.css)
- [libretranslate/templates/app.js.template](libretranslate/templates/app.js.template)
- [libretranslate/templates/index.html](libretranslate/templates/index.html)

</details>



This page documents the browser-based frontend architecture of LibreTranslate, including the Vue.js application structure, state management, API communication patterns, and theming system. For information about the backend API endpoints that the frontend communicates with, see [API Reference](#2). For details on how internationalization strings are loaded and rendered in the UI, see [Internationalization](#5).

## Overview

The LibreTranslate frontend is a single-page application built with Vue.js 2 that provides an interactive translation interface. The architecture consists of a server-rendered HTML template containing a client-side Vue application that communicates with the backend REST API.

### Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Vue.js | 2.x | Reactive UI framework |
| Materialize CSS | 1.x | UI component library and grid system |
| Prism.js | - | Syntax highlighting for API code examples |
| XMLHttpRequest | Native | HTTP communication with backend |

The frontend follows a template-based architecture where [libretranslate/templates/index.html:1-370]() serves as the main HTML structure and [libretranslate/templates/app.js.template:1-641]() contains the Vue.js application logic rendered as a Jinja2 template.

**Sources:** [libretranslate/templates/index.html:1-370](), [libretranslate/templates/app.js.template:1-641]()

## Application Structure

```mermaid
graph TB
    IndexHTML["index.html<br/>Server-rendered template"]
    AppJsTemplate["app.js.template<br/>Jinja2 template"]
    AppJs["app.js<br/>Rendered JavaScript"]
    VueApp["Vue Instance<br/>new Vue()"]
    
    subgraph "External Dependencies"
        VueLib["vue@2.js"]
        MaterializeJS["materialize.min.js"]
        PrismJS["prism.min.js"]
    end
    
    subgraph "Stylesheets"
        MainCSS["main.css<br/>Custom styles + theming"]
        MaterializeCSS["materialize.min.css"]
        PrismCSS["prism.min.css"]
    end
    
    IndexHTML -->|"includes"| VueLib
    IndexHTML -->|"includes"| MaterializeJS
    IndexHTML -->|"includes"| PrismJS
    IndexHTML -->|"includes"| MaterializeCSS
    IndexHTML -->|"includes"| MainCSS
    
    AppJsTemplate -->|"Flask renders"| AppJs
    IndexHTML -->|"loads"| AppJs
    AppJs -->|"instantiates"| VueApp
    
    VueApp -->|"mounts to"| AppContainer["#app element"]
    IndexHTML -->|"contains"| AppContainer
```

**Sources:** [libretranslate/templates/index.html:16-42](), [libretranslate/templates/app.js.template:1-10]()

## Vue Application Initialization

The frontend initializes through a sequence of asynchronous operations that load configuration and language data before rendering the UI.

```mermaid
sequenceDiagram
    participant DOM
    participant Vue as "Vue Instance"
    participant Settings as "/frontend/settings"
    participant Languages as "/languages"
    participant UI as "User Interface"
    
    DOM->>Vue: DOMContentLoaded event
    Vue->>Vue: mounted() lifecycle hook
    Note over Vue: loading = true
    
    par Parallel Requests
        Vue->>Settings: XMLHttpRequest GET
        Vue->>Languages: XMLHttpRequest GET
    end
    
    Settings-->>Vue: settings response
    Note over Vue: Store: sourceLang, targetLang,<br/>charactersLimit, suggestions,<br/>supportedFilesFormat, etc.
    
    Languages-->>Vue: languages array
    Vue->>Vue: handleLangsResponse()
    Note over Vue: Process language data,<br/>add "Auto Detect" option
    
    Vue->>Vue: Check URL query params
    Note over Vue: Override settings from ?source=<br/>?target=, ?q= params
    
    Vue->>UI: loading = false
    UI->>UI: Render translation interface
```

The initialization sequence is defined in [libretranslate/templates/app.js.template:47-101]() within the `mounted` lifecycle hook. The `handleLangsResponse` function at [libretranslate/templates/app.js.template:473-513]() processes language data and handles initialization errors.

**Sources:** [libretranslate/templates/app.js.template:47-101](), [libretranslate/templates/app.js.template:473-513]()

## State Management

The Vue instance uses a centralized data object for state management without external state management libraries. All reactive state is defined in [libretranslate/templates/app.js.template:12-46]().

### Core State Properties

| Property | Type | Purpose | Initial Value |
|----------|------|---------|---------------|
| `BaseUrl` | String | API endpoint base URL | `window.location.protocol + "//" + window.location.host + "{{ url_prefix }}"` |
| `loading` | Boolean | Application initialization state | `true` |
| `error` | String | Error message display | `""` |
| `langs` | Array | Available language pairs | `[]` |
| `sourceLang` | String | Source language code | From settings |
| `targetLang` | String | Target language code | From settings |
| `inputText` | String | User input text | `""` |
| `translatedText` | String | Translation result | `""` |
| `loadingTranslation` | Boolean | Translation in progress | `false` |
| `apiKey` | String | User's API key | From localStorage |
| `translationType` | String | "text" or "files" mode | `"text"` |
| `inputFile` | File/Boolean | Uploaded file or false | `false` |
| `isSuggesting` | Boolean | Suggestion mode active | `false` |

### Computed Properties

The application uses computed properties defined in [libretranslate/templates/app.js.template:132-182]() for derived state:

- `requestCode` - Generates example API request code
- `supportedFilesFormatFormatted` - Formats file extensions as comma-separated string
- `isHtml` - Detects HTML content using `htmlRegex` pattern
- `canSendSuggestion` - Validates suggestion submission eligibility
- `sourceLangs` - Returns sorted source languages with "auto" first
- `targetLangs` - Returns valid target languages based on selected source
- `disableInput` - Disables input during under-attack mode without API key

**Sources:** [libretranslate/templates/app.js.template:12-46](), [libretranslate/templates/app.js.template:132-182]()

## Component Structure

The UI is structured as a single Vue instance with conditional rendering rather than separate components. The main sections are controlled by `v-if` directives in [libretranslate/templates/index.html:122-341]().

```mermaid
graph TB
    AppRoot["#app root element"]
    
    AppRoot --> LoadingState{"v-if='loading'"}
    AppRoot --> ErrorState{"v-else-if='error'"}
    AppRoot --> MainView{"v-else"}
    
    LoadingState --> Spinner["Preloader spinner"]
    
    ErrorState --> ErrorCard["Error card with dismiss"]
    
    MainView --> Header["Translation type buttons"]
    MainView --> Form["#translation-form"]
    MainView --> CodeExamples{"v-if='translationType !== files'"}
    
    Form --> LanguageSelectors["Source/Target language selects"]
    Form --> TextMode{"v-if='translationType === text'"}
    Form --> FileMode{"v-if='translationType === files'"}
    
    TextMode --> InputTextarea["#textarea1<br/>v-model='inputText'"]
    TextMode --> OutputTextarea["#textarea2<br/>v-model='translatedText'"]
    TextMode --> Actions["Suggestion and copy buttons"]
    
    FileMode --> FileDropzone["File upload dropzone"]
    FileMode --> TranslateBtn["Translate button"]
    
    CodeExamples --> RequestCode["Request code example"]
    CodeExamples --> ResponseCode["Response output"]
```

### Key UI Elements

| Element | Template Variable Binding | Purpose |
|---------|---------------------------|---------|
| `#textarea1` | `v-model="inputText"` | Source text input |
| `#textarea2` | `v-model="translatedText"` | Translation output or suggestion editing |
| `#sourceLangDropdown` | `v-model="sourceLang"`, `ref="sourceLangDropdown"` | Source language selector |
| `#targetLangDropdown` | `v-model="targetLang"`, `ref="targetLangDropdown"` | Target language selector |
| `.btn-switch-type` | `@click="switchType('text'/'files')"` | Translation mode toggle |

**Sources:** [libretranslate/templates/index.html:122-341](), [libretranslate/templates/index.html:192-293]()

## API Communication

All API communication uses `XMLHttpRequest` objects managed within Vue methods. The frontend does not use modern `fetch` API or axios, maintaining compatibility with older browsers.

### Translation Request Flow

```mermaid
sequenceDiagram
    participant User
    participant InputHandler as "handleInput()<br/>debounced"
    participant TransReq as "XMLHttpRequest"
    participant API as "/translate endpoint"
    participant State as "Vue State"
    
    User->>InputHandler: Types in textarea
    Note over InputHandler: Wait frontendTimeout (500ms)
    
    InputHandler->>InputHandler: Abort previous request
    InputHandler->>State: loadingTranslation = true
    
    InputHandler->>TransReq: Create new XMLHttpRequest
    Note over InputHandler: Build FormData:<br/>q, source, target,<br/>format, alternatives,<br/>api_key, secret
    
    TransReq->>API: POST /translate
    
    alt Success Response
        API-->>TransReq: JSON response
        TransReq->>State: translatedText = res.translatedText
        TransReq->>State: output = JSON.stringify(res)
        TransReq->>State: detectedLangText (if auto)
        TransReq->>State: loadingTranslation = false
    else Error Response
        API-->>TransReq: Error response
        TransReq->>State: error = e.message
        TransReq->>State: loadingTranslation = false
    end
```

The translation logic is implemented in [libretranslate/templates/app.js.template:227-302]() with the following characteristics:

- **Debouncing**: Uses `setTimeout` with configurable `frontendTimeout` (default 500ms) to prevent excessive API calls
- **Request Abortion**: Calls `abortPreviousTransRequest()` [libretranslate/templates/app.js.template:192-197]() to cancel in-flight requests
- **Auto-detection Display**: Updates `detectedLangText` when source is "auto" [libretranslate/templates/app.js.template:282-285]()
- **Format Detection**: Automatically detects HTML using `htmlRegex` [libretranslate/templates/app.js.template:4]() pattern

**Sources:** [libretranslate/templates/app.js.template:227-302](), [libretranslate/templates/app.js.template:192-197](), [libretranslate/templates/app.js.template:4]()

### File Translation Flow

File translation follows a different pattern without debouncing since it's user-initiated via button click.

```mermaid
sequenceDiagram
    participant User
    participant FileInput as "handleInputFile()"
    participant TransBtn as "translateFile()"
    participant XHR as "XMLHttpRequest"
    participant API as "/translate_file"
    participant State as "Vue State"
    
    User->>FileInput: Selects file
    FileInput->>State: inputFile = File object
    
    User->>TransBtn: Clicks translate button
    TransBtn->>State: loadingFileTranslation = true
    
    TransBtn->>XHR: Create XMLHttpRequest
    Note over TransBtn: Build FormData:<br/>file, source, target,<br/>api_key, secret
    
    XHR->>API: POST /translate_file
    
    alt Success
        API-->>XHR: JSON {translatedFileUrl}
        XHR->>State: translatedFileUrl = res.translatedFileUrl
        XHR->>XHR: Auto-download via <a> element
        XHR->>XHR: Show notification
        XHR->>State: loadingFileTranslation = false
    else Error
        API-->>XHR: Error response
        XHR->>State: error = res.error
        XHR->>State: loadingFileTranslation = false
        XHR->>State: inputFile = false
    end
```

The file translation is implemented in [libretranslate/templates/app.js.template:398-464]() with automatic download triggering and notification support via the Notifications API.

**Sources:** [libretranslate/templates/app.js.template:398-464](), [libretranslate/templates/app.js.template:380-388]()

### Suggestion System

The suggestion workflow allows users to propose improved translations via the `/suggest` endpoint.

```mermaid
stateDiagram-v2
    [*] --> ViewingTranslation
    ViewingTranslation --> SuggestionMode: Click edit button<br/>suggestTranslation()
    
    SuggestionMode --> ViewingTranslation: Click cancel<br/>closeSuggestTranslation()
    SuggestionMode --> SendingSuggestion: Click send<br/>sendSuggestion()
    
    SendingSuggestion --> ViewingTranslation: Success response
    SendingSuggestion --> ShowError: Error response
    ShowError --> ViewingTranslation: Dismiss error
    
    note right of SuggestionMode
        isSuggesting = true
        textarea becomes editable
        savedTranslatedText stored
    end note
```

Key methods:
- `suggestTranslation()` [libretranslate/templates/app.js.template:317-325]() - Enables edit mode
- `sendSuggestion()` [libretranslate/templates/app.js.template:334-371]() - Posts to `/suggest` endpoint
- `closeSuggestTranslation()` [libretranslate/templates/app.js.template:326-333]() - Exits edit mode

**Sources:** [libretranslate/templates/app.js.template:317-371]()

## Theming System

The frontend implements a CSS custom property-based theming system with light/dark mode support via media queries and manual overrides.

### CSS Variable Architecture

The theme system defines color variables in [libretranslate/static/css/main.css:3-45]():

```
:root (light mode):
--pri-bg-color: #fff
--sec-bg-color: #f3f3f3
--code-bg-color: #fbfbfb
--border-color: #ccc
--fg-color: #000
--nav-fg-color: #fff
--accent-color: #1565c0

@media (prefers-color-scheme: dark):
--pri-bg-color: #111
--sec-bg-color: #222
--code-bg-color: #222
--border-color: #444
--fg-color: #fff
```

These variables are applied throughout the stylesheet to ensure consistent theming across all UI elements.

### Theme Toggle Implementation

```mermaid
graph TB
    UserClick["User clicks theme toggle button"]
    GetScheme["getPreferredColorScheme()<br/>Read from localStorage or system"]
    ToggleScheme["toggleColorScheme()<br/>Invert current scheme"]
    ApplyScheme["applyPreferredColorScheme()<br/>Manipulate CSS media rules"]
    SaveScheme["savePreferredColorScheme()<br/>Write to localStorage"]
    
    UserClick --> GetScheme
    GetScheme --> ToggleScheme
    ToggleScheme --> ApplyScheme
    ApplyScheme --> SaveScheme
    
    subgraph "CSS Media Rule Manipulation"
        ApplyScheme --> Traverse["Traverse document.styleSheets"]
        Traverse --> FindRules["Find prefers-color-scheme rules"]
        FindRules --> ModifyMedia["Modify rule.media.mediaText"]
    end
```

The theme system is implemented in [libretranslate/templates/app.js.template:562-638]() with the following functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `getPreferredColorScheme()` | Determines current scheme from localStorage or system preference | [562-578]() |
| `savePreferredColorScheme(scheme)` | Persists user preference to localStorage | [582-595]() |
| `toggleColorScheme()` | Inverts current scheme | [598-606]() |
| `applyPreferredColorScheme(scheme)` | Manipulates CSS media queries to apply theme | [609-636]() |

The theme is applied on page load at [libretranslate/templates/app.js.template:638]().

**Sources:** [libretranslate/static/css/main.css:3-45](), [libretranslate/templates/app.js.template:562-638]()

## Internationalization Integration

The frontend integrates with the Flask-Babel backend internationalization system through Jinja2 template helpers.

### Template Translation Functions

The HTML template uses several Jinja2 functions for translating strings:

| Function | Usage | Output Context | Example |
|----------|-------|----------------|---------|
| `_h()` | HTML-safe translation | HTML content | `{{ _h("Free and Open Source") }}` |
| `_e()` | JavaScript-escaped translation | JavaScript strings | `{{ _e("Copy text") }}` |
| `_()`  | Standard gettext | Server-side rendering | Used in messages |

These functions are defined by the Flask-Babel integration and ensure proper escaping for different contexts. The `_e()` function is particularly important for strings embedded in JavaScript at [libretranslate/templates/app.js.template:32]() and throughout the file.

### Locale Detection and Switching

The locale switching UI is implemented in [libretranslate/templates/index.html:68-117]() with:

- A language selector dropdown populated from `available_locales` 
- `changeLocale()` function that uses `localeLinks` object for navigation
- Query parameter support (`?lang=XX`) for locale selection

The backend renders locale links as alternate `<link rel="alternate" hreflang="...">` tags at [libretranslate/templates/index.html:6-7]() for SEO.

**Sources:** [libretranslate/templates/index.html:6-7](), [libretranslate/templates/index.html:68-117](), [libretranslate/templates/app.js.template:32]()

## URL State Management

The application maintains URL query parameters to enable shareable translation links and preserve state across page reloads.

### Query Parameter Sync

```mermaid
graph LR
    UserInput["User changes:<br/>source/target/text"]
    HandleInput["handleInput() method"]
    UpdateQuery["updateQueryParam()<br/>function"]
    URLState["URL: ?source=XX<br/>&target=YY&q=text"]
    PageLoad["Page load"]
    GetQuery["getQueryParam()<br/>function"]
    RestoreState["Restore Vue state"]
    
    UserInput --> HandleInput
    HandleInput --> UpdateQuery
    UpdateQuery --> URLState
    
    URLState --> PageLoad
    PageLoad --> GetQuery
    GetQuery --> RestoreState
```

Implementation details:

- `getQueryParam(key)` [libretranslate/templates/app.js.template:217-220]() - Reads URLSearchParams
- `updateQueryParam(key, value)` [libretranslate/templates/app.js.template:221-226]() - Updates URL via `history.pushState`
- Query restoration occurs in `handleLangsResponse()` [libretranslate/templates/app.js.template:491-507]()

Supported parameters:
- `source` - Source language code
- `target` - Target language code  
- `q` - Input text to translate
- `lang` - UI locale selection

**Sources:** [libretranslate/templates/app.js.template:217-226](), [libretranslate/templates/app.js.template:491-507]()

## Textarea Auto-Sizing

The input and output textareas dynamically adjust their height based on content to improve usability for longer texts.

The auto-sizing logic is implemented in the `updated()` lifecycle hook at [libretranslate/templates/app.js.template:102-131]():

1. Skip if in suggestion mode (`isSuggesting`)
2. Reset height to 1px to get accurate `scrollHeight`
3. Calculate new height: `Math.max(inputTextareaHeight, scrollHeight + 32)`
4. Apply synchronized height to both input and output textareas

Initial height is controlled by `inputTextareaHeight` state property set to 250px.

**Sources:** [libretranslate/templates/app.js.template:102-131](), [libretranslate/templates/app.js.template:24]()

## API Key Management

The frontend supports optional API key authentication with localStorage persistence.

```mermaid
graph TB
    LocalStorage["localStorage.getItem('api_key')"]
    VueState["Vue data.apiKey"]
    SetKeyBtn["Click 'Set API Key' button"]
    Prompt["window.prompt() dialog"]
    SaveKey["localStorage.setItem('api_key')"]
    APIRequest["Include in FormData<br/>for API requests"]
    
    LocalStorage -->|"On mount"| VueState
    SetKeyBtn --> Prompt
    Prompt --> SaveKey
    SaveKey --> VueState
    VueState --> APIRequest
```

Key management implementation:

- Initial load from localStorage at [libretranslate/templates/app.js.template:20]()
- `setApiKey()` function at [libretranslate/templates/app.js.template:549-559]() handles prompting and storage
- API key button rendered conditionally if `api_keys` setting enabled [libretranslate/templates/index.html:65-67]()
- Included in all API requests as `api_key` FormData field

Under "under-attack mode", the UI disables input for users without API keys via the `disableInput` computed property [libretranslate/templates/app.js.template:179-181]().

**Sources:** [libretranslate/templates/app.js.template:20](), [libretranslate/templates/app.js.template:549-559](), [libretranslate/templates/index.html:65-67]()

## Security Features

### Secret Parameter

The frontend supports a `secret` parameter for API authentication in restricted environments. The secret is obfuscated in the rendered JavaScript:

- Server renders `api_secret` (base64 encoded) in template at [libretranslate/templates/app.js.template:45]()
- Obfuscated assignment at [libretranslate/templates/app.js.template:100]()
- Decoded with `atob()` when included in requests [libretranslate/templates/app.js.template:264]()

This provides basic protection against casual inspection but is not cryptographically secure.

### Trademark Validation

The frontend includes client-side validation to detect potential trademark violations:

```javascript
if (hostname.indexOf("libretranslate.") === 0 && !hostname.endsWith(".com")){
    self.error = "This website might be in violation of our trademark guidelines...";
}
```

Located at [libretranslate/templates/app.js.template:76-78](), this warns users about potentially unauthorized instances.

### Refresh Mechanism

To mitigate certain attack vectors, the application implements a single-refresh mechanism:

- `refreshOnce()` function at [libretranslate/templates/app.js.template:389-397]()
- Stores last refresh timestamp in localStorage
- Triggers automatic reload only once per minute
- Called on certain 400 errors [libretranslate/templates/app.js.template:271-273]()

**Sources:** [libretranslate/templates/app.js.template:45](), [libretranslate/templates/app.js.template:100](), [libretranslate/templates/app.js.template:264](), [libretranslate/templates/app.js.template:76-78](), [libretranslate/templates/app.js.template:389-397]()

## Code Example Generation

The frontend dynamically generates API request/response examples displayed below the translation interface.

### Request Code Generation

The `requestCode` computed property at [libretranslate/templates/app.js.template:133-148]() generates JavaScript fetch example code:

```javascript
requestCode: function(){
    return ['const res = await fetch("' + this.BaseUrl + '/translate", {',
        '	method: "POST",',
        '	body: JSON.stringify({',
        '		q: ' + this.$options.filters.escape(this.inputText) + ',',
        ...
    ].join("\n");
}
```

The code is syntax-highlighted using Prism.js via the `highlight` filter [libretranslate/templates/app.js.template:187-189]().

### Response Output

The actual API response is stored in the `output` state property and displayed in the response panel:

- Set when translation succeeds at [libretranslate/templates/app.js.template:281]()
- Formatted with `JSON.stringify(res, null, 4)` for readability
- Rendered in `<code>` element at [libretranslate/templates/index.html:312]()

Both panels are conditionally hidden during file translation mode at [libretranslate/templates/index.html:299]().

**Sources:** [libretranslate/templates/app.js.template:133-148](), [libretranslate/templates/app.js.template:187-189](), [libretranslate/templates/app.js.template:281](), [libretranslate/templates/index.html:299-320]()

## Materialize CSS Integration

The frontend uses Materialize CSS framework for UI components, particularly form controls and navigation.

### Component Initialization

Materialize components require JavaScript initialization, handled in the `updated()` lifecycle hook:

```javascript
M.FormSelect.init(this.$refs.sourceLangDropdown);
M.FormSelect.init(this.$refs.targetLangDropdown);
```

Located at [libretranslate/templates/app.js.template:105-106](), these calls initialize the styled `<select>` elements.

The sidenav (mobile menu) is initialized on DOM ready at [libretranslate/templates/app.js.template:5-7]():

```javascript
var sidenavElems = document.querySelectorAll('.sidenav');
var sidenavInstances = M.Sidenav.init(sidenavElems);
```

### Toast Notifications

Materialize toasts display success messages, particularly for suggestion submissions:

```javascript
M.toast({html: {{ _e("Thanks for your correction...") }} })
```

Used at [libretranslate/templates/app.js.template:354]() in the suggestion success handler.

**Sources:** [libretranslate/templates/app.js.template:105-106](), [libretranslate/templates/app.js.template:5-7](), [libretranslate/templates/app.js.template:354]()

## Browser Notification API

The application uses the Notifications API to alert users when file translations complete, particularly useful for long-running operations.

Implementation in [libretranslate/templates/app.js.template:519-524]():

```javascript
function handleNotification(title, body) {
  new Notification(title, {
      body,
      tag: 'libretranslate'
  });
}
```

Usage:
- Permission requested during file upload at [libretranslate/templates/app.js.template:463]()
- Success notification at [libretranslate/templates/app.js.template:434]()
- Error notification at [libretranslate/templates/app.js.template:443]() and [libretranslate/templates/app.js.template:450]()

**Sources:** [libretranslate/templates/app.js.template:519-524](), [libretranslate/templates/app.js.template:434](), [libretranslate/templates/app.js.template:443](), [libretranslate/templates/app.js.template:450](), [libretranslate/templates/app.js.template:463]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/locales.py](libretranslate/locales.py)
- [libretranslate/locales/de/LC_MESSAGES/messages.po](libretranslate/locales/de/LC_MESSAGES/messages.po)
- [libretranslate/locales/fr/LC_MESSAGES/messages.po](libretranslate/locales/fr/LC_MESSAGES/messages.po)
- [libretranslate/locales/it/LC_MESSAGES/messages.po](libretranslate/locales/it/LC_MESSAGES/messages.po)
- [libretranslate/locales/zh/LC_MESSAGES/messages.po](libretranslate/locales/zh/LC_MESSAGES/messages.po)

</details>



This page documents the internationalization (i18n) system of LibreTranslate, explaining how the application is designed to support multiple languages in its user interface. The i18n system allows the application to display text in the user's preferred language, making it accessible to a wider audience.

## Overview

LibreTranslate uses Flask-Babel for internationalization, providing a framework for translating text in both the web interface and API responses. The system supports multiple languages through translation files organized in a hierarchical directory structure.

```mermaid
graph TD
    subgraph "I18n System Architecture"
        SourceCode["Application Source Code"] -->|"Extracts strings via"| Babel["Flask-Babel"]
        Babel -->|"Creates/Updates"| POT["messages.pot Template"]
        POT -->|"Base for"| PO["Language .po Files"]
        PO -->|"Compiled to"| MO["messages.mo Files"]
        Babel -->|"Loads"| MO
        
        GetText["gettext Functions"] -->|"Uses"| Babel
        GetText -->|"Used in"| Templates["HTML Templates"]
        GetText -->|"Used in"| Python["Python Code"]
        GetText -->|"Used in"| JavaScript["JavaScript"]
    end
```

Sources: [libretranslate/locales.py](), [libretranslate/locales/messages.pot]()

## Translation File Structure

Translations are stored in `.po` files organized by language code in the `libretranslate/locales` directory. Each supported language has its own subdirectory containing translated messages and metadata.

```mermaid
graph TD
    subgraph "Translation Files Structure"
        Locales["libretranslate/locales/"] --> POT["messages.pot (Template File)"]
        Locales --> LangFolders["Language Folders"]
        
        LangFolders --> FR["fr/"]
        LangFolders --> DE["de/"]
        LangFolders --> IT["it/"]
        LangFolders --> UK["uk/"]
        LangFolders --> OtherLangs["Other Languages..."]
        
        FR --> FRMeta["meta.json (Language Metadata)"]
        FR --> FRLC["LC_MESSAGES/"]
        FRLC --> FRPO["messages.po (French Translations)"]
        
        DE --> DEMeta["meta.json"]
        DE --> DELC["LC_MESSAGES/"]
        DELC --> DEPO["messages.po (German Translations)"]
        
        UK --> UKMeta["meta.json"]
    end
```

Sources: [libretranslate/locales/fr/LC_MESSAGES/messages.po](), [libretranslate/locales/de/LC_MESSAGES/messages.po](), [libretranslate/locales/uk/meta.json]()

### Translation Template

The `messages.pot` file serves as a template containing all translatable strings extracted from the codebase. This file is used as the basis for creating language-specific translation files.

Each entry in the template follows this format:

```
#: path/to/file.py:line_number
msgid "Original text"
msgstr ""
```

Sources: [libretranslate/locales/messages.pot]()

### Language-Specific Translation Files

Each language has its own `.po` file that follows the same structure as the template but includes translated text in the `msgstr` field:

```
#: path/to/file.py:line_number
msgid "Original text"
msgstr "Translated text"
```

For example, in the French translation file:

```
#: libretranslate/app.py:180
msgid "Auto Detect"
msgstr "Détection automatique"
```

Sources: [libretranslate/locales/fr/LC_MESSAGES/messages.po:28-30]()

### Language Metadata

Each language directory contains a `meta.json` file with metadata about the language:

```json
{
    "name": "Ukrainian",
    "reviewed": true
}
```

The `reviewed` flag indicates whether the translations have been reviewed for quality and completeness.

Sources: [libretranslate/locales/uk/meta.json]()

## Core i18n Components

The internationalization system is built around several key components that work together to provide multilingual support.

```mermaid
graph TD
    subgraph "I18n System Components"
        FB["Flask-Babel"] -->|"Provides"| GT["gettext / _"]
        FB -->|"Provides"| LGT["lazy_gettext / _lazy"]
        
        GT -->|"Used for"| ImmediateT["Immediate Translation"]
        LGT -->|"Used for"| DelayedT["Delayed Translation"]
        
        LT["libretranslate/locales.py"] -->|"Defines"| GTE["gettext_escaped / _e"]
        LT -->|"Defines"| GTH["gettext_html / _h"]
        LT -->|"Defines"| SwagEval["swag_eval()"]
        
        GTE -->|"For"| JSText["JavaScript Strings"]
        GTH -->|"For"| HTMLText["HTML Content"]
        SwagEval -->|"For"| APIDoc["API Documentation"]
        
        LT -->|"Provides"| AvailLocales["get_available_locales()"]
        LT -->|"Provides"| LocaleCodes["get_available_locale_codes()"]
        LT -->|"Provides"| AltLinks["get_alternate_locale_links()"]
    end
```

Sources: [libretranslate/locales.py:5-7](), [libretranslate/locales.py:57-75]()

### Translation Functions

The system provides several specialized translation functions:

1. **Basic translation**: Using Flask-Babel's `gettext` (aliased as `_`)
   ```python
   from flask_babel import gettext as _
   message = _("Hello world!")
   ```

2. **Lazy translation**: Using `lazy_gettext` (aliased as `_lazy`) for strings that should be translated at rendering time
   ```python
   from flask_babel import lazy_gettext as _lazy
   title = _lazy("Settings")
   ```

3. **HTML-safe translation**: Using `gettext_html` for translating text that will be rendered as HTML
   ```python
   from libretranslate.locales import gettext_html as _h
   html = _h("Visit <a href='%(url)s'>our site</a>", url="https://example.com")
   ```

4. **JavaScript-safe translation**: Using `gettext_escaped` for JavaScript strings
   ```python
   from libretranslate.locales import gettext_escaped as _e
   js_string = _e("Error: %(message)s", message="File not found")
   ```

Sources: [libretranslate/locales.py:57-75]()

### Locale Management

The `locales.py` module provides functions for working with available locales:

1. `get_available_locales()`: Returns a list of available locales with their metadata
2. `get_available_locale_codes()`: Returns just the language codes
3. `get_alternate_locale_links()`: Generates alternate links for different languages

These functions enable the system to:
- Display a language selector in the UI
- Set the correct language based on user preferences
- Generate language-specific links for SEO

Sources: [libretranslate/locales.py:10-55]()

## Translation Workflow

The diagram below illustrates the workflow for creating and updating translations:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Code as "Source Code"
    participant Babel as "pybabel (CLI)"
    participant POT as "messages.pot"
    participant PO as "Language .po Files"
    participant App as "LibreTranslate App"
    participant User as "End User"
    
    Dev->>Code: Add text with gettext markers
    Dev->>Babel: Extract strings (pybabel extract)
    Babel->>POT: Update template file
    
    alt New language
        Dev->>Babel: Initialize language (pybabel init)
        Babel->>PO: Create new .po file
    else Update existing language
        Dev->>Babel: Update translations (pybabel update)
        Babel->>PO: Update existing .po files
    end
    
    Dev->>PO: Translate strings in .po files
    Dev->>Babel: Compile translations (pybabel compile)
    Babel->>App: Generate .mo files
    
    User->>App: Access with language preference
    App->>PO: Load appropriate translations
    App->>User: Display localized interface
```

Sources: [libretranslate/locales/messages.pot](), [libretranslate/locales/fr/LC_MESSAGES/messages.po]()

## Implementation in the User Interface

The internationalization system is integrated throughout the user interface, allowing users to view the application in their preferred language.

### Language Selection

The UI provides a language selector that allows users to change the interface language. This is implemented through a dropdown menu in the navigation bar.

Sources: [libretranslate/templates/index.html:75]()

### Interface Components

All user-facing text in the interface is wrapped with translation functions, including:
- Navigation menu items
- Form labels and buttons
- Error messages
- API documentation
- Tooltips and helpers

For example, the "Translate" button text is wrapped with a translation function:

```html
<button>{{ _("Translate") }}</button>
```

Sources: [libretranslate/templates/index.html:277]()

## API Response Internationalization

The API responses can also be internationalized, allowing error messages and other text to be returned in the user's preferred language.

```mermaid
graph TD
    subgraph "API Response Internationalization"
        Request["API Request"] -->|"Includes Accept-Language header"| APIServer["API Server"]
        APIServer -->|"Uses"| FlaskBabel["Flask-Babel"]
        FlaskBabel -->|"Detects"| UserLocale["User's Locale"]
        APIServer -->|"Generates"| Response["API Response"]
        LazyGettext["lazy_gettext"] -->|"Translates"| ErrorMessages["Error Messages"]
        SwagEval["swag_eval()"] -->|"Translates"| SwaggerDocs["Swagger Documentation"]
        ErrorMessages --> Response
    end
```

Sources: [libretranslate/locales.py:77-94]()

### Error Messages

Error messages returned by the API are internationalized using the translation functions:

```python
return {"error": _("Invalid API key")}, 403
```

Sources: [libretranslate/app.py:298]()

### API Documentation

The Swagger API documentation is also internationalized using the `swag_eval` function, which traverses the Swagger specification structure and translates all relevant fields:

```python
from libretranslate.locales import lazy_swag

@app.route("/swagger")
def swagger():
    swag = {...}  # Swagger specification
    return lazy_swag(swag)  # Translates the API documentation
```

Sources: [libretranslate/locales.py:77-94]()

## Adding a New Language

To add a new language to LibreTranslate, follow these steps:

1. Create a new directory under `libretranslate/locales/` with the language code (e.g., `es` for Spanish)
2. Create a `meta.json` file with the language name and review status
3. Initialize the translation file using pybabel
4. Translate the strings in the generated `.po` file
5. Compile the translations

### Language Metadata File Example

```json
{
    "name": "Spanish",
    "reviewed": false
}
```

## Technical Details

### Supported Languages

LibreTranslate's UI can be translated into any language, regardless of the languages supported by the translation engine itself. The available interface languages are determined by the presence of translation files in the `locales` directory.

### Environment Configuration

The environment variable `LT_LOCALE_LINK_TEMPLATE` can be used to specify a template for generating alternate language links, which is useful for SEO purposes.

Sources: [libretranslate/locales.py:42-55]()

## Conclusion

The internationalization system in LibreTranslate provides a comprehensive solution for supporting multiple languages in both the user interface and API responses. By using Flask-Babel and standard gettext tools, the system allows for easy addition and maintenance of translations, making the application accessible to users around the world.

---

# Page: Architecture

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

# Page: Application Core

# Application Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)
- [main.py](main.py)
- [scripts/entrypoint.sh](scripts/entrypoint.sh)
- [scripts/healthcheck.py](scripts/healthcheck.py)
- [scripts/print_args_env.py](scripts/print_args_env.py)

</details>



This document describes the central Flask application implementation, initialization sequence, request processing pipeline, and configuration system that forms the core of LibreTranslate. This covers the application factory pattern, middleware stack, entry points, and the fundamental request/response flow.

For details about specific API endpoints and their functionality, see [API Reference](#2). For translation engine integration, see [Translation Engine Integration](#6.2). For security and access control mechanisms, see [Security and Access Control](#6.5).

## Entry Points and Application Lifecycle

LibreTranslate can be started through multiple entry points depending on the deployment environment:

```mermaid
graph TB
    subgraph "Entry Points"
        MainPy["main.py<br/>Direct Python execution"]
        LibreTranslateMain["libretranslate/main.py<br/>CLI with argparse"]
        WSGI["wsgi.app()<br/>WSGI servers"]
        EntrypointSh["scripts/entrypoint.sh<br/>Docker containers"]
    end
    
    subgraph "Server Selection"
        Debug["Werkzeug dev server<br/>run_simple()"]
        Waitress["Waitress server<br/>Production"]
        Gunicorn["Gunicorn<br/>Multi-worker"]
    end
    
    subgraph "Application Factory"
        GetArgs["get_args()<br/>Parse CLI + ENV"]
        CreateApp["create_app(args)<br/>Flask factory"]
        Dispatcher["DispatcherMiddleware<br/>URL prefix support"]
    end
    
    MainPy --> LibreTranslateMain
    LibreTranslateMain --> GetArgs
    WSGI --> GetArgs
    EntrypointSh --> Gunicorn
    
    GetArgs --> CreateApp
    CreateApp --> Dispatcher
    
    Dispatcher --> Debug
    Dispatcher --> Waitress
    Gunicorn --> CreateApp
    
    style CreateApp fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources**: [main.py:1-5](), [libretranslate/main.py:254-301](), [scripts/entrypoint.sh:1-57]()

### Direct Python Execution

The simplest entry point is [main.py:1-5](), which imports and calls the main function from `libretranslate.main`. The [libretranslate/main.py:262-297]() function orchestrates:

1. **Argument Parsing**: [libretranslate/main.py:254-259]() calls `get_parser()` and parses CLI arguments
2. **URL Prefix Handling**: [libretranslate/main.py:265-274]() wraps the app in `DispatcherMiddleware` if a URL prefix is configured
3. **Server Selection**: [libretranslate/main.py:276-297]() chooses between development server (`run_simple`) or production server (`waitress.serve`)

### Docker Container Execution

In Docker deployments, [scripts/entrypoint.sh:1-57]() manages the startup sequence:

- **Pre-boot Power Cycle**: [scripts/entrypoint.sh:16-20]() runs a power cycle if `LT_POWERCYCLE=1` to pre-load models
- **Environment Export**: [scripts/entrypoint.sh:24]() converts CLI arguments to environment variables
- **Prometheus Setup**: [scripts/entrypoint.sh:44-49]() initializes the multiprocess metrics directory
- **Gunicorn Launch**: [scripts/entrypoint.sh:56]() starts Gunicorn with the WSGI application

The healthcheck mechanism in [scripts/healthcheck.py:1-16]() polls the `/health` endpoint, exempting startup via the `/tmp/booting.flag` file.

## Application Factory Pattern

LibreTranslate uses the Flask application factory pattern implemented in the `create_app` function:

```mermaid
graph TB
    Args["args object<br/>Configuration parameters"]
    
    subgraph "create_app(args)"
        Boot["boot(args)<br/>libretranslate.init"]
        LoadLangs["load_languages()<br/>From argostranslate"]
        Blueprint["Blueprint('Main app')<br/>Route container"]
        
        subgraph "Subsystem Initialization"
            Storage["storage.setup(shared_storage)"]
            Cache["cache.setup(translation_cache)"]
            FileCleanup["remove_translated_files.setup(upload_dir)"]
            Scheduler["scheduler.setup(args)<br/>APScheduler"]
            Flood["flood.setup(args)<br/>IP banning"]
            Secret["secret.setup(args)<br/>Secret management"]
            Metrics["Prometheus metrics<br/>If enabled"]
        end
        
        subgraph "Request Pipeline"
            Limiter["Flask-Limiter or no_limiter<br/>Rate limiting"]
            AccessCheck["@access_check decorator<br/>Auth + IP check"]
            ErrorHandlers["Error handlers<br/>400/403/429/500"]
            CORS["@bp.after_request<br/>CORS headers"]
        end
        
        subgraph "Route Registration"
            Routes["Route handlers<br/>/translate, /languages, etc."]
        end
        
        FlaskApp["app = Flask(__name__)<br/>Return configured app"]
    end
    
    Args --> Boot
    Boot --> LoadLangs
    LoadLangs --> Blueprint
    Blueprint --> Storage
    Storage --> Cache
    Cache --> FileCleanup
    FileCleanup --> Scheduler
    Scheduler --> Flood
    Flood --> Secret
    Secret --> Metrics
    Metrics --> Limiter
    Limiter --> AccessCheck
    AccessCheck --> ErrorHandlers
    ErrorHandlers --> CORS
    CORS --> Routes
    Routes --> FlaskApp
    
    style Boot fill:#fff3e0,stroke:#333,stroke-width:2px
    style AccessCheck fill:#ffebee,stroke:#333,stroke-width:2px
```

**Sources**: [libretranslate/app.py:194-1698]()

The `create_app` function at [libretranslate/app.py:194]() accepts an `args` object containing all configuration and follows a strict initialization order:

| Initialization Step | Line Reference | Purpose |
|---------------------|----------------|---------|
| `boot()` | [libretranslate/app.py:195-197]() | Load/update language models from argostranslate |
| `load_languages()` | [libretranslate/app.py:199-214]() | Initialize available languages and translation pairs |
| `Blueprint` creation | [libretranslate/app.py:204]() | Create Flask Blueprint for route organization |
| `storage.setup()` | [libretranslate/app.py:206]() | Initialize shared storage for multi-process communication |
| `cache.setup()` | [libretranslate/app.py:207]() | Configure translation caching system |
| `remove_translated_files.setup()` | [libretranslate/app.py:209-210]() | Schedule cleanup of temporary uploaded files |
| Frontend language resolution | [libretranslate/app.py:216-250]() | Map user-defined frontend languages to argos objects |
| API keys database | [libretranslate/app.py:257-263]() | Initialize `Database` or `RemoteDatabase` |
| Rate limiter | [libretranslate/app.py:264-295]() | Configure `Flask-Limiter` with custom cost calculation |
| Scheduler | [libretranslate/app.py:297-299]() | Start APScheduler (except under Gunicorn) |
| Flood protection | [libretranslate/app.py:301]() | Initialize IP ban system |
| Secret management | [libretranslate/app.py:302]() | Setup API secret rotation |
| Prometheus metrics | [libretranslate/app.py:304-331]() | Configure multiprocess metrics collection |

## Initialization Sequence

The initialization sequence ensures all dependencies are resolved before the application begins serving requests:

```mermaid
sequenceDiagram
    participant Main as main()
    participant GetArgs as get_args()
    participant CreateApp as create_app(args)
    participant Boot as boot()
    participant LoadLangs as load_languages()
    participant Subsystems as Subsystems
    participant Blueprint as Blueprint
    participant Flask as Flask App
    
    Main->>GetArgs: Parse CLI/ENV
    GetArgs-->>Main: args object
    Main->>CreateApp: create_app(args)
    
    CreateApp->>Boot: boot(load_only, update_models)
    Boot-->>CreateApp: Models loaded/updated
    
    CreateApp->>LoadLangs: load_languages()
    LoadLangs-->>CreateApp: languages list
    
    CreateApp->>CreateApp: Build language_pairs dict
    CreateApp->>CreateApp: Resolve frontend languages
    
    CreateApp->>Subsystems: storage.setup()
    CreateApp->>Subsystems: cache.setup()
    CreateApp->>Subsystems: remove_translated_files.setup()
    CreateApp->>Subsystems: Initialize API keys DB
    CreateApp->>Subsystems: Configure rate limiter
    CreateApp->>Subsystems: scheduler.setup()
    CreateApp->>Subsystems: flood.setup()
    CreateApp->>Subsystems: secret.setup()
    CreateApp->>Subsystems: Setup Prometheus metrics
    
    CreateApp->>Blueprint: Define @access_check decorator
    CreateApp->>Blueprint: Register error handlers
    CreateApp->>Blueprint: Register routes
    CreateApp->>Blueprint: Add CORS middleware
    
    CreateApp->>Flask: Create Flask app
    CreateApp->>Flask: Register Blueprint
    CreateApp->>Flask: Setup Babel i18n
    CreateApp->>Flask: Configure Swagger UI
    
    Flask-->>CreateApp: Configured app
    CreateApp-->>Main: app
    Main->>Flask: Start server (Waitress/Gunicorn)
```

**Sources**: [libretranslate/app.py:194-1698](), [libretranslate/main.py:262-297]()

### Language Loading and Pair Construction

After model initialization via `boot()`, the application loads available languages and constructs translation pairs:

```python
# Simplified from app.py:211-214
languages = load_languages()
language_pairs = {}
for lang in languages:
    language_pairs[lang.code] = sorted([l.to_lang.code for l in lang.translations_from])
```

The `language_pairs` dictionary maps each source language code to a list of available target language codes. This structure is used throughout the application to validate translation requests.

### Conditional Subsystem Initialization

Several subsystems are conditionally initialized based on configuration flags:

- **Rate Limiting**: Only initialized if `args.req_limit > 0` or `args.api_keys` or `args.daily_req_limit > 0` or `args.hourly_req_limit > 0` ([libretranslate/app.py:259-295]())
- **API Keys Database**: Created as `RemoteDatabase` if `args.api_keys_remote` is set, otherwise as local `Database` ([libretranslate/app.py:262]())
- **Scheduler**: Skipped if running under Gunicorn to avoid duplicate scheduling ([libretranslate/app.py:297-299]())
- **Prometheus Metrics**: Only configured if `args.metrics` is True ([libretranslate/app.py:306-331]())

## Request Processing Pipeline

Every incoming HTTP request flows through a multi-layered processing pipeline:

```mermaid
graph TB
    Request["HTTP Request"]
    
    subgraph "Pre-Route Processing"
        WSGI["WSGI Server<br/>Gunicorn/Waitress"]
        Dispatcher["DispatcherMiddleware<br/>URL prefix routing"]
        Flask["Flask Request Handler"]
    end
    
    subgraph "Access Control Layer"
        AccessCheck["@access_check decorator<br/>app.py:333-420"]
        IPBanCheck["flood.is_banned(ip)<br/>403 if banned"]
        APIKeyCheck["API key validation<br/>api_keys_db.lookup()"]
        OriginCheck["require_api_key_origin<br/>Origin header match"]
        SecretCheck["require_api_key_secret<br/>secret.secret_match()"]
        FingerprintCheck["require_api_key_fingerprint<br/>flood.fingerprint_mismatch()"]
        UnderAttackCheck["under_attack mode<br/>Requires API key"]
    end
    
    subgraph "Rate Limiting"
        RateLimiter["Flask-Limiter<br/>Moving window strategy"]
        CostCalc["limits_cost()<br/>Request duration / req_time_cost"]
        KeyFunc["get_limits_key_func()<br/>API key or IP"]
    end
    
    subgraph "Route Handler"
        RouteFunc["Route function<br/>/translate, /detect, etc."]
        CacheCheck["Cache lookup<br/>trans_cache.hit()"]
        BusinessLogic["Business logic<br/>Translation/detection"]
        Response["JSON Response"]
    end
    
    subgraph "Post-Request Processing"
        MetricsRecord["Prometheus metrics<br/>measure_request.observe()"]
        CacheSave["Cache storage<br/>trans_cache.cache()"]
        ErrorHandler["Error handlers<br/>400/403/429/500"]
        CORSHeaders["CORS headers<br/>@bp.after_request"]
    end
    
    Request --> WSGI
    WSGI --> Dispatcher
    Dispatcher --> Flask
    Flask --> AccessCheck
    
    AccessCheck --> IPBanCheck
    IPBanCheck -->|Not banned| APIKeyCheck
    IPBanCheck -->|Banned| ErrorHandler
    
    APIKeyCheck -->|Valid key| RateLimiter
    APIKeyCheck -->|No key| OriginCheck
    OriginCheck --> SecretCheck
    SecretCheck --> FingerprintCheck
    FingerprintCheck --> UnderAttackCheck
    UnderAttackCheck -->|Pass| RateLimiter
    UnderAttackCheck -->|Fail| ErrorHandler
    
    RateLimiter --> CostCalc
    CostCalc --> KeyFunc
    KeyFunc -->|Within limits| RouteFunc
    KeyFunc -->|Exceeded| ErrorHandler
    
    RouteFunc --> CacheCheck
    CacheCheck -->|Hit| Response
    CacheCheck -->|Miss| BusinessLogic
    BusinessLogic --> CacheSave
    CacheSave --> Response
    
    Response --> MetricsRecord
    MetricsRecord --> CORSHeaders
    CORSHeaders --> Request
    
    ErrorHandler --> MetricsRecord
    
    style AccessCheck fill:#ffebee,stroke:#333,stroke-width:2px
    style RateLimiter fill:#fff9c4,stroke:#333,stroke-width:2px
```

**Sources**: [libretranslate/app.py:333-420](), [libretranslate/app.py:264-295](), [libretranslate/app.py:563-573]()

### The @access_check Decorator

The `@access_check` decorator at [libretranslate/app.py:333-420]() is the primary gateway for all protected endpoints. It wraps the route handler function and performs multiple security checks:

1. **IP Ban Check**: [libretranslate/app.py:338-339]() - Immediately rejects requests from banned IPs
2. **API Key Validation**: [libretranslate/app.py:341-347]() - Verifies the API key exists in the database
3. **Conditional API Key Requirements**: [libretranslate/app.py:349-387]() - Enforces API key based on:
   - `require_api_key_origin`: Origin header must match regex pattern
   - `require_api_key_secret`: Secret parameter must match current secret
   - `require_api_key_fingerprint`: User-Agent + Cookie must match stored fingerprint
   - `under_attack`: Blanket requirement for API key
4. **Secret Bogus Match**: [libretranslate/app.py:365-370]() - Returns fake translation if bogus secret provided

If metrics are enabled, the decorator is further wrapped by `measure_func` ([libretranslate/app.py:392-411]()) which:
- Tracks active requests using `gauge_request.labels().inc()/dec()`
- Measures request duration with `measure_request.labels().observe()`
- Records request duration in `request.duration` for rate limit cost calculation

### Rate Limiting Strategy

The rate limiter uses a sophisticated cost calculation system:

```python
# Simplified from app.py:266-271
def limits_cost():
    req_cost = getattr(request, 'req_cost', 1)
    if args.req_time_cost > 0:
        return max(req_cost, int(math.ceil(getattr(request, 'duration', 0) / args.req_time_cost)))
    else:
        return req_cost
```

The cost can be:
- **Explicit cost**: Set by route handlers (e.g., batch size at [libretranslate/app.py:790]())
- **Time-based cost**: Calculated from request duration divided by `req_time_cost`
- **Default**: 1 if not specified

Rate limits are configured via [libretranslate/app.py:147-174]() using multiple time windows:
- **Per-minute limits**: `get_req_limits(default_req_limit, api_keys_db)`
- **Hourly limits**: With logarithmic decay over multiple hours if `hourly_req_limit_decay` is set
- **Daily limits**: Fixed daily quota

### Error Handlers

Four error handlers are registered on the Blueprint:

| HTTP Code | Handler | Line Reference | Purpose |
|-----------|---------|----------------|---------|
| 400 | `invalid_api` | [libretranslate/app.py:422-424]() | Invalid request parameters |
| 403 | `denied` | [libretranslate/app.py:435-437]() | Access denied (banned IP, invalid key) |
| 429 | `slow_down_error` | [libretranslate/app.py:430-433]() | Rate limit exceeded, reports to flood system |
| 500 | `server_error` | [libretranslate/app.py:426-428]() | Internal server error |

The 429 handler at [libretranslate/app.py:432]() calls `flood.report(get_remote_address())` to track rate limit violations for progressive IP banning.

### CORS Middleware

The `@bp.after_request` decorator at [libretranslate/app.py:563-573]() adds CORS headers to all responses:

```python
# From app.py:564-573
response.headers.add("Access-Control-Allow-Origin", "*")
response.headers.add("Access-Control-Allow-Headers", "Authorization, Content-Type")
response.headers.add("Access-Control-Expose-Headers", "Authorization")
response.headers.add("Access-Control-Allow-Methods", "GET, POST")
response.headers.add("Access-Control-Allow-Credentials", "true")
response.headers.add("Access-Control-Max-Age", 60 * 60 * 24 * 20)
```

This allows cross-origin requests from any domain, essential for web-based clients.

## Configuration System

LibreTranslate's configuration follows a precedence hierarchy:

```mermaid
graph TB
    subgraph "Configuration Sources (Lowest to Highest Priority)"
        Hardcoded["Hardcoded Defaults<br/>In DEFAULT_ARGUMENTS"]
        EnvVars["Environment Variables<br/>LT_* prefix"]
        CLIArgs["CLI Arguments<br/>Parsed by argparse"]
    end
    
    subgraph "default_values.py"
        DefaultOpts["_default_options_objects<br/>List of config definitions"]
        GetValue["_get_value(name, default, type)<br/>ENV lookup with fallback"]
        DefaultArgs["DEFAULT_ARGUMENTS dict<br/>Computed at import"]
    end
    
    subgraph "main.py"
        GetParser["get_parser()<br/>Define all CLI args"]
        ParseArgs["parser.parse_args()<br/>Override defaults"]
        ArgsObject["args object<br/>Final configuration"]
    end
    
    Hardcoded --> DefaultOpts
    DefaultOpts --> GetValue
    EnvVars --> GetValue
    GetValue --> DefaultArgs
    
    DefaultArgs --> GetParser
    GetParser --> ParseArgs
    CLIArgs --> ParseArgs
    ParseArgs --> ArgsObject
    
    ArgsObject --> CreateApp["create_app(args)"]
    
    style DefaultArgs fill:#e8f5e9,stroke:#333,stroke-width:2px
    style ArgsObject fill:#fff9c4,stroke:#333,stroke-width:2px
```

**Sources**: [libretranslate/default_values.py:1-248](), [libretranslate/main.py:11-259]()

### Default Values System

The [libretranslate/default_values.py:38-244]() file defines all configuration options in `_default_options_objects`, a list of dictionaries with:

- `name`: Configuration parameter name (e.g., `HOST`, `PORT`)
- `default_value`: Fallback value if not specified elsewhere
- `value_type`: One of `'str'`, `'int'`, or `'bool'`

The `_get_value` function at [libretranslate/default_values.py:27-35]() checks for environment variables with the `LT_` prefix:

```python
# Simplified from default_values.py:27-35
def _get_value(name, default_value, value_type):
    env_name = 'LT_' + name
    if value_type == 'str':
        return os.environ.get(env_name, default_value)
    elif value_type == 'int':
        return int(os.environ.get(env_name, default_value))
    elif value_type == 'bool':
        # Handles 'true'/'false' strings
        ...
```

The `DEFAULT_ARGUMENTS` dictionary at [libretranslate/default_values.py:247]() is computed at module import time by evaluating `_get_value` for each option.

### CLI Argument Parser

The `get_parser()` function at [libretranslate/main.py:11-252]() creates an `argparse.ArgumentParser` that:

1. Sets defaults from `DEFAULT_ARGUMENTS` for each argument
2. Defines help text with `(%(default)s)` to show current default
3. Specifies type constraints and metavar descriptions

Example argument definition:

```python
# From main.py:15-17
parser.add_argument(
    "--host", type=str, help="Hostname (%(default)s)", default=DEFARGS['HOST']
)
```

The `get_args()` function at [libretranslate/main.py:254-259]() parses arguments and performs post-processing, such as ensuring the URL prefix starts with `/`.

### Configuration Parameter Examples

| Parameter | CLI Flag | Environment Variable | Default | Description |
|-----------|----------|---------------------|---------|-------------|
| Host | `--host` | `LT_HOST` | `127.0.0.1` | Bind address |
| Port | `--port` | `LT_PORT` | `5000` | Listen port |
| Character limit | `--char-limit` | `LT_CHAR_LIMIT` | `-1` (unlimited) | Max characters per request |
| Request limit | `--req-limit` | `LT_REQ_LIMIT` | `-1` (unlimited) | Requests per minute |
| API keys | `--api-keys` | `LT_API_KEYS` | `False` | Enable API key system |
| Shared storage | `--shared-storage` | `LT_SHARED_STORAGE` | `memory://` | Multi-process storage URI |
| Translation cache | `--translation-cache` | `LT_TRANSLATION_CACHE` | `''` (disabled) | Cache translations for API keys |

## Helper Functions

Several utility functions support the request processing pipeline:

### Request Context Functions

| Function | Line Reference | Purpose |
|----------|----------------|---------|
| `get_req_api_key()` | [libretranslate/app.py:80-87]() | Extract API key from JSON or form data |
| `get_req_secret()` | [libretranslate/app.py:89-96]() | Extract secret from JSON or form data |
| `get_remote_address()` | [libretranslate/app.py:106-112]() | Get client IP, respecting X-Forwarded-For header |
| `get_fingerprint()` | [libretranslate/app.py:114-115]() | Generate fingerprint from User-Agent + Cookie |
| `get_json_dict()` | [libretranslate/app.py:99-103]() | Parse and validate JSON request body |

### Limit Calculation Functions

| Function | Line Reference | Purpose |
|----------|----------------|---------|
| `get_req_limits()` | [libretranslate/app.py:118-129]() | Calculate rate limit based on API key or default |
| `get_char_limit()` | [libretranslate/app.py:132-144]() | Calculate character limit based on API key or default |
| `get_routes_limits()` | [libretranslate/app.py:147-174]() | Generate list of limit functions for Flask-Limiter |

### Utility Functions

| Function | Line Reference | Purpose |
|----------|----------------|---------|
| `get_version()` | [libretranslate/app.py:55-68]() | Read version from VERSION file or package metadata |
| `get_upload_dir()` | [libretranslate/app.py:71-77]() | Get/create temporary directory for uploaded files |
| `filter_unique()` | [libretranslate/app.py:176-179]() | Remove duplicate translations from alternatives |
| `detect_translatable()` | [libretranslate/app.py:182-191]() | Check if text contains translatable content (not just emojis) |

## Blueprint and Route Organization

The application uses a single Blueprint named `'Main app'` ([libretranslate/app.py:204]()) to organize routes:

```mermaid
graph TB
    subgraph "Blueprint Routes"
        Index["/ (GET)<br/>Web UI<br/>app.py:439-472"]
        AppJS["/js/app.js (GET)<br/>Dynamic JS template<br/>app.py:474-503"]
        Languages["/languages (GET)<br/>List languages<br/>app.py:505-538"]
        Health["/health (GET)<br/>Health check<br/>app.py:540-560"]
        Translate["/translate (POST)<br/>Text translation<br/>app.py:575-879"]
        TranslateFile["/translate_file (POST)<br/>File translation<br/>app.py:881-1027"]
        DownloadFile["/download_file/&lt;filename&gt; (GET)<br/>Download translated file<br/>app.py:1029-1069"]
        Detect["/detect (POST)<br/>Language detection<br/>app.py:1071-1131"]
        FrontendSettings["/frontend/settings (GET)<br/>Frontend config<br/>app.py:1133-1178"]
        Suggest["/suggest (POST)<br/>Translation suggestions<br/>app.py:1180-1242"]
        Spec["/spec (GET)<br/>Swagger spec<br/>app.py:1244-1252"]
        Metrics["/metrics (GET)<br/>Prometheus metrics<br/>app.py:315-325"]
    end
    
    subgraph "Access Control"
        Exempt["@limiter.exempt<br/>No rate limiting"]
        Protected["@access_check<br/>Auth + rate limiting"]
    end
    
    Index --> Exempt
    AppJS --> Exempt
    Languages --> Exempt
    Health --> Exempt
    Metrics --> Exempt
    Spec --> Exempt
    
    Translate --> Protected
    TranslateFile --> Protected
    DownloadFile --> Protected
    Detect --> Protected
    FrontendSettings --> Exempt
    Suggest --> Protected
    
    style Translate fill:#ffebee,stroke:#333,stroke-width:2px
    style TranslateFile fill:#ffebee,stroke:#333,stroke-width:2px
```

**Sources**: [libretranslate/app.py:439-1252]()

Routes are divided into:
- **Public routes**: Marked with `@limiter.exempt`, no authentication or rate limiting
- **Protected routes**: Decorated with `@access_check`, subject to full security pipeline

The Blueprint is registered to the Flask app with URL prefix support at [libretranslate/app.py:1686-1687]() using the `url_prefix` from configuration.

---

# Page: Translation Engine Integration

# Translation Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/detect.py](libretranslate/detect.py)
- [libretranslate/language.py](libretranslate/language.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This document details how LibreTranslate integrates with the Argos Translate library to perform translation operations. It covers the translation flow from API request to response, including text and HTML translation, alternative hypotheses generation, and formatting improvements applied to translation output.

For information about loading and managing language models at startup, see [Language Model Management](#6.3). For caching of translation results, see [Caching and Performance](#6.4).

## Core Translation Dependencies

LibreTranslate relies on two primary external libraries for translation functionality:

| Library | Version | Purpose |
|---------|---------|---------|
| `argostranslate` (argos-translate-lt) | v1.12.1 | Core translation engine providing language models and translation capabilities |
| `argostranslatefiles` (argos-translate-files) | v1.4.4 | File format handling including HTML translation and document processing |

These libraries are imported and used throughout the translation pipeline in [libretranslate/app.py:14-20]().

**Sources:** [libretranslate/app.py:1-25](), [README.md:1-29]()

## Language Loading and Translator Acquisition

### Language Initialization

During application startup, LibreTranslate loads all installed Argos Translate language models:

```mermaid
sequenceDiagram
    participant create_app
    participant load_languages
    participant argostranslate
    participant __languages

    create_app->>load_languages: "Call load_languages()"
    load_languages->>argostranslate: "translate.get_installed_languages()"
    argostranslate-->>load_languages: "List of Language objects"
    load_languages->>__languages: "Cache in global variable"
    load_languages-->>create_app: "Return languages list"
    create_app->>create_app: "Build language_pairs dict"
```

The `load_languages()` function in [libretranslate/language.py:37-43]() calls `argostranslate.translate.get_installed_languages()` to retrieve all available language packages. Each language object represents a source language with installed translation models.

**Sources:** [libretranslate/language.py:37-43](), [libretranslate/app.py:194-214]()

### Translator Object Retrieval

For each translation request, LibreTranslate obtains a translator object that represents a specific language pair:

```mermaid
graph TB
    Request["Translation Request"] --> GetSrcLang["Get src_lang object<br/>from languages list"]
    Request --> GetTgtLang["Get tgt_lang object<br/>from languages list"]
    GetSrcLang --> GetTranslator["src_lang.get_translation(tgt_lang)"]
    GetTgtLang --> GetTranslator
    GetTranslator --> CheckNull{"translator == None?"}
    CheckNull -->|Yes| Abort["abort(400, not available)"]
    CheckNull -->|No| UseTranslator["Use translator object<br/>for translation"]
    
    UseTranslator --> TextPath["translator.hypotheses(text, n)"]
    UseTranslator --> HTMLPath["translate_html(translator, html)"]
    UseTranslator --> FilePath["translate_file(translator, filepath)"]
```

The `src_lang.get_translation(tgt_lang)` method returns an `ITranslation` object if a translation path exists between the language pair, or `None` if no such path exists. This is checked at [libretranslate/app.py:824-826]() and [libretranslate/app.py:850-852]().

**Sources:** [libretranslate/app.py:824-826](), [libretranslate/app.py:850-852](), [libretranslate/app.py:986-994]()

## Translation Request Processing Flow

### Complete Translation Pipeline

The following diagram shows the complete flow from an incoming translation request through the Argos Translate engine:

```mermaid
graph TB
    TranslateEndpoint["/translate endpoint<br/>app.py:575-879"] --> ParseParams["Parse parameters<br/>q, source, target, format"]
    ParseParams --> CheckTranslatable["detect_translatable(src_texts)<br/>app.py:792"]
    
    CheckTranslatable -->|Translatable| DetectOrUse{"source == 'auto'?"}
    CheckTranslatable -->|Not Translatable| ReturnOriginal["Return original text<br/>translatable=False"]
    
    DetectOrUse -->|Yes| DetectLang["detect_languages(src_texts)<br/>language.py:70"]
    DetectOrUse -->|No| UseSrcLang["Use provided source"]
    
    DetectLang --> GetFallback["get_language_with_fallback()<br/>language.py:50"]
    UseSrcLang --> FindSrcLang["Find src_lang in languages"]
    GetFallback --> FindSrcLang
    
    FindSrcLang --> FindTgtLang["Find tgt_lang in languages"]
    FindTgtLang --> GetTranslator["translator = src_lang.get_translation(tgt_lang)<br/>app.py:824,850"]
    
    GetTranslator --> CheckFormat{"text_format?"}
    
    CheckFormat -->|"html"| HTMLTranslation["translate_html(translator, text)<br/>argostranslatefiles"]
    CheckFormat -->|"text"| TextTranslation["translator.hypotheses(text, num+1)<br/>app.py:833,859"]
    
    TextTranslation --> GetHypotheses["Get primary + alternatives<br/>from hypotheses list"]
    GetHypotheses --> ImproveFormat["improve_translation_formatting()<br/>language.py:128"]
    
    HTMLTranslation --> Unescape["unescape(result)"]
    ImproveFormat --> Unescape
    
    Unescape --> FilterUnique["filter_unique() for alternatives<br/>app.py:835,861"]
    FilterUnique --> BuildResponse["Build JSON response<br/>translatedText, detectedLanguage, alternatives"]
    
    BuildResponse --> CacheResult["Cache result if enabled<br/>app.py:873-874"]
    CacheResult --> ReturnJSON["Return JSON response"]
```

**Sources:** [libretranslate/app.py:575-879](), [libretranslate/language.py:70-126](), [libretranslate/language.py:128-182]()

## Text Translation with Hypotheses

### Generating Multiple Translation Alternatives

LibreTranslate leverages Argos Translate's `hypotheses()` method to generate multiple translation alternatives when the `alternatives` parameter is provided:

```mermaid
graph TB
    TranslatorObj["translator object<br/>(ITranslation)"] --> CallHypotheses["translator.hypotheses(text, num_alternatives+1)"]
    CallHypotheses --> HypothesesList["List of hypothesis objects<br/>each has .value property"]
    
    HypothesesList --> PrimaryHyp["hypotheses[0].value<br/>Primary translation"]
    HypothesesList --> AltHyp["hypotheses[1..n].value<br/>Alternative translations"]
    
    PrimaryHyp --> ImproveFormat1["improve_translation_formatting(text, hypotheses[0].value)"]
    AltHyp --> ImproveFormat2["improve_translation_formatting(text, hypotheses[i].value)<br/>for i in range(1, len)"]
    
    ImproveFormat1 --> UnescapePrimary["unescape(result)<br/>HTML entity decoding"]
    ImproveFormat2 --> UnescapeAlts["unescape(result)<br/>for each alternative"]
    
    UnescapePrimary --> FinalPrimary["translatedText field"]
    UnescapeAlts --> FilterDupes["filter_unique(alternatives, primary)<br/>Remove duplicates"]
    FilterDupes --> FinalAlts["alternatives field"]
```

The code at [libretranslate/app.py:833-835]() (batch mode) and [libretranslate/app.py:859-861]() (single mode) demonstrates this process:

```python
hypotheses = translator.hypotheses(q, num_alternatives + 1)
translated_text = unescape(improve_translation_formatting(q, hypotheses[0].value))
alternatives = filter_unique([unescape(improve_translation_formatting(q, hypotheses[i].value)) 
                               for i in range(1, len(hypotheses))], translated_text)
```

**Sources:** [libretranslate/app.py:833-835](), [libretranslate/app.py:859-861]()

## HTML Translation

### HTML-Aware Translation

When `format=html` is specified, LibreTranslate uses the `argostranslatefiles` library to preserve HTML structure while translating text content:

```mermaid
graph TB
    HTMLInput["HTML input text"] --> TranslateHTML["translate_html(translator, text)<br/>from argostranslatefiles.translatehtml"]
    
    TranslateHTML --> ParseHTML["Parse HTML structure"]
    ParseHTML --> ExtractText["Extract translatable text nodes"]
    ExtractText --> TranslateNodes["Translate each text node<br/>using translator object"]
    TranslateNodes --> RebuildHTML["Rebuild HTML with<br/>translated text"]
    RebuildHTML --> HTMLOutput["Translated HTML string"]
    
    HTMLOutput --> Unescape["unescape(str(result))<br/>app.py:830,856"]
    Unescape --> Response["translatedText in response"]
    
    Note1["Note: alternatives not<br/>supported for HTML"]
    TranslateHTML -.-> Note1
```

The HTML translation path is invoked at [libretranslate/app.py:829-831]() and [libretranslate/app.py:855-857](). Unlike text translation, HTML translation does not support generating alternative translations.

**Sources:** [libretranslate/app.py:20](), [libretranslate/app.py:829-831](), [libretranslate/app.py:855-857]()

## File Translation

### Document Translation Pipeline

The `/translate_file` endpoint processes document files by extracting text, translating it, and reconstructing the document:

```mermaid
sequenceDiagram
    participant Client
    participant translate_file_endpoint
    participant argostranslatefiles
    participant translator
    participant FileSystem

    Client->>translate_file_endpoint: "POST file + source + target"
    translate_file_endpoint->>FileSystem: "Save to upload_dir"
    
    alt source == "auto"
        translate_file_endpoint->>argostranslatefiles: "get_texts(filepath)"
        argostranslatefiles-->>translate_file_endpoint: "Extracted text list"
        translate_file_endpoint->>translate_file_endpoint: "detect_languages(src_texts)"
        translate_file_endpoint->>translate_file_endpoint: "get_language_with_fallback()"
    end
    
    translate_file_endpoint->>translate_file_endpoint: "Get translator object"
    translate_file_endpoint->>argostranslatefiles: "translate_file(translator, filepath)"
    
    argostranslatefiles->>argostranslatefiles: "Parse file format"
    argostranslatefiles->>translator: "Translate text segments"
    translator-->>argostranslatefiles: "Translated segments"
    argostranslatefiles->>FileSystem: "Write translated file"
    argostranslatefiles-->>translate_file_endpoint: "translated_file_path"
    
    translate_file_endpoint-->>Client: "translatedFileUrl"
```

The file translation implementation at [libretranslate/app.py:996-1024]() supports automatic language detection for files. It extracts text using `argostranslatefiles.get_texts()` at [libretranslate/app.py:1011](), then translates the entire file using `argostranslatefiles.translate_file()` at [libretranslate/app.py:1018]().

**Sources:** [libretranslate/app.py:881-1025](), [libretranslate/app.py:1011](), [libretranslate/app.py:1018]()

## Translation Formatting Improvements

### Post-Processing Translation Output

LibreTranslate applies formatting improvements to raw translation output through the `improve_translation_formatting()` function:

```mermaid
graph TB
    RawTranslation["Raw translation from<br/>Argos Translate"] --> ImproveFunc["improve_translation_formatting()<br/>language.py:128-181"]
    
    ImproveFunc --> PunctuationCheck["Punctuation Matching<br/>language.py:137-149"]
    ImproveFunc --> DuplicateCheck["Single Word Duplicate Removal<br/>language.py:154-164"]
    ImproveFunc --> CaseCheck["Case Matching<br/>language.py:166-180"]
    
    PunctuationCheck --> PuncMatch{"Source ends with<br/>punctuation?"}
    PuncMatch -->|Yes| AddPunc["Ensure translation ends<br/>with same punctuation"]
    PuncMatch -->|No| RemovePunc["Remove trailing punctuation<br/>from translation"]
    
    DuplicateCheck --> SaladBug{"Short source &&<br/>repeated words?"}
    SaladBug -->|Yes| TakeFirst["Use only first word<br/>fixes 'salad bug'"]
    SaladBug -->|No| KeepTranslation["Keep translation"]
    
    CaseCheck --> CheckCase{"Source case?"}
    CheckCase -->|All lower| ToLower["translation.lower()"]
    CheckCase -->|All upper| ToUpper["translation.upper()"]
    CheckCase -->|First lower| LowerFirst["Lower first char"]
    CheckCase -->|First upper| UpperFirst["Upper first char"]
    
    AddPunc --> FinalTranslation
    RemovePunc --> FinalTranslation
    TakeFirst --> FinalTranslation
    KeepTranslation --> FinalTranslation
    ToLower --> FinalTranslation
    ToUpper --> FinalTranslation
    LowerFirst --> FinalTranslation
    UpperFirst --> FinalTranslation
    
    FinalTranslation["Improved translation"]
```

### Key Formatting Rules

The `improve_translation_formatting()` function at [libretranslate/language.py:128-181]() implements several rules:

| Rule | Purpose | Code Location |
|------|---------|---------------|
| **Punctuation Matching** | Ensures translation ends with same punctuation as source (or removes it if source has none) | [language.py:137-149]() |
| **Duplicate Word Removal** | Fixes "salad bug" where short inputs produce repeated words | [language.py:154-164]() |
| **Case Preservation** | Matches source text case (all lower, all upper, or first letter) | [language.py:166-180]() |

Example of punctuation matching logic:

```python
source_last_char = source[len(source) - 1]
translation_last_char = translation[len(translation) - 1]

punctuation_chars = ['!', '?', '.', ',', ';', '。']
if source_last_char in punctuation_chars:
    if translation_last_char != source_last_char:
        if translation_last_char in punctuation_chars:
            translation = translation[:-1]
        translation += source_last_char
elif translation_last_char in punctuation_chars:
    translation = translation[:-1]
```

**Sources:** [libretranslate/language.py:128-181](), [libretranslate/app.py:834-835](), [libretranslate/app.py:860-861]()

## Batch Translation Processing

### Handling Multiple Texts

When the `q` parameter is a list, LibreTranslate processes each text individually while maintaining response structure:

```mermaid
graph TB
    BatchRequest["q = ['text1', 'text2', ...]<br/>isinstance(q, list) == True"] --> CheckBatchLimit["Check batch_limit<br/>app.py:764-770"]
    
    CheckBatchLimit --> SetReqCost["request.req_cost = max(1, len(q))<br/>app.py:790"]
    SetReqCost --> DetectLangBatch["detect_languages(q)<br/>Batch detection"]
    
    DetectLangBatch --> LoopTexts["for text in q:<br/>app.py:823-841"]
    
    LoopTexts --> GetTranslator["translator = src_lang.get_translation(tgt_lang)"]
    GetTranslator --> TranslateOne["Translate single text<br/>(same logic as single mode)"]
    TranslateOne --> AppendResults["batch_results.append(translated_text)<br/>batch_alternatives.append(alternatives)"]
    
    AppendResults --> MoreTexts{"More texts?"}
    MoreTexts -->|Yes| LoopTexts
    MoreTexts -->|No| BuildBatchResponse
    
    BuildBatchResponse["result = {<br/>'translatedText': batch_results,<br/>'detectedLanguage': [...],<br/>'alternatives': batch_alternatives<br/>}"] --> ReturnBatch["Return batch response"]
```

Batch processing is implemented at [libretranslate/app.py:819-848](). Each text in the batch goes through the same translation pipeline (including `improve_translation_formatting()`), and results are collected into lists for the response.

**Sources:** [libretranslate/app.py:762-848](), [libretranslate/app.py:789-790]()

## Translatable Content Detection

### Filtering Non-Translatable Input

Before attempting translation, LibreTranslate checks if the input contains translatable content using `detect_translatable()`:

```mermaid
graph TB
    Input["Input text(s)"] --> DetectFunc["detect_translatable(src_texts)<br/>app.py:182-191"]
    
    DetectFunc --> CheckChars["Check each character<br/>for ch in src_texts:"]
    CheckChars --> IsEmoji{"ord(ch) in emojis<br/>dict?"}
    
    IsEmoji -->|All emoji| NotTranslatable["Return False"]
    IsEmoji -->|Has non-emoji| Translatable["Return True"]
    
    NotTranslatable --> SkipTranslation["translatable = False<br/>app.py:801-803"]
    Translatable --> DoTranslation["Proceed with translation<br/>app.py:794-800"]
    
    SkipTranslation --> ReturnOriginal["translated_text = text<br/>Return original input"]
```

The `emojis` dictionary at [libretranslate/app.py:42-53]() defines Unicode ranges for emoji characters. If input consists entirely of emojis and spaces, it's returned unchanged with a confidence of 0.0 and language "en".

**Sources:** [libretranslate/app.py:42-53](), [libretranslate/app.py:182-192](), [libretranslate/app.py:792-803]()

## Language Code Mapping

### ISO Code Translation

LibreTranslate uses language code aliases to map between API-facing ISO codes and Argos Translate model codes:

```mermaid
graph LR
    APIRequest["API Request with<br/>ISO code"] --> iso2model["iso2model(lang)<br/>language.py:16"]
    
    iso2model --> Aliases["Check rev_aliases dict<br/>{'zh-hans':'zh', 'zh-hant':'zt', 'pt-br':'pb'}"]
    Aliases --> ModelCode["Internal model code<br/>used with Argos Translate"]
    
    ModelCode --> Translation["Translation process"]
    Translation --> TranslatedModel["Result with model code"]
    
    TranslatedModel --> model2iso["model2iso(lang)<br/>language.py:26"]
    model2iso --> ForwardAliases["Check aliases dict<br/>{'pb':'pt-BR', 'zh':'zh-Hans', 'zt':'zh-Hant'}"]
    ForwardAliases --> ISOCode["ISO code in API response"]
```

The alias mappings at [libretranslate/language.py:9-14]() handle Chinese variants (`zh`/`zt`) and Brazilian Portuguese (`pb`). Input codes are converted via `iso2model()` before language lookup, and output codes are converted back via `model2iso()` before returning to the client.

**Sources:** [libretranslate/language.py:9-36](), [libretranslate/app.py:728-729](), [libretranslate/app.py:734-735]()

---

# Page: Language Model Management

# Language Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docker/arm.Dockerfile](docker/arm.Dockerfile)
- [docker/cuda.Dockerfile](docker/cuda.Dockerfile)
- [docker/root-with-sshd.Dockerfile](docker/root-with-sshd.Dockerfile)
- [docker/user-with-api-key.Dockerfile](docker/user-with-api-key.Dockerfile)
- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/detect.py](libretranslate/detect.py)
- [libretranslate/language.py](libretranslate/language.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This document explains how LibreTranslate manages language translation models, covering model initialization, storage, updating, and usage during translation operations. For information about language detection specifically, see [Language Detection](#2.2).

## Overview

LibreTranslate uses the [Argos Translate](https://github.com/argosopentech/argos-translate) library as its translation engine. Translation is performed using pre-trained language models that are downloaded and installed when LibreTranslate is first run. The system manages these models automatically, handling installation, loading, and updating.

```mermaid
flowchart TD
    subgraph "Language Model Management"
        Init["Initialization System"]
        ModelStorage[("Model Storage\n~/.local/share/argos-translate/packages")]
        PackageIndex["Remote Package Index"]
        
        Init -->|"check_and_install_models()"| FetchModels["Fetch Available Models"]
        FetchModels -->|"package.update_package_index()"| PackageIndex
        PackageIndex -->|"Returns available packages"| InstallModels["Install/Update Models"]
        InstallModels -->|"package.install() / update()"| ModelStorage
        ModelStorage -->|"translate.get_installed_languages()"| LoadModels["Load Installed Models"]
    end
```

Sources: [libretranslate/init.py:8-76](), [README.md:254-258]()

## Model Structure and Storage

Language models in LibreTranslate are organized as installable packages, with each package supporting translation from one language to another. Each translation direction requires its own model package.

### Storage Location

Models are stored in the user's home directory:
- Linux/macOS: `$HOME/.local/share/argos-translate/packages`
- Windows: `C:\Users\username\.local\share\argos-translate\packages`

### Package Organization

```mermaid
flowchart LR
    subgraph "Package Structure"
        Package["Translation Package"]
        Package -->|"Has"| FromCode["Source Language\n(from_code)"]
        Package -->|"Has"| ToCode["Target Language\n(to_code)"]
        Package -->|"Has"| Version["Package Version"]
        Package -->|"Contains"| Model["Neural Network Model"]
    end
```

Sources: [libretranslate/init.py:18-70]()

## Model Initialization and Loading

The initialization process handles checking, downloading, and loading language models when LibreTranslate starts.

### Initialization Process

```mermaid
sequenceDiagram
    participant LibreTranslate as "LibreTranslate Server"
    participant Boot as "boot() function"
    participant CheckInstall as "check_and_install_models()"
    participant PackageIndex as "Remote Package Index"
    participant ModelStorage as "Model Storage"
    participant Languages as "Language Module"
    
    LibreTranslate->>Boot: Start with parameters (load_only, update_models)
    Boot->>CheckInstall: Call with parameters
    
    alt If update_models is True
        CheckInstall->>PackageIndex: Update package index
    end
    
    CheckInstall->>PackageIndex: Get available packages
    PackageIndex-->>CheckInstall: Return available packages
    
    CheckInstall->>ModelStorage: Get installed packages
    ModelStorage-->>CheckInstall: Return installed packages
    
    alt If load_only is specified
        CheckInstall->>CheckInstall: Filter packages by language codes
    end
    
    loop For each available package
        alt If package needs update or installation
            CheckInstall->>PackageIndex: Download package
            PackageIndex-->>CheckInstall: Package data
            CheckInstall->>ModelStorage: Install/update package
        end
    end
    
    CheckInstall->>Languages: Reload installed languages
    Languages->>ModelStorage: Get installed languages
    ModelStorage-->>Languages: Return language list
    Languages-->>CheckInstall: Language list
    
    CheckInstall-->>Boot: Return control
    Boot-->>LibreTranslate: Initialization complete
```

Sources: [libretranslate/init.py:8-17](), [libretranslate/init.py:18-76]()

### Command Line Arguments

LibreTranslate provides several command line arguments to control model initialization:

| Argument | Description | Default |
|----------|-------------|---------|
| `--update-models` | Update language models at startup | Only if no models found |
| `--load-only` | Specify which language models to load | All available models |

Example usage:
```bash
libretranslate --update-models --load-only en,es,fr
```

Sources: [README.md:144-148](), [README.md:254-256]()

## Loading Languages for Translation

The language module is responsible for loading the installed language models and making them available for translation.

```mermaid
flowchart TD
    subgraph "Language Loading Process"
        App["LibreTranslate Application"]
        App -->|"Calls"| LoadLangs["load_languages()"]
        LoadLangs -->|"Calls"| ArgosTranslate["translate.get_installed_languages()"]
        ArgosTranslate -->|"Returns"| LanguageList["List of Language Objects"]
        LoadLangs -->|"Caches"| Languages["__languages global variable"]
        
        Languages -->|"Used by"| LangCodes["load_lang_codes()"]
        LangCodes -->|"Returns"| CodesList["Tuple of language codes"]
        
        CodesList -->|"Used by"| Detection["Language Detection"]
        CodesList -->|"Used by"| Translation["Translation Process"]
    end
```

Sources: [libretranslate/language.py:37-48]()

## Language Model Updates

LibreTranslate can update language models to newer versions when they become available. This can be triggered at startup or manually.

### Update Process

```mermaid
flowchart TD
    subgraph "Update Process"
        Start["Start update"]
        FetchIndex["Fetch package index"]
        CompareVersions["Compare installed vs available versions"]
        UpdateModels["Update outdated models"]
        InstallNew["Install new models"]
        
        Start -->|"package.update_package_index()"| FetchIndex
        FetchIndex --> CompareVersions
        CompareVersions -->|"Newer version available"| UpdateModels
        CompareVersions -->|"Model not installed"| InstallNew
        UpdateModels --> End["Update complete"]
        InstallNew --> End
    end
```

Sources: [libretranslate/init.py:18-70](), [README.md:254-258]()

## Model Selection for Translation

When a translation request is made, LibreTranslate selects the appropriate model based on the source and target languages.

```mermaid
flowchart TD
    subgraph "Translation Model Selection"
        Request["Translation Request"]
        Request -->|"Has"| SourceLang["Source Language"]
        Request -->|"Has"| TargetLang["Target Language"]
        
        SourceLang -->|"Input to"| ModelSelection["Find appropriate model"]
        TargetLang -->|"Input to"| ModelSelection
        
        ModelSelection -->|"Uses"| InstalledModels["Installed Models"]
        ModelSelection -->|"Selects"| SelectedModel["Selected Model"]
        
        SelectedModel -->|"Used for"| Translation["Translation Process"]
    end
```

Sources: [libretranslate/language.py:1-163]()

## Translation Enhancement

LibreTranslate includes functionality to improve the quality of translations through post-processing.

```mermaid
flowchart LR
    subgraph "Translation Enhancement"
        RawOutput["Raw Model Output"]
        RawOutput -->|"Input to"| Improve["improve_translation_formatting()"]
        Improve -->|"Performs"| Fixes["Format Fixes"]
        
        Fixes -->|"Includes"| Punctuation["Fix Punctuation"]
        Fixes -->|"Includes"| Casing["Preserve Casing"]
        Fixes -->|"Includes"| Deduplication["Remove Duplicated Words"]
        
        Fixes -->|"Produces"| Enhanced["Enhanced Translation"]
    end
```

Sources: [libretranslate/language.py:108-161]()

## Adding Custom Language Models

LibreTranslate supports adding custom language models created with either Locomotive or Argos Train.

### Custom Model Creation Tools

| Tool | Description | Link |
|------|-------------|------|
| Locomotive | LibreTranslate's own model training tool | [GitHub](https://github.com/LibreTranslate/Locomotive) |
| Argos Train | The original Argos Translate training tool | [GitHub](https://github.com/argosopentech/argos-train) |

After creating a custom model, it should be placed in the Argos Translate packages directory to be recognized by LibreTranslate.

Sources: [README.md:439-446]()

## Complete Model Management Flow

This diagram shows the complete flow of language model management in LibreTranslate:

```mermaid
flowchart TD
    subgraph "LibreTranslate Model Management"
        Start["LibreTranslate Start"]
        Start -->|"Calls"| Boot["boot()"]
        Boot -->|"Calls"| CheckInstall["check_and_install_models()"]
        
        CheckInstall -->|"Updates"| PackageIndex["Update package index"]
        PackageIndex -->|"Returns"| AvailPkg["Available packages"]
        
        CheckInstall -->|"Checks"| LoadOnly["--load-only parameter"]
        LoadOnly -->|"Filters"| AvailPkg
        
        CheckInstall -->|"Compares with"| InstPkg["Installed packages"]
        
        AvailPkg -->|"For each package"| NeedsUpdate{"Needs update?"}
        NeedsUpdate -->|"Yes"| Update["Update package"]
        NeedsUpdate -->|"No"| NeedsInstall{"Needs install?"}
        NeedsInstall -->|"Yes"| Install["Install package"]
        NeedsInstall -->|"No"| Skip["Skip"]
        
        Update --> ReloadLang["Reload languages"]
        Install --> ReloadLang
        Skip --> ReloadLang
        
        ReloadLang -->|"Updates"| Languages["__languages global"]
        
        Languages -->|"Available for"| Translation["Translation API"]
        Languages -->|"Available for"| LangDetect["Language Detection"]
        
        Translation -->|"Uses"| ModelSelect["Select appropriate model"]
        ModelSelect -->|"Translates with"| TranslateText["translate_text()"]
        TranslateText -->|"Post-processes with"| ImproveFormat["improve_translation_formatting()"]
        ImproveFormat -->|"Returns"| Result["Translation Result"]
    end
```

Sources: [libretranslate/init.py:8-76](), [libretranslate/language.py:1-163]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Models fail to download | Check your internet connection. LibreTranslate requires internet access for the initial model download. |
| Missing language support | Ensure the desired language models are installed. Use `--update-models` to download all models or specify languages with `--load-only`. |
| Slow startup time | Use the `--load-only` argument to load only the languages you need, which reduces startup time. |
| Model storage space issues | Models are stored in `~/.local/share/argos-translate/packages`. You can free space by manually removing language pairs you don't need. |

Sources: [README.md:133-151](), [README.md:254-258]()

---

# Page: Caching and Performance

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the caching strategies and performance optimization techniques used in LibreTranslate to minimize redundant computation and improve response times. It covers the translation cache system, language detection caching, request cost calculation for rate limiting, performance monitoring, and storage backend options.

For information about rate limiting and how request costs are deducted from user quotas, see [API Keys and Rate Limiting](#2.4). For details on the language model loading and initialization, see [Language Model Management](#6.3).

## Overview

LibreTranslate implements multiple layers of caching to optimize translation performance:

- **Translation Cache**: Stores completed translation results to avoid re-translating identical requests
- **Language Detection Cache**: Uses LRU caching for language detection results
- **Request Duration Tracking**: Measures execution time for rate limiting and monitoring purposes
- **Prometheus Metrics**: Provides detailed performance metrics for production monitoring

The caching system is designed to work in both single-process and multi-process deployments (e.g., when using Gunicorn), with support for memory-based and Redis-backed storage.

## Translation Cache System

### Cache Architecture

```mermaid
graph TB
    Request["Translation Request"]
    AccessCheck["@access_check decorator"]
    ShouldCheck["trans_cache.should_check(api_key)"]
    CacheHit["trans_cache.hit(...)"]
    CacheKey["Generate cache_key"]
    HitCheck{"Cache Hit?"}
    Translate["Perform Translation"]
    Store["trans_cache.cache(cache_key, result)"]
    Response["Return Response"]
    
    Request --> AccessCheck
    AccessCheck --> ShouldCheck
    ShouldCheck --> CacheHit
    CacheHit --> CacheKey
    CacheKey --> HitCheck
    HitCheck -->|"Yes"| Response
    HitCheck -->|"No"| Translate
    Translate --> Store
    Store --> Response
    
    style ShouldCheck fill:#f9f9f9,stroke:#333
    style CacheHit fill:#f9f9f9,stroke:#333
    style HitCheck fill:#ffffcc,stroke:#333
```

**Translation Cache Flow Diagram**

The translation cache intercepts requests after access control but before translation execution. It generates a cache key based on the request parameters and returns cached results when available.

Sources: [libretranslate/app.py:775-779](), [libretranslate/app.py:873-874]()

### Cache Setup and Configuration

The translation cache is initialized during application startup in the `create_app` function:

```mermaid
graph LR
    Setup["cache.setup(args.translation_cache)"]
    Config["--translation-cache CLI arg"]
    EnvVar["LT_TRANSLATION_CACHE env var"]
    DefaultValue["TRANSLATION_CACHE default: ''"]
    TransCache["trans_cache object"]
    
    Config --> Setup
    EnvVar --> Config
    DefaultValue --> Config
    Setup --> TransCache
    
    style Setup fill:#f9f9f9,stroke:#333
    style TransCache fill:#e6f3ff,stroke:#333
```

**Cache Configuration Flow**

The `--translation-cache` parameter accepts:
- Specific API key(s) (comma-separated) to enable caching only for those keys
- The string `"all"` to enable caching for all requests
- Empty string (default) to disable caching

Example configurations:
```bash
# Cache for specific API keys
libretranslate --translation-cache "key1,key2,key3"

# Cache all translations
libretranslate --translation-cache "all"

# Using environment variable
export LT_TRANSLATION_CACHE="all"
```

Sources: [libretranslate/app.py:207](), [libretranslate/main.py:240-245](), [libretranslate/default_values.py:235-238]()

### Cache Key Generation

The cache key is computed based on multiple request parameters to ensure cache correctness:

| Parameter | Purpose | Impact on Cache Key |
|-----------|---------|---------------------|
| `src_texts` | Input text(s) to translate | Full text content is hashed |
| `source_lang` | Source language code | Included in key |
| `target_lang` | Target language code | Included in key |
| `text_format` | Format type (`text` or `html`) | Included in key |
| `num_alternatives` | Number of alternative translations | Included in key |

The `trans_cache.hit()` method generates the cache key and checks for an existing cached result:

```mermaid
graph TB
    Input["Input Parameters"]
    Hash["Hash Computation"]
    KeyGen["cache_key = hash(src_texts, source_lang, target_lang, text_format, num_alternatives)"]
    Lookup["Cache Lookup"]
    Result{"Result?"}
    ReturnHit["Return (cache_key, cached_result)"]
    ReturnMiss["Return (cache_key, None)"]
    
    Input --> Hash
    Hash --> KeyGen
    KeyGen --> Lookup
    Lookup --> Result
    Result -->|"Found"| ReturnHit
    Result -->|"Not Found"| ReturnMiss
    
    style KeyGen fill:#f9f9f9,stroke:#333
    style Result fill:#ffffcc,stroke:#333
```

**Cache Key Generation and Lookup**

The method returns both the cache key and the cached result (if found), allowing the key to be used later for storing the translation result if it was a cache miss.

Sources: [libretranslate/app.py:775-779]()

### Cache Hit and Miss Logic

```mermaid
sequenceDiagram
    participant Client
    participant Route as "/translate route"
    participant Cache as "trans_cache"
    participant Translator as "Argos Translate"
    
    Client->>Route: POST /translate
    Route->>Route: Extract parameters
    Route->>Cache: should_check(api_key)
    Cache-->>Route: True/False
    
    alt Caching Enabled
        Route->>Cache: hit(src_texts, source_lang, target_lang, text_format, num_alternatives)
        Cache-->>Route: (cache_key, cached_result or None)
        
        alt Cache Hit
            Route-->>Client: Return cached response (200)
        else Cache Miss
            Route->>Translator: Perform translation
            Translator-->>Route: Translation result
            Route->>Cache: cache(cache_key, result)
            Route-->>Client: Return new response (200)
        end
    else Caching Disabled
        Route->>Translator: Perform translation
        Translator-->>Route: Translation result
        Route-->>Client: Return response (200)
    end
```

**Cache Hit/Miss Sequence**

When caching is enabled for a request:
1. The `should_check()` method determines if caching applies to the current API key
2. The `hit()` method generates a cache key and checks for a cached result
3. On cache hit, the cached JSON response is returned immediately with status 200
4. On cache miss, translation proceeds and the result is stored via `cache(cache_key, result)`

Sources: [libretranslate/app.py:775-779](), [libretranslate/app.py:873-874]()

### Storage Backend Options

The translation cache can use different storage backends depending on deployment requirements:

| Backend | Configuration | Use Case | Persistence |
|---------|--------------|----------|-------------|
| `expiringdict` | Default in-memory | Single-process deployments | Non-persistent (lost on restart) |
| Redis | Configure via cache module | Multi-process/distributed deployments | Persistent |

The `expiringdict` library provides time-based expiration of cache entries to prevent unbounded memory growth.

```mermaid
graph TB
    CacheSetup["cache.setup(config)"]
    
    subgraph "Storage Options"
        Memory["expiringdict<br/>(in-memory)"]
        Redis["Redis<br/>(persistent)"]
    end
    
    SingleProcess["Single Process<br/>Simple deployments"]
    MultiProcess["Multi-Process<br/>Gunicorn/CUDA"]
    
    CacheSetup --> Memory
    CacheSetup --> Redis
    
    Memory --> SingleProcess
    Redis --> MultiProcess
    
    style Memory fill:#f9f9f9,stroke:#333
    style Redis fill:#e6f3ff,stroke:#333
```

**Cache Storage Backend Selection**

Sources: [pyproject.toml:46](), [pyproject.toml:55](), [libretranslate/app.py:207]()

## Language Detection Cache

Language detection results are cached using Python's `functools.lru_cache` decorator to avoid repeated detection of the same text patterns. This is particularly effective because:

1. Users often translate similar phrases repeatedly
2. Language detection is computationally less expensive than translation but still benefits from caching
3. The LRU (Least Recently Used) eviction policy automatically manages memory

The language detection cache is implemented at the function level in the language detection module and does not require explicit configuration.

Sources: [libretranslate/app.py:26]()

## Request Cost Calculation

### Cost Components

LibreTranslate calculates request costs for rate limiting purposes based on multiple factors:

```mermaid
graph TB
    Request["Incoming Request"]
    
    subgraph "Cost Factors"
        BaseCost["Base Cost = 1"]
        BatchCost["Batch Cost = len(texts)"]
        TimeCost["Time Cost = duration / req_time_cost"]
        FileCost["File Cost = file_size / char_limit"]
    end
    
    Calculate["Final Cost = max(base_cost, time_cost)"]
    RateLimiter["Flask-Limiter deducts cost"]
    
    Request --> BaseCost
    Request --> BatchCost
    Request --> TimeCost
    Request --> FileCost
    
    BaseCost --> Calculate
    BatchCost --> Calculate
    TimeCost --> Calculate
    FileCost --> Calculate
    
    Calculate --> RateLimiter
    
    style Calculate fill:#ffffcc,stroke:#333
    style RateLimiter fill:#f9f9f9,stroke:#333
```

**Request Cost Calculation Flow**

Sources: [libretranslate/app.py:266-271](), [libretranslate/app.py:790](), [libretranslate/app.py:1007-1008]()

### Cost Calculation Implementation

The `limits_cost()` function determines the actual cost deducted from rate limits:

```mermaid
graph LR
    ReqCost["request.req_cost<br/>(default: 1)"]
    Duration["request.duration<br/>(seconds)"]
    TimeCostArg["args.req_time_cost<br/>(config param)"]
    
    Compute["cost = max(req_cost, ceil(duration / req_time_cost))"]
    
    ReqCost --> Compute
    Duration --> Compute
    TimeCostArg --> Compute
    
    style Compute fill:#f9f9f9,stroke:#333
```

**Request Cost Computation Logic**

The function implements a dual-cost system:
- **Explicit cost**: Set by request handlers based on batch size or file size
- **Time-based cost**: Calculated from request duration divided by `req_time_cost`

The higher of the two costs is used, ensuring that both resource-intensive operations and long-running requests are properly rate-limited.

**Specific cost assignments:**

1. **Single text translation**: `request.req_cost = 1` (implicit default)
2. **Batch translation**: `request.req_cost = max(1, len(q))` - cost equals number of texts
3. **File translation**: `request.req_cost = max(1, int(file_size / char_limit))` - proportional to file size

Sources: [libretranslate/app.py:266-271](), [libretranslate/main.py:69-74](), [libretranslate/default_values.py:85-88]()

### Request Duration Tracking

Request duration is tracked using `timeit.default_timer()` for high-precision timing:

```mermaid
sequenceDiagram
    participant Decorator as "@access_check decorator"
    participant Handler as "Route handler"
    participant Timer as "default_timer()"
    
    Decorator->>Timer: start_t = default_timer()
    Decorator->>Handler: Execute request
    Handler-->>Decorator: Response/Exception
    Decorator->>Timer: end_t = default_timer()
    Decorator->>Decorator: request.duration = max(end_t - start_t, 0)
    Decorator->>Decorator: Record metrics (if enabled)
    Decorator-->>Decorator: Return response
```

**Request Duration Measurement**

The duration is attached to the `request` object as `request.duration` and is used for:
- Time-based cost calculation in rate limiting
- Prometheus metrics recording
- Performance monitoring and debugging

Sources: [libretranslate/app.py:12](), [libretranslate/app.py:408-409](), [libretranslate/app.py:419]()

## Performance Monitoring

### Prometheus Metrics Integration

When metrics are enabled via `--metrics`, LibreTranslate exports detailed performance data through a `/metrics` endpoint:

```mermaid
graph TB
    MetricsFlag["--metrics flag"]
    MultiProcDir["PROMETHEUS_MULTIPROC_DIR<br/>env variable"]
    Setup["Setup metrics collectors"]
    
    subgraph "Metrics Types"
        Summary["measure_request<br/>(Summary)"]
        Gauge["gauge_request<br/>(Gauge)"]
    end
    
    subgraph "Labels"
        Endpoint["endpoint"]
        Status["status"]
        IP["request_ip"]
        APIKey["api_key"]
    end
    
    MetricsEndpoint["/metrics endpoint"]
    PrometheusServer["Prometheus Server"]
    
    MetricsFlag --> Setup
    MultiProcDir --> Setup
    Setup --> Summary
    Setup --> Gauge
    
    Summary --> Endpoint
    Summary --> Status
    Summary --> IP
    Summary --> APIKey
    
    Gauge --> Endpoint
    Gauge --> IP
    Gauge --> APIKey
    
    Summary --> MetricsEndpoint
    Gauge --> MetricsEndpoint
    
    MetricsEndpoint --> PrometheusServer
    
    style Summary fill:#e6f3ff,stroke:#333
    style Gauge fill:#e6f3ff,stroke:#333
    style MetricsEndpoint fill:#f9f9f9,stroke:#333
```

**Prometheus Metrics Architecture**

Sources: [libretranslate/app.py:306-331]()

### Metrics Collectors

Two primary collectors are configured:

#### 1. `measure_request` (Summary)

A Summary metric that records request durations with labels:
- `endpoint`: The route path (e.g., `/translate`)
- `status`: HTTP status code (200, 400, 403, 429, 500)
- `request_ip`: Client IP address
- `api_key`: API key used (or empty string if none)

Usage in code: `measure_request.labels(request.path, status, ip, ak).observe(request.duration)`

#### 2. `gauge_request` (Gauge)

A Gauge metric tracking in-flight requests with labels:
- `endpoint`: The route path
- `request_ip`: Client IP address
- `api_key`: API key used

Usage in code:
- `g.inc()` at request start
- `g.dec()` at request completion (in finally block)

Sources: [libretranslate/app.py:327-331](), [libretranslate/app.py:391-411]()

### Metrics Collection Flow

```mermaid
sequenceDiagram
    participant Client
    participant Wrapper as "measure_func wrapper"
    participant Handler as "Route handler"
    participant Metrics as "Prometheus collectors"
    
    Client->>Wrapper: Request
    Wrapper->>Wrapper: start_t = default_timer()
    Wrapper->>Metrics: gauge_request.inc()
    Wrapper->>Handler: Execute
    
    alt Success
        Handler-->>Wrapper: Response
        Wrapper->>Wrapper: status = 200
    else Exception
        Handler-->>Wrapper: HTTPException
        Wrapper->>Wrapper: status = exception.code
    end
    
    Wrapper->>Wrapper: duration = default_timer() - start_t
    Wrapper->>Metrics: measure_request.observe(duration)
    Wrapper->>Metrics: gauge_request.dec()
    Wrapper-->>Client: Response
```

**Metrics Collection Sequence**

The metrics wrapper (lines 392-411) ensures that:
1. In-flight gauge is always decremented (via `finally` block)
2. Duration is always recorded, even on exceptions
3. Invalid API keys are not recorded in metrics (sanitized to empty string)

Sources: [libretranslate/app.py:391-411]()

### Multi-Process Metrics Support

For multi-process deployments (e.g., with Gunicorn), Prometheus requires a shared directory for metric aggregation:

```mermaid
graph TB
    EnvCheck{"PROMETHEUS_MULTIPROC_DIR<br/>set?"}
    UseExisting["Use existing directory"]
    CreateDefault["Create db/prometheus/"]
    SetEnv["Set PROMETHEUS_MULTIPROC_DIR"]
    
    Workers["Multiple Worker Processes"]
    MetricFiles["Metric files in shared dir"]
    Aggregator["MultiProcessCollector"]
    Endpoint["/metrics endpoint"]
    
    EnvCheck -->|"Yes"| UseExisting
    EnvCheck -->|"No"| CreateDefault
    CreateDefault --> SetEnv
    UseExisting --> Workers
    SetEnv --> Workers
    
    Workers --> MetricFiles
    MetricFiles --> Aggregator
    Aggregator --> Endpoint
    
    style EnvCheck fill:#ffffcc,stroke:#333
    style Aggregator fill:#f9f9f9,stroke:#333
```

**Multi-Process Metrics Setup**

The application automatically creates a default directory at `db/prometheus` if the environment variable is not set. The `MultiProcessCollector` reads from this shared directory to aggregate metrics across all worker processes.

Sources: [libretranslate/app.py:307-311](), [libretranslate/app.py:323-325]()

## Storage Backends for Rate Limiting

### Rate Limit Storage Configuration

Flask-Limiter requires persistent storage to track rate limit counters across requests. LibreTranslate supports multiple storage backends:

| Storage URI | Backend | Use Case |
|-------------|---------|----------|
| `memory://` | In-memory dictionary | Development, single-process |
| `redis://host:port` | Redis | Production, multi-process |
| `redis+sentinel://...` | Redis Sentinel | High availability |
| `memcached://host:port` | Memcached | Alternative distributed cache |

The storage is configured via `--req-limit-storage` (or `LT_REQ_LIMIT_STORAGE`):

```bash
# Memory storage (default)
libretranslate --req-limit-storage "memory://"

# Redis storage
libretranslate --req-limit-storage "redis://localhost:6379"
```

Sources: [libretranslate/app.py:287](), [libretranslate/main.py:34-38](), [libretranslate/default_values.py:60-63]()

### Shared Storage for Multi-Process Coordination

The `--shared-storage` parameter configures storage for multi-process data sharing (separate from rate limiting):

```mermaid
graph TB
    SharedStorage["storage.setup(args.shared_storage)"]
    
    subgraph "Storage Types"
        Memory["memory://<br/>(single process)"]
        Redis["redis://<br/>(multi-process)"]
    end
    
    subgraph "Use Cases"
        FloodData["Flood protection data"]
        SecretData["Secret matching data"]
        TempData["Temporary shared state"]
    end
    
    SharedStorage --> Memory
    SharedStorage --> Redis
    
    Memory --> FloodData
    Memory --> SecretData
    Memory --> TempData
    
    Redis --> FloodData
    Redis --> SecretData
    Redis --> TempData
    
    style SharedStorage fill:#f9f9f9,stroke:#333
    style Memory fill:#e6f3ff,stroke:#333
    style Redis fill:#e6f3ff,stroke:#333
```

**Shared Storage Architecture**

The shared storage system is initialized early in application startup (line 206) and used by the flood protection and secret management systems to maintain state across worker processes.

Sources: [libretranslate/app.py:206](), [libretranslate/main.py:178-182](), [libretranslate/default_values.py:175-178]()

## Performance Optimization Strategies

### Summary of Optimization Techniques

| Technique | Implementation | Benefit |
|-----------|----------------|---------|
| Translation caching | `expiringdict` or Redis | Eliminates redundant translations |
| Language detection cache | `@lru_cache` decorator | Faster auto-detection |
| Request cost tracking | Duration-based rate limiting | Fair resource allocation |
| Prometheus metrics | Detailed performance monitoring | Observability and optimization |
| Multi-process support | Redis for shared state | Horizontal scaling |
| Batch processing | Single request for multiple texts | Reduced HTTP overhead |

### Key Configuration Parameters

```mermaid
graph TB
    subgraph "Cache Configuration"
        TransCache["--translation-cache<br/>Enable/disable translation cache"]
    end
    
    subgraph "Rate Limiting"
        ReqLimit["--req-limit<br/>Requests per minute"]
        TimeLimit["--req-time-cost<br/>Time-based cost calculation"]
        Storage["--req-limit-storage<br/>Storage backend"]
    end
    
    subgraph "Multi-Process"
        SharedStor["--shared-storage<br/>Shared state backend"]
        Threads["--threads<br/>Worker thread count"]
    end
    
    subgraph "Monitoring"
        Metrics["--metrics<br/>Enable Prometheus"]
        AuthToken["--metrics-auth-token<br/>Protect metrics endpoint"]
    end
    
    Performance["Overall Performance"]
    
    TransCache --> Performance
    ReqLimit --> Performance
    TimeLimit --> Performance
    Storage --> Performance
    SharedStor --> Performance
    Threads --> Performance
    Metrics --> Performance
    AuthToken --> Metrics
    
    style Performance fill:#ffffcc,stroke:#333
```

**Performance Configuration Parameters**

These parameters work together to optimize LibreTranslate's performance across different deployment scenarios, from single-process development environments to distributed production deployments with multiple worker processes.

Sources: [libretranslate/main.py:11-252](), [libretranslate/default_values.py:38-244]()

---

# Page: Security and Access Control

# Security and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/app.py](libretranslate/app.py)
- [libretranslate/default_values.py](libretranslate/default_values.py)
- [libretranslate/main.py](libretranslate/main.py)

</details>



This document describes the security mechanisms and access control systems implemented in LibreTranslate. It covers authentication, authorization, rate limiting, flood protection, and various security hardening features.

For information about API key database administration, see [API Keys and Rate Limiting](#2.4). For configuration of security-related options, see [Configuration Options](#3.4).

## Purpose and Scope

LibreTranslate implements a multi-layered security architecture to protect against abuse while maintaining an open, accessible translation service. The security system balances:

- **Public accessibility** - allowing anonymous usage with reasonable limits
- **Authenticated access** - providing enhanced capabilities for API key holders
- **Attack mitigation** - protecting against abuse, flooding, and automated attacks
- **Flexible deployment** - supporting various security postures from fully open to fully locked down

This document focuses on the request-level security mechanisms. It does not cover network-level security, container isolation, or infrastructure hardening.

## Access Control Architecture

The security system is implemented through several cooperating subsystems that form a defense-in-depth strategy:

```mermaid
graph TB
    Request["Incoming Request"]
    IPCheck["IP Ban Check<br/>(flood.is_banned)"]
    AccessDecorator["@access_check Decorator"]
    APIKeyValidation["API Key Validation<br/>(api_keys_db.lookup)"]
    OriginCheck["Origin Whitelist Check<br/>(require_api_key_origin)"]
    SecretCheck["Secret Match Check<br/>(secret.secret_match)"]
    FingerprintCheck["Fingerprint Check<br/>(flood.fingerprint_mismatch)"]
    UnderAttackCheck["Under Attack Mode Check"]
    RateLimiter["Flask-Limiter<br/>(Rate Limiting)"]
    RouteHandler["Route Handler<br/>(/translate, /detect, etc)"]
    FloodReport["Flood Protection<br/>(flood.report)"]
    
    Request --> AccessDecorator
    AccessDecorator --> IPCheck
    
    IPCheck -->|"Banned"| Abort403["403 Forbidden"]
    IPCheck -->|"Not Banned"| APIKeyValidation
    
    APIKeyValidation -->|"Valid Key"| RateLimiter
    APIKeyValidation -->|"Invalid Key"| Abort403b["403 Invalid API Key"]
    APIKeyValidation -->|"No Key"| OriginCheck
    
    OriginCheck -->|"Whitelisted"| RateLimiter
    OriginCheck -->|"Not Whitelisted"| SecretCheck
    
    SecretCheck -->|"Valid Secret"| RateLimiter
    SecretCheck -->|"Bogus Secret"| BogusResponse["200 with Emoji Response"]
    SecretCheck -->|"Invalid/Missing"| FingerprintCheck
    
    FingerprintCheck -->|"Fingerprint Match"| RateLimiter
    FingerprintCheck -->|"Fingerprint Mismatch"| UnderAttackCheck
    
    UnderAttackCheck -->|"Under Attack"| Abort400["400 API Key Required"]
    UnderAttackCheck -->|"Not Under Attack"| RateLimiter
    
    RateLimiter -->|"Limit Exceeded"| Abort429["429 Too Many Requests"]
    RateLimiter -->|"Within Limits"| RouteHandler
    
    Abort429 --> FloodReport
    FloodReport -->|"Threshold Exceeded"| BanIP["Ban IP Address"]
```

**Sources:** [libretranslate/app.py:333-420]()

## The @access_check Decorator

The `@access_check` decorator is the primary gatekeeper for all protected API endpoints. It wraps route handlers to enforce security policies before allowing request processing.

### Implementation

The decorator is defined in [libretranslate/app.py:333-420]() and performs checks in the following order:

1. **IP Ban Check** - Immediately rejects banned IPs
2. **API Key Validation** - Verifies key validity if provided
3. **Conditional Access Checks** - When no valid API key is present, evaluates:
   - Origin whitelist matching
   - Secret validation
   - Fingerprint consistency
   - Under attack mode status

### Usage Pattern

```python
@bp.post("/translate")
@access_check
def translate():
    # Translation logic here
```

Protected endpoints include:
- `/translate` - Text translation
- `/translate_file` - File translation
- `/detect` - Language detection

Exempt endpoints (using `@limiter.exempt`):
- `/` - Web UI
- `/languages` - Language list
- `/health` - Health check
- `/metrics` - Prometheus metrics (has separate auth)

**Sources:** [libretranslate/app.py:333-389](), [libretranslate/app.py:575-577](), [libretranslate/app.py:881-883]()

## API Key System

LibreTranslate supports both local and remote API key databases for managing per-user authentication and rate limits.

### Database Options

| Configuration | Type | Purpose |
|--------------|------|---------|
| `--api-keys` | Boolean | Enable API key database |
| `--api-keys-db-path` | String | Path to local SQLite database (default: `db/api_keys.db`) |
| `--api-keys-remote` | String | URL to remote API key validation service |

### Database Classes

```mermaid
graph LR
    APIKeyConfig["API Key Configuration<br/>(--api-keys, --api-keys-remote)"]
    
    APIKeyConfig -->|"Remote URL Set"| RemoteDatabase["RemoteDatabase<br/>(api_keys.py)"]
    APIKeyConfig -->|"Local Path"| LocalDatabase["Database<br/>(api_keys.py)"]
    
    RemoteDatabase -->|"HTTP Request"| RemoteEndpoint["Remote Validation<br/>Endpoint"]
    LocalDatabase -->|"SQL Query"| SQLiteDB["SQLite Database<br/>db/api_keys.db"]
    
    RemoteDatabase --> Lookup["lookup(api_key)<br/>Returns: (req_limit, char_limit)"]
    LocalDatabase --> Lookup
```

### API Key Extraction

API keys are extracted from requests using `get_req_api_key()` [libretranslate/app.py:80-87]():

- **JSON Requests**: Reads from `api_key` field in JSON body
- **Form Requests**: Reads from `api_key` form parameter

### Validation Flow

When API keys are enabled [libretranslate/app.py:341-347]():

1. Extract API key from request
2. If key provided and invalid → `403 Invalid API key`
3. If key provided and valid → Use key's rate limits
4. If no key → Proceed to conditional access checks

**Sources:** [libretranslate/app.py:80-87](), [libretranslate/app.py:257-262](), [libretranslate/app.py:341-347]()

## Rate Limiting

Rate limiting is implemented using Flask-Limiter with a moving-window strategy and dynamic cost calculation.

### Limiter Configuration

The limiter is configured in [libretranslate/app.py:264-295]():

```mermaid
graph TB
    LimiterSetup["Limiter Configuration"]
    
    LimiterSetup --> KeyFunc["Key Function<br/>(get_limits_key_func)"]
    LimiterSetup --> Limits["Default Limits<br/>(get_routes_limits)"]
    LimiterSetup --> Storage["Storage URI<br/>(req_limit_storage)"]
    LimiterSetup --> Cost["Cost Function<br/>(limits_cost)"]
    
    KeyFunc -->|"With API Keys"| APIKeyOrIP["API Key or IP Address"]
    KeyFunc -->|"Without API Keys"| IPOnly["IP Address Only"]
    
    Limits --> PerMinute["Per-Minute Limit<br/>(req_limit)"]
    Limits --> PerHour["Hourly Limits<br/>(hourly_req_limit)"]
    Limits --> PerDay["Daily Limit<br/>(daily_req_limit)"]
    
    Cost --> ReqCost["request.req_cost<br/>(batch size)"]
    Cost --> TimeCost["request.duration<br/>(execution time)"]
```

### Rate Limit Tiers

| Tier | Configuration | Default | Multiplier |
|------|--------------|---------|------------|
| Per-Minute | `--req-limit` | -1 (unlimited) | 1x |
| Hourly | `--hourly-req-limit` | -1 (disabled) | 60x (via `LT_HOURLY_REQ_LIMIT_MULTIPLIER`) |
| Daily | `--daily-req-limit` | -1 (disabled) | 1440x (via `LT_DAILY_REQ_LIMIT_MULTIPLIER`) |

### Dynamic Cost Calculation

Request cost is calculated in [libretranslate/app.py:266-271]():

```python
def limits_cost():
    req_cost = getattr(request, 'req_cost', 1)
    if args.req_time_cost > 0:
        return max(req_cost, int(math.ceil(getattr(request, 'duration', 0) / args.req_time_cost)))
    else:
        return req_cost
```

**Cost Factors:**
- **Batch Size**: Set via `request.req_cost` for batch translations [libretranslate/app.py:790]()
- **File Size**: Calculated as `file_size / char_limit` for file uploads [libretranslate/app.py:1007-1008]()
- **Execution Time**: If `--req-time-cost` is set, cost includes `duration / req_time_cost`

### API Key-Specific Limits

When API keys are enabled, limits are retrieved from the database [libretranslate/app.py:118-129]():

- Database returns tuple: `(req_limit, char_limit)`
- Limits are multiplied by tier-specific multipliers
- Character limit can be per-API-key or global default

**Sources:** [libretranslate/app.py:147-174](), [libretranslate/app.py:264-295](), [libretranslate/app.py:266-271]()

## Flood Protection

The flood protection system tracks rate limit violations and implements progressive IP banning.

### Flood Module Integration

Flood protection is initialized in [libretranslate/app.py:301]():

```python
flood.setup(args)
```

### Ban Mechanism

```mermaid
graph LR
    RateLimitExceeded["Rate Limit Exceeded<br/>(429 Response)"]
    
    RateLimitExceeded --> ErrorHandler["Error Handler<br/>(slow_down_error)"]
    ErrorHandler --> FloodReport["flood.report(ip)"]
    
    FloodReport --> IncrementCounter["Increment Violation<br/>Counter for IP"]
    IncrementCounter --> CheckThreshold{"Violations >=<br/>req_flood_threshold?"}
    
    CheckThreshold -->|"Yes"| BanIP["Ban IP Address<br/>(flood.is_banned = True)"]
    CheckThreshold -->|"No"| Continue["Allow Request"]
    
    BanIP --> Future403["Future Requests<br/>Return 403"]
```

### Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--req-flood-threshold` | -1 (disabled) | Number of violations before banning |

**Sources:** [libretranslate/app.py:430-433](), [libretranslate/app.py:301](), [libretranslate/app.py:338-339]()

## Secret-Based Authentication

The secret system provides an additional authentication mechanism for web UI users without requiring API keys.

### Secret Setup

Initialized in [libretranslate/app.py:302]():

```python
secret.setup(args)
```

### Secret Types

The system generates two types of secrets:

1. **Valid Secret** - Sent to legitimate web UI users
2. **Bogus Secret** - Sent to automated clients/bots

### Secret Extraction

Secrets are extracted using `get_req_secret()` [libretranslate/app.py:89-96]():

- **JSON Requests**: Reads from `secret` field
- **Form Requests**: Reads from `secret` parameter

### Validation Flow

When `--require-api-key-secret` is enabled [libretranslate/app.py:358-370]():

1. Extract secret from request
2. Check with `secret.secret_match(req_secret)`
3. If bogus secret detected → Return fake successful response with emoji
4. If valid secret → Allow request
5. If no/invalid secret → Require API key

### Web UI Integration

The web UI receives secrets via the JavaScript template [libretranslate/app.py:474-503]():

- Browser check via User-Agent header and cookie presence
- Valid users get real secret via `secret.get_current_secret_js()`
- Bots get bogus secret via `secret.get_bogus_secret_js()`
- Cookie `r=1` is set to track legitimate browsers

**Sources:** [libretranslate/app.py:358-370](), [libretranslate/app.py:466-503](), [libretranslate/app.py:89-96]()

## Fingerprint Tracking

Fingerprint tracking helps identify clients that attempt to bypass restrictions by rotating IP addresses.

### Fingerprint Generation

Generated in [libretranslate/app.py:114-115]():

```python
def get_fingerprint():
    return request.headers.get("User-Agent", "") + request.headers.get("Cookie", "")
```

The fingerprint combines:
- **User-Agent** header
- **Cookie** header

### Validation Flow

When `--require-api-key-fingerprint` is enabled [libretranslate/app.py:372-375]():

```python
if (args.require_api_key_fingerprint
    and key_missing):
    if flood.fingerprint_mismatch(ip, get_fingerprint()):
        need_key = True
```

The flood module tracks fingerprint consistency per IP address. If an IP changes fingerprints frequently (indicating automation or IP rotation), access is denied without an API key.

**Sources:** [libretranslate/app.py:114-115](), [libretranslate/app.py:372-375]()

## Under Attack Mode

Under attack mode is an emergency setting that requires all requests to have valid API keys.

### Activation

Enabled via configuration [libretranslate/default_values.py:160-163]():

```bash
--under-attack
# or
LT_UNDER_ATTACK=true
```

### Enforcement

When enabled [libretranslate/app.py:377-378]():

```python
if args.under_attack and key_missing:
    need_key = True
```

All conditional access mechanisms (origin whitelist, secrets, fingerprints) are bypassed. Only valid API keys are accepted.

### Web UI Indication

The frontend is notified of under attack mode [libretranslate/app.py:461]():

```python
render_template("index.html", under_attack=args.under_attack, ...)
```

**Sources:** [libretranslate/app.py:377-378](), [libretranslate/app.py:461](), [libretranslate/default_values.py:160-163]()

## Origin-Based Whitelisting

Origin whitelisting allows requests from specific domains to bypass API key requirements.

### Configuration

Set via [libretranslate/default_values.py:150-153]():

```bash
--require-api-key-origin "https://example.com"
# or
LT_REQUIRE_API_KEY_ORIGIN=https://example.com
```

### Validation

Implemented in [libretranslate/app.py:352-356]():

```python
if (args.require_api_key_origin
    and key_missing
    and not re.match(args.require_api_key_origin, request.headers.get("Origin", ""))
):
    need_key = True
```

The system uses regex matching on the `Origin` header. If the origin matches the configured pattern, the request proceeds without an API key.

**Sources:** [libretranslate/app.py:352-356](), [libretranslate/default_values.py:150-153]()

## Path Traversal Prevention

File download operations include path traversal protection to prevent unauthorized file access.

### Security Check

Implemented in [libretranslate/app.py:1038-1043]():

```python
filepath = os.path.join(get_upload_dir(), filename)
try:
    checked_filepath = security.path_traversal_check(filepath, get_upload_dir())
    if os.path.isfile(checked_filepath):
        filepath = checked_filepath
except security.SuspiciousFileOperationError:
    abort(400, description=_("Invalid filename"))
```

### Protection Mechanism

The `security.path_traversal_check()` function validates that:
- The resolved path is within the allowed directory
- No directory traversal sequences (`..`, absolute paths) escape the upload directory

This prevents attacks like:
- `/download_file/../../etc/passwd`
- `/download_file/%2e%2e%2f%2e%2e%2fpasswd`

**Sources:** [libretranslate/app.py:1038-1043]()

## Metrics Endpoint Security

The Prometheus metrics endpoint has separate authentication from the main API.

### Authentication

When `--metrics-auth-token` is configured [libretranslate/app.py:318-321]():

```python
if args.metrics_auth_token:
    authorization = request.headers.get('Authorization')
    if authorization != "Bearer " + args.metrics_auth_token:
        abort(401, description=_("Unauthorized"))
```

### Access Pattern

Metrics are accessed at `/metrics` and are exempt from standard rate limiting [libretranslate/app.py:315-316]():

```python
@bp.route("/metrics")
@limiter.exempt
def prometheus_metrics():
```

Clients must provide the token as a Bearer token:
```
Authorization: Bearer <metrics_auth_token>
```

**Sources:** [libretranslate/app.py:315-325]()

## Request Processing Flow

The complete security and processing flow for a protected endpoint:

```mermaid
sequenceDiagram
    participant Client
    participant AccessCheck as "@access_check"
    participant Flood as "flood module"
    participant APIKeyDB as "api_keys_db"
    participant Secret as "secret module"
    participant Limiter as "Flask-Limiter"
    participant Handler as "Route Handler"
    
    Client->>AccessCheck: Request /translate
    AccessCheck->>AccessCheck: get_remote_address()
    
    AccessCheck->>Flood: is_banned(ip)
    alt IP Banned
        Flood-->>Client: 403 Too many violations
    end
    
    AccessCheck->>AccessCheck: get_req_api_key()
    
    alt API Key Provided
        AccessCheck->>APIKeyDB: lookup(api_key)
        alt Invalid Key
            APIKeyDB-->>Client: 403 Invalid API key
        else Valid Key
            APIKeyDB-->>AccessCheck: (req_limit, char_limit)
        end
    else No API Key
        AccessCheck->>AccessCheck: Check require_api_key_origin
        alt Origin Not Whitelisted
            AccessCheck->>AccessCheck: get_req_secret()
            AccessCheck->>Secret: secret_match(req_secret)
            alt Bogus Secret
                Secret-->>Client: 200 Emoji Response
            else Invalid Secret
                AccessCheck->>AccessCheck: get_fingerprint()
                AccessCheck->>Flood: fingerprint_mismatch(ip, fingerprint)
                alt Fingerprint Mismatch or Under Attack
                    AccessCheck-->>Client: 400 API Key Required
                end
            end
        end
    end
    
    AccessCheck->>Limiter: Check rate limits
    alt Rate Limit Exceeded
        Limiter->>Flood: report(ip)
        Limiter-->>Client: 429 Too Many Requests
    end
    
    AccessCheck->>Handler: Execute route logic
    Handler->>Handler: Process translation
    Handler-->>Client: 200 Translation Result
```

**Sources:** [libretranslate/app.py:333-420]()

## Security Configuration Reference

Complete table of security-related configuration options:

| Option | Environment Variable | Default | Purpose |
|--------|---------------------|---------|---------|
| `--api-keys` | `LT_API_KEYS` | `false` | Enable API key database |
| `--api-keys-db-path` | `LT_API_KEYS_DB_PATH` | `db/api_keys.db` | Local API key database path |
| `--api-keys-remote` | `LT_API_KEYS_REMOTE` | ` ` | Remote API key validation URL |
| `--req-limit` | `LT_REQ_LIMIT` | `-1` | Requests per minute limit |
| `--hourly-req-limit` | `LT_HOURLY_REQ_LIMIT` | `-1` | Requests per hour limit |
| `--daily-req-limit` | `LT_DAILY_REQ_LIMIT` | `-1` | Requests per day limit |
| `--req-flood-threshold` | `LT_REQ_FLOOD_THRESHOLD` | `-1` | Violations before IP ban |
| `--req-time-cost` | `LT_REQ_TIME_COST` | `-1` | Request cost based on execution time |
| `--req-limit-storage` | `LT_REQ_LIMIT_STORAGE` | `memory://` | Rate limiter storage backend |
| `--require-api-key-origin` | `LT_REQUIRE_API_KEY_ORIGIN` | ` ` | Regex for whitelisted origins |
| `--require-api-key-secret` | `LT_REQUIRE_API_KEY_SECRET` | `false` | Require secret or API key |
| `--require-api-key-fingerprint` | `LT_REQUIRE_API_KEY_FINGERPRINT` | `false` | Track fingerprint consistency |
| `--under-attack` | `LT_UNDER_ATTACK` | `false` | Force API key requirement |
| `--metrics-auth-token` | `LT_METRICS_AUTH_TOKEN` | ` ` | Bearer token for /metrics |
| `--char-limit` | `LT_CHAR_LIMIT` | `-1` | Maximum characters per request |
| `--batch-limit` | `LT_BATCH_LIMIT` | `-1` | Maximum batch translation size |

**Sources:** [libretranslate/default_values.py:38-244](), [libretranslate/main.py:11-252]()

## Error Responses

Security violations return specific HTTP status codes:

| Status Code | Handler | Trigger | Response Format |
|------------|---------|---------|-----------------|
| 400 | `invalid_api()` | Missing parameters, API key required | `{"error": "..."}` |
| 401 | N/A | Unauthorized metrics access | `{"error": "Unauthorized"}` |
| 403 | `denied()` | Banned IP, invalid API key | `{"error": "..."}` |
| 429 | `slow_down_error()` | Rate limit exceeded | `{"error": "Slowdown: ..."}` |

**Sources:** [libretranslate/app.py:422-437]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARK.md](TRADEMARK.md)
- [VERSION](VERSION)
- [pyproject.toml](pyproject.toml)

</details>



This guide is designed for developers who want to contribute to the LibreTranslate project. It covers the development environment setup, workflow, testing procedures, and deployment methods. For information on adding new languages or language models, see [Adding New Languages](#7.2).

## Development Environment Setup

Setting up your development environment is the first step to contributing to LibreTranslate.

### Prerequisites

Before starting development, ensure you have the following prerequisites installed:

- Python 3.8 or higher
- cmake (for building dependencies)
- Git

For Debian/Ubuntu systems:
```bash
sudo apt-get install cmake
```

For Fedora/RHEL systems:
```bash
sudo dnf install cmake
```

### Getting Started

LibreTranslate uses [hatch](https://hatch.pypa.io) for dependency management and development workflow:

1. Install hatch:
```bash
pipx install hatch
```

2. Clone the repository:
```bash
git clone https://github.com/LibreTranslate/LibreTranslate.git
cd LibreTranslate
```

3. Start the development server:
```bash
hatch run dev --debug
```

This will automatically create a virtual environment, install dependencies, and start the application with debug mode enabled. You can access the application at http://localhost:5000.

Sources: [CONTRIBUTING.md:21-44]()

## Development Workflow

The LibreTranslate development workflow follows standard open-source practices with some project-specific tooling.

```mermaid
flowchart TD
    Start["Clone Repository"] --> Setup["Setup Environment with Hatch"]
    Setup --> Branch["Create Feature Branch"]
    Branch --> Develop["Make Code Changes"]
    Develop --> PreCommit["Pre-commit Hooks Run"]
    PreCommit --> Test["Run Tests"]
    Test -->|Pass| PR["Create Pull Request"]
    Test -->|Fail| Develop
    PR --> CITests["CI Tests Run on GitHub"]
    CITests -->|Pass| CodeReview["Code Review"]
    CITests -->|Fail| Develop
    CodeReview -->|Approved| Merge["Merge to Main"]
    CodeReview -->|Changes Requested| Develop
    Merge --> Release["New Release Tagged"]
    Release --> Publish["Automated Publishing"]
    Publish --> PyPI["PyPI Package"]
    Publish --> Docker["Docker Images"]
```

### Working with the Code

1. Create a new shell in the virtual environment:
```bash
hatch shell
```

2. Run the application from the shell:
```bash
libretranslate [args]
# Or
python main.py [args]
```

### Pre-commit Hooks

The project uses pre-commit hooks to ensure code quality. These are automatically installed when using hatch and run before each commit:

- Check for large files
- Validate TOML files
- Validate JSON files

You can bypass pre-commit checks if necessary with:
```bash
git commit --no-verify -m "Fix"
```

Sources: [CONTRIBUTING.md:45-56](), [.pre-commit-config.yaml:1-15]()

## Testing

LibreTranslate has a comprehensive test suite that should be run before submitting contributions.

### Running Tests Locally

Use the following command to run the test suite:

```bash
hatch run test
```

To display all `print()` statements for debugging:

```bash
hatch run test -s
```

To run tests across multiple Python versions:

```bash
hatch run all:test
```

If you need to clean your virtual environment:

```bash
hatch env prune
```

### Continuous Integration

The project uses GitHub Actions for continuous integration testing. Tests are automatically run on:
- Pull requests to the main branch
- Pushes to the main branch
- Manual triggers

The CI pipeline tests the code on Python 3.8, 3.9, and 3.10 to ensure compatibility.

```mermaid
flowchart TD
    PR["Pull Request/Push to Main"] --> RunTests["GitHub Action: Run Tests"]
    RunTests --> PythonTests["Python Tests Matrix"]
    RunTests --> DockerBuild["Docker Build Test"]
    PythonTests --> Python38["Python 3.8"]
    PythonTests --> Python39["Python 3.9"]
    PythonTests --> Python310["Python 3.10"]
    Python38 --> InstallDeps["Install Dependencies"]
    Python39 --> InstallDeps
    Python310 --> InstallDeps
    InstallDeps --> BuildLocales["Compile Locales"]
    BuildLocales --> PyTest["Run Pytest"]
    DockerBuild --> StandardBuild["Build Standard Image"]
    DockerBuild --> ModelsBuild["Build with Models"]
    PyTest -->|Success| Status["Update Status: Success"]
    PyTest -->|Failure| Status["Update Status: Failure"]
    StandardBuild --> Status
    ModelsBuild --> Status
```

Sources: [.github/workflows/run-tests.yml:1-50](), [CONTRIBUTING.md:57-82]()

## Building and Deployment

LibreTranslate can be built and deployed in several ways. This section covers the most common methods.

### Building with Docker

To build a Docker image:

```bash
docker build -f docker/Dockerfile [--build-arg with_models=true] -t libretranslate .
```

For offline environments, add the `--build-arg with_models=true` parameter to download language models during the build process.

To run the built image:

```bash
docker run -it -p 5000:5000 libretranslate [args]
```

Alternatively, use Docker Compose:

```bash
docker compose up -d --build
```

Notes on Docker deployment:
- Models are stored at `/home/libretranslate/.local/share` and `/home/libretranslate/.local/cache`
- Use volumes to persist models
- Use `--update-models` to update language models

```mermaid
flowchart TD
    Start["Start Docker Build"] --> StandardImage["Standard Build"]
    Start --> OfflineImage["Offline Build (with models)"]
    
    StandardImage --> BuildBase["Build Base Image"]
    OfflineImage --> BuildBase
    OfflineImage --> DownloadModels["Download Language Models"]
    
    BuildBase --> InstallDeps["Install Dependencies"]
    InstallDeps --> SetupApp["Setup Application"]
    DownloadModels --> SetupApp
    
    SetupApp --> FinalImage["Final Docker Image"]
    
    FinalImage --> RunContainer["Run Container"]
    RunContainer --> MountVolumes["Optional: Mount Volumes for Models"]
    RunContainer --> SetEnvVars["Set Environment Variables"]
    
    MountVolumes --> AppRunning["Running Application"]
    SetEnvVars --> AppRunning
```

### Kubernetes Deployment

LibreTranslate provides a Kubernetes deployment template in `k8s.yaml`. This template includes:
- ConfigMap for configuration
- Deployment specification
- Service definition
- Ingress configuration with TLS

Key configuration options in the Kubernetes deployment:
- Language selection via environment variables
- API key configuration
- Resource limits (memory and CPU)
- TLS configuration for secure access

Sources: [CONTRIBUTING.md:83-113](), [k8s.yaml:1-85]()

## Automated Publishing Workflow

LibreTranslate uses GitHub Actions to automate the publishing process for PyPI packages and Docker images.

### PyPI Package Publication

When a new release is created on GitHub, the following automated steps occur:

1. Tests are run to ensure the code is stable
2. Locales are compiled
3. The package is built
4. The package is published to PyPI

```mermaid
flowchart TD
    Release["GitHub Release Created"] --> RunTests["Run Tests"]
    RunTests -->|Pass| BuildPkg["Build Package"]
    BuildPkg --> CompileLocales["Compile Locales"]
    CompileLocales --> BuildDist["Build Distribution"]
    BuildDist --> PublishPyPI["Publish to PyPI"]
    RunTests -->|Fail| Abort["Abort Publication"]
```

### Docker Image Publication

Docker images are automatically built and published in these situations:
- Pushes to the main branch
- New version tags

The workflow builds and publishes:
- Standard images for multiple architectures (amd64, arm64)
- CUDA-enabled images for GPU support

```mermaid
flowchart TD
    Trigger["Push to Main/Tag"] --> SetupBuildx["Setup Docker Buildx"]
    SetupBuildx --> Login["Docker Hub Login"]
    Login --> GetVars["Get Version Variables"]
    GetVars --> BuildStandard["Build Standard Images"]
    BuildStandard --> PublishStandard["Publish Standard Images"]
    PublishStandard --> FreeDisk["Free Disk Space"]
    FreeDisk --> BuildCuda["Build CUDA Images"]
    BuildCuda --> PublishCuda["Publish CUDA Images"]
    
    subgraph "Standard Build"
    BuildStandard --> AMD64["AMD64 Architecture"]
    BuildStandard --> ARM64["ARM64 Architecture"]
    end
    
    subgraph "CUDA Build"
    BuildCuda --> CudaAMD64["CUDA AMD64 Build"]
    end
```

Sources: [.github/workflows/publish-package.yml:1-41](), [.github/workflows/publish-docker.yml:1-74]()

## Troubleshooting

### Externally Managed Environment

If you encounter an "externally-managed-environment" error while installing packages, your system's Python is likely managed by the operating system. Use a virtual environment to avoid conflicts:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[test]"
```

This prevents pip packages from conflicting with system packages.

Sources: [CONTRIBUTING.md:114-137]()

## Contribution Guidelines

When contributing to LibreTranslate, please follow these guidelines:

1. Create a feature branch for your changes
2. Ensure pre-commit hooks run successfully
3. Run the test suite to verify your changes
4. Submit a pull request with a clear description of changes
5. Respond to feedback during code review

For major changes, consider opening an issue first to discuss proposed changes.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARK.md](TRADEMARK.md)
- [VERSION](VERSION)
- [pyproject.toml](pyproject.toml)

</details>



This page provides instructions for setting up a local development environment to contribute to or extend LibreTranslate. It covers installing dependencies, configuring the development tools, and running the application in development mode.

For information about building and testing, see [Building and Testing](#7.2). For contribution guidelines and code standards, see [Contributing](#7.3). For production installation methods, see [Python Installation](#3.1).

---

## Prerequisites

Before setting up the development environment, install the following system dependencies:

| Dependency | Purpose | Debian/Ubuntu | Fedora/RHEL |
|------------|---------|---------------|-------------|
| `cmake` | Required for building native extensions | `sudo apt-get install cmake` | `sudo dnf install cmake` |
| Python 3.8+ | Runtime environment | Usually pre-installed | Usually pre-installed |
| `git` | Version control | `sudo apt-get install git` | `sudo dnf install git` |

The project supports Python versions 3.8 through 3.13, as defined in [pyproject.toml:29-34]().

**Sources:** [CONTRIBUTING.md:5-19](), [pyproject.toml:6](), [pyproject.toml:25-35]()

---

## Development Tool: Hatch

LibreTranslate uses [`hatch`](https://hatch.pypa.io) as its primary development tool. Hatch provides:

- **Virtual environment management**: Automatically creates and manages isolated Python environments
- **Script execution**: Defines convenient commands for common development tasks
- **Dependency resolution**: Handles installation of all required packages
- **Pre-commit integration**: Automatically enables code quality checks

### Installing Hatch

Install hatch globally using `pipx` (recommended):

```bash
pipx install hatch
```

Alternatively, use `pip`:

```bash
pip install --user hatch
```

**Sources:** [CONTRIBUTING.md:23-27]()

---

## Setting Up the Development Environment

### Clone the Repository

```bash
git clone https://github.com/LibreTranslate/LibreTranslate.git
cd LibreTranslate
```

### Automatic Environment Setup

When you first run a hatch command, it automatically:

1. Creates a virtual environment in `.hatch/` directory
2. Installs all dependencies from [pyproject.toml:38-61]()
3. Installs test dependencies from [pyproject.toml:68-75]()
4. Configures pre-commit hooks via [pyproject.toml:96-98]()

```mermaid
graph TB
    Clone["git clone repository"]
    HatchCmd["Run hatch command<br/>(e.g., hatch run dev)"]
    DetectEnv["Hatch detects no environment exists"]
    CreateEnv["Create virtual environment<br/>in .hatch/envs/default/"]
    InstallDeps["Install dependencies<br/>from [project.dependencies]"]
    InstallTestDeps["Install test dependencies<br/>from [project.optional-dependencies.test]"]
    PreCommit["Run post-install-commands:<br/>pre-commit install"]
    Ready["Development environment ready"]
    
    Clone --> HatchCmd
    HatchCmd --> DetectEnv
    DetectEnv --> CreateEnv
    CreateEnv --> InstallDeps
    InstallDeps --> InstallTestDeps
    InstallTestDeps --> PreCommit
    PreCommit --> Ready
```

**Development Environment Initialization Workflow**

**Sources:** [CONTRIBUTING.md:29-36](), [pyproject.toml:92-98]()

---

## Hatch Environment Configuration

The development environment is configured in [pyproject.toml:92-115](). Here's the structure:

```mermaid
graph LR
    subgraph "pyproject.toml"
        Envs["[tool.hatch.envs.default]"]
        Features["features = ['test']"]
        PostInstall["post-install-commands"]
        Scripts["[tool.hatch.envs.default.scripts]"]
    end
    
    subgraph "Scripts Available"
        Dev["dev:<br/>python main.py {args}"]
        Locales["locales:<br/>compile_locales.py"]
        Fmt["fmt:<br/>pre-commit run --all"]
        Test["test:<br/>fmt + pytest"]
        Cov["cov:<br/>pytest --cov-report html"]
    end
    
    subgraph "Post-Install Actions"
        PreCommitInstall["pre-commit install"]
    end
    
    Envs --> Features
    Envs --> PostInstall
    Envs --> Scripts
    
    PostInstall --> PreCommitInstall
    Scripts --> Dev
    Scripts --> Locales
    Scripts --> Fmt
    Scripts --> Test
    Scripts --> Cov
```

**Hatch Environment Configuration Structure**

### Key Environment Settings

| Configuration | Location | Purpose |
|---------------|----------|---------|
| `features = ["test"]` | [pyproject.toml:93-95]() | Includes test dependencies in development environment |
| `post-install-commands` | [pyproject.toml:96-98]() | Runs `pre-commit install` after environment creation |
| `[tool.hatch.envs.default.scripts]` | [pyproject.toml:101-115]() | Defines development commands |

**Sources:** [pyproject.toml:92-115]()

---

## Running LibreTranslate in Development Mode

### Using hatch run dev

The primary way to run LibreTranslate in development:

```bash
hatch run dev --debug
```

This executes the `dev` script defined in [pyproject.toml:102](), which runs:

```bash
python main.py {args}
```

The `--debug` flag enables Flask's debug mode with:
- Automatic reloading on code changes
- Detailed error messages
- Interactive debugger

After starting, open a web browser to `http://localhost:5000`.

**Sources:** [CONTRIBUTING.md:38-44](), [pyproject.toml:102]()

### Using hatch shell

For an interactive development session:

```bash
hatch shell
```

This activates the virtual environment in your current shell. You can then run:

```bash
libretranslate [args]
# or
python main.py [args]
```

The `libretranslate` command is defined as an entry point in [pyproject.toml:63-65]().

**Sources:** [CONTRIBUTING.md:46-53](), [pyproject.toml:63-66]()

### Development Workflow Sequence

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Hatch as "Hatch CLI"
    participant Env as "Virtual Environment"
    participant Flask as "Flask Application"
    participant Browser as "Web Browser"
    
    Dev->>Hatch: hatch run dev --debug
    Hatch->>Env: Activate .hatch/envs/default
    Hatch->>Env: Execute: python main.py --debug
    Env->>Flask: Import libretranslate.main
    Flask->>Flask: create_app() factory
    Flask->>Flask: Initialize components
    Flask-->>Browser: Server listening on :5000
    
    Note over Flask,Browser: Development mode active:<br/>- Auto-reload on changes<br/>- Debug logging
    
    Dev->>Dev: Edit source code
    Flask->>Flask: Detect file change
    Flask->>Flask: Reload application
    Flask-->>Browser: Updated server
```

**Development Mode Execution Flow**

**Sources:** [pyproject.toml:102](), [CONTRIBUTING.md:38-53]()

---

## Pre-commit Hooks

LibreTranslate uses [pre-commit](https://pre-commit.com/) to enforce code quality standards before commits. The hooks are automatically installed when the hatch environment is created.

### What Pre-commit Does

Pre-commit runs automatically before each `git commit` to:
- Format code
- Check syntax
- Verify code standards
- Run linters

### Configuration

The pre-commit configuration (not shown in provided files, but referenced in [pyproject.toml:97]()) defines the hooks to run.

### Running Manually

Format all files without committing:

```bash
hatch run fmt
```

This executes [pyproject.toml:104-106]():

```bash
pre-commit run --all --all-files
```

### Bypassing Pre-commit

If necessary, bypass pre-commit checks:

```bash
git commit --no-verify -m "Fix"
```

**Sources:** [CONTRIBUTING.md:36](), [CONTRIBUTING.md:36](), [pyproject.toml:72](), [pyproject.toml:104-106]()

---

## Available Development Scripts

Hatch provides convenient scripts for common development tasks:

| Command | Script Definition | Purpose |
|---------|-------------------|---------|
| `hatch run dev` | `python main.py {args}` | Run LibreTranslate in development mode |
| `hatch run locales` | `python scripts/compile_locales.py` | Compile translation files |
| `hatch run fmt` | `pre-commit run --all --all-files` | Format code and run linters |
| `hatch run test` | `fmt` + `pytest {args}` | Run formatting and tests |
| `hatch run cov` | `pytest --cov-report html` + serve | Generate and view coverage report |

### Examples

Run with custom arguments:

```bash
hatch run dev --host 0.0.0.0 --port 8080
```

Compile locales after editing translation files:

```bash
hatch run locales
```

Run tests with verbose output:

```bash
hatch run test -v
```

**Sources:** [pyproject.toml:101-115]()

---

## Testing Across Python Versions

The project is tested against multiple Python versions using hatch's matrix feature.

### Matrix Configuration

[pyproject.toml:118-119]() defines:

```toml
[[tool.hatch.envs.all.matrix]]
python = ["3.8", "3.9", "3.10", "3.11", "3.12", "3.13"]
```

### Running Tests on All Versions

```bash
hatch run all:test
```

This creates separate environments for each Python version and runs tests in each.

**Sources:** [CONTRIBUTING.md:72-74](), [pyproject.toml:118-119]()

---

## Alternative Setup: Direct pip Installation

If you prefer not to use hatch, you can use `pip` directly:

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with test dependencies
pip install -e ".[test]"

# Run the application
python main.py [args]
```

**Note:** This approach requires manual management of:
- Virtual environment activation
- Pre-commit hook installation (`pre-commit install`)
- Dependency updates

**Sources:** [CONTRIBUTING.md:55]()

---

## Cleaning the Environment

Remove the hatch virtual environment:

```bash
hatch env prune
```

This deletes all environments in `.hatch/envs/`, forcing recreation on the next hatch command.

**Sources:** [CONTRIBUTING.md:78-80]()

---

## Project Structure Overview

Key files and directories for development:

```mermaid
graph TB
    Root["/"]
    PyProject["pyproject.toml<br/>Project configuration<br/>Dependencies<br/>Hatch scripts"]
    Version["VERSION<br/>Version number"]
    MainPy["main.py<br/>CLI entry point"]
    LibreTranslate["libretranslate/<br/>Application code"]
    Scripts["scripts/<br/>Utility scripts"]
    Tests["tests/<br/>Test suite"]
    Locales["locales/<br/>Translation files"]
    
    Root --> PyProject
    Root --> Version
    Root --> MainPy
    Root --> LibreTranslate
    Root --> Scripts
    Root --> Tests
    Root --> Locales
    
    LibreTranslate --> AppPy["app.py<br/>Flask factory"]
    LibreTranslate --> DefaultValues["default_values.py<br/>Configuration"]
    LibreTranslate --> Manage["manage.py<br/>ltmanage CLI"]
    
    Scripts --> CompileLocales["compile_locales.py<br/>Translation compilation"]
```

**Key Development Files and Directories**

| Path | Purpose |
|------|---------|
| `pyproject.toml` | Project metadata, dependencies, hatch configuration |
| `VERSION` | Current version number (referenced by hatch) |
| `main.py` | Entry point for running LibreTranslate |
| `libretranslate/` | Main application package |
| `libretranslate/app.py` | Flask application factory |
| `scripts/compile_locales.py` | Compiles `.po` files to `.mo` files |
| `tests/` | Test suite (see [Building and Testing](#7.2)) |

**Sources:** [pyproject.toml:1-144](), [VERSION:1]()

---

## Understanding pyproject.toml

The [pyproject.toml]() file is the central configuration file:

### Build System

[pyproject.toml:1-3]() configures hatchling as the build backend:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### Project Metadata

[pyproject.toml:5-36]() defines:
- Project name: `libretranslate`
- Supported Python versions: `>=3.8`
- License: GNU Affero General Public License v3
- Entry points: `libretranslate` and `ltmanage` commands

### Dependencies

Core dependencies are listed in [pyproject.toml:38-61](). Key dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `argos-translate-lt` | 1.12.1 | Core translation engine |
| `Flask` | 2.2.5 | Web framework |
| `Flask-Babel` | 3.1.0 | Internationalization |
| `Flask-Limiter` | 2.6.3 | Rate limiting |
| `waitress` | 2.1.2 | Production WSGI server |
| `APScheduler` | 3.11.2 | Background task scheduling |

### Versioning

Version is read from the `VERSION` file via [pyproject.toml:123-125]():

```toml
[tool.hatch.version]
path = "VERSION"
pattern = "^(?P<version>[0-9]*.[0-9]*.[0-9]*)$"
```

**Sources:** [pyproject.toml:1-144]()

---

## Environment Variables

For development, you may need to set environment variables prefixed with `LT_` to configure the application. These are documented in [Configuration Options](#3.4).

Common development settings:
- `LT_DEBUG=1` - Enable debug mode
- `LT_HOST=0.0.0.0` - Bind to all interfaces
- `LT_PORT=5000` - Set port number

**Sources:** [pyproject.toml:1-144]()

---

## Handling "Externally Managed Environment" Error

On some Linux distributions (Debian 12+, Ubuntu 23.04+), you may encounter:

```
error: externally-managed-environment
```

This occurs when the OS manages Python for system functionality. Solutions:

1. **Use hatch** (recommended): Hatch automatically handles virtual environments
2. **Use venv manually**: See [Alternative Setup: Direct pip Installation](#alternative-setup-direct-pip-installation) above
3. **Never use `pip install` system-wide** when developing

**Sources:** [CONTRIBUTING.md:114-137]()

---

## Next Steps

After setting up your development environment:

1. **Run the application**: `hatch run dev --debug`
2. **Make changes**: Edit code in `libretranslate/`
3. **Test changes**: See [Building and Testing](#7.2) for running tests
4. **Read contribution guidelines**: See [Contributing](#7.3) for code standards and trademark policies

**Sources:** [CONTRIBUTING.md:1-138]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-docker.yml](.github/workflows/publish-docker.yml)
- [.github/workflows/publish-package.yml](.github/workflows/publish-package.yml)
- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARK.md](TRADEMARK.md)
- [VERSION](VERSION)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive documentation on how to build LibreTranslate from source and how to test the codebase. It covers local development setup, test execution, CI/CD pipelines, and release processes. For information about installing and deploying LibreTranslate, see [Installation and Deployment](#3).

## Development Setup

To build LibreTranslate from source and set up a development environment, you need to clone the repository and install the dependencies.

### Prerequisites

- Python 3.8 or newer
- Git
- Pip package manager

### Setting Up Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/LibreTranslate/LibreTranslate.git
   cd LibreTranslate
   ```

2. Install dependencies using hatch:
   ```bash
   pipx install hatch
   ```

3. Generate locale files:
   ```bash
   hatch run locales
   ```

4. Run the development server:
   ```bash
   hatch run dev
   ```

Sources: [main.py:1-5](), [.github/workflows/run-tests.yml:32-35]()

## Development Workflow

The following diagram illustrates the typical development workflow for LibreTranslate:

```mermaid
flowchart TD
    A["Developer Environment"] --> B["Code Changes"]
    B --> C["Local Testing"]
    C --> D["Create Pull Request"]
    D --> E["GitHub Actions Tests"]
    E -->|"Tests Pass"| F["Merge to Main"]
    F --> G["Release Creation"]
    G --> H["Publish Package/Docker Images"]
    E -->|"Tests Fail"| B
```

Sources: [.github/workflows/run-tests.yml:3-9](), [.github/workflows/publish-package.yml:2-7]()

## Testing LibreTranslate

LibreTranslate uses pytest for testing. Tests are located in the `tests/` directory.

### Running Tests Locally

To run the test suite locally:

```bash
hatch run test
```

This command will run all tests in the test suite. You can also run specific tests by providing the test file path to pytest.

### Test Categories

The test suite includes various types of tests:

- Unit tests: Test individual components in isolation
- Integration tests: Test interactions between components
- API tests: Test the REST API endpoints
- Translation tests: Test the translation functionality

### Testing with Docker

You can also test the Docker build process locally:

```bash
docker build -f docker/Dockerfile -t libretranslate .
```

To test with specific language models:

```bash
docker build -f docker/Dockerfile -t libretranslate --build-arg models=en,es .
```

Sources: [.github/workflows/run-tests.yml:36-37](), [.github/workflows/run-tests.yml:44-49]()

## CI/CD Pipeline Architecture

LibreTranslate uses GitHub Actions for continuous integration and continuous deployment. The following diagram illustrates the CI/CD pipeline architecture:

```mermaid
graph TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        Push["Push to Main"]
        Release["Release Creation"]
        Manual["Manual Trigger"]
    end

    subgraph "CI Workflows"
        RunTests["Run Tests Workflow"]
        DockerBuild["Docker Build Test"]
    end

    subgraph "CD Workflows"
        PublishPyPI["Publish to PyPI"]
        PublishDocker["Publish Docker Images"]
    end

    PR --> RunTests
    Push --> RunTests
    Push --> PublishDocker
    Release --> PublishPyPI
    Manual --> PublishPyPI

    RunTests --> DockerBuild
    PublishPyPI -->|"Requires"| RunTests
```

Sources: [.github/workflows/run-tests.yml:3-15](), [.github/workflows/publish-package.yml:2-7](), [.github/workflows/publish-docker.yml:3-9]()

## GitHub Actions Workflows

LibreTranslate uses three main GitHub Actions workflows for building and testing:

### 1. Run Tests Workflow

This workflow runs the test suite on pushes to the main branch, pull requests, and when called by other workflows.

```mermaid
flowchart TD
    A["Trigger: PR/Push to Main/Workflow Call"] --> B["Setup Python Matrix"]
    B --> C["Install Dependencies"]
    C --> D["Generate Locales"]
    D --> E["Run pytest"]
    C --> F["Test Docker Build"]
    F --> G["Test Docker Build with Models"]
```

Key features:
- Tests on multiple Python versions (3.8, 3.9, 3.10)
- Tests Docker build process
- Triggered automatically on PRs and pushes to main

Sources: [.github/workflows/run-tests.yml:16-49]()

### 2. Publish Package Workflow

This workflow publishes the package to PyPI when a new release is created on GitHub.

```mermaid
flowchart TD
    A["Trigger: Release Creation/Manual"] --> B["Run Tests Workflow"]
    B -->|"Tests Pass"| C["Setup Python"]
    C --> D["Install Build Dependencies"]
    D --> E["Compile Locales"]
    E --> F["Build Package"]
    F --> G["Publish to PyPI"]
```

Key features:
- Runs tests before publishing
- Compiles locale files
- Builds and publishes the package to PyPI

Sources: [.github/workflows/publish-package.yml:9-40]()

### 3. Publish Docker Workflow

This workflow builds and publishes Docker images on pushes to main and when tags are created.

```mermaid
flowchart TD
    A["Trigger: Push to Main/Tag Creation"] --> B["Setup Docker Buildx"]
    B --> C["Login to Docker Hub"]
    C --> D["Set Build Variables"]
    D --> E["Build Multi-platform Images"]
    E --> F["Free Disk Space"]
    F --> G["Build CUDA Image"]
```

Key features:
- Builds multi-platform images (amd64, arm64)
- Builds CUDA-enabled image for amd64
- Tags images based on git tags or as 'latest'

Sources: [.github/workflows/publish-docker.yml:10-73]()

## Building for Distribution

### PyPI Package

To build the LibreTranslate package for PyPI:

1. Install build dependencies:
   ```bash
   pip install build Babel==2.11.0
   ```

2. Compile locale files:
   ```bash
   python scripts/compile_locales.py
   ```

3. Build the package:
   ```bash
   python -m build
   ```

This creates distribution packages in the `dist/` directory.

Sources: [.github/workflows/publish-package.yml:27-34]()

### Docker Images

LibreTranslate provides several Docker image variants:

| Image Variant | Description | Dockerfile |
|---------------|-------------|------------|
| Standard      | Multi-platform image (amd64, arm64) | docker/Dockerfile |
| CUDA          | GPU-accelerated (amd64 only) | docker/cuda.Dockerfile |

To build a Docker image locally:

```bash
# Standard image
docker build -f docker/Dockerfile -t libretranslate .

# CUDA-enabled image
docker build -f docker/cuda.Dockerfile -t libretranslate:cuda .
```

You can customize the language models included in the image:

```bash
docker build -f docker/Dockerfile -t libretranslate --build-arg models=en,es,fr .
```

Sources: [.github/workflows/publish-docker.yml:35-73](), [.github/workflows/run-tests.yml:44-49]()

## Release Process

The release process for LibreTranslate involves the following steps:

1. Create a new release on GitHub
2. GitHub Actions automatically:
   - Runs tests
   - Builds and publishes the package to PyPI
   - Builds and publishes Docker images to Docker Hub

The version tag from GitHub is used to tag the Docker images and PyPI package.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant GA as GitHub Actions
    participant PyPI
    participant DockerHub

    Dev->>GH: Create Release with Tag (v1.x.x)
    GH->>GA: Trigger publish-package.yml
    GA->>GA: Run Tests
    GA->>PyPI: Publish Package
    GH->>GA: Trigger publish-docker.yml
    GA->>DockerHub: Push Standard Image
    GA->>DockerHub: Push CUDA Image
```

Sources: [.github/workflows/publish-package.yml:2-7](), [.github/workflows/publish-docker.yml:3-9](), [.github/workflows/publish-docker.yml:30-45]()

## Dependency Management

LibreTranslate uses GitHub's Dependabot to keep dependencies up to date. Dependabot automatically creates pull requests when updates are available for GitHub Actions.

```
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: daily
```

Sources: [.github/dependabot.yaml:1-8]()

## Testing Matrix

The following table shows the testing matrix used in the CI pipeline:

| Python Version | OS           | Test Type    |
|----------------|--------------|--------------|
| 3.8            | Ubuntu latest | Unit/Integration |
| 3.9            | Ubuntu latest | Unit/Integration |
| 3.10           | Ubuntu latest | Unit/Integration |
| N/A            | Ubuntu latest | Docker Build |

Sources: [.github/workflows/run-tests.yml:18-22]()

This comprehensive testing strategy ensures that LibreTranslate works correctly across different Python versions and deployment methods.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TRADEMARK.md](TRADEMARK.md)
- [libretranslate/locales/de/LC_MESSAGES/messages.po](libretranslate/locales/de/LC_MESSAGES/messages.po)
- [libretranslate/locales/fr/LC_MESSAGES/messages.po](libretranslate/locales/fr/LC_MESSAGES/messages.po)

</details>



This page provides guidelines for contributing to LibreTranslate, including code contributions, UI translations, and proper use of LibreTranslate trademarks.

## Overview

LibreTranslate welcomes contributions from the community. There are several ways to contribute:

1. **Code Contributions** - Bug fixes, features, and improvements to the core application
2. **Translation Contributions** - Adding or improving UI translations for internationalization
3. **Documentation** - Improving documentation and examples
4. **Language Models** - Creating new translation language models for Argos Translate
5. **Community Support** - Helping other users in forums and issue trackers

```mermaid
flowchart TD
    subgraph "Contribution Types"
        Code["Code Contributions"]
        i18n["UI Translations"]
        Docs["Documentation"]
        Models["Language Models"]
        Support["Community Support"]
    end
    
    Contributor["Contributors"] --> Code
    Contributor --> i18n
    Contributor --> Docs
    Contributor --> Models
    Contributor --> Support
    
    Code --> PR["Pull Requests"]
    i18n --> Weblate["Weblate Platform"]
    i18n --> PRi18n["Direct .po file PRs"]
    Models --> ArgosRepo["Argos Translate Repository"]
    
    PR --> Review["Code Review"]
    Weblate --> Review
    PRi18n --> Review
    Review --> Merge["Merge to main"]
```

Sources: [CONTRIBUTING.md:1-138]()

## Code Contributions

### Development Environment Setup

Before making code contributions, set up a development environment. Detailed instructions are available in the [Development Setup](#7.1) section.

Quick start:
1. Install build dependencies (`cmake`)
2. Install `hatch` for dependency management
3. Clone the repository
4. Run `hatch run dev --debug` to start development server

Sources: [CONTRIBUTING.md:5-56]()

### Coding Standards

LibreTranslate uses automated tools to enforce code quality:

| Tool | Purpose | When It Runs |
|------|---------|--------------|
| `pre-commit` | Code formatting and linting | Before each commit |
| `pytest` | Test suite execution | Manual / CI pipeline |
| `flake8` / `black` | Code style checks | Via pre-commit hooks |

The `pre-commit` hooks run automatically before each commit. To bypass them temporarily (not recommended): `git commit --no-verify -m "message"`

Sources: [CONTRIBUTING.md:36]()

### Pull Request Process

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Clone["Clone Locally"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Code["Write Code"]
    Code --> Test["Run Tests<br/>hatch run test"]
    Test --> Commit["Commit Changes<br/>pre-commit runs"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Changes["Address Feedback"]
    Changes --> Test
    Review --> Merge["Merge"]
```

When submitting a pull request:
1. Ensure all tests pass: `hatch run test`
2. Add tests for new functionality
3. Update documentation as needed
4. Follow existing code structure and patterns
5. Keep commits focused and atomic

Sources: [CONTRIBUTING.md:57-82]()

### Running Tests

The test suite includes unit tests, integration tests, and linting checks:

```bash
# Run all tests
hatch run test

# Run with print output for debugging
hatch run test -s

# Run on multiple Python versions
hatch run all:test
```

More details in [Building and Testing](#7.2).

Sources: [CONTRIBUTING.md:57-75]()

## Language Model Architecture

LibreTranslate uses language models that are designed to translate between specific language pairs (e.g., English → Spanish). A language model consists of trained neural network weights and associated files that enable translation from one language to another.

```mermaid
flowchart TD
    subgraph "Language Model Structure"
        direction LR
        LangModel["Language Model Package"]
        FromLang["Source Language"]
        ToLang["Target Language"]
        NNWeights["Neural Network Weights"]
        Tokenizer["Tokenizer Data"]
        
        LangModel -->|"Defines"| FromLang
        LangModel -->|"Defines"| ToLang
        LangModel -->|"Contains"| NNWeights
        LangModel -->|"Contains"| Tokenizer
    end
    
    subgraph "Translation Process"
        InputText["Input Text"] 
        DetectLang["Language Detection"]
        Translate["Translation Engine"]
        OutputText["Translated Text"]
        
        InputText --> DetectLang
        DetectLang --> Translate
        Translate -->|"Uses appropriate model"| OutputText
    end
    
    LangModel -.->|"Used by"| Translate
```

Sources: [libretranslate/language.py:37-43](), [libretranslate/init.py:18-76]()

## Creating New Language Models

There are two primary methods for creating new language models for LibreTranslate:

### Method 1: Using Locomotive

[Locomotive](https://github.com/LibreTranslate/Locomotive) is the recommended tool for creating new language models. It's specifically designed for LibreTranslate and provides a streamlined process for training models.

### Method 2: Using Argos Train

[Argos Train](https://github.com/argosopentech/argos-train) is another option for creating language models. This was the original tool for training models for Argos Translate.

| Tool | Advantages | Use Case |
|------|------------|----------|
| Locomotive | Specifically designed for LibreTranslate, modern | Recommended for most new language models |
| Argos Train | Established tool with documentation | Legacy support, specific requirements |

Sources: [README.md:441-444]()

## Training Data Sources

The quality of a language model depends heavily on the training data used. Most LibreTranslate models are trained using:

1. **Opus** - The primary source of parallel corpus data (pairs of sentences in different languages)
2. **NLLU** - Another resource mentioned in the README

High-quality, diverse training data is essential for creating effective translation models.

Sources: [README.md:446]()

## Adding a New Language: Step-by-Step Process

Adding a new language to LibreTranslate involves several steps:

```mermaid
flowchart TD
    A["1. Collect Training Data"] --> B["2. Prepare Data"]
    B --> C["3. Train Model"]
    C --> D["4. Package Model"]
    D --> E["5. Test Model"]
    E --> F["6. Deploy Model"]
    
    subgraph "Training Methods"
        Locomotive["Locomotive"]
        ArgosTrain["Argos Train"]
    end
    
    C -->|"Method 1"| Locomotive
    C -->|"Method 2"| ArgosTrain
```

### 1. Collecting Training Data

A large parallel corpus (matching texts in both source and target languages) is needed. Common sources include:

- [Opus](http://opus.nlpl.eu/) - Open source parallel corpus
- Government/official documents in multiple languages
- Translated books, websites, or documentation
- Existing translation databases (when license permits)

For optimal results, aim for at least several hundred thousand sentence pairs.

### 2. Preparing the Data

Data preparation typically involves:

- Cleaning the text (removing HTML, special characters, etc.)
- Ensuring alignment between source and target sentences
- Splitting into training/validation sets
- Formatting for the training tools

### 3. Training the Model

#### Using Locomotive

1. Install Locomotive:
   ```bash
   pip install locomotive
   ```

2. Prepare your configuration file (typically YAML) specifying:
   - Source and target languages
   - Training parameters
   - Data paths

3. Run the training:
   ```bash
   locomotive train -c config.yaml
   ```

#### Using Argos Train

Follow the documentation at [Argos Train GitHub repository](https://github.com/argosopentech/argos-train).

Sources: [README.md:441-444]()

### 4. Packaging the Model

Once training is complete, package the model according to Argos Translate's format. Both Locomotive and Argos Train should produce properly formatted packages.

### 5. Testing the Model

Test the model thoroughly with various texts to ensure quality and accuracy.

### 6. Deployment

#### Local Testing

To test your model locally:

1. Place the model package in the Argos Translate packages directory:
   ```
   $HOME/.local/share/argos-translate/packages
   ```

2. Start LibreTranslate and verify that your language pair appears in the available options.

#### Contributing to the Community

If you want your model to be available to all LibreTranslate users:

1. Create a post on the [community forum](https://community.libretranslate.com/) describing your model
2. Submit your model for inclusion in the central repository

## Language Model Management

LibreTranslate's language model management system handles the initialization, updating, and loading of language models.

```mermaid
flowchart TD
    Boot["boot()"] -->|"Updates/Installs Models"| Check["check_and_install_models()"]
    Check -->|"If update requested"| Update["Update package index"]
    Check -->|"Get available packages"| AvailablePackages["available_packages"]
    Check -->|"Filter by load_only_lang_codes"| FilteredPackages["filtered_packages"]
    FilteredPackages -->|"For each package"| Install["Download and install package"]
    Install --> Reload["Reload installed languages"]
    
    subgraph "Language Loading Process"
        LoadLanguages["load_languages()"]
        LoadLangCodes["load_lang_codes()"]
        GetInstalled["translate.get_installed_languages()"]
        
        LoadLanguages -->|"If languages not loaded"| GetInstalled
        LoadLangCodes -->|"Gets language codes"| LoadLanguages
    end
```

Sources: [libretranslate/init.py:8-76](), [libretranslate/language.py:37-48]()

## Language Detection

LibreTranslate includes a sophisticated language detection system that helps determine the source language when "auto" is selected.

```mermaid
flowchart TD
    Input["Input Text"] --> Detector["Detector Class"]
    
    subgraph "Detection Process"
        Detector -->|"Short text (<20 chars)"| LexiLang["lldetect (LexiLang)"]
        Detector -->|"Longer text"| LangDetect["detect_langs (langdetect)"]
        LexiLang --> Results["Detection Results"]
        LangDetect --> Results
        Results -->|"Filter & Normalize"| NormalizedResults["Normalized Results"]
    end
    
    NormalizedResults -->|"Top matches with confidence"| Output["Detected Language(s)"]
```

Sources: [libretranslate/detect.py:10-53](), [libretranslate/language.py:50-105]()

## Troubleshooting

When adding new languages, you might encounter these common issues:

1. **Model doesn't appear in available languages**
   - Check that the model is correctly installed in the packages directory
   - Verify model format compatibility
   - Check for errors during initialization

2. **Poor translation quality**
   - Usually indicates insufficient or low-quality training data
   - Try training with more diverse corpus data
   - Increase training epochs or adjust parameters

3. **Slow performance**
   - Model may be too large or complex
   - Consider optimizing model size
   - Check hardware compatibility (GPU support)

4. **Initialization errors**
   - Check console output for specific error messages
   - Verify file permissions
   - Check disk space

Sources: [README.md:255-258](), [libretranslate/init.py:8-16]()

## Language Aliases and Code Handling

LibreTranslate uses a system of aliases to handle different language code standards. These aliases map between ISO language codes and the internal representation used by the models.

```mermaid
flowchart LR
    subgraph "Language Code Management"
        ISOCodes["ISO Language Codes"]
        ModelCodes["Model Language Codes"]
        
        ISOCodes -->|"iso2model()"| ModelCodes
        ModelCodes -->|"model2iso()"| ISOCodes
        
        Aliases["aliases Dictionary"] -->|"Maps ISO to Model"| ISOCodes
        RevAliases["rev_aliases Dictionary"] -->|"Maps Model to ISO"| ModelCodes
    end
```

Examples of aliases:
- 'pb' maps to 'pt-BR' (Brazilian Portuguese)
- 'zh' maps to 'zh-Hans' (Simplified Chinese)
- 'zt' maps to 'zh-Hant' (Traditional Chinese)

Sources: [libretranslate/language.py:9-35]()

## Conclusion

Adding new languages to LibreTranslate is a valuable contribution to the open-source translation community. By following the steps outlined in this guide, you can create and deploy new language models that expand the capabilities of LibreTranslate.

For more information on development processes, see [Building and Testing](#7.1).