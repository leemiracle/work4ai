# Page: Introduction to Neuronpedia

# Introduction to Neuronpedia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx](apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/api/explanation/search/route.tsx](apps/webapp/app/api/explanation/search/route.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/app/page.tsx](apps/webapp/app/page.tsx)
- [apps/webapp/app/search-explanations/page.tsx](apps/webapp/app/search-explanations/page.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/explanations-searcher.tsx](apps/webapp/components/explanations-searcher.tsx)
- [apps/webapp/components/feature-selector/sourceset-selector.tsx](apps/webapp/components/feature-selector/sourceset-selector.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/public/swagger.json](apps/webapp/public/swagger.json)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



Neuronpedia is an open-source interpretability platform designed to help researchers and developers understand, visualize, and interact with the internal representations of neural network models. It provides a comprehensive suite of tools for exploring activations, automatically generating explanations, steering model behavior, and tracing circuits within AI models.

This document provides a high-level overview of Neuronpedia's architecture, components, and core features. For detailed setup instructions, see [Installation and Setup](#1.1). For a deep dive into the system design, see [Architecture Overview](#1.2).

Sources: [README.md:9-13](), [apps/webapp/app/page.tsx:114-137]()

## Key Features

Neuronpedia consolidates multiple mechanistic interpretability techniques into a single platform:

| Feature | Description |
|---------|-------------|
| **Model Exploration** | Browse over 4TB of activations, Sparse Autoencoder (SAE) dashboards, and metadata [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx:15-15](). |
| **Activation Testing** | Test how specific inputs activate neurons or SAE features in real-time via the `InferenceSearcher` [apps/webapp/app/page.tsx:38-38](). |
| **Steering** | Manipulate model behavior by pinning activations using the `SteerModal` or `Assistant Axis` features [apps/webapp/components/nav/navbar-buttons.tsx:71-79](). |
| **Auto-interpretation** | Generate and score human-readable explanations for features using LLMs and the `delphi` library [README.md:428-429](). |
| **Circuit Tracing** | Visualize causal relationships between features using the `Circuit Tracer` (CLT) [apps/webapp/components/nav/navbar-buttons.tsx:81-89](). |
| **Advanced Lens** | Inspect model internals using the `Jacobian Lens` for logit attribution [apps/webapp/components/nav/navbar-buttons.tsx:48-56](). |
| **Search** | Semantic search for features by natural language description or token activation patterns [apps/webapp/components/nav/navbar-buttons.tsx:3-7](). |

Sources: [README.md:12-12](), [apps/webapp/app/page.tsx:135-137](), [apps/webapp/app/blog/posts/interp-explorer.mdx:18-23]()

## System Architecture

Neuronpedia is a monorepo consisting of several independent services that communicate via REST APIs and shared data schemas.

### Service Interaction Map

```mermaid
graph TD
    User["User 👤"] -->|"HTTPS"| WebApp["webapp (Next.js)"]
    WebApp -->|"Prisma ORM"| DB[("PostgreSQL + pgvector (Neuronpedia DB)")]
    
    WebApp -->|"REST API"| Inference["inference service (Python/FastAPI)"]
    WebApp -->|"REST API"| AutoInterp["autointerp service (Python/FastAPI)"]
    
    Inference -->|"TransformerLens / nnsight"| Models["LLM Weights (Gemma, Llama, etc.)"]
    Inference -->|"SAELens"| SAEs["Sparse Autoencoders"]
    
    AutoInterp -->|"Delphi Library"| Explainer["Explanation Generation"]
    AutoInterp -->|"External API"| LLM["OpenAI / Anthropic / Gemini"]

    subgraph "Storage & Data"
        DB
        S3["AWS S3 (Dashboards & Graphs)"]
    end
    
    WebApp -.-> S3
```

Sources: [README.md:36-42](), [apps/webapp/prisma/schema.prisma:20-25](), [apps/webapp/package.json:108-109]()

## Core Components

### Web Application (`webapp`)
The central hub of the platform, built with Next.js and Prisma. It handles user authentication, data persistence, and coordinates requests between the inference and auto-interpretation backends.
- **Entity Management**: Uses Prisma to manage models, sources (SAEs), neurons, and user-generated lists [apps/webapp/prisma/schema.prisma:81-143]().
- **API Routes**: Provides the public and internal API for fetching activations and metadata [apps/webapp/app/api/explanation/search/route.tsx]().
- **Admin Panel**: A dedicated interface for importing SAE data and managing the local database [apps/webapp/app/page.tsx:102-107]().

Sources: [apps/webapp/package.json:50-155](), [apps/webapp/app/page.tsx:98-109]()

### Inference Service
A high-performance Python service that runs the actual AI models. It supports multiple backends like `TransformerLens`, `nnsight`, and `vLLM`.
- **Functionality**: Computes feature activations, performs steering, and runs "Top-K by token" searches to find features that fire on specific text [README.md:432-435]().
- **SAE Support**: Uses `SAELens` to load and run sparse autoencoders against model residual streams [apps/webapp/prisma/schema.prisma:97-97]().

Sources: [README.md:426-427](), [apps/webapp/package.json:109-109]()

### Auto-interpretation Service
Automates the labeling of millions of features.
- **Generation**: Uses LLMs to summarize what a feature "means" based on its top-activating examples.
- **Scoring**: Validates explanations by predicting activations on new text and comparing them to ground truth [README.md:428-429]().

Sources: [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx:53-64]()

## Natural Language to Code Mapping

This diagram bridges the conceptual "Interpretability Tasks" to the specific code entities and routes that implement them.

### Logic Flow and Code Entities

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant W as webapp (Next.js)
    participant I as inference-service
    participant D as DB (PostgreSQL)

    Note over U,D: Task: Search for features activating on 'Apple'
    U->>W: POST /api/search-topk-by-token
    W->>I: GET /v1/activation/topk_by_token
    I->>I: run_inference(model_id, text='Apple')
    I-->>W: { activations: [...] }
    W->>D: query(Neuron.modelId, Neuron.index)
    D-->>W: { metadata, labels }
    W-->>U: Render <InferenceSearcher /> results
```

Sources: [apps/webapp/components/nav/navbar-buttons.tsx:3-7](), [apps/webapp/prisma/schema.prisma:207-230](), [README.md:432-435]()

## Deployment & Data Pipeline

Neuronpedia is designed to be flexible, allowing for local development or large-scale cloud deployment.

- **Local Development**: Uses `docker-compose.yaml` and `Makefile` commands like `make webapp-localhost-run` to orchestrate services [README.md:88-89](), [Makefile:1-20]().
- **Production**: Deploys to Kubernetes (GKE) with specialized node pools for GPUs (A100/L4) to handle model inference [README.md:132-147]().
- **Data Import**: Researchers can import their own SAEs via the Admin panel or by generating dashboard files that the webapp ingests [apps/webapp/app/page.tsx:102-107]().

Sources: [README.md:60-97](), [CONTRIBUTING.md:1-41]()

## Getting Started

1. **Explore**: Visit [Neuronpedia.org](https://neuronpedia.org) to see the platform in action with models like Gemma 2 and Llama 3.
2. **Install**: See [Installation and Setup](#1.1) to run a local instance.
3. **Contribute**: Check the [Contributing Guide](#4.4) to help build new interpretability tools.

Sources: [README.md:51-58](), [apps/webapp/app/page.tsx:114-137]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.inference.gpt2-small.res-jb](.env.inference.gpt2-small.res-jb)
- [.nocustomca](.nocustomca)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [apps/autointerp/.dockerignore](apps/autointerp/.dockerignore)
- [apps/inference/Dockerfile](apps/inference/Dockerfile)
- [apps/webapp/.env.example](apps/webapp/.env.example)
- [apps/webapp/Dockerfile](apps/webapp/Dockerfile)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/db-init.sh](apps/webapp/db-init.sh)
- [apps/webapp/init.sh](apps/webapp/init.sh)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)
- [docker/compose.autointerp.gpu.yaml](docker/compose.autointerp.gpu.yaml)
- [docker/compose.hf-cache.yaml](docker/compose.hf-cache.yaml)
- [docker/compose.inference.dev.yaml](docker/compose.inference.dev.yaml)
- [docker/compose.inference.gpu.yaml](docker/compose.inference.gpu.yaml)
- [docker/compose.webapp.dev.yaml](docker/compose.webapp.dev.yaml)
- [docker/compose.webapp.test.yaml](docker/compose.webapp.test.yaml)
- [docker/compose.yaml](docker/compose.yaml)

</details>



This document provides detailed instructions for installing and setting up Neuronpedia, an open-source interpretability platform for understanding AI models. You'll learn how to configure Neuronpedia for different environments - from quick demo setups to full local development environments using Docker and Make commands.

## System Requirements

Neuronpedia can run on any modern operating system with the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Any modern OS (tested on macOS 15, but works on Windows/Linux) |
| Memory | At least 16GB RAM recommended |
| Docker | Docker Desktop (UI) or Docker Engine (no UI) |
| CPU | Modern multi-core processor |
| GPU | Optional but recommended for larger models (CUDA 12.1.0 supported) |
| Storage | Varies by models/data; minimum 10GB free space |

Sources: [apps/inference/Dockerfile:2-3](), [README.md:37-42]()

## Installation Options Overview

Neuronpedia offers several installation paths depending on your needs:

```mermaid
flowchart TD
    Start["Choose Installation Option"] --> Choice{"What do you need?"}
    
    Choice -->|"Quick exploration"| Demo["Demo Environment"]
    Choice -->|"Development"| Local["Local Environment"]
    Choice -->|"Cloud deployment"| Vercel["Vercel Deployment"]
    
    Demo -->|"make webapp-demo-build/run"| DemoResult["Limited features<br>Public models & data<br>Read-only access"]
    
    Local --> LocalDB["Local Database<br>make webapp-localhost-build/run"]
    Local --> DevWebapp["Webapp Development<br>make webapp-localhost-dev"]
    Local --> DevInference["Inference Development<br>make inference-localhost-dev"]
    
    LocalDB --> ImportData["Import data<br>via Admin Panel"]
    
    LocalDB & DevWebapp & DevInference --> FullEnv["Complete local environment"]
    
    Vercel -->|"One-click deploy"| VercelResult["Custom hosted Neuronpedia"]
```

Sources: [README.md:60-127](), [Makefile:8-51]()

## Quick Start - Demo Environment

This method connects to a public demo database and remote inference servers. It's the fastest way to start exploring Neuronpedia features.

1. Install Docker Desktop or Docker Engine and launch it.
2. Generate your local environment file:
   ```bash
   make init-env
   ```
3. Build the webapp (uses `ENV_FILE=../.env.demo`):
   ```bash
   make webapp-demo-build
   ```
4. Launch the webapp:
   ```bash
   make webapp-demo-run
   ```
5. Once everything is up, open [localhost:3000](http://localhost:3000) in your browser.

Sources: [Makefile:8-35](), [Makefile:37-52](), [README.md:79-91]()

## Local Environment Setup

For development or loading custom models, you'll need a local environment. You can set up components incrementally.

### Local Database Setup

Setting up a local database allows you to import and manage your own data. The `db-init` service handles Prisma migrations and schema setup [docker/compose.yaml:21-39]().

1. Build the webapp with local database:
   ```bash
   make webapp-localhost-build
   ```
2. Launch the webapp with local database:
   ```bash
   make webapp-localhost-run
   ```
3. Open [localhost:3000](http://localhost:3000) in your browser.

After setup, your database will be empty. You'll need to import data using the **Admin Panel** [apps/webapp/components/nav/navbar-buttons.tsx:38-46]():

1. Navigate to [localhost:3000/admin](http://localhost:3000/admin).
2. Use the admin interface to download activations and explanations for specific layers.

```mermaid
graph TD
    subgraph "Local Database Setup"
        Build["make webapp-localhost-build"] --> Run["make webapp-localhost-run"]
        Run --> Admin["Access Admin Panel<br>/admin"]
        Admin --> Download["Download Source Data"]
    end
    
    subgraph "Code Entity Space: Database"
        Postgres["Service: postgres<br>pgvector/pgvector:pg15"] 
        Migration["Service: db-init<br>Dockerfile: apps/webapp/Dockerfile<br>target: db-init"]
        Volume["Volume: postgres_data"]
    end
    
    Run --> Postgres
    Run --> Migration
    Postgres --> Volume
    Migration --> Postgres
```

Sources: [Makefile:58-77](), [docker/compose.yaml:41-59](), [apps/webapp/Dockerfile:68-88](), [README.md:68-76]()

### Local Webapp Development

For frontend and API development with hot reloading, you run the development build which mounts the local code into the container [Makefile:93-104]().

1. Install Node.js:
   ```bash
   make install-nodejs
   ```
2. Install webapp dependencies locally:
   ```bash
   make webapp-localhost-install
   ```
3. Run the webapp in development mode:
   ```bash
   make webapp-localhost-dev
   ```

Sources: [Makefile:78-91](), [Makefile:93-104](), [README.md:112-127]()

### Local Inference Service

To run model inference locally for activation testing and steering, you must configure a `MODEL_SOURCESET`.

1. Install inference dependencies:
   ```bash
   make inference-localhost-install
   ```
2. Build the inference server image:
   ```bash
   # For systems with CUDA GPUs
   make inference-localhost-build-gpu
   
   # For systems without GPUs
   make inference-localhost-build
   ```
3. Run the inference server with a specific configuration (e.g., GPT-2 Small):
   ```bash
   make inference-localhost-dev MODEL_SOURCESET=gpt2-small.res-jb
   ```

```mermaid
graph TD
    subgraph "Natural Language Space"
        Inference["Run Local Inference"]
        Config["Choose Model Configuration"]
    end

    subgraph "Code Entity Space"
        ComposeInference["Service: inference<br>apps/inference/Dockerfile"]
        ModelEnv["File: .env.inference.[MODEL_SOURCESET]"]
        TLens["Library: TransformerLens"]
        FastAPI["Entrypoint: apps/inference/start.py"]
    end

    Inference --> ComposeInference
    Config --> ModelEnv
    ComposeInference --> ModelEnv
    ComposeInference --> FastAPI
    FastAPI --> TLens
```

Sources: [Makefile:119-158](), [apps/inference/Dockerfile:128-133](), [docker/compose.yaml:60-79]()

## Environment Configuration

### Key Environment Variables

The `.env` file (created via `make init-env`) configures global settings.

| Variable | Description | Source |
|----------|-------------|--------|
| `OPENAI_API_KEY` | Required for Search Explanations | [Makefile:21-27]() |
| `HF_TOKEN` | Required for gated Hugging Face models | [Makefile:28-34]() |
| `IS_LOCALHOST` | Enables local-only features like the Admin link | [apps/webapp/components/nav/navbar-buttons.tsx:38]() |
| `CUSTOM_CA_BUNDLE` | Support for custom CA certificates in Docker | [apps/webapp/Dockerfile:10-12]() |

### Multi-Service Architecture

Neuronpedia is a monorepo with multiple standalone services defined in `docker/compose.yaml`.

| Service | Port | Description |
|---------|------|-------------|
| `webapp` | 3000 | Next.js frontend and main API |
| `inference` | 5002 | Model activation and steering server |
| `autointerp` | 5003 | Automated feature explanation service |
| `graph` | 5004 | Circuit tracing and attribution graph service |
| `graph-crm` | 5005 | Complete Replacement Model graph service |

Sources: [docker/compose.yaml:4-134](), [README.md:38-42]()

## Vercel Deployment

For cloud deployment without managing infrastructure:

1. Use the "Deploy" button on the GitHub repository [README.md:14-15]().
2. Configure environment variables in the Vercel dashboard.
3. Vercel handles the Next.js build and hosting of the `webapp` package.

Sources: [README.md:65-77](), [apps/webapp/app/footer.tsx:3-37]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.inference.deepseek-r1-distill-llama-8b.llamascope-slimpj-res-32k](.env.inference.deepseek-r1-distill-llama-8b.llamascope-slimpj-res-32k)
- [.github/workflows/autointerp-tests.yml](.github/workflows/autointerp-tests.yml)
- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/inference-tests.yml](.github/workflows/inference-tests.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/autointerp/Dockerfile](apps/autointerp/Dockerfile)
- [apps/autointerp/README.md](apps/autointerp/README.md)
- [apps/autointerp/poetry.lock](apps/autointerp/poetry.lock)
- [apps/autointerp/pyproject.toml](apps/autointerp/pyproject.toml)
- [apps/autointerp/server.py](apps/autointerp/server.py)
- [apps/inference/Makefile](apps/inference/Makefile)
- [apps/inference/README.md](apps/inference/README.md)
- [apps/inference/pyproject.toml](apps/inference/pyproject.toml)
- [apps/inference/start.py](apps/inference/start.py)
- [apps/inference/tests/integration/test_lens_prompt_parity.py](apps/inference/tests/integration/test_lens_prompt_parity.py)
- [apps/inference/uv.lock](apps/inference/uv.lock)
- [apps/nla/.gitignore](apps/nla/.gitignore)
- [apps/nla/README.md](apps/nla/README.md)
- [apps/nla/__init__.py](apps/nla/__init__.py)
- [apps/nla/nla_inference.py](apps/nla/nla_inference.py)
- [apps/nla/pyproject.toml](apps/nla/pyproject.toml)
- [apps/nla/scripts/oom_stress.py](apps/nla/scripts/oom_stress.py)
- [apps/nla/scripts/quantization/build_compressed_tensors_reconstructor.py](apps/nla/scripts/quantization/build_compressed_tensors_reconstructor.py)
- [apps/nla/scripts/quantization/build_compressed_tensors_source.py](apps/nla/scripts/quantization/build_compressed_tensors_source.py)
- [apps/nla/scripts/quantization/build_compressed_tensors_verbalizer.py](apps/nla/scripts/quantization/build_compressed_tensors_verbalizer.py)
- [apps/nla/server.py](apps/nla/server.py)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)
- [schemas/Makefile](schemas/Makefile)
- [schemas/README.md](schemas/README.md)

</details>



This document provides a technical overview of Neuronpedia's system architecture, explaining how the core services (webapp, inference, autointerp, and NLA) interact. Neuronpedia is built on a microservices-based architecture that separates high-resource model inference from the user-facing web application and data management.

## Core System Architecture

Neuronpedia consists of several primary services that communicate via REST APIs defined by OpenAPI schemas.

```mermaid
graph TD
    User["User"] --> WebApp["Webapp (Next.js)"]
    WebApp --> InferenceService["Inference Service (FastAPI)"]
    WebApp --> AutointerpService["Autointerp Service (FastAPI)"]
    WebApp --> NLAService["NLA Service (SGLang)"]
    WebApp --> DB[("PostgreSQL (Prisma)")]
    
    InferenceService --> TL["TransformerLens / nnsight"]
    InferenceService --> SAELens["SAE-Lens"]
    
    AutointerpService --> Delphi["EleutherAI Delphi"]
    
    NLAService --> SGL["SGLang Engine"]
    
    subgraph "Orchestration & Data"
        WebApp
        DB
    end
```

Sources: [README.md:37-44](), [apps/inference/README.md:22-32](), [apps/autointerp/README.md:15-19]()

## Service Details

### Web Application (webapp)
The webapp is a Next.js application that serves as the central hub. It manages the frontend UI, authentication, and the primary PostgreSQL database via Prisma.

- **API Gateway**: Orchestrates requests to backend Python services using generated clients (e.g., `InferenceClient`).
- **Data Management**: Stores metadata for models, SAE sources, features, and user-generated content like lists and tags.
- **Circuit Tracing**: Interfaces with specialized graph workers to generate and store attribution graphs.

Sources: [apps/webapp/components/nav/navbar-buttons.tsx:23-150](), [README.md:98-108]()

### Inference Service
A FastAPI Python server dedicated to running LLMs and Sparse Autoencoders (SAEs). It abstracts model complexity and provides activations, steering, and lens capabilities.

- **Multi-Backend**: Supports `TransformerLens`, `nnsight`, and `vLLM` for different model types [apps/inference/pyproject.toml:18-29]().
- **SAE Management**: Dynamically loads SAE weights using `SAE-Lens` to compute feature activations on-the-fly [apps/inference/README.md:28-30]().
- **Steering**: Implements activation addition/subtraction for model steering via `steerllm` [apps/inference/pyproject.toml:33]().
- **Lens Endpoints**: Provides Logit Lens and Jacobian Lens visualizations to inspect how model internal states map to output logits [apps/inference/start.py:137-162]().

Sources: [apps/inference/neuronpedia_inference/server.py:1-318](), [apps/inference/start.py:20-168]()

### Auto-Interpretation Service (autointerp)
This service automates the labeling of features by using LLMs to explain activation patterns.

- **Explanation Generation**: Uses EleutherAI's `delphi` library to prompt LLMs (via OpenRouter or direct APIs) to describe what a feature represents [apps/autointerp/README.md:17-19]().
- **Scoring**: Evaluates the quality of generated explanations using embedding-based or LLM-based scorers [apps/autointerp/README.md:23-24]().

Sources: [apps/autointerp/server.py:1-50](), [apps/autointerp/README.md:1-24]()

### Natural Language Autoencoder (NLA) Service
The NLA service provides a more advanced form of interpretation by mapping activation vectors directly to natural language and back using specialized model pairs.

- **Verbalizer**: Maps hidden-state vectors to text snippets using `sglang` for efficient inference [apps/nla/nla_inference.py:6-10]().
- **Reconstructor**: Maps text back to hidden-state vectors to validate the semantic mapping [apps/nla/nla_inference.py:11-12]().
- **Architecture**: Leverages `sgl.Engine` with `input_embeds` injection to process raw vectors as tokens [apps/nla/nla_inference.py:94-104]().

Sources: [apps/nla/nla_inference.py:1-46](), [apps/webapp/components/nav/navbar-buttons.tsx:58-69]()

## Code Entity Interaction (Natural Language to Code)

The following diagram maps high-level system interactions to specific code entities and file structures.

```mermaid
sequenceDiagram
    participant UI as "WebApp UI (navbar-buttons.tsx)"
    participant API as "WebApp API Routes (Next.js)"
    participant INF as "Inference Server (server.py)"
    participant SAE as "SAE Manager (sae_manager.py)"
    
    UI->>API: GET /api/activation/single
    API->>INF: POST /v1/activation/single
    INF->>SAE: get_activations(model, sae_id, prompt)
    SAE-->>INF: Tensor[Activations]
    INF-->>API: ActivationResponse
    API-->>UI: JSON Data
```

Sources: [apps/webapp/components/nav/navbar-buttons.tsx:7-20](), [apps/inference/neuronpedia_inference/server.py:1-50](), [apps/inference/README.md:163-188]()

## OpenAPI & Client Generation System

Neuronpedia uses a strict schema-first approach for service communication. Schemas are defined in YAML and used to generate type-safe clients for both the TypeScript webapp and Python services.

- **Schemas**: Located in `schemas/openapi/`.
- **TypeScript Client**: Generated for the webapp to call backend services with full IDE autocompletion.
- **Python Client**: `neuronpedia-inference-client` is used by the inference service and other Python tools to maintain consistent data structures [apps/inference/pyproject.toml:32]().

```mermaid
graph LR
    Schema["openapi/schemas/*.yaml"] -->|"codegen"| TSClient["packages/typescript/neuronpedia-client"]
    Schema -->|"codegen"| PyClient["packages/python/neuronpedia-inference-client"]
    TSClient --> WebApp["apps/webapp"]
    PyClient --> Inference["apps/inference"]
