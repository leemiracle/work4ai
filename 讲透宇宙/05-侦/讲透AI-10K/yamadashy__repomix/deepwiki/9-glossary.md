<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli/actions/defaultAction.ts](src/cli/actions/defaultAction.ts)
- [src/cli/actions/remoteAction.ts](src/cli/actions/remoteAction.ts)
- [src/cli/cliRun.ts](src/cli/cliRun.ts)
- [src/cli/types.ts](src/cli/types.ts)
- [src/config/configSchema.ts](src/config/configSchema.ts)
- [src/core/file/fileCollect.ts](src/core/file/fileCollect.ts)
- [src/core/file/fileProcess.ts](src/core/file/fileProcess.ts)
- [src/core/metrics/calculateMetrics.ts](src/core/metrics/calculateMetrics.ts)
- [src/core/metrics/calculateOutputMetrics.ts](src/core/metrics/calculateOutputMetrics.ts)
- [src/core/output/outputGeneratorTypes.ts](src/core/output/outputGeneratorTypes.ts)
- [src/core/packager.ts](src/core/packager.ts)
- [src/core/security/securityCheck.ts](src/core/security/securityCheck.ts)
- [src/shared/processConcurrency.ts](src/shared/processConcurrency.ts)
- [tests/cli/actions/defaultAction.test.ts](tests/cli/actions/defaultAction.test.ts)
- [tests/cli/actions/remoteAction.test.ts](tests/cli/actions/remoteAction.test.ts)
- [tests/cli/cliRun.test.ts](tests/cli/cliRun.test.ts)
- [tests/config/configSchema.test.ts](tests/config/configSchema.test.ts)
- [tests/core/file/fileCollect.test.ts](tests/core/file/fileCollect.test.ts)
- [tests/core/file/fileProcess.test.ts](tests/core/file/fileProcess.test.ts)
- [tests/core/metrics/calculateMetrics.test.ts](tests/core/metrics/calculateMetrics.test.ts)
- [tests/core/metrics/calculateOutputMetrics.test.ts](tests/core/metrics/calculateOutputMetrics.test.ts)
- [tests/core/metrics/diffTokenCount.test.ts](tests/core/metrics/diffTokenCount.test.ts)
- [tests/core/output/diffsInOutput.test.ts](tests/core/output/diffsInOutput.test.ts)
- [tests/core/output/outputGenerateDiffs.test.ts](tests/core/output/outputGenerateDiffs.test.ts)
- [tests/core/packager.test.ts](tests/core/packager.test.ts)
- [tests/core/packager/diffsFunctionality.test.ts](tests/core/packager/diffsFunctionality.test.ts)
- [tests/core/security/securityCheck.test.ts](tests/core/security/securityCheck.test.ts)
- [tests/integration-tests/packager.test.ts](tests/integration-tests/packager.test.ts)
- [tests/shared/processConcurrency.test.ts](tests/shared/processConcurrency.test.ts)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Repomix project. It serves as a technical reference for engineers to understand the underlying implementation and data flow.

Sources: [src/core/packager.ts:25-83](), [src/cli/actions/defaultAction.ts:33-77]()

---

## Core Concepts

### Pack / Packaging
The central operation of Repomix. It refers to the orchestration of searching, collecting, filtering, and formatting a repository's files into a single output string or set of files [src/core/packager.ts:76-83](). The process is managed by the `pack` function, which coordinates several sub-systems via dependency injection [src/core/packager.ts:42-63]().

Sources: [src/core/packager.ts:42-83]()

### PackResult
The standardized object returned after a successful packaging operation. It contains not only the processed file data but also comprehensive metrics and security audit results [src/core/packager.ts:25-40]().

| Property | Description | Code Pointer |
| :--- | :--- | :--- |
| `totalTokens` | Total LLM token count for the entire output. | [src/core/packager.ts:28]() |
| `processedFiles` | Array of files after comment removal and compression. | [src/core/packager.ts:37]() |
| `suspiciousFilesResults` | Results from the security/secret scanning phase. | [src/core/packager.ts:34]() |
| `safeFilePaths` | List of files that passed security checks. | [src/core/packager.ts:38]() |
| `skippedFiles` | Metadata about files excluded due to size or binary status. | [src/core/packager.ts:39]() |

Sources: [src/core/packager.ts:25-40]()

---

## Execution Pipeline

Repomix uses a multi-phase pipeline to transform a raw repository into an AI-friendly format.

