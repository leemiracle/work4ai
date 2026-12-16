<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/llmwiki · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [docs/mcp-tools.md](docs/mcp-tools.md)
- [packages/core/src/constants.ts](packages/core/src/constants.ts)

</details>



This glossary defines the technical terms, abbreviations, and domain concepts used throughout the LLM Wiki codebase. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific implementation details in `@llmwiki/core` and `llmwiki`.

## Core Layers & Concepts

### Raw Sources
An immutable human-curated collection of source documents (articles, papers, notes, or data files) stored in `.wiki/raw/` [README.md:26-26](), [ARCHITECTURE.md:38-46](). The LLM reads from this layer during ingestion but never modifies these files [README.md:26-26]().
*   **Implementation**: Managed by `sources.ts`, which extracts metadata like file size and modification timestamps [packages/core/src/sources.ts:1-1]().
*   **Sources**: [README.md:26-26](), [ARCHITECTURE.md:38-46](), [packages/core/src/sources.ts:1-1]()

### Wiki Layer
The generated markdown files representing the compiled knowledge base, owned entirely by the LLM under `.wiki/wiki/` [README.md:27-27](), [ARCHITECTURE.md:47-57](). Humans read but do not manually edit files in this layer [README.md:27-27]().
*   **Implementation**: Managed via page read/write operations in `wiki.ts` [packages/core/src/wiki.ts:26-39]().
*   **Sources**: [README.md:27-27](), [ARCHITECTURE.md:47-57](), [packages/core/src/wiki.ts:26-39]()

### AGENTS.md Schema
The prescriptive conventions document located at the root of the wiki that instructs the LLM on wiki structure, naming conventions, workflows, frontmatter schemas, and lint rules [ARCHITECTURE.md:58-66](). It co-evolves over time between human and LLM [README.md:28-28](), [ARCHITECTURE.md:58-66]().
*   **Implementation**: Initialized via `initWiki` in `init.ts` [packages/core/src/init.ts:101-101]().
*   **Sources**: [README.md:28-28](), [ARCHITECTURE.md:58-66](), [packages/core/src/init.ts:101-101]()

### Entities and Concepts
Typed wiki pages categorizing distinct elements of the knowledge base. **Entities** represent concrete subjects (people, products, organizations, places), while **Concepts** represent abstract ideas, patterns, or techniques [README.md:74-75](). Both are distinguished via YAML frontmatter `type` fields [ARCHITECTURE.md:53-53]().
*   **Implementation**: Created via helper functions such as `createEntityPage` and `createConceptPage` in `wiki.ts` [packages/core/src/wiki.ts:91-92]().
*   **Sources**: [README.md:74-75](), [ARCHITECTURE.md:53-53](), [packages/core/src/wiki.ts:91-92]()

### Backlinks
Reverse references identifying all wiki pages that contain a markdown link pointing to the currently active page [README.md:77-77](), [ARCHITECTURE.md:97-97]().
*   **Implementation**: Resolved dynamically by `backlinks.ts` [packages/core/src/backlinks.ts:1-1]() and surfaced in the VS Code Backlinks tree view.
*   **Sources**: [README.md:77-77](), [ARCHITECTURE.md:97-97](), [packages/core/src/backlinks.ts:1-1]()

### Frontmatter
YAML metadata blocks situated at the top of markdown files, delimited by `---` [ARCHITECTURE.md:53-53](), [packages/core/src/wiki.ts:11-19](). It contains properties such as `type`, `title`, and `tags`.
*   **Implementation**: Parsed using `gray-matter` in `@llmwiki/core` [ARCHITECTURE.md:73-73]().
*   **Sources**: [ARCHITECTURE.md:53-53](), [ARCHITECTURE.md:73-73](), [packages/core/src/wiki.ts:11-19]()

### Orphan Pages
Generated wiki pages that possess no inbound links from other pages and are missing from the content index (`index.md`) [docs/mcp-tools.md:87-87](), [packages/core/src/lint.ts:8-13](). These are flagged during lint checks.
*   **Sources**: [docs/mcp-tools.md:87-87](), [packages/core/src/lint.ts:8-13]()

### Lint Findings
Health issues classified by severity (`error`, `warning`, `info`) and category (`broken-links`, `orphan-pages`, `index-completeness`, `stale-entries`, `missing-pages`, `frontmatter-validation`) detected across the wiki structure [docs/mcp-tools.md:167-173](), [packages/core/src/lint.ts:8-13]().
*   **Implementation**: Evaluated by `lintWiki` in `lint.ts` [packages/core/src/lint.ts:98-98]() and auto-repaired via `lintFix`.
*   **Sources**: [docs/mcp-tools.md:167-173](), [packages/core/src/lint.ts:8-13](), [packages/core/src/lint.ts:98-98]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. The standard protocol used to expose wiki read and write tools to LLMs. | `[packages/core/src/mcp/server.ts:1-1]()` |
| **VSIX** | Visual Studio Code extension package format used for offline or direct distribution. | `[README.md:64-68]`, `[ARCHITECTURE.md:76-76]()` |
| **Smart Ingest** | An intelligent ingestion workflow combining file ingestion, LLM-powered text extraction/enrichment, context injection, and index updates. | `[README.md:96-105]`, `[packages/core/src/ingest-context.ts:1-1]()` |
| **Slug** | A URL-friendly, lowercase, hyphenated alphanumeric version of a title used for filenames. | `[packages/core/src/utils.ts:5-11]()` |