```

Sources: [README.md:41-42](), [apps/inference/README.md:32-33](), [schemas/README.md:1-15]()

## Deployment & Scaling

Neuronpedia is designed to run in diverse environments:
1.  **Local (Docker Compose)**: Orchestrates `webapp`, `inference`, `autointerp`, and `postgres` for local development [README.md:83-92]().
2.  **Production (Kubernetes)**: Deploys services to GKE. Inference servers are typically placed on GPU-enabled node pools (e.g., A100 or L4) using Kustomize overlays [apps/inference/README.md:153-156]().
3.  **Graph Generation (RunPod)**: High-volume circuit tracing tasks are offloaded to serverless GPU workers (RunPod) to handle bursty workloads without idling expensive production GPUs.

Sources: [README.md:122-135](), [apps/inference/README.md:101-134]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



This document provides an overview of the main services that constitute Neuronpedia: the web application, the inference service, and the auto-interpretation service. Together, these components form an open-source interpretability platform for understanding AI models.

## System Overview

Neuronpedia is built around three core services that work together to provide a comprehensive AI model interpretability platform. Each service is designed as a standalone application that can be deployed and scaled independently.

**Diagram: Core Service Architecture**
```mermaid
graph TD
    User["User 👤"] --> WebApp["Web Application (Next.js)"]
    WebApp --> InferenceServer["Inference Service (Python/FastAPI)"]
    WebApp --> AutointerpServer["Autointerp Service (Python/FastAPI)"]
    WebApp --> DB[("PostgreSQL (Prisma)")]
    
    InferenceServer --> Models["AI Models (TransformerLens/nnsight)"]
    InferenceServer --> SAEs["Sparse Autoencoders (SAELens)"]
    
    AutointerpServer --> Delphi["EleutherAI Delphi"]
    AutointerpServer --> ExternalLLMs["External LLM APIs (OpenAI/Gemini/Anthropic)"]
    
    subgraph "Core Services"
        WebApp
        InferenceServer
        AutointerpServer
    end

    classDef service stroke-width:1px;
    class WebApp,InferenceServer,AutointerpServer service;
```
Sources: [README.md:38-42](), [apps/webapp/package.json:37-156]()

## Web Application (webapp)

The web application is the central hub of Neuronpedia. Built with **Next.js**, it serves as the frontend interface, the primary API gateway, and the orchestrator for data persistence via **Prisma**.

### Key Responsibilities
- **Data Management**: Uses Prisma ORM to interact with a PostgreSQL database containing metadata for models, SAEs, and features [apps/webapp/prisma/schema.prisma:1-25]().
- **Visualization**: Renders complex interpretability dashboards, UMAP plots, and circuit graphs using libraries like `d3`, `plotly.js`, and `@xyflow/react` [apps/webapp/package.json:80-121]().
- **Client Generation**: Integrates with the inference and autointerp services using generated TypeScript clients: `neuronpedia-inference-client` and `neuronpedia-autointerp-client` [apps/webapp/package.json:108-109]().
- **Authentication**: Manages user accounts and secrets (e.g., OpenAI keys) via `next-auth` [apps/webapp/prisma/schema.prisma:27-80]().

For details, see [Web Application (webapp)](#2.1).

Sources: [apps/webapp/package.json:1-156](), [apps/webapp/prisma/schema.prisma:1-200]()

## Inference Service

The inference service is a Python-based FastAPI application dedicated to running the heavy lifting of mechanistic interpretability: model activations and steering.

### Key Responsibilities
- **Model Loading**: Loads LLMs using `TransformerLens` or `nnsight` for activation patching and hook-based analysis.
- **SAE Management**: Integrates with `SAELens` to load Sparse Autoencoders and map model residual streams to interpretable features.
- **API Endpoints**: Provides critical endpoints for the webapp, such as `/v1/activation/all` for token-level feature activations and `/v1/steer/completion` for real-time model manipulation.

For details, see [Inference Service](#2.2).

Sources: [README.md:31-31](), [apps/webapp/package.json:109-109]()

## Auto-Interpretation Service (autointerp)

The auto-interpretation service automates the process of explaining what specific neurons or SAE features represent in natural language.

### Key Responsibilities
- **Explanation Generation**: Uses EleutherAI's `delphi` library or external LLMs (GPT-4, Claude) to generate hypotheses for feature behavior.
- **Scoring**: Implements automated scoring systems to validate how well a natural language explanation predicts a feature's activations on unseen text.
- **NLA Integration**: Supports the "Natural Language Autoencoder" (NLA) feature, allowing users to query the model's latent space using natural language.

For details, see [Auto-Interpretation Service](#2.3).

Sources: [README.md:33-34](), [apps/webapp/package.json:108-108](), [apps/webapp/components/nav/navbar-buttons.tsx:58-69]()

## Component Interaction

The following diagram illustrates how specific code entities across the services interact to fulfill a user request, such as viewing a feature dashboard.

**Diagram: Feature Dashboard Data Flow**
```mermaid
sequenceDiagram
    participant UI as "NavBarButtons"
    participant API as "webapp API Route"
    participant DB as "PostgreSQL (Prisma)"
    participant INF as "Inference Service"

    UI->>API: Request Feature Data (modelId, layer, index)
    API->>DB: query "Neuron" table [schema.prisma]
    DB-->>API: return metadata & top activations
    API->>INF: call "/v1/activation/all" [inference-client]
    INF-->>API: return live activations for sample text
    API-->>UI: return consolidated JSON
```
Sources: [apps/webapp/components/nav/navbar-buttons.tsx:23-145](), [apps/webapp/prisma/schema.prisma:1033-1070](), [apps/webapp/package.json:109-109]()

## Deployment & Environments

Neuronpedia is designed to be portable. It can be run in several modes defined by environment variables and `Make` commands.

| Environment | Purpose | Key Command |
| :--- | :--- | :--- |
| **Localhost** | Local development with a local DB | `make webapp-localhost-run` |
| **Demo** | Runs with a pre-populated demo database | `make webapp-demo-run` |
| **Production** | Scaled Kubernetes deployment | `kustomize build ...` |

Sources: [README.md:82-121](), [apps/webapp/package.json:5-24]()

---

# Page: Web Application (webapp)

# Web Application (webapp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx](apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx)
- [apps/webapp/app/api/admin/upload-eval/route.ts](apps/webapp/app/api/admin/upload-eval/route.ts)
- [apps/webapp/app/api/admin/upload-sae-config/route.ts](apps/webapp/app/api/admin/upload-sae-config/route.ts)
- [apps/webapp/app/api/auth/[...nextauth]/authOptions.ts](apps/webapp/app/api/auth/[...nextauth]/authOptions.ts)
- [apps/webapp/app/api/explanation/search/route.tsx](apps/webapp/app/api/explanation/search/route.tsx)
- [apps/webapp/app/api/nla/explain-saelens/route.ts](apps/webapp/app/api/nla/explain-saelens/route.ts)
- [apps/webapp/app/blog/blog-util.ts](apps/webapp/app/blog/blog-util.ts)
- [apps/webapp/app/list/[id]/list.tsx](apps/webapp/app/list/[id]/list.tsx)
- [apps/webapp/app/page.tsx](apps/webapp/app/page.tsx)
- [apps/webapp/app/sae-bench/evals-plot.tsx](apps/webapp/app/sae-bench/evals-plot.tsx)
- [apps/webapp/app/sae-bench/evals-table.tsx](apps/webapp/app/sae-bench/evals-table.tsx)
- [apps/webapp/app/search-explanations/page.tsx](apps/webapp/app/search-explanations/page.tsx)
- [apps/webapp/app/steer/[slug]/page.tsx](apps/webapp/app/steer/[slug]/page.tsx)
- [apps/webapp/components/explanations-searcher.tsx](apps/webapp/components/explanations-searcher.tsx)
- [apps/webapp/components/feature-selector/sourceset-selector.tsx](apps/webapp/components/feature-selector/sourceset-selector.tsx)
- [apps/webapp/components/nav/navbar.tsx](apps/webapp/components/nav/navbar.tsx)
- [apps/webapp/components/nav/user-dropdown.tsx](apps/webapp/components/nav/user-dropdown.tsx)
- [apps/webapp/components/new-vector-form.tsx](apps/webapp/components/new-vector-form.tsx)
- [apps/webapp/components/panes/explanations-pane.tsx](apps/webapp/components/panes/explanations-pane.tsx)
- [apps/webapp/components/panes/lists-pane.tsx](apps/webapp/components/panes/lists-pane.tsx)
- [apps/webapp/components/steer/completion-chat.tsx](apps/webapp/components/steer/completion-chat.tsx)
- [apps/webapp/components/umap/umap.tsx](apps/webapp/components/umap/umap.tsx)
- [apps/webapp/eslint.config.mjs](apps/webapp/eslint.config.mjs)
- [apps/webapp/lib/db/user.ts](apps/webapp/lib/db/user.ts)
- [apps/webapp/lib/email/email.ts](apps/webapp/lib/email/email.ts)
- [apps/webapp/lib/external/autointerp-scorer-nla.ts](apps/webapp/lib/external/autointerp-scorer-nla.ts)
- [apps/webapp/lib/utils/nla.ts](apps/webapp/lib/utils/nla.ts)
- [apps/webapp/lib/utils/saelens.ts](apps/webapp/lib/utils/saelens.ts)
- [apps/webapp/lib/with-user.ts](apps/webapp/lib/with-user.ts)
- [apps/webapp/middleware.ts](apps/webapp/middleware.ts)
- [apps/webapp/next.config.js](apps/webapp/next.config.js)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/public/swagger.json](apps/webapp/public/swagger.json)
- [apps/webapp/public/usedby/vb.png](apps/webapp/public/usedby/vb.png)

</details>



This document details the web application (webapp) component of Neuronpedia - the central user-facing service that provides the interface for exploring, understanding, and manipulating AI models. The webapp connects users to the interpretability features while coordinating with other services in the Neuronpedia ecosystem.

## 1. Overview

The Neuronpedia webapp is a Next.js application that serves as both the frontend UI and a set of API endpoints. It enables users to explore neural network models, visualize neuron activations, search for features, steer model behavior, and collaborate on interpretability research.

### Code Entity Space to System Diagram

```mermaid
graph TD
    User["User"] --> WebApp["Webapp (Next.js)"]
    WebApp --> InferenceService["Inference Service"]
    WebApp --> AutointerpService["Autointerp Service"]
    WebApp --> Database[(PostgreSQL Database)]
    
    subgraph "apps/webapp/app (Frontend)"
        Pages["Pages (page.tsx)"]
        Components["UI Components (/components)"]
        Providers["Context Providers (/components/provider)"]
    end
    
    subgraph "apps/webapp/app/api (Backend)"
        APIRoutes["API Routes"]
        DatabaseAccess["Prisma Client (lib/db)"]
        ExternalServices["External Clients (package.json)"]
    end
    
    WebApp --> Frontend
    WebApp --> Backend
    
    Frontend --> Pages
    Frontend --> Components
    Frontend --> Providers
    
    Backend --> APIRoutes
    Backend --> DatabaseAccess
    Backend --> ExternalServices
```

The web application serves multiple deployment scenarios, including production, local development, and a specific "Demo Mode" for public read-only access [apps/webapp/app/page.tsx:99-109]().

Sources: [apps/webapp/app/page.tsx:1-110](), [apps/webapp/package.json:1-35]()

## 2. Project Structure

The webapp follows the Next.js App Router structure and utilizes a standalone output for Docker compatibility [apps/webapp/next.config.js:11-11]().

```
apps/webapp/
├── app/             # Next.js App Router (Pages and API)
│   ├── api/         # API endpoints (Auth, Search, Steer, etc.)
│   ├── [modelId]/   # Dynamic routes for model-specific features
│   ├── sae-bench/   # SAE evaluation results and tables
├── components/      # React components (Nav, Panes, UI)
├── lib/             # Utilities, database helpers, and environment logic
├── prisma/          # PostgreSQL schema and migrations
├── public/          # Static assets (logos, swagger.json)
```

Key configuration files include `next.config.js` which handles rewrites for legacy paths like `/circuit-tracer` to `/graph` [apps/webapp/next.config.js:72-75]().

Sources: [apps/webapp/package.json:1-10](), [apps/webapp/next.config.js:1-120]()

## 3. Frontend Architecture

The frontend is built with React 19 and Next.js 15 [apps/webapp/package.json:110-125](). It uses TailwindCSS for styling and Radix UI for accessible primitives.

### 3.1 Key Pages and Navigation

The `NavBar` component [apps/webapp/components/nav/navbar.tsx:16-130]() dynamically adjusts based on the current path and session status.

- **Homepage** (`app/page.tsx`): Provides the primary entry point for interpretability exploration [apps/webapp/app/page.tsx:85-110]().
- **Search Explanations** (`app/search-explanations/page.tsx`): Implements semantic and keyword search across feature interpretations [apps/webapp/components/explanations-searcher.tsx:36-74]().
- **SAE Evaluation** (`app/sae-bench/`): Displays performance metrics and plots for Sparse Autoencoders [apps/webapp/app/sae-bench/evals-table.tsx]().

### 3.2 State Management and Context

The application relies on several context providers to synchronize state:
- `GlobalProvider`: Centralized store for model metadata, user session, and toast notifications.
- `InferenceActivationAllProvider`: Manages live activation data from the inference service [apps/webapp/app/page.tsx:3-3]().
- `ExplanationScoreDetailProvider`: Manages the state for scoring and validating feature explanations [apps/webapp/components/panes/explanations-pane.tsx:2-2]().

Sources: [apps/webapp/components/nav/navbar.tsx:1-130](), [apps/webapp/app/page.tsx:1-110](), [apps/webapp/components/explanations-searcher.tsx:1-100]()

## 4. Database Schema (Prisma)

Neuronpedia uses PostgreSQL with the `pgvector` extension for semantic search capabilities [apps/webapp/prisma/schema.prisma:24-25]().

### Data Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ USER_SECRET : "has"
    USER ||--o{ EXPLANATION : "creates"
    MODEL ||--o{ NEURON : "contains"
    MODEL ||--o{ SOURCE_SET : "organized_by"
    SOURCE_SET ||--o{ NEURON : "contains"
    NEURON ||--o{ EXPLANATION : "described_by"
    EXPLANATION ||--o{ VOTE : "receives"

    USER {
        string id PK
        string name UK
        boolean admin
    }
    MODEL {
        string id PK
        string displayName
        int layers
    }
    NEURON {
        string modelId FK
        string layer
        string index
        float[] vector
    }
    EXPLANATION {
        string id PK
        string text
        string userId FK
    }
```

The schema supports complex interpretability metadata, such as `ModelHeadMetrics` for attention patterns [apps/webapp/prisma/schema.prisma:85-85]() and `GraphMetadata` for circuit visualizations [apps/webapp/prisma/schema.prisma:167-196]().

Sources: [apps/webapp/prisma/schema.prisma:1-200](), [apps/webapp/prisma/generated/zod/index.ts:1-100]()

## 5. API and Middleware

### 5.1 Authentication and Security

Authentication is handled via `NextAuth` with a Prisma adapter [apps/webapp/package.json:48-48]().
- **API Keys**: Users can generate `NEURONPEDIA` type secrets to access the API programmatically [apps/webapp/lib/db/user.ts:9-43]().
- **Middleware**: The `middleware.ts` file implements sophisticated rate limiting using Upstash Redis [apps/webapp/middleware.ts:1-65](). It differentiates between `NORMAL_RATE_LIMITS` and `HIGHER_RATE_LIMITS` based on the user's API key [apps/webapp/middleware.ts:154-156]().

### 5.2 Key API Endpoints

- `/api/nla/explain-saelens`: Triggers the Natural Language Autoencoder (NLA) to generate feature explanations [apps/webapp/components/panes/explanations-pane.tsx:157-162]().
- `/api/explanation/search`: Handles vector-based semantic search for features [apps/webapp/components/explanations-searcher.tsx:159-163]().
- `/api/steer`: Endpoints for model steering and activation manipulation [apps/webapp/middleware.ts:27-27]().

Sources: [apps/webapp/middleware.ts:1-162](), [apps/webapp/lib/db/user.ts:1-100](), [apps/webapp/components/panes/explanations-pane.tsx:123-170]()

## 6. Integration and External Services

The webapp acts as a gateway to several external and internal systems:
- **Inference Client**: Uses `neuronpedia-inference-client` to communicate with GPU workers [apps/webapp/package.json:109-109]().
- **Autointerp Client**: Uses `neuronpedia-autointerp-client` for automated interpretation workflows [apps/webapp/package.json:108-108]().
- **Cloud Storage**: Integrates with AWS S3 for hosting large assets like dashboard JSONs and graph metadata [apps/webapp/package.json:13-16]().

Sources: [apps/webapp/package.json:10-120](), [apps/webapp/next.config.js:90-91]()

---

# Page: Inference Service

# Inference Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.inference.gemma-2-2b-it.gemmascope-res-16k](.env.inference.gemma-2-2b-it.gemmascope-res-16k)
- [.env.localhost](.env.localhost)
- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/inference-tests.yml](.github/workflows/inference-tests.yml)
- [apps/inference/Makefile](apps/inference/Makefile)
- [apps/inference/README.md](apps/inference/README.md)
- [apps/inference/k8s/README.md](apps/inference/k8s/README.md)
- [apps/inference/k8s/overlays/cpu/base/kustomization.yaml](apps/inference/k8s/overlays/cpu/base/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/base-lite/kustomization.yaml](apps/inference/k8s/overlays/gpu/base-lite/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/base/kustomization.yaml](apps/inference/k8s/overlays/gpu/base/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-a/kustomization.yaml](apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-a/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-b/kustomization.yaml](apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-b/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/gemma-2-2b-2/kustomization.yaml](apps/inference/k8s/overlays/gpu/gemma-2-2b-2/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/qwen3-4b/kustomization.yaml](apps/inference/k8s/overlays/gpu/qwen3-4b/kustomization.yaml)
- [apps/inference/neuronpedia_inference/args.py](apps/inference/neuronpedia_inference/args.py)
- [apps/inference/neuronpedia_inference/config.py](apps/inference/neuronpedia_inference/config.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/all.py](apps/inference/neuronpedia_inference/endpoints/activation/all.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/attention.py](apps/inference/neuronpedia_inference/endpoints/activation/attention.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/single.py](apps/inference/neuronpedia_inference/endpoints/activation/single.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py](apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py)
- [apps/inference/neuronpedia_inference/endpoints/steer/completion.py](apps/inference/neuronpedia_inference/endpoints/steer/completion.py)
- [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py](apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py)
- [apps/inference/neuronpedia_inference/endpoints/util/sae_topk_by_decoder_cossim.py](apps/inference/neuronpedia_inference/endpoints/util/sae_topk_by_decoder_cossim.py)
- [apps/inference/neuronpedia_inference/inference_utils/steering.py](apps/inference/neuronpedia_inference/inference_utils/steering.py)
- [apps/inference/neuronpedia_inference/sae_manager.py](apps/inference/neuronpedia_inference/sae_manager.py)
- [apps/inference/neuronpedia_inference/saes/saelens.py](apps/inference/neuronpedia_inference/saes/saelens.py)
- [apps/inference/neuronpedia_inference/server.py](apps/inference/neuronpedia_inference/server.py)
- [apps/inference/neuronpedia_inference/utils.py](apps/inference/neuronpedia_inference/utils.py)
- [apps/inference/pyproject.toml](apps/inference/pyproject.toml)
- [apps/inference/start.py](apps/inference/start.py)
- [apps/inference/tests/conftest.py](apps/inference/tests/conftest.py)
- [apps/inference/tests/integration/test_activation_all.py](apps/inference/tests/integration/test_activation_all.py)
- [apps/inference/tests/integration/test_activation_single.py](apps/inference/tests/integration/test_activation_single.py)
- [apps/inference/tests/integration/test_activation_topk_by_token.py](apps/inference/tests/integration/test_activation_topk_by_token.py)
- [apps/inference/tests/integration/test_initialize.py](apps/inference/tests/integration/test_initialize.py)
- [apps/inference/tests/integration/test_lens_prompt_parity.py](apps/inference/tests/integration/test_lens_prompt_parity.py)
- [apps/inference/tests/integration/test_sae_topk_by_decoder_cossim.py](apps/inference/tests/integration/test_sae_topk_by_decoder_cossim.py)
- [apps/inference/tests/integration/test_sae_vector.py](apps/inference/tests/integration/test_sae_vector.py)
- [apps/inference/tests/test_data/sae_vector_integration_test_data.json](apps/inference/tests/test_data/sae_vector_integration_test_data.json)
- [apps/inference/tests/unit/test_config.py](apps/inference/tests/unit/test_config.py)
- [apps/inference/tests/unit/test_orthogonal_projector.py](apps/inference/tests/unit/test_orthogonal_projector.py)
- [apps/inference/tests/unit/test_sae_manager.py](apps/inference/tests/unit/test_sae_manager.py)
- [apps/inference/uv.lock](apps/inference/uv.lock)
- [apps/webapp/.dockerignore](apps/webapp/.dockerignore)

</details>



The Inference Service is a high-performance backend responsible for loading large language models and Sparse Autoencoders (SAEs). it provides critical REST API endpoints for model inference, feature activation extraction, and real-time model steering.

## Architecture Overview

The Inference Service is built using **FastAPI** and supports multiple backends including **TransformerLens**, **nnsight**, and **vLLM** (via the `chatspace` vendor library). It employs a singleton pattern for configuration and model management to ensure consistent state across the application.

### High-Level Architecture

```mermaid
graph TD
    Client["Client (Webapp/API)"] -->|REST| FastAPI["FastAPI Server"]
    
    subgraph "Inference Service"
        FastAPI --> Endpoints["Endpoints (activation, steer, lens)"]
        Endpoints --> ModelMgr["Model (Shared Instance)"]
        Endpoints --> SAEMgr["SAE Manager"]
        
        ModelMgr --> TL["TransformerLens"]
        ModelMgr --> NNS["nnsight"]
        ModelMgr --> VLLM["vLLM / Chatspace"]
        
        SAEMgr --> SAELens["SAE-Lens"]
        SAEMgr --> LRU["LRU Cache"]
    end
    
    TL --> GPU["GPU / CUDA"]
    VLLM --> GPU
    SAELens --> GPU
```
Sources: [apps/inference/neuronpedia_inference/server.py:43-91](), [apps/inference/neuronpedia_inference/shared.py:56-61](), [apps/inference/neuronpedia_inference/sae_manager.py:29-55]()

### Multi-Backend Support
The service dynamically switches behavior based on the loaded model type:
*   **TransformerLens**: Used for standard mechanistic interpretability tasks and research models [apps/inference/neuronpedia_inference/server.py:30-31]().
*   **nnsight**: Utilized for large-scale models and complex tracing (e.g., Llama-3.1-8B) [apps/inference/neuronpedia_inference/server.py:28-29]().
*   **vLLM / Chatspace**: Optimized for high-throughput steering and chat completions on Linux-based GPU nodes [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:60-81]().

## Key Components

### SAE Management
The `SAEManager` handles the lifecycle of Sparse Autoencoders. Because loading hundreds of SAEs would exceed VRAM, it implements an **LRU (Least Recently Used)** cache to swap SAEs in and out of memory.

```mermaid
classDiagram
    class SAEManager {
        -max_loaded_saes: int
        -loaded_saes: OrderedDict
        -sae_set_to_saes: dict
        +get_instance() SAEManager
        +get_sae(source) SAE
        +load_sae(model_id, sae_id)
        +unload_sae(sae_id)
        +get_sae_hook(sae_id) string
    }
```
Sources: [apps/inference/neuronpedia_inference/sae_manager.py:29-55](), [apps/inference/neuronpedia_inference/sae_manager.py:161-173]()

### Configuration System
The `Config` class manages environment-driven settings, including model IDs, data types (`float16`, `bfloat16`, `float32`), and device allocation [apps/inference/neuronpedia_inference/config.py:14-84]().

## Core API Endpoints

### Activation Endpoints
These endpoints extract internal activations from the model and pass them through the relevant SAE to find feature activations.

