<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libs/core/README.md](libs/core/README.md)
- [libs/core/langchain_core/version.py](libs/core/langchain_core/version.py)
- [libs/core/pyproject.toml](libs/core/pyproject.toml)
- [libs/core/tests/unit_tests/runnables/__snapshots__/test_fallbacks.ambr](libs/core/tests/unit_tests/runnables/__snapshots__/test_fallbacks.ambr)
- [libs/core/tests/unit_tests/runnables/__snapshots__/test_runnable.ambr](libs/core/tests/unit_tests/runnables/__snapshots__/test_runnable.ambr)
- [libs/core/uv.lock](libs/core/uv.lock)
- [libs/langchain/README.md](libs/langchain/README.md)
- [libs/langchain/pyproject.toml](libs/langchain/pyproject.toml)
- [libs/langchain/tests/unit_tests/load/__snapshots__/test_dump.ambr](libs/langchain/tests/unit_tests/load/__snapshots__/test_dump.ambr)
- [libs/langchain/uv.lock](libs/langchain/uv.lock)
- [libs/langchain_v1/README.md](libs/langchain_v1/README.md)
- [libs/langchain_v1/langchain/__init__.py](libs/langchain_v1/langchain/__init__.py)
- [libs/langchain_v1/pyproject.toml](libs/langchain_v1/pyproject.toml)
- [libs/langchain_v1/uv.lock](libs/langchain_v1/uv.lock)
- [libs/standard-tests/README.md](libs/standard-tests/README.md)
- [libs/text-splitters/README.md](libs/text-splitters/README.md)

</details>



The LangChain monorepo serves as the core development repository for the LangChain agent engineering framework and its surrounding ecosystem [README.md:12-25](). It is organized as a multi-package Python project managed via `uv`, containing base abstractions, runtime orchestrators, legacy pipelines, third-party provider integrations, and shared utility packages.

The repository is structured to cleanly separate low-level interfaces from high-level agent implementations and vendor-specific integrations. Below is an architectural overview of how the monorepo packages interrelate:

Title: Monorepo Package Architecture Overview
```mermaid
graph TD
    subgraph "Core Layer"
        Core["langchain-core (libs/core)"]
    end

    subgraph "Implementation Layer"
        V1["langchain (libs/langchain_v1)"]
        Classic["langchain-classic (libs/langchain)"]
    end

    subgraph "Support and Utility Packages"
        Splitters["langchain-text-splitters (libs/text-splitters)"]
        Tests["langchain-tests (libs/standard-tests)"]
    end

    subgraph "Integration Layer"
        Partners["libs/partners/* (langchain-openai, langchain-anthropic, etc.)"]
    end

    V1 --> Core
    Classic --> Core
    Classic --> Splitters
    Partners --> Core
    Tests --> Partners
    V1 --> Partners
```
Sources: [README.md:12-25](), [libs/core/pyproject.toml:5-37](), [libs/langchain_v1/pyproject.toml:5-31](), [libs/langchain/pyproject.toml:5-34]()

The core layer provides foundational abstractions and protocols upon which all other packages build [libs/core/README.md:21-25](). The implementation layer consists of two primary packages:
- **`langchain` (`libs/langchain_v1`)**: The actively maintained implementation with modern agent architecture and workflow orchestration [libs/langchain_v1/pyproject.toml:5-31]().
- **`langchain-classic` (`libs/langchain`)**: A legacy package preserving traditional chains and agent executors, maintained for backward compatibility [libs/langchain/pyproject.toml:5-34]().

Sources: [README.md:12-25](), [libs/core/README.md:21-25](), [libs/langchain_v1/pyproject.toml:5-31](), [libs/langchain/pyproject.toml:5-34]()

---

## 1.1. Repository Layout and Packages

The `libs/` directory houses multiple independently versioned Python packages. Each package maintains its own `pyproject.toml`, `uv.lock`, and configuration files to manage metadata, dependencies, and development workflows independently [libs/langchain/pyproject.toml:1-122](). Inter-package dependencies are linked locally during development using `[tool.uv.sources]` entries, allowing editable installs that reference local paths instead of PyPI releases [libs/langchain_v1/pyproject.toml:100-106]().

