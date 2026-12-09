<!-- source: DeepWiki mcp.deepwiki.com · repo protectai/llm-guard · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [docs/changelog.md](docs/changelog.md)
- [docs/index.md](docs/index.md)
- [docs/tutorials/litellm.md](docs/tutorials/litellm.md)
- [llm_guard_api/Dockerfile](llm_guard_api/Dockerfile)
- [llm_guard_api/Dockerfile-cuda](llm_guard_api/Dockerfile-cuda)
- [llm_guard_api/Makefile](llm_guard_api/Makefile)
- [llm_guard_api/pyproject.toml](llm_guard_api/pyproject.toml)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive introduction to LLM Guard, a security toolkit designed to protect Large Language Model (LLM) interactions from adversarial attacks, data leakage, and harmful content. LLM Guard consists of two main components: a **core Python library** (`llm-guard`) that provides 36 scanners for validating and sanitizing prompts and outputs, and a **REST API service** (`llm-guard-api`) that exposes these capabilities over HTTP. For detailed information about specific scanners, see [Scanner Catalog](#2.3). For API deployment instructions, see [Deployment](#4.3). For integration examples, see [Integration & Usage](#5).

**Sources:** [pyproject.toml:1-86](), [docs/index.md:1-59](), [README.md:1-118]()

## System Purpose and Design Philosophy

LLM Guard implements a **dual-gate security model** that validates both user prompts before they reach an LLM and LLM responses before they reach users. The system addresses multiple attack vectors including prompt injection, PII leakage, toxic content, data exfiltration, and policy violations. The architecture prioritizes modularity (scanners are independent), flexibility (scanners can be composed), and production readiness (supports ONNX optimization, GPU acceleration, and observability).

**Sources:** [pyproject.toml:3](), [docs/index.md:13-14]()

## System Components

```mermaid
graph TB
    subgraph CoreLib["llm_guard Package (v0.3.16)"]
        Scanner["llm_guard.input_scanners<br/>llm_guard.output_scanners"]
        Vault["llm_guard.vault.Vault"]
        TFHelpers["llm_guard.transformers_helpers"]
        Util["llm_guard.util"]
    end
    
    subgraph APIService["llm_guard_api Package"]
        FastAPIApp["app.app:create_app()"]
        Config["config/scanners.yml"]
        Routes["app.routes"]
    end
    
    subgraph Distribution["Distribution Channels"]
        PyPI["PyPI: pip install llm-guard"]
        Docker["Docker Hub:<br/>laiyer/llm-guard-api:latest<br/>laiyer/llm-guard-api:latest-cuda"]
    end
    
    subgraph Docs["Documentation"]
        MkDocs["docs/ (MkDocs)<br/>protectai.github.io/llm-guard"]
    end
    
    Scanner --> Vault
    Scanner --> TFHelpers
    Scanner --> Util
    
    FastAPIApp --> Scanner
    FastAPIApp --> Config
    FastAPIApp --> Routes
    
    CoreLib --> PyPI
    APIService --> Docker
    
    MkDocs -.documents.-> CoreLib
    MkDocs -.documents.-> APIService
```

**LLM Guard Component Architecture**

The system consists of four primary components:

1. **Core Library** (`llm_guard/`): Python package providing scanner implementations, model infrastructure, and utilities
2. **API Service** (`llm_guard_api/`): FastAPI application exposing scanners via HTTP endpoints
3. **Distribution**: PyPI for library installation, Docker Hub for containerized API deployment
4. **Documentation**: MkDocs-generated website with tutorials and reference material

**Sources:** [pyproject.toml:1-86](), [llm_guard_api/pyproject.toml:1-56](), [mkdocs.yml:1-165]()

## Core Library Structure

```mermaid
graph LR
    subgraph InputScannersModule["llm_guard.input_scanners"]
        Anonymize["Anonymize"]
        PromptInjection["PromptInjection"]
        Toxicity_I["Toxicity"]
        BanTopics_I["BanTopics"]
        Secrets["Secrets"]
        OtherInput["+ 10 more scanners"]
    end
    
    subgraph OutputScannersModule["llm_guard.output_scanners"]
        Sensitive["Sensitive"]
        Deanonymize["Deanonymize"]
        Relevance["Relevance"]
        NoRefusal["NoRefusal"]
        Bias["Bias"]
        OtherOutput["+ 16 more scanners"]
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        VaultCls["llm_guard.vault.Vault<br/>store(), get()"]
        TFHelpers["llm_guard.transformers_helpers<br/>get_tokenizer(), get_tokenizer_length()"]
        Model["llm_guard.model.Model<br/>model_path, revision, onnx_model"]
    end
    
    Anonymize --> VaultCls
    Deanonymize --> VaultCls
    Sensitive --> VaultCls
    
    Anonymize --> TFHelpers
    PromptInjection --> TFHelpers
    Toxicity_I --> TFHelpers
    
    Anonymize --> Model
    PromptInjection --> Model
    Bias --> Model
```

**Core Library Module Dependencies**

The `llm_guard` package is organized into scanner modules (`input_scanners/`, `output_scanners/`) and shared infrastructure. All scanners follow a common interface with a `scan()` method returning `(sanitized_text, is_valid, risk_score)`. The `Vault` class provides stateful PII storage for anonymization workflows, while `transformers_helpers` manages HuggingFace model loading and tokenization.

| Module | Purpose | Key Classes/Functions |
|--------|---------|----------------------|
| `llm_guard.input_scanners` | Pre-LLM validation | 15 scanner classes with `scan(prompt)` method |
| `llm_guard.output_scanners` | Post-LLM validation | 21 scanner classes with `scan(prompt, output)` method |
| `llm_guard.vault` | PII storage | `Vault.store()`, `Vault.get()` |
| `llm_guard.transformers_helpers` | Model loading | `get_tokenizer()`, `get_tokenizer_length()` |
| `llm_guard.model` | Model configuration | `Model` dataclass with path, revision, ONNX settings |

**Sources:** [pyproject.toml:70](), [docs/changelog.md:82-89]()

## Dual-Gate Security Model

```mermaid
graph LR
    User["User Application"]
    
    subgraph InputGate["Input Protection Gate"]
        IScan["input_scanners.scan(prompt)<br/>→ (sanitized_prompt, is_valid, risk_score)"]
    end
    
    LLM["Large Language Model<br/>(GPT-4, Claude, etc.)"]
    
    subgraph OutputGate["Output Validation Gate"]
        OScan["output_scanners.scan(prompt, output)<br/>→ (sanitized_output, is_valid, risk_score)"]
    end
    
    User -->|"prompt"| IScan
    IScan -->|"is_valid=True"| LLM
    IScan -.->|"is_valid=False<br/>blocked"| User
    
    LLM -->|"response"| OScan
    OScan -->|"is_valid=True"| User
    OScan -.->|"is_valid=False<br/>blocked"| User
```

**LLM Guard Dual-Gate Security Flow**

The dual-gate model enforces security at two checkpoints:

1. **Input Gate**: Validates user prompts using `input_scanners` before reaching the LLM. Scanners can sanitize content (e.g., anonymize PII) or block requests entirely.
2. **Output Gate**: Validates LLM responses using `output_scanners` before returning to users. Ensures relevance, factual consistency, and absence of sensitive data.

Each scanner returns a tuple containing:
- `sanitized_text` (str): Modified text with redactions/replacements applied
- `is_valid` (bool): Whether the text passes validation
- `risk_score` (float): Normalized risk score from 0.0 (no risk) to 1.0 (high risk)

**Sources:** [docs/changelog.md:366-367]()

## API Service Architecture

```mermaid
graph TB
    Client["HTTP Client<br/>(OpenAI SDK, curl, etc.)"]
    
    subgraph FastAPIApp["app/app.py"]
        CreateApp["create_app()<br/>Returns: FastAPI"]
        Middleware["CORS, SlowAPI, Auth"]
    end
    
    subgraph RoutesModule["app/routes/"]
        AnalyzePrompt["/analyze/prompt<br/>POST handler"]
        ScanPrompt["/scan/prompt<br/>POST handler"]
        AnalyzeOutput["/analyze/output<br/>POST handler"]
        ScanOutput["/scan/output<br/>POST handler"]
    end
    
    subgraph ConfigModule["app/config.py"]
        LoadConfig["load_scanners_from_config()<br/>Returns: dict[str, Scanner]"]
        YAMLConfig["config/scanners.yml"]
    end
    
    subgraph Observability["app/observability.py"]
        Tracing["setup_tracing()<br/>OpenTelemetry"]
        Metrics["Prometheus /metrics"]
    end
    
    Client --> CreateApp
    CreateApp --> Middleware
    Middleware --> AnalyzePrompt
    Middleware --> ScanPrompt
    Middleware --> AnalyzeOutput
    Middleware --> ScanOutput
    
    AnalyzePrompt --> LoadConfig
    ScanPrompt --> LoadConfig
    LoadConfig --> YAMLConfig
    
    CreateApp --> Tracing
    CreateApp --> Metrics
```

**API Service Component Structure**

The `llm_guard_api` service wraps the core library in a FastAPI application. The `create_app()` factory function instantiates the application with middleware, routes, and observability. Scanner configuration is loaded from `scanners.yml` at startup via `load_scanners_from_config()`.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Application Factory | `app/app.py` | Creates FastAPI instance with middleware |
| Route Handlers | `app/routes/` | Implements `/analyze/*` and `/scan/*` endpoints |
| Configuration Loader | `app/config.py` | Parses `scanners.yml` and instantiates scanners |
| Observability Setup | `app/observability.py` | Configures OpenTelemetry and Prometheus |
| Authentication | Middleware | Bearer/Basic auth (configured per deployment) |
| Rate Limiting | SlowAPI | Configurable request limits per IP/key |

**Sources:** [llm_guard_api/pyproject.toml:20-37](), [docs/changelog.md:124-126]()

## API Endpoints

The API provides four primary endpoints differentiated by operation type:

| Endpoint | Method | Purpose | Response Includes |
|----------|--------|---------|-------------------|
| `/analyze/prompt` | POST | Validate and sanitize user prompt | `sanitized_prompt`, `is_valid`, per-scanner results |
| `/scan/prompt` | POST | Validate prompt without sanitization (faster) | `is_valid`, per-scanner risk scores |
| `/analyze/output` | POST | Validate and sanitize LLM response | `sanitized_output`, `is_valid`, per-scanner results |
| `/scan/output` | POST | Validate output without sanitization | `is_valid`, per-scanner risk scores |

**Analyze vs. Scan**: `/analyze/*` endpoints return sanitized text with redactions applied, while `/scan/*` endpoints only perform validation checks without text modification. The `/scan/*` endpoints offer lower latency when sanitization is not required.

**Sources:** [docs/changelog.md:74](), [docs/tutorials/litellm.md:7-9]()

## Scanner Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant APIRoute as "API Route Handler"
    participant ConfigLoader as "config.py<br/>load_scanners_from_config()"
    participant Scanner as "Scanner Instance<br/>(e.g., PromptInjection)"
    participant TFHelpers as "transformers_helpers"
    participant Vault as "vault.Vault"
    
    Client->>APIRoute: POST /analyze/prompt<br/>{prompt: "..."}
    APIRoute->>ConfigLoader: Get configured scanners
    ConfigLoader-->>APIRoute: List[Scanner]
    
    loop For each scanner
        APIRoute->>Scanner: scan(prompt)
        Scanner->>TFHelpers: get_tokenizer(model_path)
        TFHelpers-->>Scanner: tokenizer
        Scanner->>Scanner: Model inference
        alt PII detection scanner
            Scanner->>Vault: store(entity_id, entity_value)
            Vault-->>Scanner: anonymized_id
        end
        Scanner-->>APIRoute: (sanitized_text, is_valid, risk_score)
        
        alt is_valid == False and fail_fast
            APIRoute-->>Client: 400 Error with scanner results
        end
    end
    
    APIRoute-->>Client: 200 OK<br/>{sanitized_prompt, is_valid, scanners: {...}}
```

**Scanner Execution Sequence**

Scanner execution follows this workflow:

1. **Configuration Loading**: On startup, `load_scanners_from_config()` parses `scanners.yml` and instantiates scanner objects
2. **Sequential Execution**: By default, scanners execute sequentially in configuration order
3. **Model Loading**: Each scanner lazily loads required models via `transformers_helpers`
4. **State Management**: Scanners needing state (e.g., `Anonymize`) interact with the `Vault`
5. **Result Aggregation**: API collects results from all scanners and determines overall validity
6. **Fail-Fast Mode**: Optional `fail_fast` flag stops execution after first validation failure

**Sources:** [docs/changelog.md:285-287]()

## Deployment Options

LLM Guard supports three primary deployment patterns:

### 1. Direct Library Integration

```python
from llm_guard.input_scanners import PromptInjection, Toxicity
from llm_guard.output_scanners import NoRefusal, Relevance

# Initialize scanners
input_scanners = [PromptInjection(), Toxicity()]
output_scanners = [NoRefusal(), Relevance()]

# Scan prompt
sanitized_prompt, is_valid, risk_score = input_scanners[0].scan(user_prompt)
```

Install via: `pip install llm-guard`

Supports Python 3.10, 3.11, and 3.12.

### 2. Docker Deployment (CPU)

```bash
docker run -p 8000:8000 \
  -v ./config:/home/user/app/config \
  laiyer/llm-guard-api:latest
```

Multi-architecture support: `linux/amd64`, `linux/arm64`

### 3. Docker Deployment (GPU)

```bash
docker run --gpus all -p 8000:8000 \
  -v ./config:/home/user/app/config \
  laiyer/llm-guard-api:latest-cuda
```

Requires: NVIDIA Container Runtime, CUDA 12.6.3 compatible GPU

**Sources:** [pyproject.toml:19](), [llm_guard_api/Dockerfile:1-50](), [llm_guard_api/Dockerfile-cuda:1-56](), [llm_guard_api/Makefile:18-31]()

## Docker Build Configuration

```mermaid
graph TB
    subgraph CPUBuild["CPU Docker Build"]
        Dockerfile["Dockerfile<br/>FROM python:3.12-slim"]
        CPUDeps["pip install '.[cpu]'<br/>Includes: llm-guard[onnxruntime]"]
        SpacyModel["python -m spacy download<br/>en_core_web_sm"]
    end
    
    subgraph GPUBuild["GPU Docker Build"]
        DockerfileCUDA["Dockerfile-cuda<br/>FROM nvidia/cuda:12.6.3"]
        GPUDeps["pip install '.[gpu]'<br/>Includes: llm-guard[onnxruntime-gpu]"]
        SpacyModelGPU["python -m spacy download<br/>en_core_web_sm"]
    end
    
    subgraph CommonConfig["Common Configuration"]
        Entrypoint["entrypoint.sh<br/>uvicorn app.app:create_app"]
        ConfigYML["config/scanners.yml<br/>Scanner definitions"]
    end
    
    Dockerfile --> CPUDeps
    CPUDeps --> SpacyModel
    SpacyModel --> Entrypoint
    
    DockerfileCUDA --> GPUDeps
    GPUDeps --> SpacyModelGPU
    SpacyModelGPU --> Entrypoint
    
    Entrypoint --> ConfigYML
```

**Docker Image Build Process**

Both CPU and GPU images follow a similar build process with different base images and dependencies:

- **CPU Image**: Uses Python 3.12 slim base, installs ONNX CPU runtime for optimized inference
- **GPU Image**: Uses NVIDIA CUDA 12.6.3 base, installs ONNX GPU runtime for GPU acceleration
- **Common Steps**: Downloads spaCy model, copies configuration, sets up non-root user (UID 1000)
- **Entrypoint**: Launches uvicorn ASGI server with `app.app:create_app` factory function

**Sources:** [llm_guard_api/Dockerfile:1-50](), [llm_guard_api/Dockerfile-cuda:1-56](), [llm_guard_api/pyproject.toml:39-45]()

## Performance Optimization

LLM Guard supports runtime optimization via ONNX (Open Neural Network Exchange) for production deployments:

| Runtime | Typical Speedup | Use Case |
|---------|----------------|----------|
| PyTorch (default) | 1x baseline | Development, prototyping |
| ONNX CPU | 10-20x | Production CPU deployments |
| ONNX GPU | 20-44x | Production GPU deployments (CUDA) |

**Enabling ONNX**: Install with `pip install llm-guard[onnxruntime]` (CPU) or `pip install llm-guard[onnxruntime-gpu]` (GPU). Scanners automatically detect ONNX availability and use optimized models when the `Model.onnx_model` parameter is set.

**Example Benchmark** (Toxicity scanner on AWS g5.xlarge):
- PyTorch: 2,179 queries/second
- ONNX GPU: 44,719 queries/second (20.5x improvement)

**Sources:** [pyproject.toml:36-42](), [docs/changelog.md:180-181](), [docs/changelog.md:229-230]()

## Integration Patterns

LLM Guard supports two integration patterns:

### Direct Library Integration

```python
import llm_guard
from llm_guard.input_scanners import Anonymize, PromptInjection

scanners = [Anonymize(), PromptInjection()]
sanitized, valid, score = scanners[0].scan(user_input)
```

**Use Cases**: Python applications, Jupyter notebooks, Langchain/LlamaIndex pipelines

### API Integration (LiteLLM Proxy)

```yaml
# config.yaml
litellm_settings:
  callbacks: ["llmguard_moderations"]
  llm_guard_mode: "key-specific"  # or "request-specific"
```

**Use Cases**: Multi-provider LLM routing (100+ providers), language-agnostic clients, centralized policy enforcement

The LiteLLM integration uses the `llmguard_moderations` callback to intercept requests/responses, validate them against configured scanners, and block invalid content.

**Sources:** [docs/tutorials/litellm.md:1-173](), [docs/changelog.md:124-126]()

## Development Dependencies

The project uses `pyproject.toml` for dependency management with multiple optional dependency groups:

| Dependency Group | Install Command | Purpose |
|-----------------|----------------|---------|
| Core | `pip install llm-guard` | Base scanners with PyTorch runtime |
| ONNX CPU | `pip install llm-guard[onnxruntime]` | Optimized CPU inference (10-20x speedup) |
| ONNX GPU | `pip install llm-guard[onnxruntime-gpu]` | GPU-accelerated inference (20-44x speedup) |
| Development | `pip install llm-guard[dev]` | Testing (pytest), linting (ruff, pyright), pre-commit |
| Documentation | `pip install llm-guard[docs-dev]` | MkDocs, extensions, Jupyter support |

**Key Dependencies**:
- `transformers==4.51.3`: HuggingFace model loading
- `presidio-analyzer==2.2.358`, `presidio-anonymizer==2.2.358`: PII detection
- `torch>=2.4.0`: Deep learning framework
- `tiktoken>=0.9`: Token counting for OpenAI models
- `structlog>=24`: Structured JSON logging

**Sources:** [pyproject.toml:21-60]()

## CI/CD Pipeline

```mermaid
graph LR
    GitPush["Git Push/PR"]
    
    subgraph Workflows[".github/workflows"]
        Lint["lint.yml<br/>ruff, pyright<br/>Python 3.12"]
        Test["test.yml<br/>pytest, coverage<br/>Python 3.10, 3.11, 3.12"]
        CodeQL["codeql.yml<br/>Security scanning<br/>Weekly schedule"]
        Docs["docs.yml<br/>mkdocs gh-deploy<br/>On docs/** changes"]
    end
    
    subgraph Artifacts["Build Artifacts"]
        PyPIPkg["PyPI Package<br/>llm-guard==0.3.16"]
        DockerImgs["Docker Images<br/>latest, latest-cuda"]
        GHPages["GitHub Pages<br/>protectai.github.io"]
    end
    
    GitPush --> Lint
    GitPush --> Test
    GitPush --> CodeQL
    GitPush --> Docs
    
    Lint -.success.-> PyPIPkg
    Test -.success.-> PyPIPkg
    Test -.success.-> DockerImgs
    Docs -.success.-> GHPages
```

**CI/CD Workflow Overview**

The project uses GitHub Actions with four parallel workflows:

1. **Lint Workflow**: Runs `ruff` for code formatting and `pyright` for type checking on Python 3.12
2. **Test Workflow**: Executes `pytest` with coverage reporting across Python 3.10, 3.11, and 3.12
3. **CodeQL Workflow**: Performs security scanning weekly and on-demand for vulnerability detection
4. **Docs Workflow**: Builds and deploys MkDocs documentation to GitHub Pages when `docs/` changes

**Development Commands** (`Makefile`):
- `make install-dev`: Install development dependencies and pre-commit hooks
- `make lint`: Run all linters using pre-commit
- `make test`: Run pytest with coverage
- `make build`: Build PyPI package distribution

**Sources:** [Makefile:1-52](), [docs/changelog.md:379-382]()

## Version Information

| Component | Version | Python Support |
|-----------|---------|---------------|
| llm-guard | 0.3.16 | 3.10, 3.11, 3.12 |
| llm-guard-api | 0.3.16 (synchronized) | 3.10, 3.11, 3.12 |
| Distribution | PyPI, Docker Hub | N/A |
| Documentation | MkDocs (latest) | N/A |

The library and API versions are synchronized to ensure compatibility. Both require Python 3.10 or higher.

**Sources:** [pyproject.toml:10](), [pyproject.toml:19](), [llm_guard_api/pyproject.toml:23]()

## Documentation Structure

The documentation is built with MkDocs and organized into six main sections:

1. **Get Started** ([mkdocs.yml:99-105]()): Installation, quickstart, playground, attacks, best practices
2. **Tutorials** ([mkdocs.yml:106-116]()): Optimization, OpenAI SDK, LiteLLM, Langchain, RAG examples
3. **Input Scanners** ([mkdocs.yml:117-132]()): 15 input scanner references with configuration details
4. **Output Scanners** ([mkdocs.yml:133-153]()): 21 output scanner references with usage examples
5. **API** ([mkdocs.yml:154-158]()): API overview, deployment, reference, client integration
6. **Customization** ([mkdocs.yml:160-161]()): Adding custom scanners, extending functionality

The documentation is deployed to `https://protectai.github.io/llm-guard` via GitHub Actions on changes to the `docs/` directory.

**Sources:** [mkdocs.yml:1-165]()

---

