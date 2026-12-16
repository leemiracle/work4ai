<!-- source: DeepWiki mcp.deepwiki.com · repo xerj-org/xerj · page 6 Autoindex Pipeline · fetched 2026-11-19 -->

# Autoindex Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [demo/usecases/autoindex/RECIPE_DRAFT.md](demo/usecases/autoindex/RECIPE_DRAFT.md)
- [docs/recipes/zero-config-indexing.md](docs/recipes/zero-config-indexing.md)
- [engine/crates/xerj-autoindex/src/catalog.rs](engine/crates/xerj-autoindex/src/catalog.rs)
- [engine/crates/xerj-autoindex/src/cli.rs](engine/crates/xerj-autoindex/src/cli.rs)
- [engine/crates/xerj-autoindex/src/detect/e2e.rs](engine/crates/xerj-autoindex/src/detect/e2e.rs)
- [engine/crates/xerj-autoindex/src/esclient.rs](engine/crates/xerj-autoindex/src/esclient.rs)
- [engine/crates/xerj-autoindex/src/extract/code.rs](engine/crates/xerj-autoindex/src/extract/code.rs)
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs](engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs)
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs](engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs)
- [engine/crates/xerj-autoindex/src/lib.rs](engine/crates/xerj-autoindex/src/lib.rs)
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs](engine/crates/xerj-autoindex/src/reconcile_plan.rs)
- [engine/crates/xerj-server/src/brain.rs](engine/crates/xerj-server/src/brain.rs)
- [landing/for-agents.html](landing/for-agents.html)
- [landing/index.html](landing/index.html)
- [landing/llms-full.txt](landing/llms-full.txt)
- [landing/llms.txt](landing/llms.txt)
- [scripts/verify-release.sh](scripts/verify-release.sh)

</details>



The `xerj-autoindex` crate provides a zero-configuration pipeline to transform arbitrary folders of mixed-format files into AI-searchable indices [engine/crates/xerj-autoindex/src/lib.rs:1-4](). This capability is central to XERJ's design, enabling use cases like reference coding, codebase Q&A, security audits, and log analysis without requiring manual schema definition or complex ingest pipelines [README.md:113-120](). The `xerj autoindex <folder>` command automatically sniffs file formats, infers field types, and streams data into the XERJ engine [docs/recipes/zero-config-indexing.md:20-29]().

The autoindex pipeline is designed to be robust, handling various file types including JSONL, JSON, CSV, logs, SQL, SQLite, PDF, DOCX, HTML, XML, YAML, plain text, and gzipped files [docs/recipes/zero-config-indexing.md:20-23](). It operates as a pure ES-compatible HTTP client, ensuring it does not destabilize the server and can work against any compatible endpoint [engine/crates/xerj-autoindex/src/lib.rs:3-4]().

The pipeline is divided into distinct phases, each with specific responsibilities:

## Phase A: Walk, Sniff, and Sample

This initial phase is responsible for discovering files, identifying their content types, and inferring their structure. It involves:
- **Directory Walking**: Recursively traversing the specified folder, respecting ignore rules (e.g., `.gitignore`, `.xerjignore`) and handling symlinks [engine/crates/xerj-autoindex/src/cli.rs:49-50](). The `walk.rs` module handles the file system traversal, while `ignore_rules.rs` manages exclusion patterns [engine/crates/xerj-autoindex/src/lib.rs:22,34]().
- **Content Sniffing**: Analyzing file contents using magic bytes and structural patterns to determine the file format, rather than relying solely on file extensions [docs/recipes/zero-config-indexing.md:20-21](). The `sniff.rs` module identifies 13 format families [engine/crates/xerj-autoindex/src/lib.rs:30]().
- **Sampling**: Extracting a bounded number of records (default 500) from each file to infer field specifications (`FieldSpec`) and data types [engine/crates/xerj-autoindex/src/cli.rs:52]().
- **Type Inference**: Automatically determining appropriate data types (e.g., `keyword`, `double`, `date`) and coercions (e.g., decimal-comma CSV values to `double`) from the sampled data [docs/recipes/zero-config-indexing.md:98-101](). The `estimate.rs` and `order.rs` modules contribute to this process [engine/crates/xerj-autoindex/src/lib.rs:14,24]().

