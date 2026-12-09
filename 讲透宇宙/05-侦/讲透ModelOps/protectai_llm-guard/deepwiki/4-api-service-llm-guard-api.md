<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · page 4 API Service (llm-guard-api) · fetched 2026-11-28 -->

# API Service (llm-guard-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/changelog.md](docs/changelog.md)
- [docs/index.md](docs/index.md)
- [docs/tutorials/litellm.md](docs/tutorials/litellm.md)
- [llm_guard_api/Dockerfile](llm_guard_api/Dockerfile)
- [llm_guard_api/Dockerfile-cuda](llm_guard_api/Dockerfile-cuda)
- [llm_guard_api/Makefile](llm_guard_api/Makefile)
- [llm_guard_api/app/app.py](llm_guard_api/app/app.py)
- [llm_guard_api/app/config.py](llm_guard_api/app/config.py)
- [llm_guard_api/app/scanner.py](llm_guard_api/app/scanner.py)
- [llm_guard_api/app/util.py](llm_guard_api/app/util.py)
- [llm_guard_api/app/version.py](llm_guard_api/app/version.py)
- [llm_guard_api/config/scanners.yml](llm_guard_api/config/scanners.yml)
- [llm_guard_api/entrypoint.sh](llm_guard_api/entrypoint.sh)
- [llm_guard_api/pyproject.toml](llm_guard_api/pyproject.toml)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

The **llm-guard-api** service exposes the core LLM Guard library through a production-ready REST API. It provides HTTP endpoints for validating and sanitizing LLM prompts and outputs, with built-in authentication, rate limiting, and observability features. The service is designed for language-agnostic integration, enabling applications in any programming language to leverage LLM Guard's security scanners without direct Python dependencies.