*   **`/activation/single`**: Returns activations for a specific feature index across a prompt [apps/inference/neuronpedia_inference/endpoints/activation/single.py:31-43]().
*   **`/activation/all`**: Returns activations for all features in a specific SAE set, typically used for the "Dashboard" view [apps/inference/neuronpedia_inference/endpoints/activation/all.py:32-36]().
*   **`/activation/topk-by-token`**: Identifies which features fired most strongly for each token in the input [apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py:38-42]().

### Steering Endpoints
Steering allows users to modify model behavior by injecting SAE feature vectors into the residual stream during generation.

*   **`/steer/completion`**: Standard text completion with additive steering [apps/inference/neuronpedia_inference/endpoints/steer/completion.py:48-50]().
*   **`/steer/completion-chat`**: Chat-formatted steering supporting `vLLM` and the "Assistant Axis" persona monitor [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-161]().

### Data Flow: Steering Request
```mermaid
sequenceDiagram
    participant C as Client
    participant E as steer/completion
    participant M as Model Instance
    participant S as SAEManager
    
    C->>E: POST (Prompt, FeatureID, Strength)
    E->>S: get_sae(source)
    S-->>E: W_dec (Feature Vector)
    E->>M: generate(hooks=[steering_hook])
    M->>M: Apply Vector to Residual Stream
    M-->>E: Generated Tokens
    E-->>C: JSON/SSE Stream
```
Sources: [apps/inference/neuronpedia_inference/endpoints/steer/completion.py:161-190](), [apps/inference/neuronpedia_inference/inference_utils/steering.py:58-76]()

## Kubernetes Deployment

Neuronpedia uses Kubernetes (GKE) to scale inference across different hardware profiles.

### Deployment Strategy
Deployments are managed via `kustomize` overlays, allowing different configurations for CPU and GPU nodes:
*   **CPU Overlays**: Used for smaller models like `gpt2-small` [apps/inference/k8s/README.md:103-104]().
*   **GPU Overlays**: Targeted at Llama-3 and Gemma-2 models, utilizing NVIDIA A100 or L4 GPUs [apps/inference/k8s/README.md:105-120]().

### Health and Monitoring
The service includes a `/steer/health` endpoint that reports GPU memory utilization and system RAM, specifically for the `vLLM` engine to prevent and debug hanging requests [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:109-130]().

Sources: [apps/inference/k8s/README.md:1-23](), [apps/inference/neuronpedia_inference/nnsight_health.py:1-20]()

---

# Page: Auto-Interpretation Service

