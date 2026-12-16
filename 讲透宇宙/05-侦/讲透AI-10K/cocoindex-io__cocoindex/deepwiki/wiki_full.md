# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [README.md](README.md)
- [docs/src/content/docs/common_resources/rate_limiting.mdx](docs/src/content/docs/common_resources/rate_limiting.mdx)
- [docs/src/content/docs/getting_started/quickstart.mdx](docs/src/content/docs/getting_started/quickstart.mdx)
- [docs/src/content/example-posts/multi-codebase-summarization.md](docs/src/content/example-posts/multi-codebase-summarization.md)
- [docs/src/content/example-posts/pdf-to-markdown.md](docs/src/content/example-posts/pdf-to-markdown.md)
- [docs/src/data/docs-sidebar.ts](docs/src/data/docs-sidebar.ts)
- [docs/src/data/section-grids.ts](docs/src/data/section-grids.ts)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



CocoIndex is a data transformation framework designed for AI applications that require continuously fresh context from diverse data sources [README.md:18-22](). It allows users to declare transformations using a **Target = F(Source)** mental model [docs/src/content/example-posts/multi-codebase-summarization.md:31-33](), where the engine automatically handles incremental processing, change detection, and state reconciliation [pyproject.toml:8-10]().

As a parent page, this overview provides a high-level introduction to CocoIndex, its architecture, and core programming concepts. For detailed implementation guides and tutorials, see our child pages:
- **Getting Started**: Installation via `pip`/`uv` with optional dependencies, the quickstart tutorial, project scaffolding via CLI, and first pipeline walkthrough. For details, see [Getting Started](#1.1).
- **Documentation Site**: Documentation infrastructure using the Astro site, layouts, sidebar/section-grid data, content collections, and release workflows. For details, see [Documentation Site](#1.2).

For broader details about architecture and core programming abstractions, see:
- Architecture and internals: [Architecture Overview](#2)
- Core programming model: [Core Programming Model](#3)

Sources: [pyproject.toml:8-10](), [README.md:18-22](), [docs/src/content/example-posts/multi-codebase-summarization.md:31-33]()

## Purpose and Mental Model

CocoIndex addresses the complexity of maintaining AI indices (vector stores, knowledge graphs, search databases) by moving away from imperative ETL scripts toward a declarative, state-driven paradigm.

### The Mental Model: Target = F(Source)
The framework treats your data pipeline like a reactive spreadsheet or UI framework:
- **Spreadsheets**: You declare formulas; cells recompute automatically when inputs change.
- **React**: You declare UI as a function of state; the runtime updates the DOM to match.
- **CocoIndex**: You declare **Target States** (what should exist in your downstream store) as a function of your source data. The engine computes the delta ($\Delta$) and synchronizes minimal inserts, updates, and deletes [README.md:18-22](), [docs/src/content/example-posts/multi-codebase-summarization.md:31-33]().

Sources: [README.md:18-22](), [docs/src/content/example-posts/multi-codebase-summarization.md:31-33]()

## Key Features

| Feature | Technical Implementation |
|:---|:---|
| **Incremental Processing** | Only the $\Delta$ (delta) is reprocessed on changes using LMDB-backed fingerprinting and stable key tracking. |
| **Declarative Sync** | Users define the desired state; CocoIndex handles the `INSERT`/`UPDATE`/`DELETE` lifecycle. |
| **Logic Change Detection** | The engine detects changes in Python code via AST fingerprinting and triggers re-indexing. |
| **Hybrid Engine** | A high-performance Rust core exposed via PyO3 bindings with a developer-friendly Python SDK. |
| **Live Mode** | Real-time updates for streaming sources like Kafka or file watchers. |

Sources: [pyproject.toml:59-63](), [README.md:18-22]()

## System Architecture

CocoIndex utilizes a multi-layered hybrid architecture where Python defines user-facing application logic and Rust manages high-concurrency execution, memory management, and state persistence.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Python Layer (SDK) [python/cocoindex/]"
        App["App [python/cocoindex/_internal/app.py]"]
        ProcComp["Processing Component [python/cocoindex/_internal/api.py]"]
        CocoFn["@coco.fn [python/cocoindex/_internal/function.py]"]
    end

    subgraph "Rust Layer (Core Engine) [rust/]"
        CoreEngine["Core Engine [rust/core/src/engine/]"]
        LMDB["State Store (LMDB) [rust/core/src/state/]"]
        Fingerprinter["Fingerprinter [rust/utils/src/fingerprint/]"]
    end

    subgraph "External Systems"
        Source["Sources (AmazonS3, GoogleDrive, LocalFS)"]
        Target["Targets (Postgres, Qdrant, LanceDB)"]
    end

    Source --> App
    App --> ProcComp
    ProcComp --> CocoFn
    CocoFn <--> CoreEngine
    CoreEngine --> LMDB
    CoreEngine --> Fingerprinter
    ProcComp --> Target
```
Sources: [README.md:18-22](), [pyproject.toml:59-63]()

### Code Entity Space Mapping

The following diagram bridges natural language concepts to their exact code entities across the Python SDK, PyO3 FFI layer, and the Rust core engine.

```mermaid
graph LR
    subgraph "User Code Space"
        U_App["coco.App"]
        U_Fn["@coco.fn"]
        U_Mount["coco.mount()"]
    end

    subgraph "Internal Python API [python/cocoindex/_internal/]"
        API_App["App [app.py]"]
        API_Ctx["ComponentContext [component_ctx.py]"]
        API_Tgt["TargetState [target_state.py]"]
    end

    subgraph "Rust FFI [rust/py/]"
        PyO3["PyO3 Bindings [rust/py/src/lib.rs]"]
    end

    subgraph "Rust Core Engine [rust/core/]"
        R_Engine["Engine [rust/core/src/engine/mod.rs]"]
        R_State["LMDB State [rust/core/src/state/mod.rs]"]
    end

    U_App --> API_App
    U_Mount --> API_Ctx
    API_App --> PyO3
    API_Ctx --> PyO3
    PyO3 --> R_Engine
    R_Engine --> R_State
    API_Tgt -.-> R_Engine
```
Sources: [pyproject.toml:59-66]()

## Core Programming Entities

### 1. App
The `App` is the top-level unit of execution. It bundles the main transformation logic, source directories, and configuration settings. When executed via the CLI (`cocoindex update`), it triggers the root processing component [docs/src/content/example-posts/multi-codebase-summarization.md:107-113]().
- **Python Module:** `python/cocoindex/_internal/app.py`
- **Key Operations:** `app.update()`, `app.setup()`, `app.drop()`

### 2. Processing Component
A unit of execution that owns a set of target states and isolates errors. It is identified by a stable **Component Path** (e.g., `project/my_project`). If a component path disappears in a subsequent run, CocoIndex automatically removes all target states associated with it [docs/src/content/example-posts/multi-codebase-summarization.md:157-175]().
- **Python Module:** `python/cocoindex/_internal/component_ctx.py`
- **Key Functions:** `coco.mount()`, `coco.use_mount()`, `coco.mount_each()` [docs/src/content/example-posts/pdf-to-markdown.md:92]()

### 3. Target State
A declarative description of what should exist in an external system. Users do not manually issue `INSERT` or `DELETE` statements; instead, they declare rows or files using helpers like `declare_row()` or `declare_file()` [docs/src/content/example-posts/pdf-to-markdown.md:133]().
- **Python Module:** `python/cocoindex/_internal/target_state.py`
- **Abstractions:** `TableTarget`, `DirTarget`, `CollectionTarget`

### 4. Memoized Functions (@coco.fn)
Functions decorated with `@coco.fn(memo=True)` cache execution outputs. The engine tracks input arguments, Python AST fingerprinting for logic changes, and context dependencies. If none change, execution is skipped [docs/src/content/example-posts/pdf-to-markdown.md:124-131]().
- **Python Module:** `python/cocoindex/_internal/function.py`

Sources: [docs/src/content/example-posts/multi-codebase-summarization.md:107-175](), [docs/src/content/example-posts/pdf-to-markdown.md:92-133]()

## Build and Runtime Environment

CocoIndex is built as a hybrid Python package with a native Rust extension module.
- **Build Tool:** `maturin` manages PyO3 compilation and package wheel generation [pyproject.toml:1-3]().
- **Python Support:** Supports Python versions `3.11` through `3.14`, including experimental free-threaded builds [pyproject.toml:11-36]().
- **CLI Entrypoint:** The `cocoindex` command-line utility administers pipeline lifecycles [pyproject.toml:56-57]().

Sources: [pyproject.toml:1-67]()

## Component Ecosystem

CocoIndex provides a rich suite of built-in connectors, storage integrations, and AI processing operations:
- **Sources:** Local File System, Amazon S3, Google Drive, PostgreSQL, Kafka, OCI Object Storage, and Azure Blob Storage [pyproject.toml:76-98]().
- **Processing Operations:** Text chunking (`RecursiveSplitter`), embeddings (`SentenceTransformerEmbedder`, `LiteLLMEmbedder`), and entity resolution [pyproject.toml:72-74](), [pyproject.toml:99-104]().
- **Target Stores:** PostgreSQL (pgvector), Qdrant, LanceDB, Neo4j, FalkorDB, SurrealDB, Apache Doris, BigQuery, Snowflake, SQLite (sqlite-vec), Turbopuffer, Valkey, and zvec [pyproject.toml:75-98]().

Sources: [pyproject.toml:71-139]()

## Getting Started and Documentation

For practical guides on installing CocoIndex and writing your first incremental pipeline, proceed to child page [Getting Started](#1.1). For details on the Astro documentation site infrastructure, see child page [Documentation Site](#1.2).

Sources: [docs/src/data/docs-sidebar.ts:23-33]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [README.md](README.md)
- [context7.json](context7.json)
- [docs/src/content/docs/cli.mdx](docs/src/content/docs/cli.mdx)
- [docs/src/content/docs/getting_started/installation.mdx](docs/src/content/docs/getting_started/installation.mdx)
- [docs/src/content/docs/getting_started/quickstart.mdx](docs/src/content/docs/getting_started/quickstart.mdx)
- [docs/src/content/example-posts/multi-codebase-summarization.md](docs/src/content/example-posts/multi-codebase-summarization.md)
- [docs/src/content/example-posts/pdf-to-markdown.md](docs/src/content/example-posts/pdf-to-markdown.md)
- [python/cocoindex/__init__.py](python/cocoindex/__init__.py)
- [python/cocoindex/_internal/inspect_api.py](python/cocoindex/_internal/inspect_api.py)
- [python/cocoindex/cli.py](python/cocoindex/cli.py)
- [python/tests/cli/test_cli.py](python/tests/cli/test_cli.py)
- [rust/py/src/inspect.rs](rust/py/src/inspect.rs)
- [skills/cocoindex/SKILL.md](skills/cocoindex/SKILL.md)
- [skills/cocoindex/references/api_reference.md](skills/cocoindex/references/api_reference.md)
- [skills/cocoindex/references/connectors.md](skills/cocoindex/references/connectors.md)
- [skills/cocoindex/references/patterns.md](skills/cocoindex/references/patterns.md)
- [skills/cocoindex/references/setup_database.md](skills/cocoindex/references/setup_database.md)
- [skills/cocoindex/references/setup_project.md](skills/cocoindex/references/setup_project.md)

</details>



## Purpose and Scope
This page covers the initial setup, installation methods (`pip`/`uv`), project scaffolding via `cocoindex init`, and a complete walkthrough of your first incremental indexing pipeline using CocoIndex. It details how the Python SDK and Rust execution engine interact to deliver high-performance, delta-only updates.

Sources: [skills/cocoindex/SKILL.md:35-44](), [docs/src/content/docs/getting_started/quickstart.mdx:14-38]()

---

## Installation

CocoIndex packages its core incremental engine in Rust with a Python FFI layer (`PyO3`), allowing developers to define data transformation pipelines entirely in native Python while benefiting from high-performance Rust execution.

### Package Managers and Extras

You can install CocoIndex using either `pip` or `uv` (recommended for faster dependency resolution and reproducible environments).

```bash
# Standard installation via pip
pip install -U cocoindex

# Recommended installation via uv
uv pip install -U cocoindex
```

Depending on your integration targets (vector stores, document parsers, or LLM clients), you may need to install specific connector dependencies:

| Use Case | Recommended Packages | Example Install Command |
| :--- | :--- | :--- |
| **Vector Embeddings & Search** | `sentence-transformers`, `asyncpg`, `lancedb`, `qdrant-client` | `uv pip install cocoindex sentence-transformers asyncpg` |
| **Document Processing** | `docling`, `pydantic>=2.0` | `uv pip install cocoindex docling` |
| **LLM-Based Extraction** | `litellm`, `instructor`, `pydantic>=2.0` | `uv pip install cocoindex litellm instructor` |
| **Streaming / Message Brokers**| `confluent-kafka` | `uv pip install cocoindex confluent-kafka` |

Sources: [README.md:29-32](), [skills/cocoindex/references/setup_project.md:18-92](), [docs/src/content/docs/getting_started/quickstart.mdx:34-38]()

---

## Project Scaffolding via `coco init`

To bootstrap a new CocoIndex project with pre-configured boilerplate files (`main.py`, `pyproject.toml`, and `README.md`), use the CLI initialization command:

```bash
cocoindex init my-project
cd my-project
```

The generated `main.py` binds the internal LMDB state store path (`builder.settings.db_path`) within an environment lifespan configuration, ensuring state persistence across execution runs.

Sources: [skills/cocoindex/SKILL.md:35-45](), [docs/src/content/docs/cli.mdx:86-110]()

---

## First Pipeline Walkthrough: PDF to Markdown

This walkthrough builds an application that monitors a local directory for PDF files, converts each file into Markdown using Docling, and syncs the output files to a target directory [docs/src/content/docs/getting_started/quickstart.mdx:14-25]().

### Diagram: Architecture Mapping (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        App[/"Top-Level App Runner"/] --> MainFn[/"Main Orchestration Loop"/]
        MainFn --> FileComp[/"File Processing Component"/]
        FileComp --> TargetState[/"Declarative Target State"/]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AppNode["coco.App(name, app_main, ...)"] --> FnNode["@coco.fn async def app_main()"]
        FnNode --> MountNode["await coco.mount_each()"]
        MountNode --> ProcNode["@coco.fn(memo=True) process_file()"]
        ProcNode --> TargetNode["localfs.declare_file()"]
    end

    App -.-> AppNode
    MainFn -.-> FnNode
    FileComp -.-> ProcNode
    TargetState -.-> TargetNode
```

Sources: [docs/src/content/docs/getting_started/quickstart.mdx:60-150]()

### Pipeline Code Implementation

Create a file named `main.py` containing the complete pipeline definition:

```python
import pathlib

import cocoindex as coco
from cocoindex.connectors import localfs
from cocoindex.resources.file import PatternFilePathMatcher
from docling.datamodel.accelerator_options import AcceleratorDevice, AcceleratorOptions
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

_pipeline_options = PdfPipelineOptions(
    accelerator_options=AcceleratorOptions(device=AcceleratorDevice.CPU)
)
_converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=_pipeline_options)
    }
)

@coco.fn(memo=True)
def process_file(
    file: localfs.File,
    outdir: pathlib.Path,
) -> None:
    """Convert a single PDF file to Markdown and declare the output file target."""
    markdown = _converter.convert(
        file.file_path.resolve()
    ).document.export_to_markdown()
    outname = file.file_path.path.stem + ".md"
    localfs.declare_file(outdir / outname, markdown, create_parent_dirs=True)

@coco.fn
async def app_main(sourcedir: pathlib.Path, outdir: pathlib.Path) -> None:
    """Walk through source directory and fan out components per PDF file."""
    files = localfs.walk_dir(
        sourcedir,
        recursive=True,
        path_matcher=PatternFilePathMatcher(included_patterns=["**/*.pdf"]),
    )
    await coco.mount_each(process_file, files.items(), outdir)

app = coco.App(
    "PdfToMarkdown",
    app_main,
    sourcedir=pathlib.Path("./pdf_files"),
    outdir=pathlib.Path("./out"),
)
```

Sources: [docs/src/content/docs/getting_started/quickstart.mdx:78-149]()

---

## Execution and Incremental Processing

### Diagram: Incremental Data Flow and State Reconciliation

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Execution Flow"]
        Scan["Scan Source Directory"] --> CheckMemo["Check LMDB Memoization & Fingerprint"]
        CheckMemo -->|Changed / New| Exec["Execute Transformation & Embeddings"]
        CheckMemo -->|Unchanged| Skip["Skip Component Execution"]
        Exec --> Reconcile["Reconcile Declarative Target States"]
        Skip --> Reconcile
    end

    subgraph CodeEntitySpace ["Engine & Storage Entities"]
        Scan -.-> Walk["localfs.walk_dir()"]
        CheckMemo -.-> StateStore["LMDB State Store (core::_core)"]
        Exec -.-> Decorator["@coco.fn(memo=True)"]
        Reconcile -.-> Target["localfs.declare_file()"]
    end
```

Sources: [python/cocoindex/cli.py:62-96](), [docs/src/content/docs/getting_started/quickstart.mdx:154-205]()

### Running Commands

Execute your pipeline using the `cocoindex` CLI [docs/src/content/docs/cli.mdx:10-12]:

```bash
# 1. Run initial catch-up synchronization
cocoindex update main.py

# 2. Inspect application stable paths and tracked components
cocoindex show main.py --tree

# 3. Drop all target states and clear internal engine state
cocoindex drop main.py -f
```

- **`cocoindex update main.py`**: Discovers apps, scans sources, checks memoization caches in LMDB, executes changed components, and syncs target states [docs/src/content/docs/cli.mdx:170-194].
- **`cocoindex show main.py --tree`**: Visualizes the hierarchical component structure and stable path mappings stored in the underlying database [docs/src/content/docs/cli.mdx:139-166].
- **`cocoindex drop main.py -f`**: Reverts all external target state changes (e.g., removing generated files or dropping tables) and purges internal tracking metadata [docs/src/content/docs/cli.mdx:57-83].

Sources: [docs/src/content/docs/cli.mdx:57-195](), [docs/src/content/docs/getting_started/quickstart.mdx:154-206]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.lycheeignore](.lycheeignore)
- [docs/astro.config.mjs](docs/astro.config.mjs)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/scripts/check-agent-output.mjs](docs/scripts/check-agent-output.mjs)
- [docs/scripts/remark-admonitions.mjs](docs/scripts/remark-admonitions.mjs)
- [docs/scripts/remark-link-checker.mjs](docs/scripts/remark-link-checker.mjs)
- [docs/src/components/Foot.astro](docs/src/components/Foot.astro)
- [docs/src/components/MobileSheet.astro](docs/src/components/MobileSheet.astro)
- [docs/src/components/Tabs.astro](docs/src/components/Tabs.astro)
- [docs/src/components/Toc.astro](docs/src/components/Toc.astro)
- [docs/src/components/Topbar.astro](docs/src/components/Topbar.astro)
- [docs/src/components/examples/ExampleCard.astro](docs/src/components/examples/ExampleCard.astro)
- [docs/src/consts.ts](docs/src/consts.ts)
- [docs/src/content/docs/programming_guide/core_concepts.mdx](docs/src/content/docs/programming_guide/core_concepts.mdx)
- [docs/src/data/docs-meta.json](docs/src/data/docs-meta.json)
- [docs/src/data/examples.ts](docs/src/data/examples.ts)
- [docs/src/data/review-meta.ts](docs/src/data/review-meta.ts)
- [docs/src/layouts/DocsLayout.astro](docs/src/layouts/DocsLayout.astro)
- [docs/src/lib/fence.mjs](docs/src/lib/fence.mjs)
- [docs/src/lib/raw-markdown.ts](docs/src/lib/raw-markdown.ts)
- [docs/src/pages/404.astro](docs/src/pages/404.astro)
- [docs/src/pages/examples/[slug].astro](docs/src/pages/examples/[slug].astro)
- [docs/src/pages/examples/index.astro](docs/src/pages/examples/index.astro)
- [docs/src/pages/index.astro](docs/src/pages/index.astro)
- [docs/src/styles/globals.css](docs/src/styles/globals.css)
- [examples/conversation_to_knowledge/README.md](examples/conversation_to_knowledge/README.md)

</details>



The documentation site for CocoIndex resides in the `docs/` directory and is built using Astro [docs/package.json:1-35](). It serves technical documentation, interactive example walkthroughs, structured metadata catalogues, and machine-readable agent artifacts (`llms.txt`, `skill.md`, and raw Markdown twins) [docs/scripts/check-agent-output.mjs:1-72](). This section details the site's Astro configuration, layout architecture, content collections, remark transformation pipeline, and automated build verification checks.

---

## Astro Configuration and Build Setup

The site configuration is centralized in `docs/astro.config.mjs` [docs/astro.config.mjs:1-71](). It defines the deployment base URL (`/docs`), enforces directory formatting with mandatory trailing slashes, and wires MDX integration with a custom remark plugin pipeline [docs/astro.config.mjs:1-60]().

Key configuration behaviors include:
- **Base URL & Routing**: `site: 'https://cocoindex.io'` and `base: '/docs'` [docs/astro.config.mjs:36-37]().
- **Trailing Slashes**: `trailingSlash: 'always'` ensures every page resolves to `<slug>/index.html`, canonicalizing URLs and aligning with the `remark-link-checker` rewriting logic [docs/astro.config.mjs:32-47]().
- **Environment Prefixes**: `vite.envPrefix` exposes `VITE_`, `PUBLIC_`, and `COCOINDEX_` variables to `import.meta.env` in Astro frontmatter [docs/astro.config.mjs:68-70]().
- **Design System Integration**: Shared CSS tokens, font definitions, and typography primitives are imported from `@cocoindex/brand` [docs/src/styles/globals.css:1-20]().

```mermaid
title "Astro Configuration and Build Pipeline"
graph TD
    subgraph NaturalLanguageSpace ["Documentation Source Space"]
        MDX["MDX Files & Content Collections"]
        DATA["Catalogues (examples.ts & docs-sidebar.ts)"]
    end

    subgraph CodeEntitySpace ["Astro Build Engine (astro.config.mjs)"]
        CONFIG["astro.config.mjs"]
        PLUGINS["remarkPlugins (remarkDirective, remarkAdmonitions, remarkMermaid, remarkCodeTitles, remarkLinkChecker)"]
        SHIKI["shikiConfig (cocoindexCodeTheme)"]
    end

    subgraph OutputSpace ["Static Artifacts & dist/"]
        HTML["Rendered HTML Pages"]
        MDTWINS["Raw .md Twins & llms.txt"]
    end

    MDX --> PLUGINS
    DATA --> CONFIG
    CONFIG --> PLUGINS
    PLUGINS --> SHIKI
    SHIKI --> HTML
    HTML --> MDTWINS
```

Sources: [docs/package.json:1-35](), [docs/astro.config.mjs:1-71](), [docs/src/styles/globals.css:1-20]()

---

## Layout Architecture and Component Hierarchy

Pages across the documentation site utilize `DocsLayout.astro` [docs/src/layouts/DocsLayout.astro:1-143]() for standard guide pages and specialized wrappers like `src/pages/examples/[slug].astro` for walkthroughs [docs/src/pages/examples/[slug].astro:1-143](). 

`DocsLayout.astro` manages:
- **Metadata and Schema.org Structured Data**: Injects `TechArticle` and `BreadcrumbList` JSON-LD objects derived from sidebar traversal functions (`findPath`) [docs/src/layouts/DocsLayout.astro:95-142]().
- **Intro Meta Strips**: Renders estimated time, language requirements, package versions, and last-reviewed timestamps from `review-meta` [docs/src/layouts/DocsLayout.astro:55-68]().
- **AI Integration Context**: Generates deep links for ChatGPT and Claude with preloaded prompts pointing to raw Markdown twins (`mdAbs`), alongside command snippets for installing the CocoIndex coding skill [docs/src/layouts/DocsLayout.astro:73-92]().
- **Top Navigation and Shell**: Incorporates `Topbar.astro` [docs/src/components/Topbar.astro:1-23](), `MobileSheet.astro`, and `Toc.astro` [docs/src/layouts/DocsLayout.astro:4-8]().

```mermaid
title "Layout Rendering Flow (DocsLayout.astro)"
graph TD
    subgraph NaturalLanguageSpace ["Page Request Space"]
        REQ["Route Slug & Frontmatter Data"]
    end

    subgraph CodeEntitySpace ["DocsLayout Component Pipeline"]
        FIND["findPath() Sidebar Traversal"]
        LD["JSON-LD Schema Generation (TechArticle & BreadcrumbList)"]
        AI["AI Context Generation (chatgptHref & claudeHref)"]
        TOP["Topbar.astro & MobileSheet.astro"]
    end

    subgraph OutputSpace ["HTML Output Stream"]
        DOCPAGE["Final Rendered HTML Document"]
    end

    REQ --> FIND
    FIND --> LD
    REQ --> AI
    LD --> TOP
    AI --> TOP
    TOP --> DOCPAGE
```

Sources: [docs/src/layouts/DocsLayout.astro:1-143](), [docs/src/components/Topbar.astro:1-23]()

---

## Data Catalogues and Example-Post Content Collections

Example walkthroughs are driven by structured metadata catalogues in `src/data/examples.ts` [docs/src/data/examples.ts:1-159]() combined with Astro content collections (`examplePosts`) [docs/src/pages/examples/[slug].astro:1-94]().

- **`src/data/examples.ts`**: Defines `ExampleCard` structures, categories (`search`, `ingest`, `llm`, `agents`, `image`), metadata tags (`src`, `tgt`, `llm`, `ops`, `lvl`), and source repository mappings (`sourceSlug`) [docs/src/data/examples.ts:10-32]().
- **Listing Page (`src/pages/examples/index.astro`)**: Renders filtering controls, category sections, statistical headers, and structured `CollectionPage` items [docs/src/pages/examples/index.astro:1-135]().
- **Detail Pages (`src/pages/examples/[slug].astro`)**: Fetches markdown body content via `getEntry('examplePosts', slug!)`, renders content streams, and builds dedicated breadcrumbs [docs/src/pages/examples/[slug].astro:46-95]().

```mermaid
title "Example Catalog and Content Collection Pipeline"
graph TD
    subgraph NaturalLanguageSpace ["Example Source Space"]
        POSTS["src/content/example-posts/<slug>.md"]
        META["src/data/examples.ts (ExampleCard[])"]
    end

    subgraph CodeEntitySpace ["Astro Content API & Pages"]
        LIST["src/pages/examples/index.astro"]
        DETAIL["src/pages/examples/[slug].astro"]
        GET["getEntry('examplePosts', slug!) & render()"]
    end

    subgraph OutputSpace ["Rendered Example View"]
        HTMLVIEW["/docs/examples/<slug>/ HTML & .md Twin"]
    end

    POSTS --> GET
    META --> LIST
    META --> DETAIL
    GET --> DETAIL
    LIST --> HTMLVIEW
    DETAIL --> HTMLVIEW
```

Sources: [docs/src/data/examples.ts:1-159](), [docs/src/pages/examples/[slug].astro:1-143](), [docs/src/pages/examples/index.astro:1-135]()

---

## Remark Plugins and Link Resolution Pipeline

The remark transformation pipeline defined in `astro.config.mjs` executes sequential AST transformations across Markdown and MDX files [docs/astro.config.mjs:27-33]():

1. `remarkDirective`: Parses generic block and inline directives (`:::`) [docs/astro.config.mjs:28]().
2. `remarkAdmonitions`: Transforms directives into styled callout containers [docs/astro.config.mjs:29]().
3. `remarkMermaid`: Extracts mermaid codeblocks and delegates rendering to `@cocoindex/brand/remark-mermaid` [docs/astro.config.mjs:8]().
4. `remarkCodeTitles`: Injects file title headers into fenced code blocks [docs/astro.config.mjs:7]().
5. `remarkLinkChecker`: Validates relative links and rewrites them into absolute hrefs (`/docs/<slug>/`) to compensate for directory-based formatting [docs/astro.config.mjs:19-32]().

Sources: [docs/astro.config.mjs:1-71]()

---

## Build Verification and Agent Artifact Checks

Post-build verification is executed by `scripts/check-agent-output.mjs` [docs/scripts/check-agent-output.mjs:1-153](). Triggered after `astro build` [docs/package.json:1-11](), this verification script enforces strict synchronization contracts between documentation source files and emitted distribution artifacts [docs/scripts/check-agent-output.mjs:1-7]`():

- **Artifact Presence**: Verifies existence of `llms.txt`, `llms-full.txt`, `skill.md`, and all required skill companion markdown files under `dist/references/` [docs/scripts/check-agent-output.mjs:33-42]().
- **Markdown Twins**: Asserts that every documentation source file and example post has a corresponding `.md` twin generated in `dist/` [docs/scripts/check-agent-output.mjs:54-72]().
- **Sanity & Fence Preservation**: Scans generated markdown files for leaked NUL sentinel bytes, unconverted MDX comments (`{/*`), raw directive markers (`:::`), and ensures fenced code blocks survive conversion verbatim [docs/scripts/check-agent-output.mjs:82-118]().
- **Environment Variable Parity**: Validates that example `.env.example` template files contain a superset of keys present in tracked `.env` files to prevent runtime configuration drops [docs/scripts/check-agent-output.mjs:122-149]().

```mermaid
title "Post-Build Verification Workflow (check-agent-output.mjs)"
graph TD
    subgraph NaturalLanguageSpace ["Source Documentation & Env Files"]
        DOCSRC["src/content/docs/ & src/content/example-posts/"]
        ENVSRC["examples/<dir>/.env & .env.example"]
    end

    subgraph CodeEntitySpace ["Verification Engine (check-agent-output.mjs)"]
        BUILD["astro build"]
        CHECK["scripts/check-agent-output.mjs"]
        FENCES["survivingFences() & envKeys() validation"]
    end

    subgraph OutputSpace ["Distribution & Errors"]
        DIST["dist/ (llms.txt, skill.md, .md twins)"]
        ERR["Build Failure on Drift / Missing Artifacts"]
    end

    DOCSRC --> BUILD
    ENVSRC --> CHECK
    BUILD --> DIST
    DIST --> CHECK
    CHECK --> FENCES
    FENCES --> ERR
```

Sources: [docs/package.json:1-35](), [docs/scripts/check-agent-output.mjs:1-153]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [rust/core/Cargo.toml](rust/core/Cargo.toml)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/engine/mod.rs](rust/core/src/engine/mod.rs)
- [rust/core/src/prelude.rs](rust/core/src/prelude.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/py/Cargo.toml](rust/py/Cargo.toml)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/prelude.rs](rust/py/src/prelude.rs)
- [rust/utils/Cargo.toml](rust/utils/Cargo.toml)
- [rust/utils/src/lib.rs](rust/utils/src/lib.rs)
- [rust/utils/src/retryable.rs](rust/utils/src/retryable.rs)

</details>



This page describes CocoIndex's high-level architecture, including its three-tier design, Python-Rust hybrid implementation, and how components relate. 

CocoIndex is structured around a declarative model where data flows through processing components and target states are reconciled incrementally [rust/core/src/engine/execution.rs:87-115](). For details on the Python SDK package layout and common types, see [Python SDK Overview](#2.1). For information on the Rust core engine, memoization, and state management, see [Rust Engine Internals](#2.2). For pure Rust pipeline development, see [Rust SDK](#2.3).

## Three-Tier Architecture

CocoIndex is organized into three distinct layers that separate user-facing declarative APIs from high-performance execution.

### Layer 1: User Interface & Python API
The top layer provides the declarative programming model where users specify the relationship between sources and targets. Key entry points include the `App` class `[rust/core/src/engine/app.rs:87-107]()` and processing components `[rust/core/src/engine/component.rs:63-76]()`.

### Layer 2: Python SDK (Abstractions)
The middle layer implements high-level abstractions, managing component lifecycles, context sharing, and orchestration. For a deeper dive, see [Python SDK Overview](#2.1).

### Layer 3: Rust Engine (Execution)
The bottom layer provides high-performance execution through a Rust implementation exposed via PyO3. It handles change detection, memoization caching via LMDB, and atomic target state reconciliation. For details, see [Rust Engine Internals](#2.2).

Title: "Three-Tier Architecture Component Map"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PythonApp["Python App & Decorators"]
        PythonSDK["Python SDK Abstractions"]
    end

    subgraph "CodeEntitySpace"
        AppClass["App<br/>rust/core/src/engine/app.rs:87"]
        ComponentTrait["ComponentProcessor<br/>rust/core/src/engine/component.rs:63"]
        AppContextStruct["AppContext<br/>rust/core/src/engine/context.rs:68"]
        AppStoreStruct["AppStore<br/>rust/core/src/state_store/mod.rs"]
    end

    PythonApp --> AppClass
    PythonSDK --> ComponentTrait
    ComponentTrait --> AppContextStruct
    AppContextStruct --> AppStoreStruct
```
Sources: [rust/core/src/engine/app.rs:87-107](), [rust/core/src/engine/component.rs:63-76](), [rust/core/src/engine/context.rs:68-78]()

---

## Python-Rust Integration via Maturin

CocoIndex bridges Python and Rust using **Maturin**, which compiles the Rust workspace `[Cargo.toml:1-12]()` into a native Python extension module named `cocoindex._internal.core`. 

The PyO3 binding layer `[rust/py/src/component.rs:42-67]()` connects Python callbacks and asynchronous execution loops to the Tokio-powered Rust core engine `[rust/core/src/engine/app.rs:155-176]()`. For details on the FFI layer, build configuration, and ABI3 interface, see [PyO3 Integration and Build System](#2.2.1).

Title: "Python-Rust Hybrid Integration Architecture"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PythonCallbacks["Python Processing Callbacks"]
    end

    subgraph "CodeEntitySpace"
        PyProcessor["PyComponentProcessor<br/>rust/py/src/component.rs:42"]
        RustEngine["ComponentProcessor<br/>rust/core/src/engine/component.rs:63"]
        TokioRuntime["Tokio Runtime<br/>rust/core/src/engine/runtime.rs"]
    end

    PythonCallbacks --> PyProcessor
    PyProcessor --> RustEngine
    RustEngine --> TokioRuntime
```
Sources: [Cargo.toml:1-12](), [rust/core/src/engine/component.rs:63-76](), [rust/py/src/component.rs:42-67]()

---

## Data Flow and Incremental Processing

Data flows through processing components identified by a `StablePath` [rust/core/src/engine/execution.rs:98-100](). The engine uses fingerprinting and LMDB storage (`db_schema.rs`) to detect logic or input changes [rust/core/src/state/db_schema.rs:64-91]().

If cached memoization entries are valid, re-processing is skipped; otherwise, the component executes and reconciles target states atomically [rust/core/src/engine/execution.rs:87-115]().

Sources: [rust/core/src/engine/execution.rs:87-115](), [rust/core/src/state/db_schema.rs:64-91]()

---

## Summary of Child Pages

- **[Python SDK Overview](#2.1)** — Package layout, common types (`StableKey`, `Symbol`), and async/sync API composition.
- **[Rust Engine Internals](#2.2)** — Core engine execution lifecycle, memoization fingerprinting, LMDB layout, and target state reconciliation.
- **[Rust SDK](#2.3)** — Native Rust SDK (`rust/sdk/cocoindex`), `cocoindex_macros` proc-macros, and pure Rust pipeline authoring.

---

# Page: Python SDK Overview

# Python SDK Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/product_recommendation/.env.example](examples/product_recommendation/.env.example)
- [examples/slides_to_speech/.env.example](examples/slides_to_speech/.env.example)
- [examples/slides_to_speech/.gitignore](examples/slides_to_speech/.gitignore)
- [examples/slides_to_speech/README.md](examples/slides_to_speech/README.md)
- [examples/slides_to_speech/main.py](examples/slides_to_speech/main.py)
- [examples/slides_to_speech/pyproject.toml](examples/slides_to_speech/pyproject.toml)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/datatype.py](python/cocoindex/_internal/datatype.py)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/engine_object.py](python/cocoindex/engine_object.py)
- [python/cocoindex/resources/schema.py](python/cocoindex/resources/schema.py)
- [python/tests/core/test_datatype.py](python/tests/core/test_datatype.py)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)

</details>



The CocoIndex Python SDK provides a declarative interface for building data transformation pipelines. It bridges Python's high-level programming model with a high-performance Rust engine via PyO3, enabling incremental processing, change detection, and target state reconciliation. This page details the package layout, common types like `StableKey`, `Symbol`, and `StablePath`, and how asynchronous and synchronous APIs compose across the framework.

## Package Layout and Components

The SDK is organized into several key modules that separate core engine interfaces, data connectors, transformation operations, and internal Rust extensions.

| Module | Purpose | Key Entities |
| :--- | :--- | :--- |
| `cocoindex` | Public API entry point | `App`, `AppConfig`, `@coco.fn` [python/cocoindex/_internal/api.py:18-72]() |
| `cocoindex.connectors` | Source and Target implementations | `localfs`, `lancedb` [examples/slides_to_speech/main.py:36]() |
| `cocoindex.resources` | Shared infrastructure components | `ContextKey`, `Embedder`, `AuthRegistry` [python/cocoindex/_internal/api.py:80-111]() |
| `cocoindex.ops` | Built-in transformation primitives | `RecursiveSplitter`, `Chunk`, `PatternMatcher` [rust/py/src/lib.rs:157-165]() |
| `cocoindex._internal` | Rust extension and internal utilities | `core` (PyO3), `StablePath`, `Fingerprint` [python/cocoindex/_internal/core.pyi:39-62]() |

Sources: [python/cocoindex/_internal/api.py:18-72](), [rust/py/src/lib.rs:26-184]()

## Core Types and Identifiers

CocoIndex uses a hierarchical addressing system to track data and components across runs.

### StableKey and Symbol
A `StableKey` is a deterministic identifier used to construct paths. It supports multiple Python types that can be safely serialized and compared by the Rust engine.
*   **Supported Types**: `None`, `bool`, `int`, `str`, `bytes`, `uuid.UUID`, `Symbol`, and `tuple` of these types [python/cocoindex/_internal/api.py:45-55]().
*   **Symbol**: A specialized string-based key used for internal markers and named identifiers [python/cocoindex/_internal/core.pyi:39-45]().

### StablePath
A `StablePath` represents the unique location of a component or data item in the app's hierarchy. It is constructed by concatenating `StableKey` parts [python/cocoindex/_internal/core.pyi:54-62]().
*   **ROOT_PATH**: The base path for every application [python/cocoindex/_internal/api.py:132]().
*   **Implementation**: Wraps the Rust engine's path representation (`PyStablePath`), allowing the Python layer to pass component identities to the core [rust/py/src/lib.rs:119]().

**Diagram: Python Type to StableKey and Code Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_STR[""String Argument"" key]
        NL_INT[""Numeric Index"" key]
        NL_SYM[""Component Name Symbol"" key]
    end

    subgraph "PythonCodeEntities"
        PY_STR["str in python/cocoindex/_internal/api.py:45"]
        PY_INT["int in python/cocoindex/_internal/api.py:45"]
        PY_SYM["Symbol in python/cocoindex/_internal/api.py:56"]
    end

    subgraph "RustCoreSpace"
        R_KEY["StableKey Enum in rust/py/src/stable_path.rs"]
        R_STR["StableKey::Str"]
        R_INT["StableKey::Int"]
        R_SYM["StableKey::Symbol"]
        R_PATH["PyStablePath in python/cocoindex/_internal/core.pyi:54"]
    end

    NL_STR --> PY_STR
    NL_INT --> PY_INT
    NL_SYM --> PY_SYM

    PY_STR -- "extract" --> R_STR
    PY_INT -- "extract" --> R_INT
    PY_SYM -- "extract" --> R_SYM

    R_STR --> R_KEY
    R_INT --> R_KEY
    R_SYM --> R_KEY
    R_KEY --> R_PATH
```
Sources: [python/cocoindex/_internal/api.py:45-56](), [python/cocoindex/_internal/core.pyi:39-62](), [rust/py/src/lib.rs:119-120]()

## App and Lifecycle Management

The `App` class is the central orchestrator (`cocoindex._internal.app:App`) [python/cocoindex/_internal/app.py:184](). It manages the connection between Python transformation logic and the underlying Rust runtime (`core.App`) [rust/py/src/lib.rs:39]().

### App Initialization
When an `App` is created, it initializes the environment and prepares the engine for execution [python/cocoindex/_internal/app.py:184-203]().
*   **Constructor**: `App(name_or_config, main_fn, *args, **kwargs)` [python/cocoindex/_internal/app.py:196-203]().
*   **AppConfig**: Configures the app name, environment, and concurrency limits via `max_inflight_components` [python/cocoindex/_internal/app.py:177-182]().

### Update and Execution
Updates are performed via `app.update()`. This triggers the Rust engine's reconciliation loop.
*   **UpdateHandle**: A handle for a running update (`cocoindex._internal.app:UpdateHandle`) that provides access to stats and results. It is also `Awaitable` [python/cocoindex/_internal/app.py:52-57]().
*   **Progress Monitoring**: `show_progress(handle)` consumes a handle and prints real-time updates to stdout [python/cocoindex/_internal/app.py:162-175]().

**Diagram: App Update Execution Flow and Code Mapping**

```mermaid
sequenceDiagram
    participant NL as "User Invocation"
    participant PyApp as "App in python/cocoindex/_internal/app.py:184"
    participant UH as "UpdateHandle in python/cocoindex/_internal/app.py:52"
    participant RustCore as "core.UpdateHandle in rust/py/src/app.rs"
    participant WatchChan as "Watch Channel"

    NL->>PyApp: "app.update()"
    PyApp->>RustCore: "update_async(processor, args)"
    RustCore-->>UH: "init_coro"
    UH->>RustCore: "_ensure_started()"
    loop watch()
        UH->>RustCore: "changed()"
        RustCore-->>WatchChan: "notify_version"
        WatchChan-->>UH: "version"
        UH->>RustCore: "stats_snapshot()"
        RustCore-->>UH: "UpdateStats"
    end
    UH->>RustCore: "result()"
    RustCore-->>UH: "PyStoredValue"
    UH->>PyApp: "deserialized result"
```
Sources: [python/cocoindex/_internal/app.py:52-146](), [rust/py/src/lib.rs:39-43]()

## Sync and Async Composition

CocoIndex provides a dual API surface to accommodate both simple scripts and complex async applications [python/cocoindex/_internal/api.py:148-246]().

### Handling Async Results
The engine uses `UpdateHandle` to manage long-running operations.
*   **`watch()`**: An async iterator yielding `UpdateSnapshot` objects containing `UpdateStats` (adds, deletes, errors) [python/cocoindex/_internal/app.py:91-134]().
*   **`result()`**: Awaits the final completion and returns the deserialized Python result [python/cocoindex/_internal/app.py:135-142]().

### Component Processors
Transformation logic is encapsulated in `ComponentProcessor` objects, created via `ComponentProcessor.new_async` or `ComponentProcessor.new_sync` [python/cocoindex/_internal/core.pyi:79-94]().
*   **`use_mount`**: Mounts a dependent processing component and returns its result [python/cocoindex/_internal/api.py:183-234](). Re-executing the child requires re-executing the parent.
*   **`mount`**: Mounts a component that can refresh independently. Returns a `ComponentMountHandle` [python/cocoindex/_internal/api.py:151-180]().

Sources: [python/cocoindex/_internal/api.py:148-246](), [python/cocoindex/_internal/core.pyi:79-94]()

## Type Marshalling and Data Analysis

CocoIndex uses a custom serialization layer and type analysis to pass complex Python objects to the Rust engine [python/cocoindex/_internal/datatype.py:205-223]().

### Type Analysis
The `analyze_type_info` function inspects Python type hints to determine the schema for data persistence and change detection [python/cocoindex/_internal/datatype.py:205-233]().
*   **Supported Structures**: Dataclasses, Pydantic models, NamedTuples, and NumPy `NDArray` [python/cocoindex/_internal/datatype.py:60-63]().
*   **NumPy Integration**: Specifically handles `NDArray` with concrete dtypes like `float32`, `float64`, and `int64` [python/cocoindex/_internal/datatype.py:72-76]().

### Engine Object Dumping
`dump_engine_object` recursively converts Python objects into a format suitable for the engine (`cocoindex.engine_object:dump_engine_object`) [python/cocoindex/engine_object.py:16]().
*   **Conversions**: Handles `Enum` values, `timedelta` (as secs/nanos), and nested dictionaries/lists [python/cocoindex/engine_object.py:18-55]().
*   **Record Handling**: Converts dataclasses and NamedTuples into dictionaries for the engine's consumer [python/cocoindex/engine_object.py:30-51]().

Sources: [python/cocoindex/_internal/datatype.py:60-163](), [python/cocoindex/engine_object.py:16-55]()

## Memoization and Fingerprinting

The SDK implements sophisticated change detection via the `@coco.fn` decorator [python/cocoindex/_internal/function.py:53]().

*   **Logic Tracking**: The `LogicTracking` type specifies whether to track the entire function logic or just the `self` instance [python/cocoindex/_internal/function.py:83]().
*   **Memo Keys**: Users can customize how arguments are fingerprinted using `memo_fingerprint` or by registering custom key functions [python/cocoindex/_internal/api.py:107-111]().
*   **Memo Guards**: `FnCallMemoGuard` manages cache hits, cache misses, and state validation in Rust [rust/core/src/engine/function.rs:41-64]().

Sources: [python/cocoindex/_internal/function.py:52-57](), [rust/core/src/engine/function.rs:41-130]()

---

# Page: Rust Engine Internals

# Rust Engine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/plans/rust-sdk-ergonomics.md](dev/plans/rust-sdk-ergonomics.md)
- [docs/src/content/docs/advanced_topics/concurrency_control.mdx](docs/src/content/docs/advanced_topics/concurrency_control.mdx)
- [python/cocoindex/_internal/batching.py](python/cocoindex/_internal/batching.py)
- [python/tests/core/test_concurrency_control.py](python/tests/core/test_concurrency_control.py)
- [python/tests/ops/test_sentence_transformer_embedder.py](python/tests/ops/test_sentence_transformer_embedder.py)
- [rust/core/src/engine/admission.rs](rust/core/src/engine/admission.rs)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/environment.rs](rust/core/src/engine/environment.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/id_sequencer.rs](rust/core/src/engine/id_sequencer.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/engine/runtime.rs](rust/core/src/engine/runtime.rs)
- [rust/core/src/inspect/db_inspect.rs](rust/core/src/inspect/db_inspect.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/core/src/state_store/app_store.rs](rust/core/src/state_store/app_store.rs)
- [rust/core/src/state_store/mod.rs](rust/core/src/state_store/mod.rs)
- [rust/core/src/state_store/storage.rs](rust/core/src/state_store/storage.rs)
- [rust/core/src/state_store/txn.rs](rust/core/src/state_store/txn.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/environment.rs](rust/py/src/environment.rs)
- [rust/py_utils/src/convert.rs](rust/py_utils/src/convert.rs)
- [rust/py_utils/src/error.rs](rust/py_utils/src/error.rs)
- [rust/py_utils/src/future.rs](rust/py_utils/src/future.rs)
- [rust/utils/src/batching.rs](rust/utils/src/batching.rs)
- [rust/utils/src/error.rs](rust/utils/src/error.rs)
- [rust/utils/src/fingerprint.rs](rust/utils/src/fingerprint.rs)

</details>



## Purpose and Scope

The Rust Engine is the performance-critical core of CocoIndex, implemented as a workspace of Rust crates and exposed to Python via PyO3. It manages the component execution lifecycle, incremental processing state, and target state reconciliation. While the Python SDK provides the high-level DSL, the Rust layer executes the "Target = F(Source)" transformation logic, change detection, and persistence.

This page covers the engine's internal execution model, memoization system, state storage layout, and target state reconciliation. For detailed guides on integration, build tooling, and continuous integration, see:
- [PyO3 Integration and Build System](#2.2.1) — Detail the PyO3 FFI layer, maturin build process, Python-Rust integration, runtime/async bridging, and the ABI3 stable Python interface.
- [CI/CD Pipeline](#2.2.2) — Document the GitHub Actions workflows, build matrix (including Python 3.14 free-threaded), release process, version bumping, and pre-commit hooks.

Sources: [rust/core/src/engine/execution.rs:1-28]()

---

## Workspace Organization

CocoIndex is organized as a Cargo workspace with specialized crates separating core logic from Python bindings and utilities.

| Crate | Path | Responsibility |
|-------|------|----------------|
| `cocoindex_core` | `rust/core` | **The Core Engine.** Implements the component lifecycle, `StablePath` hierarchy, LMDB state management, and reconciliation logic. |
| `cocoindex_py` | `rust/py` | **PyO3 Bindings.** Marshals data between Python and Rust, implementing the `PyEngineProfile`. |
| `cocoindex_utils` | `rust/utils` | Shared utilities for fingerprinting, batching, and error handling. |

Sources: [rust/core/src/engine/execution.rs:1-28](), [rust/py/src/component.rs:14-21]()

---

## Component Execution Lifecycle

The Rust engine views an application as a tree of **Components**. Each component is identified by a `StablePath` and executed via a `ComponentProcessor` [rust/core/src/engine/component.rs:63-106]().

### Processing Phases

1.  **Fingerprint Check:** The engine calculates a `memo_key_fingerprint`. If it matches an entry in the database and dependencies are unchanged, execution is skipped [rust/core/src/engine/component.rs:75-77]().
2.  **Memo State Validation:** For processors with custom state handlers, the engine invokes `handle_memo_states` to determine if a cached result remains valid [rust/core/src/engine/component.rs:96-105]().
3.  **Process:** If the cache is invalid, `process()` is called, returning a `Future` that produces the component's output [rust/core/src/engine/component.rs:69-73]().
4.  **Reconciliation:** Post-execution, the engine compares declared target states against the previous run and applies minimal updates [rust/core/src/engine/execution.rs:16-28]().

Sources: [rust/core/src/engine/component.rs:63-106](), [rust/core/src/engine/execution.rs:16-28]()

---

## StablePath Hierarchy

The `StablePath` provides a deterministic identifier for every entity in the system. It forms a hierarchical tree structure, enabling the engine to track parent-child relationships and perform recursive cleanups (tombstoning) when components are unmounted.

Title: "Component Hierarchy and StablePath Mapping"
```mermaid
graph TD
    Root["StablePath::root()"] --> App["AppContext[rust/core/src/engine/context.rs:68]"]
    App --> Comp["Component[rust/core/src/engine/component.rs:108]"]
    Comp --> CP["ComponentProcessor[rust/core/src/engine/component.rs:63]"]
    Comp --> SP["StablePath[rust/core/src/state/db_schema.rs:16]"]
```

Sources: [rust/core/src/engine/component.rs:63-108](), [rust/core/src/engine/context.rs:68-70](), [rust/core/src/state/db_schema.rs:16-18]()

---

## Memoization and Fingerprinting

CocoIndex maintains a two-layer memoization architecture covering **Component-level** and **Function-level** caching.

### Change Detection Logic
- **Logic Fingerprint:** AST-based hash of function logic registered in the environment [rust/core/src/engine/environment.rs:101-103]().
- **Input Fingerprint:** Hash of arguments passed to the processing function [rust/core/src/engine/component.rs:75-77]().
- **Dependency Tracking:** Logic dependencies are verified. If a dependency fingerprint changes, the component invalidates [rust/core/src/engine/execution.rs:107-110]().

Sources: [rust/core/src/engine/component.rs:75-77](), [rust/core/src/engine/environment.rs:101-103](), [rust/core/src/engine/execution.rs:107-110]()

---

## State Store and LMDB Layout

State storage relies on LMDB via `Storage` and `AppStore` abstractions, ensuring batched transactional writes and robust crash recovery [rust/core/src/state_store/storage.rs:1-6](), [rust/core/src/state_store/app_store.rs:44-54]().

| Key Type | Value Type | Description |
|----------|------------|-------------|
| `ComponentMemoization` | `ComponentMemoizationInfo` | Stores return values, logic dependencies, and custom memo states [rust/core/src/state/db_schema.rs:65-66](). |
| `FunctionMemoization` | `FunctionMemoizationEntry` | Stores results for memoized function calls [rust/core/src/state/db_schema.rs:68-70](). |
| `UserState` | Opaque Bytes | Stores persistent user state declared via state hooks [rust/core/src/state/db_schema.rs:75-78](). |

Sources: [rust/core/src/state_store/storage.rs:1-6](), [rust/core/src/state_store/app_store.rs:44-54](), [rust/core/src/state/db_schema.rs:65-78]()

---

## Target State Reconciliation

The engine uses a declarative target state model where components declare expected states, and the engine reconciles differences against persisted tracking records.

Title: "Target State Reconciliation Architecture"
```mermaid
graph TD
    P["PyComponentProcessor[rust/py/src/component.rs:44]"] --> C["ComponentProcessorContext[rust/core/src/engine/context.rs:8]"]
    C --> E["execution[rust/core/src/engine/execution.rs:1]"]
    E --> DB["AppStore[rust/core/src/state_store/app_store.rs:51]"]
    DB --> S["Storage[rust/core/src/state_store/storage.rs:116]"]
```

Sources: [rust/py/src/component.rs:44-50](), [rust/core/src/engine/context.rs:7-12](), [rust/core/src/engine/execution.rs:1-28](), [rust/core/src/state_store/app_store.rs:51-55](), [rust/core/src/state_store/storage.rs:116-118]()

---

## PyO3 Integration and Build System

The FFI bridge connecting the Python runtime and the Rust core engine is implemented using PyO3 and managed via `maturin`. For detailed information on data marshalling, async runtime bridging, and the ABI3 stable interface, see [PyO3 Integration and Build System](#2.2.1).

Sources: [rust/py/src/component.rs:14-22]()

---

## CI/CD Pipeline

Build automation, automated testing across platform matrices (including Python 3.14 free-threaded builds), version bumping, and pre-commit quality hooks are coordinated through GitHub Actions. For comprehensive details, see [CI/CD Pipeline](#2.2.2).

Sources: [rust/core/src/engine/app.rs:1-15]()

---

# Page: PyO3 Integration and Build System

# PyO3 Integration and Establish System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [python/cocoindex/_internal/__init__.py](python/cocoindex/_internal/__init__.py)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [rust/core/Cargo.toml](rust/core/Cargo.toml)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/core/src/engine/profile.rs](rust/core/src/engine/profile.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)
- [rust/py/src/profile.rs](rust/py/src/profile.rs)
- [rust/py/src/runtime.rs](rust/py/src/runtime.rs)
- [rust/utils/Cargo.toml](rust/utils/Cargo.toml)
- [rust/utils/src/lib.rs](rust/utils/src/lib.rs)
- [rust/utils/src/retryable.rs](rust/utils/src/retryable.rs)

</details>



## Purpose and Scope

This document details the Python-Rust Foreign Function Interface (FFI) layer in CocoIndex, which enables seamless integration between the high-performance Rust execution engine (`cocoindex_core`) and the Python SDK. Built using [PyO3](https://pyo3.rs/) (`rust/py`), this architecture bridges Python's `asyncio` event loop with Rust's asynchronous `tokio` runtime, manages data marshalling, implements the ABI3 stable Python interface, and uses `maturin` for packaging and building.

Sources: `Cargo.toml:1-12](), [rust/py/src/lib.rs:26-28]()

---

## PyO3 Module Architecture

CocoIndex's Rust engine is compiled as a C dynamic library (`cdylib`) and loaded by Python as an extension module (`cocoindex._internal.core`). The workspace separates core data structures from the Python binding layer (`rust/py`), utility crates (`rust/py_utils`), and type stubs (`python/cocoindex/_internal/core.pyi`).

### Module Structure and Code Entity Mapping

The diagram below bridges natural language descriptions of the initialization and module hierarchy to their exact code entities (`core_module`, `init_runtime`, `_internal/__init__.py`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Initialization["Package Import & Initialization"]
        ExtensionModule["Compiled Extension Module"]
        TypeDefinitions["Python Type Stubs"]
    end

    subgraph "Code Entity Space [python/cocoindex/ & rust/py/]"
        InitPy["python/cocoindex/_internal/__init__.py"] -->|"calls _core.init_runtime()"| InitRuntime["rust/py/src/runtime.rs:init_runtime"]
        CoreModule["rust/py/src/lib.rs:core_module"] -->|"registers #[pyfunction] & #[pyclass]"| Cdylib["_internal/core.abi3.so/pyd"]
        TypeStubs["python/cocoindex/_internal/core.pyi"] -->|"provides typing for"| Cdylib
    end

    Initialization -.-> InitPy
    ExtensionModule -.-> CoreModule
    TypeDefinitions -.-> TypeStubs
```

Sources: `python/cocoindex/_internal/__init__.py:22-30](), [rust/py/src/lib.rs:26-28](), [rust/py/src/runtime.rs:46-55]()

### Runtime Initialization

When the `cocoindex` Python package is imported, `python/cocoindex/_internal/__init__.py` invokes `_core.init_runtime` [python/cocoindex/_internal/__init__.py:22-30](). This registers global callback handlers, exception converters, serialization utilities, and target state codecs into a thread-safe `OnceLock` named `PY_OBJECTS` located in `rust/py/src/runtime.rs` [rust/py/src/runtime.rs:44-73]().

Sources: `python/cocoindex/_internal/__init__.py:22-30](), [rust/py/src/runtime.rs:44-73]()

---

## Async Runtime Integration and Bridging

CocoIndex bridges Python's `asyncio` execution model with Rust's multi-threaded `tokio` runtime using `pyo3-async-runtimes` and custom callback wrappers (`PyCallback`).

### Dual-Runtime Bridge & Task Execution

The following diagram illustrates how asynchronous operations cross the FFI boundary, associating natural language tasks with their implementation functions in `rust/py/src/runtime.rs`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AsyncAwait["Python Awaitable Coroutine"]
        EventLoopBridge["Event Loop Task Locals"]
        BlockingBridge["Blocking Threadpool Execution"]
    end

    subgraph "Code Entity Space [rust/py/src/runtime.rs]"
        PyAsyncCtx["PyAsyncContext(Arc<TaskLocals>)"] -->|"captures context"| FromPyFuture["cocoindex_py_utils::from_py_future()"]
        PyCallback["PyCallback::call()"] -->|"Sync branch"| SpawnBlocking["tokio::runtime::Runtime::spawn_blocking()"]
        PyCallback -->|"Async branch"| PythonAttach["Python::attach() & from_py_future()"]
        InitRuntime["runtime::init_runtime()"] -->|"initializes with"| TokioRuntime["cocoindex_core::engine::runtime::get_runtime()"]
    end

    AsyncAwait -.-> PyAsyncCtx
    EventLoopBridge -.-> PyAsyncCtx
    BlockingBridge -.-> SpawnBlocking
```

Sources: `rust/py/src/runtime.rs:101-171](), [rust/py/src/runtime.rs:46-73]()

### Global Runtime Management & Cancellation

- **Initialization**: `init_runtime` links `tokio` with `pyo3_async_runtimes::tokio::init_with_runtime` [rust/py/src/runtime.rs:57-61]().
- **Shutdown**: `shutdown_tokio_runtime` invokes `shutdown_runtime()` to terminate background worker threads [rust/py/src/runtime.rs:75-78]().
- **Global Cancellation**: `py_cancel_all` and `py_reset_global_cancellation` expose global cancellation tokens across the FFI to cleanly abort in-flight pipelines [rust/py/src/runtime.rs:80-94]().

Sources: `rust/py/src/runtime.rs:57-94]()

---

## Build System: Maturin and ABI3

CocoIndex uses `maturin` as its build and packaging backend, targeting the stable Python ABI (`abi3`) to ensure compatibility across minor Python versions without requiring recompilation.

### Build Configuration and Workspace Layout

The workspace centralizes Rust package dependencies in `Cargo.toml` while distributing functionality across specialized crates.

| Crate Path | Role / Description | Key Dependencies / Features |
| :--- | :--- | :--- |
| `rust/py` | FFI bindings crate compiling to `cdylib` | `pyo3 = "0.29.0"`, `pyo3-async-runtimes` [Cargo.toml:44-45](), [rust/py/src/lib.rs:26-28]() |
| `rust/py_utils` | Shared FFI utilities, error converters | `anyhow`, error handling bridges [Cargo.toml:6](), [rust/py/src/lib.rs:32]() |
| `rust/core` | Core engine, state store, and execution logic | `heed` (LMDB), `tokio`, `serde` [rust/core/Cargo.toml:8-30]() |
| `Cargo.toml` | Workspace root defining shared profiles and versions | Edition `2024`, lto, strip symbols [Cargo.toml:1-80]() |

Sources: `Cargo.toml:1-82](), [rust/core/Cargo.toml:8-30](), [rust/py/src/lib.rs:26-32]()

### ABI3 Stable Interface

By enabling the `abi3` feature (targeting Python 3.11+), the compiled module can be loaded by any compliant interpreter version. Type stubs in `python/cocoindex/_internal/core.pyi` provide full IDE and static type-checking support for all exposed classes (e.g. `PyComponentProcessorContext`, `StablePath`, `Fingerprint`) [python/cocoindex/_internal/core.pyi:1-198]().

Sources: `python/cocoindex/_internal/core.pyi:1-198]()

---

## Data Marshalling and State Management Across FFI

Passing objects between Python and Rust relies on zero-copy primitives where possible, and specialized serialization wrappers when crossing execution boundaries.

### PyStoredValue and Lazy Deserialization

`PyStoredValue` (`rust/py/src/value.rs`) manages values that can exist either as un-serialized Python objects or persisted byte arrays. 
- **`get(deserialize_fn)`**: Decodes serialized bytes on demand using a provided Python deserializer function, caching the resulting object [python/cocoindex/_internal/core.pyi:138-140]().
- **State Storage**: Methods like `ComponentProcessorContext.use_state()` and `update_user_state()` accept Python objects and defer serialization until commit time to avoid redundant round-trips [rust/py/src/context.rs:127-148]().

Sources: `python/cocoindex/_internal/core.pyi:138-140](), [rust/py/src/context.rs:127-148]()

---

## Live Component Integration

Live components and long-running operators leverage the FFI layer to register asynchronous loops and handle state persistence from Python into the Rust engine's LMDB backend.

- **`PyLiveComponentController`**: Manages controller state and background coroutines (`mount_live_async`) [rust/py/src/lib.rs:67-68]().
- **Error Propagation**: `build_on_error` wraps Python coroutine exceptions using `cerror_to_pyerr` so that Python-originated failures maintain their type and traceback across the FFI boundary [rust/py/src/runtime.rs:173-195]().

Sources: `rust/py/src/lib.rs:67-68](), [rust/py/src/runtime.rs:173-195]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/🐛-bug-report.md](.github/ISSUE_TEMPLATE/🐛-bug-report.md)
- [.github/ISSUE_TEMPLATE/💡-feature-request.md](.github/ISSUE_TEMPLATE/💡-feature-request.md)
- [.github/scripts/update_version.py](.github/scripts/update_version.py)
- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/_docs_release.yml](.github/workflows/_docs_release.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/docs_test.yml](.github/workflows/docs_test.yml)
- [.github/workflows/e2e_type_check.yml](.github/workflows/e2e_type_check.yml)
- [.github/workflows/fast_check.yml](.github/workflows/fast_check.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/prek_autoupdate.yml](.github/workflows/prek_autoupdate.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [dev/README.md](dev/README.md)
- [dev/generate_cli_docs.py](dev/generate_cli_docs.py)
- [dev/run_cargo_test.sh](dev/run_cargo_test.sh)
- [dev/run_cargo_test_sdk_features.sh](dev/run_cargo_test_sdk_features.sh)
- [python/cocoindex/_version.py](python/cocoindex/_version.py)
- [python/cocoindex/_version_check.py](python/cocoindex/_version_check.py)
- [rust/sdk/cocoindex/src/connectors/iggy.rs](rust/sdk/cocoindex/src/connectors/iggy.rs)
- [rust/sdk/cocoindex/src/ops/code.rs](rust/sdk/cocoindex/src/ops/code.rs)
- [rust/sdk/cocoindex/src/resources/fs.rs](rust/sdk/cocoindex/src/resources/fs.rs)

</details>



This document describes CocoIndex's continuous integration and continuous deployment (CI/CD) infrastructure, including pre-commit quality gates, GitHub Actions workflows, multi-platform build matrix, release processes, version bumping, and Python 3.14 free-threaded support. For information about the Rust engine build system itself, see [PyO3 Integration and Build System](2.2.1).

## Overview

CocoIndex employs a multi-layered CI/CD strategy that enforces quality across local development (pre-commit hooks), pull request validation (CI workflows), and automated releases (deployment workflows). The system handles the complexity of building a hybrid Python-Rust package across multiple operating systems, CPU architectures, and Python versions, including support for Python 3.14 free-threaded mode (`3.14t`).

### System Workflow Diagram

The following diagram maps logical CI/CD stages to the specific GitHub Action workflow files and jobs defined in the codebase.

```mermaid
graph TB
    subgraph "Local Development"
        DevCommit["Developer commits code"]
        Prek["prek pre-commit hooks"]
        LocalBuild["Local maturin develop"]
    end
    
    subgraph "CI Triggers"
        PRTrigger["pull_request"]
        PushTrigger["push to main/v1"]
        TagTrigger["push tags (v*)"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "CI Workflows"
        CIWorkflow["CI.yml"]
        TestWorkflow["_test.yml"]
        FastCheck["fast_check.yml"]
        Links["links.yml"]
        E2ETypeCheck["e2e_type_check.yml"]
    end
    
    subgraph "Release Workflows"
        ReleaseWorkflow["release.yml"]
        Generate3P["generate-3p-notices"]
        BuildJob["build (multi-platform)"]
        TestABI3["test-abi3"]
        TestFreeThreaded["test-free-threaded"]
        SDist["sdist"]
    end
    
    subgraph "Artifacts & Deploy"
        Wheels["Platform wheels"]
        SourceDist["Source distribution"]
        ThirdParty["THIRD_PARTY_NOTICES.html"]
        PyPI["PyPI Package"]
        GHPages["GitHub Pages Docs"]
    end
    
    DevCommit --> Prek
    Prek --> LocalBuild
    
    PRTrigger --> CIWorkflow
    PushTrigger --> CIWorkflow
    ManualTrigger --> ReleaseWorkflow
    TagTrigger --> ReleaseWorkflow
    
    CIWorkflow --> TestWorkflow
    PRTrigger --> FastCheck
    PRTrigger --> Links
    PRTrigger --> E2ETypeCheck
    
    ReleaseWorkflow --> Generate3P
    Generate3P --> BuildJob
    Generate3P --> SDist
    BuildJob --> TestABI3
    BuildJob --> TestFreeThreaded
    SDist --> BuildJob
    
    BuildJob --> Wheels
    SDist --> SourceDist
    Generate3P --> ThirdParty
```

**Sources:** [.github/workflows/release.yml:1-196](), [.github/workflows/CI.yml:1-28](), [.github/workflows/_test.yml:1-150](), [.github/workflows/fast_check.yml:1-36](), [.github/workflows/e2e_type_check.yml:1-49]()

## Pre-Commit Quality Gates

The pre-commit system uses `prek` (a pre-commit hook manager) configured via [.pre-commit-config.yaml]() to enforce formatting, linting, type safety, and testing standards before code reaches CI.

### Configured Hooks and Code Entity Mapping

The project defines local and remote hooks [.pre-commit-config.yaml:1-136]() that map to specific check scripts and execution targets:

| Hook ID | Tool / Script | Purpose | Files Affected |
|---------|---------------|---------|----------------|
| `cargo-fmt` | `cargo fmt` [.pre-commit-config.yaml:36-41]() | Format Rust code | `*.rs` |
| `ruff-check` / `ruff-format` | Ruff [.pre-commit-config.yaml:43-50]() | Lint and format Python code | `*.py` |
| `uv-lock` | `uv-lock` [.pre-commit-config.yaml:51-56]() | Synchronize lockfile with `pyproject.toml` | `pyproject.toml` |
| `mypy-check` | `uv run mypy` [.pre-commit-config.yaml:59-65]() | Type check Python code | `python/`, `examples/`, `benchmarks/` |
| `maturin-develop` | `dev/run_maturin_develop.sh` [.pre-commit-config.yaml:66-72]() | Rebuild Rust extension locally | `rust/`, `python/` |
| `cargo-test` | `dev/run_cargo_test.sh` [.pre-commit-config.yaml:73-78]() | Run Rust tests | `rust/` |
| `pytest` | `uv run pytest python/` [.pre-commit-config.yaml:119-126]() | Run Python test suite | `python/` |
| `generate-cli-docs` | `dev/generate_cli_docs.py` [.pre-commit-config.yaml:127-136]() | Update CLI documentation from Click commands | `python/cocoindex/cli.py`, `docs/src/content/docs/cli.mdx` |
| `cargo-tree-sdk-no-pyo3` | `dev/check_sdk_no_pyo3.sh` [.pre-commit-config.yaml:112-118]() | Ensure pure SDK isolation from PyO3 | `rust/sdk/` |

### Natural Language to Code Entity Space: Quality Gates

The following diagram bridges the high-level quality gate categories to their exact implementation scripts and hook identifiers.

```mermaid
graph TD
    subgraph "Quality Categories"
        PythonQuality["Python Quality & Types"]
        RustQuality["Rust Build & Testing"]
        DocsGeneration["Documentation Sync"]
    end

    subgraph "Pre-Commit Hooks (.pre-commit-config.yaml)"
        HookMypy["mypy-check"]
        HookRuff["ruff-check & ruff-format"]
        HookMaturin["maturin-develop"]
        HookCargoTest["cargo-test"]
        HookCliDocs["generate-cli-docs"]
    end

    subgraph "Execution Scripts & Entrypoints"
        ScriptMypy["uv run mypy"]
        ScriptMaturin["dev/run_maturin_develop.sh"]
        ScriptCargoTest["dev/run_cargo_test.sh"]
        ScriptCliDocs["dev/generate_cli_docs.py"]
    end

    PythonQuality --> HookMypy --> ScriptMypy
    PythonQuality --> HookRuff
    RustQuality --> HookMaturin --> ScriptMaturin
    RustQuality --> HookCargoTest --> ScriptCargoTest
    DocsGeneration --> HookCliDocs --> ScriptCliDocs
```

**Sources:** [.pre-commit-config.yaml:1-136](), [dev/generate_cli_docs.py:1-19](), [dev/run_cargo_test.sh:1-79]()

## Continuous Integration Workflows

### Main CI Workflows

- **CI.yml**: Triggers on pull requests and pushes to `main` or `v1` branches when changes occur in `rust/`, `python/`, `*.toml`, or workflows [.github/workflows/CI.yml:1-21](). It delegates to `_test.yml`.
- **Fast Check (`fast_check.yml`)**: Runs lightweight formatting and linting checks via `prek` with heavy hooks skipped [.github/workflows/fast_check.yml:1-36]().
- **E2E Type Check (`e2e_type_check.yml`)**: Validates mypy type checking across Python matrix versions (`3.11`, `3.12`, `3.13`, `3.14`) [.github/workflows/e2e_type_check.yml:1-49]().

### Test Workflow (`_test.yml`)

The reusable workflow `_test.yml` runs comprehensive integration tests across a platform matrix [.github/workflows/_test.yml:1-150]():

1. **Build Matrix**: Standard builds on Python 3.11 across Linux (`ubuntu-latest`, `ubuntu-24.04-arm`), macOS (`macos-latest`, `macos-15-intel`), and Windows (`windows-latest`), plus Python 3.14 free-threaded builds on Linux, macOS, and Windows [.github/workflows/_test.yml:23-35]().
2. **Disk Space Reclamation**: On Linux runners, runs `jlumbroso/free-disk-space` to reclaim storage for large compilation caches [.github/workflows/_test.yml:60-70]().
3. **Toolchain Setup**: Installs `stable` rust toolchain with clippy [.github/workflows/_test.yml:86](), `protoc` via `arduino/setup-protoc` for protobuf compilation (`prost-build` for LanceDB/Qdrant) [.github/workflows/_test.yml:91-95](), and Python with freethreaded support enabled [.github/workflows/_test.yml:96-103]().
4. **Caching**: Uses `Swatinem/rust-cache` to cache Cargo dependencies keyed by runner, Python version, and free-threaded status [.github/workflows/_test.yml:109-121]().
5. **Execution**: Syncs Python dependencies via `uv sync` [.github/workflows/_test.yml:122-133]() and executes `prek` build-test hooks [.github/workflows/_test.yml:139-150]().

**Sources:** [.github/workflows/CI.yml:1-28](), [.github/workflows/_test.yml:1-150](), [.github/workflows/fast_check.yml:1-36](), [.github/workflows/e2e_type_check.yml:1-49]()

## Release Pipeline & Build Matrix

The release process is governed by [.github/workflows/release.yml](), triggering automatically on tag pushes matching `v*` or manually via `workflow_dispatch` [.github/workflows/release.yml:1-12]().

### Version Bumping and 3P Notices

1. **Version Update**: Before building, script `python ./.github/scripts/update_version.py` updates project versions across distribution files [.github/workflows/release.yml:27]().
2. **Third-Party Notices**: The `generate-3p-notices` job installs `cargo-about` via `cargo-binstall` and generates `THIRD_PARTY_NOTICES.html` from `about.hbs` [.github/workflows/release.yml:18-41]().

### Multi-Platform Wheel Matrix

The `build` job uses `PyO3/maturin-action@v1` [.github/workflows/release.yml:129-135]() to build wheels for ABI3 (Python 3.11+) and Python 3.14 free-threaded (`3.14t`):

| OS | Runner | Target | Python Version | Free-Threaded | Maturin Arguments |
|----|--------|--------|----------------|---------------|-------------------|
| Linux | `ubuntu-latest` | `x86_64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:50-56]() |
| Linux | `ubuntu-24.04-arm` | `aarch64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:57-63]() |
| macOS | `macos-latest` | `aarch64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:64-69]() |
| macOS | `macos-15-intel` | `x86_64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:70-75]() |
| Windows | `windows-latest` | `x64` | `3.13` | `false` | `--interpreter 3.13` [.github/workflows/release.yml:76-81]() |
| Linux | `ubuntu-latest` | `x86_64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:83-89]() |
| Linux | `ubuntu-24.04-arm` | `aarch64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:90-96]() |
| macOS | `macos-latest` | `aarch64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:97-102]() |
| Windows | `windows-latest` | `x64` | `3.14` | `true` | `--no-default-features --interpreter 3.14t` [.github/workflows/release.yml:103-108]() |

### Verification Jobs

- **test-abi3**: Verifies that built wheels import correctly on Python 3.11, 3.12, 3.13, and 3.14 [.github/workflows/release.yml:142-158]().
- **test-free-threaded**: Verifies the free-threaded interpreter runs with GIL disabled (`sys._is_gil_enabled() == False`) and successfully imports `cocoindex` [.github/workflows/release.yml:159-176]().

**Sources:** [.github/workflows/release.yml:1-196]()

## Caching Strategy and Maintenance Workflows

### Caching Layers

1. **sccache**: Global compiler cache configured via `SCCACHE_GHA_ENABLED: "true"` and `mozilla-actions/sccache-action` [.github/workflows/_test.yml:41-44,80-85]().
2. **Cargo Cache**: Managed via `Swatinem/rust-cache@v2` targeting workspace dependency artifacts with cache recovery on failure [.github/workflows/_test.yml:109-121]().
3. **Lychee Link Check Cache**: [.github/workflows/links.yml]() caches link-check reports in `.lycheecache` to optimize daily validation [.github/workflows/links.yml:35-41]().

### Maintenance Workflows

- **Link Checker (`links.yml`)**: Validates documentation links daily and on pull requests using `lycheeverse/lychee-action` [.github/workflows/links.yml:1-63]().
- **Docs Test (`docs_test.yml`)**: Builds the Astro documentation site in `docs/` and verifies output integrity [.github/workflows/docs_test.yml:1-61]().
- **Docs Release (`_docs_release.yml`)**: Deploys the built documentation to the `gh-pages` branch of `cocoindex-io/docs` [.github/workflows/_docs_release.yml:1-73]().

**Sources:** [.github/workflows/release.yml:1-196](), [.github/workflows/_test.yml:1-150](), [.github/workflows/links.yml:1-63](), [.github/workflows/docs_test.yml:1-61](), [.github/workflows/_docs_release.yml:1-73]()

---

# Page: Rust SDK

# Rust SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/file_summarization/rust/Cargo.lock](benchmarks/file_summarization/rust/Cargo.lock)
- [benchmarks/file_summarization/rust/src/main.rs](benchmarks/file_summarization/rust/src/main.rs)
- [examples/rust/audio_to_text/Cargo.lock](examples/rust/audio_to_text/Cargo.lock)
- [examples/rust/conversation_to_knowledge/Cargo.lock](examples/rust/conversation_to_knowledge/Cargo.lock)
- [examples/rust/csv_to_iggy/Cargo.lock](examples/rust/csv_to_iggy/Cargo.lock)
- [examples/rust/csv_to_kafka/Cargo.lock](examples/rust/csv_to_kafka/Cargo.lock)
- [examples/rust/files_to_sqlite/Cargo.lock](examples/rust/files_to_sqlite/Cargo.lock)
- [examples/rust/files_transform/Cargo.lock](examples/rust/files_transform/Cargo.lock)
- [examples/rust/kafka_consume/Cargo.lock](examples/rust/kafka_consume/Cargo.lock)
- [rust/sdk/cocoindex/Cargo.toml](rust/sdk/cocoindex/Cargo.toml)
- [rust/sdk/cocoindex/benches/state_store_read.rs](rust/sdk/cocoindex/benches/state_store_read.rs)
- [rust/sdk/cocoindex/src/app.rs](rust/sdk/cocoindex/src/app.rs)
- [rust/sdk/cocoindex/src/batched.rs](rust/sdk/cocoindex/src/batched.rs)
- [rust/sdk/cocoindex/src/connectors/doris.rs](rust/sdk/cocoindex/src/connectors/doris.rs)
- [rust/sdk/cocoindex/src/connectors/lancedb.rs](rust/sdk/cocoindex/src/connectors/lancedb.rs)
- [rust/sdk/cocoindex/src/connectors/postgres.rs](rust/sdk/cocoindex/src/connectors/postgres.rs)
- [rust/sdk/cocoindex/src/connectors/qdrant.rs](rust/sdk/cocoindex/src/connectors/qdrant.rs)
- [rust/sdk/cocoindex/src/connectors/sqlite.rs](rust/sdk/cocoindex/src/connectors/sqlite.rs)
- [rust/sdk/cocoindex/src/connectors/surrealdb.rs](rust/sdk/cocoindex/src/connectors/surrealdb.rs)
- [rust/sdk/cocoindex/src/connectors/turbopuffer.rs](rust/sdk/cocoindex/src/connectors/turbopuffer.rs)
- [rust/sdk/cocoindex/src/connectors/valkey.rs](rust/sdk/cocoindex/src/connectors/valkey.rs)
- [rust/sdk/cocoindex/src/ctx.rs](rust/sdk/cocoindex/src/ctx.rs)
- [rust/sdk/cocoindex/src/error.rs](rust/sdk/cocoindex/src/error.rs)
- [rust/sdk/cocoindex/src/lib.rs](rust/sdk/cocoindex/src/lib.rs)
- [rust/sdk/cocoindex/src/live_component.rs](rust/sdk/cocoindex/src/live_component.rs)
- [rust/sdk/cocoindex/src/memo.rs](rust/sdk/cocoindex/src/memo.rs)
- [rust/sdk/cocoindex/src/prelude.rs](rust/sdk/cocoindex/src/prelude.rs)
- [rust/sdk/cocoindex/src/user_state.rs](rust/sdk/cocoindex/src/user_state.rs)
- [rust/sdk/cocoindex/tests/lancedb_target.rs](rust/sdk/cocoindex/tests/lancedb_target.rs)
- [rust/sdk/cocoindex/tests/live_component.rs](rust/sdk/cocoindex/tests/live_component.rs)
- [rust/sdk/cocoindex/tests/pipeline.rs](rust/sdk/cocoindex/tests/pipeline.rs)
- [rust/sdk/cocoindex/tests/postgres_target.rs](rust/sdk/cocoindex/tests/postgres_target.rs)
- [rust/sdk/cocoindex/tests/sqlite_target.rs](rust/sdk/cocoindex/tests/sqlite_target.rs)
- [rust/sdk/cocoindex_macros/src/lib.rs](rust/sdk/cocoindex_macros/src/lib.rs)

</details>



The native Rust SDK (`rust/sdk/cocoindex`) provides a high-performance, type-safe interface for building data transformation pipelines directly on top of the `cocoindex_core` execution engine [rust/sdk/cocoindex/src/app.rs:8-13](). While the Python SDK is the primary entry point for general orchestration, the Rust SDK mirrors its core programming model—Apps, Components, Contexts, Memoization, and Target States—allowing developers to implement zero-overhead pipelines in pure Rust.

## Overview and Purpose

The Rust SDK serves two primary architectural roles within the CocoIndex codebase:
1.  **Native High-Throughput Execution**: Bypassing the Python interpreter and Global Interpreter Lock (GIL) for CPU-bound data ingestion, text chunking, and vector embedding pipelines.
2.  **Engine Parity**: Acting as the direct typed client for `cocoindex_core`, ensuring that core engine guarantees like LMDB transactional isolation, stable-path addressing, and incremental change detection are natively accessible in Rust.

### Key Crate Components
-   **`cocoindex` (`rust/sdk/cocoindex`)**: The main SDK library exposing `App`, `Environment`, `Ctx`, and connector modules [rust/sdk/cocoindex/Cargo.toml:1-110]().
-   **`cocoindex_macros` (`rust/sdk/cocoindex_macros`)**: A proc-macro crate providing `#[function]` logic fingerprinting, `#[derive(MemoInput)]`, and context key declarations [rust/sdk/cocoindex_macros/src/lib.rs:1-30]().
-   **`cocoindex_core` (`core`)**: The low-level Rust engine handling state stores, DAG execution, and reconciliation [rust/sdk/cocoindex/Cargo.toml:108-111]().

Sources: [rust/sdk/cocoindex/src/app.rs](), [rust/sdk/cocoindex/Cargo.toml](), [rust/sdk/cocoindex_macros/src/lib.rs]()

---

## Programming Model and Core Abstractions

Pipelines in the Rust SDK are structured around asynchronous closures executed via `tokio` [rust/sdk/cocoindex/tests/pipeline.rs:8-16](). The execution lifecycle is managed through three primary types: `Environment`, `App`, and `Ctx`.

### Environment, App, and Context Mapping
The following diagram bridges the conceptual data model with concrete code entities in the Rust SDK.

**Resource and Context Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        R["Shared Database Pool / Config"]
        P["Pipeline Execution Context"]
        M["Memoized Function Result"]
    end

    subgraph "Code Entity Space (Rust SDK)"
        EB["EnvironmentBuilder::provide<T>()"]
        CK["ContextKey<T>"]
        CTX["cocoindex::Ctx"]
        ST["AppStore / LMDB"]
        VAL["profile::Value (MessagePack)"]
    end

    R -- "Registered via" --> EB
    EB -- "Stored in" --> ST
    ST -- "Accessed via" --> CTX
    P -- "Exposed by" --> CTX
    M -- "Serialized as" --> VAL
    CK -- "Identifies" --> R
```
Sources: [rust/sdk/cocoindex/src/app.rs:28-109](), [rust/sdk/cocoindex/src/ctx.rs:100-135](), [rust/sdk/cocoindex/tests/pipeline.rs:63-84]()

### Lifecycle APIs
-   **`Environment::builder()`**: Configures global parameters such as LMDB database paths (`db_path`), map sizes (`lmdb_map_size`), and shared environment-scoped resources via `.provide()` [rust/sdk/cocoindex/tests/pipeline.rs:70-76]().
-   **`App::builder(name)`**: Creates a named namespace within the state store for isolated component tracking and target reconciliation [rust/sdk/cocoindex/tests/pipeline.rs:10-15]().
-   **`App::update` / `App::run`**: Executes a pipeline closure incrementally or to completion, returning an `UpdateHandle` for monitoring progress metrics [rust/sdk/cocoindex/tests/pipeline.rs:117-157]().

Sources: [rust/sdk/cocoindex/tests/pipeline.rs](), [rust/sdk/cocoindex/src/app.rs]()

---

## The `cocoindex_macros` Crate and Proc Macros

The `cocoindex_macros` crate provides procedural macros that automate compile-time AST analysis, logic fingerprinting, and boilerplate reduction for custom types.

### `#[derive(MemoInput)]`
To participate in incremental memoization and external state validation, structs and enums derive `MemoInput` [rust/sdk/cocoindex_macros/src/lib.rs:22-30](). The macro automatically inspects all named or unnamed fields, generating nested `write_memo_key` and `memo_state` implementations [rust/sdk/cocoindex_macros/src/lib.rs:43-62]().
-   **Identity Tracking**: The generated hash incorporates module paths and type names, ensuring automatic cache invalidation if a type is moved or renamed [rust/sdk/cocoindex_macros/src/lib.rs:123-127]().
-   **Child Trait Propagation**: Every field type must implement `MemoInput`, establishing recursive composition [rust/sdk/cocoindex_macros/src/lib.rs:34-39]().

Sources: [rust/sdk/cocoindex_macros/src/lib.rs]()

---

## Target States, Connectors, and Declarative APIs

The Rust SDK includes native target connectors that implement the desired vs. actual reconciliation model.

### Target Reconciliation Sequence
The following diagram illustrates how user pipeline declarations interact with target handlers and the core engine.

**Target Reconciliation Flow**
```mermaid
sequenceDiagram
    participant User as "User Pipeline"
    participant Ctx as "cocoindex::Ctx"
    participant TH as "TargetHandler (e.g. LanceDatabase)"
    participant Engine as "Core Engine"

    User->>Ctx: mount_table_target()
    Ctx->>TH: reconcile(StableKey, desired, prev)
    TH->>Engine: diff_composite(prev_records, current_rows)
    Engine-->>TH: TargetAction (Create / Update / Delete)
    TH->>TH: Apply Changes to External Store
    TH-->>Ctx: TargetReconcileOutput (Tracking Record)
```
Sources: [rust/sdk/cocoindex/tests/lancedb_target.rs:183-214](), [rust/sdk/cocoindex/src/ctx.rs:188-195]()

-   **LanceDB Target**: Mounted via `lancedb::mount_table_target`, supporting arrow-schema mapping, fixed-size lists, float16 vectors, and managed row reconciliation (`declare_row`) [rust/sdk/cocoindex/tests/lancedb_target.rs:65-76]().
-   **Other Connectors**: Built-in feature-gated targets exist for PostgreSQL, SQLite, Qdrant, Turbopuffer, Neo4j, FalkorDB, Kafka, and Iggy [rust/sdk/cocoindex/Cargo.toml:31-103]().

Sources: [rust/sdk/cocoindex/tests/lancedb_target.rs](), [rust/sdk/cocoindex/Cargo.toml]()

---

## Concurrency and Execution Model

The Rust SDK leverages `tokio` for asynchronous task scheduling combined with fine-grained task throttling.
-   **Max Inflight Components**: Apps can be configured with `.max_inflight_components(n)` to bound concurrent component evaluation and control memory pressure during massive ingestion runs [rust/sdk/cocoindex/tests/pipeline.rs:18-28]().
-   **State Serialization**: Internal values and states are serialized using `rmp-serde` (MessagePack), providing high throughput and compact binary layouts in LMDB [rust/sdk/cocoindex/Cargo.toml:124]().

Sources: [rust/sdk/cocoindex/tests/pipeline.rs](), [rust/sdk/cocoindex/Cargo.toml]()

---

## Benchmarks: Rust vs. Python

The `benchmarks/file_summarization` suite provides empirical performance tracking between the two SDKs across four phases:
1.  **Cold Start**: Initial ingestion and text chunking of a source directory.
2.  **Warm Start**: Re-running the pipeline with zero modifications to verify memoization hit rates.
3.  **Edit**: Modifying a subset of source files to measure incremental diff efficiency.
4.  **Shape Change**: Altering pipeline logic to test fingerprinting propagation.

Rust outperforms Python significantly on serialization overhead and CPU-bound text processing due to the absence of GIL contention and native MessagePack encoding.

Sources: [rust/sdk/cocoindex/benches/state_store_read.rs:1-26]()

---

## Example: Pure Rust Pipeline

The following snippet demonstrates a complete, pure-Rust pipeline combining environment setup, resource provision, function memoization, and table target declaration.

```rust
#[coco::function(memo = true)]
async fn embed_text(ctx: &Ctx, text: &str) -> Result<Vec<f32>> {
    // Memoized transformation logic
    Ok(vec![0.1, 0.2, 0.3])
}

async fn run_pure_rust_pipeline() -> Result<()> {
    let env = Environment::builder()
        .db_path("./state_db")
        .build()
        .await?;
    
    let app = env.app("rust_pipeline").await?;
    
    app.run(|ctx| async move {
        let text = "CocoIndex Native Rust Pipeline";
        let embedding = embed_text(&ctx, text).await?;
        
        let table = lancedb::mount_table_target(&ctx, &DB_KEY, "embeddings", schema()).await?;
        table.declare_row(&ctx, &Row { id: 1, text, embedding })?;
        
        Ok(())
    }).await?;
    
    Ok(())
}
```

Sources: [rust/sdk/cocoindex/tests/pipeline.rs:117-121](), [rust/sdk/cocoindex/tests/lancedb_target.rs:183-214](), [rust/sdk/cocoindex/src/ctx.rs]()

---

# Page: Core Programming Model

# Core Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/internal_storage.mdx](docs/src/content/docs/advanced_topics/internal_storage.mdx)
- [docs/src/content/docs/cli_commands.mdx](docs/src/content/docs/cli_commands.mdx)
- [docs/src/content/docs/faq.mdx](docs/src/content/docs/faq.mdx)
- [docs/src/content/docs/ops/sentence_transformers.mdx](docs/src/content/docs/ops/sentence_transformers.mdx)
- [docs/src/content/docs/programming_guide/app.mdx](docs/src/content/docs/programming_guide/app.mdx)
- [docs/src/content/docs/programming_guide/processing_component.mdx](docs/src/content/docs/programming_guide/processing_component.mdx)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/_internal/setting.py](python/cocoindex/_internal/setting.py)
- [python/tests/core/test_target_sink_failure_isolation.py](python/tests/core/test_target_sink_failure_isolation.py)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)

</details>



The CocoIndex programming model is designed for incremental, stateful data processing in AI applications. It centers around a declarative approach where users define a desired target state as a function of source data, allowing the framework to compute the minimal set of actions (creates, updates, deletes) required to reach that state. This page provides a high-level overview of the core architectural abstractions that power pipelines: Apps, processing components, functions, context, target states, and live components.

For deep technical details, see the child pages linked under each section below.

---

## 3.1. App and Processing Components

An `App` is the top-level runnable unit in CocoIndex, binding a main entry-point function to an execution configuration, lifespan setup, and internal LMDB storage [python/cocoindex/_internal/app.py:184-214](). Within an App, work is structured into **Processing Components**, which form a hierarchical tree identified by stable paths (`StablePath`) [python/cocoindex/_internal/stable_path.py:54-59](). 

Mounting APIs such as `mount()`, `use_mount()`, `mount_each()`, and `mount_target()` define how components instantiate and communicate. Choosing between `mount()` (independent execution, live-refreshable) and `use_mount()` (consumes return values, coupled execution) determines execution granularity and isolation tradeoffs [python/cocoindex/_internal/api.py:180-238]().

For detailed documentation, see the child page [App and Processing Components](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pipeline["Top-Level Pipeline"]
        FileItem["Per-File Item Processor"]
        TargetSync["External Target Sink"]
    end

    subgraph "Code Entity Space"
        AppClass["App (python/cocoindex/_internal/app.py)"]
        MountAPI["mount / use_mount (python/cocoindex/_internal/api.py)"]
        ProcComp["ComponentProcessor (python/cocoindex/_internal/core.pyi)"]
    end

    Pipeline -->|"instantiates"| AppClass
    AppClass -->|"invokes root"| ProcComp
    FileItem -->|"declares via"| MountAPI
    MountAPI -->|"schedules"| ProcComp
```
**Diagram: Bridging Pipeline Abstractions to App and Component Code Entities**

**Sources:** [python/cocoindex/_internal/app.py:184-214](), [python/cocoindex/_internal/api.py:180-238](), [python/cocoindex/_internal/core.pyi:54-95]()

---

## 3.2. Functions, Memoization, and Change Detection

Transformation logic is encapsulated using the `@coco.fn` decorator [python/cocoindex/_internal/function.py:52](). CocoIndex instruments these functions to provide automatic change detection and caching:
- **Logic Fingerprinting**: AST analysis detects modifications to function code [python/cocoindex/_internal/function.py:3-11]().
- **Input Tracking**: Arguments are hashed to determine whether re-execution is necessary [python/cocoindex/_internal/function.py:52-57]().
- **Memoization**: When `memo=True` is enabled, outputs are cached in internal LMDB storage, skipping execution when inputs, logic, and context are unchanged [python/cocoindex/_internal/function.py:188-210]().

Additional features include logic propagation to callers, batching decorators, GPU runner integration, and safe serialization for memoized returns.

For detailed documentation, see the child page [Functions, Memoization, and Change Detection](#3.2).

**Sources:** [python/cocoindex/_internal/function.py:3-11](), [python/cocoindex/_internal/function.py:52-57](), [python/cocoindex/_internal/function.py:188-210]()

---

## 3.3. Context and Resource Sharing

Processing components often require shared resources such as database connection pools, LLM client instances, rate limiters, or global configuration objects. CocoIndex provides a type-safe dependency injection mechanism via `ContextKey`, `builder.provide()`, and `use_context()` [python/cocoindex/_internal/api.py:80-128]().

Change detection is automatically enforced on context values, ensuring that components depending on modified configuration or shared resources invalidate their cache and re-execute accordingly.

For detailed documentation, see the child page [Context and Resource Sharing](#3.3).

**Sources:** [python/cocoindex/_internal/api.py:80-128](), [python/cocoindex/_internal/component_ctx.py:123-128]()

---

## 3.4. Target States and Connectors

CocoIndex decouples transformation logic from data persistence by treating outputs as declarative **Target States**. Connectors implement abstractions like `DirTarget`, `TableTarget`, and `CollectionTarget` using `declare_row()` and `declare_file()` APIs [python/cocoindex/_internal/api.py:57-90]().

The engine handles ownership transfer and computes minimal create/update/delete sync actions during reconciliation, ensuring external stores remain synchronized with minimal overhead.

For detailed documentation, see the child page [Target States and Connectors](#3.4).

```mermaid
graph LR
    subgraph "Natural Language Space"
        SourceData["Source Entities"]
        TransformLogic["Transformation & Embedding"]
        ExternalStorage["External Database / Vector Store"]
    end

    subgraph "Code Entity Space"
        FnDecorator["@coco.fn (python/cocoindex/_internal/function.py)"]
        TargetStateAPI["declare_target_state (python/cocoindex/_internal/target_state.py)"]
        TargetHandlerImpl["TargetHandler (python/cocoindex/_internal/target_state.py)"]
    end

    SourceData --> FnDecorator
    FnDecorator --> TargetStateAPI
    TargetStateAPI --> TargetHandlerImpl
    TargetHandlerImpl --> ExternalStorage
```
**Diagram: Mapping Source Data and Targets to Code Entities**

**Sources:** [python/cocoindex/_internal/api.py:57-90](), [python/cocoindex/_internal/function.py:52-57]()

---

## 3.5. Live Mode and Live Components

By setting `live=True` on an app or streaming source, CocoIndex transitions from batch execution to continuous incremental processing [python/cocoindex/_internal/app.py:63-64](). 

Live components adhere to the `LiveComponent` protocol, interacting with runtime operators (`LiveComponentOperator`) and streaming feeds (`LiveMapFeed`, `LiveMapView`) to react immediately to downstream updates from streaming sources like Kafka or file watchers.

For detailed documentation, see the child page [Live Mode and Live Components](#3.5).

**Sources:** [python/cocoindex/_internal/api.py:63-73](), [python/cocoindex/_internal/app.py:63-64]()

---

# Page: App and Processing Components

# App and Processing Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/internal_storage.mdx](docs/src/content/docs/advanced_topics/internal_storage.mdx)
- [docs/src/content/docs/cli_commands.mdx](docs/src/content/docs/cli_commands.mdx)
- [docs/src/content/docs/faq.mdx](docs/src/content/docs/faq.mdx)
- [docs/src/content/docs/ops/sentence_transformers.mdx](docs/src/content/docs/ops/sentence_transformers.mdx)
- [docs/src/content/docs/programming_guide/app.mdx](docs/src/content/docs/programming_guide/app.mdx)
- [docs/src/content/docs/programming_guide/processing_component.mdx](docs/src/content/docs/programming_guide/processing_component.mdx)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/_internal/setting.py](python/cocoindex/_internal/setting.py)
- [python/tests/core/test_target_sink_failure_isolation.py](python/tests/core/test_target_sink_failure_isolation.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)

</details>



This page explains the core architectural units of CocoIndex: the `App` class, its configuration (`AppConfig`), processing components, the mount APIs (`mount`, `use_mount`, `mount_each`, `mount_target`), component paths (`StablePath`), and granularity tradeoffs.

Sources: [python/cocoindex/_internal/app.py:177-203](), [rust/core/src/engine/app.rs:87-107]()

---

## The App Class

An **App** is the top-level runnable unit in CocoIndex. It identifies your pipeline, binds a main function as the entry point, and bridges Python-defined logic with the Rust core engine (`core.App`).

### Creating an App
To create an `App`, provide an `AppConfig` (or a name string) and a main function. The `App` constructor captures `main_fn` and its arguments for execution during pipeline updates.

```python
import cocoindex as coco

@coco.fn
async def app_main(data_dir: str) -> None:
    # Pipeline logic here
    ...

app = coco.App(
    coco.AppConfig(name="MyPipeline"),
    app_main,
    data_dir="./data"
)
```
Sources: [python/cocoindex/_internal/app.py:184-213](), [docs/src/content/docs/programming_guide/app.mdx:15-35]()

### App Configuration (`AppConfig`)
`AppConfig` allows tuning the app's behavior:
- **`name`**: Unique identifier for the pipeline (`str`) [python/cocoindex/_internal/app.py:178-179]()
- **`environment`**: An `Environment` or `LazyEnvironment` for database isolation. Defaults to `_default_env` [python/cocoindex/_internal/app.py:180]()
- **`max_inflight_components`**: Limits the number of processing components running concurrently. If not set, it defaults to `COCOINDEX_MAX_INFLIGHT_COMPONENTS` or `1024` [python/cocoindex/_internal/app.py:48-50](), [python/cocoindex/_internal/app.py:181]()

Sources: [python/cocoindex/_internal/app.py:177-183]()

---

## Processing Components

A processing component is the unit of incremental execution within an app. Your app's main function runs as the **root processing component** (`StablePath::root()`) [rust/core/src/engine/app.rs:103]().

### Component Lifecycle & Execution
Each component implements the `ComponentProcessor` trait in Rust (`rust/core/src/engine/component.rs`), which exposes `process()` and memoization fingerprinting [rust/core/src/engine/component.rs:63-78](). When `app.update()` runs:
1. **StablePath Resolution**: The engine resolves the component's path in the component tree [python/cocoindex/_internal/api.py:129-130]().
2. **Memoization & Change Detection**: The engine checks stored memo entries in LMDB. If the logic fingerprint and input values match, re-execution is skipped [rust/core/src/engine/execution.rs:87-116]().
3. **Execution**: If inputs or logic change, the component executes, calling child mount APIs and declaring target states [docs/src/content/docs/programming_guide/app.mdx:83-86]().

Sources: [rust/core/src/engine/component.rs:63-106](), [rust/core/src/engine/execution.rs:87-165]()

---

## Mounting APIs

Components are organized hierarchically using mount APIs defined in Python. Each call spawns or retrieves a child component at a deterministic `StablePath`.

| API | Description | Code Reference |
| :--- | :--- | :--- |
| `mount()` | Spawns a child component asynchronously without returning its result. | [python/cocoindex/_internal/api.py:255-275]() |
| `use_mount()` | Mounts a dependent component and returns its result, signaling a dependency on the child's return value. | [python/cocoindex/_internal/api.py:231-253]() |
| `mount_each()` | Spawns a child component for each item in an iterable. | [python/cocoindex/_internal/api.py:277-296]() |
| `mount_target()` | Specialized mount for syncing target states to external systems. | [python/cocoindex/_internal/api.py:298-319]() |

### Component Subpaths
Users can manually group components using `component_subpath` to organize pipelines into logical directories within the state tree. If omitted, subpaths are auto-derived from function names [python/cocoindex/_internal/api.py:240-241]().

```python
with coco.component_subpath("process_docs"):
    for doc in docs:
        # Path becomes: /process_docs/doc_id
        await coco.mount(coco.component_subpath(doc.id), process_doc, doc)
```
Sources: [python/cocoindex/_internal/api.py:120-123](), [python/cocoindex/_internal/api.py:179-319](), [python/tests/core/test_component_target_states.py:27-33]()

---

## Data Flow and Execution

The following diagram bridges Python API entities to their corresponding Rust Core engine implementations during app execution.

```mermaid
graph TD
    subgraph "Python Space"
        PyApp["App (python/cocoindex/_internal/app.py:184)"]
        MainFn["@coco.fn app_main"]
        MountCall["use_mount() (python/cocoindex/_internal/api.py:231)"]
    end

    subgraph "Rust Core Space"
        RustApp["App (rust/core/src/engine/app.rs:87)"]
        UpdateHandle["UpdateHandle (rust/core/src/engine/app.rs:38)"]
        ProcStats["ProcessingStats (rust/core/src/engine/stats.rs:8)"]
        LMDB[("AppStore / LMDB Storage")]
    end

    PyApp -- "update()" --> RustApp
    RustApp -- "returns" --> UpdateHandle
    UpdateHandle -- "poll stats" --> ProcStats
    UpdateHandle -- "check cache" --> LMDB
    MainFn -- "invokes" --> RustApp
    MountCall -- "spawns child" --> RustApp
```

Sources: [python/cocoindex/_internal/app.py:184-213](), [rust/core/src/engine/app.rs:38-107](), [rust/core/src/engine/stats.rs:8-16]()

---

## Update and Drop Lifecycle

### Update Lifecycle
When `app.update()` is called, an `UpdateHandle` is returned to monitor execution:
- **`stats()`**: Returns a snapshot of latest `UpdateStats` [python/cocoindex/_internal/app.py:85-89]().
- **`watch()`**: An async iterator yielding `UpdateSnapshot` objects containing stats and statuses (`RUNNING` or `READY`) [python/cocoindex/_internal/app.py:91-133]().
- **`result()`**: Awaits final completion and deserializes the root component return value [python/cocoindex/_internal/app.py:135-142]().

### Drop Lifecycle
The `app.drop()` method tears down app resources and target states. It returns a `DropHandle` to monitor cleanup progress [python/cocoindex/_internal/app.py:148-159]().
1. **Inverted Tracking**: Traverses component hierarchy to clean up target records and records tombstones.
2. **Cleanup**: Removes app states and target entries from the data store.

Sources: [python/cocoindex/_internal/app.py:52-159](), [python/cocoindex/_internal/update_stats.py:105-112]()

---

## Concurrency, Granularity, and Progress Monitoring

CocoIndex schedules processing components as independent units of concurrent work governed by `AdmissionPool` limits (`max_inflight_components`) [rust/core/src/engine/context.rs:42-44]().

### Granularity Tradeoffs
- **High Granularity**: Using `mount_each` for individual items (e.g., per-file components). Enables fine-grained incremental updates and skipping unchanged items, but increases LMDB key-value tracking overhead [docs/src/content/docs/programming_guide/app.mdx:87-95]().
- **Low Granularity**: Processing multiple items within a single component function. Reduces state tracking overhead at the expense of re-processing the entire batch when a single input changes.

### Progress Monitoring Flow
```mermaid
sequenceDiagram
    participant P as Python SDK
    participant R as Rust Engine
    participant S as ProcessingStats (rust/core/src/engine/stats.rs)

    P->>R: app.update()
    R->>S: update(op_name, mutator)
    S->>S: increment version
    S-->>P: version_rx.send(version)
    P->>S: snapshot()
    S-->>P: VersionedProcessingStats
```

Sources: [rust/core/src/engine/context.rs:37-93](), [rust/core/src/engine/stats.rs:8-93](), [python/cocoindex/_internal/app.py:76-83]()

---

# Page: Functions, Memoization, and Change Detection

# Functions, Memoization, and Change Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/programming_guide/function.mdx](docs/src/content/docs/programming_guide/function.mdx)
- [python/cocoindex/_internal/logic_propagated_to_callers.py](python/cocoindex/_internal/logic_propagated_to_callers.py)
- [python/tests/core/mod_logic_propagated_v1.py](python/tests/core/mod_logic_propagated_v1.py)
- [python/tests/core/mod_logic_propagated_v2.py](python/tests/core/mod_logic_propagated_v2.py)
- [python/tests/core/mod_logic_propagated_v3.py](python/tests/core/mod_logic_propagated_v3.py)
- [python/tests/core/mod_logic_v1.py](python/tests/core/mod_logic_v1.py)
- [python/tests/core/mod_logic_v2.py](python/tests/core/mod_logic_v2.py)
- [python/tests/core/test_component_memo.py](python/tests/core/test_component_memo.py)
- [python/tests/core/test_function_memo.py](python/tests/core/test_function_memo.py)
- [python/tests/core/test_function_misc.py](python/tests/core/test_function_misc.py)
- [python/tests/core/test_gpu_pool.py](python/tests/core/test_gpu_pool.py)
- [python/tests/core/test_logic_change_detection.py](python/tests/core/test_logic_change_detection.py)
- [python/tests/core/test_logic_propagated_to_callers.py](python/tests/core/test_logic_propagated_to_callers.py)
- [python/tests/core/test_trivial_app.py](python/tests/core/test_trivial_app.py)
- [rust/core/src/engine/logic_registry.rs](rust/core/src/engine/logic_registry.rs)
- [rust/py/src/gpu_pool.rs](rust/py/src/gpu_pool.rs)
- [rust/py/src/logic_registry.rs](rust/py/src/logic_registry.rs)
- [rust/sdk/cocoindex/src/logic.rs](rust/sdk/cocoindex/src/logic.rs)
- [rust/utils/src/gpu_pool.rs](rust/utils/src/gpu_pool.rs)

</details>



CocoIndex provides a robust programming model where data transformations are defined as Python functions decorated with `@coco.fn`. These functions are tracked by the core engine to enable **incremental processing**, **logic change detection**, **memoization**, **batching**, and **GPU resource management**.

---

## Purpose and Scope

This document details the internal architecture and usage of CocoIndex function decoration, caching primitives, change detection strategies (covering logic, inputs, and context), dependency tracking, logic propagation via callback tunnels, batching behaviors, GPU runners, and memoized return serialization.

Sources: [docs/src/content/docs/programming_guide/function.mdx:1-10]()

---

## The `@coco.fn` Decorator and Execution Model

The `@coco.fn` decorator transforms a standard Python function into a tracked CocoIndex `SyncFunction` or `AsyncFunction`. This wrapper captures the function's logic, handles execution context binding, and integrates with the Rust core engine via PyO3.

```mermaid
graph TD
    UserFn["@coco.fn User Function"] --> FunctionObj["SyncFunction or AsyncFunction"]
    FunctionObj --> ImplSync["Sync Implementation"]
    FunctionObj --> ImplAsync["Async Implementation"]
    ImplSync -.-> Register["logic_registry::register"]
    ImplAsync -.-> Register
    Register --> RustEngine["Rust Core Engine"]
```
**Title:** Function Decoration to Rust Core Mapping via `SyncFunction` and `AsyncFunction`

Sources: [python/tests/core/test_logic_change_detection.py:15](), [rust/core/src/engine/logic_registry.rs:20]()

- **Preservation of Signature**: `@coco.fn` preserves the sync or async nature of the underlying callable. Decorating a sync function yields a synchronous wrapped function; decorating an async function yields an asynchronous one [docs/src/content/docs/programming_guide/function.mdx:23-24]().
- **Component Context**: Memoized functions must run inside a processing component for caching to take effect; outside a component context, caching is silently bypassed [docs/src/content/docs/programming_guide/function.mdx:69-72]().

Sources: [docs/src/content/docs/programming_guide/function.mdx:12-24](), [python/tests/core/test_logic_change_detection.py:15]()

---

## Logic Fingerprinting and Change Detection

CocoIndex tracks three types of changes to invalidate memoized results: **logic changes**, **input changes**, and **context changes** [docs/src/content/docs/programming_guide/function.mdx:44-53]().

### 1. Logic Changes and AST Fingerprinting
A function's logic identity is determined by its source code (extracted via AST analysis), explicit `version` parameters, and `deps` values [docs/src/content/docs/programming_guide/function.mdx:41-48](). 
- **Transitive Propagation**: Logic fingerprints propagate transitively up the call chain through runtime invocations across `@coco.fn` boundaries. If `foo` (memoized) calls `bar` (also decorated) and `bar`'s logic changes, `foo`'s memo is invalidated [docs/src/content/docs/programming_guide/function.mdx:46-48]().
- **Callback Tunnels (`logic_propagated_to_callers`)**: When passing callbacks through layers with `logic_tracking="self"` or `None` (which would otherwise suppress transitive logic inheritance), `logic_propagated_to_callers(fn)` acts as a callback tunnel. It carries the callback's offered logic up to the owning frame and records it in every memo entry along the call path [python/cocoindex/_internal/logic_propagated_to_callers.py:1-15, 149-165]().
- **Link-Time Registration**: In the Rust SDK, `#[coco::function]` definitions are collected into a distributed slice (`COCO_FN_LOGIC`) and registered into the engine's `logic_registry` at startup [rust/sdk/cocoindex/src/logic.rs:1-15, 33-55]().

### 2. Input and Context Changes
- **Input Changes**: Arguments passed to `@coco.fn` functions are fingerprinted. Differing arguments invalidate the cache. Input fingerprints do not propagate transitively [docs/src/content/docs/programming_guide/function.mdx:50-51]().
- **Context Changes**: Context values accessed via `use_context()` with `detect_change=True` propagate changes transitively. If any function in a memoized call tree reads a changed context value, the parent memo is invalidated [docs/src/content/docs/programming_guide/function.mdx:52-53]().

Sources: [docs/src/content/docs/programming_guide/function.mdx:40-53](), [python/cocoindex/_internal/logic_propagated_to_callers.py:1-165](), [rust/core/src/engine/logic_registry.rs:20-60](), [rust/sdk/cocoindex/src/logic.rs:33-55]()

---

## Memoization and Input Fingerprinting

When `memo=True` is enabled, the engine checks the persistent LMDB cache before executing the function body [docs/src/content/docs/programming_guide/function.mdx:54-56]().

```mermaid
graph TD
    Call["Function Call"] --> CheckMemo["LMDB Memo Cache Lookup"]
    CheckMemo -->|Match: Logic, Inputs, Context| CacheHit["Cache Hit: Return Stored Value & Carry Target States"]
    CheckMemo -->|Miss: Any Change Detected| Execute["Execute Function Body"]
    Execute --> Store["Store Result & Target States in LMDB"]
```
Data Flow: `Call` -> `CheckMemo` -> `CacheHit` or `Execute` -> `Store`

### Customizing Memoization via `__coco_memo_key__`
Custom objects can control how they are fingerprinted by implementing the `__coco_memo_key__` method. This allows objects with volatile fields (like timestamps or counters) to expose stable identity keys (e.g., name and version) to the memoization engine [python/tests/core/test_function_memo.py:20-28]().

Sources: [docs/src/content/docs/programming_guide/function.mdx:54-64](), [python/tests/core/test_function_memo.py:20-38]()

---

## Batching and GPU Runners

CocoIndex supports concurrent batching and specialized hardware execution runners for high-throughput operations such as neural embedding and LLM inference.

- **`GPURunner` and Fractional Allocation**: The `GPURunner` class and `configure_gpu_pool()` manage multi-GPU assignment and fractional GPU capacities (e.g., `runner=coco.GPU(0.5)`), setting active device contexts (`current_gpu()`) during function execution [python/tests/core/test_gpu_pool.py:31-39, 95-97, 132-136]().
- **Batching**: Functions marked with batching parameters group concurrent single-input invocations into collection batches, supporting automatic failure isolation and retries with smaller batches [python/cocoindex/ops/sentence_transformers.py:145-165]().

```mermaid
graph TD
    subgraph "Execution Space"
        FnCall1["_gpu_work Call 1"]
        FnCall2["_gpu_work Call 2"]
    end

    subgraph "Resource Allocation Space"
        GPUPool["configure_gpu_pool(2)"]
        Runner["GPURunner (fraction=1.0)"]
        GPU0["GPU 0"]
        GPU1["GPU 1"]
    end

    FnCall1 --> Runner
    FnCall2 --> Runner
    Runner --> GPUPool
    GPUPool -->|Assigns Device 0| GPU0
    GPUPool -->|Assigns Device 1| GPU1
```
**Title:** GPU Runner Resource Allocation Mapping

Sources: [python/tests/core/test_gpu_pool.py:31-39, 128-136]()

Sources: [python/tests/core/test_gpu_pool.py:1-231](), [python/cocoindex/ops/sentence_transformers.py:122-165]()

---

## Serialization, Target States, and Cache-Hit Semantics

When a memoized function hits in the cache:
1. The function body is skipped entirely [docs/src/content/docs/programming_guide/function.mdx:78-79]().
2. The cached return value is deserialized and returned [docs/src/content/docs/programming_guide/function.mdx:78-79]().
3. Target states declared during the previous execution are automatically carried over and re-declared [docs/src/content/docs/programming_guide/function.mdx:76-79]().

### Serialization Best Practices
Memoized functions should include explicit return type annotations (and support `unpickle_safe` where appropriate) to ensure complex return types deserialize correctly rather than defaulting to generic dictionaries or lists [docs/src/content/docs/programming_guide/function.mdx:65-68](), [python/tests/core/test_component_memo.py:33-39]().

Sources: [docs/src/content/docs/programming_guide/function.mdx:65-80](), [python/tests/core/test_component_memo.py:33-47]()

---

# Page: Context and Resource Sharing

# Context and Resource Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/exception_handlers.mdx](docs/src/content/docs/advanced_topics/exception_handlers.mdx)
- [docs/src/content/docs/advanced_topics/live_component.mdx](docs/src/content/docs/advanced_topics/live_component.mdx)
- [docs/src/content/docs/common_resources/data_types.mdx](docs/src/content/docs/common_resources/data_types.mdx)
- [docs/src/content/docs/common_resources/rate_limiting.mdx](docs/src/content/docs/common_resources/rate_limiting.mdx)
- [docs/src/content/docs/connectors/iggy.mdx](docs/src/content/docs/connectors/iggy.mdx)
- [docs/src/content/docs/connectors/kafka.mdx](docs/src/content/docs/connectors/kafka.mdx)
- [docs/src/data/docs-sidebar.ts](docs/src/data/docs-sidebar.ts)
- [docs/src/data/section-grids.ts](docs/src/data/section-grids.ts)
- [examples/pdf_to_markdown/.gitignore](examples/pdf_to_markdown/.gitignore)
- [examples/pdf_to_markdown/main.py](examples/pdf_to_markdown/main.py)
- [examples/pdf_to_markdown/pdf_files/1706.03762v7.pdf](examples/pdf_to_markdown/pdf_files/1706.03762v7.pdf)
- [pyproject.toml](pyproject.toml)
- [python/cocoindex/_internal/component_ctx.py](python/cocoindex/_internal/component_ctx.py)
- [python/cocoindex/_internal/live_component.py](python/cocoindex/_internal/live_component.py)
- [python/cocoindex/_internal/serde.py](python/cocoindex/_internal/serde.py)
- [python/cocoindex/connectorkits/statediff.py](python/cocoindex/connectorkits/statediff.py)
- [python/cocoindex/resources/file.py](python/cocoindex/resources/file.py)
- [python/tests/core/test_exception_handlers.py](python/tests/core/test_exception_handlers.py)
- [python/tests/core/test_live_component.py](python/tests/core/test_live_component.py)
- [python/tests/core/test_safe_unpickle.py](python/tests/core/test_safe_unpickle.py)
- [python/tests/core/test_use_state.py](python/tests/core/test_use_state.py)
- [rust/ops_text/src/pattern_matcher.rs](rust/ops_text/src/pattern_matcher.rs)
- [rust/py/src/deadline.rs](rust/py/src/deadline.rs)
- [rust/py/src/fingerprint.rs](rust/py/src/fingerprint.rs)
- [rust/py/src/ops.rs](rust/py/src/ops.rs)
- [rust/py/src/stable_path.rs](rust/py/src/stable_path.rs)
- [rust/py/src/value.rs](rust/py/src/value.rs)
- [uv.lock](uv.lock)

</details>



## Overview and Scope

This page covers CocoIndex's hierarchical **Context and Resource Sharing** mechanism. In CocoIndex data pipelines, processing components frequently need access to shared resources such as database connection pools, LLM model clients, rate limiters, configuration objects, and authentication secrets. Rather than threading these resources manually through every function call or binding them statically to global variables, CocoIndex provides a scoped context system centered around `ContextKey`, `builder.provide()`, and `use_context()`.

This architecture enables:
- **Dependency Injection**: Cleanly passing shared services down the component tree.
- **Incremental Change Detection**: Automatically invalidating downstream memoized functions when a shared context value changes.
- **Resource Lifespan Management**: Safe setup and teardown via `AsyncExitStack` and context managers.
- **Concurrency Safety**: Coordinated execution across shared connection pools without deadlocks.

Sources: [python/cocoindex/_internal/context_keys.py:1-35](), [python/cocoindex/_internal/component_ctx.py:65-82]()

---

## Context Fundamentals: `ContextKey`, `builder.provide()`, and `use_context()`

The context system allows values to be defined at the environment or application level and retrieved within any processing component or decorated function.

### Key Components

- **`ContextKey`**: A typed identifier representing a shared resource slot. It defines whether changes to the underlying value should trigger invalidation (`detect_change`) [python/cocoindex/_internal/context_keys.py:99-110]().
- **`ContextProvider`**: Manages the mapping of context keys to their runtime values and oversees resource lifespans [python/cocoindex/_internal/context_keys.py:124-158]().
- **`builder.provide()`**: The registration API used during environment setup to bind a resource instance or factory to a `ContextKey` [python/cocoindex/_internal/environment.py:103-104]().
- **`use_context()`**: The retrieval function called within `@coco.fn` or component scopes to obtain the active resource [python/cocoindex/_internal/component_ctx.py:123-125]().

### Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        EnvSetup["Environment Setup & Builder"]
        ProcComp["Processing Component (@coco.fn)"]
    end

    subgraph "Code Entity Space"
        CKey["ContextKey[T]"]
        Prov["ContextProvider"]
        GetCtx["use_context(CKey)"]
        ExitStk["AsyncExitStack"]
    end

    EnvSetup -- "builder.provide(CKey, val)" --> Prov
    ProcComp -- "invokes" --> GetCtx
    GetCtx -- "resolves from" --> Prov
    Prov -- "manages lifespan" --> ExitStk
```
Sources: [python/cocoindex/_internal/environment.py:87-112](), [python/cocoindex/_internal/context_keys.py:124-158](), [python/cocoindex/_internal/component_ctx.py:123-125]()

---

## Change Detection on Context Values

When a `ContextKey` is configured with change detection enabled (`detect_change=True`), CocoIndex tracks the state of the context value to determine whether memoized function results remain valid across pipeline runs.

### Implementation Mechanics
1. **Fingerprinting**: If the context value implements `__coco_memo_key__` or has a registered memo key function, CocoIndex extracts a stable memo key [docs/src/content/docs/advanced_topics/memoization_keys.mdx:13-30]().
2. **Multi-level Validation**: For file-backed or stateful resources, the engine evaluates memo states (e.g., checking modification timestamps before computing content hashes) [docs/src/content/docs/advanced_topics/memoization_keys.mdx:112-120]().
3. **Propagation to Memoization**: The resulting fingerprint is incorporated into the `FnCallContext`, ensuring that any `@coco.fn(memo=True)` utilizing the context value automatically re-evaluates when the shared resource updates [python/cocoindex/_internal/function.py:187-202]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        SharedRes["Shared Resource / Config"]
    end

    subgraph "Code Entity Space"
        CK["ContextKey"]
        MemoKey["__coco_memo_key__()"]
        FP["Fingerprint"]
        MemoStore["Memo Entry (LMDB)"]
    end

    SharedRes -- "implements" --> MemoKey
    CK -- "tracks" --> MemoKey
    MemoKey -- "derives" --> FP
    FP -- "stored in" --> MemoStore
```
Sources: [python/cocoindex/_internal/context_keys.py:160-175](), [python/cocoindex/_internal/function.py:187-202](), [docs/src/content/docs/advanced_topics/memoization_keys.mdx:13-30]()

---

## Resource Lifecycle Management

CocoIndex leverages Python's `AsyncExitStack` inside `ContextProvider` to safely initialize and teardown shared resources. This guarantees that database pools, HTTP clients, and model runtimes are properly disposed of when an application drops or shuts down.

- **`provide_with(key, cm)`**: Accepts a standard Python context manager. The resource enters upon provision and exits during cleanup [python/cocoindex/_internal/environment.py:106-107]().
- **`provide_async_with(key, cm)`**: Accepts an asynchronous context manager for resources requiring async setup sequences [python/cocoindex/_internal/environment.py:109-112]().

Sources: [python/cocoindex/_internal/environment.py:87-112](), [python/cocoindex/_internal/context_keys.py:124-158]()

---

## Sharing Connections, Models, and Configurations

Using `ContextKey` prevents hardcoded credentials or connection strings from polluting target states and processing logic.

1. **Stable Identity**: The string identifier `ContextKey.key` serves as part of the stable tracking record. Changing connection passwords or host endpoints does not break the logical entity identity [dev/agent-skills/target-connector/SKILL.md:130-148]().
2. **Late Binding**: Target action sinks and custom connectors resolve connections dynamically at execution time via the injected context provider [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:128-132]().
3. **Rate Limiters**: Rate limiting resources can be shared globally across parallel components via context keys to enforce strict API call quotas [docs/src/content/docs/common_resources/rate_limiting.mdx:1-30]().

| Role | Entity | Usage |
| :--- | :--- | :--- |
| **Identity** | `ContextKey.key` | Included in `TrackingRecord` or `TargetState` key. |
| **Resolution** | `context_provider.get()` | Used inside `TargetActionSink` or components to get the live connection. |

Sources: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:128-152](), [dev/agent-skills/target-connector/SKILL.md:130-148]()

---

## Concurrency and Context Isolation

Context sharing operates within CocoIndex's concurrency framework, governed by `max_inflight_components` (defaulting to 1024) [docs/src/content/docs/advanced_topics/concurrency_control.mdx:9-11]().

- **Deadlock Prevention**: When a component executes `use_mount()`, it yields its concurrency token while awaiting children. This ensures that shared database pools or worker queues do not deadlock when parent components block on children that cannot acquire execution slots [docs/src/content/docs/advanced_topics/concurrency_control.mdx:35-38]().
- **Configuration Tuning**: Limits and global execution options are adjustable via `AppConfig` or environment variables such as `COCOINDEX_MAX_INFLIGHT_COMPONENTS` [python/cocoindex/_internal/app.py:177-182]().

Sources: [docs/src/content/docs/advanced_topics/concurrency_control.mdx:1-38](), [python/cocoindex/_internal/app.py:177-182]()

---

# Page: Target States and Connectors

# Target States and Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/agent-skills/target-connector/SKILL.md](dev/agent-skills/target-connector/SKILL.md)
- [docs/src/content/docs/advanced_topics/custom_target_connector.mdx](docs/src/content/docs/advanced_topics/custom_target_connector.mdx)
- [docs/src/content/docs/programming_guide/target_state.mdx](docs/src/content/docs/programming_guide/target_state.mdx)
- [python/cocoindex/_internal/target_state.py](python/cocoindex/_internal/target_state.py)
- [python/cocoindex/connectors/falkordb/_cypher.py](python/cocoindex/connectors/falkordb/_cypher.py)
- [python/cocoindex/connectors/neo4j/_cypher.py](python/cocoindex/connectors/neo4j/_cypher.py)
- [python/tests/cli/flat_target_app.py](python/tests/cli/flat_target_app.py)
- [python/tests/common/__init__.py](python/tests/common/__init__.py)
- [python/tests/common/inspect_utils.py](python/tests/common/inspect_utils.py)
- [python/tests/common/target_states.py](python/tests/common/target_states.py)
- [python/tests/core/test_app_drop.py](python/tests/core/test_app_drop.py)
- [python/tests/core/test_attachment_target_states.py](python/tests/core/test_attachment_target_states.py)
- [python/tests/core/test_flat_target_states.py](python/tests/core/test_flat_target_states.py)
- [python/tests/core/test_ownership_transfer.py](python/tests/core/test_ownership_transfer.py)
- [python/tests/core/test_target_sink_identity.py](python/tests/core/test_target_sink_identity.py)
- [rust/core/src/engine/target_state.rs](rust/core/src/engine/target_state.rs)
- [rust/py/src/target_state.rs](rust/py/src/target_state.rs)
- [rust/sdk/cocoindex/src/connectors/falkordb.rs](rust/sdk/cocoindex/src/connectors/falkordb.rs)
- [rust/sdk/cocoindex/src/connectors/neo4j.rs](rust/sdk/cocoindex/src/connectors/neo4j.rs)
- [rust/sdk/cocoindex/src/profile.rs](rust/sdk/cocoindex/src/profile.rs)
- [rust/sdk/cocoindex/src/resources/live_map.rs](rust/sdk/cocoindex/src/resources/live_map.rs)
- [rust/sdk/cocoindex/src/target_state.rs](rust/sdk/cocoindex/src/target_state.rs)
- [rust/sdk/cocoindex/tests/live_map.rs](rust/sdk/cocoindex/tests/live_map.rs)
- [rust/sdk/cocoindex/tests/target_state.rs](rust/sdk/cocoindex/tests/target_state.rs)

</details>



## Purpose and Scope

Target states represent the declarative "desired state" of external systems (databases, file systems, cloud storage) in CocoIndex. Unlike traditional ETL pipelines that push imperative commands, CocoIndex computes a diff between the current state of an external system and the state declared by processing components.

This page details the implementation of `TargetHandler`, the reconciliation model, high-level abstractions like `DirTarget`, `TableTarget`, and `CollectionTarget`, ownership transfer between components, and minimal create/update/delete syncing.

Sources: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:1-10](), [dev/agent-skills/target-connector/SKILL.md:1-15]()

## Declarative Target Model and Reconciliation Loop

In CocoIndex, a target is not just a destination for data; it is a managed state. The core engine tracks what was previously written to a target using **tracking records** stored in the internal state database (LMDB).

### The Reconciliation Process

The reconciliation process follows these steps:
1. **Declaration**: A processing component calls `coco.declare_target_state()` (or high-level wrappers like `declare_row` and `declare_file`) with a provider's target state handle [python/tests/core/test_component_target_states.py:35-35]().
2. **Reconciliation**: The engine invokes `TargetHandler.reconcile()`. This method compares the `desired_target_state` with `prev_possible_records` fetched from the internal state [python/cocoindex/_internal/target_state.py:98-107](), [rust/core/src/engine/target_state.rs:137-142]().
3. **Action Generation**: If a change is detected, the handler returns a `TargetReconcileOutput` containing an `action`, a `TargetActionSink`, a `tracking_record`, and optional `child_invalidation` [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:60-65](), [dev/agent-skills/target-connector/SKILL.md:81-86]().
4. **Execution**: The `TargetActionSink` executes the accumulated actions in batch against the external system [rust/py/src/target_state.rs:30-40](), [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:124-132]().

**Diagram: Target State Reconciliation Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserDecl["'Sync this record to the external database'"]
    end

    subgraph "Code Entity Space (Python SDK)"
        PC["Processing Component"]
        DTS["coco.declare_target_state()"]
        TH["TargetHandler.reconcile()"]
        TAS["TargetActionSink"]
    end

    subgraph "Core Engine (Rust)"
        RE["TargetStateProvider"]
        LMDB["Internal State (LMDB)"]
        Batcher["TargetActionSinkKeeper"]
    end

    subgraph "External System"
        Ext["Postgres / LocalFS / VectorDB"]
    end

    UserDecl --> PC
    PC --> DTS
    DTS --> RE
    RE -- "Fetch Prev Records" --> LMDB
    RE -- "Invoke reconcile()" --> TH
    TH -- "Return TargetReconcileOutput" --> RE
    RE -- "Queue Action" --> Batcher
    Batcher -- "Batch Apply" --> TAS
    TAS -- "Execute I/O" --> Ext
```

Sources: [python/cocoindex/_internal/target_state.py:98-115](), [rust/core/src/engine/target_state.rs:126-163](), [rust/py/src/target_state.rs:27-32]()

## Target Abstractions (`DirTarget`, `TableTarget`, `CollectionTarget`)

CocoIndex provides specialized abstractions for different data shapes, structured around a container-to-element hierarchy.

| Abstraction | Container Level | Element Level | Core Methods / APIs |
| :--- | :--- | :--- | :--- |
| **TableTarget** | Table Handler | Row Handler (`declare_row`) | Manages DDL (schema) and DML (rows) with minimal row upserts/deletes. |
| **DirTarget** | Directory Handler | File Handler (`declare_file`) | Manages directories and file contents on local or cloud storage. |
| **CollectionTarget** | Collection Handler | Item Handler | General key-value / collection synchronization. |

### APIs: `declare_row` and `declare_file`
- **`declare_row`**: Used within table-oriented connectors to declare individual table rows against a table target provider.
- **`declare_file`**: Used within file and directory connectors (such as `LocalFS`) to declare file assets under a directory target [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:9]().

### Child Invalidation and Provider Generations
When a container target (like a table or directory) undergoes structural changes, its children might be invalidated:
- **`destructive`**: Forces all children to be treated as new, ignoring previous tracking records (e.g., table dropped and recreated) [dev/agent-skills/target-connector/SKILL.md:66-66]().
- **`lossy`**: Keeps previous records but sets `prev_may_be_missing=True`, forcing an upsert if backend state is uncertain (e.g., column removed) [dev/agent-skills/target-connector/SKILL.md:67-67]().

Sources: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:9](), [dev/agent-skills/target-connector/SKILL.md:59-68]()

## Ownership Transfer and Component Lifecycle

Target states in CocoIndex belong to specific processing components. When processing components change across pipeline runs (e.g., when routing moves from component `C1` to `C2`), target state ownership automatically transfers [python/tests/core/test_ownership_transfer.py:81-108]().

### How Ownership Transfer Works
1. During an update, multiple processing components may declare desire for the same target state key.
2. The core engine tracks the active owner path for each stable key.
3. If component `C2` declares a target previously owned by `C1`, the engine re-assigns ownership to `C2` without unnecessarily deleting and re-inserting the external record if the value is unchanged [python/tests/core/test_ownership_transfer.py:110-135]().
4. If a component stops declaring a target state and no other component takes ownership, the engine triggers a deletion action via `reconcile()` with `NON_EXISTENCE`.

**Diagram: Ownership Transfer Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMigrate["'Transfer data ownership from component C1 to C2'"]
    end

    subgraph "Code Entity Space"
        C1["Processing Component C1"]
        C2["Processing Component C2"]
        Decl["coco.declare_target_state()"]
    end

    subgraph "Core Engine (Rust)"
        StateStore["State Store (LMDB)"]
        OwnerRegistry["Target Owner Registrar"]
        Reconciler["Target Reconcile Engine"]
    end

    UserMigrate --> C1
    UserMigrate --> C2
    C1 -. "Stops declaring key 'x'" .-> Decl
    C2 -- "Declares key 'x'" --> Decl
    Decl --> OwnerRegistry
    OwnerRegistry -- "Detect Ownership Change (C1 -> C2)" --> Reconciler
    Reconciler -- "Update Owner in LMDB" --> StateStore
```

Sources: [python/tests/core/test_ownership_transfer.py:81-195]()

## Implementation Details: `TargetHandler`, `TargetActionSink`, and Batching

### `TargetHandler` Protocol
Connectors implement the `TargetHandler` protocol [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:32-46]():
- `reconcile()` must be **non-blocking** and **free of side effects** [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:66-67]().
- Returns `TargetReconcileOutput` or `None` [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:63-64]().

### `TargetActionSink` and Batching
The `TargetActionSink` groups and applies actions against external systems [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:124-132]():
- Supports sync (`TargetActionSink.from_fn()`) and async (`TargetActionSink.from_async_fn()`) callbacks [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:127-132]().
- The engine uses `TargetActionSinkKeeper` and internal batch queues to coalesce actions across concurrent processing components into unified external sink calls [rust/core/src/engine/target_state.rs:149-152]().

Sources: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:32-132](), [rust/core/src/engine/target_state.rs:126-163](), [rust/py/src/target_state.rs:27-171]()

## Key APIs for Developers

- `coco.declare_target_state(state)`: Declares a target state for reconciliation [python/tests/core/test_component_target_states.py:35-35]().
- `TargetHandler.reconcile(key, desired, prev, may_be_missing)`: Protocol method for state comparison [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:33-39]().
- `TargetActionSink.from_fn(fn)` / `from_async_fn(fn)`: Creates an action sink for external batch execution [python/cocoindex/_internal/target_state.py:151-169]().
- `ChildTargetDef`: Wraps child handlers for container target reconciliation [rust/sdk/cocoindex/src/target_state.rs:180-182]().

Sources: [python/cocoindex/_internal/target_state.py:151-169](), [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:32-46](), [rust/sdk/cocoindex/src/target_state.rs:180-195]()

---

# Page: Live Mode and Live Components

# Live Mode and Live Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/exception_handlers.mdx](docs/src/content/docs/advanced_topics/exception_handlers.mdx)
- [docs/src/content/docs/advanced_topics/live_component.mdx](docs/src/content/docs/advanced_topics/live_component.mdx)
- [docs/src/content/docs/common_resources/live_map.mdx](docs/src/content/docs/common_resources/live_map.mdx)
- [docs/src/content/docs/connectors/iggy.mdx](docs/src/content/docs/connectors/iggy.mdx)
- [docs/src/content/docs/connectors/kafka.mdx](docs/src/content/docs/connectors/kafka.mdx)
- [docs/src/content/docs/connectors/surrealdb.mdx](docs/src/content/docs/connectors/surrealdb.mdx)
- [docs/src/content/docs/programming_guide/live_mode.mdx](docs/src/content/docs/programming_guide/live_mode.mdx)
- [python/cocoindex/_internal/component_ctx.py](python/cocoindex/_internal/component_ctx.py)
- [python/cocoindex/_internal/live_component.py](python/cocoindex/_internal/live_component.py)
- [python/cocoindex/_internal/serde.py](python/cocoindex/_internal/serde.py)
- [python/cocoindex/resources/live_map.py](python/cocoindex/resources/live_map.py)
- [python/tests/connectors/test_surrealdb_target.py](python/tests/connectors/test_surrealdb_target.py)
- [python/tests/core/test_exception_handlers.py](python/tests/core/test_exception_handlers.py)
- [python/tests/core/test_live_component.py](python/tests/core/test_live_component.py)
- [python/tests/core/test_safe_unpickle.py](python/tests/core/test_safe_unpickle.py)
- [python/tests/core/test_use_state.py](python/tests/core/test_use_state.py)
- [python/tests/resources/test_live_map.py](python/tests/resources/test_live_map.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)

</details>



## Purpose and Scope

Live mode enables CocoIndex applications to process data continuously rather than in one-time batches. When an app is updated with `live=True` [rust/core/src/engine/app.rs:17-24](), it remains active, reacting to incremental changes from data sources in real-time. This functionality is powered by the **LiveComponent** protocol and specialized abstractions like `LiveMapFeed`, `LiveMapView`, and `LiveMap` [python/cocoindex/_internal/live_component.py:167-221](), [python/cocoindex/resources/live_map.py:1-17](), which allow connectors and in-memory collections to stream updates directly into the processing pipeline.

Sources: [python/cocoindex/_internal/live_component.py:93-98](), [python/cocoindex/resources/live_map.py:1-17](), [rust/core/src/engine/app.rs:17-24]()

---

## The LiveComponent Protocol

A **LiveComponent** is a specialized class that defines both a full-scan initialization and a long-running incremental update loop. This is the primary mechanism for building components that watch for external events (like file system changes).

### Protocol Definition
A class qualifies as a `LiveComponent` if it implements the following methods:

| Method | Role |
| :--- | :--- |
| `process(self)` | Performs a full scan of the data source. Mounts all initial child components and declares target states. |
| `process_live(self, operator)` | The continuous entry point. Orchestrates incremental updates and deletions using the provided operator. |

CocoIndex validates this protocol during the mounting phase [python/cocoindex/_internal/live_component.py:47-57](). To prevent recursive complexity and context leaks, `process_live` is restricted from calling `coco.mount()`, `mount_each()`, or `use_mount()` directly via `check_not_in_process_live` [python/cocoindex/_internal/live_component.py:84-97](); it must use the provided `operator`.

Sources: [python/cocoindex/_internal/live_component.py:47-57](), [python/cocoindex/_internal/live_component.py:84-138]()

### LiveComponentOperator
The `LiveComponentOperator` is the interface between the Python component and the engine's live controller [rust/core/src/engine/live_component.rs:103-163]().

*   **`update_full()`**: Triggers the `process()` method. It blocks until all resulting work is complete and garbage-collects any children that were not re-mounted during the call [python/cocoindex/_internal/live_component.py:111-171]().
*   **`update(subpath, fn, *args, **kwargs)`**: Mounts or updates a single child component at a specific subpath.
*   **`delete(subpath)`**: Removes a child component and its associated target states.
*   **`mark_ready()`**: Signals that the component has finished its initial catch-up and is now tracking live events [python/tests/core/test_live_component.py:61-64]().
*   **`report_exception(exc)`**: Surfaces exceptions from the `process_live` body through the parent's exception handler chain.

Sources: [python/cocoindex/_internal/live_component.py:111-171](), [python/tests/core/test_live_component.py:61-64]()

---

## Live Data Abstractions

### LiveMapFeed and LiveMapView
These protocols represent collections of data that can be "watched" for changes.

*   **`LiveMapFeed`**: For sources that only stream changes. It provides a `watch(subscriber)` method [python/cocoindex/_internal/live_component.py:164-182]().
*   **`LiveMapView`**: For sources that have a scannable current state. It extends `LiveMapFeed` by adding `__aiter__` for initial scanning.

### LiveMap
`LiveMap[K, V]` is an in-memory keyed collection that bridges producing and consuming logic. The producer side declares entries as **target states**, while the consumer reads it as a `LiveMapView` via `coco.mount_each`. It uses a shared container sink to recover the Python object during reconciliation.

Sources: [python/cocoindex/resources/live_map.py:1-17](), [python/cocoindex/resources/live_map.py:105-140](), [python/cocoindex/_internal/live_component.py:167-221]()

```mermaid
graph TD
    subgraph "Python Entity Space"
        LMF["LiveMapFeed / LiveMapView python/cocoindex/_internal/live_component.py"]
        LMS["LiveMapSubscriber python/cocoindex/_internal/live_component.py"]
        LCO["LiveComponentOperator python/cocoindex/_internal/live_component.py"]
        LMAP["LiveMap python/cocoindex/resources/live_map.py"]
    end

    subgraph "Rust Engine Entity Space"
        LCC["LiveComponentController rust/core/src/engine/live_component.rs"]
        LCS["LiveComponentState rust/core/src/engine/live_component.rs"]
    end

    LMAP -- "is a" --> LMF
    LMF -- "watch(subscriber)" --> LMS
    LMS -- "update_all() / mark_ready()" --> LCO
    LCO -- "update_async() / delete_async()" --> LCC
    LCC -- "manages" --> LCS
```
**Diagram: Live Data Flow from Python Feeds to Rust Engine**

Sources: [python/cocoindex/_internal/live_component.py:167-221](), [python/cocoindex/resources/live_map.py:35-51](), [rust/core/src/engine/live_component.rs:103-163]()

---

## Implementation and Lifecycle

### Catch-up vs. Live Mode
If an app is updated without `live=True` (catch-up mode), the `mark_ready()` call inside `process_live` will terminate the task immediately after the initial scan [python/tests/core/test_live_component.py:103-122](). This ensures that catch-up runs complete deterministically. In full live mode, `mark_ready()` signals the `App` that it can return from updates, but the component task continues to run in the background.

Sources: [python/cocoindex/_internal/live_component.py:100-138](), [python/tests/core/test_live_component.py:103-137]()

### Live-Aware Connectors

#### Local Filesystem (`localfs`)
The file system watcher utilities implement `LiveMapView`, performing an initial scan via directory walking and maintaining a watcher loop for OS file events (Add/Modify/Delete).

Sources: [python/cocoindex/connectors/localfs/_source.py:72-104]()

#### PostgreSQL (`postgres`)
The `PgTableSource` provides `RowFetcher` supporting sync and async iteration, serving initial `(key, row)` pairs required for incremental and live synchronization pipelines.

Sources: [python/cocoindex/connectors/postgres/_source.py:79-104]()

---

## System Architecture

```mermaid
graph LR
    subgraph "Python Runtime"
        App["App.update(live=True) rust/core/src/engine/app.rs"]
        LC["LiveComponent.process_live() python/cocoindex/_internal/live_component.py"]
        OP["LiveComponentOperator python/cocoindex/_internal/live_component.py"]
        LMAP["LiveMap.declare_entry() python/cocoindex/resources/live_map.py"]
    end

    subgraph "Rust Engine"
        LCC["LiveComponentController rust/core/src/engine/live_component.rs"]
        LCS["LiveComponentState rust/core/src/engine/live_component.rs"]
    end

    App -- "triggers" --> LC
    LC -- "calls" --> OP
    LMAP -- "notifies via sink" --> LC
    OP -- "FFI call" --> LCC
    LCC -- "updates" --> LCS
```
**Diagram: Live Component Lifecycle and Control Signals**

Sources: [rust/core/src/engine/live_component.rs:103-163](), [python/cocoindex/_internal/api.py:345-365](), [python/cocoindex/_internal/live_component.py:100-138](), [python/cocoindex/resources/live_map.py:166-186]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/plans/rust-sdk-ergonomics.md](dev/plans/rust-sdk-ergonomics.md)
- [docs/src/content/docs/advanced_topics/concurrency_control.mdx](docs/src/content/docs/advanced_topics/concurrency_control.mdx)
- [docs/src/content/docs/advanced_topics/memoization_keys.mdx](docs/src/content/docs/advanced_topics/memoization_keys.mdx)
- [python/cocoindex/_internal/batching.py](python/cocoindex/_internal/batching.py)
- [python/cocoindex/_internal/stable_path.py](python/cocoindex/_internal/stable_path.py)
- [python/cocoindex/_internal/typing.py](python/cocoindex/_internal/typing.py)
- [python/tests/core/test_concurrency_control.py](python/tests/core/test_concurrency_control.py)
- [python/tests/core/test_memo_state_validation.py](python/tests/core/test_memo_state_validation.py)
- [python/tests/ops/test_sentence_transformer_embedder.py](python/tests/ops/test_sentence_transformer_embedder.py)
- [rust/core/src/engine/admission.rs](rust/core/src/engine/admission.rs)
- [rust/core/src/engine/runtime.rs](rust/core/src/engine/runtime.rs)
- [rust/py_utils/src/convert.rs](rust/py_utils/src/convert.rs)
- [rust/py_utils/src/error.rs](rust/py_utils/src/error.rs)
- [rust/py_utils/src/future.rs](rust/py_utils/src/future.rs)
- [rust/utils/src/batching.rs](rust/utils/src/batching.rs)
- [rust/utils/src/error.rs](rust/utils/src/error.rs)

</details>



Advanced topics cover features for building production-grade data pipelines, including custom connector development, fine-grained control over change detection (memoization), error handling strategies, and managing isolated environments for multi-tenancy or testing.

## [Custom Target Connectors](#4.1)

CocoIndex allows you to extend its reach by building custom target connectors. This is done by implementing the `TargetHandler` protocol [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:32-46](). Custom connectors manage the lifecycle of data in external systems (databases, APIs, or files) by reconciling the "desired state" declared in Python with the "actual state" in the external system.

Key concepts for custom connectors:
- **TargetHandler**: Implements `reconcile()` to compare states and `attachments()` for auxiliary data [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:27-46]().
- **Tracking Records**: Minimal, serializable data (typically frozen dataclasses) used to detect changes on future runs [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:74-88]().
- **Sinks and Actions**: Connectors use `TargetActionSink` to batch and execute I/O operations against external systems [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:107-126]().
- **Child Invalidation**: Mechanisms like `"destructive"` or `"lossy"` to signal how container changes (e.g., table drops) affect children (e.g., rows) [dev/agent-skills/target-connector/SKILL.md:55-64]().

For details, see [Custom Target Connectors](#4.1).

**Sources**: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:9-165](), [dev/agent-skills/target-connector/SKILL.md:16-110]()

## [Memoization Keys and Memo States](#4.2)

CocoIndex uses a sophisticated change detection system to enable incremental processing. While basic types are handled automatically, you can customize how complex objects are fingerprinted and validated.

- **Memoization Keys**: Control fingerprints via `__coco_memo_key__` on the class, `register_memo_key_function` for third-party types [docs/src/content/docs/advanced_topics/memoization_keys.mdx:32-76](), or `memo_key=` at the call site [docs/src/content/docs/advanced_topics/memoization_keys.mdx:81-110]().
- **Memo States**: Implement state functions like `__coco_memo_state__` to perform multi-level validation, such as checking a file's `mtime` before performing a more expensive content hash [python/tests/core/test_memo_state_validation.py:41-47](), [docs/src/content/docs/advanced_topics/memoization_keys.mdx:112-130]().
- **NotMemoKeyable**: A marker type to opt out of memoization for stateful types that should never be cached [docs/src/content/docs/advanced_topics/memoization_keys.mdx:4-6]().

For details, see [Memoization Keys and Memo States](#4.2).

**Sources**: [docs/src/content/docs/advanced_topics/memoization_keys.mdx:8-130](), [python/tests/core/test_memo_state_validation.py:29-48]()

## [Exception Handling and Concurrency](#4.3)

CocoIndex provides robust mechanisms for managing concurrent execution and isolating failures within a pipeline.

- **Concurrency Control**: Limit simultaneous processing components using `max_inflight_components` in `AppConfig` or the `COCOINDEX_MAX_INFLIGHT_COMPONENTS` env var [python/tests/core/test_concurrency_control.py:115-126](), [python/tests/core/test_concurrency_control.py:200-216](), [docs/src/content/docs/advanced_topics/concurrency_control.mdx:9-33]().
- **Deadlock Prevention**: The engine automatically releases concurrency slots when a parent component mounts a child, ensuring progress even with a limit of 1 [python/tests/core/test_concurrency_control.py:167-178](), [docs/src/content/docs/advanced_topics/concurrency_control.mdx:35-38]().
- **Failure Isolation**: Failure behavior is determined by how components are mounted (e.g., `use_mount` vs `mount`), allowing for granular error boundaries, alongside runtime cancellation handling via `CancelledError` [rust/utils/src/error.rs:18-20](), [rust/py_utils/src/error.rs:66-77]().

For details, see [Exception Handling and Concurrency](#4.3).

**Sources**: [docs/src/content/docs/advanced_topics/concurrency_control.mdx:1-38](), [python/tests/core/test_concurrency_control.py:114-220](), [rust/py_utils/src/error.rs:66-86]()

## [Configuration, Environments, and Internal Storage](#4.4)

Manage how CocoIndex stores its internal state and how different apps are isolated from one another.

- **Settings**: Configure `db_path` and LMDB tuning parameters like map size and maximum databases [docs/src/content/docs/advanced_topics/multiple_environments.mdx:8-36]().
- **Environments**: Create isolated `Environment` instances to support multi-tenancy or testing without state leakage [docs/src/content/docs/advanced_topics/multiple_environments.mdx:8-36]().
- **Internal Storage**: CocoIndex persists state in LMDB. Settings can be loaded from environment variables like `COCOINDEX_DB` and related tuning options [rust/core/src/engine/runtime.rs:9-18]().

For details, see [Configuration, Environments, and Internal Storage](#4.4).

**Sources**: [docs/src/content/docs/advanced_topics/multiple_environments.mdx:1-156](), [rust/core/src/engine/runtime.rs:9-34]()

## [Structural Code Analysis (code_ast and code_match)](#4.5)

CocoIndex includes advanced crates for analyzing and matching source code structure, which underpin code-aware chunking and semantic search.

- **code_ast**: Provides a Tree-sitter language registry and source-view layer for identifying code elements and positions.
- **code_match**: A pattern matching engine using metavariables and a DP algorithm for structural search across different programming languages.

For details, see [Structural Code Analysis (code_ast and code_match)](#4.5).

## System Integration Maps

The following diagrams illustrate how advanced concepts bridge high-level Python logic and the underlying engine execution.

### Target State Reconciliation Lifecycle
This diagram shows how `TargetHandler` and `TargetActionSink` interact with the core reconciliation engine.

```mermaid
flowchart TD
    subgraph Python_Logic["Python Connector Implementation"]
        TH["TargetHandler"]
        TAS["TargetActionSink"]
        TR["TrackingRecord"]
    end

    subgraph Core_Engine["Reconciliation Engine"]
        Desired["Desired State"]
        PrevRecs["prev_possible_records"]
        RecFn["reconcile()"]
    end

    Desired --> RecFn
    PrevRecs --> RecFn
    RecFn -- "invokes" --> TH
    TH -- "returns" --> TRO["TargetReconcileOutput"]
    TRO -- "contains Action" --> TAS
    TAS -- "executes I/O" --> External["External System"]
    TRO -- "updates" --> TR
```
**Sources**: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:27-165](), [dev/agent-skills/target-connector/SKILL.md:16-110]()

### Memoization and Fingerprinting Flow
This diagram maps the Python-level memoization customization to the engine's change detection logic.

```mermaid
flowchart LR
    subgraph Object_Space["Python Object Space"]
        Obj["User Object"]
        KeyFn["__coco_memo_key__"]
        StateFn["__coco_memo_state__"]
    end

    subgraph Fingerprint_Logic["Memoization Engine"]
        MF["memo_fingerprint()"]
        SFE["State Validation"]
        Outcome["MemoStateOutcome"]
    end

    subgraph Storage["Internal Storage (LMDB)"]
        PrevState["Stored prev_state"]
    end

    Obj --> KeyFn
    KeyFn --> MF
    MF --> SFE
    SFE -- "calls with" --> PrevState
    SFE --> StateFn
    StateFn --> Outcome
    Outcome -- "memo_valid?" --> Decision{"Reuse Cache?"}
```
**Sources**: [docs/src/content/docs/advanced_topics/memoization_keys.mdx:8-130](), [python/cocoindex/_internal/typing.py:71-92]()

---

# Page: Custom Target Connectors

# Custom Target Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/agent-skills/target-connector/SKILL.md](dev/agent-skills/target-connector/SKILL.md)
- [docs/src/content/docs/advanced_topics/custom_target_connector.mdx](docs/src/content/docs/advanced_topics/custom_target_connector.mdx)
- [docs/src/content/docs/connectors/lancedb.mdx](docs/src/content/docs/connectors/lancedb.mdx)
- [python/cocoindex/_internal/target_state.py](python/cocoindex/_internal/target_state.py)
- [python/cocoindex/connectors/doris/_target.py](python/cocoindex/connectors/doris/_target.py)
- [python/cocoindex/connectors/lancedb/_target.py](python/cocoindex/connectors/lancedb/_target.py)
- [python/cocoindex/connectors/localfs/_target.py](python/cocoindex/connectors/localfs/_target.py)
- [python/cocoindex/connectors/postgres/_target.py](python/cocoindex/connectors/postgres/_target.py)
- [python/cocoindex/connectors/qdrant/_target.py](python/cocoindex/connectors/qdrant/_target.py)
- [python/cocoindex/connectors/sqlite/_target.py](python/cocoindex/connectors/sqlite/_target.py)
- [python/cocoindex/connectors/surrealdb/_target.py](python/cocoindex/connectors/surrealdb/_target.py)
- [python/tests/common/target_states.py](python/tests/common/target_states.py)
- [python/tests/connectors/test_doris_target_ddl_swallow.py](python/tests/connectors/test_doris_target_ddl_swallow.py)
- [python/tests/connectors/test_lancedb_target.py](python/tests/connectors/test_lancedb_target.py)
- [python/tests/connectors/test_sqlite_target.py](python/tests/connectors/test_sqlite_target.py)
- [python/tests/core/test_component_target_states.py](python/tests/core/test_component_target_states.py)
- [python/tests/core/test_provider_generation.py](python/tests/core/test_provider_generation.py)
- [python/tests/core/test_target_sink_identity.py](python/tests/core/test_target_sink_identity.py)
- [rust/core/src/engine/target_state.rs](rust/core/src/engine/target_state.rs)
- [rust/core/src/state_store/submit_session.rs](rust/core/src/state_store/submit_session.rs)
- [rust/core/tests/target_owner_cleanup.rs](rust/core/tests/target_owner_cleanup.rs)
- [rust/py/src/target_state.rs](rust/py/src/target_state.rs)
- [rust/sdk/cocoindex/src/profile.rs](rust/sdk/cocoindex/src/profile.rs)
- [rust/sdk/cocoindex/src/resources/live_map.rs](rust/sdk/cocoindex/src/resources/live_map.rs)
- [rust/sdk/cocoindex/src/target_state.rs](rust/sdk/cocoindex/src/target_state.rs)
- [rust/sdk/cocoindex/tests/live_map.rs](rust/sdk/cocoindex/tests/live_map.rs)
- [rust/sdk/cocoindex/tests/target_state.rs](rust/sdk/cocoindex/tests/target_state.rs)

</details>



## Purpose and Scope

This document explains how to build custom target connectors in CocoIndex. Target connectors bridge CocoIndex's declarative target state system to external systems (databases, vector stores, file systems, etc.). They handle synchronization by determining what changed between the desired state and the previously tracked state, and then applying the necessary actions (Create, Update, Delete) to the external system.

This page covers the `TargetHandler` protocol, tracking records, the reconciliation loop, action sinks, root vs. container targets, attachment providers, statediff, and idempotency best practices.

## Target Connector Architecture

Target connectors are built on a declarative model: "Target = F(Source)". Instead of writing imperative "save" or "delete" logic, you define a handler that describes the desired state. CocoIndex then reconciles this with its internal tracking records to compute minimal updates.

### Key Data Types

| Type | Purpose | Implementation File |
| :--- | :--- | :--- |
| `TargetHandler` | Protocol implementing `reconcile()` to compare desired vs. tracked state. | [python/cocoindex/_internal/target_state.py:197-205]() |
| `TargetActionSink` | Executes actions against the external system (e.g., SQL execution). | [python/cocoindex/_internal/target_state.py:143-163]() |
| `Tracking Record` | Persisted metadata (dataclass/struct) used for change detection. | [python/cocoindex/connectors/localfs/_target.py:174-178]() |
| `TargetReconcileOutput` | The result of reconciliation: an action, a sink, and a new tracking record. | [python/cocoindex/_internal/target_state.py:188-195]() |

### Title: Target Connector Data Flow

```mermaid
graph TD
    subgraph "CocoIndex Core (Rust)"
        Tracker["LMDB Tracking Database"]
        Engine["Reconciliation Engine"]
    end

    subgraph "Python Connector (Code Entity Space)"
        Handler["PyTargetHandler.reconcile()"]
        Sink["PyTargetActionSink.apply()"]
    end

    subgraph "External System"
        DB["Postgres / Qdrant / LanceDB"]
    end

    Engine -->|"1. prev_possible_records"| Handler
    Handler -->|"2. TargetReconcileOutput"| Engine
    Engine -->|"3. Persist Tracking Record"| Tracker
    Engine -->|"4. Execute Batch Actions"| Sink
    Sink -->|"5. asyncpg / lancedb / qdrant_client"| DB
```

**Sources:**
- [rust/py/src/target_state.rs:99-165]()
- [python/cocoindex/_internal/target_state.py:188-205]()
- [python/cocoindex/connectors/postgres/_target.py:4-7]()

## The TargetHandler Protocol

The core of any target connector is the `TargetHandler`. It must implement the `reconcile` method, which is called by the engine to determine what work needs to be done.

### reconcile() Implementation

The `reconcile` function signature in the Python layer is as follows:

```python
def reconcile(
    self,
    key: StableKey,
    desired_target_state: ValueT | NonExistenceType,
    prev_possible_records: Collection[TrackingRecordT],
    prev_may_be_missing: bool,
    /,
) -> TargetReconcileOutput[...] | None:
    ...
```

1.  **key**: A `StableKey` identifying the specific resource (e.g., a table name or file path). [python/cocoindex/connectors/sqlite/_target.py:57-61]()
2.  **desired_target_state**: The data the user wants to exist. If it is `NON_EXISTENCE`, the target should be deleted. [python/cocoindex/_internal/target_state.py:20-21]()
3.  **prev_possible_records**: Tracking records from previous successful runs. If empty, the target is new. [rust/py/src/target_state.rs:104-105]()
4.  **prev_may_be_missing**: If `True`, the external system might have lost the data (e.g., a table was dropped), and the connector should force an upsert even if the tracking record matches. [rust/core/src/engine/target_state.rs:212-212]()

**Sources:**
- [python/cocoindex/_internal/target_state.py:197-205]()
- [rust/py/src/target_state.rs:99-165]()

### Idempotency and Change Detection

A `reconcile` implementation should return `None` if the `desired_target_state` matches the `prev_possible_records`. This prevents redundant I/O.

Example from LanceDB:
```python
if not prev_may_be_missing and all(
    prev.fingerprint == target_fp for prev in prev_possible_records
):
    return None
```

**Sources:**
- [python/cocoindex/connectors/lancedb/_target.py:421-424]()
- [python/cocoindex/_internal/target_state.py:188-205]()

## Target Action Sinks

The `TargetActionSink` is where actual I/O happens. Reconciliation must be non-blocking; the sink handles the asynchronous execution of actions, often in batches.

### Creating a Sink

Sinks are typically created using `TargetActionSink.from_async_fn` or `from_fn`. The callback receives a `ContextProvider` and a sequence of actions.

```python
self._sink = coco.TargetActionSink.from_async_fn(self._apply_actions)

async def _apply_actions(
    self, 
    context_provider: ContextProvider, 
    actions: Sequence[_RowAction]
) -> None:
    # Resolve connection from context
    pool = context_provider.get(self._db_key, asyncpg.Pool)
    # Execute batch SQL
    ...
```

**Sources:**
- [python/cocoindex/_internal/target_state.py:150-163]()
- [python/cocoindex/connectors/postgres/_target.py:355-370]()
- [rust/core/src/engine/target_state.rs:22-34]()

## Root vs. Container Targets

CocoIndex supports hierarchical targets (e.g., a Database Table containing Rows, or a Directory containing Files).

### Root Targets
Root targets are registered globally and serve as the entry point for target states.
- **Registration**: `register_root_target_states_provider(name, handler)` [python/cocoindex/connectorkits/target.py:14]().
- **Example**: `PgTableTarget` or `LocalFile`.

### Container Targets and Child Invalidation
When a container (like a Table) is modified, it may affect its children (Rows). The container's tracking record and reconciliation control this behavior.

**Sources:**
- [python/cocoindex/connectors/postgres/_target.py:270-280]()
- [rust/core/src/engine/target_state.rs:193-197]()
- [python/tests/common/target_states.py:196-196]()

### Title: Hierarchical Target Resolution

```mermaid
graph TD
    RootProvider["TargetStateProvider"]
    TableHandler["_TableHandler.reconcile()"]
    TableSink["PyTargetActionSink.apply()"]
    RowHandler["_RowHandler.reconcile()"]

    RootProvider -->|"declares"| TableHandler
    TableHandler -->|"returns ChildTargetDef"| TableSink
    TableSink -->|"resolves"| RowHandler
    RowHandler -->|"manages"| RowData["Individual Rows"]
```

**Sources:**
- [python/cocoindex/connectors/postgres/_target.py:4-7]()
- [rust/py/src/target_state.rs:78-99]()
- [rust/core/src/engine/target_state.rs:17-19]()

## Best Practices: Context, Identity, and Statediff

### Using ContextKey for External Resources
Target state keys must be stable across runs for correct reconciliation. Do not include transient connection details (host, port, passwords) in the `StableKey`. Instead, use a logical `ContextKey`.

```python
class _TableKey(NamedTuple):
    db_key: str           # Logical name (e.g., "my_postgres")
    schema_name: str | None
    table_name: str
```

The sink then resolves the actual connection using the `ContextProvider`:
```python
pool = context_provider.get(key.db_key, asyncpg.Pool)
```

**Sources:**
- [python/cocoindex/connectors/postgres/_target.py:218-235]()
- [python/cocoindex/connectors/lancedb/_target.py:56-56]()

### Attachment Providers
Handlers can implement an `attachments()` method to provide auxiliary child states, such as indexes that depend on a table but are managed separately. This is common for vector indexes in Postgres or LanceDB.

```python
def attachments(self) -> dict[str, TargetHandler]:
    return {"vector_index": self._vector_index_handler}
```

**Sources:**
- [rust/py/src/target_state.rs:167-184]()
- [python/cocoindex/_internal/target_state.py:86-93]()

### Statediff and Idempotency Best Practices
Custom connectors should utilize `cocoindex.connectorkits.statediff` to calculate set differences between desired and existing items efficiently. Actions must be strictly idempotent to allow the engine to safely retry failed batches or re-apply actions during concurrent executions.

**Sources:**
- [python/cocoindex/connectorkits/statediff/__init__.py]()
- [rust/core/src/engine/target_state.rs:150-155]()

---

# Page: Memoization Keys and Memo States

# Memoization Keys and Memo States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/memoization_keys.mdx](docs/src/content/docs/advanced_topics/memoization_keys.mdx)
- [python/cocoindex/_internal/memo_fingerprint.py](python/cocoindex/_internal/memo_fingerprint.py)
- [python/cocoindex/_internal/stable_path.py](python/cocoindex/_internal/stable_path.py)
- [python/cocoindex/_internal/typing.py](python/cocoindex/_internal/typing.py)
- [python/cocoindex/resources/id.py](python/cocoindex/resources/id.py)
- [python/tests/core/test_function_class_methods.py](python/tests/core/test_function_class_methods.py)
- [python/tests/core/test_memo_state_validation.py](python/tests/core/test_memo_state_validation.py)
- [python/tests/internal/test_memo_fingerprint.py](python/tests/internal/test_memo_fingerprint.py)
- [python/tests/resources/test_id.py](python/tests/resources/test_id.py)
- [rust/py/src/memo_fingerprint.rs](rust/py/src/memo_fingerprint.rs)

</details>



CocoIndex uses a sophisticated memoization system to enable incremental processing. By fingerprinting inputs and logic, the engine can skip redundant computations and only re-process data that has actually changed. This page documents how to customize and control this fingerprinting process via memoization keys, registered functions, memo state validation, stable ID generation, and the `NotMemoKeyable` opt-out.

## Purpose and Scope

The memoization system ensures that for any function `Target = F(Source)`, the `Target` is only recomputed if:
1. The **Input** (`Source`) has changed.
2. The **Logic** (`F`) has changed (e.g., code edits or dependency updates).
3. The **Context** (shared resources) has changed.

This document focuses on the **Input** and **State** aspects of this equation: how CocoIndex determines if a Python object used as an argument is "the same" as a previous version, how custom fingerprinting works (`__coco_memo_key__` and registered functions), how state validation (`__coco_memo_state__`) optimizes freshness checks, and how stable unique IDs are generated.

Sources: [python/cocoindex/_internal/memo_fingerprint.py:1-7](), [docs/src/content/docs/advanced_topics/memoization_keys.mdx:1-12]()

## Customizing Fingerprinting with `__coco_memo_key__`

By default, CocoIndex canonicalizes Python objects (dicts, lists, dataclasses, Pydantic models) into a stable format for hashing. However, some objects are large or contain internal state that shouldn't be part of the identity.

An object can define `__coco_memo_key__(self) -> Fingerprintable` to provide a stable identity. This is often used to return a primary key or a unique name. For example, a data entry might return its name and version as its identity, allowing the content to change without changing the identity, or conversely, identifying that a version change constitutes a new input state.

Sources: [python/cocoindex/_internal/memo_fingerprint.py:218-230](), [docs/src/content/docs/advanced_topics/memoization_keys.mdx:32-61]()

### Opting Out with `NotMemoKeyable`

Some objects maintain internal state (like generators or ID sequences) that makes them fundamentally incompatible with memoization. Inheriting from `NotMemoKeyable` will cause CocoIndex to raise a `TypeError` if the object is used as a memoization key, preventing subtle bugs where a generator's state is accidentally memoized.

Sources: [python/cocoindex/_internal/memo_fingerprint.py:177-194](), [python/cocoindex/resources/id.py:89-116]()

### Registered Memo Key Functions

For third-party types that cannot be modified, you can register global key and state functions using `register_memo_key_function`. Resolution is MRO-aware, meaning the most specific registered base type wins.

Sources: [python/cocoindex/_internal/memo_fingerprint.py:196-209](), [docs/src/content/docs/advanced_topics/memoization_keys.mdx:62-80]()

## Memo State Validation

Memo states allow for an optimization: checking a "cheap" value (like an `mtime`) before performing a "heavy" operation (like reading and hashing a 1GB file).

### The `__coco_memo_state__` Protocol

An object can implement `__coco_memo_state__(self, prev_state: Any) -> MemoStateOutcome` to participate in two-phase validation:

1. **State Extraction**: The engine calls this method to get the current "cheap" state (e.g., current file `mtime`).
2. **Validation**: The method compares the current state with `prev_state` (the state from the last successful run).
3. **Outcome**: It returns a `MemoStateOutcome(state=..., memo_valid=...)`. If `memo_valid` is `True`, the engine assumes the object's content hasn't changed and hits the memo cache.

Sources: [python/cocoindex/_internal/memo_fingerprint.py:31-90](), [python/cocoindex/_internal/typing.py:71-92]()

## Stable ID Generation

The codebase provides stable ID generation utilities in `cocoindex.resources.id` (`generate_id`, `generate_uuid`, `IdGenerator`, `UuidGenerator`). 

- **`generate_id` / `generate_uuid`**: Return the same ID/UUID for the same `dep` value within a component idempotently.
- **`IdGenerator` / `UuidGenerator`**: Inherit from `NotMemoKeyable` and maintain internal state to yield distinct sequential IDs/UUIDs on each call even for identical inputs, while keeping the sequence stable across runs.

Sources: [python/cocoindex/resources/id.py:1-176](), [python/tests/resources/test_id.py:1-110]()

## Implementation and Architecture Data Flow

The fingerprinting process bridges the Python object space and the Rust engine's persistent storage via PyO3 bindings and canonicalization logic.

### Diagram: Fingerprinting Data Flow
```mermaid
graph TD
    subgraph "PythonSpace[memo_fingerprint.py]"
        PythonObject["PythonObject"]
        UserHook["__coco_memo_key__"]
        Canonicalize["_canonicalize()"]
        PickleFallback["pickle.dumps()"]
    end

    subgraph "RustEngine[memo_fingerprint.rs]"
        WritePyMemoKey["write_py_memo_key()"]
        Fingerprinter["Fingerprinter::default()"]
        Blake2bHash["into_fingerprint()"]
        LMDBStore["LMDB Storage"]
    end

    PythonObject -->|"Has __coco_memo_key__?"| UserHook
    UserHook --> Canonicalize
    PythonObject -->|"Standard Container"| Canonicalize
    PythonObject -->|"Unknown Type"| PickleFallback
    PickleFallback --> Canonicalize
    Canonicalize -->|"Canonical Form"| WritePyMemoKey
    WritePyMemoKey --> Fingerprinter
    Fingerprinter --> Blake2bHash
    Blake2bHash -->|"PyFingerprint"| LMDBStore
```
Sources: [python/cocoindex/_internal/memo_fingerprint.py:121-175](), [rust/py/src/memo_fingerprint.rs:66-165]()

### Diagram: Memo State Validation Flow
```mermaid
sequenceDiagram
    participant Component as "AppComponent"
    participant FingerprintMod as "memo_fingerprint.py"
    participant StateProtocol as "__coco_memo_state__"
    participant CoreEngine as "Rust Core Engine"
    participant Storage as "LMDB Store"

    Component->>FingerprintMod: "fingerprint_call(obj)"
    FingerprintMod->>StateProtocol: "Call __coco_memo_state__(prev_state)"
    StateProtocol-->>FingerprintMod: "MemoStateOutcome(state, memo_valid)"
    
    alt memo_valid is True
        FingerprintMod->>CoreEngine: "Query cached result for fingerprint"
        CoreEngine->>Storage: "Lookup key in LMDB"
        Storage-->>CoreEngine: "Cached Result"
        CoreEngine-->>Component: "Return Cached Result (Fast Path)"
    else memo_valid is False
        FingerprintMod->>CoreEngine: "Invalidate memo"
        Component->>Component: "Execute Function Body"
        Component->>Storage: "Store new result and state"
    end
```
Sources: [python/cocoindex/_internal/memo_fingerprint.py:31-90](), [python/tests/core/test_memo_state_validation.py:30-48]()

| Feature | Description | File Reference |
| :--- | :--- | :--- |
| **Fingerprint** | 16-byte Blake2b hash for stable identity. | [rust/py/src/memo_fingerprint.rs:157-165]() |
| **Dataclass Support** | Structural fingerprinting preserving field order. | [python/cocoindex/_internal/memo_fingerprint.py:131-151]() |
| **Pydantic Support** | Full field inclusion for model instances. | [python/cocoindex/_internal/memo_fingerprint.py:154-174]() |
| **NotMemoKeyable** | Opt-out base class raising TypeError on key usage. | [python/cocoindex/_internal/memo_fingerprint.py:177-194]() |
| **MemoStateOutcome** | Protocol return type for state and freshness validation. | [python/cocoindex/_internal/typing.py:71-92]() |

Sources: [python/cocoindex/_internal/memo_fingerprint.py:1-194](), [rust/py/src/memo_fingerprint.rs:1-165](), [python/cocoindex/_internal/typing.py:71-92]()

---

# Page: Exception Handling and Concurrency

# Exception Handling and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/plans/rust-sdk-ergonomics.md](dev/plans/rust-sdk-ergonomics.md)
- [docs/src/content/docs/advanced_topics/concurrency_control.mdx](docs/src/content/docs/advanced_topics/concurrency_control.mdx)
- [docs/src/content/docs/advanced_topics/exception_handlers.mdx](docs/src/content/docs/advanced_topics/exception_handlers.mdx)
- [docs/src/content/docs/advanced_topics/live_component.mdx](docs/src/content/docs/advanced_topics/live_component.mdx)
- [docs/src/content/docs/advanced_topics/timeouts.mdx](docs/src/content/docs/advanced_topics/timeouts.mdx)
- [docs/src/content/docs/connectors/iggy.mdx](docs/src/content/docs/connectors/iggy.mdx)
- [docs/src/content/docs/connectors/kafka.mdx](docs/src/content/docs/connectors/kafka.mdx)
- [docs/src/content/docs/ops/litellm.mdx](docs/src/content/docs/ops/litellm.mdx)
- [python/cocoindex/_internal/batching.py](python/cocoindex/_internal/batching.py)
- [python/cocoindex/_internal/component_ctx.py](python/cocoindex/_internal/component_ctx.py)
- [python/cocoindex/_internal/deadline.py](python/cocoindex/_internal/deadline.py)
- [python/cocoindex/_internal/live_component.py](python/cocoindex/_internal/live_component.py)
- [python/cocoindex/_internal/serde.py](python/cocoindex/_internal/serde.py)
- [python/cocoindex/ops/litellm.py](python/cocoindex/ops/litellm.py)
- [python/cocoindex/ops/sentence_transformers.py](python/cocoindex/ops/sentence_transformers.py)
- [python/tests/core/test_concurrency_control.py](python/tests/core/test_concurrency_control.py)
- [python/tests/core/test_exception_handlers.py](python/tests/core/test_exception_handlers.py)
- [python/tests/core/test_function_batching.py](python/tests/core/test_function_batching.py)
- [python/tests/core/test_live_component.py](python/tests/core/test_live_component.py)
- [python/tests/core/test_safe_unpickle.py](python/tests/core/test_safe_unpickle.py)
- [python/tests/core/test_use_state.py](python/tests/core/test_use_state.py)
- [python/tests/ops/conftest.py](python/tests/ops/conftest.py)
- [python/tests/ops/test_embedder_refactor.py](python/tests/ops/test_embedder_refactor.py)
- [python/tests/ops/test_litellm_concurrency.py](python/tests/ops/test_litellm_concurrency.py)
- [python/tests/ops/test_litellm_retry_delegation.py](python/tests/ops/test_litellm_retry_delegation.py)
- [python/tests/ops/test_litellm_timeouts.py](python/tests/ops/test_litellm_timeouts.py)
- [python/tests/ops/test_sentence_transformer_embedder.py](python/tests/ops/test_sentence_transformer_embedder.py)
- [rust/core/src/engine/admission.rs](rust/core/src/engine/admission.rs)
- [rust/core/src/engine/runtime.rs](rust/core/src/engine/runtime.rs)
- [rust/py_utils/src/convert.rs](rust/py_utils/src/convert.rs)
- [rust/py_utils/src/error.rs](rust/py_utils/src/error.rs)
- [rust/py_utils/src/future.rs](rust/py_utils/src/future.rs)
- [rust/utils/src/batching.rs](rust/utils/src/batching.rs)
- [rust/utils/src/error.rs](rust/utils/src/error.rs)

</details>



## Purpose and Scope

This page documents the failure isolation, concurrency control, timeout enforcement, exception propagation chains, and graceful cancellation mechanisms in CocoIndex. It details how the hybrid Python-Rust engine safely coordinates parallel task execution, prevents deadlocks across parent-child hierarchies, manages bounded concurrency limits, and translates cross-language exceptions and cancellation signals.

---

## Failure Isolation: mount vs use_mount

CocoIndex provides two primary composition APIs for processing components, offering distinct execution and failure propagation characteristics:

| API | Concurrency Model | Failure Isolation | Primary Use Case |
|:--- |:--- |:--- |:--- |
| `mount()` | **Asynchronous**. Spawns an independent background task. | **Isolated**. Failures in the mounted component are caught and handled by the exception handler chain; they do not crash the parent component. | Side effects, decoupled downstream pipelines, independent background streams. |
| `use_mount()` | **Synchronous (Awaitable)**. Parent task awaits child completion inline. | **Propagated**. Failure in the child component propagates directly to the parent scope. | Synchronous sub-transformations, dependent stages requiring strict transactional ordering. |

### Implementation Details
On the Rust FFI boundary, `mount_async` and `use_mount_async` handle component registration and task scheduling [rust/py/src/component.rs:47-48](). When `use_mount()` is executed, the parent context yields until the child component completes or raises an exception [rust/py/src/component.rs:181-205]().

Sources: [python/cocoindex/_internal/api.py:180-231](), [rust/py/src/component.rs:47-48](), [rust/py/src/component.rs:181-205]()

---

## Concurrency Control and Deadlock Prevention

To avoid resource exhaustion and thread/task starvation, CocoIndex enforces global and component-level concurrency limits.

### max_inflight_components
The core engine uses a global semaphore (`inflight_semaphore`) initialized within `AppContext` to bound the total number of components actively running concurrently [rust/core/src/engine/context.rs:58-84](). 
* **Configuration**: Specified via `AppConfig` or the `COCOINDEX_MAX_INFLIGHT_COMPONENTS` environment variable [python/cocoindex/_internal/app.py:48-49]().
* **Default Limit**: `1024` [python/cocoindex/_internal/app.py:49]().

### Deadlock Prevention Model
In deep component hierarchies where parents wait for children (e.g., via `use_mount`), a naive semaphore implementation would deadlock if all available slots were consumed by parent tasks waiting for child tasks that cannot acquire a slot. CocoIndex avoids this through a permit-lending protocol: parent components holding an inflight slot release or lend their permit when spawning dependent child tasks, ensuring forward progress. Furthermore, `ComponentInner` protects individual components using a `build_semaphore` to guarantee that `process()` and `commit_effects()` do not execute concurrently for the same stable path [rust/core/src/engine/component.rs:108-136]().

```mermaid
graph TD
    subgraph "Concurrency Control Architecture"
        ACtx["AppContext"]
        ISem["inflight_semaphore (Semaphore)"]
        Comp["ComponentInner"]
        BSem["build_semaphore (Semaphore)"]
    end

    ACtx -->|"Enforces app-wide limit"| ISem
    ISem -->|"Controls slots"| Comp
    Comp -->|"Protects processing/commit"| BSem
```
Sources: [python/cocoindex/_internal/app.py:48-49](), [rust/core/src/engine/context.rs:58-84](), [rust/core/src/engine/component.rs:108-136](), [python/tests/core/test_concurrency_control.py:1-178]()

---

## Deadlines and Timeouts

CocoIndex supports cooperation-based execution timeouts. When an operation exceeds its time budget, the engine generates an internal deadline-exceeded error, which maps to `DeadlineExceededError` in Python [rust/py_utils/src/error.rs:8]() and `Error::DeadlineExceeded` in Rust [rust/utils/src/error.rs:65]().

* **Timeout Propagation**: Deadlines are propagated across asynchronous task boundaries via context variables and engine execution contexts.
* **Termination**: When a deadline expires, cooperative checkpoints abort running operations cleanly without corrupting target database states.

Sources: [rust/utils/src/error.rs:65](), [rust/py_utils/src/error.rs:8]()

---

## Exception Handling and ExceptionHandlerChain

When errors occur during component execution, CocoIndex routes them through a structured handler chain rather than crashing blindly.

### ExceptionHandlerChain and ExceptionContext
`ExceptionHandlerChain` links multiple exception handlers together in a stack structure [python/cocoindex/_internal/component_ctx.py:39-43](). 
* **ExceptionContext**: Handlers receive an `ExceptionContext` data structure containing rich metadata including `env_name`, `stable_path`, `processor_name`, `mount_kind`, and whether the context is running in the background [python/cocoindex/_internal/component_ctx.py:53-63]().
* **Resolution**: `ComponentContext.resolve_exception_handler()` builds the resolution closure that walks the handler chain from innermost to outermost [python/cocoindex/_internal/component_ctx.py:143-190](). 
  * If a handler swallows the exception (returns normally), propagation stops.
  * If a handler re-raises or fails, the next outer handler receives the new exception.
  * If the chain is exhausted without being caught, the error is propagated to the parent or logged as an error if no handler intercepts it [python/cocoindex/_internal/component_ctx.py:143-190]().

```mermaid
graph TD
    subgraph "Exception Routing Pipeline"
        Exc["BaseException Raised"]
        Resolve["ComponentContext.resolve_exception_handler()"]
        Chain["ExceptionHandlerChain (Innermost First)"]
        Swallow["Handler Returns Normally (Swallowed)"]
        Propagate["Handler / Chain Exhaustion Re-raises"]
    end

    Exc --> Resolve
    Resolve --> Chain
    Chain -->|"Handled"| Swallow
    Chain -->|"Unhandled / Re-raised"| Propagate
```
Sources: [python/cocoindex/_internal/component_ctx.py:33-63](), [python/cocoindex/_internal/component_ctx.py:121-190](), [rust/utils/src/error.rs:15-32](), [rust/py_utils/src/error.rs:20-86]()

---

## Graceful Cancellation (SIGINT)

When an update job is interrupted by a user signal (such as `SIGINT` / `Ctrl+C`), CocoIndex coordinates graceful shutdown and resource cleanup across both Python and Rust boundaries.

### Cancellation Flow and Translation
1. **Cancellation Token**: Each `AppContext` maintains a core `cancellation_token` [rust/core/src/engine/context.rs:43]() which gets triggered upon receiving an interrupt signal.
2. **Host Error Interception**: Rust-side errors implementing `HostError` can report cancellation via `is_cancelled()` [rust/utils/src/error.rs:16-20](). Python `asyncio.CancelledError` exceptions are wrapped via `HostedPyErr` [rust/py_utils/src/error.rs:20-27]() and retain their traceback integrity [rust/py_utils/src/error.rs:66-77]().
3. **PyO3 Mapping**: At the FFI boundary, `cerror_to_pyerr()` detects cancellation-flavored errors and translates them into Python's native `asyncio.CancelledError` so that calling scripts can catch cancellation cleanly [rust/py_utils/src/error.rs:115-127]().

```mermaid
graph LR
    SIGINT["SIGINT / Ctrl+C"]
    Token["AppContext cancellation_token"]
    Task["Active Component Task"]
    HostErr["HostedPyErr / CancelledError"]
    PyErr["asyncio.CancelledError"]

    SIGINT --> Token
    Token --> Task
    Task --> HostErr
    HostErr --> PyErr
```
Sources: [rust/utils/src/error.rs:16-58](), [rust/py_utils/src/error.rs:20-86](), [rust/py_utils/src/error.rs:115-127]()

---

## Summary Table: Concurrency and Exception Entities

| Entity | Location | Role / Description |
|:--- |:--- |:--- |
| `inflight_semaphore` | `rust/core/src/engine/context.rs` | App-wide semaphore limiting the total concurrent active components [rust/core/src/engine/context.rs:71](). |
| `build_semaphore` | `rust/core/src/engine/component.rs` | Prevents simultaneous `process()` and `commit_effects()` execution on a single component path [rust/core/src/engine/component.rs:118](). |
| `ExceptionHandlerChain` | `python/cocoindex/_internal/component_ctx.py` | Linked structure routing component exceptions through custom handlers [python/cocoindex/_internal/component_ctx.py:39-43](). |
| `ExceptionContext` | `python/cocoindex/_internal/component_ctx.py` | Metadata container passed to exception handlers [python/cocoindex/_internal/component_ctx.py:53-63](). |
| `HostedPyErr` | `rust/py_utils/src/error.rs` | Tunnels Python exceptions across the PyO3 boundary while preserving backtraces [rust/py_utils/src/error.rs:20-27](). |
| `cancellation_token` | `rust/core/src/engine/context.rs` | Coordinates app-wide graceful task termination [rust/core/src/engine/context.rs:43](). |

Sources: [rust/core/src/engine/context.rs:43-71](), [rust/core/src/engine/component.rs:118](), [python/cocoindex/_internal/component_ctx.py:39-63](), [rust/py_utils/src/error.rs:20-86]()

---

# Page: Configuration, Environments, and Internal Storage

# Configuration, Environments, and Internal Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/about/telemetry.mdx](docs/src/content/docs/about/telemetry.mdx)
- [docs/src/content/docs/advanced_topics/multiple_environments.mdx](docs/src/content/docs/advanced_topics/multiple_environments.mdx)
- [python/cocoindex/_internal/environment.py](python/cocoindex/_internal/environment.py)
- [python/cocoindex/_internal/runner.py](python/cocoindex/_internal/runner.py)
- [python/tests/core/test_default_env.py](python/tests/core/test_default_env.py)
- [python/tests/core/test_environment_close.py](python/tests/core/test_environment_close.py)
- [python/tests/core/test_environment_loop.py](python/tests/core/test_environment_loop.py)
- [rust/core/src/engine/environment.rs](rust/core/src/engine/environment.rs)
- [rust/core/src/engine/id_sequencer.rs](rust/core/src/engine/id_sequencer.rs)
- [rust/core/src/inspect/db_inspect.rs](rust/core/src/inspect/db_inspect.rs)
- [rust/core/src/state_store/app_store.rs](rust/core/src/state_store/app_store.rs)
- [rust/core/src/state_store/mod.rs](rust/core/src/state_store/mod.rs)
- [rust/core/src/state_store/storage.rs](rust/core/src/state_store/storage.rs)
- [rust/core/src/state_store/txn.rs](rust/core/src/state_store/txn.rs)
- [rust/core/src/telemetry/mod.rs](rust/core/src/telemetry/mod.rs)
- [rust/core/tests/telemetry_shutdown.rs](rust/core/tests/telemetry_shutdown.rs)
- [rust/py/src/environment.rs](rust/py/src/environment.rs)

</details>



CocoIndex uses a multi-layered configuration system that manages runtime behavior, persistence settings, and multi-tenant isolation. This system bridges the Python SDK's declarative interface with the Rust engine's high-performance LMDB storage and execution core.

---

## 1. Settings and Environment Variables

The `Settings` class is the primary entry point for configuring the CocoIndex library. It aggregates database paths and LMDB tuning parameters.

### Configuration Hierarchy
Settings can be provided explicitly during `Environment` initialization or loaded from environment variables using `Settings.from_env()`.

| Setting | Environment Variable | Default | Description |
| :--- | :--- | :--- | :--- |
| `db_path` | `COCOINDEX_DB` | `None` | Root directory for internal state storage. [python/cocoindex/_internal/setting.py:19-20]() |
| `lmdb_map_size` | `COCOINDEX_LMDB_MAP_SIZE` | `4 GiB` | Maximum size of the LMDB memory map. [python/cocoindex/_internal/setting.py:28]() |
| `lmdb_max_dbs` | `COCOINDEX_LMDB_MAX_DBS` | `1024` | Maximum number of named databases in LMDB. [python/cocoindex/_internal/setting.py:27]() |

### Implementation Details
The `Settings` class in Python serves as a container that produces a flat wire-format dictionary via `_to_engine_dict()` for consumption by the Rust engine [python/cocoindex/_internal/setting.py:107-115](). On the Rust side, these are mapped to `StorageSettings` [rust/core/src/state_store/storage.rs:109-115]().

Sources: [python/cocoindex/_internal/setting.py:55-90](), [python/cocoindex/_internal/setting.py:117-138](), [rust/core/src/state_store/storage.rs:109-115]()

---

## 2. Internal Storage: LMDB Tuning

CocoIndex uses **LMDB (Lightning Memory-Mapped Database)** via the `heed` crate in Rust for all internal state, including memoization caches, stable ID sequencing, and target state tracking [rust/core/src/state_store/mod.rs:1-7]().

### Storage Architecture
The `Storage` struct manages the environment-level LMDB handle [rust/core/src/state_store/storage.rs:118-120](). It handles automatic resizing of the memory map when `MDB_MAP_FULL` is encountered [rust/core/src/state_store/storage.rs:149-163]().

```mermaid
graph TD
    subgraph "Rust: Storage Layer"
        S["Storage<br/>storage.rs:118"]
        B["Batcher&lt;TxnRunner&gt;<br/>storage.rs:126"]
        Coord["RwLock&lt;()&gt; (Coordinator)<br/>storage.rs:125"]
    end

    subgraph "LMDB (heed)"
        Env["heed::Env<br/>storage.rs:123"]
    end

    S --> B
    S --> Coord
    B -->|resizes| Env
    B -->|runs| TxnRunner["TxnRunner<br/>storage.rs:168"]
```
Sources: [rust/core/src/state_store/storage.rs:118-126](), [rust/core/src/state_store/storage.rs:168]()

### Reader Slot Management
LMDB uses a fixed number of reader slots. CocoIndex implements a two-phase retry strategy in `read_txn` to handle `MDB_READERS_FULL` errors:
1. **Phase 1**: Short-timeout retries (3s) for transient contention [rust/core/src/state_store/app_store.rs:133-134]().
2. **Phase 2**: Calls `clear_stale_readers()` to reclaim slots from crashed processes, then retries indefinitely [rust/core/src/state_store/app_store.rs:137-144]().

Sources: [rust/core/src/state_store/app_store.rs:133-147]()

### Transaction Batching
To maximize write throughput, the `Storage` layer utilizes a single-writer batcher [rust/core/src/state_store/storage.rs:126](). It aggregates multiple write requests into a single `heed::RwTxn` commit cycle [rust/core/src/state_store/app_store.rs:74-80]().

Sources: [rust/core/src/state_store/storage.rs:1-163](), [rust/core/src/state_store/app_store.rs:1-148](), [rust/core/src/state_store/txn.rs:1-63]()

---

## 3. Multi-tenancy and Environments

CocoIndex supports multiple isolated runtime environments. Each `Environment` instance represents a distinct storage and context scope [rust/core/src/engine/environment.rs:13-15]().

### Isolated Environments
An `Environment` encapsulates:
- A `Storage` instance for LMDB access [rust/core/src/engine/environment.rs:18]().
- An `app_names` registry to prevent name collisions [rust/core/src/engine/environment.rs:19]().
- A `process_token` (u128) used to distinguish live writers from crashed ones during target state reconciliation [rust/core/src/engine/environment.rs:34]().

```mermaid
graph LR
    subgraph "Rust: Environment Space"
        Env["Environment&lt;Prof&gt;<br/>environment.rs:38"]
        Storage["Storage<br/>storage.rs:118"]
        Registry["AppRegistration<br/>environment.rs:153"]
    end

    subgraph "Internal Storage"
        AppStore["AppStore<br/>app_store.rs:52"]
    end

    Env -->|owns| Storage
    Env -->|creates| AppStore
    Env -->|tracks| Registry
    Registry -->|owns name in| Env
```
Sources: [rust/core/src/engine/environment.rs:18-38](), [rust/core/src/engine/environment.rs:153](), [rust/core/src/state_store/storage.rs:118](), [rust/core/src/state_store/app_store.rs:52]()

### App Isolation
Multi-tenancy is managed via `AppStore`. While the `Storage` is shared per environment, each app gets its own `heed::Database` handle within that environment [rust/core/src/state_store/app_store.rs:53-54](). This allows multiple apps to coexist in one LMDB file while maintaining logical separation.

Sources: [rust/core/src/engine/environment.rs:1-151](), [rust/core/src/state_store/app_store.rs:52-65]()

---

## 4. State Validation and Context

The `Environment` maintains eager initial memo states for tracked context values [rust/core/src/engine/environment.rs:23-28]().

- **Registration**: Context values are fingerprinted and registered in the `logic_set` [rust/core/src/engine/environment.rs:96-98]().
- **Validation**: The `context_initial_states` map stores function data populated at `provide()` time from Python, which is read on cache misses to verify if cached results are still valid [rust/core/src/engine/environment.rs:23-28]().

Sources: [rust/core/src/engine/environment.rs:96-151]()

---

## 5. Stable ID Sequencing

CocoIndex provides stable, idempotent ID generation that persists across runs via the `IdSequencerManager` [rust/core/src/engine/id_sequencer.rs:77-79]().

### Exponential Batching
To avoid database bottlenecks, IDs are allocated in batches that grow exponentially (2, 4, 8, ..., 256) [rust/core/src/engine/id_sequencer.rs:7-30]().
1. **In-Memory Buffer**: `SequencerState` tracks the local buffer of IDs [rust/core/src/engine/id_sequencer.rs:32-40]().
2. **Database Refill**: When the buffer is exhausted, `reserve_id_range_in_txn` is called to claim the next chunk in LMDB [rust/core/src/engine/id_sequencer.rs:111-128]().
3. **Locking**: A two-layer strategy uses a standard `Mutex` for the sequencer map and a per-key `tokio::sync::Mutex` for async-safe state updates [rust/core/src/engine/id_sequencer.rs:70-75]().

```mermaid
graph TD
    subgraph "AppStore / LMDB"
        DB["reserve_id_range_in_txn<br/>app_store.rs"]
    end

    subgraph "IdSequencerManager"
        Next["next_id()<br/>id_sequencer.rs:93"]
        Refill["refill()<br/>id_sequencer.rs:60"]
        State["SequencerState<br/>id_sequencer.rs:32"]
    end

    Next -->|check| State
    State -->|exhausted| Refill
    Refill -->|batched write| DB
```
Sources: [rust/core/src/engine/id_sequencer.rs:32-93](), [rust/core/src/engine/id_sequencer.rs:60]()

Sources: [rust/core/src/engine/id_sequencer.rs:1-134](), [rust/core/src/state_store/app_store.rs:98-105]()

---

# Page: Structural Code Analysis (code_ast and code_match)

# Structural Code Analysis (code_ast and code_match)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/cocoindex/ops/code.py](python/cocoindex/ops/code.py)
- [python/tests/ops/test_code.py](python/tests/ops/test_code.py)
- [rust/code_match/Cargo.toml](rust/code_match/Cargo.toml)
- [rust/code_match/README.md](rust/code_match/README.md)
- [rust/code_match/examples/stress.rs](rust/code_match/examples/stress.rs)
- [rust/code_match/src/config.rs](rust/code_match/src/config.rs)
- [rust/code_match/src/lang/c.rs](rust/code_match/src/lang/c.rs)
- [rust/code_match/src/lang/html.rs](rust/code_match/src/lang/html.rs)
- [rust/code_match/src/lang/mod.rs](rust/code_match/src/lang/mod.rs)
- [rust/code_match/src/lang/python.rs](rust/code_match/src/lang/python.rs)
- [rust/code_match/src/lang/rust.rs](rust/code_match/src/lang/rust.rs)
- [rust/code_match/src/lang/typescript.rs](rust/code_match/src/lang/typescript.rs)
- [rust/code_match/src/lang/xml.rs](rust/code_match/src/lang/xml.rs)
- [rust/code_match/src/lexer.rs](rust/code_match/src/lexer.rs)
- [rust/code_match/src/lib.rs](rust/code_match/src/lib.rs)
- [rust/code_match/src/matcher.rs](rust/code_match/src/matcher.rs)
- [rust/code_match/src/prefilter.rs](rust/code_match/src/prefilter.rs)
- [rust/code_match/tests/common/mod.rs](rust/code_match/tests/common/mod.rs)
- [rust/code_match/tests/features.rs](rust/code_match/tests/features.rs)
- [rust/code_match/tests/prefilter.rs](rust/code_match/tests/prefilter.rs)
- [rust/py/src/batching.rs](rust/py/src/batching.rs)
- [rust/py/src/code.rs](rust/py/src/code.rs)

</details>



CocoIndex provides deep structural understanding of source code through two core Rust crates: `rust/code_ast` and `rust/code_match`. These components allow the system to move beyond simple text-based processing to syntax-aware operations, enabling features like language-specific chunking, precise code navigation, and structural semantic search.

Sources: [rust/code_ast/src/lib.rs:1-17](), [rust/code_match/src/lib.rs:1-8]()

---

## 1. code_ast: Language Foundation

The `code_ast` crate serves as the shared tree-sitter foundation for all code and text operations within CocoIndex. It abstracts away the complexities of managing multiple tree-sitter grammars and provides a unified interface for parsing and analyzing source code.

### Key Components

*   **Language Registry (`prog_langs`)**: A centralized registry for language names, aliases, and file extensions. It links directly to specific tree-sitter grammar crates [rust/code_ast/src/lib.rs:4-6]().
*   **CodeSource**: A high-level abstraction wrapping source text with a lazily parsed, memoized tree-sitter AST [python/cocoindex/ops/code.py:30-44](). This ensures multiple consumers (like splitters and matchers) share a single parse per source file [rust/code_ast/src/source.rs:31-31]().
*   **Position Machinery**: Provides tools for converting byte offsets to line/column positions (`LineIndex`) and managing text ranges [rust/code_ast/src/lib.rs:10-11]().
*   **Structural Elements**: Contains per-language knowledge such as declaration tables, namespace rules, and reference models [rust/code_ast/src/lib.rs:12-14]().

### Diagram: From Source Text to Code Entity Space (AST Parsing)

This diagram illustrates how raw source bytes are translated via `CodeSource` into a structured AST representation containing specific code entities like `function_definition` and identifiers.

```mermaid
graph TD
    subgraph "Natural Language Space (Raw Source)"
        A["RawBytes: 'def process_data(req): ...'"] --> B["CodeSource"]
    end

    subgraph "Code Entity Space (AST)"
        B --> C["tree_sitter::Tree"]
        C --> D["RootNode: module"]
        D --> E["function_definition"]
        E --> F["Identifier: 'process_data'"]
        E --> G["parameter_list"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
```
Sources: [rust/code_ast/src/lib.rs:7-9](), [python/cocoindex/ops/code.py:30-44](), [rust/code_ast/src/source.rs:31-31]()

---

## 2. code_match: Structural Pattern Matching

The `code_match` crate implements a "by-example" structural matching engine. Unlike regular expressions operating on flat text, `code_match` operates on tree-sitter ASTs, respecting language-specific precedence, balancing, and scope boundaries [rust/code_match/src/lib.rs:1-4]().

### Pattern Syntax and Lexing

Patterns are written as code snippets containing metavariables using a configurable sigil (default `\`). The lexer transforms these strings into a flat `Vec<PatternItem>` [rust/code_match/src/lexer.rs:1-5]() [rust/code_match/README.md:22-26]().

| Syntax | Meaning | Cardinality / Item Type |
| :--- | :--- | :--- |
| `\NAME` | Exactly one node (named) | `Cardinality::One` |
| `\(ARGS*\)` | Zero or more sibling nodes | `Cardinality::Many` |
| `\(ARGS+\)` | One or more sibling nodes | `Cardinality::OneOrMore` |
| `\(OPT?\)` | Zero or one node | `Cardinality::Optional` |
| `\{{ INNER \}}` | Containment: `INNER` must match a descendant | `PatternItem::ContainsOpen` |
| `\(/re/\)` | Regex constraint on node text | `PatternItem::Meta` with regex |

Sources: [rust/code_match/src/lexer.rs:44-103](), [rust/code_match/README.md:26-33]()

### Matching Engine Implementation

The matcher flattens candidate nodes into leaf frontiers and matches patterns using a memoized Dynamic Programming (DP) algorithm [rust/code_match/src/matcher.rs:1-3]().

1.  **Indexing**: Sources are indexed into `Leaf` (text fragments) and `Span` (named AST nodes) structures [rust/code_match/src/matcher.rs:53-73]().
2.  **Child Bounds and Same-Level Runs**: Helper functions like `same_level` and `single_child` verify that quantified runs (`*`, `+`) do not leak across parent-child boundaries [rust/code_match/src/matcher.rs:90-116]().
3.  **Forward-Threaded Bindings**: Metavariables are bound and threaded forward. Repeated metavariables (e.g., `$A == $A`) enforce strict textual equality across captures [rust/code_match/src/matcher.rs:5-8]().

Sources: [rust/code_match/src/matcher.rs:1-116]()

### Prefiltering for Performance

Because parsing and matching are computationally expensive at scale, `code_match` provides a `Prefilter` component that extracts required literal content (identifiers and string content runs) into Conjunctive Normal Form (CNF) clauses [rust/code_match/src/prefilter.rs:1-16]().

*   **Aho-Corasick Integration**: Extracted terms are indexed into an Aho-Corasick automaton to scan raw source text in a single pass [rust/code_match/src/prefilter.rs:55-63]().
*   **Soundness Property**: The prefilter is strictly sound—it may yield false positives but *never* false negatives. If `might_match` returns `false`, the engine bypasses the tree-sitter parser entirely [rust/code_match/src/prefilter.rs:7-9]().

Sources: [rust/code_match/src/prefilter.rs:1-158]()

### Diagram: Structural Match Flow and Entity Mapping

This diagram illustrates the lifecycle of matching a structural pattern like `def \NAME(\(ARGS*\))` against source code.

```mermaid
graph TD
    subgraph "Pattern Compilation"
    A["Pattern: 'def \\NAME(\\(ARGS*\\)):'"] --> B["lexer::lex"]
    B --> C["Vec<PatternItem>"]
    C --> D["Prefilter::build"]
    end

    subgraph "Execution Pipeline"
    E["Source Code string"] --> F{"Prefilter::might_match"}
    F -- "False (Reject)" --> G["Skip Parse (Fast-path)"]
    F -- "True (Maybe)" --> H["Parser::parse (Tree-sitter)"]
    H --> I["Indexed Spans & Leaves"]
    C --> J["DP Matcher Engine"]
    I --> J
    end

    subgraph "Match Result"
    J --> K["Match Object"]
    K --> L["Capture: NAME = 'foo'"]
    K --> M["Capture: ARGS = 'req, db'"]
    end
```
Sources: [rust/code_match/src/matcher.rs:136-165](), [rust/code_match/src/prefilter.rs:71-127](), [python/cocoindex/ops/code.py:115-158]()

---

## 3. Language Configurations (`LangConfig`)

Each supported language provides a `LangConfig` defining how to tokenize pattern strings to align with the target language's syntax [rust/code_match/src/config.rs:1-10]().

*   **Token Classification (`TokKind`)**: Distinguishes between `TokKind::Token` (single-leaf words/operators matched by text) and `TokKind::Str` (atomic whole-node literals like strings or raw character sequences spanning multiple leaves) [rust/code_match/src/config.rs:26-33]().
*   **Tokenizer Rules**: Built-in rules like `identifier()`, `number()`, and various string builders (`dq_string()`, `sq_string_literal()`) govern pattern lexing [rust/code_match/src/config.rs:103-161]().
*   **Context-Sensitive Lexing**: Languages like HTML/XML support lexer modes via bitmasks (`TokenRule::in_modes`) to switch between text and tag tokenization rules dynamically [rust/code_match/src/config.rs:48-70]().

Sources: [rust/code_match/src/config.rs:1-170](), [rust/code_match/src/lang/mod.rs:1-76]()

---

# Page: Built-in Data Sources

# Built-in Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/components/Sidebar.astro](docs/src/components/Sidebar.astro)
- [docs/src/content/docs/common_resources/id_generation.mdx](docs/src/content/docs/common_resources/id_generation.mdx)
- [docs/src/content/docs/connectors/localfs.mdx](docs/src/content/docs/connectors/localfs.mdx)
- [docs/src/content/docs/connectors/oci_object_storage.mdx](docs/src/content/docs/connectors/oci_object_storage.mdx)
- [docs/src/content/docs/getting_started/overview.mdx](docs/src/content/docs/getting_started/overview.mdx)
- [docs/src/content/docs/ops/entity_resolution.mdx](docs/src/content/docs/ops/entity_resolution.mdx)
- [python/cocoindex/connectorkits/__init__.py](python/cocoindex/connectorkits/__init__.py)
- [python/cocoindex/connectors/localfs/_common.py](python/cocoindex/connectors/localfs/_common.py)
- [python/cocoindex/connectors/localfs/_source.py](python/cocoindex/connectors/localfs/_source.py)
- [python/tests/connectors/test_file_path.py](python/tests/connectors/test_file_path.py)
- [python/tests/connectors/test_localfs_live.py](python/tests/connectors/test_localfs_live.py)
- [python/tests/connectors/test_localfs_source.py](python/tests/connectors/test_localfs_source.py)
- [python/tests/connectors/test_localfs_target.py](python/tests/connectors/test_localfs_target.py)

</details>



This page documents CocoIndex's built-in source connectors that ingest data from various storage systems. Source connectors implement standardized interfaces for reading files from filesystems, cloud storage, and databases. They provide features like pattern-based filtering, incremental updates via metadata tracking, and real-time change notifications.

For information about how sources integrate into flow definitions, see [App and Processing Components](#3.1). For processing the ingested data, see [Built-in Processing Functions](#6).

## Overview

CocoIndex provides built-in source connectors for file systems, cloud storage, and streaming platforms. These connectors bridge external data into the CocoIndex "Target = F(Source)" model.

| Category | Source Connector | Purpose | Change Detection |
| :--- | :--- | :--- | :--- |
| **Storage** | `LocalFile` | Read files from local filesystem [python/cocoindex/connectors/localfs/_source.py:72-82]() | `os.stat` / `watchdog` |
| **Storage** | `AmazonS3` | Read objects from AWS S3 / MinIO | ETag / LastModified |
| **Storage** | `GoogleDrive` | Read files from Google Drive | Polling via Drive API |
| **Storage** | `OCIObjectStorage` | Read objects from Oracle Cloud Infrastructure | Polling / Events via Streaming |
| **Database** | `Postgres` | Read rows from PostgreSQL tables | Query-based fetching |
| **Streaming**| `Kafka` | Consume messages from Kafka topics | Native stream/map feeds |

### System Integration Diagram

The following diagram maps high-level source concepts to the internal Python structures that manage data ingestion across file systems and cloud storage.

```mermaid
graph TB
    subgraph "Natural Language Space"
        FS["Local Filesystem"]
        S3["Cloud Storage S3"]
        OCI["OCI Object Storage"]
        DB["Relational DB Postgres"]
        Stream["Streaming Kafka"]
    end

    subgraph "Code Entity Space Python SDK"
        DirWalker["localfs.DirWalker"]
        S3Walker["amazon_s3.S3Walker"]
        OCIWalker["oci_object_storage.OCIWalker"]
        PgTableSource["postgres.PgTableSource"]
        KafkaSource["kafka.KafkaSource"]
        
        FileLike["resources.file.FileLike"]
        RowFetcher["postgres.RowFetcher"]
        LiveMapFeed["kafka.LiveMapFeed"]
    end

    FS --> DirWalker
    S3 --> S3Walker
    OCI --> OCIWalker
    DB --> PgTableSource
    Stream --> KafkaSource

    DirWalker --> FileLike
    S3Walker --> FileLike
    OCIWalker --> FileLike
    PgTableSource --> RowFetcher
    KafkaSource --> LiveMapFeed
```

**Sources:** [python/cocoindex/connectors/localfs/_source.py:72-82](), [docs/src/content/docs/connectors/oci_object_storage.mdx:49-61]()

## File System and Cloud Storage Sources

These sources are designed to handle unstructured or semi-structured data stored as files. They support recursive directory traversal, pattern matching, and file metadata tracking (size, mtime, ETag).

### Key Components
- **`LocalFile`**: Uses `DirWalker` for local filesystem scanning [python/cocoindex/connectors/localfs/_source.py:72-82](). It supports `walk_dir` and provides `File` objects that implement async reading via thread pools to avoid blocking the event loop [python/cocoindex/connectors/localfs/_source.py:35-40](). It uses `FilePath` to maintain stable memoization keys across project moves [python/cocoindex/connectors/localfs/_common.py:12-32]().
- **`AmazonS3`**: Uses `list_objects` and `get_object` via `aiobotocore`. It interprets S3 URIs and supports `S3FilePath` memoization keys that incorporate bucket names for stability.
- **`GoogleDrive`**: Implements `GoogleDriveSource` using service account credentials. It handles the mapping of Google Drive file IDs to stable paths.
- **`OCIObjectStorage`**: Uses `list_objects` via an `ObjectStorageClient` wrapper to iterate over buckets with prefix filtering and optional live event streaming [docs/src/content/docs/connectors/oci_object_storage.mdx:33-73]().

For details, see [File System and Cloud Storage Sources](#5.1).

**Sources:** [python/cocoindex/connectors/localfs/_source.py:35-82](), [python/cocoindex/connectors/localfs/_common.py:12-32](), [docs/src/content/docs/connectors/oci_object_storage.mdx:33-73]()

## Database and Streaming Sources

These sources handle structured data or continuous event streams. They are often used as the "root" of a pipeline that feeds into vector databases or knowledge graphs.

### Key Components
- **`Postgres`**: Uses `PgTableSource` and a `RowFetcher` to pull data from relational tables. It supports custom `row_type` (dataclasses or Pydantic models) to provide structured access to records [python/cocoindex/connectors/postgres/_source.py:79-103]() (see child page for implementation details).
- **`Kafka`**: A high-performance streaming source. It can expose a topic as a `LiveStream` (raw messages) or a `LiveMapFeed` (keyed change events).
- **`Iggy`**: High-throughput message streaming integration with async adapters.

```mermaid
graph LR
    subgraph "Code Entity Space Postgres Connector"
        PgTableSource["PgTableSource"]
        RowFetcher["RowFetcher"]
        RowFactory["_create_row_factory()"]
        RecordType["RecordType"]
    end

    subgraph "Natural Language Space"
        Table["Postgres Table"]
        Schema["SQL Schema"]
        Mapping["Type Mapping"]
    end

    Table --> PgTableSource
    Schema --> RecordType
    PgTableSource --> RowFetcher
    RowFetcher --> RowFactory
    RowFactory --> Mapping
```

For details, see [Database and Streaming Sources](#5.2).

**Sources:** [docs/src/content/docs/getting_started/overview.mdx:8-12]()

## Common Features

### Pattern Matching and Filtering
Most file-based sources utilize a `FilePathMatcher` (like `PatternFilePathMatcher`) to include or exclude files based on glob patterns (e.g., `**/*.md`) [python/cocoindex/resources/file.py:17-19](). This is used extensively in `DirWalker` [python/cocoindex/connectors/localfs/_source.py:132-138]() and cloud object walkers.

### Stability and Memoization
CocoIndex ensures that data from sources is uniquely identified using `StableKey`. For instance, `FilePath` implements `__coco_memo_key__` to ensure that even if the absolute path changes, the object is recognized as the same entity across runs based on its base directory context key and relative path [python/cocoindex/connectors/localfs/_common.py:12-32]().

### Live Mode Integration
Sources integrate with the `LiveComponent` protocol. Streaming sources provide ready awaitable handles to the engine, allowing CocoIndex to track when a specific message has been fully processed before committing offsets [python/cocoindex/connectorkits/__init__.py:10-40](). Local filesystem sources use `watchdog` observers to provide real-time updates when `live=True`.

**Sources:** [python/cocoindex/connectors/localfs/_source.py:132-138](), [python/cocoindex/connectors/localfs/_common.py:12-32](), [python/cocoindex/connectorkits/__init__.py:10-40]()

---

# Page: File System and Cloud Storage Sources

# File System and Cloud Storage Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/connectors/azure_blob.mdx](docs/src/content/docs/connectors/azure_blob.mdx)
- [docs/src/content/docs/connectors/index.mdx](docs/src/content/docs/connectors/index.mdx)
- [examples/azure_blob_embedding/.env.example](examples/azure_blob_embedding/.env.example)
- [examples/azure_blob_embedding/.gitignore](examples/azure_blob_embedding/.gitignore)
- [examples/azure_blob_embedding/README.md](examples/azure_blob_embedding/README.md)
- [examples/azure_blob_embedding/main.py](examples/azure_blob_embedding/main.py)
- [python/cocoindex/_internal/extras.py](python/cocoindex/_internal/extras.py)
- [python/cocoindex/connectorkits/__init__.py](python/cocoindex/connectorkits/__init__.py)
- [python/cocoindex/connectorkits/async_adapters.py](python/cocoindex/connectorkits/async_adapters.py)
- [python/cocoindex/connectors/amazon_s3/_source.py](python/cocoindex/connectors/amazon_s3/_source.py)
- [python/cocoindex/connectors/azure_blob/__init__.py](python/cocoindex/connectors/azure_blob/__init__.py)
- [python/cocoindex/connectors/google_drive/_source.py](python/cocoindex/connectors/google_drive/_source.py)
- [python/cocoindex/connectors/iggy/_source.py](python/cocoindex/connectors/iggy/_source.py)
- [python/cocoindex/connectors/kafka/_source.py](python/cocoindex/connectors/kafka/_source.py)
- [python/cocoindex/connectors/localfs/_common.py](python/cocoindex/connectors/localfs/_common.py)
- [python/cocoindex/connectors/localfs/_source.py](python/cocoindex/connectors/localfs/_source.py)
- [python/cocoindex/connectors/oci_object_storage/_source.py](python/cocoindex/connectors/oci_object_storage/_source.py)
- [python/cocoindex/connectors/postgres/_source.py](python/cocoindex/connectors/postgres/_source.py)
- [python/tests/connectorkits/__init__.py](python/tests/connectorkits/__init__.py)
- [python/tests/connectorkits/test_async_adapters.py](python/tests/connectorkits/test_async_adapters.py)
- [python/tests/connectors/test_amazon_s3.py](python/tests/connectors/test_amazon_s3.py)
- [python/tests/connectors/test_file_path.py](python/tests/connectors/test_file_path.py)
- [python/tests/connectors/test_localfs_live.py](python/tests/connectors/test_localfs_live.py)
- [python/tests/connectors/test_localfs_source.py](python/tests/connectors/test_localfs_source.py)
- [python/tests/connectors/test_localfs_target.py](python/tests/connectors/test_localfs_target.py)
- [python/tests/connectors/test_oci_object_storage.py](python/tests/connectors/test_oci_object_storage.py)
- [python/tests/connectors/test_source_items.py](python/tests/connectors/test_source_items.py)

</details>



This page documents CocoIndex's built-in source connectors for ingesting data from local filesystems and cloud object stores. These connectors provide standardized interfaces for reading files, managing metadata, and detecting changes incrementally.

## Core Abstractions

CocoIndex uses a unified file abstraction layer to provide a consistent interface across different backends.

### FileLike and FilePath

All file-based sources yield objects implementing the `FileLike` protocol. This protocol provides lazy metadata access, content caching, and integrated memoization support.

- **`FileLike`**: Base class for file-objects. Subclasses implement `_fetch_metadata` and `_read_impl` [python/cocoindex/connectors/localfs/_source.py:35-68]().
- **`FilePath`**: A specialized path object that maintains both a relative path (for keying and pattern matching) and a resolved path (backend-specific identifier like an S3 Key or Drive File ID) [python/cocoindex/connectors/amazon_s3/_source.py:60-101]().

### Content Fingerprinting and Memoization

CocoIndex uses a two-tier change detection mechanism for files:
1. **Metadata Check**: Compares the `modified_time` from the backend. If it matches the previous state, the file is considered unchanged.
2. **Content Fingerprint**: If the timestamp differs, CocoIndex checks the `content_fingerprint` (e.g., S3 ETag). If the fingerprint matches, the file is still considered valid for memoization [python/cocoindex/connectors/amazon_s3/_source.py:122-131]().

### Data Flow Diagram

The following diagram illustrates how a file source interacts with the CocoIndex processing model, bridging natural language concepts to concrete code entities (`DirWalker`, `FileLike`, `__coco_memo_key__`).

**File Ingestion Flow**
```mermaid
graph TD
    Source["SourceStorageSystem"]
    Walker["DirWalker._walk_sync"]
    FileObj["FileLike (localfs._source.File)"]
    MemoKey["FilePath.__coco_memo_key__"]
    MemoState["FileMetadata (mtime & ETag)"]
    ProcessFn["@coco.fn function"]

    Source --> Walker
    Walker -->|"yields"| FileObj
    FileObj --> MemoKey
    FileObj --> MemoState
    MemoState -->|"if changed"| ProcessFn
    ProcessFn -->|"_read_impl()"| FileObj
```
Sources: [python/cocoindex/connectors/localfs/_source.py:35-163]()

## Local File System (`localfs`)

The `localfs` connector handles local file operations, including recursive directory walking and file declaration for target states.

### Key Functions
- **`walk_dir()`**: Instantiates a `DirWalker` to recursively list files in a directory [python/cocoindex/connectors/localfs/_source.py:72-104](). Supports `PatternFilePathMatcher` for glob-based filtering [python/tests/connectors/test_localfs_source.py:100-127]().
- **`declare_file()`**: Used within processing components to declare a local file as a target state. This is essential for file-to-file transformation pipelines [python/cocoindex/connectors/localfs/_source.py:35-68]().

### Live Mode and File Watching
When `live=True` is passed to `walk_dir()`, it returns a `DirWalker` whose `items()` method yields a `_LiveDirItems` wrapper supporting live file watching [python/cocoindex/connectors/localfs/_source.py:164-173](). It uses a single watcher mechanism to detect `add`, `edit`, and `delete` events in real-time [python/tests/connectors/test_localfs_live.py:71-125]().

Sources: [python/cocoindex/connectors/localfs/_source.py:72-186](), [python/tests/connectors/test_localfs_live.py:71-176]()

## Amazon S3

The `amazon_s3` connector provides an async API for S3 and S3-compatible services (like MinIO) using `aiobotocore`.

### Components
- **`S3File`**: Implements `FileLike` using native async calls [python/cocoindex/connectors/amazon_s3/_source.py:103-153](). It uses the S3 `ETag` as the `content_fingerprint` to avoid re-downloading unchanged files even if their modification timestamp changes [python/cocoindex/connectors/amazon_s3/_source.py:122-131]().
- **`list_objects()`**: Returns an async generator to iterate over a bucket or prefix [python/tests/connectors/test_amazon_s3.py:55-74]().
- **`get_object()`**: Directly fetches a single `S3File` instance by URI or Bucket/Key [python/cocoindex/connectors/amazon_s3/_source.py:183-207]().

### S3 Path Resolution
The `S3FilePath` uses the full S3 object key as its resolved path [python/cocoindex/connectors/amazon_s3/_source.py:60-101](). Its memoization key (`__coco_memo_key__`) includes the bucket name to ensure stability if the same key exists in multiple buckets [python/cocoindex/connectors/amazon_s3/_source.py:98-101]().

Sources: [python/cocoindex/connectors/amazon_s3/_source.py:60-207]()

## Google Drive

The `google_drive` connector allows ingesting files from Google Drive folders using service account authentication.

### Setup and Authentication
- **Service Account**: Authenticates via `Credentials.from_service_account_file()` using read-only scopes [python/cocoindex/connectors/google_drive/_source.py:148-177]().
- **`DriveFilePath`**: Maps file paths to Google Drive file IDs via `resolve()` [python/cocoindex/connectors/google_drive/_source.py:33-64]().

### Workspace File Handling
Google Workspace files (Docs, Sheets, Slides) do not have a direct binary download. The connector automatically exports them to standard formats:
- **Docs**: Exported to `text/markdown` [python/cocoindex/connectors/google_drive/_source.py:71-75]()
- **Sheets**: Exported to `text/csv` [python/cocoindex/connectors/google_drive/_source.py:71-75]()
- **Slides**: Exported to `text/plain` [python/cocoindex/connectors/google_drive/_source.py:71-75]()

Sources: [python/cocoindex/connectors/google_drive/_source.py:33-146]()

## Azure Blob Storage

The Azure Blob Storage connector facilitates indexing blobs into target stores and executing incremental transforms over container data.

### Implementation Details
- **Blob Listing**: Scans a container for blobs matching specific prefixes.
- **`AzureBlobFile`**: Implements the standard `FileLike` interface, enabling chunk extraction and embedding incrementally.

Sources: [docs/src/content/docs/connectors/azure_blob.mdx]()

## OCI Object Storage

The `oci_object_storage` connector supports Oracle Cloud Infrastructure. It features a unique **Live Mode** that reacts to object events in real-time.

### Live Mode Architecture
Unlike standard polling, OCI Object Storage can be watched via an event stream delivered through OCI Streaming or Kafka.

**OCI Live Ingestion Diagram**
```mermaid
graph LR
    subgraph "OCI Cloud Infrastructure"
        Bucket["ObjectStorageBucket"]
        Events["OCIEventService"]
    end
    
    subgraph "CocoIndex App Runtime"
        Kafka["KafkaSource (topic_as_stream)"]
        OCIWalker["OCIWalker.items()"]
        LiveMap["LiveMapView"]
        Operator["LiveComponentOperator"]
    end

    Bucket -->|"ObjectMutation"| Events
    Events -->|"KafkaMessage"| Kafka
    Kafka -->|"PayloadBytes"| OCIWalker
    OCIWalker --> LiveMap
    LiveMap -->|"reconcile"| Operator
```
Sources: [python/cocoindex/connectors/oci_object_storage/_source.py:1-53](), [python/cocoindex/connectors/kafka/_source.py:1-40]()

## Summary of File Sources

| Connector | Resolved Path Type | Content Fingerprint | Live Support |
| :--- | :--- | :--- | :--- |
| **LocalFS** | `pathlib.Path` (Absolute) | Mtime + size hash | Yes (via watchdog) |
| **Amazon S3** | Object Key (`str`) | S3 ETag | No (Polling only) |
| **Google Drive** | File ID (`str`) | Mtime / size | No |
| **Azure Blob** | Blob Name (`str`) | ETag / MD5 | No |
| **OCI** | Object Name (`str`) | ETag | Yes (via Kafka/Streaming event feed) |

Sources: [python/cocoindex/connectors/localfs/_source.py:35-68](), [python/cocoindex/connectors/amazon_s3/_source.py:103-131](), [python/cocoindex/connectors/oci_object_storage/_source.py:85-141]()

---

# Page: Database and Streaming Sources

# Database and Streaming Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/cocoindex/_internal/extras.py](python/cocoindex/_internal/extras.py)
- [python/cocoindex/connectorkits/async_adapters.py](python/cocoindex/connectorkits/async_adapters.py)
- [python/cocoindex/connectors/amazon_s3/_source.py](python/cocoindex/connectors/amazon_s3/_source.py)
- [python/cocoindex/connectors/google_drive/_source.py](python/cocoindex/connectors/google_drive/_source.py)
- [python/cocoindex/connectors/iggy/__init__.py](python/cocoindex/connectors/iggy/__init__.py)
- [python/cocoindex/connectors/iggy/_source.py](python/cocoindex/connectors/iggy/_source.py)
- [python/cocoindex/connectors/iggy/_target.py](python/cocoindex/connectors/iggy/_target.py)
- [python/cocoindex/connectors/kafka/_source.py](python/cocoindex/connectors/kafka/_source.py)
- [python/cocoindex/connectors/kafka/_target.py](python/cocoindex/connectors/kafka/_target.py)
- [python/cocoindex/connectors/oci_object_storage/_source.py](python/cocoindex/connectors/oci_object_storage/_source.py)
- [python/cocoindex/connectors/postgres/_source.py](python/cocoindex/connectors/postgres/_source.py)
- [python/cocoindex/connectors/turbopuffer/_target.py](python/cocoindex/connectors/turbopuffer/_target.py)
- [python/tests/common/iggy_stub.py](python/tests/common/iggy_stub.py)
- [python/tests/common/kafka_stub.py](python/tests/common/kafka_stub.py)
- [python/tests/connectorkits/__init__.py](python/tests/connectorkits/__init__.py)
- [python/tests/connectorkits/test_async_adapters.py](python/tests/connectorkits/test_async_adapters.py)
- [python/tests/connectors/test_amazon_s3.py](python/tests/connectors/test_amazon_s3.py)
- [python/tests/connectors/test_iggy_source.py](python/tests/connectors/test_iggy_source.py)
- [python/tests/connectors/test_iggy_target.py](python/tests/connectors/test_iggy_target.py)
- [python/tests/connectors/test_kafka_source.py](python/tests/connectors/test_kafka_source.py)
- [python/tests/connectors/test_kafka_target.py](python/tests/connectors/test_kafka_target.py)
- [python/tests/connectors/test_oci_object_storage.py](python/tests/connectors/test_oci_object_storage.py)
- [python/tests/connectors/test_source_items.py](python/tests/connectors/test_source_items.py)

</details>



## Purpose and Scope

This document details the implementation, architecture, and integration of database and streaming data sources within CocoIndex. It specifically covers the PostgreSQL source (`PgTableSource`, `RowFetcher`), the Kafka source (`topic_as_map`, `topic_as_stream`, `LiveMapFeed`), the Iggy source (`_PartitionState`, `_OffsetTracker`), asynchronous iterators (`async_adapters`), and how streaming sources integrate with CocoIndex's live mode execution engine.

Sources: [python/cocoindex/connectors/postgres/_source.py:1-5](), [python/cocoindex/connectors/kafka/_source.py:1-11](), [python/cocoindex/connectors/iggy/_source.py:1-7](), [python/cocoindex/connectorkits/async_adapters.py:1-5]()

---

## PostgreSQL Source

The PostgreSQL connector provides a read API for relational tables via `asyncpg`, mapping database rows to Python record types (dataclasses, Pydantic models, or NamedTuples) while offering dual-mode (sync/async) iteration [python/cocoindex/connectors/postgres/_source.py:1-143]().

### PgTableSource and RowFetcher

- **Type Mapping and Validation**: `PgTableSource` accepts a `row_type` or `row_factory` to parse raw dictionary rows into structured objects [python/cocoindex/connectors/postgres/_source.py:156-226](). It validates all table names, schema names, and column identifiers against regular expressions to prevent SQL injection [python/cocoindex/connectors/postgres/_source.py:31-55]().
- **Dual-Mode Iteration**: `RowFetcher` implements both `__iter__` and `__aiter__` [python/cocoindex/connectors/postgres/_source.py:80-143](). Synchronous iteration relies on `async_to_sync_iter` [python/cocoindex/connectors/postgres/_source.py:140-142]().
- **Transaction Isolation**: Row fetching executes within a read-only `repeatable_read` database transaction to guarantee snapshot consistency during the scan [python/cocoindex/connectors/postgres/_source.py:135-139]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        PostgreSQLTable["PostgreSQL Table"]
        SyncAsyncIteration["Sync/Async Iteration"]
    end

    subgraph "Code Entity Space [python/cocoindex/connectors/postgres/_source.py]"
        PgTableSource["PgTableSource[RowT]"] --> RowFetcher["RowFetcher[RowT]"]
        RowFetcher -->|__aiter__| AsyncCursor["asyncpg.cursor()"]
        RowFetcher -->|__iter__| AsyncToSync["async_to_sync_iter()"]
        PgTableSource -->|Validates Identifiers| Validate["_validate_identifier()"]
    end

    PostgreSQLTable --> PgTableSource
    SyncAsyncIteration --> RowFetcher
```
**Diagram: PostgreSQL Source Architecture Bridge**

Sources: [python/cocoindex/connectors/postgres/_source.py:31-153](), [python/cocoindex/connectors/postgres/_source.py:156-226]()

---

## Kafka and Iggy Streaming Sources

Distributed streaming platforms integrate with CocoIndex via specialized consumers that manage offsets, partition watermarks, and backpressure-aware acknowledgment [python/cocoindex/connectors/kafka/_source.py:4-11](), [python/cocoindex/connectors/iggy/_source.py:1-7]().

### Kafka Source (`topic_as_map`, `topic_as_stream`, `LiveMapFeed`)

- **Primitives**: `topic_as_stream` exposes a primitive `LiveStream` of raw messages, while `topic_as_map` interprets messages as a keyed map of change events [python/cocoindex/connectors/kafka/_source.py:4-8]().
- **Offset Tracking & Commits**: The `_OffsetTracker` and `_PartitionState` classes track inflight offsets [python/cocoindex/connectors/kafka/_source.py:52-206](). Downstream tasks register readiness handles via `track()`. Once contiguous completed offsets are drained, `_commit()` commits the offset to the Kafka broker, ensuring at-least-once delivery [python/cocoindex/connectors/kafka/_source.py:94-147]().

### Iggy Source

- **Partition State Management**: The `apache_iggy` connector utilizes `_PartitionState` and `_OffsetTracker` to consume messages across partitions [python/cocoindex/connectors/iggy/_source.py:17-204]().
- **Watermarking**: It tracks high watermarks (`_high_watermark`) to determine when the consumer has caught up to the initial partition state, invoking `_store_offset` upon successful processing [python/cocoindex/connectors/iggy/_source.py:80-144]().

Sources: [python/cocoindex/connectors/kafka/_source.py:4-206](), [python/cocoindex/connectors/iggy/_source.py:17-204]()

---

## Async Adapters (`async_adapters.py`)

CocoIndex provides robust utility bridges between synchronous iterators and asynchronous generators to support connectors operating across threading boundaries [python/cocoindex/connectorkits/async_adapters.py:1-5]().

- **`sync_to_async_iter`**: Adapts a synchronous iterator function to an async iterator by running the synchronous iteration inside a dedicated daemon thread backed by `_contextvars.copy_context()` and an inter-thread queue (`_queue.Queue`) [python/cocoindex/connectorkits/async_adapters.py:24-99]().
- **`async_to_sync_iter`**: Converts an asynchronous iterator into a synchronous iterator by running an event loop in a producer thread, protected against invocation from within a running event loop [python/cocoindex/connectorkits/async_adapters.py:101-181]().

Sources: [python/cocoindex/connectorkits/async_adapters.py:1-181]()

---

## Live Mode Integration for Streaming Sources

Streaming sources integrate with CocoIndex's live mode to transition from batch scans to continuous stream processing [python/cocoindex/connectors/oci_object_storage/_source.py:1-13]().

### The LiveComponent Protocol and Data Flow

Live components implement catch-up scans followed by live updates via `LiveComponentOperator` [python/cocoindex/_internal/live_component.py:100-137]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        StreamingBroker["Streaming Broker / Kafka Topic"]
        LiveWatch["Live Tailing & Catch-Up"]
    end

    subgraph "Code Entity Space [python/cocoindex/connectors/kafka/_source.py]"
        PartitionState["_PartitionState"] --> OffsetTracker["_OffsetTracker"]
        OffsetTracker -->|Readiness Event| ReadyEvent["ready_event.set()"]
        PartitionState -->|Commit Offset| AsyncCommit["_commit()"]
    end

    subgraph "Live Protocol [python/cocoindex/_internal/live_component.py]"
        LiveComp["LiveComponent Protocol"] --> LiveOp["LiveComponentOperator"]
    end

    StreamingBroker --> PartitionState
    LiveWatch --> LiveComp
```
**Diagram: Streaming Source Live Integration Code Bridge**

- **Readiness Tracking**: Sources evaluate caught-up status (`is_caught_up()`) across all partitions before signaling `ready_event` [python/cocoindex/connectors/kafka/_source.py:90-93](), [python/cocoindex/connectors/iggy/_source.py:95-97]().
- **Fast Path Completion**: When a readiness handle resolves immediately (`_IMMEDIATE_READY`), state updates skip task creation overhead [python/cocoindex/connectors/kafka/_source.py:94-104]().

Sources: [python/cocoindex/connectors/kafka/_source.py:52-179](), [python/cocoindex/_internal/live_component.py:100-137]()

---

## Kafka Target Connector (`KafkaTopicTarget`)

CocoIndex can export target states back into Kafka topics using a two-level target hierarchy [python/cocoindex/connectors/kafka/_target.py:1-7]().

- **Topic Level (`_TopicHandler`)**: Manages the topic container specification (`_TopicSpec`) and generation tracking without performing topic creation/deletion directly [python/cocoindex/connectors/kafka/_target.py:144-200]().
- **Message Level (`_MessageHandler`)**: Reconciles individual keys and desired values, producing messages asynchronously via `AIOProducer` [python/cocoindex/connectors/kafka/_target.py:61-142]().
- **Tombstones**: If a `deletion_value_fn` is supplied, deletions invoke the custom callable; otherwise, a standard Kafka tombstone (`value=None`) is produced [python/cocoindex/connectors/kafka/_target.py:114-124]().

Sources: [python/cocoindex/connectors/kafka/_target.py:1-200](), [python/tests/connectors/test_kafka_target.py:72-197]()

---

# Page: Built-in Processing Functions

# Built-in Processing Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/timeouts.mdx](docs/src/content/docs/advanced_topics/timeouts.mdx)
- [docs/src/content/docs/ops/litellm.mdx](docs/src/content/docs/ops/litellm.mdx)
- [docs/src/content/docs/ops/text.mdx](docs/src/content/docs/ops/text.mdx)
- [python/cocoindex/_internal/deadline.py](python/cocoindex/_internal/deadline.py)
- [python/cocoindex/ops/litellm.py](python/cocoindex/ops/litellm.py)
- [python/cocoindex/ops/sentence_transformers.py](python/cocoindex/ops/sentence_transformers.py)
- [python/tests/core/test_function_batching.py](python/tests/core/test_function_batching.py)
- [python/tests/ops/conftest.py](python/tests/ops/conftest.py)
- [python/tests/ops/test_embedder_refactor.py](python/tests/ops/test_embedder_refactor.py)
- [python/tests/ops/test_litellm_concurrency.py](python/tests/ops/test_litellm_concurrency.py)
- [python/tests/ops/test_litellm_retry_delegation.py](python/tests/ops/test_litellm_retry_delegation.py)
- [python/tests/ops/test_litellm_timeouts.py](python/tests/ops/test_litellm_timeouts.py)

</details>



## Purpose and Scope

Built-in processing functions are transformation operations implemented in the Rust engine or provided as optimized Python operations via the `@coco.fn` system. These functions are invoked through the CocoIndex dataflow pipeline to handle common tasks like text splitting, embedding generation, and entity resolution.

This page provides a high-level overview of the built-in function categories. For deep technical details, configuration parameters, and implementation specifics, refer to the child pages:

- **[Text Processing and Chunking](#6.1)**: Syntax-aware splitting, regex-based splitting, and language detection.
- **[Embedding Functions](#6.2)**: Local model support via `SentenceTransformer` and cloud API support via `LiteLLM`.
- **[Entity Resolution](#6.3)**: Deduplication and canonicalization of entities across datasets.

Sources: [python/cocoindex/ops/text.py:1-12](), [python/cocoindex/ops/sentence_transformers.py:1-5]()

## Function Architecture

CocoIndex functions bridge the gap between high-level Python definitions and high-performance execution. Functions are typically decorated with `@coco.fn` (or `as_async`), which enables features like automatic memoization (caching), batching for I/O efficiency, and specialized execution on GPUs.

### Natural Language Space to Code Entity Space

The following diagrams illustrate how high-level processing concepts map to specific code entities within the CocoIndex codebase.

**Processing Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Split["'Split this text by syntax'"]
        Embed["'Generate vectors for these chunks'"]
        Resolve["'Find duplicate entities'"]
    end

    subgraph "Code Entity Space (python/cocoindex/ops/)"
        RecursiveSplitter["[text.py] RecursiveSplitter"]
        STEmbedder["[sentence_transformers.py] SentenceTransformerEmbedder"]
        LiteLLMEmbedder["[litellm.py] LiteLLMEmbedder"]
        EntityResolution["[entity_resolution/] resolve_entities()"]
    end

    subgraph "Execution Layer (python/cocoindex/_internal/)"
        GPURunner["[runner.py] GPURunner"]
        BatchQueue["[core.py] BatchQueue"]
    end

    Split --> RecursiveSplitter
    Embed --> STEmbedder
    Embed --> LiteLLMEmbedder
    Resolve --> EntityResolution

    STEmbedder --> GPURunner
    LiteLLMEmbedder --> BatchQueue
```
Sources: [python/cocoindex/ops/text.py:121-145](), [python/cocoindex/ops/sentence_transformers.py:53-78](), [python/cocoindex/ops/litellm.py:170-194](), [python/cocoindex/_internal/runner.py:38-66]()

**Internal Resource and Chunking Flow**
```mermaid
graph LR
    subgraph "Data Structures"
        Chunk["[resources/chunk.py] Chunk"]
        TextPos["[resources/chunk.py] TextPosition"]
    end

    subgraph "Rust Implementation (rust/ops_text/)"
        RS_Chunk["[src/split/mod.rs] Chunk"]
        RS_Recursive["[src/split/recursive.rs] RecursiveChunker"]
    end

    subgraph "Python Interface"
        PY_Text["[ops/text.py] _convert_chunk"]
    end

    RS_Recursive --> RS_Chunk
    RS_Chunk -- "FFI/PyO3" --> PY_Text
    PY_Text --> Chunk
    Chunk --> TextPos
```
Sources: [rust/ops_text/src/split/mod.rs:16-25](), [rust/ops_text/src/split/recursive.rs:47-54](), [python/cocoindex/ops/text.py:194-200]()

## Built-in Categories

### 1. Text Processing and Chunking
CocoIndex provides robust utilities for breaking down large documents into manageable pieces while preserving semantic context.
- **`RecursiveSplitter`**: Uses tree-sitter parsers for syntax-aware splitting across 30+ programming languages and Markdown. [python/cocoindex/ops/text.py:121-153]()
- **`SeparatorSplitter`**: A regex-based splitter for custom delimiters with options to keep separators left or right. [python/cocoindex/ops/text.py:40-73]()
- **`detect_code_language`**: Utility to map file extensions to supported tree-sitter languages. [python/cocoindex/ops/text.py:20-38]()

For details, see [Text Processing and Chunking](#6.1).

### 2. Embedding Functions
Embedding functions transform text into high-dimensional vectors for semantic search.
- **Local Execution**: `SentenceTransformerEmbedder` allows running models locally with `runner=coco.GPU` support for high throughput and automatic OOM retries. [python/cocoindex/ops/sentence_transformers.py:122-165]()
- **Cloud APIs**: `LiteLLMEmbedder` provides a unified interface to 100+ providers with built-in transient error retries and batch splitting. [python/cocoindex/ops/litellm.py:147-167]()

For details, see [Embedding Functions](#6.2).

### 3. Entity Resolution
The `entity_resolution` module provides tools to link disparate mentions of the same real-world entity.
- **Similarity Search**: Uses FAISS-based indexing for fast candidate retrieval.
- **LLM Refinement**: Employs `LlmPairResolver` to handle complex disambiguation tasks where simple string matching fails.

For details, see [Entity Resolution](#6.3).

Sources: [python/cocoindex/ops/text.py:1-12](), [python/cocoindex/ops/sentence_transformers.py:1-10](), [python/cocoindex/ops/litellm.py:1-15]()

## Execution Characteristics

Built-in functions leverage the CocoIndex core engine to optimize performance:

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Batching** | Concurrent calls are automatically grouped into a single execution to optimize GPU or API utilization. | `coco.fn.as_async(batching=True)` [python/tests/core/test_function_batching.py:35-42]() |
| **Memoization** | Results are cached based on input content and logic fingerprints to avoid redundant computation. | `coco.fn(memo=True)` [python/cocoindex/ops/sentence_transformers.py:167-171]() |
| **GPU Isolation** | GPU-heavy tasks can be isolated in separate processes or fractional allocations. | `GPURunner` via `coco.GPU` [python/cocoindex/ops/sentence_transformers.py:122-125]() |
| **Retry Logic** | Built-in handling for transient API failures or local OOM errors. | `_retry_litellm_call` [python/cocoindex/ops/litellm.py:93-109]() |

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Fn as "@coco.fn Decorator"
    participant Runner as "[runner.py] Runner"
    participant Batch as "[core.py] BatchQueue"

    User->>Fn: Call embed("hello")
    Fn->>Runner: Check Cache / Request Execution
    Runner->>Batch: Enqueue Item
    Note over Batch: Accumulate concurrent calls
    Batch->>Runner: Execute Batch (e.g., on GPU)
    Runner-->>User: Return Future/Result
```
Sources: [python/cocoindex/ops/sentence_transformers.py:122-165](), [python/cocoindex/_internal/runner.py:38-66](), [python/tests/core/test_function_batching.py:108-152]()

## Summary Table

| Category | Main Class/Function | File Path |
| :--- | :--- | :--- |
| **Text** | `RecursiveSplitter` | [python/cocoindex/ops/text.py]() |
| **Text** | `SeparatorSplitter` | [python/cocoindex/ops/text.py]() |
| **Embedding** | `SentenceTransformerEmbedder` | [python/cocoindex/ops/sentence_transformers.py]() |
| **Embedding** | `LiteLLMEmbedder` | [python/cocoindex/ops/litellm.py]() |
| **Transcription**| `LiteLLMTranscriber` | [python/cocoindex/ops/litellm.py]() |
| **Resolution** | `resolve_entities` | `python/cocoindex/ops/entity_resolution/` |

Sources: [python/cocoindex/ops/text.py:6-11](), [python/cocoindex/ops/sentence_transformers.py:9-10](), [python/cocoindex/ops/litellm.py:10-14]()

---

# Page: Text Processing and Chunking

# Text Processing and Chunking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/ops/text.mdx](docs/src/content/docs/ops/text.mdx)
- [examples/image_search/frontend/package-lock.json](examples/image_search/frontend/package-lock.json)
- [examples/image_search/frontend/package.json](examples/image_search/frontend/package.json)
- [python/cocoindex/ops/code.py](python/cocoindex/ops/code.py)
- [python/tests/ops/test_code.py](python/tests/ops/test_code.py)
- [python/tests/ops/test_text.py](python/tests/ops/test_text.py)
- [rust/ops_text/Cargo.toml](rust/ops_text/Cargo.toml)
- [rust/ops_text/src/lib.rs](rust/ops_text/src/lib.rs)
- [rust/ops_text/src/split/by_separators.rs](rust/ops_text/src/split/by_separators.rs)
- [rust/ops_text/src/split/mod.rs](rust/ops_text/src/split/mod.rs)
- [rust/ops_text/src/split/recursive.rs](rust/ops_text/src/split/recursive.rs)
- [rust/py/src/batching.rs](rust/py/src/batching.rs)
- [rust/py/src/code.rs](rust/py/src/code.rs)

</details>



Text processing and chunking functions transform raw text data into structured formats suitable for downstream AI operations. This page covers CocoIndex's built-in functions for parsing, language detection, and intelligent text splitting, implemented in Rust for performance and exposed via the Python SDK.

## Overview

CocoIndex provides specialized utilities for handling text at various levels of granularity. These utilities are designed to be used within `@coco.fn` decorated functions or as standalone processing steps. A key optimization in CocoIndex is the `CodeSource` handle (`python/cocoindex/ops/code.py:CodeSource`), which ensures that source text is parsed into an AST at most once, even if shared across multiple consumers like splitters and structural matchers [python/cocoindex/ops/code.py:30-43]().

| Component | Purpose | Primary Use Case |
|----------|---------|------------------|
| `Chunk` | Data type for text segments | Tracking text content with precise source positions [rust/ops_text/src/split/mod.rs:16-25]() |
| `detect_code_language` | Identify language from filename | Routing files to language-specific processing [python/cocoindex/ops/text.py:20-37]() |
| `RecursiveSplitter` | Smart chunking with syntax awareness | Semantic text splitting using Tree-sitter [python/cocoindex/ops/text.py:121-145]() |
| `SeparatorSplitter` | Regex-based splitting | Direct control over split boundaries [python/cocoindex/ops/text.py:40-61]() |
| `CodeSource` | Reusable parsed AST handle | Efficiently sharing one parse across multiple operations [python/cocoindex/ops/code.py:30-56]() |

Sources: [python/cocoindex/ops/text.py:1-12](), [rust/ops_text/src/split/mod.rs:1-15](), [python/cocoindex/ops/code.py:1-9]()

## Data Types and Position Tracking

The core unit of text processing is the `Chunk` (`rust/ops_text/src/split/mod.rs:Chunk`). Unlike simple string splitting, CocoIndex tracks byte offsets, character offsets, and line/column information to ensure traceability back to the source document.

### The Chunk Data Type
The `Chunk` object contains the extracted text and its bounding coordinates. In the Rust core, `PyChunk` (`rust/py/src/code.rs:PyCodeMatch`) or equivalent FFI structures pass these offsets to Python without copying the full text string across the FFI boundary.

```python
# Python representation
@dataclass
class Chunk:
    text: str
    start: TextPosition
    end: TextPosition

@dataclass
class TextPosition:
    byte_offset: int
    char_offset: int
    line: int
    column: int
```

Sources: [python/cocoindex/ops/text.py:194-207](), [rust/ops_text/src/split/mod.rs:16-25](), [rust/py/src/code.rs:53-64]()

### Position Calculation Logic
CocoIndex uses a `LineIndex` (`cocoindex_code_ast::LineIndex`) to efficiently convert byte offsets into `OutputPosition` (char offset, line, column) [rust/ops_text/src/split/mod.rs:11](). This index is built once per `CodeSource` and memoized.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputDoc["Source Document Text"]
    end

    subgraph "Code Entity Space"
        InputText["rust/code_ast:CodeSource"]
        LineIndexBuild["rust/code_ast:LineIndex::build"]
        GetPos["rust/code_ast:LineIndex::position"]
        BuildMatches["rust/py/src/code.rs:build_matches"]
        ChunkFrom["rust/py/src/code.rs:chunk_from"]
        PyChunkObj["rust/py/src/code.rs:PyChunk"]
        
        InputDoc --> InputText
        InputText --> LineIndexBuild
        LineIndexBuild --> GetPos
        GetPos --> BuildMatches
        BuildMatches --> ChunkFrom
        ChunkFrom --> PyChunkObj
    end
```
Title: "Position Calculation and FFI Bridging"

Sources: [rust/ops_text/src/split/mod.rs:11](), [rust/py/src/code.rs:53-89]()

## Language Detection

The `detect_code_language` function maps file extensions to standardized language names using the `prog_langs` registry [python/tests/ops/test_text.py:12-45]().

- **Implementation**: Uses `cocoindex_code_ast::prog_langs` to detect languages like `python`, `rust`, `javascript`, etc., based on extensions (e.g., `.py`, `.rs`) [python/tests/ops/test_text.py:12-42]().
- **Case Sensitivity**: Lookups are case-insensitive (e.g., `.PY` matches `python`) [python/tests/ops/test_text.py:47-54]().

Sources: [python/cocoindex/ops/text.py:20-37](), [python/tests/ops/test_text.py:12-54]()

## RecursiveSplitter (Syntax-Aware)

The `RecursiveSplitter` (`cocoindex.ops.text.RecursiveSplitter`) uses a hierarchical approach to split text. If a language is supported by Tree-sitter, it splits at logical AST boundaries (functions, classes). Otherwise, it falls back to regex-based separators [rust/ops_text/src/split/recursive.rs:1-11]().

### Tree-Sitter and CodeSource
A `CodeSource` (`python/cocoindex/ops/code.py:CodeSource`) can be passed to the splitter to reuse a cached AST. This is highly efficient when performing both splitting and structural matching (via `CodePattern`) on the same file [python/cocoindex/ops/code.py:30-38]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        RawCode["Source Code File"]
    end

    subgraph "Code Entity Space"
        CS["python/cocoindex/ops/code.py:CodeSource"]
        RC["rust/ops_text/src/split/recursive.rs:RecursiveChunker"]
        TSNI["rust/ops_text/src/split/recursive.rs:TreeSitterNodeIter"]
        TCI["rust/ops_text/src/split/recursive.rs:TextChunksIter"]
        DefaultRegex["rust/ops_text/src/split/recursive.rs:DEFAULT_LANGUAGE_CONFIG"]
        
        RawCode --> CS
        CS --> RC
        RC -->|"tree_sitter_info exists"| TSNI
        RC -->|"No grammar fallback"| TCI
        TSNI -->|"fill_gap()"| DefaultRegex
    end
```
Title: "Syntax-Aware Recursive Splitting Architecture"

Sources: [python/cocoindex/ops/code.py:30-56](), [rust/ops_text/src/split/recursive.rs:54-213]()

### Configuration
- `chunk_size`: Target size in bytes [docs/src/content/docs/ops/text.mdx:40-41]().
- `min_chunk_size`: Minimum chunk size in bytes [docs/src/content/docs/ops/text.mdx:42-43]().
- `chunk_overlap`: Byte overlap between chunks [docs/src/content/docs/ops/text.mdx:44-45]().
- `custom_languages`: `CustomLanguageConfig` objects for defining regex-based hierarchical splitting for new formats [rust/ops_text/src/split/recursive.rs:18-34]().

Sources: [rust/ops_text/src/split/recursive.rs:18-46](), [docs/src/content/docs/ops/text.mdx:40-45]()

## SeparatorSplitter (Regex-Based)

`SeparatorSplitter` (`cocoindex.ops.text.SeparatorSplitter`) performs direct splitting using regular expressions. It is implemented via the `SeparatorSplitter` struct in Rust [rust/ops_text/src/split/by_separators.rs:41-45]().

### Features
- **Regex Patterns**: OR-joins multiple regex strings with multiline support [rust/ops_text/src/split/by_separators.rs:52-66]().
- **Keep Separator**:
    - `Left`: Appends separator to the end of the preceding chunk [rust/ops_text/src/split/by_separators.rs:10-12]().
    - `Right`: Prepends separator to the start of the following chunk [rust/ops_text/src/split/by_separators.rs:13-15]().
- **Trimming**: Optional whitespace trimming via `trim` config parameter [rust/ops_text/src/split/by_separators.rs:26-27]().

Sources: [rust/ops_text/src/split/by_separators.rs:1-68](), [python/tests/ops/test_text.py:62-140]()

## Implementation Architecture

The system bridges Python's high-level API to Rust's high-performance core using PyO3.

```mermaid
sequenceDiagram
    participant P as python/cocoindex/ops/text.py:RecursiveSplitter
    participant C as rust/py/src/ops.rs:PyRecursiveSplitter
    participant R as rust/ops_text/src/split/recursive.rs:RecursiveChunker
    participant A as rust/code_ast/src/source.rs:CodeSource
    
    P->>C: split(text, chunk_size, language)
    C->>A: tree() (Get or parse AST)
    A-->>C: ParseOutcome
    C->>R: chunker.split(CodeSource, config)
    R->>R: Recursive splitting logic
    R-->>C: Vec<Chunk> (Byte ranges)
    C-->>P: List[PyChunk]
    P->>P: _convert_chunk() (Extracts text via slicing)
```
Title: "Python to Rust FFI Execution Flow for RecursiveSplitter"

Sources: [rust/py/src/ops.rs:1-225](), [python/cocoindex/ops/text.py:1-191](), [rust/code_ast/src/source.rs:131-146]()

### Key Files and Roles
- `rust/code_ast/src/source.rs`: Implements `CodeSource` with lazy, memoized parsing [rust/code_ast/src/source.rs:1-38]().
- `rust/ops_text/src/split/recursive.rs`: The core recursive splitting algorithm [rust/ops_text/src/split/recursive.rs:1-11]().
- `rust/py/src/ops.rs`: PyO3 bindings for `RecursiveSplitter` and `SeparatorSplitter` [rust/py/src/ops.rs:1-10]().
- `python/cocoindex/ops/text.py`: Python-facing API and `Chunk` assembly [python/cocoindex/ops/text.py:1-18]().
- `rust/ops_text/src/split/by_separators.rs`: Separator-based string chunking implementation [rust/ops_text/src/split/by_separators.rs:1-15]().

Sources: [rust/code_ast/src/lib.rs:1-16](), [rust/py/src/ops.rs:1-10](), [python/cocoindex/ops/text.py:1-18](), [rust/ops_text/src/split/by_separators.rs:1-15]()

---

# Page: Embedding Functions

# Embedding Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/timeouts.mdx](docs/src/content/docs/advanced_topics/timeouts.mdx)
- [docs/src/content/docs/ops/litellm.mdx](docs/src/content/docs/ops/litellm.mdx)
- [python/cocoindex/_internal/deadline.py](python/cocoindex/_internal/deadline.py)
- [python/cocoindex/ops/litellm.py](python/cocoindex/ops/litellm.py)
- [python/cocoindex/ops/sentence_transformers.py](python/cocoindex/ops/sentence_transformers.py)
- [python/tests/core/test_function_batching.py](python/tests/core/test_function_batching.py)
- [python/tests/core/test_gpu_pool.py](python/tests/core/test_gpu_pool.py)
- [python/tests/ops/conftest.py](python/tests/ops/conftest.py)
- [python/tests/ops/test_embedder_refactor.py](python/tests/ops/test_embedder_refactor.py)
- [python/tests/ops/test_litellm_concurrency.py](python/tests/ops/test_litellm_concurrency.py)
- [python/tests/ops/test_litellm_retry_delegation.py](python/tests/ops/test_litellm_retry_delegation.py)
- [python/tests/ops/test_litellm_timeouts.py](python/tests/ops/test_litellm_timeouts.py)
- [rust/py/src/gpu_pool.rs](rust/py/src/gpu_pool.rs)
- [rust/utils/src/gpu_pool.rs](rust/utils/src/gpu_pool.rs)

</details>



Embedding functions in CocoIndex transform raw data (primarily text) into numerical vector representations. These functions are designed for high-performance incremental processing, supporting local execution (via GPU/CPU) and external API providers through a unified interface.

## The Embedder Protocol

All embedding operations in CocoIndex implement the `Embedder` protocol and the `VectorSchemaProvider` interface [python/cocoindex/resources/schema.py:16-20](). This allows target connectors (like vector databases) to automatically determine the necessary dimensions and data types for storage without manual configuration [python/cocoindex/resources/schema.py:33-39]().

Key features of the embedding infrastructure include:
- **Automatic Batching**: Multiple concurrent calls to an embedder are automatically grouped into batches to optimize GPU utilization or API throughput [python/cocoindex/ops/sentence_transformers.py:122-128](), [python/cocoindex/ops/litellm.py:77-79]().
- **Memoization**: Embedding results are cached based on the input text and model configuration, preventing redundant computation [python/cocoindex/ops/sentence_transformers.py:167-173](), [python/cocoindex/ops/litellm.py:44-57]().
- **GPU Runner Support**: Local models are assigned to a dedicated `GPURunner` that manages fractional VRAM allocations and serializes execution to prevent OOM [rust/utils/src/gpu_pool.rs:20-32]().
- **Error Recovery**: The system can detect composition-dependent failures (like VRAM OOM or API token limits) and automatically retry with smaller batches [python/cocoindex/ops/sentence_transformers.py:161-164]().

### Embedding Data Flow
The following diagram illustrates how a string moves from natural language into the vector space through the CocoIndex execution layers.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TextIn["'Hello World' (str)"]
    end

    subgraph "Code_Entity_Space_Pipeline"
        EmbedCall["embed(text)<br/>@coco.fn(memo=True)"]
        Memo["LMDB Cache<br/>(Logic + Input Fingerprint)"]
        BatchQueue["core.BatchQueue<br/>(Coalesces concurrent calls)"]
        BatchFn["_embed(list[str])<br/>@coco.fn(batching=True)"]
        Runner["GPURunner / SubprocessRunner<br/>(Resource Isolation)"]
    end

    subgraph "Vector_Space"
        VectorOut["NDArray[float32]<br/>(e.g., shape 768)"]
    end

    TextIn --> EmbedCall
    EmbedCall --> Memo
    Memo -- "Miss" --> BatchQueue
    BatchQueue --> BatchFn
    BatchFn --> Runner
    Runner --> VectorOut
    VectorOut -- "Cache Result" --> Memo
```
**Sources:** [python/cocoindex/ops/sentence_transformers.py:122-173](), [python/cocoindex/_internal/runner.py:1-48](), [python/cocoindex/_internal/batching.py:1-20]()

---

## SentenceTransformerEmbedder (Local Models)

The `SentenceTransformerEmbedder` provides a thread-safe wrapper around the `sentence-transformers` library for local execution [python/cocoindex/ops/sentence_transformers.py:53-57]().

### Key Implementation Details
- **Lazy Loading**: Models are loaded into memory only when the first embedding request is made, using a thread-safe `_get_model` method with a `threading.Lock` [python/cocoindex/ops/sentence_transformers.py:108-120]().
- **GPU Affinity**: The `_embed` method is decorated with `runner=coco.GPU`, ensuring model inference happens on the correct hardware context with proper resource acquisition [python/cocoindex/ops/sentence_transformers.py:122]().
- **OOM Resilience**: If an accelerator (CUDA/MPS) runs out of memory, the embedder raises `coco.RetryWithSmallerBatch`. The engine then halves the batch and retries, eventually falling back to single-item processing if necessary [python/cocoindex/ops/sentence_transformers.py:161-164](), [python/cocoindex/ops/sentence_transformers.py:25-32]().

### Usage Example
```python
from cocoindex.ops.sentence_transformers import SentenceTransformerEmbedder

# Initialize with a HuggingFace model
embedder = SentenceTransformerEmbedder(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cuda"
)

# Reports schema to vector DBs: size 384, float32
schema = await embedder.__coco_vector_schema__()
```
**Sources:** [python/cocoindex/ops/sentence_transformers.py:80-120](), [python/cocoindex/ops/sentence_transformers.py:145-165]()

---

## LiteLLMEmbedder (API-based Models)

The `LiteLLMEmbedder` leverages the LiteLLM library to provide a unified interface to over 100+ embedding providers (OpenAI, Anthropic, Azure, Cohere, etc.) [docs/src/content/docs/ops/litellm.mdx:4-6]().

### Implementation Features
- **Transient Error Retries**: Implements retry logic for 429 (Rate Limit) and 5xx (Server Error) status codes using exponential backoff within configured deadlines [python/cocoindex/ops/litellm.py:41-70](), [python/cocoindex/ops/litellm.py:102-108]().
- **Unified Call Mapping**: Uses `litellm.aembedding` for non-blocking I/O [docs/src/content/docs/ops/litellm.mdx:29-37]().
- **Parameter Sanitization**: Automatically handles `encoding_format="float"` and `drop_params=True` for providers like OpenAI and Voyage that have strict schema requirements [python/tests/ops/test_embedder_refactor.py:80-113]().
- **Concurrency Limiting**: Supports `max_inflight_requests` to cap parallel requests against self-hosted endpoints or rate-limited APIs [docs/src/content/docs/ops/litellm.mdx:75-93]().

### LiteLLM Integration Diagram
```mermaid
graph LR
    subgraph "CocoIndex_SDK"
        AppCall["embedder.embed(text)"]
        Batcher["BatchQueue<br/>(Aggregation)"]
    end

    subgraph "LiteLLMEmbedder_Entity"
        RetryLogic["_retry_litellm_call<br/>(Deadline-aware)"]
        ExceptionCheck["_is_retryable_litellm_error<br/>(Status code filter)"]
        AE["litellm.aembedding"]
    end

    subgraph "Cloud_Providers"
        OpenAI["OpenAI API"]
        Azure["Azure OpenAI"]
        Bedrock["AWS Bedrock"]
    end

    AppCall --> Batcher
    Batcher --> RetryLogic
    RetryLogic --> ExceptionCheck
    RetryLogic --> AE
    AE --> OpenAI
    AE --> Azure
    AE --> Bedrock
```
**Sources:** [python/cocoindex/ops/litellm.py:38-70](), [python/cocoindex/ops/litellm.py:102-124](), [python/tests/ops/test_embedder_refactor.py:49-73]()

---

## Retries, Timeouts, and Batching

CocoIndex bridges the gap between single-item processing in the logic layer and high-throughput batch requirements of models using the `@coco.fn(batching=True)` decorator [python/tests/core/test_function_batching.py:35-42]().

### Batching Mechanics
1. **Concurrent Collection**: When multiple tasks call `embed(text)` simultaneously, the engine enqueues them in a batch queue [python/tests/core/test_function_batching.py:108-132]().
2. **Atomic Execution**: The first caller typically triggers batch execution while concurrent callers await the shared result [python/tests/core/test_function_batching.py:117-135]().
3. **Split-and-Retry**: If a batch fails due to token limits or GPU OOM, the engine uses recursive halving strategies to isolate failing items while preserving results for successful ones [python/tests/ops/test_embedder_refactor.py:169-190](), [python/cocoindex/ops/sentence_transformers.py:161-164]().

### Timeouts and Deadlines
Embedding operations integrate with CocoIndex's cooperative timeout framework (`coco.timeout`), allowing time budgets to bound execution and retries [python/cocoindex/_internal/deadline.py:36-48](). For API embedders, independent request timeouts can be specified via the `timeout` parameter to safeguard against unresponsive endpoints [python/cocoindex/ops/litellm.py:41]().

**Sources:** [python/cocoindex/_internal/deadline.py:36-60](), [python/tests/core/test_function_batching.py:35-56](), [python/tests/ops/test_embedder_refactor.py:115-140]()

---

# Page: Entity Resolution

# Entity Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/entity_resolution/.env.example](benchmarks/entity_resolution/.env.example)
- [benchmarks/entity_resolution/.gitignore](benchmarks/entity_resolution/.gitignore)
- [benchmarks/entity_resolution/README.md](benchmarks/entity_resolution/README.md)
- [benchmarks/entity_resolution/benchmark.py](benchmarks/entity_resolution/benchmark.py)
- [benchmarks/entity_resolution/pyproject.toml](benchmarks/entity_resolution/pyproject.toml)
- [python/cocoindex/ops/entity_resolution/__init__.py](python/cocoindex/ops/entity_resolution/__init__.py)
- [python/cocoindex/ops/entity_resolution/llm_resolver.py](python/cocoindex/ops/entity_resolution/llm_resolver.py)
- [python/tests/ops/test_entity_resolution.py](python/tests/ops/test_entity_resolution.py)
- [python/tests/ops/test_llm_pair_resolver.py](python/tests/ops/test_llm_pair_resolver.py)

</details>



The `entity_resolution` module provides a declarative, incremental pipeline for deduplicating entity names (such as persons, organizations, or technologies) into a canonical form. It combines vector similarity search with pluggable pair resolvers (including LLM-backed verification) to ensure high precision while maintaining an acyclic mapping of raw names to canonical identifiers.

### Overview

Entity resolution in CocoIndex is typically used in knowledge graph pipelines where entities extracted from disparate sources (such as transcripts or documents) refer to the same real-world object despite superficial naming variations (e.g., "Sam Altman" vs. "Altman").

The module operates through the following sequence:
1.  **Embedding** all unique entity names via an `Embedder` protocol.
2.  **Indexing** canonical names in a FAISS vector space.
3.  **Searching** for nearby candidates for each new entity using inner-product similarity.
4.  **Resolving** conflicts using a pluggable `PairResolver` protocol implementation.
5.  **Managing** canonical status according to configurable policies.

Sources: `[python/cocoindex/ops/entity_resolution/__init__.py:1-4]`

### Data Flow and Implementation

The core orchestrator is `resolve_entities()`, which processes a collection of entities and returns a `ResolvedEntities` container. To optimize performance, the module partitions entities into independent connected components based on vector similarity and resolves them concurrently `[python/cocoindex/ops/entity_resolution/__init__.py:110-112]()`.

#### System Architecture Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawEntities["Raw Entity Names (Iterable[str])"]
        EmbedderResource["Embedder (cocoindex.resources.embedder.Embedder)"]
    end

    subgraph "CodeEntitySpace"
        ResolveFn["resolve_entities()"]
        CandidateIndex["_CandidateIndex (FAISS-based)"]
        PairResolverProto["PairResolver (Protocol)"]
        LlmResolver["LlmPairResolver (Class)"]
        ResolvedResult["ResolvedEntities (Result Class)"]
    end

    RawEntities --> ResolveFn
    EmbedderResource --> ResolveFn
    ResolveFn --> CandidateIndex
    ResolveFn --> PairResolverProto
    PairResolverProto -.-> LlmResolver
    CandidateIndex --> ResolvedResult
    LlmResolver --> ResolvedResult
```
Sources: `[python/cocoindex/ops/entity_resolution/__init__.py:101-115]`, `[python/cocoindex/ops/entity_resolution/__init__.py:200-217]`, `[python/cocoindex/ops/entity_resolution/llm_resolver.py:56-64]`

### Key Functions and Classes

#### `resolve_entities()`
The primary entry point for the module. It orchestrates embedding generation, batch vector indexing, neighbor retrieval, and resolution callbacks.
*   **Similarity Search**: Utilizes FAISS `IndexFlatIP` for inner product (cosine similarity on normalized vectors) `[python/cocoindex/ops/entity_resolution/__init__.py:214-215]()`.
*   **Distance Threshold**: Controlled via `max_distance` (default: `0.3`) `[python/cocoindex/ops/entity_resolution/__init__.py:216-217]()`.
*   **Incremental Processing**: Distinguishes between new entities and existing canonical states via configuration parameters `[python/cocoindex/ops/entity_resolution/__init__.py:181-191]()`.

#### `ResolvedEntities`
A container wrapping the underlying `dict[str, str | None]` deduplication map, offering safe chain-walking and analysis helpers.
*   **`canonical_of(name)`**: Safely walks the canonical pointer chain to resolve the final canonical identifier. Raises `KeyError` if unknown `[python/cocoindex/ops/entity_resolution/__init__.py:135-151]()`.
*   **`canonicals()`**: Returns the set of all names currently acting as canonical representatives (values are `None`) `[python/cocoindex/ops/entity_resolution/__init__.py:152-154]()`.
*   **`groups()`**: Returns a mapping of each canonical name to the set of all names resolving to it `[python/cocoindex/ops/entity_resolution/__init__.py:156-162]()`.

#### `LlmPairResolver`
The built-in implementation of the `PairResolver` protocol. It leverages `instructor` and `litellm` to prompt an LLM for pairwise entity matching.
*   **Prompt Engineering**: Employs strict system prompts and candidate scoping to prevent LLM hallucinations `[python/cocoindex/ops/entity_resolution/llm_resolver.py:33-49]()`.
*   **Validation & Retries**: Uses `_deadline.retry_transient` to retry when the LLM returns an out-of-bounds candidate `[python/cocoindex/ops/entity_resolution/llm_resolver.py:111-138]()`.
*   **Memoization**: Decorated with `@coco.fn(memo=True, logic_tracking="self")` to cache expensive provider requests across pipeline runs `[python/cocoindex/ops/entity_resolution/llm_resolver.py:93-94]()`.

Sources: `[python/cocoindex/ops/entity_resolution/__init__.py:125-176]`, `[python/cocoindex/ops/entity_resolution/llm_resolver.py:56-143]`

### Resolution Policies

The interaction between pre-existing canonical entities and new incoming entities is governed by `ExistingCanonicalPolicy`:

| Policy | Behavior |
| :--- | :--- |
| `PINNED` | Existing canonicals are pinned as independent canonicals without resolver consultation. Two existings never merge; non-existings matching an existing are always chained under the existing `[python/cocoindex/ops/entity_resolution/__init__.py:60-63]()`. |
| `PREFERRED` | The resolver is always consulted for candidate matches; existing status acts as a tie-breaker `[python/cocoindex/ops/entity_resolution/__init__.py:65-66]()`. |

Sources: `[python/cocoindex/ops/entity_resolution/__init__.py:57-67]`

### Integration Example: Knowledge Graph

In typical CocoIndex pipelines, `resolve_entities` is wrapped inside transformation functions to deduplicate entities prior to declaring them into target storage systems.

#### System Architecture Diagram: Pipeline Integration with Target States

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SourceRecords["Source Documents"]
    end

    subgraph "CodeEntitySpace"
        TransformFn["@coco.fn resolve_step"]
        ResolveEntitiesAPI["resolve_entities()"]
        ResolverImpl["LlmPairResolver"]
    end

    subgraph "TargetStateSpace"
        SurrealTarget["surrealdb.TableTarget"]
        DeclareRow["declare_row()"]
    end

    SourceRecords --> TransformFn
    TransformFn --> ResolveEntitiesAPI
    ResolveEntitiesAPI --> ResolverImpl
    ResolveEntitiesAPI -->|"Resolved Map"| SurrealTarget
    SurrealTarget --> DeclareRow
```
Sources: `[python/cocoindex/ops/entity_resolution/__init__.py:125-132]`, `[python/cocoindex/ops/entity_resolution/llm_resolver.py:56-64]`

### Detailed Logic Flow

1.  **Preparation**: Input names are wrapped into `_EntityInfo` structures containing normalized embedding vectors and existence markers `[python/cocoindex/ops/entity_resolution/__init__.py:178-192]()`.
2.  **Indexing**: The `_CandidateIndex` manages the FAISS vector index and provides neighbor lookups `[python/cocoindex/ops/entity_resolution/__init__.py:200-217]()`.
3.  **Iterative Resolution**:
    *   For each entity, candidate search filters neighbors by distance threshold `[python/cocoindex/ops/entity_resolution/__init__.py:203-203]()`.
    *   The `PairResolver` is invoked with the entity and candidate slice `[python/cocoindex/ops/entity_resolution/__init__.py:117-121]()`.
    *   Matched decisions apply `CanonicalSide` rules (`NEW` vs. `MATCHED`) to establish relationships `[python/cocoindex/ops/entity_resolution/__init__.py:35-43]()`.
4.  **Event Emission**: Emits `ResolutionEvent` records detailing resolution outcomes, decisions, and repointing steps `[python/cocoindex/ops/entity_resolution/__init__.py:70-98]()`.

Sources: `[python/cocoindex/ops/entity_resolution/__init__.py:70-217]`

### Performance and Benchmarking

A dedicated benchmark suite under `benchmarks/entity_resolution/` evaluates search overhead, component partitioning concurrency, and resolver latencies `[benchmarks/entity_resolution/README.md:1-13]()`. It tracks metrics such as:
*   **Resolver Concurrency**: Parallel speedups achieved via independent connected-component partitioning `[benchmarks/entity_resolution/README.md:35-51]()`.
*   **LLM Provider Latency**: Execution time distribution under synthetic and OpenAI-backed profiles `[benchmarks/entity_resolution/README.md:69-102]()`.

Sources: `[benchmarks/entity_resolution/README.md:1-127]`

---

# Page: Storage Backends and Export Targets

# Storage Backends and Export Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/connectors/lancedb.mdx](docs/src/content/docs/connectors/lancedb.mdx)
- [python/cocoindex/connectors/doris/_target.py](python/cocoindex/connectors/doris/_target.py)
- [python/cocoindex/connectors/lancedb/_target.py](python/cocoindex/connectors/lancedb/_target.py)
- [python/cocoindex/connectors/localfs/_target.py](python/cocoindex/connectors/localfs/_target.py)
- [python/cocoindex/connectors/postgres/_target.py](python/cocoindex/connectors/postgres/_target.py)
- [python/cocoindex/connectors/qdrant/_target.py](python/cocoindex/connectors/qdrant/_target.py)
- [python/cocoindex/connectors/sqlite/_target.py](python/cocoindex/connectors/sqlite/_target.py)
- [python/cocoindex/connectors/surrealdb/_target.py](python/cocoindex/connectors/surrealdb/_target.py)
- [python/tests/connectors/test_doris_target_ddl_swallow.py](python/tests/connectors/test_doris_target_ddl_swallow.py)
- [python/tests/connectors/test_lancedb_target.py](python/tests/connectors/test_lancedb_target.py)
- [python/tests/connectors/test_sqlite_target.py](python/tests/connectors/test_sqlite_target.py)

</details>



This page provides an overview of CocoIndex's storage backend and export target system. In CocoIndex, target connectors persist the final outputs of data transformation pipelines into external systems. These targets are fully declarative: you define the desired state (e.g., "this row or vector point should exist in this table or collection"), and CocoIndex automatically handles incremental synchronization, including upserts, deletions, schema creation, and schema evolution.

For details on the underlying reconciliation logic and state management, see [Incremental Processing and State Management](#8).

## Core Concepts and Reconciliation Architecture

CocoIndex target connectors operate on a two-level hierarchical model:
1. **Container Level**: Manages the lifecycle of the storage container itself, such as creating or dropping a database table, Qdrant collection, or local directory path [python/cocoindex/connectors/postgres/_target.py:4-7](), [python/cocoindex/connectors/lancedb/_target.py:4-7]().
2. **Record Level**: Manages individual records, rows, points, or file entries within that container through declarative upsert and delete operations [python/cocoindex/connectors/sqlite/_target.py:4-7](), [python/cocoindex/connectors/surrealdb/_target.py:4-7]().

The engine utilizes `statediff` and `target` modules to compare the user's `desired_state` against `prev_possible_records` preserved in the state store, emitting diff actions that are executed via a `TargetActionSink`.

**Target State Reconciliation Flow**
```mermaid
graph TD
    DS["DesiredState"]
    TS["TrackingState"]
    RH["TargetHandlerReconcile"]
    Sink["TargetActionSink"]
    Ext["ExternalBackend"]

    DS -->|"Inputs"| RH
    TS -->|"PreviousRecords"| RH
    RH -->|"TargetAction"| Sink
    Sink -->|"ExecuteOps"| Ext
```
Sources: [python/cocoindex/connectorkits/statediff.py:1-18](), [python/cocoindex/connectorkits/statediff.py:149-187]()

## Vector Databases

Vector databases store high-dimensional embedding vectors alongside metadata and are essential for semantic search, Retrieval-Augmented Generation (RAG), and similarity matching. CocoIndex supports several vector storage engines with native support for schema inference, vector indexes (such as HNSW, IVF-PQ, and `vec0`), and incremental synchronization.

For comprehensive details on specific backends, configuration options, and schema declarations, see [Vector Databases](#7.1).

Sources: [python/cocoindex/connectors/postgres/_target.py:1-7](), [python/cocoindex/connectors/lancedb/_target.py:1-7](), [python/cocoindex/connectors/sqlite/_target.py:1-9](), [python/cocoindex/connectors/qdrant/_target.py:1-7]()

## Graph Databases

Graph databases model data as nodes and relationships, enabling complex path traversals, multi-hop queries, and Knowledge Graph (KG) construction. CocoIndex's graph integration abstracts graph storage operations into unified Cypher-compatible layers or native record-level upsert handlers.

For details on Neo4j, FalkorDB, and SurrealDB targets, see [Graph Databases](#7.2).

Sources: [python/cocoindex/connectors/surrealdb/_target.py:1-13]()

## Relational and Other Targets

Relational databases, streaming platforms, and file systems handle structured rows, message distribution, and filesystem exports. These connectors manage structured schemas, bulk stream ingestion, and file tree synchronization.

For details on Apache Doris, BigQuery, Snowflake, Kafka, Iggy, and LocalFS targets, see [Relational and Other Targets](#7.3).

Sources: [python/cocoindex/connectors/doris/_target.py:1-19](), [python/cocoindex/connectors/localfs/_target.py:1-20]()

## System-Code Entity Bridge

The following diagrams bridge natural language concepts to concrete code entities within the CocoIndex codebase, detailing how container and record handlers are organized.

**Relational Target Code Hierarchy**
```mermaid
classDiagram
    class TargetHandler {
        +reconcile()
    }
    class _TableHandler {
        -ManagedConnection conn
        -TableSchema schema
        +reconcile()
    }
    class _RowHandler {
        -ManagedConnection conn
        -TableSchema schema
        +reconcile()
    }
    class TableSchema {
        +dict columns
        +list primary_key
        +from_class(cls)
    }

    TargetHandler <|-- _TableHandler : ContainerLevel
    _TableHandler ..> _RowHandler : CreatesChild
    TargetHandler <|-- _RowHandler : RecordLevel
    _RowHandler --> TableSchema : ValidatesTypes
```
Sources: [python/cocoindex/connectors/postgres/_target.py:1186-1215](), [python/cocoindex/connectors/sqlite/_target.py:1023-1052]()

**Qdrant Vector Target Architecture**
```mermaid
classDiagram
    class CollectionSchema {
        +QdrantVectorDef vectors
        +create(vectors)
    }
    class QdrantVectorDef {
        +VectorSchemaProvider schema
        +distance: Literal
    }
    class _CollectionHandler {
        -QdrantClient client
        +reconcile()
    }
    class _PointHandler {
        -QdrantClient client
        +reconcile()
    }

    _CollectionHandler ..> _PointHandler : ChildTarget
    _CollectionHandler --> CollectionSchema : DefinesSchema
    CollectionSchema --> QdrantVectorDef : ConfiguresVectors
```
Sources: [python/cocoindex/connectors/qdrant/_target.py:137-162](), [python/cocoindex/connectors/qdrant/_target.py:179-208]()

---

# Page: Vector Databases

# Vector Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/connectors/lancedb.mdx](docs/src/content/docs/connectors/lancedb.mdx)
- [docs/src/content/docs/connectors/qdrant.mdx](docs/src/content/docs/connectors/qdrant.mdx)
- [docs/src/content/docs/connectors/turbopuffer.mdx](docs/src/content/docs/connectors/turbopuffer.mdx)
- [docs/src/content/docs/connectors/valkey.mdx](docs/src/content/docs/connectors/valkey.mdx)
- [examples/face_recognition/.env.example](examples/face_recognition/.env.example)
- [examples/face_recognition/.gitignore](examples/face_recognition/.gitignore)
- [examples/face_recognition/README.md](examples/face_recognition/README.md)
- [examples/face_recognition/images/Carter_welcomes_Reagan.jpg](examples/face_recognition/images/Carter_welcomes_Reagan.jpg)
- [examples/face_recognition/images/Solvay_conference_1927.jpg](examples/face_recognition/images/Solvay_conference_1927.jpg)
- [examples/face_recognition/images/Steve_Jobs_and_Bill_Gates_(522695099).jpg](examples/face_recognition/images/Steve_Jobs_and_Bill_Gates_(522695099).jpg)
- [examples/face_recognition/images/einplanck3.jpg](examples/face_recognition/images/einplanck3.jpg)
- [examples/face_recognition/main.py](examples/face_recognition/main.py)
- [examples/text_embedding_turbopuffer/.env.example](examples/text_embedding_turbopuffer/.env.example)
- [examples/text_embedding_turbopuffer/.gitignore](examples/text_embedding_turbopuffer/.gitignore)
- [examples/text_embedding_turbopuffer/README.md](examples/text_embedding_turbopuffer/README.md)
- [examples/text_embedding_turbopuffer/main.py](examples/text_embedding_turbopuffer/main.py)
- [examples/text_embedding_turbopuffer/markdown_files/rfc8259.md](examples/text_embedding_turbopuffer/markdown_files/rfc8259.md)
- [examples/text_embedding_turbopuffer/pyproject.toml](examples/text_embedding_turbopuffer/pyproject.toml)
- [python/cocoindex/connectors/doris/_target.py](python/cocoindex/connectors/doris/_target.py)
- [python/cocoindex/connectors/lancedb/_target.py](python/cocoindex/connectors/lancedb/_target.py)
- [python/cocoindex/connectors/localfs/_target.py](python/cocoindex/connectors/localfs/_target.py)
- [python/cocoindex/connectors/postgres/_target.py](python/cocoindex/connectors/postgres/_target.py)
- [python/cocoindex/connectors/qdrant/_target.py](python/cocoindex/connectors/qdrant/_target.py)
- [python/cocoindex/connectors/sqlite/_target.py](python/cocoindex/connectors/sqlite/_target.py)
- [python/cocoindex/connectors/surrealdb/_target.py](python/cocoindex/connectors/surrealdb/_target.py)
- [python/cocoindex/connectors/turbopuffer/__init__.py](python/cocoindex/connectors/turbopuffer/__init__.py)
- [python/cocoindex/connectors/valkey/__init__.py](python/cocoindex/connectors/valkey/__init__.py)
- [python/cocoindex/connectors/valkey/_target.py](python/cocoindex/connectors/valkey/_target.py)
- [python/tests/connectors/test_doris_target_ddl_swallow.py](python/tests/connectors/test_doris_target_ddl_swallow.py)
- [python/tests/connectors/test_lancedb_target.py](python/tests/connectors/test_lancedb_target.py)
- [python/tests/connectors/test_qdrant_target.py](python/tests/connectors/test_qdrant_target.py)
- [python/tests/connectors/test_sqlite_target.py](python/tests/connectors/test_sqlite_target.py)
- [python/tests/connectors/test_turbopuffer_target.py](python/tests/connectors/test_turbopuffer_target.py)
- [python/tests/connectors/test_valkey_target.py](python/tests/connectors/test_valkey_target.py)

</details>



## Purpose and Scope

CocoIndex provides a declarative target state system for synchronizing data transformations into various vector databases. Unlike traditional ETL tools that perform one-way pushes, CocoIndex's vector connectors implement a two-level reconciliation pattern:
1. **Container Level**: Manages structural entities like Tables (Postgres, LanceDB, SQLite) or Collections (Qdrant, Valkey).
2. **Record Level**: Manages individual rows or points, performing minimal upserts and deletes based on state changes detected in the source data. 

[python/cocoindex/connectors/postgres/_target.py:4-7](), [python/cocoindex/connectors/qdrant/_target.py:4-7](), [python/cocoindex/connectors/valkey/_target.py:1-2]()

Sources: [python/cocoindex/connectors/postgres/_target.py:4-7](), [python/cocoindex/connectors/qdrant/_target.py:4-7](), [python/cocoindex/connectors/valkey/_target.py:1-2]()

---

## Postgres (pgvector)

The Postgres target uses `asyncpg` to manage relational tables equipped with `pgvector` capabilities. It supports both standard `vector` and the `halfvec` (FP16) type for memory efficiency.

### Data Flow and Schema Mapping
CocoIndex automatically maps Python types to Postgres types. For complex types (dicts, lists), it defaults to `jsonb`.

| Python Type | Postgres Type | Encoder |
| :--- | :--- | :--- |
| `bool` | `boolean` | Native |
| `int` | `bigint` | Native |
| `float` | `double precision` | Native |
| `np.ndarray` | `vector(N)` or `halfvec(N)` | `_vector_encoder` |
| `dict` / `list` | `jsonb` | `_json_encoder` |
| `uuid.UUID` | `uuid` | Native |

### Vector Indexing
Postgres targets support `ivfflat` and `hnsw` indexes. These are declared via the `TableSchema` and applied during the table reconciliation phase.

**Diagram: Postgres Target Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRow[""User Dataclass Row""]
        TableSchema[""Table Schema Definition""]
        PostgresTarget[""Postgres Target Update""]
    end

    subgraph "CodeEntitySpace"
        ClassRow["""@dataclass MyRow""]
        SchemaFn[""TableSchema.from_class()""]
        TargetFn[""declare_table_target()""]
        TableHandler["""_TableHandler""]
        RowHandler["""_RowHandler""]
        TypeMapping["""_get_type_mapping()""]
    end

    subgraph "DatabaseSpace"
        PGTable["""pg_catalog.pg_class (Table)""]
        PGIndex["""pgvector HNSW/IVFFlat Index""]
    end

    UserRow --> ClassRow
    TableSchema --> SchemaFn
    PostgresTarget --> TargetFn
    ClassRow --> SchemaFn
    SchemaFn --> TargetFn
    TargetFn --> TableHandler
    TableHandler --> TypeMapping
    TableHandler --> RowHandler
    RowHandler --> PGTable
    TableHandler --> PGIndex
```
Sources: [python/cocoindex/connectors/postgres/_target.py:101-126](), [python/cocoindex/connectors/postgres/_target.py:174-210]()

---

## Qdrant

The Qdrant connector manages `PointStruct` entities within named collections. It supports named vectors, sparse vectors, and multi-vector configurations (e.g., ColPali).

### Configuration Classes
- **`QdrantVectorDef`**: Defines distance metrics (`cosine`, `dot`, `euclid`) and multi-vector comparators (`max_sim`). 
- **`QdrantSparseVectorDef`**: Configures sparse vectors with optional `idf` modifiers. 
- **`CollectionSchema`**: Aggregates multiple `QdrantVectorDef` instances, allowing a single point to have multiple named embeddings. 

### Point Reconciliation
The `_PointHandler` processes `PointStruct` updates. It batches upserts and deletes to optimize network I/O with the Qdrant server.

Sources: [python/cocoindex/connectors/qdrant/_target.py:53-84](), [python/cocoindex/connectors/qdrant/_target.py:138-164]()

---

## LanceDB

LanceDB provides a serverless/embedded vector store using the Lance columnar format. It integrates with `pyarrow` for high-performance schema definition.

### Key Implementation Details
- **`LanceAsyncConnection`**: Establishes an asynchronous connection to the LanceDB URI. 
- **`TableTarget`**: Represents the declarative state of a LanceDB table, supporting `declare_row`, `declare_vector_index`, and `declare_fts_index`. 
- **Type Mapping**: Maps `np.ndarray` to `pa.list_(pa_elem, list_size=N)` to ensure fixed-size vector columns required for indexing. 

### Maintenance and Optimization
CocoIndex automatically triggers LanceDB optimization when internal maintenance thresholds (e.g., `_MAX_SMALL_FRAGMENTS`, `_MAX_DELETION_FILES`, `_MAX_UNINDEXED_ROWS`) are crossed.

Sources: [python/cocoindex/connectors/lancedb/_target.py:31-41](), [python/cocoindex/connectors/lancedb/_target.py:64-73](), [python/cocoindex/connectors/lancedb/_target.py:176-192]()

---

## SQLite (sqlite-vec)

SQLite support is extended with the `sqlite-vec` extension, enabling vector search via virtual tables.

### Virtual Tables and vec0
For high-performance KNN search, CocoIndex uses `vec0` virtual tables.
- **`Vec0TableDef`**: Configures partition keys and auxiliary columns (prefixed with `+` in DDL). 
- **`ManagedConnection`**: Implements a thread-safe `RWLock` to handle concurrent reads while ensuring exclusive write access during transactions. 

**Diagram: SQLite Vector Data Flow & Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        InputDict[""Row Dictionary Data""]
        RecordDecl[""Row Declaration""]
    end

    subgraph "CodeEntitySpace"
        DeclRow["""declare_row()""]
        ManagedConn["""ManagedConnection""]
        ReadWriteLock["""RWLock.write()""]
        RowHandler["""_RowHandler""]
        VecDef["""Vec0TableDef""]
    end

    subgraph "DatabaseSpace"
        VirtTable["""vec0 Virtual Table""]
        SqliteVecExt["""sqlite-vec extension""]
    end

    InputDict --> RecordDecl
    RecordDecl --> DeclRow
    DeclRow --> RowHandler
    RowHandler --> ManagedConn
    ManagedConn --> ReadWriteLock
    ReadWriteLock --> VecDef
    VecDef --> VirtTable
    VirtTable --> SqliteVecExt
```
Sources: [python/cocoindex/connectors/sqlite/_target.py:68-82](), [python/cocoindex/connectors/sqlite/_target.py:122-144]()

---

## Valkey (Glide & Search)

The Valkey connector utilizes `valkey-glide` to manage search indices and document upserts/deletes via Valkey's RediSearch module (`FT.CREATE`, `FT.SEARCH`).

### Configuration Classes
- **`VectorDef`**: Specifies the vector schema provider, distance metric (`cosine`, `l2`, `ip`), and algorithm (`hnsw` or `flat`).
- **`FieldDef`**: Configures indexed payload fields (`text`, `tag`, `numeric`) for filtering and range queries.
- **`IndexSchema`**: Aggregates the `VectorDef` and `FieldDef` definitions to build the complete index specification.
- **`Document`**: Represents an individual record containing an ID, a vector (list or numpy array), and an optional payload dictionary.

Sources: [python/cocoindex/connectors/valkey/_target.py:66-193]()

---

## Turbopuffer and Zvec

### Turbopuffer
Turbopuffer is a serverless vector database storing data in cloud object storage. CocoIndex provides a `TurbopufferCollectionTarget` to manage collections, namespaces, and document upserts/deletes declaratively.

### Zvec
Zvec provides specialized low-overhead vector storage. Like other target connectors, it follows the `TargetHandler` protocol to reconcile vector state transitions incrementally.

Sources: [python/cocoindex/connectors/turbopuffer/__init__.py:1-4]()

---

## Common Reconciliation Logic

All vector connectors rely on `statediff.py` to calculate the delta between the "desired" state (produced by the transformation pipeline) and the "previous" state (stored in CocoIndex's internal LMDB state store).

### The `diff()` Function
The `diff()` function determines the specific action needed:
- **`insert`**: No previous record exists.
- **`replace`**: Previous record exists but the fingerprint (content) has changed.
- **`upsert`**: Content matches but the record might be missing from the target due to an interrupted previous run.
- **`delete`**: The source record no longer exists.

Sources: [python/cocoindex/connectorkits/statediff.py:85-96](), [python/cocoindex/connectorkits/statediff.py:149-187]()

---

# Page: Graph Databases

# Graph Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/common_resources/live_map.mdx](docs/src/content/docs/common_resources/live_map.mdx)
- [docs/src/content/docs/connectors/falkordb.mdx](docs/src/content/docs/connectors/falkordb.mdx)
- [docs/src/content/docs/connectors/neo4j.mdx](docs/src/content/docs/connectors/neo4j.mdx)
- [docs/src/content/docs/connectors/surrealdb.mdx](docs/src/content/docs/connectors/surrealdb.mdx)
- [docs/src/content/docs/programming_guide/live_mode.mdx](docs/src/content/docs/programming_guide/live_mode.mdx)
- [docs/src/content/docs/programming_guide/target_state.mdx](docs/src/content/docs/programming_guide/target_state.mdx)
- [python/cocoindex/connectors/bigquery/_target.py](python/cocoindex/connectors/bigquery/_target.py)
- [python/cocoindex/connectors/falkordb/_cypher.py](python/cocoindex/connectors/falkordb/_cypher.py)
- [python/cocoindex/connectors/falkordb/_target.py](python/cocoindex/connectors/falkordb/_target.py)
- [python/cocoindex/connectors/neo4j/_cypher.py](python/cocoindex/connectors/neo4j/_cypher.py)
- [python/cocoindex/connectors/neo4j/_target.py](python/cocoindex/connectors/neo4j/_target.py)
- [python/cocoindex/connectors/snowflake/_target.py](python/cocoindex/connectors/snowflake/_target.py)
- [python/cocoindex/resources/live_map.py](python/cocoindex/resources/live_map.py)
- [python/tests/connectors/test_falkordb_target.py](python/tests/connectors/test_falkordb_target.py)
- [python/tests/connectors/test_neo4j_target.py](python/tests/connectors/test_neo4j_target.py)
- [python/tests/connectors/test_surrealdb_target.py](python/tests/connectors/test_surrealdb_target.py)
- [python/tests/resources/test_live_map.py](python/tests/resources/test_live_map.py)
- [rust/sdk/cocoindex/src/connectors/falkordb.rs](rust/sdk/cocoindex/src/connectors/falkordb.rs)
- [rust/sdk/cocoindex/src/connectors/neo4j.rs](rust/sdk/cocoindex/src/connectors/neo4j.rs)
- [rust/sdk/cocoindex/src/cypher_graph.rs](rust/sdk/cocoindex/src/cypher_graph.rs)

</details>



CocoIndex supports exporting data to graph databases, specifically **Neo4j**, **FalkorDB**, and **SurrealDB**. These targets enable the representation of data as property graphs, where entities are modeled as **Nodes** and their connections as **Relationships** or **Edges**. This model is particularly suited for knowledge graphs, entity resolution, and complex connected-data analysis.

## Overview

Graph targets in CocoIndex are managed through the declarative target-state reconciliation engine. Users declare the desired state of nodes and edges using connector APIs, and the engine handles underlying `INSERT`, `UPDATE`, and `DELETE` operations to synchronize the external database with processing component outputs.

| Database | Driver/Protocol | Key Features |
|----------|-----------------|--------------|
| **Neo4j** | Python `neo4j` AsyncDriver / Rust `neo4rs` | Industry standard, Cypher support, bolt transactions, vector indexes (`CREATE VECTOR INDEX`). [python/cocoindex/connectors/neo4j/_target.py:16-18](), [docs/src/content/docs/connectors/neo4j.mdx:11-12]() |
| **FalkorDB** | Python `falkordb.asyncio` / Redis | Redis-backed, low-latency, Cypher-compatible, `FalkorType` metadata annotations. [python/cocoindex/connectors/falkordb/_target.py:95-125](), [python/cocoindex/connectors/falkordb/_target.py:193-207]() |
| **SurrealDB** | WebSocket / SurrealRPC (`AsyncSurreal`) | Multi-model, normal tables and graph-edge relation tables, typed values, `declare_fields`. [docs/src/content/docs/connectors/surrealdb.mdx:9-12](), [docs/src/content/docs/connectors/surrealdb.mdx:110-120]() |

Sources: [python/cocoindex/connectors/neo4j/_target.py:16-18](), [python/cocoindex/connectors/falkordb/_target.py:95-125](), [docs/src/content/docs/connectors/surrealdb.mdx:9-12]()

## Shared Cypher Graph Layer

Both Neo4j and FalkorDB share underlying Cypher query mechanics and abstract graph operations through traits and helper modules. In the native Rust SDK, `CypherExecutor` defines the execution contract for Cypher dialects.

```rust
pub(crate) trait CypherExecutor: Clone + Send + Sync + 'static {
    fn dialect(&self) -> &'static str;
    async fn execute(&self, cypher: &str) -> Result<()>;
    async fn execute_with_params(&self, cypher: &str, params: &CypherParams) -> Result<()>;
    async fn create_vector_index(&self, label: &str, field: &str, dimension: u32, metric: VectorMetric) -> Result<()>;
    async fn create_node_index(&self, label: &str, fields: &[String]) -> Result<()>;
}
```

The dialect matcher routes vector index DDL appropriately, emitting Neo4j-specific option structures or FalkorDB specifications depending on `self.dialect()`.

Sources: [rust/sdk/cocoindex/src/cypher_graph.rs:26-83]()

## Neo4j Connector

The Neo4j connector utilizes a two-level state system:
1. **Table Level**: Creates and drops Cypher indexes and uniqueness constraints for node labels and relationship types (`CREATE CONSTRAINT`, `CREATE VECTOR INDEX`).
2. **Record Level**: Upserts and deletes nodes via Cypher `MERGE` and edges via triple-MERGE (`(source)-[r]->(target)`).

### Connection Setup and Multitenancy
Connections are managed via `ConnectionFactory`, which creates an authenticated, connection-pooled async driver per event loop.

```python
factory = neo4j.ConnectionFactory(
    uri="bolt://localhost:7687",
    auth=("neo4j", "cocoindex"),
    database="neo4j",
)
```

Multitenancy is achieved by configuring distinct databases on the same Neo4j cluster using separate `ConnectionFactory` and `ContextKey` bindings.

Sources: [python/cocoindex/connectors/neo4j/_target.py:13-172](), [docs/src/content/docs/connectors/neo4j.mdx:44-54]()

### Data Flow: Text to Neo4j Property Graph

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Doc[""Alice attended the meeting""]
    end

    subgraph "CodeEntitySpace"
        FN["@coco.fn(memo=True)"]
        Extract["extract_meeting()"]
        Person["class Person(name='Alice')"]
        Meeting["class Meeting(id=101)"]
        Rel["class AttendedRel(is_organizer=False)"]
    end

    subgraph "Neo4jTargetSpace"
        N1["(:Person {name: 'Alice'})"]
        N2["(:Meeting {id: 101})"]
        E1["[:ATTENDED {is_organizer: false}]"]
    end

    Doc --> FN
    FN --> Extract
    Extract --> Person
    Extract --> Meeting
    Extract --> Rel
    Person -- "declare_record()" --> N1
    Meeting -- "declare_record()" --> N2
    Rel -- "declare_relation()" --> E1
```

Sources: [python/cocoindex/connectors/neo4j/_target.py:11-12](), [docs/src/content/docs/connectors/neo4j.mdx:115-165]()

## FalkorDB Connector

FalkorDB is a Redis-backed graph module exposing a Cypher interface. 

### Connection and Type Customization
The FalkorDB connector provides `ConnectionFactory` to maintain connection-pooled async clients per event loop, selecting the target graph via `client.select_graph(self._graph)`.

```python
factory = falkordb.ConnectionFactory(
    uri="falkor://localhost:6379",
    graph="knowledge_graph",
)
```

The `FalkorType` NamedTuple allows metadata annotations to override default Python-to-FalkorDB type mappings without enforcing strict type DDL at write time.

```python
class FalkorType(NamedTuple):
    falkor_type: str
    encoder: ValueEncoder | None = None
```

Sources: [python/cocoindex/connectors/falkordb/_target.py:95-207]()

### Entity Resolution and Graph Writing Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawText[""Entity Mentions and Conversations""]
    end

    subgraph "CodeEntitySpace"
        Resolver["resolve_entities()"]
        CanonicalSide["CanonicalSide"]
        FalkorRecord["_RelationRowValue"]
    end

    subgraph "FalkorDBTargetSpace"
        NodeUpsert["MERGE (n:`Entity` {value: $key_0})"]
        EdgeUpsert["MERGE (s)-[r:`RESOLVES_TO`]->(t)"]
    end

    RawText --> Resolver
    Resolver --> CanonicalSide
    CanonicalSide --> FalkorRecord
    FalkorRecord -- "acquire()" --> NodeUpsert
    FalkorRecord -- "query()" --> EdgeUpsert
```

Sources: [python/cocoindex/connectors/falkordb/_target.py:134-182]()

## SurrealDB Connector

SurrealDB implements data models with normal tables and graph-edge **Relation Tables**. 

### Declaring Targets and Records
SurrealDB target APIs handle record IDs, partial field updates, and relation mapping:

- `declare_table_target()`: Configures normal table targets (SCHEMAFULL or SCHEMALESS).
- `declare_relation_target()`: Configures relation table targets linking source and target `TableTarget` instances.
- `declare_fields()`: Updates specific fields contributed by an owner group without overwriting unrelated attributes (`UPDATE $id MERGE {fields}`).
- `declare_relation()`: Upserts graph edges with auto-derived or explicit record IDs.

```python
table = await surrealdb.mount_table_target(
    SURREAL_DB,
    table_name="doc_embeddings",
    table_schema=await surrealdb.TableSchema.from_class(DocEmbedding, primary_key=["id"]),
)
table.declare_record(row=DocEmbedding(...))
```

Sources: [docs/src/content/docs/connectors/surrealdb.mdx:73-162]()

## Comparison of Graph Targets

| Feature | Neo4j | FalkorDB | SurrealDB |
|---------|-------|----------|-----------|
| **Storage Backend** | Native Graph Storage | Redis Module | Multi-engine (KV / RocksDB) |
| **Primary Query Language** | Cypher | Cypher | SurrealQL |
| **Relationship Model** | Native Edges (`-[r]->`) | Native Edges (`-[r]->`) | Relation Tables (`RELATE`) |
| **Vector Support** | `CREATE VECTOR INDEX` (5.18+) | `CREATE VECTOR INDEX` | HNSW Vector Indexes |
| **Transactions** | Bolt ACID Transactions | Atomic Commands | Bounded Chunk Transactions |

Sources: [python/cocoindex/connectors/neo4j/_target.py:16-18](), [python/cocoindex/connectors/falkordb/_target.py:134-143](), [docs/src/content/docs/connectors/surrealdb.mdx:56-58]()

---

# Page: Relational and Other Targets

# Relational and Other Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/common_resources/data_types.mdx](docs/src/content/docs/common_resources/data_types.mdx)
- [docs/src/content/docs/connectors/falkordb.mdx](docs/src/content/docs/connectors/falkordb.mdx)
- [docs/src/content/docs/connectors/lancedb.mdx](docs/src/content/docs/connectors/lancedb.mdx)
- [docs/src/content/docs/connectors/neo4j.mdx](docs/src/content/docs/connectors/neo4j.mdx)
- [examples/pdf_to_markdown/.gitignore](examples/pdf_to_markdown/.gitignore)
- [examples/pdf_to_markdown/main.py](examples/pdf_to_markdown/main.py)
- [examples/pdf_to_markdown/pdf_files/1706.03762v7.pdf](examples/pdf_to_markdown/pdf_files/1706.03762v7.pdf)
- [python/cocoindex/connectorkits/statediff.py](python/cocoindex/connectorkits/statediff.py)
- [python/cocoindex/connectors/bigquery/_target.py](python/cocoindex/connectors/bigquery/_target.py)
- [python/cocoindex/connectors/doris/_target.py](python/cocoindex/connectors/doris/_target.py)
- [python/cocoindex/connectors/falkordb/_target.py](python/cocoindex/connectors/falkordb/_target.py)
- [python/cocoindex/connectors/iggy/__init__.py](python/cocoindex/connectors/iggy/__init__.py)
- [python/cocoindex/connectors/iggy/_target.py](python/cocoindex/connectors/iggy/_target.py)
- [python/cocoindex/connectors/kafka/_target.py](python/cocoindex/connectors/kafka/_target.py)
- [python/cocoindex/connectors/lancedb/_target.py](python/cocoindex/connectors/lancedb/_target.py)
- [python/cocoindex/connectors/localfs/_target.py](python/cocoindex/connectors/localfs/_target.py)
- [python/cocoindex/connectors/neo4j/_target.py](python/cocoindex/connectors/neo4j/_target.py)
- [python/cocoindex/connectors/postgres/_target.py](python/cocoindex/connectors/postgres/_target.py)
- [python/cocoindex/connectors/qdrant/_target.py](python/cocoindex/connectors/qdrant/_target.py)
- [python/cocoindex/connectors/snowflake/_target.py](python/cocoindex/connectors/snowflake/_target.py)
- [python/cocoindex/connectors/sqlite/_target.py](python/cocoindex/connectors/sqlite/_target.py)
- [python/cocoindex/connectors/surrealdb/_target.py](python/cocoindex/connectors/surrealdb/_target.py)
- [python/cocoindex/connectors/turbopuffer/_target.py](python/cocoindex/connectors/turbopuffer/_target.py)
- [python/cocoindex/resources/file.py](python/cocoindex/resources/file.py)
- [python/tests/common/iggy_stub.py](python/tests/common/iggy_stub.py)
- [python/tests/common/kafka_stub.py](python/tests/common/kafka_stub.py)
- [python/tests/connectors/test_doris_target_ddl_swallow.py](python/tests/connectors/test_doris_target_ddl_swallow.py)
- [python/tests/connectors/test_falkordb_target.py](python/tests/connectors/test_falkordb_target.py)
- [python/tests/connectors/test_iggy_source.py](python/tests/connectors/test_iggy_source.py)
- [python/tests/connectors/test_iggy_target.py](python/tests/connectors/test_iggy_target.py)
- [python/tests/connectors/test_kafka_source.py](python/tests/connectors/test_kafka_source.py)
- [python/tests/connectors/test_kafka_target.py](python/tests/connectors/test_kafka_target.py)
- [python/tests/connectors/test_lancedb_target.py](python/tests/connectors/test_lancedb_target.py)
- [python/tests/connectors/test_neo4j_target.py](python/tests/connectors/test_neo4j_target.py)
- [python/tests/connectors/test_sqlite_target.py](python/tests/connectors/test_sqlite_target.py)
- [rust/ops_text/src/pattern_matcher.rs](rust/ops_text/src/pattern_matcher.rs)
- [rust/py/src/deadline.rs](rust/py/src/deadline.rs)
- [rust/py/src/fingerprint.rs](rust/py/src/fingerprint.rs)
- [rust/py/src/ops.rs](rust/py/src/ops.rs)
- [rust/py/src/stable_path.rs](rust/py/src/stable_path.rs)
- [rust/py/src/value.rs](rust/py/src/value.rs)
- [rust/sdk/cocoindex/src/cypher_graph.rs](rust/sdk/cocoindex/src/cypher_graph.rs)

</details>



This page documents target connectors for Apache Doris, BigQuery, Snowflake, Kafka, Iggy, and the Local File System. These connectors allow CocoIndex to export processed data into relational OLAP databases, cloud data warehouses, streaming message queues, and local directory structures while maintaining incremental synchronization.

---

## Apache Doris Target

Apache Doris is a real-time analytical (OLAP) database. CocoIndex supports Doris as a target through high-speed **Stream Load** for data ingestion and supports advanced indexing including HNSW/IVF vector indexes and inverted indexes.

### Data Flow and Implementation

The Doris target implementation follows a two-level `TargetHandler` pattern:
1.  **`_TableHandler`**: Manages DDL operations such as `CREATE`, `ALTER`, and `DROP TABLE`, as well as index management [python/cocoindex/connectors/doris/_target.py:4-6]().
2.  **`_RowHandler`**: Manages DML operations, utilizing Doris **Stream Load** (HTTP PUT) for bulk upserts and SQL `DELETE` for removals [python/cocoindex/connectors/doris/_target.py:7-13]().

It leverages `pymysql` for synchronous DDL operations and `aiohttp` for the asynchronous Stream Load API [python/cocoindex/connectors/doris/_target.py:18-19]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        PC["ProcessingComponent"]
        RowH["_RowHandler"]
        TableH["_TableHandler"]
        SLClient["_with_retry / aiohttp Client"]
        MySQLClient["pymysql Connection"]
    end

    subgraph "Apache Doris Cluster"
        FE["Doris Frontend FE"]
        BE["Doris Backend BE"]
    end

    PC -- "declare_row()" --> RowH
    RowH -- "HTTP PUT /api/{db}/{table}/_stream_load" --> SLClient
    SLClient -- "Stream Payload" --> BE
    TableH -- "SQL DDL" --> MySQLClient
    MySQLClient -- "TCP/3306" --> FE
```
Sources: [python/cocoindex/connectors/doris/_target.py:1-19](), [python/cocoindex/connectors/doris/_target.py:89-114]()

### Table Schema and Indexing

CocoIndex maps Python classes to Doris tables using `TableSchema.from_class()`.
- **Vector Indexes**: Supports `HNSW` and `IVF` algorithms with `L2` or `Inner Product` metrics [python/cocoindex/connectors/doris/_target.py:8-10]().
- **Inverted Indexes**: Configurable for full-text search [python/cocoindex/connectors/doris/_target.py:10-10]().
- **Data Model**: Uses the `DUPLICATE KEY` model, which is a requirement for Doris vector indexes [python/cocoindex/connectors/doris/_target.py:17-17]().

Sources: [python/cocoindex/connectors/doris/_target.py:1-19]()

---

## BigQuery and Snowflake Targets

CocoIndex provides dedicated connectors for cloud data warehouses, enabling seamless export of structured data.

-   **BigQuery**: Supports exporting records to Google BigQuery tables. The implementation handles schema mapping from Python types to BigQuery standard SQL types [python/cocoindex/connectors/bigquery/_target.py:1-20]().
-   **Snowflake**: Provides a target for Snowflake tables, allowing CocoIndex pipelines to feed enterprise data warehouses [python/cocoindex/connectors/snowflake/_target.py:1-20]().

Typical usage involves providing credentials via a `ContextKey` and declaring the table target within a processing component [python/cocoindex/connectors/bigquery/_target.py:21-50](), [python/cocoindex/connectors/snowflake/_target.py:21-50]().

Sources: [python/cocoindex/connectors/bigquery/_target.py:1-50](), [python/cocoindex/connectors/snowflake/_target.py:1-50]()

---

## Kafka and Iggy Streaming Targets

Streaming targets allow CocoIndex to act as a producer, emitting processed states as messages to message brokers and streaming logs such as Apache Kafka and Iggy.

### Kafka Target Implementation

The Kafka connector uses `confluent_kafka.aio.AIOProducer` for asynchronous message delivery [python/cocoindex/connectors/kafka/_target.py:20-30]().

-   **`_TopicHandler`**: A container target that manages the topic lifecycle and produces `_MessageHandler` instances for individual keys [python/cocoindex/connectors/kafka/_target.py:145-173]().
-   **`_MessageHandler`**: Handles individual record reconciliation. It compares the fingerprint of the current state with the `tracking_record` stored in LMDB to decide if a `produce()` call is necessary [python/cocoindex/connectors/kafka/_target.py:61-139]().
-   **Tombstones**: When a record is deleted in CocoIndex, it can produce a tombstone (null value) to the Kafka topic [python/cocoindex/connectors/kafka/_target.py:115-122]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        APP["App.update()"]
        TH["_TopicHandler"]
        MH["_MessageHandler"]
        KP["AIOProducer"]
    end

    subgraph "Kafka Cluster"
        TOPIC["Kafka Topic"]
    end

    APP --> TH
    TH -- "reconcile()" --> MH
    MH -- "produce(key, value)" --> KP
    KP -- "ProduceRequest" --> TOPIC
```
Sources: [python/cocoindex/connectors/kafka/_target.py:61-173](), [python/tests/connectors/test_kafka_target.py:157-182]()

### Iggy Target Implementation

Similarly, the Iggy target connector provides integration with Iggy, an efficient streaming message broker, bridging processing components to Iggy message streams via asynchronous client handles [python/cocoindex/connectors/iggy/_target.py:1-50]().

Sources: [python/cocoindex/connectors/iggy/_target.py:1-50]()

---

## Local File System (LocalFS)

The LocalFS target provides a declarative way to manage files and directories on the local disk.

### Core Components

-   **`_EntryHandler`**: A `TargetHandler` that manages both files and directories [python/cocoindex/connectors/localfs/_target.py:180-182]().
-   **`declare_file`**: Declares a single file at a specific path. CocoIndex ensures the content on disk matches the provided bytes, performing a write only if the fingerprint changes [python/cocoindex/connectors/localfs/_target.py:153-166]().
-   **`declare_dir_target`**: Declares a directory. This returns a target that allows further nesting of files or subdirectories via `declare_file` or `declare_dir` [python/cocoindex/connectors/localfs/_target.py:145-151]().

### Action Execution

When reconciliation determines a change is needed, it emits an `_EntryAction` [python/cocoindex/connectors/localfs/_target.py:31-41](). The `_execute_entry_action` function then performs the physical I/O:
-   **File Write**: Uses `path.write_bytes(content)` [python/cocoindex/connectors/localfs/_target.py:79-79]().
-   **Directory Creation**: Uses `path.mkdir()` [python/cocoindex/connectors/localfs/_target.py:84-87]().
-   **Deletion**: Uses `path.unlink()` for files or `shutil.rmtree()` for directories [python/cocoindex/connectors/localfs/_target.py:68-72]().

Sources: [python/cocoindex/connectors/localfs/_target.py:58-88](), [python/cocoindex/connectors/localfs/_target.py:117-166]()

---

## Summary of Target Capabilities

| Feature | Apache Doris | Kafka / Iggy | LocalFS | BigQuery / Snowflake |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Backend** | OLAP Database | Message Queue | File System | Cloud Data Warehouse |
| **Ingestion Method** | Stream Load (HTTP) | Producer API | OS File I/O | API / Load Job |
| **Change Detection** | Fingerprint-based | Fingerprint-based | Content Hash | Fingerprint-based |
| **Deletions** | SQL DELETE | Tombstones | File Unlink | SQL DELETE |
| **Vector Support** | HNSW / IVF | N/A | N/A | N/A |

Sources: [python/cocoindex/connectors/doris/_target.py:4-13](), [python/cocoindex/connectors/kafka/_target.py:115-122](), [python/cocoindex/connectors/localfs/_target.py:66-73]()

---

# Page: Incremental Processing and State Management

# Incremental Processing and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/core/test_component_target_states.py](python/tests/core/test_component_target_states.py)
- [python/tests/core/test_provider_generation.py](python/tests/core/test_provider_generation.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/environment.rs](rust/core/src/engine/environment.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/id_sequencer.rs](rust/core/src/engine/id_sequencer.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/inspect/db_inspect.rs](rust/core/src/inspect/db_inspect.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/core/src/state_store/app_store.rs](rust/core/src/state_store/app_store.rs)
- [rust/core/src/state_store/mod.rs](rust/core/src/state_store/mod.rs)
- [rust/core/src/state_store/storage.rs](rust/core/src/state_store/storage.rs)
- [rust/core/src/state_store/submit_session.rs](rust/core/src/state_store/submit_session.rs)
- [rust/core/src/state_store/txn.rs](rust/core/src/state_store/txn.rs)
- [rust/core/tests/target_owner_cleanup.rs](rust/core/tests/target_owner_cleanup.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/environment.rs](rust/py/src/environment.rs)

</details>



CocoIndex maintains persistent state in embedded **LMDB** storage to support incremental updates, data lineage tracking, and target state reconciliation. By caching intermediate results and tracking dependencies through stable identifiers, the engine reprocesses only modified data and affected computation subtrees.

This is a parent page providing a high-level overview. For detailed information on progress monitoring, see [UpdateHandle and Progress Monitoring](#8.1). For resource initialization and teardown, see [Setup, Drop, and Resource Lifecycle](#8.2).

---

## Internal State Database (LMDB)

The Rust core manages an embedded database via `Storage` [rust/state_store/storage.rs:116-118]() and `AppStore` [rust/state_store/app_store.rs:50-54](). This database persists:
- **Component Metadata**: Stable paths, processor fingerprints, and execution tracking via `StablePathEntryKey` [rust/state/db_schema.rs:64-91]().
- **Memoization Caches**: Return values and memo states for `@coco.fn` calls and component processing units [rust/state/db_schema.rs:68-71]().
- **Data Lineage**: Parent-child structural relationships using `StablePath` and `ChildStablePathSet` [rust/core/src/engine/component.rs:138-140]().
- **ID Sequencing**: Monotonic counters managed by `IdSequencerManager` [rust/core/src/engine/context.rs:41]().

Database settings such as `lmdb_max_dbs` and `lmdb_map_size` are configured through `StorageSettings` [rust/state_store/storage.rs:107-113]().

Sources: [rust/core/src/engine/component.rs:138-140](), [rust/core/src/engine/context.rs:41](), [rust/state/db_schema.rs:64-91](), [rust/state_store/storage.rs:107-118](), [rust/state_store/app_store.rs:50-54]()

---

## State Persistence Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        PyApp["App [python/cocoindex/app.py]"]
        PyUpdate["UpdateHandle [rust/py/src/app.rs]"]
    end
    
    subgraph "Rust PyO3 FFI Layer"
        PyBinding["PyAppOpHandle [rust/py/src/app.rs]"]
    end
    
    subgraph "Rust Engine Core"
        EngineApp["App[Prof] [rust/core/src/engine/app.rs]"]
        Comp["Component[Prof] [rust/core/src/engine/component.rs]"]
        AppStore["AppStore [rust/state_store/app_store.rs]"]
    end
    
    subgraph "Storage Subsystem"
        Storage["Storage [rust/state_store/storage.rs]"]
        Env["EnvSlot [rust/state_store/txn.rs]"]
        LMDB["heed::Database [rust/state_store/app_store.rs]"]
    end
    
    PyApp --> PyBinding
    PyBinding --> EngineApp
    EngineApp --> Comp
    Comp --> AppStore
    AppStore --> Storage
    Storage --> Env
    Env --> LMDB
    
    PyUpdate -.-> PyBinding
```
**Diagram: State Persistence Architecture**

Sources: [rust/core/src/engine/app.rs:87-106](), [rust/core/src/engine/component.rs:108-115](), [rust/core/src/state_store/storage.rs:116-123](), [rust/state_store/app_store.rs:42-54](), [rust/py/src/app.rs:50-70]()

---

## Two-Phase Processing and Submit Model

Execution follows a two-phase model implemented across the engine and storage layers:

1. **Phase 1: Processing (Change Detection)**
   The engine traverses the `Component` tree [rust/core/src/engine/component.rs:108-148]() to detect modifications. It compares logic fingerprints [rust/core/src/engine/component.rs:75-77](), validates input memoization entries [rust/core/src/engine/execution.rs:87-97](), and invokes `handle_memo_states` for custom state checks (such as file modification times) [rust/core/src/engine/component.rs:96-105]().

2. **Phase 2: Submit (Effect Application)**
   Once a component finishes processing, `AppStore` submit methods (`precommit`, `commit`) record transaction boundaries, persist memoization payloads, update target states, and clean up orphaned records [rust/state_store/submit_session.rs:36-64]().

Sources: [rust/core/src/engine/component.rs:75-105](), [rust/core/src/engine/execution.rs:87-97](), [rust/state_store/submit_session.rs:36-64]()

---

## Component Lifecycle and Memoization

Every processing unit is uniquely identified by a `StablePath`, serving as the primary key for state lookups [rust/state/db_schema.rs:158-161](). Memoization records (`ComponentMemoizationInfo`) store serialized return values and associated fingerprint dependencies [rust/core/src/engine/execution.rs:104-137]().

```mermaid
graph LR
    subgraph "Change Detection [rust/core/src/engine/execution.rs]"
        FpCheck["logic_deps Check [line 107]"]
        StateCheck["handle_memo_states [line 111]"]
        CacheHit["Reuse Cached Data [line 129]"]
        ReExec["Execute Component [line 147]"]
    end
    
    Input["Component Execution"] --> FpCheck
    FpCheck -- "Match" --> StateCheck
    FpCheck -- "Mismatch" --> ReExec
    StateCheck -- "Valid" --> CacheHit
    StateCheck -- "Invalid" --> ReExec
```
**Diagram: Memoization Decision Flow**

Sources: [rust/core/src/engine/component.rs:96-105](), [rust/core/src/engine/execution.rs:104-147](), [rust/state/db_schema.rs:158-161]()

---

## Incremental Processing Algorithm

The engine optimizes workloads across multiple layers:

| Level | Mechanism | Code Reference | Impact |
| :--- | :--- | :--- | :--- |
| **Logic** | AST Fingerprinting | `Environment::register_logic` [rust/core/src/engine/environment.rs:101-103]() | Skips execution if function code is unchanged |
| **Data** | Memoization & Mtime Check | `ComponentProcessor::handle_memo_states` [rust/core/src/engine/component.rs:96-105]() | Avoids reprocessing unmodified inputs |
| **Structure** | `StablePath` Lineage | `StablePathEntryKey` [rust/state/db_schema.rs:64-91]() | Automatically cleans up deleted subtrees |
| **Concurrency** | `AdmissionPool` | `AppContext::new` [rust/core/src/engine/context.rs:73-85]() | Limits concurrent in-flight components |

Sources: [rust/core/src/engine/component.rs:96-105](), [rust/core/src/engine/context.rs:73-85](), [rust/core/src/engine/environment.rs:101-103](), [rust/state/db_schema.rs:64-91]()

---

## Child Pages & Detailed Topics

- **[UpdateHandle and Progress Monitoring](#8.1)**: Details on `UpdateHandle`, `watch()` streams, `UpdateSnapshot`, progress displays, and runtime channels.
- **[Setup, Drop, and Resource Lifecycle](#8.2)**: Explains `app.setup()`, `app.drop()`, backend resource allocation, tombstone garbage collection, and cleanup semantics.

Sources: [rust/core/src/engine/app.rs:38-85](), [rust/py/src/app.rs:50-128]()

---

# Page: UpdateHandle and Progress Monitoring

# UpdateHandle and Progress Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/progress_monitoring.mdx](docs/src/content/docs/advanced_topics/progress_monitoring.mdx)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/_internal/update_stats.py](python/cocoindex/_internal/update_stats.py)
- [python/tests/core/test_stats_group.py](python/tests/core/test_stats_group.py)
- [python/tests/core/test_update_handle.py](python/tests/core/test_update_handle.py)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/core/src/engine/progress_display.rs](rust/core/src/engine/progress_display.rs)
- [rust/core/src/engine/stats.rs](rust/core/src/engine/stats.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)

</details>



## Purpose and Scope

This document describes the `UpdateHandle` and progress monitoring system in CocoIndex. It details how the Python SDK tracks the lifecycle of updates and drops, the structure of progress statistics (`UpdateStats`), and the underlying Rust watch channel bridge that enables real-time progress yielding through `AsyncIterator` interfaces. It also covers the `stats_group` API for scoped reporting.

Sources: [python/cocoindex/_internal/app.py:52-57](), [python/cocoindex/_internal/update_stats.py:79-83](), [docs/src/content/docs/advanced_topics/progress_monitoring.mdx:1-10]()

---

## Update Lifecycle and Handles

When an operation like `app.update()` or `app.drop()` is invoked, CocoIndex returns a handle (`UpdateHandle` or `DropHandle`) rather than blocking immediately. These handles manage the communication with the Rust engine's background processing tasks.

### UpdateHandle

The `UpdateHandle` provides methods to inspect progress, watch real-time updates, and eventually retrieve the result of the root processing component. It is also `Awaitable`, allowing for direct `await app.update()` usage. [python/cocoindex/_internal/app.py:52-57]()

- **`stats()`**: Returns a non-blocking snapshot of current progress across all components. Returns `None` if the update hasn't started yet. [python/cocoindex/_internal/app.py:85-89]()
- **`watch()`**: Returns an `AsyncIterator[UpdateSnapshot]` that yields progress updates as they happen in the engine. [python/cocoindex/_internal/app.py:91-103]()
- **`result()`**: An awaitable method that returns the final output of the update operation, deserialized via the return type of the main function. [python/cocoindex/_internal/app.py:135-142]()

### DropHandle

Similar to `UpdateHandle`, the `DropHandle` tracks the progress of resource teardown (e.g., deleting tables, cleaning up LMDB states). It inherits from `_StatsView` and supports `stats()`, `watch()`, and `result()`. [python/cocoindex/_internal/app.py:148-160]()

Sources: [python/cocoindex/_internal/app.py:52-160](), [python/cocoindex/_internal/update_stats.py:105-112]()

---

## Progress Monitoring Entities

CocoIndex uses a structured hierarchy to report progress, mirroring the internal Rust `ProcessingStats`.

### UpdateStats and ComponentStats

Progress is tracked per-component (identified by their processor name). Each component reports a `ComponentStats` group.

| Field | Description |
| :--- | :--- |
| `num_execution_starts` | Total items submitted for processing. |
| `num_adds` | Items resulting in new target state creation. |
| `num_deletes` | Items resulting in target state removal. |
| `num_unchanged` | Items where fingerprints matched and no action was needed. |
| `num_reprocesses` | Items that were updated/overwritten. |
| `num_errors` | Items that failed during processing. |

**Computed Properties:**
- `num_processed`: Sum of `unchanged`, `adds`, `deletes`, and `reprocesses`. [python/cocoindex/_internal/update_stats.py:65-68]()
- `num_finished`: `num_processed` + `num_errors`. [python/cocoindex/_internal/update_stats.py:70-72]()
- `num_in_progress`: `num_execution_starts` - `num_finished`. [python/cocoindex/_internal/update_stats.py:74-76]()

`UpdateStats` aggregates these per-component stats in a `by_component` dictionary and provides a `total` property. [python/cocoindex/_internal/update_stats.py:79-96]()

### UpdateSnapshot and UpdateStatus

The `watch()` iterator yields `UpdateSnapshot` objects containing:
1. **`stats`**: The current `UpdateStats`.
2. **`status`**: Either `RUNNING` or `READY`.
3. **`result`**: The final result (only present in the final `READY` snapshot). [python/cocoindex/_internal/update_stats.py:99-102]()

`UpdateStatus.READY` indicates that the root component has caught up. In live mode, `watch()` continues to yield snapshots as incremental updates occur. [python/cocoindex/_internal/app.py:98-101]()

Sources: [python/cocoindex/_internal/update_stats.py:49-102](), [rust/core/src/engine/stats.rs:8-37]()

---

## Scoped Reports with `stats_group`

`coco.stats_group(title)` allows splitting a large pipeline into independently-reported phases. Components mounted within the `with` block are split out of the parent's stats and aggregated under the group's title. [docs/src/content/docs/advanced_topics/progress_monitoring.mdx:69-85]()

- **`StatsGroupHandle`**: Yielded by the `with` block, it provides `stats()` and `watch()` for the scope. [python/cocoindex/_internal/update_stats.py:152-161]()
- **Non-blocking Exit**: The `with` block is synchronous; exiting it does not wait for the work to finish. The group becomes `READY` asynchronously when all members are finished. [python/tests/core/test_stats_group.py:137-154]()
- **Nesting**: Groups can be nested; stats flow to the innermost group. [python/tests/core/test_stats_group.py:164-196]()

Sources: [python/cocoindex/_internal/component_ctx.py:41](), [python/cocoindex/_internal/update_stats.py:152-161](), [docs/src/content/docs/advanced_topics/progress_monitoring.mdx:69-106]()

---

## Rust Watch Channel Bridge

The real-time updates are powered by a Rust `tokio::sync::watch` channel. The engine maintains a `ProcessingStats` object that increments a version counter whenever stats change.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserUpdate["User Pipeline Update Execution"]
        VersionEvent["Version Notification Event"]
    end

    subgraph "Code Entity Space"
        PS["ProcessingStats [rust/core/src/engine/stats.rs:51]"]
        VPS["VersionedProcessingStats [rust/core/src/engine/stats.rs:41]"]
        TX["version_tx watch::Sender [rust/core/src/engine/stats.rs:53]"]
        RX["version_rx watch::Receiver [rust/core/src/engine/stats.rs:54]"]
        UH["UpdateHandle [python/cocoindex/_internal/app.py:52]"]
        Watch["watch() AsyncIterator [python/cocoindex/_internal/app.py:91]"]
    end

    UserUpdate --> PS
    PS -- "update()" --> VPS
    PS -- "update()" --> TX
    TX -- "version notification" --> VersionEvent
    VersionEvent --> RX
    UH -- "handle.changed()" --> RX
    RX -- "wake up" --> Watch
    Watch -- "stats_snapshot()" --> VPS
```

**Diagram: Progress Notification Data Flow**

### Implementation Details

1. **Version Tracking**: Every call to `stats.update()` or `stats.notify_ready()` increments a `u64` version and sends it over the watch channel. [rust/core/src/engine/stats.rs:80-93](), [rust/core/src/engine/stats.rs:102-109]()
2. **Termination Sentinel**: When processing is fully terminated, the engine sends `TERMINATED_VERSION` (`u64::MAX`). [rust/core/src/engine/stats.rs:6-7](), [rust/core/src/engine/stats.rs:112-118]()
3. **Python Watch Loop**: The Python `watch()` method awaits `handle.changed()`. Upon waking, it checks for `TERMINATED_VERSION` or compares the engine's current version with `last_version` to deduplicate notifications. [python/cocoindex/_internal/app.py:108-129]()

Sources: [rust/core/src/engine/stats.rs:49-133](), [python/cocoindex/_internal/app.py:91-133]()

---

## Progress Display (`show_progress`)

The `show_progress` utility provides a terminal-based UI for monitoring updates. It captures stdout/stderr to a PTY to prevent interleaved logs from corrupting the progress bars.

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User CLI Command Execution"]
        Status["'Catching up...' / 'Watching for changes...'"]
    end

    subgraph "Code Entity Space"
        SP["show_progress() [python/cocoindex/_internal/app.py:162]"]
        RSP["show_progress() [rust/core/src/engine/progress_display.rs]"]
        FCL["format_component_line() [rust/core/src/engine/progress_display.rs:47]"]
        FSL["format_status_line() [rust/core/src/engine/progress_display.rs:95]"]
        Stats["ProcessingStatsGroup [rust/core/src/engine/stats.rs:9]"]
    end

    User --> SP
    SP --> RSP
    RSP --> Stats
    Stats --> FCL
    RSP --> FSL
    FSL --> Status
```

**Diagram: CLI to Progress Display Bridge**

### Display Features
- **Spinners**: Uses Braille patterns (`SPINNER_CHARS`) cycled on each redraw for in-flight components. [rust/core/src/engine/progress_display.rs:10-11](), [rust/core/src/engine/progress_display.rs:55-57]()
- **Line Formatting**: `format_component_line` shows the component name, total execution starts, in-flight count, and a breakdown of adds/reprocesses/deletes/errors. [rust/core/src/engine/progress_display.rs:47-92]()
- **Status Line**: `format_status_line` displays elapsed time and indicates whether the system is "Catching up" or "Watching for changes" in live mode. [rust/core/src/engine/progress_display.rs:95-110]()
- **Exclusive Access**: A global `PROGRESS_ACTIVE` flag ensures only one progress display runs per process. [rust/core/src/engine/progress_display.rs:17](), [rust/core/src/engine/progress_display.rs:224]()

Sources: [rust/core/src/engine/progress_display.rs:1-233](), [python/cocoindex/_internal/app.py:162-174]()

---

# Page: Setup, Drop, and Resource Lifecycle

# Setup, Drop, and Resource Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/cli/flat_target_app.py](python/tests/cli/flat_target_app.py)
- [python/tests/common/__init__.py](python/tests/common/__init__.py)
- [python/tests/common/inspect_utils.py](python/tests/common/inspect_utils.py)
- [python/tests/core/test_app_drop.py](python/tests/core/test_app_drop.py)
- [python/tests/core/test_attachment_target_states.py](python/tests/core/test_attachment_target_states.py)
- [python/tests/core/test_component_target_states.py](python/tests/core/test_component_target_states.py)
- [python/tests/core/test_flat_target_states.py](python/tests/core/test_flat_target_states.py)
- [python/tests/core/test_ownership_transfer.py](python/tests/core/test_ownership_transfer.py)
- [python/tests/core/test_provider_generation.py](python/tests/core/test_provider_generation.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/core/src/state_store/submit_session.rs](rust/core/src/state_store/submit_session.rs)
- [rust/core/tests/target_owner_cleanup.rs](rust/core/tests/target_owner_cleanup.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)

</details>



This page explains the lifecycle of an application in CocoIndex, focusing on how `app.setup()`, `app.drop()`, and updates manage backend resources. It covers the creation and teardown of internal state storage (LMDB), target tables (SQL and vector databases), tombstone garbage collection, and the inverted tracking mechanism for cleanup.

---

## Resource Lifecycle Overview

CocoIndex manages two primary types of persistent resources:
1.  **Internal State Storage**: An LMDB environment managed by `Environment`, `AppStore`, and `AppContext` classes. It stores component memoization, function call caches, and dependency tracking information [rust/core/src/engine/context.rs:37-65](), [rust/core/src/engine/app.rs:92-107]().
2.  **Target Resources**: External systems (e.g., Postgres tables, Qdrant collections) where final transformation results are exported via `TargetHandler` implementations [rust/core/src/engine/execution.rs:16-19]().

The lifecycle is controlled via the `App` class (`rust/core/src/engine/app.rs`), which coordinates the Rust engine to ensure physical resource state matches the declarative definition [rust/core/src/engine/app.rs:87-107]().

```mermaid
graph TD
    subgraph "Python Layer (cocoindex.App)"
        PyApp["PyApp (rust/py/src/app.rs)"]
        PyUpdate["update()"]
        PyDrop["drop_app()"]
    end

    subgraph "Rust Engine (rust/core/src/engine/app.rs)"
        RustApp["App Struct"]
        AppUpdate["update()"]
        AppDrop["drop_app()"]
        LMDB["AppStore (LMDB)<br/>(Internal State)"]
    end

    subgraph "Resource Handlers"
        TargetProv["TargetStateProvider"]
        TargetHand["TargetHandler"]
        TombstoneGC["cleanup_tombstone()"]
    end

    PyApp --> RustApp
    PyUpdate --> AppUpdate
    PyDrop --> AppDrop

    RustApp --> LMDB
    AppUpdate --> TargetProv
    AppDrop --> TargetProv
    
    TargetProv --> TargetHand
    AppDrop --> TombstoneGC
```
**Diagram: Application Resource Lifecycle Flow**
Sources: [rust/core/src/engine/app.rs:87-191](), [rust/py/src/app.rs:1-50](), [rust/core/src/engine/context.rs:37-65]()

---

## App Setup and Initialization

When an `App` is instantiated (via `App::new` in Rust or the `App` constructor in Python), it initializes internal metadata and state stores [rust/core/src/engine/app.rs:92-107]().

### Database Creation
The engine creates a named database within the LMDB environment corresponding to the application name. This is handled by `Environment::create_app_store` [rust/core/src/engine/environment.rs](). This database stores incremental processing metadata:
*   **Component Memoization**: Result of component executions keyed by `StablePath` [rust/state/db_schema.rs:63-91]().
*   **Function Memoization**: Cached return values for `@coco.fn` calls [rust/state/db_schema.rs:68-70]().
*   **Tracking Info**: Inverted tracking mechanism mapping target states back to producing components [rust/state/db_schema.rs:80-82]().

```rust
// rust/core/src/engine/app.rs:92-106
let app_reg = AppRegistration::new(name, &env)?;
let app_store = env.create_app_store(name).await?;
let app_ctx = AppContext::new(env, app_store, app_reg, max_inflight_components);
let root_component = Component::new(app_ctx, StablePath::root(), None);
```
Sources: [rust/core/src/engine/app.rs:92-107](), [rust/state/db_schema.rs:63-91]()

---

## App Drop and Resource Teardown

The `app.drop()` operation (`PyDropHandle` in Python) performs a reverse synchronization to remove all external target resources managed by the app [rust/py/src/app.rs:130-190]().

### The Teardown Process
1.  **Cancellation**: Cancels in-flight operations using the `CancellationToken` stored in `AppContext` [rust/core/src/engine/context.rs:117-128]().
2.  **Target Reversion**: Identifies all `TargetStateProvider` instances, invoking teardown methods to remove tables, files, or collection entries [rust/core/src/engine/app.rs:191-210]().
3.  **Database Clearing**: After external targets are cleaned up, internal LMDB entries for the app are purged.

### Tombstone Cleanup
When a component is deleted during an update, the engine leaves a tombstone entry (`StablePathEntryKey::ChildComponentTombstone`) [rust/state/db_schema.rs:88-90](). The `cleanup_tombstone` function removes these records once target sync confirms deletion [rust/core/src/engine/execution.rs:13-15]().

Sources: [rust/core/src/engine/app.rs:176-210](), [rust/core/src/engine/context.rs:117-128](), [rust/core/src/state/db_schema.rs:88-90]()

---

## Inverted Tracking and Garbage Collection

CocoIndex uses inverted tracking to manage target resource lifecycles, determining which component owns a specific row or file.

### Tracking Mechanism
When a component declares target states, the engine persists `StablePathEntryTrackingInfo` in LMDB via `AppStore` [rust/state/db_schema.rs:80-82]().

| Key Type | Value | Purpose |
| :--- | :--- | :--- |
| `StablePath` + `TrackingInfo` | `StablePathEntryTrackingInfo` | Maps a component to its produced target resources [rust/state/db_schema.rs:80-82](). |
| `TargetStatePath` | `StablePath` | Maps a target resource back to its producing component [rust/state/db_schema.rs:158-165](). |

### Reconciliation Logic
During an update, `ExistenceReconciler` compares newly declared target states with previously tracked states [rust/core/src/engine/execution.rs:25-29]():
*   **New**: Create resource.
*   **Existing (Unchanged)**: Skip.
*   **Existing (Changed)**: Update resource.
*   **Old (Not Declared)**: Delete resource (Garbage Collection).

```mermaid
graph LR
    subgraph "Code Entity Space"
        CP["ComponentProcessor (rust/core/src/engine/component.rs)"]
        CTX["ComponentProcessorContext (rust/core/src/engine/context.rs)"]
        DB["db_schema (rust/core/src/state/db_schema.rs)"]
        TH["TargetHandler (rust/core/src/engine/target_state.rs)"]
    end

    subgraph "Logical Lifecycle"
        Process["process()"]
        Declare["declare_target_state()"]
        Track["TrackingInfo Store"]
        Reconcile["reconcile()"]
    end

    CP -- "calls" --> Process
    Process -- "uses" --> CTX
    CTX -- "registers" --> Declare
    Declare -- "writes to" --> DB
    DB -- "referenced by" --> Track
    Track -- "triggers" --> Reconcile
    Reconcile -- "executes via" --> TH
```
**Diagram: Component to Target State Lifecycle Mapping**
Sources: [rust/core/src/engine/execution.rs:16-29](), [rust/core/src/state/db_schema.rs:63-125](), [rust/core/src/engine/component.rs:63-74]()

---

## Resource Lifecycle Summary Table

| Operation | Internal State (LMDB) | External Targets (DBs/Files) | Concurrency Control |
| :--- | :--- | :--- | :--- |
| `App.new()` | `AppStore` initialized [rust/core/src/engine/app.rs:99-100]() | No action | N/A |
| `App.update()` | Writes memoization & tracking | Creates/Updates resources | `AdmissionPool` / Semaphores [rust/core/src/engine/context.rs:85-86]() |
| `Component Delete` | Writes Tombstone [rust/state/db_schema.rs:88-90]() | Deletes specific resources | Task cancellation / background execution |
| `App.drop()` | Database cleared | All resources deleted | `cancellation_token` stops updates [rust/core/src/engine/context.rs:117-128]() |

Sources: [rust/core/src/engine/app.rs:92-176](), [rust/core/src/engine/context.rs:80-92](), [rust/state/db_schema.rs:88-90]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/internal_storage.mdx](docs/src/content/docs/advanced_topics/internal_storage.mdx)
- [docs/src/content/docs/advanced_topics/multiple_environments.mdx](docs/src/content/docs/advanced_topics/multiple_environments.mdx)
- [docs/src/content/docs/cli_commands.mdx](docs/src/content/docs/cli_commands.mdx)
- [docs/src/content/docs/faq.mdx](docs/src/content/docs/faq.mdx)
- [docs/src/content/docs/ops/sentence_transformers.mdx](docs/src/content/docs/ops/sentence_transformers.mdx)
- [docs/src/content/docs/programming_guide/app.mdx](docs/src/content/docs/programming_guide/app.mdx)
- [docs/src/content/docs/programming_guide/processing_component.mdx](docs/src/content/docs/programming_guide/processing_component.mdx)
- [python/cocoindex/_internal/environment.py](python/cocoindex/_internal/environment.py)
- [python/cocoindex/_internal/runner.py](python/cocoindex/_internal/runner.py)
- [python/cocoindex/_internal/setting.py](python/cocoindex/_internal/setting.py)
- [python/tests/core/test_default_env.py](python/tests/core/test_default_env.py)
- [python/tests/core/test_environment_close.py](python/tests/core/test_environment_close.py)
- [python/tests/core/test_environment_loop.py](python/tests/core/test_environment_loop.py)
- [python/tests/core/test_target_sink_failure_isolation.py](python/tests/core/test_target_sink_failure_isolation.py)

</details>



This parent page provides a high-level overview of the CocoIndex settings and configuration architecture. CocoIndex uses a centralized configuration system bridging Python and Rust to manage database paths, internal LMDB storage parameters, environment variables, and execution options. For granular details, refer to the child pages covering authentication, multi-tenancy, and database tuning.

---

## Settings Architecture and Initialization

CocoIndex configuration is managed via the `Settings` class (`python/cocoindex/_internal/setting.py:58-62`) and its associated `LmdbSettings` (`python/cocoindex/_internal/setting.py:24-29`). Settings can be loaded automatically from environment variables using `Settings.from_env()` (`python/cocoindex/_internal/setting.py:122-142`) or instantiated programmatically via `EnvironmentBuilder` (`python/cocoindex/_internal/environment.py:113-143`).

```mermaid
graph TB
    subgraph "Python Layer"
        Settings["Settings(python/cocoindex/_internal/setting.py:58)"]
        LmdbSettings["LmdbSettings(python/cocoindex/_internal/setting.py:24)"]
        EnvironmentBuilder["EnvironmentBuilder(python/cocoindex/_internal/environment.py:113)"]
    end

    subgraph "Engine Wire Format"
        EngineDict["_to_engine_dict()(python/cocoindex/_internal/setting.py:111)"]
    end

    EnvironmentBuilder -->|inspects| Settings
    Settings -->|contains| LmdbSettings
    Settings --> EngineDict
```
Sources: [python/cocoindex/_internal/setting.py:24-29](), [python/cocoindex/_internal/setting.py:58-62](), [python/cocoindex/_internal/environment.py:113-143]()

---

## Internal Database Storage and LMDB Tuning

CocoIndex persists target states and memoization results in an LMDB-backed state store [docs/src/content/docs/advanced_topics/internal_storage.mdx:9-10](). The database path (`db_path`) can be configured via the `COCOINDEX_DB` environment variable (`python/cocoindex/_internal/setting.py:12-20`) or programmatically within a lifespan function (`docs/src/content/docs/advanced_topics/internal_storage.mdx:19-26`).

```mermaid
graph LR
    subgraph "Configuration Space"
        EnvVar["COCOINDEX_DB"]
        Lifespan["EnvironmentBuilder.settings(python/cocoindex/_internal/environment.py:126)"]
    end

    subgraph "Code Entities"
        GetDefaultDb["get_default_db_path()(python/cocoindex/_internal/setting.py:12)"]
        SettingsInst["Settings.from_env()(python/cocoindex/_internal/setting.py:122)"]
        LmdbStore["heed::Env / LMDB Store"]
    end

    EnvVar --> GetDefaultDb
    GetDefaultDb --> SettingsInst
    Lifespan --> SettingsInst
    SettingsInst --> LmdbStore
```
Sources: [python/cocoindex/_internal/setting.py:12-20](), [python/python/cocoindex/_internal/environment.py:126](), [python/cocoindex/_internal/setting.py:122-142](), [docs/src/content/docs/advanced_topics/internal_storage.mdx:9-26]()

---

## Configuration Child Pages

For specific configurations, refer to the following dedicated child pages:

- **[Authentication and Secrets Management](#9.1)** — Covers the auth registry, `add_auth_entry`, `ref_auth_entry`, `.env` loading, and connector credentials.
- **[Multiple Environments and Multi-tenancy](#9.2)** — Explains `app_namespace`, explicit `Environment` objects, isolated `db_path` settings, and CLI `@env_name` targeting.
- **[Database Connection and Execution Options](#9.3)** — Details LMDB tuning (`lmdb_map_size`, `lmdb_max_dbs`), `max_inflight_components`, `COCOINDEX_MAX_INFLIGHT_COMPONENTS`, and rate limiting controls.

Sources: [docs/src/content/docs/advanced_topics/multiple_environments.mdx:15-36](), [docs/src/content/docs/advanced_topics/internal_storage.mdx:36-54]()

---

# Page: Authentication and Secrets Management

# Authentication andrypted Secrets Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/amazon_s3_embedding/.env.example](examples/amazon_s3_embedding/.env.example)
- [examples/amazon_s3_embedding/.gitignore](examples/amazon_s3_embedding/.gitignore)
- [examples/gdrive_text_embedding/.env.example](examples/gdrive_text_embedding/.env.example)
- [examples/hn_trending_topics/.env.example](examples/hn_trending_topics/.env.example)
- [examples/hn_trending_topics/README.md](examples/hn_trending_topics/README.md)
- [examples/paper_metadata/.env.example](examples/paper_metadata/.env.example)
- [examples/patient_intake_extraction_baml/.env.example](examples/patient_intake_extraction_baml/.env.example)
- [examples/patient_intake_extraction_dspy/.env.example](examples/patient_intake_extraction_dspy/.env.example)
- [python/cocoindex/connectorkits/async_adapters.py](python/cocoindex/connectorkits/async_adapters.py)
- [python/cocoindex/connectors/amazon_s3/_source.py](python/cocoindex/connectors/amazon_s3/_source.py)
- [python/cocoindex/connectors/google_drive/_source.py](python/cocoindex/connectors/google_drive/_source.py)
- [python/cocoindex/connectors/postgres/_source.py](python/cocoindex/connectors/postgres/_source.py)
- [python/tests/connectorkits/__init__.py](python/tests/connectorkits/__init__.py)
- [python/tests/connectorkits/test_async_adapters.py](python/tests/connectorkits/test_async_adapters.py)
- [python/tests/connectors/test_amazon_s3.py](python/tests/connectors/test_amazon_s3.py)
- [python/tests/connectors/test_source_items.py](python/tests/connectors/test_source_items.py)

</details>



## Purpose and Scope

This page covers authentication and secrets management in CocoIndex. It details the **auth registry** system, explicit key management via `add_auth_entry` and `ref_auth_entry`, ephemeral credential handling via `TransientAuthEntryReference`, configuration and `.env` file loading, and how connector-specific credentials (for sources like Amazon S3, Google Drive, and PostgreSQL) are managed during pipeline execution.

---

## 1. Auth Registry Architecture and Core Concepts

CocoIndex provides an in-memory **auth registry** system to manage authentication credentials and secrets when connecting to external services. This solves two primary architectural challenges:
1. **Secret Isolation**: Operation specifications (visible in inspection tools like `cocoindex show`) must not expose sensitive credentials.
2. **Backend Lifecycle Management**: When target operations are removed from a flow definition, their specs disappear, but CocoIndex still requires connection credentials to drop associated persistent backends during cleanup.

The following diagram maps high-level authentication concepts to their underlying code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        AuthRegistry["Auth Registry Store"]
        TransientAuth["Transient Auth Entry"]
        SettingsLoader["Environment and .env Loader"]
    end

    subgraph "Code Entity Space"
        CP["ContextProvider<br/>python/cocoindex/_internal/context_keys.py"]
        TransRef["TransientAuthEntryReference<br/>python/cocoindex/_internal/api.py"]
        SettingsClass["Settings<br/>python/cocoindex/_internal/setting.py"]
    end

    AuthRegistry --> CP
    TransientAuth --> TransRef
    SettingsLoader --> SettingsClass
```

**Sources:** `[python/cocoindex/_internal/context_keys.py:124-159]()`, `[python/cocoindex/_internal/api.py:79-108]`, `[python/cocoindex/_internal/setting.py:55-115]()`

---

## 2. Explicit vs. Transient Auth Entries

Auth entries are divided into explicit key management (`AuthEntryReference[T]`) and auto-generated transient entries (`TransientAuthEntryReference[T]`).

### Entry Types and Key Generation

| Entry Type | Key Generation Strategy | Primary Use Case | Stability Required |
|------------|-------------------------|------------------|--------------------|
| `AuthEntryReference[T]` | Explicit key provided by user | Persistent targets (Neo4j, Qdrant, Postgres) | Yes — key identifies backend resources across runs |
| `TransientAuthEntryReference[T]` | Auto-generated ephemeral key | Sources and functions | No — key is scoped to execution context |

### Creating and Referencing Auth Entries

The `add_auth_entry` function registers credentials with an explicit key, while `ref_auth_entry` binds to an existing registry entry. Under the hood, these map to `ContextKey` objects configured with change detection.

```mermaid
graph LR
    subgraph "python/cocoindex/_internal/context_keys.py"
        CK["ContextKey"]
        CP_Prov["ContextProvider.provide()"]
    end

    subgraph "rust/core/src/engine/environment.rs"
        RE_Logic["Environment::register_logic()"]
    end

    CK --> CP_Prov
    CP_Prov --> RE_Logic
```

**Sources:** `[python/cocoindex/_internal/context_keys.py:104-200]`, `[python/cocoindex/_internal/api.py:79-91]()`

---

## 3. Environment Configuration and `.env` Loading

CocoIndex relies on environment variables for global settings, database paths, and API keys. The `Settings` class manages loading configuration parameters and environment overrides.

### Configuration Variables

| Environment Variable | Python Field | Default | Description |
|----------------------|--------------|---------|-------------|
| `COCOINDEX_DB` | `db_path` | `None` | Path to the local LMDB state store |
| `COCOINDEX_LMDB_MAX_DBS` | `lmdb_max_dbs` | `1024` | Maximum number of named databases in LMDB |
| `COCOINDEX_LMDB_MAP_SIZE` | `lmdb_map_size` | `4 GiB` | Maximum memory map size for LMDB |

Example `.env` templates (such as those found in `examples/gdrive_text_embedding/.env.example` and `examples/amazon_s3_embedding/.env.example`) automatically populate variables like `POSTGRES_URL`, `OPENAI_API_KEY`, and `GOOGLE_SERVICE_ACCOUNT_CREDENTIAL` upon execution.

**Sources:** `[python/cocoindex/_internal/setting.py:12-138]()`, `[examples/gdrive_text_embedding/.env.example:1-16]`, `[examples/amazon_s3_embedding/.env.example:1-23]()`

---

## 4. Connector Credentials Management

Connectors retrieve authentication parameters from environment variables, settings, or auth registry entries to initialize underlying client sessions and connection pools.

The following diagram bridges connector concepts to their implementing classes:

```mermaid
graph TD
    subgraph "Natural Language Space"
        S3Auth["S3 Client Credentials"]
        DriveAuth["Google Drive Service Account"]
        PgAuth["PostgreSQL Connection URL"]
    end

    subgraph "Code Entity Space"
        S3Client["AioBaseClient<br/>python/cocoindex/connectors/amazon_s3/_source.py"]
        DriveCreds["Credentials.from_service_account_file<br/>python/cocoindex/connectors/google_drive/_source.py"]
        PgPool["asyncpg.Pool<br/>python/cocoindex/connectors/postgres/_source.py"]
    end

    S3Auth --> S3Client
    DriveAuth --> DriveCreds
    PgAuth --> PgPool
```

* **Amazon S3**: Uses `aiobotocore` sessions configured via standard AWS environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`) or explicit endpoint overrides (`AWS_ENDPOINT_URL`) `[python/cocoindex/connectors/amazon_s3/_source.py:27-46]`, `[examples/amazon_s3_embedding/.env.example:19-20]()`.
* **Google Drive**: Loads service account authentication files via `Credentials.from_service_account_file()` bound to read-only scopes `[python/cocoindex/connectors/google_drive/_source.py:157-162]()`.
* **PostgreSQL**: Utilizes `asyncpg` connection strings (e.g., `POSTGRES_URL`) to initialize transactional pools for both source fetching (`PgTableSource`) and target exports `[python/cocoindex/connectors/postgres/_source.py:34-40]`, `[examples/gdrive_text_embedding/.env.example:7]()`.

**Sources:** `[python/cocoindex/connectors/amazon_s3/_source.py:27-46]`, `[python/cocoindex/connectors/google_drive/_source.py:157-178]`, `[python/cocoindex/connectors/postgres/_source.py:34-40]()`

---

## 5. Summary of Key Classes

| Class | Role | File |
|-------|------|------|
| `Settings` | Loads secrets and configuration parameters from environment variables. | `[python/cocoindex/_internal/setting.py:55-115]()` |
| `ContextProvider` | Manages the Python-side auth registry and context keys. | `[python/cocoindex/_internal/context_keys.py:124-159]()` |
| `ComponentContext` | Carries environment and processor context during component execution. | `[python/cocoindex/_internal/component_ctx.py:121-126]()` |
| `AppConfig` | Configures app-level settings including namespaces and concurrency. | `[python/cocoindex/_internal/app.py:178-182]()` |

**Sources:** `[python/cocoindex/_internal/setting.py]`, `[python/cocoindex/_internal/context_keys.py]`, `[python/cocoindex/_internal/component_ctx.py]`, `[python/cocoindex/_internal/app.py]()`

---

# Page: Multiple Environments and Multi-tenancy

# Multiple Environments and Multi-tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/multiple_environments.mdx](docs/src/content/docs/advanced_topics/multiple_environments.mdx)
- [python/cocoindex/_internal/environment.py](python/cocoindex/_internal/environment.py)
- [python/cocoindex/_internal/runner.py](python/cocoindex/_internal/runner.py)
- [python/cocoindex/user_app_loader.py](python/cocoindex/user_app_loader.py)
- [python/tests/core/test_default_env.py](python/tests/core/test_default_env.py)
- [python/tests/core/test_environment_close.py](python/tests/core/test_environment_close.py)
- [python/tests/core/test_environment_loop.py](python/tests/core/test_environment_loop.py)

</details>



## Purpose and Scope
This page details CocoIndex's support for multi-tenancy and isolated multi-environment execution. It covers explicit `Environment` and `Settings` objects, `app_namespace` logical isolation, physical database isolation via separate `db_path` configurations, event loop and threading lifecycle management via `_LoopRunner`, library development patterns, and CLI `@env_name` targeting.

---

## 1. Overview and Isolation Architecture

CocoIndex applications execute within an `Environment` that governs runtime resources, including event loops, context providers, and database access. Multi-tenancy and isolation are supported at two architectural layers:
1. **Physical Isolation**: Utilizing distinct `Environment` instances configured with separate `db_path` parameters to ensure complete process and storage separation.
2. **Logical Isolation**: Utilizing `app_namespace` within `AppConfig` to partition state and target tables within a shared database.

### Isolation Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        EC["EnvironmentBuilder"] -->|creates| ENV["Environment"]
        ENV -->|manages| LR["_LoopRunner"]
        ENV -->|registers| EI["EnvironmentInfo"]
        EI -->|tracks| REG["_app_registry"]
        REG -->|binds| APP["App"]
    end

    subgraph "Runtime & Storage Space"
        LR -->|runs| EL["asyncio.AbstractEventLoop"]
        ENV -->|writes to| DB["db_path / LMDB Store"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
**Sources:** `[python/cocoindex/_internal/environment.py:40-194]()`

---

## 2. Explicit Settings and Environment Construction

Applications can either use a shared default environment or instantiate explicit, isolated environments via `Environment` and `EnvironmentBuilder`.

### Key Classes and Functions
* `EnvironmentBuilder`: Configures settings, context providers (`ContextProvider`), and exception handlers before environment creation `[python/cocoindex/_internal/environment.py:113-143]()`.
* `Environment`: Represents a live runtime instance bound to a specific configuration and database path `[python/cocoindex/_internal/environment.py:168-200]()`.

```python
import cocoindex as coco
import pathlib

# Create an explicit environment with a dedicated database path
env = coco.Environment(
    coco.Settings.from_env(db_path=pathlib.Path("./my_db.db")),
    name="production"
)
```

**Sources:** `[python/cocoindex/_internal/environment.py:113-143]()`, `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:15-33]()`

---

## 3. Event Loop and Threading Model (`_LoopRunner`)

Every `Environment` relies on a `_LoopRunner` to manage its asynchronous event loop and execution threads `[python/cocoindex/_internal/environment.py:40-111]()`.

### Implementation Details
* `_LoopRunner`: Encapsulates an `asyncio.AbstractEventLoop` and an optional daemon thread running it `[python/cocoindex/_internal/environment.py:40-54]()`.
* `ensure_running()`: Starts the loop on a dedicated daemon thread (`threading.Thread`) using an empty context via `contextvars.Context().run()`, preventing thread-local context leaks in free-threaded Python 3.14+ `[python/cocoindex/_internal/environment.py:64-91]()`.
* `create_new_running()`: Instantiates a new event loop, configures its default executor with `EmptyContextThreadPoolExecutor`, and runs it `[python/cocoindex/_internal/environment.py:100-110]()`.

**Sources:** `[python/cocoindex/_internal/environment.py:40-111]()`, `[python/tests/core/test_environment_loop.py:10-24]()`

---

## 4. Multi-Tenancy and Namespace Resolution

To prevent naming collisions and partition data across tenants sharing an application binary, CocoIndex uses `EnvironmentInfo` and app registries.

### App Registration and Registry Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        EI["EnvironmentInfo"] -->|owns| REG["_app_registry (WeakValueDictionary)"]
        REG -->|maps name to| APP["App"]
        ENV["Environment"] -->|references| EI
    end

    subgraph "Validation Logic"
        EI -->|register_app()| CHK{{"Name in _app_registry?"}}
        CHK -->|Yes| ERR["Raise ValueError"]
        CHK -->|No| OK["Store App Reference"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
* `EnvironmentInfo`: Tracks weak references to environments and maintains a thread-safe `_app_registry` (`WeakValueDictionary`) `[python/cocoindex/_internal/environment.py:158-173]()`.
* `register_app()`: Validates name uniqueness within the environment, raising a `ValueError` on conflicts `[python/cocoindex/_internal/environment.py:176-184]()`.

**Sources:** `[python/cocoindex/_internal/environment.py:158-190]()`, `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:91-120]()`

---

## 5. CLI Targeting and App Loading (`@env_name`)

The CocoIndex command-line interface supports querying and updating applications across multiple named environments using the `@env_name` specifier syntax `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:121-134]()`.

### Specifiers and Loading
* `load_user_app()`: Dynamically imports user application modules or file paths, ensuring package roots and relative imports resolve correctly `[python/cocoindex/user_app_loader.py:49-108]()`.
* CLI Specifier format: `file_path:app_name@env_name` (e.g., `cocoindex update ./multi_env.py:MyApp@alpha`) `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:130]()`.

**Sources:** `[python/cocoindex/user_app_loader.py:49-108]()`, `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:121-135]()`

---

## 6. Environment Closing, Garbage Collection, and Testing Patterns

Because environments hold open file locks on LMDB storage (`db_path`), explicit lifecycle management or garbage collection handling is required.

### Lifecycle Management
* `env.close()`: Waits for in-flight writes to finish and releases underlying database locks. Subsequent calls or operations on closed environments raise an exception `[python/tests/core/test_environment_close.py:75-82]()`.
* Free-threaded Python 3.14+ considerations: Worker threads spawned inside processing components or executor loops can hold references to components and environments, preventing automatic garbage collection until stopped or closed explicitly `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:61]()`.

```python
# Testing Isolation Pattern
def test_my_pipeline():
    env = coco.Environment(coco.Settings.from_env(db_path=pathlib.Path("./test.db")))
    try:
        app = coco.App(coco.AppConfig(name="TestApp", environment=env), my_main_fn)
        assert app.update_blocking() is not None
    finally:
        env.close()
```

**Sources:** `[python/cocoindex/_internal/environment.py:40-111]()`, `[python/tests/core/test_environment_close.py:59-91]()`, `[docs/src/content/docs/advanced_topics/multiple_environments.mdx:136-158]()`

---

# Page: Database Connection and Execution Options

# Database Connection and Execution Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/plans/rust-sdk-ergonomics.md](dev/plans/rust-sdk-ergonomics.md)
- [docs/src/content/docs/advanced_topics/concurrency_control.mdx](docs/src/content/docs/advanced_topics/concurrency_control.mdx)
- [docs/src/content/docs/common_resources/rate_limiting.mdx](docs/src/content/docs/common_resources/rate_limiting.mdx)
- [docs/src/data/docs-sidebar.ts](docs/src/data/docs-sidebar.ts)
- [docs/src/data/section-grids.ts](docs/src/data/section-grids.ts)
- [pyproject.toml](pyproject.toml)
- [python/cocoindex/_internal/batching.py](python/cocoindex/_internal/batching.py)
- [python/tests/core/test_concurrency_control.py](python/tests/core/test_concurrency_control.py)
- [python/tests/ops/test_sentence_transformer_embedder.py](python/tests/ops/test_sentence_transformer_embedder.py)
- [rust/core/src/engine/admission.rs](rust/core/src/engine/admission.rs)
- [rust/core/src/engine/environment.rs](rust/core/src/engine/environment.rs)
- [rust/core/src/engine/id_sequencer.rs](rust/core/src/engine/id_sequencer.rs)
- [rust/core/src/engine/runtime.rs](rust/core/src/engine/runtime.rs)
- [rust/core/src/inspect/db_inspect.rs](rust/core/src/inspect/db_inspect.rs)
- [rust/core/src/state_store/app_store.rs](rust/core/src/state_store/app_store.rs)
- [rust/core/src/state_store/mod.rs](rust/core/src/state_store/mod.rs)
- [rust/core/src/state_store/storage.rs](rust/core/src/state_store/storage.rs)
- [rust/core/src/state_store/txn.rs](rust/core/src/state_store/txn.rs)
- [rust/py/src/environment.rs](rust/py/src/environment.rs)
- [rust/py_utils/src/convert.rs](rust/py_utils/src/convert.rs)
- [rust/py_utils/src/error.rs](rust/py_utils/src/error.rs)
- [rust/py_utils/src/future.rs](rust/py_utils/src/future.rs)
- [rust/utils/src/batching.rs](rust/utils/src/batching.rs)
- [rust/utils/src/error.rs](rust/utils/src/error.rs)
- [uv.lock](uv.lock)

</details>



This page documents the configuration of the internal state storage (LMDB), connection parameters, execution options, and concurrency controls in CocoIndex. It covers tuning parameters for the embedded database, concurrency limits like `max_inflight_components`, environment overrides, and the underlying implementation of transaction batching and state persistence.

---

## Internal Storage: LMDB Tuning

CocoIndex uses **LMDB** (Lightning Memory-Mapped Database) to maintain incremental state, memoization data, and data lineage [rust/core/src/state_store/storage.rs:1-7](). The storage layer is managed by the `Storage` and `AppStore` classes in the Rust core.

### LMDB Configuration Fields

The `StorageSettings` struct (aliased as `EnvironmentSettings`) defines how the LMDB environment is initialized [rust/core/src/state_store/storage.rs:106-113]().

| Field | Type | Default | Environment Variable | Description |
|-------|------|---------|----------------------|-------------|
| `db_path` | `PathBuf` | `None` | `COCOINDEX_DB` | Root directory for storage [rust/core/src/state_store/storage.rs:108](). |
| `lmdb_max_dbs` | `u32` | `1024` | `COCOINDEX_LMDB_MAX_DBS` | Maximum number of named databases (sub-tables) [rust/core/src/state_store/storage.rs:109-110](). |
| `lmdb_map_size` | `usize` | `4 GiB` (`0x1_0000_0000`) | `COCOINDEX_LMDB_MAP_SIZE` | Maximum size of the memory map [rust/core/src/state_store/storage.rs:25](), [rust/core/src/state_store/storage.rs:111-112](). |

### Implementation Details

**Automatic Map Resizing**:
CocoIndex implements automatic resizing of the LMDB map via `is_map_full` and storage resizing routines [rust/core/src/state_store/storage.rs:153-169](). When a write transaction fails with `MDB_MAP_FULL`, the `TxnRunner` acquires a coordinator write guard, doubles the `map_size`, calls `env.resize`, and retries the entire batch [rust/core/src/state_store/storage.rs:164-169]().

**Page Size Alignment**:
LMDB requires `map_size` to be a multiple of the system page size. The engine uses `align_map_size_to_page` to automatically round up user-provided values to the correct alignment (e.g., 4 KiB on Linux, 16 KiB on Apple Silicon) [rust/core/src/state_store/storage.rs:93-100]().

**Two-Phase Read Transaction Strategy**:
To handle slot contention and `MDB_READERS_FULL` errors across standalone read methods and streaming inspections, the engine uses a two-phase retry strategy in `AppStore::read_txn` [rust/core/src/state_store/app_store.rs:101-131]():
1. **Phase 1**: Short retry (3s) with exponential backoff for transient concurrency [rust/core/src/state_store/app_store.rs:116-121]().
2. **Phase 2**: Call `env.clear_stale_readers()` to reclaim slots from crashed processes, then retry indefinitely [rust/core/src/state_store/app_store.rs:122-129]().

```mermaid
graph TB
    subgraph "Code Entity Space: Storage & AppStore"
        Storage["Storage struct\n[rust/core/src/state_store/storage.rs:116]"]
        StorageSettings["StorageSettings struct\n[rust/core/src/state_store/storage.rs:107]"]
        AppStore["AppStore struct\n[rust/core/src/state_store/app_store.rs:50]"]
        AlignMap["align_map_size_to_page()\n[rust/core/src/state_store/storage.rs:93]"]
        ReadTxnFn["AppStore::read_txn()\n[rust/core/src/state_store/app_store.rs:101]"]
    end

    StorageSettings -->|"configures"| Storage
    Storage -->|"creates"| AppStore
    StorageSettings -->|"aligns via"| AlignMap
    AppStore -->|"opens RoTxn via"| ReadTxnFn
```

Sources: [rust/core/src/state_store/storage.rs:93-113](), [rust/core/src/state_store/storage.rs:153-169](), [rust/core/src/state_store/app_store.rs:50-131]()

---

## Concurrency Controls and Inflight Components

Execution options control the degree of parallelism, component admission, and resource utilization during pipeline execution.

### Concurrency Control Parameters

- `max_inflight_components`: Configured via `AppConfig`, this restricts the maximum number of processing components executing concurrently within an application [python/tests/core/test_concurrency_control.py:118-123]().
- `COCOINDEX_MAX_INFLIGHT_COMPONENTS`: Environment variable fallback used when `AppConfig` does not explicitly set `max_inflight_components` [python/tests/core/test_concurrency_control.py:200-202]().
- **Default Limit**: If neither is specified, a default limit of `1024` concurrent components applies [python/tests/core/test_concurrency_control.py:183-185]().

### Deadlock Prevention and Parent-Child Lending

A parent component maintains its admission slot while waiting for its children, but lends its slot to one child at a time [python/tests/core/test_concurrency_control.py:1-6](). This hierarchical admission protocol ensures that deeply nested component hierarchies (e.g., root $\to$ child $\to$ grandchild) never deadlock, even when constrained by a strict quota like `max_inflight_components=1` [python/tests/core/test_concurrency_control.py:167-176]().

Sources: [python/tests/core/test_concurrency_control.py:1-176](), [python/tests/core/test_concurrency_control.py:200-220]()

---

## Transaction Batching and Concurrency Management

To maximize database write throughput and prevent writer lock contention, CocoIndex aggregates concurrent writes through a shared batching mechanism [rust/core/src/state_store/storage.rs:120-142]().

```mermaid
graph TB
    subgraph "Code Entity Space: Batching & Execution"
        App["App struct\n[rust/core/src/engine/app.rs]"]
        Environment["Environment struct\n[rust/core/src/engine/environment.rs:38]"]
        StorageInner["StorageInner struct\n[rust/core/src/state_store/storage.rs:120]"]
        Batcher["Batcher<TxnRunner>\n[rust/core/src/state_store/storage.rs:122]"]
        WriteTxn["WriteTxn struct\n[rust/core/src/state_store/txn.rs]"]
    end

    App -->|"uses"| Environment
    Environment -->|"owns"| StorageInner
    StorageInner -->|"drives"| Batcher
    Batcher -->|"coalesces into"| WriteTxn
```

**Batching Mechanics**:
The `StorageInner` struct bundles a thread-safe `Batcher<TxnRunner>` which coalesces multiple concurrent write requests into a single underlying `heed::RwTxn` [rust/core/src/state_store/storage.rs:120-142](). Bodies within a batch are executed sequentially inside the shared write transaction, amortizing fsync overhead across multiple component updates [rust/core/src/state_store/app_store.rs:77-83]().

Sources: [rust/core/src/state_store/storage.rs:116-142](), [rust/core/src/state_store/app_store.rs:77-83]()

---

## Rate Limiting and Execution Guardrails

Rate limiting and throttling options allow connectors and transformation functions (such as LLM embedding providers or remote API queries) to respect upstream rate limits.

- **Rate Limiters**: Integrated into the `Context` and execution flow, rate limiters prevent excessive request rates across processing components [docs/src/data/docs-sidebar.ts:59]().
- **Exception and Deadline Handling**: Execution options work in tandem with cooperative cancellation (`Error::cancelled`) and timeouts (`DeadlineExceeded`) to ensure stuck or slow database connections and execution tasks do not leak resources [rust/utils/src/error.rs:60-71](), [rust/py_utils/src/error.rs:8-135]().

Sources: [rust/utils/src/error.rs:60-71](), [rust/py_utils/src/error.rs:8-135](), [docs/src/data/docs-sidebar.ts:59]()

---

# Page: CLI and Development Tools

# CLI and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/cli.mdx](docs/src/content/docs/cli.mdx)
- [python/cocoindex/__init__.py](python/cocoindex/__init__.py)
- [python/cocoindex/_internal/inspect_api.py](python/cocoindex/_internal/inspect_api.py)
- [python/cocoindex/cli.py](python/cocoindex/cli.py)
- [python/tests/cli/test_cli.py](python/tests/cli/test_cli.py)
- [rust/py/src/inspect.rs](rust/py/src/inspect.rs)

</details>



This page provides an overview of CocoIndex's command-line interface, search APIs, development environment, agent tooling, benchmarking suites, and testing infrastructure. The CLI and associated developer utilities bridge the gap between Python-defined data pipelines and the underlying Rust execution engine.

For detailed command references, see [Command Line Interface](#10.1). For search integration, see [Query Handlers and Search APIs](#10.2). For local environment setup, see [Development Environment Setup](#10.3). For AI coding agent integration, see [Agent Tooling and Skills](#10.4). For performance evaluation, see [Benchmarks](#10.5). For testing layouts, see [Testing Infrastructure](#10.6).

## CLI Architecture and Operations

The CocoIndex CLI is implemented using `click` in [python/cocoindex/cli.py](), providing a unified entry point for interacting with the core engine, managing the LMDB state, and controlling the lifecycle of indexing applications.

```mermaid
graph TB
    subgraph "Python CLI [python/cocoindex/cli.py]"
        CLI["cocoindex CLI"]
        LoadEnv["load_dotenv()"]
        AppSpec["_parse_app_target()"]
        Loader["load_user_app()"]
        Wrapper["_run_async_cmd()"]
    end

    subgraph "Rust Core [_internal.core]"
        ResetCancel["_core.reset_global_cancellation()"]
        CancelAll["_core.cancel_all()"]
    end

    CLI --> LoadEnv
    LoadEnv --> AppSpec
    AppSpec --> Loader
    Loader --> Wrapper
    Wrapper --> ResetCancel
    Wrapper -- "SIGINT (Ctrl+C)" --> CancelAll
```

Sources: [python/cocoindex/cli.py:41-93](), [python/cocoindex/cli.py:109-155]()

The CLI supports app specifiers in the format `module_or_path[:app_name[@env_name]]` [python/cocoindex/cli.py:109-118]() and provides core lifecycle commands: `init`, `ls`, `show`, `update` (including `--live`, `--reset`, `--full-reprocess`, `--preview`), and `drop` [docs/src/content/docs/cli.mdx:55-197](). For complete details, see [Command Line Interface](#10.1).

Sources: [python/cocoindex/cli.py:109-155](), [docs/src/content/docs/cli.mdx:55-197]()

## Search APIs and Query Handlers

Beyond data ingestion and transformation, CocoIndex supports exposing search and query interfaces over indexed target data. Query handlers allow developers to implement custom search endpoints (such as vector similarity search or keyword lookup) that integrate cleanly with application frontends.

For implementation patterns, `QueryOutput`, and query handler protocols, see [Query Handlers and Search APIs](#10.2).

Sources: [python/cocoindex/_internal/inspect_api.py:1-172]()

## Development Environment and Developer Tooling

Local development combines Python dependency management via `uv` with Rust extension compilation via `maturin`. Automated quality checks are enforced through pre-commit hooks and testing scripts.

```mermaid
graph LR
    subgraph "Development Stack"
        UV["uv package manager"]
        Maturin["maturin develop"]
        Precommit["pre-commit / prek"]
        CargoTest["dev/run_cargo_test.sh"]
    end

    UV --> Maturin
    Maturin --> Precommit
    Precommit --> CargoTest
```

Sources: [.pre-commit-config.yaml:1-122](), [dev/run_cargo_test.sh:1-76]()

For step-by-step instructions on setting up the local environment, Docker Compose services, and running examples, see [Development Environment Setup](#10.3).

Sources: [.pre-commit-config.yaml:1-122](), [dev/run_cargo_test.sh:1-76]()

## Agent Tooling, Benchmarks, and Testing

CocoIndex includes specialized tooling for AI coding assistants, performance regression suites, and comprehensive testing frameworks across the hybrid codebase:
- **Agent Integration**: Conventions and playbooks in `dev/agent-skills/`, `.claude` hooks, and symlinks for AI coding assistants [python/tests/cli/test_cli.py:1-69](). For details, see [Agent Tooling and Skills](#10.4).
- **Benchmarks**: Performance suites in `benchmarks/` covering file summarization, entity resolution, and state store read operations [python/tests/cli/test_cli.py:1-69](). For details, see [Benchmarks](#10.5).
- **Testing Infrastructure**: Organized test suites in `python/tests/` (core, connectors, ops, cli, internal, resources) and Rust integration tests [python/tests/cli/test_cli.py:1-1064](). For details, see [Testing Infrastructure](#10.6).

Sources: [python/tests/cli/test_cli.py:1-69]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/cli.mdx](docs/src/content/docs/cli.mdx)
- [python/cocoindex/__init__.py](python/cocoindex/__init__.py)
- [python/cocoindex/_internal/inspect_api.py](python/cocoindex/_internal/inspect_api.py)
- [python/cocoindex/cli.py](python/cocoindex/cli.py)
- [python/cocoindex/user_app_loader.py](python/cocoindex/user_app_loader.py)
- [python/tests/cli/test_cli.py](python/tests/cli/test_cli.py)
- [rust/py/src/inspect.rs](rust/py/src/inspect.rs)

</details>



This document provides a comprehensive technical reference for the CocoIndex command-line interface (CLI). The CLI is the primary tool for managing applications, performing incremental updates, and inspecting the state of indexed data.

## Overview

The CocoIndex CLI provides a unified interface for managing the complete lifecycle of data processing apps. All commands are invoked through the `cocoindex` executable and accept an application target specifying which Python module or file contains the app definitions.

The CLI is built using the `click` library [python/cocoindex/cli.py:8]() and leverages `asyncio` for non-blocking execution of the Rust core engine. It supports graceful cancellation via a global cancellation token shared with the Rust layer [python/cocoindex/cli.py:60-76]().

**Command Structure:**

```bash
cocoindex [COMMAND] [APP_TARGET] [OPTIONS]
```

The CLI implements five primary commands:
- `init` - Initialize a new CocoIndex project [docs/src/content/docs/cli.mdx:86-110]().
- `ls` - List apps defined in a module and their persistence status [python/cocoindex/cli.py:168-183]().
- `show` - Display detailed information about an app's components and paths [python/cocoindex/cli.py:241-285]().
- `update` - Execute the app's processing logic to synchronize targets [python/cocoindex/cli.py:321-382]().
- `drop` - Remove an app's state and clean up associated targets [python/cocoindex/cli.py:384-428]().

Sources: [python/cocoindex/cli.py:1-35](), [docs/src/content/docs/cli.mdx:8-51]()

## Application Specifier Format

Most commands require an `APP_TARGET` specifier to identify the Python module and specific app instance. The specifier follows a hierarchical format:

```
module_or_path[:app_name[@env_name]]
```

| Component | Description | Example |
| :--- | :--- | :--- |
| `module_or_path` | File path (`./main.py`) or installed module name (`myapp`). | `./main.py` |
| `app_name` | The specific `App` instance name defined in the module. | `./main.py:app2` |
| `env_name` | The name of the environment to use (if multiple exist). | `./main.py:app2@alpha` |

**Parsing Logic:**
- If only `module_or_path` is provided and it contains exactly one app, that app is auto-selected [python/cocoindex/cli.py:129-155]().
- If multiple apps exist in a module, the `:app_name` suffix is required for commands like `update` or `drop` [python/tests/cli/test_cli.py:173-177]().
- The `@env_name` suffix allows targeting specific `Environment` configurations defined within the same module [python/cocoindex/cli.py:137-143]().

Sources: [python/cocoindex/cli.py:101-156](), [docs/src/content/docs/cli.mdx:14-28]()

## Environment and Variable Loading

The CLI automatically manages environment variables and runtime settings:

1.  **Dotenv Loading**: It uses `python-dotenv` to find and load a `.env` file starting from the current directory [python/cocoindex/cli.py:9]().
2.  **Database Path**: The default database path is determined by `get_default_db_path()`, typically `cocoindex.db` unless overridden by the `COCOINDEX_DB` environment variable [python/cocoindex/cli.py:24]().
3.  **Module Loading**: The `load_user_app` function handles importing user code. It ensures the module is correctly added to `sys.modules` and can be resolved by the engine [python/cocoindex/cli.py:11]().
4.  **Logging**: Log levels are configured via `COCOINDEX_LOG_LEVEL`, defaulting to `WARNING` [python/cocoindex/cli.py:47-52]().

Sources: [python/cocoindex/cli.py:41-53](), [docs/src/content/docs/cli.mdx:29-51]()

## Command Reference

### ls - List Apps

Lists all apps defined in the specified module, grouped by their associated `Environment`.

**Syntax:**
```bash
cocoindex ls [APP_TARGET]
```

**Persistence Indicators:**
- **`[+]`**: Indicates the app exists in the Python code but has no state persisted in the database [python/cocoindex/cli.py:208]().
- **No suffix**: Indicates the app is already initialized and has state in the current environment [python/cocoindex/cli.py:206]().

Sources: [python/cocoindex/cli.py:158-212](), [docs/src/content/docs/cli.mdx:113-137]()

---

### update - Synchronize Targets

The `update` command is the core execution entry point. It runs the app's processing components to bring targets (databases, filesystems) to the desired state.

**Syntax:**
```bash
cocoindex update APP_TARGET [OPTIONS]
```

**Options:**
| Option | Description |
| :--- | :--- |
| `--live`, `-L` | Start the app in live mode, monitoring sources for continuous updates [python/cocoindex/cli.py:345](). |
| `--reset` | Drop the app's state and targets before performing the update [python/cocoindex/cli.py:343](). |
| `--full-reprocess` | Force reprocessing of all components, ignoring memoized results [python/cocoindex/cli.py:344](). |
| `--preview` | Compute target actions without applying them [python/cocoindex/cli.py:346](). |

Sources: [python/cocoindex/cli.py:321-382](), [docs/src/content/docs/cli.mdx:169-197]()

---

### show - Inspect App Structure

Provides a detailed view of an app's internal structure, specifically its `StablePath` hierarchy and target state versions.

**Syntax:**
```bash
cocoindex show APP_TARGET [STABLE_PATH] [OPTIONS]
```

**Options:**
| Option | Description |
| :--- | :--- |
| `--tree` | Display the component hierarchy as a tree structure [python/cocoindex/cli.py:255](). |
| `--long`, `-l` | Display detailed multi-line information [python/cocoindex/cli.py:256](). |
| `--fingerprints` | Show target-state paths as raw fingerprints instead of readable keys [python/cocoindex/cli.py:259](). |

This command uses `query_stable_path_details` and `iter_stable_paths` to traverse the components mounted within the app [python/cocoindex/cli.py:25-33]().

Sources: [python/cocoindex/cli.py:241-319](), [docs/src/content/docs/cli.mdx:139-167]()

---

### drop - Cleanup State

Removes the persistent state for an app from the internal database and triggers the `drop` lifecycle for all mounted target connectors.

**Syntax:**
```bash
cocoindex drop APP_TARGET [OPTIONS]
```

**Options:**
| Option | Description |
| :--- | :--- |
| `--force`, `-f` | Skip the confirmation prompt [python/cocoindex/cli.py:393](). |

Sources: [python/cocoindex/cli.py:384-428](), [docs/src/content/docs/cli.mdx:57-84]()

## Implementation Details

### Graceful Cancellation

The CLI implements a two-stage cancellation process to ensure data integrity during shutdown. It uses `_core.cancel_all()` to signal the Rust engine.

Title: "CLI Graceful Cancellation Flow"
```mermaid
sequenceDiagram
    participant U as "User (Ctrl+C)"
    participant C as "CLI (_run_async_cmd)"
    participant R as "Rust Core (_core.cancel_all)"
    participant A as "Asyncio Loop"

    U->>C: "SIGINT (First)"
    C->>R: "Trigger Global Cancellation"
    R-->>A: "Stop scheduling new tasks"
    A->>A: "Wait for in-flight tasks to checkpoint"
    A-->>C: "Normal exit"
    
    Note over U,C: "If second Ctrl+C received"
    U->>C: "SIGINT (Second)"
    C->>C: "signal.SIG_DFL (Kill Immediately)"
```

Sources: [python/cocoindex/cli.py:60-94]()

### Natural Language to Code Entity Space

The following diagrams bridge the CLI concepts to specific code entities.

Title: "App Discovery and Loading Mapping"
```mermaid
graph TD
    subgraph "CLI Space"
        Input["APP_TARGET Specifier"]
    end

    subgraph "Code Entity Space (user_app_loader.py)"
        Load["load_user_app()"]
        Import["importlib.import_module"]
    end

    subgraph "Code Entity Space (cli.py)"
        Parse["_parse_app_target()"]
        Spec["AppSpecifier (NamedTuple)"]
    end

    Input --> Parse
    Parse --> Spec
    Spec --> Load
    Load --> Import
```

Sources: [python/cocoindex/cli.py:101-156](), [python/cocoindex/cli.py:11]()

Title: "State Inspection Flow Mapping"
```mermaid
graph LR
    subgraph "CLI Command"
        Show["show command"]
    end

    subgraph "Python Inspect API (cocoindex.inspect)"
        Iter["iter_stable_paths"]
        Detail["get_stable_path_detail"]
    end

    subgraph "Rust PyO3 Layer (inspect.rs)"
        PyIter["PyStablePathInfoAsyncIterator"]
        PyDetail["PyStablePathDetail"]
    end

    subgraph "Rust Core Engine"
        DBInspect["db_inspect::list_stable_paths"]
    end

    Show --> Iter
    Show --> Detail
    Iter --> PyIter
    Detail --> PyDetail
    PyIter --> DBInspect
    PyDetail --> DBInspect
```

Sources: [python/cocoindex/cli.py:25-33](), [rust/py/src/inspect.rs:117-156](), [rust/py/src/inspect.rs:209-227]()

### Target State Representation
The CLI handles `StablePath` and `TargetStatePath` for inspection. `StablePath` represents the logical hierarchy [rust/py/src/stable_path.rs:112-114](), while `TargetStatePath` is the fingerprint-based physical path used for reconciliation [rust/core/src/state/target_state_path.rs:8-9]().

Sources: [rust/py/src/stable_path.rs:112-157](), [rust/core/src/state/target_state_path.rs:1-76]()

---

# Page: Query Handlers and Search APIs

# Query Handlers and Search APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/amazon_s3_embedding/README.md](examples/amazon_s3_embedding/README.md)
- [examples/entire_session_search/README.md](examples/entire_session_search/README.md)
- [examples/entire_session_search/main.py](examples/entire_session_search/main.py)
- [examples/image_search/README.md](examples/image_search/README.md)
- [examples/image_search_colpali/README.md](examples/image_search_colpali/README.md)
- [examples/oci_object_storage_embedding/README.md](examples/oci_object_storage_embedding/README.md)
- [examples/paper_metadata/README.md](examples/paper_metadata/README.md)
- [examples/postgres_source/.env](examples/postgres_source/.env)
- [examples/postgres_source/.env.example](examples/postgres_source/.env.example)
- [examples/postgres_source/README.md](examples/postgres_source/README.md)
- [examples/postgres_source/prepare_source_data.sql](examples/postgres_source/prepare_source_data.sql)
- [examples/sec_edgar_analytics/.env.example](examples/sec_edgar_analytics/.env.example)
- [examples/sec_edgar_analytics/.gitignore](examples/sec_edgar_analytics/.gitignore)
- [examples/sec_edgar_analytics/README.md](examples/sec_edgar_analytics/README.md)
- [examples/sec_edgar_analytics/docker-compose.yml](examples/sec_edgar_analytics/docker-compose.yml)
- [examples/sec_edgar_analytics/download.py](examples/sec_edgar_analytics/download.py)
- [examples/sec_edgar_analytics/main.py](examples/sec_edgar_analytics/main.py)
- [examples/sec_edgar_analytics/pyproject.toml](examples/sec_edgar_analytics/pyproject.toml)
- [examples/sec_edgar_analytics/search.py](examples/sec_edgar_analytics/search.py)

</details>



Query handlers provide a standardized way to define custom retrieval logic over the data indexed by a CocoIndex application. They bridge the gap between the processed target states (such as relational tables, vector stores, and hybrid indexes) and the end-user applications or search frontends that need to query, search, or aggregate that data.

## Purpose and Scope

In CocoIndex, the primary data pipeline transforms source data into structured target states. Query handlers allow developers to:
- Define a standard interface for semantic search, keyword search, or hybrid analytical queries.
- Expose these functions via the `cocoindex` CLI or embedded within production-ready HTTP API servers (such as FastAPI frontends).
- Maintain consistent data access patterns by resolving logical target names and leveraging shared resources provisioned in the application lifespan.

Sources: [python/cocoindex/_internal/app.py:52-142](), [python/cocoindex/_internal/environment.py:182-210]()

## Defining Query Handlers

Query handlers are registered using query decorator interfaces exposed by the application framework. They mark specific asynchronous functions as entry points for external queries.

### Data Structures and Contract Types

The interface between the query handler and the runtime is governed by core data containers:

| Class | Description |
|-------|-------------|
| `QueryOutput` | The primary container for query results, holding a list of result items and optional execution metadata. |
| `QueryInfo` | Contains execution metadata such as the embedding vector generated for the user's search query. |
| `QueryHandlerResultFields` | Metadata specifying which fields in the result schema represent vector embeddings or relevance scores. |

Sources: [python/cocoindex/_internal/app.py:184-214]()

## Query Execution Flow

The following diagram details how a query request travels from user input in the Natural Language Space down through the CLI or HTTP server into the internal application components and target backends.

Title: Query Invocation Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        USER_INPUT["User Query: 'Find relevant documents'"]
    end

    subgraph "Code Entity Space (CLI / API)"
        CLI["cocoindex.cli:run_cli"]
        SERVER["CocoIndex HTTP Server"]
    end

    subgraph "Code Entity Space (Application Logic)"
        APP["cocoindex._internal.app:App"]
        HANDLER["Query Handler Function"]
        ENV["cocoindex._internal.environment:Environment"]
    end

    subgraph "Storage Space"
        DB[("Target Backend e.g. Postgres / Qdrant")]
    end

    USER_INPUT --> CLI
    USER_INPUT --> SERVER
    CLI --> APP
    SERVER --> APP
    APP --> HANDLER
    HANDLER --> ENV
    ENV -- "SQL or Vector Search" --> DB
    DB -- "Raw Results" --> HANDLER
    HANDLER -- "QueryOutput" --> CLI
```

Sources: [python/cocoindex/cli.py:44-68](), [python/cocoindex/_internal/app.py:52-142](), [python/cocoindex/_internal/environment.py:182-210]()

## Implementing Search Patterns

Search frontends implemented on top of CocoIndex pipelines (such as image search, entire session search, or SEC EDGAR analytics) rely on specific search patterns:

- **Vector Similarity Search**: Embedding incoming query text using the same embedding model instance shared via the execution context, followed by distance calculations against vector indices (e.g., pgvector cosine distance or Qdrant point search).
- **Hybrid Search**: Combining vector similarity with full-text search (inverted indices) using ranking algorithms like Reciprocal Rank Fusion (RRF) directly inside database targets like Apache Doris or PostgreSQL.
- **Context and Resource Sharing**: Handlers access database connection pools and embedding models via `coco.use_context()` initialized during app setup, avoiding redundant resource initialization.

Sources: [python/cocoindex/_internal/environment.py:102-111](), [python/cocoindex/_internal/environment.py:224-225]()

## Invoking Queries via CLI

The CLI offers direct interaction with query handlers during development and inspection phases.

### APP_TARGET Specification

The CLI uses an `APP_TARGET` locator string format (e.g., `path/to/file.py:app_name@env_name`) to discover the target application module and environment configuration.

Sources: [python/cocoindex/cli.py:109-155]()

### Execution and Cancellation Handling

When a query or update command runs through the CLI, helper routines wrap execution to manage signals safely:
1. **Graceful Cancellation**: Intercepting termination signals (such as `Ctrl+C`) to invoke underlying cancellation routines in the engine.
2. **Global State Management**: Resetting cancellation tokens prior to invocation.

Sources: [python/cocoindex/cli.py:60-79]()

### Result Inspection

Developers can utilize inspection tools like `cocoindex show` to inspect registered stable paths and target schemas prior to executing queries.

Sources: [python/cocoindex/cli.py:25-33]()

## Internal Registry and Lifespan

Query handlers are registered within the `App` instance registry. When execution is triggered, the runtime ensures that the environment lifespan hooks have executed, provisioning necessary context providers and database pools.

Title: System Entity Mapping

```mermaid
graph LR
    subgraph "System Concepts"
        ENTRY_POINT["Query Entry Point"]
        REGISTRY["Handler Registry"]
        CONTEXT["Resource Context"]
    end

    subgraph "Code Entities"
        DECORATOR["Query Handler Decorator"]
        APP_CLASS["cocoindex._internal.app:App"]
        CTX_PROV["cocoindex._internal.environment:ContextProvider"]
    end

    ENTRY_POINT --- DECORATOR
    REGISTRY --- APP_CLASS
    CONTEXT --- CTX_PROV
```

Sources: [python/cocoindex/_internal/app.py:184-214](), [python/cocoindex/_internal/environment.py:86-116](), [python/cocoindex/_internal/api.py:79-91]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [dev/README.md](dev/README.md)
- [dev/generate_cli_docs.py](dev/generate_cli_docs.py)
- [dev/neo4j.yaml](dev/neo4j.yaml)
- [dev/run_cargo_test.sh](dev/run_cargo_test.sh)
- [dev/run_cargo_test_sdk_features.sh](dev/run_cargo_test_sdk_features.sh)
- [examples/product_recommendation/.gitignore](examples/product_recommendation/.gitignore)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/connectors/test_postgres_source.py](python/tests/connectors/test_postgres_source.py)
- [python/tests/connectors/test_postgres_target.py](python/tests/connectors/test_postgres_target.py)
- [ruff.toml](ruff.toml)
- [rust/sdk/cocoindex/src/connectors/iggy.rs](rust/sdk/cocoindex/src/connectors/iggy.rs)
- [rust/sdk/cocoindex/src/ops/code.rs](rust/sdk/cocoindex/src/ops/code.rs)
- [rust/sdk/cocoindex/src/resources/fs.rs](rust/sdk/cocoindex/src/resources/fs.rs)

</details>



## Purpose and Scope

This page provides a comprehensive guide for setting up a local development environment for CocoIndex. It covers local dependency management with `uv`, building the PyO3-based Rust extension via `maturin develop`, executing tests with custom environment configuration scripts like `dev/run_cargo_test.sh`, running the strict pre-commit hook suite via `prek`, managing Docker-backed integration tests, and generating CLI documentation.

Sources: [AGENTS.md:1-48](), [.pre-commit-config.yaml:1-136](), [dev/run_cargo_test.sh:1-79]()

## Prerequisites and System Requirements

Local development of CocoIndex requires a mixed toolchain spanning Rust, Python, and packaging utilities.

| Tool | Version / Requirement | Purpose |
|------|-----------------------|---------|
| **Rust** | Latest stable (with cargo) | Compiles core engine components (`rust/core`) and PyO3 bindings (`rust/py`) [AGENTS.md:13-19]() |
| **Python** | 3.11 - 3.14 | Executes the Python package layer (`python/cocoindex`), type checking, and tests [AGENTS.md:20-21]() |
| **uv** | Latest | Fast Python package manager and virtual environment runner [AGENTS.md:8-8]() |
| **prek** | Latest (via `uv tool install prek`) | Local test runner executing `.pre-commit-config.yaml` hook suites [AGENTS.md:32-32]() |
| **Docker** | Running daemon (optional) | Required for testcontainers during integration testing (`postgres`, `neo4j`, etc.) [python/tests/conftest.py:19-35]() |

Sources: [AGENTS.md:8-37](), [python/tests/conftest.py:19-35]()

## Initial Repository Setup

To configure the workspace for active development:

1. Clone the repository and initialize the Python virtual environment using `uv`:
   ```bash
   git clone https://github.com/cocoindex-io/cocoindex.git
   cd cocoindex
   uv sync
   ```
2. Build and install the Rust extension module into the active virtual environment in editable mode:
   ```bash
   uv run maturin develop
   ```
   This compiles the workspace crates under `rust/` and makes `cocoindex._internal.core` importable to Python [AGENTS.md:13-14]().
3. Install the pre-commit hook runner `prek` to enforce code standards:
   ```bash
   uv tool install prek
   prek run --all-files
   ```

Sources: [AGENTS.md:8-47](), [.pre-commit-config.yaml:1-136]()

## Development Environment Architecture

The following diagram illustrates how source code components interact with build tools, test runners, and pre-commit validation gates to produce the final extension modules and documentation artifacts.

```mermaid
graph TB
    subgraph "SourceCodeSpace"
        rust_core["rust/core"]
        rust_py["rust/py"]
        python_cocoindex["python/cocoindex"]
        cli_py["python/cocoindex/cli.py"]
    end
    
    subgraph "BuildAndRuntimeTools"
        maturin["maturin develop"]
        uv_run["uv run"]
        cargo_test["cargo test"]
    end
    
    subgraph "PrekQualityGates"
        cargo_fmt["cargo-fmt"]
        ruff_hook["ruff-check"]
        mypy_check["mypy-check"]
        pytest_hook["pytest"]
        gen_docs["generate-cli-docs"]
    end
    
    subgraph "ArtifactSpace"
        ext_module["cocoindex._internal.core"]
        cli_mdx["docs/src/content/docs/cli.mdx"]
    end
    
    rust_core --> maturin
    rust_py --> maturin
    python_cocoindex --> maturin
    maturin --> ext_module
    
    cli_py --> gen_docs
    gen_docs --> cli_mdx
    
    cargo_fmt --> rust_core
    ruff_hook --> python_cocoindex
    mypy_check --> python_cocoindex
    pytest_hook --> uv_run
```

**Development Environment Architecture**: Bridges natural language workspace descriptions to concrete code paths (`rust/core`, `rust/py`, `python/cocoindex`) managed by `maturin develop` and validated by `prek` hooks.

Sources: [.pre-commit-config.yaml:34-136](), [AGENTS.md:61-103]()

## Development Workflow and Pre-commit Hooks (`prek`)

CocoIndex uses `prek` to run quality gates defined in `.pre-commit-config.yaml`. Because Python linting rules are tightly version-pinned, developers should invoke hooks via `prek` rather than standalone tool binaries [AGENTS.md:24-36]().

### Hook Suite Reference

| Hook ID | Target Files | Entry Point / Command | Role |
|---|---|---|---|
| `cargo-fmt` | `types: [rust]` | `cargo fmt` | Enforces Rust code formatting [.pre-commit-config.yaml:34-41]() |
| `ruff-check` / `ruff-format` | Python files | `ruff` (pinned version) | Lints and formats Python sources [.pre-commit-config.yaml:43-50]() |
| `mypy-check` | `python/`, `examples/`, `benchmarks/` | `uv run mypy` | Static type verification [.pre-commit-config.yaml:57-64]() |
| `maturin-develop` | `rust/`, `python/`, `Cargo.toml` | `./dev/run_maturin_develop.sh` | Rebuilds extension when Rust/Python interfaces change [.pre-commit-config.yaml:66-71]() |
| `cargo-test` | `rust/` | `./dev/run_cargo_test.sh` | Executes Rust workspace tests with embedded Python support [.pre-commit-config.yaml:73-78]() |
| `pytest` | Python files | `uv run pytest python/` | Executes Python unit tests [.pre-commit-config.yaml:119-125]() |
| `generate-cli-docs` | `python/cocoindex/cli.py` | `uv run python dev/generate_cli_docs.py` | Regenerates Click command documentation [.pre-commit-config.yaml:127-136]() |

Sources: [.pre-commit-config.yaml:34-136](), [AGENTS.md:24-48]()

## Testing Infrastructure and Scripts

### Rust Testing with Embedded Python (`run_cargo_test.sh`)

Running Rust tests that exercise PyO3 bindings requires access to the Python standard library, site-packages, and local package paths within the embedded interpreter. The `dev/run_cargo_test.sh` script automates this environment initialization:

1. Discovers the Python executable (`.venv/bin/python`, `COCOINDEX_PYTHON`, or system interpreter) [dev/run_cargo_test.sh:10-22]().
2. Inspects `sys.base_prefix` to configure `PYTHONHOME` [dev/run_cargo_test.sh:26-26]().
3. Computes `PYTHONPATH` by querying `sysconfig` for stdlib/platstdlib paths, adding site-packages, and appending the local `python/` directory [dev/run_cargo_test.sh:28-59]().
4. Invokes `uv run cargo test` with the constructed environment [dev/run_cargo_test.sh:75-79]().

Sources: [dev/run_cargo_test.sh:1-79]()

### Python Test Execution and Container Management (`conftest.py`)

Python tests under `python/tests/` use `pytest` and often rely on Docker containers via `testcontainers` (e.g., PostgreSQL targets and sources). 

* **Docker Daemon Probing**: `python/tests/conftest.py` checks if a Docker daemon is reachable via `docker.from_env().ping()` [python/tests/conftest.py:19-35]() to gracefully skip container-dependent tests on environments lacking a daemon (such as macOS GitHub runners).
* **Pre-pulling Images**: During test collection (`pytest_collection_finish`), `python/tests/conftest.py` inspects `requires_docker` markers across collected items and pre-pulls required images (e.g., `postgres:16-alpine`, `pgvector/pgvector:pg16`) to prevent per-test timeout failures caused by cold registry pulls [python/tests/conftest.py:92-144]().
* **Test Isolation**: Fixtures like `pg_env` in `python/tests/connectors/test_postgres_target.py` spin up module-scoped database containers and function-scoped connection pools (`asyncpg.create_pool`) [python/tests/connectors/test_postgres_target.py:144-177]().

Sources: [python/tests/conftest.py:1-192](), [python/tests/connectors/test_postgres_target.py:144-177](), [python/tests/connectors/test_postgres_source.py:105-125]()

## Automated Documentation Generation Pipeline

Command-line interface documentation is automatically synchronized with implementation through a documentation generation script.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        cli_py["python/cocoindex/cli.py"]
    end
    
    subgraph "ScriptProcessing"
        gen_script["dev/generate_cli_docs.py"]
        clean_fn["clean_usage_line()"]
        escape_fn["escape_html_tags()"]
        format_opts["format_options_section()"]
    end
    
    subgraph "ArtifactSpace"
        cli_mdx["docs/src/content/docs/cli.mdx"]
    end
    
    cli_py --> gen_script
    gen_script --> clean_fn
    clean_fn --> escape_fn
    escape_fn --> format_opts
    format_opts --> cli_mdx
```

**Documentation Generation Flow**: Maps `python/cocoindex/cli.py` Click definitions through `dev/generate_cli_docs.py` transformation routines (`clean_usage_line`, `escape_html_tags`, `format_options_section`) to output MDX documentation at `docs/src/content/docs/cli.mdx`.

Sources: [dev/generate_cli_docs.py:1-136](), [dev/README.md:7-37]()

## AI Coding Agent Integration

CocoIndex maintains dedicated resources for coding agents (such as Claude Code and Cursor) to ensure adherence to internal conventions and the v1 programming model:

* **`AGENTS.md`**: Provides agent-optimized instructions covering build commands (`uv run maturin develop`), test suites (`cargo test`, `uv run pytest python/`), and codebase directory layouts [AGENTS.md:1-103]().
* **Contributor Playbooks**: Located in `dev/agent-skills/`, offering task-specific playbooks for common development operations, symlinked into `.agents/skills/` for local agent discovery [docs/src/content/docs/getting_started/ai_coding_agents.mdx:26-26]().

Sources: [AGENTS.md:1-103](), [docs/src/content/docs/getting_started/ai_coding_agents.mdx:1-48]()

---

# Page: Agent Tooling and Skills

# Agent Tooling and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/docs-build-check.sh](.claude/hooks/docs-build-check.sh)
- [.claude/hooks/docs-build-run.sh](.claude/hooks/docs-build-run.sh)
- [.claude/hooks/py-typecheck-flag.sh](.claude/hooks/py-typecheck-flag.sh)
- [.claude/hooks/py-typecheck-run.sh](.claude/hooks/py-typecheck-run.sh)
- [.claude/settings.json](.claude/settings.json)
- [CLAUDE.md](CLAUDE.md)
- [context7.json](context7.json)
- [dev/agent-checks/docs-build-run.sh](dev/agent-checks/docs-build-run.sh)
- [dev/agent-checks/py-typecheck-run.sh](dev/agent-checks/py-typecheck-run.sh)
- [dev/agent-skills/cocoindex-diagrams/SKILL.md](dev/agent-skills/cocoindex-diagrams/SKILL.md)
- [dev/agent-skills/cocoindex-diagrams/assets/starter.astro](dev/agent-skills/cocoindex-diagrams/assets/starter.astro)
- [docs/src/content/docs/getting_started/ai_coding_agents.mdx](docs/src/content/docs/getting_started/ai_coding_agents.mdx)
- [docs/src/content/docs/getting_started/installation.mdx](docs/src/content/docs/getting_started/installation.mdx)
- [skills/cocoindex/SKILL.md](skills/cocoindex/SKILL.md)
- [skills/cocoindex/references/api_reference.md](skills/cocoindex/references/api_reference.md)
- [skills/cocoindex/references/connectors.md](skills/cocoindex/references/connectors.md)
- [skills/cocoindex/references/patterns.md](skills/cocoindex/references/patterns.md)
- [skills/cocoindex/references/setup_database.md](skills/cocoindex/references/setup_database.md)
- [skills/cocoindex/references/setup_project.md](skills/cocoindex/references/setup_project.md)

</details>



CocoIndex provides a robust suite of tools, conventions, and integrations designed to support AI coding agents (such as Claude Code, Cursor, and GitHub Copilot). These mechanisms ensure that LLMs understand the declarative v1 mental model (`TargetState = Transform(SourceState)`), avoid deprecated pre-1.0 APIs, and execute automated validation checks during development.

---

## AI Agent Conventions (`AGENTS.md` and `CLAUDE.md`)

The repository root houses configuration files that instruct AI coding agents on build steps, testing protocols, and dependency management.

- **`AGENTS.md`**: Acts as the primary instruction manual for agents. It outlines the project's Python management via `uv`, Rust FFI bindings via `maturin`, and specific execution sequences depending on whether code modifications affect Rust or Python layers [AGENTS.md:1-54]().
- **`CLAUDE.md`**: Provides direct compatibility with Anthropic's Claude Code client by importing `AGENTS.md` [CLAUDE.md:1-3]().

**Sources:** `AGENTS.md`, `CLAUDE.md`

---

## Public CocoIndex Skill and Packaging (`skills/cocoindex/`)

The official skill package located in `skills/cocoindex/` bundles concise reference materials that teach coding agents how to construct valid CocoIndex v1 pipelines [docs/src/content/docs/getting_started/ai_coding_agents.mdx:8-11]().

### Skill Structure and References
- **`skills/cocoindex/SKILL.md`**: The core skill document defining core concepts, `@coco.fn`, `mount`/`use_mount`/`mount_each`, and target state declarations [skills/cocoindex/SKILL.md:1-120]().
- **`skills/cocoindex/references/api_reference.md`**: Detailed function decorators, mounting protocols, and context system usage [skills/cocoindex/references/api_reference.md:1-245]().
- **`skills/cocoindex/references/connectors.md`**: Implementation examples for PostgreSQL, SQLite, LanceDB, and Qdrant target and source configurations [skills/cocoindex/references/connectors.md:1-282]().
- **`skills/cocoindex/references/patterns.md`**: Common pipeline templates including file transformation and vector embedding workflows [skills/cocoindex/references/patterns.md:1-150]().

### Installation and Symlinking
Users can install the skill into their project environments via the `skills` CLI [docs/src/content/docs/getting_started/ai_coding_agents.mdx:22-28]():
```sh
npx skills add cocoindex-io/cocoindex
```
This installation writes files to `.agents/skills/cocoindex` (the universal convention for Cursor, Codex, and other agents) and symlinks them into `.claude/skills/cocoindex` for Claude Code [docs/src/content/docs/getting_started/ai_coding_agents.mdx:26-30]().

**Sources:** `skills/cocoindex/SKILL.md`, `docs/src/content/docs/getting_started/ai_coding_agents.mdx`, `skills/cocoindex/references/api_reference.md`

---

## `.claude` Hooks and Documentation Build Verification

To prevent AI coding agents from introducing broken links or rendering failures in documentation, CocoIndex integrates automated hooks within the `.claude/` directory.

### Hook Execution Flow
1. **Change Detection**: `.claude/hooks/docs-build-check.sh` acts as a post-tool-use hook. When an agent modifies any file under `docs/`, `skills/`, or example environments (`examples/*/.env`), it writes a flag file to `.claude/hooks/.docs-changed` [.claude/hooks/docs-build-check.sh:1-25]().
2. **Build Verification**: During the stop hook phase, `.claude/hooks/docs-build-run.sh` evaluates the flag and executes `dev/agent-checks/docs-build-run.sh` [.claude/hooks/docs-build-run.sh:1-19]().
3. **Build Script**: `dev/agent-checks/docs-build-run.sh` navigates to the `docs/` directory, checks hidden npm lockfile stamps, runs `npm ci --no-audit --no-fund`, and executes `npm run build` to validate the Astro site [dev/agent-checks/docs-build-run.sh:1-22]().

**Sources:** `.claude/hooks/docs-build-check.sh`, `.claude/hooks/docs-build-run.sh`, `dev/agent-checks/docs-build-run.sh`

---

## Contributor Playbooks (`dev/agent-skills/`)

For engineers and agents contributing directly to the CocoIndex codebase, specialized playbooks are stored under `dev/agent-skills/`.
- **Target Connector Playbooks**: Found in `dev/agent-skills/target-connector/`, these guide agents through implementing the `TargetHandler` protocol and reconciliation loops.
- **Diagram Generation Playbooks**: Located in `dev/agent-skills/cocoindex-diagrams/SKILL.md`, this skill teaches agents how to structure Mermaid diagrams following project visual standards (avoiding colors and mapping natural language to code entities).

**Sources:** `dev/agent-skills/cocoindex-diagrams/SKILL.md`, `AGENTS.md:91-92`

---

## Technical Data Flow: Agent Integration

The following diagrams bridge the natural language requirements space with the internal code entity space.

### Diagram: From Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Requirement: 'Add S3 Target'"]
        Agent["AI Coding Agent (Claude/Cursor)"]
    end

    subgraph "Skill and Context Layer"
        SkillMD["skills/cocoindex/SKILL.md"]
        ConnRef["skills/cocoindex/references/connectors.md"]
        Playbook["dev/agent-skills/target-connector/"]
    end

    subgraph "Code Entity Space"
        TargetHandler["TargetHandler Protocol"]
        BaseTarget["cocoindex.connectors.Target"]
        Maturin["maturin develop"]
    end

    UserReq --> Agent
    Agent -- "Reads" --> SkillMD
    Agent -- "Follows" --> Playbook
    Agent -- "Implements" --> TargetHandler
    Agent -- "Extends" --> BaseTarget
    Agent -- "Executes" --> Maturin
```
**Sources:** `skills/cocoindex/SKILL.md`, `AGENTS.md:13-14`, `docs/src/content/docs/getting_started/ai_coding_agents.mdx:14-20`

### Diagram: Documentation Check and Navigation Pipeline
```mermaid
graph LR
    subgraph "Agent Tooling Space"
        AgentMod["Agent Modifies Documentation"]
        CheckHook[".claude/hooks/docs-build-check.sh"]
    end

    subgraph "Validation Pipeline"
        RunHook[".claude/hooks/docs-build-run.sh"]
        BuildScript["dev/agent-checks/docs-build-run.sh"]
        NPMBuild["npm run build (Astro Site)"]
    end

    subgraph "Code Entity Space"
        AstroContent["docs/src/content/docs/"]
        SkillDir["skills/cocoindex/"]
    end

    AgentMod --> CheckHook
    CheckHook -- "Touches .docs-changed" --> RunHook
    RunHook --> BuildScript
    BuildScript --> NPMBuild
    AstroContent -. "Verified by" .-> NPMBuild
    SkillDir -. "Bundled with" .-> NPMBuild
```
**Sources:** `.claude/hooks/docs-build-check.sh`, `.claude/hooks/docs-build-run.sh`, `dev/agent-checks/docs-build-run.sh`

---

# Page: Benchmarks

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/entity_resolution/.env.example](benchmarks/entity_resolution/.env.example)
- [benchmarks/entity_resolution/.gitignore](benchmarks/entity_resolution/.gitignore)
- [benchmarks/entity_resolution/README.md](benchmarks/entity_resolution/README.md)
- [benchmarks/entity_resolution/benchmark.py](benchmarks/entity_resolution/benchmark.py)
- [benchmarks/entity_resolution/pyproject.toml](benchmarks/entity_resolution/pyproject.toml)
- [benchmarks/file_summarization/rust/Cargo.lock](benchmarks/file_summarization/rust/Cargo.lock)
- [examples/rust/audio_to_text/Cargo.lock](examples/rust/audio_to_text/Cargo.lock)
- [examples/rust/conversation_to_knowledge/Cargo.lock](examples/rust/conversation_to_knowledge/Cargo.lock)
- [examples/rust/csv_to_iggy/Cargo.lock](examples/rust/csv_to_iggy/Cargo.lock)
- [examples/rust/csv_to_kafka/Cargo.lock](examples/rust/csv_to_kafka/Cargo.lock)
- [examples/rust/files_to_sqlite/Cargo.lock](examples/rust/files_to_sqlite/Cargo.lock)
- [examples/rust/files_transform/Cargo.lock](examples/rust/files_transform/Cargo.lock)
- [examples/rust/kafka_consume/Cargo.lock](examples/rust/kafka_consume/Cargo.lock)
- [python/cocoindex/ops/entity_resolution/__init__.py](python/cocoindex/ops/entity_resolution/__init__.py)
- [python/cocoindex/ops/entity_resolution/llm_resolver.py](python/cocoindex/ops/entity_resolution/llm_resolver.py)
- [python/tests/ops/test_entity_resolution.py](python/tests/ops/test_entity_resolution.py)
- [python/tests/ops/test_llm_pair_resolver.py](python/tests/ops/test_llm_pair_resolver.py)
- [rust/sdk/cocoindex/Cargo.toml](rust/sdk/cocoindex/Cargo.toml)
- [rust/sdk/cocoindex/benches/state_store_read.rs](rust/sdk/cocoindex/benches/state_store_read.rs)

</details>



CocoIndex includes a suite of benchmarks designed to measure performance, verify incremental processing (memoization), evaluate state store read paths, and compare the execution overhead of the Python SDK versus the native Rust SDK. These benchmarks are located in the `benchmarks/` directory and `rust/sdk/cocoindex/benches/` directory.

Sources: [rust/sdk/cocoindex/benches/state_store_read.rs:1-26]()

---

## File Summarization Benchmark

The `file_summarization` benchmark simulates a realistic data pipeline: scanning a directory (codebase or documentation), splitting files into sections, performing CPU-intensive analysis on each section, and aggregating results into a collection-level summary.

### Implementation and Workload Profiles

The benchmark supports different scenarios and workload profiles to isolate performance characteristics.

| Profile | Analysis Rounds | Shingle Span | Focus |
| :--- | :--- | :--- | :--- |
| `io` | 1 | 1 | Measures overhead of file system walking and SDK-to-Engine communication. |
| `cpu` | 8 | 4 | Simulates heavy transformation logic (e.g., complex parsing or local LLM processing). |
| `mixed` | 2 | 2 | Balanced workload for general performance testing. |

Sources: [benchmarks/file_summarization/rust/src/main.rs:61-112]()

### Performance Phases

The benchmark is executed in four distinct phases to verify the efficiency of the incremental engine:

1. **Cold**: Initial run with an empty state. Every component must execute.
2. **Warm**: Re-run with no changes. The engine should hit memoization for all functions and skip all execution.
3. **Edit**: A small subset of files is modified. Only the affected files and their dependent aggregations should re-process.
4. **Shape**: The pipeline logic or output "shape" is changed (e.g., adding a new field to the summary). This verifies that logic fingerprinting correctly invalidates stale caches.

Sources: [benchmarks/file_summarization/rust/src/main.rs:114-123]()

### Rust vs. Python SDK Comparison

The benchmark implements identical logic in both the Rust SDK and Python SDK. This allows developers to measure the overhead of the PyO3 FFI layer and Python's async event loop compared to the native Rust implementation.

**Key Metrics Tracked:**
* **Batch Calls/Items**: Verifies that `coco.Batched` (Python) and `Batched` (Rust) correctly coalesce concurrent requests.
* **Memo Hits/Misses**: Tracked via `BenchMetrics` to ensure incremental processing is working as expected.
* **Wall Clock Time**: Total time for `app.run()` or `app.update()`.

Sources: [benchmarks/file_summarization/rust/src/main.rs:131-138]()

### Data Flow Diagram (Rust SDK)

This diagram shows how the Rust benchmark utilizes the `cocoindex` SDK entities to bridge Natural Language Space with Code Entity Space.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DS["Dataset (Files on Disk)"]
        SUM["Collection Summary (JSON)"]
    end

    subgraph "Code Entity Space (rust/sdk/cocoindex)"
        APP["App (app.rs)"]
        CTX["Ctx (ctx.rs)"]
        WALK["walk_dir (fs.rs)"]
        EXTRACT["extract_sections (main.rs)"]
        ANALYZE["analyze_section_cached (main.rs)"]
        SUMMARIZE["summarize_collection_cached (main.rs)"]
        BATCH["Batched (batched.rs)"]
        MEMO["cached_by_fingerprint (memo.rs)"]
    end

    DS --> WALK
    WALK --> CTX
    CTX -- "mount_each" --> EXTRACT
    EXTRACT -- "memoized" --> MEMO
    EXTRACT -- "returns Vec<SectionInput>" --> ANALYZE
    ANALYZE -- "uses" --> BATCH
    ANALYZE --> SUMMARIZE
    SUMMARIZE --> SUM
    
    APP -- "run()" --> CTX
```

Sources: [benchmarks/file_summarization/rust/src/main.rs:193-227](), [rust/sdk/cocoindex/src/ctx.rs:188-200](), [rust/sdk/cocoindex/src/batched.rs:59-66]()

---

## Entity Resolution Benchmark

The `entity_resolution` benchmark measures the performance and accuracy of the `resolve_entities` operation. It specifically tests the integration between embedding-based similarity search and LLM-based pair resolution.

### Components

1. **FAISS Indexing**: Measures the speed of candidate retrieval using `IndexFlatIP`.
2. **Pair Resolution**: Compares the latency of `LlmPairResolver` across different models (GPT-4o, Claude).
3. **Acyclic Graph Construction**: Verifies the overhead of maintaining the `_dedup` map and chain-walking to find canonical entities.

Sources: [python/cocoindex/ops/entity_resolution/__init__.py:124-217](), [python/cocoindex/ops/entity_resolution/llm_resolver.py:56-65]()

### Process Flow Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        ENT["Raw Entity Names"]
        MAP["ResolvedEntities Mapping"]
    end

    subgraph "Code Entity Space (python/cocoindex/ops/entity_resolution)"
        VEC["Embedder (resources/embedder.py)"]
        IDX["_CandidateIndex (__init__.py)"]
        RES["LlmPairResolver (llm_resolver.py)"]
        DET["_DecisionApplication (__init__.py)"]
    end

    ENT --> VEC
    VEC --> IDX
    IDX -- "Similarity Search" --> RES
    RES -- "PairDecision" --> DET
    DET -- "Update Dedup Map" --> MAP
```

Sources: [python/cocoindex/ops/entity_resolution/__init__.py:35-121](), [python/cocoindex/ops/entity_resolution/llm_resolver.py:93-128]()

---

## State Store Read Benchmarks (LMDB)

Criterion benchmarks for the state-store (LMDB) read and inspect paths are located in `rust/sdk/cocoindex/benches/state_store_read.rs`. These benchmarks measure performance against a store seeded by a real end-to-end noop app where components and target states are declared through public SDK APIs and committed by the engine.

### Benchmark Groups

1. **`detail_per_path`**: Per-path detail query, fresh read transaction + resolver per call (mirroring the current `show -l` shape). Serves as a baseline for transaction-scoped batching.
2. **`list_target_states`**: Full listing in a single transaction with one shared resolver.
3. **`detail_all_paths`**: Full-store detail queries comparing per-path shape versus streaming iterators sharing one transaction and resolver across paths.
4. **`resolver_prefix_sharing`**: Varies provider fanout and persisted-name availability (`TargetSegmentName` persistence).

Sources: [rust/sdk/cocoindex/benches/state_store_read.rs:1-26]()

### Key Functions and Modules

* `cocoindex_core::inspect::db_inspect::get_stable_path_detail_from_store`
* `cocoindex_core::inspect::db_inspect::spawn_stable_path_detail_iter`
* `cocoindex_core::inspect::db_inspect::spawn_target_state_iter`
* `cocoindex_core::state_store::AppStore`

Sources: [rust/sdk/cocoindex/benches/state_store_read.rs:37-41]()

---

## Running and Interpreting Results

### Rust SDK Benchmarks
To run the file summarization benchmark in Rust:
```bash
cargo run --release -- \
  --scenario codebase \
  --profile mixed \
  --dataset /path/to/data \
  --state /tmp/coco_bench \
  --phase cold
```

To run the state store read benchmarks:
```bash
cargo bench -p cocoindex --features bench-support --bench state_store_read
```

Sources: [rust/sdk/cocoindex/benches/state_store_read.rs:4-8](), [benchmarks/file_summarization/rust/src/main.rs:1-50]()

### Python SDK Benchmarks
To run the Python equivalent:
```bash
python benchmark.py \
  --scenario codebase \
  --profile mixed \
  --dataset /path/to/data \
  --phase cold
```

Sources: [benchmarks/entity_resolution/README.md]()

### Interpreting Metrics
The benchmarks output metrics including:
* `total_duration_ms`: Total execution time for the run.
* `engine_stats`: Internal stats from `UpdateStats`, tracking metrics such as additions, updates, and skipped steps (memo hits).
* `bench_metrics`: Custom metrics like batch items to verify coalescing efficiency.

Sources: [benchmarks/file_summarization/rust/src/main.rs:230-280]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [python/tests/cli/flat_target_app.py](python/tests/cli/flat_target_app.py)
- [python/tests/common/__init__.py](python/tests/common/__init__.py)
- [python/tests/common/inspect_utils.py](python/tests/common/inspect_utils.py)
- [python/tests/conftest.py](python/tests/conftest.py)
- [python/tests/connectors/test_postgres_source.py](python/tests/connectors/test_postgres_source.py)
- [python/tests/connectors/test_postgres_target.py](python/tests/connectors/test_postgres_target.py)
- [python/tests/core/test_app_drop.py](python/tests/core/test_app_drop.py)
- [python/tests/core/test_attachment_target_states.py](python/tests/core/test_attachment_target_states.py)
- [python/tests/core/test_component_memo.py](python/tests/core/test_component_memo.py)
- [python/tests/core/test_flat_target_states.py](python/tests/core/test_flat_target_states.py)
- [python/tests/core/test_function_memo.py](python/tests/core/test_function_memo.py)
- [python/tests/core/test_function_misc.py](python/tests/core/test_function_misc.py)
- [python/tests/core/test_ownership_transfer.py](python/tests/core/test_ownership_transfer.py)
- [python/tests/core/test_trivial_app.py](python/tests/core/test_trivial_app.py)
- [ruff.toml](ruff.toml)

</details>



The testing infrastructure of CocoIndex supports both the Python SDK and the Rust core engine. It ensures correctness across declarative data transformations, memoization, state reconciliation, and multi-system containerized connectors. This page documents the layout of the `python/tests/` directory, shared stubs and fixtures in `tests/common` and `conftest.py`, Rust integration tests, and connector testing patterns using `testcontainers`.

---

## 1. Python Test Suite Layout (`python/tests/`)

The Python test suite is organized into subdirectories mirroring the package architecture of the Python SDK and runtime components:

* `python/tests/core/`: Validates core framework mechanics, including execution graphs, `App` lifecycle (`app.update()`, `app.drop()`), function memoization (`@coco.fn(memo=True)`), component mounting (`coco.mount()`, `coco.use_mount()`), stable path mapping, and target state ownership transfer.
* `python/tests/connectors/`: Integration and unit tests for source and target connectors (e.g., PostgreSQL, Qdrant, local file system, Google Drive). Many connector tests use containerized services.
* `python/tests/ops/`: Tests for built-in operations like text chunking, language detection, and embedding integrations.
* `python/tests/cli/`: Validates command-line interface behavior, subcommands (`init`, `ls`, `show`, `update`, `drop`), and preview outputs.
* `python/tests/internal/`: Tests internal runtime primitives and serialization layers.
* `python/tests/resources/`: Tests resource data types such as `Chunk`, `FileLike`, and schema providers.

```mermaid
graph TD
    Root["python/tests/"] --> Core["core/ (Engine, Memo, App, Ownership)"]
    Root --> Connectors["connectors/ (Postgres, Qdrant, etc.)"]
    Root --> Ops["ops/ (Splitters, Embedders)"]
    Root --> CLI["cli/ (CLI Commands)"]
    Root --> Internal["internal/ (Serialization, Runtime)"]
    Root --> Resources["resources/ (Chunk, Schema)"]

    subgraph "Execution Gateways"
        Core --> Pytest["pytest python/"]
    end
    
    subgraph "Rust Integration"
        Cargo["cargo test"] --> RustCore["rust/core/"]
        Cargo --> RustPy["rust/py/"]
    end
```
Sources: [AGENTS.md:98-99](), [python/tests/core/test_ownership_transfer.py:1-21](), [python/tests/connectors/test_postgres_target.py:1-7]()

---

## 2. Shared Fixtures, Conftest, and Common Utilities

Global test configuration, async debugging flags, serialization strictness, and Docker orchestration hooks are defined in `python/tests/conftest.py`.

### Conftest Configuration (`python/tests/conftest.py`)
* **Asyncio Debug**: Enables `PYTHONASYNCIODEBUG=1` globally `[python/tests/conftest.py:15]()`.
* **Strict Serialization**: Activates `enable_strict_serialize()` to catch unpickleable or malformed memo objects early `[python/tests/conftest.py:16]()`.
* **Docker Pre-pulling**: Inspects test items for the `requires_docker` marker and pre-pulls required container images before test collection finishes (`_pull_missing_docker_images`) to prevent timeouts during test execution `[python/tests/conftest.py:92-144]()`.
* **Testcontainers Ryuk Retry**: Implements `_install_testcontainers_reaper_retry()` with exponential backoff to handle port-mapping race conditions during container startup on platforms like macOS `[python/tests/conftest.py:169-192]`.

### Common Test Utilities (`python/tests/common/`)
* **Environment Creation**: `common.create_test_env(__file__)` provisions isolated database paths and namespaces per test module `[python/tests/core/test_ownership_transfer.py:21]()`.
* **Target State Stubs**: `tests/common/target_states.py` provides deterministic in-memory and mock target state stores (`GlobalDictTarget`, `DictsTarget`, `AsyncGlobalDictTarget`) with metric collection (`Metrics`, `AtMost`) to verify upsert, delete, and sink counts without external dependencies `[python/tests/core/test_flat_target_states.py:8-13]`, `[python/tests/core/test_function_memo.py:11-15]`.

```mermaid
sequenceDiagram
    participant Pytest as "pytest Session"
    participant Conftest as "conftest.py"
    participant Docker as "Docker Daemon"
    participant Test as "Test Case"

    Pytest->>Conftest: pytest_configure & pytest_collection_finish
    Conftest->>Docker: _is_docker_available() & _pull_missing_docker_images()
    Note over Conftest,Docker: Pre-pulls required images (e.g. pgvector/pgvector:pg16)
    Docker-->>Conftest: Images ready
    Pytest->>Test: Run test item (e.g., test_postgres_target.py)
    Test->>Conftest: Load fixtures (environment, connection pools)
    Test->>Test: Execute pipeline update / assertions
```
Sources: [python/tests/conftest.py:1-192](), [python/tests/common/__init__.py:1-3]()

---

## 3. Rust Integration and Unit Tests

In addition to Python-level tests, the codebase contains extensive Rust tests across workspace crates under `rust/`.

* **Execution Commands**: Rust unit and integration tests are run via `cargo test` [AGENTS.md:19](). Core engine logic, fingerprinting, memoization rules, and PyO3 bindings are verified here.
* **Workspace Crates**:
  * `rust/core/`: Core transformation engine, execution lifecycle, fingerprinting, and LMDB state storage.
  * `rust/py/`: PyO3 bindings bridging Python and Rust execution.
  * `rust/sdk/`: Native Rust SDK (`cocoindex` crate) and proc-macros (`cocoindex_macros`) [AGENTS.md:77-79]().
* **Cross-Language Verification**: Changes to `rust/core` require running `cargo check --workspace --all-targets` to ensure type safety and API compatibility across both Python bindings and the Rust SDK [AGENTS.md:59]().

Sources: [AGENTS.md:16-19](), [AGENTS.md:65-80]()

---

## 4. Connector Test Patterns and Testcontainers

Connectors that interact with external databases or services rely heavily on `testcontainers` to spin up isolated, ephemeral service instances during test execution.

### PostgreSQL Target Test Pattern (`python/tests/connectors/test_postgres_target.py`)
1. **Module-scoped Container Fixture**: `pg_dsn()` starts a `PostgresContainer` running `pgvector/pgvector:pg16` once per module, yielding a connection DSN [python/tests/connectors/test_postgres_target.py:144-153]().
2. **Function-scoped Pool Fixture**: `pg_env()` initializes an `asyncpg.Pool` bound to the test's event loop and injects it into the test environment's context provider via `coco_env.context_provider.provide(_PG_DB_KEY, pool)` [python/tests/connectors/test_postgres_target.py:166-176]().
3. **Markers & Skips**: Tests are guarded with `pytest.mark.skipif` for missing optional dependencies and `pytest.mark.requires_docker` for environment capability checks [python/tests/connectors/test_postgres_target.py:53-62]().

```mermaid
graph LR
    Test["test_postgres_target.py"] --> Marker["pytest.mark.requires_docker('pgvector/pgvector:pg16')"]
    Marker --> Check["Conftest Docker Daemon Check"]
    Check -->|Available| StartCont["PostgresContainer (testcontainers)"]
    StartCont --> Pool["asyncpg.create_pool(pg_dsn)"]
    Pool --> Context["coco_env.context_provider.provide()"]
    Context --> RunTest["Execute Pipeline with PgTableSource / Target"]
```
Sources: [python/tests/connectors/test_postgres_target.py:36-62](), [python/tests/connectors/test_postgres_target.py:144-178](), [python/tests/connectors/test_postgres_source.py:27-48]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/components/Foot.astro](docs/src/components/Foot.astro)
- [docs/src/components/Toc.astro](docs/src/components/Toc.astro)
- [docs/src/components/examples/ExampleCard.astro](docs/src/components/examples/ExampleCard.astro)
- [docs/src/data/docs-meta.json](docs/src/data/docs-meta.json)
- [docs/src/data/examples.ts](docs/src/data/examples.ts)
- [docs/src/data/review-meta.ts](docs/src/data/review-meta.ts)
- [examples/amazon_s3_embedding/pyproject.toml](examples/amazon_s3_embedding/pyproject.toml)
- [examples/code_embedding/pyproject.toml](examples/code_embedding/pyproject.toml)
- [examples/conversation_to_knowledge/README.md](examples/conversation_to_knowledge/README.md)
- [examples/docs_to_knowledge_graph/pyproject.toml](examples/docs_to_knowledge_graph/pyproject.toml)
- [examples/gdrive_text_embedding/pyproject.toml](examples/gdrive_text_embedding/pyproject.toml)
- [examples/image_search/pyproject.toml](examples/image_search/pyproject.toml)
- [examples/manuals_llm_extraction/pyproject.toml](examples/manuals_llm_extraction/pyproject.toml)
- [examples/paper_metadata/pyproject.toml](examples/paper_metadata/pyproject.toml)
- [examples/patient_intake_extraction_baml/pyproject.toml](examples/patient_intake_extraction_baml/pyproject.toml)
- [examples/patient_intake_extraction_dspy/pyproject.toml](examples/patient_intake_extraction_dspy/pyproject.toml)
- [examples/pdf_embedding/pyproject.toml](examples/pdf_embedding/pyproject.toml)
- [examples/postgres_source/pyproject.toml](examples/postgres_source/pyproject.toml)
- [examples/product_recommendation/pyproject.toml](examples/product_recommendation/pyproject.toml)
- [examples/text_embedding/pyproject.toml](examples/text_embedding/pyproject.toml)
- [examples/text_embedding_lancedb/pyproject.toml](examples/text_embedding_lancedb/pyproject.toml)
- [examples/text_embedding_qdrant/pyproject.toml](examples/text_embedding_qdrant/pyproject.toml)

</details>



This page provides a high-level overview of the example projects available in the CocoIndex repository. These examples demonstrate the framework's capabilities in building incremental data pipelines for AI applications, ranging from simple text embedding to complex multimodal search, knowledge graph extraction, streaming integrations, and native Rust SDK applications.

For implementation details, see the respective child pages.

## Example Structure and Organization

CocoIndex examples are self-contained projects located in the `examples/` directory. Each example typically includes a `main.py` defining the pipeline logic using the `coco.App` and `@coco.fn` abstractions, and a `pyproject.toml` for dependency management. Metadata for the documentation site is coordinated via `docs/src/data/examples.ts`.

| Component | Purpose | Location |
|-----------|---------|----------|
| `main.py` | App definition, lifespan management, and processing logic | Root of example directory |
| `pyproject.toml` | Dependencies (e.g., `cocoindex[postgres,sentence_transformers]`) | Root of example directory |
| `examples.ts` | Frontend card metadata, categories, and tags for documentation | `docs/src/data/examples.ts` |

Sources: [examples/text_embedding/main.py:126-130](), [examples/code_embedding/pyproject.toml:1-12](), [docs/src/data/examples.ts:35-51]()

## Use Case Categories

### Text and Code Embedding
These examples demonstrate how to walk local directories, chunk content using the `RecursiveSplitter`, and generate embeddings for semantic search. The `code_embedding` example specifically utilizes syntax-aware chunking by detecting languages via `detect_code_language`.
*   **Key Entities:** `RecursiveSplitter`, `SentenceTransformerEmbedder`, `localfs.walk_dir`, `detect_code_language`.
*   **For details, see [Text and Code Embedding](#11.1).**

Sources: [examples/code_embedding/main.py:29-30](), [examples/code_embedding/main.py:91-106](), [examples/text_embedding/main.py:30-31]()

### PDF and Document Processing
Pipelines for converting unstructured documents into searchable formats. Examples use tools like `pypdf` or `Docling` to transform PDFs to Markdown before embedding and storing.
*   **Key Entities:** `FileLike`, `Docling` (via `DocumentConverter`), `postgres.TableTarget`.
*   **For details, see [PDF and Document Processing](#11.2).**

Sources: [examples/pdf_embedding/main.py:55-70](), [examples/pdf_embedding/pyproject.toml:11-12](), [examples/paper_metadata/pyproject.toml:11-13]()

### Knowledge Graph and Structured Extraction
These examples focus on extracting structured data (Pydantic models) or building relationships between entities using LLMs and tools like DSPy, BAML, or Instructor.
*   **Key Entities:** `IdGenerator`, `pydantic.BaseModel`, `instructor`, `litellm`.
*   **For details, see [Knowledge Graph and Structured Extraction](#11.3).**

Sources: [examples/paper_metadata/pyproject.toml:12-13](), [examples/manuals_llm_extraction/pyproject.toml:9-11](), [docs/src/data/examples.ts:102-117]()

### Cloud Storage and Streaming Integration
Demonstrates ingestion from remote sources like Google Drive, Amazon S3, OCI Object Storage, Azure Blob, and Kafka or Iggy streaming topics. These pipelines often utilize `live=True` for real-time synchronization.
*   **Key Entities:** `google_drive.GoogleDriveSource`, `amazon_s3.S3Source`, `KafkaSource`.
*   **For details, see [Cloud Storage and Streaming Integration](#11.4).**

Sources: [examples/gdrive_text_embedding/main.py:116-121](), [examples/amazon_s3_embedding/main.py:1-10](), [docs/src/data/examples.ts:153-159]()

### Image Search and Multimodal
Advanced pipelines for non-textual data, including CLIP-based image search, multi-vector retrieval using ColPali, face recognition, and audio-to-text transcription.
*   **Key Entities:** `qdrant.CollectionTarget`, `SentenceTransformerEmbedder`.
*   **For details, see [Image Search and Multimodal](#11.5).**

Sources: [examples/image_search/pyproject.toml:9-12](), [examples/image_search/main.py:1-15](), [docs/src/data/examples.ts:146-151]()

### Advanced Pipeline Patterns
Covers complex scenarios like database-to-database synchronization (`postgres_source`), entire session search, file transformations, SEC Edgar analytics, product recommendations, and deploying CocoIndex apps within FastAPI for production use.
*   **Key Entities:** `postgres.PgTableSource`, `coco.App`.
*   **For details, see [Advanced Pipeline Patterns](#11.6).**

Sources: [examples/postgres_source/main.py:1-10](), [examples/text_embedding/main.py:126-130](), [docs/src/data/examples.ts:191-199]()

### Rust SDK Examples
Native Rust implementations of common pipelines in `examples/rust/`, mirroring Python SDK capabilities and demonstrating pure Rust pipeline definitions using the Rust SDK and macro crates.
*   **For details, see [Rust SDK Examples](#11.7).**

Sources: [docs/src/data/docs-meta.json:1-276]()

## Bridging Natural Language to Code Space

The following diagrams map the conceptual "Natural Language" requirements to the specific "Code Entities" used in the examples.

### Data Ingestion and Transformation
This diagram shows how high-level ingestion requests map to specific CocoIndex classes and functions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        walk[""Watch my local folder""]
        chunk[""Split text by paragraphs""]
        embed[""Generate vectors""]
    end

    subgraph "Code Entity Space"
        LocalFS[""localfs.walk_dir(live=True)""]
        Splitter[""RecursiveSplitter()""]
        STEmbedder[""SentenceTransformerEmbedder()""]
    end

    walk --> LocalFS
    chunk --> Splitter
    embed --> STEmbedder
```

Sources: [examples/text_embedding/main.py:47-49](), [examples/text_embedding/main.py:117-122](), [examples/code_embedding/main.py:29-30]()

### Target State Reconciliation
This diagram illustrates how a declaration in Python results in a state change in the external database via target state reconciliation.

```mermaid
graph TD
    subgraph "Python App Logic"
        row_def[""DocEmbedding(dataclass)""]
        decl[""table.declare_row()""]
    end

    subgraph "Rust Engine & Connectors"
        reconcile[""TargetState Reconciliation""]
        pg_target[""postgres.TableTarget""]
    end

    subgraph "External Storage"
        db[""PostgreSQL / pgvector""]
    end

    row_def --> decl
    decl --> reconcile
    reconcile --> pg_target
    pg_target --> db
```

Sources: [examples/text_embedding/main.py:62-70](), [examples/text_embedding/main.py:72-88](), [examples/text_embedding/main.py:104-114]()

## Common Patterns Across Examples

### Lifespan and Resource Provisioning
Most examples use the `@coco.lifespan` decorator to manage external connections (like database pools) and provide them to the environment via `builder.provide()`.

```python
@coco.lifespan
async def coco_lifespan(builder: coco.EnvironmentBuilder) -> AsyncIterator[None]:
    async with asyncpg.create_pool(DATABASE_URL) as pool:
        builder.provide(PG_DB, pool)
        yield
```

Sources: [examples/text_embedding/main.py:52-59](), [examples/code_embedding/main.py:61-69]()

### Incremental Processing with Memoization
The `@coco.fn(memo=True)` decorator is used extensively to skip reprocessing files that haven't changed.

```python
@coco.fn(memo=True)
async def process_file(file: FileLike, table: postgres.TableTarget[DocEmbedding]) -> None:
    text = await file.read_text()
    # ... transformation logic ...
```

Sources: [examples/text_embedding/main.py:91-95](), [examples/code_embedding/main.py:91-95]()

---

# Page: Text and Code Embedding

# Text and Code Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/example-posts/amazon-s3-embedding.md](docs/src/content/example-posts/amazon-s3-embedding.md)
- [docs/src/content/example-posts/audio-to-text.md](docs/src/content/example-posts/audio-to-text.md)
- [docs/src/content/example-posts/entire-session-search.md](docs/src/content/example-posts/entire-session-search.md)
- [docs/src/content/example-posts/files-transform.md](docs/src/content/example-posts/files-transform.md)
- [docs/src/content/example-posts/image-search-colpali.md](docs/src/content/example-posts/image-search-colpali.md)
- [docs/src/content/example-posts/paper-metadata.md](docs/src/content/example-posts/paper-metadata.md)
- [docs/src/content/example-posts/patient-intake-baml.md](docs/src/content/example-posts/patient-intake-baml.md)
- [docs/src/content/example-posts/patient-intake-dspy.md](docs/src/content/example-posts/patient-intake-dspy.md)
- [docs/src/content/example-posts/postgres-source.md](docs/src/content/example-posts/postgres-source.md)
- [docs/src/content/example-posts/text-embedding-qdrant.md](docs/src/content/example-posts/text-embedding-qdrant.md)
- [docs/src/content/example-posts/text-embedding-turbopuffer.md](docs/src/content/example-posts/text-embedding-turbopuffer.md)
- [examples/amazon_s3_embedding/main.py](examples/amazon_s3_embedding/main.py)
- [examples/code_embedding/README.md](examples/code_embedding/README.md)
- [examples/code_embedding/main.py](examples/code_embedding/main.py)
- [examples/code_embedding_lancedb/main.py](examples/code_embedding_lancedb/main.py)
- [examples/gdrive_text_embedding/README.md](examples/gdrive_text_embedding/README.md)
- [examples/gdrive_text_embedding/main.py](examples/gdrive_text_embedding/main.py)
- [examples/hn_trending_topics/main.py](examples/hn_trending_topics/main.py)
- [examples/manuals_llm_extraction/README.md](examples/manuals_llm_extraction/README.md)
- [examples/paper_metadata/main.py](examples/paper_metadata/main.py)
- [examples/pdf_embedding/README.md](examples/pdf_embedding/README.md)
- [examples/pdf_embedding/main.py](examples/pdf_embedding/main.py)
- [examples/postgres_source/main.py](examples/postgres_source/main.py)
- [examples/text_embedding/README.md](examples/text_embedding/README.md)
- [examples/text_embedding/main.py](examples/text_embedding/main.py)
- [examples/text_embedding_lancedb/.env](examples/text_embedding_lancedb/.env)
- [examples/text_embedding_lancedb/README.md](examples/text_embedding_lancedb/README.md)
- [examples/text_embedding_lancedb/main.py](examples/text_embedding_lancedb/main.py)
- [examples/text_embedding_lancedb/markdown_files/rfc8259.md](examples/text_embedding_lancedb/markdown_files/rfc8259.md)
- [examples/text_embedding_qdrant/README.md](examples/text_embedding_qdrant/README.md)
- [examples/text_embedding_qdrant/main.py](examples/text_embedding_qdrant/main.py)

</details>



This document covers the text and code embedding examples in CocoIndex, demonstrating how to build semantic search indexes over textual content and source code. These examples showcase the fundamental patterns for creating RAG (Retrieval-Augmented Generation) pipelines using local embedding models and various vector database backends.

## Overview

The text and code embedding examples demonstrate CocoIndex's core indexing and incremental processing capabilities:

- **Code Embedding**: Indexes source code files (Python, Rust, TOML, Markdown) with language-aware chunking and line-range tracking [examples/code_embedding/main.py:1-11]().
- **Text Embedding**: Indexes plain text/markdown documents with recursive chunking and metadata extraction [examples/text_embedding/main.py:1-12]().
- **Vector Search**: Semantic search using `pgvector` (Postgres) [examples/text_embedding/main.py:138-166](), Qdrant [examples/text_embedding_qdrant/main.py:121-181](), or LanceDB [examples/text_embedding_lancedb/main.py:129-148]() backends.
- **Incremental Updates**: Leveraging CocoIndex's `memo=True` and `detect_change=True` features to minimize reprocessing when files or models change [examples/code_embedding/main.py:46-95]().
- **Cloud and PDF Sources**: Extensions for indexing Google Drive files [examples/gdrive_text_embedding/main.py:1-11](), Amazon S3 objects [examples/amazon_s3_embedding/main.py:1-11](), and PDF documents converted via `docling` [examples/pdf_embedding/main.py:1-12]().

Sources:
- [examples/code_embedding/main.py:1-11]()
- [examples/text_embedding/main.py:1-12]()
- [examples/text_embedding_qdrant/main.py:121-181]()
- [examples/text_embedding_lancedb/main.py:129-148]()
- [examples/gdrive_text_embedding/main.py:1-11]()
- [examples/amazon_s3_embedding/main.py:1-11]()
- [examples/pdf_embedding/main.py:1-12]()

## Core Architecture Pattern

The embedding examples follow a common lifecycle: providing shared resources via `coco.lifespan`, defining processing functions with `@coco.fn`, and declaring target states for vector databases.

**Diagram: Text/Code Embedding System Architecture**

```mermaid
graph TB
    subgraph "AppLifecycle"
        AppMain["app_main()"]
        Lifespan["coco_lifespan()"]
    end

    subgraph "ResourceLayer"
        PG_DB["PG_DB"]
        EMBEDDER["EMBEDDER"]
        IdGen["IdGenerator"]
    end

    subgraph "SourceLayer"
        LocalFS["localfs.walk_dir()"]
        GDrive["google_drive.GoogleDriveSource"]
        S3Source["amazon_s3.list_objects()"]
    end

    subgraph "ProcessingLayer"
        ProcFile["process_file()"]
        Splitter["RecursiveSplitter"]
        ProcChunk["process_chunk()"]
        EmbedCall["embed()"]
    end

    subgraph "TargetLayer"
        PGTarget["postgres.TableTarget"]
        QdrantTarget["qdrant.CollectionTarget"]
        LanceTarget["lancedb.TableTarget"]
    end

    Lifespan -->|builder.provide| PG_DB
    Lifespan -->|builder.provide| EMBEDDER
    
    AppMain --> LocalFS
    AppMain --> GDrive
    AppMain --> PGTarget
    
    LocalFS -->|coco.mount_each| ProcFile
    ProcFile --> Splitter
    Splitter -->|coco.map| ProcChunk
    
    ProcChunk -->|coco.use_context| EMBEDDER
    ProcChunk --> EmbedCall
    ProcChunk -->|declare_row| PGTarget
    ProcChunk -->|declare_point| QdrantTarget
    ProcChunk -->|declare_row| LanceTarget
```

Sources:
- [examples/code_embedding/main.py:61-137]()
- [examples/text_embedding/main.py:52-123]()
- [examples/text_embedding_qdrant/main.py:46-106]()
- [examples/text_embedding_lancedb/main.py:56-114]()

## Code Embedding Pipeline

The code embedding example demonstrates source code indexing with programming language detection and syntax-aware chunking using Tree-sitter.

### Resource Management and Change Detection
The pipeline uses `coco.ContextKey` to share the embedding model and database pool. The `EMBEDDER` key is marked with `detect_change=True`, meaning if the model name or configuration changes, CocoIndex will automatically trigger a re-index [examples/code_embedding/main.py:44-46]().

### Processing Logic
1.  **File Discovery**: `localfs.walk_dir` uses a `PatternFilePathMatcher` to include specific extensions (`.py`, `.rs`, `.toml`, `.md`, `.mdx`) while excluding build artifacts like `node_modules` or `target` [examples/code_embedding/main.py:122-134]().
2.  **Language Detection**: The `detect_code_language` function identifies the programming language from the file extension [examples/code_embedding/main.py:97]().
3.  **Syntax-Aware Chunking**: `RecursiveSplitter` uses the detected language to perform splits that respect code structures (e.g., function boundaries) rather than just character counts [examples/code_embedding/main.py:98-104]().
4.  **Deterministic ID Generation**: `IdGenerator.next_id(chunk.text)` ensures that the same code content results in the same primary key, facilitating idempotent updates [examples/code_embedding/main.py:81]().

**Diagram: Code Entity to Vector Space Mapping**

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        File["main.rs"]
        Chunk1["Chunk: fn main()"]
        Chunk2["Chunk: struct Config"]
    end

    subgraph "CocoIndexLogic"
        Detect["detect_code_language()"]
        Split["RecursiveSplitter.split()"]
        ProcChunk["process_chunk()"]
    end

    subgraph "VectorSpace"
        Row1["CodeEmbedding<br/>id: 123"]
        Row2["CodeEmbedding<br/>id: 456"]
    end

    File --> Detect
    Detect -->|'rust'| Split
    Split --> Chunk1
    Split --> Chunk2
    Chunk1 --> ProcChunk
    Chunk2 --> ProcChunk
    ProcChunk --> Row1
    ProcChunk --> Row2
```

Sources:
- [examples/code_embedding/main.py:44-134]()
- [examples/code_embedding/README.md:43-75]()
- [cocoindex/ops/text.py:48-49]()

## Text Embedding Variations

CocoIndex supports multiple backends for storing text embeddings, including Postgres (`pgvector`), Qdrant, LanceDB, and Turbopuffer.

### Postgres (pgvector)
The standard text embedding example uses `postgres.mount_table_target` to manage a table of `DocEmbedding` objects [examples/text_embedding/main.py:105-114]().
- **Schema Discovery**: `TableSchema.from_class(DocEmbedding)` automatically maps Python dataclasses to SQL tables [examples/text_embedding/main.py:109-112]().
- **Vector Indexing**: `target_table.declare_vector_index(column="embedding")` ensures an HNSW or IVFFlat index is created on the vector column [examples/text_embedding/main.py:115]().

### Qdrant
The Qdrant variant uses `qdrant.mount_collection_target` and `qdrant.PointStruct` to interface with the Qdrant vector database [examples/text_embedding_qdrant/main.py:93-99]().
- **Collection Schema**: `QdrantVectorDef` associates the vector dimension and distance metric with the `EMBEDDER` context [examples/text_embedding_qdrant/main.py:96-98]().
- **Point Declaration**: Instead of rows, the pipeline declares points with payloads containing the original text and metadata [examples/text_embedding_qdrant/main.py:65-75]().

### LanceDB
The LanceDB example uses `lancedb.connect_async` and `lancedb.mount_table_target` for a local, disk-based vector store [examples/text_embedding_lancedb/main.py:60-106]().
- **Table Target**: `lancedb.TableTarget` manages the Lance dataset and supports incremental upserts based on a primary key [examples/text_embedding_lancedb/main.py:100-106]().

Sources:
- [examples/text_embedding/main.py:105-115]()
- [examples/text_embedding_qdrant/main.py:65-99]()
- [examples/text_embedding_lancedb/main.py:60-106]()

## Specialized Embedding Pipelines

### PDF Processing
The `pdf_embedding` example uses `docling` to convert PDFs to Markdown before chunking [examples/pdf_embedding/main.py:1-12]().
- **GPU Runner**: The `pdf_to_markdown` function is decorated with `@coco.fn.as_async(runner=coco.GPU)` to offload the heavy parsing task to a dedicated runner [examples/pdf_embedding/main.py:67-70]().
- **Incremental Parsing**: Because `process_file` is marked `memo=True`, a PDF is only re-parsed if its content or the parsing code changes [examples/pdf_embedding/main.py:116-126]().

### Relational Data (Postgres Source)
The `postgres_source` example demonstrates embedding data directly from a relational table [examples/postgres_source/main.py:10-11]().
- **Source Connector**: `postgres.PgTableSource` fetches rows from a source database [examples/postgres_source/main.py:113-117]().
- **Derived Fields**: The pipeline computes a `total_value` and a combined description string before embedding [examples/postgres_source/main.py:85-87]().

Sources:
- [examples/pdf_embedding/main.py:1-12]()
- [examples/pdf_embedding/main.py:67-126]()
- [examples/postgres_source/main.py:10-11]()
- [examples/postgres_source/main.py:85-117]()

## Query and Search Implementation

While indexing is handled by the CocoIndex `App`, querying is typically implemented using the underlying client libraries for maximum performance and flexibility.

### Vector Similarity Search
Search is performed using distance operators or specialized search APIs:
- **Postgres**: Uses the `<=>` operator (cosine distance) in SQL [examples/code_embedding/main.py:161-175]().
- **Qdrant**: Uses `client.search` or `client.query_points` [examples/text_embedding_qdrant/main.py:152-180]().
- **LanceDB**: Uses `table.search(query_vec)` on the asynchronous table object [examples/text_embedding_lancedb/main.py:136-141]().

**Table: Comparison of Embedding Examples**

| Feature | Code Embedding | Text Embedding | Qdrant Embedding | LanceDB Embedding |
| :--- | :--- | :--- | :--- | :--- |
| **Source** | Local Files (Multi-lang) | Local Markdown | Local Markdown | Local Markdown |
| **Splitter** | `RecursiveSplitter` (syntax) | `RecursiveSplitter` (md) | `RecursiveSplitter` (md) | `RecursiveSplitter` (md) |
| **Target** | `postgres.TableTarget` | `postgres.TableTarget` | `qdrant.CollectionTarget` | `lancedb.TableTarget` |
| **Primary Key** | `id` (content hash) | `id` (content hash) | `id` (content hash) | `id` (content hash) |
| **Metadata** | `start_line`, `end_line` | `chunk_start`, `chunk_end` | `filename`, `text` | `chunk_start`, `text` |

Sources:
- [examples/code_embedding/main.py:51-175]()
- [examples/text_embedding/main.py:62-159]()
- [examples/text_embedding_qdrant/main.py:65-180]()
- [examples/text_embedding_lancedb/main.py:46-141]()

## Implementation Details

### Incremental Processing with `memo=True`
In `process_file`, the `@coco.fn(memo=True)` decorator ensures that if the source file (mtime/hash) and the function logic are unchanged, the whole file is skipped on the next run [examples/code_embedding/main.py:91]().

### Batching and Concurrency
CocoIndex automatically handles the concurrent execution of `process_chunk` across the items produced by `coco.map` [examples/code_embedding/main.py:106](). This allows for high-throughput embedding generation, especially when using GPU-accelerated models via `SentenceTransformerEmbedder`.

### Resource Sharing via Context
All examples utilize `builder.provide()` in the lifespan to make shared resources like `SentenceTransformerEmbedder` available to all processing components without manual prop-drilling [examples/code_embedding/main.py:61-69]().

Sources:
- [examples/code_embedding/main.py:61-107]()
- [examples/text_embedding/main.py:52-101]()
- [examples/pdf_embedding/main.py:83-127]()

---

# Page: PDF and Document Processing

# PDF and Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/example-posts/docs-to-knowledge-graph.md](docs/src/content/example-posts/docs-to-knowledge-graph.md)
- [docs/src/content/example-posts/image-search.md](docs/src/content/example-posts/image-search.md)
- [docs/src/content/example-posts/pdf-embedding.md](docs/src/content/example-posts/pdf-embedding.md)
- [examples/manuals_llm_extraction/main.py](examples/manuals_llm_extraction/main.py)
- [examples/multi_format_indexing/pyproject.toml](examples/multi_format_indexing/pyproject.toml)
- [examples/pdf_to_markdown/pyproject.toml](examples/pdf_to_markdown/pyproject.toml)

</details>



## Overview and Purpose

This document covers PDF and multi-format document processing in CocoIndex, including text extraction, visual document embedding, structured data extraction, and incremental indexing workflows. CocoIndex treats document processing as a declarative transformation from source data (such as local files or cloud object storage) to target state collections (such as vector databases and relational tables), managing file lifecycles, memoization, and GPU acceleration seamlessly.

Sources: [examples/manuals_llm_extraction/main.py:1-12](), [docs/src/content/example-posts/pdf-embedding.md:1-15]()

---

## PDF Processing Approaches and Document Resource Model

CocoIndex supports multiple strategies for processing PDF and document files:
1. **Text-to-Markdown Conversion**: Using `Docling` via `DocumentConverter` to extract clean Markdown preserving headings, tables, and reading order [examples/manuals_llm_extraction/main.py:52-65]().
2. **PDF Embedding & Chunking**: Recursive text splitting and vector generation stored in relational or vector stores [docs/src/content/example-posts/pdf-embedding.md:21-25]().
3. **Visual Document Indexing**: Handling multi-format indexing such as PDFs and images with specialized encoders [examples/multi_format_indexing/pyproject.toml:4-13]().
4. **Structured LLM Extraction**: Extracting typed Pydantic models from document content via `instructor` and `LiteLLM` [examples/manuals_llm_extraction/main.py:73-118]().

Documents are managed via the `FileLike` protocol, providing lazy metadata access and content caching.

```mermaid
graph TD
    subgraph "Code Entity Space"
        FL["FileLike [python/cocoindex/resources/file.py:56-69]"]
        FM["FileMetadata [python/cocoindex/resources/file.py:40-53]"]
        FP["FilePath [python/cocoindex/resources/file.py:221-233]"]
    end

    subgraph "Natural Language Space"
        Doc["DocumentPDFFile"]
        Meta["SizeMTimeETag"]
        Path["StoragePathURL"]
    end

    Doc --- FL
    Meta --- FM
    Path --- FP
    FL -->|"contains"| FM
    FL -->|"identifies via"| FP
```
**Diagram: Document Resource Model Bridging Code and Language Spaces**  
Sources: [python/cocoindex/resources/file.py:40-69](), [python/cocoindex/resources/file.py:221-233]()

---

## PDF-to-Markdown Pipeline and GPU Acceleration

The `pdf_to_markdown` conversion pipeline handles heavy parsing operations by routing synchronous operations to dedicated GPU/CPU runners using `@coco.fn.as_async(runner=coco.GPU)` [examples/manuals_llm_extraction/main.py:62-66]().

```mermaid
sequenceDiagram
    participant App as App [examples/manuals_llm_extraction/main.py:183]
    participant Walk as localfs.walk_dir [examples/manuals_llm_extraction/main.py:174]
    participant Mount as mount_each [examples/manuals_llm_extraction/main.py:180]
    participant Fn as pdf_to_markdown [examples/manuals_llm_extraction/main.py:62]
    participant Docling as DocumentConverter [examples/manuals_llm_extraction/main.py:52]
    participant Target as TableTarget [examples/manuals_llm_extraction/main.py:139]

    App->>Walk: "Scan manuals directory"
    Walk-->>App: "List of FileLike objects"
    App->>Mount: "Mount process_file for each file"
    loop For each PDF file
        Mount->>Fn: "Invoke pdf_to_markdown on file bytes"
        Fn->>Docling: "convert(DocumentStream)"
        Docling-->>Fn: "Markdown export string"
        Fn->>Target: "declare_row(ModuleRecord)"
    end
```
**Diagram: PDF to Markdown and Table Target Data Flow**  
Sources: [examples/manuals_llm_extraction/main.py:52-180]()

### Key Implementation Components
- **Caching Converter**: `@functools.cache` wraps `pdf_converter()` to initialize the Docling `DocumentConverter` and `PdfPipelineOptions` once [examples/manuals_llm_extraction/main.py:52-59]().
- **Async Runner Offloading**: `@coco.fn.as_async(runner=coco.GPU)` executes parsing asynchronously without blocking the event loop [examples/manuals_llm_extraction/main.py:62-63]().
- **Target Declaration**: `postgres.mount_table_target` manages the schema and upsert lifecycle for extracted records [examples/manuals_llm_extraction/main.py:165-172]().

Sources: [examples/manuals_llm_extraction/main.py:52-180](), [docs/src/content/example-posts/pdf-embedding.md:83-103]()

---

## Document Embedding Workflows

CocoIndex integrates document conversion with vector generation across multiple storage backends:

| Example | Extraction Tool | Target Store | Description |
|---------|-----------------|--------------|-------------|
| `pdf_embedding` | `docling` | Postgres/pgvector | Converts PDF to Markdown, chunks via `RecursiveSplitter`, and embeds [docs/src/content/example-posts/pdf-embedding.md:21-25]() |
| `manuals_llm_extraction` | `docling` | Postgres | Extracts structured Pydantic models from module manuals via LiteLLM [examples/manuals_llm_extraction/main.py:4-8]() |
| `multi_format_indexing` | `pdf2image` / `docling` | Qdrant | ColPali multi-vector embeddings combining visual document layouts [examples/multi_format_indexing/pyproject.toml:4-13]() |

Sources: [docs/src/content/example-posts/pdf-embedding.md:21-25](), [examples/manuals_llm_extraction/main.py:4-8](), [examples/multi_format_indexing/pyproject.toml:4-13]()

---

## Structured LLM Extraction from Manuals

The `manuals_llm_extraction` example demonstrates turning PDF documentation into strongly-typed Pydantic records stored in Postgres [examples/manuals_llm_extraction/main.py:4-12]().

### Extraction Data Structures and Flow
- **Pydantic Models**: `ModuleInfo`, `ClassInfo`, `MethodInfo`, and `ArgInfo` define the schema for instructor parsing [examples/manuals_llm_extraction/main.py:73-95]().
- **Memoized Extraction**: `@coco.fn(memo=True)` caches LLM responses keyed by input Markdown content, preventing redundant API calls on unchanged documents [examples/manuals_llm_extraction/main.py:104-119]().
- **Context Sharing**: `coco.ContextKey` manages the asyncpg connection pool (`PG_DB`) and model name (`LLM_MODEL`) across processing components [examples/manuals_llm_extraction/main.py:43-45]().

Sources: [examples/manuals_llm_extraction/main.py:43-152]()

---

## Document Memoization and Change Detection

To avoid redundant parsing and embedding operations, CocoIndex tracks file states through metadata and content fingerprinting via `FileLike` [python/cocoindex/resources/file.py:56-69]().

```mermaid
flowchart TD
    Start["CheckFileMemoState [python/cocoindex/resources/file.py:183]"]
    MTime{"MTimeMatches?"}
    FP{"FingerprintMatches?"}
    Valid["SkipProcessingValid"]
    Invalid["ReProcessInvalid"]

    Start --> MTime
    MTime -- Yes --> Valid
    MTime -- No --> FP
    FP -- Yes --> Valid
    FP -- No --> Invalid
```
**Diagram: Document Change Detection Flow**  
Sources: [python/cocoindex/resources/file.py:183-202]()

### Change Detection Rules
1. **Metadata Check**: Evaluates `modified_time` and `size`. If unchanged, processing is skipped [python/cocoindex/resources/file.py:186-196]().
2. **Content Fingerprint**: If metadata differs, it evaluates file hashes or Etags. If content matches, processing is bypassed [python/cocoindex/resources/file.py:198-202]().

Sources: [python/cocoindex/resources/file.py:183-202]()

---

# Page: Knowledge Graph and Structured Extraction

# Knowledge Graph and Structured Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/launch.json](.claude/launch.json)
- [examples/AGENTS.md](examples/AGENTS.md)
- [examples/conversation_to_knowledge/.env.example](examples/conversation_to_knowledge/.env.example)
- [examples/conversation_to_knowledge/conv_knowledge/extract.py](examples/conversation_to_knowledge/conv_knowledge/extract.py)
- [examples/conversation_to_knowledge/conv_knowledge/models.py](examples/conversation_to_knowledge/conv_knowledge/models.py)
- [examples/conversation_to_knowledge/design.md](examples/conversation_to_knowledge/design.md)
- [examples/conversation_to_knowledge/input/sample.txt](examples/conversation_to_knowledge/input/sample.txt)
- [examples/conversation_to_knowledge/pyproject.toml](examples/conversation_to_knowledge/pyproject.toml)
- [examples/docs_to_knowledge_graph/README.md](examples/docs_to_knowledge_graph/README.md)
- [examples/docs_to_knowledge_graph/main.py](examples/docs_to_knowledge_graph/main.py)
- [examples/files_transform/main.py](examples/files_transform/main.py)
- [examples/meeting_notes_graph_falkordb/main.py](examples/meeting_notes_graph_falkordb/main.py)
- [examples/meeting_notes_graph_neo4j/main.py](examples/meeting_notes_graph_neo4j/main.py)
- [examples/meeting_notes_graph_surrealdb/.env.example](examples/meeting_notes_graph_surrealdb/.env.example)
- [examples/meeting_notes_graph_surrealdb/.gitignore](examples/meeting_notes_graph_surrealdb/.gitignore)
- [examples/meeting_notes_graph_surrealdb/README.md](examples/meeting_notes_graph_surrealdb/README.md)
- [examples/meeting_notes_graph_surrealdb/main.py](examples/meeting_notes_graph_surrealdb/main.py)
- [examples/meeting_notes_graph_surrealdb/notes/product-review.md](examples/meeting_notes_graph_surrealdb/notes/product-review.md)
- [examples/meeting_notes_graph_surrealdb/notes/team-sync.md](examples/meeting_notes_graph_surrealdb/notes/team-sync.md)
- [examples/meeting_notes_graph_surrealdb/pyproject.toml](examples/meeting_notes_graph_surrealdb/pyproject.toml)
- [examples/multi_codebase_summarization/.gitignore](examples/multi_codebase_summarization/.gitignore)
- [examples/multi_codebase_summarization/README.md](examples/multi_codebase_summarization/README.md)
- [examples/multi_codebase_summarization/main.py](examples/multi_codebase_summarization/main.py)
- [examples/multi_format_indexing/README.md](examples/multi_format_indexing/README.md)
- [examples/patient_intake_extraction_baml/main.py](examples/patient_intake_extraction_baml/main.py)
- [examples/patient_intake_extraction_dspy/main.py](examples/patient_intake_extraction_dspy/main.py)
- [examples/product_recommendation/README.md](examples/product_recommendation/README.md)
- [examples/product_recommendation/main.py](examples/product_recommendation/main.py)

</details>



CocoIndex provides a robust framework for transforming unstructured data into structured formats and complex knowledge graphs. This is achieved through a combination of LLM-based extraction (using libraries like `instructor`, `DSPy`, or `BAML`), built-in entity resolution, and specialized target connectors for graph and relational databases.

## Overview

Structured extraction in CocoIndex follows the "Target = F(Source)" mental model. Unstructured inputs (PDFs, transcripts, codebases) are processed through `@coco.fn` components that utilize LLMs to populate Pydantic models or dataclasses.

```mermaid
graph TD
    subgraph "Source Space"
        PDF["PDF/Text Files"]
        YT["YouTube Transcripts"]
        Code["Source Code"]
    end

    subgraph "Logic Space (Code Entity Space)"
        CFN["@coco.fn<br/>extract_metadata"]
        LLM["LLM (OpenAI/Gemini/Claude)"]
        Pydantic["Pydantic/Dataclasses"]
        ER["entity_resolution.resolve_entities"]
    end

    subgraph "Target Space"
        PG["PostgreSQL (Structured)"]
        SDB["SurrealDB (Graph)"]
        Neo4j["Neo4j (Graph)"]
        LDB["LanceDB (Vector + Metadata)"]
    end

    PDF --> CFN
    YT --> CFN
    Code --> CFN
    CFN <--> LLM
    LLM --> Pydantic
    Pydantic --> ER
    ER --> SDB
    ER --> Neo4j
    Pydantic --> PG
    Pydantic --> LDB
```

Sources: [examples/docs_to_knowledge_graph/main.py:179-192](), [examples/conversation_to_knowledge/conv_knowledge/extract.py:73-106]()

---

## Structured Data Extraction Patterns

### LLM Extraction with Pydantic (OpenAI/LiteLLM)
A common pattern involves using `instructor` or native LLM tool-calling to extract structured fields into Pydantic models. This is demonstrated in the `docs_to_knowledge_graph` example where documentation is summarized and triples are extracted.

**Implementation Flow:**
1. **Summary Extraction**: `extract_summary` uses `instructor` to generate a `DocumentSummary` Pydantic model from raw text [examples/docs_to_knowledge_graph/main.py:179-192]().
2. **Relationship Extraction**: `extract_relationships` pulls (subject, predicate, object) triples into a list of `Triple` dataclasses [examples/docs_to_knowledge_graph/main.py:195-207]().
3. **Memoization**: Both functions use `@coco.fn(memo=True)` to cache results by content, ensuring no redundant LLM calls [examples/docs_to_knowledge_graph/main.py:179-179](), [examples/docs_to_knowledge_graph/main.py:196-196]().

Sources: [examples/docs_to_knowledge_graph/main.py:118-141](), [examples/docs_to_knowledge_graph/main.py:179-207]()

### Extraction with DSPy
The `patient_intake_extraction_dspy` example demonstrates using `dspy` for multi-modal extraction from medical forms.

**Key Components:**
- **Signature**: `PatientExtractionSignature` defines the mapping from `list[dspy.Image]` to a `Patient` model [examples/patient_intake_extraction_dspy/main.py:16-25]().
- **Module**: `PatientExtractor` uses `dspy.ChainOfThought` to perform the reasoning [examples/patient_intake_extraction_dspy/main.py:27-38]().
- **Integration**: The `@coco.fn` wrapper `extract_patient` converts PDF pages to images using `pymupdf` before passing them to the DSPy module [examples/patient_intake_extraction_dspy/main.py:40-55]().

Sources: [examples/patient_intake_extraction_dspy/main.py:16-55]()

---

## Building Knowledge Graphs

Building a knowledge graph involves extracting entities and relationships, followed by **Entity Resolution** to ensure that different mentions of the same entity (e.g., "GPT-4" and "gpt4") are merged.

### Multi-Phase Graph Construction
Graph pipelines typically run in two or three phases to handle cross-document entity consistency.

| Phase | Task | Code Reference |
| :--- | :--- | :--- |
| **Phase 1** | Per-document extraction: declare primary nodes (e.g., `Document`, `Product`) and collect raw triples/labels. | [examples/docs_to_knowledge_graph/main.py:214-234](), [examples/product_recommendation/main.py:177-195]() |
| **Phase 2** | Global Graph Building: Deduplicate entities and declare shared nodes and edges (e.g., `RELATIONSHIP`, `MENTION`). | [examples/docs_to_knowledge_graph/main.py:241-274](), [examples/product_recommendation/main.py:203-231]() |

### Entity Resolution
CocoIndex provides a built-in `resolve_entities` operator (used in `conversation_to_knowledge`). It uses vector similarity (via an embedder) to find candidates and an LLM (`LlmPairResolver`) to make final merge decisions.

```python
# Phase 2 — collapse "GPT-4" / "gpt4" / "ChatGPT-4" into one canonical node
entity_dedup = await resolve_entities(
    entities=raw_names, 
    embedder=coco.use_context(EMBEDDER),
    resolve_pair=LlmPairResolver(model=coco.use_context(RESOLUTION_LLM_MODEL)),
)
```
Sources: [examples/conversation_to_knowledge/conv_knowledge/extract.py:73-106]()

### Graph Targets (Neo4j & SurrealDB)
Relationships are declared using `RelationTarget.declare_relation`. In Neo4j, this maps to Cypher edges; in SurrealDB, it creates graph edges between records.

**Neo4j Example:**
```python
# Declare a RELATIONSHIP edge between two Entity nodes
relationship_rel.declare_relation(
    from_id=t.subject, 
    to_id=t.object,
    record=Relationship(id=rel_id, predicate=t.predicate)
)
```
Sources: [examples/docs_to_knowledge_graph/main.py:265-269]()

---

## Multi-Codebase Summarization

The `multi_codebase_summarization` example demonstrates hierarchical aggregation. It extracts information from individual files and then aggregates that information to summarize an entire project.

### Hierarchical Processing Diagram

```mermaid
graph TD
    subgraph "File Level (@coco.fn extract_file_info)"
        F1["file1.py"] --> Info1["CodebaseInfo (File 1)"]
        F2["file2.py"] --> Info2["CodebaseInfo (File 2)"]
    end

    subgraph "Project Level (@coco.fn aggregate_project_info)"
        Info1 --> Agg["LLM Aggregator"]
        Info2 --> Agg
        Agg --> ProjInfo["CodebaseInfo (Project)"]
    end

    subgraph "Output"
        ProjInfo --> MD["generate_markdown"]
        MD --> FS["localfs.declare_file"]
    end
```

**Implementation Details:**
- **Per-File Extraction**: Uses `instructor` to extract public classes, functions, and Mermaid call graphs from Python source code [examples/multi_codebase_summarization/main.py:38-65]().
- **Aggregation**: `aggregate_project_info` takes a list of `CodebaseInfo` objects and uses an LLM to synthesize a unified project summary [examples/multi_codebase_summarization/main.py:68-130]().
- **Concurrency**: `coco.map(extract_file_info, files)` is used to process all files in a project in parallel [examples/multi_codebase_summarization/main.py:192-200]().
- **Final Target**: The summary is written to a Markdown file using `localfs.declare_file` [examples/multi_codebase_summarization/main.py:192-205]().

Sources: [examples/multi_codebase_summarization/main.py:38-130](), [examples/multi_codebase_summarization/main.py:192-205]()

---

## Summary of Extraction Techniques

| Technique | Example | Primary Tool | Target |
| :--- | :--- | :--- | :--- |
| **Concept Graph** | `docs_to_knowledge_graph` | instructor / LiteLLM | Neo4j |
| **Multi-modal** | `patient_intake` | DSPy / Gemini | Local Files |
| **Product Taxonomy** | `product_recommendation` | instructor | Neo4j |
| **Knowledge Graph** | `conversation_to_knowledge`| instructor / Entity Resolution | SurrealDB |
| **Code Summarization**| `multi_codebase` | instructor | Markdown |

Sources: [examples/docs_to_knowledge_graph/main.py:1-28](), [examples/patient_intake_extraction_dspy/main.py:40-88](), [examples/product_recommendation/main.py:1-22](), [examples/conversation_to_knowledge/conv_knowledge/extract.py:1-173]()

---

# Page: Cloud Storage and Streaming Integration

# Cloud Storage and Streaming Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/example-posts/google-drive-embedding.md](docs/src/content/example-posts/google-drive-embedding.md)
- [docs/src/content/example-posts/hackernews-trending-topics.md](docs/src/content/example-posts/hackernews-trending-topics.md)
- [docs/src/content/example-posts/kafka-to-lancedb.md](docs/src/content/example-posts/kafka-to-lancedb.md)
- [docs/src/content/example-posts/oci-object-storage-embedding.md](docs/src/content/example-posts/oci-object-storage-embedding.md)
- [examples/amazon_s3_embedding/.env.example](examples/amazon_s3_embedding/.env.example)
- [examples/amazon_s3_embedding/.gitignore](examples/amazon_s3_embedding/.gitignore)
- [examples/azure_blob_embedding/pyproject.toml](examples/azure_blob_embedding/pyproject.toml)
- [examples/csv_to_kafka/.env.example](examples/csv_to_kafka/.env.example)
- [examples/csv_to_kafka/.gitignore](examples/csv_to_kafka/.gitignore)
- [examples/csv_to_kafka/README.md](examples/csv_to_kafka/README.md)
- [examples/csv_to_kafka/data/employees.csv](examples/csv_to_kafka/data/employees.csv)
- [examples/csv_to_kafka/data/products.csv](examples/csv_to_kafka/data/products.csv)
- [examples/csv_to_kafka/main.py](examples/csv_to_kafka/main.py)
- [examples/csv_to_kafka/pyproject.toml](examples/csv_to_kafka/pyproject.toml)
- [examples/gdrive_text_embedding/.env.example](examples/gdrive_text_embedding/.env.example)
- [examples/hn_trending_topics/.env.example](examples/hn_trending_topics/.env.example)
- [examples/hn_trending_topics/README.md](examples/hn_trending_topics/README.md)
- [examples/paper_metadata/.env.example](examples/paper_metadata/.env.example)
- [examples/patient_intake_extraction_baml/.env.example](examples/patient_intake_extraction_baml/.env.example)
- [examples/patient_intake_extraction_dspy/.env.example](examples/patient_intake_extraction_dspy/.env.example)

</details>



This page covers the technical implementation, data flow, and usage patterns for cloud storage connectors (Amazon S3, Google Drive, OCI Object Storage, Azure Blob Storage) and streaming integrations (Kafka, Iggy) within CocoIndex. These connectors leverage incremental processing and live streaming modes to keep target databases and downstream systems synchronized in real-time.

---

## Cloud Storage Connectors

CocoIndex provides specialized source connectors for cloud object stores and file repositories. These connectors expose file-like abstractions (`FileLike`) that integrate seamlessly with text chunkers, embedders, and incremental memoization decorators.

### Amazon S3 Integration
The Amazon S3 connector enables listing and reading objects from S3 buckets and S3-compatible object storage services (such as MinIO) [docs/src/content/docs/connectors/index.mdx:22-22]().
* **Prefix Filtering**: Users can restrict object listing by specifying an S3 prefix [examples/amazon_s3_embedding/.env.example:13-13]().
* **Endpoint Customization**: Supports custom endpoints via environment configuration [examples/amazon_s3_embedding/.env.example:19-19]().
* **Incremental Sync**: CocoIndex tracks object metadata to process only newly added or modified objects across sync runs.

Sources:
- [examples/amazon_s3_embedding/.env.example:1-23]()
- [docs/src/content/docs/connectors/index.mdx:22-22]()

### Google Drive Integration
The `google_drive` connector allows indexing shared Google Drive folders using a service account [docs/src/content/docs/connectors/index.mdx:24-24]().
* **Scoping**: Scopes traversal to specific root folder IDs [examples/gdrive_text_embedding/.env.example:11-11]().
* **File Export**: Automatically exports native Google Docs, Sheets, and Slides into text formats (Markdown, CSV, and plain text respectively) while downloading binary files as-is [docs/src/content/example-posts/google-drive-embedding.md:43-49]().

Sources:
- [docs/src/content/example-posts/google-drive-embedding.md:1-127]()
- [examples/gdrive_text_embedding/.env.example:1-15]()
- [docs/src/content/docs/connectors/index.mdx:24-24]()

### OCI Object Storage and Streaming
The `oci_object_storage` connector reads objects from Oracle Cloud Infrastructure (OCI) buckets [docs/src/content/example-posts/oci-object-storage-embedding.md:11-12](). 
* **Walker Pattern**: The `list_objects()` function returns an `OCIWalker` that yields `OCIFile` objects matching path patterns [docs/src/content/example-posts/oci-object-storage-embedding.md:56-85]().
* **Live Mode via OCI Streaming**: Because OCI Streaming is Kafka-protocol-compatible, live updates can be streamed by combining `kafka.topic_as_stream()` with `list_objects()` [docs/src/content/example-posts/oci-object-storage-embedding.md:72-85]().

Sources:
- [docs/src/content/example-posts/oci-object-storage-embedding.md:1-162]()
- [docs/src/content/docs/connectors/oci_object_storage.mdx:9-74]()

### Azure Blob Storage Integration
The `azure_blob` connector indexes blobs from Azure Storage containers into targets such as Postgres [examples/azure_blob_embedding/README.md:1-10]().
* **Client Implementation**: Uses `ContainerClient` with `DefaultAzureCredential` for authentication [examples/azure_blob_embedding/pyproject.toml:1-12]() and iterates through blobs with prefix filtering [examples/azure_blob_embedding/README.md:1-68]().
* **Incremental Memoization**: Encapsulates blobs in `AzureBlobFile` instances where processing functions marked with `@coco.fn(memo=True)` bypass unchanged blobs [examples/azure_blob_embedding/README.md:1-30]().

Sources:
- [examples/azure_blob_embedding/pyproject.toml:1-12]()
- [examples/azure_blob_embedding/README.md:1-68]()

---

## Streaming Connectors and Pipelines

The `kafka` and `iggy` connectors enable ingestion from and publication to streaming platforms.

### Kafka Source Patterns
Kafka topics can be consumed via two primary patterns:
1. **`topic_as_map()`**: Treats a topic as a live keyed map where each message represents an upsert or delete for a specific key [docs/src/content/docs/connectors/kafka.mdx:46-51](). This is utilized in `kafka_to_lancedb` to route heterogeneous messages to distinct tables [examples/kafka_to_lancedb/main.py:113-114]().
2. **`topic_as_stream()`**: Treats a topic as an append-only sequence of events (`LiveStream`) for event-driven ingestion [docs/src/content/docs/connectors/kafka.mdx:134-138]().

Sources:
- [python/cocoindex/connectors/kafka/__init__.py:1-5]()
- [docs/src/content/docs/connectors/kafka.mdx:46-138]()

### Kafka Target Implementation
The `kafka.KafkaTopicTarget` class [python/cocoindex/connectors/kafka/_target.py:209-211]() provides message production capabilities through a two-level architecture:
* **Topic Level**: Managed by `_TopicHandler` [python/cocoindex/connectors/kafka/_target.py:145-146](), tracking topic generation and initialization.
* **Message Level**: Managed by `_MessageHandler` [python/cocoindex/connectors/kafka/_target.py:61-62](), utilizing `confluent_kafka.aio.AIOProducer` [python/cocoindex/connectors/kafka/_target.py:9-16]() to output messages or tombstones [python/tests/connectors/test_kafka_target.py:197-202]().

Sources:
- [python/cocoindex/connectors/kafka/_target.py:9-211]()
- [python/tests/connectors/test_kafka_target.py:157-213]()

### Data Flow: CSV to Kafka
The following diagram bridges Natural Language Space to Code Entity Space for the `csv_to_kafka` example [examples/csv_to_kafka/main.py:1-72]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CSV["LocalCSVFiles"]
        KTopic["KafkaTopicDestination"]
    end

    subgraph "CodeEntitySpace"
        App["coco.App('CsvToKafka')"]
        Walk["localfs.walk_dir"]
        ProcFn["process_csv"]
        KTarget["kafka.KafkaTopicTarget"]
        Producer["AIOProducer"]
    end

    CSV -.-> Walk
    Walk --> ProcFn
    ProcFn --> KTarget
    KTarget --> Producer
    Producer -.-> KTopic
    
    subgraph "InternalReconciler"
        MH["_MessageHandler._apply_actions"]
        RS["TargetReconcileOutput"]
    end
    
    KTarget --> RS
    RS --> MH
```
**Diagram: CSV to Kafka Data Flow**

Sources:
- [examples/csv_to_kafka/main.py:1-72]()
- [python/cocoindex/connectors/kafka/_target.py:61-140]()
- [python/tests/connectors/test_kafka_target.py:157-213]()

### Data Flow: Kafka to LanceDB
The following diagram bridges Natural Language Space to Code Entity Space for the `kafka_to_lancedb` streaming pipeline [examples/kafka_to_lancedb/main.py:94-112]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SourceTopic["IncomingKafkaTopic"]
        LanceTarget["EmbeddedLanceDBTables"]
    end

    subgraph "CodeEntitySpace"
        StreamMap["kafka.topic_as_map"]
        ProcessMsg["process_message"]
        ProdTable["lancedb.TableTargetProduct"]
        EmpTable["lancedb.TableTargetEmployee"]
    end

    SourceTopic -.-> StreamMap
    StreamMap --> ProcessMsg
    ProcessMsg --> ProdTable
    ProcessMsg --> EmpTable
    ProdTable -.-> LanceTarget
    EmpTable -.-> LanceTarget
```
**Diagram: Kafka to LanceDB Data Flow**

Sources:
- [docs/src/content/example-posts/kafka-to-lancedb.md:1-117]()
- [examples/kafka_to_lancedb/main.py:94-112]()

---

## Live Mode and Streaming Patterns

CocoIndex uses the `LiveComponent` protocol to manage long-running streaming tasks and reconcile external stream state with internal target states.

### The LiveComponent Protocol
Streaming components implement:
* `process()`: Executes initial historical backfill/catch-up scans [docs/src/content/docs/advanced_topics/live_component.mdx:24-26]().
* `process_live(operator)`: Manages continuous updates using the `LiveComponentOperator` [docs/src/content/docs/advanced_topics/live_component.mdx:28-30]().

In streaming consumer patterns such as `kafka_to_lancedb`, auto-commit is disabled (`enable.auto.commit = false`) [examples/kafka_to_lancedb/main.py:99-110](). CocoIndex guarantees **at-least-once** delivery by committing Kafka offsets only after downstream table targets have durably written records [examples/kafka_to_lancedb/README.md:31-74]().

```mermaid
sequenceDiagram
    participant App as AppLiveMode
    participant Op as LiveComponentOperator
    participant Comp as LiveComponent
    participant Kafka as KafkaSource

    App->>Comp: process_live(operator)
    Comp->>Op: update_full()
    Op->>Comp: process()
    Comp-->>Op: InitialScanComplete
    Op->>App: mark_ready()
    
    loop ContinuousUpdates
        Kafka->>Comp: NewMessage
        Comp->>Op: update(key, process_fn, msg)
        Op->>App: IncrementalUpdate
        Note right of App: CommitOffsetAfterDurablyWritten
    end
```
**Diagram: Live Component Lifecycle with Kafka Source**

Sources:
- [docs/src/content/docs/advanced_topics/live_component.mdx:13-105]()
- [examples/kafka_to_lancedb/main.py:60-120]()
- [examples/kafka_to_lancedb/README.md:31-74]()

---

# Page: Image Search and Multimodal

# Image Search and Multimodal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/example-posts/manuals-llm-extraction.md](docs/src/content/example-posts/manuals-llm-extraction.md)
- [docs/src/content/example-posts/multi-format-indexing.md](docs/src/content/example-posts/multi-format-indexing.md)
- [docs/src/content/example-posts/product-recommendation.md](docs/src/content/example-posts/product-recommendation.md)
- [docs/src/content/example-posts/sec-edgar-analytics.md](docs/src/content/example-posts/sec-edgar-analytics.md)
- [docs/src/content/example-posts/slides-to-speech.md](docs/src/content/example-posts/slides-to-speech.md)
- [examples/amazon_s3_embedding/README.md](examples/amazon_s3_embedding/README.md)
- [examples/code_embedding_lancedb/pyproject.toml](examples/code_embedding_lancedb/pyproject.toml)
- [examples/entire_session_search/README.md](examples/entire_session_search/README.md)
- [examples/entire_session_search/main.py](examples/entire_session_search/main.py)
- [examples/face_recognition/pyproject.toml](examples/face_recognition/pyproject.toml)
- [examples/files_transform/pyproject.toml](examples/files_transform/pyproject.toml)
- [examples/gdrive_text_embedding/.env](examples/gdrive_text_embedding/.env)
- [examples/hn_trending_topics/.env](examples/hn_trending_topics/.env)
- [examples/image_search/.env](examples/image_search/.env)
- [examples/image_search/README.md](examples/image_search/README.md)
- [examples/image_search/frontend/.gitignore](examples/image_search/frontend/.gitignore)
- [examples/image_search/frontend/index.html](examples/image_search/frontend/index.html)
- [examples/image_search/frontend/src/App.jsx](examples/image_search/frontend/src/App.jsx)
- [examples/image_search/frontend/src/main.jsx](examples/image_search/frontend/src/main.jsx)
- [examples/image_search/frontend/src/style.css](examples/image_search/frontend/src/style.css)
- [examples/image_search/frontend/vite.config.js](examples/image_search/frontend/vite.config.js)
- [examples/image_search_colpali/README.md](examples/image_search_colpali/README.md)
- [examples/image_search_colpali/pyproject.toml](examples/image_search_colpali/pyproject.toml)
- [examples/oci_object_storage_embedding/README.md](examples/oci_object_storage_embedding/README.md)
- [examples/paper_metadata/README.md](examples/paper_metadata/README.md)
- [examples/patient_intake_extraction_baml/.env](examples/patient_intake_extraction_baml/.env)
- [examples/patient_intake_extraction_dspy/.env](examples/patient_intake_extraction_dspy/.env)
- [examples/postgres_source/.env](examples/postgres_source/.env)
- [examples/postgres_source/.env.example](examples/postgres_source/.env.example)
- [examples/postgres_source/README.md](examples/postgres_source/README.md)
- [examples/postgres_source/prepare_source_data.sql](examples/postgres_source/prepare_source_data.sql)

</details>



CocoIndex provides a robust framework for building multimodal pipelines that handle images, audio, and text. By leveraging its incremental processing engine and declarative target states, developers can build complex search indexes that stay synchronized with local or cloud storage. This page covers image search implementations using **CLIP** (Contrastive Language-Image Pre-training), **ColPali** (multi-vector vision-language models), **face recognition**, and **audio-to-text** transcription workflows.

Sources: [examples/image_search/README.md:31-41](), [examples/face_recognition/pyproject.toml:1-12]()

---

## Image Search with CLIP and Qdrant

The CLIP-based image search example demonstrates a cross-modal pipeline where images are embedded into a vector space shared with text. This allows users to search for images using natural language queries.

### Pipeline Architecture

This diagram bridges the natural language search concepts (query and text encoding) with the actual code entities (`embed_query`, `process_file`, and `qdrant.CollectionTarget`) implemented in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["TextQuery:<br/>\"long neck giraffe\""]
        TextEncoder["CLIPTextEncoder:<br/>embed_query()"]
    end

    subgraph "CodeEntitySpace"
        LocalFS["localfs.walk_dir()"]
        ProcessFile["process_file()<br/>@coco.fn(memo=True)"]
        EmbedImg["embed_image_bytes()"]
        QdrantTarget["qdrant.CollectionTarget<br/>'ImageSearch'"]
    end

    UserQuery --> TextEncoder
    TextEncoder -- "query_vector" --> QdrantTarget
    LocalFS -- "FileLike" --> ProcessFile
    ProcessFile -- "read & encode" --> EmbedImg
    EmbedImg -- "PointStruct" --> QdrantTarget
```

Sources: [examples/image_search/README.md:31-61]()

### Key Components

1. **Environment Lifecycle**: The `@coco.lifespan` function initializes a shared `QdrantClient` and provides it to the environment using `builder.provide()`. This ensures that resources like database connections are shared across all processing components.
2. **Incremental Processing**: The `process_file` function is decorated with `@coco.fn(memo=True)`. CocoIndex uses the file content hash and function logic fingerprint to determine if an image needs re-embedding.
   Sources: [examples/image_search/README.md:43-44]()
3. **Vector Schema**: The Qdrant collection is mounted with a schema that matches the CLIP model's projection dimensions.
   Sources: [examples/image_search/README.md:75-75]()
4. **Target Reconciliation**: Instead of manual inserts, the pipeline uses `target.declare_point()`. CocoIndex reconciles the declared state with the actual state in Qdrant, handling additions, updates, and deletions automatically.
   Sources: [examples/image_search/README.md:53-53]()

Sources: [examples/image_search/README.md:31-77]()

---

## Face Recognition

The `face_recognition` example extends multimodal capabilities by detecting specific objects (faces) within images using `dlib` (via the `face_recognition` library) and indexing them for similarity search.

### Face Indexing Data Flow

This diagram associates domain concepts with execution components and GPU runners in the codebase.

```mermaid
graph TD
    subgraph "SourceSpace"
        FS["localfs.walk_dir()"]
    end

    subgraph "CodeEntitySpace"
        ProcFile["process_file()"]
        ExtFaces["extract_faces()<br/>runner=coco.GPU"]
        ProcFace["process_face()"]
        EmbFace["embed_face()<br/>runner=coco.GPU"]
        QTarget["qdrant.CollectionTarget<br/>'face_embeddings'"]
    end

    FS -- "FileLike" --> ProcFile
    ProcFile -- "coco.mount_each" --> ExtFaces
    ExtFaces -- "list[Face]" --> ProcFace
    ProcFace -- "await" --> EmbFace
    EmbFace -- "128-d vector" --> QTarget
```

* **GPU Isolation**: Functions like `extract_faces` and `embed_face` use `@coco.fn.as_async(runner=coco.GPU)` to offload compute-heavy operations from the main event loop.
* **Granular Components**: `process_file` mounts multiple `process_face` components (one per face detected). If one face in an image changes or is removed, CocoIndex handles the specific Qdrant point update.

Sources: [examples/face_recognition/pyproject.toml:1-14]()

---

## Slides to Speech and Multimodal Processing

The `slides_to_speech` example demonstrates a complex multimodal pipeline involving PDF rendering, vision LLMs, and local Text-to-Speech (TTS).

### Multimodal Transformation Steps
1. **Vision Extraction**: A vision LLM analyzes slide images to write natural speaker notes.
2. **Local Synthesis**: Local TTS synthesizes these notes into audio bytes locally on the CPU.
3. **Unified Storage**: The text, audio bytes, and embeddings are stored together in a single target table or collection.

Sources: [examples/image_search/README.md:31-77]()

---

## ColPali: Multi-Vector Image Search

For advanced document search, CocoIndex supports **ColPali**. Unlike standard CLIP which produces a single vector per image, ColPali generates multi-vector embeddings that capture fine-grained spatial information.

### Comparison: CLIP vs ColPali

| Feature | CLIP Example | ColPali Example |
| :--- | :--- | :--- |
| **Model** | `openai/clip-vit-large-patch14` | `vidore/colpali-v1.2` |
| **Embedding Type** | Single dense vector (768-dim) | Multi-vector (patch-based) |
| **Storage** | Qdrant Named Vectors | Qdrant Multi-Vector |
| **Dependencies** | `transformers`, `torch` | `cocoindex[colpali,qdrant]` |

Sources: [examples/image_search_colpali/pyproject.toml:1-18]()

---

## Technical Reference

### Multimodal Dependencies
To use these features, install the relevant package extras:
```bash
pip install "cocoindex[qdrant,litellm,postgres,sentence_transformers,colpali]"
```
Sources: [examples/image_search_colpali/pyproject.toml:6-15](), [examples/face_recognition/pyproject.toml:6-11]()

### Summary of Multimodal Configurations

| Component / Example | Pyproject / Config Path | Role |
| :--- | :--- | :--- |
| **Image Search (CLIP)** | [examples/image_search/.env]() | Qdrant vector storage with CLIP image/text encoders. |
| **ColPali Search** | [examples/image_search_colpali/pyproject.toml:1-18]() | Multi-vector vision embeddings in Qdrant. |
| **Face Recognition** | [examples/face_recognition/pyproject.toml:1-14]() | Dlib-based face detection and embedding indexing. |

Sources: [examples/image_search/.env:1-5](), [examples/image_search_colpali/pyproject.toml:1-18](), [examples/face_recognition/pyproject.toml:1-14]()

---

# Page: Advanced Pipeline Patterns

# Advanced Pipeline Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/amazon_s3_embedding/README.md](examples/amazon_s3_embedding/README.md)
- [examples/docs_to_knowledge_graph/README.md](examples/docs_to_knowledge_graph/README.md)
- [examples/docs_to_knowledge_graph/main.py](examples/docs_to_knowledge_graph/main.py)
- [examples/entire_session_search/README.md](examples/entire_session_search/README.md)
- [examples/entire_session_search/main.py](examples/entire_session_search/main.py)
- [examples/image_search/README.md](examples/image_search/README.md)
- [examples/image_search_colpali/README.md](examples/image_search_colpali/README.md)
- [examples/meeting_notes_graph_falkordb/main.py](examples/meeting_notes_graph_falkordb/main.py)
- [examples/meeting_notes_graph_neo4j/main.py](examples/meeting_notes_graph_neo4j/main.py)
- [examples/meeting_notes_graph_surrealdb/main.py](examples/meeting_notes_graph_surrealdb/main.py)
- [examples/multi_format_indexing/README.md](examples/multi_format_indexing/README.md)
- [examples/oci_object_storage_embedding/README.md](examples/oci_object_storage_embedding/README.md)
- [examples/paper_metadata/README.md](examples/paper_metadata/README.md)
- [examples/postgres_source/.env](examples/postgres_source/.env)
- [examples/postgres_source/.env.example](examples/postgres_source/.env.example)
- [examples/postgres_source/README.md](examples/postgres_source/README.md)
- [examples/postgres_source/prepare_source_data.sql](examples/postgres_source/prepare_source_data.sql)
- [examples/product_recommendation/README.md](examples/product_recommendation/README.md)
- [examples/product_recommendation/main.py](examples/product_recommendation/main.py)
- [examples/sec_edgar_analytics/.env.example](examples/sec_edgar_analytics/.env.example)
- [examples/sec_edgar_analytics/.gitignore](examples/sec_edgar_analytics/.gitignore)
- [examples/sec_edgar_analytics/README.md](examples/sec_edgar_analytics/README.md)
- [examples/sec_edgar_analytics/docker-compose.yml](examples/sec_edgar_analytics/docker-compose.yml)
- [examples/sec_edgar_analytics/download.py](examples/sec_edgar_analytics/download.py)
- [examples/sec_edgar_analytics/main.py](examples/sec_edgar_analytics/main.py)
- [examples/sec_edgar_analytics/pyproject.toml](examples/sec_edgar_analytics/pyproject.toml)
- [examples/sec_edgar_analytics/search.py](examples/sec_edgar_analytics/search.py)

</details>



This page documents advanced architectural patterns for CocoIndex applications, focusing on multi-table indexing, database-to-database pipelines, graph-based product recommendations, financial data analytics with hybrid search, and production-grade FastAPI deployments running in live mode.

## 1. Multi-Table Indexing (Entire Session Search)

The `entire_session_search` example demonstrates a complex pipeline that processes heterogeneous data from a single source (AI coding sessions) and distributes it across multiple specialized Postgres tables [examples/entire_session_search/main.py:11-37]().

### Data Flow and Table Strategy

This pattern uses a single file-walking source to ingest multiple file types, using conditional logic to route data to different `TableTarget` instances based on file identity.

**Natural Language Space to Code Entity Space**

Title: Multi-Table Routing and Processing
```mermaid
graph TD
    subgraph "Natural Language Space"
        Checkpoints["AI Coding Sessions"]
        Files["File Walk"]
    end

    subgraph "Code Entity Space"
        ProcFile["process_file() @coco.fn"]
        ProcChunk["process_chunk() @coco.fn"]
        ExtractInfo["extract_session_info()"]
        Splitter["RecursiveSplitter"]
        IdGen["IdGenerator"]
    end

    subgraph "Target Space (Postgres)"
        EmbTable["SessionEmbeddingRow (TableTarget)"]
        MetaTable["SessionMetadataRow (TableTarget)"]
    end

    Checkpoints --> Files
    Files --> ProcFile
    ProcFile --> ExtractInfo
    
    ProcFile -- "full.jsonl" --> ProcChunk
    ProcChunk --> EmbTable
    
    ProcFile -- "prompt.txt" --> EmbTable
    
    ProcFile -- "context.md" --> Splitter
    Splitter --> EmbTable
    
    ProcFile -- "metadata.json" --> MetaTable
    
    ProcChunk -. "id_gen.next_id()" .-> IdGen
```

**Implementation Details:**
- **Dynamic Routing:** The `process_file` function inspects the filename and dispatches to different processing logic blocks [examples/entire_session_search/main.py:179-220]().
- **Shared Context:** A `SentenceTransformerEmbedder` is shared across components via `coco.ContextKey` [examples/entire_session_search/main.py:53-53]() and accessed using `coco.use_context(EMBEDDER)` [examples/entire_session_search/main.py:174-174]().
- **Multi-Table Targets:** The pipeline simultaneously maintains a vector table for semantic search (`SessionEmbeddingRow`) [examples/entire_session_search/main.py:78-86]() and a relational table for session statistics (`SessionMetadataRow`) [examples/entire_session_search/main.py:89-97]().
- **Stable Identifiers:** It uses `IdGenerator.next_id(text)` [examples/entire_session_search/main.py:168-168]() to ensure that even if a session is re-parsed, identical turns retain the same primary key in Postgres.

Sources:
- [examples/entire_session_search/main.py:41-97]()
- [examples/entire_session_search/main.py:159-220]()
- [examples/entire_session_search/README.md:33-65]()

## 2. Database-to-Database (Postgres Source)

The `postgres_source` pattern treats a relational database as a reactive source, enabling ETL-style pipelines that monitor table changes and sync processed results (such as embeddings and derived values) back to the same or a different database [examples/postgres_source/README.md:31-32]().

### Implementation Pattern

1. **Source Definition:** Use `postgres.PgTableSource` [examples/postgres_source/README.md:53-54]() to track an existing table.
2. **Row Mapping:** Map rows directly into Python dataclasses [examples/postgres_source/README.md:35-35]().
3. **Incremental Transformation:** Use `@coco.fn(memo=True)` [examples/postgres_source/README.md:38-38]() to skip rows whose content hasn't changed.
4. **Target Sync:** Use `postgres.TableTarget` [examples/postgres_source/README.md:47-48]() to declare the enriched state.

**Key Features:**
- **Source and Target Separation:** The source can be a separate database instance defined by `SOURCE_DATABASE_URL` [examples/postgres_source/.env.example:10-10]().
- **Enriched Records:** Derived fields (e.g., `total_value = price * amount`) are calculated in Python and stored alongside vectors [examples/postgres_source/README.md:40-43]().

Sources:
- [examples/postgres_source/README.md:31-63]()
- [examples/postgres_source/.env.example:1-14]()

## 3. Graph-Based Recommendation Patterns (Product Recommendation)

The `product_recommendation` and `docs_to_knowledge_graph` patterns demonstrate how to ingest unstructured or semi-structured records (such as product JSON files) and transform them into a multi-phase property graph in Neo4j [examples/product_recommendation/main.py:1-22]().

### Two-Phase Graph Construction

Because entities and taxonomies are shared across multiple records, graph pipelines execute in two distinct phases:
1. **Per-Record Extraction:** Individual files are processed via `@coco.fn(memo=True)` to extract properties, declare primary nodes (`Product`), and carry label lists forward [examples/product_recommendation/main.py:175-197]().
2. **Global Graph Building:** A subsequent aggregation pass declares deduplicated category/taxonomy nodes (`Taxonomy`) and creates relationship edges (`PRODUCT_TAXONOMY`, `PRODUCT_COMPLEMENTARY_TAXONOMY`) [examples/product_recommendation/main.py:201-225]().

**Natural Language Space to Code Entity Space**

Title: Product Recommendation Graph Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        JSONFiles["Product JSON Files"]
    end

    subgraph "Code Entity Space"
        ProcessFile["process_file() @coco.fn"]
        ExtractTaxonomy["extract_taxonomy()"]
        BuildGraph["build_graph() @coco.fn"]
        ProductTable["neo4j.TableTarget[Product]"]
        TaxonomyTable["neo4j.TableTarget[Taxonomy]"]
    end

    subgraph "Target Space (Neo4j)"
        ProdNode["Product Node"]
        TaxNode["Taxonomy Node"]
        Edges["PRODUCT_COMPLEMENTARY_TAXONOMY"]
    end

    JSONFiles --> ProcessFile
    ProcessFile --> ExtractTaxonomy
    ProcessFile --> ProductTable
    ProductTable --> ProdNode
    ProcessFile --> BuildGraph
    BuildGraph --> TaxonomyTable
    TaxonomyTable --> TaxNode
    BuildGraph --> Edges
```

Sources:
- [examples/product_recommendation/main.py:1-225]()
- [examples/product_recommendation/README.md:31-71]()

## 4. Financial Data Analytics (SEC Edgar)

The `sec_edgar_analytics` pattern demonstrates handling multi-format financial filings (10-K text and XBRL JSON) and indexing them into **Apache Doris** with hybrid search capabilities [examples/sec_edgar_analytics/README.md:31-32]().

### Hybrid Indexing Strategy

Title: Multi-Format to Hybrid Target
```mermaid
graph LR
    subgraph "Input Space"
        TK["10-K Text (*.txt)"]
        XBRL["XBRL Facts (*.json)"]
    end

    subgraph "Code Entity Space"
        Scrub["_scrub_pii()"]
        Split["_splitter.split()"]
        Embed["SentenceTransformerEmbedder"]
        DorisTarget["doris.mount_table_target()"]
    end

    subgraph "Target Space (Apache Doris)"
        VectorIdx["Vector Index (ANN)"]
        FullTextIdx["Inverted Index (Full-text)"]
    end

    TK --> Scrub
    XBRL --> Scrub
    Scrub --> Split
    Split --> Embed
    Embed --> DorisTarget
    DorisTarget --> VectorIdx
    DorisTarget --> FullTextIdx
```

**Implementation Details:**
- **PII Redaction:** Sensitive data is scrubbed using `_scrub_pii` [examples/sec_edgar_analytics/main.py:56-56]() *before* it reaches the embedding model or the database.
- **Dual-Indexing:** A single table target is configured with both `vector_indexes` (for semantic search) and `inverted_indexes` (for keyword search) [examples/sec_edgar_analytics/main.py:48-49]().
- **Hybrid Retrieval:** The search implementation uses Reciprocal Rank Fusion (RRF) to combine results from both index types in a single SQL query [examples/sec_edgar_analytics/README.md:78-78]().

Sources:
- [examples/sec_edgar_analytics/main.py:45-63]()
- [examples/sec_edgar_analytics/README.md:33-65]()

## 5. Production Deployment with FastAPI

The `image_search` example demonstrates integrating CocoIndex into a production-grade FastAPI application where the indexing pipeline runs in **Live Mode** [examples/image_search/README.md:31-32]().

### Server Lifecycle and State

- **Lifespan Integration:** The FastAPI `lifespan` starts the CocoIndex flow in live mode [examples/image_search/README.md:63-63]().
- **Blocking Startup:** The server can block until the initial data sweep is `READY` [examples/image_search/README.md:63-63](), ensuring the index is populated before the first request arrives.
- **Background Sync:** Once running, dropping a new file into the monitored folder updates the index within seconds [examples/image_search/README.md:31-31]().

Sources:
- [examples/image_search/README.md:31-76]()

## 6. Advanced Configuration Reference

| Pattern | Key Class/Function | Purpose |
|---------|--------------------|---------|
| Multi-Table | `postgres.TableTarget` | Declaring multiple target schemas in one app [examples/entire_session_search/main.py:164-167](). |
| Database Source | `postgres.PgTableSource` | Using an existing DB table as a reactive source [examples/postgres_source/README.md:53-54](). |
| Hybrid Search | `doris.InvertedIndexDef` | Adding full-text capabilities to a vector table [examples/sec_edgar_analytics/main.py:49-49](). |
| Live API | `app.setup(live=True)` | Running the pipeline inside a web server lifecycle [examples/image_search/README.md:63-63](). |

Sources:
- [examples/entire_session_search/main.py:159-183]()
- [examples/sec_edgar_analytics/main.py:45-50]()
- [examples/image_search/README.md:63-63]()

---

# Page: Rust SDK Examples

# Rust SDK Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/file_summarization/rust/Cargo.lock](benchmarks/file_summarization/rust/Cargo.lock)
- [examples/rust/amazon_s3_embedding/Cargo.lock](examples/rust/amazon_s3_embedding/Cargo.lock)
- [examples/rust/audio_to_text/Cargo.lock](examples/rust/audio_to_text/Cargo.lock)
- [examples/rust/code_embedding/Cargo.lock](examples/rust/code_embedding/Cargo.lock)
- [examples/rust/code_embedding_lancedb/Cargo.lock](examples/rust/code_embedding_lancedb/Cargo.lock)
- [examples/rust/conversation_to_knowledge/Cargo.lock](examples/rust/conversation_to_knowledge/Cargo.lock)
- [examples/rust/csv_to_iggy/Cargo.lock](examples/rust/csv_to_iggy/Cargo.lock)
- [examples/rust/csv_to_kafka/Cargo.lock](examples/rust/csv_to_kafka/Cargo.lock)
- [examples/rust/files_to_sqlite/Cargo.lock](examples/rust/files_to_sqlite/Cargo.lock)
- [examples/rust/files_transform/Cargo.lock](examples/rust/files_transform/Cargo.lock)
- [examples/rust/gdrive_text_embedding/Cargo.lock](examples/rust/gdrive_text_embedding/Cargo.lock)
- [examples/rust/kafka_consume/Cargo.lock](examples/rust/kafka_consume/Cargo.lock)
- [examples/rust/multi_codebase_summarization/Cargo.lock](examples/rust/multi_codebase_summarization/Cargo.lock)
- [examples/rust/oci_object_storage_embedding/Cargo.lock](examples/rust/oci_object_storage_embedding/Cargo.lock)
- [examples/rust/paper_metadata/Cargo.lock](examples/rust/paper_metadata/Cargo.lock)
- [examples/rust/pdf_embedding/Cargo.lock](examples/rust/pdf_embedding/Cargo.lock)
- [examples/rust/pdf_to_markdown/Cargo.lock](examples/rust/pdf_to_markdown/Cargo.lock)
- [examples/rust/pdf_to_markdown/Cargo.toml](examples/rust/pdf_to_markdown/Cargo.toml)
- [examples/rust/text_embedding/Cargo.lock](examples/rust/text_embedding/Cargo.lock)
- [examples/rust/text_embedding_lancedb/Cargo.lock](examples/rust/text_embedding_lancedb/Cargo.lock)
- [examples/rust/text_embedding_qdrant/Cargo.lock](examples/rust/text_embedding_qdrant/Cargo.lock)
- [rust/sdk/cocoindex/Cargo.toml](rust/sdk/cocoindex/Cargo.toml)
- [rust/sdk/cocoindex/benches/state_store_read.rs](rust/sdk/cocoindex/benches/state_store_read.rs)

</details>



The purpose of this page is to document the native Rust pipeline examples located in `examples/rust/` (such as `text_embedding`, `code_embedding`, `pdf_embedding`, `image_search`, `kafka`, `iggy`, and `conversation_to_knowledge`), explain how they mirror the Python SDK examples, detail their core implementation mechanisms, and provide instructions on how to build and run them.

## Architecture and Core Patterns

The Rust SDK examples utilize the same core primitives as the Python SDK (`App`, `Ctx`, and `Environment`), but run entirely within native Rust (`rust/sdk/cocoindex/src/lib.rs:1-50]`). This avoids Python FFI overhead for high-throughput batch embedding and complex state reconciliation.

### Relationship to Python SDK
While the Python SDK relies on a hybrid Python-Rust architecture via PyO3, the Rust SDK examples are written entirely in Rust using the `cocoindex` crate (`rust/sdk/cocoindex/Cargo.toml:1-15]`). They mirror the structural layout and declarative workflow of Python pipelines while adopting idiomatic Rust async patterns, proc-macros, and type safety.

### Data Flow and Lifecycle
The following diagram illustrates the lifecycle of a native Rust pipeline from environment setup through memoized function execution to target reconciliation.

**Rust SDK Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Setup Phase"
        ENV["Environment::builder()"] --> |"provide_key()"| CTX_STORE["ContextStore"]
        ENV --> |"build()"| APP["App"]
    end

    subgraph "Update Phase (App::run / App::update)"
        APP --> |"closure"| CTX["Ctx"]
        CTX --> |"#[function(memo)]"| MEMO["Memoized Logic"]
        MEMO --> |"mount_target()"| TARGET["TargetHandler"]
        TARGET --> |"declare_row()"| RECONCILE["TargetReconcileOutput"]
    end

    subgraph "Storage Space"
        RECONCILE --> |"Commit"| LMDB["LMDB (Tracking Records)"]
        RECONCILE --> |"Apply"| VEC_DB["Vector DB (LanceDB/Qdrant)"]
    end

    [rust/sdk/cocoindex/src/lib.rs:1-50]()
    [rust/sdk/cocoindex/src/ctx.rs:188-210]()
    [rust/sdk/cocoindex/src/lancedb.rs:188-210]()
```
Sources: `rust/sdk/cocoindex/src/lib.rs`, `rust/sdk/cocoindex/src/ctx.rs`, `rust/sdk/cocoindex/src/lancedb.rs`

---

## Key Native Pipeline Examples

The `examples/rust/` directory provides complete standalone examples covering various modalities and backends:

*   **`text_embedding` / `text_embedding_qdrant`**: Demonstrates syntax-aware text splitting, local or remote embedding generation, and synchronization into vector stores like LanceDB or Qdrant (`examples/rust/text_embedding_qdrant/Cargo.lock:1-50]`).
*   **`code_embedding`**: Shows code-aware file ingestion using tree-sitter AST parsing (`rust/sdk/cocoindex/Cargo.toml:13-21]`) to chunk and embed source files.
*   **`pdf_embedding` & `pdf_to_markdown`**: Extracts text and tables from PDFs (using tools like Docling integration) for RAG pipelines (`examples/rust/pdf_to_markdown/Cargo.toml:1-15]`).
*   **`image_search` & `image_search_colpali`**: Processes binary image streams and multi-vector representations for multimodal similarity search.
*   **`kafka` & `iggy`**: Implements real-time streaming ingestion pipelines using `LiveMapFeed` and topic-as-stream consumers (`rust/sdk/cocoindex/Cargo.toml:56-57]`, `examples/rust/csv_to_iggy/Cargo.lock:1-50]`).
*   **`conversation_to_knowledge`**: Performs structured data extraction and builds relationship graphs from chat transcripts (`examples/rust/conversation_to_knowledge/Cargo.lock:1-50]`).

Sources: `rust/sdk/cocoindex/Cargo.toml`, `examples/rust/text_embedding_qdrant/Cargo.lock`, `examples/rust/csv_to_iggy/Cargo.lock`, `examples/rust/conversation_to_knowledge/Cargo.lock`

---

## Core SDK Mechanisms and System Mapping

To bridge high-level pipeline declarations with low-level execution engines, CocoIndex relies on proc-macros (`#[function]`) and typed context keys (`ContextKey<T>`).

### The `#[function]` Macro
The `#[function]` attribute macro wraps async functions to provide:
1.  **Logic Fingerprinting**: Computes a stable hash of the function body at compile-time (`rust/sdk/cocoindex_macros/src/lib.rs:124-136]`).
2.  **Memoization**: Automatically caches function outputs in LMDB when `memo = true` (`rust/sdk/cocoindex_macros/src/lib.rs:153-154]`).
3.  **Dependency Propagation**: Notifies downstream components if the underlying code changes.

**System-to-Code Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space (Rust)"
        FN["#[function(memo)] async fn process(...)"]
        CKEY["static DB: LazyLock<ContextKey<LanceDatabase>>"]
        APP_RUN["app.run(|ctx| ...)"]
    end

    subgraph "System Space (CocoIndex Engine)"
        MEMO_ENGINE["Memoization Store (LMDB)"]
        DEP_GRAPH["Dependency Graph"]
        TARGET_RECON["Target Reconciler"]
    end

    FN -->| "Logic Hash" | DEP_GRAPH
    FN -->| "Lookup/Save" | MEMO_ENGINE
    CKEY -->| "Stable Identity" | TARGET_RECON
    APP_RUN -->| "Execution Scope" | TARGET_RECON

    [rust/sdk/cocoindex_macros/src/lib.rs:124-136]()
    [rust/sdk/cocoindex/src/ctx.rs:41-46]()
    [rust/sdk/cocoindex/src/lib.rs:46-51]()
```
Sources: `rust/sdk/cocoindex_macros/src/lib.rs`, `rust/sdk/cocoindex/src/ctx.rs`, `rust/sdk/cocoindex/src/lib.rs`

---

## Target Reconciliation and State Management

Rust pipelines manage persistence and synchronization using target handlers (e.g., `lancedb::mount_table_target`) (`rust/sdk/cocoindex/src/lancedb.rs:201-206]`). 

*   **`declare_row`**: Declares desired records for the current execution snapshot (`rust/sdk/cocoindex/src/lancedb.rs:155-156]`).
*   **Diffing**: Compares the prior run's tracking records in LMDB against current declarations (`rust/sdk/cocoindex/src/lancedb.rs:30-33]`).
*   **Action Dispatch**: Issues minimal `Upsert` and `Delete` operations to external stores (`rust/sdk/cocoindex/src/lancedb.rs:31-33]`).

| Feature | Rust Implementation Entity | Role |
| :--- | :--- | :--- |
| **App Builder** | `cocoindex::App::builder` | Configures database paths and concurrency limits. |
| **Logic Hashing** | `#[function]` | Automatically computes fingerprints for change detection. |
| **Context** | `ContextKey<T>` | Provides shared state (e.g. database pools, HTTP clients). |
| **State Management** | `cocoindex::user_state::StateHandle` | Manages persistent component-local state. |

Sources: `rust/sdk/cocoindex/tests/pipeline.rs:11-15]`, `rust/sdk/cocoindex_macros/src/lib.rs:124-136]`, `rust/sdk/cocoindex/src/ctx.rs:41-46]`, `rust/sdk/cocoindex/src/user_state.rs:29-31]`, `rust/sdk/cocoindex/src/lancedb.rs:30-38`

---

## Building and Running Examples

Each example in `examples/rust/` is structured as a standalone Cargo package with its own `Cargo.toml`.

### Prerequisites
*   Stable Rust toolchain.
*   Required runtime dependencies depending on the example (e.g., Qdrant daemon, local directory access).

### Execution Commands
Navigate into the specific example directory or execute via cargo workspace filtering:

```bash
# Run the text embedding LanceDB example
cargo run -p text_embedding_lancedb

# Run code embedding with custom features enabled
cargo run -p code_embedding --features fastembed
```

### Configuration and Environment
Examples use `dotenvy` (`examples/rust/amazon_s3_embedding/Cargo.lock:63-63]`) to load API tokens, service account keys, and database endpoints from local `.env` files.

Sources: `examples/rust/amazon_s3_embedding/Cargo.lock`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/agent-skills/target-connector/SKILL.md](dev/agent-skills/target-connector/SKILL.md)
- [docs/src/content/docs/advanced_topics/custom_target_connector.mdx](docs/src/content/docs/advanced_topics/custom_target_connector.mdx)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/_internal/target_state.py](python/cocoindex/_internal/target_state.py)
- [python/tests/common/target_states.py](python/tests/common/target_states.py)
- [python/tests/core/test_target_sink_identity.py](python/tests/core/test_target_sink_identity.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/engine/target_state.rs](rust/core/src/engine/target_state.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)
- [rust/py/src/target_state.rs](rust/py/src/target_state.rs)
- [rust/sdk/cocoindex/src/profile.rs](rust/sdk/cocoindex/src/profile.rs)
- [rust/sdk/cocoindex/src/resources/live_map.rs](rust/sdk/cocoindex/src/resources/live_map.rs)
- [rust/sdk/cocoindex/src/target_state.rs](rust/sdk/cocoindex/src/target_state.rs)
- [rust/sdk/cocoindex/tests/live_map.rs](rust/sdk/cocoindex/tests/live_map.rs)
- [rust/sdk/cocoindex/tests/target_state.rs](rust/sdk/cocoindex/tests/target_state.rs)

</details>



This glossary defines technical terms, domain concepts, abbreviations, and jargon specific to the CocoIndex codebase. It serves as a reference for onboarding engineers to understand the internal mechanics of the incremental processing engine, storage layouts, and Python-Rust integration.

## Core Concepts and Entities

### Component & Processing Component
The fundamental unit of execution and state tracking in CocoIndex. A processing component represents a specific data transformation, source ingestion, or routing node within an application graph, uniquely identified by a `StablePath`.
*   **Implementation**: Managed via `ComponentProcessor` in Rust and wrapped for user-defined Python functions.
*   **Code Pointers**: [rust/core/src/engine/component.rs:63-106](), [rust/py/src/component.rs:42-84]().

### StablePath and StableKey
*   **StablePath**: A deterministic, hierarchical identifier composed of `StableKey` segments. It remains invariant across application restarts, allowing persistent memoization and lineage tracing.
*   **StableKey**: An individual segment of a `StablePath`, which can be a symbol, string, integer, or internal metadata tag.
*   **Code Pointers**: [rust/core/src/state/stable_path.rs:20-22](), [python/cocoindex/_internal/core.pyi:53-61]().

### Memoization and Logic Fingerprinting
*   **Memo**: Cached execution output of a component or function, stored in LMDB to skip redundant work on unchanged inputs.
*   **Logic Fingerprint**: A cryptographic hash (Blake2b) capturing the Python function's AST, bytecode, and bound dependencies, enabling automatic invalidation when code logic changes.
*   **Code Pointers**: [rust/core/src/engine/execution.rs:87-116](), [python/cocoindex/_internal/function.py:52-57]().

### Target State and Reconciliation
*   **Target State**: Declarative representation of what external storage (such as vector databases, relational tables, or file systems) should contain.
*   **statediff / Reconciliation**: The engine computes the difference between declared target states and actual external store records, issuing minimal `Upsert` or `Delete` actions via target handlers.
*   **Code Pointers**: [rust/core/src/engine/target_state.rs:130-163](), [python/cocoindex/_internal/target_state.py:81-88]().

### Live Component & Live Mode
A processing component or application mode where the execution graph remains resident in memory, subscribing to streaming feeds (`LiveMapFeed`, `LiveMapView`) and reacting to incremental external events dynamically rather than exiting after a batch build.
*   **Code Pointers**: [rust/core/src/engine/context.rs:62-64](), [rust/core/src/engine/live_component.rs](), [python/cocoindex/_internal/api.py:63-73]().

---

## Architectural & Engine Internals

### Admission Pool
A concurrency control mechanism (`AdmissionPool`) that limits the number of concurrently active component processing tasks in flight, preventing resource exhaustion during large pipeline executions.
*   **Code Pointers**: [rust/core/src/engine/admission.rs](), [rust/core/src/engine/context.rs:42-45]().

### Committer and Target Action Sinks
The subsystem responsible for batching and executing external mutations (`TargetActionSink`) against data stores, ensuring idempotency and failure isolation during two-phase updates.
*   **Code Pointers**: [rust/core/src/engine/target_state.rs:126-163]().

### Build and Distribution Jargon (`maturin`, `ABI3`, `prek`)
*   **maturin**: The build tool and packaging system used to compile the Rust core engine and bundle it into Python extension wheels via PyO3.
*   **ABI3**: The stable Python C-API subset used during compilation so that a single compiled Rust wheel can support multiple Python minor versions without recompilation.
*   **prek**: The local hook/pre-commit runner utility used in development for linting, formatting, and test checks across the repository.
*   **Code Pointers**: [rust/py/src/lib.rs:26-28]().

---

## Data Flow and State Persistence Diagrams

The following diagrams illustrate the mapping between Python-space constructs and Rust-engine entities, as well as the LMDB state persistence layout.

**Diagram: Python-Rust Entity Mapping**
```mermaid
graph TD
    subgraph "Python Space"
        A["fn"] -- "fingerprint_call" --> B["Fingerprint"]
        C["App.update"] -- "triggers" --> D["UpdateHandle"]
    end

    subgraph "PyO3 Bridge"
        B -- "passed to" --> E["PyComponentProcessor"]
        E -- "implements" --> F["ComponentProcessor"]
    end

    subgraph "Rust Engine"
        F -- "scheduled by" --> G["runtime::get_runtime"]
        G -- "manages" --> H["ComponentInner"]
        H -- "persists via" --> I["AppStore"]
    end

    D -- "proxies" --> J["PyAppOpHandle"]
    J -- "watches" --> K["ProcessingStats"]
```
**Sources**: [python/cocoindex/_internal/function.py:52-58](), [rust/py/src/component.rs:42-84](), [rust/core/src/engine/component.rs:108-148](), [rust/core/src/engine/app.rs:38-85]().

**Diagram: State Persistence and Memoization**
```mermaid
graph LR
    subgraph "Input State"
        A["StablePath"]
        B["Fingerprint"]
    end

    subgraph "LMDB Storage"
        C["DbEntryKey"]
        D["ComponentMemoizationInfo"]
        E["TargetStateEntry"]
    end

    subgraph "Execution Logic"
        F["use_or_invalidate_component_memoization"]
        G["update_component_memo_states"]
    end

    A --> C
    B --> D
    C --> F
    D --> F
    F -- "Cache Hit" --> H["Reuse ReturnValue"]
    F -- "Cache Miss" --> I["Re-run Process"]
    I --> G
    G --> D
```
**Sources**: [rust/core/src/engine/execution.rs:87-162](), [rust/core/src/state/db_schema.rs:1-125](), [rust/core/src/engine/context.rs:37-65]().

---

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ABI3** | Stable Python C-API version target for binary wheels. | [rust/py/src/lib.rs:26-28]() |
| **AdmissionPool** | Semaphore-based limiter for concurrent inflight component tasks. | [rust/core/src/engine/context.rs:42-45]() |
| **App Namespace** | Isolation prefix for multiple app states sharing an LMDB instance. | [python/cocoindex/_internal/app.py:178-183]() |
| **Batching** | Grouping multiple elements for vectorized operations (e.g., embeddings). | [python/cocoindex/_internal/function.py:38-42]() |
| **ContextKey** | Global key for sharing resources (connections, models) across components. | [python/cocoindex/_internal/api.py:80-81]() |
| **LiveComponent** | Component variant that remains active to process streaming events. | [rust/core/src/engine/live_component.rs]() |
| **Logic Fingerprint**| AST/bytecode hash used for automatic code change detection. | [python/cocoindex/_internal/function.py:52-57]() |
| **Maturin** | Build system compiling Rust extensions into Python packages. | [rust/py/src/lib.rs:26-28]() |
| **Prek** | Pre-commit hook execution utility for local repository checks. | [rust/py/src/lib.rs:26-28]() |
| **StableKey** | Atomic segment identifier within a hierarchical `StablePath`. | [rust/core/src/state/stable_path.rs:20-22]() |
| **StablePath** | Deterministic path identifying component instances across runs. | [rust/core/src/state/stable_path.rs:20-22]() |
| **TargetActionSink** | Interface for applying external batch mutations to target stores. | [rust/core/src/engine/target_state.rs:126-163]() |
| **Tombstone Cleanup**| Garbage collection pass removing states of deleted components. | [rust/core/src/engine/component.rs:114-118]() |
| **Two-Phase Processing**| Engine separation of build/computation phase from state commit phase. | [rust/core/src/engine/component.rs:13-16]() |

**Sources**: [rust/py/src/lib.rs:26-28](), [rust/core/src/engine/context.rs:42-45](), [python/cocoindex/_internal/app.py:178-183](), [python/cocoindex/_internal/function.py:38-57](), [python/cocoindex/_internal/api.py:80-81](), [rust/core/src/state/stable_path.rs:20-22](), [rust/core/src/engine/target_state.rs:126-163](), [rust/core/src/engine/component.rs:13-118]().