Sources: [README.md:64-68](), [README.md:96-105](), [ARCHITECTURE.md:76-76](), [packages/core/src/utils.ts:5-11](), [packages/core/src/ingest-context.ts:1-1](), [packages/core/src/mcp/server.ts:1-1]()

## Data Flow Diagrams

### Natural Language Space to Code Entity Space: Smart Ingestion
This diagram maps a user's request to ingest sources into the concrete functions and files responsible for executing the smart ingestion pipeline.

"Ingestion Flow: User Request to Code Execution"
```mermaid
graph TD
    User["User: 'Ingest paper.pdf'"] -- "llmwiki.ingest" --> CMD["commands.ts: llmwiki.ingest"]
    CMD -- "calls" --> LLI["llmIngest.ts: llmIngestPipeline"]
    LLI -- "extracts text" --> EXT["extractText.ts: extractText"]
    LLI -- "LLM Enrichment" --> LM["VS Code Language Model API"]
    LM -- "returns metadata" --> LLI
    LLI -- "calls" --> CORE["ingest.ts: ingestSource"]
    CORE -- "writes" --> RAW[".wiki/raw/paper.pdf"]
    CORE -- "calls" --> WIKI["wiki.ts: writePage"]
    WIKI -- "writes" --> PAGE[".wiki/wiki/sources/paper-pdf.md"]
    CORE -- "updates" --> IDX["index-ops.ts: addEntry"]
    IDX -- "modifies" --> IDXF[".wiki/wiki/index.md"]
```
Sources: [packages/vscode/src/commands.ts:68-71](), [packages/core/src/ingest.ts:1-1](), [packages/core/src/wiki.ts:35-39](), [packages/core/src/index-ops.ts:157-164]()

### Natural Language Space to Code Entity Space: Maintenance & Lint Repair
This diagram bridges a user prompt to fix the wiki with the underlying lint analysis and auto-repair codebase components.

"Maintenance Flow: Health Checks and Repair"
```mermaid
graph TD
    User["User: 'Fix my wiki'"] -- "@wiki /fix" --> CP["chatParticipant.ts: handleFix"]
    CP -- "triggers" --> LINT["lint.ts: lintWiki"]
    LINT -- "checks" --> IDX["index-ops.ts: readIndex"]
    LINT -- "scans" --> WIKI["wiki.ts: listPages"]
    LINT -- "returns" --> FIND["LintFinding[]"]
    FIND -- "processed by" --> FIX["lint-fix.ts: lintFix"]
    FIX -- "repairs" --> WWRITE["wiki.ts: writePage"]
    FIX -- "cleans" --> IREM["index-ops.ts: removeEntry"]
```
Sources: [packages/core/src/lint.ts:46-49](), [packages/core/src/wiki.ts:41-41](), [packages/core/src/index-ops.ts:170-177](), [packages/vscode/package.json:56-58]()

## Domain Concepts

### Ingestion Pipeline
The multi-step process of transitioning raw files into structured wiki content:
1.  **Text Extraction**: Converting binary documents (PDFs, DOCX, images) into plain text using `extractText.ts`.
2.  **LM Enrichment**: Querying the VS Code Language Model API to derive structured titles, summaries, and tags [packages/vscode/src/llmIngest.ts:1-1]().
3.  **Wiki Creation**: Emitting the source wiki page and updating `index.md` and `log.md`.
*   **Sources**: [packages/vscode/src/llmIngest.ts:1-1]()

### Lint Categories
Categories of structural checks performed during `lintWiki` execution [packages/core/src/lint.ts:46-49]():
*   `broken-links`: References pointing to non-existent markdown files.
*   `orphan-pages`: Pages lacking inbound links or index entries.
*   `index-completeness`: Ensuring all files in `wiki/` are cataloged in `index.md`.
*   `stale-entries`: Index entries referring to deleted files.
*   `missing-pages`: Pages referenced in links that have not yet been authored.
*   `frontmatter-validation`: Enforcing required frontmatter fields (e.g., `type`, `title`) [packages/core/src/lint.ts:8-13]().
*   **Sources**: [packages/core/src/lint.ts:8-13](), [packages/core/src/lint.ts:46-49]()

### Search Scoring
The ranking heuristic implemented in `queryWiki` [packages/core/src/query.ts:1-1]() for full-text search across the wiki index:
*   **Title Match**: Weighted 3x.
*   **Summary Match**: Weighted 2x.
*   **Body Match**: Weighted 1x.
*   **Sources**: [packages/core/src/query.ts:1-1]()