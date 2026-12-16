<!-- source: DeepWiki mcp.deepwiki.com · repo vibrantlabsai/ragas · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/INSTALL](docs/INSTALL)
- [docs/_static/imgs/logo-black.svg](docs/_static/imgs/logo-black.svg)
- [docs/_static/js/commonroom.js](docs/_static/js/commonroom.js)
- [docs/_static/js/header_border.js](docs/_static/js/header_border.js)
- [docs/_static/js/toggle.js](docs/_static/js/toggle.js)
- [docs/community/pdf_export.md](docs/community/pdf_export.md)
- [docs/concepts/feedback/index.md](docs/concepts/feedback/index.md)
- [docs/concepts/test_data_generation/agents.md](docs/concepts/test_data_generation/agents.md)
- [docs/extra/overrides/main.html](docs/extra/overrides/main.html)
- [docs/extra/ragas-modern.css](docs/extra/ragas-modern.css)
- [docs/extra/style.css](docs/extra/style.css)
- [docs/howtos/customizations/testgenerator/index.md](docs/howtos/customizations/testgenerator/index.md)
- [docs/index.md](docs/index.md)
- [mkdocs-pdf.yml](mkdocs-pdf.yml)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/dev_docs.sh](scripts/dev_docs.sh)

</details>



This page introduces the Ragas repository: what it is, what problem it solves, and how its major subsystems relate to each other. It is intended as a starting point for developers working with or contributing to the codebase.

