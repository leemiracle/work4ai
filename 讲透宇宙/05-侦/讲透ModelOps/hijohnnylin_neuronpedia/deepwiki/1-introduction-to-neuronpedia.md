<!-- source: DeepWiki mcp.deepwiki.com · repo hijohnnylin/neuronpedia · page 1 Introduction to Neuronpedia · fetched 2026-11-28 -->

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