# Auto-Interpretation Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.inference.deepseek-r1-distill-llama-8b.llamascope-slimpj-res-32k](.env.inference.deepseek-r1-distill-llama-8b.llamascope-slimpj-res-32k)
- [.github/workflows/autointerp-tests.yml](.github/workflows/autointerp-tests.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [CLAUDE.md](CLAUDE.md)
- [apps/autointerp/Dockerfile](apps/autointerp/Dockerfile)
- [apps/autointerp/Makefile](apps/autointerp/Makefile)
- [apps/autointerp/README.md](apps/autointerp/README.md)
- [apps/autointerp/neuronpedia_autointerp/routes/explain/default.py](apps/autointerp/neuronpedia_autointerp/routes/explain/default.py)
- [apps/autointerp/neuronpedia_autointerp/routes/score/embedding.py](apps/autointerp/neuronpedia_autointerp/routes/score/embedding.py)
- [apps/autointerp/neuronpedia_autointerp/routes/score/fuzz_detection.py](apps/autointerp/neuronpedia_autointerp/routes/score/fuzz_detection.py)
- [apps/autointerp/neuronpedia_autointerp/utils.py](apps/autointerp/neuronpedia_autointerp/utils.py)
- [apps/autointerp/poetry.lock](apps/autointerp/poetry.lock)
- [apps/autointerp/pyproject.toml](apps/autointerp/pyproject.toml)
- [apps/autointerp/server.py](apps/autointerp/server.py)
- [apps/nla/.gitignore](apps/nla/.gitignore)
- [apps/nla/README.md](apps/nla/README.md)
- [apps/nla/__init__.py](apps/nla/__init__.py)
- [apps/nla/nla_inference.py](apps/nla/nla_inference.py)
- [apps/nla/pyproject.toml](apps/nla/pyproject.toml)
- [apps/nla/scripts/oom_stress.py](apps/nla/scripts/oom_stress.py)
- [apps/nla/scripts/quantization/build_compressed_tensors_reconstructor.py](apps/nla/scripts/quantization/build_compressed_tensors_reconstructor.py)
- [apps/nla/scripts/quantization/build_compressed_tensors_source.py](apps/nla/scripts/quantization/build_compressed_tensors_source.py)
- [apps/nla/scripts/quantization/build_compressed_tensors_verbalizer.py](apps/nla/scripts/quantization/build_compressed_tensors_verbalizer.py)
- [apps/nla/server.py](apps/nla/server.py)
- [apps/webapp/app/api/user/api-key-update/route.tsx](apps/webapp/app/api/user/api-key-update/route.tsx)
- [apps/webapp/components/edit-profile-form.tsx](apps/webapp/components/edit-profile-form.tsx)
- [apps/webapp/components/explanation-score-detail-dialog.tsx](apps/webapp/components/explanation-score-detail-dialog.tsx)
- [apps/webapp/lib/external/autointerp-explainer-acts.ts](apps/webapp/lib/external/autointerp-explainer-acts.ts)
- [apps/webapp/lib/external/autointerp-explainer-att.ts](apps/webapp/lib/external/autointerp-explainer-att.ts)
- [apps/webapp/lib/external/autointerp-explainer-logits.ts](apps/webapp/lib/external/autointerp-explainer-logits.ts)
- [apps/webapp/lib/external/autointerp-explainer.ts](apps/webapp/lib/external/autointerp-explainer.ts)
- [apps/webapp/lib/external/autointerp-scorer-recall-json.ts](apps/webapp/lib/external/autointerp-scorer-recall-json.ts)
- [apps/webapp/lib/external/autointerp-scorer-recall.ts](apps/webapp/lib/external/autointerp-scorer-recall.ts)
- [apps/webapp/lib/utils/autointerp.ts](apps/webapp/lib/utils/autointerp.ts)
- [schemas/Makefile](schemas/Makefile)
- [schemas/README.md](schemas/README.md)

</details>



The Auto-Interpretation Service is a core component of Neuronpedia that automatically generates and evaluates human-readable explanations for neural network features. This service bridges the gap between raw neural activations and meaningful interpretations by leveraging Large Language Models (LLMs) to analyze activation patterns and produce textual explanations.

## Overview

The service utilizes EleutherAI's `delphi` (formerly `sae-auto-interp`) library for the core logic of explanation generation and scoring [apps/autointerp/README.md:15-18](). It operates as a FastAPI-based Python server [apps/autointerp/server.py:105-106]() that communicates with the Neuronpedia webapp via OpenAPI-generated clients [schemas/README.md:8-14]().

```mermaid
graph TD
    WebApp["apps/webapp"] -->|"POST /explain/default"| AutoInterpAPI["apps/autointerp/server.py"]
    AutoInterpAPI -->|"explain_default()"| Explainers["neuronpedia_autointerp/routes/explain/default.py"]
    
    Explainers --> Delphi["sae-auto-interp (EleutherAI)"]
    Delphi --> ExternalLLMs["External LLMs (OpenAI/Anthropic/Gemini)"]
    
    AutoInterpAPI -->|"generate_score_embedding()"| ScoreEmbed["neuronpedia_autointerp/routes/score/embedding.py"]
    ScoreEmbed --> StellaModel["SentenceTransformer (stella_en_400M_v5)"]
    
    AutoInterpAPI -->|"generate_score_fuzz_detection()"| ScoreFuzz["neuronpedia_autointerp/routes/score/fuzz_detection.py"]
```
Sources: [apps/autointerp/server.py:70-106](), [apps/autointerp/README.md:15-18](), [apps/autointerp/pyproject.toml:18-18]()

## Natural Language Autoencoder (NLA)

A significant part of the auto-interpretation ecosystem is the NLA service, which uses a "Verbalizer" and "Reconstructor" pair to map between activation space and natural language space [apps/nla/nla_inference.py:3-8]().

### NLA Architecture

The NLA service implements:
1.  **Verbalizer**: Maps hidden-state vectors to text using an `sgl.Engine` with `input_embeds` injection [apps/nla/nla_inference.py:6-10]().
2.  **Reconstructor**: Maps text back to hidden-state vectors using pure PyTorch models [apps/nla/nla_inference.py:7-11]().

```mermaid
graph LR
    subgraph "NLA Space"
        Vector["Activation Vector"]
        Text["Natural Language Explanation"]
    end

    subgraph "Code Entity Space"
        NLAClient["NLAClient (Verbalizer)"]
        NLAReconstructor["NLAReconstructor"]
        SGLEngine["sgl.Engine"]
    end

    Vector --> NLAClient
    NLAClient --> SGLEngine
    SGLEngine --> Text
    Text --> NLAReconstructor
    NLAReconstructor --> Vector
```
Sources: [apps/nla/nla_inference.py:1-16](), [apps/nla/nla_inference.py:44-46]()

### Vector Injection
The `NLAClient` performs inference by injecting vectors into the model's context at a specific `<INJECT>` placeholder [apps/nla/nla_inference.py:44-45](). It identifies the embedding layer using common suffixes like `embed_tokens.weight` or `wte.weight` [apps/nla/nla_inference.py:46-46]().

## Explanation Generation

Neuronpedia supports multiple prompt-based explanation strategies, implemented primarily in the webapp's external library directory.

| Explainer Strategy | Description | Implementation |
| :--- | :--- | :--- |
| **Logits Explainer** | Uses top activating tokens and positive logits to find patterns. | [apps/webapp/lib/external/autointerp-explainer-logits.ts:10-34]() |
| **Attention Explainer** | Summarizes patterns of "to" and "from" token sequences. | [apps/webapp/lib/external/autointerp-explainer-att.ts:15-25]() |
| **Activations Explainer** | Analyzes documents with token-level activation values (0-10). | [apps/webapp/lib/external/autointerp-explainer-acts.ts:10-28]() |

### Logit-Based Prompting
The `generateExplanationLogits` function constructs a multi-method prompt for the LLM, instructing it to try:
1.  **Method 1**: Look for commonalities in `MAX_ACTIVATING_TOKENS` [apps/webapp/lib/external/autointerp-explainer-logits.ts:20-20]().
2.  **Method 2**: Look for patterns in `TOKENS_AFTER_MAX_ACTIVATING_TOKEN` [apps/webapp/lib/external/autointerp-explainer-logits.ts:21-21]().
3.  **Method 3**: Analyze `TOP_POSITIVE_LOGITS` [apps/webapp/lib/external/autointerp-explainer-logits.ts:22-22]().

## Scoring Methods

The service provides endpoints to evaluate the accuracy of generated explanations.

### Embedding Scorer
The `score_embedding_endpoint` uses the `stella_en_400M_v5` SentenceTransformer model to compare the semantic content of explanations against activating examples [apps/autointerp/server.py:57-65]().
*   **Initialization**: The model is loaded onto CUDA during server startup if available [apps/autointerp/server.py:109-111]().
*   **Execution**: Calls `generate_score_embedding` which interfaces with the `delphi` library [apps/autointerp/server.py:91-96]().

### Fuzz and Detection Scorers
*   **Detection Scorer**: Measures how well an explanation allows an LLM to distinguish between activating and non-activating text snippets.
*   **Fuzz Scorer**: Evaluates robustness by testing the explanation against perturbed versions of the input data [apps/autointerp/server.py:99-102]().

## Implementation Details

### API Security
The server implements a simple header-based authentication using an `X-SECRET-KEY`. If a `SECRET` is defined in the environment, all requests must provide a matching key [apps/autointerp/server.py:114-130]().

### Data Flow for Scoring

```mermaid
sequenceDiagram
    participant W as Webapp (TypeScript)
    participant S as server.py (FastAPI)
    participant R as score/embedding.py
    participant M as SentenceTransformer

    W->>S: POST /v1/score/embedding (ScoreEmbeddingPostRequest)
    S->>R: generate_score_embedding(request, model)
    R->>M: encode(explanations/activations)
    M-->>R: embeddings
    R-->>S: Score Result
    S-->>W: JSON Response
```
Sources: [apps/autointerp/server.py:91-96](), [apps/autointerp/neuronpedia_autointerp/routes/score/embedding.py:25-26]()

### Tokenizer Sanitization
The NLA service includes a specific `_sanitize_tokenizer_config` function to handle malformed `extra_special_tokens` in certain checkpoints (e.g., Qwen2.5-NLA), converting list-based tokens into the dictionary format expected by modern `transformers` versions [apps/nla/nla_inference.py:161-175]().

Sources: [apps/nla/nla_inference.py:1-180](), [apps/autointerp/server.py:1-135](), [apps/webapp/lib/external/autointerp-explainer-logits.ts:1-85](), [apps/autointerp/README.md:1-106]()

---

# Page: Interpretability Features

# Interpretability Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx](apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/api/explanation/search/route.tsx](apps/webapp/app/api/explanation/search/route.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/app/page.tsx](apps/webapp/app/page.tsx)
- [apps/webapp/app/search-explanations/page.tsx](apps/webapp/app/search-explanations/page.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/explanations-searcher.tsx](apps/webapp/components/explanations-searcher.tsx)
- [apps/webapp/components/feature-selector/sourceset-selector.tsx](apps/webapp/components/feature-selector/sourceset-selector.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/public/swagger.json](apps/webapp/public/swagger.json)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



Neuronpedia provides a comprehensive suite of interpretability tools designed to help researchers and practitioners understand the internal workings of AI models. These features enable users to visualize, search, explore, and manipulate model internals (neurons and Sparse Autoencoder features) to gain insights into how models process and generate text.

```mermaid
flowchart TD
    User["User 👤"] --> |"Explores model internals"| InterpFeatures["Interpretability Features"]
    
    subgraph "Interpretability Features"
        CircuitVis["Circuit Visualization\n(CLT)"]
        Search["Search & Exploration"]
        AutoInterp["Auto-Interpretation"]
        Steering["Model Steering"]
        SAEBench["SAEBench & Evaluation"]
    end
    
    InterpFeatures --> |"Displays"| ModelInsights["Model Insights"]
    ModelInsights --> |"Provides"| User
```
Sources: [README.md:55-58](), [apps/webapp/app/page.tsx:114-137]()

## Circuit Visualization (CLT)

The **Circuit Visualization** system, also known as **Causal Language Tracing (CLT)**, allows users to visualize the causal connections between neurons and features within a model. It helps users understand how information flows through the model and which components are most important for specific outputs.

Neuronpedia supports advanced graph types, including **Complete Replacement Models (CRMs)** which incorporate MLP transcoders and **LORSA** (Low-Rank Sparse Attention) nodes [apps/webapp/app/blog/posts/interp-explorer.mdx:60-72]().

For details, see [Circuit Visualization (CLT)](#3.1).

Sources: [apps/webapp/app/blog/posts/interp-explorer.mdx:58-78](), [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx:54-57]()

## Search and Exploration

Neuronpedia offers multiple search modalities to discover features and patterns within models:

*   **Semantic Explanation Search:** Uses vector embeddings to find features based on natural language descriptions [README.md:12-12]().
*   **TopK-by-token Search:** Finds the top-activating features for specific tokens in a provided text [apps/webapp/components/nav/navbar-buttons.tsx:3-3]().
*   **Interpretability Explorer:** A crowdsourced, categorized reference of tools, papers, and resources [apps/webapp/app/blog/posts/interp-explorer.mdx:40-54]().
*   **UMAP & Feature Dashboards:** High-dimensional visualizations and detailed activation dashboards for every feature [README.md:12-12]().

For details, see [Search and Exploration](#3.2).

Sources: [apps/webapp/components/explanations-searcher.tsx:36-74](), [apps/webapp/app/blog/posts/interp-explorer.mdx:40-54](), [apps/webapp/app/page.tsx:37-38]()

## Auto-Interpretation

Neuronpedia uses Large Language Models (LLMs) to automatically generate human-readable explanations for neurons and features. This service supports various explainer types (logits, activations, attention) and scoring methods to validate the accuracy of the generated interpretations.

The platform also features the **Natural Language Autoencoder (NLA)**, which provides a specialized UI for exploring how language is encoded within the model [apps/webapp/components/nav/navbar-buttons.tsx:58-69]().

For details, see [Auto-Interpretation](#3.3).

Sources: [apps/webapp/app/page.tsx:41-41](), [apps/webapp/components/nav/navbar-buttons.tsx:58-69](), [README.md:12-12]()

## Model Steering

Model steering allows users to interactively manipulate model behavior by adjusting feature activations. This is primarily facilitated through the **Steerer UI** and the **Assistant Axis**, which enables monitoring and steering of specific personas or behaviors (e.g., safety-relevant features) [apps/webapp/components/nav/navbar-buttons.tsx:71-79]().

Advanced visualizations like the **Jacobian Lens** allow users to see the direct influence of features on the model's output logits [apps/webapp/components/nav/navbar-buttons.tsx:48-56]().

For details, see [Model Steering](#3.4).

Sources: [apps/webapp/app/page.tsx:39-40](), [apps/webapp/components/nav/navbar-buttons.tsx:48-79](), [apps/webapp/tests-playwright/production/gemmascope.test.ts:23-28]()

## SAEBench and Evaluation

**SAEBench** is a comprehensive framework for evaluating Sparse Autoencoders (SAEs). It provides standardized benchmarks across multiple dimensions, including sparsity (L0), reconstruction quality, and downstream task performance. The system includes an interactive evals table and specialized visualizations like **HeadVis** for inspecting attention head patterns.

For details, see [SAEBench and Evaluation](#3.5).

Sources: [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx:68-68](), [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx:48-64]()

## Feature Interaction Map

The following diagram bridges the high-level interpretability concepts to the specific code entities and UI routes that implement them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Search["Semantic Search"]
        Steer["Model Steering"]
        Circuit["Circuit Tracing"]
        Bench["SAE Evaluation"]
    end

    subgraph "Code Entity Space"
        ExpSearch["ExplanationsSearcher Component"]
        SteerUI["AssistantAxis UI"]
        CLT["CircuitCLTProvider"]
        SAEBenchUI["SAEBench Page"]
    end

    subgraph "Routes & APIs"
        SearchRoute["/search-explanations"]
        SteerRoute["/[modelId]/assistant-axis"]
        GraphRoute["/[modelId]/graph"]
        BenchRoute["/sae-bench"]
    end

    Search --- ExpSearch --- SearchRoute
    Steer --- SteerUI --- SteerRoute
    Circuit --- CLT --- GraphRoute
    Bench --- SAEBenchUI --- BenchRoute
```
Sources: [apps/webapp/components/explanations-searcher.tsx:36-74](), [apps/webapp/components/nav/navbar-buttons.tsx:48-89](), [apps/webapp/app/page.tsx:37-48]()

---

# Page: Circuit Visualization (CLT)

# Circuit Visualization (CLT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/graph/Dockerfile](apps/graph/Dockerfile)
- [apps/graph/README.md](apps/graph/README.md)
- [apps/graph/neuronpedia_graph/crm_backend.py](apps/graph/neuronpedia_graph/crm_backend.py)
- [apps/graph/neuronpedia_graph/format_converter.py](apps/graph/neuronpedia_graph/format_converter.py)
- [apps/graph/neuronpedia_graph/server.py](apps/graph/neuronpedia_graph/server.py)
- [apps/graph/poetry.lock](apps/graph/poetry.lock)
- [apps/graph/pyproject.toml](apps/graph/pyproject.toml)
- [apps/graph/runpod-gemma-2-2b/poetry.lock](apps/graph/runpod-gemma-2-2b/poetry.lock)
- [apps/graph/runpod-gemma-2-2b/pyproject.toml](apps/graph/runpod-gemma-2-2b/pyproject.toml)
- [apps/graph/runpod-gemma-2-2b/rp_handler.py](apps/graph/runpod-gemma-2-2b/rp_handler.py)
- [apps/graph/runpod-qwen3-4b/Dockerfile](apps/graph/runpod-qwen3-4b/Dockerfile)
- [apps/graph/runpod-qwen3-4b/poetry.lock](apps/graph/runpod-qwen3-4b/poetry.lock)
- [apps/graph/runpod-qwen3-4b/pyproject.toml](apps/graph/runpod-qwen3-4b/pyproject.toml)
- [apps/graph/runpod-qwen3-4b/rp_handler.py](apps/graph/runpod-qwen3-4b/rp_handler.py)
- [apps/graph/start.py](apps/graph/start.py)
- [apps/webapp/app/[modelId]/graph/feature-detail-item.tsx](apps/webapp/app/[modelId]/graph/feature-detail-item.tsx)
- [apps/webapp/app/[modelId]/graph/feature-detail.tsx](apps/webapp/app/[modelId]/graph/feature-detail.tsx)
- [apps/webapp/app/[modelId]/graph/generate-graph-modal.tsx](apps/webapp/app/[modelId]/graph/generate-graph-modal.tsx)
- [apps/webapp/app/[modelId]/graph/graph-controls.tsx](apps/webapp/app/[modelId]/graph/graph-controls.tsx)
- [apps/webapp/app/[modelId]/graph/graph-info-modal.tsx](apps/webapp/app/[modelId]/graph/graph-info-modal.tsx)
- [apps/webapp/app/[modelId]/graph/graph-toolbar.tsx](apps/webapp/app/[modelId]/graph/graph-toolbar.tsx)
- [apps/webapp/app/[modelId]/graph/graph-types.ts](apps/webapp/app/[modelId]/graph/graph-types.ts)
- [apps/webapp/app/[modelId]/graph/link-graph.tsx](apps/webapp/app/[modelId]/graph/link-graph.tsx)
- [apps/webapp/app/[modelId]/graph/modals/load-subgraph-modal.tsx](apps/webapp/app/[modelId]/graph/modals/load-subgraph-modal.tsx)
- [apps/webapp/app/[modelId]/graph/modals/save-subgraph-modal.tsx](apps/webapp/app/[modelId]/graph/modals/save-subgraph-modal.tsx)
- [apps/webapp/app/[modelId]/graph/modals/subgraph-item.tsx](apps/webapp/app/[modelId]/graph/modals/subgraph-item.tsx)
- [apps/webapp/app/[modelId]/graph/modals/welcome-modal.tsx](apps/webapp/app/[modelId]/graph/modals/welcome-modal.tsx)
- [apps/webapp/app/[modelId]/graph/node-connections.tsx](apps/webapp/app/[modelId]/graph/node-connections.tsx)
- [apps/webapp/app/[modelId]/graph/np-feature-link.tsx](apps/webapp/app/[modelId]/graph/np-feature-link.tsx)
- [apps/webapp/app/[modelId]/graph/page.tsx](apps/webapp/app/[modelId]/graph/page.tsx)
- [apps/webapp/app/[modelId]/graph/score-worker-client.ts](apps/webapp/app/[modelId]/graph/score-worker-client.ts)
- [apps/webapp/app/[modelId]/graph/score.worker.ts](apps/webapp/app/[modelId]/graph/score.worker.ts)
- [apps/webapp/app/[modelId]/graph/subgraph.tsx](apps/webapp/app/[modelId]/graph/subgraph.tsx)
- [apps/webapp/app/[modelId]/graph/upload-graph-modal.tsx](apps/webapp/app/[modelId]/graph/upload-graph-modal.tsx)
- [apps/webapp/app/[modelId]/graph/utils.ts](apps/webapp/app/[modelId]/graph/utils.ts)
- [apps/webapp/app/[modelId]/graph/wrapper.tsx](apps/webapp/app/[modelId]/graph/wrapper.tsx)
- [apps/webapp/app/api/graph/feature-details-schema.json](apps/webapp/app/api/graph/feature-details-schema.json)
- [apps/webapp/app/api/graph/generate/route.ts](apps/webapp/app/api/graph/generate/route.ts)
- [apps/webapp/app/api/graph/graph-schema.json](apps/webapp/app/api/graph/graph-schema.json)
- [apps/webapp/app/api/graph/save-to-db/route.ts](apps/webapp/app/api/graph/save-to-db/route.ts)
- [apps/webapp/app/api/graph/signed-put/route.ts](apps/webapp/app/api/graph/signed-put/route.ts)
- [apps/webapp/app/api/graph/subgraph/delete/route.ts](apps/webapp/app/api/graph/subgraph/delete/route.ts)
- [apps/webapp/app/api/graph/subgraph/list-featured/route.ts](apps/webapp/app/api/graph/subgraph/list-featured/route.ts)
- [apps/webapp/app/api/graph/subgraph/list/route.ts](apps/webapp/app/api/graph/subgraph/list/route.ts)
- [apps/webapp/app/api/graph/subgraph/save/route.ts](apps/webapp/app/api/graph/subgraph/save/route.ts)
- [apps/webapp/app/beta/circuit/clt/page.tsx](apps/webapp/app/beta/circuit/clt/page.tsx)
- [apps/webapp/app/blog/posts/interp-orgs-assemble.mdx](apps/webapp/app/blog/posts/interp-orgs-assemble.mdx)
- [apps/webapp/app/graph/info/content.tsx](apps/webapp/app/graph/info/content.tsx)
- [apps/webapp/app/graph/info/markdown-data.ts](apps/webapp/app/graph/info/markdown-data.ts)
- [apps/webapp/app/graph/info/page.tsx](apps/webapp/app/graph/info/page.tsx)
- [apps/webapp/app/graph/info/plots-data.ts](apps/webapp/app/graph/info/plots-data.ts)
- [apps/webapp/app/graph/info/plots.tsx](apps/webapp/app/graph/info/plots.tsx)
- [apps/webapp/app/graph/page.tsx](apps/webapp/app/graph/page.tsx)
- [apps/webapp/app/graph/validator/page.tsx](apps/webapp/app/graph/validator/page.tsx)
- [apps/webapp/components/custom-tooltip.tsx](apps/webapp/components/custom-tooltip.tsx)
- [apps/webapp/components/provider/graph-modal-provider.tsx](apps/webapp/components/provider/graph-modal-provider.tsx)
- [apps/webapp/components/provider/graph-provider.tsx](apps/webapp/components/provider/graph-provider.tsx)
- [apps/webapp/components/shadcn/dialog.tsx](apps/webapp/components/shadcn/dialog.tsx)
- [apps/webapp/lib/utils/graph.ts](apps/webapp/lib/utils/graph.ts)
- [apps/webapp/public/usedby/anthropic.png](apps/webapp/public/usedby/anthropic.png)
- [apps/webapp/public/usedby/landscapebg.jpg](apps/webapp/public/usedby/landscapebg.jpg)
- [docker/compose.graph.dev.yaml](docker/compose.graph.dev.yaml)
- [docker/compose.graph.gpu.yaml](docker/compose.graph.gpu.yaml)

</details>



This document describes the Circuit Visualization system in Neuronpedia, which provides interactive visualization of AI model circuits using Causal Language Tracing (CLT). It enables researchers and users to explore neural network activations, understand relationships between neurons, and analyze how information flows through these circuits.

## Overview

The Circuit Visualization (CLT) system provides a multi-view interface for exploring neural circuits within transformer models. It renders attribution graphs showing how different components in a neural network relate to each other and influence model outputs. The system consists of four main interactive views:

1.  **Link Graph**: Visualizes connections between features across layers.
2.  **Node Connections**: Displays input and output connections for a selected node.
3.  **Subgraph**: Creates a customizable, focused view of important features using a force-directed layout.
4.  **Feature Detail**: Shows examples and activation patterns for selected features.

```mermaid
graph TD
    User["User"] --> WebUI["Web UI"]
    WebUI --> GP["GraphProvider"]
    
    subgraph "Circuit Visualization Components"
        GP --> LinkGraph["LinkGraph"]
        GP --> NodeConn["GraphNodeConnections"]
        GP --> Subgraph["Subgraph"]
        GP --> FeatureDetail["GraphFeatureDetail"]
    end
    
    LinkGraph --> UserInteraction["User Interaction"]
    NodeConn --> UserInteraction
    Subgraph --> UserInteraction
    FeatureDetail --> UserInteraction
    
    GP --> FetchData["Fetch Graph Data (S3/Cloudfront)"]
    GP --> ManageState["Manage visState (CltVisState)"]
```

Sources:
- [apps/webapp/components/provider/graph-provider.tsx:56-117]()
- [apps/webapp/app/[modelId]/graph/wrapper.tsx:71-91]()

## System Architecture

The CLT visualization system is built using a React-based architecture with a central state provider (`GraphProvider`) and a specialized state context for high-frequency updates (`GraphStateProvider`).

```mermaid
classDiagram
    class GraphProvider {
        +selectedGraph: CLTGraph
        +visState: CltVisState
        +getGraph(graphSlug)
        +updateVisStateField()
        +resetSelectedGraphToDefaultVisState()
    }
    
    class GraphStateProvider {
        +hoveredIdRef: MutableRefObject
        +clickedIdRef: MutableRefObject
        +updateHoverState()
        +updateClickedState()
    }

    class LinkGraph {
        +render()
        -colorLinks()
        -handleNodeClick()
    }
    
    class Subgraph {
        +render()
        -renderForceSimulation()
        -handleGrouping()
    }
    
    GraphProvider --> LinkGraph : provides metadata/visState
    GraphStateProvider --> LinkGraph : provides hover/click refs
    GraphProvider --> Subgraph : provides pinned nodes
```

Sources:
- [apps/webapp/components/provider/graph-provider.tsx:147-210]()
- [apps/webapp/app/[modelId]/graph/link-graph.tsx:113-134]()
- [apps/webapp/app/[modelId]/graph/subgraph.tsx:100-141]()

### Key Data Structures

The system uses the `AttributionGraph` data model (defined in a JSON schema) to represent circuits.

| Data Structure | Description | Source File |
| :--- | :--- | :--- |
| `CLTGraph` | Root object containing nodes, links, and metadata | [apps/webapp/app/[modelId]/graph/graph-types.ts]() |
| `CLTGraphNode` | Represents a feature, neuron, or error term | [apps/webapp/app/[modelId]/graph/graph-types.ts]() |
| `CLTGraphLink` | Represents a causal connection (attribution weight) | [apps/webapp/app/[modelId]/graph/graph-types.ts]() |
| `CltVisState` | Tracks UI state like pinned nodes, supernodes, and thresholds | [apps/webapp/app/[modelId]/graph/graph-types.ts]() |
| `GraphMetadata` | Prisma model for graph discovery and user ownership | [prisma/generated/zod]() |

Sources:
- [apps/webapp/app/[modelId]/graph/graph-types.ts:1-17]()
- [apps/webapp/app/api/graph/graph-schema.json:1-100]()

## Graph Generation Pipeline

Neuronpedia allows users to generate custom circuits for any prompt using a backend powered by RunPod.

### Generation Workflow

1.  **Tokenization**: The webapp calls `getGraphTokenize` to get input tokens and salient logits [apps/webapp/lib/utils/graph.ts:176-182]().
2.  **Request Validation**: The `graphGenerateSchemaClient` (Yup) validates parameters like `nodeThreshold` and `edgeThreshold` [apps/webapp/lib/utils/graph.ts:88-140]().
3.  **RunPod Execution**: The request is sent to a RunPod worker (e.g., `rp_handler.py`) which runs the `circuit-tracer` or `lm-saes-crm` backend [apps/graph/neuronpedia_graph/server.py:25-41]().
4.  **S3 Upload**: The generated JSON is uploaded to the `neuronpedia-attrib` bucket [apps/webapp/app/api/graph/generate/route.ts:24-25]().
5.  **Database Record**: Metadata is saved via Prisma to make the graph searchable [apps/webapp/app/api/graph/generate/route.ts:118-120]().

```mermaid
sequenceDiagram
    participant Web as Web App (GenerateGraphModal)
    participant API as Next.js API (/api/graph/generate)
    participant RP as RunPod Worker (Python)
    participant S3 as AWS S3 (neuronpedia-attrib)
    participant DB as Prisma (GraphMetadata)

    Web->>API: POST prompt + params
    API->>RP: Trigger attribution (forward-pass)
    RP->>RP: Compute Attribution Graph
    RP-->>API: Return Graph JSON
    API->>S3: Upload JSON (user-graphs/slug.json)
    API->>DB: Create GraphMetadata record
    API-->>Web: Return slug and S3 URL
```

Sources:
- [apps/webapp/app/[modelId]/graph/generate-graph-modal.tsx:154-173]()
- [apps/webapp/app/api/graph/generate/route.ts:177-210]()
- [apps/graph/neuronpedia_graph/server.py:192-208]()

## Visualization Components

### Link Graph (CLT)
The `LinkGraph` renders a multi-layer view using D3.js. It maps layers to the Y-axis and token positions to the X-axis [apps/webapp/app/[modelId]/graph/link-graph.tsx:44-47]().
- **Rendering**: Uses SVG for nodes and high-performance Canvas layers for links [apps/webapp/app/[modelId]/graph/link-graph.tsx:120-121]().
- **Interactivity**: Supports "Claude Mode" for specific model architectures and dynamic link coloring based on attribution weight [apps/webapp/app/[modelId]/graph/link-graph.tsx:142-161]().

### Subgraph & Force Simulation
The `Subgraph` component provides a "scratchpad" for circuit analysis.
- **Force Simulation**: Uses `d3-force` to position nodes. A custom `forceContainer` keeps nodes within the viewport [apps/webapp/app/[modelId]/graph/subgraph.tsx:44-71]().
- **Supernodes**: Users can group nodes into "Supernodes" to simplify complex circuits [apps/webapp/app/[modelId]/graph/subgraph.tsx:135-138]().
- **Scoring Worker**: Offloads heavy score calculations (replacement/completeness scores) to a Web Worker (`score.worker.ts`) to keep the UI responsive [apps/webapp/app/[modelId]/graph/subgraph.tsx:172-205]().

### Scoring Worker
The `computeGraphScoresInWorker` function communicates with `score.worker.ts` to calculate metrics that quantify how well the circuit explains the model's behavior [apps/webapp/app/[modelId]/graph/score-worker-client.ts:1-10]().
- **Replacement Score**: Measures the logit difference when the circuit is used instead of the full model.
- **Completeness Score**: Measures how much of the total attribution is captured by the current nodes.

Sources:
- [apps/webapp/app/[modelId]/graph/subgraph.tsx:207-215]()
- [apps/webapp/app/[modelId]/graph/score.worker.ts:1-20]()

## Data Validation and Upload

Neuronpedia includes a `GraphValidator` to ensure uploaded JSONs match the expected schema.
- **Schema Validation**: Uses `Ajv` with the `ATTRIBUTION_GRAPH_SCHEMA` [apps/webapp/app/api/graph/generate/route.ts:26-27]().
- **Size Limits**: Graph uploads are capped at 100MB [apps/webapp/app/[modelId]/graph/utils.ts:22]().
- **Cantor Pairing**: To handle layer/index mapping in older vs newer schemas, the system uses Cantor pairing functions [apps/webapp/app/[modelId]/graph/utils.ts:97-109]().

Sources:
- [apps/webapp/app/[modelId]/graph/utils.ts:1-22]()
- [apps/webapp/app/graph/validator/page.tsx:1-50]()

## Model Specific Implementation

The system handles multiple model architectures (Gemma, Qwen, Haiku) with specific logic for:
- **Layer Mapping**: Models like Haiku (Anthropic) have layers hidden or displayed differently [apps/webapp/app/[modelId]/graph/utils.ts:57-59]().
- **Feature ID Encoding**: Different schemas for mapping (layer, index) to a flat feature ID [apps/webapp/app/[modelId]/graph/utils.ts:111-127]().
- **Lorsa/QK Tracing**: Specific support for Qwen models using "Lorsa" (Low-Rank SAEs) and Query-Key tracing [apps/webapp/lib/utils/graph.ts:36-44]().

Sources:
- [apps/webapp/app/[modelId]/graph/utils.ts:26-47]()
- [apps/webapp/lib/utils/graph.ts:30-33]()

---

# Page: Search and Exploration

# Search and Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/inference/neuronpedia_inference/endpoints/util/similarity_matrix_pred.py](apps/inference/neuronpedia_inference/endpoints/util/similarity_matrix_pred.py)
- [apps/webapp/app/[modelId]/[layer]/[index]/feature-dashboard.tsx](apps/webapp/app/[modelId]/[layer]/[index]/feature-dashboard.tsx)
- [apps/webapp/app/[modelId]/[layer]/[index]/opengraph-image.tsx](apps/webapp/app/[modelId]/[layer]/[index]/opengraph-image.tsx)
- [apps/webapp/app/[modelId]/[layer]/[index]/page.tsx](apps/webapp/app/[modelId]/[layer]/[index]/page.tsx)
- [apps/webapp/app/[modelId]/[layer]/page-source.tsx](apps/webapp/app/[modelId]/[layer]/page-source.tsx)
- [apps/webapp/app/[modelId]/[layer]/page-sourceset.tsx](apps/webapp/app/[modelId]/[layer]/page-sourceset.tsx)
- [apps/webapp/app/[modelId]/[layer]/page.tsx](apps/webapp/app/[modelId]/[layer]/page.tsx)
- [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx](apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx)
- [apps/webapp/app/[modelId]/graph/modals/steer-modal/mini-dashboard-hover-card.tsx](apps/webapp/app/[modelId]/graph/modals/steer-modal/mini-dashboard-hover-card.tsx)
- [apps/webapp/app/[modelId]/page-release.tsx](apps/webapp/app/[modelId]/page-release.tsx)
- [apps/webapp/app/[modelId]/steer/page.tsx](apps/webapp/app/[modelId]/steer/page.tsx)
- [apps/webapp/app/api/activation/get/route.ts](apps/webapp/app/api/activation/get/route.ts)
- [apps/webapp/app/api/activation/new/route.tsx](apps/webapp/app/api/activation/new/route.tsx)
- [apps/webapp/app/api/explanation/search/route.tsx](apps/webapp/app/api/explanation/search/route.tsx)
- [apps/webapp/app/api/features/route.ts](apps/webapp/app/api/features/route.ts)
- [apps/webapp/app/api/model/head-metrics/list/route.ts](apps/webapp/app/api/model/head-metrics/list/route.ts)
- [apps/webapp/app/api/search-all/route.tsx](apps/webapp/app/api/search-all/route.tsx)
- [apps/webapp/app/api/search-topk-by-token/route.tsx](apps/webapp/app/api/search-topk-by-token/route.tsx)
- [apps/webapp/app/api/similarity-matrix-pred/route.tsx](apps/webapp/app/api/similarity-matrix-pred/route.tsx)
- [apps/webapp/app/api/sparsity/connected-neurons/route.ts](apps/webapp/app/api/sparsity/connected-neurons/route.ts)
- [apps/webapp/app/explorer/[id]/page.tsx](apps/webapp/app/explorer/[id]/page.tsx)
- [apps/webapp/app/explorer/[id]/problem-detail.tsx](apps/webapp/app/explorer/[id]/problem-detail.tsx)
- [apps/webapp/app/explorer/create-node-modal.tsx](apps/webapp/app/explorer/create-node-modal.tsx)
- [apps/webapp/app/explorer/draft-edit-sidebar.tsx](apps/webapp/app/explorer/draft-edit-sidebar.tsx)
- [apps/webapp/app/explorer/draft-node.tsx](apps/webapp/app/explorer/draft-node.tsx)
- [apps/webapp/app/explorer/explorer-graph.tsx](apps/webapp/app/explorer/explorer-graph.tsx)
- [apps/webapp/app/explorer/explorer-node.tsx](apps/webapp/app/explorer/explorer-node.tsx)
- [apps/webapp/app/explorer/explorer-shared.ts](apps/webapp/app/explorer/explorer-shared.ts)
- [apps/webapp/app/explorer/node-sidebar.tsx](apps/webapp/app/explorer/node-sidebar.tsx)
- [apps/webapp/app/explorer/page.tsx](apps/webapp/app/explorer/page.tsx)
- [apps/webapp/app/explorer/use-layout.ts](apps/webapp/app/explorer/use-layout.ts)
- [apps/webapp/app/headvis/page.tsx](apps/webapp/app/headvis/page.tsx)
- [apps/webapp/app/layout.tsx](apps/webapp/app/layout.tsx)
- [apps/webapp/app/page.tsx](apps/webapp/app/page.tsx)
- [apps/webapp/app/search-explanations/page.tsx](apps/webapp/app/search-explanations/page.tsx)
- [apps/webapp/components/activations-list.tsx](apps/webapp/components/activations-list.tsx)
- [apps/webapp/components/explanations-searcher.tsx](apps/webapp/components/explanations-searcher.tsx)
- [apps/webapp/components/feature-selector/feature-selector.tsx](apps/webapp/components/feature-selector/feature-selector.tsx)
- [apps/webapp/components/feature-selector/source-selector.tsx](apps/webapp/components/feature-selector/source-selector.tsx)
- [apps/webapp/components/feature-selector/sourceset-selector.tsx](apps/webapp/components/feature-selector/sourceset-selector.tsx)
- [apps/webapp/components/feature-stats.tsx](apps/webapp/components/feature-stats.tsx)
- [apps/webapp/components/media-modal.tsx](apps/webapp/components/media-modal.tsx)
- [apps/webapp/components/panes/connected-neurons-pane.tsx](apps/webapp/components/panes/connected-neurons-pane.tsx)
- [apps/webapp/components/panes/embeds-pane.tsx](apps/webapp/components/panes/embeds-pane.tsx)
- [apps/webapp/components/panes/search-inference-source-pane.tsx](apps/webapp/components/panes/search-inference-source-pane.tsx)
- [apps/webapp/components/panes/source-similarity-matrix-pane.tsx](apps/webapp/components/panes/source-similarity-matrix-pane.tsx)
- [apps/webapp/components/shadcn/tooltip.tsx](apps/webapp/components/shadcn/tooltip.tsx)
- [apps/webapp/components/similarity-matrix-modal.tsx](apps/webapp/components/similarity-matrix-modal.tsx)
- [apps/webapp/lib/db/model.ts](apps/webapp/lib/db/model.ts)
- [apps/webapp/lib/db/userCanAccess.ts](apps/webapp/lib/db/userCanAccess.ts)
- [apps/webapp/lib/problem-utils.ts](apps/webapp/lib/problem-utils.ts)
- [apps/webapp/public/swagger.json](apps/webapp/public/swagger.json)

</details>



This page describes the technical implementation and architecture of Neuronpedia's search and exploration features. These systems allow users to navigate high-dimensional feature spaces through token-based activation search, semantic explanation search, UMAP visualizations, and the Interpretability Explorer graph.

## Overview

Neuronpedia provides a multi-modal discovery layer for Sparse Autoencoder (SAE) features and neurons.

```mermaid
flowchart TB
    subgraph "Client (webapp)"
        FS["FeatureSelector Component"]
        IS["InferenceSearcher Component"]
        EG["ExplorerGraph (React Flow)"]
        FD["FeatureDashboard"]
    end

    subgraph "API Layer (Next.js Routes)"
        TS["/api/search-topk-by-token"]
        ES["/api/explanation/search"]
        SM["/api/similarity-matrix-pred"]
        CN["/api/sparsity/connected-neurons"]
    end

    subgraph "Backend Services"
        Inf["Inference Service (Python)"]
        DB[(PostgreSQL/Prisma)]
        VDB[(Vector Database/Embeddings)]
    end

    FS --> FD
    IS --> TS
    TS --> Inf
    ES --> VDB
    EG --> DB
    FD --> SM
    FD --> CN
    CN --> Inf
```

Sources: [apps/webapp/app/page.tsx:37-48](), [apps/webapp/app/[modelId]/[layer]/[index]/feature-dashboard.tsx:3-14](), [apps/webapp/app/explorer/explorer-graph.tsx:11-23]()

## Token-based Search (TopK-by-token)

The `InferenceSearcher` allows users to input arbitrary text and find which features activate most strongly on specific tokens.

### Implementation
The search flow is handled by `apps/webapp/app/api/search-topk-by-token/route.tsx`. It acts as a proxy to the Python Inference Service.
1. **Request**: Accepts `modelId`, `text`, `source`, and `densityThreshold`.
2. **Execution**: The inference service runs the model and SAEs over the text, returning a sparse matrix of activations.
3. **Processing**: The webapp filters these by the `densityThreshold` to find "rare" or "interpretable" features.

Sources: [apps/webapp/app/page.tsx:38-38](), [apps/webapp/app/api/search-topk-by-token/route.tsx:1-20]() (referenced)

## Semantic Explanation Search

Semantic search allows finding features using natural language descriptions (e.g., "features related to French grammar").

### Vector Embeddings
Explanations generated by the [Auto-Interpretation](#3.3) are embedded into a vector space.
- **Search Logic**: When a user queries, the text is embedded using the same model.
- **Similarity**: A cosine similarity search is performed against the `Explanation` table in the database.
- **Route**: `apps/webapp/app/api/explanation/search/route.tsx` handles scoped searches (e.g., within a specific layer).

Sources: [apps/webapp/app/api/explanation/search/route.tsx:20-184](), [apps/webapp/components/explanations-searcher.tsx:1-50]() (referenced)

## Feature Dashboard and Navigation

The `FeatureDashboard` is the primary exploration interface for an individual feature.

### Key Components
- **ActivationsList**: Displays "Top Activating" snippets where the feature fires. It supports different ranges and line-break toggles [apps/webapp/components/activations-list.tsx:15-56]().
- **FeatureStats**: Renders Plotly histograms for activation frequency and logit effects [apps/webapp/components/feature-stats.tsx:28-44]().
- **FeatureSelector**: A global navigation component allowing users to jump between models, layers, and indices [apps/webapp/components/feature-selector/feature-selector.tsx:88-148]().
- **SourceSelector**: Handles selection of specific SAE releases or "Attention Heads" [apps/webapp/components/feature-selector/source-selector.tsx:25-60]().

### Connected Neurons Pane
For specific models, this pane visualizes the "upstream" and "downstream" connections of a feature using trace data.
- **Data Flow**: Fetches data from `/api/sparsity/connected-neurons`.
- **Visualization**: Builds a graph of neurons, residual channels, and weights [apps/webapp/components/panes/connected-neurons-pane.tsx:106-165]().

Sources: [apps/webapp/app/[modelId]/[layer]/[index]/feature-dashboard.tsx:120-174](), [apps/webapp/components/activations-list.tsx:84-120](), [apps/webapp/components/panes/connected-neurons-pane.tsx:30-61]()

## Similarity Matrix and UMAP

### Similarity Matrix
The `SimilarityMatrixModal` provides a token-by-token heatmap showing how similar feature activation patterns are across a text snippet.
- **Route**: Calls `/api/similarity-matrix-pred` [apps/webapp/components/similarity-matrix-modal.tsx:123-132]().
- **Logic**: It computes the cosine similarity between the SAE latent vectors for every token pair in the input text.

### UMAP Visualization
Neuronpedia stores UMAP coordinates (`umap_x`, `umap_y`) and cluster IDs (`umap_cluster`) for features to allow 2D spatial exploration of the feature manifold. These are provided via the `initialNeuron` data in the dashboard.

Sources: [apps/webapp/components/similarity-matrix-modal.tsx:46-91](), [apps/webapp/app/[modelId]/[layer]/[index]/page.tsx:100-103]()

## Interpretability Explorer Graph

The Explorer is a specialized knowledge graph for the interpretability community, mapping papers, tools, and problems.

### Graph Architecture
It uses `@xyflow/react` (React Flow) to render a hierarchical layout of research entities.

```mermaid
classDiagram
    class ExplorerGraph {
        +nodes: Node[]
        +edges: Edge[]
        +onNodeClick()
        +getLayoutedElements()
    }
    class ProblemNode {
        +data: ProblemNodeData
        +nodeTypes: string[]
        +approvalState: string
    }
    ExplorerGraph --> ProblemNode : renders
    ExplorerGraph --> useLayout : calculates positions
```

### Technical Details
- **Layouting**: Uses a custom layout engine to calculate `LAYER_GAP` and `NODE_HEIGHT` for hierarchical display [apps/webapp/app/explorer/explorer-graph.tsx:37-37]().
- **Node Types**: Supports `topic`, `paper`, `tool`, `dataset`, `eval`, `replication`, and `model` [apps/webapp/app/explorer/explorer-node.tsx:11-78]().
- **State Management**: Uses `useNodesState` and `useEdgesState` from React Flow to manage graph interactivity [apps/webapp/app/explorer/explorer-graph.tsx:17-18]().
- **Filtering**: Supports expanding/collapsing nodes and filtering by descendant types [apps/webapp/app/explorer/explorer-graph.tsx:45-153]().

Sources: [apps/webapp/app/explorer/explorer-graph.tsx:1-39](), [apps/webapp/app/explorer/explorer-node.tsx:80-132](), [apps/webapp/app/explorer/explorer-shared.ts:1-35]() (referenced)

---

# Page: Auto-Interpretation

# Auto-Interpretation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/[modelId]/nla/nla-details-column.tsx](apps/webapp/app/[modelId]/nla/nla-details-column.tsx)
- [apps/webapp/app/[modelId]/nla/nla-explainer.tsx](apps/webapp/app/[modelId]/nla/nla-explainer.tsx)
- [apps/webapp/app/[modelId]/nla/nla-input-chat.tsx](apps/webapp/app/[modelId]/nla/nla-input-chat.tsx)
- [apps/webapp/app/[modelId]/nla/share-modal.tsx](apps/webapp/app/[modelId]/nla/share-modal.tsx)
- [apps/webapp/app/api/admin/import-file/route.ts](apps/webapp/app/api/admin/import-file/route.ts)
- [apps/webapp/app/api/admin/import/route.ts](apps/webapp/app/api/admin/import/route.ts)
- [apps/webapp/app/api/explanation/generate/route.tsx](apps/webapp/app/api/explanation/generate/route.tsx)
- [apps/webapp/app/api/explanation/new/route.tsx](apps/webapp/app/api/explanation/new/route.tsx)
- [apps/webapp/app/api/explanation/score/route.tsx](apps/webapp/app/api/explanation/score/route.tsx)
- [apps/webapp/app/api/list/new-with-features/route.tsx](apps/webapp/app/api/list/new-with-features/route.tsx)
- [apps/webapp/app/api/list/update/route.tsx](apps/webapp/app/api/list/update/route.tsx)
- [apps/webapp/app/api/nla/explain-saelens/route.ts](apps/webapp/app/api/nla/explain-saelens/route.ts)
- [apps/webapp/app/api/nla/sources/route.ts](apps/webapp/app/api/nla/sources/route.ts)
- [apps/webapp/app/api/user/api-key-update/route.tsx](apps/webapp/app/api/user/api-key-update/route.tsx)
- [apps/webapp/app/blog/posts/bunch-of-updates.mdx](apps/webapp/app/blog/posts/bunch-of-updates.mdx)
- [apps/webapp/app/feed.xml/route.tsx](apps/webapp/app/feed.xml/route.tsx)
- [apps/webapp/app/globals.css](apps/webapp/app/globals.css)
- [apps/webapp/components/activation-item-token-tooltip.tsx](apps/webapp/components/activation-item-token-tooltip.tsx)
- [apps/webapp/components/activation-item.tsx](apps/webapp/components/activation-item.tsx)
- [apps/webapp/components/edit-profile-form.tsx](apps/webapp/components/edit-profile-form.tsx)
- [apps/webapp/components/explanation-score-detail-dialog.tsx](apps/webapp/components/explanation-score-detail-dialog.tsx)
- [apps/webapp/components/panes/explanations-pane.tsx](apps/webapp/components/panes/explanations-pane.tsx)
- [apps/webapp/components/provider/graph-state-provider.tsx](apps/webapp/components/provider/graph-state-provider.tsx)
- [apps/webapp/components/provider/nla-provider.tsx](apps/webapp/components/provider/nla-provider.tsx)
- [apps/webapp/lib/db/import.ts](apps/webapp/lib/db/import.ts)
- [apps/webapp/lib/external/autointerp-explainer-acts.ts](apps/webapp/lib/external/autointerp-explainer-acts.ts)
- [apps/webapp/lib/external/autointerp-explainer-att.ts](apps/webapp/lib/external/autointerp-explainer-att.ts)
- [apps/webapp/lib/external/autointerp-explainer-logits.ts](apps/webapp/lib/external/autointerp-explainer-logits.ts)
- [apps/webapp/lib/external/autointerp-explainer.ts](apps/webapp/lib/external/autointerp-explainer.ts)
- [apps/webapp/lib/external/autointerp-scorer-nla.ts](apps/webapp/lib/external/autointerp-scorer-nla.ts)
- [apps/webapp/lib/external/autointerp-scorer-recall-json.ts](apps/webapp/lib/external/autointerp-scorer-recall-json.ts)
- [apps/webapp/lib/external/autointerp-scorer-recall.ts](apps/webapp/lib/external/autointerp-scorer-recall.ts)
- [apps/webapp/lib/nla-chat-template.ts](apps/webapp/lib/nla-chat-template.ts)
- [apps/webapp/lib/nla-constants.ts](apps/webapp/lib/nla-constants.ts)
- [apps/webapp/lib/utils/autointerp.ts](apps/webapp/lib/utils/autointerp.ts)
- [apps/webapp/lib/utils/nla.ts](apps/webapp/lib/utils/nla.ts)
- [apps/webapp/lib/utils/s3.ts](apps/webapp/lib/utils/s3.ts)
- [apps/webapp/lib/utils/saelens.ts](apps/webapp/lib/utils/saelens.ts)
- [apps/webapp/middleware.ts](apps/webapp/middleware.ts)

</details>



Auto-Interpretation is Neuronpedia's system for automatically generating human-readable explanations of neural network features using large language models (LLMs). The system analyzes the activation patterns of neurons, Sparse Autoencoder (SAE) features, or attention heads and produces natural language descriptions of their behavior.

## Overview and Architecture

The system supports multiple LLM providers and explanation methods. A key recent addition is the **Natural Language Autoencoder (NLA)**, which allows for real-time, interactive explanation and reconstruction of activations using a specialized architecture.

### System Architecture

```mermaid
flowchart TD
    User["User 👤"] --> WebUI["Web Interface"]
    WebUI --> ExplainAPI["/api/explanation/generate"]
    WebUI --> NLAExplainAPI["/api/nla/explain-saelens"]
    WebUI --> NLAChatAPI["/api/nla/completion"]
    
    subgraph "Standard Auto-Interp"
        ExplainAPI --> ExplainerLogic["Explainer Logic"]
        ExplainerLogic --> LLMProviders["LLM Providers (OAI, Anthropic, Gemini)"]
    end
    
    subgraph "NLA Service"
        NLAExplainAPI --> NLAServer["NLA Inference Server"]
        NLAChatAPI --> NLAServer
        NLAServer --> Verbalizer["Activation Verbalizer (AV)"]
        NLAServer --> Reconstructor["Activation Reconstructor (AR)"]
    end
    
    ExplainerLogic & NLAServer --> DB[("PostgreSQL (Prisma)")]
```

Sources: [apps/webapp/app/api/explanation/generate/route.tsx:1-33](), [apps/webapp/app/api/nla/explain-saelens/route.ts:1-50](), [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:22-154]()

## Standard Explanation Generation

Standard auto-interpretation feeds a feature's top activations to an LLM with instructions to find patterns.

### Supported Explainer Types

| Explainer Type | Implementation File | Description |
|----------------|---------------------|-------------|
| `oai_token-act-pair` | `autointerp-explainer.ts` | Classic token-activation pair analysis. |
| `oai_attention-head` | `autointerp-explainer-att.ts` | Specialized for attention head patterns. |
| `np_max_act_logits` | `autointerp-explainer-logits.ts` | Uses top positive logits to assist in finding patterns. |
| `eleuther_acts_top20`| `autointerp-explainer-eleuther.ts` | Integration with EleutherAI's Delphi model. |

Sources: [apps/webapp/app/api/explanation/generate/route.tsx:4-16](), [apps/webapp/lib/external/autointerp-explainer-logits.ts:10-34]()

### Logits-Assisted Explanation
The `np_max_act_logits` method uses a multi-step heuristic prompt to improve accuracy:
1. **Method 1**: Look for shared properties in `MAX_ACTIVATING_TOKENS`.
2. **Method 2**: Analyze `TOKENS_AFTER_MAX_ACTIVATING_TOKEN` for predictive patterns.
3. **Method 3**: Inspect `TOP_POSITIVE_LOGITS` for conceptual clusters.
4. **Method 4**: Describe the broad theme in `TOP_ACTIVATING_TEXTS`.

Sources: [apps/webapp/lib/external/autointerp-explainer-logits.ts:19-34]()

## Natural Language Autoencoder (NLA)

NLA is a more advanced, interactive interpretation framework. It consists of an **Activation Verbalizer (AV)** that turns activations into text explanations and an **Activation Reconstructor (AR)** that turns text back into activations.

### NLA Data Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant UI as "nla-explainer.tsx"
    participant Context as "nla-provider.tsx"
    participant API as "/api/nla/completion"
    participant Remote as "NLA Inference Server"

    UI->>Context: handleExplain()
    Context->>API: POST { messages, modelId, sourceId }
    API->>Remote: Stream Request
    Remote-->>API: SSE Stream (Partial Text)
    API-->>Context: EventSourceParserStream
    Context->>UI: Update partialMap (Streaming)
    Note over UI, Remote: AV generates description
    UI->>Context: handleApplySelection()
    Context->>Remote: Reconstruct(text)
    Remote-->>UI: Relative MSE / Reconstructed Acts
```

Sources: [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:156-200](), [apps/webapp/components/provider/nla-provider.tsx:250-350](), [apps/webapp/app/[modelId]/nla/nla-input-chat.tsx:40-120]()

### Key Components of the NLA UI
- **NLAExplainer**: Main container that manages model selection (e.g., Llama 3.3 70B, Gemma 3 27B) and layout [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:156-250]().
- **NLAInputChat**: Handles the interactive chat interface, supporting token-level selection and manual editing of assistant messages [apps/webapp/app/[modelId]/nla/nla-input-chat.tsx:40-150]().
- **NLADetailsColumn**: Renders the generated explanations, splitting them into Message-Level, Phrase-Level, and Token-Level paragraphs [apps/webapp/app/[modelId]/nla/nla-details-column.tsx:30-66]().
- **NLAProvider**: A React Context provider that encapsulates the chat state, streaming logic, and tokenizer formats (Qwen, Gemma3, Llama3) [apps/webapp/components/provider/nla-provider.tsx:45-185]().

### Scoring and Reconstruction
NLA features a unique scoring metric: **Relative MSE**. It measures how well the text explanation can reconstruct the original activation vector.
- **AV (Verbalizer)**: Maps $R^d \to \text{Text}$
- **AR (Reconstructor)**: Maps $\text{Text} \to R^d$
- **Metric**: Computed in `nla-utils.ts` via `computeRelativeMse` [apps/webapp/app/[modelId]/nla/nla-details-column.tsx:11-12]().

## Explanation Scoring

Neuronpedia provides automated scoring for standard explanations to validate their faithfulness.

| Scorer Type | Description |
|-------------|-------------|
| `recall_alt` | Tests if an LLM can identify activating tokens given only the explanation. |
| `eleuther_fuzz` | Fuzzy matching of explanation concepts against top activations. |
| `eleuther_recall` | Standard recall metric using the Delphi scoring pipeline. |

Sources: [apps/webapp/app/api/explanation/score/route.tsx:47-50](), [apps/webapp/components/panes/explanations-pane.tsx:70-76]()

## Administration and Data Import

Auto-interpretations are often generated in batch and imported via the admin API. The `importJsonlString` function handles the bulk insertion of `Neuron` (feature) metadata and associated `Explanation` records [apps/webapp/app/api/admin/import/route.ts:180-200]().

### Rate Limiting
To manage costs and prevent abuse of LLM APIs, the middleware enforces strict rate limits on interpretation endpoints:
- `/api/nla/explain`: 120 requests/hour.
- `/api/nla/completion`: 240 requests/hour (includes streaming + re-tokenize).
- `/api/explanation/generate`: 120 requests/hour.

Sources: [apps/webapp/middleware.ts:49-65]()

---

# Page: Model Steering

# Model Steering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/inference/neuronpedia_inference/runpod_serverless/src/completion_chat.py](apps/inference/neuronpedia_inference/runpod_serverless/src/completion_chat.py)
- [apps/webapp/app/[modelId]/[layer]/[index]/not-found.tsx](apps/webapp/app/[modelId]/[layer]/[index]/not-found.tsx)
- [apps/webapp/app/[modelId]/assistant-axis/assistant-axis-chat.tsx](apps/webapp/app/[modelId]/assistant-axis/assistant-axis-chat.tsx)
- [apps/webapp/app/[modelId]/assistant-axis/assistant-axis-steerer.tsx](apps/webapp/app/[modelId]/assistant-axis/assistant-axis-steerer.tsx)
- [apps/webapp/app/[modelId]/assistant-axis/assistant-axis-welcome-modal.tsx](apps/webapp/app/[modelId]/assistant-axis/assistant-axis-welcome-modal.tsx)
- [apps/webapp/app/[modelId]/assistant-axis/persona-chart.tsx](apps/webapp/app/[modelId]/assistant-axis/persona-chart.tsx)
- [apps/webapp/app/[modelId]/assistant-axis/shared.tsx](apps/webapp/app/[modelId]/assistant-axis/shared.tsx)
- [apps/webapp/app/[modelId]/graph/modals/steer-modal.tsx](apps/webapp/app/[modelId]/graph/modals/steer-modal.tsx)
- [apps/webapp/app/[modelId]/graph/modals/steer-modal/node-to-steer.tsx](apps/webapp/app/[modelId]/graph/modals/steer-modal/node-to-steer.tsx)
- [apps/webapp/app/[modelId]/graph/modals/steer-modal/token-tooltip.tsx](apps/webapp/app/[modelId]/graph/modals/steer-modal/token-tooltip.tsx)
- [apps/webapp/app/api/graph/tokenize/route.ts](apps/webapp/app/api/graph/tokenize/route.ts)
- [apps/webapp/app/api/model/head-attention/get/route.ts](apps/webapp/app/api/model/head-attention/get/route.ts)
- [apps/webapp/app/api/steer-chat/route.tsx](apps/webapp/app/api/steer-chat/route.tsx)
- [apps/webapp/app/api/steer-logits/route.ts](apps/webapp/app/api/steer-logits/route.ts)
- [apps/webapp/app/api/steer/presets/route.tsx](apps/webapp/app/api/steer/presets/route.tsx)
- [apps/webapp/app/api/steer/route.tsx](apps/webapp/app/api/steer/route.tsx)
- [apps/webapp/app/search-topk-by-token/page.tsx](apps/webapp/app/search-topk-by-token/page.tsx)
- [apps/webapp/app/search-topk-by-token/search-topk-by-token.tsx](apps/webapp/app/search-topk-by-token/search-topk-by-token.tsx)
- [apps/webapp/components/activation-single-form.tsx](apps/webapp/components/activation-single-form.tsx)
- [apps/webapp/components/feature-selector/model-selector.tsx](apps/webapp/components/feature-selector/model-selector.tsx)
- [apps/webapp/components/jlens/jlens-analysis-panel.tsx](apps/webapp/components/jlens/jlens-analysis-panel.tsx)
- [apps/webapp/components/jlens/jlens-chat-format.ts](apps/webapp/components/jlens/jlens-chat-format.ts)
- [apps/webapp/components/jlens/jlens-steer-panel.tsx](apps/webapp/components/jlens/jlens-steer-panel.tsx)
- [apps/webapp/components/jlens/jlens-token-popup.tsx](apps/webapp/components/jlens/jlens-token-popup.tsx)
- [apps/webapp/components/jlens/use-jlens-analysis.tsx](apps/webapp/components/jlens/use-jlens-analysis.tsx)
- [apps/webapp/components/panes/search-topk-by-token-pane.tsx](apps/webapp/components/panes/search-topk-by-token-pane.tsx)
- [apps/webapp/components/provider/global-provider.tsx](apps/webapp/components/provider/global-provider.tsx)
- [apps/webapp/components/steer/advanced-settings.tsx](apps/webapp/components/steer/advanced-settings.tsx)
- [apps/webapp/components/steer/completion.tsx](apps/webapp/components/steer/completion.tsx)
- [apps/webapp/components/steer/selected-feature.tsx](apps/webapp/components/steer/selected-feature.tsx)
- [apps/webapp/components/steer/steerer.tsx](apps/webapp/components/steer/steerer.tsx)
- [apps/webapp/lib/db/inference-host-source.ts](apps/webapp/lib/db/inference-host-source.ts)
- [apps/webapp/lib/env.ts](apps/webapp/lib/env.ts)
- [apps/webapp/lib/utils/activations.ts](apps/webapp/lib/utils/activations.ts)
- [apps/webapp/lib/utils/inference.ts](apps/webapp/lib/utils/inference.ts)
- [apps/webapp/lib/utils/steer.ts](apps/webapp/lib/utils/steer.ts)

</details>



Model Steering in Neuronpedia allows users to directly control the behavior of language models by modifying the activations of specific neurons or Sparse Autoencoder (SAE) features during the generation process. This functionality enables targeted manipulation of model outputs by "steering" them toward or away from concepts, styles, or behaviors represented by specific features.

## Overview

The steering system intervenes in the inference process, applying modifications to activation values based on user-defined parameters. Neuronpedia supports completion-based and chat-based steering, often rendering outputs side-by-side to allow comparison between baseline and steered model behavior.

```mermaid
flowchart TD
    User["User"] -->|"Selects features & inputs text"| UI["Steerer UI / SteerModal"]
    UI -->|"Sends steering request"| SteerAPI["/api/steer or /api/steer-chat"]
    SteerAPI -->|"Forward request"| InferenceService["lib/utils/inference.ts"]
    
    subgraph "Model Steering System"
        UI
        SteerAPI
        Presets["/api/steer/presets"]
        DB["PostgreSQL (Prisma)"]
    end
    
    InferenceService -->|"API Call"| InfServer["Inference Server (nnsight/vLLM)"]
    InfServer -->|"Normal run"| Model["Language Model"]
    InfServer -->|"Activation Addition/Ablation"| SteeredModel["Model + Feature Steering"]
    
    Model -->|"Text"| InfServer
    SteeredModel -->|"Modified Text"| InfServer
    
    InfServer -->|"Both outputs"| InferenceService
    InferenceService -->|"Results"| SteerAPI
    SteerAPI -->|"Save SteerOutput"| DB
    SteerAPI -->|"Return results"| UI
```

Sources: [apps/webapp/components/steer/steerer.tsx:47-149](), [apps/webapp/app/api/steer-chat/route.tsx:83-138](), [apps/webapp/lib/utils/inference.ts:226-298]()

## Steering Interfaces

### 1. Steerer UI
The primary interface for chat and completion steering. It includes feature selectors, model selectors, and advanced sampling settings.
- **Completion Mode**: Steers base models using raw text prompts via `steerCompletion` [apps/webapp/lib/utils/inference.ts:226-261]().
- **Chat Mode**: Steers instruct/chat models using conversation history via `steerCompletionChat` [apps/webapp/lib/utils/inference.ts:263-298]().

### 2. Graph-Integrated SteerModal
The `SteerModal` is integrated into the Attribution Graph (Circuit Tracer) view. It allows users to steer features directly from nodes in a discovered circuit.
- **Node Steering**: Users can select a node in the graph and apply steering/ablation [apps/webapp/app/[modelId]/graph/modals/steer-modal.tsx:51-148]().
- **Logit Visualization**: Returns `DEFAULT_LOGITS_BY_TOKEN` and `STEERED_LOGITS_BY_TOKEN` to visualize how steering changes the probability of the next token [apps/webapp/app/api/steer-logits/route.ts:157-170]().

### 3. Assistant Axis (Persona Monitoring)
A specialized feature for monitoring model personas. It uses the `Assistant Axis` to track how steered models deviate from baseline personas along specific dimensions (e.g., honesty, helpfulness).
- **Persona Chart**: Visualizes the deviation using `PersonaChart` [apps/webapp/app/[modelId]/assistant-axis/assistant-axis-chat.tsx:34-109]().
- **Projection Cap**: Often uses `NPSteerMethod.ProjectionCap` to ensure steering doesn't push activations into unnatural ranges [apps/webapp/lib/utils/steer.ts:38-38]().

Sources: [apps/webapp/app/[modelId]/graph/modals/steer-modal.tsx:51-148](), [apps/webapp/app/[modelId]/assistant-axis/assistant-axis-chat.tsx:39-109](), [apps/webapp/components/steer/steerer.tsx:1-118]()

## Steering Methods and Parameters

Neuronpedia supports multiple mathematical methods for applying steering vectors:

| Method (`NPSteerMethod`) | Description |
| :--- | :--- |
| `SimpleAdditive` | Directly adds the feature vector multiplied by a delta to the activations [apps/webapp/lib/utils/steer.ts:37-37](). |
| `ProjectionCap` | Projects activations onto the feature vector and caps them, useful for "clamping" personas [apps/webapp/lib/utils/steer.ts:38-38](). |
| `Ablation` | Zeroes out the specific feature activation [apps/webapp/app/api/steer-logits/route.ts:83-86](). |

### Key Parameters
- **Strength Multiplier**: A global scaling factor for all selected features [apps/webapp/lib/utils/steer.ts:18-19]().
- **Freeze Attention**: Prevents steering from modifying attention patterns, focusing only on residual stream modifications [apps/webapp/lib/utils/steer.ts:41-41]().
- **Frequency Penalty**: Used to prevent the model from getting stuck in repetitive loops when steered strongly [apps/webapp/lib/utils/steer.ts:30-32]().

Sources: [apps/webapp/lib/utils/steer.ts:1-43](), [apps/webapp/app/api/steer/route.tsx:150-175]()

## Technical Implementation

### Data Flow: Natural Language to Code Entity

The following diagram bridges the user's intent to the underlying code execution:

```mermaid
flowchart LR
    subgraph "Frontend (webapp)"
        UI["Steerer.tsx"] -->|"POST"| API["/api/steer-chat/route.tsx"]
        API -->|"lib/utils/inference.ts"| InfClient["steerCompletionChat()"]
    end

    subgraph "Inference Logic"
        InfClient -->|"RunPod Load Balancing"| RP["createRunpodLoadBalancingStreamingResponse"]
        RP -->|"HTTP POST"| External["Inference Server (Python)"]
    end

    subgraph "Backend Entities"
        External -->|"completion_chat.py"| PythonLogic["apply_steering_hooks()"]
        PythonLogic -->|"nnsight/transformer_lens"| ModelRun["Model Forward Pass"]
    end
```

Sources: [apps/webapp/lib/utils/inference.ts:191-224](), [apps/webapp/app/api/steer-chat/route.tsx:8-42](), [apps/inference/neuronpedia_inference/runpod_serverless/src/completion_chat.py:1-50]()

### Database Schema (Prisma)
Steering results are persisted in the `SteerOutput` table.

- **`SteerOutput`**: Stores `inputText`, `outputText`, and `outputTextChatTemplate` [apps/webapp/app/api/steer-chat/route.tsx:88-116]().
- **`SteerOutputToNeuron`**: A join table that records which specific features and strengths were used for a given output [apps/webapp/app/api/steer-chat/route.tsx:153-166]().
- **`capMonitorOutput`**: Specifically for the Assistant Axis, stores JSON metadata about persona deviations [apps/webapp/app/api/steer-chat/route.tsx:74-78]().

Sources: [apps/webapp/app/api/steer-chat/route.tsx:61-170](), [apps/webapp/app/api/steer/route.tsx:179-210]()

## Advanced Visualizations

### Jacobian Lens
The Jacobian Lens (`JLens`) visualization allows for fine-grained analysis of how steering a feature at one position affects the log-probabilities of tokens at subsequent positions.
- **Analysis Panel**: Uses `useJLensAnalysis` to calculate the influence of features on the logit space [apps/webapp/components/jlens/jlens-analysis-panel.tsx:1-50]().
- **Steer Panel**: Provides a UI to interactively ablate or boost features while observing the Jacobian impact [apps/webapp/components/jlens/jlens-steer-panel.tsx:1-40]().

### Search TopK by Token
Before steering, users often use the `SearchTopkByToken` tool to find which features are naturally active on a specific piece of text.
- **Function**: `searchClicked` calls `/api/search-topk-by-token` to retrieve features with the highest activations for a given prompt [apps/webapp/app/search-topk-by-token/search-topk-by-token.tsx:88-139]().

Sources: [apps/webapp/app/search-topk-by-token/search-topk-by-token.tsx:35-139](), [apps/webapp/components/jlens/jlens-analysis-panel.tsx:1-50]()

---

# Page: SAEBench and Evaluation

# SAEBench and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/[modelId]/gemmascope/tab-microscope.tsx](apps/webapp/app/[modelId]/gemmascope/tab-microscope.tsx)
- [apps/webapp/app/[modelId]/head/[layerNum]/[headIndex]/head-page-content.tsx](apps/webapp/app/[modelId]/head/[layerNum]/[headIndex]/head-page-content.tsx)
- [apps/webapp/app/[modelId]/head/[layerNum]/[headIndex]/page.tsx](apps/webapp/app/[modelId]/head/[layerNum]/[headIndex]/page.tsx)
- [apps/webapp/app/[modelId]/jlens/jlens-model-selector.tsx](apps/webapp/app/[modelId]/jlens/jlens-model-selector.tsx)
- [apps/webapp/app/[modelId]/page-model.tsx](apps/webapp/app/[modelId]/page-model.tsx)
- [apps/webapp/app/api/model/head-sequences/get/route.ts](apps/webapp/app/api/model/head-sequences/get/route.ts)
- [apps/webapp/app/sae-bench/evals-table-presets.ts](apps/webapp/app/sae-bench/evals-table-presets.ts)
- [apps/webapp/app/sae-bench/info/custom-toc.tsx](apps/webapp/app/sae-bench/info/custom-toc.tsx)
- [apps/webapp/app/sae-bench/info/markdown-data.ts](apps/webapp/app/sae-bench/info/markdown-data.ts)
- [apps/webapp/app/sae-bench/info/page.tsx](apps/webapp/app/sae-bench/info/page.tsx)
- [apps/webapp/app/sae-bench/page.tsx](apps/webapp/app/sae-bench/page.tsx)
- [apps/webapp/app/sae-bench/pca-baselines-data.ts](apps/webapp/app/sae-bench/pca-baselines-data.ts)
- [apps/webapp/components/head-activation-item.tsx](apps/webapp/components/head-activation-item.tsx)
- [apps/webapp/components/head-activations-list.tsx](apps/webapp/components/head-activations-list.tsx)
- [apps/webapp/components/panes/model-head-metrics-pane.tsx](apps/webapp/components/panes/model-head-metrics-pane.tsx)
- [apps/webapp/prisma/migrations/20260603003902_remove_seqlen_from_head/migration.sql](apps/webapp/prisma/migrations/20260603003902_remove_seqlen_from_head/migration.sql)
- [apps/webapp/public/saebench/plot_2x3_sae_bench_gemma-2-2b_scaling_width_series_layer_12.png](apps/webapp/public/saebench/plot_2x3_sae_bench_gemma-2-2b_scaling_width_series_layer_12.png)
- [apps/webapp/public/saebench/plot_2x4_sae_bench_gemma-2-2b_65k_architecture_series_layer_12.png](apps/webapp/public/saebench/plot_2x4_sae_bench_gemma-2-2b_65k_architecture_series_layer_12.png)
- [apps/webapp/public/saebench/pythia-1b-random.png](apps/webapp/public/saebench/pythia-1b-random.png)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/README.md](utils/neuronpedia-utils/neuronpedia_utils/headvis/README.md)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/compute-head-metrics.py](utils/neuronpedia-utils/neuronpedia_utils/headvis/compute-head-metrics.py)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/load-head-metrics.py](utils/neuronpedia-utils/neuronpedia_utils/headvis/load-head-metrics.py)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/load-head-sequences.py](utils/neuronpedia-utils/neuronpedia_utils/headvis/load-head-sequences.py)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/model_head_metrics.py](utils/neuronpedia-utils/neuronpedia_utils/headvis/model_head_metrics.py)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/model_head_sequence.py](utils/neuronpedia-utils/neuronpedia_utils/headvis/model_head_sequence.py)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/pyproject.toml](utils/neuronpedia-utils/neuronpedia_utils/headvis/pyproject.toml)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/run-all-head-metrics.py](utils/neuronpedia-utils/neuronpedia_utils/headvis/run-all-head-metrics.py)
- [utils/neuronpedia-utils/neuronpedia_utils/headvis/uv.lock](utils/neuronpedia-utils/neuronpedia_utils/headvis/uv.lock)

