<!-- source: DeepWiki mcp.deepwiki.com · repo Arize-ai/phoenix · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [internal_docs/specs/online-evals.md](internal_docs/specs/online-evals.md)
- [internal_docs/specs/playground.md](internal_docs/specs/playground.md)
- [internal_docs/specs/prompts.md](internal_docs/specs/prompts.md)
- [internal_docs/specs/server_evaluators.md](internal_docs/specs/server_evaluators.md)
- [kustomize/README.md](kustomize/README.md)
- [packages/phoenix-client/CHANGELOG.md](packages/phoenix-client/CHANGELOG.md)
- [packages/phoenix-client/pyproject.toml](packages/phoenix-client/pyproject.toml)
- [packages/phoenix-evals/CHANGELOG.md](packages/phoenix-evals/CHANGELOG.md)
- [packages/phoenix-evals/pyproject.toml](packages/phoenix-evals/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/data/generate_traces.py](scripts/data/generate_traces.py)
- [src/phoenix/__init__.py](src/phoenix/__init__.py)
- [src/phoenix/db/alembic.ini](src/phoenix/db/alembic.ini)
- [src/phoenix/db/migrate.py](src/phoenix/db/migrate.py)
- [src/phoenix/db/migrations/__init__.py](src/phoenix/db/migrations/__init__.py)
- [src/phoenix/db/migrations/env.py](src/phoenix/db/migrations/env.py)
- [src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py](src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py)
- [src/phoenix/db/migrations/versions/10460e46d750_datasets.py](src/phoenix/db/migrations/versions/10460e46d750_datasets.py)
- [src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py](src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py)
- [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py](src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py)
- [src/phoenix/db/models.py](src/phoenix/db/models.py)
- [src/phoenix/server/api/context.py](src/phoenix/server/api/context.py)
- [src/phoenix/server/api/dataloaders/__init__.py](src/phoenix/server/api/dataloaders/__init__.py)
- [src/phoenix/server/api/mutations/evaluator_mutations.py](src/phoenix/server/api/mutations/evaluator_mutations.py)
- [src/phoenix/server/api/queries.py](src/phoenix/server/api/queries.py)
- [src/phoenix/server/api/schema.py](src/phoenix/server/api/schema.py)
- [src/phoenix/server/api/types/Dataset.py](src/phoenix/server/api/types/Dataset.py)
- [src/phoenix/server/api/types/Evaluator.py](src/phoenix/server/api/types/Evaluator.py)
- [src/phoenix/server/api/types/Experiment.py](src/phoenix/server/api/types/Experiment.py)
- [src/phoenix/server/api/types/MimeType.py](src/phoenix/server/api/types/MimeType.py)
- [src/phoenix/server/api/types/Project.py](src/phoenix/server/api/types/Project.py)
- [src/phoenix/server/api/types/ProjectSession.py](src/phoenix/server/api/types/ProjectSession.py)
- [src/phoenix/server/api/types/Span.py](src/phoenix/server/api/types/Span.py)
- [src/phoenix/server/api/types/Trace.py](src/phoenix/server/api/types/Trace.py)
- [src/phoenix/settings.py](src/phoenix/settings.py)
- [src/phoenix/trace/schemas.py](src/phoenix/trace/schemas.py)
- [src/phoenix/trace/span_json_decoder.py](src/phoenix/trace/span_json_decoder.py)
- [src/phoenix/trace/span_json_encoder.py](src/phoenix/trace/span_json_encoder.py)
- [src/phoenix/version.py](src/phoenix/version.py)
- [tests/unit/_helpers.py](tests/unit/_helpers.py)
- [tests/unit/db/test_models.py](tests/unit/db/test_models.py)
- [tests/unit/server/api/mutations/test_evaluator_mutations.py](tests/unit/server/api/mutations/test_evaluator_mutations.py)
- [tests/unit/server/api/test_queries.py](tests/unit/server/api/test_queries.py)
- [tests/unit/server/api/types/test_Dataset.py](tests/unit/server/api/types/test_Dataset.py)
- [tests/unit/server/api/types/test_Evaluator.py](tests/unit/server/api/types/test_Evaluator.py)
- [tests/unit/server/api/types/test_Experiment.py](tests/unit/server/api/types/test_Experiment.py)
- [tests/unit/server/api/types/test_Project.py](tests/unit/server/api/types/test_Project.py)
- [tests/unit/server/api/types/test_ProjectSession.py](tests/unit/server/api/types/test_ProjectSession.py)
- [tests/unit/server/api/types/test_Trace.py](tests/unit/server/api/types/test_Trace.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the Phoenix project. It clarifies terminology for onboarding engineers and links directly to relevant modules, classes, and functions for deeper technical investigation.

Sources:  
- [.release-please-manifest.json:1]()  
- [src/phoenix/version.py:1-1]()  

---

## Phoenix Core Concepts

### Phoenix
Phoenix is an open-source AI observability platform designed for experimentation, evaluation, and troubleshooting of large language model (LLM) applications. It provides trace collection via OpenTelemetry, dataset versioning, evaluation frameworks, prompt management, and a vendor-agnostic playground interface supporting multiple LLM providers.

- Core Python package: `arize-phoenix`
- Main server entrypoint module: `phoenix.server.main`
- Implements features: tracing, evaluation, datasets, experiments, prompts, authentication, cost tracking
- Version tracked in: `src/phoenix/version.py`

**Key Code:**  
- Version string: [src/phoenix/version.py:1-1]()  
- Package metadata: [.release-please-manifest.json:1]()  
- Project pyproject config: [pyproject.toml:1-87]()

Sources:  
- [src/phoenix/version.py:1-1]()  
- [.release-please-manifest.json:1]()  
- [pyproject.toml:1-87]()  

---

### Span  
A *Span* represents a discrete operation or event within a trace, usually recording an interaction with an LLM or a related tool (e.g., tool invocation, retrieval, reranker).

- Built on OpenTelemetry spans enhanced with AI-specific semantic conventions (e.g., language model details, input/output payloads)
- Contains fields like timestamps, span kind (LLM, TOOL, CHAIN, RETRIEVER, etc.), input and output content, model metadata, and annotations
- Span kinds include `LLM`, `CHAIN`, `TOOL`, `RETRIEVER`, `EMBEDDING`, `RERANKER`, and `AGENT`

**Key Code:**  
- SQLAlchemy Span ORM model: [src/phoenix/db/models.py:1-180]()  
- Database annotations and types: [src/phoenix/db/models.py:40-96]()  

Sources:  
- [src/phoenix/db/models.py:1-180]()  

---

### Trace  
A *Trace* is a collection of related spans that represent an entire workflow, request, or session lifecycle within an LLM application, enabling end-to-end analysis and debugging.

- Traces provide visibility into the whole request including nested tool, chain, and LLM calls
- Incoming trace data is ingested over OTLP (OpenTelemetry Protocol) via gRPC and HTTP, decoded, validated, and stored in the database

**Key Code:**  
- Core initialization and package setup: [src/phoenix/__init__.py:1-37]()  
- Database models supporting traces: [src/phoenix/db/models.py:1-180]()  

Sources:  
- [src/phoenix/__init__.py:1-37]()  
- [src/phoenix/db/models.py:1-180]()  

---

### Project  
A *Project* is a top-level namespace in Phoenix grouping related traces, datasets, experiments, annotations, and sessions. It serves organizational and access control boundaries.

- Holds configuration such as trace retention policies
- Supports multi-user collaboration with role-based access control

**Key Code:**  
- Database environment and schema helpers: [src/phoenix/db/models.py:50-75]()  
- Settings configuration: [src/phoenix/settings.py:1-29]()  

Sources:  
- [src/phoenix/db/models.py:50-75]()  

---

### Dataset  
A *Dataset* is a versioned collection of example inputs and expected outputs used for evaluation, experimentation, and fine-tuning.

- Supports example revisions, splitting, and metadata
- Links between spans and dataset examples enable annotation and metric reporting

**Key Code:**  
- Database models: [src/phoenix/db/models.py:1-180]()  

Sources:  
- [src/phoenix/db/models.py:1-180]()  

---

### Experiment  
An *Experiment* encapsulates evaluation runs comparing models, prompts, or data splits.

- Aggregates metrics time series, latency, error rates
- Tracks statuses such as `RUNNING`, `COMPLETED`, `STOPPED`, `ERROR`

**Key Code:**  
- Experiment configuration and type definitions: [src/phoenix/db/models.py:65-95]()  

Sources:  
- [src/phoenix/db/models.py:65-95]()  

---

### Evaluator  
*Evaluators* define automated or manual benchmarking of model outputs using dataset examples.

- Include LLM evaluators, code evaluators, and built-in classification evaluators
- Support input mapping to align dataset schema to model inputs

**Key Code:**  
- Evaluator package metadata: [packages/phoenix-evals/pyproject.toml:1-40]()  
- Database evaluator types: [src/phoenix/db/models.py:175-180]()  

Sources:  
- [packages/phoenix-evals/pyproject.toml:1-40]()  
- [src/phoenix/db/models.py:175-180]()  

---

### Annotation  
*Annotations* are labels, scores, or qualitative feedback provided on spans, traces, or dataset examples to enrich analysis.

- Support annotator kinds: `LLM`, `HUMAN`, `CODE`
- Annotation types: `CATEGORICAL`, `CONTINUOUS`, and `FREEFORM`
- Metadata includes explanation text, source identifiers, timestamps, and user info

**Key Code:**  
- Annotation configuration specifications: [src/phoenix/db/models.py:55-70]()  

Sources:  
- [src/phoenix/db/models.py:55-70]()  

---

### Session  
A *Session* groups related interactions, particularly multi-turn conversations or AI assistant dialogs.

- Captures conversational context with linked traces and turns
- PxI (Phoenix Intelligence) agent interactions are session-bound for behavioral continuity

**Key Code:**  
- Session entrypoints: [src/phoenix/__init__.py:7-17]()  

Sources:  
- [src/phoenix/__init__.py:7-17]()  

---

## Monorepo Structure  

Phoenix is developed as a monorepo combining Python and TypeScript packages for integrated development and releases.

### Python Packages

| Package Name          | Description                              | Location                  |
|-----------------------|------------------------------------------|---------------------------|
| `arize-phoenix`       | Core server, API, models, ingestion       | `pyproject.toml`          |
| `arize-phoenix-evals` | LLM evaluation framework                   | `packages/phoenix-evals/` |
| `arize-phoenix-client`| REST/GraphQL client library                  | `packages/phoenix-client/`|

Versioning is centrally managed with [.release-please-manifest.json]() tracking package version numbers.

Title: "Phoenix Monorepo Package Dependencies"
```mermaid
graph TD
    ROOT[""release-please-manifest.json""]
    CORE[""pyproject.toml (arize-phoenix)""]
    EVALS[""packages/phoenix-evals/pyproject.toml""]
    CLIENT_PY[""packages/phoenix-client/pyproject.toml""]

    ROOT --> CORE
    ROOT --> EVALS
    ROOT --> CLIENT_PY
```

Sources:  
- [.release-please-manifest.json:1]()  
- [pyproject.toml:1-25]()  
- [packages/phoenix-evals/pyproject.toml:1-25]()  
- [packages/phoenix-client/pyproject.toml:1-25]()  

---

## Bridging Natural Language Terms to Core Code Entities

Title: "Mapping System Concepts to Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PHX[""PhoenixPlatform""]
        SPN[""SpanEvent""]
        TRC[""TraceWorkflow""]
        DST[""DatasetCollection""]
        SES[""UserSession""]
    end

    subgraph "CodeEntitySpace"
        SERVER[""pyproject.toml (arize-phoenix)""]
        MODELS[""src/phoenix/db/models.py""]
        INIT_PY[""src/phoenix/__init__.py""]
        EVALS_PKg[""packages/phoenix-evals/pyproject.toml""]
        CLIENT_PKG[""packages/phoenix-client/pyproject.toml""]
    end

    PHX --> SERVER
    SPN --> MODELS
    TRC --> INIT_PY
    DST --> MODELS
    SES --> INIT_PY
```

Sources:  
- [pyproject.toml:1-15]()  
- [src/phoenix/db/models.py:1-50]()  
- [src/phoenix/__init__.py:1-20]()  
- [packages/phoenix-evals/pyproject.toml:1-15]()  
- [packages/phoenix-client/pyproject.toml:1-15]()