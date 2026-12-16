# Page: Overview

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

# Page: Repository Layout and Packages

# Repository Layout and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/version.py](libs/core/langchain_core/version.py)
- [libs/core/pyproject.toml](libs/core/pyproject.toml)
- [libs/core/tests/unit_tests/runnables/__snapshots__/test_fallbacks.ambr](libs/core/tests/unit_tests/runnables/__snapshots__/test_fallbacks.ambr)
- [libs/core/tests/unit_tests/runnables/__snapshots__/test_runnable.ambr](libs/core/tests/unit_tests/runnables/__snapshots__/test_runnable.ambr)
- [libs/core/uv.lock](libs/core/uv.lock)
- [libs/langchain/pyproject.toml](libs/langchain/pyproject.toml)
- [libs/langchain/tests/unit_tests/load/__snapshots__/test_dump.ambr](libs/langchain/tests/unit_tests/load/__snapshots__/test_dump.ambr)
- [libs/langchain/uv.lock](libs/langchain/uv.lock)
- [libs/langchain_v1/langchain/__init__.py](libs/langchain_v1/langchain/__init__.py)
- [libs/langchain_v1/pyproject.toml](libs/langchain_v1/pyproject.toml)
- [libs/langchain_v1/uv.lock](libs/langchain_v1/uv.lock)
- [libs/model-profiles/pyproject.toml](libs/model-profiles/pyproject.toml)
- [libs/model-profiles/uv.lock](libs/model-profiles/uv.lock)
- [libs/partners/chroma/pyproject.toml](libs/partners/chroma/pyproject.toml)
- [libs/partners/chroma/uv.lock](libs/partners/chroma/uv.lock)
- [libs/partners/huggingface/pyproject.toml](libs/partners/huggingface/pyproject.toml)
- [libs/partners/huggingface/uv.lock](libs/partners/huggingface/uv.lock)
- [libs/partners/mistralai/pyproject.toml](libs/partners/mistralai/pyproject.toml)
- [libs/partners/mistralai/uv.lock](libs/partners/mistralai/uv.lock)
- [libs/partners/nomic/pyproject.toml](libs/partners/nomic/pyproject.toml)
- [libs/partners/nomic/uv.lock](libs/partners/nomic/uv.lock)
- [libs/partners/qdrant/pyproject.toml](libs/partners/qdrant/pyproject.toml)
- [libs/partners/qdrant/uv.lock](libs/partners/qdrant/uv.lock)
- [libs/standard-tests/pyproject.toml](libs/standard-tests/pyproject.toml)
- [libs/standard-tests/uv.lock](libs/standard-tests/uv.lock)
- [libs/text-splitters/pyproject.toml](libs/text-splitters/pyproject.toml)
- [libs/text-splitters/uv.lock](libs/text-splitters/uv.lock)

</details>



## Purpose and Scope
This page provides a detailed technical overview of the LangChain monorepo layout under the `libs/` directory. It focuses on key packages such as `langchain-core`, `langchain` (v1), `langchain-classic`, text-splitters, standard-tests, model-profiles, and partner integrations. The discussion covers their `pyproject.toml` configurations, `uv.lock` dependency lockfiles, versioning schemes, and how local workspace linking is implemented within the monorepo through `uv` source overrides.

---

## 1. Monorepo Package Topology and System Roles

LangChain's monorepo organizes functionality into modular packages under `libs/` with clear separation of core primitives, runtime frameworks, legacy implementations, and partner integrations. This design supports maintainability, flexible dependency management, and workspace development.

Title: "Mapping Natural Language Conceptual Spaces to Code Packages"
```mermaid
graph TD
    sub1["Natural Language: Core Primitives"] --> sub2["Code Entity: langchain_core"]
    sub3["Natural Language: Modern Agent Runtime"] --> sub4["Code Entity: langchain"]
    sub5["Natural Language: Third-Party AI Providers"] --> sub6["Code Entity: partners/*"]

    sub2 -->|"Base abstractions and protocols"| sub4
    sub2 -->|"Base abstractions and protocols"| sub7["Code Entity: langchain_classic"]
    sub6 -->|"Implements partner APIs using core interfaces"| sub2

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Mapping of natural language conceptual spaces to core code packages.*

**Explanation:**

- `langchain-core` (`libs/core`) provides foundational abstractions like messages, runnables, prompts, and base tools.
- `langchain` (`libs/langchain_v1`) implements the modern agent runtime, middleware, and model initialization built on top of `langchain-core`.
- `langchain-classic` (`libs/langchain`) holds legacy chains, agents, and memory constructs leveraging `langchain-core`'s interfaces.
- **Partner packages** under `libs/partners` implement various third-party AI provider integrations, standardized around `langchain-core`'s abstractions.

Sources: [libs/core/pyproject.toml:6-39](), [libs/langchain_v1/pyproject.toml:6-30](), [libs/langchain/pyproject.toml:6-34]()

---

## 2. Tour of `libs/*` Packages

### `libs/core` (`langchain-core`)
Houses the fundamental core abstractions and interfaces used across LangChain. Contains base classes for messages, prompts, tools, runnables, serialization, and protocol definitions. It aims for minimal external dependencies to remain lean and stable.

- **Package Name:** `langchain-core`
- **Version:** `1.7.6`
- **Key dependencies:** `langsmith>=0.14.9,<1.0.0`, `httpx>=0.23.0`, `certifi>=2026.10.19`, `tenacity!=8.4.0,>=8.1.0`, `jsonpatch>=1.33.0`, `PyYAML>=5.3.0`, `typing-extensions>=4.7.0`, `packaging>=23.2.0`, `pydantic>=2.7.4,<3.0.0`, `uuid-utils>=0.12.0`, `langchain-protocol>=0.0.20`
- **Dependency specification:** [libs/core/pyproject.toml:6-39]()
- **Version declaration:** [libs/core/langchain_core/version.py:3]()

Sources: [libs/core/pyproject.toml:6-39](), [libs/core/langchain_core/version.py:1-3]()

---

### `libs/langchain_v1` (`langchain`)
The modern LangChain runtime package built atop `langchain-core` and LangGraph. It provides the agent factory (`create_agent`), middleware systems, and unified model/embedding initialization functions.

- **Package Name:** `langchain`
- **Version:** `1.4.9`
- **Key dependencies:** `langchain-core>=1.7.5,<2.0.0`, `langgraph>=1.2.12,<1.3.0`, `pydantic>=2.7.4`
- **Dependency declaration:** [libs/langchain_v1/pyproject.toml:6-30]()
- **Version declaration:** [libs/langchain_v1/langchain/__init__.py:3]()

Sources: [libs/langchain_v1/pyproject.toml:6-30](), [libs/langchain_v1/langchain/__init__.py:1-3]()

---

### `libs/langchain` (`langchain-classic`)
Legacy implementation containing chains, memory modules, traditional agents, and evaluation/smith tools. Built on top of `langchain-core` and additional dependencies like SQLAlchemy and requests.

- **Package Name:** `langchain-classic`
- **Version:** `1.0.8`
- **Key dependencies:** `langchain-core>=1.4.7,<2.0.0`, `langchain-text-splitters>=1.1.2,<2.0.0`, `langsmith>=0.14.4,<1.0.0`, `pydantic>=2.7.4`, `SQLAlchemy>=1.4.0`, `requests>=2.0.0`, `PyYAML>=5.3.0`, `async-timeout>=4.0.0; python_version < "3.11"`
- **Dependency declaration:** [libs/langchain/pyproject.toml:6-34]()

Sources: [libs/langchain/pyproject.toml:6-34]()

---

### `libs/standard-tests` (`langchain-tests`)
Provides standardized conformance test suites, pytest plugins, and sandbox fixtures for testing chat models, tools, vector stores, and retrievers within the ecosystem.

- **Package Name:** `langchain-tests`
- **Version:** `1.1.9` (referenced via dev/test dependencies)
- **Key dependencies:** `langchain-core`, `pytest`, `httpx`, `syrupy`, `vcrpy`, `numpy`
- **Dependency declaration:** [libs/core/pyproject.toml:78]()

Sources: [libs/core/pyproject.toml:78](), [libs/standard-tests/uv.lock:1-17]()

---

### Additional Notable Packages

- **`libs/text-splitters`**: Document chunking and text splitting utilities, dependency isolated.
- **`libs/model-profiles`**: Schemas and CLI tools for model metadata and capability profiling.
- **`libs/partners/*`**: Individual third-party provider integrations (`langchain-openai`, `langchain-anthropic`, `langchain-huggingface`, `langchain-fireworks`, `langchain-groq`, etc.) managed as separate packages with own `pyproject.toml` and lockfiles.

Sources: [libs/core/pyproject.toml:6-39](), [libs/langchain_v1/pyproject.toml:6-30](), [libs/langchain/pyproject.toml:6-34]()

---

## 3. Workspace Links and Build Configurations

To enable seamless local development of all packages together without publishing them to PyPI, LangChain uses `uv` workspace source overrides defined inside each package's `pyproject.toml`. This mechanism allows editing sibling packages in-place during development.

Title: "Inter-Package Workspace Linking Topology"
```mermaid
graph TD
    sub1["libs/langchain_v1/pyproject.toml"] -- "[tool.uv.sources]" --> sub2["libs/core"]
    sub1 -- "[tool.uv.sources]" --> sub3["libs/standard-tests"]
    sub1 -- "[tool.uv.sources]" --> sub4["libs/text-splitters"]
    sub1 -- "[tool.uv.sources]" --> sub5["libs/partners/openai"]
    sub1 -- "[tool.uv.sources]" --> sub6["libs/partners/anthropic"]

    sub7["libs/langchain/pyproject.toml"] -- "[tool.uv.sources]" --> sub2
    sub7 -- "[tool.uv.sources]" --> sub3
    sub7 -- "[tool.uv.sources]" --> sub4
    sub7 -- "[tool.uv.sources]" --> sub5

    sub8["libs/core/pyproject.toml"] -- "[tool.uv.sources]" --> sub3
    sub8 -- "[tool.uv.sources]" --> sub4

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Inter-package workspace linking topology configured through `uv.sources`.*

**Example workspace links from `libs/langchain_v1/pyproject.toml`**: [libs/langchain_v1/pyproject.toml:107-113]()

```toml
[tool.uv.sources]
langchain-core = { path = "../core", editable = true }
langchain-tests = { path = "../standard-tests", editable = true }
langchain-text-splitters = { path = "../text-splitters", editable = true }
langchain-openai = { path = "../partners/openai", editable = true }
langchain-anthropic = { path = "../partners/anthropic", editable = true }
```

**Example workspace links from `libs/core/pyproject.toml`**: [libs/core/pyproject.toml:91-93]()

```toml
[tool.uv.sources]
langchain-tests = { path = "../standard-tests" }
langchain-text-splitters = { path = "../text-splitters" }
```

This local source overriding ensures that when developing any package, changes in dependencies (like core or test packages) are immediately visible without requiring packages to be published and re-installed.

Sources: [libs/langchain_v1/pyproject.toml:107-113](), [libs/core/pyproject.toml:91-93](), [libs/langchain/pyproject.toml:117-121]()

---

## 4. Summary Table of Monorepo Packages

| Package Directory | Distribution Name | Version | Primary Purpose |
|---|---|---|---|
| `libs/core` | `langchain-core` | `1.7.6` | Core primitives, runnables, messages, tools, protocols |
| `libs/langchain_v1` | `langchain` | `1.4.9` | Modern agent runtime, middleware, model init |
| `libs/langchain` | `langchain-classic` | `1.0.8` | Legacy chains, agents, memory |
| `libs/text-splitters` | `langchain-text-splitters` | (varies) | Document splitting strategies |
| `libs/standard-tests` | `langchain-tests` | `1.1.9` | Standardized conformance tests and pytest plugins |
| `libs/model-profiles` | `langchain-profiles` | (varies) | Model metadata schemas, CLI tooling |
| `libs/partners/*` | `langchain-{provider}` | (varies) | Individual third-party AI provider integrations |

Sources: [libs/core/pyproject.toml:24](), [libs/langchain_v1/pyproject.toml:24](), [libs/langchain/pyproject.toml:23]()

---

## 5. Bridging Natural Language Concepts to Code Entities

The abstract conceptual layers in LangChain correspond to specific packages and code entities that implement the system. The following diagrams illustrate this bridging.

Title: "Natural Language Concepts Mapped to Package Modules"
```mermaid
graph TD
    A["Natural Language: Core Abstractions"] --> B["Code Entity: langchain_core"]
    C["Natural Language: Agent Runtime & Middleware"] --> D["Code Entity: langchain"]
    E["Natural Language: Legacy Chains & Agents"] --> F["Code Entity: langchain_classic"]
    G["Natural Language: Provider Integrations"] --> H["Code Entity: partners/*"]

    B -->|"Runnable, BaseTool, BaseChatModel, BaseMessage"| B
    D -->|"create_agent(), middleware hooks"| D
    F -->|"Chain base, AgentExecutor, Smith evaluation"| F
    H -->|"ChatOpenAI, ChatAnthropic, ChatHuggingFace"| H

    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: Mapping natural language system concepts to representative code entities in respective packages.*

Sources: [libs/core/pyproject.toml:6-39](), [libs/langchain_v1/pyproject.toml:6-30]()

---

Title: "Concrete Classes and Functions for System Concepts"
```mermaid
graph TD
    NL_Core["Natural Language: Core Primitives & Protocols"] --> Code_Core["langchain_core.runnables.base"]
    NL_Runtime["Natural Language: Modern Runtime & Middleware"] --> Code_Runtime["langchain.agent_factory.create_agent"]
    NL_Legacy["Natural Language: Classic Chains & Agents"] --> Code_Legacy["langchain_classic.chains"]
    NL_Providers["Natural Language: Provider Integrations"] --> Code_Providers["langchain_openai.ChatOpenAI"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 4: Code entities illustrating concrete classes and functions where key system concepts are implemented.*

Sources: [libs/langchain/pyproject.toml:6-34](), [libs/langchain_v1/pyproject.toml:6-30]()

---

# Summary

This page elaborates the LangChain monorepo's modular design, highlighting the division between core abstractions, modern runtime, legacy implementations, and third-party provider integrations. Each package's `pyproject.toml` defines its dependencies and versioning, with local editable workspace links for development via `uv` source mappings.

Understanding this layered package structure is foundational for navigating, developing, and extending LangChain efficiently.

---

Sources:
- [libs/core/pyproject.toml:6-39]()
- [libs/core/langchain_core/version.py:1-3]()
- [libs/langchain_v1/pyproject.toml:6-30]()
- [libs/langchain_v1/langchain/__init__.py:1-3]()
- [libs/langchain/pyproject.toml:6-34]()
- [libs/core/uv.lock:1-83]()
- [libs/langchain_v1/uv.lock:1-98]()
- [libs/langchain/uv.lock:1-66]()
- [libs/standard-tests/uv.lock:1-66]()

---

# Page: Developer Setup and Workflows

# Developer Setup and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yaml](.devcontainer/docker-compose.yaml)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [.github/workflows/refresh_model_profiles.yml](.github/workflows/refresh_model_profiles.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [AGENTS.md](AGENTS.md)
- [libs/README.md](libs/README.md)
- [libs/core/Makefile](libs/core/Makefile)
- [libs/core/scripts/check_imports.py](libs/core/scripts/check_imports.py)
- [libs/core/scripts/check_version.py](libs/core/scripts/check_version.py)
- [libs/langchain/Makefile](libs/langchain/Makefile)
- [libs/langchain/dev.Dockerfile](libs/langchain/dev.Dockerfile)
- [libs/langchain_v1/Makefile](libs/langchain_v1/Makefile)
- [libs/langchain_v1/scripts/check_imports.py](libs/langchain_v1/scripts/check_imports.py)
- [libs/langchain_v1/scripts/check_version.py](libs/langchain_v1/scripts/check_version.py)
- [libs/model-profiles/langchain_model_profiles/_summary.py](libs/model-profiles/langchain_model_profiles/_summary.py)
- [libs/model-profiles/tests/unit_tests/test_summary.py](libs/model-profiles/tests/unit_tests/test_summary.py)
- [libs/partners/README.md](libs/partners/README.md)
- [libs/partners/anthropic/Makefile](libs/partners/anthropic/Makefile)
- [libs/partners/chroma/Makefile](libs/partners/chroma/Makefile)
- [libs/partners/deepseek/Makefile](libs/partners/deepseek/Makefile)
- [libs/partners/exa/Makefile](libs/partners/exa/Makefile)
- [libs/partners/fireworks/Makefile](libs/partners/fireworks/Makefile)
- [libs/partners/groq/Makefile](libs/partners/groq/Makefile)
- [libs/partners/huggingface/Makefile](libs/partners/huggingface/Makefile)
- [libs/partners/mistralai/Makefile](libs/partners/mistralai/Makefile)
- [libs/partners/nomic/Makefile](libs/partners/nomic/Makefile)
- [libs/partners/ollama/Makefile](libs/partners/ollama/Makefile)
- [libs/partners/openai/Makefile](libs/partners/openai/Makefile)
- [libs/partners/qdrant/Makefile](libs/partners/qdrant/Makefile)
- [libs/partners/xai/Makefile](libs/partners/xai/Makefile)
- [libs/text-splitters/Makefile](libs/text-splitters/Makefile)

</details>



## Purpose and Scope
This page details the developer setup, build orchestration, dependency management via `uv`, package-level `Makefile` targets, pre-commit validation gates, containerized development workflows, and contribution guidelines across the LangChain monorepo [AGENTS.md:17-55]().

---

## 1. Package-Level Makefiles and `uv` Workflows

The LangChain monorepo consists of multiple independently versioned Python packages under `libs/` [AGENTS.md:17-18](). Each package maintains its own isolated `pyproject.toml` and uses `uv` for dependency resolution and virtual environments [AGENTS.md:52-54](). There is no root-level workspace `Makefile`; commands must be executed within individual package directories [AGENTS.md:54]().

Packages provide standardized `Makefile` targets for development tasks:
- **`test` / `tests`**: Run unit tests via `pytest` with network access disabled (`--disable-socket`) [libs/partners/anthropic/Makefile:16-17](), [libs/partners/openai/Makefile:21-29]().
- **`integration_test`**: Run live integration tests against provider APIs [libs/partners/anthropic/Makefile:21-24](), [libs/partners/openai/Makefile:35-39]().
- **`lint` / `format`**: Execute `ruff` checks and code formatting [libs/partners/anthropic/Makefile:40-60](), [libs/core/Makefile:51-72]().
- **`type`**: Static type checking via `mypy` [libs/partners/anthropic/Makefile:55-56](), [libs/core/Makefile:66-67]().
- **`check_version`**: Validate version consistency between `pyproject.toml` and internal package version files [libs/partners/anthropic/Makefile:65-66](), [libs/core/scripts/check_version.py:13-60]().

### Diagram: Makefile Target to Code Entities

```mermaid
graph TD
    UserWorkflow["UserWorkflow"] --> PackageMakefile["PackageMakefile"]
    PackageMakefile --> UvRunCmd["UvRunCmd"]
    
    UvRunCmd --> RunPytest["RunPytest"]
    UvRunCmd --> RunRuff["RunRuff"]
    UvRunCmd --> RunMypy["RunMypy"]
    UvRunCmd --> RunCheckVersion["RunCheckVersion"]

    subgraph CodeEntities
    PackageMakefile -.-> AnthropicMakefile["libs/partners/anthropic/Makefile"]
    PackageMakefile -.-> OpenAIMakefile["libs/partners/openai/Makefile"]
    PackageMakefile -.-> CoreMakefile["libs/core/Makefile"]
    RunCheckVersion -.-> CheckVersionScript["libs/core/scripts/check_version.py"]
    end
```

Sources: [AGENTS.md:17-93](), [libs/partners/anthropic/Makefile:1-81](), [libs/partners/openai/Makefile:1-101](), [libs/core/Makefile:1-89](), [libs/core/scripts/check_version.py:1-60]()

---

## 2. Pre-Commit Hooks and Code Quality Gates

LangChain uses a centralized `.pre-commit-config.yaml` to enforce code quality gates before commits are finalized [.pre-commit-config.yaml:1-22](). It combines generic git hooks (such as `no-commit-to-branch` and syntax validators) with local hooks that invoke package Makefiles [.pre-commit-config.yaml:5-171]().

- **Generic Hooks**: Enforce branch protection on `master`, validate YAML and TOML syntax, and normalize spaces/quotes [.pre-commit-config.yaml:5-20]().
- **Local Package Hooks**: Execute package-specific formatting, linting, and version consistency checks [.pre-commit-config.yaml:22-171]().

### Diagram: Pre-Commit Hook Architecture

```mermaid
graph TD
    GitCommitEvent["GitCommitEvent"] --> PreCommitConfig["PreCommitConfig"]
    PreCommitConfig --> GlobalHooks["GlobalHooks"]
    PreCommitConfig --> LocalPackageHooks["LocalPackageHooks"]
    
    LocalPackageHooks --> CoreFormatLint["CoreFormatLint"]
    LocalPackageHooks --> LangchainFormatLint["LangchainFormatLint"]
    LocalPackageHooks --> CoreVersionCheck["CoreVersionCheck"]

    subgraph CodeEntities
    PreCommitConfig -.-> PreCommitFile[".pre-commit-config.yaml"]
    CoreFormatLint -.-> CoreMakefileTarget["libs/core/Makefile"]
    LangchainFormatLint -.-> LangchainMakefileTarget["libs/langchain/Makefile"]
    CoreVersionCheck -.-> VersionScriptTarget["libs/core/scripts/check_version.py"]
    end
```

Sources: [.pre-commit-config.yaml:1-171](), [libs/core/Makefile:1-89]()

---

## 3. Containerized Development (Devcontainers)

For reproducible environments, LangChain provides containerized setups [.devcontainer/devcontainer.json:1-58](), [libs/langchain/dev.Dockerfile:1-43]().

- **Dockerfile (`libs/langchain/dev.Dockerfile`)**: Uses Python slim images, installs `uv`, copies the workspace, and runs `uv sync --dev` to configure editable installs [libs/langchain/dev.Dockerfile:1-32]().
- **Configuration (`.devcontainer/devcontainer.json`)**: Configures Docker Compose mounts, VS Code extensions, and default Python interpreters pointing to package virtual environments [.devcontainer/devcontainer.json:1-55]().

Sources: [.devcontainer/devcontainer.json:1-58](), [libs/langchain/dev.Dockerfile:1-43]()

---

## 4. Linting, Import Checks, and Version Consistency

Monorepo modularity requires strict import boundaries and consistent versioning:
- **Version Consistency**: Scripts like `libs/core/scripts/check_version.py` verify metadata sync between `pyproject.toml` and package initialization modules [libs/core/scripts/check_version.py:13-60]().
- **Import Boundaries**: Check scripts parse package files to prevent unauthorized internal cross-imports and circular dependencies [libs/partners/anthropic/Makefile:62-63](), [libs/core/Makefile:34-35]().

Sources: [libs/core/scripts/check_version.py:1-60](), [libs/partners/anthropic/Makefile:62-63](), [libs/core/Makefile:34-35]()

---

## 5. Pull Request Conventions, Branch Naming, and Contributing Workflow

The repository enforces Conventional Commits via `.github/workflows/pr_lint.yml` [.github/workflows/pr_lint.yml:1-129]().

- **PR Titles**: Must follow `type(scope): description` with mandatory scopes corresponding to monorepo packages [.github/workflows/pr_lint.yml:3-35, 73-77]().
- **Branch Naming**: Format as `<github-username>/<scope>/<short-description>` [AGENTS.md:124-129]().
- **PR Descriptions**: Must adhere to `.github/PULL_REQUEST_TEMPLATE.md`, leading with `Fixes #<issue>` [.github/PULL_REQUEST_TEMPLATE.md:1-5]().

### Diagram: PR and Commit Validation Workflow

```mermaid
sequenceDiagram
    participant Developer as "Developer"
    participant GitClient as "GitClient"
    participant PreCommit as "PreCommitConfig"
    participant Makefiles as "PackageMakefile"
    participant GitHubActionsCI as "GitHubActionsCI"

    Developer->>GitClient: "git commit"
    GitClient->>PreCommit: "trigger .pre-commit-config.yaml hooks"
    PreCommit->>Makefiles: "run per-package format and lint"
    Makefiles-->>PreCommit: "return exit status"
    PreCommit-->>GitClient: "allow or block commit"
    Note over GitClient,GitHubActionsCI: "Push / Pull Request creation"
    GitClient->>GitHubActionsCI: "trigger pr_lint.yml"
    GitHubActionsCI->>GitHubActionsCI: "validate Conventional Commits and scopes"
    GitHubActionsCI-->>Developer: "post validation status"
```

Sources: [AGENTS.md:104-151](), [.github/workflows/pr_lint.yml:1-129](), [.github/PULL_REQUEST_TEMPLATE.md:1-48](), [.pre-commit-config.yaml:1-171]()

---

# Page: Generated Wiki (openwiki/) and Docs Automation

# Generated Wiki (openwiki/) and Docs Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openwiki/.claims/architecture.json](openwiki/.claims/architecture.json)
- [openwiki/.claims/chat-models.json](openwiki/.claims/chat-models.json)
- [openwiki/.claims/ci-workflows.json](openwiki/.claims/ci-workflows.json)
- [openwiki/.claims/concepts/chat-models.json](openwiki/.claims/concepts/chat-models.json)
- [openwiki/.claims/concepts/messages.json](openwiki/.claims/concepts/messages.json)
- [openwiki/.claims/integration-tests.json](openwiki/.claims/integration-tests.json)
- [openwiki/.claims/integrations/mcp-integration.json](openwiki/.claims/integrations/mcp-integration.json)
- [openwiki/.claims/integrations/openai-provider.json](openwiki/.claims/integrations/openai-provider.json)
- [openwiki/.claims/integrations/partner-pattern.json](openwiki/.claims/integrations/partner-pattern.json)
- [openwiki/.claims/openai-provider.json](openwiki/.claims/openai-provider.json)
- [openwiki/.claims/operations/ci-workflows.json](openwiki/.claims/operations/ci-workflows.json)
- [openwiki/.claims/operations/dev-commands.json](openwiki/.claims/operations/dev-commands.json)
- [openwiki/.claims/partner-pattern.json](openwiki/.claims/partner-pattern.json)
- [openwiki/.claims/quickstart.json](openwiki/.claims/quickstart.json)
- [openwiki/.claims/reference/ci-workflows.json](openwiki/.claims/reference/ci-workflows.json)
- [openwiki/.claims/source-map.json](openwiki/.claims/source-map.json)
- [openwiki/.claims/streaming.json](openwiki/.claims/streaming.json)
- [openwiki/.claims/testing/integration-tests.json](openwiki/.claims/testing/integration-tests.json)
- [openwiki/.last-update.json](openwiki/.last-update.json)
- [openwiki/.page-manifest.json](openwiki/.page-manifest.json)
- [openwiki/architecture.md](openwiki/architecture.md)
- [openwiki/chat-models.md](openwiki/chat-models.md)
- [openwiki/ci-workflows.md](openwiki/ci-workflows.md)
- [openwiki/concepts/index.md](openwiki/concepts/index.md)
- [openwiki/concepts/messages.md](openwiki/concepts/messages.md)
- [openwiki/index.md](openwiki/index.md)
- [openwiki/integration-tests.md](openwiki/integration-tests.md)
- [openwiki/openai-provider.md](openwiki/openai-provider.md)
- [openwiki/operations/ci-workflows.md](openwiki/operations/ci-workflows.md)
- [openwiki/partner-pattern.md](openwiki/partner-pattern.md)
- [openwiki/quickstart.md](openwiki/quickstart.md)
- [openwiki/reference/ci-workflows.md](openwiki/reference/ci-workflows.md)
- [openwiki/source-map.md](openwiki/source-map.md)
- [openwiki/streaming.md](openwiki/streaming.md)
- [openwiki/testing/integration-tests.md](openwiki/testing/integration-tests.md)

</details>



The `openwiki/` directory and its supporting automation comprise an integrated AI-assisted documentation system embedded within the LangChain monorepo. This subsystem keeps documentation continuously aligned with source code by tracking factual claims backed by cryptographic code evidence, maintaining a page manifest, and orchestrating automated updates through execution workflows.

Sources: [openwiki/.page-manifest.json:1-124](), [openwiki/quickstart.md:1-47]()

---

## 1. The `openwiki/` Directory and Page Architecture

The documentation resides as Markdown files in the `openwiki/` folder. Each page is structured with rich YAML frontmatter that includes metadata such as page type, title, description, tags for searchability, and references to source code files that serve as evidence for claims made in the text.

### Frontmatter Schema

Example frontmatter from a wiki page illustrating the form and contents:

```yaml
---
type: "Getting Started"
title: "LangChain Repository Quick Start"
description: "Entry point for engineers: orient to the monorepo structure, run first tests, understand what to edit for common tasks, and route to major development areas."
tags: [quickstart, getting-started, monorepo, setup]
sources:
  - id: openwiki-source-4d1645cb6317345817452838
    resource: repo://.pre-commit-config.yaml
  - id: openwiki-source-8e384445ccfbaf00747b3e18
    resource: repo://libs/core/langchain_core/__init__.py
generated: { by: "openwiki/0.5.0", at: "2026-09-21T08:30:16.745Z" }
verified:
  - by: openwiki/0.5.0
    at: 2026-09-22T08:27:06.345Z
---
```

This metadata schema ensures each page is clearly categorized and directly traceable to source files in the repository, enabling automated validation and update triggers.

Sources: [openwiki/quickstart.md:1-47](), [openwiki/.page-manifest.json:1-124]()

---

## 2. Claim Files and Evidence Binding (`openwiki/.claims/`)

To enforce accuracy and link narrative descriptions with specific code, all substantive factual statements in the wiki are extracted into claims stored as JSON files under the `openwiki/.claims/` directory [openwiki/.claims/quickstart.json:1-114](). Each claim contains an assertion and an explicit list of evidence items, which are code files with immutable cryptographic hashes pinpointing the exact version of the source used.

### Claim File Example

```json
{
  "schemaVersion": 1,
  "pageVersion": "sha256:37b10d0b8065a18260ed5cc5af20f81cfbc6872d2057a39aef73c3cda08f81db",
  "claims": [
    {
      "id": "claim_7425c73f5e4c4667b8babba66c3663a0",
      "statement": "LangChain is organized as a three-layer architecture in /libs/: core (base abstractions including Runnable, BaseChatModel, tools, prompts, messages), langchain_v1 (agent orchestration, factory, middleware), and partners (provider-specific integrations)",
      "evidence": [
        {
          "resource": "repo://libs/core/langchain_core/__init__.py",
          "version": "repo-file-v1:sha256:fa4e54cbdf24eb2cfc4fd24776115853a9bc7977447b4d072a470f6765d2a781"
        }
      ]
    }
  ]
}
```

This approach permits the documentation generator and reviewers to verify that all statements are systematically backed by code and to detect when code changes invalidate claims.

Sources: [openwiki/.claims/quickstart.json:1-22](), [openwiki/.claims/architecture.json:1-26]()

---

## 3. Page Manifest (`openwiki/.page-manifest.json`)

The repository maintains a manifest file for the wiki pages that tracks synchronization status and cryptographic fingerprints of rendered pages [openwiki/.page-manifest.json:1-124](). This registry contains detailed metadata on the generation run, git commit reference, and source fingerprints of all linked source files.

### Manifest JSON Structure

```json
{
  "schemaVersion": 1,
  "pages": {
    "/openwiki/architecture.md": {
      "pageVersion": "sha256:ad9ec58773acf38a3952f770271b41345f5c02f4e627dc073a26e7fbc660dee2",
      "completedBy": "openwiki/0.5.0",
      "completedRunId": "c26a706a-371b-4ed7-b29c-1bbfc4b27fa7",
      "gitHead": "bb6a25a878527136dcb1a20507d5c20049427f96",
      "sourceFingerprint": "sha256:3b596a5349f47c67ae34c2d0f21f33fdf61f70a4a875b6e31517ece17c7d58f1"
    }
  }
}
```

| Field | Purpose |
|---|---|
| `pageVersion` | Hash of the compiled markdown content |
| `completedBy` | Tool/version string of the generator |
| `completedRunId` | Unique CI pipeline execution UUID |
| `gitHead` | Commit SHA at generation time |
| `sourceFingerprint` | Combined hash of all referenced source files connected to this page |

This manifest enables detection of stale documentation relative to source code and identifies which pages require regeneration.

Sources: [openwiki/.page-manifest.json:1-124](), [openwiki/.last-update.json:1-8]()

---

## 4. Automation and the `openwiki-update` Workflow

The documentation automation lifecycle relies on the `openwiki-update` execution model and runtime configuration files such as `.last-update.json` [openwiki/.last-update.json:1-8](). 

The generation process records telemetry and run metadata upon completion:

### Last Update Metadata Example

```json
{
  "updatedAt": "2026-11-06T08:46:51.351Z",
  "command": "update",
  "gitHead": "bb6a25a878527136dcb1a20507d5c20049427f96",
  "model": "claude-haiku-4-5",
  "status": "complete",
  "language": "en"
}
```

Sources: [openwiki/.last-update.json:1-8]()

---

## 5. System Integration & Data Flow Architecture

The diagrams below illustrate the relationship between the natural language documentation and the codebase, as well as the internal automation flow that keeps the documentation in sync.

### Diagram 1: Mapping Natural Language Documentation to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        WikiPage["openwiki/architecture.md"]
        ClaimFile["openwiki/.claims/architecture.json"]
        Manifest["openwiki/.page-manifest.json"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CoreInit["libs/core/langchain_core/__init__.py"]
        ChatModelCore["libs/core/langchain_core/language_models/chat_models.py"]
        AgentFactory["libs/langchain_v1/langchain/agents/factory.py"]
        PartnerOpenAI["libs/partners/openai/langchain_openai/chat_models/base.py"]
    end

    WikiPage -->|"references claims"| ClaimFile
    ClaimFile -->|"binds resource"| CoreInit
    ClaimFile -->|"binds resource"| ChatModelCore
    ClaimFile -->|"binds resource"| AgentFactory
    ClaimFile -->|"binds resource"| PartnerOpenAI
    Manifest -->|"tracks fingerprint"| WikiPage
```

This diagram highlights how each wiki page is tied to claims, which are directly linked to specific code files, maintaining a transparent trace from documentation to implementation.

Sources: [openwiki/architecture.md:1-41](), [openwiki/.claims/architecture.json:1-26](), [openwiki/.page-manifest.json:1-124]()

---

### Diagram 2: `openwiki-update` Automation Workflow

```mermaid
graph LR
    subgraph TriggerSpace ["Workflow Triggers"]
        CodeChange["Code Commit / Pull Request"]
        WorkflowTrigger["GitHub Workflow: openwiki-update"]
    end

    subgraph AutomationSpace ["Automation Execution"]
        AutomationEngine["openwiki code --update --print"]
        FingerprintCheck["Compare sourceFingerprint from manifest"]
    end

    subgraph ArtifactSpace ["Generated Artifacts"]
        RecomputeClaims["Generate openwiki/.claims/*.json"]
        RenderMarkdown["Generate openwiki/*.md Markdown files"]
        UpdateManifest["Update openwiki/.page-manifest.json"]
        UpdateLastUpdate["Update openwiki/.last-update.json"]
    end

    CodeChange --> WorkflowTrigger
    WorkflowTrigger --> AutomationEngine
    AutomationEngine --> FingerprintCheck
    FingerprintCheck -- "Modified" --> RecomputeClaims
    RecomputeClaims --> RenderMarkdown
    RenderMarkdown --> UpdateManifest
    UpdateManifest --> UpdateLastUpdate
```

This workflow diagram depicts the pipeline: code changes trigger the update sequence which checks if the source files underlying any wiki page have changed based on fingerprints. If modified, claims and pages are regenerated and manifest plus timestamp files are updated.

Sources: [openwiki/.page-manifest.json:1-124](), [openwiki/.last-update.json:1-8]()

---

# Summary

- **`openwiki/` directory**: Contains the markdown wiki pages with structured frontmatter referencing source code.
- **Claim files**: Reside in `openwiki/.claims/`, each holding authoritative factual assertions backed by specific code versions.
- **Page manifest**: The `.page-manifest.json` tracks page status, fingerprints, and generation metadata for consistency checks.
- **Automation updates**: Telemetry and state are recorded via `.last-update.json` and governed by validation runs.

This infrastructure tightly couples LangChain’s source code and documentation, enabling continuous, AI-assisted documentation, traceable claims, and smooth maintenance workflows.

Sources: [openwiki/quickstart.md:1-47](), [openwiki/.claims/quickstart.json:1-114](), [openwiki/.page-manifest.json:1-124](), [openwiki/.last-update.json:1-8]()

---

# Page: langchain-core Architecture

# langchain-core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/runnables/__init__.py](libs/core/langchain_core/runnables/__init__.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/tools/__init__.py](libs/core/langchain_core/tools/__init__.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_imports.py](libs/core/tests/unit_tests/runnables/test_imports.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/test_imports.py](libs/core/tests/unit_tests/test_imports.py)
- [libs/core/tests/unit_tests/test_pydantic_imports.py](libs/core/tests/unit_tests/test_pydantic_imports.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)

</details>



## Purpose and Scope

The `langchain-core` package serves as blueprinted foundational abstraction layer for the entire LangChain ecosystem. It defines a modular, decoupled set of interfaces that enable seamless interoperability between model providers, tool developers, and framework components. This architecture abstracts core concepts such as execution units (`Runnable` [libs/core/langchain_core/runnables/base.py:197-212]()), conversational messages, language models, prompts, tools, outputs, tracing, and retrieval primitives, providing a stable contract for the rest of LangChain.

This page offers a high-level overview of these core abstractions and their relationships. Detailed technical content is available on dedicated child pages.

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`

---

## 2.1. Runnables and LCEL

At the core is the `Runnable` interface (`Runnable`, `RunnableSequence`, `RunnableParallel`), representing units of executable logic that can be invoked synchronously, asynchronously, in batches, or as streams [libs/core/langchain_core/runnables/base.py:197-212](). This abstraction supports functional composition and orchestration with operators such as `|` and dictionary mappings.

Configurable execution contexts are encapsulated by `RunnableConfig`, handling concurrency, callbacks, tracing metadata, and recursion limits [libs/core/langchain_core/runnables/config.py:57-130](). Advanced control structures include retry mechanisms (`RunnableRetry`) and fallback chains (`RunnableWithFallbacks` [libs/core/langchain_core/runnables/fallbacks.py:37-87]()), along with dynamic fields for behavior customization (`DynamicRunnable` [libs/core/langchain_core/runnables/configurable.py:50-55]()).

Runnables support introspection for constructing runnable execution graphs, facilitating visualization and debugging. For details, see [Runnables and LCEL](#2.1).

### LCEL Execution Flow Architecture

```mermaid
graph TD
    UserInput["UserInput"] --> RunnableSequence["RunnableSequence"]
    RunnableSequence --> RunnableParallel["RunnableParallel"]
    RunnableParallel --> BranchA["BaseChatModel"]
    RunnableParallel --> BranchB["BaseTool"]
    BranchA --> RunnableWithFallbacks["RunnableWithFallbacks"]
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/langchain_core/runnables/passthrough.py:74-133]()`, `[libs/core/langchain_core/runnables/config.py:57-130]()`, `[libs/core/langchain_core/runnables/fallbacks.py:37-87]()`, `[libs/core/langchain_core/runnables/configurable.py:50-55]()`

### 2.1.1. Graph Rendering and Visualization

Runnables can expose their composed structure to render execution graphs in Mermaid, ASCII, or PNG formats, aiding visualization of complex runnable pipelines. For details, see [Graph Rendering and Visualization](#2.1.1).

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`

### 2.1.2. Streaming, Events and Chat History Runnables

Streaming support enables intermediate results to be emitted progressively during execution using `astream_events` v1/v2 [libs/core/langchain_core/runnables/base.py:88-90](). Stateful wrappers like `RunnableWithMessageHistory` manage chat interaction histories alongside runnable executions [libs/core/langchain_core/runnables/history.py:40-100](). For details, see [Streaming, Events and Chat History Runnables](#2.1.2).

Sources: `[libs/core/langchain_core/runnables/base.py:88-90]()`, `[libs/core/langchain_core/runnables/history.py:40-100]()`

---

## 2.2. Messages and Content Blocks

The conversational state is modeled using the `BaseMessage` class hierarchy, with concrete subclasses including `HumanMessage`, `SystemMessage`, `AIMessage`, and `ToolMessage` [libs/core/tests/unit_tests/runnables/test_runnable.py:49-50](). These classes support features such as message chunk merging (`AIMessageChunk` [libs/core/langchain_core/runnables/base.py:52]()), token usage metadata, and utility methods for transformations.

Content within messages is organized as structured content blocks to facilitate handling of multi-modal or compound inputs. For detailed information, refer to [Messages and Content Blocks](#2.2).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:49-50]()`, `[libs/core/langchain_core/runnables/base.py:52]()`

### 2.2.1. Block Translators for Providers

Standardized content block translators provide cross-provider normalization of message content, tool call representations, and multi-modal inputs, supporting major model providers. For details, see [Block Translators for Providers](#2.2.1).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:49-50]()`

---

## 2.3. Language Model Base Classes

Language model interfaces are defined via `BaseChatModel` and the more general `BaseLLM` [libs/core/tests/unit_tests/runnables/test_runnable.py:41-42](). These classes abstract lifecycle operations such as prompt invocation, caching, streaming output bridging, fakes (`FakeListChatModel`, `GenericFakeChatModel` [libs/core/tests/unit_tests/runnables/test_runnable.py:43-46]()), and management of model profiles and metadata. For details, see [Language Model Base Classes](#2.3).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:41-46]()`

---

## 2.4. Tools and Function Calling

Tools encapsulate external functionality and world interaction in classes such as `BaseTool` and `StructuredTool` [libs/core/tests/unit_tests/runnables/test_runnable.py:95](). The `@tool` decorator enables Python callables to be converted into tools with automatic argument schema validation, injected arguments, and structured outputs to support reliable function calling from language models.

Tools integrate seamlessly with the runnable and messaging abstractions. For details, see [Tools and Function Calling](#2.4).

### Model and Tool Integration Mapping

```mermaid
graph TD
    UserPrompt["UserPrompt"] --> BaseChatModel["BaseChatModel"]
    BaseChatModel --> ToolCall["StructuredTool"]
    ToolCall --> ToolMessage["ToolMessage"]
    ToolMessage --> BaseChatModel
```

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:95]()`

---

## 2.5. Prompts and Example Selectors

Prompt templates are handled by `PromptTemplate` and `ChatPromptTemplate` [libs/core/tests/unit_tests/runnables/test_runnable.py:62-67](). These classes manage formatting via mustache or Python f-string syntax and support features like few-shot prompting and selectors to curate examples dynamically, facilitating complex prompt engineering constructs. For details, see [Prompts and Example Selectors](#2.5).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:62-67]()`

---

## 2.6. Outputs, Output Parsers and Callbacks

Model outputs return structured types such as `Generation` and `ChatResult` [libs/core/tests/unit_tests/runnables/test_runnable.py:57-58](). Output parsers (e.g., JSON, XML, Pydantic, and tool parsers like `StrOutputParser` [libs/core/tests/unit_tests/runnables/test_runnable.py:53-55]()) convert these results into usable formats. Callback handlers enable telemetry, usage tracking, and logging integration [libs/core/tests/unit_tests/runnables/test_runnable.py:31](). For details, see [Outputs, Output Parsers and Callbacks](#2.6).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:31]()`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:53-58]()`

---

## 2.7. Tracing and LangSmith Integration

Tracing infrastructure uses abstractions like `BaseTracer` and `LangChainTracer` to capture schema-validated run metadata, context propagation tokens, and additional gateway execution data, supporting export and analysis in LangSmith [libs/core/tests/unit_tests/runnables/test_runnable.py:140](). For details, see [Tracing and LangSmith Integration](#2.7).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:140]()`

---

## 2.8. Retrieval Primitives: Documents, Vector Stores, Indexing

The retrieval layer standardizes `Document` and `Blob` data types, abstract loaders, embeddings interfaces, vector stores (including `InMemoryVectorStore`), retrievers (`BaseRetriever` [libs/core/tests/unit_tests/runnables/test_runnable.py:68]()), and indexing APIs, building the foundation for search and memory. For details, see [Retrieval Primitives: Documents, Vector Stores, Indexing](#2.8).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:68]()`

---

## 2.9. Core Infrastructure: Serialization, Caches, Utils, Security

This infrastructure layer encompasses load/dump serialization with versioning (`dumps`, `loads` [libs/core/tests/unit_tests/runnables/test_runnable.py:47-48]()), caching stores and global state management, Pydantic utilities, deprecation and beta decorators [libs/core/langchain_core/runnables/base.py:44](), SSRF protection, and environment/system info gathering (`sys_info`). For details, see [Core Infrastructure: Serialization, Caches, Utils, Security](#2.9).

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:47-48]()`, `[libs/core/langchain_core/runnables/base.py:44]()`

---

## Bridging Natural Language Space to Code Entities

To contextualize how LangChain concepts map from natural language to code symbols, the following diagrams illustrate key relationships.

### Conceptual Mapping from Natural Language Interaction to Runnable Execution

```mermaid
graph TD
    UserInputNL["UserInput:NL_Message"] --> RunnableSequenceTemplate["RunnableSequence:ChatPromptTemplate"]
    RunnableSequenceTemplate --> RunnableParallelBranch["RunnableParallel:ToolBranch"]
    RunnableParallelBranch --> StructuredToolEntity["StructuredTool:BaseTool"]
    RunnableSequenceTemplate --> BaseChatModelEntity["BaseChatModel:GenericFakeChatModel"]
    BaseChatModelEntity --> RunnableWithFallbacksEntity["RunnableWithFallbacks:RunnableWithFallbacks"]
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:38-95]()`

### Provider Messaging Flow in Code

```mermaid
graph TD
    UserPromptHuman["UserPrompt:HumanMessage"] --> BaseChatModelCall["BaseChatModel:_call_methods"]
    BaseChatModelCall --> ToolCallEntity["StructuredTool:tool"]
    ToolCallEntity --> ToolMessageEntity["ToolMessage:ToolMessage"]
    ToolMessageEntity --> BaseChatModelStream["BaseChatModel:_streaming_call"]
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:49-95]()`

---

For each detailed topic, please consult the child pages:

- [Runnables and LCEL](#2.1)
- [Messages and Content Blocks](#2.2)
- [Language Model Base Classes](#2.3)
- [Tools and Function Calling](#2.4)
- [Prompts and Example Selectors](#2.5)
- [Outputs, Output Parsers and Callbacks](#2.6)
- [Tracing and LangSmith Integration](#2.7)
- [Retrieval Primitives: Documents, Vector Stores, Indexing](#2.8)
- [Core Infrastructure: Serialization, Caches, Utils, Security](#2.9)

---

# Page: Runnables and LCEL

# Runnables and LCEL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/runnables/__init__.py](libs/core/langchain_core/runnables/__init__.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/tools/__init__.py](libs/core/langchain_core/tools/__init__.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_imports.py](libs/core/tests/unit_tests/runnables/test_imports.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/test_imports.py](libs/core/tests/unit_tests/test_imports.py)
- [libs/core/tests/unit_tests/test_pydantic_imports.py](libs/core/tests/unit_tests/test_pydantic_imports.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of **Runnables** and **LangChain Expression Language (LCEL)** within `langchain-core`. The `Runnable` interface defines a standardized unit of work that supports synchronous and asynchronous execution, streaming, batching, and declarative composition `[libs/core/langchain_core/runnables/base.py:197-212]()`.

As a parent page, this document outlines core composition primitives, configuration propagation, error handling (retries and fallbacks), configurable fields, and rate limiters. For deep technical implementation details on graph rendering, advanced event streaming, or chat message history runnables, refer to the child pages:
- [Graph Rendering and Visualization](#2.1.1)
- [Streaming, Events and Chat History Runnables](#2.1.2)

---

## 1. The Runnable Interface and LCEL Composition

At the center of `langchain-core` is the `Runnable` abstract base class (`Runnable`), which standardizes how prompts, models, output parsers, tools, and custom logic interact `[libs/core/langchain_core/runnables/base.py:197]()`. The interface supports core methods such as:

- `invoke`/`ainvoke`: synchronous and asynchronous single-input execution `[libs/core/langchain_core/runnables/base.py:203]()`.
- `batch`/`abatch`: batch processing multiple inputs concurrently `[libs/core/langchain_core/runnables/base.py:204]()`.
- `stream`/`astream`: stream outputs incrementally `[libs/core/langchain_core/runnables/base.py:205]()`.
- `astream_log`: streams outputs along with intermediate trace events `[libs/core/langchain_core/runnables/base.py:206-207]()`.

`Runnable`s expose schema information about their inputs, outputs, and config for static analysis and validation.

Runnables are empowered by declarative composition via LCEL operators:
- The `|` operator creates a `RunnableSequence`, running runnables sequentially, feeding output of one as input to the next `[libs/core/langchain_core/runnables/base.py:1]()`.
- Dictionary literals create `RunnableParallel`, running runnables concurrently with identical input, returning keyed outputs `[libs/core/langchain_core/runnables/base.py:1]()`.

These composite runnables inherit all execution capabilities, including streaming and batching `[libs/core/langchain_core/runnables/base.py:197-214]()`.

```mermaid
%% Title: LCEL Composition Pipeline
graph TD
    InputData[""Input Data""]
    Sequence["RunnableSequence (|)"]
    Prompt["PromptTemplate"]
    Model["BaseChatModel"]
    Parallel["RunnableParallel (dict)"]
    Parser["StrOutputParser"]
    OutputResult[""Output Result""]

    InputData --> Sequence
    Sequence --> Prompt
    Prompt --> Model
    Model --> Parallel
    Parallel --> Parser
    Parser --> OutputResult
```
*Figure 1: LCEL composition pipeline mapping components to execution flow.*

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]()`

---

## 2. Configuration Propagation and `RunnableConfig`

Execution of runnables can be customized and controlled at runtime with `RunnableConfig`, a dict-like configuration model encapsulating:

- Callback managers and tracing metadata (e.g., tags, run names) `[libs/core/langchain_core/runnables/config.py:57-130]()`
- Recursion limits and execution concurrency (`max_concurrency`, `recursion_limit`) `[libs/core/langchain_core/runnables/config.py:57-130]()`
- Configurable runtime fields (`configurable`) `[libs/core/langchain_core/runnables/config.py:57-130]()`

When a runnable invokes others (children), the config propagates downward automatically using context variables (`var_child_runnable_config`) `[libs/core/langchain_core/runnables/config.py:174-176]()`. Helper functions such as `merge_configs` and `patch_config` enable transparent layering and scoping of configurations `[libs/core/langchain_core/runnables/base.py:53-64]()`.

This supports deep observability integration (e.g., with LangSmith traces) and consistent runtime behavior without manual threading of context parameters across the call stack `[libs/core/langchain_core/runnables/config.py:57-130]()`.

```mermaid
%% Title: RunnableConfig Propagation
graph TD
    RootConfig["RunnableConfig (tags, callbacks, metadata)"]
    RunnableInvoke["Runnable.invoke(input, config)"]
    MergeConfigs["merge_configs() / patch_config()"]
    ChildExecution["Child Runnable Execution"]
    CallbackMgr["CallbackManager / Tracers"]

    RootConfig --> RunnableInvoke
    RunnableInvoke --> MergeConfigs
    MergeConfigs --> ChildExecution
    ChildExecution --> CallbackMgr
```
*Figure 2: Propagation of `RunnableConfig` through nested execution contexts.*

Sources: `[libs/core/langchain_core/runnables/base.py:53-64]()`, `[libs/core/langchain_core/runnables/config.py:57-130]()`

---

## 3. Retries, Fallbacks, and Rate Limiters

Robust production orchestration is supported via higher-level wrappers around runnables:

- **Fallbacks**: The `RunnableWithFallbacks` class wraps a base runnable with a list of fallback runnables to invoke sequentially if exceptions occur, enabling automatic failover across LLM providers or chains `[libs/core/langchain_core/runnables/fallbacks.py:37-48]()`. Developers can specify which exception types to catch and optionally pass exception details via `exception_key` `[libs/core/langchain_core/runnables/fallbacks.py:93-105]()`.

- **Retries**: `RunnableRetry` allows decorating runnables with policies implementing exponential backoff, jitter, and maximum attempt limits using `tenacity` under the hood, transparently retrying transient errors `[libs/core/langchain_core/runnables/retry.py:50-138]()`.

- **Rate Limiters**: Concurrency and rate limiting policies can be integrated using utilities like `gather_with_concurrency` and semaphore throttling in execution loops `[libs/core/langchain_core/runnables/utils.py:50-84]()`.

These resilience tools apply declaratively through runnable methods such as `.with_fallbacks()` and `.with_retry()`.

Sources: `[libs/core/langchain_core/runnables/fallbacks.py:37-105]()`, `[libs/core/langchain_core/runnables/retry.py:50-138]()`, `[libs/core/langchain_core/runnables/utils.py:50-84]()`

---

## 4. Configurable Fields and Runtime Selection

Runnables can be made dynamically configurable by exposing `ConfigurableField` and related specs `[libs/core/langchain_core/runnables/utils.py:67-72]()`. These enable parameters such as model names, temperature, or system prompts to be declared as configurable fields `[libs/core/langchain_core/runnables/configurable.py:50-56]()`.

`DynamicRunnable` manages selections among alternatives and config injection by resolving the effective runnable based on the current runtime config at invocation time `[libs/core/langchain_core/runnables/configurable.py:50-146]()`.

This mechanism supports advanced use cases like switching model implementations or prompt variants on the fly without rebuilding chain logic.

Sources: `[libs/core/langchain_core/runnables/configurable.py:50-146]()`, `[libs/core/langchain_core/runnables/utils.py:67-72]()`

---

## 5. Child Pages

As a parent page, this section links to child pages covering specific advanced runnable subsystems in depth:

- **[Graph Rendering and Visualization](#2.1.1)** — Covers runnable graph construction via `.get_graph()` and rendering engines using Mermaid, ASCII, and PNG formats.
- **[Streaming, Events and Chat History Runnables](#2.1.2)** — Covers asynchronous streaming event implementations (`astream_events` v1/v2), log streaming (`astream_log`), memory event streaming, and conversation history management via `RunnableWithMessageHistory`.

Sources: `[libs/core/langchain_core/runnables/base.py:197-212]()`, `[libs/core/langchain_core/runnables/history.py:40-60]()`

---

# Bridging Natural Language Space to Code Entities

```mermaid
%% Title: Natural Language Space to Runnable Code Entities
graph LR
    NLS1[""Unit of work for prompt/models/tools""] --> CE1["Runnable<br/>`Runnable` abstract class<br/>libs/core/langchain_core/runnables/base.py"]
    NLS2[""Declarative composition""] --> CE2["LCEL operators<br/>`|`, dict literal<br/>`RunnableSequence`, `RunnableParallel`<br/>libs/core/langchain_core/runnables/base.py"]
    NLS3[""Streaming and batching interface""] --> CE1
    NLS4[""Retries and fallback wrappers""] --> CE3["Retry & Fallback classes<br/>`RunnableWithFallbacks`, `RunnableRetry`<br/>libs/core/langchain_core/runnables/fallbacks.py"]
    NLS5[""Runtime config and metadata""] --> CE4["`RunnableConfig` dict<br/>libs/core/langchain_core/runnables/config.py"]
    NLS6[""Configurable runtime switching""] --> CE5["`DynamicRunnable`<br/>libs/core/langchain_core/runnables/configurable.py"]
    NLS7[""Chat History Management""] --> CE6["`RunnableWithMessageHistory`<br/>libs/core/langchain_core/runnables/history.py"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CE1,CE2,CE3,CE4,CE5,CE6 codeEntity;
```

```mermaid
%% Title: Runnable Execution Flow and Config Lifecycle
graph TD
    Input[""Input to Runnable.invoke()""] --> RunnableObj[""Runnable Instance<br/>`invoke`, `ainvoke`, `batch`, `stream`""]
    RunnableObj --> ConfigPropagate[""Propagate `RunnableConfig` via context variables<br/>(`var_child_runnable_config`)""]
    ConfigPropagate --> ChildRunnable[""Child Runnable(s) Invoked""]
    ChildRunnable --> Execution[""Actual Execution<br/>Prompt / Model / Tool""]
    Execution --> Output[""Output""]

    ConfigPropagate -.-> CallbackMgr[""Callback Manager & Tracers<br/>(LangSmith integration)""]
    CallbackMgr --> TraceStore[""Persistent Trace Storage""]

    RetryWrapper[""`.with_retry()` wrapper<br/>(`RunnableRetry`)""] --> RunnableObj
    FallbackWrapper[""`.with_fallbacks()` wrapper<br/>(`RunnableWithFallbacks`)""] --> RunnableObj
```

Sources:  
- `[libs/core/langchain_core/runnables/base.py:197-212]()`  
- `[libs/core/langchain_core/runnables/config.py:57-176]()`  
- `[libs/core/langchain_core/runnables/fallbacks.py:37-105]()`  
- `[libs/core/langchain_core/runnables/retry.py:50-138]()`  
- `[libs/core/langchain_core/runnables/configurable.py:50-146]()`  
- `[libs/core/langchain_core/runnables/history.py:40-60]()`

---

# Page: Graph Rendering and Visualization

# Graph Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/runnables/graph.py](libs/core/langchain_core/runnables/graph.py)
- [libs/core/langchain_core/runnables/graph_ascii.py](libs/core/langchain_core/runnables/graph_ascii.py)
- [libs/core/langchain_core/runnables/graph_mermaid.py](libs/core/langchain_core/runnables/graph_mermaid.py)
- [libs/core/langchain_core/runnables/graph_png.py](libs/core/langchain_core/runnables/graph_png.py)
- [libs/core/tests/unit_tests/runnables/__snapshots__/test_graph.ambr](libs/core/tests/unit_tests/runnables/__snapshots__/test_graph.ambr)
- [libs/core/tests/unit_tests/runnables/test_graph.py](libs/core/tests/unit_tests/runnables/test_graph.py)

</details>



The graph rendering and visualization subsystem in `langchain-core` supports the construction, inspection, and visual rendering of execution flows for composed `Runnable` objects (such as chains and workflows). It transforms `Runnable` compositions into graph data structures and renders these graphs using multiple output formats:

- **Mermaid.js syntax** for embedding in Markdown or web-based viewers,
- **ASCII art** for terminal-friendly rendering,
- **PNG images** for high-fidelity rasterized visualization.

This subsystem enables developers to introspect, document, and debug complex `Runnable` workflows with visually structured diagrams.

The key implementation modules are:

- **Core graph data structures and APIs:** `libs/core/langchain_core/runnables/graph.py` for defining `Graph`, `Node`, `Edge` and graph manipulation [libs/core/langchain_core/runnables/graph.py:1-242]()  
- **Mermaid diagram rendering:** `libs/core/langchain_core/runnables/graph_mermaid.py` for Mermaid.js syntax generation with styling, subgraphs, and frontmatter support [libs/core/langchain_core/runnables/graph_mermaid.py:1-215]()  
- **ASCII art rendering:** `libs/core/langchain_core/runnables/graph_ascii.py` for terminal-friendly DAG rendering using the Sugiyama layout algorithm via `grandalf` [libs/core/langchain_core/runnables/graph_ascii.py:1-222]()  
- **PNG raster rendering:** `libs/core/langchain_core/runnables/graph_png.py` for exporting graphs as PNG images with `pygraphviz` and Graphviz integration [libs/core/langchain_core/runnables/graph_png.py:1-215]()  

Sources: [libs/core/langchain_core/runnables/graph.py:1-242](), [libs/core/langchain_core/runnables/graph_mermaid.py:1-215](), [libs/core/langchain_core/runnables/graph_ascii.py:1-222](), [libs/core/langchain_core/runnables/graph_png.py:1-215]()

---

## Core Graph Data Structures (`Graph`, `Node`, `Edge`)

Runnables expose their internal structure through a directed graph representation composed of nodes and edges. This representation is used for visual rendering and further analysis.

### Primary Entities

- **`Edge`**: A directed connection identified by `source` and `target` node IDs. It can optionally carry `data` and a boolean `conditional` flag indicating dynamic branching edges [libs/core/langchain_core/runnables/graph.py:68-95]().

- **`Node`**: Represents an operation or schema barrier, uniquely identified by `id`, contains a `name` for display, and optional `data` which can be a `Runnable` object or a Pydantic model class. It also contains optional metadata [libs/core/langchain_core/runnables/graph.py:98-130]().

- **`Branch`**: Encapsulates branching logic with a predicate function and optional mapping to branch end nodes [libs/core/langchain_core/runnables/graph.py:133-140]().

### Graph Construction

The `Graph` class tracks nodes and edges, offers facilities to add and connect nodes, and to determine special nodes like the first and last node in execution flow.

Runnables generate their graph representation by invoking `.get_graph()`, which yields an instance of `Graph` that models their computational workflow [libs/core/langchain_core/runnables/graph.py:30](), [libs/core/tests/unit_tests/runnables/test_graph.py:27-42]().

### Code Entity to Runtime Graph Mapping Diagram

```mermaid
classDiagram
    class Runnable {
        +get_graph() Graph
    }
    class Graph {
        +dict nodes
        +list edges
        +add_node() Node
        +add_edge() Edge
        +draw_mermaid() str
        +draw_ascii() str
    }
    class Node {
        +str id
        +str name
        +Any data
        +dict metadata
    }
    class Edge {
        +str source
        +str target
        +Any data
        +bool conditional
    }
    Runnable --> Graph : "generates via get_graph()"
    Graph *-- Node : "contains"
    Graph *-- Edge : "contains"
```

Sources: [libs/core/langchain_core/runnables/graph.py:68-140](), [libs/core/langchain_core/runnables/graph.py:30]()

---

## Mermaid Rendering (`draw_mermaid`)

Mermaid is a popular syntax for defining flowcharts in Markdown and web contexts. The `draw_mermaid` function generates Mermaid graph syntax from the `graph` data structures. It supports advanced features such as styling nodes, rendering conditional edges, grouping nodes into hierarchical subgraphs, and customizable frontmatter for Mermaid configurations.

### `draw_mermaid` Functionality

- **Inputs**:  
  - `nodes` and `edges` from the `Graph` object [libs/core/langchain_core/runnables/graph_mermaid.py:86-88]().  
  - Optional parameters like `first_node`, `last_node` to highlight entry and exit nodes [libs/core/langchain_core/runnables/graph_mermaid.py:90-91]().  
  - Customizable `node_styles` for coloring specific node types [libs/core/langchain_core/runnables/graph_mermaid.py:94]().  
  - `curve_style` to define edge curve rendering (e.g., linear, cardinal) [libs/core/langchain_core/runnables/graph_mermaid.py:93]().  
  - `wrap_label_n_words` to format edge labels neatly [libs/core/langchain_core/runnables/graph_mermaid.py:95]().  
  - `frontmatter_config` for injecting Mermaid configuration YAML frontmatter (e.g., setting themes, flowchart options) [libs/core/langchain_core/runnables/graph_mermaid.py:96]().

- **Hierarchy Support**:  
  Nodes with colon (`:`) delimiters in their IDs are parsed into nested subgraphs using Mermaid's `subgraph` constructs, preserving logical grouping and namespace separation in visualization [libs/core/langchain_core/runnables/graph_mermaid.py:157-164]().

- **Node Labeling and Metadata**:  
  Labels sanitize special Markdown characters and optionally embed node metadata as HTML fragments within node boxes [libs/core/langchain_core/runnables/graph_mermaid.py:58-62](), [libs/core/langchain_core/runnables/graph_mermaid.py:173-190]().

- **Output**:  
  Complete Mermaid-formatted graph string ready for rendering in Mermaid-compatible viewers, optionally with YAML frontmatter config blocks [libs/core/langchain_core/runnables/graph_mermaid.py:97-152]().

### Mermaid Rendering Pipeline

```mermaid
graph TD;
    subgraph "libs/core/langchain_core/runnables/"
        G["Graph"]
        DM["draw_mermaid"]
        SC["_to_safe_id"]
        SG["Subgraph_Grouping"]
        OUTPUT["Mermaid_Syntax"]
        G --> DM
        DM --> SC
        SC --> SG
        SG --> OUTPUT
    end
```

Sources: [libs/core/langchain_core/runnables/graph_mermaid.py:58-215]()

---

## ASCII Rendering (`graph_ascii.py`)

When graphical display is impractical, an ASCII art renderer provides a terminal-friendly graph visualization leveraging the `grandalf` library for layout computation.

### Implementation Highlights

- **VertexViewer**:  
  Defines bounding box dimensions for each node to facilitate layout calculations during graph rendering. Vertices have a fixed height and variable width depending on node name length [libs/core/langchain_core/runnables/graph_ascii.py:27-56]().

- **AsciiCanvas**:  
  Implements a mutable 2D grid canvas allowing insertion of character points, horizontal/vertical/diagonal lines, text, and rectangles to draw boxes representing nodes and edges [libs/core/langchain_core/runnables/graph_ascii.py:57-192]().

- **Sugiyama Layout Algorithm**:  
  The `_build_sugiyama_layout` function converts `Graph` nodes and edges into `grandalf` vertices and edges, applies hierarchical Sugiyama layering and edge routing to produce an aesthetically pleasing layout [libs/core/langchain_core/runnables/graph_ascii.py:201-222]().

- **Rendering Output**:  
  The final ASCII diagram uses characters like `+`, `-`, `|`, and `*` to draw node boxes and connecting edges with clear hierarchical flow. This output is suitable for logs, console prints, and quick inspection.

Sources: [libs/core/langchain_core/runnables/graph_ascii.py:1-222]()

---

## PNG Renderer (`PngDrawer`)

The PNG renderer leverages the `pygraphviz` Python bindings and Graphviz layout engines to produce high-resolution visual diagrams saved as PNG files.

### Features and Workflow

- **Initialization**:  
  The `PngDrawer` class can be instantiated with optional font settings and customizable label dictionaries for both nodes and edges. Labels override default names with tailored strings for clarity or branding [libs/core/langchain_core/runnables/graph_png.py:28-53]().

- **Graph Construction**:  
  The `draw` method builds a `pgv.AGraph` directed graph object with customized node separation and rank separation distances [libs/core/langchain_core/runnables/graph_png.py:120-140]().

- **Node and Subgraph Addition**:  
  Nodes are added with filled yellow styling and bold labels. Subgraphs are recursively created via grouping nodes with shared hierarchical prefixes into clustered subgraphs, preserving nested visualization [libs/core/langchain_core/runnables/graph_png.py:160-190]().

- **Edge Addition and Styling**:  
  Edges are added with conditional edges rendered as dotted lines, and labels adjusted via configured overrides [libs/core/langchain_core/runnables/graph_png.py:191-203]().

- **Rendering and Output**:  
  The graph is rendered using the `dot` layout to PNG. The rendered binary data is either saved to disk (if a path is specified) or returned directly as bytes for in-memory usage. Proper cleanup is ensured by closing the `pgv.AGraph` instance [libs/core/langchain_core/runnables/graph_png.py:120-154]().

Sources: [libs/core/langchain_core/runnables/graph_png.py:1-215]()

---

## Summary Diagram: From Natural Language Composition to Graph Visualization

This diagram maps the high-level operational flow from invoking `Runnable` composition in natural language space through to various code entities responsible for graph creation and rendering:

```mermaid
graph TD
    NL["NaturalLanguageInput:ChainOrRunnableComposition"]
    RN["Runnable.get_graph()"]
    G["Graph(nodes: dict, edges: list)"]
    GD["draw_mermaid()"]
    GA["_build_sugiyama_layout()"]
    PG["PngDrawer.draw()"]
    MM["graph_mermaid.py"]
    AA["graph_ascii.py"]
    PP["graph_png.py"]

    NL --> RN
    RN --> G
    G --> GD
    G --> GA
    G --> PG

    GD --> MM
    GA --> AA
    PG --> PP
```

Sources: [libs/core/langchain_core/runnables/graph.py:1-242](), [libs/core/langchain_core/runnables/graph_mermaid.py:1-215](), [libs/core/langchain_core/runnables/graph_ascii.py:1-222](), [libs/core/langchain_core/runnables/graph_png.py:1-215]()

---

## Graph JSON Serialization and Metadata

Nodes support serialization to JSON including:

- Simple identifier strings for schema or unlabeled nodes,
- Runnable-specific metadata with LCID, type,
- Optionally, full Pydantic model schemas embedded in output JSON.

This serialization aids debugging, graph storage, and external tooling integration [libs/core/langchain_core/runnables/graph.py:202-242]().

Sources: [libs/core/langchain_core/runnables/graph.py:202-242]()

---

## Testing and Validation

Unit tests in `libs/core/tests/unit_tests/runnables/test_graph.py` cover key functionalities:

- Graph construction from various `Runnable` components,
- Trimming graph nodes (e.g., first/last nodes),
- Mermaid and ASCII output snapshot testing,
- Complex graph shapes including sequence and nested subgraph cases.

Tests also validate Mermaid output rendering correctness with frontmatter and special character escapes [libs/core/tests/unit_tests/runnables/test_graph.py:27-159]().

Sources: [libs/core/tests/unit_tests/runnables/test_graph.py:27-159](), [libs/core/tests/unit_tests/runnables/__snapshots__/test_graph.ambr:1-141]()

---

# References

- Core Graph Types and Utilities: `libs/core/langchain_core/runnables/graph.py`  
- Mermaid Renderer Implementation: `libs/core/langchain_core/runnables/graph_mermaid.py`  
- ASCII Art Renderer Implementation: `libs/core/langchain_core/runnables/graph_ascii.py`  
- PNG Renderer Implementation: `libs/core/langchain_core/runnables/graph_png.py`  
- Unit Test Examples: `libs/core/tests/unit_tests/runnables/test_graph.py`

Sources: [libs/core/langchain_core/runnables/graph.py:1-242](), [libs/core/langchain_core/runnables/graph_mermaid.py:1-215](), [libs/core/langchain_core/runnables/graph_ascii.py:1-222](), [libs/core/langchain_core/runnables/graph_png.py:1-215](), [libs/core/tests/unit_tests/runnables/test_graph.py:1-159]()

---

# Page: Streaming, Events and Chat History Runnables

# Streaming, Events and Chat History Runnables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/agents.py](libs/core/langchain_core/agents.py)
- [libs/core/langchain_core/caches.py](libs/core/langchain_core/caches.py)
- [libs/core/langchain_core/chat_history.py](libs/core/langchain_core/chat_history.py)
- [libs/core/langchain_core/chat_loaders.py](libs/core/langchain_core/chat_loaders.py)
- [libs/core/langchain_core/chat_sessions.py](libs/core/langchain_core/chat_sessions.py)
- [libs/core/langchain_core/exceptions.py](libs/core/langchain_core/exceptions.py)
- [libs/core/langchain_core/globals.py](libs/core/langchain_core/globals.py)
- [libs/core/langchain_core/prompt_values.py](libs/core/langchain_core/prompt_values.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/stores.py](libs/core/langchain_core/stores.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/langchain_core/utils/aiter.py](libs/core/langchain_core/utils/aiter.py)
- [libs/core/langchain_core/utils/iter.py](libs/core/langchain_core/utils/iter.py)
- [libs/core/tests/unit_tests/chat_history/__init__.py](libs/core/tests/unit_tests/chat_history/__init__.py)
- [libs/core/tests/unit_tests/chat_history/test_chat_history.py](libs/core/tests/unit_tests/chat_history/test_chat_history.py)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)
- [libs/core/tests/unit_tests/utils/test_aiter.py](libs/core/tests/unit_tests/utils/test_aiter.py)
- [libs/core/tests/unit_tests/utils/test_iter.py](libs/core/tests/unit_tests/utils/test_iter.py)
- [libs/langchain/langchain_classic/evaluation/schema.py](libs/langchain/langchain_classic/evaluation/schema.py)
- [libs/langchain/langchain_classic/storage/file_system.py](libs/langchain/langchain_classic/storage/file_system.py)
- [libs/langchain/tests/integration_tests/conftest.py](libs/langchain/tests/integration_tests/conftest.py)
- [libs/langchain/tests/unit_tests/embeddings/test_caching.py](libs/langchain/tests/unit_tests/embeddings/test_caching.py)
- [libs/langchain/tests/unit_tests/storage/test_filesystem.py](libs/langchain/tests/unit_tests/storage/test_filesystem.py)

</details>



## Purpose and Scope

This page documents the advanced primitives in `langchain-core` for asynchronous streaming of events (including fine-grained run state changes), event logs, and chat conversation history management. It covers:

- Low-level streaming event APIs (`astream_events`) with versions v1 and v2 [libs/core/langchain_core/tracers/event_stream.py:101-204](),
- Log streaming using patch-based event logs (`astream_log` and `LogStreamCallbackHandler`) [libs/core/langchain_core/tracers/log_stream.py:40-222](),
- Thread-safe asynchronous event queues with `_MemoryStream` [libs/core/langchain_core/tracers/memory_stream.py](),
- Chat history management as a runnable wrapper via `RunnableWithMessageHistory` [libs/core/langchain_core/runnables/history.py]().

These enable developers to build reactive pipelines with detailed observability and state persistence.

Sources: 
- `libs/core/langchain_core/tracers/event_stream.py:101-204`
- `libs/core/langchain_core/tracers/log_stream.py:40-222`
- `libs/core/langchain_core/tracers/memory_stream.py`
- `libs/core/langchain_core/runnables/history.py`

---

## 1. Unified Event Streaming: `astream_events` v1 and v2

LangChain exposes a unified streaming interface through the method `astream_events()` on a `Runnable` [libs/core/langchain_core/runnables/base.py](), enabling an asynchronous stream of all lifecycle events across the entire runnable graph (e.g., chains, tools, prompts, and language models).

### Core Implementation

At its core is the `_AstreamEventsCallbackHandler` class [libs/core/langchain_core/tracers/event_stream.py:101-145](), a callback handler that combines asynchronous callback handling and a streaming callback interface. It collects events emitted during a runnable's execution and pushes them into a `_MemoryStream` queue [libs/core/langchain_core/tracers/event_stream.py:142-145]().

Key responsibilities:
- Maintains a mapping of active run IDs to metadata (`run_map`) [libs/core/langchain_core/tracers/event_stream.py:122-122](),
- Manages parent-child run relationships (`parent_map`) for hierarchical event structure [libs/core/langchain_core/tracers/event_stream.py:128-128](),
- Filters events via `_RootEventFilter` to include/exclude based on names, types, or tags [libs/core/langchain_core/tracers/event_stream.py:133-140](),
- Emits filtered standardized `StreamEvent` dicts asynchronously via the internal queue [libs/core/langchain_core/tracers/event_stream.py:165-168]().

### Differences Between Versions

- **Version v1**: The initial version supported flat event streams without explicit parent-child linkage refinements.
- **Version v2**: Introduces enhanced parent ID tracking, better event metadata, and structured output chunks to improve downstream tooling compatibility and traceability.

Title: "Event Streaming Flow via astream_events"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EndUser["User Request: Stream Execution Events"] --> callRun["Runnable.astream_events()"]
    end

    subgraph "CodeEntitySpace"
        callRun --> evHandler["_AstreamEventsCallbackHandler"]
        evHandler --> filter["_RootEventFilter"]
        filter --> memStream["_MemoryStream"]
        memStream --> asyncIter["AsyncIterator[StreamEvent]"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `libs/core/langchain_core/tracers/event_stream.py:101-204`
- `libs/core/langchain_core/runnables/base.py`

---

## 2. Run Log Streaming: `astream_log` and `LogStreamCallbackHandler`

LangChain also supports capturing runnable executions as incremental logs via `astream_log` streaming. This uses `LogStreamCallbackHandler`, a callback handler emitting patches that can re-create the entire execution run tree [libs/core/langchain_core/tracers/log_stream.py:1-42]().

### Key Data Structures

- **LogEntry**: Represents an individual sub-run with execution details such as ID, name, run type, tags, metadata, timestamps, streamed chunks, final output, and inputs [libs/core/langchain_core/tracers/log_stream.py:40-81]().
- **RunState**: Maintains the full current state of the run, including all accumulated logs as a dictionary of named sub-runs, as well as streamed outputs and final outputs for the root run [libs/core/langchain_core/tracers/log_stream.py:83-114]().
- **RunLogPatch**: Contains a JSONPatch operation list that describes how to transform an empty initial state to the current partial state [libs/core/langchain_core/tracers/log_stream.py:115-167]().
- **RunLog**: Combines `RunLogPatch` with a concrete `RunState` snapshot for stateful manipulation and addition of patches [libs/core/langchain_core/tracers/log_stream.py:168-222]().

Sources:
- `libs/core/langchain_core/tracers/log_stream.py:40-222`

---

## 3. Asynchronous Memory and Queue Primitives: `_MemoryStream`

The `_MemoryStream` class underpins the asynchronous communication between synchronous execution contexts and asynchronous event consumers [libs/core/langchain_core/tracers/memory_stream.py]().

### Purpose and Behavior
- Provides a thread-safe, event loop-aware asynchronous queue [libs/core/langchain_core/tracers/memory_stream.py]().
- Separates send and receive interfaces to allow multiple readers and one writer pattern [libs/core/langchain_core/tracers/event_stream.py:142-145]().

Title: "Cross-thread Asynchronous Streaming via _MemoryStream Queue"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SyncThread["Synchronous Execution & Callbacks"] --> sendStream["_MemoryStream.get_send_stream()"]
    end

    subgraph "CodeEntitySpace"
        sendStream --> internalQueue["Internal Async Queue / _MemoryStream"]
        internalQueue --> receiveStream["_MemoryStream.get_receive_stream()"]
        receiveStream --> asyncConsumer["Async Event Consumer Iterator"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `libs/core/langchain_core/tracers/memory_stream.py`
- `libs/core/langchain_core/tracers/event_stream.py:142-145`

---

## 4. Chat History Management: `RunnableWithMessageHistory`

The `RunnableWithMessageHistory` class is a wrapper runnable that transparently manages the chat session history for the wrapped runnable [libs/core/langchain_core/runnables/history.py]() [libs/core/langchain_core/chat_history.py:31-100]().

### Overview
- Wraps any inner `Runnable` that consumes chat messages or prompt parameters [libs/core/langchain_core/runnables/history.py]().
- Requires configuration indicating the session (e.g., `session_id`) to look up or create the relevant message history [libs/core/langchain_core/runnables/history.py]().
- Calls a user-provided session factory callback to get a `BaseChatMessageHistory` instance corresponding to the session [libs/core/langchain_core/chat_history.py:31-100]().
- Reads historical messages and injects them into the input before invocation, appending input/output messages back after invocation [libs/core/langchain_core/runnables/history.py]().

Title: "Message History Management with RunnableWithMessageHistory"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserInput["User Input Messages"] --> RWMH["RunnableWithMessageHistory"]
    end

    subgraph "CodeEntitySpace"
        RWMH --> SessionFactory["GetSessionHistoryCallable()"]
        SessionFactory --> ChatHistory["BaseChatMessageHistory"]
        ChatHistory --> LoadMsgs["Load Prior Messages"]
        LoadMsgs --> RWMH
        RWMH --> InnerRunnable["Wrapped Runnable"]
        InnerRunnable --> OutputMsgs["AIMessage / Output"]
        OutputMsgs --> SaveMsgs["add_messages() / add_message()"]
        SaveMsgs --> ChatHistory
        RWMH --> UserOutput["Return Response"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `libs/core/langchain_core/runnables/history.py`
- `libs/core/langchain_core/chat_history.py:31-185`

---

## Summary Table of Relevant Classes and Modules

| Concept                         | Core Classes / Functions                        | File Location and Lines       |
|--------------------------------|------------------------------------------------|------------------------------|
| Event Streaming Handler        | `_AstreamEventsCallbackHandler`                | `tracers/event_stream.py:101-204`   |
| Event Filter                   | `_RootEventFilter`                              | `tracers/event_stream.py:133-140`   |
| Log Stream Handler             | `LogStreamCallbackHandler`, `RunLog`, `RunLogPatch` | `tracers/log_stream.py:40-222`      |
| Thread-Safe Async Queue        | `_MemoryStream`, `_get_or_create_loop`          | `tracers/memory_stream.py`   |
| Chat History Base              | `BaseChatMessageHistory`                        | `chat_history.py:31-185`             |
| Chat History Runnable Wrapper | `RunnableWithMessageHistory`                    | `runnables/history.py`         |

Sources:
- `libs/core/langchain_core/tracers/event_stream.py:101-204`
- `libs/core/langchain_core/tracers/log_stream.py:40-222`
- `libs/core/langchain_core/tracers/memory_stream.py`
- `libs/core/langchain_core/chat_history.py:31-185`
- `libs/core/langchain_core/runnables/history.py`

---

# Page: Messages and Content Blocks

# Messages and Content Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/messages/__init__.py](libs/core/langchain_core/messages/__init__.py)
- [libs/core/langchain_core/messages/ai.py](libs/core/langchain_core/messages/ai.py)
- [libs/core/langchain_core/messages/base.py](libs/core/langchain_core/messages/base.py)
- [libs/core/langchain_core/messages/chat.py](libs/core/langchain_core/messages/chat.py)
- [libs/core/langchain_core/messages/function.py](libs/core/langchain_core/messages/function.py)
- [libs/core/langchain_core/messages/human.py](libs/core/langchain_core/messages/human.py)
- [libs/core/langchain_core/messages/modifier.py](libs/core/langchain_core/messages/modifier.py)
- [libs/core/langchain_core/messages/notification.py](libs/core/langchain_core/messages/notification.py)
- [libs/core/langchain_core/messages/system.py](libs/core/langchain_core/messages/system.py)
- [libs/core/langchain_core/messages/tool.py](libs/core/langchain_core/messages/tool.py)
- [libs/core/langchain_core/messages/utils.py](libs/core/langchain_core/messages/utils.py)
- [libs/core/langchain_core/utils/_merge.py](libs/core/langchain_core/utils/_merge.py)
- [libs/core/langchain_core/utils/formatting.py](libs/core/langchain_core/utils/formatting.py)
- [libs/core/tests/unit_tests/messages/test_ai.py](libs/core/tests/unit_tests/messages/test_ai.py)
- [libs/core/tests/unit_tests/messages/test_imports.py](libs/core/tests/unit_tests/messages/test_imports.py)
- [libs/core/tests/unit_tests/messages/test_notification.py](libs/core/tests/unit_tests/messages/test_notification.py)
- [libs/core/tests/unit_tests/messages/test_utils.py](libs/core/tests/unit_tests/messages/test_utils.py)
- [libs/core/tests/unit_tests/prompts/__snapshots__/test_chat.ambr](libs/core/tests/unit_tests/prompts/__snapshots__/test_chat.ambr)
- [libs/core/tests/unit_tests/test_messages.py](libs/core/tests/unit_tests/test_messages.py)
- [libs/core/tests/unit_tests/utils/test_formatting.py](libs/core/tests/unit_tests/utils/test_formatting.py)

</details>



Messages and Content Blocks form the standardized communication layer in `langchain-core` (`libs/core/langchain_core/messages/`) [libs/core/langchain_core/messages/__init__.py:1-212](). They provide a unified, provider-agnostic abstraction for interacting with chat models and tooling. This abstraction manages various content forms including plain text, multi-modal content blocks, tool invocation requests and responses, streaming chunks, and detailed token usage metadata to facilitate robust agent workflows and analytics.

---

## 1. BaseMessage Hierarchy and Message Types

The foundation of LangChain's chat input/output system is the `BaseMessage` class (`libs/core/langchain_core/messages/base.py:93-144`) [libs/core/langchain_core/messages/base.py:93-144](). It defines core fields like `content` (which can be plain text or structured content blocks), optional identifiers, and extensible metadata. From this base, various specialized message types derive, representing distinct conversational roles or operational semantics:

| Message Class      | Purpose                                                                                     | File Reference                               |
|--------------------|---------------------------------------------------------------------------------------------|----------------------------------------------|
| `HumanMessage`     | User-supplied input messages                                                                | `libs/core/langchain_core/messages/human.py:9-30` |
| `AIMessage`        | Responses generated by a language model                                                     | `libs/core/langchain_core/messages/ai.py:160-184` |
| `SystemMessage`    | System-level instructions that prime model behavior                                         | `libs/core/langchain_core/messages/system.py:9-30` |
| `ToolMessage`      | Tool execution results sent back to the model                                              | `libs/core/langchain_core/messages/tool.py:26-83` |
| `RemoveMessage`    | Special message to mark removal of another message, used in stateful graph flows            | `libs/core/langchain_core/messages/modifier.py:8-13` |

For streaming scenarios, each message type has a corresponding chunk variant (e.g., `AIMessageChunk`, `ToolMessageChunk`) that supports incremental token streaming, operator overloading (`__add__`), and merging (`libs/core/tests/unit_tests/test_messages.py:50-125`) [libs/core/tests/unit_tests/test_messages.py:50-125]().

Title: "Message Inheritance Hierarchy in langchain-core"
```mermaid
graph TD
    BaseMessage["BaseMessage (libs/core/langchain_core/messages/base.py)"] --> HumanMessage["HumanMessage (libs/core/langchain_core/messages/human.py)"]
    BaseMessage --> AIMessage["AIMessage (libs/core/langchain_core/messages/ai.py)"]
    BaseMessage --> SystemMessage["SystemMessage (libs/core/langchain_core/messages/system.py)"]
    BaseMessage --> ToolMessage["ToolMessage (libs/core/langchain_core/messages/tool.py)"]
    BaseMessage --> ChatMessage["ChatMessage (libs/core/langchain_core/messages/chat.py)"]
    BaseMessage --> RemoveMessage["RemoveMessage (libs/core/langchain_core/messages/modifier.py)"]
    
    BaseMessageChunk["BaseMessageChunk"] --> HumanMessageChunk["HumanMessageChunk"]
    BaseMessageChunk --> AIMessageChunk["AIMessageChunk"]
    BaseMessageChunk --> SystemMessageChunk["SystemMessageChunk"]
    BaseMessageChunk --> ToolMessageChunk["ToolMessageChunk"]
```
Sources: `libs/core/langchain_core/messages/base.py:93-144`, `libs/core/langchain_core/messages/human.py:9-30`, `libs/core/langchain_core/messages/ai.py:160-184`, `libs/core/langchain_core/messages/system.py:9-30`, `libs/core/langchain_core/messages/tool.py:26-174`, `libs/core/langchain_core/messages/modifier.py:8-33`

---

## 2. AIMessage, ToolMessage and Structured Model Outputs

Two key message types facilitate tool-calling integration and structured output handling:

- **`AIMessage`**: Represents a language model's response, containing textual or multi-modal `content`, structured `tool_calls`, `invalid_tool_calls` capturing parsing errors, and standardized `usage_metadata` (`libs/core/langchain_core/messages/ai.py:160-184`) [libs/core/langchain_core/messages/ai.py:160-184]().
- **`ToolMessage`**: Carries the execution results of a tool invoked by an `AIMessage`. It maps back uniquely to a tool call via `tool_call_id`. To support large outputs, it includes an `artifact` field that holds the full tool output without forwarding it to the language model (`libs/core/langchain_core/messages/tool.py:26-83`) [libs/core/langchain_core/messages/tool.py:26-83]().

Title: "Tool Invocation Flow with AIMessage and ToolMessage"
```mermaid
graph LR
    BaseChatModel["BaseChatModel (langchain_core.language_models)"] -->|"Returns"| AIMessage["AIMessage (libs/core/langchain_core/messages/ai.py)"]
    AIMessage -->|"Requests Tool Invocations"| BaseTool["BaseTool (langchain_core.tools)"]
    BaseTool -->|"Produces"| ToolMessage["ToolMessage (libs/core/langchain_core/messages/tool.py)"]
    ToolMessage -->|"Feeds Results Back"| BaseChatModel
    
    subgraph AIM_block["AIMessage Fields"]
        Content["content"]
        ToolCalls["tool_calls"]
        UsageMeta["usage_metadata"]
    end
    
    subgraph TM_block["ToolMessage Fields"]
        TContent["content"]
        ToolCallID["tool_call_id"]
        Artifact["artifact"]
    end
    
    AIMessage -- Contains --> AIM_block
    ToolMessage -- Contains --> TM_block
```
Sources: `libs/core/langchain_core/messages/ai.py:160-180`, `libs/core/langchain_core/messages/tool.py:26-83`

---

## 3. Chunk Merging and Streaming Architecture

To support token-level streaming from chat models, each message type has a corresponding chunk variant (`BaseMessageChunk`) that can be combined through operator overloading (`__add__`). Chunk merging logic ensures incremental tokens or partial data combine correctly, handling structured content and tool call fragments via `merge_dicts` and `merge_lists` (`libs/core/langchain_core/utils/_merge.py:6-95`) [libs/core/langchain_core/utils/_merge.py:6-95]().

Streaming tests verify that partial JSON arguments for tool calls index correctly and stream tokens accumulate without loss (`libs/core/tests/unit_tests/test_messages.py:50-125`) [libs/core/tests/unit_tests/test_messages.py:50-125]().

Sources: `libs/core/tests/unit_tests/test_messages.py:50-125`, `libs/core/langchain_core/utils/_merge.py:6-95`, `libs/core/tests/unit_tests/messages/test_utils.py:87-152`

---

## 4. Usage Metadata and Token Accounting

For usage analytics and billing, `AIMessage` supports the `UsageMetadata` structure (`libs/core/langchain_core/messages/ai.py:104-158`) [libs/core/langchain_core/messages/ai.py:104-158](). This standardizes token counting across all models and providers:

| Field                 | Type        | Description                                                                                  |
|-----------------------|-------------|----------------------------------------------------------------------------------------------|
| `input_tokens`        | `int`       | Total prompt tokens consumed (`libs/core/langchain_core/messages/ai.py:138-139`) [libs/core/langchain_core/messages/ai.py:138-139]() |
| `output_tokens`       | `int`       | Total completion tokens generated (`libs/core/langchain_core/messages/ai.py:141-142`) [libs/core/langchain_core/messages/ai.py:141-142]() |
| `total_tokens`        | `int`       | Sum of input and output tokens (`libs/core/langchain_core/messages/ai.py:144-145`) [libs/core/langchain_core/messages/ai.py:144-145]() |
| `input_token_details` | `InputTokenDetails`   | Granular breakdown by source e.g., audio, cache creation, cache hits (`libs/core/langchain_core/messages/ai.py:38-71`) [libs/core/langchain_core/messages/ai.py:38-71]() |
| `output_token_details`| `OutputTokenDetails`  | Breakdown of output tokens e.g., audio, reasoning tokens (`libs/core/langchain_core/messages/ai.py:74-101`) [libs/core/langchain_core/messages/ai.py:74-101]() |

Sources: `libs/core/langchain_core/messages/ai.py:38-158`

---

## 5. Message Utilities (Filtering, Conversion, Formatting)

The `messages/utils.py` module offers essential helpers for working with collections of messages:

- **`filter_messages()`**: Select or exclude messages by name, type, or unique IDs (`libs/core/tests/unit_tests/messages/test_utils.py:140-185`) [libs/core/tests/unit_tests/messages/test_utils.py:140-185]().
- **`merge_message_runs()`**: Concatenate consecutive messages of the same type into a single message (`libs/core/tests/unit_tests/messages/test_utils.py:35-85`) [libs/core/tests/unit_tests/messages/test_utils.py:35-85]().
- **`convert_to_messages()`**: Convert dict-based or tuple-based role/message data into validated `BaseMessage` objects (`libs/core/langchain_core/messages/utils.py:1-63`) [libs/core/langchain_core/messages/utils.py:1-63]().
- **`get_buffer_string()`**: Serialize a sequence of messages into a human-readable string transcript (`libs/core/langchain_core/messages/utils.py:1-28`) [libs/core/langchain_core/messages/utils.py:1-28]().

Sources: `libs/core/langchain_core/messages/utils.py:1-130`, `libs/core/tests/unit_tests/messages/test_utils.py:1-200`

---

## 6. Provider Block Translators

Different AI providers have unique requirements for representing content blocks and tool call payloads. `langchain-core` accommodates this diversity through provider-specific block translators.

For details, see [Block Translators for Providers](#2.2.1) — Standard content block translation for OpenAI, Anthropic, Google GenAI, Bedrock, Groq.

Sources: `libs/core/langchain_core/messages/utils.py:38-40`

---

# Page: Block Translators for Providers

# Block Translators for Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/messages/block_translators/anthropic.py](libs/core/langchain_core/messages/block_translators/anthropic.py)
- [libs/core/langchain_core/messages/block_translators/bedrock.py](libs/core/langchain_core/messages/block_translators/bedrock.py)
- [libs/core/langchain_core/messages/block_translators/bedrock_converse.py](libs/core/langchain_core/messages/block_translators/bedrock_converse.py)
- [libs/core/langchain_core/messages/block_translators/google_genai.py](libs/core/langchain_core/messages/block_translators/google_genai.py)
- [libs/core/langchain_core/messages/block_translators/groq.py](libs/core/langchain_core/messages/block_translators/groq.py)
- [libs/core/langchain_core/messages/block_translators/openai.py](libs/core/langchain_core/messages/block_translators/openai.py)
- [libs/core/tests/unit_tests/messages/block_translators/test_anthropic.py](libs/core/tests/unit_tests/messages/block_translators/test_anthropic.py)
- [libs/core/tests/unit_tests/messages/block_translators/test_bedrock.py](libs/core/tests/unit_tests/messages/block_translators/test_bedrock.py)
- [libs/core/tests/unit_tests/messages/block_translators/test_bedrock_converse.py](libs/core/tests/unit_tests/messages/block_translators/test_bedrock_converse.py)
- [libs/core/tests/unit_tests/messages/block_translators/test_google_genai.py](libs/core/tests/unit_tests/messages/block_translators/test_google_genai.py)
- [libs/core/tests/unit_tests/messages/block_translators/test_openai.py](libs/core/tests/unit_tests/messages/block_translators/test_openai.py)
- [libs/core/tests/unit_tests/messages/test_refusal.py](libs/core/tests/unit_tests/messages/test_refusal.py)
- [libs/partners/anthropic/langchain_anthropic/_compat.py](libs/partners/anthropic/langchain_anthropic/_compat.py)
- [libs/partners/anthropic/tests/unit_tests/test_compat.py](libs/partners/anthropic/tests/unit_tests/test_compat.py)
- [libs/partners/anthropic/tests/unit_tests/test_refusal.py](libs/partners/anthropic/tests/unit_tests/test_refusal.py)

</details>



## Purpose and Scope
The block translators subsystem within `langchain_core` standardizes provider-specific model response formats—covering OpenAI, Anthropic, Google GenAI, Amazon Bedrock, and Groq—into unified LangChain v1 content blocks (`ContentBlock`). This harmonization enables consistent processing of complex multi-modal content including text, images, files, citations, reasoning, and tool call metadata across disparate LLM backend providers. It abstracts away vendor-specific payload formats so downstream application logic can interact with a uniform content block schema.

---

## 1. Translator Architecture and Registry

Block translators act as protocol adapters, mapping disparate source-specific payload structures to the LangChain canonical v1 message and content block representation. This involves parsing raw API message content and response metadata, then translating to standard objects like `AIMessage`, `AIMessageChunk`, and associated content blocks.

Each supported provider has a dedicated translator module incorporating conversions for:

- **Text, images, audio, files** in multiple formats (URLs, base64 data, IDs)
- **Tool calls and tool call chunks**
- **Reasoning/thinking content blocks**
- **Citations and grounding metadata**

### Diagram: Provider Block Translators to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        OpenAI["OpenAI Chat Completions / Responses"]
        Anthropic["Anthropic Messages API"]
        Google["Google GenAI Grounding / Multimodal"]
        Bedrock["Bedrock Converse"]
        Groq["Groq Reasoning / Built-in Tools"]
    end

    subgraph "Code Entity Space"
        OpenAIModule["libs/core/langchain_core/messages/block_translators/openai.py"]
        AnthropicModule["libs/core/langchain_core/messages/block_translators/anthropic.py"]
        GoogleModule["libs/core/langchain_core/messages/block_translators/google_genai.py"]
        BedrockModule["libs/core/langchain_core/messages/block_translators/bedrock_converse.py"]
        GroqModule["libs/core/langchain_core/messages/block_translators/groq.py"]
    end

    OpenAI --> OpenAIModule
    Anthropic --> AnthropicModule
    Google --> GoogleModule
    Bedrock --> BedrockModule
    Groq --> GroqModule
```

Sources: `libs/core/langchain_core/messages/block_translators/openai.py:1-153`(), `libs/core/langchain_core/messages/block_translators/anthropic.py:33-163`(), `libs/core/langchain_core/messages/block_translators/google_genai.py:25-181`(), `libs/core/langchain_core/messages/block_translators/bedrock_converse.py:33-125`(), `libs/core/langchain_core/messages/block_translators/groq.py:51-118`().

---

## 2. OpenAI Block Translation

The OpenAI block translator converts LangChain standard content blocks into the appropriate OpenAI Chat Completions or Responses API payloads, handling nuances across image, file, and audio block formats.

### Key Functions

- **`convert_to_openai_image_block(block)`**  
  Converts an `ImageContentBlock` to OpenAI's expected `image_url` structure.  
  - Supports `url` or base64-encoded image data with MIME type.  
  - Raises `ValueError` for missing required fields or unsupported source types.  
  [libs/core/langchain_core/messages/block_translators/openai.py:22-55]()

- **`convert_to_openai_data_block(block, api="chat/completions")`**  
  Formats a standard data block (`image`, `file`, or `audio`) for the targeted OpenAI API endpoint (Chat Completions or Responses).  
  - Handles base64 data and file IDs.  
  - For `file` type blocks, ensures required filename metadata or uses a placeholder with warning.  
  - Validates support depending on API type (e.g., file URLs unsupported in Chat Completions).  
  [libs/core/langchain_core/messages/block_translators/openai.py:58-153]()

### Data Flow Diagram

```mermaid
graph TD
    InputBlock["ContentBlock (image/file/audio)"] --> CheckType{Block Type?}
    CheckType -- "image" --> ImgConv["convert_to_openai_image_block()"]
    CheckType -- "file" --> FileConv["Process base64/file_id/URL"]
    CheckType -- "audio" --> AudioConv["Format input_audio"]
    ImgConv --> ReturnBlock["OpenAI API Payload Dict"]
    FileConv --> ReturnBlock
    AudioConv --> ReturnBlock
```

Sources: `libs/core/langchain_core/messages/block_translators/openai.py:22-153`().

---

## 3. Anthropic and Bedrock Translators

### Anthropic Translator

Anthropic's model responses contain extended content types such as:

- `tool_use` blocks representing tool calls
- `thinking` blocks for reasoning/thinking processes
- `server_tool_use` and `server_tool_result` for server-initiated tool actions and results
- Rich search and document citations

These are normalized through conversion routines such as `_convert_to_v1_from_anthropic_input()`, which attempt to extract standard LangChain v1 content blocks from Anthropic's native block formats, preserving unknown keys in `extras` fields. For example, document content with base64 data or URLs are converted to standard `file` or `image` blocks with metadata preserved.

Sources: `libs/core/langchain_core/messages/block_translators/anthropic.py:33-163`(), `libs/partners/anthropic/langchain_anthropic/_compat.py:9-183`().

### Bedrock Converse Translator

Amazon Bedrock Converse API returns content with unique nested structures:

- Document blocks with possible PDF embedded bytes or plain-text
- Image blocks supporting base64 or URL sources
- Text blocks and citations

The `_convert_to_v1_from_converse_input()` function unwraps these provider-native blocks and translates them to LangChain v1 blocks, including:

- `FileContentBlock` with base64-encoded pdf bytes or URLs
- `PlainTextContentBlock` for text documents
- `ImageContentBlock` with base64 data or URL
- Calls `_populate_extras()` to retain unknown additional metadata under `extras`

Citations are normalized in `_convert_citation_to_v1()`, concatenating source content text and extracting titles.

Sources: `libs/core/langchain_core/messages/block_translators/bedrock_converse.py:15-150`(), `libs/core/langchain_core/messages/block_translators/anthropic.py:33-163`().

---

## 4. Google GenAI and Groq Translators

### Google GenAI Grounding Translator

Google GenAI provides grounding metadata including:

- Web search query strings
- Grounding chunks representing sources (web URLs, map places)
- Grounding supports mapping segments of text to grounding chunk references and confidence scores

The function `translate_grounding_metadata_to_citations(grounding_metadata)` parses these nested structures and converts them to LangChain's `Citation` content blocks. Each citation includes:

- URL and title from chunk web or map info
- Character-based indices of the cited segment
- The original cited text segment
- An `extras` dictionary with Google AI-specific metadata like web search queries, grounding chunk index, confidence scores, and map place IDs

This translation enables consistent use of Google GenAI grounding within LangChain's annotation and citation model.

### Data Flow Diagram for Google GenAI Grounding Translation

```mermaid
graph TD
    Metadata["Grounding Metadata Dict"] --> ExtractChunks["Extract grounding_chunks & grounding_supports"]
    ExtractChunks --> LoopSupports["Iterate over grounding_supports"]
    LoopSupports --> ExtractIndices["Get grounding_chunk_indices"]
    ExtractIndices --> CreateCitation["Call create_citation() with url, title, indices"]
    CreateCitation --> ReturnList["Return list of Citation ContentBlocks"]
```

Sources: `libs/core/langchain_core/messages/block_translators/google_genai.py:25-119`(), `libs/core/tests/unit_tests/messages/block_translators/test_google_genai.py:1-134`().

### Groq Translator

Groq messages include specialized reasoning blocks and server tool executions, such as:

- `executed_tools` array containing tool call and tool result payloads, including web search and Python interpreter tools
- Custom `reasoning` content blocks

The `_convert_to_v1_from_groq()` function converts these extras and message content into LangChain v1 blocks representing `server_tool_call` and `server_tool_result` content, working with tool input/output data and metadata.

Sources: `libs/core/langchain_core/messages/block_translators/groq.py:51-118`().

---

# Summary

The block translators decouple vendor-specific message formats from the application-facing LangChain v1 content block schema, thereby standardizing:

- Text and multi-modal content representation
- Tool calls and streaming chunks
- Reasoning and thinking content types
- Citation and grounding metadata

These modules provide a clean, extensible interface to integrate new providers or adapt to evolving LLM model APIs without disrupting core downstream logic.

---

# Additional Technical Notes

- Conversion helpers often implement a two-step process: unwrapping non-standard blocks carrying native data, then mapping recognized native keys to standard LangChain block fields.
- Unknown or unhandled keys are preserved in an `extras` dictionary within the LangChain block to not discard metadata.
- Base64 binary data conversions ensure consistent MIME type and encoding representation between native and standard blocks.
- Tool calls and invalid tool call conversions handle provider idiosyncrasies in payload structure and error reporting.
- Annotations/citations across providers are normalized but retain provider-specific metadata fields inside `extras` for advanced use cases.

---

# References

| Provider | Translator Module | Notes |
| -------- | ----------------- | ----- |
| OpenAI | `libs/core/langchain_core/messages/block_translators/openai.py` | Image/file/audio block formatting for chat completions and responses APIs |
| Anthropic | `libs/core/langchain_core/messages/block_translators/anthropic.py` | Tool use, reasoning, structured output, and annotation translation |
| Bedrock (Amazon) | `libs/core/langchain_core/messages/block_translators/bedrock_converse.py` | Converse API message normalization, support for PDF bytes and multi-format docs |
| Google GenAI | `libs/core/langchain_core/messages/block_translators/google_genai.py` | Grounding metadata to citations and multimodal content blocks |
| Groq | `libs/core/langchain_core/messages/block_translators/groq.py` | Reasoning blocks, executed_tools parsing with server tool calls/results |

---

# Mermaid Bridges: Associate Providers with Core Code Entities

### Bridge 1: Provider Names → Block Translator Modules

```mermaid
graph LR
    OpenAI["OpenAI"] --> OpenAIModule["openai.py"]
    Anthropic["Anthropic"] --> AnthropicModule["anthropic.py"]
    GoogleGenAI["Google GenAI"] --> GoogleModule["google_genai.py"]
    Bedrock["Amazon Bedrock Converse"] --> BedrockModule["bedrock_converse.py"]
    Groq["Groq AI"] --> GroqModule["groq.py"]
```

### Bridge 2: Provider Names → Typical Message Format Types

```mermaid
graph LR
    OpenAI["OpenAI"] --> OC["OpenAI Chat Completion messages"]
    Anthropic["Anthropic"] --> AM["Anthropic native messages"]
    GoogleGenAI["Google GenAI"] --> GM["GenAI grounding and multi-format content"]
    Bedrock["Bedrock"] --> BM["Bedrock Converse documents & images"]
    Groq["Groq"] --> GMQ["Groq executed_tools and reasoning blocks"]
```

These bridges enable developers to quickly locate relevant code for provider-specific content translation and understand common message formats encountered.

---

Sources:
- `libs/core/langchain_core/messages/block_translators/openai.py:1-153`()
- `libs/core/langchain_core/messages/block_translators/anthropic.py:33-163`()
- `libs/core/langchain_core/messages/block_translators/google_genai.py:25-181`()
- `libs/core/langchain_core/messages/block_translators/bedrock_converse.py:33-125`()
- `libs/core/langchain_core/messages/block_translators/groq.py:51-118`()
- `libs/core/tests/unit_tests/messages/block_translators/test_google_genai.py:1-134`()
- `libs/partners/anthropic/langchain_anthropic/_compat.py:9-183`()

---

# Page: Language Model Base Classes

# Language Model Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/language_models/_compat_bridge.py](libs/core/langchain_core/language_models/_compat_bridge.py)
- [libs/core/langchain_core/language_models/_utils.py](libs/core/langchain_core/language_models/_utils.py)
- [libs/core/langchain_core/language_models/base.py](libs/core/langchain_core/language_models/base.py)
- [libs/core/langchain_core/language_models/chat_model_stream.py](libs/core/langchain_core/language_models/chat_model_stream.py)
- [libs/core/langchain_core/language_models/chat_models.py](libs/core/langchain_core/language_models/chat_models.py)
- [libs/core/langchain_core/language_models/fake_chat_models.py](libs/core/langchain_core/language_models/fake_chat_models.py)
- [libs/core/langchain_core/language_models/llms.py](libs/core/langchain_core/language_models/llms.py)
- [libs/core/tests/unit_tests/fake/test_fake_chat_model.py](libs/core/tests/unit_tests/fake/test_fake_chat_model.py)
- [libs/core/tests/unit_tests/language_models/chat_models/test_base.py](libs/core/tests/unit_tests/language_models/chat_models/test_base.py)
- [libs/core/tests/unit_tests/language_models/chat_models/test_cache.py](libs/core/tests/unit_tests/language_models/chat_models/test_cache.py)
- [libs/core/tests/unit_tests/language_models/llms/test_base.py](libs/core/tests/unit_tests/language_models/llms/test_base.py)
- [libs/core/tests/unit_tests/language_models/llms/test_cache.py](libs/core/tests/unit_tests/language_models/llms/test_cache.py)
- [libs/core/tests/unit_tests/language_models/test_chat_model_stream.py](libs/core/tests/unit_tests/language_models/test_chat_model_stream.py)
- [libs/core/tests/unit_tests/language_models/test_chat_model_streamer.py](libs/core/tests/unit_tests/language_models/test_chat_model_streamer.py)
- [libs/core/tests/unit_tests/language_models/test_chat_model_v3_stream.py](libs/core/tests/unit_tests/language_models/test_chat_model_v3_stream.py)
- [libs/core/tests/unit_tests/language_models/test_compat_bridge.py](libs/core/tests/unit_tests/language_models/test_compat_bridge.py)
- [libs/core/tests/unit_tests/language_models/test_v1_parity.py](libs/core/tests/unit_tests/language_models/test_v1_parity.py)
- [libs/langchain/tests/unit_tests/agents/test_agent.py](libs/langchain/tests/unit_tests/agents/test_agent.py)
- [libs/langchain/tests/unit_tests/llms/test_fake_chat_model.py](libs/langchain/tests/unit_tests/llms/test_fake_chat_model.py)
- [libs/langchain/tests/unit_tests/stubs.py](libs/langchain/tests/unit_tests/stubs.py)
- [libs/standard-tests/langchain_tests/utils/stream_lifecycle.py](libs/standard-tests/langchain_tests/utils/stream_lifecycle.py)
- [libs/standard-tests/tests/unit_tests/test_stream_lifecycle.py](libs/standard-tests/tests/unit_tests/test_stream_lifecycle.py)

</details>



## Purpose and Scope
This page documents the core architecture, execution lifecycle, caching mechanisms, streaming bridges, testing fakes, and model profile integrations for LangChain's language model base classes (`BaseLanguageModel`, `BaseChatModel`, and `BaseLLM`) defined in `langchain-core`.

Sources: [libs/core/langchain_core/language_models/base.py:181-188](), [libs/core/langchain_core/language_models/chat_models.py:1-100](), [libs/core/langchain_core/language_models/llms.py:1-60]()

---

## 1. Architectural Hierarchy: `BaseLanguageModel`, `BaseChatModel`, and `BaseLLM`

All language model integrations in LangChain derive from the abstract base class `BaseLanguageModel` which itself extends `RunnableSerializable` to offer serialization, batching, asynchronous support, and configuration propagation [libs/core/langchain_core/language_models/base.py:181-183]().

The hierarchy divides primarily into two specializations:

- **`BaseChatModel`**: Intended for conversational or chat-based models, it operates on structured message inputs (`Sequence[BaseMessage]`, `PromptValue`, or plain `str`) and produces `AIMessage` outputs encapsulated in `ChatResult` or `ChatGeneration` structures [libs/core/langchain_core/language_models/chat_models.py:1-100]().
- **`BaseLLM`**: Suited for older or simpler text-completion style LLMs, it operates on plain text prompts and returns raw text outputs via `LLMResult` and `Generation` objects [libs/core/langchain_core/language_models/llms.py:1-60]().

### Bridge Diagram: Code Entities and Conceptual Spaces for Chat Models
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Conv["Conversational Input Messages"]
        NL_Resp["Structured AIMessage Output"]
        NL_Conv --> Invoke["BaseChatModel.invoke"]
        Invoke --> NL_Resp
    end

    subgraph "Code_Entity_Space"
        BaseLM["BaseLanguageModel"]
        RunnableSerial["RunnableSerializable"]
        BaseChatModel["BaseChatModel"]
        InternalGen["_generate / _agenerate"]
        Streaming["_stream / _astream"]

        BaseLM --> RunnableSerial
        RunnableSerial --> BaseChatModel
        BaseChatModel --> InternalGen
        BaseChatModel --> Streaming
    end

    NL_Conv -.-> BaseChatModel
    NL_Resp -.-> InternalGen
```
Sources: [libs/core/langchain_core/language_models/base.py:181-188](), [libs/core/langchain_core/language_models/chat_models.py:1-100]()

---

## 2. Invocation and Streaming Lifecycle

### Synchronous and Asynchronous Invocation Flow for `BaseChatModel`

Upon calling `.invoke()` (sync) or `.ainvoke()` (async) on a `BaseChatModel`:

1. **Input Normalization**: Input is normalized and coerced into a consistent message representation using internal utilities such as `_normalize_messages` [libs/core/langchain_core/language_models/chat_models.py:35-44]().
2. **Callback Manager Setup**: A `CallbackManager` or async counterpart is prepared to handle run lifecycle events [libs/core/langchain_core/language_models/chat_models.py:21-27]().
3. **Cache Lookup**: The model attempts to locate cached generation results keyed by prompt and model parameters [libs/core/langchain_core/language_models/llms.py:135-192]().
4. **Core Execution**: On cache miss, the concrete class's `_generate()` or `_agenerate()` method performs the actual call, returning a `ChatResult` [libs/core/langchain_core/language_models/chat_models.py:72-79]().

Sources: [libs/core/langchain_core/language_models/chat_models.py:21-79](), [libs/core/langchain_core/language_models/llms.py:135-192]()

### Streaming Data Flow and Protocol Events

To handle streaming outputs in a standardized manner, low-level incremental `AIMessageChunk` sequences are converted into structured event streams defined by the LangChain Protocol using the compat bridge functions in `_compat_bridge.py` [libs/core/langchain_core/language_models/_compat_bridge.py:1-32](). The streaming process involves:

- Consuming raw provider SSE or token chunk streams [libs/core/langchain_core/language_models/_compat_bridge.py:17-24]().
- Emitting lifecycle events for message start, content block start, content block deltas, content block finish, and message finish [libs/core/langchain_core/language_models/_compat_bridge.py:17-24]().

The classes `ChatModelStream` and `AsyncChatModelStream` wrap these streams and emit events for subscribers or callback handlers [libs/core/langchain_core/language_models/chat_model_stream.py:1-50](), [libs/core/langchain_core/language_models/chat_models.py:45-48]().

### Bridge Diagram: Streaming Lifecycle Integration
```mermaid
graph TD
    subgraph "Provider_Streaming_Natural_Language_Space"
        SSE["Raw SSE Token Stream"] --> TokenChunks["Token Chunks"]
        TokenChunks --> ContentBlocks["Unified Content Block Stream"]
    end

    subgraph "Internal_Streaming_Pipeline_Code_Entity_Space"
        AIChunk["AIMessageChunk Objects"]
        AIChunk --> CompatBridge["chunks_to_events / achunks_to_events"]
        CompatBridge --> ChatStream["ChatModelStream / AsyncChatModelStream"]
        ChatStream --> CallbackHandler["_V2StreamingCallbackHandler"]
    end

    SSE -.-> AIChunk
    ContentBlocks -.-> ChatStream
```
Sources: [libs/core/langchain_core/language_models/_compat_bridge.py:1-32](), [libs/core/langchain_core/language_models/chat_model_stream.py:1-50](), [libs/core/langchain_core/language_models/chat_models.py:45-48]()

---

## 3. Caching Subsystem

Caching in `BaseLanguageModel` and its subclasses is controlled through the `cache` parameter:

- If `cache=True`, the global cache set by `set_llm_cache()` is used [libs/core/langchain_core/language_models/llms.py:135-156]().  
- If `cache=False`, no caching is performed [libs/core/langchain_core/language_models/llms.py:151-152]().
- If `cache=None`, uses global cache if configured else no caching [libs/core/langchain_core/language_models/llms.py:140-141]().
- If a `BaseCache` instance, uses that specific cache instance [libs/core/langchain_core/language_models/llms.py:138-139]().

| Cache Configuration Value | Target Cache Store | On Cache Miss Behavior |
|--------------------------|--------------------|------------------------|
| `True`                   | Global LLM Cache   | Compute generation, store result in global cache |
| `False`                  | None               | Compute generation, do not store cache result |
| `BaseCache` instance     | Custom Cache       | Compute generation, store result in custom cache |

Sources: [libs/core/langchain_core/language_models/base.py:190-199](), [libs/core/langchain_core/language_models/llms.py:135-156](), [libs/core/tests/unit_tests/language_models/chat_models/test_cache.py:1-50]()

---

## 4. Fakes and Testing Utilities

LangChain core provides fake model implementations for testing pipelines without actual API calls:

- **`FakeListChatModel`**: Implements a cyclical response chat model returning pre-defined strings [libs/core/langchain_core/language_models/fake_chat_models.py:59-122]().
- **`FakeMessagesListChatModel`**: Cycles through a list of pre-built `BaseMessage` objects [libs/core/langchain_core/language_models/fake_chat_models.py:21-47]().
- **`GenericFakeChatModel`**: Returns an infinite cycle of `AIMessage` objects [libs/core/tests/unit_tests/fake/test_fake_chat_model.py:1-50]().
- **`FakeListLLM`**: Equivalent for legacy text-only LLMs [libs/core/tests/unit_tests/language_models/llms/test_base.py:28-35]().

Sources: [libs/core/langchain_core/language_models/fake_chat_models.py:1-210](), [libs/core/tests/unit_tests/language_models/llms/test_base.py:1-50]()

---

## 5. Model Profiles

Model wrappers optionally attach a `ModelProfile` to represent capabilities, default parameter ranges, token limits, and features like function calling [libs/core/langchain_core/language_models/chat_models.py:49-52](). These profiles allow tools and agents to dynamically adapt to model specifics.

Sources: [libs/core/langchain_core/language_models/chat_models.py:49-53]()

---

## 6. Summary Diagrams

### Chat Model Call Lifecycle
```mermaid
graph TD
    NL["Natural Language Input User Messages"] --> Invoke["BaseChatModel.invoke / ainvoke"]
    Invoke --> Normalize["_normalize_messages"]
    Normalize --> Call["_generate / _agenerate"]
    Call --> Result["ChatResult / ChatGeneration"]
    Result --> Output["Structured AIMessage Output"]
    Invoke -->|Uses| Cache["Cache Lookup and Storage"]
    Invoke -->|Uses| Callbacks["CallbackManager"]
    Callbacks --> Tracing["LangSmith Tracing"]
```
Sources: [libs/core/langchain_core/language_models/chat_models.py:1-100]()

### Cache Resolution and Usage
```mermaid
graph TD
    User["User calls BaseLanguageModel.invoke"] --> ResolveCache["_resolve_cache"]
    ResolveCache -->|Global Cache| GlobalCache["Global LLM Cache"]
    ResolveCache -->|Local Cache| LocalCache["Instance Cache"]
    ResolveCache -->|No Cache| NoneCache["Caching Disabled"]
    Invoke["_generate / _call"] --> CacheStore["Cache Store"]
    CacheStore -->|Hit| ReturnCached["Return Cached Results"]
    CacheStore -->|Miss| CallAPI["Call Underlying Provider"]
    CallAPI --> CacheStore
```
Sources: [libs/core/langchain_core/language_models/base.py:181-199](), [libs/core/langchain_core/language_models/llms.py:135-156]()

---

# Page: Tools and Function Calling

# Tools and Function Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/tools/base.py](libs/core/langchain_core/tools/base.py)
- [libs/core/langchain_core/tools/convert.py](libs/core/langchain_core/tools/convert.py)
- [libs/core/langchain_core/tools/simple.py](libs/core/langchain_core/tools/simple.py)
- [libs/core/langchain_core/tools/structured.py](libs/core/langchain_core/tools/structured.py)
- [libs/core/langchain_core/utils/function_calling.py](libs/core/langchain_core/utils/function_calling.py)
- [libs/core/langchain_core/utils/pydantic.py](libs/core/langchain_core/utils/pydantic.py)
- [libs/core/tests/unit_tests/pydantic_utils.py](libs/core/tests/unit_tests/pydantic_utils.py)
- [libs/core/tests/unit_tests/test_tools.py](libs/core/tests/unit_tests/test_tools.py)
- [libs/core/tests/unit_tests/utils/test_function_calling.py](libs/core/tests/unit_tests/utils/test_function_calling.py)
- [libs/core/tests/unit_tests/utils/test_pydantic.py](libs/core/tests/unit_tests/utils/test_pydantic.py)

</details>



### Purpose and Scope
This page covers the architecture, implementation, and utilities for defining, executing, and serializing tools within `langchain-core`. It details the `BaseTool` [libs/core/langchain_core/tools/base.py:1-219](), `StructuredTool` [libs/core/langchain_core/tools/structured.py:1-190](), and `Tool` [libs/core/langchain_core/tools/simple.py:1-198]() classes, the `@tool` decorator [libs/core/langchain_core/tools/convert.py:77-171]() for automatic schema inference from Python functions and docstrings, argument schema validation via Pydantic, runtime injected arguments (such as `RunnableConfig`), and conversion utilities like `convert_to_openai_function` and `convert_to_openai_tool` [libs/core/langchain_core/utils/function_calling.py:1-212]() for LLM interoperability.

Sources: `libs/core/langchain_core/tools/base.py`, `libs/core/langchain_core/tools/structured.py`, `libs/core/langchain_core/tools/simple.py`, `libs/core/langchain_core/tools/convert.py`, `libs/core/langchain_core/utils/function_calling.py` []()

---

### 1. BaseTool, StructuredTool, and Simple Tool Architecture

All tools in LangChain inherit from `BaseTool` [libs/core/langchain_core/tools/base.py](), which subclasses `RunnableSerializable` from LCEL (LangChain Expression Language). This allows tools to be invoked directly via `invoke` or `ainvoke`, composed into chains, and passed as runnables to language models.

- **`BaseTool`** (`libs/core/langchain_core/tools/base.py`) provides the abstract interface for tools, defining attributes like `name`, `description`, `args_schema`, and `return_direct`, alongside abstract invocation methods `_run` and `_arun`.
- **`StructuredTool`** (`libs/core/langchain_core/tools/structured.py`) is a concrete subclass of `BaseTool` designed for multi-argument or structured inputs conforming to Pydantic models or `dict` schemas (`args_schema`). It wraps synchronous (`func`) and asynchronous (`coroutine`) callables.
- **`Tool`** (`libs/core/langchain_core/tools/simple.py`) is a simpler subclass specialized for single-input or direct function/coroutine wrapping.

Title: "Tool Class Hierarchy"
```mermaid
graph TD
    RunnableSerializable["RunnableSerializable"] --> BaseTool["BaseTool"]
    BaseTool --> StructuredTool["StructuredTool"]
    BaseTool --> SimpleTool["Tool"]
    StructuredTool --> FuncCall["func / coroutine"]
    SimpleTool --> SingleInput["_to_args_and_kwargs"]

    subgraph "NaturalLanguageSpace"
        NL_Req["ModelToolCallRequest"]
    end

    subgraph "CodeEntitySpace"
        NL_Req -->|invoke| StructuredTool
        StructuredTool -->|"_run() / _arun()"| FuncCall
    end
```
Sources: `libs/core/langchain_core/tools/base.py`, `libs/core/langchain_core/tools/structured.py`, `libs/core/langchain_core/tools/simple.py` []()

---

### 2. The `@tool` Decorator and Schema Inference

The `tool` decorator [libs/core/langchain_core/tools/convert.py:77-171]() facilitates converting plain Python functions or `Runnable` instances into LangChain tools (`StructuredTool` or `Tool`). 

Key behaviors:
- **Automatic Schema Inference:** Unless `infer_schema=False`, the decorator inspects parameter signatures and type hints to generate an `args_schema` Pydantic model [libs/core/langchain_core/tools/convert.py:77-171]().
- **Docstring Parsing:** When `parse_docstring=True`, Google-style docstrings are parsed via `_parse_python_function_docstring` [libs/core/langchain_core/tools/base.py:126-150]() to extract function descriptions and parameter documentation.
- **Response Formatting:** Controls `response_format` (`"content"` vs `"content_and_artifact"`).

Title: "Decorator Schema Generation Flow"
```mermaid
graph TD
    PythonFn["CallableFunction"] -->|"tool()"| StructTool["StructuredTool"]
    StructTool -->|"args_schema"| PydanticModel["Pydantic BaseModel Schema"]

    subgraph "NaturalLanguageSpace"
        PythonFn["NaturalLanguageFunctionWrapper"]
    end

    subgraph "CodeEntitySpace"
        StructTool["StructuredTool"]
        PydanticModel["BaseModel"]
    end
```
Sources: `libs/core/langchain_core/tools/convert.py`, `libs/core/langchain_core/tools/base.py` []()

---

### 3. Argument Schemas and Runtime Injected Arguments

Tools frequently require access to execution-time context (such as tracing info, callbacks, or runtime configs) that should not be exposed to the language model.

- **Reserved Argument Names:** `FILTERED_ARGS` [libs/core/langchain_core/tools/base.py:74]() lists reserved names like `"run_manager"` and `"callbacks"`. Additionally, arguments named `config` are shadowed by injected `RunnableConfig` instances during execution.
- **Injection Mechanism:** Structured and simple tools inspect function signatures (`_get_runnable_config_param`) to inject `RunnableConfig` and child callback managers automatically at runtime [libs/core/langchain_core/tools/structured.py:147-152](), [libs/core/langchain_core/tools/simple.py:117-122]().

Sources: `libs/core/langchain_core/tools/base.py`, `libs/core/langchain_core/tools/structured.py`, `libs/core/langchain_core/tools/simple.py`, `libs/core/tests/unit_tests/test_tools.py` []()

---

### 4. Function Calling and OpenAI Conversion Utilities

To enable compatibility with LLM provider APIs, LangChain provides helper utilities to serialize schemas and tools into OpenAI-compatible structures.

- **`convert_to_openai_function`** [libs/core/langchain_core/utils/function_calling.py:121-154]() translates a Pydantic model or TypedDict into a `FunctionDescription` containing `name`, `description`, and `parameters` (JSON Schema).
- **`convert_to_openai_tool`** wraps function descriptions into OpenAI tool envelopes (`type: "function"`).
- **Schema Sanitization:** `_rm_titles` [libs/core/langchain_core/utils/function_calling.py:87-118]() strips redundant `"title"` keys from JSON schemas to reduce token overhead.

Title: "OpenAI Function Conversion Pipeline"
```mermaid
graph TD
    ToolObj["BaseTool / StructuredTool"] --> SchemaObj["Pydantic ArgsSchema"]
    SchemaObj --> ConvFn["convert_to_openai_function"]
    ConvFn --> ToolEnc["convert_to_openai_tool"]
    ToolEnc --> APIEndpoint["OpenAI Function Call API"]

    subgraph "NaturalLanguageSpace"
        APIEndpoint["LLMToolExecutionAPI"]
    end

    subgraph "CodeEntitySpace"
        ToolObj["BaseTool"]
        SchemaObj["BaseModel"]
        ConvFn["convert_to_openai_function"]
        ToolEnc["convert_to_openai_tool"]
    end
```
Sources: `libs/core/langchain_core/utils/function_calling.py`, `libs/core/langchain_core/tools/base.py` []()

---

# Page: Prompts and Example Selectors

# Prompts and Example Selectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/example_selectors/base.py](libs/core/langchain_core/example_selectors/base.py)
- [libs/core/langchain_core/example_selectors/length_based.py](libs/core/langchain_core/example_selectors/length_based.py)
- [libs/core/langchain_core/example_selectors/semantic_similarity.py](libs/core/langchain_core/example_selectors/semantic_similarity.py)
- [libs/core/langchain_core/prompts/base.py](libs/core/langchain_core/prompts/base.py)
- [libs/core/langchain_core/prompts/chat.py](libs/core/langchain_core/prompts/chat.py)
- [libs/core/langchain_core/prompts/few_shot.py](libs/core/langchain_core/prompts/few_shot.py)
- [libs/core/langchain_core/prompts/few_shot_with_templates.py](libs/core/langchain_core/prompts/few_shot_with_templates.py)
- [libs/core/langchain_core/prompts/image.py](libs/core/langchain_core/prompts/image.py)
- [libs/core/langchain_core/prompts/loading.py](libs/core/langchain_core/prompts/loading.py)
- [libs/core/langchain_core/prompts/prompt.py](libs/core/langchain_core/prompts/prompt.py)
- [libs/core/langchain_core/prompts/string.py](libs/core/langchain_core/prompts/string.py)
- [libs/core/langchain_core/utils/image.py](libs/core/langchain_core/utils/image.py)
- [libs/core/langchain_core/utils/mustache.py](libs/core/langchain_core/utils/mustache.py)
- [libs/core/tests/unit_tests/example_selectors/test_base.py](libs/core/tests/unit_tests/example_selectors/test_base.py)
- [libs/core/tests/unit_tests/example_selectors/test_similarity.py](libs/core/tests/unit_tests/example_selectors/test_similarity.py)
- [libs/core/tests/unit_tests/prompts/test_chat.py](libs/core/tests/unit_tests/prompts/test_chat.py)
- [libs/core/tests/unit_tests/prompts/test_few_shot.py](libs/core/tests/unit_tests/prompts/test_few_shot.py)
- [libs/core/tests/unit_tests/prompts/test_loading.py](libs/core/tests/unit_tests/prompts/test_loading.py)
- [libs/core/tests/unit_tests/prompts/test_prompt.py](libs/core/tests/unit_tests/prompts/test_prompt.py)
- [libs/core/tests/unit_tests/prompts/test_string.py](libs/core/tests/unit_tests/prompts/test_string.py)

</details>



This page covers in detail the implementation, architecture, and data flow of prompt templates and example selectors in `langchain-core`. It covers the base prompt abstraction, string prompt formatting (f-string, mustache, jinja2), chat prompt templates with message role support, few-shot prompt composition and example selectors, and multimodal prompts for images and dicts.

---

## 1. Base Prompt Abstraction and Runnable Integration (`BasePromptTemplate`)

All prompt templates in LangChain derive from the abstract base class `BasePromptTemplate`, which itself inherits from `RunnableSerializable[dict[str, Any], PromptValue]`. This tight integration with LangChain's Runnable interface allows prompts to be invoked programmatically with validation, caching, streaming, and composability using LCEL pipelines.

Key fields and behaviors:

- **`input_variables: list[str]`** — Names of variables required to format the prompt template. These are validated for correctness and uniqueness [libs/core/langchain_core/prompts/base.py:43-46]().

- **`optional_variables: list[str]`** — Optional input variable names, often related to placeholders or message containers which do not require user input [libs/core/langchain_core/prompts/base.py:48-53]().

- **`partial_variables: Mapping[str, Any]`** — Variables with fixed values baked into the prompt so users don't need to supply them on each call. These are combined with user-provided inputs during formatting [libs/core/langchain_core/prompts/base.py:67-72]().

- **`input_types: dict[str, Any]`** — Specifies data types for input variables to generate Pydantic schemas for validation. If omitted, variables default to strings [libs/core/langchain_core/prompts/base.py:55-59]().

- **Validation logic** ensures reserved variable names (`"stop"`) are not used and that input and partial variables do not overlap, maintaining runtime correctness and avoiding conflicts [libs/core/langchain_core/prompts/base.py:80-106]().

`BasePromptTemplate` defines:

- `get_input_schema(config)` — Dynamically builds Pydantic input schemas from variables and types, enabling tight validation during prompt invocation [libs/core/langchain_core/prompts/base.py:140-160]().

- `format_prompt(**kwargs)` — Abstract method in base, implemented by subclasses to produce formatted prompt output.

- Integration with Runnable (LCEL) guarantees that prompt templates can participate in LangChain's execution framework, including streaming and batching.

### Diagram: Base Prompt Abstraction in Natural Language and Code

```mermaid
graph TD
    NLP[""Natural Language Concept""] --> Code[""Code Entity Space""]

    NLP --> BPT[""BasePromptTemplate libs/core/langchain_core/prompts/base.py""]
    NLP --> Fields[""input_variables, partial_variables, output_parser""]
    NLP --> Runnable[""RunnableSerializable dict[str, Any], PromptValue""]

    BPT --> Fields
    BPT --> Runnable

    Fields --> Schema[""get_input_schema() : Pydantic model""]
    BPT --> Format[""format_prompt() — format prompt output""]
```
Sources: [libs/core/langchain_core/prompts/base.py:38-160]()

---

## 2. String-Based Prompt Templates and Formatting Engines (`PromptTemplate`)

`PromptTemplate` is the primary class for string-based text prompts, extending `StringPromptTemplate` with support for multiple template engines and input validation. It supports these template formats:

- **`f-string`** (default): Uses Python's built-in f-string formatting semantics, implemented using a safe custom formatter over `string.Formatter`. Supports standard `{var}` substitution syntax [libs/core/langchain_core/prompts/string.py:7-16]().

- **`mustache`**: A logic-less templating engine implemented via the `mustache` package (adapted from Chevron). Supports nested variables, sections, inverted sections, and skips HTML escaping [libs/core/langchain_core/utils/mustache.py:1-244]().

- **`jinja2`**: Supports the popular Jinja2 engine, but with critical security warnings. LangChain enforces rendering with Jinja2's `SandboxedEnvironment` which restricts access to dunder attributes but does not guarantee complete sandboxing. Users are cautioned never to use untrusted Jinja templates [libs/core/langchain_core/prompts/string.py:33-72]().

The `PromptTemplate` class performs:

- **Input Variables Extraction**: Automatically extracts template variables based on the chosen formatter. For example, it supports nested keys like `obj.foo` for mustache and jinja2 [libs/core/langchain_core/prompts/prompt.py:116-124]().

- **Template Validation**: Optionally validates the template against the input variables to detect missing or extra placeholders. Mustache templates do not support validation due to their dynamic nature [libs/core/langchain_core/prompts/prompt.py:86-115]().

- **Template Combination**: Supports the `+` operator for combining two prompt templates with the same format, merging input variables and concatenating templates into a single prompt. This gives a convenient way to build larger prompt bodies dynamically [libs/core/langchain_core/prompts/prompt.py:142-184]().

### Diagram: String Prompt Formatting Engines & Control Flow

```mermaid
flowchart TD
    UI[""User Input""] --> PT[""PromptTemplate.format(**kwargs)""]
    PT --> SelectFmt{"Choose Formatter"}
    SelectFmt -->|f-string| FStringFmt[""F-string Formatter string.Formatter""]
    SelectFmt -->|mustache| MustacheFmt[""Mustache Formatter Chevron Adaptation""]
    SelectFmt -->|jinja2| JinjaFmt[""Jinja2 SandboxedEnvironment Formatter""]
    FStringFmt --> Out[""Formatted String Output""]
    MustacheFmt --> Out
    JinjaFmt --> Out
```
Sources: [libs/core/langchain_core/prompts/prompt.py:24-193](), [libs/core/langchain_core/prompts/string.py:30-123](), [libs/core/langchain_core/utils/mustache.py:1-244]()

---

## 3. Chat Prompts: Multi-Message Prompt Construction (`ChatPromptTemplate` and `MessagesPlaceholder`)

LangChain provides advanced chat prompt templating with message-level granularity, supporting multiple message roles and integration of dynamic message history or context.

- **`ChatPromptTemplate`** — Composes a sequence of message prompt templates (subclasses of `BaseMessagePromptTemplate`) representing individual turns or message roles in a chat conversation. Roles include System, Human, AI, and general Chat messages. The final result is a `ChatPromptValue` which encapsulates a list of fully formatted message objects [libs/core/langchain_core/prompts/chat.py:25-42]().

- **`MessagesPlaceholder`** — A special message prompt template allowing the prompt to receive a variable bound to a list of pre-existing messages (such as chat history). It supports features like:

  - `variable_name` — The key in the input dict that holds the message list.

  - `optional` — Whether this input is required or can be omitted (returning empty list).

  - `n_messages` — To limit the count of messages inserted (e.g., keep only the last N messages).

  It converts each tuple (role, content) or `BaseMessage` objects into corresponding message objects like `SystemMessage` or `HumanMessage` [libs/core/langchain_core/prompts/chat.py:53-191]().

### Chat Prompt Processing Flow

When a `ChatPromptTemplate` is invoked:

1. The user provides input variables, potentially including a message list under a MessagesPlaceholder key (e.g., `history`).

2. Each constituent `BaseMessagePromptTemplate` in the `messages` list formats its part of the prompt:

   - Static messages (like system messages) format their templates.

   - `MessagesPlaceholder` extracts and converts the provided message list.

3. The messages are concatenated preserving order to build a `ChatPromptValue`.

4. The `ChatPromptValue` can be converted to a list of fully realized `BaseMessage` objects for sending to chat models.

### Diagram: Chat Prompt and MessagesPlaceholder Integration

```mermaid
sequenceDiagram
    participant User as ""User Invocation""
    participant ChatPrompt as ""ChatPromptTemplate""
    participant MsgTemplate as ""BaseMessagePromptTemplate""
    participant MsgPlaceholder as ""MessagesPlaceholder""
    participant ChatOutput as ""ChatPromptValue""

    User->>ChatPrompt: invoke question, history
    ChatPrompt->>MsgTemplate: format system/human/ai templates
    ChatPrompt->>MsgPlaceholder: format_messages history
    MsgPlaceholder-->>ChatPrompt: List[BaseMessage]
    ChatPrompt->>ChatOutput: aggregate messages into ChatPromptValue
    ChatOutput-->>User: Return formatted chat prompt
```
Sources: [libs/core/langchain_core/prompts/chat.py:53-191]()

---

## 4. Few-Shot Prompt Templates and Dynamic Example Selectors (`FewShotPromptTemplate`)

Few-shot prompting involves prefixing a prompt with examples to illustrate the task to the language model.

### Core Few-Shot Architecture

Few-shot prompt templates extend a mixin `_FewShotPromptTemplateMixin`, combining the ability to handle either a fixed list of `examples` or leverage an `example_selector` to dynamically select examples at formatting time [libs/core/langchain_core/prompts/few_shot.py:34-81]().

- **`examples: list[dict[str, Any]]`** — Static list of example input-output pairs or structured data.

- **`example_selector: BaseExampleSelector`** — Abstract selector interface that filters or ranks examples per input context, e.g., via semantic similarity or length constraints.

The main class `FewShotPromptTemplate` defines:

- `example_prompt: PromptTemplate` — Template applied to each example to render it into the prompt string.

- `prefix: str` and `suffix: str` — Strings placed before and after the examples.

- `example_separator: str` — Separator string to join examples.

### Formatting Flow

During formatting:

1. Input variables are merged with partials.

2. The example list is retrieved either statically or via selector.

3. Each example dict is formatted using `example_prompt`.

4. The prefix, formatted examples (joined by separator), and suffix are concatenated.

5. The final combined prompt string is formatted with remaining variables.

### Dynamic Example Selection

`BaseExampleSelector` subclasses enable strategies like semantic similarity search, length filtering, or retrieval from vector stores to dynamically pick the best examples given input context [libs/core/langchain_core/example_selectors/semantic_similarity.py:31-185]().

### Diagram: Few-Shot Prompt with Example Selector Flow

```mermaid
flowchart TD
    UserInput[""User Input kwargs""] --> FewShot[""FewShotPromptTemplate.format()""]
    FewShot --> MergeVars[""Merge partial_variables + user input""]
    MergeVars --> GetExamples[""_get_examples()""]
    GetExamples -->|Static examples| StaticEx[""examples[]""]
    GetExamples -->|Dynamic| Selector[""example_selector.select_examples(input)""]

    StaticEx & Selector --> FormatExamples[""Format each example with example_prompt""]
    FormatExamples --> JoinEx[""Join examples with example_separator""]
    JoinEx --> BuildFinal[""Combine prefix + examples + suffix""]
    BuildFinal --> FinalFmt[""Format final combined string with variables""]
    FinalFmt --> Result[""Return formatted prompt string""]
```
Sources: [libs/core/langchain_core/prompts/few_shot.py:34-200](), [libs/core/langchain_core/prompts/few_shot_with_templates.py:19-188](), [libs/core/langchain_core/example_selectors/semantic_similarity.py:31-185]()

---

## 5. Multimodal and Structured Prompts (`ImagePromptTemplate` and `DictPromptTemplate`)

LangChain supports prompt templates beyond raw strings to accommodate multimodal and structured data such as images or dictionaries.

### Image Prompt Template

`ImagePromptTemplate` extends `BasePromptTemplate[ImageURL]` and generates prompts consisting of image URLs and optional detail flags for multimodal vision models [libs/core/langchain_core/prompts/image.py:17-177]().

Key implementation details:

- The `template` is a dictionary (e.g., `url`, `detail`) with string values formatted by one of the supported template engines [libs/core/langchain_core/prompts/image.py:32-39]().

- Input variables must not overlap with reserved keys: `"url"`, `"path"`, or `"detail"` [libs/core/langchain_core/prompts/image.py:51-58]().

- Filesystem paths (`path`) are no longer supported for security; only URLs are allowed [libs/core/langchain_core/prompts/image.py:135-140]().

The `format()` method applies formatting to each dictionary value independently, then validates the presence of a `url` (string), and assembles the final output dict [libs/core/langchain_core/prompts/image.py:126-153]().

### Dict Prompt Template

`DictPromptTemplate` provides similar behavior to `ImagePromptTemplate` but is generalized to arbitrary key-value pairs in dictionaries, formatting each independently and returning structured prompt values [libs/core/langchain_core/prompts/dict.py]().

### Diagram: Multimodal Prompt Template Flow

```mermaid
flowchart TD
    InputVars[""Input Variables""] --> TemplateDict[""template: dict[str, Any]""]
    TemplateDict --> FormatVals[""Format each dict value with template engine""]
    FormatVals --> Validate[""Validate reserved keys url, path""]
    Validate --> Assemble[""Assemble final dict prompt value""]
    Assemble --> Output[""Return ImageURL or DictPromptValue""]

    Output -.-> ChatModel[""Send prompt to multimodal model""]
```
Sources: [libs/core/langchain_core/prompts/image.py:1-177]()

---

# Summary Table of Prompt Types and Their Roles

| Prompt Template Type          | Base Class                    | Input Type                     | Output Type                 | Template Formats Supported  | Key Features                                  |
|------------------------------|-------------------------------|--------------------------------|-----------------------------|-----------------------------|----------------------------------------------|
| `PromptTemplate`              | `StringPromptTemplate`         | Dict of variables              | Formatted string             | f-string (default), mustache, jinja2* | General text prompt with flexible syntax    |
| `ChatPromptTemplate`          | `BasePromptTemplate`           | Dict incl. messages & variables | `ChatPromptValue` (list of messages) | Composed of message templates               | Multi-turn chat prompt with roles            |
| `FewShotPromptTemplate`       | `StringPromptTemplate` + mixin | Dict with examples             | Formatted string             | f-string, jinja2                           | Supports prepending examples dynamically    |
| `ImagePromptTemplate`         | `BasePromptTemplate`           | Dict variables                | Dict with URL + detail       | f-string, mustache, jinja2                  | Multi-modal image prompts with URL handling |
| `MessagesPlaceholder` (chat) | `BaseMessagePromptTemplate`    | Named variable list of messages | List of `BaseMessage`        | N/A                                         | Inject dynamic message history                |

_*Jinja2 usage discouraged for untrusted templates due to security risks._

Sources: [libs/core/langchain_core/prompts/base.py:38-160](), [libs/core/langchain_core/prompts/prompt.py:24-193](), [libs/core/langchain_core/prompts/chat.py:25-191](), [libs/core/langchain_core/prompts/few_shot.py:34-200](), [libs/core/langchain_core/prompts/image.py:17-177]()

---

# Detailed Mermaid Diagrams Mapping Natural Language Concepts to Code Entities

### Diagram 1: PromptTemplate and Formatting Engines

```mermaid
graph TD
    userInput[""User Input Variables""]
    promptTemplate[""PromptTemplate libs/core/langchain_core/prompts/prompt.py""]
    stringPromptTemplate[""StringPromptTemplate libs/core/langchain_core/prompts/string.py""]

    formatterFS[""F-string Formatter string.Formatter""]
    formatterMC[""Mustache Formatter libs/core/langchain_core/utils/mustache.py""]
    formatterJinja[""Jinja2 Formatter sandboxed""]

    userInput --> promptTemplate
    promptTemplate --> stringPromptTemplate
    stringPromptTemplate --> formatterFS
    stringPromptTemplate --> formatterMC
    stringPromptTemplate --> formatterJinja
```
Sources: [libs/core/langchain_core/prompts/prompt.py:24-193](), [libs/core/langchain_core/prompts/string.py:30-153](), [libs/core/langchain_core/utils/mustache.py:1-244]()

### Diagram 2: ChatPromptTemplate and Message Handling

```mermaid
graph TD
    userInput[""User Input kwargs including variables & messages""]
    chatPrompt[""ChatPromptTemplate libs/core/langchain_core/prompts/chat.py""]
    baseMsgTemplate[""BaseMessagePromptTemplate Instances""]
    messagesPlaceholder[""MessagesPlaceholder inject dynamic message list""]
    chatPromptValue[""ChatPromptValue final message list""]

    userInput --> chatPrompt
    chatPrompt --> baseMsgTemplate
    baseMsgTemplate --> chatPromptValue
    chatPrompt --> messagesPlaceholder
    messagesPlaceholder --> chatPromptValue
```
Sources: [libs/core/langchain_core/prompts/chat.py:25-191]()

---

# Conclusion

The `langchain-core` prompt subsystem provides a rich and extensible abstraction enabling:

- Typed, validated prompt inputs unified under runnable interfaces.

- Multiple templating engines tailored for flexibility and security (preferring f-string).

- Chat-specific prompts supporting dynamic multi-message sequences, message history injection.

- Few-shot prompt templates facilitating example-driven prompting both statically and dynamically via selectors.

- Multimodal prompt support for images and dicts, supporting evolving LLM modalities beyond text.

These building blocks integrate tightly with LangChain's larger architecture, facilitating prompt engineering, reuse, and robust execution in complex AI pipelines.

Sources: [libs/core/langchain_core/prompts/base.py:38-160](), [libs/core/langchain_core/prompts/prompt.py:24-193](), [libs/core/langchain_core/prompts/string.py:30-153](), [libs/core/langchain_core/utils/mustache.py:1-244](), [libs/core/langchain_core/prompts/chat.py:53-191](), [libs/core/langchain_core/prompts/few_shot.py:34-200](), [libs/core/langchain_core/prompts/few_shot_with_templates.py:19-188](), [libs/core/langchain_core/prompts/image.py:1-177]()

---

# Page: Outputs, Output Parsers and Callbacks

# Outputs, Output Parsers and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/_api/__init__.py](libs/core/langchain_core/_api/__init__.py)
- [libs/core/langchain_core/callbacks/__init__.py](libs/core/langchain_core/callbacks/__init__.py)
- [libs/core/langchain_core/callbacks/file.py](libs/core/langchain_core/callbacks/file.py)
- [libs/core/langchain_core/callbacks/stdout.py](libs/core/langchain_core/callbacks/stdout.py)
- [libs/core/langchain_core/callbacks/streaming_stdout.py](libs/core/langchain_core/callbacks/streaming_stdout.py)
- [libs/core/langchain_core/callbacks/usage.py](libs/core/langchain_core/callbacks/usage.py)
- [libs/core/langchain_core/document_loaders/__init__.py](libs/core/langchain_core/document_loaders/__init__.py)
- [libs/core/langchain_core/documents/__init__.py](libs/core/langchain_core/documents/__init__.py)
- [libs/core/langchain_core/language_models/__init__.py](libs/core/langchain_core/language_models/__init__.py)
- [libs/core/langchain_core/load/__init__.py](libs/core/langchain_core/load/__init__.py)
- [libs/core/langchain_core/output_parsers/__init__.py](libs/core/langchain_core/output_parsers/__init__.py)
- [libs/core/langchain_core/output_parsers/base.py](libs/core/langchain_core/output_parsers/base.py)
- [libs/core/langchain_core/output_parsers/json.py](libs/core/langchain_core/output_parsers/json.py)
- [libs/core/langchain_core/output_parsers/list.py](libs/core/langchain_core/output_parsers/list.py)
- [libs/core/langchain_core/output_parsers/openai_functions.py](libs/core/langchain_core/output_parsers/openai_functions.py)
- [libs/core/langchain_core/output_parsers/openai_tools.py](libs/core/langchain_core/output_parsers/openai_tools.py)
- [libs/core/langchain_core/output_parsers/pydantic.py](libs/core/langchain_core/output_parsers/pydantic.py)
- [libs/core/langchain_core/output_parsers/string.py](libs/core/langchain_core/output_parsers/string.py)
- [libs/core/langchain_core/output_parsers/xml.py](libs/core/langchain_core/output_parsers/xml.py)
- [libs/core/langchain_core/outputs/chat_generation.py](libs/core/langchain_core/outputs/chat_generation.py)
- [libs/core/langchain_core/outputs/chat_result.py](libs/core/langchain_core/outputs/chat_result.py)
- [libs/core/langchain_core/outputs/generation.py](libs/core/langchain_core/outputs/generation.py)
- [libs/core/langchain_core/outputs/llm_result.py](libs/core/langchain_core/outputs/llm_result.py)
- [libs/core/langchain_core/outputs/run_info.py](libs/core/langchain_core/outputs/run_info.py)
- [libs/core/langchain_core/prompts/__init__.py](libs/core/langchain_core/prompts/__init__.py)
- [libs/core/langchain_core/tracers/__init__.py](libs/core/langchain_core/tracers/__init__.py)
- [libs/core/langchain_core/tracers/evaluation.py](libs/core/langchain_core/tracers/evaluation.py)
- [libs/core/langchain_core/utils/json.py](libs/core/langchain_core/utils/json.py)
- [libs/core/langchain_core/utils/json_schema.py](libs/core/langchain_core/utils/json_schema.py)
- [libs/core/tests/unit_tests/callbacks/test_imports.py](libs/core/tests/unit_tests/callbacks/test_imports.py)
- [libs/core/tests/unit_tests/callbacks/test_usage_callback.py](libs/core/tests/unit_tests/callbacks/test_usage_callback.py)
- [libs/core/tests/unit_tests/embeddings/test_deterministic_embedding.py](libs/core/tests/unit_tests/embeddings/test_deterministic_embedding.py)
- [libs/core/tests/unit_tests/output_parsers/test_base_parsers.py](libs/core/tests/unit_tests/output_parsers/test_base_parsers.py)
- [libs/core/tests/unit_tests/output_parsers/test_imports.py](libs/core/tests/unit_tests/output_parsers/test_imports.py)
- [libs/core/tests/unit_tests/output_parsers/test_json.py](libs/core/tests/unit_tests/output_parsers/test_json.py)
- [libs/core/tests/unit_tests/output_parsers/test_list_parser.py](libs/core/tests/unit_tests/output_parsers/test_list_parser.py)
- [libs/core/tests/unit_tests/output_parsers/test_openai_tools.py](libs/core/tests/unit_tests/output_parsers/test_openai_tools.py)
- [libs/core/tests/unit_tests/output_parsers/test_pydantic_parser.py](libs/core/tests/unit_tests/output_parsers/test_pydantic_parser.py)
- [libs/core/tests/unit_tests/output_parsers/test_xml_parser.py](libs/core/tests/unit_tests/output_parsers/test_xml_parser.py)
- [libs/core/tests/unit_tests/outputs/test_chat_generation.py](libs/core/tests/unit_tests/outputs/test_chat_generation.py)
- [libs/core/tests/unit_tests/test_pydantic_serde.py](libs/core/tests/unit_tests/test_pydantic_serde.py)
- [libs/core/tests/unit_tests/utils/test_json_schema.py](libs/core/tests/unit_tests/utils/test_json_schema.py)
- [libs/langchain/tests/unit_tests/callbacks/test_file.py](libs/langchain/tests/unit_tests/callbacks/test_file.py)
- [libs/langchain/tests/unit_tests/callbacks/test_stdout.py](libs/langchain/tests/unit_tests/callbacks/test_stdout.py)
- [libs/partners/openai/langchain_openai/output_parsers/__init__.py](libs/partners/openai/langchain_openai/output_parsers/__init__.py)
- [libs/partners/openai/langchain_openai/output_parsers/tools.py](libs/partners/openai/langchain_openai/output_parsers/tools.py)

</details>



## Purpose and Scope
This page documents the foundational execution result types, structured output transformation pipelines, and telemetry/callback infrastructure in `langchain-core`. It covers the core data structures for generation and chat results (`Generation`, `ChatGeneration`, `ChatGenerationChunk`, `ChatResult`), built-in output parsers including JSON, Pydantic, XML, and OpenAI-style tool call parsers, as well as callback handlers used for logging, streaming, and usage metadata tracking.

---

## 1. Generation and Result Data Structures

Language models return normalized container objects encapsulating generated outputs and metadata. These serve as a standardized representation of model responses.

- **`Generation`**  
  Represents a single generation output from a base LLM. It holds `text` (the generated string), optional `generation_info` (metadata about the generation such as tokens used), and a type discriminator. This class is implemented in `[libs/core/langchain_core/outputs/generation.py]()`.

- **`ChatGeneration`**  
  Extends `Generation` specifically for chat models. Instead of just raw text, it contains a `message` of type `BaseMessage` that may represent rich chat message content like an `AIMessage`. It also maintains `text` synced from the chat message content via a Pydantic validator (`model_validator`) that runs after object creation (`[libs/core/langchain_core/outputs/chat_generation.py:44-74]()`). This ensures legacy support and compatibility with message content blocks. See `[libs/core/langchain_core/outputs/chat_generation.py:17-74]()`.

- **`ChatGenerationChunk`**  
  A chunk of a streaming chat generation used to represent partial pieces of a chat message as they stream in. Supports the `__add__` operator to concatenate multiple chunks, merging their message content and generation info (`[libs/core/langchain_core/outputs/chat_generation.py:90-127]()`). See `[libs/core/langchain_core/outputs/chat_generation.py:77-128]()`.

- **`ChatResult`**  
  Aggregates multiple chat generations from a model invocation along with overall model-level output metadata (`LLMOutput`). This represents the full response from a chat model, potentially containing multiple alternative generations. See `[libs/core/langchain_core/outputs/chat_result.py]()`.

### Diagram: Natural Language to Generation Data Structures
```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|"LLMInvocation"| CodeEntitySpace["CodeEntitySpace"]
    CodeEntitySpace --> BaseChatModel["BaseChatModel"]
    BaseChatModel --> ChatResult["ChatResult"]
    ChatResult --> ChatGeneration["ChatGeneration"]
    ChatGeneration --> AIMessage["AIMessage"]
    AIMessage --> UsageMetadata["UsageMetadata"]

    style NaturalLanguageSpace fill:none
    style CodeEntitySpace fill:none
```
Sources:
- `[libs/core/langchain_core/outputs/generation.py]()`
- `[libs/core/langchain_core/outputs/chat_generation.py:17-128]()`
- `[libs/core/langchain_core/outputs/chat_result.py]()`

---

## 2. Output Parsers

Output parsers transform raw generation outputs (plain strings or messages) into structured Python objects such as dictionaries, Pydantic models, XML trees, or tool call abstractions.

All output parsers extend from one of two base classes:
- `BaseTransformOutputParser`: Transforms a single raw string input to output.
- `BaseCumulativeTransformOutputParser`: Designed to handle streaming partial parsing by cumulatively accumulating input.

### JSON and Pydantic Parsers

- **`JsonOutputParser`**  
  Parses string output that contains JSON or JSON markdown code blocks into a Python dictionary or JSON-like object. Supports partial streaming parse with incremental JSON patch deltas (`[libs/core/langchain_core/output_parsers/json.py:51-53]()`). It attempts robust markdown codeblock extraction and partial JSON parsing (`[libs/core/langchain_core/output_parsers/json.py:61-91]()`). Format instructions leverage any attached Pydantic schema if provided to specify the expected JSON format precisely (`[libs/core/langchain_core/output_parsers/json.py:110-124]()`).

- **`PydanticOutputParser`**  
  Extends `JsonOutputParser` to further validate and parse JSON data against a specified Pydantic model class. It supports both Pydantic v1 and v2 models, using `model_validate` or `parse_obj` respectively (`[libs/core/langchain_core/output_parsers/pydantic.py:25-38]()`). Errors are wrapped in `OutputParserException` for clarity (`[libs/core/langchain_core/output_parsers/pydantic.py:39-45]()`). Also provides a format instruction method that renders the Pydantic JSON schema for LLM prompt guidance (`[libs/core/langchain_core/output_parsers/pydantic.py:95-113]()`). See `[libs/core/langchain_core/output_parsers/pydantic.py:19-124]()`.

### XML Parser

- **`XMLOutputParser`**  
  Uses an XML pull parser either from the standard library `xml.etree.ElementTree` or the safer `defusedxml` package, if installed (`[libs/core/langchain_core/output_parsers/xml.py:42-74]()`). It uses a streaming implementation encapsulated in `_StreamingParser` to parse XML chunks and yield nested dictionaries representing XML trees (`[libs/core/langchain_core/output_parsers/xml.py:81-141]()`). The parser robustly detects XML content start in inputs and handles nested tags. It also protects against XML entity attacks, raising `OutputParserException` on malformed or malicious XML. See `[libs/core/langchain_core/output_parsers/xml.py:42-182]()`.

### OpenAI Tool Call Parsers

- **`JsonOutputToolsParser`**  
  Reads model outputs that contain encoded tool calls conforming to the OpenAI tooling function-calling protocol. It attempts to parse tool call payloads, including their JSON argument strings, and converts them into Python objects (`ToolCall` or `InvalidToolCall`) for use by tools in LangChain (`[libs/core/langchain_core/output_parsers/openai_tools.py:26-77]()`). It supports partial parsing, strict JSON checking, and can return either all calls or only the first based on configuration. See `[libs/core/langchain_core/output_parsers/openai_tools.py:26-164]()`.

### Diagram: Output Parsers Bridging Raw LLM Output and Structured Code Entities
```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|"LLMOutputGeneration"| CodeEntitySpace["CodeEntitySpace"]

    CodeEntitySpace --> JsonParser["JsonOutputParser"]
    CodeEntitySpace --> PydanticParser["PydanticOutputParser"]
    CodeEntitySpace --> XMLParser["XMLOutputParser"]
    CodeEntitySpace --> ToolsParser["JsonOutputToolsParser"]

    JsonParser --> DictOutput["dict"]
    PydanticParser --> PydanticModel["TBaseModel"]
    XMLParser --> XMLDict["dict[str,Any]"]
    ToolsParser --> ToolCalls["list[ToolCall]"]

    style NaturalLanguageSpace fill:none
    style CodeEntitySpace fill:none
```
Sources:
- `[libs/core/langchain_core/output_parsers/json.py:31-92]()`
- `[libs/core/langchain_core/output_parsers/pydantic.py:19-124]()`
- `[libs/core/langchain_core/output_parsers/xml.py:42-182]()`
- `[libs/core/langchain_core/output_parsers/openai_tools.py:26-164]()`

---

## 3. Callback Handlers and Usage Tracking

Callbacks implement the `BaseCallbackHandler` interface to receive lifecycle event notifications from runnables, chains, agents, and language models. They can emit logs, write to files, collect usage data, stream chunks, or integrate with tracing tools.

### UsageMetadataCallbackHandler
This handler tracks token usage and generation metadata by intercepting `AIMessage.usage_metadata` from chat model outputs (`[libs/core/langchain_core/callbacks/usage.py:50-78]()`). It accumulates usage statistics per model name in a thread-safe manner (`[libs/core/langchain_core/callbacks/usage.py:42-77]()`). It can be used standalone or via the context-managed helper `get_usage_metadata_callback()` to scope tracking to specific blocks of code without leakages (`[libs/core/langchain_core/callbacks/usage.py:80-124]()`).

### FileCallbackHandler
Writes callback event data, such as chain and agent execution logs, to a file with optional text color (`[libs/core/langchain_core/callbacks/file.py:60-161]()`). It supports both direct instantiation and recommended context-manager usage (`[libs/core/langchain_core/callbacks/file.py:21-45]()`). Using it without a context manager emits a deprecation warning (`[libs/core/langchain_core/callbacks/file.py:144-154]()`). This handler manages the file resource lifecycle properly, closing the file on context exit or object deletion (`[libs/core/langchain_core/callbacks/file.py:96-125]()`).

### Diagram: Callback Usage Lifecycle
```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] -->|"ModelInvocation"| CodeEntitySpace["CodeEntitySpace"]
    CodeEntitySpace --> BaseCallbackHandler["BaseCallbackHandler"]
    BaseCallbackHandler --> UsageHandler["UsageMetadataCallbackHandler"]
    BaseCallbackHandler --> FileHandler["FileCallbackHandler"]
    BaseCallbackHandler --> LangChainTracer["LangChainTracer"]

    UsageHandler --> TokenUsage["TrackAIMessageUsageMetadata"]
    FileHandler --> FileOutput["WriteLogsToTextFile"]
    LangChainTracer --> LangSmithAPI["LangSmithTelemetryAPI"]

    style NaturalLanguageSpace fill:none
    style CodeEntitySpace fill:none
```
Sources:
- `[libs/core/langchain_core/callbacks/usage.py:18-124]()`
- `[libs/core/langchain_core/callbacks/file.py:21-161]()`

---

# Summary
This section documents the reusable building blocks handling the outputs from language and chat models (`Generation`, `ChatGeneration`), their transformation into structured data with multiple parsers (such as JSON, Pydantic, XML, OpenAI Tools), and the callback infrastructure responsible for telemetry, logging, and usage tracking. The abstractions ensure smooth bridging from raw natural language model outputs to rich structured internal representations and provide tools for observability and extensibility across the LangChain framework.

---

# Page: Tracing and LangSmith Integration

# Tracing and LangSmith Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/callbacks/base.py](libs/core/langchain_core/callbacks/base.py)
- [libs/core/langchain_core/callbacks/manager.py](libs/core/langchain_core/callbacks/manager.py)
- [libs/core/langchain_core/tracers/base.py](libs/core/langchain_core/tracers/base.py)
- [libs/core/langchain_core/tracers/context.py](libs/core/langchain_core/tracers/context.py)
- [libs/core/langchain_core/tracers/core.py](libs/core/langchain_core/tracers/core.py)
- [libs/core/langchain_core/tracers/langchain.py](libs/core/langchain_core/tracers/langchain.py)
- [libs/core/langchain_core/tracers/schemas.py](libs/core/langchain_core/tracers/schemas.py)
- [libs/core/langchain_core/utils/_gateway.py](libs/core/langchain_core/utils/_gateway.py)
- [libs/core/tests/unit_tests/callbacks/test_sync_callback_manager.py](libs/core/tests/unit_tests/callbacks/test_sync_callback_manager.py)
- [libs/core/tests/unit_tests/conftest.py](libs/core/tests/unit_tests/conftest.py)
- [libs/core/tests/unit_tests/runnables/test_tracing_interops.py](libs/core/tests/unit_tests/runnables/test_tracing_interops.py)
- [libs/core/tests/unit_tests/tracers/test_async_base_tracer.py](libs/core/tests/unit_tests/tracers/test_async_base_tracer.py)
- [libs/core/tests/unit_tests/tracers/test_automatic_metadata.py](libs/core/tests/unit_tests/tracers/test_automatic_metadata.py)
- [libs/core/tests/unit_tests/tracers/test_base_tracer.py](libs/core/tests/unit_tests/tracers/test_base_tracer.py)
- [libs/core/tests/unit_tests/tracers/test_imports.py](libs/core/tests/unit_tests/tracers/test_imports.py)
- [libs/core/tests/unit_tests/tracers/test_langchain.py](libs/core/tests/unit_tests/tracers/test_langchain.py)
- [libs/core/tests/unit_tests/tracers/test_schemas.py](libs/core/tests/unit_tests/tracers/test_schemas.py)
- [libs/core/tests/unit_tests/utils/test_gateway.py](libs/core/tests/unit_tests/utils/test_gateway.py)
- [libs/langchain/langchain_classic/callbacks/tracers/schemas.py](libs/langchain/langchain_classic/callbacks/tracers/schemas.py)
- [libs/langchain/langchain_classic/schema/callbacks/tracers/schemas.py](libs/langchain/langchain_classic/schema/callbacks/tracers/schemas.py)

</details>



## Purpose and Scope
This page provides technical documentation on the tracing architecture and LangSmith integration within `langchain-core`. It covers the abstract tracer base classes (`_TracerCore`, `BaseTracer`) [libs/core/langchain_core/tracers/core.py:66-180](), [libs/core/langchain_core/tracers/base.py:33-60](), the `LangChainTracer` implementation for remote persistence [libs/core/langchain_core/tracers/langchain.py:137-190](), run schemas and tree structures [libs/core/langchain_core/tracers/schemas.py:5-10](), execution context management [libs/core/langchain_core/tracers/context.py:31-111](), chain groups [libs/core/langchain_core/callbacks/manager.py:57-140](), and LangSmith gateway metadata extraction [libs/core/langchain_core/tracers/core.py:44-63]().

---

## 1. Tracer Core and Base Architecture

Tracing monitors execution runs (such as LLM calls, chains, and tools) by consuming callback lifecycle events like `on_llm_start`, `on_chain_start`, `on_tool_start`, and their corresponding end or error events. These events construct a tree of `Run` instances representing the execution graph.

The foundation is `_TracerCore` (defined in `libs/core/langchain_core/tracers/core.py`), an abstract base class managing run tracking state structures [libs/core/langchain_core/tracers/core.py:66-180]()):
- `run_map`: Maps run ID strings to active `Run` objects [libs/core/langchain_core/tracers/core.py:112-114]().
- `order_map`: Maps run UUIDs to `(trace_id, dotted_order)` tuples encoding hierarchical ordering [libs/core/langchain_core/tracers/core.py:115-117]().
- `_external_run_ids`: Refcounts active children per externally-injected run ID [libs/core/langchain_core/tracers/core.py:118-126]().

`_TracerCore` computes hierarchical identifiers [libs/core/langchain_core/tracers/core.py:150-174]():
- `trace_id`: The root run UUID for the trace [libs/core/langchain_core/tracers/core.py:150-174]().
- `dotted_order`: A lexicographically sortable string encoding the start timestamp and nesting hierarchy (e.g., `<timestamp><run_id>.<child_id>`) [libs/core/langchain_core/tracers/core.py:150-174]().

`BaseTracer` (in `libs/core/langchain_core/tracers/base.py`) inherits from `_TracerCore` and `BaseCallbackHandler` [libs/core/langchain_core/tracers/base.py:33-60](). It implements lifecycle hook methods that translate callback events into `Run` instantiation, trace startup/termination via `_start_trace` and `_end_trace`, and delegation to `_persist_run` [libs/core/langchain_core/tracers/base.py:33-60]().

Title: "Natural Language Space to Code Entity Space Mapping for Tracing Architecture"
```mermaid
graph TD
    sub1["ExecutionEventHandling"] --> sub2["BaseCallbackHandler"]
    sub2 --> sub3["_TracerCore"]
    sub3 --> sub4["BaseTracer"]

    sub3 -.->|"ManagesRunMapsAndOrdering"| class_TracerCore["_TracerCore"]
    sub4 -.->|"ImplementsLifecycleHooks"| class_BaseTracer["BaseTracer"]
```

| Class                | Module Path                    | Role                                                                 |
|----------------------|--------------------------------|----------------------------------------------------------------------|
| `_TracerCore`        | `langchain_core.tracers.core`  | Abstract base managing run tracking maps and hierarchical ordering   |
| `BaseTracer`         | `langchain_core.tracers.base`  | Extends callback handler, manages run lifecycle events               |

Sources: `libs/core/langchain_core/tracers/core.py:66-180`(), `libs/core/langchain_core/tracers/base.py:33-60`()

---

## 2. LangChainTracer and Remote Persistence

`LangChainTracer` extends `BaseTracer` to handle run persistence by transmitting trace data to the LangSmith API using `langsmith.Client` [libs/core/langchain_core/tracers/langchain.py:137-190]().

### Key Characteristics and Implementation Details
- **Client and Project Resolution**: Resolves client via `get_client()` and project names using `LANGCHAIN_PROJECT` or legacy `LANGCHAIN_SESSION` environment variables, falling back to `"default"` [libs/core/langchain_core/tracers/langchain.py:78-85](), [libs/core/tests/unit_tests/tracers/test_langchain.py:102-126]().
- **Metadata and Overrides**: Uses an allowlist `OVERRIDABLE_LANGSMITH_INHERITABLE_METADATA_KEYS` (e.g., `ls_agent_type`) allowing nested calls to override specific tracing metadata keys instead of adhering to strict first-wins inheritance [libs/core/langchain_core/tracers/langchain.py:42-56](), [libs/core/langchain_core/tracers/langchain.py:191-198]().
- **Usage Metadata Aggregation**: Extracts and aggregates usage statistics from generations using `_get_usage_metadata_from_generations` [libs/core/langchain_core/tracers/langchain.py:95-123]().

Title: "LangChainTracer Run Lifecycle and Persistence Workflow"
```mermaid
graph TD
    StartTrace["_start_trace"] --> PersistRun["_persist_run"]
    PersistRun --> CreateRun["Client.create_run"]
    CreateRun --> RunMap["run_map"]
    RunMap --> NewToken["on_llm_new_token"]
    NewToken --> ExtractUsage["_get_usage_metadata_from_generations"]
```

Sources: `libs/core/langchain_core/tracers/langchain.py:1-198`(), `libs/core/tests/unit_tests/tracers/test_langchain.py:102-126`()

---

## 3. Run Schemas and Tree Structure

The run data model is based on LangSmith's `RunTree` type, aliased as `Run` [libs/core/langchain_core/tracers/schemas.py:5-10]().

### Run Attributes
- `id`: Unique run UUID [libs/core/langchain_core/tracers/core.py:151-174]().
- `trace_id`: Root run UUID shared across all descendant runs [libs/core/langchain_core/tracers/core.py:150-174]().
- `dotted_order`: Lexicographically ordered timestamp and hierarchy string [libs/core/langchain_core/tracers/core.py:150-174]().
- `child_runs`: List of nested child `Run` instances [libs/core/langchain_core/tracers/core.py:133-139]().

Title: "Run Tree Hierarchy Representing Nested Calls"
```mermaid
graph TD
    RootRun["Run trace_id=A"]
    ChildChain["ChainRun dotted_order=A.1"]
    GrandchildLLM["LLMRun dotted_order=A.1.1"]
    ToolRun["ToolRun dotted_order=A.1.2"]

    RootRun --> ChildChain
    ChildChain --> GrandchildLLM
    ChildChain --> ToolRun
```

Sources: `libs/core/langchain_core/tracers/core.py:133-176`(), `libs/core/langchain_core/tracers/schemas.py:5-10`()

---

## 4. Context Management, Handlers, and Chain Groups

Tracing is integrated into execution blocks via context variables, context managers, and chain group helpers [libs/core/langchain_core/tracers/context.py:31-111](), [libs/core/langchain_core/callbacks/manager.py:56-140]().

### Context Variables and APIs
- `tracing_v2_callback_var`: A `ContextVar` holding the active `LangChainTracer` instance [libs/core/langchain_core/tracers/context.py:32-34]().
- `run_collector_var`: Holds a `RunCollectorCallbackHandler` for local collection in testing [libs/core/langchain_core/tracers/context.py:35-37]().
- `tracing_v2_enabled`: Context manager that binds a `LangChainTracer` to `tracing_v2_callback_var` [libs/core/langchain_core/tracers/context.py:41-91]().
- `collect_runs`: Context manager for capturing run traces locally [libs/core/langchain_core/tracers/context.py:94-111]().
- `trace_as_chain_group` / `atrace_as_chain_group`: Context managers for grouping separate calls into a single chain run group [libs/core/langchain_core/callbacks/manager.py:57-197]().
- `register_configure_hook`: Registers callback configuration hooks [libs/core/langchain_core/tracers/context.py:182-210]().

Title: "Natural Language Space to Code Entity Space Mapping for Context Management and Chain Groups"
```mermaid
graph TD
    subContext["ContextAndGroupManagement"] --> subV2["tracing_v2_callback_var"]
    subContext --> subCollector["run_collector_var"]
    subContext --> subGroup["trace_as_chain_group"]

    subV2 -.->|"BindsTracer"| tracing_v2_enabled["tracing_v2_enabled"]
    subCollector -.->|"CollectsRuns"| collect_runs["collect_runs"]
    subGroup -.->|"GroupsRuns"| CallbackManagerForChainGroup["CallbackManagerForChainGroup"]
```

Sources: `libs/core/langchain_core/tracers/context.py:1-210`(), `libs/core/langchain_core/callbacks/manager.py:56-197`()

---

## 5. LangSmith Gateway Metadata and Resolution

When requests are proxied via the LangSmith gateway, metadata is returned in response headers and surfaced in `LLMResult` generations under `GATEWAY_METADATA_RESPONSE_KEY` [libs/core/langchain_core/tracers/core.py:44-63]().

- `_extract_gateway_metadata` scans generations to retrieve the gateway dictionary [libs/core/langchain_core/tracers/core.py:44-63]().
- Extracted gateway details are promoted to run extra metadata under `"ls_gateway_info"`, `"ls_model_name"`, and `"ls_provider"` keys [libs/core/tests/unit_tests/tracers/test_automatic_metadata.py:173-199]().
- Gateway base URLs and API key resolution follow strict precedence rules defined in `utils/_gateway.py` [libs/core/langchain_core/utils/_gateway.py:116-180]().

Title: "Gateway Metadata Extraction and Propagation Flow"
```mermaid
graph LR
    ModelResponse["LLMResult"] --> GenInfo["generation_info"]
    GenInfo --> Extractor["_extract_gateway_metadata"]
    Extractor --> RunMetadata["ls_gateway_info"]
```

Sources: `libs/core/langchain_core/tracers/core.py:44-63`(), `libs/core/tests/unit_tests/tracers/test_automatic_metadata.py:173-199`(), `libs/core/langchain_core/utils/_gateway.py:116-180`()

---

# Page: Retrieval Primitives: Documents, Vector Stores, Indexing

# Retrieval Primitives: Documents, Vector Stores, Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/document_loaders/base.py](libs/core/langchain_core/document_loaders/base.py)
- [libs/core/langchain_core/document_loaders/blob_loaders.py](libs/core/langchain_core/document_loaders/blob_loaders.py)
- [libs/core/langchain_core/document_loaders/langsmith.py](libs/core/langchain_core/document_loaders/langsmith.py)
- [libs/core/langchain_core/documents/base.py](libs/core/langchain_core/documents/base.py)
- [libs/core/langchain_core/documents/compressor.py](libs/core/langchain_core/documents/compressor.py)
- [libs/core/langchain_core/documents/transformers.py](libs/core/langchain_core/documents/transformers.py)
- [libs/core/langchain_core/embeddings/embeddings.py](libs/core/langchain_core/embeddings/embeddings.py)
- [libs/core/langchain_core/embeddings/fake.py](libs/core/langchain_core/embeddings/fake.py)
- [libs/core/langchain_core/indexing/__init__.py](libs/core/langchain_core/indexing/__init__.py)
- [libs/core/langchain_core/indexing/api.py](libs/core/langchain_core/indexing/api.py)
- [libs/core/langchain_core/indexing/base.py](libs/core/langchain_core/indexing/base.py)
- [libs/core/langchain_core/retrievers.py](libs/core/langchain_core/retrievers.py)
- [libs/core/langchain_core/vectorstores/base.py](libs/core/langchain_core/vectorstores/base.py)
- [libs/core/langchain_core/vectorstores/in_memory.py](libs/core/langchain_core/vectorstores/in_memory.py)
- [libs/core/langchain_core/vectorstores/utils.py](libs/core/langchain_core/vectorstores/utils.py)
- [libs/core/tests/unit_tests/document_loaders/__init__.py](libs/core/tests/unit_tests/document_loaders/__init__.py)
- [libs/core/tests/unit_tests/document_loaders/test_base.py](libs/core/tests/unit_tests/document_loaders/test_base.py)
- [libs/core/tests/unit_tests/document_loaders/test_langsmith.py](libs/core/tests/unit_tests/document_loaders/test_langsmith.py)
- [libs/core/tests/unit_tests/documents/test_imports.py](libs/core/tests/unit_tests/documents/test_imports.py)
- [libs/core/tests/unit_tests/documents/test_str.py](libs/core/tests/unit_tests/documents/test_str.py)
- [libs/core/tests/unit_tests/embeddings/__init__.py](libs/core/tests/unit_tests/embeddings/__init__.py)
- [libs/core/tests/unit_tests/indexing/__init__.py](libs/core/tests/unit_tests/indexing/__init__.py)
- [libs/core/tests/unit_tests/indexing/test_hashed_document.py](libs/core/tests/unit_tests/indexing/test_hashed_document.py)
- [libs/core/tests/unit_tests/indexing/test_in_memory_record_manager.py](libs/core/tests/unit_tests/indexing/test_in_memory_record_manager.py)
- [libs/core/tests/unit_tests/indexing/test_indexing.py](libs/core/tests/unit_tests/indexing/test_indexing.py)
- [libs/core/tests/unit_tests/indexing/test_public_api.py](libs/core/tests/unit_tests/indexing/test_public_api.py)
- [libs/core/tests/unit_tests/vectorstores/test_in_memory.py](libs/core/tests/unit_tests/vectorstores/test_in_memory.py)
- [libs/core/tests/unit_tests/vectorstores/test_utils.py](libs/core/tests/unit_tests/vectorstores/test_utils.py)
- [libs/core/tests/unit_tests/vectorstores/test_vectorstore.py](libs/core/tests/unit_tests/vectorstores/test_vectorstore.py)
- [libs/langchain/tests/unit_tests/indexes/test_indexing.py](libs/langchain/tests/unit_tests/indexes/test_indexing.py)
- [libs/standard-tests/tests/unit_tests/__init__.py](libs/standard-tests/tests/unit_tests/__init__.py)
- [libs/standard-tests/tests/unit_tests/test_in_memory_vectorstore.py](libs/standard-tests/tests/unit_tests/test_in_memory_vectorstore.py)

</details>



## Purpose and Scope
This document specifies the technical architecture of retrieval primitives in `langchain-core`. It covers foundational data types (`Blob`, `Document`), document loading interfaces (`BaseLoader`), embedding transformations (`Embeddings`), vector store base classes and implementations (`VectorStore`, `InMemoryVectorStore`), retrieval wrappers (`BaseRetriever`), and the synchronization framework including the indexing API and record managers.

---

## 1. Documents, Blobs, and Media Types

Data handling in retrieval workflows begins with abstract media representations defined in `libs/core/langchain_core/documents/base.py`.

- `BaseMedia`: The foundational serializable base class defining an optional unique `id` (coerced to string) and a `metadata` dictionary [libs/core/langchain_core/documents/base.py:34-58]().
- `Blob`: Represents raw bytes or text, either held in-memory or referenced via a file path (`path`), supporting mime type designation and helper methods such as `as_string()`, `as_bytes()`, and `as_bytes_io()` for flexible content access [libs/core/langchain_core/documents/base.py:59-210]().
- `Document`: Extends `BaseMedia` to encapsulate textual `page_content` intended for retrieval, vector store indexing, and retrieval-augmented generation pipelines.

```mermaid
graph TD
  NL["NaturalLanguage:MediaSpace"] --> BaseMedia["libs/core/langchain_core/documents/base.py:BaseMedia"]
  BaseMedia --> Id["id: str | None"]
  BaseMedia --> Metadata["metadata: dict[Any, Any]"]
  BaseMedia --> Blob["libs/core/langchain_core/documents/base.py:Blob"]
  BaseMedia --> Document["libs/core/langchain_core/documents/base.py:Document"]
  Blob --> BlobData["data: bytes | str | None"]
  Blob --> BlobPath["path: PathLike | None"]
  Document --> DocContent["page_content: str"]
  Document --> DocMeta["metadata: dict"]

  classDef default font-family: monospace;
```
*Figure 1: Media and Document class hierarchy bridging natural language concepts to `BaseMedia`, `Blob`, and `Document` classes.*

**Sources:**
- `libs/core/langchain_core/documents/base.py:34-210`()

---

## 2. Document Loaders and LangSmith Loader

Document loaders provide iterable access over external content sources, yielding `Document` instances lazily.

- `BaseLoader`: Abstract interface defining `lazy_load()` (sync iterator) and `alazy_load()` (async iterator) methods that emit `Document` objects.
- `LangSmithLoader`: Specialized loader for LangSmith datasets, converting examples into `Document` objects by extracting content using a configurable nested key path (`content_key`) resolved by `_get_content_from_inputs()`. The entire example metadata is available in the generated document's metadata field [libs/core/langchain_core/document_loaders/langsmith.py:17-176]().

```mermaid
graph TD
  NL["NaturalLanguage:DatasetSource"] --> Loader["libs/core/langchain_core/document_loaders/langsmith.py:LangSmithLoader"]
  Loader --> Helper["_get_content_from_inputs(inputs, content_key)"]
  Helper --> Doc["libs/core/langchain_core/documents/base.py:Document"]
  Loader -. "lazy_load()" .-> Doc

  classDef default font-family: monospace;
```
*Figure 2: Document loading pipeline transforming dataset records into `Document` entities via `LangSmithLoader`.*

**Sources:**
- `libs/core/langchain_core/document_loaders/langsmith.py:17-176`()
- `libs/core/tests/unit_tests/indexing/test_indexing.py:26-44`()

---

## 3. Embeddings Interface

The embeddings interface standardizes vectorization of text for storage and retrieval.

- Synchronous method `embed_documents(texts: list[str]) -> list[list[float]]`: Embeds multiple texts for indexing.
- Synchronous method `embed_query(text: str) -> list[float]`: Embeds a single query string for similarity search.
- Asynchronous equivalents (`aembed_documents`, `aembed_query`) are also supported.

This abstraction ensures consistent embedding vectors used by vector stores.

**Sources:**
- `libs/core/langchain_core/embeddings/embeddings.py`()

---

## 4. VectorStore Base and InMemoryVectorStore

The `VectorStore` abstract base class defines vector persistence and search interface [libs/core/langchain_core/vectorstores/base.py:43-186]():

- `add_texts()`, `add_documents()` methods accept string lists or `Document` lists to embed and store.
- `delete()` and `get_by_ids()` support document removal and fetching by ID.
- Similarity search methods retrieve top-k closest documents to a query vector.
- Supports asynchronous variants of key operations.

`InMemoryVectorStore` implements `VectorStore` backed by a Python dictionary storing documents and vector embeddings in memory [libs/core/langchain_core/vectorstores/in_memory.py:34-171]():

- Uses numpy (and optionally simsimd if available) for efficient cosine similarity calculations [libs/core/langchain_core/vectorstores/utils.py:39-110]().
- Supports maximal marginal relevance (MMR) reranking for diversity in search results [libs/core/langchain_core/vectorstores/utils.py:112-163]().
- Documents are stored with keys as document IDs mapping to dictionaries containing `"id"`, `"vector"`, `"text"` (page content), and `"metadata"`.
- Supports adding, deleting, upserting documents synchronously and asynchronously.
- Offers filtering capabilities during search.

```mermaid
graph TD
  NL["NaturalLanguage:VectorPersistence"] --> VS["libs/core/langchain_core/vectorstores/base.py:VectorStore"]
  VS --> IMS["libs/core/langchain_core/vectorstores/in_memory.py:InMemoryVectorStore"]
  IMS --> StoreDict["self.store: dict[str, dict]"]
  IMS --> Cosine["libs/core/langchain_core/vectorstores/utils.py:_cosine_similarity"]
  IMS --> Mmr["libs/core/langchain_core/vectorstores/utils.py:maximal_marginal_relevance"]
  IMS --> Ops["add_documents(), delete(), similarity_search()"]

  classDef default font-family: monospace;
```
*Figure 3: Vector store architecture mapping abstract base `VectorStore` to concrete `InMemoryVectorStore` and utility functions.*

**Sources:**
- `libs/core/langchain_core/vectorstores/base.py:43-186`()
- `libs/core/langchain_core/vectorstores/in_memory.py:34-171`()
- `libs/core/langchain_core/vectorstores/utils.py:39-163`()

---

## 5. Retrievers

A `BaseRetriever` wraps retrieval logic to query relevant documents for a string query [libs/core/langchain_core/retrievers.py:55-187]().

- Inherits from `RunnableSerializable[str, list[Document]]`, the runnable interface compatible with LangChain's execution model.
- Subclasses implement `_get_relevant_documents(self, query: str) -> list[Document]` for synchronous retrieval logic.
- Optionally override async `_aget_relevant_documents` for native async support.
- The subclass initialization inspects method signatures to handle backward compatibility and provide default async fallback running synchronous methods via executors [libs/core/langchain_core/retrievers.py:146-165]().

Retrievers represent the abstraction of "retrieval given a query" which can use vector stores or other mechanisms internally.

**Sources:**
- `libs/core/langchain_core/retrievers.py:55-187`()

---

## 6. Indexing API and Record Managers

Indexing synchronizes external document sources with vector stores efficiently, avoiding redundant indexing and allowing stale document cleanup [libs/core/langchain_core/indexing/api.py:1-200]().

- `RecordManager` abstract base manages metadata tracking document hashes, insertion timestamps, and namespaces to support incremental indexing [libs/core/langchain_core/indexing/base.py:22-189]().
- The indexing API computes document fingerprints (deterministic UUIDs) via configurable hashing algorithms (SHA-1 (default, warning issued), SHA-256, SHA-512, BLAKE2b) [libs/core/langchain_core/indexing/api.py:44-200]().
- Functions `index()` and `aindex()` accept a `BaseLoader`, `RecordManager`, and `VectorStore`. They:
  - Load documents from the loader.
  - Compute hash keys.
  - Query `RecordManager.exists()` to skip already indexed docs.
  - Add new or updated documents to `VectorStore`.
  - Update `RecordManager` with new hashes and timestamps.
  - Optionally clean up old keys if `cleanup="full"` is specified.
- Utilities for batching, deduplication, and source ID assignment are included.
- Proper error handling and warnings for insecure hash algorithms are built-in.

```mermaid
graph TD
  NL["NaturalLanguage:DocumentSync"] --> API["libs/core/langchain_core/indexing/api.py:index()/aindex()"]
  API --> Loader["libs/core/langchain_core/document_loaders/base.py:BaseLoader.lazy_load()"]
  API --> Hash["_calculate_hash()"]
  API --> RM["libs/core/langchain_core/indexing/base.py:RecordManager.exists()"]
  API --> VS["libs/core/langchain_core/vectorstores/base.py:VectorStore.add_documents()"]
  API --> RMUp["RecordManager.update()"]
  API --> RMList["RecordManager.list_keys()"]

  classDef default font-family: monospace;
```
*Figure 4: Indexing architecture bridging synchronization concepts to `index()`, `BaseLoader`, `RecordManager`, and `VectorStore`.*

**Sources:**
- `libs/core/langchain_core/indexing/api.py:1-200`()
- `libs/core/langchain_core/indexing/base.py:22-189`()

---

# Summary

This page described the core retrieval primitives in LangChain Core including:

- Media abstractions (`Blob`, `Document`) as base content and text entities with metadata.
- Document loaders implementing lazy data ingestion from data sources, e.g. `LangSmithLoader`.
- Embeddings as vector representations of text for semantic search.
- `VectorStore` abstract base with an example in-memory implementation `InMemoryVectorStore`.
- Retriever abstractions wrapping retrieval logic for queries.
- Indexing APIs combining loaders, record managers, and vector stores for efficient incremental document indexing and deduplication.

Together, these components form the foundation for building and maintaining retrieval-augmented applications and pipelines.

---

## Additional Mermaid Diagram: System Components Bridging Natural Language and Code Entities

```mermaid
graph LR
  NLQuery["NaturalLanguage:QueryInput"] --> Retriever["libs/core/langchain_core/retrievers.py:BaseRetriever._get_relevant_documents"]
  Retriever --> VStore["libs/core/langchain_core/vectorstores/base.py:VectorStore.similarity_search"]
  VStore --> Docs["libs/core/langchain_core/documents/base.py:Document"]
  Docs --> Loader["libs/core/langchain_core/document_loaders/base.py:BaseLoader.lazy_load()"]
  Loader --> NLSrc["NaturalLanguage:RawDataSource"]

  classDef default font-family: monospace;
```
*Figure 5: Query flow bridging natural language query input to `BaseRetriever`, `VectorStore`, `Document`, and `BaseLoader` code entities.*

**Sources:**
- `libs/core/langchain_core/retrievers.py:55-187`()
- `libs/core/langchain_core/vectorstores/base.py:43-186`()
- `libs/core/langchain_core/documents/base.py:34-58`()
- `libs/core/langchain_core/document_loaders/base.py:1-20`()

---

## Additional Mermaid Diagram: Indexing Workflow from Source to Vector Store

```mermaid
graph LR
  Source["libs/core/langchain_core/document_loaders/base.py:BaseLoader"] --> Load["Load documents"]
  Load --> Hash["_calculate_hash(document)"]
  Hash --> Check["libs/core/langchain_core/indexing/base.py:RecordManager.exists(keys)"]
  Check -->|new docs| Add["libs/core/langchain_core/vectorstores/base.py:VectorStore.add_documents()"]
  Check -->|existing docs| Skip["Skip indexing"]
  Add --> Update["RecordManager.update(keys, timestamps)"]
  Update --> Cleanup["RecordManager.list_keys() & cleanup"]
  Cleanup --> Delete["VectorStore.delete(old_ids)"]

  classDef default font-family: monospace;
```
*Figure 6: Indexing data flow mapping ingestion sources to `BaseLoader`, `RecordManager`, and `VectorStore` code implementations.*

**Sources:**
- `libs/core/langchain_core/indexing/api.py:1-200`()
- `libs/core/langchain_core/indexing/base.py:22-189`()
- `libs/core/langchain_core/vectorstores/base.py:43-186`()

---

## References and Further Reading

- `libs/core/langchain_core/documents/base.py`()
- `libs/core/langchain_core/document_loaders/langsmith.py`()
- `libs/core/langchain_core/embeddings/embeddings.py`()
- `libs/core/langchain_core/vectorstores/base.py`()
- `libs/core/langchain_core/vectorstores/in_memory.py`()
- `libs/core/langchain_core/vectorstores/utils.py`()
- `libs/core/langchain_core/retrievers.py`()
- `libs/core/langchain_core/indexing/api.py`()
- `libs/core/langchain_core/indexing/base.py`()

**Sources:**
- `libs/core/langchain_core/documents/base.py:34-210`()
- `libs/core/langchain_core/document_loaders/langsmith.py:17-176`()
- `libs/core/langchain_core/vectorstores/base.py:43-186`()
- `libs/core/langchain_core/vectorstores/in_memory.py:34-171`()
- `libs/core/langchain_core/vectorstores/utils.py:39-163`()
- `libs/core/langchain_core/retrievers.py:55-187`()
- `libs/core/langchain_core/indexing/api.py:1-200`()
- `libs/core/langchain_core/indexing/base.py:22-189`()

---

# Page: Core Infrastructure: Serialization, Caches, Utils, Security

# Core Infrastructure: Serialization, Caches, Utils, Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/_api/beta_decorator.py](libs/core/langchain_core/_api/beta_decorator.py)
- [libs/core/langchain_core/_api/deprecation.py](libs/core/langchain_core/_api/deprecation.py)
- [libs/core/langchain_core/_security/__init__.py](libs/core/langchain_core/_security/__init__.py)
- [libs/core/langchain_core/_security/_exceptions.py](libs/core/langchain_core/_security/_exceptions.py)
- [libs/core/langchain_core/_security/_policy.py](libs/core/langchain_core/_security/_policy.py)
- [libs/core/langchain_core/_security/_ssrf_protection.py](libs/core/langchain_core/_security/_ssrf_protection.py)
- [libs/core/langchain_core/_security/_transport.py](libs/core/langchain_core/_security/_transport.py)
- [libs/core/langchain_core/agents.py](libs/core/langchain_core/agents.py)
- [libs/core/langchain_core/caches.py](libs/core/langchain_core/caches.py)
- [libs/core/langchain_core/chat_history.py](libs/core/langchain_core/chat_history.py)
- [libs/core/langchain_core/chat_loaders.py](libs/core/langchain_core/chat_loaders.py)
- [libs/core/langchain_core/chat_sessions.py](libs/core/langchain_core/chat_sessions.py)
- [libs/core/langchain_core/env.py](libs/core/langchain_core/env.py)
- [libs/core/langchain_core/exceptions.py](libs/core/langchain_core/exceptions.py)
- [libs/core/langchain_core/globals.py](libs/core/langchain_core/globals.py)
- [libs/core/langchain_core/load/dump.py](libs/core/langchain_core/load/dump.py)
- [libs/core/langchain_core/load/load.py](libs/core/langchain_core/load/load.py)
- [libs/core/langchain_core/load/mapping.py](libs/core/langchain_core/load/mapping.py)
- [libs/core/langchain_core/load/serializable.py](libs/core/langchain_core/load/serializable.py)
- [libs/core/langchain_core/prompt_values.py](libs/core/langchain_core/prompt_values.py)
- [libs/core/langchain_core/prompts/structured.py](libs/core/langchain_core/prompts/structured.py)
- [libs/core/langchain_core/stores.py](libs/core/langchain_core/stores.py)
- [libs/core/langchain_core/sys_info.py](libs/core/langchain_core/sys_info.py)
- [libs/core/langchain_core/utils/__init__.py](libs/core/langchain_core/utils/__init__.py)
- [libs/core/langchain_core/utils/strings.py](libs/core/langchain_core/utils/strings.py)
- [libs/core/langchain_core/utils/utils.py](libs/core/langchain_core/utils/utils.py)
- [libs/core/tests/benchmarks/test_async_callbacks.py](libs/core/tests/benchmarks/test_async_callbacks.py)
- [libs/core/tests/benchmarks/test_imports.py](libs/core/tests/benchmarks/test_imports.py)
- [libs/core/tests/unit_tests/_api/test_beta_decorator.py](libs/core/tests/unit_tests/_api/test_beta_decorator.py)
- [libs/core/tests/unit_tests/_api/test_deprecation.py](libs/core/tests/unit_tests/_api/test_deprecation.py)
- [libs/core/tests/unit_tests/chat_history/__init__.py](libs/core/tests/unit_tests/chat_history/__init__.py)
- [libs/core/tests/unit_tests/chat_history/test_chat_history.py](libs/core/tests/unit_tests/chat_history/test_chat_history.py)
- [libs/core/tests/unit_tests/load/test_serializable.py](libs/core/tests/unit_tests/load/test_serializable.py)
- [libs/core/tests/unit_tests/prompts/test_structured.py](libs/core/tests/unit_tests/prompts/test_structured.py)
- [libs/core/tests/unit_tests/test_ssrf_policy_transport.py](libs/core/tests/unit_tests/test_ssrf_policy_transport.py)
- [libs/core/tests/unit_tests/test_ssrf_protection.py](libs/core/tests/unit_tests/test_ssrf_protection.py)
- [libs/core/tests/unit_tests/utils/test_imports.py](libs/core/tests/unit_tests/utils/test_imports.py)
- [libs/core/tests/unit_tests/utils/test_strings.py](libs/core/tests/unit_tests/utils/test_strings.py)
- [libs/core/tests/unit_tests/utils/test_utils.py](libs/core/tests/unit_tests/utils/test_utils.py)
- [libs/langchain/langchain_classic/evaluation/schema.py](libs/langchain/langchain_classic/evaluation/schema.py)
- [libs/langchain/langchain_classic/storage/file_system.py](libs/langchain/langchain_classic/storage/file_system.py)
- [libs/langchain/tests/integration_tests/conftest.py](libs/langchain/tests/integration_tests/conftest.py)
- [libs/langchain/tests/unit_tests/storage/test_filesystem.py](libs/langchain/tests/unit_tests/storage/test_filesystem.py)

</details>



This page details the foundational infrastructure components implemented in the `langchain_core` library, which support critical system functionalities including serialization and deserialization of LangChain objects, caching mechanisms, key-value stores, global configurations, utility helpers (including Pydantic and iterator extensions), API lifecycle decorators, security mitigations against SSRF attacks, and system environment introspection tools.

---

## 1. Serialization and Deserialization Architecture

LangChain objects serialize to and deserialize from structured JSON using rigorously managed mappings, versioning, and allowlists to maintain backwards compatibility and enforce security constraints when loading potentially hostile input.

### 1.1 The `Serializable` Base Class

At the heart of LangChain serialization lies the abstract base class `Serializable`, extending Pydantic's `BaseModel` [libs/core/langchain_core/load/serializable.py:106-193](). To be serializable, a subclass must explicitly override `is_lc_serializable()` to `True`, preventing accidental exposure of arbitrary Python objects.

Each serialized object emits a dictionary that minimally contains:
- **`lc`**: Serialization format version, currently integer `1`.
- **`id`**: A list of strings representing the class namespace path. For example, `["langchain_core", "messages", "ai", "AIMessage"]`.
- **`type`**: Denotes serialization form, e.g., `"constructor"` for normal objects, `"secret"` for secrets, or `"not_implemented"` for placeholders.
- **`kwargs`**: A dictionary of constructor arguments required to restore the object (omitted for `"not_implemented"` types).

Sources: [libs/core/langchain_core/load/serializable.py:106-193]()

### 1.2 Serialization Mapping and Namespace Compatibility

Because LangChain classes may move between versions or packages, the `SERIALIZABLE_MAPPING` dictionary in `load/mapping.py` maintains compatibility between serialized `id` namespaces and the actual Python class implementations to import at runtime [libs/core/langchain_core/load/mapping.py:22-227]().

Title: "Serialization and Deserialization Flow with Code Entities"
```mermaid
flowchart TD
    Serializable["Serializable"]
    AIMessage["AIMessage"]
    ChatPrompt["ChatPromptTemplate"]
    Document["Document"]
    DumpFunc["dumps / dumpd"]

    Serializable --> AIMessage
    Serializable --> ChatPrompt
    Serializable --> Document

    AIMessage --> DumpFunc
    ChatPrompt --> DumpFunc
    Document --> DumpFunc

    DumpFunc --> JSONPayload["JSONPayload"]

    JSONPayload --> LoadFunc["load / loads"]

    LoadFunc --> Lookup["SERIALIZABLE_MAPPING"]
    Lookup --> AllowlistCheck["AllowlistVerification"]
    AllowlistCheck --> Instantiate["InstantiateObject"]
```
Sources: [libs/core/langchain_core/load/serializable.py:106-193](), [libs/core/langchain_core/load/mapping.py:22-227](), [libs/core/langchain_core/load/load.py:1-166]()

### 1.3 Threat Model and Security Considerations

Deserialization crosses a trust boundary because it involves constructing live Python objects from data, which can invoke arbitrary class constructors and validation logic [libs/core/langchain_core/load/load.py:14-66](). The `allowed_objects` parameter in `load()` restricts which classes can be deserialized:
- **Explicit list of classes**: Only specified classes are permitted.
- **`'messages'`**: Chat-message classes only (e.g. `AIMessage`, `HumanMessage`).
- **`'core'`**: Classes defined under `langchain_core`.
- **`'all'`**: Every class in serialization mappings.

Sources: [libs/core/langchain_core/load/load.py:14-66]()

---

## 2. Caches, Stores, and Globals

LangChain core provides abstract and concrete classes to support caching layers, efficient key-value storage, and runtime global configurations.

### 2.1 Cache Interface and In-Memory Cache

The caching API is centered on `BaseCache` and the in-memory implementation `InMemoryCache` [libs/core/langchain_core/caches.py:32-175](). Cache keys consist of tuples `(prompt, llm_string)`, supporting both synchronous (`lookup`, `update`) and asynchronous (`alookup`, `aupdate`) operations.

Title: "Cache Architecture and Data Flow"
```mermaid
flowchart TD
    BaseCache["BaseCache"]
    InMemoryCache["InMemoryCache"]
    alookup["alookup / lookup"]
    aupdate["aupdate / update"]
    MemoryDict["InternalDictStorage"]

    BaseCache --> InMemoryCache
    InMemoryCache --> MemoryDict

    alookup --> BaseCache
    aupdate --> BaseCache

    alookup -->|returns| GenSeq["SequenceGenerationOrNone"]
    aupdate -->|stores| MemoryDict
```
Sources: [libs/core/langchain_core/caches.py:32-175]()

### 2.2 Key-Value Store Abstraction

The `BaseStore` generic interface supports batch operations (`mget`, `mset`, `mdelete`) and prefix-based key iteration (`yield_keys`, `ayield_keys`). `InMemoryBaseStore` provides an in-memory, thread-safe dictionary-backed implementation [libs/core/langchain_core/stores.py:26-197]().

Sources: [libs/core/langchain_core/stores.py:26-197]()

### 2.3 Global Configurations

Global flags and thread-safe or context-managed configurations (such as verbosity, debugging toggles, and default fallback parameters) are maintained via `globals.py` [libs/core/langchain_core/globals.py:1-72]().

Sources: [libs/core/langchain_core/globals.py:1-72]()

---

## 3. Utility Functions, Iterators, and Pydantic Integrations

The `utils` module contains helper functions for common tasks:
- Argument validation wrappers (e.g., `xor_args` [libs/core/langchain_core/utils/utils.py:24-55]() to enforce mutually exclusive kwargs).
- Runtime package version checks (`check_package_version` [libs/core/langchain_core/utils/utils.py:146-191]()).
- Dynamic guarded imports (`guard_import` [libs/core/langchain_core/utils/utils.py:116-143]()).
- JSON Schema dereferencing helpers (`dereference_refs` [libs/core/langchain_core/utils/json_schema.py:188-273]()).
- Pydantic v1/v2 compatibility inspection helpers and iterator utilities.

Sources: [libs/core/langchain_core/utils/utils.py:1-209](), [libs/core/langchain_core/utils/json_schema.py:1-273]()

---

## 4. API Lifecycle Decorators: Deprecation and Beta Warnings

LangChain employs decorators to mark API elements as deprecated or beta, enabling graceful evolution and user guidance with runtime warnings.

### 4.1 `@deprecated` and `@beta` Decorators

The `deprecated()` decorator from `_api/deprecation.py` flags functions, classes, methods, and properties as deprecated at specified versions [libs/core/langchain_core/_api/deprecation.py:120-185](). Similarly, `beta()` from `_api/beta_decorator.py` marks APIs still in beta [libs/core/langchain_core/_api/beta_decorator.py:32-115](). Both decorators check caller inspection (`is_caller_internal`) to suppress internal noise and track warning state to emit each warning at most once per object.

Title: "API Lifecycle Warning and Decorator Flow"
```mermaid
flowchart TD
    UserCode["UserCodeInvocation"]
    InternalCheck["is_caller_internal"]
    AlreadyWarned{"AlreadyWarned"}
    Execute["ExecuteWrappedCallable"]
    Warn["EmitWarning"]

    UserCode --> InternalCheck
    InternalCheck -- ExternalCaller --> AlreadyWarned
    InternalCheck -- InternalCaller --> Execute

    AlreadyWarned -- No --> Warn
    AlreadyWarned -- Yes --> Execute
    Warn --> Execute
```
Sources: [libs/core/langchain_core/_api/deprecation.py:120-185](), [libs/core/langchain_core/_api/beta_decorator.py:32-115]()

---

## 5. Security: SSRF Protection and Policy Enforcement

`langchain_core._security` modules implement protections against Server-Side Request Forgery (SSRF), a critical security concern when deserializing and configuring models that may issue HTTP requests. Policy modules define allowed IP ranges, inspect URLs before transport-layer connections, and use specialized exception types and transport wrappers [libs/core/langchain_core/_security/_ssrf_protection.py:1-100](), [libs/core/langchain_core/_security/_policy.py:1-100]().

Sources: [libs/core/langchain_core/_security/_ssrf_protection.py:1-100](), [libs/core/langchain_core/_security/_policy.py:1-100]()

---

## 6. System Information and Diagnostics

The `sys_info.py` module provides diagnostic tooling to inspect the software environment by scanning installed modules, querying package versions via `importlib.metadata`, resolving sub-dependencies, and formatting environment reports [libs/core/langchain_core/sys_info.py:1-135]().

Sources: [libs/core/langchain_core/sys_info.py:1-135]()

---

## Summary Table of Key Modules and Responsibilities

| Module / Class | Responsibility |
| -------------- | -------------- |
| `Serializable` [libs/core/langchain_core/load/serializable.py]() | Base class for serializable LangChain objects |
| `SERIALIZABLE_MAPPING` [libs/core/langchain_core/load/mapping.py]() | Maps legacy ids to current implementation namespaces |
| `load()` / `loads()` [libs/core/langchain_core/load/load.py]() | Deserialize JSON to LC objects with security allowlists |
| `dumpd()` / `dumps()` [libs/core/langchain_core/load/dump.py]() | Serialize LC objects to JSON |
| `BaseCache`, `InMemoryCache` [libs/core/langchain_core/caches.py]() | Caching interface and in-memory implementation for model results |
| `BaseStore`, `InMemoryBaseStore` [libs/core/langchain_core/stores.py]() | Abstract and in-memory key-value store abstractions |
| `deprecated()`, `beta()` [libs/core/langchain_core/_api/deprecation.py](), [libs/core/langchain_core/_api/beta_decorator.py]() | Decorators for API lifecycle warnings (deprecation, beta) |
| `_security` [libs/core/langchain_core/_security/__init__.py]() | SSRF protection policies and enforcement |
| `sys_info.py` [libs/core/langchain_core/sys_info.py]() | Environment and package diagnostic printing |
| `utils/utils.py` [libs/core/langchain_core/utils/utils.py]() | Common utility functions including import guards and version checks |

---

# Page: langchain v1: Agents and Middleware

# langchain v1: Agents and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/__init__.py](libs/langchain_v1/langchain/agents/__init__.py)
- [libs/langchain_v1/langchain/agents/factory.py](libs/langchain_v1/langchain/agents/factory.py)
- [libs/langchain_v1/langchain/agents/middleware/__init__.py](libs/langchain_v1/langchain/agents/middleware/__init__.py)
- [libs/langchain_v1/langchain/agents/middleware/context_editing.py](libs/langchain_v1/langchain/agents/middleware/context_editing.py)
- [libs/langchain_v1/langchain/agents/middleware/todo.py](libs/langchain_v1/langchain/agents/middleware/todo.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_selection.py](libs/langchain_v1/langchain/agents/middleware/tool_selection.py)
- [libs/langchain_v1/langchain/agents/middleware/types.py](libs/langchain_v1/langchain/agents/middleware/types.py)
- [libs/langchain_v1/langchain/agents/structured_output.py](libs/langchain_v1/langchain/agents/structured_output.py)
- [libs/langchain_v1/tests/unit_tests/agents/model.py](libs/langchain_v1/tests/unit_tests/agents/model.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_react_agent.py](libs/langchain_v1/tests/unit_tests/agents/test_react_agent.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format.py)

</details>



Purpose and Scope: This page provides an overview of the `langchain_v1` package (`libs/langchain_v1/`), which introduces a modern, LangGraph-backed agent execution engine. It covers the `create_agent` factory, the composable middleware framework, structured output handling, and unified model/embedding initialization.

As a parent page, this document offers a high-level architectural view. For deep technical details, implementation specifics, and advanced configurations, refer to the following child pages:
- [Agent Factory and Structured Output](#3.1)
- [Middleware Framework](#3.2)
- [Tool Node and Model/Embedding Initialization](#3.3)

---

## Architecture Overview

The `langchain_v1` package bridges high-level agent orchestrations with robust state graph execution primitives. The core entry point is `create_agent`, which compiles a state graph containing model request handling, middleware interceptors, and tool execution nodes [libs/langchain_v1/langchain/agents/factory.py:1-72]().

Title: "AgentExecutionGraphArchitecture"
```mermaid
graph TD
    NL["UserInput"] --> AGF["create_agent"]
    AGF --> SG["StateGraph"]
    SG --> MC["ModelCallAndWrapModelCall"]
    SG --> TN["ToolNode"]
    MC --> LLM["BaseChatModel"]
    TN --> BT["BaseTool"]
```
Sources: [libs/langchain_v1/langchain/agents/factory.py:30-36](), [libs/langchain_v1/langchain/agents/middleware/types.py:20-30]()

---

## 3.1. Agent Factory and Structured Output

The `create_agent` factory function is the primary interface for creating agents with middleware support [libs/langchain_v1/langchain/agents/factory.py:1-72](). It compiles a `StateGraph` that manages the interaction between the chat model and multiple tools, maintaining conversation state and handling runtime context like checkpointers and stores.

Structured output support is a key feature [libs/langchain_v1/langchain/agents/structured_output.py:29-104](). By specifying a `response_format`, users can enforce strong validation and structured parsing of model outputs into target schemas such as Pydantic models, dataclasses, TypedDicts, or JSON schemas. Under the hood, the factory adapts the model and tools to either use provider-native structured output or a tool-calling strategy where structured output is handled as tool calls validated against the provided schema.

For an in-depth guide on graph construction, agent state schema, response formats, runtime injection, and direct return modes, see the child page: [Agent Factory and Structured Output](#3.1).

Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/structured_output.py:29-104]()

---

## 3.2. Middleware Framework

The `langchain_v1` middleware system allows modular extension and interception of agent behavior at both the model call and tool call stages [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](). Middleware components subclass `AgentMiddleware` and register hooks using decorators such as `wrap_model_call` and `wrap_tool_call`. These hooks intercept calls, allowing transformations, augmentations, retries, error handling, and more.

Title: "MiddlewareCallStackComposition"
```mermaid
graph LR
    MR["ModelRequest"] --> OMW["OuterMiddlewareWrapModelCall"]
    OMW --> IMW["InnerMiddlewareWrapModelCall"]
    IMW --> LLMCall["BaseChatModelCall"]
    LLMCall --> MRsp["ModelResponse"]
```
Sources: [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](), [libs/langchain_v1/langchain/agents/middleware/__init__.py:1-100](), [libs/langchain_v1/langchain/agents/middleware/todo.py:1-144]()

Several middleware implementations provide sophisticated capabilities, including context summarization (`SummarizationMiddleware`), task planning (`TodoListMiddleware`), dynamic tool selection (`LLMToolSelectorMiddleware`), model fallbacks (`ModelFallbackMiddleware`), and PII redaction (`PIIMiddleware`).

For detailed documentation on middleware types, hook configurations, specializations, composition patterns, and contextual state management, see [Middleware Framework](#3.2).

Sources: [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](), [libs/langchain_v1/langchain/agents/middleware/__init__.py:1-100]()

---

## 3.3. Tool Node and Model/Embedding Initialization

Within the compiled agent execution graph, tools are represented as `ToolNode` instances [libs/langchain_v1/langchain/agents/factory.py:30-36](). These nodes handle execution semantics including argument injection, async dispatch, tool call lifecycle management, and error transformation into structured `ToolMessage` objects.

Title: "ToolExecutionSemantics"
```mermaid
graph LR
    TN["ToolNode"] --> BT["BaseTool"]
    BT --> TR["ToolExecutionResult"]
    TR --> TM["ToolMessage"]
```
Sources: [libs/langchain_v1/langchain/agents/factory.py:30-36](), [libs/langchain_v1/langchain/agents/middleware/todo.py:1-23]()

In parallel, `langchain_v1` unifies model and embedding initialization via functions like `init_chat_model` [libs/langchain_v1/langchain/agents/factory.py:71-72]() and core initialization patterns. These factory utilities abstract over underlying providers and configurations, harmonizing model instantiation across platforms.

For comprehensive implementation details on tool node semantics and unified initialization utilities, see [Tool Node and Model/Embedding Initialization](#3.3).

Sources: [libs/langchain_v1/langchain/agents/factory.py:71-72]()

---

### Summary Table of Main Concepts

| Component                 | Role and Description                                                                                  | Code References                                |
|---------------------------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------|
| `create_agent`            | Factory to create agents; builds StateGraph with integrated middleware and tool nodes.               | `libs/langchain_v1/langchain/agents/factory.py` |
| `StateGraph`              | Graph execution engine managing states, transitions, and runnable components like models/tools.      | `libs/langchain_v1/langchain/agents/factory.py` |
| `AgentMiddleware`         | Base class and hook decorators for intercepting model and tool calls; composable middleware layers. | `libs/langchain_v1/langchain/agents/middleware/types.py` |
| `ToolNode`                | Node representing tool execution including argument injection and error handling.                    | `libs/langchain_v1/langchain/agents/factory.py` |
| `init_chat_model`         | Unified factory function initializing chat models with provider configuration abstractions.          | `libs/langchain_v1/langchain/chat_models/__init__.py` |
| Structured Output Support | Enables validation and parsing of model outputs into schemas (Pydantic, dataclasses, TypedDicts).   | `libs/langchain_v1/langchain/agents/structured_output.py` |

Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/middleware/types.py:43-66]()

---

## Bridging Natural Language Space to Code Entities

Title: "NaturalLanguageToCodeEntityMapping"
```mermaid
graph TD
    NLU["UserInputIntent"] --> AgentFactory["create_agent"]
    AgentFactory --> GraphExec["StateGraphExecution"]
    GraphExec --> MiddlewareWrap["MiddlewareHooks"]
    MiddlewareWrap --> ModelCallHandler["WrapModelCallAndModelRequest"]
    MiddlewareWrap --> ToolCallHandler["WrapToolCallAndToolCallRequest"]
    ModelCallHandler --> ChatModel["BaseChatModel"]
    ToolCallHandler --> ToolNodeExec["ToolNodeExecution"]
    ToolNodeExec --> BaseTool["BaseTool"]
    BaseTool --> ToolAction["ToolInvocationAndResponse"]
```
Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/middleware/types.py:43-66]()

Title: "MiddlewareInterfaceAndDecoratorRouting"
```mermaid
graph LR
    AgentMiddlewareInterface["AgentMiddleware"] --> WrapModelCallHook["WrapModelCallDecorator"]
    AgentMiddlewareInterface --> WrapToolCallHook["WrapToolCallDecorator"]
    WrapModelCallHook --> MiddlewareComposition["MiddlewareCompositionLogic"]
    MiddlewareComposition --> ModelCallExecution["ModelCallExecution"]
    WrapToolCallHook --> ToolCallExecution["ToolCallExecution"]
    MiddlewareComposition --> TracePolicy["TracePolicySupport"]
```
Sources: [libs/langchain_v1/langchain/agents/middleware/types.py:43-66](), [libs/langchain_v1/langchain/agents/middleware/_trace_policy.py:1-50]()

---

# Summary

`langchain_v1` represents a modern, extensible approach to building agents powered by state graph execution and middleware. The unified `create_agent` factory simplifies agent setup while enabling rich structured output parsing and flexible runtime injection. The middleware system provides powerful interception points for runtime behaviors, safety, editing, and tool orchestration.

For detailed guidance on each feature, consult the child pages linked above:
- [Agent Factory and Structured Output](#3.1)
- [Middleware Framework](#3.2)
- [Tool Node and Model/Embedding Initialization](#3.3)

Sources: [libs/langchain_v1/langchain/agents/factory.py:1-72](), [libs/langchain_v1/langchain/agents/middleware/types.py:43-66]()

---

# Page: Agent Factory and Structured Output

# Agent Factory and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/factory.py](libs/langchain_v1/langchain/agents/factory.py)
- [libs/langchain_v1/langchain/agents/middleware/__init__.py](libs/langchain_v1/langchain/agents/middleware/__init__.py)
- [libs/langchain_v1/langchain/agents/middleware/context_editing.py](libs/langchain_v1/langchain/agents/middleware/context_editing.py)
- [libs/langchain_v1/langchain/agents/middleware/todo.py](libs/langchain_v1/langchain/agents/middleware/todo.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_selection.py](libs/langchain_v1/langchain/agents/middleware/tool_selection.py)
- [libs/langchain_v1/langchain/agents/middleware/types.py](libs/langchain_v1/langchain/agents/middleware/types.py)
- [libs/langchain_v1/langchain/agents/structured_output.py](libs/langchain_v1/langchain/agents/structured_output.py)
- [libs/langchain_v1/tests/cassettes/test_inference_to_native_output[False].yaml.gz](libs/langchain_v1/tests/cassettes/test_inference_to_native_output[False].yaml.gz)
- [libs/langchain_v1/tests/cassettes/test_inference_to_native_output[True].yaml.gz](libs/langchain_v1/tests/cassettes/test_inference_to_native_output[True].yaml.gz)
- [libs/langchain_v1/tests/cassettes/test_inference_to_tool_output[False].yaml.gz](libs/langchain_v1/tests/cassettes/test_inference_to_tool_output[False].yaml.gz)
- [libs/langchain_v1/tests/cassettes/test_inference_to_tool_output[True].yaml.gz](libs/langchain_v1/tests/cassettes/test_inference_to_tool_output[True].yaml.gz)
- [libs/langchain_v1/tests/cassettes/test_strict_mode[False].yaml.gz](libs/langchain_v1/tests/cassettes/test_strict_mode[False].yaml.gz)
- [libs/langchain_v1/tests/cassettes/test_strict_mode[True].yaml.gz](libs/langchain_v1/tests/cassettes/test_strict_mode[True].yaml.gz)
- [libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_agent.ambr](libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_agent.ambr)
- [libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_decorators.ambr](libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_decorators.ambr)
- [libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_return_direct_graph.ambr](libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_return_direct_graph.ambr)
- [libs/langchain_v1/tests/unit_tests/agents/test_agent_name.py](libs/langchain_v1/tests/unit_tests/agents/test_agent_name.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_create_agent_tool_validation.py](libs/langchain_v1/tests/unit_tests/agents/test_create_agent_tool_validation.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_fetch_last_ai_and_tool_messages.py](libs/langchain_v1/tests/unit_tests/agents/test_fetch_last_ai_and_tool_messages.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py](libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_kwargs_tool_runtime_injection.py](libs/langchain_v1/tests/unit_tests/agents/test_kwargs_tool_runtime_injection.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format_integration.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format_integration.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_responses_spec.py](libs/langchain_v1/tests/unit_tests/agents/test_responses_spec.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_return_direct_graph.py](libs/langchain_v1/tests/unit_tests/agents/test_return_direct_graph.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py](libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py](libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_subagent_streaming.py](libs/langchain_v1/tests/unit_tests/agents/test_subagent_streaming.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_system_message.py](libs/langchain_v1/tests/unit_tests/agents/test_system_message.py)
- [libs/langchain_v1/tests/unit_tests/agents/utils.py](libs/langchain_v1/tests/unit_tests/agents/utils.py)

</details>



## Purpose and Scope

This page provides a detailed technical overview of agent construction and structured output handling in the `libs/langchain_v1` package, specifically focusing on the `create_agent` factory, state schemas, typed response formats, runtime injection, and the `return_direct` feature.

The core topics covered include:
- The construction of the LangGraph execution graph by `create_agent` [libs/langchain_v1/langchain/agents/factory.py:30-72]().
- The design and extension of agent state via typed schemas (`AgentState`, `InputAgentState`, `state_schema`) [libs/langchain_v1/langchain/agents/middleware/types.py:87-194](), [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py:38-130]().
- The typing, validation, and parsing of structured outputs using strategy classes like `ToolStrategy`, `ProviderStrategy`, and `AutoStrategy` [libs/langchain_v1/langchain/agents/structured_output.py:64-205]().
- The runtime injection mechanism (`ToolRuntime`) enabling tools to access execution context [libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py:36-83]().
- The semantics and handling of `return_direct` tools that short-circuit normal execution [libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py:1-50]().

Sources:  
- `libs/langchain_v1/langchain/agents/factory.py` [libs/langchain_v1/langchain/agents/factory.py:1-2164]()  
- `libs/langchain_v1/langchain/agents/middleware/types.py` [libs/langchain_v1/langchain/agents/middleware/types.py:1-2201]()  
- `libs/langchain_v1/langchain/agents/structured_output.py` [libs/langchain_v1/langchain/agents/structured_output.py:1-473]()  
- `libs/langchain_v1/tests/unit_tests/agents/test_response_format.py` [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py:1-205]()  
- `libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py` [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py:1-224]()  
- `libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py` [libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py:1-183]()  
- `libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py` [libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py:1-50]()  

---

## `create_agent` Graph Construction and Architecture

The `create_agent` function builds an agent as a LangGraph `StateGraph` that orchestrates the execution flow, including middleware hooks, language model calls, tool invocations, and flow control [libs/langchain_v1/langchain/agents/factory.py:30-72](). It composes the execution graph from several core components:

- **Model node**: Runs the primary language model invocation wrapped by model middleware (`wrap_model_call`) [libs/langchain_v1/langchain/agents/factory.py:104-122]().
- **Tool node**: Executes tool calls from the model output, wrapped by tool middleware (`wrap_tool_call`) [libs/langchain_v1/langchain/agents/middleware/types.py:65]().
- **Middleware hooks**: Inserted invocation nodes for `before_agent`, `before_model`, `after_model`, and `after_agent` phases [libs/langchain_v1/langchain/agents/middleware/types.py:58-61]().
- **Conditional routing**: Checks if the model produced tool calls, routing either to the tool node or finishing execution [libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_agent.ambr:9-24]().

Title: "Agent Graph Construction Code Entity Flow (`create_agent` to `StateGraph`)"
```mermaid
graph TD
    START["__start__"] --> BeforeAgent["AgentMiddleware.before_agent"]
    BeforeAgent --> BeforeModel["AgentMiddleware.before_model"]
    BeforeModel --> ModelCall["model (wrap_model_call)"]
    ModelCall --> HasToolCalls{"Tool calls present?"}
    HasToolCalls -- "Yes" --> ToolNodeExec["tools (ToolNode / wrap_tool_call)"]
    ToolNodeExec --> AfterModel["AgentMiddleware.after_model"]
    HasToolCalls -- "No" --> AfterAgent["AgentMiddleware.after_agent"]
    AfterModel --> AfterAgent
    AfterAgent --> END["__end__"]
```
Sources:  
- `libs/langchain_v1/langchain/agents/factory.py` [libs/langchain_v1/langchain/agents/factory.py:30-72]()  
- `libs/langchain_v1/langchain/agents/middleware/types.py` [libs/langchain_v1/langchain/agents/middleware/types.py:58-65]()  
- `libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_agent.ambr` [libs/langchain_v1/tests/unit_tests/agents/__snapshots__/test_middleware_agent.ambr:9-24]()  

---

## State Schemas and Extension (`AgentState`, `InputAgentState`, `state_schema`)

Agent state encapsulates the current conversational and execution context in a strongly typed dictionary adhering to the `AgentState` interface [libs/langchain_v1/langchain/agents/middleware/types.py:44](). Users can extend it with custom fields to track additional data through `state_schema` when creating agents [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py:38-53]().

- `AgentState`: The base mutable state dictionary containing conversation messages and metadata [libs/langchain_v1/langchain/agents/middleware/types.py:44]().
- `InputAgentState`: The input-bound schema accepted by the agent's `invoke()` or `stream()` methods, representing user-supplied initial state [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py:44-46]().
- `state_schema` argument: Allows passing a custom subclass of `AgentState` or pure `TypedDict`s to merge user fields with middleware state [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py:130-159]().

Title: "State Schema Merging Architecture (`InputAgentState` to `AgentState`)"
```mermaid
graph TD
    InputState["InputAgentState subclass"] --> GraphInit["CompiledStateGraph via create_agent"]
    MiddlewareState["AgentMiddleware.state_schema"] --> GraphInit
    GraphInit --> MergedState["Merged AgentState dictionary"]
```
Sources:  
- `libs/langchain_v1/langchain/agents/middleware/types.py` [libs/langchain_v1/langchain/agents/middleware/types.py:44-52]()  
- `libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py` [libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py:38-130]()  

---

## Structured Output and Response Formats (`response_format`, `ToolStrategy`, `ProviderStrategy`, `AutoStrategy`)

`create_agent` supports a `response_format` parameter that enforces strong typing and structured schema validation on model outputs [libs/langchain_v1/langchain/agents/factory.py:60-70](). 

Three major strategies handle response formats:
- `ProviderStrategy`: Uses native provider structured output features where available [libs/langchain_v1/langchain/agents/structured_output.py:64-67]().
- `ToolStrategy`: Binds the response schema as a tool and parses the resulting tool call [libs/langchain_v1/langchain/agents/structured_output.py:196-205]().
- `AutoStrategy`: Dynamically detects whether to use provider-native features or tool strategies based on model profiles and fallbacks [libs/langchain_v1/langchain/agents/factory.py:61]().

Title: "Structured Output Strategy Resolution (`_SchemaSpec` and Parsing)"
```mermaid
graph TD
    RespParam["response_format param"] --> SchemaSpec["_SchemaSpec analysis"]
    SchemaSpec --> StrategyMatch{Select Strategy}
    StrategyMatch -- "Provider Strategy" --> ProviderStrat["ProviderStrategyBinding"]
    StrategyMatch -- "Tool Strategy" --> ToolStrat["ToolStrategy"]
    StrategyMatch -- "Auto Strategy" --> AutoStrat["AutoStrategy"]
    ProviderStrat --> ParseSchema["_parse_with_schema"]
    ToolStrat --> ParseSchema
    AutoStrat --> ParseSchema
```
Sources:  
- `libs/langchain_v1/langchain/agents/structured_output.py` [libs/langchain_v1/langchain/agents/structured_output.py:60-205]()  
- `libs/langchain_v1/langchain/agents/factory.py` [libs/langchain_v1/langchain/agents/factory.py:60-70]()  

---

## Runtime Injection (`ToolRuntime`, `InjectedState`, `InjectedStore`)

To facilitate tool implementations that need rich access to execution context without polluting function signatures, `create_agent` supports runtime injection via special types and annotations [libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py:36-51]().

Title: "Runtime Injection Architecture (`ToolRuntime` Entity Binding)"
```mermaid
graph TD
    ToolCallReq["Tool Execution Request"] --> RuntimeBinder["ToolRuntime Injector"]
    RuntimeBinder --> ToolRuntimeInstance["ToolRuntime"]
    RuntimeBinder --> InjectedStateInstance["InjectedState"]
    RuntimeBinder --> InjectedStoreInstance["InjectedStore"]
    ToolRuntimeInstance --> ToolFn["Tool Function (@tool)"]
```
Sources:  
- `libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py` [libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py:36-83]()  

---

## `return_direct` and Specialized Execution Semantics

Tools marked with `return_direct=True` are designed to immediately terminate the agent's reasoning loop and return the tool's output as the final agent response, bypassing subsequent model calls or middleware [libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py:1-50]().

Sources:  
- `libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py` [libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py:1-50]()

---

# Summary

This section covered `create_agent` graph construction, state schema extensions, response format parsing strategies, runtime context injection via `ToolRuntime`, and `return_direct` short-circuiting semantics.

# References
- `libs/langchain_v1/langchain/agents/factory.py`  
- `libs/langchain_v1/langchain/agents/middleware/types.py`  
- `libs/langchain_v1/langchain/agents/structured_output.py`  
- `libs/langchain_v1/tests/unit_tests/agents/test_response_format.py`  
- `libs/langchain_v1/tests/unit_tests/agents/test_state_schema.py`  
- `libs/langchain_v1/tests/unit_tests/agents/test_injected_runtime_create_agent.py`  
- `libs/langchain_v1/tests/unit_tests/agents/test_return_direct_spec.py`

---

# Page: Middleware Framework

# Middleware Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/factory.py](libs/langchain_v1/langchain/agents/factory.py)
- [libs/langchain_v1/langchain/agents/middleware/__init__.py](libs/langchain_v1/langchain/agents/middleware/__init__.py)
- [libs/langchain_v1/langchain/agents/middleware/context_editing.py](libs/langchain_v1/langchain/agents/middleware/context_editing.py)
- [libs/langchain_v1/langchain/agents/middleware/model_fallback.py](libs/langchain_v1/langchain/agents/middleware/model_fallback.py)
- [libs/langchain_v1/langchain/agents/middleware/todo.py](libs/langchain_v1/langchain/agents/middleware/todo.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_selection.py](libs/langchain_v1/langchain/agents/middleware/tool_selection.py)
- [libs/langchain_v1/langchain/agents/middleware/types.py](libs/langchain_v1/langchain/agents/middleware/types.py)
- [libs/langchain_v1/langchain/agents/structured_output.py](libs/langchain_v1/langchain/agents/structured_output.py)
- [libs/langchain_v1/tests/unit_tests/agents/any_str.py](libs/langchain_v1/tests/unit_tests/agents/any_str.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_composition.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_composition.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_decorators.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_decorators.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_dynamic_tools.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_dynamic_tools.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_framework.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_framework.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_tools.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_tools.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_model_call_state_update.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_model_call_state_update.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_context_editing.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_context_editing.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_fallback.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_fallback.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_todo.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_todo.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_responses.py](libs/langchain_v1/tests/unit_tests/agents/test_responses.py)

</details>



## Purpose and Scope

The Middleware Framework in `langchain_v1` introduces a flexible pluggable layer for intercepting and modifying agent executions built on the LangGraph runtime [libs/langchain_v1/langchain/agents/factory.py:1-90](). This layer is designed around the `AgentMiddleware` base type [libs/langchain_v1/langchain/agents/middleware/types.py:42-66](), enabling developers to extend and customize agent behavior without deeply modifying existing agent logic.

Middleware instances can transform model requests, filter or emulate tool calls, enforce safety and retry policies, adjust agent context dynamically, and perform various cross-cutting concerns such as tool selection or context summarization.

This page provides a conceptual overview of middleware types, core interception hooks (`wrap_model_call` and `wrap_tool_call`), middleware composition mechanics, and decorator utilities for middleware functions.

For detailed, concrete middleware implementations, consult the dedicated child pages:
- [Context Management Middleware](#3.2.1) — Covers summarization, context editing, todo lists, tool selection, model fallback, and PII redaction.
- [Safety, Limits and Retry Middleware](#3.2.2) — Covers human-in-the-loop, shell execution policies, call limits, retries, and tool error handling.

Sources:
- `libs/langchain_v1/langchain/agents/factory.py:1-90`
- `libs/langchain_v1/langchain/agents/middleware/types.py:1-66`
- `libs/langchain_v1/langchain/agents/middleware/__init__.py:1-50`

---

## Middleware Types and Core Hooks

Middleware in LangChain agents implements interceptors for both model calls (`wrap_model_call`) and tool invocations (`wrap_tool_call`), enabling augmentation of both levels.

### Key Middleware Hooks

- **`wrap_model_call(request, handler)`**  
  This hook intercepts an agent's outgoing model call encapsulated in a `ModelRequest` instance, which includes messages, system prompts, tools, and other metadata [libs/langchain_v1/langchain/agents/middleware/types.py:88-157](). Middleware can modify this `ModelRequest`, inject or remove tools, adjust messages, or transform the response format before invoking the next middleware or the model itself [libs/langchain_v1/langchain/agents/factory.py:104-123]().

- **`wrap_tool_call(request, handler)`**  
  This hook intercepts a tool execution request, represented by a `ToolCallRequest`, allowing middleware to inspect or replace the execution, modify arguments, or capture outputs for tracing or emulation [libs/langchain_v1/langchain/agents/middleware/types.py:27-60]().

The agent's execution lifecycle traverses these middleware layers in order, effectively creating an onion-like wrapping structure around model and tool calls.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentInvocation"]
    end
    subgraph "MiddlewareLayer"
        B["AgentMiddleware.wrap_model_call"]
        C["AgentMiddleware.wrap_tool_call"]
    end
    subgraph "CodeEntitySpace"
        D["ModelRequest"]
        E["BaseChatModel"]
        F["ModelResponse"]
        G["ToolCallRequest"]
        H["ToolNode"]
    end

    A --> B
    B --> D
    D --> E
    E --> F
    F --> C
    C --> G
    G --> H
```
*Figure 1: High-level flow from agent invocation through core middleware hooks to model and tool code entities.*

Sources:
- `libs/langchain_v1/langchain/agents/middleware/types.py:27-66, 88-157`
- `libs/langchain_v1/langchain/agents/factory.py:74-123`

---

## Middleware Composition and Decorators

### Composition

Multiple middleware provided to an agent compose in an onion-like pattern, where the innermost middleware runs first and the outermost last [libs/langchain_v1/langchain/agents/factory.py:74-90](). This means each middleware wraps calls to the next middleware's handler, allowing pre- and post-processing.

Internally, composition aggregates the `wrap_model_call` methods into a single composed handler accumulating side effects such as state changes and commands across layers. This enables complex cross-cutting logic to be built modularly.

### Decorators

Besides explicit subclass-based middleware, LangChain provides decorators to easily implement common patterns without writing full classes [libs/langchain_v1/langchain/agents/middleware/types.py:58-65]():

- `@before_model` and `@after_model`: Additional logic injected before or after the model is called, respectively.
- `@before_agent` and `@after_agent`: Hooks at the agent input and output boundaries.
- `@dynamic_prompt`: Format system prompts dynamically prior to sending to the model.
- `@wrap_model_call`, `@wrap_tool_call`: Base decorators for directly wrapping model and tool call handlers.

These decorators facilitate lightweight middleware creation and simplify integration into the middleware pipeline.

```mermaid
graph TD
    subgraph "DecoratorSpace"
        BM["before_model"]
        AM["after_model"]
        BA["before_agent"]
        AA["after_agent"]
        DP["dynamic_prompt"]
    end
    subgraph "ClassBasedMiddleware"
        WM["wrap_model_call"]
        WT["wrap_tool_call"]
        AMW["AgentMiddleware"]
        CA["create_agent"]
    end

    BM --> WM
    AM --> WM
    BA --> WM
    AA --> WM
    DP --> WM

    WM --> AMW
    WT --> AMW
    AMW --> CA
```
*Figure 2: How function decorators relate to middleware class methods and agent creation.*

Sources:
- `libs/langchain_v1/langchain/agents/factory.py:74-90`
- `libs/langchain_v1/langchain/agents/middleware/types.py:58-65`

---

## Child Page References

Further detailed middleware implementations and usage scenarios are organized in child pages.

### 3.2.1 Context Management Middleware

This child page covers middleware focused on managing conversation context and tooling:
- **SummarizationMiddleware**: Compresses conversation history to fit token limits using summarization prompts.
- **ContextEditingMiddleware**: Prunes old tool results or messages to control token counts.
- **TodoListMiddleware**: Implements structured planning and tracking of task lists within agent executions.
- **LLMToolSelectorMiddleware**: Dynamically selects relevant tools using smaller LLM calls.
- **ModelFallbackMiddleware**: Provides fallback LLMs in case of failure or limits.
- **PIIMiddleware**: Detects and redacts personally identifiable information (PII) from inputs.

For comprehensive details on these context management features, see [Context Management Middleware](#3.2.1).

### 3.2.2 Safety, Limits and Retry Middleware

This page details middleware ensuring agent robustness, user intervention, and safe execution:
- **HumanInTheLoopMiddleware**: Supports interruption and intervention by human operators.
- **ShellToolMiddleware**: Manages shell command execution policies with sandboxing and redaction rules.
- **ModelCallLimitMiddleware** and **ToolCallLimitMiddleware**: Enforce usage caps on models and tools.
- **ModelRetryMiddleware** and **ToolRetryMiddleware**: Automated retry mechanisms on failure.
- **ToolErrorMiddleware**: Captures and handles errors arising during tool execution.

For usage patterns and configuration of safety, limits, and retry strategies, see [Safety, Limits and Retry Middleware](#3.2.2).

Sources:
- `libs/langchain_v1/langchain/agents/middleware/__init__.py:1-51`

---

# Summary

The Middleware Framework provides a modular and extensible interface layer for LangChain agents to intercept, augment, and transform model and tool calls using `wrap_model_call` and `wrap_tool_call` hooks. It supports flexible composition and function decorators, enabling rich middleware ecosystems to manage context, enforce safety, handle retries, emulate tools, and much more.

Refer to the linked child pages for detailed implementation patterns and middleware plugins.

---

# References and Source Files

- Middleware core and types: `libs/langchain_v1/langchain/agents/middleware/types.py:1-66, 87-157`  
- Middleware entrypoint and exports: `libs/langchain_v1/langchain/agents/middleware/__init__.py:1-51`  
- Agent factory with middleware support: `libs/langchain_v1/langchain/agents/factory.py:1-90`

---

# Page: Context Management Middleware

# Context Management Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/middleware/_retry.py](libs/langchain_v1/langchain/agents/middleware/_retry.py)
- [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py](libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py)
- [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py](libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py)
- [libs/langchain_v1/langchain/agents/middleware/model_retry.py](libs/langchain_v1/langchain/agents/middleware/model_retry.py)
- [libs/langchain_v1/langchain/agents/middleware/pii.py](libs/langchain_v1/langchain/agents/middleware/pii.py)
- [libs/langchain_v1/langchain/agents/middleware/summarization.py](libs/langchain_v1/langchain/agents/middleware/summarization.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py](libs/langchain_v1/langchain/agents/middleware/tool_emulator.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_retry.py](libs/langchain_v1/langchain/agents/middleware/tool_retry.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_overrides.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_overrides.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_model_call.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_model_call.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_tool_call.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_wrap_tool_call.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_call_limit.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_call_limit.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_retry.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_retry.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_call_limit.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_call_limit.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_emulator.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_emulator.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_retry.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_retry.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py](libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py](libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py)

</details>



## Purpose and Scope

This document specifies the technical architecture and implementation details of the context management middleware subsystem in the `langchain_v1` package (`libs/langchain_v1/langchain/agents/middleware/`) [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). The context management middleware suite encompasses modules for conversation summarization, context editing, todo list handling, dynamic tool selection, model fallback, and sensitive information (PII) redaction [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35]().

These middleware intercept key agent lifecycle hooks (such as `before_model`, `wrap_model_call`, and `wrap_tool_call`) as well as manipulate streaming protocol events via `StreamTransformer` implementations [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115](). Their coordinated functions include regulating conversation length, redacting sensitive data in-flight, pruning or emulating available tools, isolating auxiliary internal model calls from public telemetry, and adapting model invocation requests depending on runtime conditions [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]().

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](), [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35]()

---

## 1. Summarization Middleware (`SummarizationMiddleware`)

The summarization middleware manages conversation history length by monitoring token usage [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). When conversation length surpasses a configured threshold (`trigger`), it compresses older messages into a structured AI-generated summary [libs/langchain_v1/langchain/agents/middleware/summarization.py:43-88](). This summary replaces obsolete conversation segments, preserving a configurable amount of recent context [libs/langchain_v1/langchain/agents/middleware/summarization.py:101-103]().

### Implementation and Data Flow

`SummarizationMiddleware` is implemented in `libs/langchain_v1/langchain/agents/middleware/summarization.py` [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). It registers as an agent middleware component and hooks into the agent runtime via the `before_model` lifecycle method to decide if summarization should trigger [libs/langchain_v1/langchain/agents/middleware/summarization.py:31-38]().

Title: SummarizationMiddleware Lifecycle Data Flow
```mermaid
graph TD
    A["AgentStateMessages"] --> B["CountTokensUsingTokenCounter"]
    B --> C{"IsTokenCountGreaterThanTriggerThreshold"}
    C -->|No| D["ReturnNoneNoSummarization"]
    C -->|Yes| E["PartitionMessagesToSummarizeAndPreserved"]
    E --> F["PreparePromptWithDefaultSummaryPrompt"]
    F --> G["InvokeAuxiliarySummarizationModel"]
    G --> H["ReceiveSummarizedAIMessage"]
    H --> I["ConstructRemoveMessageEvents"]
    I --> J["ReturnPartialAgentStateUpdate"]
```
**Diagram 1: SummarizationMiddleware Lifecycle Data Flow**

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:33-195]()

Key implementation points:
- Uses customizable `trigger` and `keep` configurations to control when summarization activates [libs/langchain_v1/langchain/agents/middleware/summarization.py:125-170]().
- Accepts either a model instance or model name string, supporting lazy initialization via `init_chat_model` [libs/langchain_v1/langchain/agents/middleware/summarization.py:37]().
- Maintains a token counter callable (default uses approximate counting heuristics), with the ability to plug in model-specific counters [libs/langchain_v1/langchain/agents/middleware/summarization.py:19-23]().
- Implements message partitioning logic to select which messages to summarize vs. which are preserved [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]().
- Summarization prompt, `DEFAULT_SUMMARY_PROMPT`, defines structured sections (SESSION INTENT, SUMMARY, ARTIFACTS, NEXT STEPS), enforcing a standardized summary format [libs/langchain_v1/langchain/agents/middleware/summarization.py:43-88]().
- Effects updates on the conversation by creating remove commands to delete old messages and inserting the summary message [libs/langchain_v1/langchain/agents/middleware/summarization.py:10-17]().
- Uses LangGraph `RemoveMessage` primitives for message removal to maintain graph state consistency [libs/langchain_v1/langchain/agents/middleware/summarization.py:15]().

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:33-195](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]()

### Key Classes and Concepts

| Concept | Description | File Reference |
|---|---|---|
| `ContextSize` Union | Type supporting context size specifications via fraction of max tokens, absolute tokens, or number of messages [libs/langchain_v1/langchain/agents/middleware/summarization.py:125-170](). | [libs/langchain_v1/langchain/agents/middleware/summarization.py:125-170]() |
| `DEFAULT_SUMMARY_PROMPT` | The fixed prompt template used for instructing the summarization model with explicit sections to populate [libs/langchain_v1/langchain/agents/middleware/summarization.py:43-88](). | [libs/langchain_v1/langchain/agents/middleware/summarization.py:40-96]() |
| `_partition_messages` method | Internal helper to split messages between those to summarize and those to preserve according to the `keep` parameter count. | [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]() |

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:40-195](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_summarization.py:184-193]()

---

## 2. PII Redaction and Safety Middleware (`PIIMiddleware`)

The PII middleware continuously scans conversational messages, tool inputs/outputs, and state snapshots to detect and redact sensitive personally identifiable information (PII) such as emails, credit cards, IP addresses, MAC addresses, and URLs [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35]().

### Detection and Redaction Engine

PII detection combines regex-based scanning with semantic validations (e.g., Luhn checksum for credit cards) implemented in the `_redaction.py` module [libs/langchain_v1/langchain/agents/middleware/_redaction.py:1-45](). Identified instances generate `PIIMatch` records which the middleware then applies configured redaction strategies to [libs/langchain_v1/langchain/agents/middleware/_redaction.py:12-23]().

Title: PII Detection and Redaction Pipeline
```mermaid
graph TD
    A["InputTextContent"] --> B["PIIDetectorFunctions"]
    B --> C["detect_email"]
    B --> D["detect_credit_card"]
    B --> E["detect_ip"]
    B --> F["detect_mac_address"]
    B --> G["detect_url"]
    C & D & E & F & G --> H["ListOfPIIMatchObjects"]
    H --> I["ApplySelectedRedactionStrategies"]
```
**Diagram 2: PII Detection and Redaction Pipeline**

Sources: [libs/langchain_v1/langchain/agents/middleware/pii.py:1-35](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py:33-43]()

### Streaming Redaction Transformer: `_PIIStreamTransformer`

- Implemented in `libs/langchain_v1/langchain/agents/middleware/pii.py`, `_PIIStreamTransformer` subclasses LangGraph’s `StreamTransformer` [libs/langchain_v1/langchain/agents/middleware/pii.py:50-63]().
- It intercepts protocol events of types `messages`, `tools`, and `values` in flight, mutating the streamed content blocks by applying redaction to sensitive data before downstream processing [libs/langchain_v1/langchain/agents/middleware/pii.py:65-115]().
- Maintains a sliding buffer per `(run_id, content_block_index)` keyed partition to handle PII patterns that span across chunk boundaries, using a configurable trailing buffer size (`_DEFAULT_STREAM_LOOKBACK`, default 128 characters) [libs/langchain_v1/langchain/agents/middleware/pii.py:39-84]().
- Handles and redacts PII in tool inputs, tool output deltas, and conversation message streams, ensuring no sensitive data leaks into logs or external telemetry [libs/langchain_v1/langchain/agents/middleware/pii.py:90-170]().

Sources: [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115]()

---

## 3. Tool Selection and Emulation Middleware

This collection of middleware components manages the set of tools available to models dynamically, either restricting tools based on selection models or emulating tool execution responses using dedicated language models for testing and fault tolerance [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]().

### Tool Emulation: `LLMToolEmulator`

`LLMToolEmulator` middleware intercepts calls to configured tools and substitutes actual tool execution with generated responses from an auxiliary language model [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]().

Title: Tool Emulation Middleware Execution Flow
```mermaid
graph TD
    A["ToolCallRequest"] --> B{"ShouldEmulateTool"}
    B -->|No| C["ExecuteToolNormallyViaHandler"]
    B -->|Yes| D["FormPromptWithToolDetails"]
    D --> E["InvokeEmulatorLLMModel"]
    E --> F["ReturnToolMessageWithEmulatedOutput"]
```
**Diagram 3: Tool Emulation Middleware Execution Flow**

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]()

- Initialized with an optional list of tools to emulate (by name or instance). When the list is `None`, all tools are emulated [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:80-121]().
- Uses a configurable emulator LLM model, defaulting to `anthropic:claude-sonnet-4-5-20250929` [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:26-144]().
- Applies `InternalCallTransformer` to mark these auxiliary emulator calls as internal, preventing pollution of public message logs [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:73-78]().
- If a non-emulated tool call is encountered, the middleware defers execution to the original handler unmodified [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:145-167]().

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]()

### Dynamic Tool Selection: `LLMToolSelectorMiddleware`

This middleware dynamically filters the active toolset before the primary model invocation by running a lightweight selection policy or model [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172](). It tailors which tools are exposed to the main model based on the current conversational context or state.

- Fine-grained tool pruning supports improved performance and relevance by hiding unnecessary or irrelevant tools at runtime [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]().
- Tested via unit test implementations in `tests/unit_tests/agents/middleware/implementations/test_tool_selection.py` [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]().

Sources: [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]()

---

## 4. Model Fallback Middleware (`ModelRetryMiddleware`)

The `ModelRetryMiddleware` enables retrying alternate language models transparently if the primary model fails or returns unhandled exceptions [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-28](). This middleware is primarily focused on retrying the *same* model call, but its `on_failure` parameter can be configured to raise an error, which could then be caught by an external fallback mechanism [libs/langchain_v1/langchain/agents/middleware/model_retry.py:162-170]().

- It supports configurable `max_retries`, `retry_on` exception types, and exponential backoff parameters (`backoff_factor`, `initial_delay`, `max_delay`, `jitter`) [libs/langchain_v1/langchain/agents/middleware/model_retry.py:135-144]().
- The `wrap_model_call` method intercepts model invocations, retrying them if an exception matching `retry_on` occurs [libs/langchain_v1/langchain/agents/middleware/model_retry.py:200-208]().
- On exhaustion of retries, `on_failure` dictates behavior: `'continue'` (return an error message), `'error'` (re-raise the exception), or a custom callable to format the error [libs/langchain_v1/langchain/agents/middleware/model_retry.py:162-170]().

Sources: [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-28](), [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_model_retry.py:100-111]()

---

## 5. Internal Call Suppression (`InternalCallTransformer`)

Middleware that makes auxiliary model invocations (such as for summarization, tool emulation, or tool selection) must isolate these internal calls from the public event log and message history streams [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().

### Implementation Details

- `InternalCallTransformer` is a LangGraph `StreamTransformer` registered before built-in transformers to intercept `messages` events [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().
- It checks for the presence of internal call metadata tags inserted using `internal_call_metadata()` [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:32-35]().
- Events tagged as internal calls are dropped from the `run.messages` projection and raw event logs, preventing these intermediate calls from polluting user-visible history or telemetry [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().

Title: Internal Call Suppression Pipeline
```mermaid
graph TD
    A["AuxiliaryModelCallFromMiddleware"] --> B["AttachInternalCallMetadata"]
    B --> C["InternalCallTransformerProcess"]
    C --> D{"IsCallTaggedAsInternal"}
    D -->|Yes| E["DropEventFromLogs"]
    D -->|No| F["ForwardEventUnchanged"]
```
**Diagram 4: Internal Call Suppression Pipeline**

Sources: [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]()

- Registered only when context management middleware components require it, ensuring minimal overhead [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:73-78]().
- Supports telemetry hygiene by cleanly isolating internal LLM invocations [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]().

Sources: [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]()

---

## Summary Table of Middleware Components

| Middleware | Purpose | Key Classes / Functions | File Location |
|---|---|---|---|
| `SummarizationMiddleware` | Compress conversation history by summarizing when token/message limits exceeded | `SummarizationMiddleware`, `DEFAULT_SUMMARY_PROMPT`, `_partition_messages` | libs/langchain_v1/langchain/agents/middleware/summarization.py |
| `PIIMiddleware` | Detect and redact sensitive personal data in streamed messages and state | `_PIIStreamTransformer`, redaction detectors (`detect_email`, `detect_credit_card` etc.) | libs/langchain_v1/langchain/agents/middleware/pii.py |
| `LLMToolEmulator` | Emulate tool responses via auxiliary LLM calls during testing or selective tool invocation | `LLMToolEmulator.wrap_tool_call`, uses `InternalCallTransformer` | libs/langchain_v1/langchain/agents/middleware/tool_emulator.py |
| `LLMToolSelectorMiddleware` | Dynamically select/narrow available tools based on context and policies | Model selection logic tested in unit tests | libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py |
| `ModelRetryMiddleware` | Retry LLM model calls on failure with configurable backoff | `ModelRetryMiddleware.wrap_model_call`, `should_retry_exception` | libs/langchain_v1/langchain/agents/middleware/model_retry.py |
| `InternalCallTransformer` | Suppress internal auxiliary LLM call events from public message logs | `InternalCallTransformer.process`, `internal_call_metadata` | libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py |

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-195](), [libs/langchain_v1/langchain/agents/middleware/pii.py:1-115]()

---

## Detailed Data Flow: Bridging Natural Language Space to Code Entities

Title: Natural Language Space to Code Entities - Summarization and Model Retry
```mermaid
graph LR
    NL["NaturalLanguageInput"] --> Summarize["SummarizationMiddleware"]
    Summarize --> SummModel["BaseChatModelInvoked"]
    SummModel --> SummaryAI["AIMessageSummarizedContext"]
    SummaryAI --> RemoveOld["RemoveMessageEvents"]
    RemoveOld --> AgentState["AgentStateMessagesUpdated"]

    AgentState --> ModelCall["ModelCall"]
    ModelCall -wrap_model_call-> ModelRetry["ModelRetryMiddleware"]
    ModelRetry -retries-> ModelCaller["BaseChatModelInvoke"]
```
**Diagram 5: Flow from Conversational Input through Summarization and Model Retry**

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:10-195](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:200-208]()

Title: Tool Call Processing and PII Redaction Integration
```mermaid
graph LR
    AgentCall["AgentEvaluatorCallsTool"] --> ToolCall["WrapToolCallLLMToolEmulatorOrReal"]
    ToolCall -->|Emulate| EmuModel["EmulatorBaseChatModel"]
    EmuModel --> ToolResponse["GeneratedToolMessage"]
    ToolCall -->|Real| RunTool["ExecuteActualBaseTool"]
    ToolResponse & RunTool --> AgentResponse["ToolMessageToAgent"]

    AgentResponse --> StateUpdate["AgentStateUpdated"]
    StateUpdate --> PIIRedactor["_PIIStreamTransformerInStream"]
    PIIRedactor --> SanitizedLogs["RedactedPublicLogsAndMessages"]
```
**Diagram 6: Tool Call Processing and PII Redaction Integration**

Sources: [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115](), [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:145-185]()

---

## Closing Notes

The context management middleware suite in `langchain_v1` is designed for extensibility and robustness [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](). By leveraging composable agent middleware, granular stream transformers, and auxiliary model invocations tagged for internal isolation, it provides a rich ecosystem for managing conversation context dynamically while safeguarding privacy and facilitating complex agent workflows [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115]().

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-35](), [libs/langchain_v1/langchain/agents/middleware/pii.py:50-115]()

---

## References

- [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-195]()
- [libs/langchain_v1/langchain/agents/middleware/pii.py:1-170]()
- [libs/langchain_v1/langchain/agents/middleware/tool_emulator.py:29-185]()
- [libs/langchain_v1/langchain/agents/middleware/internal_call_transformer.py:1-108]()
- [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-28]()
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_selection.py:1-172]()

Sources: [libs/langchain_v1/langchain/agents/middleware/summarization.py:1-195]()

---

# Page: Safety, Limits and Retry Middleware

# Safety, Limits and Retry Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain_v1/langchain/agents/middleware/_execution.py](libs/langchain_v1/langchain/agents/middleware/_execution.py)
- [libs/langchain_v1/langchain/agents/middleware/_redaction.py](libs/langchain_v1/langchain/agents/middleware/_redaction.py)
- [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py](libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py)
- [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py](libs/langchain_v1/langchain/agents/middleware/model_call_limit.py)
- [libs/langchain_v1/langchain/agents/middleware/pii.py](libs/langchain_v1/langchain/agents/middleware/pii.py)
- [libs/langchain_v1/langchain/agents/middleware/shell_tool.py](libs/langchain_v1/langchain/agents/middleware/shell_tool.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py](libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py)
- [libs/langchain_v1/tests/integration_tests/agents/middleware/__init__.py](libs/langchain_v1/tests/integration_tests/agents/middleware/__init__.py)
- [libs/langchain_v1/tests/integration_tests/agents/middleware/test_human_in_the_loop_integration.py](libs/langchain_v1/tests/integration_tests/agents/middleware/test_human_in_the_loop_integration.py)
- [libs/langchain_v1/tests/integration_tests/agents/middleware/test_shell_tool_integration.py](libs/langchain_v1/tests/integration_tests/agents/middleware/test_shell_tool_integration.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_internal_call_transformer.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py](libs/langchain_v1/tests/unit_tests/agents/middleware/core/test_transformers.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_human_in_the_loop.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_pii.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_execution_policies.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_execution_policies.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_tool.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_tool.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_backwards_compat.py](libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_backwards_compat.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_typing.py](libs/langchain_v1/tests/unit_tests/agents/middleware_typing/test_middleware_typing.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py](libs/langchain_v1/tests/unit_tests/agents/test_agent_streaming.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py](libs/langchain_v1/tests/unit_tests/agents/test_subagent_transformer.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of safety, execution governance, call limiting, and retry middlewares within the LangGraph-based LangChain v1 agent framework (`libs/langchain_v1/langchain/agents/middleware/`) [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1](). These components ensure controlled execution, human verification, secure environment isolation, resource quota enforcement, and fault-tolerant retry handling for both model and tool interactions.

---

## 1. Human-in-the-Loop Middleware (`HumanInTheLoopMiddleware`)

The `HumanInTheLoopMiddleware` inspects model-generated tool calls and pauses execution using LangGraph's `interrupt()` primitive when actions match pre-configured review rules [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:1](). It enables a human overseer to approve, edit, reject, or respond on behalf of a tool call before its execution, providing an essential safety control to avoid undesired or unsafe operations.

### Architecture and Decision Flow
When an agent generates tool calls (via `AIMessage.tool_calls`), this middleware checks each call against review configurations. If a call matches conditions for human review, execution is suspended and request structures are sent externally using the `interrupt()` system call. This allows external human interventions to be received asynchronously.

The mechanism supports four decision types:
- **approve**: Proceed with the original tool call [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:115-120]().
- **edit**: Replace the tool call's name or arguments with reviewer-specified edits [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:122-133]().
- **reject**: Stop execution of the tool call with optional rejection messages [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:135-148]().
- **respond**: Return a synthetic successful tool message representing a direct human answer, skipping actual execution [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:150-163]().

Title: Human-in-the-Loop Decision Flow
```mermaid
graph TD
    A["AIMessage with ToolCalls"] --> B["HumanInTheLoopMiddleware.after_model"]
    B --> C{"Does ToolCall require HITL?"}
    C -- "Yes" --> D["langgraph.types.interrupt(HITLRequest)"]
    D --> E["Human Reviewer provides HITLResponse"]
    E --> F{"Decision Type?"}
    F -- "approve" --> G["Execute Original Tool Call"]
    F -- "edit" --> H["Replace ToolCall with edited Action"]
    F -- "reject" --> I["Inject rejection ToolMessage into message stream"]
    F -- "respond" --> J["Return synthetic ToolMessage (success with message)"]
    C -- "No" --> G
```
Sources: [libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:1-213]()

---

## 2. Persistent Shell Tool and Execution Policies

The `ShellToolMiddleware` exposes a persistent POSIX shell session as a stateful tool to agents, allowing sequences of shell commands executed within a controlled isolated environment with resource constraints and output redaction [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212](). This facilitates flexible system interactions while preserving agent safety and environment reproducibility.

### Component Architecture: Natural Language to Code Entities

Title: Shell Tool and Policy Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NC1["PersistentTerminalSession"]
        NC2["ExecutionAndResourceIsolationPolicy"]
        NC3["PIIRedactionAndOutputFiltering"]
    end

    subgraph CodeEntitySpace
        CE1["ShellSession"]
        CE2["HostExecutionPolicy_DockerExecutionPolicy_CodexSandboxExecutionPolicy"]
        CE3["RedactionRule_ResolvedRedactionRule"]
        CE4["ShellToolMiddleware"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC1 --> CE4
    NC2 --> CE4
    NC3 --> CE4
```
Sources: [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:28-125](), [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40]()

### ShellSession and Execution Flow
- The `ShellSession` object maintains a shell subprocess launched inside the configured workspace directory [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:125-146]().
- It manages standard input/output streams via threads that asynchronously enqueue text output [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:147-185]().
- Commands are sent sequentially, preserving shell state (e.g., environment variables and current directory).
- The session supports stop, restart, and cleanup lifecycle methods to maintain robust control [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:186-212]().

### Execution Policies
Shell execution dispatch delegates to selected `BaseExecutionPolicy` subclasses implementing environment sandboxing and resource limits:
- **HostExecutionPolicy**: Enforces CPU time and memory limits on the shell subprocess via system calls, ensuring resource capping at OS level [libs/langchain_v1/langchain/agents/middleware/_execution.py:92-110]().
- **DockerExecutionPolicy**: Runs commands inside Docker containers to isolate runtime environments [libs/langchain_v1/langchain/agents/middleware/_execution.py:1-385]().
- **CodexSandboxExecutionPolicy**: Spawns commands inside Codex CLI sandbox, if available [libs/langchain_v1/langchain/agents/middleware/_execution.py:1-385]().

### Redaction Rules
The middleware applies a chain of `RedactionRule` filters that detect sensitive PII patterns in shell outputs (e.g., emails), replacing matches with tagged placeholders prior to returning stdout to agents [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40]().

Sources: [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212](), [libs/langchain_v1/langchain/agents/middleware/_execution.py:92-110](), [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40]()

---

## 3. Call Limit Middlewares

To limit runaway or excessive agent calls, two complementary call limiting middlewares enforce quotas on both tool and model invocations, tracking usage carefully per thread and per agent run.

### 3.1 Tool Call Limit Middleware (`ToolCallLimitMiddleware`)
- Tracks the count of tool calls by tool name and globally, with separate counts persisted for the current thread (`thread_tool_call_count`) and current run (`run_tool_call_count`) [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:36-50]().
- Supports configurable `exit_behavior` on limit breaches:
  - `'continue'`: Block further calls to exceeded tools by returning an error `ToolMessage` but continue running other tools [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:23-33]().
  - `'error'`: Raise a `ToolCallLimitExceededError` exception, halting execution [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:23-33]().
  - `'end'`: Immediately stop the agent, injecting error and AI messages describing limit violation [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:23-33]().

### 3.2 Model Call Limit Middleware (`ModelCallLimitMiddleware`)
- Limits the number of LLM invocation calls during agent execution, tracking `thread_model_call_count` and `run_model_call_count` state keys [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:24-34]().
- Configurable maximum counts and exit behavior (`'end'` or `'error'`) determine if execution gracefully stops with an AI message or throws an exception on breaches [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:94-167]().

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-178](), [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:1-190]()

---

## 4. Retry Middlewares and Error Resilience

Retries provide robustness for transient errors during tool or model calls.

### Component Architecture: Limits and Retries Natural Language to Code Entities

Title: Limits and Retries Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        LNC1["RunQuotaAndThreadCallLimiting"]
        LNC2["TransientFailureRecoveryAndExponentialBackoff"]
    end

    subgraph CodeEntitySpace
        LCE1["ToolCallLimitMiddleware_ModelCallLimitMiddleware"]
        LCE2["ToolRetryMiddleware_ModelRetryMiddleware"]
        LCE3["_retry.calculate_delay_validate_retry_params"]
    end

    LNC1 --> LCE1
    LNC2 --> LCE2
    LNC2 --> LCE3
```
Sources: [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-50](), [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

### General Retry Control Flow

Title: Retry Control Flow
```mermaid
graph TD
    A["CallableRequest"] --> B{"ExceptionRaised?"}
    B -- "No" --> C["ReturnSuccessfulResult"]
    B -- "Yes" --> D["_retry.should_retry_exception"]
    D -- "MatchesRetryOn" --> E{"RetryAttempts < max_retries?"}
    E -- "Yes" --> F["_retry.calculate_delay"]
    F --> G["WaitAsyncSleep"]
    G --> A
    E -- "No" --> H["_retry.on_failure"]
    H -- "continue" --> I["ReturnErrorMessage"]
    H -- "error" --> J["RaiseException"]
    D -- "NoMatch" --> J
```
Sources: [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

### Implementations
- `ToolRetryMiddleware` applies retry logic around tool execution [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:32-131]()
- `ModelRetryMiddleware` applies retry logic around language model invocation [libs/langchain_v1/langchain/agents/middleware/model_retry.py:33-114]()

Sources: [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

---

## Summary Table of Middleware Roles

| Middleware Name | Role | Enforced Limits | Key Classes / Functions |
|---|---|---|---|
| `HumanInTheLoopMiddleware` | Human feedback gate before tool calls | None (conditional interrupt) | `HumanInTheLoopMiddleware`, `interrupt()` |
| `ShellToolMiddleware` | Persistent shell tool with execution policies | Resource/time limits by policy | `ShellSession`, `HostExecutionPolicy`, `DockerExecutionPolicy` |
| `ToolCallLimitMiddleware` | Limits execution count of tool calls | Thread and run call counts | `ToolCallLimitMiddleware`, `ToolCallLimitState` |
| `ModelCallLimitMiddleware` | Limits LLM round-trip calls | Thread and run call counts | `ModelCallLimitMiddleware`, `ModelCallLimitState` |
| `ToolRetryMiddleware` | Retries tool calls on failure | Max retries and backoff | `ToolRetryMiddleware` |
| `ModelRetryMiddleware` | Retries model calls on failure | Max retries and backoff | `ModelRetryMiddleware` |

Sources: [libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212](), [libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-178](), [libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:1-190](), [libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40](), [libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-421](), [libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201]()

---

## Sources

- libs/langchain_v1/langchain/agents/middleware/shell_tool.py:1-212
- libs/langchain_v1/langchain/agents/middleware/human_in_the_loop.py:1-213
- libs/langchain_v1/langchain/agents/middleware/_execution.py:1-386
- libs/langchain_v1/langchain/agents/middleware/_redaction.py:35-40
- libs/langchain_v1/langchain/agents/middleware/tool_call_limit.py:1-178
- libs/langchain_v1/langchain/agents/middleware/model_call_limit.py:1-190
- libs/langchain_v1/langchain/agents/middleware/tool_retry.py:1-422
- libs/langchain_v1/langchain/agents/middleware/model_retry.py:1-201
- libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_tool.py:1-188
- libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_shell_execution_policies.py:1-192

---

# Page: Tool Node and Model/Embedding Initialization

# Tool Node and Model/Embedding Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/rate_limiters.py](libs/core/langchain_core/rate_limiters.py)
- [libs/langchain/langchain_classic/chat_models/base.py](libs/langchain/langchain_classic/chat_models/base.py)
- [libs/langchain/langchain_classic/embeddings/base.py](libs/langchain/langchain_classic/embeddings/base.py)
- [libs/langchain/tests/unit_tests/chat_models/test_base.py](libs/langchain/tests/unit_tests/chat_models/test_base.py)
- [libs/langchain_v1/langchain/chat_models/__init__.py](libs/langchain_v1/langchain/chat_models/__init__.py)
- [libs/langchain_v1/langchain/chat_models/base.py](libs/langchain_v1/langchain/chat_models/base.py)
- [libs/langchain_v1/langchain/embeddings/__init__.py](libs/langchain_v1/langchain/embeddings/__init__.py)
- [libs/langchain_v1/langchain/embeddings/base.py](libs/langchain_v1/langchain/embeddings/base.py)
- [libs/langchain_v1/langchain/tools/__init__.py](libs/langchain_v1/langchain/tools/__init__.py)
- [libs/langchain_v1/langchain/tools/tool_node.py](libs/langchain_v1/langchain/tools/tool_node.py)
- [libs/langchain_v1/tests/integration_tests/cache/fake_embeddings.py](libs/langchain_v1/tests/integration_tests/cache/fake_embeddings.py)
- [libs/langchain_v1/tests/integration_tests/embeddings/test_base.py](libs/langchain_v1/tests/integration_tests/embeddings/test_base.py)
- [libs/langchain_v1/tests/unit_tests/chat_models/test_chat_models.py](libs/langchain_v1/tests/unit_tests/chat_models/test_chat_models.py)
- [libs/langchain_v1/tests/unit_tests/embeddings/test_base.py](libs/langchain_v1/tests/unit_tests/embeddings/test_base.py)
- [libs/langchain_v1/tests/unit_tests/embeddings/test_imports.py](libs/langchain_v1/tests/unit_tests/embeddings/test_imports.py)
- [libs/langchain_v1/tests/unit_tests/tools/test_imports.py](libs/langchain_v1/tests/unit_tests/tools/test_imports.py)

</details>



## Purpose and Scope
This page provides a detailed technical examination of tool node execution semantics and the initialization functions for chat models and embeddings in LangChain v1 (`libs/langchain_v1`) and the legacy classic package (`libs/langchain/langchain_classic`). It explains how LangGraph's tool execution nodes are wrapped and exposed by LangChain tools, how `init_chat_model` dynamically loads and instantiates chat models by parsing model strings and mapping providers to integration classes, and similarly how `init_embeddings` instantiates vector embedding models. The documentation covers internal registries, dynamic import patterns, factory functions, and relevant runtime data flows.

Sources: `[libs/langchain_v1/langchain/chat_models/base.py:1-172]`, `[libs/langchain_v1/langchain/embeddings/base.py:1-187]`, `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]`

---

## 1. Tool Node Execution Semantics (`ToolNode`)

The `ToolNode` mechanism in LangChain v1 is a thin shim around the LangGraph prebuilt tool execution primitives. The module `langchain.tools.tool_node` re-exports key classes and helpers for backward compatibility and centralizes access `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]`:

- **`ToolNode`**: The core execution node responsible for processing tool call requests embedded in AI chat outputs.
- **`ToolCallRequest` and `ToolCallWithContext`**: Models representing the data for individual tool calls, including contextual metadata.
- **`ToolCallWrapper`**: Utility class for managing wrappers around tool executions, often used to apply middleware-like behaviors.
- **`InjectedState`, `InjectedStore`, `ToolRuntime`**: Special annotations used to inject graph execution state, persistent stores, or runtime metadata into tool call parameters automatically by the LangGraph execution engine.

All these classes are re-exported from `langgraph.prebuilt.tool_node` and `langgraph.prebuilt` to maintain compatibility references within LangChain `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]`.

**Role in Execution Flow:**  
During a chat model execution, when the model's output includes embedded tool calls, these calls are packaged into `ToolCallRequest` objects. The `ToolNode` receives these requests, resolves parameters by injecting required state or runtime context (via `InjectedState`, etc.), then invokes the corresponding `BaseTool`. The tool's output is then returned as a `ToolMessage` to the LangChain runtime.

Title: "Tool Execution and Runtime Argument Injection"
```mermaid
graph TD
    AIResp["AIMessage output with ToolCalls"] --> ToolNode["ToolNode (langgraph.prebuilt.tool_node)"]
    ToolNode --> ParseCall["Parse ToolCallRequest / ToolCallWithContext"]
    ParseCall --> InjectArgs["Inject args using InjectedState / InjectedStore / ToolRuntime"]
    InjectArgs --> ExecTool["Invoke BaseTool with resolved args"]
    ExecTool --> ToolMsg["Return ToolMessage output"]
```
Sources: `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]`

---

## 2. Chat Model Initialization (`init_chat_model`)

### Overview
The `init_chat_model` function provides a unified interface for initializing chat models from various providers through dynamic importing and factory patterns `[libs/langchain_v1/langchain/chat_models/base.py:1-172]`, `[libs/langchain/langchain_classic/chat_models/base.py:81-137]`. It supports both fixed model instantiation and configurable models where parameters are deferred to runtime.

### Provider Registry
Central to the system is a registry dictionary named `_BUILTIN_PROVIDERS`. This maps provider identifiers (e.g., `"openai"`, `"anthropic"`, `"langsmith"`) to a tuple of:

1. **Module Path**: The Python import path for the integration package that exposes the chat model class (e.g., `'langchain_openai'`) `[libs/langchain_v1/langchain/chat_models/base.py:56-99]`.
2. **Class Name**: The exact model class name to instantiate (e.g., `'ChatOpenAI'`).
3. **Creator Function**: A callable which receives the loaded class and initialization parameters, returning a `BaseChatModel` instance.

```python
_BUILTIN_PROVIDERS = {
    "openai": ("langchain_openai", "ChatOpenAI", _call),
    "anthropic": ("langchain_anthropic", "ChatAnthropic", _call),
    "langsmith": ("langchain_openai", "ChatOpenAI", _init_langsmith),
    # ... other providers ...
}
```

### Dynamic Import and Instantiation
- `_import_module` imports the target module by name `[libs/langchain_v1/langchain/chat_models/base.py:125-150]`.
- On `ImportError`, it constructs a `pip install` suggestion message directing the user to install the missing integration package `[libs/langchain_v1/langchain/chat_models/base.py:141-149]`.
- The function `_get_chat_model_creator` caches the imported constructor callables keyed by provider to avoid repeated imports `[libs/langchain_v1/langchain/chat_models/base.py:152-172]`.
- Special provider handling is done by wrapper functions like `_init_langsmith`, which applies a configured gateway URL and API key environment vars automatically `[libs/langchain_v1/langchain/chat_models/base.py:27-38]`.

### Inference of Provider and Model Name
- `init_chat_model` accepts a model string, e.g., `"openai:gpt-5.5"`.
- If the provider prefix is missing, inference attempts a best-effort heuristic based on known prefixes.
- Alternatively, the user explicitly passes `model_provider`.
- The function then retrieves the proper constructor callable and invokes it with the provided kwargs.

### Configurability
- Supports both fixed (ready-to-use) and runtime-configurable models.
- Runtime configurability enables passing model name and provider dynamically in the `RunnableConfig`, facilitating middleware or fallback use cases `[libs/langchain/tests/unit_tests/chat_models/test_base.py:71-125]`.

Sources: `[libs/langchain_v1/langchain/chat_models/base.py:1-172]`, `[libs/langchain/langchain_classic/chat_models/base.py:81-137]`, `[libs/langchain/tests/unit_tests/chat_models/test_base.py:71-125]`

---

## 3. Embedding Initialization (`init_embeddings`)

### Overview
The `init_embeddings` function initializes vector embedding models dynamically across supported providers `[libs/langchain_v1/langchain/embeddings/base.py:1-94]`, `[libs/langchain/langchain_classic/embeddings/base.py:140-182]`. The design parallels chat model initialization with similar patterns for parsing, provider inference, and dynamic import.

### Provider Registry and Concept
- A dedicated registry `_BUILTIN_PROVIDERS` maps embedding providers (e.g., `"openai"`, `"azure_openai"`, `"bedrock"`) to tuples of module import path, embeddings class name, and creator callable `[libs/langchain_v1/langchain/embeddings/base.py:15-34]`.
- Developers are recommended to explicitly specify provider or use the `"provider:model-name"` syntax to avoid ambiguity.

### Parsing and Provider Inference
- `_parse_model_string` insists on the `"provider:model-name"` format and validates the provider `[libs/langchain_v1/langchain/embeddings/base.py:103-155]`.
- `_infer_model_and_provider` supports cases with explicit provider or model name only but enforces that one is supplied `[libs/langchain_v1/langchain/embeddings/base.py:158-187]`.

### Factory Invocation Flow
- The embedding class is imported dynamically `[libs/langchain_v1/langchain/embeddings/base.py:85-93]`.
- A `functools.partial` factory callable is returned to create the embeddings instance with `model` and any additional keyword arguments `[libs/langchain_v1/langchain/embeddings/base.py:93-93]`.

Sources: `[libs/langchain_v1/langchain/embeddings/base.py:1-187]`, `[libs/langchain/langchain_classic/embeddings/base.py:140-182]`

---

## 4. Natural Language Space to Code Entity Space Mapping

To assist in understanding how natural language API calls map internally to code entities, the following diagrams trace the flow from user calls to code-level classes and functions.

Title: "Chat Model Initialization Flow"
```mermaid
graph TD
    UserCall["init_chat_model('openai:gpt-5.5')"] --> Infer["_attempt_infer_model_provider()"]
    Infer --> RegistryLookup["_BUILTIN_PROVIDERS['openai']"]
    RegistryLookup --> ImportModule["_import_module('langchain_openai', 'ChatOpenAI')"]
    ImportModule --> GetCreator["_get_chat_model_creator('openai')"]
    GetCreator --> Instantiate["BaseChatModel subclass instance"]
```
Sources: `[libs/langchain_v1/langchain/chat_models/base.py:56-172]`

Title: "Tool Execution Argument Injection and Runtime Flow"
```mermaid
graph TD
    ChatOutput["AIMessage with ToolCalls"] --> ToolNodeExec["ToolNode"]
    ToolNodeExec --> CallRequestParse["ToolCallRequest / ToolCallWithContext"]
    CallRequestParse --> RuntimeInjection["InjectedState / InjectedStore / ToolRuntime"]
    RuntimeInjection --> ToolInvoke["BaseTool invocation"]
    ToolInvoke --> ToolResponse["ToolMessage generation"]
```
Sources: `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]`

---

# Summary

This page explains the architectural layers that enable LangChain's unified interfaces for tool node execution and model/embedding initialization. Tool nodes bridge AI outputs to tool invocations, injecting runtime context automatically. Model/embedding factory functions resolve model-provider pairs, dynamically load implementations, and instantiate specialized subclasses, supporting extensibility and configurability in LangChain v1 and classic. Understanding these internals helps developers to extend, debug, and maintain model and tool integrations within the LangChain ecosystem.

Sources: `[libs/langchain_v1/langchain/chat_models/base.py:1-172]`, `[libs/langchain_v1/langchain/embeddings/base.py:1-187]`, `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]`

---

# References

| Concept | Code Reference |
|--------------------------------|-------------------------------------------------|
| Tool Node Re-exports | `[libs/langchain_v1/langchain/tools/tool_node.py:1-20]` |
| Chat Model Registry & Factory | `[libs/langchain_v1/langchain/chat_models/base.py:1-172]` |
| Classic Chat Model Init | `[libs/langchain/langchain_classic/chat_models/base.py:81-137]` |
| Embeddings Registry & Factory | `[libs/langchain_v1/langchain/embeddings/base.py:1-94]` |
| Classic Embedding Initialization | `[libs/langchain/langchain_classic/embeddings/base.py:140-182]` |

Sources:  
`[libs/langchain_v1/langchain/tools/tool_node.py]`  
`[libs/langchain_v1/langchain/chat_models/base.py]`  
`[libs/langchain/langchain_classic/chat_models/base.py]`  
`[libs/langchain_v1/langchain/embeddings/base.py]`  
`[libs/langchain/langchain_classic/embeddings/base.py]`

---

# Page: langchain-classic (Legacy Package)

# langchain-classic (Legacy Package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py](libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py)
- [libs/langchain/langchain_classic/base_memory.py](libs/langchain/langchain_classic/base_memory.py)
- [libs/langchain/langchain_classic/chains/base.py](libs/langchain/langchain_classic/chains/base.py)
- [libs/langchain/langchain_classic/chains/conversation/base.py](libs/langchain/langchain_classic/chains/conversation/base.py)
- [libs/langchain/langchain_classic/embeddings/__init__.py](libs/langchain/langchain_classic/embeddings/__init__.py)
- [libs/langchain/langchain_classic/memory/buffer.py](libs/langchain/langchain_classic/memory/buffer.py)
- [libs/langchain/langchain_classic/memory/chat_memory.py](libs/langchain/langchain_classic/memory/chat_memory.py)
- [libs/langchain/langchain_classic/memory/combined.py](libs/langchain/langchain_classic/memory/combined.py)
- [libs/langchain/langchain_classic/memory/readonly.py](libs/langchain/langchain_classic/memory/readonly.py)
- [libs/langchain/langchain_classic/memory/simple.py](libs/langchain/langchain_classic/memory/simple.py)
- [libs/langchain/langchain_classic/memory/vectorstore.py](libs/langchain/langchain_classic/memory/vectorstore.py)
- [libs/langchain/langchain_classic/schema/__init__.py](libs/langchain/langchain_classic/schema/__init__.py)
- [libs/langchain/tests/integration_tests/embeddings/__init__.py](libs/langchain/tests/integration_tests/embeddings/__init__.py)
- [libs/langchain/tests/integration_tests/embeddings/test_base.py](libs/langchain/tests/integration_tests/embeddings/test_base.py)
- [libs/langchain/tests/unit_tests/agents/test_types.py](libs/langchain/tests/unit_tests/agents/test_types.py)
- [libs/langchain/tests/unit_tests/chains/test_base.py](libs/langchain/tests/unit_tests/chains/test_base.py)
- [libs/langchain/tests/unit_tests/chains/test_conversation.py](libs/langchain/tests/unit_tests/chains/test_conversation.py)
- [libs/langchain/tests/unit_tests/chains/test_llm_math.py](libs/langchain/tests/unit_tests/chains/test_llm_math.py)
- [libs/langchain/tests/unit_tests/embeddings/test_base.py](libs/langchain/tests/unit_tests/embeddings/test_base.py)
- [libs/langchain/tests/unit_tests/embeddings/test_imports.py](libs/langchain/tests/unit_tests/embeddings/test_imports.py)
- [libs/langchain/tests/unit_tests/test_imports.py](libs/langchain/tests/unit_tests/test_imports.py)

</details>



The `langchain-classic` package houses the legacy orchestration primitives, pre-LCEL (LangChain Expression Language) execution chains, memory abstractions, legacy agents, evaluation utilities, and backward-compatibility import shims from earlier versions of LangChain. This package supports older workflows and facilitates gradual migration toward the newer LangGraph and LCEL-based architectures used in `langchain v1` and beyond.

While new development should use the modern `langchain.agents.create_agent` infrastructure and `langchain-core` runnables, the `langchain-classic` package remains important for maintaining and evolving existing deployments that depend on classic chains, memory models, and agent tooling.

For details, see the child pages:
- [Chains and Memory](#4.1)
- [Legacy Agents, Output Parsers and Evaluation](#4.2)
- [Serialization Compatibility and Import Surface](#4.3)

---

## Architecture and Component Mapping

This diagram maps natural language concepts and classic conceptual workflows to their primary code entities in the `langchain-classic` package, emphasizing the core legacy classes for chain orchestration, memory management, and agents.

```mermaid
graph TD
    NL_StatefulConversation["StatefulConversationWorkflow"] -->|ImplementedBy| ConversationChain["ConversationChain(langchain_classic/chains/conversation/base.py)"]
    NL_ExecutionPipeline["ExecutionPipelineBase"] -->|ImplementedBy| Chain["Chain(langchain_classic/chains/base.py)"]
    NL_ShortTermMemory["ShortTermChatHistory"] -->|Uses| BaseChatMemory["BaseChatMemory(langchain_classic/memory/chat_memory.py)"]
    NL_VectorRetrievalMemory["VectorStoreRetrieverMemory"] -->|Uses| VectorStoreRetrieverMemory["VectorStoreRetrieverMemory(langchain_classic/memory/vectorstore.py)"]
    NL_BufferMemory["BufferMemory"] -->|Uses| ConversationBufferMemory["ConversationBufferMemory(langchain_classic/memory/buffer.py)"]
```
*Figure 1: Natural language workflows mapped to legacy core code entities.*

Sources:
[libs/langchain/langchain_classic/chains/base.py:52-73]()
[libs/langchain/langchain_classic/chains/conversation/base.py:23-114]()
[libs/langchain/langchain_classic/base_memory.py:30-60]()
[libs/langchain/langchain_classic/memory/chat_memory.py:28-37]()
[libs/langchain/langchain_classic/memory/buffer.py:24-32]()
[libs/langchain/langchain_classic/memory/vectorstore.py:26-31]()

---

## 4.1 Chains and Memory

The fundamental orchestration abstraction in `langchain-classic` is the `Chain` base class. This abstract class defines the primary interface for chaining individual components—such as LLMs, document retrievers, or other chains—together in sequence [libs/langchain/langchain_classic/chains/base.py:52-73](). Chains manage input and output keys, invoke callback handlers, validate inputs, and support synchronous and asynchronous execution [libs/langchain/langchain_classic/chains/base.py:131-185]().

A prominent specialized chain is the `ConversationChain`, which couples an LLM, a prompt template, and a memory module to produce stateful conversational workflows [libs/langchain/langchain_classic/chains/conversation/base.py:23-114](). It leverages classic memory stores like `ConversationBufferMemory` to maintain context throughout chat sessions.

Memory abstractions derive from `BaseMemory`, an abstract interface representing stateful persistence across chain runs [libs/langchain/langchain_classic/base_memory.py:30-60](). Memories load variables to enrich chain inputs and capture outputs to retain history or context. Implementations range from simple in-memory buffers (`ConversationBufferMemory`, `ConversationStringBufferMemory`) [libs/langchain/langchain_classic/memory/buffer.py:24-125](), base chat memory (`BaseChatMemory`) [libs/langchain/langchain_classic/memory/chat_memory.py:28-37](), to vector-store-backed retrievers (`VectorStoreRetrieverMemory`) that embed conversation fragments and retrieve relevant prior turns [libs/langchain/langchain_classic/memory/vectorstore.py:26-31]().

For details, see [Chains and Memory](#4.1).

Sources:
[libs/langchain/langchain_classic/chains/base.py:52-185]()
[libs/langchain/langchain_classic/chains/conversation/base.py:23-114]()
[libs/langchain/langchain_classic/base_memory.py:30-60]()
[libs/langchain/langchain_classic/memory/buffer.py:24-125]()
[libs/langchain/langchain_classic/memory/chat_memory.py:28-37]()
[libs/langchain/langchain_classic/memory/vectorstore.py:26-31]()

---

## 4.2 Legacy Agents, Output Parsers and Evaluation

The `langchain-classic` package also includes legacy agent execution tools, specialized conversation retrieval agent factories (such as `create_conversational_retrieval_agent`) [libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py:27-36](), output parser wrappers, and evaluation utilities. These components coordinate tool-driven executions and responses in classical agent workflows.

```mermaid
graph TD
    Agent_Factory["create_conversational_retrieval_agent(langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py)"] -->|Initializes| Agent_Executor["AgentExecutor"]
    Agent_Executor -->|Manages| Legacy_Agents["LegacyAgentExecution"]
```
*Figure 2: Legacy agent creation and execution components.*

For details, see [Legacy Agents, Output Parsers and Evaluation](#4.2).

Sources:
[libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py:27-36]()

---

## 4.3 Serialization Compatibility and Import Surface

To maintain backwards compatibility, `langchain-classic` exposes import compatibility layers, load/dump snapshots for serialization, and strict test verification scripts to ensure proper deprecation handling and re-export shims. The `DEPRECATED_LOOKUP` dictionary in `langchain_classic/embeddings/__init__.py` [libs/langchain/langchain_classic/embeddings/__init__.py:82-137]() and the `test_no_more_changes_to_proxy_community` test function in `libs/langchain/tests/unit_tests/test_imports.py` [libs/langchain/tests/unit_tests/test_imports.py:78-108]() are examples of mechanisms used to manage these deprecated imports, ensuring that new imports from `langchain_community` into `langchain` are caught and prevented.

For details, see [Serialization Compatibility and Import Surface](#4.3).

Sources:
[libs/langchain/langchain_classic/embeddings/__init__.py:82-137]()
[libs/langchain/tests/unit_tests/test_imports.py:78-108]()

---

This overview bridges the classic orchestration, memory, agent, and evaluation sub-domains to their current legacy code entities. For in-depth explanations, usage examples, and API details, please consult the dedicated child pages listed above.

---

# Page: Chains and Memory

# Chains and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py](libs/langchain/langchain_classic/agents/agent_toolkits/conversational_retrieval/openai_functions.py)
- [libs/langchain/langchain_classic/agents/agent_types.py](libs/langchain/langchain_classic/agents/agent_types.py)
- [libs/langchain/langchain_classic/base_memory.py](libs/langchain/langchain_classic/base_memory.py)
- [libs/langchain/langchain_classic/chains/base.py](libs/langchain/langchain_classic/chains/base.py)
- [libs/langchain/langchain_classic/chains/conversation/base.py](libs/langchain/langchain_classic/chains/conversation/base.py)
- [libs/langchain/langchain_classic/chains/openai_functions/extraction.py](libs/langchain/langchain_classic/chains/openai_functions/extraction.py)
- [libs/langchain/langchain_classic/chains/openai_functions/tagging.py](libs/langchain/langchain_classic/chains/openai_functions/tagging.py)
- [libs/langchain/langchain_classic/chains/openai_tools/extraction.py](libs/langchain/langchain_classic/chains/openai_tools/extraction.py)
- [libs/langchain/langchain_classic/chains/structured_output/base.py](libs/langchain/langchain_classic/chains/structured_output/base.py)
- [libs/langchain/langchain_classic/indexes/vectorstore.py](libs/langchain/langchain_classic/indexes/vectorstore.py)
- [libs/langchain/langchain_classic/memory/buffer.py](libs/langchain/langchain_classic/memory/buffer.py)
- [libs/langchain/langchain_classic/memory/chat_memory.py](libs/langchain/langchain_classic/memory/chat_memory.py)
- [libs/langchain/langchain_classic/memory/combined.py](libs/langchain/langchain_classic/memory/combined.py)
- [libs/langchain/langchain_classic/memory/readonly.py](libs/langchain/langchain_classic/memory/readonly.py)
- [libs/langchain/langchain_classic/memory/simple.py](libs/langchain/langchain_classic/memory/simple.py)
- [libs/langchain/langchain_classic/memory/vectorstore.py](libs/langchain/langchain_classic/memory/vectorstore.py)
- [libs/langchain/langchain_classic/schema/__init__.py](libs/langchain/langchain_classic/schema/__init__.py)
- [libs/langchain/langchain_classic/smith/__init__.py](libs/langchain/langchain_classic/smith/__init__.py)
- [libs/langchain/langchain_classic/smith/evaluation/__init__.py](libs/langchain/langchain_classic/smith/evaluation/__init__.py)
- [libs/langchain/tests/integration_tests/chat_models/test_base.py](libs/langchain/tests/integration_tests/chat_models/test_base.py)
- [libs/langchain/tests/unit_tests/chains/test_base.py](libs/langchain/tests/unit_tests/chains/test_base.py)
- [libs/langchain/tests/unit_tests/chains/test_conversation.py](libs/langchain/tests/unit_tests/chains/test_conversation.py)
- [libs/langchain_v1/tests/integration_tests/chat_models/test_base.py](libs/langchain_v1/tests/integration_tests/chat_models/test_base.py)
- [libs/langchain_v1/tests/unit_tests/conftest.py](libs/langchain_v1/tests/unit_tests/conftest.py)

</details>



## Purpose and Scope
This page documents the legacy `langchain-classic` package components for building chains and managing memory. It covers the `Chain` base class execution lifecycle, conversation chains integrating memory, structured-output and extraction chain factories, and concrete memory implementations.

---

## 1. The Chain Base Class (`Chain`)

The `Chain` class (`[libs/langchain/langchain_classic/chains/base.py:52-73]()`) is the fundamental abstraction for all sequential pipelines in `langchain-classic`. It extends `RunnableSerializable` to provide both legacy chain invocation semantics and LangChain Expression Language (LCEL) compatibility.

### Core Architecture and Data Flow

- **Inputs and Outputs:** Chains ingest and emit dictionaries (`dict[str, Any]`) as detailed in `[libs/langchain/langchain_classic/chains/base.py:131-184]()`.
- **Memory Integration:** Optional `BaseMemory` instances (`[libs/langchain/langchain_classic/base_memory.py]()`) load variables prior to execution and persist outputs upon completion.
- **Callbacks:** Integrates with `CallbackManager` (`[libs/langchain/langchain_classic/chains/base.py:147-155]()`) to broadcast lifecycle events (`on_chain_start`, `on_chain_end`, `on_chain_error`).

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace
    UserCall["User invokes: chain.invoke(input)"]
  end

  subgraph CodeEntitySpace
    ChainInvoke["Chain.invoke() [libs/langchain/langchain_classic/chains/base.py:131-184]()"]
    PrepInputs["Chain.prep_inputs()"]
    ConfigCB["CallbackManager.configure()"]
    StartCB["run_manager.on_chain_start()"]
    Validate["Chain._validate_inputs()"]
    CoreCall["Chain._call(inputs, run_manager)"]
    PrepOutputs["Chain.prep_outputs()"]
    EndCB["run_manager.on_chain_end()"]
    ReturnFinal["Return final_outputs dict"]

    UserCall --> ChainInvoke
    ChainInvoke --> PrepInputs --> ConfigCB --> StartCB --> Validate --> CoreCall
    CoreCall --> PrepOutputs --> EndCB --> ReturnFinal
  end
```
*Figure 1: Execution flow of `Chain.invoke()` mapping natural language calls to underlying code entities.*

Sources: `[libs/langchain/langchain_classic/chains/base.py:52-187]()`, `[libs/langchain/tests/unit_tests/chains/test_base.py:1-225]()`

---

## 2. Conversation Chains (`ConversationChain`)

`ConversationChain` (`[libs/langchain/langchain_classic/chains/conversation/base.py:23-108]()`) extends `LLMChain` to handle multi-turn conversations by combining prompt formatting, LLM execution, and memory management.

### Architecture and Data Flow

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace
    ChatTurn["User sends chat message"]
  end

  subgraph CodeEntitySpace
    ConvInvoke["ConversationChain.invoke() [libs/langchain/langchain_classic/chains/conversation/base.py:23-153]()"]
    MemLoad["BaseMemory.load_memory_variables()"]
    PromptInject["Fill prompt template with history + input"]
    LLMCall["LLMChain._call() -> BaseChatModel.invoke()"]
    MemSave["BaseMemory.save_context()"]
    ReturnResp["Return response dict"]

    ChatTurn --> ConvInvoke
    ConvInvoke --> MemLoad --> PromptInject --> LLMCall --> MemSave --> ReturnResp
  end
```
*Figure 2: ConversationChain execution mapping chat interaction to memory and LLM calls.*

### Validation & Properties
- Enforces non-overlapping input keys and memory keys via a pydantic model validator (`[libs/langchain/langchain_classic/chains/conversation/base.py:133-153]()`).
- Uses default prompt template (`[libs/langchain/langchain_classic/chains/conversation/prompt.py]()`) and `ConversationBufferMemory` (`[libs/langchain/langchain_classic/memory/buffer.py:24-32]()`).

Sources: `[libs/langchain/langchain_classic/chains/conversation/base.py:1-153]()`, `[libs/langchain/tests/unit_tests/chains/test_conversation.py:1-171]()`

---

## 3. Structured-Output and Extraction Chains

Factory functions construct pipelines designed to parse unstructured natural language inputs into typed Pydantic objects or dictionaries using OpenAI functions/tools or JSON parsers.

### Factory Summary Table

| Function Name | Description | Source File Location |
|---|---|---|
| `create_extraction_chain` | Extracts entities matching a JSON schema via function calling | `[libs/langchain/langchain_classic/chains/openai_functions/extraction.py:56-88]()` |
| `create_extraction_chain_pydantic` | Extracts entities using a Pydantic model schema | `[libs/langchain/langchain_classic/chains/openai_functions/extraction.py:99-144]()` |
| `create_extraction_chain_pydantic` (Tools) | Tool-based extraction runnable | `[libs/langchain/langchain_classic/chains/openai_tools/extraction.py:28-54]()` |
| `create_tagging_chain` | Tags text against a JSON schema | `[libs/langchain/langchain_classic/chains/openai_functions/tagging.py:45-104]()` |
| `create_tagging_chain_pydantic` | Tags text against a Pydantic schema | `[libs/langchain/langchain_classic/chains/openai_functions/tagging.py:115-177]()` |
| `create_openai_fn_runnable` | General-purpose OpenAI function runnable | `[libs/langchain/langchain_classic/chains/structured_output/base.py:40-122]()` |

Sources: `[libs/langchain/langchain_classic/chains/openai_functions/extraction.py:1-144]()`, `[libs/langchain/langchain_classic/chains/openai_tools/extraction.py:1-54]()`, `[libs/langchain/langchain_classic/chains/openai_functions/tagging.py:1-177]()`, `[libs/langchain/langchain_classic/chains/structured_output/base.py:1-158]()`

---

## 4. Memory Implementations

Memory classes (`[libs/langchain/langchain_classic/base_memory.py]()`) provide state retention across chain invocations by implementing `load_memory_variables()` and `save_context()`.

### Concrete Memory Classes

- **`ConversationBufferMemory`**: Buffers complete chat turns in memory or message lists (`[libs/langchain/langchain_classic/memory/buffer.py:24-32]()`).
- **`ConversationStringBufferMemory`**: Stores string-based conversation history without messages conversion (`[libs/langchain/langchain_classic/memory/buffer.py:105-116]()`).
- **`VectorStoreRetrieverMemory`**: Backed by a vector store retriever to search past conversational turns semantically (`[libs/langchain/langchain_classic/memory/vectorstore.py]()`).

Sources: `[libs/langchain/langchain_classic/base_memory.py]()`, `[libs/langchain/langchain_classic/memory/buffer.py:1-179]()`, `[libs/langchain/langchain_classic/memory/vectorstore.py]()`

---

# Page: Legacy Agents, Output Parsers and Evaluation

# Legacy Agents, Output Parsers and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain/langchain_classic/agents/agent.py](libs/langchain/langchain_classic/agents/agent.py)
- [libs/langchain/langchain_classic/agents/agent_iterator.py](libs/langchain/langchain_classic/agents/agent_iterator.py)
- [libs/langchain/langchain_classic/agents/output_parsers/tools.py](libs/langchain/langchain_classic/agents/output_parsers/tools.py)
- [libs/langchain/langchain_classic/chains/api/base.py](libs/langchain/langchain_classic/chains/api/base.py)
- [libs/langchain/langchain_classic/chains/openai_functions/citation_fuzzy_match.py](libs/langchain/langchain_classic/chains/openai_functions/citation_fuzzy_match.py)
- [libs/langchain/langchain_classic/chains/query_constructor/parser.py](libs/langchain/langchain_classic/chains/query_constructor/parser.py)
- [libs/langchain/langchain_classic/evaluation/parsing/base.py](libs/langchain/langchain_classic/evaluation/parsing/base.py)
- [libs/langchain/langchain_classic/evaluation/parsing/json_distance.py](libs/langchain/langchain_classic/evaluation/parsing/json_distance.py)
- [libs/langchain/langchain_classic/retrievers/document_compressors/listwise_rerank.py](libs/langchain/langchain_classic/retrievers/document_compressors/listwise_rerank.py)
- [libs/langchain/langchain_classic/retrievers/multi_vector.py](libs/langchain/langchain_classic/retrievers/multi_vector.py)
- [libs/langchain/langchain_classic/smith/evaluation/progress.py](libs/langchain/langchain_classic/smith/evaluation/progress.py)
- [libs/langchain/langchain_classic/smith/evaluation/runner_utils.py](libs/langchain/langchain_classic/smith/evaluation/runner_utils.py)
- [libs/langchain/tests/mock_servers/robot/server.py](libs/langchain/tests/mock_servers/robot/server.py)
- [libs/langchain/tests/unit_tests/agents/test_openai_assistant.py](libs/langchain/tests/unit_tests/agents/test_openai_assistant.py)
- [libs/langchain/tests/unit_tests/chains/query_constructor/test_parser.py](libs/langchain/tests/unit_tests/chains/query_constructor/test_parser.py)
- [libs/langchain/tests/unit_tests/conftest.py](libs/langchain/tests/unit_tests/conftest.py)
- [libs/langchain/tests/unit_tests/output_parsers/test_fix.py](libs/langchain/tests/unit_tests/output_parsers/test_fix.py)
- [libs/langchain/tests/unit_tests/output_parsers/test_retry.py](libs/langchain/tests/unit_tests/output_parsers/test_retry.py)
- [libs/langchain/tests/unit_tests/smith/evaluation/test_runner_utils.py](libs/langchain/tests/unit_tests/smith/evaluation/test_runner_utils.py)
- [libs/langchain/tests/unit_tests/test_dependencies.py](libs/langchain/tests/unit_tests/test_dependencies.py)
- [libs/partners/qdrant/langchain_qdrant/qdrant.py](libs/partners/qdrant/langchain_qdrant/qdrant.py)
- [libs/partners/qdrant/langchain_qdrant/vectorstores.py](libs/partners/qdrant/langchain_qdrant/vectorstores.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_add_texts.py](libs/partners/qdrant/tests/integration_tests/async_api/test_add_texts.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_from_texts.py](libs/partners/qdrant/tests/integration_tests/async_api/test_from_texts.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_max_marginal_relevance.py](libs/partners/qdrant/tests/integration_tests/async_api/test_max_marginal_relevance.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_similarity_search.py](libs/partners/qdrant/tests/integration_tests/async_api/test_similarity_search.py)
- [libs/partners/qdrant/tests/integration_tests/common.py](libs/partners/qdrant/tests/integration_tests/common.py)
- [libs/partners/qdrant/tests/integration_tests/test_add_texts.py](libs/partners/qdrant/tests/integration_tests/test_add_texts.py)
- [libs/partners/qdrant/tests/integration_tests/test_embedding_interface.py](libs/partners/qdrant/tests/integration_tests/test_embedding_interface.py)

</details>



## Purpose and Scope

This page documents the legacy agent execution frameworks, advanced output parsing mechanisms (including auto-fixing and retrying parsers), and LangSmith evaluation runner utilities housed within the `langchain-classic` legacy package. These components represent pre-LangGraph agent patterns (`AgentExecutor`), wrapper abstractions for the OpenAI Assistants API (`OpenAIAssistantRunnable`), robust error-correction layers for structured data extraction, and dataset evaluation pipelines.

Sources:
- `libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:1-207`()

---

## 1. Legacy Agent Execution Framework (`AgentExecutor`)

The `AgentExecutor` class and associated agent factories coordinate the classic LangChain agent loop: invoking a language model, parsing the output into an `AgentAction` or `AgentFinish`, executing requested tools, and feeding the resulting `AgentStep` back into the loop until completion.

### Key Classes and Functions

- **`AgentExecutor`**: The core runtime engine that manages iterations, time/iteration limits, and callback dispatch for legacy agents. It handles the orchestration of agent calls, tool invocations, error management, and output formatting.
- **`BaseSingleActionAgent`**: An abstract base class for agents that produce a single action per step. It defines the `plan` and `aplan` methods for deciding what to do given intermediate steps.
- **`initialize_agent` and Factory Functions**: Convenience factory functions that bind a list of tools to an LLM or chat model using a specified legacy `AgentType`, constructing runnable agents suitable for the pre-LangGraph stack.

### Data Flow and Execution Loop

The legacy agent loop works as follows:

1. A **user query** is input to the `AgentExecutor` via its execution methods.
2. The agent internally calls the language model (`BaseLanguageModel`) with the current context.
3. The language model output is parsed into an `AgentAction` or `AgentFinish` by an `AgentOutputParser`.
4. If an `AgentAction` is returned, the corresponding tool is invoked, and the observation (tool result) is appended.
5. The process repeats until an `AgentFinish` is reached, providing the final output.

Title: Legacy Agent Execution Loop

```mermaid
graph TD
  subgraph "Natural Language Space"
    userQuery["userQuery"] --> agentExecutorCall["agentExecutorCall"]
  end

  subgraph "Code Entity Space"
    agentExecutorCall --> llmCall["baseLanguageModelGenerate"]
    llmCall --> parser["toolsAgentOutputParserParseResult"]
    parser -->|"AgentAction"| toolExec["toolInvoke"]
    toolExec -->|"AgentStep"| agentExecutorCall
    parser -->|"AgentFinish"| finalOutput["returnFinalOutput"]
  end
```

Sources:
- `libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:1-50`()

---

## 2. OpenAI Assistant Agents (`OpenAIAssistantRunnable`)

`OpenAIAssistantRunnable` integrates OpenAI's Assistants Beta API into LangChain's `Runnable` interface, providing a seamless execution model for assistant threads, runs, and tool outputs [libs/langchain/tests/unit_tests/agents/test_openai_assistant.py:7-143]().

### Key Classes and Methods

- **`OpenAIAssistantRunnable`**: A runnable wrapping around the OpenAI Assistants client, managing assistants, threads, runs, and tool output submission [libs/langchain/tests/unit_tests/agents/test_openai_assistant.py:7-8](). Supports both synchronous and asynchronous operations.
- **`create_assistant()` and `acreate_assistant()`**: Factory methods for creating new assistant definitions synchronously or asynchronously on the OpenAI platform [libs/langchain/tests/unit_tests/agents/test_openai_assistant.py:41-48,135-143]().
- **`ainvoke()`**: The async method to process user input; it creates threads, submits runs, polls for run status (`_await_for_run`), and retrieves completion messages or actions (tools to invoke) [libs/langchain/tests/unit_tests/agents/test_openai_assistant.py:56-128]().

Title: OpenAI Assistant Lifecycle

```mermaid
graph TD
  subgraph "Natural Language Space"
    userInput["userPromptDictionary"] --> assistantRunnable["openAIAssistantRunnableAinvoke"]
  end

  subgraph "Code Entity Space"
    assistantRunnable --> createThread["clientBetaThreadsCreate"]
    createThread --> createRun["clientBetaThreadsRunsCreate"]
    createRun --> awaitRun["openAIAssistantRunnableAwaitForRun"]
    awaitRun --> statusCheck{"runStatus"}
    statusCheck -->|"completed"| getMessages["clientBetaThreadsMessagesList"]
    statusCheck -->|"requires_action"| submitToolOutputs["clientBetaThreadsRunsSubmitToolOutputs"]
  end
```

Sources:
- `libs/langchain/tests/unit_tests/agents/test_openai_assistant.py:1-144`()

---

## 3. Fixing and Retry Output Parsers

LangChain classic includes robust output parsing wrappers designed to improve extraction reliability by automatically correcting malformed or erroneous outputs from language model completions [libs/langchain/tests/unit_tests/output_parsers/test_fix.py:21-65]().

### Key Classes and Functions

- **`OutputFixingParser`**: Wraps a base output parser that may raise `OutputParserException`. On parsing failure, it uses a configured retry chain (usually a runnable wrapping an LLM prompt) to generate a revised completion intended to fix the output [libs/langchain/tests/unit_tests/output_parsers/test_fix.py:21-65]().
- **`RetryOutputParser` and `RetryWithErrorOutputParser`**: Similar wrappers that on parsing failure re-run the LLM on a special retry prompt, optionally providing the original error message to the model [libs/langchain/tests/unit_tests/output_parsers/test_retry.py:24-64,122-148]().

### Parser Correction Loop Data Flow

1. The **raw LLM completion** is first parsed by the base `BaseOutputParser` [libs/langchain/tests/unit_tests/output_parsers/test_fix.py:21-32]().
2. On parse success, the parsed output is returned.
3. On `OutputParserException` failure, the `OutputFixingParser` or `RetryOutputParser` triggers a retry chain [libs/langchain/tests/unit_tests/output_parsers/test_fix.py:54-59]().
4. The retry chain invokes the LLM with a repair prompt or a prompt enriched with the original error to generate a fixed completion [libs/langchain/tests/unit_tests/output_parsers/test_fix.py:158-166]().
5. The fixing parser tries parsing the new completion again [libs/langchain/tests/unit_tests/output_parsers/test_fix.py:61-62]().

Title: Output Parser Correction Loop

```mermaid
graph TD
  rawCompletion["rawLLMCompletion"] --> baseParser["baseOutputParserParse"]
  baseParser -->|"Success"| parsedOutput["parsedOutput"]
  baseParser -->|"OutputParserException"| fixParser["outputFixingParserOrRetryOutputParser"]
  fixParser --> retryChain["retryChainInvoke"]
  retryChain --> repairModel["llmRepairPrompt"]
  repairModel --> baseParser
```

Sources:
- `libs/langchain/tests/unit_tests/output_parsers/test_fix.py:1-196`()
- `libs/langchain/tests/unit_tests/output_parsers/test_retry.py:1-184`()

---

## 4. LangSmith Evaluation Runner Utilities

The `langchain_classic.smith.evaluation.runner_utils` module provides utilities to run language models, Chains, or Runnables over LangSmith datasets, capture evaluations, and aggregate results [libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:1-50]().

### Key Components and Data Flow

- **`run_on_dataset()` / `arun_on_dataset()`**: Functions that execute a given model, Chain, or runnable across all examples in a LangSmith dataset [libs/langchain/tests/unit_tests/smith/evaluation/test_runner_utils.py:25-26]().
- **`TestResult`**: A subclassed dictionary that stores individual evaluation results keyed by example IDs [libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:147-170](). It provides methods to convert results to a Pandas DataFrame (`to_dataframe`) and get aggregate feedback (`get_aggregate_feedback`) [libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:151-207]().
- **Git Metadata Sanitization**: Functions like `_sanitize_git_remote_url()` and `_format_git_tags()` clean local Git repository info before attaching environment tags to evaluation runs [libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:81-137](). These functions ensure sensitive information like user credentials are removed from remote URLs [libs/langchain/tests/unit_tests/smith/evaluation/test_runner_utils.py:64-107]().
- **Input Validation**: Functions like `_validate_example_inputs_for_language_model` and `_validate_example_inputs_for_chain` ensure that dataset examples conform to the expected input format for the model or chain being evaluated [libs/langchain/tests/unit_tests/smith/evaluation/test_runner_utils.py:152-211]().

Title: LangSmith Evaluation Pipeline

```mermaid
graph TD
  dsClient["langSmithDatasetClient"] --> runner["runOnDatasetOrARunOnDataset"]
  runner --> targetExec["runnableOrChainOrLLMExecution"]
  targetExec --> evaluator["runEvaluatorEvaluation"]
  evaluator --> resultsDict["testResultDictionary"]
  resultsDict --> toDF["testResultToDataframe"]
  toDF --> aggFeedback["testResultGetAggregateFeedback"]
```

Sources:
- `libs/langchain/langchain_classic/smith/evaluation/runner_utils.py:1-207`()
- `libs/langchain/tests/unit_tests/smith/evaluation/test_runner_utils.py:1-211`()

---

# Page: Serialization Compatibility and Import Surface

# Serialization Compatibility and Import Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain/extended_testing_deps.txt](libs/langchain/extended_testing_deps.txt)
- [libs/langchain/langchain_classic/agents/openai_assistant/base.py](libs/langchain/langchain_classic/agents/openai_assistant/base.py)
- [libs/langchain/langchain_classic/chains/moderation.py](libs/langchain/langchain_classic/chains/moderation.py)
- [libs/langchain/langchain_classic/embeddings/__init__.py](libs/langchain/langchain_classic/embeddings/__init__.py)
- [libs/langchain/langchain_classic/evaluation/embedding_distance/base.py](libs/langchain/langchain_classic/evaluation/embedding_distance/base.py)
- [libs/langchain/langchain_classic/evaluation/loading.py](libs/langchain/langchain_classic/evaluation/loading.py)
- [libs/langchain/scripts/lint_imports.sh](libs/langchain/scripts/lint_imports.sh)
- [libs/langchain/tests/integration_tests/embeddings/__init__.py](libs/langchain/tests/integration_tests/embeddings/__init__.py)
- [libs/langchain/tests/integration_tests/embeddings/test_base.py](libs/langchain/tests/integration_tests/embeddings/test_base.py)
- [libs/langchain/tests/unit_tests/agents/test_types.py](libs/langchain/tests/unit_tests/agents/test_types.py)
- [libs/langchain/tests/unit_tests/chains/test_llm_math.py](libs/langchain/tests/unit_tests/chains/test_llm_math.py)
- [libs/langchain/tests/unit_tests/embeddings/test_base.py](libs/langchain/tests/unit_tests/embeddings/test_base.py)
- [libs/langchain/tests/unit_tests/embeddings/test_imports.py](libs/langchain/tests/unit_tests/embeddings/test_imports.py)
- [libs/langchain/tests/unit_tests/load/test_dump.py](libs/langchain/tests/unit_tests/load/test_dump.py)
- [libs/langchain/tests/unit_tests/load/test_load.py](libs/langchain/tests/unit_tests/load/test_load.py)
- [libs/langchain/tests/unit_tests/test_imports.py](libs/langchain/tests/unit_tests/test_imports.py)

</details>



## Purpose and Scope
This page details the mechanisms ensuring backward compatibility, object serialization snapshotting, import surface validation, and legacy re-export shims within the LangChain ecosystem, specifically focusing on the `langchain_classic` package and its interoperation with `langchain_core`. It covers:

- How complex composite objects (chains, prompts, LLMs) are serialized/deserialized with the `langchain_core.load` API (`[libs/langchain/tests/unit_tests/load/test_load.py:4-196]()`, `[libs/langchain/tests/unit_tests/load/test_dump.py:1-168]()`).
- Import linting shell scripts (`[libs/langchain/scripts/lint_imports.sh:1-38]()`) and runtime import-tests (`[libs/langchain/tests/unit_tests/test_imports.py:1-165]()`) that ensure clear module boundaries and prevent leakage of dependencies.
- Deprecated re-export proxies and their automated validation via AST hashing to prevent expansion of legacy or community imports (`[libs/langchain/langchain_classic/embeddings/__init__.py:82-137]()`, `[libs/langchain/tests/unit_tests/test_imports.py:78-109]()`).

Sources: [libs/langchain/tests/unit_tests/load/test_load.py:4-196](), [libs/langchain/tests/unit_tests/load/test_dump.py:1-168](), [libs/langchain/tests/unit_tests/test_imports.py:1-165]()

---

## 1. Serialization and Snapshot Loading (`langchain_core.load`)

### Overview
The LangChain system uses a custom serialization protocol based on the `Serializable` base class defined in `langchain_core.load.serializable`. This protocol encodes objects into JSON-like snapshots containing:

- A version indicator (`lc`).
- A fully qualified type identifier (`id`) as a list of namespace strings.
- Constructor parameters (`kwargs`) capturing the object's state.
- Special handling for secrets, replaced with secret references tied to environment variables rather than raw values.

The main serialization and deserialization functions are:
- `dumpd(obj)` / `dumps(obj)` produce dictionary and string snapshots, respectively (`[libs/langchain/tests/unit_tests/load/test_load.py:4-5]()`, `[libs/langchain/tests/unit_tests/load/test_dump.py:9-10]()`).
- `load(obj)` / `loads(str)` reconstruct the objects from these snapshots (`[libs/langchain/tests/unit_tests/load/test_load.py:4-5]()`).

#### Serialization Flow Diagram
Title: "Serialization and Deserialization Pipeline"
```mermaid
graph TD
  S["SerializableObject"] -->|dumpd(obj)| D["DictionarySnapshot"]
  D -->|dumps(dict)| J["JSONSnapshotString"]
  J -->|loads(json,secrets_map)| O["DeserializedObject"]
  O -->|Validation,Re-init| R["ReconstructedLangChainInstance"]
```

Sources: [libs/langchain/tests/unit_tests/load/test_load.py:4-196](), [libs/langchain/tests/unit_tests/load/test_dump.py:1-168]()

This flow ensures that serialized objects can be restored fully with secrets re-injected from environment variables or provided secrets maps (`[libs/langchain/tests/unit_tests/load/test_load.py:33-33]()`, `[libs/langchain/tests/unit_tests/load/test_load.py:71-71]()`).

### Secrets Handling and Namespaces
- Classes can define `lc_secrets` properties, a dictionary mapping attribute names to environment variable keys (`[libs/langchain/tests/unit_tests/load/test_dump.py:24-25]()`).
- On serialization, secrets are replaced by a marker referencing these env variable keys (`[libs/langchain/tests/unit_tests/load/test_dump.py:132-137]()`).
- Classes can also declare namespaces using `get_lc_namespace` to logically group serialization IDs (`[libs/langchain/tests/unit_tests/load/test_dump.py:38-39]()`).

Example from tests:
- `Person` class serializes a secret attribute `"secret"` into a secret variable reference `"SECRET"` (`[libs/langchain/tests/unit_tests/load/test_dump.py:14-25]()`).
- `SpecialPerson` extends namespaces and adds more secrets, properly merging secret and attribute mappings (`[libs/langchain/tests/unit_tests/load/test_dump.py:32-49]()`).

Sources: [libs/langchain/tests/unit_tests/load/test_dump.py:14-50]()

### Snapshot Testing Examples
Unit tests assert that serialization produces expected outputs and deserialized objects maintain equality:

```python
def test_person(snapshot: Any) -> None:
    p = Person(secret="parrot party")
    assert dumps(p, pretty=True) == snapshot
    sp = SpecialPerson(another_secret="Wooo", secret="Hmm")
    assert dumps(sp, pretty=True) == snapshot
```

These tests rely on snapshot files in `.ambr` format that validate the JSON structure (`[libs/langchain/tests/unit_tests/load/test_dump.py:56-63]()`).

Sources: [libs/langchain/tests/unit_tests/load/test_dump.py:56-63]()

### Deserialization with Secrets
Deserialization via `loads` supports injecting secrets via a `secrets_map` parameter or falling back on environment variables (`[libs/langchain/tests/unit_tests/load/test_load.py:33-33]`, `[libs/langchain/tests/unit_tests/load/test_load.py:77-77]()`):

```python
llm2 = loads(llm_string, secrets_map={"OPENAI_API_KEY": "hello"})
```

The restored instance is fully functional and type-correct, such as ensuring an OpenAI LLM is restored as an `OpenAI` class instance, not just a generic constructor (`[libs/langchain/tests/unit_tests/load/test_load.py:38-38]()`).

Sources: [libs/langchain/tests/unit_tests/load/test_load.py:33-39]()

### Error Handling
If deserialization encounters unserializable or unknown types (e.g., passing a non-serializable HTTP client or non-serializable arg), it raises `NotImplementedError` (`[libs/langchain/tests/unit_tests/load/test_load.py:100-101]`, `[libs/langchain/tests/unit_tests/load/test_load.py:174-175]()`).

Sources: [libs/langchain/tests/unit_tests/load/test_load.py:100-101](), [libs/langchain/tests/unit_tests/load/test_load.py:174-175]()

---

## 2. Import Surface Enforcement and Linting

### Rationale
Maintaining strict import boundaries between core LangChain, `langchain_classic`, partner packages, and community code prevents circular dependencies, helps maintain clean architectural layering, and avoids unintended dependency creep.

### Lint Script (`lint_imports.sh`)
Located in `libs/langchain/scripts/lint_imports.sh`, this shell script uses multiple `git grep` commands to detect disallowed imports. Key checks include:

- Disallow `from langchain import ...` inside `langchain_classic` unless importing only allowed modules (e.g., `__version__` or `hub`) (`[libs/langchain/scripts/lint_imports.sh:9-9]()`).
- Restrict imports to only designated namespaces inside submodules of `langchain_classic` (`[libs/langchain/scripts/lint_imports.sh:10-23]()`).
- Prevent imports from `langchain_experimental` globally (`[libs/langchain/scripts/lint_imports.sh:25-25]()`).
- Prevent top-level imports from `langchain_community` except in explicitly marked places (`# ignore: community-import`) (`[libs/langchain/scripts/lint_imports.sh:31-31]()`).

#### Linting Flow Diagram
Title: "Import Linting Verification Flow"
```mermaid
graph TD
  Lint["lint_imports.sh"] -->|grep '^from langchain import' in langchain_classic| Check1["Disallow broad imports"]
  Lint -->|grep '^from langchain\.' in langchain_classic submodules| Check2["Restrict submodule imports"]
  Lint -->|grep '^from langchain_experimental\.' in repo| Check3["Disallow experimental imports"]
  Lint -->|grep '^from langchain_community'| Check4["Prevent community imports"]
  Check1 --> Cond{"Errors?"}
  Check2 --> Cond
  Check3 --> Cond
  Check4 --> Cond
  Cond -->|Yes| Fail["Exit 1"]
  Cond -->|No| Pass["Exit 0"]
```

Sources: [libs/langchain/scripts/lint_imports.sh:1-38]()

*This script is executed in CI to prevent inappropriate imports from entering the main codebase.*

### Import Unit Tests (`test_imports.py`)
This pytest module performs:
- Recursive import of all `*.py` files in `langchain_classic` (`[libs/langchain/tests/unit_tests/test_imports.py:18-28]()`).
- Validation that public API attributes in `__all__` can be imported without error (`[libs/langchain/tests/unit_tests/test_imports.py:30-36]()`).
- Special handling to suppress errors if `langchain_community` is not installed (optional dependency) (`[libs/langchain/tests/unit_tests/test_imports.py:37-43]()`).
- A hash-based test to detect changes in deprecated proxy community imports (`[libs/langchain/tests/unit_tests/test_imports.py:78-109]()`).

#### Import Test Flow Diagram
Title: "Runtime Import Validation Flow"
```mermaid
graph TD
  A["test_import_all"] -->|Rglob *.py under langchain_classic| B["importlib.import_module"]
  B -->|Fetch __all__| C["getattr for attributes"]
  C -->|Errors?| D{"ModuleNotFoundError?"}
  D -- Yes and community missing --> E["SuppressError"]
  D -- Otherwise --> F["RaiseAssertion"]
  E & F --> G["TestPassFail"]
```

Sources: [libs/langchain/tests/unit_tests/test_imports.py:14-47]()

This comprehensive import check ensures no broken imports or missing dependencies occur in core runtime.

Sources: [libs/langchain/scripts/lint_imports.sh:1-38](), [libs/langchain/tests/unit_tests/test_imports.py:1-165]()

---

## 3. Deprecated Re-Export Shims and Proxy Community Modules

### Background
`langchain_classic` historically proxies imports from `langchain_community` to provide backward compatibility (e.g., via `DEPRECATED_LOOKUP` dicts in package `__init__.py` files like `[libs/langchain/langchain_classic/embeddings/__init__.py:82-137]()`). However, new imports from `langchain_community` into the main repo are deprecated to limit dependency growth and maintain modularity.

### AST-Based Proxy Lookup Test
To enforce stability in legacy proxy imports, the test `test_no_more_changes_to_proxy_community()` scans all `__init__.py` files under `langchain_classic` and extracts `DEPRECATED_LOOKUP` dictionaries (defined as a `dict[str, str]`) via AST parsing (`[libs/langchain/tests/unit_tests/test_imports.py:85-133]()`).

It sums the length of sorted deprecated lookup entries and asserts that the total matches a fixed "evil magic number" of `38644` (`[libs/langchain/tests/unit_tests/test_imports.py:100-108]()`).

#### AST Extraction Flow Diagram
Title: "AST Deprecated Lookup Extraction"
```mermaid
graph TD
  Start["test_no_more_changes_to_proxy_community"] --> Files["Rglob langchain_classic init files"]
  Files --> Filter["Select only init files"]
  Filter --> Extract["extract_deprecated_lookup"]
  Extract -->|AST parse and find DEPRECATED_LOOKUP dict| Dict["_dict_from_ast"]
  Dict --> Accumulate["hash_ += len"]
  Accumulate --> Assert{"hash_ == 38644"}
  Assert -- True --> Pass["Test passes"]
  Assert -- False --> Fail["Raise Assertion"]
```

Sources: [libs/langchain/tests/unit_tests/test_imports.py:78-133]()

This mechanism acts as a sentinel to detect accidental expansion of legacy proxy imports.

Sources: [libs/langchain/langchain_classic/embeddings/__init__.py:82-137](), [libs/langchain/tests/unit_tests/test_imports.py:78-133]()

---

## 4. Summary Table of Key Serialization and Import Controls

| Mechanism | Location/Module | Role/Function |
|---|---|---|
| **Serializable Base** | `langchain_core.load.serializable` | Defines JSON snapshot format, secret masking, namespace IDs |
| **Serialization Functions** | `langchain_core.load.{load,loads,dumpd,dumps}` | Serialize and deserialize snapshots with secrets reinjection |
| **Import Lint Script** | `libs/langchain/scripts/lint_imports.sh` | Static checks to enforce strict import boundaries |
| **Import Unit Tests** | `libs/langchain/tests/unit_tests/test_imports.py` | Recursively verify all imports and `__all__` correctness |
| **Deprecated Lookup AST Test** | `libs/langchain/tests/unit_tests/test_imports.py` | Hash-based detection of changes in legacy proxy imports |
| **Snapshot Tests** | `libs/langchain/tests/unit_tests/load/test_dump.py` | Verify stable serialization output |

Sources: [libs/langchain/tests/unit_tests/load/test_dump.py:1-168](), [libs/langchain/tests/unit_tests/test_imports.py:1-165](), [libs/langchain/scripts/lint_imports.sh:1-38]()

---

## Additional Technical Notes

- The serialization tests demonstrate seamless integration with external partner packages such as `langchain_openai` and `langchain_community`, gracefully falling back or skipping tests if dependencies are missing (`[libs/langchain/tests/unit_tests/load/test_load.py:10-15]()`).
- Secrets serialization allows safe storage of sensitive info by replacing them with secure references keyed to environment variables, supporting flexible deployment configurations (`[libs/langchain/tests/unit_tests/load/test_dump.py:114-118]()`).
- The import linting infrastructure helps maintain the core package’s architectural integrity, crucial for LangChain’s stability and ease of maintenance (`[libs/langchain/scripts/lint_imports.sh:1-38]()`).
- Proxy community import deprecation is an ongoing design decision to push users toward explicit dependencies on community packages rather than shimming them stealthily (`[libs/langchain/tests/unit_tests/test_imports.py:78-108]()`).

Sources: [libs/langchain/tests/unit_tests/load/test_load.py:10-15](), [libs/langchain/tests/unit_tests/load/test_dump.py:114-118](), [libs/langchain/scripts/lint_imports.sh:1-38](), [libs/langchain/tests/unit_tests/test_imports.py:78-108]()

---

# Appendix: Visualization Bridging Natural Language to Code Entities

### Diagram 1: Serialization from NL Concept to Code Entities
Title: "Serialization Flow to Code Entities"
```mermaid
graph TD
  NL["User wants to Serialize or Deserialize LangChain Object"] -->|Serialize| Serializable["Serializable"]
  Serializable --> dumpd["dumpd"]
  dumpd --> dict_snapshot["dict_snapshot"]
  dict_snapshot --> dumps["dumps"]
  dumps --> json_str["json_str"]
  json_str --> loads["loads"]
  loads --> inst["Reconstructed Python Object"]

  subgraph Code Entities
    Serializable
    dumpd
    dumps
    loads
  end
```

Sources: [libs/langchain/tests/unit_tests/load/test_load.py:4-39](), [libs/langchain/tests/unit_tests/load/test_dump.py:14-30]()

### Diagram 2: Import Surface Validation Flow
Title: "Import Surface Verification to Code Modules"
```mermaid
graph LR
  Dev["Developer Commits Code"] -->|Run lint_imports.sh| LintScript["lint_imports.sh"]
  LintScript -->|Checks import boundaries| ImportChecks["git grep checks"]
  ImportChecks -->|Errors? No| PassCI["CI Passes"]
  ImportChecks -->|Errors? Yes| FailCI["CI Fails"]

  Dev -->|Runs pytest| ImportTest["test_imports.py"]
  ImportTest -->|Recursively Import All Modules| ModuleImports["importlib.import_module"]
  ModuleImports -->|Fetch __all__| AttributeChecks["getattr"]
  AttributeChecks -->|Errors? No| TestPass["Test Pass"]
  AttributeChecks -->|Errors? Yes| TestFail["Test Fail"]

  Dev -->|Runs AST Hash Test| ProxyCheck["test_no_more_changes_to_proxy_community"]
  ProxyCheck -->|Sum AST-extracted dict lengths| HashCheck["hash_ == 38644"]
  HashCheck -->|Matches| ProxyPass["Test Pass"]
  HashCheck -->|Mismatch| ProxyFail["Raise Assertion"]
```

Sources: [libs/langchain/scripts/lint_imports.sh:1-38](), [libs/langchain/tests/unit_tests/test_imports.py:14-108]()

---

### Sources
- [libs/langchain/tests/unit_tests/load/test_load.py:4-196]()
- [libs/langchain/tests/unit_tests/load/test_dump.py:1-168]()
- [libs/langchain/tests/unit_tests/test_imports.py:1-165]()
- [libs/langchain/scripts/lint_imports.sh:1-38]()
- [libs/langchain/langchain_classic/embeddings/__init__.py:82-137]()

---

# Page: Provider Integrations (libs/partners)

# Provider Integrations (libs/partners)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/anthropic/Makefile](libs/partners/anthropic/Makefile)
- [libs/partners/anthropic/README.md](libs/partners/anthropic/README.md)
- [libs/partners/chroma/Makefile](libs/partners/chroma/Makefile)
- [libs/partners/chroma/pyproject.toml](libs/partners/chroma/pyproject.toml)
- [libs/partners/chroma/uv.lock](libs/partners/chroma/uv.lock)
- [libs/partners/deepseek/Makefile](libs/partners/deepseek/Makefile)
- [libs/partners/deepseek/README.md](libs/partners/deepseek/README.md)
- [libs/partners/exa/Makefile](libs/partners/exa/Makefile)
- [libs/partners/fireworks/Makefile](libs/partners/fireworks/Makefile)
- [libs/partners/fireworks/README.md](libs/partners/fireworks/README.md)
- [libs/partners/groq/Makefile](libs/partners/groq/Makefile)
- [libs/partners/groq/README.md](libs/partners/groq/README.md)
- [libs/partners/huggingface/Makefile](libs/partners/huggingface/Makefile)
- [libs/partners/huggingface/README.md](libs/partners/huggingface/README.md)
- [libs/partners/huggingface/pyproject.toml](libs/partners/huggingface/pyproject.toml)
- [libs/partners/huggingface/uv.lock](libs/partners/huggingface/uv.lock)
- [libs/partners/mistralai/Makefile](libs/partners/mistralai/Makefile)
- [libs/partners/mistralai/README.md](libs/partners/mistralai/README.md)
- [libs/partners/mistralai/pyproject.toml](libs/partners/mistralai/pyproject.toml)
- [libs/partners/mistralai/uv.lock](libs/partners/mistralai/uv.lock)
- [libs/partners/nomic/Makefile](libs/partners/nomic/Makefile)
- [libs/partners/nomic/pyproject.toml](libs/partners/nomic/pyproject.toml)
- [libs/partners/nomic/uv.lock](libs/partners/nomic/uv.lock)
- [libs/partners/ollama/Makefile](libs/partners/ollama/Makefile)
- [libs/partners/ollama/README.md](libs/partners/ollama/README.md)
- [libs/partners/openai/Makefile](libs/partners/openai/Makefile)
- [libs/partners/openai/README.md](libs/partners/openai/README.md)
- [libs/partners/perplexity/README.md](libs/partners/perplexity/README.md)
- [libs/partners/qdrant/Makefile](libs/partners/qdrant/Makefile)
- [libs/partners/qdrant/pyproject.toml](libs/partners/qdrant/pyproject.toml)
- [libs/partners/qdrant/uv.lock](libs/partners/qdrant/uv.lock)
- [libs/partners/xai/Makefile](libs/partners/xai/Makefile)
- [libs/partners/xai/README.md](libs/partners/xai/README.md)

</details>



## Purpose and Scope
This section provides a high-level overview of the partner integration packages located under `libs/partners/` in the LangChain monorepo. These packages decouple third-party model, vector store, and tool provider SDKs from `langchain-core` and runtime packages, enabling independent versioning, releasing, and dependency management.

As a parent page, this section covers high-level architecture, shared conventions, conformance testing, and provider mapping. For deep technical details, refer to the child pages:
- [OpenAI Integration](#5.1) — ChatOpenAI/BaseChatOpenAI, Chat Completions vs Responses API, _compat output versions, client utils, Codex, embeddings and LLMs.
- [Anthropic Integration](#5.2) — ChatAnthropic message formatting, beta headers, built-in tools, caching, output parsers.
- [OpenAI-Compatible Providers](#5.3) — Groq, Fireworks, DeepSeek, xAI, Perplexity, OpenRouter chat models and their compat layers.
- [Local and Open-Source Providers](#5.4) — Ollama and HuggingFace chat models, LLMs, embeddings and pipelines.
- [Mistral AI Integration](#5.5) — ChatMistralAI and Mistral embeddings.
- [Vector Stores and Retrieval Partners](#5.6) — Chroma, Qdrant, Nomic embeddings, Exa retrievers/tools.
- [Typesafe Partner Package](#5.7) — langchain-typesafe classifier, client, experimental model router and auto-mode middleware.

Sources:
- `libs/partners/chroma/pyproject.toml:8`

---

## 1. Overview of Partner Package Architecture

Partner packages in `libs/partners/` follow a uniform layout powered by Hatchling [libs/partners/chroma/pyproject.toml:1-3]() and managed using the `uv` tool. Each provider package defines its own `pyproject.toml` configuration, specifying dependency constraints, development tools, and test dependencies while relying on common core abstractions in `langchain-core` [libs/partners/chroma/pyproject.toml:23-28](). Conformance tests are shared across packages by leveraging `langchain-tests` for quality assurance [libs/partners/chroma/pyproject.toml:51]().

The packages are versioned and released independently but depend on `langchain-core` for fundamental interfaces like chat models, embeddings, and vector stores.

Title: "Partner Package Dependency Graph"
```mermaid
graph TD
    subTypesafe["libs/partners/typesafe"]
    subChroma["libs/partners/chroma"]
    subMistralAI["libs/partners/mistralai"]
    subHuggingFace["libs/partners/huggingface"]
    subFireworks["libs/partners/fireworks"]
    subGroq["libs/partners/groq"]
    subOpenAI["libs/partners/openai"]
    subPerplexity["libs/partners/perplexity"]
    subQdrant["libs/partners/qdrant"]
    subNomic["libs/partners/nomic"]

    Core["libs/core (langchain-core)"]
    Tests["libs/standard-tests (langchain-tests)"]

    subOpenAI -->|depends on| Core
    subGroq -->|depends on| Core
    subFireworks -->|depends on| Core
    subHuggingFace -->|depends on| Core
    subMistralAI -->|depends on| Core
    subChroma -->|depends on| Core
    subTypesafe -->|depends on| Core
    subPerplexity -->|depends on| Core
    subQdrant -->|depends on| Core
    subNomic -->|depends on| Core

    subOpenAI -.->|tested via| Tests
    subGroq -.->|tested via| Tests
    subFireworks -.->|tested via| Tests
    subHuggingFace -.->|tested via| Tests
    subMistralAI -.->|tested via| Tests
    subChroma -.->|tested via| Tests
    subTypesafe -.->|tested via| Tests
    subPerplexity -.->|tested via| Tests
    subQdrant -.->|tested via| Tests
    subNomic -.->|tested via| Tests
```

Sources:  
- `libs/partners/chroma/pyproject.toml:23-28`  
- `libs/partners/huggingface/pyproject.toml:25-29`  
- `libs/partners/qdrant/pyproject.toml:24-28`  
- `libs/partners/nomic/pyproject.toml:24-28`  

---

## 2. Child Pages and Integration Index

The `libs/partners/` directory houses specialized integration packages tailored to different third-party providers, each implementing models, embeddings, clients, tools, or vector store connectors that conform to LangChain's core interfaces.

### 5.1 OpenAI Integration  
This package encapsulates primary OpenAI chat model classes such as `ChatOpenAI` and `BaseChatOpenAI`. It handles differences between Chat Completions and Responses API, supports multiple output compatibility versions, client utilities, Codex models, embeddings, and LLM wrappers.  
For details, see [OpenAI Integration](#5.1).

### 5.2 Anthropic Integration  
Focused on the Anthropic API, this package manages Anthropic message formatting conventions, usage of beta headers, built-in tools, caching strategies, and output parsers specialized for Anthropic's models.  
For details, see [Anthropic Integration](#5.2).

### 5.3 OpenAI-Compatible Providers  
Includes OpenAI-compatible providers such as Groq, Fireworks, DeepSeek, xAI, Perplexity, and OpenRouter. This package cluster provides adaptors and compatibility layers that allow these providers to be used interchangeably within LangChain.  
For details, see [OpenAI-Compatible Providers](#5.3).

### 5.4 Local and Open-Source Providers  
Focuses on local or open-source models including Ollama and HuggingFace [libs/partners/huggingface/pyproject.toml:7](). Provides implementations for chat models, generic LLMs, embeddings pipelines, and utilities for managing model hosting and inference locally or through external hubs.  
For details, see [Local and Open-Source Providers](#5.4).

### 5.5 Mistral AI Integration  
Targets Mistral AI's models with `ChatMistralAI` and associated Mistral embeddings [libs/partners/mistralai/pyproject.toml:6](). This package uses libraries like `httpx` and `tokenizers` for performant API calls and tokenizer handling.  
For details, see [Mistral AI Integration](#5.5).

### 5.6 Vector Stores and Retrieval Partners  
Encompasses connectors for vector stores and retrieval systems such as Chroma [libs/partners/chroma/pyproject.toml:6](), Qdrant [libs/partners/qdrant/pyproject.toml:6](), and Nomic embeddings [libs/partners/nomic/pyproject.toml:6](), along with Exa retrievers and tools that provide enhanced lookup and search capabilities.  
For details, see [Vector Stores and Retrieval Partners](#5.6).

### 5.7 Typesafe Partner Package  
Contains typesafe models, classifiers, client interfaces, an experimental model router, and auto-mode middleware enabling safer and more robust integrations for model orchestration.  
For details, see [Typesafe Partner Package](#5.7).

Sources:
- `libs/partners/huggingface/pyproject.toml:7`
- `libs/partners/chroma/pyproject.toml:6`
- `libs/partners/qdrant/pyproject.toml:6`
- `libs/partners/nomic/pyproject.toml:6`
- `libs/partners/mistralai/pyproject.toml:6`

---

## 3. Conformance and Validation

All partner integration packages include test suites that leverage the `langchain-tests` standard conformance tests to verify adherence to interface contracts for chat models, embeddings, and vector stores [libs/partners/chroma/pyproject.toml:51]().

Title: "Validation Workflow executing standard conformance test suites"
```mermaid
graph TD
    TestRunner["pytest_libs_partners_tests"] --> StandardSuite["langchain_tests_libs_standard_tests"]
    StandardSuite --> ChatModelConformance["BaseChatModel_Conformance"]
    StandardSuite --> EmbeddingConformance["Embeddings_Conformance"]
    StandardSuite --> VectorStoreConformance["VectorStore_Conformance"]

    ChatModelConformance --> ModelImpl["BaseChatModel_subclass"]
    EmbeddingConformance --> EmbedImpl["Embeddings_subclass"]
    VectorStoreConformance --> VSImpl["VectorStore_subclass"]
```

This automated conformance suite ensures all provider integrations behave reliably when plugged into the LangChain ecosystem.

Sources:  
- `libs/partners/chroma/pyproject.toml:51`  
- `libs/partners/huggingface/pyproject.toml:59`  
- `libs/partners/qdrant/pyproject.toml:57`  
- `libs/partners/nomic/pyproject.toml:50`  

---

## 4. Bridging Natural Language Providers to Code Entities

The following diagrams illustrate how popular natural language model providers relate to code entities in LangChain’s partner packages, helping developers quickly locate implementation specifics.

Title: "Mapping of Natural Language Providers to Core Chat Model Classes"
```mermaid
graph LR
    NL["NaturalLanguageSpace"] -->|implemented as| Code["CodeEntitySpace"]

    OpenAI["OpenAI"] --> ChatOpenAI["ChatOpenAI"]
    Anthropic["Anthropic"] --> ChatAnthropic["ChatAnthropic"]
    Fireworks["Fireworks"] --> FireworksChat["FireworksChat"]
    Groq["Groq"] --> GroqChat["GroqChat"]
    HuggingFace["HuggingFace"] --> HuggingFaceChat["HuggingFaceChat"]
    MistralAI["MistralAI"] --> ChatMistralAI["ChatMistralAI"]
    xAI["xAI"] --> xAIChat["xAIChat"]
    Perplexity["Perplexity"] --> PerplexityChat["PerplexityChat"]
    Ollama["Ollama"] --> ChatOllama["ChatOllama"]
    DeepSeek["DeepSeek"] --> DeepSeekChat["DeepSeekChat"]
```

Sources:
- `libs/partners/huggingface/pyproject.toml:1-173`
- `libs/partners/chroma/pyproject.toml:1-141`
- `libs/partners/qdrant/pyproject.toml:1-135`
- `libs/partners/nomic/pyproject.toml:1-125`
- `libs/partners/mistralai/pyproject.toml:1-133`

Title: "Directory Structure of Partner Packages and Key Entities"
```mermaid
graph LR
    subgraph langchain-partners
        OpenAI["openai_package"]
        Anthropic["anthropic_package"]
        Fireworks["fireworks_package"]
        Groq["groq_package"]
        HuggingFace["huggingface_package"]
        MistralAI["mistralai_package"]
        xAI["xai_package"]
        Perplexity["perplexity_package"]
        Ollama["ollama_package"]
        DeepSeek["deepseek_package"]
        Typesafe["typesafe_package"]
        VectorStores["vectorstores_package"]
    end

    OpenAI -->|contains| ChatOpenAI["ChatOpenAI_class"]
    Anthropic -->|contains| ChatAnthropic["ChatAnthropic_class"]
    Fireworks -->|contains| FireworksChat["FireworksChat_class"]
    Groq -->|contains| GroqChat["GroqChat_class"]
    HuggingFace -->|contains| HuggingFaceChat["HuggingFaceChat_class"]
    MistralAI -->|contains| ChatMistralAI["ChatMistralAI_class"]
    xAI -->|contains| xAIChat["xAIChat_class"]
    Perplexity -->|contains| PerplexityChat["PerplexityChat_class"]
    Ollama -->|contains| ChatOllama["ChatOllama_class"]
    DeepSeek -->|contains| DeepSeekChat["DeepSeekChat_class"]
    Typesafe -->|contains| TypesafeClient["Typesafe_client"]
    VectorStores -->|contains| ChromaQdrantNomic["VectorStore_connectors"]
```

Sources:
- `libs/partners/huggingface/pyproject.toml:1-173`
- `libs/partners/chroma/pyproject.toml:1-141`
- `libs/partners/qdrant/pyproject.toml:1-135`
- `libs/partners/nomic/pyproject.toml:1-125`
- `libs/partners/mistralai/pyproject.toml:1-133`

---

### Summary

The `libs/partners/` directory is architected to cleanly separate external provider SDKs from core LangChain abstractions, leveraging uniform build, testing, and dependency conventions. Each package targets a specific provider or ecosystem, exposing chat models, LLMs, embeddings, or vector store connectors that integrate seamlessly with the LangChain APIs. The strict usage of shared conformance tests ensures robustness and interchangeability.

For more detailed information on each specific integration, please visit the linked child pages:

- [OpenAI Integration](#5.1)  
- [Anthropic Integration](#5.2)  
- [OpenAI-Compatible Providers](#5.3)  
- [Local and Open-Source Providers](#5.4)  
- [Mistral AI Integration](#5.5)  
- [Vector Stores and Retrieval Partners](#5.6)  
- [Typesafe Partner Package](#5.7)  

Sources:  
- `libs/partners/chroma/pyproject.toml:1-141`  
- `libs/partners/huggingface/pyproject.toml:1-173`  
- `libs/partners/qdrant/pyproject.toml:1-135`  
- `libs/partners/nomic/pyproject.toml:1-125`
- `libs/partners/mistralai/pyproject.toml:1-133`

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/language_models/model_profile.py](libs/core/langchain_core/language_models/model_profile.py)
- [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml](libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml)
- [libs/partners/anthropic/tests/unit_tests/test_sonnet55.py](libs/partners/anthropic/tests/unit_tests/test_sonnet55.py)
- [libs/partners/openai/langchain_openai/_compat.py](libs/partners/openai/langchain_openai/_compat.py)
- [libs/partners/openai/langchain_openai/_version.py](libs/partners/openai/langchain_openai/_version.py)
- [libs/partners/openai/langchain_openai/chat_models/_client_utils.py](libs/partners/openai/langchain_openai/chat_models/_client_utils.py)
- [libs/partners/openai/langchain_openai/chat_models/_compat.py](libs/partners/openai/langchain_openai/chat_models/_compat.py)
- [libs/partners/openai/langchain_openai/chat_models/base.py](libs/partners/openai/langchain_openai/chat_models/base.py)
- [libs/partners/openai/langchain_openai/chat_models/codex.py](libs/partners/openai/langchain_openai/chat_models/codex.py)
- [libs/partners/openai/langchain_openai/data/profile_augmentations.toml](libs/partners/openai/langchain_openai/data/profile_augmentations.toml)
- [libs/partners/openai/pyproject.toml](libs/partners/openai/pyproject.toml)
- [libs/partners/openai/tests/integration_tests/chat_models/test_azure.py](libs/partners/openai/tests/integration_tests/chat_models/test_azure.py)
- [libs/partners/openai/tests/integration_tests/chat_models/test_base.py](libs/partners/openai/tests/integration_tests/chat_models/test_base.py)
- [libs/partners/openai/tests/integration_tests/chat_models/test_responses_api.py](libs/partners/openai/tests/integration_tests/chat_models/test_responses_api.py)
- [libs/partners/openai/tests/integration_tests/llms/test_azure.py](libs/partners/openai/tests/integration_tests/llms/test_azure.py)
- [libs/partners/openai/tests/unit_tests/chat_models/test_base.py](libs/partners/openai/tests/unit_tests/chat_models/test_base.py)
- [libs/partners/openai/tests/unit_tests/chat_models/test_client_utils.py](libs/partners/openai/tests/unit_tests/chat_models/test_client_utils.py)
- [libs/partners/openai/tests/unit_tests/chat_models/test_codex.py](libs/partners/openai/tests/unit_tests/chat_models/test_codex.py)
- [libs/partners/openai/tests/unit_tests/chat_models/test_stream_chunk_timeout.py](libs/partners/openai/tests/unit_tests/chat_models/test_stream_chunk_timeout.py)
- [libs/partners/openai/tests/unit_tests/test_compat.py](libs/partners/openai/tests/unit_tests/test_compat.py)
- [libs/partners/openai/tests/unit_tests/test_secrets.py](libs/partners/openai/tests/unit_tests/test_secrets.py)
- [libs/partners/openai/uv.lock](libs/partners/openai/uv.lock)

</details>



## Purpose and Scope

The `langchain-openai` partner package located at `libs/partners/openai/` bridges OpenAI's API and models with LangChain's core abstractions `[libs/partners/openai/pyproject.toml:5-30]()`. It provides comprehensive support for OpenAI chat models (`ChatOpenAI`), completion models, embeddings, and specialized runtimes such as Codex `[libs/partners/openai/langchain_openai/chat_models/base.py:1-236]()`. This integration manages modern OpenAI features like function calling, tool integration, and the Responses API while maintaining backward compatibility and robust transport configuration.

As a parent page, this section provides a high-level overview of the integration components. For deep technical details regarding Azure wrappers or the test suite, refer to the child pages:
- For Azure-specific deployments, authentication, and secrets, see [Azure OpenAI and Embeddings/LLMs](#5.1.1).
- For streaming tests, VCR cassettes, and standard snapshots, see [OpenAI Test Suite, Cassettes and Snapshots](#5.1.2).

Sources: `[libs/partners/openai/pyproject.toml:5-30]`, `[libs/partners/openai/langchain_openai/chat_models/base.py:1-236]()`

---

## 1. ChatOpenAI and Model Architecture

`ChatOpenAI` is the principal class encapsulating OpenAI chat model interactions, extending the base LangChain chat model abstraction `BaseChatModel` from `langchain-core` `[libs/partners/openai/langchain_openai/chat_models/base.py:65-236]()`. It manages message serialization, role mapping, response parsing into `ChatGeneration` and `ChatResult` types, tool calling, and model profile resolution `[libs/partners/openai/langchain_openai/chat_models/base.py:194-201]()`. Model profiles, defined in `libs/partners/openai/langchain_openai/data/profile_augmentations.toml`, specify capabilities like `structured_output`, `tool_calling`, and `reasoning_effort_levels` for various OpenAI models `[libs/partners/openai/tests/unit_tests/chat_models/test_base.py:157-200]()`.

Diagram: Natural Language to Code Entity Space: OpenAI Chat Models
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_PROMPT["User Prompt / Chat History"]
        NL_RESP["Generated Model Response & Tool Calls"]
    end

    subgraph "CodeEntitySpace"
        BASE_MODEL["BaseChatModel (langchain_core)"]
        CHAT_OPENAI["ChatOpenAI (libs/partners/openai/langchain_openai/chat_models/base.py)"]
        CLIENT_UTILS["_client_utils.py (HTTPX / Transport)"]
        COMPAT["_compat.py (Output Versions)"]
        OAI_SDK["openai SDK Client"]
        MODEL_PROFILE["ModelProfileRegistry (_PROFILES)"]
    end

    NL_PROMPT --> CHAT_OPENAI
    BASE_MODEL --> CHAT_OPENAI
    CHAT_OPENAI --> CLIENT_UTILS
    CHAT_OPENAI --> COMPAT
    CLIENT_UTILS --> OAI_SDK
    OAI_SDK --> NL_RESP
    MODEL_PROFILE --> CHAT_OPENAI
```

Sources: `[libs/partners/openai/langchain_openai/chat_models/base.py:65-236]`, `[libs/partners/openai/langchain_openai/chat_models/_client_utils.py:1-184]()`, `[libs/partners/openai/langchain_openai/data/profile_augmentations.toml:1-210]()`, `[libs/partners/openai/tests/unit_tests/chat_models/test_base.py:157-200]()`

---

## 2. Chat Completions vs. Responses API

`ChatOpenAI` supports two primary interaction modes with OpenAI's services:
- **Chat Completions API**: The traditional stateless chat request-response interaction supporting text and function call completions.
- **Responses API**: A stateful API enabling longer context management, server-side tool integration, previous response tracking via `previous_response_id`, built-in previews like `web_search_preview`, and captured reasoning details `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_api.py:83-160]()`. This API also provides richer output structures including `incomplete_details` for truncated responses `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_api.py:83-100]()`.

Users activate the Responses API by setting `use_responses_api=True` on `ChatOpenAI` `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_api.py:83-86]()`.

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_api.py:83-160]()`

---

## 3. Output Versions and Compatibility Layer

To bridge evolving API response schemas, the package supports multiple output configurations via the `output_version` parameter on `ChatOpenAI` `[libs/partners/openai/langchain_openai/chat_models/_compat.py:1-66]()`.

| Output Version | Description |
| --- | --- |
| `None` or `'v0'` | Legacy v0.3 format storing reasoning, tool outputs, and refusals inside `AIMessage.additional_kwargs` `[libs/partners/openai/langchain_openai/chat_models/_compat.py:91-159]()` |
| `'responses/v1'` | Native Responses API style retaining item sequencing by representing reasoning items, tool calls, and text blocks directly within the `AIMessage.content` list `[libs/partners/openai/langchain_openai/chat_models/_compat.py:35-59]()` |

The module `_compat.py` implements transparent conversion functions used internally by `ChatOpenAI` to maintain consistency across versions `[libs/partners/openai/langchain_openai/_compat.py:1-45]()`.

Sources: `[libs/partners/openai/langchain_openai/chat_models/_compat.py:1-45]()`

---

## 4. Client Utilities and HTTP Transport Tuning

HTTP communication with OpenAI is managed using configurable, cached HTTPX clients `[libs/partners/openai/langchain_openai/chat_models/_client_utils.py:1-184]()`. The client utilities handle proxy resolution, socket option filtering (such as TCP keepalive and user timeout parameters), timeout configuration, and chunk-level wall-clock streaming bounds `[libs/partners/openai/langchain_openai/chat_models/_client_utils.py:1-9]()`. These utilities ensure robust and efficient communication, even in environments with strict network policies or intermittent connectivity.

Diagram: Natural Language Space to Code Entity Space: Client Transport Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_REQ["Streaming SSE Token Stream / User Query"]
    end

    subgraph "CodeEntitySpace"
        INIT["ChatOpenAI(timeout, base_url, proxy)"]
        RESOLVE_API_KEYS["_resolve_sync_and_async_api_keys()"]
        BUILD_SYNC_CLIENT["_build_proxied_sync_httpx_client()"]
        BUILD_ASYNC_CLIENT["_build_proxied_async_httpx_client()"]
        DEFAULT_SOCKET_OPTS["_default_socket_options()"]
        FILTER_SUPPORTED_OPTS["_filter_supported()"]
        ASTREAM_TIMEOUT["_astream_with_chunk_timeout()"]
        
        NL_REQ --> INIT
        INIT --> RESOLVE_API_KEYS
        RESOLVE_API_KEYS --> BUILD_SYNC_CLIENT
        RESOLVE_API_KEYS --> BUILD_ASYNC_CLIENT
        BUILD_SYNC_CLIENT --> DEFAULT_SOCKET_OPTS
        BUILD_ASYNC_CLIENT --> DEFAULT_SOCKET_OPTS
        DEFAULT_SOCKET_OPTS --> FILTER_SUPPORTED_OPTS
        FILTER_SUPPORTED_OPTS --> BUILD_SYNC_CLIENT
        FILTER_SUPPORTED_OPTS --> BUILD_ASYNC_CLIENT
        BUILD_ASYNC_CLIENT --> ASTREAM_TIMEOUT
    end
```

Sources: `[libs/partners/openai/langchain_openai/chat_models/_client_utils.py:1-184]`, `[libs/partners/openai/langchain_openai/chat_models/base.py:149-161]()`

---

## 5. Codex, Embeddings, and Legacy LLMs

In addition to standard chat models, the package provides specialized integrations:
- **Codex Runtimes**: `_ChatOpenAICodex` provides experimental wrappers targeting ChatGPT Codex endpoints with OAuth-based authentication and header injection `[libs/partners/openai/langchain_openai/chat_models/codex.py:1-140]()`. It enforces specific `base_url` and `api_key` handling to ensure secure token usage `[libs/partners/openai/tests/unit_tests/chat_models/test_codex.py:123-151]()`.
- **Embeddings and LLMs**: `OpenAIEmbeddings` and legacy completion models are integrated to support vector representations and older text generation interfaces.

Sources: `[libs/partners/openai/langchain_openai/chat_models/codex.py:1-140]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_codex.py:123-151]()`

---

## Child Pages

For more granular technical details, explore the child pages of this section:
- [Azure OpenAI and Embeddings/LLMs](#5.1.1) — Detailed coverage of `AzureChatOpenAI`, Azure-specific embeddings, and enterprise secrets handling.
- [OpenAI Test Suite, Cassettes and Snapshots](#5.1.2) — Comprehensive documentation of streaming test harnesses, VCR cassette recording, and syrupy snapshot assertions.

Sources: `[libs/partners/openai/pyproject.toml:1-30]()`

---

# Page: Azure OpenAI and Embeddings/LLMs

# Azure OpenAI and Embeddings/LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/openai/langchain_openai/chat_models/azure.py](libs/partners/openai/langchain_openai/chat_models/azure.py)
- [libs/partners/openai/langchain_openai/embeddings/azure.py](libs/partners/openai/langchain_openai/embeddings/azure.py)
- [libs/partners/openai/langchain_openai/embeddings/base.py](libs/partners/openai/langchain_openai/embeddings/base.py)
- [libs/partners/openai/langchain_openai/llms/azure.py](libs/partners/openai/langchain_openai/llms/azure.py)
- [libs/partners/openai/langchain_openai/llms/base.py](libs/partners/openai/langchain_openai/llms/base.py)
- [libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw.yaml.gz](libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw_async.yaml.gz](libs/partners/openai/tests/cassettes/test_langchain_openai_embeddings_equivalent_to_raw_async.yaml.gz)
- [libs/partners/openai/tests/integration_tests/embeddings/test_azure.py](libs/partners/openai/tests/integration_tests/embeddings/test_azure.py)
- [libs/partners/openai/tests/integration_tests/embeddings/test_base.py](libs/partners/openai/tests/integration_tests/embeddings/test_base.py)
- [libs/partners/openai/tests/unit_tests/chat_models/test_azure.py](libs/partners/openai/tests/unit_tests/chat_models/test_azure.py)
- [libs/partners/openai/tests/unit_tests/conftest.py](libs/partners/openai/tests/unit_tests/conftest.py)
- [libs/partners/openai/tests/unit_tests/embeddings/test_azure_embeddings.py](libs/partners/openai/tests/unit_tests/embeddings/test_azure_embeddings.py)
- [libs/partners/openai/tests/unit_tests/embeddings/test_base.py](libs/partners/openai/tests/unit_tests/embeddings/test_base.py)
- [libs/partners/openai/tests/unit_tests/llms/test_base.py](libs/partners/openai/tests/unit_tests/llms/test_base.py)

</details>



This page details the implementation of Azure OpenAI integrations within the `langchain-openai` partner package (`libs/partners/openai/`). It covers the core wrapper classes (`AzureChatOpenAI`, `AzureOpenAIEmbeddings`, `AzureOpenAI`), their parameter mapping to the underlying `openai` SDK client, and comprehensive secrets and credential handling (including API keys, Azure Active Directory tokens, and Workload Identity).

---

## 1. Core Integration Classes

Azure OpenAI services require specific endpoint URLs, deployment names, and API versions that differ from standard OpenAI API usage. The `langchain-openai` package provides dedicated wrappers that extend base OpenAI classes to handle these Azure-specific parameters and client initializations.

### AzureChatOpenAI

`AzureChatOpenAI` extends `BaseChatOpenAI` to interact with Azure OpenAI chat completion deployments [libs/partners/openai/langchain_openai/chat_models/azure.py:65-133]().  
Key features:  
- Requires `azure_deployment` name which specifies the deployment in Azure AI platform.  
- Supports `azure_endpoint` URL, `api_version` for Azure's OpenAI REST API.  
- Supports `openai_api_key` and Azure Active Directory tokens (`azure_ad_token`), including dynamic providers.  
- Passes through additional parameters directly to `openai.AzureOpenAI.chat.completions.create(...)`.  
- Supports streaming, retries, and other standard LLM options.

Example instantiation:

```python
from langchain_openai import AzureChatOpenAI

model = AzureChatOpenAI(
    azure_deployment="your-deployment-name",
    api_version="2024-05-01-preview",
    azure_endpoint="https://your-endpoint.openai.azure.com/",
)
```

When invoking, `AzureChatOpenAI` converts the message list into format suitable for Azure's OpenAI chat completion API, calling the `openai.AzureOpenAI` client under the hood.

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:65-133`()

---

### AzureOpenAIEmbeddings

`AzureOpenAIEmbeddings` inherits from `OpenAIEmbeddings` and provides embedding vector computation using Azure-hosted models [libs/partners/openai/langchain_openai/embeddings/azure.py:16-160]().  
Key features:  
- Supports `azure_endpoint`, `azure_deployment` for the Azure resource and model deployment.  
- Defaults `chunk_size` to 2048 to optimize batch embedding calls for Azure limits [libs/partners/openai/langchain_openai/embeddings/azure.py:159-160]().  
- Supports Azure API versioning and authentication via environment variables or explicit parameters (`AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION`).  
- Supports both synchronous and asynchronous embedding requests.  
- Transparently manages input text chunking, token length constraints, and response aggregation.

Example instantiation:

```python
from langchain_openai import AzureOpenAIEmbeddings

embeddings = AzureOpenAIEmbeddings(
    model="text-embedding-3-large",
    azure_endpoint="https://your-endpoint.openai.azure.com/",
    azure_deployment="your-deployment-name",
    api_version="2024-02-01",
)
```

Sources:
- `libs/partners/openai/langchain_openai/embeddings/azure.py:16-160`()
- `libs/partners/openai/langchain_openai/embeddings/azure.py:159-160`()

---

### AzureOpenAI

`AzureOpenAI` extends `BaseOpenAI` for legacy large language model completions on Azure [libs/partners/openai/langchain_openai/llms/azure.py:21-162]().  
Key features:  
- Accepts `azure_endpoint`, `deployment_name`, and `openai_api_version` parameters for Azure usage.  
- Validates environment config correctness, e.g. disallowing incompatible streaming + batching options [libs/partners/openai/langchain_openai/llms/azure.py:130-137]().  
- Ensures the Azure endpoint URL path ends with `/openai` (required by the SDK) or raises ValueError otherwise [libs/partners/openai/langchain_openai/llms/azure.py:142-152]().  
- Supports `openai_api_key` or Azure Active Directory tokens for authentication.  
- Handles retries, timeouts, and other LLM invocation params identical to OpenAI models but specialized for Azure.

Example instantiation:

```python
from langchain_openai import AzureOpenAI

llm = AzureOpenAI(
    azure_deployment="mydeployment",
    azure_endpoint="https://myresource.openai.azure.com/",
    api_version="2023-05-15",
    openai_api_key="your-api-key",
)
```

Sources:
- `libs/partners/openai/langchain_openai/llms/azure.py:21-162`()
- `libs/partners/openai/langchain_openai/llms/azure.py:130-137`()
- `libs/partners/openai/langchain_openai/llms/azure.py:142-152`()

---

## 2. Architecture and Entity Mapping

This diagram maps natural language system terminology to precise code entities and SDK clients for Azure OpenAI, bridging Natural Language Space to Code Entity Space.

Title: "Azure OpenAI Component Architecture"
```mermaid
graph TD
  NL_AzureChat[""Natural Language: Azure Chat Model""]
  NL_AzureEmb[""Natural Language: Azure Embeddings""]
  NL_AzureLLM[""Natural Language: Azure Legacy LLM""]

  NL_AzureChat -->|Instantiates| AzureChatOpenAI[""AzureChatOpenAI libs/partners/openai/langchain_openai/chat_models/azure.py""]
  NL_AzureEmb -->|Instantiates| AzureOpenAIEmbeddings[""AzureOpenAIEmbeddings libs/partners/openai/embeddings/azure.py""]
  NL_AzureLLM -->|Instantiates| AzureOpenAI[""AzureOpenAI libs/partners/openai/llms/azure.py""]

  AzureChatOpenAI -->|Extends| BaseChatOpenAI[""BaseChatOpenAI libs/partners/openai/chat_models/base.py""]
  AzureOpenAIEmbeddings -->|Extends| OpenAIEmbeddings[""OpenAIEmbeddings libs/partners/openai/embeddings/base.py""]
  AzureOpenAI -->|Extends| BaseOpenAI[""BaseOpenAI libs/partners/openai/llms/base.py""]

  AzureChatOpenAI -->|Calls| OpenAI_SDK[""openai.AzureOpenAI""]
  AzureOpenAIEmbeddings -->|Calls| OpenAI_SDK
  AzureOpenAI -->|Calls| OpenAI_SDK
```

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:65-133`()
- `libs/partners/openai/langchain_openai/embeddings/azure.py:16-160`()
- `libs/partners/openai/langchain_openai/llms/azure.py:21-162`()

---

## 3. Secrets Handling and Credential Management

Azure OpenAI models support multiple authentication modes including explicit API keys, Azure Active Directory tokens, dynamic token callables, and Workload Identity when running in Kubernetes.

### Secrets Storage and Masking

- Secret-related fields such as `openai_api_key` and `azure_ad_token` are stored as `pydantic.SecretStr` [libs/partners/openai/langchain_openai/chat_models/azure.py:18](). This prevents API keys or tokens from appearing in logs or when printing model instances.  
- Secrets can be provided directly as string, `SecretStr`, or as environment variables [libs/partners/openai/langchain_openai/chat_models/azure.py:16]().

### Azure Workload Identity Integration

Azure Workload Identity allows in-cluster Kubernetes pods to authenticate securely without static secrets.

- On initialization, `AzureChatOpenAI` checks presence of environment variables:  
  `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_FEDERATED_TOKEN_FILE` [libs/partners/openai/langchain_openai/chat_models/azure.py:33-37]().  
- If all present, attempts dynamic import of the `azure.identity` and `azure.identity.aio` packages [libs/partners/openai/langchain_openai/chat_models/azure.py:46-47]().  
- Calls `_get_azure_workload_identity_token_providers()` which uses `WorkloadIdentityCredential()` against Azure OpenAI scope (`https://cognitiveservices.azure.com/.default`) to obtain sync and async token providers [libs/partners/openai/langchain_openai/chat_models/azure.py:40-58]().  
- These token providers are bound to the model instance (`azure_ad_token_provider` and `azure_ad_async_token_provider`) and used for authentication transparently [libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:79-80]().  
- If the necessary packages aren't installed, it falls back to standard API key or static token usage [libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:136-137]().

Title: "Azure Workload Identity Authentication Flow"
```mermaid
graph TD
  Init[""AzureChatOpenAI Initialization""] --> CheckEnv{""Check Env Vars AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_FEDERATED_TOKEN_FILE"0}
  CheckEnv -->|Present| ImportAzureId[""import_module('azure.identity') & 'azure.identity.aio' libs/partners/openai/langchain_openai/chat_models/azure.py:46-47""]
  CheckEnv -->|Missing| StandardAuth[""Use API Key or Azure AD Token""]
  ImportAzureId -->|Success| BindProviders[""_get_azure_workload_identity_token_providers() -> WorkloadIdentityCredential() libs/partners/openai/langchain_openai/chat_models/azure.py:40-58""]
  ImportAzureId -->|ImportError| Fallback[""Return None, None libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:136-137""]
  BindProviders --> AssignProviders[""Assign to azure_ad_token_provider and azure_ad_async_token_provider libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:79-80""]
```

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:18`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:16`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:33-37`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:46-47`()
- `libs/partners/openai/langchain_openai/chat_models/azure.py:40-58`()
- `libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:79-80`()
- `libs/partners/openai/tests/unit_tests/chat_models/test_azure.py:136-137`()

---

## 4. Summary Table of Azure Integration Classes

| Class Name            | Module Path                             | Base Class           | Key Env Variables                                  |
|-----------------------|---------------------------------------|----------------------|---------------------------------------------------|
| `AzureChatOpenAI`     | `langchain_openai.chat_models.azure`  | `BaseChatOpenAI`     | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` |
| `AzureOpenAIEmbeddings` | `langchain_openai.embeddings.azure`   | `OpenAIEmbeddings`   | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` |
| `AzureOpenAI`         | `langchain_openai.llms.azure`          | `BaseOpenAI`         | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_VERSION` |

Sources:
- `libs/partners/openai/langchain_openai/chat_models/azure.py:1-191`()
- `libs/partners/openai/langchain_openai/embeddings/azure.py:1-160`()
- `libs/partners/openai/langchain_openai/llms/azure.py:1-162`()

---

# Summary

The Azure OpenAI integration in LangChain provides specialized client wrappers for Azure's OpenAI services that respect its distinct API endpoint, deployment management, versioning, and authentication methods. These wrappers extend LangChain's existing base classes for chat, embeddings, and text LLMs, leveraging the underlying `openai` SDK's Azure support.

Secrets and tokens are securely handled with Pydantic's `SecretStr` to prevent accidental leakage, and Kubernetes Workload Identity integration dynamically injects bearer tokens for seamless authentication in cloud-native environments.

---

# Page: OpenAI Test Suite, Cassettes and Snapshots

# OpenAI Test Suite, Cassettes and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/fireworks/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/fireworks/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/groq/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/groq/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/mistralai/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/mistralai/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz](libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_image_generation_multi_turn.yaml.gz](libs/partners/openai/tests/cassettes/test_image_generation_multi_turn.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_image_generation_streaming.yaml.gz](libs/partners/openai/tests/cassettes/test_image_generation_streaming.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_mcp_builtin.yaml.gz](libs/partners/openai/tests/cassettes/test_mcp_builtin.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz](libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_reasoning.yaml.gz](libs/partners/openai/tests/cassettes/test_reasoning.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_stream_encrypted_reasoning.yaml.gz](libs/partners/openai/tests/cassettes/test_stream_encrypted_reasoning.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_stream_reasoning_summary.yaml.gz](libs/partners/openai/tests/cassettes/test_stream_reasoning_summary.yaml.gz)
- [libs/partners/openai/tests/cassettes/test_web_search.yaml.gz](libs/partners/openai/tests/cassettes/test_web_search.yaml.gz)
- [libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py](libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py)
- [libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py](libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py)
- [libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py](libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py)
- [libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr](libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr)
- [libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr](libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr)
- [libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py](libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py)
- [libs/partners/xai/tests/unit_tests/__snapshots__/test_chat_models_standard.ambr](libs/partners/xai/tests/unit_tests/__snapshots__/test_chat_models_standard.ambr)

</details>



## Purpose and Scope
This page documents the testing architecture for the `langchain-openai` partner package located at `libs/partners/openai`. It covers the standardized conformance test suites integrated from `langchain-tests`, detailed unit and integration tests for both traditional Chat Completions and the newer OpenAI Responses API, responses streaming validation, VCR cassette usage for HTTP interaction mocking, and Syrupy snapshot testing for serialization and constructor mappings.

---

## 1. Standard Conformance Test Suites

The `langchain-openai` package validates its models against LangChain’s common testing interfaces through inheritance from `ChatModelIntegrationTests` (for full integration-level tests) and `ChatModelUnitTests` (for isolated unit testing). These test suites confirm compatibility with core LangChain features such as:

- Image and PDF input support
- JSON mode (structured prompts/responses)
- Support for Anthropic inputs
- Usage metadata reporting
- Streamed response handling
- Cache-read and reasoning output capabilities

### Key Test Classes

| Test Class               | Type         | Description                                             | Defined In |
|--------------------------|--------------|---------------------------------------------------------|------------|
| `TestOpenAIStandard`     | Integration  | Tests `ChatOpenAI` specifying the `gpt-4o-mini` model with capabilities enabled, such as image and cache reading inputs. | `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-24]()` |
| `TestOpenAIResponses`    | Integration  | Extends `TestOpenAIStandard` but uses the OpenAI Responses API via `"use_responses_api": True`. | `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py:16-24]()` |
| `TestAzureOpenAIStandard`| Integration  | Tests Azure-specific deployment configuration in `AzureChatOpenAI`. | `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:15-27]()` |
| `TestAzureOpenAIResponses`| Integration | Azure variant validating Responses API usage. | `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:41-54]()` |
| `TestOpenAIStandard` (Unit) | Unit      | Unit tests for `ChatOpenAI` covering environment variable mapping, serialization, and parameter defaults without network calls. | `[libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py:9-19]()` |

### Diagram: Test Class Inheritance Hierarchy (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["Standard Conformance Suite"] --> B["ChatModelIntegrationTests"]
    A2["Unit Conformance Suite"] --> B2["ChatModelUnitTests"]
    
    B --> C["TestOpenAIStandard<br/>libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py"]
    B --> D["TestAzureOpenAIStandard<br/>libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py"]
    
    C --> E["TestOpenAIResponses<br/>libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py"]
    D --> F["TestAzureOpenAIResponses<br/>libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py"]
    
    B2 --> G["TestOpenAIStandard<br/>libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py"]
```

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-24]`, `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py:16-24]`, `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:15-54]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py:9-19]`

---

## 2. Responses API and Streaming Test Architecture

The OpenAI Responses API exposes a streaming interface with granular server-sent events delivering partial outputs, reasoning steps, usage data, and final completions. LangChain’s partner package models (`ChatOpenAI`) process this complex event stream into LangChain-compatible message chunks. Testing this processing pipeline involves:

- A complete mock event stream fixture array `responses_stream` with various event types including `ResponseCreatedEvent`, `ResponseInProgressEvent`, `ResponseOutputItemAddedEvent`, and multiple reasoning summary delta events `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:63-125]()`.
- The key transformation function `_convert_responses_chunk_to_generation_chunk` converts each raw Responses API chunk to a LangChain `AIMessageChunk` or `BaseMessageChunk` to represent incremental message parts `[libs/partners/openai/chat_models/base.py]()`.
- Validation of the event stream structure and lifecycle is asserted using utility `assert_valid_event_stream` to ensure consistency and correct event sequencing `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:10]()`.
- Mock async/sync context managers enable simulated streaming behavior in unit tests `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:56-59]()`.

### Diagram: Responses Streaming Event Processing Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    A["OpenAI Responses API Event Stream<br/>responses_stream"] --> B["ResponseCreatedEvent / ResponseInProgressEvent"]
    A --> C["ResponseOutputItemAddedEvent"]
    A --> D["ResponseReasoningSummaryTextDeltaEvent"]
    A --> E["ResponseTextDeltaEvent"]
    
    B --> F["_convert_responses_chunk_to_generation_chunk<br/>libs/partners/openai/chat_models/base.py"]
    C --> F
    D --> F
    E --> F
    
    F --> G["AIMessageChunk / BaseMessageChunk<br/>langchain_core.messages"]
    G --> H["assert_valid_event_stream<br/>langchain_tests.utils.stream_lifecycle"]
```

Sources: `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:11-33]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:53-55]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:63-125]`

---

## 3. VCR Cassettes and Network Mocking

Integration tests engage with the OpenAI API live by default but can record and replay via VCR cassettes to economize test runs and avoid API rate limits or instabilities.

- The boolean property `enable_vcr_tests` in test classes controls VCR usage, returning `True` in most LangChain OpenAI integration tests `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:59-60]()`.
- Recorded cassettes are gzipped YAML files located in the `libs/partners/openai/tests/cassettes` directory. These files store HTTP request and response pairs that allow test replay.
- Example cassettes:
  - `test_code_interpreter.yaml.gz`: Contains interactions for code interpreter scenarios `[libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz:1-23]()`.
  - `test_mcp_builtin_zdr.yaml.gz`: Contains complex multi-turn reasoning interactions `[libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz]()`.
- Such cassettes ensure that tests are deterministic and do not depend on network connectivity or fluctuating API states.

### Diagram: Network Mocking Flow with VCR Cassettes

```mermaid
graph TD
    T["Integration Test<br/>TestOpenAIStandard"] -->|HTTP| O["OpenAI API Server"]
    T -->|Records/Replays| VCR["VCR Manager<br/>libs/partners/openai/tests/cassettes/*.yaml.gz"]
    O -->|HTTP Response| T
    VCR -->|Provides Recorded Response| T
```

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:59-60]`, `[libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz:1-23]`, `[libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz]()`

---

## 4. Syrupy Snapshots (`.ambr`)

To ensure backward-compatible serialization and config schema stability, the tests use Syrupy snapshotting to capture precise dictionary representations of model constructors and serialized objects. This includes:

- Capturing serialized constructor configs like model name, tokens, API keys (mocked secret references), endpoints, and streaming settings.
- Verification that subsequent serialization or deserialization changes do not break compatibility without explicit update.
- Snapshots are saved as `.ambr` files in `libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/`.

### Example Files

| Snapshot File                                                | Purpose                                  | Defined In |
|--------------------------------------------------------------|------------------------------------------|------------|
| `test_base_standard.ambr`                                    | Serializes `ChatOpenAI` default constructor output | `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr:1-31]()` |
| `test_azure_standard.ambr`                                   | Serializes `AzureChatOpenAI` constructor config | `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr:1-37]()` |
| `test_responses_standard.ambr`                              | Captures `ChatOpenAI` constructor with Responses API enabled | `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_responses_standard.ambr]()` |

These snapshots play a critical role in the CI pipeline to automatically detect unintended changes in external API config mapping or serialized structure.

Sources: `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr:1-31]`, `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr:1-37]`, `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_responses_standard.ambr]()`

---

## Summary Diagram: LangChain Test Structure and OpenAI Partner Integration

```mermaid
flowchart LR
    NL["Natural Language Tests"]
    CI["ChatModelIntegrationTests"]
    CU["ChatModelUnitTests"]
    M["Models"]
    S["Streaming"]
    VCR["VCR Cassettes"]
    SNAP["Syrupy Snapshots"]
    RESP["OpenAI Responses API"]
    CC["Chat Completions API"]
    OPENAI["libs/partners/openai"]

    NL --> CI
    NL --> CU

    CI --> M
    CU --> M

    M --> CC["ChatOpenAI, AzureChatOpenAI"]
    M --> RESP

    RESP --> S["_convert_responses_chunk_to_generation_chunk"]

    CI --> VCR
    CU --> SNAP

    OPENAI --> CI
    OPENAI --> CU
    OPENAI --> VCR
    OPENAI --> SNAP
    OPENAI --> RESP
```

Sources: `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-75]`, `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:1-125]`

---

## References

- `[libs/partners/openai/tests/integration_tests/chat_models/test_base_standard.py:16-75]()`
- `[libs/partners/openai/tests/integration_tests/chat_models/test_responses_standard.py:16-89]()`
- `[libs/partners/openai/tests/integration_tests/chat_models/test_azure_standard.py:15-54]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_stream.py:1-125]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/test_base_standard.py:9-19]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/test_responses_standard.py]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_base_standard.ambr:1-31]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_azure_standard.ambr:1-37]()`
- `[libs/partners/openai/tests/unit_tests/chat_models/__snapshots__/test_responses_standard.ambr]()`
- `[libs/partners/openai/tests/cassettes/test_code_interpreter.yaml.gz:1-23]()`
- `[libs/partners/openai/tests/cassettes/test_mcp_builtin_zdr.yaml.gz]()`

---

# Page: Anthropic Integration

# Anthropic Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/anthropic/langchain_anthropic/_version.py](libs/partners/anthropic/langchain_anthropic/_version.py)
- [libs/partners/anthropic/langchain_anthropic/chat_models.py](libs/partners/anthropic/langchain_anthropic/chat_models.py)
- [libs/partners/anthropic/langchain_anthropic/experimental.py](libs/partners/anthropic/langchain_anthropic/experimental.py)
- [libs/partners/anthropic/langchain_anthropic/llms.py](libs/partners/anthropic/langchain_anthropic/llms.py)
- [libs/partners/anthropic/langchain_anthropic/output_parsers.py](libs/partners/anthropic/langchain_anthropic/output_parsers.py)
- [libs/partners/anthropic/pyproject.toml](libs/partners/anthropic/pyproject.toml)
- [libs/partners/anthropic/scripts/check_version.py](libs/partners/anthropic/scripts/check_version.py)
- [libs/partners/anthropic/tests/cassettes/TestAnthropicStandard.test_stream_time.yaml.gz](libs/partners/anthropic/tests/cassettes/TestAnthropicStandard.test_stream_time.yaml.gz)
- [libs/partners/anthropic/tests/integration_tests/test_chat_models.py](libs/partners/anthropic/tests/integration_tests/test_chat_models.py)
- [libs/partners/anthropic/tests/integration_tests/test_llms.py](libs/partners/anthropic/tests/integration_tests/test_llms.py)
- [libs/partners/anthropic/tests/integration_tests/test_standard.py](libs/partners/anthropic/tests/integration_tests/test_standard.py)
- [libs/partners/anthropic/tests/unit_tests/test_chat_models.py](libs/partners/anthropic/tests/unit_tests/test_chat_models.py)
- [libs/partners/anthropic/tests/unit_tests/test_output_parsers.py](libs/partners/anthropic/tests/unit_tests/test_output_parsers.py)
- [libs/partners/anthropic/uv.lock](libs/partners/anthropic/uv.lock)

</details>



The `langchain-anthropic` package (`libs/partners/anthropic/pyproject.toml`) provides official LangChain integrations for Anthropic's Claude models [libs/partners/anthropic/pyproject.toml:5-7](). It bridges LangChain's core abstractions with the native Anthropic Python SDK, supporting advanced features such as chat message formatting, beta headers for experimental API features, built-in tools integration, middleware-based prompt caching, and robust output parsers for structured tool calling. A deprecated legacy text completion wrapper is also included for backward compatibility [libs/partners/anthropic/langchain_anthropic/llms.py:136-150]().

---

## 1. Package Layout and Dependencies

The `langchain-anthropic` package resides in `libs/partners/anthropic/` inside the LangChain monorepo. It manages dependencies and workspace links through standard `pyproject.toml` and lock files (`uv.lock`) [libs/partners/anthropic/pyproject.toml:1-75]().

Key dependencies include:

- `anthropic` Python SDK (version >=0.120.0) [libs/partners/anthropic/pyproject.toml:26]()
- `langchain-core` (version >=1.7.5, <2.0.0) [libs/partners/anthropic/pyproject.toml:27]()
- `pydantic` (version >=2.7.4) [libs/partners/anthropic/pyproject.toml:28]()

Development and testing utilize various tools such as `pytest`, `vcrpy` for HTTP interaction recording, and `langchain-tests` for integration tests [libs/partners/anthropic/pyproject.toml:42-59]().

Title: "Anthropic Integration Component Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        CM["ChatAnthropic"]
        ACL["anthropic.Client"]
        AACL["anthropic.AsyncClient"]
        ACM["AnthropicPromptCachingMiddleware"]
        AL["AnthropicLLM"]
    end
    
    subgraph "Natural Language Space"
        CLAUDE["ClaudeChatModels"]
        PROMPT_CACHE["PromptCachingAndTTL"]
        LEGACY_LLM["LegacyTextCompletion"]
    end

    CLAUDE --> CM
    PROMPT_CACHE --> ACM
    LEGACY_LLM --> AL
    CM --> ACL
    CM --> AACL
    ACM --> CM
    AL --> ACL
```
*Figure 1: Mapping between LangChain's Anthropic integration components and the Anthropic SDK.*

Sources: `libs/partners/anthropic/pyproject.toml`(), `libs/partners/anthropic/langchain_anthropic/chat_models.py`(), `libs/partners/anthropic/langchain_anthropic/llms.py`()

---

## 2. ChatAnthropic and Message Formatting

At the core of the integration is the `ChatAnthropic` class, implemented in `libs/partners/anthropic/langchain_anthropic/chat_models.py`. It provides a LangChain `BaseChatModel` interface to Anthropic Claude models. This class handles:

- Converting LangChain's standardized message types (`HumanMessage`, `SystemMessage`, `AIMessage`, `ToolMessage`) into Anthropic's expected message format with precise role mapping (`_message_type_lookups`) [libs/partners/anthropic/langchain_anthropic/chat_models.py:97-102]().
- Managing both synchronous (`anthropic.Client`) and asynchronous (`anthropic.AsyncClient`) API client initialization.
- Emitting detailed usage metadata (`UsageMetadata`) that tracks tokens consumed [libs/partners/anthropic/langchain_anthropic/chat_models.py:53-54]().
- Streaming generation support with chunked responses (`AIMessageChunk` aggregation) [libs/partners/anthropic/langchain_anthropic/chat_models.py:40-41]().
- Injecting LangSmith gateway metadata observed on API responses into LangChain's callback events to surface rich diagnostic data (`_add_gateway_metadata`) [libs/partners/anthropic/langchain_anthropic/chat_models.py:109-122]().

`ChatAnthropic` also supports modern API beta headers and built-in tool usage seamlessly.

The legacy `AnthropicLLM` class in `libs/partners/anthropic/langchain_anthropic/llms.py` provides traditional text completion capabilities but is deprecated in favor of `ChatAnthropic`'s modern chat completions [libs/partners/anthropic/langchain_anthropic/llms.py:136-150]().

Sources: `libs/partners/anthropic/langchain_anthropic/chat_models.py`(), `libs/partners/anthropic/langchain_anthropic/llms.py`()

---

## 3. Beta Headers and Built-in Tools

Anthropic has introduced multiple experimental features requiring "beta" headers in API requests. `langchain-anthropic` manages these via:

- A mapping `_TOOL_TYPE_TO_BETA` from tool type strings (e.g., `"computer_20250124"`, `"web_fetch_20250910"`, `"advisor_20260301"`) to the required beta header tokens enabling access to these preview features [libs/partners/anthropic/langchain_anthropic/chat_models.py:180-194]().
- A list of `_BUILTIN_TOOL_PREFIXES` used to detect built-in tool invocations that demand special handling (passed through directly to Anthropic API untransformed) [libs/partners/anthropic/langchain_anthropic/chat_models.py:196-207]().

When `ChatAnthropic` sends requests invoking built-in tools, it applies the corresponding beta header to enable Anthropic's feature flag for that tool, ensuring proper access and behavior.

Sources: `libs/partners/anthropic/langchain_anthropic/chat_models.py`()

---

## 4. Prompt Caching and Middleware Overview

To improve multi-turn agent performance and reduce token usage, `langchain-anthropic` integrates with prompt caching and custom middleware patterns:

- The caching mechanisms hook into model calls, identifying repeatable system messages and stable contiguous tool definition blocks for caching.
- It automatically tags these stable prompt segments with ephemeral cache control tokens and orchestrates TTL-based cache selection transparently.

For deep technical details about prompt caching configuration, middleware hooks, and built-in tool middleware, see the child page: [Anthropic Middleware (Prompt Caching, Tools)](#5.2.1).

Sources: `libs/partners/anthropic/langchain_anthropic/chat_models.py`()

---

## 5. Output Parsers and Tool Calling

`ChatAnthropic` integrates closely with LangChain's output parsing system to support structured tool calling and JSON-based responses:

- Output parsers like `ToolsOutputParser` parse tool calls embedded in Anthropic's chat messages, extracting structured tool invocation requests (`tool_use` blocks) and converting them to usable call dictionaries or Pydantic models [libs/partners/anthropic/langchain_anthropic/output_parsers.py:14-28]().
- Custom `AnthropicTool` definitions map from LangChain tools (`BaseTool`), Pydantic models, or functions into Anthropic's tool schema format, supporting strict input validation, deferred loading, and controlled caller permissions [libs/partners/anthropic/langchain_anthropic/chat_models.py:142-166]().

Title: "Tool Calling and Output Parsing Mapping"
```mermaid
graph TD
    subgraph "Code Entity Space"
        TOP["ToolsOutputParser"]
        AT["AnthropicTool"]
        AIM["AIMessage"]
        ETP["extract_tool_calls"]
    end
    
    subgraph "Natural Language Space"
        STRUCTURED["StructuredToolCalling"]
        TOOL_USE["ToolUseBlocks"]
        MODEL_OUTPUTS["ModelOutputsExtraction"]
    end

    STRUCTURED --> AT
    TOOL_USE --> AIM
    MODEL_OUTPUTS --> ETP
    AIM --> TOP
    ETP --> TOP
    AT --> TOP
```
*Figure 2: Mapping between tool definitions, message content blocks, and output parser entities.*

Sources: `libs/partners/anthropic/langchain_anthropic/chat_models.py`(), `libs/partners/anthropic/langchain_anthropic/output_parsers.py`()

---

# Summary

The `langchain-anthropic` package is a comprehensive integration that:

- Provides the `ChatAnthropic` class for native Anthropic Claude chat model communication,
- Supports beta headers to enable Anthropic's evolving built-in tool capabilities,
- Uses advanced middleware for prompt caching to optimize multi-turn interactions,
- Implements rich output parsing for structured tool invocation,
- Includes a legacy LLM wrapper for text completions (deprecated).

For detailed exploration of prompt caching and built-in middleware, please see the linked child page:

- [Anthropic Middleware (Prompt Caching, Tools)](#5.2.1)

---

Sources:  
`libs/partners/anthropic/pyproject.toml`()  
`libs/partners/anthropic/langchain_anthropic/chat_models.py`()  
`libs/partners/anthropic/langchain_anthropic/llms.py`()  
`libs/partners/anthropic/langchain_anthropic/output_parsers.py`()

---

# Page: Anthropic Middleware (Prompt Caching, Tools)

# Anthropic Middleware (Prompt Caching, Tools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/messages/content.py](libs/core/langchain_core/messages/content.py)
- [libs/core/tests/unit_tests/language_models/test_imports.py](libs/core/tests/unit_tests/language_models/test_imports.py)
- [libs/core/tests/unit_tests/prompts/test_few_shot_with_templates.py](libs/core/tests/unit_tests/prompts/test_few_shot_with_templates.py)
- [libs/langchain_v1/langchain/agents/middleware/file_search.py](libs/langchain_v1/langchain/agents/middleware/file_search.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_error.py](libs/langchain_v1/langchain/agents/middleware/tool_error.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_file_search.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_file_search.py)
- [libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_error.py](libs/langchain_v1/tests/unit_tests/agents/middleware/implementations/test_tool_error.py)
- [libs/partners/anthropic/langchain_anthropic/__init__.py](libs/partners/anthropic/langchain_anthropic/__init__.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/__init__.py](libs/partners/anthropic/langchain_anthropic/middleware/__init__.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py](libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/bash.py](libs/partners/anthropic/langchain_anthropic/middleware/bash.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py](libs/partners/anthropic/langchain_anthropic/middleware/file_search.py)
- [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py](libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py)
- [libs/partners/anthropic/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/anthropic/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py](libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_bash.py](libs/partners/anthropic/tests/unit_tests/middleware/test_bash.py)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py](libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py)
- [libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py](libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py)
- [libs/partners/anthropic/tests/unit_tests/test_imports.py](libs/partners/anthropic/tests/unit_tests/test_imports.py)
- [libs/partners/anthropic/tests/unit_tests/test_llms.py](libs/partners/anthropic/tests/unit_tests/test_llms.py)
- [libs/partners/anthropic/tests/unit_tests/test_standard.py](libs/partners/anthropic/tests/unit_tests/test_standard.py)

</details>



### Purpose and Scope
This page documents the Anthropic-specific middleware implementations provided in the `langchain-anthropic` partner package (`libs/partners/anthropic/langchain_anthropic/middleware/`) and related agent file search utilities (`libs/langchain_v1/langchain/agents/middleware/file_search.py`). These components extend LangChain v1 agent capabilities with native Anthropic optimizations, including ephemeral prompt caching, virtual file system management (text editor and memory tools), secure file search (glob and grep), and execution sandboxes like Claude's native bash tool.

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:1-189]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py` [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-204]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/bash.py` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/file_search.py` [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:1-216]()  

---

## 1. Prompt Caching Middleware

The `AnthropicPromptCachingMiddleware` class enables optimization of Anthropic chat model calls by utilizing Anthropic's ephemeral prompt caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:47-68](). This reduces token usage and latency by caching conversation prefixes, particularly stable system messages and tool definitions, across requests.

### Implementation and Data Flow

- The middleware is an `AgentMiddleware` subclass that intercepts model invocation requests via the `wrap_model_call` and `awrap_model_call` methods [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:47-189]().  
- It checks that the model is an instance of `ChatAnthropic` and that the conversation length meets or exceeds a minimum threshold (`min_messages_to_cache`) before applying caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:106-135]().  
- If caching applies:  
  - The `cache_control` dictionary is injected into the `model_settings`. This contains cache type (`"ephemeral"`) and TTL (time-to-live) such as `"5m"` or `"1h"` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:102-104,152-155]().  
  - The last content block of the system message and the contiguous tool definitions are tagged with the `cache_control` property to mark them as cacheable content blocks [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:157-163](). This is essential because Anthropic caches conversation prefixes by recognizing these tagged blocks.  
- The modified request is then forwarded to the underlying model handler. If the model is unsupported, behavior depends on configuration: ignore, warn, or raise an error [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:72-101]().  

### Key Methods

| Method                  | Description                                         |
|-------------------------|-----------------------------------------------------|
| `_should_apply_caching`  | Checks if caching should be applied to this request [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:106-135]() |
| `_apply_caching`         | Returns a modified `ModelRequest` with caching tags [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:136-165]() |
| `wrap_model_call`        | Intercepts synchronous calls and applies caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:167-185]() |
| `awrap_model_call`       | Intercepts async calls and applies caching [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:186-189]() |

Diagram: Bridging Prompt Caching Natural Language Concepts to Code Entities
```mermaid
graph TD
    UserPrompt[""Natural Language: Agent Model Request""] --> AnthropicPromptCachingMiddleware[""Code Entity: AnthropicPromptCachingMiddleware""]
    AnthropicPromptCachingMiddleware --> CheckModel[""Method: _should_apply_caching""]
    CheckModel --> ApplyCache[""Method: _apply_caching""]
    ApplyCache --> TagSys[""Function: _tag_system_message""]
    ApplyCache --> TagTools[""Function: _tag_tools""]
    ApplyCache --> ModelSettings[""Dict: model_settings with cache_control""]
    TagSys --> ModifiedRequest[""Code Entity: ModelRequest""]
    TagTools --> ModifiedRequest
    ModelSettings --> ModifiedRequest
```

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:47-189]()  
- `libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py` [libs/partners/anthropic/tests/unit_tests/middleware/test_prompt_caching.py:1-185]()

---

## 2. Anthropic Tools Middleware (Text Editor & Memory)

The `anthropic_tools` module provides client-side implementations of Anthropic's specialized tools: the text editor tool (`str_replace_based_edit_tool`, type `text_editor_20250728`) and the memory tool (`memory`, type `memory_20250818`) [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-45]().

### State and File Reducers

- **`AnthropicToolsState`**: Extends `AgentState` with virtual file systems (`text_editor_files` and `memory_files`), tracked using `FileData` dictionaries containing content lines, creation timestamps, and modification timestamps [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:46-95]().  
- **`files_reducer`**: Custom state reducer that merges file updates and handles deletions when `None` values are passed [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:60-84]().  

### Security and Path Validation

- **`_validate_path`**: Normalizes paths, rejects path traversal attempts (`..`, `~`), enforces leading slashes, and validates against `allowed_prefixes` using segment-boundary comparisons (`_is_within_allowed_prefix`) to prevent prefix boundary bypasses (e.g., rejecting `/memories2/evil.txt` when prefix is `/memories`) [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:96-157]().  

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py` [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-204]()  
- `libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py` [libs/partners/anthropic/tests/unit_tests/middleware/test_anthropic_tools.py:1-173]()

---

## 3. Bash Tool Middleware

The `ClaudeBashToolMiddleware` class exposes Anthropic's native bash execution tool (`bash_20250124`) to chat models [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]().

### Implementation Details

- Inherits from `ShellToolMiddleware` in `langchain.agents.middleware.shell_tool` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:8-19]().  
- Overrides `wrap_model_call` and `awrap_model_call` to filter out any existing generic bash tools from `request.tools` and append the Anthropic native bash descriptor (`{"type": BASH_TOOL_TYPE, "name": BASH_TOOL_NAME}`) [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:59-82]().  
- Configures workspace directories, startup/shutdown commands, execution policies, and environment variables [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:22-56]().  

Diagram: Bridging Bash Tool Natural Language Concepts to Code Entities
```mermaid
graph TD
    ModelReq[""Natural Language: Model Request with Tools""] --> ClaudeBashTool[""Code Entity: ClaudeBashToolMiddleware""]
    ClaudeBashTool --> FilterTools[""Method: wrap_model_call / awrap_model_call""]
    FilterTools --> ReplaceBash[""Descriptor: bash_20250124""]
    ReplaceBash --> UpdatedRequest[""Code Entity: ModelRequest with Native Bash Tool""]
```

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/bash.py` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]()  

---

## 4. File Search Middleware (State and Filesystem)

File search middleware allows agents using Anthropic tools to search files either within the virtual file store state or directly on the filesystem. It supports glob pattern matching and regex-based content search (`grep`).

### State-Based Search: `StateFileSearchMiddleware`

- Operates over virtual files stored in `AnthropicToolsState` (e.g. from text editor or memory middleware) [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:89-116]().  
- Provides two main tools registered as LangChain tools [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:133-202]():  
  - `glob_search`: Matches file paths against glob patterns within the virtual store. Returns matching file paths sorted by modification time [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:134-160]().  
  - `grep_search`: Searches file contents with support for regular expressions, include pattern filters, and choice of output mode (`files_with_matches`, `content`, `count`) [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:161-202]().  

Diagram: Bridging File Search Natural Language Concepts to Code Entities
```mermaid
graph TD
    SearchRequest[""Natural Language: File Search Query""] --> SFS[""Code Entity: StateFileSearchMiddleware""]
    SFS --> GlobTool[""Tool: glob_search""]
    SFS --> GrepTool[""Tool: grep_search""]
    GlobTool --> HandleGlob[""Method: _handle_glob_search""]
    GrepTool --> HandleGrep[""Method: _handle_grep_search""]
    HandleGlob --> StateStore[""Code Entity: AnthropicToolsState""]
    HandleGrep --> StateStore
```

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/file_search.py` [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:1-216]()  
- `libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py` [libs/partners/anthropic/tests/unit_tests/middleware/test_file_search.py:1-192]()

---

## 5. Summary

This cluster of Anthropic middleware enhances LangChain v1 agents to leverage:

- **Ephemeral prompt caching** using `AnthropicPromptCachingMiddleware` to reduce API overhead and optimize conversation memory.  
- **Anthropic specialized tools** (`anthropic_tools`) for text editing and memory with robust path validation.  
- **Native bash execution** (`ClaudeBashToolMiddleware`) for sandboxed shell sessions.  
- **Robust file search** capabilities on virtual state or filesystem, enabling glob and grep operations with pattern validation and sorting.  

---

## 6. References

| Module                                           | Description                          | Lines Covered          |
|-------------------------------------------------|----------------------------------|-----------------------|
| `prompt_caching.py`                              | Anthropic ephemeral prompt caching | 1-189                 |
| `anthropic_tools.py`                             | Text editor and memory tools       | 1-204                 |
| `bash.py`                                        | Claude native bash tool middleware | 1-85                  |
| `file_search.py` (partners/anthropic)           | State-based file search middleware | 1-216                 |

Sources:  
- `libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py` [libs/partners/anthropic/langchain_anthropic/middleware/prompt_caching.py:1-189]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py` [libs/partners/anthropic/langchain_anthropic/middleware/anthropic_tools.py:1-204]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/bash.py` [libs/partners/anthropic/langchain_anthropic/middleware/bash.py:1-84]()  
- `libs/partners/anthropic/langchain_anthropic/middleware/file_search.py` [libs/partners/anthropic/langchain_anthropic/middleware/file_search.py:1-216]()

---

# Page: OpenAI-Compatible Providers

# OpenAI-Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/deepseek/langchain_deepseek/chat_models.py](libs/partners/deepseek/langchain_deepseek/chat_models.py)
- [libs/partners/deepseek/pyproject.toml](libs/partners/deepseek/pyproject.toml)
- [libs/partners/deepseek/scripts/check_imports.py](libs/partners/deepseek/scripts/check_imports.py)
- [libs/partners/deepseek/tests/integration_tests/test_chat_models.py](libs/partners/deepseek/tests/integration_tests/test_chat_models.py)
- [libs/partners/deepseek/tests/integration_tests/test_compile.py](libs/partners/deepseek/tests/integration_tests/test_compile.py)
- [libs/partners/deepseek/tests/unit_tests/test_chat_models.py](libs/partners/deepseek/tests/unit_tests/test_chat_models.py)
- [libs/partners/deepseek/uv.lock](libs/partners/deepseek/uv.lock)
- [libs/partners/exa/pyproject.toml](libs/partners/exa/pyproject.toml)
- [libs/partners/exa/uv.lock](libs/partners/exa/uv.lock)
- [libs/partners/fireworks/langchain_fireworks/_version.py](libs/partners/fireworks/langchain_fireworks/_version.py)
- [libs/partners/fireworks/langchain_fireworks/chat_models.py](libs/partners/fireworks/langchain_fireworks/chat_models.py)
- [libs/partners/fireworks/langchain_fireworks/data/profile_augmentations.toml](libs/partners/fireworks/langchain_fireworks/data/profile_augmentations.toml)
- [libs/partners/fireworks/langchain_fireworks/embeddings.py](libs/partners/fireworks/langchain_fireworks/embeddings.py)
- [libs/partners/fireworks/langchain_fireworks/llms.py](libs/partners/fireworks/langchain_fireworks/llms.py)
- [libs/partners/fireworks/pyproject.toml](libs/partners/fireworks/pyproject.toml)
- [libs/partners/fireworks/tests/integration_tests/test_chat_models.py](libs/partners/fireworks/tests/integration_tests/test_chat_models.py)
- [libs/partners/fireworks/tests/integration_tests/test_compile.py](libs/partners/fireworks/tests/integration_tests/test_compile.py)
- [libs/partners/fireworks/tests/integration_tests/test_llms.py](libs/partners/fireworks/tests/integration_tests/test_llms.py)
- [libs/partners/fireworks/tests/integration_tests/test_standard.py](libs/partners/fireworks/tests/integration_tests/test_standard.py)
- [libs/partners/fireworks/tests/unit_tests/test_chat_models.py](libs/partners/fireworks/tests/unit_tests/test_chat_models.py)
- [libs/partners/fireworks/tests/unit_tests/test_embeddings.py](libs/partners/fireworks/tests/unit_tests/test_embeddings.py)
- [libs/partners/fireworks/tests/unit_tests/test_embeddings_standard.py](libs/partners/fireworks/tests/unit_tests/test_embeddings_standard.py)
- [libs/partners/fireworks/tests/unit_tests/test_llms.py](libs/partners/fireworks/tests/unit_tests/test_llms.py)
- [libs/partners/fireworks/tests/unit_tests/test_standard.py](libs/partners/fireworks/tests/unit_tests/test_standard.py)
- [libs/partners/fireworks/uv.lock](libs/partners/fireworks/uv.lock)
- [libs/partners/groq/langchain_groq/chat_models.py](libs/partners/groq/langchain_groq/chat_models.py)
- [libs/partners/groq/pyproject.toml](libs/partners/groq/pyproject.toml)
- [libs/partners/groq/scripts/check_imports.py](libs/partners/groq/scripts/check_imports.py)
- [libs/partners/groq/tests/cassettes/test_code_interpreter.yaml.gz](libs/partners/groq/tests/cassettes/test_code_interpreter.yaml.gz)
- [libs/partners/groq/tests/integration_tests/test_chat_models.py](libs/partners/groq/tests/integration_tests/test_chat_models.py)
- [libs/partners/groq/tests/integration_tests/test_compile.py](libs/partners/groq/tests/integration_tests/test_compile.py)
- [libs/partners/groq/tests/integration_tests/test_standard.py](libs/partners/groq/tests/integration_tests/test_standard.py)
- [libs/partners/groq/tests/unit_tests/fake/callbacks.py](libs/partners/groq/tests/unit_tests/fake/callbacks.py)
- [libs/partners/groq/tests/unit_tests/test_chat_models.py](libs/partners/groq/tests/unit_tests/test_chat_models.py)
- [libs/partners/groq/tests/unit_tests/test_standard.py](libs/partners/groq/tests/unit_tests/test_standard.py)
- [libs/partners/groq/uv.lock](libs/partners/groq/uv.lock)
- [libs/partners/ollama/pyproject.toml](libs/partners/ollama/pyproject.toml)
- [libs/partners/ollama/uv.lock](libs/partners/ollama/uv.lock)
- [libs/partners/openrouter/langchain_openrouter/_version.py](libs/partners/openrouter/langchain_openrouter/_version.py)
- [libs/partners/openrouter/langchain_openrouter/chat_models.py](libs/partners/openrouter/langchain_openrouter/chat_models.py)
- [libs/partners/openrouter/pyproject.toml](libs/partners/openrouter/pyproject.toml)
- [libs/partners/openrouter/tests/integration_tests/test_chat_models.py](libs/partners/openrouter/tests/integration_tests/test_chat_models.py)
- [libs/partners/openrouter/tests/integration_tests/test_standard.py](libs/partners/openrouter/tests/integration_tests/test_standard.py)
- [libs/partners/openrouter/tests/unit_tests/__snapshots__/test_standard.ambr](libs/partners/openrouter/tests/unit_tests/__snapshots__/test_standard.ambr)
- [libs/partners/openrouter/tests/unit_tests/test_chat_models.py](libs/partners/openrouter/tests/unit_tests/test_chat_models.py)
- [libs/partners/openrouter/tests/unit_tests/test_standard.py](libs/partners/openrouter/tests/unit_tests/test_standard.py)
- [libs/partners/openrouter/uv.lock](libs/partners/openrouter/uv.lock)
- [libs/partners/perplexity/langchain_perplexity/_utils.py](libs/partners/perplexity/langchain_perplexity/_utils.py)
- [libs/partners/perplexity/langchain_perplexity/chat_models.py](libs/partners/perplexity/langchain_perplexity/chat_models.py)
- [libs/partners/perplexity/langchain_perplexity/retrievers.py](libs/partners/perplexity/langchain_perplexity/retrievers.py)
- [libs/partners/perplexity/langchain_perplexity/tools.py](libs/partners/perplexity/langchain_perplexity/tools.py)
- [libs/partners/perplexity/langchain_perplexity/types.py](libs/partners/perplexity/langchain_perplexity/types.py)
- [libs/partners/perplexity/pyproject.toml](libs/partners/perplexity/pyproject.toml)
- [libs/partners/perplexity/tests/integration_tests/test_chat_models.py](libs/partners/perplexity/tests/integration_tests/test_chat_models.py)
- [libs/partners/perplexity/tests/integration_tests/test_chat_models_standard.py](libs/partners/perplexity/tests/integration_tests/test_chat_models_standard.py)
- [libs/partners/perplexity/tests/integration_tests/test_search_api.py](libs/partners/perplexity/tests/integration_tests/test_search_api.py)
- [libs/partners/perplexity/tests/unit_tests/test_chat_models.py](libs/partners/perplexity/tests/unit_tests/test_chat_models.py)
- [libs/partners/perplexity/tests/unit_tests/test_chat_models_responses.py](libs/partners/perplexity/tests/unit_tests/test_chat_models_responses.py)
- [libs/partners/perplexity/uv.lock](libs/partners/perplexity/uv.lock)
- [libs/partners/xai/langchain_xai/chat_models.py](libs/partners/xai/langchain_xai/chat_models.py)
- [libs/partners/xai/langchain_xai/data/profile_augmentations.toml](libs/partners/xai/langchain_xai/data/profile_augmentations.toml)
- [libs/partners/xai/pyproject.toml](libs/partners/xai/pyproject.toml)
- [libs/partners/xai/tests/integration_tests/test_chat_models.py](libs/partners/xai/tests/integration_tests/test_chat_models.py)
- [libs/partners/xai/tests/integration_tests/test_chat_models_standard.py](libs/partners/xai/tests/integration_tests/test_chat_models_standard.py)
- [libs/partners/xai/tests/unit_tests/test_chat_models.py](libs/partners/xai/tests/unit_tests/test_chat_models.py)
- [libs/partners/xai/tests/unit_tests/test_chat_models_standard.py](libs/partners/xai/tests/unit_tests/test_chat_models_standard.py)
- [libs/partners/xai/uv.lock](libs/partners/xai/uv.lock)

</details>



This wiki page covers the technical architecture, class structures, error translation, and feature integration of OpenAI-compatible chat model providers in LangChain (`libs/partners`). This includes Groq, Fireworks, DeepSeek, xAI, Perplexity, and OpenRouter.

---

## 1. Architectural Patterns for OpenAI-Compatible Wrappers

LangChain integrates non-OpenAI providers that implement OpenAI-compatible APIs or expose vendor-specific Python SDKs mainly via two inheritance patterns:

1.  **Direct `BaseChatOpenAI` Subclassing**
    Providers that have close wire-protocol compatibility with OpenAI's Chat Completions endpoint subclass `BaseChatOpenAI` from `langchain_openai`. This inheritance allows sharing of sophisticated features — such as request batching, streaming, OpenAI-style tool calling, and support for OpenAI-specific kwargs — with minimal wrapping overhead. Examples:
    -   `ChatXAI` [libs/partners/xai/langchain_xai/chat_models.py:61-199]()
    -   `ChatDeepSeek` [libs/partners/deepseek/langchain_deepseek/chat_models.py:110-203]()

2.  **Direct `BaseChatModel` Subclassing with Vendor SDKs**
    Providers that require non-trivial request/response translation or use their own SDKs inherit directly from `BaseChatModel` (`langchain_core.language_models.chat_models.BaseChatModel`). These define custom request formatting, response parsing, and specialized error handling tailored to each SDK. Examples:
    -   `ChatGroq` [libs/partners/groq/langchain_groq/chat_models.py:126-190]()
    -   `ChatFireworks` [libs/partners/fireworks/langchain_fireworks/chat_models.py:1-215]()
    -   `ChatPerplexity` [libs/partners/perplexity/langchain_perplexity/chat_models.py:1-193]()
    -   `ChatOpenRouter` [libs/partners/openrouter/langchain_openrouter/chat_models.py:106-195]()

Title: Class Inheritance Hierarchy for OpenAI-Compatible Providers
```mermaid
graph TD
    BaseChatModel["BaseChatModel"] --> BaseChatOpenAI["BaseChatOpenAI"]
    BaseChatOpenAI --> ChatXAI["ChatXAI"]
    BaseChatOpenAI --> ChatDeepSeek["ChatDeepSeek"]
    BaseChatModel --> ChatGroq["ChatGroq"]
    BaseChatModel --> ChatFireworks["ChatFireworks"]
    BaseChatModel --> ChatOpenRouter["ChatOpenRouter"]
    BaseChatModel --> ChatPerplexity["ChatPerplexity"]
```

Sources: [libs/partners/xai/langchain_xai/chat_models.py:1-199](), [libs/partners/deepseek/langchain_deepseek/chat_models.py:1-203](), [libs/partners/groq/langchain_groq/chat_models.py:1-190](), [libs/partners/fireworks/langchain_fireworks/chat_models.py:1-215](), [libs/partners/openrouter/langchain_openrouter/chat_models.py:1-195](), [libs/partners/perplexity/langchain_perplexity/chat_models.py:1-193]()

---

## 2. Provider-Specific Implementations

### Groq (`langchain-groq`)

`ChatGroq` provides LangChain integration for Groq LLMs using the official `groq` Python SDK. It implements custom request format translation and response parsing independent of OpenAI.

-   **Key Features**:
    -   Supports `reasoning_format` argument to specify the reasoning output style with values `'parsed'`, `'raw'`, or `'hidden'`. When `'parsed'` is used, reasoning content is extracted and placed in `additional_kwargs.reasoning_content` of the response messages [libs/partners/groq/langchain_groq/chat_models.py:151-163]().
    -   Promotes Groq-specific HTTP 400 errors related to context window overflow to `GroqContextOverflowError` (which subclasses `ContextOverflowError`) via `_handle_groq_invalid_request` [libs/partners/groq/langchain_groq/chat_models.py:93-123]().

-   **Environment Setup**: Requires `GROQ_API_KEY` environment variable.

Sources: [libs/partners/groq/langchain_groq/chat_models.py:1-190]()

---

### Fireworks (`langchain-fireworks`)

`ChatFireworks` wraps the vendor SDK `fireworks` generated via Stainless. It subclasses `BaseChatModel` and manages complexity for strict schema validation:

-   **Content Sanitization**:
    Fireworks' OpenAPI schema rejects unknown or extraneous fields on content blocks, such as LangChain's auto-generated block `id` fields. `_sanitize_chat_completions_content` strips disallowed keys to conform to API expectations [libs/partners/fireworks/tests/unit_tests/test_chat_models.py:164-181]().

-   **Dynamic Schema Synchronization**:
    `_allowed_content_part_keys()` dynamically derives valid content part keys by parsing the Stainless client SDK's type hints at import time [libs/partners/fireworks/langchain_fireworks/chat_models.py:202-213]().

-   **Error Translation**: Maps Stainless SDK exceptions to LangChain's core exceptions.

-   **Environment Setup**: Requires `FIREWORKS_API_KEY` environment variable.

Sources: [libs/partners/fireworks/langchain_fireworks/chat_models.py:1-215](), [libs/partners/fireworks/tests/unit_tests/test_chat_models.py:160-181]()

---

### DeepSeek (`langchain-deepseek`)

`ChatDeepSeek` subclasses `BaseChatOpenAI` enabling direct reuse of OpenAI-compatible machinery with support for DeepSeek's API extensions:

-   **Prompt Cache Tracking**:
    DeepSeek returns token usage metadata with cache hit/miss tokens at the top-level response. `_get_prompt_cache_hit_tokens()` extracts `prompt_cache_hit_tokens`, and `_add_cache_read_tokens()` injects this into `input_token_details` as `"cache_read"` [libs/partners/deepseek/langchain_deepseek/chat_models.py:49-108]().

-   **Environment Setup**: Requires `DEEPSEEK_API_KEY` environment variable.

Sources: [libs/partners/deepseek/langchain_deepseek/chat_models.py:110-203]()

---

### xAI (`langchain-xai`)

`ChatXAI` subclasses `BaseChatOpenAI` to integrate with xAI's Grok models:

-   **Stop Parameter Handling**:
    Some Grok model families reject the `stop` keyword argument. The `_model_rejects_stop()` helper performs string-matching checks on model names to disable sending unsupported `stop` parameters [libs/partners/xai/langchain_xai/chat_models.py:44-59]().

-   **Environment Setup**: Requires `XAI_API_KEY` environment variable.

Sources: [libs/partners/xai/langchain_xai/chat_models.py:61-199]()

---

### Perplexity (`langchain-perplexity`)

`ChatPerplexity` inherits from `BaseChatModel` and routes requests between Perplexity's Chat Completions API and Agent Responses API endpoints:

-   **Dual API Routing**:
    If any keys from `_RESPONSES_ONLY_ARGS` or non-function built-in tools are present, requests route through Perplexity's `responses.create()`. Otherwise, standard chat completions are used [libs/partners/perplexity/langchain_perplexity/chat_models.py:114-175]().

-   **Parameter Filtering**:
    Incompatible sampling parameters (`temperature`, `top_p`, `stop`, etc.) are stripped with warnings during Responses API routing [libs/partners/perplexity/langchain_perplexity/chat_models.py:148-164]().

-   **Environment Setup**: Requires Perplexity API key management.

Sources: [libs/partners/perplexity/langchain_perplexity/chat_models.py:1-193]()

---

### OpenRouter (`langchain-openrouter`)

`ChatOpenRouter` subclasses `BaseChatModel` and wraps the `openrouter.OpenRouter` SDK to unify access to multiple providers.

-   **Attribution Headers**:
    Supports `app_url`, `app_title`, and `app_categories` to forward usage metadata for dashboard analytics [libs/partners/openrouter/langchain_openrouter/chat_models.py:179-193]().

-   **Streaming Metadata Augmentation**:
    `_create_stream_generation_info()` enriches streaming response chunks with metadata like `model_name`, `provider`, and IDs [libs/partners/openrouter/langchain_openrouter/chat_models.py:86-103]().

-   **Environment Setup**: Requires `OPENROUTER_API_KEY` environment variable.

Sources: [libs/partners/openrouter/langchain_openrouter/chat_models.py:1-195](), [libs/partners/openrouter/pyproject.toml:27-27]()

---

## 3. Data Flow and Request Processing

The diagram below maps input messages through concrete code methods, helper functions, and vendor SDK clients bridging natural language interactions to the codebase entities.

Title: Data Flow Mapping Invocation Input Messages through Code Entities
```mermaid
graph TD
    LMInput["InputMessages"] --> SelectProvider["SelectProviderClass"]

    SelectProvider -->|ChatDeepSeek_or_ChatXAI| BaseChatOpenAI_Gen["BaseChatOpenAI_generate"]
    SelectProvider -->|ChatGroq| GroqSDK["GroqClientChatCreate"]
    SelectProvider -->|ChatFireworks| FireworksSDK["FireworksClientChatCreate"]
    SelectProvider -->|ChatOpenRouter| OpenRouterSDK["OpenRouterClientChatCreate"]
    SelectProvider -->|ChatPerplexity| CheckParams["CheckResponsesOnlyArgs"]

    CheckParams -->|StandardChat| PerplexityChat["PerplexityChatCompletions"]
    CheckParams -->|AgentResponses| PerplexityResponses["PerplexityResponsesCreate"]

    BaseChatOpenAI_Gen --> NormalizeOpenAIOut["NormalizeOpenAIResult"]
    GroqSDK --> ParseGroqResp["ParseGroqResponse"]
    FireworksSDK --> ParseFireworksResp["ParseFireworksResponse"]
    OpenRouterSDK --> ParseOpenRouterResp["ParseOpenRouterMetadata"]
    PerplexityChat --> ParsePerplexity["ParsePerplexityResponse"]
    PerplexityResponses --> ParsePerplexity

    ParseGroqResp --> FinalLCMessage["AIMessageWithUsageMetadata"]
    ParseFireworksResp --> FinalLCMessage
    ParseOpenRouterResp --> FinalLCMessage
    ParsePerplexity --> FinalLCMessage
    NormalizeOpenAIOut --> FinalLCMessage
```

Sources: [libs/partners/groq/langchain_groq/chat_models.py](), [libs/partners/fireworks/langchain_fireworks/chat_models.py](), [libs/partners/deepseek/langchain_deepseek/chat_models.py](), [libs/partners/xai/langchain_xai/chat_models.py](), [libs/partners/perplexity/langchain_perplexity/chat_models.py](), [libs/partners/openrouter/langchain_openrouter/chat_models.py]()

---

## 4. Summary of Provider Integration Features

| Provider Package | Base Class | Underlying SDK | Key Integration Adaptations |
|:-----------------|:-----------|:---------------|:----------------------------|
| `langchain-groq` | `BaseChatModel` | `groq` | Custom error wrapping for context overflow (`GroqContextOverflowError`), reasoning format parsing |
| `langchain-fireworks` | `BaseChatModel` | `fireworks` | Strict schema compliance via content part key filtering, dynamic allowed keys, Stainless SDK error mapping |
| `langchain-deepseek` | `BaseChatOpenAI` | `openai` | Extension of OpenAI adapter with DeepSeek-specific prompt cache token usage tracking |
| `langchain-xai` | `BaseChatOpenAI` | `openai` | Stop parameter exclusion for model families that reject `stop` parameter |
| `langchain-perplexity` | `BaseChatModel` | `perplexity` | Dual routing between Chat Completion and Agent Responses API; parameter filtering for incompatible keys |
| `langchain-openrouter` | `BaseChatModel` | `openrouter` | Multi-provider aggregation; app attribution headers support; enriched streaming response metadata processing |

Sources: [libs/partners/groq/langchain_groq/chat_models.py](), [libs/partners/fireworks/langchain_fireworks/chat_models.py](), [libs/partners/deepseek/langchain_deepseek/chat_models.py](), [libs/partners/xai/langchain_xai/chat_models.py](), [libs/partners/perplexity/langchain_perplexity/chat_models.py](), [libs/partners/openrouter/langchain_openrouter/chat_models.py]()

---

# Page: Local and Open-Source Providers

# Local and Open-Source Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/huggingface/langchain_huggingface/chat_models/__init__.py](libs/partners/huggingface/langchain_huggingface/chat_models/__init__.py)
- [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py](libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py)
- [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface.py](libs/partners/huggingface/langchain_huggingface/embeddings/huggingface.py)
- [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface_endpoint.py](libs/partners/huggingface/langchain_huggingface/embeddings/huggingface_endpoint.py)
- [libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py](libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py)
- [libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py](libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py)
- [libs/partners/huggingface/langchain_huggingface/utils/import_utils.py](libs/partners/huggingface/langchain_huggingface/utils/import_utils.py)
- [libs/partners/huggingface/tests/integration_tests/test_chat_models.py](libs/partners/huggingface/tests/integration_tests/test_chat_models.py)
- [libs/partners/huggingface/tests/integration_tests/test_compile.py](libs/partners/huggingface/tests/integration_tests/test_compile.py)
- [libs/partners/huggingface/tests/integration_tests/test_llms.py](libs/partners/huggingface/tests/integration_tests/test_llms.py)
- [libs/partners/huggingface/tests/integration_tests/test_standard.py](libs/partners/huggingface/tests/integration_tests/test_standard.py)
- [libs/partners/huggingface/tests/unit_tests/test_chat_models.py](libs/partners/huggingface/tests/unit_tests/test_chat_models.py)
- [libs/partners/huggingface/tests/unit_tests/test_huggingface_endpoint.py](libs/partners/huggingface/tests/unit_tests/test_huggingface_endpoint.py)
- [libs/partners/huggingface/tests/unit_tests/test_huggingface_pipeline.py](libs/partners/huggingface/tests/unit_tests/test_huggingface_pipeline.py)
- [libs/partners/ollama/langchain_ollama/__init__.py](libs/partners/ollama/langchain_ollama/__init__.py)
- [libs/partners/ollama/langchain_ollama/_utils.py](libs/partners/ollama/langchain_ollama/_utils.py)
- [libs/partners/ollama/langchain_ollama/chat_models.py](libs/partners/ollama/langchain_ollama/chat_models.py)
- [libs/partners/ollama/langchain_ollama/embeddings.py](libs/partners/ollama/langchain_ollama/embeddings.py)
- [libs/partners/ollama/langchain_ollama/llms.py](libs/partners/ollama/langchain_ollama/llms.py)
- [libs/partners/ollama/tests/integration_tests/chat_models/test_chat_models.py](libs/partners/ollama/tests/integration_tests/chat_models/test_chat_models.py)
- [libs/partners/ollama/tests/integration_tests/chat_models/test_chat_models_reasoning.py](libs/partners/ollama/tests/integration_tests/chat_models/test_chat_models_reasoning.py)
- [libs/partners/ollama/tests/integration_tests/chat_models/test_chat_models_standard.py](libs/partners/ollama/tests/integration_tests/chat_models/test_chat_models_standard.py)
- [libs/partners/ollama/tests/integration_tests/test_llms.py](libs/partners/ollama/tests/integration_tests/test_llms.py)
- [libs/partners/ollama/tests/unit_tests/test_auth.py](libs/partners/ollama/tests/unit_tests/test_auth.py)
- [libs/partners/ollama/tests/unit_tests/test_chat_models.py](libs/partners/ollama/tests/unit_tests/test_chat_models.py)
- [libs/partners/ollama/tests/unit_tests/test_embeddings.py](libs/partners/ollama/tests/unit_tests/test_embeddings.py)
- [libs/partners/ollama/tests/unit_tests/test_llms.py](libs/partners/ollama/tests/unit_tests/test_llms.py)

</details>



## Purpose and Scope

This page documents the integration packages for running local and open-source models within the LangChain monorepo: `langchain-ollama` (`libs/partners/ollama`) and `langchain-huggingface` (`libs/partners/huggingface`). These packages provide LangChain-compatible chat models, large language models (LLMs), embeddings, and pipeline wrappers that bridge local or hosted open-weight inference runtimes (such as Ollama servers, Text Generation Inference (TGI), and Hugging Face pipelines) with the `langchain-core` execution and messaging abstractions.

Sources: [libs/partners/ollama/langchain_ollama/chat_models.py:1-40](), [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:1-207]()

---

## 1. Ollama Integration (`langchain-ollama`)

The `langchain-ollama` package connects LangChain to local Ollama instances via the official `ollama` Python client library. It supports text generation (`OllamaLLM`) [libs/partners/ollama/langchain_ollama/llms.py:26-192](), chat models with tools and reasoning (`ChatOllama`) [libs/partners/ollama/langchain_ollama/chat_models.py:1-40](), and text embeddings (`OllamaEmbeddings`) [libs/partners/ollama/langchain_ollama/embeddings.py:25-218]().

### Chat and LLM Execution Flow

The interaction begins with LangChain `BaseMessage` inputs that are converted into Ollama's native message format via the internal `_convert_messages_to_ollama_messages()` function [libs/partners/ollama/langchain_ollama/chat_models.py:5-8](). These messages are combined with model-specific parameters such as sampling temperature, token limits, and reasoning flags by `_chat_params()`, producing a payload compatible with Ollama's `Client` or `AsyncClient` API calls [libs/partners/ollama/langchain_ollama/chat_models.py:10-16]().

Ollama returns an asynchronous stream of dictionary chunks containing message components (roles, content, tool calls), stream completion flags, and token usage metadata [libs/partners/ollama/langchain_ollama/chat_models.py:19-25](). The `_iterate_over_stream()` parser processes this stream, extracting content and building LangChain `ChatGenerationChunk` or `ChatResult` outputs [libs/partners/ollama/langchain_ollama/chat_models.py:27-38](). This process handles reasoning content (for models supporting `think`/`reasoning` flags) by separating it into `additional_kwargs` [libs/partners/ollama/langchain_ollama/chat_models.py:31-39]().

Tool calls embedded in the response are parsed with robust JSON and Python literal parsing helpers (`_parse_json_string`, `_parse_arguments_from_tool_call`) to ensure correct deserialization even when the model outputs imperfect JSON [libs/partners/ollama/langchain_ollama/chat_models.py:120-185]().

Title: "Ollama Chat Execution Flow"
```mermaid
graph TD
    LCInput["BaseMessage[]"] --> convMsgs["_convert_messages_to_ollama_messages()"]
    convMsgs --> chatParams["_chat_params()"]
    chatParams --> OllamaClient["Client / AsyncClient"]
    OllamaClient --> streamResp["StreamDictChunks"]
    streamResp --> iterStream["_iterate_over_stream()"]
    iterStream --> parsedOutput["ChatGenerationChunk / AIMessageChunk"]
```

Sources: [libs/partners/ollama/langchain_ollama/chat_models.py:5-38]()

#### Key Components and Translation Logic

| Class/Function | Role/Description | Location |
|:---------------|:---------------------------------------------------------------------------------------------------|:-------------------------------------------|
| `OllamaLLM` | Manages text generation with Ollama models, exposing generation parameters and reasoning config. | [libs/partners/ollama/langchain_ollama/llms.py:26-192]() |
| `ChatOllama` | Chat interface supporting tools and reasoning, translating LangChain messages to Ollama messages. | [libs/partners/ollama/langchain_ollama/chat_models.py:1-40]() |
| `_convert_messages_to_ollama_messages()` | Converts LangChain message objects to Ollama `Message` objects, including images and tool calls. | [libs/partners/ollama/langchain_ollama/chat_models.py:5-8]() |
| `_chat_params()` | Builds Ollama model invocation options from LangChain parameters including temperature, tools, thinking mode. | [libs/partners/ollama/langchain_ollama/chat_models.py:10-16]() |
| `_iterate_over_stream()` | Processes streamed response chunks, extracts content and tool calls, handles reasoning tokens in output. | [libs/partners/ollama/langchain_ollama/chat_models.py:27-38]() |
| `_parse_json_string()` | Robustly parses JSON or Python-literal strings for tool call arguments. | [libs/partners/ollama/langchain_ollama/chat_models.py:120-170]() |
| `_parse_arguments_from_tool_call()` | Parses tool call arguments handling inconsistent Ollama output formats. | [libs/partners/ollama/langchain_ollama/chat_models.py:172-185]() |

Sources: [libs/partners/ollama/langchain_ollama/chat_models.py:1-185](), [libs/partners/ollama/langchain_ollama/llms.py:26-192]()

---

## 2. Ollama Embeddings

`OllamaEmbeddings` is an implementation of LangChain's `Embeddings` interface, enabling local or proxied Ollama models to produce embedding vectors from text inputs [libs/partners/ollama/langchain_ollama/embeddings.py:25-218]().

### Configuration and Methods

- **Model Selection:** The `model` property specifies which Ollama embedding model to use [libs/partners/ollama/langchain_ollama/embeddings.py:130-131]().
- **Dimensionality:** An optional `dimensions` parameter validates positive integer input representing the embedding vector size [libs/partners/ollama/langchain_ollama/embeddings.py:133-145]().
- **Authentication and URL Customization:** Supports setting a custom `base_url` for Ollama servers, including support for `userinfo` HTTP auth via URL parsing utilities (`parse_url_with_auth`, `merge_auth_headers`) to integrate with proxied or secured Ollama instances [libs/partners/ollama/langchain_ollama/_utils.py:18-22]().

Sources: [libs/partners/ollama/langchain_ollama/embeddings.py:25-218](), [libs/partners/ollama/langchain_ollama/_utils.py:18-22]()

---

## 3. Hugging Face Integration (`langchain-huggingface`)

The `langchain-huggingface` package offers wrappers around Hugging Face models exposed via local transformer pipelines, hosted inference endpoints, and Text Generation Inference (TGI) APIs [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:1-207]().

### Message Conversion Pipeline

Messages from LangChain (`BaseMessage` and subclasses) are converted into Hugging Face API-compatible dicts conforming to expected chat roles (`user`, `assistant`, `system`, `function`, `tool`) via `_convert_message_to_dict()` [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:126-181]().

Responses from TGI or Hugging Face endpoints are parsed back into LangChain message classes using `_convert_dict_to_message()` [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:184-207]().

Title: "Hugging Face Message Conversion Pipeline"
```mermaid
graph TD
    LCMsg["BaseMessage"] --> convDict["_convert_message_to_dict()"]
    convDict --> TGIPayload["TGIPayload"]
    TGIPayload --> RemoteAPI["HuggingFaceEndpoint / TGI"]
    RemoteAPI --> TGIResp["TGI_RESPONSE"]
    TGIResp --> convMsg["_convert_dict_to_message()"]
    convMsg --> FinalMsg["AIMessage / ToolMessage"]
```

Sources: [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:126-207]()

#### Key Translation Functions

| Function/Class | Role/Description | Location |
|:---------------|:-----------------------------------------------------------------------------------|:-------------------------------------------------------------|
| `_convert_message_to_dict()` | Converts LangChain chat messages into a dictionary format understood by TGI/HF endpoints | [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:126-181]() |
| `_convert_dict_to_message()` | Parses API responses into LangChain message objects, handling tool calls and invalid tool calls | [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:184-207]() |
| `ChatHuggingFace` | Chat model wrapper combining HuggingFace endpoints/LLMs with tokenizer chat templates | [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:1-207]() |

Sources: [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:1-207]()

---

## 4. Hugging Face Pipelines, Endpoints and Embeddings

- **`HuggingFacePipeline`**: Runs local Hugging Face `transformers` pipelines within the Python runtime, exposing batch and streaming generation [libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py:39-74](). It supports various tasks like `text-generation`, `text2text-generation`, `summarization`, and `translation` [libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py:25-31]().
- **`HuggingFaceEndpoint`**: Connects to Hugging Face Hub hosted endpoints, passing user tokens and supporting streamed responses [libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py:45-95](). It can be configured with an `endpoint_url` or a `repo_id` and `provider` [libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py:97-109]().
- **`HuggingFaceEmbeddings`**: SentenceTransformers embedding model integration [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface.py:10-28]().
- **`HuggingFaceEndpointEmbeddings`**: Feature extraction embedding models hosted on Hugging Face Hub endpoints [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface_endpoint.py:15-33]().

Sources: [libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py:39-74](), [libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py:25-31](), [libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py:45-95](), [libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py:97-109](), [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface.py:10-28](), [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface_endpoint.py:15-33]()

---

## 5. Bridging Natural Language Space to Code Entities

Title: "Ollama Provider Code Mapping"
```mermaid
graph TD
    NaturalLanguageOllama["Ollama Local Infrastructure & Models"] --> OllamaLLMCls["OllamaLLM (libs/partners/ollama/langchain_ollama/llms.py)"]
    NaturalLanguageOllama --> ChatOllamaCls["ChatOllama (libs/partners/ollama/langchain_ollama/chat_models.py)"]
    NaturalLanguageOllama --> OllamaEmbedCls["OllamaEmbeddings (libs/partners/ollama/langchain_ollama/embeddings.py)"]
    ChatOllamaCls --> OllamaClientObj["Client / AsyncClient"]
```

Sources: [libs/partners/ollama/langchain_ollama/chat_models.py:1-40](), [libs/partners/ollama/langchain_ollama/llms.py:26-50](), [libs/partners/ollama/langchain_ollama/embeddings.py:25-35]()

Title: "Hugging Face Provider Code Mapping"
```mermaid
graph TD
    NaturalLanguageHF["Hugging Face Runtimes & Hub Endpoints"] --> HFPipelineCls["HuggingFacePipeline (libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py)"]
    NaturalLanguageHF --> HFEndpointCls["HuggingFaceEndpoint (libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py)"]
    NaturalLanguageHF --> ChatHFCls["ChatHuggingFace (libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py)"]
    NaturalLanguageHF --> HFEmbedCls["HuggingFaceEmbeddings (libs/partners/huggingface/langchain_huggingface/embeddings/huggingface.py)"]
```

Sources: [libs/partners/huggingface/langchain_huggingface/chat_models/huggingface.py:1-46](), [libs/partners/huggingface/langchain_huggingface/llms/huggingface_pipeline.py:39-74](), [libs/partners/huggingface/langchain_huggingface/llms/huggingface_endpoint.py:45-95](), [libs/partners/huggingface/langchain_huggingface/embeddings/huggingface.py:10-28]()

---

# Page: Mistral AI Integration

# Mistral AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/mistralai/langchain_mistralai/_compat.py](libs/partners/mistralai/langchain_mistralai/_compat.py)
- [libs/partners/mistralai/langchain_mistralai/chat_models.py](libs/partners/mistralai/langchain_mistralai/chat_models.py)
- [libs/partners/mistralai/langchain_mistralai/embeddings.py](libs/partners/mistralai/langchain_mistralai/embeddings.py)
- [libs/partners/mistralai/tests/integration_tests/test_chat_models.py](libs/partners/mistralai/tests/integration_tests/test_chat_models.py)
- [libs/partners/mistralai/tests/integration_tests/test_compile.py](libs/partners/mistralai/tests/integration_tests/test_compile.py)
- [libs/partners/mistralai/tests/integration_tests/test_embeddings.py](libs/partners/mistralai/tests/integration_tests/test_embeddings.py)
- [libs/partners/mistralai/tests/integration_tests/test_standard.py](libs/partners/mistralai/tests/integration_tests/test_standard.py)
- [libs/partners/mistralai/tests/unit_tests/test_chat_models.py](libs/partners/mistralai/tests/unit_tests/test_chat_models.py)
- [libs/partners/mistralai/tests/unit_tests/test_embeddings.py](libs/partners/mistralai/tests/unit_tests/test_embeddings.py)

</details>



## Purpose and Scope
This page documents the integration of Mistral AI models into LangChain via the `langchain-mistralai` partner package. It covers:

- The `ChatMistralAI` chat model class implementing Mistral chat completions `[libs/partners/mistralai/langchain_mistralai/chat_models.py:39-199]()`.
- The `MistralAIEmbeddings` class providing access to vector embeddings `[libs/partners/mistralai/langchain_mistralai/embeddings.py:59-211]()`.
- The compatibility layer (`_compat.py`) handling Mistral-specific content blocks, reasoning blocks, and citations `[libs/partners/mistralai/langchain_mistralai/_compat.py:1-181]()`.
- Utilities for normalizing tool call IDs for Mistral's strict formatting constraints `[libs/partners/mistralai/langchain_mistralai/chat_models.py:98-155]()`.

Sources: `[libs/partners/mistralai/langchain_mistralai/chat_models.py:1-199]()`, `[libs/partners/mistralai/langchain_mistralai/embeddings.py:1-211]()`, `[libs/partners/mistralai/langchain_mistralai/_compat.py:1-181]()`

---

## Chat Model Architecture (`ChatMistralAI`)

The `ChatMistralAI` class extends LangChain's `BaseChatModel` `[libs/partners/mistralai/langchain_mistralai/chat_models.py:39-39]()` and provides a full client system to interact with Mistral's chat completions API. It implements both synchronous and asynchronous invocation, streaming token generation, and integrates features like tool calling, retries via `_create_retry_decorator` `[libs/partners/mistralai/langchain_mistralai/chat_models.py:115-123]`, and normalization of Mistral-specific response formats `[libs/partners/mistralai/langchain_mistralai/chat_models.py:157-190]()`.

### Core Features
- Calls Mistral's `/v1/chat/completions` endpoint with structured message payloads.
- Converts LangChain's `BaseMessage` instances to Mistral's expected JSON format.
- Normalizes Mistral response content via `_normalize_mistral_content()` `[libs/partners/mistralai/langchain_mistralai/chat_models.py:157-190]()` to preserve citation/reference blocks inside answer text.
- Implements a tenacity-based retry decorator (`_create_retry_decorator`) that retries on network errors like timeouts or stream errors `[libs/partners/mistralai/langchain_mistralai/chat_models.py:115-123]()`.
- Handles tool calls with strict ID validation and normalization (`_convert_tool_call_id_to_mistral_compatible`) to Mistral's 9-character base62 format `[libs/partners/mistralai/langchain_mistralai/chat_models.py:145-155]()`.
- Uses `httpx` for HTTP client functionality with default SSL context verification `[libs/partners/mistralai/langchain_mistralai/chat_models.py:20-105]()`.

### Essential Classes and Functions

| Class / Function | Description | Location |
|------------------|-------------|----------|
| `ChatMistralAI` | Main chat model interface to Mistral's chat API | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:39-199]()` |
| `_create_retry_decorator` | Creates tenacity retry decorator with retry logic on network errors | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:115-123]()` |
| `_normalize_mistral_content` | Processes Mistral content, rewriting `reference` blocks as `text` with embedded metadata | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:157-190]()` |
| `_convert_tool_call_id_to_mistral_compatible` | Converts general tool call IDs into Mistral-compatible 9-character base62 string | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:145-155]()` |

### Data Flow Diagram: ChatMistralAI Invocation Pipeline

Title: "ChatMistralAI Invocation Pipeline"
```mermaid
graph TD
  UserInput["User Inputs Messages"] --> InvokeMethod["ChatMistralAI.invoke"]
  InvokeMethod --> ConvertMsg["_convert_message_to_mistral_chat_message"]
  ConvertMsg --> HttpPost["httpx.Client.post"]
  HttpPost --> MistralAPI["Mistral Chat Completions API"]
  MistralAPI --> ResponseJSON["Response JSON"]
  ResponseJSON --> NormalizeContent["_normalize_mistral_content"]
  NormalizeContent --> ParseResult["Parse to ChatResult / AIMessage"]
  ParseResult --> OutputUser["Return to User"]
```

Sources: `[libs/partners/mistralai/langchain_mistralai/chat_models.py:39-199]()`, `[libs/partners/mistralai/tests/integration_tests/test_chat_models.py:1-189]()`

---

## Embeddings Integration (`MistralAIEmbeddings`)

The `MistralAIEmbeddings` class is a Pydantic model implementing the `Embeddings` interface from `langchain_core.embeddings`, wrapping calls to Mistral's embedding API `[libs/partners/mistralai/langchain_mistralai/embeddings.py:59-211]()`.

### Highlights

- Supports synchronous and asynchronous embedding generation using internal `httpx.Client` and `httpx.AsyncClient` `[libs/partners/mistralai/langchain_mistralai/embeddings.py:146-202]`.
- Manages request retries on transient errors using Tenacity with custom retry conditions implemented in `_is_retryable_error` `[libs/partners/mistralai/langchain_mistralai/embeddings.py:32-48]`.
- Uses a batch token limit (`MAX_TOKENS = 16_000`) to control request payload sizes across multiple documents `[libs/partners/mistralai/langchain_mistralai/embeddings.py:25-29]`.
- Provides fallback `DummyTokenizer` to emulate token counts if the Hugging Face tokenizer cannot be loaded `[libs/partners/mistralai/langchain_mistralai/embeddings.py:51-56]`.
- Reads API key from environment variable `MISTRAL_API_KEY` or constructor parameter `[libs/partners/mistralai/langchain_mistralai/embeddings.py:152-155]`.
- Produces 1024-dimensional float vector embeddings `[libs/partners/mistralai/tests/integration_tests/test_embeddings.py:12-90]()`.

### Key Classes and Functions

| Class / Function | Description | Location |
|------------------|-------------|----------|
| `MistralAIEmbeddings` | Manages embedding requests and clients for Mistral embeddings | `[libs/partners/mistralai/langchain_mistralai/embeddings.py:59-170]()` |
| `_is_retryable_error` | Determines if an exception (timeout, HTTP 429, 5xx) should be retried | `[libs/partners/mistralai/langchain_mistralai/embeddings.py:32-48]()` |
| `DummyTokenizer` | Dummy tokenizer returning characters as tokens if pretrained tokenizer unavailable | `[libs/partners/mistralai/langchain_mistralai/embeddings.py:51-56]()` |

### Natural Language to Code Entity Space Diagram: Embeddings Pipeline

Title: "Embeddings Pipeline Architecture"
```mermaid
graph TD
  NaturalLanguage["Natural Language Text"] --> EmbedQuery["MistralAIEmbeddings.embed_query"]
  EmbedQuery --> ValidateEnv["validate_environment"]
  ValidateEnv --> HttpClient["httpx.Client"]
  HttpClient --> PostEndpoint["POST /v1/embeddings"]
  PostEndpoint --> MistralAPIResponse["Mistral Embeddings API Response"]
  MistralAPIResponse --> FloatVector["Float Vector Embedding Output"]
```

Sources: `[libs/partners/mistralai/langchain_mistralai/embeddings.py:1-211]()`, `[libs/partners/mistralai/tests/integration_tests/test_embeddings.py:1-90]()`

---

## Content Block Translation and Compatibility Layer (`_compat.py`)

Mistral's API uses specialized content blocks in chat completions to represent citations, reasoning steps, and tool calls outside standard LangChain v1 message schemas. The `_compat.py` module provides bidirectional translation between Mistral native content blocks and standard LangChain `AIMessage` content blocks with annotations `[libs/partners/mistralai/langchain_mistralai/_compat.py:1-181]()`.

### Core Functions

| Function | Description | Location |
|----------|-------------|----------|
| `_convert_from_v1_to_mistral` | Converts LangChain v1 content blocks to Mistral format, handling annotations like citations and reasoning blocks into Mistral's native types | `[libs/partners/mistralai/langchain_mistralai/_compat.py:12-83]()` |
| `_convert_to_v1_from_mistral` | Converts Mistral native message content (including citations and thoughts) back into LangChain v1 standard `ContentBlock` structure with proper annotations | `[libs/partners/mistralai/langchain_mistralai/_compat.py:86-168]()` |

### Content Block Mappings

| Mistral Structure | Corresponding LangChain v1 Content Block | Translation Function |
|-------------------|-----------------------------------------|---------------------|
| `{"type": "text", "text": "...", "reference": {...}}` | `TextContentBlock` + `Citation` annotation | `_convert_to_v1_from_mistral` `[libs/partners/mistralai/langchain_mistralai/_compat.py:100-123]()` |
| `{"type": "thinking", "thinking": [...]}` | `ReasoningContentBlock` | `_convert_to_v1_from_mistral` `[libs/partners/mistralai/langchain_mistralai/_compat.py:125-139]()` |
| Tool calls represented as `tool_call` blocks | `ToolCall` content block | `_convert_to_v1_from_mistral` `[libs/partners/mistralai/langchain_mistralai/_compat.py:158-166]()` |

Sources: `[libs/partners/mistralai/langchain_mistralai/_compat.py:1-181]()`, `[libs/partners/mistralai/langchain_mistralai/chat_models.py:157-190]()`

---

## Tool Call ID Formatting and Validation

Mistral AI imposes strict requirements on tool call IDs, requiring a 9-character string composed exclusively of alphanumeric characters (`^[a-zA-Z0-9]{9}$`) `[libs/partners/mistralai/langchain_mistralai/chat_models.py:98-99]()`. LangChain utilities enforce and normalize arbitrary tool call IDs to this standard.

### Important Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `_is_valid_mistral_tool_call_id` | Validates if a tool call ID matches `^[a-zA-Z0-9]{9}$` | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:126-128]()` |
| `_base62_encode` | Encodes integer values into a base62 string representation | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:131-142]()` |
| `_convert_tool_call_id_to_mistral_compatible` | Hashes and encodes arbitrary tool call IDs into valid Mistral 9-char base62 IDs | `[libs/partners/mistralai/langchain_mistralai/chat_models.py:145-155]()` |

### Tool Call ID Normalization Flow Diagram

Title: "Tool Call ID Normalization Flow"
```mermaid
graph TD
  InputID["User Provided ToolCallID"] --> ValidCheck["_is_valid_mistral_tool_call_id"]
  ValidCheck -->|Valid| OutputID["Return Original ID"]
  ValidCheck -->|Invalid| HashID["SHA256 Hash of InputID"]
  HashID --> IntID["Convert Hash Bytes to Integer"]
  IntID --> Base62Enc["_base62_encode"]
  Base62Enc --> FinalID["Trim or Pad to 9 Characters"]
  FinalID --> OutputID["Return Normalized Mistral ToolCallID"]
```

Sources: `[libs/partners/mistralai/langchain_mistralai/chat_models.py:98-155]()`, `[libs/partners/mistralai/tests/unit_tests/test_chat_models.py:59-70]()`

---

# Summary

The Mistral AI Integration package in LangChain (`langchain-mistralai`) provides chat models and embedding clients fully aligned with Mistral's API endpoints:

- `ChatMistralAI` supports advanced chat functionalities with structured outputs, referencing, tool calls, and tenacity retries.
- `MistralAIEmbeddings` manages efficient vector embedding generation with batching limits, retries, and async support.
- Compatibility layers in `_compat.py` allow seamless translation between Mistral's rich content blocks and LangChain's standard schemas, preserving citations and reasoning blocks.
- Utility functions ensure that tool call IDs comply with Mistral format constraints to prevent validation errors at runtime.

Sources:
- `[libs/partners/mistralai/langchain_mistralai/chat_models.py:1-199]()`
- `[libs/partners/mistralai/langchain_mistralai/embeddings.py:1-211]()`
- `[libs/partners/mistralai/langchain_mistralai/_compat.py:1-181]()`
- `[libs/partners/mistralai/tests/unit_tests/test_chat_models.py:1-206]()`
- `[libs/partners/mistralai/tests/integration_tests/test_chat_models.py:1-189]()`
- `[libs/partners/mistralai/tests/integration_tests/test_embeddings.py:1-90]()`

---

# Page: Vector Stores and Retrieval Partners

# Vector Stores and Retrieval Partners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/langchain/langchain_classic/agents/agent.py](libs/langchain/langchain_classic/agents/agent.py)
- [libs/langchain/langchain_classic/agents/agent_iterator.py](libs/langchain/langchain_classic/agents/agent_iterator.py)
- [libs/langchain/langchain_classic/retrievers/multi_vector.py](libs/langchain/langchain_classic/retrievers/multi_vector.py)
- [libs/partners/chroma/.gitignore](libs/partners/chroma/.gitignore)
- [libs/partners/chroma/LICENSE](libs/partners/chroma/LICENSE)
- [libs/partners/chroma/langchain_chroma/__init__.py](libs/partners/chroma/langchain_chroma/__init__.py)
- [libs/partners/chroma/langchain_chroma/py.typed](libs/partners/chroma/langchain_chroma/py.typed)
- [libs/partners/chroma/langchain_chroma/vectorstores.py](libs/partners/chroma/langchain_chroma/vectorstores.py)
- [libs/partners/chroma/scripts/check_imports.py](libs/partners/chroma/scripts/check_imports.py)
- [libs/partners/chroma/tests/integration_tests/fake_embeddings.py](libs/partners/chroma/tests/integration_tests/fake_embeddings.py)
- [libs/partners/chroma/tests/integration_tests/test_compile.py](libs/partners/chroma/tests/integration_tests/test_compile.py)
- [libs/partners/chroma/tests/integration_tests/test_vectorstores.py](libs/partners/chroma/tests/integration_tests/test_vectorstores.py)
- [libs/partners/chroma/tests/unit_tests/test_standard.py](libs/partners/chroma/tests/unit_tests/test_standard.py)
- [libs/partners/chroma/tests/unit_tests/test_vectorstores.py](libs/partners/chroma/tests/unit_tests/test_vectorstores.py)
- [libs/partners/exa/README.md](libs/partners/exa/README.md)
- [libs/partners/exa/langchain_exa/__init__.py](libs/partners/exa/langchain_exa/__init__.py)
- [libs/partners/exa/langchain_exa/_utilities.py](libs/partners/exa/langchain_exa/_utilities.py)
- [libs/partners/exa/langchain_exa/retrievers.py](libs/partners/exa/langchain_exa/retrievers.py)
- [libs/partners/exa/langchain_exa/tools.py](libs/partners/exa/langchain_exa/tools.py)
- [libs/partners/exa/tests/integration_tests/test_compile.py](libs/partners/exa/tests/integration_tests/test_compile.py)
- [libs/partners/exa/tests/integration_tests/test_retriever.py](libs/partners/exa/tests/integration_tests/test_retriever.py)
- [libs/partners/exa/tests/integration_tests/test_search_tool.py](libs/partners/exa/tests/integration_tests/test_search_tool.py)
- [libs/partners/exa/tests/unit_tests/test_retrievers.py](libs/partners/exa/tests/unit_tests/test_retrievers.py)
- [libs/partners/nomic/README.md](libs/partners/nomic/README.md)
- [libs/partners/qdrant/langchain_qdrant/qdrant.py](libs/partners/qdrant/langchain_qdrant/qdrant.py)
- [libs/partners/qdrant/langchain_qdrant/vectorstores.py](libs/partners/qdrant/langchain_qdrant/vectorstores.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_add_texts.py](libs/partners/qdrant/tests/integration_tests/async_api/test_add_texts.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_from_texts.py](libs/partners/qdrant/tests/integration_tests/async_api/test_from_texts.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_max_marginal_relevance.py](libs/partners/qdrant/tests/integration_tests/async_api/test_max_marginal_relevance.py)
- [libs/partners/qdrant/tests/integration_tests/async_api/test_similarity_search.py](libs/partners/qdrant/tests/integration_tests/async_api/test_similarity_search.py)
- [libs/partners/qdrant/tests/integration_tests/common.py](libs/partners/qdrant/tests/integration_tests/common.py)
- [libs/partners/qdrant/tests/integration_tests/test_add_texts.py](libs/partners/qdrant/tests/integration_tests/test_add_texts.py)
- [libs/partners/qdrant/tests/integration_tests/test_embedding_interface.py](libs/partners/qdrant/tests/integration_tests/test_embedding_interface.py)
- [libs/partners/xai/langchain_xai/__init__.py](libs/partners/xai/langchain_xai/__init__.py)

</details>



## Purpose and Scope
This page documents the partner integrations for vector stores, embeddings, and retrieval primitives within the LangChain monorepo (`libs/partners/`). It covers the architectural implementation, class hierarchies, data transformation pipelines, and advanced retrieval patterns for **Chroma** (`langchain-chroma`), **Qdrant** (`langchain-qdrant`), **Nomic** embeddings (`langchain-nomic`), **Exa** search retrievers/tools (`langchain-exa`), and classic retrieval utilities like **Multi-Vector Retrieval** (`langchain-classic`).

Sources: [libs/partners/chroma/pyproject.toml:6-28](), [libs/partners/qdrant/pyproject.toml:24-28](), [libs/partners/exa/langchain_exa/retrievers.py:20-107]()

---

## 1. Chroma Integration (`langchain-chroma`)

The `langchain-chroma` package bridges LangChain's core `VectorStore` abstraction and the underlying `chromadb` client. It supports dense vector similarity search, maximal marginal relevance (MMR) reranking, and local/cloud persistence configurations [libs/partners/chroma/pyproject.toml:6-28](), [libs/partners/chroma/langchain_chroma/vectorstores.py:155-207]().

### Core Class: `Chroma`

Defined as a subclass of `VectorStore` in `libs/partners/chroma/langchain_chroma/vectorstores.py`, `Chroma` encapsulates collection operations. Key initialization parameters include:
- `collection_name`: Identifier of the collection.
- `embedding_function`: Interface to compute embeddings for text and queries.
- Client connection settings: `client`, `client_settings`, `persist_directory`, `host`, `port`, `ssl`, `headers`, `chroma_cloud_api_key`, `tenant`, and `database` [libs/partners/chroma/langchain_chroma/vectorstores.py:155-203]().

### Data Transformation and Result Parsing

Raw API responses from `chromadb` are normalized into LangChain `Document` objects via helper functions [libs/partners/chroma/langchain_chroma/vectorstores.py:35-73]():
- `_results_to_docs(results)`: Extracts page content and metadata into `list[Document]` [libs/partners/chroma/langchain_chroma/vectorstores.py:35-36]().
- `_results_to_docs_and_scores(results)`: Pairs documents with distance/similarity scores [libs/partners/chroma/langchain_chroma/vectorstores.py:39-55]().
- `_results_to_docs_and_vectors(results)`: Extracts documents along with their embedding `np.ndarray` vectors [libs/partners/chroma/langchain_chroma/vectorstores.py:58-73]().

### NumPy-Based Similarity and MMR Implementations

`Chroma` implements custom evaluation routines in NumPy:
- `cosine_similarity(X, Y)`: Row-wise cosine similarity calculation between matrices `X` and `Y` [libs/partners/chroma/langchain_chroma/vectorstores.py:79-107]().
- `maximal_marginal_relevance(query_embedding, embedding_list, lambda_mult, k)`: Iterative selection balancing query relevance and result diversity [libs/partners/chroma/langchain_chroma/vectorstores.py:109-153]().

### Diagram: Chroma Vector Store Query Pipeline (Code Entity Space)

```mermaid
graph TD
    UserCall[""Chroma.similarity_search()""] -->|embeds query| EmbedFunc[""Embeddings.__call__()""]
    EmbedFunc -->|query vector| ClientAPI[""chromadb.api.client.SharedSystemClient""]
    ClientAPI -->|raw query results| ResultParser[""_results_to_docs_and_scores()""]
    ResultParser --> FinalDocs[""list[tuple[Document, float]]""]
```
Sources: [libs/partners/chroma/langchain_chroma/vectorstores.py:35-153](), [libs/partners/chroma/tests/integration_tests/test_vectorstores.py:35-50]()

---

## 2. Qdrant Integration (`langchain-qdrant`)

The `langchain-qdrant` package provides dense, sparse, and hybrid search integration utilizing the official `qdrant-client` package [libs/partners/qdrant/pyproject.toml:24-28]().

### Core Class: `QdrantVectorStore`

`QdrantVectorStore` implements LangChain’s `VectorStore` interface, supporting different retrieval modalities governed by the `RetrievalMode` enum (`DENSE`, `SPARSE`, and `HYBRID`) [libs/partners/qdrant/langchain_qdrant/qdrant.py:28-36]().

### Initialization Parameters
- `client`: Instance of `QdrantClient`.
- `collection_name`: Target collection name.
- `embedding`: Dense embedding function.
- `sparse_embedding`: Sparse embedding function.
- `retrieval_mode`: Determines query construction path (`RetrievalMode`).

Sources: [libs/partners/qdrant/langchain_qdrant/qdrant.py:28-221]()

### Diagram: Qdrant Retrieval Routing (Code Entity Space)

```mermaid
graph TD
    Query[""QdrantVectorStore.similarity_search()""] --> ModeCheck{"RetrievalMode"}
    ModeCheck -->|DENSE| DenseExec[""Dense Vector Search""]
    ModeCheck -->|SPARSE| SparseExec[""Sparse Inverted Index Search""]
    ModeCheck -->|HYBRID| HybridExec[""Dense + Sparse Fusion Search""]
    DenseExec --> Client[""QdrantClient.search()""]
    SparseExec --> Client
    HybridExec --> Client
    Client --> Results[""list[Document]""]
```
Sources: [libs/partners/qdrant/langchain_qdrant/qdrant.py:28-100](), [libs/partners/qdrant/langchain_qdrant/vectorstores.py:35-100]()

---

## 3. Nomic Embeddings Integration (`langchain-nomic`)

The `langchain-nomic` package integrates Nomic's embedding models and multimodal processing capabilities into LangChain [libs/partners/nomic/README.md](). It depends on `nomic` and `pillow` for handling text and image embedding workloads.

Sources: [libs/partners/nomic/README.md]()

---

## 4. Exa Search Retriever and Tools (`langchain-exa`)

`libs/partners/exa/` connects LangChain to the Exa AI web search engine [libs/partners/exa/README.md]().

### `ExaSearchRetriever`
Extends `BaseRetriever` to perform web searches and return enriched `Document` objects [libs/partners/exa/langchain_exa/retrievers.py:20-107](). Configuration includes filtering by domain (`include_domains`, `exclude_domains`), crawl dates, publication dates, and summary extraction [libs/partners/exa/langchain_exa/retrievers.py:36-60](). Metadata normalization is handled via `_get_metadata()` [libs/partners/exa/langchain_exa/retrievers.py:20-33]().

### `ExaSearchResults` Tool
A `BaseTool` implementation wrapping Exa search for agentic workflows [libs/partners/exa/langchain_exa/tools.py:21-130]().

Sources: [libs/partners/exa/langchain_exa/retrievers.py:20-107](), [libs/partners/exa/langchain_exa/tools.py:21-130]()

---

## 5. Advanced Retrieval Pattern: Multi-Vector Retrieval (`langchain-classic`)

The `MultiVectorRetriever` pattern separates chunk-level indexing from full document storage [libs/langchain/langchain_classic/retrievers/multi_vector.py:29-155]().

### Data Flow Diagram: Multi-Vector Retrieval Execution

```mermaid
graph TD
    Query[""MultiVectorRetriever._get_relevant_documents()""] -->|similarity_search| VectorStore[""VectorStore (Child Chunks)""]
    VectorStore -->|retrieved child chunks| MetadataExtract[""Extract parent ID via id_key""]
    MetadataExtract -->|docstore.mget()| DocStore[""ByteStore / BaseStore (Parent Docs)""]
    DocStore --> Output[""Hydrated Parent Documents""]
```
Sources: [libs/langchain/langchain_classic/retrievers/multi_vector.py:29-155]()

---

## 6. Summary Table of Vector Store Partners

| Integration | Core Class | Primary Capabilities | Async Support |
| :--- | :--- | :--- | :--- |
| Chroma | `Chroma` | Dense vector search, native NumPy MMR, persistence | Yes |
| Qdrant | `QdrantVectorStore` | Dense, sparse, and hybrid fusion retrieval | Yes |
| Nomic | `langchain_nomic` | Text and multimodal embeddings | Yes |
| Exa | `ExaSearchRetriever`, `ExaSearchResults` | AI-optimized web search, live crawl, metadata extraction | Yes |
| Multi-Vector | `MultiVectorRetriever` | Chunk-level retrieval mapping to parent document stores | Yes |

Sources: [libs/partners/chroma/langchain_chroma/vectorstores.py:155-207](), [libs/partners/qdrant/langchain_qdrant/qdrant.py:28-100](), [libs/partners/exa/langchain_exa/retrievers.py:20-107](), [libs/langchain/langchain_classic/retrievers/multi_vector.py:29-155]()

---

# Page: Typesafe Partner Package

# Typesafe Partner Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/partners/typesafe/README.md](libs/partners/typesafe/README.md)
- [libs/partners/typesafe/langchain_typesafe/__init__.py](libs/partners/typesafe/langchain_typesafe/__init__.py)
- [libs/partners/typesafe/langchain_typesafe/_version.py](libs/partners/typesafe/langchain_typesafe/_version.py)
- [libs/partners/typesafe/langchain_typesafe/classifier.py](libs/partners/typesafe/langchain_typesafe/classifier.py)
- [libs/partners/typesafe/langchain_typesafe/client.py](libs/partners/typesafe/langchain_typesafe/client.py)
- [libs/partners/typesafe/langchain_typesafe/experimental/__init__.py](libs/partners/typesafe/langchain_typesafe/experimental/__init__.py)
- [libs/partners/typesafe/langchain_typesafe/experimental/middleware/__init__.py](libs/partners/typesafe/langchain_typesafe/experimental/middleware/__init__.py)
- [libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py](libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py)
- [libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py](libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py)
- [libs/partners/typesafe/langchain_typesafe/types.py](libs/partners/typesafe/langchain_typesafe/types.py)
- [libs/partners/typesafe/pyproject.toml](libs/partners/typesafe/pyproject.toml)
- [libs/partners/typesafe/tests/integration_tests/experimental/__init__.py](libs/partners/typesafe/tests/integration_tests/experimental/__init__.py)
- [libs/partners/typesafe/tests/integration_tests/experimental/middleware/__init__.py](libs/partners/typesafe/tests/integration_tests/experimental/middleware/__init__.py)
- [libs/partners/typesafe/tests/integration_tests/experimental/middleware/test_auto_mode.py](libs/partners/typesafe/tests/integration_tests/experimental/middleware/test_auto_mode.py)
- [libs/partners/typesafe/tests/integration_tests/experimental/middleware/test_model_router.py](libs/partners/typesafe/tests/integration_tests/experimental/middleware/test_model_router.py)
- [libs/partners/typesafe/tests/integration_tests/test_classifier.py](libs/partners/typesafe/tests/integration_tests/test_classifier.py)
- [libs/partners/typesafe/tests/unit_tests/experimental/__init__.py](libs/partners/typesafe/tests/unit_tests/experimental/__init__.py)
- [libs/partners/typesafe/tests/unit_tests/experimental/middleware/__init__.py](libs/partners/typesafe/tests/unit_tests/experimental/middleware/__init__.py)
- [libs/partners/typesafe/tests/unit_tests/experimental/middleware/test_auto_mode.py](libs/partners/typesafe/tests/unit_tests/experimental/middleware/test_auto_mode.py)
- [libs/partners/typesafe/tests/unit_tests/experimental/middleware/test_model_router.py](libs/partners/typesafe/tests/unit_tests/experimental/middleware/test_model_router.py)
- [libs/partners/typesafe/tests/unit_tests/test_classifier.py](libs/partners/typesafe/tests/unit_tests/test_classifier.py)
- [libs/partners/typesafe/tests/unit_tests/test_imports.py](libs/partners/typesafe/tests/unit_tests/test_imports.py)
- [libs/partners/typesafe/uv.lock](libs/partners/typesafe/uv.lock)

</details>



## Purpose and Scope

The `langchain-typesafe` partner package (`libs/partners/typesafe/`) [libs/partners/typesafe/pyproject.toml:6-8]() provides integration for TypeSafe's probabilistic classification and scoring platform within the LangChain ecosystem. It exposes a primary `TypeSafeClassifier` [libs/partners/typesafe/langchain_typesafe/classifier.py:44-45]() as a standard LangChain `Runnable` for composable classification workflows. Additionally, the package includes experimental agent middleware—`ModelRouterMiddleware` [libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py:79-80]() and `AutoModeMiddleware` [libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py:84-85]()—to support dynamic model routing and risk-aware tool execution within LangChain agents.

This offering enables advanced use cases such as routing tasks to different models based on content and blocking high-risk tool calls before execution based on probabilistic risk assessments.

Sources: [libs/partners/typesafe/README.md:1-18](), [libs/partners/typesafe/pyproject.toml:6-8](), [libs/partners/typesafe/langchain_typesafe/classifier.py:44-45](), [libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py:79-80](), [libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py:84-85]()

---

## Package Structure and Configuration

The `langchain-typesafe` package is organized as a standalone partner workspace with a dedicated `pyproject.toml` [libs/partners/typesafe/pyproject.toml:1-28](). It relies primarily on:

- `httpx2` for HTTP/HTTPS transport [libs/partners/typesafe/pyproject.toml:25-25]().
- `langchain-core` for core runnable interfaces and message types [libs/partners/typesafe/pyproject.toml:26-26]().
- Optional LangChain agent dependencies under the `experimental` extra for advanced middleware features [libs/partners/typesafe/pyproject.toml:30-30]().

| Component | Path / Target | Description |
|---|---|---|
| **Package Definition** | `libs/partners/typesafe/pyproject.toml` [libs/partners/typesafe/pyproject.toml:1-28]() | Defines project metadata, dependencies, optional extras (e.g., `experimental`), and lint/test settings. |
| **Main Classifier** | `libs/partners/typesafe/langchain_typesafe/classifier.py` [libs/partners/typesafe/langchain_typesafe/classifier.py:44-46]() | Implements the `TypeSafeClassifier` runnable that serializes structured state to TypeSafe API requests. |
| **Experimental Middleware** | `libs/partners/typesafe/langchain_typesafe/experimental/middleware/` [libs/partners/typesafe/langchain_typesafe/experimental/middleware/__init__.py:1-9]() | Contains `ModelRouterMiddleware` and `AutoModeMiddleware` classes for dynamic model routing and tool risk classification respectively. |

The experimental middleware requires optional extras and depends on LangChain’s agent framework, enabling lifecycle hooks and agent state management.

Sources: [libs/partners/typesafe/pyproject.toml:1-55](), [libs/partners/typesafe/langchain_typesafe/experimental/middleware/__init__.py:1-9]()

---

## Core Classifier: `TypeSafeClassifier`

`TypeSafeClassifier` [libs/partners/typesafe/langchain_typesafe/classifier.py:44-45]() is a LangChain `RunnableSerializable` that allows querying one or more typed questions about JSON-compatible or LangChain message state. It supports three key question types defined in `libs/partners/typesafe/langchain_typesafe/types.py`:

- `Noul`: Binary yes/no questions with probability outputs [libs/partners/typesafe/README.md:34-34](), [libs/partners/typesafe/langchain_typesafe/types.py:51-58]().
- `Choice`: Categorical questions selecting one label with probabilities and confidence [libs/partners/typesafe/README.md:27-33](), [libs/partners/typesafe/langchain_typesafe/types.py:97-103]().
- `Score`: Ordinal scoring along an ordered rubric returning expected values and distributions [libs/partners/typesafe/README.md:35-38](), [libs/partners/typesafe/langchain_typesafe/types.py:149-156]().

### Data Flow and Invocation

Title: "TypeSafeClassifierInvocationDataFlow"
```mermaid
graph TD
    Req["ClassifierRequest"] -->|invoke()/ainvoke()| Classifier["TypeSafeClassifier"]
    Classifier -->|serialize_state| JSONPayload["SerializedJSONPayload"]
    JSONPayload -->|HTTPPOST| HTTPClient["httpx2.Client"]
    HTTPClient -->|POST /v1/systemone| API["TypeSafeWebAPI"]
    API -->|HTTPResponse| Resp["RawJSONResponse"]
    Resp -->|parse_response()| ParsedResp["ClassifierResponse"]
```
*Figure 1: TypeSafeClassifier Invocation Data Flow*

Sources: [libs/partners/typesafe/langchain_typesafe/classifier.py:44-148](), [libs/partners/typesafe/langchain_typesafe/classifier.py:157-176](), [libs/partners/typesafe/tests/unit_tests/test_classifier.py:138-203]()

### Implementation Details

- **State Serialization**: Custom recursive serialization converts LangChain messages and sequences transparently to JSON format compatible with TypeSafe's API [libs/partners/typesafe/classifier.py:65-70](), [libs/partners/typesafe/langchain_typesafe/_state.py]().
- **Authentication**: API keys are automatically read from the environment variable `TYPESAFE_API_KEY` or passed explicitly to the constructor using secrets-safe types (`SecretStr`) [libs/partners/typesafe/classifier.py:71-72](), [libs/partners/typesafe/classifier.py:157-168]().
- **HTTP Transport**: The classifier manages internal sync and async HTTP clients, supporting client injection for proxies, custom transports, or connection pooling [libs/partners/typesafe/classifier.py:54-64]().
- **Error Handling**: Errors raised during API calls inherit LangChain’s model-error hierarchy, allowing fine-grained exception catching for authentication, rate limits, timeouts, and internal server errors [libs/partners/typesafe/README.md:163-184](), [libs/partners/typesafe/client.py]().

Sources: [libs/partners/typesafe/langchain_typesafe/classifier.py:44-148](), [libs/partners/typesafe/langchain_typesafe/classifier.py:157-176](), [libs/partners/typesafe/tests/unit_tests/test_classifier.py:138-203]()

---

## Experimental Agent Middleware

The experimental middleware classes extend LangChain agent execution lifecycles by integrating TypeSafe probabilistic classification for routing and safety enforcement. These modules require installation with the `experimental` extra (`langchain-typesafe[experimental]`) [libs/partners/typesafe/README.md:62-68]() and rely on LangChain’s agent middleware APIs [libs/partners/typesafe/experimental/middleware/auto_mode.py:8-23](), [libs/partners/typesafe/experimental/middleware/model_router.py:8-20]().

Title: "AgentMiddlewareIntegrationSpaceMapping"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        U1["UserRequestTaskRouting"]
        U2["ToolExecutionFileDeletionRiskAssessment"]
    end
    subgraph CodeEntitySpace["CodeEntitySpace"]
        U1 -->|runs before agent| MRM["ModelRouterMiddleware"]
        MRM -->|uses| TSC["TypeSafeClassifier"]
        TSC -->|produces ChoiceAnswer| State["_ModelRouterState"]
        State -->|routes model calls| Model["BaseChatModel"]
        
        U2 -->|wraps tool calls| AMM["AutoModeMiddleware"]
        AMM -->|uses| TSC
        TSC -->|produces NoulAnswer| RiskDecision["RiskDecisionThreshold"]
        RiskDecision -->|Yes| BlockMsg["ToolMessageError"]
        RiskDecision -->|No| ToolRun["BaseToolExecution"]
    end
```
*Figure 2: Natural Language Space to Code Entity Space: Agent Middleware Integration*

Sources: [libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py:79-196](), [libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py:84-187]()

### `ModelRouterMiddleware`

This middleware routes agent execution to one of several models based on the classification of the most recent human message using a TypeSafe `Choice` question [libs/partners/typesafe/experimental/middleware/model_router.py:79-87]().

- **Core Role**: Before any agent run starts, it calls the classifier on the latest human message to select a model route [libs/partners/typesafe/experimental/middleware/model_router.py:164-175]().
- **Configuration**: Takes a mapping of route names to `ModelChoice` objects, which contain model strings or `BaseChatModel` instances plus task suitability criteria [libs/partners/typesafe/experimental/middleware/model_router.py:41-53]().
- **State Management**: Stores the full `ChoiceAnswer` in agent state under the key `model_route`. This enables downstream access to detailed probabilities and confidence scores [libs/partners/typesafe/experimental/middleware/model_router.py:73-77]().
- **Dynamic Routing**: Wraps all model calls in the agent to ensure they are dispatched to the selected model instance for the session [libs/partners/typesafe/experimental/middleware/model_router.py:190-196]().
- **Validation**: Requires at least one model choice; empty mappings cause validation errors [libs/partners/typesafe/experimental/middleware/model_router.py:54-59]().
- **Initialization**: Model strings are resolved once into LangChain chat models at construction time [libs/partners/typesafe/experimental/middleware/model_router.py:146-151]().

Title: "ModelRouterMiddlewareArchitecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        NLTask["UserPromptContext"]
    end
    subgraph CodeEntitySpace["CodeEntitySpace"]
        Configuration["_ModelRouterConfig"] -->|validates| ModelRouter["ModelRouterMiddleware"]
        ModelRouter -->|creates| Classifier["TypeSafeClassifier"]
        ModelRouter -->|initializes| Models["models"]
        NLTask -->|before_agent| LatestMsg["_latest_human_message"]
        Classifier -->|returns| Answer["ChoiceAnswer"]
        ModelRouter -->|wrap_model_call| Models
    end
```
*Figure 3: ModelRouterMiddleware Flow and Key Classes*

Sources: [libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py:41-153](), [libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py:158-195]()

### `AutoModeMiddleware`

`AutoModeMiddleware` acts as a gatekeeper on explicitly configured tool calls, blocking those deemed risky or insufficiently authorized by a TypeSafe `Noul` binary classification [libs/partners/typesafe/experimental/middleware/auto_mode.py:84-99]().

- **Operation**: Right before tool invocation, the middleware calls the classifier with contextual messages and tool call details [libs/partners/typesafe/experimental/middleware/auto_mode.py:170-182]().
- **Risk Threshold**: Calls with the `is_risky` probability greater or equal to 0.5 are blocked and replaced with a `ToolMessage` error; others are allowed to proceed normally [libs/partners/typesafe/experimental/middleware/auto_mode.py:38-39]().
- **Configurable Criteria**: Accepts optional human-readable criteria clarifying what constitutes risky and safe outcomes [libs/partners/typesafe/experimental/middleware/auto_mode.py:114-116]().
- **Tools Configuration**: Accepts both tool names (strings) and `BaseTool` instances to determine which tools are guarded [libs/partners/typesafe/experimental/middleware/auto_mode.py:64-64]().
- **Fail-Closed**: Classification failures propagate, halting execution to prevent risky calls from proceeding unchecked [libs/partners/typesafe/experimental/middleware/auto_mode.py:96-97]().
- **Trace Exclusion**: Middleware excludes tool argument payloads from trace policy for privacy [libs/partners/typesafe/experimental/middleware/auto_mode.py:139-140]().

Title: "AutoModeMiddlewareRiskAnalysisFlow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        ToolIntent["ToolCallIntent"]
    end
    subgraph CodeEntitySpace["CodeEntitySpace"]
        Tools["BaseToolInstances"] -->|track| AutoMode["AutoModeMiddleware"]
        AutoMode -->|creates| Classifier["TypeSafeClassifier"]
        ToolIntent -->|intercepts| AutoMode
        AutoMode -->|build state| State["ClassificationState"]
        State -->|classifier.invoke| Answer["NoulAnswer"]
        Answer -->|threshold check| Decision["RiskDecision"]
        Decision -->|Yes| ErrorMsg["ToolMessageError"]
        Decision -->|No| ExecuteTool["BaseToolExecution"]
    end
```
*Figure 4: AutoModeMiddleware Tool Execution Risk Analysis*

Sources: [libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py:61-168](), [libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py:170-185]()

---

# References

| Source File | Lines |
|---|---|
| `libs/partners/typesafe/README.md` | 1-18, 27-68, 163-184 |
| `libs/partners/typesafe/pyproject.toml` | 1-55 |
| `libs/partners/typesafe/langchain_typesafe/classifier.py` | 44-148, 157-176 |
| `libs/partners/typesafe/langchain_typesafe/experimental/middleware/model_router.py` | 41-153, 79-196 |
| `libs/partners/typesafe/langchain_typesafe/experimental/middleware/auto_mode.py` | 61-168, 170-185 |
| `libs/partners/typesafe/langchain_typesafe/experimental/middleware/__init__.py` | 1-9 |
| `libs/partners/typesafe/tests/unit_tests/test_classifier.py` | 138-203 |
| `libs/partners/typesafe/tests/unit_tests/experimental/middleware/test_model_router.py` | 1-188 |
| `libs/partners/typesafe/tests/unit_tests/experimental/middleware/test_auto_mode.py` | 1-202 |
| `libs/partners/typesafe/langchain_typesafe/types.py` | 34-187 |

---

# Page: Shared Tooling Packages

# Shared Tooling Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/model-profiles/pyproject.toml](libs/model-profiles/pyproject.toml)
- [libs/model-profiles/uv.lock](libs/model-profiles/uv.lock)
- [libs/standard-tests/pyproject.toml](libs/standard-tests/pyproject.toml)
- [libs/standard-tests/uv.lock](libs/standard-tests/uv.lock)
- [libs/text-splitters/pyproject.toml](libs/text-splitters/pyproject.toml)
- [libs/text-splitters/uv.lock](libs/text-splitters/uv.lock)

</details>



## Purpose and Scope

The LangChain monorepo includes several standalone support and tooling packages located under `libs/` that provide cross-cutting capabilities for text manipulation, conformance testing, and model metadata management. These packages decouple heavy testing dependencies, NLP libraries, and CLI utilities from `langchain-core` while providing standardized infrastructure utilized across partner integration packages and the primary runtime packages (`libs/text-splitters/`, `libs/standard-tests/`, `libs/model-profiles/`) [libs/text-splitters/pyproject.toml:6-22](), [libs/standard-tests/pyproject.toml:6-22](), [libs/model-profiles/pyproject.toml:6-22]().

For detailed documentation, refer to the child pages:
- [Text Splitters](#6.1) — TextSplitter base, character/markdown/HTML/JSON/JSX splitters and NLP-based splitters.
- [Standard Tests (langchain-tests)](#6.2) — Conformance test suites for chat models, tools, vector stores, retrievers, stores; pytest plugin and sandboxes.
- [Model Profiles](#6.3) — ModelProfile schema, langchain-profiles CLI refresh/summarize, augmentation TOMLs, generated _profiles.py per provider.

---

## Big Picture: Shared Tooling in the Monorepo Architecture

The shared tooling packages act as utility layers supporting core abstractions, partner packages, and continuous integration pipelines. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:TextProcessing"
        NL_Text["RawDocumentCorpus"] --> TS["langchain-text-splitters package libs/text-splitters"]
    end
    
    subgraph "CodeEntitySpace:SplitterClasses"
        TS --> TS_Base["TextSplitter"]
        TS --> TS_Character["CharacterTextSplitter"]
        TS --> TS_Markdown["MarkdownTextSplitter"]
        TS --> TS_HTML["HTMLHeaderTextSplitter"]
        TS --> TS_JSON["RecursiveJsonSplitter"]
        TS --> TS_Spacy["SpacyTextSplitter"]
        TS --> TS_SentenceTransformers["SentenceTransformersTokenTextSplitter"]
    end

    subgraph "TestingAndConformanceSpace"
        ST["langchain-tests package libs/standard-tests"] --> TestRunner["pytest Conformance Suites"]
        TestRunner --> ChatModelTests["ChatModelTests"]
        TestRunner --> VectorStoreTests["VectorStoreIntegrationTests"]
    end

    subgraph "ModelMetadataSpace"
        MP["langchain-model-profiles package libs/model-profiles"] --> CLI["langchain-profiles CLI entrypoint"]
        CLI --> Profiles["Generated _profiles.py files per provider"]
    end

    %% Bridges from Natural Language Space to Code Entity Space
    NL_Text -->|chunking| TS_Base
    NL_Text -->|tokenizer support| TS_SentenceTransformers

    %% Bridge from Testing Space to Model Metadata Space by provider metadata
    ChatModelTests --> MP
```

Sources:  
- [libs/text-splitters/pyproject.toml:6-22]()  
- [libs/standard-tests/pyproject.toml:6-22]()  
- [libs/model-profiles/pyproject.toml:6-22]()  

---

## 6.1. Text Splitters

The `langchain-text-splitters` package (`libs/text-splitters`) provides modular and extensible text chunking utilities to break down large documents or structured data into manageable pieces [libs/text-splitters/pyproject.toml:7](). The package defines the abstract base class `TextSplitter` which supports configurable chunk size, overlap, and separator handling.

Specialized splitters handle various data formats and tokenization requirements, including character-based splitting, Markdown structural parsing, HTML tag extraction, JSON recursive hierarchy splitting, and NLP-based tokenization via spaCy and Sentence Transformers. The package depends on `langchain-core` [libs/text-splitters/pyproject.toml:28-29]().

For details, see [Text Splitters](#6.1).

Sources:  
- [libs/text-splitters/pyproject.toml:7]()  
- [libs/text-splitters/pyproject.toml:28-29]()  

---

## 6.2. Standard Tests (langchain-tests)

The `langchain-tests` package (`libs/standard-tests`) contains comprehensive conformance and integration test suites for critical LangChain components such as chat models, tools, vector stores, retrievers, and key-value stores [libs/standard-tests/pyproject.toml:7](). It exposes a pytest plugin (`langsmith_ci = "langchain_tests._langsmith_plugin"`) that standardizes test setup, fixture parametrization, and snapshot/VCR-based replay testing [libs/standard-tests/pyproject.toml:51-52]().

These test suites guarantee behavioral consistency and cross-provider compliance across all partner integration packages and core runtime implementations. The package lists `langchain-core`, `pytest`, `syrupy`, `vcrpy`, and `httpx` as key dependencies [libs/standard-tests/pyproject.toml:27-39]().

For details, see [Standard Tests (langchain-tests)](#6.2).

Sources:  
- [libs/standard-tests/pyproject.toml:7]()  
- [libs/standard-tests/pyproject.toml:27-39]()  
- [libs/standard-tests/pyproject.toml:51-52]()  

---

## 6.3. Model Profiles

The `langchain-model-profiles` package (`libs/model-profiles`) maintains structured schema definitions and metadata about various language and chat model providers [libs/model-profiles/pyproject.toml:7](). It provides the `langchain-profiles` CLI script (`langchain_model_profiles.cli:main`) to refresh profile data, summarize model capabilities, and generate provider-specific Python modules (`_profiles.py`) [libs/model-profiles/pyproject.toml:32-33]().

These generated modules ensure that model capability flags, context window limitations, and feature support matrices remain synchronized across the ecosystem. The package depends on `httpx` and `typing-extensions` [libs/model-profiles/pyproject.toml:27-30]().

For details, see [Model Profiles](#6.3).

Sources:  
- [libs/model-profiles/pyproject.toml:7]()  
- [libs/model-profiles/pyproject.toml:27-30]()  
- [libs/model-profiles/pyproject.toml:32-33]()  

---

This overview highlights the architectural role and contents of the shared tooling packages, clarifying their relationships and providing entry points to detailed child documentation pages.

---

# Page: Text Splitters

# Text Splitters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/text-splitters/langchain_text_splitters/__init__.py](libs/text-splitters/langchain_text_splitters/__init__.py)
- [libs/text-splitters/langchain_text_splitters/base.py](libs/text-splitters/langchain_text_splitters/base.py)
- [libs/text-splitters/langchain_text_splitters/character.py](libs/text-splitters/langchain_text_splitters/character.py)
- [libs/text-splitters/langchain_text_splitters/html.py](libs/text-splitters/langchain_text_splitters/html.py)
- [libs/text-splitters/langchain_text_splitters/json.py](libs/text-splitters/langchain_text_splitters/json.py)
- [libs/text-splitters/langchain_text_splitters/jsx.py](libs/text-splitters/langchain_text_splitters/jsx.py)
- [libs/text-splitters/langchain_text_splitters/konlpy.py](libs/text-splitters/langchain_text_splitters/konlpy.py)
- [libs/text-splitters/langchain_text_splitters/markdown.py](libs/text-splitters/langchain_text_splitters/markdown.py)
- [libs/text-splitters/langchain_text_splitters/nltk.py](libs/text-splitters/langchain_text_splitters/nltk.py)
- [libs/text-splitters/langchain_text_splitters/sentence_transformers.py](libs/text-splitters/langchain_text_splitters/sentence_transformers.py)
- [libs/text-splitters/langchain_text_splitters/spacy.py](libs/text-splitters/langchain_text_splitters/spacy.py)
- [libs/text-splitters/tests/integration_tests/test_nlp_text_splitters.py](libs/text-splitters/tests/integration_tests/test_nlp_text_splitters.py)
- [libs/text-splitters/tests/integration_tests/test_text_splitter.py](libs/text-splitters/tests/integration_tests/test_text_splitter.py)
- [libs/text-splitters/tests/unit_tests/conftest.py](libs/text-splitters/tests/unit_tests/conftest.py)
- [libs/text-splitters/tests/unit_tests/test_text_splitters.py](libs/text-splitters/tests/unit_tests/test_text_splitters.py)

</details>



## Purpose and Scope

The `langchain-text-splitters` package in `libs/text-splitters/` provides classes for splitting text and structured content into chunks. This page covers the `TextSplitter` base, character and recursive splitting, Markdown, HTML, JSON and JSX-oriented splitters, and NLP- and tokenizer-backed splitters. [libs/text-splitters/langchain_text_splitters/__init__.py:1-41]()

Sources: `libs/text-splitters/langchain_text_splitters/__init__.py`

---

## 1. Base Architecture and Lazy Import System

### `TextSplitter` Base Class

`TextSplitter` is an abstract `BaseDocumentTransformer` subclass. Subclasses implement `split_text(text)`, which returns strings; the base class provides shared configuration and methods for turning those strings into `Document` objects. [libs/text-splitters/langchain_text_splitters/base.py:18-19]()[libs/text-splitters/langchain_text_splitters/base.py:59-60]()[libs/text-splitters/langchain_text_splitters/base.py:107-116]()

The constructor accepts `chunk_size`, `chunk_overlap`, `length_function`, `keep_separator`, `add_start_index`, and `strip_whitespace`. It rejects non-positive chunk sizes, negative overlap, and overlap larger than the chunk size. [libs/text-splitters/langchain_text_splitters/base.py:62-105]()

`create_documents` calls `split_text` for each input string, copies the corresponding metadata for each chunk, and constructs `Document` instances. When `add_start_index=True`, it searches the source text for each chunk and adds the resulting offset as `metadata["start_index"]`. `split_documents` extracts page content and metadata from existing documents, then delegates to `create_documents`. [libs/text-splitters/langchain_text_splitters/base.py:118-159]()

`_merge_splits` combines smaller pieces using the configured length function and chunk-size limit. `_join_docs` joins pieces with a separator and, by default, strips surrounding whitespace; an empty joined result is returned as `None`. [libs/text-splitters/langchain_text_splitters/base.py:161-190]()

**TextSplitter base architecture and inheritance**

```mermaid
flowchart TD
    BaseDocumentTransformer["BaseDocumentTransformer"]
    TextSplitter["TextSplitter"]
    SplitText["split_text"]
    CreateDocuments["create_documents"]
    SplitDocuments["split_documents"]
    MergeSplits["_merge_splits"]
    JoinDocs["_join_docs"]
    Documents["Document objects"]
    BaseDocumentTransformer --> TextSplitter
    TextSplitter --> SplitText
    TextSplitter --> CreateDocuments
    TextSplitter --> SplitDocuments
    TextSplitter --> MergeSplits
    MergeSplits --> JoinDocs
    CreateDocuments --> Documents
    SplitDocuments --> CreateDocuments
```

Sources: `libs/text-splitters/langchain_text_splitters/base.py:18-19`, `libs/text-splitters/langchain_text_splitters/base.py:59-190`

### Lazy Import System for Heavy Dependencies

The package initializer eagerly imports several lightweight splitters and exposes heavy NLP-backed splitter names through `__all__`. It maps `KonlpyTextSplitter`, `NLTKTextSplitter`, `SentenceTransformersTokenTextSplitter`, and `SpacyTextSplitter` to their modules in `_LAZY_SPLITTERS`. [libs/text-splitters/langchain_text_splitters/__init__.py:14-49]()[libs/text-splitters/langchain_text_splitters/__init__.py:51-88]()

When one of those names is accessed, `__getattr__` imports the mapped module, retrieves the class, caches it in the package globals, and returns it. An unmapped name raises `AttributeError`. [libs/text-splitters/langchain_text_splitters/__init__.py:91-99]()

The unit tests verify that importing the package does not attempt to import listed heavy dependencies, that lazy access resolves optional splitter classes when dependencies are available, and that lightweight character splitters remain accessible from the package namespace. [libs/text-splitters/tests/unit_tests/test_text_splitters.py:57-103]()[libs/text-splitters/tests/unit_tests/test_text_splitters.py:157-181]()

**Lazy import sequence for optional splitters**

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Package as "langchain_text_splitters"
    participant Hook as "__getattr__"
    participant Module as "spacy module"
    Caller->>Package: "Access SpacyTextSplitter"
    Package->>Hook: "Resolve missing package attribute"
    Hook->>Module: "import_module(.spacy)"
    Module-->>Hook: "SpacyTextSplitter class"
    Hook-->>Caller: "Return and cache class"
```

Sources: `libs/text-splitters/langchain_text_splitters/__init__.py:78-100`

---

## 2. Character and Recursive Character Splitters

### `CharacterTextSplitter`

`CharacterTextSplitter` splits text on a configured separator, which defaults to two newline characters. The separator can be treated as a literal or as a regular expression through `is_separator_regex`; the class then passes the split pieces to `_merge_splits`. [libs/text-splitters/langchain_text_splitters/character.py:13-25]()[libs/text-splitters/langchain_text_splitters/character.py:27-61]()

`_split_text_with_regex` handles separator retention. With `keep_separator` enabled, it uses a capturing group in the split pattern and attaches separators to the start or end of adjacent pieces according to the configured mode. Empty split pieces are removed. For a falsey separator, the function splits into individual characters. [libs/text-splitters/langchain_text_splitters/character.py:64-89]()

For regex separators beginning with a zero-width lookaround, `CharacterTextSplitter` avoids reinserting the separator during merging. Otherwise it merges with an empty separator when the separator is being kept, or with the configured separator when it is not. [libs/text-splitters/langchain_text_splitters/character.py:37-61]()

Sources: `libs/text-splitters/langchain_text_splitters/character.py:13-89`

### `RecursiveCharacterTextSplitter`

`RecursiveCharacterTextSplitter` tries a sequence of separators from coarser to finer boundaries. Its defaults are `["\n\n", "\n", " ", ""]`; for each input, `_split_text` selects the first separator found in the text, splits on it, and retains the remaining separators for recursive processing. [libs/text-splitters/langchain_text_splitters/character.py:91-128]()

Pieces shorter than the configured chunk size are accumulated and merged. An oversized piece is recursively split using the remaining separators, if any; when no finer separators remain, that piece is appended directly. [libs/text-splitters/langchain_text_splitters/character.py:131-150]()

`split_text` starts this process with the configured separator list. `from_language` obtains a language-specific separator list and constructs the splitter with regex separators enabled. [libs/text-splitters/langchain_text_splitters/character.py:152-180]()

**Recursive character splitting flow**

```mermaid
flowchart TD
    Input["split_text input"]
    Choose["_split_text selects separator"]
    Split["_split_text_with_regex"]
    SizeCheck["Check piece length"]
    Accumulate["Accumulate acceptable pieces"]
    Merge["_merge_splits"]
    Recurse["Recurse with finer separators"]
    Final["Append piece when no finer separator remains"]
    Output["List of chunks"]
    Input --> Choose
    Choose --> Split
    Split --> SizeCheck
    SizeCheck -->|"Below chunk limit"| Accumulate
    Accumulate --> Merge
    SizeCheck -->|"At or above chunk limit"| Recurse
    Recurse --> Output
    SizeCheck -->|"Oversized and no finer separator"| Final
    Final --> Output
    Merge --> Output
```

Sources: `libs/text-splitters/langchain_text_splitters/character.py:91-163`

---

## 3. Structured and Markup Splitters

### Markdown Splitters

`MarkdownTextSplitter` subclasses `RecursiveCharacterTextSplitter` and initializes it with the separator sequence returned for `Language.MARKDOWN`. [libs/text-splitters/langchain_text_splitters/markdown.py:10-21]()

`MarkdownHeaderTextSplitter` is a separate class and does not derive from `TextSplitter`. It accepts header patterns to track, an option to return individual lines, an option to strip headers, and optional custom header patterns. It sorts configured header markers by descending marker length. [libs/text-splitters/langchain_text_splitters/markdown.py:23-55]()[libs/text-splitters/langchain_text_splitters/__init__.py:1-7]()

Its `split_text` method processes input line by line, tracks a header stack and current metadata, and maintains code-block state while reading lines. `aggregate_lines_to_chunks` combines adjacent lines with matching metadata into `Document` objects; its behavior also accounts for unstripped header lines when metadata becomes more deeply nested. [libs/text-splitters/langchain_text_splitters/markdown.py:88-132]()[libs/text-splitters/langchain_text_splitters/markdown.py:134-175]()

Sources: `libs/text-splitters/langchain_text_splitters/markdown.py:14-175`

### HTML Splitters

`HTMLHeaderTextSplitter` is a standalone class rather than a `TextSplitter` subclass. It accepts header tag/name pairs, sorts them by numeric header level, and stores a mapping and tag list for processing. The `return_each_element` option controls whether each encountered element is represented separately or content under the same header hierarchy is aggregated. [libs/text-splitters/langchain_text_splitters/html.py:90-105]()[libs/text-splitters/langchain_text_splitters/html.py:152-180]()[libs/text-splitters/langchain_text_splitters/__init__.py:1-7]()

`split_text` wraps the input string in a `StringIO` and delegates to `split_text_from_file`. The HTML module defines optional-import helpers for BeautifulSoup and `lxml`; these helpers raise installation guidance when the corresponding dependency cannot be imported. [libs/text-splitters/langchain_text_splitters/html.py:40-57]()[libs/text-splitters/langchain_text_splitters/html.py:182-195]()

Sources: `libs/text-splitters/langchain_text_splitters/html.py:40-195`

### JSON Splitter

`RecursiveJsonSplitter` works on parsed JSON data and uses serialized JSON string length for sizing. Its constructor sets `max_chunk_size` and defaults `min_chunk_size` to the greater of `max_chunk_size - 200` and `50`. [libs/text-splitters/langchain_text_splitters/json.py:12-27]()[libs/text-splitters/langchain_text_splitters/json.py:29-56]()

`_json_split` walks dictionaries while tracking the current key path. It adds a key/value pair to the current chunk when its serialized size fits the remaining maximum; otherwise, it starts a new chunk if the current one has reached the minimum size, then recursively processes the value. Leaf values and empty dictionaries are assigned at their nested path. [libs/text-splitters/langchain_text_splitters/json.py:85-114]()

`split_json` optionally converts lists to dictionaries with stringified numeric keys before splitting. It rejects non-dictionary inputs unless a list is converted, and removes a final empty chunk. `split_text` serializes the resulting dictionaries; the class also provides `create_documents` for producing `Document` objects. [libs/text-splitters/langchain_text_splitters/json.py:69-83]()[libs/text-splitters/langchain_text_splitters/json.py:116-174]()[libs/text-splitters/langchain_text_splitters/json.py:176-185]()

Sources: `libs/text-splitters/langchain_text_splitters/json.py:12-185`

### JSX and Frontend Framework Splitter

`JSFrameworkTextSplitter` extends `RecursiveCharacterTextSplitter` and is intended for React JSX, Vue, and Svelte code. It extracts opening tag names with a regular expression, keeps unique names, and turns them into component-tag separators. [libs/text-splitters/langchain_text_splitters/jsx.py:11-28]()[libs/text-splitters/langchain_text_splitters/jsx.py:64-72]()

For each `split_text` call, it combines configured separators with JavaScript syntax boundaries, extracted component tags, and newline-related separators, then calls the inherited `_split_text`. The effective list is local to the call rather than appended to `self._separators`, preventing repeated calls from growing the stored separator list. [libs/text-splitters/langchain_text_splitters/jsx.py:74-109]()

**Structured inputs mapped to splitter entities**

```mermaid
flowchart TD
    MarkdownInput["Markdown text"]
    HTMLInput["HTML text"]
    JSONInput["Parsed JSON data"]
    JSXInput["JSX Vue or Svelte code"]
    MarkdownClass["MarkdownHeaderTextSplitter"]
    MarkdownRecursive["MarkdownTextSplitter"]
    HTMLClass["HTMLHeaderTextSplitter"]
    JSONClass["RecursiveJsonSplitter"]
    JSXClass["JSFrameworkTextSplitter"]
    RecursiveClass["RecursiveCharacterTextSplitter"]
    Documents["Document output"]
    Chunks["String or dictionary chunks"]
    MarkdownInput --> MarkdownClass
    MarkdownInput --> MarkdownRecursive
    HTMLInput --> HTMLClass
    JSONInput --> JSONClass
    JSXInput --> JSXClass
    JSXClass --> RecursiveClass
    MarkdownClass --> Documents
    HTMLClass --> Documents
    JSONClass --> Chunks
    RecursiveClass --> Chunks
```

Sources: `libs/text-splitters/langchain_text_splitters/markdown.py:14-55`, `libs/text-splitters/langchain_text_splitters/markdown.py:88-175`, `libs/text-splitters/langchain_text_splitters/html.py:90-105`, `libs/text-splitters/langchain_text_splitters/html.py:152-195`, `libs/text-splitters/langchain_text_splitters/json.py:12-27`, `libs/text-splitters/langchain_text_splitters/json.py:85-174`, `libs/text-splitters/langchain_text_splitters/jsx.py:11-109`, `libs/text-splitters/langchain_text_splitters/character.py:91-163`

---

## 4. NLP and Token-Based Splitters

These splitters use external sentence or model tokenization rather than relying solely on character separators. The package initializer defers importing `NLTKTextSplitter`, `SpacyTextSplitter`, and `SentenceTransformersTokenTextSplitter` until their names are accessed. [libs/text-splitters/langchain_text_splitters/__init__.py:78-99]()

### `NLTKTextSplitter`

`NLTKTextSplitter` uses NLTK sentence tokenization. Its default path uses `nltk.tokenize.sent_tokenize`; the optional span-tokenization path obtains Punkt spans and reconstructs each sentence using the text between the previous span and the current span. [libs/text-splitters/langchain_text_splitters/nltk.py:15-25]()[libs/text-splitters/langchain_text_splitters/nltk.py:53-79]()

The constructor raises `ValueError` when span tokenization is requested with a non-empty separator, and raises an installation-guidance `ImportError` if NLTK is unavailable. `split_text` tokenizes first, then merges the resulting sentences with the configured separator. [libs/text-splitters/langchain_text_splitters/nltk.py:38-51]()[libs/text-splitters/langchain_text_splitters/nltk.py:81-85]()

### `SpacyTextSplitter`

`SpacyTextSplitter` configures a spaCy pipeline and obtains sentences from the pipeline’s `.sents` collection. It uses either `s.text` or `s.text_with_ws` depending on `strip_whitespace`, then merges those sentences with its configured separator. [libs/text-splitters/langchain_text_splitters/spacy.py:19-51]()

The pipeline helper imports spaCy on demand. For `pipeline="sentencizer"`, it creates an English pipeline and adds the sentencizer component; otherwise it loads the named pipeline while excluding `ner` and `tagger`, then sets its maximum text length. Import failures raise an installation-guidance `ImportError`. [libs/text-splitters/langchain_text_splitters/spacy.py:54-69]()

### `SentenceTransformersTokenTextSplitter`

`SentenceTransformersTokenTextSplitter` initializes a sentence-transformers model, uses its tokenizer, and configures the permitted tokens per chunk from the model’s `max_seq_length` unless an explicit value is supplied. It raises an error if the model provides no maximum and no explicit chunk token count is supplied, or if the requested count exceeds the model maximum. [libs/text-splitters/langchain_text_splitters/sentence_transformers.py:13-55]()[libs/text-splitters/langchain_text_splitters/sentence_transformers.py:57-83]()

Its `split_text` method creates a `Tokenizer` configured with the token overlap, token limit, tokenizer decode function, and an encoder that strips the model’s start and end token IDs. It then delegates chunking to `split_text_on_tokens`. `count_tokens` returns the length of the encoded token sequence. [libs/text-splitters/langchain_text_splitters/sentence_transformers.py:84-124]()

**Natural-language concepts mapped to code entities**

```mermaid
flowchart LR
    SentenceSegmentation["Sentence segmentation"]
    NLTKSentence["nltk.tokenize.sent_tokenize"]
    NLTKSpan["Punkt span_tokenize"]
    NLTKClass["NLTKTextSplitter"]
    SpacySentence["spaCy sentence boundaries"]
    SpacyPipeline["_make_spacy_pipeline_for_splitting"]
    SpacyClass["SpacyTextSplitter"]
    SentenceSegmentation --> NLTKSentence
    SentenceSegmentation --> NLTKSpan
    NLTKSentence --> NLTKClass
    NLTKSpan --> NLTKClass
    SpacySentence --> SpacyPipeline
    SpacyPipeline --> SpacyClass
```

Sources: `libs/text-splitters/langchain_text_splitters/nltk.py:15-85`, `libs/text-splitters/langchain_text_splitters/spacy.py:19-69`

**Token-budget concepts mapped to code entities**

```mermaid
flowchart LR
    ModelTokenBudget["Model token budget"]
    Model["SentenceTransformer model"]
    Maximum["max_seq_length"]
    Tokenizer["Tokenizer"]
    SplitTokens["split_text_on_tokens"]
    Splitter["SentenceTransformersTokenTextSplitter"]
    Encode["_encode"]
    ModelTokenBudget --> Model
    Model --> Maximum
    Maximum --> Splitter
    Splitter --> Tokenizer
    Splitter --> Encode
    Tokenizer --> SplitTokens
    Encode --> Tokenizer
    SplitTokens --> Splitter
```

Sources: `libs/text-splitters/langchain_text_splitters/sentence_transformers.py:13-83`, `libs/text-splitters/langchain_text_splitters/sentence_transformers.py:84-135`

### Optional Dependency Behavior and Tests

The unit tests check that package import does not attempt to load heavy optional dependencies, and that constructing NLP-backed splitters with a simulated missing dependency raises an `ImportError` containing installation guidance. They also exercise lazy attribute resolution and confirm that the lightweight character splitters remain available. [libs/text-splitters/tests/unit_tests/test_text_splitters.py:57-103]()[libs/text-splitters/tests/unit_tests/test_text_splitters.py:106-180]()

The NLP integration tests cover NLTK and spaCy sentence splitting, spaCy’s `sentencizer` and `en_core_web_sm` pipeline choices, whitespace handling, and the invalid combination of span tokenization with a non-empty separator. [libs/text-splitters/tests/integration_tests/test_nlp_text_splitters.py:33-103]()

Sources: `libs/text-splitters/tests/unit_tests/test_text_splitters.py:57-180`, `libs/text-splitters/tests/integration_tests/test_nlp_text_splitters.py:33-103`

---

## 5. Summary Architecture Diagram

The package initializer exposes the base interface, character splitters, markup and structured-data splitters, code splitters, and optional NLP splitters. `TextSplitter` subclasses share the base document-conversion and merging behavior; the Markdown and HTML header splitters are exceptions and do not derive from `TextSplitter`. [libs/text-splitters/langchain_text_splitters/__init__.py:14-49]()[libs/text-splitters/langchain_text_splitters/__init__.py:1-7]()

**`langchain-text-splitters` component architecture**

```mermaid
flowchart TD
    Package["langchain_text_splitters"]
    Base["TextSplitter"]
    Character["CharacterTextSplitter"]
    Recursive["RecursiveCharacterTextSplitter"]
    MarkdownText["MarkdownTextSplitter"]
    MarkdownHeader["MarkdownHeaderTextSplitter"]
    HTMLHeader["HTMLHeaderTextSplitter"]
    JSON["RecursiveJsonSplitter"]
    JSX["JSFrameworkTextSplitter"]
    NLTK["NLTKTextSplitter"]
    Spacy["SpacyTextSplitter"]
    SentenceTransformer["SentenceTransformersTokenTextSplitter"]
    Tokenizer["Tokenizer"]
    SplitTokens["split_text_on_tokens"]
    Documents["Document conversion"]
    Package --> Base
    Package --> Character
    Package --> Recursive
    Package --> MarkdownText
    Package --> MarkdownHeader
    Package --> HTMLHeader
    Package --> JSON
    Package --> JSX
    Package --> NLTK
    Package --> Spacy
    Package --> SentenceTransformer
    Base --> Documents
    Base --> Character
    Base --> Recursive
    Base --> NLTK
    Base --> Spacy
    Base --> SentenceTransformer
    Recursive --> MarkdownText
    Recursive --> JSX
    SentenceTransformer --> Tokenizer
    Tokenizer --> SplitTokens
```

Sources: `libs/text-splitters/langchain_text_splitters/__init__.py:14-49`, `libs/text-splitters/langchain_text_splitters/base.py:59-190`, `libs/text-splitters/langchain_text_splitters/character.py:13-180`, `libs/text-splitters/langchain_text_splitters/markdown.py:14-55`, `libs/text-splitters/langchain_text_splitters/html.py:90-105`, `libs/text-splitters/langchain_text_splitters/json.py:12-27`, `libs/text-splitters/langchain_text_splitters/jsx.py:11-109`, `libs/text-splitters/langchain_text_splitters/nltk.py:15-85`, `libs/text-splitters/langchain_text_splitters/spacy.py:19-69`, `libs/text-splitters/langchain_text_splitters/sentence_transformers.py:13-135`

---

# Page: Standard Tests (langchain-tests)

# Standard Tests (langchain-tests)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/standard-tests/langchain_tests/__init__.py](libs/standard-tests/langchain_tests/__init__.py)
- [libs/standard-tests/langchain_tests/base.py](libs/standard-tests/langchain_tests/base.py)
- [libs/standard-tests/langchain_tests/conftest.py](libs/standard-tests/langchain_tests/conftest.py)
- [libs/standard-tests/langchain_tests/integration_tests/__init__.py](libs/standard-tests/langchain_tests/integration_tests/__init__.py)
- [libs/standard-tests/langchain_tests/integration_tests/base_store.py](libs/standard-tests/langchain_tests/integration_tests/base_store.py)
- [libs/standard-tests/langchain_tests/integration_tests/cache.py](libs/standard-tests/langchain_tests/integration_tests/cache.py)
- [libs/standard-tests/langchain_tests/integration_tests/chat_models.py](libs/standard-tests/langchain_tests/integration_tests/chat_models.py)
- [libs/standard-tests/langchain_tests/integration_tests/embeddings.py](libs/standard-tests/langchain_tests/integration_tests/embeddings.py)
- [libs/standard-tests/langchain_tests/integration_tests/indexer.py](libs/standard-tests/langchain_tests/integration_tests/indexer.py)
- [libs/standard-tests/langchain_tests/integration_tests/retrievers.py](libs/standard-tests/langchain_tests/integration_tests/retrievers.py)
- [libs/standard-tests/langchain_tests/integration_tests/sandboxes.py](libs/standard-tests/langchain_tests/integration_tests/sandboxes.py)
- [libs/standard-tests/langchain_tests/integration_tests/tools.py](libs/standard-tests/langchain_tests/integration_tests/tools.py)
- [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py](libs/standard-tests/langchain_tests/integration_tests/vectorstores.py)
- [libs/standard-tests/langchain_tests/unit_tests/chat_models.py](libs/standard-tests/langchain_tests/unit_tests/chat_models.py)
- [libs/standard-tests/langchain_tests/unit_tests/embeddings.py](libs/standard-tests/langchain_tests/unit_tests/embeddings.py)
- [libs/standard-tests/langchain_tests/unit_tests/tools.py](libs/standard-tests/langchain_tests/unit_tests/tools.py)
- [libs/standard-tests/langchain_tests/utils/pydantic.py](libs/standard-tests/langchain_tests/utils/pydantic.py)
- [libs/standard-tests/tests/unit_tests/custom_chat_model.py](libs/standard-tests/tests/unit_tests/custom_chat_model.py)
- [libs/standard-tests/tests/unit_tests/test_basic_retriever.py](libs/standard-tests/tests/unit_tests/test_basic_retriever.py)
- [libs/standard-tests/tests/unit_tests/test_basic_tool.py](libs/standard-tests/tests/unit_tests/test_basic_tool.py)
- [libs/standard-tests/tests/unit_tests/test_custom_chat_model.py](libs/standard-tests/tests/unit_tests/test_custom_chat_model.py)
- [libs/standard-tests/tests/unit_tests/test_decorated_tool.py](libs/standard-tests/tests/unit_tests/test_decorated_tool.py)
- [libs/standard-tests/tests/unit_tests/test_embeddings.py](libs/standard-tests/tests/unit_tests/test_embeddings.py)
- [libs/standard-tests/tests/unit_tests/test_in_memory_base_store.py](libs/standard-tests/tests/unit_tests/test_in_memory_base_store.py)

</details>



`langchain-tests` is the reusable conformance-test package located under `libs/standard-tests/langchain_tests/`. Its integration-test package exports standard suites for chat models, embeddings, retrievers, tools, vector stores, caches, stores, and—when `deepagents` is installed—sandboxes. The package also provides unit-test bases for chat models and tools, plus shared enforcement and pytest configuration [libs/standard-tests/langchain_tests/integration_tests/__init__.py:11-60](), [libs/standard-tests/langchain_tests/base.py:4-70](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-48](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-58]().

---

## 1. Overview and Package Scope

The suites are intended to be inherited by implementations and partner-package tests. Each subclass supplies component-specific constructors, parameters, or fixtures; the inherited tests then check common interface expectations [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-57](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-44]().

Sources: [libs/standard-tests/langchain_tests/integration_tests/__init__.py:11-60](), [libs/standard-tests/langchain_tests/base.py:4-70](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-57](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-44]()

---

## 2. Test Suite Architecture and Enforcement (`BaseStandardTests`)

`BaseStandardTests` defines `test_no_overrides_DO_NOT_OVERRIDE`, which checks that a concrete test class retains the standard test methods supplied by its standard-test base class. It finds the standard base by traversing the class hierarchy and raises an error if it finds multiple standard test bases or none [libs/standard-tests/langchain_tests/base.py:4-30]().

The check compares methods whose names begin with `test_`. It fails if a base test is missing from the subclass, or if a standard test was overridden without an `xfail` mark that supplies a reason. It also recognizes `xfail` marks attached to individual parameters in a parametrized test [libs/standard-tests/langchain_tests/base.py:32-70]().

### 2.1. Override and Deletion Prevention

The enforcement method distinguishes two cases:

- **Deleted tests:** `base_tests - running_tests` identifies inherited standard test names missing from the concrete test class [libs/standard-tests/langchain_tests/base.py:32-37]().
- **Overridden tests:** The class compares each standard method object with the corresponding method on the standard base. An override is accepted only if it has a reason-bearing `xfail` mark, including a mark on a parametrized case [libs/standard-tests/langchain_tests/base.py:39-64]().

An `xfail` is therefore the explicit mechanism for documenting an expected incompatibility while retaining visibility of the standard test [libs/standard-tests/langchain_tests/base.py:45-70]().

Sources: [libs/standard-tests/langchain_tests/base.py:4-70]()

### 2.2. Inheritance Hierarchy and Compliance Flow

The component suites inherit from `BaseStandardTests`, directly or through an intermediate base such as `ToolsTests`. Implementations subclass the relevant suite and provide its required properties or fixtures [libs/standard-tests/langchain_tests/base.py:4-5](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-55](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-28]().

Diagram: Standard suite inheritance and enforcement
```mermaid
graph TD
  Base["BaseStandardTests"]
  ChatUnit["ChatModelTests"]
  ToolsBase["ToolsTests"]
  ToolsUnit["ToolsUnitTests"]
  ToolsIntegration["ToolsIntegrationTests"]
  Vector["VectorStoreIntegrationTests"]
  Retriever["RetrieversIntegrationTests"]
  StoreSync["BaseStoreSyncTests"]
  Partner["ImplementationTestClass"]
  Check["test_no_overrides_DO_NOT_OVERRIDE"]
  Deleted{"Standard test deleted"}
  Override{"Override has reasoned xfail"}
  Fail["Assertion failure"]
  Pass["Conformance check passes"]

  Base --> ChatUnit
  Base --> ToolsBase
  ToolsBase --> ToolsUnit
  ToolsBase --> ToolsIntegration
  Base --> Vector
  Base --> Retriever
  Base --> StoreSync
  ChatUnit --> Partner
  ToolsUnit --> Partner
  Vector --> Partner
  Partner --> Check
  Check --> Deleted
  Deleted -->|"Yes"| Fail
  Deleted -->|"No"| Override
  Override -->|"No"| Fail
  Override -->|"Yes"| Pass
```

Sources: [libs/standard-tests/langchain_tests/base.py:4-70](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-48](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-58](), [libs/standard-tests/langchain_tests/integration_tests/tools.py:9-10](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-22](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-14](), [libs/standard-tests/langchain_tests/integration_tests/base_store.py:19-20]()

---

## 3. Core Component Conformance Suites

The test package separates some checks into unit and integration suites. The integration package registers pytest assertion rewriting for its standard-test modules, then imports and exposes the available suite classes [libs/standard-tests/langchain_tests/integration_tests/__init__.py:8-22](), [libs/standard-tests/langchain_tests/integration_tests/__init__.py:28-60]().

### 3.1. Chat Models

`ChatModelTests` is the unit-test base for `BaseChatModel` implementations. A subclass supplies `chat_model_class`; optional `chat_model_params` augment the default parameter set. The `model` fixture combines standard parameters, subclass parameters, and any per-test parametrized initialization values [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78]().

The suite exposes capability properties for tool calling, tool choice, structured output, JSON mode, image/PDF/audio/video input, usage metadata, and selected tool-message content. These properties let a model-specific test class describe supported behavior, with several capabilities defaulting to `False` and usage metadata defaulting to `True` [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:94-211]().

`ChatModelIntegrationTests` extends `ChatModelTests` for integration testing. Its documented subclass contract requires `chat_model_class` and `chat_model_params`. The integration module defines shared test helpers and fixtures for message and tool-call validation, schema variants, callbacks, and audio data retrieval [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:51-80](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:82-191](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:194-208]().

The example `ChatParrotLink` implements the core model hooks: `_generate` returns a `ChatResult` containing a `ChatGeneration` and an `AIMessage`; `_stream` yields `ChatGenerationChunk` instances containing `AIMessageChunk` values and can report new tokens through the run manager [libs/standard-tests/tests/unit_tests/custom_chat_model.py:18-40](), [libs/standard-tests/tests/unit_tests/custom_chat_model.py:52-102](), [libs/standard-tests/tests/unit_tests/custom_chat_model.py:104-168]().

Sources: [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:94-211](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:51-80](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:82-191](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:194-208](), [libs/standard-tests/tests/unit_tests/custom_chat_model.py:18-40](), [libs/standard-tests/tests/unit_tests/custom_chat_model.py:52-168]()

### 3.2. Tools

`ToolsTests` defines the shared tool-test contract. A subclass provides `tool_constructor`, optional `tool_constructor_params`, and `tool_invoke_params_example`. The `tool` fixture accepts either a `BaseTool` instance or a tool class; if given an instance, constructor parameters must be empty [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55]().

`ToolsUnitTests` checks construction, optional environment-variable initialization, the presence of a tool name and input schema, and whether the example invocation arguments validate against that schema. Environment-variable tests can compare expected instance attributes, including values wrapped in `SecretStr` [libs/standard-tests/langchain_tests/unit_tests/tools.py:58-128]().

`ToolsIntegrationTests` checks both synchronous and asynchronous invocation. For `ToolCall` inputs, it verifies that the result has valid `ToolMessage` content and, for `content_and_artifact` tools, a non-`None` artifact. It also checks invocation with the example arguments without a `ToolCall` [libs/standard-tests/langchain_tests/integration_tests/tools.py:9-94]().

The package’s own example tests show a `ParrotMultiplyTool` tested through both `ToolsUnitTests` and `ToolsIntegrationTests`, and a second integration example using the `content_and_artifact` response format [libs/standard-tests/tests/unit_tests/test_basic_tool.py:10-30](), [libs/standard-tests/tests/unit_tests/test_basic_tool.py:33-105]().

Sources: [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-128](), [libs/standard-tests/langchain_tests/integration_tests/tools.py:9-94](), [libs/standard-tests/tests/unit_tests/test_basic_tool.py:10-105]()

### 3.3. Vector Stores

`VectorStoreIntegrationTests` requires a `vectorstore` fixture that returns an empty `VectorStore` for each test. Its documented fixture pattern is to instantiate the store before yielding it and perform cleanup after the test. Synchronous and asynchronous tests are enabled by default and can be disabled with `has_sync` or `has_async`; `has_get_by_ids` is also exposed as a capability property [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-28](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:55-58](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:81-121]().

`get_embeddings()` supplies a `DeterministicFakeEmbedding` with size `6`, so standard tests use deterministic, small embeddings rather than a provider-specific embedding service [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:12-15](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:123-136]().

The shown tests check that a fresh store returns no results, that added documents can be retrieved by similarity search, and that insertion does not mutate the caller’s original `Document` objects [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:138-184]().

Sources: [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:12-15](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-28](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:55-58](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:81-136](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:138-184]()

### 3.4. Retrievers

`RetrieversIntegrationTests` requires a `retriever_constructor` and a `retriever_query_example`. Subclasses can supply constructor parameters and override `num_results_arg_name`, which defaults to `k`. The `retriever` fixture constructs the retriever from those inputs [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-44]().

The suite checks that the configured result-count parameter works both at construction time and as an `invoke` keyword argument, using counts of one and three. These tests also assert that results are `Document` instances. Separate sync and async checks verify that `invoke` and `ainvoke` return lists of documents [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:46-100](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:102-182]().

Sources: [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-44](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:46-100](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:102-182]()

### 3.5. Key-Value Stores

`BaseStoreSyncTests` and `BaseStoreAsyncTests` are generic suites for `BaseStore` implementations. Both require an empty `kv_store` fixture and a fixture providing three example values. The synchronous suite checks reads from an empty store, setting and retrieving values, deletion, idempotent writes, repeated-key reads, overwriting, and key iteration with prefixes [libs/standard-tests/langchain_tests/integration_tests/base_store.py:16-42](), [libs/standard-tests/langchain_tests/integration_tests/base_store.py:43-162]().

The async suite is also exported from the integration-test package. Its fixture contract includes an asynchronous `kv_store` fixture and the same three-value fixture [libs/standard-tests/langchain_tests/integration_tests/base_store.py:165-193](), [libs/standard-tests/langchain_tests/integration_tests/__init__.py:28-31]().

Sources: [libs/standard-tests/langchain_tests/integration_tests/base_store.py:16-42](), [libs/standard-tests/langchain_tests/integration_tests/base_store.py:43-162](), [libs/standard-tests/langchain_tests/integration_tests/base_store.py:165-193](), [libs/standard-tests/langchain_tests/integration_tests/__init__.py:28-31]()

---

## 4. Pytest Plugin, VCR Cassettes and Serialization

The package-level `conftest.py` provides VCR fixtures and custom cassette serialization and persistence. Its `vcr_config` fixture returns the shared configuration from `base_vcr_config()` [libs/standard-tests/langchain_tests/conftest.py:130-155]().

### 4.1. Custom Cassette Serialization and Compression

`_coerce_bytesio` recursively traverses dictionaries, lists, and tuples, replacing each `io.BytesIO` object with its underlying bytes. `CustomSerializer.serialize` normalizes cassette request records, applies that conversion to the cassette data, safely dumps YAML, and compresses the encoded output with gzip. `deserialize` reverses the compression and YAML steps and reconstructs requests as VCR `Request` objects [libs/standard-tests/langchain_tests/conftest.py:21-44](), [libs/standard-tests/langchain_tests/conftest.py:47-83]().

`CustomPersister` reads and writes cassette files using the serializer. It raises `CassetteNotFoundError` when a requested cassette path does not exist and creates the parent directory before saving a cassette [libs/standard-tests/langchain_tests/conftest.py:85-118]().

Diagram: Cassette serialization and persistence flow
```mermaid
flowchart TD
  VCR["VCRCassetteDict"]
  Persist["CustomPersister"]
  Serialize["CustomSerializerSerialize"]
  Coerce["_coerce_bytesio"]
  SafeDump["yamlSafeDump"]
  Compress["gzipCompress"]
  File["CassetteFile"]
  Decompress["gzipDecompress"]
  SafeLoad["yamlSafeLoad"]
  Request["RequestReconstruction"]
  Deserialize["CustomSerializerDeserialize"]

  VCR --> Persist
  Persist --> Serialize
  Serialize --> Coerce
  Coerce --> SafeDump
  SafeDump --> Compress
  Compress --> File
  File --> Persist
  File --> Decompress
  Decompress --> SafeLoad
  SafeLoad --> Request
  Request --> Deserialize
```

Sources: [libs/standard-tests/langchain_tests/conftest.py:21-44](), [libs/standard-tests/langchain_tests/conftest.py:47-83](), [libs/standard-tests/langchain_tests/conftest.py:85-118]()

### 4.2. VCR Configuration

`base_vcr_config()` sets `record_mode` to `once`, filters `authorization`, `x-api-key`, and `api-key` headers, matches requests on method, URI, and body, allows playback repeats, decodes compressed responses, and uses `tests/cassettes` as the cassette library directory. It also applies a `.yaml` cassette suffix [libs/standard-tests/langchain_tests/conftest.py:120-143]().

The session-scoped `vcr_config` fixture returns this configuration. A compatibility fixture named `_base_vcr_config` is marked deprecated in favor of `base_vcr_config` [libs/standard-tests/langchain_tests/conftest.py:146-155]().

Sources: [libs/standard-tests/langchain_tests/conftest.py:120-155]()

---

## 5. Suite Exports and Coverage Map

The integration-test package registers assertion rewriting for `base_store`, `cache`, `chat_models`, `vectorstores`, `embeddings`, `tools`, and `retrievers`. If `deepagents` is available, it also registers rewriting for sandboxes. The package imports and exports the corresponding standard-suite classes [libs/standard-tests/langchain_tests/integration_tests/__init__.py:8-26](), [libs/standard-tests/langchain_tests/integration_tests/__init__.py:28-60]().

| Area | Standard suite or helper | Contract visible in the provided sources |
|---|---|---|
| Chat models | `ChatModelTests`, `ChatModelIntegrationTests` | Model class and initialization parameters; capability properties; integration-test base. [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:194-208]() |
| Tools | `ToolsUnitTests`, `ToolsIntegrationTests` | Constructor and input examples; schema checks; sync and async invocation. [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-128](), [libs/standard-tests/langchain_tests/integration_tests/tools.py:9-94]() |
| Vector stores | `VectorStoreIntegrationTests` | Empty fixture, deterministic embeddings, document insertion and similarity-search checks. [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-28](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:123-184]() |
| Retrievers | `RetrieversIntegrationTests` | Constructor and query examples; result count; sync and async document results. [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-44](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:46-182]() |
| Stores | `BaseStoreSyncTests`, `BaseStoreAsyncTests` | Generic key-value store fixture contracts; synchronous API checks shown. [libs/standard-tests/langchain_tests/integration_tests/base_store.py:19-42](), [libs/standard-tests/langchain_tests/integration_tests/base_store.py:43-193]() |
| Other integration suites | Cache, embeddings, sandboxes | Suite names are registered or conditionally imported by the integration package. [libs/standard-tests/langchain_tests/integration_tests/__init__.py:11-26](), [libs/standard-tests/langchain_tests/integration_tests/__init__.py:32-45]() |

Sources: [libs/standard-tests/langchain_tests/integration_tests/__init__.py:8-60](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:194-208](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-128](), [libs/standard-tests/langchain_tests/integration_tests/tools.py:9-94](), [libs/standard-tests/langchain_tests/integration_tests/vectorstores.py:21-184](), [libs/standard-tests/langchain_tests/integration_tests/retrievers.py:13-182](), [libs/standard-tests/langchain_tests/integration_tests/base_store.py:19-193]()

---

## 6. Natural Language Concepts to Code Entities

Diagram 1: Chat model conformance suite
```mermaid
flowchart TD
  Natural["NaturalLanguageSpaceChatModelConformance"]
  BaseChatModel["BaseChatModel"]
  ChatModelTests["langchain_tests.unit_tests.chat_models.ChatModelTests"]
  ChatModelIntegrationTests["langchain_tests.integration_tests.chat_models.ChatModelIntegrationTests"]
  ModelFixture["ChatModelTests.model"]
  Capabilities["has_tool_calling and supports_image_inputs"]
  Parrot["ChatParrotLink"]
  Generate["_generate"]
  Stream["_stream"]

  Natural --> BaseChatModel
  BaseChatModel --> ChatModelTests
  BaseChatModel --> ChatModelIntegrationTests
  ChatModelTests --> ModelFixture
  ChatModelTests --> Capabilities
  ChatModelIntegrationTests --> Parrot
  Parrot --> Generate
  Parrot --> Stream
```

Sources: [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:94-177](), [libs/standard-tests/langchain_tests/integration_tests/chat_models.py:194-208](), [libs/standard-tests/tests/unit_tests/custom_chat_model.py:18-40](), [libs/standard-tests/tests/unit_tests/custom_chat_model.py:52-168]()

Diagram 2: Tool conformance suite
```mermaid
flowchart TD
  Natural["NaturalLanguageSpaceToolConformance"]
  BaseTool["BaseTool"]
  ToolsTests["langchain_tests.unit_tests.tools.ToolsTests"]
  ToolsUnitTests["langchain_tests.unit_tests.tools.ToolsUnitTests"]
  ToolsIntegrationTests["langchain_tests.integration_tests.tools.ToolsIntegrationTests"]
  Constructor["tool_constructor"]
  ExampleArgs["tool_invoke_params_example"]
  ToolCall["ToolCall"]
  ToolMessage["ToolMessage content"]
  ParrotTests["TestParrotMultiplyToolIntegration"]

  Natural --> BaseTool
  BaseTool --> ToolsTests
  ToolsTests --> Constructor
  ToolsTests --> ExampleArgs
  ToolsTests --> ToolsUnitTests
  ToolsTests --> ToolsIntegrationTests
  ToolsIntegrationTests --> ToolCall
  ToolCall --> ToolMessage
  ToolsIntegrationTests --> ParrotTests
```

Sources: [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:58-128](), [libs/standard-tests/langchain_tests/integration_tests/tools.py:9-70](), [libs/standard-tests/tests/unit_tests/test_basic_tool.py:58-80]()

---

## 7. Summary

`langchain-tests` provides reusable test bases for checking common component contracts. Subclasses supply implementation-specific setup, while `BaseStandardTests` guards against accidentally deleting or silently overriding inherited standard tests [libs/standard-tests/langchain_tests/base.py:4-70](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55]().

The integration-test package exposes component suites and configures assertion rewriting; its pytest configuration also supplies VCR cassette recording, serialization, persistence, and request filtering [libs/standard-tests/langchain_tests/integration_tests/__init__.py:8-60](), [libs/standard-tests/langchain_tests/conftest.py:21-155]().

Sources: [libs/standard-tests/langchain_tests/base.py:4-70](), [libs/standard-tests/langchain_tests/unit_tests/chat_models.py:43-78](), [libs/standard-tests/langchain_tests/unit_tests/tools.py:17-55](), [libs/standard-tests/langchain_tests/integration_tests/__init__.py:8-60](), [libs/standard-tests/langchain_tests/conftest.py:21-155]()

---

# Page: Model Profiles

# Model Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/language_models/model_profile.py](libs/core/langchain_core/language_models/model_profile.py)
- [libs/model-profiles/langchain_model_profiles/cli.py](libs/model-profiles/langchain_model_profiles/cli.py)
- [libs/model-profiles/tests/unit_tests/test_cli.py](libs/model-profiles/tests/unit_tests/test_cli.py)
- [libs/partners/anthropic/langchain_anthropic/data/_profiles.py](libs/partners/anthropic/langchain_anthropic/data/_profiles.py)
- [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml](libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml)
- [libs/partners/anthropic/tests/unit_tests/test_sonnet55.py](libs/partners/anthropic/tests/unit_tests/test_sonnet55.py)
- [libs/partners/deepseek/langchain_deepseek/data/_profiles.py](libs/partners/deepseek/langchain_deepseek/data/_profiles.py)
- [libs/partners/fireworks/langchain_fireworks/data/_profiles.py](libs/partners/fireworks/langchain_fireworks/data/_profiles.py)
- [libs/partners/groq/langchain_groq/data/_profiles.py](libs/partners/groq/langchain_groq/data/_profiles.py)
- [libs/partners/huggingface/langchain_huggingface/data/_profiles.py](libs/partners/huggingface/langchain_huggingface/data/_profiles.py)
- [libs/partners/mistralai/langchain_mistralai/data/_profiles.py](libs/partners/mistralai/langchain_mistralai/data/_profiles.py)
- [libs/partners/openai/langchain_openai/chat_models/codex.py](libs/partners/openai/langchain_openai/chat_models/codex.py)
- [libs/partners/openai/langchain_openai/data/_profiles.py](libs/partners/openai/langchain_openai/data/_profiles.py)
- [libs/partners/openai/langchain_openai/data/profile_augmentations.toml](libs/partners/openai/langchain_openai/data/profile_augmentations.toml)
- [libs/partners/openai/tests/unit_tests/chat_models/test_codex.py](libs/partners/openai/tests/unit_tests/chat_models/test_codex.py)
- [libs/partners/openrouter/langchain_openrouter/data/_profiles.py](libs/partners/openrouter/langchain_openrouter/data/_profiles.py)
- [libs/partners/perplexity/langchain_perplexity/data/_profiles.py](libs/partners/perplexity/langchain_perplexity/data/_profiles.py)
- [libs/partners/xai/langchain_xai/data/_profiles.py](libs/partners/xai/langchain_xai/data/_profiles.py)

</details>



### Purpose and Scope

Model Profiles provide provider- and model-specific metadata in a common profile shape. This page covers the schema check performed by the profiles CLI, the visible CLI data-conversion and augmentation functions, provider augmentation TOMLs, and generated provider `_profiles.py` data. The CLI identifies `models.dev` as its upstream source, and generated profile modules identify the same source in their headers. [libs/model-profiles/langchain_model_profiles/cli.py:1-12]() [libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-18]()

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:1-12`; `libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-18`

---

### ModelProfile Schema and Core Abstraction

The CLI’s `_warn_undeclared_profile_keys` function imports `ModelProfile` from `langchain_core.language_models.model_profile` and uses `get_type_hints` to obtain its declared keys. It compares those keys with the keys present in the generated profile dictionaries, warning when a profile contains undeclared keys. If `langchain-core` cannot be imported, or the type hints cannot be resolved, the check is skipped. [libs/model-profiles/langchain_model_profiles/cli.py:160-189]()

The generated profiles show examples of the metadata represented: names and dates, token limits, input and output modalities, open-weight status, tool and structured-output support, and provider- or model-specific capabilities. The exact schema definition resides in `libs/core/langchain_core/language_models/model_profile.py`. [libs/partners/openai/langchain_openai/data/_profiles.py:18-45]() [libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-56]() [libs/model-profiles/langchain_model_profiles/cli.py:160-189]()

| Profile information | Example keys visible in generated data |
|---|---|
| Model metadata | `name`, `status`, `release_date`, `last_updated`, `open_weights` |
| Limits | `max_input_tokens`, `max_output_tokens` |
| Modalities | `text_inputs`, `image_inputs`, `pdf_inputs`, `text_outputs`, `audio_outputs` |
| Capabilities | `reasoning_output`, `tool_calling`, `structured_output`, `temperature`, `tool_call_streaming` |
| Provider/model extensions | `image_url_inputs`, `pdf_tool_message`, `reasoning_effort_levels`, `reasoning_effort_default` |

These are examples of keys in the generated profile dictionaries, not an exhaustive declaration of `ModelProfile`. [libs/partners/openai/langchain_openai/data/_profiles.py:18-45]() [libs/partners/anthropic/langchain_anthropic/data/_profiles.py:18-54]() [libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-56]()

**Diagram: Natural-language profile concepts mapped to code entities**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Capabilities[""Model capabilities""]
        NL_Limits[""Token limits and modalities""]
        NL_Overrides[""Provider and model overrides""]
    end
    subgraph "CodeEntitySpace"
        CLI_Check[""_warn_undeclared_profile_keys""]
        Schema[""langchain_core.language_models.model_profile.ModelProfile""]
        Profiles[""_PROFILES in data/_profiles.py""]
    end
    NL_Capabilities --> Profiles
    NL_Limits --> Profiles
    NL_Overrides --> Profiles
    Profiles --> CLI_Check
    CLI_Check --> Schema
```

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:160-189`; `libs/partners/openrouter/langchain_openrouter/data/_profiles.py:16-20`

---

### The `langchain-profiles` CLI and Management Package

The CLI module describes itself as tooling for refreshing model profile data from `models.dev`. In `cli.py`, the implementation includes data-directory validation, TOML augmentation loading, conversion of upstream model records into profile dictionaries, override merging, and schema-key warnings. [libs/model-profiles/langchain_model_profiles/cli.py:1-12]() [libs/model-profiles/langchain_model_profiles/cli.py:25-60]() [libs/model-profiles/langchain_model_profiles/cli.py:63-104]() [libs/model-profiles/langchain_model_profiles/cli.py:107-189]()

#### Visible CLI Functions

| Function | Responsibility visible in the implementation |
|---|---|
| `_validate_data_dir` | Resolves the supplied path and asks for confirmation before writing outside the current working directory. [libs/model-profiles/langchain_model_profiles/cli.py:25-60]() |
| `_load_augmentations` | Reads `profile_augmentations.toml`, returns provider-level and model-level overrides, and exits with an error for read or TOML syntax failures. [libs/model-profiles/langchain_model_profiles/cli.py:63-104]() |
| `_model_data_to_profile` | Maps upstream fields into profile keys, including token limits, modalities, and capability flags; removes values that are `None`. [libs/model-profiles/langchain_model_profiles/cli.py:107-144]() |
| `_apply_overrides` | Copies the base profile and applies non-`None` values from supplied override dictionaries in order. [libs/model-profiles/langchain_model_profiles/cli.py:146-157]() |
| `_warn_undeclared_profile_keys` | Compares profile keys with `ModelProfile` type-hint keys and warns if extra keys are present. [libs/model-profiles/langchain_model_profiles/cli.py:160-189]() |

`_model_data_to_profile` reads nested upstream `limit` and `modalities` fields. It derives boolean modality flags by checking membership in the upstream input and output modality lists, and maps upstream capability fields such as `tool_call`, `structured_output`, and `temperature` to profile keys. [libs/model-profiles/langchain_model_profiles/cli.py:107-144]()

`_apply_overrides` processes the provided dictionaries sequentially. For each override, it sets a profile key only when the override value is not `None`; consequently, later non-`None` values replace earlier values for the same key. [libs/model-profiles/langchain_model_profiles/cli.py:146-157]()

**Diagram: Profile transformation functions and code entities**

```mermaid
flowchart LR
    Raw[""models.dev model_data""]
    Convert[""_model_data_to_profile""]
    AugFile[""profile_augmentations.toml""]
    Load[""_load_augmentations""]
    Merge[""_apply_overrides""]
    Check[""_warn_undeclared_profile_keys""]
    Schema[""ModelProfile""]
    Output[""_PROFILES in provider data/_profiles.py""]
    Raw --> Convert
    Convert --> Merge
    AugFile --> Load
    Load --> Merge
    Merge --> Check
    Check --> Schema
    Merge --> Output
```

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:1-12`; `libs/model-profiles/langchain_model_profiles/cli.py:25-60`; `libs/model-profiles/langchain_model_profiles/cli.py:63-104`; `libs/model-profiles/langchain_model_profiles/cli.py:107-189`; `libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-18`

---

### Provider Augmentation TOMLs and Merge Strategy

Provider augmentation files use TOML with a top-level `provider` value and an `[overrides]` table. The CLI reads the `overrides` table and separates scalar entries into provider-level augmentations from nested tables into model-specific augmentations. If the file does not exist, `_load_augmentations` returns two empty dictionaries. [libs/model-profiles/langchain_model_profiles/cli.py:63-104]()

For example, the Anthropic file sets defaults such as `image_url_inputs`, `pdf_inputs`, and `tool_call_streaming` at provider scope, then supplies model-specific changes under tables such as `[overrides."claude-sonnet-4-6"]`. [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:1-20]()

The OpenAI augmentation file likewise defines provider-level defaults and model-specific changes. For example, the provider defaults include image/PDF-related flags and tool-call settings, while individual GPT model tables set token limits and reasoning effort options. [libs/partners/openai/langchain_openai/data/profile_augmentations.toml:1-20]() [libs/partners/openai/langchain_openai/data/profile_augmentations.toml:23-50]()

| TOML shape | CLI interpretation |
|---|---|
| Scalar value under `[overrides]` | Provider-level augmentation. [libs/model-profiles/langchain_model_profiles/cli.py:94-104]() |
| Nested table under `[overrides]` | Model-specific augmentation, keyed by the table name. [libs/model-profiles/langchain_model_profiles/cli.py:94-104]() |
| Missing `profile_augmentations.toml` | Empty provider and model augmentation dictionaries. [libs/model-profiles/langchain_model_profiles/cli.py:74-76]() |
| Non-`None` override value | Replaces the matching value in the merged profile. [libs/model-profiles/langchain_model_profiles/cli.py:146-157]() |

Anthropic’s TOML also demonstrates model-specific reasoning effort lists and defaults, as well as entries for `claude-mythos-5` and `claude-mythos-5-1`, which the file comments identify as not present in `models.dev`. [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:17-20]() [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:95-102]()

**Diagram: TOML override structure to CLI dictionaries**

```mermaid
flowchart TD
    TOML[""profile_augmentations.toml""]
    Overrides[""overrides""]
    Provider[""provider_augmentations""]
    Models[""model_augmentations""]
    Apply[""_apply_overrides""]
    ProviderProfile[""provider model profile""]
    TOML --> Overrides
    Overrides -->|scalar entries| Provider
    Overrides -->|nested tables| Models
    Provider --> Apply
    Models --> Apply
    Apply --> ProviderProfile
```

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:63-104`; `libs/model-profiles/langchain_model_profiles/cli.py:146-157`; `libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:1-20`; `libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:95-102`; `libs/partners/openai/langchain_openai/data/profile_augmentations.toml:1-50`

---

### Generated Provider Profiles (`_profiles.py`) and Data Pipeline Architecture

The partner `_profiles.py` files identify themselves as auto-generated by the `langchain-profiles` CLI, instruct not to edit them manually, and describe their data as derived from `models.dev`. The files define `_PROFILES` as a dictionary keyed by model identifiers, with each value holding that model’s profile fields. [libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-18]() [libs/partners/openai/langchain_openai/data/_profiles.py:1-20]()

Provider-specific files contain different model identifiers and profile fields. For example, OpenAI’s generated mapping includes model IDs such as `gpt-4.1`, while Fireworks’ includes account-qualified identifiers such as `accounts/fireworks/models/deepseek-v4p1-flash`; the latter also shows profile values including `pdf_inputs` and `reasoning_effort_levels`. [libs/partners/openai/langchain_openai/data/_profiles.py:18-45]() [libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-56]()

**Diagram: Natural-language provider profile data mapped to generated code entities**

```mermaid
graph LR
    NL_Provider[""ProviderModelCatalog""]
    NL_Model[""ModelIdentifierAndCapabilityMetadata""]
    CLI[""langchain-profiles CLI""]
    TOML[""profile_augmentations.toml""]
    Generated[""providerDataProfilesPy""]
    Mapping[""_PROFILES""]
    NL_Provider --> CLI
    NL_Model --> CLI
    TOML --> CLI
    CLI --> Generated
    Generated --> Mapping
    Mapping -->|key: model identifier| Profile[""per-model profile dictionary""]
```

Sources: `libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-25`; `libs/partners/openai/langchain_openai/data/_profiles.py:1-20`; `libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-56`; `libs/model-profiles/langchain_model_profiles/cli.py:1-12`; `libs/model-profiles/langchain_model_profiles/cli.py:63-157`

---

### Bridging Natural Language Model Concepts to Code Entities

The key mapping is between a model identifier, its profile dictionary, and the CLI’s canonicalization and validation functions. `_model_data_to_profile` maps upstream model data into named profile fields, while generated provider files store profiles in `_PROFILES` under model identifiers. `_warn_undeclared_profile_keys` checks that the keys present correspond to fields declared by `ModelProfile`. [libs/model-profiles/langchain_model_profiles/cli.py:107-144]() [libs/model-profiles/langchain_model_profiles/cli.py:160-189]() [libs/partners/openai/langchain_openai/data/_profiles.py:18-27]()

**Diagram: Model capability concepts to concrete symbols**

```mermaid
graph TD
    NL_Name[""ModelNameOrProviderModelID""]
    NL_Limits[""ContextAndOutputLimits""]
    NL_Modalities[""InputAndOutputModalities""]
    NL_Features[""ToolReasoningAndStructuredOutputCapabilities""]
    Raw[""model_data""]
    Convert[""_model_data_to_profile""]
    Profile[""profile dictionary""]
    Keyed[""_PROFILES[model_id]""]
    Check[""_warn_undeclared_profile_keys""]
    Schema[""ModelProfile""]
    NL_Name --> Raw
    NL_Limits --> Raw
    NL_Modalities --> Raw
    NL_Features --> Raw
    Raw --> Convert
    Convert --> Profile
    Profile --> Keyed
    Profile --> Check
    Check --> Schema
```

#### Summary of Key Code Entities

| Concept | Code entity | Role evidenced by source files |
|---|---|---|
| Shared profile field contract | `ModelProfile` | Imported by `_warn_undeclared_profile_keys`, which inspects its type hints. [libs/model-profiles/langchain_model_profiles/cli.py:160-189]() |
| Upstream-to-profile mapping | `_model_data_to_profile` | Converts upstream-shaped records to profile fields and drops `None` values. [libs/model-profiles/langchain_model_profiles/cli.py:107-144]() |
| TOML augmentation parsing | `_load_augmentations` | Splits provider-level and model-specific overrides. [libs/model-profiles/langchain_model_profiles/cli.py:63-104]() |
| Override precedence | `_apply_overrides` | Applies non-`None` override values in argument order. [libs/model-profiles/langchain_model_profiles/cli.py:146-157]() |
| Generated provider data | `_PROFILES` | Maps model identifiers to profile dictionaries in provider `data/_profiles.py` files. [libs/partners/openai/langchain_openai/data/_profiles.py:18-27]() [libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-39]() |

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:63-189`; `libs/partners/openai/langchain_openai/data/_profiles.py:18-27`; `libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-39`

---

### Summary

The implementation consists of three main parts: a shared `ModelProfile` field contract checked by the CLI, CLI functions that convert upstream model data and merge TOML overrides, and generated provider `_profiles.py` modules containing model-keyed dictionaries. Provider TOMLs express both common provider defaults and model-specific additions or corrections. [libs/model-profiles/langchain_model_profiles/cli.py:63-189]() [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:1-20]() [libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-25]()

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:63-189`; `libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:1-20`; `libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-25`

---

### References

- `libs/model-profiles/langchain_model_profiles/cli.py` — visible CLI helper functions, conversion, merging, and schema-key checking. [libs/model-profiles/langchain_model_profiles/cli.py:1-189]()
- `libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml` — provider and model-specific TOML examples. [libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:1-102]()
- `libs/partners/openai/langchain_openai/data/profile_augmentations.toml` — OpenAI provider defaults and model-specific overrides. [libs/partners/openai/langchain_openai/data/profile_augmentations.toml:1-50]()
- `libs/partners/openrouter/langchain_openrouter/data/_profiles.py` — generated-file header and `_PROFILES` mapping example. [libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-25]()
- `libs/partners/openai/langchain_openai/data/_profiles.py` — generated OpenAI profile mapping example. [libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()
- `libs/partners/fireworks/langchain_fireworks/data/_profiles.py` — generated Fireworks profile fields and model identifiers. [libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-56]()

Sources: `libs/model-profiles/langchain_model_profiles/cli.py:1-189`; `libs/partners/anthropic/langchain_anthropic/data/profile_augmentations.toml:1-102`; `libs/partners/openai/langchain_openai/data/profile_augmentations.toml:1-50`; `libs/partners/openrouter/langchain_openrouter/data/_profiles.py:1-25`; `libs/partners/openai/langchain_openai/data/_profiles.py:1-45`; `libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-56`

---

# Page: CI/CD and Repository Automation

# CI/CD and Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_diff.py](.github/scripts/check_diff.py)
- [.github/workflows/_compile_integration_test.yml](.github/workflows/_compile_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_release.yml](.github/workflows/_release.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_pydantic.yml](.github/workflows/_test_pydantic.yml)
- [.github/workflows/check_diffs.yml](.github/workflows/check_diffs.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/integration_tests.yml](.github/workflows/integration_tests.yml)

</details>



## Purpose and scope

This page maps the repository’s CI, release, and maintenance automation to its main workflow and script entry points. It is a high-level guide; detailed behavior belongs on the child pages below. The primary CI workflow selects work based on changed files, while reusable workflows handle checks and a separate workflow manages package releases. [.github/workflows/check_diffs.yml:1-12](), [.github/workflows/_release.yml:1-5]()

- [CI Pipelines and Diff-Based Test Selection](#7.1)
- [Release Process](#7.2)
- [Issue/PR Automation and Templates](#7.3)

Sources: [.github/workflows/check_diffs.yml:1-12](), [.github/workflows/_release.yml:1-5]()

## CI workflow map

The main CI workflow, `check_diffs.yml`, runs for pushes to `master`, pull requests, and merge groups. It gathers changed files, invokes `check_diff.py`, and uses the resulting matrices to conditionally call reusable lint, unit-test, Pydantic compatibility, integration-test compilation, and VCR-test workflows. [.github/workflows/check_diffs.yml:1-20](), [.github/workflows/check_diffs.yml:40-74](), [.github/workflows/check_diffs.yml:75-145]()

The diff script maps changes to package directories and accounts for dependent packages. Separate workflows cover performance benchmarking and scheduled or manually triggered integration tests. For implementation details, see [CI Pipelines and Diff-Based Test Selection](#7.1). [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127](), [.github/workflows/codspeed.yml:1-14](), [.github/workflows/integration_tests.yml:1-10]()

Sources: [.github/workflows/check_diffs.yml:1-20](), [.github/workflows/check_diffs.yml:40-145](), [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127](), [.github/workflows/codspeed.yml:1-14](), [.github/workflows/integration_tests.yml:1-10]()

### CI workflow and code entities

```mermaid
graph TD
    PR["Pull request, push, or merge group"] --> Check[".github/workflows/check_diffs.yml"]
    Check --> Changed["Changed-file detection"]
    Changed --> Script[".github/scripts/check_diff.py"]
    Script --> Matrix["Dynamic job matrices"]
    Matrix --> Lint[".github/workflows/_lint.yml"]
    Matrix --> Tests[".github/workflows/_test.yml"]
    Matrix --> Pydantic[".github/workflows/_test_pydantic.yml"]
    Matrix --> Compile[".github/workflows/_compile_integration_test.yml"]
    Matrix --> VCR[".github/workflows/_test_vcr.yml"]
```

Sources: [.github/workflows/check_diffs.yml:40-74](), [.github/workflows/check_diffs.yml:75-145](), [.github/scripts/check_diff.py:1-13]()

## Release workflow

The reusable workflow `.github/workflows/_release.yml` is described as building and publishing LangChain packages to PyPI. It supports manual dispatch and workflow calls, accepts a package working directory and release-version input, and includes options for prereleases and non-master releases. For its stages and safeguards, see [Release Process](#7.2). [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:22-52](), [.github/workflows/_release.yml:53-109]()

### Release entry point and code entities

```mermaid
graph TD
    Dispatch["workflow_dispatch"] --> Release[".github/workflows/_release.yml"]
    Call["workflow_call"] --> Release
    Release --> Directory["EFFECTIVE_WORKING_DIR"]
    Release --> Build["build job"]
    Build --> Version["check-version outputs"]
    Build --> Distribution["Distribution build and publish workflow"]
```

Sources: [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:22-52](), [.github/workflows/_release.yml:53-55](), [.github/workflows/_release.yml:121-154]()

## Issue/PR automation and templates

The repository-automation child page covers issue and pull-request templates, labelers, Dependabot, issue-link requirements, and scheduled profile refreshes. See [Issue/PR Automation and Templates](#7.3) for the detailed inventory and behavior.

Sources: No supporting file contents for these topics were provided.

---

# Page: CI Pipelines and Diff-Based Test Selection

# CI Pipelines and Diff-Based Test Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/uv_setup/action.yml](.github/actions/uv_setup/action.yml)
- [.github/scripts/check_diff.py](.github/scripts/check_diff.py)
- [.github/scripts/get_min_versions.py](.github/scripts/get_min_versions.py)
- [.github/scripts/test_get_min_versions.py](.github/scripts/test_get_min_versions.py)
- [.github/workflows/_compile_integration_test.yml](.github/workflows/_compile_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_release.yml](.github/workflows/_release.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_pydantic.yml](.github/workflows/_test_pydantic.yml)
- [.github/workflows/check_diffs.yml](.github/workflows/check_diffs.yml)
- [.github/workflows/check_release_deps.yml](.github/workflows/check_release_deps.yml)
- [.github/workflows/check_versions.yml](.github/workflows/check_versions.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/integration_tests.yml](.github/workflows/integration_tests.yml)

</details>



## Purpose and Scope

This page describes the repository’s change-aware CI: how `.github/workflows/check_diffs.yml` gathers changed files, how `.github/scripts/check_diff.py` uses package metadata to generate job configurations, and how reusable workflows run lint, tests, compatibility checks, integration-test compilation, and VCR playback checks. It also covers the minimum-dependency-version resolver, CodSpeed benchmark selection, and the separate scheduled workflow for live integration tests. [.github/workflows/check_diffs.yml:1-12]() [.github/scripts/check_diff.py:1-14]() [.github/workflows/_test.yml:1-3]() [.github/workflows/codspeed.yml:1-5]() [.github/workflows/integration_tests.yml:1-5]()

Sources: [.github/workflows/check_diffs.yml:1-12](), [.github/scripts/check_diff.py:1-14](), [.github/workflows/_test.yml:1-3](), [.github/workflows/codspeed.yml:1-5](), [.github/workflows/integration_tests.yml:1-5]()

---

## 1. Diff Detection and Dependency Graph (`check_diffs.yml` & `check_diff.py`)

The primary CI workflow runs on pushes to `master`, pull requests, and merge groups. Its `build` job checks out the repository, obtains changed-file names in JSON form, installs the Python packages needed by the analyzer, runs the analyzer’s unit tests, and invokes `.github/scripts/check_diff.py` with the changed-file list. The job exposes JSON outputs for downstream matrices, including lint, unit tests, extended tests, integration-test compilation, dependency-related checks, Pydantic checks, and VCR checks. [.github/workflows/check_diffs.yml:16-74]()

A `ci-ignore` pull-request label prevents the change-detection job from running. The workflow also uses a concurrency group based on workflow and ref, cancelling an earlier in-progress run when a newer run supersedes it. [.github/workflows/check_diffs.yml:22-46]()

### Diff analysis and workflow handoff

The workflow’s natural-language responsibilities—identify relevant changes, select checks, and run them—map to concrete steps and code entities as follows.

**Diagram: GitHub change events through the diff analyzer to CI jobs**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Event["Push to master / pull request / merge group"]
        Changes["Changed file list"]
        Checks["Selected CI checks"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Workflow["check_diffs.yml"]
        ChangedFiles["Ana06/get-changed-files"]
        Analyzer[".github/scripts/check_diff.py"]
        Graph["dependents_graph()"]
        Configs["_get_configs_for_single_dir()"]
        Outputs["lint / test / extended-tests / compile-integration-tests / test-pydantic / vcr-tests"]
        Reusable["_lint.yml / _test.yml / _test_pydantic.yml / _compile_integration_test.yml / _test_vcr.yml"]
    end

    Event --> Workflow
    Workflow --> ChangedFiles
    ChangedFiles --> Changes
    Changes --> Analyzer
    Analyzer --> Graph
    Analyzer --> Configs
    Graph --> Outputs
    Configs --> Outputs
    Outputs --> Checks
    Checks --> Reusable
```

Sources: [.github/workflows/check_diffs.yml:16-74](), [.github/workflows/check_diffs.yml:75-145](), [.github/scripts/check_diff.py:1-14](), [.github/scripts/check_diff.py:64-160]()

### Package discovery and dependents graph

`all_package_dirs()` discovers package directories by finding `pyproject.toml` files under `libs/`; it excludes `libs/standard-tests` from the result. `dependents_graph()` separately scans the manifests, skips paths containing `template`, and reads each package’s declared runtime dependencies and `test` dependency group. It parses requirements with `packaging.requirements.Requirement` and records a package directory as a dependent when the dependency string contains `langchain`. [.github/scripts/check_diff.py:56-88]()

The graph also incorporates `extended_testing_deps.txt`, where present. Editable entries are expected to point into `../partners/`; the script converts those entries to a `langchain-{partner}` dependency name. Non-editable entries are reduced to the portion before `==`. It then removes Hugging Face partner paths from the graph, while the script’s comment says ignored partners can still be tested when directly edited. [.github/scripts/check_diff.py:90-114]() [.github/scripts/check_diff.py:48-53]()

`add_dependents()` adds dependent package directories for changed directories. It special-cases paths containing `core`: those directories are retained without expanding their dependents. For other directories it constructs a `langchain-{directory-name}` package key, adds the matching dependents, and keeps the original directory. The `IGNORE_CORE_DEPENDENTS` constant is declared as `False`; the shown `add_dependents()` implementation handles core directly rather than consulting that constant. [.github/scripts/check_diff.py:42-46]() [.github/scripts/check_diff.py:117-127]()

**Diagram: Package manifests and extended test dependencies mapped to graph-building entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Manifest["Package runtime and test requirements"]
        Extended["Additional extended-test requirements"]
        Dependents["Packages whose tests may be affected"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ManifestFiles["libs/**/pyproject.toml"]
        ExtendedFiles["extended_testing_deps.txt"]
        Parser["tomllib.load() / Requirement()"]
        Builder["dependents_graph()"]
        Filter["IGNORED_PARTNERS"]
        Expansion["add_dependents()"]
    end

    ManifestFiles --> Parser
    ExtendedFiles --> Parser
    Manifests --> Parser
    Extended --> Parser
    Parser --> Builder
    Builder --> Filter
    Filter --> Expansion
    Expansion --> Dependents
```

Sources: [.github/scripts/check_diff.py:48-53](), [.github/scripts/check_diff.py:56-61](), [.github/scripts/check_diff.py:64-114](), [.github/scripts/check_diff.py:117-127]()

### Matrix configuration and Python versions

`_get_configs_for_single_dir()` selects specialized configuration for `test-pydantic` and `codspeed`. CodSpeed configurations use Python 3.13 and select `walltime` for `libs/core`, `libs/partners/fireworks`, and `libs/partners/openai`; other directories use `simulation`. For ordinary jobs, OpenAI and Perplexity receive Python versions 3.11 and 3.14 for lint and integration-test compilation. Core receives Python 3.10 through 3.14. Other directories receive Python 3.10 and 3.14. [.github/scripts/check_diff.py:130-160]()

`_get_pydantic_test_configs()` reads the Pydantic versions in the core lockfile and the selected package’s lockfile, then asks `get_min_version_from_toml()` for core’s minimum Pydantic version for Python 3.12. The shown code establishes these inputs to Pydantic configuration generation; the remainder of that function is not included in the available source excerpt. [.github/scripts/check_diff.py:163-188]()

Sources: [.github/scripts/check_diff.py:130-188]()

---

## 2. Reusable Workflows for Linting, Testing, and Compilation

After `build` produces its outputs, `check_diffs.yml` conditionally invokes reusable workflows with matrices parsed from those JSON outputs. Each matrix entry supplies a working directory and, where applicable, a Python version. These jobs use `fail-fast: false`, so a failure in one matrix entry does not stop other entries from running. [.github/workflows/check_diffs.yml:75-145]()

| CI check | Reusable implementation | What it runs |
|---|---|---|
| Lint | `_lint.yml` | Package and test lint targets. [.github/workflows/_lint.yml:1-6]() |
| Unit tests | `_test.yml` | Tests with locked dependencies, followed by a minimum-dependency test pass when versions are returned. [.github/workflows/_test.yml:1-3]() |
| Pydantic compatibility | `_test_pydantic.yml` | Tests after installing a requested Pydantic minor-compatible version. [.github/workflows/_test_pydantic.yml:1-3]() |
| Integration-test compilation | `_compile_integration_test.yml` | Pytest compile-marker checks for integration-test syntax and imports. [.github/workflows/_compile_integration_test.yml:1-8]() |
| VCR playback | `_test_vcr.yml` | Invoked for configurations in the `vcr-tests` output. The implementation of this reusable workflow is not included in the supplied file contents. [.github/workflows/check_diffs.yml:132-145]() |

Sources: [.github/workflows/check_diffs.yml:75-145](), [.github/workflows/_lint.yml:1-6](), [.github/workflows/_test.yml:1-3](), [.github/workflows/_test_pydantic.yml:1-3](), [.github/workflows/_compile_integration_test.yml:1-8]()

### Linting workflow (`_lint.yml`)

The lint workflow accepts a `working-directory` and `python-version`, sets up Python and `uv` through the shared `uv_setup` composite action, and installs lint and typing dependency groups. It runs `make lint_package` for package code. It then installs test dependencies—`test` for non-partner directories, or `test` plus `test_integration` for partner directories—and runs `make lint_tests`. Ruff is configured to emit GitHub-formatted output for annotations. [.github/workflows/_lint.yml:10-29]() [.github/workflows/_lint.yml:33-81]()

The `uv_setup` action pins the `uv` version and configures caching based on the package’s `pyproject.toml`, `uv.lock`, and `requirements*.txt` files, with optional cache enablement and a caller-provided cache suffix. [.github/actions/uv_setup/action.yml:1-39]()

Sources: [.github/workflows/_lint.yml:10-81](), [.github/actions/uv_setup/action.yml:1-39]()

### Unit testing workflow (`_test.yml`)

The unit-test workflow synchronizes test and development dependencies, then runs `make test PYTEST_EXTRA=-q`. It next invokes `get_min_versions.py` with the package manifest, the `pull_request` context, and the active Python version. If the script returns minimum versions, the workflow installs them into the environment and runs `make tests PYTEST_EXTRA=-q`. The workflow ends by checking that the working tree is clean. [.github/workflows/_test.yml:25-85]()

Sources: [.github/workflows/_test.yml:25-85]()

### Integration-test compilation (`_compile_integration_test.yml`)

The compilation workflow installs test and integration-test dependency groups, then runs `uv run pytest -m compile tests/integration_tests`. Its purpose is to detect syntax or import errors without running the integration tests against live services. It also verifies that the working tree remains clean. [.github/workflows/_compile_integration_test.yml:1-8]() [.github/workflows/_compile_integration_test.yml:29-65]()

Sources: [.github/workflows/_compile_integration_test.yml:1-8](), [.github/workflows/_compile_integration_test.yml:29-65]()

---

## 3. Minimum Version Testing (`get_min_versions.py`)

`.github/scripts/get_min_versions.py` reads a package’s declared dependencies from `pyproject.toml`, filters requirements using Python-version markers, and determines the lowest published version satisfying each selected constraint. The supported candidate set includes several LangChain packages and common dependencies; pull-request runs skip selected LangChain packages because coordinated monorepo changes can refer to sibling versions that have not yet been published. [.github/scripts/get_min_versions.py:20-38]() [.github/scripts/get_min_versions.py:115-156]()

For a dependency, `get_minimum_version()` normalizes certain caret-style constraints, constructs a `SpecifierSet`, fetches release names from the PyPI JSON endpoint using `get_pypi_versions()`, parses the release versions, and returns the minimum satisfying version or `None`. The TOML-level function, `get_min_version_from_toml()`, parses requirements, applies marker checks through `_check_python_version_from_requirement()`, and returns a mapping of selected dependency names to minimum versions. [.github/scripts/get_min_versions.py:41-95]() [.github/scripts/get_min_versions.py:98-112]() [.github/scripts/get_min_versions.py:115-156]()

**Diagram: Minimum-version testing from manifest constraints to the unit-test job**

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Manifest["Package dependency constraints"]
        Python["Active Python version"]
        PyPI["Published package releases"]
        Retest["Tests using minimum compatible dependencies"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        TestWorkflow["_test.yml"]
        Resolver["get_min_versions.py"]
        TomlResolver["get_min_version_from_toml()"]
        Marker["_check_python_version_from_requirement()"]
        Minimum["get_minimum_version()"]
        Releases["get_pypi_versions()"]
        Install["uv pip install MIN_VERSIONS"]
        MakeTests["make tests"]
    end

    Manifest --> TestWorkflow
    Python --> TestWorkflow
    TestWorkflow --> Resolver
    Resolver --> TomlResolver
    TomlResolver --> Marker
    TomlResolver --> Minimum
    Minimum --> Releases
    PyPI --> Releases
    Releases --> Minimum
    Install --> MakeTests
    MakeTests --> Retest
```

Sources: [.github/workflows/_test.yml:55-73](), [.github/scripts/get_min_versions.py:20-38](), [.github/scripts/get_min_versions.py:41-95](), [.github/scripts/get_min_versions.py:98-156]()

---

## 4. Performance Benchmarking with CodSpeed (`codspeed.yml`)

CodSpeed runs separately from the primary CI workflow. It runs on pushes to `master` and pull requests. Pull-request runs can be cancelled when superseded, while push-to-master runs are not cancelled so they can populate CodSpeed baselines. The build job uses the same `check_diff.py` analyzer as the primary workflow and exposes its `codspeed` output to a benchmark matrix. [.github/workflows/codspeed.yml:1-19]() [.github/workflows/codspeed.yml:28-53]()

The benchmark job runs on `codspeed-macro`, installs test dependencies with `uv sync --group test`, and runs `pytest ./tests/benchmarks --codspeed` through the CodSpeed action. It passes the per-directory `codspeed-mode` selected by `_get_configs_for_single_dir()`. [.github/workflows/codspeed.yml:55-85]() [.github/scripts/check_diff.py:130-149]()

**Diagram: Changed package selection and CodSpeed execution**

```mermaid
flowchart TD
    Event["Push to master or pull request"] --> Detect["codspeed.yml build"]
    Detect --> Files["Ana06/get-changed-files"]
    Files --> Analyzer[".github/scripts/check_diff.py"]
    Analyzer --> Config["_get_configs_for_single_dir('codspeed', dir_)"]
    Config --> Mode{"CODSPEED_WALLTIME_DIRS"}
    Mode -->|"libs/core / libs/partners/fireworks / libs/partners/openai"| Walltime["codspeed-mode: walltime"]
    Mode -->|"Other selected directories"| Simulation["codspeed-mode: simulation"]
    Walltime --> Action["CodSpeedHQ/action"]
    Simulation --> Action
    Action --> Benchmarks["pytest ./tests/benchmarks --codspeed"]
```

Sources: [.github/workflows/codspeed.yml:1-19](), [.github/workflows/codspeed.yml:28-85](), [.github/scripts/check_diff.py:130-149]()

---

## 5. VCR Cassette Testing and Integration Tests

`check_diff.py` declares `VCR_PACKAGES` with `libs/partners/openai`, describing these packages as having cassette-backed integration tests that receive a playback-only CI check to catch stale cassettes. The primary workflow consumes its `vcr-tests` output and calls `_test_vcr.yml` for each selected working directory and Python version. The supplied file contents do not include the implementation of `_test_vcr.yml`, nor the portion of `check_diff.py` that constructs the `vcr-tests` output. [.github/scripts/check_diff.py:36-40]() [.github/workflows/check_diffs.yml:132-145]()

Routine live integration tests are handled separately by `.github/workflows/integration_tests.yml`. It supports scheduled daily runs and manual dispatches, with inputs for selecting a package, overriding the directory or Python version, and excluding packages from the default all-libraries selection. The shown default library list includes OpenAI, Anthropic, Fireworks, Groq, Mistral, xAI, Google Vertex AI, Google GenAI, and AWS. [.github/workflows/integration_tests.yml:1-58]() [.github/workflows/integration_tests.yml:63-74]()

Its `compute-matrix` job maps short package names to `libs/` or `libs/partners/` paths, applies overrides and exclusions, and builds a directory/Python-version matrix. The default Python versions are 3.10 and 3.14; OpenAI and Perplexity use a separate version list defaulting to 3.11 and 3.14. The workflow runs `make integration_tests` within each selected library, as stated in the workflow header. [.github/workflows/integration_tests.yml:76-101]() [.github/workflows/integration_tests.yml:113-155]() [.github/workflows/integration_tests.yml:1-5]()

Sources: [.github/scripts/check_diff.py:36-40](), [.github/workflows/check_diffs.yml:132-145](), [.github/workflows/integration_tests.yml:1-5](), [.github/workflows/integration_tests.yml:10-74](), [.github/workflows/integration_tests.yml:76-155]()

---

## Summary Table: Key Files and Their CI Roles

| File / workflow | Role |
|---|---|
| `.github/workflows/check_diffs.yml` | Primary CI orchestrator: gathers changed files, invokes the diff analyzer, and conditionally fans out to jobs using its outputs. [.github/workflows/check_diffs.yml:1-12]() [.github/workflows/check_diffs.yml:40-74]() [.github/workflows/check_diffs.yml:75-145]() |
| `.github/scripts/check_diff.py` | Discovers package directories, builds the dependency mapping, and defines per-directory job configurations, including CodSpeed and Pydantic configuration paths. [.github/scripts/check_diff.py:56-68]() [.github/scripts/check_diff.py:117-160]() [.github/scripts/check_diff.py:163-188]() |
| `.github/workflows/_lint.yml` | Reusable package and test lint workflow. [.github/workflows/_lint.yml:1-6]() [.github/workflows/_lint.yml:56-81]() |
| `.github/workflows/_test.yml` | Reusable unit-test workflow with a locked-dependency pass and an optional minimum-dependency pass. [.github/workflows/_test.yml:25-73]() |
| `.github/workflows/_test_pydantic.yml` | Reusable workflow that installs a requested Pydantic version and runs the package tests. [.github/workflows/_test_pydantic.yml:29-61]() |
| `.github/workflows/_compile_integration_test.yml` | Reusable integration-test syntax/import validation workflow. [.github/workflows/_compile_integration_test.yml:29-54]() |
| `.github/scripts/get_min_versions.py` | Parses dependency constraints and resolves minimum published versions from PyPI. [.github/scripts/get_min_versions.py:41-95]() [.github/scripts/get_min_versions.py:115-156]() |
| `.github/actions/uv_setup/action.yml` | Shared Python/`uv` setup and dependency-cache configuration. [.github/actions/uv_setup/action.yml:1-39]() |
| `.github/workflows/codspeed.yml` | Selects changed-package benchmark jobs and uploads benchmark results to CodSpeed. [.github/workflows/codspeed.yml:1-5]() [.github/workflows/codspeed.yml:28-85]() |
| `.github/workflows/integration_tests.yml` | Scheduled or manually dispatched live integration-test matrix. [.github/workflows/integration_tests.yml:1-5]() [.github/workflows/integration_tests.yml:76-155]() |

Sources: [.github/workflows/check_diffs.yml:1-145](), [.github/scripts/check_diff.py:56-188](), [.github/workflows/_lint.yml:1-81](), [.github/workflows/_test.yml:25-73](), [.github/workflows/_test_pydantic.yml:29-61](), [.github/workflows/_compile_integration_test.yml:29-54](), [.github/scripts/get_min_versions.py:41-156](), [.github/actions/uv_setup/action.yml:1-39](), [.github/workflows/codspeed.yml:1-85](), [.github/workflows/integration_tests.yml:1-155]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_diff.py](.github/scripts/check_diff.py)
- [.github/scripts/get_min_versions.py](.github/scripts/get_min_versions.py)
- [.github/scripts/test_get_min_versions.py](.github/scripts/test_get_min_versions.py)
- [.github/workflows/_compile_integration_test.yml](.github/workflows/_compile_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_release.yml](.github/workflows/_release.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_pydantic.yml](.github/workflows/_test_pydantic.yml)
- [.github/workflows/check_diffs.yml](.github/workflows/check_diffs.yml)
- [.github/workflows/check_release_deps.yml](.github/workflows/check_release_deps.yml)
- [.github/workflows/check_versions.yml](.github/workflows/check_versions.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/integration_tests.yml](.github/workflows/integration_tests.yml)

</details>



## Purpose and Scope

This page describes the release automation visible in `.github/workflows/_release.yml` and the release-dependency guard in `.github/workflows/check_release_deps.yml`. The release workflow is manually dispatchable or callable by another workflow; its stated responsibilities include version bumping, building, and publishing LangChain packages to PyPI. The provided workflow excerpt shows its inputs, path normalization, repository/branch gate, and the beginning of the build job. The later publishing and authentication steps are outside the supplied excerpt, so their implementation details cannot be established here. [.github/workflows/_release.yml:1-5]()

Sources: [.github/workflows/_release.yml:1-5]()

---

## Release Workflow Architecture (`_release.yml`)

The workflow supports both `workflow_dispatch` and `workflow_call`. A dispatch run selects a package using a short name, with an optional full-path override. A caller may pass a package path directly. `EFFECTIVE_WORKING_DIR` resolves those forms to a path under `libs/` or `libs/partners/`. The dispatch dropdown includes core libraries, shared tooling packages, and partner packages. [.github/workflows/_release.yml:22-35](), [.github/workflows/_release.yml:53-91](), [.github/workflows/_release.yml:121-135]()

The release run name maps package inputs to published names for several exceptions: `langchain` maps to `langchain-classic`, `langchain_v1` to `langchain`, and `standard-tests` to `langchain-tests`. Other short names use the `langchain-{name}` convention; a full-path input or override is used as supplied. [.github/workflows/_release.yml:7-21]()

| Input or setting | Role |
|---|---|
| `working-directory` | Required target package. For dispatch, this is a dropdown short name; for workflow calls, it is a string and may be a full path. [.github/workflows/_release.yml:23-28](), [.github/workflows/_release.yml:53-86]() |
| `working-directory-override` | Optional dispatch override that takes precedence over the dropdown and is described as a full path. [.github/workflows/_release.yml:87-91]() |
| `release-version` | Expected version. The workflow-call input defaults to an empty string; dispatch requires the input and defaults it to `0.1.0`. The call-input description says a supplied value must match `pyproject.toml`. [.github/workflows/_release.yml:29-33](), [.github/workflows/_release.yml:92-96]() |
| `dangerous-nonmaster-release` | Dispatch-only flag allowing the build job’s ref condition to admit a non-`master` release. Its description reserves this for hotfixes. [.github/workflows/_release.yml:97-101](), [.github/workflows/_release.yml:143-147]() |
| `allow-prereleases` | Boolean passed to wheel-install steps to permit transitive prerelease dependencies when appropriate. [.github/workflows/_release.yml:34-41](), [.github/workflows/_release.yml:102-109]() |
| `skip-prior-published-package-checks` | Controls selected prior-published partner checks for core releases; the documented values include `none`, `anthropic`, `openai`, and `all`. [.github/workflows/_release.yml:42-52](), [.github/workflows/_release.yml:110-119]() |

### Input resolution and build entry

`EFFECTIVE_WORKING_DIR` applies this precedence: explicit override, already-qualified `libs/...` path, recognized non-partner short name mapped to `libs/{name}`, then partner short name mapped to `libs/partners/{name}`. The `build` job runs only for the `langchain-ai` repository and either `refs/heads/master` or a run with `dangerous-nonmaster-release` enabled. It declares outputs for `pkg-name`, `version`, and distribution SHA-256 sums, sourced from later steps in the job. [.github/workflows/_release.yml:121-135](), [.github/workflows/_release.yml:140-155]()

**Diagram 1 — From release request to target package and build job**

```mermaid
flowchart LR
    Dispatch["workflow_dispatch working-directory"] --> Resolve["EFFECTIVE_WORKING_DIR"]
    Override["working-directory-override"] --> Resolve
    Call["workflow_call working-directory"] --> Resolve
    Resolve --> Core["libs/core"]
    Resolve --> V1["libs/langchain_v1"]
    Resolve --> Partner["libs/partners/openai"]
    Core --> Gate["build job repository and ref condition"]
    V1 --> Gate
    Partner --> Gate
    Gate --> Outputs["pkg-name version dist-sha256sums"]
```

Sources: [.github/workflows/_release.yml:23-35](), [.github/workflows/_release.yml:53-91](), [.github/workflows/_release.yml:121-155]()

### Build setup and available outputs

The visible build setup uses `ubuntu-latest`, the `Release` environment, Python 3.11, and the repository’s `./.github/actions/uv_setup` action with caching disabled. It checks out the repository with persisted credentials disabled. The job has `contents: read` permissions and exposes package name, version, and distribution checksums through job outputs. [.github/workflows/_release.yml:137-165]()

The workflow also has a “Summarize release bypasses” step conditioned on one or more bypass-related inputs. The supplied excerpt ends during that step, so its output format and subsequent job steps are not specified here. [.github/workflows/_release.yml:167-173]()

**Diagram 2 — Build job entities and data outputs**

```mermaid
flowchart TD
    Trigger["workflow_dispatch or workflow_call"] --> Path["EFFECTIVE_WORKING_DIR"]
    Path --> Condition["build job if repository_owner and ref condition"]
    Condition --> Checkout["actions/checkout persist-credentials false"]
    Checkout --> Setup["uv_setup Python 3.11 cache disabled"]
    Setup --> Bypass["Summarize release bypasses"]
    Bypass --> CheckVersion["check-version step"]
    Bypass --> Checksums["dist-checksums step"]
    CheckVersion --> PkgOutput["pkg-name"]
    CheckVersion --> VersionOutput["version"]
    Checksums --> HashOutput["dist-sha256sums"]
```

Sources: [.github/workflows/_release.yml:121-165](), [.github/workflows/_release.yml:167-173]()

---

## Trusted Publishing to PyPI and Security

The workflow’s top-level description says it publishes packages to PyPI with authentication. The provided excerpt establishes that the workflow has a `Release` environment, begins with `contents: read` permissions, and keeps the build job at `contents: read`; it also disables persisted checkout credentials. The file-level permissions comment says job-level overrides grant write permission only where needed, naming `mark-release` as an example. [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:137-150](), [.github/workflows/_release.yml:157-160]()

The available excerpt does not include the publishing job or its authentication configuration. Therefore, it does not substantiate the exact PyPI trusted-publishing/OIDC permissions, action, or upload sequence. Those implementation details should be verified against the complete current workflow rather than inferred from the workflow’s purpose statement. [.github/workflows/_release.yml:1-5]()

**Diagram 3 — Security controls visible in the supplied workflow excerpt**

```mermaid
flowchart TD
    Trigger["Release workflow trigger"] --> Gate["build job repository and ref gate"]
    Gate --> Environment["Release environment"]
    Environment --> ReadOnly["contents read"]
    ReadOnly --> Checkout["checkout persist-credentials false"]
    Checkout --> Build["build and version-check steps"]
    Build --> Outputs["pkg-name version dist-sha256sums"]
    Outputs -. "publishing implementation not shown in excerpt" .-> PyPI["PyPI"]
```

Sources: [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:137-160]()

---

## Version Checks and Consistency Validation

The workflow-call input `release-version` is described as the expected package version and, when supplied, must match `pyproject.toml`. The visible build job declares a `check-version` step as the source of the `pkg-name` and `version` outputs. The step’s implementation and the exact failure behavior for a mismatch are outside the supplied excerpt. [.github/workflows/_release.yml:29-33](), [.github/workflows/_release.yml:151-154]()

A separate `check_release_deps.yml` workflow validates dependency availability on release pull requests. It runs for pull requests that change `libs/**/pyproject.toml`, but only when the repository owner is `langchain-ai`, the PR title starts with `release`, and the `release-deps: acknowledged` label is absent. [.github/workflows/check_release_deps.yml:31-49]()

The release-dependency workflow explains why this check is separate: ordinary pull-request minimum-version resolution skips selected LangChain packages because sibling versions can be bumped together before publication. For release PRs, dependencies should already be on PyPI unless a dependency version is introduced by the same PR. [.github/workflows/check_release_deps.yml:1-18]()

Sources: [.github/workflows/_release.yml:29-33](), [.github/workflows/_release.yml:151-154](), [.github/workflows/check_release_deps.yml:1-18](), [.github/workflows/check_release_deps.yml:31-49]()

### Release-PR dependency validation

The workflow compares each changed manifest with the PR base to detect package version bumps introduced by that PR. It then resolves runtime dependencies against PyPI using `uv pip compile --no-sources`; this avoids editable workspace overrides so resolution reflects what an end-user installer would see. Versions introduced by the same PR are excluded from the external-resolution requirement because their wheels are not published until merge. The workflow states that this process reads package-index, Git, and TOML metadata and does not build or run the PR’s project code. [.github/workflows/check_release_deps.yml:20-27]()

The job checks out with `fetch-depth: 0`, sets up Python 3.12 with caching disabled, and provides the base and head SHAs to the dependency-resolution step through environment variables. The visible script collects changed manifests with `git diff`, detects package name/version changes by reading the base manifest, and writes detected bumps to a temporary file. [.github/workflows/check_release_deps.yml:53-70](), [.github/workflows/check_release_deps.yml:73-135]()

**Diagram 4 — Release PR dependency guard: manifest changes to PyPI resolution**

```mermaid
flowchart TD
    PR["release PR with libs pyproject.toml changes"] --> Filter["repository title and acknowledgement-label gate"]
    Filter --> Diff["git diff base SHA to head SHA"]
    Diff --> Bumps["detect same-PR package version bumps"]
    Bumps --> Manifests["changed pyproject.toml manifests"]
    Manifests --> Strip["exclude dependencies satisfied by same-PR bumps"]
    Strip --> Resolve["uv pip compile --no-sources against PyPI"]
    Resolve --> Result["fail on unresolved external runtime dependency"]
```

Sources: [.github/workflows/check_release_deps.yml:20-27](), [.github/workflows/check_release_deps.yml:31-49](), [.github/workflows/check_release_deps.yml:73-135]()

---

## Prerelease Dependency Checks

The release workflow provides `allow-prereleases` as an explicit input. Its description says the flag passes `--prerelease=allow` to wheel-install steps so transitive prerelease dependencies can resolve—for example, an alpha `langgraph` dependency that pulls in a prerelease `langgraph-checkpoint`. The description limits intended use to releases that are themselves prereleases and have at least one prerelease dependency. [.github/workflows/_release.yml:34-41](), [.github/workflows/_release.yml:102-109]()

The supplied excerpt does not show the wheel-install steps, so it establishes the flag’s documented purpose but not the exact command sites or how the input is propagated to each install. [.github/workflows/_release.yml:34-41]()

Sources: [.github/workflows/_release.yml:34-41](), [.github/workflows/_release.yml:102-109]()

---

## Prior Published Package Regression Checks

The release workflow exposes `skip-prior-published-package-checks` for core releases. The documented values are `none`, `anthropic`, `openai`, and `all`; the workflow-call input description requires an exact lowercase value and says unrecognized values fail safe so the check still runs. The supplied excerpt does not include the jobs or matrix implementing these checks, so their test procedure and precise package coverage are not established here. [.github/workflows/_release.yml:42-52](), [.github/workflows/_release.yml:110-119]()

Sources: [.github/workflows/_release.yml:42-52](), [.github/workflows/_release.yml:110-119]()

---

## Relation to CI Pipelines and Diff-Based Testing

The release workflow targets package directories, while `check_diffs.yml` uses `.github/scripts/check_diff.py` to produce CI job matrices from changed files. The script’s `dependents_graph()` reads package dependency metadata and extended test dependencies; `add_dependents()` expands changed package directories to include dependents, except that core changes are handled specially. [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127]()

`check_diffs.yml` passes changed files to `check_diff.py` and exposes generated matrices for linting, unit tests, Pydantic compatibility checks, integration-test compilation, and other checks. It invokes reusable workflows such as `_lint.yml`, `_test.yml`, `_test_pydantic.yml`, and `_compile_integration_test.yml`. [.github/workflows/check_diffs.yml:40-73](), [.github/workflows/check_diffs.yml:75-130]()

The release workflow and diff-based CI are separate workflows: the former is explicitly triggered or called for package releases, while the latter runs on pushes to `master`, pull requests, and merge groups. [.github/workflows/_release.yml:22-23](), [.github/workflows/_release.yml:53-53](), [.github/workflows/check_diffs.yml:14-20]()

**Diagram 5 — CI matrix entities and release target mapping**

```mermaid
flowchart LR
    ChangedFiles["ALL_CHANGED_FILES"] --> CheckDiff[".github/scripts/check_diff.py"]
    CheckDiff --> Dependents["dependents_graph and add_dependents"]
    Dependents --> Matrix["check_diffs.yml job matrices"]
    Matrix --> Lint["_lint.yml"]
    Matrix --> Test["_test.yml"]
    Matrix --> Pydantic["_test_pydantic.yml"]
    Matrix --> Compile["_compile_integration_test.yml"]
    ReleaseInput["workflow_dispatch working-directory"] --> Effective["EFFECTIVE_WORKING_DIR"]
    ReleaseInputCall["workflow_call working-directory"] --> Effective
    Effective --> ReleaseJob["_release.yml build job"]
    ReleaseJob --> PackageDirs["libs/core or libs/partners/*"]
```

Sources: [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127](), [.github/workflows/check_diffs.yml:40-73](), [.github/workflows/check_diffs.yml:75-130](), [.github/workflows/_release.yml:22-35](), [.github/workflows/_release.yml:121-155]()

---

## Summary

`.github/workflows/_release.yml` accepts manual or reusable-workflow inputs, resolves the target package path, gates the visible build job by repository and ref, and exposes package/version/checksum outputs. Its input contract documents expected-version matching, prerelease dependency handling, and controls for prior-published package checks. The supplied excerpt does not show the later publishing or authentication implementation. [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:22-52](), [.github/workflows/_release.yml:121-155]()

For release pull requests, `.github/workflows/check_release_deps.yml` adds an earlier guard that checks changed package manifests and resolves runtime dependencies against PyPI, accounting for versions introduced by the same PR. [.github/workflows/check_release_deps.yml:1-27](), [.github/workflows/check_release_deps.yml:73-135]()

Sources: [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:22-52](), [.github/workflows/_release.yml:121-155](), [.github/workflows/check_release_deps.yml:1-27](), [.github/workflows/check_release_deps.yml:73-135]()

---

## Appendix: Key Files and Their Roles in Release Process

| File path | Role |
|---|---|
| `.github/workflows/_release.yml` | Manually dispatchable and reusable package release workflow; the supplied excerpt shows input resolution, build gating, and declared outputs. [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:121-155]() |
| `.github/workflows/check_release_deps.yml` | Release-PR guard that checks runtime dependency resolution against PyPI. [.github/workflows/check_release_deps.yml:1-27]() |
| `.github/workflows/check_diffs.yml` | Runs changed-package CI matrices for lint, tests, and related checks. [.github/workflows/check_diffs.yml:1-12](), [.github/workflows/check_diffs.yml:40-73]() |
| `.github/scripts/check_diff.py` | Maps changed files and dependency relationships to affected package directories and CI configurations. [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127]() |
| `.github/scripts/get_min_versions.py` | Resolves minimum compatible dependency versions from package metadata and PyPI; the release-dependency workflow describes this as a companion release-time check. [.github/scripts/get_min_versions.py:1-18](), [.github/workflows/check_release_deps.yml:10-18]() |

Sources: [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:121-155](), [.github/workflows/check_release_deps.yml:1-27](), [.github/workflows/check_diffs.yml:1-12](), [.github/scripts/check_diff.py:1-13](), [.github/scripts/get_min_versions.py:1-18]()

---

# Page: Issue/PR Automation and Templates

# Issue/PR Automation and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/privileged.yml](.github/ISSUE_TEMPLATE/privileged.yml)
- [.github/ISSUE_TEMPLATE/task.yml](.github/ISSUE_TEMPLATE/task.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/_refresh_model_profiles.yml](.github/workflows/_refresh_model_profiles.yml)
- [.github/workflows/auto-label-by-package.yml](.github/workflows/auto-label-by-package.yml)
- [.github/workflows/close_unchecked_issues.yml](.github/workflows/close_unchecked_issues.yml)
- [.github/workflows/openwiki-update.yml](.github/workflows/openwiki-update.yml)
- [.github/workflows/pr_labeler.yml](.github/workflows/pr_labeler.yml)
- [.github/workflows/pr_labeler_backfill.yml](.github/workflows/pr_labeler_backfill.yml)
- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [.github/workflows/refresh_model_profiles.yml](.github/workflows/refresh_model_profiles.yml)
- [.github/workflows/reopen_on_assignment.yml](.github/workflows/reopen_on_assignment.yml)
- [.github/workflows/require_issue_link.yml](.github/workflows/require_issue_link.yml)
- [.github/workflows/tag-external-issues.yml](.github/workflows/tag-external-issues.yml)
- [AGENTS.md](AGENTS.md)
- [libs/README.md](libs/README.md)
- [libs/core/Makefile](libs/core/Makefile)
- [libs/langchain/Makefile](libs/langchain/Makefile)
- [libs/langchain_v1/Makefile](libs/langchain_v1/Makefile)
- [libs/model-profiles/langchain_model_profiles/_summary.py](libs/model-profiles/langchain_model_profiles/_summary.py)
- [libs/model-profiles/tests/unit_tests/test_summary.py](libs/model-profiles/tests/unit_tests/test_summary.py)
- [libs/partners/README.md](libs/partners/README.md)
- [libs/text-splitters/Makefile](libs/text-splitters/Makefile)

</details>



## Purpose and Scope

This page documents the repository’s GitHub issue forms, issue-validation workflows, package and pull-request labeling, external pull-request issue-link enforcement, PR title linting, Dependabot policies, and the reusable model-profile refresh workflow. It details implementation mechanics, data flows, and configuration files governing repository automation. 

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-6](), [.github/workflows/close_unchecked_issues.yml:17-36](), [.github/workflows/pr_labeler.yml:26-50](), [.github/workflows/require_issue_link.yml:12-50](), [.github/dependabot.yml:6-150](), [.github/workflows/_refresh_model_profiles.yml:22-91]()

---

## 1. Issue Templates and Validation Automation

Issue forms in `.github/ISSUE_TEMPLATE/` direct reporters to the appropriate reporting channel and collect structured information. The bug form assigns the `bug` label and issue type, requires a submission checklist, package selection, reproduction steps, description, and system information, and includes an optional related-issues field. 

The feature form assigns the `feature request` label and `feature` issue type. Its required fields include a submission checklist, package selection, feature description, and use case; proposed solution, alternatives, additional context, and social handles are optional. 

The bug form directs usage questions and general design questions to the forum, asks for a self-contained minimal reproduction, and requests system information using `python -m langchain_core.sys_info` or `sys_info.print_sys_info()`. The feature form likewise distinguishes feature requests from bug reports and usage questions, and specifies not to begin work on a PR unless a maintainer has assigned the issue. 

The package checkboxes enumerate this repository’s packages and direct reporters to the appropriate repository when a package is not listed.

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-4](), [.github/ISSUE_TEMPLATE/bug-report.yml:22-41](), [.github/ISSUE_TEMPLATE/bug-report.yml:54-63](), [.github/ISSUE_TEMPLATE/bug-report.yml:88-115](), [.github/ISSUE_TEMPLATE/bug-report.yml:132-166](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-4](), [.github/ISSUE_TEMPLATE/feature-request.yml:25-40](), [.github/ISSUE_TEMPLATE/feature-request.yml:41-74](), [.github/ISSUE_TEMPLATE/feature-request.yml:75-104]()

### Issue Form Configuration

`.github/ISSUE_TEMPLATE/config.yml` disables blank issues and supplies contact links for the LangChain Forum, documentation, API reference, and documentation issue reporting. 

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-15]()

### Automated Issue Validation: `close_unchecked_issues.yml`

`Close Unchecked Issues` runs when an issue is opened, only for repositories owned by `langchain-ai`. It requests issue-write permission and uses a concurrency group keyed by workflow and issue number, cancelling an in-progress run for the same issue. 

The workflow checks out the repository and attempts to generate a GitHub App token using `ORG_MEMBERSHIP_APP_CLIENT_ID` and `ORG_MEMBERSHIP_APP_PRIVATE_KEY`. The validation script runs only if token generation succeeds. 

The script counts checked and unchecked markdown checkboxes in the issue body. Its `parseSection(heading)` helper finds a matching H2 or H3 heading and counts checkboxes in that section up to the next such heading. The shared membership check loads `./.github/scripts/pr-labeler.js` using `loadAndInit(...)` and calls `h.checkMembership(...)`. 

When a validation rule closes an issue, `closeWithComment(lines)` appends a link to the issue-template chooser, posts a comment first, and then closes the issue with reason `not_planned`. 

The visible rules handle missing issue types and missing checkboxes as follows:

- **No issue type:** The workflow treats a missing type as a likely programmatic submission. It checks organization membership; an internal author is allowed through this rule, while an external author is closed with an explanatory comment. If membership checking fails, the workflow warns and skips this rule so later checkbox rules can still run. 
- **No checkboxes:** If the issue body contains no checkboxes, internal authors are allowed through this rule; external authors are closed with a comment that no issue template was used. 
- **Checkboxes present but none checked:** The workflow detects this case and logs that the issue will be closed. 

Sources: [.github/workflows/close_unchecked_issues.yml:17-159]()

### Package Auto-Labeling: `auto-label-by-package.yml`

`Auto Label Issues by Package` runs on issue `opened` and `edited` events and is restricted to repositories owned by `langchain-ai`. Its job requires issue-write permission. 

The script extracts the markdown section headed `Package` or `Package (Required)`. If it cannot find that section, it fails with a message that the form may have changed and that the workflow regex should be updated. 

A mapping translates form package names to GitHub label names—for example, `langchain-core` maps to `core`, `langchain-openai` to `openai`, and `langchain-tests` to `standard-tests`. The parser supports multiple checked-box selections and a single dropdown selection. 

After parsing, the script fetches current labels, computes which managed package labels to add and remove, then applies those changes through the GitHub Issues API. 

Sources: [.github/workflows/auto-label-by-package.yml:1-117]()

---

## 2. Pull Request Labeling and Contributor Workflows

### Unified PR Labeler: `pr_labeler.yml`

The unified PR labeler runs on `pull_request_target` events `opened`, `synchronize`, `reopened`, and `edited`. Its comments explicitly prohibit checking out untrusted PR-head code in this event context; the workflow checks out the base branch to load its labeler scripts. 

On PR opening, the workflow generates a GitHub App token and calls `h.checkMembership(...)` from `.github/scripts/pr-labeler.js`, passing the PR sender’s login and account type. The result is made available to the label-application step. 

The label-application step loads the shared labeler helper, fetches current labels, and computes changes. For events other than `edited`, it fetches changed files, computes a size label with `h.computeSize(files)`, and adds labels matched by `h.matchFileLabels(files)`. It also derives title labels through `h.matchTitleLabels(...)`; on an opened event, it adds `internal` when the membership result indicates a non-external contributor. 

Before applying changes, the workflow ensures labels to be added exist. It then removes stale labels unless the same label is being added and applies the resulting label set. 

Sources: [.github/workflows/pr_labeler.yml:28-167]()

### PR Title Linting: `pr_lint.yml`

The PR title linter enforces Conventional Commits 1.0.0 format for pull request titles using `amannn/action-semantic-pull-request`. It validates allowed types (`feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`, `release`, `hotfix`) and specified scopes (`core`, `langchain`, `langchain-classic`, `model-profiles`, `standard-tests`, `text-splitters`, `docs`, `anthropic`, `chroma`, `deepseek`, `exa`, `fireworks`, `groq`, `huggingface`, `mistralai`, `nomic`, `ollama`, `openai`, `openrouter`, `perplexity`, `qdrant`, `typesafe`, `xai`, `infra`, `deps`, `partners`). It explicitly rejects empty scope parentheses.

Sources: [.github/workflows/pr_lint.yml:1-129]()

### PR Labeler Backfill: `pr_labeler_backfill.yml`

`PR Labeler Backfill` is a manual `workflow_dispatch` workflow with a `max_items` input defaulting to `100`. It loads the same `pr-labeler.js` helper, validates that the limit is a positive integer, and processes open PRs up to that limit. 

For each PR, it determines contributor classification, computes size and file labels, matches title labels, ensures labels exist, removes stale managed labels, and adds the calculated labels. It logs per-PR failures and reports totals after processing. 

Sources: [.github/workflows/pr_labeler_backfill.yml:1-131]()

### Issue Link Enforcement: `require_issue_link.yml`

`Require Issue Link` is a `pull_request_target` workflow that runs on `edited`, `reopened`, `labeled`, and `unlabeled` events. Its header states that external PRs must reference an approved issue and that the PR author must be assigned to that issue; on failure, the PR is labeled `missing-issue-link`, commented on, and closed. 

The job is restricted to the `langchain-ai` repository owner and skips PRs already labeled `trusted-contributor` or `bypass-issue-check`. It runs when the `external` label is added, when an external PR is edited or reopened, or when `missing-issue-link` is removed from an external PR. 

The workflow sets `ENFORCE_ISSUE_LINK` to `"true"`. Its comments describe that setting as the enforcement gate: when false, the check logic can run for visibility without labeling, commenting, closing, or failing PRs. 

The script defines `ensureAndAddLabel(labelName, color)`, which checks whether a label exists, creates it if absent, tolerates a concurrent-create `422`, and adds the label to the PR. It also defines `senderIsOrgMember()`, which uses the repository collaborator-permission endpoint and treats `admin`, `maintain`, and `write` permissions as maintainer-level access. 

`applyMaintainerBypass(reason)` removes `missing-issue-link` if present, attempts to reopen a closed PR, and adds `bypass-issue-check`. 

Sources: [.github/workflows/require_issue_link.yml:1-147]()

---

## 3. Dependency Management with Dependabot

Dependabot configuration is defined in `.github/dependabot.yml`. Each listed ecosystem is scheduled monthly, and the configuration groups minor and patch updates separately from major updates. The entries use the commit-message prefix `chore(deps)`; the `uv` entries also specify `versioning-strategy: increase`. 

| Ecosystem and configured directories | Schedule and policy |
|---|---|
| `github-actions` at `/` | Monthly; separate `minor-and-patch` and `major` groups. [.github/dependabot.yml:8-25]() |
| `uv`: `/libs/core/`, `/libs/langchain/`, `/libs/langchain_v1/` | Monthly; `increase` versioning strategy; internal LangChain package names are ignored; updates are grouped by major versus minor/patch. [.github/dependabot.yml:27-55]() |
| `uv`: listed partner directories under `/libs/partners/` | Monthly; `increase` versioning strategy; internal LangChain package names are ignored; updates are grouped by major versus minor/patch. [.github/dependabot.yml:57-98]() |
| `uv`: `/libs/text-splitters/`, `/libs/standard-tests/`, `/libs/model-profiles/` | Monthly; `increase` versioning strategy; internal LangChain package names are ignored; updates are grouped by major versus minor/patch. [.github/dependabot.yml:100-129]() |
| `docker`: `/.devcontainer/` and `/libs/langchain/` | Monthly; separate `minor-and-patch` and `major` groups. [.github/dependabot.yml:131-150]() |

For the three `uv` directory groups, the configuration ignores updates to `langchain-core`, `langchain`, `langchain-classic`, `langchain-text-splitters`, `langchain-tests`, and `langchain-model-profiles`. 

Sources: [.github/dependabot.yml:6-150]()

---

## 4. Automated Model Profile Refresh

### Scheduling and Resolution: `refresh_model_profiles.yml`

Model profile data is refreshed daily at 08:00 UTC (and via manual `workflow_dispatch` with an optional provider choice or `providers-override` string) using `.github/workflows/refresh_model_profiles.yml`. The job resolves provider IDs against `ALL_PROVIDERS` configuration and generates PR metadata.

Sources: [.github/workflows/refresh_model_profiles.yml:1-159]()

### Reusable Workflow: `_refresh_model_profiles.yml`

The model-profile workflow is reusable: it is triggered through `workflow_call`, accepts a required JSON `providers` input, and has optional inputs for the CLI path and ref, staged paths, PR branch, title, body, and labels. The provider entries are objects containing a models.dev `provider` ID and a `data_dir` path. 

The workflow requires the caller to grant `contents: write` and `pull-requests: write`. It also requires the `MODEL_PROFILE_BOT_CLIENT_ID` and `MODEL_PROFILE_BOT_PRIVATE_KEY` secrets. 

The workflow checks out the caller’s repository. If `cli-path` is empty, it checks out the LangChain repository’s `libs/model-profiles` directory into `_langchain-cli`; otherwise it resolves the provided local CLI directory and fails if that directory does not exist. 

It sets up Python 3.12 and `uv`, installs the CLI with `uv sync --frozen`, then validates that `providers` is a non-empty JSON array and that every entry contains `provider` and `data_dir`. 

For each provider entry, the refresh step invokes `langchain-profiles refresh` with the provider ID and repository-relative data directory. It accumulates provider failures and fails the step if any refresh fails. 

Sources: [.github/workflows/_refresh_model_profiles.yml:1-181]()

---

## 5. Natural Language and Code Entity Maps

### Diagram: Issue Automation and Validation Code Entities
```mermaid
flowchart TD
    IssueOpened["GitHub issue opened"]:::event
    FormBug[".github/ISSUE_TEMPLATE/bug-report.yml"]:::template
    FormFeat[".github/ISSUE_TEMPLATE/feature-request.yml"]:::template
    CloseWorkflow[".github/workflows/close_unchecked_issues.yml"]:::workflow
    LabelWorkflow[".github/workflows/auto-label-by-package.yml"]:::workflow
    PrLabeler[".github/workflows/pr_labeler.yml"]:::workflow
    SharedJs[".github/scripts/pr-labeler.js"]:::script
    CheckMembership["h.checkMembership"]:::function
    IssueLinkWorkflow[".github/workflows/require_issue_link.yml"]:::workflow
    
    IssueOpened --> FormBug
    IssueOpened --> FormFeat
    FormBug --> CloseWorkflow
    FormFeat --> CloseWorkflow
    CloseWorkflow -->|"loadAndInit"| SharedJs
    FormBug --> LabelWorkflow
    FormFeat --> LabelWorkflow
    PrLabeler -->|"CheckMembership"| CheckMembership
    CheckMembership --> SharedJs
    SharedJs --> IssueLinkWorkflow
```
Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-6](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-6](), [.github/workflows/close_unchecked_issues.yml:17-52](), [.github/workflows/auto-label-by-package.yml:1-19](), [.github/workflows/pr_labeler.yml:26-87](), [.github/workflows/require_issue_link.yml:12-50]()

### Diagram: Repository Automation and Maintenance Entities
```mermaid
flowchart TD
    DependabotConfig[".github/dependabot.yml"]:::config
    RefreshWorkflow[".github/workflows/_refresh_model_profiles.yml"]:::workflow
    SchedulerWorkflow[".github/workflows/refresh_model_profiles.yml"]:::workflow
    ModelProfilesCli["libs/model-profiles CLI"]:::package
    RefreshCommand["langchain-profiles refresh"]:::command
    OpenWikiWorkflow[".github/workflows/openwiki-update.yml"]:::workflow
    
    DependabotConfig -->|"monthly schedule"| RefreshWorkflow
    SchedulerWorkflow -->|"workflow_call"| RefreshWorkflow
    RefreshWorkflow -->|"uv sync --frozen"| ModelProfilesCli
    ModelProfilesCli -->|"langchain-profiles refresh"| RefreshCommand
    OpenWikiWorkflow -->|"openwiki code --update"| OpenWikiWorkflow
```
Sources: [.github/dependabot.yml:6-35](), [.github/workflows/_refresh_model_profiles.yml:22-132](), [.github/workflows/refresh_model_profiles.yml:1-159](), [.github/workflows/openwiki-update.yml:1-50]()

---

## References

- Issue forms and chooser configuration: [.github/ISSUE_TEMPLATE/bug-report.yml:1-173](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-167](), [.github/ISSUE_TEMPLATE/config.yml:1-15]()
- Issue validation: [.github/workflows/close_unchecked_issues.yml:1-159]()
- Package issue labels: [.github/workflows/auto-label-by-package.yml:1-117]()
- PR labels and backfill: [.github/workflows/pr_labeler.yml:1-168](), [.github/workflows/pr_labeler_backfill.yml:1-131]()
- PR title linting: [.github/workflows/pr_lint.yml:1-129]()
- Issue-link enforcement: [.github/workflows/require_issue_link.yml:1-148]()
- Dependency updates: [.github/dependabot.yml:1-150]()
- Reusable model-profile refresh: [.github/workflows/_refresh_model_profiles.yml:1-181](), [.github/workflows/refresh_model_profiles.yml:1-159]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/messages/ai.py](libs/core/langchain_core/messages/ai.py)
- [libs/core/langchain_core/messages/base.py](libs/core/langchain_core/messages/base.py)
- [libs/core/langchain_core/messages/chat.py](libs/core/langchain_core/messages/chat.py)
- [libs/core/langchain_core/messages/function.py](libs/core/langchain_core/messages/function.py)
- [libs/core/langchain_core/messages/human.py](libs/core/langchain_core/messages/human.py)
- [libs/core/langchain_core/messages/modifier.py](libs/core/langchain_core/messages/modifier.py)
- [libs/core/langchain_core/messages/system.py](libs/core/langchain_core/messages/system.py)
- [libs/core/langchain_core/messages/tool.py](libs/core/langchain_core/messages/tool.py)
- [libs/core/langchain_core/messages/utils.py](libs/core/langchain_core/messages/utils.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/langchain_core/utils/_merge.py](libs/core/langchain_core/utils/_merge.py)
- [libs/core/langchain_core/utils/formatting.py](libs/core/langchain_core/utils/formatting.py)
- [libs/core/tests/unit_tests/messages/test_ai.py](libs/core/tests/unit_tests/messages/test_ai.py)
- [libs/core/tests/unit_tests/messages/test_utils.py](libs/core/tests/unit_tests/messages/test_utils.py)
- [libs/core/tests/unit_tests/prompts/__snapshots__/test_chat.ambr](libs/core/tests/unit_tests/prompts/__snapshots__/test_chat.ambr)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/test_messages.py](libs/core/tests/unit_tests/test_messages.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)
- [libs/core/tests/unit_tests/utils/test_formatting.py](libs/core/tests/unit_tests/utils/test_formatting.py)
- [libs/langchain_v1/langchain/agents/factory.py](libs/langchain_v1/langchain/agents/factory.py)
- [libs/langchain_v1/langchain/agents/middleware/__init__.py](libs/langchain_v1/langchain/agents/middleware/__init__.py)
- [libs/langchain_v1/langchain/agents/middleware/context_editing.py](libs/langchain_v1/langchain/agents/middleware/context_editing.py)
- [libs/langchain_v1/langchain/agents/middleware/todo.py](libs/langchain_v1/langchain/agents/middleware/todo.py)
- [libs/langchain_v1/langchain/agents/middleware/tool_selection.py](libs/langchain_v1/langchain/agents/middleware/tool_selection.py)
- [libs/langchain_v1/langchain/agents/middleware/types.py](libs/langchain_v1/langchain/agents/middleware/types.py)
- [libs/langchain_v1/langchain/agents/structured_output.py](libs/langchain_v1/langchain/agents/structured_output.py)
- [libs/langchain_v1/tests/unit_tests/agents/test_response_format.py](libs/langchain_v1/tests/unit_tests/agents/test_response_format.py)
- [libs/model-profiles/langchain_model_profiles/cli.py](libs/model-profiles/langchain_model_profiles/cli.py)
- [libs/model-profiles/tests/unit_tests/test_cli.py](libs/model-profiles/tests/unit_tests/test_cli.py)
- [libs/partners/anthropic/langchain_anthropic/data/_profiles.py](libs/partners/anthropic/langchain_anthropic/data/_profiles.py)
- [libs/partners/deepseek/langchain_deepseek/data/_profiles.py](libs/partners/deepseek/langchain_deepseek/data/_profiles.py)
- [libs/partners/fireworks/langchain_fireworks/data/_profiles.py](libs/partners/fireworks/langchain_fireworks/data/_profiles.py)
- [libs/partners/groq/langchain_groq/data/_profiles.py](libs/partners/groq/langchain_groq/data/_profiles.py)
- [libs/partners/huggingface/langchain_huggingface/data/_profiles.py](libs/partners/huggingface/langchain_huggingface/data/_profiles.py)
- [libs/partners/mistralai/langchain_mistralai/data/_profiles.py](libs/partners/mistralai/langchain_mistralai/data/_profiles.py)
- [libs/partners/openai/langchain_openai/data/_profiles.py](libs/partners/openai/langchain_openai/data/_profiles.py)
- [libs/partners/openrouter/langchain_openrouter/data/_profiles.py](libs/partners/openrouter/langchain_openrouter/data/_profiles.py)
- [libs/partners/perplexity/langchain_perplexity/data/_profiles.py](libs/partners/perplexity/langchain_perplexity/data/_profiles.py)
- [libs/partners/xai/langchain_xai/data/_profiles.py](libs/partners/xai/langchain_xai/data/_profiles.py)

</details>



## Purpose and Scope

This page defines selected LangChain terms and connects them to the code entities shown in the source excerpts. It focuses on runnable execution, messages, agent middleware, model-profile vocabulary, output compatibility versions, and testing infrastructure. Where implementation details vary across packages, entries cite the relevant core or partner files. `[libs/core/langchain_core/runnables/base.py:134-178]()`

Sources: `[libs/core/langchain_core/runnables/base.py:134-178]()`

---

## 1. Core Abstractions & LCEL

### Runnable

A `Runnable[Input, Output]` is the core abstraction for a unit of work that can be invoked, batched, streamed, transformed, and composed. Its interface includes synchronous and asynchronous methods (`invoke`/`ainvoke`, `batch`/`abatch`, `stream`/`astream`, `astream_log`), and runnable instances expose input, output, and configuration schemas. The base class describes `RunnableSequence` and `RunnableParallel` as the principal composition primitives. `[libs/core/langchain_core/runnables/base.py:197-214]()`

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]()`

### LCEL (LangChain Expression Language)

LCEL is the common name for composing runnable work declaratively. In the implementation excerpt, sequential composition is represented by `RunnableSequence`; the `|` operator connects runnable outputs to the next runnable’s input. `RunnableParallel` provides concurrent fan-out, sending the same input to multiple runnables. A dictionary in a sequence is also described as a way to construct parallel work. `[libs/core/langchain_core/runnables/base.py:162-178]()`

Sources: `[libs/core/langchain_core/runnables/base.py:162-178]()`

### RunnableConfig

`RunnableConfig` is a partial-configuration `TypedDict` for runnable calls. Its fields include `tags`, `metadata`, `callbacks`, `run_name`, `max_concurrency`, `recursion_limit`, `configurable`, and `run_id`. Partial configs can be merged, and child runnables can inherit configuration through `var_child_runnable_config`, a `ContextVar`; the config module also defines `ensure_config`, `merge_configs`, and `set_config_context`. `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]`, `[libs/core/langchain_core/runnables/base.py:52-64]()`

Sources: `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]`, `[libs/core/langchain_core/runnables/base.py:52-64]()`

### Runnable events

`astream_events` exposes a stream of structured events for runnable execution. The v2 tests demonstrate events such as `on_chain_start`, `on_chain_stream`, `on_chain_end`, `on_tool_start`, and `on_tool_end`, with fields including the event name, run ID, parent IDs, tags, metadata, and event data. `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:101-193]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:101-193]()`

### RunnableWithMessageHistory

`RunnableWithMessageHistory` is a runnable wrapper that reads and updates chat message history for another runnable. Its documented default is to use a `session_id` in the `configurable` section of `RunnableConfig` to select history; configurable history-factory fields can also be supplied. `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:59-65]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:59-65]()`

### Runnable composition and config flow

This diagram maps familiar execution concepts to concrete identifiers shown in the runnable implementation. `[libs/core/langchain_core/runnables/base.py:197-214]`, `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]()`

**Diagram: Runnable composition and inherited configuration**

```mermaid
flowchart LR
    Request["Single input"] --> Invoke["Runnable.invoke"]
    Invoke --> Sequence["RunnableSequence"]
    Sequence --> First["Runnable step"]
    First --> Next["Next runnable receives output"]
    Sequence --> Parallel["RunnableParallel"]
    Parallel --> BranchA["Runnable branch"]
    Parallel --> BranchB["Runnable branch"]

    Config["RunnableConfig"] --> Ensure["ensure_config"]
    Ensure --> Context["var_child_runnable_config"]
    Context --> Child["Child runnable config"]
    Config --> Merge["merge_configs"]
    Merge --> Child
```

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]`, `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/langchain_core/runnables/config.py:171-200]()`

---

## 2. Messages & Content

### AIMessageChunk

`AIMessageChunk` represents a chunk of an AI message during streaming. Tests demonstrate addition of chunks to accumulate text, merge `additional_kwargs`, combine tool-call chunks, and add token usage metadata (`UsageMetadata`, `InputTokenDetails`, `OutputTokenDetails`). The message utilities module imports `AIMessageChunk` alongside the other message and chunk classes. `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-124]`, `[libs/core/tests/unit_tests/test_messages.py:194-206]`, `[libs/core/langchain_core/messages/utils.py:35-49]`, `[libs/core/langchain_core/messages/ai.py:104-181]()`

Sources: `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-124]`, `[libs/core/tests/unit_tests/test_messages.py:194-206]`, `[libs/core/langchain_core/messages/utils.py:35-49]`, `[libs/core/langchain_core/messages/ai.py:104-181]()`

### ContentBlock

`ContentBlock` is imported from `langchain_core.messages.content` in message tests and associated with `KNOWN_BLOCK_TYPES`. Message utilities include logic that formats dictionary-shaped content blocks as XML, handling types such as `text`, `reasoning`, `image`, `image_url`, and `audio`. `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

Sources: `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

### Message chunks and merging

A message chunk is an incremental message representation that can be combined with another chunk. Tests show `AIMessageChunk` addition preserving the left-hand message’s class, concatenating content, and combining tool-call argument fragments when their indexes match. `merge_message_runs` is a separate utility that combines adjacent messages of the same kind; tests cover text, structured content, tool calls, and preservation of original inputs. `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-174]`, `[libs/core/tests/unit_tests/messages/test_utils.py:35-65]`, `[libs/core/tests/unit_tests/messages/test_utils.py:87-128]()`

Sources: `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/tests/unit_tests/test_messages.py:95-174]`, `[libs/core/tests/unit_tests/messages/test_utils.py:35-65]`, `[libs/core/tests/unit_tests/messages/test_utils.py:87-128]()`

### Message and content flow

This diagram links message-streaming terms to the classes and functions named in the source excerpts. `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

**Diagram: Streaming chunks and structured content**

```mermaid
flowchart LR
    Stream["Incremental AI output"] --> Chunk["AIMessageChunk"]
    Chunk --> Combine["AIMessageChunk addition"]
    Combine --> Message["Combined message content"]
    Structured["Content block data"] --> XML["_format_content_block_xml"]
    XML --> Rendered["XML representation or skipped block"]
    Types["KNOWN_BLOCK_TYPES"] --> Content["ContentBlock"]
```

Sources: `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/core/langchain_core/messages/utils.py:142-205]()`

---

## 3. Model Profiles & Metadata

### ModelProfile

`ModelProfile` defines capability metadata for language models, derived from projects like `models.dev` and managed via the `langchain-profiles` CLI tool. Partner integration packages bundle generated profile data dictionaries (`_PROFILES`) in modules such as `libs/partners/openai/langchain_openai/data/_profiles.py` and `libs/partners/fireworks/langchain_fireworks/data/_profiles.py`. `[libs/partners/openai/langchain_openai/data/_profiles.py:18-45]`, `[libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-32]()`

Sources: `[libs/partners/openai/langchain_openai/data/_profiles.py:18-45]`, `[libs/partners/fireworks/langchain_fireworks/data/_profiles.py:18-32]()`

### `output_version`

`output_version` is a parameter used in provider compatibility layers (such as OpenAI integration) to govern response structure formatting, tool call serialization, and handling of streaming chunks across API schema updates. `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()`

Sources: `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()`

### Augmentations

Augmentations refer to provider or model specific override configurations defined via TOML files that supplement or customize auto-generated model profiles before they are compiled into `_profiles.py` modules by the profile generation tool. `[libs/partners/openai/langchain_openai/data/_profiles.py:1-14]()`

Sources: `[libs/partners/openai/langchain_openai/data/_profiles.py:1-14]()`

---

## 4. Agents & Execution

### Middleware

Middleware is an agent extension mechanism represented by `AgentMiddleware` and related hook functions and request/response types. `ModelRequest` carries the model, messages, system message, tool choice, tools, response format, agent state, runtime context, and model settings. The middleware package exports middleware implementations and hooks, including `before_agent`, `before_model`, `after_model`, `after_agent`, `wrap_model_call`, and `wrap_tool_call`. `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]`, `[libs/langchain_v1/langchain/agents/middleware/__init__.py:31-51]()`

Sources: `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]`, `[libs/langchain_v1/langchain/agents/middleware/__init__.py:31-51]()`

### `tool_node`

`ToolNode` is imported from `langgraph.prebuilt.tool_node` in the agent factory and handles execution semantics for tool calls generated by models within agent graphs. The middleware type module also imports `ToolCallRequest` and `ToolCallWrapper` from the same LangGraph module. `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:27-31]()`

Sources: `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:27-31]()`

### Middleware and tool-node identifiers

This diagram connects agent-interception language to the corresponding symbols visible in the factory and middleware modules. `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]()`

**Diagram: Agent middleware and tool-node vocabulary**

```mermaid
flowchart LR
    Interception["Agent request interception"] --> AgentMiddleware["AgentMiddleware"]
    AgentMiddleware --> ModelRequest["ModelRequest"]
    ModelRequest --> ModelCall["wrap_model_call"]
    ModelRequest --> ToolCall["wrap_tool_call"]
    Execution["Tool execution node"] --> ToolNode["ToolNode"]
    ToolNode --> ToolRequest["ToolCallRequest"]
    ToolNode --> ToolWrapper["ToolCallWrapper"]
```

Sources: `[libs/langchain_v1/langchain/agents/factory.py:30-36]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:87-105]()`

---

## 5. Testing & Infrastructure

### Standard tests

Standard tests (`langchain-tests`) provide conformance test suites and pytest plugins to validate chat models, tools, vector stores, retrievers, and key-value stores against consistent behavioral contracts. `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]()`

### Cassette

A cassette refers to a recorded network interaction file (typically VCR-based) used in partner integration test suites (such as OpenAI streaming tests) to replay deterministic API responses without hitting live external endpoints. `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]()`

### Test snapshots and event assertions

The runnable tests use `pytest` and `SnapshotAssertion`; v2 event tests collect `StreamEvent` values and compare event data. The runnable test module also defines `FakeTracer`, which replaces run identifiers with deterministic UUIDs for snapshotting. `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]()`

Sources: `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]`, `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]`, `[libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py:86-99]()`

---

## Summary Table of Key Terms and Locations

| Term | Summary | Source pointer |
|---|---|---|
| `Runnable` | Unit of work supporting invocation, batching, streaming, and composition. | `[libs/core/langchain_core/runnables/base.py:197-214]()` |
| LCEL | Declarative runnable composition using sequence and parallel primitives. | `[libs/core/langchain_core/runnables/base.py:162-178]()` |
| `RunnableConfig` | Partial configuration for runnable calls, including tracing and execution settings. | `[libs/core/langchain_core/runnables/config.py:57-128]()` |
| `AIMessageChunk` | Incremental AI message chunk that tests demonstrate merging with other chunks. | `[libs/core/tests/unit_tests/test_messages.py:50-93]()` |
| `ContentBlock` | Symbol imported from `langchain_core.messages.content` associated with `KNOWN_BLOCK_TYPES`. | `[libs/core/tests/unit_tests/test_messages.py:33-35]()` |
| `ModelProfile` | Capability metadata for language models derived from models.dev and CLI tool. | `[libs/partners/openai/langchain_openai/data/_profiles.py:18-45]()` |
| `output_version` | Parameter governing response structure formatting and tool call serialization. | `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]()` |
| Augmentations | Override TOML files supplementing auto-generated model profiles. | `[libs/partners/openai/langchain_openai/data/_profiles.py:1-14]()` |
| Middleware | Agent extension API with `AgentMiddleware`, request/response types, and hooks. | `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]()` |
| `tool_node` | LangGraph node executing tool calls generated by models within agent graphs. | `[libs/langchain_v1/langchain/agents/factory.py:30-36]()` |
| Standard tests | Conformance test suites for models, tools, and vector stores (`langchain-tests`). | `[libs/core/tests/unit_tests/runnables/test_runnable.py:19-28]()` |
| Cassette | Recorded network interaction file used for deterministic API response replay in tests. | `[libs/core/tests/unit_tests/runnables/test_runnable.py:130-148]()` |

Sources: `[libs/core/langchain_core/runnables/base.py:197-214]`, `[libs/core/langchain_core/runnables/config.py:57-128]`, `[libs/core/tests/unit_tests/test_messages.py:33-35]`, `[libs/core/tests/unit_tests/test_messages.py:50-93]`, `[libs/partners/openai/langchain_openai/data/_profiles.py:1-45]`, `[libs/langchain_v1/langchain/agents/middleware/types.py:42-66]`, `[libs/langchain_v1/langchain/agents/factory.py:30-36]`