</details>



## Purpose and Scope

This document describes SAEBench, a comprehensive benchmark for evaluating Sparse Autoencoders (SAEs), and the **HeadVis** system for discovering and inspecting attention head patterns. While SAEBench focuses on the quantitative performance of sparse dictionaries, HeadVis provides a qualitative and metric-driven framework for understanding the internal attention mechanisms of the models those SAEs are applied to.

The page covers the benchmark architecture, available metrics, visualization tools, and the technical implementation of the HeadVis attention analysis pipeline.

## SAEBench Overview

SAEBench is a suite of 8 diverse sparse autoencoder (SAE) evaluations designed to assess different aspects of SAE quality, including both unsupervised metrics and downstream tasks. The benchmark addresses the challenge of measuring SAE quality by providing multiple metrics, as there is no single ideal measure for interpretability.

SAEBench allows users to compare 200+ SAEs across architectures such as **ReLU**, **TopK**, **JumpReLU**, **Gated**, and **Matryoshka** [apps/webapp/app/sae-bench/info/markdown-data.ts:36-44]().

### SAEBench UI Components

The web interface utilizes specialized components to render complex evaluation data:
- **EvalsTable**: Displays results in a tabular format with filtering by model, SAE class, width, and layer [apps/webapp/app/sae-bench/page.tsx:21-59]().
- **EvalsPlot**: Visualizes metrics using `plotly.js`, allowing users to map metrics to X/Y axes and group points by architecture or scale [apps/webapp/app/sae-bench/page.tsx:60-100]().