### 1. Search & Filter
The system identifies files using glob patterns and respects ignore rules (`.gitignore`, `.ignore`, and `.repomixignore`) [src/core/packager.ts:104-109]().
*   **Entity**: `searchFiles` [src/core/packager.ts:11]()
*   **Logic**: Uses `rootDir` and `config` to find valid file paths and empty directories [src/core/packager.ts:104-109](). It handles path normalization and escapes glob patterns for paths with special characters like parentheses [src/core/file/fileSearch.ts:64-70](). It also includes logic to detect empty directories if configured [src/core/packager.ts:119-136]().

Sources: [src/core/packager.ts:11](), [src/core/packager.ts:104-136](), [src/core/file/fileSearch.ts:64-70]()

### 2. Collection
Files are read from the disk into memory [src/core/packager.ts:171-181]().
*   **Entity**: `collectFiles` [src/core/packager.ts:6]()
*   **Logic**: Reads file contents and handles skipping logic for large or binary files [src/core/packager.ts:176-181]().

Sources: [src/core/packager.ts:6](), [src/core/packager.ts:171-181]()

### 3. Security Validation
Scans file contents for secrets or sensitive data using `Secretlint` integrated via worker threads [src/core/packager.ts:21-22]().
*   **Entity**: `validateFileSafety` [src/core/packager.ts:22]()
*   **Behavior**: Filters out "suspicious" files from the final output to prevent data leaks [src/core/packager.ts:21-22](). The implementation uses `runSecurityCheck` which groups files into batches to reduce IPC overhead [src/core/security/securityCheck.ts:24-25]().

Sources: [src/core/packager.ts:21-22](), [src/core/security/securityCheck.ts:24-25]()

### 4. Processing
Applies transformations like comment removal, empty line stripping, and Tree-sitter based compression [src/core/packager.ts:9-10]().
*   **Entity**: `processFiles` [src/core/packager.ts:9]()
*   **Logic**: Operates on `rawFiles` to produce `processedFiles` [src/core/packager.ts:187-195](). This phase can utilize worker threads for heavy transforms like compression or comment removal, or run lightweight transforms directly on the main thread [src/core/file/fileProcess.ts:117-164]().

Sources: [src/core/packager.ts:9-10](), [src/core/file/fileProcess.ts:117-164]()

### 5. Output Generation
Formats the processed data into XML, Markdown, JSON, or Plain text [src/core/packager.ts:19]().
*   **Entity**: `produceOutput` [src/core/packager.ts:19]()
*   **Mechanism**: Supports single or split output files based on size limits [src/config/configSchema.ts:87]() [src/core/packager.ts:19]().

Sources: [src/core/packager.ts:19](), [src/config/configSchema.ts:87]()

### 6. Metrics Calculation
Calculates character and token counts for the final generated output [src/core/packager.ts:16]().
*   **Entity**: `calculateMetrics` [src/core/packager.ts:16]()
*   **Tooling**: Utilizes a worker-based task runner [src/core/metrics/calculateMetrics.ts:13-22](). This phase includes a "warm-up" mechanism for the metrics worker pool to pre-initialize the tokenizer in parallel [src/core/metrics/calculateMetrics.ts:79-99]().

Sources: [src/core/packager.ts:16](), [src/core/metrics/calculateMetrics.ts:13-99]()

---

## Architecture Diagrams

### Code Entity Space: The `pack` Pipeline
This diagram maps the high-level "Natural Language" stages to the specific code entities that execute them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FindFiles"]
        B["ReadData"]
        C["ScanSecrets"]
        D["CleanCode"]
        E["FormatOutput"]
        F["CalculateMetrics"]
    end

    subgraph "CodeEntitySpace"
        A --> searchFiles["searchFiles() [src/core/packager.ts:11]"]
        B --> collectFiles["collectFiles() [src/core/packager.ts:6]"]
        C --> validateFileSafety["validateFileSafety() [src/core/packager.ts:22]"]
        D --> processFiles["processFiles() [src/core/packager.ts:9]"]
        E --> produceOutput["produceOutput() [src/core/packager.ts:19]"]
        F --> calculateMetrics["calculateMetrics() [src/core/packager.ts:16]"]
    end

    searchFiles -->|"filePaths"| collectFiles
    collectFiles -->|"rawFiles"| validateFileSafety
    validateFileSafety -->|"safeRawFiles"| processFiles
    processFiles -->|"processedFiles"| produceOutput
    produceOutput -->|"output"| calculateMetrics