Key packages include `langchain-core` for foundational runtime abstractions, `langchain` (`libs/langchain_v1`) for modern agent workflows [libs/langchain_v1/pyproject.toml:5-31](), `langchain-classic` (`libs/langchain`) for legacy chains [libs/langchain/pyproject.toml:5-34](), partner integrations in `libs/partners/*`, `langchain-text-splitters` for chunking [libs/core/pyproject.toml:87-87](), and `langchain-tests` for standard conformance suites [libs/standard-tests/README.md:16-18]().

For details, see [Repository Layout and Packages](#1.1).

Sources: [libs/core/pyproject.toml:85-88](), [libs/langchain_v1/pyproject.toml:5-106](), [libs/langchain/pyproject.toml:5-34](), [libs/standard-tests/README.md:16-18]()

---

## 1.2. Developer Setup and Workflows

Development across the LangChain monorepo relies on the `uv` toolchain for environment and dependency management [libs/langchain_v1/pyproject.toml:97-98](). Developers enter individual package directories to execute commands against local package contexts, syncing dependencies using `uv sync` and locking versions via package-specific `uv.lock` files [libs/langchain_v1/uv.lock:1-24]().

Common workflows involve package-level tool configurations for running test suites via `pytest`, code formatting and linting via `ruff`, and strict static type checking via `mypy` configurations defined in each package's `pyproject.toml` [libs/langchain/pyproject.toml:94-138]().

For details, see [Developer Setup and Workflows](#1.2).

Sources: [libs/langchain_v1/pyproject.toml:63-119](), [libs/langchain/pyproject.toml:65-138](), [libs/langchain_v1/uv.lock:1-24]()

---

## 1.3. Generated Wiki (openwiki/) and Docs Automation

The codebase utilizes documentation automation and evidence structures to maintain synchronization between technical implementations and public references [README.md:72-76](). Supporting tooling and metadata management ensure that component capabilities and integrations remain accurately documented across release cycles.

For details, see [Generated Wiki (openwiki/) and Docs Automation](#1.3).

Sources: [README.md:72-76]()

---

## Bridging Natural Language Concepts to Code Entities

Below are diagrams illustrating how conceptual system components map to code entities and package boundaries across the monorepo.

Title: Core and Implementation Layer Entity Mapping
```mermaid
flowchart LR
    NLNL["Natural Language Space"]
    CoreLayer["Core Layer libs/core"]
    ImplLayer["Implementation Layer"]

    NLNL -->|Provides base abstractions for| CoreLayer
    NLNL -->|Provides high-level agent APIs in| ImplLayer

    subgraph CoreLayer
        Runnable["Runnable Interface langchain_core/runnables/base.py"]
        BaseMessage["BaseMessage Hierarchy langchain_core/messages/"]
        PromptTemplate["PromptTemplate langchain_core/prompts/"]
    end

    subgraph ImplLayer
        LangChainV1["langchain libs/langchain_v1/"]
        LangChainClassic["langchain-classic libs/langchain/"]
    end

    NLNL -.-> Runnable
    NLNL -.-> BaseMessage
    NLNL -.-> PromptTemplate
    NLNL -.-> LangChainV1
    NLNL -.-> LangChainClassic
```
Sources: [libs/core/pyproject.toml:5-37](), [libs/langchain_v1/pyproject.toml:5-31](), [libs/langchain/pyproject.toml:5-34]()

---

Title: Integration and Support Packages Entity Mapping
```mermaid
flowchart LR
    NL_Space["Natural Language Concepts"]
    PartnersLayer["Integration Layer libs/partners"]
    SupportPackages["Support and Utility libs/*"]

    NL_Space -->|Chat Models, Embeddings, Tools| PartnersLayer
    NL_Space -->|Utilities: Text Splitters, Tests| SupportPackages

    subgraph PartnersLayer
        OpenAI["langchain-openai libs/partners/openai"]
        Anthropic["langchain-anthropic libs/partners/anthropic"]
    end

    subgraph SupportPackages
        TextSplitters["langchain-text-splitters libs/text-splitters"]
        StandardTests["langchain-tests libs/standard-tests"]
    end
```
Sources: [libs/core/pyproject.toml:85-88](), [libs/langchain_v1/pyproject.toml:102-105]()

---

For further exploration of these topics, examine the detailed child pages:
- [Repository Layout and Packages](#1.1)
- [Developer Setup and Workflows](#1.2)
- [Generated Wiki (openwiki/) and Docs Automation](#1.3)

Sources: [README.md:12-79](), [libs/core/pyproject.toml:5-37](), [libs/langchain_v1/pyproject.toml:5-31](), [libs/langchain/pyproject.toml:5-34]()

---