Sources: [apps/webapp/app/sae-bench/info/markdown-data.ts:3-16](), [apps/webapp/app/sae-bench/info/markdown-data.ts:96-102](), [apps/webapp/app/sae-bench/page.tsx:1-132]()

---

## HeadVis: Attention Head Evaluation

Neuronpedia implements **HeadVis**, based on research by Luger, Kamath et al. (Anthropic 2026), to discover and visualize important attention heads using specific metrics [apps/webapp/components/panes/model-head-metrics-pane.tsx:165-175]().

### Key Attention Metrics

Heads are evaluated using four primary metrics to identify their functional roles:
- **Induction Score**: Measures the ability to repeat previously seen patterns ([A][B] ... [A] -> [B]) [apps/webapp/components/panes/model-head-metrics-pane.tsx:143-149]().
- **Previous Token Score**: Measures concentration on the immediately preceding token position [apps/webapp/components/panes/model-head-metrics-pane.tsx:150-153]().
- **Pattern Entropy**: Measures the concentration of attention; low entropy indicates sharp, peaked attention [apps/webapp/components/panes/model-head-metrics-pane.tsx:154-157]().
- **Self-Attention Score**: Measures how much attention a head directs to the current token [apps/webapp/components/panes/model-head-metrics-pane.tsx:159-162]().

### Data Pipeline and Storage

The HeadVis system consists of a Python-based preprocessing pipeline and a React-based visualization frontend.

```mermaid
graph TD
    subgraph "Preprocessing (Python)"
        CHM["compute-head-metrics.py"] -- "Computes Scalars" --> MetricsJSON["scatter_data.json"]
        CHM -- "Samples Sequences" --> HeadJSON["L{layer}H{head}.json"]
        LHM["load-head-metrics.py"] -- "Upserts" --> DB[("PostgreSQL: ModelHeadMetrics")]
        LHS["load-head-sequences.py"] -- "Uploads" --> S3["S3: Head Sequences"]
    end

    subgraph "Web Application (Next.js)"
        WebApp["model-head-metrics-pane.tsx"] -- "Fetch Scalars" --> API_Metrics["/api/model/head-metrics/get"]
        WebApp -- "Fetch Sequences" --> API_Seqs["/api/model/head-sequences/get"]
        API_Metrics --> DB
        API_Seqs --> S3
        WebApp --> HeadVisUI["HeadVis Visualization"]
    end
```
Sources: [utils/neuronpedia-utils/neuronpedia_utils/headvis/compute-head-metrics.py:59-66](), [apps/webapp/app/[modelId]/page-model.tsx:26-44](), [apps/webapp/app/api/model/head-sequences/get/route.ts:1-50]()

---

## HeadVis Technical Implementation

### 1. Data Processing Pipeline
The core logic for computing attention metrics resides in `compute-head-metrics.py`. It uses a stratified sampling approach to capture sequences across different activation ranges.

- **Stratified Sampling**: The `HeadSampler` class uses `BucketSlot` to perform reservoir sampling for lower-activation sequences and deterministic Top-K sampling for high-activation sequences [utils/neuronpedia-utils/neuronpedia_utils/headvis/compute-head-metrics.py:201-218]().
- **Sparse Attention Storage**: To save space, attention patterns are stored in a sparse COO (Coordinate) format, keeping only the `topk_per_row` values above a `sparse_threshold` [utils/neuronpedia-utils/neuronpedia_utils/headvis/compute-head-metrics.py:103-110]().

### 2. Frontend Visualization
The `ModelHeadMetricsPane` provides a grid view of all heads in a model, shaded by their metric scores [apps/webapp/components/panes/model-head-metrics-pane.tsx:29-36]().

- **Head Selection**: Clicking a head in the grid triggers a detailed fetch of histograms (activation, Q-K distance) and top query/key tokens [apps/webapp/components/panes/model-head-metrics-pane.tsx:39-49]().
- **Sequence Rendering**: The `HeadActivationItem` component reconstructs the dense attention matrix from the sparse COO data to render the "heat map" on tokens [apps/webapp/components/head-activation-item.tsx:100-146]().

### 3. Interactive Inference
If a model has an inference host enabled, users can run "custom text" through a specific head to see real-time attention patterns [apps/webapp/components/head-activations-list.tsx:93-125]().

```mermaid
sequenceDiagram
    participant User
    participant UI as HeadActivationsList
    participant API as /api/model/head-attention/get
    participant Inf as Inference Service

    User->>UI: Enter text & Click Run
    UI->>API: POST {modelId, layer, headIndex, text}
    API->>Inf: Request Head Activations
    Inf-->>API: Return Attention Tensors
    API-->>UI: HeadSequenceData (Tokens + Sparse Attn)
    UI->>UI: Render HeadActivationItem
```
Sources: [apps/webapp/components/head-activations-list.tsx:103-125](), [apps/webapp/components/head-activation-item.tsx:16-25]()

---

## Summary of SAEBench Metrics

| Metric | Code Entity / Implementation | Purpose |
| :--- | :--- | :--- |
| **L0 Sparsity** | `l0` in `Eval` | Measures how many features fire on average. |
| **Feature Absorption** | `feature_absorption` | Detects if one feature incorrectly represents multiple concepts. |
| **TPP** | `tpp` | Targeted Probe Perturbation; measures disentanglement. |
| **SCR** | `scr` | Spurious Correlation Removal; evaluates debiasing capability. |
| **RAVEL** | `ravel` | Resolving Attribute-Value Entanglements. |
| **Auto-Interp** | `auto_interp` | LLM-generated explanations and scores. |

Sources: [apps/webapp/app/sae-bench/evals-table-presets.ts:4-132](), [apps/webapp/app/sae-bench/info/markdown-data.ts:59-83]()

## Key Files
- **Metrics Computation**: `utils/neuronpedia-utils/neuronpedia_utils/headvis/compute-head-metrics.py` [1-230]()
- **Head Metrics UI**: `apps/webapp/components/panes/model-head-metrics-pane.tsx` [1-200]()
- **Attention Rendering**: `apps/webapp/components/head-activation-item.tsx` [1-180]()
- **SAEBench Content**: `apps/webapp/app/sae-bench/info/markdown-data.ts` [1-100]()

Sources: [apps/webapp/app/[modelId]/head/[layerNum]/[headIndex]/page.tsx:42-59](), [apps/webapp/app/[modelId]/head/[layerNum]/[headIndex]/head-page-content.tsx:12-28]()

---

# Page: Developer Documentation

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



This documentation provides essential information for developers who want to contribute to or extend Neuronpedia. It covers development environment setup, coding standards, testing procedures, and an overview of the codebase architecture from a developer's perspective. For specific API details, see [API Reference](#4.1). For deployment instructions, see [Deployment](#4.3).

## Development Environment Overview

Neuronpedia is a monorepo consisting of a Next.js web application and several supporting services. The system relies on a PostgreSQL database with the `pgvector` extension for storing activations, explanations, and semantic embeddings.

### Core System Entity Mapping

The following diagram bridges the high-level system components to their primary code entry points and data storage entities.

```mermaid
graph TD
    subgraph "Web Layer"
        WebApp["webapp (Next.js)"]
        Nav["NavBarButtons\n[apps/webapp/components/nav/navbar-buttons.tsx]()"]
    end

    subgraph "Logic & Schema"
        Prisma["Prisma Client\n[apps/webapp/prisma/schema.prisma]()"]
        Zod["Zod Schemas\n[apps/webapp/prisma/generated/zod/index.ts]()"]
    end

    subgraph "Data Store"
        DB[("PostgreSQL\n(pgvector)")]
        UserT["User Table"]
        ModelT["Model Table"]
        SourceT["Source Table"]
    end
    
    WebApp --> Nav
    WebApp --> Prisma
    Prisma --> Zod
    Prisma --> DB
    DB --- UserT
    DB --- ModelT
    DB --- SourceT
```

Sources: [apps/webapp/prisma/schema.prisma:1-25](), [apps/webapp/components/nav/navbar-buttons.tsx:23-40](), [apps/webapp/prisma/generated/zod/index.ts:1-65]()

## Repository Structure

Neuronpedia uses a standard monorepo structure where the web application acts as the primary orchestrator.

```mermaid
graph TD
    repo["neuronpedia (root)"]
    apps["apps/"]
    
    repo --> apps
    repo --> Makefile["Makefile (Root orchestrator)"]
    repo --> README["README.md (Setup Guide)"]
    
    apps --> webapp["webapp/ (Next.js frontend + API)"]
    apps --> inference["inference/ (Model activations & steering)"]
    apps --> autointerp["autointerp/ (LLM-based explanations)"]
    
    webapp --> prisma["prisma/ (Schema & Migrations)"]
    webapp --> components["components/ (React UI)"]
    webapp --> app["app/ (Next.js App Router)"]
```

Sources: [README.md:36-42](), [apps/webapp/package.json:1-10]()

## Development Setup

### Prerequisites

- **Node.js**: Version 18+ (managed via `nvm` recommended)
- **Docker**: For running the database and production-like environments
- **Make**: Used for standardizing commands across the repository

### Local Development Commands

The `webapp` is the central hub for development. It uses `prisma` for database management and `next` for the frontend.

| Task | Command | File Reference |
|---------|---------------|-------------|
| Install Dependencies | `make webapp-localhost-install` | [README.md:114-119]() |
| Run Dev Server | `npm run dev:localhost` | [apps/webapp/package.json:7]() |
| Generate DB Client | `npx prisma generate` | [apps/webapp/package.json:6]() |
| Push DB Schema | `npx prisma db push` | [apps/webapp/package.json:17]() |
| Run Unit Tests | `npm run test:vitest` | [apps/webapp/package.json:25]() |
| Run E2E Tests | `npm run test:playwright` | [apps/webapp/package.json:26]() |

Sources: [apps/webapp/package.json:5-32](), [README.md:82-89]()

## Service Architecture for Developers

### Database Schema Entity Mapping

Developers interacting with the data layer should refer to the `Prisma` schema. The system uses specific models to represent the mechanistic interpretability domain.

```mermaid
classDiagram
    class User {
        String name
        Boolean admin
        secrets UserSecret[]
    }
    class Model {
        String id
        String displayName
        layers Int
    }
    class Source {
        String id
        String modelId
        String hfRepoId
    }
    class Neuron {
        String modelId
        Int layer
        Int index
        vector Float[]
    }
    User "1" -- "*" Source : creates
    Model "1" -- "*" Source : has
    Source "1" -- "*" Neuron : contains
```

Sources: [apps/webapp/prisma/schema.prisma:81-143](), [apps/webapp/prisma/schema.prisma:248-268](), [apps/webapp/prisma/schema.prisma:315-343]()

### Webapp Architecture

The web application handles both the user interface and the primary API gateway. It utilizes:
- **Next.js App Router**: For page routing and server actions.
- **Tailwind CSS**: For styling, with custom plugins for animations and typography.
- **Radix UI**: For accessible primitive components.
- **Zod**: For runtime type validation and schema synchronization with Prisma.

Sources: [apps/webapp/package.json:37-155](), [apps/webapp/prisma/schema.prisma:7-13]()

## Development Workflow

### Code Quality and Standards
- **Linting**: Handled by `eslint` and `typescript-eslint`.
- **Formatting**: Enforced via `prettier` with plugins for Tailwind and import organization.
- **AI-Assisted Coding**: The repository includes `.cursorrules` to support AI agent development workflows.

Sources: [apps/webapp/package.json:28-31](), [CONTRIBUTING.md:34-38]()

### Testing
Neuronpedia maintains high reliability through a tiered testing strategy:
- **Unit/Component Tests**: Using `Vitest` and `React Testing Library`.
- **End-to-End (E2E) Tests**: Using `Playwright` to verify critical user journeys (e.g., Gemma Scope exploration).
- **Integration Tests**: Verification of API communication between the webapp and inference services.

