<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 7 Configuration & Infrastructure · fetched 2026-11-12 -->

# Configuration & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/.gitignore
- .claude/agents/pacing-checker.md
- .claude/scripts/data_modules/api_client.py
- .claude/scripts/data_modules/config.py
- .claude/scripts/requirements.txt
- .claude/settings.local.json

</details>



This section documents the foundational infrastructure, configuration resolution logic, and environment setup required for the Webnovel Writer system. The system employs a multi-layered configuration strategy that bridges the CLI environment, the local project data, and the global user settings.

## Configuration Resolution Strategy

The system resolves configuration through a hierarchical lookup process, ensuring that local project overrides take precedence over global defaults. This is primarily managed by the `DataModulesConfig` class and helper functions in the data modules.

### Configuration Hierarchy
1.  **Environment Variables**: Highest priority. Loaded from the shell or a `.env` file in the project root [ .claude/scripts/data_modules/config.py:7-9, 17-37]().
2.  **Global UI Config**: The system attempts to read from `~/.webnovel_writer/config/ai_config.json` to synchronize settings with the Web UI [ .claude/scripts/data_modules/config.py:42-73]().
3.  **DataModulesConfig Defaults**: Hardcoded fallback values for thresholds, timeouts, and API endpoints [ .claude/scripts/data_modules/config.py:111-203]().

### DataModulesConfig Class
The `DataModulesConfig` class serves as the central source of truth for all data-related parameters, including database paths, API concurrency limits, and narrative pacing constraints [ .claude/scripts/data_modules/config.py:77-203]().

| Category | Key Parameters | Purpose |
| :--- | :--- | :--- |
| **Project Paths** | `state_file`, `index_db`, `chapters_dir` | Defines the v5.1 hybrid storage layout [ .claude/scripts/data_modules/config.py:83-108](). |
| **API Tuning** | `embed_concurrency`, `api_max_retries` | Controls throughput for RAG and extraction [ .claude/scripts/data_modules/config.py:133-144](). |
| **RAG/Retrieval** | `vector_top_k`, `rrf_k`, `bm25_top_k` | Parameters for the hybrid search fusion [ .claude/scripts/data_modules/config.py:146-154](). |
| **Pacing (Strand)** | `strand_quest_max_consecutive` | Hard constraints for the Strand Weave system [ .claude/scripts/data_modules/config.py:198-203](). |

**Sources:** [ .claude/scripts/data_modules/config.py:7-203]()

## Infrastructure Components

The infrastructure consists of Python-based utilities, API clients for LLM services, and security measures for data integrity.

### API & Connectivity
The `EmbeddingAPIClient` manages connections to embedding and reranking services. It supports three rerank modes: `openai` (standard /v1/rerank), `modal` (custom), and `embedding` (cosine similarity fallback) [ .claude/scripts/data_modules/api_client.py:4-18]().

### Configuration Flow Diagram
The following diagram illustrates how configuration data flows from the environment and disk into the code entities.

**Configuration Resolution Flow**
```mermaid
graph TD
    ENV[".env / Shell Variables"] -->|Priority 1| DMC["DataModulesConfig (Code Entity)"]
    UI_JSON["~/.webnovel_writer/config/ai_config.json"] -->|Priority 2| DMC
    DEFAULTS["Hardcoded Defaults"] -->|Priority 3| DMC

    DMC -->|Provides Paths| SM["StateManager (state.json)"]
    DMC -->|Provides Paths| IM["IndexManager (index.db)"]
    DMC -->|Provides API Keys| AC["EmbeddingAPIClient"]
    
    AC -->|Uses| SEM["asyncio.Semaphore"]
    AC -->|Calls| EP["/v1/embeddings"]
```
**Sources:** [ .claude/scripts/data_modules/config.py:17-73](), [ .claude/scripts/data_modules/api_client.py:38-56]()

## Environment & Dependencies

The system requires Python 3.8+ and relies on a minimal set of core dependencies to maintain portability across CLI and Web environments.

### Python Dependencies
Core dependencies are managed via `.claude/scripts/requirements.txt` [ .claude/scripts/requirements.txt:1-10]():
- `aiohttp`: Used by `EmbeddingAPIClient` for asynchronous API calls [ .claude/scripts/data_modules/api_client.py:21, 52-56]().
- `filelock`: Used by `StateManager` to prevent race conditions during atomic writes to `state.json` [ .claude/scripts/requirements.txt:6]().

### Project Structure & Git
The `.claude/.gitignore` ensures that environment-specific files, virtual environments, and temporary test artifacts are not committed to version control [ .claude/.gitignore:1-28](). Local permissions for the Claude Code environment (such as allowed bash commands and script execution) are defined in `.claude/settings.local.json` [ .claude/settings.local.json:1-32]().

## Child Pages

### [Python Scripts & Utilities](#7.1)
Covers the standalone utility layer located in `.claude/scripts/`. This includes the `workflow_manager.py` for session recovery, `status_reporter.py` for health checks, and `archive_manager.py` for database pruning.
For details, see [Python Scripts & Utilities](#7.1).

### [Testing & Data Integrity](#7.2)
Documents the validation framework, including the `pytest` suite in `data_modules/tests/` and stress-test scripts designed to verify system stability at 500-chapter scales. Covers the atomic write guarantees and index recovery procedures.
For details, see [Testing & Data Integrity](#7.2).

**Sources:** [ .claude/scripts/requirements.txt:1-10](), [ .claude/.gitignore:1-28](), [ .claude/settings.local.json:1-32](), [ .claude/agents/pacing-checker.md:36-45]()

---