```
Sources: [src/core/packager.ts:6-22](), [src/core/packager.ts:104-182]()

### Code Entity Space: Metrics Worker Management
This diagram shows the relationship between the metrics orchestration and the worker threads, including the concurrency management and cache integration.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["StartMetricsCalculation"]
        W["WorkerPoolManagement"]
        C["TokenCountCache"]
    end

    subgraph "CodeEntitySpace"
        M --> calculateMetrics["calculateMetrics() [src/core/metrics/calculateMetrics.ts:149]"]
        calculateMetrics --> createMetricsTaskRunner["createMetricsTaskRunner() [src/core/metrics/calculateMetrics.ts:79]"]
        createMetricsTaskRunner --> initTaskRunner["initTaskRunner() [src/shared/processConcurrency.ts:3]"]
        calculateMetrics --> loadTokenCountCache["loadTokenCountCache() [src/core/packager.ts:17]"]
        createMetricsTaskRunner --> tokenCountCacheSeenMarkerExistsSync["tokenCountCacheSeenMarkerExistsSync() [src/core/metrics/calculateMetrics.ts:20]"]
        initTaskRunner --> createWorkerPool["createWorkerPool() [src/shared/processConcurrency.js:3]"]
    end

    calculateMetrics -->|"calls"| createMetricsTaskRunner
    calculateMetrics -->|"awaits"| loadTokenCountCache
    createMetricsTaskRunner -->|"creates"| initTaskRunner
    initTaskRunner -->|"uses"| createWorkerPool
    createMetricsTaskRunner -->|"checks cache status"| tokenCountCacheSeenMarkerExistsSync
```
Sources: [src/core/metrics/calculateMetrics.ts:13-99](), [src/core/metrics/calculateMetrics.ts:149-160](), [src/core/packager.ts:17](), [src/shared/processConcurrency.js:3]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CWD** | Current Working Directory. The base path for all file operations and config discovery. | [src/cli/actions/defaultAction.ts:38]() |
| **Tree-sitter** | An incremental parsing library used for "intelligent" code compression by extracting signatures. | [README.md:93]() |
| **Skill Generation** | A feature to generate Claude Agent Skills (structured instructions) from codebases using `--skill-generate`. | [src/core/packager.ts:59-62]() |
| **MCP** | Model Context Protocol. A standard for AI assistants to interact with local tools provided by Repomix. | [src/cli/actions/defaultAction.ts:53-57]() |
| **Split Output** | Breaking the packed output into multiple files when a size threshold is reached. | [src/config/configSchema.ts:87]() |
| **Metrics Task Runner** | A worker-pool based system to parallelize token counting, optimized with a "warmup" phase. | [src/core/metrics/calculateMetrics.ts:79-99]() |
| **Token Count Cache** | A mechanism to store and reuse per-file token counts, reducing CPU usage on subsequent runs. | [src/core/packager.ts:17]() |
| **Valibot** | Schema validation library used for configuration and data integrity. | [src/cli/actions/defaultAction.ts:2]() |
| **Git Worktree** | Support for identifying if a path is a git worktree reference file. | [src/core/file/fileSearch.ts:45-58]() |
| **Semantic Suggestion Map** | A mapping of conceptually related terms (e.g., "blacklist" to "--ignore") used to provide CLI suggestions. | [src/cli/cliRun.ts:16-49]() |
| **Migration Action** | Logic to upgrade legacy `repopack.config.json` files to the current `repomix.config.*` format. | [src/cli/actions/defaultAction.ts:47-49]() |
| **Parsable Style** | A mode that escapes special characters to ensure output validity (e.g., XML/Markdown) when containing breaking code. | [src/cli/cliRun.ts:112-114]() |
| **Confine To Base Dir** | A security measure used in sandboxed environments (like MCP) to drop files resolving outside the target directory. | [src/core/packager.ts:70-74]() |
| **File Processor** | An external command defined in the configuration that transforms file content before packing. | [src/config/configSchema.ts:40-55]() |
| **WorkerType** | An identifier used to load and execute specific worker modules in the concurrency pipeline. | [src/shared/processConcurrency.js:3]() |
| **Jiti** | A utility used to load TypeScript and JavaScript configuration files dynamically, avoiding Node.js module cache issues. | [src/config/configLoad.ts:77-82]() |
| **Executable Config Path** | Refers to configuration files (e.g., `.ts`, `.js`) that contain executable code, as opposed to static data files (e.g., `.json`). This distinction is important for security prompts in remote operations. | [src/config/configLoad.ts:154-155]() |

Sources: [src/core/packager.ts:17-74](), [src/core/metrics/calculateMetrics.ts:79-99](), [src/cli/actions/defaultAction.ts:2-57](), [src/cli/cliRun.ts:16-114](), [src/config/configSchema.ts:40-87](), [src/core/file/fileSearch.ts:45-58](), [src/shared/processConcurrency.js:3](), [README.md:93](), [src/config/configLoad.ts:77-82](), [src/config/configLoad.ts:154-155]()