For details, see [Testing](#4.2).

Sources: [apps/webapp/package.json:25-27](), [apps/webapp/tests-playwright/production/gemmascope.test.ts:1-7]()

## References

For more detailed information, refer to the following child documentation pages:

- [API Reference](#4.1) — Detailed API documentation for webapp, inference, and autointerp services.
- [Testing](#4.2) — Complete guide to Vitest and Playwright testing suites.
- [Deployment](#4.3) — Docker, Kubernetes, and data pipeline configurations.
- [Contributing Guide](#4.4) — Guidelines for PRs, code style, and monorepo structure.

Sources: [README.md:45](), [CONTRIBUTING.md:1-42]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx](apps/webapp/app/[modelId]/gemmascope-2/tab-main.tsx)
- [apps/webapp/app/api/explanation/search/route.tsx](apps/webapp/app/api/explanation/search/route.tsx)
- [apps/webapp/app/api/vector/get/route.tsx](apps/webapp/app/api/vector/get/route.tsx)
- [apps/webapp/app/page.tsx](apps/webapp/app/page.tsx)
- [apps/webapp/app/search-explanations/page.tsx](apps/webapp/app/search-explanations/page.tsx)
- [apps/webapp/components/explanations-searcher.tsx](apps/webapp/components/explanations-searcher.tsx)
- [apps/webapp/components/feature-selector/sourceset-selector.tsx](apps/webapp/components/feature-selector/sourceset-selector.tsx)
- [apps/webapp/lib/db/activation.ts](apps/webapp/lib/db/activation.ts)
- [apps/webapp/lib/db/neuron.ts](apps/webapp/lib/db/neuron.ts)
- [apps/webapp/public/swagger.json](apps/webapp/public/swagger.json)
- [packages/python/neuronpedia-inference-client/README.md](packages/python/neuronpedia-inference-client/README.md)
- [packages/python/neuronpedia-inference-client/neuronpedia_inference_client/__init__.py](packages/python/neuronpedia-inference-client/neuronpedia_inference_client/__init__.py)
- [packages/python/neuronpedia-inference-client/neuronpedia_inference_client/api_client.py](packages/python/neuronpedia-inference-client/neuronpedia_inference_client/api_client.py)
- [packages/python/neuronpedia-inference-client/neuronpedia_inference_client/configuration.py](packages/python/neuronpedia-inference-client/neuronpedia_inference_client/configuration.py)
- [packages/python/neuronpedia-inference-client/neuronpedia_inference_client/models/__init__.py](packages/python/neuronpedia-inference-client/neuronpedia_inference_client/models/__init__.py)
- [packages/python/neuronpedia-inference-client/pyproject.toml](packages/python/neuronpedia-inference-client/pyproject.toml)
- [packages/python/neuronpedia-inference-client/setup.py](packages/python/neuronpedia-inference-client/setup.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/examples/llama_3.3_70b_instruct.ipynb](packages/python/neuronpedia-webapp-client/neuronpedia/examples/llama_3.3_70b_instruct.ipynb)
- [packages/python/neuronpedia-webapp-client/neuronpedia/examples/upload_features.ipynb](packages/python/neuronpedia-webapp-client/neuronpedia/examples/upload_features.ipynb)
- [packages/python/neuronpedia-webapp-client/neuronpedia/np_feature.py](packages/python/neuronpedia-webapp-client/neuronpedia/np_feature.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/requests/activation_request.py](packages/python/neuronpedia-webapp-client/neuronpedia/requests/activation_request.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py](packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/requests/feature_request.py](packages/python/neuronpedia-webapp-client/neuronpedia/requests/feature_request.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/requests/graph_request.py](packages/python/neuronpedia-webapp-client/neuronpedia/requests/graph_request.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/requests/model_request.py](packages/python/neuronpedia-webapp-client/neuronpedia/requests/model_request.py)
- [packages/python/neuronpedia-webapp-client/neuronpedia/requests/source_set_request.py](packages/python/neuronpedia-webapp-client/neuronpedia/requests/source_set_request.py)
- [packages/python/neuronpedia-webapp-client/pyproject.toml](packages/python/neuronpedia-webapp-client/pyproject.toml)
- [packages/typescript/neuronpedia-inference-client/.openapi-generator/FILES](packages/typescript/neuronpedia-inference-client/.openapi-generator/FILES)
- [packages/typescript/neuronpedia-inference-client/README.md](packages/typescript/neuronpedia-inference-client/README.md)
- [packages/typescript/neuronpedia-inference-client/package.json](packages/typescript/neuronpedia-inference-client/package.json)
- [packages/typescript/neuronpedia-inference-client/src/apis/DefaultApi.ts](packages/typescript/neuronpedia-inference-client/src/apis/DefaultApi.ts)
- [packages/typescript/neuronpedia-inference-client/src/models/ActivationSourcePost200Response.ts](packages/typescript/neuronpedia-inference-client/src/models/ActivationSourcePost200Response.ts)
- [packages/typescript/neuronpedia-inference-client/src/models/ActivationSourcePost200ResponseResultsInner.ts](packages/typescript/neuronpedia-inference-client/src/models/ActivationSourcePost200ResponseResultsInner.ts)
- [packages/typescript/neuronpedia-inference-client/src/models/UtilSaeVectorPost200Response.ts](packages/typescript/neuronpedia-inference-client/src/models/UtilSaeVectorPost200Response.ts)
- [schemas/openapi/inference/paths/activation/source.yaml](schemas/openapi/inference/paths/activation/source.yaml)
- [schemas/openapi/inference/paths/util/sae-vector.yaml](schemas/openapi/inference/paths/util/sae-vector.yaml)

</details>



This document provides a comprehensive reference for the Neuronpedia API ecosystem, which enables programmatic interaction with the platform's features. The APIs are divided into two main services:

1.  **Inference Service API** - For direct interaction with AI models and Sparse Autoencoders (SAEs) for activations and steering.
2.  **Web Application API** - For accessing platform features, explanations, searches, and data management.

## API Architecture Overview

Neuronpedia uses an OpenAPI-driven workflow to ensure consistency across services. The Inference service provides a schema that is used to generate TypeScript and Python clients.

```mermaid
graph TD
    subgraph "Client Space"
        PY_CLIENT["Python Client (neuronpedia-webapp-client)"]
        TS_CLIENT["TypeScript Client (neuronpedia-inference-client)"]
    end

    subgraph "Service Space"
        WEBAPP["Web Application (Next.js)"]
        INF_SRV["Inference Service (FastAPI/Python)"]
        DB[("PostgreSQL (Prisma)")]
    end

    PY_CLIENT -- "HTTPS /api" --> WEBAPP
    TS_CLIENT -- "HTTPS /v1" --> INF_SRV
    WEBAPP -- "Internal API Calls" --> INF_SRV
    WEBAPP -- "prisma.neuron" --> DB
```

Sources: [packages/python/neuronpedia-webapp-client/pyproject.toml:1-6](), [packages/typescript/neuronpedia-inference-client/package.json:1-4](), [apps/webapp/lib/db/neuron.ts:1-2]()

## Authentication and Rate Limiting

### Authentication
The Web Application API supports both session-based authentication for browser users and API key authentication via the `X-Api-Key` header for programmatic access [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:99-99]().

### Rate Limiting
Neuronpedia implements rate limiting to ensure fair usage. Key limits include:
*   **Activations (`/api/activation/new`)**: 1,000 per 60 min.
*   **Explanation Search**: 200 per 60 min.
*   **Steering**: 300 per 60 min.

## Web Application API

The Web Application API handles high-level data management, search, and user-created content like custom steering vectors.

### Vector Management
The platform allows users to retrieve and create custom steering vectors.

*   **POST `/api/vector/get`**: Returns details for a specific vector by `modelId`, `source`, and `index` [apps/webapp/app/api/vector/get/route.tsx:15-71]().
*   **Implementation**: It first attempts to fetch from the database using `getVectorFromDb` [apps/webapp/app/api/vector/get/route.tsx:75-75](). If not found, it attempts to fetch a temporary vector from the inference instance [apps/webapp/app/api/vector/get/route.tsx:78-78]().

### Feature and Explanation Search
*   **POST `/api/explanation/search`**: Searches for feature explanations using semantic search or keyword filters [apps/webapp/components/explanations-searcher.tsx:153-164]().
*   **Implementation**: Uses the `ExplorationSearchState` to manage UI loading states while fetching from the backend [apps/webapp/components/explanations-searcher.tsx:30-35]().

Sources: [apps/webapp/app/api/vector/get/route.tsx:73-95](), [apps/webapp/lib/db/neuron.ts:87-109](), [apps/webapp/components/explanations-searcher.tsx:79-112]()

## Python Client (neuronpedia-webapp-client)

The Python client provides a high-level wrapper around the Web Application API, simplifying tasks like uploading SAE features or fetching activations.

### Base Request Handling
All requests inherit from `NPRequest`, which manages the `BASE_URL` (defaulting to `https://neuronpedia.org/api`) and API key validation [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:34-50]().

### Key Request Classes

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `ActivationRequest` | Fetching/Uploading activations | `compute_activation_for_text`, `upload_batch` |
| `GraphRequest` | Managing circuit graphs | `upload`, `generate`, `list_owned` |
| `ModelRequest` | Model metadata | `new`, `get` |
| `SourceSetRequest` | SAE collection management | `new`, `get` |

### Example: Computing Activations
```python
from neuronpedia.requests.activation_request import ActivationRequest

# Compute activations for a specific feature
activation = ActivationRequest().compute_activation_for_text(
    model_id="llama3.3-70b-it", 
    source="50-resid-post-gf", 
    index="7336", 
    text="I like to eat rice."
)
```
Sources: [packages/python/neuronpedia-webapp-client/neuronpedia/requests/activation_request.py:28-50](), [packages/python/neuronpedia-webapp-client/neuronpedia/examples/llama_3.3_70b_instruct.ipynb:109-117]()

### Example: Circuit Graph Upload
The `GraphRequest` class handles the multi-step process of getting a signed S3 URL, uploading the gzipped JSON, and persisting the metadata to the Neuronpedia database [packages/python/neuronpedia-webapp-client/neuronpedia/requests/graph_request.py:21-111]().

```mermaid
sequenceDiagram
    participant Client as GraphRequest.upload()
    participant API as Neuronpedia API
    participant S3 as Storage (S3)

    Client->>API: POST /api/graph/signed-put
    API-->>Client: Return signed URL & putRequestId
    Client->>S3: PUT (gzipped JSON)
    S3-->>Client: 200 OK
    Client->>API: POST /api/graph/save-to-db (putRequestId)
    API-->>Client: Final Graph Metadata
```
Sources: [packages/python/neuronpedia-webapp-client/neuronpedia/requests/graph_request.py:69-103]()

## Inference Service API (OpenAPI)

The Inference service provides low-level access to model internals. The TypeScript client `neuronpedia-inference-client` is generated directly from this schema.

### Key Models and Responses
*   **`ActivationSourcePost200Response`**: Contains the results of searching an entire SAE for top features given a prompt [packages/typescript/neuronpedia-inference-client/src/models/ActivationSourcePost200Response.ts:15-25]().
*   **`UtilSaeVectorPost200Response`**: Returns the raw weight vector for a specific SAE feature [packages/typescript/neuronpedia-inference-client/src/models/UtilSaeVectorPost200Response.ts:15-25]().

Sources: [packages/typescript/neuronpedia-inference-client/package.json:1-11](), [schemas/openapi/inference/paths/activation/source.yaml:1-10](), [schemas/openapi/inference/paths/util/sae-vector.yaml:1-10]()

## API Error Handling

The Python client uses specific exception classes to handle common API failures:

| Exception | Cause |
| :--- | :--- |
| `NPKeyMissingError` | No API key provided in environment or constructor [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:10-13]() |
| `NPUnauthorizedError` | API returned 401 (Invalid Key) [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:16-19]() |
| `NPRateLimitError` | API returned 429 (Too many requests) [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:22-25]() |
| `NPInvalidResponseError` | API returned malformed JSON [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:28-31]() |

Sources: [packages/python/neuronpedia-webapp-client/neuronpedia/requests/base_request.py:112-147]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/inference/tests/conftest.py](apps/inference/tests/conftest.py)
- [apps/inference/tests/integration/test_activation_all.py](apps/inference/tests/integration/test_activation_all.py)
- [apps/inference/tests/integration/test_activation_single.py](apps/inference/tests/integration/test_activation_single.py)
- [apps/inference/tests/integration/test_activation_topk_by_token.py](apps/inference/tests/integration/test_activation_topk_by_token.py)
- [apps/inference/tests/integration/test_completion.py](apps/inference/tests/integration/test_completion.py)
- [apps/inference/tests/integration/test_completion_chat.py](apps/inference/tests/integration/test_completion_chat.py)
- [apps/inference/tests/integration/test_initialize.py](apps/inference/tests/integration/test_initialize.py)
- [apps/inference/tests/integration/test_sae_topk_by_decoder_cossim.py](apps/inference/tests/integration/test_sae_topk_by_decoder_cossim.py)
- [apps/inference/tests/integration/test_sae_vector.py](apps/inference/tests/integration/test_sae_vector.py)
- [apps/inference/tests/test_data/sae_vector_integration_test_data.json](apps/inference/tests/test_data/sae_vector_integration_test_data.json)
- [apps/webapp/lib/utils/__tests__/list.test.ts](apps/webapp/lib/utils/__tests__/list.test.ts)
- [apps/webapp/lib/utils/__tests__/steer.test.ts](apps/webapp/lib/utils/__tests__/steer.test.ts)
- [apps/webapp/lib/utils/__tests__/ui.test.ts](apps/webapp/lib/utils/__tests__/ui.test.ts)
- [apps/webapp/playwright.config.ts](apps/webapp/playwright.config.ts)
- [apps/webapp/public/rate-limited.html](apps/webapp/public/rate-limited.html)
- [apps/webapp/tests-playwright/local/home.spec.ts](apps/webapp/tests-playwright/local/home.spec.ts)
- [apps/webapp/tests-playwright/local/sae-bench.spec.ts](apps/webapp/tests-playwright/local/sae-bench.spec.ts)
- [apps/webapp/tests-playwright/production/activation.test.ts](apps/webapp/tests-playwright/production/activation.test.ts)
- [apps/webapp/tests-playwright/production/docs.test.ts](apps/webapp/tests-playwright/production/docs.test.ts)
- [apps/webapp/tests-playwright/production/homepage.test.ts](apps/webapp/tests-playwright/production/homepage.test.ts)
- [apps/webapp/tests-playwright/production/search.test.ts](apps/webapp/tests-playwright/production/search.test.ts)
- [apps/webapp/tests-playwright/production/steer.test.ts](apps/webapp/tests-playwright/production/steer.test.ts)

</details>



This documentation explains the testing infrastructure and methodologies used in Neuronpedia. It covers the testing approaches for both backend Python services (specifically the inference service) and the frontend web application.

## Testing Architecture Overview

Neuronpedia implements a multi-layered testing strategy that covers various components of the system, bridging the gap between isolated logic and end-to-end user workflows.

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        direction TB
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        E2ETests["End-to-End Tests"]
        
        subgraph "apps/inference/tests" 
            PyTest["Pytest Framework"]
            PyTest --> UnitTests
            PyTest --> IntegrationTests
            IntegrationTests --> "FastAPI TestClient"
        end
        
        subgraph "apps/webapp/tests-playwright"
            Playwright["Playwright Framework"]
            Playwright --> E2ETests
            E2ETests --> "Production Environment"
            E2ETests --> "Local Environment"
        end
    end
```

Sources: [apps/inference/tests/conftest.py:6-14](), [apps/webapp/tests-playwright/production/homepage.test.ts:1-6]()

## Inference Service Testing

The inference service uses `pytest` for integration and unit tests. The testing framework is designed to work with the FastAPI application and supports asynchronous initialization of heavy assets like Large Language Models (LLMs) and Sparse Autoencoders (SAEs).

### Test Configuration and Fixtures

The test configuration is centralized in `apps/inference/tests/conftest.py`. It defines session-scoped fixtures to avoid the overhead of reloading models for every test case.

```mermaid
flowchart TD
    subgraph "Inference Test Lifecycle"
        conftest["conftest.py"]
        
        conftest --> initialize_models["initialize_models() fixture"]
        initialize_models --> env["Set os.environ (MODEL_ID, DEVICE=cpu)"]
        env --> init_call["server.initialize()"]
        init_call --> Model["Model.get_instance()"]
        init_call --> SAEManager["SAEManager.get_instance()"]
        
        conftest --> client["client() fixture"]
        client --> TestClient["FastAPI TestClient(app)"]
    end
```

The `initialize_models` fixture sets environment variables to use `gpt2-small` on the `cpu` and limits the loaded SAEs to a single specific source (`7-res-jb`) to minimize memory usage during testing [apps/inference/tests/conftest.py:35-60]().

Sources: [apps/inference/tests/conftest.py:35-83](), [apps/inference/tests/integration/test_initialize.py:1-31]()

### Integration Tests

Integration tests verify the full request-response cycle of the inference API, including tensor operations and steering logic.

| Test File | Purpose | Key Validations |
| :--- | :--- | :--- |
| `test_activation_all.py` | Validates `/v1/activation/all` | Checks activation values against known benchmarks for `gpt2-small` [apps/inference/tests/integration/test_activation_all.py:23-50](). |
| `test_completion.py` | Validates `/v1/steer/completion` | Verifies that additive and orthogonal steering methods produce different outputs from the default [apps/inference/tests/integration/test_completion.py:38-95](). |
| `test_sae_vector.py` | Validates `/v1/util/sae-vector` | Compares retrieved SAE decoder vectors against stored JSON test data [apps/inference/tests/integration/test_sae_vector.py:26-75](). |
| `test_activation_topk_by_token.py` | Validates `/v1/activation/topk-by-token` | Ensures the top $K$ features are correctly identified for specific tokens like "Hello" [apps/inference/tests/integration/test_activation_topk_by_token.py:25-61](). |

#### Data Flow: Steered Completion Test
When testing steered completion, the `TestClient` sends a `SteerCompletionRequest` containing features or vectors to the `/v1/steer/completion` endpoint [apps/inference/tests/integration/test_completion.py:42-65](). The test asserts that the `NPSteerType.STEERED` output differs from the `NPSteerType.DEFAULT` output and matches expected text strings [apps/inference/tests/integration/test_completion.py:86-93]().

Sources: [apps/inference/tests/integration/test_completion.py:38-154](), [apps/inference/tests/integration/test_activation_all.py:23-135](), [apps/inference/tests/integration/test_sae_vector.py:26-94]()

## Web Application Testing

The webapp uses **Playwright** for end-to-end (E2E) testing. These tests are divided into `production` tests (run against the live site) and `local` tests.

### Playwright Test Categories

1.  **Production Sanity Checks**: Ensure major pages (Home, Docs, Search, Steer) are reachable and have correct metadata [apps/webapp/tests-playwright/production/homepage.test.ts:3-6]().
2.  **Navigation & Link Verification**: Validates that external links (e.g., MIT Technology Review, Google Deepmind) and internal routing (e.g., "Getting Started" to docs) work correctly [apps/webapp/tests-playwright/production/homepage.test.ts:63-94]().
3.  **Documentation Integrity**: Specifically checks that the `docs.neuronpedia.org` site contains valid links to SAE explainer papers and example feature pages [apps/webapp/tests-playwright/production/docs.test.ts:30-55]().
4.  **Local Functional Tests**: Focused on specific UI logic like `sae-bench` interactions or basic home page clicks [apps/webapp/tests-playwright/local/home.spec.ts:3-7]().

### Test Utility associations

| UI Element / Workflow | Test File | Playwright Selector Example |
| :--- | :--- | :--- |
| API Documentation Link | `homepage.test.ts` | `page.getByRole('link', { name: 'API' })` [apps/webapp/tests-playwright/production/homepage.test.ts:12]() |
| Steer Page Navigation | `homepage.test.ts` | `page.getByRole('link', { name: 'Steer' })` [apps/webapp/tests-playwright/production/homepage.test.ts:38]() |
| External Paper Links | `docs.test.ts` | `page.getByText('Here is an explainer on SAEs')` [apps/webapp/tests-playwright/production/docs.test.ts:40]() |

Sources: [apps/webapp/tests-playwright/production/homepage.test.ts:1-220](), [apps/webapp/tests-playwright/production/docs.test.ts:1-134](), [apps/webapp/tests-playwright/local/home.spec.ts:1-8]()

## Unit Testing

While integration tests cover the API, unit tests in the webapp target utility functions and logic within the `lib/` directory.

-   **List Utilities**: Tests for list manipulation and metadata handling in `apps/webapp/lib/utils/__tests__/list.test.ts`.
-   **Steering Logic**: Validates frontend-side steering parameter calculations in `apps/webapp/lib/utils/__tests__/steer.test.ts`.
-   **UI Helpers**: Unit tests for formatting and UI-state logic in `apps/webapp/lib/utils/__tests__/ui.test.ts`.

## Test Data Management

Neuronpedia uses a combination of hardcoded constants and external JSON files for ground-truth validation.

-   **Constants**: `apps/inference/tests/conftest.py` defines `TEST_PROMPT`, `MODEL_ID`, and `ABS_TOLERANCE` (set to `0.1`) to account for floating-point variances across different hardware [apps/inference/tests/conftest.py:18-23]().
-   **JSON Benchmarks**: The file `apps/inference/tests/test_data/sae_vector_integration_test_data.json` stores high-dimensional vectors (e.g., `expected_feature_vector_index_5`) used to verify that SAE decoder weights are loaded correctly [apps/inference/tests/integration/test_sae_vector.py:65-75]().

Sources: [apps/inference/tests/conftest.py:17-32](), [apps/inference/tests/integration/test_sae_vector.py:65-75]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.inference.gpt2-small.res-jb](.env.inference.gpt2-small.res-jb)
- [.nocustomca](.nocustomca)
- [Makefile](Makefile)
- [apps/autointerp/.dockerignore](apps/autointerp/.dockerignore)
- [apps/inference/Dockerfile](apps/inference/Dockerfile)
- [apps/inference/k8s/README.md](apps/inference/k8s/README.md)
- [apps/inference/k8s/overlays/cpu/base/kustomization.yaml](apps/inference/k8s/overlays/cpu/base/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/base-lite/kustomization.yaml](apps/inference/k8s/overlays/gpu/base-lite/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/base/kustomization.yaml](apps/inference/k8s/overlays/gpu/base/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-a/kustomization.yaml](apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-a/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-b/kustomization.yaml](apps/inference/k8s/overlays/gpu/deepseek-r1-llama-8b-b/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/gemma-2-2b-2/kustomization.yaml](apps/inference/k8s/overlays/gpu/gemma-2-2b-2/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/gemma-2-2b/kustomization.yaml](apps/inference/k8s/overlays/gpu/gemma-2-2b/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/gemma-2-9b/kustomization.yaml](apps/inference/k8s/overlays/gpu/gemma-2-9b/kustomization.yaml)
- [apps/inference/k8s/overlays/gpu/qwen3-4b/kustomization.yaml](apps/inference/k8s/overlays/gpu/qwen3-4b/kustomization.yaml)
- [apps/inference/vendor/chatspace/pyproject.toml](apps/inference/vendor/chatspace/pyproject.toml)
- [apps/webapp/.env.example](apps/webapp/.env.example)
- [apps/webapp/Dockerfile](apps/webapp/Dockerfile)
- [apps/webapp/components/panes/jump-to-pane.tsx](apps/webapp/components/panes/jump-to-pane.tsx)
- [apps/webapp/db-init.sh](apps/webapp/db-init.sh)
- [apps/webapp/init.sh](apps/webapp/init.sh)
- [docker/compose.autointerp.gpu.yaml](docker/compose.autointerp.gpu.yaml)
- [docker/compose.hf-cache.yaml](docker/compose.hf-cache.yaml)
- [docker/compose.inference.dev.yaml](docker/compose.inference.dev.yaml)
- [docker/compose.inference.gpu.yaml](docker/compose.inference.gpu.yaml)
- [docker/compose.webapp.dev.yaml](docker/compose.webapp.dev.yaml)
- [docker/compose.webapp.test.yaml](docker/compose.webapp.test.yaml)
- [docker/compose.yaml](docker/compose.yaml)
- [packages/python/neuronpedia-webapp-client/poetry.lock](packages/python/neuronpedia-webapp-client/poetry.lock)
- [utils/neuronpedia-utils/README.md](utils/neuronpedia-utils/README.md)
- [utils/neuronpedia-utils/neuronpedia_utils/batch-autointerp.py](utils/neuronpedia-utils/neuronpedia_utils/batch-autointerp.py)
- [utils/neuronpedia-utils/neuronpedia_utils/convert-saedashboard-to-neuronpedia-export.py](utils/neuronpedia-utils/neuronpedia_utils/convert-saedashboard-to-neuronpedia-export.py)
- [utils/neuronpedia-utils/poetry.lock](utils/neuronpedia-utils/poetry.lock)
- [utils/neuronpedia-utils/pyproject.toml](utils/neuronpedia-utils/pyproject.toml)

</details>



This document provides detailed information about deploying the Neuronpedia platform in both development and production environments. It covers the infrastructure setup, configuration, and management of Neuronpedia's components across different environments, including the data pipeline utilities for generating and uploading SAE dashboards.

## Deployment Architecture

Neuronpedia supports two primary deployment options:

1.  **Local Development** - Using Docker Compose for all services.
2.  **Production/Demo** - Using Kubernetes (specifically Google Kubernetes Engine - GKE) with specialized node pools for different model sizes.

The following diagram illustrates the deployment architecture and how code entities map to running services:

```mermaid
graph TB
    subgraph "Local Development (Docker Compose)"
        [docker/compose.yaml] --> WebAppDev["Webapp Container (target: runner)"]
        [docker/compose.yaml] --> DBInit["db-init Container (target: db-init)"]
        [docker/compose.yaml] --> Postgres["Postgres (pgvector/pgvector:pg15)"]
        [docker/compose.yaml] --> InferenceDev["Inference Service"]
        
        WebAppDev -.->|Prisma| Postgres
        DBInit -.->|Seeding| Postgres
    end
    
    subgraph "Production Environment (GKE)"
        K8s["Kubernetes Cluster"]
        
        K8s --> CPUNodes["CPU Node Pool (c3-highmem-8)"]
        K8s --> GPUNodes["GPU Node Pool (a2-highgpu-1g)"]
        K8s --> GPULiteNodes["GPU-lite Node Pool (g2-standard-8)"]
        
        CPUNodes --> WebAppPod["Webapp Pod"]
        CPUNodes --> SmallModelPod["Small Model Pod (gpt2-small)"]
        GPUNodes --> LargeModelPod["Large Model Pod (gemma-2-9b)"]
        GPULiteNodes --> MediumModelPod["Medium Model Pod (deepseek-r1-llama-8b)"]
        
        WebAppPod --> CloudDB[("Cloud PostgreSQL DB")]
    end
```

Sources: [apps/inference/k8s/README.md:3-14](), [docker/compose.yaml:1-60](), [apps/inference/k8s/README.md:41-79]()

## Local Development Deployment

For local development, Neuronpedia uses Docker Compose to orchestrate the main services. The `Makefile` provides convenient shortcuts for building and running these environments.

### Docker Compose Configurations

The primary configuration is defined in `docker/compose.yaml`. It utilizes multi-stage builds from the service Dockerfiles:

*   **Webapp**: Uses `apps/webapp/Dockerfile`. The `runner` target is used for production-like execution, while the `db-init` target handles database migrations and seeding [apps/webapp/Dockerfile:68-88]().
*   **Inference**: Uses `apps/inference/Dockerfile`. It supports both `nocuda` and `cuda` build types via the `BUILD_TYPE` argument [apps/inference/Dockerfile:1-9]().
*   **Database**: Uses the `pgvector/pgvector:pg15` image to support vector embeddings for search features [docker/compose.yaml:42-42]().

### Makefile Commands

Common deployment actions are abstracted into `make` commands:

| Command | Description |
| :--- | :--- |
| `make webapp-localhost-build` | Builds the webapp, db-init, and postgres containers [Makefile:58-68](). |
| `make webapp-localhost-run` | Brings up the webapp stack for localhost [Makefile:70-76](). |
| `make inference-localhost-build-gpu` | Builds the inference server with CUDA support [Makefile:136-137](). |
| `make inference-localhost-dev` | Runs the inference server with specific model configs (e.g., `MODEL_SOURCESET=gpt2-small.res-jb`) [Makefile:139-157](). |

Sources: [Makefile:58-157](), [docker/compose.yaml:1-134]()

## Production Deployment with Kubernetes

Neuronpedia uses Kubernetes (GKE) to manage scaling and resource allocation.

### Node Pools and Hardware

The infrastructure is partitioned into node pools based on the computational requirements of the models:

1.  **CPU Node Pool**: Machine type `c3-highmem-8`. Used for the webapp and small models like `gpt2-small` [apps/inference/k8s/README.md:48-56]().
2.  **GPU Node Pool**: Machine type `a2-highgpu-1g` (NVIDIA A100). Used for large models like `gemma-2-9b` [apps/inference/k8s/README.md:61-69]().
3.  **GPU-Lite Node Pool**: Machine type `g2-standard-8` (NVIDIA L4). Used for medium models like `deepseek-r1-llama-8b` [apps/inference/k8s/README.md:72-80]().

### Kustomize Overlays

Deployment configurations are managed via Kustomize overlays in `apps/inference/k8s/overlays/`. Each model deployment extends a base configuration:

*   **CPU Base**: Requests 48Gi RAM [apps/inference/k8s/overlays/cpu/base/kustomization.yaml:16-19]().
*   **GPU Base**: Requests 1 NVIDIA GPU and 70Gi RAM [apps/inference/k8s/overlays/gpu/base/kustomization.yaml:17-21]().
*   **GPU-Lite Base**: Uses a `nodeSelector` for `nvidia-l4` and requests 26Gi RAM [apps/inference/k8s/overlays/gpu/base-lite/kustomization.yaml:12-23]().

### Deployment Workflow

To deploy or update instances, `kubectl apply -k` is used against the specific model overlay:

```bash
# Example deployment for Gemma 2 9B
kubectl apply -k k8s/overlays/gpu/gemma-2-9b
```

To update the running code without changing the K8s configuration, a rolling restart is performed:

```bash
kubectl rollout restart deployment gemma-2-9b-gpu-neuronpedia-inference
```

Sources: [apps/inference/k8s/README.md:94-144](), [apps/inference/k8s/overlays/gpu/gemma-2-9b/kustomization.yaml:1-19]()

## Data Pipeline Utilities

Neuronpedia includes utilities for generating and uploading the data that populates the dashboards. These are located in `utils/neuronpedia-utils/`.

### Dashboard Generation and Conversion

The pipeline typically involves generating dashboards using the `sae-dashboard` library and then converting them to the Neuronpedia export format.

*   **`convert-saedashboard-to-neuronpedia-export.py`**: This script takes the output directory from `SAEDashboard` and converts it into a series of `.jsonl.gz` files compatible with the Neuronpedia importer. It handles metadata for the `Source`, `SourceSet`, and `Feature` entities [utils/neuronpedia-utils/neuronpedia_utils/convert-saedashboard-to-neuronpedia-export.py:84-156]().

### Batch Auto-Interpretation

For large-scale feature explanation, the `batch-autointerp.py` utility is used:

*   **Functionality**: It pulls activation data, calls LLM providers (OpenAI, OpenRouter, or Gemini), and generates explanations [utils/neuronpedia-utils/neuronpedia_utils/batch-autointerp.py:76-108]().
*   **Data Flow**: It can download exports directly from S3, process them in batches, and queue the results for database insertion or re-upload [utils/neuronpedia-utils/neuronpedia_utils/batch-autointerp.py:193-203]().

### S3 Synchronization

Finalized exports are synced to the public `neuronpedia-datasets` S3 bucket:

```bash
aws s3 sync . s3://neuronpedia-datasets/v1 --delete --include "*.jsonl.gz"
```

Sources: [utils/neuronpedia-utils/README.md:1-51](), [utils/neuronpedia-utils/neuronpedia_utils/batch-autointerp.py:1-203](), [utils/neuronpedia-utils/neuronpedia_utils/convert-saedashboard-to-neuronpedia-export.py:1-156]()

## Deployment Data Flow

The following diagram bridges the data pipeline utilities with the core system deployment:

```mermaid
graph LR
    subgraph "Data Pipeline (Local/Batch)"
        [SAEDashboard] -->|"Raw Dashboards"| [convert-saedashboard-to-neuronpedia-export.py]
        [convert-saedashboard-to-neuronpedia-export.py] -->|"JSONL Exports"| [S3: neuronpedia-datasets/v1]
        [batch-autointerp.py] -->|"Explanations"| [S3: neuronpedia-datasets/v1]
    end
    
    subgraph "Production (GKE)"
        WebAppPod["Webapp Pod"]
        WebAppPod -->|"Import Command"| CloudDB[("PostgreSQL")]
        [S3: neuronpedia-datasets/v1] -.->|"Manual/Admin Import"| WebAppPod
    end
```

Sources: [utils/neuronpedia-utils/README.md:43-51](), [utils/neuronpedia-utils/neuronpedia_utils/batch-autointerp.py:179-181](), [apps/webapp/Dockerfile:100-118]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/semantic-versioning-release.yml](.github/workflows/semantic-versioning-release.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/webapp/.env.playwright](apps/webapp/.env.playwright)
- [apps/webapp/.gitignore](apps/webapp/.gitignore)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



This guide provides comprehensive instructions for developers who want to contribute to Neuronpedia, an open-source interpretability platform. Neuronpedia is a monorepo containing multiple services, and contributions range from UI improvements to deep integration of new interpretability research.

## Purpose and Scope

Neuronpedia aims to accelerate interpretability research by providing a unified platform for researchers to host, share, and analyze models and Sparse Autoencoders (SAEs) [README.md:41-53](). This document outlines:
- The contribution workflow (Issues and PRs)
- AI-assisted development guidelines
- The automated versioning and release process
- The monorepo structure and package management

## Contribution Workflow

### Submitting Issues

Use [GitHub Issues](https://github.com/hijohnnylin/neuronpedia/issues) for the following:
- **Feature Requests**: Simple suggestions or links to papers you want to see integrated [CONTRIBUTING.md:7-9]().
- **Bug Reports**: Include clear steps to reproduce the issue [CONTRIBUTING.md:10-11]().
- **Questions**: Short questions should go to the [Slack #neuronpedia](https://join.slack.com/t/opensourcemechanistic/shared_invite/zt-3z9o0hxjl-MDX9pbATO2qESOazNDLpdQ) channel [CONTRIBUTING.md:12-13]().

Sources: [CONTRIBUTING.md:5-15]()

### Pull Request Process

Neuronpedia welcomes pull requests for bug fixes, new features, and documentation updates.

**PR Requirements:**
1. **Security**: Ensure no secrets or passwords are committed [CONTRIBUTING.md:25]().
2. **Backward Compatibility**: Ensure changes do not break existing APIs [CONTRIBUTING.md:26]().
3. **Documentation**: Update READMEs or wiki pages as necessary [CONTRIBUTING.md:27]().
4. **Testing**: Describe how you tested your changes in the PR text [CONTRIBUTING.md:31]().

**PR Lifecycle Diagram:**

```mermaid
flowchart TD
    Start["Start Contribution"] --> Fork["Fork hijohnnylin/neuronpedia"]
    Fork --> Branch["Create Branch"]
    Branch --> Develop["Develop (AI-assisted welcome)"]
    Develop --> Test["Run Tests (Playwright/Vitest)"]
    Test --> PR["Submit Pull Request"]
    PR --> Review["Code Review & Modifications"]
    Review --> Merge["Merge to main branch"]
    Merge --> Release["Trigger semantic-versioning-release.yml"]
```

Sources: [CONTRIBUTING.md:18-32](), [.github/workflows/semantic-versioning-release.yml:3-5]()

## AI Coding and Agents

Neuronpedia is designed to be friendly to AI-assisted development.
- **AI-Assisted Code**: Contributions written or assisted by LLMs/Agents are explicitly welcome [CONTRIBUTING.md:36]().
- **Cursor Rules**: The repository includes `.cursorrules` (though not exhaustive) to help AI tools understand the codebase context [CONTRIBUTING.md:37]().
- **Agent Examples**: See `apps/experiments/steerify` for an example of a custom app built using a single prompt against the Neuronpedia backend [README.md:64-67]().

Sources: [CONTRIBUTING.md:34-38](), [README.md:64-67]()

## Monorepo and Package Structure

Neuronpedia uses a monorepo structure. Dependencies are managed primarily via `npm` and `make` commands.

### Key Packages
- `apps/webapp`: The main Next.js frontend and API [README.md:98-108]().
- `apps/inference`: Python-based service for model activations and steering.
- `apps/autointerp`: Service for generating and scoring feature explanations.
- `apps/experiments`: Sandbox for new tools like `steerify`.

### Dependency Management
Dependabot is configured to perform daily updates for the `npm` ecosystem across all directories, excluding experimental apps [ .github/dependabot.yml:1-10]().

Sources: [.github/dependabot.yml:1-10](), [README.md:38-42]()

## OpenAPI Schema Update Workflow

Neuronpedia relies on an OpenAPI schema to maintain synchronization between the webapp (TypeScript) and backend services (Python).

1. **Modify API**: Update routes in `apps/webapp/app/api`.
2. **Generate Schema**: Run the schema generation script to update the global OpenAPI spec.
3. **Update Clients**: Use the generated schema to refresh the Python client used by the inference and autointerp services.

Sources: [README.md:41]()

## Versioning and Release Process

Neuronpedia uses a semantic versioning pipeline automated via GitHub Actions.

### Semantic Versioning Policy
The project follows `vMAJOR.MINOR.PATCH`.

| Release Type | Trigger | Action |
| :--- | :--- | :--- |
| **Patch** | Automatic | Incremented on every push to `main` [ .github/workflows/semantic-versioning-release.yml:54-56](). |
| **Minor/Major** | Manual | Triggered via `workflow_dispatch` with a chosen release type [ .github/workflows/semantic-versioning-release.yml:6-16](). |

### Automated Release Pipeline

```mermaid
flowchart TD
    Trigger["Push to main / Manual Dispatch"] --> GetVer["Get Latest Tag (default v1.0.0)"]
    GetVer --> Bump["Bump Version (Patch/Minor/Major)"]
    Bump --> Tag["Create & Push Git Tag"]
    Tag --> Notes["Generate Release Notes from Commits"]
    Notes --> GHRelease["Create GitHub Release (softprops/action-gh-release)"]
```

Sources: [.github/workflows/semantic-versioning-release.yml:38-98]()

## Testing Standards

Before submitting a PR, developers should verify their changes using the existing test suites.

- **Webapp End-to-End**: Playwright is used for UI and flow testing, such as verifying the Gemma Scope microscope and steering buttons [apps/webapp/tests-playwright/production/gemmascope.test.ts:9-28]().
- **Inference Integration**: Ensure that model loading and activation retrieval remain functional.

Sources: [apps/webapp/tests-playwright/production/gemmascope.test.ts:1-42]()

## Communication and Support

- **Slack**: [Open Source Mechanistic Interpretability](https://join.slack.com/t/opensourcemechanistic/shared_invite/zt-3z9o0hxjl-MDX9pbATO2qESOazNDLpdQ) (#neuronpedia channel) [README.md:20]().
- **Email**: `johnny@neuronpedia.org` for sensitive or high-priority inquiries [README.md:21]().
- **Status**: Monitor service uptime at [status.neuronpedia.org](https://status.neuronpedia.org) [README.md:19]().

Sources: [README.md:19-21](), [apps/webapp/app/contact/page.tsx:37-51]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [apps/inference/neuronpedia_inference/endpoints/activation/all.py](apps/inference/neuronpedia_inference/endpoints/activation/all.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/attention.py](apps/inference/neuronpedia_inference/endpoints/activation/attention.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/single.py](apps/inference/neuronpedia_inference/endpoints/activation/single.py)
- [apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py](apps/inference/neuronpedia_inference/endpoints/activation/topk_by_token.py)
- [apps/inference/neuronpedia_inference/endpoints/steer/completion.py](apps/inference/neuronpedia_inference/endpoints/steer/completion.py)
- [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py](apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py)
- [apps/inference/neuronpedia_inference/endpoints/util/sae_topk_by_decoder_cossim.py](apps/inference/neuronpedia_inference/endpoints/util/sae_topk_by_decoder_cossim.py)
- [apps/inference/neuronpedia_inference/inference_utils/steering.py](apps/inference/neuronpedia_inference/inference_utils/steering.py)
- [apps/inference/neuronpedia_inference/server.py](apps/inference/neuronpedia_inference/server.py)
- [apps/inference/neuronpedia_inference/utils.py](apps/inference/neuronpedia_inference/utils.py)
- [apps/inference/tests/unit/test_orthogonal_projector.py](apps/inference/tests/unit/test_orthogonal_projector.py)
- [apps/webapp/.npmrc](apps/webapp/.npmrc)
- [apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx](apps/webapp/app/[modelId]/gemmascope/tab-problems.tsx)
- [apps/webapp/app/[modelId]/graph/feature-detail.tsx](apps/webapp/app/[modelId]/graph/feature-detail.tsx)
- [apps/webapp/app/[modelId]/graph/graph-controls.tsx](apps/webapp/app/[modelId]/graph/graph-controls.tsx)
- [apps/webapp/app/[modelId]/graph/link-graph.tsx](apps/webapp/app/[modelId]/graph/link-graph.tsx)
- [apps/webapp/app/[modelId]/graph/node-connections.tsx](apps/webapp/app/[modelId]/graph/node-connections.tsx)
- [apps/webapp/app/[modelId]/graph/np-feature-link.tsx](apps/webapp/app/[modelId]/graph/np-feature-link.tsx)
- [apps/webapp/app/[modelId]/graph/page.tsx](apps/webapp/app/[modelId]/graph/page.tsx)
- [apps/webapp/app/[modelId]/graph/subgraph.tsx](apps/webapp/app/[modelId]/graph/subgraph.tsx)
- [apps/webapp/app/[modelId]/graph/utils.ts](apps/webapp/app/[modelId]/graph/utils.ts)
- [apps/webapp/app/[modelId]/nla/nla-details-column.tsx](apps/webapp/app/[modelId]/nla/nla-details-column.tsx)
- [apps/webapp/app/[modelId]/nla/nla-explainer.tsx](apps/webapp/app/[modelId]/nla/nla-explainer.tsx)
- [apps/webapp/app/[modelId]/nla/nla-input-chat.tsx](apps/webapp/app/[modelId]/nla/nla-input-chat.tsx)
- [apps/webapp/app/[modelId]/nla/share-modal.tsx](apps/webapp/app/[modelId]/nla/share-modal.tsx)
- [apps/webapp/app/api/nla/sources/route.ts](apps/webapp/app/api/nla/sources/route.ts)
- [apps/webapp/app/beta/circuit/clt/page.tsx](apps/webapp/app/beta/circuit/clt/page.tsx)
- [apps/webapp/app/blog/posts/interp-explorer.mdx](apps/webapp/app/blog/posts/interp-explorer.mdx)
- [apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx](apps/webapp/app/blog/posts/neuronpedia-is-now-open-source.mdx)
- [apps/webapp/app/contact/page.tsx](apps/webapp/app/contact/page.tsx)
- [apps/webapp/app/footer.tsx](apps/webapp/app/footer.tsx)
- [apps/webapp/app/globals.css](apps/webapp/app/globals.css)
- [apps/webapp/app/graph/page.tsx](apps/webapp/app/graph/page.tsx)
- [apps/webapp/components/edit-profile-form-autointerp-key-field.tsx](apps/webapp/components/edit-profile-form-autointerp-key-field.tsx)
- [apps/webapp/components/nav/navbar-buttons.tsx](apps/webapp/components/nav/navbar-buttons.tsx)
- [apps/webapp/components/provider/graph-provider.tsx](apps/webapp/components/provider/graph-provider.tsx)
- [apps/webapp/components/provider/nla-provider.tsx](apps/webapp/components/provider/nla-provider.tsx)
- [apps/webapp/lib/nla-chat-template.ts](apps/webapp/lib/nla-chat-template.ts)
- [apps/webapp/lib/nla-constants.ts](apps/webapp/lib/nla-constants.ts)
- [apps/webapp/package-lock.json](apps/webapp/package-lock.json)
- [apps/webapp/package.json](apps/webapp/package.json)
- [apps/webapp/prisma/generated/zod/index.ts](apps/webapp/prisma/generated/zod/index.ts)
- [apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql](apps/webapp/prisma/migrations/20260527053800_model_head_metrics/migration.sql)
- [apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql](apps/webapp/prisma/migrations/20260527054419_modelheadmetrics/migration.sql)
- [apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql](apps/webapp/prisma/migrations/20260528050552_add_head_sequences/migration.sql)
- [apps/webapp/prisma/schema.prisma](apps/webapp/prisma/schema.prisma)
- [apps/webapp/tests-playwright/production/gemmascope.test.ts](apps/webapp/tests-playwright/production/gemmascope.test.ts)

</details>



This glossary provides definitions for mechanistic interpretability terms, Neuronpedia-specific domain concepts, and technical infrastructure jargon used throughout the codebase.

## 1. Interpretability Concepts

Core concepts related to the study of neural network internals.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **SAE (Sparse Autoencoder)** | A model trained to decompose neural activations into a sparse set of interpretable features. | [apps/webapp/prisma/schema.prisma:97-122]() |
| **Feature** | A single unit of meaning extracted by an SAE. Often corresponds to a specific concept (e.g., "legal text"). | [apps/webapp/prisma/schema.prisma:207-234]() |
| **Activation** | The numerical value output by a neuron or SAE feature for a given input token. | [apps/webapp/prisma/schema.prisma:264-282]() |
| **Steering** | The process of modifying model activations during inference to influence its behavior/output. | [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-161]() |
| **Jacobian Lens** | A technique for visualizing how specific input tokens contribute to the log-probability of output tokens. | [apps/webapp/prisma/schema.prisma:69-71]() |
| **Auto-Interpretation** | Using an LLM to generate natural language explanations for what a feature represents. | [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-10]() |

**Sources:** [apps/webapp/prisma/schema.prisma:97-282](), [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-161](), [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-10]()

---

## 2. Neuronpedia-Specific Domain Terms

Terms unique to the Neuronpedia platform and its data model.

### 2.1 Graph & Circuit Visualization
Neuronpedia uses "Causal Language Tracing" (CLT) to visualize circuits.

*   **CLT (Causal Language Tracing):** The primary visualization framework for attribution graphs.
*   **Clerp (Circuit Label):** A human-readable label or auto-generated explanation assigned to a specific node in an attribution graph.
    *   `clerpUUID`: A unique identifier for these labels, often prefixed with a robot emoji for auto-generated ones. [apps/webapp/app/[modelId]/graph/link-graph.tsx:49-51]()
*   **Supernode:** A logical grouping of multiple features/neurons into a single visual entity in the graph. [apps/webapp/app/[modelId]/graph/utils.ts:14-15]()
*   **Subgraph:** A saved configuration of a graph including pinned nodes, thresholds, and custom labels. [apps/webapp/prisma/schema.prisma:145-165]()
*   **Attribution Graph:** A JSON structure defining nodes (features) and weighted links (causal influence). [apps/webapp/app/[modelId]/graph/utils.ts:1-10]()

### 2.2 Model & Data Organization
*   **SourceSet:** A collection of SAEs or feature sets (e.g., "Gemma Scope") associated with a specific model. [apps/webapp/prisma/schema.prisma:199-223]()
*   **Source:** A specific SAE or layer within a SourceSet. [apps/webapp/prisma/schema.prisma:225-251]()
*   **Assistant Axis:** A specialized steering interface for monitoring persona projections and multi-turn chat behavior. [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:182-186]()

**Sources:** [apps/webapp/app/[modelId]/graph/link-graph.tsx:49-51](), [apps/webapp/app/[modelId]/graph/utils.ts:1-15](), [apps/webapp/prisma/schema.prisma:145-223](), [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:182-186]()

---

## 3. Infrastructure & Implementation Terms

### 3.1 Code Entity Mapping: Data Flow
This diagram bridges the natural language concepts of "Graphs" and "Steering" to their specific implementations in the webapp and inference services.

**Graph and Steering Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        G[Attribution Graph]
        S[Model Steering]
        SB[Subgraph]
    end

    subgraph "Code Entity Space (webapp)"
        G_UTIL["utils.ts: CLTGraph"]
        G_PROV["graph-provider.tsx: GraphContext"]
        SG_COMP["subgraph.tsx: Subgraph()"]
        PRISMA_G["schema.prisma: model GraphMetadata"]
    end

    subgraph "Code Entity Space (inference)"
        S_END["completion_chat.py: completion_chat()"]
        S_UTIL["steering.py: apply_generic_chat_template"]
    end

    G --> G_UTIL
    G_UTIL --> G_PROV
    SB --> SG_COMP
    SG_COMP --> PRISMA_G
    S --> S_END
    S_END --> S_UTIL
```
**Sources:** [apps/webapp/app/[modelId]/graph/utils.ts:8-10](), [apps/webapp/components/provider/graph-provider.tsx:56-117](), [apps/webapp/app/[modelId]/graph/subgraph.tsx:100-113](), [apps/webapp/prisma/schema.prisma:167-196](), [apps/inference/neuronpedia_inference/endpoints/steer/completion_chat.py:159-181]()

### 3.2 Visualization Engine
Neuronpedia uses a hybrid rendering approach for complex graphs.

| Component | Technology | Role | Code Reference |
| :--- | :--- | :--- | :--- |
| **LinkGraph** | D3.js + Canvas | High-performance rendering of thousands of causal links between features. | [apps/webapp/app/[modelId]/graph/link-graph.tsx:113-135]() |
| **Subgraph** | D3 Force + SVG/Div | Interactive force-directed layout for inspecting specific nodes and clusters. | [apps/webapp/app/[modelId]/graph/subgraph.tsx:100-132]() |
| **Score Worker** | Web Worker | Offloads heavy computation of completeness and replacement scores to a background thread. | [apps/webapp/app/[modelId]/graph/subgraph.tsx:27-34]() |
| **Virtuoso** | React Virtuoso | Virtualized lists for displaying large sets of feature connections. | [apps/webapp/app/[modelId]/graph/node-connections.tsx:130-135]() |

**Sources:** [apps/webapp/app/[modelId]/graph/link-graph.tsx:113-135](), [apps/webapp/app/[modelId]/graph/subgraph.tsx:27-132](), [apps/webapp/app/[modelId]/graph/node-connections.tsx:130-135]()

### 3.3 Database & State Mapping
This diagram shows how interpretability data structures are persisted and managed.

**State and Persistence Mapping**
```mermaid
graph LR
    subgraph "Persistence (PostgreSQL/Prisma)"
        USER["model User"]
        FEAT["model Neuron (Feature)"]
        ACT["model Activation"]
        EXP["model Explanation"]
    end

    subgraph "Global State (React Context)"
        G_CTX["global-provider.tsx: GlobalContext"]
        GR_CTX["graph-provider.tsx: GraphContext"]
        ST_CTX["graph-state-provider.tsx: GraphStateContext"]
    end

    USER -- "owns" --> EXP
    FEAT -- "has many" --> ACT
    EXP -- "explains" --> FEAT
    
    G_CTX -- "manages" --> USER
    GR_CTX -- "loads" --> FEAT
    ST_CTX -- "tracks" --> ACT
```
**Sources:** [apps/webapp/prisma/schema.prisma:81-143](), [apps/webapp/prisma/schema.prisma:207-282](), [apps/webapp/components/provider/graph-provider.tsx:147-200]()

---

## 4. Technical Abbreviations

*   **NLA:** Natural Language Autoencoder. Used in the context of the Auto-Interpretation service. [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-5]()
*   **CLT:** Causal Language Tracing. The underlying algorithm/methodology for Neuronpedia's circuit graphs. [apps/webapp/app/[modelId]/graph/utils.ts:8-10]()
*   **SSE:** Server-Sent Events. Used for streaming responses in steering and inference. [apps/inference/neuronpedia_inference/inference_utils/steering.py:48-50]()
*   **Cantor Value:** A unique integer generated via the Cantor pairing function used to map `(layer, index)` to a single ID in specific graph schemas. [apps/webapp/app/[modelId]/graph/utils.ts:153-157]()

**Sources:** [apps/webapp/app/[modelId]/nla/nla-explainer.tsx:1-5](), [apps/webapp/app/[modelId]/graph/utils.ts:8-157](), [apps/inference/neuronpedia_inference/inference_utils/steering.py:48-50]()