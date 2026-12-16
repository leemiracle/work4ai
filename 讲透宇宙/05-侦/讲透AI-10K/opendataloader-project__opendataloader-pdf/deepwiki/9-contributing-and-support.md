<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 9 Contributing and Support · fetched 2026-11-19 -->

# Contributing and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SUPPORT.md](SUPPORT.md)
- [examples/python/batch/README.md](examples/python/batch/README.md)
- [examples/python/batch/batch_processing.py](examples/python/batch/batch_processing.py)
- [examples/python/batch/requirements.txt](examples/python/batch/requirements.txt)

</details>



This page provides technical guidelines for contributing to the `opendataloader-pdf` project and obtaining support. It covers the multi-language development environment, the automated AI safety and triage systems, and the mandatory synchronization steps required when modifying the core Java engine.

## Support Channels and AI Triage

The project utilizes a multi-stage GitHub Issues workflow, incorporating AI-powered automation to assist maintainers in triaging, analyzing, and fixing reported issues.

### AI-Powered Issue Workflow
When an issue is submitted, it undergoes an automated processing pipeline:

1.  **Triage**: The system checks for duplicates, spam, and project scope [SUPPORT.md:15-15]().
2.  **Analyze**: An AI agent scans the codebase to understand the technical context and propose an approach [SUPPORT.md:16-16]().
3.  **Fix**: For eligible issues, the system automatically generates a Pull Request [SUPPORT.md:17-17]().

### Issue Labels and Status
| Label | Meaning |
| :--- | :--- |
| `fix/auto-eligible` | The AI agent can attempt an automatic fix [SUPPORT.md:25-25](). |
| `fix/manual-required` | Requires human intervention and expert review [SUPPORT.md:26-26](). |
| `fix/comment-only` | Resolved via discussion; no code changes required [SUPPORT.md:27-27](). |
| `Question` | Used for general usage inquiries [CONTRIBUTING.md:27-28](). |

**Sources:** [SUPPORT.md:9-28](), [CONTRIBUTING.md:21-28]()

---

## Development Environment Setup

Contributing to this project requires a polyglot environment to handle the Java core and its Python/Node.js wrappers.

### Prerequisites
| Tool | Version | Purpose |
| :--- | :--- | :--- |
| **Java** | 11+ | Core processing engine [CONTRIBUTING.md:75-75]() |
| **Maven** | Latest | Java build system [CONTRIBUTING.md:75-75]() |
| **Python** | 3.10+ | Python bindings and Hybrid backend [CONTRIBUTING.md:75-75](), [examples/python/batch/batch_processing.py:9-9]() |
| **uv** | Latest | Python package and environment management [CONTRIBUTING.md:75-75]() |
| **Node.js** | 20+ | Node.js bindings and sync scripts [CONTRIBUTING.md:75-75]() |
| **pnpm** | Latest | Node.js package management [CONTRIBUTING.md:75-75]() |

**Sources:** [CONTRIBUTING.md:73-76](), [examples/python/batch/batch_processing.py:9-9]()

---

## Code Contribution Workflow

### Step-by-Step Submission
1.  **Fork and Clone**: Fork the repository and clone your fork locally [CONTRIBUTING.md:59-65]().
2.  **Branching**: Create a feature branch [CONTRIBUTING.md:67-71]().
3.  **Build**: Execute `npm run build-java` to compile the core engine [CONTRIBUTING.md:80-80]().
4.  **Sync (Critical)**: If you modify any CLI options in Java, you **must** run `npm run sync` to regenerate bindings for Python and Node.js. Forgetting this breaks the wrappers [CONTRIBUTING.md:82-86]().
5.  **Benchmark**: Run `./scripts/bench.sh`. CI will fail if performance or extraction quality scores drop below established thresholds [CONTRIBUTING.md:105-105]().
6.  **Commit**: Use the `git commit -s` flag to include the mandatory **Signed-off-by** line for the Developer Certificate of Origin (DCO) [CONTRIBUTING.md:122-133]().

### The Sync Pipeline
The project uses a "Single Source of Truth" model where Java CLI options drive the other languages.

**Diagram: Natural Language Space to Code Entity Space (Sync Pipeline)**

```mermaid
graph TD
    subgraph "Java Core Engine (Source of Truth)"
        J_CLI["CLIOptions.java"] -- "Defines flags" --> J_EXP["CLIOptions.exportOptionsAsJson()"]
    end

    subgraph "Intermediary Artifacts"
        J_EXP -- "npm run sync" --> OJ["options.json"]
    end

    subgraph "Generated Code Entities"
        OJ -- "generate-options.mjs" --> PY_G["cli_options_generated.py"]
        OJ -- "generate-options.mjs" --> TS_G["cli-options.generated.ts"]
    end

    subgraph "End User Interface"
        PY_G -- "Imported by" --> PY_CONV["opendataloader_pdf.convert()"]
    end
```

**Sources:** [CONTRIBUTING.md:82-86](), [examples/python/batch/batch_processing.py:28-33]()

---

## Technical Standards

### Coding Style and Guidelines
*   Follow existing code conventions and run linters/formatters before committing [CONTRIBUTING.md:101-103]().
*   Write unit tests for any new or changed logic [CONTRIBUTING.md:104-104]().
*   Keep changes minimal and focused [CONTRIBUTING.md:106-106]().

### Commit Types
| Type | Usage |
| :--- | :--- |
| `Add` | Implementation of a new feature [CONTRIBUTING.md:118-118]() |
| `Fix` | Resolution of a bug [CONTRIBUTING.md:119-119]() |
| `Update` | General code updates or maintenance [CONTRIBUTING.md:120-120]() |

### High-Level Implementation Flow
The following diagram maps the high-level contribution flow to specific code execution paths.

**Diagram: Contribution and Batch Processing Flow**

```mermaid
graph LR
    subgraph "Contributor Workflow"
        PR["Pull Request"] --> CI["GitHub Actions"]
        CI --> BENCH["scripts/bench.sh"]
    end

    subgraph "Python Batch Execution"
        B_PY["batch_processing.py"] -- "Calls" --> P_RUN["opendataloader_pdf.convert()"]
        P_RUN -- "Executes" --> J_CLI_EXEC["Java CLI Entry Point"]
    end

    BENCH -- "Validates" --> J_CLI_EXEC
```

**Sources:** [CONTRIBUTING.md:95-105](), [examples/python/batch/batch_processing.py:26-33]()

---

## Batch Processing Support

For high-throughput requirements, contributors and users are encouraged to use batch processing to avoid JVM startup overhead.

### Batch Implementation Details
The `opendataloader_pdf.convert()` function in the Python wrapper supports multiple input types to optimize performance:
*   **File List**: Passing a `list[str]` of PDF paths to `input_path` [examples/python/batch/batch_processing.py:28-33]().
*   **Directory**: Passing a directory string to `input_path` to recursively find all PDFs [examples/python/batch/batch_processing.py:40-45]().

This ensures that only a single JVM instance is invoked for the entire batch, significantly reducing total execution time compared to sequential CLI calls [examples/python/batch/README.md:17-17]().

**Sources:** [examples/python/batch/batch_processing.py:26-46](), [examples/python/batch/README.md:1-17]()

---