This document covers the API service architecture, core components, and request processing flow. For endpoint specifications, see [API Endpoints](#4.1). For configuration details, see [Configuration](#4.2). For deployment instructions, see [Deployment](#4.3). For monitoring and tracing, see [Observability](#4.4).

**Sources:** [llm_guard_api/app/app.py:1-496](), [llm_guard_api/pyproject.toml:1-56](), [docs/index.md:1-59]()

## Architecture Overview

```mermaid
graph TB
    subgraph "API Service Container"
        EntryPoint["entrypoint.sh<br/>uvicorn launcher"]
        
        subgraph "FastAPI Application"
            AppFactory["create_app()<br/>app/app.py:57-88"]
            
            subgraph "Middleware Stack"
                CORS["CORSMiddleware<br/>app/app.py:168-174"]
                RateLimit["SlowAPIMiddleware<br/>app/app.py:176-180"]
                Auth["check_auth()<br/>app/app.py:91-123"]
            end
            
            subgraph "Route Handlers"
                AnalyzePrompt["/analyze/prompt<br/>app/app.py:336-396"]
                ScanPrompt["/scan/prompt<br/>app/app.py:399-460"]
                AnalyzeOutput["/analyze/output<br/>app/app.py:200-263"]
                ScanOutput["/scan/output<br/>app/app.py:266-333"]
                Metrics["/metrics<br/>app/app.py:464-470"]
                Health["/healthz, /readyz<br/>app/app.py:189-197"]
            end
        end
        
        subgraph "Scanner Management"
            ScannerLoader["get_input_scanners()<br/>get_output_scanners()<br/>app/scanner.py:43-77"]
            ScannerConfig["_get_input_scanner()<br/>_get_output_scanner()<br/>app/scanner.py:107-269"]
            ModelConfig["_configure_model()<br/>app/scanner.py:80-105"]
        end
        
        subgraph "Configuration"
            ConfigLoader["get_config()<br/>app/config.py:81-88"]
            YAMLParser["load_yaml()<br/>app/config.py:70-78"]
            ConfigModels["Config classes<br/>app/config.py:15-60"]
        end
        
        subgraph "Observability"
            OTel["configure_otel()<br/>app/otel.py"]
            Logger["configure_logger()<br/>app/util.py:17-73"]
            MetricsCollector["scanners_valid_counter<br/>app/scanner.py:36-40"]
        end
    end
    
    subgraph "Core Library"
        CoreLib["llm_guard package<br/>scan_prompt()<br/>scan_output()"]
        Vault["Vault()<br/>PII storage"]
        Scanners["InputScanner<br/>OutputScanner"]
    end
    
    subgraph "External Resources"
        ConfigFile["config/scanners.yml"]
        EnvVars["Environment Variables"]
        Models["HuggingFace Models"]
    end
    
    EntryPoint --> AppFactory
    AppFactory --> CORS
    CORS --> RateLimit
    RateLimit --> Auth
    
    Auth --> AnalyzePrompt
    Auth --> ScanPrompt
    Auth --> AnalyzeOutput
    Auth --> ScanOutput
    Auth --> Metrics
    Auth --> Health
    
    AppFactory --> ScannerLoader
    AppFactory --> ConfigLoader
    AppFactory --> OTel
    AppFactory --> Logger
    
    ScannerLoader --> ScannerConfig
    ScannerConfig --> ModelConfig
    
    ConfigLoader --> YAMLParser
    ConfigLoader --> ConfigModels
    
    YAMLParser --> ConfigFile
    ConfigLoader --> EnvVars
    
    ScannerLoader --> CoreLib
    ScannerLoader --> Vault
    ScannerConfig --> Scanners
    
    AnalyzePrompt --> CoreLib
    ScanPrompt --> CoreLib
    AnalyzeOutput --> CoreLib
    ScanOutput --> CoreLib
    
    ScannerLoader --> Models
    
    AnalyzePrompt --> MetricsCollector
    ScanPrompt --> MetricsCollector
    AnalyzeOutput --> MetricsCollector
    ScanOutput --> MetricsCollector
```

**API Service Component Architecture**

This diagram shows how the API service is structured around the FastAPI framework. The `create_app()` factory function assembles the middleware stack, route handlers, scanner management, and observability components. Scanner loading is centralized in `app/scanner.py`, which configures model paths and runtime parameters before instantiating scanners from the core library.

**Sources:** [llm_guard_api/app/app.py:57-88](), [llm_guard_api/app/scanner.py:1-330](), [llm_guard_api/app/config.py:1-89]()

## Technology Stack

The API service is built on the following core technologies:

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Web Framework** | FastAPI | 0.115.12 | ASGI-based REST API framework with automatic OpenAPI documentation |
| **ASGI Server** | Uvicorn | 0.34.2 | Production-grade async server with worker process management |
| **Data Validation** | Pydantic | 2.11.4 | Request/response validation and configuration models |
| **Configuration** | PyYAML | 6.0.2 | YAML parsing with environment variable interpolation |
| **Rate Limiting** | SlowAPI | 0.1.9 | Token bucket rate limiter with per-IP tracking |
| **Logging** | structlog | 24.x | Structured JSON logging with context management |
| **Tracing** | OpenTelemetry | 1.33.1 | Distributed tracing with OTLP, Console, AWS X-Ray exporters |
| **Metrics** | Prometheus Client | (via otel) | Counter/histogram metrics with `/metrics` endpoint |
| **Async Runtime** | asyncio | 3.4.3 | Concurrent scanner execution and timeout handling |
| **Core Library** | llm-guard | 0.3.16 | Scanner implementations and model loading |

**Sources:** [llm_guard_api/pyproject.toml:20-37](), [llm_guard_api/app/app.py:1-24]()

## Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Uvicorn as "Uvicorn<br/>ASGI Server"
    participant Middleware as "Middleware Stack<br/>(CORS, Rate Limit, Auth)"
    participant Handler as "Route Handler<br/>(analyze or scan)"
    participant Executor as "ThreadPoolExecutor<br/>or asyncio.gather()"
    participant Scanner as "Scanner Loader<br/>get_*_scanners()"
    participant Core as "llm_guard.scan_*()<br/>Core Library"
    participant Model as "HuggingFace Model<br/>(PyTorch or ONNX)"
    
    Client->>Uvicorn: POST /analyze/prompt
    Uvicorn->>Middleware: Request
    Middleware->>Middleware: Check CORS origin
    Middleware->>Middleware: Verify rate limit
    Middleware->>Middleware: Authenticate (Bearer/Basic)
    Middleware->>Handler: Authenticated request
    
    Handler->>Scanner: Lazy load or get cached scanners
    Scanner-->>Handler: List[InputScanner]
    
    alt Analyze Mode (Sequential)
        Handler->>Executor: ThreadPoolExecutor.run_in_executor()
        Executor->>Core: scan_prompt(scanners, prompt, fail_fast)
        loop For each scanner
            Core->>Scanner: scanner.scan(prompt)
            Scanner->>Model: Run inference
            Model-->>Scanner: Prediction
            Scanner-->>Core: (sanitized_text, is_valid, risk_score)
            Core->>Core: Update results, check fail_fast
        end
        Core-->>Executor: (sanitized_prompt, results_valid, results_score)
        Executor-->>Handler: Results
    else Scan Mode (Parallel)
        Handler->>Executor: asyncio.gather(*[ascan_prompt(scanner, prompt)])
        loop For each scanner (parallel)
            Executor->>Scanner: ascan_prompt(scanner, prompt)
            Scanner->>Model: Run inference
            Model-->>Scanner: Prediction
            Scanner-->>Executor: (scanner_name, risk_score) or InputIsInvalid
        end
        Executor-->>Handler: List[results]
    end
    
    Handler->>Handler: Aggregate results, log metrics
    Handler->>Client: AnalyzePromptResponse<br/>{sanitized_prompt, is_valid, scanners}
```

**Request Processing Sequence**

This diagram shows the execution flow for prompt analysis. The middleware stack enforces security policies before reaching the route handler. For `/analyze/*` endpoints, scanners run **sequentially** via `ThreadPoolExecutor` to enable text sanitization between scanners. For `/scan/*` endpoints, scanners run **in parallel** via `asyncio.gather()` for faster validation without sanitization. Both modes support configurable timeouts ([llm_guard_api/config/scanners.yml:6-7]()) and fail-fast behavior.

**Sources:** [llm_guard_api/app/app.py:336-460](), [llm_guard_api/app/scanner.py:282-329]()

## Core Components

### Application Factory

The `create_app()` function at [llm_guard_api/app/app.py:57-88]() constructs the FastAPI application with dependency injection:

```python
def create_app() -> FastAPI:
    config_file = os.getenv("CONFIG_FILE", "./config/scanners.yml")
    config = get_config(config_file)
    configure_logger(config.app.log_level, config.app.log_json)
    configure_otel(config.app.name, config.tracing, config.metrics)
    
    vault = Vault()
    input_scanners_func = _get_input_scanners_function(config, vault)
    output_scanners_func = _get_output_scanners_function(config, vault)
    
    app = FastAPI(title=config.app.name, version=__version__)
    register_routes(app, config, input_scanners_func, output_scanners_func)
    instrument_app(app)
    
    return app
```

The factory pattern enables lazy loading of scanners ([llm_guard_api/config/scanners.yml:8]()) where model initialization is deferred until the first request. This reduces startup time but increases latency for the first request.

**Sources:** [llm_guard_api/app/app.py:57-88](), [llm_guard_api/app/app.py:126-159]()

### Scanner Loading Mechanism

Scanner loading occurs in three stages:

1. **Configuration Parsing**: `get_input_scanners()` and `get_output_scanners()` iterate over scanner definitions from `config/scanners.yml`
2. **Model Configuration**: `_configure_model()` applies API-specific optimizations like ONNX runtime, model path overrides, and batch size tuning
3. **Scanner Instantiation**: `_get_input_scanner()` and `_get_output_scanner()` construct scanner instances with configured models

```mermaid
graph LR
    Config["scanners.yml<br/>Scanner definitions"]
    Loader["get_*_scanners()<br/>app/scanner.py:43-77"]
    Factory["_get_*_scanner()<br/>app/scanner.py:107-269"]
    ModelConf["_configure_model()<br/>app/scanner.py:80-105"]
    CoreFactory["input_scanners.get_scanner_by_name()<br/>Core library factory"]
    Scanner["Scanner Instance<br/>(with ONNX, custom models)"]
    
    Config --> Loader
    Loader --> Factory
    Factory --> ModelConf
    ModelConf --> CoreFactory
    CoreFactory --> Scanner
```

**Scanner Loading Pipeline**

The API applies production optimizations by default:
- **ONNX Runtime** enabled for CPU inference acceleration ([llm_guard_api/app/scanner.py:130]())
- **Smaller models** for faster inference (e.g., `MODEL_DEBERTA_BASE_V2` instead of `MODEL_DEBERTA_LARGE`)
- **Reduced context length** via `model_max_length` parameter (typically 256 tokens)
- **Local model support** via `model_path` override for air-gapped deployments

**Sources:** [llm_guard_api/app/scanner.py:43-269](), [llm_guard_api/config/scanners.yml:27-96]()

### Middleware Stack

Middleware execution follows FastAPI's starlette order (outer to inner):

| Middleware | Purpose | Configuration | Bypass |
|------------|---------|---------------|--------|
| **CORSMiddleware** | Cross-origin request handling | [app/app.py:168-174]() | N/A |
| **SlowAPIMiddleware** | Rate limiting (token bucket) | [config/scanners.yml:10-12]() | `@limiter.exempt` decorator |
| **check_auth** | HTTP Bearer or Basic authentication | [config/scanners.yml:14-16]() | Returns `True` if auth disabled |

The rate limiter uses `get_remote_address()` for per-IP limits. Authentication supports two modes:
- **http_bearer**: Validates `Authorization: Bearer <token>` against `AUTH_TOKEN` environment variable
- **http_basic**: Validates username/password credentials

**Sources:** [llm_guard_api/app/app.py:91-182](), [llm_guard_api/config/scanners.yml:10-16]()

### Route Handler Patterns

The API implements two execution patterns:

**Analyze Endpoints** (`/analyze/prompt`, `/analyze/output`):
- Execute scanners **sequentially** via `scan_prompt()` / `scan_output()` in `ThreadPoolExecutor`
- Return **sanitized text** after each scanner modifies the input
- Support `fail_fast` to halt on first scanner failure
- Use case: Production pipelines requiring PII redaction or content modification

**Scan Endpoints** (`/scan/prompt`, `/scan/output`):
- Execute scanners **in parallel** via `asyncio.gather()` with `ascan_prompt()` / `ascan_output()`
- Return only **validation results** (is_valid, risk_scores)
- No text sanitization (faster execution)
- Use case: Real-time validation dashboards or content filtering

Both patterns support:
- `scanners_suppress`: Array of scanner names to skip ([llm_guard_api/app/app.py:217-223]())
- Configurable timeouts: `scan_prompt_timeout` and `scan_output_timeout`
- Automatic metric collection via `scanners_valid_counter`

**Sources:** [llm_guard_api/app/app.py:199-460](), [llm_guard_api/app/scanner.py:272-329]()

## Configuration System

```mermaid
graph TB
    subgraph "Configuration Sources"
        YAMLFile["config/scanners.yml"]
        EnvVars["Environment Variables<br/>${VAR:default}"]
    end
    
    subgraph "Parsing Layer"
        Parser["load_yaml()<br/>app/config.py:70-78"]
        Interpolation["_path_constructor()<br/>Env var substitution<br/>app/config.py:62-67"]
    end
    
    subgraph "Configuration Models (Pydantic)"
        AppConfig["AppConfig<br/>name, log_level, timeouts<br/>app/config.py:37-44"]
        RateLimitConfig["RateLimitConfig<br/>enabled, limit<br/>app/config.py:15-17"]
        AuthConfig["AuthConfig<br/>type, token, username<br/>app/config.py:20-24"]
        TracingConfig["TracingConfig<br/>exporter, endpoint<br/>app/config.py:27-29"]
        MetricsConfig["MetricsConfig<br/>exporter, endpoint<br/>app/config.py:32-34"]
        ScannerConfig["ScannerConfig<br/>type, params<br/>app/config.py:47-49"]
        Config["Config<br/>Aggregates all configs<br/>app/config.py:52-59"]
    end
    
    subgraph "Application Initialization"
        CreateApp["create_app()<br/>app/app.py:57"]
        GetConfig["get_config()<br/>app/config.py:81-88"]
    end
    
    YAMLFile --> Parser
    EnvVars --> Interpolation
    Parser --> Interpolation
    Interpolation --> GetConfig
    
    GetConfig --> Config
    Config --> AppConfig
    Config --> RateLimitConfig
    Config --> AuthConfig
    Config --> TracingConfig
    Config --> MetricsConfig
    Config --> ScannerConfig
    
    CreateApp --> GetConfig
```

**Configuration Loading Architecture**

The configuration system uses custom YAML parsing with environment variable interpolation. Variables follow the syntax `${VAR_NAME:default_value}` where `default_value` is optional. For example:

```yaml
app:
  log_level: ${LOG_LEVEL:INFO}
auth:
  type: http_bearer
  token: ${AUTH_TOKEN:}
```

If `LOG_LEVEL` is not set, defaults to `"INFO"`. If `AUTH_TOKEN` is not set, defaults to empty string (disabling auth).

**Sources:** [llm_guard_api/app/config.py:1-89](), [llm_guard_api/config/scanners.yml:1-184]()

## Integration with Core Library

The API service acts as a thin wrapper around the core `llm-guard` library:

```mermaid
graph LR
    subgraph "API Layer"
        RouteHandler["Route Handler<br/>/analyze/prompt"]
        ScannerLoader["Scanner Loader<br/>get_input_scanners()"]
    end
    
    subgraph "Core Library (llm-guard)"
        ScanPrompt["scan_prompt()<br/>llm_guard/__init__.py"]
        InputScanner["InputScanner.scan()<br/>llm_guard/input_scanners/base.py"]
        TransformersHelper["get_tokenizer_and_model_for_classification<br/>llm_guard/transformers_helpers.py"]
        Vault["Vault.add_item()<br/>Vault.get_item()<br/>llm_guard/vault.py"]
    end
    
    RouteHandler --> ScannerLoader
    ScannerLoader --> InputScanner
    RouteHandler --> ScanPrompt
    ScanPrompt --> InputScanner
    InputScanner --> TransformersHelper
    InputScanner --> Vault
```

**API-to-Core Library Integration**

The API applies these production-specific modifications:

1. **ONNX Enforcement**: Forces `use_onnx=True` for supported scanners ([llm_guard_api/app/scanner.py:119-167]())
2. **Model Downsizing**: Uses smaller model variants (e.g., DeBERTa Base instead of Large)
3. **Context Truncation**: Sets `max_length=256` to reduce memory usage
4. **Vault Injection**: Passes shared `Vault()` instance to `Anonymize` and `Deanonymize` scanners

The API maintains 1:1 parity with the library's scanner configurations, meaning any scanner parameter in the library can be specified in `scanners.yml`.

**Sources:** [llm_guard_api/app/scanner.py:107-269](), [llm_guard_api/app/app.py:26-29]()

## Deployment Models

The API supports three deployment configurations:

| Deployment | Dockerfile | Base Image | GPU Support | Platforms |
|------------|-----------|------------|-------------|-----------|
| **CPU (Multi-arch)** | `Dockerfile` | `python:3.12-slim` | No | linux/amd64, linux/arm64 |
| **GPU (CUDA)** | `Dockerfile-cuda` | `nvidia/cuda:12.6.3-cudnn-runtime-ubuntu22.04` | Yes | linux/amd64 |
| **Development** | N/A | Local Python 3.10-3.12 | Optional | All |

The entry point script at [llm_guard_api/entrypoint.sh:1-8]() launches Uvicorn with configurable worker processes:

```bash
APP_WORKERS=${APP_WORKERS:-1}
uvicorn app.app:create_app --host=0.0.0.0 --port=8000 --workers="$APP_WORKERS"
```

Worker count should match CPU cores for CPU deployments. For GPU deployments, use `APP_WORKERS=1` to avoid CUDA context conflicts.

**Sources:** [llm_guard_api/Dockerfile:1-50](), [llm_guard_api/Dockerfile-cuda:1-56](), [llm_guard_api/entrypoint.sh:1-8]()

---