For architecture details, see [Architecture Overview](#1.1). For installation, see [Installation and Setup](#1.2). For a working example, see [Quick Start Guide](#1.3).

---

## What Is Ragas?

Ragas is an open-source Python toolkit for **evaluating and optimizing LLM applications**. It is developed by Vibrant Labs and licensed under Apache 2.0.

Its primary purpose is to replace subjective, ad-hoc LLM output review ("vibe checks") with systematic, reproducible evaluation workflows. It does this through three coordinated capabilities:

| Capability | Description |
|---|---|
| **Metrics** | LLM-based and traditional metrics for scoring outputs of RAG pipelines, agents, and other LLM workflows |
| **Testset Generation** | Synthetic test dataset creation from documents using knowledge graphs and query synthesizers |
| **Integrations** | Adapters for LLM providers, embedding providers, and popular frameworks like LangChain and LlamaIndex |

The package is installed as `ragas` and exposes a CLI entry point (`ragas`) defined in [pyproject.toml:90-91]().

---

## Primary Use Cases

Ragas is used in three main workflows:

1. **Evaluation** — Score an existing dataset of LLM inputs/outputs against one or more metrics using `evaluate()` or `aevaluate()`.
2. **Testset generation** — Generate a labeled test dataset from raw documents using `TestsetGenerator`.
3. **Experimentation** — Use the `experiment()` decorator to systematically track metric changes across prompt or pipeline variations.

---

## Major Subsystems

The following diagram maps the major subsystems to their corresponding Python modules and primary classes.

**Subsystem Map: Natural Language to Code Entities**

```mermaid
graph TD
    CLI["\"ragas CLI\n(ragas.cli:app)\""]
    
    EVAL["\"Core Evaluation\n(ragas.evaluation)\""]
    evaluate["\"evaluate() / aevaluate()\""]
    Executor["\"Executor\n(ragas.executor)\""]
    RunConfig["\"RunConfig\n(ragas.run_config)\""]

    METRICS["\"Metrics System\n(ragas.metrics)\""]
    MetricBase["\"Metric / MetricWithLLM\n(ragas.metrics.base)\""]
    MetricCollections["\"Built-in Metrics\n(ragas.metrics.collections)\""]

    PROMPTS["\"Prompt System\n(ragas.prompt)\""]
    PydanticPrompt["\"PydanticPrompt\n(ragas.prompt.pydantic_prompt)\""]
    PromptMixin["\"PromptMixin\""]

    LLMS["\"LLM Layer\n(ragas.llms)\""]
    llm_factory["\"llm_factory()\n(ragas.llms.factory)\""]
    InstructorLLM["\"InstructorLLM\n(ragas.llms.instructor)\""]

    EMBEDDINGS["\"Embedding Layer\n(ragas.embeddings)\""]
    embedding_factory["\"embedding_factory()\""]

    SCHEMAS["\"Datasets and Schemas\n(ragas.dataset_schema)\""]
    EvalDataset["\"EvaluationDataset\""]
    SingleTurnSample["\"SingleTurnSample\""]
    MultiTurnSample["\"MultiTurnSample\""]
    EvalResult["\"EvaluationResult\""]

    TESTSET["\"Testset Generation\n(ragas.testset)\""]
    TestsetGenerator["\"TestsetGenerator\""]
    KnowledgeGraph["\"KnowledgeGraph\n(ragas.testset.graph)\""]
    Synthesizers["\"Query Synthesizers\n(ragas.testset.synthesizers)\""]

    INTEGRATIONS["\"Framework Integrations\n(ragas.integrations)\""]

    CLI --> EVAL
    EVAL --> evaluate
    evaluate --> Executor
    evaluate --> RunConfig
    evaluate --> METRICS
    evaluate --> SCHEMAS

    METRICS --> MetricBase
    MetricBase --> MetricCollections
    MetricBase --> PROMPTS
    PROMPTS --> PydanticPrompt
    PROMPTS --> PromptMixin

    METRICS --> LLMS
    LLMS --> llm_factory
    llm_factory --> InstructorLLM
    METRICS --> EMBEDDINGS
    EMBEDDINGS --> embedding_factory

    SCHEMAS --> EvalDataset
    SCHEMAS --> SingleTurnSample
    SCHEMAS --> MultiTurnSample
    evaluate --> EvalResult

    TESTSET --> TestsetGenerator
    TestsetGenerator --> KnowledgeGraph
    KnowledgeGraph --> Synthesizers
    Synthesizers --> EvalDataset

    INTEGRATIONS --> LLMS
    INTEGRATIONS --> EMBEDDINGS
    INTEGRATIONS --> EVAL
```

Sources: [README.md](), [CLAUDE.md](), [pyproject.toml](), [mkdocs.yml]()

---

## Evaluation Data Flow

This diagram shows how data moves through the evaluation pipeline from input to result.

**Evaluation Pipeline: Data Flow through Code Entities**

```mermaid
flowchart LR
    Docs["\"Source Documents\""]
    TG["\"TestsetGenerator\n.generate_with_langchain_docs()\""]
    Testset["\"Testset\n(ragas.dataset_schema)\""]
    EDS["\"EvaluationDataset\n.to_evaluation_dataset()\""]
    
    UserData["\"User LLM Outputs\""]
    
    evaluate["\"evaluate()\n(ragas.evaluation)\""]

    LLMFactory["\"llm_factory()\nreturns InstructorLLM\""]
    EmbFactory["\"embedding_factory()\nreturns BaseRagasEmbedding\""]

    MetricScoring["\"Metric.ascore()\nper sample\""]
    RunConfig["\"RunConfig\n(timeout, retries, workers)\""]
    Executor["\"Executor\n(concurrent job queue)\""]

    EvalResult["\"EvaluationResult\n(scores, traces, costs)\""]

    Docs --> TG --> Testset --> EDS
    UserData --> EDS

    EDS --> evaluate
    LLMFactory --> evaluate
    EmbFactory --> evaluate
    RunConfig --> evaluate
    evaluate --> Executor
    Executor --> MetricScoring
    MetricScoring --> EvalResult
```

Sources: [README.md](), [CLAUDE.md:155-168](), [docs/index.md]()

---

## Subsystem Summary

| Subsystem | Module Path | Key Symbols | Wiki Page |
|---|---|---|---|
| Core Evaluation | `ragas.evaluation` | `evaluate()`, `aevaluate()` | [2](#2) |
| Executor & Async | `ragas.executor` | `Executor`, `RunConfig` | [2.2](#2.2) |
| Datasets & Schemas | `ragas.dataset_schema` | `EvaluationDataset`, `SingleTurnSample`, `MultiTurnSample`, `EvaluationResult` | [3](#3) |
| Metrics System | `ragas.metrics` | `Metric`, `MetricWithLLM`, `Faithfulness`, `ContextPrecision`, etc. | [4](#4) |
| Prompt System | `ragas.prompt` | `PydanticPrompt`, `PromptMixin` | [5](#5) |
| LLM Integration | `ragas.llms` | `llm_factory()`, `InstructorLLM`, `InstructorBaseRagasLLM` | [6](#6) |
| Embedding Integration | `ragas.embeddings` | `embedding_factory()`, `BaseRagasEmbedding` | [6.3](#6.3) |
| Testset Generation | `ragas.testset` | `TestsetGenerator`, `KnowledgeGraph`, synthesizers | [7](#7) |
| Framework Integrations | `ragas.integrations` | LangChain, LlamaIndex wrappers | [8](#8) |
| Advanced Features | `ragas.callbacks`, `ragas._analytics` | `CostCallbackHandler`, `AnalyticsBatcher` | [9](#9) |

Sources: [CLAUDE.md:135-178](), [mkdocs.yml:10-176](), [pyproject.toml:1-97]()

---

## Repository Layout

```
/
├── src/ragas/            # Main package source
│   └── experimental/     # Experimental features (ragas.experimental)
├── tests/
│   ├── unit/             # Unit tests (pytest)
│   └── e2e/              # End-to-end tests
├── examples/             # ragas-examples installable package
├── docs/                 # MkDocs documentation source
├── pyproject.toml        # Build config, dependencies, CLI entry point
└── Makefile              # Developer commands
```

The entry point for the CLI is declared in [pyproject.toml:90-91]() as `ragas = "ragas.cli:app"`. Experimental features are exposed under the `ragas.experimental` namespace and live in `src/ragas/experimental/`.

Sources: [CLAUDE.md:138-151](), [CONTRIBUTING.md:58-76](), [pyproject.toml:84-91]()

---

## Key Dependencies

Ragas has the following mandatory runtime dependencies (declared in [pyproject.toml:6-29]()):

| Package | Role |
|---|---|
| `openai` | Default LLM provider; also used by `instructor` |
| `instructor` | Structured output generation from LLMs |
| `pydantic` | Data validation for samples, prompts, and metric outputs |
| `langchain` / `langchain-core` | LangChain integration and default LLM wrapper compatibility |
| `datasets` | HuggingFace dataset I/O for `EvaluationDataset` |
| `networkx` | Knowledge graph construction for testset generation |
| `nest-asyncio` | Async evaluation in Jupyter notebooks |
| `tiktoken` | Token counting for cost tracking |

Optional extras (`ragas[all]`) add support for `sentence-transformers`, `nltk`, `rouge_score`, `pandas`, `llama_index`, and others.

Sources: [pyproject.toml:6-52]()

---

## Analytics and Privacy

Ragas collects minimal anonymous usage telemetry via `ragas._analytics` (`AnalyticsBatcher`, `EvaluationEvent`, `TestsetGenerationEvent`). No personal or company-identifying data is collected. To opt out, set the environment variable `RAGAS_DO_NOT_TRACK=true`.

Sources: [README.md:174-183]()

---

