<!-- source: DeepWiki mcp.deepwiki.com · repo MemTensor/MemOS · page 12 Development Guide · fetched 2026-11-18 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [assets/readme/memos-agent-ecosystem.png](assets/readme/memos-agent-ecosystem.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/memos/__init__.py](src/memos/__init__.py)
- [src/memos/cli.py](src/memos/cli.py)
- [tests/api/test_search_pipeline_hooks.py](tests/api/test_search_pipeline_hooks.py)
- [tests/mem_user/test_mem_user.py](tests/mem_user/test_mem_user.py)
- [tests/memories/textual/test_tree_retriever.py](tests/memories/textual/test_tree_retriever.py)
- [tests/memories/textual/test_tree_searcher.py](tests/memories/textual/test_tree_searcher.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This guide is for developers who want to contribute to or extend MemOS. It covers environment setup, architectural patterns, extension points, testing strategies, and contribution workflows.

**Related pages:**
- For environment details, see [Development Environment Setup](#12.1)
- For architectural patterns, see [Architecture Deep Dive](#12.2)
- For adding new features, see [Extending MemOS](#12.3)
- For QA processes, see [Testing and Quality Assurance](#12.4)
- For workflow details, see [Contributing Guidelines](#12.5)

---

## Development Environment Setup

MemOS requires **Python 3.10 or higher** [pyproject.toml:11-11]() and uses **Poetry** as its primary dependency management tool [pyproject.toml:153-154](). The project supports a modular installation approach using optional dependency groups to minimize bloat for specific use cases.

### Installation and Dependencies

Developers should install the project with all development and testing tools:

```bash
# Install with all optional features and dev/test groups
poetry install --with dev,test,eval --extras all
```

**Key Dependency Groups:**
*   **Core**: Defined in the main dependencies section, including `fastapi`, `openai`, and `sqlalchemy` [pyproject.toml:38-52]().
*   **Optional Features**: Defined under `[project.optional-dependencies]`. Groups include `tree-mem` (Neo4j), `mem-scheduler` (Redis/RabbitMQ), `mem-reader` (parsers), and `pref-mem` (Milvus) [pyproject.toml:69-105]().
*   **Development & Testing**: Includes `pytest`, `ruff`, and `pre-commit` [pyproject.toml:171-187]().

For details, see [Development Environment Setup](#12.1).

**Sources:** [pyproject.toml:1-154](), [.github/workflows/python-tests.yml:46-52]()

---

## Project Structure and Module Organization

The codebase is organized into a modular hierarchy under `src/memos/`.

### System Component Map
The following diagram bridges the natural language concepts to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Entry Points (API & CLI)"
        CLI["memos.cli:main<br/>(CLI Entry)"]
        API["memos.api.server_api:app<br/>(FastAPI App)"]
    end

    subgraph "Orchestration Layer"
        MOS["memos.mem_os.main:MOS<br/>(Inherits MOSCore)"]
        Cube["memos.mem_cube.general:GeneralMemCube<br/>(Memory Container)"]
    end

    subgraph "Memory Subsystems"
        Scheduler["memos.mem_scheduler:GeneralScheduler<br/>(Task Orchestration)"]
        Searcher["memos.memories.textual.tree_text_memory.retrieve.searcher:Searcher<br/>(Retrieval Logic)"]
        Dream["memos.dream:CommunityDreamPlugin<br/>(Consolidation)"]
    end

    subgraph "Infrastructure Adapters"
        Reranker["memos.reranker.base:BaseReranker<br/>(Ranking Interface)"]
        GraphDB["BaseGraphDB<br/>(Graph Abstraction)"]
    end

    CLI --> MOS
    API --> MOS
    MOS --> Cube
    MOS --> Scheduler
    Cube --> Searcher
    Searcher --> Reranker
    MOS --> Dream
```

The top-level package exposes `MOS`, `GeneralMemCube`, and `MOSConfig` as the primary integration symbols [src/memos/__init__.py:1-20]().

**Sources:** [src/memos/__init__.py:1-20](), [pyproject.toml:63-67](), [tests/memories/textual/test_tree_searcher.py:11-24]()

---

## Architectural Patterns

MemOS utilizes several key design patterns to maintain flexibility across different AI backends and storage providers.

### Hook-Based Extensibility
The system uses a sophisticated hook system to allow plugins and internal modules to intercept execution flows. For example, search results can be modified after reranking using `H.SEARCH_RESULTS_AFTER_RERANK` or rendered differently using `H.SEARCH_CONTEXT_RENDER` [tests/api/test_search_pipeline_hooks.py:40-50]().

### Memory Taxonomy
Memory is categorized into specific types such as `WorkingMemory` and `LongTermMemory`, which dictate how the `Searcher` and `GraphRetriever` handle retrieval scopes [tests/memories/textual/test_tree_searcher.py:54-67]().

### Reranking and Formatting
Search results undergo a pipeline of reranking [tests/memories/textual/test_tree_searcher.py:68-72]() and formatting. The `rerank_knowledge_mem` function handles the final presentation of memories, including language-specific combining of extracted content and original sources [tests/api/test_search_pipeline_hooks.py:93-120]().

For details, see [Architecture Deep Dive](#12.2).

**Sources:** [tests/api/test_search_pipeline_hooks.py:1-120](), [tests/memories/textual/test_tree_searcher.py:41-83]()

---

## Extending MemOS

MemOS is designed to be extensible in several dimensions:
*   **Plugins**: The system uses entry points to register plugins like the `dream` consolidation system [pyproject.toml:66-67]().
*   **Retrieval Strategies**: The `Searcher` supports multiple modes such as `fast` (direct retrieval) and `fine` (reasoning-based retrieval) [tests/memories/textual/test_tree_searcher.py:41-128]().
*   **Custom Rerankers**: New ranking logic can be added by implementing the `BaseReranker` interface [tests/memories/textual/test_tree_searcher.py:16-17]().

For details, see [Extending MemOS](#12.3).

---

## Testing and Quality Assurance

The project maintains high code quality through automated checks and comprehensive testing.

### Automated Linting and Formatting
MemOS uses **Ruff** for linting and formatting. The CI pipeline enforces both `ruff check` and `ruff format --check` [ .github/workflows/python-tests.yml:93-96]().

### Testing Framework
Tests are executed via **pytest** and include coverage reporting.
*   **Multi-Platform CI**: GitHub Actions run tests across Ubuntu, Windows, and macOS [ .github/workflows/python-tests.yml:27-41]().
*   **Coverage Enforcement**: The CI fails if coverage drops below a specific threshold (currently 28%) [ .github/workflows/python-tests.yml:112-112]().
*   **Mocking**: Extensive use of `unittest.mock` is encouraged for isolating components like LLMs and Graph Stores during unit testing [tests/memories/textual/test_tree_searcher.py:11-24]().

For details, see [Testing and Quality Assurance](#12.4).

**Sources:** [ .github/workflows/python-tests.yml:1-113](), [tests/memories/textual/test_tree_searcher.py:1-40]()

---

## Contribution Workflow

We welcome contributions via Pull Requests.

1.  **Issue First**: Open a Bug Report or Feature Request using the provided templates to describe the problem or enhancement [ .github/ISSUE_TEMPLATE/bug-report.yml:1-5]() [ .github/ISSUE_TEMPLATE/feature-request.yml:1-5]().
2.  **Local Verification**: Ensure all dependencies are met, especially when working on optional modules like `mem-reader` or `tree-mem` [pyproject.toml:74-98]().
3.  **PR Submission**: Use the PR template to document changes, implementation approach, and testing performed [ .github/PULL_REQUEST_TEMPLATE.md:1-38]().
4.  **Review Process**: Mention a reviewer and ensure all CI checks (linting, tests, coverage) pass before merging [ .github/PULL_REQUEST_TEMPLATE.md:32-37]().

For details, see [Contributing Guidelines](#12.5).

**Sources:** [ .github/PULL_REQUEST_TEMPLATE.md:1-38](), [ .github/ISSUE_TEMPLATE/bug-report.yml:1-65](), [ .github/ISSUE_TEMPLATE/feature-request.yml:1-38]()

---

