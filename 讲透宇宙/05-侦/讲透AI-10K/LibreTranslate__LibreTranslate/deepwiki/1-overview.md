<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 1 Overview · fetched 2026-11-19 -->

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

