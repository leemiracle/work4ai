<!-- source: DeepWiki mcp.deepwiki.com · repo hijohnnylin/neuronpedia · page 2 Core Components · fetched 2026-11-28 -->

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