For details, see [Phase A: Walk, Sniff, and Sample](#6.1).

### Phase A Data Flow
```mermaid
graph TD
    A[Folder Path] --> B{walk::walk_dir};
    B --> C{ignore_rules::IgnoreOptions};
    C --> D[File Paths];
    D --> E{sniff::Sniffed};
    E --> F[Sniffed File Types];
    F --> G{estimate::estimate_plan};
    G --> H{order::order_plan};
    H --> I[FieldSpec Inference];
    I --> J[Sampling];
    J --> K[Prepared Records];

    subgraph "xerj-autoindex"
        B; C; E; G; H; J;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/cli.rs:49-52]()
- [engine/crates/xerj-autoindex/src/lib.rs:14]()
- [engine/crates/xerj-autoindex/src/lib.rs:22]()
- [engine/crates/xerj-autoindex/src/lib.rs:24]()
- [engine/crates/xerj-autoindex/src/lib.rs:30]()
- [engine/crates/xerj-autoindex/src/lib.rs:34]()
- [docs/recipes/zero-config-indexing.md:20-23]()
- [docs/recipes/zero-config-indexing.md:98-101]()

## Content Extractors

After sniffing and sampling, specialized content extractors process the files based on their identified formats. The `extract/` module contains implementations for various document types [engine/crates/xerj-autoindex/src/lib.rs:15](). These extractors are responsible for parsing the content and producing structured records suitable for indexing. For example, code files are processed using `tree-sitter` to extract Abstract Syntax Trees (ASTs), definitions, and symbols [engine/crates/xerj-autoindex/src/extract/code.rs:1-13](). PDF files are handled in process-isolated workers with configurable timeouts [engine/crates/xerj-autoindex/src/cli.rs:32-33](). The `infer/` module further refines extracted data by detecting entities and performing type coercions [engine/crates/xerj-autoindex/src/lib.rs:23]().

For details, see [Content Extractors](#6.2).

### Extractor Overview
```mermaid
graph TD
    A[Sniffed File Types] --> B{extract::code};
    A --> C{extract::pdf};
    A --> D{extract::html};
    A --> E{extract::sql};
    A --> F{extract::xml};
    A --> G{extract::logs};
    A --> H{extract::csv};
    A --> I{extract::json};
    A --> J{extract::jsonl};
    A --> K{extract::sqlite};
    A --> L{extract::yaml};
    A --> M{extract::plain_text};

    B --> N[Code Records (AST, defs, symbols, ax_path)];
    C --> O[PDF Records];
    D --> P[HTML Records];
    E --> Q[SQL Records];
    F --> R[XML Records];
    G --> S[Log Records];
    H --> T[CSV Records];
    I --> U[JSON Records];
    J --> V[JSONL Records];
    K --> W[SQLite Records];
    L --> X[YAML Records];
    M --> Y[Plain Text Records];

    N --> Z{infer::entity_detection};
    O --> Z; P --> Z; Q --> Z; R --> Z; S --> Z; T --> Z; U --> Z; V --> Z; W --> Z; X --> Z; Y --> Z;
    Z --> AA[Typed, Coerced Records];

    subgraph "xerj-autoindex"
        B; C; D; E; F; G; H; I; J; K; L; M; Z;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
    style R fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
    style T fill:#ace,stroke:#333,stroke-width:2px
    style U fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style V fill:#ace,stroke:#333,stroke-width:2px
    style W fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style X fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style Y fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
    style AA fill:#ace,stroke:#333,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/cli.rs:32-33]()
- [engine/crates/xerj-autoindex/src/extract/code.rs:1-13]()
- [engine/crates/xerj-autoindex/src/lib.rs:15]()
- [engine/crates/xerj-autoindex/src/lib.rs:23]()

## Phase B: Indexing, Reconciliation, and Catalog

This phase focuses on ingesting the prepared records into the XERJ engine, managing index state, and maintaining a catalog of indexed datasets. Key components include:
- **Reconciliation Plan**: Generating a plan (`reconcile_plan`) to handle changes (additions, modifications, deletions, renames) in the source folder, ensuring idempotent updates [engine/crates/xerj-autoindex/src/reconcile_plan.rs]().
- **Incremental Reconciliation**: Utilizing `generation_catalog` and `GenerationManifest` to track the state of indexed data and enable efficient incremental updates [engine/crates/xerj-autoindex/src/lib.rs:18](). The `incremental_reconcile_http_tests.rs` module provides end-to-end coverage for this process [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs:1-5]().
- **ES HTTP Client with AIMD Congestion Control**: The `esclient::Es` module provides a robust HTTP client for interacting with the XERJ engine's Elasticsearch-compatible API. It implements Additive Increase Multiplicative Decrease (AIMD) congestion control to dynamically adjust bulk admission based on server feedback (e.g., 429 responses), preventing overload [engine/crates/xerj-autoindex/src/esclient.rs:45-75]().
- **Autoindex Catalog**: A dedicated index (`.xerj-autoindex-catalog`) stores metadata about the indexed datasets, files, and duplicate files. This catalog serves as the agent-facing data map, providing insights into the indexed content [engine/crates/xerj-autoindex/src/catalog.rs:1-3]().
- **Failure Resume and Zero-Live Verification**: The pipeline is designed to resume from failures using a journal and includes mechanisms for verifying the live state of indexed documents [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs:1-7]().

For details, see [Phase B: Indexing, Reconciliation, and Catalog](#6.3).

### Indexing and Reconciliation Flow
```mermaid
graph TD
    A[Typed, Coerced Records] --> B{reconcile_plan::build_plan};
    B --> C[GenerationManifest];
    C --> D{generation_catalog::GenerationCatalog};
    D --> E[Incremental Updates];
    E --> F{sync_executor::SyncExecutor};
    F --> G{esclient::Es};
    G --> H[XERJ Engine (ES-compat API)];
    H --> I[".xerj-autoindex-catalog" Index];
    I --> J[Dataset Documents];
    I --> K[File Documents];
    I --> L[Duplicate-File Documents];

    subgraph "xerj-autoindex"
        B; C; D; F; G;
    end

    subgraph "XERJ Server"
        H; I; J; K; L;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/catalog.rs:1-3]()
- [engine/crates/xerj-autoindex/src/esclient.rs:45-75]()
- [engine/crates/xerj-autoindex/src/failure_resume_http_tests.rs:1-7]()
- [engine/crates/xerj-autoindex/src/incremental_reconcile_http_tests.rs:1-5]()
- [engine/crates/xerj-autoindex/src/lib.rs:18]()
- [engine/crates/xerj-autoindex/src/reconcile_plan.rs]()

## Progress Reporting and CLI

The `xerj-autoindex` command-line interface (CLI) provides user-friendly interaction with the pipeline, including progress reporting and decision gates.
- **Progress Reporting**: The `progress.rs` module manages a ticker thread that provides live updates on the indexing process, including estimated time of arrival (ETA) and liveness indicators [engine/crates/xerj-autoindex/src/lib.rs:26](). It supports machine-readable `xerj-progress` lines for programmatic consumption.
- **CLI Commands**: The `cli.rs` module defines the command structure for `xerj autoindex`, including `IndexCfg` for indexing, `MapCfg` for displaying the data map, and `StatusCfg` for viewing the resume journal and progress [engine/crates/xerj-autoindex/src/cli.rs:18-20,76-80,86-90]().
- **Decision Gate**: The `--max-minutes` and `--approve` flags implement a decision gate, allowing users to review and approve indexing plans that exceed a certain estimated duration [engine/crates/xerj-autoindex/src/cli.rs:60-64]().
- **`xerj brain` Wrapper**: The `xerj-server/src/brain.rs` module provides a wrapper around `xerj autoindex` for creating a "second brain," which automatically indexes a folder with relationship detection enabled and opens the console's second-brain view [engine/crates/xerj-server/src/brain.rs:1-5]().

For details, see [Progress Reporting and CLI](#6.4).

### CLI Interaction
```mermaid
graph TD
    A[User/Agent] --> B{cli::Cmd::Index};
    A --> C{cli::Cmd::Map};
    A --> D{cli::Cmd::Status};

    B --> E{gate::DecisionGate};
    E -- "Estimate > --max-minutes" --> F[User Approval (--approve)];
    F --> G[Autoindex Pipeline];

    C --> H[".xerj-autoindex-catalog" Index];
    H --> I[Data Map (CLI Output)];

    D --> J[Resume Journal];
    J --> K[Progress View (CLI Output)];

    G --> L{progress::Progress};
    L --> M[Live Progress (stderr)];

    subgraph "xerj-autoindex"
        B; C; D; E; F; G; L;
    end

    subgraph "XERJ Server"
        H; J;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [engine/crates/xerj-autoindex/src/cli.rs:18-20]()
- [engine/crates/xerj-autoindex/src/cli.rs:60-64]()
- [engine/crates/xerj-autoindex/src/cli.rs:76-80]()
- [engine/crates/xerj-autoindex/src/cli.rs:86-90]()
- [engine/crates/xerj-autoindex/src/lib.rs:26]()
- [engine/crates/xerj-server/src/brain.rs:1-5]()

---

